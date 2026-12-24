# `schedule()` and `eval()` text: the worked forms

**Home of:** the forms stock and community scripts use for `schedule()` and `eval()` text beyond the rules, and what
pending text does at a mission change. **Not here:** the rules (`SKILL.md`, section 6); the return value and the third
argument (`commands.md`, section 5); counts of the forms in the corpus (`corpus-script-text-forms.md`).

## Names and values in the text

- **A name inside escaped quotes arrives as text,** a `$global`'s as much as a `%local`'s: `schedule("f(\"$g\");", 1)`
  calls `f` with the text `$g`, and `eval` text the same [R, 1.004, 1.000 and 1.003r]. Stock passes a global's
  **name** so on purpose: `schedule("trevorsCloneVehicle(\"$yellowHerc1\", ...);", ...)` (`WAR_Martian_Standoff.cs`),
  and `trevorsCloneVehicle(%globalVarName, ...)` builds new text from it, `schedule(%globalVarName @ " = " @ %clone @
  ";", 0)` (so `$yellowHerc1` is set to the clone's id) and `%path = %globalVarName @ "Path"` put bare into the
  `order` text (so `$yellowHerc1Path` is read when it runs) [S].
- **A name passed so works like a pointer to a `$global`,** read or written by text built from it:
  `eval("%v = " @ %name @ ";")` gives the global's value when the text runs. It never reaches a `%local`, which
  belongs to one call [R, 1.004, 1.000 and 1.003r].
- **A text value goes in inside escaped quotes, concatenated,** so that its spaces and commas stay one argument:
  `schedule("say(0," @ $playerId @ ", \"" @ %str @ "\");", 0.25);` (stock `CC2.cs`), `"repeatGeneralOrder(" @
  %playerId @ ", \"" @ %order @ "\"" @ ");"` (stock `missionStdLib.cs`), and a `$global` array indexed by a local's
  value, `"setPosition($Shockwave[\"" @ %team @ "\"], ...);"` (`Harvest_StdLib.cs`, `%team` holding `Red Team`) [S;
  C]. The `%local`'s value is fixed when the text is made; the `$global` named bare is read when it runs.
- **A path needs the escaped quotes too, though it has no space.** Pasted in bare, `MissionGroup/base` is one word divided
  by another: the function gets the result of that division instead of the path, with no message. Com. Sentinal's
  `DED_` maps lose their repeated attack orders so (`safetyNetAttack()`, 21 files) [C, read; by the
  language's rules, not run]:

  ```
  schedule("f(" @ %herc @ ", " @ $path @ ");", 5);          // wrong: f(8300, MissionGroup/base);
  schedule("f(" @ %herc @ ", \"" @ $path @ "\");", 5);      // right
  schedule("f(" @ %herc @ ", $path);", 5);                  // right: a $global named in the text is read when it runs
  ```
- **Eval text can build the name of a `%local`** (`eval("%r = %" @ %name @ ";")`) or of a dot-operator variable
  (`eval("%v." @ %field @ " = 4;")`) [R, 1.004, 1.000 and 1.003r; no script of the corpus builds a `%local`'s name].
- **Never build text from a player's words:** text built from a value that holds a quote runs what follows the quote.
  The value `x"); $hack = 1; f("y` set `$hack` [R, 1.004, 1.000 and 1.003r].
- **A syntax error in a text of about 950 characters or more can crash the game** [E, stock 1.004 source]: keep long
  generated texts free of syntax errors, or split them (`patterns.md` 8). A `schedule()` text stays under 768
  characters in any case (`SKILL.md`, section 6).

## Repeating checks

- **A repeating check is a function that schedules itself again, with a stop condition.** Only a server started from
  the command line clears pending schedules at a map change: stock `loadMission()` calls `flushConsoleScheduler()` only
  when `$CmdLineServer` is true (`stdlib.cs`; `SKILL.md` 2.1) [S]. On a hosted game a timer goes on into the next
  mission (below). Three forms stop it, and a fourth stops only a second copy:
  - a generation counter in a `$global`, which stale timers compare with the number they were given, and quit: Rock's
    `RocksRandomThoughts.cs`, `$RRTStartID`, the one script of the corpus that does it [C]; worked out in
    `patterns.md` 3;
  - `flushConsoleScheduler()` in `onMissionEnd()`, which cancels every pending schedule, the stock libraries' too
    (about 50 community maps, `patterns.md` 3) [C];
  - an empty definition of the function in `onMissionEnd()`, `function SwitchDoors() { }`: a pending call then does
    nothing, until the map script defines the real one at its next load (][)ull, `TDM_Conglomerate.cs`) [C].
  - a time stamp: the function stamps the time each round and quits when the last stamp is younger than half its
    interval, `if ($my_time != "") { if (getSimTime() - $my_time < 0.5 * $my_freq) return; } $my_time = getSimTime();`
    ([OF]Pincushion, SQCGen 4.0, `qcx::daemon()`) [C]. In a server script set the stamp to
    `""` just before the line that starts the timer on each map: a dedicated server sets the clock back at a map change,
    and an old stamp would then stop the timer (a proposal, not run).
- **Three stop conditions that do not stop it** [C, read; not run]:
  - "Does the same team still hold it?" A base lost and won back before the next round (90 s in `CnH_City_on_the_Edge.cs`,
    Orogogus, Kore and Buckaroo Banzai) then has two timers, and both pay. Use the generation counter.
  - No condition at all, in a timer that every new object starts again: the old one still runs, so Slade's rocks close in
    faster each time (`Rock Crusher.cs`). End the loop with its object.
  - `if (%v == false || %v == "") return;` on the vehicle ID it was given: the number never changes
    (`GSE_libMultiplayer.cs`, Mercurial and ShatteredStar). Write `if (!isObject(%v) || isGroupDestroyed(%v)) return;`.
- **A function that schedules itself again must pass on every argument.** `distCheck(%id1, %id2, %maxDist, %callBack,
  %time, %dir, %params)` in stock `cb3.cs` and `cd3.cs` leaves `%params` out of its own `schedule()` text, so from the
  second check on the function it calls back gets nothing: `cb3.cs`'s `escapeConvoy(%id)` no id [S]. An argument that
  may be empty goes in inside escaped quotes, `@ ", \"" @ %params @ "\");"`, and arrives as `""`; joined in bare it
  makes the text end in `,)`, a syntax error (`language-details.md`, "Forms that lose the rest of a file").
- **A text that names an object by its id can meet another object under that id:** ids of deleted objects are handed out
  again, across a mission change too: the first vehicle made in the next mission took a deleted wreck's id [R, 1.004,
  1.003r and 1.000] (`dot-operator-variables.md`, "How long it lasts"). The corpus guards a scheduled delete with
  `isObject()` inside the text (`patterns.md` 1) [C]; `isObject()` is True for whatever object then holds the id (a mark
  on the wreck tells them apart: the same section). A generation counter or a flush at the mission's end also stops such
  a text from running in the next mission.
- **A check made every few seconds sees a moving vehicle only where it is at that moment.** Make the radius larger
  than the distance covered between two checks, or let a small trigger at the point (across the road
  there: a trigger is for a small area, `patterns.md` 2) report the arrival (`trigger::onEnter`, no polling). Dolf Kooz's `checkConvoyArrive()` (`ovcStdlib.cs`, Over Run Convoy, 2000) schedules itself every
  `$OVendPointScheduleTime = 10;` s and walks `MissionGroup/Convoy` with `getNextObject()`, measuring `getDistance()`
  to `$endNav`; one vehicle within 200 m wins the round. His comment: "NOTE smaller disatnces may be missed by the
  routine as it is scheduled", the convoy moving "about 100M per 10 seconds?" [C]. The same library sets
  `$OVendPointRadius = 200;` under "how close the convoy needs to get", but the test is written `if ( %dist < 200 )`
  and no line reads the variable, so changing it changes nothing [C].

## Pending text at a mission change

- **On a dedicated server pending text is dropped at the load:** a `deleteObject` pending 20 s at
  `missionEndConditionMet()` neither ran nor stopped the next mission [R, 1.004, 1.003r and 1.000].
- **On a game hosted from a client (Create Game) pending text does not hold up the next load,** whatever is pending
  (one call far ahead, a self-scheduling chain, 40 calls). The next mission's `onMissionLoad()` runs in the same tick
  as `missionEndConditionMet()`, and the mission starts at the host's JOIN GAME. The pending text then runs in the next
  mission at its time, a chain goes on across the change, and the sim clock is not reset [R, retail 1.000 hosted].
  Not run: a pending text that touches the old mission's objects in the new one.
- Dolf Kooz stops his repeating `newAIOrder()` when the convoy is within 800 m of the end: "a scheduled event that has
  not occured, seems to keep the game from loading" (his comment over `convoyNearEndNav()`) [C]. The hosted run above
  saw no held load; what he saw may be his `newAIOrder()` running on into the next mission (a reading).
- Community scripts flush with `flushConsoleScheduler()` themselves: `MTC_Into_Thick_Air.cs` in its victory functions
  before the end ("Just the missionEnd stuff now"), the Post-Prometheus campaign's `ab4.cs` in `onMissionStart()` ("To
  prevent self-scheduling functions from ghosting over") and `ab6.cs` as its file loads, Rock's server admin in
  `OnMissionEnd()` [C].
