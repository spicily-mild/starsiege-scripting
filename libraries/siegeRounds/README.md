# Siege rounds: attack now, defend next

**Not yet played in the game; tried in a simulation of the script.** Two small game modes for two teams. Each has its
library and an example map. Take the one you like; you do not need both.

| | Rotating targets | Siege in two halves |
|---|---|---|
| What players see | Every few minutes two buildings of one base are named. One team destroys them, the other holds them. Then the other base's turn comes. | One team attacks a base against the clock. Then the map is loaded once more, the base belongs to the other team, and it must do better. |
| Who wins | the team with more targets destroyed after six turns | more buildings destroyed; with the same number, the quicker team |
| How long | up to 32 minutes | up to 2 times 11 minutes |
| Files | `siegeTargetsLib.cs`, example map `DD_Winter_Targets.cs` | `siegeHalvesLib.cs`, example map `SIEGE_Martian_Halves.cs` |
| Its map | the stock `CTF_Winter_Wasteland.mis`, unchanged | the stock `WAR_Martian_Standoff.MIS`, unchanged |
| Teams | Blue and Purple | Yellow and Red |

**Who can play:** from two players on, one in each team; made for up to eight. Any vehicle with weapons. Only the server
needs the files.

**If somebody is alone or leaves, nobody waits long.** Rotating targets: a turn without attackers is passed over, so one
player alone always attacks. Two halves: a half without attackers is over after a minute, so one player alone attacks
every other time. If the attackers sit in the wait room, the turn or the half ends after two to three minutes without
any of them in the field. If everybody leaves a dedicated server, the map ends after half a minute at most, and the next
players find a fresh one. Late players are told at their first drop-in what to do, and see the time that is left.

**Computer vehicles** may help on both sides, and a building they destroy counts for the attackers. They do not count as
attackers when the script asks whether anybody is there. The siege map has six: three guard the base, three go along
with the attackers, and none comes back once it is destroyed.

## Install (host only)

1. In the game's folder `multiplayer`, copy the stock mission file and give the copy the new name:
   - `CTF_Winter_Wasteland.mis` to `DD_Winter_Targets.mis`, or
   - `WAR_Martian_Standoff.MIS` to `SIEGE_Martian_Halves.mis`.

   Copy only the `.mis`. Never copy or change a `.ted.vol` file.
2. Put the library and the map's `.cs` into the same folder.
3. **A game you host yourself:** start the game, choose the map on the Create Game screen, team play, no time limit
   (or a long one, see below), and no frag limit (0, or the field left empty): a frag
   limit ends the map after a number of kills.
