# MIB Multiplayer Campaign

The MIB Multiplayer Campaign is six missions that players fight together against the computer. Com. Sentinal [M.I.B.]
made them. Slade hosted them during testing and later made a version with more enemies.

With this page you can run the six missions, on a dedicated server or from the game's menu. You can also learn how to
build a cooperative mission of your own from them. **The mod's files are not included**: "The files" names the
downloads.

This page describes version 2.2, of March and April 2002. It was read in the scripts, the maps and the readme. **It
was not checked in a running game.**

## Before you start

- There is no shared library. Each mission is one `.cs` script of about 1,000 to 1,700 lines with its own map.
- There are two forms of every mission. The names that begin with `DED_` are for a dedicated server.
- A related family of missions is on a page of its own: [MP_CAMPAIGNS.md](MP_CAMPAIGNS.md) (Dolf Kooz, Slade and
  others).

**Words used on this page**

| Word | Meaning |
|---|---|
| dedicated server | a server started on its own, with nobody playing on it |
| map | two files with one name: the `.mis` holds the objects, the `.cs` is the script |
| `.veh` file | one saved vehicle, with its weapons |
| AI | a vehicle driven by the computer |
| Cybrids | the enemy machines of the game's story |
| trigger | an area on the map that tells the script when a vehicle enters, stays in or leaves it |
| script class | a word set on an object in the `.mis`. It decides which function answers for it |
| nav marker | a point that the players' displays lead them to |
| drop in | to enter the map with a vehicle |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | two different numbers: one for the player, one for what they drive |
| dot-operator variable | a value kept on a player or vehicle, such as `%player.late` |

### How to read this page

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map like these](#making-a-map-like-these)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Slade's versions and other copies](#slades-versions-and-other-copies)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

All players are on the Yellow team. A mission goes like this:

1. Players drop in at a base. A fence of triggers stands around it.
2. The fence opens after 60 seconds, or as soon as every joined player has dropped in. Only the `DED_` form holds
   players back.
3. The first player who crosses the fence starts the mission.
4. The script counts the players who are in. More players mean more enemies.
5. Nobody can join after that. Who dies is out until the next mission.
6. The mission ends with "Mission Successful" or "Mission Failed", and the server goes on to the next one.

### The six missions

| Mission | What the players do | How it is won |
|---|---|---|
| 1 Martian Recon | hold a listening post for 3 minutes to download data | everybody still in the mission is back at the base |
| 2 Covert Strike | destroy a base, then reach the dropship | everybody still in the mission is at the dropship |
| 3 Rescue Technician | find LT Carter and escort her home | she is home, and so is everybody still in the mission |
| 4 New Technology | escort Carter's test drive, then defend the base | the last of three waves is destroyed |
| 5 Arctic Infiltration | upload a virus into the nexus, then defend the base | the last of three waves is destroyed |
| 6 Defend Alexandria | defend the city through four waves | the last wave is destroyed; a film follows |

### How a mission is lost

**Every mission is lost when all players are dead.** Each has more ways to lose:

| Mission | Also lost when |
|---|---|
| 1 Martian Recon | the listening post is destroyed before the download ends |
| 2 Covert Strike | time runs out and fewer than half are at the dropship (`DED_` only) |
| 3 Rescue Technician | Carter is destroyed, or time runs out before she is home (`DED_` only) |
| 4 New Technology | Carter is destroyed, or every building of the base is |
| 5 Arctic Infiltration | the nexus is destroyed, or every building of the base is |
| 6 Defend Alexandria | the emperor's building is destroyed, or every building of the city is |

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], from the six `DED_` scripts of version 2.2 and their `.mis` files.
- **The end by count.** In missions 1 to 3, `$playersBackAtBase` counts vehicles in the home zone. The mission is won
  when it reaches `$currentActivePlayers`. A death lowers `$currentActivePlayers`, so it can win the mission too, once
  somebody is home.
- **The end by timer** (`DED_` form of missions 1 to 3). `endTimer()` runs 1,200 s after the download, after the
  dropship call or after Carter is found. It can also run earlier: 450 s plus 90 s a player, 900 s with six or more.
  That count starts at the first player home (1 and 2) or when Carter is home (3), and not for a single player.
