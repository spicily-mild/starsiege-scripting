# Patterns, workarounds and limits

**Home of:** how to build a thing the game does not give ready-made, and the engine limits and crash causes met on
servers. **Not here:** the rule a pattern rests on: each pattern names the file that holds it.

Evidence tags as in SKILL.md. Where a stock or community script does the thing, it is quoted with its file (and its
author's handle); a form that no script of the corpus has is marked as a proposal.

Contents: 1 Respawning AI · 2 Trigger with a per-player message · 3 Per-player state and a cancellable timer · 4
Keeping the server topped up with AI · 5 Adding to a callback a library already defines · 6 Saving data between server
restarts · 7 Building what the language lacks (rounding, text, lists, a place behind the player) · 8 Engine limits and
crash causes · 9 The scoreboard by game type · 10 Shapes a map makes · 11 An AI wingman for each player · 12 A new
target for every AI whose target was destroyed · 13 A vehicle that does not die · 14 Acting when an AI reaches the end
of a path · 15 A squad of AI · 16 A door that opens when it is shot.

## 1. Respawning AI

**Give a vehicle of the `.mis` its order in `onMissionStart()` itself,** with no `schedule()`: stock
`WAR_Martian_Standoff.cs` does so (`order( $yellowHerc1, guard, $yellowHerc1Path );` after `initGlobalVars();`) [S],
and so do 91 other scripts of the corpus (`AI_OLY_Rampage.cs`, `mkswar2.cs`) [C]. **A vehicle made by the script gets
its order 1 s later,** as stock's `trevorsCloneVehicle()` does and the example below [S]. A nav marker made in the same
tick: SKILL.md 8 (`Guard`) [R, 1.003r]; orders given in the same instant: `commands.md` 3 [C].

The respawn copies the destroyed vehicle as the scripts do: Com. Sentinal [M.I.B.]'s `respawnVehicle()`
(`DM_Ship(2).cs`) makes `%clone = cloneVehicle(%destroyed);`, gives it `setTeam(%clone, getTeam(%destroyed));`, drops
it with `dropPod(...)`, orders it to `guard` and deletes the wreck 5 s later [C]. As written it brings each vehicle
back once: his handler tests `%destroyed == $herc1`, and no line puts the clone into `$herc1`; the example below does.
Stock `WAR_Martian_Standoff.cs`'s
`trevorsCloneVehicle()` clones, places the clone with `setPosition()`, puts it into MissionGroup with `addToSet()` and
gives its `guard` order 1 s later [S]. The handler is DMstdLib.cs's, copied whole, with the respawn appended
(section 5):

```
function onMissionStart()
{
   $guard = getObjectId("MissionGroup\\AI\\guard1");
   $guardPath = "MissionGroup/AI/guardPath";
   order($guard, Guard, $guardPath);
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs: the log, the death message, the team-kill rule
   vehicle::onDestroyedLog(%destroyed, %destroyer);
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if (%message != "")
   {
      say(0, 0, %message);
   }
   if ($server::TeamPlay == true)
   {
      if ((getTeam(%destroyed) == getTeam(%destroyer)) && (%destroyed != %destroyer))
      {
         antiTeamKill(%destroyer);
      }
   }

   // added by this map: respawn the guard
   if (%destroyed == $guard)
   {
      $guard = cloneVehicle(%destroyed);
      setTeam($guard, getTeam(%destroyed));
      addToSet("MissionGroup", $guard);   // stock WAR: a mission change then removes it, on every exe
      redrop($guard);
      schedule("order($guard, Guard, $guardPath);", 1);
      schedule("deleteObject(" @ %destroyed @ ");", 5);
   }
}
```

- **The wreck's delay is the script's choice, not a rule:** 5 s is the corpus's most used (about 200 files, Slade's MP
  Campaigns among them); Rock's Turkey Shoot uses 1 s (`RocksTurkeys.cs`: `schedule("deleteObject(" @ %turkey @ ");",
  1);` in `RocksTurkeyDown()`, the same for his Farmer) [C]. Stock `WAR_Martian_Standoff.cs` deletes the old vehicle
  10 s after cloning it: its `$respawnDealNoHq + 10` misspells `$respawnDelayNoHq`, and the unset name reads empty [S].
- **Some scripts test the object inside the text first,** `schedule("if (isObject(" @ %v @ ")) deleteObject(" @ %v @
  ");", 5);` (64 `schedule()` texts of the corpus, the Nova libraries among them) [C]. `isObject()` is True for any
  object that then holds the id (`schedule-and-eval.md`, "Repeating checks").
- **To delete only this wreck, mark it** (a proposal, not run). The id that is freed last is given out first [E, 1.004],
  so if something else has deleted the wreck meanwhile, a new vehicle may hold its id. It does not inherit the mark
  (`dot-operator-variables.md`, "How long it lasts") [R, 1.004, 1.003r and 1.000]:

  ```
  %destroyed.my_wreck = 1;                                  // in vehicle::onDestroyed()
  schedule("my_tidyWreck(" @ %destroyed @ ");", 10);

  function my_tidyWreck(%v)
  {
     if (isObject(%v))
     {
        if (%v.my_wreck == 1)
           deleteObject(%v);
     }
  }
  ```
- **Deleting a player's own wreck while the player is at the vehicle choice is safe.**
- **`cloneVehicle` writes `temp\temp.veh`,** so the game's `Temp` folder must exist [R, 1.003r].
- **A script-made vehicle that is neither in MissionGroup nor deleted survives every mission change** [R, 1.003r and
  1.000].

## 2. Trigger with a per-player message

An example written for this guide (no script of the corpus has these lines); the trigger's script class in the editor
is `gateWarn`, and the channel 0 is the one stock's death message uses (`commands.md`, the `say` row).

```
function gateWarn::trigger::onEnter(%trigger, %vehicle)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;                          // AI vehicle
   if (getTeam(%vehicle) != *IDSTR_TEAM_BLUE)
      say(IDSTR_TEAM_BLUE, 0, "Enemy at the gate: " @ getHUDName(%vehicle));
   else
      say(%player, 0, "Welcome back.");
}
```

`onEnter` runs at each entry, so the message comes each time the vehicle drives in.

- **A `.mis` trigger is for a small area:** a doorway, a gate, a heal or repair pad. Large triggers are not used. For a
  base or any wide area, scripts measure with `getDistance()` (which takes two objects) from an object the base already has: its HQ
  building, a nav marker
  to each vehicle, in a `schedule()` loop over the players when a script must notice an arrival ({HM} Sabre's Desolation:
  `checkstartbounds()` runs every 15 s), or at the moment of another event: the proof-of-concept `dropship.cs` (no author named; its doorways are triggers) talks only to the players near a base with
  `getDistance(%vehicle, getObjectId("MissionGroup\\Alpha base\\navMarker"))<1000` in a loop over the players [C];
  Desolation (a work in progress) checks `getdistance(%this, $humanbase.center) > 150`, `$HumanBase.center` holding the base's HQ building (`getobjectid("Missiongroup\\yellowbase\\HQ")`) [C]; stock `HD1.cs` measures a
  vehicle's distance to a zone object (`getDistance( getObjectId($har), getObjectId($cZone) )`) [S].
  What happens on arrival depends on the game mode: to act once per visit, a flag in a dot-operator variable on the
  player or the vehicle records that it has entered (cleared when it leaves); to act on it for as long as it is
  inside, act at every check that finds it there.
- **A `.mis` trigger's size is set in its properties in the mission editor (F2);** "a normal heal pad trigger" is
  `40 40 40`. Untick "Is Sphere" there for every new trigger: "it may cause problems with your trigger, especially if
  you want to make it bigger than a normal heal pad" (Com. Sentinal, M.I.B. Scripting Tutorial, chapter 1) [C].
- **A trigger ends at its box, with "Is Sphere" set too.** A `40 40 40` trigger catches a vehicle that touches the box,
  so about 20 m from its middle plus the vehicle's own size [E, 1.004]; a stock heal pad of that size, a sphere, caught
  a Herc at 20 m and not at 50 m [R, 1.004 and retail 1.000].
  - The sphere's radius is the box's whole shortest side, 40 m there, so in a cube "Is Sphere" changes nothing.
  - In a long box it cuts the ends off: `60 20 10` then works only within about 10 m of its middle (worked out from the
    same reading, not run). That is a reason to untick it for a gate or a finish line.
- **The contact rate property is the time between `onContact` calls,** 0.25 s in the stock pads [C;
  the 0.25 s: E, retail 1.000, read in the trigger records of the stock `.mis` files; not run].
- **The collision boxes of a trigger's editor page decide what it reacts to:** players, vehicles, projectiles. With all
  of them unticked no `onEnter`, `onContact` or `onLeave` ever runs, only `onAdd` and `onEnabled`, once, when the map
  loads [E, 1.004; not run]. Dynamix unticks projectiles for its pads (`script-kinds.md`, the pads) [S].
- **Capturing a base by standing shut down on its pad** (stock `CTF_Circular_Logic.cs`, copied by about 15 community
  maps): the pad's `onContact` tests `isShutDown(%object)`, counts the contacts by the same vehicle, and from 4 on
  gives the turrets to its team (`setTeam()` on each, then `order(<group>, Shutdown, false);`) [S, C]. Two things to
  change in a copy [S, read; not run]. The count and the last vehicle are one `$global` each per pad, so two vehicles
  shut down on it set each other back to 1 and nobody captures. And the capture runs again at every contact after the
  fourth, so a message or a score added there needs a test that the turrets change hands.
- **A thin trigger catches a fast vehicle:** the vehicle's own size is tested against the box, not its centre point
  (a reading), so a gate 1 m deep caught a Predator at about 32 m/s on every pass [R, retail 1.000 server and client].
  Not run: a flyer, a smaller vehicle, a gate under 1 m, a thin gate with "Is Sphere" ticked. By the reading above
  such a gate would work only near its middle.
- **A trigger a vehicle drives through is the community's lap counter:** the NASHERC race maps (Com. Sentinal's
  `NASHERCstdLib.cs`, 171 maps) place `.mis` triggers with script classes `finishline`, `checkpoint1`, `checkpoint2`,
  `pitroad`, `exitpitroad` across the track and count laps in `finishline::trigger::onEnter(%trigger, %vehicleId)`;
  their instructions give where each goes ("at the start/finish line", "1/3 of the way around the track"), not its
  size [C].

## 3. Per-player state and a cancellable timer

**A dot-operator variable on the player number holds per-player data** (`%player.numKills`: section 9). **A
generation counter makes the older scheduled calls of one timer do nothing,** which matters because a hosted game
keeps pending schedules across a map change (`schedule-and-eval.md`). One script of the corpus does it so (Rock's
`RocksRandomThoughts.cs`, `$RRTStartID`) [C]; the stock CTF library uses the time `schedule` returns instead (SKILL.md
section 6). **To stop every pending schedule at the map's end,** about 50 community maps call
`flushConsoleScheduler();` in `onMissionEnd()` (Gen. Raven's C&D and EF maps, Com. Sentinal's, Gen. Powio's) [C]; it
cancels the stock libraries' schedules too (SKILL.md 6). The counter stops one timer of your own and leaves the rest
running.

```
function startCountdown(%seconds)
{
   $countdown = %seconds;
   $countdownGen++;
   setHudTimer(%seconds, -1, "Reinforcements", 1);
   schedule("tickCountdown(" @ $countdownGen @ ");", 1);
}

