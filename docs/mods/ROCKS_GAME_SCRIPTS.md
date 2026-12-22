# Rock's game scripts

Three games against computer-driven vehicles, made by Rock for dedicated Starsiege servers. Each one runs on the
game's own deathmatch maps:

- **Four Horsemen**: four strong opponents patrol the map. Destroy all four.
- **Killer Klones**: a copy of your own vehicle is sent to hunt you.
- **Turkey Shoot**: 20 unarmed targets run about, and an armed Farmer guards them.

With this page you can set up any of them on a server, change its settings and choose maps for it. If you write
scripts, you can also learn how they make, steer and remove AI vehicles. **The mod's files are not included.**

This page describes Four Horsemen 1.1, Killer Klones 2.0 and Turkey Shoot 1.2. It was written from the scripts and
from Rock's own texts, not from playing the games.

## Before you start

- You need a dedicated server. Rock advises a second computer for it: "you need two PC's to run an AI game".
- Only the server installs anything.
- One server runs one of the three games at a time.
- Leave team play off, as the server files do.
- Use the maps that came with the game. **Four Horsemen can hang the server on some maps:** see
  [Choosing maps](#choosing-maps).

**Words used on this page**

| Word | Meaning |
|---|---|
| AI | a vehicle driven by the computer |
| dedicated server | a server started on its own, for others to join |
| server file | the script that a dedicated server is started with |
| stock | as it came with the game |
| `exec()` | the command that loads another script |
| global | a variable that starts with `$`; each setting is one |
| callback | a function that the game calls when something happens |
| player ID, vehicle ID | the numbers of a player and of a vehicle. They are two different things |
| dot-operator variable | a value kept on a player or a vehicle, such as `%player.level` |
| nav point | a point on the map to steer by |
| base group | the objects of one base in a map file, such as `YellowBase` |
| admin package | Rock's Server Admin Package, a separate mod: [`ROCKS_SERVER_ADMIN.md`](ROCKS_SERVER_ADMIN.md) |

**On this page**

- [What the games do](#what-the-games-do)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Choosing maps](#choosing-maps)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

Skip **Evidence and details** on a first read.

## What the games do

All three are deathmatch games. The two shooting games, Four Horsemen and Turkey Shoot, are played in rounds. Killer
Klones goes on until the time limit.

| | Four Horsemen | Killer Klones | Turkey Shoot |
|---|---|---|---|
| Opponents | 4 | up to 2 for each player | 20 turkeys and 1 Farmer |
| Start | 20 seconds after the first vehicle | 30 seconds after you spawn | 20 seconds after the first vehicle |
| Rounds a map | 3 | none | 3 |
| Score | the normal deathmatch score | levels of the clones you destroy | the normal deathmatch score |
| Time limit in its server file | 120 minutes | 45 minutes | 45 minutes |
| Most players | 8 | 10 | 10 |

**In all three, a kill heals and reloads the destroyer some seconds later.** This is for AI too. Shields are not
filled up.

### Four Horsemen

1. Conquest, War, Famine and Death come down in drop pods between the bases.
2. They drive from nav point to nav point as a group. While they do, they hold their fire.
3. When a player is within 800 meters of their leader, all four attack.
4. A player farther off who targets or hits one of them can draw the whole group.
5. A destroyed Horseman comes back after 2 minutes, near the leader, if another one is still alive.
6. When none is left, the round is won. After the third round the map ends.

**The script chooses their targets.** It looks again about every 8 seconds, and each time someone is destroyed. It gives
the nearest players to the Horsemen first. When players outnumber the Horsemen, those farthest off are left alone.

Missiles, mines, plasma and SGuns are switched off for players. Rock's rules text calls the Horsemen "legal, unmodded
Hercs".

<details>
<summary>Evidence and details</summary>

- All of this part is [C], from `RocksHorsemen.cs`. The target choice is `RocksAllocateTargets()`.
- The leader is the first living one, in the order Conquest, War, Famine, Death (`Rocks4HSetLeader()`).
- A lone player who targets one is followed up to about 1000 meters from the leader, one who hits one up to about
  1400. The group drives to that player with fire held, and attacks inside 800.
- Rock's comment says that outnumbered Horsemen "will double-up on the closest players". As the code is written, that
  happens with three alive: they take the two nearest players. With four alive, each takes a different one of the four
  nearest. The number of players to attack is `($RocksHorsemenCount+1)/2`, which is 2.5 for four, and the counter that
  is compared with it holds whole numbers only.
- The 8-second check is left out once when an order has gone out since the last one (`Rocks4HTargetUpdate()`).
- **They drive in a line of the script's own.** Rock's comment says that the game's `formation` order "doesn't work
  well". So each nav point gets four places, 7 degrees apart around the middle of the map (`RocksNavFormation()`). Each
  Horseman is sent to one of them.
- When one Horseman hits another on patrol, the group's route order is given again, so that they do not fight.
- The pilots have ids 34 to 37, with `skill` and `accuracy` 1.0, and `targetFreq` and `trackFreq` 0.0. Rock's site
  says "I've disabled the AI target engagement algorithms" this way, and that the vehicles' sensors were deleted.
- The four `.veh` files are the Knight's Apocalypse, vehicle id 10 [S, `defaultVehicles.cs`]. Their part lists hold no
  sensor, which agrees with Rock's text.
- The weapon list is in `EXTOnMissionPreLoad()`.
- The Horsemen say lines in chat, with sound, when they lock on, kill, die or have nothing to do.

</details>

### Killer Klones

1. You spawn. After 30 seconds a clone of your vehicle comes down in a drop pod, 500 to 1000 meters away on each axis.
2. 8 seconds later it is ordered to attack you, and only you.
3. When all your clones are destroyed, the next set comes 30 seconds later.
4. When you spawn again, your old clones are removed first.

**You choose how hard it is by scanning anything.** The first scan shows your level. Each further scan within some
seconds raises it by one. After the highest level comes 0, which turns cloning off for you.

| Level | Clones, and how strong each is (1 to 5) |
|---|---|
| 0 | none |
| 1 to 5 | one: 1, 2, 3, 4 or 5 |
| 6 | two: 3 and 3 |
| 7 | two: 3 and 4 |
| 8 | two: 4 and 4 |
| 9 | two: 4 and 5 |
| 10 | two: 5 and 5 |

Clones carry what you carry. **If you have a shield capacitor or a shield modulator, your clone has it too**, and the
script uses it.

How the score changes:

| What happens | Your score |
|---|---|
| you destroy your own clone | plus the clone's strength |
| you destroy someone else's clone | minus that clone's strength |
| your clone destroys you | minus your level |
| you destroy another player | no change |

<details>
<summary>Evidence and details</summary>

- All [C], from `RocksKlones.cs`: `RocksCloneManager()`, `RocksCloneMaker()`, `RocksCloneLevel()`,
  `RocksCloneOnDestroyed()`, `RocksCloneScore()`.
- The table of levels is Rock's, in the comment above `RocksCloneManager()`. With `$RocksMaxClones` at 3 it goes on to
  level 15.
- The scan window is 5 seconds after the first scan and 5 to 10 seconds after each further one. When it closes, a
  player with cloning on, no clone and none on the way gets a new set.
- The five pilots have ids 28 to 32, with `skill` and `accuracy` 0.2, 0.4, 0.6, 0.8 and 1.0.
- A new level counts from the next set of clones. Those already on the map stay as they are.
- The score starts again at your first vehicle on a new map.
- When a player is destroyed, that player's clones are ordered to hold their fire.

</details>

### Turkey Shoot

1. 20 turkeys come down in drop pods. They have no weapons.
2. They run between six hidden nav points. A turkey picks a new one when it arrives, when a player targets or hits it,
   or when it targets a player.
3. The Farmer comes last, and waits at the middle of the map.
4. Every 30 seconds a waiting Farmer looks for the nearest player within 800 meters, and attacks. A player who
   targets or hits a waiting Farmer is attacked at once, at any distance.
5. After killing a player the Farmer goes back to the middle.
6. A destroyed Farmer is replaced after 20 seconds.
7. When all turkeys are gone the round is over, and the Farmer goes too. After the third round the map ends.

The same weapons are switched off as in Four Horsemen. An admin can send the Farmer away and bring the Farmer back:
see [Switching the Farmer on and off](#switching-the-farmer-on-and-off).

<details>
<summary>Evidence and details</summary>

- All [C], from `RocksTurkeys.cs`.
- The pilots are id 33 (turkey: `skill` 0.1, `aggressiveness` 0.0) and id 34 (Farmer: `skill` 1.0).
- The turkey is a Metagen Seeker, vehicle id 35, with both weapon places empty and no shield. The four Farmer
  files are Knight's Apocalypses, vehicle id 10 [S for the names]. One of the four is picked at random, never the same
  twice in a row.
- The turkeys left are announced after each one destroyed, and otherwise about once a minute.
- The Farmer also drops an attack and goes back after targeting a turkey (`RocksTurkeyOnTargeted()`).

</details>

## The files

The mod's files are not included with this page. Each game has its own zip:

| Game | Zip | Its own files |
|---|---|---|
| Four Horsemen | `RocksFourHorsemen.zip` | `RocksHorsemen.cs`, `Rocks4HServer.cs`, `HorseWhite.veh`, `HorseRed.veh`, `HorseBlack.veh`, `HorsePale.veh` |
| Killer Klones | `RocksKillerKlones.zip` | `RocksKlones.cs`, `RocksKKServer.cs` |
| Turkey Shoot | `RocksTurkeyShoot.zip` | `RocksTurkeys.cs`, `RocksTKServer.cs`, `Turkey.veh`, `Farmer1.veh` to `Farmer4.veh` |

These are in every one of the three zips, with the same content:

| File | What it is |
|---|---|
| `RocksDMLib.cs` | the hooks: copies of stock callbacks, each with one line added |
| `RocksAdminStubs.cs` | a small stand-in for the admin package, used when that is not installed |
| `RocksGameScripts.doc` | Rock's instructions |

Each zip also has a `version.txt`, which differs. All files go into one folder, `RocksStuff`, in the Starsiege folder.

<details>
<summary>Evidence and details</summary>

**sha256**, a number that tells you whether you have the same file:

```
3af5bf434388ad01a2e6142dea13abbff0600aaddaafe03d358848a3e936d497  RocksHorsemen.cs     1.1
a2b3984edd2ef30269d40a678b53f7073b1b242176c0b2e071308b1d86af3826  RocksKlones.cs       2.0
7d305a641262a5106d70c4f898e457fa8057da1b200124623b85df632996ceba  RocksTurkeys.cs      1.2
b0be68a8271012bdbd29ae84d3d999ea6587e1713c248cd03f7a94772692b31c  RocksDMLib.cs
bfd9a27691407bad61970b04c379fe921dc1b074948c2c3cfef33028a81a99a4  RocksAdminStubs.cs
```

**The versions**, from the three `version.txt` files:

| Game | Version | Date | Change for a user |
|---|---|---|---|
| Killer Klones | 1.0 | 10 Mar 2001 | first |
| | 1.1 | 5 May 2001 | "Placed the package into the public domain" |
| | 1.2, 1.3 | 4 Jun and 8 Jul 2001 | none named: a version number; "Minor cleanup release" |
| | 1.4 | 29 Jul 2001 | clones turn less wildly (`aggressiveness` 0.1) |
| | 1.5 | 8 Dec 2001 | hooks added for Turkey Shoot |
| | 1.6 | 17 Feb 2002 | pilots moved into the script |
| | 2.0 | 18 Nov 2002 | clones use shield capacitor and modulator |
| Turkey Shoot | 1.0, 1.1 | 8 and 9 Dec 2001 | first; "minor bug fixes" |
| | 1.2 | 17 Feb 2002 | the weapons are switched off in the script, not in the server file |
| Four Horsemen | 1.1 | 17 Feb 2002 | first ("Initial") |

</details>

## Installing and running

These steps are Rock's, from `RocksGameScripts.doc`. Step 2 is added here.

1. Make a folder `RocksStuff` in the Starsiege folder. Unzip the game into it. You can put all three games there.
2. Make a copy of `multiplayer\DMstdLib.cs`, so that you can go back.
3. Open `multiplayer\DMstdLib.cs` in Notepad and add this as the very last line:

   ```
   exec("RocksStuff\\RocksDMLib.cs");
   ```

4. Copy your shortcut for a dedicated server. In the copy, change the server file to the game's own one, for example
   `RocksStuff\Rocks4HServer.cs`.
5. Open that server file. Put your own titles in `$motd` and `$server::Hostname`.
6. Open `motd.cs` in the Starsiege folder and put `//` in front of the line that sets `$motd`. Otherwise it replaces
   yours.
7. Start the server with the new shortcut. Join it from the computer you play on.

**Type the line of step 3 yourself.** Text copied out of Rock's document has curly quotes, and the game does not take
them.

**From then on, every map that loads `DMstdLib.cs` on that computer needs a Rock script.** Started with a normal
server file, such a map calls functions that do not exist, and the scores do not work. Put your copy of
`DMstdLib.cs` back for normal games.

How to start a dedicated server is explained in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

### With the admin package

The games run with or without it. If you have it, each server file looks for a settings file of its own and loads it
first:

| Game | Settings file it looks for |
|---|---|
| Four Horsemen | `RocksStuff\Rocks4HAdmin.cs` |
| Killer Klones | `RocksStuff\RocksKKAdmin.cs` |
| Turkey Shoot | `RocksStuff\RocksTKAdmin.cs` |

None of the zips holds such a file. Make it as a copy of one of the admin package's settings files.

**Keep the admin package's own `RocksDMlib.cs`.** The games' zips hold an older file of that name, so do not let it
overwrite the newer one. The line in `DMstdLib.cs` is the same for both: do not add it twice.

<details>
<summary>Evidence and details</summary>

- Rock's document writes the file name as `RocksDMlib.cs`; in the zips it is `RocksDMLib.cs`. Windows takes either.
- The scripts test `$RocksVersion`, which the admin package sets. When it is empty they load `RocksAdminStubs.cs`.
- The game script is loaded after the admin package. So its extension functions replace those of the package's
  extension file. They also replace the two of its scanner, `EXTVehicleOnAdd()` and `EXTVehicleOnScan()`, so the
  automatic SuperScanner does nothing during these games.
- `RocksDMlib.cs` of the admin package 4.2 also defines `getTeamKills()` and `getTeamDeaths()`, and no longer says the
  stock welcome line. The other functions are the same.

</details>

### What is written down about players

Without the admin package the games write no log of their own. **The game's own log still can:** if the server sets
`$missionLogFile`, stock code writes the name and IP address of each player who joins.

With the admin package, Four Horsemen adds the name, score, kills and deaths of each player to the package's log when
the third round is won. What else that log holds is in [`ROCKS_SERVER_ADMIN.md`](ROCKS_SERVER_ADMIN.md).

### How much computer it takes

Rock's own numbers: a 300 MHz Pentium II with 128 MB, used only as the server, was at 40% of its processor and 93% of
its memory with 8 to 10 players. The player limits in the server files are set for that.

## Choosing maps

The games have no maps of their own. The maps are the list in the server file, `$MissionCycling::Stage0` and on. From
`Rocks4HServer.cs` (Rock):

```
// These maps work well with the Four Horsemen because they have
// four well spread-out bases
//
$MissionCycling::Stage0		= "DM_Terran_conquest";
$MissionCycling::Stage1		= "DM_Cold_Titan_Night";
$MissionCycling::Stage2		= "DM_Heavens_Peak";
$MissionCycling::Stage3		= "DM_Moonstrike";
$MissionCycling::Stage4		= "DM_The_Guardian";
$MissionCycling::Stage5		= "";
```

To use other maps:

1. Write their names in the list, without a gap in the numbers.
2. End the list with an empty `""`.
3. Check each map against the two parts below.

### What a map needs

| Game | What it reads in the map |
|---|---|
| Four Horsemen | base groups with a nav point: **at least one is needed**, and Rock chose maps with four, well spread out |
| Turkey Shoot | the same, but only to find the middle; without them it takes the point 0, 0 |
| Killer Klones | nothing |

A base group is a group named `YellowBase`, `RedBase`, `BlueBase` or `PurpleBase`. Directly in it, the script looks for
an object whose name starts with `nav` or `Nav`.

**Do not run Four Horsemen on `DM_Impact`, `DM_Mercury_Rising` or `DM_Sacrifice_to_Bast`.** They have no such nav
point, and the server would hang: see [Known problems](#known-problems). The other 13 stock deathmatch maps have one.

Rock left the city map and the "overly large" maps out of all three lists. AI get lost in
cities and behind steep hills, and an AI that drops onto a building gets stuck in it.

### Maps from other people

Many custom maps define callbacks of their own, and those replace Rock's. Then a part of the game stops, or all of it.
Rock's advice is to edit such a map:

1. Open the map's `.cs` file.
2. Look for the functions listed under [How it hooks into the game](#how-it-hooks-into-the-game).
3. If the map's version does nothing you need, give it another name.
4. If you need it, add Rock's call to it. For a welcome message in `player::onAdd(%player)`, the line is
   `RocksPlayerOnAdd(%player);`.

<details>
<summary>Evidence and details</summary>

- The base groups were listed from the `.mis` files of the 16 stock `DM_` maps [S]. `DM_City_on_the_Edge` has two
  bases, and the other 12 usable maps have four.
- `DM_Impact` and `DM_Sacrifice_to_Bast` have no base groups. `DM_Mercury_Rising` has them, but its nav points stand
  in another group.
- `DM_Sacrifice_to_Bast` is in Rock's lists for the other two games, not in the one for Four Horsemen.
- **Capitals do not matter in the group names.** `DM_Heavens_Peak` writes `redBase` where the script says `RedBase`,
  and Four Horsemen found all four of its bases [R, retail 1.000].
- The seven stock maps in Rock's lists define none of the callbacks of `RocksDMLib.cs` [S].
- Rock's advice on custom maps is from the script notes on rockshq.com. The call for step 4 is the one in
  `RocksDMLib.cs`.

</details>

## Settings

**Most settings are lines at the top of the game's script.** You can change them there. You can also write them in the
server file, **below** the line that loads the script. Above it they are overwritten.

This example is made for this page and was not run:

```
exec("RocksStuff\\RocksHorsemen.cs");

$RocksMax4HCycles = 1;        // one round a map
```

### Four Horsemen settings

| Global | Shipped value | Meaning |
|---|---|---|
| `$RocksAITeamColor` | `"YELLOW"` | their team: YELLOW, RED, BLUE or PURPLE. Change it in the script only |
| `$Rocks4HDistance` | 800 | how near the leader a player must be for the general attack |
| `$RocksContextChatFreq` | 60 | seconds between idle chat lines |
| `$Rocks4HStartDelay` | 20 | seconds before the first round and between rounds |
| `$Rocks4HRespawnDelay` | 120 | seconds before a destroyed Horseman comes back |
| `$RocksMax4HCycles` | 3 | rounds a map |
| `$Rocks4HTargetFreq` | 8 | seconds between target checks |

`$RocksMaxNavs` is there too, but nothing in effect reads it.

### Killer Klones settings

| Global | Shipped value | Meaning |
|---|---|---|
| `$RocksCloneDelay` | 30 | seconds between your spawn, or your last kill, and new clones |
| `$RocksCloneDefault` | 1 | the level a player starts with |
| `$RocksMaxClones` | 2 | most clones for each player; the highest level is five times this |
| `$RocksAIScap` | `TRUE` | the script works the clones' shield parts |
| `$RocksHumanScap` | `FALSE` | the same for players' vehicles. Rock used it for testing only |
| `$RocksVisitTime` | 250 | milliseconds between two passes over the shields |
| `$RocksHitFactor` | 1.0 | how much shield one hit is taken to cost |

### Turkey Shoot settings

| Global | Shipped value | Meaning |
|---|---|---|
| `$RocksTurkeyPassword` | `"Password"` | password for the Farmer switch. **Change it** |
| `$RocksMaxTurkeys` | 20 | turkeys in a round |
| `$RocksTurkeyFarmer` | `true` | whether there is a Farmer |
| `$RocksMaxTurkeyNavs` | 7 | nav points; one is the Farmer's place. **Keep it at 3 or more** |
| `$RocksTurkeyTeamColor` | `"YELLOW"` | team of the turkeys and the Farmer. Change it in the script only |
| `$RocksFarmerDistance` | 800 | how near a player must be for the Farmer's check; also how far out things drop |
| `$RocksFarmerChatFreq` | 60 | seconds between the Farmer's idle chat lines |
| `$RocksFarmerTime` | 30 | seconds between the Farmer's checks |
| `$RocksMaxTurkeyCycles` | 3 | rounds a map |
| `$RocksTurkeyDropDelay` | 20 | seconds before a round, and before a new Farmer |

### Switching the Farmer on and off

This works from an admin's own computer. Put these two lines in that computer's key map file, with your own password
and keys. They are from a comment in `RocksTurkeys.cs` (Rock), joined into one line each:

```
bind(keyboard0, make, alt,"5", TO, "remoteEval(2048, RocksFarmerStop, \"Password\");");
bind(keyboard0, make, alt,"6", TO, "remoteEval(2048, RocksFarmerStart, \"Password\");");
```

`remoteEval()` runs a function on another computer, and 2048 stands for the server. **The server asks for nothing but
the password.** With the shipped one, any player who knows these lines can use them.

### Settings of the stand-in file

Without the admin package, two more values count:

| Global | Value | Meaning |
|---|---|---|
| `$RocksHealDelay` | 8 seconds; 2 in Four Horsemen | time from a kill to the healing; 0 turns it off |
| `$RocksWelcomeMsg` | set by each game | the message box a joining player gets |

Set them in the server file, below the line that loads the game. With the admin package its own settings count.

## How it hooks into the game

There are three layers:

1. **`RocksDMLib.cs`** defines stock callbacks again. Each does what the stock one does, and then calls a Rock
   function.
2. **`RocksAdminStubs.cs`**, or the admin package, holds those Rock functions. They pass the call on.
3. **The game's script** answers. Its functions start with `EXT`.

So when a vehicle is destroyed, three functions run:

```
vehicle::onDestroyed()  ->  RocksVehicleOnDestroyed()  ->  EXTVehicleOnDestroyed()
```

**A map must not define any of these below its `exec()` lines**, or it must make the call in the second column:

| Function | The call that must stay in it |
|---|---|
| `player::onAdd(%this)` | `RocksPlayerOnAdd(%this);` |
| `player::onRemove(%this)` | `RocksPlayerOnRemove(%this);` |
| `vehicle::onAdd(%this)` | `RocksVehicleOnAdd(%this);` |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | `RocksVehicleOnDestroyed(%destroyed, %destroyer);` |
| `vehicle::onAttacked(%this, %attacker)` | `RocksVehicleOnAttacked(%this, %attacker);` |
| `vehicle::onTargeted(%targeted, %targeter)` | `RocksVehicleOnTargeted(%targeted, %targeter);` |
| `vehicle::onArrived(%vehicle, %where)` | `RocksVehicleOnArrived(%vehicle, %where);` |
| `vehicle::onScan(%scanned, %scanner)` | `RocksVehicleOnScan(%scanned, %scanner);` |
| `structure::onScan(%scanned, %scanner)` | `RocksStructureOnScan(%scanned, %scanner);` |
| `onMissionPreLoad()` | `RocksOnMissionPreLoad();` |
| `onMissionEnd()` | `RocksOnMissionEnd();` |

`RocksDMLib.cs` also replaces `getPlayerScore()` and `getTeamScore()`, for the scoreboard.

### What is different from stock deathmatch

- Death messages, the log lines and the healing pads stay as they are.
- **Every new vehicle is made red, AI too.** Stock leaves AI alone. The games give their AI a team afterwards.
- A map's own scan text is not shown.
- The rules text is the game's own.
- When the map ends, everything still scheduled is cancelled.

<details>
<summary>Evidence and details</summary>

- `RocksDMLib.cs` is loaded at the end of `DMstdLib.cs`, so its definitions replace the stock ones at every map.
  A map's own, written further down in its file, replace them again.
- The head of `RocksDMLib.cs` says that each function "has one line added to it". In `vehicle::onAdd()` the lines that
  returned for an AI vehicle are commented out besides. That is why the games hear of AI vehicles too.
- Stock `vehicle::onScan()` and `structure::onScan()` show their third parameter; Rock's copies do not have it [S].
- `RocksOnMissionEnd()` calls `flushConsoleScheduler()`.
- `EXTMissionStart()` runs at the first join or the first vehicle of a map, not at the map's start.
- In a map that keeps the call out of `player::onAdd()`, Killer Klones never gives a new player a level. That player
  gets no clones until they choose a level by scanning.

</details>

### Making a fourth game

The `EXT` functions are the place to start: copy one of the three scripts, keep all its `EXT` functions, and replace
what they call. The list, with what each must return, is in [`ROCKS_SERVER_ADMIN.md`](ROCKS_SERVER_ADMIN.md), "Extensions".

## Techniques worth knowing

### Bringing a vehicle by drop pod

`RocksRandomDrop()`, shared by `RocksHorsemen.cs` and `RocksTurkeys.cs` (Rock), here from the first:

```
	%z = getTerrainHeight(%x, %y); 

	setPosition(%vehicle, %x, %y, %z + 3000);

	dropPod(%x, %y, %z + 3000, %x, %y, %z + 10, %vehicle);
```

The first three numbers of `dropPod()` are where the pod starts, the next three where it lands. **The height is always
the ground's height plus something.** Rock's comment in Killer Klones gives the reason: "We don't want the dropPod
burying the clone 6 feet under."

### Cloning a player's vehicle

From `RocksCloneMaker()` in `RocksKlones.cs` (Rock), shortened where marked:

```
	%clone = cloneVehicle(%vehicle);

	addToSet("MissionGroup", %clone);

	setPosition(%clone, %x, %y, %z+3000);

	setPilotID(%clone, $RocksClone[%level]);
	// ...
	%clone.clone = %vehicle;
	// ...
	dropPod(%x, %y, %z + 3000, %x, %y, %z+10, %clone);

	schedule("RocksCloneOrder(" @ %clone @
			", attack," @ %vehicle @ ");", 8);
```

- The order is the last step, 8 seconds later. `RocksCloneOrder()` first checks that the clone still exists.
- `%clone.clone` keeps the player's vehicle ID on the clone. That is how the script later knows whose clone was
  destroyed.
- **A clone cannot have a name of its own.** Rock's comment: the next vehicle with the same pilot "would overwrite the
  name for all hercs that use the same pilotID".

### Rounds, and a number that cancels old plans

A Horseman's return is planned 120 seconds ahead. By then the round may be over. So the round's number is written into
the plan, and checked when it runs. From `RocksHorsemen.cs` (Rock):

```
function Rocks4HSpawnHorseman(%which, %cycle)
{
	if ((%cycle != $Rocks4HCycleCount) || !$RocksHorsemenCount)
		return;
```

Killer Klones does the same for each player with `%player.instance`, which goes up at each spawn. Rock added it after
a crash that "Took me two MONTHS to find": a player who came back quickly got two sets of clones.

### Cleaning up

Rock's site says that AI must be tracked, or "the server will eventually crash due to un-reclaimed memory". The
scripts do four things:

1. Each AI's vehicle ID is kept in a numbered global, such as `$RocksHorsemen[%i]`.
2. When it is destroyed, the global is set to 0 at once.
3. The wreck is deleted a little later: after 1 second in two of the games, 8 in Killer Klones.
4. All AI are deleted when the map ends. In the two round games this also happens when the last player leaves.
   In Killer Klones a player who leaves takes their own clones away.

From `RocksTurkeyDown()` in `RocksTurkeys.cs` (Rock):

```
	$RocksTurkey[%turkey.number] = 0;

	$RocksTurkeyCount--;

	schedule("deleteObject(" @ %turkey @ ");", 1);
```

**Delete the vehicle you were told about, not the one in your list.** Rock's comment in `RocksCloneOnDestroyed()`
explains why: the value in the list was sometimes already 0, and `deleteObject(0)` "crashes the server".

### Pilots made at the start of each map

The `Pilot` blocks stand inside a function, such as `RocksCloneMissionStart()`, and are made again on every map. That
is needed: when a map loads, stock `loadMission()` calls `flushPilots()`.

### Working the shields of an AI

`RocksKlones.cs` keeps every AI vehicle with a shield capacitor or modulator in a linked list: each vehicle holds the
ID of the next. A loop goes through it four times a second. A vehicle must exist when it is put in, and be taken out
**before** it is deleted.

<details>
<summary>Evidence and details</summary>

- Rock found no way to read the shield's level, so the script estimates it: full at the start, less at each hit, more
  at each pass. When the estimate reaches 0 it uses the capacitor (`RocksScapHit()`, `RocksScapCharge()`).
- `RocksScapVisit()` turns the shield toward the target with `postAction(%next, IDACTION_SHIELD_TRACK, 1);`.
- The list is `RocksLink()` and `RocksUNLink()`, with the dot-operator variables `.head` and `.tail`. Rock's comment
  on a missing object: it "will most likely crash your machine".
- The whole method, with Rock's table of shields, is in [`AI_PILOTS_CASES.md`](../AI_PILOTS_CASES.md), section 6.
- `flushPilots()` is in `stdlib.cs`, `loadMission()` [S].

</details>

## Known problems

### Stated by Rock

- AI get lost in cities and behind steep hills, and stuck in buildings.
- On one computer for server and play, the game "probably won't run smoothly".
- Custom maps often replace the callbacks that the games need.
- The rules text is cut off by the game when it is too long.

### Seen in the code

**All three**

- Setting `$RocksATRscoring` without the admin package changes only the rules text, not the scores.

**Four Horsemen**

- **It hangs on a map without a nav point in a base group.** The script looks for a nav point other than the last one.
  When there is only one, that search never ends. It starts as soon as the four go on patrol.
- **On a map with AI vehicles of its own the count goes wrong.** Each AI destroyed counts as a Horseman.

**Killer Klones**

- **If you lose your vehicle while choosing a level, scanning changes for you.** From then on, until the next map,
  every scan raises your level at once. You can still reach the level you want.

**Turkey Shoot**

- **The shipped password is `Password`.** Change it.
- **The Farmer can be left without a task.** If a player under attack leaves, or is destroyed by someone else, the
  script does not send the Farmer back or choose a new target. Targeting the Farmer does not help then.
- **With `$RocksMaxTurkeyNavs` at 2 it hangs.** The turkeys then have one nav point, and the search for another one
  never ends.
- As in Four Horsemen, a map's own AI vehicles would be counted, here as turkeys.

<details>
<summary>Evidence and details: the cause of each, and the smaller ones</summary>

All [C]: read in the scripts, not seen in a run.

- **The hang.** `RocksGetRandomNav()` calls `RocksNewRandom($RocksLastNav, 0, $RocksNavCount-1)` (lines 343-362 of
  `RocksHorsemen.cs`). That repeats `randomInt()` while the result equals the old number. With one nav point both are
  always 0. `RocksMakeAreaNavs()` makes one nav point in the middle and one for each base it finds.
- **The hang in Turkey Shoot.** `RocksTurkeyRun()` repeats `randomInt(1, $RocksMaxTurkeyNavs-1)` until the result is
  not the turkey's present nav point.
- **The count.** `Rocks4HOnDestroyed()` and `RocksTurkeyOnDestroyed()` treat every destroyed vehicle without a player
  as theirs.
- **The level.** `RocksCloneTimer()` returns without setting `%player.timer` to 0 when the player has no vehicle. The
  next scan then takes the branch that raises the level. `RocksCloneGameInit()` resets it at the next map.
- **The Farmer.** `RocksFarmerAutoOrder()` does nothing while `$RocksFarmer.idle` is 0, and only
  `RocksFarmerCeaseFire()` sets it to 1. That is called when the Farmer is made, destroys a player or targets a
  turkey.
- **A lone Horseman on an empty server.** If the last player leaves while a return is planned, that Horseman
  is still made. At the next start the slot is filled anew, and the old one is no longer tracked.
- **Turkey Shoot's timers can run twice.** The one-minute announcement and the Farmer's check are started again at
  each round. The old ones stop only if they come due in the pause between rounds.
- **The heal without the admin package** is also planned when a vehicle destroys itself. The admin package leaves that
  case out.
- **ATR scoring** is a way of scoring that the admin package has. `RocksPlayerScore()` in `RocksAdminStubs.cs` does
  not read the setting.

</details>

## Credits and sources

All three games are by **Rock**, whose web site was rockshq.com. The files name no one else. `RocksDMLib.cs` says that
its functions "all came from the original Starsiege files", which are Dynamix's.

`version.txt` of Killer Klones says that the package was placed in the public domain. The files of the other two do
not say.

<details>
<summary>Evidence and details</summary>

Read for this page:

- `RocksHorsemen.cs`, `RocksKlones.cs`, `RocksTurkeys.cs`, their three server files, `RocksDMLib.cs`,
  `RocksAdminStubs.cs`
- `RocksGameScripts.doc`, the three `version.txt`, the part lists in the nine `.veh` files
- `RocksServerAdmin.cs` and `RocksDMlib.cs` of the admin package 4.2, for how the games run with it
- the downloads page of rockshq.com, with its script notes
- stock `DMstdLib.cs`, `stdlib.cs`, `defaultVehicles.cs`, `datVehicle.cs`, `Server_DM_ALL.cs`, `motd.cs`, and the 16
  stock `DM_` maps (`.mis`; the `.cs` of the seven in Rock's lists)

</details>

## How we know

Almost everything here was read in the scripts and in Rock's own texts. The tags in the folded blocks mean:

| Tag | Known from |
|---|---|
| none, or [C] | community scripts and documents: here Rock's own |
| [S] | the scripts and maps that came with the game |
| [R, exe] | a run of the game, with the version of the program |

<details>
<summary>Evidence and details</summary>

Two facts come from runs. On `DM_Heavens_Peak`, Four Horsemen 1.1 made its five nav points: the middle and four bases
[R, retail 1.000 server].

The other is taken from [`AI_PILOTS_CASES.md`](../AI_PILOTS_CASES.md), section 6. Four Horsemen 1.1 ran as written: the four were
made, patrolled, came back and ran their three rounds [R, retail 1.000 server, 1.003r client]. No run of the other two
games is recorded there.

</details>
