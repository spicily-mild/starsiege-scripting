# Fixing a Starsiege script that misbehaves

For anyone (person or AI) handed a `.cs` file that "does nothing" or does the wrong thing. A point with no tag is
settled knowledge of the game; the tags: **[S]** the stock scripts; **[C]** community scripts and documents, credited;
**[R]** seen in a game run, with its exe version; **[E]** read in the exe (explains, never overrules the others). Real
examples come from the stock and released community scripts.

## 1. The first five minutes

1. **Run the checker:** `python3 -I scripts/cs_lint.py file.cs` (add `--mis map.mis` to check object paths). Fix every
   `E` line first: one syntax error removes the statement it is in **and everything after it in the file** [R, 1.003r
   and 1.000].
2. **Look in the game's console.** Enable it by clicking the small white mark under the decimal point of the version
   number on the main menu (Console Basics, Gen. Raven [M.I.B.] [C]) or with `Console::enable(true);` in `autoexec.cs`
   (the stock `console.cs` calls `Console::enable(false);` at start-up and
   `true` only for a command-line server [S]). Go to Multiplayer, Create Game, pick the map: **the map's `.cs` runs the moment
   it is picked** [R, 1.004], so `~` shows `<file> Line: N - SYNTAX ERROR.` at once (M.I.B. tutorial ch. 13 [C]).
3. **Keep the console text:** `$Console::logMode = 1;` writes everything the console prints to `console.log` in the game
   folder [R, 1.004]. At the top of a map script it logs from the moment the map is picked; to log from the first moment of
   start-up, put it at the top of a loose copy of `console.cs` in the launch folder (a loose `.cs` overrides the one in the
   volume).
4. **After changing a file while the game runs:** go back to the main menu and press Multiplayer again; re-entering Create
   Game only refreshes the list [R, 1.004]. If the console says `exec: invalid script file <name>.` the game cannot read the
   file: do not start the server (the mission loads empty and the game can freeze) [R, 1.004].
5. **Look the command up before blaming it:** the skill's `references/corpus-usage.md` has a card per command, showing
   how Dynamix and the community call it.

## 2. What the game does with a mistake (mostly: nothing you can see)