function tickCountdown(%gen)
{
   if (%gen != $countdownGen)
      return;                          // a newer countdown replaced this one
   $countdown = $countdown - 1;
   if ($countdown <= 0)
   {
      say(0, 1, "Reinforcements have arrived.");
      return;
   }
   schedule("tickCountdown(" @ %gen @ ");", 1);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();            // the final scores, to the mission log

   $countdownGen++;                    // stops any running countdown
}
```

## 4. Keeping the server topped up with AI [C]

The Overrun library (`OVStdLib.cs` v3.51, by Orogogus, [OF] Pincushion and SDS Dolf Kooz) drops AI in waves [C]:
`OVNextWave()` schedules itself again, and `OVSpawnAttacker()` stops at a cap, `$OVmaxAttackers`, never below 6 (3
times `$server::MaxPlayers` when nothing has set it; its server file `Server_OV.cs` sets 2.5 times). Each attacker is
made with `NewObject(%name, %type, %vix)`, then `setTeam(%vid, *IDSTR_TEAM_RED);`, `setPilotId(%vid,28);` (its own
`Pilot Reaper` block), `addToSet("MissionCleanup", %vid);` (a `SimGroup` it makes at mission load and deletes at the
game's end) and a `dropPod(...)` a few seconds later. The attackers are kept in a list with each one's index on the
vehicle, `$OVattackers[$OVnAttackers] = %vid; %vid.OVaix = $OVnAttackers;`; `vehicle::onDestroyed()` takes one out by
moving the last into its place, and every 10 s `OVReviewAI()` destroys an attacker that has not moved for three checks
(`healObject(%vid, -50000);`) [C].

- **Key a roster from a bounded set** (slots, player numbers): array names are never freed, about 90 bytes for each new
  name [R, 1.003r] (section 7).
- A pilot id is not an object, so a dot-operator variable on it fails [R, 1.003r].
- AI act only after the first player's drop-in [R, 1.003r]. How many AI a server holds: `starsiege-ai-pilots`,
  section 6.

## 5. Adding to a callback a library already defines

The rule is SKILL.md 2.2: the callback keeps its engine name, the new function is a copy of the last definition on
the chain, the additions are appended, and the boundary between the two is shown. In the corpus [S, C]:
- Stock itself. `multiplayerStdLib.cs` defines `vehicle::onDestroyed()` as the team-kill check, under `// a generic
  enforcement of rules`. `DMstdLib.cs`, next on the chain, defines it again: first `// left over from
  missionStdLib.cs` over the call of that library's `vehicle::onDestroyedLog()`, a blank line, the death message it
  adds (`// this is weird but %destroyer isn't necessarily a vehicle`), a blank line, and under `// enforce the
  rules` the team-kill check of `multiplayerStdLib.cs` again. 199 community files carry the first comment on in
  their own copies.
- `StatStdLib.cs`: `// left over from DMstdLib.cs` over the whole copied body, Dynamix's comments left in it, a blank
  line, then the statistics it adds. `OCC_Alpha_Construct.cs` and six more files: the map's own lines, a blank line,
  `// Taken from DMStdLib.cs`, then the copy.
- Rock's `RocksDMlib.cs`: the stock body plus one last line, `RocksVehicleOnDestroyed(%destroyed, %destroyer);`.
  Gen. Raven's `Artificial_Intelligence_01.cs`: the stock body, then `if(%destroyed==$AI1) { ... }`.

The form:

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs: the log, the death message, the team-kill rule
   vehicle::onDestroyedLog(%destroyed, %destroyer);
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if (%message != "")
   {
      say(0, 0, %message);
   }
   if ($server::TeamPlay == true)
   {
      if ((getTeam(%destroyed) == getTeam(%destroyer)) && (%destroyed != %destroyer))
      {
         antiTeamKill(%destroyer);
      }
   }

   // added by this map: its own kill count
   Stat_countKill(%destroyed, %destroyer);
}
```

Two more forms of the same in the corpus [C]. The copy under a name of its own, called from the new callback, each
name with a prefix that says whose it is (SKILL.md 1.2): `SpoonHerc.cs` (Josef Jahn, v1.2, 2000) copies the two libraries' bodies as `DMonDestroyed()` and
`CTFonDestroyed()` and calls the one that its line at the library's end named in `$GameType` [C]:

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   if ($GameType == "DM") DMonDestroyed(%destroyed, %destroyer);     // the copied DMstdLib.cs body
   if ($GameType == "CTF") CTFonDestroyed(%destroyed, %destroyer);   // the copied CTFstdLib.cs body
}
```

A library that maps and other mods build on leaves them a hook: its own callback ends with a call to an empty
function under the library's prefix, which a later file defines again [C]. `Harvest_StdLib.cs`'s
`vehicle::onDestroyed()` ends with `HarvVehicleOnDestroyed(%destroyed, %destroyer);`, defined `{ }` in the library
under the comment "To be overwritten if the player makes one -- if not, no reason to show the admin an error (Unknown
Function)". Define such a hook after the `exec` of the library: `Harv_Desert_of_Ice.cs` defines this one above it, as a
comment in `Harv_Desolate.cs` wrongly tells map makers to, and the library's empty one replaces it.
`NASHERCstdLib.cs` does the same with `NashercVehicleOnDestroyed()`, which its race maps define
(`RACE_BSH_Deep_Space.cs`). Rock's `RocksVehicleOnDestroyed()` ends with `EXTVehicleOnDestroyed()`, empty until an
extension file defines it, and a map of his that has its own `vehicle::onDestroyed()` calls
`RocksVehicleOnDestroyed()` from it (`CTF_Feedback.cs`). In these scripts one file defines the callback in effect and
the others are reached from it by their prefixed names: write a shared library's part as such a function. Both places
for the callback are in the corpus, and neither is a rule: a library that defines the callback itself and leaves a hook
(Harvest, NASHERC, Rock's package) is in effect until a later file defines the callback again; a library of prefixed
functions only leaves the callback to the map, which calls them from its own copy (`CTF_Feedback.cs`).

**A mod that defines callbacks is `exec`ed again at every load,** since the game deletes every `vehicle::` function at
each map load (SKILL.md 2.1). From the end of a stock library it overrides (`VehicleLimiter.cs` asks for its `exec` in
`multiplayerStdLib.cs` [C]) it replaces the library's callbacks, but a map script that defines the same callback
afterwards still wins: the definition executed later wins [R, 1.003r and 1.000]. To win over the map too, `exec` the
mod as the map script's last line; for every map of a server, from the end of `loadMission()` (`script-kinds.md` 3)
[C].

**Where a library sets its `$globals` back:** at its top level, which runs again at every load when the map `exec`s it,
as stock `DMstdLib.cs` sets `$killPoints = 3;` and calls `setRules();` there [S]. A library's own `onMissionLoad()` or
`onMissionStart()` is lost when the map defines one. A count kept on the player ID stays from map to map
(section 9, "Credits, resets and team columns"), so set it back at the top level too, outside any function: the "Loop
over players" of SKILL.md section 3 with `%player.my_streak = 0;` in it. Orogogus's `SSVote.cs`, `exec`ed by the last
line of its `DMStdLib.cs`, does so [C, read from the code; not run].

### How server mods edited the stock libraries [C]

**A mod shipped its edited library as a loose copy beside the volume, which replaces the stock file** (the first
fundamental rule); most change one function or add one line, so a later patch to the library is easy to merge. Read
from the edited copies of `DMstdLib.cs`, `CTFstdLib.cs` and `console.cs` that circulated with mods, each compared with
stock function by function. The forms:
- **One line at the top of a callback:** qban01 ([OF] Pincushion) puts `if(!Qcheck(%this)) return;` first in
  `player::onAdd` of both libraries, so a banned player goes no further. Sentinal Mod v1.4 adds `order(%this, guard,
  0);` to `vehicle::onAdd`, commented "Let flyers take-off on spawn".
- **A rule changed in place:** atrscoring changes only `getPlayerScore` and `getTeamScore`, to kills / (deaths + 1) ×
  100 for players and teams alike.
- **The mod loaded from the library's last line,** so that its definitions win: spoonherc adds `$GameType="DM";` (or
  `"CTF"`) and `exec("SpoonHerc.cs");`; atrscoring ends with `exec(atrscoring);`; ssvote's `DMStdLib.cs` drops
  `player::onAdd` and `vehicle::onAdd` and ends with `exec("SSVote.cs");`, which defines them. Rock's Server Admin
  Package (2001-2005) asks for one line at the bottom of the stock `DMstdLib.cs` and `CTFstdLib.cs`:
  `exec("RocksStuff\\RocksDMlib.cs");` (`RocksCTFlib.cs` for CTF; the folder sits in the game folder, where `exec`
  reads a path with a folder from: `commands.md`, the `exec` row), a file of the stock callbacks with one added call
  each into the package (`RocksVehicleOnAdd(%this);`). Because the map's own `onMissionLoad` comes later and would
  replace his, the package marks a mission's start itself, at the first `player::onAdd` or `vehicle::onAdd`, with a
  global it clears in `onMissionEnd`; what runs once per server start is `exec`ed from the server file's last line. A
  map script can make the same `exec` as its own last line, so no copy of the library is needed (above).
- **`console.cs` as the mod's entry point:** a launch switch on `$cargv1` (Post-Prometheus: `if($cargv1==
  "-PPcampaign") exec("campaign\\Post-Prometheus\\repath.cs");`; Sentinal Mod's `-sentmod` sets `$sentModEnabled`);
  a volume of its own, `newObject( darklordVol, SimVolume, "DarkLord.vol" );`, then its strings file (DarkLord,
  DLBeta v1.02); reworked start-up switches (`-me`, `-s`, `+connect`: Unleashed, {[RS]}~RedPhoenix~). A volume named
  `Missions.vol` needs no edit: stock `console.cs` opens it when it is there (`script-kinds.md` 7) [S, read; not run].
- **A whole new library under its own name:** Nightfall[oAo]'s `CTF_Balance_of_Power_Revision_stdLib.cs` keeps the
  CTF structure and rewrites a dozen of its functions.

## 6. Saving data between server restarts

~BoP~Crow's `BoPstdlib.cs` (2001) keeps its ban list as globals and writes them out with `export()` after each ban,
then reads them back with `exec()` before each check [C]:

```
   $BAN::file = "BoP_Banned.cs";                  // in BAN::init()

   if ( isFile($BAN::file) ) {                    // in BAN::banned(%player)
      deleteVariables("$Banned::*");
      exec($BAN::file);
   }

   export("$Banned::*",$BAN::file,false);         // after a ban: the file written anew
