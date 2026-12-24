# M.I.B. weapon and mine maps

Six kinds of Starsiege multiplayer map by the squad Men In Black (M.I.B.). Five give every player one extra device: an
ion cannon, a time bomb, a minefield, a repulsor mine or an energy field. The sixth, Flag Tag, is a game of holding a
flag.

With this page you can run the maps on a server and put one of the devices into a map of your own. **The mod's files
are not included:** "The files" says which downloads hold them.

| Prefix | What the player gets | How it is used | Script by | Maps |
|---|---|---|---|---|
| `ION_` | Ion Cannon | scan a target, or spot it with LTADS | Gen. Raven [M.I.B.] | 13 |
| `EXP_` | Explosives: one time bomb | shut down | Gen. Raven [M.I.B.] | 6 |
| `SPYDER_`, `CTF_SPYDER_` | Spyder Mine: a drone that lays ten mines | set a nav marker, shut down | Com. Sentinal [M.I.B.] | 5 and 3 |
| `RPM_`, `CTF_RPM_` | Repulsor Mine: pushes vehicles away | shut down | Gen. Raven [M.I.B.] | 4 and 2 |
| `EF_`, `CTF_EF_` | Energy Field: a wall you can put up | shut down | Gen. Raven [M.I.B.] | 4 and 4 |
| `FTAG_` | Flag Tag: a point for each second with the flag | drive into the flag | see [Flag Tag](#flag-tag-ftag) | 6 |

The names are those of the map pack's readme. The files are from 2000 and 2001; one Flag Tag script is from 2003. All
of this was read in the files. **It was not checked in a running game.**

### Not on this page

Com. Sentinal's plasma cannon maps (`ES2_Plasma_Cannons.cs`, `STUN_Heavens_Peak.cs`) are not on this page. Their shot is
a shape that a script moves towards its target every 0.1 seconds; the scripting skill's [`moving-things.md`](../../skills/starsiege-cs-scripting/references/moving-things.md), section 5,
shows how.

## Before you start

- Only the server installs anything, except for `FTAG_Volcano`: players need its terrain file.
- There is no library: each map's `.cs` holds the whole mode. One map has one mode.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| stock | as it came with the game |
| `exec()` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| trigger | an area that tells the script when a vehicle is in it |
| callback | a function that the game calls when something happens, such as `vehicle::onScan()` |
| player ID, vehicle ID | the numbers of a player and of their vehicle. They are two different things |
| dot-operator variable | a value kept on a player or a vehicle, such as `%player.hasBomb` |
| LTADS | the game's device for spotting a target |
| DM, TDM, CTF | deathmatch, deathmatch in teams, capture the flag |
| depot | a small trigger that gives a new bomb or mine |

### On this page

- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Ion Cannon (ION)](#ion-cannon-ion)
- [Explosives (EXP)](#explosives-exp)
- [Spyder Mines (SPYDER)](#spyder-mines-spyder)
- [Repulsor Mines (RPM)](#repulsor-mines-rpm)
- [Energy Fields (EF)](#energy-fields-ef)
- [Flag Tag (FTAG)](#flag-tag-ftag)
- [When a player dies, joins or leaves](#when-a-player-dies-joins-or-leaves)
- [Putting a mode into your own map](#putting-a-mode-into-your-own-map)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

Skip **Evidence and details** on a first read. New to the language? Start with [`BASICS.md`](../BASICS.md).

## The files

`mib_mappack6.zip` and `MIB_MapPackv6-1.zip` hold 46 of the 47 maps, and a server file for each mode.

| File | What it is | Where it goes |
|---|---|---|
| `ION_*.cs`, `EXP_*.cs` and so on, each with its `.mis` | the maps | `multiplayer\` |
| `Server_Ion_Cannons.cs`, `Server_Explosives.cs`, `Server_Flag_Tag.cs` | one server file a mode | the game folder |
| `Server_Spyder_Mines.cs`, `Server_Repulsor_Mines.cs`, `Server_Energy_Fields.cs` | the same, for deathmatch | the game folder |
| `Server_Spyder_Mines_CTF.cs`, `Server_Repulsor_Mine_CTF.cs`, `Server_Energy_Field_CTF.cs` | for the CTF forms | the game folder |
| `Server_Spyder_Mines_TDM.cs` | SPYDER with two teams | the game folder |
| `repath.cs` | lets maps use campaign terrain, says the readme | the Starsiege folder (the readme says `multiplayer\`: see below) |

`FTAG_Volcano` is the exception. It is in `MIB_Terrain_MapPack.zip`, with its own terrain file, `DM_Volcanoe.ted.vol`.

<details>
<summary>Evidence and details</summary>

- Smaller downloads: `ion_maps.zip` (9), `exp_maps.zip` (6), `ef_maps.zip` (4), `ctf_ef_maps.zip` (4),
  `ctf_spyder_maps.zip` (3), `ctf_ravenoldmaps.zip` (the CTF forms of EF and RPM, 6).
- One saved copy of `mib_mappack6.zip` holds no `.mis` files; `MIB_MapPackv6-1.zip` has them. `MIB_MapPack5.zip`
  has the same maps without `FTAG_Mai_Lay_Dan`; its `Server_Flag_Tag.cs` does not list that map.
- Only one version of each map script is known. The file dates in `MIB_MapPackv6-1.zip` run from 15 October 2000
  (`EXP_Stadium_2000.cs`) to 8 July 2001 (`FTAG_Mai_Lay_Dan.cs`). `FTAG_Volcano.cs` is dated 9 June 2003.

This page describes each mode from the first map below. The sha256 (a number that tells you whether you have the same
file) of each:

```
bd34a8fd37420c49b5e080f06a5a895f7a7875a42bff683909939b89dfe4a723  ION_Avalanche.cs
ec49b6de5b348729bc88928291b894d23ea6ea47d093d9bbb479fab3ad372250  EXP_City_on_the_Edge.cs
b0b64bc6b404d8fc7132e1167ef091ff259c3192161e2d2aa7ad6017f635925e  SPYDER_City_on_the_Edge.cs
831b4f5b6925e5e1f8eac1de101a055db5523b62bacd9ecb8c40185f2195438e  RPM_City_on_the_Edge.cs
c4d7b7fb23179a632cbb61c985f3f8519a851ee2c9eea5b66174ce063ec3b948  EF_Avalanche.cs
40028fea5e578ce05cf342d12d93c6f59d359919149b2c1ee772248fbf99abe5  FTAG_Death_Platform.cs
b0d5a1615a79d222aa7a917809284522fec4fcec515095f461c07ddc1f6edf58  FTAG_Volcano.cs
```

</details>

## Installing and running

1. Copy the maps you want, `.cs` and `.mis`, into `multiplayer\`. Copy `repath.cs` into the Starsiege folder, beside
   `Starsiege.exe`. Make a backup of one that is there already. It counts from the next start.
2. Copy the mode's server file into the game folder.
3. Open it and look at the name, the time limit and the list of maps.
4. Start a dedicated server with that file. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) says how.

**Keep to one mode on a server, as the server files do.** In a mixed list of maps, EXP and SPYDER fail for players who
were already there: see [Known problems](#known-problems).

The server files set 16 players and allow every vehicle and weapon. The time limit is 20 minutes. The CTF ones have
none and allow the Blue and Purple teams only.

**What players need.** Nothing, says the readme of pack 6: none of its maps needs a special terrain file.
`FTAG_Volcano` does: each player needs its `DM_Volcanoe.ted.vol`, the same file as the server's.

**What is logged.** The modes write no log file of their own. The stock log line for a kill stays in most
of them. It holds the players' names and their network (IP) addresses.

<details>
<summary>Evidence and details</summary>

- **Where `repath.cs` goes:** the readme says "in the multiplayer folder along with all the maps". But stock
  `console.cs` runs `repath` before `multiplayer` is on the search path, and the game looks for it first in the game
  folder and `scripts\` [S, E; read, not run]. Slade's campaign packs put the same kind of file into the Starsiege
  folder [C].
- Every map of packs 5 and 6 names a stock terrain in its `.mis`, multiplayer or campaign. The rule on terrain files:
  [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".
- `Server_Spyder_Mines_TDM.cs` runs the five DM maps with Red and Blue. The other modes have no TDM server file.
- `serverLocation.cs`, which each server file runs, comes with the game [S].
- `vehicle::onDestroyedLog()` writes the kill line [S]. In EXP and SPYDER it is skipped for a kill by a bomb or a
  mine.
- The stock line for a join is lost, because every map replaces `player::onAdd()`.

</details>

## Ion Cannon (ION)

**Scan a vehicle or a structure, or spot it with LTADS.** The cannon fires at once. It then recharges for 90 seconds,
shown on the HUD.

| | |
|---|---|
| Shot | a drop pod flies from above your vehicle to the target |
| Damage | 875 within 150 meters of the target, when the pod arrives |
| Range | no limit in the script |
| A scanned structure | also takes 100000 damage by itself |
| With teams | you cannot fire at a vehicle of your own team |
| Score | 3 points for a kill with the cannon |

- **The blast follows the target.** The pod flies to where the target was; the damage lands where the target now is.
- **Everyone in the blast is hit**, you and your team-mates included.
- **A new vehicle has a charged cannon**, even if you had just fired.

The heart of it, from `ION_Avalanche.cs` (Gen. Raven [M.I.B.]):

```
droppod(%scannerX,%scannerY,%scannerZ,%scannedX,%scannedY,%scannedZ);
%distance = getdistance(%scanner,%scanned);
%time = %distance / 400; //400 m/s (speed of drop pod)
schedule("damagearea("@%scanned@",0,0,0,150,875);",%time);
```

**Settings:** the 90 seconds and the damage stand in five places, in the three functions that fire.

**Problem:** old hits can be credited again: see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- All of it is [C]. The functions are `vehicle::onSpot()`, `vehicle::onScan()` and `structure::onScan()`.
- "Charged" is `%vehicleId.ready`. If you fire too early, a message says how many seconds are left.
- `vehicle::onDestroyed()` takes every death whose destroyer has no player ID for a death by ion cannon. It then says
  one of three texts and adds 3 to the shooter's `.boomkill`.
- The score is the stock deathmatch sum plus `.boomkill`. A stock kill is worth 3 too [S].
- `structure::onScan()` has no team check: a player can hit their own team's buildings.
- Some maps carry extras of the stock map they were made from: special pads, turrets, a teleport.
  `ION_Particle_Accelerator` has triggers that push a vehicle for some seconds with blasts of no damage
  ([`commands.md`](../../skills/starsiege-cs-scripting/references/commands.md), section 2, `damageArea`).

</details>

## Explosives (EXP)

**Shut your vehicle down. A bomb is armed on the spot**, and the HUD counts down. Start up and leave.

| | |
|---|---|
| Time to the blast | 15 seconds at first |
| Changing it | each scan of any vehicle or structure steps to the next: 10, 15, 20, 30, 60 seconds |
| Damage | 5000 within 250 meters |
| Supply | one bomb with each new vehicle; after that, drive into a depot |
| Depot | gives one bomb, then is empty for 30 seconds for everyone |
| Limit | one bomb of yours on the map at a time |

- **You cannot lay one on a repair or ammo pad.**
- **The bomb does not know friend from foe.** Its owner is hit too.
- **The script gives no credit for a kill by a bomb.** The message is only "got blown up!".
- The chosen time stays yours when you die.

**Settings:** the start value is in `player::onAdd()`: `%player.bombtime = 15;`. The steps are in the two scan
functions.

`EXP_Stadium_2000` is by Gen. DarkRaven [M.I.B.]. It adds a step of 120 seconds and teleporters. `EXP_Sand_Dunes` has
15 structures that explode when a bomb destroys them, and so has `SPYDER_Sand_Dunes`.

<details>
<summary>Evidence and details</summary>

- All of it is [C], from `EXP_City_on_the_Edge.cs`.
- `explosives::trigger::onContact()` sees the vehicle that is shut down and calls `setexplosives()`. `explode()` runs
  after the delay. The trigger covers the map: see [The objects](#the-objects).
- `setDefaultMissionItems()` forbids one weapon, the Disrupter (3). The server file allows it.

</details>

## Spyder Mines (SPYDER)

**Set a nav marker, then shut down.** A drone runs from your vehicle to the marker and lays ten mines around it. After
about ten more seconds the message "Mine field armed." appears.

A mine goes off when a vehicle drives onto it: 2500 damage within 150 meters.

Scanning any vehicle or structure changes how close together the mines lie:

| Scan | Density | Each mine lies within, east-west and north-south |
|---|---|---|
| at the start | Normal | 100 meters of the marker |
| 1 | Dense | 50 |
| 2 | Extremely Dense | 25 |
| 3 | Extremely Sparse | 200 |
| 4 | Sparse | 150 |
| 5 | Normal again | 100 |

On the CTF maps Dense is 75 and Extremely Dense is 50.

- **Your new drone removes your old minefield.** A player has one field at a time.
- **You must wait until a field is armed** before the next drone can go.
- **Your own mines and your team's mines hit you too.**
- A new vehicle carries a drone and starts at Normal. A depot gives another, then rests for 30 seconds.
- In DM a kill by your mine is worth 3 points. With teams, only an enemy counts.
- **Only the vehicle that drove onto the mine counts.** Others killed by the same blast "got blown up!", with no points.
- On the two Tribal Warfare maps, a vehicle inside a base sets off no mines.

**Settings:** the distances, the number of mines and the damage are written into `layMines()` and `explodeMine()`.

**Problem:** on the CTF maps a captured flag adds nothing to a player's own score. See also
[Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- All of it is [C], from `SPYDER_City_on_the_Edge.cs`.
- The drone moves 10 meters every 0.1 seconds along the ground. Then it puts down one mine a second.
- With the marker at distance 0 the script lays the field where the vehicle stands. What `getVehicleNavMarkerId()`
  gives for a player with no marker is not known.
- Each mine is one shape and four small triggers around it, all four named `mine`. A trigger made by a script gets only
  the plain `trigger::onEnter()` [R, 1.004 and 1.000].
- A death within 2 seconds of a mine's blast counts as a kill by that mine, whatever caused it (`.hitamine`).

</details>

## Repulsor Mines (RPM)

**Shut down. Ten seconds later a mine stands on that spot** and pushes away every vehicle that comes near. It does no
damage.

| | |
|---|---|
| Reach | 100 meters; 80 on `RPM_City_on_the_Edge`, "because of all the buildings" |
| Lasts | until you lay another, remove it or leave the server |
| Removing it | scan any vehicle or structure |
| Supply | one with each new vehicle; more from a depot, which then rests for 30 seconds |
| Limit | one mine of yours at a time |

- **It pushes everyone**, its owner and their team too. The welcome text says "other players"; the code makes no
  exception.
- **Laying a new mine removes the old one at once**, not after the ten seconds.
- A mine stays when its owner dies.

The push is a blast with no damage, repeated 20 times a second, 8 meters below the mine. From `RPM_First_World.cs`
(Gen. Raven [M.I.B.]):

```
damageArea(%player.bomb,0,0,-8,100,0);
```

**Settings:** the 100 in that line is the reach. The delay of 10 seconds is in `setMine()`, five times.

<details>
<summary>Evidence and details</summary>

- All of it is [C]. The script was made from the EXP script and keeps its names, says its head: the mine is
  `%player.bomb`, the depots are `explosivesSupply1` to `5`.

</details>

## Energy Fields (EF)

**Shut down. A wall of energy appears where you stand.** The generator then recharges for 40 seconds.

- By default the wall stands across the direction you face.
- Scan any vehicle or structure to choose a fixed angle: 0, 45, 90, 135 degrees, then Automatic again.
- A field can be shot down. The readme says it takes "several shots from a fully-loaded heavy HERC".
- **There is no limit on the number of fields.** They stay until they are shot down or the mission ends.
- A new vehicle has a charged generator, set to Automatic.
- You cannot set a field on a pad.

**No player may be on the Yellow team**: the fields belong to it. From `EF_Avalanche.cs` (Gen. Raven [M.I.B.]):

```
$server::AllowTeamYellow = false;  //Cant have yellow team because the fields are on yellow team
```

**Settings:** the 40 seconds are in `setField()`, in two lines: the `schedule()` and the `sethudtimer()`.

**Problem:** four special pads of `EF_Lunacy` do nothing useful: see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

- All of it is [C], from `EF_Avalanche.cs`.
- A field is three equal objects at one place, each named `Field`. Why three is not stated.
- `field::trigger::onContact()` sees the vehicle that is shut down. `structure::onDestroyed()` deletes a destroyed
  `Field` after 1 second.
- `onMissionEnd()` cancels all scheduled calls and deletes the group with the fields.

</details>

## Flag Tag (FTAG)

**Drive into the flag at Nav Alpha. You score one point for each second you hold it.** Kills give no points. The
readme gives the win: the most points when time runs out.

1. Two players must be on the server before the flag can be taken.
2. The holder glows in the flag's color.
3. Destroy the holder and you have the flag at once.
4. A holder who falls, goes too far or leaves the server is destroyed. The flag then goes to the last player who hit
   them, if that player is alive.
5. In all other cases the flag goes back to Nav Alpha.
6. If only one player is left on the server, they win, and the mission ends 5 seconds later.

A holder who goes too far from Nav Alpha is destroyed:

| Map | Script by | Limit in the code | What the map has of its own |
|---|---|---|---|
| `FTAG_Death_Platform` | Gen. Raven [M.I.B.] | 1500 m | falling off the platform destroys you |
| `FTAG_Lunar_Crater` | Gen. Raven [M.I.B.] | 600 m | meteor showers |
| `FTAG_ThunderStorm` | Gen. Raven [M.I.B.] | 600 m | lightning that can strike players |
| `FTAG_Titan_Base` | Gen. Raven [M.I.B.] | 1500 m | |
| `FTAG_Mai_Lay_Dan` | Com. Sentinal [M.I.B.] | 1500 m | 30 minutes when hosted from the game; the server file sets 20 |
| `FTAG_Volcano` | Gen. Powio™ [MIB] | none | lava, and eruptions that throw rocks |

On `FTAG_Death_Platform` and `FTAG_Titan_Base` the text shown in the game says 600 meters. The code says 1500.

**Do not run `FTAG_Volcano` as it is:** the game stops when the first holder dies. See
[Known problems](#known-problems).

**Settings:** the limit is in `scoreflagholder()`. The time limit is `$server::TimeLimit`.

<details>
<summary>Evidence and details</summary>

- All of it is [C]. `flag::trigger::onEnter()` gives the flag and starts `scoreflagholder()`, which runs every second.
- `vehicle::onDestroyed()` passes the flag on to its `%destroyer`. For a vehicle that a script destroys, or whose player
  leaves, the game names the last attacker, or the vehicle itself when nothing had hit it [R, retail 1.000; the leave
  also 1.003r]. Not run: this script's own kill, `healObject(..., -50000)`, after a hit by a player.
- The maps forbid the light, fast Hercs and the tracking weapons in `setDefaultMissionItems()`. That function runs
  only from the Create Game screen [R, 1.004; E, retail 1.000 and 1.004]. The server file allows everything.

</details>

## When a player dies, joins or leaves

"Dies" is also the way back through the vehicle bay: each new vehicle is supplied like the first.

| Mode | Gets a new vehicle | Leaves the server |
|---|---|---|
| ION | charged at once | nothing is left |
| EXP | one bomb; a ticking bomb goes on | the bomb is deleted |
| SPYDER | one drone; the field stays | field and drone are deleted |
| RPM | one mine; the old one stays | the mine is deleted |
| EF | charged at once; all fields stay | the fields stay |
| FTAG | points are kept, the flag is not | the flag passes on or goes back, as in [Flag Tag](#flag-tag-ftag) |

- **A late player gets the same supply.** Flag Tag's points start at 0.
- **After a death there is a wait of 5 seconds** before SPYDER, RPM and EF take a shutdown as an order.

## Putting a mode into your own map

The way of these maps: take a finished map, keep its objects, and replace the script. The generator `tools/cs_gen.py`
does not write these modes ([`CS_GEN.md`](../CS_GEN.md) says so).

1. **Pick a map of the same kind.** Take a DM map for the DM forms, a CTF map for the CTF forms.
2. **Save its `.mis` under a new name** in the mission editor: the prefix, then the map's name.
3. **Copy the `.cs` of a map with that mode** under the same new name. Good ones to copy are in the next table.
4. **Change the names in it:** `$missionName`, and the map's name in `setGameInfo()` and `say()`.
5. **Bring over what your old map's script did**: its sounds in `onMissionStart()`, special pads, doors, and the lines
   `$server::HudMapViewOffsetX` and `Y` that move the map view.
6. **Add the objects** the mode needs, below.
7. **Set the teams** in `setDefaultMissionOptions()`, and in the server file.
8. **Write a server file:** copy the mode's own and change the list of maps.

| Mode | Copy this script | Objects to add to the `.mis` |
|---|---|---|
| ION | `ION_Avalanche.cs` | none |
| EXP | `EXP_First_World.cs` | big trigger `explosives`; depots; pads |
| SPYDER | `SPYDER_First_World.cs` | the same, and an empty group `mines` |
| RPM | `RPM_First_World.cs` | big trigger `explosives`; depots; pads |
| EF | `EF_Avalanche.cs` | big trigger `Field`; pads; an empty group `EnergyFields` |
| FTAG | `FTAG_Titan_Base.cs` (correct the 600 in its text) | flag, its trigger, a nav marker |

**Not `EXP_Stadium_2000`, `EXP_Sand_Dunes` or `FTAG_Volcano`:** they carry much that belongs to their own map.

### The objects

The words here are script classes, set in the "Script Class" field.

- **Big trigger.** Class `explosives` or `Field`. It covers the whole map: 12500 meters each way in most maps. A
  vehicle outside it cannot lay anything.
- **Depots.** Small triggers, classes `explosivesSupply1` to `explosivesSupply5`: a box that
  reaches 10 or 20 meters each way from its middle. Four or five on a map. Each depot needs its own class.
- **Pads.** Give the pads' triggers the class `BombZen` (heals and reloads), `BombHeal` or `BombAmmo`.
- **Groups.** `MissionGroup/mines` or `MissionGroup/EnergyFields`. The script puts its objects there and deletes the
  group at the end.
- **Flag Tag.** A flag shape at `MissionGroup/blueflag`, a nav marker at `MissionGroup/CenterNav`, and a trigger of
  class `Flag` around the flag.

**Every pad needs a `Bomb...` class.** On a pad with a stock class, such as `ZenAll`, a player who shuts down to
repair would lay the bomb there.

<details>
<summary>Evidence and details</summary>

- The big trigger's height is 500 or 5000 each way. `EXP_Stadium_2000` has a smaller one, 801 meters each way, and six
  depots that reach 11 meters each way.
- The depots of 20 meters, and those of `EXP_Stadium_2000`, have "Is Sphere" on. A trigger ends at its box all the
  same [E, 1.004].
- `EXP_City_on_the_Edge.cs` has functions for four depots only; the other scripts to copy have five.
- `FTAG_Death_Platform` looks for `MissionGroup/redflag`, the others for `blueflag`. `FTAG_Volcano` looks for
  `MissionGroup/special/flag` and `MissionGroup/Navs/CenterNav`.
- The flag's trigger is small. It reaches 1.5 or 2 meters each way from its middle, 2.5 in `FTAG_Titan_Base` and 1 in
  `FTAG_Volcano` (these two have "Is Sphere" on). The vehicle's own size comes on top.
- The three `CTF_..._Circular_Logic` maps keep pads of the classes `ZenAll`, `BlueZen` and `RedZen`. Their scripts
  redefine those functions so that they set `.InPad` too.

</details>

### The CTF forms

Start from a finished one, such as `CTF_EF_First_World.cs`. It execs `CTFstdLib.cs` in place of `DMstdLib.cs`, sets
the CTF values above that line, and carries the stock flag code inside its own `vehicle::onAdd()` and
`vehicle::onDestroyed()`. Those parts are marked `//CTF Stuff`. **Do not leave them out:** the stock flag handling
would be lost, because these functions replace the stock ones.

## Settings

Few values are settings. Most numbers stand inside the functions; each mode's section names the place.

At the top of most scripts stands `$stealthDetect = true;`. It announces to all when a player whose name starts with `/`
joins or leaves. Set it to `false` to stop that.

In the CTF forms, above the `exec`:

| Setting | Value | Meaning |
|---|---|---|
| `$maxFlagCount` | 8 (`CTF_SPYDER_Tribal_Warfare`: 7) | flags a team needs to end the game |
| `$flagValue` | 5 | points for a capture |
| `$carrierValue` | 2 | points for killing a carrier |
| `$killPoints`, `$deathPoints` | 1, 1 | points for a kill, and lost for a death |
| `$flagTime` | EF 240 or 300, RPM 300, SPYDER 420 | the flag timer, in seconds |

`FTAG_Volcano` has its settings at the top: `$volcano` (eruptions on or off), `$minEruptTime` and `$maxEruptTime` (120
and 180 seconds between two), `$rocks` (6 in each), `$rockFireRate` (0.25 seconds between rocks) and `$sinkSpeed` (0.3).

`$sinkSpeed` is how far a vehicle in the lava sinks at each contact, in metres. Each contact also does damage. A vehicle
that leaves the lava is put back on the ground. One that leaves it inside the crater and below the rim is destroyed.

## How it hooks into the game

Each script defines these callbacks below its `exec` lines, so they replace the stock ones. **Do not define one of
them a second time**; add your lines to the one that is there.

| Callback | ION | EXP | SPYDER | RPM | EF | FTAG |
|---|---|---|---|---|---|---|
| `player::onAdd()`, `player::onRemove()` | yes | yes | yes | yes | yes | yes |
| `vehicle::onAdd()`, `vehicle::onDestroyed()` | yes | yes | yes | yes | yes | yes |
| `vehicle::onScan()`, `structure::onScan()` | yes | yes | yes | yes | yes | |
| `vehicle::onSpot()` | yes | | | | | |
| plain `trigger::onEnter()` | | | yes | | | |
| `structure::onDestroyed()` | | | | | yes | |
| `onMissionEnd()` | | yes | yes | yes | yes | yes |
| `getPlayerScore()` | yes | | yes | | | yes |

What a map loses by it:

- The text that a scanned object shows (every mode but FTAG).
- The stock welcome text, and the log line for a join.
- The normal death message for a kill by a bomb, a mine or an ion cannon.
- The stock step that frees a repair pad when a player leaves the server while on it.
- In deathmatch, the stock step that puts every player's vehicle on the Red team.

The scoreboard stays the stock one. Its Score column calls `getPlayerScore()`: a map that defines this function changes
that column only.

## Techniques worth knowing

### An order given by shutting down

No key map is needed. A trigger as big as the map calls its `onContact()` for the vehicles in it, and the script asks
whether the vehicle is shut down. `%player.justlaid` keeps it from acting again until the vehicle starts up. From
`EF_Avalanche.cs` (Gen. Raven [M.I.B.]):

```
if(isshutdown(%object)==false)
{
   %player.justlaid = false;
}
```

### Naming the killer of a scripted blast

A blast made by a script has no shooter. So `explodeMine()` tells the victim who laid the mine, just before it goes off:
`%player1.destroyer = %player2;`. Then `vehicle::onDestroyed()` names the killer and adds the points
(`SPYDER_City_on_the_Edge.cs`, Com. Sentinal [M.I.B.]).

## Known problems

All were read in the code or the `.mis` files. None is stated by an author, and none was seen in a run.

### For a server owner

- **`FTAG_Volcano`: the flag is lost when its holder dies or leaves.** Nobody can take it
  again until the map is loaded anew.
- **EXP and SPYDER in a mixed list of maps.** A player who joined on a map of another mode cannot lay a bomb, or gets
  a drone but no mines. Joining again cures it.
- **`EXP_Stadium_2000`: a bomb that ticks when the map ends** can leave its owner unable to lay bombs on the next map.
- **FTAG on a dedicated server allows the light, fast Hercs** that the maps mean to forbid.

### For a player

- ION, EXP, SPYDER: **if you shoot somebody and a blast then destroys him, you get no kill.** The game forgets who hit
  him before the blast. ION gives the points to the one who fired the cannon, SPYDER to the one who laid the mine
  he drove onto, EXP to nobody.
- ION: the one who is hit does not hear the hit sound.
- ION: if you hit a player once, a later death of theirs with no player behind it can give you 3 points.
- CTF_SPYDER: captured flags and carriers killed do not count in a player's own score.
- `EF_Lunacy`: the four special pads give no repair and no ammo.
- `FTAG_Volcano`: the two ammo pads do nothing.

### For a map maker

- **Give the functions names of your own if you add modes or code.** `loop()`, `ready()` and `round()` are general
  names that another script may use too.
- **RPM on a server hosted from the game itself:** `loop()` is never stopped. It still runs on the next map, and each
  RPM map starts one more.

<details>
<summary>Evidence and details: the cause of each, and repairs</summary>

- **`FTAG_Volcano`.** The script defines `vehicle::onDestroyed()` twice: first at line 57, with the flag code, then at
  line 120, without it. Names are not case-sensitive, so the later one replaces the earlier. Its `vehicle::onAdd()`
  also reads `%vehicleId`, but its parameter is `%v`. So a vehicle gets no name for the messages, and its player no
  `.spawn` and no clock. A repair must correct both functions.
- **EXP and SPYDER in a mixed list.** `player::onAdd()` does not run again at a mission change [R, retail 1.000
  server]. EXP sets `.bombtime` and `.laidBomb` only there; SPYDER sets `.leftgame` only there. The scripts then test
  `== false`, which is not true for a variable that was never set [R, 1.003r and 1.000].
- **A repair for both** (a proposal, not run). In EXP, add to `onMissionLoad()` a loop over all players like the one
  in `RPM_First_World.cs`, with `%player.bombtime = 15;` and `%player.laidBomb = false;` in it. In SPYDER, add
  `%player.leftgame = false;` to the loop that is there.
- **`EXP_Stadium_2000`.** Only `DeleteItAll()` sets `.laidbomb` back. A dedicated server cancels scheduled calls at a
  map change [S], and this map has no `onMissionEnd()` to do it.
- **Who gets the kill.** All three make their blasts with `damageArea()`. The destroyer is then -1, nobody: Gen. Raven's
  Command & Destroy maps test for it [C]. An earlier attacker is forgotten [E, 1.004; not run]. So `%player` is 0 in
  `vehicle::onDestroyed()`: ION adds its 3 points to `%player2.killer2`, EXP says "got blown up!" and adds nothing.
  SPYDER looks at `.hitamine` first and names the mine's owner, whatever the game says.
- **`damageObject()` is different:** it names the last attacker [R, retail 1.000]. ION uses it on a scanned structure.
- **ION, the sound.** The scheduled text contains `%player2`, which is empty when the text runs [R, 1.003r].
- **ION, the credit.** `%player2.killer2` is never cleared.
- **CTF_SPYDER.** The script keeps the DM form of `getPlayerScore()` below the `exec`, so the stock CTF one is lost.
- **`EF_Lunacy`.** Its pads `ZenAll1` to `ZenAll4` read `$specialHealRate` and `$specialAmmoRate`, which `EF_Lunacy.cs`
  does not set. They work only if an earlier map, such as `ION_Lunacy`, has set them.
- **`FTAG_Volcano`, pads.** The triggers have the class `ZenReload`, for which neither the script nor the stock
  libraries have a function.
- **FTAG, three maps.** On Death Platform, Mai Lay Dan and Titan Base a holder destroyed by something without a player,
  such as a turret, would keep the flag out of play. These maps have no turrets: mind it in a copy. Lunar Crater and
  ThunderStorm have an extra test for it.
- **RPM, hosted.** The stock scripts cancel scheduled calls on a dedicated server only [S]. The EF and FTAG maps call
  `flushConsoleScheduler()` in `onMissionEnd()`; the RPM maps do not.

</details>

## Credits and sources

- **Gen. Raven [M.I.B.]**: ION, RPM, EF and their CTF forms, the EXP script, four of the Flag Tag maps. Also the map
  of `SPYDER_Sand_Dunes`.
- **Com. Sentinal [M.I.B.]**: SPYDER and its CTF form, `FTAG_Mai_Lay_Dan`, the map of `EXP_Tribal_Warfare`; lead
  designer of the map packs.
- **Gen. DarkRaven [M.I.B.]**: `EXP_Stadium_2000`. **Gen. Powio™ [MIB]**: `FTAG_Volcano`.

Files read: the scripts and `.mis` files of the 47 maps, the ten server files, `MIB_MapPack6_Readme.rtf`,
and stock `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs`, `missionStdLib.cs` and `stdlib.cs`.
The M.I.B. Scripting Tutorial explains `damageArea()`: it hits structures as well as vehicles.

## How we know

Almost everything here was read in the scripts, the map files and the readme. The tags in the folded blocks mean:

| Tag | Known from |
|---|---|
| none, or [C] | community scripts and documents: here the M.I.B. files |
| [S] | the scripts that came with the game |
| [R, exe] | a run of the game, with the version of the program |
| [E, exe] | read in the game's program |

The facts with [R] and [E] come from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). They are about the game in general, not these maps.