- When it runs, mission 1 is won if the download is done. Mission 3 is won if Carter is home. Mission 2 is won if at
  least half are back: `$playersBackAtBase >= ($currentActivePlayers - $playersBackAtBase)`.
- **Mission 2, the steps:** a player who drives toward nav Omega after the base has fallen starts the Cybrid attack.
  Four allied vehicles come after 60 s, more Cybrids after 120 s, and the dropship is announced after 180 s.
- **Mission 4:** a trigger starts the ambush; 70 s later the base calls for help. The first wave starts when a player
  drives over a warning strip at the base. Two more waves follow, 120 s apart.
- **Mission 5 can be won without the upload.** The wave clock starts 90 s after the first player enters the upload
  zone. The first wave comes 180 s after that, the others 120 s apart. Only the vehicles of these waves must be
  destroyed.
- **What the upload brings:** with each wave that starts after it, 1 to 3 "Infected" Cybrids join the players' side.
- **Mission 6:** the first wave comes when a player enters the city, the others 120 s apart.

</details>

### What happens to a player

| The player | What the script does |
|---|---|
| dies before the start | they may drop in again |
| drops in after the start | destroys their vehicle after 1 second, with a message to wait |
| dies after the start | they are out until the next mission; everybody else gets ammunition |
| goes back to the vehicle bay after the start | their vehicle is destroyed: the same as a death |
| leaves the server before the start | the others no longer wait for them |
| leaves the server after the start | counts them as dead |

<details>
<summary>Evidence and details</summary>

- **A player who leaves:** the game calls `player::onRemove()` and then `vehicle::onDestroyed()` for their vehicle
  [R, 1.003r and 1.000]. That function lowers `$currentActivePlayers` and looks for "all dead" [C]. These missions
  themselves were not run.
- **The vehicle bay:** a vehicle left by way of the wait room is destroyed there, and `vehicle::onDestroyed()` runs
  [R, 1.000 server, 1.003r client].
- The ammunition comes with every player's vehicle that is destroyed after the start, a late player's too [C].

</details>

### Help during a mission

- **A kill repairs and reloads you.** This counts for every vehicle that a player destroys.
- **Each player has one emergency reload.** Scan any other vehicle to use it.
- **Killing a team mate** is punished by the game's own rule. The first time it costs you your vehicle, the second
  time you are kicked.

### How many enemies

Each enemy squad has a fixed part, usually three vehicles. Extra vehicles come on top, and their number follows the
number of players still in when the squad is set off. In the table, *n* is that number.

| Mission | Squads | Extra for one player | Extra for more players | At most, by squad |
|---|---|---|---|---|
| 1 Martian Recon | 4, and an ambush | 0 | *n* | 8, 3, 7, 6, ambush 7 |
| 2 Covert Strike | 4, and one with no extras | 0, last squad 3 | *n*, last squad *n* + 3 | 6, 4, 7, 9 |
| 3 Rescue Technician | 3, and one with no extras | 0 | *n* | 5, 6, 7 |
| 4 New Technology | ambush and 3 waves | 0, each wave 3 | *n*, each wave *n* + 3 | 3, 9, 9, 9 |
| 5 Arctic Infiltration | 2 squads and 3 waves | 0, each wave 1 | *n*, each wave *n* + 1 | none, 5, 7, 8, 9 |
| 6 Defend Alexandria | 4 waves | 0 | *n* | 4, 5, 6, 7 |

<details>
<summary>Evidence and details</summary>

- The fixed part is four in the first squad of mission 5. The ambush of mission 1 and the last squad of mission 2 have
  no fixed part. The ambush brings 3 extras for two or three players [C].
- The kind of an extra vehicle is drawn by chance: `randomVeh()` for human ones, `randomCybVeh()` for Cybrids. A kind
  that should come more often stands in the list more than once.
- The squads with no extras: four imperial vehicles at nav Omega in mission 2, which hold their fire and drive off, and
  three Cybrids on the way home in mission 3.

