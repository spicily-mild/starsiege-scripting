# Rescue, and hold the post: two games for all players together

**Not yet played in the game; tried in a simulation of the script.**

Two small games in which everybody is on one side and the computer sends the enemies. One to eight people. Only the
server needs these files: players download nothing.

- **Rescue** (`rescueLib.cs`, example map `TDM_Rescue.cs`). Damaged friendly Hercs lie shut down somewhere on the map.
  Find them, then keep the Cybrids off until help comes.
- **Data posts** (`dataPostLib.cs`, example map `TDM_Data_Posts.cs`). Scan a building, then somebody must stay near it
  until the data is through. When nobody is near, it breaks off.

## What the players see

**Rescue**

1. "Distress call 1 of 5: one Herc is down." Each player also reads where to look: "Your signal: survivor 1, 900 m
   north-east of you." The line comes again every 45 seconds. With several Hercs down, the players are sent to different
   ones.
2. Whoever scans the Herc, or comes within 150 m of it, has found it. A clock starts, 150 seconds. Cybrids come in waves.
3. At the end of the clock help falls from the sky in a drop pod. The Herc is started again and both walk home.
4. 20 seconds later the next call comes. After five calls everybody reads how many were brought home, and the next map
   loads (in a game you host from the menu, the same map again).

A Herc is lost when it is destroyed, or when nobody finds it in five minutes. One Herc is down for one to three
players on the field, two for four to six, three for more. Who sits in the wait room does not count.

Do not shoot the Herc yourself. If a player destroys it, the game's own rule against killing a team mate destroys his
vehicle; the second time it throws him off the server (not the host of a game started from the menu).

**Data posts**

1. "We need the data of the headquarters in the red base. Scan it, then stay near." The direction follows.
2. A player scans the building from within 200 m. The clock "Downloading Data:" runs 90 seconds, and Cybrids attack the
   players there.
3. Any player within 200 m keeps it running. With nobody near for 10 seconds it breaks off; the next scan starts it from the
   beginning.
4. The example map has four posts, one in each base, in a drawn order. A post is lost when it is destroyed or not read
   out within seven minutes. After the last one the next map loads, as in the rescue.

**Points** (the Score column): 1 for each Cybrid, 2 for finding a Herc, 5 for everybody who stands near and is not shut down
when a Herc or the data is saved. "Near" is 400 m. A team's Score is the points of its players together.

**Who can play:** one person alone, two, up to eight, in any Herc or tank. The waves grow: one Cybrid, and one more for every
two players on the field. Whoever joins late gets the clocks and the direction as he drops in. Whoever leaves or dies stops nothing.
When all have left the server, the next one who comes finds a new game: call 1 again, or every post that still stands.
Computer vehicles on your side may help to fight, but only people find a Herc or keep the data running.

## Files

| File | What it is | Folder |
|---|---|---|
| `rescueLib.cs` | the rescue game; the data posts need it too | `multiplayer\` |
| `dataPostLib.cs` | the data posts | `multiplayer\` |
| `TDM_Rescue.cs` | example map, on `DM_Avalanche.mis` | `multiplayer\` |
| `TDM_Data_Posts.cs` | example map, on `DM_Cold_Titan_Night.mis` | `multiplayer\` |

`multiplayer\` is the folder of that name in your Starsiege folder.

## To host one

1. Copy the four files into `multiplayer\`.
2. In the same folder make a copy of `DM_Avalanche.mis` and name it `TDM_Rescue.mis`. Make a copy of
   `DM_Cold_Titan_Night.mis` and name it `TDM_Data_Posts.mis`. Copy no other file, above all none ending in `.ted.vol`.
3. **From the game:** go to the main menu, then Multiplayer, Create Game, and pick `TDM_Rescue`. Choose team play, a time
   limit of 45 minutes or none, and no frag limit (0, or the field left empty).

   **On a dedicated server** (one started on its own). The server files lie in the game's main folder, where `Starsiege.exe`
   is. Make a copy of `Server_TDM.cs` there and name it `Server_Rescue.cs`. Open the copy in Notepad and change these lines
   where they stand. Do not write them a second time: a later line wins.

   ```
   $server::FragLimit = 0;
   $server::TimeLimit = 45;
   $server::TeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamBlue = false;
   $server::AllowTeamPurple = false;
   $MissionCycling::Stage0 = "TDM_Rescue";
   $MissionCycling::Stage1 = "TDM_Data_Posts";
   $server::Mission = $MissionCycling::Stage0;
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. The line with `$server::Mission` is there already; it must
   stay below the `Stage` lines. Then start the server in the game's main folder with `Starsiege.exe -s Server_Rescue.cs`.

   `TimeLimit` is in minutes. The stock 20 can end a rescue before its fifth call. `FragLimit` would end the
   map after a number of kills.

4. Drop in. The first call comes 15 to 20 seconds later.

If nothing happens, open the server's console and look for lines that begin with `rescueLib:` or `dataPostLib:`.

## Settings

Write them in the map's `.cs`, **after** the `exec` lines.

