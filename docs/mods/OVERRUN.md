# Overrun

Overrun is a cooperative game mode for Starsiege multiplayer: the human players hold a base together while waves
(groups) of computer-driven vehicles drop around it. It was made by Orogogus, [OF] Pincushion and SDS Dolf Kooz.

You can do two things with it:

- **Play it on a server.** You need the mod's files and a few settings:
  [Installing and running](#installing-and-running).
- **Build a map for it.** You need a mission file and a script of about 25 lines:
  [Making a map for it](#making-a-map-for-it).

The version described here is **3.5** (Mar 17, 2000). Everything below was read in the mod's scripts. It is not a
report of play.

### Before you start

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script of ready-made functions that other scripts load. Overrun's is `OVStdLib.cs` |
| `exec("file.cs");` | loads another script |
| stock | made by Dynamix and part of the game as sold |
| dedicated server | a server started on its own, with nobody playing on it |
| AI | a vehicle driven by the computer |
| to drop | to arrive on the map |
| attacker | an AI that Overrun drops, always on the red team |
| structure | a building or another fixed object on the map |
| target | what the attackers go for: a player's vehicle, or a structure with the script class `target` |
| trigger | a zone that runs script when a vehicle enters or leaves it |
| Zen pad | a pad on the ground. In Overrun, one is the start pad |
| nav point | a named point on the map |
| script class | a word given to an object in the mission editor; it picks the object's functions |
| callback | a function the game calls when something happens, such as `onMissionLoad()` |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the game's numbers for one player and for one vehicle on the map |
| vehicle type number | the number of a kind of vehicle |
| dot-operator variable | a value kept on a player or an object, such as `%player.OVscore` |

### What is where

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

You can skip **Evidence and details** on a first read: it holds exact numbers, versions and sources.

### Where the mod comes from

Orogogus wrote the first version. Pincushion made it a library that any map can load.

<details>
<summary>Evidence and details</summary>

- The head of the library calls it "Standard library for Starsiege Overrun".
- Orogogus wrote the first version as a single map script (`Overrun.cs`, "LAST UPDATED: 3:41 PM 1/30/00"), after an
  idea of Super Monkey's.
- Pincushion turned it into a library in February 2000.
- The head of 3.5 reads "Authors: Orogogus, [OF] Pincushion, SDS Dolf Kooz".
- A later 3.51 carries edits by dun_Starscaper dated 09/17/2004 and 09/25/2004.
- Line numbers on this page are those of `OVStdLib.cs` 3.5.

</details>

## What it does

One game goes like this:

1. All players are on the purple team.
2. A player drives onto the start pad. A countdown of 15 seconds begins.
3. The first wave drops 5 seconds after the countdown ends.
4. More waves follow. They grow bigger and come faster.
5. The game ends when the last living player falls.

**The code has no way to win.** Losing every building does not end the game either.

### The start

If every vehicle leaves the start trigger during the countdown, the start is aborted.

Some maps have **direction posts**, one for each side (north, east, south, west). Scan a post before the game starts to
turn the drops from that side off. If they are off, scanning it turns them on.

<details>
<summary>Evidence and details</summary>

- The trigger is named `Starter`. At the end of the countdown the start pad, its trigger and the direction posts are
  deleted.
- A side turned on with a post gets the weight 1, whatever the map had set.
- A diagonal zone goes on only when both sides next to it are on, and off only when both are off.

The state of a game is kept in `$OVmode`:

| `$OVmode` | Meaning | Set by |
|---|---|---|
| 0 | waiting for a player to step on the start pad | `OVMissionLoad()`, or an aborted countdown |
| 1 | countdown | `starter::trigger::onEnter()` |
| 2 | game under way | `decrementCountdown()` |
| 3 | game over | `vehicle::onDestroyed()`, when no living player is left |

</details>

### Waves and attackers

| What | In 3.5 |
|---|---|
| Attackers per wave | 2, 2, 3, 3, 4, 4, 5 and so on |
| Time to the next wave | 55 seconds after the first, 5 less each time, down to 30 |
| Where they drop | in eight directions around the base, a little closer with each wave |
| Most attackers alive at once | the server's `$OVmaxAttackers`. None is made while that many are alive |

- Each attacker is picked at random from a table of vehicles.
- It attacks the *nearest* target: a living player's vehicle, or a building with the script class `target`.
- An attacker that does not move for some time destroys itself.
- While the building named `radar` stands, players are told where each drop came down. Its loss ends the reports.

<details>
<summary>Evidence and details</summary>

**Waves**

- `OVNextWave()` drops a wave and schedules the next one.
- Attackers per wave: `floor(2 + wave / 2)`, worked out after each wave.
- Each wave picks spots in circles of 500 m radius. The centres of the circles lie in eight directions from the nav
  point `NavPurple`: 1500 m out in the first wave, 50 m closer in each later one, down to 1200 m.
- An attacker gets its first order 10 to 12 seconds after it was made.

**Attackers**

- Each is a red vehicle picked at random, by weight, from a table of vehicle ids (`$OVtech`, `$OVfreq`), and landed by
  `dropPod()`.
- All fly one pilot, `Pilot Reaper` (id 28).
- The target list holds the living players' vehicles and every structure of script class `target`.
- An attacker gets a new order when its target is destroyed, and in one out of eight of the checks made on it every 10
  seconds.
- An attacker that has not moved at all at three checks in a row is destroyed with the message "One of the 'brids
  self-destructed." The word for the attackers follows `$OVattackerTech`.

**Radar**

- The players are told distance and direction of each drop, seen from `NavPurple`, 4 to 8 seconds after it. The
  message has the form "Radar reports a drop 1480m to the north."

</details>

### Rules for players

- **You have one life.** Die during the game, or join after the start, and any later vehicle of yours is destroyed
  after 3 seconds: "Sorry, you can't join until the next game."
- **Before the start you may drop again**, after a self-destruct or a return to the vehicle bay.
- **A team killer is kicked at once, with no warning.** The player who was killed may drop again.
- **Do not go far from the base.** More than 1850 m from the nav point `NavPurple` you are warned of a mine field.
  Beyond 2000 m your vehicle is destroyed.
- **You are always purple.** A human vehicle on another team is set to purple and dropped again.

<details>
<summary>Evidence and details</summary>

- Purple: done in `vehicle::onAdd()`, for every human vehicle.
- Mine field: `OVChickenCheck()`, every 5 seconds.

</details>

### The end and the score

When the last living player falls, everyone is told how long the attack lasted and how many attackers were destroyed.
The mission ends 10 seconds later.

A destroyed attacker is worth 2 to 6 points, by vehicle type. The Score column shows these points. Kills and Deaths
are the game's own counts.

<details>
<summary>Evidence and details</summary>

- The library ends the mission with `missionEndConditionMet()`.
- Points are in the table `$OVpts`: 2 for a Metagen Seeker, 3 for a Seeker or a Bolo, 6 for an Apocalypse or an
  Executioner.
- The artillery vehicles of `$OVuseArty` have no entry in the table and score nothing.
- The Score column is `getPlayerScore()`, which returns `%player.OVscore`.

</details>

## The files

The mod's files are **not included** with this document. They were given out in zips.

| File | What it is | Where it goes |
|---|---|---|
| `OVStdLib.cs` | the library | the server's `multiplayer` folder |
| `Server_OV.cs` | a dedicated server's settings, "Version: 3.5" | the game folder, beside the exe |
| `OV_<Name>.cs`, `OV_<Name>.mis` | one map: script and mission | the `multiplayer` folder |
| `Overrun.cs`, `Overrun.mis` | Orogogus's original; does not use the library | the `multiplayer` folder |

Zips seen. The first four have all you need to run a server:

| Zip | Holds |
|---|---|
| `overrun35.zip` | library, server file and 12 maps |
| `overrun_map.zip` | library, server file, 17 maps and the original `Overrun` map |
| `sshmaps.zip` | the same as `overrun_map.zip`, among many other maps |
| `starsparkle2.zip` | library, server file and 13 maps, `OV_City_on_the_Edge` among them |
| `OVStdLib32.zip` to `OVStdLib35.zip` | the library alone |
| `killinov.zip` | the five maps of Killin is fun, without the library |

### Versions of the library

**Use 3.5.** It is the version every map pack carries. All five versions seen ask the same of a map script.

| Version | Date in the file | In short |
|---|---|---|
| 3.2 | Feb 15, 2000 | the oldest copy seen |
| 3.3 | Feb 26, 2000 | a team killer is kicked at once |
| 3.4 | Mar 02, 2000 | attackers that stand still destroy themselves |
| **3.5** | Mar 17, 2000 | players are forced to purple; maps may have AI of their own |
| 3.51 | 09/25/2004 (edit note) | no rule of play changed. Found alone, with no map |

<details>
<summary>Evidence and details</summary>

**What changed**

- **3.3:** a team killer is kicked at once instead of the stock `antiTeamKill()` ("too lenient"); the victim may
  return.
- **3.4:** attackers that stand still destroy themselves; the library's own cap on attackers goes from 2.5 to 3 times
  `$server::MaxPlayers`.
- **3.5:**
  - new orders are given from the target list, not from `vehicle::onMessage()`
  - players are forced to purple
  - the join refusal waits 3 seconds
  - an AI vehicle placed in the `.mis` is no longer counted as an attacker when it dies
  - more debug messages
- **3.51:**
  - Messages go to separate `say()` channels "to prevent interference": `$OVOutChannel` 10, `$RadarChannel` and
    `$GameMessageChannel` 11, `$BattleCryChannel` 12, ambient sounds on a random channel from 100 to 200.
  - A new attacker is parked far off at 10000, 10000, -5000 until its pod falls, up to 4 seconds later, so that it is
    not seen before it drops.
  - The search for a target reaches 29999 m instead of 9999 m.

**The sha256 of each copy**

| Version | sha256 |
|---|---|
| 3.2 | `e9ab438ea2e06ef2cf20767666564c036a3d8fbed7942a8834ff6db9b9b81df8` |
| 3.3 | `72a228e0fffbf87c5e4706c6ac1015cc829c0241116a46922f3f93bd3c7557c8` |
| 3.4 | `fdc2d6d39c86e9bb51055c9ec495b33e671b6378ef39f5116a2cf33441f869bc` |
| **3.5** | `bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4` |
| 3.51 | `d3ac15df628dd29e17e72a5cf9eee9568b86e5aceb318c8440d2078c0516789f` |

**Earlier versions.** Forum posts by Pincushion name 2.0 (Feb 9, 2000), 3.0 (Feb 10) and 3.1 (Feb 11). No copy of them
was seen.

</details>

## Installing and running

1. Put `OVStdLib.cs` and the maps (`.cs` and `.mis`) in the server's `multiplayer` folder.
2. Put `Server_OV.cs` in the game folder.
3. Open `Server_OV.cs` in a text editor. Set the host name, the password, the player limit and the map list.
4. Start the dedicated server with `Starsiege.exe -s Server_OV.cs`.

[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) says more about dedicated servers.

These are lines of `Server_OV.cs` as it comes. They are among those you edit in step 3.
Its comments are left out, and so is the rest of the map list:

```
$server::Hostname = "Overrun";
$server::Password = "";
$server::MaxPlayers = 4;
$MissionCycling::Stage0 = "OV_01011101";
$MissionCycling::Stage1 = "OV_Permafrost";
$server::Mission = $MissionCycling::Stage9;
```

The last line names the map that is played first. As the file comes, that is `OV_SnowValley`.

**The maps use terrain that comes with the game.** The zips hold none. The server needs those stock files too:
13 of the 17 maps use a campaign terrain.

**Be careful with the number of attackers.** The file's own comment: "Too few AI and the human players will never be
overrun, too many AI and you'll overload the server CPU."

**Players need no script.** All the code runs on the server. The mod's files do not say whether a player needs the
`.mis`.

<details>
<summary>Evidence and details</summary>

- The zips have no readme for the library. These steps come from the heads and comments of the files. The heads of
  most maps say "It requires multiplayer/OVStdLib.cs."
- All 17 maps name a stock terrain, and 13 of them a campaign terrain (`campaign\human\...` or
  `campaign\Cybrid (Advanced)\...` in the `.mis`).
- `Server_OV.cs` allows 4 players, sets `$OVmaxAttackers = floor(2.5*$server::MaxPlayers);`, allows all components and
  weapons, and lists 11 maps. The first one played is `OV_SnowValley`.
- On whether players need the `.mis`: for another map on a stock terrain a community readme says "only the server
  admin will need the map" (`Read Me.txt` in `starsparkle2.zip`) [C].

</details>

### Hosting without a dedicated server

You can also host an Overrun map from inside the game. The library sets the team options itself when the map script is
run. It leaves the yellow team open and then moves every human to purple.

<details>
<summary>Evidence and details</summary>

- Yellow is open "because non-dedicated server demands 2+ teams" (the library's comment).
- A dedicated server reads the team switches once, at its start [E], so there the values of `Server_OV.cs` count:
  purple only.

</details>

### The log keeps players' addresses

**The library writes each player's name, IP address and port to a file** when they join and when they leave. The file
is `multiplayer\serverlog.txt`. It also gets map loads, game starts and results. The library only adds to the file and
never clears it.

To switch the log off, put this line in the map script, after the `exec` of the library:

```
$OVlogfn = "";
```

<details>
<summary>Evidence and details</summary>

- The address and port are what `getConnection()` returns for the player.

</details>

## Making a map for it

A map is two files: a mission (`.mis`), made in the mission editor, and a script (`.cs`) of the same name. You can
write the script by hand, as below, or let the tool `tools/cs_gen.py` write it ([`CS_GEN.md`](../CS_GEN.md), section 13,
`overrun_map`).

### What the mission file must hold

| Object | What it is for |
|---|---|
| nav point `MissionGroup/purpleBase/NavPurple`, team purple | the middle of the drop zones and of the mine-field check |
| at least 3 structures with script class `target`, team purple | what the attackers go for. Give each a "Short Name": it is shown when the structure falls |
| one of these named `radar` | the drop reports. The name is in lower case, and its script class must be `target` too |
| trigger `MissionGroup/Triggers/Starter`, script class `Starter` | starts the game. The known maps use a trigger 40 to 50 meters wide, "Is Sphere" on. It reaches 20 to 25 meters from its middle |
| Zen pad `MissionGroup/StarterPad` | lies under the trigger |
| drop points for the purple team | where players arrive. The maps have a group `MissionGroup/DropPointGroup4` |
| optional: `MissionGroup/DirPosts/nSpawn`, `sSpawn`, `eSpawn`, `wSpawn` | the direction posts. The script class of each is its own name |

The library's head adds two rules:

- "All targets should be Visible, Sensorable, take 4000-20000 damage, and be Targetable. Never Indestructible."
- "Do NOT make turrets targets. AI will attack them anyway."

<details>
<summary>Evidence and details</summary>

- The list is from the library's head. It leaves out the drop points, but the players need them.
- A radar with another class is a mistake in three known maps: see [Maps](#visible-in-the-code-maps) under Known
  problems.
- `OV_Rebel_Hideaway` gives its five turrets the class `target` all the same.
- In the maps the box of the `Starter` trigger is 40 to 50 meters long each way (`OV_DullWR`: 50 x 50 x 20), with
  "Is Sphere" on. A trigger ends at its box all the same, so it reaches 20 to 25 meters from its middle, plus the
  vehicle's own size [E, 1.004].
- The trigger's class starts the game; the path is used only to delete the trigger at the start. In `OV_Anvil`,
  `OV_SnowValley` and `OV_FortApache` it lies at `MissionGroup/Starter`, so it is not deleted there.
- Of the 17 maps, only `OV_SnowValley` and `OV_DullWR` have direction posts.

</details>

### What the script must do

In this order:

1. Set `$missionName`, *before* the library is loaded.
2. Load the two libraries: `exec("multiplayerStdLib.cs");`, then `exec("OVStdLib.cs");`.
3. Define `onMissionStart()`. It calls `OVMissionStart()`.
4. Define `onMissionLoad()`. It sets `$OVattackerTech` and all eight `$OVdz` values, and *then* calls
   `OVMissionLoad()`.

A whole map script, `OV_EaglesNest.cs` by [OF] Pincushion. Its head and the comments on the values are left out here:

```
$missionName = "OV_EaglesNest";

exec("multiplayerStdLib.cs");
exec("OVStdLib.cs");

function onMissionStart()
{
	temperateSounds();
	OVMissionStart();
}

function onMissionLoad()
{
	cdAudioCycle("Mechsoul", "Purge", "Terror"); 

	$OVattackerTech = 1;

	$OVdz[0]=0; $OVdz[1]=0; $OVdz[2]=1; $OVdz[3]=3;
	$OVdz[4]=6; $OVdz[5]=3; $OVdz[6]=1; $OVdz[7]=0;

	OVMissionLoad();
}
```

- `$OVattackerTech = 1;` makes the attackers Cybrids.
- `$OVdz[0]` is north, and the numbers go round clockwise to `$OVdz[7]`, north-west. A bigger number means more drops
  from there; 0 means none. Here most drops come from the south (`$OVdz[4]`) and none from the north.

<details>
<summary>Evidence and details</summary>

- Why step 1 comes first: the library calls `setRules()` while it loads, and that writes the name into the rules text.
- Why `OVMissionLoad()` comes last in step 4: it adds the `$OVdz` values up.

</details>

### Adding to a map

You can add functions of your own below the `exec` lines. **Use only callbacks that the library does not define.** One
with the same name would replace the library's: see [How it hooks into the game](#how-it-hooks-into-the-game).

You can also add AI defenders. A `Pilot` block holds the settings of one AI pilot, under a number (its id). **Do not
use id 28:** the library has it. Vehicles of your own need version 3.5 or later.

<details>
<summary>Evidence and details</summary>

**Three maps add handlers** the library does not define, below the `exec` lines, and so replace nothing of it:

- `OV_Cauldron.cs`: `teleport::trigger::onContact()` lifts a vehicle onto a platform.
- `OV_DullWR.cs`: `Elevator::Trigger::OnEnter()` does the same for the turret platforms.
- `OV_Permafrost.cs`: `target::structure::onAttacked()`, an event the library leaves free, plays an animation on a
  beam object when the generator or the dish of that beam is attacked.

**One map adds four AI defenders:** `OV_City_on_the_Edge.cs`, adapted by Bumpy Carrot from `OV_SnowValley.cs`.

- They stand in the `.mis` and take their `Pilot` blocks (ids 29 to 32) from the map script.
- They get their `guard` orders in `onMissionStart()`, after `OVMissionStart()`.

**Why 3.5 or later:** in 3.4 and older `vehicle::onDestroyed()` takes every dead AI for one of its attackers and
lowers their count.

</details>

## Settings

Where a setting goes depends on who sets it. In the wrong place it can be overwritten.

| You want to change | Write it in |
|---|---|
| the kind of attackers, and where they drop | the map, in `onMissionLoad()`, before `OVMissionLoad()` |
| the number of attackers at once, or their kind on every map | the server file, `Server_OV.cs` |
| anything else below | the map, on a line *after* `exec("OVStdLib.cs");` |

### Set by the map

| Global | Meaning |
|---|---|
| `$OVattackerTech` | the attackers: 1 Cybrid, 2 human, 3 mixed |
| `$OVdz[0]` to `$OVdz[7]` | how often drops come from N, NE, E, SE, S, SW, W, NW, compared with each other; 0 = none |

Neither has a default: a map must set both. **Set all eight `$OVdz` values.** One left out keeps what the map before
it set. If all are 0 the library sets all to 1.

### Set by the server file

| Global | Value in `Server_OV.cs` | Meaning |
|---|---|---|
| `$OVmaxAttackers` | `floor(2.5*$server::MaxPlayers)` | most attackers alive at one time. Anything below 6 becomes 6 |
| `$OVforceAttackerTech` | 0 | 1, 2 or 3 overrides every map's `$OVattackerTech`; 0 keeps the maps' own |

If `$OVmaxAttackers` is not set, the library uses 3 times `$server::MaxPlayers`.

### Set by the library at every load

A value given in the server file, or in the map before the `exec`, is overwritten. A line after the `exec` counts.
The next Overrun map sets the value back, so put the line in each map you want to change:

```
exec("multiplayerStdLib.cs");
exec("OVStdLib.cs");

$OVsecToStart = 30;    // 30 seconds of countdown instead of 15
```

This example was written for this page and was not run. None of the known maps has such a line.

#### The start and the waves

| Global | Value | Meaning |
|---|---|---|
| `$OVsecToStart` | 15 | countdown on the start pad, seconds |
| `$OVsecToOverrun` | 5 | from the end of the countdown to the first wave, seconds |
| `$OVattackersAtStart` | 2 | attackers in the first wave, and the base of the later ones |
| `$OVmintimeBetweenDrops` | 30 | shortest time between waves, seconds |
| `$OVidleLimit` | 3 | checks without movement before an attacker is destroyed |
| `$OVuseArty` | 0 | 1 = one artillery vehicle is kept among the attackers |

#### Distances, in metres

| Global | Value | Meaning |
|---|---|---|
| `$OVmaxRange` | 1500 | distance of the drop zones' centres in the first wave |
| `$OVminRange` | 1200 | the same distance at the closest |
| `$OVdropRadius` | 500 | radius of a drop zone |
| `$OVchickenRange` | `$OVmaxRange+$OVdropRadius` | beyond this a player is destroyed |

`$OVchickenRange` is worked out while the library loads. If you change `$OVmaxRange` or `$OVdropRadius`, set it as
well.

#### Everything else

| Global | Value | Meaning |
|---|---|---|
| `$server::TimeLimit` | 1440 | minutes |
| `$server::TeamDamage` | true | whether team mates can hurt each other |
| `$OVjoinGameInProgress` | 0 | 1 lets a player who joins during the game play in it |
| `$OVlogfn` | `"multiplayer\\serverlog.txt"` | the log; `""` = none |
| `$OVdebug` | 0 | 1 = debug messages to everyone, and players' vehicles are healed every second |
| `$OVtech[id]` | table | side of each vehicle type number; 0 = never used |
| `$OVpts[id]` | table | points for each vehicle type number |
| `$OVfreq[id]` | table | how often each vehicle type is picked, compared with the others |

<details>
<summary>Evidence and details</summary>

- `$server::TeamDamage`: the text "Team damage is on..." is built during the `exec` and does not follow a later
  change.
- `$OVuseArty`: the artillery vehicle is id 90, or 137 with human attackers.
- `$OVdebug` 1: idle attackers are then only reported, not destroyed.
- The tables `$OVtech`, `$OVpts` and `$OVfreq` are lines 99-154 of the library.

</details>

## How it hooks into the game

A map loads `multiplayerStdLib.cs` and then `OVStdLib.cs`. Where both define a function, Overrun's is in effect,
because the last definition loaded wins. A function written in the map below the `exec` lines replaces Overrun's in
turn. [`READING_SCRIPTS.md`](../READING_SCRIPTS.md) explains how to follow this.

**A map must call** `OVMissionStart()` and `OVMissionLoad()`.

### Functions a map must not define again

Your version would replace the library's. Define one of these only if you copy the library's code into yours.

- `player::onAdd()`, `player::onRemove()`
- `vehicle::onAdd()`, `vehicle::onDestroyed()`, `vehicle::onMessage()`, `vehicle::onScan()`
- `turret::onDestroyed()`
- `target::structure::onAdd()`, `target::structure::onDestroyed()`, `target::structure::onScan()`
- `starter::trigger::onEnter()`, `starter::trigger::onLeave()`
- `nSpawn::structure::onScan()`, and the same for `eSpawn`, `sSpawn`, `wSpawn`
- `setRules()`, `initScoreBoard()`, `getPlayerScore()`, `getTeamScore()`
- its own functions: every `OV...` name, `VehicleType()`, `VehicleTech()`, `decrementCountdown()`, `healPlayer()`

<details>
<summary>Evidence and details</summary>

- `vehicle::onMessage()` is defined only to do nothing: its first line is `return;`.
- `OVMissionStart()` only prints a debug line in 3.5.
- What it replaces of the stock library [S, `multiplayerStdLib.cs`]: `vehicle::onDestroyed()`, which warned a team
  killer before the kick, and `player::onRemove()`.
- The stock `vehicle::onAttacked()` stays in effect, and so do the `PurpleHeal`, `PurpleAmmo` and `PurpleZen` pads.

</details>

### Functions a map can use

| Function | Does |
|---|---|
| `VehicleType(id)` | gives the kind for a vehicle type number: `"Herc"`, `"Tank"`, `"Drone"`, `"Flyer"` or `"Unknown"` |
| `VehicleTech(id)` | gives the side for a vehicle type number: `"C"` (Cybrid), `"H"` (human) or `"?"` |
| `OVdzSum()` | adds up `$OVdz` again; call it after changing a drop zone during a game |
| `OVSpawnAttacker(count)` | drops that many attackers now, up to the cap |
| `OVBearing(dx, dy)` | gives text such as `"1480m to the north"` |
| `OVSetHudTimerAll(time, increment, text, channel)` | shows a timer on the screen (HUD) of every player in the library's list |

<details>
<summary>Evidence and details</summary>

- What `VehicleType()` returns is the class name `newObject()` wants.

**Dot-operator variables the library keeps**

| On | Names |
|---|---|
| a player ID | `OVstate` (`"wait"`, `"alive"`, `"dead"` or `"tked"`), `OVscore`, `OVpix`, `OVIP`, `OVaddTime` |
| an attacker's vehicle ID | `OVvix` (its vehicle type), `OVvictim`, `OVaix`, `OVidle`, `OVx`, `OVy` |
| a target | `OVtix` |

There are no remote commands (`remote...` functions).

</details>

## Techniques worth knowing

This section is for readers who already write scripts. All pieces are from `OVStdLib.cs` 3.5 (Orogogus, [OF]
Pincushion, SDS Dolf Kooz).

### 1. A list whose members know their own place

Each attacker carries its index, so it is taken out without a search: the last one moves into the hole
(`vehicle::onDestroyed()`).

```
		if (%i < ($OVnAttackers-1)) {
			$OVattackers[%i] = $OVattackers[$OVnAttackers-1];
			$OVattackers[%i].OVaix = %i;
		}
		$OVnAttackers--;
```

### 2. A weighted random choice

Draw a number up to the sum of all weights. Then add up the weights until it is reached. `OVSpawnAttacker()` does this
for vehicles, `OVDropAttacker()` for directions:

```
	%rd = RandomInt(1,$OVdzSum);
	%dd = 0;
	for (%i=0;%i<$OVdzN;%i++)
		if ($OVdz[%i]!=0) {
			%dd = %dd + $OVdz[%i];
			if (%rd <= %dd) break;
		}
```

### 3. What must be ready before the map loads goes at the top level

"Top level" means outside any function. The handler that fills the target list runs while the `.mis` is loading,
before `onMissionLoad()`:

```
// These should be in OVMissionLoad() but they must be initialized before
// target::structure::onAdd() is called.  And that happens before
// MissionLoad.
$OVnTargets = 0;
$OVradar = 0;
```

### 4. One script class for many structures

Every target has the class `target`. So one `target::structure::onDestroyed()` serves them all, on any map, whatever
the objects are called.

### 5. A check per vehicle that ends by itself

`OVReviewAI(%vid)` schedules itself again every 10 seconds. But first it tests that the vehicle is still the one in
its slot, and stops when it is not:

```
	%aix = %vid.OVaix;
	if ((%aix >= $OVnAttackers) || ($OVattackers[%aix] != %vid)) {
		# this AI died
		if ($OVdebug) OVOut("--Terminating review for "@%vid);
		return;
	}
```

(One commented-out line is left out here.)

## Known problems

If you run a server, read the first two parts and the one on team kills. If you build a map, read the part on maps as
well.

### Stated by the authors

- **Idle attackers still destroy themselves at times.** An attacker that stands in one place too long does so. One
  cause was a target that is not designated as Targetable.
- **Heal and ammo pads do not slow down when their generators are destroyed,** as they do in the stock library.
  Every target needs the class `target`, so the generators are no longer linked to the pads.
- **Map cycling can hang.** `Server_OV.cs`: "Maybe due to the use of AI a single mission will hang instead of
  cycling."

<details>
<summary>Evidence and details</summary>

- **Idle attackers.** Pincushion, with the release of 3.5: the causes were maps with items "that have Script Class
  "target" but are not designated as Targetable", and a bug in the script. "Even with the fixes AI will still
  self-destruct if they stand in one place too long, but that should happen alot less now."
- **Pads.** Orogogus: since all targets need the class `target`, the `PurpleHeal` and `PurpleAmmo` generators are no
  longer linked to the pads. In the stock library destroying them cuts the pads' rate
  [S, `PurpleHeal::structure::onDestroyed()`]; in Overrun it does not.

</details>

### Visible in the code: servers and players

- **Do not mix Overrun with other modes in one map cycle.** A player who joined on another mode's map is shut out when
  an Overrun map comes up, until they leave and join again.
- **Let Overrun end its own games.** If the map is changed during a game in another way, the players' states are not
  reset. One who was dead is shut out on the next Overrun map. One who was alive is not counted among the living
  players there, and their vehicle is not in the target list.
- **One copy of `OV_Venus.cs` shuts players out.** It is the one in `overrun_map.zip` and `sshmaps.zip` (1569 bytes).
  Use the copy in `overrun35.zip` or `starsparkle2.zip` (1254 bytes).
- **The Score column runs on from map to map,** while Kills and Deaths start again.
- **Leaving the start pad in the last second is too late.** "Overrun aborted." is shown and the game starts anyway.

<details>
<summary>Evidence and details</summary>

- **Mixed cycles.** The player has met the other mode's `player::onAdd()`, not Overrun's, and `player::onAdd()` does
  not run again at a map change [R]. `Server_OV.cs` lists Overrun maps only.
- **A map change that is not Overrun's own.** Only `OVEnd()` sets the players back to `"wait"`. A player who was alive
  stays `"alive"`: on the next Overrun map their vehicle is entered neither in the target list nor in the count of
  living players. One who was dead stays `"dead"` and is shut out.
- **`OV_Venus.cs`.** The 1569-byte copy ends with a `player::onAdd()` of its own, a greeting. It replaces the
  library's, so a player who joins on that map gets no `OVstate`, and `vehicle::onAdd()` treats them as a late joiner:
  their vehicle is destroyed after 3 seconds, even before the start. The 1254-byte copy has no such function.
- **Score.** `OVscore` is set to 0 only when a player joins. The game's own Kills and Deaths start again at each map
  [S, `serverResetScores()` in `loadMission()`, `stdlib.cs`; R].
- **The late abort.** `decrementCountdown()` tests `$OVmode` only before it schedules itself again, not when the count
  reaches 0. Leaving and coming back between two of its one-second steps leaves the old countdown running beside the
  new one, so the game starts earlier than the timer shows.

</details>

### Visible in the code: maps

- **A radar with the wrong class is no radar.** Its name must be `radar` and its script class `target`. With another
  class there are no drop reports, and the attackers do not count it as a target.
- **`OV_Final_Battle.cs` shows the wrong map name** in its rules text.

<details>
<summary>Evidence and details</summary>

- **Radar.** Only `target::structure::onAdd()` looks for the name `radar`. In `OV_Becks_Last_Stand.mis`,
  `OV_Escape_From_Titan.mis` and `OV_Final_Battle.mis` the radar has the script class `radar` or `Radar`, so the
  library never finds it. With the class `target` the library finds it. Killin is fun, their author, wrote in March
  2000: "I think the radar doesn't work on Beck's Last Stand."
- **Mission name.** `OV_Final_Battle.cs` sets `$missionName = "OV_Circular_Logic";`.

</details>

### Visible in the code: team kills

- **A team mate's stray hit can become a team kill.** If a team mate hit you last and the mine field then destroys
  you, the team mate is kicked.
- **A team kill by a turret or an AI defender** is handled like one by a player. What the kick then does is not known.
- **The hosting player is not spared** from the kick, as they are in the stock library.

<details>
<summary>Evidence and details</summary>

- **Stray hits.** The destroyer the game reports is the last one to hit the vehicle, also when a script or a leave
  destroys it [R]. `vehicle::onDestroyed()` compares only the teams, so a player whom the mine field destroys after a
  last hit by a team mate takes the team-kill path.
- **Turrets and AI.** The code calls `kick(%killer, ...)` without testing for `%killer` 0, which the stock
  `antiTeamKill()` does test ("it's the server") [S]. The stock function also spares the hosting player [S].

</details>

### Visible in the code: for scripters

These are details inside the library. They matter most if you change it.

- **Old vehicles stay in the target list** after a self-destruct before the start. Attackers can choose such an entry
  again and again.
- **`player::onRemove()` does not free the Zen pad** a leaving player was using.
- **`Pilot Reaper` has no `orderFreq` line** (and no `name`). [`AI_PILOTS.md`](../AI_PILOTS.md) says what a missing field means.
- **Some names are misspelt,** so a check never fires and two messages in 3.51 have no channel.
- **In 3.4 and older, indexes drift,** and a wrong entry can be removed from the target list.

<details>
<summary>Evidence and details</summary>

- **Old vehicles.** In 3.5 and 3.51 a player who self-destructs before the start is sent back to `"wait"` before the
  line that takes their vehicle out of the list, so the old entry stays. The distance to a deleted vehicle reads 0 or
  a wrong number [R], and attackers take the nearest entry. 3.4 took it out first.
- **Zen pads.** The stock library says of `player::onRemove()`: "any script that overrides this function should
  specifically include this code" (it frees the pad) [S]. Overrun's does not include it.
- **Misspelt names.** `%OVnVeh` for `$OVnVeh` (line 927, all versions): the check for a failed vehicle choice never
  fires. 3.51 adds `$GameMessageCannel`, twice, which leaves the channel of two messages empty, and uses
  `$DebugChannel`, which nothing sets.
- **Indexes that drift.** A player's place in the target list is kept on the player ID in 3.4 and older, but the code
  that moves entries updates it on the vehicle ID. 3.5 keeps it on the vehicle ID.

</details>

## Credits and sources

**The library:** Orogogus, [OF] Pincushion, SDS Dolf Kooz (from 3.5); dun_Starscaper (3.51). The idea: Super Monkey.

**The maps,** as their heads credit them:

| Author | Maps |
|---|---|
| Orogogus and [OF] Pincushion | `OV_Venus` |
| [OF] Pincushion | `OV_01011101`, `OV_Anvil`, `OV_Cauldron`, `OV_EaglesNest`, `OV_FortApache`, `OV_Oasis`, `OV_Permafrost`, `OV_TitanDusk` |
| {RR}_Gen. Spawne32 and [OF] Pincushion | `OV_SnowValley` |
| Bumpy Carrot, adapted from `OV_SnowValley` | `OV_City_on_the_Edge` |
| DullWR | `OV_DullWR` |
| Killin is fun | `OV_Becks_Last_Stand`, `OV_Circular_Logic`, `OV_Escape_From_Titan`, `OV_Final_Battle`, `OV_Rebel_Hideaway` |

**Built on it:** Overrun Convoy, by Dolf Kooz: see [OVERRUN_CONVOY.md](OVERRUN_CONVOY.md).

<details>
<summary>Evidence and details</summary>

- Orogogus on the author's scripts page: "Pincushion, who takes better care of Overrun than I do, is the de facto
  maintainer of the script", and "Thanks also to Super Monkey for the original suggestion."
- Read for this document:
  - `OVStdLib.cs` 3.2 to 3.51, `Server_OV.cs`, `Overrun.cs`
  - the map scripts and missions of `overrun_map.zip`, and the map scripts of `overrun35.zip`
  - `OV_COTE_readme.txt` (Bumpy Carrot)
  - Orogogus's scripts page (`scripts.html`)
  - two threads of the tJY Community Forums, "OV - Overrun" (February 2000) and "OV - Overrun II" (March 2000), both
    opened by Pincushion
- Stock scripts: `multiplayerStdLib.cs`, `stdlib.cs`.

</details>

## How we know

Everything here was read in the scripts. It is not a report of play. A few statements in the folded blocks carry a
tag:

| Tag | Known from |
|---|---|
| none, or [C] | the mod's own files, or other community files |
| [S] | the scripts that came with the game |
| [R] | behaviour of the game seen in a run |
| [E] | reading the game's program |

What is marked [R] and [E] is taken from the general scripting documents, not from a run of Overrun.