</details>

## The files

Everything is in `MIB_Campaign_v22.zip`. The readme says where each file goes:

| File | What it is | Where it goes |
|---|---|---|
| `Martian_Recon.cs`, `.mis` and five more pairs | the six missions for a game made from the menu | `multiplayer\` |
| `DED_Martian_Recon.cs`, `.mis` and five more pairs | the same six for a dedicated server | `multiplayer\` |
| 91 files `m1_*.veh` to `m6_*.veh` | the vehicles of the `DED_` missions | the Starsiege folder |
| `Server_MIB_Campaign.cs` | the dedicated server's file | the Starsiege folder |
| `MIB_Campaign_Readme.txt` | the readme | anywhere |

**Take the server file from this zip.** `MIB_MapPackv6-1.zip` holds the same missions, but its `Server_MIB_Campaign.cs`
is an older one, which lists the missions without `DED_`.

### The two forms

| | Plain form | `DED_` form |
|---|---|---|
| Made for | Create Game in the menu | a dedicated server |
| Next mission | the script names it | the list in the server file |
| Leaving the base early | starts the mission | puts you back for up to 60 seconds |
| Where the vehicles are | in the `.mis` | in the `.veh` files |
| Time limit in missions 1 to 3 | none | yes |
| At the end of the mission | clears less | also deletes the whole map |

<details>
<summary>Evidence and details</summary>

- Both forms were compared line by line, all six pairs [C]. The rules and the numbers of enemies are the same.
- The scripts in the zip are dated 25 March 2002, the readme 12 April 2002.
- **Older versions.** `MIB_MapPack5.zip` and `mib_mappack6.zip` hold the plain missions without a version number, dated
  February 2001. They have no `DED_` form.
- **What 2.2 changed,** by the readme: "Many bugs dealing with mission logic were fixed", mission cycling, the
  download and upload scripts, and the safeguard at the drop zone. In the code, the later form also adds
  `player::onRemove()` and locks that let the end run once.

sha256 of version 2.2 (a number that tells you whether you have the same file):

```
6ea78d1c273891b5ad393f98bb1d9050a25cc05aabf9115e9f650235136eaeef  DED_Martian_Recon.cs
6aca9378fd1feb36c101086fbcab47cda8edb8dd1108174a115f60be94d8d6df  DED_Covert_Strike.cs
68b359baea0bc61fd376dceb01a32a8a02fd3dd5fe9ef54ac9143aff6f4bb902  DED_Rescue_Technician.cs
39576f00c9b275e9c40190a1170b80ad91e186b3646cf7df0b3b9d6c446a92df  DED_New_Technology.cs
8d268d4e9e384ba673972c71a3ff37a7f7f329e2ff68fb5d1758fa70c9ff6073  DED_Arctic_Infiltration.cs
aaa31e8d09b0bfab11d5e83383ac8c2a84b509915c1de49082daf4e633417947  DED_Defend_Alexandria.cs
3d25a872741e0477381e95a79579f085b9a5815fb1a29cb696fbd687423759a4  Server_MIB_Campaign.cs
```

</details>

## Installing and running

### On a dedicated server

1. Copy the files to the places in the table above. Do not forget the `.veh` files: the enemies are in them.
2. Open `Server_MIB_Campaign.cs` and set your server's name and password.
3. Start the server with this file:

   ```
   starsiege.exe -s Server_MIB_Campaign.cs
   ```

The server file is set for 10 players, teams on, and the six `DED_` missions in order. More on starting a server is in
[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

The zip has no `repath.cs`. If your server does not find a terrain, see [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "Multiplayer maps
on campaign terrain".

**Leave `$cycleMissions = false;` as it is.** The server's own list then decides what comes next.

### From the menu

1. Copy the plain missions to `multiplayer\`. They need no `.veh` files.
2. In the game choose Multiplayer, then Create Game.
3. Pick `Martian_Recon`. When it ends, the next mission follows.

To stay on one mission, type this in the console after the mission has loaded:

```
$cycleMissions = false;
```

### What players need

**Players need no files.** All six maps stand on terrain that came with the game, so only the server needs the maps.

### Personal data

The missions write no file of their own. If your server keeps the game's log (`$missionLogFile`), each vehicle
destroyed adds a line with players' names and IP addresses. That is stock behaviour, which these missions keep.

<details>
<summary>Evidence and details</summary>

- The steps are the readme's [C], shortened. It makes a Windows shortcut for the dedicated server.
- The terrain files are `HA2` (mission 1), `HA4` (2), `hc1` (3 and 4), `CC1` (5) and `CE2` (6), all from the game's
  own campaign folders [C, the `.mis` files].
- That a map on stock terrain is needed by the server only: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".
- The log line comes from `vehicle::onDestroyedLog()` [S, `missionStdLib.cs`].

</details>

## Making a map like these

The six scripts repeat the same frame around different stories. So copy a mission and change it. The steps below use
`DED_Martian_Recon`.

### What the `.mis` must hold

| Object | Script class or name | Notes |
|---|---|---|
| drop points at the start base | group `DropPointGroup1` | ten in each of these maps |
| four thin triggers around the base | script class `exitDropZone` | together they are the fence |
| thin triggers just inside it | script class `dropZoneWarning` | they only warn |
| an empty group for enemies | `AIhercs` | the script puts them in |
| nav markers | `navBravo`, `navEcho`, ... | one for each place to go |
| markers in a group | `squad1path`, ... | the way of an enemy squad |
| a trigger that sets off a squad | script class `squad1`, ... | across the players' way |
| the goal zone | script class `datalink`, `endMission`, ... | see the techniques below |

**Make the fence longer than the base is wide, and let its corners cross.** In `DED_Martian_Recon.mis` each fence
trigger is 1,000 meters long, 20 deep and 250 high.

### The copy steps

1. Copy `DED_Martian_Recon.cs` and `.mis` under a new name of your own. Remember the `.veh` files that it loads.
2. **Copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
   it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you
   have saved.
3. Change the map in the mission editor. Keep the script classes of the table.
4. At the top of the script, set `$missionName` and reset every global that your mission uses.
5. Keep these functions as they are. They are the frame:
   - `player::onRemove()`, `vehicle::onAdd()` and `checkForPlayersDead()`
   - `startDropZoneTimer()`, `endDropZoneTimer()` and the two drop zone triggers
   - `startMessage()`, except its last line, which starts your story
6. Change the texts in `player::onAdd()` and `onMissionLoad()`.
7. Write your own squads and your own goal.
8. Call `missionSuccessful()` or `missionFailed()` at the end. Set `$successLock` before the first of the two, as the
   scripts do.
9. In `onMissionEnd()`, change the list of objects and globals to yours.

**Keep your functions below the two `exec` lines.** They load the stock libraries, and the later definition of a
function counts.

<details>
<summary>Evidence and details</summary>

- The objects are those of `DED_Martian_Recon.mis`; the other five were compared with it [C].
- `DED_Covert_Strike.mis` has one warning strip, the others four.
- The trigger box there runs from -500 to 500, -10 to 10 and -125 to 125.
- `$currentActivePlayers` is set to "N/A" in `onMissionLoad()`, so the scoreboard shows that until the start.

</details>

## Settings

These stand at the top of each mission's script:

| Global | Default | Meaning |
|---|---|---|
| `$dropZoneTime` | 60 | seconds that the fence stays closed, from the first drop-in (`DED_` only) |
| `$endTimer` | `true` | time limit on the way home (`DED_`, missions 1 to 3) |
| `$cycleMissions` | `false` in `DED_`, `true` in the plain form | let the script choose the next mission |

The other numbers are inside the functions. The extra enemies are in each squad's function, as `%extraHercs`.

These are the usual values of `Server_MIB_Campaign.cs`. For a game made from the menu, the mission's own
`setDefaultMissionOptions()` sets the first three to the same.

| Global | Default | Meaning |
|---|---|---|
| `$server::MaxPlayers` | 10 | the maps have ten drop points |
| `$server::TimeLimit` | 0 | the longest there is: 1440 minutes, one day; see [Known problems](#known-problems) before you leave it |
| `$server::TeamPlay` | `true` | leave it on |
| `$MissionCycling::Stage0` to `Stage5` | the six `DED_` missions | the order of play |

## How it hooks into the game

Each mission replaces these functions of the stock libraries. If you add your own version of one below them, the
mission's is lost, so change the mission's own copy.

| Callback | What the mission does there |
|---|---|
| `player::onAdd()` | greets the player and marks them as late |
| `player::onRemove()` | checks whether the others are all in |
| `vehicle::onAdd()` | puts the player on Yellow; takes them in, or destroys a late one |
| `vehicle::onDestroyed()` | counts the dead, rewards the kill, checks for the end |
| `vehicle::onScan()` | gives the emergency reload |
| `onMissionStart()`, `onMissionLoad()`, `onMissionEnd()` | loads the enemies, sets the texts, clears up |
| `initScoreBoard()` | the missions' own scoreboard |

Missions 2, 4, 5 and 6 also replace `structure::onDestroyed()`. Some have their own `vehicle::onAttacked()` or
`vehicle::onTargeted()`.

**What is lost:**

- The game's log no longer notes who joins or leaves.
- Scanning no longer shows the scan text.
- The stock heal pads lose a reset in `player::onRemove()`. Copy it from `multiplayerStdLib.cs` if you add such pads.
- A server tool that checks players in `player::onAdd()` of `DMstdLib.cs` is not called. [QBAN.md](QBAN.md) shows how
  to add its check to a map.

Death messages and the team-kill rule are kept.

### The scoreboard

Players: Squad, Current Status, Kills, Vehicle. Team: Score, Players Remaining, Kills.

The status is "Waiting", "Alive" or "Dead".

## Techniques worth knowing

All pieces are by Com. Sentinal [M.I.B.]. They are shortened where a comment says so.

### A start behind a fence

`redrop()` puts a vehicle back at a drop point. The fence does this while its timer runs. After that, the first to
touch it starts the mission. From `DED_Martian_Recon.cs`:

```
function exitDropZone::trigger::onEnter(%this, %object)
{
   %player = playerManager::vehicleIdToPlayerNum(%object);
   if((%player != 0)&&($missionStarted==false))
   {
      if($dropZoneTimer == true)
      {
         redrop(%object);
         messageBox(%player, "You cannot leave the drop zone early.");
      }
      else
      {
         $missionStarted = true;
         startMessage();
      }
   }
}
```

`%player != 0` leaves out AI vehicles. `$missionStarted` lets the start happen once.

### A mark for the late player

Every player carries `%player.late`. It is `true` when they join, and `false` once they have dropped in in time. From
`vehicle::onAdd()` of the same file, shortened:

```
      if($missionStarted==true)
      {
         schedule("healObject(" @ %vehicleId @ ", -50000);", 1);
         messageBox(%player, "You cannot join a game in progress. Please wait until the mission is over to join.");
      }
      else if($missionStarted==false)
      {
         %player.late = false;
         // ... counts who is in, and opens the fence when all are
      }