```

**A file first written while the game runs is not found by `exec` until `appendSearchPath();` is called,** though
`isFile()` reads `True` [R, 1.004 and 1.003r; retail 1.000 has no such command] (`commands.md`, the
`appendSearchPath()` row): ship the file with the map, or call it before the `exec`.

**Did the last run end properly?** Starsiege Nova (`Nova_start.cs`, `Nova_Lib.cs`) reads its saved file when the game
(not a dedicated server) starts and tests a flag in it. If the flag is not `true`, it sets it,
`$modloader::crashFail = true;`, and `export`s the file again; its `quit()` sets the flag `false` and `export`s once
more. A flag still `true` at the next start means that the game crashed or was killed [C].

For free-form records, the M.I.B. IP Logger/Banner (Gen. Raven [M.I.B.] and Com. Sentinal [M.I.B.], `motd.cs`) appends
a line for each player who joins [C]:
`fileWrite("IP_LOGGER.txt", append, getDate(), " ", getTime(), " - ", getName(%player)," - ", getSquad(%player), " - ", getConnection(%player));`.
Both write a fixed file name in the game folder [C].

## 7. Building what the language lacks

| Need | How |
|---|---|
| Round to a whole number | `floor(%x + 0.5)` for numbers of zero or more; for any sign Com. Sentinal's `round()` (below), since `floor()` cuts a negative toward zero (SKILL.md 1.4) |
| Round to two places, show fixed places | Gen. Raven's `roundTo2dec()` and a fixed-places formatter (below) |
| Absolute value | `if (%x < 0) %x = -%x;`; written already as `abs()` by Dolf Kooz and Slade (the MP Campaigns maps, 63 files): `if ( %n < 0 ) { %n = %n * -1; return %n; } else { return %n; }` [C]. Com. Sentinal's `abs()` (`SS_Golf.cs`, M.I.B., 32 files) and {GotLag?}'s (`GLUtil.cs`) have no `return` and rely on the last expression (SKILL.md 1.2): do not copy them [C] |
| Integer test | `floor(%x) == %x`: ^TFW^ Wilzuun's `DynamicPathwaySystem.cs` tests `if (%mod != floor(%mod))`, and `OVStdLib.cs` (Orogogus, [OF] Pincushion) tests whether a wave number divides evenly with `if (($OVwave/%wN) == floor($OVwave/%wN))` [C] |
| Remainder of floats | `%` works on integers only; for floats subtract in a loop or use `%x - floor(%x / %n) * %n` (a proposal: in no script of the corpus, not run) |
| First n characters | `strAlign(%n, left, %s)`: the result holds exactly the first n characters (below) |
| Character k (1-based) | compare `strAlign(%k, left, %s)` with `strAlign(%k - 1, left, %s) @ %c` for each candidate `%c`; slow, so cache results. A negative width returns the whole text, so keep `%k - 1` at 0 or more [R, 1.004 and 1.000] |
| Starts with | `strAlign(%n, left, %s) == %prefix`, with `%n` the prefix's length: Rock's `RocksServerAdmin.cs` tests `if (strAlign(4, left, $BanIP[%i]) == "AIP:")` and `if (strAlign(1, left, %name) == "/")` [C]. The second looks for "stealth names": the game's own join and leave lines seem to leave a name that begins with `/` out, so scripts say the line themselves, `say(0, 0, %name @ " joined the game.");` (Rock's `RocksStealthOnAdd()`, Gen. Raven's maps; 160 files) [C; that the game leaves them out is what the scripts imply, not run]. `strAlign(strlen(%prefix), left, %s) == %prefix` is the same test for any prefix |
| Find text inside text; cut out the middle or the end; replace; split into a list | {GotLag?}'s `GLUtil.cs`: `FindString`, `GrabChars`, `ReplaceString`, `strtok`; 1.003 or later, with faults to repair (below) [C] |
| Text comparison that must not go numeric | SKILL.md 1.4 |
| Sine/cosine | a table of globals filled once: Com. Sentinal's `sin(%angle)` and `cos(%angle)` (`TrigonometryStdLib.cs`, `SS_Golf.cs`, M.I.B.; 11 files) return `$sin[%angle]` and `$cos[%angle]` after `%angle = round(adjustAngle(%angle));`, the globals `$sin0`…`$sin360` (the same variables) set once in the file. Its `getAngle(%x1, %y1, %x2, %y2)` counts degrees from east, growing to the left, so a heading is that less 90 (`DM_The_Crowd.cs`); for a point due north it returns nothing [C, read from the code]: test for that first |
| A place behind or ahead of the player | no sine needed: pick the axis by the quarter the heading lies in, as stock `calcAndDrop()` does (below) [S] |
| Lists | a global array and its count, looped with a counter: `OVStdLib.cs` (Orogogus, [OF] Pincushion), `$OVattackers[$OVnAttackers] = %vid; %vid.OVaix = $OVnAttackers; $OVnAttackers++;` [C] |
| Remove from a list | move the last element into the hole and decrement the count: `OVStdLib.cs`'s `vehicle::onDestroyed()`, `$OVattackers[%i] = $OVattackers[$OVnAttackers-1]; $OVattackers[%i].OVaix = %i;` then `$OVnAttackers--;` [C] |

### Rounding

**Com. Sentinal's `round(%number)` rounds to a whole number, any sign** (`SS_Golf.cs`, M.I.B.) [C]: -2.7 gives -3,
-2.2 gives -2, -2.5 gives -2 (a half goes toward zero below 0, away from it above). Copy it whole, under your own
prefix (`my_round()`): 79 corpus files define a `round()`, 68 of them with this body (Gen. Powio's, Gen. Raven's and
Orogogus's maps among them; Orogogus also as `Mercs::round()`), and the definition executed last wins (SKILL.md 1.2).

```
function round(%number)
{
   %roundNum = %number;
   if(%number > 0)
   {
      %excess = (%number - floor(%number));
      if(%excess >= 0.5) { %roundNum = (floor(%number) + 1); }
      else { %roundNum = floor(%number); }
   }
   if(%number < 0)
   {
      %excess = (floor(%number) - %number);       // (this comment is the skill's) floor(-2.7) is -2: excess 0.7
      if(%excess <= 0.5) { %roundNum = floor(%number); }
      else { %roundNum = (floor(%number) - 1); }
   }
   return %roundNum;
}
```

- **Two places:** Gen. Raven's `roundTo2dec(%num)` (Raven's Quickchats, 2003), for numbers of zero or more. It adds
  0.000001 and cuts the text after the second place because 1.004 cuts the sixth digit (`29 / 100` reads `0.289999`;
  `language-details.md`, "Number text") [C; R, 1.004 and 1.003r]:

  ```
  function roundTo2dec(%num)
  {
     %newNum = (floor((%num * 100) + 0.5) / 100) + 0.000001;
     %len = strLen(floor(%newNum))+3;
     if(%len < strlen(%newNum))
     {
        %newNum = strAlign(%len, l, %newNum);
     }
     return %newNum;
  }
  ```

  Not run: a value that rounds to 0, which leaves only the 0.000001 (if that reads `1e-06`, the cut leaves `1e-0`),
  and values of 1 or more, where the 0.000001 lies beyond the six digits kept and may not repair the second place. For
  a figure that can be either, use the fixed places below.

- **Fixed places (`3.00`):** a whole result reads with no point (`language-details.md`), so build the text from the
  whole count of the last place and pad it with zeros, rather than divide back. A proposal, in no script of the corpus
  and not run; for values under 10,000, since a larger count of hundredths turns to `e` notation:

  ```
  function my_fixed2(%x)
  {
     %sign = "";
     if (%x < 0)
     {
        %sign = "-";
        %x = -%x;
     }
     %c = floor(%x * 100 + 0.5);       // whole hundredths
     %whole = floor(%c / 100);
     %frac = %c - %whole * 100;
     if (%frac < 10)
        %frac = "0" @ %frac;
     if (%c == 0)
        %sign = "";
     return %sign @ %whole @ "." @ %frac;
  }
  ```

  A half stored just below its value (`1.005`) rounds down. Where a server's script can show the text (`say()`, a
  scoreboard column; `setHudLabel()` is for a script on the player's own machine): `commands.md` 1, `setHudLabel`.
- `newRound(%int, %roundTo)` (`roundUp.cs`) needs Memstar [C]. Dynamix's own "can't do rounding in console so hack
  it" counts whole minutes in a loop (`timeDifference()`, `multiplayerStdLib.cs`) [S].

### Text

- **`strAlign(%n, left, %s)` cuts `%s` to its first n characters when it is longer:** `strlen()` reads n, `echo` and a
  log show n, and `messageBox` and `say()` draw it as they draw text built to that length [R, 1.000 server, 1.003r
  client]. A long box: `commands.md` 1, the `messageBox` row.
- **Does a text hold another?** Rock's `RocksSubStr(%str, %substr)` (`RocksServerAdmin.cs`) counts how often, with
  `strlen()` and `strAlign()` alone, so it needs nothing that retail 1.000 lacks: for each `%i` from 0 to `strlen(%str) -
  strlen(%substr)` it tests `(strAlign(%i, left, %str) @ %substr @ "#") == (strAlign(%i + strlen(%substr), left, %str)
  @ "#")` [C, read from the code].
- **{GotLag?}'s `GLUtil.cs`** (v2.6, 2001-2002; the author asks for a credit comment) does the rest in plain script
  [C]: `FindString(%str, %sub, %start)` gives the position or -1; `GrabChars(%str, l|c|r, %num, %start, %fast)` and
  `FastGrabChars(%str, l|c|r, %num, %start)` cut characters from the left, middle or right (they need its
  `letterCheck()` and `$HEX` table); `strtok(%str, %delim, %arrayName, %start)` puts each piece in `$<arrayName>0`,
  `1`, ... (the same variables as `$<arrayName>[%i]`) and returns the count. Copy the functions a script needs, with
  the credit: `strtok()` needs `FindString()`, `FastGrabChars()`, `GrabChars()`, `letterCheck()`, the `$HEX` lines and
  an `abs()`. Or load the whole file with `exec("GLUtil.cs");` and define your `abs()` below that line [C, read from
  the code].
  The file is in `GLutils.zip` inside `GLpack.zip` (the M.I.B. site, starsiegemeninblack.com); it goes in the game folder
  or its `scripts` folder. Without the file, copy this. It is his code word for word, indented, without the usage
  comments; only `abs()` is another one (Dolf Kooz's, which returns its value) [C; not run in this form]:

  ```
  // strtok() and what it needs, from {GotLag?}'s GLUtil.cs 2.6 (letterCheck() after a function by Dull)
  $HEX0=0;  $HEX1=1;  $HEX2=2;   $HEX3=3;   $HEX4=4;   $HEX5=5;   $HEX6=6;   $HEX7=7;
  $HEX8=8;  $HEX9=9;  $HEX10=A;  $HEX11=B;  $HEX12=C;  $HEX13=D;  $HEX14=E;  $HEX15=F;

  function abs(%n)                     // not GLUtil's: Dolf Kooz's, which returns the value
  {
     if ( %n < 0 ) { %n = %n * -1; return %n; } else { return %n; }
  }

  function FindString(%str,%c,%start)
  {
     if(%start=="")%start=0;
     %str=convertspaces(%str);
     %c=convertspaces(%c);
     for(%x=%start;%x<strlen(%str);%x++)
     {
        if(strcat(strAlign(%x,left,%str),%c)==strAlign(%x+strlen(%c),left,%str))
        {
           return %x;
        }
     }
     return -1;
  }

  function strtok(%str,%tok,%array_name,%start)
  {
     if(%start=="")%start=0;
     %t=-1;
     while( ((%i=FindString(%str,%tok,%start)) != -1) )
     {
        %t++;
        eval("$"@%array_name@%t@"=FastGrabChars(%str,c,abs(%i-%start),%start);");
        %start=%i+1;
     }
     %t++;
     eval("$"@%array_name@%t@"=FastGrabChars(%str,c,abs((%start)-strlen(%str)),%start);");
     return %t+1;
  }

  function GrabChars(%str,%dir,%num,%start,%fast,%case)
  {
     if(%start=="") %start=0;
     if(%fast==""||%fast==0) %fast=2;
     %str=ConvertSpaces(%str);
     if(%dir == c || %dir == "c")
        %len=%start+%num;
     else if(%dir == l || %dir == "l")
        %len=%num;
     else if(%dir == r || %dir == "r")
     {
        %len = strlen(%str);
        %start=%len-%num;
     }
     for(%x=%start+1;%x<=%len;%x++)
     {
        %letter[%x] = letterCheck(strAlign(%x, l, %str),%fast,%case);
        if(%letter[%x] == "_") %letter[%x]=" ";
     }
     if(%dir == l || %dir == "l")
     {
        for(%x=%start;%x<=%len;%x++)
        {
           %end=strcat(%end,%letter[%x]);
        }
     }
     else if(%dir == r || %dir == "r")
     {
        for(%x=%len;%x>=%start;%x--)
        {
           %end=strcat(%letter[%x], %end);
        }
     }
     else if(%dir == c || %dir == "c")
     {
        for(%x=%start;%x<=%len;%x++)
        {
           %end=strcat(%end,%letter[%x]);
        }
     }
     return(%end);
  }

  function FastGrabChars(%str,%dir,%num,%start,%case)
  {
     return GrabChars(%str,%dir,%num,%start,1,%case);
  }

  function letterCheck(%str,%fast,%case)
  {
     %last = strAlign((strlen(%str) - 1), l, %str);
     if(%fast==1)
        %max_x=7;
     else
        %max_x=15;
     for(%x=2;%x<=%max_x;%x++)
     {
        for(%y=0;%y<=15;%y++)
        {
           eval("%tmp3=\"\\x"@strcat($HEX[%x],$HEX[%y])@"\";");
           if( ( %str == strcat(%last, "e") ) && (%tmp3 == "+") )
              %tmp3="e";
           else if( ( %str == strcat(%last, "E") ) && (%tmp3 == "+") )
              %tmp3="E";
           if( %str == strcat(%last, %tmp3 ) )
           {
              if( ( %case=="lower" || %case==lower ) && (%tmp3>="A" && %tmp3<="Z") )
                 eval("%tmp3=\"\\x"@strcat(%x+2,%tmp2)@"\";");
              else if( ( %case=="upper" || %case==upper ) && (%tmp3>="a" && %tmp3<="z") )
                 eval("%tmp3=\"\\x"@strcat(%x-2,%tmp2)@"\";");
              return %tmp3;
           }
        }
     }
  }
  ```

  Read from the code, `%n = strtok("red,blue", ",", "myList");` gives 2, with `red` in `$myList0` and `blue` in
  `$myList1`.

  - **Faults to repair in a copy from his file, read from the code:** `strtok()` calls its `abs()`, which has no
    `return`: use the `abs()` of the code above. `ReplaceString(%str, %s, %r)` is right only when `%s` and `%r` have the
    same length, and never ends when `%r` is empty or begins with `%s`. The cutting functions give every `_` back as a
    space, and their last argument, `%case`, does not work. Rock found that `.`, `e`, `-` and `+` "will all match almost
    anything" when texts are compared this way, and puts `#` after both sides (`RocksSubStr()`, `RocksServerAdmin.cs`)
    [C].
  - `%arrayName` is given without `$`: the body builds `"$" @ %array_name @ %t` in `eval` text. The split text
    itself never goes into it, so a line a player typed is safe to split [C, read from the code]. Super Powio's
    `remoteInteract.cs` copies `strtok()` and the functions it needs, all but the `abs()`, and splits its comma lists
    with `strtok("" @ %options, ",", "RI::Options")` [C]. `%start` may be left out (empty is 0); slots above the count
    keep what an earlier, longer split left.
  - Read from its code: it keeps empty pieces (`"a,,b"` gives 3: `a`, ``, `b`) and the spaces around a delimiter; the
    delimiter is one character (the next piece starts one after the match).
  - **They need 1.003 or later:** they call `convertSpaces()`, which retail 1.000 lacks [E]. There it is an unknown
    command, which returns `False` [R, 1.003r and 1.000], so `FindString()` looks for `False` in `False` and answers 0
    for any text, and the cut pieces are letters of `False`.
