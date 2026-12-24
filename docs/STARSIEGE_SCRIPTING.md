# Starsiege `.cs` scripting reference

Scope: the console script language and game commands of **Starsiege retail 1.000–1.004** (Dynamix,
1999) and the 2021 community exe (it prints `V 001.003r`; written 1.003r here). The tag after a statement
says what it rests on, in the order of trust:

1. no mark: a rule of the game as an experienced scripter teaches it. It outranks everything below.
2. **[S]** the stock scripts shipped with the game (293 files: a stock 1.004 install's 276 and the 17 loose files of the retail 1.000 disc that the 1.004 patch rewrote).
3. **[C]** community scripts and documents (the M.I.B. tutorial, Console Stuff, about 3,400 scripts), credited by
   handle.
4. **[R]** seen in a game run, with its exe version (1.004, 1.003r, 1.000).
5. **[E]** a reading of the game executable, with the build read where it was given: it explains, and never overrules 1-4.

**A statement that rests on an exe reading alone says so with [E], the weakest evidence**, and is the one to doubt
first when a working script or a run says otherwise. A tag on a heading, or on the sentence that opens a list or a
table, covers what is under it. This is a reconstruction of behaviour, not original source code.

The builds mostly behave the same, and later builds add commands. Where a run or a reading showed a difference (number
text, section 1.4; `$server::TeamDamage`, section 2.3), the page names each build, and the skills state 1.004's
behaviour; a 1.000-only difference stays here as the run record.

**Commands retail 1.000 lacks or has alone.** 79 commands of `cs_command_reference.csv` (column `retail_1000`) are not
in retail 1.000, every `ME::`, `LS::` and `Popup::` command among them. Each one called on 1.000 (all but the nine
`Ted::` commands) answered `Unknown command` on a dedicated server, and in every other mode it was called in [R,
1.000]; the nine `Ted::` commands are known absent from the exe reading only [E]. All but `ignorePlayer` and
`LS::flushTypes` (1.004) came with the 1.003 patch [E]. Retail 1.000 has eight commands that later builds lack:
`LSCreate`, `LSRules`, `LSTextures`, `LSScript`, `LSApplyTextures`, `LSApplyLandScape`, `LSEditor` (from 1.003 named
`LS::Create` ...) and `MissionEditor` (dropped) [E, every build's strings compared; S, Dynamix's 1.000 `stdlib.cs`
calls all eight]. From 1.003 the mission editor is started with the `-me` argument [S, Dynamix's 1.003 readme and
Mission Editor readme]. Stock 1.004 `stdlib.cs` still calls seven of the 1.000 names in its old terrain functions
(`LSCreate();` ... `LSEditor( "simCanvas" );`) [S]; 1.004 lacks them [E], so those calls would print `Unknown
command`. `cs_lint.py` reports a call to any of the eight, and with `--exe 1000` a call to any of the 79 instead.
Stock 1.004's mission editor builds a terrain without `LS::Rules` and `LS::Script` (one file name each, a
`<world>.rules.dat` and a `.pls`):
`LS::Create();`, `LS::flushCommands();`, the world's grid file and rules (`<world>.terrain.cs`), one
`LS::addCommand("...");` per step (`terrains.cs`), `LS::Textures( %dmlName, %gridName );`, `LS::parseCommands();`,
`LS::ApplyLandscape();`, `LS::ApplyTextures();` (`newMission.cs`) [S]. Each step with its call:
[`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 6; there too how one script serves two versions by `$version` (`V 001.004r`).

## Fundamental rules

Two rules decide which code is actually in effect. Everything else rests on them.

1. **A loose file beats a volume.** An unpacked `.cs` file in the folder of the `.vol` or of the other libraries is
   used in place of the copy of the same name inside the volume. To change a stock script, put an edited copy beside
   the volume or in the launch folder; delete it to get the stock one back. (A loose `console.cs` in the launch folder
   ran in place of the one in `scripts.vol` [R]. Dynamix's Mission Editor readme, as written: "Starsiege will only
   used [sic] the volumized version if there is not one extracted" [S].)
   **A file of your own goes in `Starsiege\scripts\` or the main `Starsiege\` folder**, and `exec("name.cs")` names
   the bare file. Stock retail keeps `autoexec.cs` and `master.cs` loose in `scripts\` and the `Server_*.cs` files in
   the main folder [S]. Community scripts use both (`scripts\`: RocksSock.cs, GameInspector.cs, Rock's PlayerAdmin
   `autoexec.cs`; the main folder: RearView.cs, CDMenu.cs, the `.dlg` files) [C].
2. **The last one loaded wins.** A function or `$global` defined again by a script that runs later replaces the
   earlier one, silently; the map script runs after the libraries, so it overwrites what they define. So the order
   scripts load in (section 2.0) decides everything: the libraries, then the map script, and inside a file, whatever is
   written after an `exec` wins over what that `exec` brought in. Give your own functions and globals names nothing
   else uses, unless replacing is the point.

## 0. How to work on a Starsiege script

1. **Work out which kind of script it is** (section 2): a multiplayer map script, a campaign or
   training mission, a dedicated-server config, or a console/GUI helper. Each has a fixed skeleton.
2. **Only call commands that exist.** The engine does not check names when a file loads [E]; a
   misspelt command prints `<name>: Unknown command.` when the line runs [R, 1.004, 1.003r and 1.000] and returns
   `False` [E].
   Use the names in sections 4–7. For anything else, look it up in `cs_command_reference.csv`
   (763 names), or say plainly that the name is unverified.
3. **Do not carry habits over from Tribes 2 / Torque Script or C.** Section 1.5 lists what this
   language does not have. The most common wrong guesses: `$=`, `SPC`, `new`, `datablock`,
   `switch`, `/* */`, `++%i`, `.5`; `%obj.method()` calls only a function named `dot_op_method` (1.5).
4. **Run the checklist in section 9 before handing a script over,** and the checker:
   `python3 -I cs_lint.py file.cs` (it finds its command table, tags and stock library names by itself). Add
   `--mis map.mis` to check object paths, and `--exe 1000` for a script meant for retail 1.000 (top of this page,
   "Commands retail 1.000 lacks or has alone").
5. **Say what was and was not verified, and what each part rests on.** [S] and [C] statements come from the game's
   and the community's scripts and documents, [R] from a run; a statement tagged [E] alone is the one to doubt. A
   script that passes the checks still needs a run in Starsiege (section 8.5).
6. Quote stock and community code where a reader needs it, with its file named (community code by its author's
   handle).

## 1. The language

### 1.1 Tokens

**Save a script as plain ANSI text, typed in Notepad**: not in WordPad, not copied out of a Word document (`.doc`).
Rock's server admin guide: "Do NOT cut and paste it from this document ... you will get syntax errors", "edited with
Notepad. Do not use WordPad either" [C]. Three forms break a file `exec`'d by a server [R, 1.004, 1.003r and retail
1.000]:

- a curly quote (`“ ”`, as cp1252 or as UTF-8 bytes) is a syntax error at its line: the lines above it run, nothing
  below;
- a UTF-8 mark at the start is a syntax error at line 1: nothing of the file runs;
- a file saved as UTF-16 (Notepad's "Unicode") runs nothing and prints no error at all.

`exec` returns `True` for all three: `True` does not say the file ran. `cs_lint.py` reports all three. Not run: a
curly quote inside a `"..."` string.

**Stray bytes after a file's last line end cost one error line and nothing else**: the file prints `<file> Line: N -
SYNTAX ERROR.`, N the line of those bytes; everything above runs and `exec` returns `True` [R, retail 1.000, one to
three bytes]. A file pulled out of `scripts.vol` keeps the volume's padding, one to three bytes; `cs_lint.py` warns
of them.

- **Comments**: `//` or `#` to end of line. There are no block comments; `/*` is a syntax error [E; stock scripts use both forms, S].
- **Variables**: `%name` is local to the running function, `$name` is global. A name is a letter
  or `_` followed by letters, digits, `_` and `:`; so `$server::TeamPlay` is one variable [E].
  Variable, function and command names are **not** case-sensitive [R, 1.003r and 1.000: a function called in another
  case].
- **Identifiers** may also contain `:`. `vehicle::onAdd` is a single name, and so is a mistyped
  `vehicle:onAdd` (a different name the engine never calls) [E].
- **Tags**: any word starting with capital `ID` plus at least one more character (`IDSTR_TEAM_RED`)
  is a tag, not an identifier. A function cannot be named `IDwhatever` [E].
- **Keywords are lower case only**: `if else while for break continue return function instant`; `nil`, `class`
  and `global` are reserved too. `If`, `Else`, `While`, `For`, `Return` and `Function` are syntax errors that lose the
  rest of the file [R, 1.003r and 1.000]. `true` and `false` are not keywords; see 1.4.
- **Strings**: `"..."` on one line, with escapes `\"`, `\\`, `\n`, `\t`, `\xHH`. `'...'` is also a string, with no
  escapes: a backslash in it is kept as typed, with the character after it, and `\'` does not end the string
  (`echo('a\',\'b');` prints `a\',\'b`) [E; R, 1.003r and 1.000].
- **Numbers**: `12`, `0x1F`, `1.5`. A float needs digits on both sides of the point: `.5` and `5.`
  are errors; write `0.5` and `5.0` [E]. A bare number with a leading zero is decimal, the zero dropped: `0101` is 101, `010`
  is 10, `08` is 8 (not octal) [R, 1.004, 1.000 and 1.003r].
- **Bare words are strings, and their case is not kept.** `order(%v, guard, true)` passes `"guard"` and `"true"`
  [E]. The game keeps one table of every name it has met and compares without case, so a bare word takes the spelling
  met first, by any script [E, retail 1.000]: `%v.mark = a;` can read back `A`, and `F3` passed as an argument can
  arrive as `f3` [R, 1.004 and 1.000]. Names are still found; only text that is printed, saved or compared with case
  changes. Quote the word (`"a"`) to keep its spelling.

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
- **Count with numbers, not with `true`.** Compound assignments: `+= -= *= /= %= &= |= ^= <<= >>=` [E]. Every
  operator gives the same on a `%local`, a file-scope `%local`, a `$global`, an array entry and a dot-operator
  variable, with one exception: on a dot-operator variable holding `true` or `True`, `++`, `--`, `+=`, `-=` and `*=`
  read it as 0, while `%v.x = %v.x + 1` reads it as 1 (`%v.x = true; %v.x++;` gives 1; `%x++` on a `%local` holding
  `true` gives 2) [R, 1.004, 1.000 and 1.003r].
- **A function exists once its definition has been executed.** It may be defined anywhere, also after its callers,
  but a call that runs before the definition prints `<name>: Unknown command.` [R, 1.003r and 1.000]. A definition
  inside another function, or inside an `if`, `while` or `for` body, is executed only when that code runs; one in
  `if (false)` or in a loop body that never runs never exists [R, 1.004, 1.000 and 1.003r]. Stock `show.cs` uses this:
  `Game::EndFrame()` is defined inside `show()`, `showFPS()` and `showGfxSW()`, one per display mode [S].
- **Defining a name again replaces the old one**: the definition executed later wins, function or `$global`,
  wherever it sits in its file [R, 1.003r and 1.000] (Fundamental rule 2). A script function with the same name as an
  engine command hides the command, in every later map too [E; R, 1.004 and 1.000]. A scoreboard column needs no such
  name: it calls whatever function `$ScoreBoard::PlayerColumnFunctionN` names ([`BASICS.md`](BASICS.md), "Scoreboard").

**Data blocks** (used for pilots, briefings, drop points) and **tag definitions**:

```
ClassName objectName { field = expr; other = expr; };
IDMY_TAG = 00999001, "text";
```

**Never define a tag with id 0**: "Darkstar relies on the fact that SimTag id zero is never defined" (Dynamix's note
at the top of `sim.strings.cs`) [S].

**A tag is defined once, and the first text stays** (unlike functions and `$globals`, where the later definition wins)
[R, 1.000 and 1.003r]. Defining its id again prints `Error: id <id> already defined to a tag.` (the id without its
leading zeros), and no command removes or replaces a tag. So execute a file of tags once per session (guard it with a
`$global`; a tag line may stand inside an `if` block, as `IDSTR_CD_INSERT_1` does in stock `Gui.Strings.cs` [S]). A
tag's text changes only by being the first definition: a loose `sim.strings.cs` in the game folder is executed by
stock `console.cs` at start-up in place of the copy in `scripts.vol` [S], as Tarazedi MOD, ShatteredStar and
`cure.zip` do [C]. Otherwise a mod's own text takes new tags of its own (Tarazedi's later `gSim.Strings.cs`) [C]. Ids
starting `09` are used by no stock or corpus tag, and such a tag (`IDMY_TAG = 09900001`) works like a stock one [R,
1.000 and 1.003r].

### 1.3 Expressions

Precedence, loosest first: assignment; `||`; `&&`; `|`; `^`; `&`; `== !=`; `< <= > >=`;
`@` (string concatenation); `<< >>`; `+ -`; `* / %`; unary `! ~ -` and `*` (tag text); `.` (field) [E].

- **`&&` and `||` join conditions in one `if`** (the M.I.B. tutorial, chapter 4): the body runs only when every
  `&&` part holds; there is no need to split them. Scripts put the `isObject()` guard first in the same `if`:
  `if(isObject($hudObject[target]) && getGroup($hudObject[target]) == 651)` (Starsiege Nova, `Nova_OpenGL.cs`) [C].
  `&&` stops at a false left side and `||` at a true one: the right side is not run, so with `isObject()` first
  `getGroup()` is never called on a missing object. Single `&` and `|` are bitwise and run both sides (each side is
  read as `if` reads it, 1.4) [E, retail 1.000 and 1.004; not run].
- **`!x` is "not", the opposite of `if` for every value** [R, 1.000, 1.003r and 1.004]: true in front of `0`,
  `false`, `"False"`, `""` and an unset variable; false in front of `1`, `5`, `true`, `"True"`; for text as `if`
  reads it (1.4), `!"abc"` true, `!"1abc"` and `!"0.5"` false. As a value `!1` is 0 and `!0` is 1, so `%t = !%t;`
  toggles a flag. It binds tighter than `==`: `!5 == 1` is `(!5) == 1`, false; write `!(a == b)` for the other
  grouping. Stock tests its flags with it, dot-operator variables too (1.4, "Testing a flag") [S].