```

At the start, `startMessage()` counts the players who are not late. Everything else rests on that number: the enemies,
the end of the mission and the scoreboard.

### Enemies by the number of players

Each squad works out its extra vehicles. From `squad1::trigger::onEnter()`, with its braces drawn together here:

```
      if($currentActivePlayers == 1)
         { %extraHercs = 0; }
      else if(($currentActivePlayers > 1)&&($currentActivePlayers <= 8))
         { %extraHercs = $currentActivePlayers; }
      else if($currentActivePlayers > 8)
         { %extraHercs = 8; }
```

`dropExtraHercs()` then makes one vehicle, lowers the number by one and schedules itself again some seconds later. So
the enemies do not all appear in one moment, and the function stops by itself at 0.

### A zone that several players hold together

In missions 1 and 5 the squad must stay in a zone until a transfer ends. Only one player's time counts, so two players
do not make it twice as fast.

1. The first player in the zone becomes `$downloader`. A timer appears on the screen.
2. Each contact of that player with the trigger adds 1 to `$downloadTime`. At 174 the download is complete.
3. When that player leaves, another one in the zone takes over, and the time runs on.
4. When nobody is left, the time goes back to 0.

```
         if(%player == $downloader)
         {
            $downloadTime++;
            if(($downloadTime >= 174)&&($downloadLock == false))
            {
               $downloadLock = true;
               downloadComplete();
            }
         }
