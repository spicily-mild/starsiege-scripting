# Rock's Server Admin Package

A set of scripts by Rock for running a Starsiege server from inside the game. You log in with a key and a password.
Then you can warn, kick, ban, ping, heal or destroy any player, change the map or restart the server.

It also watches the server by itself. It is an admin tool, not a game mode, and has no maps.

**Words used on this page**

| Word | Meaning |
|---|---|
| server | the copy of the game that runs the map |
| dedicated server | a server started on its own, for others to join |
| hosted game | started from the Create Game screen |
| admin | a player with the rights to use the package's keys |
| kick, ban | put a player off the server; a ban also keeps them out for a time |
| ban list | a file of players to keep out |
| IP address | the number of an internet connection |
| DM, TDM, CTF | deathmatch, team deathmatch, capture the flag |
| AI | a vehicle driven by the computer |
| stock | shipped with the game |
| `exec()` | loads another script file |
| global | a variable that starts with `$`; each setting is one |
| callback | a function that the game calls when something happens |

**On this page**

- [In short](#in-short)
- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Keys and commands](#keys-and-commands)
- [The ban list](#the-ban-list)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Maps that switch the package off](#a-map-with-its-own-playeronadd)
- [Extensions](#extensions)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [The RAK Pack](#the-rak-pack)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

## In short

To use the package on your server:

1. Unzip it into a folder `RocksStuff` in the Starsiege folder.
2. Add one line to the game's `multiplayer\DMstdLib.cs` (for CTF, to `CTFstdLib.cs`).
3. Set your own password.
4. Go through the settings.
5. Start the server with the package's server file.
6. Put the key file and the password on the machine you play on.

Each step is explained in [Installing and running](#installing-and-running).

This page describes version **4.2**, the last one of which a copy was available. It was written from the scripts and
from Rock's documents. **Nothing on it was checked in a running game.**

You can skip **Evidence and details** on a first read. To run a server you need the parts up to "Settings", then
"Known problems". The parts between are for people who write scripts.

<details>
<summary>Evidence and details</summary>

- The author signs the scripts `Rock D.`; the web site was rockshq.com.
- `version.txt` runs from "Ver1.0: 21 Jan 2001" to "Ver4.2: 24 Nov 2005". It says at 2.3: "Placed the package into the
  public domain".
- Rock's manual asks that whoever passes it on should "propagate the entire unmodified package".
- Line numbers on this page are those of `RocksServerAdmin.cs` 4.2, unless another file is named.

</details>

## What it does

**For an admin.** Several admins can be logged in at once, and each sees the others' actions in chat. You pick a player
from a rotating list, so nobody needs a vehicle on the field. The keys are in [Keys and commands](#keys-and-commands).

**By itself.** Each of these works when its setting is on.

### Who may stay on the server

| Feature | What the script does |
|---|---|
| Ban list | compares each joining player with `RocksBanList.cs`. A match is banned for 240 minutes, and again at each new join |
| R99 monitor | looks for text in names that crashed other players' games, says Rock. The player goes on the ban list and is banned |
| Tag monitor | kicks a player whose name has a `<` that is not part of a normal colour tag, `<f1>`-`<f8>` or `<F1>`-`<F8>` |
| NoUnk | kicks a player whose name contains "unknown" when they join |
| Idle monitor | kicks a player who has had no vehicle for `$RocksIdleTime` seconds, with a warning 60 seconds before. Admins are exempt |
| SuperScanner | checks each player's vehicle when it spawns. If it fails, the player goes on the ban list and is banned |

**Look at the SuperScanner before you open the server.** It is on in the shipped settings, and it also bans for any
vehicle or part that it does not know. See [Known problems](#known-problems).

### Fair play, teams and maps

| Feature | What the script does |
|---|---|
| Rack limit | a vehicle with too many racks (mounted weapons) of missiles, mines, plasma and SGun is destroyed 2 seconds after it spawns |
| Auto-heal | heals and reloads the destroyer's vehicle some seconds after a kill. Shields are not recharged |
| AutoTeam | in team games, puts each spawning player on the smaller of the map's teams, or a squad on one team by its name tag |
| Map list | dedicated servers: can shuffle the list, start at a random map or play only a part. At the end it restarts the server |
| Chat lines | says when a player whose name starts with `/` joins or leaves; says one-liners at an interval ("random thoughts") |

<details>
<summary>Evidence and details</summary>

- The R99 monitor looks for `<r`, `<R`, `<y`, `<Y`, `<9` or `99>` in a name.
- The SuperScanner checks the parts, the weapons and the mass of the vehicle.

</details>

## The files

The mod's files are not included with this page. They come in `rocksserveradmin.zip` (4.2). Some belong on the server,
some on the machine the admin plays on:

| File | What it is | Where it goes |
|---|---|---|
| `RocksServerAdmin.cs` | the package itself | server |
| `RocksDMlib.cs`, `RocksCTFlib.cs` | the hooks: the stock callbacks with one added call each | server |
| `DMServer/`, `TDMServer/`, `CTFServer/` | one folder per game type, each with three example files (below) | server |
| `RocksServerFlipper.cs` | sets up the server after a skirmish restart: one with settings that the admin sends | server |
| `RocksScanner.cs` | the SuperScanner | server, optional |
| `RocksRandomThoughts.cs` | the one-liners | server, optional |
| `RocksCampaignLib.cs` | hooks for campaign missions; nothing in the package loads it | server, if used |
| `RocksTemplateExt.cs` | a template for your own extensions | server |
| `RocksPassword.cs` | the admin password | server **and** admin's machine |
| `RocksRemoteKeys.cs` | the key binds | admin's machine |
| `RocksKeyExt.cs` | key binds for your own extensions | admin's machine |
| `RocksSkirmish.cs` | the skirmish settings that a key sends | admin's machine |

Each game type's folder holds:

| File | What it is |
|---|---|
| `Example...Server.cs` | the server file: map list, limits |
| `Example...Admin.cs` | the settings file: the package's settings |
| `Example...Ext.cs` | extensions |

The package writes four files in the game folder: `RocksBanList.cs`, `RocksAutoConfig.cs`, the game log and the
scanner's log.

<details>
<summary>Evidence and details</summary>

**Rock's documents in the zip:** `Quick Setup Instructions.doc` (short set-up), `RocksServerAdmin.doc` (the manual,
headed V4.0), `RocksOnePager.doc` (key chart), `version.txt` (history).

**`RocksCampaignLib.cs`** has a scoreboard, but not the stock death messages and team-kill rule.

**The main file's sha256**, a fingerprint by which you can tell which version you have:

```
a344f644c7cb31fb96ae266d299a82ed72a65a5eeb47fd3c35bb2454400366bf  RocksServerAdmin.cs  4.2  rocksserveradmin.zip
18a14b84dc471990cf313fb5ac2a1329a8661554235cc24f9d5ea5b7f5efcea9  RocksServerAdmin.cs  3.2  RocksServerAdmin.zip
```

**The versions**

| Version | Date | Change for a user (`version.txt`) |
|---|---|---|
| 1.0 to 3.1 | January to November 2001 | first version, then extensions, skirmish restart, monitors, ping |
| 3.4 to 3.9 | September 2002 to May 2003 | support for the RAK Pack; hosted games, SuperScanner; random thoughts; map list shuffling and length limit |
| 4.0 | 2 Oct 2004 | CTF support, the `SIP` ban form, team colours handled differently |
| 4.1, 4.2 | 9 July, 24 Nov 2005 | AutoTeam and rack limit; "Bug-fix in the AutoTeam Balance" |
| 4.3 | news of 4 Dec 2005 | ban list entries that expire, says a news post by IVIaedhros on the-junkyard.net; no copy was available |

**If you have 3.2** (8 Dec 2001)

- It has one example server (`RocksHeavyHercs.cs`) and one settings file (`RocksAdmin.cs`), both directly in
  `RocksStuff`.
- It has no CTF library, scanner, random thoughts, AutoTeam or rack limit.
- The codes 37 to 40 do not exist, and Alt-i shows player information. So the key file and the server must be of the
  same version.
- An old ban list needs editing for 4.2: 3.2's `AIP:` entries become `BIP:`, and an entry with `SUB:` before the name
  becomes `SIP:`.

</details>

## Installing and running

**Before you start**

- **Use a patched game**; 1.004 is the last version. The unpatched 1.000 lacks two commands that the ban list needs.
- **Type the lines in Notepad.** Rock's documents warn that text copied out of them gives syntax errors.
- **Keep a copy of `multiplayer\DMstdLib.cs`** (and `CTFstdLib.cs`) before you change it. Once the line of step 2 is in,
  every map on that machine that loads the file needs the package.
- **Start small.** Rock's documents advise one or two of the game's own maps at first.

### On the server

1. Unzip the package into a folder `RocksStuff` in the Starsiege folder.
2. At the bottom of `multiplayer\DMstdLib.cs` add `exec("RocksStuff\\RocksDMlib.cs");`. For CTF, at the bottom of
   `multiplayer\CTFstdLib.cs` add `exec("RocksStuff\\RocksCTFlib.cs");`.
3. Write your own password in `RocksPassword.cs`, between the quotation marks. Make it long. Everybody who has the zip
   knows the one in it:

   ```
   $AdminPassword		= "YourOwnPassword";
   ```

4. Go through every setting in `ExampleDMAdmin.cs`, or the TDM or CTF one. See [Settings](#settings).

Then go on with one of the next two parts.

### A dedicated server

1. In `ExampleDMServer.cs` set the name, the limits, the map list and the allowed vehicles.
2. Put an empty entry after the last map of the list:

   ```
   $MissionCycling::Stage7		= "DM_The_Guardian";
   $MissionCycling::Stage8		= "";
   ```

3. For CTF, put `CTF_` maps in the list: the one in `ExampleCTFServer.cs` holds four `DM_` maps.
4. Start the server through a shortcut with this target:

   ```
   "C:\Program Files\Dynamix\Starsiege\Launch.exe" infiniteSpawn starsiege -s RocksStuff\DMServer\ExampleDMServer.cs
   ```

**Do not leave out `infiniteSpawn`.** The package ends the server with `quit()` after the last map and for a restart.
`infiniteSpawn` starts it again.

### A game hosted from the Create Game screen

1. Do the admin's steps (below) on the same machine.
2. Name your settings file in the Alt-Shift-J bind near the end of `RocksRemoteKeys.cs`.
3. In every session, press Alt-Shift-J **before** Create Game.

### On the admin's machine

1. Make a folder `RocksStuff` in the Starsiege folder.
2. Put `RocksRemoteKeys.cs` in it, and `RocksPassword.cs` with the server's password.
3. At the bottom of `scripts\autoexec.cs` add `exec("RocksStuff\\RocksRemoteKeys.cs");`.

A helper who gets their rights only from an admin gets no password file. Other players need nothing.

### Personal data

**The package stores and shows players' IP addresses.** Know this before you run it:

- **The game log** holds the name and IP address of every player who joins, leaves, is warned, kicked or banned, with
  the time and the admin's name.
- **`RocksBanList.cs` and the scanner's log** hold names and addresses too.
- **An automatic kick or ban is announced to everyone** in chat, with the player's name and address.

<details>
<summary>Evidence and details</summary>

- The steps are from `Quick Setup Instructions.doc` and `RocksServerAdmin.doc`.
- Retail 1.000 lacks `isEqualIP()` and `convertSpaces()` [E].
- The manual calls the password `$RocksPassword`, but the scripts read `$AdminPassword`.

</details>

## Keys and commands

First press **Alt-Shift-T** to log in. Then pick a player with Alt-up or Alt-down, and press the key for what you want
to do. For example, Alt-up until the player's name comes, then Alt-w to warn them.

You can change the keys in `RocksRemoteKeys.cs`. The number in the column "Code" decides what a key does, so leave it
as it is.

### Log in and pick a player

| Key | Code | What it does |
|---|---|---|
| Alt-Shift-T | password | log in; again: log out |
| Alt-up, Alt-down | 25, 26 | select the next or previous player |
| Alt-v | 29 | select the player in the targeted vehicle, or an AI vehicle |
| Alt-Shift-P | 24 | show all players with their addresses |
| Alt-Shift-I | 37 | show the selected player or vehicle |

### Do something to the selected player

These need a player selected first.

| Key | Code | What it does |
|---|---|---|
| Alt-w | 1 | warn: message box, sound and `violate()`, which shuts the vehicle down and strips its ammo |
| Alt-k | 2 | kick |
| Alt-b | 3 | ban for 30 minutes; does not add to the ban list |
| Alt-Shift-B | 5 | add to the ban list; does not remove the player from the game |
| Alt-Shift-A | 4 | give admin rights until the player leaves; used on an admin, it takes them away |
| Alt-p | 9 | ping: measure the player's connection |
| Alt-i | 6 | show the SuperScanner's result for the vehicle |
| Alt-h | 7 | heal and reload the vehicle |
| Alt-d | 8 | destroy the vehicle |

**To keep someone out, use both Alt-b and Alt-Shift-B.** The first removes them now, the second stops them at later
joins.

### Change the map or restart

| Key | Code | What it does |
|---|---|---|
| Alt-Shift-C | 21 | next map, in 10 seconds |
| Alt-Shift-R | 32 | restart in 60 seconds, normally (dedicated servers) |
| Alt-Shift-S | 33 | restart in 60 seconds as a skirmish (dedicated servers) |

The skirmish follows the admin's own `RocksSkirmish.cs`: one map for the whole list, teams, players, time limit and
allowed vehicles.

### Switch features on or off

| Key | Code | Feature |
|---|---|---|
| Alt-Shift-E | 39 | AutoTeam (see below) |
| Alt-Shift-H | 22 | auto-heal |
| Alt-Shift-Y | 40 | rack limit |
| Alt-Shift-L | 23 | game log |
| Alt-Shift-Z | 27 | ATR scoring: `kills / (deaths + 1) * 100` |
| Alt-Shift-M | 28 | R99 monitor |
| Alt-Shift-Q | 34 | tag monitor |
| Alt-Shift-K | 35 | idle monitor |
| Alt-Shift-U | 36 | NoUnk |
| Alt-Shift-X | 38 | random thoughts |
| Alt-Shift-G | 30 | next music group |
| Alt-Shift-O | 31 | music off |

**AutoTeam:** the first press shows the mode. Further presses step through off, untagged and, if a tag is set, tagged.
The change comes about 10 seconds after the last press.

<details>
<summary>Evidence and details</summary>

- Each key calls `remoteEval(2048, RocksRemote, <code>);`. This asks the server to run `remoteRocksRemote()` with that
  code.
- The chart `RocksOnePager.doc` says that Alt-Shift-I scans the vehicle. In the script it shows the player.

</details>

## The ban list

The easy way is Alt-Shift-B: it adds the selected player for you.

You can also edit `RocksBanList.cs` by hand. It is made at the first start, and the server reads it when it starts.
Each entry is three lines:

```
$BanName[$BanCount] = "BadBoy";
$BanIP[$BanCount] = "IP:192.168.1.123:0";
$BanCount++;
```

The list is read from the top, and the first match decides. The letters before the address choose who is matched:

| Form | Who it matches |
|---|---|
| `IP:192.168.1.123:0` | everyone whose first three numbers are the same; the last number is ignored |
| `IP:192.168.0.0:0` | everyone in 192.168: a zero covers all numbers in its place, says the manual |
| `NIP:255.255.255.255:0` | anyone whose name contains the text in `$BanName`, in any case; the address is not looked at |
| `SIP:12.75.17` | any address that begins with these characters; only the first three numbers are looked at |
| `BIP:12.75.17` | name as in `NIP` **and** address as in `SIP` |
| `PIP:192.168.1.123:0` | nobody: it lets the player in, whatever stands below it. Put these entries first |

**An `IP` entry catches more than one person.** It ignores the last number, so it also bans everyone else whose first
three numbers are the same.

**Write `BIP`, not `AIP`.** The manual calls this form `AIP`, but 4.2 does not know that name.

<details>
<summary>Evidence and details</summary>

- The three lines are as Alt-Shift-B writes them (`RocksServerAdmin.doc`).
- The list is checked by `RocksBanListCheck()` (line 2308).
- What happens to an `AIP` entry: [Known problems](#known-problems).

</details>

## Settings

All settings are in the settings file: `ExampleDMAdmin.cs`, or its TDM or CTF version. Each has a long comment there.
To change one, change the value after the `=`. For example, this line sets the idle limit to 600 seconds:

```
$RocksIdleTime		= 600;
```

- **The last line of the file loads the package. It must stay last.**
- **A negative number means "off, but the key can turn it on"** for `$RocksHealDelay`, `$RocksIdleTime` and
  `$RocksMMLimit`. 0 means off for good.

The tables show the values as shipped. "same" means the same as in the DM file.

### Messages, files and logs

| Global | DM | TDM, CTF | Meaning |
|---|---|---|---|
| `$RocksWelcomeMsg` | a text | a text | message box at the join; `""` for none |
| `$RocksInstallDir` | `RocksStuff` | same | the package's folder |
| `$RocksPasswordFile` | `RocksPassword.cs` | same | the password file in that folder |
| `$RocksAdminExtensions` | `DMServer\\ExampleDMExt.cs` | their own | your extension file, in that folder; `""` for none |
| `$RocksAdminLog` | `TRUE` | same | logging |
| `$RocksSSLog` | `FALSE` | same | `TRUE` uses the game's own log instead of Rock's |
| `$RocksLogFilename` | `RocksDMGameLog.txt` | `RocksTDMGameLog.txt`, `RocksCTFGameLog.txt` | the log, in the game folder |
| `$RocksBanFilename` | `RocksBanList.cs` | same | the ban list, in the game folder |
| `$RocksAdminEmail` | `""` | same | shown to a player who is banned automatically |

**The shipped extension files do something.** The DM one sets Rock's rules text. The TDM and CTF ones greet each player
with an advertisement for Rock's site. Set `$RocksAdminExtensions` to `""` if you do not want that.

### Checks on players

| Global | DM | TDM, CTF | Meaning |
|---|---|---|---|
| `$RocksR99Enable` | `TRUE` | same | R99 monitor |
| `$RocksTagEnable` | `TRUE` | same | tag monitor |
| `$RocksNoUnkEnable` | `FALSE` | same | NoUnk |
| `$RocksIdleTime` | 600 | 480 | seconds without a vehicle |
| `$RocksMonitorRate` | 5 | same | seconds between two monitor checks |
| `$RocksSuperScan` | `TRUE` | same | the SuperScanner |
| `$RocksScanLogFilename` | `RocksCheatLog.txt` | same | its log; `""` for no log |
| `$RocksPlayerScan` | `TRUE` | `FALSE` | players see its result with their own scan key |
| `$RAKeyEnable` | `FALSE` | same | use [the RAK Pack](#the-rak-pack), if installed |

### Play, maps and teams

| Global | DM | TDM, CTF | Meaning |
|---|---|---|---|
| `$RocksHealDelay` | 8 | -8 | seconds from a kill to the healing |
| `$RocksMMLimit` | -2 | same | racks allowed on a vehicle |
| `$RocksATRscoring` | `FALSE` | same | ATR scoring: `kills / (deaths + 1) * 100` |
| `$RocksRandomThoughts` | `TRUE` | `FALSE` | the one-liners |
| `$RocksRandomThoughtTime` | 150 | 150 | seconds between them |
| `$RocksRandomMapList` | `TRUE` | same | shuffle the map list |
| `$RocksRandomMapStart` | `FALSE` | same | only start at a random map |
| `$RocksResetMapLength` | 0 | same | restart after this many maps; 0 plays the whole list |
| `$RocksAdminColor` | `RED` | same | team colour of admins in deathmatch |
| `$RocksAutoTeam` | `FALSE` | `TRUE` | team balance |
| `$RocksAutoTeamTag` | `""` | `""` | the squad tag of the tagged mode |

With AutoTeam on, the server always starts in the untagged mode, even with a tag set. Switch with Alt-Shift-E.

### Teams for each map

This goes in the server file, not the settings file. `$RocksTDMColors0` gives the teams for map 0 of the list,
`$RocksTDMColors1` for map 1, and so on. Each has one digit for purple, red, blue and yellow, in that order. From
`ExampleTDMServer.cs`:

```
$MissionCycling::Stage0		= "DM_The_Guardian";
$RocksTDMColors0		= 0101;
```

So `0101` means red and yellow.

- **These colours take effect through AutoTeam**, the setting `$RocksAutoTeam` above.
- **Every colour you use must be allowed when the server starts.** The server does not change its teams from map to map.
  Stock `Server_TDM_ALL.cs` allows all four; `Server_CTF_ALL.cs` allows only blue and purple.

### Allowed vehicles and weapons

This also goes in the server file, inside `setAllowedItems()`. Call `RocksAllowAll()` first, then switch groups on or
off with `true` or `false`. From `ExampleDMServer.cs`:

```
	RocksAllowAll(true);		// enable everything

	RocksHeavies(true);		// enable all heavies (redundant)

	RocksLights(false);		// disable all hercs under-60 tons
```

The others are `RocksTanks()`, `RocksDisrupters()`, `RocksMissiles()` (plasma and SGun too) and `RocksMines()`.

<details>
<summary>Evidence and details</summary>

- NoUnk: the settings file's comment says that it also stops "trainees". In 4.2 those lines are commented out.
- `$RocksAdminColor`: a colour other than `RED` lets admins use team chat among themselves.
- Rock's manual also says that the server does not change its teams from map to map.
- The teams that `Server_TDM_ALL.cs` and `Server_CTF_ALL.cs` allow are read in those files [S].

</details>

## How it hooks into the game

This part is for people who write or change maps. If you only run a server, read
[A map with its own `player::onAdd`](#a-map-with-its-own-playeronadd).

Three things to know first:

- The game calls `player::onAdd()` when a player joins, and `vehicle::onAdd()` when a vehicle appears on the map.
- A **player ID** is the number by which a script names a player. A **vehicle ID** names a vehicle. They are two
  different things.
- When a function is defined twice, the definition loaded last is the one in effect.

**Once, when the server starts:**

1. The server file loads the settings file.
2. The settings file loads `RocksServerAdmin.cs`.
3. The last line of that file runs `RocksServerInit()`. It sets up the password, the log, the ban list, your extension
   file and the map list.
4. `RocksServerInit()` then loads the RAK Pack, the scanner and the random thoughts, if they are switched on and
   their files exist.

**At every map:**

1. The map loads `DMstdLib.cs`.
2. The new last line of `DMstdLib.cs` loads `RocksDMlib.cs`.
3. `RocksDMlib.cs` defines the stock callbacks again, each with one line added that calls the package.

This is one of them, from `RocksDMlib.cs`. The second line inside it is the package's:

```
function onMissionEnd()
{
	logStandardMissionEnd();
	RocksOnMissionEnd();
}
```

### What each callback does for the package

If a map replaces one of these without calling the package, you lose what stands beside it:

| Callback | What you lose |
|---|---|
| `player::onAdd()` | the whole entry check: ban list, name checks, log entry, welcome message, the player's address |
| `player::onRemove()` | log entry with time played; the chat line for a name that starts with `/` |
| `vehicle::onAdd()` | AutoTeam, rack limit, SuperScanner, admin colour, stopping the idle timer |
| `vehicle::onDestroyed()` | auto-heal, team scores, restarting the idle timer |
| `vehicle::onScan()` | scan results for players' own scan key |
| `vehicle::onAttacked()`, `vehicle::onArrived()`, `vehicle::onTargeted()`, `structure::onScan()` | only the extension functions |
| `onMissionPreLoad()`, `onMissionEnd()` | see the list below |

`onMissionPreLoad()` and `onMissionEnd()` carry:

- the map count and the restart at the end of the list
- the team colours per map
- the rules text
- the next-map key
- the monitors' restart on the next map

### What else changes in the game

The package's library differs from the stock one. A map script may notice:

- **In deathmatch every new vehicle is made red, AI too.** The stock library leaves AI alone. To put your AI on another
  team, set the team after the vehicle exists.
- **The scan key no longer shows a map's scan text.**
- **`randomInt()` is replaced** by a script function, for every script on the server. Its range is about 32767 at most.
- **`onMissionEnd()` cancels everything still scheduled**, by calling `flushConsoleScheduler()`.
- **The stock welcome line is gone.**
- **The rules text is written again after the map script has run.** Text that a map sets in `onMissionLoad()` still
  wins.
- **Once the line is in `DMstdLib.cs`, every map on that machine that loads it needs the package.** Without the package
  the scores and callbacks call functions that do not exist. This is why you keep a copy of the original file.

<details>
<summary>Evidence and details</summary>

- `player::onAdd()` replaced: the player's address is then never stored. So it is missing in later log lines, in the
  player list and in a ban list entry.
- `RocksDMlib.cs` also defines `getPlayerScore()`, `getTeamScore()`, `getTeamKills()` and `getTeamDeaths()`. The package
  counts the team totals, and they stay when a player leaves. `RocksCTFlib.cs` does not define them.
- The differences in "What else changes in the game" come from comparing with the stock library [S].
- Scan text: stock `vehicle::onScan()` and `structure::onScan()` show their third parameter with `say()`. The package's
  versions drop it.

</details>

### A map with its own `player::onAdd`

**Some custom maps switch off the package's entry check, the ban list included.** This is common.

It happens because the last definition of a function is the one that counts. If a map writes its own `player::onAdd()`
below its `exec()` lines, the package's version is gone. None of the game's own `DM_` maps does this.

On such a map:

| Part | Does it work? |
|---|---|
| the ban list | no, it is not checked |
| the R99 and tag checks | yes, but a little later: the first vehicle to spawn starts the monitors |
| the log-in key and the other callbacks | yes |

**The repair is one line** in the map's `player::onAdd()`: `RocksPlayerOnAdd(%player);`. The name in the brackets must
be the one in the function's first line. For example Gen. Raven's `DM_Cybrid_Core.cs` (shortened):

```
function player::onAdd(%player)
{
   // ...
   //Activate Rock's Admin Pack if its being used
   RocksPlayerOnAdd(%player);
}
```

- **It does no harm on a server without the package.** That server only prints an "Unknown command" message.
- **If the map's function does nothing you need, delete it.** The library's is then in effect.
- **A map that loads neither `DMstdLib.cs` nor `CTFstdLib.cs`** never loads the hooks at all.

<details>
<summary>Evidence and details</summary>

- Of 1,381 map scripts looked at, community and stock, 845 define `player::onAdd()` themselves.
- Rock's page on rockshq.com says that it "would render most of these scripts non-operational".
- Two stock CTF maps, `CTF_Stab_n_Grab.cs` and `CTF_Titanic_Assault.cs`, replace `vehicle::onAdd()` in the same way [S].
- Eight maps by Gen. Raven [M.I.B.] and two by Com. Sentinal [M.I.B.] already have the repair line.
- The other calls work the same way: `RocksPlayerOnRemove(%player)`, `RocksVehicleOnAdd(%vehicle)`,
  `RocksVehicleOnDestroyed(%destroyed, %destroyer)` and so on, as `RocksDMlib.cs` shows.
- For campaign missions there is `RocksCampaignLib.cs`. The documents do not say where to `exec` it.

</details>

## Extensions

An extension is code of your own that the package calls at set moments. To add one:

1. Make a copy of `RocksTemplateExt.cs`.
2. Keep only the functions you use, and write your code in them.
3. Name the file in `$RocksAdminExtensions`, in your [settings file](#settings). The path starts from the folder
   `RocksStuff`, as in the shipped `DMServer\\ExampleDMExt.cs`.

### A new admin command

When an admin presses a key, the package asks your `EXTcode()` first. Use codes from 100 up for your own commands. This
example, built from the template and not run, answers code 100:

```
function EXTcode(%admin, %player, %vehicle, %code,
		%code1, %code2, %code3, %code4, %code5,
		%code6, %code7, %code8, %code9, %code10)
{
	if (%code == 100)
	{
		say(%admin, 0, "Code 100 has arrived.");
		return(4);
	}
	return(0);
}
```

`%admin` is the player ID of the admin. What you return tells the package what to do next:

| Return | Meaning |
|---|---|
| 0 | not my code: the package goes on with its own |
| 1 | done; deselect the player |
| 2 | done; deselect the vehicle |
| 3 | done; deselect both |
| 4 | done; keep both selected |

Then bind a key to the code in `RocksKeyExt.cs`, on the admin's machine. The file has an example for Alt-5. Take away the
`//` in front of it to switch it on:

```
bind(keyboard0, make, alt,  "5", TO, "remoteEval(2048, RocksRemote, 100);");
```

### All the functions

| Function | When it is called | What to return |
|---|---|---|
| `EXTPlayerOnAdd(%player)` | a player has passed the entry checks | 1 to go on; 0 stops the rest of the entry (welcome message and so on) |
| `EXTPlayerOnRemove(%player)` | a player leaves, unless the connection dropped | |
| `EXTMissionStart()` | first join or first vehicle of a map | |
| `EXTOnMissionPreLoad()` | map load | |
| `EXTOnMissionEnd()` | map end | |
| `EXTVehicleOnAdd(%vehicle)` | every new vehicle, AI too, unless the rack limit destroys it | |
| `EXTPlayerScore(%a)`, `EXTTeamScore(%a)` | the scoreboard asks (not in CTF) | the score, or 9999 for the package's own |
| `EXTRules()` | the rules text is written | the text, or `""` for the standard one |
| `EXTcode()` | an admin sends any code but the password | 0 to 4, as above |
| `EXTServerRestart(%player, %code1 ... %code10)` | before a restart by key, not at the end of the map list | 1 to allow it, 0 to stop it |

These are called with the callback of the same name. They have nothing to return:

- `EXTVehicleOnDestroyed(%destroyed, %destroyer)`
- `EXTVehicleOnAttacked(%attackee, %attacker)`
- `EXTVehicleOnScan(%scanned, %scanner)`
- `EXTStructureOnScan(%scanned, %scanner)`
- `EXTVehicleOnTargeted(%targeted, %targeter)`
- `EXTVehicleOnArrived(%vehicle, %where)`

**`EXTVehicleOnAdd()` and `EXTVehicleOnScan()` do not work while the SuperScanner is on.** See
[Known problems](#known-problems).

To find out in a script whether the package is loaded, test `$RocksVersion`: it is empty when it is not.

<details>
<summary>Evidence and details</summary>

- `EXTcode()` is called as `EXTcode(%admin, %player, %vehicle, %code, %code1 ... %code10)`, before the package's own
  codes are looked at.

</details>

## Techniques worth knowing

Three ideas from `RocksServerAdmin.cs` that you can use in scripts of your own.

### Check on the server who is asking

Any player can send a command to the server, so the server must check the sender. `remoteRocksRemote()` first compares
the code with the password. Then it refuses everyone whose player ID does not carry `.admin`:

```
	if (!%player.admin) {
		say (%player, 0, "\tYou do not have Admin Access.");
```

`.admin` is a **dot-operator variable**: a value attached to one player. Only the server sets it.

### Measure a ping by a round trip

The server notes the time, sends something to the player, and waits for it to come back. The player needs no script:

```
	%player.pingStart = getSimTime();

	remoteEval(%player, "eval", "PingReturn", %admin);
```

### Keep settings over a restart

A script's globals are lost when the server ends. So the package writes them to a file, `RocksAutoConfig.cs`, with
`fileWrite()`. At the next start it reads them back with `exec()`.

It then overwrites the file with the normal settings at once. So a skirmish that fails to load is not tried again.

<details>
<summary>Evidence and details</summary>

- Rock credits GotLag? for the ping pair. The remote name `eval` turns into `remoteEval` on the client, which sends
  `PingReturn` straight back.
- The settings file is read back and overwritten by `RocksAutoConfigInit()`.

</details>

## Known problems

All were read in the code. The biggest trap has its own part above:
[maps that switch the entry check off](#a-map-with-its-own-playeronadd). Rock also warns of it.

### When you run a server

- **The scanner bans for any vehicle or part it does not know.** It knows only the vehicles that `RocksAllowAll()` can
  enable. If your server has others, set `$RocksSuperScan` to `FALSE`.
- **Without a password file the password is a random number from 1 to 10000.** Wrong tries are announced to admins who
  are present, but neither counted nor logged. Always set a long password.
- **Alt-b alone is weak.** Use Alt-Shift-B too.
- **A name with a backslash or a quotation mark can break the ban list.** Names are written to it unchanged, and a bad
  line stops the file from loading from there on. Look at the list after adding a player with such a name. The manual
  says to double a backslash (`\\`).
- **The ban form `AIP` from the manual does not work as described.** Its name is ignored, so it bans by address alone.
  Write `BIP`.
- **A refused skirmish restart gives you no reason.** Check `RocksSkirmish.cs`. The map's `.cs` must be in the server's
  `multiplayer` folder.
- **A CTF server shows the team deathmatch rules.** To change that, set a text in `EXTRules()`, or in the map's
  `onMissionLoad()`.
- **ATR scoring does nothing in CTF.** Neither do score extensions.

### When you write extensions

- **`EXTVehicleOnAdd()` and `EXTVehicleOnScan()` are lost while `$RocksSuperScan` is true.** Turn the scanner off, or
  add your code to `RocksScanner.cs`.
- **`EXTPlayerOnAdd()` returning 0 does not kick the player**, although the comment in `ExampleTDMExt.cs` says so. Call
  `kick()`.
- **Do not load `DF_RemoteLib.cs` as well.** It also defines `remotePingReturn()`, with the parameters the other way
  round.

<details>
<summary>Evidence and details</summary>

- `AIP`: 4.2's code tests for `BIP:` (line 2338); 3.2 tested for `AIP:`. In 4.2 an `AIP` entry gets the plain address
  comparison.
- Lost extension functions: `RocksScanner.cs` defines both and is loaded later than your file.
- The scanner also does not check weapon sizes as meant. Line 1400 of `RocksScanner.cs` reads the size with `%compID`,
  the last component's ID, in place of `%weapID`.
- CTF rules: `RocksRules()` knows only DM and TDM.
- The random password is made in `RocksPasswordInit()`.
- Names in the ban list: the package does not double a backslash, nor does it treat quotation marks.
- Alt-b uses the game's own ban. The game forgets it when the server restarts [C], and it is no lasting ban. For that,
  use the ban list, or block the player's IP address in the server's firewall.
- Skirmish restart: `RocksServerRestart()` sends the reason to `%admin`, which is empty there.

</details>

## The RAK Pack

Rock's Access Key Package was a separate download. It lets chosen players in although their address is blocked. **No
copy was available for this page**, so what follows is from two web pages about it.

Bans by address did not hold against AOL users. With the pack, the server blocks their addresses and lets in the
players to whom the admin has sent a key.

- **Only the server needs the pack.** A player with a key needs "a couple of small files".
- **A RAKWizard makes the keys.**
- **It works with or without the admin package.** To use it with the package, set `$RAKeyEnable` to `TRUE`.

<details>
<summary>Evidence and details</summary>

- The two pages: the rockshq.com download page (version 1.0) and a download list on ssgameserver.com (1.3, added
  8 June 2004).
- Rock describes it as "a script implementation of a simplified RSA Crypto-Key System using the Diffie-Hellman
  algorithm".
- With `$RAKeyEnable` true the admin package execs `scripts\RAKcfg.cs`, if it exists. It calls `RAKeyCheck(%player)` for
  each player who has passed the other checks.

</details>

## Credits and sources

The package is by **Rock**. Rock credits:

| Who | For |
|---|---|
| Com. Sentinal [M.I.B.] | the scripting tutorial |
| Orogogus | the web site |
| the NUTS/NoBS people, Barak and KnifeEdge | several admins at once |
| GotLag? | the ping |
| GroundPounder | map shuffling |

The rack limit is Rock's rewrite of a script whose author Rock did not know.

<details>
<summary>Evidence and details</summary>

Read for this page:

- all scripts and documents of `rocksserveradmin.zip` (4.2)
- from `RocksServerAdmin.zip` (3.2): the main script's code against 4.2, and the settings, key, skirmish and example
  files
- `DM_Cybrid_Core.cs` and the calls in the nine other maps
- `DF_RemoteLib.cs` (one function)
- the web pages
- stock libraries, server files and maps

</details>

## How we know

Everything here was read in the scripts and in Rock's documents, not checked in a running game. The tags in the folded
blocks mean:

| Tag | Known from |
|---|---|
| none, or [C] | community scripts and documents: here, mostly Rock's own |
| [S] | the scripts that came with the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

The [E] facts are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
