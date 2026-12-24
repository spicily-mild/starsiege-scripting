# Get the Baron

A deathmatch in which almost no kill counts, until somebody is a **Baron**.

- The first player to destroy somebody becomes a Baron. His vehicle glows, and everybody reads his name.
- Destroy a Baron: **1 point**, and you take his place and his colour.
- Destroy anybody while you are a Baron: **2 points**.
- Any other kill: nothing. A death costs nothing.
- With 8 players there are two Barons, with 12 three, with 16 four, each in a colour of its own. The computer vehicles of
  the second map count too: with its four, four people are enough for a second Baron.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

The idea is from Dynamix's *Red Baron 3-D*, whose multiplayer game "Get the Baron" has one to eight Barons. Nothing of
that game's files is used here.

## Who can play

- **Two people** are enough, and it is at its best with four or more. With two, a kill as a Baron is worth twice as much
  as winning the title, so it pays to stay alive.
- **Alone or with a few,** take the second map, `DM_Baron_Bots`. Four computer vehicles play along: they hunt the Baron,
  can become Baron themselves, and come back when they are destroyed.
- Any vehicle will do. Players need no files. Only the server does.
- It is for deathmatch, not for team play.

## What keeps the game going

| If | then |
|---|---|
| a Baron hides, stands shut down, or goes to the wait room | he loses the title four minutes after his last kill |
| a Baron leaves, or changes his vehicle | the last one who hit him gets the kill and the title. If nobody had, the title is free |
| a Baron destroys himself | the title is free, and the next kill wins it |
| a Baron destroys another Baron | 2 points. He keeps his own title, and the other one is free |
| players leave, and there is a Baron too many | he stays Baron, but a title that becomes free is not given again |
| somebody joins late | he reads the rules in one line. The scoreboard shows who is a Baron |
| the next map loads, this one again or any other | no Barons, no points, and none of the computer vehicles |

Two friends who take turns at dying can still make points, as in any deathmatch.

## The files

| File | What it is |
|---|---|
| `baronLib.cs` | the game itself. Every map needs it |
| `DM_Baron.cs` | an example map on `DM_Sacrifice_to_Bast`, for two players or more |
| `DM_Baron_Bots.cs` | an example map on `DM_Moonstrike`, with four computer vehicles |

## Setting it up

All folders are in your Starsiege folder, on the machine that runs the server.

1. Copy `baronLib.cs`, `DM_Baron.cs` and `DM_Baron_Bots.cs` into `multiplayer`.
2. In `multiplayer`, make a copy of `DM_Sacrifice_to_Bast.mis` and name it `DM_Baron.mis`.
3. Make a copy of `DM_Moonstrike.mis` and name it `DM_Baron_Bots.mis`. Change nothing in the copies, and copy no `.ted.vol`.
4. **To play from the Create Game screen:** go to the main menu, choose Multiplayer again, and pick `DM_Baron` or
   `DM_Baron_Bots`, as deathmatch. Leave the field FRAG LIMIT empty.
5. **For a dedicated server** (a server on its own, started with a server file): the server files lie in the game's main
   folder, where `Starsiege.exe` is.
   - Make a copy of `Server_DM_ALL.cs` and name it `Server_Baron.cs`. Open the copy in Notepad.
   - Change these lines where they stand. Do not write them a second time, because a later line wins:

     ```
     $server::FragLimit = 0;
     $server::TimeLimit = 20;
     $server::TeamPlay = false;
     $MissionCycling::Stage0 = "DM_Baron";
     $MissionCycling::Stage1 = "DM_Baron_Bots";
     ```

   - Delete the other lines that begin with `$MissionCycling::Stage`.
   - Start the server with `Starsiege.exe -s Server_Baron.cs`.

`FragLimit` would end the map after a number of kills, and it counts the worthless ones too. So let the time end it
(`TimeLimit`, in minutes).

**Did it work?** When you join, a line begins with "GET THE BARON:". After the first kill everybody reads
"... is a Baron now (purple)." The scoreboard has a column "Baron". If the server's window says "this server is set to
team play", look at `$server::TeamPlay` in the server file.

