# Hide & Seek (H&S)

Hide & Seek is a game of tag for Starsiege multiplayer. You find another player, scan their vehicle, and it is
destroyed. The script is by Com. Sentinal [M.I.B.]. The maps are by them, Gen. Raven [M.I.B.] and Maj. Stormtrooper
[M.I.B.].

With this page you can run Hide & Seek on a server, repair the faults in its files, and turn a deathmatch map into a
Hide & Seek map.

There is no library. The whole mode is one script of about 140 lines, pasted into each map. The known files are dated
2000 to 2003. **The mod's files are not included with this page,** and nothing here was checked in a running game.

## Before you start

- You need one of the M.I.B. map packs. [The files](#the-files) says which.
- **Before you start a dedicated server, correct one map name in the server file:** see
  [On a dedicated server](#on-a-dedicated-server).
- Take the scripts of 2001 or later. Only those hide the vehicles from radar.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| scan | what the I key does to the vehicle you have targeted |
| tag | here: to destroy a vehicle by scanning it |
| stock | as it came with the game |
| dedicated server | a server started on its own, with nobody playing on it |
| server file | the script with a dedicated server's settings |
| library, `exec` | a script that many maps load, such as `DMstdLib.cs`; the command that loads it |
| callback | a function that the game calls for you, such as `vehicle::onScan()` after a scan |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the game's numbers for a player and for a vehicle. They are not the same |
| drop point | a place in the `.mis` where vehicles arrive |
| pad | a place that repairs or reloads a vehicle that is shut down on it |

**On this page**

- To play and host: [What it does](#what-it-does), [The files](#the-files), [The maps](#the-maps),
  [Installing and running](#installing-and-running), [Settings](#settings), [Known problems](#known-problems)
- To build: [Making a map for it](#making-a-map-for-it), [How it hooks into the game](#how-it-hooks-into-the-game),
  [Techniques worth knowing](#techniques-worth-knowing)
- [Credits and sources](#credits-and-sources), [How we know](#how-we-know)

Skip **Evidence and details** at first.

## What it does

**Everyone hides and everyone seeks, all the time.** The script has no roles: nobody is chosen as the seeker, and
nothing changes when you are tagged.

1. Drop in, as in any deathmatch.
2. Find another vehicle. It is not meant to show on your radar.
3. Target it and scan it with the I key.
4. The scanned vehicle is destroyed at once, whatever its health.
5. You get 3 points, and everyone reads `<name> was tagged by <name>!`.

**Weapons still work.** They destroy vehicles as usual, but the one who shoots gets no points for it.

### Points

| What happens | Points |
|---|---|
| you tag a vehicle | 3 for you |
| you destroy a vehicle with weapons | none |
| your vehicle is destroyed, by a tag or by weapons | 2 lost |

The scoreboard is that of the stock deathmatch: squad, score, kills and deaths, and with teams also the team. There is
no column for tags.

### There are no rounds

A game starts when the first player drops in. It ends when the map ends: at the time limit, which the two server files
set to 20 and 30 minutes. The script names no winner. The scores start again on the next map.

| What happens to you | What the script does |
|---|---|
| you are tagged or destroyed | 2 points lost. Nothing keeps you from dropping again |
| you join late | you start with 0 points and may drop in at once |
| you leave and come back | your tag points start at 0 again |
| you return to the vehicle bay | nothing; your tag points stay |
| the map changes | everyone's tag points go back to 0 |

<details>
<summary>Evidence and details</summary>

- All of this section is from the 2001 form of the script, for example `H&S_Labyrinth.cs` [C].
- **The tag** is `vehicle::OnScan()`: five times `healObject(%scanned, -10000)`, then `%player.points + 3`.
- **The score** is the map's own `getPlayerScore()`. It adds `%player.points` to the stock sum, with `$killPoints` 0 and
  `$deathPoints` 2. The scoreboard's columns come from `DMstdLib.cs` [S].
- **The key.** The welcome text names the I key. It is the default key for "scan target" in the stock keyboard file [S].
- **AI too.** The script does not ask whether the scanned vehicle has a player. A computer-driven vehicle gives 3 points
  as well.
- **The host is never kicked** for killing team mates: `antiTeamKill()` skips the player who hosts the game [S].
- **Joining late** depends on `$server::DropInProgress`, which is `TRUE` in both server files.
- **The time limit** counts from the first drop-in [R, 1.000].
- In the 2000 form of the script the points are never set back: see [The two forms](#the-two-forms-of-the-script).

</details>

### Why radar does not help

The script works against radar in two ways:

- **It hides every vehicle from radar** as soon as it is made. Only the 2001 form of the script does this.
- **It bans all sensors,** human and Cybrid. A sensor is the part that gives a vehicle its radar.

**The ban is not always in force.** It depends on how the game is started:

| How the game runs | What bans the sensors |
|---|---|
| hosted from the Create Game screen | the map's script |
| dedicated server, 1.004 | the server file, not the map |
| dedicated server, 1.000 | nothing |

If you write your own server file, copy the list of sensors into it: see [Settings](#settings).

<details>
<summary>Evidence and details</summary>

- The hiding is `setVehicleRadarVisible(%vehicleId, false);` in `vehicle::onAdd()` [C]. Read in the game's code, it
  hides a vehicle from radar, from the next and previous target keys, from the name tags and from the map. It does not
  hide it from sight: a player can still target a vehicle he points at [E, 1.004; not run].
- The ban is a list of 18 component ids: 400, 401, 408 to 414 and 426 to 434. That is every sensor of the stock
  `datSensor.cs` [S].
- In the map the list is in `setDefaultMissionItems()`. Only the Create Game screen calls that function [E, 1.000 and
  1.004].
- In the server file it is in `setAllowedItems()`. `loadMission()` calls that in 1.004, but not in 1.000 [S].
- A ban does not take a part off a vehicle that already carries it [R, 1.000].

</details>

### With teams

With team play on, two things change:

- **You cannot tag your own team.** A scan only tells you that the vehicle is on your team.
- **Destroying a team mate with weapons is punished,** by the stock rule: your vehicle is destroyed the first time, and
  you are kicked the second time.

**Tags do not count for the team.** The team table keeps its stock formula, and kills are worth nothing here. So a
team's score is minus 2 for each death, and never above 0. Look at the players' own scores instead.

<details>
<summary>Evidence and details</summary>

- The team test is in `vehicle::OnScan()`; the punishment is `antiTeamKill()` in `multiplayerStdLib.cs` [S].
- **The team score** is `getTeamScore()` in `DMstdLib.cs` [S]: team kills times `$killPoints`, less team deaths times
  `$deathPoints`. No H&S file defines its own.
- `H&S_Nova_Alexandria` does not punish team kills: see [Known problems](#known-problems).

</details>

## The files

| Zip | What it holds |
|---|---|
| `MIB_MapPackv6-1.zip` | 11 maps and both server files. One script in it is broken |
| `mib_mappack6.zip` | the same 11 maps and both server files |
| `MIB_MapPack5.zip` | the same 11 maps and both server files |
| `h_s_maps.zip` | 6 maps, 4 of them with the older script; no server file |

**Take `mib_mappack6.zip` or `MIB_MapPack5.zip` if you can.** Their `H&S_Mineshaft.cs` is whole; the one in 6.1 has a
[typing error](#in-the-maps).

Two more maps were found outside any zip: `H&S_Extreme_Walls` and `H&S_Many_Ways`.

| File in the packs | What it is |
|---|---|
| `H&S_<name>.cs`, `H&S_<name>.mis` | one map each |
| `Server_Hide&Seek.cs` | server file: everyone for themselves, 20 minutes a map |
| `Server_H&S_Teamplay.cs` | server file: teams, 30 minutes a map |
| `BoostStdLib.cs` | the flight library that `H&S_Death_From_Above` loads |
| `repath.cs` | lets the game find the campaign's terrain files |

<details>
<summary>Evidence and details</summary>

- There are 17 different scripts for 13 map names. Canyon, City on the Edge and Titan exist in two forms, Mineshaft in
  three. `H&S_Extreme_Walls.cs` and `H&S_Many_Ways.cs` are the same file under two names.
- The dates of the packs' map scripts are 12 to 27 February 2001. `H&S_Mineshaft.cs` in 6.1 is from 11 September 2002.
- `h_s_maps.zip` holds Canyon, City on the Edge, Mineshaft and Titan with scripts of April and May 2000, and Deep
  Freeze and Mars Mess exactly as in the packs. Its `.mis` files are those of the packs too.
- The two maps outside a zip are dated June 2003.

sha256 of the main files, to compare with yours:

```
130003c077e6ed058ef1e45712d24c27e6b728fb7c623e48ab27eba015298f92  H&S_Labyrinth.cs      2001 form
f7e232f8a4cc6db958adecef2fc72936406559ca75a945309c374a27697f3bac  H&S_Titan.cs          2000 form
9468681be1b1f04286024b26890a7f92696ce562f7ca75a3062d054420e2ab37  H&S_Mineshaft.cs      packs 5 and 6
4c85cfb3debfcb040f7c094b98680c1d9707bacd1f4d1fed05917abb0aa712e9  H&S_Mineshaft.cs      6.1, broken
2186e78ae92ca9669d361d808c0897716b518b78784d79c362ecd1cd8aa733b8  Server_Hide&Seek.cs
a322ae165468a6bee25e9d7bd5f45c72ffc7e20e9820c1a3a22328256b9b3629  Server_H&S_Teamplay.cs
```

</details>

### The two forms of the script

The 2001 form hides vehicles from radar and sets the tag points to 0 on each new map. The 2000 form does neither. It is
found only in `h_s_maps.zip`: Canyon, City on the Edge, Mineshaft and Titan.

To tell them apart, open the `.cs` and search for `setVehicleRadarVisible`. Only the newer form has it.

## The maps

The rules are the same on every map. These are the differences you notice:

| Map | Author | What is special |
|---|---|---|
| `H&S_Canyon` | Gen. Raven [M.I.B.] | teleporters, transport pads, turrets; the canyon destroys who falls in |
| `H&S_City_on_the_Edge` | Com. Sentinal [M.I.B.] | the stock deathmatch map, without its drop points for teams |
| `H&S_Death_From_Above` | Gen. Raven [M.I.B.] | you can fly |
| `H&S_Deep_Freeze` | Com. Sentinal [M.I.B.] | nothing extra |
| `H&S_Labyrinth` | Com. Sentinal [M.I.B.] | nothing extra; the best script to copy |
| `H&S_Mars_Mess` | Maj. Stormtrooper [M.I.B.] | nothing extra |
| `H&S_Medieval` | Com. Sentinal [M.I.B.] | two spots on the walls put you back at a drop point |
| `H&S_Mineshaft` | Com. Sentinal [M.I.B.] | a door, a deadly shaft, four spots that move you elsewhere |
| `H&S_Nova_Alexandria` | Gen. Raven [M.I.B.] | turrets, and one tank placed on the map |
| `H&S_Snow_Blind` | Com. Sentinal [M.I.B.] | exploding crates; turrets that are off unless teams play |
| `H&S_Titan` | Com. Sentinal [M.I.B.] | shoot the snowman, and two turrets turn on you |
| `H&S_Extreme_Walls`, `H&S_Many_Ways` | not known | no pads; both call themselves `H&S_Titan` |

**Flying on `H&S_Death_From_Above`:** scan a structure to rise and hover for a few seconds. With the HercBoost key map
you can also fly by keys: see [HERCBOOST.md](HERCBOOST.md).

**Transport pads on `H&S_Canyon`:** drive onto a pad, then scan one of the "drone balls" to choose where to go. A used pad
needs 10 seconds to recharge.

<details>
<summary>Evidence and details</summary>

- Read from each `.cs` and `.mis` [C]. The scripts of the last two maps are headed `H&S_Titan.cs` and Com. Sentinal; who
  made the two `.mis` files is not said.
- **Pads** differ too. Maps with the script class `ZenAll`: Canyon, Death From Above, Labyrinth, Mars Mess, Medieval and
  Snow Blind. The last two have none. The others have the stock coloured pads (`YellowZen`, `RedHeal` ...).
- **Teams offered on the Create Game screen:** Red and Blue. Deep Freeze, Mineshaft, Titan and the last two offer Yellow
  and Purple as well.
- **The snowman** is an object named `Frosty`; the script answers by its name, not its script class [C]. For a structure
  in a `.mis` this name form is known from the game's program only [E].

</details>

## Installing and running

### Put the files in place

1. Copy the `H&S_` maps and `BoostStdLib.cs` into the game's `multiplayer` folder.
2. Copy `repath.cs` into the Starsiege folder, beside `Starsiege.exe`. Do you have a `repath.cs` there already? The
   readme says to overwrite it. Make a backup first. It counts from the next start.
3. For a dedicated server, copy the two server files into the game folder, beside the stock `Server_*.cs` files.

**Players install nothing.** The maps use terrain that comes with the game, and the mod has no script for the player's
side. Only the key map for flying is for players.

### On a dedicated server

1. Open the server file in a text editor. Find the line with `"H&S_SnowBlind"`.
2. Change it to `"H&S_Snow_Blind"`. That is the real name of the map.
3. Set your server's name in `$server::Hostname`.
4. Save the file under a name without `&`, such as `Server_HideSeek.cs`. In a Windows command line, `&` ends the
   command.
5. Start the server:

   ```
   Starsiege.exe -s Server_HideSeek.cs
   ```

**Do not skip step 2.** When a server comes to a map name that does not exist, it stays up without a map and does not go
on to the next.

How to run a server in general is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), section 7.

**In a hosted game,** pick an `H&S_` map in the Create Game screen. All allow deathmatch and team play.

<details>
<summary>Evidence and details</summary>

- Steps 1 and 2 of the first list are from `MIB_MapPack6_Readme.rtf` and the readme of 6.1 [C], except the place of
  `repath.cs` (next point). They do not say where the server files go; step 3 follows where the stock ones are [S].
- **Where `repath.cs` goes:** the readme says "in the multiplayer folder along with all the maps". But stock
  `console.cs` runs `repath` before `multiplayer` is on the search path, and the game looks for it first in the game
  folder and `scripts\` [S, E; read, not run]. Slade's campaign packs put the same kind of file into the Starsiege
  folder [C].
- The readme says that the pack's maps "DO NOT require you to have any special terrain files to play". On a stock
  terrain only the server needs the `.mis` and `.cs`: see [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".
- That `&` ends a command is how the Windows command line works; the mod's files say nothing about it.
- **The missing map:** the console prints `exec: invalid script file <name>.cs.` and `loadObject: Error reading file`
  [R, 1.004 and 1.000]. The name is wrong in both server files: `Stage9` in one, `Stage8` in the other.
- **Medieval** is missing from the list of `Server_H&S_Teamplay.cs`. All else in the two files is the same but for the
  name, the time and team play.
- **The log.** The mod writes none of its own. With `$missionLogFile` set, the stock scripts still write each player's
  name and connection address with the final scores when a mission ends [S]. The lines for joining and for destroyed
  vehicles are lost.

</details>

## Making a map for it

**Take a deathmatch map, keep its `.mis`, and replace its script.** The readme says the same: "all you need
to do is to copy & paste the H&S script in place of the DM or TDM script".

That is how the packs' maps were made. Seven of them have a `.mis` that is the same, byte for byte, as that of the
`DM_` map with the same name.

### The steps

1. Copy the `.mis` of a deathmatch map and give it a new name, such as `H&S_My_Map.mis`. Leave the terrain file alone:
   the `.mis` names it.
2. Copy `H&S_Labyrinth.cs` under the same name: `H&S_My_Map.cs`. It has nothing in it that belongs to one map only.
3. Near the top, set `$missionName = "H&S_My_Map";`.
4. Replace `H&S_Labyrinth` in the two long texts, in `player::onAdd()` and `onMissionLoad()`. Put your own name where
   the author's stands. The readme calls this optional.
5. In `onMissionStart()`, change `marsSounds();` to the sounds of your planet, such as `iceSounds();`.
6. Does the old script move doors or teleport players? Carry those functions over: see
   [Keeping a map's own functions](#keeping-a-maps-own-functions).
7. Check the drop points: see [What the `.mis` must hold](#what-the-mis-must-hold).
8. Check the script with `cs_lint.py`, then add the map to your server file.

### The part that is the mode

If you would rather add the mode to a script by hand, these pieces are it. They are from `H&S_Labyrinth.cs`
(Com. Sentinal [M.I.B.]). All of it goes below `exec("multiplayerStdLib.cs");` and `exec("DMstdLib.cs");`.

The tag:

```
function vehicle::OnScan(%scanned, %scanner, %string)
{
   %player = playerManager::vehicleIdToPlayerNum(%scanner);
   if(($server::TeamPlay == true) && (getTeam(%scanner) == getTeam(%scanned)))
   {
      say(%player, %player, getHudName(%scanned) @ " is on your team!");
   }
   else
   {
      healObject(%scanned, -10000);
      ...
      %player.points = %player.points + 3;
      say("everybody", 0, getHudName(%scanned) @ " was tagged by " @ getHudName(%scanner) @ "!");
   }
}
```

The `...` stands for four more lines like the one above it.

The score:

```
function getPlayerScore(%player)
{
   return((%player.points) + (getKills(%player) * $killPoints) - (getDeaths(%player) * $deathPoints));
}
```

Five more pieces belong to it:

- `setVehicleRadarVisible(%vehicleId, false);` in `vehicle::onAdd()`
- `$killPoints = 0;` and `$deathPoints = 2;` in `onMissionStart()`
- `%player.points = 0;` in `player::onAdd()`
- the loop in `onMissionLoad()` that does the same for everyone: see
  [Techniques worth knowing](#start-the-count-again-on-each-map)
- the list of banned sensors in `setDefaultMissionItems()`

### Keeping a map's own functions

- **A function with a name of its own** is copied over as it is. `H&S_Medieval.cs` does this with
  `offTheWall::trigger::onEnter()`, under the comment "Leftover stuff from DM_Medieval".
- **A function that both scripts have** must become one. Of two functions with the same name, only the one further down
  counts. So add the old map's lines to the one of the mode. `H&S_Canyon.cs` does that in `vehicle::onadd()`.
- **A `<name>::structure::onScan()` may stay.** It answers for that structure only, not for vehicles.

### What the `.mis` must hold

Only what a deathmatch map needs:

- **Drop points** in the group `MissionGroup/DropPointGroup`.
- **For team play,** more groups, or the teams arrive mixed: `DropPointGroup2` for Blue, `DropPointGroup3` for Red,
  `DropPointGroup1` for Yellow, `DropPointGroup4` for Purple.
- **Pads** if you like. The stock pads work without a line in your script.

Of the 13 maps, only `H&S_Canyon` and `H&S_Snow_Blind` have drop points for teams, for Blue and Red.

<details>
<summary>Evidence and details</summary>

- **The same `.mis` as a `DM_` map of the pack:** Canyon, Deep Freeze, Labyrinth, Mars Mess, Medieval, Mineshaft and
  Snow Blind.
- **City on the Edge** holds the same objects as the stock `DM_City_on_the_Edge.mis`, but the drop points of teams are
  gone: groups 2 and 3 are empty, 1 and 4 are missing.
- **A missing or empty team group:** the game uses every drop point of the map [E, 1.004]. `H&S_Extreme_Walls` and
  `H&S_Many_Ways` have no group at all; their drop points lie directly in `MissionGroup`.
- **The pads in the script.** Several H&S scripts bring their own `ZenHeal`, `ZenAmmo` and `ZenAll` functions, which
  replace the stock ones. They reload more slowly, and a used pad must recharge. Of the maps with such functions, only
  Mars Mess and Snow Blind hold pads that use them. `H&S_Labyrinth.cs` leaves them out and uses the stock pads.

</details>

## Settings

### In the map's script

| Global | Value | Meaning |
|---|---|---|
| `$killPoints` | 0 | points for a kill with weapons |
| `$deathPoints` | 2 | points lost for a death |
| `$healRate` | 100 | repair at each step, on the script's own pads |
| `$ammoRate` | 3 | reloading at each step, on the script's own pads |
| `$padWaitTime` | 45 | seconds until a used pad is ready again: the script's own, and the stock coloured ammo pads |
| `$zenWaitTime` | 90 | the same for the stock coloured Zen pads |

**`$healRate` and `$ammoRate` do nothing in `H&S_Labyrinth.cs` and `H&S_Medieval.cs`.** These two set them, but have no
pad functions of their own.

**The 3 points for a tag have no global.** Change the number in `vehicle::OnScan()`, and in the two texts.

### In the server file

| Global | `Server_Hide&Seek.cs` | `Server_H&S_Teamplay.cs` | Meaning |
|---|---|---|---|
| `$server::TeamPlay` | `FALSE` | `TRUE` | teams or everyone for themselves |
| `$server::TimeLimit` | 20 | 30 | minutes for each map |
| `$server::FragLimit` | 0 | 0 | kills that end the map; 0: no limit |

- **On a dedicated server the server file decides about teams,** not the map.
- **Both files allow all four teams,** because they do not say otherwise. For Red and Blue only, add these lines:

  ```
  $server::AllowTeamYellow = FALSE;
  $server::AllowTeamPurple = FALSE;
  ```

- **Leave `$server::FragLimit` at 0.** It counts kills, and this mode is about tags.
- **The sensor ban** is in `setAllowedItems()`, at the end of the server file. Copy that function into a server file of
  your own.

<details>
<summary>Evidence and details</summary>

- The map values are set in `onMissionStart()` [C]. Canyon, Death From Above and Nova Alexandria set only the first two
  and keep the stock pad times of 40 and 70 seconds [S].
- Each team is allowed unless its `$server::AllowTeam...` is false, and the values are read once, when the server starts
  [E, 1.000 and 1.004].
- The two lines about teams are a suggestion; they are not in the mod's files.

</details>

## How it hooks into the game

The script loads the two stock libraries and then replaces these functions:

| Function | What it does here | What is lost from the stock game |
|---|---|---|
| `vehicle::OnScan()` | the tag | the scan report for the one who scans |
| `vehicle::onAdd()` | hides the vehicle from radar | in a deathmatch, the line that puts everyone on Red |
| `vehicle::onDestroyed()` | only the team kill rule | **all death messages,** and the log line |
| `player::onAdd()` | welcome text, points to 0 | the log line for the join |
| `onMissionLoad()` | music, rules text, points to 0 | the log line "Mission Started" |

It also has its own `getPlayerScore()`, `onMissionStart()`, `setDefaultMissionOptions()` and `setDefaultMissionItems()`.
Nothing of the stock game is lost by those.

**Do not define any of these a second time in your map.** Add your lines to the function that is there.

**Do you want the death messages back?** They are still in the script, as comments. In `vehicle::onDestroyed()`, remove
the `//` from the line with `getFancyDeathMessage` and from the four lines below it. Then a tag may show two messages:
its own and the stock one.

## Techniques worth knowing

### A scan as an action, and points of your own

A script can answer a scan with anything: here it destroys the scanned vehicle. `vehicle::onScan()` gets two vehicle
IDs, but points belong to a player. So the script first asks for the player ID, with
`playerManager::vehicleIdToPlayerNum(%scanner)`: see [the code above](#the-part-that-is-the-mode).

It then counts in `%player.points`. The stock scoreboard calls `getPlayerScore()` for each player, so writing that one
function anew is enough to show the points.

### Start the count again on each map

A dot-operator variable is a value kept on an object, such as `%player.points`. On a player it stays while they are on
the server, even when the map changes. So the script sets it to 0 for everyone when a map loads. From
`H&S_Labyrinth.cs` (Com. Sentinal [M.I.B.]):

```
   %count = playerManager::getPlayerCount();
   for(%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %player.points = 0;
   }
```

## Known problems

The authors name none for this mode. All of these were read in the files.

### On the server

- **The server stops at `H&S_SnowBlind`.** The name lacks an underscore in both server files. The repair is in
  [On a dedicated server](#on-a-dedicated-server).
- **On version 1.000 a dedicated server does not apply the sensor ban.** The 2001 scripts still hide the vehicles. With
  a script of 2000, radar is then not restricted at all.
- **A player may be punished for an enemy's tag.** Say your team mate hits you by accident, and then an enemy tags you.
  The game may count that as a team kill by your team mate.

<details>
<summary>Evidence and details</summary>

The last point was not tried. When a script destroys a vehicle, the game names its last attacker as the destroyer [R,
1.000]. That was seen with `damageObject()`; with `healObject()`, which the tag uses, it was not tried after a player's
hit. For the same reason a tag may also raise someone's kills.

</details>

### In the maps

- **`H&S_Mineshaft` of pack 6.1 has a missing comma.** The game cannot read the script from there on. The message for
  falling down the shaft is lost, and the four spots that should move you do nothing.

  To repair it, search for `fell down` and write a comma after the `1`:

  ```
  say("Everybody", 1, getName(%player) @ " fell down the mineshaft!");
  ```

- **`H&S_Nova_Alexandria` does not punish team kills.** Its function calls the destroyed vehicle `%this`, but the rule
  asks for `%destroyed`.
- **`H&S_Nova_Alexandria` has much code that does nothing.** It drives six AI vehicles that are not on the map. Do not
  use this script as your model.

<details>
<summary>Evidence and details</summary>

- **Mineshaft:** line 201 of the 6.1 file reads `say("Everybody", 1 getName(%player) @ ...`. The mode itself stands
  above that line and is not touched. In packs 5 and 6 the line has its comma, but it reads `%vehicleId.name`, which
  the 2001 form never sets, so the message comes without a name.
- **Nova Alexandria:** the script looks for `yellowHercs/h1` to `h3` and `redHercs/h1` to `h3`. The `H&S_` `.mis` holds
  none of them; `DM_Nova_Alexandria.mis` of pack 6.1 holds two. The script also
  calls `initGlobalVars()`, which no file it loads defines.
- **Snow Blind:** its `$missionName` is still `DM_Snow_Blind`. The game info text has the right name.

</details>

## Credits and sources

- **Com. Sentinal [M.I.B.]** wrote the script. `H&S_Nova_Alexandria.cs` says so: "Hide & Seek Script by Com. Sentinal
  [M.I.B.]".
- **Gen. Raven [M.I.B.]** and **Maj. Stormtrooper [M.I.B.]** made maps: see [The maps](#the-maps).
- **Blackhawk** added a note to `h_s_maps.zip`: "I believe they were setup with no radar usage".

**Another mode has the same name.** ShatteredStar's Hide and Seek has two maps, `HaS_BridgesSS` and `HaS_ForestCity`. It
is a team deathmatch in which a scan only does damage. Its scan code is not this one's.

<details>
<summary>Files read for this page</summary>

- All 17 `H&S_` map scripts, the 13 `.mis` files and both server files.
- `DM_Medieval.cs` and `DM_Labyrinth.cs`, and the `DM_` `.mis` files of the pack, for comparison.
- `BoostStdLib.cs`, `repath.cs`, and the readmes and note quoted above.
- `HaS_BridgesSS.cs` and `HaS_ForestCity.cs` from `starsparkle1.zip`.
- Stock `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs`, `stdlib.cs` and `datSensor.cs`.

The server files name no author.

</details>

## How we know

This page was read in the mod's scripts, readmes and `.mis` files, and in the stock scripts. Hide & Seek itself was not
run for it. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here the mod's own files |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game, with other maps than these |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [E] or [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).