- `@` joins strings: `"Kills: " @ %n`. `strcat(a, b, ...)` joins any number of arguments the same way; stock passes
  it two to twelve (`exec( strcat( %mission, ".cs" ) );` in `stdlib.cs`'s `loadMission()`) [S]. The exe also reads `$+` as `@`
  [E]; no script uses it: write `@`.
- `*IDSTR_TEAM_RED` is the **text** of a tag (`Red Team`); bare `IDSTR_TEAM_RED` is its **number**.
  `*` works on any expression holding a tag number: stock missions pass a bare tag to a helper
  and write `*(%txt)` inside it [S].
- **Arrays are name pasting**: `$score[%i]` is the variable named `$score` followed by the value of `%i`;
  `$grid[1,2]` is `$grid1_2`; `$name[2049]` and `$name2049` are the same variable; `$a[i][j]` is a syntax error
  [R, 1.003r]. There are no array objects or lengths: keep the count yourself and loop over the entries, checking
  which exist. A dot-operator variable on an array entry needs an object's id (a player ID, a vehicle ID) in the entry
  first: `$slot[1] = %player; $slot[1].note = 5;` [R, 1.003r and 1.000]. Every distinct name ever used stays in
  memory until the game exits, about 90 bytes each, and `deleteVariables` gives little back [E; R, 1.003r]: key a
  long-lived roster by a fixed range of slots, not by ids that keep rising.
- **Dot-operator variables** (the M.I.B. Scripting Tutorial's name for them, chapter 10): `%vehicleId.variable`,
  `%player.variable`. Before the dot stands the one that owns the variable, after it the variable that belongs to it.
  A dot-operator variable is only what a script has set: nothing of the game hangs behind the dot (below, "The player
  ID is an object"). Every variable that holds the same vehicle ID names the same dot-operator variable;
  `%player.kills` and `%vehicleId.kills` are two different variables [C].
- **What may stand before the dot** [R, 1.004, 1.000 and 1.003r]:
  - an object's id: a player ID, a vehicle ID;
  - the bare name of a named data block: `missionObjective1.status = ...`, a Pilot block's fields (`MyPilot.name`,
    section 6);
  - the bare name of a vehicle just made by `newObject("MyHerc", ...)`, while it is at the root of the object tree
    (`MyHerc.mark` is `%v.mark`);
  - for a vehicle in MissionGroup, its quoted full path: `"MissionGroup/MyHerc".mark`, `getObjectId(path).mark`, or a
    variable holding the path. The bare name no longer reaches it there, and a bare name it shares with a Pilot block
    reads the block (Rock's `Farmer.name` order).

  The name may be text: `"MyPilot".name` and `%n.name` with `%n` holding `MyPilot` read the same. A name no object
  has reads `False` with `Could not locate object: <name>`, and a write is refused.
- **A chain (`%var1.var2.var3`) works when every level before a dot holds an object's id** [R, 1.004 and 1.000]:
  `%a.next = %b; %a.next.mark = "x";` sets `%b.mark`. Stock writes two levels: `$imperial.hs1.leader =
  getObjectId(...);` then `order($imperial.hs1.leader, Attack, ...);` (campaign `ca3.cs`), `%trigger.special.pad = "";`
  (`multiplayerStdLib.cs`) [S]. Three levels, `++`, `+=`, an array entry at the end (`%a.next.slot[3] = 7;` sets
  `%b.slot[3]`) and a chain in `schedule()` text work the same; a chain in front of a dot-operator function passes the
  inner value [R, 1.004 and 1.000]. A level that holds no object (text, an unset variable, a deleted object's id, the server's 2048 on a
  dedicated server) reads `False` and prints `Could not locate object: <its value>`, for a write as for a read; a
  level holding 0 reads empty with no console line. A joined player's player ID in the middle works:
  `%a.owner = %player; %a.owner.kills = 5;` sets the player's own `%player.kills`, not the vehicle's `%a.kills`, and
  the bare literal `2049.kills` reads the same with no syntax error [R, retail 1.000 server, 1.003r client].
- **A vehicle's dot-operator variables last as long as the vehicle object**: they disappear when it is deleted
  (`Could not locate object: <id>`), and a wreck keeps them, so `vehicle::onDestroyed()` can read the destroyed
  vehicle's. Com. Sentinal's NASHERC race maps set `%vehicleId.name = getHUDName(%vehicleId);` in `vehicle::onAdd()`
  and print `%destroyed.name` there; Gen. Raven's C&D maps read `%destroyed.owner` and `%destroyed.hitamine` [C].
  Stock `CTFstdLib.cs` reads its `dataStore()` key there (`%color = dataRetrieve(%destroyed, "hasFlag");`) [S].
- **A dot-operator variable never set reads empty on an object**, a vehicle or a joined player's player ID (2049),
  with no message [R, 1.000, 1.003r and 1.004]; how to test it: 1.4, "Testing a flag". On an id the game does not find
  as an object (the server's 2048, a player number with nobody joined) every read prints `Could not locate object:
  <id>` and gives `False`, and a write is refused; on 0, reads and writes work with no message [R, the same three].
  So stock `HA2.cs:498`, which tests `$playerId.arrivedNavAlpha == False` on a flag it never sets false [S], would not
  pass for a multiplayer player. Not run: a campaign player ID.
- **The player ID is an object** [R, 1.004 and 1.000]. A joined player's number answers `isObject(2049)` True,
  `getGroup(2049)` 2048, `getName(2049)` the player's name. Nothing of the game hangs behind its dot: `2049.name`,
  `.team`, `.score`, `.vehicle` read empty, as does a vehicle ID's `%v.health`. `2049.note`, `%p.note` (`%p` holding
  2049) and `$slot[1].note` (`$slot[1]` holding 2049) are one variable. A player's dot-operator variables, its
  `dataStore()` keys, and its vehicle's of each kind are four separate stores (`2049.k` does not read
  `dataStore(2049, k, ...)`); the player's outlive its vehicle. The server's 2048 is not found as an object
  (`isObject(2048)` False): `dataStore(2048, k, 7)` returns True and stores nothing; the same on a number nobody holds
  (5000).
- **A player's dot-operator variables and `dataStore()` keys stay while the player is on the server, across a
  mission change too** [C; R, retail 1.000 server, 1.003r client], and `player::onAdd` is not run again. A map that
  counts per map sets them back in `onMissionLoad()`, looping over the players. The engine command
  `serverResetScores()`, which stock `loadMission()` calls at every load, zeroes only the engine's counts [S, R]
  ([`BASICS.md`](BASICS.md), "Scoreboard"). Not run: what a player's leave clears, and who gets the number next.
- **A new vehicle that takes a destroyed one's id inherits nothing** [R, 1.004, 1.000 and 1.003r]: neither its
  dot-operator variables nor its `dataStore()` keys. The id is free only once the wreck is deleted; a wreck never
  deleted keeps its id and both stores. A wreck in MissionGroup is deleted with the group at a mission change, and its
  stores with it [R, the same three]; other vehicles survive a change or not according to the `onMissionEnd()` in
  effect ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), "What survives a mission change").

### 1.4 Values and comparisons

- Every value is a string. `+ - * /` work on floats; `% & | ^ << >>` on integers [E].
- **`if` reads text as True/False or as a number** [R, 1.000, 1.003r and 1.004]: `if ("abc")`, `if ("0")`, `if
  ("False")` and `$v = "abc"; if ($v)` are false; `"True"`, `"true"`, `"1abc"` and `"0.5"` are true. Text is not true
  just for being text. To ask whether a variable holds anything, compare with the empty string: `if (%name != "")`, as
  stock `CTFstdLib.cs` does (`if (%color != "")`) [S]. So a single `=` in a condition is not always "true": `if(
  missionObjective3.status = *IDSTR_OBJ_ACTIVE )` (stock `CA1.cs`, `CA2.cs`) writes the status, then reads the text
  `Active` as false, and its body never runs [S, read; not run].
- **Testing a flag: write `if (%x)` or `!%x`, not `%x == false`.** An empty or unset value (`%x = ""`, a `%local` or
  `$global` never set, a dot-operator variable never set) is false for `if`, true for `!`, and neither `== true` nor
  `== false` [R, 1.003r and 1.000; the dot-operator variable also 1.004]; after `%v.flag = false;` the flag is
  `== false`. Stock tests its flags this way, dot-operator variables too: `if(!$ME::Loaded)` (`editor.cs`),
  `if(!$playerNum.killed)` (`ce4.cs`), and `if(!$playerNum.attacked) { …; $playerNum.attacked = true; }` (`HA1.cs`),
  which speaks once [S]. Or set the flag to `false` when the object is made. An empty or unset value is also `== ""`
  and `== 0` (text with no leading number reads as 0, below) [R, 1.000, 1.003r and 1.004], so stock's
  `if (%vehicle != 0)` skips an empty `%vehicle` as `if (%vehicle)` does.
- `==`, `!=`, `<` … compare **as numbers** when both sides look like numbers; otherwise they
  compare the strings **case-sensitively**. So `%name == "Bob"` works and `"guard" == "Guard"`
  is false [R, 1.004].
- **Against `true` or `false`, quoted text and variables are read as on/off; against a bare number, `true` counts as
  1** [R, 1.000, 1.003r and 1.004; E for why]. `if (%x)` avoids the question.
  - Text: `== true` is yes for `"True"`, `"true"`, `"0.5"`, no for `"abc"`, `"False"`, `"1abc"`, `"0"`, `""`;
    `== false` is yes only for `"False"` and `"0"`; `!= true` is always the opposite of `== true`. So `%x == true`
    agrees with `if (%x)` except for `"1abc"` (`if`: true), and `"abc"` and `""` are neither `== true` nor
    `== false`.
  - A number held as text: `"5"`, `"1"`, `"-1"`, `"1.0"`, `"2"` are `== true` and true for `if`; `"0"` is neither
    `== true` nor true for `if` (it is `== false`); `== 1` holds only for `"1"` and `"1.0"`.
  - A bare number is a number or an id, not a string: `1 == true` is true, `5 == true` and `0 == true` false, while
    `"5" == true` is true. The engine compares quoted text and variables with the word `True` or `False` (any case)
    as on/off [E].
- **With a number literal or arithmetic on one side, text is read as its leading number, else 0** [R, 1.000, 1.003r
  and 1.004]: `"1abc" == 1`, `"abc" == 0`, `"5 " == 5`, `"1e3" == 1000`, `"+5" == 5`, `"-0" == 0` are true;
  `"0x10" == 16` is false (no hexadecimal); `"1abc" + 0` gives 1, `"abc" + 1` gives 1, `" 5" * 2` gives 10, `"1e3" + 0`
  gives 1000. The exception is `true`/`True`, which arithmetic reads as 1 (`%x = true; %x + 1` is 2); the
  compound operators on a dot-operator variable read it as 0 (1.2) [R, 1.004, 1.003r and 1.000]. So `%name == 0` is
  true for any non-numeric name: compare text with text. Two quoted sides compare as numbers only when both look like
  numbers: `"5" == "5.0"`, `"05" == "5"`, `"5" < "10"` true; `" 5" == "5"`, `"1abc" == "1"`, `"abc" == ""`,
  `"b" < "a"` false [R, 1.004, 1.003r and 1.000]. To force a text comparison of values that may look numeric, append
  the same character to both: `"5" @ " " == "5.0" @ " "` is false [C; R, 1.004, 1.003r and 1.000].
- **Do not test a command's `False`.** Engine commands return the strings `True` / `False`; a command with no
  return value returns `False` too (`setPilotId`, `order`), and that is not a failure [E; R, 1.003r and 1.000].
  Dividing by zero gives `+INF` [R, 1.004].
- **A computed number is kept as text of 6 significant digits** [R, 1.004, 1.003r and retail 1.000]:
  `12288.123456 + 0` is `12288.1`, `4096.123456 + 0` is `4096.12`; 999,999 prints in full, `1234567 + 0` is
  `1.23456e+06`, `16777216 + 1` is `1.67772e+07`. 1.004 and 1.003r cut the sixth digit off; retail 1.000 rounds it:
  `0.1 + 0.2` is `0.299999` (1.000: `0.3`), `(1 / 3) * 3` is `0.999999` (1.000: `1`), `999999.5 + 0` is `999999`
  (1.000: `1e+06`), `12.123456 + 0` is `12.1234` (1.000: `12.1235`). A bare number in the script is cut the same way
  when it is assigned or passed: `%x = 12288.123456;` holds `12288.1`, and `floor(12288.99)` is `12288` on 1.004 and
  1.003r, `12289` on 1.000 (the literal is already 6-digit text when `floor` gets it). Quoted text keeps every digit
  until arithmetic touches it: `%y = "12288.123456";` holds all of them, `%y @ ""` too, and `%y + 0` is `12288.1`. A
  position keeps more than the text: `setPosition(%m, 12288.5, 0.25, 100.125)` on a nav marker reads back exactly
  `12288.500000 0.250000 100.125000` [R, the same three].
- An unset variable reads as the empty string [R, 1.003r and 1.000]. Missing call arguments are left unset; extra ones
  are ignored [E].
- **Maths and text helpers are few**: `floor(x)`, `sqrt(x)` (never of a negative number: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 7),
  `randomInt(min, max)`, `randomFloat(...)`, `strlen(s)`, `strAlign(width, left|right, s)`. There is no rounding, abs,
  min, max, search or other substring command: build them from arithmetic, or use the community's (below).
  - `randomInt` includes both ends [R, 1.003r and 1.000]; with `max` below `min` it always gives `min` [R, 1.004,
    1.003r and 1.000].
  - `strAlign` also cuts `s` to its first `width` characters, for `right` as for `left`: it is the only substring
    command. `l`/`r` work too; width 0 gives `""`, a negative width the text unchanged [R, 1.004, 1.003r and 1.000].
    The result holds exactly those characters: `strlen()`, `echo`, a log, `messageBox` and `say()` treat it as text of
    that length [R, 1.000 server, 1.003r client].
  - `floor()` cuts a negative number toward zero: `floor(-2.7)` is `-2`, `floor(-0.5)` is `0` [R, 1.000].
  - Written already in plain script [C]: rounding, in Com. Sentinal's `round()` (whole numbers) and Gen. Raven's
    `roundTo2dec()` (two places, for numbers of zero or more); search, cut and split, in {GotLag?}'s `GLUtil.cs`
    (`FindString`, `GrabChars`, `ReplaceString`, `strtok`) and Drake's `stringManager.cs` (`pickChar`, `strAlignR`).
    The skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 7.
  - `convertSpaces(s)` (since 1.003 [E]) returns the text with an underscore for each space (a comment in Rock's
    `RocksServerAdmin.cs`) [C]. GLUtil's searches call it, so on retail 1.000 they give wrong answers.
  - GLUtil's faults, read in its code [C]: its `abs()`, which `strtok()` needs, has no `return` (copy it with one);
    `ReplaceString()` is right only when both texts have the same length, and never ends when the new text is empty or
    begins with the old one; the cutting functions turn every `_` into a space.
- **Every quoted text and every `//` comment line of a script file stays under 4,096 characters, an object's name under
  256:** longer ones end the game [R, 1.004, under Wine] (the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8).
- **Interpreter limits: keep recursion shallow, and `eval` text and variable names well under 4,000 characters** [R,
  1.003r and 1.000, the same on both]. A script function calling itself returned at depth 200 and ended the server at
  depth 300 (exit code 0xC00000FD; counted from `onMissionLoad`, so a function that starts deeper has less room). On
  1.004 a depth of 900 ended the server [R, 1.004]; the stack is full before about 250 nested calls, functions that call
  each other counted too [E, 1.004, an estimate from the code]: stay well under 200. `eval` text holding a string of
  4,080 characters ran, and 4,096 ended the server; so did a variable name of 4,096 characters (4,083 was read back).
  Not known: which of the two is the limit of the text and which of the parser's line. A string of 16,777,216 characters
  still gives the right `strlen`, and a function of 256 parameters runs.

### 1.5 Not in this language

`switch`/`case`, `do`, `?:`, `/* */`, prefix `++`/`--`, `$=` and `!$=` (use `==`, `!=`),
`SPC` / `TAB` / `NL` (use `@ " " @`), `new Class()`, `datablock`, `package`, class methods
(`%obj.f()` calls `dot_op_f`, below), `%array[...]` as a real array, string functions beyond those in 1.4 [E]. (A `%x` at file
scope *is* kept, in the global table, and is invisible inside functions [E].)

**A dot-operator variable written as a function, `%var1.var2(args)`, calls `dot_op_var2(%var1, args)`** [R, 1.003r
and retail 1.000, with and without mem.dll]. The value before the dot (a `%local`, a `$global`, an array entry, a bare
word, a number, another dot-operator variable) is passed as the first argument, as text; it need not be an object.
The call works wherever a call does: as a statement, in an assignment, a condition or an argument, nested, inside
`eval` and `schedule` text. The name is not case-sensitive. `%o.var2 = 5;` beside a `dot_op_var2` stays a variable,
apart from the call. With no `dot_op_var2` defined the console prints `dot_op_var2: Unknown command.` and the value is
`False`. It is not Torque's `%obj.method()`: no class is looked up, only the one function `dot_op_var2`. No stock
script uses it; two community libraries do: {GotLag?}'s `GLUtil.cs`, which defines `dot_op_getName` (so its example
`$x.getName()` gives a Herc's name), and Drake's `DUAL_newFunctions.cs` [C]. The 1.004 exe holds the text
`dot_op_%s` [E, the string only].

**Starsiege Nova's own names are not the game's.** `Nova::...`, `repath::append()`, `_(%value, %default)`,
`addReplacementDirectory()`, `setVehicleDir()`, `client::sendKeyInput()` and the `$mod::` lines at the head of a mod's
file belong to Nova (its library `Nova_Lib.cs`, beta 0.6, and its add-on): a script that uses them needs Nova [C].

### 1.6 What happens on a syntax error

**A syntax error drops its statement and the rest of the file** [R, 1.003r and 1.000]. The console prints `<file>
Line: N - SYNTAX ERROR.`. `exec` reads the whole file and reports its syntax errors before it runs the first line;
then the complete top-level statements **before** the error run, and the statement holding the error (for example
the whole function it is in) and **everything after it in the file** are dropped with no further message. So one
missing `;` near the top of a mission script removes most of its behaviour, with one console line to show for it.

- Each of these is such an error [R, 1.000]: a trailing comma `echo("a", );`; a bare `{ ... }` block at file scope;
  `if (1 == 1);`; a doubled `;;`; an `else` with no `if` before it (`%i = 5; else if (%i < 9) {...}`,
  `if (1) { else {...} }`; `exec` still returns `True` for these). Gen. Powio's PowiUps `ItemStdLib.cs` v1.7.1 line 88
  has the first `else` form [C].
- In `eval` text the error prints `<the text> Line: 1 - SYNTAX ERROR.` and the caller goes on; in `schedule` text it
  prints when the text runs. **In a text of about 950 characters or more a syntax error can crash the game:** that line
  goes into a buffer of 1,024 bytes with no length check, and the whole text is printed in it [E, stock 1.004 source,
  read; not run]. The runs above (a short text with an error, a long one with none) [R, 1.003r and 1.000] agree with the
  reading. Keep long generated `eval` texts free of syntax errors, or split them. A `schedule` text stays under 768
  characters, with or without an error: a longer one is written past its space [E, 1.004; not run].
- `echo hello;` (no brackets) is no syntax error: it declares an object of class `echo` named `hello`, the console
  says `Unknown class echo`, no object is made, and the file goes on [R, 1.003r and 1.000].
- The older console form that the editor's `ted.vol` scripts write, `set X y` and `alias a "b"`, is a syntax error in
  an `exec`'d file [R, 1.004, 1.003r and 1.000]. Not run: the same typed at a console.

**A chain or a nest holds 23 `if` conditions; the 24th is a syntax error** [R, 1.004 and 1.000]. In a chain
`if ... else if ...` the 24th condition, and among `if` nested in each other the 24th, prints `Line: N - SYNTAX
ERROR.` on its line (an `else if` counts as one level deeper). In `eval()` text the same 24-condition chain ended the
server (0xC0000005, no console line), where a plain syntax error in `eval()` text only prints. 160 separate `if`
blocks in one function load. Tried with a two-part condition, `((%r.first == "water") && (%r.second == "wI"))`;
not run: a simpler condition, and a mix of chain and nesting. Split a long chain into separate `if` blocks or
functions, as the M.I.B. map `DM_Elements.cs` does with its comment "too many "if" checks triggers a scripting bug"
[C]; `cs_lint.py` reports the 24th.
Why [E, retail 1.000]: the parser's tables equal, byte for byte, those built from Tribes' grammar (`gram.y`), so what
parses in Tribes 1.x parses here as far as the grammar goes (the commands differ). Its state stack holds 150 entries
where Tribes' holds 350, and a script nested or chained deeper than that does not parse. The exe holds a message
`Parser stack overflow`, yet no run printed it [R, 1.000 and 1.004]. The grammar has no error rule, so the first
syntax error ends the parse of the file or `eval()` text.

## 2. Kinds of script and their skeletons [S]

| Kind | Where | Loaded by |
|---|---|---|
| Multiplayer map script | `multiplayer\<Map>.cs` next to `<Map>.mis` | the server when it loads the map |
| Game-type library | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | `exec()` from the map script |
| Campaign / training mission | `campaign\...\<Mission>.cs` | single-player mission start |
| Dedicated server config | `Server_*.cs` in the game folder | command line |
| Shell and data scripts | `scripts.vol`, `dat*.cs` | `console.cs` at start-up (section 2.0) |
| Key map | `keyMaps\*.cs` | the exe's Options screen and in-game preferences box, the one named in `$client::InputConfig`; the game runs it by itself at the main menu too, right after `playerPrefs.cs` [R]; no script line runs it [E] ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 4) |

Other stock files the game runs or writes [S] (the last seven in full in section 2.4):

| File | Holds |
|---|---|
| `quickchat.cs` | `function QuickChat1()` … `QuickChat9()`, each one `say(...)` call |
| `deathmessages.cs` | `$deathMessage::genericCount`, `generic0…`, `activeCount`, `active0…` (killer `%s` first), `passiveCount`, `passive0…` (victim first) |
| `censor.cs` | `$censor::word0…`, lower case, longest form of a word first |
| `autoexec.cs` | the user's start-up file: runs `defaultPrefs.cs`, sets `$Console::*` values, binds Dynamix's alt camera keys |
| `keyMaps\*.cs` | the key maps: `newActionMap(...)` / `editActionMap(...)`, then one `bindAction(...)` per key |
| `master.cs`, `motd.cs` | `$Inet::Master1…` master server lists and the ping settings; `$motd` text |
| `defaultPrefs.cs` | the Options screen's `$pref::*` and `$IRC::*` values; written by the game, run by `autoexec.cs` |
| `playerPrefs.cs` | the player's `$client::*` values; written by the game, run at each entry to the vehicle bay |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) client's default settings and its preset channels |
| `prefs133.cs` … `prefs333.cs` | seven presets of the detail sliders; the exe runs one at a start with no `defaultPrefs.cs` |

`.mis` files are binary object trees made in the mission editor. Scripts do not create the map;
they refer to its objects by path (section 3).

### 2.0 The order scripts load in [S]

**Everything a map script can call was loaded by this chain**, read from the stock scripts themselves (`console.cs`,
`datLoad.cs`, `stdlib.cs`, `server.cs`) and matched against `console.log` of a real session [S; R, 1.004].

1. **Start-up.** The exe runs `exec("console.cs");` (the only script it names itself). `console.cs` then, in order:
   - reads the command line (`$cargv1`: `-me` mission editor, `-s <prefs file>` dedicated server, `+connect <address>`);
   - `$cargc` is the count of command-line words, the exe's name included (`console.cs`: `if ($cargc > 2)` before
     reading `$cargv1`, `$cargv2`; `$cargc == 4` for a password). `-s` sets `$CmdLineServer = true;` and
     `$CmdLineServerPrefs`; `+connect` sets `$CmdLineJoin = true;`, `$CmdLineJoinAddr`, `$CmdLineJoinPassword`, which
     the main menu reads [E]. With no `-s` (and no `dbstarsiege.ilc` or `rbstarsiege.ilc` file) it runs
     `verifyCDRomInDrive();` and sets `$playOldRecording = true;` [S];
   - `3DHardwareCard.cs`, `keyboardSetup.cs`;
   - the string tables: `editor.strings.cs`, `darkstar.strings.cs`, `gui.strings.cs`, `addendum.strings.cs`, `esf.strings.cs`,
     `commonEditor.strings.cs`, `mission.strings.cs`, `sim.strings.cs`, `itag.strings.cs`, `sfx.strings.cs`,
     `action.strings.cs`, `multiplayer.strings.cs` (this is where every `IDSTR_...` tag comes from);
   - `show.cs`, `deathMessages.cs`, `censor.cs`, `squadActions.cs`, `cdAudioTracks.cs` (1.004 lines 68-72);
   - `exec(repath);`: stock `repath.cs` sets `$basePath`, the folders searched for files, to
     `".;keymaps;faces;scripts;vehicles;logos;movies;sounds"`. When `$CDROM_drive` (set by `getCDRomDrive();` earlier
     in `console.cs`) is not empty, it adds the CD's `data\\movies`, `faces`, `logos`, `sounds` [S]. Only `console.cs`
     runs it, so a changed `repath.cs` counts from the next start [S]. The community's SSP 7-1-2021 server package
     adds `exec( "nocd.cs" );` here; its `noCD3()` and `noCD4()` set `$Gui::MainMenuTab` to `142003` (`IDMMT_SP`,
     "single-player") or `142002` (`IDMMT_MP`, "multi-player", stock `gui.strings.cs`) before loading the main menu, which then opens on that tab [C];
   - **`exec(stdlib);`**: `stdlib.cs` is loaded once, here, and stays for the whole session. It holds `loadMission()`,
     which loads **every** mission, plus `kick`, `guiLoad`, `loadPlayerPref`, `loadServerPref`, the editor helpers;
   - the canvas, `sound.cs`, `quickchat.cs` (not on a dedicated server); the volumes (`patch.vol` if present, `Darkstar.vol`,
     `Editor.vol`, `gameObjects.vol`, `shell.vol`, then `Missions.vol` if present, 1.004 line 140: a mod's volume of that
     name would be opened with no script changed [S, read, not run]); the splash screen (not on a dedicated server; on a
     client the engine runs `defaultPrefs.cs` once here [R, 1.004, 1.003r and 1.000 clients]); `master.cs` (1.004 line 177);
     `$pref::PacketRate = 10;` (1.004 line 182);
   - `regOk("/HKEY_LOCAL_MACHINE/Software/Dynamix/Starsiege", "PATH");`, between the splash screen and `master.cs`:
     it tests the Windows registry entry an install writes. **With the entry missing (a game folder copied, not
     installed) the game crashes 240 to 419 seconds after the start**, and the second character of `$Version` is a full
     stop (`V.001.004r` on 1.004 in place of `V 001.004r`: the sign to look for); `regOk` returns `"true"` either way [E,
     the code of retail 1.000, 1.003 and 1.004]. The community's fix comments the line out, under `// "5-Min" &
     Portable Crash Fix` (the SSP distribution of 1.004, its `console.cs`) [C]; that removes both effects [E].
     `regEqual` has no such effect [E]. Stock 1.004's `console.cs`, in `scripts.vol` as installed, calls `regOk` live [S].
     `regOk(path, tag)` and `regEqual(path, tag, value)` read the registry path and value name the script gives [E,
     stock 1.004 source]: **a script must not call `regOk` to read the registry** (the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8);
   - **`exec("datLoad.cs");`**, which runs the data scripts (`datProjectile`, `datWeapon`, `datTurret`, `datSensor`,
     `datReactor`, `datShield`, `datEngine`, `datIntMounts`, `datArmor`, `datVehicle`, which execs each `datHerc_*`,
     `datTank_*`, ... file), then **`exec("autoexec.cs");`** (the user's start-up file; it runs `defaultPrefs.cs`), then
     `datFormation.cs`, `datIRC.cs`. **On a dedicated server too `autoexec.cs` runs `defaultPrefs.cs`**, after
     `master.cs` and the packet-rate line and before the server file, so a value `defaultPrefs.cs` holds replaces
     theirs. A server's own `$pref::` settings (packet rate and size among them) go in its server file, which runs last
     [S; R, 1.004 server]. A fresh `defaultPrefs.cs` sets `$pref::PacketRate = "";`, which the engine reads as its
     default 10 [E, 1.004]. In 1.004 the Single Player button runs `datLoad.cs` again, `autoexec.cs` and
     `defaultPrefs.cs` with it [E, 1.004];
   - then either the dedicated server branch (`exec(<prefs file>)`, 1.004 line 202; `exec("server.cs")`) or the client branch
     (`easyCamera.cs`, `actionTable.cs`, the client delegate, and an empty `function setAllowedItems() {}`).
   - **A script does not learn an engine default by reading its `$` name; it sets the value it wants** [R, 1.000
     server, nobody joined]. Of 197 names the exe reads and no script sets, read at a map's top level and in
     `onMissionLoad()`, 172 were empty, 17 held what `defaultPrefs.cs` sets and 8 were set by the exe (`$OpenGL::ET`,
     `FogEnd`, `FogStart`, `HSL`, `LMDL`, `TexDL` `0`; `$pref::OpenGL::DontBuildMipMaps` `True`,
     `$pref::OpenGL::NoMipmapping` `False`, section 2.4). Switches such as `$client::autoDrop`, `$server::dynamix`,
     `$server::wonnet` read empty. Not run: a client's start-up values.
2. **Create Game screen:** `defaultVehicles.cs`, `serverPrefs.cs`, `playerPrefs.cs`. Picking a map deletes every
   `$server::` value, writes the screen's settings back and exports them to `serverPrefs.cs`, sets
   `$server::AllowDeathmatch` and `$server::AllowTeamPlay` true, and blanks `setDefaultMissionItems()` and
   `setDefaultMissionOptions()`. It then execs `<map>.cs` once (so the map's top-level code and its library `exec`s run
   here already) and calls those two functions [E, retail 1.000 and 1.004]. Only this screen calls them; what the team
   switches do here is in section 2.1.
3. **Starting the mission:** `loadMission($server::Mission)`, from the Create Game screen, or from `server.cs` on a
   dedicated server after `newServer(); focusServer(); initializeServer();` and the network delegate.
   - **A server's team mode is fixed when the server is created.** `newObject(serverDelegate, ESCSDelegate, ...)` in
     `server.cs` creates it; the engine reads `$server::TeamPlay` and `$server::AllowTeam<Colour>` there, once per
     server, before the first map loads. No later change (map, console, mission change) alters its team mode, allowed
     teams, hostility or drop groups. The stock libraries read `$server::TeamPlay` again each time they run, for the
     rules text, the scoreboard and team kills [E, retail 1.000 and 1.004; S, `DMstdLib.cs`, `multiplayerStdLib.cs`].
   - `loadMission()` does not call `setDefaultMissionOptions()`: on a dedicated server the config's values count [S].
   - **`loadMission()` in `stdlib.cs`, in order:** deletes `MissionGroup` and `MissionCleanup` and the previous map's
     `vehicle::`, `structure::`, `turret::`, `trigger::` callbacks; `exec("missionStdLib.cs")` (default pilots, default
     callbacks, helpers; it execs `squadActions.cs`); `setAllowedItems()` (1.004; retail 1.000's `loadMission()` has no
     such call); **`exec(<map>.cs)`** (again), which execs `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`
     (or its own libraries); `loadObject("MissionGroup", <map>.mis)`; `onMissionPreLoad()`; `initScoreBoard()`;
     `onMissionLoad()` [S].
4. **Players:** a join runs `motd.cs` and `player::onAdd`; `onMissionStart()` runs when the first player enters the sim
   from the wait room; `vehicle::onAdd` for each vehicle that appears. The order with one client [R, 1.003r and 1.000]:
   `onMissionLoad`; `player::onAdd` at the join; `onMissionStart` and then the player's `vehicle::onAdd` in the same
   tick at the wait room's JOIN GAME; at the leave `player::onRemove`, then `vehicle::onDestroyed` with the vehicle as
   its own destroyer; `onMissionEnd`. On a dedicated server the map's top level runs once per mission load [R, 1.003r
   and 1.000].
5. **The mission editor (`-me`).** Stock `editor.cs` sets `$Server::timeLimit = 0` when the editor first loads and runs
   `move.cs`, `med.cs`, `ted.cs`, `terrains.cs` (the terrain generator's styles), `RegisterObjects.cs`, then the user's
   own `editorconfig.cs` ("do here to allow overriding of ted/med variables") [S].
   - **A `$TED::` line at the top level of `editorconfig.cs` is reset; a `$ME::` line stands.** The terrain editor's
     `$TED::` values (TED, F4; its options box, O) are set and passed to the editor by `ted()`, which `editor.cs`'s
     `ME::init()` calls after `editorconfig.cs`, at the editor's first load. Stock calls `ted()` in only one other place,
     the mission editor's "Run TED" entry (`winMissionEditor.cs`: `"Ted(simCanvas);"`); F4's `MEShowTed()`
     (`editor.cs`) does not call it [S]. `ted.cs`'s definition, executed after `stdlib.cs`'s, is the one in effect
     (`$TED::pinMaxVal` 12, the `...DisplayFill` values false, `$TED::terrainExt` `"ted"`, no
     `$SimTerrain::InteriorMask` line) [S]. A `ted()` defined in `editorconfig.cs` would be the one called (a reading
     of the order; no script of the corpus does it). A loose `editorconfig.cs` replaces the stock one, which holds the
     editor's T, G and B keys (select, deselect, smooth while held): copy the stock file and add `ted()` at its end
     [S].
   - The options box's fields by name (Mission Editor readme): Height Adjust `$TED::adjustVal`, Height Set
     `$TED::heightVal`, Scale Factor `$TED::scaleVal`, Pin Detail Min/Max `$TED::pinDetailVal`/`$TED::pinMaxVal`,
     Smooth Adjust `$TED::smoothVal`, Flag Mask `$TED::flag*`, Paste Mode `$TED::pasteHeight`/`pasteMaterial`, Brush
     `$TED::brushSnap`/`brushFeather`, Display Options `$TED::selection*`/`hilight*`/`shadow*`/`blockDisplayOutline`.
     `MEHideOptions()` calls `Ted::GetConsoleOptions()` as the box shuts, which reads them back [S; the names it reads
     E].
   - `$TED::success` is set by each `Ted::` query and tested after it; `$TED::currPath` is the folder `newmission.cs`
     names a new mission's files in. No map, server or client script of the corpus uses a `$TED::` value [S, C]
     ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9).
   - Editor-only commands: `LS::Editor(simCanvas)` (the landscape editor), `LS::ApplyTextures()` (blends tile
     materials) [S; Mission Editor readme].
   - Run the editor only on a local, passworded server, and not with the campaign or the vehicle lab [S, Mission Editor
     readme].

**A later definition replaces an earlier one.** In load order: `stdlib.cs`, then `missionStdLib.cs`, then
`multiplayerStdLib.cs`, then `DMstdLib.cs` or `CTFstdLib.cs`, then the map's own functions (a map `exec`s its libraries
first, then defines its own) [S].

**A map has only what its `exec()` tree loads.** Every map has `stdlib.cs` (loaded once at start-up by `console.cs`)
and `missionStdLib.cs` (loaded for every map by stock `loadMission()`) [S]. `multiplayerStdLib.cs`, `DMstdLib.cs`,
`CTFstdLib.cs` and the community's game-type libraries (`NASHERCstdLib.cs`, `OVStdLib.cs`, `KOTHstdLib.cs`,
`Harvest_StdLib.cs`, ...) are loaded only when the map or a file it execs calls `exec()` on them. A function from a
library outside the tree answers only if an earlier map left it defined (functions survive a mission change), and
nothing from a file's first syntax error on is defined: not the function or block that holds the error, nor anything
below it (1.6) [R, 1.003r and 1.000]. Before saying where a function comes from, follow the tree;
the checker warns on a call or a scoreboard column outside it.

**A map's prefix says what the map is meant for**: usually its game type (`DM_`, `CTF_`, `C&D_` Command & Destroy,
`RACE_`, `OV_`, `DUEL_`, `CNH_`, `CVH_`, `H&S_`, `FTAG_`, `PB_`, `KOTH_` ...) and so the library it is built on,
sometimes the clan, league or server it was made for (`SSL_`, `DOE_`, `IHI_`). The maps say it in their own words in
`setGameInfo("... GAME TYPE: ...")`, their head comments and their welcome line [C].

### 2.1 Multiplayer map script [S]

```
$missionName = "DM_My_Map";            // stock maps use the file name; shown in the rules text

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");                   // or CTFstdLib.cs

// called only by the Create Game screen; a dedicated server uses its config's values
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
   $healRate = 100;                    // read only by pad triggers a map defines itself (DM_Cold_Titan_Night.cs);
                                       // multiplayerStdLib.cs's Zen pads use fixed numbers
   $ammoRate = 3;
   $padWaitTime = 45;                  // these two: read by the pads; too late for the rules text (below)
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

**Pad times set in `onMissionStart()` reach the pads, not the rules text** [S, read from the order; not run].
`DMstdLib.cs` and `CTFstdLib.cs` call `setRules()` as they are `exec`'d, when `$padWaitTime` and `$zenWaitTime` still
hold `multiplayerStdLib.cs`'s 40 and 70, so stock `DM_Impact.cs` and others show those times and use 45 and 90. To
show a map's own, set the two at the top level under the `exec()` lines and call `setRules();` there.

**Start a map from Dynamix's templates** [S]: `DM_Template.cs` and `CTF_Template.cs` (author "Youth in Asia", on the
retail 1.02 disc in `EXTRAS\EDITOR\DOCO`, beside `STDLIBIN.DOC`, which says a DM or 4-team TDM map needs only
`DM_Template.cs` renamed).
- **`DM_Template.cs`** is this skeleton without the `logStandardMissionStart();` line and the four pad values
  (`$healRate` ... `$zenWaitTime`), with the ambient sound lines commented out to pick one. Its comments:
  `$server::AllowDeathmatch` and `$server::AllowTeamPlay` "Do not edit this line!!!", the two `exec()` lines likewise;
  "All DM's must include DropPointGroup", "All TDM's must include at least 2 teams", "For straight DM's, everyone is
  red". The engine puts every new player on Red when team play is off [E, retail 1.000 and 1.004]; `DMstdLib.cs`'s
  `vehicle::onAdd` sets it again ("shouldn't have to do this, but oh well").
- **`CTF_Template.cs`** sets `$maxFlagCount` (4), `$flagValue` (5), `$carrierValue` (2), `$killPoints` (1),
  `$deathPoints` (1), `$flagTime` (240) before its `exec()` lines. Its `setDefaultMissionOptions()` sets
  `$server::TeamPlay = true`, `AllowDeathmatch = false`, `AllowTeamPlay = true` ("Do not edit this line!"), all four
  `AllowTeam<Colour>` true ("allow the client to allow/disallow a given team colour") and all four
  `disableTeam<Colour>` true ("allow the server to allow/disallow a given team color"). Its `onMissionStart()` calls
  `initGlobalVars()` (`CTFstdLib.cs`'s) before the sound line.
  AI in a CTF map: each AI's death lowers its team's player count in `CTFstdLib.cs` and can hide the flag [S, read; not
  run]: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5, "Capture the flag".

**`$server::TeamPlay` is the mode played.** The engine reads it once, when the server is created: for a hosted game
from the Create Game screen's choice, for a dedicated server from its config. The stock libraries read it again for
the rules, the scoreboard and team kills (section 2.0).

**`$server::AllowDeathmatch` and `$server::AllowTeamPlay` only fill the Create Game screen's game-type list**:
Deathmatch when `AllowDeathmatch` is true or `AllowTeamPlay` false; Team Play when `AllowTeamPlay` is true. A dedicated
server never reads them [E, retail 1.000 and 1.004]. `DM_Template.cs` keeps both `true` so a host may start it either
way; a team-only map sets `AllowDeathmatch` false where it has no deathmatch drop points ("reds would be dropped on 1
base", `TDM_Balance_of_Power.cs` [C]).

**The team switches.** **On a dedicated server `$server::AllowTeam<Colour>` alone decides which teams play**
(`Red`, `Blue`, `Yellow`, `Purple`; true by default); it is the one the engine reads.
- **On the Create Game screen `$server::disableTeam<Colour>` decides.** That screen alone reads it, and greys that
  team's box. Picking a game type there ticks all four boxes again, so after that only `disableTeam<Colour>` keeps a
  team out; at Start the screen writes each `AllowTeam<Colour>` as box enabled and ticked [E, retail 1.000 and 1.004].
- **So set both**: `AllowTeam<Colour>` false with `disableTeam<Colour>` true for a team left out, true with false for a
  team used, as 9 of the 24 stock maps do (the six CTF maps, `DM_City_on_the_Edge.cs`, `Starsiege_Football.cs`,
  `WAR_Martian_Standoff.cs`) [S]. With both true for one colour the team is out in Create Game and in on a dedicated
  server. So `CTF_Template.cs` as shipped greys every team box, and a map made from it sets `disableTeam<Colour>` false
  for the teams it uses [E, retail 1.000 and 1.004].
- **Team play on**: a new player gets the allowed team with the fewest players (ties: Yellow, Blue, Red, Purple).
  **Team play off**: every new player is Red, and all are hostile to all [E, retail 1.000 and 1.004].

The mission library (`missionStdLib.cs`: ambient sounds, default callbacks, nav-marker and logging helpers) is loaded
by the game before the map script, so its functions need no `exec` [S]. The libraries already define
`player::onAdd`, `vehicle::onAdd`, `vehicle::onDestroyed`, `vehicle::onAttacked`, `setRules`, `initScoreBoard` and the
pad triggers. A callback keeps its engine name: the engine calls `player::onAdd`, `vehicle::onDestroyed` by that name.

**Defining a callback again replaces the definition of every file before it on the chain** (in load order:
`missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, a server's or a mod's library, the map script). A new
body that does not keep the old one removes death messages, scoring, team-kill handling and whatever a library
further down had added; `missionStdLib.cs`'s mission-log calls too (23 of the 24 stock maps with an `onMissionLoad()`
of their own leave its `logStandardMissionStart();` out [S]). `cs_lint.py` warns on a callback that calls none of what
the earlier definition calls, unless the map calls it elsewhere; where only a mission-log call is left out, with
`--strict`.

**The rule: copy the function from the last file on the chain that defines it, and append the additions to that
copy.** Look at the chain first (`cs_read.py` prints it, and each function that replaces an earlier definition). What
was there then still works as intended: the texts of `deathMessages.cs` are still said because the copy keeps the
`getFancyDeathMessage()` lines. Show the boundary: a comment over the copy that says where it is from, the copy's own
comments left in, a blank line, then the additions. Stock does it: `DMstdLib.cs`'s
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

**`DMstdLib.cs`'s `vehicle::onAdd()` returns for an AI only when `$server::TeamPlay` is not true.** Lines appended to
a copy of it therefore run for players only in deathmatch, and for AI too in team play: test the player number again
before them [S].

### 2.2 Campaign mission [S]

A mission script declares its briefing data, then drives the mission from callbacks and
`schedule()` polling loops:

```
MissionBriefInfo missionData
{
   title = *IDSTR_XX_TITLE;
   planet = *IDSTR_PLANET_MARS;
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

Other `MissionBriefInfo` fields seen in stock missions: `planet`, `campaign`, `dateOnMissionEnd`, `media`,
`location`, `successWavFile`, `soundvol`, and the scenes to show: `endCinematicRec`, `endCinematicSmk`, `preDebriefRec`
(section 7.1, "What the campaign shows") [S].
- **Every campaign mission has a `MissionBriefInfo` block with its `planet`,** as all 34 playable stock missions do [S].
  Without the block the campaign screens end the game [E, 1.004; not run]. Stock's nine planet tags: the skill's
  [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.
- **`nextMission` holds the next mission's file name without the `.cs`**: plain text (`nextMission = "ha2";`,
  `HA1.cs`) or a tag with that text (`IDSTR_HA0_NEXTMISSION = 00206621, "HA1";`, `mission.strings.cs`); the empty text
  for a campaign's last mission (`IDSTR_HE3_NEXTMISSION = 00202349, "";`) [S].
- **The stock mission names are not all in one case.** Small: `ha0` (`campaign.cs`), `ha2` (`HA1.cs`), `hb1`, `hd1`,
  and in the Cybrid campaign `ca4`, `cd4`, `ce4`; the others are capital (`HA1`, `HA3` ...) [S]. The campaign hands the
  name to `loadMission()` [E, 1.004], which puts it into `$server::Mission` as it gets it [S], and `==` tells `ha2`
  from `HA2` [R, 1.004]. So a script that asks which mission runs should allow for both:
  `if ($server::Mission == "ha2" || $server::Mission == "HA2")` (a proposal, in no script of the corpus; not run).
- **A field takes plain text where stock has a tag** (`title = "Convergence";`, dun_Starscaper's Post-Prometheus
  campaign), and objectives likewise (`shortTxt = "Find patrol"; longTxt = "Go to Nav Alpha and look for the
  patrol.";`, Post-Prometheus `ab2.cs`, in 14 of its mission files) [C].
- **`scrambleNextMission = true;` sends the player from this mission's debrief straight on to the next mission.** It
  is written in the block of the mission being left, beside its `nextMission`; only that mission needs the line (stock
  `HE1.cs` and `HE2.cs` each write it in their own block) [S]. The campaign screen is skipped, so there is no vehicle
  bay and no save; only the briefing and the start are offered. The player's Herc is repaired and its ammunition
  refilled, and each living squad mate's vehicle is repaired; weapons and squad members lost stay lost.
- Objective status values: `*IDSTR_OBJ_ACTIVE`, `*IDSTR_OBJ_COMPLETED`, `*IDSTR_OBJ_FAILED`; `missionObjStatus()`
  returns `ALL_COMPLETED`, `ONE_OR_MORE_FAILED`, `IN_PROGRESS` or `NO_PRIMARY_OBJS` [S]. **Setting a later objective
  to `*IDSTR_OBJ_ACTIVE` overwrites one already completed:** `cb3.cs` `startConvoy()` and `hd2.cs` `meetNTDF()` do so,
  and the mission cannot be won if the target died first [S, read; not run]. Testing for `*IDSTR_OBJ_COMPLETED` before
  the line is a proposal.
- `forceToDebrief()` ends a single-player mission (single player only). It is won when every primary objective is
  Completed or Ignore and the player is alive; otherwise it is not [E, 1.004].

**A campaign mission against a multiplayer map** (the 35 stock campaign missions against the 24 stock maps) [S]:
- **The chain is shorter.** No campaign mission calls `exec()`: what is loaded is `stdlib.cs`, `missionStdLib.cs` and
  the mission (`loadMission()` runs for it too: it deletes `onSPClientInit` with the other callbacks). With no game-type
  library there is no scoreboard, no death message and no drop-in handling: each callback is the mission's own or
  `missionStdLib.cs`'s empty one. For `vehicle::onDestroyed()` the library has not even an empty one: a mission's own
  (26 of the 35 have a plain one) replaces nothing, so there is no body to copy. The library's
  `vehicle::onDestroyedLog()`, which writes a kill to the mission log, is called by none of them.
- **It starts in `onSPClientInit()`** (all 35 define it and set their actors up there); none defines `onMissionLoad()`.
  **`onMissionStart()` (33) runs first, then the player's `vehicle::onAdd()`, then `onSPClientInit()`** [R, retail
  1.000 and 1.003r]. `onMissionStart()` holds the music, and in some missions the sides, formations and flags. So
  reset a flag in `onMissionStart()` and set it in `onSPClientInit()`, as `CA4.cs` does (`$missionStart  = false;`,
  then `true`) [S]; the other way round the reset would come last.
- **A mission must set every `$global` flag it tests at its own start**, since a plain `$global` keeps its value into the
  next mission and into a second try of the same one (section 7.1). `CA1.cs` and `CE2.cs` never reset `$missionEnd`:
  after a try that failed at the boundary their `boundCheck()` returns at once in the next try [S, read; not run].
- **There is one player.** All 35 define `player::onAdd()` and most keep his number there (`$playerNum = %this;`);
  29 define `vehicle::onAdd()` (`HA1.cs` keeps his vehicle: `$playerNum.id = %this;`); none loops over
  `playerManager::getPlayerCount()`. His death is the
  mission's to notice (`vehicle::onDestroyed()`: `if(%this == $playerNum.id) $playerNum.missionFailed = true;`, `HA1.cs`).
- **The squad comes with him:** the set `PlayerSquad` (section 7.1), named by 29 missions; enemies are sent at it
  (`order(%group.lead, Attack, pick(playerSquad) );`).
- **The sides are declared** by `setHostile()` in 9 missions, 8 of them in `onMissionStart()`, `HA1.cs` in
  `onSPClientInit()`: `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED,
  *IDSTR_TEAM_YELLOW);` in 7, only the one-team `setHostile( *IDSTR_TEAM_PURPLE );` in `HA4.cs` and `HD1.cs`. Only 4
  call `setTeam()`: the teams are in the `.mis`.
- **Every actor is in the `.mis`:** no campaign mission calls `newObject()`, `loadObject()`, `cloneVehicle()` or
  `deleteObject()`; they move what is there (`setPosition()` in 22, `dropPod()` in 15). Community campaigns do make
  vehicles in single player (dun_Starscaper's `NewObject("Dummy", Herc, 4 );`, the QSS library's `cloneVehicle()`)
  [C]. What each of the 35 `.mis` files holds (a drop point, a nav marker) and what none holds (a vehicle for the
  player, `PlayerSquad`): the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.
- **A vehicle a mission makes goes into MissionGroup** (`addToSet("MissionGroup", %v);`). Left out, it outlived the
  mission, and the next mission's load never ended (1.003r) or its campaign screen was drawn broken (retail 1.000). Put
  in, it was gone in the next mission and its id was given to one of that mission's own vehicles, so test by path, not
  by `isObject(<old id>)` [R, 1.003r and 1.000]. Stock campaign `CE2.cs` puts a vehicle into a MissionGroup subgroup the
  same way (`addToSet( myGetObjectId( "MissionGroup/Metagens" ), %vehicle );`) [S]. An enemy Herc made in
  `onSPClientInit()` (`newObject()`, `setTeam(..., *IDSTR_TEAM_RED)`, `setPilotId()`, placed, `order(..., Attack,
  pick(playerSquad))`) fights the player with or without the stock `setHostile()` pair [R, 1.003r].
- **It ends by `forceToDebrief()`** (all 35). **The argument is only the text of the box shown before the debrief
  screen** ("Current Mission Status" [R, retail 1.000]) [E, 1.004]: `*IDSTR_MISSION_SUCCESSFUL` ("MISSION SUCCESSFUL"),
  `*IDSTR_MISSION_FAILED` ("MISSION FAILED"), or words of its own (`forceToDebrief("Mission scrubbed");`, `HD1.cs`
  `fail()`) [S]; Dynamix's December 1998 beta passes reasons (`"Uplink Destroyed"`, `HD1.cs`) [S, beta]. Without one the
  box says "Mission Successful" or "Mission Failed" by the primary objectives, which alone decide the result [E,
  1.004]. Of the 146 calls in the 35 missions, 105 pass
  nothing (`win()` sets every objective completed, then `schedule("forceToDebrief();", 3.0);`, `HA2.cs`), 22
  `*IDSTR_MISSION_FAILED`, 18 `*IDSTR_MISSION_SUCCESSFUL`, 1 its own text [S].
  - **Which way it went is written into the primary objectives**, in the words of the objectives section. `win()` sets
    every one `*IDSTR_OBJ_COMPLETED` before its bare call; a loss is an objective set to failed, or left open.
    `HA1.cs`'s primary objective 4, "Harabec Storm must survive.", is only left Active: its
    `rebel::vehicle::onDestroyed()` for Harabec sets `$playerNum.missionFailed = true;` (the script's own flag, which
    the game does not read [E, 1.004]) and calls `schedule("forceToDebrief();", 5.0);`. `HE1.cs`'s
    `caanon::structure::onDestroyed()` calls `missionFailed(caanonDied)`, which sets objective 8, "Rescue Caanon
    Weathers...", `*IDSTR_OBJ_FAILED`, then `forceToDebrief();` [S].
  - The player's own death is one line, `if(%this == $playerNum.id) $playerNum.missionFailed = true;` in
    `vehicle::onDestroyed()` (`HA1.cs`, `ha6.cs`), a flag the later code tests (`HA1.cs`'s `actorTalks()` stays silent
    after it) [S].
  - The debriefing's body is the block's `successDescRichText` or `failDescRichText`, after
    `updatePlanetInventory(<mission>)` on a win (all 35); none calls `missionEndConditionMet()` or `messageBox()`. The
    reward function also writes the campaign's block from inside a mission: `campaignInfo.techlevel=4;` (14 lines of
    `missionStdLib.cs`) [S].
- **Put a mission's closing work before its `forceToDebrief()`**: in single player the engine does not call a
  mission's own `onMissionEnd()`, not after `forceToDebrief()`, the debrief, the campaign screen or the next mission's
  load [R, retail 1.000]. No mission defines one (none of the 35, no training mission, no community campaign mission of
  the corpus); what is in effect is `missionStdLib.cs`'s, which only calls `logStandardMissionEnd();` [S, C]. `HA1.cs`
  sets the objective's `status`, then calls `schedule("forceToDebrief();", 5.0);` [S].
- **Training missions are a campaign folder of their own** [S]. The game's `training\` folder holds:
  - `campaign.cs`: a `Campaign campaignInfo` block and one `TrainingMission trainingMission<n>` block per lesson
    (`desc`, `name = "training1";`, `bmp`, `playerVeh = "TR_Emancipator.fvh";`, `squadMate1`-`3` and
    `squadMateVeh1`-`3`);
  - `training1.cs` to `training4.cs`, with their `.mis` of the same names;
  - `training_fns.cs`, which each lesson `exec()`s near its top by its bare name (`exec("training_fns.cs");`),
    though stock `repath.cs` does not list the folder: a campaign's own library can lie in the campaign's folder. It
    defines `onSPClientInit()` (it reads the nav points, switches them all off with `disableAllNavPoints()`, then
    calls `initTrainer()`), `onMissionStart()` (the music, a key map, `$Client::TrainingMissionStatus =
    "IN_PROGRESS";`), `player::onAdd()`, `vehicle::onAdd()` and the pass and fail helpers.

  Each lesson defines its own `initTrainer()`, where the lesson starts: the instructor's lines as a `schedule()` list,
  then the first task (`schedule("setNavAlpha();", 115);`, `training1.cs`). A lesson ends by `TRForceToDebrief(text)`,
  the training form of `forceToDebrief()`, called through `training_fns.cs`'s `onForceToDebrief(%string)` from its
  `onMissionCompleted()` and `onMissionFailed()`, which also set `$Client::TrainingMissionStatus` [S]. The instructor
  speaks through the library's `msay(0, 1234, *IDSTR_TR1_HNTR01, "TR01_HNTR01.WAV");`: `say()` with the same
  arguments, silent once the lesson is passed or failed [S].
- **Commands only the campaign missions call:** the order menu (`addGeneralOrder`, `forceCommandPopup`), the cameras
  (`setDominantCamera`, `setPlayerCamera`, `setOrbitCamera`, `setWidescreen`, `lockUserInput`), `isSafe`, `pick`,
  `setHercOwner`, `killChannel`, the inventory commands. Only the maps call `allowVehicle` and its kin, `redrop`,
  `serverInitScoreBoard`, `getFancyDeathMessage`, `missionEndConditionMet`.

The brief's three commands, read in retail 1.000 [E]; stock calls only `MissionBriefFlush()`, in `stdlib.cs` [S]:
- `MissionBriefLoad()` takes the first `MissionBriefInfo` block, sorts the `MissionBriefObjective` blocks by
  `isPrimary` and lists the `DropPoint` blocks; it refuses while a brief is loaded;
- `MissionBriefFlush()` empties the lists and deletes the declared blocks of the three kinds;
- `MissionBriefEcho()` prints the loaded brief; nothing with none loaded [R, 1.000]. Its `CinematicSmk` line shows
  `endCinematicRec`, not the film [E, 1.004].

The objectives dialog reloads when the count of declared objectives changes; the vehicle lab's inventory goes by the
info's `planet` [E]. Not run: whether an objective declared in mid-mission shows (by that reading it should).

A choice of drop points in the briefing is one `DropPoint` block for each, its `name` the path of the drop point in
the `.mis` (`CC1.cs`, `CB1.cs` and `cd1.cs` have three); a mission with one drop point needs no block (`HA5.cs` has
none) [S; E, retail 1.000]. The form: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1, "The brief blocks".

### 2.3 Dedicated server config [S]

Plain assignments and `allow*` calls, top to bottom. This is retail 1.000's form; the stock 1.004 configs put the
`allow*` calls in `function setAllowedItems()` ("Where the calls go", below) [S].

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

**What the config is read for.**
- **A dedicated server's `$pref::` settings go in its server file** (packet rate and size among them): it runs last
  at start-up, after `master.cs`, `datLoad.cs`, `autoexec.cs` and `defaultPrefs.cs` (section 2.0) [S; R, 1.004
  server].
- **The engine reads `$server::TeamPlay` and `$server::AllowTeam<Colour>` from it once**, when `server.cs` creates the
  server. On a dedicated server `AllowTeam<Colour>` alone decides which teams play; `AllowDeathmatch`, `AllowTeamPlay`
  and `disableTeam<Colour>` are not read (section 2.1) [E, retail 1.000 and 1.004].
- A server not meant for the public lists sets both `$Server::HostPublicGame` and `$ServerHeartBeat` false
  ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7).

**`$server::DropInProgress = false;` refuses a join while a game is under way.** The joining client is told
`IDSTR_SERVER_NO_DROP_ERROR`: "This server does not allow drop-in progress.  You may only join this server while a
game is being set up." [S, `gui.strings.cs`]. A game mode that lets some players back in keeps its own state instead
[C]: `OVStdLib.cs` 3.5 (Orogogus, Pincushion, Dolf Kooz) marks each player in `player::onAdd`
(`%player.OVstate = "wait";`, then `"alive"`, `"dead"`, `"tked"`). Its `vehicle::onAdd` destroys, 3 s after it is
added, the vehicle of a player who drops once the game is under way (a late joiner or one already killed):
`schedule("healObject(" @ %vehicle @ ", -50000);", 3);` (Dolf Kooz's comment: "i tried 1 second but wasn't long
enough"), with `Say(%player,0,"Sorry, you can't join until the next game.");`. It does not when
`$OVjoinGameInProgress` is set or the game has not started; a team-killed player may drop again [C].

**The game cycles the mission list itself; no script has to** [R, 1.004 and 1.000; nobody joined]. When a mission
ends, the game loads the next `$MissionCycling::Stage<n>`, and after the last one `Stage0` again. A `$server::Mission`
that is not in the list is played first, then `Stage0`. A stage naming a map that does not exist stops the cycle: the
console shows `exec: invalid script file <name>.cs.` and `loadObject: Error reading file`, and the server stays up
with no mission (no fall-back to `Stage0` within 300 s). An empty last stage (`$MissionCycling::Stage6 = "";`) is not
a missing map: it marks the end of the list, in Dynamix's 1998 beta server files [S, pre-release] and in community
configs [C]; stock 1.004's configs leave it out [S]. With or without it the list goes back to `Stage0`: two maps and
`Stage2 = "";` played A, B, A, B, A, as two maps alone did [R, 1.004 and 1.000]. Not run: an empty stage with more
maps after it.

**`$server::TimeLimit` counts in minutes from the first drop-in (`onMissionStart`), not from the load.** With a player
only joined (JOIN GAME never pressed), or nobody joined, it ends nothing [R, retail 1.000 server, 1.003r client]. It
does not start again at a later drop-in or when everybody leaves; it is read once, when the server is created, and 0,
blank or more than 1440 means 1440 minutes [E, 1.004; not run]. Ending a map when its last player leaves:
[`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 4.

Other `$server::` variables in stock configs: `MassLimit`, `CombatValueLimit`, `TeamMassLimit`,
`TeamCombatValueLimit`, `TechLevelLimit` (0–128), `AllowMixedTech`, `FactoryVehOnly`,
`AllowTeamRed/Blue/Yellow/Purple` [S]. `$server::UDPPortNumber` is set by stock `server.cs`, 29001 when it is empty,
the next port up when a start there fails, 20 tries [S]. No stock config sets `$server::SpawnLimit`: stock has it
only as `stdlib.cs`'s commented example, `//   $server::SpawnLimit = 99;`, and in `missionStdLib.cs`'s
`logStandardMissionStart()`, which writes it to the mission log when it is set [S]; the engine sends it to each joining
client [E, retail 1.000].

**`$TelnetPort` and `$TelnetPassword` open a dedicated server's console to a telnet program.** Dynamix's lead
programmer gave the two for `autoexec.cs` (`$telnetPort = 15000;`, `$telnetPassword = mypass;`, his `.plan` of 22 June
1999), and stock 1.004's `console.cs` has them commented out, the port "greater than 10000 and less than 65000" [S];
community configs set them in the server file [C]. It works on 1.004 [R, 1.004]. Never set the port without a password,
and set the password first (the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 3).

**`$server::dynamix = true;` and `$server::wonnet = true;`** on the host each put a logo before the server's name in a
client's JOIN GAME list: a red "Dynamix" logo, a red "WON" logo (the mark the public WON servers carry); with neither
set there is none [R, 1.000 server, 1.003r client; each set at the map file's top level]. Not run: both at once, set in
a server config, any effect besides the list. Stock
`gui.strings.cs` names the two pictures, `IDBMP_ICON_WON` (`icon_won.bmp`) and `IDBMP_ICON_DYNAMIX` (`icon_dyn.bmp`) [S].
No stock script sets either; 12 community maps (7 of them D.I Juice's) carry `// $server::wonnet = true;`, commented out [C].

**What the host's fields mean, in Dynamix's manual** (the Pilot Guide's Host Menu pages; the `$server::` variable of
the same name is matched by name only: the manual names no variable) [S, Pilot Guide]:
- the time limit is in minutes, blank for none; a multiplayer game lasts 24 hours (1,440 minutes) at most;
- the frag limit is kills by one player, and ends the game;
- the spawn limit is how often a player comes back after being killed; then "the game will end for that particular
  player";
- the tech level, combat value and mass limits are per vehicle; combat value and mass can be set per team too;
- at least two teams; drop in progress lets players enter a game already running; factory vehicles only allows only
  the preset vehicles;
- a dedicated server holds "about twice as many players" as a hosted one; a host should set up the vehicles before
  creating the server, as loading vehicles and components while hosting lags the players.

**A `$server::` switch does what its name says when `TRUE` and the opposite when `FALSE`, and the game behaves so.**
**`$server::AllowMixedTech = TRUE;` lets human vehicles use Cybrid components and Cybrid vehicles human ones; `FALSE`
keeps each to its own.** The manual's Vehicle Depot page says the same (it lists the other side's components "when the
Tech Mixing option is utilized"). The two stock Cybrids-against-humans configs (`Server_CVH_CTF.cs`,
`Server_CVH_CTF_Limited.cs`) set `FALSE` ("no tech mixing", Dynamix's comment on such a map, `CTF_Titanic_Assault.cs`),
the other CTF configs `TRUE` [S]. The manual's Host Menu sentence, "If this option is enabled, Cybrid vehicles are not
allowed to use human components", reads the other way round.

**From Dynamix's patch readmes** (1.003 and 1.004) [S; not seen in a run unless said]:
- **`$server::TeamDamage = false;` cuts damage between team-mates in multiplayer to 1 percent of its amount.** The
  default is true on 1.003 and false on 1.004, so a 1.004 server that wants full team damage sets
  `$server::TeamDamage = true;` [E, 1.003 and 1.004]. The readmes: 1.003 turns team damage off with
  `$server::TeamDamage = false;`; 1.004 says "Team damage now defaults to off" [S]. Set it at the top of the
  `Server_*.cs` config (dedicated) or the map script (hosted), or in `autoexec.cs` for every mission. Retail 1.000 and
  1.002 have no such variable [E]; no stock script sets it [S]; about 200 community scripts set it [C]. The cut is for
  every pair that is not hostile, not only for team-mates; in single player it is to 10 percent [E, 1.004; not run].
- **Since 1.003 `allowVehicle(all, false)` acts on every vehicle, cheat vehicles included**, so `allowVehicle(all,
  false); allowVehicle(30, true);` allows only Emancipators. Earlier it left the cheat vehicles allowed.
- **The game does not run a `disallow.cs` by itself** [R, 1.004 and 1.003r]; a script that wants one `exec`s it, as
  the community map `DM_Prometheus.cs` (sshmaps) does [C]. The 1.003 readme says it is "called on the server *after*
  the mission is setup and after any server scripts are called, so that it has the last word on what vehicles are
  allowed", and that by default it disallows the cheat vehicles. Yet a loose `disallow.cs` (in the game folder or in
  `scripts\`) did not run at the first load, at a mission change, or with a player joined and dropped in [R, 1.004 and
  1.003r], and no stock script `exec`s it [S]. Dynamix's own copy is in the `scripts.vol` of the German discs: a list
  of `allowVehicle(<id>, false);` lines, under the note that a mission calling `allowVehicle(all,true);` undoes them
  [S]. Sierra's Starsiege Players site offered one too, nearly the same list without the note (its author is not named).
- **Before 1.004 a client's own data and vehicle files are taken as they are**: on retail 1.000 a client's loose
  `datHerc_rb_oly.cs` with `hercRot` doubled turned its Olympian in place faster (99 deg/s against the stock 75) on a
  stock server, and a client's vehicle file with AntiGrav on both special mounts (5 t lighter: it accelerates and turns
  faster) was kept as sent, both with no kick and no message [R, retail 1.000 server and client]. Not run on a 1.004
  server.
- **1.004: "All vehicle data is now downloaded from the server"**, so a data mod runs on the server. The community's
  "no scap-pop" mod is one column, the shield capacitor's `selfDamage` set to 0 (`newCapacitor ( 845 ,
  ShieldCapacitor, 1500 , 25.00 , 0.0 );` in place of stock's `0.1`, `datintmounts.cs`); changed on a client it has no
  effect on 1.004. A server admits only 1.004 clients unless `$allowOldClients = true;` (stock `console.cs` sets it
  `false`), which gives up that protection. A community server admin wrote in 2002, after 1.004, that a client without
  the server's data mod keeps its own limits [C].
- **An older client and a vehicle id it does not know** [R, 1.000 server, 1.003r and 1.000 clients]:
  - **The join is refused when the client has one vehicle chassis more or fewer than the server**: "CONNECTION
    REJECTED. CLIENT AND SERVER DISAGREE ON THE NUMBER OF VEHICLE CHASSES AVAIALABLE" (`IDSTR_CN_ERR_BAD_NUM_VEHICLES`,
    stock `gui.strings.cs`; also `..._BAD_NUM_WEAPONS`, `..._BAD_NUM_COMPONENTS`) [S; R].
  - **Every id, vehicle, weapon or component, is to match between server and client**: a new one goes into every
    client's files. What an existing vehicle or component does, the server may change, and its clients get the change. A client may
    not add anything of its own: a server disallows that, as cheating.
  - **A client does not get a new vehicle's data from the server.** A 1.003r or 1.000 client stopped drawing when the
    server made, after the join, a Herc of an id only the server's script defined (a stock Olympian in its place did
    not stop it). With the id defined by the same file on both before the join, the client drew the new Herc.
  - Not run: the same count with other values on the client; a 1.004 client.
- **Vehicle values are not reset between multiplayer sessions** (a known issue in the readme): a client that played a
  modded 1.004 server can keep some of them on a 1.003 server. On the server too, a stock Herc id defined again by
  script stays defined after a mission change in the same process: a Herc of that id made in the next mission reads the
  new name [R, 1.004 and 1.000; only the name was read].
  - **A Herc id defined again mid-mission can change the Hercs of that id already in the field**: a `hercPos` with
    `minPosVel` above `maxForPosVel` (3 against 2) stopped every Herc of the id, those made before too; with
    `minPosVel` 1 those made before kept the stock speed and those made after crept (about 0.5 m/s) [R, 1.000].
  - Not known: whether a Herc a script made survives a mission change on 1.004. In one map they were gone after the
    change; the same map with its own `onMissionEnd()` holding only `missionStdLib.cs`'s line
    (`logStandardMissionEnd();`) kept them, as 1.000 does [R, 1.004 and 1.000]. Without that copy the definition in
    effect is `missionStdLib.cs`'s, the same line [S], so the run does not show what removed them.
- **Cheat commands such as `allowWeapon` no longer work from a multiplayer client**; the server reaches them with
  `focusServer()` "for the purposes of setting up mods". **A map's `.cs` needs no `focusServer()` around its allows**:
  stock maps make their allow calls bare, in `setDefaultMissionItems()` (retail 1.000's `DM_City_on_the_Edge.cs`:
  `allowVehicle("all", true)`; `WAR_Martian_Standoff.cs`: `allowComponent(830, FALSE)`) [S]. The community's
  `focusserver(); ...; focusclient();` lines are typed at a host's console (`console_basics.txt`: "After typing
  focusServer(); You must type focusClient();") or written for both uses (`enableFlyers.cs`, run "at the top of your
  map's script" or from the console) [C].
- 1.004: chat wav files longer than 15 seconds are ignored; `ignorePlayer(id, true|false)` blocks a player's chat, with
  the id from `playerList()`.
- 1.004, read in its code [E, 1.004, not run]: text in the Internet Chat (IRC) is no longer read for
  markup tags, except fonts; a private "to target" chat sent with no target no longer goes to everyone.

**The allow commands' keywords** [S]:
- `allowVehicle`: `all all_tanks all_hercs all_human all_cybrid display`, or a vehicle id (the list below);
- `allowWeapon`: `all all_common all_human all_cybrid all_alien all_ammo all_energy all_locking display`, or a weapon
  id (stock `Server_TDM.cs`: `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` and one line per
  weapon);
- `allowComponent`: `all all_common all_human all_cybrid all_alien display`, or a component id.
- **`TRUE`/`FALSE` and `true`/`false` are the same**, and the keyword may be bare or quoted: stock writes
  `allowComponent(200, TRUE);`, `allowComponent("all", true)` (retail 1.000), `allowVehicle(all, FALSE);` [S].
- **They take two arguments on a multiplayer server.** With a third, a count, as one community command list gives it
  (`SS function.doc`: `allowComponent(133,true,1);#allow one(1) zeta reactor` [C]), `allowComponent` and
  `allowWeapon` print their usage text, change nothing and return `False` [R, 1.004 and 1.000]. Stock campaigns set
  counts with `inventoryComponentSet(planet, id, amount)` and `InventoryComponentAdjust(planet, id, n)` instead [S].
- **Every call returns `False`**, two arguments or three, so only `display` with its second argument
  (`allowComponent(display, true);`) shows whether it worked [R, 1.004 and 1.000].

**Where the calls go, and who has the last word** [S, C]:
- **Retail 1.000's server configs** (`Server_ATR_DM.cs` and the others) call `allowVehicle`, `allowWeapon`,
  `allowComponent` at the file's top level, once when the server starts. **The twelve stock 1.004 configs**, and
  community configs (98 server files), put the same calls in `function setAllowedItems()`, under the comment "These
  items will be allowed by default -- your mission script can change these by calling allowVehicle, allowComponent, or
  allowWeapon".
- **On 1.004 a map's own top-level calls win.** Stock 1.004's `loadMission()` (`stdlib.cs`) calls
  `setAllowedItems();` just before `exec(<map>.cs)`, so the config's list is set again at every mission and the map's
  calls run after it [S]. ShatteredStar's `MvI_BridgesSS.cs` calls `setRules();` at its top level, which disallows
  single ids (`allowComponent(845,FALSE); //scap`) and says so in its `setGameInfo` text [C].
- **A reset at the head of `setAllowedItems()` keeps one map's list out of the next mission.** The 40 community
  configs of one form open it with `exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE);`
  [C]; stock 1.004's `Server_CTF_ALL.cs`, `Server_DM_ALL.cs` and `Server_TDM_ALL.cs` are that form [S]. Every stock
  1.004 config's `setAllowedItems()` turns all vehicles off first (`allowVehicle( all, false);`, or
  `exec("defaultVehicles.cs");`, which does), so under it a map's own `allowVehicle(9, true)` does not carry into the
  next map [S, read from the code; not run].
- **Under a retail 1.000 config, and in a hosted game, a map's allow call stays in force on the next map** unless that
  map or the config sets it again. Nothing in the stock scripts sets the list again between missions: 1.000's
  `loadMission()` calls no `setAllowedItems()`, and a hosted game's is the empty one of stock `console.cs`'s client
  branch [S, read from the code; not run]. A server that wants each map's list to stand alone uses the resetting
  `setAllowedItems()` above.
- **Stock `multiplayer\defaultVehicles.cs`** (added by the 1.004 patch) turns every vehicle off (`allowVehicle( all,
  false);   // first turn them all off`) and on again one by one: the Hercs and tanks a player can pick. The Flyers
  stay off (`allowVehicle(   9, false );  // Banshee Flyer`, 110 Knight's Banshee, 91 Cybrid Advocate, 93 Cybrid
  Consul Bomber), as do the transports and the single-player, cinematic, pirate, rebel and cargo ids (9, 18, 19,
  27-29, 40, 42-45, 50, 51, 60-73, 90-96, 110, 111, 130-138, 150) [S].
- **A ban for every map goes in `setAllowedItems()`**, after that reset, on a server whose maps do not allow the item
  again. `setDefaultMissionItems()` is not that place: Dynamix's comment over it says "called by the create
  multiplayer shell to initialize the vehicle, component, and weapon list" (`multiplayerStdLib.cs`), the Create Game
  screen. Its body is empty in 1.004 and three allow-all lines in retail 1.000; retail 1.000's stock maps that allow
  all do it there (`CTF_City_on_the_Edge.cs`: `allowVehicle("all", true); allowComponent("all", true);
  allowWeapon("all", true);`) [S].
- **A ban does not reach AI vehicles a script makes.** An AI Olympian made by `newObject()` or by `loadObject(name,
  "Olympian.fvh")` kept and fired its weapons (105, 107, 115) with all of them banned by `allowWeapon()`: their stored
  files hold the stock loadout [R, retail 1.000 server; turrets not run]. Pincushion said so in the tJY thread "OV -
  Overrun" ("you can ban the Sguns (or anything) for players but the AI (including turrets) will still use them") [C].
- **Nor does a ban reach a player's vehicle that already carries the item.** Banned while the vehicle was in the
  field, the items stayed fitted and kept firing; after a mission change to a map that makes the same bans, the player
  dropped in again with the same saved vehicle, everything fitted, and no message [R, retail 1.000 server, 1.003r
  client]. Not run: whether the vehicle depot refuses a banned item when a player builds or changes a vehicle there.
- **To keep an item out of the field, a script reads what a vehicle carries in `vehicle::onAdd()`** [C]. Gen. Raven's
  Console Stuff, under "Ban Inviso Predators" ("Kills on spawn if they have a Predator with Carlam armor"), walks
  `getComponentCount(%v)` and `getComponentId(%v,%i)` and for id 926 gives
  `healobject(%v,-50000);messagebox(%p,"Inviso-Predators are not allowed in this server.");` (as printed there, its
  `while` loop lacks the `%i++`) [C]. Item checks mostly kill at once in the handler (Gen. Raven's `CTF_Dark_Side.cs`,
  for the cloaks 830 and 831); `DF_SkillTest-r.cs` does it 3 s later by `schedule()`. Most delayed kills in
  `vehicle::onAdd()` are for a player who joins late (1 s, Com. Sentinal's `DED_Defend_Alexandria.cs`) [C].

Vehicle ids used by `allowVehicle` [S]: 1 Apocalypse, 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk,
6 Paladin, 7 Myrmidon, 8 Disrupter; 10–17 the Knight versions in the same order; 20 Seeker,
21 Goad, 22 Shepherd, 23 Adjudicator, 24 Executioner, 25 Bolo, 26 Recluse; 29 Prometheus;
30 Emancipator, 31 Avenger, 32 Dreadlock, 33 Olympian; 35–37 Metagen Seeker/Goad/Shepherd;
40 Harabec's Apocalypse, 41 Predator, 42 Caanan's Basilisk; 50 Pirate Apocalypse,
52 Pirate Emancipator; 55/56 platinum Adjudicator/Executioner.

### 2.4 Settings files [S]

The last seven files of the second table in section 2, one paragraph each; when each runs is in section 2.0 or in its
paragraph.

**`autoexec.cs` is the user's start-up file**, a loose file in the game's `Scripts` folder, not in `scripts.vol` (the
retail install and the betas) [S]. `datLoad.cs` runs it at every start, on a dedicated server too (section 2.0). It:
- runs `defaultPrefs.cs`: `if (isFile("defaultPrefs.cs") != "") exec("defaultPrefs.cs");` [S]. The test is always
  true, as `isFile()` returns `True` or `False` (section 8.1); an `exec()` of a missing file only prints an error;
- sets the `$Console::*` values;
- binds Dynamix's alt camera keys, nine lines from `bind( keyboard, make, alt, 1, to, "flybyCamera(5, -6, 40, 2);");`
  to `bind( keyboard, make, alt, 9, to, "focusCamera(player);");` (1.004 lines 34-42; retail 1.000 31-39) [S];
- in 1.004 only, also `if ($me::enableMissionEditor) Console::enable(true);` and `bind( keyboard, make, alt, f5, TO,
  "meModetoggle();");` (line 44) [S, stock `autoexec.cs`].

Community copies add `Console::enable(true);` (][)ull's Player Admin) [C]. A key bind made with `bindCommand` goes in
the player's key map, not here ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 4).

**`keyMaps\*.cs` are the key maps**: `newActionMap(Herc)` or `editActionMap(Herc)`, then `bindAction(keyboard,
make|break, [shift|control|alt,] key, TO, IDACTION_NAME [, value])` [S]. **Esc, Ctrl+E and Ctrl+F are the engine's**:
it writes `IDACTION_EXIT_SIM`, `IDACTION_EASY_CAMERA` and `IDACTION_FLY_CAMERA` into `gameActions.sae` itself whenever
the play screen changes, replacing what a key map bound there [E, retail 1.000 and 1.004]. So a key map binds its own
`gameActions` actions to other keys. The two camera actions do nothing unless the engine's own console flag (a hidden
GUI button) is set [E, retail 1.000 and 1.004]; in play the two keys changed nothing, with the console enabled by
`Console::enable(true);` or not [R, 1.000 server, 1.003r client] ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 3).
**`IDACTION_USE_PROJECTILE_CAM` and `IDACTION_AUTOTARGET` do nothing when bound**: each has a name and a default row
(`actionTable.cs`) [S] and no code behind it [E, 1.004]. Some community key maps bind the first [C].

**`master.cs` holds the master server list and the ping settings; a replacement keeps every line** [S]. Stock
`master.cs` (a loose file in `Scripts`), whole: `$Inet::Master1` to `3` (`"IP:ss1m1.masters.dynamix.com:29000"` ...
`ss1m3`), `$inet::IPBroadcast1 = "IP:broadcast:29001";`, `$inet::IPXBroadcast1 = "IPX:broadcast:29001";`, and under
`# times here are in ms` `$pref::maxConcurrentPings = 20;`, `pingTimeoutTime = 1500;`, `pingRetryCount = 2;`,
`maxConcurrentRequests = 10;`, `requestTimeoutTime = 3000;`, `requestRetryCount = 2;` [S]. Artimae's 2013 community
copy keeps them all, with new master addresses [C]. Each address begins with `IP:`, and the numbers have no gap [E,
1.004] (the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4). `motd.cs` holds the `$motd` text.

**`defaultPrefs.cs` holds the Options screen's settings, and the game writes it**: `$pref::*` then `$IRC::*`
assignments in name order, each value in quotes as text (`"0.0"`, `"True"`, `"10"`; the stock presets write them so
too) [S].
- **Its writers** are the main menu's Quit, the Options screen, the in-game prefs pop-up and the first start; never a
  dedicated server [E, 1.004: those screens are its only writers]. Stock `stdlib.cs` holds the same as
  `saveDefaultPrefs()` (`export("$pref::*","defaultPrefs.cs"); export("$IRC::*", "defaultPrefs.cs", true);`); no
  script calls it [S].
- **`autoexec.cs` runs it at start-up**, on a dedicated server too (section 2.0) [S]. A client script sets a value in
  `autoexec.cs` below that `exec` (the later line wins); a dedicated server sets its own in its server file, which runs
  after it (section 2.0) [S]. The Options screen's CANCEL runs the file once more, so a pref that a script has changed
  since the start goes back to its saved value [E, 1.004; not run].
- **The names, matched to their Options labels by name only** (`gui.strings.cs`, the Pilot Guide's Options pages)
  [S]: `sceneryDetail`, `vehicleDetail`, `fxDetail`, `autoDetail` the Graphics sliders SCENERY DETAIL, VEHICLE DETAIL,
  SPECIAL EFFECTS DETAIL, AUTO DETAIL AGGRESSIVENESS (`"0.0"` to `"1.000000"`); `softwareTranslucency` object
  translucency (software only); `waitForVSync` SYNC WITH MONITOR REFRESH (hardware only; in 1.004 it acts only under
  Glide [E, 1.004]); `chatCensor` CENSOR CHAT MESSAGES (the words of `censor.cs`, cut from incoming chat);
  `backturnReversed` INVERT REVERSE TURN; `packetRate` PACKET RATE (4-15 a second, 10 by default); `PromptToRecord`
  and `RecordTimeOut` (minutes, 0 for no limit) the Recordings option; `Display::gammaValue` GAMMA; `CDAudioOn`,
  `CDAudioVolume`, `2DAudioVolume`, `3DAudioVolume`, `playShellMusic` the sound settings; `SoundSystem` None, Direct
  Sound or Direct Sound 3D (`useDSound`, `useDSound3D`, `useAureal3D`, `useLive3D` beside it, by their names the sound
  drivers); `GWC::SIM_WINDOWED_DEVICE`, `SIM_FS_DEVICE`, `SIM_IS_FULLSCREEN`, `SIM_FS_WIDTH`, `SIM_FS_HEIGHT` the
  display settings. `OpenGL::*`, `mipcap`, `3DCardType` have no Options label.
- **`$pref::packetRate` 4 on a client**, set by its script at the main menu before the join, about doubled the time to
  the server and back and the gap between where the client and the server had its moving vehicle, against the stock
  10; the frame rate stayed the same [R, retail 1.000 server, 1.003r client, both on one PC]. Of the server's and the
  player's packet settings the lower one counts [E, 1.004]: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4.1.
- **SCENERY DETAIL is the detail of the terrain as well**, and the setting that moved a client's frame rate most
  (section 3, "A client's frame rate follows how far the ground in view reaches").
- **`$pref::OpenGL::VisDistCap` does nothing in 1.004:** the name is there and nothing reads it [E, 1.004]. In 1.003 it
  is one more limit on how far the ground is drawn under OpenGL [E, 1.003]; on a retail 1.000 client 750 in place of
  4000 did not change the frame rate [R, retail 1.000, one run]. On a 1.003 or 1.003r client the value comes from
  `scripts\3DHardwareCard.cs`: at the splash screen the game runs the function that file names for
  `$pref::3DCardType`, `OptionsVideo::setUpGenericOpenGL()` for an unknown card, and it sets 750; community packs
  changed the file to 4000 [S, C; E, 1.003; not run]. How far a 1.004 player sees: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9,
  "How far a player sees".
- **The mipmapping defaults on a retail 1.000 client** (`$pref::OpenGL::DontBuildMipMaps` `True`,
  `$pref::OpenGL::NoMipmapping` `False`, both set by the exe) draw dark lines along the terrain squares; the 1.003r
  client draws none. `$pref::OpenGL::NoMipmapping = "True";` in `defaultPrefs.cs` took the lines off the hills;
  `DontBuildMipMaps "False"`, `NoPalettedTextures "False"`, `$pref::forceTrilinear "False"` and `$Gui::DebugAI` changed
  nothing [R, 1.000 server, 1.000 client]. Not judged: how the terrain looks at a distance with mipmapping off.
- **`GWC::SIM_FS_DEVICE`** written as `"Glide"` or `"Software"` into `defaultPrefs.cs` before the start changes the
  device the game draws with; set by a script at the main menu, before a join, it changed nothing [R, retail 1.000
  client]. The scripts that switch the device also call `setFullscreenDevice()` (section 3, "The display device").
- Stock `console.cs` sets `$pref::canvasCursorTrapped=false;` on a command-line server (with the console on) [S].
- **A stock mission changes a pref in play and puts it back**: in its cinematic, when scenery detail is under 0.3 and
  effects detail 0.91 or more, `CA4.cs` sets `$pref::fxDetail   = 0.8;` and restores the player's value 20 s later
  (`$fxDetail = $pref::fxDetail;` first, then `schedule( "$pref::fxDetail = $fxDetail;", 20.0);`) [S].

**`playerPrefs.cs` holds the player's `$client::*` values, and the game writes it** (the exe holds
`export("$client::*","playerPrefs.cs");` [E]; no stock script writes it). Stock `stdlib.cs`'s `loadPlayerPref()` runs
it at each entry to the vehicle bay: `if( isFile("playerPrefs.cs")) exec( "playerPrefs.cs" );` [S, R]. The first time
is at the main menu, after `master.cs` and `autoexec.cs` have run [R, 1.004, 1.003r and 1.000 clients]. It holds, in
name order: `$client::Name`, `SquadName`, `Team`, `Vehicle` (a vehicle file, `"Myrmidon2.veh"`), `InputConfig`
(`"Keyboard_Mouse.cs"`), `ConnectionType`, `ConnectTo` (`"IP:<addr>:<port>"`), `$client::autoDrop` first when set, and
the column widths of the game's lists, `$client::GFLServerList0` ... (with `...Pos0`, `...Sort`, `...SortInc` in a
later form) [R]. Names are not case-sensitive: `$Client::Camera` and `$client::Name` are written side by side. It
holds no `$pref::` value; two installers ship one that does (ATR 2's `Starsiege/playerPrefs.cs`, Nightfall 1.1's) [C].

**`ircdefaults.cs` and `datIRC.cs` hold the Internet Chat (IRC) client's settings, all client side**: no map, server
or mod script of the corpus reads or sets a `$IRC::` value [S, C].
- **`ircdefaults.cs`** (in `scripts.vol`, `// Default IRC values`) sets `$IRC::Server = "";`, `$IRC::ServerPort =
  6667;`, `$IRC::NickName = "";`, `$IRC::RealName = "Starsiege Player";` (the German disc `"Starsiege-Spieler"`, the
  French `"Joueur de Starsiege"`), `$IRC::AutoReconnect = true;`, `$IRC::ShowJoinLeave = true;` [S]. No script execs
  it: the exe runs it on a start with no `defaultPrefs.cs` (the first start, or after the file was deleted), before
  the detail preset, and from the Options screen's DEFAULT button [E, retail 1.000]. That start-up check runs at the
  splash screen, so on a client only: a dedicated server with no `defaultPrefs.cs` gets no preset and no
  `IRCDefaults.cs` [E, 1.004; S, `console.cs` loads the splash screen only `if (! $CmdLineServer)`].
- **`datIRC.cs`**, the last `exec` of stock `datload.cs` (after `autoexec.cs`), defines the preset channels as data
  blocks, `IRCChannel channel1` ... `channel6`, each with `name` and `topic`: `#Starsiege`, `#Starsiege-Beginners`,
  `#Starsiege-Multiplayer`, `#Starsiege-Squads`, `#Starsiege-Tactics`, `#Starsiege-Troubleshooting` [S]. Every
  `IRCChannel` block of the corpus is named `channel` and a number, 1 to 7 [S, C].
- **The game writes every `$IRC::` value into `defaultPrefs.cs`.** Copies it wrote (Nightfall 1.1's, an install's) also
  hold `$IRC::MsgHistory "50"`, `$IRC::OnInSim "True"`, `$IRC::Server1 "irc.dynamix.com"`, `$IRC::Port1 "6667"` [C].
  `Server<n>` and `Port<n>` are the CHAT SERVER LIST, numbered from 1: the exe holds `$IRC::Server%d` and
  `$IRC::Port%d`, read by the connect box's server list and the Options screen and written when the Options screen is
  left [E, retail 1.000]. Stock `gui.strings.cs` names the defaults `IDSTR_DEFAULT_IRC_SERVER` `"irc.dynamix.com"`,
  `IDSTR_DEFAULT_IRC_PORT` `"6667"`, `IDSTR_DEFAULT_IRC_SERVER2` `"irc.won.net"` [S].
- **The names, matched to their labels by name only** (`gui.strings.cs`; the Pilot Guide's Chat page and its Internet
  Chat connect screen) [S]: `NickName` NICKNAME:; `RealName` REAL NAME: (the name shown at a channel's join and leave
  and to `/whois`); `AutoReconnect` AUTOMATICALLY RECONNECT:; `ShowJoinLeave` the connect box's "show join/leave
  messages"; `Server` and `ServerPort` the server picked in the connect box's list (irc.dynamix.com:6667 is always in
  it; the Pilot Guide: it "may not be modified or removed"); `MsgHistory` no label. `OnInSim` is the Chat page's
  DISCONNECT FOR NETWORK GAME: (`IDSTR_DISCONNECT_IN_SIM`): true is No, stay connected; false is Yes. The host and join
  screens disconnect the chat when a game starts only if it is false [E, retail 1.000].
- The exe also reads `$IRC::LogFile`, `$IRC::UseLogFile`, `$IRC::censorChannel` and sets `$IRC::InviteChannel`,
  `$IRC::InvitePerson` when the player is invited [E]; no script of the corpus names them.
- **A `master.cs` can set `$IRC::` values and add channels.** Artimae's 2013 community `master.cs` adds `IRCChannel
  channel7{ name = "#wtc"; topic = "Connect to the new IRC channel."; };` and sets `$IRC::Server1 =
  "irc.dynamix.com";`, `$IRC::Server2 = "irc.freenode.net";`, `$IRC::NickName = $client::name;` (its comment: "Name
  you currently use in game is automatically set as your IRC Nickname") [C]. Stock `console.cs` runs `exec(
  "master.cs" );` (1.004 line 177, retail 1.000 line 165) before `exec( "datLoad.cs" );` (1.004 line 185, retail 1.000
  line 173), which runs `autoexec.cs` (and so `defaultPrefs.cs`) and then `datIRC.cs` [S]. So a `$IRC::` value that
  `defaultPrefs.cs` also holds replaces `master.cs`'s (the later line wins), and `channel7` stands beside `datIRC.cs`'s
  six (another name).
- Pre-release discs: the Players Council beta of 7 Oct 1998 sets `$IRC::server = "198.74.38.222";` in `console.cs`;
  that of 28 Oct 1998 `$IRC::Server = "us.undernet.org";` and `$IRC::PresetChannels = "#starsiege;";` in
  `IRCDefaults.cs` [S, pre-release].

**`prefs133.cs` … `prefs333.cs` are seven stock presets of the four detail sliders**: scenery, vehicle and effects
`"0.0"` in 133 and 166, then `0.45`, `0.59`, `0.69`, `0.85`, `0.95`; `autoDetail` `0.0` to `0.3`; the same other
options in all (`packetRate` `"10"`, `RecordTimeOut` `"0"`, the volumes). No script runs them [S].
- **The exe runs one only on a start with no `defaultPrefs.cs`**, at the splash screen, so on a client only [E, retail
  1.000; the splash screen E, 1.004]. A player's own `defaultPrefs.cs` is never replaced by a preset at a start. The
  Pilot Guide: "Starsiege auto-detects your system capabilities the first time you run the game and sets your initial
  defaults accordingly" [S].
- It measures the processor's clock in MHz (500 ms; one with no clock counter counts as 166), runs
  `exec("IRCDefaults.cs");`, then the preset, then `saveDefaultPrefs();` [E, retail 1.000]. The preset by clock: up to
  140 MHz `prefs133`, 172 `prefs166`, 210 `prefs200`, 240 `prefs233`, 280 `prefs266`, 310 `prefs300`, 450 `prefs333`.
  Above 450 MHz retail 1.000 runs `exec(prefs0);`, a file the game does not ship, so the sliders keep the exe's own
  values (not run).
- The Options screen's DEFAULT button measures again and runs `exec("Prefs%i.cs");` and `exec("IRCDefaults.cs");` [E,
  retail 1.000].

### 2.5 A player in a Flyer [C; R, 1.000 server, 1.003r client]

Dynamix never made Flyers fully playable; the community has made them partly so [C]. What a map needs:

- **Allow the ids and copy `enableFlyers.cs`'s two parts** [C]. The community's file (MIB Flyer Expansion Pack 2.0;
  the same code in Com. Sentinal's SentMod) is run "at the top of your map's script" or from the console. It calls
  `allowVehicle` for the eleven flyer ids between `focusserver();` and `focusclient();`, and its comments give each
  other part its job:
  - "Let flyers take-off on spawn": `function vehicle::onAdd(%vehicleId) { order(%vehicleId, guard, 0); }`. It
    replaces the chain's `vehicle::onAdd()` (so copy the chain's body into it, section 2.1), and it orders every vehicle
    that is added, not only flyers;
  - "Auto-reload for the flyers": a `schedule`d `autoReload()` reloads every player's Banshee, Knight's Banshee or
    Advocate every 5 s (`reloadObject(%vehicleId, 99999)`). `isFlyer(%vehicleId)` there is true when
    `getVehicleName(%vehicleId)` reads `Banshee`, `Knight's Banshee` or `Advocate`; the copy in the M.I.B. Map Pack
    6-1 reloads every player's vehicle, with no `isFlyer()` test [C].

  With `allowVehicle(9, true);` at the top level of the map's script (no `focusserver()`, on a dedicated server) and
  that `vehicle::onAdd()`, a player's Banshee took off and flew on, also after the client posted speed 0 and stop [R,
  1.000 server, 1.003r client]. The throttle does nothing because the server keeps the autopilot on for every flyer;
  pitch and roll are taken once the player binds keys to them [E, 1.004].
- **A Flyer needs a computer.** A vehicle file whose Banshee had none was refused in the wait room with "THIS VEHICLE
  IS UNPILOTABLE BECAUSE IT DOES NOT HAVE A COMPUTER." and nothing dropped; with computer 801 in that mount it flew
  [R, 1.000 server, 1.003r client]. The stock Banshee 9 gives its computer mount nothing (`defaultMountables( 100,
  200, 0, 926 )`, stock `datFlyer_tr_bans.cs`; the data skill, Weapons and projectiles, "Both stock Banshees") [S],
  and stock has no loadout file of a Flyer; the xj9 mod ships 46, 36 of them Banshees [C]. The file that flew was
  built from stock `HA1.mis`'s Banshee record. Stock `gui.strings.cs` has the same kind of text for a missing reactor
  and engine (`IDSTR_MISSING_REACTOR`, `_ENGINE`, `_COMPUTER`) [S].
- **A player's Flyer can end the server at its first drop, or be placed too high; no script can set the collision
  radius that causes it** [E,
  retail 1.000 and 1.004, and a crash dump]. `flyerColl` sets no collision radius, so a Flyer's keeps whatever was in
  memory when `datVehicle.cs` ran, once per server process, and the placement at a drop point adds it to the height
  (the data skill, `flyerColl`). Seen: the server ended (exit code 0xC0000005) as the player of an armed Banshee
  pressed JOIN GAME, in some runs and not in others [R, retail 1.000 server, 1.003r client].
- **A new vehicle shows in the vehicle lab's list only as a `.fvh` file in the client's `Vehicles\`.** That list is,
  name for name, the client's `Vehicles\*.fvh` files A-Z. Defining and allowing an id is not enough: a Flyer 47 a
  hosting client's start-up script defined (`buildFlyer(47, file)`, the stock Banshee's data) and allowed
  (`allowVehicle(47, true)`) printed no error and was not in the list [R, 1.000 client hosting]. A `.fvh` written by
  `storeObject` into `Vehicles\` appears in it under the file's name, on a joined client from the client's own folder,
  not the server's (the data skill, "Adding or changing a vehicle"). The mods do it so (modherc.txt: "If you use the
  fvh it will be in your default vehicle directory"; Shadow Army Mod's flyreadme.txt, the advanced_flyers and
  SS_Skin_Mod_V2 readmes, Krystal Mod's notes) [C]. Nova's library (`Nova_LibExt.cs`, run with Memstar) writes one per
  new id: `newObject` of the id, `storeObject(<vehicle>, "mods\\session\\<name> [ID-<id>].fvh")`, `deleteObject`; then
  `setVehicleDir()`, not a retail command, points the list at that folder [C].
- **The Banshee's two weapons (ids 10 and 11) are bombs, only partly implemented**, used by no stock mission or
  multiplayer map (data skill, Weapons and projectiles, "The two bombs"; stock `datProjectile.cs`: "launched with zero
  velocity and accelerate only due to gravity") [S]. A shot takes one from each weapon panel's count. No bomb is drawn
  falling, from the cockpit or the outside view (Ctrl+O, `IDACTION_ORBIT_CAMERA`, as stock `keyMaps\EarthSiege2.cs`
  binds it) [R; S]. It reaches the ground and hits all the same: released about 98 m up, it called
  `vehicle::onAttacked` on a vehicle below about 4.4 s later, naming the Banshee; a Herc 33 lost no armor, a Talon
  with no shield was destroyed [R, retail 1.000 server, 1.003r client]. That Banshee had 10 and 11 fitted in its
  vehicle file, with computer 801 [R]; the stock one carries neither (`defaultWeapons( 127, 127 );`,
  `datFlyer_tr_bans.cs`) [S]. Not known: what decides where a bomb comes down (ahead along the Flyer's motion, or at
  the release point).

## 3. Objects, ids, players and teams

- **Map objects** are named in the mission editor and addressed by path from `MissionGroup`:
  `getObjectId("MissionGroup\\Blue Base\\gate")` or `"MissionGroup/Blue Base/gate"` (both slash
  styles appear in stock scripts; inside `"..."` a backslash must be doubled). An id, the id as text, a `\\` path
  and a `/` path all work for `getObjectId`, `isObject`, `getPosition`, `deleteObject`, `order` and `setPilotId`.
  **A bare object name does not, once the object is in MissionGroup** (`"h1"`, placed in the editor, or a script-made
  Herc moved into a group: `getObjectId` gives nothing, `order` prints `parseOrder: unable to locate primary object`)
  [R, 1.003r and 1.000].
- **A vehicle just made by `newObject("Name", ...)` or `loadObject("Name", ...)` answers to its bare name until it is
  put in a group** [R, 1.004, 1.000 and 1.003r]. It sits at the root of the object tree: `getObjectId("MyHerc")` gives
  its id, `isObject(MyHerc)` is True, and `MyHerc.mark` is the same dot-operator variable as `%v.mark`. After
  `addToSet("MissionGroup", %v)` the same reads give `False` with `Could not locate object: MyHerc`. Keep the id.
- **`getTeam` wants the id**: given a path it reads `Neutral` whatever the team, so write
  `getTeam(getObjectId(path))` [R, 1.003r and 1.000]. `getObjectId(0)` is 2048 and `isObject(0)` is `True` [R, 1.003r
  and 1.000].
- **Test `isObject()` first; never read a command's return value as success.** Given an id or path that names no
  object, a command may print a line such as `isGroupDestroyed: object not found: <id>` and goes on; the line is only a
  print. Some commands then still return a true value: `"true"` from `getPosition()`, `setPosition()`,
  `orbitCamera()`, `warpObject()`, `playAnimSequence()`, `stopAnimSequence()`, `editWG()`; `"True"` from
  `listObjects()` and `inspectObject()`. The others return `0` or `False`, among them `isObject()`, `getGroup()`,
  `isMember()`, `deleteObject()`, `storeObject()`, `focusCamera()`, `orbitPlayer()`, `setHercOwner()`,
  `setTurretOwner()`, `redrop()`, `cloneVehicle()`, `getVehicleName()`, `getWeaponCount()`, `getWeaponId()`,
  `getComponentCount()`, `getComponentId()`, `setShapeVisibility()`, `setVehicleRadarVisible()`, `forceScope()`,
  `playerManager::vehicleIdToPlayerNum()` (`0`). `addToSet()` returns `False` but still adds the members that exist;
  `objectsWithinRadius()` skips the id and counts the others; `isGroupDestroyed()` stops at that id (section 5)
  [E, retail 1.000 and 1.004; not run].
- A **group path** (a folder of objects, or a folder of path markers) is passed as the string
  itself: `order($herc, Guard, "MissionGroup/patrolPath")` [S].
- **Editor numbers are not ids to keep.** The number the mission editor shows beside an object in its tree view "is
  usually the same, but can change each time you load the mission" [S, Mission Editor readme]; Dynamix's DrAwkward on
  the tJY forum (1999): "dont use this number to script. It can change when the mission is reloaded." [C]. Type it at
  the console to test (`damageObject(8284, 1000);`, `echo(getPosition(8282, z));`); a script names the object by its
  full path (`damageObject("MissionGroup/RedBase/Command Center", 1000);`; a name may hold spaces) [S].
- **Drop points.** Vehicles drop at the drop points of their group in turn (the first vehicle at the first, the second
  at the second; after the last the first again), facing the way the point's arrow points [S, Mission Editor readme].
  A point with a vehicle standing on it is skipped; when every point is taken, the last one tried is used [E, retail
  1.000 and 1.004]. A group that is not an `ESDropPointGroup` starts at a random member [E, retail 1.000].
  `mis_tree.py --find DropPoint map.mis` lists a map's drop points with their groups (`--groups` the groups only).
  - **The group follows `$server::TeamPlay`** [E, 1.004]. With it true a vehicle drops at its team's group:
    `DropPointGroup1` Yellow, `DropPointGroup2` Blue, `DropPointGroup3` Red, `DropPointGroup4` Purple. With it false
    every vehicle drops at `MissionGroup\DropPointGroup`, whatever its team. A missing or empty group falls back to
    every drop point of the map.
  - Stock `WAR_Martian_Standoff.mis`, Red against Yellow, holds only groups 1 and 3 [S]; the community's AI maps send
    Red to `"MissionGroup/DropPointGroup3"` (`$redHercDropGroup` in `WAR_AI_vs_Human.cs`) [C]. Dynamix's Mission
    Editor readme and `STDLIBIN.DOC` give 2 for red and 3 for blue, which their own map does not follow. Of the 24
    retail multiplayer `.mis` files, 20 hold `MissionGroup/DropPointGroup` and `DropPointGroup1`..`4` (class
    `ESDropPointGroup`), 3 only `1`..`4`, and `WAR_Martian_Standoff.mis` only `1` and `3` [S].
  - **Keep nothing but drop points in a drop-point group** [E, retail 1.000, not run]. The game asks every member for
    its place; a member that gives none (anything that is not a marker) leaves the place unset, so a joining vehicle
    can land at a random spot and the server can end.
  - A script walks a drop-point group like any other group and reads or moves each point:
    `%ob = getNextObject("MissionGroup\\DropPointGroup", 0);`, then `getPosition(%ob, x)` (`y`, `z`, `rot`) and
    `setPosition(%ob, ...)`, the next with `getNextObject("MissionGroup\\DropPointGroup", %ob)` (Tem's `moveDPG()` in
    `DM_City_moving_code.cs`, which moves a city and its drop points together) [C].
- **`sensorable` off hides a StaticInterior from the radar; it still blocks vehicles and shots, and a target behind
  it can still be selected** [R, 1.000 server, 1.003r client]. It is a flag in the mission editor's inspector. With it
  off the building is not drawn on the radar (with it on, a mark); it still stops a Herc driven into it and a Laser
  shot at a target behind it.
  SLaSh's `Mapper's_Lounge.cs` tells its players that "making objects un-sensorable helps to reduce map lag" [C]: on
  the client's frame rate it made no difference a run could measure, and 95 StaticInteriors in view took about 1 fps
  off [R, 1.000 server, 1.003r client, nothing moving]. Not measured: the server and the link. Not run: whether an AI
  sees or shoots through an interior with it off.
- **A client's frame rate follows how far the ground in view reaches**, more than the buildings on it [R, 1.000 server,
  1.003r client, one PC; not run: another graphics card]. The terrain in view is most of a frame's time [E, retail 1.000
  client, OpenGL]. How much ground is drawn is the player's own setting, `$pref::sceneryDetail` (0 to 1, the Options
  screen's SCENERY DETAIL): at 0 the ground is a few very large squares and the hills at the horizon are gone, at about
  0.4 and above it is drawn in full (on that map, whose view is 4,000 m) [R, retail 1.000, OpenGL]. **A client script
  that sets `$pref::sceneryDetail` in play changes it at once**, both ways, with no menu or call [R, retail 1.000
  client; not run: a hilly map, AI or buildings in view]. `$pref::autoDetail` (AUTO DETAIL AGGRESSIVENESS) at 0, 0.3 or
  1 moved no detail setting while the client stood still [R, retail 1.000 client; not run: moving, a lower frame rate].
  The counters to measure it with: the frame hook, below.