- Drake's `stringManager.cs` has `pickChar(%string, %k)` and `strAlignR(%count, %string)` (the last characters), from a
  character table, in plain script [C]. His `stringM::explode` and `DUAL::explode`, and Memstar's `String::explode`
  ("doesn't work correctly", Drake), need Memstar (`client-server.md`, section 6) [C].

### Things in a ring

**Count from 1 to `%n` with `%k - 1`** (or from 0 to `%n - 1` with `%k`): with `%k <= %n` from 0 the last one stands on the first.
The body of the loop, after [OF]Pincushion's `objdpcircle()` (`objlib.cs`) [C]; `sin()` and `cos()` are a library's (the
table above):

```
%a = (%k - 1) * (360 / %n);
%x = %midX + %radius * cos(%a);
%y = %midY + %radius * sin(%a);
setPosition(%obj, %x, %y, getTerrainHeight(%x, %y), 90 + %a);     // 90 + %a: it faces the middle
```

To turn a whole base by `%r` degrees, his `xobj()` turns each object's offset from the middle, `%dx * cos(%r) - %dy *
sin(%r)` and `%dx * sin(%r) + %dy * cos(%r)`, and adds `%r` to its heading [C].

### A place behind or ahead of the player

Stock `calcAndDrop()` puts an object 1000 m behind the player and up to 1000 m to either side, by the quarter the
player's heading lies in (`CC2.cs`, `CA4.cs`) [S]. `getPosition(v, r)` is in radians: 0 is north (+y), and it rises to
the left, so `$PI/2` is west.

```
function calcAndDrop(%object)
{
   %offset  = randomInt(-1000, 1000);

   %x    = getPosition($playerId, x);
   %y    = getPosition($playerId, y);
   %rot  = getPosition($playerId, r);

   if(     %rot >=   -($PI/4)    &&      %rot <    ($PI/4)   )
   {
       %y = %y - 1000;
       %x = %x + %offset;
   }
   else
   if(     %rot >=    ($PI/4)    &&      %rot <  3*($PI/4)   )
   {
       %x = %x + 1000;
       %y = %y + %offset;
   }
   else
   if(     %rot >=  3*($PI/4)    ||      %rot < -3*($PI/4)   )
   {
       %y = %y + 1000;
       %x = %x + %offset;
   }
   else
   if(     %rot >= -3*($PI/4)    &&      %rot <   -($PI/4)   )
   {
       %x = %x - 1000;
       %y = %y + %offset;
   }

   setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );
}
```

(Its `dbecho()` line and an unused `%z` are left out.)

- **For a place ahead, swap the signs of the 1000s,** as `CC1.cs` (3500 m), `HE1.cs` (500 m), `CE2.cs` and `HB4.CS`
  (7500 m) do [S].
- **Set `$PI = 3.14;` yourself, as those missions do:** it is a script's variable, not the game's. `HC2.cs` has the
  function and never sets it; an unset `$PI` counts as 0, and then every heading takes the third branch [S, read].
- **Do not copy `dropNearPlayer()`** (`ca3.cs`, `cd3.cs`): it reads the heading of the vehicle it places, not the
  player's, so the side it picks has nothing to do with where the player looks [S, read].

### What the ways cost

**Key what you look up often; keep `eval` and per-entry calls out of long loops.** Every distinct array name ever used
stays in memory until the game exits (about 90 bytes each) [E; R, 1.003r]: reuse slots in a list rather than keying by
ids that keep rising. One job on a roster of 5,000 entries, done 1,000 times, took in whole seconds (1.003r / 1.000)
[R, 1.003r and 1.000]:

| Way | Seconds |
|---|---|
| keyed lookup `$slot[%want]` | 0 / 0 |
| `if` chain to the middle entry | 2 / 2 |
| a plain assignment per entry | 3 / 3 |
| a linked list (`%o = %o.next`, or over array names) | 4 / 4 |
| iteration summing a dot-operator variable | 5 / 4 |
| a function call per entry | 6 / 5 |
| `%x.f()` (`dot_op_f`) | 6 / 6 |
| `eval` per entry | 7 / 7 |

At 500 entries every way took 0-1 s.

## 8. Engine limits and crash causes

Each bullet carries its own tag: [R] and [E] are runs and readings; a [C] bullet alone is a report from server admins,
not run.

- **A format tag in chat text can hang the clients that draw it, not the server.** `<L999>` or `<R999>` at the head of
  a server's `say(0, 0, ...)` text hung the joined client (the line never drawn, the picture frozen, the process still
  there until force-stopped), and the server went on unharmed; `<Y1>`, `<R1>` and `<B0,0:nosuch.bmp>` (no such file)
  printed with the tag gone, and `<S1>` drew only the top pixels of its line [R, retail 1.000 server and client].
  Chat goes through the text formatter on every client; `<L#>`/`<R#>` wider than the line crash it, and a too-wide
  `<B…>` bitmap hangs it [E, 1.004].
  - **The client's censor guards only that client, and its list needs `<l`.** With "Censor Chat Messages" on
    (`$pref::chatCensor = "True"`) the client's censor filters the server's `say()` text too: with `<l` in its
    `$censor::word` list, `<L999>` and `<R999>` were drawn blanked (`%!999>...`) and the client went on; with four
    words (`<r`, `<y`, `<s`, `<b`, no `<l`) `<L999>` still hung it [R, retail 1.000 server and client]. The list in
    Anticrash.zip has `<l` [C].
  - **The M.I.B. "Server Crash Immunity" pack uses that censor, and its list exists in two editions:** one has the four
    words above, the other five, with `<l`. Look for `$censor::word3 = "<l";` in your copy: only a list with `<l` stops
    `<L999>` [C; the words' effect: R, retail 1.000]. `ServerCrash_Immunity2` has the five and then Dynamix's own words
    [C]. It is used with Options, "Censor Chat Messages" on (which, in Dynamix's manual, deletes the listed words "from
    incoming Chat messages") [S, Pilot Guide].
  - **The "R99 crasher"** is the case admins met most, as Rock's Server Admin document tells it: a player with `<R99>`
    anywhere in the name sends a chat line to everyone from the wait room, and the client of every player in the field
    crashes, a non-dedicated host's included; the name can be changed to hold the tag after joining [C]. His package
    kicks such a player: a detector at every join and a monitor that looks at names again every few seconds
    (`RocksServerAdmin.cs`, `RocksTagDetector()`: an angle bracket in a name that is not one of the colour tags
    `<f1>`..`<f8>`) [C].
- `remoteEval` limits (255 characters a string, 30 arguments, 512 bytes in all): `client-server.md` 2; the M.I.B.
  ClientScript's `remoteLongScript()` joins a text sent in two parts [C].
- **`newObject` with the wrong shape file or class ends the server:** a `.dis` in a `StaticShape`, a `.dts` in a
  `StaticInterior`, a vehicle class that does not match the id (`Tank, 1`, a Herc with a Tank's id) [R, 1.003r and
  1.000]. A file that does not exist still returns an object.
  A name that comes from outside is tested with `getPathOf()` first (`commands.md`, section 2).
- **`setPilotId` with an id of 1-15 ended a retail 1.000 server** [R, retail 1.000]; on 1.004 no id of 0-30 ended one
  [R, 1.004]. Ids 1-15 read only the single-player campaign roster, which multiplayer never fills, and give no pilot
  there [E, 1.004]. Which ids to use: SKILL.md 8 (a default pilot, 0 or 16-24, or a block of your own, 28 or more).
- Memory: delete what a script makes, or it stays (`servers-and-lifecycle.md` 3, with the measures).
- **Each `setPilotId()` call leaves about 2.6 KB of server memory behind until the server restarts:** it builds the
  pilot's decision tables anew and does not free the old ones [E, retail 1.000 and 1.004; R, an improved build with
  that code unchanged: 33,132 calls in 4.6 h left 85.8 MB]. So give a vehicle its pilot once, not again on a timer; to
  rename an AI write its block's `name`, which needs no new call (`script-kinds.md` 8).
- **Keep recursion shallow and `eval` text and names well under 4,000 characters** [R, 1.003r and 1.000, the same on
  both]. A script function calling itself returned at depth 200 and ended the server at depth 300 (exit code 0xC00000FD;
  the depth counts from `onMissionLoad`). On 1.004 a depth of 900 ended the server [R, 1.004]; the stack is full before
  about 250 nested calls, sooner with nested statements between them, and functions that call each other count alike [E,
  1.004, an estimate from the code]: stay well under 200. `eval` text holding a 4,080-character string ran and a
  4,096-character one ended the server, as did a variable name of 4,096 characters. A 16,777,216-character string and a
  function of 256 parameters worked [R, 1.003r and 1.000].
- **Keep every quoted text and every `//` comment line of a script file under 4,096 characters:** one that long or
  longer ends the game without a message [R, 1.004, under Wine].
- **Keep an object's name under 256 characters:** a longer one, given to a command that looks an object up, ends the
  game [R, 1.004, under Wine].
- **A syntax error in a long `eval()` or `schedule()` text can crash the game** [E, stock 1.004 source, read; not run].
  The error line names the whole text as its file (`<the text> Line: 1 - SYNTAX ERROR.`), and that line is printed into
  a buffer of 1,024 bytes with no length check: a text of about 950 characters or more that holds a syntax error writes
  past it. A short text with an error only prints, and a long one with no error runs (above) [R, 1.003r and 1.000]; both
  hold with the reading. Keep long generated `eval` texts free of syntax errors, or split them into shorter texts. A
  `schedule` text stays under 768 characters, with or without an error (`SKILL.md` 6).
- **Keep an `echo()` or `dbecho()` line under about 500 characters** and print a long list in several lines. A line of
  1,500 characters ended a dedicated server, one of 1,000 did not [R, 1.004, under Wine]. By the code a console line has
  room for 1,023 characters and the window of a dedicated server for 511; what is longer is written past that space
  [E, 1.004]. Cut a text that may be long first: `strAlign(100, left, %text)`.
- **Do not `kick()` or `ban()` anybody directly inside `player::onRemove`** [E, 1.004; not run]. None of the 356
  definitions of it in the corpus does.
  - **The leaving player:** the server calls `player::onRemove` before it has finished with him. A kick or ban of that
    same player from inside it leaves the server's own code using a connection that is no longer there, which can crash
    it.
  - **Another player:** the server is still working on its list of players, and can then remove the wrong player's
    vehicle and record. Kick him a moment later: `schedule("kick(" @ %other @ ");", 1);`.
- **On a joined client, a `MissionGroup` path can freeze the game:** a joined client has no `MissionGroup`
  (`isObject("MissionGroup")` reads `False`), and `getObjectId("MissionGroup\\world\\terrain")` froze the client, with
  no result and no later frame, until the server dropped the player at its timeout [R, retail 1.000 client and
  server]. Not run: other paths, other commands given a path that is not there, other builds. The commands that look
  only in the server's world, read in 1.004's code: `client-server.md` 1.
- **A map with no terrain object, or with a building or shape whose texture is missing, ends the game of a player on
  OpenGL,** with no message: `script-kinds.md` 9, "How far a player sees".
- **A copied game folder crashes 4 to 7 minutes after the start** (240 to 419 s), a client or a server [E, the code of
  retail 1.000, 1.003 and 1.004; R, 1.004]. Stock `console.cs` calls `regOk("/HKEY_LOCAL_MACHINE/Software/Dynamix/Starsiege",
  "PATH");`, which, when the registry entry an install writes is missing, still returns `"true"`, changes the second
  character of `$Version` to a full stop (`V.001.004r` on 1.004, in place of `V 001.004r`) and leaves the game to
  crash at that time [E]. Stock 1.004's `console.cs`, in `scripts.vol` as installed, calls `regOk` live [S].
  - **A script must not call `regOk` to read the registry.** `regOk(path, tag)` and `regEqual(path, tag, value)`
    read the registry path and value name the script gives [E, stock 1.004 source]; `regOk` is the call that plants the crash
    above, `regEqual` plants nothing [E]. Stock uses each once: `regOk` in `console.cs`, `regEqual(...,
    "InstallType", "OEM")` in `gui.strings.cs` [S].
  - The community's "5-Min & Portable Crash Fix" comments the line out (the SSP distribution's `console.cs`: `//
    regOk(...)` under `// "5-Min" & Portable Crash Fix`) [C], which removes both effects [E]. A test that crashes in a
    fresh copy after more than 4 minutes: read `$Version` first.
  - On 64-bit Windows the 32-bit game reads that key under `HKEY_LOCAL_MACHINE\SOFTWARE\WOW6432Node\Dynamix\Starsiege`;
    a `PATH` value set there should stop the crash without editing `console.cs` [E, not run]. Commenting the call out
    is the way that was run.