**To undo it,** delete the three `.cs` files, the two `.mis` copies and `Server_Baron.cs`. No stock file was changed.

## Settings

Write them in the map's `.cs` file, **below** the line `exec("baronLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$brn_forBaron` | 1 | points for destroying a Baron |
| `$brn_asBaron` | 2 | points for each kill of a Baron |
| `$brn_players` | 4 | one Baron for this many players (1 or more). There is always at least one |
| `$brn_most` | 4 | never more Barons than this, 1 to 4 |
| `$brn_hold` | 240 | seconds without a kill until a Baron loses the title. 0: never, and then a Baron who hides can stop the game |

For the rule of *Red Baron 3-D*, where the title itself earns nothing: `$brn_forBaron = 0;` and `$brn_asBaron = 1;`.

`DM_Baron_Bots.cs` has three more near its top: `$brnmap_bots` (how many computer vehicles, 0 to 8), `$brnmap_pilot` (how
good they are) and `$brnmap_back` (seconds until a destroyed one is back).

## In a map of your own

The easy way: copy `DM_Baron.cs` under your map's name, change `$missionName`, and bring over what your map does.

Into a deathmatch map that exists already:

1. Below `exec("DMstdLib.cs");` write `exec("baronLib.cs");`.
2. Copy the functions `initScoreBoard()`, `player::onAdd()` and `vehicle::onDestroyed()` from `DM_Baron.cs`. If your map
   has one of them already, keep yours and add only the line that starts with `brn_`, at its end.
3. As the last line of your `onMissionLoad()` write `brn_rules();`.

Computer vehicles take no part: guards cannot become Baron and are worth nothing. To let one play, write
`brn_bot(%vehicle);` once, right after you have made it.

**Beside another library:** each one asks for a line in `vehicle::onDestroyed()`. Write all the lines into one function,
one below the other, for a file can have only one `vehicle::onDestroyed()` in effect. A second game with its own points
and scoreboard does not fit, nor does one that makes vehicles glow (`smallModesLib.cs`, `leaderLib.cs`): one glow would
take the other away. `respawnLib.cs` does: what it brings back is a copy that does not take part in this game.

## What is different from Swarm and Tag

| | who is marked | who becomes it | points |
|---|---|---|---|
| **Tag** (Dynamix, 1998) | one, IT. The first to join | whoever **is destroyed by** IT | 10 for destroying IT, 5 for IT's kills, minus 2 for a death, minus 5 for shooting a wrong one. 100 wins |
| **Swarm** (Dynamix, then the community's `SwarmStdLib.cs`) | one, IT. The first to drop in | whoever destroys IT; the best player if IT leaves | by number of players: 2 to 10 for IT's kills, 1 to 4 for IT. Up to 2 lost for dying to IT. 50 or 150 wins |
| **IT is King** (Some1 & pD) | one, IT. The first to drop in | whoever destroys IT | the stock ones. The last IT wins |
| **Get the Baron** | none at first, then one to four, each in a colour | whoever destroys a Baron, or anybody while a title is free | 2 for a Baron's kills, 1 for a Baron. Nothing is lost, and the map's time ends it |

Swarm also keeps IT inside a boundary, puts hunters and IT on two teams and gives IT quick repair pads. This library has
none of that: a Baron who hides loses the title by time, and the game stays a plain deathmatch.

## What is not known

- How far away the glow is seen, and whether players tell the four colours apart. If not, set `$brn_most = 1;`.
- Whether four minutes, and one Baron for four players, are good numbers.
- How well the computer vehicles find a Baron who is far away, and whether four of them are too many for one player.

## Credits

The game: Dynamix's Red Baron 3-D. The scripts it learned from: Dynamix (`tagStdLib.cs`, `SWARM_Mai_Lay_Dan.cs`,
`DMstdLib.cs`), the unnamed authors of `SwarmStdLib.cs`, Some1 & pD with Com. Sentinal (`IT_is_King.cs`), Brother Youth
in Asia (`Starsiege_Football.cs`). The two maps are by Chupie Doll & Youth in Asia. Free to use and share, not to be sold.
