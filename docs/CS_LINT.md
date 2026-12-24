# cs_lint.py: a checker for Starsiege `.cs` scripts

Version 1.9. Free to use and share; not to be sold. Compiled by mkhcybrids.

Starsiege (Dynamix, 1999) loads a script without checking it. A missing `;` near the top of a map script makes the
game print one line on the console and drop **the rest of the file**. A misspelt command prints `NAME: Unknown
command.`, but only when its line runs, and only to who looks at the console. A callback with a wrong name or a
`%variable` with a typo in it prints nothing at all, and the map just does not do what its script says.
`cs_lint.py` reads a script the way the game does and reports these things with the line they are on. It reads
scripts; it never changes your file and it does not start the game. On request it writes a repaired copy
([Repairs](#repairs-the-checker-can-make)).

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
| `mis_tree.py` | the object paths of a `.mis` (`python mis_tree.py mymap.mis`), with each object's position, rotation, script class, shape or interior file, the team of a building or turret, and a trigger's box or sphere where its record holds them (`--plain`: paths and classes only) |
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
    python cs_lint.py --fixes mymap.cs               (what it can repair for certain; changes nothing)
    python cs_lint.py --fix mymap.cs                 (writes a repaired copy, mymap_fixed.cs)
    python cs_lint.py --own-callback player::onAdd mymap.cs     (the library's function, ready to paste into your map)
    python cs_lint.py --help                         (the options)
    python cs_lint.py --rules                        (the rules)

A folder of 300 scripts takes about half a minute.

Try it on the demo: `python cs_lint.py cs_lint_demo.cs` reports eleven warnings and one syntax error, such as

    cs_lint_demo.cs:12: W setTeam() matches the team's name text; IDSTR_TEAM_PURPLE without a * is the tag's number, which matches no team and leaves the object neutral. Write *IDSTR_TEAM_PURPLE [R, 1.004] [team-tag]
    cs_lint_demo.cs:25: W call to 'sayy', which is not an engine command or a function defined in the files given (did you mean 'say'?) [unknown-call]
    cs_lint_demo.cs:30: E syntax error: expected ')' but found ';'  (the engine drops this statement and everything after it in the file; nothing below it is checked: fix it and run the checker again) [syntax]
    1 file(s) checked, 1 with findings: 1 syntax error(s), 11 warning(s)

## Repairs the checker can make

Some mistakes have only one right form: a comma before the closing bracket, `If` for `if`, a slanted quote from a word
processor. For these the checker can show the repair, and make it in a copy.

1. See what it would do. Nothing is changed:

       python cs_lint.py --fixes mymap.cs

   It prints the line, the old text and the new text:

       mymap.cs:12: [team-tag]
             12 old: setTeam($guard, IDSTR_TEAM_PURPLE);
                new: setTeam($guard, *IDSTR_TEAM_PURPLE);

   Below a syntax error the checker cannot read on until that error is repaired. So `--fix` may make more repairs than `--fixes`
   showed; it lists every one.

2. Have the copy written:

       python cs_lint.py --fix mymap.cs

   The copy is `mymap_fixed.cs`, beside your file. **Your own file is never changed**, and no other file is written over.
3. Read the changes and run the checker on the copy. Then give the copy the name of the map: a map's `.cs` must have the
   same name as its `.mis`. To undo it, go back to your own file.

A repair is offered only when the script itself shows the one right form. Each is tried first: the finding has to be gone,
and no new one may come up (what the checker finds below a repaired syntax error was there before, only unseen). Whatever needs your word is left to you: a misspelt name, a missing value, a `%word` in
`schedule()` text that may need quotes. A repair can wake up a line that never worked, for example a callback whose name
had one `:` too few. So test the map.

| finding | the repair |
|---|---|
| `syntax`: a slanted quote | straight quotes, when it is plain where the text ends |
| `syntax`: `If`, `Function`, `Return` | lower case |
| `syntax`: `say(0, 1, "x", );` | the last comma goes |
| `syntax`: `echo(1);;` or `};` after a function | the extra `;` goes |
| `syntax`: no `;` at the end of a line, or before a `}` | the `;` |
| `syntax`: `exec("x.cs";` | the `)`, when the line has no other bracket |
| `syntax`: a function without its last `}` | the `}`, when the function has no other `{` in it |
| `syntax`: `.5`, `++%i;`, `$a[1][2]`, `%a SPC %b`, `/* ... */` | `0.5`, `%i++;` (not where the value is used, as in `$x = ++%i;`), `$a[1, 2]`, `%a @ " " @ %b`, `//` in front of each line |
| `trailing-chars`, `block-comment` | the stray characters go; `//` |
| `assign-in-if` | `==`, when one plain value stands behind the `=` |
| `single-colon` | `::`, when that gives the name of a callback and the function would not push a library's aside |
| `team-tag`, `getteam-compare`, `getteam-path` | the `*`, the bracket, `getObjectId()` |
| `script-text`, `team-in-text` | the `;` at the end of the text; the quotes round the team's name |
| `schedule-local` | `"f(" @ %x @ ");"`, when `%x` is a number or an ID, or stands inside quotes of its own |
| `pilot-fields` | `orderFreq = 2.0;`, when only that line is missing. 2.0 is what the pilots in stock `WAR_Martian_Standoff.cs` have [S]; no run and no reading of the game has shown that the value does anything |
| `unset-flag`, `player-2048`, `posted-value`, `master-address`, `team-hit-penalty` | the form the finding names |

For another program: `--fixes --json` prints the same as data. In Python, `cs_lint.fixes(cs_lint.loaded("mymap.cs"))` returns it.

## Your own version of a library's callback

A map that defines `vehicle::onDestroyed()` puts its function in the place of the library's. What the library did (the death
messages, for one) then no longer happens. The way the stock maps and the community do it: copy the library's function into the map,
then add your own lines. This prints the function to copy:

    python cs_lint.py --own-callback vehicle::onDestroyed mymap.cs

It is the one your map would replace, found by following the files your map loads: the last definition wins. A comment says
which file it is from, and a line marks the place for your own code. Paste it at the end of your map's `.cs`. If your map has the
function already, the checker says so, with the line, and prints the library's to compare.

The text of the stock libraries has to be at hand: unpack your game's `scripts.vol` and name the folder with `--lib DIR`, and
your game's `multiplayer` folder with a second `--lib` when the map is not in it. In Python: `cs_lint.own_callback(cs_lint.loaded("mymap.cs"), "vehicle::onDestroyed")`.

## In VS Code or VSCodium

The checker also comes as an editor extension, `starsiege-cs-lint-<version>.vsix`: in the editor open Extensions, click
`...` at the top of that panel, choose "Install from VSIX..." and pick the file. It carries this checker and its
tables, runs it on a script each time the script is saved, underlines every finding on its line and lists them in
the Problems panel, and colours the script language (the editor otherwise takes `.cs` for C#). Python is needed
all the same. Its own page, shown by the editor, has the commands and settings.

## Reading a finding

    file:line: E|W|N text [rule]

- **E** is a syntax error. The game prints `<file> Line: N - SYNTAX ERROR.`, runs the complete statements above the
  error and silently drops the statement it is in and everything below it. Only the first one of a file is reported,
  by the game and by the checker, and nothing below it is checked: fix it and run the checker again, until it
  reports no E. A chain or a nest holds 23 `if` conditions, each `else if` of
  a chain counting one deeper; the 24th (an `if` inside 23 others) is a syntax error [R, 1.004 and 1.000]: split a
  long `else if` chain into separate `if` blocks or functions.
- **W** is a warning: something the game accepts and that then does not do what it looks like. Most are mistakes; some
  are meant. Read each one.
- **N** is a note: nothing is wrong, but there is something to know. It does not count as a finding in the last line.
- **[rule]** is the rule's name, for `--disable` and for telling someone which finding you mean.
- The marks inside a text say how the statement is known. No mark: experienced scripters. **[S]**: the scripts and
  documents that came with the game. **[C]**: community scripts and documents, credited by handle. **[R, 1.004]**: a
  run of that version of the game (`1.003r` is the 2021 community exe). **[E]**: reading the game's program. This is
  the weakest: doubt it first.

The exit status is 1 when a file has a syntax error, otherwise 0 (warnings and notes do not change it), and 2 for a wrong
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

**"europaSounds() plays nothing".** A note, not a mistake. The game has a sound function for each world, but six of them are
silent: `europaSounds()`, `mercurySounds()`, `moonSounds()`, `plutoSounds()`, `temperateSounds()` and `titanSounds()` [S]. The stock
maps call them too, and hear nothing. The note names what to write instead:

| for | write | where that is from |
|---|---|---|
| Mercury | `earthquakeSounds();` | the library's comment "for Mercury"; the missions `CA1.cs` to `CA4.cs` [S] |
| the Moon | `meteorSounds();` | the mission `cb3.cs` [S] |
| Titan | `meteorSounds();` | the library's comment "for Titan"; the mission `hd2.cs` [S] |
| a temperate world | `stormSounds();` | the library's comment "for Temperate"; the mission `cd1.cs` [S] |
| Europa, Pluto | `iceSounds();` | our suggestion: no stock map has a sound there. The stock maps on ice use it, such as `DM_Avalanche.cs` [S] |

There is no note when the script starts another ambient sound of the library's or plays one of the game's `IDSFX_AMBIENT_...` sounds, or when it or a library of its own defines the function.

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

**A flyer, a building or a group.** Four rules have to know what kind of object a name stands for: `flyer-shutdown`,
`flyer-guard-point`, `team-interior` and `group-position`. They speak only when the script itself shows it, or its mission does:

    %ship = newObject("Ship", Flyer, 110);          // a flyer, made here
    %hall = getObjectId("MissionGroup/City/hall");  // with the .mis at hand: beside the script, or given with --mis
    order($flyer.id, ShutDown, false);              // a $global, when every value the file gives it is such an object

A vehicle that comes in as a function's `%parameter` is not judged, nor one that is named only inside `schedule()` text.
These four rules and `channel-full` look only at code inside functions, not at lines that stand by themselves in the file.
`posted-value` does not read a text put together with `@`, such as `"postAction(" @ %v @ ", IDACTION_SPEED, 0);"`.

`flyer-shutdown` is silent when a `Guard` to that flyer may come after the `ShutDown`: in the same function, in `schedule()`
text, or in a function that is called later. It does not follow a `Guard` in a callback such as `vehicle::onArrived()`.
`channel-full` is silent when the file calls `setChannel()` for that channel in another function.

**What ends the game.** Six rules report things that end the stock game 1.004, most of them without a message. Each was seen in a
game run [R, 1.004]:

| rule | what ends the game | write instead |
|---|---|---|
| `fov` | `fov(68);` on a server or in the main menu. It never changes the view in 1.004 | nothing: take it out |
| `turret-owner` | `setTurretOwner(%herc, %x);` when the first one is no turret | the turret first, its owner second |
| `anim-number` | `playAnimSequence(%shape, 15);` when the shape has no movement 15 | a number the shape has: nearly always 0. No shape of the game goes past 11, and many have no movement at all |
| `death-messages` | `getFancyDeathMessage()` while no death messages are loaded | leave `exec("deathMessages.cs");` in `console.cs`, as in the stock game |
| `text-4096` | one quoted text, or one `//` comment line, of 4,096 characters or more | shorter pieces, put together with `@` |
| `object-name-long` | an object name of 256 characters or more, as in `getObjectId("...")` | a shorter name |

They speak only when the script itself shows the fault. A turret that comes in as a function's `%parameter`, or a number kept in a
variable, is not judged. Neither is a group given to `setTurretOwner()`: community maps do that with a group of turrets.
`fov` is silent in a script made for the add-on memstar (Nova), which brings its own working `fov()`; for another add-on that does, use `--allow fov`.

**"replaces the definition in ... What that one did no longer happens".** Your map has its own version of a library's callback, and
the library's no longer runs. The finding says what the library's did for the players. Where that makes no difference on your map, the
checker is silent, and `--strict` tells why (`callback-harmless`). An example is `player::onRemove()` of `multiplayerStdLib.cs`: it only
clears a note about a repair pad. Another is `vehicle::onAdd()` of `DMstdLib.cs`: it puts a player on the red team in a game without teams,
where the game has put him already. When your callback calls a function from a file that the checker cannot find, it says nothing, because that function may do the work.

**"path "MissionGroup/..." is not in mymap.mis".** The name is misspelt, or the mission has no such object. The checker also knows
what your script makes itself, so this is no finding:

    %squad = newObject("squad" @ %team, SimGroup);     // a group, made here
    addToSet("MissionGroup", %squad);                  // and put into MissionGroup
    order("MissionGroup/squad1", HoldFire, true);      // found: the part after "squad" is known only when the game runs

It follows the names through `@`, variables, arrays, `renameObject()` and your own functions, and looks into the files that your script loads from its own folder.
What the text does not show is not judged. Neither is what lies below a group that the script makes, nor the order of the lines.

**A word without its `%` or `$`.** The game takes `count` as the text "count" and `player` as the name of an object, with no
word about it where the script is loaded. Two rules look for the slip:

| typed | read by the game as | meant |
|---|---|---|
| `%n[count]` | the one entry named "count" | `%n[%count]` |
| `player.kills` | a variable of an object called player | `%player.kills` |

Such words can also be right. `$worldTypes[%wi, palette, %si]` in the stock `newMission.cs` has a key named palette, and
`missionObjective1.status` belongs to a data block of that name. So `bare-index` speaks only when the word is the whole index, the function
counts with the `%variable` or uses it for the same array, and the script never sets that named entry. `bare-dot` speaks only when the
function has a `%variable` of that name and the script makes no object of that name.

**Deleting while you walk a group.** After `deleteObject(%v);` the object is out of its group. `getNextObject(%group, %v)` then does not give
the next one: it gives the first object of the group again [E, 1.000 and 1.004; not run]. When everything is deleted that does no harm, and
the checker is silent. When the loop keeps some of the objects, it meets those again after every delete, and a count comes out too high:

    while (%v != 0)
    {
       if (isGroupDestroyed(%v)) deleteObject(%v);
       else %alive++;                                  // too high: delete-walk
       %v = getNextObject(%group, %v);
    }

A count that only stops the loop (`if (%i > 200) return;`) is no finding. Put the objects to be deleted into an array
(`%old[%n] = %v; %n++;`) and delete them after the loop.

**`randomTransport()` with seven values.** It comes from a script written for a beta. The beta's function had a height behind each corner; the
one in 1.000 to 1.004 takes `randomTransport(%vehicleId, %x1, %y1, %x2, %y2)` and finds the height itself [S]. Take the two heights out.
With four values the third is no height either: it is `%x2`. The checker is silent where the vehicle still ends at the first corner. When
your script, or a file it loads from its own folder, has a `randomTransport()` of its own, that one counts.

**A server file.** `client-only` looks at maps and at a dedicated server's own file. That file is known by its name
(`Server_...`) or by what is in it (`$server::HostName`, a mission cycle), so it may have any name.

**More.** `--strict` adds five style-level rules (`mission-log`, `callback-harmless`, `group-position`, `extra-args`, `file-locals`). `--json` prints
everything the checker read (functions, calls, findings) for another program; the notes stand apart from the findings, under `notes`.

## What it does not tell you

- That the script does what you want. A script that passes has correct syntax, real names and none of the known
  traps; how it plays is seen only in the game. After a run, `python log_errors.py console.log` lists the errors
  the game printed (`$Console::logMode = 1;` makes the game write that file).
- Anything below the first syntax error of a file. (The game defines nothing of the statement or function that holds
  the error; the checker still checks that function's lines above the error.)
- What is inside text that is put together while the game runs (`eval("f" @ %n @ "();")`), beyond whether its last
  typed piece ends in `;`.
- Files in the older console form (`set X y`, the terrain editor's scripts): reported as such and not checked. The same for a
  readme or notes saved as `.cs`: the checker says that it looks like ordinary text.

## How it was checked

- **Against the game:** each form the parser refuses was run in the game, and the rules marked [R] come from game
  runs.
- **Against the stock scripts:** the 130 loose scripts of the retail 1.000 disc give 1 syntax error (`cin_CE.cs`
  line 106, a function whose first line was commented out) and 81 warnings, each read by hand. They are Dynamix's
  own slips, such as a call to `iSafe` for `isSafe` in `HA2.cs`. Without the tag list (`cs_tags.txt`) it is 43
  warnings: 38 of the 81 are tags that no stock string table defines. 17 of the scripts call a sound function that plays
  nothing and start no other: those are notes. (With the missions' `.mis` files at hand, `--mis-dir`, there are 26 warnings more.)
- **Against the community's scripts:** each rule was counted over about 4,700 stock and community scripts. A rule
  that fired on many working scripts was taken as a wrong rule, not as wrong scripts.
- **The repairs:** made in copies of 304 community and stock scripts, 776 repairs, and each copy checked again from the disk. Every
  repaired finding was gone. New ones came up in seven copies only, below a repaired syntax error, where the checker had not been able
  to read before. No repaired script has been played.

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
| `s.toks` | the words and signs of the script one by one, `(kind, text, line)` |
| `s.facts` | everything else the parser noted: `['strings']`, `['taguses']`, `['datablocks']`, `['error']` |

The letter behind the rule's name in the `@rule` line is `'W'` for a warning or `'N'` for a note: something to know that is no fault.

A repair for `--fixes` is a second function, named in the list `FIXERS` in Part 3. Give one only where there is a single right form.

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

- **1.9** Four new rules: `bare-index` (`%n[count]` for `%n[%count]`), `bare-dot` (`player.kills` for `%player.kills`), `delete-walk` (a
  walk through a group that deletes some objects and counts the others) and `random-transport` (the seven values of the betas). `mission-path`
  knows the groups and objects a script makes itself with `newObject()` and `addToSet()`: over about 1,700 maps with their mission files it
  gives 832 findings instead of 1,813, and none that is new.
- **1.8** Six new rules for what ends the stock game 1.004: `fov`, `turret-owner`, `anim-number`, `death-messages`, `text-4096` and
  `object-name-long`. `callback-replaced` is silent where the replaced function makes no difference on the map (the new rule
  `callback-harmless` tells it with `--strict`) and where the new one calls a function of a file that is not at hand. It
  says in words what the callback of a community library did, too. Over the script collection it now speaks in 44 scripts instead of
  343. `log_errors.py` finds the last start of the game on every date (`12/4/2026` as well as `12/14/2026`).
- **1.7** Notes (`N`), which are no faults: `planet-sounds` names the game's sound functions that play nothing and what to use
  instead. Repairs: `--fixes` shows them, `--fix` writes a repaired copy. `--own-callback NAME` prints the library's callback
  ready to paste. New rules `empty-setting` (nothing behind the `=` at the end of a line), `set-before-exec` (a value that the
  library loaded below it sets again), `ctf-kills` (a Capture the Flag map that counts no kills) and `not-a-script` (a readme saved
  as `.cs`, which was taken for the older console form). `callback-replaced` says in words what the library's function
  did. A missing `}` is reported with the function that is still open. Mended: `schedule('...')` in single quotes with a
  double backslash in it was reported as wrong.
- **1.6** Six new rules: `flyer-shutdown` and `flyer-guard-point` (two orders that do something else on a flyer),
  `channel-full` (more lines at once on a chat channel than can wait there), `posted-value` (a plain 0 or fraction in
  `postAction()`), `team-interior` (`setTeam()` on a `.dis` building) and, with `--strict`, `group-position`
  (`setPosition()` on a group). A dedicated server's file is known by what it holds, not only by its name. The number of
  arguments of `isSafe`, `killChannel`, `setChannel` and `setTerrainContainer` is reported with the form of the call.
  A folder of 300 scripts takes about 25 seconds instead of 6 minutes, with the same findings. Mended: `schedule("f();", "-<tab>0");` in `f` stopped
  the whole checker. `mis_tree.py` prints the team of a `.dts` building and of a turret, with the colour's name.
  `dat_lint.py` says in its first line when it has no stock data and so leaves checks out, and prints a note (`N`) for
  a default component that is larger than its mount point.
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
| `not-a-script` | W | a file of ordinary text, such as a readme, saved as .cs |
| `block-comment` | W | /* is not a comment in this language |
| `assign-in-if` | W | = where == was meant, as an if condition |
| `empty-setting` | W | nothing behind the = at the end of a line: the next line's statement becomes the value |
| `single-colon` | W | a function name with one ':' where '::' was meant |
| `global-param` | W | a $global as a function parameter |
| `unset-local` | W | a %local that is read but never set in its function (it is empty) |
| `bare-local` | W | a bare word in a comparison or sum where the function has a %local of that name (the % left out) |
| `bare-index` | W | $a[count] where $a[%count] was meant: a bare word as the index, beside a %local of that name |
| `bare-dot` | W | player.x where %player.x was meant: a bare word before a dot, beside a %local or parameter of that name |
| `redefined` | W | a function defined twice in one file: the later one replaces the earlier |
| `shadows-command` | W | a script function with the name of an engine command replaces the command |
| `unknown-call` | W | a call to a name that is no engine command and no function of the files given |
| `dot-call` | W | %x.f(...) calls dot_op_f(%x, ...), and no dot_op_f is defined |
| `class-not-call` | W | 'echo hello;' declares an object, it calls nothing |
| `library-not-loaded` | W | a call to a stock library function whose library this map does not exec |
| `arg-count` | W | an engine command called with too few or too many arguments |
| `random-transport` | W | randomTransport() with a number of arguments other than five: the vehicle can land in another place |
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
| `flyer-shutdown` | W | order(flyer, ShutDown, false): it does not wake a flyer, it drops it like true |
| `flyer-guard-point` | W | order(flyer, Guard, x, y, z): it circles over the point and does not land or stop there |
| `bind-words` | W | bindAction/bindCommand with words the game's parser refuses |
| `script-text` | W | script text passed to schedule() or eval() that does not parse or does not end in ';' |
| `team-in-text` | W | a team's name put into script text without quotes: it has a space in it |
| `schedule-local` | W | a %local named inside schedule() text: it is empty when the text runs |
| `timer-args` | W | a function that schedules itself again without one of its arguments: it is empty from then on |
| `timer-zero` | W | a function that schedules itself again with 0 seconds: the game hangs |
| `text-too-long` | W | a schedule() text of 768 characters or more, or an echo() line of more than 500 |
| `text-4096` | W | one quoted text or one // comment line of 4,096 characters or more: the game ends when it reads the file |
| `object-name-long` | W | an object name of 256 characters or more given to a command that looks the object up: it ends the game |
| `fov` | W | fov(N) never changes the view, and it ends the game on a server or in the main menu |
| `turret-owner` | W | setTurretOwner() on something that is no turret: it ends the server |
| `anim-number` | W | playAnimSequence() with a number that no shape of the game has: it ends the server |
| `death-messages` | W | getFancyDeathMessage() with no death messages loaded: it ends the server |
| `channel-full` | W | more lines at once on one chat channel than can wait there: the oldest waiting one is lost |
| `unset-flag` | W | $Client::InMapView or $Client::InCommandMenu compared with false: not true while it is unset |
| `master-address` | W | a $Inet::Master address without IP: in front, or a gap in the numbers |
| `kick-in-onremove` | W | kick() or ban() directly inside player::onRemove: it can crash the server |
| `no-return-value` | W | the value of setPilotId() or order() is used: they return nothing |
| `pilot-timer` | W | setPilotId() again and again on the same vehicle by a function on a timer: each call leaks memory |
| `no-effect` | W | a registered command that does nothing in the game (nightVision, playVoice, goto) |
| `posted-value` | W | a plain 0 or fraction posted with postAction(): it arrives as another number; write "-0", "+0.5" |
| `pilot-id` | W | a pilot id of 1-15 (the campaign roster's, empty in multiplayer: no pilot on 1.004) |
| `pilot-fields` | W | a Pilot block that leaves out one of its ten fields (it holds whatever was in memory) |
| `vehicle-id` | W | newObject with a vehicle id that the stock data do not define for that class (ends the server) |
| `newobject-drone` | W | newObject with the class Drone makes nothing |
| `newobject-args` | W | newObject of a vehicle with arguments after the id makes nothing |
| `shape-file` | W | a .dis in a StaticShape or a .dts in a StaticInterior (ends the server) |
| `team-interior` | W | setTeam() on a building made of a .dis file: it keeps the team it has |
| `group-position` | W | with --strict: setPosition() on a group of vehicles: every member goes to the one point |
| `remoteeval-long` | W | a remoteEval text argument over 255 characters is cut |
| `late-handler` | W | a <name>::vehicle::onX handler defined after the vehicle can exist |
| `trigger-handler` | W | a <name>::trigger:: handler for a trigger made by newObject: never called |
| `rename-handler` | W | renameObject() does not give a vehicle the new name's handlers |
| `guard-new-marker` | W | a Guard order on a nav marker made in the same function (the AI goes to 0,0) |
| `dot-unset-entry` | W | $a[i].x where no entry of $a is ever given a value |
| `dot-number-entry` | W | $a[i].x where the entries hold small numbers, not object ids |
| `ondestroyed-steps` | W | a deathmatch map's vehicle::onDestroyed without DMstdLib's log and death message |
| `set-before-exec` | W | a value set above the exec() of the stock library that sets it again |
| `ctf-kills` | W | a Capture the Flag map whose own vehicle::onDestroyed() counts no kills, while the scoreboard still shows them |
| `callback-replaced` | W | a map's callback that drops everything the library's definition did |
| `mission-log` | W | with --strict: a map's callback that leaves out only the library's mission-log call |
| `callback-harmless` | W | with --strict: a map's callback that leaves out something of the library's that makes no difference on this map |
| `scoreboard-function` | W | a scoreboard column that names a function nobody defines |
| `player-2048` | W | vehicleIdToPlayerNum() compared with 2048: it gives 0 for an AI, never 2048 |
| `scoreboard-timer` | W | a function that rebuilds the scoreboard on a timer |
| `vehicles-kept` | W | a multiplayer script that makes vehicles and never removes them |
| `vehicle-unplaced` | W | a vehicle made by newObject that the file never places (it starts at 0,0,0) |
| `position-same-tick` | W | getPosition of a vehicle in the tick it was made and placed reads 0,0,0 |
| `delete-walk` | W | a walk that deletes some of a group's objects and asks for the next with the deleted one: those it keeps are counted again |
| `exec-written-file` | W | exec of a file the script itself writes, with no appendSearchPath() |
| `team-hit-penalty` | W | $teamHittingPenalty is never read ($enableTeamHittingPenalty is) |
| `createserver` | W | createServer() makes no server in 1.004 |
| `client-only` | W | a client-only command in a map or server script |
| `planet-sounds` | N | a sound function named after a world that plays nothing (europaSounds), and what to use instead |
| `mission-path` | W | a "MissionGroup/..." path that is not in the mission file |
| `mis-unreadable` | W | the mission file could not be read |
| `extra-args` | W | with --strict: more arguments than the script function declares |
| `file-locals` | W | with --strict: %locals used outside every function |
