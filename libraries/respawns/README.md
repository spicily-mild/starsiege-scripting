# Respawns: computer vehicles that come back, and a dropship you can shoot down

Computer vehicles that are destroyed come back: on the spot, by drop pod out of the sky, or in a dropship. Shoot the
dropship down before it has unloaded, and the vehicles aboard never come. All but one: he jumps out while the ship falls.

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
- Ships need team play. In a deathmatch the vehicles come by pod instead.
- When the last player leaves the server, the example map ends and the next one on the list begins. So nobody comes into
  a game in which a group is already lost.
- Only the server needs the files. Players download nothing.

## Files

| File | What it is |
|---|---|
| `respawnLib.cs` | the library, for any map |
| `TDM_Respawns.cs` | an example map: all players together against three groups of Cybrids |

Both go into the folder `multiplayer` in your Starsiege folder. The game folder also needs a folder `Temp`: the game
writes a file there when it copies a vehicle.

## Setting up the example map

1. In `multiplayer`, copy `DM_Cold_Titan_Night.mis` and name the copy `TDM_Respawns.mis`. The file that came with the
   game stays as it is. Copy no `.vol` file.
2. Put `respawnLib.cs` and `TDM_Respawns.cs` beside it.
3. To play from your own game: choose Multiplayer, create a game, pick the map and choose team play.
4. On a dedicated server (one started on its own, with a server file) open the server file in Notepad. Put the map into
   its list of maps, for example as the first one, and check the lines below it:

   ```
   $MissionCycling::Stage0 = "TDM_Respawns";
   $server::TeamPlay = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamPurple = false;
   ```

5. To see the ship: destroy all four Cybrids in the north-east. The ship sets out ten seconds later.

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
| `$rwn_shipText` | `"<F2>A dropship has been shot down."` | what everybody reads then; `""`: nothing |

The library's own lines explain the rest: the height of the pods, the kind of ship, the fireball for players.

## A map of your own, and other libraries

The first lines of `respawnLib.cs` say what goes where, with an example. In short: one `exec` line, one line
`rwn_add(...)` for each group in `onMissionStart()`, one line at the end of `vehicle::onDestroyed()`, one in
`onMissionEnd()`. If your map has one of these functions already, add the line to it. Do not write a function twice.
With ships, take `player::onRemove()` and `rwnmap_empty()` from `TDM_Respawns.cs` too: they end the map when the last
player has left.

**Beside another library:** if both want a line in the same function, write one line below the other. The
dropship's pilot has the number 91: another script must not use it.

## Taking it out again

Delete the two `.cs` files and `TDM_Respawns.mis` from `multiplayer`, and take the map's name out of the server file.
In a map of your own, take out the lines you added and delete `respawnLib.cs`.
Nothing that came with the game was changed.

## What is not known

- How the jump looks. He starts 65 m to the side of the ship, one second after it was hit.
- Whether a ship that lost only its engines comes down at all. The game does not tell a script about it while the ship
  still flies. If it falls and breaks up on the ground, nobody gets out. A check for this
  is in the library, switched off (`$rwn_shipFall`).
- How much fire a dropship takes, and whether a hill can stop it on its way.
- Whether he can come to harm when he lands on a building.