- **`order()` can end a server after a held AI's target was deleted** (stock 1.004) [E, 1.004 code and a crash dump].
  An AI vehicle held with `HoldPosition` (as a script holds forming squads until it sends them out) can switch the
  target it tracks and lose the engine's notice that the earlier target was deleted. When that enemy is deleted, the
  AI's task keeps a reference to it, and the next order that changes the task's target ends the server. Seen on a
  server with 200 AI, inside `order(%group, formation, ...)` called from `vehicle::onNewLeader` (a new squad leader
  made while many AI fight and die). Any script that holds AI and then orders them in a large battle can meet it. No
  script can put it right, only make it rarer: let squads gather where no enemy is near, and keep the time on
  `HoldPosition` short [E, 1.004; not run].
- **A player's Flyer** (Banshee) can end the server at its first drop, or be placed too high: `flyerColl` sets no
  collision radius [E, retail 1.000 and 1.004, a crash dump]; no script can set it (`script-kinds.md`, the Flyer run;
  the data skill, `flyerColl`).
- **Never place anything at a position worked out with a division by zero.** The result is `+INF` [R, 1.004], and an
  object beyond every limit of the world ends the server [E, 1.004; not run with `setPosition()`]. Test the divisor
  first: `if (%d != 0)`.
- **In team play do not leave a player neutral:** give his vehicle one of the four teams again before he goes back to
  the wait room. Its team box has no entry for a neutral player, and by the code his own game ends there; the others
  play on [E, 1.004; not run]. Community deathmatch maps do make players' vehicles neutral (Com. Sentinal's
  `DM_PIPE.cs`) [C].
- **A player's vehicle in a `dropPod()`: one warning, two maps against it.** Com. Sentinal's Scripting Tutorial
  (chapter 6): "I highly recommend that you only use AI's with this command. Using a player's vehicle has a tendency to
  crash the game." He names no map, version or case [C]. Velax's `S&S Dark Night of the Soul.cs` (Terran
  vehicles) and `S&S Check Your Seals.cs` (Cybrid ones) do it from `vehicle::onAdd()` at every drop-in, behind a
  `fadeEvent(%player, in, 20, 3, 3, 3 );`, and a player, Timeless, tells of two such drops in a row on a public server,
  with no crash of the game [C]. The server side moves the vehicle with a transform event on landing and showed no
  fault [E, 1.004]. Not run: a player's vehicle.
- A `getNextObject` walk over a group that never ended and hung a server: `commands.md`, the `getNextObject` row.
- **A server that is not to be listed sets `$Server::HostPublicGame` and `$ServerHeartBeat` false.** A stock 1.004
  server whose file leaves both unset (both true by default) stops for about 31 s every 2 minutes (seen at 2:00 and
  4:00), and joined clients freeze [R, 1.004]: the heartbeat looks up the master servers on the main thread [E, 1.004]
  (`servers-and-lifecycle.md` 7).
- Long `if`/`else` chains slowed busy servers; variables do not limit a script: section 9, "The plain way".
- `ban` does not survive a server restart (`commands.md` 9, with what holds longer).

## 9. The scoreboard by game type: what goes in the columns

How a column works (a function's name stored as text, called for each row): the basics card, "Scoreboard". Here: what
the maps of each game type put in the columns.

Counts are distinct files of the corpus; 282 files call `serverInitScoreBoard()`, 281 of them inside
`initScoreBoard()` [S, C]. `getKills` is named by 223 files, and 45 files define a `getKills()` of their own
(stock `WAR_Martian_Standoff.cs` returns `%player.numKills`; `ovcStdlib.cs`), which then answers for every caller, the
library's `getPlayerScore()` included [S, C]. Followed through the trees of the 215 map files that set columns, their
2,564 column settings name a function of the map's own file (1,145), a function of a library in its tree (212: the
stock libraries and the community's `NASHERCstdLib.cs`, `OVStdLib.cs`, `KOTHstdLib.cs`, `Harvest_StdLib.cs`,
`CnHStdLib.cs` ...), or a command no script in the tree defines (1,146: `getKills`, `getDeaths`, `getSquad`, `getTeam`,
`getPing`, `getTeamKills`, `getTeamDeaths`, `getTeamAvgPing`) [S, C]. 61 settings name a function outside the tree: the 60
race maps that carry the race code in the map itself exec only `multiplayerStdLib.cs` and name `getTeamScore` (defined
in `DMstdLib.cs` and `CTFstdLib.cs`) for the team table, and `Starsiege_Hockey.cs` names `getPlayerScore` the same way
[C]. Such a column answers only if an earlier map's library left the function defined (functions survive a mission
change: `servers-and-lifecycle.md` 1; a map's `getKills()` stayed in effect for every later map [R, 1.004 and
1.000]); the team table is asked only on a server made in team play (the engine reads `$server::TeamPlay` once, when
the server is made [E]; the basics card, "Scoreboard"). Not run: what a cell shows when its function is defined
nowhere. The other 116 race maps exec
`DMstdLib.cs` and `NASHERCstdLib.cs`. No column in the corpus names a function with `::`. A command that wants a vehicle ID
(`getVehicleName()`, `getTargetId()`, `isShutdown()`) needs a one-line function that turns the player number into the
vehicle ID first. Every row is seen by every player.

**Where the value is kept** (one of five places; every family below uses one or more):
- the kill and death counts the stock libraries read: `getKills(%player)`, `getDeaths(%player)`, `getTeamKills(%team)`,
  `getTeamDeaths(%team)` [S]; in 45 map files `getKills()` is the map's own function (the four parts below);
- a dot-operator variable on the player number, set in the handlers and returned as it is: `%player.credits`,
  `%player.status`. One never set reads empty, so the stock functions return 0 then: `if (%flags == "") return 0;` [S];
- a `dataStore()` key on the player, read back with `dataRetrieve(%player, "touchDowns")` [S, Football; C, KOTH];
- a `$global` per team, for the team table: `$BUILDINGS_TO_DESTROY - $yellowBuildingsDestroyed` [S, WAR];
- a sum worked out at each ask: `getKills(%player) + %player.extraKills` [C].

**How a map counts kills its own way** [S, stock `WAR_Martian_Standoff.cs`; C, 43 more map files with the same
four parts]. All four are in the map script, and together they are what its Kills column shows:
1. The count is a dot-operator variable on the player, set to 0 for every player at the start: stock's
   `initGlobalVars()` loops over the players with `%player.numKills = 0;` (40 files; 4 do it in `player::onAdd`).
2. The map's own `vehicle::onDestroyed(%this, %destroyer)` decides what a kill is and adds one (all 44 files). Stock
   counts it when the teams differ and the destroyer is a player (40 files use this condition):
   `if (getTeam(%destroyer) != getTeam(%this)) { %player = playerManager::vehicleIdToPlayerNum(%destroyer); if (%player != 0) %player.numKills++; }`
3. `function getKills(%player)` returns the count, `"0"` while it is empty: `if (%player.numKills != "") return %player.numKills; return "0";`
4. `initScoreBoard()` names the function for the column: `$ScoreBoard::PlayerColumnFunction2 = "getKills";`

So what a map's Kills column counts is read in its `vehicle::onDestroyed`: stock WAR's counts a kill of the other
team's AI too (it never asks whether the destroyed vehicle was a player's). Its team test passes nothing in plain
deathmatch, where every player is Red. A kill of an AI by a player is `vehicleIdToPlayerNum(%destroyed) == 0` with the
destroyer's number not 0 and `%destroyed != %destroyer`: Gen. Raven's C&D maps make both conversions and test
`%player2 == 0` (below) [C]; a player's wreck still gives the player's number (`handlers.md`).

**Redefine `getKills()`, or name a function of the map's own?** Both are in the corpus. A map's `getKills()` replaces
the engine's command for every map loaded after it on that server, until the server is restarted [R, 1.004 and 1.000]
(`fixing-scripts.md` 2); a column that names a function of the map's own (Gen. Raven's `getAllKills`) leaves the
command as it was [C]. Stock `getPlayerScore()` calls `getKills()` by name (`DMstdLib.cs`) [S], so the Score column
follows a redefined `getKills()`, and follows a function of the map's own only if the map defines `getPlayerScore()`
again on it, as Gen. Raven's maps do (below).

### Keeping vehicles in slot arrays

**The plain way: slots filled at the spawn, the count raised in `vehicle::onDestroyed()`.** Keep each vehicle in an
array slot when it is made and raise the count where the kill happens, on the player's dot-operator variable; no
helper function is needed between the two. A mod of the stock WAR map (`mkswar2.cs`, by mkhcybrids) does it so:
`initArrays(%count)` sets `$redTeam[0] = %count;` and fills slots 1 to `%count`, `$redTeam[%i] = %newVeh;
%newVeh.index = %i;` (the same for `$yellowTeam`); `vehicle::onDestroyed(%this, %destroyer)` loops over the slots,
`if($redTeam[%i] == %this)`, puts a new vehicle into the slot it frees, and raises the kill with stock WAR's test,
`%player = playerManager::vehicleIdToPlayerNum(%destroyer); if(%player != 0) %player.numKills++;`; its `getKills()`
only returns `%player.numKills` for the board [C]. Two things to change when copying it: its loop is `for( %i = 0; %i
< $redTeam[0] ; %i++ )`, which tests slot 0 (the count) and never the last slot, where `for (%i = 1; %i <= $redTeam[0];
%i++)` matches the fill; and it fills the slot with `cloneVehicle(%destroyer)`, a copy of the killer's vehicle, then
`setTeam(%newVeh, "Red Team")`: to replace like with like, clone `%this` [C]. The slots are a bounded set (1 to
`%count`), so the array's names do not grow while the server runs (SKILL.md 1.3).

**Loop over the slots rather than write an `if`/`else` per vehicle.** Variables do not limit a script; long
`if`/`else` chains slowed busy servers, and a `for` over the slots did not: one loop goes over every vehicle, where the
chain grows with each one. In `mkswar2.cs` the loop in `vehicle::onDestroyed()` also refills a slot it finds empty,
`if(!$redTeam[%i])` [C]. At a light load (24 AI, about 60 checks a second) the two forms showed no difference [R,
retail 1.000 server, 1.003r client]; not run: more vehicles, more conditions in a branch, more frequent checks. The
same slots carry a timed loop over a server's AI (shield focus, tracking and SCAP posted to each): a `for` over them
ran about ten times as fast as a linked list of the AI, so more AI kept up (`starsiege-ai-pilots`, section 8; its
`references/cases.md`, section 7).

### Credits, resets and team columns

