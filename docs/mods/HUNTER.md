# Hunter and Team Hunter

Hunter is a game mode for Starsiege multiplayer, made by dun_Starscaper. A vehicle that dies drops a flag. Players
collect flags and carry them to the Nexus in the middle of the map, where they become points. Team Hunter is the same
game with teams.

It is a port of a game mode of Tribes 2. The author had no access to that game's script and worked out the rules from
watching it. One version is known, "Last modified 08/13/2005".

With this page you can run Hunter on a server, change its settings and make your own map for it. **The mod's files are
not included:** [The files](#the-files) says what you need. All of it was read in the mod's files. **It was not
checked in a running game.**

## Before you start

- The download lacks two scripts that it uses. [The files](#the-files) names them.
- One of its six maps, `HUNT_Broadside`, [cannot be played as Hunter](#maps-and-missing-files).
- The mode has no bots of its own and expects human players.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map and saving them in the `.mis` |
| library | a script that maps share: here `HunterStdLib.cs`, the whole game mode |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| trigger | an area that tells the script when a vehicle enters or leaves it |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| nav point | a point on the map that players can navigate to |
| player ID, vehicle ID | two different numbers: one for the player, one for the vehicle they drive |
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

You can skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## What it does

1. A vehicle dies. It drops one new flag, and all the flags it was carrying.
2. Any player drives over a flag and picks it up.
3. That player drives through the Nexus. The flags are gone, and the player gets points.

A kill gives 1 point as well. The library has no winning score: the match runs until the server's time limit ends it.

### What flags are worth

The more flags you hand in at once, the more each is worth: the first counts 1, the second 2, and so on.

| Flags | 1 | 2 | 4 | 5 | 8 | 12 |
|---|---|---|---|---|---|---|
| Points | 1 | 3 | 10 | 15 | 36 | 78 |

### Hoarders and yard sales

- **Hoarder:** a player with 8 flags or more. Their vehicle gets the marking that stock uses for a flag carrier. A nav
  point moves to them each time they take a flag.
- **Yard sale:** 12 or more flags dropped by one vehicle. Everyone gets a message, and a nav point marks the place for
  150 seconds.

### Camping

The library acts against vehicles that stay near the Nexus. After 40 seconds in the zone, the player gets a warning
every 3 seconds. After 60 seconds, the vehicle takes 500 damage a second and the screen flashes red. Once the vehicle
has left, the count slowly goes down again.

### Greed and hoard mode

Both are switches. A map or a server can turn on either one, or both.

| Mode | What changes |
|---|---|
| greed | nobody can hand in fewer than 5 flags |
| hoard | the Nexus is shut from 10 minutes before the end until 4 minutes before the end |

Hoard mode needs a time limit. With a limit of 40 minutes, the Nexus is shut from minute 30 to minute 36.

### Team Hunter

- **Passing flags:** scan a team-mate, and they get all your flags.
- **Team score:** every point a player gets is added to the team's score too.
- **Killing a team-mate** gives no point, and everyone is told who "turned traitor". Nothing else happens to the
  killer: see [Known problems](#problems-in-play).

### The scoreboard

| Board | Columns |
|---|---|
| Players, Hunter | Squad, Score, Flags (now carried), Kills, Deaths |
| Players, Team Hunter | the same, with Team in front |
| Teams | Score, Players, Kills, Deaths |

<details>
<summary>Evidence and details</summary>

All from `HunterStdLib.cs` [C]; the port and its rules are described in `Hunter_Readme.txt` [C].

- **Points:** `flagsToPoints()` returns `%flags * (%flags + 1) / 2`.
- **Leaving counts as dying.** A player who leaves the server has their vehicle destroyed [R, 1.003r and 1.000], so
  their flags are dropped. The readme says the same of leaving and respawning.
- **Where flags land:** the new flag at the wreck, the carried ones scattered around it, up to 100 meters away.
- **A flag's colour** is that of the destroyed vehicle's team.
- **Yard sale:** the 12 include the new flag, so 11 carried flags are enough.
- **Hoarder:** `setVehicleSpecialIdentity()` and the nav point `navHoard`. Both go when the player has fewer than 8.
- **Camping:** the count goes up by 1 at each contact with the `camper` trigger. It starts to fall 5 seconds after the
  vehicle leaves, by 1 every 2 seconds.
- **Time limit:** 0 and 1440 minutes both count as "no limit" (`isTimeLimit()`). Hoard mode then does nothing.
- **Reset:** all scores go back to 0 when the first player enters the map, and a player's score when they join.
- `getFlagsCapped()` and `getTeamFlagsCapped()` count the flags handed in, but no scoreboard column shows them.

</details>

## The files

Hunter comes in `hunter.zip`. The files are not included with this page. The zip has no folders inside, so you sort
them yourself:

| File | What it is | Where it goes |
|---|---|---|
| `HunterStdLib.cs` | the library, the whole game mode | `multiplayer\` |
| `HUNT_*.cs`, `HUNT_*.mis` | six maps | `multiplayer\` |
| `Server_Hunt_FFA.cs` | server file for Hunter | the game folder |
| `Server_Hunt_Team_Hoard.cs` | server file for Team Hunter, always in hoard mode | the game folder |
| `Hunter_Readme.txt` | overview, two known bugs, the rules | anywhere |

**Two more scripts are needed, and the zip does not hold them:**

| File | By | Needed for |
|---|---|---|
| `TrigonometryStdLib.cs` | Com. Sentinal [M.I.B.] | scattering dropped flags |
| `serverRandomizer.cs` | dun_Starscaper | playing the maps in random order. Both server files load it |

`TrigonometryStdLib.cs` is in `TrigonometryStdLib.zip` and in the M.I.B. map packs. `serverRandomizer.cs` was given
out as a file of its own.

**The maps**

| Map | Modes switched on | Extras in its script |
|---|---|---|
| `HUNT_Heavens_Peak` | none | healing pad functions that its `.mis` does not use |
| `HUNT_Fear_in_Isolation` | none | none |
| `HUNT_Cold_Titan_Night` | none | the Nexus beam changes instead of vanishing; two hidden turrets; the same unused pad functions |
| `HUNT_Circular_Logic` | greed | in team play, two pads hand turrets to the user's team |
| `HUNT_Requiem_for_Gen_Lanz` | hoard | teleporters, exploding containers |
| `HUNT_Broadside` | none | [does not work](#maps-and-missing-files) |

All six use terrain that comes with the game.

<details>
<summary>Evidence and details</summary>

- `HunterStdLib.cs` line 30 is `exec("trigonometryStdLib.cs");`. `sin()` and `cos()` in `dumpFlags()` come from there.
- Five maps use the terrain of the stock map with the same name (`DM_`, or `CTF_` for `Circular_Logic`).
  `HUNT_Broadside` uses that of the campaign mission `cd1`.
- Dates inside the zip: the library 13 August 2005, the maps' `.mis` files 2003 and 2004, the readme 4 July 2007.

sha256 (a number that tells you whether you have the same file):

```
da56ce2d85a61dd716d8aade46b73ebf64092300521089b6d30536816ab2625a  HunterStdLib.cs            08/13/2005
eeaa5b6104ae5412c4aee9b4605252a9a95c7f2bb34ac2b18e7a11de4bc484c4  Server_Hunt_FFA.cs
1e3e6886cfd49186223560b9f7936946fc3699c59ca7932f5555f0d2e0e8d4e6  Server_Hunt_Team_Hoard.cs
0d7311fdaef8881431694099133cdd29d031b9fd581e26c811bdbb526dd329b2  TrigonometryStdLib.cs      version 2.1
4b8737d60ffa12328edc5e156393741dba0f46bada40098d5dca09f6e1ed47c3  serverRandomizer.cs        2.0
```

</details>

## Installing and running

The readme has no installing steps. These follow from what the files load:

1. Put `HunterStdLib.cs`, `TrigonometryStdLib.cs` and the `HUNT_` maps into `multiplayer\`.
2. Put the two server files into the game folder.
3. Put `serverRandomizer.cs` into `scripts\`. Without it, the maps run in the order of the list.
4. Open the server file you want, and set the name, the password and the number of players.
5. Start the server with that file:

   ```
   Starsiege.exe -s Server_Hunt_FFA.cs
   ```

**The server file decides whether you get Hunter or Team Hunter**, by one line: `$server::TeamPlay = false;` or
`true`. More on dedicated servers is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

You can also host from the game's menu. The Create Game screen then lets you choose team play.

| | `Server_Hunt_FFA.cs` | `Server_Hunt_Team_Hoard.cs` |
|---|---|---|
| Game | Hunter | Team Hunter |
| Hoard mode | as each map says | always on |
| Teams | none | Blue and Purple |
| Players, time | 16, 40 minutes | 16, 40 minutes |
| Maps | five, without `HUNT_Broadside` | the same five |

**Change the server's name in the right line.** Each file sets `$server::Hostname` twice, and only the last line
counts.

### Players and personal data

**What players need.** The files do not say whether a player needs the map files. As a general rule, on a terrain that
came with the game they do not. The mod has no script for the player's side.

**Your server's log can hold names and addresses.** If `$missionLogFile` is set, the library's calls write them to
that file:

- each join and each leave: name and address
- each kill: both names and both addresses
- the final scores: every player's name and address

Take care when you share it. If `$missionLogFile` is empty, nothing is written.

<details>
<summary>Evidence and details</summary>

- `serverRandomizer.cs` says to execute it "at the end of a dedicated server file"; both files do. It shuffles
  `$MissionCycling::Stage0` and the rest at each server start.
- Both files also load `serverLocation`, a stock file that sets `$Location` [S].
- Both allow every component and weapon, and the vehicles of the stock `defaultVehicles.cs`.
- A dedicated server does not run a map's `setDefaultMissionOptions()` [R, 1.004; E, 1.000 and 1.004]. So the team
  lines in the maps count only for the Create Game screen.
- The log functions are stock: `player::onAddLog()`, `player::onRemoveLog()`, `vehicle::onDestroyedLog()` and
  `logStandardMissionEnd()` in `missionStdLib.cs` [S]. The library adds lines for flags dropped and captured, and for
  the hoard period.

</details>

## Making a map for it

**Start from a map that works.** `HUNT_Heavens_Peak` is a good choice: it has all the parts, and its script adds
little.

1. Copy `HUNT_Heavens_Peak.mis` and `.cs`, and give both copies the same new name, such as `HUNT_My_Map`.
2. In the `.cs`, set `$missionName` to that name.
3. Open the map in the mission editor and change what you like. Keep the groups `Nexus` and `Templates`.
4. If you move the Nexus, move everything in its group together.
5. Choose greed and hoard mode in the `.cs`.
6. Add the map to your server file, above the line that loads `serverRandomizer.cs`. The files use the numbers 0 to 4,
   so the next one is `$MissionCycling::Stage5 = "HUNT_My_Map";`.

The tool `tools/cs_gen.py` can write the `.cs` for you: see [`CS_GEN.md`](../CS_GEN.md), section 20. It does not make the `.mis`.

### What the `.mis` must hold

There are two groups directly in `MissionGroup`. **`Templates`** holds the things that the script copies during play.
In the shipped maps they stand out of the way, at a height below zero:

| Object in `Templates` | What it is |
|---|---|
| `Contact` | trigger, 2 x 2 x 5, script class `flag` |
| `yellowFlag`, `blueFlag`, `redFlag`, `purpleFlag` | one flag of each colour |
| `navYard` | nav point for a yard sale, label "King's Area" |
| `navHoard` | nav point for a hoarder, label "Convoy" |

**`Nexus`** holds the place where flags are handed in. Its parts belong at one spot, some higher than others:

| Object in `Nexus` | What it is |
|---|---|
| `NexusBeam` | an effect that vehicles can drive through. The script hides it while the Nexus is shut |
| `navNexus` | nav point, label "Nav Alpha" |
| a small trigger, any name | script class `nexus`: here the flags become points |
| a large trigger, any name | script class `camper`, 400 x 400 x 400, "Is Sphere" on, contact rate 1: the camping zone. It reaches 200 meters each way from its middle |

**The contact rate matters.** It sets how often the trigger reports a vehicle inside it. With 1, the library's camping
times are in seconds.

Drop points and healing pads are up to you. The shipped maps use the stock pads.

<details>
<summary>Evidence and details</summary>

The list is from the head of `HunterStdLib.cs` (lines 18-27) and was compared with the six `.mis` files [C]. The
labels and the contact rate agree too. A label is stored as a number, whose text is in the stock
`Mission.Strings.cs` [S].

- **Five maps have all of it. `HUNT_Broadside.mis` has neither group.**
- The `nexus` trigger differs from map to map: from 5 x 5 x 20 to 30 x 30 x 30. Three maps use 10 x 50 x 30.
- In the shipped maps it is named `goal`, and the camping trigger `antiCamp`.
- The contact rate is 1 for `antiCamp`, and 0.1 for `goal` and `Contact`, in all five maps.
- The camping trigger is 400 x 400 x 400 with "Is Sphere" on in four maps. A trigger ends at its box, round or not, so
  the zone reaches 200 meters each way from its middle, plus the vehicle's own size [E, 1.004]; not run at this size.
  In a cube "Is Sphere" changes nothing.
- In `HUNT_Requiem_for_Gen_Lanz` "Is Sphere" is off and the box is 600 x 750 x 500, although the head says the trigger
  must be spherical. The middle of that box is about 270 meters from the beam. The beam is still inside it.
- The flag shapes are `team1.dts` (yellow), `team2.dts` (blue), `team3.dts` (red) and `team4.dts` (purple).
- The beam is `fx_tele_t.dts` in three maps, `fx_elec.dts` in `HUNT_Circular_Logic` and `cin_beam.DTS` in
  `HUNT_Cold_Titan_Night`. An object named `husk` stands at the same place; no script uses that name.

</details>

### What the map's `.cs` must do

The order matters: first the two switches, then the two `exec` lines, then your own functions. From
`HUNT_Fear_in_Isolation.cs` (dun_Starscaper), shortened where marked:

```
$missionName = "HUNT_Fear_in_Isolation";

$GreedEnabled = false;      //Whether game run under greed mode
$HoardEnabled = false;      //Whether game run under hoard mode

exec("multiplayerStdLib.cs");
exec("HunterStdLib.cs");

function setDefaultMissionOptions()
{
	$server::TeamPlay = false;
	$server::AllowDeathmatch = true;
	$server::AllowTeamPlay = true;	
	// ... the four $server::AllowTeam lines
}

function onMissionLoad()
{
	plutoSounds();
  cdAudioCycle("Purge", "Newtech", "SS4", "SS3"); 
}
```

- **Always write both switches,** even when they are `false`. Otherwise your map can keep the mode of the map before
  it.
- **Load `HunterStdLib.cs` last.** Both libraries define `vehicle::onDestroyed()`, and the later one counts.
- **Do not load `DMstdLib.cs` or `CTFstdLib.cs`.** No Hunter map does. After the Hunter library, they would replace
  parts of it.
- **Put the planet sounds in `onMissionLoad()`.** Stock maps use `onMissionStart()`, but that one belongs to the
  library here.
- **Set pad times below the `exec` lines.** `multiplayerStdLib.cs` sets `$padWaitTime` and `$zenWaitTime` itself.

<details>
<summary>Evidence and details</summary>

- **The switches:** the library sets them only when they are empty, and a server keeps its globals from one map to the
  next.
- **Pad times:** `HUNT_Heavens_Peak.cs` and `HUNT_Cold_Titan_Night.cs` set 45 and 90 seconds above the `exec` lines.
  The stock library then sets 40 and 70 (1.004, lines 701-702) [S]. So the ammo pads of both maps recharge in 40
  seconds, and the Zen pads of `HUNT_Heavens_Peak` in 70.
- **Deathmatch and capture the flag:** both stock libraries define `player::onAdd()`, `vehicle::onDestroyed()` and the
  scoreboard [S].

</details>

## Settings

Two switches are set in the map or the server file. All other settings are numbers in the library.

### Greed and hoard mode

| Global | Where | Default | Meaning |
|---|---|---|---|
| `$GreedEnabled` | map, above the `exec` lines | `false` | greed mode for this map |
| `$HoardEnabled` | map, above the `exec` lines | `false` | hoard mode for this map |
| `$server::GreedMode` | server file | not set | greed mode for all maps, whatever they say |
| `$server::HoardMode` | server file | not set | hoard mode for all maps, whatever they say |

The server's value wins as soon as it is set, `false` included. The line in `Server_Hunt_Team_Hoard.cs`:

```
//Force all maps to be played in hoard mode, ignoring their settings
$server::HoardMode =                         true;
```

### The numbers of the game

These are at the top of `HunterStdLib.cs`. The author was still looking for the best values, "so feel free to fiddle".

| Global | Default | Meaning |
|---|---|---|
| `$HoardAmt` | 8 | flags that make a player a hoarder |
| `$YardSize` | 12 | dropped flags that make a yard sale |
| `$YardTime` | 150 | seconds a yard sale stays marked |
| `$GreedAmt` | 5 | fewest flags you can hand in, in greed mode |
| `$HoardStart` | 600 | the Nexus shuts this many seconds before the end |
| `$HoardEnd` | 240 | the Nexus opens again this many seconds before the end |
| `$KillPts` | 1 | points for a kill |
| `$CampWarn` | 40 | seconds near the Nexus before the warnings |
| `$CampFreq` | 3 | seconds between two warnings |
| `$CampKill` | 60 | seconds near the Nexus before the damage |
| `$CampRate` | 500 | damage a second |

**Change them in the library itself.** A value from a server file does not last: the library sets all of them again
each time a map loads it.

**For one map only,** the code allows a value below the `exec` lines. No Hunter map does this, so take it as a
suggestion:

```
exec("HunterStdLib.cs");
$GreedAmt = 3;
setRules();
```

`setRules()` writes the rules text again, so that players read the new number.

<details>
<summary>Evidence and details</summary>

- The next map gets the usual values back, because it loads the library again.
- The seven sound files are globals as well: `$YardSaleSound`, `$HoardStartSound`, `$HoardEndSound`, `$GrabFlagSound`,
  `$FlagPassSound`, `$ScoreSound` and `$MaxScoreSound`.
- `$stealthDetect` has no effect: see [Known problems](#problems-in-play).

</details>

## How it hooks into the game

**A map must not define these functions again,** unless you copy the library's version and add to it. A new one
replaces the library's, and that part of the game stops working.

| Function | What the library does in it |
|---|---|
| `onMissionStart()` | opens the Nexus, resets the scores, starts the timers |
| `onMissionEnd()` | writes the final scores to the log, removes all flags |
| `player::onAdd()`, `player::onRemove()` | welcome text, score at 0, log lines |
| `vehicle::onAdd()` | flags at 0, the timers on the player's screen, the Nexus nav point |
| `vehicle::onDestroyed()` | drops flags, gives the point, writes the death message |
| `vehicle::onScan()` | passes flags to a team-mate |
| `flag::`, `nexus::` and `camper::trigger::` functions | picking up, handing in, camping |
| `setRules()`, `initScoreBoard()`, `getPlayerScore()`, `getTeamScore()` | rules text, scoreboard |

`onMissionLoad()` is free for your map.

### Functions you can use or replace

| Function | What it is for |
|---|---|
| `setNexus(%status)` | opens (`true`) or shuts (`false`) the Nexus |
| `getFlags(%veh, %amt)`, `loseFlags(%veh, %amt)` | give flags to a vehicle, or take them away |
| `makeFlag(%team, %x, %y)` | puts a flag on the ground |
| `incrementScore(%player, %amount)` | adds points to a player, and to the team in team play |

`%veh` is a vehicle ID and `%player` a player ID.

`HUNT_Cold_Titan_Night.cs` replaces one of them, to change the look of the shut Nexus. The function stands below the
`exec` lines and still sets `$NexusOnline`, which the scoring asks for. It needs a second beam, `badBeam`, in the
group `Nexus`:

```
//Special nexus functionality -- beam goes blue/red instead of appearing/disappearing
function setNexus(%status)
{
  playAnimSequence(getObjectID("MissionGroup\\Nexus\\NexusBeam"), 0, %status);
  playAnimSequence(getObjectID("MissionGroup\\Nexus\\badBeam"),   0, %status);
  $NexusOnline = %status;
}
```

### What is lost from the stock game

- **The punishment for team kills.** The stock function warns, destroys and later kicks a player who kills a
  team-mate. The library's version does not call it.
- **The scan report.** The stock text for scanning a vehicle is not shown, in either game.

<details>
<summary>Evidence and details</summary>

- The library replaces `vehicle::onDestroyed()` and `player::onRemove()` of `multiplayerStdLib.cs`, and
  `onMissionStart()`, `onMissionEnd()`, `vehicle::onAdd()` and `vehicle::onScan()` of `missionStdLib.cs` [S].
- The stock team-kill function is `antiTeamKill()` in `multiplayerStdLib.cs` [S].
- The stock `player::onRemove()` frees the healing pad of a player who leaves. Its comment asks every script that
  replaces the function to keep that code; the Hunter library does not. The pad still recharges on its own timer [S].
- The stock `vehicle::onAttacked()` stays. It acts against team hits only if `$enableTeamHittingPenalty` is `True`
  [S].
- The mod uses no remote commands.

</details>

## Techniques worth knowing

This section is for people who write scripts. All pieces are from `HunterStdLib.cs` (dun_Starscaper).

### Copy an object that waits in the `.mis`

The script does not build a flag. It copies one that was made in the mission editor. The copy keeps its script class,
so the trigger works at once:

```
function copyObject(%object, %name)
{
   storeObject(%object, "copyObject.tmp");
   if(%name == "")
   {
      %copy = loadObject(getObjectName(%object), "copyObject.tmp");
   }
   // ... with a name: the same, under that name
   addToSet("MissionCleanup", %copy);
   return %copy;
}
```

Every copy goes into the group `MissionCleanup`. `onMissionEnd()` empties that group, and all flags are gone.

### One message after many events

A player can take five flags in two seconds. The library reports the number once, when no new flag has come for 5
seconds:

```
function notifyFlagCount(%who)
{
  dataStore(%who, "LastFlag", getSimTime());
  schedule("announceFlagCount(" @ %who @ ");", 5);
}
```

`announceFlagCount()` compares the time with `LastFlag`. If a later flag has come, it stops: a later call will speak.

### A map's wish, a server's rule

The server's setting counts if there is one, and the map's if not. One function answers the question everywhere:

```
function isHoardModeEnabled()
{
  if($server::HoardMode == "")
    return $HoardEnabled;
  else
    return $server::HoardMode;
}
```

<details>
<summary>Evidence and details</summary>

- A copy made with `storeObject()` and `loadObject()` works like the original trigger [R, 1.004 and 1.000].
- `copyObject()` writes the file `copyObject.tmp` each time. One flag takes two copies: the flag and its trigger.
- `getSimTime()` is used because it has fractions of a second. The author's comment: "Need to use decimal time to
  resolve closely spaced flag grabs".

</details>

## Known problems

The first two under "Problems in play" are stated by the author. The others were read in the files.

### Maps and missing files

- **`HUNT_Broadside` does not work as a Hunter map.** Its `.mis` has no `Nexus` and no `Templates`. So there are no
  flags to copy and no place to score. Leave it out of your list, as both server files do.
- **Without `TrigonometryStdLib.cs`,** dropped flags are not scattered. By the code, they all land at the wreck.
- **`HUNT_Requiem_for_Gen_Lanz` loses its own rules text.** The map writes one that names its teleporters. When a
  player joins an empty server, the library writes the standard text over it.

### Problems in play

- **Flags can end up inside buildings,** where nobody can reach them. The author does not expect that this can be
  fixed.
- **The nav point of a hoarder is easy to miss.** It appears among the others, and is not made the active one.
- **Killing a team-mate has no penalty.** The library damages the vehicle that is already destroyed, not the killer's.
- **The check for hidden names does nothing.** It was meant to announce players whose name begins with `/`.
- **Scanning a team-mate with no flags** still tells everyone that you "passed 0 flags".
- **AI vehicles are not foreseen.** If an AI vehicle takes a flag or enters the Nexus, the sound or message meant for
  one player goes to everyone.

### Problems with server settings

- **Hoard mode needs a time limit of more than 10 and a half minutes.** The library does not check this. With a
  shorter limit, the start of the hoard period would lie before the start of the match.
- **`$Location` never shows in the server's name.** The files build a name with it, and the next line replaces that
  name.

<details>
<summary>Evidence and details</summary>

- **Team kills:** line 314 is `damageObject(%destroyee, 30000);`. To bring the stock punishment back, that line could
  read `antiTeamKill(%destroyer);`. This is a suggestion; no known copy has it.
- **Hidden names:** lines 59-62 and 84-85 read `%player`, which is never set there; the parameter is `%who`. With
  `%who` in its place the check would read the right name. This too is a suggestion.
- **`sin()` and `cos()`** without their library are unknown commands [R, 1.004, 1.003r and 1.000]. Such a call returns
  `False` [E], which counts as 0 in the sum.
- **Rules text:** `player::onAdd()` calls `setRules()` when the player count is 1.
- **AI:** `PlayerManager::vehicleIDToPlayerNum()` gives 0 for an AI vehicle, and `say(0, ...)` speaks to everyone. The
  camping code does check for 0.
- **Hoard mode:** `onMissionStart()` schedules the first announcement at the time limit minus 630 seconds. What a
  negative time does is not known.
- **The welcome text** shows the author's e-mail address of 2005 to each player who joins.

</details>

## Credits and sources

| Who | What |
|---|---|
| dun_Starscaper | the library, the maps' scripts, the server files, the readme, `serverRandomizer.cs` |
| Com. Sentinal [M.I.B.] | `TrigonometryStdLib.cs` |

The welcome text says that Hunter and Team Hunter were "developed by Sierra for Tribes 2".

<details>
<summary>Files read for this page</summary>

- All 16 files of `hunter.zip`: the scripts and the readme in full, the `.mis` files by their object lists.
- `TrigonometryStdLib.cs` 2.1 (its head, `sin()` and `cos()`) and `serverRandomizer.cs` 2.0.
- Stock `stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs` and `serverLocation.cs`.

</details>

## How we know

This page was read in the mod's scripts, readme and `.mis` files. Nothing was checked in a running game. Line numbers
are those of `HunterStdLib.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme: here the mod's own files |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game, made for another purpose than this mod |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the mod's own files too |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
