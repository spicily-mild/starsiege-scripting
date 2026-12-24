# Multi-Team Campaign

Multi-Team Campaign (MTC) is a game mode for Starsiege multiplayer by Dungat. Two or more teams of players fight each
other in a mission with a story. Each team has its own briefing, its own allowed vehicles and up to four objectives.

**With this page you can** run the two missions on a server, change their settings, and write a mission of your own.

One version is known: the "Multi-Team Campaign Map Pack v 1.02", with files of January 2001. Its readme calls the mode
"a mix between multiplayer campaigns and TDM" (team deathmatch). All of it was read for this page. **It was not
checked in a running game.**

## Before you start

- **The mod's files are not included.** They are in `mtc_mp1.zip` and in `team campaign missions.zip`.
- **Both missions need a player on Yellow and one on Red.** Neither starts without.
- **Change the telnet password** before you use the mod's server file: see
  [On a dedicated server](#on-a-dedicated-server).
- **The server writes the names and addresses of players to a file.** See [What is logged](#what-is-logged).
- **Some vehicles are refused by mistake,** the plain Apocalypse among them. See [Known problems](#known-problems).

### Words and contents

**Words used on this page**

| Word | Meaning |
|---|---|
| map | two files with the same name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that maps share; here `multiCampaignStdlib.cs` |
| `exec` | the command that loads another script |
| global | a variable that starts with `$`. Every script can see it |
| drop in | to enter the map with a vehicle |
| vehicle bay | the screen where a player picks a vehicle before dropping in |
| reinforcement wave | the moment when a team's destroyed players may drop in again |
| callback | a function that the game calls when something happens |
| player ID, vehicle ID | the numbers of a player and of their vehicle in a script |
| dot-operator variable | a value kept on a player or an object, such as `%player.entry` |
| nav marker | a point on the map to navigate by |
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

One map is one mission:

1. Players drop in. Five seconds later each reads the briefing of their team, in two boxes.
2. Until the mission starts, everybody may come and go. A player who is destroyed drops in again.
3. Something starts the mission. The map decides what: in one a player drives away from the start, in the other
   everybody shuts down.
4. From then on nobody may drop in, except after a reinforcement wave.
5. The map's script watches the objectives. It decides who has won and ends the mission.

**The last team left is told so.** Ten seconds after a team has lost its last living player, the library looks which
teams still live. If only one does, it calls a function of the map for that team. What follows is the map's choice.

### What happens to a player

| The player | Before the start | After the start |
|---|---|---|
| is destroyed | may drop in again | must wait for a reinforcement wave |
| is destroyed by their own team | may drop in again | may drop in again at once, one time |
| destroys a team-mate | loses their vehicle | the same, and must wait for a wave |
| does that again | is kicked | is kicked |
| joins the server | may drop in | must wait for a wave (see the note) |
| leaves and comes back | may drop in | must wait for a wave (see the note) |
| goes back to the vehicle bay | may drop in again | counts as destroyed |
| has a vehicle or part their team may not use | the vehicle is destroyed; they may try again | the same, and their wave is used up |

**A player who drops in without permission is destroyed** and reads "You are not allowed to join. Please wait until the
next game or for a reinforcement wave."

**A wave helps only those who are out at that moment.** Whoever is alive then gains nothing: their next death bars
them again.

**Note on late players.** A wave looks for the team of each player's vehicle. A player who has had no vehicle in this
game probably has no team there, and the wave passes them over. This was not checked in a game.

<details>
<summary>Evidence and details</summary>

- All of "What it does" is [C], from `multiCampaignStdlib.cs` and the two maps, except where a line has another tag.
- The permission is the dot-operator variable `%player.entry`, with three values:

| `%player.entry` | Set when | `vehicle::onAdd()` lets the player in |
|---|---|---|
| `"Allowed"` | the player joins, a map loads, or a vehicle is lost before the start | only before the start |
| `"Forbidden"` | a vehicle is lost after the start | never |
| `"Special"` | a wave comes, or the player is destroyed by their own side | always |

- `"Special"` is not cleared by dropping in. The next loss of the vehicle replaces it. It also lasts through the start:
  whoever was destroyed by their own side before the start, and still waits, may drop in once after it.
- **The wave and late players.** `reinforcementWave()` (line 463) asks `getTeam()` of the vehicle ID. That ID is empty
  for a player who has not dropped in yet, and after a death it still names the wreck [R, 1.004 and 1.000].
  `getTeam(0)` reads `Neutral` [R, 1.003r and 1.000]. Not run: an empty ID.
- The team-killer is dealt with by stock `antiTeamKill()`: the first time a warning and the loss of the vehicle, the
  second time a kick, except for the player who hosts the game [S, `multiplayerStdLib.cs`].
- Leaving, or a return to the vehicle bay, makes the game report the old vehicle as destroyed. A player in the wait
  room (Esc) keeps their vehicle on the map [R, 1.000 server, 1.003r client]. After a hit, the last attacker is named
  as the destroyer; if that was a team-mate, the script takes it for a team kill.
- Whoever destroys a vehicle gets ammunition: `reloadObject(%destroyer,10000)`, line 139.

</details>

### What a team may use

Each team has a race. The library looks at every vehicle, weapon and component of a player who drops in.

| Race | Vehicles | Weapons and components |
|---|---|---|
| `Rebel` | rebel | rebel, those shared by all humans, common |
| `Empire` | Terran and Knight's | imperial, those shared by all humans, common |
| `Alliance` | both of the above | all human, common |
| `Promethean` | Cybrid and Platinum Guard | Cybrid, common |
| `Metagen` | Metagen Seeker, Goad and Shepherd; Bolo, Recluse | Cybrid, common |
| `NONE` | the team is not in this mission | |

A player with something forbidden reads which part it was. Then the vehicle is destroyed.

<details>
<summary>Evidence and details</summary>

- `testPlayerConfig()` (line 171) does the test. The lists are in the three functions below it.
- A vehicle that is not in the list belongs to no race and is always refused.
- The rebel list holds the Emancipator (also Outrider), Olympian, Avenger, Dreadlock and Harabec's Predator.
- The welcome box says that an Alliance team may use "alien technology". The code refuses Cybrid weapons and
  components for `Alliance`.

</details>

### The scoreboard

| Scoreboard | Columns |
|---|---|
| Players | Squad, Team, Status, Kills, Vehicle |
| Teams | Objective 1 to Objective 4 |

- **Status** is `ALIVE`, `DEAD` or `NOT ON` (no vehicle).
- **An objective** shows `COMPLETED`, `ACTIVE`, `FAILED` or nothing.
- **A player's own list of objectives** opens with Ctrl+D, for those who have the HercBoost key map
  ([`HERCBOOST.md`](HERCBOOST.md)).

### The two missions

| | `MTC_New_Turkhazakstan` | `MTC_Into_Thick_Air` |
|---|---|---|
| Place | Mars | Venus |
| Yellow | rebels, with Harabec (AI) | Alliance, with a utility truck (AI) |
| Red | Empire, with Caanon (AI) | Promethean, with a mobile Nexus (AI) |
| Starts when | everybody has shut down, then 15 seconds | a player is 500 meters from the start (Red: from the Nexus) |
| Yellow wins | when no Red player lives | when the Nexus is destroyed |
| Red wins | when no Yellow player lives | when enough of the base is destroyed |
| Third ending | the rebels escape | none |

<details>
<summary>Evidence and details</summary>

**`MTC_New_Turkhazakstan`**

- When at most half of the rebels live, they are told to retreat to Nav Alpha. When as many players as they have
  living members are within 300 meters of it, Red must do the same at its own marker. Then the mission ends; the log
  calls it "an indeterminate outcome".
- When at most half of the Knights live, Red gets its one reinforcement wave.
- A player who is not shut down when the 15 seconds are over stops the start. The check asks every player on the server.
  Not known: what `isShutDown()` answers for one without a vehicle, so whether such a player holds up the start.
- Harabec and Caanon are not counted: only players keep a team alive.

**`MTC_Into_Thick_Air`**

- "Enough" is 6 structures and 4 turrets (`$TargetsLeft`, `$TurretsLeft`). The `.mis` has 11 structures of the script
  class `target` and 4 turrets of the class `turret`. The readme says: "The Cybrids do not have to destroy all base
  structures to win."
- Yellow gets a wave 10 seconds after Red reaches Nav 002, Red gets one at the first hit on the Nexus.
- When all Alliance players are destroyed, Red has not won yet: it must still destroy the base.
- When all Cybrid players are destroyed, Yellow is told to return to its base (see "Known problems").

</details>

## The files

Both zips hold the same scripts and maps. Only the readme differs.

| File | What it is | Where it goes |
|---|---|---|
| `multiCampaignStdlib.cs` | the library | `multiplayer\` |
| `MTC_New_Turkhazakstan.cs`, `.mis` | the Mars mission | `multiplayer\` |
| `MTC_Into_Thick_Air.cs`, `.mis` | the Venus mission | `multiplayer\` |
| `Server_MTC.cs` | a file that sets up a dedicated server with both | the main Starsiege folder |
| `[Readme] MTC.txt` or `readme.txt` | the readme | anywhere |

The missions stand on terrain of the human campaign, which comes with the game.

<details>
<summary>Evidence and details</summary>

- The terrains are `campaign\human\ha6.ted.vol` (Mars) and `campaign\human\HC2.ted.vol` (Venus).

sha256 (a number that tells you whether you have the same file):

```
acd3218f6207635c2e58997d975637c78f85b4d4db750ce102147851c5119b14  multiCampaignStdlib.cs
0f2c2dd9e706b604c96a4a031f83323852ad0fa0d378462747eb899f92c6d375  MTC_New_Turkhazakstan.cs
2447e6d266c8d00d1f037684e7c1bbf6e306dc3dab2b19ac45d2db572223d056  MTC_Into_Thick_Air.cs
12c5f162d62126a4b40c3d20bd7ec89abefe797d095602735ac92340f2d47407  Server_MTC.cs
```

</details>

## Installing and running

The readme does not say how to install the mod. These steps follow from the kind of each file.

### On a dedicated server

1. Copy the library and the four map files into the `multiplayer` folder.
2. Copy `Server_MTC.cs` into the main Starsiege folder and open it.
3. **Delete the two telnet lines, or set a password of your own.** They open the server's console to the network, and
   the password in the file is known to everybody who has the zip:

   ```
   $TelnetPort = 					29001;
   $TelnetPassword = 	   "enterYourOwnPasswordHere"; 
   ```

4. Set the name of your server in `$server::Hostname`.
5. Start the server with this file. How to do that is in [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md).

**Do you use a server file of your own?** Then open Yellow and Red only, and close the other two teams there. A map
cannot do it: Dungat writes in the readme "I cannot override the server's team allowances". Keep team play and joining
in progress on:

```
$server::TeamPlay =                              TRUE;
$server::DropInProgress =                        TRUE;
$server::AllowTeamRed =                          TRUE;
$server::AllowTeamYellow =                       TRUE;
$server::AllowTeamBlue  =                       FALSE;
$server::AllowTeamPurple =                      FALSE;
```

### Hosting from the game's menu

Do step 1 above. Then choose an `MTC_` map on the Create Game screen and start it as Team Play. The map greys out Blue
and Purple there by itself.

### What players need

Players install nothing. The script runs on the server, and the terrain comes with the game. The HercBoost key map is
only for the list of objectives.

The zip has no `repath.cs`. If your server does not find a terrain, see [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "Multiplayer maps
on campaign terrain".

### What is logged

The library writes to `multiplayer\serverlog.txt`. **For every player who joins, the line holds the date, the time, the
player's name and their IP address.** Take care when you share this file.

It also writes who left, who dropped in with which vehicle, who destroyed whom, team kills, waves and the result. Both
maps add a list of all players at the end. No setting turns this off.

To keep the addresses out, put `//` in front of the `filewrite` line in `player::onAdd()`, line 93.

<details>
<summary>Evidence and details</summary>

- The team lines of a server file are read once, when the server starts [E, retail 1.000 and 1.004; a later change did
  nothing, R, 1.003r].
- `Server_MTC.cs` allows 16 players and sets a time limit of 1440 minutes, one day.

</details>

## Making a map for it

**Start from a copy of `MTC_Into_Thick_Air`.** The library brings the teams, the permissions and the scoreboard. The
mission itself is yours to write: the scripts of the two maps are 605 and 672 lines long.

### What the `.mis` must hold

**First copy the map's ground file (`.ted.vol`) to a safe place outside the game folder.** The mission editor can write
it anew when it saves, and then you cannot join other players on that ground. Put your copy back after you have saved.

| Object | Name or class | What for |
|---|---|---|
| Drop points for each team | `DropPointGroup1` (Yellow), `2` (Blue), `3` (Red), `4` (Purple) | where players arrive |
| A marker or another object at each start | any name | to measure who drives away |
| A help pylon at each start | script class `help` | a scan shows how the game works |
| Nav markers and targets | any | your mission |

Both maps have eight drop points for each of the two teams. `MTC_Into_Thick_Air` has one start marker,
`StartMarkers\team1`, for Yellow. For Red it measures from the Nexus.

### What the map's `.cs` must hold

1. **The texts and races,** at the top level of the file. Set all four races. A team you do not use gets `"NONE"`.
2. **`setIndividualSettings()`**, then the line `exec("multiCampaignStdlib.cs");`.
3. **The objectives:** 16 blocks, four for each colour.
4. **The functions that the library calls,** all of them: see the next part.
5. **Your mission:** what starts it, what completes an objective, what ends it.

**If you write `vehicle::onAttacked()` or another callback, put it below the `exec` line.** Above it, the library's
copy replaces yours.

This is the head of `MTC_Into_Thick_Air.cs` (Dungat), shortened where marked:

```
$MissionName= "Into Thick Air";
$RedRace= "Promethean";
$YellowRace= "Alliance";
$BlueRace= "NONE";
$PurpleRace= "NONE";
// ... $RedBriefing1, $RedBriefing2, $YellowBriefing1 and so on
function setIndividualSettings()
{
	allowWeapon("all", true);
// ... components, vehicles, the team switches
}

exec("multiCampaignStdlib.cs");

//Mission Objectives
MissionBriefObjective YellowObjective1
{
        isPrimary       = true;         //(true/false= primary/secondary)
        status          = *IDSTR_OBJ_ACTIVE;    //(*IDSTR_OBJ_ followed by ACTIVE, COMPLETED, FAILED, IGNORE)
        shortTxt        = "Patrol the area.";       //(short, in-battle summary)
};
```

**Write the unused objectives too,** with the status `*IDSTR_OBJ_IGNORE`. Dungat's comment on them says "Prevents
annoying error messages on the console".

<details>
<summary>Evidence and details: where the library's own comments are wrong</summary>

- **Briefings.** The head names `$RedBriefing`. The code reads `$RedBriefing1` and `$RedBriefing2` (lines 118 and
  119), and both maps set these.
- **Objectives.** The comment above the scoreboard calls the block `MissionModifiedObjective`. Both maps write
  `MissionBriefObjective`, the stock name.
- **A race left unset** is not `"NONE"`. `allTeamsFilled()` then waits for a player on that team, and a start by
  distance never comes. A race set by the map before stays, too.
- Keep each briefing to 254 characters: `messageBox()` in [`commands.md`](../../skills/starsiege-cs-scripting/references/commands.md).

</details>

### The functions your map must write

The library calls these and has no copy of them.

| Function | When it is called | What it must do | If it is missing |
|---|---|---|---|
| `setIndividualSettings()` | the map loads; also on the Create Game screen | allow or forbid vehicles, weapons, components; set the team switches | the rules set before stay |
| `initVehicles()` | the map loads | make the vehicles that are not in the `.mis` | none are made |
| `initVariables()` | right after that | set your counters and object IDs | they are empty or old |
| `initSounds()` | right after that | start ambient sounds and music | no sound |
| `initDistanceChecks()` | 5 seconds after that | start the check that begins the mission; hide or show nav markers | the mission never starts |
| `vehicleOnAddSpecial(%vehicle)` | a player with permission drops in | your own additions | nothing is added |
| `vehicleOnDestroyedSpecial(%vehicle)` | a vehicle is destroyed by another one | your own additions, such as a wave | nothing is added |
| `RedTeamEliminates()` and the same for `Yellow`, `Blue`, `Purple` | only that team still has a living player | complete objectives, end the mission | the mission goes on |

**Write them all.** For a missing one the console prints `Unknown command` and the script goes on. But functions stay
when the map changes: after another MTC map, that map's copy runs on yours. An empty body will do, such as
`function initVehicles() { }`.

<details>
<summary>Evidence and details</summary>

- The calls are in `onMissionLoad()` (lines 45 to 60), `vehicle::onAdd()` (line 121), `vehicle::onDestroyed()` (line
  150) and `checkForTeamDead()` (lines 491 to 498).
- An example of the wrong copy: the `initVehicles()` of `MTC_Into_Thick_Air.cs` makes a truck and a Nexus. The one of
  `MTC_New_Turkhazakstan.cs` is empty and so replaces it.
- `vehicleOnAddSpecial()` is not called for an AI. It is called also when the vehicle was refused for a forbidden part.
- `vehicleOnDestroyedSpecial()` is not called when a vehicle is its own destroyer. It is called for an AI, unless a
  handler by the AI's name or class takes the event.

</details>

### Starting the mission

The library never starts a mission. Your map must set `$missionStarted=true;`. `MTC_Into_Thick_Air.cs` does it in
`initGame()`. This line in `initDistanceChecks()` calls it when a Yellow player is 500 meters from the marker:

```
MPTeamCheckBoundary( "leave", getObjectId("MissionGroup\\StartMarkers\\team1"), 500, *IDSTR_TEAM_YELLOW, "if(!$missionStarted) initGame();", 1.0 );
```

These are the lines of `initGame()` that every map needs:

```
$missionStarted=true;
$RedTeamLives=true;	//in case set before game
$BlueTeamLives=true;
$YellowTeamLives=true;
$PurpleTeamLives=true;
checkForTeamDead(*IDSTR_TEAM_YELLOW);
checkForTeamDead(*IDSTR_TEAM_RED);
checkForTeamDead(*IDSTR_TEAM_BLUE);
checkForTeamDead(*IDSTR_TEAM_PURPLE);
```

**Keep all four checks.** They mark the unused teams as dead. Without them no team can be the last one.

**Who drives off too early is destroyed.** While a team has no player, a check with `"leave"` destroys the player who
crosses the line. They read "Wait for somebody to join the other team before starting." In `MTC_Into_Thick_Air` this
happens to Yellow at 300 meters already, because its warning is such a check too.

### Objectives, waves and the end

| You want to | Write |
|---|---|
| complete an objective | `RedObjective1.status=*IDSTR_OBJ_COMPLETED;` |
| let a team's destroyed players in again | `reinforcementWave(*IDSTR_TEAM_RED);` |
| end the mission | `schedule("missionEndConditionMet();",10);` |

Before the end, both maps call `flushConsoleScheduler();`. **It stops every waiting `schedule()` on the server,** also
those of a server tool or another script. So call it only at the end, and write the line that ends the mission after it.

**Call a wave while the team still has a living player.** Once the last one is destroyed, somebody of the team must drop
in within ten seconds, or the other team counts as the last one.

**Remove the vehicles at the end.** Both maps call `deletePlayerVehicles()` of the library. Its comment gives the
reason: "To prevent immediate mission start before deletion of old vehicles".

## Settings

### In the map

`<Team>` is `Red`, `Yellow`, `Blue` or `Purple`. The library has no defaults for these.

| Global | Meaning |
|---|---|
| `$MissionName` | the name shown in the rules and in the log |
| `$<Team>Race` | `"Rebel"`, `"Empire"`, `"Alliance"`, `"Promethean"`, `"Metagen"` or `"NONE"` |
| `$<Team>Briefing1`, `$<Team>Briefing2` | the two boxes after a drop-in; both maps put the objectives in the second |
| `$MissionHistorical` | the background story, shown in the rules |
| `$SpecialRules` | a line sent to each player who drops in |

### In the library

`$combatSlowdown` (150) is how much a player's vehicle is repaired for each hit on another. To change it, set it below
the `exec` line, because the library sets it when it loads.

**It does nothing in the two missions.** Both have a `vehicle::onAttacked()` of their own, which replaces the library's.

## How it hooks into the game

The library loads stock `multiplayerStdLib.cs` and defines the game's callbacks itself. **A copy of one of these in your
map, below the `exec` line, replaces the whole function:**

| Callback | What you lose if you replace it |
|---|---|
| `onMissionLoad()` | the reset for a new mission, the rules text, all `init` calls |
| `player::onAdd()` | the permission of a new player, the welcome, the log |
| `player::onRemove()` | the log |
| `vehicle::onAdd()` | the permission test, the vehicle test, the briefing |
| `vehicle::onDestroyed()` | barring, team kills, death messages, the check for the last team |
| `vehicle::onAttacked()` | the repair for a hit; both maps replace it |
| `initScoreBoard()` | the scoreboard |

`onMissionStart()` and `onMissionEnd()` are free: the library does not define them.

**Two stock things stop working:** the penalty for hitting team-mates (`$enableTeamHittingPenalty`), and the freeing of
a healing pad when the player on it leaves the server. The two maps have no such pads.

**HercBoost uses the same key and the same remote function.** Ctrl+D calls `remotehoverswitch()`. If a map loads
HercBoost's library too, the one loaded last answers.

<details>
<summary>Evidence and details</summary>

- `setDefaultMissionOptions()` is the library's too. It sets team play, team damage, no deathmatch and no mixed
  technology. Only the Create Game screen calls it; a dedicated server takes these from its own file.
- For an AI, give it a handler by its name, as `MTC_Into_Thick_Air.cs` does with `nexus::vehicle::onDestroyed()`. It
  replaces the general one for that vehicle, so the map copies the death message into it.

</details>

### Functions a map can use

`%team` is the text of a team, such as `*IDSTR_TEAM_RED`. `%task` is script text, such as `"myFunction();"`.

| Function | What it does |
|---|---|
| `MPTeamCheckBoundary(%dir, %obj2, %distance, %team, %callback, %time)` | runs the text once a living player of the team enters or leaves the distance |
| `checkThatTeamReports(%team, %obj1, %task)` | runs the text when enough players are within 300 meters |
| `reinforcementWave(%team)` | lets the team's destroyed players drop in again |
| `countLiving(%team)` | gives the living part of a team in percent |
| `playerLoop(%task1, %task2, %team)` | runs a command for each player of a team, or of `"all"` |
| `setTeamMarker(%nav, %status, %team)` | shows or hides a nav marker for one team |
| `displayObjectives(%who)` | shows a player the objectives of their team |
| `checkIfPlayerDead(%who)` | gives `"ALIVE"`, `"DEAD"` or `"NOT ON"` |
| `pickPlayer()` | gives the vehicle ID of a random living player, or 0 |
| `deletePlayerVehicles()` | removes the vehicles of all players |
| `logPlayerList()` | writes every player, their team and vehicle to the log |
| `fadeToRed()`, and for the other teams and `Neutral` | colours everybody's screen |

**Two rules for the first two functions.** They write their own call down again for the next check, so:

- give the object as an ID, from `getObjectId()`, not as a path;
- put no quotation marks inside the text. Call a function of your own that holds the rest.

In the server's console, `announce("text");` sends a line to everybody.

<details>
<summary>Evidence and details</summary>

- `countLiving()` divides by the number of players on the team, so for a team with no player it divides by zero.
- `setTeamMarker()` hands `setNavMarker()` a player ID; that was not run. With a vehicle ID the player saw nothing until
  they pressed N [R, 1.000 server, 1.003r client].

</details>

## Techniques worth knowing

All pieces are by Dungat.

### A permission kept on the player

One word on the player decides whether a new vehicle may stay. `vehicle::onAdd()` reads it, and every other part of the
script only sets it. From `multiCampaignStdlib.cs`, shortened:

```
if ((%player.entry== "Allowed")&&($missionStarted)) {damageObject(%who,30000); say(%player,0,"You are not allowed to join. ..."); ... return;}
```

### Moving a whole team

Red begins `MTC_New_Turkhazakstan` inside a dropship, far from the battle. When it lands, the script moves Red's drop
points onto markers at the landing place. Then it drops every Red player there:

```
relocateTheDropPoints(1);
...
playerLoop("redrop(playerManager::playerNumToVehicleId(","));",*IDSTR_TEAM_RED);
```

When the fight begins it moves the points again, so that the wave arrives on the flank.

A suggestion for your own map: call `redrop()` a second after moving the points. A moved object can still give its old
place until a moment later.

## Known problems

### What Dungat's readme says

- `MTC_New_Turkhazakstan` "loads far too slowly", the other map less so. "Its cause is still unknown."
- Players who are in the game before a map changes the allowed vehicles do not see the change in the vehicle bay.
- Yellow's help pylons in `MTC_New_Turkhazakstan` stand inside another shape and cannot be scanned.
- `killChannel()` "does not seem to work" for the truck in `MTC_Into_Thick_Air`.

### Seen in the library

- **The plain Apocalypse is always refused.** The library spells it `Apocalpyse`. In `MTC_Into_Thick_Air` a Yellow
  player can pick one and is then destroyed.
- **The Knight's Disruptor is refused too.** The library writes `Knight's Disrupter`.
- **Vehicles missing from the list are refused,** among them the Outrider Apocalypse.
- **On a server with the German or French game many vehicles are refused,** because the library compares English names.
- **A player on an unused team is always sent to Yellow,** and their vehicle is not tested. Close such teams in the
  server file.
- **When all players die, the box counts 0 objectives for every team,** whatever they completed.
- **The last player of a team may leave without the team being counted as dead.** Then the map waits for its own end.
  Not checked in a game.
- **`checkThatTeamReports()` counts every player near the point,** enemies too.

### Seen in the two maps

| Map | Problem |
|---|---|
| `MTC_Into_Thick_Air` | Red gets no warning at 300 meters: the text of the call lacks its end |
| `MTC_Into_Thick_Air` | `getObjeectId` is a slip: Yellow's return to base may count at once, or never |
| `MTC_Into_Thick_Air` | the patrol ends at the last nav marker: `onArriveBase()` does not exist |
| `MTC_New_Turkhazakstan` | a rebel who fires on an enemy stays hidden from radar: a `return` lacks its `;` |
| both | the cleanup deletes functions by short patterns; do not copy it |

**About that cleanup.** `deleteFunctions("red*")` also fits the game's own command `redrop`. A deleted command is gone
until the server restarts, and Red would then stay in the dropship in every later game. Whether a pattern reaches it was
not checked. In your own map give full names, or a prefix of your own.

### Repairs you can make

These are suggestions, made for this page and not run. Change your copy of the library:

1. Write `Apocalypse` for `Apocalpyse`, in three places.
2. Write `Knight's Disruptor` for `Knight's Disrupter`, in three places.
3. In `resetTeam()`, put braces around both commands of each `if`:

```
if($YellowRace!="NONE") { setTeam(%vehicle, *IDSTR_TEAM_YELLOW); return; }
```

<details>
<summary>Evidence and details</summary>

Line numbers are those of `multiCampaignStdlib.cs`, or of the map named.

- **Vehicle names.** Lines 262, 782 and 834 have `Apocalpyse`; 274, 794 and 846 `Knight's Disrupter`. The names in
  the game are `Apocalypse` and `Knight's Disruptor`, but `Disrupter` for the plain one [S, `Sim.Strings.cs`].
  `MTC_New_Turkhazakstan` forbids the plain Terran vehicles anyway.
- **Other languages.** The German game says `Talon (Ritter)`, the French `Griffe du Chevalier` [S, their
  `Sim.Strings.cs`].
- **`resetTeam()`** (line 163) has `if(...) setTeam(...); return;`. An `if` without braces covers one command, so the
  first `return` always runs. In a mission without Yellow the player keeps the unused team.
- **`countObjectives()`** (line 523) compares the text `RedObjective1Status`, not the status of that objective.
- **The last player leaves.** The check at line 157 asks for the team of the vehicle a moment later, when that vehicle
  may be gone.
- **A team's `Eliminates()` function may run more than once.** Each death schedules a check of its own for 10 seconds
  later. Both maps' endings call `flushConsoleScheduler()`, which drops the rest.
- **`MTC_Into_Thick_Air.cs`:**
  - Line 249 passes `"distanceWarning(*IDSTR_TEAM_RED"`.
  - The slip `getObjeectId` is in line 545. What `getDistance()` answers without an object is not known.
  - Line 331 names `onArriveBase()`, while the function is `onArriveJuliet()`.
  - The speed `fast` in lines 346 and 633 is no speed: the vehicle drives at the speed of `low` [R, 1.004].
- **`MTC_New_Turkhazakstan.cs`,** line 399: without the `;` the next line becomes the value to return. So
  `setVehicleRadarVisible( %attacker, true )` runs only for a hit on the own team.
- **The patterns.** `deleteFunctions()` with a command's exact name removes the command until the restart [R, 1.004 and
  1.000]. Not run: a pattern. The map itself uses `redrop()` in each game.
- **A moved object** reads its old place until a moment later [R, 1.003r and 1.000].

</details>

## Credits and sources

| Who | What |
|---|---|
| Dungat | the mode, the library and both maps |
| Zephyr | the idea |
| Dolf Kooz | "a lot of the campaign code" |
| Orogogus | the server logging, and help with the server |
| Dull WR, Inferno Black Grud, \|Ice\|Nato, "the LORD can save you=" | testing |

The first line of `MTC_Into_Thick_Air.cs` says "This map is based on DefendSaThauri", a
map by Dolf Kooz.

Dungat ended his work on the mode with this version. His readme leaves two ideas for new missions to others.

Read for this page: all files of `mtc_mp1.zip`, the readme of `team campaign missions.zip`, and stock
`multiplayerStdLib.cs` and `Sim.Strings.cs`.

## How we know

This page was read in the scripts and the `.mis` files; it was not checked in a running game. The tags in the folded
parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here the mod's own files |
| [S] | a script that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the mod's own files too |

Facts with an [R] or [E] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
