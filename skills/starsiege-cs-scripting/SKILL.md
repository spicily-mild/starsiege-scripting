---
name: starsiege-cs-scripting
description: Write, review, debug or explain Starsiege (Dynamix, 1999) .cs console scripts - multiplayer map scripts, campaign missions, dedicated-server configs, server mods and admin tools, client scripts, quick chat, key binds, AI orders, triggers, callbacks, the scoreboard and schedule(). Use this whenever a task touches a Starsiege script, mission or server, mentions MissionGroup, remoteEval, $server:: settings, missionStdLib/DMstdLib/CTFstdLib or callbacks such as vehicle::onDestroyed, or asks why a Starsiege script "does nothing", why AI stand still, or what survives a mission change on a dedicated server - even if the user only says "my map script" or pastes Torque-looking code from this game. An older dialect than Tribes 2 / Torque Script, with different rules; its checker (scripts/cs_lint.py) catches the mistakes the game hides: consult it before writing a single line. For dat*.cs vehicle and weapon files use starsiege-data-scripts; for how AI pilots behave use starsiege-ai-pilots together with this skill.
---

# Starsiege `.cs` scripting

**Before anything else, read `references/basics.md`** (the basics card: the rules of the game and the mistakes they
stop). Then find a script that already does what you want (`references/corpus-usage.md`, the M.I.B. documents) and
cite it, or label your code a proposal, in no script of the corpus; change one thing per run; after every run read
the console log with `scripts/log_errors.py`; run `cs_lint.py` on every file. Call only an engine command
(`references/command-index.md`), a function of a library the script `exec`s, or one of the script's own (section 0,
step 2).

**Scope.** The console script language and game commands of **Starsiege retail 1.000–1.004** (Dynamix, 1999) and the
2021 community exe (it prints `V 001.003r`; written 1.003r). The builds behave the same, later ones adding commands,
so a fact seen on one exe holds for the others (a 1.004 client, like a 1.000 one, needs a new vehicle id defined
before it joins: `starsiege-data-scripts`), except where a run or a reading showed a difference (number text, 1.4;
`$server::TeamDamage`, 2.2; a pilot id that finds no pilot, section 8). There this skill states 1.004's behaviour.

**Evidence.** A statement with no tag is a settled rule of the game and outranks every tag. The tags, in the order of
trust: **[S]** the scripts shipped with the game; **[C]** community scripts and tutorials that ran on real servers,
credited by handle; **[R, exe]** a game run, with its exe (1.004, 1.003r, retail 1.000); **[E]** read in the game
executable: it explains and never overrules the others, and an [E] statement that disagrees with a working script is
the one to doubt. A tag on a heading, or on the sentence that opens a list or a table, covers what is under it. A line
that tells you what to do rests on the fact beside it and carries that fact's tag. This describes behaviour; it is not
source.

## Fundamental rules

These decide which code is in effect and when it runs. Each is explained in the section named.

1. **A loose file beats a volume.** An unpacked `.cs` file in the folder where the `.vol` or the other libraries are
   overrides the file of the same name inside the volume. To change a stock script, put an edited copy beside
   the volume or in the launch folder; delete it to get the stock one back [R, 1.000 and 1.003r; S, the Mission Editor
   readme].
2. **The last one loaded wins.** A function or `$global` defined again by a script that runs later replaces the
   earlier one, silently: the libraries, then the map script, and inside a file whatever is written after an `exec`
   over what that `exec` brought in (2.0). Give your own functions and globals names nothing else uses, unless
   replacing is the point (1.2) [R, 1.003r and 1.000].
3. **`schedule` and `eval` take script text** with its own `;`. A `%local` named inside scheduled text is empty when it
   runs: concatenate its value in, `"f(" @ %x @ ");"` [R, 1.003r] (section 6).
