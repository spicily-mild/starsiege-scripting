# Dueling Standard Library

The Dueling Standard Library, `duelStdLib.cs` by `:e: Drake`, turns a deathmatch map into a place for one-on-one
duels. You scan another player to challenge them, and they scan you back to accept. With this page you can see what the
mode does, what its files need, and how to make a map or a server for it.

### Read this before you install it

**Neither known copy is complete with the files known today.** Both call functions that are not in the game or in the
files that came with them. By the code, a server then kicks every joining player except the host. See
[What is missing](#what-is-missing).

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission | one game on one map |
| scan | to use the scan key on a vehicle or structure |
| stock | shipped with the game |
| library | a script that others load to use its functions |
| exec | to load another script, with a line such as `exec("duelStdLib.cs");` |
| callback | a function that the game calls when something happens, such as `vehicle::onScan()` |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |
| dot-operator variable | a value kept on an ID, such as `%player.cash` |
| script class | a name given to an object in the `.mis`; it gets callbacks of its own |
| AI | a vehicle driven by the computer |
| HUD | the display on a player's screen |
| dedicated server | a server started on its own, with nobody playing on it |
| host | the player who starts a server from the Create Game screen |

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [What is missing](#what-is-missing)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [Commands for the server's admin](#commands-for-the-servers-admin)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [The other duel scripts](#the-other-duel-scripts): an older, simpler kind
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

### About this page

This page was written from reading the scripts and the maps. **The mod was not checked in a running game.** Two copies of
the library are known, and this page describes the newer one, of 2020, unless it says otherwise. You can skip
**Evidence and details** on a first read.

<details>
<summary>Evidence and details</summary>

- Both copies are marked "v1.300", but they are not the same. The file dates inside their archives are 4 October 2017
  and 7 September 2020. The head of the library gives no date.
- Line numbers on this page are those of the 2020 copy.
- What was read: the scripts and the maps' `.mis` files.
- General rules of the language are in [`BASICS.md`](../BASICS.md) and [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).

</details>

## What it does

The game calls the mode "Scan Duels". Besides the duels it has:

- AI opponents
- betting
- a scoreboard of victories
- warnings and bans for players who disturb a duel
- arenas, if the map has them

### Status and colour

Every player has a status. The team colour of their vehicle shows it:

| Status | Team | Meaning |
|---|---|---|
| `NoDuel` | Yellow | free |
| `Challenged` | Blue | made or received a challenge |
| `Prefight` | Purple | challenge accepted, waiting for the start |
| `InDuel` | Red | fighting |

A player or an AI in a duel is called a duelist on this page.

### A duel between players

1. A free player scans another free player. Both become `Challenged`, and the scanned one gets a message.
2. The scanned player scans back. Both go to `Prefight`.
3. About 10 seconds later the fight is announced to everyone, and both are `InDuel`.

A challenge that is not answered ends after about 10 seconds. The messages say 15 and 20: see
[Known problems](#known-problems).

Two players with the same IP address cannot challenge each other while `$duel::antiCheat` is on.

### A duel with an AI

Scanning a free AI starts `Prefight` at once. The AI is ordered to guard the player after 3 seconds, and to attack them
after 15.

### How a duel ends

| What happens | Result |
|---|---|
| A duelist's vehicle is destroyed | a loss for them, a victory for the opponent |
| A player destroys the AI they duel | counts as a victory |
| A player loses to an AI | counts as a loss |
| A player is destroyed by nobody else during `Prefight` | also a loss |
| A player leaves the server during a duel | counts as losing it |

The winner is healed and reloaded, and is free again.

### Players who interfere

| Who does what | What follows |
|---|---|
| A free player hits another player | a message |
| A duelist only targets someone other than their opponent | a message with an alarm sound |
| A duelist hits a duelist other than their opponent | a warning, if `$duel::penaltyEnabled` is on |

With the default `$duel::maxWarnings` of 3, the second offence is a temporary ban and the third a permanent one.
Warnings are kept by IP address, so a player cannot clear them by joining again on the same map.

### Damage outside a duel

The library tries to stop it: it makes only Red hostile, and only to Red. Whether the game then really stops such damage
in a deathmatch is not known.

### AI duelists

At the mission start the library loads `$duel::maxAI` vehicles from its `duelAI_NN.veh` files. Each gets a random name
and random pilot values, and is sent along a path of random markers near its drop point.

A destroyed AI is replaced. An AI that wins a duel is healed and goes back to its path.

### Betting

Players start with $1000. They bet by scanning structures of the map:

1. Choose a duelist. Only players can be chosen, not AI duelists.
2. Raise or lower the stake, in steps of 100.
3. Place the bet.

A bet on the winner pays the stake back plus 10 percent. A bet on the loser is lost. The winning duelist gets half of
the last payout.

### Scoreboard

The columns are Rank, Cash, Victories and Losses. Rank is left out when `$duel::ranked` is off, and Cash when
`$duel::betting` is off.

At the end of a mission, victories and losses go back to 0. Cash is kept, and raised to $1000 if it was less.

<details>
<summary>Evidence and details</summary>

- All of this section is from `duelStdLib.cs` [C].
- Leaving counts as losing because a player who leaves the server is destroyed [R, 1.003r and 1.000].
- The warning message counts one too high: "Warning 2 of 3" at the first.
- Damage outside a duel: `duel::onMissionStart()` calls `setHostile()` so that only Red is hostile, and only to Red. The
  author's comment says that this "Prevents damage out of duels". The library also puts `$server::TeamDamage` back to
  false every half second.

</details>

## The files

The mod's files are not included with this document.

| File | What it is | Found in |
|---|---|---|
| `duelStdLib.cs` | the library, 2017 copy | `duel_mapsandstuff.rar` |
| `duelStdLib.cs` | the library, 2020 copy | `duels.rar` |
| `duel_names.cs` | the list of AI names (handles of community players); only the 2020 copy uses it | `duels.rar` |
| `arrayFunctions.cs`, `stringManager.cs` | Drake's helper scripts, which both copies exec | `duels.rar` only |
| `duelAI_01.veh` to `duelAI_10.veh` | the vehicles of the AI | both |
| `DUEL_City_on_the_Edge.cs`, `.mis` | a map | both |
| 16 more `DUEL_*.cs` with `.mis` | maps | `duel_mapsandstuff.rar` |

### What differs between the two copies

| | 2017 copy | 2020 copy |
|---|---|---|
| AI at the start | 14 | 20 |
| A destroyed AI | not replaced | replaced |
| AI pilots | four fixed ones, "Low Level Duelist" to "Expert Duelist" | one for each AI, with random values and a name from `duel_names.cs` |
| Reading a player's address | `dataFromString()` | `stringM::explode()` |
| Port in the join log | written | empty |
| Admin password | in the file | a different one, in the file |

### The maps

- **Sixteen are versions of the stock `DM_` maps,** from `DUEL_Avalanche` to `DUEL_Twin_Siege`.
- **`DUEL_Earth_Arena`, by `:e: Drake`, is new:** one arena and betting consoles, on the terrain of the stock map
  `Starsiege_Football`.

<details>
<summary>Evidence and details</summary>

sha256 of the library, to tell which copy you have:

```
5538826704bffeb8c804dc6dbf2b3af0ca46835008cadbe08ec2dc6438aabdb7  duelStdLib.cs  2017 copy
af675b9776805d8d40348243650e571083f0fa87529b419cc3d5501951b83718  duelStdLib.cs  2020 copy
```

- 14 AI in the 2017 copy: `$duel::maxAI` is 15 there, and the loop stops one short.
- A destroyed AI is not replaced in the 2017 copy because the call for one new AI makes none.
- Pilot ids: 30 to 33 in the 2017 copy; 100 and up in the 2020 copy.
- Fifteen of the sixteen stock versions have a `.mis` that is byte for byte the stock one. `DUEL_Cold_Titan_Night.mis`
  is the stock map with one betting console added.

</details>

## What is missing

Each copy calls functions that are neither in the game nor in the files that came with it:

| Copy | Function it needs | What is known |
|---|---|---|
| 2020 | `String::getSubstr()` and `String::len()` | the stock game has neither |
| 2017 | `dataFromString()` | not in the `stringManager.cs` that is known |

**Without them the library cannot read a player's IP address.** By the code, two things follow:

- **Every player except the host is kicked** half a second after joining, with a message that begins "Currently IP
  Banned".
- **Every duel between two players is refused.** The anti-cheat test finds two equal (empty) addresses.

### What you could try

- **2020 copy:** add the two short functions, from Starsiege Nova's `Nova_Lib.cs`, to a script loaded before the
  library. This is a suggestion: no known script does it, and it was not run. The load may then take very long.
- **2017 copy:** copy `dataFromString()` out of `logStdLib.cs` by ^TFW^ DarkFlare. Do not load `logStdLib.cs` itself: it
  stops at a syntax error above that function. The archive with this copy has neither helper script, so you also need
  the two from `duels.rar`. This was not run either.

<details>
<summary>Evidence and details</summary>

**The 2020 copy**

- `stringM::explode()` in `stringManager.cs` calls both functions.
- `String::len()` is a command of the Memstar add-on, according to Drake's own `DUAL_newFunctions.cs`. That list does
  not name `String::getSubstr()`.
- `Nova_Lib.cs` defines both as script functions, built from `strlen()`, `strAlign()` and `strAlignR()`.
  `stringManager.cs` has a `strAlignR()` with the same arguments.
- Why the load may take very long: at every load the library also splits the name list of `duel_names.cs`, 1,850
  characters, with the same function, one character at a time. `strAlignR()` walks through the whole remaining list for
  each. That is over a million passes of its loop.

**The 2017 copy**

- The `stringManager.cs` that is known has the file date 30 August 2020, so an older version of that file must have been
  meant.
- `logStdLib.cs` says that its `dataFromString()` comes from `stringManager.cs`. The syntax error is in line 14.

**Why players are kicked**

- `%player.IP` stays empty.
- `duelPlayer::onAdd()` compares the address with every place of the two ban lists, and with one empty place after them.
  An empty address matches the empty place.

</details>

## Installing and running

There is no readme. What follows comes from the scripts.

### On the server

First deal with the missing functions: see [What is missing](#what-is-missing). Then:

1. Put the maps, the library and its helper scripts into the folder `multiplayer\`, like the stock libraries. The 2020
   copy also loads `duel_names.cs`.
2. Put the `duelAI_NN.veh` files there too (`NN` is a number, as in `duelAI_01.veh`). If you have none, set
   `$duel::AI = false;` in the map, after the line that execs `duelStdLib.cs`.
3. Change the admin password. It is written in `duelStdLib.cs`, in `remoteAdminLogin()`, and everyone who has the file
   knows it.
4. On a dedicated server, put the lines below into the server's own file. No server file comes with the mod.

**The server hangs if the AI are on and no `duelAI_NN.veh` file is there.** The library keeps looking until it finds
one.

```
$server::TeamPlay = false;
allowVehicle(8, false);
allowVehicle(17, false);
```

The two `allowVehicle()` lines forbid the Disruptor tanks. Set `$server::TimeLimit` in the same file: the library shows
the time left on the HUD and warns 5 minutes before the end.

### On the players' machines

Nothing to install; the library calls no client script. The files do not say whether a player needs the map files. As a
general rule, on a terrain that came with the game they do not.

### The join log keeps IP addresses

While `$duel::playerLog` is true, the library writes each joining player's name, the date and their IP address to
`DUEL_playerLog.txt`. To stop it, set `$duel::playerLog = false;` in the map, after the exec.

<details>
<summary>Evidence and details</summary>

- The map scripts exec the library and its helpers by name.
- `duel::loadAI()` looks for `multiplayer/duelAI_01.veh` and so on. If none is there, its loop never ends.
- `remoteAdminLogin()` is at line 1291.
- The library's `setDefaultMissionOptions()` sets the options and forbids the two Disruptor tanks (vehicle ids 8 and
  17). The comment there calls it "a teleporting bug".
- Only the Create Game screen calls that function [R, 1.004; E, retail 1.000 and 1.004]. That is why a dedicated server
  needs the lines in its own file.
- The join log: lines are appended. The 2017 copy also writes the port. The host's own player is left out.
- A leaving player is written only on a map whose `player::onRemove()` calls the library, as only `DUEL_Earth_Arena`
  does.

</details>

## Making a map for it

**A plain duel map needs nothing special in the `.mis`.** Any deathmatch map will do.

### The map's script

1. Copy the `.mis` and `.cs` of a deathmatch map under a new name that starts with `DUEL_`.
2. In the `.cs`, exec `multiplayerStdLib.cs`, then `duelStdLib.cs`.
3. Take out the line that execs `DMstdLib.cs`. No known duel map loads it.
4. Take out the map's own `setDefaultMissionOptions()`, which would replace the library's.
5. **After** the line that execs `duelStdLib.cs`, set `$duel::missionName`, `$duel::author` and any
   [setting](#settings) you want to change.
6. Define the callbacks listed below, and add your map's own lines to them.

**A setting above the exec, or in the server file, is lost.** The library writes its defaults each time it is loaded.

From `DUEL_Earth_Arena.cs` (`:e: Drake`), shortened where marked:

```
exec("multiplayerStdLib.cs");
exec("duelStdLib.cs");

$duel::missionName = "Earth Arena";
// ...
$duel::arenaCount = 1;
// ...
function vehicle::onScan(%scanned, %scanner)
{
	duelVehicle::onScan(%scanned, %scanner);
}
```

`$duel::arenaCount` is the number of arenas. Leave that line out on a map without them: the default is 0.

### The callbacks

Each callback of the map calls one function of the library, with the same arguments:

| In your map | Calls |
|---|---|
| `onMissionLoad()` | `duel::onMissionLoad()` |
| `onMissionStart()` | `duel::onMissionStart()` |
| `onMissionEnd()` | `duel::onMissionEnd()` |
| `player::onAdd(%player)` | `duelPlayer::onAdd()` |
| `player::onRemove(%player)`, for the join log | `duelPlayer::onRemove()` |
| `vehicle::onAdd(%vehicleId)` | `duelVehicle::onAdd()` |
| `vehicle::onAttacked(%attacked, %attacker)` | `duelVehicle::onAttacked()` |
| `vehicle::onScan(%scanned, %scanner)` | `duelVehicle::onScan()` |
| `vehicle::onTargeted(%target, %vehicleId)` | `duelVehicle::onTargeted()` |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | `duelVehicle::onDestroyed()` |

### Arenas and betting

These need objects in the `.mis`. `DUEL_Earth_Arena.mis` has all of them except `arenaSelect`.

| Object | Class or name | Use |
|---|---|---|
| Group `MissionGroup\Arena1`, `Arena2`, ... | exact name | one for each arena |
| Groups `challengerDrops` and `challengedDrops` in it | exact names | nav markers, which are points on the map (`SimMarker`); each duelist is put on a random one of their group |
| A structure of script class `np`, `pp` | next, previous | choose a duelist to bet on |
| A structure of script class `iw`, `dw`, `pb` | increase, decrease, place bet | change the stake, place the bet |
| A structure of script class `arenaSelect` | | choose the arena for one's own challenges; in none of the known maps |

**Place the markers at the right height.** The library puts duelists at the marker's own height and does not look for
the ground.

<details>
<summary>Evidence and details</summary>

- That a plain map needs nothing special is shown by the fifteen maps whose `.mis` is the unchanged stock one.
- `DUEL_Earth_Arena` has 23 markers in each of the two groups. Its players drop at 32 drop points outside the arena, and
  the winner of an arena duel is sent back to one with `reDrop()`.

</details>

## Settings

All are set at the top of `duelStdLib.cs`. A map changes them after the exec, for example `$duel::AI = false;`.

### General

| Global | Default | Meaning |
|---|---|---|
| `$duel::missionName` | empty: the mission's name | shown in the game info |
| `$duel::author` | empty: "None Specified" | shown in the game info |
| `$duel::playerLog` | `true` | write the join log |
| `$duel::gameTimer` | `true` | show the time left on the HUD |
| `$duel::antiCheat` | `true` | no duel between two players with the same IP address |
| `$duel::ranked` | `true` | the Rank column |
| `$duel::modeColor["NoDuel"]` and the other three | see [Status and colour](#status-and-colour) | team colour of each status |

### AI and arenas

| Global | Default | Meaning |
|---|---|---|
| `$duel::AI` | `true` | AI duelists |
| `$duel::maxAI` | 20 (2017 copy: 15) | how many AI duelists |
| `$duel::AIRange` | 10 | the highest number of a `duelAI_NN.veh` file to choose from |
| `$duel::arenaCount` | 0 | number of arenas; 0 is a map without them |

### Betting settings

| Global | Default | Meaning |
|---|---|---|
| `$duel::betting` | `true` | the Cash column and the line in the game info. It does not switch the betting structures off |
| `$duel::startCash` | 1000 | cash of a new player |
| `$duel::wageIncrement` | 100 | step of the stake |

### Warnings and bans

| Global | Default | Meaning |
|---|---|---|
| `$duel::penaltyEnabled` | `true` | warnings and bans |
| `$duel::maxWarnings` | 3 | the offence that brings the permanent ban; one less brings the temporary one |
| `$duel::autoKickClearTime` | 5 | length of a temporary ban, in minutes; at least 1 (see [Known problems](#known-problems)) |

### Debugging

| Global | Default | Meaning |
|---|---|---|
| `$duel::enableHook` | `false` | `true` switches **off** the vehicle functions for adding, attacks and scans |
| `$duel::processHook` | `false` | `true` stops the event process, the library's [loop for repeated work](#one-loop-for-all-repeated-work) |

<details>
<summary>Evidence and details</summary>

- `$duel::minWage` is in the file too, but is not used.
- The comment above `$duel::betting` says "This is to remain false until the future update", yet the file has true.

</details>

## Commands for the server's admin

Type these in the server console. Put the player's ID in place of `player ID`:

| Call | Effect |
|---|---|
| `duel::tempIPBan(player ID, "reason");` | temporary ban |
| `duel::permIPBan(player ID, "reason");` | permanent ban |
| `duel::viewBans();` | list the permanent bans with their slot numbers |
| `duel::unbanIP(slot);` | lift one |
| `duel::process();` | start the event process again after it was stopped, for example by `flushConsoleScheduler()` |

**Every ban ends at the next map,** the "permanent" ones too: see [Known problems](#known-problems).

From a player's console, log in first. The login lasts until the player leaves:

```
remoteEval(2048, AdminLogin, "password");
```

Then `remoteEval(2048, DuelKick, player ID, "reason");` gives the temporary ban. The same with `DuelBan` gives the
permanent one.

<details>
<summary>Evidence and details</summary>

- The name and reason that `duel::viewBans()` shows can belong to another ban: temporary bans use the same list of
  reasons.
- The comment in the file says `%player` for `duel::unbanIP()`, but the function takes the slot.

</details>

## How it hooks into the game

**The map keeps the callbacks.** The library defines no `player::` or `vehicle::` callback itself. A callback that your
map leaves out keeps its stock definition and does no duel work.

**The library defines these, which are called by name:**

- `setDefaultMissionOptions()`
- `initScoreBoard()`
- the scan handlers of the six script classes in [Arenas and betting](#arenas-and-betting)

A map that defines one of them again below the exec replaces it.

### What is not there

- **Nothing of `DMstdLib.cs`.** The maps do not load it; the library has its own scoreboard, rules text and death
  messages.
- **No final scores in the mission log.** The map's `onMissionEnd()` replaces the stock one, which writes them. No
  function of the library writes kills to that log either.

The stock heal and ammo pads still work, through `multiplayerStdLib.cs`. **If your map has pads and its own
`player::onRemove()`, copy the pad code from the one in `multiplayerStdLib.cs` into it.** That code
frees the pad on which a leaving player stood.

### Names to avoid in your map

Besides the `duel::` functions the library uses general names. Do not give them to functions of your own:

- `setMode()`, `resetDelay()`, `smodFocus()`, `getCoords()`, `getDrop()`, `isNull()`, `getIndex()`
- `getRank()`, `getCash()`, `getVictories()`, `getLosses()`, `deathArraySize()`

### Useful to a map

`duel::addEvent("script text;", seconds, true);` runs the text again and again until the mission ends. Call it in the
map's `onMissionStart()`. The library's own line that runs `duel::processCheck()` every 300 seconds:

```
duel::addEvent("duel::processCheck();", 300, true);
```

A quotation mark inside the text is written `\\\"`.

The library keeps these dot-operator variables:

| On | Variables |
|---|---|
| a player ID | `.status`, `.target` (the opponent), `.victories`, `.losses`, `.cash` |
| an AI's vehicle ID | `.status`, `.target`, `.isAI`, and its number `.nid` |

<details>
<summary>Evidence and details</summary>

- That the stock `onMissionEnd()` writes the final scores to the mission log: [S, `missionStdLib.cs`].
- The pad code is in `player::onRemove()` of `multiplayerStdLib.cs`. Its comment asks any script that overrides it to
  include that code. `DUEL_Earth_Arena.cs` does not, but it has no pads.
- `\\\"` is used in line 197. It is needed because `addToArray()` puts the text through `eval()` once more.

</details>

## Techniques worth knowing

All pieces are from `duelStdLib.cs` (`:e: Drake`).

### A library that leaves the callbacks to the map

The library's functions have names of their own, such as `duelVehicle::onScan()`. The map keeps the real callback, calls
the library in it, and can add lines before or after.

### One loop for all repeated work

`duel::process()` schedules itself every half second and goes through a list of events. Each event has its text, its
interval and an on/off flag. An interval of 0 means every pass.

- `duel::onMissionStart()` adds its repeated work with one `duel::addEvent()` line each.
- `duel::onMissionEnd()` calls `flushConsoleScheduler()` and clears the list, so no loop outlives its mission.

### Messages as data

Each death message is a piece of script in a list. A map adds a message by filling the next number, with no change to a
function:

```
$death_message["InDuel", 0] = "getHudName(%destroyer) @ \" conquered \" @ getHudName(%destroyed) @ \"!\"";
```

`duel::deathMessage()` counts the list, picks one at random and runs it with `eval()`. There `%destroyed` and
`%destroyer` have their values.

## Known problems

All were read in the code; none is stated by the author. The most serious one is in
[What is missing](#what-is-missing).

### Bans and times

- **Every ban ends at the next map.** The "permanent" bans, the temporary ones and the stored warnings are all without
  effect after a mission change. None is saved to a file.
- **Times are half as long as stated.** An offer lasts about 10 seconds, and a "5 minute" ban about two and a half
  minutes.

### Bets and ranks

- **A lost bet can stay open.** It then pays out when that player later wins.
- **A duelist who destroys themself pays the wrong bettors:** bets on them count as won.
- **A second bet is refused** while the player first bet on is in a duel.
- **The rank is unreliable.** It goes wrong when another player has the same victories and losses.

### For script writers

- **`duelAI_10.veh` is never used.** If you add files, number them from 11 and raise `$duel::AIRange`.
- **`duel::removeEvent()` damages other events.** `duel::toggleEvent(index, false);` switches one off safely.
- **The time in the join log is not a time.** `realTime()` is no command of the game, and no known file defines it.
- **Text from players goes into `eval()`,** which runs text as script. A quotation mark in a player's name or in the
  admin's reason can break or change the line that `duel::permIPBan()` runs.

<details>
<summary>Evidence and details</summary>

- **Bans:** loading a map loads the library again, and its `createArray()` lines empty the first place of each list. A
  list counts as empty from its first empty place on. When a new ban fills the first place, older ones behind it count
  again.
- **Times:** the offer time, the wait before a fight (both 20) and the ban time in seconds go down by 1 on each pass of
  the process, which runs twice a second.
- **The lost bet:** `duelVehicle::onDestroyed()` removes a bet on the loser only by moving the next bet over it. With no
  next bet, the lost one stays.
- **The wrong bettors:** destroyer and destroyed are the same player.
- **The second bet:** the test meant for "their opponent, too" compares that player with themself.
- **The rank:** `getRank()` counts the players one has beaten, but another player with the same victories and losses
  replaces the count by a number worked out from the player ID.
- **`duelAI_10.veh`:** `duel::loadAI()` handles numbers above 10 and below 10, not 10 itself.
- **`duel::removeEvent()`:** it removes interval and flags by value, so other events with the same values lose theirs.
- **`eval()`:** `addToArray()` builds a line of script from its value. `duel::permIPBan()` passes it the player's name
  and the admin's reason.

</details>

## The other duel scripts

These are older, simpler, and separate from Drake's library. They hold the whole mode in the map's own script, after
`multiplayerStdLib.cs` and `DMstdLib.cs`. Seventeen different scripts are known, and they share the same code. Most
heads call it "fairplay".

### The rules they share

1. Scan a player to challenge them.
2. When they scan back, "Start fighting!" is announced.
3. Whoever hits a player they are not paired with is destroyed. This does not happen when one of the two is an AI, or
   for a second or two after the attacker was in a kill.
4. The destroyer of a player is reloaded and, except in the two Club Virus scripts, healed.

There is no status, no betting and no join log. The scoreboard is the one of `DMstdLib.cs`.

### Which scripts there are

| Script | By | Found in |
|---|---|---|
| `DUELS.cs` | {KOD}~Darkstar~HC | loose file |
| `DUELS_2.cs` to `DUELS_11.cs` | D.I Juice | loose files |
| `DF_FP_Sc_COE-r.cs`, `DF_FP_Sc+Tm_COE-r.cs` | Dangerfreak | `maps.zip` |
| `IHI_FROZENDUELS.cs` | \|3\|-\| | loose file |
| `DM_Milliardos_Place.cs`, `Club Virus.cs` | \*~Milliardo~\* | `mills_maps.zip` |
| `DM_Mills_and_Snows_Place.cs` | \*~Milliardo~\* with TAO~Ldr. Snowman | `mills_maps.zip` |
| `DM_Mill's_and_Snow's_Place.cs` ("Duels by IHI") | \*~Milliardo~\* with (IA)Ldr. Snowman | `mills_maps.zip` |
| `DM_Dueling_Haven.cs` | \*~Milliardo~\* with $EKA$Eagle | `mills_maps.zip` |
| `ClubVirus_TFWEdition.cs` | \*~Milliardo~\* | `clubvirus_tfwedition.zip` |

Who wrote the first one is not known.

### To use one in your map

1. Copy its `vehicle::` callbacks and `interrupt()` into your map's script, after the exec lines. `interrupt()` is the
   clock that counts `$time`.
2. Put these three lines into `onMissionLoad()`:

```
$server::TeamDamage = true;
$irq = 1;
interrupt();
```

No object is needed in the `.mis`.

**Dangerfreak's two are different.** They have no `interrupt()`, so leave out the lines `$irq = 1;` and `interrupt();`.
They need `lost()` and the file `DF_RemoteLib.cs` instead.

**The callbacks replace those of `DMstdLib.cs`.** Its death messages and the kill lines of the mission log are gone. In
a deathmatch, `vehicle::onAdd()` no longer puts every player on the Red team.

**Weapon bans need a second place on a dedicated server.** Most of these scripts ban missiles, mines and a few other
weapons, in functions that only the Create Game screen calls. A dedicated server must repeat the bans in its own file.

### One that does not work

`IHI_FROZENDUELS.cs` as it is known does not have the mode at all. A line in `player::onAdd()` is a syntax error, so
that function and everything below it, all the duel code included, is never loaded.

| | The line |
|---|---|
| In the file | `messagebox(THIS IS DUELS NOT DM!");` |
| It should read | `messagebox(%p,"THIS IS DUELS NOT DM!");` |

<details>
<summary>Evidence and details</summary>

**The files**

- `DUELS_2.cs` to `DUELS_11.cs` are ten files, one of them named `DUELS_10(UNIQUE).cs`; they are seven different
  scripts. \*~Milliardo~\* has six.
- The files dated earliest are `DUELS_2.cs` to `DUELS_8.cs`, 21 February 2000.

**The shared rules** [C]

- They share the variables `.ziel` (German for target, the opponent) and `.nziel` (the player one has challenged), on
  the vehicle ID.
- `vehicle::onAttacked()` destroys the attacker with `healObject(%attacker,-50000);`. It does not act for a second or
  two after the attacker was in a kill (`.timeout`), nor when one of the two is an AI.

**Differences**

- The bans are in `setDefaultMissionItems()` or `setDefaultMissionOptions()`.
- Dangerfreak's two are version 1.4. In them an unanswered challenge ends after 10 seconds, and a player who is already
  fighting cannot be challenged. The `+Tm` file adds a 3-second countdown and destroys whoever hits the opponent before
  it ends.
- `DUELS.cs` execs `iai\param.cs`, a file of the separate InstantAI script, at every scan: the line is inside its
  `vehicle::onScan()`.

</details>

## Credits and sources

The makers of the maps are as the heads of the scripts name them.

| Work | By |
|---|---|
| Dueling Standard Library, its helper scripts, `DUEL_Earth_Arena` | `:e: Drake` |
| `DUEL_Fear_in_Isolation` | Youth in Asia, modified by `:e: Drake` |
| `DUEL_Mercury_Rising` | GMAN, modified by `:e: Drake` |
| the other maps | Chupie Doll & Youth in Asia, modified by `:e: Drake` |

<details>
<summary>Evidence and details</summary>

Read for this document:

- both copies of `duelStdLib.cs`, `arrayFunctions.cs`, `stringManager.cs` and `duel_names.cs`
- the 17 `DUEL_*.cs` maps and their `.mis` files
- `DUAL_newFunctions.cs` (`:e: [eC] Drake`), the string functions of `Nova_Lib.cs`, and `dataFromString()` in
  `logStdLib.cs`
- the scripts of [The other duel scripts](#the-other-duel-scripts)
- stock `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs` and the stock `DM_` maps

</details>

## How we know

What this page says about the mod was read in the scripts and the maps, and not checked in a running game. The tags in
the folded parts mean:

| Tag | How the fact is known |
|---|---|
| [C] | read in a community script |
| [S] | read in a script shipped with the game |
| [R, 1.004] | seen in a run of the game, with the version that was run |
| [E, 1.004] | read in the game's own program, with its version |

The [R] and [E] facts are general facts about the game, taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
