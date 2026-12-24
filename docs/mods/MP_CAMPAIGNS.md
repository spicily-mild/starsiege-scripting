# Multiplayer Campaigns

Multiplayer Campaigns are missions that players fight together, on one team, against the computer. Dolf Kooz had the
idea and wrote the first ones. Slade, Filthy Clyde, ACrisp, Doctor Death and others added more, and Slade gathered
them in packs.

With this page you can run the packs on a server, choose missions, and build a mission of your own from one of them.
**The mod's files are not included:** "The files" names the downloads.

The page covers 41 missions. It describes Slade's last known pack, **Version S16**, unless it says otherwise. All of
it was read in the scripts, the maps and the readmes. **It was not checked in a running game.**

## Before you start

- There is no shared library. Each mission is one `.cs` script with its own map.
- The scripts share one set of functions, copied from map to map. Learn it once and you can read them all.
- The packs also hold six missions whose names begin with `DED_`. They are by Com. Sentinal [M.I.B.] and have their
  own page: [MIB_CAMPAIGN.md](MIB_CAMPAIGN.md).

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with one name: the `.mis` holds the objects, the `.cs` is the script |
| dedicated server | a server that runs on its own, from a server file |
| AI | a vehicle driven by the computer |
| squad | here: two to four AI that drop together |
| nav marker | a point that the players' displays lead them to |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| player ID, vehicle ID | two different numbers: one for the player, one for what they drive |
| dot-operator variable | a value kept on a player or a vehicle, such as `%player.state` |

**On this page**

