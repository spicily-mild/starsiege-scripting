# cs_lint.py: a checker for Starsiege `.cs` scripts

Version 1.5. Free to use and share; not to be sold. Compiled by mkhcybrids.

Starsiege (Dynamix, 1999) loads a script without checking it. A missing `;` near the top of a map script makes the
game print one line on the console and drop **the rest of the file**; a misspelt command, a callback with a wrong
name or a `%variable` with a typo in it print nothing at all, and the map just does not do what its script says.
`cs_lint.py` reads a script the way the game does and reports these things with the line they are on. It reads
scripts; it changes nothing and it does not start the game.

It knows the language of retail 1.000 to 1.004 and of the 2021 community exe (which prints `V 001.003r`), the 763
commands of the exe, the functions of the stock libraries (`stdlib.cs`, `missionStdLib.cs`, `multiplayerStdLib.cs`,
`DMstdLib.cs`, `CTFstdLib.cs` ...) and the stock string tags.

## What you need

- Python 3.7 or newer (python.org; on Windows tick "Add python.exe to PATH" in the installer). Nothing else: no
  packages. If Windows answers "Python was not found; run without arguments to install from the Microsoft Store",
  no Python is installed yet.
- This folder, kept together: `cs_lint.py` finds its tables beside it.

| file | what |
|---|---|
| `cs_lint.py` | the checker |
| `cs_lint.bat` | Windows: drag `.cs` files or a folder onto it |
| `cs_read.py` | the reading of a map: what the game loads in what order, and which definition of each function is in effect (`cs_lint.py` uses it; it also runs by itself: `python cs_read.py mymap.cs`). For the exact chain give it your game's unpacked `scripts.vol` with `--lib DIR`; without it, it assumes the stock start order and knows the stock libraries' functions by name only, and says so. A library that is not in the map's folder: `--lib MyLib.cs` |
| `mis_tree.py` | the object paths of a `.mis` (`python mis_tree.py mymap.mis`), with each object's position, rotation, script class, shape or interior file, and a trigger's box or sphere where its record holds them (`--plain`: paths and classes only) |
| `log_errors.py` | the error lines of a `console.log` after a run in the game |
| `cs_command_reference.csv`, `stock_functions.csv`, `cs_tags.txt` | the tables: the engine's commands, the stock libraries' functions (names only), the stock tags |
| `improved_names.csv` | the commands, callbacks and variables that Starsiege Improved adds to 1.004, each with how sure it is; for `--exe improved` |
| `cs_lint_demo.cs` | a script with a dozen mistakes in it, to try the checker on |
| `test_cs_lint.py` | the checker's own tests, to run after any change to `cs_lint.py`: `python test_cs_lint.py` must end with `OK` |

## Running it

Windows, no typing: drag one or more `.cs` files, or a folder of them, onto `cs_lint.bat`.

From a command line:

    python cs_lint.py mymap.cs
    python cs_lint.py mymap.cs --mis mymap.mis      (also checks the "MissionGroup/..." paths against the mission)
    python cs_lint.py multiplayer                    (every .cs in a folder)
    python cs_lint.py --help                         (the options)
    python cs_lint.py --rules                        (the rules)

Try it on the demo: `python cs_lint.py cs_lint_demo.cs` reports eleven warnings and one syntax error, such as

    cs_lint_demo.cs:12: W setTeam() matches the team's name text; IDSTR_TEAM_PURPLE without a * is the tag's number, which matches no team and leaves the object neutral. Write *IDSTR_TEAM_PURPLE [R, 1.004] [team-tag]
    cs_lint_demo.cs:25: W call to 'sayy', which is not an engine command or a function defined in the files given (did you mean 'say'?) [unknown-call]
    cs_lint_demo.cs:30: E syntax error: expected ')' but found ';'  (the engine drops this statement and everything after it in the file; nothing below it is checked: fix it and run the checker again) [syntax]
    1 file(s) checked, 1 with findings: 1 syntax error(s), 11 warning(s)

## In VS Code or VSCodium