```

This is from `datalink::trigger::onContact()` in `DED_Martian_Recon.cs`. The lock makes sure that the end runs once.

### A closing film

`DED_Defend_Alexandria.cs` ends with a film for all players. Its `cinematic()` calls one camera after the other with
`schedule()`:

```
   setFlybyCamera($reinforcement1, -15, 150, 50);
   // ... spoken lines
   schedule("setDominantCamera($reinforcement1, $emperor, 0, -10, 3);", 10);
   schedule("setFlybyCamera($reinforcement1, 0, 150, 5);", 20);
   // ... eight more
   schedule("epilogue();", 95);
```

`epilogue()` shows the last texts and ends the mission. **The script has a test for it:** drop in, then type
`cameraTest();` on the server. It plays the film without the fight and ends the mission. More on cameras is
in [`CINEMATICS.md`](../CINEMATICS.md).

<details>
<summary>Evidence and details</summary>

- All [C], read in the files named.
- The timer on the screen is `setHudTimer(180, -1, "Downloading Data:", 2);`. A count of 174 against 180 s means about
  one contact a second.
- **The ambush of mission 1 is no model.** `dropExtraHercsAmbush()` orders its first vehicle to attack, then schedules
  `dropExtraHercs()`, so the others only get a guard order.
- `pickNewDownloader()` finds the next player by `%player.datalink`, which is `true` for everybody inside.
- **Enemies that stand still.** In missions 4 to 6 an extra Cybrid that moves less than 50 meters in 20 s is destroyed
  and removed (`cleanUpDefectiveCybrid()`). The check comes once, about 30 s after its drop. It does not ask whether
  the vehicle is fighting.

</details>

## Slade's versions and other copies

Slade's packs contain the `DED_` missions with the same `.mis` files. The scripts differ:

| Copy | Found in | What is different |
|---|---|---|
| Versions S4 and S8 | `MP_Campaigns__Version_S4.zip`, `MPCampaignsVersionS8.zip` | in mission 3, six or more players get 450 seconds at the end, not 900 |
| Version S16 | `Slades_Campaigns_Version_S16.zip` | the changes below |
| `c_MIB_...` | `maps.zip` | the older plain missions; late players may join; they do not name the next mission |
| `h_MIB_...` | `maps.zip` | as `c_MIB_...`, and a kill repairs nobody; it still reloads |

### What S16 changes

- **More enemies.** Nearly every squad gets seven more vehicles, for one player as for ten.
- **Late players may join,** and dead ones may come back. The lines that destroyed them are switched off.
- **Scanning a team mate repairs and reloads them** ("MedPak Engaged..."), as often as you like.
- **The transfer takes 2 minutes** in missions 1 and 5, not 3. In mission 5 the first wave also comes a minute earlier.
- **A limit of 15 minutes** from the first drop-in, in missions 1 to 3.
- **A shorter scoreboard:** Kills and Squad, and the team's Kills.

**S16 does not play these missions as it comes.** In its `Server_TDM_ALL.cs` the six lines are switched off with `//`.
Its other missions, and the vehicle data files that change the vehicles on your server, belong to
[MP_CAMPAIGNS.md](MP_CAMPAIGNS.md).

