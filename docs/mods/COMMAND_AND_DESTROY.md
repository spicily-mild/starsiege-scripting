# Command & Destroy (C&D)

Command & Destroy is a multiplayer game mode, made by Gen. Raven [M.I.B.]. Players earn credits for kills and spend them
on AI vehicles, turrets and items.

With this page you can run the maps on a server, change prices and settings, make a C&D map of your own, or borrow its
methods for another script. It describes v2.0 (June 2002) unless it says otherwise.

**There is no C&D library.** Each map script holds the whole mode itself.

"The script does" means that it is written so in the code. Nothing here is a report of play.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | a `.mis` file with the objects and a `.cs` file with the script |
| library | a script that others load with `exec()` |
| stock | made by Dynamix, shipped with the game |
| AI | a vehicle or turret driven by the computer |
| nav marker | a point the player marks |
| scan | to use the scanner on a target |
| drop | a player's vehicle arriving on the map |
| callback | a function the game calls for you, such as `player::onAdd()` |
| global | a variable that starts with `$`; every script sees it |
| player ID, vehicle ID | a player's or a vehicle's number |
| dot-operator variable | a value stored on an ID: `%player.credits` |

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Making a map for it](#making-a-map-for-it)
5. [Settings](#settings)
6. [How it hooks into the game](#how-it-hooks-into-the-game)
7. [Techniques worth knowing](#techniques-worth-knowing)
8. [Known problems](#known-problems)
9. [Credits and sources](#credits-and-sources)
10. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

A player's game goes like this:

1. **Start.** They get 30 credits on joining, and again on each new map. Unspent credits are lost.
2. **Earn.** Each kill pays 8, 6 or 5 credits.
3. **Buy.** They scan target balls at a base to choose and buy vehicles, turrets and items.
4. **Fight.** Bought vehicles and turrets make kills too, and those pay the buyer.

The prices are in [the v2.0 price list](#the-v20-price-list).

<details>
<summary>Evidence and details</summary>

- The rules on this page are those of v2.0, as written in `C&D_Avalanche.cs` [C].
- The `AUTHOR` line of every map script names Gen. Raven [M.I.B.].
- `C&D Revision.txt` calls the second version "Command and Destroy v2.0", "Last Updated: 6/12/02 - 6/24/02". The first
  version's map scripts carry the file date 2 September 2001.
- Seven later maps by other makers change the shop and add defenders of their own.
- Each map script execs two stock libraries, `multiplayerStdLib.cs` and `DMstdLib.cs`, and is about 2,300 to 2,900 lines
  long.
- The 30 credits are `$initCredits`. They are given in `player::onAdd()` and `onMissionLoad()`.
- `fiveMinuteWarning()` tells the players that unspent credits are lost, 5 minutes before a time limit ends.

</details>

### Earning credits

| Credits | For |
|---|---|
| 8 | Apocalypse, Gorgon, Adjudicator, Executioner (and their Knight's or Platinum Guard forms), Olympian |
| 6 | Basilisk, Minotaur, Shepherd, Disrupter, Dreadlock, Myrmidon |
| 6 | the Knight's Basilisk, Minotaur, Disruptor and Myrmidon; Metagen Shepherd; Harabec's Predator |
| 5 | every other vehicle, and a turret |
| 8 | any vehicle that steps on the player's armed proximity mine |

- **Kills by what you bought pay you.** A vehicle destroyed by your AI vehicle, turret or K-SAT (a strike you can buy)
  pays the same 8, 6 or 5.
- **The mine pays nothing** for your own vehicle, your AI and, in team play, a team mate's vehicle.
- **Destroying your own AI pays nothing.** In team play it is a team kill as well.
- **In team play, your AI, turrets and K-SAT earn nothing for a victim of your own team.** For deathmatch, see
  [Known problems](#known-problems).
- **Destroying a team mate's vehicle yourself does pay,** but it is a team kill.
- **A team kill is punished.** The first time, you are warned and your vehicle is destroyed. The next time, you are
  kicked, unless you are the hosting player.

<details>
<summary>Evidence and details</summary>

- `vehicle::onDestroyed()` pays by the name of the destroyed vehicle [C].
- The 5 credits for a turret are paid in `vehicle::onmessage()`.
- The mine pays in `trigger::onContact()`.
- A kill by a bought AI vehicle, turret or K-SAT also raises the buyer's `%player.extraKills`.
- In team play, both a team mate's vehicle and one's own AI count as a team kill when the player destroys them. The stock
  `antiTeamKill()` gives the warning, the destruction and the kick [S].

</details>

### Buying

Each base has three pairs of target balls: one pair for vehicles, one for turrets, one for items.

1. Scan one ball of a pair to step through its list.
2. Scan the other ball to buy what is selected.

Players who have the HercBoost keymap can do the same [by key](#players).

### AI vehicles

- A bought vehicle joins the buyer's team and guards the buyer.
- The buyer scans it to switch between "guard me" and "guard my nav marker".
- Three free entries of the item list order all of them at once: guard me, guard my nav marker, attack my target.
- At each new drop of the buyer, their AI vehicles are reloaded and guard the buyer's new vehicle.

<details>
<summary>Evidence and details</summary>

- Every bought vehicle flies pilot 28, `Pilot Elite` [C].
- The reload and the new guard order are in `vehicle::onAdd()` [C].

</details>

### Turrets

- A turret is built at the buyer's nav marker. With no marker set, it goes to a random place near the buyer.
- In team play, a turret is refused within 500 m of another team's base marker.
- Spotting a target with LTADs (the laser targeting module) orders the player's turrets to attack it.
- **In team play, spotting a team mate damages the spotter instead.**

<details>
<summary>Evidence and details</summary>

- The random place is up to 200 m east-west and north-south of the buyer [C].
- The spotting rule is in `vehicle::onSpot()`. The damage is `healObject(%spotter, -10000)` [C].

</details>

### Items

A player can carry one item at a time. How an item is used depends on the item:

| Item | How it is used |
|---|---|
| Stun Grenade | scan a player's vehicle that is not your own |
| Ion Cannon, EMP Shockwave | scan a vehicle that is not your own |
| Energy Field, Proximity Mine | shut your vehicle down |
| Stasis Field | either: scan a vehicle that is not your own, or shut down |
| Pads (places that repair or reload) | built at your nav marker when bought |
| K-SAT | strikes at your nav marker about 10 seconds after you buy it |

- A mine arms after 10 seconds.
- Only one K-SAT strike runs at a time, for the whole server.
- A carried item sells back for about half.

### Spawn protection and score

**Spawn protection** is for team play only. For 10 seconds after a drop, every hit is healed and mines do not fire.

**Score.** A kill gives 3 points and a death takes 2. Kills by the player's AI, turrets, mines and K-SAT count too. The
player board also has the columns Credits and AI Count.

<details>
<summary>Evidence and details</summary>

- The points are `$killPoints` and `$deathPoints`, set in `DMstdLib.cs` [S].
- All kills together are counted by `getAllKills()` [C].

</details>

### The v2.0 price list

**Vehicles**

| Price | Vehicle |
|---|---|
| 10 | Seeker |
| 12 | Knight's Talon |
| 13 | Goad, Bolo, Avenger |
| 15 | Knight's Minotaur, Emancipator, Myrmidon, Dreadlock |
| 17 | Pouncer Assault Bike, Shepherd, Knight's Disruptor |
| 18 | Basilisk |
| 20 | Platinum Guard Adjudicator |
| 22 | Apocalypse |
| 23 | Olympian |
| 25 | Platinum Guard Executioner, Gorgon |
| 25 | clone your vehicle, clone your target |

"Clone your target" can be bought by key only. `buyVeh()` refuses it when it is called from a scan.

**Turrets and items**

| Price | Turret | Item |
|---|---|---|
| 5 | | Instant Reload |
| 6 | | teleport to nav marker, Energy Field |
| 7 | | Stun Grenade, Proximity Mine |
| 10 | 2-HATC | Stasis Field |
| 12 | 2-EMP | Ion Cannon |
| 13 | 2-HLAS | EMP Shockwave, Instant Repair/Reload |
| 15 | 2-HBLAS | Reload Pad |
| 18 | | Repair Pad |
| 20 | 2-HBC, 2-BLINK | Repair/Reload Pad, Stealth Mode |
| 22 | 4-ELF | |
| 25 | 2-MFAC, Artillery | |
| 28 | 4-PBW | |
| 50 | | K-SAT |

## The files

The mod's files are not included with this document.

| File | What it is | Where it goes |
|---|---|---|
| `C&D_<Name>.cs` and `C&D_<Name>.mis` | one map: the whole mode, and its objects | `multiplayer\` on the server |
| `Server_C&D_2_Team.cs`, `Server_C&D_4_Team.cs`, `Server_C&D_DeathMatch.cs` | dedicated server files | the game folder |
| `HercBoost_Keymap.cs` (version 2.1) | optional keymap for players | `KeyMaps\` on the player's machine |
| `C&D Revision.txt` | the v2.0 change list | - |

### The versions

**The two versions of a map have the same file names.** Only the `.cs` changed. To tell them apart, look for the
"AI Count" column on the player board, or search the `.cs` file for `AI Count`: it is new in v2.0.

| Version | Maps |
|---|---|
| first, September 2001 | ten maps: Avalanche, BattleField, Circular_Logic, Cold_Titan_Night, Heavens_Peak, Mercury_Rising, Moonstrike, Sahara, State_of_Confusion, Terran_Conquest |
| v2.0, June 2002 | the same ten |
| v2.0, autumn 2002 | KnightFall |
| changed maps by others, to July 2004 | Antipode, Deepest Darkness, Haunts, Into The Light, Microgravity, Starsparkle, The Rift |

<details>
<summary>Evidence and details</summary>

The zip names are those the files are known from:

| Maps | Known from |
|---|---|
| the first version's ten | `mib_mappack6.zip` |
| the same ten, v2.0 | `CandD_Revision.zip`, `MIB_MapPackv6-1.zip` |
| KnightFall | `CandD_KnightFall.zip`, `MIB_MapPackv6-1.zip`, later copies of `CandD_Revision.zip` |
| the seven changed maps | `candd_velax.zip` |

- KnightFall has file dates of September and October 2002. The seven changed maps have file dates to July 2004.
- The ten `.mis` files are the same in both versions.
- `AI Count` stands in the v2.0 scripts of all eleven maps and in none of the first version's ten.
- `C&D_Avalanche.cs`, sha256 of v2.0, the version described here:
  `66bed90be8e6e61e54145c7a66f3072d24016b8523229abb5affbca19048c9d6`
- `C&D_Avalanche.cs`, sha256 of the first version:
  `c414f2a17be920c7d2b95d30a382705a23e037eccc8835984a592ac944c33564`

</details>

### What v2.0 changed

- The player board has the new columns "Score" and "AI Count".
- There is a new item, "Order all of your AI vehicles to attack your target".
- Four items cost less: Stasis, Ion, EMP and Stealth.
- A warning comes 5 minutes before the end, and mines respect spawn protection.
- The stun grenade blinds for longer.
- Spotting a team mate damages the spotter. Before, it sent the turrets at the team mate.
- AI kills pay the buyer only when killer and victim are on different teams: see [Known problems](#known-problems).

<details>
<summary>Evidence and details</summary>

Taken from `C&D Revision.txt` and the two scripts [C]; only the changes that matter to a user are listed.

- Prices: Stasis 12 to 10, Ion 15 to 12, EMP 16 to 13, Stealth 25 to 20.
- AI, turret, mine and K-SAT kills were before only in the player's Kills column. They now count in the team's Score and
  Kills too.
- Spawn protection works by a flag instead of forty timed heals.
- `setCredits()` is new.

</details>

### The seven changed maps

These are the maps of `candd_velax.zip`. Their shop lists and prices differ from map to map. Some of what they add:

- **Neutral defenders** that a player can take over by buying an item.
- **A ball that gives credits to every player** when someone scans it.
- **Forward bases** bought as one item.
- **Named allies** that each player can buy once. In Microgravity each of the nine has skills of its own: when an
  enemy hits it, it may heal itself, hurt the attacker, call its buyer's whole group to attack, or jump away.

<details>
<summary>Evidence and details</summary>

- All seven keep the `AUTHOR` line of the map they were copied from.
- Five (Antipode, Deepest Darkness, Haunts, Starsparkle, The Rift) say in their welcome line that the version "was
  created by :e: [TA] Ghost Velax @". Into The Light and Microgravity say "created by the Tarazedi Alliance Mapper's
  Craft".
- Neutral defenders: the item is "Nexus Hack" (Antipode, Deepest Darkness, The Rift) or "Virus Transmission"
  (Starsparkle). A counter makes them neutral again every 100 seconds.
- The ball gives 5 credits to every player and 10 more to the player who scanned it. It damages that player's vehicle and
  moves elsewhere. It is `frosty::structure::onscan()`, in the same four maps and Haunts.
- Forward bases: Antipode, Deepest Darkness, Starsparkle.
- Named allies: a player can buy each once, until they pay 100 for "Resurrect the Ghosts" (Into The Light) or
  "Resurrect AI." (Microgravity).
- The skills of the allies in `C&D Microgravity.cs`: each ally has a script class, `titan1` to `titan9`, with a
  `vehicle::onattacked()` that calls up to four functions. A hit by the ally's own team does nothing.

  | Function | What it does | Allies |
  |---|---|---|
  | `feedback()` | damages the attacker by 10 to 100, heals the ally by 10 to 200 | 1 to 4 |
  | `luck()` | heals the ally by 10 to 200 | 1, 3, 5, 6, 9 |
  | `criticalTargeting()` | sends the buyer's whole group at the attacker, at most once in 10, 20, 30 or 60 s | 1, 2, 5, 8 |
  | `ghosting()` | takes the ally off the radar, moves it up to 1000 m each way and sends it at the attacker | 1, 6, 7 |

  Allies 6 and 7 jump at most once in 4 or 5 s; ally 1 has no limit. Nothing in the script makes an ally visible to
  radar again.
- Into The Light and Microgravity start with 40 credits and set team play only. In Into The Light the credits are called
  "scarps" and the setting is `$initScarps`.

</details>

## Installing and running

### Server

1. Copy each map's `.cs` and `.mis` into the server's `multiplayer\` folder.
2. To host from the game, choose the map on the Create Game screen. For a dedicated server, see below.

The maps use only libraries and terrain that come with the game. **Two maps, Sahara and KnightFall, use campaign
terrain.** The readme of map pack 6 has an answer for such maps: the pack's `Repath.cs`. Put it into the Starsiege
folder, beside `Starsiege.exe`. Then nobody has to copy the terrain files.

<details>
<summary>Evidence and details</summary>

- Terrain of the game's own: `C&D_Avalanche.mis` names `DM_Avalanche.ted.vol`.
- Of the eleven v2.0 maps two name campaign terrain: `C&D_Sahara.mis` (`\CE3.ted.vol`) and `C&D_KnightFall.mis`
  (`\CD4.ted.vol`).
- Many maps of map pack 6 use campaign terrain.
- **Where `Repath.cs` goes:** the readme says "in the multiplayer folder along with all the maps". But stock
  `console.cs` runs `repath` before `multiplayer` is on the search path, and the game looks for it first in the game
  folder and `scripts\` [S, E; read, not run]. Slade's campaign packs put the same kind of file into the Starsiege
  folder [C].

</details>

### Dedicated server

A dedicated server is one started on its own, with nobody playing on it. Three complete server files come with the maps.
Pick one:

| File | Teams |
|---|---|
| `Server_C&D_2_Team.cs` | Red and Blue |
| `Server_C&D_4_Team.cs` | Red, Blue, Yellow and Purple |
| `Server_C&D_DeathMatch.cs` | none |

- **You may have to set the server's name.** The files open with `exec(serverLocation);` and use `$Location` in the name.
  If you do not have that file, set `$server::Hostname` yourself.
- **KnightFall is in none of the three map cycles.** The cycle is the list of maps that the server plays in turn.
- **`C&D_BattleField` has only two bases,** so only the 2-team file lists it.

How a dedicated server is started: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

<details>
<summary>Evidence and details</summary>

- All three set 12 players, 40 minutes, no kill limit, the vehicles of `defaultVehicles.cs`, all components and weapons,
  and a map cycle [C].
- The 2-team and 4-team files set `$server::TeamPlay = true`; the deathmatch file sets `$server::TeamPlay = false`.

</details>

### Players

Players need no keymap. The readme of map pack 6 says: "Players DO NOT NEED any keymaps to play this game".

A keymap lets a player buy by key instead of by scanning:

1. Move `HercBoost_Keymap.cs` to the `KeyMaps` folder of the game.
2. Select it in the F11 options menu.

| Key | Does in C&D |
|---|---|
| Ctrl+S | next category: vehicles, turrets, items |
| Ctrl+D | next entry |
| Ctrl+A | previous entry |
| Ctrl+W | buy the selected entry |

<details>
<summary>Evidence and details</summary>

The readme is `MIB_MapPack6_Readme.rtf`. What each key sends to the server [C]:

| Key | Sends |
|---|---|
| Ctrl+S | `boostswitch` |
| Ctrl+D | `hoverswitch` |
| Ctrl+A | `cancelswitch` |
| Ctrl+W | `forwardswitch` |

Letting go of Ctrl+W also sends `cancelswitch`. The script skips that one through `%player.delay`. A keymap of your own
that sends `forwardswitch` without a `cancelswitch` after it loses its next "previous entry".

</details>

### The C&D Menu

The C&D Menu by PlagueDog (`cdmenu_remaster_2013.zip`) is a buying window that runs on the player's machine. **The
C&D maps listed here do not have the server functions that it calls,** and no known server script has them.

<details>
<summary>Evidence and details</summary>

- "Created By: PlagueDog" stands in its `CDInterface.cs`.
- It calls `RemoteEval(2048, "buy"@%type, %item)` and `GetCDInfo` on the server. None of the maps defines a
  `remoteBuy...` or `remoteGetCDInfo` function.
- The zip's own server file, `defaultCDmenu.cs`, holds only the menu's texts, prices and buttons. It has entries these
  maps do not have: a Draco Bomber, a Jetpack.

</details>

### For the host

Two functions change the credits of every player:

| Call | Does | With no amount given |
|---|---|---|
| `freeCredits(amount)` | adds credits | 50 |
| `setCredits(amount)` | sets them | 30 |

Type this in the console, the game's command line. It opens with `~` once it is enabled: see "Testing" in
[`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). The script itself gives this form:

```
focusserver();freeCredits(50);focusclient();
```

## Making a map for it

There is no mode library to exec, so you start from a copy. The v2.0 scripts of all eleven maps are the same except for
the lines in [the table below](#what-belongs-to-the-map-change-it), so any one of them can be the start.

1. Copy a v2.0 `.cs` and give it your map's name.
2. Give the `.mis` the same name. The game builds both file names from the mission's name.
3. Change the lines that belong to the map (the same table) and leave the rest.
4. Give your `.mis` [the objects the script looks up](#what-the-mis-must-hold).

The map script generator, `tools/cs_gen.py`, cannot make a map script of this mode for you.

<details>
<summary>Evidence and details</summary>

- The stock `loadMission()` builds the names of the `.cs` and the `.mis` from the mission's [S].

</details>

### What belongs to the map (change it)

"Top level" means outside every function.

| Line | Where | Notes |
|---|---|---|
| `// FILENAME:` and `$missionName` | top of the file | the map's own name |
| `$server::HudMapViewOffsetX`, `...Y` | top level | the middle of the map view |
| the team switches | `setDefaultMissionOptions()` | which teams and modes the map allows |
| the ambient sound call | first line of `onMissionStart()` | `iceSounds();`, `titanSounds();` (stock's plays nothing), `desertSounds();` ... |
| the map's name in the `setGameInfo()` text | `onMissionLoad()` | the info tab |

**On a dedicated server, the team switches come from the server file,** not from the map.

The head of `C&D_Moonstrike.cs` (Gen. Raven [M.I.B.]), after its comment lines and `$stealthDetect`:

```
$missionName = "C&D_Moonstrike";

//Moonstrike map offsets
$server::HudMapViewOffsetX = -1400;
$server::HudMapViewOffsetY = 2400;

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
```

**Keep the two `exec()` lines above every function.** The map's callbacks replace those of the libraries only because
they are defined later.

<details>
<summary>Evidence and details</summary>

- Map view: Mercury_Rising, Moonstrike and Sahara set the offsets. The first Heavens_Peak did (-1500, 2500) and its v2.0
  does not. The stock `loadMission()` sets both to 0 before the map script runs [S].
- Team switches: BattleField allows no deathmatch, no Yellow and no Purple.
- The ambient sound functions are in `missionStdLib.cs` [S].
- The `cdAudioCycle()` line above the `setGameInfo()` text sets the music. It is the same in all eleven maps.

</details>

### What is the mode (leave it, or change it on purpose)

Everything else in the file is the mode. This is how to change the shop.

**A price is written in several places, and they must agree.** There is no single price table. The Seeker, in
`C&D_Avalanche.cs` (Gen. Raven [M.I.B.]), costs 10. This line shows the price to the player. It stands once in
`toggleVeh()` and once in `reverseVeh()`:

```
      say(%player,%player,"<f1>Current Selection: Seeker (10 credits)");
```

This part of `buyVeh()` takes the credits and makes the vehicle:

```
   else if(%player.veh=="Seek")
   {
      if(hasMoney(10,%player)==true)
      {
         %veh = newObject("Veh", "Herc", 20);
      }
   }
```

To change a shop entry:

1. Change the text in `toggleVeh()` and in `reverseVeh()`.
2. Change the price in `buyVeh()`: the first value of `hasMoney()`.
3. To sell another vehicle, change the object in `buyVeh()` too.
4. For a turret, do the same in `toggleTurret()`, `reverseTurret()` and `buyTurret()`.
5. For an item, do the same in `toggleItem()`, `reverseItem()` and `buyItem()`.
6. For a carried item, look at `sellItem()` too: it holds the resale value.

**When you add a vehicle or turret, keep the lines with `setHercOwner()` and `setTurretOwner()`.** The script does not say
why they are there.

<details>
<summary>Evidence and details</summary>

- The script calls the two functions after every sale of a vehicle or turret, and at every drop. It does so for the
  buyer's vehicle and the buyer's two groups [C].

</details>

### What the `.mis` must hold

The script looks up its objects by name. Two words first: a **trigger** is an area on the map that runs a function when a
vehicle is in it. A **script class** is a name given to an object in its map, so that it gets a callback of its own.

The short way:

1. Copy these from an existing C&D map: the groups `OrigTurrets`, `ItemGroup` and `ScanBalls`, and the trigger
   `deployItem`.
2. Move the scan balls to your new bases. They are the target balls that players scan to buy.
3. Add what that copy does not bring: the base markers and the drop points.

| Object, under `MissionGroup` | Purpose in the script |
|---|---|
| `OrigTurrets\tur0` to `tur9` | the originals that are copied for each turret sale |
| `ItemGroup\Zen`, `HealTrig`, `Ammo` | the originals of the three pad triggers |
| `ItemGroup\PROX` | the mine's trigger |
| `ItemGroup\mine`, `Field`, `Wave`, `Stasis`, `ksatBeam` | the shapes of the items |
| `deployItem` | a trigger that covers the whole map |
| `YellowBase\navYellow`, `BlueBase\navBlue`, `RedBase\navRed`, `PurpleBase\navPurple` | the middle of each base, for the 500 m turret rule |
| the scan balls, any name | the shop |
| `DropPointGroup1` to `DropPointGroup4` | drop points of Yellow, Blue, Red, Purple |
| `DropPointGroup` | drop points for deathmatch |

- **A two-team map still needs all four base markers.** `C&D_BattleField` puts the two unused ones far away.
- **Names matter, not only classes.** The scripts recognise a turret by the first three letters of its object name,
  `tur`. They recognise a mine or pad by `PROX`, `Ammo`, `HealTrig`, `Zen`.

General map rules (names, paths, terrain volumes): [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). To check a script against its `.mis`, run
`cs_lint.py --mis`.

<details>
<summary>Evidence and details</summary>

Read from the map files of all eleven v2.0 maps; the names are those the script asks for [C].

| Object | Class |
|---|---|
| `tur0` to `tur9` | Turret |
| `Zen`, `HealTrig`, `Ammo` | SimTrigger, box -20 to 20 |
| `PROX` | SimTrigger, box -15 to 15, "Is Sphere" on. It ends at the box, so it reaches 15 meters each way, plus the vehicle's size [E, 1.004] |
| `mine`, `Field`, `Wave`, `Stasis`, `ksatBeam` | StaticShape |
| `deployItem` | SimTrigger, script class `deployItem`, box -12500 to 12500 |
| the four base markers | ESNavMarker (the two unused ones of BattleField: SimMarker) |
| the scan balls | StaticShape (`xobstacle.dts`), with the script classes below |
| the drop point groups | ESDropPointGroup |

- The ten turrets, in this order: HATC, EMP, HLAS, HBLAS, HBC, BLINK, ELF, MFAC, artillery ("NIKE"), PBW. The turret type
  is set in the `.mis`; the script holds only the label.
- `ksatBeam` itself is moved, not copied. The other item shapes are originals for copies.
- The originals stand far outside the play area (Avalanche: x and y near -11,900 and 12,000).
- Script classes of the scan balls: `vehicles` + `buyveh`, `turrets` + `buyturret`, `items` + `buyitem`. There is one of
  each at every base and one more set elsewhere. BattleField has two bases and four sets.
- `DropPointGroup` is not in BattleField (team play only) and KnightFall.
- `C&D_BattleField.cs`, first version: "Still need yellow & purple navs for the turret distance checks". Its `.mis` puts
  those two near -11,960, 12,166.

</details>

## Settings

**Change these in the map script, not in the server file.** When the map loads, it overwrites a value set in the server
file. Of this table, only `$server::TimeLimit` belongs in the server file.

| Global | Default | Meaning |
|---|---|---|
| `$initCredits` | 30 | credits at the start of each map |
| `$antiSpawnKill` | true | 10 seconds of protection after a drop, in team play |
| `$antiSpawnKillProx` | true | the same for mines; needs `$antiSpawnKill`, and turns it on |
| `$stealthDetect` | true | announces players whose name begins with "/" when they join or leave |
| `$server::TimeLimit` | (server file) | above 5, the 5-minute warning is scheduled |
| `$killPoints`, `$deathPoints` | 3, 2 | points won for a kill and lost for a death |

For example, find this line near the top of `C&D_Avalanche.cs` and change the 30:

```
$initCredits = 30; //Amount of credits each player starts with
```

`$killPoints` and `$deathPoints` come from `DMstdLib.cs`. To change them, set them after the line that execs it.

<details>
<summary>Evidence and details</summary>

- Except for `$server::TimeLimit`, all are set at the top level of the map script or of the library it execs [C; S for
  `DMstdLib.cs`].
- `Pilot Elite` (id 28) is the pilot of every bought vehicle.
- Prices, the 500 m distance, the 200 m placing range, the 250 m EMP range and the 10 s and 60 s times are plain numbers
  inside the functions.

</details>

## How it hooks into the game

The map script defines its own callbacks after its `exec()` lines. So its versions are in effect, not those of the stock
libraries.

**To add something to a map, add it inside the function that is already there.** If you write a second definition further
down, it replaces the whole function. The credits, the marks that say who bought what, or the clean-up then go with it.

This is one of the map's callbacks, whole, from `C&D_Avalanche.cs` (Gen. Raven [M.I.B.]). A line of your own would go
before the last `}`:

```
function structure::ondestroyed(%destroyed,%destroyer)
{
   if(getObjectName(%destroyed)=="Field")
   {
      schedule("deleteObject("@%destroyed@");",1);
   }
}
```

**For triggers of your own,** give them a script class with its own handler, as `deployItem` does. The plain `trigger::`
handlers know only the mine and pad names above.

### The functions it defines

| Kind | Names |
|---|---|
| mission | `setDefaultMissionOptions()`, `onMissionLoad()`, `onMissionStart()`, `onMissionEnd()`, `initScoreBoard()` |
| players | `player::onAdd()`, `player::onRemove()` |
| vehicles | `vehicle::onAdd()`, `onDestroyed()`, `onAttacked()`, `onScan()`, `onSpot()`, `onArrived()`, `onMessage()` |
| structures | `structure::onDestroyed()` |
| scan balls | `structure::onScan()` with a script class in front: `vehicles::`, `buyveh::`, `turrets::`, `buyturret::`, `items::`, `buyitem::` |
| triggers | `trigger::onEnter()`, `onContact()`, `onLeave()`; for the script class, `deployItem::trigger::onContact()` |
| score | `getPlayerScore()`, `getTeamScore()` |
| remote (keys) | `remoteBoostSwitch()`, `remoteHoverSwitch()`, `remoteCancelSwitch()`, `remoteForwardSwitch()` |

Functions that your own lines in a map can call:

| Function | Does |
|---|---|
| `hasMoney(cost, player)` | takes the credits and returns true, or tells the player and returns false |
| `copyObject(object, name)` | makes a copy of an object |
| `freeCredits(amount)` | adds credits for every player |
| `setCredits(amount)` | sets the credits of every player |

### What it stores on a player

The player's state is kept in dot-operator variables on the player ID. One of them is `%player.credits`.
On a bought vehicle or turret, `.owner` is the buyer's player ID.

<details>
<summary>Evidence and details</summary>

- All of them on the player ID: `.credits`, `.extraKills`, `.aicount`, `.group`, `.turgroup`, `.veh`, `.turret`, `.item`,
  `.category`, `.hasItem`, `.currentitem`, `.invincible` [C].
- The stock libraries whose callbacks are replaced: `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs` [S].
- `onMissionEnd()` drops all pending `schedule()` calls (`flushConsoleScheduler()`) and deletes each player's group.
- Stock parts still used [S]: `setRules()` (its text is replaced by the map's `setGameInfo()`), `randomTransport()`,
  `antiTeamKill()`, `Zen::onEnter()` and `Zen::work()` for the pads.

</details>

## Techniques worth knowing

These are for your own scripts too. The code is from `C&D_Avalanche.cs` (Gen. Raven [M.I.B.]).

**1. Copies of an object placed in the editor.** `copyObject()` saves the object to a file and loads it again. So a
trigger or turret keeps what the editor gave it:

```
   storeObject(%object, "copyObject.tmp");
   if(%name=="")
   {
      %copy = loadObject(getObjectName(%object), "copyObject.tmp");
   }
```

**2. A group per player.** `player::onAdd()` makes a group for everything a player buys, and a second group inside it for
turrets:

```
   %player.group = newObject("group"@%player, simGroup);
   addToSet("Missiongroup", %player.group);
   %player.turgroup = newObject("GroupOfTurrets", simGroup);
   addToSet(%player.group, %player.turgroup);
```

One `order()` on the group reaches all of it. One `deleteObject()` in `player::onRemove()` clears it.

**3. The buyer written on the bought object.** The script sets `%veh.owner = %player;` when a vehicle is bought. When the
destroyer is no player, `vehicle::onDestroyed()` finds from it whom to pay:

```
      %owner = %destroyer.owner;
      %owner.extraKills++;
```

**4. Shutting down as a "use" key.** Players need no key bind to use a carried item. `deployItem` is one trigger as large
as the map, and its `onContact` handler runs for the vehicles inside. It tests `isshutdown(%vehicleId)`, and uses the
item once per shutdown (`%player.justlaid`).

**5. One function for two inputs.** The scan handler `buyveh::structure::onscan()` and the key handler
`remoteForwardSwitch()` both only find the player and call `buyVeh()`. A third way to buy would be a third short caller.
The scan handler, whole:

```
function buyveh::structure::onscan(%scanned,%scanner)
{
   %player = playermanager::vehicleIdtoPlayerNum(%scanner);   
   buyVeh(%player, "Scan");
}
```

## Known problems

The first two are stated by the author. The others are visible in the code.

### Stated by the author

- **Spawn protection can end early.** This happens when a player drops again within 10 seconds of the last drop.
- **Error messages every 5 minutes are normal,** the script says. The console prints "NOTE: This is normal.
  Ignore the error messages."

<details>
<summary>Evidence and details</summary>

- The author's words, at `resetInvincible()`: "this will work correctly unless a player respawns within 10 secs of
  spawning". The reset scheduled by the earlier life ends the protection of the new one early.
- The console line is printed at each run of `cleanUpDeadTurrets()`.

</details>

### One map is broken: Into The Light

**`C&D Into The Light.cs` has one `}` too many, and the game drops the last part of the file.** Lost are `buyItem()`,
the pads and mines, the map's scoreboard and `onMissionEnd()`. To mend it, remove line 1311, a `}` in `buyTurret()`.

<details>
<summary>Evidence and details</summary>

The function closes at line 1312, and the leftover brace at line 1387 is a syntax error, which drops
the rest of the file. Removing line 1311 closes the
function where it was meant to.

</details>

### Credits that are not paid, or paid wrongly

- **AI kills in deathmatch.** The buyer gets nothing when their AI and its victim have the same team colour.
- **Turrets destroyed by AI.** A turret destroyed by a player's AI vehicle or turret pays nobody.
- **A team mate's turret pays.** Only the buyer is compared, not the team.
- **The credits go first.** No buy function tests that the player has a living vehicle, although a keymap can call them at
  any time.

<details>
<summary>Evidence and details</summary>

- In v2.0 a buyer is paid for a kill by the bought AI only if `getTeam(%destroyer)!=getTeam(%destroyed)`. The test does
  not ask for team play.
- Turret kills are paid in `vehicle::onMessage()`, on `TargetDestroyed`. An AI has player ID 0, so nobody is paid. Only
  `.owner` is compared, so a team mate's turret pays.

</details>

### Items and clean-up

- **Items ignore teams.** A stun grenade, ion cannon, stasis field or EMP works on any scanned vehicle that is not the
  player's own, a team mate's included.
- **The ion cannon's hit sound** is called with an empty player.
- **Fixed number ranges.** The EMP and the turret clean-up look only at some object ids, and the group clean-up only at
  some player IDs.
- **Bought vehicles may be missed.** The script compares names in a way that may leave out vehicles from the shop. Whether
  it does is not known. If so, the EMP misses them, and they stay on the old team when their buyer changes team.
- **A teleporter that does nothing.** In Antipode, Deepest Darkness and Starsparkle, the buyer of a forward base can scan
  its teleporter. With a nav marker set it works. With none set, the script moves an empty name and not the scanner.
- **The neutral defenders pay nothing.** Whoever destroys one gets no credits. No death message or log line is written
  either.
- **Pad clean-up left out.** When a player leaves the server, stock code frees the pad they stood on. The C&D version does
  not have that code.

<details>
<summary>Evidence and details</summary>

- The items are used in `vehicle::onScan()`.
- The sound is scheduled as `"playSound(%player2, \"explo3.wav\", IDPRF_2D);"`. `%player2` is empty when the text runs. The
  value has to be joined in with `@`, as the other lines do.
- The EMP and `cleanUpDeadTurrets()` look at object ids 8000 to 9999 only, and the group clean-up at player IDs 2049 to
  2099.
- Shop vehicles are named `"Veh"` and clones `"veh"`, but `vehicle::onAdd()` and the EMP compare with `"veh"`, and text is
  compared by case. Whether shop vehicles pass that test is not known.
- The teleporter is `Kinetron::structure::onscan(%this,%scanner)`. Its line for no marker calls `setposition(%object, ...)`,
  and `%object` is a name from the trigger handler above it, never set here. It should be `%scanner`.
- The defenders have the class `glitchdogpile` (Antipode, Deepest Darkness, Starsparkle, The Rift). Its own
  `vehicle::ondestroyed(%v)` runs in place of the general one and only loads the next defender. In Starsparkle the
  general work is a function of its own, `dovehicleondestroyed(%v, %w)`: called from the class handler, it would pay.
- Stock `player::onRemove()` frees the pad, and `multiplayerStdLib.cs` says "any script that overrides this function should
  specifically include this code" [S]. The C&D version does not, and its `trigger::onLeave()` does not call the stock
  `Zen::onLeave()`.

</details>

### On the next map, and in deathmatch

- **The shop keys still answer after a C&D map,** on a map that does not define its own. To stop that, a map can define
  the four `remote...` functions as empty ones.
- **Deathmatch without its own drop points.** KnightFall and the seven changed maps have no plain `DropPointGroup`, the
  group deathmatch uses. As read in the game's code, the game then takes every drop point of the map.
- **`Pilot Elite`, the pilot of every bought vehicle, sets nine of the ten numbers of a pilot.** `orderFreq` is
  missing: see [`AI_PILOTS.md`](../AI_PILOTS.md).
- **`C&D Starsparkle.cs` calls `venusPlanetSounds()`,** which no known file defines. The stock function is
  `venusSounds()`.

<details>
<summary>Evidence and details</summary>

- The stock `loadMission()` deletes the `vehicle::`, `structure::`, `turret::` and `trigger::` handlers but not the
  `remote...` functions [S]. `C&D Into The Light.cs` and `C&D Microgravity.cs` define all four as empty functions.
- No plain `DropPointGroup`: `C&D_KnightFall.mis` and the maps of `candd_velax.zip`. Taking every drop point: [E, 1.004].
- The scripts of KnightFall, Antipode, Deepest Darkness, Haunts, Starsparkle and The Rift allow deathmatch.

</details>

## Credits and sources

| Who | What |
|---|---|
| Gen. Raven [M.I.B.] | the mode and the eleven `C&D_` maps, both versions |
| :e: [TA] Ghost Velax @ and the Tarazedi Alliance Mapper's Craft | the seven maps of `candd_velax.zip` |
| Com. Sentinal [M.I.B.] | `BoostStdLib.cs` 2.1, the library that `HercBoost_Keymap.cs` was made for |
| PlagueDog | `CDInterface.cs` of the C&D Menu |

`HercBoost_Keymap.cs` and the three server files name no author.

<details>
<summary>Evidence and details</summary>

- Gen. Raven's maps are in `mib_mappack6.zip`, `CandD_Revision.zip`, `CandD_KnightFall.zip` and `MIB_MapPackv6-1.zip`. The
  server files are in the same zips.
- `HercBoost_Keymap.cs` is in `mib_mappack6.zip`.
- Documents: `C&D Revision.txt`, `MIB_MapPack6_Readme.rtf`, `HercBoostv21_Readme.txt`.
- Stock scripts [S]: `stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`.

</details>

## How we know

| Tag | Meaning |
|---|---|
| [C] | read in the community's files: the mod's scripts, maps and documents |
| [S] | read in the stock scripts |
| [E, 1.004] | read in the game's own code, version 1.004 |

What has no tag of its own is [C]. Nothing on this page is a report of play.
