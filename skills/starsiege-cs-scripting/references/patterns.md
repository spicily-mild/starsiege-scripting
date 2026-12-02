# Patterns, workarounds and limits

**Home of:** how to build a thing the game does not give ready-made, and the limits and crash causes admins met.
**Not here:** the rule a pattern rests on: each pattern names the file that holds it.

Evidence tags as in SKILL.md. Each pattern is written from scratch for this reference; the
community scripts it draws on are credited by idea, not copied.

## 1. Respawning AI

The order is given in `onMissionStart()` itself, with no `schedule()`: stock `WAR_Martian_Standoff.cs` does so
(`order( $yellowHerc1, guard, $yellowHerc1Path );` after `initGlobalVars();`) [S], and so do 91 other scripts of the
corpus (`AI_OLY_Rampage.cs`, `mkswar2.cs`) [C]. These are vehicles of the `.mis` or made earlier; for a vehicle or a
nav marker made in the same tick, see `commands.md` 3 (orders given in the same instant [C]) and SKILL.md 8 (`Guard`: a
marker just made, order it 1 s later [R]).

The handler keeps the library's death handling by calling the same helpers (in team play the stock library also
calls `antiTeamKill(%destroyer);` for a team kill: repeat that line there).

```
function onMissionStart()
{
   $guard = getObjectId("MissionGroup\\AI\\guard1");
   $guardPath = "MissionGroup/AI/guardPath";
   order($guard, Guard, $guardPath);
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   if (%destroyed == $guard)
   {
      $guard = cloneVehicle(%destroyed);
      setTeam($guard, getTeam(%destroyed));
      addToSet("MissionGroup", $guard);   // stock WAR: a mission change then removes it, on every exe
      redrop($guard);
      schedule("order($guard, Guard, $guardPath);", 2);
      schedule("deleteObject(" @ %destroyed @ ");", 5);
   }

   vehicle::onDestroyedLog(%destroyed, %destroyer);
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if (%message != "")
      say(0, 0, %message);
}
```

The wreck's delay is the script's choice, not a rule: 5 s is the corpus's most used (about 200 files, Slade's MP
Campaigns among them), 1 s in Rock's Turkey Shoot (`RocksTurkeys.cs`: `schedule("deleteObject(" @ %turkey @ ");", 1);`
in `RocksTurkeyDown()`, the same for his Farmer), and stock `WAR_Martian_Standoff.cs` deletes the old vehicle
`$respawnDealNoHq + 10` s after cloning it (`trevorsCloneVehicle()`) [S, C].
Some scripts test the object inside the text first, `schedule("if (isObject(" @ %v @ ")) deleteObject(" @ %v @ ");", 5);`
(64 `schedule()` texts of the corpus, the Nova libraries among them) [C].
`cloneVehicle` writes `temp\temp.veh`, so the game's `Temp` folder must exist [R, 1.003r]. A script-made vehicle that
is neither in MissionGroup nor deleted survives every mission change [R, 1.003r and 1.000].

## 2. Trigger with a per-player message

The trigger's script class in the editor is `gateWarn`.

```
function gateWarn::trigger::onEnter(%trigger, %vehicle)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;                          // AI vehicle
   if (getTeam(%vehicle) != *IDSTR_TEAM_BLUE)
      say(IDSTR_TEAM_BLUE, 1, "Enemy at the gate: " @ getHUDName(%vehicle));
   else
      say(%player, 1, "Welcome back.");
}
```

A `.mis` trigger's size is set in its properties in the mission editor (F2); "a normal heal pad
trigger" is `40 40 40`. Untick "Is Sphere" there for every new trigger: "it may cause problems with
your trigger, especially if you want to make it bigger than a normal heal pad" (Com. Sentinal,
M.I.B. Scripting Tutorial, chapter 1) [C]. The contact rate property sets how often `onContact` repeats [C]. With "Is Sphere" set, the trigger is a sphere whose radius is the box's smallest length, so a
`-20..20` box (40 long) catches at 40 m, twice as far as the box would; the contact rate is the time between
`onContact` calls, 0.25 s in the stock pads [E, retail 1.000, with the 170 trigger records of the retail
install's `.mis` files read; not run].
A trigger a vehicle drives through is the community's lap counter: the NASHERC race maps (Com. Sentinal's
`NASHERCstdLib.cs`, 171 maps) place `.mis` triggers with script classes `finishline`, `checkpoint1`, `checkpoint2`,
`pitroad`, `exitpitroad` across the track and count laps in `finishline::trigger::onEnter(%trigger, %vehicleId)`;
their instructions give where each goes ("at the start/finish line", "1/3 of the way around the track"), not its size
[C]. A fast vehicle does not miss a thin trigger: a player's Predator at about 32 m/s called `onEnter` (and `onLeave`) on 10 passes of 10 through a box trigger 4 m deep and 10 of 10 through one 1 m deep (40 m wide, 20 m high, contact rate 0.25); `onEnter` came with the vehicle's centre still 1-5 m short of the box and `onLeave` with it 11-15 m past, so the vehicle's own size is tested against the box, not its centre point (a reading) [R, retail 1.000 server and client, lab TriggerSpeed]. Not run: a flyer, a sphere trigger, a smaller vehicle, a gate under 1 m.