<details>
<summary>Evidence and details</summary>

- The scripts were compared with version 2.2 line by line [C]. Slade's note in the S16 copy of
  `DED_Martian_Recon.cs`: "add lots of AI go up by 7 every chance you get - Slade".
- Not raised in S16: the squads with no extras (missions 2, 3 and 5) and the "Infected" helpers.
- S4 and S8 have the same six scripts. A folder in `sshmaps.zip` holds them too. S16 keeps their 450 seconds in
  mission 3. Its six scripts are dated 7 March 2006 in the zip.
- The 15 minutes are `schedule("endTimer();", 900);//15min` in `onMissionStart()`, "to end when it glitches out". The
  same rules as for the other time limits then decide between success and failure.
- What the letters `c_` and `h_` stand for, and who made these copies, is not known.
- sha256 of the S16 copy of `DED_Martian_Recon.cs`:
  `dffe48c2e210a416dede1b15187246af225e3b8ec5aa7ac10ce85013b43d924d`.

</details>

## Known problems

These were read in the code. The author says only one thing about them, in a comment on the time limit: "A precaution
just in case the mission doesn't end (timer)".

### A mission that goes on

- **No mission has a time limit before its goal.** In missions 1 to 3 the limit starts late, in 4 to 6 there is none.
  Players who do nothing keep the server on that mission.
