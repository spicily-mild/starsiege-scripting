# Bring your kills home

In this game mode a kill gives no points yet: your vehicle carries it. Drive onto a repair, reload or Zen pad, and
what you carry becomes points. If your vehicle is destroyed first, it is lost.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

## What the players see

| Kills carried onto a pad | Points |
|---|---|
| 1 | 1 |
| 2 | 1 + 2 = 3 |
| 3 | 1 + 2 + 3 = 6 |
| 4 | 10 |
| 5 | 15 |
| each one more | 5 more |

- After each kill one line, for you alone: `You carry 2 kills, worth 3 points. Drive onto a pad before you are destroyed.`
- From the third carried kill on, everybody is told: `Ann carries 3 kills.` Now you are worth hunting. The others also
  read it when you bring three or more home, or lose them.
- The scoreboard has a new column, **Carried**. **Score** shows only what was brought home. Kills and Deaths stay.
- The pads go on repairing and reloading as always, with their waiting times. For the points you need not shut down.

## Who can play

- **Two players or more:** the deathmatch `DM_BringHome`.
- **One player or more, against the computer's Cybrids:** `TDM_BringHome`. Everybody is on one side. Nine Cybrids in
  three groups guard their posts, and destroyed ones come back.
- Any vehicle will do. Kills by computer vehicles bring nobody points.
- Only the server needs the files. Players download nothing.

## Files

| File | What it is |
|---|---|
| `bringHomeLib.cs` | the mode itself |
| `DM_BringHome.cs` | example map: deathmatch in the city, six pads |
| `TDM_BringHome.cs` | example map: all players against Cybrids; it also needs `respawnLib.cs` from the folder `respawns` |

All of them go into the folder `multiplayer` in your Starsiege folder.

## Setting up an example map

1. In `multiplayer`, make a copy of a stock map file under a new name. For the deathmatch: copy
   `DM_City_on_the_Edge.mis` and name the copy `DM_BringHome.mis`. For the Cybrids: copy `DM_Cold_Titan_Night.mis` and
   name the copy `TDM_BringHome.mis`. The files that came with the game stay as they are. Copy no `.vol` file.
2. Put `bringHomeLib.cs` and the map's `.cs` file beside it; for `TDM_BringHome` also `respawnLib.cs`.
3. `TDM_BringHome` only: your Starsiege folder must have a folder named `Temp`. If there is none, make it.
4. Start the game, choose Multiplayer, create a game and pick the map.
5. For a dedicated server (one started on its own, with a server file): the server files lie in the game's main folder,
   where `Starsiege.exe` is. Make a copy of the one that fits, under a new name, and open the copy in Notepad. Change
   the lines below where they stand. Do not write them a second time, because a later line wins. Then delete the other
   lines that begin with `$MissionCycling::Stage`.

   For the deathmatch, a copy of `Server_DM_ALL.cs`, named for example `Server_BringHome.cs`:

   ```
   $server::FragLimit = 0;
   $MissionCycling::Stage0 = "DM_BringHome";
   ```

   For the Cybrids, a copy of `Server_TDM_ALL.cs`, named for example `Server_BringHomeTeam.cs`. Its team lines hold for
   every map of the server, so give this map a server of its own:

   ```
   $server::FragLimit = 0;
   $MissionCycling::Stage0 = "TDM_BringHome";
   $server::TeamPlay = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamPurple = false;
   ```

   Start the server with `Starsiege.exe -s Server_BringHome.cs`, or with the other name.

Set a time limit (20 minutes, say), and leave the frag limit at 0: the frag limit counts plain kills, not these
points. When the time is up, kills still carried are lost. The next map load starts everybody at 0.

## Settings

Write them into the map's `.cs`, below the line `exec("bringHomeLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$bhm_most` | `5` | the most points one kill can be worth, a whole number from 1 up. With `1` every kill is worth 1 |
| `$bhm_tell` | `3` | from how many carried kills on everybody is told. `0`: never |
| `$rwn_wait` | `90` | `TDM_BringHome` only: seconds until a destroyed Cybrid comes back |

## In a map of your own

It is made for deathmatch and team deathmatch, on a map with pads. All 16 stock `DM_` maps have pads that count. On a
map made by a player, look into its `.cs`: a pad counts if its `trigger::onEnter` function calls `Zen::onEnter(`.

1. Write `exec("bringHomeLib.cs");` **below** `exec("multiplayerStdLib.cs");` and `exec("DMstdLib.cs");`.
2. Add the scoreboard:

   ```
   function initScoreBoard()
   {
      bhm_board();
   }
   ```

3. Copy the whole `vehicle::onDestroyed()` from `DM_BringHome.cs` into your map. If your map has one already, only
   write its last line into yours, before the closing `}`:

   ```
   bhm_onDestroyed(%destroyed, %destroyer);
   ```

4. The rules text of the stock game still says 3 points for a kill. `DM_BringHome.cs` shows how to write your own, with
   `setGameInfo()` in `onMissionLoad()`.

**Beside another library.** The game keeps only the last version of a function that it loads.

| The other script has its own | Do this |
|---|---|
| `vehicle::onDestroyed()` | keep one, with the last line of each library in it, as in `TDM_BringHome.cs` |
| `initScoreBoard()` | keep it. Write `bhm_start();` just before its `serverInitScoreBoard();` and let one column name `"bhm_getPoints"`, in the team table `"bhm_getTeamPoints"` |
| `Zen::onEnter()` | write `bhm_onPad(%object);` as its last line, or the pads give no points |
| `getTeamScore()`, as with `leaderLib.cs` | the column Score of the team list can show only one of the two scores: choose |
| capture the flag | not made for that: its own library has other points and another scoreboard |

## Taking it out

Delete the files you put into `multiplayer`, the new `.mis` copies among them (keep `respawnLib.cs` if another map
uses it), and the server files you made. In a map of your own take out the lines above. No file of the game was changed.

## Good to know

- Every pad is home to everybody. In team play the pads in the enemy's base count too, and your team keeps the points
  of a player who leaves.
- A kill made while you stand on a pad is carried like any other: drive off and on again.
- No points for a team mate, for buildings and turrets, or for a shot that hits after your own vehicle is gone.
- Choosing another vehicle in the vehicle lab, or leaving the server, loses what you carry. As always in Starsiege, the
  last one who hit you gets the kill.
- After hosting `TDM_BringHome` from Create Game, the boxes of the three other teams may stay grey there when you pick a
  map that does not set them itself, as most stock deathmatch maps do not. Start the game anew, and they are back.
- Two players who work together can still trade kills for points. The script does not stop that.

## What is not known

- How it plays: whether 5 is the right most, and whether the ways to the pads are too long or too short.
- Whether the pad's line and the new line can both be read when they come at the same moment.
- Whether three groups of Cybrids are too many for one or two players.
- What `respawnLib.cs` does not know yet: see the head of that file.

## Where the idea comes from

*Aces of the Deep* and *Red Baron II* (Dynamix): there a success counts only when you are home again. That each kill is
worth more than the one before was added here. Keeping what is carried on the vehicle is how ][)ull's Harvest maps
carry their ore. The two example maps are built on the stock maps by Chupie Doll and Youth in Asia, the vehicles that come
back on `respawnLib.cs`.
