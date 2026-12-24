# Two additions for capture the flag

**Not yet played in the game; tried in a simulation of the script.** If you play it, tell us what happened.

Two files. Take one, or both together, in any order.

- **`ctfTeamworkLib.cs`: helping counts too.** A few points for guarding your flag, for covering the one who carries the enemy's, and
  for having carried the flag that a team mate then brought home. When both flags are away and nobody can score, each team is told
  where its flag is.
- **`ctfDefenceLib.cs`: a base for few people.** While a team is small, turrets guard its flag. When enough players are there, the
  turrets sleep.

Only the server needs the files. Players download nothing.

## What the players see

**Teamwork**

| What you do | Points |
|---|---|
| destroy an enemy near your own flag while it is at home | 1 more |
| destroy an enemy near the team mate who carries a flag | 1 more |
| lose the enemy's flag, and a team mate captures it within 3 minutes | 2 |

- You read one short line, for example `+1 teamwork: you covered Ann.` The points are in the Score column. They never decide the
  match: the flags do, as always.
- One kill pays one of them, not both. Destroying a flag carrier pays what it always paid.
- Both flags are carried for a minute: Blue reads `Standoff: Pia has your flag, about 500 m northeast of the Purple Team's flag
  stand.` Purple reads the same about its own flag. Again every half minute until a flag is home.

**Base turrets**

| Players, Blue against Purple | Blue's turrets | Purple's turrets |
|---|---|---|
| 1 against 1 | on | on |
| 2 against 1 | off | on |
| 2 against 2 | on | on |
| 3 against 2 | off | on |
| 3 against 3, or more | off | off |

- One line to everybody when that changes: `Purple Team: few players, the base turrets are on.`
- A destroyed player still counts for 45 seconds, so a death does not switch anything. Who stays in the wait room after a
  death stops counting.

**Both files** also keep the flags in order. The game's own script counts wrongly when a computer vehicle of a team is destroyed: that
team's flag can then stay hidden while its players are there. Here the players are counted anew each time, and a flag whose carrier
has vanished goes home at the next drop-in, death or leave.

## Who it is for

