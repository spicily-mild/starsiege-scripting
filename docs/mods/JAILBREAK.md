# Jailbreak

Jailbreak is a team game mode by Orogogus, made as one map: `Martian_Jailbreak`. A player who is destroyed comes back
in a jail inside the enemy base. There they wait until a team mate drives onto the pad beside the jail. If a whole
team is in jail, it is executed and starts again in its own base.

**What you can do with it:** host the map, learn from its script, or make a jail map of your own with
[the steps below](#making-another-map-of-it).

One version is known, from August 1999. Orogogus wrote that it follows how they think Jailbreak for the game Quake
works. They called it "a pretty unpolished script", so read [Known problems](#known-problems) before you host it. This
page comes from reading the files. **The map was not run for it.**

## Before you start

- Only the server needs the files. Players install nothing.
- You need at least one player on each of two teams, Red and Yellow.
- New to scripts? Read [`GETTING_STARTED.md`](../GETTING_STARTED.md) first.

**Words used on this page**

| Word | Meaning |
|---|---|
| vehicle bay | the screen where a player chooses a vehicle |
| drop | to enter the map with a vehicle |
| drop point | a place where vehicles enter the map |
| `.mis` | the mission file: the map's objects |
| trigger | an unseen area that calls a function when a vehicle enters it |
| script class | a word set on an object in the mission editor. It decides which function answers for it |
| callback | a function that the game calls, such as `vehicle::onDestroyed()` |
| dot-operator variable | a value kept on a player, such as `%player.locale` |
| stock | made by Dynamix, shipped with the game |

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [Making another map of it](#making-another-map-of-it)
- [Settings](#settings)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

### How a game starts

1. Every player drops into a jail. Red's jail stands in the Yellow base, and Yellow's in the Red base.
2. As soon as both teams have a player on the map, everybody is moved to their own base.
3. For the next 60 seconds, whoever drops is sent straight to their own base.
4. Then all players read "Free teleports are now off; Jailbreak has begun".

From now on, a player who drops stays in jail. The one exception is the first drop after an execution.

### The pad beside each jail

What the pad does depends on who drives onto it:

- **A player of the jailed team** frees every prisoner of that team. Each one lands at one of eight points in their
  own base, picked at random.
- **A player of the other team** reads the names of the prisoners.
- **A computer-controlled Herc** changes nothing.

A prisoner who drove out alone would still count as jailed. Once in jail, only the pad sets a player free.

### The execution

1. A player is destroyed. The script waits 5 seconds, then looks at that player's team.
2. If the team has vehicles, but all of them are in jail, the whole team is executed 3 seconds later.
3. On the next drop each member goes straight to their own base.

### What happens to a player

This is after the free minute.

| The player | What the script does |
|---|---|
| is destroyed | the next drop is in jail |
| is destroyed by an execution | the next drop goes straight to their own base |
| joins late | drops into jail |
| waits in jail | hidden from radar until freed |
| goes to the wait room with Esc | nothing; the vehicle stays where it is |
| goes back to the vehicle bay | counts as destroyed, a kill for the other team included; jail at the next drop |
| leaves the game | counts as destroyed, a kill for the other team included |

### How the map ends

**No team wins.** The map ends in one of two ways:

- **A team has no vehicle left on the map** 5 seconds after one of its players was destroyed. All read that there are
  not enough team members, and the map ends 10 seconds later. With only this map on the server's list, it starts anew.
- **The server's kill limit or time limit is reached.** Both are 0, which means off, in the server file that comes
  with the map.

### The scoreboard

It is the stock team board: score, kills and deaths. A kill is worth 3 points and a death costs 2. A team's kills are
the enemy players destroyed, whoever did it. Even a crash counts for the other team.

### What is left of the original map

The map was made from stock `WAR_Martian_Standoff`. Its turrets, generators and three guard Hercs for each team are
still there. Destroying the buildings does not win the game.

A destroyed generator shuts down its turret. A destroyed guard Herc is replaced after a while.

<details>
<summary>Evidence and details</summary>

- All from `Martian_Jailbreak.cs` [C]. Drop: `vehicle::onAdd()` (line 682). Pads: `RedLiberate::trigger::onEnter()`
  (438) and `YellowLiberate::trigger::onEnter()` (471). Freeing: `freeReds()`, `freeYellows()`, `teleportPlayer()`.
- Check and execution: `endGameCheck()` (637) and `massacre()` (550).
- `$getOutOfJailFree` is 0 before the start, 1 in the free minute and 2 after it.
- A pad does not ask whether the driver is free. A prisoner who got out of the building could use it too. Whether the
  buildings hold a vehicle in is not known.
- In the vehicle bay the old vehicle is destroyed; in the wait room it stays [R, 1.000 server; E, 1.004]. The same
  callback runs when a player leaves the game [R, 1.003r and 1.000].
- The team board reads `getTeamKills()`, which returns `$redKills` or `$yellowKills`. A player's kills are
  `%player.numKills`: any vehicle of another team, guard Hercs included.
- 3 and 2 are `$killPoints` and `$deathPoints` of `DMstdLib.cs` [S].

</details>

## The files

All four come in `martianjailbreak.zip`, which is also inside `SMP.zip`. **They are not included with this page.**

| File | What it is | Where it goes |
|---|---|---|
| `Martian_Jailbreak.cs` | the script, with the whole mode in it | `multiplayer\` |
| `Martian_Jailbreak.mis` | the map's objects | `multiplayer\` |
| `Server_Martian_Jailbreak.cs` | settings for a dedicated server | the game folder |
| `Jailbreak_README.txt` | readme | anywhere |

Do not confuse it with `Operation_Jailbreak.cs`, which is a campaign mission.

<details>
<summary>Evidence and details</summary>

The files are dated 13 to 15 August 1999 in the zip. The author's script page gives 14 August 1999. All known copies
of the zip hold the same files. sha256:

```
deacc135bfa50848f3e5c9794300a1525a80a86be9140a7d8bb64aa380870e88  Martian_Jailbreak.cs
266ec63835a882f25f09b8870266ebf975026cb7fa8e28578fbde9bda55f8d37  Martian_Jailbreak.mis
6ce2d666165676b5676308b440bc3c60f73674ff928a0572dc4fe0883ad6dcbf  Server_Martian_Jailbreak.cs
```

</details>

## Installing and running

1. Put `Martian_Jailbreak.cs` and `Martian_Jailbreak.mis` into `multiplayer\`.
2. To host from the menu, choose **Create Game** and pick the mission `Martian_Jailbreak`. You are done.
3. For a dedicated server, put `Server_Martian_Jailbreak.cs` into the game folder.
4. In that file, set an end for the game: `$server::TimeLimit` in minutes, or `$server::FragLimit` in kills by one
   player. With both at 0 the map runs until a team is empty.
5. Start the server from the game folder, as the readme does:

   ```
   launch.exe infiniteSpawn starsiege -s Server_Martian_Jailbreak.cs
   ```

[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) explains dedicated servers.

**Leave out one step of the readme.** It tells you to copy `WAR_Martian_Standoff.ted.vol`, the ground of the map,
under a new name. The `.mis` names the stock file itself, so the copy should not be needed.

**Players need nothing.** The ground comes with the game, so only the server needs the map's files.

**Personal data.** The map has no log of its own. If your server file names a log in `$missionLogFile`, stock scripts
write player names and IP addresses into it. Take care when you share that file.

<details>
<summary>Evidence and details</summary>

- Steps: the readme [C]. The volume named in the `.mis` is `WAR_Martian_Standoff.ted.vol` [C].
- Who needs which file: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".
- The server file begins with `exec(serverLocation);` and puts `$Location` in front of the server's name. If you lack
  `serverLocation.cs`, write the whole name into `$server::Hostname`, or it begins with a colon [S, read].
- The log gets kill lines from `vehicle::onDestroyedLog()`, and the final scores from `logStandardMissionEnd()` [S].
  Joins are not logged, because the map replaces `player::onAdd()`.

</details>

## Making another map of it

There is no library. You copy the script and place the objects it looks for. The easiest start is a stock team map
with a building in each base that can serve as a jail.

### What the `.mis` must hold

| Object | Name or script class | Where |
|---|---|---|
| drop point group | `DropPointGroup1` | Yellow's jail, in the Red base |
| drop point group | `DropPointGroup3` | Red's jail, in the Yellow base |
| eight markers | `MissionGroup/YellowSpawn/spawn1` to `spawn8` | the Yellow base |
| eight markers | `MissionGroup/RedSpawn/spawn1` to `spawn8` | the Red base |
| trigger | script class `YellowLiberate` | beside Yellow's jail |
| trigger | script class `RedLiberate` | beside Red's jail |
| navigation markers | `MissionGroup/RedBase/n1`, `MissionGroup/YellowBase/n1` | each base |

**The drop point groups are the whole trick.** The game drops Yellow at group 1 and Red at group 3. In this map both
groups stand at a building of the enemy base, and so every drop is a drop into jail.

**The names must match exactly,** because the script builds them:

```
	%temp2 = "MissionGroup/RedSpawn/spawn"@%spawnPoint;
```

(`Martian_Jailbreak.cs`, Orogogus, in `teleportPlayer()`; `%spawnPoint` is a number from 1 to 8)

<details>
<summary>Evidence and details</summary>

- Read from `Martian_Jailbreak.mis`, compared with the stock map's `.mis` [C, S].
- Yellow's jail is the building `hbighouse2m.dis`, Red's is `hbighousem.dis`. The turret and the generator that the
  stock map has in each are gone.
- `spawn1` to `spawn8` are small triggers with no script class. `warp()` takes only their position.
- Each pad is an `hZenlite.dis` with a trigger from -20 to 20 metres around it. The nearest drop point of each jail
  is 70 to 80 metres from the middle of its pad.
- Groups 1 and 3 for Yellow and Red: [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), "Drop points" [S; C].

</details>

### The steps

1. Copy a stock team map's `.mis` in `multiplayer\` under a new name, for example `My_Jailbreak.mis`.
2. Keep a safe copy of its `.ted.vol` outside the game folder. The mission editor can rewrite that file when it saves.
3. In the mission editor, place the objects of the table above. Save, then put your copy of the `.ted.vol` back.
4. Copy `Martian_Jailbreak.cs` to `My_Jailbreak.cs`, beside the `.mis`. Set `$missionName = "My_Jailbreak";`.
5. Take out what belongs to the old map, unless yours has the same objects. The next list names it.
6. Put in the mended lines from [Known problems](#lines-that-would-mend-it).
7. Copy the server file. Change `$MissionCycling::Stage0` to your map's name, and give the server a name.

**What belongs to the old map** (step 5):

- the two `Pilot` blocks
- the functions whose names begin with `redGen`, `yellowGen`, `redHQ` and `yellowHQ`
- `trevorsCloneVehicle()`
- in `onMissionLoad()`, the six `getObjectId()` lines
- in `onMissionStart()`, the six `order()` lines, and `marsSounds()` if your map is not on Mars
- in `vehicle::onDestroyed()`, the six blocks that begin with `if( %this == $yellowHerc1 )` and the like

**Keep the end of `vehicle::onDestroyed()`.** It writes the log, shows the death messages and punishes team kills.

**Only Red and Yellow work.** Blue or Purple need counters, a pad function and a free function of their own.

## Settings

You change the numbers in `Martian_Jailbreak.cs`.

| Number | Where | Meaning |
|---|---|---|
| 60 | `vehicle::onAdd()`, last `schedule()` line | seconds of free drops at the start |
| 5 | `vehicle::onDestroyed()`, first two `schedule()` lines | seconds from a loss to the check of the team |
| 3 and 10 | `endGameCheck()` | seconds until an execution, and until the map ends |
| `$padWaitTime` = 45 | `onMissionStart()` | seconds before an ammo pad works again |
| `$respawnDelay` = 60 | top of the file | seconds until a guard Herc is replaced |
| `$respawnDelayNoHq` = 120 | top of the file | the same, once the headquarters is destroyed |

`$healRate` and `$ammoRate` have no effect here: the map's pads are the stock team pads, with rates of their own.

**The item bans work only from the Create Game screen.** There the map takes out the Disrupter weapon, two disrupter
vehicles and the field stabilizer. A dedicated server does not run that function: ban them in your server file.

<details>
<summary>Evidence and details</summary>

- `setDefaultMissionItems()` (line 121) names vehicles 17 and 8, component 875 and weapon 3 [C]. Only the Create Game
  screen calls it, and `setDefaultMissionOptions()` [R, 1.004; E, 1.000 and 1.004].
- The server file sets team play, the teams Red and Yellow, 12 players, and 0 for both limits [C].
- The pads' script classes are `YellowHeal`, `YellowAmmo`, `RedHeal` and `RedAmmo`; their functions are in
  `multiplayerStdLib.cs` [S]. The `ZenHeal` and `ZenAmmo` functions of the map have no trigger.

</details>

## How it hooks into the game

The map loads `multiplayerStdLib.cs` and `DMstdLib.cs`, then replaces some of their functions.

| Function | What the map's version does | What is lost |
|---|---|---|
| `player::onAdd()` | clears the player's free-drop mark | the welcome message, the join line in the log |
| `vehicle::onAdd()` | counts the player, then jail or base | nothing in a team game |
| `vehicle::onDestroyed()` | counts the loss, plans the check | nothing: messages, log and team-kill rule are kept |
| `getKills()`, `getTeamKills()` | return the map's own counts | the game's own kill counts |

If you add to one of these, write your lines into the map's function. A second function of the same name would replace
the first.

**The Game Info tab shows the wrong rules.** It has the stock team deathmatch text, because the map's own text is
commented out. Tell your players the rules in another way.

<details>
<summary>Evidence and details</summary>

- **Kept on a player:** `%player.locale` (0 in jail, 1 on the field), `%player.color` (`"RED"` or `"YELLOW"`),
  `%player.jailFlag` (1: the next drop goes straight to the base), `%player.vehicleId` and `%player.numKills`.
- **Kept for a team:** `$redTotal` and `$yellowTotal`, the vehicles on the map; `$redTeamersOnField` and
  `$yellowTeamersOnField`, those out of jail.
- The map adds no remote commands. `setRules()` runs inside `DMstdLib.cs` and sets the deathmatch text [S].

</details>

## Techniques worth knowing

### A mark that lasts until the next drop

A new vehicle has a new vehicle ID, but the player ID stays the same. So the script keeps the pardon on the player.
`massacre()` sets it, and `vehicle::onAdd()` reads it at the next drop:

```
		else if ((%player.jailFlag == 1) || ($getOutOfJailFree == 1))
		{
			teleportPlayer(%player.vehicleId);
		}
```

(`Martian_Jailbreak.cs`, Orogogus)

### One pad, two answers

A trigger only knows which vehicle came in. Each pad function first finds the player, and stops if there is none:

```
	%player = playerManager::vehicleIdToPlayerNum(%object);
	if(%player == 0) return;
```

(`RedLiberate::trigger::onEnter()`, Orogogus)

Then it asks for `%player.color`, once for each team, and does a different thing for each.

## Known problems

The author's page says of the script's problems: "Lots. This is a pretty unpolished script. The massacre logic goes
absolutely haywire rather often, and I haven't stopped to look it over yet." The massacre is the execution. The points
below were read in the code.

### An execution counts twice

**Each executed prisoner gives the other team two kills, not one.** `massacre()` adds a kill for every team member.
Destroying the vehicle then runs `vehicle::onDestroyed()`, which adds another. Members still in the vehicle bay add
one more too, although no vehicle of theirs is destroyed.

### A team can be executed twice

Two players of a team are destroyed less than three seconds apart. Each loss plans its own check, and each check can
order an execution. The second one also destroys members who have just come back to their base.

### A prisoner can be "freed" from the vehicle bay

A prisoner goes back to the vehicle bay, or was just executed and has not dropped yet. If a team mate reaches the pad
now, the script counts the absent player as free. Two things follow:

- That player's next drop is in jail, even after an execution.
- The team's count of free players stays too high. From then on the team may never be executed, even with all in jail.

### The map can end after an execution, or before the start

If nobody of the team is back on the map 5 seconds after an execution, the team counts as empty and the map ends.
The end is not called off when players return in the last ten seconds.

**With one player on a team, every loss after the free minute does this or brings an execution.** Back within 5
seconds, the player is executed in jail. Later than that, the map ends.

The same can happen to a lone player who waits for an opponent and goes back to the vehicle bay. The author found this
rule "pretty stupid" and planned to remove it.

### Smaller ones

- **Yellow's kills are not set back.** When the map loads again, Red starts at 0 and Yellow keeps its old number.
- **An execution may punish a player.** If a team mate was the last to hit a prisoner, the script can take the
  execution for that team mate's team kill. That is a warning and a destroyed vehicle; the second time, a kick.
- **Red players at Yellow's pad** can read "None yet" several times before the names.

### Lines that would mend it

These changes are a suggestion of this page. They are in no version of the map, and they were not run.
An empty team still ends the map with them.

1. At the top of the file, change `$Kills = 0;` to `$yellowKills = 0;`.
2. In `massacre()`, delete the two `if` blocks that raise `$yellowKills` and `$redKills`.
3. As the first lines of `massacre()`, stop if somebody is free:

   ```
   if((%targColor == "RED") && ($redTeamersOnField > 0)) return;
   if((%targColor == "YELLOW") && ($yellowTeamersOnField > 0)) return;
   ```

4. In `vehicle::onDestroyed()`, above the comment `// award the player a kill`, mark a player who has no vehicle:

   ```
   if(%tempPlayer != 0) %tempPlayer.locale = 2;
   ```

<details>
<summary>Evidence and details</summary>

- **Counted twice:** lines 568-576 and lines 761 and 773. An example: two Reds are in jail; the third is destroyed and
  has not dropped again. Yellow gets 1 for that loss, 3 from the loop and 2 from the prisoners: 6 kills for 3 losses.
  `massacre()` calls `healObject()` six times on each vehicle. Whether that can report one vehicle more than once was
  not run.
- **Executed twice:** `endGameCheck()` is scheduled at each loss (lines 768 and 780) and orders `massacre()` 3 seconds
  ahead. A second check inside those 3 seconds finds the same full jail. `massacre()` tests nothing when it runs.
- **Freed from the bay:** `freeReds()` tests only `.locale` and `.color`. `.locale` stays 0 after a prisoner's vehicle
  is destroyed. `vehicleIdToPlayerNum()` still gives the player for a wreck [R, 1.004 and 1.000], so
  `teleportPlayer()` raises the count. The next drop sets `.locale` to 0 without lowering it.
- **Yellow's kills:** line 12 sets `$Kills`, which nothing reads. The stock map sets `$yellowKills` in that place [S].
  Globals stay through a map change.
- **Team kill by execution:** a script's kill names the last attacker as the destroyer [R, 1.000, for
  `damageObject()`; not run for `healObject()` after a player's hit]. The penalty is stock `antiTeamKill()` [S].
- **"None yet":** the test at line 492 is inside the loop. In the Red function it is below the loop.
- **Hosted games:** a map change cancels planned calls only on a dedicated server [S; R, 1.004 and 1.000]. In a hosted
  game a planned check or execution can still run in the next map.

</details>

## Credits and sources

- **Orogogus** made the mode, the map and the server file.
- The base is stock `WAR_Martian_Standoff`, by Dynamix. Its script is still in the file for the most part.

Read for this page: all files of `martianjailbreak.zip`, and the author's script page, `scripts.html`. Of the stock
game: `WAR_Martian_Standoff.cs` and its `.mis`, `multiplayerStdLib.cs`, `DMstdLib.cs` and `missionStdLib.cs`.

## How we know

The map was read, not run. Facts about the game itself come from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md), with its tags. The tags in
the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here the map's own files. No tag means the same |
| [S] | a script or map that came with the game |
| [R, 1.000] | a run of that version of the game |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

1.003r is the community's 1.003 build of 2021.