## 3. Per-player state and a cancellable timer

Fields on the player number hold per-player data. A generation counter lets a newer timer make
older scheduled calls do nothing, which matters because a hosted game keeps pending schedules
across a map change. One script of the corpus does it this way (Rock's `RocksRandomThoughts.cs`,
`$RRTStartID` [C]); the stock CTF library uses the time `schedule` returns instead (SKILL.md section 6).

```
function player::onAdd(%player)
{
   %player.visits = 0;
}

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

The community form is a daemon: reschedule every few seconds; count humans and AI per team; spawn with
`newObject(name, Herc, id)`, `setTeam`, `setPilotId` (a Pilot id of 28 or more), `addToSet` into a group the script
owns inside MissionGroup, `redrop`, then order a second later. Delete AI in `vehicle::onDestroyed` (check membership
with `isMember(group, %destroyed)`) and kill AI that have not moved for a while [C].

A proposed concept, not yet built or run and in no script of the corpus: hook the events instead of polling (the
rule: hook the event itself, no start-up timer, no polling loop). The AI wanted is
the total minus `playerManager::getPlayerCount()` ("if 15 people join there could be 1 ai in a 16 player server"),
re-worked in `player::onAdd`, `player::onRemove` and `vehicle::onDestroyed`, with players and AI on one roster keyed by
player number or pilot id, and the AI pilots on the scoreboard beside the players. It is a proposal, not a pattern to
copy yet. What runs have shown beside it [R, 1.003r]: array names are never freed (about 90 bytes for each new name),
so the keys must come from a bounded set; a pilot id is not an object, so a dot-operator variable on it fails. AI act only
after the first player's drop-in. How many AI a server holds, and how overload shows: `starsiege-ai-pilots`, section 6.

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
name with a prefix that says whose it is (SKILL.md 1.5): `SpoonHerc.cs` (Josef Jahn, v1.2, 2000) copies the two libraries' bodies as `DMonDestroyed()` and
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
Function)". `NASHERCstdLib.cs` does the same with `NashercVehicleOnDestroyed()`, which its race maps define
(`RACE_BSH_Deep_Space.cs`). Rock's `RocksVehicleOnDestroyed()` ends with `EXTVehicleOnDestroyed()`, empty until an
extension file defines it, and a map of his that has its own `vehicle::onDestroyed()` calls
`RocksVehicleOnDestroyed()` from it (`CTF_Feedback.cs`). In these scripts one file defines the callback in effect and
the others are reached from it by their prefixed names: write a shared library's part as such a function.

Since the game deletes every `vehicle::` function at each map load (SKILL.md 2.1), a mod that
defines callbacks must be `exec`ed again at every load. From the end of a stock library it overrides
(`VehicleLimiter.cs` asks for its `exec` in `multiplayerStdLib.cs` [C]) it replaces the library's callbacks, but a map
script that defines the same callback afterwards still wins: the definition executed later wins [R]. To win over the
map too, `exec` the mod as the map script's last line.

### How server mods edited the stock libraries [C]

Read from the edited copies of `DMstdLib.cs`, `CTFstdLib.cs` and `console.cs` that circulated with mods (each
compared with stock, function by function). A loose copy beside the volume replaces the stock file (the first
fundamental rule), so most mods shipped the library with a small change in it:
- **One line at the top of a callback.** qban01 ([OF] Pincushion) adds `if(!Qcheck(%this)) return;` as the first line
  of `player::onAdd` in both `DMstdLib.cs` and `CTFstdLib.cs`, so a banned player goes no further; the rest is stock.
  Sentinal Mod v1.4 adds `order(%this, guard, 0);` to `vehicle::onAdd`, commented "Let flyers take-off on spawn".
- **A rule changed in place.** atrscoring changes only `getPlayerScore` and `getTeamScore`, to kills / (deaths + 1)
  × 100 for players and teams alike, and ends the file with `exec(atrscoring);`.
- **The mod loaded from the library's last line.** spoonherc adds `$GameType="DM";` (or `"CTF"`) and
  `exec("SpoonHerc.cs");` to the end of each library, so its file runs after the library and its definitions win.
  ssvote goes further: its `DMStdLib.cs` drops `player::onAdd` and `vehicle::onAdd` and ends with `exec("SSVote.cs");`,
  which defines them. Rock's Server Admin Package (2001-2005) asks for one line only, at the bottom of the stock
  `DMstdLib.cs` and `CTFstdLib.cs`: `exec("RocksStuff\\RocksDMlib.cs");` (`RocksCTFlib.cs` for CTF). That file holds
  the stock callbacks, each with one added call into the package (`RocksVehicleOnAdd(%this);`). Because the map's own
  `onMissionLoad` comes later and would replace his, the package marks a mission's start itself, at the first
  `player::onAdd` or `vehicle::onAdd`, with a global it clears in `onMissionEnd`; what runs once per server start is
  `exec`ed from the server file's last line.
- **`console.cs` as the mod's entry point.** Post-Prometheus adds a launch switch, `if($cargv1== "-PPcampaign")
  exec("campaign\\Post-Prometheus\\repath.cs");`; Sentinal Mod v1.4 a `-sentmod` switch that sets `$sentModEnabled`;
  DarkLord (DLBeta v1.02) mounts its own volume, `newObject( darklordVol, SimVolume, "DarkLord.vol" );`, and execs its
  strings file; Unleashed ({[RS]}~RedPhoenix~) reworks the start-up switches (`-me`, `-s`, `+connect`).
- **A whole new library under its own name**: Nightfall[oAo]'s `CTF_Balance_of_Power_Revision_stdLib.cs` keeps the
  CTF structure and rewrites a dozen of its functions.
The small edits keep everything else stock, so a later patch to the library is easy to merge; the trailing `exec`
needs no copy of the library at all when the map script calls it instead (section 5).

## 6. Saving data between server restarts

```
function saveBans()
{
   export("$BanList::*", "banlist.cs");          // writes $BanList::… = "…"; lines
}

