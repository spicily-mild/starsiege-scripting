# Lessons: learn a game mode alone, step by step

A lesson is a map that teaches. It tells a new player one thing to do, sees by itself when it is done, and tells the
next. The enemies are a few weak computer Cybrids. Two lessons are ready, and you can write your own as a short list.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

## The two lessons

| Map | What the player learns | Steps |
|---|---|---|
| `CTF_Lesson_Flag` | capture the flag: find your own flag, use a repair pad, take the enemy's flag, bring it home, get your own back from a thief | 7 |
| `TDM_Lesson_Bases` | Capture and Hold: take a base by standing on its pad with the reactor off, scan an enemy, clear a base before you take it, defend it | 8 |

We expect about ten minutes for each. Both are in the Martian city, which is flat and easy to find your way in.

## What the player sees

- One message for each step, with the way to go:
  `3/7  Drive onto the repair pad and shut down. (...) (320 m, north-east)`. North is up on the map.
- The same message once more after a minute, and again when he drops in after he was destroyed.
- If a step is not done after 5 minutes, the lesson leaves it out and goes on.
- At the end `Lesson finished. Well done.`, and 20 seconds later the next map
  (a game from the Create Game screen starts the same lesson again).

In the flag lesson the flags, messages and scoreboard are those of the real game. If the player is destroyed with the
flag, the lesson goes back to the step where he fetches it.

The lesson about bases only teaches the way it is done. The bases do not change hands and give no points: that is the
work of the Capture and Hold library, which needs maps made for it.

## Who can play

- **One player** is what it is made for. Everybody is Blue.
- **Two or more** do the same lesson together: what one does counts for all. Who joins late reads the step that is on.
- When all have left, it begins again with the first step for the next one who comes.
- Any vehicle will do. The computer vehicles are made by the script.
- Only the server needs the files. Players download nothing.

## Files

| File | What it is |
|---|---|
| `lessonLib.cs` | the library; both maps need it |
| `CTF_Lesson_Flag.cs` | the lesson about the flag |
| `TDM_Lesson_Bases.cs` | the lesson about bases and pads |

All of them go into the folder `multiplayer` in your Starsiege folder.

## Setting it up

1. In `multiplayer`, make a copy of a map file that came with the game, under a new name, and change nothing in it:
   - for the flag: copy `CTF_City_on_the_Edge.mis` and name the copy `CTF_Lesson_Flag.mis`
   - for the bases: copy `DM_City_on_the_Edge.mis` and name the copy `TDM_Lesson_Bases.mis`

   Copy no `.vol` file.
2. Put `lessonLib.cs` and the lesson's `.cs` file beside it.
3. Go to the game's main menu, choose Multiplayer (again, if the game was running), create a game, pick the map and join
   as Blue.
