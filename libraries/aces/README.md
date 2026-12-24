# Aces and a leash for guards

**Not yet played in the game.** The scripts were read, checked and tried in a simulation of the script alone.

Two libraries for your map. Use one of them or both.

- **`acesLib.cs`**: computer pilots with names. They keep their kills from map to map, also when the server is
  restarted, get better with them, and stand on one kill board with the players.
- **`leashLib.cs`**: a guard that has chased somebody too far from its post goes home again.

The idea of the aces and the kill board comes from Dynamix's *Red Baron II* and *Aces of the Deep*; the leash from the
guards in *King's Quest: Mask of Eternity*. Nothing of those games is in here but the idea.

## What the players see

- At the first drop-in on a map: *"Aces on this map: Kestrel, Rook, Vesper, Flint. Scan any vehicle to see the kill board."*
- *"Ace on the field: Kestrel. 14 kills in all."* The first comes at the start. After that, once four
  minutes have gone by, the next destroyed computer vehicle is replaced by an ace.
- An ace has a name where other computer pilots have only their vehicle's: in the death messages and, once you have
  scanned the vehicle, on your screen.
- **Scan any computer vehicle, player or building** (key `I` in the standard keys): you alone read who has how many
  kills on this map, players and aces in one list, and the best aces of all maps. Scan an ace, and you read that pilot's own
  record too.
- Destroy an ace: *"Ace down: Kestrel, 14 kills in all. Away for the next 2 maps."* The ace comes back one step weaker.
  Five kills without being destroyed make an ace one step stronger from the next map on. There are five steps.
- The list of all aces stands in the map's game information too.

## What you need

- Your own server, dedicated or hosted with Create Game, version 1.000 to 1.004. The other players need no files.
- **One player is enough.** The computer fills the field: in the deathmatch example six vehicles for two players,
  two for six players or more. The aces come in Hercs, so no tanks or flyers of the computer's.
- Any map with room for them. Computer pilots find their way badly between many buildings.

## Files

