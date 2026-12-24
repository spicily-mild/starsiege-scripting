# Quick battle: waves of computer vehicles on a stock map

You drop in, and half a minute later the first Cybrids come. Destroy them all and you get a short pause, then the next
wave, which is heavier. After eight waves the result is shown and the next map begins. You choose how many come, how good
their pilots are and how long you may rest, and the game tells you what that means: "difficulty 36%".

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first. The
simulation cannot show how computer vehicles fight, drive round hills or slow a server down.

The ideas come from *Aces of the Deep* and *EarthSiege* (a quick mission set up on one screen, with its difficulty in
percent) and *EarthSiege 2* (never in the same place twice). Nothing was copied from these games.

## What the players see

- A clock on the screen counts down to the next wave. Who joins in the middle of a pause sees it from the next pause on.
- When it comes: "Wave 3 of 8: 4 enemies, difficulty 38%".
- When its last vehicle falls: "Wave 3 is beaten. Your vehicle is repaired and rearmed."
- At the end: "The battle is over. Waves beaten: 8 of 8. Minutes: 21. Vehicles lost: 5. Difficulty at the end: 50%".
- On the score board, Score is the points of this battle. An enemy destroyed gives as many points as the difficulty has
  percent: 38 points in the wave above.

## Who can play

- **One player alone, or up to about eight together.** Everybody is on one side. With two players twice as many enemies
  come as with one, up to 12 at once.
- **Computer pilots:** the enemies are computer vehicles. Up to four more can fight on your side.
- **Any vehicle that the server allows.** Players download nothing.
- **Joining late or leaving is no problem.** Each wave counts anew who has a vehicle. Who is destroyed drops in again at
  once and loses no points; the vehicle counts as lost in the result. So does one that a player gives up in the
  vehicle lab or by leaving.
- **Nobody can hold up the battle.** A wave that is not beaten after five minutes destroys itself, for no points. While
  nobody at all has a vehicle, no new wave comes. When everybody has left the server, whoever comes next begins a new
  battle at wave 1. A dedicated server loads the map anew for that, or the next map of its list, so that the time limit
  begins again too.
- **Do not shoot your helpers.** The stock rule for team mates holds for them too: who destroys one loses his own vehicle
  and gets a warning, and is kicked the second time.

## The files

| File | What it is | Where it goes |
|---|---|---|
| `quickBattleLib.cs` | the game itself | the folder `multiplayer` of the server |
| `TDM_QuickBattle.cs` | an example map: the moon, everybody starts at the blue base | the same folder |

## Setting it up, step by step (only the host does this)

1. Open the folder `multiplayer` in your Starsiege folder.
2. Make a copy of `DM_Moonstrike.mis` and name the copy `TDM_QuickBattle.mis`. Change nothing in it. The other files of
   that map stay as they are.
3. Put `quickBattleLib.cs` and `TDM_QuickBattle.cs` into the same folder.
4. **To play from the game's own menu:** start Starsiege, choose Multiplayer, Create Game, and take `TDM_QuickBattle` in
   the list of maps. Leave it on team play, with the blue team,
   set the time limit to 90 minutes and leave the frag limit empty: the game counts destroyed computer vehicles as
   kills, so a limit would end the battle early.
