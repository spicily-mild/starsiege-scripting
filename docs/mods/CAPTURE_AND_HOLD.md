# Capture and Hold

Capture and Hold is a team game mode for Starsiege multiplayer. Teams take bases by powering down on a base's pad, and
score points for as long as they hold them. Buckaroo Banzai and Kore created the mode. Orogogus wrote the script library
that the later maps share.

With this page you can run the mode on a server, change its settings and make your own map for it. **The mod's files are
not included:** [The files](#the-files) says which downloads hold them.

This page describes version 1.003 of the library `CnHStdLib.cs`, "Last updated 6/3/00", unless it says otherwise. All
of it was read in the mod's files. **It was not checked in a running game.**

## Before you start

- To run the shipped maps you copy files and start the server. No scripting is needed.
- To make a map you need the game's mission editor and a plain text editor such as Notepad.
- It is a team game: the library gives the points to teams.

### Words used on this page

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map |
| library | a script that maps share: here `CnHStdLib.cs`, which holds the whole mode |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the numbers of a player and of the vehicle they drive. They are two different numbers |
| trigger | an area that tells the script when a vehicle enters or leaves it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| path | where an object stands in the map's tree, such as `MissionGroup\B1\trigger` |
| dot-operator variable | a value kept on an object, such as `%capture1.points` |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| Zen pad | a pad that repairs and reloads a vehicle that is powered down on it |
| spoils | the library's word for what a team gets with a base: its turrets and its nav marker |
| nav marker | a point on the map to navigate by |
| stock | as it came with the game |

### On this page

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

### Taking a base

1. A vehicle enters the area of a base's pad.
2. It powers down there.
3. After 5 seconds the base belongs to its team, and everyone reads `<player> seizes <base> for <team>!`.
4. The base's turrets and nav marker change to that team, and the turrets are switched on.

In all known maps the pad is a Zen pad too, so it repairs and reloads the vehicle at the same time.

**Two vehicles that are powered down on one pad stop each other.** Each one sets the count back to 1 for the other. This
is also true for two vehicles of the same team.

<details>
<summary>Evidence and details</summary>

- `Capture::trigger::onEnter()` starts `captureWork()`, which runs once a second while the vehicle is inside (lines
  94-131) [C].
- The 5 seconds are `.timeToCapture` of the base, 5 in every known map. The map sets it.
- The count is kept on the pad, with the vehicle that was last counted (`.lastVehicle`). It starts at 1 when another
  vehicle is counted.
- The count is not set back when the vehicle leaves or powers up. If it returns, and no other vehicle was counted in
  between, the count goes on where it stopped.
- `giveSpoils()` changes the team with `setTeam()` and switches on with `order(..., Shutdown, false)` (lines 137-156).

</details>

### Holding a base

**A held base pays its team at a fixed interval.** In most maps that is 10 points every 60 seconds. When another team
takes the base, the time starts again from zero for the new owner.

Nobody has to stay on the pad. The base stays with the team until another team takes it.

<details>
<summary>Evidence and details</summary>

- `captureScore()` runs once a second for each held base. It adds 1 to `.heldFor` and pays when that equals
  `.secondsToHold` (lines 159-198) [C].
- `CnH_Point_of_Contention_2.cs` pays every 30 seconds. Four bases pay 15 points, and one pays 20: see the maps'
  table under [The files](#the-files).

</details>

### The team score

| What happens | Points for the team |
|---|---|
| the interval of a held base is over | the base's points, usually +10 |
| one of its players destroys a vehicle | +3 |
| one of its turrets destroys a vehicle | +3 |
| one of its players' vehicles is destroyed by a player | -2 |

**The first team at the point limit wins.** Everyone gets a message box, and 10 seconds later the map ends. The
mode's server file sets the limit to 500.

The scoreboard shows this:

| Table | Columns |
|---|---|
| Players | Team, Squad |
| Teams | Score, Players, Kills, Deaths |

The library also counts a score for each player: 3 for a kill, -2 for a death, 5 for a captured base. It does not
show it. See [Showing the players' scores](#showing-the-players-scores).

<details>
<summary>Evidence and details</summary>

- `getTeamScore()` adds the holding points, 3 for each kill and -2 for each death (lines 273-296) [C].
- A turret's kill is recognised by the name that `getHUDName()` gives for the destroyer: `"Yellow Turret"` and so on
  (lines 233-236). The game has these four names (stock `Gui.Strings.cs`) [S], and a turret made by a script was
  called "Yellow Turret" [R, 1.003r]. Whether the name changes when a base changes hands was not checked.
- A vehicle destroyed by a turret is not counted as a death: the function returns before it reaches the deaths (line
  238).
- The limit is tested in `captureScore()` and after a vehicle is destroyed by a player. `missionWin()` shows the box
  and calls `missionEndConditionMet()` 10 seconds later.
- On a dedicated server that call moves to the next map of the cycle; a hosted game starts the map again [C].

</details>

## The files

The mod's files are not included with this document. `cnhpack.zip` (also found as `CnHPack.zip`) holds all of the
current ones:

| File | What it is | Where it goes |
|---|---|---|
| `CnHStdLib.cs` | the library, version 1.003 | `multiplayer\` |
| `Server_CH.cs` | the dedicated server file | the game folder |
| ten maps, `CnH_*.cs` and `.mis` | see the next table | `multiplayer\` |

| Map | Author | Bases | Points |
|---|---|---|---|
| `CnH_Battlefield_Earth_2` | Orogogus, Kore, and Buckaroo Banzai | 5 | 10 each |
| `CnH_City_on_the_Edge_2` | Orogogus, Kore, and Buckaroo Banzai | 5 | 10 each |
| `CnH_Point_of_Contention_2` | Buckaroo Banzai | 1 | 10, every 30 seconds |
| `CnH_Circular_Logic` | Killin is fun | 5 | 20, 10, 10, 15, 15 |
| `CnH_Fog_and_Fighting` | Killin is fun | 5 | 10 each |
| `CnH_Grassy_Canyon` | Killin is fun | 3 | 10, 10, 15 |
| `CnH_Icy_Front` | Killin is fun | 3 | 10 each |
| `CnH_Mercury` | Killin is fun | 4 | 10 each |
| `CnH_Stonehenge` | Ditto | 2 | 10 each |
| `CnH_Testbed` | not named in the file | 4 | 10 each |

All maps are for the Yellow and Purple teams, except `CnH_Stonehenge`: that one is for Red and Blue. `CnH_Testbed` is a
sample that shows a teleporter script.

<details>
<summary>Evidence and details</summary>

- Neither copy of `CnHStdLib.cs` has an author line. Its instructions are signed "Orogogus", and it names Orogogus's
  page as its download.
- The maps use terrain files that the zip does not contain, because they come with the game. Four maps use terrain of
  stock multiplayer maps, such as `CTF_Balance_of_Power.ted.vol`. Six use campaign terrain and name its folder too,
  such as `campaign\Cybrid (Advanced)\CA4.ted.vol`.
- `cnhpack1.zip` has the same library and seven of these maps, and also two older maps with no library:
  `CnH_Battlefield_Earth` and `CnH_City_on_the_Edge`.

sha256 of the main files (a number that tells you whether you have the same file):

```
778d509cccf841fd9b39b68074c37dcf7040780c8fd7adad1d996b313821a3e5  CnHStdLib.cs    1.003
87fa302e42893e76336985971596798b54714110ee67218e7c0f3e8619c9cdf2  CnHStdLib.cs    1.002
0ea04611414489123fdee80de077213cb38f6a40421d9bd1c313e12b9b8d5622  CandHstdLib.cs  10/31/99
44eaa9bc8d9767312a81e7caeb915d506ab1c2f0c36f810812285b09ff0f454c  Server_CH.cs
```

</details>

### Versions

| Version | Date in the file | What it means for a user |
|---|---|---|
| `CandHstdLib.cs` | 10/31/99 | rules, scoring and scoreboard, but no pad code. No known map loads it |
| the two older maps | not given | the mode written out inside each map, for Yellow and Purple |
| `CnHStdLib.cs` 1.002 | 4/28/00 | no point limit; the board shows the players' scores |
| `CnHStdLib.cs` 1.003 | 6/3/00 | point limit; the players' scores are hidden |

**Versions 1.002 and 1.003 have the same file name.** The old one comes in `CnH_Testbed.zip` and `starsparkle2.zip`. If
you unpack one of those over the pack, you lose the point limit. Line 2 of the file shows the version.

<details>
<summary>Evidence and details</summary>

- `CandHstdLib.cs` is in `CandH.zip`, with the two older maps. There the maps' scripts are dated 27 December 1999.
- Orogogus's page says of the rewrite (5/24/00): "Rewrote the entire stdlib basically from scratch". The author had not
  been able to test it then, "since you need at least two people to really test it out".
- The changelog in 1.003 dates version 1.002 to 5/28/00; the file of 1.002 itself says 4/28/00.
- 1.003 also has a later change, 6/5/00: a point limit below 1 becomes 9999. Without it a game hosted from the menu
  would "register a win after the first point was scored", as the head explains.
- The older maps pay 10 points every 90 seconds.

</details>

## Installing and running

1. Copy `CnHStdLib.cs` and the maps (`.cs` and `.mis`) into the `multiplayer` folder of the game.
2. Copy `Server_CH.cs` into the game folder.
3. Open `Server_CH.cs` in Notepad and set the server's name, the point limit and the time limit.
4. Start the server from the game folder:

   ```
   Starsiege.exe -s Server_CH.cs
   ```

More about dedicated servers is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

**Players need to install nothing.** The mode has no client script, and all ten maps use terrain that comes with the
game. Only the server needs the map files.

You can also host a map from the game's menu. Then there is no real point limit unless `$server::PointLimit` is set.
**Choose team play there.** Seven of the ten maps can also be started as a deathmatch, but the library pays teams only.

**Three things in `Server_CH.cs` to know**

- It allows only the Yellow and Purple teams.
- Its cycle has eight of the ten maps. `CnH_Stonehenge` and `CnH_Testbed` are not in it.
- It forbids both cloaking devices.

**Do not add `CnH_Stonehenge` to this cycle.** That map is for Red and Blue, and a dedicated server reads the allowed
teams only once, when it starts. Run it on a server of its own. Read [Known problems](#known-problems) about it
first.

<details>
<summary>Evidence and details</summary>

- No readme is known. The steps follow from the head and comments of the library and of `Server_CH.cs`, and from how
  stock maps and server files are placed.
- The server file sets `$server::TimeLimit` 30, `$server::MaxPlayers` 16 and `$server::FragLimit` 0, and calls
  `allowComponent()` with `FALSE` for components 830 (Chameleon) and 831 (Cuttlefish cloak).
- That a dedicated server reads `$server::TeamPlay` and the `$server::AllowTeam...` values once [E, 1.000 and 1.004; R,
  1.003r].
- With no limit set, the library makes it 9999 (line 63).
- `CnH_Circular_Logic`, `CnH_Grassy_Canyon` and `CnH_Icy_Front` set `$server::AllowDeathmatch` to `false`. The other
  seven set it to `true`.
- That only the server needs a map on the game's own terrain is explained in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player
  cannot join" [C].

</details>

### Personal data

The library writes no log. The older `CnH_City_on_the_Edge.cs` in `cnhpack1.zip` does: it adds the name of each player
who joins or leaves, with date and time, to `multiplayer\serverlog.txt`.

<details>
<summary>Evidence and details</summary>

That map also keeps the player's address in `%player.IP`, but does not write it to the file. The copy of the map in
`CandH.zip` has no log.

</details>

## Making a map for it

Copying a working map is the shortest way. `CnH_Mercury` (Killin is fun) is a plain one: four bases and no code of its
own.

1. Copy `CnH_Mercury.cs` and `CnH_Mercury.mis`, and give both copies the same new name, such as `CnH_My_Map`.
2. Build your bases in the mission editor: see [What the .mis must hold](#what-the-mis-must-hold).
3. In the `.cs`, set `$missionName` to the new name. Keep that line above the two `exec` lines.
4. In `onMissionStart()`, write one block for each base: see [The block for a base](#the-block-for-a-base).
5. Write your own functions **below** `exec("CnHStdLib.cs");`.

To learn how such a script is built, read Orogogus's tutorial "Example #1: Capture and Hold". It places a pad and its
trigger in the mission editor and writes a first script for them. The known copy stops early: its base can be taken,
but pays no points.

`tools/cs_gen.py` can write such a map script for you ([`CS_GEN.md`](../CS_GEN.md), section 18). The `.mis` you make yourself.

### What the .mis must hold

| Object | What to set | Example in `CnH_Mercury.mis` |
|---|---|---|
| a trigger for each base | script class `Capture`; a size that covers the pad | `MissionGroup\B1\trigger` |
| the pad building | nothing; the script does not use it | `MissionGroup\B1\hZendark1` |
| turrets | a different name for each turret of a base | `MissionGroup\B1\T1` to `T4` |
| a nav marker | a name | `MissionGroup\B1\nav` |
| drop points | a group for each team | `DropPointGroup1` (Yellow), `DropPointGroup4` (Purple) |

**The script class is what makes a pad work.** Without it the library never hears of the trigger.

Put each base in a group of its own, such as `B1`. Then every base can use the same simple names inside.

The library does nothing to the turrets until a team takes the base. What they do before that depends on how you set
them in the mission editor.

<details>
<summary>Evidence and details</summary>

- The head of the library says of the triggers: "These must have a script class of Capture". Every pad that the ten maps
  name has it. Seven of the maps write it `capture`; the script does not mind the case.
- `CnH_Fog_and_Fighting` and `CnH_Grassy_Canyon` list turrets only, no nav marker.
- In the maps the trigger stands where the pad is. Its box is 40 to 50 meters long each way, in `CnH_Stonehenge`
  25 x 25 x 20, with "Is Sphere" on. A trigger ends at its box all the same, so it reaches 20 to 25 meters from the
  middle of the pad (10 to 13 in `CnH_Stonehenge`), plus the vehicle's own size [E, 1.004]. A stock pad of
  40 x 40 x 40 caught a Herc at 20 meters and not at 50 [R, 1.004 and 1.000].
- Red uses `DropPointGroup3` and Blue `DropPointGroup2`, as Orogogus's tutorial lists them. `CnH_Mercury` has 15 drop
  points for each of its teams.
- The tool `mis_tree.py` lists the paths of a `.mis`.

</details>

### The top of the script

From `CnH_Mercury.cs` (Killin is fun):

```
$missionName = "CnH_Mercury";

exec("multiplayerStdLib.cs");
exec("CnHStdLib.cs");
```

Keep this order:

- `$missionName` comes first, because the library puts it into the rules text as it loads.
- `multiplayerStdLib.cs` is the stock library that has the Zen pad code. `CnHStdLib.cs` comes after it, so that its
  scoring function replaces the stock one.

Below these lines the map says in `setDefaultMissionOptions()` which teams it is for. The Create Game screen reads that;
a dedicated server uses its own file.

### The block for a base

This is the first base of `CnH_Mercury.cs`:

```
function onMissionStart()
{
  %capture1 = getObjectId("MissionGroup\\B1\\trigger");
  %capture1.timeToCapture = 5;
  %capture1.timeCounted = 0;
  %capture1.lastVehicle = 0;
  %capture1.owner = 0;
  %capture1.secondsToHold = 60;
  %capture1.heldFor = 0;
  %capture1.name = "Alpha Base";
  %capture1.points = 10;
  %capture1.zen = 1;
  %capture1.spoils = 5;
  %capture1.spoil[0] = "MissionGroup\\B1\\T1";
  %capture1.spoil[1] = "MissionGroup\\B1\\T2";
  %capture1.spoil[2] = "MissionGroup\\B1\\T3";
  %capture1.spoil[3] = "MissionGroup\\B1\\T4";
  %capture1.spoil[4] = "MissionGroup\\B1\\nav";
  ...
```

The next base starts with `%capture2 = getObjectId(...)`, and so on. In quotes, each `\` of a path is written twice.

| Variable | Meaning | In the maps |
|---|---|---|
| `.timeToCapture` | seconds powered down on the pad to take the base | 5 |
| `.secondsToHold` | seconds between two payments; a whole number | 60, once 30 |
| `.points` | points for each payment | 10, 15 or 20 |
| `.name` | the name in the messages | `"Alpha Base"` |
| `.zen` | 1: the pad repairs and reloads too | 1 |
| `.spoils` | how many `.spoil[...]` lines follow | 2 to 6 |
| `.spoil[0]`, `.spoil[1]`, ... | paths of the turrets and the nav marker | |
| `.timeCounted`, `.lastVehicle`, `.owner`, `.heldFor` | the library's own working values | 0 |

**Two easy mistakes**

- `.spoils` is a count, and `.spoil[...]` starts at 0. With five lines the last one is `.spoil[4]`.
- When you copy a block for the next base, change the number in **every** line.

**Leave `.owner` at 0.** The library's head offers it as a way to give a base to a team from the start. But such a base
pays that team nothing until another team has taken it.

<details>
<summary>Evidence and details</summary>

- The meanings are from the head of the library, "Instructions for mapmakers" (lines 28-58) [C].
- `captureScore()` pays when the count *equals* `.secondsToHold`, so a value such as 7.5 never pays.
- **`.owner`.** `giveSpoils()` returns when the player's team already owns the pad (line 149). The call that starts the
  payments comes after that line. The value would be `"YELLOW"`, `"BLUE"`, `"RED"` or `"PURPLE"`: the head does not say
  so, the code does.
- `CnH_Point_of_Contention_2.cs` writes its block in `onMissionLoad()`. The head of the library names
  `onMissionStart()`, and the other maps use that.

</details>

## Settings

### In the server file

| Global | In `Server_CH.cs` | Meaning |
|---|---|---|
| `$server::PointLimit` | `500` | team points that win the map. Below 1 it becomes 9999 |
| `$server::TimeLimit` | `30` | minutes until the next map |
| `$server::FragLimit` | `0` | kills until the next map; 0 is no limit |
| `$MissionCycling::Stage0` to `Stage7` | the eight maps | the order of the maps |

### In the map, below the exec lines

The library sets these each time it loads. To change one for your map, set it **below** `exec("CnHStdLib.cs");`.

| Global | Default | Meaning |
|---|---|---|
| `$killPoints` | `3` | points for a kill |
| `$deathPoints` | `2` | points lost for a death |
| `$basePoints` | `5` | points for the player who takes a base (hidden score) |
| `$ZenWaitTime` | `40` | seconds until a used pad is ready again |
| `$ZenHealRate` | `400` | repair in each second on the pad |
| `$ZenAmmoRate` | `8` | percent of the ammunition in each second on the pad |

**The rules text keeps the old numbers,** because the library has already built it. A line `setRules();` below your
changes builds it again. No known map does this; it is a suggestion.

<details>
<summary>Evidence and details</summary>

- The library's last line calls `setRules()` (line 418) [C].
- `CnH_Point_of_Contention_2.cs` (Buckaroo Banzai) sets all six below the `exec` lines. It makes `$basePoints` 10, so
  its rules text still says 5.
- The Zen pad gives out repairs for the first third of `$ZenWaitTime`, then is empty until the time is over [S,
  `multiplayerStdLib.cs`].

</details>

### Showing the players' scores

The library's author switched the players' columns off and left the lines in place: Score, Kills, Deaths and Base
captures. To show them, open `CnHStdLib.cs`, find `initScoreBoard()`, and remove the `//` in front of these eight lines:

```
//   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_SCORE;
//   $ScoreBoard::PlayerColumnFunction3 = "getPlayerScore";
```

These are the first two. The others have the same names with the numbers 4, 5 and 6. This is a change to the library,
so it works for every map.

<details>
<summary>Evidence and details</summary>

- The lines are 325-328 and 333-336. The head says that they stay hidden "unless the server admin uncomments the
  appropriate lines below".
- The count of captured bases is set to 0 only when a player joins, so it goes on through the next maps.

</details>

## How it hooks into the game

The library defines these callbacks. **If your map defines one of them again, the library's stops working.**

| Function | What the library does in it |
|---|---|
| `vehicle::onAdd()` | keeps the player's name and team colour. **Without it no base can be scored** |
| `vehicle::onDestroyed()` | death messages, kills, deaths, point limit |
| `player::onAdd()` | sets the captured bases to 0 and shows the welcome line |
| `Capture::trigger::onEnter()`, `onLeave()` | the pads |
| `initScoreBoard()`, `setRules()` | the scoreboard and the rules text |

To add something of your own, copy the library's whole function into your map, below the `exec` lines, and write your
lines after it.

### What a map no longer gets from the game

- **No warning for team killers.** The stock function destroys the vehicle of a player who destroys a team mate, and
  kicks the player at the second time. The library's function does not call it.
- **No log line for players who join.** The stock deathmatch library writes one; this mode does not load it.

The library has no remote commands. `CnH_Testbed.cs` adds two of its own.

<details>
<summary>Evidence and details</summary>

- `vehicle::onDestroyed()` replaces the one of `multiplayerStdLib.cs`, which calls `antiTeamKill()` [S].
  `CandHstdLib.cs` had a call to it, but with a wrong variable name.
- `player::onAddLog()` writes the join line [S, `missionStdLib.cs`]. The library's `player::onAdd()` does not call it,
  as `DMstdLib.cs` does.
- `vehicle::onAttacked()` and the stock pads (`ZenAll` and others) also stay in effect: `CnH_Point_of_Contention_2.mis`
  uses two `ZenAll` triggers.
- The remote commands of the newer `CnH_Testbed.cs` are `remoteGetMyTargetName()` ("Everyone attack ...!" to the team)
  and `remoteDropMyNavHere()`. The copy in `CnH_Testbed.zip` has neither.

</details>

## Techniques worth knowing

### Many objects, one function

The older maps have a separate set of functions for each base: `giveAlphaTurretsToThisGuy()`,
`giveBravoTurretsToThisGuy()` and so on. The library has one function for all of them. Each trigger carries its own
values, and the function reads them from the trigger it is given (`CnHStdLib.cs`, Orogogus):

```
for(%i = 0; %i < %capturedPad.spoils; %i++)
{
  setTeam(%capturedPad.spoil[%i], %team);
  order(%capturedPad.spoil[%i], Shutdown, false);
}
```

So a sixth base needs only a sixth block in the map.

### A repeating check that ends by itself

`captureWork()` calls itself again one second later, but first asks whether it is still wanted:

```
function captureWork(%this, %object)
{
  if(%object.inTrigger == 0) return;
  ...
  schedule( "captureWork(" @ %this @ ", " @ %object @ ");", 1);
}
```

`onLeave()` sets `.inTrigger` to 0, and the next call stops. Note how the two values are joined into the text with `@`:
a `%local` inside scheduled text would be empty when it runs.

### Asking "is it still mine?"

`captureScore()` gets the colour of the team that took the base. If the base has changed hands since, it stops:

```
if(%origColor != %capturedPad.owner) return;
```

Nobody has to cancel anything when a base changes hands. The new owner's own call does the counting.
This is so in the library. In the older `CnH_City_on_the_Edge.cs` a base lost and won back within 90 seconds has two
timers, and both pay.

### Choosing a target by scanning

In `CnH_Testbed.cs` a player scans a structure of script class `gateway` to choose a base. Then they walk through a
trigger of script class `teleporter` and land near that base, at most 500 metres away along each map axis. Only bases
of their own team can be chosen. With no base chosen, they go back to a drop point.

## Known problems

All of these were seen in the code. The fixes are suggestions and were not tested.

### In the library

- **A player who destroys their own vehicle gains a point for their team.** It counts as a kill (+3) and a death (-2).
- **Destroying a team mate also gains a point,** for the same reason, and nothing stops it: see
  [what a map no longer gets](#what-a-map-no-longer-gets-from-the-game).
- **Everyone who joins reads a test message:** `Bugfix testing for Capture and Hold.  Please report problems on the
  Editing and Scripting forum`. To change it, edit the text in the library's `player::onAdd()`.
- **The rules text says "usually" for a reason.** It names 10 points, 60 seconds and 5 seconds, whatever the map sets.

<details>
<summary>Evidence and details</summary>

- `vehicle::OnDestroyed()` does not compare the destroyer with the victim, nor their teams (lines 225-253) [C]. The
  game names the vehicle itself as the destroyer when nobody else damaged it [S; R, 1.000]. If somebody had
  hit it before, that attacker gets the kill.
- `Capture::trigger::onLeave()` does not call the stock `Zen::onLeave()`. The pad therefore goes on treating the last
  repaired vehicle as its user, and that player can read the pad's messages far away from it.

</details>

### In `CnH_Stonehenge`

**No team gets points for a base, or for a player's kill.** The base's turret and nav marker do change to the team, but
no message says so. The map has its own `vehicle::onAdd()`, which replaces the library's. So the team colour of the
players is never stored, and the library cannot tell whom to pay.

The fix is to delete that function from the map. Its only line stores the vehicle's name, which nothing uses.

<details>
<summary>Evidence and details</summary>

- The map's function sets `%vehicleId.name`. The library needs `%player.color` and `%player.name`.
- With no colour stored, line 149 of the library compares an empty value with `.owner`, which is 0. The game takes these
  as equal [R, 1.000, 1.003r and 1.004]. So `giveSpoils()` stops there, before the message and the payments.
- Deaths are not counted either. A turret's kills do not depend on the colour and still count.
- A colour can be left over from an earlier Capture and Hold map on the same server, since a variable on a player ID
  outlives the map. Points then go to that colour's team.

</details>

### In other maps

- **`CnH_Point_of_Contention_2`: the nav marker never changes its team,** because its path does not exist. Write
  `MissionGroup\\navMarkers\\navZenOmega`.
- **`CnH_Icy_Front`: taking the first base changes the second base's nav marker,** not its own. In the second block,
  change `%capture1.spoil[2]` to `%capture2.spoil[2]`.
- **`CnH_Testbed`: a teleported player's height is read at the wrong place.** In `teleporter::trigger::onEnter()`,
  change `%y2` to `%y1`.
- **`CnH_Testbed`: left-over test lines send single letters and numbers to everyone.** Delete its `say(0, 0, ...)`
  lines.

<details>
<summary>Evidence and details</summary>

- In four maps some `.spoils` counts are too high: `CnH_Battlefield_Earth_2`, `CnH_City_on_the_Edge_2`,
  `CnH_Circular_Logic` and `CnH_Grassy_Canyon`. The library then also works on spoils with an empty path. The second
  base of `CnH_Icy_Front` has one too. What the game does with those was not checked.
- `%y2` is never set in `CnH_Testbed.cs` (line 203).
- `CnH_City_on_the_Edge_2` has two restart zones far from the bases. When every player on the server is in one, the
  map ends after ten seconds. The `BailOut` functions are in the map's own script.

</details>

## Credits and sources

| Who | What |
|---|---|
| Buckaroo Banzai and Kore | created Capture and Hold, says the head of `CandHstdLib.cs`; also maps |
| Orogogus | the library `CnHStdLib.cs`, maps and the tutorial |
| Killin is fun | five of the ten maps |
| Ditto | `CnH_Stonehenge` |

<details>
<summary>Files read for this page</summary>

- `cnhpack.zip`: the library, the server file and all ten maps, `.cs` and `.mis`
- `cnhpack1.zip`: its two older maps
- `CandH.zip`: `CandHstdLib.cs` and the older maps
- `CnH_Testbed.zip`: library 1.002 and the older `CnH_Testbed.cs`. `starsparkle2.zip` holds the same files
- Orogogus's pages "Scripts" (`scripts.html`, last updated 6/23/01) and "Example #1: Capture and Hold"
  (`SSExample1.html`)
- stock `multiplayerStdLib.cs`, `missionStdLib.cs`, `DMstdLib.cs` and `Gui.Strings.cs`

</details>

## How we know

This page was read in the mod's scripts and `.mis` files, and in Orogogus's pages. Nothing was checked in a running
game. Line numbers are those of `CnHStdLib.cs` 1.003, unless another file is named. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or document; here mostly the mod's own. No tag means the same |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). Only the turret's name comes from a separate test
run. 1.003r is the community's 1.003 build of 2021.
