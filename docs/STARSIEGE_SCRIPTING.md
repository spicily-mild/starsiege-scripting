# Starsiege `.cs` scripting reference

Scope: the console script language and game commands of **Starsiege retail 1.000–1.004** (Dynamix,
1999) and the 2021 community exe (it prints `V 001.003r`; written 1.003r here). The tag after a statement
says what it rests on, in the order of trust:

1. no mark: a rule of the game as an experienced scripter teaches it. It outranks everything below.
2. **[S]** the stock scripts shipped with the game (278 retail and patched files).
3. **[C]** community scripts and documents (the M.I.B. tutorial, Console Stuff, about 2,400 scripts), credited by
   handle.
4. **[R]** seen in a game run, with its exe version (1.004, 1.003r, 1.000).
5. **[E]** a reading of the game executable (1.004 unless said): it explains, and never overrules 1-4.

**A statement that rests on an exe reading alone says so with [E], the weakest evidence**, and is the one to doubt
first when a working script or a run says otherwise. A tag on a heading, or on the sentence that opens a list or a
table, covers what is under it. This is a reconstruction of behaviour, not original source code.

The builds work the same, except that later builds add functions: a fact seen on one exe holds for the others unless
it is about a function a later build added. Where the builds differ, the skills state 1.004's behaviour; a 1.000-only
difference stays here as the run record.

## Fundamental rules

Two rules decide which code is actually in effect. Everything else rests on them.