5. **For a dedicated server** (one that is started on its own, for others to join): the server files lie in the game's
   main folder, where `Starsiege.exe` is. Make a copy of `Server_TDM_ALL.cs` and name it `Server_QuickBattle.cs`. (Not
   `Server_TDM.cs`: that one forbids the players the heavy vehicles and the better weapons.) Open the copy in Notepad
   and change these lines where they stand. Do not write them a second time, because a later line wins:

   ```
   $server::TeamPlay = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamRed = false;
   $server::AllowTeamPurple = false;
   $server::TimeLimit = 90;
   $server::FragLimit = 0;
   $MissionCycling::Stage0 = "TDM_QuickBattle";
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. Start the server with
   `Starsiege.exe -s Server_QuickBattle.cs`. The time limit is in minutes: with the 20 of the stock file a long battle
   would be cut off.

   The game reads the team lines only there. Without team play there is no battle, and a line in the chat says so.
   Allow no other team: a player in the enemies' colour is left alone by them and gets no points.
6. Join and drop in. In the server's text window (the console) you should see
   `quickBattleLib: places for the enemies: 38`.

## Making your own battle

Open `TDM_QuickBattle.cs` in Notepad. These lines stand near the top:

| Setting | What it does | Values | In the example |
|---|---|---|---|
| `$qbt_enemies` | enemies in a wave for each player | 0.5 to 6 | 2 |
| `$qbt_vehicles` | light ones, heavy ones, or heavier from wave to wave | `"light"`, `"heavy"`, `"rising"` | `"rising"` |
| `$qbt_skill` | how good the enemies' pilots are | 1 weak, 2 average, 3 good, 4 excellent, 5 elite | 2 |
| `$qbt_helpers` | computer vehicles on your side; lost ones come back with the next wave | 0 to 4 | 1 |
| `$qbt_pause` | seconds between two waves | 10 to 180 | 30 |
| `$qbt_ammo` | `"full"`: repaired and rearmed after each wave. `"limited"`: not, and the map's coloured pads give no ammunition | `"full"`, `"limited"` | `"full"` |
| `$qbt_waves` | waves in a battle | 1 to 30 | 8 |

A value that is too large or too small is set to the nearest that is allowed. The pilots are Dynamix's own. With more
than about 15 waves the battle can last longer than the 90 minutes of the time limit: set that higher too.

Three battles to begin with, for one player:

| | first evening | the example | one against all |
|---|---|---|---|
| `$qbt_enemies` | 1 | 2 | 5 |
| `$qbt_vehicles` | `"light"` | `"rising"` | `"rising"` |
| `$qbt_skill` | 1 | 2 | 3 |
| `$qbt_helpers` | 1 | 1 | 0 |
| `$qbt_pause` | 60 | 30 | 30 |
| `$qbt_waves` | 5 | 8 | 8 |
| Difficulty | 19% | 36% to 48% | 64% to 76% |

**How the percent are worked out:** up to 35 for how many come against how many, 25 for the pilots, 20 for the vehicles,
10 for a short pause, 10 for limited ammunition. **These weights are our own guess.** Nobody has measured them. They
stand in one function, `qbt_difficulty()`; change them there when you have played.

**Limited ammunition** does not stop a player from getting a new vehicle, with full weapons, after losing his. He pays
for it with a lost vehicle in the result. Pads that a map calls `ZenAmmo` or `ZenAll` go on giving some ammunition on a
few maps.

## Where the enemies stand

On the map's own drop points, the places its makers chose for vehicles. So nobody should come out in a building or under
the ground. The script leaves out those near your base and those high above the ground, draws from the rest, and takes
none nearer than 400 metres to a player. Four come from one side, the next four from another, and the next wave from
other places where the map has enough of them.

## On another stock map

Copy another stock `.mis` under a new name, copy `TDM_QuickBattle.cs` under the same new name, and change `$missionName`
in it. In `onMissionStart()` put everything that stands between the braces of that function in the map's own script in the
place of our lines: not the sounds alone, or some pads do nothing. Then write this as the last line, with your colour:

```
qbt_start(*IDSTR_TEAM_PURPLE, *IDSTR_TEAM_YELLOW);     // you, the enemies
```

Change the colours in `setDefaultMissionOptions()` and in the server file too. Delete the two lines with
`HudMapViewOffset`, or take the ones of that map's script. If that script has more functions, for doors or pads, copy
them as well, but none that your file has already.

- **Good to begin with:** `DM_Moonstrike`, `DM_Cold_Titan_Night`, `DM_Sacrifice_to_Bast`. They have many places within
  1500 metres and few steep slopes on the way (looked up in the map files). `DM_Heavens_Peak` has the places too, but
  steep hills.
- **Long ways:** on `DM_Avalanche`, `DM_Bloody_Brunch`, `DM_Fear_in_Isolation`, `DM_Mercury_Rising`,
  `DM_Requiem_for_Gen_Lanz`, `DM_State_of_Confusion`, `DM_Terran_Conquest`, `DM_The_Guardian` and `DM_Twin_Siege` many
  places are farther off, and the enemies may need minutes. Set `$qbt_longest` higher than 300 there.
- **Capture the flag maps** have only 6 to 11 places, always the same. They are not made for this.

## In a map you made, and beside another library

The head of `quickBattleLib.cs` lists the lines to add: one `exec`, one line in each of three functions, and two short
functions for the score board. The map needs drop points for at least two teams. If your map has its own
`vehicle::onDestroyed()` already, only add `qbt_onDestroyed(%destroyed, %destroyer);` as its last line.

Another library works beside it when it does not also fill the Score column, start waves or end the map. Each library
gets its own line in the same function. Two libraries that both use the same clock on the screen write over each other.
This one uses the first of the three clocks, as do `rescueLib.cs`, `dataPostLib.cs`, `leaderLib.cs`, the siege libraries,
`ctfTeamworkLib.cs` and `warBetweenMapsLib.cs`. It has no pilot numbers of its own, only Dynamix's (0 and 16 to 24). `respawnLib.cs`
goes beside it for groups of your own; the battle's vehicles need no help to come back.

**Before you host another map from the game's menu,** restart the game. This map shuts out every team but Blue, and the stock `DM_` maps do not
open them again on the Create Game screen (read in the scripts, not tried in the game). The stock `CTF_` maps leave teams
shut in the same way.

## Taking it out again

Delete `TDM_QuickBattle.mis`, `TDM_QuickBattle.cs`, `quickBattleLib.cs` and your `Server_QuickBattle.cs`. Nothing else
was changed. What the script made is gone at the next map.

## What is not known

- How hard a battle really is, and so whether the percent are right.
- How many enemies your server can take. 12 is our choice. If it gets slow, set `$qbt_most` lower.
- Whether the enemies find their way. Computer vehicles plan no route. One that has not moved for half a minute, far from
  every player, is put on another place.
- Whether helpers keep up with you between the waves.
- Whether every drop point of every map is as free as it should be.

## Credits

Dynamix: the maps and the pilots. Orogogus, [OF] Pincushion and Dolf Kooz: waves with a cap on their number, and the end
of stuck vehicles (Overrun). Dolf Kooz and Slade: random places with a shortest and a longest distance. Rock: the repair.
Free to use and share, not to be sold.