4. **Hook the event itself:** no timer from start-up, no polling loop where an event exists. Where none does (a novel
   game mode, the map view's opening), use a self-scheduling check with a stop condition (section 6).
5. **A player and the vehicle are two objects:** a player ID is not a vehicle ID; joining is not spawning; vehicle
   actions need a vehicle that exists (section 3).
6. **Every vehicle a script makes survives a mission change** unless the script removes it; ghost objects build up on
   long-running servers (`references/servers-and-lifecycle.md`). AI act only after the first player has dropped in
   (section 8). AI that never move, in the order to check: `starsiege-ai-pilots`, "When AI misbehave".
7. **Deathmatch has no teams** (section 3). **The scoreboard is a table:** each column names a function (any
   function, the map's own included), each cell is its return for the row's player or team; it is built once per map
   load, never on a timer (`references/basics.md`, "Scoreboard"; by game type: `references/patterns.md`, section 9).
8. **`remoteEval(target, Name, args)` runs `remoteName(<sender's id>, args)` on the target**, both ways (section 7).

## 0. How to work on a Starsiege script

0. **Read the script before anything else,** the way the game loads it:
   `python -I <this skill>/scripts/cs_read.py MAP.cs --lib <game folder>\multiplayer --lib <scripts unpacked from scripts.vol>`
   prints what the map is meant for, the load order, which definition of every function is in effect and what it
   replaced, and the scoreboard with each column's function. Without `--lib` it knows the stock libraries by their
   function names only. In a 1.004 install the game-type libraries are loose in `multiplayer\`; `stdlib.cs` and
   `missionStdLib.cs` are inside `scripts.vol` [S]; Dynamix's `extract`, shipped with the 1.003 patch, takes them out
   (`starsiege-data-scripts`, "How to work", step 1). The steps and a worked reading: `references/reading-scripts.md`.
   A statement about a script that was not read this way is a guess.
0b. **Look at real scripts first** and write what they write: `references/corpus-usage.md` has a card per command
   (search `## commandName` without case: the headings keep the exe's spelling, e.g. `## GetLeader`);
   `corpus-callbacks.md`, `corpus-functions.md`, `corpus-variables.md` and `corpus-map-scripts.md` do the same for
   callbacks, functions, variables and maps; `examples/` holds scripts run in the game, with what the run showed.
   Where the scripts are silent, say the answer is not yet known.
1. **Decide which kind of script it is** (section 2): each has a fixed skeleton and a fixed moment at which the game
   loads it; most "my script does nothing" reports are a script of one kind written as another.
   For a map, **the prefix of its file name says what the map is meant for**: usually its game type, which names the
   library it is built on (stock `DM_`, `CTF_`; community `C&D_`, `RACE_`, `OV_`, `DUEL_`, ...), sometimes the clan,
   league or server it was made for [C]. Read the authors' own words first (the `setGameInfo("... GAME TYPE: ...")`
   line, the head comments, the welcome `say()`, the `exec` lines) and review the script against what it is meant for.
   Each prefix, with its library and what its maps exec, define and call: `references/corpus-map-scripts.md`.
2. **Call only names that exist.** No name is checked when a file loads [E]; a misspelt command prints `<name>: Unknown
   command.` only when the line runs, and the script carries on wrongly [R, 1.004, 1.003r and 1.000]. A name is real if
   it is in `references/command-index.md` (all 763 commands of 1.004), a function of a stock library the script `exec`s,
   or the script's own; a script for retail 1.000 only may also call the eight 1.000-only commands of step 4.
3. **Drop habits from Tribes 2 / Torque Script and C.** Section 1.5 lists what this dialect lacks. The usual wrong
   guesses: `$=`, `SPC`, `new`, `datablock`, `switch`, `/* */`, `++%i`, `.5`; `%obj.method()` calls only a function
   named `dot_op_method` (1.5).
4. **Run the checker on everything you write or review.** It needs only Python 3:

   ```
   python -I <this skill>/scripts/cs_lint.py file.cs            # --mis map.mis: object paths; --exe 1000: for retail 1.000
   python -I <this skill>/scripts/mis_tree.py map.mis           # the object paths a script may use
   python -I <this skill>/scripts/cs_read.py file.cs            # the reading: load order, what is in effect (step 0)
   ```

   It reports syntax errors, unknown commands, wrong argument counts, unset `%locals`, bad team tags and orders,
   callbacks never called, missing paths, and the mistakes the game runs showed. **It reports only a file's first
   syntax error,** as the game does (1.7): fix it and run the checker again. Each finding ends with its rule's name
   (`[unset-local]`): `--rules` lists them, `--disable NAME` leaves one out, `--strict` adds the style-level ones. Fix
   every finding or say why it is intended: `// cs_lint: ok, <why>` at the end of a line passes that line's warnings
   (never a syntax error); `// cs_lint: skip-file` marks a whole file wrong on purpose. Without Python, walk section 9.
   **For retail 1.000** `--exe 1000` reports the 79 commands 1.000 lacks and accepts the eight only 1.000 has
   (`references/servers-and-lifecycle.md`, section 6). **A library not in the script's folder:** give the file with
   `--lib PATH`; without it, `--allow NAME` (`--allow 'Salv_*'` for a prefix) accepts the names the script is told it
   defines, and the answer says those calls were not checked.
5. **Say what was and was not verified.** Passing the checker means correct syntax and real names; behaviour still
   needs a run in the game: say so, and how to test it (section 8b; a test of AI needs one player to drop in).
6. **Name the source of every fact.** Quote stock code where it is needed, with its file
   (`references/stock-callbacks.md` has the stock library callbacks whole); community code likewise, credited by its
   author's handle: it was shared to be used and improved. Read a community script with the same care as a stock one
   (`cs_read.py`, the checker): many are experimental, so say what it does and what it rests on before relying on it.

**Where each kind of fact lives.** One home each: read it there, and when adding a fact write it there; any other
file gives it one line and points.

| Kind of fact | Its one home |
|---|---|
| The language: tokens, statements, values, scope, syntax errors | this file, section 1; every case: `references/language-details.md` |
| A command: its arguments, what it returns, what the runs showed | `references/commands.md` (does a name exist: `references/command-index.md`) |
| How to read a script: the steps, the reader tool, a worked reading | `references/reading-scripts.md` |
| A kind of script: skeletons, cinematics, settings files, stock library helpers, the load order, maps and files, the `$server::` switches; the stock vehicle ids with each vehicle's name and class (for `newObject`, `allowVehicle`) | `references/script-kinds.md` (vehicle ids: section 6) |
| A callback: its name and arguments (this file, section 4); how the engine picks the handler, what each callback is told | `references/handlers.md` |
| The stock libraries' callbacks and scoreboard functions, their code whole | `references/stock-callbacks.md` (generated) |
| The scoreboard: how a column works and the board's limits | `references/basics.md`, "Scoreboard"; what each game type puts in the columns, scoring: `references/patterns.md`, section 9 |
| Dot-operator variables | `references/dot-operator-variables.md` |
| `schedule()` and `eval()`: the rules | this file, section 6; the return value and third argument: `references/commands.md`, section 5; text forms: `references/schedule-and-eval.md` |
| Two machines: client and server, `remoteEval`, joining and the drop, the console, key binds, GUI | `references/client-server.md` |
| The keys each stock key map binds, and the keys none binds (generated) | `references/stock-key-maps.md` |
| A running server: the mission lifecycle, what survives a mission change, the clock, running and restarting one; what differs between builds | `references/servers-and-lifecycle.md` |
| How to build something: worked patterns, missing features, limits and crash causes | `references/patterns.md` |
| Things that move: doors, lifts, vehicles thrown or carried, a shot that follows, a ball, an object a player carries | `references/moving-things.md` |
| Repairing a broken script; an order to learn in; a beginner's first map, step by step | `references/fixing-scripts.md`; `references/learning-path.md`; `references/getting-started.md` |
| What a script types for an AI: the rules | this file, section 8; the full `Pilot` block and its cases: `references/script-kinds.md`, section 8 |
| What the AI then does with its fields and orders; how many AI a server holds | the skill `starsiege-ai-pilots` |
| What a `dat*.cs` line defines: vehicles, weapons, components; defining a vehicle id | the skill `starsiege-data-scripts` |
| How real scripts write a thing (counts and examples, generated) | `references/corpus-*.md`; the basics card: `references/basics.md` |

## 1. The language

Every case behind the rules of this section: `references/language-details.md`.

### 1.1 Tokens

- **Comments**: `//` or `#` to end of line. No block comments; `/*` is a syntax error [E; stock scripts use both forms, S].
- **Variables**: `%name` is local, `$name` is global. A name is a letter or `_` followed by letters, digits, `_` and
  `:`; so `$server::TeamPlay` is one variable [E]. Variable, function and command names are **not** case-sensitive
  [R, 1.003r and 1.000: a function called in another case].
- **Identifiers** may contain `:` too. `vehicle::onAdd` is a single name, and so is a mistyped `vehicle:onAdd` (a
  different name that the engine never calls) [E].
- **Tags**: any word starting with capital `ID` plus at least one more character (`IDSTR_TEAM_RED`) is a tag, not an
  identifier. A function cannot be named `IDwhatever` [E].
- **Keywords** are lower case only: `if else while for break continue return function instant`; `nil`, `class`,
  `global` are reserved. `If`, `While`, `Return` or `Function` is just a word: the statement fails to parse, a syntax
  error that loses the rest of the file [R, 1.003r and 1.000]. `true` and `false` are not keywords (1.4).
- **Strings**: `"..."` on one line with escapes `\"`, `\\`, `\n`, `\t`, `\xHH`. `'...'` is also a string, with no
  escapes [E], handy inside `schedule("... 'text' ...")`; in it a backslash and the next character are both kept
  (`echo('a\',\'b');` prints `a\',\'b`) [R, 1.003r and 1.000].
- **Numbers**: `12`, `0x1F`, `1.5`. A float needs digits on both sides of the point: write `0.5` and `5.0`, never `.5`
  or `5.` [E]. A leading zero is dropped, not octal: `0101` is 101, `08` is 8 [R, 1.004, 1.000 and 1.003r].
- **Bare words are strings.** `order(%v, guard, true)` passes `"guard"` and `"true"` [E]. A bare word given as a value
  can come back in another case (`a` read back `A`) [R, 1.004 and 1.000]: quote text whose spelling matters.

### 1.2 Statements

```
if (expr) statement-or-block [else statement-or-block]
while (expr) statement-or-block
for (init; test; step) statement-or-block      // all three parts are required
function name(%a, %b) { ... }                   // braces required; no ';' after the '}'
return;   return expr;   break;   continue;
call(args);                                     // an expression statement must be a call...
%x = expr;  %x += 1;  %x++;  %x--;              // ...or an assignment (also -= *= /= %= &= |= ^= <<= >>=) [E]
```

- `else if` works; there is no `switch`, `do`, `?:` or prefix `++%x` [E].
- `%x++` is `%x += 1` and **yields the new value** [R, 1.004]: `$list[%n++] = "a";` with `%n` starting at `-1` fills
  index 0. On a dot-operator variable holding `true`, `++`, `--`, `+=`, `-=`, `*=` read it as 0 (`%v.x = true;
  %v.x++;` gives 1) [R, all three exes]: count with numbers.
- **A function exists once its definition has run.** It may be defined anywhere, also after its callers or inside a
  function or an `if`/`while`/`for` body; a call before that prints `Unknown command`, and one in `if (false)` never
  exists [R, 1.003r and 1.000]. **Defining a name again replaces the old function:** the definition executed later
  wins, function or global, wherever it sits in its file [R, 1.003r and 1.000]. A script function named like an engine
  command hides the command for every script, in every later map too [E; R, 1.004 and 1.000].
- **Give your own functions and `$globals` a prefix**, above all in a library (`my_getKills()`, `DM_getKills()`,
  `$DM_herc1` beside `$TDM_herc1`), one no other script uses, so that none replaces a library's function or an engine
  command by accident. The reasons and a case: `references/language-details.md`, "Names of your own". No rule is set
  for dot-operator variable names, Script Class names or object names; prefixing the dot-operator variables a library
  hangs on a player ID or vehicle ID is a proposal, in no script of the corpus as a rule.
- **`::` is not a prefix: it is the class syntax, `ClassName::name`.** The class's name goes in front of the
  function's name, followed by two colons: `pinball::structure::onScan` for a structure whose script class is
  `pinball` (the M.I.B. tutorial, chapter 1), `vehicle::onAdd`, and the classes the libraries put their functions in
  (`Nova::`, `QSSP::`, `qcx::` in SQCGen, stock's `OptionsVideo::`) [S, C]. A prefix is part of the name:
  `DM_getKills()`, not `DM::getKills()`.
- Always `return` a value explicitly. A function without `return` hands back whatever its last expression left behind,
  which some community libraries rely on by accident [C].
- `return;` at the top level of a file, inside an `if`, skips the rest of that file [C, not run]
  (`references/language-details.md`).

**Data blocks** (pilots, briefings) and **tag definitions**:

```
ClassName objectName { field = expr; other = expr; };
IDMY_TAG = 00999001, "text";
```

**A tag is defined once:** defining its id again prints `Error: id <id> already defined to a tag.` and the first text
stays; no command removes or replaces a tag [R, 1.000 and 1.003r]. So run a file of tags once per session, under a
`$global` guard, before the files that use it [C]. A stock tag's text changes only through a loose `sim.strings.cs` in
the game folder, which stock `console.cs` runs at start-up instead of the copy in `scripts.vol` [S, C]; a mod's own
text takes new tags [C]. Never use id 0 [S]; ids starting `09` are used by no stock or corpus tag and work like stock
ones [R, 1.000 and 1.003r]. The cases: `references/language-details.md`, "Tags".

### 1.3 Expressions

Precedence, loosest first: assignment; `||`; `&&`; `|`; `^`; `&`; `== !=`; `< <= > >=`; `@` (string concatenation);
`<< >>`; `+ -`; `* / %`; unary `! ~ -` and `*` (tag text); `.` (field) [E].

- `@` joins strings: `"Kills: " @ %n` (`$+` is a synonym). `strcat(a, b, ...)` does the same [E].
- **`&&` and `||` join conditions in one `if`** (the M.I.B. tutorial, chapter 4): the body runs only when every `&&`
  part holds. Write the checks in one `if`; there is no need to split them. Scripts put the `isObject()` guard first in
  the same `if`: `if(isObject($hudObject[target]) && getGroup($hudObject[target]) == 651)` (Starsiege Nova,
  `Nova_OpenGL.cs`) [C]. `&&` stops at a false left side and `||` at a true one: the right side is not run, so with
  `isObject()` first `getGroup()` is never called on a missing object. Single `&` and `|` are bitwise and run both
  sides [E, retail 1.000 and 1.004; not run].
- `!x` is "not" in stock (`if(!$ME::Loaded)`, `if(!$playerNum.killed)`) [S]: the opposite of `if` for every value,
  text included. As a value `!1` is 0, so `%t = !%t;` toggles; it binds tighter than `==` (`!5 == 1` is `(!5) == 1`)
  [R, all three exes].
- `*IDSTR_TEAM_RED` is the **text** of a tag (`Red Team`); bare `IDSTR_TEAM_RED` is its **number**. `*` works on any
  expression that holds a tag number: `*(%tag)` [S].
- **Arrays are name pasting:** `$score[%i]` is the variable `$score` followed by the value of `%i`; `$grid[1,2]` is
  `$grid1_2`; `$sin0` and `$sin[0]` are the same variable. Keys may be any text. There are no array objects or
  lengths: keep the count in another variable. Every distinct name ever used stays in memory until the game exits
  (about 90 bytes each; `deleteVariables` gives little back) [E; R, 1.003r]: key a long-lived roster by fixed slots,
  not by ids that keep rising.
- **Dot-operator variables** (the M.I.B. Scripting Tutorial's name, chapter 10): `%vehicleId.variable`,
  `%player.variable`. Before the dot the player ID or vehicle ID the variable belongs to, after it the variable:
  `%vehicleId.name = getHudName(%vehicleId);`. Every variable holding the same vehicle ID names the same one;
  `%player.kills` and `%vehicleId.kills` are two different variables, because a player ID is not a vehicle ID [C].
  One never set reads empty: test `!%v.flag`, not `== false`; in a sum it counts as 0, so `%player.kills++` on an
  unset one gives 1 [R, 1.000, 1.003r and 1.004]. How long they last, what a bare name or a path before the dot
  reaches, and `dataStore()`: `references/dot-operator-variables.md`.

### 1.4 Values and comparisons

- Every value is a string. `+ - * /` work on floats; `% & | ^ << >>` on integers [E].
- **`if` reads text as True/False or as a number** [R, 1.000, 1.003r and 1.004]: `if ("abc")`, `if ("0")`,
  `if ("False")` and `$v = "abc"; if ($v)` are false; `"True"`, `"1abc"` and `"0.5"` are true. So to ask "is anything
  there", compare with the empty string (`if (%name != "")`, as stock `CTFstdLib.cs` does: `if (%color != "")`) [S].
- **The empty string is false:** `""`, an unset `%x` and an unset `$global` give `if` false, `!` true, and neither
  `== true` nor `== false` [R, 1.003r and 1.000]: test `if (%x)` or `!%x`. An unset value is also `== 0`, so stock's
  `if (%vehicle != 0)` skips an empty `%vehicle` as `if (%vehicle)` does [R, 1.000, 1.003r and 1.004].
- `==`, `!=`, `<` … compare **as numbers** when both sides look like numbers (`"05" == "5"`, `"5" < "10"` true);
  otherwise as text, **case-sensitively** (`"guard" == "Guard"` false) [R, 1.004]. `"0" == ""` is
  false, as text [E, 1.004; not run]; the `if (%x != "")` test of stock is the form to copy; where the text itself may be `0` (a word a player
  chose), test `if (strlen(%x) != 0)`: an empty text has length 0 [R, 1.004 and 1.000; C, Starsiege Nova].
- **With a number on one side, text reads as its leading number, else 0** (`%name == 0` is true for any non-numeric
  name); to force a text comparison append the same character to both sides, `%a @ " " == %b @ " "` [C; R, 1.004,
  1.003r and 1.000]. `== false` is true only for `"False"` and `"0"`, so a command's returned `False` tests
  `== false` true (community `isGroupDestroyed(%veh) == false` works) [R, 1.000, 1.003r and 1.004]. Against `true`,
  text and a bare number differ: `references/language-details.md`.
- `True` counts as 1. Engine commands return the strings `True` / `False`; a command with no return value prints
  `False` too (`setPilotId`, `order`): not a failure, do not test it [E; R, 1.003r and 1.000]. Dividing by zero gives
  `+INF` [R, 1.004].
- **A computed number is kept as text of 6 significant digits** (`12288.123456 + 0` is `12288.1`); 1.004 and 1.003r
  cut it off after the sixth digit (`0.1 + 0.2` is `0.299999`), retail 1.000 rounds it (`0.3`). Quoted text keeps every digit
  until arithmetic touches it [R, all three]. The cases: `references/language-details.md`, "Number text".
- An unset variable is the empty string [R, 1.003r and 1.000]. Missing call arguments are unset; extra ones are
  ignored [E].
- **Built-in helpers are few:** `floor`, `sqrt`, `randomInt` (both ends included), `randomFloat`, `strlen`, `strcat`
  and `strAlign(n, left, s)`, which cuts `s` to its first `n` characters: the only substring there is
  [R, 1.004 and 1.000; `references/commands.md`, section 7]. `floor()` cuts a negative toward zero (`floor(-2.7)` is
  `-2`) [R, 1.000], so round with `floor(x + 0.5)` only for numbers of zero or more. There is no abs, min, max,
  trigonometry or search function: `references/patterns.md`, section 7 shows how scripts build them.

### 1.5 Not in this language

`switch`/`case`, `do`, `?:`, `/* */`, prefix `++`/`--`, `$=` and `!$=` (use `==`, `!=`), `SPC` / `TAB` / `NL` (use `@
" " @`), `new Class()`, `datablock`, `package`, class methods (`%obj.f()` calls `dot_op_f`, below), real arrays,
string functions beyond those in 1.4 [E].

**`%var1.var2(args)` calls the script function `dot_op_var2(%var1, args)`** [R, 1.003r and 1.000]; with no such
function the console prints `dot_op_var2: Unknown command.` (`references/dot-operator-variables.md`).

### 1.6 Where variables live

- Inside a function, `%x` belongs to that call and is gone when it returns [E].
- **At file scope `%x` works**: with no function running it is kept in the global table, shared by all top-level code
  of every file, and invisible inside functions [E]. If the file is `exec()`ed from inside a function, its top-level
  `%` variables are that function's locals instead [E; C]: of use for a file of data (Orogogus's Mercenaries, Inc.
  reads its mission templates so, and they are gone at the function's end); what must last goes into `$globals`.
- `eval(text)` runs at once in the caller's frame and can read and set the caller's `%locals` [E].
- `schedule(text, seconds)` and menu-order code run **later, with no function running**: the caller's `%locals` are
  empty there [R, 1.003r]. Paste their values into the text (section 6).
- Globals and most functions **survive a map change**; `loadMission` deletes the object callbacks and a few more
  (2.1). A map script must set its own state rather than assume a clean slate [S, `stdlib.cs` `loadMission`].

### 1.7 What happens on a syntax error

The console prints `<file> Line: N - SYNTAX ERROR.` [R, 1.003r and 1.000]. `exec` reads the whole file before it runs a
line; then the complete top-level statements **before** the error run; the statement holding the error (for example the
whole function it is in) and **everything after it in the file** are dropped without further messages. One missing `;`
near the top of a mission script silently removes most of its behaviour. Only the first error is reported. The forms
that lose the rest of a file: `references/language-details.md`. An `if` chain or nest of 24 (an `else if` counts one
deeper) is a syntax error, and ends the server in `eval()` text [R, 1.004 and 1.000]: split it into separate `if`
blocks.

## 2. Kinds of script

| Kind | Where | Loaded |
|---|---|---|
| Multiplayer map script | `multiplayer\<Map>.cs` beside `<Map>.mis` | by the server, on every load of that map |
| Game-type library | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | `exec()` from the map script |
| Campaign / training mission | `campaign\...\<Mission>.cs` | single-player mission start |
| Dedicated server config | `Server_*.cs` in the game folder | named on the command line; `console.cs` runs it after `autoexec.cs` and `defaultPrefs.cs`, before `server.cs` (2.0) [S] |
| Server mod / admin tool | any `.cs`, `exec`ed from a config, a library or `autoexec.cs` | when that `exec` runs |
| Client script, quick chat, key map | `quickchat.cs`, `keyMaps\*.cs`, `autoexec.cs` | client start-up |
| Shell and data scripts | inside `scripts.vol` | engine start-up |

A single-player campaign or training mission (its callbacks, its one player and squad, its end by `forceToDebrief()`,
the next mission, the `$mission::` variables it carries on): `references/script-kinds.md`, section 1.

`.mis` files are binary object trees made in the mission editor. Scripts do not create the map; they refer to its
objects by path (section 3) [S]. List the paths with `scripts/mis_tree.py`.

### 2.0 The order scripts load in [S]

**Start-up.** `console.cs` loads `stdlib.cs` (with `loadMission()`) once, then the data scripts, `autoexec.cs` and
`defaultPrefs.cs`, and on a dedicated server the server file and `server.cs` last [S]: so a server's `$pref::` settings
belong in its server file. Every step: `references/script-kinds.md`, section 7.

**Each mission.** `loadMission` runs `missionStdLib.cs`, the map script (which `exec`s its libraries), the `.mis`, then
`onMissionPreLoad()`, `initScoreBoard()`, `onMissionLoad()`. In load order: `stdlib.cs`, `missionStdLib.cs`,
`multiplayerStdLib.cs`, `DMstdLib.cs` or `CTFstdLib.cs`, a server's or a mod's library, the map script; the last
definition of a name wins. Step by step: `references/script-kinds.md`, section 7.

**A map inherits everything loaded before it, and has only what its `exec()` tree loads.** A simple `DM_` map writes
no scoreboard, no `player::onAdd` and no `vehicle::onDestroyed`, and has all three from `DMstdLib.cs`, which it execs
[S]. Every map has `stdlib.cs` and `missionStdLib.cs`; `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` and the
community's libraries only when the map or a file it execs calls `exec()` on them [S]. A function outside the tree
answers only if an earlier map left it defined, and nothing from a file's first syntax error on is defined: not the
function or block that holds the error, nor anything below it [R, 1.003r and 1.000]. So a question about a map is a
question about its whole chain, never its file alone, and a name matters only where something the map runs calls it
(`cs_read.py`; `--function NAME`). The checker warns on a call or a scoreboard column outside the tree.

### 2.1 What the server does when it loads a map [S]

The map's objects do not exist while its `.cs` runs at the top level: touch `MissionGroup` in `onMissionLoad` or
`onMissionStart`. `loadMission` first removes the `Pilot` blocks (`flushPilots()`) and deletes every `vehicle::`,
`structure::`, `turret::` and `trigger::` callback, the `<name>::` forms included, and `onSPClientInit()` (stock
`stdlib.cs`). Other functions and all globals stay; only a dedicated server cancels pending schedules [S; R, 1.004
and 1.000; a hosted game, R, retail 1.000]. The
steps in full: `references/script-kinds.md`, section 7.

### 2.2 Multiplayer map script [S]

A map script `exec`s `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`, defines `setDefaultMissionOptions()`
(`$server::TeamPlay` and the `$server::Allow...` switches), sets the pad values (`$healRate`, `$ammoRate`,
`$padWaitTime`, `$zenWaitTime`) and the ambient sounds in `onMissionStart()`, and the music in `onMissionLoad()`. The
skeleton: `references/script-kinds.md`, section 10; real maps of each game type: `references/corpus-map-scripts.md`.

**The team switches** (every case, the templates and the stock configs: `references/script-kinds.md`, section 3):
- **A dedicated server reads `$server::TeamPlay` and `$server::AllowTeam<Colour>` once,** when `server.cs` creates it;
  a map, the console or a mission change does not alter the team mode, allowed teams, hostility or drop groups after
  that [E, retail 1.000 and 1.004; R, 1.003r]. So a team server sets them in its config, as stock `Server_WAR.cs` does
  [S].
- **Only the Create Game screen** calls `setDefaultMissionOptions()` and `setDefaultMissionItems()` and reads
  `$server::AllowDeathmatch`, `$server::AllowTeamPlay` and `$server::disableTeam<Colour>` [R, 1.004; E, retail 1.000
  and 1.004]. A map that leaves a team out sets both `$server::AllowTeamBlue = false;` and
  `$server::disableTeamBlue = true;`, as stock `WAR_Martian_Standoff.cs` does [S].
- `$server::TeamDamage`, read by 1.003 and 1.004 only: the same section.

**Redefining a library callback.** The libraries already define `player::onAdd`, `vehicle::onAdd`,
`vehicle::onDestroyed`, `vehicle::onAttacked`, `setRules`, `initScoreBoard`, `getPlayerScore` and the pad triggers. A
callback keeps its engine name (no prefix), and **defining one again replaces the definition of every file before it
on the chain** (2.0): death messages, scoring, team-kill handling, CTF flag bookkeeping, and whatever a later library
added. So:
1. **Look at the chain:** `cs_read.py` prints each function of yours that replaces an earlier definition, with the
   files it replaces; the last one named is the one to copy (not stock, if a library after stock has its own).
2. **Copy that function and append what you add, showing the boundary.** Inside the copy, over the kept lines, a
   comment that says where they are from, as Dynamix's `DMstdLib.cs` opens its `vehicle::onDestroyed()` body with
   `// left over from missionStdLib.cs` (community: `// Taken from DMStdLib.cs`) [S, C]; the copy's own comments stay;
   then a blank line and the additions under a comment of their own. What was there still works: the texts of
   `deathMessages.cs` are still said because the copy keeps the `getFancyDeathMessage()` lines.

The checker warns when a map's callback calls none of what the chain's earlier definition calls
(`references/script-kinds.md`, section 10). The stock bodies whole, marked with the maps on which each is in effect:
`references/stock-callbacks.md`; the other forms the community used, and how a library given to other hosts adds to a
callback their map may define: `references/patterns.md`, section 5.

Campaign missions, server configs, the settings files (`quickchat.cs`, `deathmessages.cs`, `censor.cs`, `autoexec.cs`,
key maps) and the stock helper functions are in `references/script-kinds.md`.

## 3. Objects, ids, players and teams

- **Map objects** are named in the mission editor and addressed by path from `MissionGroup`:
  `getObjectId("MissionGroup\\Blue Base\\gate")` or `"MissionGroup/Blue Base/gate"` (inside `"..."` a backslash must
  be doubled). A **group path** is passed as the string itself: `order($herc, Guard, "MissionGroup/patrolPath")`. Most
  commands also accept the path string in place of an id, but not `getTeam` (a path reads `Neutral`: use
  `getTeam(getObjectId(path))`) [R, 1.003r and 1.000].
- **A bare object name reaches only an object at the root of the object tree:** a vehicle just made by
  `newObject("Name", ...)` is reached by its bare name until it is put in a group; once in MissionGroup it is not [R,
  all three exes]. Keep the id.
- **Editor numbers are not ids to keep**: the number the mission editor shows beside an object can change at each
  load, so a script names the object by its full path [S, Mission Editor readme]. Drop points:
  `references/script-kinds.md`, section 9.
- **Walk a group**: `%o = getNextObject(%group, 0);` then `%o = getNextObject(%group, %o);` until it returns 0 [S].
  **Do not delete inside the walk:** delete after it, or, to delete every child, ask `getNextObject(%group, 0)` again
  after each delete. `getNextObject(%group, %o)` with `%o` just deleted begins again at the first child, so the ones
  you keep are met again [E, 1.004 and retail 1.000; not run]; with the next child read before the delete, a run
  reached 59 of 60 [R, retail 1.000]. Bound a walk with a count, since one can fail to end and hang the server [R,
  1.004] (`references/commands.md`, `getNextObject`).
- **The server is id 2048; players are 2049 and up** (the host of a non-dedicated game is 2049) [R, 1.004];
  `getObjectId(0)` is 2048 and `isObject(0)` is `True` [R, 1.003r and 1.000]. AI vehicles belong to the server.
- **A player ID is not a vehicle ID** (the commands call it a player number).
  `playerManager::vehicleIdToPlayerNum(%veh)` gives 0 for an AI vehicle, so `if (%player)` tells a human from an AI (as
  OVStdLib does [C]). `playerManager::playerNumToVehicleId(%player)` is empty while the player is in the wait room
  before a drop-in, and after a death goes on giving the wreck: test it with `isObject()` and `isGroupDestroyed()` [R,
  1.004 and 1.000]. `getPlayerCount()` counts joined players, never AI [R, 1.004 and 1.000]. A player gone back to the
  wait room by Esc stays counted and keeps his vehicle until EXIT GAME [R, 1.000 server, 1.003r client], or until he
  enters the vehicle bay. Every case, and what is not known: `references/commands.md`, section 13.
- **A dot-operator variable on a player ID** (`%player.kills`) stays while the player is on the server, across a
  mission change too [C; R, retail 1.000]: a map that counts per map sets it back in `onMissionLoad()`
  (`references/patterns.md`, section 9).
- Player-directed commands (`say`, `messageBox`, `setHudTimer`, `fadeEvent`, `playSound`) take player IDs; world
  commands (`setPosition`, `healObject`, `order`) take vehicle or object ids [E].
- **Loop over players**:

```
%count = playerManager::getPlayerCount();
for (%i = 0; %i < %count; %i++)
{
   %player = playerManager::getPlayerNum(%i);
   %vehicle = playerManager::playerNumToVehicleId(%player);
   // ...
}
```

- **Teams.** `getTeam(id)` returns the team **name text** and `setTeam(id, team)` matches it: compare and assign with
  the starred tags (`*IDSTR_TEAM_YELLOW`, `*IDSTR_TEAM_BLUE`, `*IDSTR_TEAM_RED`, `*IDSTR_TEAM_PURPLE`) or the text
  (`"Yellow Team"`). Anything else (an unstarred tag, `"Yellow"`, `*IDSTR_TEAM_NEUTRAL`, 0, 16) makes the object
  neutral, and `getTeam` of a neutral object returns `False` [R, 1.004; 1.003r and 1.000]. Only bits 1, 2, 4, 8 are
  teams: `getTeamNameFromTeamId()` gives their team text and `False` for any other bit [R, 1.004 and 1.000]. `say()`
  wants the **unstarred** tag number (section 5). `getTeam` of a player ID gives that player's team [R, 1.004]. A new
  Herc is `Yellow Team` before any `setTeam` [R, 1.003r and 1.000].
- **Deathmatch has no teams:** with `$server::TeamPlay` false at the server's creation every vehicle is hostile to
  every other, whatever its colour [E, retail 1.000 and 1.004; R, 1.003r and 1.000]. `DMstdLib.cs`'s `vehicle::onAdd()`
  sets each player's vehicle Red and returns first for a vehicle with no player (`if(%player == 0)  // that's the
  server`) [S]: a script's AI keeps the team the script gives it, `Yellow Team` if none. Community deathmatch maps
  give theirs Purple (Gen. Raven's `DM_Death_From_Above.cs`) or Yellow (dolf kooz's `santagoad.cs`) [C]. What the AI
  then attack: `starsiege-ai-pilots`, section 5.

## 4. Callbacks the engine calls

**The engine calls only the first handler that exists** of `<objectName>::<kind>::<event>`,
`<scriptClass>::<kind>::<event>` (the "Script Class:" field set in the mission editor) and the plain
`<kind>::<event>`, for a vehicle, structure, turret or trigger: call the general function yourself if both should run
[E; the class form, `pinball::structure::onScan`, also in the M.I.B. tutorial, C]. Every case:
`references/handlers.md`.
- **Handlers are fixed when the vehicle is made,** from its name in `newObject` and its class: define a name's
  handlers at the top of a file, before the vehicles are made [R, 1.004, 1.000 and 1.003r]. The checker warns.
- **A class comes only from the `.mis`**; script copies (`cloneVehicle()`, `storeObject()`/`loadObject()`) keep it. A
  group's name is not a class [S; R, the same three]. So a clone of a player's vehicle has none: use the plain
  `vehicle::` handlers for it.
- **A `.mis` trigger is for a small area** (a doorway, a gate, a heal pad); a base or other wide area is checked with
  `getDistance()` from an object the base already has (its HQ building), not with a large trigger (`references/patterns.md`, section 2).
- **A trigger made by `newObject(name, SimTrigger)`** gets only the plain `trigger::` handlers, and is small [R, 1.004
  and 1.000].
- The 13 vehicle events: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`, `onArrived`, `onScan`,
  `onSpot`, `onNewLeader`, `onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E]. `damageObject()` calls no
  `onAttacked` [R, 1.004, 1.000 and 1.003r].

Names and arguments: the exe's callback tables [E] and the stock libraries' definitions [S]; a row's own tag says more.
What each callback is told, case by case: `references/handlers.md`.

| Callback | Arguments | When |
|---|---|---|
| `onMissionStart(%player)` | the first player's ID, may be left out [S, `HC2.cs`: `(%playerNum)`; E, 1.004] | the first player drops in from the wait room (not the server start, not a join, not a scripted `drop()`); it also starts the AI [S; R, 1.003r and 1.000]. It runs before that player's `vehicle::onAdd`, in the same tick [R, 1.003r]. Dynamix's beta game of tag, `SWARM_Mai_Lay_Dan.cs`, makes that player IT by it [S, pre-release] |
| `onMissionEnd()` | — | mission ends; in single player it was not called after `forceToDebrief()` [R, retail 1.000] (`references/script-kinds.md`, section 1) |
| `onSPClientInit()` | — | single-player mission is ready; stock missions set up actors here |
| `onMissionLoad()`, `onMissionPreLoad()`, `setAllowedItems()`, `initScoreBoard()` | — | called by stock `loadMission()` during a load (2.1), not by the engine (`setAllowedItems()` by 1.004's only) [S] |
| `setDefaultMissionOptions()`, `setDefaultMissionItems()` | — | called only by the Create Game screen, never on a dedicated server (2.2) [R, 1.004; E, retail 1.000 and 1.004] |
| `player::onAdd(%player)` / `player::onRemove(%player)` | player ID | player joins / leaves; inside `onRemove` the player is still counted and its data still readable [R, 1.003r]; `onAdd` does not run again at a mission change, so reset a joined player's state in `onMissionLoad()` [R, retail 1.000 server] (this and a rejoin: `references/dot-operator-variables.md`) |
| `vehicle::onAdd(%veh)` | vehicle ID | a vehicle (player or AI) enters the world: each drop-in, the first and every one after a death [C]; for a script-made vehicle inside `newObject` / `loadObject`, before the call returns [R, 1.004, 1.003r and 1.000] |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | ids | `%destroyer` is whoever last damaged the vehicle, or the vehicle itself when nobody did: test `%destroyer == %destroyed` before crediting a kill [S; R, 1.000 server]. After a `damageArea()` blast it is -1 [C; E, 1.004] (`references/handlers.md`). `getTeam(%destroyed)` still gives the wreck's team (stock `CTFstdLib.cs`) [S] |
| `vehicle::onAttacked(%attacked, %attacker)` | ids | each hit is one call, before its damage lands; the destroying hit too, then `vehicle::onDestroyed()` in the same tick [R, 1.003r and retail 1.000]. A collision calls it too, as it does damage, so a team mate's bump counts as an attack; no argument tells it from weapons fire [E, 1.004] (`references/handlers.md`). A heal here keeps a vehicle alive (`references/patterns.md`, section 13) |
| `vehicle::onScan(%scanned, %scanner, %string)` | ids | scan completes. The library's own handler is one line, `say(%scanner, 0, %string);`: keep it in yours [S]. An AI ordered, or a vehicle repaired, by a scan: `references/patterns.md`, sections 11 and 13 |
| `vehicle::onTargeted(%targeted, %targeter)` | ids | an AI pilot, even one that does not attack [R, 1.003r], or a player [R, retail 1.000] takes a vehicle as target; `%targeter` is an AI when `playerManager::vehicleIdToPlayerNum(%targeter)` is 0: test it before a `say()` (`references/handlers.md`). An `Attack` order does not always call it. An order given inside it is in stock (`training4.cs`, once, under a guard) [S]; not run |
| `vehicle::onSpot(%spotter, %target)` | ids | the artillery spotter's event (component 860, LTADS): the three stock definitions hand `%target` to the campaign's guns; `%target` is empty when the target is lost: test it first [S] (`references/handlers.md`); not a general "AI saw something" |
| `vehicle::onArrived(%veh, %where)` | ids | a vehicle, a player's too, reaches a guard point or path marker, once per arrival [S]. `%where` is not always the point reached (after `Guard` to x, y, z it is no object): test the vehicle (`references/handlers.md`). A patrolled path has no end event (`references/patterns.md`, section 14) |
| `vehicle::onNewLeader(%veh)` | id | group leader changed; also inside `order(v, MakeLeader, true)` [R, 1.003r and 1.000] |
| `vehicle::onDisabled(%veh)` | id | a flyer standing on the ground can no longer lift off [E, 1.004]; stock uses it for flyers only [S] (`references/handlers.md`) |
| `vehicle::onEnabled(%veh)` | id | as named; when it runs is not known |
| `vehicle::onNewTarget(%veh, %target)` | ids | a computer Herc or tank has chosen another target by itself; `%target` is 0 when nothing is left. Not for a player, a flyer, a drone or a target your script ordered [E, 1.004] (`references/handlers.md`) |
| `vehicle::onAction(%action, %value)` | text, text | campaign and training only: the player's cloak or active radar was switched; it gets no vehicle ID [E, 1.004]. Stock `squadActions.cs` hands it on to the squad [S] (`references/handlers.md`) |
| `vehicle::onMessage(%veh, %message, %_1, … %_9)` | id, text, ids | `%message` is `TargetDestroyed` (to every vehicle whose target was destroyed, a player's too; none for a destroyed structure) or one of the artillery's: `ArtilleryHit`, `ArtilleryMissed`, `ArtilleryFired`, `ArtilleryInRange`, `ArtilleryOutOfRange`, `ArtilleryOutOfAmmo`. `%_1` is the target the message is about [S, C] |
| `structure::onAttacked(%this, %attacker)`, `onDestroyed(%this, %destroyer)`, `onScan(%scanned, %scanner, %string)`, `onAdd`, `onDisabled`, `onEnabled` | ids | static shapes, and buildings made of a `.dis` file, without `onScan` [C; E, retail 1.000]; `onAdd` fires while the `.mis` loads, before `onMissionLoad` [R, 1.003r]. Stock hears a generator destroyed in play by its class handler (`WAR_Martian_Standoff.cs`'s `redGen1::structure::onDestroyed`) [S]. `damageObject()` on a structure nothing had attacked calls neither `onAttacked` nor `onDestroyed` [R, retail 1.000]; once a structure has been attacked, `onAttacked` runs for every damage event on it [E, 1.004] (`references/handlers.md`) |
| `turret::onAttacked`, `onDestroyed`, `onAdd`, `onDisabled`, `onEnabled` | ids | |
| `trigger::onEnter(%trigger, %obj)`, `onContact`, `onLeave`, also `onAdd`, `onEnabled`, `onDisabled` | ids | `%obj` is the object inside, for a vehicle its vehicle ID [S]; `onContact` repeats while the object stays inside [C] |
| `<path>::camera::waypointN(%this)` | — | a camera path reaches waypoint N, counted from 1; 1 runs as the path starts (`references/script-kinds.md` 2, "Cinematics") |
| `remote<Name>(%sender, args…)` | sender id | another machine called `remoteEval(target, Name, args…)` (section 7) [R, 1.003r and 1.000] |

There are no other `vehicle::` / `structure::` / `turret::` / `trigger::` events; a handler with any other name
(`vehicle::onKilled`, `vehicle::onDestoyed`) is never called [E], nor is one with another word for the kind
(`gate::building::onDestroyed`: a building is a `structure`). GUI and client-side hooks (`<Control>::onAction`,
`InitQuickChat`) are in `references/client-server.md`.

## 5. Core commands

Every command by purpose, with every note: `references/commands.md`, sections 1-10; the formatted-text tags
(`<f0>`…`<f6>`, `<jl>`, `<S#>`, ...; filter `<` from chat on a server): its section 12. The ones every script uses:

- `say(to, channel, text [, wav…])`: `to` is 0 (all), a player ID, or an **unstarred** team tag. `channel` is a number
  of the script's choosing (0–65535) that `killChannel()` and `flushChannel()` can silence; stock's death messages use 0
  (`references/commands.md`, section 1). While a line's sound plays, at most three more lines wait on its channel (the
  checker warns); two speakers take two channels (the same section, "Lines on one channel"). Also `messageBox(player,
  text)`, `setHudTimer`, `playSound`, `echo`.
- `getObjectId(path)`, `getDistance`, `getPosition`/`setPosition`: **`setPosition` takes the heading in degrees,
  `getPosition(v, rot)` gives radians** (`getPosition(v, d)` gives degrees) [R, 1.003r and 1.000]. A joined player's
  vehicle keeps its heading under `setPosition` [R, retail 1.000 server, 1.003r and 1.000 clients]. The map's middle
  is `$server::HudMapViewOffsetX`, `$server::HudMapViewOffsetY` [S] (`references/commands.md`, `setPosition`).
- `healObject(id, -50000)` is the usual kill [S; C; R, 1.004, 1.003r and 1.000]; `getTeam`/`setTeam` (section 3).
- `newObject`, `loadObject`, `cloneVehicle`: **a wrong vehicle or turret id, or a shape file in the wrong class (a
  `.dis` in a `StaticShape`), ends the server with no message** [C; R, 1.003r and 1.000]; an unknown class returns 0
  and the server goes on [R, 1.004, 1.003r and 1.000] (`references/commands.md`, `newObject`). An id the script first
  defined with `newHerc` and a data file works (`starsiege-data-scripts`).
- `schedule` (section 6); `dataStore`/`dataRetrieve` (values hung on an object).

## 6. `schedule()` rules

`schedule` stores **text** and evaluates it later, with no function running:

- **A `%local` named inside the text is empty when it runs**, and one inside escaped quotes is the literal text
  `%local` [R, 1.003r]. Concatenate the value in: `schedule("deleteObject(" @ %wreck @ ");", 5);` (the M.I.B.
  tutorial's rule).
- Quotes inside the text are escaped (stock `multiplayerStdLib.cs` [S]), or use single quotes:
  `schedule("say(0, 1, \"Go!\");", 3);` `schedule("say(0, 1, 'Go!');", 3);`
- End the text with `;` like any statement. A global named inside is read when the text runs; concatenated, its value
  at the call is used [R, 1.003r].
- **Polling is the last resort** (Fundamental rule 4). A repeating check is a function that schedules itself again,
  with a stop condition: only a dedicated server clears pending schedules at a map change
  (`references/schedule-and-eval.md`).
- **A function never schedules itself again with 0 seconds,** nor do two functions that schedule each other: the new
  text is due at once, then the next one, and the game hangs [E, 1.004; not run]. Use 0.1 or more: a dedicated server goes
  round its loop only 20 to 30 times a second, so much less gains nothing. A negative number counts as 0. A single
  `schedule(..., 0)` is fine (stock `missionStdLib.cs`, `checkDistance()`) [S].
- **Keep the text under 768 characters:** a longer one is written past the space the game has for it, which can crash
  it [E, 1.004; not run]. Put the work into a function and schedule only its call, `schedule("my_endRound();", 30);`.
- A syntax error inside the text shows up only when the text runs (`references/patterns.md` 8).
- **`flushConsoleScheduler()` cancels every pending schedule,** those the stock libraries made included [S]; in
  `onMissionEnd()` that costs nothing [C] (`references/commands.md`, section 5).
- **`schedule` returns the time it will fire, or `False`; there is no cancel by id** [E]. Stock `CTFstdLib.cs` cancels
  with a field (`%v.timer = schedule(...)`, tested in the scheduled function) [S]. A third argument ties the text to
  an object: deleted before the time, the text never runs [E; R, 1.003r and 1.000]; no corpus script passes one. Both:
  `references/commands.md`, section 5. A library that can cancel one call: `references/patterns.md`, section 3.
- **On a dedicated server a `schedule` made in `onMissionLoad()` of a later mission runs early** by the server's
  uptime: the clock restarts at 0 at the load and then catches up [R, 1.003r and 1.000; E]. Start a long timer from
  something after the load, such as a player's join (`references/servers-and-lifecycle.md`, section 4).
- Text forms (names in escaped quotes, names built in `eval` text, why a player's words must never go into the text):
  `references/schedule-and-eval.md`; with counts: `references/corpus-script-text-forms.md`.

## 7. Client and server

A hosting game runs a server and a client in one process; a dedicated server has no client; a joined player has only a
client. Game logic (callbacks, `order`, `setTeam`, spawning) lives on the **server**. Console lines and key binds run
in **client** context even on the host, so they bracket server work: `focusServer(); ...; focusClient();` (forgetting
`focusClient()` leaves the host unable to chat or use function keys [C]).

**`remoteEval(2048, Name, a, b)`** makes the server run `remoteName(<client's number>, a, b)`, and the server's
`remoteEval(%player, Name, a, b)` makes that client run `remoteName(2048, a, b)` [R, 1.003r and 1.000]. A `remote…`
function checks who is asking and never passes a player's text into `eval`, `schedule` or a file:
`references/client-server.md`, sections 2 and 8.

- **A server cannot read a client's `$global`, but it can show it:** `<V$name>` in a server's `say()` or
  `setGameInfo()` text is drawn as the value `$name` has on each player's own machine, with no `remoteEval`
  [R, 1.000 server, 1.003r client] (`references/commands.md`, section 12).
- **`postAction(vehicle, IDACTION_..., value)`** works only on a vehicle that exists, and a posted value stays until
  another is posted: end a posted move or turn with `IDACTION_STOP` 1 and a posted `IDACTION_FIRE` 1 with
  `IDACTION_FIRE` -1; 0 is not a release [R, 1.000 server, 1.003r client]. After the stop the same value posted again
  does nothing: post another one in between, `"-0.1"` before a 1 [E, 1.004]. By a reading of the exe, a posted 0 or
  fraction arrives as written only as text with a sign, `"-0"`, `"+0.5"` (the checker warns) [E, retail 1.000 and 1.004;
  not run]. Why, and every posted value: `references/commands.md`, section 4.
- **It is a client's script on its own vehicle.** A server's script that posted `IDACTION_SPEED` 1 or
  `IDACTION_STOP` 1 to a Herc it made, with nobody joined, ended the retail 1.000 server [R, 1.000; 1.004 not run]:
  move AI with `order()` (section 8). Servers do post shield actions to their AI [C]; the forms:
  `starsiege-ai-pilots`, section 8 (the AI skill's cases reference, sections 6-7).
- A scripted `drop()` never brings `onMissionStart`; on a client, `onCinematicStart()` runs at every drop [R, 1.003r]
  (`references/client-server.md`, section 7).

## 8. AI vehicles: the script side

**What the AI then does** (its `Pilot` fields and orders in play, Dynamix's default pilots, vehicles with no pilot, AI
limits, testing AI) is the skill `starsiege-ai-pilots`. Here is what a script must type. An AI vehicle is moved by
`order()`; its pilot works the throttle and stops by itself, so a script posts it no `IDACTION_SPEED` or
`IDACTION_STOP` (`starsiege-ai-pilots`, the rules to know first).

**Put a vehicle on the ground with `reDrop` on a standard map, with `setPosition` otherwise.** The vehicles of a
standard DM, TDM or CTF map, respawns included: `reDrop(%v)`. A chosen spot, the first load of more AI than the map
has drop points (redropped, they stack on top of each other), and novel game modes such as Overrun, whose `.mis` drop
points were not made for them: `setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5)` (`references/basics.md`,
"Making AI").

**AI act only after the first player has dropped in** (not a scripted `drop()`), then until the next mission load [R,
1.003r and 1.000]: `references/servers-and-lifecycle.md`, section 2. AI that never move or never fire, in the order to
check: `starsiege-ai-pilots`, "When AI misbehave".

**The `Pilot` block** (the M.I.B. tutorial's pilot function) in the map script holds `id`, `name` (shown when
targeted), `skill`, `accuracy`, `aggressiveness`, `activateDist`, `deactivateBuff`, `targetFreq`, `trackFreq`,
`fireFreq`, `LOSFreq`, `orderFreq` [S]. **Set all ten numbers:** a field left out is filled with nothing, and the AI
uses whatever value its memory held there [E, retail 1.000 and 1.004]; read from script it reads empty
(`references/script-kinds.md`, section 8). `cs_lint.py` warns of a block that leaves one out (`pilot-fields`). `orderFreq` is the one most often left out (`starsiege-ai-pilots`, section 1). `setPilotId(vehicleId, pilotId)` assigns it: only a vehicle takes a pilot, one
pilot may fly many; it returns nothing to test (the console prints `False`). **Pilot ids:** 0 and 16-24 are Dynamix's
default pilots, usable with no block of your own [S]; a block of your own takes 28 or more [C]. **Ids 1 to 15 read
only the campaign's squad roster**, which the campaign screen, training, a loaded game or `CampaignLoad()` fill and
a multiplayer game never does: a block of your own there is not used and the vehicle gets no pilot [E, 1.004; R,
1.004]. A vehicle given no `setPilotId()` flies pilot 0, and an id of 0 or 16 and up that names no block keeps the
earlier pilot [E, retail 1.000 and 1.004; not run]; which vehicles have no pilot and what they do:
`starsiege-ai-pilots`, section 3. A full block, its bare name, two
blocks on one id, a block across a mission change: `references/script-kinds.md`, section 8.

**`order(obj, keyword [, value…])`:** `obj` may be a vehicle, a turret, a group (every member gets it, those of the groups inside it too [E, 1.004; not run]; `Formation`:
`references/patterns.md` 15) or a path string. Keywords are not case-sensitive; an unknown one prints
`parseOrder: unknown order: <the first argument>` (a bare name: `unable to locate primary object`) [R, 1.003r and
1.000]. `order` returns `False` for every order: nothing to test [R, 1.003r and 1.000].
- **An order given in the tick `newObject` made the vehicle is often lost** [C]: give it from `schedule()` a second
  later (`references/commands.md`, section 3).
- `order()` and `setPilotId()` also take a joined player's vehicle: an order steers it while the order lasts [E, 1.004;
  R, 1.004], and `order(%v, Clear)` hands it back [E, 1.004]. A pilot so set stays and jitters the player's own aim
  [E, 1.004]. To leave players' vehicles out, test `playerManager::vehicleIdToPlayerNum(%v)` first: 0 is an AI.

Keywords and the values they take: the exe's order parser [E] and the stock missions' use [S]. What the AI does under
each: `starsiege-ai-pilots`, section 4.

| Keyword | Value |
|---|---|
| `Clear` | none |
| `Retreat` | none, or a group of markers to drive along: `order(%v, Retreat, "MissionGroup/Paths/Drone/Retreat");` (stock `training3.cs`) [S]; what the AI does with each: `starsiege-ai-pilots`, section 4 |
| `Attack` | target id, or `Pick(...)`; `0` empties the AI's target at once; what it then does (a guard goes home or retakes, an AI with no order retakes): `starsiege-ai-pilots`, section 4 [R, 1.000] |
| `Guard` | object, path/group string, or `x, y, z` (`order(%v, guard, %x, %y, %z);`; a Herc ignores the z, a flyer takes its height from it; scripts pass `getTerrainHeight(%x, %y)` [C]). A nav marker the script has just made reads `0 0` in that tick, and a Guard order to it then sends the AI to the map's origin: order it 1 s later (the checker warns) [R, 1.003r]. A flyer sent to `x, y, z` circles there and never lands: give it one marker (the checker warns) [R, 1.000, a Terran Dropship] |
| `Formation` | formation name, from `newFormation(name, x,y,z, …)`; stock has `Delta`, `SingleFile`, `Pickup`, `Att0`…`Att8` [S]. With a name that was never defined the order does nothing, and no message says so [E, 1.004; not run]; with no name, the squad's "Join On Me" order (stock `HA3.cs`: `order( "PlayerSquad/SquadMate1", Formation );`) [S] |
| `Speed` | `low`, `medium`, `high`; anything else means `low` |
| `MakeLeader`, `HoldFire`, `HoldPosition`, `Cloak`, `ShutDown`, `ZigZag`, `UseActiveRadar`, `Acknowledge` | bool |
| `Rotation` | a number or `true`: accepted [R, 1.003r and 1.000]; it gives the leader's group its formation slots anew [E, 1.004]; in no script of the corpus |
| `Height` (flyers only) | min, max |
| `FlyThrough` (flyers only) | `true` or `false`; on, the flyer passes its marker and does not land (`starsiege-ai-pilots`, section 4) [E, 1.004] |

**Order booleans accept only `true`, `on` or `set` as "on", in any case; any other value, `1`, `yes` and a missing
value included, means off** [R, 1.003r, run with `HoldFire`]. Two exceptions, both for flyers: `ShutDown` and
`HoldPosition` do the same with `false` as with `true` (`starsiege-ai-pilots`, section 4; the checker warns at
`ShutDown`), and `FlyThrough` is on for a word that begins with `t` or `1`, so `on` and `set` switch it off [E, 1.004;
not run]: write `true`, as stock does.
Stock `WAR_Martian_Standoff.cs` takes a turret off-line with `order( "MissionGroup/redBase/t1", shutdown, True );` [S].
`orderSquadMate(...)` is the same command with squad radio chatter. The stock formation pattern is three calls:
`order(leader, MakeLeader, true);` `order(leader, Speed, Low);` `order(groupPath, Formation, name);` [S].

## 8b. Maps, menus and files

- A new map is a `.mis` and a `.cs` of the same name; do not change a stock `.ted.vol` (clients whose copy differs
  cannot join). The game reads only files in its resource index: after adding a map file, go back to the main menu,
  Multiplayer again, then pick it. Picking a map in Create Game runs its `.cs` at once. Details:
  `references/script-kinds.md`, section 9.

**Testing** [C]: enable the console (click the small white mark under the version number on the main menu, or put
`console::enable(true);` in `autoexec.cs`), host the map, and open the console with `~`. `$Console::logMode = 1;`
writes the console to `console.log` [R, 1.004]; read it back with `scripts/log_errors.py`.

## 9. Checklist before delivering a script

1. Every statement ends with `;`, including `};` after a data block, as every stock `Pilot` block has it [S]. A
   function's closing `}` takes **no** `;` (a lone `;` is a syntax error, which drops the rest of the file). A block
   closed with `}` alone is a syntax error on the line after it that loses the block itself and the rest of the file
   [R, 1.000]; `cs_lint.py` reports it.
2. Braces and parentheses balance; no `/* */`; no `.5`; no `++%i`; `for` has all three parts; keywords are lower case.
   The file is plain ANSI text: no curly quotes pasted from a document, no UTF-8 or Unicode save. A UTF-16 file runs
   nothing and prints no error, and `exec` still returns `True` (`references/language-details.md`).
3. Callback names use `::`, are spelt exactly as in section 4, and take the listed arguments.
4. No function is named like an engine command or starts with `ID`, unless overriding on purpose.
5. Every called name is an engine command, a stock library function the script `exec`s, or its own function.
6. Every `%local` that is read is a parameter or was set in the same function (a typo here is silent: the variable is
   just empty); `$globals` and array keys are spelt alike wherever they are set and read, each with its `$`. No
   `%locals` named inside `schedule()` text: concatenate them.
7. Conditions use `==`, not `=`. String comparisons match case exactly.
8. Team checks use `*IDSTR_TEAM_…` with `getTeam`/`setTeam` and the bare tag with `say`.
9. Player IDs and vehicle IDs are converted before use; AI vehicles (player ID 0) and players without a vehicle
   (`playerNumToVehicleId()` gives nothing: `if (%vehicle)`, or `%vehicle != ""` as Dolf Kooz's `pickPlayer()` tests)
   are handled.
10. `order()` keywords are from section 8, booleans are `true`/`false` (never `1`/`0`), speeds `low|medium|high`; the
    value printed for `order()` or `setPilotId()` is not tested (there is none).
11. A script that redefines a callback has looked at its chain: the function is a copy of the last definition on the
    chain with a comment that says where it is from, then a blank line and the additions (2.2).
12. Top-level code does not touch map objects (2.1). Every vehicle the script makes has a valid class and id (a wrong
    one ends the server) and a pilot id of a default pilot (0, 16-24; one given none flies 0 [E]) or of a block of its
    own (28 or more) in a file that is loaded, never 1-15; it is `reDrop`'d or placed above the ground, and is either
    moved into MissionGroup or deleted in `onMissionEnd()`; so is every shape it makes (a group of its own:
    `references/patterns.md`, section 10). An object moved into MissionGroup needs no delete: the next load deletes
    MissionGroup with its members [S; R, 1.003r and 1.000]. A self-rescheduling function stops when the mission ends: a
    dedicated server drops pending schedules at a mission change, a hosted game does not
    (`references/servers-and-lifecycle.md`, section 3).
13. Paths match the mission's object tree exactly, with `\\` doubled inside quotes; objects are named by id or full
    path, not by a bare name (it reaches only an object still at the root), and `getTeam` gets the id.
14. Every `remote…` function checks its sender and arguments, as the community admin scripts do [C]: any machine
    that can call `remoteEval` can run it (section 7).
15. The scoreboard is built once, never on a timer; commands are used on their side only (`side` column of the commands
    table); a test server is not public (`$Server::HostPublicGame = false; $ServerHeartBeat = false;`; left true, a
    1.004 server stalls every two minutes on its heartbeat and its clients freeze [E, 1.004; R, 1.004]:
    `references/servers-and-lifecycle.md`, section 7).

Even the shipped game scripts make these mistakes; the list, for calibration: `references/fixing-scripts.md`, section 2.