4. **A dedicated server** (one started on its own, with nobody playing at it). The server files lie in the game's main
   folder, where `Starsiege.exe` is. Make a copy of `Server_TDM.cs` there and name it `Server_Lessons.cs`. Open the copy in
   Notepad and change these lines where they stand. Do not write them a second time: a later line wins.

   ```
   $server::FragLimit = 0;
   $server::TimeLimit = 45;
   $server::TeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamYellow = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamPurple = false;
   $MissionCycling::Stage0 = "CTF_Lesson_Flag";
   $MissionCycling::Stage1 = "TDM_Lesson_Bases";
   $server::Mission = $MissionCycling::Stage0;
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. The line with `$server::Mission` is there already; it must
   stay below the `Stage` lines. Then start the server in the game's main folder with `Starsiege.exe -s Server_Lessons.cs`.

   The game reads the team lines once, for all maps of that server. So do not mix the lessons with maps that need two
   teams. If a player reads "You are Blue" and is not, these lines are missing.

On the Create Game screen set team play, a time limit of 45 minutes too, and no frag limit (0, or the field left empty): a
frag limit ends the map after a number of kills. A lesson with every step left out takes about half an hour. While nobody
is in a vehicle the lesson stands still, so without a time limit somebody who stays in the wait room would hold it for ever.

The messages name the keys of the game's own key map: `T` nearest enemy, `I` scan, `N` next nav point, Enter on the
number pad for the reactor. Some of the other key maps in the game use other keys (`P` or `S` for the reactor).

## Settings

Write them into the map's `.cs`, below the line `exec("lessonLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$lsn_remind` | `60` | seconds until a step's message comes once more. `0`: never |
| `$lsn_skip` | `300` | seconds until a step that nobody does is left out. `0`: never |
| `$lsn_end` | `20` | seconds from the end of the lesson to the next map. `0`: the map goes on |
| `$lsn_pilot` | `17` | who drives the enemies: `17` weak, `18` average, `20` good. Never `1` to `15` |

## Your own lesson

A lesson is a list. This one has three steps. Its places are those of `DM_City_on_the_Edge.mis`: make a copy of that file
in `multiplayer`, name it `DM_My_Lesson.mis`, and save these lines as `DM_My_Lesson.cs` beside it:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("lessonLib.cs");

function onMissionStart()
{
   lsn_step("go", "MissionGroup/blueBase/NavBlue", 40, "Drive to the blue base.", "");
   lsn_step("pad", "MissionGroup/blueBase/NavHeal", 5, "Shut down on the repair pad.", "");
   lsn_step("destroy", "", "", "A Cybrid comes. Destroy it.", "my_enemy");
   lsn_start();
}

function my_enemy()
{
   lsn_clear();
   lsn_enemy(20, 234, -539, "");
}

function onMissionEnd()
{
   logStandardMissionEnd();
   lsn_stop();
}
```

### The kinds of step

A step is `lsn_step(kind, what, how much, text, function);`. The function may be `""`; else it is the name of one of
yours, and it runs when the step begins.

| Kind | What | How much | Done when |
|---|---|---|---|
| `"say"` | `""` | seconds | the time is over |
| `"go"` | the path of a marker or building | metres | a player is that near |
| `"pad"` | the path of the pad's marker or trigger | seconds | a player has stood there that long, reactor off |
| `"scan"` | `""`: an enemy of the lesson, or a path | `""` | it has been scanned, or is destroyed |
| `"destroy"` | `""`: all enemies of the lesson, or a path | `""` | all of it is destroyed |
| `"wait"` | a word of your own | `""` or a path | your map calls `lsn_did("word");` |

`lsn_enemy(vehicle number, x, y, mood);` makes an enemy, at most 8 at once. `20` is a Seeker, `21` a Goad. The mood `""`
guards its place, `"still"` stands there and does not shoot, and a path makes it go there. Take places where nothing
is built, for instance the map's drop points.

If the place of a `"go"` or `"pad"` step is deleted while the map runs, the step is left out.

Two kinds need a line more in your map; the lessons show both:

- `"scan"`: a copy of the game's `vehicle::onScan()` with `lsn_onScan(%this, %object);` as its last line
  (`TDM_Lesson_Bases.cs`).
- `"wait"`: `lsn_did("taken");` where the thing happens, and `lsn_undo("taken");` where it is lost again
  (`CTF_Lesson_Flag.cs`).

### Beside another library

The game keeps only the last version of a function that it loads. This library brings no
function of the game along, so it replaces nothing. For a `"scan"` step it needs its line in `vehicle::onScan()`: if your map
has that function already, for `acesLib.cs` for instance, write the lines of both into the one function.

The library uses no clock on the screen. When the lesson is over it ends the map: beside a library that does that too, set
`$lsn_end = 0;`. `CTF_Lesson_Flag.cs` has a whole `vehicle::onDestroyed()` and two flag triggers of its own, so it does not
go together with `ctfTeamworkLib.cs`.

If your map has an `onMissionStart()` or `onMissionEnd()`
already, write the lines above into those. A capture the flag map needs `initGlobalVars();` as the first line of its
`onMissionStart()`. The library uses pilot number 97.

**Before you host another map from the game's menu,** restart the game. The lessons shut out every team but Blue, and the stock `DM_` maps do not
open them again on the Create Game screen (read in the scripts, not tried in the game). The stock `CTF_` maps leave teams
shut in the same way.

## Taking it out

Delete the files you put into `multiplayer`, the two new `.mis` copies among them. Delete `Server_Lessons.cs`
too, if you made it, or take the maps' names out of the server file you put them in. No file of the game was changed.

## What is not known

- How it plays: whether the texts are clear to a beginner, and whether the times are right.
- Whether a computer vehicle finds its way through the streets. It stands on a drop point of the map and should need
  only one street. If one gets stuck out of reach, the step is left out after 5 minutes.
- Whether the harmless Cybrid stays harmless when it is shot at.
- Whether the thief shows the blue glow. The game gives it to players who carry a flag; here a script gives it to a
  computer vehicle.
- Whether the N key shows these nav points by name.

## Where the idea comes from

*Tribes* had training missions for the games people played on servers; only the idea was taken. The way of teaching, a hint and
a look every second, is that of the four training missions in Starsiege itself. Capture and Hold for Starsiege is by
Buckaroo Banzai and Kore, later Orogogus. The city is by Chupie Doll and Youth in Asia.