- **`damageObject()` on a `.mis` Zen generator destroys that one only, with no chain** [R, retail 1.000 server, 1.003r
  client; not run: weapon fire]. sshmaps' `CTF_Fortresses map info.txt` (/ {HM} Sabre -*-) says destroying the base's
  Zen power generators "may cause lag" and that damage to one "will set off a chain reaction" [C]. Destroying 30 of
  them (StaticShapes `xzen_dark.dts`, by stock `CE2.cs`'s call `damageObject(<generator>, 50000)`) in front of a
  joined client did not lower its frame rate; no structure handler ran (section 4, the `structure::` row).
- **A moved `.mis` object** (a StaticShape) read back by `getPosition` in the tick of its `setPosition` gives its old place, 2 s later the new one, as a nav marker just moved does [R, retail 1.000].
- **Walk a group**: `%o = getNextObject(%group, 0);` then `%o = getNextObject(%group, %o);` until
  it returns 0 [S].
  - **Delete a child only after the walk**, or read `getNextObject(%group, 0)` again after each delete, as the
    MissionCleanup loop does: deleting inside the walk, with the next child read before the delete, left a child
    unreached [R, retail 1.000].
  - A walk can fail to end: on a community map `getNextObject` over the map's own groups handed back two non-vehicle
    objects in turn and the server hung [R, 1.004]. Not known: the cause. A proposal, in no script of the corpus: give
    such a loop a count limit, or walk the map's own list of its vehicles.
  - `getGroup(%obj)` gives the parent, `getObjectName(%id)` the name [E]. **Inside an `onDestroyed()` handler
    `getGroup()` still gives the destroyed object's group** [S]: stock `HE1.cs` tests `if (getGroup(%this) == $delta)`
    in `cybrid::vehicle::onDestroyed(%this, %who)`, `HC2.cs` `if( getGroup(%this) == $nexusGroup )` in its own, and
    `ce4.cs`'s `base::structure::onDestroyed(%this,%who)` calls `destroyGroup(getGroup(%this));`.
- **Players vs vehicles.** A player number (2049, 2050, …; the host of a non-dedicated game is
  2049 [R, 1.004]) is not a
  vehicle id. Convert with `playerManager::vehicleIdToPlayerNum(%veh)` (0 for an AI vehicle) and
  `playerManager::playerNumToVehicleId(%player)`. Player-directed commands (`say`, `messageBox`,
  `setHudTimer`, `fadeEvent`, `playSound`) take player numbers; world commands (`getTeam`,
  `setPosition`, `healObject`, `order`) take vehicle or object ids; `order()` and `setPilotId()` given a player's own
  vehicle act on it too (section 6).
- **The server, 2048, acts as a player: AI (server) vehicles belong to it**; the console's `KILL` line shows such a
  vehicle's side as 2048 [R, 1.003r]. An AI vehicle's pilot is only a name on the vehicle: `getHUDName(%veh)` returns
  that pilot name. `vehicleIdToPlayerNum()` returns 0, which reads as false, for an AI vehicle, and a player number
  for a player's, so `if (%player)` tells a human from an AI [C, `OVStdLib.cs`].
- **What the `playerManager::` commands give** [R, 1.004 and 1.000, one client joined]:
  - `vehicleIdToPlayerNum()` is 0 for everything but a player's vehicle (an AI Herc, a Herc given no `setPilotId()`, a turret, a
    shape, a marker, a group, 2049 itself, 2048, 0, -1, text), and prints `vehicle id N not found` for a non-vehicle.
    For a player's wreck it still gives the player.
  - `playerNumToVehicleId()` is empty for a player in the wait room and for anything but a player number. **After the
    player's vehicle is destroyed it goes on giving the wreck's id**, also once the player is back at the vehicle
    choice: test the vehicle with `isObject()` and `isGroupDestroyed()` before using it.
  - `getPlayerNum(i)` past the last player gives 0, and a text index reads as 0; `getPlayer(i)` gives the player's
    name, and `true` past the last. `getPlayerCount()` counts joined players only, never AI. `resetPlayerManager()`
    called mid-mission changed nothing these commands read.
  - **A player who goes back from play to the wait room** (Esc, then YES to "Would you like to exit to the wait
    room?") is still counted, and the vehicle still exists (`isObject` True); after the wait room's EXIT GAME both are
    gone [R, 1.000 server, 1.003r client]. If he enters the vehicle bay from the wait room instead, that vehicle is
    destroyed and `vehicle::onDestroyed()` runs for it. Not run: what `playerNumToVehicleId()` gives in the wait room.
    A community arena (Gladiator, Mars Systems) warns its players in its `messagebox` texts: "DO NOT PRESS ESCAPE &
    EXIT TO WAIT ROOM" [C].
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
  address a team it wants the **unstarred** tag number (section 5).
  - **`getTeam` of a neutral object returns `False`**, not the neutral team's name [R, 1.004; 1.003r and 1.000], so a
    comparison with `*IDSTR_TEAM_NEUTRAL` never matches it. `setTeam` with `*IDSTR_TEAM_NEUTRAL`, an unstarred tag,
    `"Yellow"` or 0 leaves `getTeam` reading `False`; the text `"Yellow Team"` works like the starred tag.
  - `getTeam` given a player number gives that player's team [R, 1.004]; given a path string, a group or 0 it reads
    `Neutral` (use the id). A new Herc is `Yellow Team` before any `setTeam`, a new StaticShape `False`; `setTeam` on a
    SimGroup does nothing [R, 1.003r and 1.000], nor does it on a `.dis` building (a StaticInterior; the checker warns)
    [E, 1.004; not run]; in play a StaticShape keeps the team it is given [R, 1.003r and 1.000]. On a map built by
    script in the mission editor Pincushion found it sticks to neither [C] (the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4, "`setTeam` on a
    building").
  - **There are four team bits: Yellow 1, Blue 2, Red 4, Purple 8** [R, 1.004 and 1.000; E, retail 1.000 and 1.004].
    For 0, 3 and 16 to 256 `getTeamNameFromTeamId()` returns `False`, and `setTeam()` with that makes the object
    neutral [R, 1.004 and 1.000].
  - Which colours players may join is set by the server's `$server::AllowTeam<Colour>` (section 2.3, "What the config
    is read for") and, on the Create Game screen, by `$server::disableTeam<Colour>` (section 2.1). A team so
    closed is closed to players, not to AI: Overrun's `Server_OV.cs` allows Purple only, and its AI attackers are Red
    (`setTeam(%vid, *IDSTR_TEAM_RED);`, `OVStdLib.cs`) [C].
- **Deathmatch and team deathmatch.** A map on `DMstdLib.cs` is played as deathmatch (`$server::TeamPlay` false) or
  team deathmatch (true).
  - **Without team play every player is Red, and a script's AI keeps the team the script gives it** (`Yellow Team` if
    none). The engine puts every new player on Red and accepts a later team request as sent [E, retail 1.000 and
    1.004]; `DMstdLib.cs`'s `vehicle::onAdd()` sets a player's vehicle Red again when `$server::TeamPlay != true`
    ("shouldn't have to do this, but oh well"), after it returns for a vehicle with no player (`if(%player == 0)
    // that's the server`) [S]. In team deathmatch the players keep their teams.
  - The community's deathmatch maps give their AI a colour of its own: Purple in Gen. Raven's
    `DM_Death_From_Above.cs` and Orogogus's `HercRace.cs`, Yellow in dolf kooz's `santagoad.cs`; nearly every corpus
    script that makes a vehicle calls `setTeam()` (164 of 174) [C].
  - **Without team play every team is hostile to every other and to itself**, so everyone fights everyone, AI of one
    colour included [R, 1.003r and retail 1.000; E, retail 1.000 and 1.004]. A script that orders the AI's target each
    round keeps them on the player, except while it has none to give [R, retail 1.000] ([`starsiege-ai-pilots`](AI_PILOTS.md),
    section 5).
  - `$server::TeamPlay` true keeps each colour together; a dedicated server takes it from its server file, a hosted
    game from the Create Game screen's game type (section 2.0).
- **A player and the vehicle are two objects.** A player joins before a vehicle exists and is not the vehicle: the
  player is a separate object, the pilot of a vehicle object, and a join is not a spawn. A command for a vehicle
  (`postAction`, section 5, "Vehicle actions and client input") goes to a vehicle that exists, never to the player
  number. A client script that acts at a join (the engine calls `InitQuickChat()` on the client after `JOIN:`) must
  still wait for the vehicle.
- **On a client, its own vehicle is `getNextObject("squad", 0)`** [C]. Every client script of the corpus that finds its
  own vehicle uses this form, the group written bare (`Squad`) or quoted (`"squad"`): {GotLag?}'s GLClient.cs, SQCGen,
  the quickchat.cs of RavensQchats and SentsQchats, RearView.cs, TargetInfo.cs, TargetInfoGL.cs, VirtualHud.cs,
  RocksSock.cs, Starsiege Nova.
  - Test it before use: `if(isObject(getnextobject(squad,0)))` (Starsiege Nova's `Nova_Lib.cs`, before its
    `postAction(getnextobject(squad,0), IDACTION_ZOOM_ADJ, -1)`; TargetInfo the same) [C]. In the vehicle bay it
    already gives an object, at 0 0 0, so a script that drives the vehicle first waits for a non-zero position [R,
    stock 1.004 client].
  - Most wrap it in a helper: `function ClientVeh() { return GetNextObject("squad",0); }` (GLClient.cs),
    `qcx::clientVid()` (SQCGen: "credit to GotLag"), `findMyVehicle()` (RavensQchats' quickchat.cs: "Thanks to
    {GotLag?} for the simplified version"). The same quickchat.cs keeps the older way, `oldFindMyVehicle()`:
    `for(%i=8000;%i<10000;%i++)` until `playermanager::vehicleidtoplayernum(%i)` equals `nameToId()` [C].
  - **The client's target is `getTargetId(getNextObject(squad, 0))`** (RocksSock.cs: "Fulgore showed me this little
    trick.  It returns the vehicleID of whoever I have targeted.  The other 'correct' function-call only works on the
    server I guess."; TargetInfo.cs, VirtualHud.cs) [C]. Its name:
    `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))!="Unknown"` (TargetInfoGL.cs), `gethudname(%close)`
    (RavensQchats' quickchat.cs) [C]. TargetInfoGL.cs draws only
    `if((!IsObject(MissionGroup)) && (IsObject(Ghostgroup)) && (IsObject(GetNextObject(Squad,0))) && ...)` [C].
  - **A vehicle's id on a client is the client's own, not the server's** [R, 1.000 server, 1.003r client]: the same
    vehicle was 8241 on the server and 8247 on the client.
  - Another player's vehicle is found by looping vehicle ids through `playerManager::vehicleIdToPlayerNum()`, since
    `playerNumToVehicleId()` does not answer there (SQCGen 4.0, [OF]Pincushion) [C]. `getVehicleName` returns `False`
    for an object that is not a vehicle [R, 1.003r]; on a pure client it answers with the vehicle type's name
    (`Emancipator`, `Paladin`).
  - The single-player scripts walk the `PLAYERSQUAD` group instead:
    `while(%cm = getNextObject(getObjectId("PLAYERSQUAD"),%cm))` (stock `missionStdLib.cs`, campaign `ce4.cs`) [S].
- A client script that posts actions to its own vehicle once at each spawn (thermal diffuser, ECM, shield focus and
  tracking, a target, the firing chains): `examples/ss_spawn_setup.cs`, with `examples/ss_spawn_setup_hook.cs`.
- **A client script can join a server by itself, but it cannot drop the player in: a scripted `drop()` is not a
  player's drop** [R, 1.003r]. The server makes the vehicle but never runs `onMissionStart`, and the keys do not work.
  What drops a player in is the wait room's JOIN GAME button, pressed by real key presses [R, 1.003r].
  - The join, in the client's own copy of the game, loaded at the end of its `console.cs` [R, 1.003r]: a start-up file
    (run once by `schedule("exec(\"my_autostart.cs\");", 20)`) adds the multiplayer folder to the search path
    (`$ConsoleWorld::DefaultSearchPath = $ConsoleWorld::DefaultSearchPath@";;multiplayer";`, the community NoCD
    patch's line; without it: "could not load volume ...ted.vol"), sets `$client::Name` in `playerPrefs.cs` and
    `exec`s it (no name otherwise: `JOIN: 2049 4 "" ""`), sets `$client::ConnectTo = "IP:<addr>:<port>";` and calls
    `joinServer($client::ConnectTo, "", "Join.gui");` (the menu's own call).
  - The scripted drop tried: `InitQuickChat()`, called in the wait room, keeps its stock body and adds
    `schedule("myDrop();", 10);`; `myDrop()` runs `GuiLoadContentCtrl("simCanvas", "play.gui"); drop();` (the pair at
    the end of stock `newmission.cs`). `drop()` with no wait gives a black screen: the map needs time to build.
  - **`$client::autoDrop` does not drop a player in by itself** [R, retail 1.000 server, 1.003r client]. The game
    writes `$client::autoDrop = "true";` as the first line of the client's `playerPrefs.cs`. Set `true` or `false`
    before `joinServer`, a client that never presses JOIN GAME stays in the wait room (no vehicle, no
    `onMissionStart`), as with it unset; nor does it bring a new vehicle after the player's vehicle is destroyed
    (`"true"`, `true` and `1` alike). **With `false`, JOIN GAME starts the mission but the player gets no vehicle**:
    no `vehicle::onAdd`, `playerNumToVehicleId()` empty, a still view with no HUD; Space (`IDACTION_RESPAWN`) brings
    none; ctrl+O (`IDACTION_ORBIT_CAMERA`, stock `keyMaps\_gameActions.cs:19`) puts an orbit camera on a vehicle in
    the world ("Control: Camera"). So `false` joins a player as an onlooker (a reading). Not known: how such a player
    then drops in. Not run: on the host of a non-dedicated game, or with a server-side setting.
- **`remoteEval(target, Name, args…)` runs `remoteName(<sender's id>, args…)` on the target** [R, 1.003r client with a
  1.003r and a retail 1.000 server, the same lines]: the client's `remoteEval(2048, MyA, "x", 7)` ran the server's
  `remoteMyA(2049, "x", 7)`; the server's `remoteEval(2049, MyB, "y", 8)` ran the client's
  `remoteMyB(2048, "y", 8)`. A plain `MyA` never ran; a name with `::` is kept (`remoteRI::Thing`); with no
  such function the receiver prints `remoteName: Unknown command.`; target 0 or the sender's own id prints
  `remoteEval: bad managerId.`; every call returns `True`, and the handler runs after the sender's script has returned.
  `remoteEval(target, "eval", "Fn", …)` comes back: it runs the sender's own `remoteFn` (Rock's ping, the quick chats'
  ping) [R, 1.003r]. Only `remote` + the word is ever looked up, however the word is written (bare, quoted, any case, in a
  variable, built with `@`); a plain function alone and engine commands (`say`, `echo`) are not reached [R, 1.003r and
  1.004]. The community's pairs work as written once each side holds its script [R, 1.003r client].
  Nothing filters the name [E], so a `remote…` function checks who calls it, as the admin scripts do [C].
- **Values the game keeps for a client script** (each `$` name the engine writes or reads, from the stock scripts that
  use it) [S]. The game writes the `$Client::` values into `playerPrefs.cs` with the rest (`$Client::InMapView = "False";`).
  - **`$Client::InMapView` is true while the map view is open, `$Client::InCommandMenu` while the command menu is.**
    Not known: any event for either; no stock script uses a callback for them. Stock polls: `training2.cs`'s
    `checkForMapUp(%arg)` compares `$Client::InMapView == %arg` once a second (a `schedule` of itself), and after ten checks with no change calls `enterMap()` (or `exitMap()`)
    again, which repeats the instructor's prompt and schedules the check anew; `training4.cs`'s
    `checkForCommandMenu(%arg)` does the same for the menu.
  - **`$Client::DropPointName` holds the `name` text of the `DropPoint` block the player picked in the briefing**, as
    the script wrote it (section 2.2, "The brief's three commands"), set by the time `onSPClientInit()` runs [S; E,
    retail 1.000]. `CC1.cs` compares it there (through its `init()` and `initNavPoints()`) with
    `"MissionGroup\\DropPointGroup1\\001"`, then with `...\\002` and `...\\003` (backslashes doubled inside the
    quotes), and lights the nav marker of that number: `setNavMarker($nav001, true, -1);`, where
    `$nav001 = myGetObjectId("MissionGroup\\NavPoints\\001");` (`myGetObjectId()` is a wrapper of `getObjectId()` that
    `CC1.cs`, `CA1.cs` and `CA2.cs` each define).
  - `$Client::TrainingMissionStatus` is set by the training scripts (`training_fns.cs`: `"IN_PROGRESS"`,
    `"ALL_COMPLETED"`, `"ONE_OR_MORE_FAILED"`); no script reads it, the engine does [E].
  - `$muteComputer = true;` (at the top of campaign `HE1.cs` and in `ca0.cs`'s start-up) mutes the computer's voice;
    the HUD reads it [E].
  - `$Gui::ServerCreated` is set by `server.cs` (and `newmission.cs`): true when `serverDelegate` was made, false when
    no port could be had. Then a hosted game runs `eval($Gui::OnErrScreen);` and sends the error message `110004` to
    the canvas; a dedicated one echoes "Could not obtain port number".
  - **`$Gui::ResumeNoFade = true;`, set by a client script, skips the fade from black once**: at the next return to
    play from the wait room (Esc, YES, then JOIN GAME) the view is at full brightness at once, where a rejoin
    otherwise fades in over about 3 s, HUD included [R, 1.000 server, 1.003r client]. The game then sets it back to
    `False`. Opening the map view sets it `True` by itself. No script of the corpus names it.
- **The frame hook: the game calls the script function `Game::EndFrame()` at the end of every frame drawn**, on every
  screen (main menu, wait room, play, map view), and a dedicated server with nobody joined calls it too, about 21.6
  times a second [R, retail 1.000 client and server; 1.003r client]. It runs at every frame, so keep it short, and define it empty when
  its job is done; `echo()` in it prints only to the console.
  - Stock `show.cs` (run by `console.cs`) defines it three times, each inside another function, so that calling that
    function changes what is done every frame ("// redefine end frame script") [S]: `show()` holds an empty one (and
    `show.cs` calls `show();` at once); `showFPS()` one that runs `echo($ConsoleWorld::FrameRate);`; `showGfxSW()` one
    that echoes the frame rate with `$GFXMetrics::EmittedPolys`, `$GFXMetrics::RenderedPolys` and
    `$GFXMetrics::textureSpaceUsed`. PlagueDog's RearView Camera does the same: while its rear-view window is on the
    play screen, its `game::endframe()` puts the `easycamera` over the player's vehicle
    (`SetPosition(easycamera, GetPosition($Client_Vehicle, X), GetPosition($Client_Vehicle, Y), GetPosition($Client_Vehicle, Z)+$RVHeight, ...);`),
    and when the window goes it defines the hook empty again, `function game::endframe(){}` [C].
  - `$ConsoleWorld::FrameRate` holds text with its unit (`12.36 fps`), `$ConsoleWorld::msecsPerFrame` the time of a
    frame in milliseconds (`80.87`) [R, retail 1.000 client].
  - **The polygon counters are empty until a script sets `$Console::updateMetrics = true;`** [R, retail 1.000 client,
    OpenGL; 1.003r]. With it, `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` hold the terrain
    squares and terrain polygons of a frame; `$GridMetrics::TransformedVertices` reads 0. It does not change the frame
    rate. Set back to `false`, the counters stop being written and the `$GridMetrics::` values keep their last
    values. On a 1.003r client without the switch, `$ITRMetrics::NumRenderedInteriors` and `$GFXMetrics::RenderedPolys`
    read empty [R, 1.003r]. The names are those of Dynamix's aliases in stock `loadshow.cs`, all commented out
    (`//alias( showTerrain, show, S:'$GridMetrics::VisibleSquares', V:'$GridMetrics::TransformedVertices', P:'$GridMetrics::RenderedPolys' );`;
    `console.cs` has `//exec ("loadShow.cs" );`) [S].
  - **`$ConsoleWorld::Eval` is not run in play.** Stock `console.cs` runs `show.cs` (line 68) and then defines
    `showGfxSW()` again (1.004 line 189), so the `showGfxSW()` in effect sets
    `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::EmittedPolys, ...);";`, script text
    in a variable (the mission editor's "showGfx Software" entry calls it, `winmissioneditor.cs`) [S]. On a joined
    client in play the engine ran none of it, a script's own text included [R, retail 1.000 client; not run: with the
    console open, on a hosting client]. A script that wants a line every frame uses `Game::EndFrame()`.
- **The display device.** The display devices are named `Software`, `Glide` and `OpenGL`, the values
  `$pref::GWC::SIM_FS_DEVICE` takes.
  - **`isGfxDriver(simCanvas, NAME)` says whether the canvas has a device of that name, not which one is drawing**:
    on a client drawing with OpenGL, with a Glide wrapper's `glide2x.dll` in the game folder, it read `True` for all
    three names [R, retail 1.000 client]. Starsiege Nova lists its "Detected Graphic Renderers" with it and picks the device to set
    (`if(isGfxDriver(simcanvas,OpenGL)) { $pref::GWC::SIM_FS_DEVICE = "OpenGL"; setFullscreenDevice( simCanvas, OpenGL ); } else if(isGfxDriver(simcanvas,Glide)) ...`,
    `Nova_start.cs`) [C].
  - **`setFullscreenDevice(simCanvas, NAME)` sets the device**; stock `console.cs` calls
    `setFullscreenDevice( simCanvas, Glide );` where it starts up the GUI, at every start that is not a command-line
    server [S]. The pref alone, set by a script at the main menu, left the game drawing with the device it had (the
    `defaultPrefs.cs` row) [R, retail 1.000 client].
  - `isFullscreenMode(simCanvas)` read `TRUE` in play with the game shown in a window by the DxWnd wrapper [R, retail
    1.000 client].
- **A joined client has no `MissionGroup`: test `isObject(MissionGroup)` before naming a path under it** [R, retail
  1.000 client and server]. On a joined client `isObject("MissionGroup")` reads `False`, and
  `getObjectId("MissionGroup\\world\\terrain")` froze the client (no result, no later frame; the server dropped the
  player after its timeout). The community's client scripts test with `isObject()` first. Not run: other paths, other
  commands. Read in 1.004's code [E, not run]: fourteen commands, `getObjectId`, `getDistance`, `isShutdown` and
  `getTeam` of a vehicle among them, look only in the server's world and do not test that there is one, so the script of
  a joined client breaks off at the call. The list, and what client scripts use instead: the skill's [`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md),
  section 1.
- **The client's drop hook: on a joined client the engine calls `onCinematicStart()` at every drop, when the vehicle
  exists, and again each time the map view closes** [R, 1.003r]. Make such a hook one-shot.
  - Joining and dropping in are separate [R, 1.003r]. At a join, before any vehicle, the client runs
    `joinServer`/`connect`, then in the wait room `clientCursorOn()`, `playerPrefs.cs`, `InitQuickChat()` and
    `setHudTimer(...)`. At the drop (the button that also starts the server's `onMissionStart` on the first drop) it
    runs `Building map`, `clientCursorOff()`, then `onCinematicStart()` ("Unknown command" when undefined: a joined
    client has no `missionStdLib.cs`).
  - At a mission change with the client still joined it is not called: the client enters the vehicle bay
    (`loadPlayerPref()` runs again), and `onCinematicStart()` comes once at its next drop [R, retail 1.000 server,
    1.003r client]. In a game hosted from that client, `missionStdLib.cs`'s empty one replaces it at each mission load.
  - Dynamix meant it for cinematics; their comment on that empty one: "called immediately after the player enters the
    sim. This call is valid only for cinematics. Do not use for multiplayer or single player" [S, `missionStdLib.cs`].
    Its use as a drop hook rests on the runs. One community multiplayer map defines it, for a cinematic, run once
    behind a `$cinStart` flag (`MartianNight.cs`) [C].

## 4. Callbacks the engine calls

The engine looks each handler up by name. For a vehicle, structure, turret or trigger it tries,
in order, `<objectName>::<kind>::<event>`, then `<scriptClass>::<kind>::<event>` (the script-class
text set on the object in the mission editor), then the plain `<kind>::<event>`, and calls **only
the first one that exists**. A specific handler therefore replaces the general one for that
object; call the general function yourself if both should run [E; the class form, `pinball::structure::onScan`, also in the M.I.B. tutorial, C].

- **The name form works for a script-made vehicle**, by the name given in `newObject("ScCtl", Herc, 33)`:
  `ScCtl::vehicle::onDestroyed` runs for it, and every vehicle made with one name gets that name's handlers [R,
  1.004, 1.000 and 1.003r]. Its `onAdd` runs inside `newObject`, before the script's next line.
  A trigger placed in the `.mis` answers by its name too, before its class [R, 1.004 and 1.000]; its form and what it
  means for the stock pads: the skill's [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md).
- **The handlers are fixed when the vehicle is made**, from the name it has then and its class [R, 1.004, 1.000 and
  1.003r]. A handler of its name defined after it was made is not used (the plain one runs), and after
  `renameObject()` the old name's handler still runs (on 1.000 also in the next mission). So define a name's handlers
  at the top of a file, before the vehicles are made; the checker warns on a vehicle handler defined inside a
  function, an `if` body or `eval`/`schedule` text, and on `renameObject()` to a name that has handlers. The engine
  resolves them again when a mission starts [E; not run].
- **No script command gives a vehicle a script class** [R, 1.004, 1.000 and 1.003r]: `%v.class = ...` is a syntax
  error (`class` is reserved), and `dataStore(%v, "class", ...)` or an array does nothing. No command is named for
  reading a class either [E, the names only]: a script knows it by the handler that ran
  (`cybrid::vehicle::onDestroyed()` runs only for that class) and tells such vehicles apart by their group
  (`if (getGroup(%this) == $delta)`, stock `HE1.cs`) [S].
- **A class set in the `.mis` works, and every copy a script makes of a classed vehicle carries it, with its
  handlers** [R, 1.004, 1.000 and 1.003r]: `storeObject()`/`loadObject()` copies, `cloneVehicle()` clones (a clone has
  no name: `getObjectName` reads `False`), and a clone of a wreck. A name given to a copy does not pick a handler: a
  `loadObject(NewName, ...)` copy and a clone renamed by `renameObject()` get the class's handler, not the new name's.
  On a vehicle that has both, the name's handler wins over the class's [R, 1.004 and 1.000].
- **`damageObject()` calls no `onAttacked` handler of any form** [R, 1.004, 1.000 and 1.003r].
- **Proximity mines laid by a vehicle name their layer as attacker**: each hit on a vehicle that walks into them is a
  `vehicle::onAttacked` with the layer's vehicle as `%attacker` [R, 1.000]. Mines are laid in front of the vehicle, so
  a layer driving forward sets off its own (calls naming itself as attacker and attacked). One mine took 217 of an
  Olympian's 10000 armor [R, 1.000].
- **The `.mis` mine is scenery**: the stock `LandMine` (`registerObjects.cs`: `hMarsMine`, a StaticShape,
  `hMarsMine.dts`; 16 in retail `ha6.mis`) did nothing to a Herc or a tank placed on it [R, 1.000]; stock `ha6.cs`
  only plays `mine_field_det.wav` when the player is within 200 m of its `mineMarker` [S]. On a Temperate map the
  client froze at the drop until the `.mis` also loaded `Mars.Sim.vol` in its `Volumes` [R, a 1.003r client on a
  1.000 server].
- **A trigger made by script gets only the plain handlers and a small size** [R, 1.004 and 1.000].
  `newObject("Pad", SimTrigger)`, then `addToSet` and `setPosition`, works, but the engine calls only the plain
  `trigger::onAdd`, `onEnter`, `onContact`, `onLeave` for it, never `Pad::trigger::` (`getObjectName` reads `False`
  in its `onAdd`, which runs inside `newObject`), and it caught a Herc at 5 m from its place, not at 20 m. The Circular
  Logic mines are handled so, in the plain `trigger::onEnter`, by `getObjectName(%trigger) == "mine"` [C]. Not run: a
  script trigger's size between 5 and 20 m.
- **A `storeObject()`/`loadObject()` copy of a `.mis` trigger works as the original does** [R, 1.004 and 1.000]: the
  engine calls its class's handlers (`YellowHeal::trigger::`), never those of the name `loadObject` gave it, and it
  has the original's size. SS_Mega_Arena makes its heal pads so, from templates kept in `MissionGroup/StoredObjects` of
  its `.mis`, handled by class [C]. A `.mis` trigger moved by `setPosition` catches at its new place [R, 1.004 and
  1.000]. Not run: `renameObject()` on a trigger.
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
- **A `.mis` trigger's size is set in its properties in the mission editor (F2)**: "a normal heal pad trigger" is
  `40 40 40`, with "Is Sphere" unticked (Com. Sentinal, M.I.B. Scripting Tutorial, chapter 1) [C]. A trigger ends at its
  box, with "Is Sphere" set too: the sphere's radius is the box's whole shortest side, but only a vehicle that touches
  the box is tested against it [E, 1.004]. A `40 40 40` sphere caught a Herc at 20 m and not at 50 m [R, 1.004 and
  retail 1.000]; a long box with "Is Sphere" set works only around its middle ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 2). The contact rate is the
  time between `onContact` calls, 0.25 s in the stock pads [E, retail 1.000, the retail `.mis` files' trigger records
  read; not run].
- **A pad captured by standing shut down on it, counted in one `$global` per pad, breaks with two vehicles.** Stock
  `CTF_Circular_Logic.cs` counts a shut-down vehicle's `onContact` calls and gives it the turrets at the fourth: two
  shut-down vehicles set the count back to 1 in turn, and from the fourth contact on the capture function runs at
  every contact [S, read; not run].
- **A fast vehicle does not miss a thin trigger** [R, retail 1.000 server and client]: a player's Predator at about
  32 m/s called `onEnter` and `onLeave` on every pass through a box trigger 1 m deep, `onEnter` with its centre still
  a few metres short of the box, so the vehicle's own size is tested against the box, not its centre point (a
  reading). Not run: a flyer, a smaller vehicle, a gate under 1 m, a thin gate with "Is Sphere" ticked (by the reading
  above it would work only near its middle). A trigger a vehicle drives
  through is the community's lap counter: the NASHERC race maps (Com. Sentinal's `NASHERCstdLib.cs`, 116 maps) place `.mis`
  triggers with script classes `finishline`, `checkpoint1`, `checkpoint2`, `pitroad`, `exitpitroad` across the track
  and count laps in `finishline::trigger::onEnter(%trigger, %vehicleId)` [C].
- **The editor's class field is saved in the `.mis` for every kind of object** [S, the stock `.mis` files read with a
  decoder of their records]. The mission editor shows each object's name first and its class ("Script Class:")
  second. For structures, triggers and turrets the class is plain text in the record: WAR_Martian_Standoff's
  generators carry `redGen1` ... `yellowHQ`, the classes of its `redGen1::structure::onDestroyed` and the rest;
  DM_Bloody_Brunch's heal pad carries `ZenHeal`. A vehicle's record (Herc, Tank, Flyer) is stored compressed, so its
  class cannot be found by searching the file as text; about half the vehicle records of the corpus's `.mis` files
  hold one (144 different classes). HA1's vehicles carry `convoy`, `patrolA`, `patrolB`, `rebel` and `flyer` (its
  `convoy::vehicle::onDestroyed` and the rest), HB1's `impPatrol1` ... `impPatrol5`, CC1's `human` and `transport`.