The checker also comes as an editor extension, `starsiege-cs-lint-<version>.vsix`: in the editor open Extensions, click
`...` at the top of that panel, choose "Install from VSIX..." and pick the file. It carries this checker and its
tables, runs it on a script each time the script is saved, underlines every finding on its line and lists them in
the Problems panel, and colours the script language (the editor otherwise takes `.cs` for C#). Python is needed
all the same. Its own page, shown by the editor, has the commands and settings.

## Reading a finding

    file:line: E|W text [rule]

- **E** is a syntax error. The game prints `<file> Line: N - SYNTAX ERROR.`, runs the complete statements above the
  error and silently drops the statement it is in and everything below it. Only the first one of a file is reported,
  by the game and by the checker, and nothing below it is checked: fix it and run the checker again, until it
  reports no E. A chain or a nest holds 23 `if` conditions, each `else if` of
  a chain counting one deeper; the 24th (an `if` inside 23 others) is a syntax error [R, 1.004 and 1.000]: split a
  long `else if` chain into separate `if` blocks or functions.
- **W** is a warning: something the game accepts and that then does not do what it looks like. Most are mistakes; some
  are meant. Read each one.
- **[rule]** is the rule's name, for `--disable` and for telling someone which finding you mean.
- The marks inside a text say what the statement rests on: **[S]** the scripts shipped with the game, **[C]** community
  scripts that ran on real servers, **[R, 1.000]** seen in a game run on that exe (`1.003r` is the 2021 community exe),
  **[E]** read in the game's executable, which explains but is the weakest of the four.

The exit status is 1 when a file has a syntax error, otherwise 0 (warnings do not change it), and 2 for a wrong
command line.

## The usual situations

**"call to 'X', which is not an engine command or a function defined in the files given".** Either a typo (the
checker suggests a close known name when there is one, a slip of one letter included), or the function lives in a
file the checker has not seen. It reads the stock libraries and every file the script `exec()`s that is in the
script's own folder. For a library somewhere else:

    python cs_lint.py mymap.cs --lib path\to\OVStdLib.cs       (a file, a folder, or several --lib)

A finding can be given at another file's line than the file checked. `ondestroyed-steps` follows the map's chain as
`cs_read.py` reads it: a `vehicle::onDestroyed` in a library the map execs after `DMstdLib.cs` (in the map's folder,
or given with `--lib`) is the one in effect, and is reported at that library's line, once, whether the map, the
library or both are checked. A definition of the map that a later library replaces is not judged: only the one in
effect is. A library checked alone is checked on the chain of each script in its folder that execs it. A library that
was not checked itself is counted apart in the last line.

For commands that an add-on puts into the game (they are in no script), accept the names:

    python cs_lint.py myscript.cs --allow "String::*" --allow "OpenGL::*"

**A finding that is meant.** End the line with a comment that says why; the checker then passes that line's
warnings and counts them in its summary (a syntax error is never passed):

    function getDistance(%a, %b)    // cs_lint: ok, this map measures in grid squares

A rule you do not want at all: `--disable unknown-tag` (several: `--disable unknown-tag,redefined`). Only some
rules: `--only unknown-call`. A file that is wrong on purpose: a line `// cs_lint: skip-file` in it.

**A script for retail 1.000.** `--exe 1000` reports calls to the 79 commands retail 1.000 does not have (every
`ME::`, `LS::` and `Popup::` command among them; all but `ignorePlayer` and `LS::flushTypes`, which are 1.004's, came
with the 1.003 patch [E]). It accepts the
eight commands only 1.000 has: `LSCreate`, `LSRules`, `LSTextures`, `LSScript`, `LSApplyTextures`,
`LSApplyLandScape` and `LSEditor` (1.003 renamed each to `LS::Create`, `LS::Rules` ...) and `MissionEditor` (dropped
in 1.003). Without `--exe 1000` a call to one of those eight is reported, with its 1.003 name where it has one.

**A script for Starsiege Improved (SlopSiege).** Starsiege Improved is a newer build made from 1.004, which will probably be
released as SlopSiege (`--exe slopsiege` means the same). It adds commands
(`String::Replace`, `getWord`, `round`, `Loadout::load` ...). Say so:

    python cs_lint.py mymap.cs --exe improved

The rules for 1.004 still hold (where Improved mended a fault, the finding says so), the added commands are known, and the number of their arguments is checked where it is
known. A function of your own with the name of one of them (many maps have a `round()`) is reported by
`shadows-command`, as for any command. Without the option a call to one of them is reported as an unknown command, and the finding says that only
Starsiege Improved has it. The names are in `improved_names.csv`; without that file `--exe improved` says so and stops.

A script for both games asks first whether the command is there. The checker sees that the call is never reached on
the stock game, and passes it without the option too:

    if (isFunction("String::Replace"))
       %name = String::Replace(%name, "_", " ");

It knows these forms, and only these: the test itself, or a variable that the file sets by nothing but such a test
(`$improved = isFunction("String::Replace");`), as the condition of an `if` or `while` or a part of it (`!`, `&&`, `||`,
`== true`, `== false`, brackets), the `else` of the opposite test, and everything after
`if (!isFunction("String::Replace")) return;` in that block. A function that you define for the stock game only, inside
`if (!isFunction("round")) { ... }`, is not reported by `shadows-command`. The name asked for has to be one of the
added commands; which one does not matter to the checker. It does not look from one function into another: a
function that is only ever called behind the test is still reported (put the test into it, or end the line with
`// cs_lint: ok`). On the stock game `isFunction` itself is unknown: the console shows one line,
`isFunction: Unknown command.`, for each time it is asked, and the answer is False.

**More.** `--strict` adds three style-level rules (`mission-log`, `extra-args`, `file-locals`). `--json` prints
everything the checker read (functions, calls, findings) for another program.

## What it does not tell you

- That the script does what you want. A script that passes has correct syntax, real names and none of the known
  traps; how it plays is seen only in the game. After a run, `python log_errors.py console.log` lists the errors
  the game printed (`$Console::logMode = 1;` makes the game write that file).
- Anything below the first syntax error of a file. (The game defines nothing of the statement or function that holds
  the error; the checker still checks that function's lines above the error.)
- What is inside text that is put together while the game runs (`eval("f" @ %n @ "();")`), beyond whether its last
  typed piece ends in `;`.
- Files in the older console form (`set X y`, the terrain editor's scripts): reported as such and not checked.

## How it was checked

- **Against the game:** each form the parser refuses was run in the game, and the rules marked [R] come from game
  runs.
- **Against the stock scripts:** the 130 loose scripts of the retail 1.000 disc give 1 syntax error (`cin_CE.cs`
  line 106, a function whose first line was commented out) and 79 warnings, each read by hand. They are Dynamix's
  own slips, such as a call to `iSafe` for `isSafe` in `HA2.cs`. Without the tag list (`cs_tags.txt`) it is 41
  warnings: 38 of the 79 are tags that no stock string table defines.
- **Against the community's scripts:** each rule was counted over about 4,700 stock and community scripts. A rule
  that fired on many working scripts was taken as a wrong rule, not as wrong scripts.

Written with an AI assistant; tested on Linux, not yet on Windows.

## If it is wrong

It will be, somewhere: please say so. What helps most: the line the checker printed (with its `[rule]`), the script
or the lines around the finding, the game version (1.000, 1.003, 1.004, the 2021 exe), and what the game really
did with that line. A script that works in the game and gets a warning is as useful to hear about as a mistake the
checker missed.

## Adding or changing a rule

`cs_lint.py` is one file in three parts, named in its first lines: the word lists, the rules, the machinery (the
reader of the script language, the tables, the command line). To change what the checker knows or says, the first
two parts are enough. After any change run `python test_cs_lint.py`: it must end with `OK`.

**A word the game knows and the checker does not.** Part 1 holds them as plain lists, in lower case: `ORDERS` (the
`order()` keywords and what each takes after it), `EVENTS` (the callbacks the engine calls, per kind of object),
`VEH_IDS` (the vehicle ids of each class, for a mod that adds vehicles), `MAY_BE_REDEFINED` (commands a script may
define again without a finding). Type the word into its list. Command names, library functions and tags are not in
`cs_lint.py`: a command is a row of `cs_command_reference.csv`, a library function a row of `stock_functions.csv`, a
tag a line of `cs_tags.txt`.

**The text of a finding.** Every finding ends with its rule's name in brackets. Search `cs_lint.py` for that name: it
stands in a line that begins `@rule(`, and the function under that line is the whole rule, its text included. The
short description in the `@rule` line is also in the table at the end of this manual; change both (a test compares
them).

**A new rule** is a function with an `@rule` line above it, put anywhere in Part 2. It is handed the script as `s`
and gives back each finding as `yield line, text`:

    @rule('long-hud-timer', 'W', "setHudTimer with more than an hour")
    def long_hud_timer(s):
        for c in calls_to(s.calls, 'setHudTimer'):
            secs = arg_number(c, 0)                # the first argument, when it is typed as a whole number
            if isinstance(secs, int) and secs > 3600:
                yield c['line'], "setHudTimer(%d ...): more than an hour" % secs

A rule can also search the text. `s.masked` is the script with comments and the insides of strings blanked out, so
what is found there is code:

    @rule('quit-in-script', 'W', "quit() in a script")
    def quit_in_script(s):
        for line, m in find(s.masked, r'\bquit\s*\('):
            yield line, "quit() ends the game for whoever runs this script"

| a rule can look at | what it is |
|---|---|
| `s.functions` | the functions the script defines: `f['name']`, `f['params']`, `f['line']` |
| `s.calls` | every call: `c['name']`, `c['line']`, `c['argc']` (how many arguments), `c['fn']` (the function it stands in) |
| `s.typed_calls` | the same without the calls found inside `schedule()` and `eval()` text |
| `calls_to(s.calls, 'name', ...)` | the calls to these names (upper and lower case do not matter) |
| `arg_word(c, 1)`, `arg_number(c, 0)` | an argument of a call (counted from 0) when it is typed as one word or quoted text, or as a whole number; otherwise `None` |
| `s.code`, `s.masked`, `s.lines` | the text with comments blanked; with string insides blanked too; the lines as typed |
| `find(s.masked, pattern)` | every place a pattern (a Python regular expression) matches: `(line, match)` |
| `s.known.commands`, `s.known.functions`, `s.known.tags` | the engine's commands, every function of the libraries and the files checked, the tags (names in lower case) |
| `s.facts` | everything else the parser noted: `['strings']`, `['taguses']`, `['datablocks']`, `['error']` |

The class `Script` in Part 3 lists all of it. Two more words can stand in the `@rule` line: `strict=True` (reported
only with `--strict`) and `parse=True` (the rule needs nothing but the script's own text, so other tools that only
read a text get it too).

Then: add the rule's row to the table below (a test asks for it), add a test to `test_cs_lint.py` (one small script
that must give the finding and one that must not; `test_a_rule_can_be_added` there is this section's example), and
run the tests. A rule that stops with an error is named on the screen with the line it stopped at, and the other
rules still report.

Say in a finding's text what it rests on ([S], [C], [R, version], [E]), and count a new rule over real scripts before
trusting it: a rule that fires on many working scripts is a wrong rule.

## Versions

- **1.5** Five new rules for faults the game gives no message for: `timer-zero` (a function that schedules itself with
  0 seconds), `text-too-long` (a `schedule()` text or an `echo()` line longer than the game has room for), `unset-flag`,
  `master-address` (for a `master.cs`) and `kick-in-onremove`. `trace();` is no longer reported. `dat_lint.py` reports a
  vehicle id outside 1 to 255 and more than 12 mount points.
- **1.4** `--exe improved` (or `--exe slopsiege`) for scripts written for Starsiege Improved, with its table `improved_names.csv`. For the
  other builds a call to one of its commands is reported with a word that only Improved has it, and not at all behind the
  test `if (isFunction("NAME"))`.
- **1.3** `ondestroyed-steps` follows the map's chain as `cs_read.py` reads it and
  judges only the `vehicle::onDestroyed` in effect: one in a library exec'd after `DMstdLib.cs` is reported at the
  library's line, and a definition of the map that a later library replaces is no longer reported. A library that is
  not checked itself but holds such a finding is printed with it and counted apart in the last line (in `--json` its
  entry has `"library": true`). `cs_read.py` lists every engine callback (`turret::onAttacked` was missing) and
  takes `--lib FILE.cs`. `mis_tree.py` prints each object's position, rotation, script class, file, team bits and a
  trigger's volume; it reads maps with a magnet or another rare class (it listed only the first line of them), says so
  when it cannot read a map, and `--twice` lists the objects that share a path. New rule `team-in-text`: `schedule("f(" @
  %team @ ");", 5);` with a team's name in `%team` runs as `f(Blue Team);`, a syntax error. New rules `no-effect`, `timer-args` (a repeating function that loses one of its
  arguments), `pilot-timer` (`setPilotId()` on a timer takes memory each time) and `player-2048` (a test for 2048 that
  never fits an AI).
- **1.2** A finding says what to write instead: a syntax error caused by a form of another language (`$a[i][j]`,
  `$=`, `?:`, `SPC`) names it; an `order()` switch or `Speed` with no value says what the game does with it; a
  replaced library callback quotes the library's own comment over it; names are printed as the stock scripts spell
  them. `--exe 1000` accepts the eight commands only retail 1.000 has (`LSCreate` ... `MissionEditor`); without it a
  call to one of them is reported with its 1.003 name. A short misspelt name (`ehco`, `sya`) gets a "did you mean".
  Script text put together with `@` for `schedule()` or `eval()` is reported when its last typed piece does not end
  in `;`. A bare `Formation` order is no longer reported (stock scripts use it). The function that holds a file's
  syntax error is no longer counted as defined (the game drops it); its calls above the error are still checked. The
  pilot-id finding states 1.004 first, and the findings of the game-behaviour rules say what they rest on. Findings
  use the M.I.B. tutorial's words, player ID and vehicle ID.
- **1.1** The extension for VS Code and VSCodium. The same checker laid out again, so that a rule can be added or
  changed by someone who is not a programmer: one function for each rule, the word lists first, this manual's
  "Adding or changing a rule", and the tests in the folder. It reports what 1.0 reported, line for line, over about
  4,700 stock and community scripts.
- **1.0** The first release.

## The rules

| rule | level | reports |
|---|---|---|
| `syntax` | E | the first syntax error of the file: the game runs what is above it and drops the rest |
| `trailing-chars` | W | up to three characters at the very end that do not parse (left by .vol extractors) |
| `old-console-form` | W | a file in the older console form (set X y), which this checker does not read |
| `block-comment` | W | /* is not a comment in this language |
| `assign-in-if` | W | = where == was meant, as an if condition |
| `single-colon` | W | a function name with one ':' where '::' was meant |
| `global-param` | W | a $global as a function parameter |
| `unset-local` | W | a %local that is read but never set in its function (it is empty) |
| `bare-local` | W | a bare word in a comparison or sum where the function has a %local of that name (the % left out) |
| `redefined` | W | a function defined twice in one file: the later one replaces the earlier |
| `shadows-command` | W | a script function with the name of an engine command replaces the command |
| `unknown-call` | W | a call to a name that is no engine command and no function of the files given |
| `dot-call` | W | %x.f(...) calls dot_op_f(%x, ...), and no dot_op_f is defined |
| `class-not-call` | W | 'echo hello;' declares an object, it calls nothing |
| `library-not-loaded` | W | a call to a stock library function whose library this map does not exec |
| `arg-count` | W | an engine command called with too few or too many arguments |
| `not-in-1000` | W | with --exe 1000: a command that retail 1.000 does not have |
| `unknown-tag` | W | an IDxxx tag that no string table defines |
| `unknown-event` | W | a callback name the engine never calls (vehicle::onKilled) |
| `team-tag` | W | a team tag the wrong way round: getTeam/setTeam take *IDSTR_TEAM_RED, say() the bare tag |
| `getteam-compare` | W | getTeam(%a == %b): the bracket closes in the wrong place |
| `getteam-path` | W | getTeam() of a path string reads Neutral: give it the object's id |
| `order-keyword` | W | order() with a keyword the engine does not know |
| `order-value` | W | order() keyword without the value it needs |
| `order-bool` | W | order() switch given something other than true/on/set (1 means off) |
| `order-speed` | W | order Speed with a value other than low, medium, high |
| `bind-words` | W | bindAction/bindCommand with words the game's parser refuses |
| `script-text` | W | script text passed to schedule() or eval() that does not parse or does not end in ';' |
| `team-in-text` | W | a team's name put into script text without quotes: it has a space in it |
| `schedule-local` | W | a %local named inside schedule() text: it is empty when the text runs |
| `timer-args` | W | a function that schedules itself again without one of its arguments: it is empty from then on |
| `timer-zero` | W | a function that schedules itself again with 0 seconds: the game hangs |
| `text-too-long` | W | a schedule() text of 768 characters or more, or an echo() line of more than 500 |
| `unset-flag` | W | $Client::InMapView or $Client::InCommandMenu compared with false: not true while it is unset |
| `master-address` | W | a $Inet::Master address without IP: in front, or a gap in the numbers |
| `kick-in-onremove` | W | kick() or ban() directly inside player::onRemove: it can crash the server |
| `no-return-value` | W | the value of setPilotId() or order() is used: they return nothing |
| `pilot-timer` | W | setPilotId() again and again on the same vehicle by a function on a timer: each call leaks memory |
| `no-effect` | W | a registered command that does nothing in the game (nightVision, playVoice, goto) |
| `pilot-id` | W | a pilot id of 1-15 (the campaign roster's, empty in multiplayer: no pilot on 1.004) |
| `pilot-fields` | W | a Pilot block that leaves out one of its ten fields (it holds whatever was in memory) |
| `vehicle-id` | W | newObject with a vehicle id that the stock data do not define for that class (ends the server) |
| `newobject-drone` | W | newObject with the class Drone makes nothing |
| `newobject-args` | W | newObject of a vehicle with arguments after the id makes nothing |
| `shape-file` | W | a .dis in a StaticShape or a .dts in a StaticInterior (ends the server) |
| `remoteeval-long` | W | a remoteEval text argument over 255 characters is cut |
| `late-handler` | W | a <name>::vehicle::onX handler defined after the vehicle can exist |
| `trigger-handler` | W | a <name>::trigger:: handler for a trigger made by newObject: never called |
| `rename-handler` | W | renameObject() does not give a vehicle the new name's handlers |
| `guard-new-marker` | W | a Guard order on a nav marker made in the same function (the AI goes to 0,0) |
| `dot-unset-entry` | W | $a[i].x where no entry of $a is ever given a value |
| `dot-number-entry` | W | $a[i].x where the entries hold small numbers, not object ids |
| `ondestroyed-steps` | W | a deathmatch map's vehicle::onDestroyed without DMstdLib's log and death message |
| `callback-replaced` | W | a map's callback that drops everything the library's definition did |
| `mission-log` | W | with --strict: a map's callback that leaves out only the library's mission-log call |
| `scoreboard-function` | W | a scoreboard column that names a function nobody defines |
| `player-2048` | W | vehicleIdToPlayerNum() compared with 2048: it gives 0 for an AI, never 2048 |
| `scoreboard-timer` | W | a function that rebuilds the scoreboard on a timer |
| `vehicles-kept` | W | a multiplayer script that makes vehicles and never removes them |
| `vehicle-unplaced` | W | a vehicle made by newObject that the file never places (it starts at 0,0,0) |
| `position-same-tick` | W | getPosition of a vehicle in the tick it was made and placed reads 0,0,0 |
| `exec-written-file` | W | exec of a file the script itself writes, with no appendSearchPath() |
| `team-hit-penalty` | W | $teamHittingPenalty is never read ($enableTeamHittingPenalty is) |
| `createserver` | W | createServer() makes no server in 1.004 |
| `client-only` | W | a client-only command in a map or server script |
| `mission-path` | W | a "MissionGroup/..." path that is not in the mission file |
| `mis-unreadable` | W | the mission file could not be read |
| `extra-args` | W | with --strict: more arguments than the script function declares |
| `file-locals` | W | with --strict: %locals used outside every function |