- [What it does](#what-it-does)
- [The maps](#the-maps)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [The changed vehicles and weapons](#the-changed-vehicles-and-weapons)
- [The shared functions](#the-shared-functions)
- [Making a map like these](#making-a-map-like-these)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources) and [How we know](#how-we-know)

You can skip **Evidence and details** on a first read. New to the language? Start with [`BASICS.md`](../BASICS.md), then
[`READING_SCRIPTS.md`](../READING_SCRIPTS.md).

## What it does

A usual mission goes like this:

1. Every player is put on the Yellow team and drops in near the first nav marker.
2. The mission starts when a player leaves the drop zone.
3. Players go from marker to marker. Coming near one starts the next stage.
4. AI squads drop around them. More living players bring more squads.
5. When the task is done, everybody who is alive goes to the last marker. Then the mission is won.

**In most maps every AI that you destroy repairs and reloads you.** Whoever destroys a team-mate is kicked from the
server. Most of Slade's maps turn team damage off, so this can hardly happen there.

**The mission fails 3 seconds after nobody is left alive.** This is so in maps that let you come back, too: a player
who is alone and dies has lost the mission.

### What happens to a player who...

| Player | Older maps (Dolf Kooz's seven-map pack) | Slade's maps |
|---|---|---|
| dies | is out: a new vehicle is destroyed after 3 seconds | drops in again with a new vehicle |
| joins late | the same: "Sorry, you can't join until the next game." | joins in |
| goes back to the vehicle bay | counts as destroyed, then as "dies" | the same |
| leaves the server | their vehicle counts as destroyed | the same |
| is killed by a team-mate | is told "You may respawn", but is destroyed too: see [Known problems](#known-problems) | drops in again |

Three maps of S16 still have the older rule: `Fear_No_Evil`, `FiRe_Origins` and `Invasion`.

<details>
<summary>Evidence and details</summary>

- All of it is [C]. The example is `Destroy_Flyer.cs`, of S16 for Slade's maps, of `MPcampaigns.zip` for the older
  ones.
- The older rule is in `vehicle::onAdd()`: once `$actionStarted` is true it runs
  `schedule ("healObject(" @ %this @ ", -50000);", 3);`. Slade's copies have these lines commented out. In S4 and S8
  `assasination` and `DefendSaThauri` still have the older rule.
- Team damage is on in `Boris&Natasha`, `Fear_No_Evil`, `FiRe_Origins`, `Invasion`, `Pirate_Hunt` and all of the first
  pack. Off means 1 percent of the damage [E, 1.004]. Versions 1.000 and 1.002 do not have the setting [E].
- The text and the script disagree in four maps of S16. `assasination`, `DefendSaThauri`, `Escort_Duty` and
  `Pirate_Hunt` tell the player that respawning is not allowed. Their scripts let the player drop in again.
- The vehicle of a player who leaves, or who enters the vehicle bay from the wait room, is reported to
  `vehicle::onDestroyed()` [R, 1.003r and 1.000, for leaving; retail 1.000 server, for the bay].
- `Boot Camp` is no cooperative mission. Two teams, Yellow and Blue, score points for flags and kills. It does not
  fail when all are dead. It kicks nobody, and neither does `FiRe_Origins`.

</details>

### How a mission ends

| Ending | When |
|---|---|
| won | everybody alive is near the last marker. This is checked every 10 seconds |
| time is up | most of Slade's maps end some minutes after a certain event. The players see "Mission Completed" |
| failed | nobody is alive, or something that must be protected is lost |

**"Mission Completed" does not mean that you did the task.** The box says how many objectives were completed. It can
say 0.

In `Destroy_Flyer`, "near" is 300 m, and the time is up 7 minutes after the buildings are destroyed. A player in the
vehicle bay does not count as alive, so the others can win without them.

## The maps

Good ones to read first:

| Map | Why |
|---|---|
| `Destroy_Flyer` | has every shared function; stages, squads and three objectives |
| `ScrapHeap` | squads that can be switched off; an AI that must be brought home |
| `rescue` | a stock mission made cooperative; the man to save is in one of five houses, chosen at random |
| `Knight's Crusade` | a temple that moves to another place every few minutes |
| `Long Patrol` | a long comment by Slade that explains what is random in it |

<details>
<summary>All 41 maps, with author and task</summary>

"Text" in the author column means that the name stands in the mission text, not in the head of the script.

| Map | Author, as the file gives it | Task |
|---|---|---|
| `Alien Maze` | story by Doctor Death, scripting and map by Slade | clear a maze that a sandstorm uncovered |
| `Arctic_Survey` | Slade | invade a Cybrid survey ship |
| `assasination` | Dolf Kooz | ambush General Raeddeg, avoid the patrols, escape |
| `Beau Geste` | Slade (text) | take a city and its turrets, then hold it |
| `Boot Camp` | Slade (text) | two teams: carry flags, score points |
| `Boris&Natasha` | Slade & Filthy Clyde (text) | save a mountain and its miners |
| `CM_RedWhirlwind` | ACrisp | free the town of Carter Flats |
| `convoy` | Dolf Kooz | Yellow protects a convoy, Blue attacks it |
| `CrashLand` | Slade & Filthy Clyde | escort trucks to a base, defend the base |
| `Cyborg Raid` | Slade (text) | raid a hidden Cybrid base |
| `cybridassault`, `Cybrid Assault` | Dkooz; "with variations from Slade" | destroy a Cybrid supply base |
| `CybridBeachHead` | Slade & Filthy Clyde | protect a village, wipe out the Cybrid bases |
| `Decoy` | Dolf Kooz, revised by Slade (text) | as `Prometheus`, with other guards |
| `DefendSaThauri` | Dolf Kooz (text); repair truck by johnrich | hold a base while its turrets are made ready |
| `Destroy_Flyer` | Dolf Kooz (text) | destroy a cargo ship, drones and buildings |
| `Escort_Duty` | ACrisp (Components by Dolf Kooz) | escort a supply convoy |
| `Fear_No_Evil` | Dolf Kooz (text) | destroy Prometheus |
| `FiRe_Origins` | not named | free two prisoners, destroy a cargo base |
| `Harabec's Head` | Doctor Death & Slade (text) | find a crate in a tunnel and tow it home |
| `Invasion` | ACrisp (parts by Dolf Kooz) | escort a utility truck, patrol, destroy the enemy |
| `Knight's Crusade` | Slade (text) | find a temple that moves, destroy its altar |
| `Long Patrol` | Slade | defend five mines against patrols |
| `Missle Strike` | Slade (text) | destroy a missile depot |
| `moonpatrol`, `Moon Patrol` | Dolf Kooz | patrol four nav markers |
| `Pirate_Hunt` | ACrisp (Components by Dolf Kooz) | find a pirate base and take its files |
| `Predator_Cage` | not named | spot turrets, destroy a tower, spare the hangars |
| `Prometheus` | Dolf Kooz, revised by Slade (text) | destroy Prometheus |
| `Rebel Stronghold` | Slade (text) | find and destroy a rebel base |
| `rescue` | "mods by dolf kooz" to the stock mission HA5 | find a prisoner by scanning houses |
| `Rock Crusher` | Slade (text) | destroy a base among rolling rocks |
| `SaltRiverCanyon` | Slade & Filthy Clyde | reach the scientists, bring back their find |
| `SandWar` | Slade (text) | find where the Cybrids come from |
| `ScrapHeap` | Slade & Filthy Clyde | find a wounded pilot and escort her back |
| `Seeker Nightmare` | Slade (text) | win back a city from the Cybrids |
| `SyrtisRaid` | ACrisp | take a supply base, stop its shuttle |
| `Urban Assault` | Slade & Emperor Zerg (text) | you are the Cybrids: attack a human city |
| `WAR_AI_ShakeUp` | not named; "mods here by dolf kooz" | a WAR map against AI |
| `WAR_AI_vs_Human` | not named; "mods here by dolf kooz" | a WAR map against AI |
| `WarFactory` | Slade & Filthy Clyde | find and destroy a Cybrid factory |
| `WateryGraves` | story by Italymon, scripting and map by Slade | take and guard a water plant |
| `Will_The_Real_Prommie` | Dolf Kooz, "with a few evil touches by Slade" (text) | as `Fear_No_Evil`, among false Prometheans |

- `CM_RedWhirlwind` is known only from `maps.zip`: see "The files".
- `Decoy.cs` differs from `Prometheus.cs` in three lines: a pilot's name, a timer and the guards' vehicle.
- S16 also holds nine maps of other kinds: `Bridges`, `Europa Cut`, `Imp Valley`, `Move it`, `Tower_of_Doom`,
  `DM_EXTREME`, `DM_FLYING_CIRCUS`, `DM_Longjump` and `DM_Particle_Accelerator`.

</details>

## The files

| Download | Cooperative missions in it | Newest script in it |
|---|---|---|
| `Slades_Campaigns_Version_S16.zip` | 36, and the six `DED_` ones | September 2007 |
| `MPCampaignsVersionS8.zip` | 15, and the six `DED_` ones | October 2002 |
| `MP_Campaigns__Version_S4.zip` | 11, and the six `DED_` ones | June 2002 |
| `MPcampaigns.zip`, `Multiplayercampaigns.zip` | Dolf Kooz's seven | December 2000; one copy April 2001 |

`sshmaps.zip` holds all of S8 again, among many other maps. What is inside S16:

| Part | What it is | Where it goes |
|---|---|---|
| `Contents to Multiplayer Folder` | the maps, `.cs` and `.mis` | `multiplayer\` |
| `Server_TDM_ALL.cs` | the dedicated server's file | the Starsiege folder |
| `repath.cs` | lets the server find the campaign terrains | the Starsiege folder |
| 39 vehicle files, `datHerc_...` and `datTank_...` | faster vehicles; optional | the Starsiege folder |
| `datProjectile.cs` | stronger weapons; optional | the Starsiege folder |
| Sentinal's vehicles, 91 `.veh` files | enemies of the `DED_` missions only | the Starsiege folder |
| `Readme File.cs` | the readme. It is text, not a script | nowhere |

**Do not copy the folders themselves**, only what is in them. The readmes say so.

<details>
<summary>Single maps, other copies, and the sha256 (it tells you whether you have the same file)</summary>

- **Single maps, with the date of the script:** `convoy.zip` (December 1999), an early `Fear_No_Evil` in
  `fear_no_evil.zip` (January 2000), `Predator_Cage` in `predators_cage.zip` (January 2000), `WAR_AI_vs_Human.zip`
  (February 2000), `war_ai_shakeup.zip` (April 2000), `CybridBeachHead1.08.zip` (March 2001).
- A second `mpcampaigns.zip` holds the seven maps as they were in July to November 2000.
- **The December 2000 copy of `cybridassault.cs` lacks `checkForPlayersDead()`,** so it cannot fail when all are dead.
  The copy of April 2001 has the function.
- `maps.zip` has 27 of the missions twice, as `c_...` and `h_...`. In most `h_` copies a kill no longer repairs the
  vehicle; it still reloads it. The files do not say why.
- S4 has `CybridBeachHead.mis` and lists the map, but the script `CybridBeachHead.cs` is missing.
- `Campaign.zip` is something else: single-player missions. No script of this family is in it.
- No `.mis` of the family names the packs' `.vol` files, such as `CybridBeachHead.vol`.

```
4cfbc26f91e93995a03f9e5ffd872d216205a45c3ae2919620864ce22338088d  Destroy_Flyer.cs     S16
2dffb831727684440324c047b0ab7c2e30b9b15f1d1d468498f900b5ddd304c3  Destroy_Flyer.cs     MPcampaigns.zip
5834cd411edd5c136b0a55d4171423bf6e8f40cce592b7cd648505a120901471  ScrapHeap.cs         S16
4d58b87800bd2f7499678fbb4f8cbe6ab9cf140cdb71c1b708bf8d59c8ea3314  Server_TDM_ALL.cs    S16
1c16ac626f30287e3cfd6ea2d7810e73cf9ef64949f508e6b2dbaca52d55e2f6  repath.cs            S4, S8 and S16
d4c0d15e477f48676a13bb9ed77c730ac934d96866e078defa468f45f05c7cf7  datProjectile.cs     S16
6b3ff79f7f59cb9ab57a67a782dca64b8221e850c5c7cb6b22f83e99a69ad8e0  datProjectile.cs     S8
```

</details>

## Installing and running

These steps follow Slade's readmes of S8 and S16:

1. Close Starsiege.
2. Copy the maps into `multiplayer\`.
3. Copy `repath.cs` into the Starsiege folder.
4. Rename your own `Server_TDM_ALL.cs`, for example to `Server_TDM_ALL2.cs`. Then copy the pack's file there.
5. Start the server from the Start menu: Dynamix, Starsiege, Start Dedicated Server, Team Deathmatch.

The game's Team Deathmatch entry now starts the campaigns. To get your old server back, exchange the two files. You
can also host one mission from the game's menu, but the maps are not set up to follow each other there. Slade
recommends restarting the server's computer once a day.

### Choosing the missions

The order of play is a list in the server file:

```
$MissionCycling::Stage0 =        "WateryGraves";
$MissionCycling::Stage1 =        "Destroy_Flyer";
$MissionCycling::Stage2 =        "Rebel Stronghold";
```

(`Server_TDM_ALL.cs`, S16.) Put `//` in front of a line to leave a mission out. **The numbers must go 0, 1, 2, 3
without a gap**, says the readme.

**Leave `SyrtisRaid` out,** as S16's list does: see [Known problems](#known-problems). S16 begins with
`$MissionCycling::Stage3`, `Rock Crusher`, not with the first of the list. S4 and S8 start with the six `DED_`
missions.

### Why `repath.cs` is needed

Most of the maps stand on terrain from the game's own single-player campaigns. The stock game does not look in those
folders for a multiplayer map. The pack's `repath.cs` adds them:

```
$basePath = ".;keymaps;faces;scripts;vehicles;logos;movies;sounds;campaign\\human;campaign\\Cybrid (Advanced);";
```

It replaces the game's own `repath.cs`, which is packed inside `scripts.vol`. To undo it, delete the file. The change
counts from the next start.

The `.mis` files name these terrains with their folder, and other packs with such maps (the MIB campaign 2.2, the
Multi-Team Campaign) come without a `repath.cs`. So it may not be needed. This was not tried; Slade's readme asks for
it.

### What players need

**Players do not need the maps.** All of them stand on terrain that comes with the game. Only the server needs the
`.mis` and the `.cs`. More on this: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".

One exception, for sound only: `Invasion` asks players to copy `CA0.vol` from the game's CD.

### Personal data

The missions write no log of their own. The game has one, the mission log, if the server sets `$missionLogFile`. **It
then holds players' names and network addresses:** of everyone who leaves, and of everyone present at the end of a
mission.

The functions that write it are in the stock `missionStdLib.cs`: `player::onRemoveLog()` and
`logStandardMissionEnd()`. The second writes only if the scoreboard has a column. `Boot Camp` also logs a player who
joins.

## The changed vehicles and weapons

S8 and S16 bring changed copies of the game's data files. They are optional: "You do not need to put them in the game,
but they make things move faster and I like them" (Slade).

**They change your whole server**, every map on it, until you delete them. Always close Starsiege before you copy or
change such a file.

**The vehicles.** The 39 files make Hercs and tanks about 20 percent faster and quicker to turn.

**The weapons.** These four are stronger in S16:

| Weapon | Damage, stock | Damage, S16 | Range, stock | Range, S16 |
|---|---|---|---|---|
| `ATC` | 150 | 300 | 650 | 1000 |
| `BC` | 300 | 450 | 1050 | 1500 |
| `EMP` | 125 | 400 | 1000 | the same |
| `BLAS` | 400 | 600 | 1200 | the same |

Other lines stand beside these as comments, up to the "Hot Nuclear HBC". To use one, put `//` before the active line
of that weapon and take it away from the other.

**Who needs the files?** The server. Slade writes that changes "will carry over to your server and everyone will get
them". On version 1.004 the game's own readme agrees for vehicle data. On older versions it is safer to give every
player the same files.

<details>
<summary>Evidence and details</summary>

- An example from `datHerc_tr_apoc.cs`: `hercPos` 12, 25 and -12 become 14.4, 30 and -14.4; `hercRot` 52 and 22.5
  become 62.4 and 27. `datTank_ha_pred.cs` also has `tankSlide` 1.0 in place of 0.5 [C, S].
- The 39 files are the same in S8 and S16. They change stock vehicles and add none.
- In S8's `datProjectile.cs` two weapons are stronger: `BC` (damage 425, range 1200) and `BLAS` (550).
- "All vehicle data is now downloaded from the server" (the 1.004 readme) [S]. Whether this covers the weapon file is
  not known.
- On 1.000 a player's own changed data was used on a server that did not have it [R, retail 1.000].

</details>

## The shared functions

These ten functions are the frame of the family. A map copies them whole.

| Function | What it does |
|---|---|
| `MPcheckBoundary()` | waits until a player comes near a place, or leaves it; then calls a function |
| `countLivePlayers()` | returns how many players have a living vehicle |
| `pickPlayer()` | returns the vehicle ID of a random living player, or 0 |
| `placeObject()` | puts a vehicle on the ground at x and y |
| `findSquadDropPoint()` | picks a random place around a centre and calls `dropSquad()` |
| `dropSquad()` | makes a squad there and sends it against the players |
| `checkRedropSquad()` | replaces a destroyed squad |
| `checkForPlayersDead()` | calls `missionFailed()` if nobody is alive |
| `winCondition()` | shows the result, cleans up, ends the mission |
| `missionFailed()` | the same, for a lost mission |

`Destroy_Flyer` and 14 other maps have all ten. Most others lack the three squad functions. The oldest maps, such as
`Predator_Cage`, have only the first and `pickPlayer()`.

<details>
<summary>Which map has which part</summary>

| Maps | Functions |
|---|---|
| `Arctic_Survey`, `Boot Camp`, `Boris&Natasha`, `CrashLand`, `Cyborg Raid`, `CybridBeachHead`, `Destroy_Flyer`, `Knight's Crusade`, `Long Patrol`, `Moon Patrol` (S16), `Rebel Stronghold`, `SaltRiverCanyon`, `ScrapHeap`, `Urban Assault`, `WarFactory` | all ten |
| `Prometheus`, `Decoy` | all but `winCondition()`; they end with `gameOver()` |
| `Alien Maze`, `assasination`, `Beau Geste`, `cybridassault`, `DefendSaThauri`, `Harabec's Head`, `Invasion`, `Missle Strike`, `moonpatrol` (first pack), `rescue`, `Rock Crusher`, `Seeker Nightmare`, `WateryGraves` | without the three squad functions |
| `Escort_Duty`, `Pirate_Hunt`, `CM_RedWhirlwind` | the same, but with their own `checkRedropSquad()` |
| `SandWar`, `FiRe_Origins` | without the squad functions and `placeObject()`; `FiRe_Origins` also without `pickPlayer()` |
| `Fear_No_Evil`, `Will_The_Real_Prommie` | without the squad functions, `countLivePlayers()` and `winCondition()` |
| `Predator_Cage`, `WAR_AI_ShakeUp`, `WAR_AI_vs_Human`, `convoy` | `MPcheckBoundary()` and, but for `convoy`, `pickPlayer()` |
| `SyrtisRaid` | calls them, but has only `missionFailed()` |

- 132 different files have `MPcheckBoundary()`. In 117 it starts the next stage once. In the 15 others, `FiRe_Origins`
  and the oldest maps, it starts it once for every player who is near at that moment.
- `placeObject()` sets a vehicle 2 m above the ground in `Destroy_Flyer`, 20 or 40 m in many of Slade's maps.

</details>

### How a stage follows the last

Each stage ends by starting the next check. This is `Destroy_Flyer`:

| A player... | Then |
|---|---|
| goes 400 m from Nav Bravo | `onLeaveNavBravoWarning()`: the mission has started |
| comes within 1200 m of the first patrol | `onLeaveNavBravo()`: the patrols set off |
| comes within 600 m of Nav Alpha, or shoots a building or an AI | `onArrivedNavAlpha()`: alarm, attack, squads |
| comes back within 300 m of Nav Bravo | `onArriveNavBravo()`: waits until all are there, then `winCondition()` |

### How the squads work

- **When the attack starts**, one squad drops for each living player, up to eight squads: `createbackup()`.
- **When an AI is destroyed**, the script looks for destroyed squads and replaces them. Only squads 1 to 4 come back,
  in every map that has the squads.
- **A squad comes back only while enough players live**: squad 2 needs two, squad 3 three, squad 4 four.
- **The place is random.** It lies between `$minRange` and `$maxRange` metres from Nav Alpha, or from a random player
  when the squad comes back.

**With this frame the enemy never runs out by itself.** Many of Slade's maps have a switch for it:
`$Baddies = false;`.

<details>
<summary>Evidence and details</summary>

- `Destroy_Flyer.cs`, S16, lines 1348 to 1630 [C].
- The squads have 3 AI (1 to 3), 2 AI (4 to 7) and 4 AI (squad 8). When they come back, squads 1 and 2 have 3 AI,
  squads 3 and 4 have 2.
- `findSquadDropPoint()` tries up to 21 more places. If none is in range, it uses the last one.
- `getRandomAI()` picks the vehicle. After 11 tries it takes what it has, so one of the other side can appear.
- Every squad that drops makes a new group with the same name, `squad1` and so on, inside `MissionGroup`. What the
  game answers when two groups have one name was not checked.

</details>

## Making a map like these

You do not write such a mission from nothing. Copy one and change it. `Destroy_Flyer` from S16 is the example here.

### What the `.mis` must hold

**First copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you have saved.

Make these in the mission editor, inside `MissionGroup`:

| Object | Name in `Destroy_Flyer` | For |
|---|---|---|
| drop points | `dropPointGroup1` | Yellow players; nine points here |
| nav markers | `navPoints/navAlpha`, `navPoints/navBravo` | the places of the mission |
| empty groups | `impPatrol1`, `impPatrol2`, `impPatrol3`, `workers`, `dropShipGroup` | the script puts its AI in them |
| paths: groups of markers | `impPath1`, `truckPath1`, `retreatPath` and others | the AI drive along them |
| the enemy base, on the Red team | `impBase` | the buildings and turrets to destroy |

Use a terrain that comes with the game, so that every player can join.

<details>
<summary>Evidence and details</summary>

- With `$server::TeamPlay` true, Yellow drops at `DropPointGroup1`. A missing group falls back to every drop point of
  the map [E, 1.004]. Seven maps of S16 rely on that, `Arctic_Survey` and `Rebel Stronghold` among them.
- `init()` moves the first patrols to other places in half of the games. One of them then follows `impPath1_alt`.
- The squads need no group in the `.mis`: `dropSquad()` makes them.

</details>

### The copy steps

1. Copy `Destroy_Flyer.cs` and `Destroy_Flyer.mis` under your map's name.
2. **Keep** the shared functions and their helpers: `abs()`, `getRandomAI()`, `VehicleTech()`, the `$Vtec` and `$Vtyp`
   lines above it, and the two `Pilot` blocks.
3. **Change** the text in `onMissionLoad()`. In `init()` change the paths and the two `setPosition()` pairs.
4. **Change** the stages: the `MPcheckBoundary()` lines in `init()` and the functions that they name.
5. **Change** the functions that make the first enemies, `createImpPatrol1()` to `createDropShip()`.
6. **Change** what counts as an objective, in `structure::onDestroyed()` and `vehicle::onDestroyed()`.
7. **Change** the result text in `winCondition()`.
8. **Keep** a building named `hq` in `impBase`, or take out every `alarmSoundsOn()` and `alarmSoundsOff()` line.
9. Mend the first two faults under [Known problems](#known-problems).
10. Run the checker, `cs_lint.py`, on the script. Then add your map to the list in the server file.

### The stages, in the script

The first checks are started at the end of `init()`, which `onMissionStart()` calls. From `Destroy_Flyer.cs` (Dolf
Kooz):

```
   // when the player nears the action
   MPcheckBoundary( enter, getObjectID ($navAlpha) , 600, onArrivedNavAlpha, 20 );

   MPcheckBoundary( leave, getObjectID ($navBravo) , 400, onLeaveNavBravoWarning, 1 );
```

Read the first one like this: every 20 seconds, look whether a player is within 600 m of Nav Alpha. If so, call
`onArrivedNavAlpha()` and stop looking.

Write `leave` in place of `enter` to wait until a player goes away. The place must be an ID, not a path: use
`getObjectID()`. The function's name stands without brackets.

**A long time between looks can miss a fast player.** For a small circle, use 1 or 2 seconds.

The function that is called starts with a guard, so that a stage cannot start twice:

```
 if ( $attackStarted == true ) return;


   $attackStarted = true;
```

Set each such mark to `false` in `init()`. A dedicated server keeps globals from one mission to the next.

## Settings

### At the top of the map

These are the values in `Destroy_Flyer.cs` (S16), unless another map is named:

| Setting | Value | Meaning |
|---|---|---|
| `$maxRange`, `$minRange` | 3200, 2800 | farthest and nearest distance of a new squad, in metres |
| `$OVconvoyTech` | 2 | whose vehicles the squads use: 1 Cybrid, 2 Human, 3 both |
| `$server::TeamDamage` | `False` | whether players can hurt their team-mates |
| `$Baddies` | in `ScrapHeap.cs` and others | `true`: squads may drop; `false`: no more |
| `$maxAI` | 28 in `Cybrid Assault.cs` | most AI at a time |
| `Pilot` blocks, `id = 28`, `id = 29` | skill 0.4 | how good the first enemies and the squads are |

`Destroy_Flyer` lowers the ranges to 1800 and 1400 when the attack starts, "to keep the players moving". In
`Alien Maze`, `Harabec's Head` and `WateryGraves`, `$baddies` is a number instead. It is added to the number of living
players to give the size of a patrol.

### In the server file

From `Server_TDM_ALL.cs` of S16:

| Setting | Value | Meaning |
|---|---|---|
| `$server::MaxPlayers` | 12 | most players |
| `$server::TeamPlay` | `true` | teams; the drop points for Yellow depend on it |
| `$server::TimeLimit` | 0 | the longest there is, one day; the missions end themselves |
| `$server::DropInProgress` | `TRUE` | players may join a running mission |
| `$server::AllowTeamYellow`, `$server::AllowTeamBlue` | `TRUE` | the teams a player may choose; the maps then move them to Yellow |
| `$server::Mission` | `$MissionCycling::Stage3` | the first mission after a start |
| `setAllowedItems()` | everything allowed | which vehicles and weapons may be used |

**Fewer players can be better.** `DefendSaThauri.cs` says that "admins should limit the player number to 6 or less".

**S16 lets players fly.** The server files of S4 and S8 forbid three flyers, "as they tend to overload the server". To
do the same, take the `//` away before the `allowVehicle(..., false)` lines with the numbers 9, 91 and 110.

<details>
<summary>Evidence and details</summary>

- `$server::TimeLimit` 0 means 1440 minutes, one day [E, 1.004; not run] ([`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md)).

</details>

## How it hooks into the game

`Destroy_Flyer` defines all of these callbacks itself. Nearly all others have the first four rows, and some of the
rest:

| Callback | What it does here |
|---|---|
| `onMissionLoad()`, `onMissionStart()` | set the text and music; start the mission through `init()` |
| `player::onAdd()` | greets the player |
| `vehicle::onAdd()` | puts the player on Yellow, sets their nav marker, deals with late players |
| `vehicle::onDestroyed()` | objectives, reward, squads, team kills, lost mission |
| `vehicle::onAttacked()`, `structure::onAttacked()` | start the attack early if a player shoots first |
| `vehicle::onMessage()` | gives an AI a new target |
| `vehicle::onScan()` | the MedPak: see [Techniques](#a-scan-that-heals-a-team-mate) |
| `structure::onDestroyed()` | counts the buildings |

**Do not exec a game-type library below these functions.** It would replace several of them with its own.

What a player or an admin may miss, because these maps load no library:

- **Repair pads of the `Zen` kinds do not work.** The simple `heal` and `reload` pads do.
- **Most maps have no scoreboard of their own.** They show the one that the server file or an earlier map left behind.

<details>
<summary>Evidence and details</summary>

- `ZenHeal`, `ZenAmmo` and `ZenAll` triggers are in the stock `multiplayerStdLib.cs`. `heal` and `reload` triggers are
  in `missionStdLib.cs`, which the game loads before every map [S].
- `convoy`, `Predator_Cage`, the two `WAR_AI_` maps and the first pack's `moonpatrol` do exec `multiplayerStdLib.cs`,
  at the top. Their own functions come later and are in effect.
- In S16, six of the 36 missions have an `initScoreBoard()`: `Arctic_Survey`, `Boot Camp`, `Destroy_Flyer`,
  `Moon Patrol`, `Rebel Stronghold` and `SandWar`. S16's server file has none.

</details>

## Techniques worth knowing

### A check that stops by itself

The stock library has `checkBoundary()`, for a single player. It repeats for ever. Dolf Kooz's `MPcheckBoundary()`
looks at all players and repeats only until it has found one:

```
  if  (%jobRun != true )
   {
   schedule( "MPcheckBoundary( "
             @ %dir @ ", "
             @ %obj2 @ ", "
```

(`Destroy_Flyer.cs`, shortened.) A finished stage costs the server nothing more.

### A scan that heals a team-mate

Slade's "MedPak" is one short callback. Scan a team-mate, and their vehicle is repaired and reloaded:

```
   if ((%scanned != %scanner) &&
      (getTeam(%scanned) == getTeam(%scanner)) &&
      (getTeam(%scanned) == *IDSTR_TEAM_YELLOW))
       {
        healobject (%scanned, 2500 );
        reloadObject (%scanned, 2500 );
```

(`vehicle::onScan()` in `Destroy_Flyer.cs`, S16.) There is no waiting time, so it can be repeated. ACrisp's maps have
a repair truck that you scan to be repaired.

## Known problems

All of these were seen by reading the code, none in a running game.

### The mission can be won with nobody alive

The check at the last marker compares two counts:

```
  if ( %howManyAreClose == %howMany )
```

If all players are dead, both are 0, and 0 equals 0. The check runs every 10 seconds, and the mission fails 3 seconds
after the last death. When a check falls into those 3 seconds, the mission is won.

**Mend** (a proposal, in no map of the family):

```
  if (( %howMany > 0 ) && ( %howManyAreClose == %howMany ))
```

### A player killed by a team-mate stays out

This hurts only maps with the older rule, where the dead are out. The script wants to let this player back in. It sets
a mark on the wreck, `%this.state = "tked";`. Later it looks for the mark on the player, `%player.state`. These are
two different things, so the mark is never found.

**Mend** (a proposal; Overrun's `OVStdLib.cs` marks the player in this way). Put this in place of the line
`%this.state = "tked";`:

```
     %player = playerManager::vehicleIdToPlayerNum(%this);
     if (%player != 0) %player.state = "tked";
```

### `SyrtisRaid` cannot be played as it is

It loads `MPCampaignStdLib.cs`, and no known pack holds that file. Without it five shared functions are missing,
`MPcheckBoundary()` among them. So nothing happens when players leave the drop zone or reach a marker.

### Smaller ones

| Where | What happens |
|---|---|
| maps with team damage | **The kick is for every team kill, an accident too.** Killing a friendly AI counts as well |
| most maps | a wreck still counts as a player for `MPcheckBoundary()`: it can start a stage |
| `Escort_Duty` | says that team damage is on, but never sets it: it keeps what the map before it set |
| `Knight's Crusade` | the temple always moves after 3 minutes, not after 2 to 6 by the number of players |
| `Pirate_Hunt` | one enemy group always comes from the same of two places |
| twelve of Slade's maps | the drop ship is never put on the Yellow team |
| `Long Patrol` | some AI blow up like the fuel trucks. Slade knew this and did not find the cause |

<details>
<summary>Evidence and details</summary>

- **Nobody alive:** the test stands in 81 of the 132 files. None of S16's maps asks for more than 0 players.
- **The mark:** `%this.state = "tked";` is in 120 of the 132 files, in `Destroy_Flyer.cs` line 350; the test is line
  148.
- **`SyrtisRaid.cs`:** also not defined are `countLivePlayers()`, `pickPlayer()`, `placeObject()` and
  `checkForPlayersDead()`, and there is no `vehicle::onAdd()` to put players on Yellow.
- **The wreck:** `playerManager::playerNumToVehicleId()` goes on giving the wreck's ID until the player has a new
  vehicle [R, 1.000 server, 1.003r client], and `MPcheckBoundary()` does not ask whether the vehicle is alive.
- **`Knight's Crusade.cs`, lines 328 to 331:** `if ( %numLivePlayers = 1 )` sets the value, it does not compare. All
  four lines take effect in turn, and the last leaves `$TT` at 180. The line for more than four players never holds.
- **`Pirate_Hunt.cs`:** line 509 has `if (%r = 1)`. Line 1007 calls `isGroupdDestroyed()`, a misspelt name, so the
  base's radio call comes whether or not its second group of guards still lives.
- **The drop ship:** `createDropShip()` keeps the ship in `$hercD`, but calls `setTeam(%herc, ...)`, and `%herc` is
  empty there. `Arctic_Survey` is one of the twelve. The function in `Destroy_Flyer.cs` is right.
- **The clean-up lists** in `winCondition()` do not clear the globals: `deleteVariables($navAlpha);` passes what the
  variable holds. The name must be in quotes. See [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "What survives a mission change".

</details>

## Credits and sources

| Who | What, as the files say |
|---|---|
| Dolf Kooz (also Dkooz, SDS Dolf Kooz) | "came up with the idea of Multiplayer Campaigns"; the first maps and the shared functions |
| Slade; Filthy Clyde | the packs and most of the later maps; maps together with Slade |
| ACrisp | five maps |
| Doctor Death | the story of `Alien Maze`; `Harabec's Head`, with Slade |
| Italymon; Emperor Zerg | the story of `WateryGraves`; `Urban Assault`, with Slade |
| johnrich | the repair truck in `DefendSaThauri` and `Moon Patrol` |
| Com. Sentinal [M.I.B.] | the `DED_` missions, and the scripting tutorial that Slade learned from |
| Pincushion, Orogogus, mike the goad, Dull | code and help, thanked by Slade and Filthy Clyde |

Slade on sharing: "Have fun with this stuff, and pass it along to whomever you want to." About changing the missions,
the server file of S8 asks one thing: change Sentinal's only with permission. Of the others Slade writes that "none of
the rest of us really gives a damn".

Files read: `Destroy_Flyer.cs` and `.mis` whole, the shared functions, texts and endings of all 41 missions, the
server files, `repath.cs`, and the data files beside the stock ones. The readmes are `Readme File.cs` (S16) and
`2 make MP Campaigns Dedicated Server Readme.txt` (S4 and S8). Of the stock scripts: `missionStdLib.cs` and
`multiplayerStdLib.cs`.

## How we know

Nothing on this page was tried in a running game for it. Line numbers are those of the files in S16. The tags in the
folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the packs' own |
| [S] | a script or readme that came with the game |
| [R, 1.000] | a run of that version of the game. 1.003r is the community's 1.003 build of 2021 |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

What has no tag was read in the mod's files. Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
