# Elimination

Elimination is a team game mode for Starsiege multiplayer by Orogogus. When your vehicle is destroyed, you are out
until the next map. The last team with a player left wins, and the server moves on to the next map.

**With this page you can** run the mode on a server, change its settings, and turn a deathmatch map into an
Elimination map with two added lines.

The mode is one small library, `Elimination.cs`, with 16 maps. A later copy of the library, `EDMStdLib.cs`, is part of
^TFW^ Wilzuun's script library. Both were read for this page. **Neither was checked in a running game.**

## Before you start

- **The mod's files are not included.** They are in `Elimination.zip`.
- **It is a team game.** With team play off it does not work: see [Known problems](#known-problems).
- **You need players on at least two teams.** A player who is alone wins after 40 seconds, and the map changes.
- **It writes the names and addresses of players to a file.** See [What is logged](#what-is-logged).

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that maps share; here `Elimination.cs` |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| dedicated server | a server started on its own, with nobody playing on it |
| drop in | to enter the map with a vehicle |
| vehicle bay | the screen where a player picks a vehicle before dropping in |
| callback | a function that the game calls when something happens, such as `onMissionStart()` |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |
| dot-operator variable | a value kept on a player or an object, such as `%player.alive` |
| AI | a vehicle driven by the computer |
| stock | as it came with the game |

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making a map for it](#making-a-map-for-it)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read. New to the language? Start with [`GETTING_STARTED.md`](../GETTING_STARTED.md).

## What it does

One map is one round.

### How a round starts

1. The map loads. Nothing happens until the first player drops in.
2. That drop-in starts a countdown of 40 seconds. Everyone is told, and a timer appears on the screen.
3. During the countdown everybody may drop in. A player who is destroyed now may drop in again.
4. After 40 seconds everyone reads "The round has now started, no more spawns until the next round."

From then on, a player who has a vehicle on the map is in the round. Everybody else is out.

### What happens to a player

| The player | What the script does |
|---|---|
| is destroyed in the countdown | nothing; they may drop in again |
| is destroyed in the round | they are out |
| drops in again after that | destroys the new vehicle after 2 seconds |
| joins after the start and drops in | the same: destroyed after 2 seconds |
| leaves the game in the round | counts as destroyed |
| goes to the wait room (Esc) in the round | they are still in; their vehicle stays on the map |
| goes back to the vehicle bay in the round | counts as destroyed |

A player who drops in too late reads "Sorry, round in progress.  Please wait until next round to join in".

### How a round ends

The script counts the teams that still have a player, once when the round starts and again after every loss.

- **One team is left:** a box says, for example, "Red Team wins the round!"
- **No team is left:** the box says "Everyone's dead, game is a draw". This is the case when nobody has a vehicle at
  the moment the round starts.
- **Ten seconds later** the map ends and the server loads the next one.

Losses in those ten seconds change nothing, and no death messages appear.

**The time limit of the server ends a map too.** Then no winner is named.

**The scoreboard is the stock one,** with score, kills and deaths. Nothing on it shows who is still in the round, and
nothing keeps the rounds a team has won.

<details>
<summary>Evidence and details</summary>

- All of this section is `Elimination.cs` [C], except where a line has another tag. `EDMStdLib.cs` plays the same.
- The state of the round is in `$gameState`: 0 before the start, 1 in the round, 2 after its end. `$allowAdds` is 1
  until the start and then 0.
- The game calls `onMissionStart()` when the first player enters from the wait room [S, `missionStdLib.cs`].
- `startGame()` (line 135) starts the round, `countTeams()` (line 37) counts, `endMission()` (line 144) schedules
  `missionEndConditionMet()` for 10 seconds later.
- Late vehicles get `damageObject(<vehicle ID>, 50000)` after 2 seconds (line 29).
- A leave, or a return to the vehicle bay, makes the game report the old vehicle as destroyed. A player in the wait
  room is still counted, and their vehicle still exists [R, retail 1.000 server, 1.003r client].
- **Why a draw is rare.** The count runs after every single loss. When two teams are left and one loses its last
  player, the other has won at that moment, even if its own last player is destroyed right after.
- Kills and deaths are the game's own counts, reset at each map load. The score is 3 for a kill and minus 2 for a
  death [S, `DMstdLib.cs`].

</details>

## The files

`Elimination.zip` has no readme and holds 34 files.

| File | What it is | Where it goes |
|---|---|---|
| `Elimination.cs` | the library | `multiplayer\` |
| 16 files `EDM_*.cs` | the map scripts | `multiplayer\` |
| 16 files `EDM_*.mis` | the objects of those maps | `multiplayer\` |
| `Server_EDM_ALL.cs` | a file that sets up a dedicated server with all 16 maps | the main Starsiege folder |

**The maps are the 16 stock deathmatch maps.** `EDM_Avalanche` is `DM_Avalanche`, and so on. Only the scripts were
changed; the objects are the same.

`EDMStdLib.cs` is not in this zip. It is in `wilzuun-scripts-library-master.zip`, in the folder
`wilzuun\gameTypes\edm\`. No map known uses it.

### The two libraries

| | `Elimination.cs` | `EDMStdLib.cs` |
|---|---|---|
| Date | July 2000 | in a collection of August 2020 |
| Starts the countdown in | `EDMonMissionStart()`, which the map calls | its own `onMissionStart()` |
| Your map can have an `onMissionStart()` | yes | no, one of the two is lost |

Everything else is the same code in another order. **For a map of your own, take `Elimination.cs`.**

<details>
<summary>Evidence and details</summary>

- **Where the files go** is not written down with the mod. The folders are those of the stock files of the same kind.
- **Dates.** Inside the zip the library is dated 5 July 2000, the server file 4 July 2000, the map scripts 13 April
  2000. Orogogus's web page gives two dates for the mode: 5/24/00 in its list and 5/24/99 in the entry.
- **The maps.** The 16 `.mis` files are byte for byte the stock `DM_` files. Each script is the stock one with two
  added lines. `EDM_City_on_the_Edge.cs` also leaves out the stock map's `setDefaultMissionItems()`.
- **Copies.** All copies of `Elimination.cs` found are the same file.
- **`EDMStdLib.cs`** has no author line. The library it is part of is by ^TFW^ Wilzuun.

sha256 (a number that tells you whether you have the same file):

```
30b16f4637d12c457a849c5037fa66d39308a81180621a87cbf0bb4ec3386139  Elimination.cs
81dd326b278f4830ed1191444f4fd17b53ffc7b8f274879f8cbc50caec3acd9e  Server_EDM_ALL.cs
e3a964fc7bf982b4b4756700fac24744b3fcfba1b68cd7b448d5acb010e84fb6  EDMStdLib.cs
```

</details>

## Installing and running

The mod has no readme. These steps follow from the files.

### On a dedicated server

1. Copy `Elimination.cs` and the `EDM_` files into the `multiplayer` folder.
2. Copy `Server_EDM_ALL.cs` into the main Starsiege folder.
3. Open it and set the name of your server in `$server::Hostname`.
4. Start the server with this file. How to do that is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

**All four teams are open.** The file does not name the teams, and a team is open unless a server file closes it. To
play with two teams only, close the others below `$server::TeamPlay`:

```
$server::AllowTeamYellow = FALSE;
$server::AllowTeamPurple = FALSE;
```

**Leave two lines as they are.** `$server::TeamPlay` must be true. `$server::DropInProgress` must be true as well, or
nobody can join while a round is running.

### Hosting from the game's menu

1. Do step 1 above.
2. Choose an `EDM_` map on the Create Game screen.
3. **Choose team play there.** The maps are preset to deathmatch, as the stock maps are.

### What players need

Players install nothing, not even the maps. The library runs on the server, and the 16 maps stand on terrain that
comes with the game.

### What is logged

The library adds a line to `multiplayer\serverlog.txt` for every player who joins and every player who leaves. **Each
line holds the date, the time, the player's name and their IP address.** Take care when you share this file.

The library has no setting that turns this off. To stop it, put `//` in front of the two `fileWrite` lines.

<details>
<summary>Evidence and details</summary>

- **The server file** is stock `Server_TDM_ALL.cs` with changes: 12 players in place of 16, a time limit of 40 minutes
  in place of 20, and the `EDM_` maps in the list. It sets no kill limit [C; S].
- **Teams.** `Server_TDM_ALL.cs` sets `$server::AllowTeamRed` and the three others to `TRUE`; this file leaves the
  four lines out. They are true by default, and the game reads them once, when the server starts [E, retail 1.000 and
  1.004].
- **City on the Edge** is a map for Blue and Red. It closes Yellow and Purple on the Create Game screen only. On a
  dedicated server with this file they are open there too.
- **Items.** The file allows every component but number 875, which its comment calls "FieldStabilizer". It does this
  in `setAllowedItems()`. Version 1.004 calls that function at each map load; 1.000 does not [S, `stdlib.cs`]. So on
  1.000 this list has no effect.
- **Join refused.** With `$server::DropInProgress` false a joining player is told that the server "does not allow
  drop-in progress" [S, `gui.strings.cs`].
- **Deathmatch preset.** `setDefaultMissionOptions()` in each map sets `$server::TeamPlay = false`. Only the Create
  Game screen calls it.
- **The log** is written by `player::onAdd()` (line 162) and `player::OnRemove()` (line 176). The second adds how long
  the player was there. That time may be wrong after a map change: a dedicated server starts its clock again at each
  map [S, `stdlib.cs`].
- **A second log.** If the server file names one in `$missionLogFile`, stock scripts write the final scores to it,
  with names and addresses [S, `missionStdLib.cs`].

</details>

## Making a map for it

**Start from a team deathmatch map that works.** Every map in the zip was made that way, with two added lines: one
loads the library, the other starts the countdown.

This is `EDM_Avalanche.cs` from the zip, without its comments and its team settings. The two added lines are marked
here:

```
$missionName = "DM_Avalanche";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("Elimination.cs");        // added

function onMissionStart()
{
	iceSounds();
  EDMonMissionStart();         // added
}

function onMissionLoad(){
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx"); 
}
```

### The steps

1. Copy the map's `.mis` and `.cs`. Give both the same new name, such as `EDM_MyMap`.
2. Set `$missionName` in the `.cs` to that name.
3. Add `exec("Elimination.cs");` **below** `exec("DMstdLib.cs");`. The library loaded last wins, and this one must
   win.
4. Add `EDMonMissionStart();` inside the map's `onMissionStart()`. If the map has none, write one.
5. Look for the functions named under [What your map must not define](#what-your-map-must-not-define).
6. Put the map's name in the server's list: `$MissionCycling::Stage0 = "EDM_MyMap";`.

**If you forget step 4, no round ever starts.** The map then plays as team deathmatch without an end, until the
server's time limit.

### What the `.mis` must hold

The library looks for no object on the map. All you need is a place to drop in for each team:

| Group in `MissionGroup` | Team |
|---|---|
| `DropPointGroup1` | Yellow |
| `DropPointGroup2` | Blue |
| `DropPointGroup3` | Red |
| `DropPointGroup4` | Purple |

- **Healing and ammo pads work as before.** Their code is in the stock libraries and in the map.
- **Only four teams count:** Yellow, Blue, Red and Purple.

### AI on the map

- **AI are never counted.** A team with only AI left has lost.
- **AI made after the start are destroyed** after 2 seconds, like a player who comes late. Everybody also reads the
  message "Sorry, round in progress". Put your AI in the `.mis`, or make them in `onMissionStart()` or the countdown.

<details>
<summary>Evidence and details</summary>

- **Drop points.** 15 of the 16 maps have 7 or 8 in each team's group. `EDM_City_on_the_Edge` has 10 each for Blue and
  Red, and its groups 1 and 4 are empty. A team without drop points uses all those of the map [E, 1.004].
- **AI.** `vehicle::onAdd()` treats every new vehicle as a player's. An AI has no player ID, so the script gets 0, and
  the message to player 0 goes to everyone. `countTeams()` looks only at players.
- None of the 16 maps has a vehicle in its `.mis`. Three have turrets: `EDM_Cold_Titan_Night`,
  `EDM_Requiem_for_Gen_Lanz` and `EDM_The_Guardian`.
- The maps in the zip kept their old `$missionName`, such as `DM_Avalanche`. The rules panel shows that name.

</details>

### With `EDMStdLib.cs`

Put the file in `multiplayer\` and write `exec("EDMStdLib.cs");` as the last line of the map. Do not call
`EDMonMissionStart()`: this library does not have it.

**The map's own `onMissionStart()` is then lost,** with its sounds and its pad settings. If you put the `exec` line at
the top instead, the map's function wins and no round ever starts.

Do not rely on `WilzuunLoader.cs` from the same collection to load it. A mistake in that file stops it before it gets
that far.

<details>
<summary>Evidence and details</summary>

- `WilzuunLoader.cs` 1.0 would load the library when `$wilzuun::GameType` is `"edm"`. Its line 46 reads
  `function Mission::OnPreLoad() ()`. That is a syntax error, and the game drops everything from there to the end of
  the file [C]. The checker `cs_lint.py` reports it too.
- The collection's readme says nothing about this game type.

</details>

## Settings

The library has one setting:

| Global | Default | Meaning |
|---|---|---|
| `$timeToStart` | 40 | seconds from the first drop-in to the start of the round |

**Set it in the map, below the `exec` line:**

```
exec("Elimination.cs");
$timeToStart = 60;
```

A value in the server file has no effect. The library sets 40 again each time a map loads. To change it for all maps,
change the first line of `Elimination.cs`.

These come from the game, and matter here:

| Global | In `Server_EDM_ALL.cs` | Meaning |
|---|---|---|
| `$server::TimeLimit` | 40 | minutes from the first drop-in; the only end of a round that cannot finish |
| `$server::FragLimit` | 0 | kills that end a map. 0: no limit. Leave it at 0 |
| `$server::MaxPlayers` | 12 | players on the server |
| `$server::TeamPlay` | true | must be true |

Do not set `$gameState` or `$allowAdds`. The library uses them to keep track of the round.

<details>
<summary>Evidence and details</summary>

- The first three lines of both libraries set `$timeToStart`, `$gameState` and `$allowAdds` [C]. A map's script, and
  so the library, runs at every map load [S, `stdlib.cs`]. This is also what makes each map start fresh.
- The 2 seconds before a late vehicle is destroyed (line 29) and the 10 seconds after the win (line 147) are numbers
  inside the functions.

</details>

## How it hooks into the game

This section is for people who write scripts.

### What your map must not define

The library has its own version of these four functions. If your map defines one below the `exec` line, the library's
is lost:

| Function | What the library does in it |
|---|---|
| `vehicle::onAdd()` | marks the player as alive, or destroys a late vehicle |
| `vehicle::onDestroyed()` | writes the death message, marks the player as out, counts the teams |
| `player::onAdd()` | marks a new player as not in the round, writes the log |
| `player::onRemove()` | writes the log |

**Do you need more in one of them?** Copy the library's function whole into your map, below the `exec` line, and add
your lines at its end.

A handler with a name in front, such as `Boss::vehicle::onDestroyed()`, needs care too. The game then calls that one
and not the library's.

### What you can use

| Function or value | What it gives |
|---|---|
| `EDMonMissionStart()` | starts the countdown; call it once, in `onMissionStart()` |
| `countTeams()` | counts the teams and ends the round if it is decided |
| `endMission()` | ends the map after 10 seconds, with no message |
| `setHudTimerAll(%time, %increment, %string, %channel)` | sets a timer on every player's screen |
| `%player.alive` | 1 while the player is in the round; not always right, see [Known problems](#known-problems) |
| `$gameState` | 0 countdown, 1 round, 2 over |

The library has no remote commands: players can type nothing that it answers.

### What stock behaviour is lost

- **Destroying a teammate is not punished.** The stock library destroys the offender's vehicle with a
  warning, and kicks the player the second time.
- **No welcome message** when a player joins.
- **No kill or join lines in the server's own log,** the one named in `$missionLogFile`.

The rules panel still shows the stock text for team deathmatch. It says nothing of Elimination.

#### Bringing the punishment back

This is a suggestion. It is not in the mod and was not tried. Copy the library's `vehicle::onDestroyed()` into the map
as described above, and add these lines from stock `DMstdLib.cs` at its end. The names are changed to the library's:

```
  if($server::TeamPlay == true)
  {
    if((getTeam(%victimVeh) == getTeam(%destroyerVeh)) && (%victimVeh != %destroyerVeh))
      antiTeamKill(%destroyerVeh);
  }
```

`antiTeamKill()` destroys the offender's vehicle, so in a round they are out as well.

<details>
<summary>Evidence and details</summary>

- **Who wins at the end of loading:** `multiplayerStdLib.cs`, then `DMstdLib.cs`, then `Elimination.cs`, then the rest
  of the map. The library replaces three callbacks of `DMstdLib.cs`, and `player::onRemove()` of
  `multiplayerStdLib.cs` [S; C].
- It writes that last one as `player::OnRemove`. Function names are not case-sensitive.
- **Punishment.** `antiTeamKill()` is in stock `multiplayerStdLib.cs`. It is called only from the stock
  `vehicle::onDestroyed()`, which is replaced.
- **Pads.** The stock `player::onRemove()` frees a pad when its user leaves the game; a comment there asks every
  replacement to keep that code. This library does not. The pad still recharges on its timer.
- **Red in deathmatch.** The stock `vehicle::onAdd()` sets every player Red when team play is off. That is lost too.
- **After an Elimination map.** Functions stay loaded when the map changes. A later map of another type that brings no
  `player::onAdd()` keeps this one, and goes on writing `serverlog.txt`.

</details>

## Techniques worth knowing

All pieces are from `Elimination.cs`.

### Close the door after the start

The language has no command here to forbid a drop-in. The script lets the vehicle appear and then destroys it:

```
if($allowAdds == 0)
{
  say(%player, 0, "Sorry, round in progress.  Please wait until next round to join in");
  schedule("damageObject(" @ %vehicleId @ ", 50000);", 2);
}
```

`schedule()` runs a line of script later. The vehicle ID is joined into the text with `@`, because `%vehicleId` no
longer exists when the text runs.

### Count teams with a sum

Each team that is still in adds its own number, once: Yellow 1, Blue 2, Red 4, Purple 8.

```
if(%yellow == 0)
{
  %yellow = 1;
  %teamCount = %teamCount + 1;
}
```

Every mix of teams has a different sum. A sum of exactly 1, 2, 4 or 8 means that one team is left, and says which.

### One value for the state of the round

`$gameState` guards the functions. `countTeams()` begins with

```
if($gameState != 1) return;
```

and `endMission()` sets it to 2. So a round can be won only once, even when many vehicles are destroyed together.

### Count when something happens

There is no timer that keeps looking for a winner. The script counts at the start of the round and in
`vehicle::onDestroyed()`. Only then can the answer change.

## Known problems

The author states none. These were read in the code.

### In play

- **With team play off, the round ends as soon as it starts.** In a deathmatch the game puts all players on Red. The
  script then sees one team, and Red wins after the countdown.
- **With players on one team only, the same happens.** A server with one player changes its map about every 50 seconds
  of play.
- **The timer can show too much.** A player who drops in during the countdown sees it start at 40 again. The round
  still starts 40 seconds after the first drop-in.
- **A late vehicle counts for two seconds.** Until it is destroyed, its player is marked as in the round. A win can
  come two seconds late. It can even go to a team that was already out, if the last two teams fall in that time.
- **Late vehicles may cost points.** It is not known whether the game counts their destruction as a death.

### A winner who stays in the vehicle bay

The mark `%player.alive` stays when the map changes. A player who survived the last round, and does not drop in during
the next countdown, still counts as alive. **Then the other teams cannot win.** The round goes on until that player
drops in and is destroyed, or until the time limit.

The same happens to a player who drops in during the ten seconds after a win, even one who was out.

This repair is a suggestion. It is not in the mod and was not tried. Clear the marks in your map's `onMissionLoad()`:

```
function onMissionLoad()
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");

   %count = playerManager::getPlayerCount();
   for(%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %player.alive = 0;
   }
}
```

Keep your map's own `cdAudioCycle` line. A map has only one `onMissionLoad()`, so add the loop to the one it has.

### In a game hosted from the menu

**Do not change the map by hand during the countdown.** The waiting start is kept, and starts the round of the next
map too early. A dedicated server drops it. In the ten seconds after a win it is the end of the map that is kept: the
next map is then cut short.

<details>
<summary>Evidence and details</summary>

- **Team play off.** The game puts each new player on Red [E, retail 1.000 and 1.004]. `countTeams()` adds 4 for Red
  and finds nothing else.
- **About 50 seconds:** 40 of countdown and 10 after the win. The next countdown waits for the next drop-in.
- **The timer.** `vehicle::onAdd()` sends `$timeToStart`, not the time that is left (line 31).
- **Late vehicles.** `vehicle::onAdd()` sets `%player.alive` to 1 in every case, also when it refuses the vehicle
  (line 33). The mark goes back to 0 when the vehicle is destroyed.
- **Deaths.** The script calls no scoring of its own; the game counts. Not known: whether it counts a death by
  `damageObject()` when nobody had hit the vehicle.
- **The mark.** A player's dot-operator variables stay through a map change, and `player::onAdd()` does not run again
  [R, retail 1.000 server, 1.003r client]. In the library only `vehicle::onDestroyed()` and `player::onAdd()` set
  `%player.alive` to 0, and the first does nothing once the round is over (line 9).
- **The repair.** Stock `CTF_Stab_n_Grab.cs` clears its players' counts in the same way: its `onMissionLoad()` calls
  `initGlobalVars()` of `CTFstdLib.cs`, which loops over the players [S].
- If that player leaves the game from the vehicle bay, the teams are counted again only at the next loss.
- **Kept text.** A game hosted from the menu keeps scheduled lines through a map change; a dedicated server clears
  them [S, `stdlib.cs`; R, 1.004, 1.003r and 1.000 dedicated, retail 1.000 hosted].

</details>

## Credits and sources

- **Orogogus** made the mode. The library has no author line: the mode is listed on Orogogus's scripts page, which
  calls it "A different take on tackling a Team Arena game."
- **Chupie Doll & Youth in Asia** made 14 of the 16 maps, **Youth in Asia** `Fear_in_Isolation` and **GMAN**
  `Mercury_Rising`. These are the names in the stock map scripts.
- **^TFW^ Wilzuun** made the library collection that holds `EDMStdLib.cs`.

<details>
<summary>Files read for this page</summary>

- All files of `Elimination.zip`, and `scripts.html`, a saved copy of Orogogus's scripts page ("Last updated:
  6/23/01").
- `EDMStdLib.cs`, `WilzuunLoader.cs` and the readmes of `wilzuun-scripts-library-master.zip`.
- Stock `DMstdLib.cs`, `multiplayerStdLib.cs`, `missionStdLib.cs`, `stdlib.cs`, `Server_TDM_ALL.cs` and the 16 `DM_`
  maps.

</details>

## How we know

This page was read in the scripts and the `.mis` files; it was not checked in a running game. Line numbers are those
of `Elimination.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or page; here mostly the mod's own files |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the mod's own files too |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