function loadBans()
{
   if (isFile("banlist.cs"))
      exec("banlist.cs");
}
```

The file has to exist when the game starts: one first written during the session is not found by `exec`, although
`isFile` says `True`, until `appendSearchPath();` is called (1.003r; retail 1.000 has no such command) [R].

For free-form records, `fileWrite("log.txt", append, getDate(), " ", getTime(), " ", %text);`.
Keep file names fixed, never built from player text, and in the game folder [C].

## 7. Building what the language lacks

| Need | How |
|---|---|
| Round | `floor(%x + 0.5)` for numbers of zero or more; `floor()` cuts a negative number toward zero (`floor(-2.3)` and `floor(-2.7)` are `-2`, `floor(-0.5)` is `0`, `floor(-3)` is `-3`; text `"-2.3"` the same) [R, 1.000], so `floor(%x + 0.5)` gives -2 for -2.7: take the sign off first, round, put it back. Written already, in plain script [C]: Com. Sentinal's `round(%number)` (`SS_Golf.cs`, M.I.B.; copied in 88 files, as `Mercs::round()` by Orogogus), whole numbers, any sign: its negative branch is right because `floor()` cuts toward zero (the run above): -2.7 gives -3, -2.2 gives -2, -2.5 gives -2 (a half goes toward zero below 0, away from it above); Gen. Raven's `roundTo2dec(%num)` (Raven's Quickchats, 2003), two places for numbers of zero or more: `floor(%num * 100 + 0.5) / 100 + 0.000001`, then `strAlign()` cuts the text after the second place, because 1.004 cuts the sixth digit (`29 / 100` reads `0.289999`) [R]. A whole result reads with no point (`1e3 + 0` is `1000`, 999,999 in full [R]): to show a fixed count of places (`3.00`), build the text from the whole count of the last place and pad it with zeros, rather than divide back. `newRound(%int, %roundTo)` (`roundUp.cs`) needs Memstar. Dynamix's "can't do rounding in console so hack it" counts whole minutes in a loop (`timeDifference()`, `multiplayerStdLib.cs`) [S] |
| Absolute value | `if (%x < 0) %x = -%x;` |
| Integer test | `floor(%x) == %x` (worked out here: in no script of the corpus, not run) |
| Remainder of floats | `%` works on integers only; for floats subtract in a loop or use `%x - floor(%x / %n) * %n` (worked out here: in no script of the corpus, not run) |
| First n characters | `strAlign(%n, left, %s)` (cuts when `%s` is longer; the result holds exactly its first n characters: `strlen()` reads n, `echo` and a log show n, and `messageBox` and `say()` draw it as they draw text built to that length [R, 1.000 server, 1.003r client]; a long box: `commands.md` 1, the `messageBox` row) |
| Character k (1-based) | compare `strAlign(%k, left, %s)` with `strAlign(%k - 1, left, %s) @ %c` for each candidate `%c`; slow, so cache results. A negative width returns the whole text, so keep `%k - 1` at 0 or more [R, 1.004 and 1.000] |
| Starts with | `strAlign(strlen(%prefix), left, %s) == %prefix` |
| Find text inside text; cut out the middle; split into words or a list | written already, in plain script, by {GotLag?} (`GLUtil.cs` v2.6, 2001-2002; he asks for a credit comment): `FindString(%str, %sub, %start)` gives the position or -1; `GrabChars(%str, l\|c\|r, %num, %start, %fast, %case)` and `FastGrabChars(...)` cut characters from the left, middle or right (needs his `letterCheck()` and `$HEX` table); `ReplaceString(%str, %s, %r)`; `strtok(%str, %delim, %arrayName, %start)` puts each piece in `$<arrayName>0`, `1`, ... (the same variables as `$<arrayName>[%i]`) and returns the count; `%start` may be left out (empty is 0); slots above the count keep what an earlier, longer split left (needs his `abs()`) [C]. Read from its code: it keeps empty pieces (`"a,,b"` gives 3: `a`, ``, `b`) and the spaces around a delimiter; the delimiter is one character (the next piece starts one after the match). On retail 1.000 `convertSpaces()` is an unknown command, which returns `False` [R], so `FindString()` searches the text `False`: with a `,` delimiter `strtok()` gives the whole text as one piece. Super Powio's `remoteInteract.cs` copies these four and splits its comma lists with `strtok("" @ %options, ",", "RI::Options")` [C]. They call `convertSpaces()`, a 1.004 command not in retail 1.000 [E]. Drake's `stringManager.cs` has `pickChar(%string, %k)` and `strAlignR(%count, %string)` (the last characters) from a character table, plain script too [C]; his `stringM::explode` and `DUAL::explode`, and Memstar's `String::explode` ("doesn't work correctly", Drake), need Memstar (`client-server.md`, section 6) [C] |
| Text comparison that must not go numeric | `%a @ " " == %b @ " "` |
| Sine/cosine | a table of globals filled once (`$sin0`…`$sin359`), or a Taylor series in a function |
| Lists | `$List[%n] = %x; $ListCount = %n + 1;` and loop with a counter |
| Remove from a list | move the last element into the hole and decrement the count |

Com. Sentinal's `round()` [C, `SS_Golf.cs`, M.I.B.; the same body in 67 corpus files, Gen. Powio's, Gen. Raven's and
Orogogus's maps among them]: copy it whole, under your own prefix if a library of yours already has a `round()`.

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

Division by zero gives `+INF`, not an error and not an empty string [R, 1.004] (the community claim of an empty string was wrong).
Every distinct array name ever used stays in memory until the game exits (about 90 bytes each) [E; R, 1.003r]: reuse
slots in a list rather than keying by ids that keep rising.

**What the ways cost** [R, 1.003r and 1.000]: one job on a roster of 5,000 entries, done 1,000 times, timed in whole
seconds (1.003r / 1.000): keyed lookup `$slot[%want]` 0 / 0; `if` chain to the middle entry 2 / 2; a plain
assignment per entry 3 / 3; iteration summing a dot-operator variable 5 / 4; a linked list (`%o = %o.next`, or over
array names) 4 / 4; a function call per entry 6 / 5; `%x.f()` (`dot_op_f`) 6 / 6; `eval` per entry 7 / 7. At 500
entries every way took 0-1 s. Key what you look up often; keep `eval` and per-entry calls out of long loops.

## 8. Engine limits and crash causes reported by server admins [C]

- Chat text or player names containing `<R`, `<Y`, `<S`, `<L` or `<B` crash servers and clients;
  add them to `censor.cs` or kick such names on join. *Checked in the exe:* chat goes through the
  text formatter on every client; `<L#>`/`<R#>` wider than the line crash it and a too-wide
  `<B…>` bitmap hangs it (read). A run: the server's `say(0, 0, ...)` with `<L999>` or `<R999>` at the head of the text hung the joined client (the line never drawn, the picture frozen, the process still there until force-stopped; 3 of 3 and 2 of 2), the server going on unharmed; `<Y1>`, `<R1>` and `<B0,0:nosuch.bmp>` (no such file) printed with the tag gone, `<S1>` drew only the top pixels of its line [R, retail 1.000 server and client, lab ChatTag]. With "Censor Chat Messages" on (`$pref::chatCensor = "True"`) the client's censor filtered the server's `say()` text too: with `<l` in its `$censor::word` list `<L999>` and `<R999>` were drawn blanked (`%!999>...`) and the client went on; with M.I.B.'s four (`<r`, `<y`, `<s`, `<b`, no `<l`) `<L999>` still hung it [R, the same]. So a censor list needs `<l` too, as the one in Anticrash.zip has. The case admins met most is the "R99 crasher", as Rock's Server Admin
  document tells it: a player with `<R99>` anywhere in the name sends a chat line to everyone from the wait room, and
  the client of every player in the field crashes, a non-dedicated host's included; the name can be changed to hold
  the tag after joining. His package answers with a detector at every join and a monitor that looks at names again
  every few seconds (`RocksServerAdmin.cs`, `RocksTagDetector()`: an angle bracket in a name that is not one of the
  colour tags `<f1>`..`<f8>` gets the player kicked) [C]. The M.I.B. "Server Crash Immunity" pack does it with the
  game's own censor: its `censor.cs` keeps Dynamix's header and lists `$censor::word0 = "<r";` ... `"<y"`, `"<s"`,
  `"<b"`, to be used with Options, "Censor Chat Messages" on (which, in Dynamix's manual, deletes the listed words "from
  incoming Chat messages") [C; S, Pilot Guide]; its readme calls the player "completely immune to all server-crashing
  hacks"; on retail 1.000 its list let `<L999>` through (above). The censor acts on the receiving client, so it
  guards that client, not the others.
- `remoteEval` arguments over 255 characters are cut [E], and the community knew the limit: the M.I.B. ClientScript
  readme says "If your text string is greater than 255 characters, you must use the following format:
  `remoteEval(2048, longScript, "SCRIPT CODE PART 1", "PART 2");`", and its `remoteLongScript()` joins the two parts
  [C]. A call over 30 arguments or 512 bytes in all is dropped without an error (read in the exe, not run).
- `newObject` with a `.dis` in a `StaticShape` or a `.dts` in a `StaticInterior` ends the server, and so does a
  vehicle class that does not match the id (`Tank, 1`, a Herc with a Tank's id) [R, 1.003r and 1.000]; a file that
  does not exist still returns an object.
- `setPilotId` with any id of 0-30 ended no server [R, 1.004]; ids 1-15 are the single-player squad's: use 28 or more
  (`script-kinds.md` 8).
- Memory on a server with nobody joined [R, 1.003r and 1.000, the same on both]: 2,000 Hercs made and deleted (or
  destroyed and their wrecks deleted) left the server's private memory where it started (about 19 MB); what stays
  standing costs: about 1 MB per 100 StaticShapes, 0.44 MB per 10 Herc wrecks. Deleting what a script makes is what
  keeps it flat; without it, about 5.4 MB per 100 vehicles left behind at each change, never given back. What joined
  players' copies of the objects cost has not been measured.
- Interpreter limits [R, 1.003r and 1.000, the same on both]: a script function calling itself returned at depth 200
  and ended the server at depth 300 (exit code 0xC00000FD; the depth counts from `onMissionLoad`); `eval` text holding
  a 4,080-character string ran and a 4,096-character one ended the server, as did a variable name of 4,096 characters.
  A 16,777,216-character string and a function of 256 parameters worked. Keep recursion shallow and `eval` text and
  names well under 4,000 characters.
- On a client joined to a server, `getObjectId("MissionGroup\\world\\terrain")` froze the client, twice: no result,
  no later frame, and the server dropped the player after its timeout; `isObject("MissionGroup")` had read `False`
  3 s before (a joined client has no `MissionGroup`) [R, retail 1.000 client and server]. Not run: other paths, other
  commands given a path that is not there, other builds.
- `dropPod` with a player's vehicle (the server side was read and looks safe: the pod moves the
  vehicle with a transform event on landing; the crash may be client-side), pilots on drones, `joinServer` outside the Join screen, a
  quick-chat file that mounts a missing `.vol`, and terrain far from height 0 have all been
  reported to crash or break physics.
- Long `if`/`else` chains slow a script down; variables do not limit it (section 9, "The plain way").
- Killing a vehicle in the same moment it is added does not work; wait about 3 seconds.
- `ban` does not survive a server restart.
- A non-8-bit-mono wav can silence chat sounds until the game restarts.

Treat these as warnings to pass on, not as engine facts.

## 9. The scoreboard by game type: what goes in the columns

The board is a table (the basics card, "Scoreboard"): each column names a function, each row is a player (or a team),
each cell is the function's return for that row. So every game type below does the same two things: it keeps a value
somewhere while the game runs, and it names a function that returns it. Counts are distinct files of the corpus; 282 files call
`serverInitScoreBoard()`, 281 of them inside `initScoreBoard()`, so the table is set once per map load [S, C].

**A column names any function** (the basics card): the name is stored as text and the call is made from it at every
update, for each row, so which function answers is decided then, by the map's `exec()` tree, like any other call: the map's own definition if it has one, else its libraries', else a command. So read the tree
before saying what a column shows: `getKills` is named by 223 files, and 45 files define a `getKills()` of their own
(stock `WAR_Martian_Standoff.cs` returns `%player.numKills`; `ovcStdlib.cs`), which then answers for every caller, the
library's `getPlayerScore()` included [S, C]. Followed through the trees of the 215 map files that set columns, their
2,564 column settings name a function of the map's own file (1,145), a function of a library in its tree (212: the
stock libraries and the community's `NASHERCstdLib.cs`, `OVStdLib.cs`, `KOTHstdLib.cs`, `Harvest_StdLib.cs`,
`CnHStdLib.cs` ...), or a command no script in the tree defines (1,146: `getKills`, `getDeaths`, `getSquad`, `getTeam`,
`getPing`, `getTeamKills`, `getTeamDeaths`, `getTeamAvgPing`) [S, C]. 61 settings name a function outside the tree: the 60
race maps that carry the race code in the map itself exec only `multiplayerStdLib.cs` and name `getTeamScore` (defined
in `DMstdLib.cs` and `CTFstdLib.cs`) for the team table, and `Starsiege_Hockey.cs` names `getPlayerScore` the same way
[C]. Such a column answers only if an earlier map's library left the function defined (functions survive a mission
change [R]); the team table is asked only with `$server::TeamPlay` true [R]. The other 116 race maps exec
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
deathmatch, where every player is Red.

