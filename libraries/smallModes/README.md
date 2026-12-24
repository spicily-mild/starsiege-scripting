# Two small games: carry it off the map, and every point

Two extra games for deathmatch on maps the game already has. The ideas are from **CyberStorm 2** (its Recovery Mission
and its Race). Only the ideas were taken.

**Not yet played in the game; tried in a simulation of the script.**

| Game | What the players see | Example map |
|---|---|---|
| Carry it off | One yellow flag stands in the middle. Drive to it and you have it. Get it 900 m away, in any direction, and you win. Everybody else is after you. If you are destroyed, the flag lies there for anybody | `DM_Carry_It_Off.cs` |
| Every point | Five blue flags stand on the map. Whoever has been at all of them first wins the round, in any order. Shooting is allowed | `DM_Every_Point.cs` |

After a win the game goes on by itself 20 seconds later, until the server's time limit ends the map.

## Who can play

- **Two to eight players.** Two are enough. The more there are, the harder it is to get the flag away.
- **Alone** everything works, for practice, but a win is not counted. If the others leave in the middle of a round, that
  round still counts. Once everybody has left, that is over: who comes next needs a second player again.
- **Computer vehicles** can be on the map as enemies if your script puts them there. They never take the flag and never
  reach a point. The two example maps have none.
- Any Herc or tank will do. A light one is faster, a heavy one lives longer.
- Only the server needs the files. The players download nothing.

## The files

All go into the game's `multiplayer` folder.

| File | What it is |
|---|---|
| `smallModesLib.cs` | the two games; both maps need it |
| `DM_Carry_It_Off.cs` | an example map, on Dynamix's City on the Edge |
| `DM_Every_Point.cs` | an example map, on Dynamix's Moonstrike |

## Set it up

1. Copy `smallModesLib.cs` and the example map you want into `multiplayer`.
2. In the same folder, make a copy of the map file, and change nothing in it:
   - for carry it off: copy `DM_City_on_the_Edge.mis` and name the copy `DM_Carry_It_Off.mis`
   - for every point: copy `DM_Moonstrike.mis` and name the copy `DM_Every_Point.mis`
3. Start the game. Choose Multiplayer, Create Game, the new map, and Deathmatch. Leave the frag limit empty: it counts
   kills and would end the map in the middle of a round.
4. **For a dedicated server** (one started on its own, for others to join): the server files lie in the game's main
   folder, where `Starsiege.exe` is. Make a copy of `Server_DM_ALL.cs` there, name it for example `Server_Small.cs`, and
   open the copy in Notepad. Change these lines where they stand. Do not write them a second time, because a later line
   wins:

   ```
   $server::TeamPlay = false;
   $server::FragLimit = 0;
   $MissionCycling::Stage0 = "DM_Carry_It_Off";
   $MissionCycling::Stage1 = "DM_Every_Point";
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`; with one map only, write its name into the line
   with `Stage0` and delete the line with `Stage1` too. Leave the rest. Start the server with `Starsiege.exe -s Server_Small.cs`.

Do not copy the `.ted.vol` file. The new map uses the old one's.

## How to find the flag or the points

- **The scoreboard** shows each player his own way, for example `north-west 640 m`. The carrier reads how far it still is
  to the edge.
- **The N key** should show a marker with its distance, `nav point (148 m)`: the middle in the first game, each point in the second. In the
  first game that number also tells the carrier how far out he is.
- **A short message** comes when you drop in and when you reach a point. Everybody is told every 30 seconds where the
  carrier is.

## The rules that keep it fair

- A flag or a point counts only when you drive up to it. If you drop in beside it, or wait where it will appear, you must
  leave and come back.
- Nobody can sit on the flag. After 180 seconds it is put back in the middle.
- A flag that nobody takes for 60 seconds is put back too.
- If the carrier leaves the server, the flag lies where he was.
- The points you have reached stay yours when you are destroyed.
- Who joins late can play at once.

## Settings

Write them in the map's script, below the line `exec("smallModesLib.cs");`.

| Setting | Value | What it does |
|---|---|---|
| `$smo_near` | 40 | how close you must come, in metres |
| `$smo_worth` | 10 | points for a win (a kill is worth 3) |
| `$smo_needed` | 2 | players on the server from which on a win counts. Write 1 to play against computer vehicles alone |
| `$smo_pause` | 20 | seconds until it goes on after a win |
| `$smo_holdTime` | 180 | carry it off: seconds one player may have the flag |
| `$smo_lieTime` | 60 | carry it off: seconds a dropped flag lies there |
| `$smo_tell` | 30 | carry it off: seconds between the messages where the carrier is; 0 for none |
| `$smo_carryShape`, `$smo_pointShape` | `"team1.dts"`, `"team2.dts"` | the flag's colour: 1 yellow, 2 blue, 4 purple |

The places and the 900 metres stand in the map's `onMissionStart()`.

## In a map of your own

This is the smallest form. A map plays one of the two games.

```
$missionName = "DM_My_Map";      // your map's file name without .cs; the page "game info" shows it

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("smallModesLib.cs");

function onMissionStart()
{
   smo_carry(170, 340, 900);      // where the flag stands: x, y; then the metres to the edge
}

function onMissionEnd()
{
   logStandardMissionEnd();       // what the game's own function does
   smo_stop();
}
```

The page "game info" shows the ordinary deathmatch rules until you write your own. The example maps do it in
`onMissionLoad()`.

For the other game, write this in `onMissionStart()` instead, with 1 to 16 points:

```
   smo_point(300, 2235);
   smo_point(-760, 1082);
   smo_point(-2263, 1686);
   smo_everyPoint();
```

- **Choose places** on open ground, not in a building. In the mission editor you can read where an object stands.
- **Choose the edge** so that a slow Herc gets there in the 180 seconds: at 10 m a second it drives 1800 m in that time.
- **The scoreboard columns:** copy `initScoreBoard()` and `getPlayerScore()` from the example map.

**Beside another library:** this one replaces none of the game's own functions, so it gets along with most others. Not
with a game that makes vehicles glow, `baronLib.cs` or `leaderLib.cs` for instance: the glow of the flag's carrier and the
other one would take each other away, and nobody could tell which is which. If the other library
also has lines for `onMissionStart()` or `onMissionEnd()`, put both into the one function. If it has a scoreboard of
its own, add the columns `smo_wins`, `smo_done` and `smo_where` to that one.

## Undo it

Delete the files you put into `multiplayer`: `smallModesLib.cs`, the two example `.cs` files and the two copied `.mis`
files. Delete `Server_Small.cs` too if you made it. No file of the game was changed.

## What is not known

- Whether you can drive through a flag made by a script. You need not: 40 metres are near enough.
- Whether somebody can shoot such a flag to pieces. If so, the place goes on counting, and a new flag comes with the next
  round, or when the flag to carry is next put down.
- Whether the N key shows the markers from far away. In a test one was seen from 148 m.
- Whether 900 m, 180 seconds and the way round five points make a good game. They were chosen on paper: a round of every
  point is about 5 km of driving.
- In team play the games run, but each player plays for himself, and the N key may show nothing.
