# InstantAI (IAI)

InstantAI fills the teams of a Starsiege server with computer pilots. It was made by [OF] Pincushion. It needs no
change to the maps: ordinary team deathmatch and capture the flag maps work as they are, says its manual.

**To put it to use:** you unpack a zip into your game folder and copy one file, `stdlib.cs`. To stop using it, you
remove that file again. The steps are in [Installing and running](#installing-and-running).

One version is known: 1.0, first released on 14 September 2001. This page is based on its manual, `iai.html`, and on
its scripts. **Nothing on it was checked in a running game.**

## Before you start

- Only the server installs it. Players install nothing.
- It is made for team deathmatch and capture the flag. The author expects trouble on maps that already have computer
  pilots, such as WAR and Overrun maps.
- It takes over some of the map's own functions. Read [What it does to a map](#what-it-does-to-a-map) before you use
  it on a map with special rules.
- **Switch it off before you play the campaign or a training mission.** It replaces functions that those missions
  need. See [Known problems](#known-problems).
- The author warns that a server crash, "usually after a few map cycles", is not uncommon.

**Words used on this page**

| Word | Meaning |
|---|---|
| AI | a vehicle driven by the computer |
| TDM, CTF | team deathmatch, capture the flag |
| dedicated server | a server started on its own, with nobody playing on it |
| console | where you type commands |
| stock | as it came with the game |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| callback | a function that the game calls for you. `vehicle::onAdd()` is called when a vehicle arrives |
| drop point | a place on the map where vehicles arrive |
| pilot | the settings that decide how an AI aims, looks and reacts |
| artillery | slow guns with a very long range |
| LTADS | a vehicle component: with it a player can point artillery at a target |
| scan | to examine another vehicle with your sensors |

### How to read this page

You can skip **Evidence and details** on a first read.

**On this page**

1. [What it does](#what-it-does)
2. [The files](#the-files)
3. [Installing and running](#installing-and-running)
4. [Settings](#settings)
5. [Choosing the vehicles](#choosing-the-vehicles)
6. [Which maps it works on](#which-maps-it-works-on)
7. [What it does to a map](#what-it-does-to-a-map)
8. [Techniques worth knowing](#techniques-worth-knowing)
9. [Known problems](#known-problems)
10. [Credits and sources](#credits-and-sources)
11. [How we know](#how-we-know)

## What it does

### Filling the teams

You choose a team size; it is 12 unless you change it. InstantAI then works like this:

1. It waits until the first player drops into the map.
2. It counts the players and the AI of each team in use.
3. Each team that is too small gets one AI, at one of its drop points.
4. Five seconds later it counts again, and so on until the map ends.

So an empty team of 12 takes about a minute to fill. A destroyed AI is replaced in the same way, without end.

- **Players count.** With a team size of 12 and two players on the team, it adds ten AI.
- **Nobody is sent away.** If a player joins a full team, the team is one too large until an AI is destroyed.
- **Players cannot give the AI orders.** Pointing the artillery is the one exception.
- **An AI teammate counts as a teammate.** A player who destroys one is destroyed in turn, and kicked the second time.

<details>
<summary>Evidence and details</summary>

- All of "What it does" is from `iai.cs` 1.0 [C], unless a line says otherwise.
- `vehicle::onAdd()` starts it: for a player's vehicle it calls `IAI::Initialize()`, and if that returns 1,
  `IAI::Daemon()` (lines 434-441). `IAI::Initialize()` returns 1 only once in a map, because it stops when
  `MissionGroup/AIGroup` exists.
- `IAI::Daemon()` (lines 384-398) counts, schedules `IAI::SpawnAI()` for each team below its size, and schedules
  itself 5 seconds later. The teams get their AI 1, 2, 3 and 4 seconds after the count: yellow, blue, red, purple.
- A team's size is `$IAI::TeamSize` if the server allows the team (`$server::AllowTeamRed` and the like), else 0.
- A player is counted by `getTeam()` of the player ID, whether they drive a vehicle at that moment or not.
- `IAI::SpawnAI()` makes the vehicle, gives it a pilot, puts it in the group, sets its team and calls `redrop()`.
- The punishment is the stock `antiTeamKill()` [S]. It never kicks the hosting player.
- Waiting for a player fits the game: AI act only after the first player has dropped in [R, 1.004].

</details>

### What the AI are told to do

- **In TDM** all AI guard one point: the middle of the drop points of the teams in use. A beam of light marks it.
- **In CTF** each team's AI guard a square path around their own flag. Beams mark the flags.

They do not carry flags. The manual says that they "don't work very well in CTF".

What an AI does while it guards, how it picks a target and what its pilot values mean is in [`AI_PILOTS.md`](../AI_PILOTS.md).

<details>
<summary>Evidence and details</summary>

- `IAI::OrderAI()` runs 1 second after the AI is made: `order(%vid,clear,true)`, `order(%vid,speed,high)`, then
  `order(%vid,guard,%xid)`. In TDM `%xid` is the group `IAICenterPath`, in CTF `IAIPath0` to `IAIPath3`.
- `IAI::MakeSquarePath()` makes such a group: four path markers, 60 m from the centre along each axis.
- **The pilots** come from `iai/p/Drone.cs`. They are all alike and named "Drone #1", "Drone #2" and so on: skill
  2.0, accuracy 0.9, aggressiveness 2.0, activateDist 3000, deactivateBuff 200, targetFreq 2.0, trackFreq 0.2,
  fireFreq 0.1, LOSFreq 0.2, orderFreq 4.0. Their ids start at 28.

</details>

### Artillery

The first three AI of each team are artillery. They choose their own targets, or a player points them:

1. Carry an LTADS.
2. Target an enemy.
3. Spot them. The author gives the default key as S.

All artillery of your team is then ordered to attack that target. The target, if it is a player, gets a warning.

<details>
<summary>Evidence and details</summary>

- The steps are from the head of `LTADS.cs` [C]. The orders are in its `vehicle::onSpot()`.
- `param.cs` says that artillery is "in addition to" the team size. The code counts it in: `IAI::CountAI()` adds
  every AI, artillery too, to the number that is compared with the team size. A team of 12 has 3 artillery and 9
  others.
- `arty.cs` makes Rebel Artillery, vehicle type 137. Two more lines, for Cybrid Artillery (90) and Nike (133), are
  switched off with `//`.
- When a gun runs out of ammunition, `vehicle::onMessage()` in `LTADS.cs` reloads it. With `$IAI::EnableLTADS` at 0
  that file is not loaded, and the guns have only the small refill at each count.
- `iai.cs` leaves `LTADS.cs` out on one map, `CTF_City_of_Snipers`, the map by M1A2K that first showed the LTADS in
  multiplayer.

</details>

### Repairs

- **A little for everyone.** At each count, every player and every AI is repaired and reloaded a little.
- **Scan a teammate** to repair and reload them more. This works on AI too.

## The files

They come in `iai10.zip`. They are not included with this page. The zip unpacks to a folder `iai` and one server
file.

| File | What it is |
|---|---|
| `iai/iai.html` | the manual |
| `iai/stdlib.cs` | the stock file with one added line; it goes into the game folder |
| `iai/iai.cs` | the main script |
| `iai/param.cs` | the settings and their defaults |
| `iai/arty.cs`, `iai/LTADS.cs` | the artillery, and pointing it with an LTADS |
| `iai/dpscram.cs` | mixes the drop points |
| `iai/clone.cs` | saves players' vehicles for the AI to use |
| `iai/stats.cs` | statistics for each vehicle |
| `iai/p/Drone.cs` | the AI pilots |
| `iai/v/` | the choices and lists of AI vehicles |
| `iai/obj/` | 47 saved vehicles and one path marker |
| `Server_IAI.cs` | a ready server file; it stays in the game folder |

The manual also names a skin pack for players. It is optional, and it is not in this zip.

<details>
<summary>Evidence and details</summary>

The head of `iai.cs` is dated 11 September 2001; the manual's history gives 14 September 2001 for the first release.

To see whether you have the same files, compare their sha256 checksums:

```
4e5190bf363768dcb6eb92f77629ce76f8d0782432b755e5c34edbf3dda1f37c  iai/iai.cs      1.0
1ed29e9bcc37bb08891dd70cde98b97c6dc2918e72c88db64043510487361b85  iai/param.cs
5a834662e5c932370eafe92cff746bc1f5b589109ec2193b274ad544ef8f96bd  iai/stdlib.cs
9a06b6c5a92632064f73ef3082296689186925f7d39eebd206729f08ef282c59  iai/p/Drone.cs
18fd8082951beeccb169282b6becc5cf45ec599b11baa3e53817ba12ae72bcd5  Server_IAI.cs
2ea471fb353fb1b85ad8ee51a35b13a4e46900f58539f76062d34bd01ea9a46a  iai/iai.html
```

`iai/stdlib.cs` was compared with the stock file of 1.004. Apart from the added line, only one stray letter at the
very end differs. Another stock copy of the file has that letter too.

</details>

## Installing and running

The game reads `stdlib.cs` once, when it starts. It normally takes the copy inside `scripts.vol`. A loose copy in
the game folder is used instead. That is how InstantAI gets in.

### Switch it on

1. Look in your game folder for a `stdlib.cs`. If there is one, another mod uses it: go to [If you already have a
   stdlib.cs](#if-you-already-have-a-stdlibcs).
2. Unpack `iai10.zip` into the game folder. You get the folder `iai` and `Server_IAI.cs`.
3. Copy `iai\stdlib.cs` into the game folder.
4. Choose your [settings](#settings).
5. Restart the game or the server.

It is now on for **every** server you run from this folder, games you host from the menu included. In a game from the
menu, choose team play. It is also on in the campaign, so switch it off before you play that.

### If you already have a stdlib.cs

Do not replace it. Add one line to it instead:

1. Make a backup of your `stdlib.cs`.
2. Open it in Notepad and find `function loadMission(%mission)`.
3. Put this line at the end of that function, just before its closing `}`:

   ```
   exec("iai\\iai.cs");
   ```

4. Restart the game or the server.

**The place matters.** The line must come after everything else in the function. InstantAI's functions then replace
the map's functions of the same name.

### Switch it off

1. Delete `stdlib.cs` from the game folder, or rename it, for example to `stdlib_DISABLED.cs`. If you added the line
   to a file of your own, remove the line instead.
2. Restart the game or the server.

The `iai` folder may stay; nothing loads it any more. If your own server file has the line `exec("iai\\param.cs");`,
remove that too.

<details>
<summary>Evidence and details</summary>

- The steps are from `iai.html` [C]. The checks, backups and restarts are added here.
- The end of `loadMission()` in the zip's `stdlib.cs` [C]:

  ```
     initScoreBoard();
     onMissionLoad();
  	$ME::Loaded=false;
     exec("iai\\iai.cs");
  }
  ```

- `console.cs` runs `stdlib.cs` once, at start-up [S]. That is why a restart is needed both ways.
- A loose file is used in place of the one in the `.vol` [R; [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), section 1].
- Which version of the game InstantAI needs is not stated.

</details>

### On a dedicated server

You can use the server file that comes with it:

1. Open `Server_IAI.cs` in Notepad.
2. **Change `$server::Password`.** Players must type it to join. It is set to `yourpassword`. For an open server,
   make it `""`.
3. **Change `$TelnetPassword` too.** It guards the server's console, which the file opens to the network on port
   29001. Don't want that access? Put `//` in front of the `$TelnetPassword` and `$TelnetPort` lines.
4. Give the server a name in `$server::Hostname`.
5. Choose `"TDM"` or `"CTF"` for `$IAI::GameType`.
6. Choose the teams and the maps. Blocks that begin with `if (1)` are on, those with `if (0)` are off.
7. Start the server:

   ```
   Starsiege.exe -s Server_IAI.cs
   ```

**With a server file of your own,** the manual asks for one added line, `exec("iai\\param.cs");`. You can set any
`$IAI::` setting in the same file. Add `$IAI::GameType` as well.

<details>
<summary>Evidence and details</summary>

- In a TDM server file the teams are red and blue as shipped; in CTF they are blue and purple.
- As shipped, the name is made from `$Location` of the stock `serverLocation.cs`, such as `US: TDM`.
- `setAllowedItems()` at the end of the file says which vehicles and parts the players may use. It does not limit the
  AI.
- The file allows 4 players and ends a map after 20 minutes. It puts the maps in a random order at each start
  (`$server::AutoShuffle`).
- Its map list uses `$MVMap[]`, which the end of the file copies into the usual `$MissionCycling::Stage` list.
- `$TelnetPort` and `$TelnetPassword` open the server's console to a telnet program [S, a comment in `console.cs`].
- Without `$IAI::GameType` the script guesses: see [Known problems](#known-problems).

</details>

### Personal data

InstantAI adds no names or addresses to a log. The game's own log stays as it was, with one change: it no longer
notes who **joins** a TDM game. It still notes who destroyed whom, with the players' names and network addresses.

<details>
<summary>Evidence and details</summary>

- Stock `player::onAddLog()` and `vehicle::onDestroyedLog()` write each player's `getName()` and `getConnection()`
  [S, `missionStdLib.cs`]. InstantAI's `player::onAdd()` leaves the first call out; its `vehicle::onDestroyed()` keeps
  the second.
- With `$IAI::Stats` at 1 the log also gets a table of the AI's vehicles. It holds no names of players.

</details>

## Settings

Change the defaults in `iai\param.cs`. On a dedicated server, set them in the server file: a value set there wins.

| Global | Default | Meaning |
|---|---|---|
| `$IAI::TeamSize` | 12 | vehicles in each team, players and AI together; 0: no AI, but [its functions stay](#with-the-team-size-at-0) |
| `$IAI::ArtyPerTeam` | 3 | how many of a team's AI are artillery |
| `$IAI::EnableLTADS` | 1 | 1: players can point the artillery with an LTADS |
| `$IAI::VehicleFile` | `"All"` | which vehicles the AI drive: see [Choosing the vehicles](#choosing-the-vehicles) |
| `$IAI::PilotFile` | `"Drone"` | the file in `iai\p\` with the pilots; there is only this one |
| `$IAI::ScrambleDropPoints` | 0 | 1: mix the drop points of the four teams |
| `$IAI::AIReloadTrickle` | 1 | ammunition for each AI at each count |
| `$IAI::AIHealTrickle` | 150 | repair for each AI at each count |
| `$IAI::HumanReloadTrickle` | 1 | ammunition for each player at each count |
| `$IAI::HumanHealTrickle` | 150 | repair for each player at each count |
| `$IAI::ScanReload` | 1 | ammunition for a scanned teammate |
| `$IAI::ScanHeal` | 700 | repair for a scanned teammate |
| `$IAI::PathBeam` | 1 | 1: show the beams |
| `$IAI::ModifyHostname` | 1 | 1: add ` IAI` and the number of places to the server's name |
| `$IAI::Stats` | 0 | 1: statistics; "Buggy", says the author |
| `$IAI::CloneConfigs` | 0 | 1: save players' vehicles instead of adding AI |
| `$IAI::GameType` | not set | `"TDM"` or `"CTF"`; it is not in `param.cs` |

### An example

For a server file, with six vehicles in each team, no artillery and no repairs at each count:

```
$IAI::GameType = "TDM";
$IAI::TeamSize = 6;
$IAI::ArtyPerTeam = 0;
$IAI::EnableLTADS = 0;
$IAI::AIHealTrickle = 0;
$IAI::HumanHealTrickle = 0;
exec("iai\\param.cs");
```

### How many AI?

The team size counts for each team, so two teams of 12 make 24 vehicles. The author: "If clients lag this number is
probably too large." Most of the author's tests had one or two players and 20 to 24 AI; the largest had 32 AI.

### Changing a setting while the server runs

There are no commands for players. An operator can type in the server's console:

| Type this | What happens |
|---|---|
| `$IAI::TeamSize = 6;` | counts from the next map |
| `$IAI::TeamSize = 0;` | no more AI are added; those on the map stay until it ends |
| `$IAI::HumanHealTrickle = 0;` | counts from the next count on; the same for the other repair settings |
| `IAI::SetVehicleFile("Limited");` | new AI use that choice at once |

An edit of `param.cs` counts only after a restart.

<details>
<summary>Evidence and details</summary>

- Defaults and meanings: `param.cs` [C]. The amounts are what the script hands to `healObject()` and
  `reloadObject()`.
- Each line of `param.cs` has the form `if ($IAI::TeamSize == "") $IAI::TeamSize = 12;`. A value that is already set
  stays, from map to map. That is why an edit waits for a restart.
- Not known: whether the game takes a 0 set earlier as "not set" in such a test. If something you set to 0 in the
  server file comes back on, set the 0 in `param.cs`.
- `IAI::Initialize()` works out the team sizes once in each map. `IAI::Daemon()` tests `$IAI::TeamSize <= 0` at each
  count and stops for the rest of the map.
- The number in the server's name is the team size times the number of teams, such as `IAI24`.
- The last table is read from the code. The manual does not describe changes from the console.

</details>

## Choosing the vehicles

`$IAI::VehicleFile` names a file in `iai\v\`:

| Value | Vehicles |
|---|---|
| `"All"` | 47 saved vehicles with all kinds of weapons |
| `"Limited"` | 36 of them: "no missles, sguns, etc." |
| `"Hero"` | Prometheus, three named characters' vehicles, the bike and the bus |
| `"Promie"` | only Prometheus |
| `"Bus"` | only the Magic Bus |
| `"Flyer"` | aircraft; they attack nothing and look right only in a game hosted from the menu |
| `"Bike"` | **broken:** see [Known problems](#known-problems) |

### Make your own list

1. Copy `iai\v\ListAll.cs` over `iai\v\ListLimited.cs`. Keep a backup of the old one.
2. Open the copy in Notepad and delete the lines of the vehicles you don't want.
3. Leave the first two lines and the last line as they are.
4. Set `$IAI::VehicleFile` to `"Limited"`.

**Every vehicle in a list must have its file in `iai\obj\`.** The author stresses this.

### Add vehicles of your own

1. Set `$IAI::CloneConfigs` to 1 in `iai\param.cs`.
2. Copy `iai\v\ListAll.cs` into the game folder.
3. Start the game, create a server from the menu on any map, and join it.
4. Build a vehicle and drop in with it. A new kind is saved and added to the list. Repeat this for each vehicle.
5. Leave the game and set `$IAI::CloneConfigs` back to 0.
6. Move `ListAll.cs` from the game folder back to `iai\v\`, and the new `.dat` files to `iai\obj\`.

No AI are added while this is on. It does nothing on a dedicated server.

<details>
<summary>Evidence and details</summary>

- Both procedures are from `iai.html` [C]; the code is `clone.cs` and `IAI::RandomVehicle()`.
- A vehicle's name in the list is also its file name: the vehicle, its weapons, its components, joined with `-`.
- All 47 names in the two lists have their file in `iai/obj/`.
- `Hero.cs` warns: "Do NOT attempt to use Drone vehicles. They cause crashes".
- `param.cs` also shows `"Arty"` as a choice, but the zip has no `iai/v/Arty.cs`.

</details>

## Which maps it works on

**The short rule:** ordinary TDM and CTF maps. The author tested the stock deathmatch maps with TDM and says they
"work wonderfully". Plain deathmatch was not tested: "maybe it works, likely it doesn't".

A map needs these objects in its `.mis`:

| Game | What must be there |
|---|---|
| both | drop points for each team in use, in `MissionGroup/DropPointGroup1` to `DropPointGroup4` |
| CTF | the flags, such as `MissionGroup/blueBase/blueFlag` |

The numbers stand for yellow (1), blue (2), red (3) and purple (4). A map script needs no line for InstantAI.

- **Choose teams that the map has.** `DM_City_on_the_Edge` has team drop points only for blue and red. The stock CTF
  maps have only blue and purple.
- **Choose open ground.** The author says AI get stuck on very uneven ground and between close objects, and use no
  ramps.
- **Few drop points in the four groups?** Then leave the scrambling off.

<details>
<summary>Evidence and details</summary>

- Read in the maps: 15 of the 16 stock `DM_` maps have all four groups filled, with 7 or 8 points in each. The
  exception has 10 points in groups 2 and 3. All six stock `CTF_` maps have filled groups 2 and 4 and the two flags
  [S].
- `IAI::MakePaths()` finds the middle by averaging the points of the teams in use. Without any it prints `IAI: No
  DropPointGroup objects?`. The AI then get no guard order (`No orders for ...`).
- The scrambling, `IAI::DPScramble()`, takes the points of all four groups, whether the teams play or not. A map's
  plain `DropPointGroup` is left alone.
- InstantAI switches itself off in the mission editor and during `MapVote.mis` (`IAI::IsDisabled()`).

</details>

## What it does to a map

`iai.cs` is loaded after the map, so **its functions replace the map's functions of the same name**.

| Callback | What InstantAI's version does | What is lost |
|---|---|---|
| `player::onAdd()` | tells the player about InstantAI | the map's welcome text; in TDM the log line of the join |
| `vehicle::onAdd()` | starts the filling, then does what the stock library does | the map's own lines |
| `vehicle::onDestroyed()` | removes the AI's wreck, then does what the stock library does | the map's own scoring, messages and respawns |
| `vehicle::onScan()` | repairs a teammate | anything the map does on a scan, such as its text |
| `vehicle::onSpot()`, `vehicle::onMessage()` | point and reload the artillery | the map's own use; only while the LTADS setting is on |

On most stock TDM and CTF maps little is lost, because the stock libraries' lines were copied in. A map with its own
economy, lives, teams or duels loses those parts.

**Two stock maps lose a rule:** `CTF_Stab_n_Grab` and `CTF_Titanic_Assault`. They put Human vehicles on the blue team
and Cybrid ones on purple. With InstantAI on, they no longer do.

**What stays:** the scoreboard, `onMissionStart()`, the pads, the triggers, and functions for buildings and turrets.

<details>
<summary>Evidence and details</summary>

- `iai.cs` lines 434-446 and 599-653; `LTADS.cs` for the last row.
- The copies are `IAI::DMvehicleonAdd()` and `IAI::DMvehicleonDestroyed()` from `DMstdLib.cs`, and
  `IAI::CTFvehicleonAdd()` and `IAI::CTFvehicleonDestroyed()` from `CTFstdLib.cs`. `$IAI::GameType` decides which
  runs.
- They still log each destroyed vehicle, show the death message and punish team kills.
- Stock `DMstdLib.cs` calls `player::onAddLog()` when a player joins; InstantAI's `player::onAdd()` does not. Stock
  `CTFstdLib.cs` has no such call either [S].
- The two maps with the Human and Cybrid teams do this in a `vehicle::onAdd()` of their own [S]. `Server_IAI.cs`
  leaves both out of its map list.
- Functions with a class in front, such as `Pad::vehicle::onAdd()`, have other names and are not replaced.
- **Score.** "No score is kept for AI", says the manual. In CTF the script gives a player a kill for an AI of
  another team too (`genericKills`).
- An AI that destroys a teammate apologises 6 seconds later: "Whoops, sorry about that".

</details>

### Maps that have AI of their own

InstantAI does not look for them. From its code:

- **They are extra.** The map's AI are not counted, so you get them and the full teams.
- **Their respawning may stop.** That happens if the map brings them back in `vehicle::onDestroyed()`, which is
  replaced.
- **Their wrecks vanish** after one second, like those of InstantAI's own.
- **Pilot numbers can clash.** InstantAI makes pilots from id 28 up. A map may use the same ids.
- **A map with a group named `AIGroup`** gets no InstantAI at all. The script takes it for its own.

To leave such a map alone on a **dedicated server**, you can put a condition in front of the line in `stdlib.cs`.
This is a suggestion made here, not the author's:

```
if ($server::Mission != "WAR_Martian_Standoff") exec("iai\\iai.cs");
```

Write the map's name exactly as in your map list, capitals included. In a game from the menu this is not enough: the
counter of the map before it goes on and adds AI. There, restart the game and choose that map first.

### Other mods on the same server

**A mod that works through one of these callbacks stops working.** A ban tool is the case to know: [QBan](QBAN.md),
by the same author, checks players in `player::onAdd()`. With InstantAI on, nobody is checked. To mend that, add
QBan's line to the function near the end of `iai.cs`:

```
function player::onAdd(%pid) {
	if (!Qcheck(%pid)) return;
	IAI::PlayerOnAdd(%pid);
}
```

This is a suggestion made here. It needs QBan to be loaded; without it, the welcome text would be lost.

**MapVote**, also by this author, has players choose the next map. InstantAI adds no AI there, but it replaces two of
MapVote's functions. Voting by a scan, the instructions and the countdown are then gone. Voting by a shot stays.

The same goes for lines of your own: a map script cannot take these callbacks back, so put the lines into `iai.cs`.

## Techniques worth knowing

This section is for people who write scripts.

### A counter that repeats itself

The refill does not follow each death. One function counts every five seconds and adds what is missing. From
`iai.cs`:

```
	for (%tid=0;%tid<4;%tid++)
		if (($IAI::NHuman[%tid]+$IAI::NAI[%tid]) < $IAI::MaxPlayers[%tid])
			schedule("IAI::SpawnAI("@%tid@");",%tid+1);
	schedule("IAI::Daemon();",5);
```

One missed or doubled event cannot upset it, because each round counts afresh. And since a team gets one AI at a
time, a crowd does not arrive at the same drop points at once.

### Everything it makes goes into the map's group

```
	%id = newObject("AIGroup",SimGroup);
	addToSet("MissionGroup",%id);
```

The game deletes `MissionGroup` at each map change, and the AI in it with it. The group also answers two questions:
`getNextObject()` walks through all AI, and "does the group exist?" means "have we started yet?".

### Defaults that give way

```
if ($IAI::TeamSize == "") $IAI::TeamSize = 12;
```

`param.cs` sets a value only where none is set. So a server file can decide first, and the file can be loaded for
every map without undoing that.

### Vehicles from files

`storeObject()` saves a player's vehicle with all its weapons. `loadObject()` makes a new one from the file:

```
	%vid = loadObject(%objname,%ofn);
```

This is how the AI get full loadouts of a player's design. `clone.cs` holds the saving, `IAI::RandomVehicle()` in
`iai.cs` the loading.

### Many pilots from one loop

`Drone.cs` builds the text of each pilot block, one line at a time, and runs it with `eval()`:

```
	%cmd = "Pilot P"@%i@" {";
	%cmd = %cmd@"id="@%i@";";
```

So each AI has a pilot, and a name, of its own.

<details>
<summary>Evidence and details</summary>

- All quotes are from the files named, by [OF] Pincushion [C]. `clone.cs` is mostly Orogogus's code.
- `loadMission()` deletes `MissionGroup` first [S, `stdlib.cs`]. On a dedicated server it also cancels every
  scheduled call, so the old counter ends.
- `IAI::PilotAssign()` keeps a list of which pilot is taken; `IAI::PilotRelease()` frees one when its AI is
  destroyed.

</details>

## Known problems

### In the campaign and in training

**Switch InstantAI off before you play them.** The game loads these missions with `loadMission()` too, so `iai.cs`
replaces their functions as well. In the Human mission `HA1.cs` the game then no longer notes that you were
destroyed. The other missions lose other parts.

### Stated by the author

- The server may crash, usually after a few map cycles. Players sometimes lose the connection when a new map starts.
- The AI are poor at CTF. They often ignore an enemy without weapons, yet attack inactive enemy turrets.
- Statistics (`$IAI::Stats`) are "Buggy". In the code, they also send a test message to all players at each kill by
  an AI.

### With three or four teams

**The script makes too few pilots.** It counts the teams that are *not* allowed. With two teams that gives the right
number, by luck. With four teams there is a single pilot, and every AI is "Drone #1". The console then shows `IAI:
BUG PilotAssign`.

To mend it, take out the `!` in these four lines at the top of `iai\p\Drone.cs`:

```
if (!$server::AllowTeamYellow) %nteams++;
if (!$server::AllowTeamBlue) %nteams++;
if (!$server::AllowTeamRed) %nteams++;
if (!$server::AllowTeamPurple) %nteams++;
```

This is a suggestion made here; it was not tried.

### With the vehicle choice "Bike" or "Arty"

No AI but artillery arrive, and the console shows `IAI: Bad object!`. `Bike.cs` lacks a `)`. The mended line:

```
	return(newObject(%objname,Tank,138)); // Pouncer Assault Bike
```

For `"Arty"` there is no file in the zip.

### When you switch between TDM and CTF

**The game type is chosen once, on the first map, and then kept.** If you play a CTF map after a TDM map, InstantAI
goes on with the TDM rules. On a stock CTF map the flags then never appear, because the lines that show them do not
run.

- On a dedicated server, set `$IAI::GameType` and run only maps of that type.
- In a game from the menu, restart the game before you change the type.

### With the team size at 0

**The AI are gone, but InstantAI's functions still replace the map's.** Without `$IAI::GameType` it does not even
choose the rules of play. On a stock CTF map the flags then never appear.

- For good, [switch it off](#switch-it-off) instead.
- For a while, set `$IAI::GameType` to the type of your maps.

### In CTF, a flag may disappear

The stock rules hide a team's flag when the team has no vehicle left. InstantAI's count for this can go wrong,
because an AI is counted before it has a team. If a flag is gone although its team is there, this is a possible
cause.

### Scrambled drop points

Only the places are exchanged. The directions the vehicles face are not.

<details>
<summary>Evidence and details</summary>

All read in the code [C], unless another tag is given.

- **Campaign.** 33 of the 35 stock campaign missions define at least one of the replaced functions [S]. `HA1.cs` has
  `vehicle::onAdd()`, which stores the player's vehicle ID, and `vehicle::onDestroyed()`, which marks the mission as
  failed. Not run.
- **Pilots.** The number is teams not allowed times `$IAI::TeamSize`, plus 1. With the default size: one team
  allowed, 37; two, 25; three, 13; four, 1. When none is free, `IAI::PilotAssign()` hands out the first, id 28,
  again.
- **Bike.** The syntax error loses the function `IAI::VehicleCreate()`, so `IAI::SpawnAI()` gets no vehicle. The
  same happens when the file is missing.
- **Game type.** `IAI::Initialize()` tests `$IAI::GameType == ""`, then `dataRetrieve(0,"blueFlagCount")`, a value
  that, of the stock files, only `CTFstdLib.cs` stores. Nothing empties `$IAI::GameType` again.
- **Flags that never appear.** `initGlobalVars()` of `CTFstdLib.cs` hides all flags at the start [S]. The CTF version
  of `vehicle::onAdd()` shows a team's flag when a vehicle arrives; the TDM version does not. With the team size at 0,
  `IAI::Initialize()` returns before it chooses a type, so neither version runs.
- **A flag that disappears.** `vehicle::onAdd()` runs inside `loadObject()`, before that returns [R, 1.004, 1.003r and
  1.000]. `IAI::SpawnAI()` calls `setTeam()` only afterwards. So `adjTeamCount(%team, 1)` does not get the AI's later
  team, while `adjTeamCount(%team, -1)` at its end does. Below 1, `setFlag(%team, false)` hides the flag. The next player
  of that team to drop in shows it again. Not run.
- **Scrambling.** `IAI::DPScramble()` stores the directions in `%r0` and `%r1` but passes `%rot0` and `%rot1`, which
  are never set.
- **Games from the menu.** Scheduled calls are not cancelled at a map change there [S, `stdlib.cs`], so the counter
  of the old map goes on in the new one.

</details>

## Credits and sources

InstantAI was written by **[OF] Pincushion**, who asked that bugs be reported only with a fix. The manual thanks:

- **Captain Eiche**, who urged the author on and helped to test
- **Louis McCrady (Tyranny)** of Dynamix, for the game's AI and for `TDM_TO_YOUR_KNEES.cs`, the first example of AI
  in multiplayer
- **Orogogus**, for "Orogogan Deathmath", the main inspiration, and for most of `clone.cs`
- **GotLag**, for describing `loadObject()`
- **M1A2K**, for the first working LTADS in multiplayer, in the map `CTF_City_of_Snipers`
- **[OF]CatzCradle**, for the skins of the skin pack

<details>
<summary>Files read for this page</summary>

- All scripts and the manual of `iai10.zip`, and the file names in `iai/obj/`.
- Stock `stdlib.cs`, `console.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` and
  `Server_TDM_ALL.cs`; the stock CTF maps and campaign missions.
- `MapVote.cs` of `mapvote05.zip`, by [OF] Pincushion.
- The object lists of the stock `DM_` and `CTF_` maps.

One other script names InstantAI: `DUELS.cs`, signed `{KOD}~Darkstar~HC`, loads `iai\\param.cs` inside its
`vehicle::onScan()`. That sets the settings and starts nothing.

</details>

## How we know

This page was read in InstantAI's scripts and manual; it was not checked in a running game. Line numbers are those
of `iai.cs` 1.0. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly InstantAI's own |
| [S] | a script or map that came with the game |
| [R, 1.004] | a run of that version of the game |

Facts with an [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