| mistake | what happens | real example |
|---|---|---|
| a command name misspelt | `Unknown command`, returns `False`, the script carries on | stock `HA2.cs` line 461 calls `iSafe(` for `isSafe(` [S] |
| a callback name wrong | it is never called; no message | stock `HA1.cs` line 605: `patrolA::vehicle:onAttacked` (one colon) [S]. Capitals do **not** matter: `PLAYer::OnADd` is `player::onAdd` |
| a variable name misspelt | it reads as empty text | OVStdLib 3.51 says `$GameMessageCannel` twice and `%OVnVeh` for `$OVnVeh` [C] |
| a parameter used under another name | empty | the M.I.B. tutorial's ch. 7 example declares `(%destroyed, %destroyer)` and then uses `%attacker` [C]. Parameter names are free; their order is what counts |
| `=` where `==` was meant | an assignment; the condition is the assigned value | stock campaign scripts do it four times, twice each in `CA1.cs` and `CA2.cs` (`if( missionObjective3.status = *IDSTR_OBJ_ACTIVE )`) [S] |
| a bracket or parenthesis missing | syntax error: the rest of the file is gone | community `iai` `Bike.cs` line 3: `return(newObject(%objname,Tank,138);` [C] |
| a comma before a call's `)`, a `;;`, `if (...);`, a `{ }` block left at file scope | syntax error: the rest of the file is gone [R, 1.003r and 1.000] | community `FlyerPack` (M.I.B. downloads) `datFlyer_kn_bans.cs` line 95 `defaultMountables( 100 , 200, 802, 926, 412, 0, );` [C]; stock `cin_CE.cs` line 106, a body whose `function` line is commented out [S] |
| a command written without brackets, `echo hello;` | `Unknown class echo`: it declares an object, and the file goes on [R, 1.003r and 1.000] | the checker warns |
| `;` missing inside `schedule()` / `eval()` / `remoteEval()` text | the text is script: a call in it needs its `;` inside the quotes | 941 of 942 stock `schedule` texts end with `;` [S] |
| a `%local` named inside the quotes of `schedule()` text | it is **empty** when the text runs (the function that scheduled it has ended); inside escaped quotes it is the literal text `%local`. Concatenate the value: `schedule("deleteObject(" @ %wreck @ ");", 5);` (a concatenated text value goes inside `\"` or single quotes in the text: `schedule("say(0, 1, \"" @ %msg @ "\");", 1);`). A `$global` named inside is read when the text runs | [R, 1.003r]; the M.I.B. tutorial ch. 6 [C]. Stock `ca3.cs` (`schedule("order($cybrid.guard, Attack, %who);", 3.0);`) [S] and 378 calls in 82 community scripts leave the local inside, so for them it is empty when the text runs |
| a library callback defined again in the map | the map's version replaces the library's: death messages, scoring or pads stop | copy the body of the definition it replaces, the last one on the chain (for a DM map `DMstdLib.cs`'s `vehicle::onDestroyed`), into the map's own. SKILL.md 2.2 puts the copy first and the additions below it; the M.I.B. tutorial, ch. 8 [C], and stock `WAR_Martian_Standoff.cs` [S] put the map's own code first and the library's lines below it ("// left over from missionStdLib.cs"). Both orders keep the death messages. |
| a script function named like an engine command | it replaces the command for every script loaded afterwards | deliberate in stock `WAR_Martian_Standoff.cs` (`getKills`, `getTeamKills` for the scoreboard) [S]; a bug when unintended. A map's own column needs no engine name: the board calls whatever function `$ScoreBoard::PlayerColumnFunctionN` names (Gen. Raven's `getCredits`, `getAllKills` [C]). A replaced `getKills` stays for every later map; `deleteFunctions("getKills")` then deletes the engine command too (`getKills: Unknown command.`) [R, 1.004 and 1.000], for the rest of that server process: a restarted server has the command again [R, 1.000] |
| a loop whose counter never moves | the game hangs | Console Stuff v1.6, "Ban Inviso Predators": `while(%i<%C)` without `%i++` [C] |
| a player-only command given an AI vehicle | nothing, or the wrong player | `playerManager::vehicleIdToPlayerNum` returns 0 (false) for an AI: test `if (%player != 0)` first; the stock WAR map does [S] |
| `%destroyer` trusted in `vehicle::onDestroyed` | it is the vehicle's last attacker; when nothing had hit it (a script's `damageObject()` or negative `healObject()`, a player leaving, or a player changing Hercs undamaged) no other vehicle is named: `%destroyer` is the destroyed vehicle itself and the death message reads like a leave [R, 1.000 for the script kills and the leave] | test `%destroyer != %destroyed` (stock `DMstdLib.cs`) and `playerManager::vehicleIdToPlayerNum(%destroyer) != 0` before crediting a player [S; R, 1.000] |
| `messageBox()` used for instructions during play | while the box was open, the player's throttle keys did not reach the vehicle; before it and after Enter closed it they did [R, 1.003r and 1.004]. Not run: a box opened at the join (`player::onAdd`), while the player is in the wait room | use `say()` chat lines for instructions; stock uses the box for the team-kill warning and for the end of a match [S] |
| (not a script fault) AI pilots react more and more slowly on a server that has run long | the ghost-object build-up: the pilot values do not change, but the loop that runs them is overwhelmed; servers are reset about hourly. Do not chase it in the `Pilot` block | a rule of the game |
| a new map made by copying a terrain volume | wrong: a map is a `.mis` and a `.cs` of its own name; never change or copy a `.ted.vol` | a rule of the game |
| a file in the old console form checked as a script | not an error: `ted.vol`'s scripts use command words with space-separated arguments | 38 files in `ted.vol` [S] |

More mistakes in the shipped game scripts, for calibration [S]: misspelt commands (`killChanel`, `dbehco`, `iSafe`), a misspelt order (`HoldPosision`), `Speed` values `meduim` and `slow`, `Formation` and `ShutDown` orders with no value, a single-colon handler name (`…::vehicle:onAttacked`), `if (x.status = …)`, `%local` inside scheduled text, a parameter declared as `%wave` and used as `%wav`, `setTeam(x, IDSTR_TEAM_RED)` without the star, and a commented-out `function` line that left its `{ … }` body behind and cut off the rest of the file.

## 3. Narrowing a fault down