| Setting | At first | What it is |
|---|---|---|
| `$rsc_team` | Yellow | the players' team: `*IDSTR_TEAM_YELLOW`, `_BLUE`, `_RED` or `_PURPLE` |
| `$rsc_enemy` | Purple | the attackers' team; it must be another one |
| `$rsc_more` | 0 | so many attackers more in every wave |
| `$rsc_pilot` | 18 | how well they fight: 16 weak, 18 average, 20 good, 22 excellent, 24 elite. Never 1 to 15: on version 1.000 of the game such a number ends the server |

For the rescue:

| Setting | At first | What it is |
|---|---|---|
| `$rsc_calls` | 5 | the map ends after so many calls; 0: it goes on until the server's time limit |
| `$rsc_per` | 3 | one Herc is down for so many players on the field |
| `$rsc_near` | 150 | metres at which a Herc is found without a scan |
| `$rsc_search` | 300 | seconds until a Herc that nobody finds is lost |
| `$rsc_help` | 150 | seconds from the finding until help comes |
| `$rsc_waveEach` | 40 | seconds between two waves |
| `$rsc_nearest`, `$rsc_farthest` | 500, 1800 | metres from home between which the Hercs may lie |

For the data posts:

| Setting | At first | What it is |
|---|---|---|
| `$rsc_dataTime` | 90 | seconds the data runs |
| `$rsc_dataNear` | 200 | metres that count as near |
| `$rsc_dataGrace` | 10 | seconds with nobody near until it breaks off |
| `$rsc_dataLimit` | 420 | seconds until a post is lost; more than `$rsc_dataTime` |
| `$rsc_dataEach` | 35 | seconds between two waves |
| `$rsc_dataByScan` | true | false: the data starts as soon as a player is near, with no scan |

## In a map of your own

The first lines of each library say it step by step. In short:

- **Rescue:** `exec("rescueLib.cs");` after the stock libraries. In `onMissionStart()`:
  `rsc_start("MissionGroup/DropPointGroup", "MissionGroup/yellowBase/NavYellow");`. The first is a group of drop points
  or markers where the Hercs may lie, the second a marker in the players' base. In `onMissionEnd()`: `rsc_stop();`.
- **Data posts:** both `exec` lines, `rescueLib.cs` first. In `onMissionStart()` one `rsc_dataPost(building, name);` for
  each building, then `rsc_dataStart(home);`. Two short functions pass scans and destroyed buildings on: copy them from
  `TDM_Data_Posts.cs`.
- **The Score columns:** copy `getPlayerScore()` and `getTeamScore()` from an example map: one is for the players, the other
  for the team.
- One map has one of the two games, not both.

**Beside another library.** Every name here begins with `rsc_`, and the libraries replace no function of the map. So they
can stand beside another one that brings enemies or respawns, `respawnLib.cs` for example. If the other library has a
scoreboard of its own, or ends the map, choose which of the two does it: leave `getPlayerScore()` and
`getTeamScore()` out, or set `$rsc_calls = 0;` for the rescue. The data posts always end the map after the last post.
The rescue uses all three clocks on the players' screens, the data posts the first two: do not put them beside another
library with a clock of its own (`quickBattleLib.cs`, `leaderLib.cs`, the siege, match and CTF teamwork libraries). The pilot number 94 is used here.

The data posts need a line in `structure::onScan()` and one in `structure::onDestroyed()`. If your map or another library's
example has one of these functions already (`acesLib.cs` uses the first), do not write it twice: put all the lines into
the one function, one below the other.

**Before you host another map from the game's menu,** restart the game. These maps shut out every team but Yellow, and the stock `DM_` maps do not
open them again on the Create Game screen (read in the scripts, not tried in the game). The stock `CTF_` maps leave teams
shut in the same way.

## To undo it

Delete the four `.cs` files and the two copies `TDM_Rescue.mis` and `TDM_Data_Posts.mis`. Delete `Server_Rescue.cs` too, if
you made it, or take the maps out of the server file you put them in. Nothing else was changed. In a map of your own, take
out the lines you added.

## What is not known

- How long a shut-down Herc lasts under fire, and whether the Cybrids stay with it or turn to the players. The clock of
  150 seconds is a guess. Too hard: a smaller `$rsc_help`. Too easy: `$rsc_more = 1;`.
- Whether players see the shut-down Herc on their radar, and from how far they can scan a Herc or a building. If a
  building cannot be scanned, set `$rsc_dataByScan = false;`.
- How much the buildings stand when shots miss.
- How two or three clocks look at once on a player's screen.
- Whether computer vehicles find their way on every map: they drive straight ahead and can get stuck. One that is lost and
  far from everybody is taken away when its place is needed.

## Whose ideas these are

- Dynamix, *EarthSiege* and *EarthSiege 2*: search and rescue, holding a disabled Herc until help arrives, and taking the
  data of a post. Only the idea is taken, no file or text.
- Com. Sentinal [M.I.B.]: his `Martian_Recon.cs` has the data transfer with its timer, its abort when nobody is left, and the
  other player who takes over; his `Rescue_Technician.cs` the damaged friend who is found and guarded.
- Dolf Kooz: `rescue.cs`, a rescue for several players. Rock: the drop pod that brings a vehicle (`RocksHorsemen.cs`).