**Credits for kills, with or without teams** [C, Gen. Raven's Command & Destroy maps, 28 files]. Their
`vehicle::onDestroyed(%destroyed, %destroyer)` turns both vehicles into player numbers first,
`%player = playerManager::vehicleIdToPlayerNum(%destroyer); %player2 = playerManager::vehicleIdToPlayerNum(%destroyed);`
(0 is an AI vehicle: `if (%player2 == 0)`), and pays the player who destroyed someone else's vehicle:
`if ((%player != 0) && (%destroyed != %destroyer)) { ... %player.credits += 5; }` (6 or 8 by `getVehicleName(%destroyed)`;
nothing for the player's own AI, `%destroyed.owner == %player`). A kill by a player's own AI or turret is counted to
its owner, `%owner = %destroyer.owner; %owner.extraKills++;`; the later version (v2.0, 18 of the maps) does so only if
`getTeam(%destroyer)!=getTeam(%destroyed)`, which it tests in deathmatch too. `player::onAdd` sets
`%player.credits = $initCredits;` and `%player.extraKills = 0;`. The board names `getCredits`
(`return %player.credits;`) and `getAllKills` (`return(getKills(%player) + %player.extraKills);`), and the maps define
`getPlayerScore()` again on `getAllKills()`. A function that only returns a fixed
value (`function getKills(%player) { return 99999; }`) shows that value in every row and counts nothing: parts 1 and 2
are the counting. The other forms in the corpus: `%player.kills` (`DM_SS_Bowling.cs`), a `$global` (`Goad_Beatdown.cs`) [C].

At each map load stock `loadMission()` calls `serverResetScores()` before `initScoreBoard()` (`stdlib.cs`) [S], which
zeroes those counts [R, 1.000]; a dot-operator variable on a player number stays while the player is on the
server [C], so a map that counts per map sets its own back to 0 in `onMissionLoad()`, looping over the players.
A player who joins after the load needs no reset: a new player ID, or one that left and joined again, starts with
nothing stored [R, 1.003r] (`dot-operator-variables.md`), and a column function that returns `"0"` for an empty count
(part 3 above) shows 0 for him.

**A count in a row** (a streak): no script of the corpus counts a player's kills in a row. Orogogus and Merlin's
`WhackAGoad.cs` and `WhackAApoc.cs` count the boxes of AI a player clears in one vehicle: `%player.streak = 0;` in
`vehicle::onAdd()`, so at each new vehicle, and `%player.streak++;` in `vehicle::onDestroyed()` when the last AI of that
box falls [C]. The place of the reset decides about a kill credited to a player who is already dead: with the reset in
`vehicle::onAdd()` it is wiped at the player's next drop; with the reset at the player's death, in `vehicle::onDestroyed()`, it
counts toward the next run (read from the order of the calls, not run).

A column name with `::` (`ownBoard::getCredits`) is in no map of the corpus and not run yet: a plain name is the safe one.

A team column's function gets the team's bit (Yellow 1, Blue 2, Red 4, Purple 8): stock turns it into the team's name
with `getTeamNameFromTeamId(%team)` and compares with `*IDSTR_TEAM_YELLOW`, and its `getNumberOfPlayersOnTeam()`
compares that name with `getTeam(%player)`, `if(%team == %name)` (`multiplayerStdLib.cs`), so the two give the same
text for one team [S]; Harvest compares the bits as text,
`if (%a == "2")` [C]. A cell may hold text as well as numbers.

### The columns by game type

| Game type, in its maps' own words where they give them (who) | Player columns | Team columns | What the map's own functions return |
|---|---|---|---|
| Deathmatch, stock `DMstdLib.cs` [S] | (Team), Squad, Score, Kills, Deaths | Score, Players, Kills, Deaths | `getPlayerScore()`: kills times `$killPoints` less deaths times `$deathPoints` |
| Capture the flag, stock `CTFstdLib.cs` [S] | Team, Score, Flags, Carriers killed, Other kills, Deaths | Score, Players, Flags | `%a.flagsCollected`, `%a.carriersKilled`, `%a.genericKills` (0 when empty); team flags `dataRetrieve(0, <colour> @ "FlagsCollected")` |
| War, stock `WAR_Martian_Standoff.cs` [S]; copied in about 20 community WAR maps [C] | `getTeam2` (the team as a tag's text), Kills, Buildings destroyed | Structures left, Kills | `%player.buildingsDestroyed` (or "0"); `$BUILDINGS_TO_DESTROY` less the team's `$...BuildingsDestroyed` |
| Football, stock `Starsiege_Football.cs` (Brother Youth in Asia, NHMK) [S] | Team, Ball, Points, Carrier kills, Fumble take-ups, Touchdowns, Fumbles | Score | `getBall()`: `"I have it!!!"` for the carrier, `"-"` for the others; `dataRetrieve(%playerNum, "touchDowns")` |
| "MIB Multiplayer Campaign" (Com. Sentinal; prefixes `DED_`, `H_`, `C_`: `New_Technology.cs`; `getPlayerStatus` in 72 files) [C] | Squad, Status, Kills, Vehicle | Score, Active players, Kills | `%player.status`, `%player.vehicle`; the team's Active players is one `$global` in every row |
| "NASHERC Racing", `RACE_` (176 files: 116 on `NASHERCstdLib.cs`, 60 with the code in the map) [C] | Squad, Score, Laps led, Fastest lap, Standings, Kills, Deaths, Vehicle | stock four | `%player.lapsled`, `%player.fastestlap`, `%player.vehtype`; Standings sums `getKills()` and five dot-operator variables |
| "Command & Destroy", `C&D_` (Gen. Raven; 28 files, each with its own `initScoreBoard()`; in `C&D Into The Light.cs` a syntax error above it loses the board's functions) [C] | 18 later files: Squad, Credits, Score, Kills, Deaths, AI count; 10 earlier files: Squad, Credits, Kills, Deaths (below the table) | Score, Players, Kills, Deaths | `%player.credits`, `%Player.aicount`; Kills `getKills(%player) + %player.extraKills` (what `getKills()` gives plus the script's own count of kills by the player's turrets, mines and AI) |
| "Occupation", `OCC_` (Chupie Doll & Youth in Asia; each map has its own `initScoreBoard()`) [C] | with team play Team, Squad, Score, Kills, Deaths, Occ. Kills, Occ. Points; else Squad, Score, Kills, Deaths | Score, Players, Kills, Deaths, Turret Kills, Occ. Kills | `%a.occKills`, `%a.occPoints` (raised in `vehicle::onDestroyed()` and `Fortify::trigger::OnContact()`); Score `getPlayerScore()` weighs `getAdjKills()` (`getKills(%a) - %a.occKills`), deaths, occ. kills and points; team Kills `getAdjTeamKills()`: `getTeamKills(%team) - $redoccKills` (Red and Blue, else 0) |
| "King of the Hill", `KOTH_` (`KOTHstdLib.cs`, RedPhoenix) [C] | Squad, Score, King kills, Executions, Crowns, Is King, Kills, Deaths | Score, Players, Executions, King Kills, Kills, Deaths, Crowns | every player value is a `dataStore()` key, its kills and deaths too: `dataRetrieve(%playerNum, "crowned")`, `"kills"`, `"deaths"`; each team value a `$global` per colour (`$redKills`, `$redCrowns`, raised in the library's `vehicle::onDestroyed()` and the map's `KingMe::trigger::onEnter()`); Score weighs each count with its own `$global` |
| Harvest, `Harv_` (`Harvest_StdLib.cs`, ][)ull; a library that loads no stock library) [C] | Team, Squad, Ore, Kills, Deaths | Ore, Players, Kills, Deaths, Nuke status | `%vehicle.oreCarried` of the player's vehicle (0 without one); per team an array on the team's name, `$Unallocated[*IDSTR_TEAM_BLUE]`, `$Kills[%team]++` in its `vehicle::onDestroyed()`; `"---"` for Yellow and Purple, `"No silo"` |
| "Multi-team Campaign", `MTC_` (`multiCampaignStdlib.cs`) [C] | Squad, Team, Status, Kills, Vehicle (two more, Combat value and a gun count, are commented out) | Objective 1-4 | Status `checkIfPlayerDead()`: `"ALIVE"`, `"NOT ON"`, `"DEAD"` from `playerManager::playerNumToVehicleId()` and `isGroupDestroyed()`; Vehicle `getVehicleName()` or `"NONE"`; each objective's `"COMPLETED"`, `"ACTIVE"`, `"FAILED"` from a dot-operator variable on a named object, `YellowObjective1.status` |
| "Starsiege: Who Wants To Be A Millionaire" (`SS_Millionaire.cs`, Com. Sentinal) [C] | Squad, Money, Winnings, Lifelines, ... | none | `"$" @ (%player.winnings + %player.money)` |

The same layout is chosen by `$server::TeamPlay` in the race maps (two column sets); `SS_Mega_Arena.cs` (Gen. Powio)
builds its board in `onMissionLoad()` and clears the team table with `deleteVariables("$Scoreboard::Team*")` [C].
No column function in the corpus returns a format tag (`<f2>`) or a `\n` [C]. AI vehicles have no row; scripts show
them as a count in a player's column (`getAIcount`, C&D) or in a team's row (`tdm_ai_2_die_4.cs`, the Purple row
returns `$aiKills`) [C].

The two layouts of the C&D_ maps, with team play: the 18 later files have Team, Credits, Score, Kills, Deaths, AI
count, Squad; the 10 earlier ones Team, Squad, Credits, Kills, Deaths. Each of the 10 has a later file of the same name
(`C&D_Moonstrike.cs`, `C&D_Avalanche.cs` ...): read the file before numbering a new column [C].

## 10. Shapes a map makes: a group of its own, cleared at mission end [C]

A StaticShape or StaticInterior made by `newObject` stays on the server like a script-made vehicle: mike the goad's
Europa rocks "appear on every map for the life of the server" until he put them in a group and deleted it in
`onMissionEnd()` (tJY forum thread "newObject observations", 2000) [C]. The rule it rests on: `servers-and-lifecycle.md` 3.

- **A group the `.mis` holds.** mike the goad's form: an empty SimGroup `rocks` placed under MissionGroup in the
  mission editor, then in the script

  ```
  %rock = newObject(xeuroparock21, StaticShape, "xeuroparock02.dts");
  addToSet("MissionGroup\\rocks", %rock);
  ```

  and `deleteObject("MissionGroup\\rocks");` in `onMissionEnd()`: the rocks went with their group, and the group
  came back, empty, with the next load of the `.mis`. Without it in the `.mis` the `addToSet` fails ("MissionGroup\rocks does not exist", Dull WR in the same thread) [C].
- **A group the script makes.** [OF] Pincushion's form, in `MapVote.cs` (`MVStart()`) and `DM_MonteCarlo.cs`
  (`MakeBase()`): `%mid = newObject("Map", SimShapeGroup); addToSet(getObjectId("MissionGroup"), %mid);`, then each
  new object `addToSet(%mid, %id)`. Inside MissionGroup the group goes with it at the mission change [C]; a `$global`
  that held its id then names a deleted object, or another object given that id (`schedule-and-eval.md`).
- **A path in the group's name, with no `addToSet`:** `DM_MonteCarlo.cs` makes its city as
  `newObject("MissionGroup/City", SimShapeGroup)` and deletes it nowhere at mission end; Pincushion wrote in the thread
  that he did not remember which form had worked. Whether the path puts the group in MissionGroup has not been run;
  the form with `addToSet` is the one to copy.
- **The mission editor saves what a script made** while the editor is open, with the mission ([OF] Pincushion, the
  same thread) [C]: `DM_MonteCarlo.cs` has a switch for it, `$MCEdit = 0; // Set to 1 to disable building creation
  for edit`. A map that builds objects in `onMissionStart()` is edited with that switch on, or its objects end up in
  the `.mis`.
- **How high to place one:** at `getTerrainHeight(%x, %y)` itself. Stock `DM_City_on_the_Edge.mis` stands all its 15
  StaticShapes (buildings, water towers, zen generators) at z 100, the height of its flat ground [S], so their origin
  is at the base (two buildings on City read the same in a run of an improved build, not stock: `commands.md`, the
  `setPosition` row). Not known: whether every shape's is.

## 11. An AI wingman for each player, ordered from key binds [C]

Orogogus's multiplayer script in the tJY forum thread "Notes on AI profiles" (2000), read whole; in no `.cs` file of
the corpus. Its parts:

- **The wingman.** `vehicle::onAdd(%vehicleId)` returns at once when `playerManager::vehicleIdToPlayerNum(%vehicleId)`
  is 0 (an AI's vehicle, the wingman's own included), else `schedule("addWingman(" @ %vehicleId @ ");", 5);`.
  `addWingman()`: `%herc = cloneVehicle(%vehicleId);` (the player's own vehicle, loadout and all: `commands.md`),
  `addToSet("missionGroup", %herc); setPilotId(%herc, 28); redrop(%herc); setHercOwner(%herc, %vehicleId);
  order(%herc, guard, %vehicleId);`, and the two kept in dot-operator variables on each other: `%vehicleId.wingman =
  %herc;`, `%herc.leader = %vehicleId;`.
- **The orders, server side**, one `remote` function each, which a client reaches with `remoteEval(2048, Name)`
  (`client-server.md` 2): `remoteAttackOrder(%playerId)` takes the player's vehicle
  (`playerManager::PlayerNumToVehicleId(%playerId)`), its `.wingman`, and `order(%wingman, Attack,
  getCurrentTargetID(%vehicle));`; `remoteGuardOrder` gives `Guard` on the player's vehicle again;
  `remoteHoldfireOrder`, `remoteHoldpositionOrder` and `remoteCloakOrder` toggle `HoldFire`, `HoldPosition` and
  `cloak` between `true` and `false`, the state kept as `%wingman.holdFire` and so on. Before a cloak order a scan of
  the wingman's components (`getComponentCount`, `getComponentId`, his own table of names by id) sets
  `%herc.hasCloak` for a "Cuttlefish Cloak" or "Chameleon Cloak" (without one a `Cloak` order does nothing: the skill
  `starsiege-ai-pilots`, section 4). In the campaign the player's squadmates cloak when the player does; whether an
  owned wingman does it by itself: the skill `starsiege-ai-pilots`, section 4.
- **The client's key binds**, in the player's own key map: `bindCommand(keyboard0, break, control, "a", TO,
  "remoteEval(2048, AttackOrder);", None);` and one line for each of the other four. mike the goad's answer in the
  thread is the drawback: every player must add the lines to their own key map before joining.
- **The reply.** `acknowledge(%wingman)`, scheduled 1 s after each order, says the pilot's line to the leader:
  `%wingmanName = getHudName(%wingman); %msg = %wingmanName.CR1; say(%player, 0, %wingmanName @ ": " @ %msg);`,
  with eight `Pilot` blocks (ids 28-35) whose bare name is their `name` (`Pilot Spirit`, `name = "Spirit";`) and whose
  `CR1` holds the reply text. Why that works: `script-kinds.md` 8 (a Pilot block's fields).
- **His second script** ("Mecha-" clones): one block, `Pilot JSmith` (id 28), for every player's wingman, and
  `Jsmith.name = "Mecha-" @ getHudName(%vehicleId);` written before each `setPilotId(%herc, 28)`; the clone placed by
  `setPosition(%herc, (%x - 20), %y, getTerrainHeight(%x, %y))`. `vehicle::onDestroyed` deletes the wingman when a
  player's vehicle is destroyed (`deleteObject(%destroyed.wingman)`) and makes a new one 5 s after a wingman is
  (`schedule("addWingman(" @ %destroyed.wingleader @ ");", 5);`). A written `name` shows at once on every vehicle on
  that pilot (`script-kinds.md` 8), so with two players both clones carry the name written last; a block for each
  player slot gives each its own (a reading from that rule; not in the script, not run).

Copy with care: both scripts replace `vehicle::onAdd()` and `vehicle::onDestroyed()` whole (the second keeps the death
message, not `multiplayerStdLib.cs`'s team-kill check): copy the chain's definition first (section 5). Pilot ids: SKILL.md 8 (a
default pilot, 0 or 16-24, or a block of your own, 28 or more).

**Several AI for each player: give him a group** [C, Gen. Raven's C&D maps; `DOV` by ^TFW^ Wilzuun and [eC] Drake]. In
`player::onAdd(%player)`, and again for every player at each map start, because MissionGroup is emptied:

```
%player.group = newObject("group" @ %player, simGroup);
addToSet("MissionGroup", %player.group);
```

Put each of his AI into it. One `order(%player.group, attack, %target);` then reaches them all, and
`deleteObject(%player.group);` in `player::onRemove(%player)` clears them.

## 12. A new target for every AI whose target was destroyed [C]

The rule: `vehicle::onMessage()` tells each vehicle whose target died, whoever destroyed it (`handlers.md`, "What
`vehicle::onMessage` is told"). Dolf Kooz's MP Campaigns maps (`Boot Camp.cs` and 59 more; his library
`multiCampaignStdlib.cs`) retarget on it with two functions, quoted whole:

```
function pickPlayer ()
{

// 100 so we can be assured of getting a live player
   for (%p = 0; %p < 100; %p++)			//Loops until the end or until player is found
     {
      %player = playerManager::getPlayerNum( randomInt( 0, playerManager::getPlayerCount() - 1 ) );

      %playerVeh = playerManager::playerNumToVehicleId( %player);

      if (( %playerVeh != "" ) &&
          (isGroupDestroyed (%playerVeh) == false))
       {
         return %playerVeh;
       }
     }
  return 0;

}

function vehicle::onMessage (%this, %message, %_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9)
{

// have the enemy pick a new target
// attacker can run into buildings
  %who1 = playerManager::vehicleIdToPlayerNum (%this);
  if ( %who1 != 0 ) return;

   %target = pickPlayer ();

   order (%this, attack, %target);
}
```

Read with care: his handler does not test `%message`, so any message to an AI vehicle picks a new target (his maps
have no artillery); the handlers that do test it write `if(%message == "TargetDestroyed")` (Orogogus's `Overrun.cs`,
`OVStdLib.cs`, stock `CC3.cs`). The player test comes first because a player's vehicle is told too. With no live
player `pickPlayer()` returns 0 and the order is `order(%this, attack, 0);`: other scripts give that order on purpose
(Gen. Raven's C&D maps on a player's turret group, `S&S Ares and Hades.cs` on `"MissionGroup/Turrets"`, Dynamix's Nov
1998 beta `HA4.cs` on its artillery) [C; S, beta]. `order(%this, attack, 0)` clears the target; what the AI then
does: `starsiege-ai-pilots`, section 4.

**The nearest foe instead of a random player** [C, Orogogus, `ODM_City_on_the_Edge.cs`]. His handler tests the
message and skips players' vehicles, which his set-up marks `%vehicle.state = "human";`. His `findNearestFoe()` loops
over the other team's slots, keeps the one with the smallest `getDistance()`, and returns 0 when every slot is empty
(so the order is again `order(%this, attack, 0)`). Quoted, the Red branch left out:

```
function vehicle::OnMessage(%this, %message, %a, %b, %c, %d, %e, %f, %g, %h, %i)
{ 
  if(%this.state == "human") return;
  if(%message == "TargetDestroyed")
  {
     %newTarg = findNearestFoe(%this);
     %targName = getHudName(%newTarg);
     order(%this, attack, %newTarg);
  }
}

function findNearestFoe(%herc)
{
  %color = getTeam(%herc);

  if(%color == *IDSTR_TEAM_BLUE)
  {

    %chosenOne = 0;
    %nearest = 9999;

    for(%i=0; %i<$maxReds; %i++)
    {
      if($redTeam[%i] != 0)
      {
        %nearby = getDistance(%herc, $redTeam[%i]);
        if(%nearby < %nearest)
        {
          %nearest = %nearby;
          %chosenOne = $redTeam[%i];
        }
      }
    }
    return %chosenOne;
  }
  // ... (the same for a Red %herc, over $blueTeam[] and $maxBlues)
}
```

The slots are filled when each vehicle is made and set to 0 when it is destroyed (his `addTeamArray()` and
`removeTeamArray()`); the slot form is section 9, "The plain way". His `Overrun.cs` keeps a `findNearestFoe()` of
another form, over `$target[%i]` with `%a.state == "alive"`, which returns the slot number `%i`, not the vehicle
[C].

**A boss that turns on whoever shoots him, at most once in 2 seconds** [S, beta; not run]: in your copy of the chain's
`vehicle::onAttacked(%this, %attacker)` (the library's team-kill check stays in it), the form of Dynamix's December 1998
`HE3.cs`, with `$boss` the path of the boss's vehicle:

```
if (%this == getObjectId($boss) && $boss.hasTarget != true)
{
   $boss.hasTarget = true;
   schedule("$boss.hasTarget = false;", 2);
   order($boss, Attack, %attacker);
}
```

**One of a group, with the order given a second later** [S]: stock `CC3.cs`, `%newTarget = Pick( PlayerSquad );` then
`schedule( %orderTxt, 1 );`. The delay is not needed: an order given inside the handler is taken at once [R, retail
1.000] (`handlers.md`, "What `vehicle::onMessage` is told"). A map that defines `vehicle::onMessage()` replaces only
stock `missionStdLib.cs`'s empty one (`stock-callbacks.md`).

## 13. A vehicle that does not die: a heal in `vehicle::onAttacked()` [S, C]

No command of the command list makes a vehicle invincible (the mission editor's "Indestructible:" box is a static
shape's, `IDITG_SSP_INDESTRUCTIBLE` in `commoneditor.strings.cs`). The scripts heal it each time it is hit: `vehicle::onAttacked()`
runs once for each projectile that hits (`handlers.md`), and the handler gives the vehicle back what it lost. Dynamix
keeps Caanon alive in stock `campaign\Human\HE3.cs` (its taunts above left out; `$caanon = "MissionGroup/caanon";`):

```
function vehicle::onAttacked(%this, %attacker)
{
   // ... (the mission's other lines)
   if( %this == getObjectId( $caanon ) )
   {
      // Caanon is indestructible in this mission
      healObject( getObjectId( $caanon ), 5000 );
   }
}
```

The community does the same with a mark on the vehicle or the player:
- Gen. Raven [M.I.B.]'s C&D maps (`C&D Antipode.cs` and 17 more), spawn protection for 10 s: `vehicle::onadd()`
  sets `%player.invincible = true;` and `schedule("resetInvincible("@%player@");",10);`, `resetInvincible(%player)`
  sets it back to false and plays a sound; `vehicle::onattacked(%attacked, %attacker)` begins
  `%p = playermanager::vehicleIdToPlayerNum(%attacked); if(%p.invincible==true) { healObject(%attacked,99999); }`.
  The mark is on the player number, set again at each new vehicle; a mark on the vehicle id (`%vehicleId.mark`) is
  the other choice, and a new vehicle starts without it. With the mark on the player, an earlier life's scheduled
  reset clears a newer life's mark early when the player dies and drops again within the 10 s (a reading of the
  form). His `C&D Revision.txt` (v2.0, 2002): "Fixed Anti-spawnkill (Total invincibility instead of 4 heals per second)": the
  heal on each hit replaced a timed heal. His mines skip a player so marked (`trigger::onContact()`).
- / {HM} Sabre -^-'s single-player story mission `SP_Dragonfly.cs`: `if((%this == $ship)&&($ship.invincible == true)) { healobject($ship, 200); }`.
- The `RACE_` maps (55 files): `if($racing==false) { healObject(%attacked, 10000); ... }`, with a `say()` to the
  attacker, until `startRace()` sets `$racing`.
- Slade & Filthy Clyde's maps heal their drop ship (`$hercD`) two or three times per hit.

The other way round, D.I Juice's fair-play duel script (`DUELS_2.cs` and its copies, also in *~Milliardo~*'s
`DM_Dueling_Haven.cs`): two players pair by scanning each other (`vehicle::onScan()` sets `%scanner.ziel` and
`%scanned.ziel`), and `vehicle::onAttacked()` destroys a player who hits anyone but his pair:
`healObject(%attacker,-50000);` with a `say()` to all.

Read with care: a map that defines `vehicle::onAttacked()` replaces the one on its chain (stock `multiplayerStdLib.cs`'s
team-hitting penalty: `stock-callbacks.md`; it is off unless the map or server sets `$enableTeamHittingPenalty = true;`,
`script-kinds.md` 10); the maps above replace it whole, by choice. To keep the penalty, copy the
chain's function and append the heal (SKILL.md 2.2, the steps for a callback a library defines). `healObject(v, 50000)` or more puts every part
back at once; a smaller heal goes to the Head's armor first (`commands.md`). **The heal is in place before the hit's
damage** (`handlers.md`, `vehicle::onAttacked`): a vehicle at 9% armor healed with `healObject(%this, 50000)` at every
hit lived through 81 hits over 120 s, where unhealed ones in the same state were destroyed [R, retail 1.000 dedicated server, 1.003r
client]. So the last hit taken while the heal is on stays on the vehicle (a reading). Not run: stock `HE3.cs`'s heal of
5000.

## 14. Acting when an AI reaches the end of a path [S, C]

A `Guard` order on a group of path markers is patrolled in a loop: after the last marker the AI drives back to the
first (the M.I.B. Scripting Tutorial, chapter 8; the AI side: `starsiege-ai-pilots`). The engine gives no "end of path"
event. `vehicle::onArrived(%vehicleId, %where)` runs at every marker reached (SKILL.md 4), so the scripts tell the end
by comparing `%where` with the id of the path's last marker, then give the AI a new order there, as the tutorial
teaches (`if(%where == $pathmarker1)`). Dynamix, in stock `campaign\Human\HA3.cs`
(`$olympian = "MissionGroup/olympian/olympian";`):

```
function vehicle::onArrived( %who, %where )
{
   // ... (the mission's other lines)
   if( %who == getObjectId( $olympian ) && %where == getObjectId( "MissionGroup/olympianPath/endMmarker" ) )
   {
      order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" );
      order( $olympian, HoldPosition, True );
   }
}
```

The last marker is a marker of the path's group with a name of its own (`endMmarker`; `escapeMarker` in stock `CB4.cs`), and the test names the vehicle too, since one handler runs for every AI that arrives
anywhere. The same in community maps:
- `DefendSaThauri.cs` (a multiplayer HC3, its repair truck code by johnrich): `$guardlast =
  getObjectId("MissionGroup/guard/route/last");` in the set-up, then in `vehicle::onArrived()` for the formation's
  leader `if(%where == $guardlast) { order($guardleader, Guard, %where); order($guard, Formation, wideForm); }`: a
  `Guard` on the last marker alone, so the leader stays there (one marker: the AI moves to it, then stops; the tutorial).
- `rescue.cs` (`%where == $exitPathMarker`, then `Shutdown`, an objective done), `santagoad.cs` (`$santaPath1End`, with a
  `$pointOne` mark so it acts once), `ab4.cs` (`getObjectId("MissionGroup/destination")`). Not run: whether a `Guard`
  on the marker where the AI already stands calls `vehicle::onArrived` again.
The other way: order one marker at a time and give the next in `vehicle::onArrived()` (stock
`campaign\Cybrid (Advanced)\CC3.cs`, `nexusPath/marker1`, then `marker2`; the community's `cin_gl0.cs`, `Waypoint1` to
`Waypoint3`): the last marker then needs no test of its own, since nothing orders the AI further.
Compare ids, not paths: `%where` is an id, so `getObjectId(path)` (or a `$global` set from it in the set-up, as
`DefendSaThauri.cs` does). A `%where` that is the vehicle itself was seen too [R, 1.003r] (`handlers.md`,
`vehicle::onArrived`).
Or read the marker's name: Dynamix names the markers and tests the name, `if(getObjectName(%where) == "pause")`
(stock `CC2.cs`; `"land"` in `CC1.cs`, `!= "Last"` and `"Pause"` in `HB3.cs`, `"end"` in `HC2.cs`) [S]. Every
`vehicle::onArrived` of the corpus's 275 uses the second argument as an object, never takes it apart as text: it is
compared, named (`getObjectName()`), measured (`getDistance()`), guarded again (`order(%this, Guard, %where)`) or passed
on (`RocksVehicleOnArrived(%vehicle, %where)`, RocksServerAdmin) [S, C]. Desolation.cs ({HM} Sabre) keeps the object
it ordered in a dot-operator variable, `order(%this, guard, $CybridDump); %this.action = $CybridDump;`, and acts only
`if( %where == $Cybriddump ) if(%this.action == $Cybriddump)` [C]. After `Guard` to three numbers `%where` is no
object (`handlers.md`, `vehicle::onArrived`) [R, retail 1.000], and no script reads it there: Gen. Raven's C&D maps
cloak the vehicle and test nothing [C].
Stock `campaign\Human\HA5.cs` tests the player's own vehicle in the handler, `if( (%where ==
myGetObjectId("MissionGroup/end")) && (%who == $playerId) ) {atEnd();}`, and also calls `atEnd()` from a distance
check (`getDistance(getObjectId("MissionGroup/NAV/NavBravo"), $playerId)` under 100) [S]: a `vehicle::` callback runs for
every vehicle, a player's too, so a handler meant for one AI names it (`%who == ...`), as all the forms above do.

## 15. A squad of AI: one group, one leader, one formation [S, C]

What the AI then does in a formation is `starsiege-ai-pilots`, section 4; here, how the scripts set a squad up and
lead it. Dynamix's campaign missions, in stock `campaign\Human\HC2.cs` (`initCybrids()`; the same in `CC1.cs`,
`HB3.cs`, `CA4.cs`, `HE1.cs`) [S]:

- **The squad is a group**, in the `.mis` (`$patrol1 = myGetObjectId("MissionGroup\\vehicles\\CYBRID\\Patrol1");`),
  its leader kept in a dot-operator variable on the group: `$patrol1.lead = myGetObjectId("...\\Patrol1\\Seeker1");`.
- **Set-up:** `order($patrol1.lead, MakeLeader, true);`, then the group's own orders, given to the group:
  `order($patrol1, Formation, Wedge);`, `order($patrol1, HoldPosition, false);`, `HoldFire`, `Speed`; then **one order
  to the leader**: `order($patrol1.lead, Guard, $patrol1.route);`.
- **`MakeLeader` moves the vehicle to the front of its group:** `getNextObject()` then gives the leader first and the
  others in their old order [R, 1.003r and 1.000]. So do not give it to one member after another in a loop that walks
  the same group: each call sends the walk back to the start (worked out from that order, not run).
- **`MakeLeader` comes before `Formation`.** Every other order given to a group goes to each member; `Formation` goes to
  the group's first vehicle alone, and only when that one is the leader does it hand a place to each of the others
  [E, 1.004; not run].
- **The fight:** the leader alone is ordered. `cybrid::vehicle::onAttacked()` answers a hit on any member with
  `order($patrol1.lead, Attack, pick(playerSquad) );`. The members do not take the leader's target,
  each chooses its own [E, 1.004; not run]: to send them all, order the group.
- **A new leader:** `vehicle::onNewLeader(%this)` takes the group from the new leader, keeps the leader, forms the group
  again and orders the leader:
  ```
  %group = getGroup(%this);
  %group.lead = %this;
  order(%group,        Formation,  Wedge);
  order(%group.lead,   Attack,     pick(playerSquad) );
  ```
  It returns first while `$missionStart` is not set (`order(v, MakeLeader, true)` calls `vehicle::onNewLeader` before
  `order` returns [R, 1.003r and 1.000], so the set-up's own `MakeLeader` lines would run it). A group whose handler is named after its
  class only records the leader (`patrol::vehicle::onNewLeader`, `HA0.cs`: `$patrol.leader = %this;`) or records it and
  orders the route again (`con::vehicle::onNewLeader`, `HB4.CS`: `order("MissionGroup/Convoy", formation);` then
  `order($convoyLeader, Guard, "MissionGroup/convoyPath");`).
- **When the leader is destroyed** `CC3.cs` picks the next one itself, in `vehicle::onDestroyed()`: "// designate a new
  leader if the original one is destroyed", `order( $missionObject.convoyLeader, makeLeader, True );`. `HA0.cs`, `HB4.CS`
  and `HC2.cs` give no `MakeLeader` in their `onDestroyed()` and learn the leader from `onNewLeader`. Whether the engine
  names a new leader by itself when the leader is destroyed, and which member: not run.
- **Formation names:** stock `datFormation.cs` defines `Delta`, `SingleFile`, `Pickup` and `Att0` ... `Att8` for every
  map (script-kinds.md, the stock helpers); a campaign mission defines its own in an `initFormations()`
  (`newFormation(Wedge, 0, 0, 0, ...)` in `HC2.cs`).

The community's multiplayer maps write the same form [C]:
- Com. Sentinal [M.I.B.], `Defend_Alexandria.cs`: the `.mis` group `Missiongroup/reinforcements`;
  `order($reinforcement1, speed, high); order($reinforcement1, makeleader, true); order($reinforcements, formation,
  delta); order($reinforcement1, guard, $reinforcementPath);`. Its win test is `isGroupDestroyed($AIHercs)`.
- Louie McCrady (Hercasaurus Rex), `TDM_TO_YOUR_KNEES.cs` (ten squads of the `.mis`, "25-30 Hercs on a side"):
  `setPilotId("MissionGroup",28);` under the comment "// Make all pilots Reapers", then `MakeLeader` on each squad's
  first in `onMissionStart()`; his `vehicle::onNewLeader()` gives `order( getGroup(%this) ... formation, delta )` and a
  `Guard` path chosen by the group's id. A group path passed to `setPilotId()` is in three more maps
  (`S&S Check Your Seals.cs`, `setpilotid("MissionGroup/redbase",30);`; `Mirror_Dance.cs` and
  `VehicleResearchCenter.cs`, in the starsparkle2 map pack, which names no author) and in no stock script; whether it reaches every member: not run.
- Orogogus's Mercenaries, Inc. (`MI_SandD_StdLib.cs`, 2001) makes its squads by script:
  `newObject("BattleGroup" @ $MIBattleGroup, SimGroup);` put into `MissionCleanup`, each new Herc `addToSet()` into it,
  `if(%i==0) order(%herc, makeLeader, true);`, then `order(getObjectID("MissionCleanup\\BattleGroup" @ ...), formation,
  delta);`. In a copy, give each group a name of its own: the script counts in `$MIBattleGroups` but builds the name
  from `$MIBattleGroup`, which nothing sets, so every group is called `BattleGroup`. A player's drones go into a group
  with the player's own vehicle as its leader, and are also kept in slots on the player number,
  `%player.MIDrone[%j] = %herc; %herc.slot = %j; %herc.owner = %player;`, which its attack and guard orders walk
  (`for(%i=0; %i<%playerId.MIdrones; %i++)`). Its hold fire, hold position and shut down orders have a `return;`
  inside that loop and so reach only the first drone.

**Ordering an AI from `onTargeted`** [S, C]: who targets whom is an event, and the scripts re-order there. Stock
`training4.cs`, `BadAssHerc1::vehicle::onTargeted(%this, %who) { attackPlayer(); }`; `HD1.cs`,
`a::vehicle::onTargeted()` cloaks the vehicle when the player targets it; Rock's `RocksTurkeys.cs`,
`RocksTurkeyOnTargeted(%targeted, %targeter)` (called from his `vehicle::onTargeted` through `EXTVehicleOnTargeted`):
the Farmer stops (`RocksFarmerCeaseFire()`: `clear`, `holdfire, true`, a `guard`) when it has targeted a vehicle that is
not a player's, and a turkey runs (`RocksTurkeyRun()`: `clear`, `guard` a random nav point) when it targets a player or a
player targets it. His turkeys are kept in slots, `$RocksTurkey[%turkeyN] = %turkey; %turkey.number = %turkeyN;`. When
`vehicle::onTargeted` runs, and when it does not: SKILL.md 4.

## 16. A door that opens when it is shot [C]

Give the switch, or the door itself, a script class in the mission editor (here `sesame`) and move the door in that
class's handler. Maj. Stormtrooper [M.I.B.], `DM_SS_Castle.cs`: the door goes 1000 m down for 5 s, then back.

```
function sesame::structure::onAttacked(%attacked, %attacker)
{
   setPosition($cprmdoor, $okx, $oky, $okz, -90, 90);
   schedule("setPosition($cprmdoor, $okx, $oky, $okooz, -90, 90);", 5);
}
```

His set-up reads the door's id and place once: `$cprmdoor` from `getObjectId()`, `$okx`, `$oky` and `$okooz` from
`getPosition()`, and `$okz` is `$okooz` less 1000. The last two values are its heading and tilt (`commands.md`,
`setPosition`). Each further shot orders one more closing. Dynamix's December 1998 `DM_Galilean_Legacy.cs` has an
earlier form of it [S, beta].