- Put `echo("reached A");` lines through the function and read the console: the last one printed is just before the fault.
- Try single commands live. In the console, `focusServer();` first lets commands run on your own server;
  `focusClient();` afterwards, or chat and the F-keys stop working (Console Basics, Gen. Raven [M.I.B.] [C]). A whole
  function can be redefined by typing it on one line.
- When script text is built for `schedule` or `eval` (above all when the two are combined, or `$globals` are involved, where the syntax
  and the concatenation get confusing), put the text in a variable and `echo` it before using it, so the console
  shows exactly what the game will run.
- Compare with a script that works: the stock map closest to yours, or the community script the idea came from.
  Where two versions of a script differ, the one with fewer mistakes is the better guide.
- Still unclear: ask an experienced scripter, then test it in the game, one new thing per run. A run is one
  observation, with its conditions and exe version written down.

## 4. Getting more into the log

The console and `console.log` show only what scripts print and what commands report; nothing here reaches below
the script level. Ordered by how sure each is.

| method | what it adds | basis |
|---|---|---|
| `$Console::logMode = 1;` at the top of a loose `console.cs` | the whole session from the first script | [R, 1.004] |
| `echo(...)`, and `fileWrite("name.txt", append, text);` for a file of your own | your own lines, kept apart from the log (`console.log` itself is appended to across launches) | [R, 1.004] |
| a loose copy of a stock library (`missionStdLib.cs`, `DMstdLib.cs`, `stdlib.cs`) with an `echo` as the first line of each callback and function | every call the game makes into script, with its arguments and order | follows from "a loose file beats a volume"; done on a client, where it logged every load and every call into script [R, 1.003r] |
| `export("$pattern*", "file.cs");` | every global matching the pattern, written to a file as script: a snapshot of state at that moment | [S] `export("$pref::*","defaultPrefs.cs")`; 63 community files |
| `getCurrentTime()`, `getTime()`, `getSimTime()` in the echoed text | a time on each line; `getSimTime()` has fractions, `getCurrentTime()` whole seconds [R, 1.003r and 1.000] | [S] / [C] (52 and 10 community files) |
| `$Console::printLevel` raised, for the `dbecho(level, ...)` lines Dynamix left in | stock debug text: 233 `dbecho` calls, mostly in campaign missions (`dbecho($LEVEL, "onMissionStart(" ...`), and `checkDistance` in `missionStdLib.cs` at levels 3 and 5 | [S] the calls; [C] `VirtualHud.cs` sets `$console::printlevel` to 0 and 1; the level that shows them is not tested |
| `dumpDamage(%vehicle);` | a vehicle's damage state: the armor total and each part (`Armor ... 10000/10000`), the armor's name; nothing for a wreck. One line per damage part, in the order the vehicle's data built them: `<part>: <health %> (<health>/<max>)`, and for a part that carries armor `, armor: <armor %> (<armor>/<limit>)`; `<part>` is its string tag, else its shape node's name, else `unknown` [E]. Retail 1.000 prints each armor maximum one higher than 1.003r and 1.004 (`1000/1000` against `999/999`), damage values the same [R] | [S] one stock call; [R, 1.003r and 1.000] |
| counting objects from script: walk a group with `getNextObject`, or sweep ids with `getObjectName(%i)` | how many named objects exist; what is left after a mission change (`isObject` on stored ids, the member count of MissionCleanup, the ids new objects get). A `getNextObject` walk over one map's group array never ended and hung the server [R, 1.004-based server]: where the script keeps its vehicles in slot arrays, read those with `isObject()` instead | [C] Orogogus `MercsIncMarsA.cs`, {GotLag?} `GLUtil.cs`; leftovers counted this way [R, 1.003r and 1.000] (`servers-and-lifecycle.md`, section 3) |
| `$Console::updateMetrics = true;` on a client | the polygon counters `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` hold numbers | [R, retail 1.000 and 1.003r clients] |
| commands the 1.004 exe registers that no script in the corpus calls: `showMem`, `netStats`, `logPacketStats`, `listVolumes`, `inspectObject`, `listHostilities`, `exportFunctions`, `toggleFPS`, `trace`, `debug`; the variable `Console::logBufferEnabled` | unknown: only the names are known (`listObjects()`, also uncalled, lists the client's top-level objects [R, 1.003r]). `playerList()` is called in 3 community files | [E] names only; try one at a time in the console, `trace` and `debug` last |