4. **A dedicated server** (one started on its own). The server files lie in the game's main folder, where `Starsiege.exe`
   is. Make a copy of `Server_TDM.cs` there and name it `Server_Siege.cs`. Open the copy in Notepad and change these lines
   where they stand. Do not write them a second time: a later line wins. For the siege map:

   ```
   $server::FragLimit = 0;
   $server::TimeLimit = 0;
   $server::TeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamBlue = false;
   $server::AllowTeamPurple = false;
   $MissionCycling::Stage0 = "SIEGE_Martian_Halves";
   $server::Mission = $MissionCycling::Stage0;
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. The line with `$server::Mission` is there already; it must
   stay below the `Stage` lines. Then start the server in the game's main folder with `Starsiege.exe -s Server_Siege.cs`.

   For the targets map set Blue and Purple to `true`, Yellow and Red to `false`, and name `DD_Winter_Targets`.
   - Write the siege map into the list **once**. The script plays it twice by itself.
   - A time limit of your own must be longer than one load of the map: more than 40 minutes for the targets, more than
     15 for the siege.
   - Without team play nothing starts: a line in the chat says so.

**Before you host another map from the game's menu,** restart the game. These maps shut out two teams, and the stock `DM_`
maps do not open them again on the Create Game screen (read in the scripts, not tried in the game).

**To undo it:** delete the files you added (the two `.cs` files, the copied `.mis` and `Server_Siege.cs`), or take
the map out of the server file you put it in. No file of the game was changed.

## Settings

Write them in the map's `.cs`, below the line that loads the library. A number that is much too small, or a word, is
replaced by the usual number when the first player drops in; the server's console says so.

| Rotating targets | Usual | What it does |
|---|---|---|
| `$sgr_tSeconds` | 300 | seconds a turn lasts at most |
| `$sgr_tTargets` | 2 | buildings named in one turn, 1 to 4 |
| `$sgr_tRounds` | 6 | turns in all; an even number is fair |
| `$sgr_tBreak` | 15 | seconds before the first turn and between two |

| Two halves | Usual | What it does |
|---|---|---|
| `$sgr_hSeconds` | 600 | seconds a half lasts at most |
| `$sgr_hGrace` | 60 | seconds from the first drop-in until the clock starts without an attacker |

## The rules in full

**Rotating targets**
- Which team begins is drawn. A turn ends when all its targets are down or the time is up.
- A destroyed building does not come back and is not named again. With five buildings to a base and two to a turn, the
  last turn of each team has one.
- A target that falls counts for the attackers, whoever shot it. A building that is not a target counts for nobody.
- A team that shoots down its own buildings, so that the others find no targets, gives the others a point for each.
- Kills are shown on the scoreboard but do not decide the match.

**Two halves**
- The clock starts when the first attacker drops in.
- The first team destroyed all six: its time is the clock of the second half. Otherwise the second team has the full
  time and wins as soon as it has destroyed more, or as many in less time.
  The chat shows whole seconds; the script compares the exact times.
- In the example each generator feeds one turret, as in the stock map. The attackers start in the valley, about 1200 to
  1700 metres from the base, not at the far base.
- If the host or a time limit changes the map in the middle, or everybody leaves, there is no
  second half: the next siege begins with its first.

## Put it into a map of your own

The first lines of each library list every step, and the example map shows them done. In short: load the library after
the stock libraries, name the teams and the buildings, and add one line each to your copies of `vehicle::onAdd()`,
`player::onRemove()`, `structure::onDestroyed()`, `onMissionStart()` and `onMissionEnd()`.

**What the map must hold**
- Two teams that are allowed, each with its own drop points (`DropPointGroup1` Yellow, `2` Blue, `3` Red, `4` Purple).
- Buildings made of `.dts` files (class `StaticShape`). Buildings made of `.dis` files (`StaticInterior`) cannot be
  used: they do not change sides and take no name.
- Rotating targets: at least four such buildings in **each** base, the same number on both sides.
- Two halves: **one** base with its buildings, and best some turrets.

A building with no name in the `.mis`, or one whose name another has too, is found by its place with
`sgr_near(group, x, y)`. The tool `mis_tree.py` lists the names and places.

Stock maps with two or more bases of at least four such buildings, by their mission files: `CTF_Winter_Wasteland`,
`CTF_Titanic_Assault`, `CTF_Stab_n_Grab`, `WAR_Martian_Standoff`, `DM_Heavens_Peak` and `DM_Terran_Conquest`; there may
be more. Leave out flags, walls and the pads' power generators.

**Beside another library**
- `respawnLib.cs` (computer vehicles that come back) and others go in beside it: in each of the copied functions stand
  the last lines of both.
- Both use the first of the three clocks on the screen: not beside a library that uses that one too.
- With `matchReadyLib.cs` (practice, ready, go) only the rotating targets go together: write `mtm_readyStart("sgr_tStart();");`
  in place of `sgr_tStart();`, and the ready file's other lines as its own README says. A building shot down in practice stays
  down. The siege does not: its clock starts with the first attacker, practice or not.
- The practice switch of the add-ons repairs and moves players for nothing: turn it off on these maps.
- Not beside a second library that ends the map or has a scoreboard of its own, and not both siege libraries in one map.
  On one server, one map after the other, they do not disturb each other.
- Two halves changes the first two places of the mission list between the halves and then puts them back. Do not use it
  with an add-on that changes the list while a map runs, such as a map vote.

## What is not known

Nobody has played either map. A first evening would show:
- whether players keep their team when the siege map loads the second time;
- whether the exchanged drop points are used from the first drop on;
- whether a building's new name and side show to everybody, and whether the N key points to the base;
- on servers older than 1.004: a building that is not a target can be destroyed before its turn (on 1.004 it should
  take almost no damage);
- whether the times suit slow vehicles, and whether the turrets are too strong for one attacker.

## Where the ideas come from

- Rotating targets: the settings of the Red Baron 3-D server by Dynamix (some targets for some time, then the sides
  change; destroyed ones leave the list).
- Two halves with the first team's time to beat: Siege in Tribes 2, by Dynamix.
- A base against the clock: Temujin's SIEGE maps for Starsiege. The name "defend and destroy": ACrisp [oAo].
- Moving drop points: Chupie Doll and Youth in Asia. The same map twice on the mission list: Rock.

Only the ideas were taken, no file and no text of the other games.