- **To hear one structure of the `.mis` destroyed:** when it has a script class (`mis_tree.py` prints it), write that
  class's handler, as `WAR_Martian_Standoff.cs` does (`redGen1::structure::onDestroyed`); when it has none, write the
  plain `structure::onDestroyed(%this, %attackerId)` and compare `%this` with `getObjectId(path)`, as
  `DM_City_on_the_Edge.cs` does for its three water towers [S].
- **A group's name is not a handler prefix** [E; R, 1.004, 1.000 and 1.003r]: the engine never looks at the groups
  above the object. Handlers such as `HB1.cs` `impPatrol1::vehicle::onMessage` (for the Hercs `imp1`-`imp3` in
  `MissionGroup/impPatrol1`) and `CC1.cs` `human::vehicle::onAttacked` (for Hercs in `MissionGroup/vehicles/HUMAN/...`)
  work because Dynamix gave those vehicles a class with the same word as their group [S]. A vehicle put in a group with
  `addToSet`, at any depth, gets the plain handler, or its own name's if it has one.

The 13 vehicle events looked up this
way: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`, `onArrived`, `onScan`, `onSpot`, `onNewLeader`,
`onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E]; stock defines `vehicle::onAction` in `squadActions.cs` [S].

Names and arguments: the exe's callback tables [E] and the stock libraries' definitions [S]; a row's own tag says more.

