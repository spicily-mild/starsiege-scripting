# M.I.B. game maps

Six Starsiege multiplayer maps by the squad Men In Black (M.I.B.) that are games of their own. In one you build a base
while you play; the others are chess, an arena, a maze, a stunt park and a map for choosing the next map.

With this page you can run the maps on a server, and put the building tools of the first one into a map of your own.
**The maps' files are not included:** [The files](#the-files) says which downloads hold them.

| Map | What it is | Script by |
|---|---|---|
| [`Interactive_Mission_Editor`](#interactive-mission-editor) | players place and move buildings during the game | Com. Sentinal [M.I.B.] |
| [`SS_Chess`](#starsiege-chess-ss_chess) | chess for two, with vehicles as pieces | Com. Sentinal [M.I.B.]; terrain by Gen. Powio™ [MIB] |
| [`SS_Mega_Arena`](#mega-arena-ss_mega_arena) | matches with a choice of rules and arena | Gen. Powio™ [MIB] |
| [`Find_The_Cheese`](#find-the-cheese) | a maze that changes; find the hidden cheese | Com. Sentinal [M.I.B.] |
| [`SS_X-Games`](#starsiege-x-games-ss_x-games) | ramps and rails for stunts | Com. Sentinal [M.I.B.] |
| [`MIB_Control_Center`](#control-center-choosing-the-next-map) | shoot a target to choose the next map | Gen. Deathrow [M.I.B.] |

The files are dated from 2000 to 2002. All of this was read in the files. **It was not checked in a running game.**

## Before you start

- Only the Interactive Mission Editor is also a library: other maps can load it.
- **It is not a tool for making maps.** What players build is gone when the map ends.
- Only `SS_Chess` has a terrain of its own, which every player needs.
- The editor, the maze and `SS_X-Games` stand on **campaign** terrain. The pack brings a `repath.cs` for them. It may
  not be needed: their `.mis` files name the terrain with its folder.
- Players cannot use the Interactive Mission Editor without its key map.

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that many maps load |
| `exec()` | the command that loads another script |
| server file | a script that sets up a server and names its maps |
| key map | a file that says what each key does |
| global | a variable that starts with `$`. Every script can see it |
| player ID, vehicle ID | the number of a player, and the number of their vehicle |
| dot-operator variable | a value kept on a player or a vehicle, such as `%player.points` |
| callback | a function that the game calls, such as `player::onAdd()` when a player joins |
| trigger | an area that tells the script when a vehicle is in it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| stock | as it came with the game |

### On this page

1. [The files](#the-files) and [Installing and running](#installing-and-running)
2. [Interactive Mission Editor](#interactive-mission-editor): [the keys](#the-keys),
   [in your own map](#putting-it-into-your-own-map), [what it replaces](#what-it-replaces-in-your-map),
   [known problems](#known-problems-of-the-editor)
3. The other maps: [Chess](#starsiege-chess-ss_chess), [Mega Arena](#mega-arena-ss_mega_arena),
   [Find The Cheese](#find-the-cheese), [X-Games](#starsiege-x-games-ss_x-games),
   [Control Center](#control-center-choosing-the-next-map)
4. [Credits and sources](#credits-and-sources), [How we know](#how-we-know)

Skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## The files

`MIB_MapPackv6-1.zip` holds everything in this table.

| File | What it is | Where it goes |
|---|---|---|
| the map's `.cs` and `.mis` | the map | the server's `multiplayer\` folder |
| `Server_Find_The_Cheese.cs`, `Server_SS_X-Games.cs` | server files for these two maps | the game folder, beside the stock `Server_*.cs` files |
| `repath.cs` | lets the server find campaign terrain | the Starsiege folder (the readme says `multiplayer\`: see below) |
| `SS_Chess.ted.vol` | the terrain of `SS_Chess` | `multiplayer\` on the server and on **every player's** computer |
| `Mission_Edit_Keymap.cs` | key map for the Interactive Mission Editor | each player's `Keymaps` folder |
| `Universal_Keymap.cs` | key map for `SS_Chess`; you can play without it | each player's `Keymaps` folder |

The other four maps come with no server file: see [Installing and running](#installing-and-running). The M.I.B. ball
games have a page of their own, [`BALL_GAMES.md`](BALL_GAMES.md), and so have the [weapon and mine maps](MIB_WEAPON_MAPS.md).

<details>
<summary>Evidence and details</summary>

- **Other downloads:** `MIB_MapPack5.zip` and `mib_mappack6.zip` hold the same maps, but not `SS_Chess` with its key map,
  and not `SS_Mega_Arena`. `SS_Chess.zip` holds the chess map with its terrain and key map; `ssrv-ss_mega_arena.zip` the
  arena. `interactive_mission_editor.zip` has the editor's `.cs` and `.mis`, **but not its key map**.
- **Two more maps use the editor,** `MissionEd_King_of_the_Middle` and `MissionEd_Field`. They are in none of these
  downloads.
- One version of each script is known. Its sha256 checksum, to compare with yours, and its date in the zip file:

```
1c822adfe75f381c8c3d144cf201b0b3f61dc89d9a2f673b878b9ee4060d7809  Interactive_Mission_Editor.cs    2000-12-20
6b43e7b3549ded663a6775d203a4a3919e56388e9ad6eb4828a9d93e8a2e352f  Mission_Edit_Keymap.cs           2000-08-29
97fa7717f5bfe97b17681f215c83db414220c8c696a92ca65680c9d5a9f36bba  SS_Chess.cs                      2001-11-09
e4dbe04265f60fedaba0d9e5d869b14429329fecbb9bfcb67d5f5582bb4ef076  Universal_Keymap.cs              2001-11-07
6c12f2f1d3883f55122c44f3ed9c39d05933b6c16c9a0a01f5f658de3282f627  SS_Mega_Arena.cs                 2002-09-01
5e3d1c9a9ff368d2710e4121974d580fabe2308fa2b5578df00b416bcaf7c2cc  Find_The_Cheese.cs               2001-02-23
4e497250035e4af83e45bee54634f5af11c9e6a24a33253c58fda2cee214260b  SS_X-Games.cs                    2000-11-30
b3161829272130f5be1c7b53ed81f99c70ef0dca29875867cf817c98119bcb9e  MIB_Control_Center.cs            2000-04-21
0ad461763d13327a28eda3c7a04414c8ca8f202b7224351a9dfa8eda1c07d5fb  Control_Center.cs                2000-05-01
b4f4e324e5dda41be1f8922b3e71b11f323ede2c1529f28168a7d7dcad769126  MissionEd_King_of_the_Middle.cs  not known
325d3d4fa4fac56d649ff961407c82707a010d1f1313c79894c3fed8a974e8b3  MissionEd_Field.cs               not known
```

</details>

## Installing and running

### On the server

1. Copy the map's `.cs` and `.mis` into `multiplayer\`. For `SS_Chess`, copy `SS_Chess.ted.vol` too.
2. For the editor, the maze and `SS_X-Games`, copy `repath.cs` into the Starsiege folder, beside `Starsiege.exe`. Make a
   backup of one that is there already. It counts from the next start.
3. **The map has a server file?** Copy it into the game folder.
4. **It has none?** Copy the stock `Server_DM_ALL.cs` under a new name. Take out its `$MissionCycling::Stage` lines and
   put your map there instead:

   ```
   $MissionCycling::Stage0 = "SS_Mega_Arena";
   $server::Mission = $MissionCycling::Stage0;
   ```

5. In that copy, set team play and the teams as in the table. For `SS_Chess`:

   ```
   $server::TeamPlay = TRUE;
   $server::AllowTeamRed = FALSE;
   $server::AllowTeamBlue = FALSE;
   $server::AllowTeamYellow = TRUE;
   $server::AllowTeamPurple = TRUE;
   ```

6. Start the server with that file. [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) explains how.

| Map without a server file | `$server::TeamPlay` | Teams the author allows |
|---|---|---|
| `Interactive_Mission_Editor` | FALSE or TRUE | Red, Blue |
| `SS_Chess` | TRUE | Yellow, Purple |
| `SS_Mega_Arena` | TRUE | all four |
| `Control_Center`, `MIB_Control_Center` | TRUE | Red |

**Mind the time limit on `SS_Chess`:** a game in progress is lost when the map ends. The stock file sets 20 minutes.
Write `$server::TimeLimit = 0;` for the longest limit, one day.

### For each player

1. Put the key map in the `Keymaps` folder of the game.
2. Join the server. Press F11 and choose the key map from the list. Press F11 again.

**This replaces all your keys, not only the new ones.** To keep your own, copy the `bindCommand` lines with
`remoteEval` from the key map into your key map file, below its line `newActionMap( herc );`.

### What is logged

None of the maps writes a log file of its own. **The stock log lines with players' names and network (IP) addresses stay
in most of them:** one line for each kill, and the list of scores when a map ends.

<details>
<summary>Evidence and details</summary>

- **The log lines** [S, `missionStdLib.cs`]: `vehicle::onDestroyedLog()` writes the kill, `logStandardMissionEnd()` the
  scores. The kill line is gone in `SS_X-Games`. The scores are gone in the editor, the chess map and `SS_X-Games`, which
  have an `onMissionEnd()` of their own. The line for a player who joins is gone in all of them.
- **The key map steps** are from `MIB_MapPack5_Readme.txt`. The readme of 6.1 repeats them.
- **`repath.cs`:** the readme says "in the multiplayer folder along with all the maps". But stock `console.cs` runs
  `repath` before `multiplayer` is on the search path, and the game looks for it first in the game folder and
  `scripts\` [S, E; read, not run]. Slade's campaign packs put the same kind of file into the Starsiege folder [C]. More
  on it: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "Multiplayer maps on campaign terrain".
- **Whether `repath.cs` is needed at all:** the `.mis` files of the editor, `Find_The_Cheese` and `SS_X-Games` name the
  terrain with its folder, `campaign\Cybrid (Advanced)\cd1.ted.vol` [C]. Other packs with such maps come without a
  `repath.cs`. This was not tried.
- **The stock `Server_TDM.cs`** has the team lines already, but it allows few vehicles, 58 tons and tech level 5 [S]. The
  readmes name no server file for these four maps; to start from `Server_DM_ALL.cs` is this page's advice.
- `$server::TimeLimit` 0 means 1440 minutes, one day [E, 1.004; not run] ([`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md)).
- **Team settings** are read from each map's `setDefaultMissionOptions()`. The game uses that function only on the
  Create Game screen, so a dedicated server needs them in its server file [E, retail 1.000 and 1.004].
- **Who needs which file:** [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join". The terrains named in the `.mis`
  files are `DM_City_on_the_Edge` (arena, control centers) and the campaign's `cd1` (editor, maze, X-Games).

</details>

## Interactive Mission Editor

**Each player can build up to ten structures while the game runs, then move, turn or delete them.** There is no goal
and no rule beyond that; the usual deathmatch rules stay in force.

- **You build where your vehicle stands.** Set an offset first, or the building appears on top of you.
- **You choose from 38 shapes:** platforms, hangars, bridges, tunnels, a temple, a pyramid, even parked Hercs and Cybrid
  ships without a pilot.
- **You change a structure by shooting it.** One key chooses what your shots do.
- **You can change only your own structures.** On any other building the script answers with a message.
- **Your structures stay when you are destroyed.** They are deleted when you leave the server and when the map ends.

### The keys

| Key | What it does |
|---|---|
| Ctrl+S | builds the chosen shape |
| Ctrl+W | goes to the next setting: structure, rotation, angle, offset X, offset Y, offset Z |
| Ctrl+A, Ctrl+D | one step down or up in the current setting |
| Ctrl+Q | puts the current setting back to its start value |
| Ctrl+E | chooses what your shots do to your structures |
| Ctrl+F | deletes all your structures |

- **Rotation** turns the shape, in steps of 15 degrees. **Angle** tilts it.
- **The offsets are map directions:** X is east, Y is north, Z is up. They do not follow the way your vehicle faces.
- **Your shots delete at first.** Ctrl+E goes on to: 1 metre east, west, north, south, up, down; 15 degrees more; 15
  degrees less; normal fire.

**An example.** To put a bridge 40 metres north of you:

1. Press Ctrl+D until the chat shows `Mars Large Bridge`.
2. Press Ctrl+W four times, until it shows `Offset Y`.
3. Press Ctrl+D until it shows 40.
4. Press Ctrl+S.

<details>
<summary>Evidence and details</summary>

- **The steps grow:** an offset goes by 1 metre up to 25, then by 5, 10, 25 and 50, and stops at 500, where it turns to
  -500. The angle goes by 1 degree up to 45, then by 5, then by 15 [C, `offsetxToggle()`, `angleToggle()`].
- **What a key sends:** `remoteEval(2048, NAME);`, where 2048 is the server. The names, in the order of the table:
  `SetStructure`, `FunctionToggle`, `DecreaseNum` and `IncreaseNum`, `ResetZero`, `FireToggle`, `GlobalDelete`.
- The list of shapes is in `structureToggle()` and `structureToggle2()`.

</details>

### Putting it into your own map

**Any deathmatch map can have the editor.** The `.mis` needs nothing special: the `.mis` of the original map holds a
terrain and ten drop points. The work is in your map's `.cs`.

1. Copy `Interactive_Mission_Editor.cs` into `multiplayer\`, beside your map.
2. Load it at the top of your script, **below the other libraries and above your own functions**. The head of
   `MissionEd_King_of_the_Middle.cs` by \*IHI\*FATHER\*Plague Dog shows the order:

   ```
   exec("multiplayerStdLib.cs");
   exec("DMstdLib.cs");
   exec("Interactive_Mission_Editor.cs");
   ```

3. Write `$missionName` below these lines. The library sets that name too, and the last one counts.
4. Leave out the functions that [the next section](#what-it-replaces-in-your-map) marks "keep the library's".
5. Add the function below, so that players who stay from the map before can build too.
6. Tell your players to get `Mission_Edit_Keymap.cs`.

This is the function for step 5. **It is a suggestion made for this page, in none of the maps read for it:**

```
$missionName = "DM_My_Map";

function onMissionLoad()
{
   setGameInfo("CTRL+S build, CTRL+W next setting, CTRL+A / CTRL+D change it, CTRL+E weapon, CTRL+F delete all");
   %count = playerManager::getPlayerCount();
   for(%i = 0; %i < %count; %i++)
   {
      player::onAdd(playerManager::getPlayerNum(%i));
   }
}
```

**Why it is needed.** The library gives a player their start values in `player::onAdd()`. The game calls that only when
a player joins the server, not at each new map. Without values, a player who stays gets no shape, and Ctrl+W does
nothing. The function above calls it again for everyone.

<details>
<summary>Evidence and details</summary>

- `player::onAdd()` is not run again at a mission change; a player's dot-operator variables stay
  [C; R, retail 1.000 server, 1.003r client]. The library sets the start values in `player::onAdd()` and, for the
  players present, in `onMissionEnd()`. So its own maps can follow each other without the loop.
- **The two `MissionEd_` maps** load the library and then hold a copy of all its functions as well. The copy is in
  effect, as it comes later. Their welcome text is in a first `player::onAdd()`, which the copy further down replaces:
  players never see it.

</details>

### What it replaces in your map

**A function that your map defines below the `exec` line takes the place of the library's whole function.**

| Function | What the library does in it | In your map |
|---|---|---|
| `player::onAdd()` | gives the player their start values; shows a welcome | keep the library's, or copy its lines |
| `player::onRemove()` | deletes the player's structures | keep the library's, or copy its lines |
| `onMissionEnd()` | deletes all structures and sets everyone back | keep the library's, or copy its lines |
| `structure::onAttacked()` | does what the shooter has chosen with Ctrl+E | keep the library's |
| `onMissionLoad()` | music, and the help in the game info tab | write your own |
| `onMissionStart()` | Mars sounds | write your own |

**A building of your map that must react to shots** gets a script class. Write the function with that class in front,
such as `gate::structure::onAttacked()`. The library's function without a class stays for the players' structures.

**For a map with zen pads:** the library's `player::onRemove()` replaces a stock one that frees the pad of a player who
leaves. Write one with the lines of both. The stock one is in `multiplayerStdLib.cs`.

**Capture the flag and other modes.** The library loads the deathmatch library, so load your mode's library after it.
That library then has a `player::onAdd()` of its own, which replaces the editor's. Write one in your map that does the
work of both.

<details>
<summary>Evidence and details</summary>

- The library has no `vehicle::onDestroyed()`: death messages and kills stay those of `DMstdLib.cs`.
- `setDefaultMissionOptions()` is in the library too. Write your own if you host the map from the Create Game screen.

</details>

### Worth learning from the editor

**A word on the player decides what an event does.** Ctrl+E stores a word such as `"adjustzPos"`. When a structure
is hit, `structure::onAttacked()` reads the word of the player who fired, `%player.firefunction`, and calls the
function for it. So one event has ten effects, and each player chooses their own.

### Known problems of the editor

- **Ctrl+D stops at a rotation of 330 degrees.** The script calls a function that it does not have. Use Ctrl+A, which
  goes from 0 to 345, or Ctrl+Q to start again.
- **The keys still work on the maps that follow,** until the server restarts. What players build there is no longer
  deleted at the end of a map. Run editor maps on a server of their own.
- **Nothing checks that you have a vehicle.** Do not press Ctrl+S in the vehicle bay.
- **A structure you tilted may lose its tilt when you move it by shooting.** The script passes on the rotation, not the
  angle.

<details>
<summary>Evidence and details</summary>

- **Rotation:** `rotationToggle()` ends with a call to `rotationToggle2()` for every value from 330 on. No file read for
  this page defines that function. To mend this, write it into your map, like the library's `rotationToggle2Down()`: it
  has to turn 330 into 345, and 345 into 0.
- **Later maps:** functions survive a mission change, except the callbacks of vehicles, structures, turrets and
  triggers, which `loadMission()` deletes [S, `stdlib.cs`]. So the keys go on, and shots do nothing. The next map gets
  the stock `onMissionEnd()` again, and shapes that a script made stay over a mission change until a script deletes them
  [C].
- **Tilt:** the `adjust...()` functions call `setPosition()` without its last value. What the game then does with the
  tilt is not known.

</details>

## Starsiege Chess (SS_Chess)

**Two players play chess with vehicles as pieces, and everyone else can watch.** Blue has Terran pieces, Red has Cybrid
ones. Vehicles cannot hurt each other here: the script heals every hit.

**Players need `SS_Chess.ted.vol`,** the map's terrain. Without it they cannot join.

### Playing

1. Drive to the blue or the red controls and scan the ball "Call Match". The other player has 60 seconds to scan
   "Join In" at the other controls.
2. The script draws who begins.
3. Scan one of your pieces. A cursor appears over it.
4. Scan the arrows to move the cursor to the square you want.
5. Scan "Move Selected Piece".

**With a key map** you need not scan the controls. Two key maps work:

| Key | `Universal_Keymap.cs` | `HercBoost_Keymap.cs` |
|---|---|---|
| Ctrl+W, S, A, D | cursor up, down, left, right | the same |
| Ctrl+Q | selects the piece you have targeted | nothing here |
| Ctrl+E | moves the selected piece | nothing here |

### The rules it knows

- **It checks every move,** and refuses one that leaves your own King in check.
- **It knows castling, en passant and the promotion of pawns.** To castle, select the King and move the cursor to your
  Rook. For a promoted pawn, choose Queen, Knight, Rook or Bishop.
- **It announces check, but not checkmate or a draw.** The loser ends the game by scanning "Surrender".

| What a player of the match does | What happens |
|---|---|
| goes to the vehicle bay, or is destroyed | they have 60 seconds to come back, or they forfeit |
| leaves the server | the match is forfeited at once |
| joins the server during a match | they watch until it ends |

### Worth learning from its code

**A lock for a game with turns.** `$currentTurn` holds the player ID of the player whose turn it is. `$controlLock` is
true while a piece moves. Every control tests both before it does anything.

**One key map for every map.** `Universal_Keymap.cs` sends only which key was pressed or released:

```
bindCommand(keyboard0, make, control, "q", TO, "remoteEval(2048, makeQ);");
bindCommand(keyboard0, break, control, "q", TO, "remoteEval(2048, breakQ);");
```

The map decides what the key means, with a function such as `remoteMakeQ(%player)`. The file has Ctrl with Q, W, E, A,
S, D, F and R. The chess map has both functions of each key, blank ones where it does nothing.

### Known problems of the chess map

- **The end of a match stops every waiting `schedule()` on the server,** not only the map's own. It happens when a
  player surrenders, forfeits or leaves during a match. Timers of a server tool, such as repeated messages or a vote,
  stop with it.
- **After a challenge that nobody accepted, call the next one from the same side.** The script forgets to clear the
  first caller, so a call from the other side cannot be accepted. If that has happened, one of the two callers must
  leave the server; this clears both sides.
- **The test for check can be wrong around one square,** column 8, row 7, where a red pawn starts. A legal move
  may be refused there, or an illegal one allowed.

<details>
<summary>Evidence and details</summary>

- **The timers:** `flushConsoleScheduler()` in `player::onRemove()` (for a player of the match), `inActiveForfeit()`
  and `surrender()` [C].
- **The challenge:** `resetMatch()` clears `$matchCalled` but neither `$bluePlayer` nor `$redPlayer`.
- **The square:** `updateFutureVariables()` has the line `$square87.newPiece = $square78.piece;`. It should read
  `$square87.piece`.
- **A copy trap:** its `abs()` has no `return`. It works only because the game hands back the last value worked out. Add
  `return %answer;` if you copy it.

</details>

## Mega Arena (SS_Mega_Arena)

**Players choose a kind of match, an arena and whether it has repair pads, then fight it out.** The script builds the
chosen arena at each call.

1. Scan the three balls in front of the arena until each shows what you want.
2. Drive through the main gate. You are now calling a match.
3. Others join by driving through the same gate.
4. When it is full, or its waiting time is over and enough have joined, 30 seconds are counted down. The match lasts
   5 minutes at most.

### The matches

| Match | Players | Waiting time |
|---|---|---|
| 1 vs 1, 3-Way, 4-Way | 2, 3 or 4; it closes when it is full | 60 seconds |
| Royal Rumble | 5 to 16; it closes at 16 | 120 seconds |
| Team Skirmish | at least one in each team; players are shared out between Blue and Purple | 60 seconds |

In the last two, the caller can start early by driving through the gate again. The last one left wins; in the Team
Skirmish, the last team. When the time is up it is a draw.

| What a competitor does | What happens |
|---|---|
| is destroyed, falls out of the arena or leaves the server in the match | they are out |
| scans "Quit Match" or is destroyed before the match | they are out. The match may be cancelled: see below |
| joins the server during a match | they watch: the arena drops anyone else back outside |

**A match is cancelled before it starts** when its caller quits, when anyone quits a full match of 2 to 4, or when too
few are left. That player cannot call or join another for about 10 seconds.

### Settings of the arena

You set these at the top of `SS_Mega_Arena.cs`.

| Global | Default | Meaning |
|---|---|---|
| `$FountainDisabled` | False | True turns off the fountain that players can scan |
| `$MatchTypeDisabled1` to `5` | False | True takes out 1 vs 1, 3-Way, 4-Way, Royal Rumble, Team Skirmish |
| `$ArenaDisabled1` to `5` | False | True takes out Open, City, 4-Corners, Complex, Minefield |
| `$PadsDisabled1`, `$PadsDisabled2` | False | True takes out "no pads" or "pads" |
| `$DefaultMatchType`, `$DefaultArena` | 1 | what a player starts with, 1 to 5, in the order above |
| `$DefaultPads` | 1 | 1 is no pads, 2 is pads |

**Never disable all of one group.** The author warns of it. The code shows why: a scan then looks for the next allowed
choice for ever.

### Worth learning from the arena's code

**Copies of objects that wait in the map.** The `.mis` has a group `StoredObjects` with a pad, a mine, a bomb and their
triggers. The script saves one to a file and loads it as a new object:

```
storeObject($Bomb,"CopyObject2.tmp");
%o = loadObject("Arena Prop","CopyObject2.tmp");
setPosition(%o,%x,%y,101);
```

The copy brings its script class with it, so `Bomb::Structure::onDestroyed()` answers for each bomb.

### Known problems of the arena

- **A Team Skirmish does not close when eight have joined.** More players can come in until it starts. From the ninth on
  they all go to Purple.
- **Mines do nothing in a Team Skirmish.** They go off only under the Red team, and the skirmish is Blue against Purple.
- **"Blown to pieces by a mine" is never shown,** and near players get no flash.
- **Wins, losses and draws are not set back for a new map.** They last as long as the player stays on the server.

<details>
<summary>Evidence and details</summary>

- **Eight players:** `checkForCompetitors()` tests `$ReadTeam == 4`, a name that nothing sets. `JoinUp()` has places up
  to 16. Places 1, 3, 5 and 7 are Blue, all others Purple.
- **Mines:** `Mine::Trigger::onEnter()` begins with `if(getTeam(%v) == "Red Team")`. In the other matches
  `countdown()` puts every competitor in Red. The loop for the flash runs to `%c`, which is never set there.

</details>

## Find The Cheese

**A maze hides one cheese. Whoever drives into it scores 10 points, the maze changes, and the cheese is hidden again
3 seconds later.**

- The cheese has 25 hiding places. Ten doors open or shut at random.
- Shooting is allowed. A kill gives 3 points, a death costs 2.
- The script hides every vehicle from radar.
- The server file ends the map after 20 minutes. Points then start again at 0.
- Nobody but the server needs a file. `Server_Find_The_Cheese.cs` comes with the map.

**To change the points,** edit `$killPoints`, `$deathPoints` and `$cheesePoints` near the top of `Find_The_Cheese.cs`.

### Worth learning from the maze's code

**A draw that never gives the same number twice running.** `randomHide()` keeps the last number and draws again while
it comes back:

```
while(%num == $lastNum)
{
   %num = randomInt(%low, %high);
}
```

There must be at least two numbers to draw from, or the loop never ends.

**A door is a shape with an animation.** `playAnimSequence($door1, 0, %state1);` plays it forward when `%state1` is true
and backward when it is false. `changeMaze()` does this for all ten doors.

**To build a maze like it,** the `.mis` needs shapes named `cheese`, `cheeseFlag` and `door1` to `door10`, a trigger
`cheeseTrigger` with that script class, and markers `hide1` to `hide25` in a group `hide`. All of it, the group too, is
directly in `MissionGroup`.

## Starsiege X-Games (SS_X-Games)

**A park of ramps and rails. Drive onto one, and the script carries your vehicle through a stunt and gives points.**
You do not steer during the stunt.

| Stunt | Points |
|---|---|
| ramp, big air mode | 2 for each metre of height; 3 on the wall |
| ramp, grind mode | up to 300: a grind drawn at random, times 40 to 100 percent |
| quarter pipe grind | 100, 300 or 500 |
| rail, box or stair rail | 200, 200, 300 |
| jump over the gap or the boxes | 200, 150 |
| half-pipe transfer | 300, or 500 with a grind |
| through a hoop, through the triple hoops | 100, 300 |
| air time | 10 at every contact with the trigger |

- **Scan the floating balls** to change the ramps between big air and grind. The choice is yours alone.
- **On some ramps one try in 15 is a wipeout,** which destroys your vehicle. So does the death pit, always.
- **Between two stunts** you wait 3 to 10 seconds, depending on the stunt.
- **Only the server needs files.** `Server_SS_X-Games.cs` comes with the map. It bars a list of vehicles, and missiles,
  mines and some other weapons.

### Worth learning from the stunt code

**A path made of small steps.** One function moves the vehicle 10 metres in one direction. A stunt is a list of such
steps, 0.1 seconds apart:

```
jumpNorth45(%object);
schedule("jumpNorth45(" @ %object @ ");",0.1);
schedule("goUp(" @ %object @ ");",0.2);
```

**Two marks against a double start.** A path must not begin while another runs. The trigger tests two values on the
player. `.stuntlock` is `"locked"` while the path runs. `.stunt` is `"waiting"` during the pause after it.
`vehicle::onAdd()` sets both free, so a player who was destroyed in a stunt can start again.

### Known problems of the stunt map

- **The six quarter pipes test the lock but do not set it.** A second trigger touched on the way can start a second
  path.
- **There are no death messages:** the map's `vehicle::onDestroyed()` is blank on purpose.

## Control Center: choosing the next map

**One map in which players choose what is played next. Each floating target stands for a map. The first one that is hit
wins, and that map starts 5 seconds later.** When it ends, the server comes back to the Control Center.

| Script | What it is |
|---|---|
| `MIB_Control_Center.cs` | ready to run, with 16 maps of the pack |
| `Control_Center.cs` | a template: you fill in your own 16 maps |

**Your server must have every map on the list.** The 16 maps of the ready one are all in `MIB_MapPackv6-1.zip`.

### Making your own

1. Copy `Control_Center.cs` and `Control_Center.mis` into `multiplayer\`. Keep the names: the script writes
   `"Control_Center"` as the map to come back to.
2. Fill in the 16 names at the top. They must be the names of the map files, without `.cs`. **The first is `$map`,
   without a number.** The `$map1` in the file's own comment is wrong:

   ```
   $map = "DM_Mars_Battle";
   $map2 = "DM_Rome";
   ```

3. **Leave none empty, and check each name.** After a name with no map behind it, the server stands with nothing loaded.
4. In your server file, set `$MissionCycling::Stage0 = "Control_Center";` and list no other map. A map listed after
   `Stage1` would come in between before the server returns.

### How it does it

Each target has a script class. This is the first one of `MIB_Control_Center.cs`, shortened:

```
function battle::structure::onAttacked(%this, %attacker)
{
   if($shoot == false)
   {
      $shoot=true;
      $MissionCycling::Stage0 = "DM_Mars_Battle";
      $MissionCycling::Stage1 = "MIB_Control_Center";
      $server::Mission = $MissionCycling::Stage0;
      schedule("missionEndConditionMet();",5);
   }
}
```

- **`$shoot`** makes only the first hit count. The line `$shoot = false;` stands outside any function, so it runs again
  each time the Control Center is loaded.
- **`missionEndConditionMet()`** ends the map, and the server goes on to the next.

<details>
<summary>Evidence and details</summary>

- **Which target is which map in the template,** by script class: `battle` is `$map`; then `tower`, `aquatica`,
  `aquaticadam`, `sky`, `rome`, `nova`, `pit`, `mine`, `la`, `cage`, `complex`, `bowl`, `tube`, `rebel` and `deep` are
  `$map2` to `$map16`. The `.mis` has all of them, and a `help` target.
- **A name with no map** stops the cycle of maps: the server stays up with no mission [R, 1.004 and 1.000]. An empty name
  was not tried.

</details>

## Credits and sources

- **Com. Sentinal [M.I.B.]**: the Interactive Mission Editor, `MissionEd_Field`, `SS_Chess`, `Find_The_Cheese`,
  `SS_X-Games`. Lead designer of the map packs.
- **Gen. Powio™ [MIB]**: `SS_Mega_Arena`, the terrain of `SS_Chess`.
- **Gen. Deathrow [M.I.B.]** (Maj. Deathrow in the template): the two Control Centers, with help from Com. Sentinal.
- **\*IHI\*FATHER\*Plague Dog**: `MissionEd_King_of_the_Middle`.

The two key maps name no author.

Files read: the scripts and `.mis` files of the maps above, the key maps, both server files, the readmes of packs 5 and
6.1, and the stock libraries and server files. The readmes only name the chess map, the arena and the Control Centers.

## How we know

This page was read in the maps' scripts, `.mis` files and readmes; nothing was checked in a running game. The tags:

- **None, or [C]:** from these files. **[S]:** from the scripts that came with the game.
- **[R, exe]:** seen in a run of that version of the game. 1.003r is the community's 1.003 build of 2021.
- **[E, exe]:** read in the game's program. This is the weakest: doubt it first.

The facts with [R] and [E] come from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). They are about the game in general, not these maps.
