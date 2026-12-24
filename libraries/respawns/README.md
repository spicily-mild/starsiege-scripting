# Respawns: computer vehicles that come back, and a dropship you can shoot down

Computer vehicles that are destroyed come back: on the spot, by drop pod out of the sky, or in a dropship. Shoot the
dropship down before it has unloaded, and the vehicles aboard never come. All but one: he jumps out while the ship falls.
They can come back at their team's own drop points, and a group can be a squad: one leads, the others follow in formation,
and whoever comes back joins them again.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

The missions of the game's own campaign gave the idea: ships bring vehicles there. The jump is new, and no script we
know has it.

## What the players see

| Way | A destroyed vehicle comes back |
|---|---|
| `normal` | after a minute (half a minute on the example map) it simply stands there again |
| `pod` | after the same time a fireball falls out of the sky, and there it stands |
| `ship` | when four of a group are destroyed, a dropship sets out with them. It lands, waits 20 seconds and unloads |

What happens when you get the ship:

| The ship is | Then |
|---|---|
| shot down on its way in, more than 60 m up | everybody reads `A dropship has been shot down.` and `One got out!` One vehicle falls beside the wreck, lands unhurt and goes to its post. The others never come |
| shot down lower, or over its landing place, or broken up on the ground | nobody gets out |
| on the ground, without lift | one climbs out. The ship blows up 3 to 8 seconds later with the others |
| already unloaded | all of them are there |

A vehicle that is alone aboard gets out too. So the last one of a group is not lost with its ship when you hit it high
up. Hit the ship low, and the group is gone for good.

## Who can play

- One player or more. Nobody has to wait for anybody, and nobody can hold anything up.
- It needs computer vehicles (Hercs or tanks) on the map. Give a group with a ship at least four.
- A squad needs team play too: without teams its members are each other's enemies.
- Ships need team play. In a deathmatch the vehicles come by pod instead.
- When the last player leaves the server, the example map ends and the next one on the list begins. So nobody comes into
  a game in which a group is already lost.
- Only the server needs the files. Players download nothing.

## Files

| File | What it is |
|---|---|
| `respawnLib.cs` | the library, for any map |
| `TDM_Respawns.cs` | an example map: all players together against three groups of Cybrids, one for each way; the first group is a squad |
| `TDM_Squads.cs` | a second, smaller one: two squads of four that come back at their own team's drop points |

They go into the folder `multiplayer` in your Starsiege folder. The game folder also needs a folder `Temp`: the game
writes a file there when it copies a vehicle.

## Setting up the example map

1. In `multiplayer`, copy `DM_Cold_Titan_Night.mis` and name the copy `TDM_Respawns.mis`. The file that came with the
   game stays as it is. Copy no `.vol` file.
