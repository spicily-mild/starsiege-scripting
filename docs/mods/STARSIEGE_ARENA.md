# Starsiege Arena and Team Arena

Starsiege Arena is a set of multiplayer maps for Starsiege, made by Orogogus in the summer of 1999. Players wait in a
lobby. A teleporter there sends them in pairs into walled arenas, where they fight one against one. Team Arena is the
team version: two teams start in bases high above the map and beam down to fight.

**With this page you can** run the maps on a server, change their settings, make an arena map of your own, and use the
scoring file in another map. It also shows mistakes in the scripts and how to correct them.

What it says was read in the mod's files, its readmes and its author's posts. **It was not checked in a running
game.**

## Before you start

- **The mod's files are not included.** They are in `StarsiegeArena.zip` and `TeamArena.zip`.
- **There is no library.** The rules stand in each map's own script. Only the scoring is a file of its own.
- **Starsiege Arena is the finished one.** Of Team Arena the readme says: "This script is mostly untested". It has a
  mistake that decides the game wrongly: correct it first (see [Known problems](#problems-in-team-arena)).

### The words

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| mission editor | the game's own tool for placing objects on a map |
| arena, box | one walled fighting place. The scripts say "box" |
| lobby | the walled place where players start and wait |
| dedicated server | a server started on its own, with nobody playing on it |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| trigger | an area that tells the script when a vehicle enters or leaves it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |
| dot-operator variable | a value kept on a player or vehicle, such as `%player.opponent` |
| ATR scoring | a score from the ratio of kills to deaths. ATR is the Alpha Technology Release, an early version of the game |
| stock | as it came with the game |

### The contents

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [Using the scoring in another map](#using-the-scoring-in-another-map)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## What it does

### A duel in Starsiege Arena

1. You start in the lobby.
2. You drive onto the teleporter. Your vehicle is repaired and reloaded, and you are moved into an arena.
3. If somebody waits there, the fight is on. Both of you are told the other's name and vehicle.
4. If nobody waits, you do, until the next player comes.
5. The one who is destroyed starts again in the lobby.
6. The winner is repaired, reloaded and moved to another arena at once.

There are no rounds and no end: duels go on until the server changes the map.

**An arena where one player waits is always filled first.** An empty one is used only when nobody is waiting. The
choice among equals is by chance. So with two players on the server, the same two meet again and again.

**When all arenas are full,** a player on the teleporter gets a message and stays in the lobby. A winner with no arena
to go to is put back in the lobby too.

<details>
<summary>Evidence and details</summary>

- All from `StarsiegeArena.cs` [C]. The teleporter is the trigger `BeamHimUp`. `teleportPlayerCheck()` looks for an
  arena, and `teleportPlayer()` chooses one and moves the vehicle.
- The arrival point is one of four, by chance, but at least 50 meters from the waiting player.
- The winner is the opponent set at the start of the duel. The script does not ask who fired the last shot, so a
  player who destroys themselves loses as well.
- The winner's old arena still counts as full while a new one is looked for. That is why, with every other arena in
  use, the winner goes to the lobby.
- `Arena_on_the_Edge.cs` has the same code with two arenas instead of three.

</details>

### In the lobby

- **A vehicle that is hit in the lobby is repaired at once.** This does not make it safe. The readme names two gaps:
  one shot that destroys it outright still counts, and shields and energy are not restored.
- **No vehicle shows on radar,** in the lobby or in an arena. The readme gives the reason: fewer guided weapons
  locking onto people from the lobby.
- **Two tanks are banned,** the Disrupter and the Knights' Disrupter, and so is the Field Stabilizer. See
  [Settings](#settings) for where the ban works.

### The score

The score is:

```
kills / (deaths + 1) * 100
```

Six kills and two deaths make 200. Six kills and no death make 600. So staying alive is worth more than many fights.

**Being destroyed in the lobby, or while you wait alone in an arena, does not count** as a death.

| Scoreboard | Columns |
|---|---|
| Starsiege Arena, players | Squad, Score, Kills, Deaths |
| Team Arena, players | Team, Squad, Score, Kills, Deaths |
| Teams | Score, Players, Kills, Deaths |

<details>
<summary>Evidence and details</summary>

- From `arenascoring.cs` [C]. The game counts kills and deaths itself. `getModKills()` and `getModDeaths()` take away
  what the map counted in `%player.lobbyKills` and `%player.lobbyDeaths`.
- With team play on, the Kills and Deaths columns show the game's own numbers, while the Score column uses the reduced
  ones. The team table uses the game's own numbers throughout.

</details>

### A round of Team Arena

1. Red and Blue start in their own rooms, far above the ground.
2. Each player drives to the ready room at the end of the hall.
3. When every vehicle on the map is in a ready room, the teleporters work for one minute.
4. A player who drives onto one is repaired, reloaded and put at a random place on the surface. Who stands on it when
   it starts must drive off and on again.
5. After that minute, who dies starts again upstairs and has to stay there.
6. When a team has nobody left on the surface, it has lost, and the map restarts.

**Step 6 does not work as written:** see [Problems in Team Arena](#problems-in-team-arena).

<details>
<summary>Evidence and details</summary>

- From `TeamArena.cs` and its readme [C]. The ready room is the trigger class `TeleportArea`, the teleporter the class
  `Beamer`.
- The arrival place lies between -2500, -2450 and 2980, 3000 on the map, 5 meters above the ground.
- The script counts vehicles, not players. A player who is choosing a vehicle is not waited for.
- The count is made each time a vehicle enters a ready room. So if nobody is left on the surface and all are in the
  ready rooms again, the script switches the teleporters on for another minute.
- The rooms stand at a height of 4000. The map keeps old bases on the ground, with heal and ammo pads. They come
  from the stock map `DM_Fear_in_Isolation`, which is named as the basis.

</details>

## The files

The first package has two maps, the second has one.

| File | What it is | Where it goes |
|---|---|---|
| `StarsiegeArena.cs`, `.mis` | the map with three arenas | `multiplayer\` |
| `Arena_on_the_Edge.cs`, `.mis` | the map with two larger arenas | `multiplayer\` |
| `arenascoring.cs` | the scoring for both | `multiplayer\` |
| `Server_StarsiegeArena.cs` | dedicated server file | the game folder |
| `StarsiegeArena_README.txt` | readme | anywhere |

| File in `TeamArena.zip` | What it is | Where it goes |
|---|---|---|
| `TeamArena.cs`, `.mis` | the team map | `multiplayer\` |
| `tarenascoring.cs` | the same scoring file under another name | `multiplayer\` |
| `Server_TeamArena.cs` | dedicated server file | the game folder |
| `TeamArena_README.txt` | readme | anywhere |

The maps use terrain that comes with the game. `StarsiegeArena.zip` is also inside `SMP.zip`, and its files are in
`starsparkle2.zip`.

### Which version have I got?

Only one version of each map is known. The author's web site also offered `StarsiegeArena.cs` alone. That copy has one
extra line, `$nameOfTheGame = "Arena";`. Nothing in the mod reads it, so it changes nothing.

<details>
<summary>Evidence and details</summary>

- `StarsiegeArena.cs` calls itself v1.0. In the zips the files are dated 27 July to 15 August 1999, those of Team
  Arena 1 to 15 August 1999. The author's script page dates Starsiege Arena 15 August and Team Arena 22 August in its
  list, but 2 August in its text.
- All copies of `StarsiegeArena.zip` that were compared are the same file, and so are those of `TeamArena.zip`.
- `arenascoring.cs` and `tarenascoring.cs` are equal, byte for byte.

sha256 (a number that tells you whether you have the same file):

```
1f2716e686143f922444fe1469c0959dd9d770b382335f8c2bfe9f382f1dc033  StarsiegeArena.cs     from the zip
1ab667b39cc9680400be36194ee3d40fde97eac0f23820fcd88b05dd24462cd8  StarsiegeArena.cs     from the web site
d7237969240c415c7bde4e08d3231ca5cb0bc556221bf1cae2f668dbb7a7c378  Arena_on_the_Edge.cs
430c8ea44f21a657f08258e519f42706a2c833db08e1616b6b0be3ff088b6758  arenascoring.cs, tarenascoring.cs
0be95afb4ee440b4f2d9f758501d1b717b42b4ab68ead62b69bf699edceca2fd  TeamArena.cs
```

</details>

## Installing and running

1. Put the `.cs` and `.mis` files of the maps, and the scoring file, into `multiplayer\`.
2. To host from the menu, choose **Create Game** and pick `StarsiegeArena`, `Arena_on_the_Edge` or `TeamArena`.
3. For a dedicated server, put the `Server_*.cs` file into the game folder.
4. In that file, set a time limit. Without one the server stays on its first map: see below.
5. Start the server with that file. The readme's shortcut runs this in the game folder:

   ```
   launch.exe infiniteSpawn starsiege -s Server_StarsiegeArena.cs
   ```

How to start and keep a dedicated server is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

**The Team Arena readme names the wrong mission.** It says to choose `WhackAGoad`, another map of the author's. Choose
`TeamArena`.

### The terrain copies in the readme

The readmes also tell you to copy a stock terrain file and rename it, for example to `StarsiegeArena.ted.vol`. The
three `.mis` files name the stock terrain itself, so the copies should not be needed. The author thought so too: "I
think the .ted.vol file is unneeded". Try without them first.

### Give the server a time limit

In both server files the value of this line is missing:

```
$server::TimeLimit =                               
```

Write a number of minutes and a semicolon:

```
$server::TimeLimit = 30;
```

`Server_StarsiegeArena.cs` lists both arena maps, but the kill limit is 0 and the scripts of these two maps have no
normal end of their own. Without a time limit the second map does not get its turn.

<details>
<summary>Evidence and details</summary>

- The steps are the readmes' [C]. The quotation is from the author's forum post of 26 July 1999 [C].
- Terrain named in the `.mis` files: `DM_City_on_the_Edge.ted.vol` in the two arena maps,
  `DM_Fear_in_Isolation.ted.vol` in `TeamArena.mis`.
- The missing time limit is not a syntax error. The game reads on to the next statement, `$server::MassLimit = 0;`, so
  both become 0. What is known of the language says so; it was not run.

</details>

### What players need

Nothing extra. The terrain comes with the game, so only the server needs the maps' `.mis` and `.cs` files.

### Personal data

The mod writes no log of its own. The game's log, if `$missionLogFile` is set, gets a line for each player destroyed
in a fight, with the names and network addresses of both. Joining and leaving are not logged on these maps.

## Making a map for it

There is no library, so a new arena map is a copy with your own objects. Start from Starsiege Arena.

1. Copy `StarsiegeArena.cs` and `StarsiegeArena.mis` under a new name, the same for both.
2. In the `.cs`, set `$missionName`, `$boxes` and `$spawnPoints`.
3. In the mission editor, build your arenas and place the objects of the next table.
4. If your lobby is somewhere else, change the numbers in `randomTransport()` (below).
5. If your arenas are small, lower the distance of 50 (below).
6. Add the map to the server file, for example `$MissionCycling::Stage2 = "MyArena";`.

### What the `.mis` must hold

| Object | Name | Notes |
|---|---|---|
| The teleporter trigger | `BeamHimUp` | its script class must be `BeamHimUp` too; the author's is 40 x 40 x 40, so it reaches 20 meters each way from its middle |
| One group for each arena | `Box1`, `Box2` and so on | directly in `MissionGroup` |
| Triggers in each of these groups | `spawn1`, `spawn2` and so on | arrival points; only the names matter |
| Drop points | any name | in the lobby: here players start |

Walls and the look of the pad are up to you. The script does not need them. The author adds two tips:

- Write the names with the same capitals as here.
- Move a trigger into its group first and name it afterwards: "the editor will forget their names".

### What the `.cs` must say

The numbers must match the map. From `StarsiegeArena.cs` (Orogogus):

```
$boxes = 3;
$spawnPoints = 4;   
```

**Every arena needs all of the arrival points.** With 4, each `Box` group must hold `spawn1` to `spawn4`.

The scripts load in this order, and the order matters. The map's own functions stand below these lines:

```
exec("multiplayerStdLib.cs");
exec("DMStdLib.cs");
exec("arenascoring.cs");
```

### Two numbers that belong to the map

**The lobby.** A winner with no free arena is put at a random place in a rectangle. These are the corners of the
rectangle in the author's lobby:

```
randomTransport( %victor.vehicleId, -75, -700, -15, -505 );
```

The readme does not mention this line. If your lobby is elsewhere and you leave it, winners land outside.

**The distance.** `while(%nearness < 50)` looks for an arrival point at least 50 meters from the opponent. Keep the
number well below the size of your arena. If no point is far enough away, the loop never ends, and the author warns
that this can crash the mission.

<details>
<summary>Evidence and details</summary>

- The requirements are the readme's and the forum post's, checked against the two `.mis` files [C]. The readme asks
  for a script class on the `spawn` triggers too; in both maps they have none, and the script does not need one.
- Inside the script arenas count from 0, in the `.mis` from 1: `"MissionGroup/Box"@(%Scotty + 1)`.
- `StarsiegeArena.mis` holds a trigger `arenaSpace` in each box. No function in the script answers for it.
- In both maps the drop points stand loose in the group `Lobby`, not in a drop-point group. A missing group makes the
  game use every drop point of the map [E, 1.004], so keep them all in the lobby.
- The 50 is in line 206 of `StarsiegeArena.cs`, the lobby rectangle in line 354. The arenas of `StarsiegeArena.mis`
  are 280 meters wide.
- `randomTransport()` is the stock one there. It puts the vehicle 60 meters above the ground [S].

</details>

### A map for Team Arena

Copy `TeamArena.cs` and `TeamArena.mis` instead, and correct the script first
(see [Problems in Team Arena](#problems-in-team-arena)). The script needs these objects:

| Object | Name | Notes |
|---|---|---|
| A ready room trigger for each team | any name | script class `TeleportArea` |
| A teleporter trigger for each team | any name | script class `Beamer`; it can lie inside the ready room |
| Drop points of the blue team | group `DropPointGroup2` | in the blue room |
| Drop points of the red team | group `DropPointGroup3` | in the red room; the author's map lacks this group |

The landing area is a rectangle in `Beamer::trigger::onEnter()`. Write the corners of your own:

```
randomTransport(%vehicleId, -2500, -2450, 2980, 3000);
```

## Settings

### In the map's script

| Where | Default | Meaning |
|---|---|---|
| `$boxes` | 3; 2 in `Arena_on_the_Edge.cs` | number of arenas |
| `$spawnPoints` | 4 | arrival points in each arena |
| `50` in `while(%nearness < 50)` | 50 | least distance to the opponent on arrival, in meters |
| `setVehicleRadarVisible( %vehicle, False );` | False | `True` shows vehicles; change both lines in `vehicle::onAdd()` |
| `schedule("TeleportersOff();", 60);` | 60 | Team Arena only: seconds the teleporters work |

### In the server file

| Global | Default | Meaning |
|---|---|---|
| `$server::MaxPlayers` | 6 | two for each arena of `StarsiegeArena` |
| `$server::TimeLimit` | missing | minutes for each map: fill it in |
| `$server::FragLimit` | 0 | kills before the map changes; 0 is no limit |
| `$MissionCycling::Stage0`, `Stage1` | the two arena maps | the maps, in turn |

To play only one map, remove the `Stage1` line, or name the same map in both.

### Vehicles and weapons

These lines hold the bans:

```
allowVehicle(17,FALSE);  //KnightDisrupter
allowVehicle(8,FALSE);//Disrupter
allowComponent(875,FALSE);//FieldStabilizer
allowWeapon(3,TRUE);//Disrupter
```

- **The Disrupter weapon is allowed.** The readme says that Disrupter guns "have been removed by default", but the
  last line says `TRUE`. Write `FALSE` to ban the weapon.
- **On a dedicated server the lines in the server file count.** Those in the map are used when you host from the menu.
- **`Arena_on_the_Edge.cs` has no such lines.** Hosted from the menu, it bans nothing. Copy them from
  `StarsiegeArena.cs` into its `setDefaultMissionItems()`.

<details>
<summary>Evidence and details</summary>

- Vehicle 8 is the Terran Disrupter and 17 the Knights' one; weapon 3 is the Disrupter in `datWeapon.cs` [S].
- `setDefaultMissionItems()` and `setDefaultMissionOptions()` are called only by the Create Game screen
  [E, 1.000 and 1.004].

</details>

## Using the scoring in another map

`arenascoring.cs` works without the arena. It needs only the two stock libraries below, and
gives that map ATR scoring.

1. Copy `arenascoring.cs` into `multiplayer\`.
2. In your map's `.cs`, add the last line of these three:

   ```
   exec("multiplayerStdLib.cs");
   exec("DMstdLib.cs");
   exec("arenascoring.cs");
   ```

**It must come after `DMstdLib.cs`.** Both files define the scoreboard, and the one loaded last counts.

To leave some kills and deaths out of the score, add to `%player.lobbyKills` and `%player.lobbyDeaths` in your own
script. If you never set them, nothing is taken away.

**The comment at the head of the file is about another file.** It tells you to add `exec(atrscoring);` to the stock
library. That is the older `atrscoring.cs` by Dr. Awkward, from which this one was made.

<details>
<summary>Evidence and details</summary>

- Compared with `atrscoring.cs`, the file adds `getModKills()` and `getModDeaths()` and uses them in the score and in
  the two deathmatch columns [C].
- An unset dot-operator variable counts as 0 in a sum [R, 1.000, 1.003r and 1.004].
- The download page on Dynamix's players' site credits Dr. Awkward with the older scripts and gives the formula as
  "(kills/deaths +1) X 100".

</details>

## How it hooks into the game

The maps redefine callbacks of the stock libraries. **If you add code, add it inside these functions.** A second
function of the same name would replace the mod's.

| Function | What the arena maps do in it |
|---|---|
| `player::onAdd()` | sets the player's counters |
| `player::onRemove()` | frees the leaver's place in an arena |
| `vehicle::onAdd()` | notes name and vehicle; hides the vehicle from radar |
| `vehicle::onAttacked()` | repairs a vehicle hit in the lobby |
| `vehicle::onDestroyed()` | ends the duel and moves the winner |
| `BeamHimUp::trigger::onEnter()` | the teleporter |

The scoring file redefines `initScoreBoard()`, `getPlayerScore()` and `getTeamScore()`.

`TeamArena.cs` redefines `player::onAdd()`, `vehicle::onAdd()`, `vehicle::onDestroyed()` and `randomTransport()`. It
leaves the other two alone. Its own triggers are `Beamer` and `TeleportArea`.

### What you lose from the stock game

- **The welcome message,** and the log line for joining.
- **Death messages in the lobby** and in the start rooms of Team Arena. In a fight they are shown as usual.
- **Protection against team kills in Team Arena.** The stock library acts on a player who destroys a team-mate; this
  script does not.
- **Heal pads after a player leaves:** the stock `player::onRemove()` frees the pad they stood on. The arena maps have
  no pads. If you add some, add that code too.

<details>
<summary>Evidence and details</summary>

- Each map loads `multiplayerStdLib.cs`, `DMstdLib.cs`, then the scoring file, then defines its own functions. So the
  map's definitions are in effect, and the scoring file's for the scoreboard [C, S].
- Lost with the stock functions: `player::onAddLog()`, `antiTeamKill()`, and the line in `vehicle::onAdd()` that puts
  a deathmatch player on the red team [S].
- Leaving is not logged on stock deathmatch maps either: `multiplayerStdLib.cs` replaces the function that does it [S].
- Each map also defines `onMissionStart()` for the planet's sounds and `onMissionLoad()` for the music [C].
- There are no remote commands and no client script.

</details>

## Techniques worth knowing

This section is for people who write scripts. All pieces are by Orogogus.

### A state for each place

Each arena has a number: 0 is empty, 1 is one player waiting, 2 is full. All decisions read that number. From
`teleportPlayerCheck()` in `StarsiegeArena.cs`:

```
if($boxState[%i] == 1)
{
	%bestCase = 1;
}
else if((%bestCase != 1) && ($boxState[%i] == 0))
{
	%bestCase = 0;
}
```

### Two players who know each other

The script stores each player's opponent on the player. When one is destroyed, the other is found at once:

```
%player.opponent = $boxFirst[%Scotty];
%temp = %player.opponent;
%temp.opponent = %player;
```

Later it reads through the link: `%player.opponent.name`.

### Repair as protection

Orogogus wanted players to be safe in the lobby and asked on the forum for a command. Kore pointed to the campaign
mission `HE3`, where a vehicle is repaired whenever it is hit. In the arena maps that became:

```
if( %player.home == 100 && %player.lobbyKiller == 0)
{
	// No one gets hurt in the lobby, darn it!
	healObject( %defender, 50000 );
```

`%player.home` is the arena's number, and 100 means the lobby.

### A score that leaves some deaths out

The scoring file does not change the game's own counts. It takes away what the map counted itself, an idea DrAwkward
gave on the forum:

```
function getModDeaths(%a)
{
  return( getDeaths(%a) - %a.lobbyDeaths );
}
```

<details>
<summary>Evidence and details</summary>

- The forum threads are of June to August 1999 [C].
- `%player.lobbyKiller` is set to 0 and never to anything else. A player marked with another value would not be
  repaired; no script here uses that.
- Repairing on every hit costs work. johnrich warned on the forum that a laser can call the function three times a
  shot.

</details>

## Known problems

### Stated by the author

- **A player can get out of an arena.** That arena stays occupied until they leave the server or are destroyed.
- **Three or more players can end up in one arena,** or a player can be left in one without an opponent. The readme
  says that this may last until the server restarts.
- **Lobby protection has gaps:** one-shot kills, shields and energy.
- **Team Arena starts with one player.** Nobody checks that both teams have players. One player can go down alone, and
  the game stalls.

### A player who quits during a duel can break an arena

This was read in the code. It is one way to the second problem above.

1. When a player leaves the game, `player::onRemove()` runs first. It marks the arena as "one player waiting".
2. Then `vehicle::onDestroyed()` runs and looks for a new arena for the winner. It can
   find the very arena they are in, and does so whenever nobody waits elsewhere.
3. The winner is put there, and after that the same function marks the arena as empty.

The winner now stands in an arena that counts as empty. Others are sent in, and none of them is their opponent.

**A possible repair,** which is a suggestion and was not tried. In `vehicle::onDestroyed()`, add the first of these
two lines above the second. The old arena then counts as full during the search:

```
$boxState[%box] = 2;
%openings = teleportPlayerCheck();
```

<details>
<summary>Evidence and details</summary>

- The order of the two callbacks when a player leaves is known from runs [R, 1.000 and 1.003r]. The rest was read in
  `StarsiegeArena.cs`, lines 292-407 [C].
- If the leaver came second, the winner is even set as their own opponent.
- A player who only returns to the vehicle lab does not cause this: `player::onRemove()` does not run then.

</details>

### Smaller problems in the arena maps

- **A kill made in the lobby counts for the killer.** The script means to leave it out, but adds it to the victim's
  opponent, and in the lobby there is none. The victim's death is left out as intended.
- **"Sorry, all boxes currently full.  Sending to lobby."** is not addressed to the winner: the line names
  `%player`, which has no value there. Write `%victor` instead.
- **The game's info page shows the wrong scoring.** It still gives the stock points for a kill and a death.
- **`Arena_on_the_Edge.cs` opens a box, "Lobby kill!",** when someone is destroyed in the lobby. It names a player who
  is not set, so it is not aimed at the attacker. In `StarsiegeArena.cs` the author switched the line off.

### Problems in Team Arena

**The first player destroyed on the surface after the teleporters close loses the game for their team,** even if
team-mates are still alive. The script stores the colour as `"Blue"` and `"Red"`, but asks for `"blue"` and `"red"`.
To the game these are different texts. So the players on the surface are never counted, and both teams always have 0.

To correct it, write the colours with a capital in the four `if` lines that compare `.color`. Two are in
`vehicle::onDestroyed()`, two in `Beamer::trigger::onEnter()`:

```
if (%victim.color == "Blue")
if (%victim.color == "Red")
if (%player.color == "Blue")
if (%player.color == "Red")
```

Also read in the code:

- **A team wiped out while the teleporters still work does not lose.** Nothing is checked when they close. The next
  player destroyed ends the game, and it is their team that is named as the loser.
- **The restart comes after 30 seconds,** though the message says ten.
- **Vehicles stay hidden from radar on the surface.** The line that should show them names `%vehicle`; it must be
  `%vehicleId`.
- **Red has no drop points of its own.** Red players may start in the blue room.

<details>
<summary>Evidence and details</summary>

- `==` compares texts with their capitals: `"guard" == "Guard"` is false [R, 1.004]. For the same reason the messages
  "Teleporting in: ..." never appear.
- The colour comes from `teamToColor()`. The lines are 130, 135, 183 and 189 of `TeamArena.cs`, the radar line is 181
  and the restart line 145 [C].
- The game drops blue at `DropPointGroup2` and red at `DropPointGroup3` [S; E, 1.004]. `TeamArena.mis` has only
  `DropPointGroup1`, in the red room, and `DropPointGroup2`, in the blue one. A missing group makes the game use every
  drop point [E, 1.004].
- To correct that, rename `DropPointGroup1` to `DropPointGroup3` in the mission editor. This is a suggestion; it was
  not tried.

</details>

### What the author still wanted to do

A list at the end of `Arena_on_the_Edge.cs` names computer-driven opponents for a player who waits too long, a game
without a lobby, and a score for winning streaks. None of these is in the known files.

## Credits and sources

- **Orogogus** made the maps and scripts. The first was changed from another script of theirs, `WhackAGoad.cs`.
- **Dr. Awkward** made the older `atrscoring.cs`, and as DrAwkward of Dynamix suggested how to leave lobby deaths out.
- **Kore** pointed to the repair trick for the lobby.
- **Hylander** helped with the script, the author says, and so did a member of the NTDF whose name they had forgotten.

Orogogus based Team Arena on how they thought Rocket Arena works.

<details>
<summary>Files read for this page</summary>

- All files of `StarsiegeArena.zip` and `TeamArena.zip`, and `StarsiegeArena.cs` from the author's web site.
- The author's script page, `scripts.html`.
- The forum threads "Starsiege: Arena", "Restoring shields and energy?" and "Scoring logic?", all by Orogogus.
- `atrscoring.cs` from `atrscoring.zip`.
- Stock `multiplayerStdLib.cs`, `missionStdLib.cs`, `DMstdLib.cs`, `datWeapon.cs` and `multiplayer.strings.cs`.

</details>

## How we know

This page was read in the mod's scripts, maps and readmes. Nothing was run for it. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script, readme or forum post; here mostly the mod's own |
| [S] | a script or map that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