- **Two people:** the turrets and the standoff lines work with one against one. Guarding pays too. Covering and helping need a team mate.
- **Three to eight:** all of it.
- **Computer vehicles** may be on the map. They do not count as players and get no points, and they do not carry flags (that is the
  game's own rule).
- Any vehicle.

## Files

| File | What it is |
|---|---|
| `ctfTeamworkLib.cs` | points for helping, the standoff lines |
| `ctfDefenceLib.cs` | base turrets by number of players |
| `CTF_Teamwork.cs` | example map with the first file |
| `CTF_HomeGuard.cs` | example map with both |

All go into the game's folder `multiplayer`.

## Try it: the example with both

1. In `multiplayer`, copy `CTF_Balance_of_Power.mis` and call the copy `CTF_HomeGuard.mis`. Do not change it, and copy nothing else of
   that map.
2. Put `CTF_HomeGuard.cs`, `ctfTeamworkLib.cs` and `ctfDefenceLib.cs` into `multiplayer`.
3. Start the game and pick `CTF_HomeGuard` in Create Game, with team play, Blue and Purple. Leave the frag limit empty.
4. **For a dedicated server** (one started on its own, for others to join): the server files lie in the game's main folder, where
   `Starsiege.exe` is. Make a copy of `Server_CTF.cs` there, name it for example `Server_HomeGuard.cs`, and open the copy in
   Notepad. Change this line where it stands. Do not write it a second time, because a later line wins:

   ```
   $MissionCycling::Stage0 = "CTF_HomeGuard";
   ```

   Delete the other lines that begin with `$MissionCycling::Stage`. Leave the rest: team play, Blue and Purple are set there already.
   Start the server with `Starsiege.exe -s Server_HomeGuard.cs`.
5. Look at the Game Info page: the new rules are among the old ones.

For the other example: `CTF_Teamwork.mis`, `CTF_Teamwork.cs` and `ctfTeamworkLib.cs`.

**To undo it:** delete the files you added, your copy of the server file too. Nothing of the game was changed.

## Put it into your own map

Your map must be a capture-the-flag map that loads `CTFstdLib.cs`.

1. Below `exec("CTFstdLib.cs");` write one line or both:

   ```
   exec("ctfTeamworkLib.cs");
   exec("ctfDefenceLib.cs");
   ```

2. Settings come below these lines.
3. If your map has its own `onMissionStart()`, it must call `initGlobalVars();` (every such map must).
4. In `onMissionLoad()` write `setRules();`. If your map writes its own Game Info text, add `@ cfx_rulesText()` to it.
5. For the turrets, name them in `onMissionStart()`, below `initGlobalVars();`:

   ```
   cfx_guard("blue", "MissionGroup/BlueBase/turrets");    // turrets that stand in your .mis: one, or a group of turrets only
   cfx_newTurret("purple", 4, -190, 1270, 180);           // a new one: type, x, y, and where it faces
   ```

   - The colour is `"yellow"`, `"blue"`, `"red"` or `"purple"`, in small letters. At most 12 turrets a team.
   - It faces: 0 north, 90 west, 180 south, -90 east.
   - Types: 4 and 5 Earth laser (short, tall), 6 and 7 Mars, 8 and 9 Moon, 10 and 11 Titan, 12 and 13 Venus; 1 Cybrid laser, 2 Cybrid
     missile. The game has 1 to 35, without 24. Another number is refused, and the console
     says so.
   - Choose level, open ground about 70 m from the flag, away from the team's own drop points.

**Has your map a function of its own that is also in the file?** Then the map's counts and that part is lost. For
`ctfTeamworkLib.cs` these are `vehicle::onDestroyed()`, `playerDropsFlag()`, `checkFlagRetrieved()`, `checkFlagStolen()` and
`getPlayerScore()`: copy the lines under `added by ctfTeamworkLib.cs` into yours. For both files these are `adjTeamCount()` and `setRules()`:
copy what is marked `added by ctfExtras`. And `getTeamPlayerCount()`: delete yours, because ours counts the players anew each time.
A map's own `vehicle::onAdd()` is no trouble if it calls `adjTeamCount()`, as `CTF_Stab_n_Grab.cs` does.

**Beside another library:** load ours directly behind `CTFstdLib.cs`. A library that has its own whole
`vehicle::onDestroyed()` must get our line, `cfx_onKill(%destroyed, %destroyer, %color);`, at the end of it. For a line of another
library, such as `rwn_onDestroyed(%destroyed);`, copy our `vehicle::onDestroyed()` into your map and put that line last.

The two match files (`matchReadyLib.cs`, `matchRoundsLib.cs`) go beside both files: copy `CTF_MatchMode.cs` and write our lines behind
`exec("CTFstdLib.cs");`. In practice there are no points for helping either. Our files set no clock on the screen; the first of the
three is the game's own flag clock, so no other library may use that one here.

## Settings

Change them below the `exec` lines.

| Setting | Now | What it is |
|---|---|---|
| `$cfx_guardPoints` | 1 | an enemy destroyed near your flag; 0: off |
| `$cfx_guardRange` | 250 | how near, in metres |
| `$cfx_escortPoints` | 1 | an enemy destroyed near your team's carrier; 0: off |
| `$cfx_escortRange` | 250 | how near, in metres |
| `$cfx_assistPoints` | 2 | you lost the flag, a team mate captured it; 0: off |
| `$cfx_assistTime` | 180 | seconds between the two |
| `$cfx_standoffAfter` | 60 | seconds with both flags away before the first line; 0: none |
| `$cfx_standoffEvery` | 30 | seconds between lines, 5 at least |
| `$cfx_fullTeam` | 3 | from this many players on a team guards itself |
| `$cfx_away` | 45 | seconds a destroyed player still counts |
| `$cfx_turretTell` | true | the line when turrets go on or off |

## What is not known

- Whether a turret can be switched off and on many times in one game. The game's own `WAR_Martian_Standoff.cs` switches turrets off
  this way.
- How strong two laser turrets are against one Herc, and so whether a single player can still win a flag from them. Make it easier
  with one turret a base.
- How far they shoot: read in the game's program, 200 m for a turret made by a script.
- Whether the turrets in the example stand clear of the buildings. The places were taken from the list of objects in the map file.
- Turrets have been seen to destroy vehicles of their own side. That brings the turret no penalty.
- A player who presses Esc and leaves his vehicle standing still counts as playing.
- A destroyed turret stays destroyed until the next map.

## Where the ideas come from

The points for guards and escorts and the call when both flags are away: Tribes 2, capture the flag (Dynamix). The base that defends
itself while few people play: a server script for Tribes 1.40. Only the ideas; nothing of those games is in these files. In
Starsiege a lost flag flies home at once, so "helped to carry it" is our own rule here.

The capture-the-flag functions are Dynamix's `CTFstdLib.cs`, copied whole with our lines marked. The map is
Dynamix's `CTF_Balance_of_Power` (Chupie Doll & Youth in Asia). The compass directions follow the Mercs' map `MI_Mars_3_SandD.cs`.