| File | What it is | Where it goes |
|---|---|---|
| `acesLib.cs` | the aces | `multiplayer\` |
| `leashLib.cs` | the leash | `multiplayer\` |
| `DM_Aces.cs` | example: deathmatch, everybody against everybody, aces included | `multiplayer\` |
| `TDM_AceGuards.cs` | example: all players together against three guarded posts; uses both libraries | `multiplayer\` |
| `acesBoard.cs` | the record. **The server makes it by itself** | it appears in `multiplayer\` |

`multiplayer\` is the folder of that name in your game folder.

## Try an example

1. Put the four `.cs` files from the table into `multiplayer\`.
2. In the same folder make copies of two stock map files, under new names. Do not change the originals, and do not
   copy or change any `.ted.vol` file.
   - `DM_Sacrifice_to_Bast.mis` becomes `DM_Aces.mis`
   - `DM_Cold_Titan_Night.mis` becomes `TDM_AceGuards.mis`
3. **Hosting from the game's menu:** go back to the main menu, then Multiplayer, Create Game, and pick the map. Choose
   deathmatch for `DM_Aces`, team play for `TDM_AceGuards`.
4. **On a dedicated server** (a server started on its own) you need a server file with the map's name in it. The server
   files lie in the game's main folder, where `Starsiege.exe` is.
   - Make a copy of a stock one under a new name, `Server_Mine.cs` for example: of `Server_DM_ALL.cs` for `DM_Aces`, of
     `Server_TDM_ALL.cs` for `TDM_AceGuards`.
   - Open the copy in Notepad. Change these lines where they stand. Do not write them a second time: a later line wins.

     For `DM_Aces`:

     ```
     $MissionCycling::Stage0 = "DM_Aces";
     ```

     For `TDM_AceGuards`:

     ```
     $server::AllowTeamRed = false;
     $server::AllowTeamYellow = true;
     $server::AllowTeamBlue = false;
     $server::AllowTeamPurple = false;
     $MissionCycling::Stage0 = "TDM_AceGuards";
     ```

   - Delete the other lines that begin with `$MissionCycling::Stage`.
   - Start the server with `Starsiege.exe -s Server_Mine.cs`.
5. Join. The computer pilots appear when the first player drops in.

A server that ends a map after a number of kills (`$server::FragLimit`): by all we know a player's kills of computer
vehicles count there too. Leave it at 0, as in the two stock files named here, or set it higher. In Create
Game leave the frag limit empty.

## Settings

Write the line into your map **after** `exec("acesLib.cs");`.

| Setting | Stock value | What it does |
|---|---|---|
| `$ace_total` | 8 | computer vehicles on the field, before players are counted |
| `$ace_perPlayer` | -1 | how many more for each player on the server; -1 is one less. The sum stays between 2 and 12 |
| `$ace_wait` | 20 | seconds until a destroyed one is replaced |
| `$ace_perMap` | 4 | how many aces come during one map; the rest are unnamed pilots |
| `$ace_every` | 240 | seconds from one ace to the next, at the least: an ace takes the place of a destroyed computer vehicle |
| `$ace_away` | 2 | how many maps a destroyed ace stays away |
| `$ace_stepKills` | 5 | kills for one step of skill |
| `$ace_side` | `*IDSTR_TEAM_PURPLE` | their team in team play. Take one no player can join, or they are those players' friends |
| `$ace_leashLook` | 3 | leash only, after `exec("leashLib.cs");`: seconds between two looks |

Keep `$ace_count` at least as large as `$ace_perMap` times (`$ace_away` + 1): 4 times 3 is 12. With fewer names there are
evenings with no ace.

**The names** and their Hercs are in `acesLib.cs` itself: `$ace_name[1]`, `$ace_herc[1]` and so on, 8 to 16 of them,
their number in `$ace_count`. At the first number without a name the list ends. Change them there and not in one map,
so that all your maps know the same aces. A new name in a place starts with 0 kills. Use plain letters only: no `"`,
no `\`, no `ö` or `é` (the record file cannot be read any more with them). A number in `$ace_herc` that is no Herc
ends the server.

## Aces in your own map

Your map's `.cs` file starts, as every stock map's, with `exec("multiplayerStdLib.cs");` and `exec("DMstdLib.cs");`.

1. Below those two write `exec("acesLib.cs");`.
2. In `onMissionStart()` write `ace_start("");`. The pilots drop in like players and look for a fight all over the map.
   To let them guard places instead, make a group of markers in the map, one marker for each post, and write its path:
   `ace_start("MissionGroup/posts");`. No map editor is needed for that. Copy the function `acemap_post()` from
   `TDM_AceGuards.cs`. Copy also the lines in its `onMissionStart()` from `%posts = newObject(...)` down to
   `ace_start(%posts);`: they take the place of your own `ace_start` line. Change the numbers (metres east and
   metres north of the map's zero point; negative means west and south). Posts are for team play only: in deathmatch
   everybody is everybody's enemy, and the guards of one post would shoot each other.
3. In `onMissionEnd()` write `logStandardMissionEnd();` (what the stock function does) and `ace_stop();`.
4. Copy these functions from `DM_Aces.cs` into your map: `vehicle::onAdd()`, `vehicle::onDestroyed()`, `vehicle::onScan()`
   and `structure::onScan()`. Each is the stock function with one line of ours at the end. **Has your map such a function
   already?** Then keep yours and add only our last line to it. In a Capture the Flag map the functions of
   `CTFstdLib.cs` must stay: copy them from there. That use has not been tried.
5. If you like, put `ace_info()` into the text of `setGameInfo()`, as `DM_Aces.cs` does. It stands in
   `onMissionLoad()`. If your map loads another map's script, such as `WAR_Martian_Standoff.cs`, copy that script's
   `onMissionLoad()` into yours first: your function replaces it.

## The leash in your own map

It needs no aces: it works for the guards you placed in the map too.

1. Below the stock libraries write `exec("leashLib.cs");`.
2. In `onMissionStart()`: `ace_leash("MissionGroup/guards", 400);`, the path of the group and the metres they may go. One
   line for each group. For the aces' own vehicles, after `ace_start()`: `ace_leash($ace_group, 400);`.
3. In `onMissionEnd()`: `ace_leashStop();`.

A guard first takes an enemy at 300 to 400 m, as its pilot is set. So do not make the leash shorter than about 300. Use
it for Hercs and tanks only, not for flyers, and not on vehicles that patrol a path: they would be called back from every round.

**Beside another library** (`respawnLib.cs` for one): each writes its own last line into the same function, one below the
other. Do not give the group of the aces to a library that brings vehicles back; they are replaced already. The aces use the
pilot numbers 71 to 86: another script must not use the same ones. No clock on the screen is used.

The leash and `respawnLib.cs` go together on one group only when its vehicles come back where they stood (the place is
`""`, and the way is `"normal"` or `"pod"`). With a ship or a place of its own, the leash would take the place of
arrival for home and hold the vehicle there, away from its post.

**A group that `respawnLib.cs` leads as a squad** (`rwn_squad()`) must not have
the leash at all: it would order each vehicle back to a place of its own, out of the formation.

**Before you host another map from the game's menu,** restart the game. `TDM_AceGuards` shuts out every team but Yellow, and the stock `DM_` maps do not
open them again on the Create Game screen (read in the scripts, not tried in the game). The stock `CTF_` maps leave teams
shut in the same way.

## Undo it

- Delete the files you put into `multiplayer\`, the two copied `.mis` files and `acesBoard.cs`, and
  `Server_Mine.cs` if you made it. No file of the game was changed.
- To let the records begin anew, stop the server and delete `acesBoard.cs` only.
- Changing `acesBoard.cs` while the server runs does nothing: it is read once, then written over.

## Good to know

- **The record** is saved when a map starts, when an ace is destroyed and when a map ends. If the server stops in the
  middle of a map, the kills since then are lost.
- **The first time** there is no file. That is no error, on 1.000 and on 1.004 alike: the numbers stay in the server's
  memory, and the file is read only when the server is started the next time.
- **If the file is damaged** the server says so on its console (`acesLib: ... cannot be read`) and leaves it as it is. All
  aces it cannot read then start at 0, and nothing is saved until you have repaired or deleted the file and restarted the server.
- **Kills on an empty server do not count**, and no new vehicles come until somebody is there.
- Two servers in one game folder would write the same file. Give one of them another name: `$ace_file` in `acesLib.cs`.
- A player's kills are those of the game's scoreboard, for this map. Players' names are not kept in the file.
- The game loses about 2.6 KB of memory with every pilot number a script gives out. So an ace gets one vehicle a map, and
  the unnamed pilots none at all: they fly the pilot every new vehicle has. Restart a busy server every day all the same.

## What is not known

- Everything about play: how strong the five steps are, whether the numbers of vehicles are right for your players, how
  often computer pilots get stuck.
- Whether an unnamed pilot fights as its kind should. The game's code says it flies Dynamix's "average aggressive"
  pilot; test runs saw such vehicles move and shoot.
- What a guard does that is called home while its enemy is still close. The library calls it again when it does not come
  nearer.
- How a long list looks in the game information window.

Look on the server's console for `acesLib:` and `leashLib:`: what does not go as planned is told there.