**Redefine `getKills()`, or name a function of the map's own?** Both are in the corpus. A map's `getKills()` replaces
the engine's command for every map loaded after it on that server, until the server is restarted [R, 1.004 and 1.000]
(`fixing-scripts.md` 1); a column that names a function of the map's own (Gen. Raven's `getAllKills`) leaves the
command as it was [C]. Stock `getPlayerScore()` calls `getKills()` by name (`DMstdLib.cs`) [S], so the Score column
follows a redefined `getKills()`, and follows a function of the map's own only if the map defines `getPlayerScore()`
again on it, as Gen. Raven's maps do (below).

**The plain way: slots filled at the spawn, the count raised in `vehicle::onDestroyed()`.** Keep each vehicle in an
array slot when it is made and raise the count where the kill happens, on the player's dot-operator variable; no
helper function is needed between the two. Variables do not limit a script; long `if`/`else` chains are what slow it
down. A mod of the stock WAR map (`mkswar2.cs`, by mkhcybrids) does it so: `initArrays(%count)` sets `$redTeam[0] =
%count;` and fills the slots, `$redTeam[%i] = %newVeh; %newVeh.index = %i;` (the same for `$yellowTeam`);
`vehicle::onDestroyed(%this, %destroyer)` loops over the slots, `if($redTeam[%i] == %this)`, puts the new vehicle into
the slot it frees, and raises the kill with stock WAR's test, `%player = playerManager::vehicleIdToPlayerNum(%destroyer);
if(%player != 0) %player.numKills++;`; its `getKills()` only returns `%player.numKills` for the board [C]. The slots are
a bounded set (1 to `%count`), so the array's names do not grow while the server runs (SKILL.md 1.3).
The slots also give a continuous check: one `for` or `while` loop goes over every vehicle in them, where the same
check written as `if`/`else` per vehicle grows with each one, and the loop seemed to prevent some of the lag. In
`mkswar2.cs` the loop in `vehicle::onDestroyed()` also refills a slot it finds empty, `if(!$redTeam[%i])` [C].
One run at a light load showed no difference between the two forms: a check on every hit a crowd of fighting AI took
(about 60 calls a second with 24 AI, 27 with 12), written as `if`/`else if` chains with a branch per vehicle (two
chains of 12: the 24th condition is a syntax error) and as one `for` over the slots, gave a joined client 16.4
against 17.5 fps with 24 AI and 17.4 against 17.6 with 12, inside the spread of one map run twice (14.5, then 18.1);
the AI's hits and speed were alike and the server's game clock kept step with the wall clock in all four [R, retail
1.000 server, 1.003r client, one run each]. Not run: more vehicles, more conditions in a branch, a check made more
often, which is where the chains slowed real servers.
The same slots carry a timed loop over a server's AI (shield focus, tracking and SCAP posted to each): a `for` over
them ran about ten times as fast as a linked list of the AI, so more AI kept up (`starsiege-ai-pilots`, the rules to know first).

**Credits for kills, with or without teams** [C, Gen. Raven's Command & Destroy maps, 28 files]. Their
`vehicle::onDestroyed(%destroyed, %destroyer)` turns both vehicles into player numbers first,
`%player = playerManager::vehicleIdToPlayerNum(%destroyer); %player2 = playerManager::vehicleIdToPlayerNum(%destroyed);`
(0 is an AI vehicle: `if (%player2 == 0)`), and pays the player who destroyed someone else's vehicle:
`if ((%player != 0) && (%destroyed != %destroyer)) { ... %player.credits += 5; }` (6 or 8 by `getVehicleName(%destroyed)`;
nothing for the player's own AI, `%destroyed.owner == %player`). A kill by a player's own AI or turret is counted to
its owner, `%owner = %destroyer.owner; %owner.extraKills++;`. `player::onAdd` sets `%player.credits = $initCredits;`
and `%player.extraKills = 0;`. The board names `getCredits` (`return %player.credits;`) and `getAllKills`
(`return(getKills(%player) + %player.extraKills);`), and the maps define `getPlayerScore()` again on `getAllKills()`. A function that only returns a fixed
value (`function getKills(%player) { return 99999; }`) shows that value in every row and counts nothing: parts 1 and 2
are the counting. The other forms in the corpus: `%player.kills` (`DM_SS_Bowling.cs`), a `$global` (`Goad_Beatdown.cs`) [C].

At each map load stock `loadMission()` calls `serverResetScores()` before `initScoreBoard()` (`stdlib.cs`) [S], which
zeroes those counts [R, 1.000]; a dot-operator variable on a player number stays while the player is on the
server [C], so a map that counts per map sets its own back to 0 in `onMissionLoad()`, looping over the players.
A column name with `::` (`ownBoard::getCredits`) is in no map of the corpus and not run yet: a plain name is the safe one.

A team column's function gets the team's bit (Yellow 1, Blue 2, Red 4, Purple 8): stock turns it into the team's name
with `getTeamNameFromTeamId(%team)` and compares with `*IDSTR_TEAM_YELLOW` [S]; Harvest compares the bits as text,
`if (%a == "2")` [C]. A cell may hold text as well as numbers.

| Game type, in its maps' own words where they give them (who) | Player columns | Team columns | What the map's own functions return |
|---|---|---|---|
| Deathmatch, stock `DMstdLib.cs` [S] | (Team), Squad, Score, Kills, Deaths | Score, Players, Kills, Deaths | `getPlayerScore()`: kills times `$killPoints` less deaths times `$deathPoints` |
| Capture the flag, stock `CTFstdLib.cs` [S] | Team, Score, Flags, Carriers killed, Other kills, Deaths | Score, Players, Flags | `%a.flagsCollected`, `%a.carriersKilled`, `%a.genericKills` (0 when empty); team flags `dataRetrieve(0, <colour> @ "FlagsCollected")` |
| War, stock `WAR_Martian_Standoff.cs` [S]; copied in about 20 community WAR maps [C] | `getTeam2` (the team as a tag's text), Kills, Buildings destroyed | Structures left, Kills | `%player.buildingsDestroyed` (or "0"); `$BUILDINGS_TO_DESTROY` less the team's `$...BuildingsDestroyed` |
| Football, stock `Starsiege_Football.cs` (Brother Youth in Asia, NHMK) [S] | Team, Ball, Points, Carrier kills, Fumble take-ups, Touchdowns, Fumbles | Score | `getBall()`: `"I have it!!!"` for the carrier, `"-"` for the others; `dataRetrieve(%playerNum, "touchDowns")` |
| "MIB Multiplayer Campaign" (Com. Sentinal; prefixes `DED_`, `H_`, `C_`: `New_Technology.cs`; `getPlayerStatus` in 72 files) [C] | Squad, Status, Kills, Vehicle | Score, Active players, Kills | `%player.status`, `%player.vehicle`; the team's Active players is one `$global` in every row |
| "NASHERC Racing", `RACE_` (176 files: 116 on `NASHERCstdLib.cs`, 60 with the code in the map) [C] | Squad, Score, Laps led, Fastest lap, Standings, Kills, Deaths, Vehicle | stock four | `%player.lapsled`, `%player.fastestlap`, `%player.vehtype`; Standings sums `getKills()` and five dot-operator variables |
| "Command & Destroy", `C&D_` (Gen. Raven; 28 files, each with its own `initScoreBoard()`) [C] | Squad, Credits, Score, Kills, Deaths, AI count | Score, Players, Kills, Deaths | `%player.credits`, `%Player.aicount`; Kills `getKills(%player) + %player.extraKills` (what `getKills()` gives plus the script's own count of kills by the player's turrets, mines and AI) |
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
  new object `addToSet(%mid, %id)`. Inside MissionGroup the group goes with it at the mission change [C].
- **A path in the group's name, with no `addToSet`:** `DM_MonteCarlo.cs` makes its city as
  `newObject("MissionGroup/City", SimShapeGroup)` and deletes it nowhere at mission end; Pincushion wrote in the thread
  that he did not remember which form had worked. Whether the path puts the group in MissionGroup has not been run;
  the form with `addToSet` is the one to copy.
- **The mission editor saves what a script made** while the editor is open, with the mission ([OF] Pincushion, the
  same thread) [C]: `DM_MonteCarlo.cs` has a switch for it, `$MCEdit = 0; // Set to 1 to disable building creation
  for edit`. A map that builds objects in `onMissionStart()` is edited with that switch on, or its objects end up in
  the `.mis`.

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
  `%herc.hasCloak` for a "Cuttlefish Cloak" or "Chameleon Cloak". In the campaign the player's squadmates cloak when the player does; whether an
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
message, not `multiplayerStdLib.cs`'s team-kill check): copy the chain's definition first (section 5). Pilot ids 28 and
up are the safe range (SKILL.md 8).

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
1998 beta `HA4.cs` on its artillery) [C; S, beta]; under it an AI with no standing order kept firing and took a target again within 1-2 s (its earlier `Attack` target, the only one near), and a guard stopped firing and went back to its guard point [R, 1.000 server; `starsiege-ai-pilots` section 4]: it clears the target, it does not stand an AI down. With its target gone an AI resumes its standing order (a `Guard`) or, with none, waits: what a handler orders when no player is alive depends on the game mode. Other ways to choose:
the nearest of the other team's roster by `getDistance()` (Orogogus's `findNearestFoe()`, `ODM_City_on_the_Edge.cs`);
one of a group, with the order given a second later (stock `CC3.cs`: `%newTarget = Pick( PlayerSquad );` then
`schedule( %orderTxt, 1 );`) [S]. A map that defines `vehicle::onMessage()` replaces only stock `missionStdLib.cs`'s
empty one (`stock-callbacks.md`).

## 13. A vehicle that does not die: a heal in `vehicle::onAttacked()` [S, C]

No command of the command list makes a vehicle invincible (the mission editor's "Indestructible:" box is a static
shape's, `IDITG_SSP_INDESTRUCTIBLE` in `commoneditor.strings.cs`). The scripts heal it each time it is hit: `vehicle::onAttacked()`
runs once for each projectile that hits (`handlers.md`), and the handler gives the vehicle back what it lost. Dynamix
keeps Caanon alive in stock `campaign\Human\HE3.cs` (its taunts above left out; `$caanon = "MissionGroup/caanon";`):

```
function vehicle::onAttacked(%this, %attacker)
{
   ...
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
  the other choice, and a new vehicle starts without it. His `C&D Revision.txt` (v2.0, 2002): "Fixed Anti-spawnkill (Total invincibility instead of 4 heals per second)": the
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
damage**: `vehicle::onAttacked()` reads the vehicle as it was before the hit (the damage shows at a later call), and
the destroying hit calls it first, then `vehicle::onDestroyed()`, in the same tick. An Olympian brought down to 9% armor
and healed with `healObject(%this, 50000)` at every hit lived through 81 hits in 120 s; two in the same state, not
healed, were destroyed at their 9th and 15th [R, retail 1.000 dedicated server, 1.003r client, lab HealOnHit]. Not
run: stock `HE3.cs`'s heal of 5000.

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
   ...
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
  `$pointOne` mark so it acts once), `ab4.cs` (`getObjectId("MissionGroup/destination")`).