- **A way out:** set `$server::TimeLimit` in the server file to a number of minutes longer than a mission takes. This
  is a suggestion of this page; the mod sets 0.
- **A rare case:** the last player dies in the one second that a late player's vehicle exists. The script then finds
  a living vehicle and does not look again.
- **In S16, late players are not counted.** They cannot win missions 1 to 3 by coming home. When they die, nobody
  checks whether all are dead.
- **In S16, the 15 minutes do nothing in missions 4 to 6.** These scripts call `endTimer()` but do not contain it.

### Smaller ones

- **Mission 2, one player alone:** the guards who should come when they first see you do not. The script draws
  `%random` but asks `%random1`.
- **Mission 3, the way home:** only the player who found Carter gets each nav marker in turn. The others may be left
  with an earlier one.
- **`abs()` in missions 4 to 6 has no `return` line.** Add `return %answer;` when you copy it.
- **The pilots leave out `orderFreq`.** When you copy a `Pilot` block, add that line ([`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md)).

<details>
<summary>Evidence and details</summary>

- **The rare case:** `checkForPlayersDead()` runs only when a player who was in time is destroyed. It asks for every
  player's vehicle, late ones too [C].
- **`$server::TimeLimit`** runs from the first drop-in of each map, and ends it by `onMissionEnd()`
  ([`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md)).
- `$server::TimeLimit` 0 means 1440 minutes, one day [E, 1.004; not run] ([`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md)).
- **Late players in S16.** `vehicle::onAdd()` sets `.backAtBase` to `false` only for those in time, and the home zone
  asks `%object.backAtBase == false`. An unset value is not equal to `false` [R, 1.003r and 1.000].
- **In the `c_` and `h_` copies** a late player is marked as in time, but `$currentActivePlayers` does not go up. Each
  death still lowers it, so the number can fall below the players who are there.
- **The upload when its player dies.** The scripts rely on `datalink::trigger::onLeave()` for a vehicle destroyed
  inside the zone. Whether the game calls it then is not known.
- **`orderFreq`:** a field left out holds whatever was in memory [E, retail 1.000 and 1.004].
- **`abs()`:** a function without `return` hands back what its last expression left behind [C]. The check for stuck
  Cybrids leans on that.

</details>

## Credits and sources

- **Com. Sentinal [M.I.B.]** made the six missions, the scripts and the readme.
- **Slade** hosted the missions and gave "vital feedback during testing and debugging" (the readme), and made the S16
  changes.
- Slade's server file of S8 says that Com. Sentinal's six missions were changed only with his permission, and asks
  others to respect that. The copy steps above make a new mission under a name of your own.

Read for this page: `MIB_Campaign_v22.zip` whole, the other copies named above by comparison, the S16 readme, and the
stock libraries `missionStdLib.cs`, `multiplayerStdLib.cs` and `DMstdLib.cs`.

## How we know

This page was read in the files; nothing was tried in a running game. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script, map or readme; here mostly the mod's own |
| [S] | a script that came with the game |
| [R, 1.000 server] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and the pages beside it. 1.003r is the
community's 1.003 build of 2021.
