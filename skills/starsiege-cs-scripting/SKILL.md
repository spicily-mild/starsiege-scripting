---
name: starsiege-cs-scripting
description: Write, review, debug or explain Starsiege (Dynamix, 1999) .cs console scripts - multiplayer map scripts, campaign missions, dedicated-server configs, server mods and admin tools, client scripts, quick chat, key binds, AI orders, triggers and callbacks. Use this whenever a task touches a Starsiege script, mission or server, mentions Hercs, MissionGroup, remoteEval, missionStdLib/DMstdLib/CTFstdLib, vehicle::onDestroyed or similar callbacks, or asks why a Starsiege script "does nothing", why AI stand still, or what happens to objects at a mission change on a dedicated server - even if the user only says "my map script" or pastes Torque-looking code from this game. The language looks like Tribes 2 / Torque Script but is an older dialect with different rules, and the bundled checker (scripts/cs_lint.py) catches the mistakes that the game itself hides, so consult this skill before writing a single line. For the dat*.cs vehicle/weapon definition files use starsiege-data-scripts instead; for how AI pilots behave (what a Pilot block's fields and the orders make them do, how many a server holds) use starsiege-ai-pilots together with this skill.
---

# Starsiege `.cs` scripting

**Before anything else, read `references/basics.md`** (the basics card: the rules of the game and the mistakes they
stop). Then: find a script that already does what you want (`references/corpus-usage.md`, the M.I.B. documents) and
cite it, or call it an untested idea; one new thing per run; after every run `scripts/log_errors.py` on the console.log; run
`cs_lint.py` on every file. Never use a command that is not in `scripts/cs_command_reference.csv`.

Scope: the console script language and game commands of **Starsiege retail 1.000–1.004** (Dynamix, 1999) and the 2021
community exe (prints `V 001.003r`; written 1.003r). Every statement carries its evidence, because a wrong rule costs
the user a silent failure. A rule written with no tag is settled knowledge of the game, from players and scripters who
know it well, and outranks every tag. The tags, in the order of trust:

- **[S]** observed in the scripts shipped with the game;
- **[C]** from community scripts and tutorials that ran on real servers, credited by handle;
- **[R]** seen in a game run, with its exe version (1.004, 1.003r, retail 1.000): about 400 statements;
- **[E]** read from the game executable (command usage text, decompiled handlers, the parser): it explains, and never
  overrules the others.

The builds work the same, except that later builds add functions: a fact seen on one exe holds for the
others unless it is about a function a later build added (a client of 1.004 needs a new vehicle id defined before the
join just as a 1.000 client does). Where the builds differ, this skill states 1.004's behaviour.

**The rules to know first** (each is explained below):

- `schedule` and `eval` take script text with its own `;`; a `%local` named inside scheduled text is empty when it
  runs [R]: concatenate it, `"f(" @ %x @ ");"`.
- Hook the event itself: never a timer from start-up, no polling loop where an event exists. Where none does (a novel
  game mode, the map view's opening), a self-scheduling check is the way, with a stop condition (section 6).
- A player and the vehicle are two objects; joining is not spawning; vehicle actions need a vehicle that exists.
- Every vehicle a script makes survives a mission change unless the script removes it; AI act only after the first
  player has dropped in. Ghost objects build up on long-running servers (`references/servers-and-lifecycle.md`).
- Deathmatch has no teams. The scoreboard is a table: each column names a function (any function, the map's own
  included), each cell is its return for the row's player or team; it is built once per map load, never on a timer
  (`references/basics.md`, "Scoreboard"; what each game type puts in it: `references/patterns.md`, section 9).
- `remoteEval(target, Name, args)` runs `remoteName(<sender's id>, args)` on the target, both ways [R] (section 7).

Every statement that rests on the exe alone carries [E]. A tag on a heading, or on the sentence that opens a list or
a table, covers what is under it; advice carries none (`commands.md`, `client-server.md` and `basics.md` say at their
top what an untagged line there rests on). **Order of trust: the untagged rules, [S], [C], [R], then [E]**: an [E]
statement that disagrees with a working script is the one to doubt. This describes behaviour; it is not source.

## Fundamental rules

Two rules decide which code is actually in effect. Everything else rests on them.

1. **A loose file beats a volume.** A `.cs` file inside a volume is overridden by an unpacked `.cs` file of the same
   name in the folder where the `.vol` or the other libraries are. To change a stock script, put an edited copy beside
   the volume or in the launch folder; delete it to get the stock one back. [R; S, the Mission Editor readme].
2. **The last one loaded wins.** If one of your functions or `$global` variables has the same name as another's, the
   scripts that run after yours, the map script included, overwrite it. A function or `$global` defined again by a
   script that runs later replaces the earlier one, silently. So the order scripts load in (section 2.0) decides everything: the libraries, then the map script, and
   inside a file, whatever is written after an `exec` wins over what that `exec` brought in. Give your own functions and
   globals names nothing else uses, unless replacing is the point. [R]

## 0. How to work on a Starsiege script

0. **Read the script before anything else,** the way the game loads it: `python -I <this skill>/scripts/cs_read.py MAP.cs`
   prints what the map is meant for (its prefix and its author's own words), what the game loads in what order, which
   definition of every function is in effect and what it replaced, the scoreboard with each column's function and
   where its values change, and what is outside the tree. The steps it follows, and a worked reading:
   `references/reading-scripts.md`. A statement about a script that was not read this way is a guess.
0b. **Look at real scripts first** and write what they write: in `references/`, `corpus-usage.md` has a card per
   command (search `## commandName`), and `corpus-callbacks.md`, `corpus-functions.md`, `corpus-variables.md` and
   `corpus-map-scripts.md` (a skeleton per game type) the same for callbacks, functions, variables and maps. Scripts
   that were run in the game, with what the run showed: `examples/`. Repairs:
   `fixing-scripts.md`; learning: `learning-path.md`. Where the scripts are silent, say the answer is not yet known.
1. **Decide which kind of script it is** (section 2): each has a fixed skeleton and a fixed moment at which the game
   loads it; most "my script does nothing" reports are a script of one kind written as another.
   For a map, **the prefix of its file name says what the map is meant for**: usually its game type, and the game
   type names the library it is built on: `DM_` deathmatch and `CTF_` capture the flag (stock), `C&D_` Command &
   Destroy (Gen. Raven), `RACE_` NASHERC racing (`NASHERCstdLib.cs`), `OV_` Overrun (`OVStdLib.cs`), `DUEL_`
   (`duelStdLib.cs`), `CNH_` C&H (`CnHStdLib.cs`), `CVH_` Cybrid vs. Human, `H&S_` Hide & Seek, `FTAG_` Flag Tag,
   `PB_` PaintBall, `KOTH_` King-of-the-Hill, and more; sometimes the clan, league or server it was made for (`SSL_`
   the SLA Starsiege League, `DOE_`, `IHI_`) [C]. Read it first, with the authors' own words: the
   `setGameInfo("... GAME TYPE: ...")` line, the comments at the head of the file, the welcome `say()`, and the `exec`
   lines. Review the script against what it is meant for, never as a generic map. Each prefix, with what its maps
   exec, define and call: `references/corpus-map-scripts.md`.
2. **Call only names that exist.** No name is checked when a file loads [E]; a misspelt command prints `<name>:
   Unknown command.` only when the line runs, and the script carries on wrongly [R]. A name not in
   `references/command-index.md` (all 763 commands), not a stock library function and not the script's own is none.
3. **Drop habits from Tribes 2 / Torque Script and C.** Section 1.5 lists what this dialect lacks. The usual wrong
   guesses: `$=`, `SPC`, `new`, `datablock`, `switch`, `/* */`, `++%i`, `.5`; `%obj.method()` calls only a function named `dot_op_method` (1.5).
4. **Run the checker on everything you write or review.** It needs only Python 3:

   ```
   python -I <this skill>/scripts/cs_lint.py file.cs            # --mis map.mis: object paths; --exe 1000: for retail 1.000
   python -I <this skill>/scripts/mis_tree.py map.mis           # the object paths a script may use
   python -I <this skill>/scripts/cs_read.py file.cs            # the reading: load order, what is in effect (step 0)
   ```

   It reports syntax errors, unknown commands, wrong argument counts, unset `%locals`, bad team tags and orders,
   callbacks never called, missing paths, and the mistakes the game runs showed. Each finding ends with its rule's
   name in brackets (`[unset-local]`): `--rules` lists the rules, `--disable NAME` leaves one out, `--strict` adds the
   style-level ones. Fix every finding or say why it is
   intended: `// cs_lint: ok, <why>` at the end of a line passes that line's warnings (never a syntax error; the
   summary counts them), `// cs_lint: skip-file` marks a whole file wrong on purpose; without Python, walk section 9
   by hand.
   A script for retail 1.000: `--exe 1000` reports each call to one of the 79 commands 1.000 lacks (column
   `retail_1000` of the command table: every `ME::`, `LS::` and `Popup::` command among them), which 1.000 answers with
   `Unknown command` [R, 1.000]. The mission editor came with the 1.003 patch and starts with the `-me` argument [S,
   the 1.003 readme and the Mission Editor readme].
   A library the script `exec()`s that is not in its folder (a community library, a server's own): give the file with
   `--lib PATH`; without the file, `--allow NAME` (`--allow 'Salv_*'` for a whole prefix) accepts the names the script
   is told it defines, and the answer says those calls were not checked.
5. **Say what was and was not verified.** Passing the checker means correct syntax and real names; behaviour still
   needs a run in the game: say so, and how to test it (section 8b; a test of AI needs one player to drop in).
6. **Name the source of every fact.** The stock scripts' code is quoted where it is needed, with its file (`references/stock-callbacks.md` has the stock library callbacks whole); community code likewise, credited by its author's handle: it was shared to be used and improved. Read a community script with the same care as a stock one (`cs_read.py`, the checker): many are experimental, so say what it does and what it rests on before relying on it.

**Where each kind of fact lives.** One home each: read it there, and when adding a fact write it there; any other
file gives it one line and points.

| Kind of fact | Its one home |
|---|---|
| The language: tokens, statements, values, scope, syntax errors | this file, section 1; every case: `references/language-details.md` |
| A command: its arguments, what it returns, what the runs showed | `references/commands.md` (does a name exist: `references/command-index.md`) |
| How to read a script: the steps, the reader tool, a worked reading | `references/reading-scripts.md` |
| A kind of script: skeletons, settings files, stock library helpers, the load order, maps and files; the stock vehicle ids with each vehicle's name and class (for `newObject`, `allowVehicle`) | `references/script-kinds.md` (vehicle ids: section 6) |
| A callback: its name and arguments (this file, section 4); how the engine picks the handler | `references/handlers.md` |
| The stock libraries' callbacks and scoreboard functions, their code whole | `references/stock-callbacks.md` (generated) |
| Dot-operator variables; `schedule()` and `eval()` text | `references/dot-operator-variables.md`; `references/schedule-and-eval.md` |
| Two machines: client and server, `remoteEval`, joining and the drop, the console, key binds, GUI | `references/client-server.md` |
| The keys each stock key map binds, and the keys none binds (generated) | `references/stock-key-maps.md` |
| A running server: the mission lifecycle, what survives a mission change, the clock, running and restarting one | `references/servers-and-lifecycle.md` |
| How to build something: worked patterns, missing features, limits and crash causes | `references/patterns.md` |
| What a script types for an AI: the `Pilot` block, pilot ids, `setPilotId`, `order` words | this file, section 8; `references/script-kinds.md`, section 8 |
| What the AI then does with its fields and orders; how many AI a server holds | the skill `starsiege-ai-pilots` |
| What a `dat*.cs` line defines: vehicles, weapons, components; defining a vehicle id | the skill `starsiege-data-scripts` |
| How real scripts write a thing (counts and examples, generated) | `references/corpus-*.md`; the basics card: `references/basics.md` |

## 1. The language

### 1.1 Tokens

- **Comments**: `//` or `#` to end of line. No block comments; `/*` is a syntax error [E; stock scripts use both forms, S].
- **Variables**: `%name` is local, `$name` is global. A name is a letter or `_` followed by letters, digits, `_` and
  `:`; so `$server::TeamPlay` is one variable [E]. Variable, function and command names are **not** case-sensitive
  [R].
- **Identifiers** may contain `:` too. `vehicle::onAdd` is a single name, and so is a mistyped `vehicle:onAdd` (a
  different name that the engine never calls) [E].
- **Tags**: any word starting with capital `ID` plus at least one more character (`IDSTR_TEAM_RED`) is a tag, not an
  identifier. A function cannot be named `IDwhatever` [E].
- **Keywords** (lower case only: `If`, `Else`, `While`, `For`, `Return` and `Function` are syntax errors that lose the
  rest of the file [R, 1.003r and 1.000]): `if else while for break continue return function instant`; `nil`, `class`,
  `global` are reserved. `If` or `Function` is just a word, and the statement fails to parse. `true` and `false` are
  not keywords (see 1.4).
- **Strings**: `"..."` on one line with escapes `\"`, `\\`, `\n`, `\t`, `\xHH`. `'...'` is also a string, with no
  escapes [E], handy inside `schedule("... 'text' ...")`; a backslash keeps the next character, both kept: `echo('a\',\'b');` printed `a\',\'b` [R].
- **Numbers**: `12`, `0x1F`, `1.5`. A float needs digits on both sides of the point: write `0.5` and `5.0`, never `.5`
  or `5.` [E]. A bare number with a leading zero is decimal, the zero dropped: `0101` is 101, `010`
  is 10, `08` is 8 (not octal) [R, 1.004, 1.000 and 1.003r].
- **Bare words are strings.** `order(%v, guard, true)` passes `"guard"` and `"true"` [E]. Given as a value, a bare word can
  come back in another case (`a` read back `A` [R]): quote text whose spelling matters (`references/language-details.md`).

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
  index 0. The operators give the same on every kind of variable but one case: on a dot-operator variable holding
  `true`, `++`, `--`, `+=`, `-=`, `*=` read it as 0 (`%v.x = true; %v.x++;` gives 1) [R, all three exes]: count with numbers.
- A function may be defined anywhere, also after its callers or inside a function or an `if`/`while`/`for` body: it
  exists once that code has run, and each later run replaces it (before: `Unknown command`; in `if (false)`: never) [R]. Defining a name again **replaces** the old
  function: the definition executed later wins, function or global, wherever it sits in its file [R, 1.003r and
  1.000]; a script function named like an engine command hides the command for every script, in every later map too.
- **Give your own names a prefix**: a short string at the start of the name itself, on functions and `$globals`
  alike, above all in a library: `claude_getKills()`, `DM_getKills()`, `$DM_herc1` next to `$TDM_herc1` (the test
  scripts behind this skill start their names with `claude`/`CLAUDE`). A reviewer can then trace each name to its file
  and spot a mixed-up name at once, and a name of yours never replaces a library's or an engine command by accident
  (above). In a test use bespoke, descriptive names; a shipped script may use short ones, since every name costs disc
  space and parsing on the slow engine, but still descriptive and distinct from every retail name: abbreviate, keep the
  prefix. A community script is read by strangers, who must see where each name comes from and why: a game mode's
  names come from files several `exec()` calls deep, and a name that could be another script's, or the game's, sends
  the reader through every file of the chain, minutes or hours for a job of seconds. The case: SQCGen 3.1 passes
  `say()` the words `"MyTeam"`, `"MyTarget"` and `"MyTeamMyTarget"`, where stock `quickchat.cs` lists `"Team"`,
  `"Target"`, `"TargetTeam"`: nothing shows whether such a word is the game's or the script's own [C].
- **`::` is not a prefix: it is the class syntax, `ClassName::name`.** The class's name goes in front of the
  function's name, followed by two colons: `pinball::structure::onScan` for a structure whose script class is
  `pinball` (the M.I.B. tutorial, chapter 1), `vehicle::onAdd`, and the classes the libraries put their functions in
  (`Nova::`, `QSSP::`, `Mercs::`, `qcx::` in SQCGen, stock's `OptionsVideo::`) [S, C]. A prefix is part of the name:
  `claude_getKills()`, not `claude::getKills()`.
- Always `return` a value explicitly. A function without `return` hands back whatever its last expression left behind,
  which some community libraries rely on by accident [C].

**Data blocks** (pilots, briefings) and **tag definitions**:

```
ClassName objectName { field = expr; other = expr; };
IDMY_TAG = 00999001, "text";
```

Never define a tag with id 0: "Darkstar relies on the fact that SimTag id zero is never defined" (Dynamix's note at the top of `sim.strings.cs`) [S].
A tag is defined once: defining its id again prints `Error: id <id> already defined to a tag.` (the id without its
leading zeros: `09900001` printed `9900001`) and the first text stays (unlike functions and `$globals`, where the later definition wins); no command removes or replaces a tag
[R, 1.000 and 1.003r]. So a file of tags is executed once per session (guard it with a `$global`), and a tag's text
is changed only by being the first definition: a loose `sim.strings.cs` in the game folder is executed by stock
`console.cs` at start-up instead of the copy in `scripts.vol` (Tarazedi MOD, ShatteredStar; `cure.zip`) [S, C]; a
mod's own text takes new tags of its own (Tarazedi's later `gSim.Strings.cs`) [C]. Ids starting `09` are used by no
stock or corpus tag (a tag `IDMY_TAG = 09900001` worked like a stock one) [R, 1.000 and 1.003r].

### 1.3 Expressions

Precedence, loosest first: assignment; `||`; `&&`; `|`; `^`; `&`; `== !=`; `< <= > >=`; `@` (string concatenation);
`<< >>`; `+ -`; `* / %`; unary `! ~ -` and `*` (tag text); `.` (field) [E].

- `@` joins strings: `"Kills: " @ %n` (`$+` is a synonym). `strcat(a, b, ...)` does the same [E].
- `!x` is "not" in stock (`if(!$ME::Loaded)`, `if(!$playerNum.killed)`) [S]: the opposite of `if` for every value,
  text included (`!"abc"` true, `!"1abc"` false); as a value `!1` is 0, so `%t = !%t;` toggles; it binds tighter than
  `==` (`!5 == 1` is `(!5) == 1`) [R, all three exes].
- `*IDSTR_TEAM_RED` is the **text** of a tag (`Red Team`); bare `IDSTR_TEAM_RED` is its **number**. `*` works on any
  expression that holds a tag number: `*(%tag)` [S].
- Arrays are name pasting: `$score[%i]` is the variable `$score` followed by the value of `%i`; `$grid[1,2]` is
  `$grid1_2`; `$sin0` and `$sin[0]` are the same variable. Keys may be any text. There are no array objects or
  lengths; keep the count in another variable and loop over the entries. Every distinct name ever used stays in memory
  until the game exits (about 90 bytes each; `deleteVariables` gives little back) [E; R, 1.003r]: key a long-lived
  roster by fixed slots, not by ids that keep rising.
- **Dot-operator variables** (the M.I.B. Scripting Tutorial's name for them, chapter 10): `%vehicleId.variable`,
  `%player.variable`. Before the dot the one that owns the variable (a player ID or a vehicle ID), after it the
  variable that belongs to it: `%vehicleId.name = getHudName(%vehicleId);`. Every variable holding the same vehicle ID
  names the same one; `%player.kills` and `%vehicleId.kills` are two different variables, because a player ID is not a
  vehicle ID [C]. One never set reads empty: test `!%v.flag`, not `== false` [R]; in a sum it counts as 0, as all text that is not a number does (`"abc" + 1` is 1 [R]), so `%player.kills++` on an unset one gives 1. How long they last, what a bare name
  or a path before the dot reaches, players' numbers and `dataStore()`: `references/dot-operator-variables.md`.

### 1.4 Values and comparisons

- Every value is a string. `+ - * /` work on floats; `% & | ^ << >>` on integers [E].
- **`if` reads text as True/False or as a number** [R, 1.000, 1.003r and 1.004]: `if ("abc")`, `if ("0")`,
  `if ("False")` and `$v = "abc"; if ($v)` are false; `"True"`, `"true"`, `"1abc"` and `"0.5"` are true. So a name or
  a word held in a variable tests false: to ask "is anything there", compare with the empty string
  (`if (%name != "")`, as stock `CTFstdLib.cs` does: `if (%color != "")`) [S]. The empty string is false: `%x = ""`, a `%x` never set and a `$global` never set each gave
  `if` false, `!` true, `== true` false, and also `== false` false [R, 1.003r and 1.000]: test `if (%x)` or `!%x`,
  not `%x == false`. A dot-operator variable never set on a Herc gave `== 0` true as well [R, 1.003r and 1.000], so stock's `if (%vehicle != 0)` skips an empty `%vehicle` as `if (%vehicle)` does.
- `==`, `!=`, `<` … compare **as numbers** when both sides look like numbers (`"5" == "5.0"`, `"05" == "5"`, `"5" < "10"`
  true); otherwise as text, **case-sensitively** (`" 5" == "5"`, `"1abc" == "1"`, `"guard" == "Guard"` false) [R].
- `== true` and `== false` on text, and a number against text (`"1abc" == 1` is true, `%name == 0` is true for any
  non-numeric name), have surprises: test `if (%x)` or `!%x`, and to force a text comparison append the same
  character to both sides, `%a @ " " == %b @ " "` [C; R]. The cases: `references/language-details.md`.
  `== false` is true only for `"False"` and `"0"`, so a command's returned `False` tests `== false` true
  (community `isGroupDestroyed(%veh) == false` works) and `!` works on it as well [R, 1.000, 1.003r and 1.004].
- `True` counts as 1. Engine commands return the strings `True` / `False`; a command with no return value prints
  `False` too (`setPilotId`, `order`): not a failure, do not test it [E; R]. Dividing by zero gives `+INF` [R, 1.004].
  A computed number is kept as text of 6 significant digits: `12288.123456 + 0` is `12288.1`, `1234567 + 0` is
  `1.23456e+06`; 1.004 and 1.003r cut the sixth digit off (`0.1 + 0.2` is `0.299999`), retail 1.000 rounds it (`0.3`).
  A bare number is cut so when assigned (`%x = 12288.123456;` holds `12288.1`); quoted text keeps every digit until
  arithmetic touches it [R, all three]. Positions keep more (`12288.5` read back exactly) [R].
- An unset variable is the empty string [R, 1.003r and 1.000]. Missing call arguments are unset; extra ones are ignored [E].
- Built-in helpers are few: `floor`, `sqrt`, `randomInt` (both ends included), `randomFloat`, `strlen`, `strcat` and
  `strAlign(n, left, s)`, which cuts `s` to its first `n` characters: the only substring there is [R, both exes;
  `references/commands.md`, section 7]. Round with `floor(x + 0.5)` (numbers of zero or more: `floor()` cuts a negative toward zero, `floor(-2.7)` is `-2`, `floor(-0.5)` is `0` [R, 1.000], so take the sign off first; the community's `round()` and `roundTo2dec()`: `references/patterns.md`, section 7). There is no abs, min, max, trigonometry or search
  function: `references/patterns.md` shows how scripts build them (community libraries already search, cut and split
  text in plain script: section 7 there).

### 1.5 Not in this language

`switch`/`case`, `do`, `?:`, `/* */`, prefix `++`/`--`, `$=` and `!$=` (use `==`, `!=`), `SPC` / `TAB` / `NL` (use `@
" " @`), `new Class()`, `datablock`, `package`, class methods (`%obj.f()` calls `dot_op_f`, below), real arrays, string functions
beyond those in 1.4 [E].

**`%var1.var2(args)` calls the script function `dot_op_var2(%var1, args)`** [R, 1.003r and 1.000]; with no such
function the console prints `dot_op_var2: Unknown command.` (`references/dot-operator-variables.md`).

### 1.6 Where variables live

- Inside a function, `%x` belongs to that call and is gone when it returns [E].
- **At file scope `%x` works**: with no function running it is kept in the global table, shared by all top-level code
  of every file, and invisible inside functions. A top-level `for (%i = 0; ...)` is fine. If the file is `exec()`ed
  from inside a function, its top-level `%` variables are that function's locals instead, so prefer `$globals` for
  anything that matters [E].
- `eval(text)` runs at once in the caller's frame and can read and set the caller's `%locals` [E].
- `schedule(text, seconds)` and menu-order code run **later, with no function running**: the caller's `%locals` are
  empty there [R, 1.003r]. Paste their values into the text (section 6).
- Globals, and every function that is not a vehicle/structure/turret/trigger callback, **survive a map change**. A map
  script must set its own state rather than assume a clean slate [S, `stdlib.cs` `loadMission`].

### 1.7 What happens on a syntax error

The console prints `<file> Line: N - SYNTAX ERROR.` [R]. The complete top-level statements **before** the error still run;
the statement containing the error (for example the whole function it is in) and **everything after it in the file**
are dropped without further messages. One missing `;` near the top of a mission script silently removes most of the
mission's behaviour. Only the first error is reported. `exec` reads the whole file before running it: the lines above
an error run, those below do not [R, 1.003r and 1.000]. The forms that lose the rest of a file, one by one: `references/language-details.md`.
An `if` chain or nest of 24 (an `else if` counts one deeper) is a syntax error, and ends the server in `eval()`
text [R, 1.004 and 1.000]: split it into separate `if` blocks; `references/language-details.md`.

## 2. Kinds of script

| Kind | Where | Loaded |
|---|---|---|
| Multiplayer map script | `multiplayer\<Map>.cs` beside `<Map>.mis` | by the server, on every load of that map |
| Game-type library | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | `exec()` from the map script |
| Campaign / training mission | `campaign\...\<Mission>.cs` | single-player mission start |
| Dedicated server config | `Server_*.cs` in the game folder | command line |
| Server mod / admin tool | any `.cs`, `exec`ed from a config, a library or `autoexec.cs` | when that `exec` runs |
| Client script, quick chat, key map | `quickchat.cs`, `keyMaps\*.cs`, `autoexec.cs` | client start-up |
| Shell and data scripts | inside `scripts.vol` | engine start-up |

A single-player campaign or training mission (its callbacks, its one player and squad, its end by `forceToDebrief()`,
the next mission, the `$mission::` variables it carries on): `references/script-kinds.md`, section 1.

`.mis` files are binary object trees made in the mission editor. Scripts do not create the map; they refer to its
objects by path (section 3) [S]. List the paths with `scripts/mis_tree.py`.

### 2.0 The order scripts load in [S]

The exe runs `console.cs`, which loads the string tables, `stdlib.cs` (with `loadMission()`), the volumes, the data
scripts and `autoexec.cs`. Starting a mission runs `loadMission`: `missionStdLib.cs`, the map script (which `exec`s its
libraries), the `.mis`, then `onMissionPreLoad()`, `initScoreBoard()`, `onMissionLoad()`. Later definitions replace
earlier ones: `stdlib.cs` < `missionStdLib.cs` < `multiplayerStdLib.cs` < `DMstdLib.cs` / `CTFstdLib.cs` < the map's
own. Step by step: `references/script-kinds.md`, section 7.
**A map inherits everything loaded before it.** That is what a library is: a simple `DM_` map writes no scoreboard, no
`player::onAdd` and no `vehicle::onDestroyed`, and has all three, because it execs `DMstdLib.cs`, which defines them;
`loadMission()` then calls `initScoreBoard()` and finds the library's [S]. So a question about a map is a question about
its whole chain in the order of execution, never about its file alone (`scripts/cs_read.py` prints the chain and what is
inherited from each file). And a name matters only where something the map runs calls it: a map that never calls a
function needs no definition of it (`cs_read.py --function NAME` says whether anything calls it).
**A map has only what its `exec()` tree loads.** Stock `loadMission()` loads `stdlib.cs` and `missionStdLib.cs` for every map [S]; `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` and the community's game-type libraries (`NASHERCstdLib.cs`, `OVStdLib.cs`, `KOTHstdLib.cs`, `Harvest_StdLib.cs`, ...) only when the map or a file it execs calls `exec()` on them. A function from a library outside the tree answers only if an earlier map left it defined (functions survive a mission change), and nothing after a file's first syntax error is defined [R]. Before saying where a function comes from, follow the tree; the checker warns on a call or a scoreboard column outside it.

### 2.1 What the server does when it loads a map [S]

The map's objects do not exist while its `.cs` runs at the top level: touch `MissionGroup` in `onMissionLoad` or
`onMissionStart`. `loadMission` deletes every `vehicle::`, `structure::`, `turret::` and `trigger::` callback first;
other functions and all globals stay, and only a dedicated server cancels pending schedules [S; R]. The steps in full:
`references/script-kinds.md`, section 7.

### 2.2 Multiplayer map script [S]

A map script `exec`s `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`, defines `setDefaultMissionOptions()`
(`$server::TeamPlay` and the `$server::Allow...` switches), sets the pad values (`$healRate`, `$ammoRate`,
`$padWaitTime`, `$zenWaitTime`) and the ambient sounds in `onMissionStart()`, and the music in `onMissionLoad()`. The
skeleton: `references/script-kinds.md`, section 10; real maps of each game type: `references/corpus-map-scripts.md`.
`setDefaultMissionOptions()` is called by the Create Game screen when a host picks the map [R, 1.004]; on a dedicated
server the config's `$server::TeamPlay` stands, and a map's `true` there did not turn team play on [R, 1.003r]. A team
map run on a dedicated server needs `$server::TeamPlay = TRUE;` (and its teams' `$server::Allow...` switches) in the
server config (as stock's `Server_TDM_ALL.cs` and `Server_CTF.cs` have it [S]; `Server_DM_TANKS.cs` has `false`); with
it `FALSE` every AI fights every other, its own team's included [R, 1.003r, 1.000]. `$server::TeamPlay` and
`$server::AllowDeathmatch` must match: team play is `TeamPlay` true with `AllowDeathmatch` false (as a team map's own
`setDefaultMissionOptions()` sets it, with `$server::AllowTeamPlay = true`; the community's TDM maps say why:
"$server::AllowDeathmatch = false; // reds would be dropped on 1 base", `TDM_Balance_of_Power.cs`; "// no DM
dropPoints", `SS function.doc` [C]); deathmatch is the reverse. Stock WAR is the form: `WAR_Martian_Standoff.cs`'s
`setDefaultMissionOptions()` sets `TeamPlay = True; AllowDeathmatch = False; AllowTeamPlay = True;`, and its dedicated
config `Server_WAR.cs` sets `$server::TeamPlay = TRUE;`, `AllowTeamRed` and `AllowTeamYellow` TRUE, Blue and Purple
FALSE [S]. No stock config sets `$server::AllowDeathmatch` or `$server::AllowTeamPlay`; whether a dedicated server
needs them in its config has not been run (setting them there as the map does is a proposal).

The libraries already define `player::onAdd`, `vehicle::onAdd`, `vehicle::onDestroyed`, `vehicle::onAttacked`,
`setRules`, `initScoreBoard`, `getPlayerScore` and the pad triggers. A callback keeps its engine name (the engine calls
`player::onAdd`, `vehicle::onDestroyed` by that name, so it takes no prefix), and **defining one again replaces the
definition of every file before it on the chain** (`missionStdLib.cs` > `multiplayerStdLib.cs` > `DMstdLib.cs` > a
server's or a mod's library > the map script): death messages, scoring, team-kill handling, CTF flag bookkeeping, and
whatever a library further down had added. So before writing one:
1. **Look at the chain.** `scripts/cs_read.py` on the script prints the files in the order the game loads them and
   each function of yours that replaces an earlier definition, with the files it replaces (the last one named is the
   one to copy).
2. **Copy the function from the last file on the chain that defines it** (not from stock, if a library after stock
   has its own).
3. **Append what you add to that copy, and show the boundary.** Over the copy, a comment that says where it is from
   and that it is kept (Dynamix's own `// left over from missionStdLib.cs` in `DMstdLib.cs`; `// left over from
   DMstdLib.cs` and `// Taken from DMStdLib.cs` in community scripts [S, C]); the copy's own comments stay; a blank
   line; then the additions under a comment of their own. A reviewer sees at once what was kept, why, and where the
   additions begin. What was there still works as intended: the texts of `deathMessages.cs` are still said because
   the copy still has the `getFancyDeathMessage()` lines.
The checker warns when a map's callback calls none of what the chain's earlier definition calls (where only a
mission-log call of `missionStdLib.cs` is left out, only with `--strict`: `references/script-kinds.md`, section 10).
The stock bodies, whole, marked with the maps on which each is in effect: `references/stock-callbacks.md` (what each
does in short: `references/script-kinds.md`, section 10); the corpus's cases, the form and the other forms the
community used: `references/patterns.md`, section 5.

Campaign missions, server configs, the settings files (`quickchat.cs`, `deathmessages.cs`, `censor.cs`, `autoexec.cs`,
key maps) and the stock helper functions are in `references/script-kinds.md`.

## 3. Objects, ids, players and teams

- **Map objects** are named in the mission editor and addressed by path from `MissionGroup`:
  `getObjectId("MissionGroup\\Blue Base\\gate")` or `"MissionGroup/Blue Base/gate"` (inside
  `"..."` a backslash must be doubled). Most commands also accept the path string in place of an
  id, but not `getTeam` (a path reads `Neutral`: use `getTeam(getObjectId(path))`), and not a bare object name once the object is in MissionGroup [R, 1.003r and 1.000] (a vehicle just made by
  `newObject("Name", ...)`, still at the root of the object tree, is reached by its bare name, dot-operator variables
  included, until it is put in a group [R, all three exes]: keep the id). A **group path** is passed as the string itself: `order($herc, Guard, "MissionGroup/patrolPath")`.
- **Editor numbers are not ids to keep**: the number the mission editor shows beside an object can change at each
  load, so a script names the object by its full path [S, Mission Editor readme]. Drop points and the team drop-point
  groups: `references/script-kinds.md`, section 9.
- **Walk a group**: `%o = getNextObject(%group, 0);` then `%o = getNextObject(%group, %o);` until it returns 0 [S]. Delete a child only after the walk, or read `getNextObject(%group, 0)` again after each delete as the MissionCleanup loop does: deleting each child inside the walk, the next one read before the delete, left one of 60 unreached [R, retail 1.000].
  `getGroup(%obj)` gives the parent, `getObjectName(%id)` the name [E].
- **The server is id 2048; players are 2049 and up** (the host of a non-dedicated game is 2049)
  [R, 1.004, for the host; `getObjectId(0)` is 2048 and `isObject(0)` is `True`, R].
  A player number is not a vehicle id. Convert with
  `playerManager::vehicleIdToPlayerNum(%veh)` (0 for an AI vehicle) and
  `playerManager::playerNumToVehicleId(%player)` (empty while the player sits in the wait room before a drop-in [R, 1.004 and 1.000]; test it with `if (%veh)` or `isObject`). A player who goes back from play to the wait room (Esc, then YES to "Would you like to exit to the wait room?") still counted in the player count and that vehicle still existed (`isObject` True) at 36 s of the run; after the wait room's EXIT GAME both were gone [R, 1.000 server, 1.003r client]; what `playerNumToVehicleId()` gives then, and whether that vehicle is destroyed later, was not checked. A community arena (Gladiator, Mars Systems) warns its players by `messagebox` "DO NOT PRESS ESCAPE & EXIT TO WAIT ROOM" inside its boxes [C].
  The server, 2048, acts as a player: AI vehicles belong to it. `vehicleIdToPlayerNum()` gives 0 for an AI vehicle, so
  `if (%player)` tells a human from an AI (OVStdLib uses the same test [C]); `playerNumToVehicleId()` goes on giving a
  destroyed vehicle's wreck: test it with `isObject()` and `isGroupDestroyed()` (a wreck counts as destroyed; a deleted vehicle reads `isObject` False and `isGroupDestroyed` False [R, 1.000]); `getPlayerCount()` counts joined players, never AI
  [R, 1.004 and 1.000]. Every case: `references/commands.md`, section 13.
  A dot-operator variable on a player number (`%player.kills`) stays while the player is on the server, across a mission change too [C; R, retail 1.000, lab PlayerAcross, `player::onAdd` not run again]: a map that counts per map sets it back in `onMissionLoad()` (`references/patterns.md`, the scoreboard).
- Player-directed commands (`say`, `messageBox`, `setHudTimer`, `fadeEvent`, `playSound`) take player numbers; world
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

- **Teams.** `getTeam(id)` returns the team **name text** and `setTeam(id, team)` matches it, so compare and assign
  with the starred tags: `*IDSTR_TEAM_YELLOW`, `*IDSTR_TEAM_BLUE`, `*IDSTR_TEAM_RED`, `*IDSTR_TEAM_PURPLE` (the text
  `"Yellow Team"` works too). `setTeam` with anything else, including an unstarred tag, `"Yellow"`,
  `*IDSTR_TEAM_NEUTRAL` or 0, makes the object neutral, and `getTeam` of a neutral object returns `False`: a comparison
  with `*IDSTR_TEAM_NEUTRAL` never matches [R, 1.004; 1.003r and 1.000]. `say()` wants the **unstarred** tag number
  (section 5). `getTeam` of a player number gives that player's team [R, 1.004]; of a path, a group or 0 it reads
  `Neutral`. A new Herc is `Yellow Team` before any `setTeam` [R]. Only bits 1, 2, 4, 8 are teams:
  `getTeamNameFromTeamId()` of any other bit returns `False` (so `setTeam()` with it makes the object neutral) [R, 1.000]. **Deathmatch has no teams**: DMstdLib sets every
  player's vehicle to Red [S], and a Red AI is nobody's team-mate there. Deathmatch is always the red team for the players: `DMstdLib.cs`'s `vehicle::onAdd()` returns for a vehicle with no player (`if(%player == 0)  // that's the server`) before its `setTeam(%this, *IDSTR_TEAM_RED);` [S], so a script's AI keeps the team the script gives it, `Yellow Team` if none. The community's deathmatch maps give theirs another colour: Purple in Gen. Raven's `DM_Death_From_Above.cs` and Orogogus's `HercRace.cs`, Yellow in dolf kooz's `santagoad.cs` [C]; of the 174 scripts of the corpus that make a vehicle, 164 call `setTeam()`. Red attacks Red and every other colour (`starsiege-ai-pilots`). Purple is not friendly to itself there either: four Purple AI on a deathmatch map attacked each other [R, retail 1.000, a player joined]; one colour is kept together only with `$server::TeamPlay` true, set in the server config (`starsiege-ai-pilots`, section 5). Blue has not been run.

## 4. Callbacks the engine calls

The engine looks each handler up by name. For a vehicle, structure, turret or trigger it tries, in order,
`<objectName>::<kind>::<event>`, then `<scriptClass>::<kind>::<event>` (the "Script Class:" field set in the mission
editor), then the plain `<kind>::<event>`, and calls **only the first one that exists**: call the general function
yourself if both should run [E; the class form, `pinball::structure::onScan`, also in the M.I.B. tutorial, C]. The name form works for a
script-made vehicle by the name given in `newObject` [R, 1.004, 1.000 and 1.003r].
- **Fixed when the vehicle is made:** define a name's handlers before the vehicles are made, at the top of a file; a
  handler defined later, or `renameObject()` afterwards, changes nothing [R, the same three]. The checker warns on both.
- **A class comes only from the `.mis`.** No script command gives one (`%v.class = ...` is a syntax error); copies a
  script makes (`cloneVehicle()`, `storeObject()`/`loadObject()`) keep the original's class and its handlers [R].
- **A trigger made by `newObject(name, SimTrigger)` gets only the plain `trigger::` handlers** (test
  `getObjectName(%trigger)` in them) and is small (caught at 5 m, not 20 m); a `storeObject()`/`loadObject()` copy of
  a `.mis` trigger keeps the original's class handlers and size, as for vehicles [R, 1.004 and 1.000; C]. The checker warns
  on a `<name>::trigger::` handler whose name is made by `newObject(name, SimTrigger)`; no corpus script has one.
- **A group's name is not a class:** stock handlers named like a group work because Dynamix gave those vehicles a
  class of the same word; `addToSet` into a group gives no handler [S; R, the same three; the lookup order E].
- The 13 vehicle events: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`, `onArrived`, `onScan`,
  `onSpot`, `onNewLeader`, `onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E]. `damageObject()` calls no
  `onAttacked` [R].

Every run behind these lines, where the editor's class is kept in a `.mis` (compressed in a vehicle's record) and the
stock examples: `references/handlers.md`.

Names and arguments: the exe's callback tables [E] and the stock libraries' definitions [S]; a row's own tag says more.

| Callback | Arguments | When |
|---|---|---|
| `onMissionStart()` | — | the first player drops in from the wait room (not the server start, not a join); it also starts the AI [S; R, 1.003r and 1.000] |
| `onMissionEnd()` | — | mission ends |
| `onSPClientInit()` | — | single-player mission is ready; stock missions set up actors here |
| `onMissionLoad()`, `onMissionPreLoad()`, `setDefaultMissionOptions()`, `setAllowedItems()`, `initScoreBoard()` | — | called by the stock libraries during a load (2.1), not by the engine [S] |
| `player::onAdd(%player)` / `player::onRemove(%player)` | player number | player joins / leaves. Inside `player::onRemove` the leaving player is still counted and its data still readable; a player who left and joined again, alone on the server, got the same number (2049) with nothing stored under it from before [R, 1.003r] |
| `vehicle::onAdd(%veh)` | vehicle id | a vehicle (player or AI) enters the world; for a script-made one it runs inside `newObject` / `loadObject`, before the call returns; for one placed in the `.mis` it runs during `loadObject("MissionGroup", <map>.mis)`, before `onMissionLoad` [R]. It runs for every vehicle added, as its name says: each drop-in, the first and every one after a death, adds a new vehicle (the M.I.B. Scripting Tutorial puts its "when they spawned" code in it) [C]. A vehicle is added with full ammunition and full armor, so a `reloadObject()` or `healObject()` here changes nothing (`references/commands.md`, the heal and reload row). |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | ids | `%destroyer` is whoever last damaged the vehicle; when nobody did (a script's `damageObject()` or negative `healObject()`, a player leaving) it is the destroyed vehicle itself, so test `%destroyer == %destroyed` before crediting a kill; nothing else is tested before healing or reloading `%destroyer` (stock and community scripts): `references/handlers.md`. `getTeam(%destroyed)` still gives the wreck's team (stock `CTFstdLib.cs`) [S] |
| `vehicle::onAttacked(%attacked, %attacker)` | ids | each projectile that hits is one call [R, 1.003r]; each hit of a proximity mine is one call naming the vehicle that laid it [R, 1.000]; physical contact is logged too (section 8); it runs before the hit's damage lands, the destroying hit too (its `onAttacked`, then `vehicle::onDestroyed()`, in one tick) [R, retail 1.000 server, lab HealOnHit]; a heal here is how scripts keep a vehicle alive: `references/patterns.md` 13 |
| `vehicle::onScan(%scanned, %scanner, %string)` | ids | scan completes |
| `vehicle::onTargeted(%targeted, %targeter)` | ids | a vehicle is targeted: it shows an AI pilot's awareness of another vehicle, even when it does not attack; seen when an AI targeted a player's vehicle [R, 1.003r]. An `Attack` order to an AI with no earlier order sets the target without calling it: an AI on its ordered target for 57 s, 80 hits, no call, while `getTargetId()` read the target in the order's tick; a target the AI then took by itself, or took back after `order(%v, Attack, 0)`, called it [R, 1.000 server]. A guard (on a `Guard` order) that took its target back by itself 0.8 s after `order(%v, Attack, 0)` called it for that target [R, 1.000 server, 1.003r client, one run; lab AttackZero2]. Given to an AI standing on a `Guard` order, the `Attack` order called it for its target inside the `order()` call, 4 runs of 4 [R, 1.000 server, 1.003r client] |
| `vehicle::onSpot(%spotter, %target)` | ids | the artillery spotter's event: the three stock definitions hand `%target` to the campaign's guns [S]; not a general "AI saw something" |
| `vehicle::onArrived(%veh, %where)` | ids | a vehicle reaches a guard point / path marker (every vehicle, a player's too: stock `HA5.cs` tests `%who == $playerId`): once per arrival; `%where` is the point reached (a drop point of a patrolled group), sometimes the vehicle itself [R]. After `Guard` to three numbers it is called at the arrival too (a Herc: once, as for a marker), but `%where` is no object: for a Herc one number that `isObject()` reads False, for a flyer a run of unrelated existing objects (ids 1-38, 8192 up, the player), about 0.3 s apart [R, retail 1.000 server, lab GuardZ]: test the vehicle (`%who`) there, not `%where`. A path is patrolled in a loop, with no end event: scripts test `%where` against the last marker's id and give a new order there [S, C]: `references/patterns.md` 14 |
| `vehicle::onNewLeader(%veh)` | id | group leader changed; also inside `order(v, MakeLeader, true)` [R] |
| `vehicle::onDisabled(%veh)`, `vehicle::onEnabled`, `vehicle::onNewTarget`, `vehicle::onAction` | id | |
| `vehicle::onMessage(%veh, %message, %_1, … %_9)` | id, text, ids | `%message` is `TargetDestroyed` (to every vehicle whose target vehicle was destroyed, whoever destroyed it; a player's vehicle gets it too, so a handler for AI returns first when `vehicleIdToPlayerNum(%veh)` is not 0; a destroyed structure sends none: retarget its attackers from `structure::onDestroyed`) or one of the artillery's: `ArtilleryHit`, `ArtilleryMissed`, `ArtilleryFired`, `ArtilleryInRange`, `ArtilleryOutOfRange`, `ArtilleryOutOfAmmo`. `%_1` is the target the message is about. Sources, and the scripts that use each: `references/handlers.md` |
| `structure::onAttacked(%this, %attacker)`, `onDestroyed(%this, %destroyer)`, `onScan(%scanned, %scanner, %string)`, `onAdd`, `onDisabled`, `onEnabled` | ids | static shapes; `onAdd` fires while the `.mis` loads, before `onMissionLoad`; `.mis` StaticShapes (`xzen_dark.dts` generators) destroyed by `damageObject()`, one in one run and 30 in another, called neither `onAttacked` nor `onDestroyed` [R, retail 1.000; not run: by weapon fire] |
| `turret::onAttacked`, `onDestroyed`, `onAdd`, `onDisabled`, `onEnabled` | ids | |
| `trigger::onEnter(%trigger, %obj)`, `onContact`, `onLeave`, also `onAdd`, `onEnabled`, `onDisabled` | ids | `%obj` is the object inside, for a vehicle its vehicle id (stock `reload::trigger::onContact` passes it to `isShutdown` and `reloadObject`) [S]; `onContact` repeats while the object stays inside, at the trigger's contact rate [C] |
| `<path>::camera::waypointN(%this)` | — | a camera path reaches waypoint N (cinematics) |
| `remote<Name>(%sender, args…)` | sender id | another machine called `remoteEval(target, Name, args…)` (section 7) [R, 1.003r and 1.000] |

There are no other `vehicle::` / `structure::` / `turret::` / `trigger::` events; a handler with any other name
(`vehicle::onKilled`, `vehicle::onDestoyed`) is never called [E]. GUI and client-side hooks (`<Control>::onAction`,
`InitQuickChat`) are in `references/client-server.md`.

## 5. Core commands

`say(to, channel, text [, wav…])` (`to`: 0 = all, a player number, or an **unstarred** team tag), `messageBox(player,
text)`, `setHudTimer`, `playSound`, `echo`; `getObjectId(path)`, `getPosition`/`setPosition` (**`setPosition` takes the
heading in degrees, `getPosition(v, rot)` gives radians** [R]), `getDistance`; `healObject(id, -50000)` is the usual
kill [S; C; R]; `getTeam`/`setTeam` (section 3); `newObject`, `loadObject`, `cloneVehicle` (**a wrong class or id ends
the server with no message** [C; R]; an id the script first defined with `newHerc` and a data file works:
`starsiege-data-scripts`); `schedule` (section 6); `dataStore`/`dataRetrieve` (values hung on an object).
The table with every note, and the formatted-text tags (`<f0>`…`<f6>`, `<jl>`, `<S#>`, ...; filter `<` from chat on a
server): `references/commands.md`, section 12. Every command by purpose: the rest of that file.

## 6. `schedule()` rules

`schedule` stores **text** and evaluates it later, with no function running:

- The text runs after the function that scheduled it has ended, so a `%local` named inside it is **empty** then, and one
  inside escaped quotes is the literal text `%local` [R, 1.003r, five checks]. Concatenate the value in:
  `schedule("deleteObject(" @ %wreck @ ");", 5);` (the M.I.B. tutorial's rule; about 9,400 corpus calls).
- Quotes inside the text are escaped (stock `multiplayerStdLib.cs` [S]), or use single quotes: `schedule("say(0, 1, \"Go!\");", 3);`
  `schedule("say(0, 1, 'Go!');", 3);`
- End the text with `;` like any statement. A global named inside is read when the text runs; concatenated, its value at
  the call is used [R, 1.003r]: `schedule("order($lead, Attack, $target);", 10);` orders whoever `$target` is in 10 s.
- Hook the event itself where there is one (a callback, a trigger): no timer from start-up and no polling loop to wait
  for something an event reports. Where no event reports it, polling is the last resort, and the stock scripts use it
  (`training2.cs`'s `checkForMapUp()` once a second; `checkDistance()`) [S]. A repeating check is a function that schedules itself again. Give it a stop condition:
  only a dedicated server clears pending schedules at a map change (`references/schedule-and-eval.md`).
- A syntax error inside the text shows up only when the text runs. `flushConsoleScheduler()`
  cancels **every** pending schedule, those the stock libraries made included (a CTF flag carrier's `carrierDeath()`, the Zen triggers' recharge, `missionStdLib.cs`'s `checkDistance()`) [S]; in `onMissionEnd()` that costs nothing (Rock's admin package, Post-Prometheus `ab4.cs`) [C]. How stock and community scripts write `schedule` and
  `eval` text (globals inside, locals concatenated), with counts: `references/corpus-script-text-forms.md`.
- `schedule` returns the time it will fire, or `False`; there is no cancel by id [E]. The stock CTF library cancels
  with a field instead (`%v.timer = schedule(...)`, then the scheduled function returns when `%v.timer` is 0 or later
  than now) [S]. A third argument ties the text to an object: deleted before the time, the text never runs [E; R, on a server]; a destroyed vehicle is a wreck, not deleted, so its text still runs, on a joined client too [R, 1.000 server, 1.003r client]: test the vehicle inside the text; no corpus script passes one.
  Both in full: `references/commands.md`, section 12.
- Names passed in escaped quotes (stock WAR's pointer to a `$global`), text values inside the text, names built in
  `eval` text, and why text built from a player's words is dangerous: `references/schedule-and-eval.md`.

## 7. Client and server

A hosting game runs a server and a client in one process; a dedicated server has no client; a joined player has only a
client. Game logic (callbacks, `order`, `setTeam`, spawning) lives on the **server**. Console lines and key binds run
in **client** context even on the host, so they bracket server work: `focusServer(); ...; focusClient();` (forgetting
`focusClient()` leaves the host unable to chat or use function keys [C]).

**`remoteEval(2048, Name, a, b)`** makes the server run `remoteName(<client's number>, a, b)`, and the server's
`remoteEval(%player, Name, a, b)` makes that client run `remoteName(2048, a, b)` [R, 1.003r and 1.000]. A `remote…` function checks
who is asking and never passes a player's text into `eval`, `schedule` or a file: `references/client-server.md` 2, 8.

- `postAction(vehicle, IDACTION_..., value)` works only on a vehicle that exists. A posted press is never released:
  end a posted move or turn with `IDACTION_STOP` 1; a posted `IDACTION_FIRE` 1 fires at every reload until the
  ammunition is gone; a posted `IDACTION_FIRE` -1 stops it (a later 1 fires again; -1 alone fires nothing; 1 then -1
  0.2 s later laid one mine of a Proximity 6 pack, the one weapon run), `0`, `0.5`, `1`, `2`, `IDACTION_STOP` and `inputRelease()` do not. Each posted
  `IDACTION_YAW` value sets the turn's direction: 1 and 0 turn left, -1 right; only `IDACTION_STOP` 1 stops a turn. The throttle the same: each posted `IDACTION_SPEED` value sets it, 1 and 0 full forward, -1 backward; `IDACTION_REVERSE_THROTTLE` (posted with 1) inverts a full throttle and does nothing from a stop; only `IDACTION_STOP` 1 stops the vehicle (`references/commands.md` 4). All of this is a client's script on its own vehicle: a server's script that posted `IDACTION_SPEED` 1 or `IDACTION_STOP` 1 to a Herc it made, with nobody joined, ended the retail 1.000 server (0xC0000005) [R, 1.000; 1.004 not run]. Shield actions are another matter: servers post SMOD focus, shield tracking and SCAP to their AI, which do not use them by themselves (Drake's `duelStdLib.cs` `smodFocus()`) [C], on a loop: for an AI one `IDACTION_SHIELD_TRACK` post aims the focus once and does not follow the target; the forms: `starsiege-ai-pilots`, the rules to know first. A scripted `drop()` never brings
  `onMissionStart`; on a client, `onCinematicStart()` runs at every drop [R, 1.003r]: `references/client-server.md` 7.

## 8. AI vehicles: the script side

**What the AI then does** (its `Pilot` fields and orders in play, Dynamix's default pilots, vehicles with no pilot, AI
limits, testing AI) is the skill `starsiege-ai-pilots`. Each fact has one home; here is what a script must type.
An AI vehicle is moved by `order()`; its pilot works the throttle and stops by itself, so a script posts it no
`IDACTION_SPEED` or `IDACTION_STOP` (`starsiege-ai-pilots`, the rules to know first).

A `Pilot` data block in the map script holds `id`, `name` (shown when targeted), `skill`, `accuracy`,
`aggressiveness`, `activateDist`, `deactivateBuff`, `targetFreq`, `trackFreq`, `fireFreq`, `LOSFreq`, `orderFreq` [S];
a full block: `references/script-kinds.md`, section 8. `setPilotId(vehicleId, pilotId)` assigns it: only a vehicle
takes a pilot, one pilot may fly many, and it has no return value (the console prints `False`): do not test it.

**Pilot ids:** 0 and 16-24 are Dynamix's default pilots, usable with no block of your own [S]; **ids 1 to 15 are the
single-player squad's slots**: a map's own block on one did not name the pilot (5 and 12 read the vehicle's name) [R,
1.004]; a block of your own takes 28 or more [C]. What a block's bare name is to a script,
two blocks on one id, a block across a mission change: `references/script-kinds.md`, section 8.

`order(obj, keyword [, value…])`: `obj` may be a vehicle, a turret, a group (every member gets it) or a path string.
Keywords are not case-sensitive; an unknown one prints `parseOrder: unknown order: <the first argument>` (`Rotation` is
not an order; a bare name: `unable to locate primary object`) [R]. `order` has no return value worth testing (`False`
for every order) [R]; `MakeLeader` calls `vehicle::onNewLeader` before `order` returns [R].

Keywords and the values they take: the exe's order parser [E] and the stock missions' use [S].

| Keyword | Value |
|---|---|
| `Clear`, `Retreat` | none |
| `Attack` | target id, or `Pick(...)`; `0` does not stop the AI or its firing (what it then does: `starsiege-ai-pilots`, section 4) [R, 1.000] |
| `Guard` | object, path/group string, or `x, y, z` (`order(%v, guard, %x, %y, %z);`, Gen. Raven's C&D maps, with the ground's height for z: `%x = getposition(%nav,x); %y = getposition(%nav,y); %z = getTerrainHeight(%x,%y);` from the player's nav marker [C]). The z, as for every position a script passes: `getTerrainHeight(%x, %y)`, or `getPosition(%obj, z)` of an existing object (`references/commands.md` 2). A nav marker the script has just made reads `0 0` in that tick, and a Guard order given then sent the AI to the map's origin: order it 1 s later (the checker warns) [R, 1.003r]. A moved marker reads its old place in that tick; it is followed only after a new Guard order [R, 1.003r] |
| `Formation` | formation name, from `newFormation(name, x,y,z, …)` |
| `Speed` | `low`, `medium`, `high`; anything else means `low` |
| `MakeLeader`, `HoldFire`, `HoldPosition`, `Cloak`, `ShutDown`, `ZigZag`, `UseActiveRadar`, `Acknowledge` | bool |
| `Height` (flyers only) | min, max |
| `FlyThrough` (flyers only) | bool |

**Order booleans accept only `true`, `on` or `set` as "on" (in any case: stock `WAR_Martian_Standoff.cs` writes `order( "MissionGroup/redBase/t1", shutdown, True );` to take a turret off-line [S]); any other value, `1`, `yes` and a missing value included,
means off** [R, 1.003r]. `orderSquadMate(...)` is the same command with squad radio chatter. The stock formation
pattern is three calls: `order(leader, MakeLeader, true);` `order(leader, Speed, Low);`
`order(groupPath, Formation, name);` [S].

**AI act only after the first player has dropped in** (not a scripted `drop()`), then until the next mission load [R]:
`references/servers-and-lifecycle.md`, section 2.

## 8b. Maps, menus and files

- A new map is a `.mis` and a `.cs` of the same name; do not change a stock `.ted.vol` (clients whose copy differs
  cannot join). The game reads only files in its resource index: after adding a map file, go back to the main menu,
  Multiplayer again, then pick it. Picking a map in Create Game runs its `.cs` at once. Details:
  `references/script-kinds.md`, section 9.

**Testing** [C]: enable the console (click the small white mark under the version number on the main menu, or put
`console::enable(true);` in `autoexec.cs`), host the map, and open the console with `~`. `$Console::logMode = 1;`
writes the console to `console.log` [R, 1.004]; read it back with `scripts/log_errors.py`.

## 9. Checklist before delivering a script

1. Every statement ends with `;` — including `};` after a data block. A function's closing `}` takes **no** `;` (a
   lone `;` is a syntax error, which then drops the rest of the file). Every stock and all but one community `Pilot` block (2,112 in the corpus) closes with `};` [S, C]; A block closed with `}` alone is a syntax error on the line after it that loses the block itself and the rest of the file (a pilot on its id read the vehicle's name), as `cs_lint.py` reports [R, 1.000].
2. Braces and parentheses balance; no `/* */`; no `.5`; no `++%i`; `for` has all three parts; keywords are lower case.
   The file is plain ANSI text: no curly quotes pasted from a document, no UTF-8 or Unicode save: a UTF-16 file runs nothing and prints no error, and `exec` still returns `True` (`language-details.md`).
3. Callback names use `::`, are spelt exactly as in section 4, and take the listed arguments.
4. No function is named like an engine command or starts with `ID`, unless overriding on purpose.
5. Every called name is an engine command, a stock library function the script `exec`s, or its own function.
6. Every `%local` that is read is a parameter or was set in the same function (a typo here is silent: the variable is
   just empty). No `%locals` named inside `schedule()` text: concatenate them.
7. Conditions use `==`, not `=`. String comparisons match case exactly.
8. Team checks use `*IDSTR_TEAM_…` with `getTeam`/`setTeam` and the bare tag with `say`.
9. Player numbers and vehicle ids are converted before use; AI vehicles (player number 0) and players without a
   vehicle (`playerNumToVehicleId()` gives nothing: `if (%vehicle)`, or `%vehicle != ""` as Dolf Kooz's `pickPlayer()` tests) are handled.
10. `order()` keywords are from section 8, booleans are `true`/`false` (never `1`/`0`), speeds `low|medium|high`; the
    value printed for `order()` or `setPilotId()` is not tested (there is none).
11. A script that redefines a callback has looked at its chain: the function is a copy of the last definition on the
    chain under a comment that says where it is from, then a blank line and the additions (2.2).
12. Top-level code does not touch map objects (2.1). Every vehicle the script makes has a valid class and id (a wrong
    one ends the server) and a Pilot id of a default pilot (0, 16-24) or of a block of its own (28 or more), never 1-15, is `reDrop`'d or placed above the ground, and is either moved
    into MissionGroup or deleted in `onMissionEnd()`; so is every shape it makes (a group of its own:
    `references/patterns.md`, section 10). Self-rescheduling functions stop when the mission ends.
13. Paths match the mission's object tree exactly, with `\\` doubled inside quotes; objects are named by id or full
    path, not by a bare name (it reaches only an object still at the root), and `getTeam` gets the id.
14. Every `remote…` function checks its sender and arguments, as the community admin scripts do [C]: any machine
    that can call `remoteEval` can run it (section 7).
15. The scoreboard is built once, never on a timer; commands are used on their side only (`side` column of the commands
    table); a test server is not public (`$Server::HostPublicGame = false; $ServerHeartBeat = false;`).

Even the shipped game scripts make these mistakes; the list, for calibration: `references/fixing-scripts.md`, section 2.
