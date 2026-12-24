# Squads that turn back to defend their base

A part for war maps: two teams, a base each, and squads of computer vehicles that drive to the enemy's base. When their
own base is attacked, the squads that are **less than halfway** to the enemy turn round, defend it, and set out again
when it is quiet. Those further on carry on.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

## What the players see

1. Each team has three squads of three computer Hercs. They set out for the enemy's base and fight what they meet.
2. You shoot at a building or a turret of the enemy. His squads that have not come far turn back, at full speed, to the
   place you hit. His players read: *"Our base is under attack. Squads turning back: 2"*.
3. Nothing has hit that base for 45 seconds: *"Our base is quiet. Squads setting out again: 2"*.
4. **At least one squad in three always stays on the attack.** So a single shot at a building cannot stop the war.
5. A squad that was called back is left alone for two minutes afterwards. So squads do not swing to and fro.
6. A squad's leader is destroyed: the nearest of the squad takes over. A squad with nobody left forms anew at home.
7. You are under fire away from your base: the nearest squad of your team that has no enemy of its own comes to help you
   for a minute, and you read *"A squad is coming to help you."* The squads help each other in the same way.

You can use this: draw the enemy's squads home with a raid, or wait until they have passed the middle.

## How many players it needs

One to eight. **Alone** you have three squads with you and three against you. The squads do not shoot at buildings, so
the map is won by players only. The two teams may be uneven; the computer's squads are the same on both sides.

Players download nothing. Any vehicle will do that the server allows. The library is written for version 1.004.

## The files

| File | What it is | Where it goes |
|---|---|---|
| `recallLib.cs` | the library, for any map with two bases | the folder `multiplayer` |
| `WAR_Recall.cs` | an example map: Dynamix's *Martian Standoff* with squads | the folder `multiplayer` |
| `respawnLib.cs` | brings destroyed vehicles back; only for the example. It is in the folder `respawns` beside this one | the folder `multiplayer` |

Only the server needs them.

## Try the example

1. Open the folder `multiplayer` in your Starsiege folder and copy the three files into it.
2. Make a copy of `WAR_Martian_Standoff.mis` in the same folder and name the copy `WAR_Recall.mis`. Change nothing in
   it. Do not copy or change the file that ends in `.ted.vol`. Leave `WAR_Martian_Standoff.cs` where it is: the example
   loads it.
3. See that there is a folder named `Temp` in your Starsiege folder. If not, make one.
4. **To host from the game's menu:** go back to the main menu, choose Multiplayer, Create Game, the map `WAR_Recall` and
   team play.
5. **For a dedicated server** (one started on its own, for others to join): the server files lie in the game's main
   folder, where `Starsiege.exe` is. Make a copy of `Server_WAR.cs` there, name it for example `Server_Recall.cs`, and
   open the copy in Notepad. Change this line where it stands. Do not write it a second time, because a later line wins:

   ```
   $MissionCycling::Stage0 = "WAR_Recall";
   ```

   If there are other lines that begin with `$MissionCycling::Stage`, delete them. Leave the rest: team play with Yellow
   and Red is set there already. Start the server with `Starsiege.exe -s Server_Recall.cs`.

**Give this map a server of its own.** After it, the kills on the scoreboard are wrong on the maps that follow, until the
server, or your own game if you host from the menu, is started again. The game's own `WAR_Martian_Standoff` does the same:
it counts kills in its own way, and the game keeps that way for the maps that follow.

The game is Dynamix's: destroy the six buildings of the enemy's base (five generators and the headquarters).

**If the game gets slow:** there are 24 computer vehicles on the map, and a server gets slow at about 30. Write 2 in
place of 3 into the line `$rclmap_each = 3;` of `WAR_Recall.cs`; then there are 18.

## Settings

Write them into the map file, below the line `exec("recallLib.cs");`.

| Setting | Normal | What it does |
|---|---|---|
| `$rcl_keep` | 3 | one squad in so many stays on the attack, and always at least one. With 2 it is every other squad |
| `$rcl_quiet` | 45 | seconds without a hit until the squads set out again |
| `$rcl_rest` | 120 | seconds after that in which the same squad is not called back again |
| `$rcl_base` | 700 | how many metres round its middle the base reaches. A hit on a vehicle in there counts as an attack |
| `$rcl_help` | `true` | vehicles under fire are helped; `false`: not |
| `$rcl_formation` | `"Delta"` | the order in which a squad drives; `""`: each vehicle finds its own way |
| `$rcl_say` | `true` | the players read the lines above; `false`: no lines |

## Putting it into a map of your own

You need two teams, a marker in the middle of each base, and for each team **two squads or more**: a single squad is
never called back. A squad is a group of vehicles, made in the mission editor or by your script (see the end of this section).

1. Write `exec("recallLib.cs");` below the lines that load the stock libraries.
2. In your `onMissionStart()` name the two sides, then the squads:

   ```
   rcl_side(*IDSTR_TEAM_YELLOW, "MissionGroup/YellowBase/n1");
   rcl_side(*IDSTR_TEAM_RED, "MissionGroup/RedBase/n1");
   rcl_squad("MissionGroup/redOne", "MissionGroup/yellowPath");
   rcl_squad("MissionGroup/redTwo", "");
   ```

   The second word of `rcl_squad` is where the squad attacks: a marker, or a group of markers that it drives round.
   `""` is the middle of the enemy's base. The team is that of the vehicles. Up to 16 squads, both sides together, and up
   to nine vehicles in a squad: the formation has no more places.
