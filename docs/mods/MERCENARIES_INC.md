# Mercenaries, Inc.

Mercenaries, Inc. is an unfinished server mod for Starsiege multiplayer, made by Orogogus in 2001. Players log in to an
account, hunt AI Cybrids together for pay, and spend the money on vehicles and AI drones.

This page helps you run it, play it, make a map for it and learn from it. It describes **server 0.2.2 with client 0.4**,
the last of each. It was read in the mod's files, not checked in a running game.

**Before you run it:** the accounts file holds passwords in plain text, and a player's name or password can break it.
Read [Personal data](#personal-data) and [Known problems](#known-problems) first.

**Words used on this page**

| Word | Meaning |
|---|---|
| mission, map | one game on one map: a `.mis` (objects) and a `.cs` (script) |
| lobby | where players log in and choose missions |
| Cybrids | the enemies, driven by the computer (AI) |
| drone | an AI vehicle that a player buys |
| library | a script that many maps load |
| stock | came with the game |
| keymap | a file of key settings |
| player ID, vehicle ID | the game's numbers for them |
| `$global` | a variable that every script can see |
| dot-operator variable | a value kept on an ID: `%player.MImoney` |
| script class | a name in the `.mis` that joins an object to its functions |

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Keys and commands](#keys-and-commands)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

Skip **Evidence and details** at first.

## What it does

One mission type exists, **Seek and Destroy**: find the enemies and destroy them all. The server starts in a lobby, and
one game goes like this:

1. Players **log in** with a key.
2. Someone **scans** the mission building until a mission they want comes up, then **shoots** it to launch it.
3. The server loads the mission's map. Each player presses the login key again to **confirm** their vehicle.
4. The players destroy the Cybrids, and are paid.
5. The server goes back to the lobby that the mission's map names.

A chosen mission is loaded with a normal mission change.

<details>
<summary>Evidence and details</summary>

- The author's scripts page describes the mod: "A server script using random missions and persistent player stats to
  model mercenary games such as Mechwarrior 1 or Elite. Incomplete."
- The scripts say the same. Players are greeted with "a Starsiege script under testing", and a new account gets money
  "for testing purposes".
- Thirteen server versions are known, 0.0.1 (February 2001) to 0.2.2 (July 2001), and four client versions.
- The rules of the script language are in [`BASICS.md`](../BASICS.md) and [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). How to read scripts like these is in
  [`READING_SCRIPTS.md`](../READING_SCRIPTS.md).
- What was read: the scripts, the `.mis` files and the author's texts.

</details>

### Logging in

The login key sends the player's password to the server, which looks for the player's name in its saved list:

| The name is | What happens |
|---|---|
| new | the player is signed up with that password and receives $80,000 |
| known | the password must be the same as before |

The login lasts until the player leaves the server. A second login in the lobby only reports the balance.

<details>
<summary>Evidence and details</summary>

- The function is `remoteMercs::Login(%player, %password)`.

</details>

### In the lobby

The buildings work by being scanned or shot:

| Building | Scan it | Shoot it |
|---|---|---|
| `missionSelect` | shows everyone the next mission of the list | launches that mission 5 seconds later |
| `lobbyTransport` | names the next lobby to the player who scans | moves the server to that lobby 5 seconds later |
| `moneyRankings` | the five richest accounts, drones included | nothing |
| `dronefarm` ("Drones R Us", Mars only) | puts the next drone model on show and gives its price | nothing |
| `bioderms` (Mars only) | next drone pilot: L1, L5, L10 | nothing |

- The names are the buildings' script classes or object names.
- A scan of `missionSelect` tells the place, the difficulty, the total pay, and the bounty and transport percent.
- The player who shoots `missionSelect` must be logged in.
- If someone else is not logged in, the first shot only warns. The mission then launches once all have logged in, or at
  a second shot.

**Your own drone model (Mars only).** Drive onto the pad under the trigger `cloneadrone`. A trigger is an area that
notices a vehicle coming in. This one stores a copy of your vehicle as a further drone model for everyone, if its fit
(its weapons and components) is new.

### Drones

Your drones have numbered places, called slots. To buy a drone, in the Mars lobby:

1. Scan `dronefarm` until the model you want is on show.
2. Scan `bioderms` to choose the pilot, the AI that drives the drone: level 1, 5 or 10 (L1, L5, L10).
3. Press a drone key, Ctrl+1, 2 or 3. It buys the model on show into that slot.

A drone that was in the slot is refunded in full.

The price is ([the vehicle's value](#money) + 500) times the pilot's factor:

| Pilot | Factor |
|---|---|
| L1 | 0.5 |
| L5 | 10 |
| L10 | 20 |

- **Fill the slots in order, from Ctrl+1 on.** A gap can break the server's accounts file: see
  [Known problems](#accounts).
- **You cannot sell a drone** without buying another.

<details>
<summary>Evidence and details</summary>

- `Mercs::forfeitDrone()`, which would sell a drone, is written, but nothing calls it.

</details>

### Missions

Each lobby keeps a list of seven missions, and replaces a mission once it is launched. Each mission is made from three
random numbers, called parameters. Their ranges stand in the lobby's template file, `MercsIncMissionTemplate<lobby>.cs`:

| Parameter | Meaning | Mars | Earth | Pluto |
|---|---|---|---|---|
| 0 | number of enemies: *n* gives 2*n*-1 or 2*n* of them | 1-2 | 1-4 | 2-10 |
| 1 | vehicle class, 1 to 10 | 1-2 | 1-4 | 1-10 |
| 2 | pilot class, 1 to 10 | 1-2 | 3-6 | 5-10 |

The difficulty is the average of the three, rounded. On the whole, a harder mission pays more.

<details>
<summary>Evidence and details</summary>

- At each load of the lobby, each of the other missions has a 20% chance of being replaced too, except the last in the
  list.
- For the vehicle class and the pilot class there is some chance of another class than the one drawn.
- The total pay is a random base of 60 to 300 times the average squared.
- The transport fee is 0 to 3% of the value of the player's own vehicle.
- The bounty is 0.75 to 8% of the value of each enemy that the player or their drones destroy.

</details>

### Seek and Destroy

1. You drop in. You are told your vehicle's value and the transport fee, and the vehicle is kept shut down.
2. Press the login key to confirm. The mission starts when every player who logged in at the lobby has confirmed. One
   who stays in the vehicle screen holds up the others.
3. Enemies appear in groups of one to six. The distance and direction of each group are announced. They hold fire for
   4 seconds.
4. The mission is **won** when all enemies are destroyed, by whomever. It is **lost** when no confirmed player is left
   alive.
5. Everyone is paid, and the lobby loads 10 seconds later.

**Your vehicle is destroyed when you drop in** if it is worth more than your account, if you did not log in at the
lobby, or if you come once the mission runs.

<details>
<summary>Evidence and details</summary>

- Each group stands around a point between `$MIminDistance` and `$MImaxDistance` from the first player's vehicle.

</details>

### Money

| What | When | How much |
|---|---|---|
| Mission pay | the mission is won | the total pay, split evenly among the logged-in players who did not abort |
| Bounty | won or lost | a percent of the value of each enemy you or your drones destroyed |
| Transport fee | won or lost | a percent of your vehicle's value, taken off |
| Your vehicle | only when it is lost, at once | its full value; then no transport fee is due |
| Aborting | two presses, then 10 seconds | $50 and all earnings, but not the vehicle |

- Players who died still get their share of the mission pay.
- A payout is never negative, and an account never goes below 0.
- **Leaving a running mission costs you your vehicle,** if you had confirmed it. The game destroys the vehicle of a
  player who leaves the server, and the script treats it as lost.

A vehicle's value is its chassis plus every component and weapon.

<details>
<summary>Evidence and details</summary>

- The game destroys the vehicle of a player who leaves the server [R, 1.000 and 1.003r].
- The values come from tables in `MIConfigCosts.cs`.
- Free: Talon, light laser, light autocannon, micro reactor, light engine, basic sensor, basic computer and Carlam
  armor.

</details>

## The files

The mod's files are not included with this page. The server part is `mercs_0_2_2.zip`, and the part for players is
`mercsclient_0_4.zip`.

The files you are most likely to open:

| File | What it is |
|---|---|
| `Server_MercsInc.cs` | dedicated server file: starts the server |
| `MercsInc_LobbyStdLib.cs` | lobby library: login, accounts, mission choice, drones |
| `MI_SandD_StdLib.cs` | Seek and Destroy library |
| `MercsIncMarsA`, `MercsIncEarthA`, `MercsIncPlutoA` (`.cs`, `.mis`) | the three lobbies |
| `MercsIncLobbyList.cs` | the lobbies the transport offers |
| `MercsIncMissionTemplate<lobby>.cs` | what missions a lobby can make: map, ranges, pay |
| `MIConfigCosts.cs` | the value tables |

These data files are **written by the server** while it runs:

| File | What it holds |
|---|---|
| `MercsIncPlayerList.cs` | the accounts, passwords included |
| `MercsIncMissionList<lobby>.cs` | the lobby's present missions |
| `MIPCList.cs` | the list of the drone models that players can buy |

The client zip holds `MercsIncKeymap.cs`, a keymap, and `Merc Talon.veh`, a vehicle design that costs nothing.

**The zips hold no terrain.** The `.mis` files name these terrain files, each a `.ted.vol`:

| Map | Terrain |
|---|---|
| Mars lobby | `DM_City_on_the_Edge` |
| Earth lobby | `Starsiege_Football` |
| Pluto lobby | `campaign\human\HE1` |
| Mars missions | `campaign\human\cin_hb` |
| Earth missions | `DM_Terran_Conquest` |
| Pluto mission | `DM_Fear_in_Isolation` |

<details>
<summary>Evidence and details</summary>

**The other files of `mercs_0_2_2.zip`**

| File | What it is |
|---|---|
| `MercsInc_WhatsNew.txt` | the author's list of changes |
| `MI_Mars_3`, `_3b`, `_3c`, `MI_Earth_2a`, `_2b`, `_2c`, `MI_Pluto_1a`, each with `_SandD` (`.cs`, `.mis`) | the seven mission maps |
| `MercsIncUnitList.cs`, `MercsIncAIList.cs` | the enemies' vehicles and pilots, with the chances for each class |
| `MIPlayerClone.cs` | stores player designs as drones |
| `MercsIncMultiplayerStdLib.cs` | a few lines in place of the stock `multiplayerStdLib.cs` ("Severely abbreviated") |
| `MI_*.veh` | the enemy vehicles |
| `MIPCVeh-0.veh` to `-15.veh` | the first 16 drone models |

**Which copy is described here**

sha256 of the main files:
```
508648fe22298721df2e7d1f4de78fc7cd6008691598b1f97df5025fb91bb135  MercsInc_LobbyStdLib.cs   0.2.2
1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb  MI_SandD_StdLib.cs        0.2.2
bfa89c5b2d060acc542dafa00081df9dc281fd2cf91e378def2f3277d5fe7a8a  Server_MercsInc.cs        0.2.2
8135d8b310c0c50f754294ef9bd50e54214870715ce8a790f93400f4b737cdea  MercsIncKeymap.cs         client 0.4
```

`$missionName` in the lobby library still reads "Mercenaries, Inc. v0.1.1". The zip's name and the change list give
the version.

**The versions.** The dates are those of the author's download page:

| Version | Date | What changed for a user |
|---|---|---|
| 0.0.1 to 0.0.8 | 2/11/01 to 6/22/01 | one lobby, `MercsInc.cs`; each mission map holds the whole script. From 0.0.4 missions are made from a template |
| 0.0.9 | 6/29/01 | `MI_SandD_StdLib.cs`; lists of enemy pilots and vehicles; `moneyRankings`; no killing in the lobby |
| 0.1 | 7/1/01 | several lobbies (Mars, Earth) and the transport; aborting |
| 0.2 | 7/7/01 | `MercsInc_LobbyStdLib.cs`; drones; a new account gets $80,000 (0.0.3 to 0.1: $8,000) |
| 0.2.1 | 7/8/01 | fixes for drone deaths and a crash; nine more enemy designs |
| 0.2.2 | 7/11/01 | Pluto; drones must be affordable; map distances are obeyed; pay as a plain sum of dice; stored designs get the file name their list gives |
| client 0.0.1 to 0.0.2 | see below; 6/21/01 | a keymap with the login key; then the status key |
| client 0.3 | 7/1/01 | the abort key; login and status move to Ctrl+F1 and Ctrl+F2 |
| client 0.4 | 7/7/01 | the drone keys |

Client 0.0.1 is dated 1/11/01 on the page, but a file in its zip 11 February 2001. The 0.2.2 zip has later files too,
up to 14 July 2001.

</details>

## Installing and running

### The server

The zip has no installation text, so these steps follow from the scripts.

1. Put `Server_MercsInc.cs` in the game folder, like any other server file.
2. Put everything else into `multiplayer\`. The scripts read and write their files there.
3. Make sure that the server can write into `multiplayer\`.
4. Start the server with `Server_MercsInc.cs`: see [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "Start a dedicated server".
   It begins in the Mars lobby, for 8 players, with a time limit of 3000 minutes and no kill limit.

**Leave `$MissionCycling::Stage0` as the only stage.** Stages are the server's list of maps, and the mod changes this
one to pick the next map. The server file has:

```
$MissionCycling::Stage0 = "MercsIncMarsA";
```

**Before you put up a new version, save `MercsIncPlayerList.cs`.** The zip holds one with only a placeholder account,
which would replace yours.

### Personal data

`MercsIncPlayerList.cs` holds every player's name, **password in plain text**, money and drones.

- Keep the file private.
- Tell players to use a password they use nowhere else.
- No IP address is written by the mod.

### Each player

A player needs a key that sends the login. The author's page gives these steps:

1. Copy your own keymap file in the game's `keymaps` folder. Do not use one of the `_def*.cs` files.
2. Rename the copy.
3. Add the key's line at the end.
4. Pick the new keymap with F11 in the game.

The shortest form of the line, from that page, puts the login on Ctrl+M:

```
bindCommand(keyboard0, make, control, "m", TO, "remoteEval(2048, Mercs::Login, \"password\");");
```

**Change `password` first.** `remoteEval(2048, ...)` asks the server to run a command; 2048 stands for the server.

**Do not open a keymap edited this way in the game's own keymap screen.** The author's page warns that this crashes
the game.

`MercsIncKeymap.cs` is a complete keymap with that same placeholder password. Edit it before use, or someone else can
log in under your name.

## Keys and commands

These are the keys of `MercsIncKeymap.cs` 0.4.

**Account and mission**

| Key | Command | In the lobby | In a mission |
|---|---|---|---|
| Ctrl+F1 | `Login`, password | log in; balance | confirm the vehicle |
| Ctrl+F2 | `statusReport` | balance, drones, net worth | distance and direction of an enemy; each press gives the next one |
| Ctrl+F3 | `abortmission` | nothing | abort; press twice |

**Drones**

| Key | Command | In the lobby | In a mission |
|---|---|---|---|
| Ctrl+1, 2, 3 | `Drone`, 0, 1 or 2 | buy the drone on show into that slot | choose that drone for the next orders |
| Ctrl+A | `Drone`, "All" | nothing | choose all drones |

**Orders to drones, in a mission only**

| Key | Command | Order |
|---|---|---|
| Shift+Q | `AttackOrder` | attack your target |
| Shift+W | `FormOrder` | form up |
| Shift+E | `GuardOrder` | guard your target |
| Shift+R | `HoldfireOrder` | hold fire, on and off |
| Shift+T | `HoldpositionOrder` | hold position, on and off |
| Shift+Y | `ShutdownOrder` | shut down, on and off |

Each key sends `remoteEval(2048, Mercs::<name>, ...)`, with the name from the Command column.

**Some keys do two things.** The same file keeps the usual functions on Shift+R (sensor range), Shift+Y (previous enemy
target) and Ctrl+1 to Ctrl+3 (weapon select).

<details>
<summary>Evidence and details</summary>

- The usual functions are bound to the press of the key, the mod's commands to the release.

</details>

## Making a map for it

### A Seek and Destroy map

It needs very little, since the library makes all vehicles.

**The `.mis`** holds:

- a terrain;
- in `MissionGroup`, the group that holds the map's objects, drop points in `DropPointGroup3`. Drop points are the
  places where vehicles arrive. `DropPointGroup3` is the group of the Red team, to which the library assigns every
  player.

**The `.cs`** can be this short. It is `MI_Pluto_1a_SandD.cs` without its head:

```
$missionName = "Pluto, Omega Sector";  // DM_Fear_In_Isolation, Nighttime
$MissionCycling::Stage0 = "MercsIncPlutoA";

$MIminDistance = 2000;
$MImaxDistance = 2500;

function onMissionStart()
{
	PlutoSounds();
}

exec("MI_SandD_StdLib.cs");
```

- `$MissionCycling::Stage0` is the lobby to go back to.
- The `exec()` line loads the Seek and Destroy library.
- `$MIminDistance` and `$MImaxDistance` say how far away the enemy groups appear.
- **Always write both distances.** The library fills them in only when they are empty, and the values of the last map
  stay.
- **Never use a minimum of 0, or a minimum above the maximum.** With 0, the groups are not placed. With a minimum above
  the maximum, the script loops forever.

`tools/cs_gen.py` can write such a script for you: see [`CS_GEN.md`](../CS_GEN.md), section 16.

<details>
<summary>Evidence and details</summary>

- The mod's seven maps hold no other object for the library.
- The loop that uses the distances is in `Mercs::moveMarker()`. With a minimum of 0 it places nothing; with a minimum
  above the maximum it never ends.

</details>

### List the map in its lobby

**A map that is not in its lobby's template is never chosen.** An entry begins like this, in
`MercsIncMissionTemplatePlutoA.cs`:

```
%MImisTemplates = 1;
%MImisTemplate[0] = "MI_Pluto_1a_SandD";
%MImisTemplateLocation[0] = "Pluto, Omega Sector";
%MImisTemplateType[0] = "Seek and Destroy";
%MImisTemplateParameters[0] = 3;
%MImisTemplateParameterMin[0, 0] = 2;  // Number of targets
// ...
```

1. Copy every line of the entry, from `%MImisTemplate[0]` to `%MImisTemplateBaseBountyPercent[0]`. Do not copy the
   `%MImisTemplates` line.
2. Give the copy the next number. That is the first number in the brackets: `[0]` becomes `[1]`, and `[0, 2]` becomes
   `[1, 2]`.
3. Raise `%MImisTemplates` by one for each entry added.
4. Fill in your map's name, its location and the ranges.

The new map does not appear at once. The mission lists already saved stay as they are, so it comes up only when a
mission is replaced.

<details>
<summary>Evidence and details</summary>

- After the lines shown, the entry goes on with the ranges for `[0, 1]` and `[0, 2]`, then `%MImisTemplateBasePay`,
  `%MImisTemplateBaseTransportPercent` and `%MImisTemplateBaseBountyPercent`.
- The template file is loaded with `exec()` inside the function `Mercs::makeMission()`. Its `%MImisTemplate[...]` lines
  are therefore variables of that function, and they are gone when it returns [C, read].

</details>

### A lobby

Copy one of the three lobbies and change its names:

1. **The `.mis`.** It needs drop points, and structures with the script classes `missionSelect`, `lobbyTransport` and
   `moneyRankings`.
2. **The `.cs`.** Copy `MercsIncPlutoA.cs`. Change `$MIcurrentLobby` and every file name of the mission list and the
   template. The last line, `Mercs::fillMissionList();`, must stay last.
3. **The two data files.** Copy the template and the short mission list file (`$MImissionCount`, `$MItotalMissions`).
4. **The list of lobbies.** Add your lobby to `MercsIncLobbyList.cs` with the next number, and raise `%lobbies` at
   the top of that file.

An entry in `MercsIncLobbyList.cs` is three lines, `%lobby[n]`, `%name[n]` and `%description[n]`:

```
%lobby[2] = "MercsIncPlutoA";
%name[2] = "Pluto, Omega Retreat";
%description[2] = "Omega Retreat on Pluto.  Mission difficulty: 1-10";
```

**To sell drones,** as only `MercsIncMarsA.mis` does, add these in `MissionGroup` itself:

| Object | Its name | Its script class |
|---|---|---|
| a structure | `dronefarm` | `dronefarm` |
| a structure | `bioderms` | not needed |
| an object where the model is shown | `padmarker` | not needed |
| a trigger (optional) | `cloneadrone` | not needed |

The names matter here, not only the script classes.

<details>
<summary>Evidence and details</summary>

- Drop points: the Mars lobby has them in `DropPointGroup2` (Blue, the team the server file allows). The other two have
  them in `DropPointGroup3` (Red, the team the library then sets).
- The trigger works by its name. Its script class in the Mars lobby, `MIcloneadrone`, has no handler.

</details>

## Settings

**For the server's operator**

| Setting | Set in | Default | Meaning |
|---|---|---|---|
| `$MImaxMissions` | each lobby's `.cs` | 7 | length of the mission list |
| `$server::droneSlots` | server file | 3 | meant as the number of drones a player may have, but [stops nobody](#lobby) |
| `$server::TeamDamage` | each library | lobby `false`, missions `true` | damage between team-mates (game versions 1.003 and 1.004 only) |
| 80000 | `Mercs::checkPlayerName()`, twice | - | money of a new account |
| `$weaponST[id]`, `$componentST[id]` | `MIConfigCosts.cs` | - | prices of weapons and components; one that is not listed is free |

- `$server::TeamDamage` is `true` in the server file too, but the libraries overwrite it.
- To change the money of a new account, open `MercsInc_LobbyStdLib.cs` and change both places in
  `Mercs::checkPlayerName()`: the message, and the `Mercs::addMoney()` call.

**For a mission**

| Setting | Set in | Default | Meaning |
|---|---|---|---|
| `$MIminDistance`, `$MImaxDistance` | mission map | 1000, 1500 | distance of the enemy groups |
| `$MImissionParameter[0]` to `[2]` | the lobby | each 1 | the chosen mission's three parameters |
| `$MItotalPay` | the lobby | 800 | its total pay |
| `$MIbountyPercent`, `$MItransportPercent` | the lobby | 1, 1 | its bounty and transport percent |

The defaults of the lobby's values serve a mission loaded without a lobby.

<details>
<summary>Evidence and details</summary>

- `$server::TeamDamage` works in 1.003 and 1.004 only [E].
- The script says of `$MImaxMissions`: "Server ops should set according to preference".
- The chassis prices are in `MIConfigCosts::getVehValue1()` to `getVehValue3()`. A vehicle not named there costs 5000.

</details>

## How it hooks into the game

Every map of the mod, lobby or mission, loads one of the two libraries with `exec()`. The libraries hold **callbacks**:
functions that the game calls when something happens. Both define functions of the same names, and those of the library
loaded last are in effect.

**Your map must not define these again below the `exec` line,** or it replaces the mod's own:

| Library | Functions it needs |
|---|---|
| both | `setDefaultMissionOptions()`, `onMissionLoad()`, `player::onAdd()`, `player::onRemove()`, `vehicle::onAdd()` |
| lobby | also `vehicle::onScan()` |
| Seek and Destroy | also `vehicle::onDestroyed()` |

**You are free to use** `onMissionStart()`, `onMissionEnd()` and `initScoreBoard()`. Each mission map uses
`onMissionStart()` for its sounds.

**What is lost.** Neither library loads the stock `multiplayerStdLib.cs`, `DMstdLib.cs` or `CTFstdLib.cs`. So there are:

- no heal or ammunition pads;
- no stock death messages;
- no scoreboard;
- no line in the mission log when a player leaves.

### Functions for a new mission type

A new mission type would be a library of its own beside this one. It can use:

| Function | What it does |
|---|---|
| `Mercs::addMoney(%player, %money)` | changes and saves an account |
| `Mercs::confirmDrones(%player)` | saves the drones |
| `MIConfigCosts::checkValue(%vehicle)` | returns a vehicle's value |
| `MercsIncUnitList::Generator(%class)` | makes an enemy vehicle |
| `MercsAIList::GetPilot(%class)` | returns a pilot id |

**Pilot ids that are taken.** A `Pilot` block describes an AI driver, and its id is its number. The mod's blocks use
28 to 37 (enemies), and 200, 204 and 209 (drones).

<details>
<summary>Evidence and details</summary>

**The buildings.** The lobby library handles them by script class or name:

- `missionSelect::structure::onScan()` and `onAttacked()`, and the same two for `lobbyTransport`;
- `onScan()` for `moneyRankings`, `dronefarm` and `bioderms`;
- `cloneadrone::trigger::onEnter()`.

**What is lost.** No file of the mod defines a scoreboard. Both libraries replace the stock `player::onRemove()` [S], so
the mission log gets no leave line.

**What is stored on the player ID**

| Dot-operator variable | Meaning |
|---|---|
| `.MIloggedIn` | logged in |
| `.MIid` | place in the saved list |
| `.MImoney` | money |
| `.MIstartMission` | confirmed |
| `.MIabort` | aborting |
| `.MIbounty`, `.MIvehicleCost`, `.MItransportCost` | bounty, vehicle's value, transport fee |
| `.MIdrones` | number of drones |
| `.MIdroneFile[n]`, `.MIdroneDescription[n]`, `.MIdroneCost[n]`, `.MIdroneBioderm[n]` | per slot: the drone's file, description, price and pilot |
| `.MIdrone[n]` | per slot: the drone's vehicle ID |

On a drone's vehicle ID: `.owner` and `.slot`.

**The state of the mission.** `$MIstateOfMission`: 0 not started, 1 in progress, 2 won, 3 lost.

</details>

## Techniques worth knowing

### A login carried from map to map

A dot-operator variable on a player ID stays while the player is on the server, also across a mission change. The lobby
sets `.MIloggedIn`, and the mission library only asks.

The mission library's `player::onAdd()` runs for a player who joins during the mission. It sets the login to 0, so that
player counts as not logged in:

```
%player.MIloggedIn = 0;
```

### One remote command, two meanings

Each library has its own `remoteMercs::Login()`, and the last map loaded decides which one is in effect. So one key
logs in at the lobby and confirms the vehicle in the field.

### A saved list that is a script

The accounts file is itself a script. `Mercs::inscribePlayers()` begins the file with `export()` and adds a line for
each value with `fileWrite()`. The lobby reads it back with `exec()`.

```
export("$MIplaceHolder", "multiplayer\\MercsIncPlayerList.cs", overwrite);
fileWrite( "multiplayer\\MercsIncPlayerList.cs" , append, "$MIPlayers = " @ $MIPlayers @ ";");
```

**This way of saving has two dangers:** empty values, and text typed by players. See
[Known problems](#accounts).

<details>
<summary>Evidence and details</summary>

- A dot-operator variable on a player ID stays across a mission change [C; R, 1.000].

</details>

## Known problems

The author calls the mod incomplete and still under testing. The rest was read in the code.

### Accounts

**A gap in the drone slots breaks the accounts file.** It happens when slot 0 is empty and another is filled: a first
drone bought with Ctrl+2, or drone 0 lost while drone 1 lives.

- The file gets a line that the game cannot read, and nothing after that line is read.
- At the next server start, the accounts behind the broken line are missing, and those players are signed up anew.
- The file stays broken until it is mended by hand.
- The drone in the higher slot is also not brought into missions.

What to do: keep copies of `MercsIncPlayerList.cs`, and fill the slots from Ctrl+1 on.

**Names and passwords are written into a script unchecked.** A quote character in one breaks the file in the same way,
and could add commands that the server runs at the next lobby load. On an open server, refuse such text in
`remoteMercs::Login()` first, or do not run the mod.

**A player who loses their vehicle does not lose all their drones,** although the message says so. It can also leave
the gap described above.

<details>
<summary>Evidence and details</summary>

- **The gap.** The drones are saved with a loop that runs to the *number* of drones, not over the slots. An empty slot
  gives a line like `$MIPlayerDroneCost[1, 0] = ;`. That is a syntax error, and nothing after it is read. The values
  still stand in memory, so it shows only at the next server start.
- **The lost vehicle.** `vehicle::onDestroyed()` lowers the count while its loop runs to that count, so of two drones
  the first is cleared, which leaves the gap. It saves with `Mercs::confirmDrones(%player)`, where `%player` is not set,
  so the file keeps them all until that player next buys or loses a drone.

</details>

### Lobby

- **The transport and the mission building share one setting.** Shooting either loads whatever was scanned last, on
  either building. Scan again the building you mean to shoot.
- **A newly stored drone design may need a server restart.** Whether the game finds it before that is not known.
- **The L5 pilot costs 10 times the price;** the message says "5x price".
- **`$server::droneSlots` stops nobody.** The message is printed, and the drone is bought all the same.
- **The lobby's reset for an empty server does not run.**

<details>
<summary>Evidence and details</summary>

- **New designs.** The game reads only files in an index that it builds at the start [E, 1.004]. Whether `loadObject()`
  finds a `.veh` stored since then is not known.
- **`$server::droneSlots`.** `remoteMercs::Drone()` prints the message and buys all the same. It lets slot 3, the
  fourth, pass without the message.
- **The reset.** `player::onRemove()` tests for a count of 0, but the leaving player is still counted [R, 1.003r]. The
  mission library subtracts 1.

</details>

### Missions

- **A start can hang when someone leaves** while the others wait. If all others have confirmed, nothing repeats the
  check until another player leaves.
- **A mission can become impossible to lose,** when a player confirms and then leaves before the start. If all the
  others then die, the mission goes on until the enemies are destroyed, the last player leaves or the time limit ends.
- **The random starting place seems to be undone.** The script picks a random place for each vehicle, then seems to put
  it back on one of the map's drop points.
- **"All drones" reaches only the first one** for hold fire, hold position and shut down.
- **Form up for all drones does nothing.**

<details>
<summary>Evidence and details</summary>

- **The hanging start.** `player::onRemove()` calls `Mercs::startCheck()`, which still counts the leaving player as not
  ready.
- **Impossible to lose.** `$MIinGamePlayers` goes up when a player confirms, but not down when that player leaves before
  the start.
- **The starting place.** `vehicle::onAdd()` sets a random place, then calls `redrop()` for a logged-in player, which
  puts a vehicle on its team's next drop point [E, 1.004; R, 1.000 and 1.004, on a deathmatch map]. The change list says
  that players start in a different area each time.
- **"All drones".** The cause is a `return` in the loop.
- **Form up.** The order goes to `MissionGroup\PlayerSquad<player ID>`, but the groups are in `MissionCleanup` and
  numbered from 0.

</details>

### Texts that disagree with the files

- **The welcome messages send players to a web page of 2001.** If you run a server, put in your own instructions.
- The change list gives the Pluto map the distances 2000 and 3000. The map has 2000 and 2500.
- The author's main page says that players start with no money. The script gives $80,000.

## Credits and sources

**Author: Orogogus.** The heads of the lobby scripts say so; `MI_SandD_StdLib.cs` names no author.

**Helpers, as the author thanks them:**

| Who | Thanked on the main page for | Credited in the change list with |
|---|---|---|
| Ground Pounder | first server, scripting help, bug reports | seven enemy designs |
| Kayosoni | suggestions and support | designs and a new price table |
| K'vancetre | suggestions and support | nine designs and a revised vehicle list |

<details>
<summary>Evidence and details</summary>

Files read:

- `mercs_0_2_2.zip`, the libraries of the earlier server zips, and the client zips;
- the author's pages: the Mercenaries, Inc. page, "What do I do in a Mercs, Inc. server?", and the scripts page's
  entry, dated 6/10/01.

</details>

## How we know

The mod was not run for this page. The general facts about the game are in [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
Tags in the folded parts say where a fact comes from:

| Tag | Known from |
|---|---|
| none | the mod's own files and the author's texts, as named: the same as [C] |
| [C] | community scripts and texts |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game, without this mod |
| [E], [E, 1.004] | reading the program of the game. This is the weakest: doubt it first |