2. Put `respawnLib.cs` and `TDM_Respawns.cs` beside it.
3. To play from your own game: choose Multiplayer, create a game, pick the map and choose team play.
4. **On a dedicated server** (one started on its own, for others to join): the server files lie in the game's main
   folder, where `Starsiege.exe` is. Make a copy of `Server_TDM_ALL.cs` there, name it `Server_Respawns.cs`, and open the
   copy in Notepad. Change these lines where they stand. Do not write them a second time, because a later line wins:

   ```
   $MissionCycling::Stage0 = "TDM_Respawns";
   $server::TeamPlay = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamPurple = false;
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. Leave the rest. Start the server with
   `Starsiege.exe -s Server_Respawns.cs`.

5. To see the ship: destroy all four Cybrids in the north-east. The ship sets out ten seconds later.

**The second example, `TDM_Squads.cs`**, is set up in the same way, with two differences. Copy
`DM_City_on_the_Edge.mis` and name the copy `TDM_Squads.mis`. In the server file name `TDM_Squads`, and allow Blue instead
of Yellow: `$server::AllowTeamBlue = true;` and the other three `false`. Its team lines are not those of `TDM_Respawns`,
and on a dedicated server the team lines hold for every map in the list. So give each of the two maps a server file of
its own (for example `Server_Squads.cs`, made in the same way), not one list with both.

## Where they come back

The third word of `rwn_add()` is the place:

| You write | They come back | Take it for |
|---|---|---|
| `"redrop"` | at the next free drop point of their team, as players do. A pod can come down there too | a normal deathmatch, team or capture the flag map: the usual choice |
| `""` | where each stood at the start | guards with a post of their own |
| the path of a marker, or of a group of markers | there | guards, ships, and new kinds of game whose drop points were not made for these vehicles |

```
rwn_add("MissionGroup/red", "normal", "redrop", "MissionGroup/redPath");
```

- **The map needs drop points of that team.** They lie in the group `MissionGroup/DropPointGroup1` for Yellow, `2` for Blue,
  `3` for Red and `4` for Purple. If the team has none, the game takes any drop point, the players' too.
- Have at least as many drop points as vehicles that can come back at once. Otherwise some end up on top of each other.
- A map with no drop point at all: they come back where they stood at the start.
- A ship cannot use `"redrop"`. Give it a marker with open ground round it.

## Squads

One more line below the group's `rwn_add()` makes the group a squad:

```
rwn_add("MissionGroup/red", "normal", "redrop", "MissionGroup/redPath");
rwn_squad("MissionGroup/red", "");
```

- One of them leads and has the orders: here he drives along the markers of `redPath`. The others follow in formation. `""` is
  the formation `Delta`, a wedge.
- When the leader is destroyed, the next one leads at once. Whoever comes back joins his squad again.
- Nine vehicles at most (seven in the formation `Pickup`). Do not give them orders of your own.
- Put no player's vehicle into the group: the game would drive it for him.
- **On a long patrol where many are destroyed**, write `$rwn_squadGuard = false;` below the `exec` line. Otherwise the leader gets
  his order again whenever somebody joins, and starts anew at the nearest marker.
- Has your map a function `vehicle::onNewLeader()`? Let it return at once for these groups.
- `recallLib.cs` leads its squads itself. Use `rwn_add()` for them, but not `rwn_squad()`.

Without the line `rwn_squad(...)` everything is as before: each vehicle has its own orders.

## Settings

Write them into the map's `.cs` file, **below** the line `exec("respawnLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$rwn_wait` | 60 | seconds until a vehicle comes back, `normal` and `pod` |
| `$rwn_shipLoad` | 4 | a ship sets out when this many wait; at most 8 |
| `$rwn_shipLongest` | 180 | after this many seconds it sets out with fewer; 0: it always waits until it is full |
| `$rwn_shipHover` | 20 | seconds on the landing place before it unloads |
| `$rwn_shipLost` | `"for_good"` | those lost with a ship never come; `"next_ship"`: they wait for the next one |
| `$rwn_shipJumper` | 1 | how many get out of a lost ship. 0: nobody. It is never everybody, but one who is alone gets out |
| `$rwn_shipJumperText` | `"<F2>One got out!"` | what everybody reads for each of them; `""`: nothing |
| `$rwn_squadGuard` | `true` | a squad's leader gets his order again when somebody joins; `false`: he does not |
| `$rwn_shipText` | `"<F2>A dropship has been shot down."` | what everybody reads then; `""`: nothing |

The library's own lines explain the rest: the height of the pods, the kind of ship, the fireball for players.

## A map of your own, and other libraries

The first lines of `respawnLib.cs` say what goes where, with an example. In short: one `exec` line, one line
`rwn_add(...)` for each group in `onMissionStart()` (and `rwn_squad(...)` below it, if you want a squad), one line at the end of `vehicle::onDestroyed()`, one in
`onMissionEnd()`. If your map has one of these functions already, add the line to it. Do not write a function twice.
With ships, take `player::onRemove()` and `rwnmap_empty()` from `TDM_Respawns.cs` too: they end the map when the last
player has left.

**Beside another library:** if both want a line in the same function, write one line below the other. The
dropship's pilot has the number 91: another script must not use it.

## Taking it out again

Delete the three `.cs` files, `TDM_Respawns.mis` and `TDM_Squads.mis` from `multiplayer`. On a dedicated server, delete
the server files you made for them (`Server_Respawns.cs`, `Server_Squads.cs`) from the game's main folder.
In a map of your own, take out the lines you added and delete `respawnLib.cs`.
Nothing that came with the game was changed.

## What is not known

- How well a squad keeps together over a long way, and how long one who came back far off needs to catch up.
- Whether the Cybrids of `TDM_Squads.cs` find their way between the buildings of the city.
- How the jump looks. He starts 65 m to the side of the ship, one second after it was hit.
- Whether a ship that lost only its engines comes down at all. The game does not tell a script about it while the ship
  still flies. If it falls and breaks up on the ground, nobody gets out. A check for this
  is in the library, switched off (`$rwn_shipFall`).
- How much fire a dropship takes, and whether a hill can stop it on its way.
- Whether he can come to harm when he lands on a building.
