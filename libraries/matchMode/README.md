# Match mode: ready, go, and rounds

Two script files for arranged fights on the maps you already have: deathmatch, team deathmatch and capture the flag.
Use one of them, or both together.

- **`matchReadyLib.cs`: ready, countdown, go.** Players practise until everybody has said "ready". Then all scores are 0,
  every vehicle is repaired and stands on a drop point, and the match begins.
- **`matchRoundsLib.cs`: rounds.** The last one, or the last team, with a vehicle wins the round. The best of five rounds
  wins the match.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

## What the players see

1. **Practice.** They drop in as always. Shots do no damage and points do not count.
2. **Ready.** A player shuts down the reactor for 3 seconds (in the game's standard keys: Numpad Enter) and may power up
   again. Everybody reads: `Ready: Ann. Holding things up: Pia, Rob.`
3. **Nobody holds up the others for ever.** A minute after the first one is ready, the match starts all the same.
4. **Countdown and go.** Ten seconds to power up. Then repaired, reloaded, on a drop point, all scores 0.
5. **The match.** Without rounds it lasts 10 minutes, and the best score wins. With rounds:
   - Who is destroyed drops in again at once, but at a place far away from the round. There he fights the others who are
     out. In the next round all are together again.
   - After 3 minutes comes **sudden death**: the next hit destroys.
   - One minute later the round is over. The team with more vehicles left wins it. In a deathmatch, or with as many on
     both sides, nobody does.
6. **The end.** Everybody reads who has won. Ten seconds later the server loads its next map.

## Who can play

- Two players are enough. The players need nothing: only the server has the files.
- For a team match there must be a player in each of two teams.
- Computer opponents: the ready file alone works, with `$mtm_readyPlayers = 1;`. The rounds count players only, so they
  are not for "players against the computer".

## The files

| File | What it is |
|---|---|
| `matchReadyLib.cs` | practice, ready, countdown, go, the end of the match |
| `matchRoundsLib.cs` | rounds, sudden death, the place for those who are out |
| `DM_MatchMode.cs` | example with both: deathmatch or team deathmatch, on the stock map City on the Edge |
| `CTF_MatchMode.cs` | example with the ready file alone: capture the flag, on the stock map Winter Wasteland |

## Try it, step by step

All these files go into the folder `multiplayer` in your Starsiege folder.

1. Copy `matchReadyLib.cs`, `matchRoundsLib.cs` and `DM_MatchMode.cs` into it.
2. Make a **copy** of `DM_City_on_the_Edge.mis` and name the copy `DM_MatchMode.mis`. Change nothing in it, and copy no
   other file.
3. If the game is running, go back to its main menu and choose Multiplayer again. Otherwise it does not see new files.
4. Create a game with the map `DM_MatchMode`. Set the frag limit to 0 and the time limit to 40 minutes.
5. Drop in with a second player, shut down for 3 seconds each, and watch the countdown.

For capture the flag do the same with `CTF_MatchMode.cs` and a copy of `CTF_Winter_Wasteland.mis`.

**On a dedicated server** (one started on its own, with a server file): the server files lie in the game's main folder,
where `Starsiege.exe` is.

1. Make a copy of the stock file that fits, and name it `Server_Match.cs`:

   | You want | Copy |
   |---|---|
   | `DM_MatchMode`, everybody against everybody | `Server_DM_ALL.cs` |
   | `DM_MatchMode` as a team match, red against blue | `Server_TDM_ALL.cs` |
   | `CTF_MatchMode`, blue against purple | `Server_CTF.cs` |

2. Open the copy in Notepad. Change these lines where they stand. Do not write them a second time, because a later line
   wins:

   ```
   $server::FragLimit = 0;
   $server::TimeLimit = 40;             // longer than practice and match together
   $MissionCycling::Stage0 = "DM_MatchMode";
   ```

   For capture the flag write `"CTF_MatchMode"` there. The teams in `Server_CTF.cs` are right already.
3. For the red and blue team match change these lines too:

   ```
   $server::AllowTeamRed = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamPurple = false;
   ```

4. Delete the other lines that begin with `$MissionCycling::Stage`. With this one map in the list the server plays match
   after match.
5. Start the server with `Starsiege.exe -s Server_Match.cs`.

## Settings

Write them into your map's `.cs`, **below** the `exec` lines.

| Setting | Normal value | What it does |
|---|---|---|
| `$mtm_readyPlayers` | 2 | players needed to start a match. If some leave later, the others play on |
| `$mtm_readyLongest` | 60 | seconds the others have after the first one is ready |
| `$mtm_readyCount` | 10 | seconds of countdown |
| `$mtm_matchMinutes` | 10 | length of a match without rounds; 0: the map ends as it always does |
| `$mtm_ctf` | false | set it to `true` in a capture the flag map |
| `$mtm_roundKind` | "last" | the kind of round, see below |
| `$mtm_bestOf` | 5 | most rounds in a match. It ends earlier when nobody can catch up |
| `$mtm_roundTime` | 180 | seconds until sudden death |
| `$mtm_suddenTime` | 60 | seconds of sudden death |
| `$mtm_roundPause` | 10 | seconds between two rounds |
| `$mtm_sideX`, `$mtm_sideY` | "" | the place for those who are out, if you want to choose it. Empty: the script looks for one |

**The kinds of round:**

- `"last"`: the last one or the last team alive wins the round.
- `"third"`: deathmatch for four and more. Destroyed vehicles come back. After each round the third of the players with
  the fewest kills is out of the match, until two are left for the final. The final starts fresh.
  Who did not drop in at all in a round goes first.
- `"flag"`: capture the flag. The first flag brought home wins the round. Destroyed vehicles come back until sudden
  death. The head of `CTF_MatchMode.cs` says which lines to change for it.

The text on the game info screen of `DM_MatchMode` describes `"last"`. For another kind change it in `onMissionLoad()`.

## In a map of your own

Your map needs these lines. The example maps show them in place.

1. Below the `exec` lines of the stock libraries:

   ```
   exec("matchReadyLib.cs");
   exec("matchRoundsLib.cs");
   ```

   In a capture the flag map write `$mtm_ctf = true;` below them. Without it the flags of the practice count in the match.
2. As the last line of `onMissionStart()`, **one** of these three:

   | You want | Line |
   |---|---|
   | both | `mtm_readyStart("mtm_roundsStart(true);");` |
   | ready alone | `mtm_readyStart("");` |
   | rounds alone | `mtm_roundsStart(false);` |

   In a capture the flag map it must stand below `initGlobalVars();`.

3. As the last lines of `onMissionEnd()`: `mtm_readyStop();` and `mtm_roundsStop();`
   Your map has no `onMissionEnd()`? Copy it out of the example map, with its line `logStandardMissionEnd();`: without that
   line the final scores are no longer written to the mission log.
4. Copy the whole function `vehicle::onAttacked()` out of `DM_MatchMode.cs` into yours. Its last two lines are
   `mtm_readyHit(%this);` and `mtm_roundHit(%this, %attacker);`. If your map has a `vehicle::onAttacked()` already, write
   only these two lines at its end.

If you use one of the two files alone, leave out the lines of the other: the game does not know them.

**Beside another library:** the names here all begin with `mtm_`, and neither file replaces a function of the game. Three things
can still get in each other's way: a second script that ends the map or moves players about, one that uses the
second clock on the screen (`setHudTimer(..., 2)`), and one that starts its game in `onMissionStart()`. For the last one
there is a cure: give its start to the ready file, for example `mtm_readyStart("other_start();");`.

In this collection:

- **Rotating targets** (`siegeTargetsLib.cs`): `mtm_readyStart("sgr_tStart();");` in place of `sgr_tStart();`, with the ready file
  only. The siege in two halves does not go together with it: its clock starts with the first attacker.
- **The CTF additions** (`ctfTeamworkLib.cs`, `ctfDefenceLib.cs`) go beside both files. Load them directly behind `CTFstdLib.cs`.
- **Not together with the practice switch** (`addonPractice.cs`): there shutting down means "take me back to my mark", and it uses the
  same clock. On a server that runs it on every map, turn it off on match maps (its README says how).
- **Not together with the rescue and data post libraries:** they use the second clock too.

## Undo it

Delete `DM_MatchMode.cs`, `DM_MatchMode.mis`, `CTF_MatchMode.cs`, `CTF_MatchMode.mis`, the two library files and
`Server_Match.cs`. No file of the game is changed.

## Good to know

- Players who have joined but not dropped in are waited for too, for the same minute.
- Who joins during a round goes to the place for those who are out and plays from the next round on. With `"third"`, who
  comes after the first round watches and fights there until the match is over; before that, and with `"flag"` until
  sudden death, he plays at once.
- Who is out first is alone at that place until a second one is out, at most for the 4 minutes of a round.
- Who stays away gets no advantage: after 30 seconds the one who is there wins the round. When no opponent is on the server
  for 30 seconds (without rounds: for a minute), the match is over.
- When all players leave in the middle of the rounds, the next ones begin with practice and "ready" again.
- In a deathmatch with three or more players the rounds often end in a draw, because two have won as many: in about one
  match of three, if every player is equally good. More rounds hardly change that. With four or more take `"third"`: it
  always ends in a final.
- To end a map by hand on a dedicated server, type `missionEndConditionMet();` in its console, not `loadMission(...)`: only
  the first writes the final scores to the mission log.
- The scoreboard's column "Rounds" decides. Its Kills column also counts what is shot at the place for those who are out.
- The final scores go into the mission log, if your server file names one in `$missionLogFile`.

## Not known yet

- Whether scores set to 0 in the middle of a map show at once on the players' scoreboards.
- Whether one very strong hit can still destroy a vehicle in practice.
- Whether a building stands at the place the script finds for those who are out. The console names the place: look for
  `matchMode:`. The ground there is nearly level on almost all stock maps; on `DM_The_Guardian` as a deathmatch it is steep.
- Whether three minutes are enough on the biggest maps.

## Whose ideas these are

- Ready, "who holds things up", countdown: the tournament mode of **Starsiege Tribes**, and **Tribes Arena**.
- Sudden death: **CyberGladiators**. The last ones drop out after each round: **Trophy Bass 4**.
- From Starsiege scripts: repair and new places between rounds by Orogogus and Kore (Starsiege Hockey), counting the teams
  alive from the map Elimination (its file names no author), eight repairs in a row by Rock.
