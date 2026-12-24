# Ball games: HyperBall, Starsiege Hockey and soccer

Three Starsiege multiplayer maps in which two teams shoot a ball or a puck into a goal. Each is one map with its own
script. There is no shared library.

| Game | Map | Made by | A goal is made by |
|---|---|---|---|
| [HyperBall](#hyperball) | `SS_HyperBall` | Com. Sentinal [M.I.B.] | shooting a ball that flies about a closed room |
| [Starsiege Hockey](#starsiege-hockey) | `Starsiege_Hockey` | Orogogus, Kore | shooting a puck over a field |
| [Soccer](#soccer) | `DF_soccer-r` | Dangerfreak, by the text it shows | shooting the ball or driving into it |

With this page you can run the three on a server, change their settings, and learn how a script moves a ball. **The
maps' files are not included:** [The files](#the-files) says which downloads hold them. All of this was read in the
files. **It was not checked in a running game.**

## Before you start

- Only the server needs the files. All three maps stand on terrains that come with the game.
- The teams are Red and Blue in all three.
- **Soccer loads a remote-control library with a security problem.** Read [the warning](#soccer) before you run it.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | the `.mis` holds the objects, the `.cs` of the same name is the script |
| server file | a script such as `Server_Hockey.cs`, which sets up a dedicated server and names its maps |
| global | a variable that starts with `$`. Every script can see it |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| callback | a function that the game calls for you, such as `vehicle::onAdd()` when a vehicle drops |
| trigger | an area that tells the script when a vehicle is in it |
| x, y, z | a place on the map in metres: x runs east, y north, z up |
| stock | as it came with the game |

### On this page

1. [The files](#the-files) and [Installing and running](#installing-and-running)
2. The games: [HyperBall](#hyperball), [Starsiege Hockey](#starsiege-hockey), [Soccer](#soccer), and [what happens to
   a player who ...](#what-happens-to-a-player-who-)
3. For scripters: [how the three move a ball](#how-the-three-move-a-ball), [moving a
   game](#moving-a-game-to-another-place), [what they replace](#what-they-replace-in-the-game)
4. [Known problems](#known-problems), [Credits and sources](#credits-and-sources), [How we know](#how-we-know)

Skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## The files

| File | What it is | Download |
|---|---|---|
| `SS_HyperBall.cs`, `SS_HyperBall.mis`, `Server_SS_HyperBall.cs` | the HyperBall map and its server file | `MIB_MapPackv6-1.zip`, `mib_mappack6.zip` |
| `Starsiege_Hockey.cs`, `Starsiege_Hockey.mis`, `Server_Hockey.cs` | the Hockey map and its server file | `sshockey.zip`, `starsiege_hockey.zip`; also inside `SMP.zip` |
| `DF_soccer-r.cs`, `DF_soccer-r.mis` | the soccer map; it has no server file | `maps.zip` |
| `DF_RemoteLib.cs` | Dangerfreak's remote-control library, which soccer loads | `maps.zip` |

The `.mis` and map `.cs` files go into the server's `multiplayer\` folder. The server files go into the game folder,
beside the stock `Server_*.cs` files.

<details>
<summary>Evidence and details</summary>

One version of each script is known. These are the sha256 checksums. The dates are those inside the zip files; for
`Starsiege_Hockey.cs` it is the one in the script's head.

```
6a047458cb3831a1677e1180fa5ea95d0dc3ec88a3df9473834571239399bbd5  SS_HyperBall.cs         2001-08-26
578944202a33776101d6164f11d59c3ac26d4a265c31cd4f0a200936610ba330  Server_SS_HyperBall.cs  2001-09-06
d2babb0f91e02bb1f501db7e0b463f904dec44a77c35f950d0a055f8b50acc06  Starsiege_Hockey.cs     2000-02-13
2cd3dd7852e9d4b4229fc1b487a0d2cfdcb92f694153cea21a036997e7b6b7e2  Server_Hockey.cs        2000-02-13
bf78fce272990ac72647925cbeb218f190785f6b397f9015f4e7063874f52e8e  DF_soccer-r.cs          2001-08-15
d2a90fad0be3ff87fbd97e7421306700283f9d95f5142f9292ef862f4f4aebfe  DF_RemoteLib.cs 6.52    2005-11-09
```

- **Stock terrains** [C, S]: `DM_City_on_the_Edge.ted.vol` (HyperBall), `Starsiege_Football.ted.vol` (the other two).
- **Hockey and soccer are relatives of Dynamix's map `Starsiege_Football`.** Orogogus's web page calls Hockey "A
  reworking of the Starsiege Football script" [C]. `DF_soccer-r.mis` keeps Football's terrain, goal posts and penalty
  platforms under their old names [C, S]. In Football a player carries the ball; no function moves one [S].

</details>

## Installing and running

1. Copy the map's `.cs` and `.mis` into `multiplayer\` on the server. Soccer loads `DF_RemoteLib.cs` too: read
   [the warning](#soccer) first.
2. **HyperBall and Hockey:** copy the server file into the game folder and start the server with it.
3. **Soccer:** make a copy of the stock `Server_Football.cs` under a new name. It already has team play with Red and
   Blue. Set your map in it: `$MissionCycling::Stage0 = "DF_soccer-r";`

Players install nothing. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) explains why ("When a player cannot join") and how to start a
server. HyperBall's server file sets no time limit, Hockey's 30 minutes.

**The weapon rules on a dedicated server come from the server file, not from the map.** HyperBall's server file
repeats the map's list. Your soccer copy keeps the weapon list of Football until you change it in `setAllowedItems()`.

<details>
<summary>Evidence and details</summary>

- No readme covers installing. The steps follow from the server files [C, S].
- `$server::TimeLimit` 0 means 1440 minutes, one day [E, 1.004].
- The maps' `setDefaultMissionItems()` and `setDefaultMissionOptions()` run only for a game made on the Create Game
  screen [E, retail 1.000 and 1.004].

</details>

## HyperBall

The readme of the map pack calls it "3-dimensional team-based PONG". The ball flies about a closed room and bounces
off walls, floor and ceiling. There is a goal in the wall at each end.

1. **Start.** Play begins when both teams have a player on the map. A clock of 30 seconds runs first.
2. **The ball** starts in the middle, in a random direction.
3. **A hit** sends the ball away from the shooter at full speed. For one second after a hit, no other hit counts.
4. **Each bounce** makes the ball slower, down to a lowest speed.
5. **A goal** gives the team a point. The last player who hit the ball is named, if it was their team's goal and the
   ball had not yet slowed down to its lowest speed.
6. **After a goal** the 30 seconds run again. The first team with 5 goals wins, and the map ends.

**Damage is switched off.** The script repairs every vehicle that is hit. A hit on the ball that counts reloads your
weapons. Missiles, the disrupter, the radiation gun, the smart gun and arachnitrons are not allowed. **The flags mark
whose goal it is:** blue flags stand at the end that Blue defends.

### Settings of HyperBall

They stand near the top of `SS_HyperBall.cs`.

| Global | Default | Meaning |
|---|---|---|
| `$scoreLimit` | 5 | goals to win |
| `$damage` | `false` | `true`: vehicles can be damaged |
| `$ballSpeed` | 5 | metres the ball moves at each step |
| `$minBallSpeed`, `$reboundLoss` | 1, 1 | lowest speed; speed lost at each bounce |
| `$zAxisSpeed` | 1 | metres up or down at each step |
| `$frameRate` | 0.1 | seconds between two steps |
| `$wallX1`, `$wallX2`, `$wallY1`, `$wallY2`, `$ceiling` | 8400, 8600, -714, -286, 150 | the room |
| `$goalX1`, `$goalX2`, `$goalZ1`, `$goalZ2` | 8482, 8518, 113, 130 | the goal openings, the same at both ends |
| `$ballStartX`, `$ballStartY`, `$ballStartZ` | 8500, -500, 119 | where the ball starts |

**Full speed is written in two places.** `ball::structure::onAttacked()` sets `$ballSpeed = 5;` at every hit. Change
that line too.

<details>
<summary>Evidence and details</summary>

- All from the map's files [C]. Speed 5 at 0.1 s is 50 m a second by the script's own numbers.
- `goBall()` also counts a bounce at the floor or the ceiling as a loss of speed. The lower speed reaches the x step
  only at the next side wall, and the y step only at the next end wall.
- While damage is off, a killer who carries the radiation gun (weapon 142) is destroyed by the script [C].
- `abs()` in this file has no `return` line, so do not copy it. Only `explosion()` uses it, to time its sounds [C].

</details>

## Starsiege Hockey

1. **Before a round** walls stand in the middle of the field and no vehicle shows on the radar.
2. **To start,** each team sends a vehicle onto its pad in the middle. Then 8 seconds run, the puck drops from the sky
   and the walls go.
3. **A hit** pushes the puck away from the shooter. The shooter "has the puck".
4. **At the edge of the field** the puck bounces back a long way. While it does, shots do not move it.
5. **A goal** is the end line between the two flags. Everybody is repaired, reloaded and put back at a drop point.
6. The next round needs both teams on their pads again. The first team with 5 goals wins, and the map ends.
7. **Alone on the server?** Drive onto a pad and a practice round starts. Its goal gives no point.

**Vehicles can be destroyed here.** Whoever is destroyed during a round waits 15 seconds. Whoever drives over
the edge of the field is destroyed. **The flags mark who scores there:** Red shoots at the red flags. That is the
opposite of HyperBall.

### Settings of Hockey

They stand in `onMissionLoad()`. The field's edges, the goal's width and the length of a rebound (300 steps) are
numbers inside `checkPos()`.

| Global | Default | Meaning |
|---|---|---|
| `$scoreLimit` | 5 | goals to win |
| `$startPenalty` | 15 | seconds to wait after a death, or after joining a round in play |
| `$movesPerHit` | 100 | steps the puck makes after a hit, about 1 metre each |
| `$gradInterval` | 0.01 | seconds between two steps |
| `$vectorModifier` | 1 | leave it at 1: see [Known problems](#known-problems) |

**Hockey writes a log with personal data.** `multiplayer\serverlog.txt` gets the name and IP address of each player
who joins or leaves, with date and time. The file only grows.

<details>
<summary>Evidence and details</summary>

- Field: x -832 to 832, y -736 to 1920. The goal reaches from x -200 to 200 at both ends [C].
- The pads are the triggers `starterA` (Red, y 830) and `starterB` (Blue, y 350). The edge triggers are `OutOfBounds`,
  `RedGoal` and `BlueGoal`; each destroys with `healObject(%vehicleId, -50000)`.

</details>

## Soccer

**Warning: do not run this map on a public server as it comes.** It loads `DF_RemoteLib.cs`, a remote control for the
server without a password. The first player who uses it becomes "the master", but others can use it too, and can make
themselves the master. It can ban players, destroy vehicles, and run commands that a player has sent.

**It also handles personal data:** it shows the master the IP address of everyone who joins or leaves, and can write
names and addresses to `logfile.txt` once the master switches the log on.

The map uses little of the library: its weapon list, its notice of who joins or leaves, and its line about the author.
You can take out the line `exec("DF_RemoteLib.cs");` near the top of `DF_soccer-r.cs`. Then set the weapons yourself.
This is advice of this page, and it was not tried.

1. **The ball** lies in the middle. The first hit or push starts the game, which lasts 5 minutes.
2. **A hit** pushes the ball away from the shooter. Pushes add up, so several hits make it faster.
3. **Driving into the ball** pushes it too, half as hard, again and again while you touch it.
4. **The ball rolls out** by itself and turns back at the edges of the field.
5. **A goal** is a stretch of the end line 40 metres wide, at the pad there. The ball goes back to the middle. Each
   team shoots at the end where the other team drops.
6. **After 5 minutes** the winner is shown and the map ends. A draw is possible.
7. **Vehicles can be destroyed,** and the script has no waiting time. Scan the ball to reload your weapons.

### Settings of soccer

The script has no named settings. These numbers stand inside its functions:

| Number | Where | Meaning |
|---|---|---|
| `300` | `ballHit()` | length of the game in seconds |
| `/6` | `ballHit()`, two lines | the push: a larger number is a weaker shot |
| `%faktor*2` | `ballHit()` | driving into the ball pushes half as hard |
| `0.995` | `interrupt()`, two lines | what is left of the speed after each step |
| `0.03` | `interrupt()` | seconds between two steps |
| `20` | `interrupt()`, two lines | half the width of the goal, in metres |

<details>
<summary>Evidence and details</summary>

- All from the files [C]. The map's script has no author line. Its game info shows the library's `$copyright`, "Coded
  by Dangerfreak", and the file has the prefix `DF_`.
- **The library:** `remotesteuerung()` makes the first caller `$rc_master`; parameter 9, the "Emergency Admin Pack
  lock", makes any caller the master. It writes a text sent by any client into `rc_execute.cs`. Its function
  "*Execute file.txt", for the master only, runs that file with `exec()`.
- **The goals:** Red scores at y -736, near x 32 (the pad `RedGoal`); Blue at y 1920, near x -63 (`BlueGoal`).
- `noCheapWeapons()` takes out missiles, mines, arachnitrons, the smart gun, radiation gun, plasma, heavy blast cannon
  and disrupter. The map calls it in `setDefaultMissionItems()`, so only in a game from the Create Game screen.

</details>

## What happens to a player who ...

| | HyperBall | Hockey | Soccer |
|---|---|---|---|
| joins during play | drops at once; sees the clock if it runs | waits 15 seconds, or until the next goal; a vehicle dropped earlier is destroyed | drops at once |
| is destroyed | drops again at once | in a round: waits 15 seconds, or until the next goal | drops again at once |
| leaves the server | with two players the other team wins; with one, the map ends | the round goes on | the game goes on |
| goes back to the vehicle bay | a line says "went back to the waiting room" | counts as destroyed | nothing special |

## How the three move a ball

**In all three a function moves the ball a small step with `setPosition()`, then schedules itself.**

| | HyperBall | Hockey | Soccer |
|---|---|---|---|
| Function | `goBall()` | `gradMove()` | `interrupt()` |
| Time between steps | 0.1 s | 0.01 s | 0.03 s |
| Length of a step | 5 m, less after bounces | about 1 m | adds up with the hits |
| Where the place is kept | in the scheduled text | read back with `getPosition()` | `$posx`, `$posy` |
| A new hit | replaces the direction | replaces the direction | adds to the speed |
| Slowing down | 1 off at each bounce | none; stops after its steps | 0.5 percent at each step |
| Height | flies, bounces | on the ground | fixed at 95 |

**Which one to copy?** For a ball that flies, HyperBall. For one that is hit and stops, Hockey. For one that rolls
out, soccer. **Take about 0.1 s between steps** (this page's advice). A dedicated server looks at its schedule only 20
to 30 times a second, so steps of 0.01 s cannot come on time.

### The step

**HyperBall** (Com. Sentinal [M.I.B.], `SS_HyperBall.cs`, `goBall()`, shortened) hands the new place on in the text:

```
   %x = %x + $ballOffsetX;
   ...
   setPosition($ball, %x, %y, %z);
   ...
      schedule("goBall(" @ %x @ ", " @ %y @ ", " @ %z @ ");", $frameRate);
```

It schedules itself only while `$goal` is `false`, so a goal stops the ball.

**Hockey** (Orogogus and Kore, `Starsiege_Hockey.cs`, `gradMove()`, shortened) counts its steps and knows its hit:

```
  if(%striker != %target.shotNumber) return;
  ...
  %target.counter--;
  if(%target.counter <= 0) return;
  schedule("gradMove(" @ %target @ ", " @ %striker @ ");", $gradInterval);
```

`%striker` is the number of the hit that started this run. A new hit raises `%target.shotNumber`, so the old run stops
by itself. **Without such a test, every hit would start one more mover,** and the puck would go faster and faster.

**Soccer** (`DF_soccer-r.cs`, `interrupt()`, shortened) moves the ball and its trigger together:

```
	$posx = $posx + $movex;
	$posy = $posy + $movey;
	setposition($ball,$posx,$posy,95);
	setposition($kick,$posx,$posy,90);
	$movex=$movex*0.995;
	$movey=$movey*0.995;
```

It runs all the time, also while the ball lies still. A hit only changes `$movex` and `$movey`: one mover is enough.

**Keep the place yourself, as HyperBall and soccer do.** Right after `setPosition()`, `getPosition()` still gives the
old place.

### The walls

**Turn a direction round only when the ball is going outward,** or it can hang in the wall, turning at every step.
Soccer and Hockey test it. Soccer:

```
	if (($posx<-832 && $movex<0) || ($posx>832 && $movex>0))
	{
		$movex=-$movex;
	}
```

HyperBall first puts the ball back inside with `while(%x <= $wallX1)`, then turns it. It does not do so at the floor
and the ceiling: there the ball is only turned.

**The walls are only numbers.** No script asks whether the ball touches something, so a building does not stop it.

**A goal is a test at the end line:** is the ball between the posts? HyperBall also asks for the height.

### The shot

The game calls the ball's `onAttacked` function with the ball and the ID of the shooter's vehicle. The ball is pushed
along the line from the shooter to the ball. Where on the ball the shot landed does not matter.

**Hockey** divides by the distance. The result is a step of about 1 metre, without any table of angles:

```
  %howFar = getDistance(%target, %attacker);
  %target.vectorX = %newDirX / %howFar;
  %target.vectorY = %newDirY / %howFar;
```

**HyperBall** works out an angle, then uses `cos()` and `sin()`. The game has neither, so the script carries about
3000 lines copied from `TrigonometryStdLib.cs` ([TRIGONOMETRY.md](TRIGONOMETRY.md)). Its author first mixed in the
ball's old direction, and took that out again, "because it makes the game too hard".

**Soccer** divides by the larger of the two differences and adds the result to the speed:

```
		$movex=$movex-%dx/%faktor/6;
		$movey=$movey-%dy/%faktor/6;
```

So a diagonal shot is up to 1.4 times as strong. Hockey's way has no such difference.

**A pause after a hit** keeps a rapid-fire weapon from hitting many times. HyperBall ignores hits for 1 second with
`$fireDelay`. Hockey ignores them only during a rebound. Soccer counts every hit.

<details>
<summary>Evidence and details</summary>

- The old place read back in the same moment: [R, retail 1.000]. Hockey's `checkPos()` therefore sees an edge one step
  late. With steps of 1 m that does no harm.
- A dedicated server's loop runs about 21 times a second [R, retail 1.000], about 30 under Wine on Linux [R, 1.004].
  How fast the puck and the balls really move is not known.
- Hits are caught by `ball::structure::onAttacked()` and `puck::structure::OnAttacked()`. The first word is the script
  class of the shape in the `.mis` [C].

</details>

**Parking things in the sky.** Between rounds Hockey does not delete its walls and pads. `liftUpStarters()` moves them
8000 metres up, and `sendDownStarters()` brings them back. `dropPod(0, 590, 100, $Puck);` delivers the parked puck.

## Moving a game to another place

The field is written as numbers in the script. The `.mis` only shows it. To use a game on other ground:

**First copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you have saved.

1. Copy the map's `.cs` and `.mis` under a new name, and give the script a new `$missionName`.
2. Move the objects in the mission editor. Keep the names and script classes in the table.
3. Write the new edges, goals and starting place into the script.
4. Keep the drop points: `DropPointGroup2` is Blue, `DropPointGroup3` is Red.
5. For soccer, change the starting place in all three spots: at the top, in `goal()` and in `gameended()`.
6. Check `$server::HudMapViewOffsetX` and `$server::HudMapViewOffsetY` in HyperBall and Hockey. They move the HUD map.

| Game | Must be in the `.mis` | Numbers to change |
|---|---|---|
| HyperBall | `MissionGroup/Ball`, class `ball` | the globals under "Settings"; the places in `explosion()` |
| Hockey | `Puck/Puck`, class `Puck`; `Starters/1` to `10`; the edge triggers | `checkPos()`, `dropPuck()` |
| Soccer | in `Stuff`: `Ball` (class `Ball`), `KICK` (class `KICK`), `RedGoal`, `BlueGoal` | `interrupt()`, height 95 and 90, starting place |

## What they replace in the game

If you add code to one of the maps, add it to these functions. Do not write a second function of the same name.

- **HyperBall and Hockey** have their own `player::onAdd()`, `player::onRemove()`, `vehicle::onAdd()`,
  `vehicle::onDestroyed()` and `initScoreBoard()`. HyperBall also has its own `vehicle::onAttacked()`.
- **Soccer** has its own `vehicle::onAdd()`. `player::onAdd()` and `player::onRemove()` are those of `DF_RemoteLib.cs`.

**What is lost:** Hockey has no penalty for killing a team-mate. HyperBall and soccer keep it. Soccer shows no death
messages, and HyperBall only when `$damage` is `true`. Hockey and soccer write no kills to the mission log.

## Known problems

All of them were seen in the code, none in play.

**HyperBall:**
- **A team can be left without players.** The forfeit rule only looks for exactly two players on the server. If three
  play and the single one leaves, the game goes on.
- **After a goal the ball starts slowly.** It keeps the speed it had, until somebody hits it.

**Hockey:**
- **The map does not end when the last player leaves.** The script waits for a count of 0, but the leaving player is
  still counted. The time limit ends the map.
- **The column "Score" has no function.** The scoreboard names `getPlayerScore()`, which this map does not have.
- **Do not change `$vectorModifier`.** It multiplies the puck's place, not its speed.

**Soccer:**
- **The clock goes wrong when a vehicle drops during the game,** also after a death. The time given is below 0.
- **There is no scoreboard of its own.** Goals are shown in a message box.

<details>
<summary>Evidence and details</summary>

- The leaving player is still counted in `player::onRemove()` [R, 1.003r]. HyperBall tests for 2 and for 1, Hockey for
  0 [C]. The time limit goes on after everybody has left [E, 1.004].
- `getPlayerScore()` is in `DMstdLib.cs`, which Hockey does not load [S].
- Hockey's `vehicle::onDestroyed()` calls neither stock `antiTeamKill()` nor `vehicle::onDestroyedLog()`. Soccer uses
  the one of `multiplayerStdLib.cs`, which calls only `antiTeamKill()` [C, S].
- Soccer: `vehicle::onAdd(%this)` asks for `%vehicleId`, a name it does not have, and shows `getCurrentTime()-$time`.
  It calls `initscoreboard()`, which none of its files define [C].

</details>

## Credits and sources

- **Com. Sentinal [M.I.B.]**: `SS_HyperBall.cs`.
- **Orogogus, Kore**: `Starsiege_Hockey.cs`.
- **Dangerfreak**: `DF_RemoteLib.cs`, and `DF_soccer-r.cs` by the text it shows and its prefix.
- **Brother Youth in Asia of the clan NHMK**: Dynamix's `Starsiege_Football.cs`, from which Hockey was made.

**Files read:** all the files above; `MIB_MapPackv6-1_Readme.rtf`; Orogogus's web page `scripts.html` (entry
"Starsiege Hockey", last modified 2/15/00); stock `multiplayerStdLib.cs`, `missionStdLib.cs`, `Starsiege_Football.cs`
with its `.mis`, and `Server_Football.cs`.

## How we know

Nothing here was checked in a running game. The [R] and [E] facts are general, from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).

- **[C]:** from the maps' files and their authors' texts. **[S]:** from the scripts that came with the game.
- **[R, exe]:** seen in a run of that version of the game. 1.003r is the community's 1.003 build of 2021.
- **[E, exe]:** read in the game's program. This is the weakest: doubt it first.