3. Give these squads no orders yourself.
4. In your `onMissionEnd()` write `rcl_stop();`. Has your map no such function? Then write it whole, because it replaces
   the game's own:

   ```
   function onMissionEnd()
   {
      logStandardMissionEnd();      // what the game's own function does
      rcl_stop();
   }
   ```

5. Copy these functions from `WAR_Recall.cs` into your map: `structure::onAttacked`, `turret::onAttacked`,
   `vehicle::onAttacked`, `vehicle::onDestroyed` and `vehicle::onAdd`. **Has your map such a function already?** Then keep
   yours and add only the line that begins with `rcl_`. Write into its brackets the names from the first line of your own
   function. In `DMstdLib.cs`, `CTFstdLib.cs` and `multiplayerStdLib.cs` the destroyed vehicle is `%destroyed`, so there
   the line is `rcl_onDestroyed(%destroyed);`. With a wrong name a squad never gets a new leader. The same goes for the
   line `rwn_onDestroyed`.

Four things to watch in step 5:

- In `vehicle::onAdd` our line must stand first, above any `return`.
- Leave out the lines that begin with `rwn_` if you do not use `respawnLib.cs`, also in `rclmap_squad()`.
- Take `vehicle::onDestroyed` and `vehicle::onAdd` from `WAR_Recall.cs` only if your map loads `WAR_Martian_Standoff.cs`.
  Otherwise they must come from the library your map uses (`DMstdLib.cs`, `CTFstdLib.cs`). A map that loads only
  `multiplayerStdLib.cs` takes `vehicle::onDestroyed` from there, and its `vehicle::onAdd` holds our line alone.
- **In capture the flag one line more,** as the first line of your copy of `vehicle::onDestroyed`. Without it a team's
  flag vanishes when its computer vehicles are destroyed, because `CTFstdLib.cs` takes them off a count of players in
  which they never were:

  ```
  if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);
  ```

A building counts when the map gives it a team. Only a building made of a `.dts` file has one for a script, and so has a
turret. A building made of a `.dis` file never counts as part of the
base, and each hit on it writes `is not a vehicle or staticshape` on the server's console. That does no harm. A map in which a building's script class has an `onAttacked` function of
its own needs the line `rcl_baseHit(%this, %attacker);` there too.

**Squads made by your script:** copy the function `rclmap_squad()` from the end of `WAR_Recall.cs` into your map, and its
line `$rclmap_each = 3;` (vehicles in a squad, 1 to 4). Then write in `onMissionStart()`, below the two `rcl_side` lines,
one such line for each squad. It takes the place of the squad's `rcl_squad` line:

```
rclmap_squad("redOne", *IDSTR_TEAM_RED, 5, -1900, -200, "");
```

That is a name, the team, the type of Herc (5 is a Basilisk), the place where the squad starts (x, y), and where it
attacks. Choose level, open ground on your map.

## Beside another library

Each library writes its own line into the same function, one below the other.

- `respawnLib.cs`: give it the same groups, with `""` as their orders, as the example does. Who comes back guards the own
  base until the squad gets a new order there or forms anew. Do not use its `rwn_squad()` for them: the squads are led here.
- `acesLib.cs`: the aces are a third side. Their shots at a base count as an attack. Do not give their group to
  `rcl_squad()`.
- `leashLib.cs`: never on a group that is a squad here. It would hold the squad at home.

It uses names that begin with `rcl_` only, no clock on the screen, and no pilot number of its own.

## Taking it out again

Delete the files you copied into `multiplayer`, and `WAR_Recall.mis`. Keep `respawnLib.cs` if another map of yours uses it.
Delete `Server_Recall.cs` if you made it. No file of the game was changed. In a map of your own, delete the lines that
begin with `rcl_` and the `exec` line.

## What is not known yet

- **Whether a squad that is called back really leaves an enemy who is close.** In test runs a guard with its enemy far
  away went home when it was ordered. With the enemy near nobody has looked; it may turn on that enemy again.
- **Whether the squad follows its leader over two kilometres.** Rock, who wrote scripts for such squads, found the game's
  order for a formation unreliable. If vehicles stand about, set `$rcl_formation = "";`.
- Whether a vehicle that came back jumps to its squad: the game's program puts a follower beside its leader while no
  player is near (read there, not seen).
- How the squads find their way between the rocks and ruins in the middle of the example map.
- Whether 45 seconds, two minutes and one in three are the right numbers.

The server's console tells what does not go as planned: look for `recallLib:`.

## Whose work is in it

The map, its rules and its texts are Dynamix's (*WAR_Martian_Standoff*, signed TSL). So is the way in which squads are led
and in which a hit on a building calls its defenders, from the missions of the campaign. The call for help is an idea from
Dynamix's *EarthSiege*; nothing of that game is in here but the idea.
