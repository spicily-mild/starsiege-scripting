# Protect your leader

A game for two teams. In every round each team has a **leader** and a **decoy**. Both glow in the colour of their team.
Your own team knows who is who. The enemy sees two glowing vehicles and does not know which one counts. When a leader
is destroyed, the other team wins the round, and a new round starts a few seconds later.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

The idea comes from **VIP Assassination** by Nagorak, a mod for Starsiege: Tribes. Only the idea was taken.

## What the players see

1. When both teams have somebody in the field, the chat says that the round starts in 15 seconds.
2. At the start everybody is back at the own base, repaired and reloaded. Chance picks the leader and the decoy of each
   team, and both begin to glow. Each player reads one line: "YOU ARE THE LEADER", "YOU ARE THE DECOY" or "Protect your
   leader, Ann. The decoy is Bob." A clock counts down the round.
3. A decoy is destroyed: everybody reads that it was only the decoy. That team has no other decoy in this round.
4. A leader is destroyed, by the enemy, by a team mate or by an accident: the other team wins the round.
5. After five minutes without a winner the round ends with no point, and the next one begins with other leaders. So
   nobody gains by hiding or by standing still.
6. The team that first has five rounds wins, and the server loads the next map.

A destroyed player drops in again at once, as in every team game. Nobody sits out a round.

**If somebody leaves the server:**

