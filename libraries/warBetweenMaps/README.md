# A war between the maps

**Not yet played in the game; tried in a simulation of the script.**

Blue and Red fight over a line of maps, from Venus to Titan. Whoever wins the battle on one map moves the front to the
next one. Whoever wins on the enemy's last map has won the war, and a new one begins. The state is written to a file, so
the war goes on tomorrow where it stopped today.

## What the players see

When you drop in on a map for the first time:

- `THE WAR: Blue holds Venus, Earth. Red holds Mars, Titan. This battle: the Moon. Blue needs 8 points, Red 8.`

When both sides are in the field:

- `The battle for the Moon begins.`
- Beside the clock on your screen: `Blue 3 of 8, Red 2 of 8`, and the time that is left.

At the end, ten seconds before the next map:

- `Blue wins the battle for the Moon, 8 to 5. Next battle: Mars.`
- or, after the last map: `Blue HAS WON THE WAR after 11 battles. Wars won: Blue 1, Red 0. Next battle: the Moon.`

The page "game info" shows the front, the last battle and the rules. In the team list, Score is the points of this
battle.

## The rules

- An enemy vehicle destroyed is 1 point. It is 2 points while the other side has at least twice as many players as yours.
  What a computer vehicle destroys is always 1 point.
- The first side with 8 points wins the battle. After 12 minutes the side with more points wins. As many on both sides:
  the front stands still, and the same map is played again.
- The side that has been driven back needs fewer points: 7 on the map next to the middle, 6 on its last one.
- Damaging your own side, or destroying yourself, gives nobody a point.
- If you leave, or stay out of the field for a minute, you no longer count as a player of your side. Nobody wins a
  battle by leaving or by hiding.
- If nobody at all is in the field, the battle waits for the next one to drop in, until its 12 minutes are up. A minute
  after the last player has left the server, the battle ends without a winner. Whoever comes next finds a fresh one.

## Who can play

- **Two people** are enough, one on each side or both on the same side.
- **Alone, or all on one side:** after half a minute, computer vehicles fight for the empty side, one more than you
  are, four at most. When a player joins that side, the ones still there fight on and no new ones come. They
  are taken off the map if the other side is the empty one later.
- Any vehicle the server allows.
- Only the server needs these files. The players download nothing, and they need only the maps that came with the game.

## The files

| File | What it is |
|---|---|
| `warBetweenMapsLib.cs` | the library |
| `TDM_Sector_War.cs` | the example: a war over five maps. This one script opens all five |
| `wbm_state.cs` | the war. The library writes this file |

All three go into the folder `multiplayer` of the game.

## Start it

1. In `multiplayer`, copy `DM_Moonstrike.mis` and call the copy `TDM_Sector_War.mis`. Change nothing in it. The game
   wants a file of this name to be there; the map that is played is chosen by the script.