1. **A loose file beats a volume.** Any `.cs` file within a volume is overridden by an unpacked `.cs` file in the
   folder where the `.vol` or the other libraries are. To change a stock script, put an edited copy beside the volume
   or in the launch folder; delete it to get the stock one back. (Seen in a run: a loose `console.cs` in the launch
   folder ran in place of the one in `scripts.vol` [R]. Dynamix's Mission Editor readme says the same: "Starsiege will
   only use the volumized version if there is not one extracted" [S].)
   Where a file of your own goes: stock retail has `autoexec.cs` and `master.cs` loose in `Starsiege\scripts\` and the
   `Server_*.cs` files in the main `Starsiege\` folder [S]; community readmes put a client's own script in either
   (`scripts\`: RocksSock.cs, GameInspector.cs, `autoexec.cs` in Rock's PlayerAdmin; the main folder: RearView.cs,
   CDMenu.cs, the `.dlg` files) and TerrainExporter.cs says "Copy this script to Starsiege's scripts folder, or its main
   directory" [C]; `exec("name.cs")` names the bare file.
2. **The last one loaded wins.** A function or `$global` defined again by a script that runs later replaces the
   earlier one, silently; the map script runs after the libraries, so it overwrites what they define. So the order
   scripts load in (section 2.0) decides everything: the libraries, then the map script, and inside a file, whatever is
   written after an `exec` wins over what that `exec` brought in. Give your own functions and globals names nothing
   else uses, unless replacing is the point.

## 0. How to work on a Starsiege script

1. **Work out which kind of script it is** (section 2): a multiplayer map script, a campaign or
   training mission, a dedicated-server config, or a console/GUI helper. Each has a fixed skeleton.
2. **Only call commands that exist.** The engine does not check names when a file loads [E]; a
   misspelt command prints `<name>: Unknown command.` when the line runs [R] and returns `False` [E].
   Use the names in sections 4–7. For anything else, look it up in `cs_command_reference.csv`
   (763 names), or say plainly that the name is unverified.
3. **Do not carry habits over from Tribes 2 / Torque Script or C.** Section 1.5 lists what this
   language does not have. The most common wrong guesses: `$=`, `SPC`, `new`, `datablock`,
   `switch`, `/* */`, `++%i`, `.5`; `%obj.method()` calls only a function named `dot_op_method` (1.5).
4. **Run the checklist in section 9 before handing a script over,** and the checker:
   `python3 -I cs_lint.py file.cs` (it finds its command table, tags and stock library names by itself; add
   `--mis map.mis` to check object paths; `--exe 1000` for a script meant for retail 1.000: it reports each call to
   one of the 79 commands 1.000 lacks, column `retail_1000` of `cs_command_reference.csv`, every `ME::`, `LS::` and
   `Popup::` command among them, which retail 1.000 answers with `Unknown command` in every mode it was called in [R,
   1.000, a run of every command, 2026-11-20/21]. The mission editor came with the 1.003 patch and is started with the
   `-me` argument [S, Dynamix's 1.003 readme and Mission Editor readme]).
5. **Say what was and was not verified.** Statements tagged [R] were seen in a game run (about 400 statements on
   1.004, 1.003r and retail 1.000); most [C] and [E] statements have not been. A script that passes the checks still
   needs a run in Starsiege (section 8).
6. Stock scripts and community tutorials are copyrighted. Describe them and take facts from
   them; do not reproduce them at length.

## 1. The language

### 1.1 Tokens

**Save a script as plain ANSI text, typed in Notepad.** Script text copied out of a Word document (`.doc`) into
Notepad and saved as a `.cs` file is broken when it runs: the document's curly quotes (`“ ”`) are not the
language's `"`, and a file saved as Unicode or UTF-8 starts with a mark the language does not have. Notepad and
WordPad save in different formats; Rock's server admin guide says the same: "Do NOT cut and paste it from this
document ... you will get syntax errors", "edited with Notepad. Do not use WordPad either" [C]. Runs of each form
`exec`'d by a server, the same on 1.004, 1.003r and retail 1.000 [R]: a curly quote (as cp1252 or as UTF-8 bytes) is
a syntax error at its line (`Line: 2 - SYNTAX ERROR.`; the line above it ran, nothing below); a UTF-8 mark at the start
is a syntax error at line 1 (nothing of the file runs); a file saved as UTF-16 (Notepad's "Unicode") runs nothing and
prints no error at all. `exec` returned `True` for every one of them: `True` does not say the file ran. Not run: a
curly quote inside a `"..."` string. No script of the corpus has any of these forms. `cs_lint.py` reports all three.

**A file that ends in stray bytes after its last line end** (a file pulled out of `scripts.vol` keeps the volume's padding, one to three bytes: 174 files of the corpus end so) prints `<file> Line: N - SYNTAX ERROR.` with N the line of those bytes, and everything above it runs: the `$global` above was set and the function above ran, `exec` returned `True` [R, retail 1.000, lab StrayLastByte: the bytes `a`, 0xE0 and `abc` after two CR LF lines]. So that one error line costs such a file nothing; `cs_lint.py` warns of the bytes.

- **Comments**: `//` or `#` to end of line. There are no block comments; `/*` is a syntax error [E; stock scripts use both forms, S].
- **Variables**: `%name` is local to the running function, `$name` is global. A name is a letter
  or `_` followed by letters, digits, `_` and `:`; so `$server::TeamPlay` is one variable [E].
  Variable, function and command names are **not** case-sensitive [R].
- **Identifiers** may also contain `:`. `vehicle::onAdd` is a single name, and so is a mistyped
  `vehicle:onAdd` (a different name the engine never calls) [E].
- **Tags**: any word starting with capital `ID` plus at least one more character (`IDSTR_TEAM_RED`)
  is a tag, not an identifier. A function cannot be named `IDwhatever` [E].
- **Keywords** (lower case only: `If`, `Else`, `While`, `For`, `Return` and `Function` are syntax errors that lose the
  rest of the file [R, 1.003r and 1.000, runs of 2026-11-19 to 21]): `if else while for break continue return function instant`;
  `nil`, `class` and `global` are reserved too. `true` and `false` are not keywords; see 1.4.
- **Strings**: `"..."` on one line, with escapes `\"`, `\\`, `\n`, `\t`, `\xHH`. `'...'` is also a
  string, with no escapes [E]; a backslash in it keeps the next character, both kept: `echo('a\',\'b');` printed
  `a\',\'b` [R, 1.003r and 1.000].
- **Numbers**: `12`, `0x1F`, `1.5`. A float needs digits on both sides of the point: `.5` and `5.`
  are errors; write `0.5` and `5.0` [E]. A bare number with a leading zero is decimal, the zero dropped: `0101` is 101, `010`
  is 10, `08` is 8 (not octal) [R, 1.004, 1.000 and 1.003r].
- **Bare words are strings.** `order(%v, guard, true)` passes `"guard"` and `"true"` [E]. A bare word given as a
  value can come back in another case: `%v.mark = a;` read back `A`, and the bare word `F3` passed as an argument arrived
  as `f3` [R, 1.004 and 1.000]. The game keeps one table of every name it has met and compares without case, so a bare
  word takes the spelling met first, by any script [E]. Names are still found; only text that is printed, saved or
  compared with case changes: quote the word (`"a"`) to keep its spelling.

### 1.2 Statements

```
if (expr) statement-or-block [else statement-or-block]
while (expr) statement-or-block
for (init; test; step) statement-or-block      // all three parts are required
function name(%a, %b) { ... }                   // braces required
return;   return expr;   break;   continue;
call(args);                                     // an expression statement must be a call...
%x = expr;  %x += 1;  %x++;  %x--;              // ...or an assignment
```

- `else if` works (the `else` branch is just another `if` statement) [E].
- There is no `switch`, `do`, ternary `?:`, or prefix `++%x` [E].
- Compound assignments: `+= -= *= /= %= &= |= ^= <<= >>=` [E]. Every operator gives the same on a `%local`, a file-scope `%local`, a `$global`, an array entry and a dot-operator
  variable, with one exception: on a dot-operator variable holding `true` or `True`, `++`, `--`, `+=`, `-=` and `*=`
  read it as 0 (`%v.x = true; %v.x++;` gives 1, `%x++` on a `%local` gives 2), while `%v.x = %v.x + 1` reads it as 1
  [R, 1.004, 1.000 and 1.003r]. Count with numbers, not with `true`.
- A function may be defined anywhere, including after its callers, as long as the definition
  has been executed before the call happens (called on an earlier line of the same file: `Unknown command`
  [R, 1.003r and 1.000]). A definition inside another function, or inside an `if`, `while` or `for` body, is executed
  only when that code runs: `inner()` called before `outer()` printed `inner: Unknown command.`, after it ran; a second
  function defining `inner` again replaced it when it ran; a definition in `if (false)` or a `while` body that ran no
  time never existed [R, 1.004, 1.000 and 1.003r]. Stock `show.cs` uses this: `Game::EndFrame()` is defined inside
  `show()`, `showFPS()` and `showGfxSW()`, one per display mode [S]. Defining a name again **replaces** the old function: the definition executed later wins,
  function or global, wherever it sits in its file (top or end, after 20,000 lines) [R, 1.003r and 1.000]. A script function with the same name as an engine command hides the command, in every later map too [E; R, 1.004 and 1.000]. A scoreboard column needs no such name: it calls whatever function `$ScoreBoard::PlayerColumnFunctionN` names (`BASICS.md`, "Scoreboard").

**Data blocks** (used for pilots, briefings, drop points) and **tag definitions**:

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

Precedence, loosest first: assignment; `||`; `&&`; `|`; `^`; `&`; `== !=`; `< <= > >=`;
`@` (string concatenation); `<< >>`; `+ -`; `* / %`; unary `! ~ -` and `*` (tag text); `.` (field) [E].

- `!x` is "not" as stock uses it: true when `x` is false, 0 or empty, false otherwise. Stock writes `if (!…` 114
  times, on dot-operator variables too: `if(!$ME::Loaded)` (`editor.cs`), `if(!$playerNum.killed)` (`ce4.cs`), and
  `if(!$playerNum.attacked) { …; $playerNum.attacked = true; }` (`HA1.cs`), which speaks once only if `!` turns false
  [S]. In runs `!` is the opposite of `if` for every value: true in front of `0`, `false`, `"False"`, `""` and an
  unset variable, false in front of `1`, `5`, `true`, `"True"`; for text as `if` reads it, `!"abc"` true, `!"1abc"`
  and `!"0.5"` false. As a value `!1` is 0 and `!0` is 1, so `%t = !%t;` toggles a flag. It binds tighter than `==`:
  `!5 == 1` is `(!5) == 1`, false; write `!(a == b)` for the other grouping. `!!1` is true [R, 1.000, 1.003r and
  1.004].
- `@` joins strings: `"Kills: " @ %n` (`$+` is an exact synonym). `strcat(a, b, ...)` does the same with any number of parts [E].
- `*IDSTR_TEAM_RED` is the **text** of a tag (`Red Team`); bare `IDSTR_TEAM_RED` is its **number**.
  `*` works on any expression holding a tag number: stock missions pass a bare tag to a helper
  and write `*(%txt)` inside it [S].
- Arrays are name pasting: `$score[%i]` is the variable named `$score` followed by the value of
  `%i`; `$grid[1,2]` is `$grid1_2`; `$name[2049]` and `$name2049` are the same variable, and `$a[i][j]` is a syntax
  error [R, 1.003r]. There are no array objects or lengths: keep the count yourself and loop over the
  entries ("In an array, you simply iterate through it and check what exists"). Every distinct name ever used
  stays in memory until the game exits, about 90 bytes each, and `deleteVariables` gives little back [E; R, 1.003r]: key a long-lived roster by a fixed range of slots, not by ids that keep rising.
- **Dot-operator variables** (the M.I.B. Scripting Tutorial's name for them, chapter 10): `%vehicleId.variable`,
  `%player.variable`. Two variables attached to each other: before the dot the one that owns the variable (a player ID
  or a vehicle ID; the first part must hold an object's id or name), after it the variable that belongs to it.
  `missionObjective1.status = ...` does the same on a named data block. A bare name before the dot reaches the object
  of that name: a Pilot block's fields (`ClaudeP.name`, section 6), a vehicle just made by `newObject("ClaudeV", ...)`
  while it is at the root of the object tree (`ClaudeV.mark` is `%v.mark`), not once it is in MissionGroup. A quoted full path before the dot reaches a vehicle in MissionGroup (`"MissionGroup/ClaudeV".mark`, `getObjectId(path).mark`, a variable holding the path), the bare name does not; and once the vehicle is in MissionGroup, a bare name it shares with a Pilot block reads the block (Rock's `Farmer.name` order) [R, 1.004, 1.000 and 1.003r]. Then: a name no
  object has reads `False` with `Could not locate object: <name>`, and a write is refused. The name may be text:
  `"ClaudeP".name` and `%n.name` with `%n` holding `ClaudeP` read the same [R, 1.004, 1.000 and 1.003r]. **Chained** (`%var1.var2.var3`): the stock scripts write and read two levels, each level before a dot holding an object's id (the campaign's `$imperial.hs1.leader = getObjectId(...);` then `order($imperial.hs1.leader, Attack, ...);`, the pads' `%trigger.special.pad = "";`; 134 lines in 9 stock files) [S], and an M.I.B. author avoided it, suspecting it "won't work" [C]. A run showed the chain works when every level before a dot holds an object's id [R, 1.004 and 1.000]: `%a.next = %b; %a.next.mark = "x";` set `%b.mark`; three levels (`%a.next.next.mark`), `++`, `+=`, an array entry at the end (`%a.next.slot[3] = 7;` set `%b.slot[3]`) and a chain in `schedule()` text worked the same, so the author's doubt does not hold for vehicle and group ids. A level that holds no object (text, an unset variable, the id of a deleted object, `2048` on a dedicated server) reads `False` and prints `Could not locate object: <its value>`, for the write as for the read; `%z = 0; %z.mark` read empty with no console line. A chain in front of a dot-operator function passes the inner value [R]. A player number in the middle works too: `%a.owner = %player; %a.owner.kills = 5;` set the player's own `%player.kills` (and `%player.kills2 = 7;` read back as `%a.owner.kills2`), the vehicle's `%a.kills` stayed empty, and the bare literal `2049.kills` read the same value with no SYNTAX ERROR [R, retail 1.000 server, 1.003r client, a joined player]. Every variable that holds the same vehicle
  ID names the same dot-operator variable; `%player.kills` and `%vehicleId.kills` are two different variables [C].
  A vehicle's dot-operator variables disappear when the vehicle is deleted (`Could not locate object: <id>`); a wreck
  keeps them, so `vehicle::onDestroyed()` reads the destroyed vehicle's: Com. Sentinal's NASHERC race maps (60 files) set `%vehicleId.name = getHUDName(%vehicleId);` in `vehicle::onAdd()` and print `%destroyed.name` there, Gen. Raven's C&D maps read `%destroyed.owner` and `%destroyed.hitamine` [C]; stock `CTFstdLib.cs` reads its `dataStore()` key there (`%color = dataRetrieve(%destroyed, "hasFlag");`) [S]; an array entry must hold an object's id (a player number, a vehicle id) before one can hang on it
  [R, 1.003r and 1.000]. **One that was never set reads empty on an object:** `%v.flag == false` and
  `%v.flag == true` are both false, `!%v.flag`, `%v.flag == ""` and `%v.flag == 0` true; after `%v.flag = false;` it is
  `== false` [R, 1.000, 1.003r and 1.004]. So test a flag with `!%v.flag` (`!` is "not": true for false, 0 and
  empty), as stock does (`if(!$playerNum.killed)` in `ce4.cs`, `if(!$playerNum.attacked)` in `HA1.cs`) [S], or set it
  to `false` when the object is made. On an id the game does not find as an object (the server's 2048, a player number with nobody joined) every
  read prints `Could not locate object: <id>` and gives `False`, and a write is refused; on 0 reads and writes work
  with no message [R, the same three]. On a joined player's player ID (2049) an unset one reads empty as on a vehicle,
  with no message: `== false` is not true for it [R, the same three]. So stock `HA2.cs:498`, which tests
  `$playerId.arrivedNavAlpha == False` on a flag it never sets false [S], would not pass for a multiplayer player; a
  campaign player ID has not been run.
- **The player number as an object** [R, 1.004 and 1.000]. A joined player's number is an object: `isObject(2049)`
  True, `getGroup(2049)` 2048, `getName(2049)` the player's name. Nothing of the game hangs behind its dot (`2049.name`,
  `.team`, `.score`, `.vehicle` read empty; the same for a vehicle ID: `%v.health` empty): a dot-operator variable is
  only what a script has set. `2049.note`, `%p.note` (`%p` holding 2049) and `$slot[1].note` (`$slot[1]` holding
  2049) are one variable. A player's dot-operator variables, its `dataStore()` keys, and its vehicle's of each kind
  are four separate stores (`2049.k` does not read `dataStore(2049, k, ...)`); the player's outlive its vehicle. They stay while the player is on the server, across a mission change too [C; R, retail 1.000 server, 1.003r client, lab PlayerAcross: the dot-operator variable and the `dataStore()` key both kept, `player::onAdd` not run again]: a map that counts per map sets them back in `onMissionLoad()`, looping over the players; stock `serverResetScores()` zeroes only the engine's counts. The
  server's 2048 is not found as an object here (`isObject(2048)` False): `dataStore(2048, k, 7)` returns True and
  stores nothing; the same on a number nobody holds (5000). Not run: what a player's leave clears, and who gets the
  number next.
- **A new vehicle that takes a destroyed one's id inherits nothing** [R, 1.004, 1.000 and 1.003r]: neither its
  dot-operator variables nor its `dataStore()` keys. The id is free only once the wreck is deleted; a wreck never
  deleted keeps its id and both stores (20 new Hercs later, still there); across a mission change both are gone.

### 1.4 Values and comparisons

- Every value is a string. `+ - * /` work on floats; `% & | ^ << >>` on integers [E].
- **`if` reads text as True/False or as a number** [R, 1.000, 1.003r and 1.004]: `if ("abc")`, `if ("0")`, `if ("False")` and `$v = "abc"; if ($v)` are
  false; `"True"`, `"true"`, `"1abc"` and `"0.5"` are true. Quoted text is not true just for being text. To ask whether a variable holds anything, compare with the empty
  string (`if (%name != "")`, as stock `CTFstdLib.cs` does: `if (%color != "")`) [S]. The empty string is false: `%x = ""`, a `%x`
  never set and a `$global` never set each gave `if` false, `!` true, `== true` false, and also `== false` false
  [R, 1.003r and 1.000]: test `if (%x)` or `!%x`, not `%x == false`. A dot-operator variable never set on a Herc gave `== 0` true as well [R, 1.003r and 1.000], so stock's `if (%vehicle != 0)` skips an empty `%vehicle` as `if (%vehicle)` does.
- `==`, `!=`, `<` … compare **as numbers** when both sides look like numbers; otherwise they
  compare the strings **case-sensitively**. So `%name == "Bob"` works and `"guard" == "Guard"`
  is false [R].
- If either side is the word `True` or `False` (any case), both sides are compared as on/off [E]. For a variable
  holding text (1.000, 1.003r and 1.004, the same on all three):
  `== true` is yes for `"True"`, `"true"`, `"0.5"`, no for `"abc"`, `"False"`, `"1abc"`, `"0"`, `""`, `$v = "abc"`;
  `== false` is yes only for `"False"` and `"0"`; `!= true` is the opposite of `== true` in every case. So `%x == true`
  agrees with `if (%x)` except for `"1abc"` (if: true), and `"abc"` and `""` are neither `== true` nor `== false` [R].
  A number held as text (1.000, 1.003r and 1.004 the same): `"5"`, `"1"`, `"-1"`, `"1.0"`, `"2"` are
  `== true` and true for `if`, `"0"` neither; `== 1` only for `"1"` and `"1.0"`; the bare literals: `5 == true` false,
  `1 == true` true, `0 == true` false, `"5" == true` true [R]. A bare number is a number or an id, not a string, and
  the number rule below applies; `if (%x)` avoids the question.
- With a number literal or arithmetic on one side, text is read as its leading number, else 0 (1.000, 1.003r and 1.004
  the same): `"1abc" == 1`, `"abc" == 0`, `"5 " == 5`, `"1e3" == 1000`, `"+5" == 5`, `"-0" == 0` are true;
  `"0x10" == 16` is false (no hexadecimal); `"1abc" + 0` gives 1, `"abc" + 1` gives 1, `" 5" * 2` gives 10, `"1e3" + 0`
  gives 1000 [R]. So `%name == 0` is true for any non-numeric name: compare text with text. Two quoted sides compare
  as numbers only when both look like numbers: `"5" == "5.0"`, `"05" == "5"`, `"5" < "10"` true; `" 5" == "5"`,
  `"1abc" == "1"`, `"abc" == ""`, `"b" < "a"` false [R]. To force a text comparison of values that may look numeric,
  append the same character to both: `"5" @ " " == "5.0" @ " "` is false [C; R].
- `True` counts as 1. Engine commands return the strings `True` / `False`; a command with no return value prints
  `False` too (`setPilotId`, `order`): that is not a failure, so do not test it [E; R, 1.003r and 1.000].
  Dividing by zero gives `+INF` [R, 1.004]. **A computed number is kept as text of 6 significant digits**
  [R, 1.004, 1.003r and retail 1.000]: `12288.123456 + 0` is `12288.1`, `4096.123456 + 0` is `4096.12`, `1234567 + 0`
  is exponent text (`1.23456e+06`), 999,999 prints in full, `16777216 + 1` is `1.67772e+07`. 1.004 and 1.003r cut the
  sixth digit off, retail 1.000 rounds it: `0.1 + 0.2` is `0.299999` there and `0.3` on 1.000, `(1 / 3) * 3` is
  `0.999999` and `1`, `999999.5 + 0` is `999999` and `1e+06`, `12.123456 + 0` is `12.1234` and `12.1235`. A bare
  number in the script is cut the same way when it is assigned or passed: `%x = 12288.123456;` holds `12288.1`, and
  `floor(12288.99)` is `12288` on 1.004 and 1.003r, `12289` on 1.000 (probably made text before `floor` runs; not
  tested). Quoted text keeps every digit until arithmetic touches it: `%y = "12288.123456";` holds all of them, and
  `%y @ ""` too; `%y + 0` is `12288.1` [R, the same three]. A place keeps more than the text: `setPosition(%m, 12288.5,
  0.25, 100.125)` on a nav marker read back exactly `12288.500000 0.250000 100.125000` [R, the same three].
- An unset variable reads as the empty string [R, 1.003r and 1.000]. Missing call arguments are left unset; extra ones
  are ignored [E].
- Maths helpers are few: `floor(x)`, `sqrt(x)`, `randomInt(min, max)`, `randomFloat(...)`,
  `strlen(s)`, `strAlign(width, left|right, s)` (which also cuts `s` to its first `width` characters, for
  `right` as for `left`: the only substring; `l`/`r` work too; width 0 gives `""`, a negative width the text
  unchanged [R, 1.004, 1.003r and 1.000]; the result holds exactly those characters: `strlen()`, `echo`, a log,
  `messageBox` and `say()` treat it as text built to that length [R, 1.000 server, 1.003r client]). `randomInt` includes both ends, and with `max` below
  `min` always gives `min` [R, both exes]. There is no rounding, abs, min, max, other substring
  or search function; build them from arithmetic if needed. Rounding is written already in plain script: Com. Sentinal's
  `round()` (whole numbers; 88 files) and Gen. Raven's `roundTo2dec()` (two places, for numbers of zero or more) [C];
  `floor()` cuts a negative number toward zero (`floor(-2.7)` is `-2`, `floor(-0.5)` is `0`) [R, 1.000]: `patterns.md` 7. Search, cut and split are written already in plain
  script: {GotLag?}'s `GLUtil.cs` (`FindString`, `GrabChars`, `ReplaceString`, `strtok`; they call `convertSpaces()`,
  1.004, not retail 1.000 [E]) and Drake's `stringManager.cs` (`pickChar`, `strAlignR`) [C]; the skill's
  `patterns.md`, section 7.
- **Interpreter limits** [R, 1.003r and 1.000, the same on both]: a string doubled to 16,777,216
  characters still gave the right `strlen`; a function of 256 parameters ran. A script function calling itself returned
  at depth 200 and ended the server at depth 300 (exit code 0xC00000FD, counted from `onMissionLoad`: a function that
  starts deeper has less room). `eval` text holding a string of 4,080 characters ran, 4,096 ended the server; so did a
  variable name of 4,096 characters (4,083 was read back). Which of the two is the text's limit and which the parser's
  line has not been found. Keep recursion shallow and `eval` text and names well under 4,000 characters.

### 1.5 Not in this language

`switch`/`case`, `do`, `?:`, `/* */`, prefix `++`/`--`, `$=` and `!$=` (use `==`, `!=`),
`SPC` / `TAB` / `NL` (use `@ " " @`), `new Class()`, `datablock`, `package`, class methods
(`%obj.f()` calls `dot_op_f`, below), `%array[...]` as a real array, string functions beyond those in 1.4 [E]. (A `%x` at file
scope *is* kept, in the global table, and is invisible inside functions [E].)

**A dot-operator variable written as a function, `%var1.var2(args)`, calls `dot_op_var2(%var1, args)`** [R, 1.003r and retail 1.000, with and without mem.dll]: the value before the dot (a `%local`, a `$global`, an array entry, a bare word, a number, another dot-operator variable) is passed as the first argument, as text; it need not be an object. It works as a statement, in an assignment, in a condition, as an argument, nested, inside `eval` and `schedule` text; the name is not case-sensitive; `%o.var2 = 5;` beside a `dot_op_var2` leaves the variable and the call apart. With no `dot_op_var2` defined the console prints `dot_op_var2: Unknown command.` and the value is `False`. Two community libraries use it ({GotLag?}'s `GLUtil.cs`, whose example `$x.getName()` printed the Herc's name `TEST` in the run because the library defines `dot_op_getName`; Drake's `DUAL_newFunctions.cs`) [C]; no stock script does. It is not Torque's `%obj.method()`: no class is looked up, only the one function `dot_op_var2`. The 1.004 exe holds the text `dot_op_%s` [E, the string only].

### 1.6 What happens on a syntax error

The console prints `<file> Line: N - SYNTAX ERROR.` [R]. The complete top-level statements **before**
the error still run; the statement containing the error (for example the whole function it is
in) and **everything after it in the file** are dropped without further messages. One missing
`;` near the top of a mission script silently removes most of the mission's behaviour. `exec` reads the whole
file and reports its syntax errors before it runs the first line; the lines above an error run, those below do not
[R, 1.003r and 1.000]. Each of these lost the rest of its file: a trailing comma
`echo("a", );`, a bare `{ ... }` block at file scope, `if (1 == 1);`, a doubled `;;`, an `else` with no `if` before it (`%i = 5; else if (%i < 9) {...}`, `if (1) { else {...} }`: `exec` still returns `True`; Gen. Powio's PowiUps `ItemStdLib.cs` v1.7.1 line 88 has the first form) [R, 1.000]. In `eval` text the error prints
`<the text> Line: 1 - SYNTAX ERROR.` and the caller goes on; in `schedule` text it prints when the text runs. `echo
hello;` (no brackets) is no syntax error: it declares an object of class `echo` named `hello`, the console says
`Unknown class echo`, and the file goes on [R, both exes]. The older console form that the editor's `ted.vol` scripts write, `set X y` and `alias a "b"`, is a syntax error in
an `exec`'d file on all three exes [R]; typed at a console it has not been run.

**An `if` inside 23 others is the last that loads** [R, 1.004 and 1.000]: in a chain `if ... else if ...` the 24th condition, and among `if` nested in each other the 24th, is `Line: N - SYNTAX ERROR.` on its line (so an `else if` counts as one level deeper); in `eval()` text the same 24-condition chain ended the server (0xC0000005) where a plain syntax error in `eval()` text only prints. 160 separate `if` blocks in one function loaded. The run used a two-part condition, `((%r.first == "water") && (%r.second == "wI"))`; a simpler condition and a mix of chain and nesting were not tried. Split a long chain into separate `if` blocks or functions, as the M.I.B. map `DM_Elements.cs` does with its comment "too many "if" checks triggers a scripting bug" [C]; `cs_lint.py` reports the 24th. Why [E, retail 1.000]: the parser's tables equal, byte for byte, those built from Tribes' grammar (`gram.y`), so what parses in Tribes 1.x parses here as far as the grammar goes (the commands differ); its state stack holds 150 entries where Tribes' holds 350, and a script nested or chained deeper than that does not parse (the exe holds a message `Parser stack overflow`, yet no run printed it: a 24-deep chain in a file shows only `Line: N - SYNTAX ERROR.`, and in `eval()` text the server ended with no line [R, 1.000 and 1.004]); the grammar has no error rule, so the first syntax error ends the parse of the file or `eval()` text.

## 2. Kinds of script and their skeletons [S]

| Kind | Where | Loaded by |
|---|---|---|
| Multiplayer map script | `multiplayer\<Map>.cs` next to `<Map>.mis` | the server when it loads the map |
| Game-type library | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | `exec()` from the map script |
| Campaign / training mission | `campaign\...\<Mission>.cs` | single-player mission start |
| Dedicated server config | `Server_*.cs` in the game folder | command line |
| Shell, key map, data scripts | `scripts.vol`, `keyMaps\`, `dat*.cs` | engine start-up |

Other stock scripts are plain settings files that the game reads at start-up [S]:

| File | Holds |
|---|---|
| `quickchat.cs` | `function QuickChat1()` … `QuickChat9()`, each one `say(...)` call |
| `deathmessages.cs` | `$deathMessage::genericCount`, `generic0…`, `activeCount`, `active0…` (killer `%s` first), `passiveCount`, `passive0…` (victim first) |
| `censor.cs` | `$censor::word0…`, lower case, longest form of a word first |
| `autoexec.cs` | user start-up: runs `defaultPrefs.cs` when it is there, the `$Console::*` settings, and Dynamix's alt camera views, nine lines from `bind( keyboard, make, alt, 1, to, "flybyCamera(5, -6, 40, 2);");` to `bind( keyboard, make, alt, 9, to, "focusCamera(player);");` [S, stock `autoexec.cs`]; community copies add `Console::enable(true);` (][)ull's Player Admin) [C]. A community key bind made with `bindCommand` goes in the player's key map, not here (`client-server.md` 4) |
| `keyMaps\*.cs` | `newActionMap(Herc)` / `editActionMap(Herc)` then `bindAction(keyboard, make|break, [shift|control|alt,] key, TO, IDACTION_NAME [, value])` |
| `master.cs`, `motd.cs` | `$Inet::Master1…` server lists; `$motd` text. Stock `master.cs` (a loose file in `Scripts`), whole: `$Inet::Master1` to `3` (`"IP:ss1m1.masters.dynamix.com:29000"` ... `ss1m3`), `$inet::IPBroadcast1 = "IP:broadcast:29001";`, `$inet::IPXBroadcast1 = "IPX:broadcast:29001";`, and under `# times here are in ms` `$pref::maxConcurrentPings = 20;`, `pingTimeoutTime = 1500;`, `pingRetryCount = 2;`, `maxConcurrentRequests = 10;`, `requestTimeoutTime = 3000;`, `requestRetryCount = 2;` [S]; a replacement keeps them all (Artimae's 2013 community copy does, with new master addresses [C]). |
| `defaultPrefs.cs` | the Options screen's settings, `$pref::*` then `$IRC::*` assignments in name order, each value in quotes as text (`"0.0"`, `"True"`, `"10"`; the stock presets write them so too), written by the game (stock `stdlib.cs` holds the same as `saveDefaultPrefs()`: `export("$pref::*","defaultPrefs.cs"); export("$IRC::*", "defaultPrefs.cs", true);`; no script calls it [S]); run by `autoexec.cs` at start-up, `if (isFile("defaultPrefs.cs") != "") exec("defaultPrefs.cs");` (`autoexec.cs` is a loose file in the game's `Scripts` folder, not in `scripts.vol`: the retail install and the betas) [S]. Each name matched to its Options label by name only (`gui.strings.cs`, the Pilot Guide's Options pages) [S]: `sceneryDetail`, `vehicleDetail`, `fxDetail`, `autoDetail` the Graphics sliders SCENERY DETAIL, VEHICLE DETAIL, SPECIAL EFFECTS DETAIL, AUTO DETAIL AGGRESSIVENESS (`"0.0"` to `"1.000000"`); `softwareTranslucency` object translucency (software only); `waitForVSync` SYNC WITH MONITOR REFRESH (hardware only); `chatCensor` CENSOR CHAT MESSAGES (the words of `censor.cs`, cut from incoming chat); `backturnReversed` INVERT REVERSE TURN; `packetRate` PACKET RATE (4-15 a second, 10 by default); `PromptToRecord` and `RecordTimeOut` (minutes, 0 for no limit) the Recordings option; `Display::gammaValue` GAMMA; `CDAudioOn`, `CDAudioVolume`, `2DAudioVolume`, `3DAudioVolume`, `playShellMusic` the sound settings; `SoundSystem` None, Direct Sound or Direct Sound 3D (`useDSound`, `useDSound3D`, `useAureal3D`, `useLive3D` beside it, by their names the sound drivers); `GWC::SIM_WINDOWED_DEVICE`, `SIM_FS_DEVICE`, `SIM_IS_FULLSCREEN`, `SIM_FS_WIDTH`, `SIM_FS_HEIGHT` the display settings; `OpenGL::*`, `mipcap`, `3DCardType` have no Options label. Stock `console.cs` sets `$pref::canvasCursorTrapped=false;` on a command-line server (with the console on) [S]. A client script can set any of them in `autoexec.cs` below that `exec` (the later line wins). A stock mission changes one in play: in its cinematic, when scenery detail is under 0.3 and effects detail 0.91 or more, `CA4.cs` sets `$pref::fxDetail   = 0.8;` and puts the player's value back 20 s later (`$fxDetail = $pref::fxDetail;` first, then `schedule( "$pref::fxDetail = $fxDetail;", 20.0);`) [S]. SCENERY DETAIL is the detail of the terrain as well, and the setting that moved a client's frame rate most ("Sensorable", in section 3). `GWC::SIM_FS_DEVICE` written as `"Glide"` or `"Software"` into `defaultPrefs.cs` before the start changed the device the game drew with; set by a script at the main menu, before a join, it changed nothing [R, retail 1.000 client] (the scripts that switch the device also call `setFullscreenDevice()`: the display device, in section 3) |
| `playerPrefs.cs` | the player's `$client::*` values in name order, written by the game (the exe holds `export("$client::*","playerPrefs.cs");` [E]; no stock script writes it): `$client::Name`, `SquadName`, `Team`, `Vehicle` (a vehicle file, `"Myrmidon2.veh"`), `InputConfig` (`"Keyboard_Mouse.cs"`), `ConnectionType`, `ConnectTo` (`"IP:<addr>:<port>"`), `$client::autoDrop` first when set [R] (names are not case-sensitive: `$Client::Camera` and `$client::Name` are written side by side), and the column widths of the game's lists, `$client::GFLServerList0` ... (with `...Pos0`, `...Sort`, `...SortInc` in a later form); no `$pref::` value (the two installers that ship one: ATR 2's `Starsiege/playerPrefs.cs`, Nightfall 1.1's [C]). Run by stock `stdlib.cs`'s `loadPlayerPref()`, `if( isFile("playerPrefs.cs")) exec( "playerPrefs.cs" );`, at each entry to the vehicle bay [S, R] |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) client's settings, all client side: no map, server or mod script of the corpus reads or sets a `$IRC::` value [S, C]. `ircdefaults.cs` (in `scripts.vol`, `// Default IRC values`) sets `$IRC::Server = "";`, `$IRC::ServerPort = 6667;`, `$IRC::NickName = "";`, `$IRC::RealName = "Starsiege Player";` (the German disc `"Starsiege-Spieler"`, the French `"Joueur de Starsiege"`), `$IRC::AutoReconnect = true;`, `$IRC::ShowJoinLeave = true;` [S]; no script execs it: the exe runs it only on a start with no `defaultPrefs.cs` (the first start, or after the file was deleted), before the detail preset (next row), and from the Options screen's DEFAULT button [E, retail 1.000]. `datIRC.cs`, the last `exec` of stock `datload.cs` (after `autoexec.cs`), defines the preset channels as data blocks, `IRCChannel channel1` ... `channel6`, each with `name` and `topic`: `#Starsiege`, `#Starsiege-Beginners`, `#Starsiege-Multiplayer`, `#Starsiege-Squads`, `#Starsiege-Tactics`, `#Starsiege-Troubleshooting` [S]; every `IRCChannel` block of the corpus is named `channel` and a number, 1 to 7 [S, C]. The game writes every `$IRC::` value into `defaultPrefs.cs` (the row above); copies it wrote (Nightfall 1.1's, an install's) also hold `$IRC::MsgHistory "50"`, `$IRC::OnInSim "True"`, `$IRC::Server1 "irc.dynamix.com"`, `$IRC::Port1 "6667"`: the CHAT SERVER LIST, numbered from 1 (the exe holds `$IRC::Server%d` and `$IRC::Port%d`, read by the connect box's server list and the Options screen, written when the Options screen is left [E, retail 1.000]; stock `gui.strings.cs` names the defaults `IDSTR_DEFAULT_IRC_SERVER` `"irc.dynamix.com"`, `IDSTR_DEFAULT_IRC_PORT` `"6667"`, `IDSTR_DEFAULT_IRC_SERVER2` `"irc.won.net"`) [C]. Each matched to its label by name only (`gui.strings.cs`; the Pilot Guide's Chat page and its Internet Chat connect screen) [S]: `NickName` NICKNAME:, `RealName` REAL NAME: (the name shown at a channel's join and leave and to `/whois`), `AutoReconnect` AUTOMATICALLY RECONNECT:, `ShowJoinLeave` the connect box's "show join/leave messages", `Server` and `ServerPort` the server picked in the connect box's list (irc.dynamix.com:6667 is always in it; the Pilot Guide: it "may not be modified or removed"), `OnInSim` the Chat page's DISCONNECT FOR NETWORK GAME: (`IDSTR_DISCONNECT_IN_SIM`): true is No, stay connected; false is Yes: the host and join screens disconnect the chat when a game starts only if it is false [E, retail 1.000], `MsgHistory` no label. The exe also reads `$IRC::LogFile`, `$IRC::UseLogFile`, `$IRC::censorChannel` and sets `$IRC::InviteChannel`, `$IRC::InvitePerson` when the player is invited [E]; no script of the corpus names them. A community `master.cs` (Artimae's 2013 update) adds a seventh channel, `IRCChannel channel7{ name = "#wtc"; topic = "Connect to the new IRC channel."; };`, and sets `$IRC::Server1 = "irc.dynamix.com";`, `$IRC::Server2 = "irc.freenode.net";`, `$IRC::NickName = $client::name;` (its comment: "Name you currently use in game is automatically set as your IRC Nickname") [C]. Stock `console.cs` runs `exec( "master.cs" );` (line 182) before `exec( "datLoad.cs" );` (line 190), whose `autoexec.cs` runs `defaultPrefs.cs` and whose last line is `datIRC.cs` [S]: a `$IRC::` value `defaultPrefs.cs` also holds replaces `master.cs`'s (the later line wins), and `channel7` stands beside `datIRC.cs`'s six (another name). Pre-release discs: the Players Council beta of 7 Oct 1998 sets `$IRC::server = "198.74.38.222";` in `console.cs`; that of 28 Oct 1998 `$IRC::Server = "us.undernet.org";` and `$IRC::PresetChannels = "#starsiege;";` in `IRCDefaults.cs` [S, pre-release] |
| `prefs133.cs` … `prefs333.cs` | seven stock presets of the four detail sliders (scenery, vehicle and effects `"0.0"` in 133 and 166, then `0.45`, `0.59`, `0.69`, `0.85`, `0.95`; `autoDetail` `0.0` to `0.3`) and the same other options (`packetRate` `"10"`, `RecordTimeOut` `"0"`, the volumes); no script runs them [S]. The Pilot Guide: "Starsiege auto-detects your system capabilities the first time you run the game and sets your initial defaults accordingly" [S]; the exe does it [E, retail 1.000]: only on a start with no `defaultPrefs.cs` it measures the processor's clock in MHz (500 ms; one with no clock counter counts as 166), runs `exec("IRCDefaults.cs");`, then the preset, then `saveDefaultPrefs();`: up to 140 MHz `prefs133`, 172 `prefs166`, 210 `prefs200`, 240 `prefs233`, 280 `prefs266`, 310 `prefs300`, 450 `prefs333`; above 450 MHz retail 1.000 runs `exec(prefs0);`, a file the game does not ship, so the sliders keep the exe's own values (not yet seen in a game run). The Options screen's DEFAULT button measures again and runs `exec("Prefs%i.cs");` and `exec("IRCDefaults.cs");` [E, retail 1.000]. A player's own `defaultPrefs.cs` is therefore never replaced by a preset at a start |

`.mis` files are binary object trees made in the mission editor. Scripts do not create the map;
they refer to its objects by path (section 3).

### 2.0 The order scripts load in [S]

Read from the stock scripts themselves (`console.cs`, `datLoad.cs`, `stdlib.cs`, `server.cs`) and matched against
`console.log` of a real session [R, 1.004, 2026-11-19]. Everything a map script can call was loaded by this chain.

1. **Start-up.** The exe runs `exec("console.cs");` (the only script it names itself). `console.cs` then, in order:
   - reads the command line (`$cargv1`: `-me` mission editor, `-s <prefs file>` dedicated server, `+connect <address>`);
   - `$cargc` is the count of command-line words, the exe's name included (`console.cs`: `if ($cargc > 2)` before reading `$cargv1`, `$cargv2`, `$cargc == 4` for a password); `-s` sets `$CmdLineServer = true;` and `$CmdLineServerPrefs`, `+connect` `$CmdLineJoin = true;`, `$CmdLineJoinAddr`, `$CmdLineJoinPassword`, which the main menu reads [E]; with no `-s` (and no `dbstarsiege.ilc` or `rbstarsiege.ilc` file) it runs `verifyCDRomInDrive();` and sets `$playOldRecording = true;` [S];
   - `3DHardwareCard.cs`, `keyboardSetup.cs`;
   - the string tables: `editor.strings.cs`, `darkstar.strings.cs`, `gui.strings.cs`, `addendum.strings.cs`, `esf.strings.cs`,
     `commonEditor.strings.cs`, `mission.strings.cs`, `sim.strings.cs`, `itag.strings.cs`, `sfx.strings.cs`,
     `action.strings.cs`, `multiplayer.strings.cs` (this is where every `IDSTR_...` tag comes from);
   - `show.cs`, `deathMessages.cs`, `censor.cs`, `squadActions.cs`, `cdAudioTracks.cs`, `nocd.cs`;
   - `exec(repath);` (sets `$basePath`, the folders searched for files; when `$CDROM_drive`, set by `getCDRomDrive();` earlier in `console.cs`, is not empty it adds the CD's `data\\movies`, `faces`, `logos`, `sounds`); `nocd.cs`'s `noCD3()` and `noCD4()` set `$Gui::MainMenuTab` to `142003` (`IDMMT_SP`, "single-player") or `142002` (`IDMMT_MP`, "multi-player", `gui.strings.cs`) before loading the main menu, which then opens on that tab [S];
   - **`exec(stdlib);`**: `stdlib.cs` is loaded once, here, and stays for the whole session. It holds `loadMission()`,
     which loads **every** mission, plus `kick`, `guiLoad`, `loadPlayerPref`, `loadServerPref`, the editor helpers;
   - the canvas, `sound.cs`, `quickchat.cs` (not on a dedicated server); the volumes (`patch.vol` if present, `Darkstar.vol`,
     `Editor.vol`, `gameObjects.vol`, `shell.vol`); the splash screen; `master.cs`;
   - **`exec("datLoad.cs");`** which runs the data scripts (`datProjectile`, `datWeapon`, `datTurret`, `datSensor`, `datReactor`,
     `datShield`, `datEngine`, `datIntMounts`, `datArmor`, `datVehicle`, which execs each `datHerc_*`, `datTank_*`, ... file),
     then **`exec("autoexec.cs");`** (the user's configuration file; it execs `defaultPrefs.cs`), then `datFormation.cs`, `datIRC.cs`;
   - then either the dedicated server branch (`exec(<prefs file>)`, `exec("server.cs")`) or the client branch
     (`easyCamera.cs`, `actionTable.cs`, the client delegate, and an empty `function setAllowedItems() {}`).
   - What a map then finds in the engine's own `$` names: on a retail 1.000 dedicated server, 197 names the exe reads and
     no script sets, echoed at a map file's top level and in `onMissionLoad`: 172 empty, 17 holding what the folder's
     `defaultPrefs.cs` (written by the game) sets, 8 set by the exe itself (`$OpenGL::ET`, `FogEnd`, `FogStart`, `HSL`,
     `LMDL`, `TexDL` `0`; `$pref::OpenGL::DontBuildMipMaps` `True`, `$pref::OpenGL::NoMipmapping` `False`). Switches such
     as `$client::autoDrop`, `$server::dynamix`, `$server::wonnet` read empty: a script does not learn an engine default
     by reading the name; it sets the value it wants [R, 1.000 server, nobody joined; a client's start-up values not run].
   - On a retail 1.000 client those two defaults draw dark lines along the terrain squares (a grid on hills and flat
     ground; the 1.003r client draws none): `$pref::OpenGL::NoMipmapping = "True";` in `defaultPrefs.cs` took the grid
     off the hills; `DontBuildMipMaps "False"`, `NoPalettedTextures "False"`, `$pref::forceTrilinear "False"` and
     `$Gui::DebugAI` changed nothing [R, 1.000 server, 1.000 client; dark pixels measured in screenshots]. How the
     terrain looks at a distance with mipmapping off was not judged.
2. **Create Game screen:** `defaultVehicles.cs`, `serverPrefs.cs`, `playerPrefs.cs`; picking a map clears `$server::*`, blanks
   `setDefaultMissionItems` / `setDefaultMissionOptions`, execs `<map>.cs` once (so the map's top-level code and its library
   `exec`s run here already), then calls those two functions.
3. **Starting the mission:** `loadMission($server::Mission)` (from the Create Game screen, or from `server.cs` on a dedicated
   server after `newServer(); focusServer(); initializeServer();` and the network delegate). `loadMission` in `stdlib.cs`:
   deletes `MissionGroup` and `MissionCleanup` and the previous map's `vehicle::`, `structure::`, `turret::`, `trigger::`
   callbacks; `exec("missionStdLib.cs")` (default pilots, default callbacks, helpers; it execs `squadActions.cs`);
   `setAllowedItems()`; **`exec(<map>.cs)`** (again), which execs `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`
   (or its own libraries); `loadObject("MissionGroup", <map>.mis)`; `onMissionPreLoad()`; `initScoreBoard()`; `onMissionLoad()`.
   **With `-me`** (the mission editor) stock `editor.cs` sets `$Server::timeLimit = 0` when the editor first loads and runs `move.cs`, `med.cs`, `ted.cs`, `terrains.cs` (the terrain generator's styles), `RegisterObjects.cs`, then the user's own `editorconfig.cs` ("do here to allow overriding of ted/med variables") [S]. The terrain editor's `$TED::` values (TED, F4; its options box, O) are set and passed to the editor by `ted()`, which
   `editor.cs` calls after `editorconfig.cs`: `ted.cs`'s definition, executed after `stdlib.cs`'s, is the one in effect
   (`$TED::pinMaxVal` 12, the `...DisplayFill` values false, `$TED::terrainExt` `"ted"`, no `$SimTerrain::InteriorMask`
   line). So a `$TED::` line at the top level of `editorconfig.cs` is reset, a `$ME::` line stands; a `ted()` defined in
   `editorconfig.cs` is the one called (a reading of the order; no script of the corpus does it). The options box's
   fields by name (Mission Editor readme): Height Adjust `$TED::adjustVal`, Height Set `$TED::heightVal`, Scale Factor
   `$TED::scaleVal`, Pin Detail Min/Max `$TED::pinDetailVal`/`$TED::pinMaxVal`, Smooth Adjust `$TED::smoothVal`, Flag
   Mask `$TED::flag*`, Paste Mode `$TED::pasteHeight`/`pasteMaterial`, Brush `$TED::brushSnap`/`brushFeather`, Display
   Options `$TED::selection*`/`hilight*`/`shadow*`/`blockDisplayOutline`; `MEHideOptions()` calls
   `Ted::GetConsoleOptions()` as the box shuts, which reads them back [S; the names it reads E]. `$TED::success` is set by
   each `Ted::` query and tested after it; `$TED::currPath` is the folder `newmission.cs` names a new mission's files in;
   no map, server or client script of the corpus uses a `$TED::` value [S, C] (`script-kinds.md` 9). Editor-only commands: `LS::Editor(simCanvas)` (the landscape editor), `LS::ApplyTextures()` (blends tile materials) [S; Mission Editor readme]. Run the editor only on a local, passworded server, and not with the campaign or the vehicle lab [S, Mission Editor readme].
4. **Players:** a join runs `motd.cs` and `player::onAdd`; `onMissionStart()` runs when the first player enters the sim from
   the wait room; `vehicle::onAdd` for each vehicle that appears. Seen with one client, the same on 1.003r and retail
   1.000 [R]: `onMissionLoad`; `player::onAdd` at the join; `onMissionStart` and then
   the player's `vehicle::onAdd` in the same tick at the wait room's JOIN GAME; at the leave `player::onRemove`, then
   `vehicle::onDestroyed` with the vehicle as its own destroyer; `onMissionEnd`. On a dedicated server the map's top
   level runs once per mission load [R].

So later definitions replace earlier ones in this order: `stdlib.cs` < `missionStdLib.cs` < `multiplayerStdLib.cs` <
`DMstdLib.cs` / `CTFstdLib.cs` < the map's own functions (a map `exec`s its libraries first, then defines its own).
**A map's prefix says what the map is meant for**: usually its game type (`DM_`, `CTF_`, `C&D_` Command & Destroy, `RACE_`, `OV_`, `DUEL_`, `CNH_`, `CVH_`, `H&S_`, `FTAG_`, `PB_`, `KOTH_` ...) and so the library it is built on, sometimes the clan, league or server it was made for (`SSL_`, `DOE_`, `IHI_`); the maps say it in their own words in `setGameInfo("... GAME TYPE: ...")`, their head comments and their welcome line [C] (`corpus/MAP_SCRIPTS.md`, every prefix of 5 maps or more). **A map has only what its `exec()` tree loads.** Stock `loadMission()` loads `stdlib.cs` and `missionStdLib.cs` for every map [S]; `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` and the community's game-type libraries (`NASHERCstdLib.cs`, `OVStdLib.cs`, `KOTHstdLib.cs`, `Harvest_StdLib.cs`, ...) only when the map or a file it execs calls `exec()` on them. A function from a library outside the tree answers only if an earlier map left it defined (functions survive a mission change), and nothing after a file's first syntax error is defined [R]. Before saying where a function comes from, follow the tree; the checker warns on a call or a scoreboard column outside it.

### 2.1 Multiplayer map script [S]

```
$missionName = "DM_My_Map";            // stock maps use the file name; shown in the rules text

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");                   // or CTFstdLib.cs

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   $healRate = 100;                    // values read by the stock pad triggers
   $ammoRate = 3;
   $padWaitTime = 45;
   $zenWaitTime = 90;
   marsSounds();                       // ambient sound set from the mission library
}

function onMissionLoad()
{
   // left over from missionStdLib.cs
   logStandardMissionStart();          // the mission log; most stock maps leave this line out

   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
}
```

**Dynamix's templates** [S]: `DM_Template.cs` and `CTF_Template.cs` (author "Youth in Asia", on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`, beside `STDLIBIN.DOC`, which says a DM or 4-team TDM map needs only `DM_Template.cs` renamed). `DM_Template.cs` is this skeleton without the `logStandardMissionStart();` line, with the ambient sound lines commented out to pick one, its comments: `$server::AllowDeathmatch` and `$server::AllowTeamPlay` "Do not edit this line!!!", the two `exec()` lines likewise; "All DM's must include DropPointGroup", "All TDM's must include at least 2 teams", "For straight DM's, everyone is red" (`DMstdLib.cs`'s `vehicle::onAdd` puts a player's vehicle on red outside team play). `CTF_Template.cs` sets `$maxFlagCount` (4), `$flagValue` (5), `$carrierValue` (2), `$killPoints` (1), `$deathPoints` (1), `$flagTime` (240) before its `exec()` lines, `$server::TeamPlay = true` and `AllowDeathmatch = false` ("Do not edit"), and its `onMissionStart()` calls `initGlobalVars()` (`CTFstdLib.cs`'s) before the sound line.

The mission library (`missionStdLib.cs`: ambient sounds, default callbacks, nav-marker and
logging helpers) is loaded by the game before the map script, so its functions are available
without an `exec`. The libraries already define `player::onAdd`, `vehicle::onAdd`, `vehicle::onDestroyed`,
`vehicle::onAttacked`, `setRules`, `initScoreBoard` and the pad triggers. A callback keeps its engine name
(the engine calls `player::onAdd`, `vehicle::onDestroyed` by that name), and **defining one again replaces the
definition of every file before it on the chain** (`missionStdLib.cs` > `multiplayerStdLib.cs` > `DMstdLib.cs` > a
server's or a mod's library > the map script), which removes death messages, scoring, team-kill handling and whatever
a library further down had added (`missionStdLib.cs`'s mission-log calls too: 23 of the 24 stock maps with an
`onMissionLoad()` of their own leave its `logStandardMissionStart();` out [S]; `cs_lint.py` warns on a callback that
calls none of what the earlier definition calls, unless the map calls it elsewhere; where only a mission-log call is left out, with `--strict`). The rule: look at the chain first
(`cs_read.py` prints it, and each function that replaces an earlier definition), copy the function from the last file on the chain that defines it, and append the
additions to that copy, so that what was there still works as intended (the texts of `deathMessages.cs` are still said
because the copy still has the `getFancyDeathMessage()` lines). Show the boundary: a comment over the copy that says
where it is from, the copy's own comments left in, a blank line, then the additions. Stock does it: `DMstdLib.cs`'s
`vehicle::onDestroyed()` has `// left over from missionStdLib.cs` over the `vehicle::onDestroyedLog()` call and, under
`// enforce the rules`, the team-kill check that `multiplayerStdLib.cs`'s definition before it consists of [S];
`StatStdLib.cs` writes `// left over from DMstdLib.cs` over its copy, `OCC_Alpha_Construct.cs` and six more files
`// Taken from DMStdLib.cs` [C]. Rock's `RocksDMlib.cs` is stock `DMstdLib.cs`'s
`vehicle::onDestroyed()` plus one last line, `RocksVehicleOnDestroyed(%destroyed, %destroyer);`; Gen. Raven's
`Artificial_Intelligence_01.cs`, STEALTH and William's `Test_DM_on_the_Edge.cs` and `StatStdLib.cs` are the same body
with their own lines after it [C]. For
`vehicle::onDestroyed` the library body amounts to: call `vehicle::onDestroyedLog(%destroyed,
%destroyer)`, `say(0, 0, getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer)))`
when that message is not empty, and `antiTeamKill(%destroyer)` for a team kill in team play.

### 2.2 Campaign mission [S]

A mission script declares its briefing data, then drives the mission from callbacks and
`schedule()` polling loops:

```
MissionBriefInfo missionData
{
   title = *IDSTR_XX_TITLE;
   shortDesc = *IDSTR_XX_SHORTBRIEF;
   longDescRichText = *IDSTR_XX_LONGBRIEF;
   successDescRichText = *IDSTR_XX_DEBRIEF_SUCC;
   failDescRichText = *IDSTR_XX_DEBRIEF_FAIL;
   nextMission = *IDSTR_XX_NEXTMISSION;
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = *IDSTR_XX_OBJ1_SHORT;
   longTxt = *IDSTR_XX_OBJ1_LONG;
};

function onSPClientInit()              // single player: set up actors here
{
   $enemy = getObjectId("MissionGroup/enemies/lead");
   order($enemy, Guard, "MissionGroup/paths/patrol1");
}

function player::onAdd(%this) { $playerNum = %this; }

function vehicle::onAdd(%this)
{
   if (%this == playerManager::playerNumToVehicleId($playerNum))
      $playerNum.id = %this;
}

function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 5.0);
}
```

Other `MissionBriefInfo` fields seen in stock missions: `planet`, `campaign`, `dateOnMissionEnd`,
`media`, `location`, `successWavFile`, `endCinematicSmk`, `soundvol`. `nextMission` holds the next mission's file name without the `.cs`: plain text (`nextMission = "ha2";`, `HA1.cs`) or a tag with that text (`IDSTR_HA0_NEXTMISSION = 00206621, "HA1";`, `mission.strings.cs`), and the empty text for a campaign's last mission (`IDSTR_HE3_NEXTMISSION = 00202349, "";`) [S]. A field takes plain text where stock has a tag (`title = "Convergence";`, dun_Starscaper's Post-Prometheus campaign) [C]. Objectives take plain text the same way: `shortTxt = "Find patrol"; longTxt = "Go to Nav Alpha and look for the patrol.";` (Post-Prometheus `ab2.cs`, in 14 of its mission files) [C]. `scrambleNextMission = true;`, written in the block of the mission being left, beside its `nextMission` (stock `HE1.cs`, `HE2.cs`), sends the player from that mission's debrief straight on to the next mission (only the mission being left needs the line; `HE1.cs` and `HE2.cs` each write it in their own block): the campaign screen is skipped, so there is no vehicle bay and no save; only the briefing and the start are offered, and the player's Herc is healed: repaired and its ammunition refilled, and each living squad mate's vehicle repaired too (weapons lost and squad members lost stay lost). Objective status values:
`*IDSTR_OBJ_ACTIVE`, `*IDSTR_OBJ_COMPLETED`, `*IDSTR_OBJ_FAILED`; `missionObjStatus()` returns
`ALL_COMPLETED`, `ONE_OR_MORE_FAILED`, `IN_PROGRESS` or `NO_PRIMARY_OBJS`. `forceToDebrief()`
ends a single-player mission (single player only).

**A campaign mission against a multiplayer map** (the 35 stock campaign missions against the 24 stock maps) [S]:
- **The chain is shorter.** No campaign mission calls `exec()`: what is loaded is `stdlib.cs`, `missionStdLib.cs` and the
  mission (`loadMission()` runs for it too: it deletes `onSPClientInit` with the other callbacks). With no game-type
  library there is no scoreboard, no death message and no drop-in handling: each callback is the mission's own or
  `missionStdLib.cs`'s empty one.
- **It starts in `onSPClientInit()`** (all 35 define it and set their actors up there); `onMissionStart()` (33) holds
  little more than the music; none defines `onMissionLoad()`.
- **There is one player.** All 35 define `player::onAdd()` and most keep his number there (`$playerNum = %this;`);
  29 define `vehicle::onAdd()` (`HA1.cs` keeps his vehicle: `$playerNum.id = %this;`); none loops over
  `playerManager::getPlayerCount()`. His death is the
  mission's to notice (`vehicle::onDestroyed()`: `if(%this == $playerNum.id) $playerNum.missionFailed = true;`, `HA1.cs`).
- **The squad comes with him:** the set `PlayerSquad` (section 2), named by 29 missions; enemies are sent at it
  (`order(%group.lead, Attack, pick(playerSquad) );`).
- **The sides are declared:** `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED,
  *IDSTR_TEAM_YELLOW);` in `onSPClientInit()` (`setHostile()` in 9 missions); only 4 call `setTeam()`: the teams are in the `.mis`.
- **Every actor is in the `.mis`:** no campaign mission calls `newObject()`, `loadObject()`, `cloneVehicle()` or
  `deleteObject()`; they move what is there (`setPosition()` in 22, `dropPod()` in 15). Community campaigns do make
  vehicles in single player (dun_Starscaper's `NewObject("Dummy", Herc, 4 );`, the QSS library's `cloneVehicle()`) [C].
  An enemy Herc made in `onSPClientInit()` (`newObject()`, `setTeam(..., *IDSTR_TEAM_RED)`, `setPilotId()`, placed,
  `order(..., Attack, pick(playerSquad))`) fought the player with the stock `setHostile()` pair and without it. Put it
  into MissionGroup (`addToSet("MissionGroup", %v);`): left out, it outlived the mission and the next mission's load
  never ended (1.003r) or its campaign screen was drawn broken (retail 1.000); put in, it was gone in the next mission,
  its id given to one of that mission's own vehicles (so test by path, not `isObject(<old id>)`) [R, 1.003r and 1.000,
  lab GenCampaignSP (i)]. Stock campaign `CE2.cs` puts a vehicle into a MissionGroup subgroup the same way
  (`addToSet( myGetObjectId( "MissionGroup/Metagens" ), %vehicle );`) [S].
- **It ends by `forceToDebrief()`** (all 35). The argument is the result the debrief screen heads with: stock passes the screen's own strings, `*IDSTR_MISSION_SUCCESSFUL` ("MISSION SUCCESSFUL") or `*IDSTR_MISSION_FAILED` ("MISSION FAILED"), both in `gui.strings.cs` beside `IDSTR_DEBRIEF` "DEBRIEFING" and `IDSTR_REPLAY` "REPLAY MISSION", or text of its own (`forceToDebrief("Mission scrubbed");`, `HD1.cs` `fail()`). Of the 146 calls in the 35 missions, 105 pass nothing (`win()` sets every objective completed, then `schedule("forceToDebrief();", 3.0);`, `HA2.cs`), 22 `*IDSTR_MISSION_FAILED`, 18 `*IDSTR_MISSION_SUCCESSFUL`, 1 its own text. Which way it went is written into the primary objectives, in the words of the objectives section: `win()` sets every one `*IDSTR_OBJ_COMPLETED` before its bare call; a loss is the event that section names (`HA1.cs`'s primary objective 4, "Harabec Storm must survive.": its `rebel::vehicle::onDestroyed()` for Harabec sets `$playerNum.missionFailed = true;` and calls `schedule("forceToDebrief();", 5.0);`; `HE1.cs`'s `caanon::structure::onDestroyed()` calls `missionFailed(caanonDied)`, which sets objective 8, "Rescue Caanon Weathers...", `*IDSTR_OBJ_FAILED`, then `forceToDebrief();`). The player's own death is one line, `if(%this == $playerNum.id) $playerNum.missionFailed = true;` in `vehicle::onDestroyed()` (`HA1.cs`, `ha6.cs`), a flag the later code tests (`HA1.cs`'s `actorTalks()` stays silent after it). The debriefing's body is the block's `successDescRichText` or `failDescRichText` [S], after `updatePlanetInventory(<mission>)` on a win (all 35); none calls
  `missionEndConditionMet()` or `messageBox()`. The reward function also writes the campaign's block from inside a
  mission: `campaignInfo.techlevel=4;` (14 lines of `missionStdLib.cs`).
- **No mission defines `onMissionEnd()`:** none of the 35, no training mission and no community campaign mission of the corpus; what is in effect is `missionStdLib.cs`'s, which only calls `logStandardMissionEnd();`. A mission's closing work goes before its `forceToDebrief()` (`HA1.cs`: `schedule("forceToDebrief();", 5.0);` after the objective's `status` is set). In single player the engine did not call a mission's own `onMissionEnd()`: no line after `forceToDebrief()`, the debrief, the campaign screen or the next mission's load [R, retail 1.000, lab GenCampaignSP (j)].
- **Training missions are a campaign folder of their own:** the game's `training\` folder holds `campaign.cs` (a `Campaign campaignInfo` block and one `TrainingMission trainingMission<n>` block per lesson: `desc`, `name = "training1";`, `bmp`, `playerVeh = "TR_Emancipator.fvh";`, `squadMate1`-`3` and `squadMateVeh1`-`3`), `training1.cs` to `training4.cs` with their `.mis` of the same names, and `training_fns.cs`, which each lesson `exec()`s on its first line. `training_fns.cs` defines `onSPClientInit()` (it reads the nav points, switches them all off with `disableAllNavPoints()`, then calls `initTrainer()`), `onMissionStart()` (the music, a key map, `$Client::TrainingMissionStatus = "IN_PROGRESS";`), `player::onAdd()`, `vehicle::onAdd()` and the pass and fail helpers; each lesson defines its own `initTrainer()`, where the lesson starts: the instructor's lines as a `schedule()` list, then the first task (`schedule("setNavAlpha();", 115);`, `training1.cs`). A lesson ends by `TRForceToDebrief(text)`, the training form of `forceToDebrief()`, called through `training_fns.cs`'s `onForceToDebrief(%string)` from its `onMissionCompleted()` and `onMissionFailed()`, which also set `$Client::TrainingMissionStatus` [S].
- **Commands only the campaign missions call:** the order menu (`addGeneralOrder`, `forceCommandPopup`), the cameras
  (`setDominantCamera`, `setPlayerCamera`, `setOrbitCamera`, `setWidescreen`, `lockUserInput`), `isSafe`, `pick`,
  `setHercOwner`, `killChannel`, the inventory commands. Only the maps call `allowVehicle` and its kin, `redrop`,
  `serverInitScoreBoard`, `getFancyDeathMessage`, `missionEndConditionMet`.

The brief's three commands, `MissionBriefLoad()`, `MissionBriefFlush()` (the only one stock calls, in
`stdlib.cs`) and `MissionBriefEcho()`, read in retail 1.000 [E]: `Load` takes the
first `MissionBriefInfo` block, sorts the `MissionBriefObjective` blocks by `isPrimary` and lists the `DropPoint`
blocks, and refuses while a brief is loaded; `Flush` empties the lists and deletes the declared blocks of the three
kinds; `Echo` prints the loaded brief (nothing with none loaded [R, 1.000]). The objectives
dialog reloads when the count of declared objectives changes (an objective declared in mid-mission should show; not
run); the vehicle lab's inventory goes by the info's `planet` [E].

### 2.3 Dedicated server config [S]

Plain assignments and `allow*` calls, top to bottom:

```
$server::Hostname = "My Server";       // under 22 characters
$server::Password = "";
$server::MaxPlayers = 16;
$server::FragLimit = 0;                // 0 = no limit
$server::TimeLimit = 20;               // minutes
$server::TeamPlay = false;
$server::DropInProgress = true;
$MissionCycling::Stage0 = "DM_Avalanche";
$MissionCycling::Stage1 = "DM_Lunacy";
$server::Mission = $MissionCycling::Stage0;
allowVehicle(all, true);
allowVehicle(29, false);               // by id
allowWeapon(all, true);
allowComponent(all, true);
```

**`$server::DropInProgress = false;`** refuses a join while a game is under way; the joining client is told
`IDSTR_SERVER_NO_DROP_ERROR`: "This server does not allow drop-in progress.  You may only join this server while a game
is being set up." [S, `gui.strings.cs`]. A game mode that lets some players back in keeps its own state instead:
`OVStdLib.cs` 3.5 (Orogogus, Pincushion, Dolf Kooz) marks each player in `player::onAdd` (`%player.OVstate = "wait";`, then
`"alive"`, `"dead"`, `"tked"`), and its `vehicle::onAdd` destroys the vehicle of a player who drops once the game is under
way, a late joiner or one already killed, 3 s after it is added, `schedule("healObject(" @ %vehicle @ ", -50000);", 3);` (Dolf
Kooz's comment: "i tried 1 second but wasn't long enough"), with `Say(%player,0,"Sorry, you can't join until the next
game.");`, unless `$OVjoinGameInProgress` is set or the game has not started; a team-killed player may drop again [C].

**The mission list** [R, 1.004 and 1.000; nobody joined]: when a mission ends (`missionEndConditionMet();` in the
run) the game loads the next stage, and after the last one `Stage0` again: two stages played A, B, A, B, A. A
`$server::Mission` that is not in the list is played first, then `Stage0`. A stage naming a map that does not exist
stops the cycle: the console shows `exec: invalid script file <name>.cs.` and `loadObject: Error reading file`, and the
server stays up with no mission (no fall-back to `Stage0` in 300 s). `$server::TimeLimit` counts in minutes from the first drop-in (`onMissionStart`), not from the load: at 1 the mission ended 60.0 s after `onMissionStart`; with a player only joined (JOIN GAME never pressed), or nobody joined, it ended nothing [R, retail 1.000 server, 1.003r client]. Whether it restarts at a later drop-in, or after everybody leaves: not run. Community configs end the list with an empty stage
(`$MissionCycling::Stage6 = "";`) [C]. No script has to cycle the maps.

Other `$server::` variables in stock configs: `MassLimit`, `CombatValueLimit`, `TeamMassLimit`,
`TeamCombatValueLimit`, `TechLevelLimit` (0–128), `AllowMixedTech`, `FactoryVehOnly`,
`AllowTeamRed/Blue/Yellow/Purple`, `UDPPortNumber`, `SpawnLimit`.

**`$server::dynamix = true;` and `$server::wonnet = true;`** on the host each put a logo before the server's name in a
client's JOIN GAME list: a red "Dynamix" logo, a red "WON" logo (the mark the public WON servers carry); with neither set
there is none [R, 1.000 server, 1.003r client, each set at the map file's top level; both at once, a server config instead of the map, and any effect besides the list not run]. Stock
`gui.strings.cs` names the two pictures, `IDBMP_ICON_WON` (`icon_won.bmp`) and `IDBMP_ICON_DYNAMIX` (`icon_dyn.bmp`) [S].
No stock script sets either; 12 community maps (7 of them D.I Juice's) carry `// $server::wonnet = true;`, commented out [C].

**What the host's fields mean, in Dynamix's manual** (the Pilot Guide's Host Menu pages; the `$server::` variable of the
same name is matched by name only: the manual names no variable) [S, Pilot Guide]: the time limit is in minutes, blank for none, and a
multiplayer game lasts 24 hours (1,440 minutes) at most; the frag limit is kills by one player and ends the game; the
spawn limit is how often a player comes back after being killed, and then "the game will end for that particular
player"; the tech level, combat value and mass limits are per vehicle, and combat value and mass can be set per team
too; at least two teams; drop in progress lets players enter a game already running; factory vehicles only allows only
the preset vehicles. **A `$server::` switch does what its name says when `TRUE` and the opposite when `FALSE`, and the game behaves so.**
**`$server::AllowMixedTech = TRUE;` lets human vehicles use Cybrid components and Cybrid vehicles
human ones; `FALSE` keeps each to its own**: as the name says, and as the manual's Vehicle Depot page says (it
lists the other side's components "when the Tech Mixing option is utilized"); the stock Cybrids-against-humans config
sets `FALSE` ("no tech mixing", Dynamix's comment on such a map, `CTF_Titanic_Assault.cs`), the other CTF configs
`TRUE` [S]. (The manual's Host Menu sentence, "If this option is enabled, Cybrid vehicles are not allowed to use human
components", reads the other way round.) A dedicated server holds "about twice as many
players" as a hosted one, and a host should set up the vehicles before creating the server: loading vehicles and
components while hosting lags the players [S, Pilot Guide].

**From Dynamix's patch readmes** (1.003 and 1.004) [S; not seen in a run unless said]:
- `$server::TeamDamage = false;` turns off damage between team-mates. In 1.003 team damage is on by default, in 1.004
  off. Set it at the top of the `Server_*.cs` config (dedicated) or the map script (hosted), or in `autoexec.cs` for
  every mission. Retail 1.000 has no such variable [E]; about 200 community scripts set it [C].
- Since 1.003 `allowVehicle(all, false)` acts on every vehicle, cheat vehicles included, so `allowVehicle(all, false);
  allowVehicle(30, true);` allows only Emancipators. Earlier it left the cheat vehicles allowed.
- `disallow.cs` (1.003 readme): "called on the server *after* the mission is setup and after any server scripts are
  called, so that it has the last word on what vehicles are allowed"; by default it disallows the cheat vehicles. No copy
  of it is in any volume or script of the corpus, and no stock script `exec`s it. On a server with nobody joined, a
  loose `disallow.cs` (in the game folder or in `scripts\`) did not run, at the first load or at a mission change
  [R, 1.004 and 1.003r], and not with a player joined and dropped in, nor at the next mission load [R, 1.004 and 1.003r]:
  in these builds the game does not run a `disallow.cs` by itself; a script that wants one `exec`s it, as the community map
  `DM_Prometheus.cs` (sshmaps) does [C].
- Before 1.004: On retail 1.000 the cheats work as the notes say: a client's own loose `datHerc_rb_oly.cs` with `hercRot` doubled turned its Olympian in place at 99 deg/s against the stock 75 on a stock server, and a client's vehicle file with AntiGrav on both special mounts (5 t lighter: it accelerates and turns faster) was kept as sent, both with no kick and no message [R, retail 1.000 server and client, lab ClientData]. Not run on a 1.004 server.
- 1.004: "All vehicle data is now downloaded from the server". The community's "no scap-pop" mod is one column: the shield capacitor's `selfDamage` set to 0, `newCapacitor ( 845 , ShieldCapacitor, 1500 , 25.00 , 0.0 );` in place of stock's `0.1` (`datintmounts.cs`); it must run on the server: changed on a client it has no effect on 1.004. A server admits only 1.004 clients unless
  `$allowOldClients = true;` (stock `console.cs` sets it `false`), which gives up that protection. (A community server
  admin wrote in 2002, after 1.004, that a client without the server's data mod keeps its own limits [C]. A 1.003r
  or 1.000 client stopped drawing when a 1.000 server made a Herc of an id only the server's script defined, after the
  join; a stock Olympian in its place did not [R]: that client did not get the new vehicle's data from the server. At the
  join the server compares the number of vehicle chassis: one more or one fewer on the client and it is refused,
  "CONNECTION REJECTED. CLIENT AND SERVER DISAGREE ON THE NUMBER OF VEHICLE CHASSES AVAIALABLE"
  (`IDSTR_CN_ERR_BAD_NUM_VEHICLES`, stock `gui.strings.cs`; also `..._BAD_NUM_WEAPONS`, `..._BAD_NUM_COMPONENTS`) [S;
  R, 1.000 server, 1.003r and 1.000 clients]; with the id defined by the same file on both before the join, the client
  drew the new Herc [R]. Same count, other values on the client: not run. A 1.004 client: not run.) `hercPos` with
  `minPosVel` 3 above `maxForPosVel` 2, defined again mid-mission: both Hercs of the id stood still, the one made before
  too; with `minPosVel` 1 the one made before kept the stock speed, the one made after crept about 0.5 m/s [R, 1.000,
  one run each]. Cheat commands such
  as `allowWeapon` no longer work from a multiplayer client; the server reaches them with `focusServer()` "for the
  purposes of setting up mods". A map's `.cs` needs no `focusServer()` around its allows: stock maps call `allowVehicle("all", true)` bare, in `setDefaultMissionItems()` (`DM_City_on_the_Edge.cs`) [S]; the community's `focusserver(); ...; focusclient();` lines are typed at a host's console (`console_basics.txt`: "After typing focusServer(); You must type focusClient();") or written for both uses (`enableFlyers.cs`, run "at the top of your map's script" or from the console) [C]. Known issue: vehicle values are not reset between multiplayer sessions, so a client that
  played a modded 1.004 server can keep some of them on a 1.003 server. On the server too: a stock Herc id defined
  again by script stays defined after a mission change in the same process (a Herc 33 made in mission 2 read the new
  name) [R, 1.004 and 1.000]. In that run, on 1.004 only, mission 1's script-made Hercs were gone after the change
  while the map's `onMissionEnd()` was the one that runs by default; with the stock `missionStdLib.cs` body
  (`logStandardMissionEnd();`) they survived, as on 1.000 [R]: which file defines that default is not known.
- 1.004: chat wav files longer than 15 seconds are ignored; `ignorePlayer(id, true|false)` blocks a player's chat, with
  the id from `playerList()`.
`allowVehicle` keywords: `all all_tanks all_hercs all_human all_cybrid display`;
`allowWeapon`: `all all_common all_human all_cybrid all_alien all_ammo all_energy all_locking display`, or a weapon id (stock `Server_TDM.cs`: `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` and one line per weapon) [S];
`allowComponent`: `all all_common all_human all_cybrid all_alien display`. One community command list (`SS function.doc`) gives a third argument, a count: `allowComponent(133,true,1);#allow one(1) zeta reactor` [C]. On a multiplayer server there is none: with three arguments `allowComponent` and `allowWeapon` print their usage text, change nothing and return `False` [R, 1.004 and 1.000]. Every call returns `False`, two arguments or three, so only `display` shows whether it worked [R]. Stock campaigns set counts with `inventoryComponentSet(planet, id, amount)` and `InventoryComponentAdjust(planet, id, n)` instead [S].
**Where the calls go, and who has the last word** [S, C]: stock's server configs (`Server_ATR_DM.cs` and the others) call `allowVehicle`, `allowWeapon`, `allowComponent` at the file's top level, once when the server starts; community configs put the same calls in `function setAllowedItems()`, under the comment "These items will be allowed by default -- your mission script can change these by calling allowVehicle, allowComponent, or allowWeapon" (98 server files). Stock `stdlib.cs`'s `loadMission()` calls `setAllowedItems();` just before `exec(<map>.cs)`, so the config's list is set again at every mission and a map's own calls at its top level, run after it, win: ShatteredStar's `MvI_BridgesSS.cs` calls `setRules();` at its top level, which disallows single ids (`allowComponent(845,FALSE); //scap`) and says so in its `setGameInfo` text [C]. The 40 community configs of one form open `setAllowedItems()` with a reset, `exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE);`, so no map's list carries into the next mission [C]. Under a stock config nothing in the stock scripts sets the list again between missions (stock `console.cs`'s client branch defines `setAllowedItems()` empty; the stock configs make their calls once, at their top level), so a map's own `allowVehicle(9, true)` is still in force on the next map unless that map or the config sets it again [S, read from the code; not run]: a server that wants each map's list to stand alone uses the resetting `setAllowedItems()` above; stock `multiplayer\defaultVehicles.cs` turns every vehicle off (`allowVehicle( all, false);   // first turn them all off`) and on again one by one, the Flyers among them (`allowVehicle(   9, true );  // Banshee Flyer`, 91 Cybrid Advocate, 93 Consul Bomber), leaving off only single-player, cinematic, pirate and cargo ids (27, 28, 40, 42-44, 50, 51, 60-71, 73, 95, 96, 133-136) [S, the patched `defaultvehicles.cs`]. A server that bans an item for every map puts the ban in `setAllowedItems()`, after that reset, and runs maps that do not allow it again. `setDefaultMissionItems()` is not that place: Dynamix's comment over its empty stock body says "called by the create multiplayer shell to initialize the vehicle, component, and weapon list" (`multiplayerStdLib.cs`), the Create Game screen; stock maps that allow all do it there (`CTF_City_on_the_Edge.cs`: `allowVehicle("all", true); allowComponent("all", true); allowWeapon("all", true);`) [S]. `TRUE`/`FALSE` and `true`/`false` are the same: stock writes `allowComponent(200, TRUE);`, `allowComponent("all", true)` and the keyword bare or quoted (`allowVehicle(all, FALSE);`) [S]. A ban does not reach AI vehicles a script makes: with `allowWeapon()` false for all six of the Olympian's weapons (105, 107, 115; `allowWeapon(display, true)` listed them gone), an AI Olympian made by `newObject()` and one by `loadObject(name, "Olympian.fvh")` kept them (their stored files hold the stock loadout) and hit the target with them, as Pincushion guessed in the tJY thread "OV - Overrun" ("you can ban the Sguns (or anything) for players but the AI (including turrets) will still use them") [R, retail 1.000 server, lab AllowAI; turrets not run]. Nor does a ban reach a player's vehicle that already carries the item: with the Shield Modulator (840) and all three of an Olympian's weapon kinds (105, 107, 115) banned while the player's vehicle was in the field (the `display` lists left all four out), the vehicle kept every component and weapon and went on hitting its target with them (48 hits in the next 10 s); after a mission change to a map that makes the same bans at its top level, the player dropped in again with the same saved vehicle, with no message box, everything fitted and firing [R, retail 1.000 server, 1.003r client, lab AllowCarried]. Not run: whether the vehicle depot refuses a banned item when a player builds or changes a vehicle there. Scripts that keep an item out of the field read what a vehicle carries in `vehicle::onAdd()`: Gen. Raven's Console Stuff, under "Ban Inviso Predators" ("Kills on spawn if they have a Predator with Carlam armor"), walks `getComponentCount(%v)` and `getComponentId(%v,%i)` and for id 926 gives `healobject(%v,-50000);messagebox(%p,"Inviso-Predators are not allowed in this server.");` (as printed there, its `while` loop lacks the `%i++`) [C].

Vehicle ids used by `allowVehicle` [S]: 1 Apocalypse, 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk,
6 Paladin, 7 Myrmidon, 8 Disrupter; 10–17 the Knight versions in the same order; 20 Seeker,
21 Goad, 22 Shepherd, 23 Adjudicator, 24 Executioner, 25 Bolo, 26 Recluse; 29 Prometheus;
30 Emancipator, 31 Avenger, 32 Dreadlock, 33 Olympian; 35–37 Metagen Seeker/Goad/Shepherd;
40 Harabec's Apocalypse, 41 Predator, 42 Caanan's Basilisk; 50 Pirate Apocalypse,
52 Pirate Emancipator; 55/56 platinum Adjudicator/Executioner.

**A player in a Flyer** [C; R, 1.000 server, 1.003r client]: Flyers were never fully made playable by Dynamix;
the community has worked to make them as playable as the other vehicles, with limited success. The community's way is `enableFlyers.cs` (MIB Flyer
Expansion Pack 2.0; the same code in Com. Sentinal's SentMod), run "at the top of your map's script" or from the console: it
calls `allowVehicle` for the eleven flyer ids between `focusserver();` and `focusclient();`, defines
`function vehicle::onAdd(%vehicleId) { order(%vehicleId, guard, 0); }` under the comment "Let flyers take-off on
spawn" (it replaces the chain's `vehicle::onAdd()`, and it orders every vehicle that is added, not only flyers), and
reloads every player's Banshee, Knight's Banshee or Advocate every 5 s (`reloadObject(%vehicleId, 99999)` in a
`schedule`d `autoReload()`; the copy in the M.I.B. Map Pack 6-1 reloads every player's vehicle, with no
`isFlyer()` test; `isFlyer(%vehicleId)` in `enableFlyers.cs` returns true when `getVehicleName(%vehicleId)` reads `Banshee`, `Knight's Banshee` or `Advocate`) [C]. In a run with `allowVehicle(9, true);` at the top level of the map's
script (no `focusserver()`, on a dedicated server) and that `vehicle::onAdd()`, a player flew a Banshee
(`getVehicleName()` read `Banshee`): it climbed from the ground (100) to about 197 within 4 s and flew on north at about 25 m/s, also after
the client posted speed 0 and stop [R, 1.000 server, 1.003r client]; the file's own comments give each part its job: "Let flyers take-off on
spawn" over the `guard, 0` order, "Auto-reload for the flyers" over `autoReload()`; a map that lets players fly copies both [C]. A client that hosted a game (retail 1.000) after its start-up script had defined a Flyer (`buildFlyer(47, file)`, the stock Banshee's data) and a Herc 46 and allowed both (`allowVehicle(47, true)`) printed no error; the vehicle lab's STANDARD list showed no Banshee on its first page (Adjudicator to Goad, where it would sort) [R, 1.000 client hosting]. That page is, name for name, the client's `Vehicles\*.fvh` files A-Z; the mods make a new vehicle selectable by a `.fvh` holding it in `Vehicles\` (modherc.txt: "If you use the fvh it will be in your default vehicle directory"; Shadow Army Mod's flyreadme.txt, the advanced_flyers and SS_Skin_Mod_V2 readmes, Krystal Mod's notes) [C]; Nova's library (`Nova_LibExt.cs`, run with Memstar) writes one per new id: `newObject` of the id, `storeObject(<vehicle>, "mods\\session\\<name> [ID-<id>].fvh")`, `deleteObject`, then `setVehicleDir()`, not a retail command, points the list at that folder [C]: defining and allowing an id is not enough for that list; a `.fvh` written by `storeObject` into `Vehicles\` appears in it under the file's name, on a joined client from the client's own folder, not the server's (the data skill, "Adding or changing a vehicle"). A vehicle file whose Banshee had no computer was refused in the wait room with "THIS
VEHICLE IS UNPILOTABLE BECAUSE IT DOES NOT HAVE A COMPUTER." and nothing dropped [R]; the same file with computer 801 in that mount flew (the Banshee above) [R, 1.000 server, 1.003r client]: the file was built from stock `HA1.mis`'s Banshee record, as no stock or community loadout file of a Flyer is known; the stock Banshee 9 itself gives its computer mount nothing (`defaultMountables( 100, 200, 0, 926 )`, stock `datFlyer_tr_bans.cs`: the data skill, weapon ids) [S]; stock `gui.strings.cs` has the
same text for a missing reactor and a missing engine (`IDSTR_MISSING_REACTOR`, `_ENGINE`, `_COMPUTER`) [S]. Once in
three runs of the same armed Banshee the server ended (exit code 0xC0000005) as the player pressed JOIN GAME [R, retail 1.000
server, 1.003r client: one end in three runs, one in four, and one in three under a fault monitor, which caught a read of
address 0 inside the exe; cause not known]. Its two weapons (ids 10 and 11) are bombs that no stock mission or multiplayer map uses, only partly
implemented (data skill, weapon ids) (stock `datProjectile.cs`: "launched with zero
velocity and accelerate only due to gravity") [S]; one shot posted by the client took each weapon panel's count from 5
to 4, the run without the shot stayed at 5 [R, 1.000 server, 1.003r client]; how long after the post the count fell was
not measured closer than a few seconds. No bomb was seen fall, from the cockpit or from the outside view (Ctrl+O, `IDACTION_ORBIT_CAMERA`,
as stock `keyMaps\EarthSiege2.cs` binds it) [R; S]. The drop reaches the ground and hits all the same: released by a player's Banshee about 98 m up, the first `vehicle::onAttacked` on a held vehicle below came 4.4 and 4.5 s later; a Herc 33 took 12 calls naming the Banshee and lost no armor (`dumpDamage` 100% before and after, every part), a Talon with no shield took 20 and was destroyed (`KILL: 2049 2048`); the same flight without the shot hit nothing. Where it came down differed between the two runs: 125 m ahead along the Banshee's motion in one, at the release point in the other; what decides it is not known [R, retail 1.000 server, 1.003r client, one run each].

## 3. Objects, ids, players and teams

- **Map objects** are named in the mission editor and addressed by path from `MissionGroup`:
  `getObjectId("MissionGroup\\Blue Base\\gate")` or `"MissionGroup/Blue Base/gate"` (both slash
  styles appear in stock scripts; inside `"..."` a backslash must be doubled). An id, the id as text, a `\\` path
  and a `/` path all work for `getObjectId`, `isObject`, `getPosition`, `deleteObject`, `order` and `setPilotId`.
  **A bare object name does not, once the object is in MissionGroup** (`"h1"`, placed in the editor, or a script-made
  Herc moved into a group: `getObjectId` gives nothing, `order` prints `parseOrder: unable to locate primary object`)
  [R, 1.003r and 1.000]. A vehicle just made by `newObject("Name", ...)` or `loadObject("Name", ...)` sits at the root
  of the object tree, and there its bare name does reach it: `getObjectId("ClaudeV")` gave its id, `isObject(ClaudeV)`
  True, and `ClaudeV.mark` is the same dot-operator variable as `%v.mark`; after `addToSet("MissionGroup", %v)` the same
  reads gave `False` with `Could not locate object: ClaudeV` [R, 1.004, 1.000 and 1.003r]. Keep the id. **And
  `getTeam` wants the id**: given a path it
  reads `Neutral` whatever the team, so write `getTeam(getObjectId(path))`. `getObjectId(0)` is 2048 and
  `isObject(0)` is `True` [R, 1.003r and 1.000]. **The id the mission editor shows** (the number to the right of an
  object's name in the tree view) is for the console, `echo(getPosition(8282, z));`; Dynamix's DrAwkward on the tJY
  forum (1999): "dont use this number to script. It can change when the mission is reloaded." A script reaches a map
  object by its path [C; S: stock scripts write paths, `getObjectId("MissionGroup/...")`].
- A **group path** (a folder of objects, or a folder of path markers) is passed as the string
  itself: `order($herc, Guard, "MissionGroup/patrolPath")` [S].
- **Editor numbers are not ids to keep.** The number the mission editor shows left of an object "is usually the same, but can change each time you load the mission": type it at the console to test (`damageObject(8284, 1000);`), but a script names the object by its full path (`damageObject("MissionGroup/RedBase/Command Center", 1000);`; a name may hold spaces) [S, Mission Editor readme].
- **Drop points** [S, Mission Editor readme]: vehicles drop at the drop points of the group in turn (the first vehicle at the first, the second at the second; after the last the first again), facing the way the point's arrow points. `mis_tree.py --find DropPoint map.mis` lists a map's drop points with their groups (`--groups` lists the groups only). Team games use `DropPointGroup1` yellow, `DropPointGroup2` red, `DropPointGroup3` blue, `DropPointGroup4` purple; the stock maps carry `DropPointGroup` and `DropPointGroup1`..`4` [S]. A vehicle or player on a team drops at that team's group: red at red's, blue at blue's. Of the 23 retail multiplayer `.mis` files, 20 hold `MissionGroup/DropPointGroup` and `DropPointGroup1`..`4` (class `ESDropPointGroup`), 3 only `1`..`4` [S] (`mis_tree.py --groups map.mis` lists them). Keep nothing but drop points in a drop-point group: the game asks every member of the group for its place, and in retail 1.000 a member that gives none (anything that is not a marker) leaves the place unset, so a joining vehicle can land at a random spot and the server can end [E, read in retail 1.000, not run in the game]. A script walks a drop-point group like any other group and reads or moves each point: `%ob = getNextObject("MissionGroup\\DropPointGroup", 0);`, then `getPosition(%ob, x)` (`y`, `z`, `rot`) and `setPosition(%ob, ...)`, the next with `getNextObject("MissionGroup\\DropPointGroup", %ob)` (Tem's `moveDPG()` in `DM_City_moving_code.cs`, which moves a city and its drop points together) [C].
- **Sensorable** (a flag of a StaticInterior in the mission editor's inspector): with it off, the building is not drawn on
  the radar (with it on, a mark), yet it still stops a Herc driven into it and a Laser shot at a target behind it, and
  that target can still be selected [R, 1.000 server, 1.003r client].
  SLaSh's `Mapper's_Lounge.cs` tells its players that "making objects un-sensorable helps to reduce map lag" [C]. In a
  run that measured the client's frame rate only, 19 StaticInteriors in view lowered it by about 1 fps at most, inside
  the spread of the control runs, and `sensorable` 0 made no difference the runs could tell apart: the client drew
  about 12 fps whatever was in view [R, 1.000 server, 1.003r client, nothing moving]. Five times as many, 95
  StaticInteriors 1150 to 3560 m ahead, took about 1 fps off (10.55 and 10.65 against 11.28 and 12.14 with none).
  What changed the frame rate was where the client looked: turning on the spot near the south edge of a flat map
  2.8 km long, a frame took 70 to 89 ms facing north up the field and 20 ms facing south, with the 95 buildings
  north as with none (they added 5 to 15 ms near north). The same turn from the middle of the field, with about
  1400 m of ground to the north and south and 850 m to the east and west, gave 52 and 48 ms facing north and south
  and about 40 ms facing east and west: the frame takes longer the farther the ground in view reaches [R, 1.000
  server, 1.003r client, one PC; not run: another graphics card]. A trace of a standing client on the empty flat map shows
  where such a frame goes: the terrain in view, drawn one square at a time in two passes (texture, then lightmap),
  with the game's own code about 7 % of the frame [E, retail 1.000 client, OpenGL, one PC]. So on the client it is
  the ground in view, more than the buildings on it, that costs frames. How much of that ground is drawn is the
  player's own setting, the Options screen's SCENERY DETAIL (`$pref::sceneryDetail`, 0 to 1): standing near that south
  edge facing north, 0 gave 268 fps with 358 terrain polygons a frame, 0.05 116 fps (1,166), 0.1 62 (2,300), 0.2 24
  (6,333), 0.3 14.9 (10,182), 0.398 and 1 11 to 13 fps (12,016 at both); zoomed in at 0.398, 33 fps with 4,302. At 0
  the ground is a few very large squares and the hills at the horizon are gone [R, retail 1.000 client and server,
  OpenGL, one PC; the setting changed in `defaultPrefs.cs` before the client's start]. Set by a client script in play
  (`$pref::sceneryDetail = 0;`, 20 s later `= 1;`, each from `schedule`) it acted by the next second counted, both ways:
  358 polygons and 195-303 fps, then 12,016 polygons at once, the fps falling to 12 over about 15 s; no menu or call
  was needed [R, retail 1.000 client, one run; not run: the slider moved in
  play, a hilly map, AI or buildings in view]. `$pref::autoDetail` (the Sim Prefs box's AUTO DETAIL AGGRESSIVENESS)
  set to 0, 0.3 or 1 in `defaultPrefs.cs` moved no detail pref and no polygon count in 80 s, standing still at about
  13 fps [R, retail 1.000 client, one run each; not run: moving, a lower frame rate]. The counters behind these figures: the frame hook, below. What the
  claim says of the server and the link was not measured. Not run: whether an AI sees or shoots through an interior
  with it off.
  Destruction: sshmaps' `CTF_Fortresses map info.txt` (/ {HM} Sabre -*-) says destroying the base's Zen power generators "may cause lag" and that damage to one "will set off a chain reaction" [C]. With the map's 60 generators (StaticShapes `xzen_dark.dts`, two stacks of 30) copied onto a flat map, `damageObject(<generator>, 50000)` (stock `CE2.cs`'s call) on one destroyed that one only, no chain, with a client joined or nobody; on all 30 of a stack 300 m in front of a joined client the frame rate did not fall (17.5 fps before the damage, 19.7 to 20.2 after; the control 21.1 to 21.3; the early fall, before any damage, is not explained); none of these destructions called `structure::onDestroyed()` or `structure::onAttacked()`, which the map defined [R, retail 1.000 server, 1.003r client, one run each; not run: generators destroyed by weapon fire].
- **A moved `.mis` object** (a StaticShape) read back by `getPosition` in the tick of its `setPosition` gives its old place, 2 s later the new one, as a nav marker just moved does [R, retail 1.000].
- **Walk a group**: `%o = getNextObject(%group, 0);` then `%o = getNextObject(%group, %o);` until
  it returns 0 [S]. Delete a child only after the walk, or read `getNextObject(%group, 0)` again after each delete as the MissionCleanup loop does: deleting each child inside the walk, the next one read before the delete, left one of 60 unreached [R, retail 1.000]. `getGroup(%obj)` gives the parent, `getObjectName(%id)` the name [E]. Inside an `onDestroyed()` handler the destroyed object's `getGroup()` still gives its group: stock `HE1.cs` tests `if (getGroup(%this) == $delta)` in `cybrid::vehicle::onDestroyed(%this, %who)`, `HC2.cs` `if( getGroup(%this) == $nexusGroup )` in its own, and `ce4.cs`'s `base::structure::onDestroyed(%this,%who)` calls `destroyGroup(getGroup(%this));` [S].
- **Players vs vehicles.** A player number (2049, 2050, …; the host of a non-dedicated game is
  2049 [R, 1.004]) is not a
  vehicle id. Convert with `playerManager::vehicleIdToPlayerNum(%veh)` (0 for an AI vehicle) and
  `playerManager::playerNumToVehicleId(%player)`. Player-directed commands (`say`, `messageBox`,
  `setHudTimer`, `fadeEvent`, `playSound`) take player numbers; world commands (`getTeam`,
  `setPosition`, `healObject`, `order`) take vehicle or object ids.
  **The server, 2048, acts as a player: AI (server) vehicles belong to it**; the console's `KILL` line shows such a vehicle's side as 2048 [R, 1.003r]. An AI vehicle's pilot is only a name on the vehicle: `getHUDName(%veh)` returns that pilot name. Player vehicles each belong to their own player number, found with `playerManager::vehicleIdToPlayerNum(%veh)`. `vehicleIdToPlayerNum` returns 0, which reads as false, for an AI vehicle; any other value means a real player using the game's GUI and their own controls, so `if (%player)` tells a human from an AI [OVStdLib uses the same test]. **What the `playerManager::` commands give** [R, 1.004 and 1.000, one client joined]:
  `vehicleIdToPlayerNum()` is 0 for everything but a player's vehicle (an AI Herc, a Herc with no pilot, a turret, a
  shape, a marker, a group, 2049 itself, 2048, 0, -1, text), printing `vehicle id N not found` for a non-vehicle; for a
  player's wreck it still gives the player. `playerNumToVehicleId()` is empty for a player in the wait room and for
  anything but a player number; after the player's vehicle is destroyed it goes on giving that wreck's id (10 s on,
  with the player back at the vehicle choice), so test the vehicle with `isObject` and its health before using it. A player who goes back from play to the wait room (Esc, then YES to "Would you like to exit to the wait room?") still counted in the player count and that vehicle still existed (`isObject` True) at 36 s of the run; after the wait room's EXIT GAME both were gone [R, 1.000 server, 1.003r client]; what `playerNumToVehicleId()` gives then, and whether that vehicle is destroyed later, was not checked. A community arena (Gladiator, Mars Systems) warns its players by `messagebox` "DO NOT PRESS ESCAPE & EXIT TO WAIT ROOM" inside its boxes [C].
  `getPlayerNum(i)` past the last player gives 0, and a text index reads as 0; `getPlayer(i)` gives the player's
  name, and `true` past the last. `getPlayerCount()` counts joined players only, never AI. `resetPlayerManager()`
  called mid-mission changed nothing these commands read.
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

- **Teams.** `getTeam(id)` returns the team **name text**, and `setTeam(id, team)` takes it, so
  compare and assign with the starred tags: `*IDSTR_TEAM_YELLOW`, `*IDSTR_TEAM_BLUE`,
  `*IDSTR_TEAM_RED`, `*IDSTR_TEAM_PURPLE`, `*IDSTR_TEAM_NEUTRAL`. `say()` is the exception: to
  address a team it wants the **unstarred** tag number (section 5). `getTeam` of a neutral object returns `False`, not the
  neutral team's name [R, 1.004; 1.003r and 1.000], so a comparison with `*IDSTR_TEAM_NEUTRAL` never matches it, and
  `setTeam` with `*IDSTR_TEAM_NEUTRAL`, an unstarred tag, `"Yellow"` or 0 leaves `getTeam` reading `False`; the text
  `"Yellow Team"` works like the starred tag. `getTeam` given a player number gives that player's team [R, 1.004];
  given a path string, a group or 0 it reads `Neutral` (use the id). A new Herc is `Yellow Team` before any `setTeam`,
  a new StaticShape `False`; `setTeam` on a SimGroup does nothing [R, 1.003r and 1.000]. There are four team bits,
  1, 2, 4 and 8: for 0, 3 and 16 to 256 `getTeamNameFromTeamId()` returns `False`, and `setTeam()` with that makes the
  object neutral [R, 1.004 and 1.000].
  **Deathmatch has no teams**: `DMstdLib.cs` sets every player's vehicle to Red [S], and that is not a team; everyone fights
  everyone. Deathmatch is always the red team for the players: `DMstdLib.cs`'s `vehicle::onAdd()` returns for a vehicle with no player (`if(%player == 0)  // that's the server`) before its `setTeam(%this, *IDSTR_TEAM_RED);` [S], so a script's AI keeps the team the script gives it, `Yellow Team` if none. The community's deathmatch maps give theirs another colour: Purple in Gen. Raven's `DM_Death_From_Above.cs` and Orogogus's `HercRace.cs`, Yellow in dolf kooz's `santagoad.cs` [C]; of the 174 scripts of the corpus that make a vehicle, 164 call `setTeam()`. Red attacks Red and every other colour (`starsiege-ai-pilots`). Purple is not friendly to itself there either: four Purple AI on a deathmatch map attacked each other [R, retail 1.000, a player joined], with their Pilot fields
zeroed (but skill, accuracy, aggressiveness) and no sensor too; a script that orders the target each round kept them
on the player except while it had none to give [R, retail 1.000] (`starsiege-ai-pilots`, section 5); one colour is kept together only with `$server::TeamPlay` true, set in the server config (`starsiege-ai-pilots`, section 5). Blue has not been run.
- **A player and the vehicle are two objects**: "You cannot ever call commands that only work on a vehicle (ie. Ecm on/off) on the player itself. The player joining a server and the player spawning their vehicle are different things thay occur at different times"; "It could post whatever it wants to the player, it will never work. The plauer is a seperate object that operates as the pilot of a vehicle object. The post commands for special components or radar passive/active toggles can only occur when posted to an extant vehicle". So `postAction(vehicle, IDACTION_..., value)`
  (cloak `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`, `IDACTION_THERMAL_DIFFUSER_TOGGLE`, radar `IDACTION_SENSOR_MODE_TOGGLE`,
  shield focus...) goes to a vehicle that exists, never to the player, and a join is not a spawn: a client script that acts
  at a join (the engine calls `InitQuickChat()` on the client after `JOIN:`) must still wait for the vehicle. On the client
  the own vehicle is `getNextObject("squad", 0)` ({GotLag?}'s GLClient.cs, SQCGen) [C], tested before use with `if(isObject(getnextobject(squad,0)))` (Starsiege Nova's `Nova_Lib.cs`, before its `postAction(getnextobject(squad,0), IDACTION_ZOOM_ADJ, -1)`; TargetInfo the same) [C]. Every client script of the corpus that finds its own vehicle uses this one form, the group written bare (`Squad`) or quoted (`"squad"`): 20 files in ten packs (GLClient.cs, SQCGen, the quickchat.cs of RavensQchats and SentsQchats, RearView.cs, TargetInfo.cs, TargetInfoGL.cs, VirtualHud.cs, RocksSock.cs, Starsiege Nova) [C]. Most wrap it in a helper: `function ClientVeh() { return GetNextObject("squad",0); }` (GLClient.cs), `qcx::clientVid()` (SQCGen: "credit to GotLag"), `findMyVehicle()` (RavensQchats' quickchat.cs: "Thanks to {GotLag?} for the simplified version"). The same quickchat.cs keeps the older way beside it, `oldFindMyVehicle()`: `for(%i=8000;%i<10000;%i++)` until `playermanager::vehicleidtoplayernum(%i)` equals `nameToId()` [C]. The client's target is `getTargetId(getNextObject(squad, 0))` (RocksSock.cs: "Fulgore showed me this little trick.  It returns the vehicleID of whoever I have targeted.  The other 'correct' function-call only works on the server I guess."; TargetInfo.cs, VirtualHud.cs) [C]; TargetInfoGL.cs draws only `if((!IsObject(MissionGroup)) && (IsObject(Ghostgroup)) && (IsObject(GetNextObject(Squad,0))) && ...)` [C]. The single-player scripts walk the `PLAYERSQUAD` group instead: `while(%cm = getNextObject(getObjectId("PLAYERSQUAD"),%cm))` (stock `missionStdLib.cs`, campaign `ce4.cs`) [S]. The target's name on the client: `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))!="Unknown"` (TargetInfoGL.cs), `gethudname(%close)` (RavensQchats' quickchat.cs) [C]. Its id there is the client's own, not the server's: the same vehicle was 8241 on the server and 8247 on the client, in both runs [R, 1.000 server, 1.003r client]. Another player's vehicle is found by
  looping vehicle ids through `playerManager::vehicleIdToPlayerNum()`, since `playerNumToVehicleId()` does not answer there (SQCGen 4.0, [OF]Pincushion) [C]; `getVehicleName` returns `False`
  for an object that is not a vehicle [R, 1.003r, 2026-11-21]. `postAction` needs its value: without one it prints its
  usage and does nothing [R, 1.003r client]. A client's own script drives its vehicle with it: `IDACTION_SPEED` 1, later
  `IDACTION_STOP` 1, drove and stopped a Herc (a 0 between did not stop it: below); after `IDACTION_YAW` 1,
  `IDACTION_STOP` 1 stopped the turn. **From the server's own script** (not a client's) it is not the same [R, retail 1.000 server, nobody joined, Herc 33 made by `newObject`, with AI pilot 64 and with no pilot]: `postAction(%v, IDACTION_SPEED, 1)` returned `True` and the server ended itself (0xC0000005) about 2 s after its start; so did `IDACTION_STOP` 1 posted alone; `IDACTION_FIRE` 1 did not end it, but no Herc moved and the Herc held 100 m in front was never hit (no `vehicle::onAttacked`). Not run: with a player joined (the AI started), on a player's vehicle, on 1.004. No corpus script posts `IDACTION_SPEED` or `IDACTION_STOP` from a server. Shield actions servers do post, to their AI, which do not use a shield modulator or capacitor by themselves: Drake's `duelStdLib.cs` `smodFocus(%newAI)` (`IDACTION_SHIELD_FOCUS_ADJ` 1 six times 0.1 s apart, then `IDACTION_SHIELD_TRACK` 1), a fragment of an AI server's loop in `dm_avalanche.cs` (mkhcybrids: `IDACTION_USE_SHIELD_CAPACITOR`, `IDACTION_SHIELD_FOCUS_SET`, `IDACTION_SHIELD_TRACK`, once a second) [C]; SMOD and SCAP were the competitive meta, and a loop that posted them kept AI at a high level; for an AI one `IDACTION_SHIELD_TRACK` post aims the focus at the target once and does not follow it, so the loop posts it again at each pass; Rock's Four Horsemen (lost) did it first over a linked list of its AI, limited to very few, and a `for` over slot arrays ran about ten times as fast (`AI_PILOTS.md`, the rules to know first). A posted `IDACTION_YAW` 0 is not a release: each posted `IDACTION_YAW` value sets the turn's direction, whatever was posted before: 1 and 0 turn left (rising heading, the left arrow's way), -1 turns right; a 0 posted with nothing before it turned the vehicle left; only `IDACTION_STOP` 1 stopped a turn, and every stop held the heading; the rate was about 1.05 rad/s whatever the value [R, lab FireMinusOne, the turn in other orders: 0, -1, -1 then 0, -1 then 1, 1 then 0, 1 then -1 then 0, two runs each and two controls, 1.000 server, 1.003r client]. `IDACTION_REVERSE_THROTTLE` inverts the throttle: full forward becomes full reverse; the key maps bind it with no value (stock `keyMaps\_defKeyboard.cs:21`, `bindaction( keyboard, make,  numpad0, TO, IDACTION_REVERSE_THROTTLE );`; `Joystick.cs`'s `button4`) [S, C]; the throttle itself is `IDACTION_SPEED`: each posted `IDACTION_SPEED` value sets the throttle, whatever came before: 1 and 0 full forward (a 0 posted alone, or after 1, drove the vehicle forward as 1 does: 0 is not a release), -1 backward (after 1 the vehicle slowed, then went back); a posted `IDACTION_REVERSE_THROTTLE` (posted with 1) after `IDACTION_SPEED` 1 drove it backward as -1 did, a second one drove it forward again, and one posted from a stop did nothing; only `IDACTION_STOP` 1 stopped it, and the vehicle then held its place to the end of the run (it rolled a few metres before it held: carried speed: a reading, not tested) [R, lab Throttle, two runs of each and a control, 1.000 server, 1.003r client]; after the -1 a full-forward Adjudicator went on forward 2.0 and 2.5 s (two runs) before it turned round, and was backing at about 11-13 m/s from 3.5-4 s after the post: a backward time counted from the -1 includes those seconds [R, same exes]. Posted values are not a key's press and release (lab MakeBreak, a 1.003r client on a 1.000 server): in two runs of the same steps, `IDACTION_YAW` 0 and -1 posted mid-turn were ignored in one and reversed the turn in the other; `IDACTION_YAW` 1 posted after `IDACTION_STOP` did nothing; `IDACTION_STOP` 1 stopped every turn; a real key's release stops a turn. `postAction(%vehicleId, IDACTION_TARGET_SELECTED, 0)` selects at once (`onTargeted` in the same tick); a following 1 gave no new event. With nothing posted between, `IDACTION_YAW` -1 posted 5 s into a posted 1 turn reversed the turn at the same rate in both runs (heading rising about 1.05 rad/s, then falling at that rate until `IDACTION_STOP` 1; the control kept rising) [R, lab FireMinusOne, the turn, two runs and two controls, 1.000 server, 1.003r client]: on a turn -1 is the other direction, as the right arrow's make (`IDACTION_YAW, "-1.0"`, stock `keyMaps\_defKeyboard.cs:26`) [S]; MakeBreak's ignored -1 does not fit the later runs above (FireMinusOne read the turn every 0.5 s to the end; MakeBreak only to the end of its sequence: a reading of the two runs, not tested). So a script ends a turn it started with `IDACTION_STOP` [R]. **A posted press is never released by a script** [R, lab 2026-11-24, a 1.003r client on a 1.000 server]: `IDACTION_FIRE` 1 fired the weapon at every reload until its ammunition was gone (one press of a Proximity 6 pack laid all six mines, 1.5 s apart, the pack's reload; an Autocannon's count kept falling at the same rate). `IDACTION_FIRE` 0 with `IDACTION_STOP` 1 0.2 s later did not end it, nor did `inputRelease()` (it returns `False`; `inputRelease(keyboard0)` prints its usage). **A posted `IDACTION_FIRE` -1 did end it** [R, lab 2026-11-24, `dm_claude_firevalue`, runs `_auto_3` and `_auto_7`, same exes]: the Autocannon's count stood at 8628 at 9, 15 and 21 s, where the control fell 8628, 8318, 7977; a second post of 0.0, 0.5, 1 or 2 fell like the control. A -1 posted at 16 s stopped it as well (8628, 8287, 8287, 8287 at 9, 15, 21, 27 s), and `IDACTION_FIRE` 1 posted 6 s after a -1 fired again at the control's rate (8628, 8628, 8256, 7915) [R, lab 2026-11-24, `dm_claude_firevalue2`, same exes]. Pictures at 8, 9, 11, 12 s around a -1 at 10 s read 8721/8690, 8628, 8628, 8628, the control 8721/8690, 8628, 8535, 8442/8473: the 8628 at 9 s is the count before the -1, not an early stop (each picture takes about 1 s to make, so pictures 1 s apart do not part events 1 s apart: a reading, not tested) [R, lab FireMinusOne (c), two runs and two controls, same exes]. A -1 posted with nothing before it fired nothing (9000 at 9, 15, 21, 27 s, as the control) [R, FireMinusOne (a), two runs and a control, same exes]. `IDACTION_FIRE` 1, then -1 0.2 s later, laid one mine of a Proximity 6 pack (5 left, two runs); 1 then 0 laid all six [R, FireMinusOne (d), two runs and a control, same exes]: one shot is 1, then -1 within the reload. -1 is a press value in stock: `keyMaps\WingmanLight.cs:29` binds `bindAction( mouse0, make, shift, button0, TO, IDACTION_FIRE, -1.0 );`, its `break` 0.0 (and the ATR2 pack's `Keyboard_Mouse.cs:29`) [S, C]; no script, comment or document of the corpus says what the shift press fires. Run [R, FireMinusOne (e), same exes, real mouse and keyboard input, two runs each]: with lines 29-30 bound after `keyboard_mouse.cs` (in play or at load), a plain left press fired nothing (9000 throughout; with no added lines it fired 124 rounds), and a shift + left press fired nothing and stopped a running posted fire (8690, 8566, 8442, 8442; the control kept falling); with lines 27-28 bound again after them, shift + left and plain left both fired 124 rounds. A reading, not tested: the line bound last to `mouse0 button0` decides what the button does, shift or not (`make, shift, button0` replaced `make, button0`). On the keyboard stock keeps the two apart: stock `keyMaps\_defKeyboard.cs:81` binds `n` to `IDACTION_NAVPOINT_NEXT`, line 82 `shift, n` to `IDACTION_NAVPOINT_PREV` [S]; for a mouse button it is open (lab ShiftMouse). `bindAction` prints `False` (no return value). A real tap of the bound fire key fired one mine. The stock key map binds a `make` (1) and a `break` (0) for its fire keys (`keyMaps\_defKeyboard.cs:63-64`: `bindaction( keyboard, make,  space, TO, IDACTION_FIRE, 1 );`, the same with `break` and 0; `Keyboard_Mouse.cs:31-32`, the left mouse button) [S]; `postAction` takes no make or break. No corpus script posts `IDACTION_FIRE`. A client records its game with `record(name)` called before the join
  (`recordings\<name>.rec`; once in the game: `you must start recording BEFORE you enter a game`); the manual's way is
  the Recordings option, a prompt at the start of each mission [R, a 1.003r client on a retail 1.000 server; the
  manual S]. Example: `examples/claude_spawn_setup.cs` 
- **A client that joins and drops in by itself** [R, 1.003r]. In the client's own copy of the game, loaded at the end
  of its `console.cs`: (1) a start-up file (run once by `schedule("exec(\"claude_autostart.cs\");", 20)`) adds the
  multiplayer folder to the search path (`$ConsoleWorld::DefaultSearchPath = $ConsoleWorld::DefaultSearchPath@";;multiplayer";`,
  the community NoCD patch's line; without it: "could not load volume ...ted.vol"), sets `$client::Name` in
  `playerPrefs.cs` and `exec`s it (no name otherwise: `JOIN: 2049 4 "" ""`), sets `$client::ConnectTo = "IP:<addr>:<port>";`
  and calls `joinServer($client::ConnectTo, "", "Join.gui");` (the menu's own call); (2) `InitQuickChat()`, called in the
  wait room, keeps its stock body and adds `schedule("claudeDrop();", 10);`, and `claudeDrop()` runs
  `GuiLoadContentCtrl("simCanvas", "play.gui"); drop();` (the pair at the end of stock `newmission.cs`). `drop()` at once,
  with no wait, gave a black screen: the map needs time to build. **It is not a player's drop:** the server makes the
  vehicle but never runs `onMissionStart`, and the keys do not work [R, 1.003r]. What works: the wait room's JOIN GAME
  button pressed by real key presses [R, 1.003r]. **`$client::autoDrop`** (the game writes `$client::autoDrop = "true";` as the first line of the client's `playerPrefs.cs`) does not drop a player in by itself: set `true` or `false` before `joinServer`, a client that never pressed JOIN GAME stayed in the wait room, no vehicle, no `onMissionStart`, as with it unset; nor did it bring a new vehicle after the player's vehicle was destroyed (`"true"`, `true` and `1` alike: the camera stayed over the wreck). With **`false`**, JOIN GAME starts the mission (`onMissionStart` runs) but the player gets no vehicle: no `vehicle::onAdd`, `playerNumToVehicleId()` empty, a still view with no HUD; Space (`IDACTION_RESPAWN`) brought none in 90 s; ctrl+O (`IDACTION_ORBIT_CAMERA`, stock `keyMaps\_gameActions.cs:19`) put an orbit camera on a vehicle in the world ("Control: Camera"), the arrow keys turned it [R, retail 1.000 server, 1.003r client]. So `false` joins a player as an onlooker (a reading, not tested further: how such a player then drops in was not found). Not run: on the host of a non-dedicated game, or with a server-side setting.
- **`remoteEval(target, Name, args…)` runs `remoteName(<sender's id>, args…)` on the target** [R, 1.003r client with a
  1.003r and a retail 1.000 server, the same lines]: the client's `remoteEval(2048, ClaudeA, "x", 7)` ran the server's
  `remoteClaudeA(2049, "x", 7)`; the server's `remoteEval(2049, ClaudeB, "y", 8)` ran the client's
  `remoteClaudeB(2048, "y", 8)`. A plain `ClaudeA` never ran; a name with `::` is kept (`remoteRI::Thing`); with no
  such function the receiver prints `remoteName: Unknown command.`; target 0 or the sender's own id prints
  `remoteEval: bad managerId.`; every call returns `True`, and the handler runs after the sender's script has returned.
  `remoteEval(target, "eval", "Fn", …)` comes back: it runs the sender's own `remoteFn` (Rock's ping, the quick chats'
  ping) [R]. Only `remote` + the word is ever looked up, however the word is written (bare, quoted, any case, in a
  variable, built with `@`); a plain function alone and engine commands (`say`, `echo`) are not reached [R, 1.003r and
  1.004]. The community's pairs work as written once each side holds its script [R].
  Nothing filters the name [E], so a `remote…` function checks who calls it, as the admin scripts do [C].
- **Values the game keeps for a client script** (each `$` name the engine writes or reads, from the stock scripts that use it) [S]: `$Client::InMapView` is true while the map view is open and `$Client::InCommandMenu` while the command menu is: stock `training2.cs`'s `checkForMapUp(%arg)` compares `$Client::InMapView == %arg` once a second (a `schedule` of itself) to wait for the trainee to open or close the map, and after ten checks with no change calls `enterMap()` (or `exitMap()`) again, which repeats the instructor's prompt and schedules the check anew (the stock way to wait for this: no event for it is known), `training4.cs`'s `checkForCommandMenu(%arg)` the same for the menu (no callback for either is used by any stock script). `$Client::DropPointName` holds the full path of the drop point the player starts at: `CC1.cs` reads it in `onSPClientInit()` (through its `init()` and `initNavPoints()`, so it is set by then), compares it with `"MissionGroup\\DropPointGroup1\\001"` (the path with backslashes, doubled inside the quotes) and lights that nav marker (`setNavMarker($nav001, true, -1);`, where `$nav001 = myGetObjectId("MissionGroup\\NavPoints\\001");`, a wrapper of `getObjectId()` that `CC1.cs`, `CA1.cs` and `CA2.cs` each define for themselves; plain `getObjectId()` does the same). `$Client::TrainingMissionStatus` is set by the training scripts (`training_fns.cs`: `"IN_PROGRESS"`, `"ALL_COMPLETED"`, `"ONE_OR_MORE_FAILED"`); no script reads it, the engine does [E]. `$muteComputer = true;` at the top of campaign `HE1.cs` and in `ca0.cs`'s start-up mutes, by its name, the computer's voice; the HUD reads it [E]. `$Gui::ServerCreated` is set by `server.cs` (and `newmission.cs`): true when `serverDelegate` was made, false when no port could be had, in which case a hosted game runs `eval($Gui::OnErrScreen);` and sends the error message `110004` to the canvas, a dedicated one echoes "Could not obtain port number". `$Gui::ResumeNoFade = true;`, set by a client script, skips the fade from black once: at the next return to play from the wait room (Esc, YES, then JOIN GAME) the view was at full brightness at once, where a rejoin otherwise fades in over about 3 s, HUD included; the game then reads it back `False`, and the rejoin after that faded again. Opening the map view sets it `True` by itself; closing it with Esc showed no fade and read `False` after. The EXIT CONFIRMATION box answered NO, the F9 and F11 screens: no fade when they closed [R, 1.000 server, 1.003r client]. No script of the corpus names it. The game writes the `$Client::` values into `playerPrefs.cs` with the rest (`$Client::InMapView = "False";`).
- **The frame hook and the game's counters.** The client calls the script function `Game::EndFrame()` at the end of every frame. Stock `show.cs` (run by `console.cs`) defines it three times, each inside another function, so that calling that function changes what is done every frame ("// redefine end frame script"): `show()` holds an empty one, and `show.cs` calls `show();` at once; `showFPS()` one that runs `echo($ConsoleWorld::FrameRate);`; `showGfxSW()` one that echoes the frame rate with `$GFXMetrics::EmittedPolys`, `$GFXMetrics::RenderedPolys` and `$GFXMetrics::textureSpaceUsed` [S]. PlagueDog's RearView Camera uses it the same way: while its rear-view window is on the play screen, its `game::endframe()` puts the `easycamera` over the player's vehicle at every frame (`SetPosition(easycamera, GetPosition($Client_Vehicle, X), GetPosition($Client_Vehicle, Y), GetPosition($Client_Vehicle, Z)+$RVHeight, ...);`), and when the window goes it defines the hook empty again, `function game::endframe(){}` [C]. A test client's own `Game::EndFrame()` ran for the 90 s of each run on a joined client and printed a line each second [R, retail 1.000 and 1.003r clients]. It is called once per frame drawn, on every screen: at the main menu (about 1,460 calls a second), in the wait room (about 1,100), in play (about 12.5, the frame rate there) and in the map view (about 1,440) [R, retail 1.000 client, lab ClientFrameHook (a)]; a dedicated server with nobody joined calls it too, at a steady 21.6 a second, whatever the `$ConsoleWorld::FrameRate` it reads (37k-61k fps) [R, retail 1.000 server, lab ClientFrameHook (b)]. `echo()` in it prints only to the console. It runs at every frame, so keep it short, and define it empty when its job is done. `$ConsoleWorld::FrameRate` holds text with its unit (`12.36 fps`), `$ConsoleWorld::msecsPerFrame` the time of a frame in milliseconds (`80.87`) [R, retail 1.000 client]. The polygon counters are the names in Dynamix's aliases in stock `loadshow.cs`, all commented out (`//alias( showTerrain, show, S:'$GridMetrics::VisibleSquares', V:'$GridMetrics::TransformedVertices', P:'$GridMetrics::RenderedPolys' );`; `console.cs` has `//exec ("loadShow.cs" );`) [S]. They are empty until a script sets `$Console::updateMetrics = true;`: with it `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` held the terrain squares and terrain polygons of a frame (21554 and 12016 on a flat map with 2.7 km of ground ahead, 7934 and 4302 zoomed in), `$GridMetrics::TransformedVertices` 0, `$GFXMetrics::EmittedPolys` 0 in most lines and 83 to 91 in the rest; the frame rate with the switch on was the same as without [R, retail 1.000 client, OpenGL]. Set back to `false`, the counters stop being written: the `$GridMetrics::` values kept their last values (they did not read empty), the `$GFXMetrics::EmittedPolys` read 0 [R, retail 1.000 client, lab ClientFrameHook (c); one run, nothing moving]. The same counts on the 1.003r client [R]. On a 1.003r client `$ITRMetrics::NumRenderedInteriors` and `$GFXMetrics::RenderedPolys` read empty, the switch not set [R]. What a client's frame rate follows: the "Sensorable" paragraph above. **`$ConsoleWorld::Eval`**: stock `console.cs` runs `show.cs` (line 68) and then defines `showGfxSW()` again (line 194), so the `showGfxSW()` in effect is not `show.cs`'s frame hook but `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::EmittedPolys, ...);";`, script text in a variable (the same line in the October 1998 beta; the mission editor's "showGfx Software" entry calls it, `winmissioneditor.cs`) [S]. On a joined client in play the engine ran none of it: neither a test `echo()` put in the variable by script nor the text `showGfxSW()` sets printed a line in 10 s each, at about 11 fps [R, retail 1.000 client, one run; not run: with the console open, on a hosting client]. A script that wants a line every frame uses `Game::EndFrame()`.
- **The display device** (`isGfxDriver(simCanvas, Glide)`, `setFullscreenDevice(simCanvas, Glide)`, `isFullscreenMode(simCanvas)`): the display devices are named `Software`, `Glide` and `OpenGL`, the values `$pref::GWC::SIM_FS_DEVICE` takes. `isGfxDriver()` says whether the canvas has a device of that name, not which one is drawing: Starsiege Nova lists its "Detected Graphic Renderers" with it and picks the device to set (`if(isGfxDriver(simcanvas,OpenGL)) { $pref::GWC::SIM_FS_DEVICE = "OpenGL"; setFullscreenDevice( simCanvas, OpenGL ); } else if(isGfxDriver(simcanvas,Glide)) ...`, `Nova_start.cs`) [C]; on a client drawing with OpenGL, a Glide wrapper's `glide2x.dll` in the game folder, it read `True` for all three names [R, retail 1.000 client]. `setFullscreenDevice()` sets the device: stock `console.cs` calls `setFullscreenDevice( simCanvas, Glide );` where it starts up the GUI, at every start that is not a command-line server [S]. The pref alone, set by a script at the main menu before a join, left the game drawing with the device it had (the `defaultPrefs.cs` row) [R, retail 1.000 client]. `isFullscreenMode(simCanvas)` read `TRUE` in play, the game shown in a window by the DxWnd wrapper [R, the same run]
- **A joined client has no `MissionGroup`**: on a client joined to a server, `getObjectId("MissionGroup\\world\\terrain")` froze the client, twice: no result, no later frame, and the server dropped the player after its timeout; `isObject("MissionGroup")` had read `False` 3 s before [R, retail 1.000 client and server]. A client script tests `isObject(MissionGroup)` before it names a path under it: a path that is not there hangs the client, which is why the community's scripts test with `isObject()` first. Not run case by case (other paths, other commands).
- **The client's drop hook** [client log 2026-11-21]: joining and dropping in are separate. At a join the client
  runs `joinServer`/`connect`, then in the wait room `clientCursorOn()`, `playerPrefs.cs`, `InitQuickChat()` and
  `setHudTimer(...)` (these run at the JOIN, before any vehicle, as seen with a player waiting in the wait room [R]); at the drop (the button that also starts the server's `onMissionStart` on the first drop)
  `Building map`, `clientCursorOff()`, then the engine calls `onCinematicStart()` on the client ("Unknown command" when undefined: a joined
  client has no missionStdLib.cs). A client script that defines `onCinematicStart()` runs at every drop, when the vehicle
  exists, and again each time the map view closes [R, 1.003r]; at a mission change with the client still joined it is not called: the client enters the vehicle bay (`loadPlayerPref()` runs again), and `onCinematicStart()` comes once at its next drop [R, retail 1.000 server, 1.003r client, lab CinematicHook]: make such a hook one-shot; in a game hosted from that client, missionStdLib.cs's empty one replaces it at each mission load. Dynamix's comment on that empty one: "called immediately after the player enters the sim. This call is valid only for cinematics. Do not use for multiplayer or single player" [S, `missionStdLib.cs`]; so the makers meant the callback for cinematics; the drop hook above rests on what the runs showed. One community multiplayer map defines it, for a cinematic, run once behind a `$cinStart` flag (`MartianNight.cs`) [C].

## 4. Callbacks the engine calls

The engine looks each handler up by name. For a vehicle, structure, turret or trigger it tries,
in order, `<objectName>::<kind>::<event>`, then `<scriptClass>::<kind>::<event>` (the script-class
text set on the object in the mission editor), then the plain `<kind>::<event>`, and calls **only
the first one that exists**. A specific handler therefore replaces the general one for that
object; call the general function yourself if both should run [E; the class form, `pinball::structure::onScan`, also in the M.I.B. tutorial, C]. The name form
works for a script-made vehicle by the name given in `newObject("ScCtl", Herc, 33)`: `ScCtl::vehicle::onDestroyed`
ran for it, and three vehicles made with one name all got that name's handlers (`onAdd` ran inside `newObject`,
before the script's next line) [R, 1.004, 1.000 and 1.003r]. **The handlers are fixed when the vehicle is made,** from
the name it has then and its class: a handler of its name defined after it was made was not used (the plain one ran),
and after `renameObject()` the old name's handler still ran, on 1.000 also in the next mission [R, the same three].
So define a name's handlers before the vehicles are made, at the top of a file (the checker warns on a vehicle handler
defined inside a function, an `if` body or `eval`/`schedule` text, and on `renameObject()` to a name that has
handlers). (The engine resolves them again when a mission starts [E]; not run.) No script command gives a vehicle a script class: `%v.class = ...` is a syntax error (`class` is
reserved), `dataStore(%v, "class", ...)` and an array did nothing [R, the same three]. No command of the index is named
for reading a class either [E, the names only]: a script knows it by the handler that ran (`cybrid::vehicle::onDestroyed()`
runs only for that class) and tells such vehicles apart by their group (`if (getGroup(%this) == $delta)`, stock `HE1.cs`)
[S]. A class set in the `.mis` works,
and every copy a script makes of a classed vehicle carries it, with its handlers: `<class>::vehicle::onAdd` and
`onDestroyed` ran for Hercs given a class in the `.mis` (stock HA1's `patrolA` Hercs copied unchanged among them),
for their `storeObject()`/`loadObject()` copies, for their `cloneVehicle()` clones (a clone has no name:
`getObjectName` reads `False`) and for a clone of a wreck [R, the same three]. A name given to a copy does not pick a
handler: a `loadObject(NewName, ...)` copy and a clone renamed by `renameObject()` got the class's handler, not the
new name's; on a vehicle that has both, the name's handler wins over the class's [R, 1.004 and 1.000].
`damageObject()` called no `onAttacked` handler of any form [R, the same three]. Proximity mines laid by a vehicle went off
when another vehicle walked into them, each hit a `vehicle::onAttacked` naming the vehicle that laid them as attacker
(90 calls from one press of six linked mine packs; none in the control run with no fire) [R, 1.000]. One press of one Proximity 6 pack: 33 calls on a vehicle walking over the mines; a layer driving forward set off its own mines (41-46 calls naming itself as attacker and attacked), since mines are laid in front of the vehicle [R, 1.000]. One mine took 217 armor (10000 to 9783) from a held Olympian, the pack 4940 [R, 1.000]. The `.mis` mine is not one: the stock `LandMine` (`registerObjects.cs`: `hMarsMine`, a StaticShape, `hMarsMine.dts`; 16 in retail `ha6.mis`) did nothing to an Olympian placed on its coordinate nor to a tank (Dreadlock) placed on it, and one placed 20 m up stayed there [R, 1.000]; stock `ha6.cs` only plays `mine_field_det.wav` when the player is within 200 m of its `mineMarker` [S]. Copied onto a Temperate map, the test client froze at the drop in 4 runs of 4 until the `.mis` also loaded `Mars.Sim.vol` in its `Volumes` [R, a 1.003r client on a 1.000 server]. **A trigger made by script** (`newObject("Pad", SimTrigger)`, then `addToSet` and `setPosition`) works, but
the engine called only the plain `trigger::onAdd`, `onEnter`, `onContact`, `onLeave` for it, never `Pad::trigger::`
(`getObjectName` read `False` in its `onAdd`, which runs inside `newObject`), and it caught a Herc 5 m from its place,
not 20 m [R, 1.004 and 1.000]. The Circular Logic mines are handled so, in the plain `trigger::onEnter`, by
`getObjectName(%trigger) == "mine"` [C]. A `storeObject()`/`loadObject()` copy of a trigger placed in the `.mis`
works as the original does: the engine called its class's handlers (`YellowHeal::trigger::`), never those of the name
`loadObject` gave it, and it has the original's size (caught at 20 m, not at 50 m) [R, 1.004 and 1.000]; SS_Mega_Arena
makes its heal pads so, from templates kept in `MissionGroup/StoredObjects` of its `.mis`, handled by class [C]. A
`.mis` trigger moved by `setPosition` caught at its new place [R, the same two]. Not run: `renameObject()` on a
trigger, a script trigger's size between 5 and 20 m.
A `.mis` trigger's size is set in its properties in the mission editor (F2), "a normal heal pad trigger" `40 40 40`, with "Is Sphere" unticked (Com. Sentinal, M.I.B. Scripting Tutorial, chapter 1) [C]. With "Is Sphere" set, the trigger is a sphere whose radius is the box's smallest length, so a `-20..20` box (40 long) catches at 40 m, twice as far as the box would; the contact rate is the time between `onContact` calls, 0.25 s in the stock pads [E, retail 1.000, with the 170 trigger records of the retail install's `.mis` files read; not run]. A trigger a vehicle drives through is the community's lap counter: the NASHERC race maps (Com. Sentinal's `NASHERCstdLib.cs`, 171 maps) place `.mis` triggers with script classes `finishline`, `checkpoint1`, `checkpoint2`, `pitroad`, `exitpitroad` across the track and count laps in `finishline::trigger::onEnter(%trigger, %vehicleId)`; their instructions give where each goes ("at the start/finish line", "1/3 of the way around the track"), not its size [C]. A fast vehicle does not miss a thin trigger: a player's Predator at about 32 m/s called `onEnter` (and `onLeave`) on 10 passes of 10 through a box trigger 4 m deep and 10 of 10 through one 1 m deep (40 m wide, 20 m high, contact rate 0.25); `onEnter` came with the vehicle's centre still 1-5 m short of the box and `onLeave` with it 11-15 m past, so the vehicle's own size is tested against the box, not its centre point (a reading) [R, retail 1.000 server and client, lab TriggerSpeed]. Not run: a flyer, a sphere trigger, a smaller vehicle, a gate under 1 m.
**Where the editor's class field is kept** [S, the stock `.mis` files read with a decoder of their records; the
lookup order E]. The mission editor shows each object's name first and its class ("Script Class:") second, and the
class is saved in the `.mis` for every kind of object. For structures, triggers and turrets it is plain text in the
record: WAR_Martian_Standoff's generators carry `redGen1` ... `yellowHQ`, the classes of its
`redGen1::structure::onDestroyed` and the rest; DM_Bloody_Brunch's heal pad carries `ZenHeal`. A vehicle's record
(Herc, Tank, Flyer) is stored compressed, so its class cannot be found by searching the file as text; read with the
decoder, 1,452 of the 3,044 vehicle records in 778 `.mis` files hold a class, 144 different ones:
HA1's vehicles carry `convoy`, `patrolA`, `patrolB`, `rebel` and `flyer` (its `convoy::vehicle::onDestroyed` and the
rest), HB1's `impPatrol1` ... `impPatrol5`, CC1's `human` and `transport`. **A group's name is not a handler prefix:**
the engine tries the object's name, then its class, then the plain handler, and never looks at the groups above the
object [E]. Handlers such as `HB1.cs` `impPatrol1::vehicle::onMessage` (for the Hercs `imp1`-`imp3` in
`MissionGroup/impPatrol1`) and `CC1.cs` `human::vehicle::onAttacked` (for Hercs in `MissionGroup/vehicles/HUMAN/...`)
work because Dynamix gave those vehicles a class with the same word as their group. Putting a vehicle in a group with
`addToSet` gives it no handler of the group's name, at any depth: Hercs in a group in MissionGroup, in a group inside
it (with and without a handler of its own group) and moved on to MissionGroup all got the plain handler, while one
whose own name had a handler got that one [R, 1.004, 1.000 and 1.003r]. The 13 vehicle events looked up this
way: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`, `onArrived`, `onScan`, `onSpot`, `onNewLeader`,
`onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E].

Names and arguments: the exe's callback tables [E] and the stock libraries' definitions [S]; a row's own tag says more.

| Callback | Arguments | When |
|---|---|---|
| `onMissionStart()` | — | "called when the first player enters the sim (from the wait room)" (stock `missionStdLib.cs` comment [S]); not when the server starts |
| `onMissionEnd()` | — | mission ends |
| `onSPClientInit()` | — | single-player mission is ready; stock missions set up actors here |
| `onMissionPreLoad()`, `onMissionLoad()` | — | called by the script function `loadMission()` in `stdlib.cs`, in that order: `onMissionPreLoad()` right after the `.mis` objects are loaded, `onMissionLoad()` last, "just after the mission has loaded, before any players are added" [S] |
| `setDefaultMissionOptions()`, `setDefaultMissionItems()` | — | called by the Create Game screen when a map is picked [R, 1.004] |
| `player::onAdd(%player)` / `player::onRemove(%player)` | player number | player joins / leaves. Inside `player::onRemove` the leaving player is still counted and its data still readable; a player who left and joined again, alone on the server, got the same number (2049) with nothing stored under it from before [R, 1.003r] |
| `vehicle::onAdd(%veh)` | vehicle id | a vehicle (player or AI) enters the world; for a script-made one it runs inside `newObject` / `loadObject`, before that call returns [R, 1.004; 1.003r and 1.000]; for one placed in the `.mis` it runs during the `.mis` load, before `onMissionLoad` [R, 1.003r and 1.000]. It runs for every vehicle added, as its name says: each drop-in, the first and every one after a death, adds a new vehicle (the M.I.B. Scripting Tutorial puts its "when they spawned" code in it) [C]. |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | ids | `%destroyer` is not always a vehicle. Dynamix says so in `DMstdLib.cs`: "this is weird but %destroyer isn't necessarily a vehicle" [S]. It is the vehicle's last attacker. A script kill keeps it: an AI Herc hit another once and held fire, and 10 s later `damageObject(%v, 100000)` or `healObject(%v, -50000)` on the one hit gave the hitter as `%destroyer`, with player number 0 and stock's death message crediting it ("... composts ...") [R, 1.000 server, two runs of each command]; the same with a player as the hitter: one Autocannon round from the player's Herc on a Herc that held fire, then `damageObject(%v, 100000)` 7 s later, gave the player's vehicle as `%destroyer`, `vehicleIdToPlayerNum(%destroyer)` the player's number, stock's kill message crediting the player and the console line `KILL: 2049 2048`; with nothing fired the destroyed Herc was its own `%destroyer`, "... died.", no `KILL:` line [R, 1.000 server, 1.003r client; `healObject` with a player hitter not run]; a vehicle that nothing had hit is its own `%destroyer` (below). Ramming a structure was used by players to deny an attacker the kill. A ram does not destroy the rammer by itself: each ram into a building takes a share of what is left of every part, so 20 rams took a part from 16% to 5% [R, 1.000]. It makes the rammer his own last attacker: each ram calls `vehicle::onAttacked` three times with the rammer's own vehicle as attacker (no `structure::onAttacked`); a player an AI had hit five times rammed a building and then left the server, and `vehicle::onDestroyed()` had the rammer as his own `%destroyer`, the console printed `KILL: 2049 2049` and stock's message read "<name> died.", where without the ram the AI was `%destroyer` and its kill message was printed [R, retail 1.000 server, 1.003r client, two runs each]. So the kill is denied by a ram and then a leave, or backing into the lobby by Esc and entering the vehicle bay (that form not run). In the callback that shows as the vehicle's own id: a Herc that nothing had hit, destroyed by `damageObject(%v, 100000)` or by `healObject(%v, -50000)`, was its own `%destroyer` (`isObject(%destroyer)` True, `playerManager::vehicleIdToPlayerNum(%destroyer)` 0, stock's message "Olympian died."), and the engine called `vehicle::onDestroyed()` inside the command, before the script's next line [R, 1.000 server, nobody joined]. So "nobody's kill" is tested as `%destroyer == %destroyed`, the test stock `DMstdLib.cs` makes before `antiTeamKill()` [S]. To credit a player, do what stock does: `%player = playerManager::vehicleIdToPlayerNum(%destroyer); if (%player != 0)` (`CTFstdLib.cs`, `WAR_Martian_Standoff.cs`) [S]; it is 0 for anything but a player's vehicle, an AI Herc and a turret included (section 3, the `playerManager::` commands) [R, 1.004 and 1.000], so no separate test that `%destroyer` is a vehicle is needed. A script that rewards the destroyer heals or reloads `%destroyer` with no test of what it is: `DUELS.cs` (by {KOD}~Darkstar~HC) runs `reloadObject(%destroyer,10000);` and, once the destroyed vehicle is a player's, `healObject(%destroyer,50000);`; :e: Drake's `duelStdLib.cs` heals and reloads it after its own mark, `if(%destroyer.isAI)` [C]; stock `DM_Terran_Conquest.cs` gives `healObject(%destroyer, -10000)` in `Buddha::structure::onAttacked()` [S]. The one case to keep out is the own id (`%destroyer != %destroyed`), so a vehicle that nobody destroyed earns nothing. In the own-id case it gives the destroyed player himself, so test `%destroyed != %destroyer` first, as `Starsiege_Football.cs` does ("If this player didn't kill themselves...") [S]; stock WAR's team test (`getTeam(%destroyer) != getTeam(%this)`) keeps it out there. (Stock still calls `resetLastHitBy(v)` first in `antiTeamKill()`, which then kicks the player or uses `damageObject()`: "since whatever we do will kill the offender, avoid recursion" [S].) In one run a script destroyed three Hercs, two with `damageObject(v, 100000)` and one with `healObject(v, -50000)`, and the console printed one `KILL: <player> 2048`, for the player who had last damaged that Herc; which of the two commands left him the kill was not noted [R, 1.003r]; both keep the last attacker (above) [R, 1.000]. There is none either when a player changes Hercs without having been damaged by another vehicle: the old vehicle's `onDestroyed` has no destroyer. When a player whom nothing had hit leaves, `player::onRemove` runs first, then `vehicle::onDestroyed` with the vehicle as its own destroyer [R, 1.003r and 1.000]; one an AI had hit gave that AI as `%destroyer` at the leave, unless he had rammed a building after the hits (the ram runs above) [R, retail 1.000 server, 1.003r client]; Dynamix's DrAwkward on the tJY forum (1999), asked whether a player quitting counts as being killed: "yes quiting is a death" [C]. `getTeam(%destroyed)` still gives the wreck's team (stock `CTFstdLib.cs`) [S] |
| `vehicle::onAttacked(%attacked, %attacker)` | ids | each projectile that hits is one call [R, 1.003r]; physical contact is logged too (section 6); it runs before the hit's damage lands, the destroying hit too (its `onAttacked`, then `vehicle::onDestroyed()`, in one tick) [R, retail 1.000 server, lab HealOnHit]; a heal here is how scripts keep a vehicle alive (section 8) |
| `vehicle::onScan(%scanned, %scanner, %string)` | ids | scan completes |
| `vehicle::onTargeted(%targeted, %targeter)` | ids | a vehicle is targeted: it shows an AI pilot's awareness of another vehicle, even when it does not attack; seen when an AI targeted a player's vehicle [R, 1.003r]. An `Attack` order to an AI with no earlier order sets the target without calling it: an AI on its ordered target for 57 s, 80 hits, no call, while `getTargetId()` read the target in the order's tick; a target the AI then took by itself, or took back after `order(%v, Attack, 0)`, called it [R, 1.000 server]. A guard (on a `Guard` order) that took its target back by itself 0.8 s after `order(%v, Attack, 0)` called it for that target [R, 1.000 server, 1.003r client, one run; lab AttackZero2]. Given to an AI standing on a `Guard` order, the `Attack` order called it for its target inside the `order()` call, 4 runs of 4 [R, 1.000 server, 1.003r client] |
| `vehicle::onSpot(%spotter, %target)` | ids | the artillery spotter's event: the three stock definitions hand `%target` to the campaign's guns [S]; not a general "AI saw something" |
| `vehicle::onArrived(%veh, %where)` | ids | a vehicle reaches a guard point / path marker (every vehicle, a player's too: stock `HA5.cs` tests `%who == $playerId`): once per arrival; `%where` is the point reached (a drop point of a patrolled group), sometimes the vehicle itself [R]. After `Guard` to three numbers it is called at the arrival too (a Herc: once, as for a marker), but `%where` is no object: for a Herc one number that `isObject()` reads False, for a flyer a run of unrelated existing objects (ids 1-38, 8192 up, the player), about 0.3 s apart [R, retail 1.000 server, lab GuardZ]: test the vehicle (`%who`) there, not `%where`. A path is patrolled in a loop, with no end event: scripts test `%where` against the last marker's id and give a new order there [S, C]: section 8, "Acting at a path's end" |
| `vehicle::onNewLeader(%veh)` | id | group leader changed; also inside `order(v, MakeLeader, true)` [R] |
| `vehicle::onDisabled(%veh)`, `vehicle::onEnabled`, `vehicle::onNewTarget` | id | |
| `vehicle::onMessage(%veh, %message, %_1, … %_9)` | id, text, ids | `TargetDestroyed`, `ArtilleryHit`, `ArtilleryMissed`, `ArtilleryFired`, `ArtilleryInRange`, `ArtilleryOutOfRange`, `ArtilleryOutOfAmmo`. `%_1` is the target the message is about: Dynamix's Nov 1998 beta `HA4.cs` echoes it for `ArtilleryMissed`, `ArtilleryOutOfRange` and `ArtilleryFired` (whose `%_2` is the shell's id) [S, beta]; Gen. Raven's C&D maps and `Harvest_StdLib.cs` read the destroyed turret from it for `TargetDestroyed` [C]. `TargetDestroyed` comes to every vehicle whose target was destroyed, whoever destroyed it (Orogogus, tJY forum, 2000) [C], the player's vehicle too (stock `CB1.cs` has Nexus answer it for `$missionObject.playerId`) [S]. "None from turrets or drones. Turrets report turretOwner if such exists" (`SS function.doc`, author not named) [C]. `ArtilleryFired` is in the beta and Dolf Kooz's `moonpatrol.cs`, in no retail stock script. Runs: `TargetDestroyed` came once, to the AI whose target it was in that tick (`%_1` the destroyed vehicle), after a script's `healObject(%t, -50000)` too; none at a `deleteObject()` of the target or at its player's leave, and none when the target was a structure (an AI ordered onto a generator destroyed it and got no message; `OVStdLib.cs` 3.5 retargets from `target::structure::onDestroyed`) [R, retail 1.000, lab AttackUntargetable, one run; C]; two Nikes sent `ArtilleryInRange`, `ArtilleryFired` per round, `ArtilleryHit` per hit and `ArtilleryOutOfAmmo` (`%_1` empty) [R, retail 1.000, lab OnMessageLog] (the skill's `handlers.md`) |
| `structure::onAttacked(%this, %attacker)`, `onDestroyed(%this, %destroyer)`, `onScan(%scanned, %scanner, %string)`, `onAdd`, `onDisabled`, `onEnabled` | ids | static shapes; `.mis` StaticShapes (`xzen_dark.dts` generators) destroyed by `damageObject()`, one in one run and 30 in another, called neither `onAttacked` nor `onDestroyed` [R, retail 1.000; not run: by weapon fire] |
| `turret::onAttacked`, `onDestroyed`, `onAdd`, `onDisabled`, `onEnabled` | ids | |
| `trigger::onEnter(%trigger, %obj)`, `onContact`, `onLeave`, also `onAdd`, `onEnabled`, `onDisabled` | ids | `%obj` is the object inside, for a vehicle its vehicle id (stock `reload::trigger::onContact` passes it to `isShutdown` and `reloadObject`) [S]; `onContact` repeats while the object stays inside |
| `<path>::camera::waypointN(%this)` | — | a camera path reaches waypoint N (cinematics) |

There are no other `vehicle::` / `structure::` / `turret::` / `trigger::` events; a handler with
any other name (`vehicle::onKilled`, `vehicle::onDestoyed`) is never called [E].

## 5. Core commands

Signatures use the engine's own usage text where it has one [E]. `[x]` is optional. In the tables of this section a row
with no tag of its own rests on that usage text and the exe's handlers [E].

**Talking to players**

| Command | Notes |
|---|---|
| `say(to, channel, text [, wav…])` | `to`: `0` or `"Everybody"` = all; a player number; an unstarred team tag (`IDSTR_TEAM_RED`); or, when a player's own client runs it (quick chat), `"Team"`, `"Target"`, `"TargetTeam"`. What other text does (SQCGen 3.1's `"MyTeam"`, `"MyTarget"`) is not yet run (lab SayWho); a client reaches one player with that player's number, itself with its own (SQCGen 4.0, `quickchat.cs` `qcx::say()`, `qcx::sayself()`) [C]. `channel` is a number: stock missions give each speaker its own (often the speaker's object id) so that `killChannel` can silence it [S]. For a plain announcement scripts pass 0, as stock `DMstdLib.cs`'s death message does (`say( 0, 0, %message);`): by far the commonest value in the corpus; the stock WAR maps pass one fixed number (1234) [S, C]. Extra `.wav` names: one is picked at random. Text can be a starred tag (`*IDMULT_…`). The chat flood guard is the sender's own client [E, a reading of retail 1.000; no run yet]: each chat typed, or sent by a chat hot key, is checked against `$chat::numConsecutiveAllowed` (default 5), `$chat::consecutiveThreshold` (default 5 s) and `$chat::mutePenalty` (default 15 s): when that many chats fell within the threshold, the client mutes itself for the penalty and shows `IDSTR_MUTE_CHAT_FLOODING`; nothing is sent. No stock script sets the three; a script's `say()` does not pass through the guard. What a server does with chat that arrives fast was not read. `channel` is a number [S, C]: Dynamix's missions give each speaker one (`actorTalks(%id, %tag, %wav)` is `say(0, %id, *(%tag), %wav);`, and `killChannel(%id)` runs when that actor dies; cinematic narration is on 2); stock multiplayer scripts pass 0 (29 calls) or 1234 (28, the WAR maps' building messages); OVStdLib 3.51 (dun_Starscaper, 2004) moved every `say(..., 0, ...)` to a channel of its own (10, 11, 12; ambient sounds 100-200) "to prevent interference". What the engine does with two lines on one channel is not read and was not run. |
| `messageBox(player, text)` | `0` = everyone. The box stays until the player closes it, so it is read; a long text is cut off (Dolf Kooz, tJY forum, 2000: "it can only hold so much text"; G0liath, Clancore forum, 2004: "Messagebox is cutting it off") [C]. A longer text goes out as several boxes in a row: they wait at the client until clicked through, the first sent on top (dun_Starscaper and Wetsun, the same Clancore thread) [C]; six `messageBox()` calls in one function, in the same second, all showed, one at a time, in the order sent: each Enter closed the front box and showed the next [R, 1.000 server, 1.003r client]; Raven [M.I.B.]'s quick chat (2003) gives its help as 17 `localMessageBox()` calls one after another in one function, each numbered `(1/17)` ...; a `messageBox` of 254 characters or fewer was drawn whole in every run (245 or fewer in every run, 246 to 254 in three runs of one mission each); at 255 or more each run drew every long box the same way: all as their first 255 characters, or all as only a short beginning, 4 to 21 characters, centred, the same for every long box of that run (255 failed in a run where 254 was whole); neither the box before it, nor the length past 255, nor `strAlign()`, a copy by concatenation, a `say()` in the same function, the player's vehicle or the moment of the picture decided which; so a box is kept to 254 characters or fewer, each `\n` and tag counted [R, 1.000 server, 1.003r client]; the box keeps its size and wraps the text by width, about 53 characters a line, mid-word (100 characters on 2 lines, 255 on 6) [R, 1.000 server, 1.003r client]; `say()` drew the same 300 and 500 characters whole, as several chat lines [R, 1.000 server, 1.003r client]; a `\n` in the text starts a new line in the box: Dynamix's own boxes use it (`messageBox(%curPlayerNum, strcat("GAME OVER! \n", %Team, " won the game!"));`, `CTF_Stab_n_Grab.cs`, the Players Council beta of Oct 1998; `"You've committed too many fouls!\nWelcome to The Penalty Box!"`, `Starsiege_Football.cs`) [S, pre-release], and the community's `\n\n` for a blank line (`messagebox(0,"GAME OVER\n\n" @getName(%playerNum)@" won the Game!");`, `SwarmStdLib.cs`; Ghost's Haunts campaign, `aa3.cs`) [C]; two community scripts start a box with a font tag (`"<F5> SYSTEM WARNING: ..."`, CybriTron's `AI_CybriTron_Earth_Arena_systems.cs`; `"<F2>Oh dear! ..."`, `TDM_Bombardment.cs`) [C]; each `\n` started a new line and counted as one character toward the 255; `\n\n` left a blank line and the box did not grow (at 260 characters the seventh line lay under the OK button); a `<F2>` at the start was drawn as the text `<F2>`, not as a font, counted with the rest, and the box then wrapped at its own width [R, 1.000 server, 1.003r client]; `localMessageBox()` on the client shows the same 255 characters, wrapped the same, so the limit is the box's, not the message's sent from the server [R, 1.003r client]; where its older help was 16 `say()` lines scheduled 4 s apart, numbered the same [C]. A `say()` line "will scroll off the screen" (Dolf Kooz) [C]. A box at join, before the player has a vehicle, is the community's greeting: 261 `player::onAdd()` bodies in the corpus call `messageBox(%player, ...)` (NASHERC's "Welcome to NASHERC's " @ $missionName @ "! There is currently a race in progress. Please wait until the next race to play.") [C]; it is drawn in the wait room as soon as the player joins, over SET PLAYER INFO, before a vehicle is chosen, and waits there for OK; while it is open the wait room's keys go to the box (JOIN GAME is not reached until it is closed), and it was not shown again at the drop-in [R, 1.000 server, 1.003r client]. While a box is open the player's throttle keys do not reach the vehicle [R] (`fixing-scripts.md`) |
| `setHudTimer(seconds, direction, header, timerSet [, player])` | direction: text starting `-` or `d` counts down, anything else up (`-1`, `1`, `down`, `up`). `timerSet` is a string of the digits `1`, `2`, `3` naming which of the three HUD timers to set (`12` sets two; `a` sets all). Without `player` it goes to every player. Stock scripts clear a timer with `setHudTimer(0, 0, "", 1, %player)` |
| `playSound(player, sound, profile [, object | x, y, z])` | `0` = all; profiles `IDPRF_2D`, `IDPRF_NEAR`, `IDPRF_MEDIUM`, `IDPRF_FAR` |
| `fadeEvent(player, in|out, seconds, r, g, b)` | fades the player's screen to a colour and back [S, every stock call]: `out` goes from the view to the colour over `seconds`, `in` from the colour back to the view. Stock pairs them, `out` then `in` of the same colour, the `in` scheduled once the `out` is done: `randomTransport()` in `multiplayerStdLib.cs`, white, `fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0);` then `schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2);`; black `out` before a camera change and `in` at the next path's `waypoint1` in the cinematics (`script-kinds.md`, campaign). `player`: `0` = every player (`CTFstdLib.cs` `winEvent()`), else a player number; `randomTransport()` tests `if(%playerNum != 0)` first, because `vehicleIdToPlayerNum()` of an AI vehicle is 0, which would fade every screen. The colour is red, green, blue, each 0–1: Dynamix's comment over `%orderFade = "fadeEvent(0, out, 5, 0,0,1 );";` is "Fade to Blue", over `1,0,0` "Fade to Red" (`Starsiege_Football.cs`); `CTFstdLib.cs` fades to the winner's colour at half strength (red `0.5, 0, 0`, yellow `0.5, 0.5, 0`, purple `0.345, 0.1254, 0.254`); `WAR_Martian_Standoff.cs` to red `1.0, 0, 0` or yellow `1.0, 1.0, 0` before `missionEndConditionMet()`. Stock seconds run from `0.0` to `5` (`HE1.cs` once `100.0`) [S]. Two of Dynamix's forms nothing explains: `HE2.cs` `getAwkward()`, `fadeEvent(0, out, 2, 250,250,250 );` then `schedule("fadeEvent(0, in, , 0,0,0 );",4);` (colours over 1, as the community's `3,3,3` in Gen. Raven [M.I.B.]'s `C&D Antipode.cs`, and an empty `seconds`): not run (lab FadeRange). The dunSiege site's cinematics tutorial writes the time last, `fadeEvent(%who, in|out, %r, %g, %b, %time)`; every stock call, the exe's usage text (`fadeEvent id In/Out duration redF greenF blueF` [E]) and the same site's `dunStdLib` (`fadeEvent(0, "out", 10, 0.5, 0.5, 0);`) put the seconds third [S, C] |
| `setGameInfo(text)` | rules text shown in the game-info screen |
| `killChannel(channel)`, `flushChannel(channel)` | stop messages on a chat channel (0–65535) |
| `echo(a, …)`, `dbecho(level, a, …)` | console output |
| `setCursor(simCanvas, "file.bmp")` | the mouse cursor's picture, on the machine that calls it; stock `console.cs` sets `"cursor.bmp"` [S]; another of the game's `.bmp` files works the same [C] |

**Objects and world**

| Command | Notes |
|---|---|
| `getObjectId(path)` / `getObjectName(id)` / `isObject(idOrPath)` | an id or a full path; a bare name only while the object is at the root, not in MissionGroup; `isObject(0)` is `True` (section 3) [R]; an id freed by `deleteObject()` can go at once to the next object made, so `isObject()` of an old id seconds later does not say the old object is gone [R, 1.000 server] |
| `getPosition(obj [, x|y|z|r|d])` / `setPosition(obj, x, y, z [, zrot [, xrot]])` | `getPosition`: only the axis's first letter counts: `r`/`rot` = heading in radians, `d` = degrees; with none, returns `"x y z"`. **`setPosition`'s `zrot` is in degrees** (set 90, read back `rot` 1.570796, `d` 89.999995); heading 0 faces north [R, 1.003r and 1.000]. North is +y: a position north of another has the larger y (Mercs' `MI_Mars_3_SandD.cs` calls a direction with `%dy >= 0.866` "north"; `BoostStdLib.cs`'s `forward()` moves a vehicle at heading 0 along +y) [C]. The map's middle, as its maker set it, is `$server::HudMapViewOffsetX`, `$server::HudMapViewOffsetY`, the centre of the HUD map: `loadMission()` sets both to 0 before the map script runs, the map script may set them (stock `DM_Heavens_Peak.cs`: -1500, 2500), then they are passed to `setHudMapViewOffset()` [S]; the HUD map shows 8192 m by 8192 m around it, and the terrain's main area is -4096 to 4096 on both axes, repeating outside [C, Super Powio's Terrain Exporter]. No command reads a map's size. To copy a heading, pass `getPosition(v, d)` back: `rot` passed back turned a heading of 90 into 1.57 degrees [R, 1.003r and 1.000]. `setPosition` is the "warp" **A player's vehicle keeps its heading:** `setPosition` moved a joined player's vehicle and left its heading as it was (90 asked, rot 0 read, 2 runs of 2, while a script-made Herc beside it turned to 1.570796; a hosting client's vehicle given 0 kept -1.615235); a player's vehicle takes its heading from its drop point in the `.mis` (the drop point and the vehicle read the same rot) [R, retail 1.000 server, 1.003r and 1.000 clients]; no other way to turn it by script has been run. |
| `getDistance(a, b)` / `getGroupDistance(a, b)` | metres between two objects, each given as an object id (a vehicle ID, a nav marker's id: `getDistance(%obj1, %obj2)`, stock `missionstdlib.cs` `checkDistance()`) or a full path (`getDistance(getObjectId("MissionGroup/Center"), $playerId)`, stock `CA2.cs`); for a player the scripts pass the vehicle ID, not the player ID (what a player ID gives has not been run): stock campaign `$playerId` is `playerManager::playerNumToVehicleId($playerNum)` (`CA1.cs`), the community's `getDistance(%player.car, $navRed)` reads a vehicle ID kept on the player (`RC_Rampage.cs`) [S, C]; to the id of a deleted vehicle `getDistance()` read 0 in most ticks and 57-821 m in others [R, 1.000 server] |
| `getTerrainHeight(x, y)` | negative if there is no terrain there. **Every z a script passes** (`setPosition`, `dropPod`, `setDropPodParams`, an `order(..., Guard, x, y, z)` point, a new object's place) is the ground's height there, `getTerrainHeight(%x, %y)`, plus a height above it, unless the point is read from an existing object, whose `getPosition(%obj, z)` is then used: stock `setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );` (CA4.cs), `dropPod( %x, %y, getTerrainHeight(%x, %y) );` (CC1.cs), `%z = getTerrainHeight(%x, %y) + 60;` (multiplayerStdLib.cs), `dropPod(getPosition($dropStart1, x), getPosition($dropStart1, y), getPosition($dropStart1, z), ...)` (CA4.cs) [S]; the community the same, in hundreds of files (`%z = getposition(%trigger,z);`, `%z = getTerrainHeight(%x,%y)+20;`, Gen. Raven's C&D maps) [C]. `getTerrainHeight` is the ground's height, not a building's or a vehicle's on it: Dolf Kooz's `checkPosition(%this)` (his `ovcStdlib.cs`, Over Run Convoy, and Moon Patrol maps, scheduled 5 s after a convoy vehicle is placed, 12 s after a new AI) moves a vehicle that stands more than 10 m above the ground ("on top of a building or another vehicle", his comment) by up to 150 m in x and y and checks again 4 s later, and lifts one found below the ground to 3 m above it; one placed inside a building stands at ground height and is not caught ("they can still get placed inside of buildings", tJY forum, 2000) [C]. |
| `healObject(id, amount)` / `damageObject(id, amount)` / `reloadObject(id, amount)` | a kill by `damageObject()` or `healObject(id, -50000)` names the vehicle's last attacker as `%destroyer`, or the vehicle itself when nothing had hit it (the `vehicle::onDestroyed` row, section 4) [R, 1.000]. A very large `damageObject` value destroys; so does `healObject(id, -50000)` [S; C; R, 1.004, 1.003r and 1.000]. The wreck is still an object afterwards (`isObject` is `True`, its fields and `dataStore` keys stay, `isGroupDestroyed` is `True`; healing does not bring it back: `healObject(%w, 50000)` returns `true` and `isGroupDestroyed` stays `True`) [R, 1.003r, 1.000 and 1.004]. On an Olympian (10000 armor) `damageObject(v, 100)` took about 70 [R]. Where the damage goes: on a Talon with an armor component, `damageObject(%v, 100)` lowered the armor of every part (the total 4000 to 3917) and left their structure whole; on one loaded from a vehicle file whose armor mount and shield mount are empty (`loadObject()` loaded it, `getVehicleName()` `Talon`), the armor total stayed 4000 and every part and both weapons lost about 8 of their structure [R, 1.000 server, nobody joined; a weapon's hit on such a vehicle not run]. On the server's own reading one `healObject(%v, 50000)` restores every part, armor and weapons, at once [R, nobody joined]; Rock repeats it, eight calls 0.1 s apart and a `reloadObject`, for a player's full heal: "I don't know why we have to do this so many times to achieve the heal" (`RocksServerAdmin.cs`, `RocksVehicleHeal()`), and spacing the calls fixed "the phantom-damage SS-glitch where damage appears on the HUD, yet the vehicle is healed" (his `version.txt` 2.2) [C]: to heal a player's vehicle, do as he does. Smaller heals go down a priority list: first the Head's armor (the first part `dumpDamage` lists; a heal larger than its lack does not flow on to another part), then the `Armor:` total alone, then the other parts' armor together, then the weapons one at a time in `dumpDamage` order (an Olympian, ten `healObject(%v, 800)` calls) [R, 1.004 and 1.000]; a damaged vehicle does not repair by itself [R, 1.004 and 1.000]. A vehicle is added with full ammunition and full armor, so a `reloadObject` or `healObject` in `vehicle::onAdd` changes nothing, as a heal of an undamaged vehicle changes nothing; reload or heal after damage or firing. |
| `damageArea(obj, x, y, z, radius, damage)` | offsets are relative to `obj` [C] |
| `damage()` / `damageDetail()` | print, they damage nothing: one console line per part of the vehicle this game's own player controls (name, percent, current/full, armor; `damageDetail()`: what each part contains), so nothing on a dedicated server, which has no such vehicle [E, read in retail 1.000, not run in the game]. No command damages one component: `damageObject()` takes a whole object, `damageArea()` a place [E] |
| `setShapeVisibility(obj, bool)` / `deleteObject(obj)` / `renameObject(obj, name)` | |
| `playAnimSequence(shape, seq [, forward])`, `stopAnimSequence(shape, seq)`, `setAnimSequence(shape, seq, pos)` | animated static shapes |
| `setStaticShapeShortName(shape, text)` / `setStaticShapeLongName(shape, text)` | scan/target text |
| `dataStore(obj, key, value)` / `dataRetrieve(obj, key)` | key/value storage on an object |
| `newObject(name, Class, …)` | the mission editor's own calls show the forms: `Herc`, `Tank` or `Flyer` plus one vehicle id (the vehicle gets its stock loadout); drones are class `Tank` with a drone id (there is no `Drone` class); `Turret` plus a turret id; `StaticShape, "file.dts"`; `StaticInterior, "file.dis"`; also `SimGroup`, `SimSet`, `SimTrigger`, `ESNavMarker`, `SimMarker` [S]. **A wrong form ends the server with no message** [C; R, 1.003r and 1.000]: a Herc with id `"abc"`, 0, -1, 999 or 25 (a Tank's id); `Tank, 1`; `Flyer, 1`; `Turret, 999`; a `.dts` in a `StaticInterior`; a `.dis` in a `StaticShape`. `Drone` (any case, quoted or not; drone ids 60, 65, 71, 94, 134: console `newObject: persistent create failed`, on 1.004, 1.000 and 1.003r), an unknown class, a missing name or class and extra arguments (`Herc, 1, 5, 6`) return 0 and make nothing. A new vehicle is at 0,0,0 (under most maps) and reads `0,0,0` until a tick after it is placed: then `setTeam`, `setPilotId`, `addToSet` into a group in MissionGroup, place it above the ground (or `reDrop`), `order` [C; R]. A nav marker made by `newObject(name, ESNavMarker)` and placed by `setPosition` reads `0 0` in that tick too, and a moved marker reads its old place in that tick; a `Guard` order given in the tick a marker was made sent the guard to the map's origin, and given 1 s later to the marker [R, 1.003r] A Herc id can also be defined mid-mission, as `datVehicle.cs`'s `buildHerc` does: `newHerc(id, "H"); exec(file);` with a vehicle data file, then `newObject` with that id makes the vehicle, a new id (46) or a stock one (33) [R, retail 1.000]. A stock id defined again: a vehicle already in the game reads the new name but keeps its speed; only vehicles made afterwards take the new values [R, retail 1.000]. A joined client (1.003r) stopped responding when the server made a vehicle of an id the client never defined, while the server went on listing it as joined [R, a retail 1.000 server]. |
| `loadObject(name, "file")` / `storeObject(obj, "file")` | `storeObject` writes an object to a file (`.veh` for a vehicle); `loadObject` loads one and returns its id. A stock `.fvh` (bare name, found in `Vehicles\`, or `"vehicles\\Olympian.fvh"`), a `storeObject` `.veh` and a `.veh` built by a vehicle-file tool each give a vehicle with the file's loadout, at 0,0,0; then group, team, pilot, place, order as for `newObject`; it moved and fired after a player's drop-in [C; R, 1.003r and 1.000 for the load, 1.003r for the fight]. `.veh` and `.fvh` are the same format; the vehicle is whatever the file holds, its skin included: three Olympians from one `.veh`, two of them with only the file's skin field set (`skins\olyp_cow.bmp`, `skins\olyp_cs01.bmp`, bitmaps the client has in its `Skins\` folder), drew in three looks on a joined client, each still named `Olympian` by `getVehicleName` [R, 1.000 server, 1.003r client]; a skin bitmap the client lacks: not run |
| `dropPod(marker [, vehicle])` or `dropPod(x, y, z [, vehicle])` or `dropPod(x1, y1, z1, x2, y2, z2 [, vehicle])` | server only |
| `setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])` | `dirZ` must be negative |

**Vehicles and teams**

| Command | Notes |
|---|---|
| `getTeam(id)` / `setTeam(id, team)` | team name text (section 3) |
| `getHUDName(id)`, `getVehicleName(id)`, `getName(player)`, `getSquad(player)` | `getVehicleName` gives the vehicle type's name: `Olympian`, `Harabec's Predator`, `Goad` [C, M.I.B. Scripting Tutorial; R, 1.003r and 1.000], and `False` for an object that is not a vehicle [R, 1.003r] |
| `getVehicleTechBase(veh)` | e.g. `"H"` for human tech [S] |
| `getWeaponCount(veh)` / `getWeaponId(veh, i)`; `getComponentCount(veh)` / `getComponentId(veh, i)` | loadout inspection; the index runs from 0 to the count less 1: stock `missionStdLib.cs`'s `vehicle::salvage()` walks them with `%index = 0; while (%index < %componentCount) { %id = getComponentId(%this, %index);` [S] |
| `isShutdown(veh)`, `isCloaked(veh)`, `getTargetId(veh)`, `getCurrentTargetID(veh)` || With no target, `getTargetId()` read empty and `getCurrentTargetID()` `0` (an AI that had just lost its target) [R, 1.000 server]; a client script tests `if (!%vehicle)` after `getTargetId(getNextObject("Squad", 0))` (RocksSock.cs) [C] |
| `cloneVehicle(id)` | an AI copy of a live vehicle, loadout included; returns the copy's id. It writes `temp\temp.veh`: without the game's `Temp` folder it prints `ERROR WRITING` and fails [S, stock WAR; R, 1.003r]. Then team, pilot, group, place, order. Called in `vehicle::onDestroyed()` on the dying vehicle, it made a live copy in the same second, 18 times of 18 (Com. Sentinal's `AI_Rampage.cs` clones there too [C]); a deleted vehicle's id is given out again at once (a clone took the id of a wreck deleted 9 s before) [R, retail 1.000, lab KneesRespawn]: an id kept after its vehicle is gone may name another one. |
| `redrop(veh)` | re-drop at the **next** drop point, in turn; server only; returns `False`. On a deathmatch map each call takes the next point of `MissionGroup\DropPointGroup` in its order in the group and wraps, one counter shared by every vehicle (two Hercs redropped in turn took points 0, 2, 4, 0 and 1, 3, 5, 1), a moved Herc and an unmoved one alike [R, 1.004 and 1.000, script-made AI Hercs]. A Herc placed in the `.mis` likewise: moved 500 m and redropped three times beside a script-made one, the two took points 0 to 5 in order, and it did not go back to its `.mis` place [R, 1.000 server, deathmatch map, nobody joined]. In team play each team walks its own drop points the same way; it reads as random in play because every other drop moves the same counter. (The M.I.B. tutorial's "a random drop point" and `SS function.doc`'s "puts them back to their me position" [C] are not what the runs showed on a deathmatch map; a `.mis`-placed Herc on a team map was not run) |
| `setVehicleRadarVisible(obj, bool)` | |
| `setVehicleSpecialIdentity(veh, on|off [Yellow|Blue|Red|Purple])` | glow marker (flag carrier) |
| `setHostile(team, hostileTeam…)` | |
| `setNavMarker(marker, active [, player])` | `-1` as player is used for single player [S]. In multiplayer, `setNavMarker(marker, true, %vehicle)` (the stock `ctfStdLib.cs` form) on a marker made by `newObject(name, ESNavMarker)` showed the player nothing: no label and no mark until the player pressed N (`IDACTION_NAVPOINT_NEXT`), which labelled it `nav point (148 m)` the same without the call; under 125 m a flat green mark is drawn on the ground at it [R, 1.000 server, 1.003r client]. The label's name is the marker's string tag: a marker placed in the `.mis` holds a tag of `mission.strings.cs` and N labels it with that text (training1's `Nav Alpha (57 m)`, `ctf_stab_n_grab.mis`'s `Blue Base (57 m)`, both renamed in the script: the object name is not the text); a script-made marker has no tag and reads `nav point`; no script command sets the tag, so a named nav point is placed in the `.mis` [R, 1.000 server, 1.003r and 1.000 clients, each marker set Red with `setNavMarker`]. The same `.mis` marker left as loaded (Neutral, no `setNavMarker`) showed no label after N [R, one run; why not separated]. |
| `violate(veh)` | shuts the vehicle down and strips ammo |
| `kick(player [, reason])`, `ban(player, minutes [, reason])` | |
| `getKills(player)`, `getDeaths(player)`, `getTeamKills(team)`, `getTeamDeaths(team)` | what the stock libraries read for the Kills and Deaths columns and the score. 45 map files define `getKills()` themselves, to return a count the map keeps in its own `vehicle::onDestroyed` (stock `WAR_Martian_Standoff.cs`: `%player.numKills`); that function is then `getKills()` for every caller [S, C]: read the map's tree before saying what a call returns (`patterns.md` 9, "How a map counts kills its own way"). On a stock deathmatch map no file of the chain defines them: the engine's commands answer [S; R, 1.004 and 1.000] (`basics.md`, "Scoreboard") |
| `getPing(player)`, `getTeamAvgPing(team)` | read 0 (`0.0`) for a client on the server's PC, in the wait room and the field [R, 1.004 and 1.000]; Rock wrote it always returns 0 [C]; a client on another machine not run |

**Commands that ended or broke the game when typed bare** [C: one community command list, `SS function.doc`, which called each console command with no arguments; its exe version is not named]: crashed, `debug()`, `deleteClient()`, `loadSinglePlayMission()`, `preLoad()`, `Ted::attachToTerrain()`, `Ted::getMaxBrushDetail()`, `Ted::redo()`; a "Pure Virtual Function" error, `inputOpen()`, `world()`, and `stopPlayerVehicle()` ("crashes server"); "causes problems, eventually crashes", `newServer()`, `deleteServer()`, `disconnect()`, `ME::ReloadMission()`; `newClient()` closed the client; `inputClose()` "kills all input on the client" until the game is restarted; `createSSMutex()` and `quit()` closed the game. (`createSSMutex();` (stock `console.cs` calls it for every start that is not `-s`) makes a Windows mutex named `StarSiege`; when it exists already (another client is running) the game ends at once with exit code 1, before any window or further script line [E, retail 1.000]: one client per desktop. A dedicated server (`-s`) does not call it.) Seen in runs: `newClient()` on a 1.004 server returned `True` and made no player, and `deleteClient()` after it ended the server (`SERVERS_AND_LIFECYCLE.md`) [R, 1.004].

**Time and flow**

| Command | Notes |
|---|---|
| `schedule(codeText, seconds [, object])` | runs the text later, in global scope; returns the fire time in whole seconds (`getCurrentTime()` clock) [S; R, 1.004, 1.003r, 1.000], or `False` if nothing was scheduled. With an object as third argument the text does not run if the object is deleted first; an object already gone at the call returns `False`; `0` acts as no object [R, 1.003r and 1.000]; no script of the corpus passes a third argument (about 25,000 calls) [S, C]; on a joined client, text tied to its own vehicle (`getNextObject("squad", 0)`) ran at its time beside an untied control, and still ran when the server destroyed that vehicle 5 s after the call (`healObject(v, -50000)`): the wreck stays an object, `isObject` True on the client to 16 s; `schedule` returned the same fire time for both [R, 1.000 server, 1.003r client, one run each]: a text that must not run after a death tests the vehicle inside the text (`isGroupDestroyed()`); a vehicle deleted on the client before the time (a wreck cleared): not run |
| `flushConsoleScheduler()` | cancels every pending `schedule`, the stock libraries' included (`CTFstdLib.cs` `carrierDeath()`, `multiplayerStdLib.cs` `Zen::recharged()`, `missionStdLib.cs` `checkDistance()`) [S]. Stock `stdlib.cs` calls it at each mission load on a command-line server only (`if ($CmdLineServer)`); Rock's admin package calls it in `onMissionEnd()` ("less crashes for schedule-intense implementations... like AIs and cloning"), Post-Prometheus `ab4.cs` "To prevent self-scheduling functions from ghosting over" [C] |
| `eval(codeText)` / `exec(file)` | `exec` takes `.cs`, `.mis`, `.dsc`, `.mac` |
| `getCurrentTime()` / `getSimTime()` | simulation time: `getCurrentTime()` in whole seconds (stock pads compare it with stored reset times), `getSimTime()` with fractions: in a scheduled call it reads the time the call was scheduled for, to 0.01 s (a 0.01 s chain read 5, 5.01, 5.02 ...; 1.004 prints 5.01999, its cut last digit) [R, 1.004, 1.003r and 1.000]; it runs on a joined client too (Nova's and Gen. Raven's ping, SQCGen's timers) [C]. A 0.01 s chain of 50 steps ran within one second of wall clock |
| `randomInt(min, max)` / `randomFloat(min, max)` | `randomFloat` needs both arguments (its usage text says one) |
| `isGroupDestroyed(group [, more…])` | true when every listed object/group is dead; a wreck counts as destroyed, a group or list with one live vehicle does not [R, lab 2026-11-21] A vehicle removed by `deleteObject()` reads `isObject` False and `isGroupDestroyed` False (`object not found` printed): test `isObject()` first [R, 1.000] |
| `isSafe(team, centreObject, radius [, flag])` | `True` when no live object hostile to `team` (a team name, not Neutral) is inside the box reaching `radius` metres each way from the object. A fourth argument changes which object kinds count (not fully traced) |
| `Pick(objOrSet, …)` | a random vehicle or shape from the objects/sets given |
| `missionObjStatus()`, `forceToDebrief([reason])`, `missionEndConditionMet()` | `missionEndConditionMet()` ends a multiplayer map; it takes no argument and names no winner (every call in the corpus has none): the script says who won before it, as stock does: `messageBox(0, "Red team wins!");` and `fadeEvent(0, out, 1.5, 1.0, 0, 0);` in the winner's colour, then `schedule("missionEndConditionMet();", 1.6);` (`WAR_Martian_Standoff.cs`, `checkForWin()`); `CTFstdLib.cs`'s `winEvent()` fades after 5 s and ends after 10 s, so the box is read [S] |
| `deleteVariables(pattern)` / `deleteFunctions(pattern)` | wildcards, e.g. `"$ScoreBoard::*"`. `deleteVariables("$claude_st*")` cleared `$claude_stNote` and `$claude_stPlace` and left `$claude_st` itself, 4 times of 4 [R, retail 1.000, lab StateFile]: to clear the bare name as well, name it too |

**Formatted text.** Briefing fields, `setGameInfo` text and chat text accept layout tags [S]:
`<f0>`…`<f6>` font (Dynamix's list in `esf.strings.cs`: 0 normal green, 1 pale yellow, 2 bright yellow, 3 bright green, 4 gray, 5 red, 6 italic [S]), `<jl>` `<jc>` `<jr>` justify, `<L#>` / `<R#>` margins, `<n>` new line,
`<b#,#:file.bmp>` bitmap, and `<tIDSOME_TAG>` to insert a tag's text [S]. `<S#>` is line spacing: the digit is
double the spacing wanted, so `<S2>` is single spaced, `<S3>` one and a half, `<S4>` double [S: Dynamix's note to
translators in the 1.004 `sim.strings.cs`, lines 1262-1275, which also gives `<L##>` and `<R##>` as margins counted in
spaces, `<Bx.bmp>` for a bitmap, and the advice to reset the margins before the `\n` that starts the new line; not seen
in a run]. The text parser [E] also takes `<Y#>` (move the pen up # pixels,
unclamped) and `<V…>` (variable text, only in controls that enable it [E]; `<V name>` and `<V$name>` (variable text) are both replaced by the value of that `$global` on the client that draws the text, in the Game Info panel and in chat: a server's `setGameInfo()` and `say()` lines showed the client's own value (`CLIVAL`), never the server's (to the server the `$` inside the quotes is plain text), and an empty `[]` on a client that had not set it; a `say()` line sent from `player::onAdd` reached the joining player's wait-room chat [R, 1.000 server, 1.003r client]); it keeps the `<S#>` digit as a value with
default 2 and minimum 1, which fits Dynamix's note. Dynamix's note calls the commands "CASE SENSITIVE" and writes `<F#>`, `<Jl>`, `<Jr>`, `<Jc>`, yet the stock scripts write both cases (`<Jl>` 305 times, `<jl>` 19; `<F#>` 170, `<f#>` 71; `<JC>` 38) [S]. In the game the lower case works: `<f2>`, `<f0>`, `<jl>`, `<jr>`, `<jc>` changed font and alignment in the Game Info panel and in chat, as the upper case does [R, 1.003r and 1.004]. A reading of the same parser [E, retail 1.000, its section 9]: the code letters are **not** case-sensitive; `<S0>` acts as `<S1>`; `<F#>` takes fonts 0-9, a number with no font loaded giving font 0; at most 8 bitmaps per text; `<V name>` is replaced by that console variable's value when the text is formatted. `<<` gives a literal `<`; a `<` with no closing
`>`, or a tag longer than 255 characters, drops the rest of the text. Chat lines go through the
same parser on every receiving client (`<F#>` prefix + the message) [E], so players can put
tags in chat. **`<L#>`/`<R#>` margins wider than the line crash the client:** the word-wrap loop
then shortens the text past its start and writes zeros backwards through memory [E]. A run: the server's `say(0, 0, ...)` with `<L999>` or `<R999>` at the head of the text hung the joined client (the line never drawn, the picture frozen, the process still there until force-stopped; 3 of 3 and 2 of 2), the server going on unharmed; `<Y1>`, `<R1>` and `<B0,0:nosuch.bmp>` (no such file) printed with the tag gone, `<S1>` drew only the top pixels of its line [R, retail 1.000 server and client, lab ChatTag]. With "Censor Chat Messages" on (`$pref::chatCensor = "True"`) the client's censor filtered the server's `say()` text too: with `<l` in its `$censor::word` list `<L999>` and `<R999>` were drawn blanked (`%!999>...`) and the client went on; with M.I.B.'s four (`<r`, `<y`, `<s`, `<b`, no `<l`) `<L999>` still hung it [R, the same]. So a censor list needs `<l` too, as the one in Anticrash.zip has. A `<B…>` bitmap wider than the space left loops forever. Servers should filter `<` in chat
and names (`censor.cs`, or a check in `onClientJoin`). The M.I.B. "Server Crash Immunity" `censor.cs` lists
`"<r"`, `"<y"`, `"<s"`, `"<b"` as words, with "Censor Chat Messages" on, which deletes listed words from incoming chat
[C; S, Pilot Guide]; on retail 1.000 that list left `<L999>` through (above).

### schedule() rules

`schedule` stores **text** and evaluates it later, outside the function that scheduled it:

- The text runs after the function that scheduled it has ended, so a `%local` named inside it is **empty** then, and one
  inside escaped quotes is the literal text `%local` [R, 1.003r, runs 5 and 6, five checks, 2026-11-19]. Concatenate the value in:
  `schedule("deleteObject(" @ %wreck @ ");", 5);` (the M.I.B. tutorial's rule; about 9,400 corpus calls).
- Quotes inside the text are escaped: `schedule("say(0, 1, \"Go!\");", 3);` [S]
- A name inside escaped quotes arrives as text, a `$global`'s as much as a `%local`'s: `schedule("f(\"$g\");", 1)`
  calls `f` with the text `$g`, in `eval` text the same. Stock's form `schedule("trevorsCloneVehicle(\"$yellowHerc1\",
  ...);", ...)` (`WAR_Martian_Standoff.cs:222`) passes the global's **name** on purpose: `trevorsCloneVehicle(%globalVarName,
  ...)` builds new script text from it, `schedule(%globalVarName @ " = " @ %clone @ ";", 0)` (so `$yellowHerc1` is
  set to the clone's id) and `%path = %globalVarName @ "Path"` put bare into the `order` text (so `$yellowHerc1Path` is
  read when it runs) [S]. A name passed so works like a pointer to a `$global`, read or written by text built from it
  (in a run, `eval("%v = " @ %name @ ";")` gave the global's value when the text ran); it never reaches a `%local`,
  which belongs to one call [R, 1.004, 1.000 and 1.003r].
- Eval text can build the name of a `%local` (`eval("%r = %" @ %name @ ";")`) or of a dot-operator variable (`eval("%v." @ %field @ " = 4;")`) [R, 1.004, 1.000 and 1.003r; no script of the corpus builds a `%local`'s name]. Text built from a value holding a quote runs what follows the quote: the value `x"); $hack = 1; f("y` set `$hack` [R, the same three]: never build text from a player's words.
- A text value goes in **inside escaped quotes, concatenated**, so that its spaces and commas stay one argument:
  `schedule("say(0," @ $playerId @ ", \"" @ %str @ "\");", 0.25);` (stock `CC2.cs:601`), `"repeatGeneralOrder(" @
  %playerId @ ", \"" @ %order @ "\");"` (stock `missionStdLib.cs`), and a `$global` array indexed by a local's value,
  `"setPosition($Shockwave[\"" @ %team @ "\"], ...);"` (`Harvest_StdLib.cs`, `%team` holding `Red Team`) [S; C]: the
  `%local`'s value is fixed when the text is made, the `$global` named bare is read when it runs.
- A global named inside is read when the text runs; concatenated, its value at the call is used [R, 1.003r].
  `schedule("order($lead, Attack, $target);", 10);` orders whoever `$target` is in 10 s.
- A repeating check is a function that schedules itself again; always give it a stop condition. A check every few seconds
  sees a moving vehicle only where it is then (Dolf Kooz's `checkConvoyArrive()`, every 10 s, 200 m written in its comparison; his
  `$OVendPointRadius = 200;` is read by no line: "smaller disatnces may be missed" [C]; his loss check runs from
  `vehicle::onDestroyed()` instead); a trigger at the point reports the arrival itself. Pending text at a mission change, his note and
  the runs: `references/schedule-and-eval.md` of the `.cs` skill.
- A syntax error inside the text only shows up when the text runs [E].
- Scheduled text runs only after the function that scheduled it has ended, even with 0 seconds; two texts due at the
  same moment run in the order they were scheduled [R, 1.003r; the order also on 1.000]. The scheduler ran 100,000 due
  texts in one second; 1,000,000 due at once held the game clock for 136 s [R, 1.003r].
- Hook the event itself; do not start a timer at start-up or poll in a loop to wait for something an event reports.
  Where no event reports it, polling is the last resort, with a stop condition: a game mode may have no cheaper way
  (stock `training2.cs` polls `$Client::InMapView` once a second) [S].

## 6. AI vehicles: the script side

**What the AI then does** (what each `Pilot` field and order makes it do, Dynamix's default pilots with their values,
vehicles with no pilot, what an AI can target, how many AI a server holds, how to test AI) is in `AI_PILOTS.md`, which
is also the skill `starsiege-ai-pilots`. Each fact has one home; this section is what a script must type.
An AI vehicle is moved by `order()`; its pilot works the throttle and stops by itself, so a script posts it no
`IDACTION_SPEED` or `IDACTION_STOP` [S: the stock missions use `order()` alone] (`AI_PILOTS.md`, the rules to know first).

```
Pilot Sentry
{
   id = 28;                  // unique per pilot; 28 or more for a block of your own (below)
   name = "Sentry";          // shown when the AI is targeted; may be left out
   skill = 0.9;              // what the ten numbers do: AI_PILOTS.md, section 1
   accuracy = 1.0;
   aggressiveness = 0.6;
   activateDist = 600.0;     // metres
   deactivateBuff = 300.0;   // metres
   targetFreq = 2.0;         // the ...Freq values are seconds
   trackFreq = 0.0;
   fireFreq = 0.3;
   LOSFreq = 0.4;
   orderFreq = 2.0;
};
```

Dynamix's own list of a `Pilot` block's fields, each with its type and unit, is the comment block that opens the stock
pilot files `datPilot_hu.cs` and `datPilot_cy.cs` [S]. The stock scripts never call `setPilotId()` (0 of 278 files): a
vehicle placed in the mission editor carries its pilot id in the `.mis` [S; the saved id E]; `setPilotId()` is for
vehicles a script makes or wants changed (329 community scripts) [C].

A block may also stand inside a function; it is then made each time that function runs. Rock's Turkey Shoot
(`RocksTurkeys.cs`) defines its two blocks, `Pilot Turkey` (id 33) and `Pilot Farmer` (34), in the function it
runs at the start of every mission, before it makes the vehicles that use them [C]. A field's value may be a `$global`, read when the block is made: `WAR_AI_ShakeUp.cs` (in the starsparkle2
pack; "mods here by dolf kooz") makes its `Pilot Special` (id 33) again inside the function that clones a player's
vehicle, with `name = $assasinName;` after `$assasinName = "Evil " @ getHUDName( %playerVeh );`, under the comment
"this gets the name to work, dunno how to display it on the HUD by default / it only displays after scanning" [C].

**What a Pilot block is to a script** [R, 1.004, 1.000 and 1.003r]. Its bare name (the word after `Pilot`, `ClaudeP`
below) is no object with an id: `isObject(ClaudeP)` is False and `getObjectId(ClaudeP)` empty. Yet the bare name
before a dot reaches the block's fields, to read and to write:

- `ClaudeP.name`, `ClaudeP.id`, `ClaudeP.skill` read what the block holds (the case of the name does not matter;
  `%n.name` with `%n` holding the text `ClaudeP` reads the same); a field the block did not set reads empty.
- A written `name` shows at once in `getHUDName()` of every vehicle on that pilot, whether written before or after
  `setPilotId()`, with no new `setPilotId()`. Community scripts use this to name a pilot after a player:
  `Elite1.name = getName(%scanner) @ "'s Clone"; setPilotId($herc1, 38);` (Gen. Raven, `AI_Generator.cs`), the same in
  Com. Sentinal's `SS_Millionaire.cs` [C]. That run read `getHUDName()` on the server with nobody joined: two
  vehicles given the block before and after its `name` was changed both read the later name. Orogogus's tutorial
  (*Starsiege Scripting Tutorial: AIs*, 2000) says the opposite: "Once setPilot() is run on an AI
  unit, however, the properties stick to it, and stay put even if the pilot profile is changed", so one block makes
  several pilots (his Wingman script names each player's clone `"Mecha-" @ getHudName(%vehicleId)`) [C]. On a joined
  client of the same team the HUD showed each vehicle by the name the block held when the client received the vehicle
  (at its join, or when a later vehicle was made), and a rename in play changed no label already shown, while the
  server's `getHUDName()` followed every rename: two vehicles given the block as "First" and "Second" both showed
  "Second" (the name at the join), one made after the rename to "Third" showed "Third" [R, retail 1.000 server and
  client, one run; not run: a client that joins after the rename]. So the name "sticks" on the client, though as the
  name at the client's receipt, not at `setPilotId()`.
- The fields are those of Dynamix's list (the comment that opens `datPilot_hu.cs`): the twelve a multiplayer block
  sets, and the campaign's `callsign`, `headMedia`, `race`, `personality`, `soundVolName`, the voice lines `CR1` …
  `DC1` and the rest [S]; in the stock blocks each voice line holds a `.wav` file name in the volume `soundVolName` names (`CR1 = "sm_Jaguar_CR1.wav";`, `datpilot_hu.cs`) [S]. A campaign field holds text a script can use: Orogogus's wingman script (tJY forum, "Notes
  on AI profiles", 2000) sets `CR1 = "My honor is to obey";` in its `Pilot Spirit` block and reads it back as
  `%wingmanName.CR1`, `%wingmanName` holding `getHudName(%wingman)` (so the block's bare name and its `name` are the
  same word, `Spirit`) [C]. A name not on the list cannot be added: `ClaudeP.mine = 5;` stores nothing, and reading it
  gives `False` with the console line `object: "ClaudeP" does not have a field: "mine"` [R, 1.004, 1.000 and 1.003r;
  the run read `name`, `id`, `skill` and `mine`, no campaign field]. A float read back may show its rounding: 0.9
  written reads `0.899998` on 1.004 and 1.003r (`0.9` on 1.000).
- The block exists from the moment its definition runs: in a function, only after that function has run (before it,
  `ClaudeP.name` gives `False` and `Could not locate object: ClaudeP`). It is gone at the next mission load unless it
  is made again: a block made in a function that ran in mission 1 only read `False` in mission 2, and its id then
  left a vehicle its own name.
- **Two blocks on one id: the first defined is the pilot.** A later block on the same id is made (its own fields
  read back by its bare name) but no vehicle takes it, whether `setPilotId()` ran before or after it was made; a name
  written on it shows nowhere. This is why a map's block on 16-24 does not name the pilot: stock `missionStdLib.cs`
  defines those ids first.

`setPilotId(vehicleId, pilotId)` assigns it.

**setPilotId in the game** [R, 1.003r and 1.000]: it has no return value; the console prints that as `False` [E, R],
so do not test it. With a map `Pilot` block it sets the pilot (`getHUDName` shows its `name`); an id with no block
leaves the earlier pilot in place. Only a vehicle takes a pilot (buildings, shapes, turrets, markers: no change, no
harm, 1.003r). Which ids are whose:

- **0 and 16-24: Dynamix's default pilots**, defined at the top of stock `missionStdLib.cs` ("the default pilots --
  very important!"), which every mission loads [S]: `setPilotId(v, 21);` works with no block in the map. They have no
  `name`. A map's own block on one of these ids did not name the pilot: `getHUDName` kept the vehicle's name for ids
  16-24 on 1.004, 1.000 and 1.003r, as stock's blocks come first (above) [R].
- **1 to 15: the single-player squad's slots** [E]. (Retail 1.000 only, kept as the run record; the skills state 1.004's
  behaviour.) **Every one of them ends a retail 1.000 server, even with the
  map's own Pilot block for it** (ids 5 and 12 with blocks did, and `exec("datpilot_hu.cs")` in the map made no
  difference); 0 and 16-30 do not ([R, 1.000]; a reading of the exe finds a fixed table for 1-15 with no null test
  [E]). The server process ends with exit code 0xC0000005 and Windows records nothing: no error event, no dump; the
  console's last line is the one before the call [R, 1.000]. On 1.004 and 1.003r none of 0-30 ended the server, but
  ids 5 and 12 with the map's blocks read the vehicle's name, not the block's [R].
- **25 and up: free.** Blocks with these ids named the pilot on all three exes [R]. Use 28 or more for a block of your
  own, as the M.I.B. tutorial ("ID numbers start at 28 and go from there") and the corpus do [C].

**What an AI's hits report:** each projectile that hits is one `vehicle::onAttacked`. Physical contact is logged as
well, the other way round: when AI Hercs ran into a player's standing Herc (it had not fired), the calls named the AI
(the one that rammed) as attacked and the player's vehicle as attacker, and the rebound moved the player's Herc [R,
1.003r]. A pilot set in `onMissionLoad` counts after the first drop-in. **AI act only after the first player has
dropped in**, then until the next mission load, players or not; no script starts them (section 11) [R, 1.003r and
1.000].

`order(obj, keyword [, value…])` — `obj` may be a vehicle, a group (every member gets it) or a
path string. Keywords are not case-sensitive; an unknown keyword prints `parseOrder: unknown order: <the first argument>`
(as given, not the word; `Rotation` is not an order; a bare name: `unable to locate primary object`) [R]. `order` returned `False` for every order tried, known or not
[R]; `MakeLeader` calls `vehicle::onNewLeader` before `order` returns [R].

Keywords and the values they take: the exe's order parser [E] and the stock missions' use [S].

| Keyword | Value |
|---|---|
| `Clear`, `Retreat` | none |
| `Attack` | target id, or `Pick(...)`; `0` does not stop the AI or its firing (what it then does: `starsiege-ai-pilots`, section 4) [R, 1.000] |
| `Guard` | object, path/group string, or `x, y, z`, its z as for every position (`getTerrainHeight`, section 5); Gen. Raven's C&D maps: `%z = getTerrainHeight(%x,%y);` with x and y read from the player's nav marker [C] |
| `Formation` | formation name, from `newFormation(name, x,y,z, x,y,z, …)` |
| `Speed` | `low`, `medium`, `high`; anything else means `low` |
| `MakeLeader`, `HoldFire`, `HoldPosition`, `Cloak`, `ShutDown`, `ZigZag`, `UseActiveRadar`, `Acknowledge` | bool |
| `Height` (flyers only) | min, max |
| `FlyThrough` (flyers only) | bool |

**Order booleans accept only `true`, `on` or `set` as "on" (in any case: stock `WAR_Martian_Standoff.cs` writes `order( "MissionGroup/redBase/t1", shutdown, True );` to take a turret off-line [S]). Any other value — including `1`,
`yes` and a missing value — means off.** Confirmed in the game [R, 1.003r]: `true`, `"true"`, `on`, `set` switched
`HoldFire` on; `false`, `1`, `0`, `off`, `yes` and no value did not. `orderSquadMate(...)` is the same command with
squad radio chatter. `setHercOwner(slave, owner)` attaches escorts to an owner. In the campaign the squadmates chosen on the campaign screen cloak when the player cloaks; whether an owned vehicle does: `AI_PILOTS.md` 4, `Cloak`. The stock formation pattern is three
calls: `order(leader, MakeLeader, true);` `order(leader, Speed, Low);` `order(groupPath, Formation, name);` [S].

## 7. Stock library helpers [S]

Available after `exec("multiplayerStdLib.cs")` (which builds on the mission library):

| Function | Use |
|---|---|
| `randomTransport(%obj, %x1, %y1, %x2, %y2)` | teleport to a random spot in the rectangle, with sound and fade: `setPosition()` 1 s later at `getTerrainHeight(%x, %y) + 60` (its comment and Dynamix's `STDLIBIN.DOC`, "Multiplayer Standard Library" (Ryan R. Phay, 1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`) say 40 m; the code adds 60, and the code is what runs) [S] |
| `warp(%obj1, %obj2)` | move obj1 to obj2's position |
| `withinDistance(%obj1, %obj2, %distance)` | true/false |
| `blast(%exploder, %range, %damage [, %exclude])` | damage players' vehicles within `%range` of an object, falling off with distance (linear to 0 at `%range`); vehicles only; it calls `resetLastHitBy()` before each `damageObject()`, so a vehicle it destroys has no `%destroyer` [S] |
| `dropMeteor(...)`, `bigExplosion(%this)` | effects. `dropMeteor`'s `%type`, in Dynamix's comment above it [S]: `focalStart` (meteorites start from one point), `focalEnd` (they hit one point), `vertical` (they fall straight down inside the box), anything else (random start and end inside the two boxes); `%rate` is the seconds before the next meteorite (negative: 0 to that many seconds, at random), `%count` how many fall. The code tests the words `"focus"` (start and end at `%xHigh1, %yHigh1`: in no comment or document), `"focalStart"`, `"focalEnd"` and `"vertical"`; the comment's examples write `"verticle"` and `"focalend"`, and `"verticle"` is none of the code's words, so it takes the random path (every `dropMeteor()` of the corpus tests the same words; `Playin'_God.cs` calls it with `"verticle"`). The next meteorite is scheduled while `%count` is not 0, so a count below 0 never ends the shower. The first falls at the call; with `"vertical"` each falls at a random point of the second (landing) box, which is the first box when the second is left out or all 0. Each one is `dropPod()` of the shape `MissionGroup\meteorite` from z 1800 to the ground, and `blast()` of 120 m and 7000 at its landing (the distance / 400 s later): the map supplies that shape (stock `DM_Impact.mis` holds a StaticShape `MissionGroup/Meteorite`; `DM_Impact.cs` calls `dropMeteor("default", -40, -1, ...)`) [S]. With a count below 0 it never stops by itself and the library has no call to stop it (stock `DM_Impact.cs` uses -1); a dedicated server drops pending schedules at a mission change (`servers-and-lifecycle.md`) [S] |
| `timeDifference(%t1, %t2)` | "1 minute, 32 seconds" text |
| `getFullPath(%object)` | `MissionGroup\...\name` |
| `antiTeamKill(%offender)` | stock team-kill penalty |
| team-hit penalty (`vehicle::onAttacked` in `multiplayerStdLib.cs`) | off by default; turn it on with `$enableTeamHittingPenalty = true;` (team play only). Each hit on a team-mate adds `$teamHitPenalty` (7) offence points, at most once per `$probeFrequency` (1.5 s); at `$allowableOffenses` (10) the library calls the engine's `violate(%attacker)` (its comment: the Herc shut down, reactor, shields and ammo drained, probation for a time) and tells the player. The library's comment names the switch `$teamHittingPenalty`, which nothing reads: two community maps set that one, with no effect; a map that defines its own `vehicle::onAttacked` loses the penalty [S] |
| `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj, %healRate, %ammoRate, %reset, %shutdown)`, `Zen::onLeave(%trigger, %obj)` | heal/reload pad logic; triggers with script class `ZenHeal`, `ZenAmmo`, `ZenAll` are already wired. So are twelve pads with a power generator: `<Color>Heal`, `<Color>Ammo`, `<Color>Zen` for `Yellow`, `Blue`, `Red`, `Purple` (`YellowHeal::trigger::onEnter` ... `PurpleZen::structure::onDestroyed`). Give the trigger that script class; give a structure (the generator) the same script class, and when it is destroyed `bigExplosion()` plays and that colour's rate is divided: `$<color>HealRate` (200) by `$damagedHealDenominator` (2), `$<color>AmmoRate` (25) by `$damagedAmmoDenominator` (5), `$<color>ZenHealRate` (1000) and `$<color>ZenAmmoRate` (40) by the same two; ammo pads wait `$padWaitTime` (40), Zen pads `$zenWaitTime` (70) [S]. Dynamix's set-up, in Dynamix's `STDLIBIN.DOC`, "Multiplayer Standard Library" (Ryan R. Phay, 1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`): the pad shape from the stock levels (heal: a red cross; ammo: a bullseye; Zen: the Starsiege bitmap), a trigger at the same place, 40 40 40, collisions with projectiles off, contact rate 1 (Zen), 0.25 (Heal), 2 (Ammo); generators named `<Color>ZenGenerator` and so on, short name `IDMULT_ZEN_POWER`, `IDMULT_HEAL_POWER` or `IDMULT_AMMO_POWER`, sustainable damage 25,000; one script class per trigger in a level (in the code each colour's rate is one `$global`, shared by every trigger of that class); the colour is not a team's: any player can use any pad [S]. An object has one script class, so a generator given another class for a game mode's own handlers is no longer linked to its pad: Overrun's base generators, given class `target`, lost the stock rate cut (`OVStdLib.cs` 3.5's `target::structure::onDestroyed` divides no rate; Orogogus, tJY forum, 2000) [S, C] |
| `desertSounds()`, `iceSounds()`, `marsSounds()`, `moonSounds()`, `mercurySounds()`, `venusSounds()`, `europaSounds()`, `titanSounds()`, `plutoSounds()`, `temperateSounds()`, `windSounds()`, `stormSounds()` | ambient sound sets |
| `checkDistance(%obj1, %obj2, %distance, %callback, %time)` | polling helper: calls `%callback()` whenever the two are within `%distance`; it never stops by itself. In a run it and `checkBoundary(enter, …)` called back at every 5 s check while the objects stayed in range (12 calls in 60 s), and a second `checkDistance` with the same callback doubled the calls [R, 1.004 and 1.000]: the callback must guard itself with a flag |
| `missionLog(...)`, `dbecho(level, ...)` | logging |
| `getPlayerScore(%p)`, `getTeamScore(%t)`, `initScoreBoard()`, `setRules()` | defined by the game-type library; the scoreboard reads `$ScoreBoard::PlayerColumnHeaderN` / `$ScoreBoard::PlayerColumnFunctionN` |

### 7.1 Campaign and cinematic idioms [S]

- **Nav markers.** At its start a stock mission sets every marker it does not want shown: `training_fns.cs`'s `disableAllNavPoints()` in `onSPClientInit()`, the `initNavPoints()` of `HB3.cs` (`setNavMarker($navBravo, false);` and the rest) and `CC1.cs`, `ca3.cs`'s `initPlayer()`; a marker placed in the `.mis` reads back its loaded state before any call (`getNavMarkerStatus()` true for one the
  `.mis` has on, false for one it has off), yet the HUD drew no label before the script's
  `setNavMarker(marker, true, -1)` [R, 1.003r, lab GenCampaignSP (k)]; in multiplayer `setNavMarker(marker, true, %vehicle)` drew no label either, and the player's N key (which selects the next nav point) drew it with or without the call [R, retail 1.000 server, 1.003r client]: the label is drawn for the selected marker, and the `-1` selects it as N does (stock `selectNavMarker()` is `setNavMarker(%marker, True, -1);`, `CB1.cs` calls `enableNavMarker()` then `selectNavMarker()`) [S],
  so set each one.
  `setNavMarker(marker, true|false)` switches a marker on or off;
  `setNavMarker(marker, true, -1)` also selects it as the player's current nav point. The mission
  library wraps these as `enableNavMarker(%marker)`, `disableNavMarker(%marker)` and
  `selectNavMarker(%marker)`. `getNavMarkerStatus(marker)` reads the state.
- **Order menu entries.** `addGeneralOrder(label, "code();")` adds a line to the player's command
  menu that runs the code when chosen; `removeGeneralOrder(label)` takes it away.
  `addSquadOrder(label, "code();")` does the same for squad-mate orders. When a squad order
  runs, the engine has set `$Order::Recipient` (and the library reads `$Order::Target`), so
  handlers look like `orderSquadMate($Order::Recipient, Attack, $Order::Target);`.
  `forceCommandPopup()` opens the menu. Labels are starred tags (`*IDSTR_ORDER_…`).
- **The player's squad** is the named set `PlayerSquad` (`PlayerSquad\Player`,
  `PlayerSquad\squadmate1`…`3`); `order(PlayerSquad, Formation, delta)` and
  `Pick(PlayerSquad)` use it. `squawkEnabled(mate, bool)` mutes a squad mate's radio.
- **Formations.** `newFormation(name, x,y,z, x,y,z, …)` gives one offset per slot. The stock
  pattern is three calls: `order(leader, MakeLeader, true);`, `order(leader, Speed, Low);`, then
  `order(groupPath, Formation, name);` on the whole group. `datFormation.cs` predefines
  `Att0`…`Att8`, `Delta`, `Pickup` and `SingleFile`.
- **Cinematics** (`cin_*.cs`): `onMissionPreLoad()` calls `preLoadFile(...)`; `onCinematicStart()`
  sets the scene (`setWidescreen(true)`, `setStarsVisibility`, `setSkyMaterialListTag`) and starts
  a camera path with `focusCamera(splineCamera, path1);`. Each waypoint then fires
  `path1::camera::waypointN(%this)`, where the script schedules fades, sounds, animations and
  the next `focusCamera`. Other camera commands: `setFlybyCamera`, `setOrbitCamera`,
  `setTowerCamera`, `setDominantCamera`, `setPlayerCamera`, `cameraLockFocus`. On a dedicated server, `setFlybyCamera(%v, -15, 0, 15)` (the M.I.B. RACE maps' winner camera) moved the one joined client's view to an outside camera close on `%v`, its own vehicle or another (a held AI Herc, as Dolf Kooz's `assasination.cs` does), with no HUD; `setPlayerCamera()` put it back in the cockpit; each returned `False` (no return value) [R, retail 1.000 server, 1.003r client, lab FlybyRemote]. Not run: two clients joined (whose view moves), driving during the fly-by.
- **Campaign inventory.** A mission's `win()` calls the library's `updatePlanetInventory(key)` (the key a bare word, the mission's name: `updatePlanetInventory(ha1);`; the function is one `if(%key == ...)` block per stock mission, so a key with no block of its own grants nothing),
  which grants rewards with `inventoryVehicleAdjust(planet, vehicleId, n)`,
  `inventoryWeaponAdjust(-1, weaponId, n)` and `inventoryComponentAdjust(planet, componentId, n)`
  (`-1` means the player's own stash). These work only with a saved game loaded.
- **`$mission::` variables go on to the next mission and into the save** [E, a reading of retail 1.000; R, below]: at
  the debrief's accept the engine keeps every
  `$mission::*` variable (`exportVariables`; the save writes the list as `u32 n; n x (name, value)` after the campaign
  block); when the single-player main screen comes up, just before the next mission's script runs, it runs
  `deleteVariables("$mission::*");` and sets the kept ones again (`importVariables`). A value set up to the debrief
  reaches the next mission and the save; a save made before the debrief carries the previous export. No console command
  reaches the list. Stock `cb3.cs` counts in one: `$mission::suppliesDestroyed = 0;` at the start,
  `$mission::suppliesDestroyed++;` in `convoy::vehicle::onDestroyed()` [S]. Runs: straight on through the campaign
  screen, a `$mission::` value and a plain `$global` set in one mission were there in the next (also with
  `scrambleNextMission`, and in a mission that named itself as next); `$playerNum.x` was empty, the player's number the
  same, 2049 [R, retail 1.000, lab GenCampaignSP (b), (c), (f), (l)]. After a save on the campaign screen, a restart and a
  load, the `$mission::` value was there and the plain `$global` empty; the save holds the pair `$mission::claude_gc`,
  `7` and no other variable (the save file read to its last byte) [R, 1.003r, (h)]. A save made inside a mission by
  the console command `gameSave("name")` (returned `True`; no script of the corpus calls it) held the campaign as the
  mission began (0 pairs, that mission current) and its load started that mission again [R, 1.003r, (l)]. Made in the second mission, 2 s after that mission set `$mission::claude_gc = 8`, the save held the pair as the previous debrief had left it (`7`) and the second mission as current; its load started that mission, which read `7` [R, 1.003r, lab SaveSecond]: a save made inside a mission keeps the `$mission::` values as they stood when the mission began, not what the mission has set since.
- **The next mission** [E, same source]: at the debrief's accept the engine copies from the live `MissionBriefInfo`
  block (not a copy made at load) `nextMission` into the campaign's `curMission`, and `scrambleNextMission`,
  `endCinematicRec`/`endCinematicSmk` and `dateOnMissionEnd` beside it; the main screen then prints `loading mission:
  <name>` and runs `exec($temp);` with that name. `scrambleNextMission` set sends the Omniweb screen's continue to the
  scramble screen instead of the main one. The `Campaign` block's fields are `name`, `usePlanetInv`, `scanX`,
  `encyclopedia`, `curMission`, `curDate`, `techLevel`, `playerTeam`, `playerRace`, `cinematicRec`, `cinematicSmk`,
  `campaignEndSmk`: no `nextMission`, so stock `stdlib.cs`'s `loadSinglePlayMission()` (`campaignInfo.nextMission =
  %mission;`) writes a field the engine never reads; the console command `loadSinglePlayMission` is registered but does
  nothing on retail 1.000 (returns `"true"`). Runs [R, retail 1.000, lab GenCampaignSP (d)-(g)]: `missionData.nextMission
  = "gcc";` written 5 s before the end sent the campaign to gcc, not the block's gcb (`MissionBriefEcho()` printed
  `NextMission: gcc` after the write; `CampaignEcho()` `Next Mission: gca` before and after); `campaignInfo.nextMission =
  "gcc";` printed `object: "campaignInfo" does not have a field: "nextMission"` and the block's gcb came; a block naming
  its own mission (`nextMission = "gca";`) loaded it again; a brief block's fields took `$globals` the previous mission
  set (`title = $claude_gcTitle;`), and `missionObjective1.shortTxt` written in `onSPClientInit()` showed in the
  debriefing.
- **A campaign of one's own** is listed in NEW GAME's CAMPAIGN list by its folder's name (`ClaudeGC`), not the block's
  `name = "Claude GC"`; START is greyed until BRIEFING has been opened [R, retail 1.000, lab GenCampaignSP (a)]. The sim
  clock runs on from one mission to the next (101.9 at gca's debrief, 155.0 at gcb's join).
- **`campaign.cs`** [E, same source]: starting a campaign execs `campaign\<name>\campaign.cs` (training:
  `training\campaign.cs`), which must define exactly one `Campaign` object, or the game prints "multiple Campaign defin..." or
  "missing Campaign defini...".
- **Speaker helper.** Missions define `actorTalks(%id, %tag, %wav)` as
  `say(0, %id, *(%tag), %wav);` and call `killChannel(%id)` when that actor dies.

## 8. Patterns

**Respawning AI** (the handler keeps the library's death handling by calling the same helpers):
The order is given in `onMissionStart()` itself, with no `schedule()`: stock `WAR_Martian_Standoff.cs` does so (`order( $yellowHerc1, guard, $yellowHerc1Path );`) [S], and so do 91 other scripts of the corpus [C]; a vehicle or nav marker made in the same tick: section 5, the `newObject` row (orders given in the same instant; a marker just made).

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

The wreck's delay is the script's choice: 5 s in about 200 corpus files, 1 s in Rock's `RocksTurkeys.cs`
(`RocksTurkeyDown()`), `$respawnDealNoHq + 10` s in stock `WAR_Martian_Standoff.cs` (`trevorsCloneVehicle()`) [S, C].
`cloneVehicle` needs the game's `Temp` folder (section 5). The clone is a script-made vehicle: unless it is in
MissionGroup or deleted it survives every mission change (section 11) [R].

**Trigger with a per-player message** (the trigger's script class in the editor is `gateWarn`):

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

**Per-player state and a self-rescheduling timer**:

```
function player::onAdd(%player)
{
   %player.visits = 0;
}

function startCountdown(%seconds)
{
   $countdown = %seconds;
   setHudTimer(%seconds, -1, "Reinforcements", 1, 0);
   schedule("tickCountdown();", 1);
}

function tickCountdown()
{
   $countdown = $countdown - 1;
   if ($countdown <= 0)
   {
      say(0, 1, "Reinforcements have arrived.");
      return;
   }
   schedule("tickCountdown();", 1);
}
```

**An AI wingman for each player** [C] (Orogogus, tJY forum "Notes on AI profiles", 2000): `vehicle::onAdd` (players
only) schedules `cloneVehicle` of the player's vehicle, `setPilotId`, `redrop`, `setHercOwner(%herc, %vehicleId)` and
`order(%herc, guard, %vehicleId)`, the pair linked by `%vehicleId.wingman` and `%herc.leader`; the player orders it
through server functions `remoteAttackOrder(%playerId)` (`order(%wingman, Attack, getCurrentTargetID(%vehicle))`),
`remoteGuardOrder`, and toggles of `HoldFire`, `HoldPosition`, `cloak`, reached by the player's own key binds
(`bindCommand(keyboard0, break, control, "a", TO, "remoteEval(2048, AttackOrder);", None);`); the pilot answers with
the text in its block's `CR1` field (section 6). The whole: the skill's `patterns.md` 11.

**A new target for every AI whose target was destroyed** [C] (Dolf Kooz's MP Campaigns maps, `Boot Camp.cs` and 59
more): `vehicle::onMessage()` returns for a player's vehicle (`playerManager::vehicleIdToPlayerNum(%this) != 0`),
then `%target = pickPlayer (); order (%this, attack, %target);`; his `pickPlayer()` tries up to 100 random player
numbers for a vehicle that is not `""` and not `isGroupDestroyed()`, and returns 0 when there is none. He does not
test `%message`; Orogogus's `Overrun.cs`, `OVStdLib.cs` and stock `CC3.cs` test `"TargetDestroyed"`. `order(x, attack,
0)` is also given on purpose (Gen. Raven's C&D turret groups, Dynamix's Nov 1998 beta `HA4.cs`); under
it an AI kept firing and took its earlier `Attack` target again [R, 1.000 server; `starsiege-ai-pilots` section 4]. With its target gone an AI resumes its standing order (a `Guard`) or, with none, waits: what a handler orders when no player is alive depends on the game mode. Both functions whole: the skill's `patterns.md` 12.

**A vehicle that does not die** [S, C]: no command of the command list makes a vehicle invincible (the mission
editor's "Indestructible:" box is a static shape's, `IDITG_SSP_INDESTRUCTIBLE`); the scripts heal it in
`vehicle::onAttacked()`, which runs for each hit. Stock `HE3.cs`: `if( %this == getObjectId( $caanon ) ) {
healObject( getObjectId( $caanon ), 5000 ); }` ("Caanon is indestructible in this mission"); Gen. Raven [M.I.B.]'s
C&D maps give 10 s of spawn protection (`vehicle::onadd()` sets `%player.invincible = true;` and schedules its reset;
`vehicle::onattacked()` does `healObject(%attacked,99999);` while it is set: "Total invincibility instead of 4 heals
per second", his `C&D Revision.txt`); the `RACE_` maps heal every hit before the start. D.I Juice's duel script
(`DUELS_2.cs`) does it the other way: a player who hits anyone but the one he paired with by scanning is destroyed
(`healObject(%attacker,-50000);`). Such a handler replaces `multiplayerStdLib.cs`'s team-hitting penalty unless it is
copied from the chain. The heal is in place before the hit's damage: the handler reads the vehicle as before the hit,
and the destroying hit calls it first, then `vehicle::onDestroyed()`, in one tick; an Olympian at 9% armor healed with
`healObject(%this, 50000)` at every hit lived through 81 hits, two not healed died at their 9th and 15th [R, retail
1.000 dedicated server, 1.003r client, lab HealOnHit]. The whole: the skill's `patterns.md` 13.

**Acting at a path's end** [S, C]: a `Guard` order on a group of path markers is patrolled in a loop, back to the first
marker after the last (the M.I.B. tutorial, chapter 8), and no event marks the end. `vehicle::onArrived(%who, %where)`
runs at each marker, so the scripts compare `%where` with the last marker's id and the vehicle with the AI's, then give a
new order: stock `HA3.cs`, `if( %who == getObjectId( $olympian ) && %where == getObjectId(
"MissionGroup/olympianPath/endMmarker" ) ) { order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" ); order(
$olympian, HoldPosition, True ); }`; `CB4.cs` (`escapeMarker`); the community's `DefendSaThauri.cs` (`$guardlast`, then
a `Guard` on that marker alone), `rescue.cs`, `santagoad.cs`, `ab4.cs`. The other way, one marker ordered at a time, the
next given at each arrival (stock `CC3.cs`, the community's `cin_gl0.cs`). A `vehicle::` callback runs for every vehicle, a player's
too: stock `HA5.cs` tests the player's own vehicle in the handler (`%who == $playerId`), so a handler meant for one AI
names it. The whole: the skill's `patterns.md` 14.

**A squad of AI** [S, C]: Dynamix's campaign keeps a squad as a `.mis` group with its leader in a dot-operator
variable on it (`$patrol1.lead`, stock `HC2.cs`); `order($patrol1.lead, MakeLeader, true);`, `Formation`, `HoldFire`,
`Speed` to the group, and every move or attack order to the leader alone (`order($patrol1.lead, Attack,
pick(playerSquad) );` from `cybrid::vehicle::onAttacked()`). `vehicle::onNewLeader(%this)` takes `getGroup(%this)`,
keeps `%group.lead = %this;`, gives the formation again and orders the new leader (`HC2.cs`, `CC1.cs`, `HB3.cs`),
returning while `$missionStart` is not set; `CC3.cs` instead picks the next leader in `vehicle::onDestroyed()` ("//
designate a new leader if the original one is destroyed"). The community writes the same: Com. Sentinal's
`Defend_Alexandria.cs`, Louie McCrady's `TDM_TO_YOUR_KNEES.cs` (and `setPilotId("MissionGroup",28);`, "// Make all
pilots Reapers": a group path to `setPilotId()` in four maps, none stock), Mercs Inc.'s `MI_SandD_StdLib.cs` (squads
made by script: a `SimGroup` in `MissionCleanup`, the first Herc made leader, `formation, delta` on the group's id; a
player's drones also in slots, `%player.MIDrone[%j]`). Stock (`training4.cs` `BadAssHerc1::vehicle::onTargeted`) and
Rock (`RocksTurkeys.cs`, `RocksTurkeyOnTargeted()`) re-order an AI from `vehicle::onTargeted` by who targets whom.
Not run: whether the engine names a new leader when the leader is destroyed, whether the members take the leader's
target, whether a group path to `setPilotId()` reaches each member (lab SquadLead). The whole: the skill's
`patterns.md` 15.

**How server mods edited the stock libraries** [C] (edited copies of `DMstdLib.cs`, `CTFstdLib.cs` and `console.cs`
compared with stock): most changed one function or added one line and shipped the library as a loose copy, which
replaces the stock one. qban01 ([OF] Pincushion) puts `if(!Qcheck(%this)) return;` first in `player::onAdd`; Sentinal
Mod v1.4 adds `order(%this, guard, 0);` to `vehicle::onAdd` so flyers take off at the spawn; atrscoring rewrites only
`getPlayerScore`/`getTeamScore` (kills / (deaths + 1) × 100); spoonherc, atrscoring and ssvote end the library with an
`exec` of their own file, so its definitions win (ssvote also takes `player::onAdd` and `vehicle::onAdd` out of the
library and defines them there). Rock's Server Admin Package adds only `exec("RocksStuff\\RocksDMlib.cs");` at the
bottom of `DMstdLib.cs` (`RocksCTFlib.cs` in `CTFstdLib.cs`): the stock callbacks with one call each into the package,
which marks a mission's start at the first `player::onAdd` or `vehicle::onAdd` because the map's `onMissionLoad`
would replace its own. His dedicated server ran under `Launch.exe infiniteSpawn starsiege -s <server file>` and his
scripts restart it with `quit();` (`SERVERS_AND_LIFECYCLE.md`, section 7). Mods start from `console.cs`: a launch switch on `$cargv1` (`-PPcampaign`,
`-sentmod`), or their own volume mounted with `newObject(name, SimVolume, "file.vol")` (DarkLord).

**Menus and files** [R, 1.004]: the **Create Game**
screen (Multiplayer → Create Game) lists the `Multiplayer` folder when it is entered, so a new map
appears in its Mission list after backing out of Create Game and entering it again. **But the
game can only read a file that is in its resource index**, and that index is rebuilt only when
the main menu's Multiplayer button is pressed, at start-up, or by typing `appendSearchPath();` in the console [E, 1.004].
`exec` asks the index, with no fallback to the disk [E], and
prints `exec: invalid script file <name>.` when the file is not in it; the mission's `.mis` then
fails with `loadObject: Error reading file`, and entering that empty world froze the game twice
[R, 1.004]. So after adding or changing a map file: back out to the **main menu** and press
Multiplayer again (or type `appendSearchPath();`), then pick the map. The same holds for a file a script writes
during a run: `fileWrite` made it and `isFile` was `True`, yet `exec` printed `exec: invalid script file`; after
`appendSearchPath()` it loaded on 1.003r, while on retail 1.000 `appendSearchPath()` returned `False` and the file
stayed unfound (the command came with the 1.004 Action Pack) [R, 1.003r and 1.000]. `isFile(name)` returns `True` or `False`, takes the path from the game folder (`\\` or `/`, any letter case) and does not search: `isFile("Olympian.fvh")` was `False` for a file only in `Vehicles\`, which `loadObject()` found by that bare name [R, 1.003r and 1.000]. A file that was on the disc at the
start was found by `exec()` after an `export()` into it in the same run [R, 1.000]: a script's state file is shipped
with its starting values (Orogogus's Mercenaries, Inc. ships `MercsIncPlayerList.cs` so, and reads it back with
`exec()` at each load of its lobby map [C]). **The round trip ran** in Mercenaries, Inc.'s form (`export("$claude_stPlace", "multiplayer\\claude_state.cs", overwrite);`, then one `fileWrite(file, append, "$claude_st = " @ $claude_st @ ";")` per value, a text value with escaped quotes; the file shipped with `$claude_st = 1;`): `exec("claude_state.cs")` read the new text in the same run, at the next mission and after a restart of the same folder; the path written with `multiplayer\\` and the bare name given to `exec()` were one file, in `multiplayer\`; the lines came out with CR LF ends [R, retail 1.000, lab StateFile]. The two ways to add a value differ only in the quoting: `export("$exactName", file, true)` adds the line with the value quoted for you (stock `stdlib.cs`'s second call is the form); `fileWrite(file, append, ...)` writes the text as given, so a text value needs its quotes written as `\"` (as the StateFile run did). `export(pattern, file)`
starts the file anew unless its third argument is `true` (none, `append`, `false`, `overwrite`: only the new lines are
left); it writes one assignment per line with the value in quotes, and a character whose hex code has a digit A to F
wrong (`\xA9` as `\xK9`), at which `exec()` of the file stops with a syntax error [R, 1.004 and 1.000; lab ExportHex].
`export("*", file)` wrote every variable a client in play held, 736 lines, and `export("$ConsoleWorld::*", file)` three;
a pattern that matches nothing writes nothing and still returns `True` [R, retail 1.000 client]. The pattern may be one exact name with no `*`: the corpus's commonest first argument is `"$MIplaceHolder"` (Mercenaries, Inc., 41 calls) [C], and `export("$claudeEx1", file)` wrote that one line, `$claudeEx1 = "plain";` [R, 1.004 and 1.000]. The `$` is left off in Starsiege Nova's `export("client::*", "playerPrefs.cs");` and `export("pref::*", "defaultPrefs.cs");` and in PlagueDog's `Export("RV_*","RVCSettings.cs");` [C].
`appendSearchPath()` re-applies
`$consoleWorld::appendedSearchPath`; setting `$consoleWorld::defaultSearchPath` rebuilds the index too [E]; the mission editor calls
`appendSearchPath()` after writing new files for the same reason. Picking a map in its Mission list runs that map's `.cs` at once (before any server
exists), after the game clears the previous choice with `deleteVariables("$server::*")` and empty
`setDefaultMissionOptions` / `setDefaultMissionItems`, then calls those two functions [R, 1.004, from
`console.log`]. Other globals and functions from a previously picked map stay defined. A new map
is a `.mis` and a `.cs` of its own name; **never change or copy a `.ted.vol`**:
the `.mis` points to the retail `.ted.vol` it was made from, unless the map comes from a
downloaded map or mod that brings its own. A client whose copy of the map's `.ted.vol` differs from the server's by a single byte cannot join: it is shown an ERROR box, `Could not verify Terrain: <map>.ted.dtf`, and is back in the shell; the server logs `player::onAdd` then `player::onRemove`, no `onMissionStart`; neither console carries the text; the server alone loads the changed file and says nothing [R, retail 1.000 server, 1.003r client]. **The terrain is the `.ted.vol`; the `.mis` only points
to it and holds the default objects**: drop points, bases, triggers, pads. So the ground (heights, what
`getTerrainHeight` reads) comes with the `.ted.vol`, and a server needs that file for the map;
the planet's `Terrain\*.Sim.vol` that the `.mis` also names is a separate file, not the terrain: it holds what every
mission on that planet shares, such as textures and sky, and a map's `.ted.vol` is generated from it and holds that map's
own terrain. **A dedicated server does need it** [R, 1.003r, `Starsiege.exe -s`, DM_Impact]: with `Terrain\Europa.Sim.vol` set aside the server started but printed `Failed to registerObject of type: SimVolume (terrainVol)` and `Failed to registerObject of type: SimTerrain (terrain)` after the map script; with only that file put back, the same start printed neither. So a server folder needs the `.mis`, the `.cs`, the `.ted.vol` and the planet's `.Sim.vol`. An object of the `.mis` is what its record says: a stock building (a `StaticInterior`) whose record was edited to name another stock `.dis` loaded at its place and was drawn as that `.dis`; its team edited from 0 to 1 changed nothing a deathmatch player saw (radar included), and `getTeam` read `Neutral` both times [R, 1.000 server, 1.003r client; team play and AI not run]. An unchanged copy of a retail `.mis` under a new name,
with a new `.cs`, appears in the list as a new map [R, 1.004]. Left untouched at the main menu, the game
plays the `.rec` files in the `Recordings` folder by itself (attract mode). `$pref::RecPlayTimeOut` sets the wait in seconds: set to 10 by a line run at the end of the game's `console.cs` (after `autoexec.cs`, before the main menu), the 1.003r client played the first recording of the folder (the first line of the SELECT RECORDING list, which looks like name order, letter case aside: a reading, not tested) about 10 s after the main menu, at 20 about 20 s; unset, it stayed at the main menu past 50 s; with no `.rec` in the folder nothing played. Set by a line in `autoexec.cs` (below its `exec( "defaultPrefs.cs" );`) it started the first recording the same way; when that recording ended the client went to the SELECT RECORDING screen with the next recording by name marked, and played it; after the second, the last of two, the play view stayed as one still picture to the end of the run at 200 s [R, a retail 1.000 client alone]. Before the play the exe issues `exec($tempVar);` (`exec: invalid script file recordings\<name>.cs`: it looks for a `.cs` of the recording's name beside it; a reading, not tested). On the SELECT RECORDING screen `$pref::NextRecordingTimeOut` is the wait in seconds before the marked recording starts (5, unset and 40 played in that order: unset acts as about 15 s) [R, a 1.003r client alone]. No stock script sets either pref. `$playOldRecording` decides whether a recording of another version plays: the four shipped recordings say `V 000.305r`; with it false, set by a line run after stock `console.cs` (which sets it true at every start without `-s`), a 1.000 client printed `obsolete recording (V 000.305r, current is V 001.000r)` and went back to the menu, nothing played; true, `war!.rec` played; a recording made on 1.000 (`V 001.000r`) played with it false [R, a retail 1.000 client alone]. Where a client sets these: a line in `autoexec.cs` below its `exec("defaultPrefs.cs");` comes after stock `console.cs` sets `$playOldRecording = true;` (`autoexec.cs` is run later, after `datLoad.cs`) and no later stock line sets either value [S; the runs used a file run at the end of `console.cs`, not `autoexec.cs`].


**Testing** [C]: enable the console, pick the map on the Create Game screen and open the console
with `~`; a load problem shows as `Line: N - SYNTAX ERROR.` Only the first error in a file is
reported, so fix and reload until it is clean. `echo()` / `dbecho()` output appears in the same
console. `$Console::logMode = 1;` writes the console to `console.log` in the game folder (it appends across
launches; set at the top of a loose `console.cs` it logs from the first script) [R, 1.004, 2026-11-19], which lets
a test run be read back from a file. Stock `console.cs` sets `$Console::History = 150;`, `$Console::Prompt = "% ";`
and `$Console::LastLineTimeout = 3000;` for a command-line server, and `$Console::LastLineTimeout = 0;` near the end
of every start-up [S]; by its name the time the newest console line stays on the screen (not run). An AI test needs
one player's drop-in per mission (section 11).

**Checking before a run.** `cs_lint.py` (its manual: `CS_LINT.md`; every finding ends with its rule's name in
brackets, `--rules` lists the rules, `--disable NAME` leaves one out) reports syntax errors, unknown commands, wrong argument
counts (for the 341 commands whose range is known), bad `order` keywords, callback names the
engine never calls, and, given the map's `.mis` file (`--mis` or `--mis-dir`), any complete
`"MissionGroup/..."` path that is not in the mission. `mis_tree.py file.mis` lists a mission's
object paths, so scripts can be written against the real names.

## 9. Checklist before delivering a script

1. Every statement ends with `;` — including `};` after a data block. A function's closing `}`
   takes **no** `;` (a lone `;` is a syntax error, which then drops the rest of the file). Every stock and all but one community `Pilot` block (2,112 in the corpus) closes with `};` [S, C]; A block closed with `}` alone is a syntax error on the line after it that loses the block itself and the rest of the file (a pilot on its id read the vehicle's name), as `cs_lint.py` reports [R, 1.000].
2. Braces and parentheses balance; no `/* */`; no `.5`; no `++%i`; `for` has all three parts.
3. Callback names use `::`, are spelt exactly as in section 4, and take the listed arguments.
4. No function is named like an engine command or starts with `ID`, unless overriding on purpose.
5. Every called name is an engine command, a stock library function that the script `exec`s, or
   a function defined in the script.
6. `%locals` are not used inside `schedule()` text; every `%local` that is read was set in its function.
7. Conditions use `==`, not `=`.
8. String comparisons match case exactly; team comparisons use `*IDSTR_TEAM_…`.
9. Player numbers and vehicle ids are converted before use; AI vehicles (player number 0) are
   handled.
10. `order()` keywords are from section 6, booleans are `true`/`false` (never `1`/`0`), speeds `low|medium|high`;
    the value printed for `order()` or `setPilotId()` is not tested (there is none).
11. A script that redefines a callback has looked at its chain: the function is a copy of the last definition on the
    chain under a comment that says where it is from, then a blank line and the additions.
12. Every vehicle the script makes (`newObject`, `cloneVehicle`, `loadObject`) has a valid class and id (a wrong one
    ends the server), a Pilot id of a default pilot (0, 16-24) or of a block of its own (28 or more), never 1-15, is placed above the ground or `reDrop`'d, and is either moved into
    MissionGroup (`addToSet`) or deleted when dead or in `onMissionEnd()`: otherwise it survives every mission
    change [C; R, 1.003r and 1.000]. So does a shape it makes (`newObject` StaticShape or StaticInterior) [C]: put
    them in a group of the map's own (`patterns.md` 10). Self-rescheduling functions stop when the mission ends.
13. Paths match the mission's object tree exactly, with `\\` doubled inside quotes; objects are named by id or full
    path, not by a bare name (it reaches only an object still at the root), and `getTeam` gets the id.

Mistakes found in the shipped game scripts, for calibration: misspelt commands (`killChanel`,
`dbehco`, `iSafe`), a misspelt order (`HoldPosision`), `Speed` values `meduim` and `slow`,
`Formation` and `ShutDown` orders with no value, a single-colon handler name
(`…::vehicle:onAttacked`), `if (x.status = …)`, `%local` inside scheduled text, and a commented-out
`function` line that left its `{ … }` body behind and cut off the rest of the file.

## 10. Engine command names (gameplay subset)

These 244 names are registered by the 1.004 executable [E] (editor, GUI, input, video and data-table
commands are left out; the full 763 are in `cs_command_reference.csv`). A name that is neither
here, nor a stock library function, nor defined in the script should be treated as unverified.

`activateObject`, `addComponentToPlanetSalvage`, `addComponentToStashSalvage`, `addGeneralOrder`, `addSquadOrder`, `addToSet`, `addWeaponToPlanetSalvage`, `addWeaponToStashSalvage`, `allowComponent`, `allowVehicle`, `allowWeapon`, `ban`, `cameraLockFocus`, `cdAudioCycle`, `cdAudioFadeStop`, `cdAudioGetVolume`, `cdAudioNew`, `cdAudioStop`, `cdAudioStoponEndCurTrack`, `cloneVehicle`, `cls`, `combatCamera`, `componentIsInPlanetInventory`, `connect`, `convertSpaces`, `createServer`, `cycleCamera`, `damage`, `damageArea`, `damageObject`, `dataRelease`, `dataRetrieve`, `dataStore`, `dbecho`, `deactivateObject`, `debug`, `deleteClient`, `deleteFunctions`, `deleteObject`, `deleteServer`, `deleteVariables`, `disconnect`, `dist`, `drop`, `dropPod`, `dumpDamage`, `echo`, `eval`, `exec`, `export`, `exportFunctions`, `fadeEvent`, `ffEvent`, `fileWrite`, `floor`, `flybyCamera`, `focus`, `focusCamera`, `focusClient`, `focusServer`, `forceCommandPopup`, `forceFrameRender`, `forceScope`, `forceToDebrief`, `fov`, `freeLookCamera`, `getComponentCount`, `getComponentId`, `getConnectedClient`, `getConnection`, `getCurrentTargetID`, `getCurrentTime`, `getDate`, `getDeaths`, `getDistance`, `getFancyDeathMessage`, `getGroup`, `getGroupDistance`, `getHUDName`, `getKills`, `GetLeader`, `getMarkerName`, `getName`, `getNavMarkerStatus`, `getNextObject`, `getObjectId`, `getObjectName`, `getPathOf`, `getPing`, `getPlanet`, `getPosition`, `getShieldDirStr`, `getSimTime`, `getSquad`, `getTargetId`, `getTeam`, `getTeamAvgPing`, `getTeamBitsFromColor`, `getTeamColorFromBits`, `getTeamDeaths`, `getTeamKills`, `getTeamNameFromTeamId`, `getTerrainHeight`, `getTime`, `getVehicleHUDName`, `getVehicleName`, `getVehicleNavMarkerId`, `getVehicleNavMarkerLocation`, `getVehicleTechBase`, `getWeaponCount`, `getWeaponId`, `healObject`, `ignorePlayer`, `initializeServer`, `inventoryComponentAdjust`, `inventoryComponentSet`, `inventoryList`, `inventoryPilotSet`, `inventoryVehicleAdjust`, `inventoryVehicleSet`, `inventoryWeaponAdjust`, `inventoryWeaponSet`, `isCloaked`, `isEqualIP`, `isFile`, `isGroupDestroyed`, `isMember`, `isMultiplayer`, `isObject`, `isSafe`, `isShutdown`, `joinServer`, `killChannel`, `loadExplosionTables`, `loadMissionSoundVolume`, `loadObject`, `loadSinglePlayMission`, `localNavIgnoreEverything`, `localNavIgnoreObject`, `missionEndConditionMet`, `missionObjStatus`, `nightVision`, `notifyMissionEnd`, `objectsWithinRadius`, `orbitCamera`, `orbitPlayer`, `order`, `orderSquadMate`, `Pick`, `PickStaticShape`, `PickVehicle`, `playAnimSequence`, `playDemo`, `PlayerDropNavMarker`, `playerFocusCamera`, `playerList`, `playerManager::getPlayer`, `playerManager::getPlayerCount`, `playerManager::getPlayerNum`, `playerManager::playerNumToVehicleId`, `playerManager::vehicleIdToPlayerNum`, `players`, `playSound`, `playVoice`, `preLoad`, `preLoadDTS`, `PreLoadExplosionTables`, `preLoadFile`, `preLoadMaterialList`, `purgeDebris`, `purgeResources`, `quit`, `randomfloat`, `randomInt`, `record`, `redrop`, `reloadObject`, `remoteEval`, `removeGeneralOrder`, `removeSquadOrder`, `renameObject`, `resetGhostManager`, `resetLastHitBy`, `resetPlayerManager`, `resetSimTimer`, `say`, `say3D`, `schedule`, `sensorMode`, `serverInitScoreBoard`, `serverResetScores`, `setAnimSequence`, `setChannel`, `setCombatCamera`, `setDominantCamera`, `setDropPodParams`, `setFlybyCamera`, `setGameInfo`, `setHercOwner`, `setHostile`, `setHudChatDisplayType`, `setHudLabel`, `setHudMapViewOffset`, `setHudTimer`, `setNavMarker`, `setObjectId`, `setOrbitCamera`, `setPilotId`, `setPlayerCamera`, `setPosition`, `setShapeVisibility`, `setSkyMaterialListTag`, `setStarsVisibility`, `setStaticShapeLongName`, `setStaticShapeShortName`, `setTeam`, `setTowerCamera`, `setTurretOwner`, `setVehicleRadarVisible`, `setVehicleSpecialIdentity`, `setWidescreen`, `smoothCameraPath`, `snow`, `sqrt`, `SquadVictoryYell`, `squawkChatEnabled`, `squawkEnabled`, `stopAnimSequence`, `stopPlayerVehicle`, `storeObject`, `strAlign`, `strcat`, `strlen`, `tagGetString`, `targetPrimaryCamera`, `targetSecondaryCamera`, `towerCamera`, `trace`, `TRForceToDebrief`, `TRMissionObjStatus`, `unfocus`, `unFocusCamera`, `violate`, `warpObject`

<!-- SKILL-END -->

## 11. Servers and the mission lifecycle

The findings of the game runs [R] are in `SERVERS_AND_LIFECYCLE.md`, one short entry each with its
evidence. The ones that change how a script must be written:

- AI start only when the first player drops in; no script starts them; they then keep running until the next
  mission load, players or not.
- Every vehicle a script makes survives every mission change unless the script removes it. Move it into MissionGroup
  (`addToSet("MissionGroup", %v);`, stock WAR): that works on every exe. Hunter's loop (delete MissionCleanup's members in
  `onMissionEnd`) only catches vehicles in MissionCleanup: 1.004 and the 2021 exe (1.003r) put every new vehicle there by itself,
  retail 1.000 does not [R] (`SERVERS_AND_LIFECYCLE.md` section 3).
- A `newObject` vehicle starts at 0,0,0, under the ground: `reDrop` it or place it. Its position reads `0,0,0`
  until a tick after it is placed.
- After a mission change a dedicated server's clock races to its uptime; scheduled text fires during the race.
  `getSimTime()` has fractions (to 0.01 s in a scheduled call), `getCurrentTime()` whole seconds [R].
- Some commands work on one side only (`setTeam`, `redrop`, `dropPod`: server; `drop`: client); the `side` column of
  `cs_command_reference.csv` lists them.
- **Cinematic shapes on a dedicated server.** Stock `sound.cs` opens `cinematic.vol` at start-up, but `console.cs` runs `sound.cs` only when the game is not a command-line server, so a dedicated server never opens it [S]. A mission that uses cinematic shapes opens it in its own `.cs`: `newObject(cinematicsVol, SimVolume, "cinematic.vol");` (S, Mission Editor readme; community maps do it [C]).
- A dedicated server needs the `.mis`, the `.cs`, the `.ted.vol` and the planet's `.Sim.vol`; a test server stays
  off the public lists (`$Server::HostPublicGame = false; $ServerHeartBeat = false;`).

## Evidence

Every statement carries the kind of evidence it rests on, strongest first:
- no mark: a rule of the game as an experienced scripter teaches it;
- **[S]** the stock scripts Dynamix shipped (retail 1.000 and the patches);
- **[C]** community scripts and documents, credited by handle;
- **[R]** seen in a game run, with the exe version (1.004 is what players run; 1.003r is the 2021 community exe;
  1.000 is retail). The runs written "retail 1.000" used the 1.000 exe with the 2021 release's data volumes beside it
  (its `gameobjects.vol`, 3273 members, where the 1999 one holds 1207); a result that needs a file only the 1999 volumes
  hold, or only the 2021 ones, says so. A `.mis` can end the server while it loads: in two community maps one
  `StaticShape` each (`Drive_IN.DTS`, `fx_shock_lgT.DTS`) ended retail 1.000 (0xC000008E, a division by zero), alone
  on a flat map too, while other nodes of the same shapes loaded; the difference was one float of the saved record,
  0.0 in the crashing nodes (0.967 and 1.0 in loading ones): set to the other value the map loaded, set to 0.0 a
  loading node ended the server. 38 other shapes with 0.0 there (trees, walls, debris) loaded. What the field is has
  not been identified, nor how the 0.0 got there (a tool that wrote it or a damaged file) [R, 1.000 exe, 2021 volumes];
- **[E]** read in the exe: it explains what the others show and never overrules them.

Where a run or a later check corrected an earlier statement, only the corrected statement is given here.
