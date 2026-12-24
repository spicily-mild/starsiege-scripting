# Servers and the mission lifecycle

What a server does from its start, when each part of your script runs, and what is left behind when the map changes.
Not here: single commands ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md)), and how players join ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md)).

**Words used on this page**

| Word | Meaning |
|---|---|
| mission, map | one game on one map: a `.mis` file with the objects and a `.cs` script of the same name |
| server | the copy of the game that runs the mission and its map script |
| dedicated server | a server started on its own, with no player at it |
| hosted game | a server a player starts from the Create Game screen |
| drop in | a player's vehicle arriving on the map, some time after they join |
| callback | a function the game calls when something happens, such as `onMissionLoad()` |
| global | a variable that starts with `$`; every script can see it |
| client | the copy of the game on a player's machine |
| console | the text window where scripts write lines and you can type commands |
| vehicle ID | the number the game gives each vehicle |
| stock | made by Dynamix and shipped with the game |
| AI | a vehicle driven by the computer |

**On this page**

1. [The order of things](#1-the-order-of-things)
2. [AI start at the first drop-in](#2-ai-start-at-the-first-drop-in)
3. [What survives a mission change](#3-what-survives-a-mission-change)
4. [The clock](#4-the-clock)
5. [New vehicles](#5-new-vehicles)
6. [Which side a command works on](#6-which-side-a-command-works-on)
7. [Running a server](#7-running-a-server)
8. [Testing a script on a server](#8-testing-a-script-on-a-server)

What the tags mean: [How we know](#how-we-know).

Skip **Evidence and details** on a first read. **(checked)** marks a mistake that the checker `cs_lint.py` warns about.

## 1. The order of things

You do not call these functions. You write them in your map's `.cs`, and the game calls them at the right moment:

| Moment | What the game calls |
|---|---|
| The mission loads | `onMissionLoad()` |
| The first player drops in | `onMissionStart()`, then that player's `vehicle::onAdd()` |
| The script calls `missionEndConditionMet()`, or `$server::TimeLimit` runs out | `onMissionEnd()`, then the next mission loads |

A small map script that uses all three:

```
function onMissionLoad()
{
   echo("The map is loaded. Nobody has to be here yet.");
}

function onMissionStart()
{
   echo("The first player has dropped in.");
}

function onMissionEnd()
{
   echo("The mission is over. Clean up here.");
}
```

`echo()` writes a line in the server's console, so you can watch when each one runs.

A dedicated server loads missions, runs scheduled text and ends missions with nobody joined.

### What happens during a load

The game's own script `stdlib.cs` does this at server start and at every mission change:

1. Deletes `MissionGroup` and `MissionCleanup`, and clears the pilots.
2. Deletes every `vehicle::`, `structure::`, `turret::` and `trigger::` callback, and `onSPClientInit()`.
3. On a dedicated server, resets the clock and drops all scheduled text.
4. Runs `missionStdLib.cs`, `setAllowedItems()`, then the map's `.cs`.
5. Loads `MissionGroup` from the `.mis` and makes a new, empty `MissionCleanup`.
6. Calls `onMissionPreLoad()`, resets the scores and builds the scoreboard.
7. Calls `onMissionLoad()`.

### What this means for your script

- **Your map's `.cs` runs again at every load,** including the lines outside any function.
- **Globals keep their values** from one mission to the next.
- **Most functions stay too.** Only the callbacks in step 2 are deleted. `missionStdLib.cs` then defines the standard
  callbacks again, before your map runs.
- **The last definition loaded wins,** wherever it sits in its file.

<details>
<summary>Evidence and details</summary>

- The load order is read from `loadMission()` in stock `stdlib.cs` [S]. In step 1 the pilots are cleared by
  `flushPilots()`. Step 3 is `resetSimTimer()` and `flushConsoleScheduler()`. Step 6 is `serverResetScores()` and
  `initScoreBoard()`.
- **Do not call `flushPilots()` while AI are on the map.** It deletes every `Pilot` block and does not ask which vehicle
  still flies one [E, 1.004; not run]. Stock calls it only in `loadMission()`, where the old mission is cleared [S].
- Every load runs the map's top level again, hosted or dedicated: `loadMission()` runs the map's `.cs` [S].
- `MissionCleanup` is made by the script, `newObject("MissionCleanup", "SimSet")`. It is not in the `.mis` [S].
- Step 2 also deletes callbacks with a script class in front (`*::vehicle::*`) [S].
- `missionStdLib.cs` defines again: `onMissionLoad()`, `onMissionStart()`, `onCinematicStart()`, `onMissionEnd()`,
  `onMissionPreLoad()`, `player::onRemove()`, and its own vehicle, structure, turret and trigger callbacks [S].
- `onMissionStart()` is "called when the first player enters the sim (from the wait room)" [S], hosted or dedicated. It
  runs in the same tick (one step of the game's clock) as the player's `vehicle::onAdd()`. `player::onAdd()` comes
  earlier, at the join; `onMissionStart()` comes at the wait room's JOIN GAME [R, 1.003r and 1.000].
- Ending a mission with `missionEndConditionMet()`: [R, 1.003r]; stock WAR and CTF do it this way [S].
- `onMissionEnd()` when `$server::TimeLimit` runs out: [R, retail 1.000 server, 1.003r client].
- Loading, scheduled text and ending with nobody joined: [R, 1.003r].
- The last definition wins: [R, 1.003r and 1.000].
- In a hosted game, the Create Game screen also runs the map's top level once, when the host picks the map
  [E, retail 1.000 and 1.004].

</details>

## 2. AI start at the first drop-in

**Until one player has dropped in, AI do not think or move.** Orders, pilots and placement make no difference. They
only fall to the ground. Turrets wait too.

- **No script can start them.** Calling `onMissionStart()` yourself does not work, and neither do `forceScope`,
  `dropPod` or `drop`.
- **It takes a real player** pressing JOIN GAME in the wait room.
- **After that, they keep going** until the next mission loads, even if everyone leaves.
- **To test AI,** you need one player to drop in once per mission. That player can then leave.

**If your AI never move,** first check that a player has dropped in since this mission loaded. The other causes, and AI
that move but never fire: see the skill [`starsiege-ai-pilots`](AI_PILOTS.md), "When AI misbehave: where the cause is".

<details>
<summary>Evidence and details</summary>

- AI standing still with nobody dropped in, and the list of things that do not start them: [R, 1.003r]. The stock AI of
  `WAR_Martian_Standoff.cs`, ordered the stock way, stand still too [R, 1.003r].
- Why: the game holds back AI thinking (`Vehicle::aiThink`), and Herc and Tank movement, until a flag is set. Only the
  first drop-in sets it, and a mission load clears it. A turret picks no target before the first player's mission start
  either [E, 1.004].
- AI running on after the last player leaves: [R, 1.003r].
- A scripted `drop()` does not count: [`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md), section 7.
- A vehicle given no `setPilotId()` is not a still one. It flies pilot 0: [`starsiege-ai-pilots`](AI_PILOTS.md), section 3.

</details>

## 3. What survives a mission change

**A vehicle your script makes stays on the server forever unless your script removes it.** This is true of every
version of the game. Left alone, the vehicles pile up and use more memory with every mission. **(checked)**

"Makes" means with `newObject()` or `cloneVehicle()`. Players' own vehicles and those placed in the mission editor are
not meant here.

### How to clean up

Objects on a map are kept in named groups, like files in folders. Putting your vehicle in the right group gets it
deleted. Pick one of these two ways; both work on every version. **If you are not sure, use the first.**

**The stock way: put the vehicle in `MissionGroup`.** It is deleted with the group at the next change, and so is its
wreck.

```
addToSet("MissionGroup", %vehicle);
```

**Hunter's way: put it in `MissionCleanup`, and empty that group when the mission ends.**

```
// when you make the vehicle
addToSet("MissionCleanup", %vehicle);

function onMissionEnd()
{
   for(%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0))
      deleteObject(%i);
}
```

The loop is needed because the two groups behave differently:

| Group | At a mission change |
|---|---|
| `MissionGroup` | deleted, with everything in it |
| `MissionCleanup` | deleted, but what was in it stays |

### Scheduled text

`schedule()` runs a line of script later: `schedule("echo(5);", 60);` runs it after 60 seconds. If the map changes
before then:

| Server | The waiting line |
|---|---|
| Dedicated | is dropped |
| Hosted from the game | is kept, and runs in the next mission |

To stop a repeating `schedule` yourself, see [`schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md).

<details>
<summary>Evidence and details</summary>

**The two groups**

- `MissionGroup` deleted with its members, `MissionCleanup` without: [R, 1.003r and 1.000].
- The stock way is `addToSet("MissionGroup", %clone);` in `WAR_Martian_Standoff.cs` [S]. A group inside `MissionGroup`
  does as well. Members and their wrecks are deleted at every change [R, 1.004, 1.003r and 1.000].
- Hunter's way is from `HunterStdLib.cs` [C]. It leaves 0 vehicles [R, 1.003r].
- The loop ended in 0 to 2 steps in every case tried: a Herc, a group holding a Herc, a nav marker, a StaticShape, an
  object already deleted, and `MissionGroup` itself, which it then deletes [R, 1.004, 1.003r and 1.000].

**Differences between versions**

- 1.004 and 1.003r put every vehicle from `newObject` or `cloneVehicle` in `MissionCleanup` by themselves, also when the
  script puts it in a group of its own. So a loop over `MissionCleanup` finds it [R, 1.004 and 1.003r].
- Retail 1.000 puts it in no group unless `addToSet` does [R, 1.000].

**Memory and ids** (measured with nobody joined [R, 1.003r and 1.000])

- An empty server uses about 19 MB of private memory. Hercs made and deleted, or destroyed and their wrecks deleted,
  leave it where it started. **(checked)**
- Objects left standing cost about 1 MB per 100 StaticShapes, and 0.44 MB per 10 Herc wrecks.
- 50 Hercs and 50 wrecks made per mission and left in no group stay through every change. They add about 5.4 MB per
  mission, and that memory never comes back. **(checked)**
- With a clean-up, ids are used again, and a change with 100 vehicles takes under a second.
- Vehicles left behind keep their ids, so new ids climb by about 8 per vehicle per change. With a clean-up they
  stay in one range [R, 1.000].
- Ids are used again during play too. In one mission of about 5.5 hours with a player joined, 39,289 of 40,780
  `cloneVehicle()` respawns took the id of a deleted wreck [R, an improved build based on 1.004, not stock 1.004:
  dedicated server, 192 AI].
- Each `setPilotId()` call leaves about 2.6 KB behind until the server restarts [E, retail 1.000 and 1.004; R, an
  improved build with that code unchanged: 33,132 calls in 4.6 hours, 85.8 MB]. Give a vehicle its pilot once.
- What is left behind is a measurable part of the ghost objects that build up on long-running servers.

**Scheduled text**

- On a hosted game the line runs in the next mission at the time it was set for. Stock `loadMission()` calls
  `flushConsoleScheduler()` on a command-line (dedicated) server only [S; R, 1.004, 1.003r and 1.000 dedicated, retail
  1.000 hosted].
- To stop a repeat on a hosted game too: `flushConsoleScheduler()` in `onMissionEnd()`, or a counter that the repeat
  compares: [`schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md).

</details>

## 4. The clock

Two functions read the time, in seconds:

| Function | What it gives |
|---|---|
| `getSimTime()` | seconds with fractions |
| `getCurrentTime()` | whole seconds |

**On a dedicated server, do not start a long timer in `onMissionLoad()`.** From the second mission on it runs too
early, by as long as the server has been up. If the server has been up for 10 minutes when the map loads:

| Timer started in `onMissionLoad()` | When it runs |
|---|---|
| 5 minutes | at once |
| 15 minutes | after 5 minutes |

In the first mission the error is only about a second, so a quick test does not show it.

**Start a long timer from something that happens after the load,** such as a player's join. Here it starts when the
first player drops in:

```
function onMissionStart()
{
   schedule("my_tenMinutes();", 600);
}

function my_tenMinutes()
{
   say(0, 1, "Ten minutes have passed.");
}
```

If nobody drops in, `onMissionStart()` does not run, and neither does this timer.

**To time a long piece of work inside `onMissionLoad()`,** use the time stamps in the console log. Both functions read
0 there from start to end.

### The time limit

`$server::TimeLimit = 20;` in the server file ends each map 20 minutes after its **first** drop-in. It is one clock for
the whole map:

| What happens | The time limit |
|---|---|
| nobody has dropped in yet | has not started |
| the first player drops in | starts, right after `onMissionStart()` |
| another player drops in later | goes on; he gets the time that is left |
| everybody leaves | goes on; the map ends on time and the next one loads |

So the next visitor to an empty server may find a map with two minutes left. To give him a full game, end the map when
the last player leaves.

Add these lines to your map's copy of `player::onRemove()`, the function the game calls when a
player leaves (copy the one your library has, or its heal pads lose track of who stands on them):

```
   if (playerManager::getPlayerCount() == 1)      // the player who is leaving still counts
   {
      schedule("missionEndConditionMet();", 1);   // one second later he is gone
   }
```

The next map then waits for its own first drop-in.

The server reads the number once, when it starts. A map that sets it later changes nothing. With 0, nothing or more than
1440 a map lasts 1440 minutes, one day.

<details>
<summary>Evidence and details</summary>

**Reading the time**

- Fractions and whole seconds: [R, 1.003r and 1.000].
- In a scheduled call `getSimTime()` reads the time asked for, to 0.01 s [R, 1.004 and 1.000].
- Inside one long piece of work in `onMissionLoad()` both read 0 throughout [R, 1.003r and 1.000].
- Many AI did not slow the clock: with 30 AI firing and a client joined, 79 s of `getSimTime()` took 78 to 79 s of
  real time [R, retail 1.000 server, 1.003r client].

**Why the timer runs early**

- Stock `loadMission()` calls `resetSimTimer()` only when `$CmdLineServer` is set, which means on a dedicated
  (command-line) server [S].
- `getSimTime()` then reads 0 in `onMissionLoad()`. At the first frame after the load it jumps to the server's uptime U.
  From then on it runs with the wall clock [E, retail 1.000 and 1.004; R, 1.004, 1.003r and 1.000].
- A `schedule(..., D)` made in `onMissionLoad()` runs at once when D is less than U, otherwise after D - U seconds. In
  the first mission U is about 1 s.
- A short `schedule` there that starts the long one does not help: it runs while the clock is still behind.
- With a client waiting in the wait room through the change, a `schedule(..., 120)` made at the load still ran early by
  the uptime. From the player's drop the clock ran second for second [R, retail 1.000 server, 1.003r client].
- Stock `DM_Impact.cs` starts its meteor timer in `onMissionStart()` too [S]. Not run: the ten-minute example above.
- A server hosted from a client does not reset the clock at a load [S; R, retail 1.000 hosted].
- The jump takes time: 0.85 s on an empty server that had been up for ten minutes [R, 1.003]. By the code it grows with
  the uptime, and by arithmetic the clock's smallest step after about three days is as long as one step of a vehicle
  (1/30 s) [E, 1.004; not run]. A daily restart avoids both ([`basics.md`](BASICS.md), "Servers").

**The time limit**

- With nobody joined, `$server::TimeLimit = 1;` ended no mission in 200 s [R, 1.004 and 1.000]. With a player in, it
  ended the map 60.0 s after `onMissionStart()` [R, retail 1.000 server, 1.003r client].
- No new start at a later drop-in or after everybody has left; read once, when the server is created [E, 1.004; not
  run]. **To show each player the time left when he drops in,** set `$startTime = getCurrentTime();` in
  `onMissionStart()`, and put this into your copy of the chain's `vehicle::onAdd(%this)`, after a player test that
  returns for AI (~BoP~Crow's `BoPstdlib.cs`, shortened; Gen. Raven's Flag Tag maps do the same) [C]:

  ```
  if (($server::Dedicated == "true") && ($server::TimeLimit > 0))
  {
     %timeLeft = ($server::TimeLimit * 60) - (getCurrentTime() - $startTime);
     setHudTimer(%timeLeft, -1, "Time Left", 1, %player);
  }
  ```
  `$server::Dedicated` is true on a dedicated server: stock `console.cs` sets it at the start [S].
- The jump of the clock is not counted: JOIN GAME shows only once the new map has reached the player's game, and that is
  after the jump [E, 1.004, worked out from the order of the code; not run].
- 0, blank or above 1440 means 1440 minutes [E, 1.004; not run]. Dynamix's manual says blank for no limit, and that a
  multiplayer game lasts "24 hours, or 1440 minutes" at most [S]. The game gives warnings 60 and 30 s before the end
  [E, 1.004].
- Ending the map when the last player leaves: Gen. Raven's Flag Tag maps and Com. Sentinal's `SS_HyperBall.cs` do it in
  `player::onRemove()`, 60 race maps once the race has begun [C]. Inside it the leaving player is still counted [R,
  1.003r].
- To do something shortly before the end, start a timer in `onMissionStart()`, as dun_Starscaper's `HunterStdLib.cs`
  does: `schedule("preGameEnd();", $server::TimeLimit * 60 - 60);`, only when the limit is neither 0 nor 1440
  (shortened) [C]. Another end can come first, such as the frag limit.

</details>

## 5. New vehicles

**A vehicle from `newObject()` starts at 0,0,0. On most maps that is under the ground, and it falls for ever.** Put it
on the ground yourself, right after you make it. **(checked)**

```
function my_makeHerc(%x, %y)
{
   %v = newObject("MyHerc", Herc, 33);    // 33: the Olympian
   setTeam(%v, *IDSTR_TEAM_PURPLE);       // the purple team
   addToSet("MissionGroup", %v);          // deleted at the next mission load
   setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
   return %v;
}
```

`getTerrainHeight()` gives the height of the ground at that place, and `+ 5` puts the Herc 5 m above it. Where there is
no terrain the height is negative.

### `reDrop()` or `setPosition()`

`reDrop(%v)` puts a vehicle on one of the map's drop points, the places in the `.mis` where vehicles arrive.
`setPosition()` puts it where you say. DM, TDM and CTF are deathmatch, team deathmatch and capture the flag.

| Your vehicle | Use |
|---|---|
| on a standard DM, TDM or CTF map, respawns too | `reDrop()` |
| meant for a spot you chose | `setPosition()` |
| AI at the map's first load, when they outnumber the drop points | `setPosition()` |
| in a new kind of game (Overrun and the like), respawns too | `setPosition()` |

With more AI than drop points, `reDrop()` stacks the extra ones on the points already taken. In a new
kind of game, the `.mis` drop points were not made for your vehicles.

### Mistakes to avoid

- **A wrong vehicle type number ends the server, with no message.** So does the wrong kind of shape file. In the example
  the type number is `33`. The numbers are in [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 6. **(checked)**
- **Do not read the position at once.** After `setPosition()` or `warp()`, a new vehicle still reads 0,0,0 in the same
  function. Its real place can be read a second later. After `reDrop()` it can be read at once. **(checked)**
- **`setPosition()` takes the heading in degrees, but `getPosition(%v, rot)` gives it in radians.** The heading is
  the direction the vehicle faces. Heading 0 faces north, and north is +y. See [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), `setPosition`.
- **Give a `Pilot` block of your own an id of 28 or more.** Such a block describes an AI driver: [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md),
  section 8.

<details>
<summary>Evidence and details</summary>

**Placing**

- Starting at 0,0,0: [R, 1.003r].
- A fall from high up does not normally damage a vehicle. A fall from 1000 m did no damage and called no callback
  [R, 1.003r and 1.000].
- Placed 5 m up, a Herc logs no `vehicle::onAttacked`. From 20 m up it logged one, with itself as attacker, about 1 s
  later [R, 1.003r].
- `getTerrainHeight` is negative where there is no terrain [S, its usage text]; it read `-999` off the map [R, 1.003r].
- "Standard" for `reDrop` means every vehicle a script makes and every respawn on a DM, TDM or CTF map. The recipe for
  making AI: the basics card, "Making AI" ([`basics.md`](BASICS.md)).

**Reading the position**

- A vehicle just made by `newObject` and placed with `setPosition` or `warp` reads `0,0,0` until a tick after it is
  placed; after `reDrop` it reads its place at once [R, 1.003r].
- Not known for an object that already existed. Community scripts move and read those freely [C].
- `Desolation.cs` passes `getPosition(o, rot)` straight back [C]. That gives a heading in radians where degrees are
  wanted.

**Wrong values in `newObject`**

- A wrong vehicle type id or the wrong kind of shape file ends the server with no message [R, 1.003r and 1.000].
- An unknown class word returns 0 and the server goes on [R, 1.004, 1.003r and 1.000]. The cases: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md),
  `newObject`.
- A type id first defined by the script with `newHerc` and a data file works [R, retail 1.000]:
  `starsiege-data-scripts`.

</details>

## 6. Which side a command works on

**A map script or a server script runs on the server, so use only commands that work there.** These commands work on
one side only **(checked)**:

| Subject | Server only | Client only |
|---|---|---|
| teams and vehicles | `setTeam`, `setHostile`, `redrop`, `dropPod` | `drop` |
| scoreboard | `serverInitScoreBoard`, `serverResetScores` | |
| cameras | `cameraLockFocus`, `setPlayerCamera`, `setCombatCamera`, `setDominantCamera` | `freeLookCamera`, `flybyCamera`, `towerCamera` |
| more cameras | `setFlybyCamera`, `setOrbitCamera`, `setTowerCamera` | `combatCamera`, `targetPrimaryCamera`, `targetSecondaryCamera` |
| other | `getConnection` | `record` |

### The console of a hosted game

A hosted game is a client and a server in one. What you type in its console goes to the client. To reach the server, go
there and come back:

```
focusServer();
redrop(8201);      // 8201 stands for the vehicle ID
focusClient();
```

**Never call a data-definition command (`newArmor()`, `hercPos()`, ...) or a `Ted::` editor command with nothing in the
brackets.** That ends a dedicated server, and mostly hangs a client.

### Which version has a command

The game was patched up to version 1.004, and the patches added commands. **If your script must also run on version
1.000, let the checker look for the commands 1.000 lacks:**

```
python3 -I cs_lint.py --exe 1000 my_map.cs
```

The checker is in the skill's `scripts/` folder. How to get and run it: [`CS_LINT.md`](CS_LINT.md). Version 1.000 answers a command it
does not have with `Unknown command`.

**A script can read its version in `$version`:** `V 001.000r`, `V 001.003r` or `V 001.004r` in `onMissionLoad()` [R,
1.000, 1.003r and 1.004]. A command is looked up only when its line runs, so one file can serve two versions (a
proposal, in no script of the corpus; not run):

```
if ($version == "V 001.000r")
   LSCreate();
else
   LS::Create();
```

`$version` is still empty while the server file runs [R, 1.004], and a script that sets a `$Version` of its own replaces
it [C].

### The mission editor

The mission editor came with the 1.003 patch. It starts when the game is started with `-me`.

<details>
<summary>Evidence and details</summary>

**Sides**

- Every command was called with no arguments on a dedicated server, in a client, and in the server a client hosts
  [R, retail 1.000]. The result is the `side` column of the command reference (`cs_command_reference.csv`).
- The server-only commands say "only on server", "server side only", "only in the server" or "focus server first".
- The client-only commands say "only on client", "only works on a client" or "can only record from client".
- `focusServer()` returns a value that stock tests (`editor.cs`: `if(focusServer()) ME::init();`) [S].
- Not run: what `focusServer()` does on a client joined to another machine's server.
- A data-definition or `Ted::` command with no arguments ending the server: [R, retail 1.000].

**Commands that 1.000 lacks**

- 1.003 added `ME::`, `LS::`, `Popup::` and `appendSearchPath`, `convertSpaces`, `defineKey`, `isEqualIP`, `loadSky`,
  `reCalcCRC`, `regEqual` (already in 1.002), `resetUpdateRegion`, `unFocusCamera` [E, every build's strings compared].
- 1.004 added `ignorePlayer` and `LS::flushTypes` [E, every build's strings compared].
- A script meant for 1.000 players must not rely on them: column `retail_1000` of the command reference. Retail 1.000
  answers each with `Unknown command` [R, 1.000].

**Eight commands only retail 1.000 has**

- `LSCreate`, `LSRules`, `LSTextures`, `LSScript`, `LSApplyTextures`, `LSApplyLandScape` and `LSEditor`: the 1.003 patch
  renamed them `LS::Create` ...
- `MissionEditor(canvas, SERVER)`: 1.003 dropped it.
- Dynamix's `stdlib.cs` of the 1.000 disc calls all eight [S]. The stock 1.004 `stdlib.cs` still calls the `LS` ones (in
  its terrain-building function and `lse()`), which 1.004 answers with `Unknown command` [E, every build's strings
  compared].
- `LS::Rules` and `LS::Script` take one file name each, as the 1.000 names do (`LSRules( $Rulesvar );`, a
  `<world>.rules.dat`, and `LSScript( $scriptvar );`, a `.pls`; stock `stdlib.cs`) [S]. Called bare they print
  `LSRules terrain.rules.dat` and `LSScript: script.pls` [C, the command list `SS function.doc`; E, the 1.004 exe's
  strings]. No script calls the new names; not run with a file.
- Stock 1.004 builds a terrain without those two (`newMission.cs`, `NewMission::create()`) [S]. The world's volume
  (`Mars.sim.vol`) is open and the `terrain` object made; then, in this order:
  1. `LS::Create();` and `LS::flushCommands();`
  2. `exec( %world @ ".terrain.cs");` (a file in that volume), then `appendSearchPath();`
  3. two functions of that file: `Terrain::<world>::createGridFile();`, which makes the two files `LS::Textures()`
     names, and `Terrain::<world>::setRules();`
  4. `Terrain::<type>::create();` of `terrains.cs` (`flat`, `rolhills` ...; stock has run `exec(terrains);` before): the
     `LS::addCommand()` lines, with the seed `$ME::terrainSeed`; then `appendSearchPath();`
  5. `LS::Textures( %dmlName, %gridName );` (`Mars.terrain.dml` and `Mars.grid.dat`), `LS::parseCommands();`,
     `LS::ApplyLandscape();` and `LS::ApplyTextures();`

  With the world's name in a variable, the call is `eval(Terrain:: @ %world @ "::setRules();");`.
- **To give a world other ground textures or rules (step 3),** the columns of its `<world>.terrain.cs`, in the exe's own
  words [E, 1.004]:
  - `LS::addRule(group, altMin, altMax, altMean, altSdev, altWeight, adjWeight, slopeMin, slopeMax, slopeMean, slopeSdev,
    slopeWeight, adjSlopes)`, 13 values;
  - `LS::addTerrainTexture(file, sides, rotate, percent, type, elasticity, friction)`: `sides` is "the four character
    terrain type id's" (`SSSS`); `rotate` is `$FALL` (any flip or turn) or `$FNONE` (none), set in stock `stdlib.cs`;
    `type` is the world and the surface, `$TERRAIN_MARS | $TS3_PackedEarthType` (`mars.terrain.cs`) [S].
- **To build the ground from a picture (step 4),** add a type of your own to a loose copy of `terrains.cs` (Super Powio,
  Terrain Importer v1.00, 2005) [C; not run; 1.003 and later]. Stock's types are 0 to 5, so yours is 6, with the same
  five entries as theirs:

  ```
  $terrainTypes[6, type]         = "import";         // the middle word of the function's name
  $terrainTypes[6, description]  = "From a picture";
  $terrainTypes[6, visDistance]  = 3000;
  $terrainTypes[6, hazeDistance] = 1500;
  $terrainTypes[6, screenSize]   = 70;

  function Terrain::import::create(%seed)
  {
     LS::addCommand("load heightmap.bmp");
     LS::addCommand("smooth 0.005 5");               // takes off the blockiness
     LS::addCommand("normalize 0 200");              // the lowest and the highest ground, in metres
  }
  ```

  The picture is a 256 x 256 `.bmp`, 8-bit grayscale, black the lowest, in one of the game's folders. The type then
  stands in the New Mission window's list under its description (`newMission.cs`) [S].
- Not known: a 1.000 replacement for any `ME::` command. Nearest to `ME::PasteFile`: a group of objects stored with
  `storeObject()` and brought back with `loadObject()` ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2, their row). Whether `loadObject()` reads a file
  the editor saved is not known either.

**The checker for 1.000**

- `cs_lint.py --exe 1000` reports each call to one of the 79 commands 1.000 lacks (every `ME::`, `LS::` and `Popup::`
  command among them).
- It accepts the eight 1.000-only ones, which the default (1.004) check reports.

**The mission editor**

- The patch and the `-me` argument: [S, the 1.003 readme and the Mission Editor readme].
- With `-me`, stock `console.cs` sets `$me::enableMissionEditor = true;` and `$serverHeartBeat = false;` [S].
- Stock scripts open the editor by running `editor.cs` (`newMission.cs`: `exec(editor);`), whose last lines are
  `if(focusServer()) ME::init();`. `ME::init()` runs `med.cs`, which calls `ME::Create(simCanvas);` [S].
- So on 1.004 the way Dynamix gives is the start with `-me`, and the mission needs no call: host the map and enter it,
  and "the console and mission editor will automatically become enabled" (the Mission Editor readme) [S]. Alt+F5
  (`meModetoggle();`, stock `autoexec.cs`) changes between the editor and play [S].
- From a map script: PlagueDog's `DtsEdit.cs` has `focusserver(); exec(editor);` and `schedule("MEMODETOGGLE();", 2.0);`
  in `vehicle::onAdd()`, with the note "This is not for multiplayer use" [C]. On retail 1.000 `exec(editor);` brought up
  no editor, since the `ME::` commands are unknown there [R]. Not run on 1.004, with or without `-me`.

</details>

## 7. Running a server

### Start a dedicated server

1. Put the files of each map in the server's folder (the table below). The first three go in its `Multiplayer` folder.
2. Write a **server file**: a script with the server's settings, such as its name and its maps. The game comes with
   several, named `Server_*.cs`. An example: [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 3.
3. Start the game with `-s` and the name of that file:

```
Starsiege.exe -s Server_X.cs
```

The files each map needs:

| File | What it holds |
|---|---|
| the map's `.mis` | the objects |
| the map's `.cs` | the script |
| the map's `.ted.vol` | the terrain |
| `Terrain\*.Sim.vol` of the map's planet | shared textures and sky |

Without the `.Sim.vol` the terrain fails to load.

**If you copied the game's folder instead of installing the game,** it crashes 4 to 7 minutes after the start, server or
client. The cure is to comment out the line `regOk(...)` in `console.cs`: put `//` in front of it.

<details>
<summary>Evidence and details</summary>

- Without the `.Sim.vol` the message is `Failed to registerObject of type: SimTerrain` [R, 1.003r].
- The crash of a copied folder: [E, retail 1.000, 1.003 and 1.004; R, 1.004], [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 8.
- The community's "5-Min & Portable Crash Fix" `console.cs` has the `regOk(...)` line commented out. The other copies of
  `console.cs` that were read still call it.
- The sign of the planted crash is a `$Version` that reads `V.001.004r` on 1.004 [E; C] ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8).

</details>

### Settings that belong in the server file

- **The team switches.** The game reads them once, when the server starts. A map cannot change them later.
- **`$pref::` settings,** the packet settings among them.
- **`$Console::logBufferEnabled = false;`,** for a server that prints a lot. The game keeps every console line in
  memory until `cls();` empties it, so that you can scroll back. This line should stop that, and `console.log` should
  still be written (not run). Not for a player's game: his console would show nothing old.

These are the team switches of Dynamix's own `Server_WAR.cs`, for a game of Red against Yellow:

```
$server::TeamPlay = TRUE;
$server::AllowTeamRed = TRUE;
$server::AllowTeamYellow = TRUE;
$server::AllowTeamBlue = FALSE;
$server::AllowTeamPurple = FALSE;
```

<details>
<summary>Evidence and details</summary>

- The team switches `$server::TeamPlay` and `$server::AllowTeam<Colour>` are read once, at the server's start
  [E, retail 1.000 and 1.004]: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 2.2.
- Why `$pref::` values go there: stock `console.cs` runs `master.cs`, sets `$pref::PacketRate = 10;`, runs `datLoad.cs`
  (which runs `autoexec.cs`, which runs `defaultPrefs.cs`), and runs the server file last [S, 1.004].
- A dedicated server never writes `defaultPrefs.cs` [E, 1.004]. When a client writes it: [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4.
- The console's memory: 120,000 lines took a server from 40 to 55 MB [R, 1.004, under Wine]. That the switch stops it,
  and that `console.log` goes on: [E, 1.004; not run]. Stock `Starsiege_Football.cs` calls `cls();` in its
  `onMissionStart()` [S].

</details>

### Keep a private server off the public lists

A server tells the public server lists that it is there, unless you switch that off. **For a test server or a private
one, put both lines in the server file:**

```
$Server::HostPublicGame = false;
$ServerHeartBeat = false;
```

**With both left true, a stock 1.004 server stands still for about 30 seconds every 2 minutes,** and joined players
freeze. It is looking for Dynamix's old list servers, which are gone.

**For a public server** leave both true, but put list servers that exist into `master.cs` and take the dead names out.
How to write the addresses: [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4.

<details>
<summary>Evidence and details</summary>

- Both are true by default, no stock `Server_*.cs` sets them, and the game sends its heartbeats (the messages to the
  lists) only while both are true [S; E, 1.004].
- The stalls were seen at 2:00 and 4:00 after the start [R, 1.004]. By the code they come every 2 minutes as long as the
  server runs, while it looks up the old master servers (stock `master.cs`) on its main thread [E, 1.004]. The first
  look-up holds up the start: the first console line came after 32 s [R, 1.004]. How long each lookup takes depends on
  how the machine's name lookup answers for those dead names.
- Commenting out the master lines of `Scripts\master.cs` as well keeps the server off the lists for certain.

</details>

### When a player cannot join

**The player's copy of the map's `.ted.vol` must be exactly the server's copy.** One different byte is enough to keep
them out. They see an ERROR box and are back in the menus:

| What the box says on 1.004 | What is wrong |
|---|---|
| `Could not load Volume: <map>.ted.vol` | the player does not have the file |
| `The server has a different version of the map. ...` | the player's file differs from the server's |
| `You don't have the custom map the server is running. ...` | the file is there, but a part of the terrain is missing |

Give them the server's file. The last two boxes tell the player to look in the Server Info for a download site, so put
the address of your map there. **If you change a terrain, give the file a new name.** Versions 1.000 and 1.003 say
`Could not verify Terrain: <map>.ted.dtf` in both of these cases.

On a terrain that comes with the game, players do not need your map's `.mis` and `.cs`. Only the server needs them.

<details>
<summary>Evidence and details</summary>

- With a differing `.ted.vol` the server logs `player::onAdd` then `player::onRemove`, and no `onMissionStart`. Neither
  console carries the text of the box. The server alone loads the changed file and says nothing [R, retail 1.000 server,
  1.003r client].
- Only the host has the `.mis` and `.cs`: "only the server admin will need the map...all others may join with no
  problem", the starsparkle2 and IRONAISingle readmes, maps built on City on the Edge [C].
- What is compared: the heights and the list of ground textures in the `.ted.vol`, byte for byte [E, 1.004]. So do not
  open and save a terrain in the editor on the server alone, not even unchanged.
- Of 461 custom maps in one collection, 34 need a ground file that is not in the stock game; for the others a player
  needs nothing [C, counted].
- If the game of a single player ends while it loads, compare the sizes of his `.vol` files with yours: a damaged file
  can end the game [E, 1.004; not run].

</details>

### Multiplayer maps on campaign terrain

A multiplayer map can use a terrain from the campaign. The community's map packs do it with a changed `repath.cs` on
the host. That script tells the game which folders to look in. Put it in the Starsiege folder, beside `Starsiege.exe`
(keep a copy of the one that is there); a change to it takes effect at the next start.

Players need nothing: the campaign terrain ships with every install.

<details>
<summary>Evidence and details</summary>

- The community's own `repath.cs` replaces the stock one and adds the folders `campaign\human` and
  `campaign\Cybrid (Advanced)` to `$basePath` (the M.I.B. Map Pack 6, the campaign map packs; one copy adds
  `multiplayer` too) [C].
- A campaign map pack's `repath.cs` begins
  `$basePath = ".;keymaps;faces;scripts;vehicles;logos;movies;sounds;campaign\\human;campaign\\Cybrid (Advanced);";` [C].
- The stock `repath.cs` sets `$basePath` to `.;keymaps;faces;scripts;vehicles;logos;movies;sounds` (and the CD's
  folders), no campaign folder. Stock `console.cs` runs it once, at start-up, with `exec(repath);` [S].
- The pack's readme puts the file in the multiplayer folder and says that with it "anyone could join your server without
  having to copy the campaign terrain files to their multiplayer folder". Other readmes, and Slade's campaign packs, put
  it in the main folder [C]. Stock `console.cs` runs `repath` before `multiplayer` is on the search path, and the game
  looks for it first in the game folder and `scripts\` [S, E; read, not run]: so the main folder.
- A map whose `.mis` names its terrain with the folder (`campaign\Cybrid (Advanced)\cd1.ted.vol`) may not need
  `repath.cs` at all: other packs with such maps come without one [C]. This was not tried.
- A client with a stock install joins such a map [C, the map packs' readmes].

</details>

### Several servers on one computer

- **Several dedicated servers can run side by side.** Give each its own folder: two in one folder would share its
  `console.log`.
- Each takes the next free port from 29001. After 20 refused ports a server does not start.
- An ordinary game can run beside them on the same computer.

<details>
<summary>Evidence and details</summary>

- Only dedicated servers may run in several copies (stock `console.cs`: "Only dedicated servers can be run in multiple
  instances") [S]. A client beside another client: [`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md), section 3.
- A client runs beside dedicated servers on one PC [R, 1.003r]. With DxWnd in the client's folder the servers lost their
  ports [R, 1.003r, seen once].
- Two dedicated servers can read one `.ted.vol`: add the other folder's Multiplayer and Terrain to `$basePath` and set
  `$consoleWorld::defaultSearchPath = $basePath;` in the second server's file [R, 1.003r].

</details>

### Restart a server by itself

The script command `quit();` ends a server. A small program of Dynamix's, `InfiniteSpawn.exe`, starts it again about a
second later, every time. Start the server through it, with the name of the game's program file **without** `.exe`:

```
InfiniteSpawn.exe Starsiege -s Server_X.cs
```

**A timer with `quit();` does not work in the server file itself.** Start it in the map script, for example in
`onMissionLoad()`. Section 4 says when a timer started there runs early.

**A crash leaves no message.** The game just closes: no error box, nothing about it in `console.log`. Two faults do not
close the server but hold it behind a small Windows box until somebody clicks OK, and a restart program does not see
that:

| The box says | Why | After OK |
|---|---|---|
| `sqrt: DOMAIN error` | a script gave `sqrt()` a negative number: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 7 | the server goes on |
| `Error allocating virtual memory` | too many pieces of memory, with very many AI: [`starsiege-ai-pilots`](AI_PILOTS.md), section 6 | the server ends |

<details>
<summary>Evidence and details</summary>

**What the runs showed**

- `InfiniteSpawn.exe <exe name without .exe> -s <server file>` starts the server again about 1 s after `quit();`, with
  the same command line, each time [R, 1.004].
- The server file runs again at each start, so a counter kept in a file (`fileWrite`, then `exec` of it) carries across
  restarts. Sim time starts at 0 each time. Every start appends to the same `console.log` [R, 1.004].
- `schedule("quit();", 30)` made in the server file itself never runs; made in `onMissionLoad()` it does [R, 1.004]. The
  first `loadMission()` runs after the server file and flushes the scheduler on a command-line server [S].
- `$version` reads empty while the server file runs and `V 001.004r` in `onMissionLoad()` [R, 1.004].
- No message at a crash, and the two boxes: [E, 1.004]. Not run: `InfiniteSpawn.exe` after a crash.

**How it was done at the time** [C]

- The dedicated-server shortcut is `Launch.exe infiniteSpawn starsiege -s <server file>`.
- The readmes of six community game types (HercRace, Jailbreak, Starsiege Arena, Starsiege Assault, Whack-A-Goad, Team
  Arena) tell the reader to "copy one of the ones included with Starsiege" and point it at their `Server_*.cs`. The
  Sentinal Mod's adds its own argument after the file (`... -s server_DM_ALL.cs -sentmod`).
- Rock's server was started the same way. His scripts end it with `quit();` (60 s after warnings, on the last map of the
  list or at an admin's command), having written the next configuration to a `.cs` file the server file `exec`s at
  start.
- Dynamix published `InfiniteSpawn.exe` as a download (starsiege.com, 1999).

</details>

### Host a game from a script

A script on a player's machine can start a server there without the Create Game screen. `X` is the map's name:

```
$basePath = $basePath @ ";multiplayer";
$consoleWorld::defaultSearchPath = $basePath;
$server::Mission = "X";
exec("server.cs");
```

- **The host's own player is not in that game,** and no script that was tried could join them to it.
- **Do not use `newClient()` to add a player.** It makes none, and a `deleteClient()` after it ended the server.
- **Do not use `createServer(...)`:** it makes no server in 1.004. **(checked)**

<details>
<summary>Evidence and details</summary>

- `createServer(...)` in 1.004 answers `newNetProvider: Unknown command`.
- No script joined the host's own client (`connect(LOOPBACK)`) [R, 1.003r].
- `newClient()` returns `True` and makes no player, no `player::onAdd` and no scoreboard row. `deleteClient()` called
  after it ended the server 4 s later [R, 1.004].

</details>

### The scoreboard

The scoreboard is built once per map load, never on a timer: [`basics.md`](BASICS.md), "Scoreboard". **(checked)**

## 8. Testing a script on a server

1. Add one new thing, and only one.
2. Use a test server that is not public (section 7), in a folder of its own.
3. Start it. If the test needs AI, let one player drop in once per mission. That player may leave afterwards
   (section 2).
4. Stop the server when the test is done.
5. Look for errors in `console.log`, the console's text in a file (how to switch it on: [`fixing-scripts.md`](FIXING_SCRIPTS.md),
   section 1):

```
python3 -I log_errors.py console.log
```

**Never call a test good while it prints errors.** The tool `log_errors.py` is in the skill's `scripts/` folder.

Setting up an AI shooting test or a load test, and what holds an AI still: the skill [`starsiege-ai-pilots`](AI_PILOTS.md), sections 4
and 7.

## How we know

| Tag | Where the fact comes from |
|---|---|
| [S] | Dynamix's own scripts, which come with the game ("stock" scripts) |
| [C] | scripts and documents by the community |
| [R, 1.004] | seen in the running game, on that version |
| [E, 1.004] | read in the game's program file (the exe). It explains, but never overrules the others |

- A line with no tag is settled knowledge of the game.
- "Retail 1.000" is the game as sold. "1.003r" is the community's `Starsiege.exe` of 2021, which prints `V 001.003r`.
- "Not run" means that nobody has tried it in the game for this page. "Not known" means that no answer was found.
