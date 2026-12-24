# Bounty: everybody hunts one named target

A deathmatch with a list of names. You are told whom to hunt, and only that one gives you a point. The first with five
points wins, and the next map starts.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

The idea comes from the game type Bounty of **Tribes 2** (2001). Only the idea and the rules were taken, no script. The
rules are changed: computer pilots fill the list, you may shoot back, and a target that takes too long is changed.

## What the players see

| You destroy | Your points |
|---|---|
| your target | plus 1, and you get the next name |
| the one who hunts you | no change |
| somebody who shot at you before you shot at them | no change |
| anybody else | minus 1, also below zero |

- One line names your target and says where it is: `Target: Magpie (Seeker), 1200 m north-east. Points: 2 of 5.`
  While it is more than 400 m away you read this again about every 30 seconds; after a new target the first time can
  take up to a minute. Shoot nobody before you have read your first target, some seconds after you drop in.
- When your hunter hits you for the first time: `Ann hunts you. You may shoot back.`
- When you hit somebody else: `Ben is not your target: a kill costs you a point.`
- Scan somebody, and you read whether you may shoot.
- The scoreboard shows who hunts whom.
- Your own death costs no point. You keep your points and your target. Whoever leaves the server and comes back starts
  at 0.

Nobody holds up the game. If somebody else destroys your target, or it leaves, you get another one at once. If you have
not hit it for four minutes, you get another one too, as long as there is one. So hiding does not help. Whoever leaves
the game, or goes to the vehicle lab, gives the hunter the point if the hunter's hit was the last one on him. A later
hit by somebody else, or his own crash into a building, takes the point away.

## Who can play

- **One player or more.** Two to eight is what it was made for.
- **Computer pilots** fill the game up to five. With one player there are four of them, with two players three, with
  five players none. Whoever is dead or in the wait room for a minute is not counted. They have names and different
  vehicles: Magpie (Seeker), Old Saul (Emancipator), Nine Toes (Goad), Copperhead (Talon). One who is your target sets out to meet you.
- Computer pilots are targets. They get no points and cannot win.
- Any vehicle will do.
- Only the server needs the files. Players download nothing.
- **Deathmatch only.** On a server with teams nothing is hunted, and the players are told so.

## Files

| File | What it is |
|---|---|
| `bountyLib.cs` | the mode itself, for any deathmatch map |
| `DM_Bounty_Avalanche.cs` | example map: snow and hills |
| `DM_Bounty_Moonstrike.cs` | example map: the moon |

All of them go into the folder `multiplayer` in your Starsiege folder.

## Setting up an example map

1. In `multiplayer`, copy `DM_Avalanche.mis` and name the copy `DM_Bounty_Avalanche.mis`. For the moon: copy
   `DM_Moonstrike.mis` and name the copy `DM_Bounty_Moonstrike.mis`. The files that came with the game stay as they
   are. Copy no `.vol` file.
2. Put `bountyLib.cs` and the map's `.cs` file beside it.
3. To play from your own game: choose Multiplayer, create a game, pick the map and choose deathmatch. Leave the field
   Frag Limit empty.
4. For a dedicated server (one started on its own, with a server file): the server files lie in the game's main folder,
   where `Starsiege.exe` is. Make a copy of `Server_DM_ALL.cs` and name it, for example, `Server_Bounty.cs`. Open the
   copy in Notepad and change these lines where they stand. Do not write them a second time, because a later line wins:

   ```
   $server::TeamPlay = false;
   $server::FragLimit = 0;
   $server::TimeLimit = 30;
   $MissionCycling::Stage0 = "DM_Bounty_Avalanche";
   $MissionCycling::Stage1 = "DM_Bounty_Moonstrike";
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`; with one map only, the line with `Stage1` too. Leave
   the rest. Start the server with `Starsiege.exe -s Server_Bounty.cs`.

   The game's own kill count also counts computer pilots, so a frag limit would end the map too early. The time limit
   is up to you: when it runs out before anybody has won, the scoreboard shows who was ahead.

## Settings

Write them into the map's `.cs` file, **below** the line `exec("bountyLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$bnt_list` | 5 | points that win |
| `$bnt_fill` | 5 | computer pilots come until this many are in the game, players counted (not those who have been out for a minute); 0 means none at all. There are never more than 6 computer pilots |
| `$bnt_tell` | 30 | seconds between two reports where your target is; at least 10 |
| `$bnt_patience` | 240 | seconds without a hit until you get another target; at least 60 |

Example: `$bnt_list = 8;`

To make the computer pilots harder or easier, change `skill` and `accuracy` in the six `Pilot` blocks in
`bountyLib.cs`: 1.0 is the best, 0.2 is weak.

## Another map of yours

**A stock deathmatch map:** copy the example `DM_Bounty_Avalanche.cs` under a new name, and the map's `.mis` under the
same name. In the `.cs` change `$missionName`, the sounds in `onMissionStart()` and the music in `onMissionLoad()`. Then
look into the stock map's own `.cs`: what it has more, the functions of its pads for instance, you copy over.
`DM_Bounty_Moonstrike.cs` shows this.

**A map that has a script of its own:** the first lines of `bountyLib.cs` list what goes where. It is one line in each
of nine functions. If your map already has one of these functions, add our line as its last one, and do not write the
function twice.

**Beside another library:** both lines go into the same function, one below the other.

- With `respawnLib.cs` (vehicles that come back): fine. Its vehicles are nobody's target: a kill brings nothing and
  costs nothing. In a deathmatch they and the pilots of this library fight each other.
- With a library that has points of its own, `bringHomeLib.cs` for instance: choose one of the two.
- The computer pilots use the pilot numbers 101 to 106. Another script must not use the same ones.

## Taking it out again

Delete the files you put into `multiplayer` (the `.cs` files and the copies of the `.mis` files) and the server file you
made. Nothing that came with the game was changed.

## What is not known

- Whether the computer pilots leave each other alone. A line in the script asks them to. If they do not, they now and
  then destroy somebody's target, and that player gets another one.
- Whether a computer pilot who is your target comes all the way, or stops for a fight on the way.
- Whether players' wrecks stay lying on the map in a long game. This script takes away only those of its own computer
  pilots, as the stock deathmatch maps leave players' wrecks to the game.
- Whether the column with the names on the scoreboard is wide enough for a long name.
- The game reports a collision like a shot. So after a collision somebody may have the right to shoot back.