- When everybody has left, the rounds won go back to 0. Who comes next begins a new game. The time limit of the map does
  not begin anew (read in the game's program, not seen in play), so the next map may cut that game short.
- The decoy follows a leader who leaves, or another team mate if there is no decoy.
- If the enemy was the last to hit the leader, his leaving counts as his fall. The game gives the enemy that kill too.
- The vehicle lab destroys your vehicle. A leader who goes there loses the round. The game information says so.
- While no player at all is in the field, the computer's vehicles play the round to its end. The next one waits for a player.

## How many players it needs

| Players | What it is like |
|---|---|
| more than seven on one side | the game goes on, but only seven of a side are taken back to the base: a team has seven drop points there. The rest are repaired where they stand. Now and then two may still arrive on one point |
| four and more | the game as it is meant: from two against two on, each team has a leader and a decoy |
| three | the single player is a leader without a decoy |
| two | one against one, a duel for rounds. Better: the map with computer vehicles |
| one or two, or uneven teams | `TDM_LeaderBots.cs`: five computer vehicles on each side. In a team with fewer than two players in the field, the computer's guards may be leader or decoy too |

Any human or Cybrid vehicle will do. Players download nothing.

## The files

| File | What it is | Where it goes |
|---|---|---|
| `leaderLib.cs` | the game itself, for any team map | the folder `multiplayer` |
| `TDM_Leader.cs` | an example map, Blue against Red, players only | the folder `multiplayer` |
| `TDM_LeaderBots.cs` | the same map with computer vehicles | the folder `multiplayer` |
| `respawnLib.cs` | brings computer vehicles back; only for `TDM_LeaderBots.cs`; it is in the folder `respawns` beside this one | the folder `multiplayer` |

Only the server needs them.

## Setting it up

1. Open the folder `multiplayer` in your Starsiege folder.
2. Copy the files above into it.
3. Make a copy of `DM_Cold_Titan_Night.mis` in the same folder and name the copy `TDM_Leader.mis`. For the map with
   computer vehicles make another copy, `TDM_LeaderBots.mis`. Change nothing in the copies, and leave the file
   `DM_Cold_Titan_Night.ted.vol` alone: do not copy it.
4. Only for the map with computer vehicles: see that there is a folder named `Temp` in your Starsiege folder. If not,
   make one.

**To host from the game's menu:** choose Multiplayer, Create Game, the map, and Team Play. Leave the frag limit empty: it
counts kills and would end the map before a team has its five rounds.

The map leaves out Yellow and Purple. Their boxes may stay grey when you pick another map afterwards that does not set them
itself, as most stock deathmatch maps do not. Start the game anew, and they are back.

**For a dedicated server** (a server started on its own, for others to join):

1. The server files lie in the game's main folder, where `Starsiege.exe` is. Make a copy of `Server_TDM_ALL.cs` there and
   name it, for example, `Server_Leader.cs`.
2. Open the copy in Notepad. Change these lines where they stand, so that they read as here. Do not write them a second
   time: a later line wins. The game reads the team lines only there.

   ```
   $server::FragLimit = 0;
   $server::TimeLimit = 30;
   $server::TeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamPurple = false;
   $MissionCycling::Stage0 = "TDM_Leader";
   $MissionCycling::Stage1 = "TDM_LeaderBots";
   ```

3. Delete the other lines that begin with `$MissionCycling::Stage`. If you want one of the two maps only, name it at `Stage0`
   and delete `Stage1` too.
4. Start the server with `Starsiege.exe -s Server_Leader.cs`.

The time limit is in minutes. With less than 30 the map may end in the middle of a game. A frag limit would end it after so
many kills.

## Settings

Write them into the map file, below the line `exec("leaderLib.cs");`.

| Setting | Normal | What it does |
|---|---|---|
| `$ldr_time` | 300 | seconds a round may last; at least 30 |
| `$ldr_pause` | 15 | seconds between two rounds; at least 5. If a player of a team is still choosing a vehicle, it waits up to 15 more. In a map with computer vehicles make it longer than `$rwn_wait` of `respawnLib.cs`, or a team can start without a decoy |
| `$ldr_spots` | 7 | drop points of one team in your map, 7 in nearly every stock map. No more players of a side than this go back to the base at the start of a round |
| `$ldr_win` | 5 | rounds a team needs to win the game; 0 means that it goes on until the time limit |

## Putting it into a map of your own

The map must be made for teams: every team needs its own drop points. The stock `DM_` maps have them for all four
colours. Choose two teams.

1. Write `exec("leaderLib.cs");` below the lines that load `multiplayerStdLib.cs` and `DMstdLib.cs`.
2. In your `onMissionStart()` write `ldr_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);` with the two colours you want.
3. In your `onMissionEnd()` write `ldr_stop();`.
4. Copy these four functions from `TDM_Leader.cs` into your map: `player::onRemove`, `vehicle::onAdd`,
   `vehicle::onDestroyed` and `getTeamScore`. If your map has one of them already, keep yours and add only the line that
   begins with `ldr_`, as the last one inside it (in `getTeamScore`: in place of what is there).
5. For computer vehicles that may lead, write `ldr_bots("MissionGroup/myGroup");` for each group, below `ldr_start`.
   Use different types of vehicle in such a group: the chat names a computer vehicle by its type.
6. Let players in for these two teams only, as shown above for the server file.

**Beside another library:** it uses names that begin with `ldr_` only. Where two libraries want a line in the same
function, write both lines, one below the other. With `respawnLib.cs`, `ldr_onDestroyed` comes first and
`rwn_onDestroyed` after it. Do not use it together with another game that makes vehicles glow, uses the same clock
(number 1 of `setHudTimer()`) or ends the map by itself. That includes capture the flag, where the vehicle with the flag
glows, and `baronLib.cs` and `smallModesLib.cs`. With `bringHomeLib.cs` the column Score of the team list can show only
one of the two scores.

## Taking it out again

Delete the files you copied into `multiplayer`, `TDM_Leader.mis`, `TDM_LeaderBots.mis` and
`Server_Leader.cs`. No file of the game was changed. In a map of your own, delete the lines that begin with `ldr_` and the
`exec` line.

## What is not known yet

- How far away the glow can be seen, by day or on a cloaked vehicle, and whether it stays when a vehicle is put back to
  its base.
- Whether a scan or the target display shows the enemy something that gives the leader away. The script tells nothing.
- How it looks to a player when his vehicle is suddenly back at the base.
- How the computer's raiders find their way between the two bases of the example map.
- Whether five minutes and five rounds are the right numbers.

## Whose work is in it

The glow and the clock are used as in Dynamix's capture the flag and in `Starsiege_Football.cs` by Brother Youth in Asia.
A player whom his team protects comes from King of the Hill (`KOTHstdLib.cs`, by Dynamix and by RedPhoenix). The repair in
several steps is Rock's. The example map stands on `DM_Cold_Titan_Night` by Chupie Doll and Youth in Asia.