2. Put the three files beside it.
3. **From the game:** Multiplayer, Create Game, pick `TDM_Sector_War`, choose team play, set the time limit
   to 60 and leave the frag limit empty. This map switches Yellow and Purple off. Restart the game before you host
   another map that needs them, for they may stay switched off.

   **On a dedicated server** (one started on its own, for others to join): the server files lie in the game's main
   folder, where `Starsiege.exe` is. Make a copy of `Server_TDM.cs` there, name it for example `Server_War_Maps.cs`, and
   open the copy in Notepad. Change these lines where they stand. Do not write them a second time, because a later line
   wins:

   ```
   $server::TeamPlay = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::TimeLimit = 60;
   $server::FragLimit = 0;
   $MissionCycling::Stage0 = "TDM_Sector_War";
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. Leave the rest. Start the server with
   `Starsiege.exe -s Server_War_Maps.cs`.

4. Join, choose Blue or Red, and drop in.

A battle lasts 12 minutes at most. A war over five maps needs at least three battles. Between two equal sides it is
about ten on average, by arithmetic: more than one evening.

## Settings

Write them in `TDM_Sector_War.cs`, below the line `exec("warBetweenMapsLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$wbm_goal` | `8` | points that win a battle |
| `$wbm_minutes` | `12` | the longest a battle lasts, 1 or more |
| `$wbm_help` | `1` | so many points fewer for each step the front is away from the middle. `0`: no help |
| `$wbm_bots` | `4` | the most computer vehicles for a side with no player, 1 to 4. `0`: none |
| `$wbm_pilot` | `18` | how good they are: `17` weak, `18` average, `20` good, `22` excellent, `24` elite |
| `$wbm_file` | `"wbm_state.cs"` | the file of this war |

With `$wbm_bots = 0;` a battle ends one minute after the last player of a side has left the server or stays out of the
field, or half a minute after he has dropped in on the other side. The side that still has players wins it if it is
ahead. If not, the front stands still. This is the right setting when two clans fight a war of their own: with computer
vehicles, one side alone can move the front.

## Your own line of maps

Change the `wbm_sector` lines in `TDM_Sector_War.cs`. They go from Blue's home to Red's:

```
wbm_sector("DM_Bloody_Brunch", "Venus");
wbm_sector("DM_Heavens_Peak", "Earth");
```

- First the map's file name without `.cs`, spelled exactly; then the name the players read, in plain letters.
- Take 3 to 9 maps, an odd number, so that there is a middle.
- Take only deathmatch maps (`DM_`) with drop points for Blue and Red. All the game's own `DM_` maps have them. One is
  not suited: `DM_Requiem_for_Gen_Lanz` moves players about. Capture the flag maps (`CTF_`) do not work here.
- When you host from the game's menu, leave out `DM_Impact` too: its meteor showers would go on on the maps after it.
- Another number of maps begins a new war at the next start of the server.
- For a second war beside this one, copy `TDM_Sector_War.cs` and its `.mis` under a new name. Copy `wbm_state.cs` too,
  and name the copy in `$wbm_file`.
- If a name is misspelled, the server's console says `invalid script file` with that name, and the map does not load.
  Correct the line and start the server again.

**In a script of your own:** copy the lines from `exec("warBetweenMapsLib.cs");` to `wbm_rules();` and the functions below
them.

**Beside another library:** write its `exec` line under `wbm_rules();`, and its calls into the four functions of
`TDM_Sector_War.cs`, below or above the line with `wbm_`. All the names here begin with `wbm_`. Two libraries that both
decide when a map ends do not go together, nor two that use the first clock on the screen (`setHudTimer(..., 1)`).
A computer vehicle from another library counts here like any enemy vehicle
when it is Blue or Red. Remember that the library then runs on every map of the war, so places written as numbers will
not fit. Do not write an `onMissionStart()` or `onMissionLoad()` of your own into `TDM_Sector_War.cs`: it would replace the
one each map brings along, and with it the map's sounds and what its pads do. So a library that asks for a line in one of
those two, `respawnLib.cs` for example, does not fit here.

**Between other maps:** the war may stand in a server's list of maps, with others before and after it. It goes on at its
next turn.

## Good to know

- On the server's console, `wbm_show();` prints the state of the war, and `wbm_new();` begins a new one. In a game you
  host yourself, type `focusServer(); wbm_new(); focusClient();`.
- Back up `wbm_state.cs` if you care for the war. Change it by hand only while the server is off. If it is damaged, a new
  war begins and the wars won are lost.
- If the server's own time limit, or an admin, ends the map during a battle, the side with more points has won it.
  The time limit runs from the first drop-in. So with `$wbm_bots = 0;` a battle can be cut short if somebody has waited
  alone for most of the hour.
- One server for each game folder. Two would write over each other's war.

## Undo it

Delete the three files, `TDM_Sector_War.mis` and your copy of the server file. Nothing else in the game was changed.

## What is not known

- **Whether the game accepts one script for several maps.** The script changes the name of the `.mis` before the game
  loads it. The game's own `stdlib.cs` reads the name at the right moment, but we know no script that ever did this. If
  it fails, you see the Moon with the sounds of another planet, or no map at all.
- Whether the line beside the clock fits on the screen.
- Whether 8 points and 12 minutes are right. They were chosen at a desk.
- Whether it goes together with other libraries. Only `records` was tried beside it, in the simulation.
- How well the computer vehicles find their way. They drive straight at a player.

## Where the ideas come from

A war that goes on from mission to mission: Red Baron II, CyberStorm and EarthSiege. Only the idea was taken. Orogogus
kept his Mercenaries, Inc. in a file in the same way, and [OF] Pincushion's `MapVote.cs` lets one map script decide which
map comes next.