The other way: order one marker at a time and give the next in `vehicle::onArrived()` (stock `campaign\Cybrid (Advanced)\CC3.cs`,
`nexusPath/marker1`, then `marker2`; the community's `cin_gl0.cs`, `Waypoint1` to `Waypoint3`): the last marker then
needs no test of its own, since nothing orders the AI further.
Compare ids, not paths: `%where` is an id, so `getObjectId(path)` (or a `$global` set from it in the set-up, as
`DefendSaThauri.cs` does). A `%where` that is the vehicle itself was seen too [R] (SKILL.md 4).
Or read the marker's name: Dynamix names the markers and tests the name, `if(getObjectName(%where) == "pause")`
(stock `CC2.cs`; `"land"` in `CC1.cs`, `!= "Last"` and `"Pause"` in `HB3.cs`, `"end"` in `HC2.cs`) [S]. Every
`vehicle::onArrived` of the corpus's 275 uses the second argument as an object, never takes it apart as text: it is
compared, named (`getObjectName()`), measured (`getDistance()`), guarded again (`order(%this, Guard, %where)`) or passed
on (`RocksVehicleOnArrived(%vehicle, %where)`, RocksServerAdmin) [S, C]. Desolation.cs ({HM} Sabre) keeps the object
it ordered in a dot-operator variable, `order(%this, guard, $CybridDump); %this.action = $CybridDump;`, and acts only
`if( %where == $Cybriddump ) if(%this.action == $Cybriddump)` [C]. No script reads it after `Guard` to three numbers (Gen. Raven's C&D maps cloak the vehicle there and test nothing [C]), and a run shows why: there it is no object (a Herc's, one number `isObject()` reads False; a flyer's, a run of unrelated objects) [R, retail 1.000, lab GuardZ].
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
- **The fight:** the leader alone is ordered. `cybrid::vehicle::onAttacked()` answers a hit on any member with
  `order($patrol1.lead, Attack, pick(playerSquad) );`. Whether the members in formation take the leader's target or
  each choose their own: not run (lab SquadLead (b)).
- **A new leader:** `vehicle::onNewLeader(%this)` takes the group from the new leader, keeps the leader, forms the group
  again and orders the leader:
  ```
  %group = getGroup(%this);
  %group.lead = %this;
  order(%group,        Formation,  Wedge);
  order(%group.lead,   Attack,     pick(playerSquad) );
  ```
  It returns first while `$missionStart` is not set (`order(v, MakeLeader, true)` calls `vehicle::onNewLeader` before
  `order` returns [R], so the set-up's own `MakeLeader` lines would run it). A group whose handler is named after its
  class only records the leader (`patrol::vehicle::onNewLeader`, `HA0.cs`: `$patrol.leader = %this;`) or records it and
  orders the route again (`con::vehicle::onNewLeader`, `HB4.CS`: `order("MissionGroup/Convoy", formation);` then
  `order($convoyLeader, Guard, "MissionGroup/convoyPath");`).
- **When the leader is destroyed** `CC3.cs` picks the next one itself, in `vehicle::onDestroyed()`: "// designate a new
  leader if the original one is destroyed", `order( $missionObject.convoyLeader, makeLeader, True );`. `HA0.cs`, `HB4.CS`
  and `HC2.cs` give no `MakeLeader` in their `onDestroyed()` and learn the leader from `onNewLeader`. Whether the engine
  names a new leader by itself when the leader is destroyed, and which member: not run (lab SquadLead (a)).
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
  `VehicleResearchCenter.cs`, starsparkle2) and in no stock script; whether it reaches every member: lab SquadLead (c).
- Mercs Inc. (`MI_SandD_StdLib.cs`, 2001; the file names no author) makes its squads by script:
  `newObject("BattleGroup" @ $MIBattleGroup, SimGroup);` put into `MissionCleanup`, each new Herc `addToSet()` into it,
  `if(%i==0) order(%herc, makeLeader, true);`, then `order(getObjectID("MissionCleanup\\BattleGroup" @ ...), formation,
  delta);`. A player's drones go into a group with the player's own vehicle as its leader, and are also kept in slots
  on the player number, `%player.MIDrone[%j] = %herc; %herc.slot = %j; %herc.owner = %player;`, which its order
  functions walk (`for(%i=0; %i<%playerId.MIdrones; %i++)`).

**Ordering an AI from `onTargeted`** [S, C]: who targets whom is an event, and the scripts re-order there. Stock
`training4.cs`, `BadAssHerc1::vehicle::onTargeted(%this, %who) { attackPlayer(); }`; `HD1.cs`,
`a::vehicle::onTargeted()` cloaks the vehicle when the player targets it; Rock's `RocksTurkeys.cs`,
`RocksTurkeyOnTargeted(%targeted, %targeter)` (called from his `vehicle::onTargeted` through `EXTVehicleOnTargeted`):
the Farmer stops (`RocksFarmerCeaseFire()`: `clear`, `holdfire, true`, a `guard`) when it has targeted a vehicle that is
not a player's, and a turkey runs (`RocksTurkeyRun()`: `clear`, `guard` a random nav point) when it targets a player or a
player targets it. His turkeys are kept in slots, `$RocksTurkey[%turkeyN] = %turkey; %turkey.number = %turkeyN;`. When
`vehicle::onTargeted` runs, and when it does not: SKILL.md 4.