| Callback | Arguments | When |
|---|---|---|
| `onMissionStart(%player)` | the first player's ID, may be left out [S, `HC2.cs`; E, 1.004] | "called when the first player enters the sim (from the wait room)" (stock `missionStdLib.cs` comment [S]); not when the server starts |
| `onMissionEnd()` | — | mission ends; in single player it was not called after `forceToDebrief()` [R, retail 1.000] (section 2.2) |
| `onSPClientInit()` | — | single-player mission is ready, after `onMissionStart()` (section 2.2); stock missions set up actors here |
| `onMissionPreLoad()`, `onMissionLoad()` | — | called by the script function `loadMission()` in `stdlib.cs`, in that order: `onMissionPreLoad()` right after the `.mis` objects are loaded, `onMissionLoad()` last, "just after the mission has loaded, before any players are added" [S] |
| `setDefaultMissionOptions()`, `setDefaultMissionItems()` | — | called by the Create Game screen when a map is picked [R, 1.004]; only that screen calls them, never a dedicated server or `loadMission()` [E, retail 1.000 and 1.004], so on a dedicated server the server file's `$server::` values stand (section 2.0, step 2) |
| `player::onAdd(%player)` / `player::onRemove(%player)` | player number | player joins / leaves. Inside `player::onRemove` the leaving player is still counted and its data still readable; a player who left and joined again, alone on the server, got the same number (2049) with nothing stored under it from before [R, 1.003r] |
| `vehicle::onAdd(%veh)` | vehicle id | a vehicle (player or AI) enters the world; for a script-made one it runs inside `newObject` / `loadObject`, before that call returns [R, 1.004; 1.003r and 1.000]; for one placed in the `.mis` it runs during the `.mis` load, before `onMissionLoad` [R, 1.003r and 1.000]. It runs for every vehicle added, as its name says: each drop-in, the first and every one after a death, adds a new vehicle (the M.I.B. Scripting Tutorial puts its "when they spawned" code in it) [C]. |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | ids | **`%destroyer` is the vehicle's last attacker, or the vehicle itself when nothing had hit it**; it is not always a vehicle (`DMstdLib.cs`: "this is weird but %destroyer isn't necessarily a vehicle") [S; R, 1.000]. A script kill, a leave and a ram: notes 1-3 below the table. To credit a player: test `%destroyed != %destroyer` first, as `Starsiege_Football.cs` does ("If this player didn't kill themselves..."), then `%player = playerManager::vehicleIdToPlayerNum(%destroyer); if (%player != 0)`, as `CTFstdLib.cs` and `WAR_Martian_Standoff.cs` do [S] (note 2). `getTeam(%destroyed)` still gives the wreck's team (stock `CTFstdLib.cs`) [S] |
| `vehicle::onAttacked(%attacked, %attacker)` | ids | each projectile that hits is one call [R, 1.003r]; physical contact is logged too (section 6); it runs before the hit's damage lands, the destroying hit too (its `onAttacked`, then `vehicle::onDestroyed()`, in one tick) [R, retail 1.000 server]; a heal here is how scripts keep a vehicle alive (section 8, "A vehicle that does not die"). Read in 1.004's code [E, not run]: it runs on the server only, while the vehicle is not destroyed, for plain weapon damage and collision damage; the program's separate damage kinds fire, heat, electric and internal do not call it (not the `Therm %` and `Elec %` columns of `datProjectile.cs`: hits of Lasers, and of an Olympian with only Blasters, EMPs and Nanite Cannons (which of the three was not told apart), did call it [R, retail 1.000 server, 1.003r client; not run: the ELF]); splash damage calls it once for each part of the vehicle the blast reaches, so a script that counts calls counts parts, not shots. No argument tells weapons fire from a hull collision, here or in `turret::onAttacked` [E, 1.004; not run] (a ram into a building called no `structure::onAttacked`, note 4 [R]): a script that counts attacks also counts a team mate's bump, and in a ram the one named attacked can be the rammer (note 4; section 6). An AI Herc or tank that turns at once on an enemy within about 40 m calls it with no shot fired [E, 1.004; not run] |
| `vehicle::onScan(%scanned, %scanner, %string)` | ids | scan completes |
| `vehicle::onTargeted(%targeted, %targeter)` | ids | a vehicle is targeted: it shows an AI pilot's awareness of another vehicle, even when it does not attack [R, 1.003r]. **An `Attack` order to an AI with no earlier order sets the target without calling it** (`getTargetId()` reads the target in the order's tick); a target the AI then takes by itself, or takes back after `order(%v, Attack, 0)`, calls it [R, 1.000 server]. An `Attack` order to an AI standing on a `Guard` order calls it for its target inside the `order()` call [R, 1.000 server, 1.003r client] |
| `vehicle::onSpot(%spotter, %target)` | ids | the artillery spotter's event, of the Laser Targeting Module (LTADS, component 860, "Enables vehicle to spot for artillery"); it comes once, about 6 s after the spotting starts, if the target is within 1500 m and in view (mike the goad, tJY forum, 2000) [C; not run]; an empty `%target` means the target is lost. The three stock definitions test for that and hand `%target` to the campaign's guns [S]; Gen. Raven's C&D maps order a player's turrets with it (`order(%player.turgroup, attack, %target);`) [C]. Not a general "AI saw something" |
| `vehicle::onArrived(%veh, %where)` | ids | a vehicle reaches a guard point / path marker (every vehicle, a player's too: stock `HA5.cs` tests `%who == $playerId`): once per arrival; `%where` is the point reached (a drop point of a patrolled group), sometimes the vehicle itself [R, 1.003r]. After `Guard` to a single nav marker (`newObject(..., ESNavMarker)`) it was the marker [R, retail 1.000 server]; after `Guard` to a single `SimMarker` made by `newObject(..., SimMarker)` it was the vehicle itself at every arrival of a Herc [R, 1.003r]; for a flyer it is the marker [S, `CA1.cs`; E, 1.004]. **After `Guard` to three numbers it is called too, but `%where` is no object: test the vehicle (`%who`) there, not `%where`** [R, retail 1.000 server]. A Herc gets one call with a number that `isObject()` reads False; a flyer gets repeated calls, about 0.3 s apart, naming unrelated existing objects, from the first second, while it still climbs at its start: for an arrival order it to a nav marker. A path is patrolled in a loop, with no end event: scripts test `%where` against the last marker's id and give a new order there [S, C]: section 8, "Acting at a path's end" |
| `vehicle::onNewLeader(%veh)` | id | group leader changed; also inside `order(v, MakeLeader, true)` [R, 1.003r and 1.000] |
| `vehicle::onDisabled(%veh)` | id | a flyer on the ground that has lost its lift, never one still in the air; called for no Herc or tank [E, 1.004; not run]. Stock uses it for flyers only, as `HA2.cs`'s cargo ship [S] (the skill's [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md)) |
| `vehicle::onEnabled(%veh)` | id | as named: the vehicle enabled again; when exactly is not read or run |
| `vehicle::onNewTarget(%veh, %target)` | ids | a computer Herc or tank has chosen, at its `targetFreq` check, something other than its present target; `%target` is 0 when nothing is left. Not for a player's vehicle without a pilot, a flyer, a drone, a target the script ordered, or while `HoldPosition` is on [E, 1.004]. No script of the corpus uses it. An order inside it: the skill's [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md) |
| `vehicle::onAction(%action, %param1, %param2)` | action, two values | a player's action to the squad: stock `squadActions.cs` ("Squadmate Action Defaults", run by `missionStdLib.cs`) echoes "Responding to player action" and passes it on as `order( PlayerSquad, %action, %param1, %param2 );` [S]. The engine calls it only in the campaign and in training, when the player's cloak or active radar changes: `("Cloak", "true"/"false")`, `("UseActiveRadar", "true"/"false")`, no third value and no vehicle id [E, 1.004; not run] |
| `vehicle::onMessage(%veh, %message, %_1, … %_9)` | id, text, ids | `TargetDestroyed`, `ArtilleryHit`, `ArtilleryMissed`, `ArtilleryFired`, `ArtilleryInRange`, `ArtilleryOutOfRange`, `ArtilleryOutOfAmmo`. `%_1` is the target the message is about: Dynamix's Nov 1998 beta `HA4.cs` echoes it for `ArtilleryMissed`, `ArtilleryOutOfRange` and `ArtilleryFired` (whose `%_2` is the shell's id) [S, beta]; Gen. Raven's C&D maps and `Harvest_StdLib.cs` read the destroyed turret from it for `TargetDestroyed` [C]. `TargetDestroyed` comes to every vehicle whose target was destroyed, whoever destroyed it (Orogogus, tJY forum, 2000) [C], the player's vehicle too (stock `CB1.cs` has Nexus answer it for `$missionObject.playerId`) [S]. "None from turrets or drones. Turrets report turretOwner if such exists" (`SS function.doc`, an annotated copy of Orogogus's list) [C]. `ArtilleryFired` is in the beta [S, beta] and Dolf Kooz's `moonpatrol.cs` [C], `ArtilleryInRange` in `moonpatrol.cs` only [C]: neither is in a retail stock script [S], and both are sent [R, retail 1.000]. **`TargetDestroyed` comes once, to the AI whose target it was in that tick** (`%_1` the destroyed vehicle), after a script's `healObject(%t, -50000)` too; **none comes at a `deleteObject()` of the target, at its player's leave, or when the target is a structure** [R, retail 1.000] (`OVStdLib.cs` 3.5 retargets from `target::structure::onDestroyed` instead [C]). Artillery (Nikes) sends `ArtilleryInRange`, `ArtilleryFired` per round, `ArtilleryHit` per hit and `ArtilleryOutOfAmmo` (`%_1` empty) [R, retail 1.000]. `ArtilleryOutOfRange` comes once when the target is beyond the range, and the gun then drives to it by itself; it comes again and again when the shell cannot reach a target within the range, and the gun stands [E, 1.004]: the skill's [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md) |
| `structure::onAttacked(%this, %attacker)`, `onDestroyed(%this, %destroyer)`, `onScan(%scanned, %scanner, %string)`, `onAdd`, `onDisabled`, `onEnabled` | ids | static shapes; `.mis` StaticShapes (`xzen_dark.dts` generators) destroyed by `damageObject()` called neither `onAttacked` nor `onDestroyed` [R, retail 1.000; not run: by weapon fire]. Read in 1.004's code [E, not run]: once someone has attacked a static shape, `structure::onAttacked` runs for every damage event on it, burn ticks included, with the last attacker's id (the `damageObject()` runs, with no attacker, fit this). `structure::onScan` runs at every finished scan [R, a 1.004-based improved build, not stock], so a reward given in it needs a flag of its own: stock `ha6.cs`'s `cache::structure::onScan()` tests none and gives its weapons at each scan [S] |
| `turret::onAttacked`, `onDestroyed`, `onAdd`, `onDisabled`, `onEnabled` | ids | the `structure::` events, for a turret; not run |
| `trigger::onEnter(%trigger, %obj)`, `onContact`, `onLeave`, also `onAdd`, `onEnabled`, `onDisabled` | ids | `%obj` is the object inside, for a vehicle its vehicle id (stock `reload::trigger::onContact` passes it to `isShutdown` and `reloadObject`) [S]; `onContact` repeats while the object stays inside |
| `<path>::camera::waypointN(%this)` | — | a camera path reaches waypoint N (cinematics) |

There are no other `vehicle::` / `structure::` / `turret::` / `trigger::` events; a handler with
any other name (`vehicle::onKilled`, `vehicle::onDestoyed`) is never called [E].

Notes to `vehicle::onDestroyed()`:

1. **A script kill keeps the last attacker.** A vehicle hit by an AI or a player, then destroyed by
   `damageObject(%v, 100000)` or `healObject(%v, -50000)`, gives the hitter as `%destroyer`, and stock's death message
   credits it; for a player hitter `vehicleIdToPlayerNum(%destroyer)` is the player's number and the console prints
   `KILL: 2049 2048` [R, 1.000 server, 1.003r client; `healObject` after a player's hit not run]. A vehicle that
   nothing had hit is its own `%destroyer`: `isObject(%destroyer)` True, `vehicleIdToPlayerNum(%destroyer)` 0,
   stock's message "<name> died.", no `KILL:` line [R, 1.000 server]. The engine calls `vehicle::onDestroyed()` inside
   the command, before the script's next line [R, 1.000 server]. So "nobody's kill" is `%destroyer == %destroyed`, the
   test stock `DMstdLib.cs` makes before `antiTeamKill()` [S]. **A `damageArea()` blast is the other case: `%destroyer`
   is -1** [C; E, 1.004], and the earlier attacker is forgotten [E, 1.004; not run]; Gen. Raven's Command & Destroy maps
   test for it (`%destroyer == -1`) and credit a player number they kept [C].
2. **Crediting.** `vehicleIdToPlayerNum(%destroyer)` is 0 for anything but a player's vehicle, an AI Herc and a turret
   included (section 3, the `playerManager::` commands) [R, 1.004 and 1.000], so no separate test that `%destroyer`
   is a vehicle is needed. The one case to keep out is the own id, which gives the destroyed player himself, so a
   vehicle that nobody destroyed earns nothing; stock WAR's team test (`getTeam(%destroyer) != getTeam(%this)`) keeps
   it out there [S]. A script that rewards the destroyer heals or reloads `%destroyer` with no test of what it is:
   `DUELS.cs` (by {KOD}~Darkstar~HC) runs `reloadObject(%destroyer,10000);` and, once the destroyed vehicle is a
   player's, `healObject(%destroyer,50000);`; :e: Drake's `duelStdLib.cs` heals and reloads it after its own mark,
   `if(%destroyer.isAI)` [C]; stock `DM_Terran_Conquest.cs` gives `healObject(%destroyer, -10000)` in
   `Buddha::structure::onAttacked()` [S]. Stock calls `resetLastHitBy(v)` first in `antiTeamKill()`, which then kicks
   the player or uses `damageObject()`: "since whatever we do will kill the offender, avoid recursion" [S].
3. **A player who leaves is destroyed**: `player::onRemove` runs first, then `vehicle::onDestroyed` with the last
   attacker as `%destroyer`, or the vehicle itself when nothing had hit it [R, 1.003r and 1.000; retail 1.000 server,
   1.003r client]. Dynamix's DrAwkward on the tJY forum (1999), asked whether a player quitting counts as being killed:
   "yes quiting is a death" [C]. To leave him out of a count or a message, mark the player in
   `player::onRemove(%player)` (`%player.late = true;`) and test the mark in `vehicle::onDestroyed()`: `%player =
   playerManager::vehicleIdToPlayerNum(%destroyed); if (!%player.late)`. Com. Sentinal's `NASHERCstdLib.cs` does so with
   `.late`, {HM} Sabre's `TDM_Bombardment.cs` with `.dead` [C]. A player who backs into the wait room by Esc and enters
   the vehicle bay, as to change Hercs, has his vehicle reported destroyed the same way. `%destroyer` is then "the last
   person to hit you" (the game's own warning, `Gui.Strings.cs`) [S], or the vehicle itself when nothing had hit it or
   the last hit came from his own side; Esc alone destroys nothing [E, 1.004; not run]. **Do not `kick()` or `ban()`
   anybody directly inside `player::onRemove`:** for the leaving player it leaves the server's code reading a connection
   that is no longer there, which can crash it; for another player it can remove the wrong one's vehicle and record, so
   he is kicked a moment later by `schedule()` [E, 1.004; not run] (the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8). None of the 356
   definitions of `player::onRemove` in the corpus does it.
4. **A ram into a structure makes the rammer his own last attacker** [R, retail 1.000 server, 1.003r client]: each
   ram calls `vehicle::onAttacked` three times with the rammer's own vehicle as attacker (no `structure::onAttacked`).
   A later leave then gives him as `%destroyer` (console `KILL: 2049 2049`, stock's message "<name> died."), not the
   vehicle that had hit him before. Not run: a script kill after a ram (by note 1 it would keep him as the last
   attacker: a reading). A ram does not destroy the rammer by itself: each ram takes a share of what is left of every
   part [R, 1.000]. A server that wants to credit the last other attacker has to keep
   it itself in `vehicle::onAttacked` (a proposal, in no script of the corpus).

## 5. Core commands

Signatures use the engine's own usage text where it has one [E]. `[x]` is optional. In the tables of this section a row
with no tag of its own rests on that usage text and the exe's handlers [E].

**Talking to players**

| Command | Notes |
|---|---|
| `say(to, channel, text [, wav…])` | `to`: `0` or `"Everybody"` = all; a player number; an unstarred team tag (`IDSTR_TEAM_RED`); or, when a player's own client runs it (quick chat), `"Team"`, `"Target"`, `"TargetTeam"`. What other text does (SQCGen 3.1's `"MyTeam"`, `"MyTarget"`) is not run; a client reaches one player with that player's number, itself with its own (SQCGen 4.0, `quickchat.cs` `qcx::say()`, `qcx::sayself()`) [C]. **`channel` is a number, so that `killChannel` can silence a speaker** [S]: Dynamix's missions give each speaker its own (`actorTalks(%id, %tag, %wav)` is `say(0, %id, *(%tag), %wav);`, and `killChannel(%id)` runs when that actor dies; cinematic narration is on 2). For a plain announcement scripts pass 0, as stock `DMstdLib.cs`'s death message does (`say( 0, 0, %message);`), by far the commonest value in the corpus; stock `WAR_Martian_Standoff.cs`'s building messages pass 1234 (`say(IDSTR_TEAM_YELLOW, 1234, %txt, "ene_struct_dest.wav");`) [S, C]. OVStdLib 3.51 (dun_Starscaper, 2004) moved every `say(..., 0, ...)` to a channel of its own (10, 11, 12; ambient sounds 100-200) "to prevent interference" [C]. On one channel a line with a sound makes the next wait until it is over, at most three waiting [E, 1.004; not run] (the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 1, "Lines on one channel"). Extra `.wav` names: one is picked at random. Text can be a starred tag (`*IDMULT_…`). Chat flood guard: note below the table. |
| `messageBox(player, text)` | `0` = everyone. **The box stays until the player closes it, so it is read. Keep it to 254 characters or fewer, each `\n` and tag counted**: longer boxes were drawn cut, to 255 characters or to a few, unpredictably [R, 1.000 server, 1.003r client]; the community knew it was cut (Dolf Kooz, tJY forum, 2000: "it can only hold so much text"; G0liath, Clancore forum, 2004) [C]. **Several boxes queue in the order sent**, one shown at a time, each closed by Enter or OK (dun_Starscaper and Wetsun, Clancore) [C; R, the same]; The box keeps its size and wraps by width, about 53 characters a line, mid-word [R, the same]. While a box is open the player's throttle keys do not reach the vehicle [R, 1.003r and 1.004] ([`fixing-scripts.md`](FIXING_SCRIPTS.md)). Line breaks, tags, `localMessageBox()` and the box at join: notes below the table |
| `setHudTimer(seconds, direction, header, timerSet [, player])` | direction: text starting `-` or `d` counts down, anything else up (`-1`, `1`, `down`, `up`). `timerSet` is a string of the digits `1`, `2`, `3` naming which of the three HUD timers to set (`12` sets two; `a` sets all). Without `player` it goes to every player. Stock scripts clear a timer with `setHudTimer(0, 0, "", 1, %player)` |
| `playSound(player, sound, profile [, object \| x, y, z])` | `0` = all; profiles `IDPRF_2D`, `IDPRF_NEAR`, `IDPRF_MEDIUM`, `IDPRF_FAR`. At most 17 sounds play at once (the engine's test lets one past its limit of 16); `sfxSetMaxBuffers` raises it, to 32 at most; the rest are suspended by priority, and a sound that does not loop stops [E, 1.004, not run]. Six `sfxAddPair()` lines of stock `sound.cs` name files that 1.004 does not hold: `repair_complete.wav`, `cy_repair_complete.wav` (shipped as `repairs_complete.wav`, `cy_repairs_complete.wav`), `hercsmall.wav`, `hercmed.wav`, `hercbig.wav` (shipped as `herc_small.wav`, `herc_med.wav`, `herc_big.wav`) and `cy_yel_flag_sur.wav` [S] |
| `fadeEvent(player, in\|out, seconds, r, g, b)` | fades the player's screen to a colour and back [S, every stock call]: `out` goes from the view to the colour over `seconds`, `in` from the colour back to the view. Stock pairs them, `out` then `in` of the same colour, the `in` scheduled once the `out` is done: `randomTransport()` in `multiplayerStdLib.cs`, white, `fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0);` then `schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2);`; black `out` before a camera change and `in` at the next path's `waypoint1` in the cinematics ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), campaign). `player`: `0` = every player (`CTFstdLib.cs` `winEvent()`), else a player number; `randomTransport()` tests `if(%playerNum != 0)` first, because `vehicleIdToPlayerNum()` of an AI vehicle is 0, which would fade every screen. The colour is red, green, blue, each 0–1: Dynamix's comment over `%orderFade = "fadeEvent(0, out, 5, 0,0,1 );";` is "Fade to Blue", over `1,0,0` "Fade to Red" (`Starsiege_Football.cs`); `CTFstdLib.cs` fades to the winner's colour at half strength (red `0.5, 0, 0`, yellow `0.5, 0.5, 0`, purple `0.345, 0.1254, 0.254`); `WAR_Martian_Standoff.cs` to red `1.0, 0, 0` or yellow `1.0, 1.0, 0` before `missionEndConditionMet()`. Stock seconds run from `0.0` to `5` (`HE1.cs` once `100.0`) [S]. Two of Dynamix's forms nothing explains: `HE2.cs` `getAwkward()`, `fadeEvent(0, out, 2, 250,250,250 );` then `schedule("fadeEvent(0, in, , 0,0,0 );",4);` (colours over 1, as the community's `3,3,3` in Gen. Raven [M.I.B.]'s `C&D Antipode.cs`, and an empty `seconds`): not run. The dunSiege site's cinematics tutorial writes the time last, `fadeEvent(%who, in\|out, %r, %g, %b, %time)`; every stock call, the exe's usage text (`fadeEvent id In/Out duration redF greenF blueF` [E]) and the same site's `dunStdLib` (`fadeEvent(0, "out", 10, 0.5, 0.5, 0);`) put the seconds third [S, C] |
| `setGameInfo(text)` | rules text shown in the game-info screen |
| `killChannel(channel)`, `flushChannel(channel)`, `setChannel(channel, sounds, waiting)` | `flushChannel` stops the sound and drops the waiting lines of a chat channel (0–65535); `killChannel` also closes the channel, text included, for every player who has had a line on it, until he leaves the server; `setChannel` sizes the queue (1-4 sounds at once, 1-8 lines waiting, three unless set; the checker warns at a fifth line at once; in no script) [E, 1.004; not run] (the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 1) |
| `echo(a, …)`, `dbecho(level, a, …)` | console output; keep a line under about 500 characters (the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8) |
| `setCursor(simCanvas, "file.bmp")` | the mouse cursor's picture, on the machine that calls it; stock `console.cs` sets `"cursor.bmp"` [S]; another of the game's `.bmp` files works the same [C] |

Notes to `messageBox()` [R, 1.000 server, 1.003r client, unless tagged otherwise]:

- **`\n` starts a new line and counts as one character; `\n\n` leaves a blank line, and the box does not grow** (a
  seventh line lies under the OK button). Dynamix's own boxes use `\n`
  (`messageBox(%curPlayerNum, strcat("GAME OVER! \n", %Team, " won the game!"));`, `CTF_Stab_n_Grab.cs`, the Players
  Council beta of Oct 1998; `"You've committed too many fouls!\nWelcome to The Penalty Box!"`,
  `Starsiege_Football.cs`) [S, pre-release], the community `\n\n`
  (`messagebox(0,"GAME OVER\n\n" @getName(%playerNum)@" won the Game!");`, `SwarmStdLib.cs`) [C].
- **A font tag is not read in a box**: `<F2>` at the start is drawn as the text `<F2>` and counted, though two
  community scripts start a box so (CybriTron's `AI_CybriTron_Earth_Arena_systems.cs`, `TDM_Bombardment.cs`) [C].
- `localMessageBox()` on the client has the same limit and wrapping, so the limit is the box's [R, 1.003r client].
  Raven [M.I.B.]'s quick chat (2003) gives its help as 17 `localMessageBox()` calls in one function, numbered
  `(1/17)` ..., where its older help was 16 `say()` lines scheduled 4 s apart [C]. `say()` draws long text whole, as
  several chat lines that "will scroll off the screen" (Dolf Kooz) [C; R].
- **A box at join is the community's greeting** (in 261 `player::onAdd()` bodies of the corpus, e.g. NASHERC's
  "Welcome to NASHERC's " @ $missionName @ "! ...") [C]. It is drawn in the wait room at once, before a vehicle is
  chosen, and takes the wait room's keys until OK (JOIN GAME is not reached till then); it is not shown again at the
  drop-in.

**The chat flood guard is the sender's own client, and a script's `say()` does not pass through it** [E, retail
1.000; not run]. Each chat typed, or sent by a chat hot key, is checked against `$chat::numConsecutiveAllowed`
(default 5), `$chat::consecutiveThreshold` (default 5 s) and `$chat::mutePenalty` (default 15 s): when that many
chats fall within the threshold, the client mutes itself for the penalty and shows `IDSTR_MUTE_CHAT_FLOODING`; nothing
is sent. No stock script sets the three. A host answers a flood with `kick()`.

**Objects and world**

| Command | Notes |
|---|---|
| `getObjectId(path)` / `getObjectName(id)` / `isObject(idOrPath)` | an id or a full path; a bare name only while the object is at the root, not in MissionGroup; `isObject(0)` is `True` (section 3) [R, 1.003r and 1.000]; an id freed by `deleteObject()` can go at once to the next object made, so `isObject()` of an old id seconds later does not say the old object is gone [R, 1.000 server] |
| `getPosition(obj [, x\|y\|z\|r\|d])` / `setPosition(obj, x, y, z [, zrot [, xrot]])` | `getPosition`: only the axis's first letter counts: `r`/`rot` = heading in radians, `d` = degrees; with none, returns `"x y z"`. **`setPosition`'s `zrot` is in degrees** (set 90, read back `rot` 1.570796, `d` 89.999995); heading 0 faces north [R, 1.003r and 1.000]. North is +y: a position north of another has the larger y (Mercs' `MI_Mars_3_SandD.cs` calls a direction with `%dy >= 0.866` "north"; `BoostStdLib.cs`'s `forward()` moves a vehicle at heading 0 along +y) [C]. **A heading grows to the left**: 90 is west (-x), -90 east (+x), so the point `%d` metres ahead of heading `%h` (degrees) is `x + cos(%h + 90) * %d`, `y + sin(%h + 90) * %d`, with a script's own `cos()` and `sin()`, as the engine has none (`forward()`) [C; `calcAndDrop()` of stock `CA4.cs` agrees, S]. The map's middle, as its maker set it, is `$server::HudMapViewOffsetX`, `$server::HudMapViewOffsetY`, the centre of the HUD map: `loadMission()` sets both to 0 before the map script runs, the map script may set them (stock `DM_Heavens_Peak.cs`: -1500, 2500), then they are passed to `setHudMapViewOffset()` [S]; the HUD map shows 8192 m by 8192 m around it, and the terrain's main area is -4096 to 4096 on both axes, repeating outside [C, Super Powio's Terrain Exporter]. No command reads a map's size. To copy a heading, pass `getPosition(v, d)` back: `rot` passed back turned a heading of 90 into 1.57 degrees [R, 1.003r and 1.000]. `setPosition` is the game's "warp". **A player's vehicle keeps its heading**: `setPosition` moves it and ignores the heading given, where a script-made Herc turns [R, retail 1.000 server, 1.003r and 1.000 clients]. A player's vehicle takes its heading from its drop point in the `.mis` [R, the same]. Not known: a way to turn a player's vehicle by script. **On a building:** a joined player's Herc set 5 m above the roof of an interior (City 8207, 92 m tall) stood on the roof, read back there 3 s and 10 s later (z 192.12); set the same way above a destructible building, a StaticShape (City 8244, 50 m tall; 8235, 18 m), it ended inside the shape (z 105.47 on 8244, 5.5 m above the ground) and could not walk on it, and 8235, already destroyed and drawn as its wreck shape, was not walkable either [R, a 1.004-based improved build, not stock; dedicated server, City]. So a script can put a vehicle on an interior's roof, not on a destructible building (a StaticShape) such as City's 8244 and 8235 (two shapes tried). 8207 and 8244 read their base as their place (`getPosition` z = the ground, 100.0) [R, the same]; stock `DM_City_on_the_Edge.mis` stands its 15 StaticShapes at the ground's own height too (z 100) [S]. So a script places such a shape at `getTerrainHeight()` with nothing added. **A group or a set in place of one object:** stock campaign scripts pass one (`playerSquad`, `ca0.cs`; `$goad`, `HC2.cs`; `$squad3`, `CC2.cs`) [S]; every member, those of groups inside it too, goes to the one point given, a vehicle that would stand on another being lifted 10 m at a time (the checker warns with `--strict`) [E, 1.004; not run]. A script that keeps a squad's spacing: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2. |
| `getDistance(a, b)` / `getGroupDistance(a, b)` | metres between two objects, each given as an object id (a vehicle ID, a nav marker's id: `getDistance(%obj1, %obj2)`, stock `missionstdlib.cs` `checkDistance()`) or a full path (`getDistance(getObjectId("MissionGroup/Center"), $playerId)`, stock `CA2.cs`); for a player the scripts pass the vehicle ID, not the player ID (what a player ID gives has not been run): stock campaign `$playerId` is `playerManager::playerNumToVehicleId($playerNum)` (`CA1.cs`), the community's `getDistance(%player.car, $navRed)` reads a vehicle ID kept on the player (`RC_Rampage.cs`) [S, C]; to the id of a deleted vehicle `getDistance()` read 0 in most ticks and 57-821 m in others [R, 1.000 server] |
| `getTerrainHeight(x, y)` | negative if there is no terrain there. **Every z a script passes** (`setPosition`, `dropPod`, `setDropPodParams`, an `order(..., Guard, x, y, z)` point, a new object's place) is the ground's height there, `getTerrainHeight(%x, %y)`, plus a height above it, unless the point is read from an existing object, whose `getPosition(%obj, z)` is then used: stock `setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );` (CA4.cs), `dropPod( %x, %y, getTerrainHeight(%x, %y) );` (CC1.cs), `%z = getTerrainHeight(%x, %y) + 60;` (multiplayerStdLib.cs), `schedule(   "dropPod(   getPosition(" @ $dropStart1 @ ", x),   getPosition(" @ $dropStart1 @ ", y),   getPosition(" @ $dropStart1 @ ", z),"` ... (CA4.cs, a scheduled text) [S]; the community the same, in hundreds of files (`%z = getposition(%trigger,z);`, `%z = getTerrainHeight(%x,%y)+20;`, Gen. Raven's C&D maps) [C]. `getTerrainHeight` is the ground's height, not a building's or a vehicle's on it: Dolf Kooz's `checkPosition(%this)` (his `ovcStdlib.cs`, Over Run Convoy, and Moon Patrol maps, scheduled 5 s after a convoy vehicle is placed, 12 s after a new AI) moves a vehicle that stands more than 10 m above the ground ("on top of a building or another vehicle", his comment) by up to 150 m in x and y and checks again 4 s later, and lifts one found below the ground to 3 m above it; one placed inside a building stands at ground height and is not caught ("they can still get placed inside of buildings", tJY forum, 2000) [C]. |
| `healObject(id, amount)` / `damageObject(id, amount)` / `reloadObject(id, amount)` | a kill by `damageObject()` or `healObject(id, -50000)` names the vehicle's last attacker as `%destroyer`, or the vehicle itself when nothing had hit it (the `vehicle::onDestroyed` row, section 4) [R, 1.000]. A very large `damageObject` value destroys; so does `healObject(id, -50000)` [S; C; R, 1.004, 1.003r and 1.000]. The wreck is still an object afterwards (`isObject` is `True`, its fields and `dataStore` keys stay, `isGroupDestroyed` is `True`; healing does not bring it back: `healObject(%w, 50000)` returns `true` and `isGroupDestroyed` stays `True`) [R, 1.003r, 1.000 and 1.004]. On an Olympian (10000 armor) `damageObject(v, 100)` took about 70 [R, 1.000 and 1.004]. **`damageObject()` lowers the armor of every part; with no armor component it takes the parts' and weapons' structure instead** (a Talon with armor: armor down, structure whole; one loaded from a vehicle file with empty armor and shield mounts: armor unchanged, every part and both weapons lost structure) [R, 1.000 server; a weapon's hit on such a vehicle not run]. **One `healObject(%v, 50000)` restores every part, armor and weapons, on the server's own reading** [R, 1.004 and retail 1.000]. To heal a player's vehicle, do as Rock does: eight calls 0.1 s apart and a `reloadObject` (`RocksServerAdmin.cs`, `RocksVehicleHeal()`: "I don't know why we have to do this so many times to achieve the heal"); spacing the calls fixed "the phantom-damage SS-glitch where damage appears on the HUD, yet the vehicle is healed" (his `version.txt` 2.2) [C]. Smaller heals go down a priority list: first the Head's armor (the first part `dumpDamage` lists; a heal larger than its lack does not flow on to another part), then the `Armor:` total alone, then the other parts' armor together, then the weapons one at a time in `dumpDamage` order [R, 1.004 and 1.000]. A heal also puts back a weapon that was shot off, of its mount's type: one weapon per heal call, with a positive amount only, once that part's repair has nothing left to change; `reloadObject` skips an empty mount [E, 1.004; not run]. A damaged vehicle does not repair by itself [R, 1.004 and 1.000]. A vehicle is added with full ammunition and full armor, so a `reloadObject` or `healObject` in `vehicle::onAdd` changes nothing, as a heal of an undamaged vehicle changes nothing; reload or heal after damage or firing. |
| `damageArea(obj, x, y, z, radius, damage)` | a blast on the vehicles and structures around `obj`, the offsets relative to it [S, C]. It falls with the square of the distance; a structure takes 1 percent on a 1.004 server unless `$server::TeamDamage` is true [E, 1.004; not run]; `%destroyer` is -1 [C; E, 1.004]. The rest: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2, `damageArea` |
| `damage()` / `damageDetail()` | print, they damage nothing: one console line per part of the vehicle this game's own player controls (name, percent, current/full, armor; `damageDetail()`: what each part contains), so nothing on a dedicated server, which has no such vehicle [E, read in retail 1.000, not run in the game]. No command damages one component: `damageObject()` takes a whole object, `damageArea()` a place [E] |
| `setShapeVisibility(obj, bool)` / `deleteObject(obj)` / `renameObject(obj, name)` | |
| `forceScope(obj, seconds)` | on the server: keeps an object on every player's machine although it is far away. Without the seconds it lasts 2 s [E, 1.004; not run]; stock campaign missions write 9999 [S]. Details: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2 |
| `playAnimSequence(shape, seq [, forward])`, `stopAnimSequence(shape, seq)`, `setAnimSequence(shape, seq, pos)` | animated static shapes |
| `setStaticShapeShortName(shape, text)` / `setStaticShapeLongName(shape, text)` | the name a player reads for a building or a turret; a tag's name in quotes (`HA5.cs`: `setStaticShapeLongName( $SafeHouse, "IDSTR_HA5_SCN2" );`) [S] shows the tag's text; the shape is given by id, a path does nothing [E, 1.004; not run]. More: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2 |
| `snow(...)`, `setTerrainContainer(...)`, `activateObject(...)` / `deactivateObject(...)` | `snow()` called on the server reaches every player [C; E, 1.004] and lasts into the next map unless `snow(0)` stops it; `setTerrainContainer()` (gravity) reaches only players who join afterwards; `activateObject()` does nothing to a trigger, a turret, a vehicle or a `.dts` building [E, 1.004; not run]. The forms: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), sections 2 and 3 |
| `lightTerrain("Terrain")`, `saveTerrain("Terrain", file)` | light the ground anew, write the terrain; the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2 |
| `setTerrainVisibility(8, ...)`, `setTerrainDetail(8, ...)` | how far a player sees and how finely the ground is drawn; the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 2 and [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9 |
| `dataStore(obj, key, value)` / `dataRetrieve(obj, key)` | key/value storage on an object |
| `newObject(name, Class, …)` | the mission editor's own calls show the forms: `Herc`, `Tank` or `Flyer` plus one vehicle id (the vehicle gets its stock loadout); drones are class `Tank` with a drone id (there is no `Drone` class); `Turret` plus a turret id; `StaticShape, "file.dts"`; `StaticInterior, "file.dis"`; also `SimGroup`, `SimSet`, `SimTrigger`, `ESNavMarker`, `SimMarker` [S]. Stars are a `SimStarField` (`RegisterObjects.cs`) [S]: the editor's New Mission makes none, as `newMission.cs` asks for `StarField` [S], a class the exe does not have [E, 1.004]; add Stars from the object menu. **A script-made turret** should keep the reach of 200 m every turret starts with (not run): only the mission editor's "Activation distance" sets another, not the 500 of `datTurret.cs` [E, 1.004]. **A wrong form ends the server with no message** [C; R, 1.003r and 1.000]: a Herc with id `"abc"`, 0, -1, 999 or 25 (a Tank's id); `Tank, 1`; `Flyer, 1`; `Turret, 999`; a `.dts` in a `StaticInterior`; a `.dis` in a `StaticShape`. `Drone` (any case, quoted or not; drone ids 60, 65, 71, 94, 134: console `newObject: persistent create failed`, on 1.004, 1.000 and 1.003r), an unknown class, a missing name or class and extra arguments (`Herc, 1, 5, 6`) return 0 and make nothing. A new vehicle is at 0,0,0 (under most maps) and reads `0,0,0` until a tick after it is placed: then `setTeam`, `setPilotId`, `addToSet` into a group in MissionGroup, place it above the ground (or `reDrop`), `order` [C; R]. **A new nav marker, or a moved one, reads its old place in the tick it is placed**: a `Guard` order given in that tick sends the guard to the map's origin, one given 1 s later to the marker [R, 1.003r]. **A Herc id can be defined mid-mission**, as `datVehicle.cs`'s `buildHerc` does: `newHerc(id, "H"); exec(file);` with a vehicle data file, then `newObject` with that id makes the vehicle, a new id (46) or a stock one (33) [R, retail 1.000]. A stock id defined again: a vehicle already in the game reads the new name but keeps its speed; only vehicles made afterwards take the new values [R, retail 1.000]. **A joined client that never defined the id stops responding** when the server makes such a vehicle, while the server goes on listing it as joined [R, a retail 1.000 server, 1.003r client]. |
| `loadObject(name, "file")` / `storeObject(obj, "file")` | `storeObject` writes an object to a file (`.veh` for a vehicle); `loadObject` loads one and returns its id. A stock `.fvh` (bare name, found in `Vehicles\`, or `"vehicles\\Olympian.fvh"`), a `storeObject` `.veh` and a `.veh` built by a vehicle-file tool each give a vehicle with the file's loadout, at 0,0,0; then group, team, pilot, place, order as for `newObject`; it moved and fired after a player's drop-in [C; R, 1.003r and 1.000 for the load, 1.003r for the fight]. `.veh` and `.fvh` are the same format; the vehicle is whatever the file holds, its skin included: three Olympians from one `.veh`, two of them with only the file's skin field set (`skins\olyp_cow.bmp`, `skins\olyp_cs01.bmp`, bitmaps the client has in its `Skins\` folder), drew in three looks on a joined client, each still named `Olympian` by `getVehicleName` [R, 1.000 server, 1.003r client]; a skin bitmap the client lacks: not run |
| `dropPod(marker [, vehicle])` or `dropPod(x, y, z [, vehicle])` or `dropPod(x1, y1, z1, x2, y2, z2 [, vehicle])` | server only. The six-number form falls at 400 m/s (`multiplayerStdLib.cs` times its meteorite by it) [S]: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 2, "Drop pods"; a player's vehicle in one: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8 |
| `setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])` | `dirZ` must be negative |

**Vehicles and teams**

| Command | Notes |
|---|---|
| `getTeam(id)` / `setTeam(id, team)` | team name text (section 3); `getTeamNameFromTeamId(bit)` gives the same text (stock `multiplayerStdLib.cs`, `getNumberOfPlayersOnTeam`) [S] |
| `getHUDName(id)`, `getVehicleName(id)`, `getName(player)`, `getSquad(player)` | `getHUDName` of a script-made turret gave `Yellow Turret` [R, 1.003r], one of four such texts in `gui.strings.cs` (`IDSTR_YELLOW_TURRET`, Red, Blue, Purple) [S]; not run: after a `setTeam()`. `getVehicleName` gives the vehicle type's name: `Olympian`, `Harabec's Predator`, `Goad` [C, M.I.B. Scripting Tutorial; R, 1.003r and 1.000], and `False` for an object that is not a vehicle [R, 1.003r] |
| `getVehicleTechBase(veh)` | e.g. `"H"` for human tech [S] |
| `getWeaponCount(veh)` / `getWeaponId(veh, i)`; `getComponentCount(veh)` / `getComponentId(veh, i)` | loadout inspection; the index runs from 0 to the count less 1: stock `missionStdLib.cs`'s `vehicle::salvage()` walks them with `%index = 0; while (%index < %componentCount) { %id = getComponentId(%this, %index);` [S] |
| `isShutdown(veh)`, `isCloaked(veh)`, `getTargetId(veh)`, `getCurrentTargetID(veh)` | With no target, `getTargetId()` read empty and `getCurrentTargetID()` `0` (an AI that had just lost its target) [R, 1.000 server]; a client script tests `if (!%vehicle)` after `getTargetId(getNextObject("Squad", 0))` (RocksSock.cs) [C] |
| `cloneVehicle(id)` | an AI copy of a live vehicle, loadout included; returns the copy's id. It writes `temp\temp.veh`: without the game's `Temp` folder it prints `ERROR WRITING` and fails [S, stock WAR; R, 1.003r]. Then team, pilot, group, place, order. **Called in `vehicle::onDestroyed()` on the dying vehicle, it makes a live copy at once** [R, retail 1.000] (Com. Sentinal's `AI_Rampage.cs` clones there too [C]). A deleted vehicle's id is given out again at once (a clone took the id of a wreck deleted 9 s before) [R, retail 1.000]: an id kept after its vehicle is gone may name another one. |
| `redrop(veh)` | **re-drops the vehicle at the next drop point of its group, in turn; each group keeps one counter, shared by every vehicle that drops there**, so in play it looks random (the M.I.B. tutorial: "a random drop point") [R, 1.004 and 1.000, deathmatch map; E, 1.004: each group its own counter, so in team play each team's group is walked the same way]. Server only; returns `False`. The group follows `$server::TeamPlay` and the vehicle's team, and a taken point is skipped (section 3, "Drop points"), so a script sets the team before it calls `redrop`. A Herc placed in the `.mis` takes the next point too and does not go back to its `.mis` place [R, 1.000 server, deathmatch map]. Not run: a `.mis`-placed Herc on a team map. A `cloneVehicle` clone is placed with `redrop(%clone)`; it needs no `setPosition` **When to use it:** the vehicles of a standard DM, TDM or CTF map, respawns included; `setPosition` slightly above the terrain for a chosen spot, for the first load of more AI than drop points (redropped, they stack), and in novel game modes such as Overrun (the basics card, "Making AI"). |
| `setVehicleRadarVisible(vehicle, bool)` | `false` takes a vehicle off everyone's radar; stock hides waiting Hercs so (`HA3.cs`: "not visible on radar") [S]. It goes off the next and previous target keys, the name tags and the map too, and off the sensors of AI and turrets; it stays in sight and can be targeted by pointing at it; called on the server, for every player [E, 1.004; not run]. More: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4 |
| `setVehicleSpecialIdentity(veh, on\|off [Yellow\|Blue\|Red\|Purple])` | glow marker (flag carrier) |
| `setHostile(team, hostileTeam…)` | makes the named teams the enemies of `team`, both ways, after forgetting its old ones, so name them all in one call [E, 1.004]; in stock only campaign missions call it (section 2.2) [S]. One team alone makes it hostile to nobody (`setHostile(*IDSTR_TEAM_PURPLE);  // no purple hostilities`, `KOTHstdLib.cs` of Dynamix's January 1999 beta) [S, pre-release]. Community multiplayer maps call it too [C]. On a server it holds for the maps after it too: the sides are set back only when the server is created [E, 1.004; not run]; how a map sets them back: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4 |
| `setNavMarker(marker, active [, player])` | `-1` as player is used for single player [S]. **In multiplayer, `setNavMarker(marker, true, %vehicle)` (the stock `ctfStdLib.cs` form) on a script-made marker shows the player nothing until he presses N** (`IDACTION_NAVPOINT_NEXT`), which labels it `nav point (148 m)` with or without the call; under 125 m a flat green mark is drawn on the ground at it [R, 1.000 server, 1.003r client]. **The label is the marker's string tag, and no script command sets it, so a named nav point is placed in the `.mis`**: a `.mis` marker holds a tag of `mission.strings.cs` and N labels it with that text (training1's `Nav Alpha (57 m)`, `ctf_stab_n_grab.mis`'s `Blue Base (57 m)`); the object name is not the text; a script-made marker reads `nav point` [R, 1.000 server, 1.003r and 1.000 clients, markers set Red with `setNavMarker`]. A `.mis` marker left as loaded (Neutral, no `setNavMarker`) showed no label after N [R, 1.000]; not known: whether the team or the call made the difference. |
| `violate(veh)` | shuts the vehicle down and strips ammo |
| `kick(player [, reason])`, `ban(player, minutes [, reason])` | a ban is forgotten when the server restarts [C], and is no lasting ban: for that, block the player's IP address in the server's firewall. A negative number of minutes does nothing [E, 1.004; not run] |
| `getKills(player)`, `getDeaths(player)`, `getTeamKills(team)`, `getTeamDeaths(team)` | what the stock libraries read for the Kills and Deaths columns and the score. 45 map files define `getKills()` themselves, to return a count the map keeps in its own `vehicle::onDestroyed` (stock `WAR_Martian_Standoff.cs`: `%player.numKills`); that function is then `getKills()` for every caller [S, C]: read the map's tree before saying what a call returns ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 9, "How a map counts kills its own way"). On a stock deathmatch map no file of the chain defines them: the engine's commands answer [S; R, 1.004 and 1.000] ([`basics.md`](BASICS.md), "Scoreboard") |
| `getPing(player)`, `getTeamAvgPing(team)` | read 0 (`0.0`) for a client on the server's PC, in the wait room and the field [R, 1.004 and 1.000]; Rock wrote it always returns 0 [C]; a client on another machine not run |

**Vehicle actions and client input**

`postAction` posts an action to a vehicle as a key would. **A posted value is not a key's press and release: it holds
until another post changes it** [R, a 1.003r client on a 1.000 server]. The rows are a client's script on its own
vehicle (`getNextObject("squad", 0)`, section 3) unless they say otherwise.

| Command or action | Notes |
|---|---|
| `postAction(veh, IDACTION_..., value)` | goes to a vehicle that exists, never to a player number (cloak `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`, `IDACTION_THERMAL_DIFFUSER_TOGGLE`, radar `IDACTION_SENSOR_MODE_TOGGLE`, shield focus ...). It needs its value: without one it prints its usage and does nothing [R, 1.003r client]. It answers `True` also when the value is not applied (an unpowered vehicle). It takes no make or break. A posted value that begins with a digit is first looked up as an object's id, and id 0 is the game's own object list (2048 on a server, another id on a client), so 0 and 0.5 arrive as that number; post them as text with a sign, `"-0"`, `"+0.5"` (the checker warns) [E, retail 1.000 and 1.004; not run in Starsiege; Dynamix's Tribes 1.2 release notes name the same fault]. Detail: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4, `postAction` |
| from a server's own script | **`IDACTION_SPEED` 1 or `IDACTION_STOP` 1 posted by a server's script to a Herc it made ended the server** (0xC0000005) [R, retail 1.000 server, nobody joined, the Herc with AI pilot 64 and given no `setPilotId()`]. `IDACTION_FIRE` 1 did not end it, but the Herc neither moved nor hit a Herc held in front of it. Not run: with a player joined (the AI started), on a player's vehicle, on 1.004. No corpus script posts `IDACTION_SPEED` or `IDACTION_STOP` from a server. |
| shield actions, to an AI | AI do not work a shield modulator or capacitor as a good player does; a script posts the shield actions to them, the focus once and `IDACTION_SHIELD_TRACK` again on a loop [C]: Rock's Killer Klones v2.0 (`RocksKlones.cs`, 2002: "Added the AI Auto-Scapping") does it every 250 ms. Each track post turns the tracking over, on or off, and a new vehicle's tracking has no fixed start, so one post is a gamble and a loop works [E, retail 1.000 and 1.004; not run]. Why, the other scripts (Drake's `smodFocus()`, the fragment in mkhcybrids' `dm_avalanche.cs`), and the parts an AI uses by itself: [`AI_PILOTS.md`](AI_PILOTS.md), the rules to know first and section 8. |
| `IDACTION_SPEED`, `IDACTION_STOP`, `IDACTION_REVERSE_THROTTLE` | **Each posted `IDACTION_SPEED` value sets the throttle, whatever came before: 1 and 0 full forward, -1 full backward; 0 is not a release. Only `IDACTION_STOP` 1 stops the vehicle**, which then holds its place after rolling a few metres [R, 1.000 server, 1.003r client]. A vehicle going full forward takes a few seconds to turn round after a -1, so a backward time counted from the -1 includes them. `IDACTION_REVERSE_THROTTLE` (posted with 1) inverts the throttle: after `IDACTION_SPEED` 1 it drives backward as -1 does, a second post forward again; from a stop it does nothing [R, the same]. The key maps bind it with no value (stock `keyMaps\_defKeyboard.cs:21`, `bindaction( keyboard, make,  numpad0, TO, IDACTION_REVERSE_THROTTLE );`; `Joystick.cs`'s `button4`) [S, C]. A Herc given `IDACTION_SPEED` 1.0 moves within a second [R, stock 1.004 client]. |
| `IDACTION_YAW` | **Each posted value sets the turn's direction, whatever came before: 1 and 0 turn left (heading rising, the left arrow's way), -1 right**, as the right arrow's make does (`IDACTION_YAW, "-1.0"`, stock `keyMaps\_defKeyboard.cs:26`) [S]; -1 posted into a left turn reverses it at the same rate. **Only `IDACTION_STOP` 1 stops a turn**, holding the heading, so a script ends a turn it started with it. The rate is about 1.05 rad/s whatever the value. `IDACTION_YAW` 1 posted after `IDACTION_STOP` did nothing [R, 1.000 server, 1.003r client]. After a stop the vehicle ignores a value within 0.25 of the one before it [E, 1.004]; another value in between frees it. A -1 posted mid-turn was once ignored: `postAction` does not say what kind of device a value comes from, and taken for a mouse step it does almost nothing [E, 1.004]. |
| `IDACTION_FIRE` | **A posted 1 fires at every reload until the ammunition is gone; a posted -1 stops it** [R, a 1.003r client on a 1.000 server]. One shot is 1, then -1 within the reload (1, then -1 0.2 s later, laid one mine of a Proximity 6 pack; 1 then 0 laid all six). 0, 0.5, 1 or 2, `IDACTION_STOP` 1 and `inputRelease()` do not stop it; a 1 after a -1 fires again; a -1 with nothing before it fires nothing. A real tap of the bound fire key fires one shot. Stock binds a `make` (1) and a `break` (0) for its fire keys (`keyMaps\_defKeyboard.cs:63-64`: `bindaction( keyboard, make,  space, TO, IDACTION_FIRE, 1 );`, the same with `break` and 0; `Keyboard_Mouse.cs:31-32`, the left mouse button) [S]. No corpus script posts `IDACTION_FIRE`. Which weapons it fires (the selected group, linked or in turn): the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4, "Fire" |
| `IDACTION_FIRE` -1 in a key map | -1 is a press value in stock: `keyMaps\WingmanLight.cs:29` binds `bindAction( mouse0, make, shift, button0, TO, IDACTION_FIRE, -1.0 );`, its `break` 0.0 (and the ATR2 pack's `Keyboard_Mouse.cs:29`) [S, C]; no script, comment or document of the corpus says what it is for. Bound so after `keyboard_mouse.cs`, neither a plain left press nor shift + left fired, and shift + left stopped a running posted fire; with the plain lines bound again after them, both fired [R, the same exes, real mouse input]. So the line bound last to `mouse0 button0` decides what the button does, shift or not (a reading, not tested). On the keyboard stock keeps the two apart: `keyMaps\_defKeyboard.cs:81` binds `n` to `IDACTION_NAVPOINT_NEXT`, line 82 `shift, n` to `IDACTION_NAVPOINT_PREV` [S]; for a mouse button not run. |
| `IDACTION_TARGET_SELECTED` | `postAction(%vehicleId, IDACTION_TARGET_SELECTED, 0)` selects at once (`onTargeted` in the same tick); a following 1 gave no new event [R, 1.000 server, 1.003r client] |
| `bindAction(device, make, [shift,] key, TO, IDACTION_..., value)` | `make` or `break`; binds a key or button to an action, as the stock key maps in `keyMaps\` do [S]; prints `False` (no return value) [R, 1.003r client] |
| `inputRelease()` | returns `False` and releases no posted press; `inputRelease(keyboard0)` prints its usage [R, 1.003r client] |
| `record(name)` | records the client's game to `recordings\<name>.rec`; call it after the main menu has opened, directly before `joinServer()` (once in the game it prints `you must start recording BEFORE you enter a game`) [R, a 1.003r client on a retail 1.000 server; R, 1.004]. Opening the main menu empties the name [E, 1.004]: `record()` in a start-up script followed by `+connect` printed `Recording file set to ...` and made no file [R, an improved 1.004 build, not stock]. The manual's way is the Recordings option, a prompt at the start of each mission [S, manual]. A game recorded on a 1.004 server does not play back on any stock version [C; E, 1.004]: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 8 |

**Calls that end the game** [R, stock 1.004 under Wine, one run each]: `fov(N)` on a server or in the main menu (it
never changes the view); `setTurretOwner()` on an object that is no turret (a group of turrets is right [C]);
`playAnimSequence()` with a number the shape lacks; `getFancyDeathMessage()` without the three counts of
`$deathMessage`; `newObject()` with a vehicle id nothing defines; `saveTerrain()` under a new name. An argument left
out of one of the game's own commands is an old pointer from memory. The cases: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 9.

**Commands that ended or broke the game when typed bare** [C: `SS function.doc`, an annotated copy of Orogogus's function list, which called each console command with no arguments; made on 1.004]: crashed, `debug()`, `deleteClient()`, `loadSinglePlayMission()`, `preLoad()`, `Ted::attachToTerrain()`, `Ted::getMaxBrushDetail()`, `Ted::redo()`; a "Pure Virtual Function" error, `inputOpen()`, `world()`, and `stopPlayerVehicle()` ("crashes server"); "causes problems, eventually crashes", `newServer()`, `deleteServer()`, `disconnect()`, `ME::ReloadMission()`; `newClient()` closed the client; `inputClose()` "kills all input on the client" until the game is restarted; `createSSMutex()` and `quit()` closed the game. `resetSimTimer(300);` froze the game and Windows 98, by one report (an annotated copy of the same list); stock calls it with nothing in the brackets, `resetSimTimer();` in `loadMission()` [C; S]. (`createSSMutex();` (stock `console.cs` calls it for every start that is not `-s`) makes a Windows mutex named `StarSiege`; when it exists already (another client is running) the game ends at once with exit code 1, before any window or further script line [E, retail 1.000]: one client per desktop. A dedicated server (`-s`) does not call it.) Seen in runs: `newClient()` on a 1.004 server returned `True` and made no player, and `deleteClient()` after it ended the server ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md)) [R, 1.004].

**Time and flow**

| Command | Notes |
|---|---|
| `schedule(codeText, seconds [, object])` | runs the text later, in global scope; returns the fire time in whole seconds (`getCurrentTime()` clock) [S; R, 1.004, 1.003r, 1.000], or `False` if nothing was scheduled. **With an object as third argument the text does not run if the object is deleted first**; an object already gone at the call returns `False`; `0` acts as no object [R, 1.003r and 1.000]. No script of the corpus passes a third argument [S, C]. **A wreck is not deleted, so text tied to a vehicle still runs after the vehicle is destroyed** [R, 1.000 server, 1.003r client, tied to the client's own vehicle]: a text that must not run after a death tests the vehicle inside the text (`isGroupDestroyed()`, on the server only). Not run: a vehicle deleted on the client before the time (a wreck cleared). **A function never schedules itself again with 0 seconds:** the game hangs; use 0.1 or more. Keep the text under 768 characters [both E, 1.004; not run] (the skill's [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 6) |
| `flushConsoleScheduler()` | cancels every pending `schedule`, the stock libraries' included (`CTFstdLib.cs` `carrierDeath()`, `multiplayerStdLib.cs` `Zen::recharged()`, `missionStdLib.cs` `checkDistance()`) [S]. Stock `stdlib.cs` calls it at each mission load on a command-line server only (`if ($CmdLineServer)`); Rock's admin package calls it in `onMissionEnd()` ("less crashes for schedule-intense implementations... like AIs and cloning"), Post-Prometheus `ab4.cs` "To prevent self-scheduling functions from ghosting over" [C] |
| `eval(codeText)` / `exec(file)` | `exec` takes `.cs`, `.mis`, `.dsc`, `.mac` |
| `getCurrentTime()` / `getSimTime()` | simulation time: `getCurrentTime()` in whole seconds (stock pads compare it with stored reset times), `getSimTime()` with fractions: in a scheduled call it reads the time the call was scheduled for, to 0.01 s (a 0.01 s chain read 5, 5.01, 5.02 ...; 1.004 prints 5.01999, its cut last digit) [R, 1.004, 1.003r and 1.000]; it runs on a joined client too (Nova's and Gen. Raven's ping, SQCGen's timers) [C]. A 0.01 s chain of 50 steps ran within one second of wall clock. `getSimTime()` shows six digits in all, so whole seconds only after 100,000 s (28 hours) [E, 1.004], and stands still while a function runs [R, 1.004 and 1.000] |
| `randomInt(min, max)` / `randomFloat(min, max)` | `randomFloat` needs both arguments (its usage text says one). Both are seeded from the clock when the game starts (the AI's shared generator at each vehicle made); no command sets a seed, so a scene with AI never plays the same twice [E, 1.004; not run] |
| `isGroupDestroyed(group [, more…])` | true when every listed object/group is dead; a wreck counts as destroyed, a group or list with one live vehicle does not [R, 1.003r and 1.000]. It works on structures: stock `CE2.cs` tests `isGroupDestroyed(myGetObjectId("MissionGroup/Metagens/Alpha"))` [S], and a structure destroyed by `damageObject()` reads True [R, retail 1.000]. A vehicle removed by `deleteObject()` reads `isObject` False and `isGroupDestroyed` False (`object not found` printed): test `isObject()` first [R, 1.000]. It stops at the first id that names nothing and returns `False`; later arguments are not looked at. With no argument it prints its usage and returns lowercase `"true"` [E, retail 1.000 and 1.004; not run] |
| `isSafe(team, centreObject, radius [, true])` | `True` when no living Herc, tank or turret hostile to `team` (a team name, not Neutral) is inside the box reaching `radius` metres each way from the object; flyers and drones never count, and any fourth argument leaves the turrets out [E, 1.004; not run]. Stock `CA4.cs` passes `true` once the base has no power [S]. The rest: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 5, `isSafe` |
| `Pick(objOrSet, …)` | a random vehicle or shape from the objects/sets given |
| `missionObjStatus()`, `forceToDebrief([reason])`, `missionEndConditionMet()` | `missionEndConditionMet()` ends a multiplayer map; it takes no argument and names no winner (every call in the corpus has none): the script says who won before it, as stock does: `fadeEvent( 0, out, 1.5, 1.0, 0, 0 );` in the winner's colour, `schedule( "missionEndConditionMet();", 1.6 );`, then `%txt = "Red team wins!";` and `messageBox(0, %txt);` (`WAR_Martian_Standoff.cs`, `checkForWin()`); `CTFstdLib.cs`'s `winEvent()` fades after 5 s and ends after 10 s, so the box is read [S] |
| `deleteVariables(pattern)` / `deleteFunctions(pattern)` | wildcards, e.g. `"$ScoreBoard::*"`. `deleteVariables("$my_st*")` cleared `$my_stNote` and `$my_stPlace` and left `$my_st` itself [R, retail 1.000]: to clear the bare name as well, name it too |

**Formatted text.** Briefing fields, `setGameInfo` text and chat text accept layout tags [S]:
`<f0>`…`<f6>` font (Dynamix's list in `esf.strings.cs`: 0 normal green, 1 pale yellow, 2 bright yellow, 3 bright green, 4 gray, 5 red, 6 italic [S]), `<jl>` `<jc>` `<jr>` justify, `<L#>` / `<R#>` margins, `<n>` new line,
`<b#,#:file.bmp>` bitmap, and `<tIDSOME_TAG>` to insert a tag's text [S]. `<S#>` is line spacing: the digit is
double the spacing wanted, so `<S2>` is single spaced, `<S3>` one and a half, `<S4>` double [S: Dynamix's note to
translators in the 1.004 `sim.strings.cs`, lines 1262-1276, which also gives `<L##>` and `<R##>` as margins counted in
spaces, `<Bx.bmp>` for a bitmap, and the advice to reset the margins before the `\n` that starts the new line; not seen
in a run].

- **The code letters are not case-sensitive**, though Dynamix's note calls the commands "CASE SENSITIVE" and writes
  `<F#>`, `<Jl>`, `<Jr>`, `<Jc>` [E, retail 1.000; R, 1.003r and 1.004]: `<f2>`, `<f0>`, `<jl>`, `<jr>`, `<jc>`
  change font and alignment in the Game Info panel and in chat as the upper case does. The stock scripts write both
  cases (`<Jl>` 305 times, `<jl>` 19; `<F#>` 170, `<f#>` 71; `<JC>` 38) [S].
- The parser [E, retail 1.000] also takes `<Y#>` (move the pen up # pixels, unclamped). It keeps the `<S#>` digit as a
  value with default 2 and minimum 1 (so `<S0>` acts as `<S1>`), which fits Dynamix's note. `<F#>` takes fonts 0-9, a
  number with no font loaded giving font 0; at most 8 bitmaps per text. `<<` gives a literal `<`; a `<` with no closing
  `>`, or a tag longer than 255 characters, drops the rest of the text. `<Y1>`, `<R1>` and `<B0,0:nosuch.bmp>` (no
  such file) print with the tag gone; `<S1>` draws only the top pixels of its line [R, retail 1.000].
- **`<V name>` and `<V$name>` are replaced by the value of that `$global` on the client that draws the text**, in the
  Game Info panel and in chat (only in controls that enable it [E]): a server's `setGameInfo()` and `say()` lines show
  the client's own value, never the server's (to the server the `$` inside the quotes is plain text), and an empty
  `[]` on a client that has not set it [R, 1.000 server, 1.003r client]. A `say()` line sent from `player::onAdd`
  reaches the joining player's wait-room chat [R, the same].
- **Chat lines go through the same parser on every receiving client** (`<F#>` prefix + the message) [E], so players
  can put tags in chat.
- **`<L#>`/`<R#>` margins wider than the line hang the client**: the word-wrap loop shortens the text past its start
  and writes zeros backwards through memory [E]. A server's `say(0, 0, ...)` with `<L999>` or `<R999>` at the head of
  the text hung the joined client, the server going on unharmed [R, retail 1.000 server and client]. A `<B…>` bitmap
  wider than the space left loops forever [E].
- **Servers filter `<` in chat and names.** With "Censor Chat Messages" on (`$pref::chatCensor = "True"`) a client's
  censor deletes the words of its `$censor::word` list from incoming chat, the server's `say()` text included [C; S,
  Pilot Guide; R, retail 1.000]. **A censor list needs `<l`**, as the one in Anticrash.zip has: with `<l` listed,
  `<L999>` and `<R999>` are drawn blanked (`%!999>...`) and the client goes on; one edition of the M.I.B. "Server Crash
  Immunity" `censor.cs` lists only `"<r"`, `"<y"`, `"<s"`, `"<b"`, and `<L999>` still hung the client [R, retail 1.000];
  the other edition has `"<l"` too [C]. Names are filtered when a player joins, as Rock's server admin package does from
  its `RocksPlayerOnAdd(%player)`: `RocksTagDetector(%player)` kicks a player whose `getName(%player)` holds a `<` that
  is not a font tag `<f1>` to `<f8>` [C].

### schedule() rules

`schedule` stores **text** and evaluates it later, outside the function that scheduled it:

- The text runs after the function that scheduled it has ended, so a `%local` named inside it is **empty** then, and one
  inside escaped quotes is the literal text `%local` [R, 1.003r]. Concatenate the value in:
  `schedule("deleteObject(" @ %wreck @ ");", 5);` (the M.I.B. tutorial's rule; about 9,400 corpus calls).
  Deleting a player's own wreck while the player is at the vehicle choice is safe.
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
  %playerId @ ", \"" @ %order @ "\"" @ ");"` (stock `missionStdLib.cs:1519`), and a `$global` array indexed by a local's value,
  `"setPosition($Shockwave[\"" @ %team @ "\"], ...);"` (`Harvest_StdLib.cs`, `%team` holding `Red Team`) [S; C]: the
  `%local`'s value is fixed when the text is made, the `$global` named bare is read when it runs.
- A global named inside is read when the text runs; concatenated, its value at the call is used [R, 1.003r].
  `schedule("order($lead, Attack, $target);", 10);` orders whoever `$target` is in 10 s.
- A repeating check is a function that schedules itself again; always give it a stop condition. It passes on every
  argument it was given: `distCheck()` of `cb3.cs` and `cd3.cs` leaves out its seventh, `%params`, so from the second
  check on its callback gets an empty value [S, read]. An argument that may be empty goes inside escaped quotes, since
  `f(1,)` is a syntax error. A check every few seconds sees a moving vehicle only where it is then (Dolf Kooz's
  `checkConvoyArrive()`, every 10 s, 200 m written in its comparison; his `$OVendPointRadius = 200;` is read by no
  line: "smaller disatnces may be missed" [C]; his loss check runs from `vehicle::onDestroyed()` instead); a trigger
  at the point reports the arrival itself. Pending text at a mission change, his note and the runs:
  [`references/schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md) of the `.cs` skill.
- A syntax error inside the text only shows up when the text runs [E].
- On a dedicated server a `schedule` made in `onMissionLoad()` of a later mission runs early by the server's uptime: the
  clock restarts at 0 at the load and then catches up with the uptime [R, 1.003r and 1.000; E]. Start a long timer from something after
  the load, such as a player's join (section 11; [`references/servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md) 4 of the `.cs` skill).
- Scheduled text runs only after the function that scheduled it has ended, even with 0 seconds; two texts due at the
  same moment run in the order they were scheduled [R, 1.003r; the order also on 1.000]. The scheduler ran 100,000 due
  texts in one second; 1,000,000 due at once held the game clock for 136 s [R, 1.003r].
- Hook the event itself; do not start a timer at start-up or poll in a loop to wait for something an event reports.
  Where no event reports it, polling is the last resort, with a stop condition: a game mode may have no cheaper way
  (stock `training2.cs` polls `$Client::InMapView` once a second) [S].

## 6. AI vehicles: the script side

This section is what a script must type for AI. **What the AI then does** (what each `Pilot` field and order makes it
do, Dynamix's default pilots with their values, vehicles with no pilot, what an AI can target, how many AI a server
holds, how to test AI) is in [`AI_PILOTS.md`](AI_PILOTS.md), which is also the skill [`starsiege-ai-pilots`](AI_PILOTS.md).

**An AI vehicle is moved by `order()` alone:** its pilot works the throttle and stops by itself, so a script posts it
no `IDACTION_SPEED` or `IDACTION_STOP` [S: the stock missions use `order()` alone] ([`AI_PILOTS.md`](AI_PILOTS.md), the rules to know
first).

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
pilot files `datPilot_hu.cs` and `datPilot_cy.cs` [S].

**Set all ten numbers.** A field left out of a block is filled with nothing: the AI uses whatever value its memory held
there (retail 1.000 and stock 1.004 set none of the ten when they reset the pilots) [E, retail 1.000 and 1.004; not
run]. A script reading the field back (`Sentry.orderFreq`) gets empty all the same, so the gap does not show from
script. `orderFreq` is the field most often left out: about one Pilot block in five of the corpus (496 of 2,696; 224
of the 1,278 different blocks; the 136 stock blocks all have it); two blocks named `Harabec` lack `activateDist` and
`deactivateBuff` [C].

**The numbers are read as written; nothing clamps them.** `skill`, `accuracy` and `aggressiveness` above 1.0 reach the
AI unchanged, and where it weighs one against 1 minus it, that side goes negative; `accuracy` exactly 1.0 switches the
aim jitter off, and above 1.0 the jitter comes back (2.0 aims like 0.0) [E, retail 1.000 and 1.004; the jitter
1.004; not run]. What each value then does: [`AI_PILOTS.md`](AI_PILOTS.md), section 1.

**A vehicle placed in the mission editor carries its pilot id in the `.mis`** [S; the saved id E]. No stock script
calls `setPilotId()` (stock 1.000 and 1.004) [S]. It is for vehicles a script makes or wants changed, and the community
uses it widely [C].

**A block may also stand inside a function; it is then made each time that function runs.** Rock's Turkey Shoot
(`RocksTurkeys.cs`) defines `Pilot Turkey` (id 33) and `Pilot Farmer` (34) in the function it runs at the start of
every mission, before it makes the vehicles that use them [C]. **A field's value may be a `$global`, read when the block
is made.** `WAR_AI_ShakeUp.cs` (starsparkle2 pack, "mods here by dolf kooz") makes its `Pilot Special` (id 33) again
inside the function that clones a player's vehicle, with `name = $assasinName;` after
`$assasinName = "Evil " @ getHUDName( %playerVeh );` [C].

**What a Pilot block is to a script** [R, 1.004, 1.000 and 1.003r]. Its bare name (the word after `Pilot`, `MyPilot`
below) is no object with an id: `isObject(MyPilot)` is False and `getObjectId(MyPilot)` empty. Yet the bare name
before a dot reaches the block's fields, to read and to write:

- `MyPilot.name`, `MyPilot.id`, `MyPilot.skill` read what the block holds (the case of the name does not matter;
  `%n.name` with `%n` holding the text `MyPilot` reads the same); a field the block did not set reads empty.
- **A written `name` renames, in the server's `getHUDName()`, every vehicle on that pilot at once**, whether written
  before or after `setPilotId()`, with no new `setPilotId()`. **A client's HUD keeps the name the block held when the
  client received the vehicle** (at the client's join, or when the vehicle was made after it); a rename in play changes
  no label already shown [R, retail 1.000 server and client]. **A client that joins later receives every vehicle at
  its join and shows each by the block's name at that moment:** a vehicle made while the block read "First" showed
  "Second", the name at the client's join [R, retail 1.000; not run: a second rename before a later join]. So to give
  vehicles different names on the clients, rename the block before making each vehicle, as community scripts do:
  `Elite1.name = getName(%scanner) @ "'s Clone"; setPilotId($herc1, 38);` (Gen. Raven, `AI_Generator.cs`; the same in
  Com. Sentinal's `SS_Millionaire.cs`) [C; R]. The names then differ only on clients already joined when each vehicle
  was made. Orogogus's tutorial (*Starsiege Scripting Tutorial: AIs*, 2000) describes the client's side: "Once
  setPilot() is run on an AI unit, however, the properties stick to it, and stay put even if the pilot profile is
  changed"; his Wingman script names each player's clone `"Mecha-" @ getHudName(%vehicleId)` [C]. The run puts the
  moment the name sticks at the client's receipt of the vehicle, not at `setPilotId()` [R, retail 1.000].
- **The fields are those of Dynamix's list** (the comment that opens `datPilot_hu.cs`): the twelve a multiplayer block
  sets, and the campaign's `callsign`, `headMedia`, `race`, `personality`, `soundVolName`, the voice lines `CR1` … `DC1`
  and the rest [S]. **Two more are the campaign's alone,** in Dynamix's words: `generic = true;` marks 'a "selectable"
  generic pilot', one of "the initial pilots"; `isGenericReservoir = true;` marks a replacement, which "cannot be
  explicitly added to the missions" and appears only when a squad mate dies [S; not run]. A multiplayer block needs
  neither. In the stock blocks each voice line holds a `.wav` file name in the volume `soundVolName` names (`CR1 =
  "sm_Jaguar_CR1.wav";`, `datpilot_hu.cs`) [S]. A campaign field holds text a script can use: Orogogus's wingman script
  (tJY forum, "Notes on AI profiles", 2000) sets `CR1 = "My honor is to obey";` in its `Pilot Spirit` block and reads it
  back as `%wingmanName.CR1`, where `%wingmanName` holds `getHudName(%wingman)`; the block's bare name and its `name`
  are the same word, `Spirit` [C].
- **A field not on the list cannot be added:** `MyPilot.mine = 5;` stores nothing, and reading it gives `False` with
  the console line `object: "MyPilot" does not have a field: "mine"` [R, 1.004, 1.000 and 1.003r; run with `name`,
  `id`, `skill`, not with a campaign field]. A float read back may show its rounding: 0.9 written reads `0.899998` on
  1.004 and 1.003r (`0.9` on 1.000).
- **The block exists from the moment its definition runs:** in a function, only after that function has run (before
  it, `MyPilot.name` gives `False` and `Could not locate object: MyPilot`). **It is gone at the next mission load
  unless it is made again:** in the next mission its fields read `False`, and a vehicle given its id keeps its own
  name.
- **Two blocks on one id: the first defined is the pilot.** A later block on the same id is made (its own fields
  read back by its bare name) but no vehicle takes it, whether `setPilotId()` ran before or after it was made; a name
  written on it shows nowhere. This is why a map's block on 16-24 does not name the pilot: stock `missionStdLib.cs`
  defines those ids first.

**`setPilotId(vehicleId, pilotId)` assigns a pilot.** It has no return value; the console prints that as `False` [E,
R], so do not test it. With a map `Pilot` block it sets the pilot, and `getHUDName` shows the block's `name` [R,
1.003r and 1.000]. **A vehicle given no `setPilotId()` flies pilot 0** [E, retail 1.000 and 1.004; not run]: every
vehicle starts with pilot id 0, `newObject()` leaves it, and at its spawn on the server it takes the first `Pilot`
block with that id, stock `missionStdLib.cs`'s `pilotAverageAggressive` ("the original default"), which every mission
loads before the map's script. This agrees with the runs: such Hercs fought [R, 1.003r and retail 1.000]. A vehicle
placed in the mission editor takes the pilot id saved in its `.mis` record (records too old to hold one read 0) [E,
retail 1.000 and 1.004; not run]. **`setPilotId()` with an id of 0 or 16 and up that names no block keeps the earlier
pilot** [E, retail 1.000 and 1.004; not run], so a script-made vehicle goes on flying pilot 0; this fits the runs,
where such an id left the HUD name as it was [R, 1.003r and 1.000; only `getHUDName` was read]. **A vehicle with no
pilot record drives and obeys orders but never looks for a target and never fires** [E, retail 1.000 and 1.004; not
run]. Read in the exe, it has none when it spawned with pilot "None" (-1) or with an id whose block was not loaded (an
editor vehicle, or any vehicle that spawned holding id 0 while no id-0 block was loaded), or on 1.004 when it was
given an id of 1-15 in multiplayer ("Which ids are whose", below); it stays so until a `setPilotId()` finds a block.
AI given id 28, whose block was in a file that was not loaded, never fired [R, a modified 1.004 build with an AI layer
of its own, not stock]; in stock code a script-made vehicle so given keeps pilot 0 [E, retail 1.000 and 1.004; not
run]; both can hold. Not traced: a vehicle kept over a mission change. What the AI then does: [`starsiege-ai-pilots`](AI_PILOTS.md),
section 3. Only a vehicle takes a pilot: given to a building, shape, turret or marker it changes nothing and does no
harm [R, 1.003r]. **Give a vehicle its pilot once:** each `setPilotId()` call leaves about 2.6 KB of server memory
behind until a restart [E, retail 1.000 and 1.004; R, an improved build with that code unchanged: 33,132 calls, 85.8
MB].

**On a player's own vehicle both commands act** [E, 1.004; the order R, 1.004]. `order()` with `Guard`, `Attack`,
`Formation` or `Retreat` drives a joined player's Herc while the order lasts, the AI never firing for it, and
`order(%v, Clear)` hands it back. `setPilotId()` gives the player's aim the pilot's accuracy jitter, and
`setPilotId(%v, -1)` does not undo it. What the order then makes the Herc do: [`AI_PILOTS.md`](AI_PILOTS.md), section 4.

Which ids are whose:

- **0 and 16-24: Dynamix's default pilots**, defined at the top of stock `missionStdLib.cs` ("the default pilots --
  very important!"), which every mission loads [S]: `setPilotId(v, 21);` works with no block in the map. They have no
  `name`. A map's own block on one of these ids is not used, as stock's blocks come first (above: two blocks on one
  id) [R, 1.004, 1.000 and 1.003r].
- **1 to 15: the campaign roster; a map does not use them.** These ids are looked up only in the campaign roster, never
  in the `Pilot` blocks [E, 1.004]. Multiplayer never fills the roster; the campaign screen, training, a loaded game or
  the console command `CampaignLoad(<campaign>, <playerName>)` do [E, 1.004]. On 1.004 and 1.003r such a vehicle gets
  no pilot and keeps its own name, with no crash [R, 1.004 and 1.003r; E, 1.004]. On retail 1.000 each such id ends
  the server (exit code 0xC0000005), whether or not the map defines a block on it or runs
  `exec("datpilot_hu.cs")` (that file's blocks are not the roster) [R, 1.000; E, retail 1.000]. What such a vehicle
  then does: [`starsiege-ai-pilots`](AI_PILOTS.md), section 3.
- **25 and up: free.** Blocks with these ids named the pilot on all three exes [R, 1.004, 1.003r and 1.000]. Use 28
  or more for a block of your own, as the M.I.B. tutorial ("ID numbers start at 28 and go from there") and the corpus
  do [C].

**What an AI's hits report:** each direct hit is one `vehicle::onAttacked` [R, 1.003r]. A blast calls it once for each
part it reaches [E, 1.004]. Energy weapons' hits count too; which kinds of damage do not call it: section 4, the
`onAttacked` row.
**A ram is reported with the rammer as the one attacked:** when an AI Herc runs into a player's standing Herc,
`onAttacked` names the AI as attacked and the player's vehicle as attacker [R, 1.003r].

**A pilot set in `onMissionLoad` takes effect at the first drop-in:** AI act only after the first player has dropped
in (section 11) [R, 1.003r and 1.000].

**`order(obj, keyword [, value…])`**: `obj` may be a vehicle, a group (every member gets it) or a path string.
Keywords are not case-sensitive [R, 1.003r and 1.000]. An unknown keyword prints `parseOrder: unknown order: X`, where
X is the object argument as given (a vehicle id, a path), not the keyword. An object given as a bare name prints
`parseOrder: unable to locate primary object NAME` [R, 1.003r and 1.000]. `order` has no return value (the console
prints `False`, for known and unknown orders alike) [R, 1.003r and 1.000]. `MakeLeader` calls `vehicle::onNewLeader`
before `order` returns, and moves the vehicle to the front of its group's `getNextObject()` walk, the others keeping
their order [R, 1.003r and 1.000]: a loop that walks the group and gives the order changes the walk under itself.

Keywords and the values they take: the exe's order parser [E] and the stock missions' use [S].

| Keyword | Value |
|---|---|
| `Clear`, `Retreat` | none |
| `Attack` | target id, or `Pick(...)`; `0` empties the AI's target at once, and does not end a fight by itself: what it then does (a guard goes home or takes the target again, an AI with no order takes one again) is in [`starsiege-ai-pilots`](AI_PILOTS.md), section 4 [R, 1.000 server, 1.003r client] |
| `Guard` | object, path/group string, or `x, y, z`, its z as for every position (`getTerrainHeight`, section 5); Gen. Raven's C&D maps: `%z = getTerrainHeight(%x,%y);` with x and y read from the player's nav marker [C] |
| `Formation` | formation name, from `newFormation(name, x,y,z, x,y,z, …)`; stock has `Delta`, `SingleFile`, `Pickup`, `Att0`…`Att8` [S]. A name that was never defined gives some other formation, by chance and with no message [E, 1.004; not run] |
| `Speed` | `low`, `medium`, `high`; anything else means `low` |
| `MakeLeader`, `HoldFire`, `HoldPosition`, `Cloak`, `ShutDown`, `ZigZag`, `UseActiveRadar` | bool |
| `Acknowledge` | bool; only plays the acknowledging radio message [E, 1.004]. Stock `missionStdLib.cs` gives it to squad mates by `orderSquadMate()` [S] |
| `Rotation` | a number or `true`: accepted, no `unknown order` line [R, 1.003r and 1.000]; it deals the formation slots of the whole group out again, as the leader's `Formation` does [E, 1.004]; no script of the corpus uses it |
| `Height` (flyers only) | min, max |
| `FlyThrough` (flyers only) | `true` or `false`; on, the flyer passes its marker and does not land ([`AI_PILOTS.md`](AI_PILOTS.md), section 4) [E, 1.004] |

**Order booleans accept only `true`, `on` or `set` as "on", in any case (`"true"` quoted too); any other value means
off, `1`, `yes` and a missing value included** [E; R, 1.003r, run with `HoldFire`]. Two exceptions, both for flyers:
`ShutDown` and `HoldPosition` do the same with `false` as with `true` ([`AI_PILOTS.md`](AI_PILOTS.md), section 4), and `FlyThrough` is
on for a word that begins with `t` or `1`, so `on` and `set` switch it off [E, 1.004; not run]: write `true`, as stock
does. Stock `WAR_Martian_Standoff.cs`
writes `order( "MissionGroup/redBase/t1", shutdown, True );` to take a turret off-line [S].

**`HoldPosition` with other orders** ([`AI_PILOTS.md`](AI_PILOTS.md), section 4). The order shown to release a held AI is `Attack` [R,
1.003r, 1.004 and 1.000]; not run: a `Guard` to a held one, beside which stock switches the hold off (`CA1.cs`). Yet
stock also gives `HoldPosition` true beside a `Guard` on a path to vehicles meant to drive it (`HA1.cs`, `HA2.cs`,
`HB4.CS`'s `CybridI`), and `HB4.CS` halts a convoy for 3 s with it [S]. The runs of a held vehicle had no path order,
so what the hold does to one is not known.

`orderSquadMate(...)` is the same command with squad radio chatter. `setHercOwner(slave, owner)` attaches escorts to
an owner. In the campaign the squadmates chosen on the campaign screen cloak when the player cloaks; whether an owned
vehicle does: [`AI_PILOTS.md`](AI_PILOTS.md) 4, `Cloak`. The stock formation pattern (three calls): section 7.1, Formations.

## 7. Stock library helpers [S]

Three libraries [S]: `missionStdLib.cs` is run by the game before every map's `.cs` (stock `stdlib.cs`'s `loadMission()`);
`multiplayerStdLib.cs` is run by the map (`exec("multiplayerStdLib.cs");`, as every stock multiplayer map does); the
game-type library is the map's `exec("DMstdLib.cs");` or `exec("CTFstdLib.cs");`. The rows below are
`multiplayerStdLib.cs`'s unless they name another. Dynamix documented this library in `STDLIBIN.DOC`, "Multiplayer
Standard Library" (Ryan R. Phay, 1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`) [S].

| Function | Use |
|---|---|
| `randomTransport(%obj, %x1, %y1, %x2, %y2)` | teleport to a random spot in the rectangle, with sound and fade: `setPosition()` 1 s later at `getTerrainHeight(%x, %y) + 60`. Its comment and `STDLIBIN.DOC` say 40 m; the code adds 60 [S]. The betas' form has seven arguments, with a z after each y: take the two z values out for 1.004, or the vehicle lands in the wrong place [S; read, not run] |
| `warp(%obj1, %obj2)` | move obj1 to obj2's position |
| `withinDistance(%obj1, %obj2, %distance)` | true/false |
| `blast(%exploder, %range, %damage [, %exclude])` | damages players' vehicles (vehicles only) within `%range` of an object, falling linearly to 0 at `%range`. It calls `resetLastHitBy()` before each `damageObject()`, so no attacker is credited: a vehicle nothing had hit is its own `%destroyer` (section 4) [S]. Not run: a kill by a blast |
| `bigExplosion(%obj)` | `blast(%obj, 200, 10000, 0)`: 10000 damage at `%obj`, falling to 0 at 200 m, no attacker credited (as `blast()`) [S] |
| `dropMeteor(%type, %rate, %count, ...)` | meteor showers. `%type`, in Dynamix's comment above it: `focalStart` (meteorites start from one point), `focalEnd` (they hit one point), `vertical` (they fall straight down inside the box), anything else (random start and end inside the two boxes). The code also takes `"focus"` (start and end at `%xHigh1, %yHigh1`; in no comment or document). The words are compared case-sensitively, so the comment's own examples `"verticle"` and `"focalend"` match none of them and take the random path (`Playin'_God.cs` calls it with `"verticle"`): write `"vertical"` and `"focalEnd"`. `%rate` is the seconds to the next meteorite (negative: 0 to that many seconds, at random); `%count` is how many fall. **A count of 0 or below never ends the shower**, and the library has no call to stop it: the code lowers `%count` every time (its test `if(count != -1)` names the bare word `count`, not `%count`), then schedules the next meteorite while `%count` is not 0. Stock `DM_Impact.cs` calls `dropMeteor("default", -40, -1, ...)`. **Each box is two corners, x1, y1, x2, y2**: the code takes the start point at random in the first box (arguments 4-7, `%xHigh1, %yHigh1, %xHigh2, %yHigh2`) and the landing point in the second (arguments 8-11, `%xLow1` ... `%yLow2`); the second box is the first when it is left out or all 0. `focalEnd` lands on arguments 8 and 9, as its comment line says. `focalStart` starts from arguments 8 and 9 and lands between (8, 9) and (10, 11), 0 when left out, while its comment line puts the landing box first: in the comment's order the shower lands between the start point and 0, 0 [S, read; not run]. The first meteorite falls at the call; with `"vertical"` each falls at a random point of the landing box. The next call is scheduled with `%type` as a bare word, which can come back in another case (section 1.1) and then match none of the words; `"default"` with the landing point given as both corners of the second box hits that point all the same [S, read; not run]. What falls is the game's own burning pod; the map's shape is put at the landing point when it lands, and is not drawn before [E, 1.004; not run]. Each is `dropPod()` of the shape `MissionGroup\meteorite` from z 1800 to the ground, then `blast()` of 120 m and 7000 at its landing, the distance / 400 s later; the map supplies that shape (stock `DM_Impact.mis` holds a StaticShape `MissionGroup/Meteorite`) [S]. A map can make it by script: `$meteorite=newObject("meteorite",staticshape,"xobstacle.dts");` then `addToSet("MissionGroup",$meteorite);` and `setShapeVisibility($meteorite,false);` (community `CTF_Red_Star.cs`) [C]. A dedicated server drops pending schedules at a mission change ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3) [S] |
| `timeDifference(%t1, %t2)` | "1 minute, 32 seconds" text |
| `getFullPath(%object)` | `MissionGroup\...\name` |
| `saveMission("multiplayer\\<map>.mis")` | writes `MissionGroup` as it stands into that `.mis` [S, C; not run]: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5 |
| `antiTeamKill(%offender)` | stock team-kill penalty |
| team-hit penalty (`vehicle::onAttacked` in `multiplayerStdLib.cs`) | off by default; **turn it on with `$enableTeamHittingPenalty = true;`** (team play only). Each hit on a team-mate adds `$teamHitPenalty` (7) offence points, at most once per `$probeFrequency` (1.5 s); the points fall by 1 every `$probeFrequency` (`countdownOffenses()`). At `$allowableOffenses` (10) the library calls the engine's `violate(%attacker)` (its comment: the Herc shut down, reactor, shields and ammo drained, probation for a time) and tells the player [S]. The library's comment, and its line `$teamHittingPenalty = False;`, name another switch, `$teamHittingPenalty`, which the stock library never reads; the community's `BoPstdlib.cs` reads it for its own maps, and on the stock chain the maps that set it (`Tower_of_Doom.cs`, `SS_MADNESS.cs`) get no penalty [S, C]. A map that defines its own `vehicle::onAttacked` loses the penalty unless it copies it [S] |
| `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj, %healRate, %ammoRate, %reset, %shutdown)`, `Zen::onLeave(%trigger, %obj)` | heal, ammo and Zen pads: "Heal, ammo and Zen pads", below the table [S] |
| `desertSounds()`, `iceSounds()`, `marsSounds()`, `moonSounds()`, `mercurySounds()`, `venusSounds()`, `europaSounds()`, `titanSounds()`, `plutoSounds()`, `temperateSounds()`, `windSounds()`, `stormSounds()` | ambient sound sets (`missionStdLib.cs`) |
| `alarmSoundsOn(%object, %sound)`, `alarmSoundsOff(%object)` | a looping alarm at an object (`missionStdLib.cs`). Give both the object's **id** (`HA2.cs`: `getObjectId( "MissionGroup/impBase/hq" )`): the sound plays on the id's channel, and the stop flushes the channel it is handed, so with a path (`HB4.CS`) it should not stop the alarm [S, read; not run] |
| `checkDistance(%obj1, %obj2, %distance, %callback, %time)` | polling helper (`missionStdLib.cs`): **calls `%callback()` at every check while the two are within `%distance`, and never stops by itself**. `%time` is not used: `checkDistance()` and `checkBoundary()` check every 5 s whatever is passed (the campaign missions' own `checkDistance()` does use it) [S]. Each further `checkDistance()` with the same callback adds its own calls; `checkBoundary(enter, …)` calls back the same way [R, 1.004 and 1.000]. So a callback that should act once tests a flag of its own |
| `missionLog(...)` | logging (`missionStdLib.cs`); `dbecho(level, ...)` is an engine command (section 10) |
| `getPlayerScore(%p)`, `getTeamScore(%t)`, `initScoreBoard()`, `setRules()` | defined by the game-type library; the scoreboard reads `$ScoreBoard::PlayerColumnHeaderN` / `$ScoreBoard::PlayerColumnFunctionN`. How a column works and the board's limits: [`BASICS.md`](BASICS.md), "Scoreboard"; what each game type puts in the columns: the `.cs` skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 9 |
| `initGlobalVars()` (`CTFstdLib.cs`) | **a CTF map's own `onMissionStart()` or `onMissionLoad()` calls it**, as all six stock CTF maps do. `winEvent()` leaves `$scoringFreeze` true, and only this call sets it back and clears the flag counts: without it nothing scores on the map after one won by flags [S, read; not run] |

**Heal, ammo and Zen pads** [S]. **A trigger given the script class `ZenHeal`, `ZenAmmo` or `ZenAll` is a pad**: the
library's `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj, %healRate,
%ammoRate, %reset, %shutdown)` and `Zen::onLeave(%trigger, %obj)` do the rest. Twelve more pads come with a power
generator: `<Color>Heal`, `<Color>Ammo`, `<Color>Zen` for `Yellow`, `Blue`, `Red`, `Purple`
(`YellowHeal::trigger::onEnter` ... `PurpleZen::structure::onDestroyed`). Give the trigger that script class, and give a
structure (the generator) the same class. When the generator is destroyed, `bigExplosion()` damages every player's
vehicle within 200 m of it, and that colour's rates are divided: `$<color>HealRate` (200) by `$damagedHealDenominator`
(2), `$<color>AmmoRate` (25) by `$damagedAmmoDenominator` (5), `$<color>ZenHealRate` (1000) and `$<color>ZenAmmoRate`
(40) by the same two. Ammo pads wait `$padWaitTime` (40), Zen pads `$zenWaitTime` (70); who is served meanwhile: the
skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 5, "The Zen, heal and ammo pads".

- Of the twelve coloured pads only `YellowAmmo` has a `::trigger::onLeave`, so `Zen::onLeave` never runs for the other
  eleven [S].
- **A script that overrides `player::onRemove` keeps the library's pad code:** the library's `player::onRemove(%this)`
  clears the leaving player's pad (`%vehicle.pad.special`), under the comment `// player::onRemove must be run for
  triggers to handle "special" correctly`, `// any script that overrides this function should specifically include
  this code` [S].
- Dynamix's set-up, in `STDLIBIN.DOC`: the pad shape from the stock levels (heal: a red cross; ammo: a bullseye; Zen:
  the Starsiege bitmap), a trigger at the same place, 40 40 40, collisions with projectiles off, contact rate 1 (Zen),
  0.25 (Heal), 2 (Ammo); generators named `<Color>ZenGenerator` and so on, short name `IDMULT_ZEN_POWER`,
  `IDMULT_HEAL_POWER` or `IDMULT_AMMO_POWER`, sustainable damage 25,000 [S]. One script class serves one trigger in a
  level: in the code each colour's rate is one `$global`, shared by every trigger of that class. The colour is not a
  team's: any player can use any pad [S].
- **An object has one script class**, so a generator given another class for a game mode's own handlers is no longer
  linked to its pad: Overrun's base generators, given class `target`, lost the stock rate cut (`OVStdLib.cs` 3.5's
  `target::structure::onDestroyed` divides no rate; Orogogus, tJY forum, 2000) [S, C].

### 7.1 Campaign and cinematic idioms [S]

- **Nav markers.** `setNavMarker(marker, true|false)` switches a marker on or off; `setNavMarker(marker, true, -1)`
  also selects it as the player's current nav point, as the player's N key does. The mission library wraps these as
  `enableNavMarker(%marker)`, `disableNavMarker(%marker)` and `selectNavMarker(%marker)` (`setNavMarker(%marker, True,
  -1);`); `getNavMarkerStatus(marker)` reads the state [S]. **The HUD draws a label only for the selected marker**: a
  marker the `.mis` has on reads `true` from `getNavMarkerStatus()` before any call, yet shows no label until it is
  selected, by `setNavMarker(marker, true, -1)` or the N key [R, 1.003r; multiplayer: retail 1.000 server, 1.003r
  client]. In multiplayer `setNavMarker(marker, true, %vehicle)` does not select it [R, same]. **So a mission sets
  every marker's state at its start**, as the stock missions do: `training_fns.cs`'s `disableAllNavPoints()` in
  `onSPClientInit()`, the `initNavPoints()` of `HB3.cs` (`setNavMarker($navBravo, false);` and the rest) and `CC1.cs`,
  `ca3.cs`'s `initPlayer()`; `CB1.cs` calls `enableNavMarker()` then `selectNavMarker()` [S].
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
  the next `focusCamera`. The guide for beginners, with four outlines to copy: [`CINEMATICS.md`](CINEMATICS.md). All the rules (camera
  paths, fades, a worked scene inside a mission): the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 2, "Cinematics". In short, from
  the twelve stock scenes, their `.mis` and Dynamix's recordings of them [S]:
  - points count from 1, `waypoint1` runs as the path starts, and the script uses the name of the path's rep;
  - seconds to a point: each leg's length divided by the speed (m/s) of the point it starts at, and about 0.65 s once;
  - the path is a closed curve, so the camera is changed before the last point; the speed 0.000001 holds it still;
  - no two points on one spot [E, 1.004; not run], and none that looks exactly south (heading 180: use 179.7) [R, a
    newer build made from 1.004; E, 1.004];
  - `focusCamera()` and `setWidescreen()` act on the machine that calls them, so not on a dedicated server's players [E,
    1.004];
  - 40 of the 52 changes of path are hidden by a fade, with the change 0.1 or 0.5 s after the fade has ended; 12 are hard
    cuts (`cin_HB3.cs` cuts six times in a row);
  - a scene inside a mission starts from `onSPClientInit()` or an event, not from `onCinematicStart()`, which runs again
    when the map view closes [R, 1.003r]. The way back to the cockpit: `CA4.cs` and `ca0.cs`. `HE1.cs` changes the view
    before its fade has ended.
- **The cameras that need no path** (`setFlybyCamera`, `setTowerCamera`, `setOrbitCamera`, `setDominantCamera`,
  `setCombatCamera`, `setPlayerCamera`) are described by Dave Scott of Dynamix in a mail posted in the
  Sierra forum on 12 January 2000: they are called on the server only, first bring the object they look at to every
  client, and so may take "up to about a third of a second to take effect on the client(s)" [S]. The forms and default
  numbers: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 10, "The cameras".
- **What the campaign shows** is a recording in the campaign's own folder: `cinematicRec` of the `Campaign` block when a
  campaign starts [S; R, 1.003r], `endCinematicRec` of `MissionBriefInfo` after the mission's debriefing [S; E, retail
  1.000], and `preDebriefRec` before it, when all objectives are completed [E, retail 1.000; not run]; the last has one
  stock use, `HB3.cs` line 57: `preDebriefRec = "cinHB3.rec";` [S]. Nine missions also name a film in `endCinematicSmk`
  (`ha6.cs`: `"cin_HB.smk"`); those films are on Dynamix's test discs of November 1998 to January 1999 and not on the
  retail discs [S].
- **The fly-by camera in multiplayer.** On a dedicated server `setFlybyCamera(%v, -15, 0, 15)` moves a joined
  client's view to an outside camera close on `%v`, with no HUD; `%v` may be the client's own vehicle or another (a
  held AI Herc, as Dolf Kooz's `assasination.cs` does). `setPlayerCamera()` puts the view back in the cockpit. Neither
  has a return value (the console prints `False`) [R, retail 1.000 server, 1.003r client, one client joined]. The
  M.I.B. RACE maps use it as their winner camera [C]. With several players everybody's view moves, players wrote
  (Deathrow [M.I.B.], January 2000; Dolf Kooz) [C]; no known form names one player. Not run: two clients joined; driving
  during the fly-by.
- **Campaign inventory.** A mission's `win()` calls the library's `updatePlanetInventory(key)`, the key a bare word, the
  mission's name (`updatePlanetInventory(ha1);`). The function is one `if(%key == ...)` block per stock mission, so a
  key with no block of its own grants nothing. Each block grants rewards with `inventoryVehicleAdjust(planet, vehicleId,
  n)`, `inventoryWeaponAdjust(-1, weaponId, n)` and `inventoryComponentAdjust(planet, componentId, n)` (as the planet
  `-1` means the player's own stash, as the amount an infinite supply; in the `...Set` forms of the planets' start-up
  files -1 as the id means all, and vehicles and pilots need a planet's name: they cannot go into the stash [S,
  Dynamix's comments; not run]). A campaign of your own makes the `...Adjust()` calls in the mission itself, as
  Post-Prometheus does in a `doInventory()` called at the win (`ab1.cs`) [C]. These work only with a saved game loaded.
  `inventoryList(planet, id);` (`-1` again the stash) prints the component, weapon, vehicle and pilot entries of that
  number [R, a 1.004-based improved build, not stock]; with no saved game it prints `inventoryList: no save game loaded`
  [R, retail 1.000].
- **`$mission::` variables go on to the next mission and into the save; a plain `$global` goes on to the next mission
  but not into the save** [E, retail 1.000; R, retail 1.000 and 1.003r]. At the debrief's accept the engine keeps
  every `$mission::*` variable. When the single-player main screen comes up, just before the next mission's script
  runs, it runs `deleteVariables("$mission::*");` and sets the kept ones again [E, retail 1.000]. So a value set up to
  the debrief reaches the next mission and the save, also with `scrambleNextMission` set and in a mission that names
  itself as next [R, retail 1.000]. No console command reaches the kept list [E]. Stock `cb3.cs` counts in one:
  `$mission::suppliesDestroyed = 0;` at the start, `$mission::suppliesDestroyed++;` in
  `convoy::vehicle::onDestroyed()` [S].
  - **A save made inside a mission holds the `$mission::` values as they stood when that mission began**, not what the
    mission has set since; loading it starts that mission again. A save made before the debrief holds the previous
    debrief's values [R, 1.003r; E]. The console command `gameSave("name")` makes such a save (no script of the corpus
    calls it); the name has no folder in it [E, 1.004].
  - The player id stays the same from one mission to the next (2049), but a dot-operator variable on it
    (`$playerNum.x`) is empty in the next mission [R, retail 1.000].
- **The next mission is the `nextMission` of the live `MissionBriefInfo` block at the debrief's accept**, so a mission
  can change it while it runs: `missionData.nextMission = "gcc";` (the block named `missionData`) sent the campaign to
  gcc, not to the block's own value [E, retail 1.000; R, retail 1.000]. A block that names its own mission as next
  loads it again [R, retail 1.000]. At the accept the engine copies `nextMission` into the campaign's `curMission`,
  with `scrambleNextMission`, `endCinematicRec`/`endCinematicSmk` and `dateOnMissionEnd` beside it; the main screen
  then prints `loading mission: <name>` and runs `exec($temp);` with that name [E, retail 1.000].
  `scrambleNextMission` set sends the Omniweb screen's continue to the scramble screen instead of the main one [E].
  - **The `Campaign` block has no `nextMission` field.** Its fields are `name`, `usePlanetInv`, `scanX`,
    `encyclopedia`, `curMission`, `curDate`, `techLevel`, `playerTeam`, `playerRace`, `cinematicRec`, `cinematicSmk`,
    `campaignEndSmk` [E, retail 1.000]. Writing `campaignInfo.nextMission` prints `object: "campaignInfo" does not have
    a field: "nextMission"` and changes nothing [R, retail 1.000]. So stock `stdlib.cs`'s `loadSinglePlayMission()`
    (`campaignInfo.nextMission = %mission;`) writes a field the engine never reads, and the console command
    `loadSinglePlayMission` is registered but does nothing on retail 1.000 (returns `"true"`) [E, retail 1.000].
  - **The files `scanX` and `encyclopedia` name are the `.ddb` files,** which `scanX.cs` and `encyclopedia.cs` write when
    they are run; the game reads only the `.ddb` [E, 1.004]. The rules (one write of each kind in a session, which dates
    show, one entry at or before the starting `curDate`, the old news after an empty `campaignEndSmk`): the skill's
    [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.
  - A brief block's fields may take `$globals` the previous mission set (`title = $my_gcTitle;`), and
    `missionObjective1.shortTxt` written in `onSPClientInit()` shows in the debriefing [R, retail 1.000].
- **A campaign of one's own** is listed in NEW GAME's CAMPAIGN list by its folder's name (`MyGC`), not the block's
  `name = "My GC"`; START is greyed until BRIEFING has been opened [R, retail 1.000]. The sim clock
  (`getSimTime()`) runs on from one mission of a campaign to the next [R, retail 1.000].
- **`campaign.cs`** [E, retail 1.000]: starting a campaign execs `campaign\<name>\campaign.cs` (training:
  `training\campaign.cs`), which must define exactly one `Campaign` object, or the game prints "multiple Campaign
  defin..." or "missing Campaign defini...". The console command `CampaignLoad(campaign, playerName)` takes the
  campaign's folder name (`"Human"`); given a path it loads nothing and prints nothing [R, a 1.004-based improved
  build, not stock].
- **Speaker helper.** Missions define `actorTalks(%id, %tag, %wav)` as
  `say(0, %id, *(%tag), %wav);` and call `killChannel(%id)` when that actor dies.

## 8. Patterns

**Respawning AI** (on a DM or TDM map: the handler is a copy of `DMstdLib.cs`'s, the last definition on the chain,
with the respawn added). **The first order is given in `onMissionStart()` itself, with no `schedule()`**, as stock
`WAR_Martian_Standoff.cs` does (`order( $yellowHerc1, guard, $yellowHerc1Path );`) [S] and many community scripts [C].
Community maps that make AI at their start make them there too; no map file of the corpus does in `onMissionLoad()`
[C]. For a vehicle or nav marker made in the same tick: section 5, the `newObject` row.

```
function onMissionStart()
{
   $guard = getObjectId("MissionGroup\\AI\\guard1");
   $guardPath = "MissionGroup/AI/guardPath";
   order($guard, Guard, $guardPath);
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // copied from DMstdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if (%message != "")
      say(0, 0, %message);
   if ($server::TeamPlay == true)
   {
      if ((getTeam(%destroyed) == getTeam(%destroyer)) && (%destroyed != %destroyer))
         antiTeamKill(%destroyer);
   }

   // added: the guard comes back
   if (%destroyed == $guard)
   {
      $guard = cloneVehicle(%destroyed);
      setTeam($guard, getTeam(%destroyed));
      addToSet("MissionGroup", $guard);   // stock WAR: a mission change then removes it, on every exe
      redrop($guard);
      schedule("order($guard, Guard, $guardPath);", 2);
      schedule("deleteObject(" @ %destroyed @ ");", 5);
   }
}
```

The wreck's delay is the script's choice: 5 s in most community scripts, 1 s in Rock's `RocksTurkeys.cs`
(`RocksTurkeyDown()`), `$respawnDealNoHq + 10` s in stock `WAR_Martian_Standoff.cs` (`trevorsCloneVehicle()`) [S, C].
`cloneVehicle` needs the game's `Temp` folder (section 5). The clone is a script-made vehicle: unless it is in
MissionGroup or deleted it survives every mission change (section 11) [R, 1.003r and 1.000].

**The stock respawn gives the clone no pilot id:** `WAR_Martian_Standoff.cs` calls no `setPilotId()` [S]. Not known:
whether a clone keeps the original's pilot. A script that wants a pilot on the clone sets one after cloning, as Rock's
`RocksKlones.cs` does (`setPilotID(%clone, $RocksClone[%level]);`) [C].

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

**Per-player state and a self-rescheduling timer** (on a DM or TDM map, where `DMstdLib.cs` defines the last
`player::onAdd`; a CTF map copies `CTFstdLib.cs`'s, which says only `*IDMULT_CTF_WELCOME`):

```
function player::onAdd(%player)
{
   // copied from DMstdLib.cs
   player::onAddLog(%player);
   if ($server::TeamPlay == true)
      say(%player, 0, *IDMULT_TDM_WELCOME);
   else
      say(%player, 0, *IDMULT_DM_WELCOME);

   // added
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

**When the timer stops:** it stops itself at `$countdown <= 0`. **A mission change drops pending schedules on a
dedicated server only** (stock `stdlib.cs`'s `loadMission()` calls `flushConsoleScheduler()` when `$CmdLineServer` is
set); on a hosted game the scheduled text runs on in the next mission [S; R, retail 1.000]
([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3).
A timer that must stop at the mission's end can test a flag that `onMissionEnd()` clears: a proposal, in no stock
script.

**An AI wingman for each player** [C] (Orogogus, tJY forum "Notes on AI profiles", 2000): `vehicle::onAdd` (players
only) schedules `cloneVehicle` of the player's vehicle, `setPilotId`, `redrop`, `setHercOwner(%herc, %vehicleId)` and
`order(%herc, guard, %vehicleId)`. The pair is linked by `%vehicleId.wingman` and `%herc.leader`. The player orders
the wingman through server functions reached by the player's own key binds
(`bindCommand(keyboard0, break, control, "a", TO, "remoteEval(2048, AttackOrder);", None);`):
`remoteAttackOrder(%playerId)` (`order(%wingman, Attack, getCurrentTargetID(%vehicle))`), `remoteGuardOrder`, and
toggles of `HoldFire`, `HoldPosition`, `cloak`. The pilot answers with the text in its block's `CR1` field (section 6).
The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 11.

**A new target for every AI whose target was destroyed** [S, C]. With its target gone an AI resumes its standing
order (a `Guard`) or, with none, waits ([`starsiege-ai-pilots`](AI_PILOTS.md), section 4); so a script gives the next `Attack` from
`vehicle::onMessage()`. Dolf Kooz's MP Campaigns maps (`Boot Camp.cs` and 59 more) return there for a player's vehicle
(`playerManager::vehicleIdToPlayerNum(%this) != 0`), then `%target = pickPlayer (); order (%this, attack, %target);`.
His `pickPlayer()` tries up to 100 random player numbers for a vehicle that is not `""` and not
`isGroupDestroyed()`, and returns 0 when there is none [C]. He does not test `%message`; Orogogus's `Overrun.cs`,
`OVStdLib.cs` and stock `CC3.cs` test `"TargetDestroyed"` [S, C]. `order(x, attack, 0)` does not stop an AI (section
6, the `Attack` row), though scripts give it on purpose (Gen. Raven's C&D turret groups, Dynamix's Nov 1998 beta
`HA4.cs`) [C]. What a handler orders when no player is alive depends on the game mode. Both functions whole: the
skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 12.

**A vehicle that does not die** [S, C]: no command of the command list makes a vehicle invincible (the mission
editor's "Indestructible:" box is a static shape's, `IDITG_SSP_INDESTRUCTIBLE`). **The scripts heal it in
`vehicle::onAttacked()`, which runs for each hit**, energy weapons' too. The heal does not cover the few kinds of
damage that do not call it (section 4, the `onAttacked` row) [E, 1.004]. **The heal comes before the hit's damage:**
the handler reads the vehicle as before the hit, and the destroying hit calls it first, then `vehicle::onDestroyed()`,
in one tick; so a vehicle healed at every hit lives on [R, retail 1.000 dedicated server, 1.003r client]. Stock
`HE3.cs`: `if( %this == getObjectId( $caanon ) ) { healObject( getObjectId( $caanon ), 5000 ); }` ("Caanon is
indestructible in this mission"). Gen. Raven [M.I.B.]'s C&D maps give 10 s of spawn protection: `vehicle::onadd()`
sets `%player.invincible = true;` and schedules its reset, and `vehicle::onattacked()` does
`healObject(%attacked,99999);` while it is set ("Total invincibility instead of 4 heals per second", his
`C&D Revision.txt`). The `RACE_` maps heal every hit before the start. D.I Juice's duel script (`DUELS_2.cs`) does it
the other way: a player who hits anyone but the one he paired with by scanning is destroyed
(`healObject(%attacker,-50000);`) [C]. Such a handler replaces `multiplayerStdLib.cs`'s team-hitting penalty unless it
is copied from the chain. The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 13.

**Acting at a path's end** [S, C]: **a `Guard` order on a group of path markers is patrolled in a loop**, back to the
first marker after the last (the M.I.B. tutorial, chapter 8), **and no event marks the end.**
`vehicle::onArrived(%who, %where)` runs at each marker, so the scripts compare `%where` with the last marker's id and
the vehicle with the AI's, then give a new order: stock `HA3.cs`, `if( %who == getObjectId( $olympian ) && %where == getObjectId(
"MissionGroup/olympianPath/endMmarker" ) ) { order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" ); order(
$olympian, HoldPosition, True ); }`; `CB4.cs` (`escapeMarker`); the community's `DefendSaThauri.cs` (`$guardlast`, then
a `Guard` on that marker alone), `rescue.cs`, `santagoad.cs`, `ab4.cs`. The other way, one marker ordered at a time, the
next given at each arrival (stock `CC3.cs`, the community's `cin_gl0.cs`). A `vehicle::` callback runs for every vehicle, a player's
too: stock `HA5.cs` tests the player's own vehicle in the handler (`%who == $playerId`), so a handler meant for one AI
names it. The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 14.

**A place behind or ahead of the player** [S, read]: stock `calcAndDrop()` (seven missions) reads the player's heading,
`getPosition($playerId, r)`, and by the quarter it lies in goes a fixed way along x or y, with a random offset to the
side: 1000 m behind him in `CC2.cs` and `CA4.cs`, ahead of him in `CC1.cs` (3500 m), `HE1.cs` (500 m), `CE2.cs` and
`HB4.CS` (7500 m). It needs the script's own `$PI`, which `HC2.cs` never sets. `dropNearPlayer()` (`ca3.cs`, `cd3.cs`)
looks alike but reads the heading of the vehicle it places, so the side it lands on has nothing to do with where the
player looks: a slip.

**A squad of AI** [S, C]: **`MakeLeader` goes to the leader; `Formation`, `HoldFire` and `Speed` to the group; every
move or attack order to the leader alone.** Dynamix's campaign keeps a squad as a `.mis` group with its leader in a
dot-operator variable on it (`$patrol1.lead`, stock `HC2.cs`): `order($patrol1.lead, MakeLeader, true);`, and
`order($patrol1.lead, Attack, pick(playerSquad) );` from `cybrid::vehicle::onAttacked()` [S]. **The stock missions
name a new leader themselves.** `vehicle::onNewLeader(%this)` takes `getGroup(%this)`, keeps `%group.lead = %this;`,
gives the formation again and orders the new leader (`HC2.cs`, `CC1.cs`, `HB3.cs`), returning while `$missionStart`
is not set; `CC3.cs` instead picks the next leader in `vehicle::onDestroyed()` ("// designate a new leader if the
original one is destroyed") [S]. The community writes the same: Com. Sentinal's `Defend_Alexandria.cs`, Louie
McCrady's `TDM_TO_YOUR_KNEES.cs`, Mercs Inc.'s `MI_SandD_StdLib.cs` (squads made by script: a `SimGroup` in
`MissionCleanup`, the first Herc made leader, `formation, delta` on the group's id; a player's drones also in slots,
`%player.MIDrone[%j]`) [C]. `TDM_TO_YOUR_KNEES.cs` also gives a group path to `setPilotId()`
(`setPilotId("MissionGroup",28);`, "// Make all pilots Reapers"), as do three other maps, none stock [C]. Stock
(`training4.cs` `BadAssHerc1::vehicle::onTargeted`) and Rock (`RocksTurkeys.cs`, `RocksTurkeyOnTargeted()`) re-order
an AI from `vehicle::onTargeted` by who targets whom [S, C]. Not known: whether the engine names a new leader when the
leader is destroyed, whether a group path to `setPilotId()` reaches each member. The members do not take the
leader's target, each picks its own [E, 1.004; not run]. The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 15.

**How server mods edited the stock libraries** [C] (edited copies of `DMstdLib.cs`, `CTFstdLib.cs` and `console.cs`
compared with stock): **a mod ships its edited library as a loose copy, which replaces the stock one**; most change
one function or add one line. **A mod can end the library with an `exec` of its own file, so that its definitions
win** (spoonherc, atrscoring, ssvote; Rock's Server Admin Package adds only `exec("RocksStuff\\RocksDMlib.cs");` at the
bottom of `DMstdLib.cs`). Mods start from `console.cs`: a launch switch on `$cargv1`, or a volume of their own
mounted with `newObject(name, SimVolume, "file.vol")`; a volume named `Missions.vol` needs neither (section 2.0). Each form
with its mods and code: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 5, "How server mods edited the stock libraries"; how Rock's server restarted itself: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md),
section 7.

**A library sets its `$globals` back at its top level**, which runs at every load, since the map `exec`s it again:
`DMstdLib.cs` does so (`$killPoints = 3;`) [S]. Its own `onMissionLoad()` or `onMissionStart()` is lost when the map
defines one. A count kept on the player ID, which stays from map to map, is set back at the top level too, by a loop
over the joined players (Orogogus's `SSVote.cs` [C, read; not run]): the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 5.

### 8.1 Menus and files: the resource index

**The game can only read a file that is in its resource index** [E, 1.004]. The index is rebuilt at start-up, when
the main menu's Multiplayer button is pressed, or by typing `appendSearchPath();` in the console [E, 1.004]. `exec`
asks the index, with no fallback to the disk [E], and prints `exec: invalid script file <name>.` when the file is not
in it; the mission's `.mis` then fails with `loadObject: Error reading file`, and entering that empty world can freeze
the game [R, 1.004].

- **After adding or changing a map file, back out to the main menu and press Multiplayer again** (or type
  `appendSearchPath();`), then pick the map [R, 1.004]. The **Create Game** screen (Multiplayer → Create Game) lists
  the `Multiplayer` folder each time it is entered, so a new map appears in its Mission list after backing out of
  Create Game and entering it again; the game reads it only once the index has it.
- **The same holds for a file a script writes during a run:** after `fileWrite` made it, `isFile` was `True` yet `exec`
  printed `exec: invalid script file`. After `appendSearchPath()` it loaded on 1.003r [R, 1.003r]. On retail 1.000
  `appendSearchPath()` returns `False` and the file stays unfound [R, 1.000]: the command came with the 1.003 patch
  [E]. A file shipped with the map is found (8.2).
- **The same holds for `exec` typed into a running dedicated server's console:** a file copied into the game folder
  after start-up printed `exec: invalid script file roofdrop.cs.` [R, a 1.004-based improved build, not stock;
  dedicated server]. A dedicated server has no main menu: type `appendSearchPath();` first, or restart it (not run on
  a dedicated server). Statements typed one line at a time work, and a `$global` set on one line is read on the next
  (`$v = ...;`, then `setPosition($v, x, y, z);`) [R, the same build].
- `appendSearchPath()` re-applies `$consoleWorld::appendedSearchPath`; setting `$consoleWorld::defaultSearchPath`
  rebuilds the index too [E]. The mission editor calls `appendSearchPath()` after writing new files for the same reason.
- **A campaign mission on a dedicated server:** the stock search path has no campaign folder (`repath.cs`) [S], so set
  `$consoleWorld::appendedSearchPath` to it and call `appendSearchPath();` first [R, a 1.004-based improved build, not
  stock]. The value's form, the folder from the game folder (`"campaign\\Human"`), follows Starsiege Nova's scripts
  [C].
- **`isFile(name)` returns `True` or `False`, takes the path from the game folder and does not search** (`\\` or `/`,
  any letter case): `isFile("Olympian.fvh")` is `False` for a file only in `Vehicles\`, which `loadObject()` finds by
  that bare name [R, 1.003r and 1.000].
- **Picking a map in the Mission list runs that map's `.cs` at once, before any server exists** [R, 1.004, from
  `console.log`]. The game first clears the previous choice with `deleteVariables("$server::*")` and empty
  `setDefaultMissionOptions` / `setDefaultMissionItems`, and after the map's `.cs` it calls those two functions [R,
  1.004]. Before the map's `.cs` runs it also sets `$server::AllowDeathmatch` and `$server::AllowTeamPlay` true. Only
  this screen calls `setDefaultMissionOptions()`, so on a dedicated server the server file's `$server::` values count.
  In this screen only `$server::disableTeam<Colour> = true;` keeps a team out, since picking a game type ticks all four
  team boxes again (section 2.1, the team switches) [E, retail 1.000 and 1.004]. Other globals and functions from a
  previously picked map stay defined.

### 8.2 Files a script writes (`export`, `fileWrite`)

**A script's state file is shipped with its starting values:** `exec()` finds a file that was there at start-up, also
after an `export()` into it in the same run [R, 1.000], while a file first made during the run needs the index rebuilt
(8.1). Orogogus's Mercenaries, Inc. ships `MercsIncPlayerList.cs` so, and reads it back with `exec()` at each load of
its lobby map [C].

- **The round trip works** in Mercenaries, Inc.'s form [R, retail 1.000]: `export("$my_stPlace",
  "multiplayer\\my_state.cs", overwrite);`, then one `fileWrite(file, append, "$my_st = " @ $my_st @ ";")` per value,
  the file shipped holding `$my_st = 1;`. `exec("my_state.cs")` then reads the new text in the same run, at the next
  mission and after a restart. The path written with `multiplayer\\` and the bare name given to `exec()` are one file,
  in `multiplayer\`. The lines end in CR LF.
- **The two ways to add a value differ only in the quoting:** `export("$exactName", file, true)` adds the line with
  the value quoted for you (stock `stdlib.cs`'s second call is the form); `fileWrite(file, append, ...)` writes the
  text as given, so a text value needs its quotes written as `\"`.
- **`export(pattern, file)` starts the file anew unless its third argument is `true`**; with none, `append`, `false`
  or `overwrite` only the new lines are left. It writes one assignment per line, with the value in quotes [R, 1.004
  and 1.000].
- **`export` writes some characters as `\x` escapes, with their hex digits A to F wrong** (`\xA9` comes out as `\xK9`,
  é as `\xO9`), and `exec()` of the file stops there with a syntax error [R, 1.004 and 1.000]. A call sign with an
  accent so cost the saved name and vehicle in `playerPrefs.cs` [R, 1.004, under Wine]: keep saved texts to plain
  letters.
- **The pattern** may be `"*"` (every variable the game holds), a prefix with `*` (`"$ConsoleWorld::*"`), or one exact
  name with no `*`: `export("$myEx1", file)` writes that one line, `$myEx1 = "plain";` [R, 1.004 and 1.000; `"*"`:
  retail 1.000 client]. The corpus's commonest first argument is the exact name `"$MIplaceHolder"` (Mercenaries, Inc.)
  [C]. A pattern that matches nothing writes nothing and still returns `True` [R, retail 1.000 client]. The `$` is left
  off in Starsiege Nova's `export("client::*", "playerPrefs.cs");` and `export("pref::*", "defaultPrefs.cs");` and in
  PlagueDog's `Export("RV_*","RVCSettings.cs");` [C].

### 8.3 Map files (`.mis`, `.ted.vol`, `.Sim.vol`)

**A new map is a `.mis` and a `.cs` of its own name; never change or copy a `.ted.vol`**: the `.mis` points to the
retail `.ted.vol` it was made from, unless the map comes from a downloaded map or mod that brings its own. An unchanged
copy of a retail `.mis` under a new name, with a new `.cs`, appears in the list as a new map [R, 1.004].

- **The terrain is the `.ted.vol`; the `.mis` only points to it and holds the default objects**: drop points, bases,
  triggers, pads. So the ground (heights, what `getTerrainHeight` reads) comes with the `.ted.vol`, and a server needs
  that file for the map. The planet's `Terrain\*.Sim.vol`, which the `.mis` also names, is a separate file: it holds
  what every mission on that planet shares, such as textures and sky. A map's `.ted.vol` is generated from it and
  holds that map's own terrain.
- **A dedicated server needs the planet's `.Sim.vol` too:** without it the server starts but prints `Failed to
  registerObject of type: SimVolume (terrainVol)` and `Failed to registerObject of type: SimTerrain (terrain)` after
  the map script [R, 1.003r, `Starsiege.exe -s`]. So a server folder needs the `.mis`, the `.cs`, the `.ted.vol` and
  the planet's `.Sim.vol`.
- **A client whose copy of the map's `.ted.vol` differs from the server's, by even one byte, cannot join:** it is shown
  an ERROR box, `Could not verify Terrain: <map>.ted.dtf` (1.004: `The server has a different version of the map. ...`
  [E, 1.004]), and is back in the shell. The server logs `player::onAdd` then `player::onRemove`, no `onMissionStart`;
  neither console carries the text, and a server that has the changed file loads it and says nothing [R, retail 1.000
  server, 1.003r client].
- **An object of the `.mis` is what its record says:** a stock building (a `StaticInterior`) whose record is edited to
  name another stock `.dis` loads at its place and is drawn as that `.dis` [R, 1.000 server, 1.003r client]. Its team
  edited from 0 to 1 changed nothing a deathmatch player saw (radar included), and `getTeam` read `Neutral` both
  times [R, same; not run: team play, AI].
- **A `.mis` can end the server while it loads** [R, 1.000 exe, 2021 volumes]: a `StaticShape` node whose saved
  record holds 0.0 in one float field ended retail 1.000 (0xC000008E, a division by zero), while nodes of the same
  shape with another value there (0.967, 1.0) loaded; set to 0.0, a loading node ended the server too. Seen with
  `Drive_IN.DTS` and `fx_shock_lgT.DTS` in two community maps; other shapes with 0.0 there (trees, walls, debris)
  loaded. The field is the duration of the shape's animation in seconds, by which the game divides [E, 1.004: the
  same code; not run on 1.004]; the shapes that loaded with 0.0 had no animation switched on. Not known: how the 0.0 got
  there.

### 8.4 Attract mode and recordings

**Left untouched at the main menu, the game plays the `.rec` files of the `Recordings` folder by itself** (attract
mode), **starting `$pref::RecPlayTimeOut` seconds after the main menu appears** [R, 1.003r and retail 1.000
clients, each alone]. Unset, it had not started after 50 s [R, 1.003r client]; not known: whether the exe has a
default of its own. With no `.rec` in the folder nothing plays [R, 1.003r client].

- It plays the first recording of the SELECT RECORDING list. When that ends, the client goes to the SELECT RECORDING
  screen with the next recording marked and plays it; after the last, the play view stays as one still picture
  [R, retail 1.000 client]. Not known: the list's order (it looks like name order, letter case aside).
- **On the SELECT RECORDING screen `$pref::NextRecordingTimeOut` is the wait in seconds before the marked recording
  starts** (unset: about 15 s) [R, 1.003r client].
- **Before playing, the game runs a `.cs` with the recording's name,** if one lies beside it: "playing "test.rec" causes
  Starsiege to try to run the script "test.cs"" (Dave Scott of Dynamix, "Fun with the recorder", Starsiege Players site)
  [S]. The console shows it as `exec($tempVar);`, and with no such file prints `exec: invalid script file
  recordings\<name>.cs` [R, retail 1.000 client]. The file is the place for `ffEvent(10, 2, 20, 3);`, which skips from
  second 10 to 20 with a fade out of 2 s and a fade in of 3 s; stock `ppStart();` shows the seconds [S]. Not run: a
  recording with a `.cs` beside it.
- **`$playOldRecording` decides whether a recording made by another version plays.** The four shipped recordings say
  `V 000.305r`; stock `console.cs` sets `$playOldRecording` true at every start without `-s` [S]. With it false a 1.000
  client prints `obsolete recording (V 000.305r, current is V 001.000r)` and goes back to the menu, while a recording
  made on 1.000 (`V 001.000r`) plays [R, retail 1.000 client]. One made on a 1.004 server plays on no stock version [C;
  E, 1.004] (the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 8).
- **Where a client sets these:** a line in `autoexec.cs` below its `exec("defaultPrefs.cs");`. `autoexec.cs` is run by
  `datLoad.cs` (line 11), after `console.cs`'s own settings, and no stock script sets either timeout or changes
  `$playOldRecording` later [S]. `$pref::RecPlayTimeOut` set from `autoexec.cs` or from a file run at the end of
  `console.cs` worked [R, 1.003r and 1.000 clients]. `$pref::NextRecordingTimeOut` and `$playOldRecording` set from a
  file run at the end of `console.cs` worked [R, 1.003r client; R, retail 1.000 client]. Not run: either of the two
  set from `autoexec.cs`.

### 8.5 Testing and checking

**Testing** [C]: enable the console, pick the map on the Create Game screen and open the console with `~`. A load
problem shows as `Line: N - SYNTAX ERROR.` Only the first error in a file is reported, so fix and reload until it is
clean. `echo()` / `dbecho()` output appears in the same console. **`$Console::logMode = 1;` writes the console to
`console.log` in the game folder**, so a test run can be read back from a file; it appends across launches, and set at
the top of a loose `console.cs` it logs from the first script [R, 1.004]. Stock `console.cs` sets
`$Console::History = 150;`, `$Console::Prompt = "% ";` and `$Console::LastLineTimeout = 3000;` for a command-line
server, and `$Console::LastLineTimeout = 0;` near the end of every start-up [S]; `$Console::LastLineTimeout` is the
time the newest console line stays on the screen. An AI test needs one player's drop-in per mission (section 11).

**Checking before a run.** `cs_lint.py` (its manual: [`CS_LINT.md`](CS_LINT.md); every finding ends with its rule's name in
brackets, `--rules` lists the rules, `--disable NAME` leaves one out) reports syntax errors, unknown commands, wrong argument
counts (for the 341 commands whose range is known), bad `order` keywords, callback names the
engine never calls, and, given the map's `.mis` file (`--mis` or `--mis-dir`), any complete
`"MissionGroup/..."` path that is not in the mission. `mis_tree.py file.mis` lists a mission's
object paths, so scripts can be written against the real names.

## 9. Checklist before delivering a script

1. Every statement ends with `;` — including `};` after a data block. A function's closing `}`
   takes **no** `;` (a lone `;` is a syntax error, which then drops the rest of the file). Every stock `Pilot` block,
   and all but one of the community's, closes with `};` [S, C]. A block closed with `}` alone is a syntax error on the
   line after it: the block itself and the rest of the file are lost, as `cs_lint.py` reports [R, 1.000].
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
    ends the server). It has the pilot id of a default pilot (0, 16-24) or of a block of its own (28 or more), never
    1-15 (section 6). It is placed above the ground or `reDrop`'d. It is either moved into MissionGroup (`addToSet`) or
    deleted when dead or in `onMissionEnd()`: otherwise it survives every mission change [C; R, 1.003r and 1.000]. So
    does a shape it makes (`newObject` StaticShape or StaticInterior) [C]: put them in a group of the map's own
    ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 10). A self-rescheduling function stops when the mission ends: a dedicated server drops pending
    schedules at a mission change, a hosted game does not (section 8, "When the timer stops").
13. Paths match the mission's object tree exactly, with `\\` doubled inside quotes; objects are named by id or full
    path, not by a bare name (it reaches only an object still at the root), and `getTeam` gets the id.

Mistakes found in the shipped game scripts, for calibration: misspelt commands (`killChanel`,
`dbehco`, `iSafe`), a misspelt order (`HoldPosision`), `Speed` values `meduim` and `slow`,
`Formation` and `ShutDown` orders with no value, a single-colon handler name
(`…::vehicle:onAttacked`), `if (x.status = …)`, `%local` inside scheduled text, and a commented-out
`function` line that left its `{ … }` body behind and cut off the rest of the file.

## 10. Engine command names (gameplay subset)

These 244 names are registered by the 1.004 executable [E] (editor, GUI, input, video and data-table commands are left
out; the full 763 are in `cs_command_reference.csv`). Four of them are not in retail 1.000: `convertSpaces`,
`ignorePlayer`, `isEqualIP`, `unFocusCamera` [E]; `cs_lint.py --exe 1000` checks a script against retail 1.000's list.
A name that is in none of `cs_command_reference.csv`, the stock libraries or the script should be treated as
unverified (`cs_lint.py` checks this). Three do nothing, as `loadSinglePlayMission` does (section 7.1): `nightVision`,
`goto` and `playVoice` have no code behind them [E, 1.004] and print nothing [R, retail 1.000].

`activateObject`, `addComponentToPlanetSalvage`, `addComponentToStashSalvage`, `addGeneralOrder`, `addSquadOrder`, `addToSet`, `addWeaponToPlanetSalvage`, `addWeaponToStashSalvage`, `allowComponent`, `allowVehicle`, `allowWeapon`, `ban`, `cameraLockFocus`, `cdAudioCycle`, `cdAudioFadeStop`, `cdAudioGetVolume`, `cdAudioNew`, `cdAudioStop`, `cdAudioStoponEndCurTrack`, `cloneVehicle`, `cls`, `combatCamera`, `componentIsInPlanetInventory`, `connect`, `convertSpaces`, `createServer`, `cycleCamera`, `damage`, `damageArea`, `damageObject`, `dataRelease`, `dataRetrieve`, `dataStore`, `dbecho`, `deactivateObject`, `debug`, `deleteClient`, `deleteFunctions`, `deleteObject`, `deleteServer`, `deleteVariables`, `disconnect`, `dist`, `drop`, `dropPod`, `dumpDamage`, `echo`, `eval`, `exec`, `export`, `exportFunctions`, `fadeEvent`, `ffEvent`, `fileWrite`, `floor`, `flybyCamera`, `focus`, `focusCamera`, `focusClient`, `focusServer`, `forceCommandPopup`, `forceFrameRender`, `forceScope`, `forceToDebrief`, `fov`, `freeLookCamera`, `getComponentCount`, `getComponentId`, `getConnectedClient`, `getConnection`, `getCurrentTargetID`, `getCurrentTime`, `getDate`, `getDeaths`, `getDistance`, `getFancyDeathMessage`, `getGroup`, `getGroupDistance`, `getHUDName`, `getKills`, `GetLeader`, `getMarkerName`, `getName`, `getNavMarkerStatus`, `getNextObject`, `getObjectId`, `getObjectName`, `getPathOf`, `getPing`, `getPlanet`, `getPosition`, `getShieldDirStr`, `getSimTime`, `getSquad`, `getTargetId`, `getTeam`, `getTeamAvgPing`, `getTeamBitsFromColor`, `getTeamColorFromBits`, `getTeamDeaths`, `getTeamKills`, `getTeamNameFromTeamId`, `getTerrainHeight`, `getTime`, `getVehicleHUDName`, `getVehicleName`, `getVehicleNavMarkerId`, `getVehicleNavMarkerLocation`, `getVehicleTechBase`, `getWeaponCount`, `getWeaponId`, `healObject`, `ignorePlayer`, `initializeServer`, `inventoryComponentAdjust`, `inventoryComponentSet`, `inventoryList`, `inventoryPilotSet`, `inventoryVehicleAdjust`, `inventoryVehicleSet`, `inventoryWeaponAdjust`, `inventoryWeaponSet`, `isCloaked`, `isEqualIP`, `isFile`, `isGroupDestroyed`, `isMember`, `isMultiplayer`, `isObject`, `isSafe`, `isShutdown`, `joinServer`, `killChannel`, `loadExplosionTables`, `loadMissionSoundVolume`, `loadObject`, `loadSinglePlayMission`, `localNavIgnoreEverything`, `localNavIgnoreObject`, `missionEndConditionMet`, `missionObjStatus`, `nightVision`, `notifyMissionEnd`, `objectsWithinRadius`, `orbitCamera`, `orbitPlayer`, `order`, `orderSquadMate`, `Pick`, `PickStaticShape`, `PickVehicle`, `playAnimSequence`, `playDemo`, `PlayerDropNavMarker`, `playerFocusCamera`, `playerList`, `playerManager::getPlayer`, `playerManager::getPlayerCount`, `playerManager::getPlayerNum`, `playerManager::playerNumToVehicleId`, `playerManager::vehicleIdToPlayerNum`, `players`, `playSound`, `playVoice`, `preLoad`, `preLoadDTS`, `PreLoadExplosionTables`, `preLoadFile`, `preLoadMaterialList`, `purgeDebris`, `purgeResources`, `quit`, `randomfloat`, `randomInt`, `record`, `redrop`, `reloadObject`, `remoteEval`, `removeGeneralOrder`, `removeSquadOrder`, `renameObject`, `resetGhostManager`, `resetLastHitBy`, `resetPlayerManager`, `resetSimTimer`, `say`, `say3D`, `schedule`, `sensorMode`, `serverInitScoreBoard`, `serverResetScores`, `setAnimSequence`, `setChannel`, `setCombatCamera`, `setDominantCamera`, `setDropPodParams`, `setFlybyCamera`, `setGameInfo`, `setHercOwner`, `setHostile`, `setHudChatDisplayType`, `setHudLabel`, `setHudMapViewOffset`, `setHudTimer`, `setNavMarker`, `setObjectId`, `setOrbitCamera`, `setPilotId`, `setPlayerCamera`, `setPosition`, `setShapeVisibility`, `setSkyMaterialListTag`, `setStarsVisibility`, `setStaticShapeLongName`, `setStaticShapeShortName`, `setTeam`, `setTowerCamera`, `setTurretOwner`, `setVehicleRadarVisible`, `setVehicleSpecialIdentity`, `setWidescreen`, `smoothCameraPath`, `snow`, `sqrt`, `SquadVictoryYell`, `squawkChatEnabled`, `squawkEnabled`, `stopAnimSequence`, `stopPlayerVehicle`, `storeObject`, `strAlign`, `strcat`, `strlen`, `tagGetString`, `targetPrimaryCamera`, `targetSecondaryCamera`, `towerCamera`, `trace`, `TRForceToDebrief`, `TRMissionObjStatus`, `unfocus`, `unFocusCamera`, `violate`, `warpObject`

<!-- SKILL-END -->

## 11. Servers and the mission lifecycle

The findings of the game runs [R] are in [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), one short entry each with its
evidence. The ones that change how a script must be written:

- **AI start only when the first player drops in**; no script starts them. They then keep running until the next
  mission load, players or not [R, 1.003r and 1.000].
- **Every vehicle a script makes survives every mission change unless the script removes it.** Move it into
  MissionGroup (`addToSet("MissionGroup", %v);`, stock WAR): that works on every exe. Deleting MissionCleanup's members
  in `onMissionEnd` (Hunter's loop, [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md) section 3) catches only vehicles in MissionCleanup:
  1.004 and the 2021 exe (1.003r) put every new vehicle there by themselves, retail 1.000 does not [R, 1.004, 1.003r
  and 1.000].
- A `newObject` vehicle starts at 0,0,0, under the ground: `reDrop` it or place it. Its position reads `0,0,0`
  until a tick after it is placed.
- **After a mission change a dedicated server's clock restarts at 0 and jumps to the server's uptime** at the first
  pass after the load [E; R, 1.003r and 1.000: `getSimTime()` runs up from 0 until it catches up]. So a `schedule`
  made in `onMissionLoad` that is shorter than the uptime runs at once, and long timers start from a player's join.
  `getSimTime()` has fractions (to 0.01 s in a scheduled call), `getCurrentTime()` whole seconds [R, 1.004 and 1.000].
- Some commands work on one side only (`setTeam`, `redrop`, `dropPod`: server; `drop`: client); the `side` column of
  `cs_command_reference.csv` lists them.
- **Cinematic shapes on a dedicated server: the mission opens `cinematic.vol` itself.** Stock `sound.cs` opens
  `cinematic.vol` at start-up, but `console.cs` runs `sound.cs` only when the game is not a command-line server, so a
  dedicated server never opens it [S]. A mission that uses cinematic shapes opens it in its own `.cs`:
  `newObject(cinematicsVol, SimVolume, "cinematic.vol");` [S, Dynamix's Mission Editor readme; C]. The shapes
  themselves are elsewhere: in every copy looked at (the American, German and French discs, the test discs from November
  1998 on, community installs) `cinematic.vol` holds only sounds (`.wav`, 79 on the American disc), and `cin_drop.dts`,
  `cin_cydrop.dts` and the other `cin_*.dts` are in `gameObjects.vol` [S], which `console.cs` opens at every start, a
  dedicated server's too. So the shapes probably load without the line; not run. Dynamix asks for it: keep it.
- A dedicated server needs the `.mis`, the `.cs`, the `.ted.vol` and the planet's `.Sim.vol` (section 8.3). A server
  not meant for the public lists sets `$Server::HostPublicGame` and `$ServerHeartBeat` false (section 2.3; why:
  [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md) section 7).
- A dedicated server's `$pref::` settings, its packet rate among them, go in its server file (section 2.3, "What the config is read for").
- Which team switches a dedicated server reads, and `$server::TeamDamage`: section 2.3.

## Evidence

Every statement carries the kind of evidence it rests on, strongest first:
- no mark: a rule of the game as an experienced scripter teaches it;
- **[S]** the stock scripts Dynamix shipped (retail 1.000 and the patches);
- **[C]** community scripts and documents, credited by handle;
- **[R]** seen in a game run, with the exe version (1.004 is what players run; 1.003r is the 2021 community exe;
  1.000 is retail). The runs written "retail 1.000" used the 1.000 exe with the 2021 release's data volumes beside it
  (its `gameobjects.vol`, 3273 members, where the 1999 one holds 1207); a result that needs a file only the 1999 volumes
  hold, or only the 2021 ones, says so;
- **[E]** read in the exe: it explains what the others show and never overrules them.

Where a run or a later check corrected an earlier statement, only the corrected statement is given here.
