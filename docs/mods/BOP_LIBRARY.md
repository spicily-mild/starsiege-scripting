# BoP Standard Library and BoP Map Pack

The BoP Standard Library is a script for running a Starsiege server, made by ~BoP~Crow. Admins can kick, ban and end
the map with a key. It also keeps a ban list and a log, shows more when you scan a vehicle, and has teleporters for map
makers.

It came with the **BoP Map Pack**: eight maps, and new scripts for the 16 deathmatch maps of the game. "BoP" is the
squad Birds of Prey. The library works only on maps that load it. It is not a game mode: the maps play as deathmatch or
team deathmatch.

This page describes library version **3.0.1**, of June 2001. It was written from the scripts and the readmes. Nothing
on it was checked in a running game.

**Two features do not do what the readmes say:** banning by name, and limiting who may use the scanner. Both can be
repaired by changing a line or two. See [Known problems](#known-problems) before you open a server.

## Before you start

- It needs version 1.003 of the game or later.
- Only the server installs it. Players install nothing; admins add a few keys to their own game.

**Words used on this page**

| Word | Meaning |
|---|---|
| dedicated server | a server started on its own, with no player at it |
| hosted game | a game started from the Create Game screen |
| admin | a player who has logged in to the server with a password |
| console | shows the game's messages and takes commands |
| IP address | the number of a player's internet connection, such as `192.168.1.1` |
| library | a script that many maps load, such as `DMstdLib.cs` for deathmatch |
| `exec()` | loads a script file |
| callback | a function that the game calls for you, as `player::onAdd()` when a player joins |
| global | a variable that starts with `$`. Every script can see it |
| trigger | an area in a map that notices who enters it |
| stock | as it came with the game |
| DM, TDM | deathmatch, team deathmatch |

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Admins and their keys](#admins-and-their-keys)
5. [The ban list](#the-ban-list)
6. [Settings](#settings)
7. [Personal data](#personal-data)
8. [The maps](#the-maps)
9. [Making a map for it](#making-a-map-for-it)
10. [How it hooks into the game](#how-it-hooks-into-the-game)
11. [The separate scanner, scan.cs](#the-separate-scanner-scancs)
12. [A technique worth knowing](#a-technique-worth-knowing)
13. [Known problems](#known-problems)
14. [Credits and sources](#credits-and-sources)
15. [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

**When a player joins,** the script compares them with the ban list. A match is kicked after one second. Everyone else
is let in, and sees a welcome box unless they belong to the server's own squad.

**When the map starts,** which is when the first player drops in, three things happen:

- The script picks three music tracks of the game CD at random and names them in chat.
- After 4 seconds it says the time of day in chat, and again every 5 minutes.
- It notes the start time. On a dedicated server with a time limit, players see a "Time Left" clock.

**When a player scans a vehicle,** they get a report in chat:

- the name and the vehicle type
- all components and weapons
- for a player: kills and deaths
- for a player, as shipped: **their IP address**

**When a vehicle is destroyed,** the stock rules stay. The death message appears. In team play, killing a teammate
destroys the killer's vehicle and warns them; the second time they are kicked. The host is never kicked for it.

**The scoreboard and the points** are those of stock deathmatch: 3 for a kill, 2 lost for a death.

**The Info tab** gets a new text: the rules, some requests for fair play, and the versions of the map and the library.

<details>
<summary>Evidence and details</summary>

- All from `BoPstdlib.cs` [C]: `player::onAdd()` line 89, `BAN::banned()` 440, `onMissionStart()` 59, `CD::play()` 928,
  `TIME::display()` 878, `vehicle::onAdd()` 147, `vehicle::onDestroyed()` 167, `SCAN::scan()` 593, `GAMERULES::set()`
  970.
- The points, the scoreboard and the team-kill penalty (`antiTeamKill()`) are stock [S].
- `cdAudioCycle()` plays CD music on the machine that calls it, says [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). Whether players of a
  dedicated server hear the tracks that the chat line names was not checked.

</details>

## The files

All of them come in `bopmaps.zip`. They are not included with this page.

| File | What it is | Where it goes |
|---|---|---|
| `BoPstdlib.cs` | the library | `multiplayer\` |
| `BoP_Config.cs` | the settings | the game folder |
| `BoP_Admins.cs` | admin names and passwords | the game folder |
| `BoP_Banned.cs` | the ban list | the game folder |
| `BoP_ServerLog.txt` | the log, empty as shipped | the game folder |
| `Server_BoP.cs` | a ready server file | the game folder |
| eight `BoP_*.cs` with their `.mis` | the maps | `multiplayer\` |
| 16 `DM_*.cs` | stock maps' scripts, changed to load the library | `multiplayer\`, over the stock files |
| `append-to-quickchat.cs` | the admin's keys | lines to copy into `scripts\quickchat.cs` |
| six `.txt` files | README, INSTALL, CONFIG, ADMIN, BANNING, BINDINGS | for reading |

`INSTALL.txt` has two slips. It says `BoP_Admin.cs` where the file is `BoP_Admins.cs`, and it lists only five of the
eight maps. Copy the other three too: `BoP_BattleChamber`, `BoP_Halls_of_Annihilation` and `BoP_HippoDrome`.

<details>
<summary>Evidence and details</summary>

The library says 3.0.1 in `$LIB::libVersion`; the readme calls the map pack 3.0. The library's own time stamp is
2001-06-18. The same files are in `BoPMaps-3.0.1.zip` and `sshmaps.zip`. `INSTALL.txt` speaks of versions before 3.0.0;
no copy of one is known.

To see whether you have the same library, compare its sha256 checksum:

```
75090f18cf37d0a9e96aade432e47a330bdf1b07cdd98cbedf4a59d0f6f0bc76  BoPstdlib.cs
```

</details>

## Installing and running

1. **Back up the 16 stock `DM_*.cs` files** in `multiplayer\`. The pack replaces them. To use only the BoP maps, leave
   the pack's `DM_*.cs` files out.
2. Delete every older `BoPstdlib.cs` in the game folder and its subfolders. `INSTALL.txt` warns: "If you do not remove
   old versions YOU WILL HAVE PROBLEMS!"
3. Copy the files to the places in the table above.
4. **Open `BoP_Admins.cs` and replace the two example admins** with your own. Their passwords are printed in the
   readme, so anyone may know them.
5. Open `BoP_Config.cs`. Set `$CONF::matchEmail` to a contact of your own, and `$CONF::scanShowNetAddr` to `false`. The
   others are under [Settings](#settings).
6. Make the two repairs in [Known problems](#known-problems), if you want name bans or a limited scanner.
7. Look through `Server_BoP.cs`: server name, password, time limit and map list.
8. Start the server with that file:

   ```
   Starsiege.exe -s Server_BoP.cs
   ```

More on running one: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "Start a dedicated server". You can also host a BoP map from the
Create Game screen. As the host you are an admin at once, without a password.

**Do players need the map files?** No. The maps stand on terrains that ship with the game, so only the server needs
them.

### What `Server_BoP.cs` sets

- a team game, Red against Blue, for 12 players, with 60 minutes a map
- no missiles, no mines, no Radiation Gun, no SMART Gun, no Disruptor weapon, no ElectroHull
- 20 maps in turn, beginning with `DM_City_on_the_Edge`

Four of the BoP maps are not in the turn: Acrophobia, Riverbed Standoff, Halls of Annihilation and HippoDrome. Add a
`$MissionCycling::Stage20` line and so on for them.

<details>
<summary>Evidence and details</summary>

- Steps 1 to 3 are from `INSTALL.txt` [C]. Step 4 follows `ADMIN.txt`; steps 5 to 7 come from reading the files.
- **Why 1.003.** The library calls `convertSpaces()` for each join and scan. Retail 1.000 does not have that command
  [E].
- **The terrains** are `cd1.ted.vol`, and `CD4.ted.vol` for Riverbed Standoff, both from the folder
  `campaign\Cybrid (Advanced)`: the shipped `.mis` files name them.

</details>

## Admins and their keys

An admin needs two things: an entry on the server, and the keys in their own game.

**On the server,** `BoP_Admins.cs` holds two lines for each admin. The example from `ADMIN.txt`:

```
$Admins::name[0] = "John";
$Admins::password[0] = "babtist";

$Admins::name[1] = "Thomas";
$Admins::password[1] = "doubt";
```

- Number the entries 0, 1, 2 and so on. The script stops reading at the first missing number.
- The name must be the player's name exactly.
- A password cannot contain a `"`.
- The file is read at each login, so a new admin needs no restart.

**In the admin's own game:**

1. Open `append-to-quickchat.cs` and replace `YOURPASSWORD` with the password.
2. Copy its `bind` lines into `scripts\quickchat.cs`.
3. Restart the game, join, and press Ctrl+L. This logs you in until you leave the server.

| Key | Command sent | What it does |
|---|---|---|
| Ctrl+L | `login` | logs you in with your name and password |
| Ctrl+K | `kick` | kicks the player you have targeted. They may come back |
| Ctrl+B | `ban` | puts the targeted player on the ban list and kicks them |
| Ctrl+E | `endMission` | ends the map after 5 seconds; dedicated servers only |
| Ctrl+M | `cycleCD` | picks new music tracks |
| Ctrl+S | `toggleScanAuth` | switches the scanner limit on or off, until the next map |

- **To kick or ban you need a vehicle** and a target. Other admins cannot be kicked or banned.
- **Some keys are taken.** The game uses Ctrl+B for the turbo boost and Ctrl+S for the shield capacitor. Ctrl+E may
  also be taken. Change the letter in the `bind` line if you need both.
- **A kick, a ban and an ended map are announced to everyone.** Logins and refused attempts are shown to admins only.

<details>
<summary>Evidence and details</summary>

- `ADMIN.txt`, `BINDINGS.txt` and `append-to-quickchat.cs` [C]; in `BoPstdlib.cs` lines 231-354 and `ADM::auth()` 359.
- **The taken keys:** Ctrl+B and Ctrl+S are in the stock key map [S]. The game writes a camera action of its own on
  Ctrl+E [E]. Which of the two wins was not checked.
- The login lasts across a map change, since `%player.isAdmin` is set only when the player joins, logs in or leaves.

</details>

## The ban list

**Ban by address. The name entries do nothing** until you [repair one word](#banning-by-name-does-not-work).

`BoP_Banned.cs` holds one line for each entry. To add an address by hand:

1. Open the file. Its first line is an example that is switched off with `//`.
2. Write your first address **with the number 0**:

   ```
   $Banned::addr0 = "IP:10.0.0.1";
   ```

3. Number the next ones 1, 2 and so on, with no gap. Everything after a gap is ignored.

- **`IP:` at the start is required.**
- **A part of an address bans everyone whose address begins so.** `"IP:24."` bans all addresses that begin with `24.`,
  says `BANNING.txt`. In the same way, `"IP:10.0.0.1"` also bans `10.0.0.12`.
- **The list is read each time somebody joins,** so a change needs no restart. It does not touch players who are
  already in the game.
- **Ctrl+B writes the list for you.** It adds the player's address and their name, each at the first free number.
- **To unban,** delete the player's lines and close the gap in the numbers.
- **The host of a hosted game is never banned.**

`BANNING.txt` shows the first line as active and continues with `addr1`. In the shipped file that line is switched off,
so an `addr1` alone is ignored.

<details>
<summary>Evidence and details</summary>

- `BANNING.txt` and `BoPstdlib.cs` lines 433-522 [C].
- The script cuts the last 5 characters off the address to remove the port, which fits a port of four digits. With a
  five-digit port the colon stays: a ban made with Ctrl+B is then stored as `IP:10.0.0.1:`. It would not match the
  same player on a four-digit port. Remove the colon by hand.
- The log names the entry that banned a player, if [the log](#settings) is on.
- A ban with Ctrl+B writes the file anew from memory. A comment in it is lost, and so is a line you added since the last
  player joined.

</details>

## Settings

Set these in `BoP_Config.cs`. The file is read at every map load, so a change counts from the next map on.

| Global | As shipped | Meaning |
|---|---|---|
| `$CONF::logEnabled` | `false` | `true`: write to `BoP_ServerLog.txt`. `false`: the same lines go to the console |
| `$CONF::timeZone` | `"Pacific"` | a word shown behind the time in chat; it changes no clock |
| `$CONF::scanRequiresAuth` | `true` | meant to limit the scanner; [no effect](#the-scanner-limit-does-not-work) |
| `$CONF::scanAuthScheme` | `"both"` | how your squad is recognised: `"player"` (by name), `"squad"`, or `"both"` |
| `$CONF::scanAuthTag` | `" ~BoP~"` | how a member's name begins |
| `$CONF::scanAuthSquad` | `" Birds of Prey"` | how a member's squad name begins |
| `$CONF::scanShowNetAddr` | `true` | show the player's IP address in a scan |
| `$CONF::matchEmail` | an address of the squad's | shown in the welcome box and in the Info tab |

- **The two squad settings do have one effect:** members get no welcome box.
- **The welcome box is written for BoP.** It asks players to write "to coordinate matches with BoP". To change the
  words, edit `player::onAdd()` in `BoPstdlib.cs`.
- **Both squad values ship with a space in front.** The comments in the file show them without it, those in
  `CONFIG.txt` with it. The reason is not known. If your members are not recognised, try the other way.

<details>
<summary>Evidence and details</summary>

- `BoP_Config.cs`, `CONFIG.txt`, and `CONFIG::init()` at line 407 [C].
- The comment in the file says the squad name "must EXACTLY match". `SCAN::auth()` (567) compares only the beginning.
- `CONFIG::init()` first deletes all `$CONF::` globals. A value set elsewhere, for example in the server file, is lost
  at the map load.
- Other values are set in the library itself: `$TIME::interval` (300 seconds, line 871), `$REMOTE::REndDelay` (5, line
  227), `$LOG::file` (888), the CD track names (912-923).

</details>

## Personal data

**This library handles names, IP addresses and passwords. Keep these places in mind before you share a file.**

| Place | What is in it |
|---|---|
| `BoP_Admins.cs` | admins' names and passwords, as plain text |
| `BoP_Banned.cs` | names and addresses of players banned with Ctrl+B |
| `BoP_ServerLog.txt` | names and addresses at each join and ban; kills and scores by name |
| the server's console | the same lines while the log is off, **and every password sent with Ctrl+L** |
| the chat | the address of a scanned player; name and address of a banned player who tries to join |

- To keep addresses out of scans, set `$CONF::scanShowNetAddr = false;`.
- If the console is written to `console.log`, the passwords are in that file. To stop it, delete this line in
  `remoteLogin()`: `echo( %name @ " " @ %password );`

## The maps

| Map | Version | What is special |
|---|---|---|
| Acrophobia | 1.1.4 | many teleporters up to high platforms; one kind picks one of eight places at random |
| Battle Chamber | 1.2.3 | TDM. Two places joined by teleporters. A tree that takes revenge when shot |
| Budda Castle | 1.5.3 | shoot the Budda and a meteor shower starts; a random teleporter into a dungeon |
| Citadel | 1.6.2 | many teleporters; start points on two opposite sides |
| Halls of Annihilation | 1.2.5 | TDM. Four teleporters |
| HippoDrome | 1.0.0 | TDM. Repair, reload and combined pads; no teleporters |
| Lost Mine | 1.5.0 | teleporters to a second area; eight doors that open for players |
| Riverbed Standoff | 1.2.7 | a teleporter in each castle, up to a tower |

"TDM" marks the maps whose script offers team deathmatch only in the Create Game screen. The other maps, the 16 stock
ones included, offer both.

**The 16 changed stock maps** keep their pads, doors and surprises. They lose their own music choice and their own
rules text. The Create Game screen opens with team play switched on, and offers the teams Red and Blue only. Most of
the stock scripts open as deathmatch and also allow Yellow and Purple.

<details>
<summary>Evidence and details</summary>

- Versions are `$missionVersion` in each script [C]. The rest is from the `.cs` and `.mis` files.
- Battle Chamber: the vehicle is destroyed at its 24th hit on the tree. Budda Castle: each player can start one shower a
  minute.
- All 16 changed scripts were compared with the game's own [C, S]. Only the music, the rules text, the team settings
  and the displayed map names differ. Stock City on the Edge allows only Red and Blue too.

</details>

## Making a map for it

A map for the library is a normal deathmatch map with three changes:

1. Load the library **after** `DMstdLib.cs`.
2. Write `mapOnMissionStart()` where you would write `onMissionStart()`.
3. Leave the library's [own callbacks](#how-it-hooks-into-the-game) alone.

A complete script, `BoP_HippoDrome.cs` by ~BoP~Crow, without its team settings:

```
$missionVersion = "1.0.0";
$missionName    = "\"BoP_HippoDrome\"";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("BoPstdlib.cs");

$BOP::BoPMap    = true;

function mapOnMissionStart() { 
  windSounds();
}
```

- **`$BOP::BoPMap = true;` goes below the `exec()` lines.** The library deletes all `$BOP::` globals when it loads. The
  line makes the Info tab show your map's version. It also shows ~BoP~Crow's web and mail address as the map's
  contact, so for a map of your own leave the line out.
- **Always write `mapOnMissionStart()`,** even if it is empty. The library calls it when the first player drops in. If
  yours is missing, the one of an earlier BoP map on the same server runs instead.
- **Your own `setDefaultMissionOptions()` also goes below the `exec()` lines,** or the library's replaces it.

How to make the `.mis` itself: [`GETTING_STARTED.md`](../GETTING_STARTED.md).

### A teleporter

In the `.mis` you need two things for each teleporter:

1. a trigger with a script class, for example `R0`
2. a marker where the vehicle shall arrive, for example `MissionGroup\Trans\R0\Dest`

Then one function in the map's script. This is from `BoP_Citadel.cs`:

```
function R0::trigger::onEnter(%this, %vehicleId) {
  %tmp = "MissionGroup\\Trans\\R0\\Dest";
  WARP::transV(%vehicleId, %tmp, 10);
}	
```

The `10` spreads arrivals: up to 10 metres from the marker, east-west and north-south. The height is always the
marker's. So the ground around the marker must be flat, and there must be no wall inside that distance.

| Function | What it does |
|---|---|
| `WARP::trans(%vehicleId, %dest)` | moves a player's vehicle to the marker, with a sound and a fade to black |
| `WARP::transV(%vehicleId, %dest, %variance)` | the same, at a random spot near the marker |
| `metaWarp()`, `metaWarpV()` | older names for the two |

Vehicles without a player (AI) are not moved. The fade's colour is set by `$WARP::fadeRed`, `$WARP::fadeGreen` and
`$WARP::fadeBlue`, each 0 to 1. `$WARP::fadeDuration` (1 second) and `$WARP::sound` (`"teleporter.wav"`) set the rest.
Set them below the `exec()` lines or just before the call.

<details>
<summary>Evidence and details</summary>

- `WARP::` is at lines 819-864 of `BoPstdlib.cs` [C].
- In five of the shipped `.mis` files a teleporter is a group (`Trans/R0`) with a `SimTrigger` of script class `R0`, a
  `SimMarker` named `Dest`, and mostly a visible shape (`hPerimeter.dts` or `fx_tele_t.dts`). Budda Castle and Riverbed
  Standoff keep all markers in one group, `Dests`. The triggers' boxes are 4 to 40 metres wide, with "Is Sphere" on.
  A trigger ends at its box all the same, so they reach 2 to 20 metres from their middle [E, 1.004].
- `BoP_BattleChamber.cs` and `BoP_Halls_of_Annihilation.cs` set `$BOP::warpFadeRed` and its sisters for a red or blue
  fade. The library does not read these names, so the fade stays black. Do not copy those lines.

</details>

### Adding it to a map you already have

1. Put `exec("BoPstdlib.cs");` below the line that loads `DMstdLib.cs`.
2. Rename the map's `onMissionStart()` to `mapOnMissionStart()`.
3. Delete the map's `onMissionLoad()` if it only chooses music or sets the rules text. If it does more, keep it and add
   the line `GAMERULES::set();`, which fills the Info tab.
4. Does the map have a `player::onAdd()`, `vehicle::onAdd()` or `vehicle::onDestroyed()` of its own? Below the `exec()`
   it switches the library's off. Copy the library's function and add your lines to the copy.

**Some maps of other authors skipped step 2.** `Catalyst.cs` in `hse_maps.zip` loads the library in its last line and
keeps its own `onMissionStart()`. The library's version replaces that, so the map's own start code never runs. Seven
maps in that zip have this form.

## How it hooks into the game

The library replaces these callbacks. If your map defines one of them below the `exec()`, you lose what is in the second
column.

| Function | What the library does in it |
|---|---|
| `player::onAdd()` | **the ban check**, admin status, log, welcome box |
| `player::onRemove()` | log; ends the admin status |
| `vehicle::onAdd()` | the "Time Left" clock; in DM, puts players on Red |
| `vehicle::onDestroyed()` | log, death message, team-kill penalty |
| `vehicle::onScan()` | the scan report |
| `onMissionLoad()` | log, Info tab |
| `onMissionStart()` | calls `mapOnMissionStart()`; music, clock, start time |
| `onMissionEnd()` | cancels all scheduled calls; logs the scores |
| `setDefaultMissionOptions()` | team settings of the Create Game screen |

**The stock server log loses its lines.** If you set `$missionLogFile`, joins, kills and final scores no longer go
there. They go to the library's own log.

**Remote commands.** An admin's key calls one of these on the server: `remoteLogin()`, `remoteKick()`, `remoteBan()`,
`remoteEndMission()`, `remoteCycleCD()`, `remoteToggleScanAuth()`. All but the first check that the sender is an admin.

<details>
<summary>Evidence and details</summary>

- On a BoP map the load order is `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, `BoPstdlib.cs`, the rest of
  the map's script. The last definition is the one in effect.
- The remote functions stay defined after the map, until the server restarts.
- Stock `multiplayerStdLib.cs` clears a pad's note of its user in `player::onRemove()` [S]. The library's version lacks
  that. The pad is ready for others after its waiting time in both cases.

</details>

## The separate scanner, scan.cs

~BoP~Crow also published the scanner alone, as `scan.cs`. It is for maps that do not use the library. It reports the
vehicle, its components and its weapons. It does **not** show IP addresses, kills or deaths.

1. Put `scan.cs` in `multiplayer\`.
2. Add this as the last line of a map's `.cs`:

   ```
   exec(scan);
   ```

3. In the game, target a vehicle and press `i`.

It works in campaign missions too, says its readme: put a copy into the `Human` and `Cybrid(Advanced)` campaign folders
and add the line to each mission's script.

It replaces `vehicle::onScan()`. The readme warns that a map which uses that function itself "may not run as expected".

<details>
<summary>Evidence and details</summary>

From `scan.cs` (time stamp 2001-06-19) and `scan_README.txt` [C]. The author's web page offered it as `scan.zip`, and
notes that the library already contains it.

```
5451714b1d81be8a8f3b9aedc828b206110a28fe362c284c18ddfe0dc87e2720  scan.cs
```

</details>

## A technique worth knowing

This is for people who write scripts: **act on what the admin has targeted.** The piece is from `BoPstdlib.cs` by
~BoP~Crow.

An admin does not have to type a player ID. The script asks for the target of the admin's vehicle, then for its player:

```
  %herc = playerManager::playerNumToVehicleId(%player);
  %targetHerc = getCurrentTargetID(%herc);
```

`remoteKick()` then checks three cases before it acts: no target, no player in the target, and an admin as the target.

## Known problems

All of these were read in the code; the author does not mention them. The repairs are suggestions. They are not the
author's and were not tried in a game.

### Banning by name does not work

One word in `BAN::nameBanned()` has a `$` where a `%` belongs. The script compares the player's name with a variable
that is always empty. So no name entry ever matches, and names that begin with a text code (`<r` and others in the
shipped list) are not stopped.

To repair it, find this line in `BoPstdlib.cs`:

```
    if ( %checkstring == $banNameTmp ) { 
```

and change `$banNameTmp` to `%banNameTmp`.

**Then check your name entries.** From that moment each one bans every player whose name begins with it. The shipped
list has `unknown`.

### The scanner limit does not work

Everybody gets the full scan report, whatever `$CONF::scanRequiresAuth` says. Ctrl+S changes the setting and announces
it, but nothing else happens. To repair it, replace the whole `vehicle::onScan()` with this:

```
function vehicle::onScan(%target, %scanner, %string) {
  if ( $CONF::scanRequiresAuth != true || SCAN::auth(%scanner) ) {
    SCAN::scan(%target,%scanner);
  } else {
    say(playerManager::vehicleIdToPlayerNum(%scanner), 0, %string);
  }
}
```

Players outside the squad then get the game's normal scan text. That includes the host and the admins, if they are not
in the squad.

### A name can break the ban list

A banned player's name is written into `BoP_Banned.cs`. Some special characters, such as `©`, are written wrongly. The
file then stops being read at that line, and the entries below it are lost. After a ban, look into the file. Keep a
backup.

### With other tools

- **QBan:** both have a remote command `ban`, and the library's replaces QBan's. Its `player::onAdd()` also lacks QBan's
  check. See [QBAN.md](QBAN.md).
- **InstantAI** replaces `player::onAdd()` after every map load. While it is on, nobody is checked against the ban list.
  See [INSTANT_AI.md](INSTANT_AI.md).
- **Maps that do not load the library** are not protected by its ban list.

<details>
<summary>Evidence and details</summary>

- **Name bans:** line 468; line 465 sets `%banNameTmp`. No script known sets a `$banNameTmp`.
- **Scanner:** both branches of `vehicle::onScan()` (528-534) call `SCAN::scan()`. The `else` text of the repair is what
  stock `vehicle::onScan()` in `missionStdLib.cs` says [S]. The repair gives `SCAN::auth()` a vehicle ID: `getName()`
  and `getSquad()` take one as well as a player ID [C].
- **Smaller ones:** log lines about a refused kick or ban have an empty name; the address is there. In Acrophobia, the
  teleporter `R2` leads to the arrival point of `Y2`; its own marker is not used.
- **Special characters:** `export()` writes a character wrong if its hex code has a digit A to F, and `exec()` stops at
  that line [R, 1.004 and 1.000].

</details>

## Credits and sources

- **~BoP~Crow** wrote the library, `scan.cs` and the readmes. The scripts of the BoP maps name no author.
- **Chupie Doll**, **Youth in Asia** and **GMAN** made the stock maps whose scripts the pack changes.
- The pack gives no terms for sharing or changing it.

<details>
<summary>Files read for this page</summary>

- `bopmaps.zip`: every script, the six readmes, and the object lists of the eight `.mis` files.
- `scan.cs`, `scan_README.txt` and the page `bop.html` from the author's web site.
- The maps in `hse_maps.zip` that load the library, and `Bridges.cs` (their `exec()` lines and functions).
- Stock `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs`, `stdlib.cs` and `DM_*.cs`.

</details>

## How we know

This page was read in the scripts and readmes. It was not checked in a running game. Line numbers are those of
`BoPstdlib.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the pack's own |
| [S] | a script that came with the game |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
