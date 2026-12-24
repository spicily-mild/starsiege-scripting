# Starsiege `.cs` scripting reference

This page is the look-up book for Starsiege's `.cs` scripts: how the script language works, and what the game's
commands and libraries do. It covers the game (Dynamix, 1999) from the retail version 1.000 to the last patch, 1.004,
and the community version of 2021, called 1.003r here.

**New to scripting?** Start with [`GETTING_STARTED.md`](GETTING_STARTED.md), then come back here to look things up.

### What do you want to do?

| You want to | Look in |
|---|---|
| know which of two scripts wins | [Fundamental rules](#fundamental-rules) |
| find out why an `if` does the wrong thing | [1.4 Values and comparisons](#14-values-and-comparisons) |
| understand a `SYNTAX ERROR` line | [1.6 What happens on a syntax error](#16-what-happens-on-a-syntax-error) |
| write a multiplayer map script | [2.1 Multiplayer map script](#21-multiplayer-map-script) |
| write a campaign mission | [2.2 Campaign mission](#22-campaign-mission) |
| set up a dedicated server | [2.3 Dedicated server config](#23-dedicated-server-config) |
| turn a vehicle ID into a player ID, or read a team | [3. Objects, ids, players](#3-objects-ids-players-and-teams) |
| react when a vehicle is destroyed or a player joins | [4. Callbacks the engine calls](#4-callbacks-the-engine-calls) |
| send a message, move or heal a vehicle | [5. Core commands](#5-core-commands) |
| do something some seconds later | [schedule() rules](#schedule-rules) |
| add AI vehicles and give them orders | [6. AI vehicles: the script side](#6-ai-vehicles-the-script-side) |
| save something to a file | [8.2 Files a script writes](#82-files-a-script-writes-export-filewrite) |
| check a finished script | [9. Checklist before delivering a script](#9-checklist-before-delivering-a-script) |

### Words used on this page

#### The game and its scripts

| Word | Meaning |
|---|---|
| map, mission | one game on one map: a `.mis` file with the objects and a `.cs` script of the same name |
| server | the copy of the game that runs the mission and its map script |
| dedicated server | a server started on its own, with no player at it |
| client | the copy of the game on a player's machine |
| stock | made by Dynamix and shipped with the game |
| engine | the game program itself, as opposed to the scripts it runs |
| console | the text window where the game and scripts write lines and you can type commands |
| function | a named group of commands, such as `onMissionLoad()` |
| argument | a value you hand to a function or command, between its brackets |
| callback | a function the game calls for you when something happens, such as `vehicle::onDestroyed()` |
| global | a variable that starts with `$`; every script can see it |
| local | a variable that starts with `%`; only the function that is running can see it |
| `exec` | the command that runs a script file: `exec("DMstdLib.cs");` |
| library | a script full of ready-made functions that other scripts load |
| chain | the scripts that load one after another before and with a map: libraries first, then the map |
| AI | a vehicle driven by the computer |

#### Things on a map, and the variables on them

| Word | Meaning |
|---|---|
| player ID | the number of a player on the server; it stays the same when their vehicle changes |
| vehicle ID | the number the game gives each vehicle; a new vehicle has its own |
| trigger | an area on a map that calls a function when a vehicle enters, stays in or leaves it |
| script class | a name given to an object on the map, so that it gets callbacks of its own |
| dot-operator variable | a variable that belongs to a player or a vehicle: `%player.kills`, `%vehicleId.name` |
| tag | a name that starts with `ID` and stands for a number and a text, such as `IDSTR_TEAM_RED` |
| fold | a block that opens when you click its title, such as **Evidence and details** |
| HUD | the instruments drawn over the pilot's view |
| drop in | a player's vehicle arriving on the map, some time after they joined |
| wait room | the screen a player sees after joining, with the JOIN GAME button; the vehicle is chosen on the screens behind it, the vehicle bay |
| vehicle bay | the screens where a player picks and builds a vehicle; this page also calls them the vehicle lab and the vehicle depot |
| loadout | the weapons and parts a vehicle carries |
| drop point | a place set on the map where vehicles arrive |
| wreck | what is left of a destroyed vehicle; to a script it is still an object |

### On this page

- [The versions of the game](#the-versions-of-the-game): which one this page describes, and what the oldest one lacks
- [Fundamental rules](#fundamental-rules): the two rules that decide which code is in effect
- [0. How to work on a Starsiege script](#0-how-to-work-on-a-starsiege-script): the steps from idea to checked script
- [1. The language](#1-the-language): how to write names, text, conditions, loops and variables
- [2. Kinds of script and their skeletons](#2-kinds-of-script-and-their-skeletons): what a map, a campaign mission or a
  server file must contain, and the order files load in
- [3. Objects, ids, players and teams](#3-objects-ids-players-and-teams): how to find and name the things on a map
- [4. Callbacks the engine calls](#4-callbacks-the-engine-calls): which function runs when something happens
- [5. Core commands](#5-core-commands): messages, movement, damage, timers and more
- [6. AI vehicles: the script side](#6-ai-vehicles-the-script-side): pilots and orders, as a script types them
- [7. Stock library helpers](#7-stock-library-helpers): ready-made functions that Dynamix's libraries give you
- [8. Patterns](#8-patterns): worked ways to do common jobs, with files, menus and testing
- [9. Checklist before delivering a script](#9-checklist-before-delivering-a-script): what to look over at the end
- [10. Engine command names](#10-engine-command-names-gameplay-subset): a plain list of names that exist
- [11. Servers and the mission lifecycle](#11-servers-and-the-mission-lifecycle): what a running server changes for
  your script
- [How we know](#how-we-know): what the statements rest on

You can skip every fold on a first read. The marks in square brackets inside the folds say how a fact is known, from the
game's own scripts to test runs: [How we know](#how-we-know) explains them.

### The versions of the game

**The versions mostly behave the same, and later ones add commands.** So a script made for 1.004 can use a command that
an older game does not have. Where a difference is known, this page names the version.

<details>
<summary>Details: where the versions differ</summary>

- The 2021 community exe prints `V 001.003r`; it is written 1.003r here.
- Two differences that a run or a reading showed: the text of computed numbers (section 1.4), and
  `$server::TeamDamage` (section 2.3).
- The skills made from this reference state 1.004's behaviour. A difference that only 1.000 has stays here, as the
  record of the run.
- How far each kind of statement can be trusted, and how many scripts were read: [How we know](#how-we-know).

</details>

### Commands retail 1.000 lacks or has alone

**Retail 1.000 lacks 79 commands that later versions have,** and has eight that they lack. Calling a command that is
not there prints `Unknown command` in the console. If your script must run on 1.000, let the checker look for them:

```
python3 -I cs_lint.py --exe 1000 file.cs
```

One script can also serve two versions, by looking at `$version`: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 6.

<details>
<summary>Details: which commands, and since when</summary>

- The 79 are those of `cs_command_reference.csv`, column `retail_1000`. Every `ME::`, `LS::` and `Popup::` command is
  among them.
- Each one called on 1.000 (all but the nine `Ted::` commands) answered `Unknown command` on a dedicated server, and in
  every other mode it was called in [R, 1.000]. The nine `Ted::` commands are known absent from the exe reading only [E].
- All but `ignorePlayer` and `LS::flushTypes` (1.004) came with the 1.003 patch [E].
- Retail 1.000 alone has these eight: `LSCreate`, `LSRules`, `LSTextures`, `LSScript`, `LSApplyTextures`,
  `LSApplyLandScape`, `LSEditor` (from 1.003 named `LS::Create` ...) and `MissionEditor` (dropped) [E, every build's
  strings compared; S, Dynamix's 1.000 `stdlib.cs` calls all eight].
- From 1.003 the mission editor is started with the `-me` argument [S, Dynamix's 1.003 readme and Mission Editor
  readme].
- Stock 1.004 `stdlib.cs` still calls seven of the 1.000 names in its old terrain functions (`LSCreate();` ...
  `LSEditor( "simCanvas" );`) [S]. 1.004 lacks them [E], so those calls would print `Unknown command`.
- In 1.004 `$version` holds `V 001.004r`.
- `cs_lint.py` reports a call to any of the eight. With `--exe 1000` it reports a call to any of the 79 instead.

</details>

<details>
<summary>Details: how the 1.004 mission editor builds a terrain</summary>

It does so without `LS::Rules` and `LS::Script` (one file name each, a `<world>.rules.dat` and a `.pls`). The steps in
stock 1.004 [S]:

1. `LS::Create();`
2. `LS::flushCommands();`
3. the world's grid file and rules (`<world>.terrain.cs`)
4. one `LS::addCommand("...");` per step (`terrains.cs`)
5. `LS::Textures( %dmlName, %gridName );`
6. `LS::parseCommands();`
7. `LS::ApplyLandscape();`
8. `LS::ApplyTextures();` (`newMission.cs`)

Each step with its call: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 6.

</details>

## Fundamental rules

Two rules decide which code is actually in effect. Everything else rests on them. Come back here when the game seems to
run a script other than the one you wrote.

### 1. A loose file beats a volume

A volume is a `.vol` file: many game files packed into one. **An unpacked `.cs` file is used in place of the copy of the
same name inside the volume.** It works from the folder of the `.vol` or of the other libraries, and from the launch
folder, the one the game starts from.

- **To change a stock script,** put an edited copy in one of these folders.
- **To get the stock one back,** delete your copy.
- **A file of your own** goes in `Starsiege\scripts\` or in the main `Starsiege\` folder. Give `exec` the bare file
  name: `exec("name.cs")`.

<details>
<summary>Evidence and details</summary>

- A loose `console.cs` in the launch folder ran in place of the one in `scripts.vol` [R].
- Dynamix's Mission Editor readme, as written: "Starsiege will only used [sic] the volumized version if there is not one
  extracted" [S].
- Stock retail keeps `autoexec.cs` and `master.cs` loose in `scripts\`, and the `Server_*.cs` files in the main folder
  [S].
- Community scripts use both [C]. In `scripts\`: RocksSock.cs, GameInspector.cs, Rock's PlayerAdmin `autoexec.cs`. In the
  main folder: RearView.cs, CDMenu.cs, the `.dlg` files.

</details>

### 2. The last one loaded wins

**A function or `$global` defined again by a script that runs later replaces the earlier one.** The game says nothing
about it. So the order in which scripts load (section 2.0) decides everything:

- The map script runs after the libraries, so it overwrites what they define.
- Inside a file, whatever is written after an `exec` wins over what that `exec` brought in.
- Give your own functions and globals names that nothing else uses, unless replacing is the point.

## 0. How to work on a Starsiege script

Follow these steps for any script, new or changed.

1. **Work out which kind of script it is** (section 2). It is a multiplayer map script, a campaign or training
   mission, a dedicated-server config, or a console/GUI helper (a script for the console or the menus). Each has a fixed
   skeleton.
2. **Only call commands that exist.** Use the names in sections 4–7. Look up anything else in
   `cs_command_reference.csv` (763 names), or say plainly that the name is unverified.
3. **Do not carry habits over from Tribes 2 / Torque Script or C.** Section 1.5 lists what this language does not have.
4. **Run the checklist in section 9, and the checker,** before you hand a script over: `python3 -I cs_lint.py file.cs`.
5. **Run it in Starsiege.** A script that passes the checks still needs a run (section 8.5).
6. **Say what was and was not verified,** and what each part rests on.
7. **Quote stock and community code where a reader needs it.** Name its file, and for community code the author's
   handle.

The game does not warn you about a wrong name when a file loads. A misspelt command prints
`<name>: Unknown command.` only when its line runs.

<details>
<summary>Details: wrong guesses, unknown names, options of the checker</summary>

- The most common wrong guesses from other languages: `$=`, `SPC`, `new`, `datablock`, `switch`, `/* */`, `++%i`, `.5`.
  `%obj.method()` calls only a function named `dot_op_method` (section 1.5).
- The engine does not check names when a file loads [E]. The `Unknown command.` line comes when the line runs [R, 1.004,
  1.003r and 1.000], and the call returns `False` [E].
- `cs_lint.py` finds its command table, tags and stock library names by itself. Add `--mis map.mis` to check object
  paths, and `--exe 1000` for a script meant for retail 1.000 (above, "Commands retail 1.000 lacks or has alone").
- [S] and [C] statements come from the game's and the community's scripts and documents, [R] from a run. A statement
  marked [E] alone is the one to doubt.

</details>

## 1. The language

This section says how to write a line that the game accepts. Read 1.1 to 1.4 once if you are new to it. Later, come
back to 1.4 when a condition surprises you and to 1.6 when a file stops working.

### 1.1 Tokens

Tokens are the smallest pieces of a script: names, numbers, texts and signs.

#### Save the file as plain text

**Save a script as plain ANSI text, typed in Notepad.** Do not use WordPad, and do not copy the script out of a Word
document (`.doc`). Three forms break a file that a server runs with `exec`:

| What is in the file | What happens |
|---|---|
| a curly quote (`“ ”`) | a syntax error at its line; the lines above it run, nothing below does |
| a UTF-8 mark at the start | a syntax error at line 1; nothing of the file runs |
| the whole file saved as UTF-16 (Notepad's "Unicode") | nothing runs, and no error is printed at all |

**`exec` returns `True` for all three.** So `True` does not say that the file ran. The checker `cs_lint.py` reports all
three. A curly quote inside a text in straight quotes was not tried.

<details>
<summary>Details: broken files, and stray bytes at the end of a file</summary>

- The three forms: [R, 1.004, 1.003r and retail 1.000]. The curly quote breaks a file as cp1252 and as UTF-8 bytes. Not
  run: a curly quote inside a `"..."` string.
- Rock's server admin guide: "Do NOT cut and paste it from this document ... you will get syntax errors", "edited with
  Notepad. Do not use WordPad either" [C].
- **Stray bytes after a file's last line end cost one error line and nothing else.** The file prints `<file> Line: N -
  SYNTAX ERROR.`, with N the line of those bytes. Everything above runs, and `exec` returns `True` [R, retail 1.000, one
  to three bytes].
- A file pulled out of `scripts.vol` keeps the volume's padding, one to three bytes. `cs_lint.py` warns of them.

</details>

#### Comments and names

- **A comment** starts with `//` or `#` and goes to the end of the line. There are no block comments: `/*` is a syntax
  error.
- **A variable** is `%name` (local) or `$name` (global). The name is a letter or `_`, followed by letters, digits, `_`
  and `:`. So `$server::TeamPlay` is one variable.
- **Capitals do not matter** in the names of variables, functions and commands.
- **A colon is part of a name.** `vehicle::onAdd` is a single name. The mistyped `vehicle:onAdd` is a different name,
  which the game never calls.
- **A tag** is any word that starts with capital `ID` and has at least one more character, such as `IDSTR_TEAM_RED`. So a
  function cannot be named `IDwhatever`.

<details>
<summary>Evidence and details</summary>

- Comments: no block comments, and `/*` an error [E]. Stock scripts use both `//` and `#` [S].
- What a variable's name may hold, the colon in other names, and tags: [E].
- Capitals do not matter: [R, 1.003r and 1.000: a function called in another case].

</details>

#### Keywords

**Write keywords in lower case only:** `if else while for break continue return function instant`. `nil`, `class` and
`global` are reserved too. `If`, `Else`, `While`, `For`, `Return` and `Function` are syntax errors that lose the rest of
the file.

`true` and `false` are not keywords; see section 1.4.

<details>
<summary>Evidence and details</summary>

- The six capitalised words as syntax errors: [R, 1.003r and 1.000].

</details>

#### Texts and numbers

- **Text goes in double quotes, on one line:** `"..."`. Inside it, `\"` is a quote, `\\` a backslash, `\n` a new line,
  `\t` a tab and `\xHH` the character with that hexadecimal number.
- **Single quotes work too:** `'...'`. Nothing is replaced in there: a backslash stays as typed.
- **A number** is `12`, `0x1F` (hexadecimal) or `1.5`. Write `0.5` and `5.0`: `.5` and `5.` are errors.
- **A zero in front does nothing:** `010` is 10.

<details>
<summary>Evidence and details</summary>

- In `'...'` a backslash is kept with the character after it, and `\'` does not end the string: `echo('a\',\'b');` prints
  `a\',\'b` [E; R, 1.003r and 1.000].
- A float (a number with a point) needs digits on both sides of the point [E].
- A bare number with a leading zero is decimal, the zero dropped: `0101` is 101, `010` is 10, `08` is 8 (not octal)
  [R, 1.004, 1.000 and 1.003r].

</details>

#### Words without quotes

A bare word is a word with no quotes and no `%` or `$`. **It is taken as text, but its capitals can change.**
`order(%v, guard, true)` passes `"guard"` and `"true"`. After `%v.mark = a;` the variable can read back `A`.

**Quote the word (`"a"`) to keep its spelling.** It matters only for text that is printed, saved, or compared with
attention to capitals. Names are still found.

<details>
<summary>Evidence and details</summary>

- Bare words are passed as text [E].
- The game keeps one table of every name it has met, and compares without case. So a bare word takes the spelling met
  first, by any script [E, retail 1.000].
- `%v.mark = a;` can read back `A`, and `F3` passed as an argument can arrive as `f3` [R, 1.004 and 1.000].

</details>

### 1.2 Statements

A statement is one complete instruction. Most end with a `;`. These are the forms (data blocks and tag
definitions follow further down):

```
if (expr) statement-or-block [else statement-or-block]
while (expr) statement-or-block
for (init; test; step) statement-or-block      // all three parts are required
function name(%a, %b) { ... }                   // braces required
return;   return expr;   break;   continue;
call(args);                                     // an expression statement must be a call...
%x = expr;  %x += 1;  %x++;  %x--;              // ...or an assignment
```

`expr` (expression) is anything that gives a value, and a block is several statements inside `{ }`. `else if` works.
There is no `switch`, `do`, `?:`, or `++%x` with the signs in front.

A loop that prints the numbers 0 to 4:

```
for (%i = 0; %i < 5; %i++)
{
   echo(%i);
}
```

**Always put `{ }` round what an `if` is for.** Without them it covers one statement only, however the lines are laid
out, and an `else` belongs to the last `if` alone. Wrong and right forms: [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md), "A value is wrong or
empty".

<details>
<summary>Evidence and details</summary>

- `else if` works because the `else` branch is just another `if` statement [E].
- Shipped maps have both slips: the missing `{ }` and the misplaced `else`.
- That there is no `switch`, `do`, ternary `?:` or prefix `++%x`: [E].

</details>

#### Changing a number: `++`, `+=` and the rest

The short forms are `++`, `--`, `+= -= *= /= %= &= |= ^= <<= >>=`. They work alike on a `%local`, a `$global`, an array
entry and a dot-operator variable, with one exception.

**Count with numbers, not with `true`.** On a dot-operator variable that holds `true`, the forms `++`, `--`, `+=`, `-=`
and `*=` read it as 0. All other arithmetic reads `true` as 1.

<details>
<summary>Details: the exception with true</summary>

- The list of compound assignments: [E].
- Every operator gives the same on a `%local`, a file-scope `%local` (one outside any function), a `$global`, an array
  entry and a dot-operator variable, with the one exception [R, 1.004, 1.000 and 1.003r].
- On a dot-operator variable holding `true` or `True`, `++`, `--`, `+=`, `-=` and `*=` read it as 0, while
  `%v.x = %v.x + 1` reads it as 1 [R, the same three]. So `%v.x = true; %v.x++;` gives 1, and `%x++` on a `%local`
  holding `true` gives 2.

</details>

#### When a function exists

**A function exists once the game has run its definition.** You may write it anywhere in the file, also below the
functions that call it. A call that runs before the definition prints `<name>: Unknown command.`

**Defining a name again replaces the old one:** the definition that runs later wins (Fundamental rule 2). If you give
your function the name of an engine command, it hides the command, in every later map too.

<details>
<summary>Details: definitions inside other code, and names already taken</summary>

- The call before the definition: [R, 1.003r and 1.000].
- A definition inside another function, or inside an `if`, `while` or `for` body, is executed only when that code runs.
  One in `if (false)` or in a loop body that never runs never exists [R, 1.004, 1.000 and 1.003r].
- Stock `show.cs` uses this: `Game::EndFrame()` is defined inside `show()`, `showFPS()` and `showGfxSW()`, one per
  display mode [S].
- The later definition wins, function or `$global`, wherever it sits in its file [R, 1.003r and 1.000].
- A script function hiding an engine command: [E; R, 1.004 and 1.000].
- A scoreboard column needs no such name. It calls whatever function `$ScoreBoard::PlayerColumnFunctionN` names
  ([`BASICS.md`](BASICS.md), "Scoreboard").

</details>

#### Data blocks

A data block makes a named object with fields in one go. It is used for pilots, briefings and drop points (the places
where vehicles appear):

```
ClassName objectName { field = expr; other = expr; };
```

The `;` after the closing `}` belongs to the form.

#### Tag definitions

A tag definition ties a number and a text to a name:

```
IDMY_TAG = 00999001, "text";
```

- **Never define a tag with id 0.** The engine relies on that number being free.
- **A tag is defined once, and the first text stays.** Functions and globals work the other way round. No command
  removes or replaces a tag.
- **So run a file of tags once per session,** guarded by a `$global` that remembers it was done. A second run prints an
  error for each tag.
- **For text of your own, make new tags of your own.** Ids starting `09` are used by no stock script and by no
  community script seen so far.

A guard around a file of tags (`myTags.cs` stands for your own file):

```
if (!$my_tagsDone)
{
   exec("myTags.cs");
   $my_tagsDone = true;
}
```

<details>
<summary>Details: tags, and changing the text of a stock one</summary>

- Id 0: "Darkstar relies on the fact that SimTag id zero is never defined" (Dynamix's note at the top of
  `sim.strings.cs`) [S]. Darkstar is the name of the engine.
- The first text stays: [R, 1.000 and 1.003r]. Defining the id again prints `Error: id <id> already defined to a tag.`,
  the id without its leading zeros.
- A tag line may stand inside an `if` block, as `IDSTR_CD_INSERT_1` does in stock `Gui.Strings.cs` [S].
- A tag's text changes only by being the first definition. Stock `console.cs` executes a loose `sim.strings.cs` in the
  game folder at start-up, in place of the copy in `scripts.vol` [S]. Tarazedi MOD, ShatteredStar and `cure.zip` do it
  this way [C].
- Otherwise a mod's own text takes new tags of its own, as in Tarazedi's later `gSim.Strings.cs` [C].
- A tag with an id starting `09` (`IDMY_TAG = 09900001`) works like a stock one [R, 1.000 and 1.003r].

</details>

### 1.3 Expressions

An expression is anything that gives a value: a number, a variable, a call, or several joined with signs. This section
is for the moment when you join conditions or text, keep a list, or store something on a player or a vehicle.

#### What is worked out first

**When you are not sure, use brackets:** `!(a == b)`. Without them, the signs lower in this list are worked out before
those above them:

```
=  +=  and the other assignments
||
&&
|
^
&
==  !=
<  <=  >  >=
@                      joins text
<<  >>
+  -
*  /  %
!  ~  -  *             in front of one value; * gives a tag's text
.                      the dot of a dot-operator variable
```

<details>
<summary>Evidence and details</summary>

- The whole order: [E].

</details>

#### Joining conditions: `&&`, `||` and `!`

- **`&&` means "and".** The body of the `if` runs only when every part holds. You do not need to split the parts into
  several `if`.
- **`||` means "or".**
- **`!` means "not".** It is the opposite of what `if` says, for every value. So `%t = !%t;` switches a flag (an on/off
  variable) over.

**Put the `isObject()` test first.** It asks whether an object still exists. This line is from Starsiege Nova:

```
if(isObject($hudObject[target]) && getGroup($hudObject[target]) == 651)
```

When the left side of `&&` is false, the right side is not run. So `getGroup()` is not called on a missing object. This
was read in the game's code, not tried in a run.

<details>
<summary>Details: when the right side runs, single & and |, and what ! gives</summary>

- `&&` and `||` in one `if`: the M.I.B. tutorial, chapter 4 [C]. The quoted line is in `Nova_OpenGL.cs` [C].
- `&&` stops at a false left side, and `||` at a true one: the right side is not run. Single `&` and `|` are bitwise (they
  work on the bits of whole numbers) and run both sides. Each side of `&&` and `||` is read as `if` reads it (section
  1.4) [E, retail 1.000 and 1.004; not run].
- `!x` [R, 1.000, 1.003r and 1.004] is true in front of `0`, `false`, `"False"`, `""` and an unset variable. It is false
  in front of `1`, `5`, `true` and `"True"`.
- With text, `!` follows what `if` reads (section 1.4): `!"abc"` is true, `!"1abc"` and `!"0.5"` are false [R, the same
  three].
- As a value, `!1` is 0 and `!0` is 1 [R, the same three].
- `!` binds tighter than `==`: `!5 == 1` is `(!5) == 1`, false. Write `!(a == b)` for the other grouping [R, the same
  three].
- Stock tests its flags with `!`, dot-operator variables too (section 1.4, "Testing a flag") [S].

</details>

#### Joining text, and the text of a tag

- **`@` joins texts:** `"Kills: " @ %n`. `strcat(a, b, ...)` does the same with any number of arguments.
- **`*IDSTR_TEAM_RED` is the text of a tag** (`Red Team`). `IDSTR_TEAM_RED` without the star is its number. The star
  works on any expression that holds a tag number.

<details>
<summary>Evidence and details</summary>

- Stock passes `strcat()` two to twelve arguments: `exec( strcat( %mission, ".cs" ) );` in `stdlib.cs`'s `loadMission()`
  [S].
- The exe also reads `$+` as `@` [E]. No script uses it: write `@`.
- Stock missions pass a bare tag to a helper and write `*(%txt)` inside it [S].

</details>

#### Arrays: numbered names

There are no real lists. **`$score[%i]` is simply the variable named `$score` followed by the value of `%i`.** So
`$name[2049]` and `$name2049` are the same variable. Nothing knows how many entries there are: keep the count yourself.

```
$my_name[0] = "Red";
$my_name[1] = "Blue";
$my_count = 2;

for (%i = 0; %i < $my_count; %i++)
{
   echo($my_name[%i]);
}
```

- **Two numbers go in one pair of brackets:** `$grid[1,2]`. `$a[i][j]` is a syntax error.
- **A long-lived list of players needs a fixed range of slots.** Do not use ids that keep rising as its keys: every name
  ever used stays in memory until the game exits.

<details>
<summary>Details: two numbers, dot-operator variables on an entry, memory</summary>

- `$grid[1,2]` is `$grid1_2`. This, `$name[2049]` and the error of `$a[i][j]`: [R, 1.003r].
- When you loop over the entries, check which exist.
- A dot-operator variable on an array entry needs an object's id (a player ID, a vehicle ID) in the entry first:
  `$slot[1] = %player; $slot[1].note = 5;` [R, 1.003r and 1.000].
- Every distinct name ever used costs about 90 bytes, and `deleteVariables` gives little back [E; R, 1.003r].

</details>

#### Dot-operator variables

**A dot-operator variable belongs to one object, most often a player or a vehicle.** Before the dot stands the object it
belongs to, after it the name you choose: `%player.variable`, `%vehicleId.variable`. It lets you count something for each
player without a list.

- **It holds only what a script has put there.** Nothing of the game hangs behind the dot: `%v.health` is empty unless
  you set it.
- **Every variable that holds the same vehicle ID names the same dot-operator variable.**
- **`%player.kills` and `%vehicleId.kills` are two different variables,** because their owners differ.

<details>
<summary>Evidence and details</summary>

- The name, and these rules: the M.I.B. Scripting Tutorial, chapter 10 [C].
- That nothing of the game hangs behind the dot: below, "The player ID is an object".

</details>

#### What may stand before the dot

- **An object's id:** a player ID or a vehicle ID.
- **The name of a data block:** `missionObjective1.status = ...`, or a pilot's fields (`MyPilot.name`, section 6).
- **The name of a vehicle just made** by `newObject("MyHerc", ...)`, but only until the vehicle is put into a group. For a
  vehicle in `MissionGroup`, the group that holds the map's objects, write its full path in quotes:
  `"MissionGroup/MyHerc".mark`.

**A name that no object has reads `False`,** the console prints `Could not locate object: <name>`, and a write is
refused.

<details>
<summary>Evidence and details</summary>

- All of this: [R, 1.004, 1.000 and 1.003r].
- `MyHerc.mark` is `%v.mark` while the vehicle is at the root of the object tree, that is, in no group.
- For a vehicle in MissionGroup, `getObjectId(path).mark` works too, and so does a variable holding the path. The bare
  name no longer reaches it there. A bare name it shares with a Pilot block reads the block (Rock's `Farmer.name`
  order).
- The name may be text: `"MyPilot".name`, and `%n.name` with `%n` holding `MyPilot`, read the same.

</details>

#### Several dots in one name

**A name such as `%var1.var2.var3` works when every level before a dot holds an object's id.** After
`%a.next = %b;` the line `%a.next.mark = "x";` sets `%b.mark`. If a level holds a text or nothing, the console prints
`Could not locate object:` and the value is `False`.

<details>
<summary>Details: what was tried with several dots</summary>

- The rule: [R, 1.004 and 1.000].
- Stock writes two levels: `$imperial.hs1.leader = getObjectId(...);` then `order($imperial.hs1.leader, Attack, ...);`
  (campaign `ca3.cs`), and `%trigger.special.pad = "";` (`multiplayerStdLib.cs`) [S].
- These work the same [R, 1.004 and 1.000]: three levels, `++`, `+=`, an array entry at the end (`%a.next.slot[3] = 7;`
  sets `%b.slot[3]`), and such a name in `schedule()` text. In front of a dot-operator function (section 1.5) it passes
  the inner value.
- A level that holds no object reads `False` and prints `Could not locate object: <its value>`, for a write as for a
  read. Such a level is text, an unset variable, a deleted object's id, or the server's 2048 on a dedicated server. A
  level holding 0 reads empty with no console line [R, 1.004 and 1.000].
- A joined player's player ID in the middle works: `%a.owner = %player; %a.owner.kills = 5;` sets the player's own
  `%player.kills`, not the vehicle's `%a.kills`. The bare literal `2049.kills` reads the same with no syntax error
  [R, retail 1.000 server, 1.003r client].

</details>

#### How long a dot-operator variable lasts

| Owner | How long it lasts |
|---|---|
| a vehicle | until the vehicle is deleted; a wreck still has it |
| a player | in multiplayer, while the player is on the server, across a mission change too; in a campaign, until the mission ends (section 7.1) |

- **`vehicle::onDestroyed()` can still read the destroyed vehicle's variables,** because the wreck keeps them.
- **A new vehicle inherits nothing,** even when it gets the id of a deleted one.
- **To count per map, set the players' counts back yourself.** Do it in `onMissionLoad()`, in a loop over the players.
  `player::onAdd()` does not run again when the map changes.
- **When a player leaves, their variables go.** One who came back found nothing stored, even under the same number
  (run with one player, alone on the server). Not known: who gets the number when others are on the server.

<details>
<summary>Details: vehicles, wrecks and ids used again</summary>

- After the vehicle is deleted, a read prints `Could not locate object: <id>`.
- Com. Sentinal's NASHERC race maps set `%vehicleId.name = getHUDName(%vehicleId);` in `vehicle::onAdd()` and print
  `%destroyed.name` in `vehicle::onDestroyed()`. Gen. Raven's C&D maps read `%destroyed.owner` and `%destroyed.hitamine`
  [C].
- Stock `CTFstdLib.cs` reads its `dataStore()` key there (`%color = dataRetrieve(%destroyed, "hasFlag");`) [S].
  `dataStore()` is the engine's own way to keep a value on an object under a key, a name you choose.
- A new vehicle that takes a destroyed one's id inherits neither its dot-operator variables nor its `dataStore()` keys
  [R, 1.004, 1.000 and 1.003r].
- The id is free only once the wreck is deleted. A wreck never deleted keeps its id and both stores [R, the same three].
- A wreck in MissionGroup is deleted with the group at a mission change, and its stores with it [R, the same three].
  Other vehicles survive a change or not according to the `onMissionEnd()` in effect ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), "What
  survives a mission change").

</details>

<details>
<summary>Details: players and mission changes</summary>

- A player's dot-operator variables and `dataStore()` keys stay across a mission change, and `player::onAdd` is not run
  again [C; R, retail 1.000 server, 1.003r client].
- The engine command `serverResetScores()`, which stock `loadMission()` calls at every load, zeroes only the engine's
  counts [S, R] ([`BASICS.md`](BASICS.md), "Scoreboard").
- A player who left and joined again, alone on the server, got the same number with nothing stored under it
  [R, 1.003r]. Not run: who gets the number with others on the server.
- In a campaign a dot-operator variable on the player ID is empty in the next mission [R, retail 1.000] (section 7.1).

</details>

#### A dot-operator variable that was never set

**On a vehicle or a joined player it reads empty, with no message.** How to test it: section 1.4, "Testing a flag". On an
id that belongs to nobody, every read gives `False` and prints `Could not locate object: <id>`, and a write is refused.

<details>
<summary>Evidence and details</summary>

- Empty with no message, on a vehicle or a joined player's player ID (2049): [R, 1.000, 1.003r and 1.004].
- An id the game does not find as an object is the server's 2048, or a player number with nobody joined. On 0, reads and
  writes work with no message [R, the same three].
- So stock `HA2.cs:498`, which tests `$playerId.arrivedNavAlpha == False` on a flag it never sets false [S], would not
  pass for a multiplayer player. Not run: a campaign player ID.

</details>

#### The player ID is an object

**You can treat a joined player's ID as an object.** With a player whose ID is 2049, `isObject(2049)` is `True` and
`getName(2049)` is their name. But `2049.name`, `.team`, `.score` and `.vehicle` read empty, unless a script has set
them. For the name, the team or the vehicle, use the commands of section 3.

**The server's own number, 2048, is not an object.** `dataStore()`, the command that keeps a value on an object under a
key, returns `True` for 2048 and stores nothing.

<details>
<summary>Evidence and details</summary>

- All of this: [R, 1.004 and 1.000].
- `getGroup(2049)` is 2048. A vehicle ID's `%v.health` reads empty too.
- `2049.note`, `%p.note` (`%p` holding 2049) and `$slot[1].note` (`$slot[1]` holding 2049) are one variable.
- A player's dot-operator variables, the player's `dataStore()` keys, and the vehicle's of each kind are four separate
  stores: `2049.k` does not read `dataStore(2049, k, ...)`. The player's outlive their vehicle.
- `isObject(2048)` is False. `dataStore(2048, k, 7)` returns True and stores nothing; the same on a number nobody holds
  (5000).

</details>

### 1.4 Values and comparisons

**Every value in a script is text,** and the game reads it as a number or as on/off when it needs one. That is why some
conditions surprise you. This section says what `if`, `==` and arithmetic make of a value.

<details>
<summary>Evidence and details</summary>

- Every value is a string (a text). `+ - * /` work on floats (numbers with a point), `% & | ^ << >>` on integers (whole
  numbers) [E].

</details>

#### What counts as true

**Text is not true just for being text:** `if ("abc")` is false. This table shows what each test makes of a variable
that holds the text on the left, or of the text itself in quotes:

| Value | `if (%x)` | `%x == true` | `%x == false` |
|---|---|---|---|
| `"True"`, `"true"` | yes | yes | no |
| `"False"` | no | no | yes |
| `"1"`, `"2"`, `"5"`, `"-1"`, `"1.0"`, `"0.5"` | yes | yes | no |
| `"0"` | no | no | yes |
| `"1abc"` | yes | no | no |
| `"abc"` | no | no | no |
| `""`, or never set | no | no | no |

`%x != true` is always the opposite of `%x == true`.

- **To ask whether a variable holds anything,** compare it with the empty text: `if (%name != "")`.
- **To compare, write two equal signs.** A single `=` inside an `if` changes the variable, and the `if` then reads the
  new value.

<details>
<summary>Details: numbers written without quotes, a single = in stock maps</summary>

- The table: [R, 1.000, 1.003r and 1.004]. A quoted text and a variable behave alike: `if ("abc")`, `if ("0")`,
  `if ("False")` and `$v = "abc"; if ($v)` are false.
- Never set and `""`, neither `== true` nor `== false`: [R, 1.003r and 1.000; the dot-operator variable also 1.004].
- Against `true` or `false`, quoted text and variables are read as on/off. Against a bare number (one typed without
  quotes), `true` counts as 1 [R, 1.000, 1.003r and 1.004].
- So a bare number behaves differently: `1 == true` is true, `5 == true` and `0 == true` are false, while `"5" == true`
  is true [R, the same three].
- Why: the engine compares quoted text and variables with the word `True` or `False` (any case) as on/off [E].
- `== 1` holds only for `"1"` and `"1.0"` among the numbers in the table [R, the same three].
- Stock `CTFstdLib.cs` compares with the empty text: `if (%color != "")` [S].
- A single `=` in a condition is not always "true": `if( missionObjective3.status = *IDSTR_OBJ_ACTIVE )` (stock
  `CA1.cs`, `CA2.cs`) writes the status, then reads the text `Active` as false, and its body never runs [S, read; not
  run].

</details>

#### Testing a flag

A flag is a variable that you set to `true` or `false`, for example to remember that a message was sent. **Test it with
`if (%x)` or `if (!%x)`, not with `%x == false`.** A flag that was never set is not `== false`, so that test would fail.

Stock `HA1.cs` makes a character speak only once with this form (`actorTalks()` is a function of that
script):

```
if(!$playerNum.attacked)
{   
    schedule("actorTalks($rebel.harabec, IDSTR_GEN_HAR11, \"GEN_HAR11.wav\");", randomInt(1,2));
    $playerNum.attacked = true; 
}
```

Or set the flag to `false` when the object is made; then `== false` holds too.

<details>
<summary>Evidence and details</summary>

- An empty or unset value (`%x = ""`, a `%local` or `$global` never set, a dot-operator variable never set) is false for
  `if` and true for `!`. After `%v.flag = false;` the flag is `== false` [R, 1.003r and 1.000; the dot-operator variable
  also 1.004].
- Stock tests its flags this way: `if(!$ME::Loaded)` (`editor.cs`), `if(!$playerNum.killed)` (`ce4.cs`) [S].
- An empty or unset value is also `== ""` and `== 0` [R, 1.000, 1.003r and 1.004]. So stock's `if (%vehicle != 0)` skips
  an empty `%vehicle` as `if (%vehicle)` does.

</details>

#### Comparing text and numbers

- **Two values that both look like numbers are compared as numbers.** `"5" == "5.0"` is true.
- **Otherwise they are compared as text, and capitals count.** `%name == "Bob"` works; `"guard" == "Guard"` is false.
- **With a bare number or arithmetic on one side, text becomes the number it starts with,** or 0 when it starts with
  none. Only the word `true` counts as 1. So `%name == 0` is true for any name that does not start with a number.
  Compare names with text.

| Test | Result | Why |
|---|---|---|
| `"1abc" == 1` | true | the text starts with 1 |
| `"abc" == 0` | true | no number at the start |
| `"1abc" == "1"` | false | both are text, and they differ |
| `"5" < "10"` | true | both look like numbers |
| `"0x10" == 16` | false | hexadecimal in text is not read |
| `"0" == ""` | false | the empty text is no number (read in the program, not run) |

**To compare number-like values as text,** add the same character to both: `"5" @ " " == "5.0" @ " "` is false.

<details>
<summary>Details: more results, and arithmetic on text</summary>

- Numbers against numbers, otherwise text with capitals counting: [R, 1.004].
- With a number literal or arithmetic on one side [R, 1.000, 1.003r and 1.004]: `"1abc" == 1`, `"abc" == 0`,
  `"5 " == 5`, `"1e3" == 1000`, `"+5" == 5`, `"-0" == 0` are true; `"0x10" == 16` is false.
- Arithmetic [R, the same three]: `"1abc" + 0` gives 1, `"abc" + 1` gives 1, `" 5" * 2` gives 10, `"1e3" + 0` gives
  1000.
- The exception is `true`/`True`, which arithmetic reads as 1 (`%x = true; %x + 1` is 2). The compound operators on a
  dot-operator variable read it as 0 (section 1.2) [R, 1.004, 1.003r and 1.000].
- Two quoted sides compare as numbers only when both look like numbers [R, 1.004, 1.003r and 1.000]. True:
  `"5" == "5.0"`, `"05" == "5"`, `"5" < "10"`. False: `" 5" == "5"`, `"1abc" == "1"`, `"abc" == ""`, `"b" < "a"`.
- `"0" == ""`: the empty text does not look like a number, so the two are compared as text and differ [E, 1.004; not
  run]. With a bare number on one side the empty text counts as 0. `strlen(%x) != 0` is the safe test for a text that
  may be `0` [R, 1.004 and 1.000].
- The same character added to both sides: [C; R, 1.004, 1.003r and 1.000].

</details>

#### What a command gives back

**Do not test a command's `False` to see whether it worked.** A command that has nothing to give back returns `False`
too, such as `order` and `setPilotId`. That is not a failure.

- A variable that was never set reads as the empty text.
- In a function written in script, an argument you leave out is not set, and extra ones are ignored. The game's own
  commands are different: always give them every argument they need
  ([Calls that end the game](#calls-that-end-the-game)).
- Dividing by zero gives `+INF`.

<details>
<summary>Evidence and details</summary>

- Engine commands return the strings `True` and `False`, and `False` when they have no return value [E; R, 1.003r and
  1.000].
- An unset variable: [R, 1.003r and 1.000]. Missing and extra arguments: [E]. Dividing by zero: [R, 1.004].

</details>

#### Computed numbers keep six digits

**The result of any arithmetic is kept as text of 6 significant digits,** counted from the first digit that is not 0. So
large numbers and long fractions lose their end. `1234567 + 0` becomes `1.23456e+06`.

- **A number typed in the script is cut the same way:** `%x = 12288.123456;` holds `12288.1`.
- **In quotes it keeps every digit** until arithmetic touches it: `%y = "12288.123456";`.

<details>
<summary>Details: cut or rounded, with examples, and positions</summary>

1.004 and 1.003r cut the number off after the sixth digit; retail 1.000 rounds it [R, 1.004, 1.003r and retail 1.000]:

| Expression | 1.004 and 1.003r | Retail 1.000 |
|---|---|---|
| `0.1 + 0.2` | `0.299999` | `0.3` |
| `(1 / 3) * 3` | `0.999999` | `1` |
| `999999.5 + 0` | `999999` | `1e+06` |
| `12.123456 + 0` | `12.1234` | `12.1235` |
| `floor(12288.99)` | `12288` | `12289` |

- In the last row the literal is already 6-digit text when `floor` gets it.
- More results [R, the same three]: `12288.123456 + 0` is `12288.1`, `4096.123456 + 0` is `4096.12`. 999,999 prints in
  full, `1234567 + 0` is `1.23456e+06`, `16777216 + 1` is `1.67772e+07`.
- After `%y = "12288.123456";`, `%y @ ""` keeps all the digits too, and `%y + 0` is `12288.1` [R, the same three].
- A position keeps more than the text: `setPosition(%m, 12288.5, 0.25, 100.125)` on a nav marker reads back exactly
  `12288.500000 0.250000 100.125000` [R, the same three].

</details>

#### Maths and text helpers

There are only a few:

| Command | What it gives |
|---|---|
| `floor(x)` | the whole number; `floor(-2.7)` is `-2` |
| `sqrt(x)` | the square root; never give it a negative number |
| `randomInt(min, max)` | a random whole number, both ends included |
| `randomFloat(...)` | a random number with a fraction |
| `strlen(s)` | the length of a text |
| `strAlign(width, side, s)` | the text made exactly `width` characters long; `side` is `left` or `right` |

**There is no rounding, abs, min, max, or search in a text.** `strAlign()` is the only command that cuts a piece out of
a text: it keeps the first `width` characters. For the rest, build your own from arithmetic or use a community function.

**Read the fold on community scripts before you use {GotLag?}'s `GLUtil.cs`.** Its `ReplaceString()` can run for ever, its
`strtok()` needs a repair, and its searches give wrong answers on retail 1.000.

<details>
<summary>Details: the helpers one by one</summary>

- `sqrt(x)` of a negative number: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 7.
- `randomInt` includes both ends [R, 1.003r and 1.000]. With `max` below `min` it always gives `min` [R, 1.004, 1.003r
  and 1.000].
- `strAlign(width, left|right, s)` cuts `s` to its first `width` characters, for `right` as for `left`. `l`/`r` work too.
  Width 0 gives `""`, a negative width the text unchanged [R, 1.004, 1.003r and 1.000].
- Its result holds exactly those characters: `strlen()`, `echo`, a log, `messageBox` and `say()` treat it as text of that
  length [R, 1.000 server, 1.003r client].
- `floor()` cuts a negative number toward zero: `floor(-2.7)` is `-2`, `floor(-0.5)` is `0` [R, 1.000].

</details>

<details>
<summary>Details: rounding, searching and splitting, from community scripts</summary>

- Rounding: Com. Sentinal's `round()` (whole numbers) and Gen. Raven's `roundTo2dec()` (two places, for numbers of zero
  or more) [C].
- Search, cut and split: {GotLag?}'s `GLUtil.cs` (`FindString`, `GrabChars`, `ReplaceString`, `strtok`) and Drake's
  `stringManager.cs` (`pickChar`, `strAlignR`) [C]. See the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 7.
- `convertSpaces(s)` (since 1.003 [E]) returns the text with an underscore for each space (a comment in Rock's
  `RocksServerAdmin.cs`) [C]. GLUtil's searches call it, so on retail 1.000 they give wrong answers.
- GLUtil's faults, read in its code [C]:
  - Its `abs()`, which `strtok()` needs, has no `return`. Copy it with one.
  - `ReplaceString()` is right only when both texts have the same length. **It never ends when the new text is empty or
    begins with the old one.**
  - The cutting functions turn every `_` into a space.

</details>

#### Limits that end the game

**Going over one of these can end the game or the server.** Stay well below them:

| What | Keep it |
|---|---|
| a text in quotes, or a `//` comment line | under 4,096 characters |
| an object's name | under 256 characters |
| the name of a variable | well under 4,000 characters |
| text given to `eval()`, which runs a text as script | well under 4,000 characters |
| text given to `schedule()`, which runs it later | under 768 characters |
| a function that calls itself, or functions that call each other | well under 200 calls deep |
| a line written with `echo()` or `dbecho()` | under about 500 characters |

The limit of `schedule()` text was read in the game's code, not tried in a run. Two more dangers are in section 1.6: a
syntax error in a long `eval()` text, and 24 `if` conditions in a row in `eval()` text.

<details>
<summary>Evidence and details</summary>

- Quoted texts, comment lines and object names of a script file: longer ones end the game [R, 1.004, under Wine] (the
  skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8).
- Depth of calls [R, 1.003r and 1.000, the same on both]: a script function calling itself returned at depth 200 and
  ended the server at depth 300 (exit code 0xC00000FD). It was counted from `onMissionLoad`, so a function that starts
  deeper has less room.
- On 1.004 a depth of 900 ended the server [R, 1.004]. The stack (the memory for calls in progress) is full before about
  250 nested calls, functions that call each other counted too [E, 1.004, an estimate from the code].
- `eval` text holding a string of 4,080 characters ran, and 4,096 ended the server. So did a variable name of 4,096
  characters; one of 4,083 was read back [R, 1.003r and 1.000]. Not known: which of the two is the limit of the text and
  which of the parser's line.
- A `schedule` text over 768 characters is written past its space, with or without an error in it [E, 1.004; not run].
- An `echo()` line of 1,500 characters ended a dedicated server, one of 1,000 did not [R, 1.004, under Wine] (the
  skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8).
- Not a limit in practice: a string of 16,777,216 characters still gives the right `strlen`, and a function of 256
  parameters runs [R, 1.003r and 1.000].

</details>

### 1.5 Not in this language

Look here when code that you know from another language, or from a later game with a similar one, gives an error.

| Not there | Use instead |
|---|---|
| `switch`/`case` | `if ... else if ...` |
| `do` | `while` |
| `?:` | `if ... else` |
| `/* */` | `//` on each line |
| `++%i`, `--%i` | `%i++`, `%i--` |
| `$=`, `!$=` | `==`, `!=` |
| `SPC`, `TAB`, `NL` | `@ " " @` between two texts |
| `%array[...]` as a real array | numbered names, section 1.3 |

Also missing: `new Class()`, `datablock`, `package`, class methods, and text functions beyond those in section 1.4.

**A `%local` outside every function cannot be seen inside a function.** Use a `$global` for a value that functions share.

<details>
<summary>Evidence and details</summary>

- The list of what is missing: [E].
- A `%x` at file scope (outside any function) *is* kept, in the global table, and is invisible inside functions [E].

</details>

#### Calling a function through a dot

**`%var1.var2(args)` calls the function `dot_op_var2(%var1, args)`.** The value before the dot becomes the first
argument. You must write that function yourself, or load a library that has it. Without it, the console prints
`dot_op_var2: Unknown command.` and the value is `False`.

It is not Torque's `%obj.method()`: no class is looked up, only that one function.

<details>
<summary>Details: where it works, and who uses it</summary>

- The rule: [R, 1.003r and retail 1.000, with and without mem.dll]. So `%obj.f()` calls `dot_op_f`.
- The value before the dot may be a `%local`, a `$global`, an array entry, a bare word, a number or another dot-operator
  variable. It is passed as text and need not be an object [R, the same].
- The call works wherever a call does: as a statement, in an assignment, a condition or an argument, nested, inside
  `eval` and `schedule` text. The name is not case-sensitive [R, the same].
- `%o.var2 = 5;` beside a `dot_op_var2` stays a variable, apart from the call [R, the same].
- No stock script uses it [S]. Two community libraries do [C]: {GotLag?}'s `GLUtil.cs`, which defines `dot_op_getName` (so
  its example `$x.getName()` gives a Herc's name), and Drake's `DUAL_newFunctions.cs`.
- The 1.004 exe holds the text `dot_op_%s` [E, the string only].

</details>

#### Names that belong to Starsiege Nova

Starsiege Nova is a community package of scripts for the game. **A script that uses one of its names needs Nova.** They
are `Nova::...`, `repath::append()`, `_(%value, %default)`, `addReplacementDirectory()`, `setVehicleDir()`,
`client::sendKeyInput()`, and the `$mod::` lines at the head of a mod's file.

<details>
<summary>Evidence and details</summary>

- The names belong to Nova's library `Nova_Lib.cs`, beta 0.6, and its add-on [C].

</details>

### 1.6 What happens on a syntax error

A syntax error is a line the game cannot read, such as one with a missing `;`. **It drops its statement and the rest of
the file.** The console prints one line:

```
<file> Line: N - SYNTAX ERROR.
```

What to do:

1. Look at line N and the lines just above it. The usual causes are a missing `;`, `)` or `}`.
2. Mend that one error and run the file again. The game reports only the first.
3. Let `cs_lint.py` read the file before you start the game.

What still works after an error:

- **Complete statements above the error run,** outside any function. A function above it exists.
- **The statement with the error is lost whole.** If the error is inside a function, the whole function is gone.
- **Everything below it in the file is lost,** with no further message. So one missing `;` near the top of a map script
  removes most of what the map does.

<details>
<summary>Details: things that are a syntax error, and one that is not</summary>

- What is lost: [R, 1.003r and 1.000]. `exec` reads the whole file and reports its syntax errors before it runs the first
  line. Then the complete top-level statements before the error run.
- The grammar (the rules by which the game reads a script) has no error rule, so the first syntax error ends the parse of
  the file or `eval()` text [E, retail 1.000].
- Each of these is a syntax error [R, 1.000]:
  - a trailing comma `echo("a", );`;
  - a bare `{ ... }` block at file scope;
  - `if (1 == 1);`;
  - a doubled `;;`;
  - an `else` with no `if` before it: `%i = 5; else if (%i < 9) {...}`, `if (1) { else {...} }`. `exec` still returns
    `True` for these. Gen. Powio's PowiUps `ItemStdLib.cs` v1.7.1 line 88 has the first of the two forms [C].
- `echo hello;` (no brackets) is no syntax error. It declares an object of class `echo` named `hello`, the console says
  `Unknown class echo`, no object is made, and the file goes on [R, 1.003r and 1.000].
- The older console form that the editor's `ted.vol` scripts write, `set X y` and `alias a "b"`, is a syntax error in an
  `exec`'d file [R, 1.004, 1.003r and 1.000]. Not run: the same typed at a console.

</details>

#### An error in `eval()` or `schedule()` text

`eval()` runs a text as script at once, `schedule()` some seconds later. An error in such a text prints
`<the text> Line: 1 - SYNTAX ERROR.`, and the script that called goes on.

**In a text of about 950 characters or more, a syntax error can crash the game.** This was read in the game's code, not
tried in a run. Keep long texts that your script puts together free of errors, or split them.

<details>
<summary>Evidence and details</summary>

- In `eval` text the caller goes on. In `schedule` text the error prints when the text runs [R, 1.003r and 1.000].
- The crash: that line goes into a buffer of 1,024 bytes with no length check, and the whole text is printed in it [E,
  stock 1.004 source, read; not run]. The runs (a short text with an error, a long one with none) [R, 1.003r and 1.000]
  agree with the reading.
- A `schedule` text stays under 768 characters, with or without an error: section 1.4, "Limits that end the game".

</details>

#### No more than 23 conditions in a row

**A row of `if ... else if ...` holds 23 conditions; the 24th is a syntax error.** The same goes for `if` inside `if`
inside `if`. In `eval()` text the 24th ended the server.

**Split a long row** into separate `if` blocks or into several functions. `cs_lint.py` reports the 24th.

<details>
<summary>Details: what was tried, and why the limit exists</summary>

- The limit: [R, 1.004 and 1.000]. The 24th condition of a chain `if ... else if ...`, and the 24th `if` nested in the
  others, prints `Line: N - SYNTAX ERROR.` on its line. An `else if` counts as one level deeper.
- In `eval()` text the same 24-condition chain ended the server (0xC0000005, no console line), where a plain syntax error
  in `eval()` text only prints [R, 1.004 and 1.000].
- 160 separate `if` blocks in one function load [R, 1.004 and 1.000].
- Tried with a two-part condition, `((%r.first == "water") && (%r.second == "wI"))`. Not run: a simpler condition, and a
  mix of chain and nesting.
- The M.I.B. map `DM_Elements.cs` splits its chain, with the comment "too many "if" checks triggers a scripting bug" [C].
- Why [E, retail 1.000]: the parser's tables equal, byte for byte, those built from Tribes' grammar (`gram.y`). So what
  parses in Tribes 1.x parses here as far as the grammar goes (the commands differ). Its state stack holds 150 entries
  where Tribes' holds 350, and a script nested or chained deeper than that does not parse.
- The exe holds a message `Parser stack overflow` [E], yet no run printed it [R, 1.000 and 1.004].

</details>

## 2. Kinds of script and their skeletons

A `.cs` file is plain text, but the game runs different files at different moments. Find your kind of script here first:
it decides where the file goes, what starts it, and which skeleton to copy. "Stock" means made by Dynamix and shipped
with the game.

| Kind | Where | Loaded by |
|---|---|---|
| Multiplayer map script | `multiplayer\<Map>.cs` next to `<Map>.mis` | the server when it loads the map |
| Game-type library | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | `exec()` from the map script |
| Campaign / training mission | `campaign\...\<Mission>.cs` | single-player mission start |
| Dedicated server config | `Server_*.cs` in the game folder | command line |
| Shell and data scripts | `scripts.vol`, `dat*.cs` | `console.cs` at start-up (section 2.0) |
| Key map | `keyMaps\*.cs` | the game itself, not a script line (below) |

- **A map script** is section 2.1, **a campaign mission** section 2.2, **a server's config** section 2.3.
- **A key map** says which key does what. The player's Options screen and the preferences box in play load it.
  `$client::InputConfig` names the one in use ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 4).
- **"The skill"** below is `starsiege-cs-scripting`. [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), [`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) and
  [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md) are pages of it.
- **Scripts do not create the map.** The `.mis` file beside the script holds it: a tree of objects made in the mission
  editor. A script refers to those objects by their path (section 3).

<details>
<summary>Evidence and details</summary>

- The table and the sentences about `.mis` files (a binary format) rest on the stock scripts and files [S].
- The key map named in `$client::InputConfig` is also run by the game itself at the main menu, right after
  `playerPrefs.cs` [R]. No script line runs a key map [E].

</details>

#### Other files the game runs or writes

You need these only to change one of the things named. Section 2.4 describes the last seven, from `autoexec.cs` down.

| File | Holds |
|---|---|
| `quickchat.cs` | `function QuickChat1()` … `QuickChat9()`, each one `say(...)` call |
| `deathmessages.cs` | the texts said when somebody is destroyed (names below) |
| `censor.cs` | `$censor::word0…`, lower case, longest form of a word first |
| `autoexec.cs` | the user's start-up file: `$Console::*` values, Dynamix's alt camera keys; it runs `defaultPrefs.cs` |
| `keyMaps\*.cs` | the key maps: `newActionMap(...)` / `editActionMap(...)`, then one `bindAction(...)` per key |
| `master.cs`, `motd.cs` | the master server lists (`$Inet::Master1…`) and the ping settings; the `$motd` text |
| `defaultPrefs.cs` | the Options screen's `$pref::*` and `$IRC::*` values; written by the game, run by `autoexec.cs` |
| `playerPrefs.cs` | the player's `$client::*` values; written by the game, run at each entry to the vehicle bay |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) client's default settings and its preset channels |
| `prefs133.cs` … `prefs333.cs` | seven presets of the detail sliders |

`deathmessages.cs` has three sets of globals. In a text, `%s` stands for a name:

- `$deathMessage::genericCount` and `generic0…`;
- `activeCount` and `active0…`, where the killer's `%s` comes first;
- `passiveCount` and `passive0…`, where the victim's comes first.

<details>
<summary>Evidence and details</summary>

- The files and what they hold: [S].
- The game runs one of the presets `prefs133.cs` … `prefs333.cs` by itself at a start with no `defaultPrefs.cs`: the
  exe does it, no script line.

</details>

### 2.0 The order scripts load in

**Everything a map script can call was loaded before it, in a fixed order.** You need this order when a function "does
not exist", when your change has no effect, or when you look for the definition that counts.

1. **The game starts.** It runs `console.cs`, which loads the general libraries, the data scripts (`dat*.cs`: vehicles,
   weapons) and the user's settings.
2. **A player opens the Create Game screen** and picks a map. A dedicated server has no such step.
3. **The mission loads.** `loadMission()` runs `missionStdLib.cs`, then your map's `.cs`, then loads the `.mis`.
4. **Players join and drop in** (their vehicle arrives on the map), and the game calls your callbacks.
5. **The mission editor,** when the game was started for it, loads scripts of its own.

The rules that follow from this come first; each step is described after them.

<details>
<summary>Evidence and details</summary>

The order was read from the stock scripts themselves (`console.cs`, `datLoad.cs`, `stdlib.cs`, `server.cs`) and matched
against the `console.log` of a real session [S; R, 1.004].

</details>

#### A later definition replaces an earlier one

When two files define the same function, the one that ran last counts. In load order:

1. `stdlib.cs`
2. `missionStdLib.cs`
3. `multiplayerStdLib.cs`
4. `DMstdLib.cs` or `CTFstdLib.cs`
5. the map's own functions, because a map runs its libraries first and defines its own after them

#### A map has only what its `exec()` tree loads

The `exec()` tree is the map script, the files it runs with `exec()`, and the files those run.

- **Every map has two libraries without asking:** `stdlib.cs` and `missionStdLib.cs`.
- **Every other library must be run** by the map, or by a file the map runs: `multiplayerStdLib.cs`, `DMstdLib.cs`,
  `CTFstdLib.cs`, and the community's game-type libraries such as `KOTHstdLib.cs`.
- **A function from outside the tree is there only by luck.** An earlier map may have left it defined, because functions
  survive a mission change.
- **A syntax error cuts a file short.** The function or block that holds the error is not defined, nor is anything below
  it (section 1.6).

Before you say where a function comes from, follow the tree. The checker `cs_lint.py` warns on a call, or a scoreboard
column, that lies outside it.

<details>
<summary>Evidence and details</summary>

- The load order, and `stdlib.cs` loaded once at start-up by `console.cs`, `missionStdLib.cs` for every map by stock
  `loadMission()`: [S].
- More community libraries loaded only by `exec()`: `NASHERCstdLib.cs`, `OVStdLib.cs`, `Harvest_StdLib.cs`.
- A function left over from an earlier map, and a file cut short at its first syntax error: [R, 1.003r and 1.000].

</details>

#### A map's prefix says what the map is meant for

The letters before the first `_` usually name the game type, and so the library the map is built on: `DM_`, `CTF_`,
`C&D_` (Command & Destroy), `RACE_`, `OV_`, `DUEL_`, `CNH_`, `CVH_`, `H&S_`, `FTAG_`, `PB_`, `KOTH_` and others.
Sometimes they name the clan, league or server the map was made for (`SSL_`, `DOE_`, `IHI_`).

<details>
<summary>Evidence and details</summary>

The maps say it in their own words, in `setGameInfo("... GAME TYPE: ...")`, in their head comments and in their welcome
line [C].

</details>

#### Step 1: the game starts

The game runs one script by itself, `exec("console.cs");`. That file runs all the others:

1. It reads the command line: `-me` for the mission editor, `-s <prefs file>` for a dedicated server,
   `+connect <address>` to join a server.
2. It loads the string tables (`*.strings.cs`), where every `IDSTR_...` tag comes from.
3. It sets the folders the game searches for files (`repath.cs`), then loads `stdlib.cs`, once for the whole session.
4. It opens the volumes (`.vol` files, which hold many files in one).
5. It runs `master.cs`, then `datLoad.cs`. That runs the data scripts, then `autoexec.cs`, the user's start-up file.
6. It ends in the dedicated server's file and `server.cs`, or in the player's own part of the game.

What this means for your scripts:

- **A server's own `$pref::` settings go in its server file,** the packet rate and size among them. `autoexec.cs` runs
  `defaultPrefs.cs` on a dedicated server too, and a value there replaces an earlier one. The server file runs last.
- **Set the value you want; do not read a `$` name to learn the game's default.** Most settings that no script sets read
  empty.
- **Keep your `.mis` and `.cs` loose, not in a volume.** Whether a map plays out of a volume is in doubt, and was not
  tried in a run.
- **A changed `repath.cs` counts from the next start** of the game, because only `console.cs` runs it.

<details>
<summary>Details: the command line and its variables</summary>

- `$cargv1` holds the first argument: `-me` mission editor, `-s <prefs file>` dedicated server, `+connect <address>`
  [S].
- `$cargc` is the count of command-line words, the exe's name included. `console.cs` tests `if ($cargc > 2)` before it
  reads `$cargv1`, `$cargv2`, and `$cargc == 4` for a password [S].
- `-s` sets `$CmdLineServer = true;` and `$CmdLineServerPrefs` [S].
- `+connect` sets `$CmdLineJoin = true;`, `$CmdLineJoinAddr` and `$CmdLineJoinPassword` [S]. The main menu reads them
  [E].
- With no `-s` (and no `dbstarsiege.ilc` or `rbstarsiege.ilc` file) it runs `verifyCDRomInDrive();` and sets
  `$playOldRecording = true;` [S].

</details>

<details>
<summary>Details: every file of the start-up, in order</summary>

`exec("console.cs");` is the only script the exe names itself. `console.cs` then runs, in this order [S; R, 1.004]:

1. After the command line: `3DHardwareCard.cs`, `keyboardSetup.cs`.
2. The string tables: `editor.strings.cs`, `darkstar.strings.cs`, `gui.strings.cs`, `addendum.strings.cs`,
   `esf.strings.cs`, `commonEditor.strings.cs`, `mission.strings.cs`, `sim.strings.cs`, `itag.strings.cs`,
   `sfx.strings.cs`, `action.strings.cs`, `multiplayer.strings.cs`.
3. `show.cs`, `deathMessages.cs`, `censor.cs`, `squadActions.cs`, `cdAudioTracks.cs` (1.004 lines 68-72).
4. `exec(repath);` (the search folders: next fold).
5. `exec(stdlib);`. `stdlib.cs` holds `loadMission()`, which loads **every** mission, plus `kick`, `guiLoad`,
   `loadPlayerPref`, `loadServerPref` and the editor helpers.
6. The canvas, `sound.cs` and `quickchat.cs`, not on a dedicated server.
7. The volumes: `patch.vol` if present, `Darkstar.vol`, `Editor.vol`, `gameObjects.vol`, `shell.vol`, then
   `Missions.vol` if present (1.004 line 140).
8. The splash screen, not on a dedicated server. On a client the engine runs `defaultPrefs.cs` once here [R, 1.004,
   1.003r and 1.000 clients].
9. `regOk(...)` (its own fold below), then `master.cs` (1.004 line 177), then `$pref::PacketRate = 10;` (1.004 line
   182).
10. `exec("datLoad.cs");`. It runs the data scripts `datProjectile`, `datWeapon`, `datTurret`, `datSensor`,
    `datReactor`, `datShield`, `datEngine`, `datIntMounts`, `datArmor` and `datVehicle`, which execs each `datHerc_*`,
    `datTank_*`, ... file. Then come `exec("autoexec.cs");`, `datFormation.cs` and `datIRC.cs`.
11. On a dedicated server `exec(<prefs file>)` (1.004 line 202) and `exec("server.cs")`. On a client `easyCamera.cs`,
    `actionTable.cs`, the client delegate, and an empty `function setAllowedItems() {}`.

**A `Missions.vol` of a mod** would be opened with no script changed [S, read, not run]. That a map plays out of a volume
is in doubt (PlagueDog) [C; not run].

In 1.004 the Single Player button runs `datLoad.cs` again, and with it `autoexec.cs` and `defaultPrefs.cs` [E, 1.004].

</details>

<details>
<summary>Details: the folders the game searches (repath.cs)</summary>

- Stock `repath.cs` sets `$basePath` to `".;keymaps;faces;scripts;vehicles;logos;movies;sounds"` [S].
- When `$CDROM_drive` is not empty, it adds the CD's `data\\movies`, `faces`, `logos`, `sounds`. `getCDRomDrive();` sets
  that global earlier in `console.cs` [S].
- Only `console.cs` runs it, so a changed `repath.cs` counts from the next start [S].
- The community's SSP 7-1-2021 server package adds `exec( "nocd.cs" );` at this place. Its `noCD3()` and `noCD4()` set
  `$Gui::MainMenuTab` before they load the main menu, which then opens on that tab: `142003` is `IDMMT_SP`,
  "single-player", and `142002` is `IDMMT_MP`, "multi-player" (stock `gui.strings.cs`) [C].

</details>

<details>
<summary>Details: which preferences win, and what an unset setting reads</summary>

- On a dedicated server `autoexec.cs` runs `defaultPrefs.cs` after `master.cs` and the packet-rate line, and before the
  server file. So a value `defaultPrefs.cs` holds replaces theirs, and the server file replaces both [S; R, 1.004
  server].
- A fresh `defaultPrefs.cs` sets `$pref::PacketRate = "";`. The engine reads that as its default, 10 [E, 1.004].
- **Reading a setting shows no default** [R, 1.000 server, nobody joined]. 197 names that the exe reads and no script
  sets were read at a map's top level and in `onMissionLoad()`:
  - 172 were empty, switches such as `$client::autoDrop`, `$server::dynamix` and `$server::wonnet` among them;
  - 17 held what `defaultPrefs.cs` sets;
  - 8 were set by the exe: `$OpenGL::ET`, `FogEnd`, `FogStart`, `HSL`, `LMDL`, `TexDL` read `0`,
    `$pref::OpenGL::DontBuildMipMaps` read `True` and `$pref::OpenGL::NoMipmapping` read `False` (section 2.4).
- Not run: a client's start-up values.

</details>

#### A game folder that was copied crashes after a few minutes

**A game that was copied to a computer, not installed there, crashes 4 to 7 minutes after its start.** The cause is one
line of `console.cs`, `regOk(...)`, which looks for an entry the installer writes in the Windows registry.

- **The sign to look for:** `$Version` reads `V.001.004r` in place of `V 001.004r`, with a full stop as its second
  character.
- **The community's cure:** comment that line out, with `//` in front of it, in a loose copy of `console.cs`. How a loose
  copy is used: [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md).
- **Never call `regOk()` in a script of your own** to read the registry: it is the call that brings the crash (the
  skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8).

<details>
<summary>Evidence and details</summary>

- The line is `regOk("/HKEY_LOCAL_MACHINE/Software/Dynamix/Starsiege", "PATH");`, between the splash screen and
  `master.cs`. Stock 1.004's `console.cs`, in `scripts.vol` as installed, calls it live [S].
- With the entry missing the game crashes 240 to 419 seconds after the start, and `$Version` has the full stop. `regOk`
  returns `"true"` either way [E, the code of retail 1.000, 1.003 and 1.004].
- The community's fix comments the line out, under `// "5-Min" & Portable Crash Fix` (the SSP distribution of 1.004, its
  `console.cs`) [C]. That removes both effects [E].
- `regOk(path, tag)` and `regEqual(path, tag, value)` read the registry path and value name the script gives [E, stock
  1.004 source], which is why a script must not call `regOk`. `regEqual` has no such effect [E].

</details>

#### Step 2: the Create Game screen

This step happens only when a player hosts a game. The screen runs `defaultVehicles.cs`, `serverPrefs.cs` and
`playerPrefs.cs`. When the player picks a map it does more:

1. It deletes every `$server::` value, writes its own settings back and saves them to `serverPrefs.cs`.
2. It runs your `<map>.cs` once, with the libraries that file runs.
3. It calls `setDefaultMissionItems()` and `setDefaultMissionOptions()`.

- **The lines outside any function run here already,** before the mission is loaded. They run again when it loads.
- **Only this screen calls those two functions.** On a dedicated server they never run, and the server's config counts.

What the team switches do on this screen is in section 2.1.

<details>
<summary>Evidence and details</summary>

- When a map is picked, the screen also sets `$server::AllowDeathmatch` and `$server::AllowTeamPlay` true, and blanks
  `setDefaultMissionItems()` and `setDefaultMissionOptions()` before it runs the map. This whole step: [E, retail 1.000
  and 1.004].
- `loadMission()` does not call `setDefaultMissionOptions()`: on a dedicated server the config's values count [S].

</details>

#### Step 3: the mission loads

`loadMission($server::Mission)` loads every mission. The Create Game screen calls it, or `server.cs` on a dedicated
server. In order, it:

1. deletes the last map's objects (`MissionGroup` and `MissionCleanup`) and its `vehicle::`, `structure::`, `turret::`
   and `trigger::` callbacks;
2. runs `missionStdLib.cs`: default pilots, default callbacks and helpers;
3. calls `setAllowedItems()` (1.004 does; retail 1.000 does not);
4. **runs your `<map>.cs`,** which runs its libraries;
5. loads the objects of `<map>.mis` into `MissionGroup`;
6. calls `onMissionPreLoad()`, `initScoreBoard()` and `onMissionLoad()`.

**A server's team mode is fixed when the server is created.** That is once, before the first map loads. Changing
`$server::TeamPlay` or the team switches later, by a map, the console or a mission change, alters nothing in the game:
not the team mode, the allowed teams, who is hostile to whom, or the drop groups.

The stock libraries do read `$server::TeamPlay` again each time they run, for the rules text, the scoreboard and team
kills. So after such a change those can disagree with the game.

<details>
<summary>Evidence and details</summary>

- The order inside `loadMission()` (`stdlib.cs`): `exec("missionStdLib.cs")`, which execs `squadActions.cs`;
  `setAllowedItems()`; `exec(<map>.cs)`, which execs `multiplayerStdLib.cs` and `DMstdLib.cs` or `CTFstdLib.cs`, or its
  own libraries; `loadObject("MissionGroup", <map>.mis)`; `onMissionPreLoad()`; `initScoreBoard()`; `onMissionLoad()`
  [S].
- `setAllowedItems()` is called in 1.004; retail 1.000's `loadMission()` has no such call [S].
- On a dedicated server `server.cs` calls `loadMission()` after `newServer(); focusServer(); initializeServer();` and the
  network delegate [S].
- `newObject(serverDelegate, ESCSDelegate, ...)` in `server.cs` creates the server. The engine reads `$server::TeamPlay`
  and `$server::AllowTeam<Colour>` there, once per server. The stock libraries read `$server::TeamPlay` again for the
  rules text, the scoreboard and team kills [E, retail 1.000 and 1.004; S, `DMstdLib.cs`, `multiplayerStdLib.cs`].

</details>

#### Step 4: players join and drop in

Joining a server and arriving on the map are two moments. With one player, the calls come in this order:

1. `onMissionLoad()`, when the mission has loaded.
2. `player::onAdd()`, when the player joins; `motd.cs` runs at a join too.
3. `onMissionStart()`, when the first player presses JOIN GAME in the wait room (the screen between joining and playing).
4. `vehicle::onAdd()` for that player's vehicle, at the same moment.
5. `player::onRemove()`, when the player leaves, then `vehicle::onDestroyed()` for their vehicle. The destroyer it
   names is the last one who hit the vehicle, or the vehicle itself when nobody had (section 4,
   [a player who leaves](#a-player-who-leaves)).
6. `onMissionEnd()`, when the mission ends.

`vehicle::onAdd()` is not for players only: it runs for each vehicle that appears.

<details>
<summary>Evidence and details</summary>

- The order with one client, with `onMissionStart()` and the player's `vehicle::onAdd()` in the same tick (one step of
  the game's clock): [R, 1.003r and 1.000].
- On a dedicated server the map's top level runs once per mission load [R, 1.003r and 1.000].

</details>

#### Step 5: the mission editor

The editor starts with the argument `-me`. You need this part only to change the editor itself. **Run the editor only on
a local, passworded server, and not with the campaign or the vehicle lab.**

Stock `editor.cs` loads the editor's own scripts, and then `editorconfig.cs`, the file for your own settings:

- **A `$ME::` line in `editorconfig.cs` stands.** Those are the mission editor's values.
- **A `$TED::` line there is reset.** Those are the terrain editor's values, and the function `ted()` sets them
  afterwards. A way round it, not tried, is in the second fold below.
- **Copy the stock `editorconfig.cs` before you change it.** A loose one replaces it, and it holds the editor's T, G and
  B keys (select, deselect, smooth while held).

<details>
<summary>Evidence and details</summary>

- The advice on where to run the editor: [S, Mission Editor readme].
- Stock `editor.cs` sets `$Server::timeLimit = 0` when the editor first loads. It runs `move.cs`, `med.cs`, `ted.cs`,
  `terrains.cs` (the terrain generator's styles), `RegisterObjects.cs`, then `editorconfig.cs` ("do here to allow
  overriding of ted/med variables") [S].
- Editor-only commands: `LS::Editor(simCanvas)` (the landscape editor), `LS::ApplyTextures()` (blends tile materials)
  [S; Mission Editor readme].

</details>

<details>
<summary>Details: the terrain editor's $TED:: values, ted() and the options box</summary>

- The terrain editor opens with F4, its options box with O. Its values are set and passed to the editor by `ted()`, which
  `editor.cs`'s `ME::init()` calls after `editorconfig.cs`, at the editor's first load [S].
- Stock calls `ted()` in only one other place, the mission editor's "Run TED" entry (`winMissionEditor.cs`:
  `"Ted(simCanvas);"`). F4's `MEShowTed()` (`editor.cs`) does not call it [S].
- `ted.cs`'s definition, executed after `stdlib.cs`'s, is the one in effect: `$TED::pinMaxVal` 12, the `...DisplayFill`
  values false, `$TED::terrainExt` `"ted"`, no `$SimTerrain::InteriorMask` line [S].
- **A `ted()` of your own** defined in `editorconfig.cs` would be the one called. That is a reading of the order; no
  script of the corpus (the collected stock and community scripts) does it. To try it, copy the stock file and add
  `ted()` at its end [S].
- The options box's fields by name (Mission Editor readme):

  | Field | Global |
  |---|---|
  | Height Adjust | `$TED::adjustVal` |
  | Height Set | `$TED::heightVal` |
  | Scale Factor | `$TED::scaleVal` |
  | Pin Detail Min/Max | `$TED::pinDetailVal`/`$TED::pinMaxVal` |
  | Smooth Adjust | `$TED::smoothVal` |
  | Flag Mask | `$TED::flag*` |
  | Paste Mode | `$TED::pasteHeight`/`pasteMaterial` |
  | Brush | `$TED::brushSnap`/`brushFeather` |
  | Display Options | `$TED::selection*`/`hilight*`/`shadow*`/`blockDisplayOutline` |

- `MEHideOptions()` calls `Ted::GetConsoleOptions()` as the box shuts, which reads the values back [S; the names it reads
  E].
- `$TED::success` is set by each `Ted::` query and tested after it. `$TED::currPath` is the folder `newmission.cs` names
  a new mission's files in. No map, server or client script of the corpus uses a `$TED::` value [S, C]
  (the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9).

</details>

### 2.1 Multiplayer map script

This is the script for a map that several people play: deathmatch, team deathmatch, capture the flag. Copy the skeleton,
save it as `multiplayer\<Map>.cs` with the same name as your `<Map>.mis`, and change one thing at a time.
[`GETTING_STARTED.md`](GETTING_STARTED.md) goes through a first map script step by step.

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

- **The two `exec()` lines stay.** They bring in the rules, the scoreboard and the pads (places on the map that
  repair or reload a vehicle). For capture the flag
  the second one names `CTFstdLib.cs`.
- **`setDefaultMissionOptions()`** is for games hosted from the Create Game screen.
- **`onMissionStart()`** runs when the first player drops in, **`onMissionLoad()`** when the map has loaded.
- **`missionStdLib.cs` needs no `exec()`.** The game loads it before your map. It holds the ambient sounds, default
  callbacks, and helpers for nav markers (the points shown on the player's display) and for the log.

<details>
<summary>Evidence and details</summary>

The skeleton and what `missionStdLib.cs` holds are from the stock maps and libraries [S].

</details>

#### Pad times: what the rules text shows

**Pad times set in `onMissionStart()`, as above, reach the pads but not the rules text.** The library writes that text
earlier, while the times are still 40 and 70. So the players read 40 and 70, and the pads use 45 and 90. (Read from
the order of the stock scripts, not tried in a run.)

To show your own times, set the two globals under the `exec()` lines, outside any function, and write the text again:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
$padWaitTime = 45;
$zenWaitTime = 90;
setRules();
```

<details>
<summary>Evidence and details</summary>

`DMstdLib.cs` and `CTFstdLib.cs` call `setRules()` as they are `exec`'d, when `$padWaitTime` and `$zenWaitTime` still
hold `multiplayerStdLib.cs`'s 40 and 70. Stock `DM_Impact.cs` and others therefore show those times and use 45 and 90 [S,
read from the order; not run].

</details>

#### Start a map from Dynamix's templates

Dynamix shipped two skeletons of its own, `DM_Template.cs` and `CTF_Template.cs`, on the retail 1.02 disc. For a
deathmatch map, or a team deathmatch map with four teams, the script needs no more than a new name for `DM_Template.cs`.

- **`DM_Template.cs`** is nearly the skeleton above. In the `.mis`, every deathmatch map must have a
  `DropPointGroup` (the places where players arrive), and every team map at least 2 teams.
- **`CTF_Template.cs`** sets the values of a flag game first, and calls `initGlobalVars()` in `onMissionStart()`.
  **As shipped it greys every team box on the Create Game screen:** set `disableTeam<Colour>` false for each team you
  use.
- **AI in a capture-the-flag map:** each AI's death lowers its team's player count and can hide the flag. This was read
  in the script, not run (the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5, "Capture the flag").

<details>
<summary>Evidence and details</summary>

- The author of both is "Youth in Asia". They are in `EXTRAS\EDITOR\DOCO`, beside `STDLIBIN.DOC`, which says a DM or
  4-team TDM map needs only `DM_Template.cs` renamed [S].
- **`DM_Template.cs`** is the skeleton without the `logStandardMissionStart();` line and the four pad values
  (`$healRate` ... `$zenWaitTime`), with the ambient sound lines commented out to pick one [S]. Its comments:
  - `$server::AllowDeathmatch` and `$server::AllowTeamPlay` "Do not edit this line!!!", the two `exec()` lines likewise;
  - "All DM's must include DropPointGroup", "All TDM's must include at least 2 teams", "For straight DM's, everyone is
    red".
- The engine puts every new player on Red when team play is off [E, retail 1.000 and 1.004]. `DMstdLib.cs`'s
  `vehicle::onAdd` sets it again ("shouldn't have to do this, but oh well") [S].
- **`CTF_Template.cs`** sets `$maxFlagCount` (4), `$flagValue` (5), `$carrierValue` (2), `$killPoints` (1),
  `$deathPoints` (1) and `$flagTime` (240) before its `exec()` lines [S].
- Its `setDefaultMissionOptions()` sets [S]:
  - `$server::TeamPlay = true`, `AllowDeathmatch = false`, `AllowTeamPlay = true` ("Do not edit this line!");
  - all four `AllowTeam<Colour>` true ("allow the client to allow/disallow a given team colour");
  - all four `disableTeam<Colour>` true ("allow the server to allow/disallow a given team color").
- Its `onMissionStart()` calls `initGlobalVars()`, which is `CTFstdLib.cs`'s, before the sound line [S].
- The greyed team boxes: [E, retail 1.000 and 1.004]. The AI deaths in `CTFstdLib.cs`: [S, read; not run].

</details>

#### Team play or deathmatch

**`$server::TeamPlay` is the mode played.** The game reads it once, when the server is created: from the Create Game
screen's choice for a hosted game, from the config for a dedicated server.

**`$server::AllowDeathmatch` and `$server::AllowTeamPlay` only fill a list,** the game types a host can pick on the
Create Game screen. A dedicated server never reads them.

- The list shows Deathmatch when `AllowDeathmatch` is true or `AllowTeamPlay` false.
- The list shows Team Play when `AllowTeamPlay` is true.
- **A map with no deathmatch drop points** sets `AllowDeathmatch` false.

<details>
<summary>Evidence and details</summary>

- When each value is read, and by what: [E, retail 1.000 and 1.004]. The stock libraries read `$server::TeamPlay` again
  for the rules, the scoreboard and team kills (section 2.0) [S].
- `DM_Template.cs` keeps both `true` so a host may start it either way [S].
- Why a team-only map sets `AllowDeathmatch` false: "reds would be dropped on 1 base", `TDM_Balance_of_Power.cs` [C].

</details>

#### The team switches

There are two switches for each colour (`Red`, `Blue`, `Yellow`, `Purple`), and different parts of the game read them:

| Switch | Read by |
|---|---|
| `$server::AllowTeam<Colour>` | the server; on a dedicated server it alone decides which teams play; true by default |
| `$server::disableTeam<Colour>` | the Create Game screen only; it greys that team's box |

**So set both:**

| | `AllowTeam<Colour>` | `disableTeam<Colour>` |
|---|---|---|
| a team that plays | true | false |
| a team left out | false | true |

With both true for one colour, that team is out in a hosted game and in on a dedicated server.

Which team a new player gets:

- **Team play on:** the allowed team with the fewest players (when equal: Yellow, Blue, Red, Purple).
- **Team play off:** every new player is Red, and all are hostile to all.

<details>
<summary>Evidence and details</summary>

- **`AllowTeam<Colour>` alone is not enough on the Create Game screen.** Picking a game type there ticks all four boxes
  again, so after that only `disableTeam<Colour>` keeps a team out. At Start the screen writes each `AllowTeam<Colour>`
  as box enabled and ticked [E, retail 1.000 and 1.004].
- 9 of the 24 stock maps set both: the six CTF maps, `DM_City_on_the_Edge.cs`, `Starsiege_Football.cs` and
  `WAR_Martian_Standoff.cs` [S].
- Which switch each side reads, both true for one colour, and the team a new player gets: [E, retail 1.000 and 1.004].

</details>

#### What the libraries already do for you

The libraries define `player::onAdd()`, `vehicle::onAdd()`, `vehicle::onDestroyed()`, `vehicle::onAttacked()`,
`setRules()`, `initScoreBoard()` and the pad triggers. You write one of them only when you want something more.

**A callback keeps the name the game gave it.** The game calls `player::onAdd()` and `vehicle::onDestroyed()` by exactly
those names.

#### Changing a callback: copy it, then add

**Defining a callback again throws away the definition of every file before it.** With it go death messages, scoring,
the handling of team kills, and whatever a library had added. So:

1. Find the last file, in load order, that defines the function. `cs_read.py` prints that order, and each function that
   replaces an earlier one.
2. Copy the whole function from that file into your map.
3. Write a comment over the copy that says where it is from. Leave the copy's own comments in.
4. Leave a blank line, then add your own lines at the end.

What the function did before then still works.

**What `vehicle::onDestroyed()` of the libraries amounts to:**

- it calls `vehicle::onDestroyedLog(%destroyed, %destroyer)`;
- it says the death message, `say(0, 0, getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer)))`, when
  that message is not empty;
- in team play it calls `antiTeamKill(%destroyer)` for a team kill.

<details>
<summary>Evidence and details</summary>

- The load order here is `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, a server's or a mod's library, the
  map script. `missionStdLib.cs`'s mission-log calls are lost with the rest: 23 of the 24 stock maps with an
  `onMissionLoad()` of their own leave its `logStandardMissionStart();` out [S].
- `cs_lint.py` warns on a callback that calls none of what the earlier definition calls, unless the map calls it
  elsewhere. Where only a mission-log call is left out, it warns with `--strict`.
- The texts of `deathMessages.cs` are still said in a copy because it keeps the `getFancyDeathMessage()` lines.
- **Stock does it this way.** `DMstdLib.cs`'s `vehicle::onDestroyed()` has `// left over from missionStdLib.cs` over the
  `vehicle::onDestroyedLog()` call. Under `// enforce the rules` it has the team-kill check that `multiplayerStdLib.cs`'s
  definition before it consists of [S].
- **So do community scripts** [C]:
  - `StatStdLib.cs` writes `// left over from DMstdLib.cs` over its copy, `OCC_Alpha_Construct.cs` and six more files
    `// Taken from DMStdLib.cs`.
  - Rock's `RocksDMlib.cs` is stock `DMstdLib.cs`'s `vehicle::onDestroyed()` plus one last line,
    `RocksVehicleOnDestroyed(%destroyed, %destroyer);`.
  - Gen. Raven's `Artificial_Intelligence_01.cs`, STEALTH and William's `Test_DM_on_the_Edge.cs` and `StatStdLib.cs` are
    the same body with their own lines after it.

</details>

#### A copy of vehicle::onAdd() also runs for AI

**In team play, lines added to a copy of `DMstdLib.cs`'s `vehicle::onAdd()` run for AI too.** In deathmatch they run for
players only. If your lines are meant for players, test the player ID again before them, as the library itself does:

```
%player = playerManager::vehicleIdToPlayerNum(%this);
if(%player == 0)  // that's the server
   return;
```

The number is 0 for an AI's vehicle.

<details>
<summary>Evidence and details</summary>

The library's function returns for an AI only when `$server::TeamPlay` is not true. The three lines are `DMstdLib.cs`'s
own, from inside that test [S].

</details>

### 2.2 Campaign mission

A campaign mission is for one player, with a briefing before it and a debriefing after it. You need this section when you
write a mission of your own or change a stock one.

A mission script does two things. It declares the texts of the briefing. And it drives the mission from callbacks and
from functions that `schedule()` runs again and again to look at how things stand (polling loops).

#### A small mission to copy

The player must destroy one enemy. The names in the paths are examples: your `.mis` must hold an enemy vehicle called
`lead` in the group `enemies`, a path `patrol1` in the group `paths`, and a drop point (where the player arrives). Do not
place a vehicle for the player: no stock `.mis` holds one.

The mission needs a campaign folder to be started from: section 7.1, "A campaign of your own".

```
// what the briefing shows
MissionBriefInfo missionData
{
   title = "First Patrol";
   planet = *IDSTR_PLANET_MARS;        // never leave this line out
   shortDesc = "Destroy the patrol leader.";
   longDescRichText = "One enemy guards this valley. Destroy it.";
   successDescRichText = "The valley is ours.";
   failDescRichText = "The patrol is still there.";
   nextMission = "";                   // the next mission's file name without .cs; empty in the last mission
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Destroy the patrol leader";
   longTxt = "Find the patrol leader and destroy it.";
};

function player::onAdd(%this) { $playerNum = %this; }      // the player ID

function vehicle::onAdd(%this)
{
   if (%this == playerManager::playerNumToVehicleId($playerNum))
      $playerNum.id = %this;                               // the player's vehicle ID
}

function onMissionStart()              // runs first: the sides, the music, every flag back to its start
{
   $missionWon = false;
   setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);
   setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);
}

function onSPClientInit()              // single player: set up actors here
{
   $playerNum.missionFailed = false;
   $enemy = getObjectId("MissionGroup/enemies/lead");
   order($enemy, Guard, "MissionGroup/paths/patrol1");
}

function vehicle::onDestroyed(%this, %who)
{
   if (%this == $playerNum.id)
      $playerNum.missionFailed = true; // a flag for your own code; the game does not read it
   if (%this == $enemy && !$missionWon)
      win();
}

function win()
{
   $missionWon = true;
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 5.0);
}
```

This skeleton is put together from the forms described below. It passes the checker, and it has not been run in the game.
It takes the player to be on the Yellow team and the enemy on the Red one; the enemy's team is set in the `.mis`.

It gives the player no reward for the win ("How a mission ends", below).

#### How it differs from a multiplayer map

These points hold for the stock campaign missions:

- **They run no libraries.** What is loaded is `stdlib.cs`, `missionStdLib.cs` and the mission. So there is no
  scoreboard, no death message and no code for a player's arrival.
- **There is no body to copy** when you write `vehicle::onDestroyed()`: `missionStdLib.cs` has none, not even an empty
  one.
- **They set up their actors in `onSPClientInit()`,** not in `onMissionLoad()`. (Actors are the vehicles that play a
  part.)
- **There is one player,** so nothing loops over the players.
- **They end by `forceToDebrief()`,** not by `missionEndConditionMet()`.

<details>
<summary>Evidence and details</summary>

These statements compare the 35 stock campaign missions with the 24 stock maps [S].

- No campaign mission calls `exec()`. `loadMission()` runs for it too, and deletes `onSPClientInit` with the other
  callbacks.
- Each callback is the mission's own or `missionStdLib.cs`'s empty one. 26 of the 35 have a plain
  `vehicle::onDestroyed()`, which replaces nothing.
- The library's `vehicle::onDestroyedLog()`, which writes a kill to the mission log, is called by none of them.
- None defines `onMissionLoad()`, and none loops over `playerManager::getPlayerCount()`.

</details>

#### The brief block

`MissionBriefInfo` holds the texts of the briefing and of the debriefing. **Give every mission this block, with its
`planet`:** without the block the campaign screens end the game. (That is a reading of the game's code, not tried in a
run.)

- **A text is plain text in quotes, or a tag.** A tag such as `*IDSTR_HA2_TITLE` is a name for a text kept in a
  `*.strings.cs` file; stock missions use tags.
- **`nextMission` is the next mission's file name without the `.cs`.** The last mission of a campaign has the empty text.
- **A mission's name is not always written in capitals.** Stock has `HA1` but `ha2`, and `==` tells `ha2` from `HA2`. A
  script that asks which mission runs should allow for both: a proposal, with its line in the second fold.

<details>
<summary>Details: the block with tags, and its other fields</summary>

The two blocks as stock missions write them, with `XX` for the mission's name [S]:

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
```

- Other `MissionBriefInfo` fields seen in stock missions: `campaign`, `dateOnMissionEnd`, `media`, `location`,
  `successWavFile`, `soundvol`, and the scenes to show: `endCinematicRec`, `endCinematicSmk`, `preDebriefRec` (section
  7.1, "Films and recordings of a campaign") [S].
- All 34 playable stock missions have the block with its `planet` [S]. That the campaign screens end the game without the
  block: [E, 1.004; not run]. Stock's nine planet tags: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.
- Plain text where stock has a tag: `title = "Convergence";`, dun_Starscaper's Post-Prometheus campaign. Objectives
  likewise: `shortTxt = "Find patrol"; longTxt = "Go to Nav Alpha and look for the patrol.";`, Post-Prometheus `ab2.cs`,
  in its 12 mission files [C].

</details>

<details>
<summary>Details: nextMission and the names of the stock missions</summary>

- `nextMission` as plain text: `nextMission = "ha2";`, `HA1.cs`. As a tag with that text: `IDSTR_HA0_NEXTMISSION =
  00206621, "HA1";`, `mission.strings.cs`. The empty text for a campaign's last mission: `IDSTR_HE3_NEXTMISSION =
  00202349, "";` [S].
- Small names: `ha0` (`campaign.cs`), `ha2` (`HA1.cs`), `hb1`, `hd1`, and in the Cybrid campaign `ca4`, `cd4`, `ce4`.
  The others are capital (`HA1`, `HA3` ...) [S].
- The campaign hands the name to `loadMission()` [E, 1.004], which puts it into `$server::Mission` as it gets it [S].
  `==` tells `ha2` from `HA2` [R, 1.004].
- A test for both: `if ($server::Mission == "ha2" || $server::Mission == "HA2")` (a proposal, in no script of the
  corpus; not run).

</details>

#### Going straight on to the next mission

**`scrambleNextMission = true;` sends the player from this mission's debrief straight on to the next mission.** Write it
in the `MissionBriefInfo` block of the mission being left, beside its `nextMission`. Only that mission needs the line.

- The campaign screen is skipped: no vehicle bay and **no save**. Only the briefing and the start are offered.
- The player's Herc is repaired and its ammunition refilled. Each living squad mate's vehicle is repaired.
- Weapons and squad members lost stay lost.

<details>
<summary>Evidence and details</summary>

Stock `HE1.cs` and `HE2.cs` each write it in their own block [S].

</details>

#### Objectives

Each `MissionBriefObjective` block is one objective. **The primary ones** (`isPrimary = true;`) decide whether the
mission is won. A script changes an objective by setting its `status`:

| Status | Meaning |
|---|---|
| `*IDSTR_OBJ_ACTIVE` | the player still has it to do |
| `*IDSTR_OBJ_COMPLETED` | done |
| `*IDSTR_OBJ_FAILED` | failed |
| `*IDSTR_OBJ_IGNORE` | the player is not to have it yet, or no longer |

- **Test before you set a later objective to `*IDSTR_OBJ_ACTIVE`.** The line overwrites an objective that is already
  completed. Two stock missions do that, and cannot be won if the target died first. (Read in their scripts, not tried
  in a run.)
- **`missionObjStatus()`** returns how things stand: `ALL_COMPLETED`, `ONE_OR_MORE_FAILED`, `IN_PROGRESS` or
  `NO_PRIMARY_OBJS`.

<details>
<summary>Evidence and details</summary>

- The status values and the returns of `missionObjStatus()`: [S]. 11 stock missions use `*IDSTR_OBJ_IGNORE`, `CE2.cs`
  among them [S].
- The overwritten objective: `cb3.cs` `startConvoy()` and `hd2.cs` `meetNTDF()` [S, read; not run]. The test for
  `*IDSTR_OBJ_COMPLETED` before the line is a proposal.

</details>

#### How a mission starts

Three callbacks run in this order:

1. **`onMissionStart()`** holds the music. In some missions it also holds the sides, the formations and the flags.
2. **`vehicle::onAdd()`** runs for the player's vehicle.
3. **`onSPClientInit()`** is where every stock mission sets up its actors.

**Set every `$global` flag your mission tests at the mission's own start.** A flag is a variable that remembers whether
something has happened. A plain `$global` keeps its value into the next mission, and into a second try of the same one
(section 7.1).

**Reset a flag in `onMissionStart()` and set it in `onSPClientInit()`.** The other way round, the reset comes last and
wipes what you set.

<details>
<summary>Evidence and details</summary>

- The order of the three: [R, retail 1.000 and 1.003r].
- All 35 stock missions define `onSPClientInit()`, and 33 define `onMissionStart()` [S].
- `CA4.cs` resets with `$missionStart  = false;` in the first and sets it `true` in the last [S].
- `CA1.cs` and `CE2.cs` never reset `$missionEnd`: after a try that failed at the boundary their `boundCheck()` returns
  at once in the next try [S, read; not run].

</details>

#### The player and the squad

- **Keep the player's two numbers.** Store the player ID in `player::onAdd()` and the vehicle ID in `vehicle::onAdd()`,
  as the skeleton does.
- **Your script must notice the player's death itself,** in `vehicle::onDestroyed()`. The stock lines given below only set
  a flag there. Not known here: whether the mission then ends by itself, with no `forceToDebrief()` from the script.
- **The squad comes with the player,** as the set `PlayerSquad` (section 7.1). `pick(playerSquad)` picks one of them,
  and stock sends enemies at the squad that way:

```
order(%group.lead, Attack, pick(playerSquad) );
```

<details>
<summary>Evidence and details</summary>

- All 35 stock missions define `player::onAdd()`, and most keep the number there (`$playerNum = %this;`). 29 define
  `vehicle::onAdd()`; `HA1.cs` keeps the vehicle with `$playerNum.id = %this;` [S].
- The player's own death is one line in `vehicle::onDestroyed()`, `if(%this == $playerNum.id) $playerNum.missionFailed =
  true;` (`HA1.cs`, `ha6.cs`). It is a flag the later code tests: `HA1.cs`'s `actorTalks()` stays silent after it [S].
- 29 missions name `PlayerSquad` [S].

</details>

#### The sides

**Stock sets the teams in the `.mis`; `setHostile()` says which teams are enemies.** The skeleton's two lines
make Yellow and Red enemies of each other. Stock missions that call it do so mostly in `onMissionStart()`.

<details>
<summary>Evidence and details</summary>

- 9 stock missions call `setHostile()`, 8 of them in `onMissionStart()`, `HA1.cs` in `onSPClientInit()` [S].
- 7 of them use the pair `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED,
  *IDSTR_TEAM_YELLOW);`. `HA4.cs` and `HD1.cs` have only the one-team `setHostile( *IDSTR_TEAM_PURPLE );` [S].
- Only 4 missions call `setTeam()`: the teams are in the `.mis` [S].

</details>

#### The other vehicles

**Stock puts every actor into the `.mis`, and the script only moves what is there.** Community campaigns also make
vehicles by script.

**A vehicle your mission makes must go into `MissionGroup`:**

```
addToSet("MissionGroup", %v);
```

Left out, the vehicle outlives the mission. In a run on 1.003 the next mission's load then never ended; on retail 1.000
its campaign screen was drawn broken.

**Put in, it is gone in the next mission, and another vehicle may have its id.** So test for an object by its path, not
by `isObject(<old id>)`.

<details>
<summary>Evidence and details</summary>

- No stock campaign mission calls `newObject()`, `loadObject()`, `cloneVehicle()` or `deleteObject()`. They use
  `setPosition()` (22 missions) and `dropPod()` (15) [S].
- Community campaigns make vehicles in single player: dun_Starscaper's `NewObject("Dummy", Herc, 4 );`, the QSS
  library's `cloneVehicle()` [C].
- What each of the 35 `.mis` files holds (a drop point, a nav marker) and what none holds (a vehicle for the player,
  `PlayerSquad`): the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.
- The vehicle left out of `MissionGroup`: the next load never ended (1.003r), or its campaign screen was drawn broken
  (retail 1.000). Put in, it was gone in the next mission and its id was given to one of that mission's own vehicles
  [R, 1.003r and 1.000].
- Stock campaign `CE2.cs` puts a vehicle into a `MissionGroup` subgroup the same way: `addToSet( myGetObjectId(
  "MissionGroup/Metagens" ), %vehicle );` [S].
- An enemy Herc made in `onSPClientInit()` (`newObject()`, `setTeam(..., *IDSTR_TEAM_RED)`, `setPilotId()`, placed,
  `order(..., Attack, pick(playerSquad))`) fights the player with or without the stock `setHostile()` pair [R, 1.003r].

</details>

#### How a mission ends

**A mission ends when the script calls `forceToDebrief()`.** It works in single player only.

- **Won:** every primary objective is Completed or Ignore, and the player is alive. Anything else is not won.
- **To win,** set every primary objective to `*IDSTR_OBJ_COMPLETED`, then call it.
- **To lose,** set a primary objective to `*IDSTR_OBJ_FAILED`, or leave it Active, then call it.
- **The argument is only a text.** It is shown in the small box before the debriefing screen, and changes nothing else.
  With no argument the box says "Mission Successful" or "Mission Failed" by the primary objectives.

```
forceToDebrief();                              // the box takes its text from the objectives
forceToDebrief(*IDSTR_MISSION_FAILED);         // "MISSION FAILED"
```

**Put a mission's closing work before its `forceToDebrief()`.** In single player the game does not call a mission's own
`onMissionEnd()`: not after `forceToDebrief()`, not after the debrief or the campaign screen, not at the next mission's
load.

On a win, stock missions first call `updatePlanetInventory(<mission>)`, the library's function that gives the campaign's
rewards. It knows only the stock missions; rewards in a campaign of your own are in section 7.1.

The text of the debriefing is the block's `successDescRichText` or `failDescRichText`.

<details>
<summary>Details: the box and its text</summary>

- What decides the result: [E, 1.004]. That the argument is only the text of the box: [E, 1.004]. The box is called
  "Current Mission Status" [R, retail 1.000]. The texts it shows with no argument: [E, 1.004].
- Stock texts: `*IDSTR_MISSION_SUCCESSFUL` ("MISSION SUCCESSFUL"), `*IDSTR_MISSION_FAILED` ("MISSION FAILED"), or words
  of its own (`forceToDebrief("Mission scrubbed");`, `HD1.cs` `fail()`) [S].
- Dynamix's December 1998 beta passes reasons (`"Uplink Destroyed"`, `HD1.cs`) [S, beta].
- All 35 missions end this way. Of their 146 calls, 105 pass nothing (`win()` sets every objective completed, then
  `schedule("forceToDebrief();", 3.0);`, `HA2.cs`), 22 `*IDSTR_MISSION_FAILED`, 18 `*IDSTR_MISSION_SUCCESSFUL`, 1 its own
  text [S].

</details>

<details>
<summary>Details: how stock missions write a loss</summary>

- `HA1.cs`'s primary objective 4, "Harabec Storm must survive.", is only left Active. Its
  `rebel::vehicle::onDestroyed()` for Harabec sets `$playerNum.missionFailed = true;` and calls
  `schedule("forceToDebrief();", 5.0);` [S]. The flag is the script's own, which the game does not read [E, 1.004].
- `HE1.cs`'s `caanon::structure::onDestroyed()` calls `missionFailed(caanonDied)`. That sets objective 8, "Rescue Caanon
  Weathers...", `*IDSTR_OBJ_FAILED`, then calls `forceToDebrief();` [S].

</details>

<details>
<summary>Details: closing work, rewards and the debriefing</summary>

- `onMissionEnd()` not called in single player: [R, retail 1.000].
- No mission defines one: none of the 35, no training mission, no community campaign mission of the corpus. What is in
  effect is `missionStdLib.cs`'s, which only calls `logStandardMissionEnd();` [S, C].
- `HA1.cs` sets the objective's `status`, then calls `schedule("forceToDebrief();", 5.0);` [S].
- All 35 call `updatePlanetInventory(<mission>)` on a win. None calls `missionEndConditionMet()` or `messageBox()` [S].
- `updatePlanetInventory()`, the reward function, also writes the campaign's block from inside a mission:
  `campaignInfo.techlevel=4;` (14 lines of `missionStdLib.cs`) [S].

</details>

#### Training missions

**Training missions are a campaign folder of their own,** the game's `training\` folder. Look here when you want an
instructor who talks the player through a task. The folder holds:

- `campaign.cs`: a `Campaign campaignInfo` block, and one `TrainingMission trainingMission<n>` block per lesson;
- `training1.cs` to `training4.cs`, with their `.mis` of the same names;
- `training_fns.cs`: the library of all four. Each lesson runs it near its top, `exec("training_fns.cs");`.

**So a campaign's own library can lie in the campaign's folder,** and a mission runs it by its bare name.

A lesson goes like this:

1. The library's `onSPClientInit()` switches all nav points off and calls `initTrainer()`.
2. The lesson's own `initTrainer()` starts it: the instructor's lines as a list of `schedule()` calls, then the first
   task.
3. The lesson calls `onMissionCompleted()` or `onMissionFailed()`, which end it with `TRForceToDebrief(text)`, the
   training form of `forceToDebrief()`.

<details>
<summary>Evidence and details</summary>

All of this is from the stock files [S].

- The fields of a `TrainingMission` block: `desc`, `name = "training1";`, `bmp`, `playerVeh = "TR_Emancipator.fvh";`,
  `squadMate1`-`3` and `squadMateVeh1`-`3`.
- The library is found by its bare name although stock `repath.cs` does not list the folder.
- `training_fns.cs` defines:
  - `onSPClientInit()`, which reads the nav points, switches them off with `disableAllNavPoints()`, then calls
    `initTrainer()`;
  - `onMissionStart()`: the music, a key map, `$Client::TrainingMissionStatus = "IN_PROGRESS";`;
  - `player::onAdd()`, `vehicle::onAdd()` and the pass and fail helpers.
- The first task of `training1.cs`: `schedule("setNavAlpha();", 115);`.
- `onMissionCompleted()` and `onMissionFailed()` call `TRForceToDebrief(text)` through the library's
  `onForceToDebrief(%string)`, and set `$Client::TrainingMissionStatus`.
- The instructor speaks through the library's `msay(0, 1234, *IDSTR_TR1_HNTR01, "TR01_HNTR01.WAV");`. It is `say()` with
  the same arguments, silent once the lesson is passed or failed.

</details>

#### Commands of campaign missions and of maps

In the stock scripts some commands are called on one side only. That tells you where to look for an example:

| Called only by campaign missions | Commands |
|---|---|
| the order menu | `addGeneralOrder`, `forceCommandPopup` |
| the cameras | `setDominantCamera`, `setPlayerCamera`, `setOrbitCamera`, `setWidescreen`, `lockUserInput` |
| others | `isSafe`, `pick`, `setHercOwner`, `killChannel`, the inventory commands |

Only the multiplayer maps call `allowVehicle` and its kin, `redrop`, `serverInitScoreBoard`, `getFancyDeathMessage` and
`missionEndConditionMet`.

#### A choice of drop points

A mission with one drop point needs no block for it. To let the player choose in the briefing, write one `DropPoint`
block for each place. Its `name` is the path of the drop point in the `.mis`. The form is in the skill's
[`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1, "The brief blocks".

<details>
<summary>Evidence and details</summary>

`CC1.cs`, `CB1.cs` and `cd1.cs` have three blocks each; `HA5.cs` has none [S; E, retail 1.000].

</details>

#### The brief's three commands

The game reads your brief blocks through three commands. You rarely need them: stock calls only `MissionBriefFlush()`,
in `stdlib.cs`.

| Command | What it does |
|---|---|
| `MissionBriefLoad()` | reads the declared blocks; it refuses while a brief is loaded |
| `MissionBriefFlush()` | empties the lists and deletes the declared blocks |
| `MissionBriefEcho()` | prints the loaded brief; nothing with none loaded |

**Not run:** whether an objective declared in the middle of a mission shows on the player's list. By the reading below it
should.

<details>
<summary>Evidence and details</summary>

Read in retail 1.000 [E]; that stock calls only the flush: [S].

- `MissionBriefLoad()` takes the first `MissionBriefInfo` block, sorts the `MissionBriefObjective` blocks by `isPrimary`
  and lists the `DropPoint` blocks.
- `MissionBriefFlush()` deletes the declared blocks of those three kinds.
- `MissionBriefEcho()` prints nothing with no brief loaded [R, 1.000]. Its `CinematicSmk` line shows `endCinematicRec`,
  not the film [E, 1.004].
- The objectives dialog reloads when the count of declared objectives changes [E].
- The vehicle lab's inventory goes by the info's `planet` [E].

</details>

### 2.3 Dedicated server config

A config, also called a server file, is a small script that sets up a dedicated server: its name, its maps, its rules
and which vehicles and weapons may be used. You need one for every dedicated server you start. The beginner's page for
running a server is [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7; this section lists the settings in full.

#### A first config, and how to start it

This is a small config in the form of the 1.004 files. Change the name and the maps:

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

function setAllowedItems()
{
   exec("defaultVehicles.cs");         // every vehicle off, then the stock list on
   allowComponent(all, TRUE);
   allowWeapon(all, TRUE);
}
```

1. Save it as plain text, for example as `Server_My.cs`, in the main `Starsiege` folder. The stock `Server_*.cs` files
   are there too.
2. Check that the files of each map in the list are in the server's folder. Which files, and where:
   [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7.
3. **For a private or test server** add the two lines that keep it off the public server lists:

```
$Server::HostPublicGame = false;
$ServerHeartBeat = false;
```

4. Start the game with `-s` and the name of the file:

```
Starsiege.exe -s Server_My.cs
```

**On retail 1.000,** the game as sold, `setAllowedItems()` is not called. There the `allow*` calls stand
outside any function, at the end of the file:

```
allowVehicle(all, true);
allowVehicle(29, false);               // by id
allowWeapon(all, true);
allowComponent(all, true);
```

<details>
<summary>Evidence and details</summary>

- A config is plain assignments and `allow*` calls, run from top to bottom [S]. The two forms, and which stock files
  have which: "Where the calls go, and who has the last word", below.
- Why a private server needs both of the lines in step 3: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7.

</details>

#### The settings at a glance

| Setting | What it does |
|---|---|
| `$server::Hostname` | the server's name, under 22 characters |
| `$server::Password` | the password; `""` for none |
| `$server::MaxPlayers` | how many players may join |
| `$server::Mission`, `$MissionCycling::Stage0`, `Stage1` ... | the first map, and the map list |
| `$server::TimeLimit` | minutes, counted from the first drop-in |
| `$server::FragLimit` | kills by one player that end the game; 0 for no limit |
| `$server::TeamPlay`, `$server::AllowTeamRed/Blue/Yellow/Purple` | team play, and the teams that play |
| `$server::TeamDamage` | whether team-mates hurt each other |
| `$server::DropInProgress` | whether players may join a running game |
| `$server::MassLimit`, `CombatValueLimit`, `TechLevelLimit` | limits for each vehicle; the tech level goes from 0 to 128 |
| `$server::TeamMassLimit`, `TeamCombatValueLimit` | mass and combat value limits for each team |
| `$server::AllowMixedTech` | human parts on Cybrid vehicles, and the other way round |
| `$server::FactoryVehOnly` | only the preset vehicles |
| `$server::UDPPortNumber` | the network port; 29001 when empty |
| `$Server::HostPublicGame`, `$ServerHeartBeat` | both false: a server not meant for the public lists |
| `$TelnetPort`, `$TelnetPassword` | the server's console for a telnet program |

**A `$server::` switch does what its name says when `TRUE`, and the opposite when `FALSE`.** The game behaves so.

<details>
<summary>Details: which of these stand in stock files, the port, the spawn limit</summary>

- Other `$server::` variables in stock configs, beside those of the example: `MassLimit`, `CombatValueLimit`,
  `TeamMassLimit`, `TeamCombatValueLimit`, `TechLevelLimit` (0–128), `AllowMixedTech`, `FactoryVehOnly`,
  `AllowTeamRed/Blue/Yellow/Purple` [S].
- What the frag, tech level, combat value and mass limits and `FactoryVehOnly` do is taken from the manual ("What the
  host's fields mean", below) [S, Pilot Guide]; the manual names no variable.
- `$server::UDPPortNumber` is set by stock `server.cs`: 29001 when it is empty, and the next port up when a start there
  fails, 20 tries [S].
- No stock config sets `$server::SpawnLimit`. Stock has it only as `stdlib.cs`'s commented example,
  `//   $server::SpawnLimit = 99;`, and in `missionStdLib.cs`'s `logStandardMissionStart()`, which writes it to the
  mission log when it is set [S]. The engine sends it to each joining client [E, retail 1.000].

</details>

#### What the config is read for

"The engine" is the game program itself, as opposed to its scripts. It takes some settings from the config only once:

- **The team switches count at the start of the server.** The engine reads `$server::TeamPlay` and
  `$server::AllowTeam<Colour>` (`<Colour>` is `Red`, `Blue`, `Yellow` or `Purple`) once, when it creates the server.
- **On a dedicated server `AllowTeam<Colour>` alone decides which teams play.** `AllowDeathmatch`, `AllowTeamPlay` and
  `disableTeam<Colour>` are not read (section 2.1).
- **A dedicated server's `$pref::` settings go in its server file,** packet rate and size among them. It runs last at
  start-up, so it has the last word.

<details>
<summary>Evidence and details</summary>

- The team switches are read once, when `server.cs` creates the server; `AllowTeam<Colour>` alone decides on a dedicated
  server, and the three others are not read [E, retail 1.000 and 1.004].
- The server file runs after `master.cs`, `datLoad.cs`, `autoexec.cs` and `defaultPrefs.cs` (section 2.0) [S; R, 1.004
  server].

</details>

#### The map list

**The game goes through the map list by itself; no script has to.** When a mission ends, it loads the next
`$MissionCycling::Stage<n>`, and after the last one `Stage0` again.

- Number the stages from 0, and set `$server::Mission` to the map that is played first.
- A first map that is not in the list is played once, then `Stage0`.
- **A stage that names a missing map stops the cycle.** The server stays up with no mission; in five
  minutes of waiting it did not go back to `Stage0`. So check every name in the list.

<details>
<summary>Details: the console lines of a missing map, an empty last stage</summary>

- The cycle: [R, 1.004 and 1.000; nobody joined].
- With a missing map the console shows `exec: invalid script file <name>.cs.` and
  `loadObject: Error reading file`. There was no fall-back to `Stage0` within 300 s [R, 1.004 and 1.000].
- An empty last stage (`$MissionCycling::Stage6 = "";`) is not a missing map. It marks the end of the list, in Dynamix's
  1998 beta server files [S, pre-release] and in community configs [C]; stock 1.004's configs leave it out [S].
- With or without it the list goes back to `Stage0`: two maps and `Stage2 = "";` played A, B, A, B, A, as two maps
  alone did [R, 1.004 and 1.000]. Not run: an empty stage with more maps after it.

</details>

#### The time limit

**`$server::TimeLimit` counts in minutes from the first drop-in, not from the load.** The first drop-in is the moment
`onMissionStart()` runs. While players have only joined, or nobody has, the limit ends nothing.

- It is read once, when the server is created.
- It does not start again at a later drop-in, or when everybody leaves.
- 0, blank or more than 1440 means 1440 minutes, a whole day.
- To end a map when its last player leaves: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 4.

The first three are read in the game's code, not run.

<details>
<summary>Evidence and details</summary>

- With a player only joined (JOIN GAME never pressed), or nobody joined, it ends nothing [R, retail 1.000 server, 1.003r
  client].
- That it does not start again, that it is read once, when the server is created, and what 0, blank or more than 1440
  mean: [E, 1.004; not run].

</details>

#### Joining a game under way

**`$server::DropInProgress = false;` refuses a join while a game is under way.** The player is told that the server
does not allow it.

A game mode that lets only some players back in does not use this switch. Its script keeps its own note on each player,
and destroys the vehicle of a player who may not play.

<details>
<summary>Details: the text the player sees, and how Overrun lets some players back in</summary>

- The joining client is told `IDSTR_SERVER_NO_DROP_ERROR`: "This server does not allow drop-in progress.  You may only
  join this server while a game is being set up." [S, `gui.strings.cs`].
- `OVStdLib.cs` 3.5 (Orogogus, Pincushion, Dolf Kooz) marks each player in `player::onAdd()`:
  `%player.OVstate = "wait";`, then `"alive"`, `"dead"`, `"tked"` [C].
- Its `vehicle::onAdd()` destroys the vehicle of a player who drops once the game is under way, a late joiner or one
  already killed. It does so 3 s after the vehicle is added: `schedule("healObject(" @ %vehicle @ ", -50000);", 3);`,
  with `Say(%player,0,"Sorry, you can't join until the next game.");` [C]. Dolf Kooz's comment: "i tried 1 second but
  wasn't long enough".
- It does not when `$OVjoinGameInProgress` is set or the game has not started. A team-killed player may drop again [C].

</details>

#### Damage between team-mates

**`$server::TeamDamage = false;` cuts damage between team-mates in multiplayer to 1 percent. On 1.004 that is the
default** (the figures are read in the game's code, not run). A 1.004 server that wants full team damage sets it itself:

```
$server::TeamDamage = true;
```

Put it at the top of the `Server_*.cs` config on a dedicated server, in the map script for a hosted game, or in
`autoexec.cs` for every mission.

| Version | Default |
|---|---|
| retail 1.000 and 1.002 | the variable does not exist |
| 1.003 | true: full damage |
| 1.004 | false: 1 percent |

<details>
<summary>Evidence and details</summary>

- The defaults, the 1 percent and that 1.000 and 1.002 lack the variable: [E]; the defaults were read in 1.003 and
  1.004. No run of it is recorded.
- Dynamix's readmes: 1.003 turns team damage off with `$server::TeamDamage = false;`; 1.004 says "Team damage now
  defaults to off" [S].
- No stock script sets it [S]; about 200 community scripts do [C].
- The cut is for multiplayer, and for every pair that is not hostile, not only for team-mates. In single player it is
  to 10 percent [E, 1.004; not run].

</details>

#### Mixing human and Cybrid parts

**`$server::AllowMixedTech = TRUE;` lets human vehicles use Cybrid components, and Cybrid vehicles human ones.**
`FALSE` keeps each side to its own.

<details>
<summary>Evidence and details</summary>

- The manual's Vehicle Depot page says the same: it lists the other side's components "when the Tech Mixing option is
  utilized" [S, Pilot Guide].
- The two stock Cybrids-against-humans configs (`Server_CVH_CTF.cs`, `Server_CVH_CTF_Limited.cs`) set `FALSE`; the other
  CTF configs set `TRUE` [S]. Dynamix's comment on such a map, `CTF_Titanic_Assault.cs`, is "no tech mixing" [S].
- One sentence of the manual reads the other way round, on its Host Menu page: "If this option is enabled, Cybrid
  vehicles are not allowed to use human components".

</details>

#### The server's console over telnet

**`$TelnetPort` and `$TelnetPassword` open a dedicated server's console to a telnet program,** one that gives you the
console's text window from another computer. **Never set the port without a password, and set the password first** (the
skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 3). A note in stock 1.004 wants the port above 10000 and below 65000.

<details>
<summary>Evidence and details</summary>

- Dynamix's lead programmer gave the two for `autoexec.cs` in a `.plan` of 22 June 1999: `$telnetPort = 15000;`,
  `$telnetPassword = mypass;`.
- Stock 1.004's `console.cs` has them commented out, the port "greater than 10000 and less than 65000" [S]. Community
  configs set them in the server file [C].
- It works on 1.004 [R, 1.004].

</details>

#### A logo in the join list

`$server::dynamix = true;` puts a red "Dynamix" logo before the server's name in a player's JOIN GAME list.
`$server::wonnet = true;` puts a red "WON" logo there, the mark the public WON servers carry. With neither there is
none.

Both were seen to work at the top of a map's script, outside any function. Not run: setting them in a server
config, both at once, and any effect besides the list.

<details>
<summary>Evidence and details</summary>

- Each was set alone, on the host, at the map file's top level [R, 1.000 server, 1.003r client]. Not run: both at once,
  set in a server config, any effect besides the list.
- Stock `gui.strings.cs` names the two pictures, `IDBMP_ICON_WON` (`icon_won.bmp`) and `IDBMP_ICON_DYNAMIX`
  (`icon_dyn.bmp`) [S].
- No stock script sets either [S]; 12 community maps (7 of them D.I Juice's) carry `// $server::wonnet = true;`,
  commented out [C].

</details>

#### What the host's fields mean, in Dynamix's manual

A player who hosts a game fills in the same settings on the Create Game screen. The manual says of them:

- **Time limit:** in minutes, blank for none. A multiplayer game lasts 24 hours (1,440 minutes) at most.
- **Frag limit:** kills by one player. Reaching it ends the game.
- **Spawn limit:** how often a player comes back after being killed. After that "the game will end for that particular
  player".
- **Tech level, combat value and mass limits:** per vehicle. Combat value and mass can be set per team too.
- **Teams:** at least two.
- **Drop in progress:** players may enter a game already running.
- **Factory vehicles only:** only the preset vehicles are allowed.
- **Dedicated or hosted:** a dedicated server holds "about twice as many players" as a hosted one.
- **Set up the vehicles before you create the server.** Loading vehicles and components while hosting lags the players.

<details>
<summary>Evidence and details</summary>

- Source: the Pilot Guide's Host Menu pages [S, Pilot Guide]. The `$server::` variable of the same name is matched by
  name only: the manual names no variable.

</details>

#### The allow commands' keywords

Three commands say what players may use: `allowVehicle()`, `allowWeapon()` and `allowComponent()` (a component is any
other part, such as an engine or a shield). Each takes two arguments: what, and `TRUE` or `FALSE`.

| Command | Keywords it takes, beside an id |
|---|---|
| `allowVehicle` | `all all_tanks all_hercs all_human all_cybrid display` |
| `allowWeapon` | `all all_common all_human all_cybrid all_alien all_ammo all_energy all_locking display` |
| `allowComponent` | `all all_common all_human all_cybrid all_alien display` |

To allow only a few things, turn everything off, then those few on. Stock `Server_TDM.cs` does it so, with one line per
weapon:

```
allowWeapon(all, FALSE);
allowWeapon(101, TRUE); //Laser
```

- `TRUE` and `true` are the same, and the keyword may be bare or in quotes.
- **Do not give a count as a third argument.** On a multiplayer server `allowWeapon()` and `allowComponent()` then
  change nothing.
- **The value the call returns says nothing:** it is `False` every time. To see what is allowed, use the keyword
  `display`: `allowComponent(display, true);`.

<details>
<summary>Evidence and details</summary>

- The keywords, the ids and the `Server_TDM.cs` lines: [S].
- `TRUE`/`FALSE` and `true`/`false`, bare or quoted: stock writes `allowComponent(200, TRUE);`,
  `allowComponent("all", true)` (retail 1.000), `allowVehicle(all, FALSE);` [S].
- One community command list gives a third argument, a count (`SS function.doc`:
  `allowComponent(133,true,1);#allow one(1) zeta reactor` [C]). With it `allowComponent` and `allowWeapon` print their
  usage text, change nothing and return `False` [R, 1.004 and 1.000].
- Stock campaigns set counts with `inventoryComponentSet(planet, id, amount)` and
  `InventoryComponentAdjust(planet, id, n)` instead [S].
- Every call returns `False`, two arguments or three, so only `display` with its second argument shows whether it worked
  [R, 1.004 and 1.000].

</details>

#### Vehicle ids

The numbers that `allowVehicle()` takes:

| Ids | Vehicles |
|---|---|
| 1 to 8 | 1 Apocalypse, 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk, 6 Paladin, 7 Myrmidon, 8 Disrupter |
| 10 to 17 | the Knight versions of 1 to 8, in the same order |
| 20 to 26 | 20 Seeker, 21 Goad, 22 Shepherd, 23 Adjudicator, 24 Executioner, 25 Bolo, 26 Recluse |
| 29 | Prometheus |
| 30 to 33 | 30 Emancipator, 31 Avenger, 32 Dreadlock, 33 Olympian |
| 35 to 37 | Metagen Seeker, Goad, Shepherd |
| 40 to 42 | 40 Harabec's Apocalypse, 41 Predator, 42 Caanan's Basilisk |
| 50, 52 | 50 Pirate Apocalypse, 52 Pirate Emancipator |
| 55, 56 | platinum Adjudicator, platinum Executioner |

The Flyers are 9, 91, 93 and 110, among others: section 2.5.

**`exec("defaultVehicles.cs");`, as in the first config, leaves some of these off:** 29, 40, 42, 50 and the Flyers. To
allow one of them, add its `allowVehicle()` line below that `exec`.

<details>
<summary>Details: what stock <code>defaultVehicles.cs</code> turns on and off</summary>

- The ids of the table: [S].
- Stock `multiplayer\defaultVehicles.cs`, added by the 1.004 patch, turns every vehicle off
  (`allowVehicle( all, false);   // first turn them all off`) and on again one by one: the Hercs and tanks a player can
  pick [S].
- The Flyers stay off (`allowVehicle(   9, false );  // Banshee Flyer`, 110 Knight's Banshee, 91 Cybrid Advocate, 93
  Cybrid Consul Bomber), as do the transports and the single-player, cinematic, pirate, rebel and cargo ids [S].
- All the ids that stay off: 9, 18, 19, 27-29, 40, 42-45, 50, 51, 60-73, 90-96, 110, 111, 130-138, 150 [S].

</details>

#### Where the calls go, and who has the last word

**On 1.004, put the server's `allow*` calls in `function setAllowedItems()`.** The game calls it at every mission, just
before the map's script. So the server's list is set again each time, and the map can still change it.

- **On 1.004 a map's own calls win,** those outside any function: they run after the config's.
- **Begin `setAllowedItems()` with a reset,** as the first config above does. That keeps one map's list out of the next
  mission (read from the scripts, not run).
- **A ban for every map goes in `setAllowedItems()`,** after the reset. It holds as long as no map allows the item
  again.
- **Under a retail 1.000 config, and in a hosted game, a map's allow call stays in force on the next map,** unless that
  map or the config sets it again (read from the scripts, not run).

<details>
<summary>Details: 1.000 and 1.004 configs</summary>

- **Retail 1.000's server configs** (`Server_ATR_DM.cs` and the others) call `allowVehicle`, `allowWeapon`,
  `allowComponent` at the file's top level, once when the server starts [S].
- **The twelve stock 1.004 configs** [S], and community configs (98 server files) [C], put the same calls in
  `function setAllowedItems()`, under the comment "These items will be allowed by default -- your mission script can
  change these by calling allowVehicle, allowComponent, or allowWeapon".
- Stock 1.004's `loadMission()` (`stdlib.cs`) calls `setAllowedItems();` just before `exec(<map>.cs)` [S].
- ShatteredStar's `MvI_BridgesSS.cs` calls `setRules();` at its top level, which disallows single ids
  (`allowComponent(845,FALSE); //scap`) and says so in its `setGameInfo` text [C].

</details>

<details>
<summary>Details: the reset, and what happens without one</summary>

- The 40 community configs of one form open `setAllowedItems()` with
  `exec("defaultVehicles.cs"); allowComponent(all, TRUE); allowWeapon(all, TRUE);` [C]. Stock 1.004's
  `Server_CTF_ALL.cs`, `Server_DM_ALL.cs` and `Server_TDM_ALL.cs` are that form [S].
- Every stock 1.004 config's `setAllowedItems()` turns all vehicles off first (`allowVehicle( all, false);`, or
  `exec("defaultVehicles.cs");`, which does). So under it a map's own `allowVehicle(9, true)` does not carry into the
  next map [S, read from the code; not run].
- Nothing in the stock scripts sets the list again between missions under a 1.000 config or in a hosted game: 1.000's
  `loadMission()` calls no `setAllowedItems()`, and a hosted game's is the empty one of stock `console.cs`'s client
  branch [S, read from the code; not run].

</details>

<details>
<summary>Details: <code>setDefaultMissionItems()</code> is not the place for a ban</summary>

- Dynamix's comment over it says "called by the create multiplayer shell to initialize the vehicle, component, and
  weapon list" (`multiplayerStdLib.cs`): the Create Game screen [S].
- Its body is empty in 1.004 and three allow-all lines in retail 1.000. Retail 1.000's stock maps that allow all do it
  there (`CTF_City_on_the_Edge.cs`:
  `allowVehicle("all", true); allowComponent("all", true); allowWeapon("all", true);`) [S].

</details>

#### Allow calls and the server's focus

**A map's `.cs` needs no `focusServer()` around its allow calls.** `focusServer()` makes the commands that follow go to
the server instead of the player's own game. It is for lines typed at a host's console: type `focusClient();` after
them. A player who has only joined a server cannot use commands such as `allowWeapon()` any more, by Dynamix's patch
readme.

<details>
<summary>Evidence and details</summary>

- Stock maps make their allow calls bare, in `setDefaultMissionItems()` (retail 1.000's `DM_City_on_the_Edge.cs`:
  `allowVehicle("all", true)`; `WAR_Martian_Standoff.cs`: `allowComponent(830, FALSE)`) [S].
- The patch readme: cheat commands such as `allowWeapon` no longer work from a multiplayer client; the server reaches
  them with `focusServer()` "for the purposes of setting up mods" [S; not seen in a run].
- The community's `focusserver(); ...; focusclient();` lines are typed at a host's console (`console_basics.txt`:
  "After typing focusServer(); You must type focusClient();") or written for both uses (`enableFlyers.cs`, run "at the
  top of your map's script" or from the console) [C].

</details>

#### What a ban does not reach

- **AI vehicles that a script makes.** They keep and fire a banned weapon.
- **A player's vehicle that already carries the item.** The item stays fitted and works, also after a change to a map
  that makes the same ban. The player gets no message.
- **Not run:** whether the vehicle depot, the screen where a player builds a vehicle, refuses a banned item.

**To keep an item out of the field, a script reads what a vehicle carries in `vehicle::onAdd()`.** Walk the parts with
`getComponentCount()` and `getComponentId()`, and act on the ids you do not want.

<details>
<summary>Details: the runs</summary>

- An AI Olympian made by `newObject()` or by `loadObject(name, "Olympian.fvh")` kept and fired its weapons (105, 107,
  115) with all of them banned by `allowWeapon()`: their stored files hold the stock loadout [R, retail 1.000 server;
  turrets not run].
- Pincushion said so in the tJY thread "OV - Overrun": "you can ban the Sguns (or anything) for players but the AI
  (including turrets) will still use them" [C].
- Banned while a player's vehicle was in the field, the items stayed fitted and kept firing. After a mission change to a
  map that makes the same bans, the player dropped in again with the same saved vehicle, everything fitted, and no
  message [R, retail 1.000 server, 1.003r client].

</details>

<details>
<summary>Details: how community scripts check a vehicle's parts</summary>

- Gen. Raven's Console Stuff, under "Ban Inviso Predators" ("Kills on spawn if they have a Predator with Carlam
  armor"), walks `getComponentCount(%v)` and `getComponentId(%v,%i)` [C]. For id 926 it gives
  `healobject(%v,-50000);messagebox(%p,"Inviso-Predators are not allowed in this server.");`. As printed there, its
  `while` loop lacks the `%i++`.
- Item checks mostly kill at once in the handler (Gen. Raven's `CTF_Dark_Side.cs`, for the cloaks 830 and 831);
  `DF_SkillTest-r.cs` does it 3 s later by `schedule()` [C].
- Most delayed kills in `vehicle::onAdd()` are for a player who joins late (1 s, Com. Sentinal's
  `DED_Defend_Alexandria.cs`) [C].

</details>

#### Turning everything off, and `disallow.cs`

- **Since 1.003 `allowVehicle(all, false)` acts on every vehicle,** cheat vehicles (the readme's word) included. So
  this allows only Emancipators: `allowVehicle(all, false); allowVehicle(30, true);`. Earlier it left the cheat
  vehicles allowed.
- **The game does not run a `disallow.cs` by itself,** although the 1.003 readme says so. A script that wants one
  `exec`s it.

<details>
<summary>Evidence and details</summary>

- `allowVehicle(all, false)`: Dynamix's patch readme [S; not seen in a run].
- The 1.003 readme says `disallow.cs` is "called on the server *after* the mission is setup and after any server scripts
  are called, so that it has the last word on what vehicles are allowed", and that by default it disallows the cheat
  vehicles [S].
- Yet a loose `disallow.cs` (in the game folder or in `scripts\`) did not run at the first load, at a mission change, or
  with a player joined and dropped in [R, 1.004 and 1.003r], and no stock script `exec`s it [S].
- The community map `DM_Prometheus.cs` (sshmaps) does `exec` it [C].
- Dynamix's own copy is in the `scripts.vol` of the German discs: a list of `allowVehicle(<id>, false);` lines, under
  the note that a mission calling `allowVehicle(all,true);` undoes them [S].
- Sierra's Starsiege Players site offered one too, nearly the same list without the note (its author is not named).

</details>

#### A server with changed vehicle data

A data mod changes the `dat*.cs` files, which define vehicles and weapons.

- **On 1.004 a data mod runs on the server.** Dynamix's readme: "All vehicle data is now downloaded from the server".
- **A 1.004 server admits only 1.004 clients,** unless it sets `$allowOldClients = true;`. That gives up the
  protection against clients with changed files.
- **Before 1.004 a client's own data and vehicle files are taken as they are:** a player could make a vehicle faster,
  with no kick and no message. Not run on a 1.004 server.
- **Every id, vehicle, weapon or component, is to match between server and client.** A new one goes into every client's
  files.
- What an existing vehicle or component does, the server may change, and its clients get the change.
- A client may not add anything of its own: a server disallows that, as cheating.

<details>
<summary>Details: the 1.004 protection, and an example of a data mod</summary>

- The download of the vehicle data: Dynamix's 1.004 readme [S; not seen in a run]. Stock `console.cs` sets
  `$allowOldClients` to `false` [S].
- The community's "no scap-pop" mod is one column, the shield capacitor's `selfDamage` set to 0:
  `newCapacitor ( 845 , ShieldCapacitor, 1500 , 25.00 , 0.0 );` in place of stock's `0.1` (`datintmounts.cs`). Changed
  on a client it has no effect on 1.004.
- A community server admin wrote in 2002, after 1.004, that a client without the server's data mod keeps its own
  limits [C].

</details>

<details>
<summary>Details: changed client files on retail 1.000</summary>

- A client's loose `datHerc_rb_oly.cs` with `hercRot` doubled turned its Olympian in place faster (99 deg/s against the
  stock 75) on a stock server, with no kick and no message [R, retail 1.000 server and client].
- A client's vehicle file with AntiGrav on both special mounts (5 t lighter: it accelerates and turns faster) was kept
  as sent, with no kick and no message [R, retail 1.000 server and client].

</details>

#### New vehicle ids and older clients

- **The join is refused when the client has one vehicle chassis (kind of vehicle) more or fewer than the server.**
  The player reads that client and server disagree on the number of vehicle chassis.
- **A client does not get a new vehicle's data from the server.** A 1.003r or 1.000 client stopped drawing when the
  server made, after the join, a Herc of an id that only the server's script defined.
- With the id defined by the same file on both before the join, the client drew the new Herc.
- **Not run:** the same count with other values on the client, and a 1.004 client.

<details>
<summary>Evidence and details</summary>

- Run with a 1.000 server and 1.003r and 1.000 clients [R].
- The message, as written: "CONNECTION REJECTED. CLIENT AND SERVER DISAGREE ON THE NUMBER OF VEHICLE CHASSES
  AVAIALABLE" (`IDSTR_CN_ERR_BAD_NUM_VEHICLES`, stock `gui.strings.cs`; also `..._BAD_NUM_WEAPONS`,
  `..._BAD_NUM_COMPONENTS`) [S; R].
- The Herc of the new id was made after the join. A stock Olympian in its place did not stop the client [R, 1.000
  server, 1.003r and 1.000 clients].

</details>

#### Changed values that stay

**Vehicle values are not reset between multiplayer sessions,** a known issue in Dynamix's readme. A client that played a
modded 1.004 server can keep some of them on a 1.003 server.

- On the server too, a stock Herc id defined again by a script stays defined after a mission change.
- **A Herc id defined again in the middle of a mission can change the Hercs of that id already in the field,** and even
  stop them.
- **A Herc your script made stays after a mission change** unless the script removes it: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md),
  section 3. In one run on 1.004 such Hercs were gone, and it is not known what removed them.

<details>
<summary>Evidence and details</summary>

- Between sessions: Dynamix's patch readme [S; not seen in a run].
- After a mission change in the same process, a Herc of the changed id made in the next mission reads the new name [R,
  1.004 and 1.000; only the name was read].
- Mid-mission: a `hercPos` with `minPosVel` above `maxForPosVel` (3 against 2) stopped every Herc of the id, those made
  before too. With `minPosVel` 1 those made before kept the stock speed and those made after crept, at about 0.5 m/s [R,
  1.000].
- The one run on 1.004 in which they were gone: in one map the Hercs were gone after the change. The same map with its own
  `onMissionEnd()` holding only `missionStdLib.cs`'s line (`logStandardMissionEnd();`) kept them, as 1.000 does [R,
  1.004 and 1.000]. Without that copy the definition in effect is `missionStdLib.cs`'s, the same line [S], so the run
  does not show what removed them.

</details>

#### Chat in 1.004

- Chat wav files longer than 15 seconds are ignored.
- `ignorePlayer(id, true|false)` blocks a player's chat. The id comes from `playerList()`.
- Text in the Internet Chat (IRC) is no longer read for markup tags, except fonts (read in the game's code, not run).
- A private "to target" chat sent with no target no longer goes to everyone (read in the game's code, not run).

<details>
<summary>Evidence and details</summary>

- The first two: Dynamix's 1.004 readme [S; not seen in a run]. The last two: [E, 1.004, not run].

</details>

### 2.4 Settings files

These files hold the settings of the game on one computer: the start-up file, the keys, the Options screen, the player's
name. Come here when a script must change a setting, or when a setting does not stay as you left it.

When each file runs is in section 2.0, or in its own part below. A pref is a setting whose name starts with `$pref::`.

| File | Holds | Who changes it |
|---|---|---|
| `autoexec.cs` | what you want to run at every start | you; a stock one ships with the game |
| `keyMaps\*.cs` | what each key does | you; stock ones ship with the game |
| `master.cs` | the list servers' addresses, the ping settings | you; a stock one ships with the game |
| `motd.cs` | the `$motd` text | you; a stock one ships with the game |
| `defaultPrefs.cs` | the Options screen's settings | the game |
| `playerPrefs.cs` | the player's name, vehicle, key map and so on | the game |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) settings and channels | nobody: they ship with the game |
| `prefs133.cs` … `prefs333.cs` | seven presets of the detail sliders | nobody: they ship with the game |

**To set a pref from a file of your own:**

- on a player's computer, in `autoexec.cs`, below the line that runs `defaultPrefs.cs`;
- on a dedicated server, in its server file, which runs after both.

#### `autoexec.cs`

**`autoexec.cs` is the user's own start-up file.** The game runs it at every start, on a dedicated server too. It is a
loose file in the game's `Scripts` folder, not in `scripts.vol`.

The stock file:

- runs `defaultPrefs.cs`;
- sets the `$Console::*` values;
- binds Dynamix's alt camera keys, Alt+1 to Alt+9;
- in 1.004 only, turns the console on when the mission editor is enabled, and binds Alt+F5.

A key bind made with `bindCommand` does not go here. It goes in the player's key map ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 4).

<details>
<summary>Evidence and details: the lines of the stock file</summary>

- It is loose in `Scripts` in the retail install and the betas [S]. `datLoad.cs` runs it (section 2.0).
- `if (isFile("defaultPrefs.cs") != "") exec("defaultPrefs.cs");` [S]. The test is always true, as `isFile()` returns
  `True` or `False` (section 8.1); an `exec()` of a missing file only prints an error.
- The camera keys are nine lines, from `bind( keyboard, make, alt, 1, to, "flybyCamera(5, -6, 40, 2);");` to
  `bind( keyboard, make, alt, 9, to, "focusCamera(player);");` (1.004 lines 34-42; retail 1.000 31-39) [S].
- 1.004 only: `if ($me::enableMissionEditor) Console::enable(true);` and
  `bind( keyboard, make, alt, f5, TO, "meModetoggle();");` (line 44) [S, stock `autoexec.cs`].
- Community copies add `Console::enable(true);` (][)ull's Player Admin) [C].

</details>

#### `keyMaps\*.cs`: the key maps

A key map says which key does what. It opens a map with `newActionMap(Herc)` or `editActionMap(Herc)`. Then comes one
`bindAction()` for each key:

```
bindAction(keyboard, make|break, [shift|control|alt,] key, TO, IDACTION_NAME [, value])
```

This is the form, not a line to copy. The bar means "one of these", and what stands in brackets may be left out. A line
of stock `keyMaps\EarthSiege2.cs`:

```
bindAction( keyboard, make, i, TO, IDACTION_LOOK_Y, "+1.0" );
```

- **Esc, Ctrl+E and Ctrl+F belong to the game.** It takes them back whenever the play screen changes. Bind your own
  actions of `gameActions` (one of the game's action maps) to other keys.
- **`IDACTION_USE_PROJECTILE_CAM` and `IDACTION_AUTOTARGET` do nothing when bound.**

<details>
<summary>Evidence and details: the three keys, the two dead actions</summary>

- The form of a key map: [S].
- The engine writes `IDACTION_EXIT_SIM`, `IDACTION_EASY_CAMERA` and `IDACTION_FLY_CAMERA` into `gameActions.sae` itself
  whenever the play screen changes, replacing what a key map bound there [E, retail 1.000 and 1.004].
- The two camera actions do nothing unless the engine's own console flag (a hidden GUI button) is set [E, retail 1.000
  and 1.004]. In play the two keys changed nothing, with the console enabled by `Console::enable(true);` or not [R,
  1.000 server, 1.003r client] ([`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md) 3).
- `IDACTION_USE_PROJECTILE_CAM` and `IDACTION_AUTOTARGET` each have a name and a default row (`actionTable.cs`) [S] and
  no code behind it [E, 1.004]. Some community key maps bind the first [C].

</details>

#### `master.cs` and `motd.cs`

`master.cs` holds the master servers, the computers that keep the public list of games, and the ping settings (a ping
measures the time to a server and back). **If you replace it, keep every line** and change only the addresses:

```
$Inet::Master1 = "IP:ss1m1.masters.dynamix.com:29000";
```

Each address begins with `IP:`, and the numbers have no gap: `$Inet::Master1`, then `2`, then `3`. How to write them:
the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4. `motd.cs` holds the `$motd` text.

<details>
<summary>Evidence and details: stock <code>master.cs</code>, whole</summary>

- It is a loose file in `Scripts` [S]. Its lines:
  - `$Inet::Master1` to `3` (`"IP:ss1m1.masters.dynamix.com:29000"` ... `ss1m3`);
  - `$inet::IPBroadcast1 = "IP:broadcast:29001";`, `$inet::IPXBroadcast1 = "IPX:broadcast:29001";`;
  - under `# times here are in ms`: `$pref::maxConcurrentPings = 20;`, `pingTimeoutTime = 1500;`,
    `pingRetryCount = 2;`, `maxConcurrentRequests = 10;`, `requestTimeoutTime = 3000;`, `requestRetryCount = 2;` [S].
- Artimae's 2013 community copy keeps them all, with new master addresses [C].
- That each address begins with `IP:` and that the numbers have no gap: [E, 1.004].

</details>

#### `defaultPrefs.cs`: the Options screen's settings

**The game writes this file itself,** so what you type into it can be replaced. It holds `$pref::*` values and then
`$IRC::*` values, in name order, each in quotes as text.

- **On a player's computer** the game writes it at the main menu's Quit, from the Options screen, from the preferences
  box in play, and at the first start.
- **A dedicated server never writes it,** but does run it at the start.
- **The Options screen's CANCEL runs the file once more.** A pref that a script changed since the start then goes back
  to its saved value (read in the game's code, not run).

<details>
<summary>Evidence and details: who writes it and who runs it</summary>

- The values are written as text, `"0.0"`, `"True"`, `"10"`; the stock presets write them so too [S].
- Its writers are the main menu's Quit, the Options screen, the in-game prefs pop-up and the first start; never a
  dedicated server [E, 1.004: those screens are its only writers].
- Stock `stdlib.cs` holds the same as `saveDefaultPrefs()`
  (`export("$pref::*","defaultPrefs.cs"); export("$IRC::*", "defaultPrefs.cs", true);`); no script calls it [S].
- `autoexec.cs` runs it at start-up, on a dedicated server too (section 2.0). A value set in `autoexec.cs` below that
  `exec` counts because the later line wins; the server file runs after it [S].
- CANCEL: [E, 1.004; not run].

</details>

#### The names in `defaultPrefs.cs`

All begin with `$pref::`. The names are matched to the labels of the Options screen by name only.

| Name | Label or meaning |
|---|---|
| `sceneryDetail` | SCENERY DETAIL, `"0.0"` to `"1.000000"`; the terrain's detail as well |
| `vehicleDetail` | VEHICLE DETAIL, the same range |
| `fxDetail` | SPECIAL EFFECTS DETAIL, the same range |
| `autoDetail` | AUTO DETAIL AGGRESSIVENESS, the same range |
| `softwareTranslucency` | object translucency; software only |
| `waitForVSync` | SYNC WITH MONITOR REFRESH; hardware only, and in 1.004 only under Glide |
| `chatCensor` | CENSOR CHAT MESSAGES: cuts the words of `censor.cs` from incoming chat |
| `backturnReversed` | INVERT REVERSE TURN |
| `packetRate` | PACKET RATE: 4-15 a second, 10 by default |
| `PromptToRecord`, `RecordTimeOut` | the Recordings option; the second in minutes, 0 for no limit |
| `Display::gammaValue` | GAMMA |
| `CDAudioOn`, `CDAudioVolume`, `2DAudioVolume`, `3DAudioVolume`, `playShellMusic` | the sound settings |
| `SoundSystem` | None, Direct Sound or Direct Sound 3D |
| `useDSound`, `useDSound3D`, `useAureal3D`, `useLive3D` | by their names the sound drivers |
| `GWC::SIM_WINDOWED_DEVICE`, `SIM_FS_DEVICE`, `SIM_IS_FULLSCREEN`, `SIM_FS_WIDTH`, `SIM_FS_HEIGHT` | the display settings |
| `OpenGL::*`, `mipcap`, `3DCardType` | no Options label |

**SCENERY DETAIL is the setting that moved a player's frame rate most** (section 3,
[What a client's frame rate follows](#what-a-clients-frame-rate-follows)).

<details>
<summary>Evidence and details</summary>

- The labels are those of `gui.strings.cs` and of the Pilot Guide's Options pages [S].
- `waitForVSync` acts in 1.004 only under Glide [E, 1.004].
- Stock `console.cs` sets `$pref::canvasCursorTrapped=false;` on a command-line server (with the console on) [S].
- A stock mission changes a pref in play and puts it back. In its cinematic, when scenery detail is under 0.3 and
  effects detail 0.91 or more, `CA4.cs` sets `$pref::fxDetail   = 0.8;`. It restores the player's value 20 s later:
  `$fxDetail = $pref::fxDetail;` first, then `schedule( "$pref::fxDetail = $fxDetail;", 20.0);` [S].

</details>

#### Prefs for the network and the screen

- **A low `$pref::packetRate` made the game lag.** With 4 in place of 10 on a retail 1.000 server's player, the time to
  the server and back about doubled. The frame rate stayed the same. Of the server's and the
  player's packet settings the lower one counts: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4.1.
- **`$pref::OpenGL::VisDistCap` does nothing in 1.004.** How far a player sees there: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9,
  "How far a player sees".
- **`$pref::GWC::SIM_FS_DEVICE` counts only at the start.** Written into `defaultPrefs.cs` before it, as `"Glide"` or
  `"Software"`, it changes the device the game draws with. Set by a script at the main menu, before a join, it
  changed nothing (both on retail 1.000). For a script that switches the device: section 3, "The display device".
- **Dark lines along the terrain squares on a retail 1.000 client:** `$pref::OpenGL::NoMipmapping = "True";` in
  `defaultPrefs.cs` took them off the hills. Not judged: how the terrain then looks at a distance.

<details>
<summary>Details: the packet rate run</summary>

- `$pref::packetRate` 4 was set on the client by its script at the main menu before the join. Against the stock 10 it
  about doubled the time to the server and back, and also the gap between where the client and the server had its moving
  vehicle [R, retail 1.000 server, 1.003r client, both on one PC].
- That the lower of the two settings counts: [E, 1.004].

</details>

<details>
<summary>Details: <code>VisDistCap</code> and <code>3DHardwareCard.cs</code> before 1.004</summary>

- In 1.004 the name is there and nothing reads it [E, 1.004].
- In 1.003 it is one more limit on how far the ground is drawn under OpenGL [E, 1.003]. On a retail 1.000 client 750 in
  place of 4000 did not change the frame rate [R, retail 1.000, one run].
- On a 1.003 or 1.003r client the value comes from `scripts\3DHardwareCard.cs`. At the splash screen the game runs the
  function that file names for `$pref::3DCardType`: `OptionsVideo::setUpGenericOpenGL()` for an unknown card, and it
  sets 750. Community packs changed the file to 4000 [S, C; E, 1.003; not run].

</details>

<details>
<summary>Details: mipmapping on 1.000, and the drawing device</summary>

- The mipmapping defaults on a retail 1.000 client are `$pref::OpenGL::DontBuildMipMaps` `True` and
  `$pref::OpenGL::NoMipmapping` `False`, both set by the exe. They draw dark lines along the terrain squares; the 1.003r
  client draws none [R, 1.000 server, 1.000 client].
- `$pref::OpenGL::NoMipmapping = "True";` took the lines off the hills. `DontBuildMipMaps "False"`,
  `NoPalettedTextures "False"`, `$pref::forceTrilinear "False"` and `$Gui::DebugAI` changed nothing [R, 1.000 server,
  1.000 client].
- `GWC::SIM_FS_DEVICE`: [R, retail 1.000 client]. The scripts that switch the device also call `setFullscreenDevice()`.

</details>

#### `playerPrefs.cs`: the player's own values

**The game writes this file too.** It holds the player's `$client::*` values, such as `$client::Name`. The game runs it
at each entry to the vehicle bay, the screens where a player picks and builds a vehicle.

The first time is at the main menu, after `master.cs` and `autoexec.cs` have run. **So a `$client::` value that it holds
replaces the one you set in `autoexec.cs`.**

| Name | Holds |
|---|---|
| `$client::Name`, `SquadName`, `Team` | who the player is |
| `Vehicle` | a vehicle file, such as `"Myrmidon2.veh"` |
| `InputConfig` | the key map, such as `"Keyboard_Mouse.cs"` |
| `ConnectionType`, `ConnectTo` | the connection; the second as `"IP:<addr>:<port>"` |
| `autoDrop` | first in the file, only when set |
| `GFLServerList0` ... | the column widths of the game's lists |

<details>
<summary>Evidence and details</summary>

- The exe holds `export("$client::*","playerPrefs.cs");` [E]; no stock script writes it.
- Stock `stdlib.cs`'s `loadPlayerPref()` runs it at each entry to the vehicle bay:
  `if( isFile("playerPrefs.cs")) exec( "playerPrefs.cs" );` [S, R]. The first time, and what runs before it: [R, 1.004,
  1.003r and 1.000 clients].
- The values stand in name order, `$client::autoDrop` first when set. The column widths are
  `$client::GFLServerList0` ... (with `...Pos0`, `...Sort`, `...SortInc` in a later form) [R].
- Names are not case-sensitive: `$Client::Camera` and `$client::Name` are written side by side.
- It holds no `$pref::` value. Two installers ship one that does (ATR 2's `Starsiege/playerPrefs.cs`, Nightfall 1.1's)
  [C].

</details>

#### `ircdefaults.cs` and `datIRC.cs`: the Internet Chat

The game has a chat program for IRC, an internet chat service, on its Internet Chat screen. Its settings begin with
`$IRC::`. **They matter only on a player's computer:** no known map, server or mod script reads or sets one.

- `ircdefaults.cs` sets the default values. The game runs it only at a start with no `defaultPrefs.cs`, and from the
  Options screen's DEFAULT button (read in the game's code).
- `datIRC.cs` sets up the preset channels.
- **The game writes every `$IRC::` value into `defaultPrefs.cs`,** and that copy wins over `master.cs` at the
  next start.

| Name | Label or meaning |
|---|---|
| `$IRC::NickName` | NICKNAME: |
| `RealName` | REAL NAME: shown at a channel's join and leave, and to `/whois` |
| `AutoReconnect` | AUTOMATICALLY RECONNECT: |
| `ShowJoinLeave` | "show join/leave messages", in the connect box |
| `Server`, `ServerPort` | the server picked in the connect box's list |
| `Server1`, `Port1`, ... | the CHAT SERVER LIST, numbered from 1 |
| `OnInSim` | DISCONNECT FOR NETWORK GAME: true is No, stay connected; false is Yes |
| `MsgHistory` | no label |

<details>
<summary>Details: <code>ircdefaults.cs</code>, and when it runs</summary>

- "No script reads or sets" speaks of the map, server and mod scripts of the collection this reference counts [S, C].
- `ircdefaults.cs` (in `scripts.vol`, `// Default IRC values`) sets `$IRC::Server = "";`, `$IRC::ServerPort = 6667;`,
  `$IRC::NickName = "";`, `$IRC::RealName = "Starsiege Player";`, `$IRC::AutoReconnect = true;`,
  `$IRC::ShowJoinLeave = true;` [S]. The German disc has `"Starsiege-Spieler"`, the French `"Joueur de Starsiege"` [S].
- No script execs it. The exe runs it on a start with no `defaultPrefs.cs` (the first start, or after the file was
  deleted), before the detail preset, and from the Options screen's DEFAULT button [E, retail 1.000].
- That start-up check runs at the splash screen, so on a client only. A dedicated server with no `defaultPrefs.cs` gets
  no preset and no `IRCDefaults.cs` [E, 1.004; S, `console.cs` loads the splash screen only `if (! $CmdLineServer)`].

</details>

<details>
<summary>Details: the channels of <code>datIRC.cs</code></summary>

- It is the last `exec` of stock `datload.cs` (after `autoexec.cs`). It defines the preset channels as data blocks,
  `IRCChannel channel1` ... `channel6`, each with `name` and `topic` [S].
- The six are `#Starsiege`, `#Starsiege-Beginners`, `#Starsiege-Multiplayer`, `#Starsiege-Squads`,
  `#Starsiege-Tactics`, `#Starsiege-Troubleshooting` [S].
- Every `IRCChannel` block of the collection is named `channel` and a number, 1 to 7 [S, C].

</details>

<details>
<summary>Details: the names and labels, and values that no script names</summary>

- The names are matched to their labels by name only (`gui.strings.cs`; the Pilot Guide's Chat page and its Internet
  Chat connect screen) [S].
- irc.dynamix.com:6667 is always in the connect box's list; the Pilot Guide says it "may not be modified or
  removed" [S].
- `OnInSim` is `IDSTR_DISCONNECT_IN_SIM`. The host and join screens disconnect the chat when a game starts only if it is
  false [E, retail 1.000].
- Copies of `defaultPrefs.cs` that the game wrote (Nightfall 1.1's, an install's) also hold `$IRC::MsgHistory "50"`,
  `$IRC::OnInSim "True"`, `$IRC::Server1 "irc.dynamix.com"`, `$IRC::Port1 "6667"` [C].
- The CHAT SERVER LIST is `Server<n>` and `Port<n>`, numbered from 1: the exe holds `$IRC::Server%d` and
  `$IRC::Port%d`. The connect box's server list and the Options screen read them, and they are written when the Options
  screen is left [E, retail 1.000].
- Stock `gui.strings.cs` names the defaults `IDSTR_DEFAULT_IRC_SERVER` `"irc.dynamix.com"`, `IDSTR_DEFAULT_IRC_PORT`
  `"6667"`, `IDSTR_DEFAULT_IRC_SERVER2` `"irc.won.net"` [S].
- The exe also reads `$IRC::LogFile`, `$IRC::UseLogFile`, `$IRC::censorChannel` and sets `$IRC::InviteChannel`,
  `$IRC::InvitePerson` when the player is invited [E]; no script of the collection names them.

</details>

<details>
<summary>Details: setting <code>$IRC::</code> values and channels in <code>master.cs</code></summary>

- Artimae's 2013 community `master.cs` adds
  `IRCChannel channel7{ name = "#wtc"; topic = "Connect to the new IRC channel."; };`. It also sets
  `$IRC::Server1 = "irc.dynamix.com";`, `$IRC::Server2 = "irc.freenode.net";`, `$IRC::NickName = $client::name;` (its
  comment: "Name you currently use in game is automatically set as your IRC Nickname") [C].
- Stock `console.cs` runs `exec( "master.cs" );` (1.004 line 177, retail 1.000 line 165) before
  `exec( "datLoad.cs" );` (1.004 line 185, retail 1.000 line 173). That runs `autoexec.cs` (and so `defaultPrefs.cs`)
  and then `datIRC.cs` [S].
- So a `$IRC::` value that `defaultPrefs.cs` also holds replaces `master.cs`'s (the later line wins), and `channel7`
  stands beside `datIRC.cs`'s six (another name).
- Pre-release discs: the Players Council beta of 7 Oct 1998 sets `$IRC::server = "198.74.38.222";` in `console.cs`. That
  of 28 Oct 1998 sets `$IRC::Server = "us.undernet.org";` and `$IRC::PresetChannels = "#starsiege;";` in
  `IRCDefaults.cs` [S, pre-release].

</details>

#### `prefs133.cs` … `prefs333.cs`: the detail presets

These are seven stock settings of the four detail sliders, for slow to fast processors. **You need none of them in a
script.**

At a start the game runs one only when there is no `defaultPrefs.cs`, so mostly at the first start. A player's own
`defaultPrefs.cs` is never replaced by a preset at a start. The Options screen's DEFAULT button runs one too.

**On a processor above 450 MHz retail 1.000 looks for a preset that does not exist.** The sliders then keep the values
built into the game (read in the game's code, not run).

<details>
<summary>Evidence and details: the values, and which preset for which processor</summary>

- Scenery, vehicle and effects are `"0.0"` in 133 and 166, then `0.45`, `0.59`, `0.69`, `0.85`, `0.95`; `autoDetail` is
  `0.0` to `0.3`. The other options are the same in all (`packetRate` `"10"`, `RecordTimeOut` `"0"`, the volumes). No
  script runs them [S].
- The exe runs one only on a start with no `defaultPrefs.cs`, at the splash screen, so on a client only [E, retail
  1.000; the splash screen E, 1.004]. The Pilot Guide: "Starsiege auto-detects your system capabilities the first time
  you run the game and sets your initial defaults accordingly" [S].
- It measures the processor's clock in MHz (500 ms; one with no clock counter counts as 166), runs
  `exec("IRCDefaults.cs");`, then the preset, then `saveDefaultPrefs();` [E, retail 1.000].
- The preset by clock: up to 140 MHz `prefs133`, 172 `prefs166`, 210 `prefs200`, 240 `prefs233`, 280 `prefs266`, 310
  `prefs300`, 450 `prefs333` [E, retail 1.000].
- Above 450 MHz retail 1.000 runs `exec(prefs0);`, a file the game does not ship, so the sliders keep the exe's own
  values [E, retail 1.000; not run].
- The Options screen's DEFAULT button measures again and runs `exec("Prefs%i.cs");` and `exec("IRCDefaults.cs");` [E,
  retail 1.000].

</details>

### 2.5 A player in a Flyer

A Flyer is a vehicle that flies, such as the Banshee. Dynamix never made Flyers fully playable. The community has made
them partly so, and this section says what a map script must do for it.

**Know this first: a player's Flyer can end the server at its first drop.** That happened in some runs and not in
others. It can also be placed too high (read in the game's code). No script can set the value that causes it ("The
danger at a drop", below).

#### What a map needs

1. **Allow the Flyer's id,** outside any function of the map's script: `allowVehicle(9, true);` for the Banshee. On a
   dedicated server this needs no `focusserver()`.
2. **Give the vehicle an order when it is added,** so that it takes off. This is the community's line:

```
function vehicle::onAdd(%vehicleId) { order(%vehicleId, guard, 0); }
```

3. **Copy the body of the earlier `vehicle::onAdd()` into yours.** Yours replaces it, and what it did would be lost
   (section 2.1). The line above also gives the order to every vehicle that is added, not only to Flyers.
4. **See to it that the player's Flyer has a computer** (below).

**The throttle does nothing:** the server keeps the autopilot on for every Flyer. Pitch and roll work once the player
binds keys to them (both read in the game's code).

The community's file `enableFlyers.cs` also reloads the weapons. A timer in it calls `reloadObject(%vehicleId, 99999)`
every 5 seconds for each player's Banshee, Knight's Banshee or Advocate, three of the Flyers.

<details>
<summary>Evidence and details: <code>enableFlyers.cs</code> and the run</summary>

- That Dynamix never made Flyers fully playable, and the community partly so: [C].
- `enableFlyers.cs` is in the MIB Flyer Expansion Pack 2.0; the same code is in Com. Sentinal's SentMod. It is run "at
  the top of your map's script" or from the console. It calls `allowVehicle` for the eleven flyer ids between
  `focusserver();` and `focusclient();`, and its comments give each other part its job [C].
- "Let flyers take-off on spawn" is the `vehicle::onAdd()` above. It replaces the chain's `vehicle::onAdd()` [C].
- "Auto-reload for the flyers": a `schedule`d `autoReload()` reloads every player's Banshee, Knight's Banshee or
  Advocate every 5 s (`reloadObject(%vehicleId, 99999)`) [C].
- `isFlyer(%vehicleId)` there is true when `getVehicleName(%vehicleId)` reads `Banshee`, `Knight's Banshee` or
  `Advocate`. The copy in the M.I.B. Map Pack 6-1 reloads every player's vehicle, with no `isFlyer()` test [C].
- With `allowVehicle(9, true);` at the top level of the map's script (no `focusserver()`, on a dedicated server) and
  that `vehicle::onAdd()`, a player's Banshee took off and flew on, also after the client posted speed 0 and stop [R,
  1.000 server, 1.003r client].
- The throttle, the pitch and the roll: [E, 1.004].

</details>

#### A Flyer needs a computer

A computer is one of the parts a vehicle carries. A Flyer without one is refused in the wait room, the screen
before the drop, with "THIS VEHICLE IS UNPILOTABLE BECAUSE IT DOES NOT HAVE A COMPUTER.", and nothing drops.

With computer 801 in that place it flew.

The stock Banshee has no computer. The game ships no loadout file (a vehicle with its parts chosen) of a Flyer either.
So the player needs a vehicle file of a Flyer with a computer in it.

<details>
<summary>Evidence and details</summary>

- The refusal, and the flight with computer 801 in that mount: [R, 1.000 server, 1.003r client].
- The stock Banshee 9 gives its computer mount nothing (`defaultMountables( 100, 200, 0, 926 )`, stock
  `datFlyer_tr_bans.cs`; the data skill, Weapons and projectiles, "Both stock Banshees") [S].
- Stock has no loadout file of a Flyer [S]; the xj9 mod ships 46, 36 of them Banshees [C]. The file that flew was built
  from stock `HA1.mis`'s Banshee record.
- Stock `gui.strings.cs` has the same kind of text for a missing reactor and engine (`IDSTR_MISSING_REACTOR`,
  `_ENGINE`, `_COMPUTER`) [S].

</details>

#### The danger at a drop

**The server ended in some runs as a player with an armed Banshee pressed JOIN GAME.** In others it did not.

The cause is the Flyer's collision radius, a size the game uses to place a vehicle. Nothing sets it for a Flyer, so it
is whatever was in memory when the server started (read in the game's code). **No script can set it.**

<details>
<summary>Evidence and details</summary>

- `flyerColl`, the line of a Flyer's data for its collision, sets no collision radius. So a Flyer's radius keeps
  whatever was in memory when `datVehicle.cs` ran, once per server process, and the placement at a drop point adds it to
  the height (the data skill, `flyerColl`) [E, retail 1.000 and 1.004, and a crash dump].
- Seen: the server ended (exit code 0xC0000005) as the player of an armed Banshee pressed JOIN GAME, in some runs and
  not in others [R, retail 1.000 server, 1.003r client].

</details>

#### A new vehicle in the vehicle lab's list

The vehicle lab is the screen where a player picks and builds a vehicle.

**A new vehicle shows in its list only as a `.fvh` file in the player's own `Vehicles\` folder.** That
list is, name for name, the `Vehicles\*.fvh` files from A to Z. Defining a new id and allowing it is not enough, and no
error tells you so.

To make the file, a script writes a vehicle with `storeObject()` into `Vehicles\`. It then appears under the file's
name. On a player who joined, the list comes from their own folder, not from the server's.

<details>
<summary>Evidence and details</summary>

- A Flyer 47 that a hosting client's start-up script defined (`buildFlyer(47, file)`, the stock Banshee's data) and
  allowed (`allowVehicle(47, true)`) printed no error and was not in the list [R, 1.000 client hosting].
- A `.fvh` written by `storeObject` into `Vehicles\` appears in it, on a joined client from the client's own folder (the
  data skill, "Adding or changing a vehicle").
- The mods do it so: modherc.txt ("If you use the fvh it will be in your default vehicle directory"), Shadow Army Mod's
  flyreadme.txt, the advanced_flyers and SS_Skin_Mod_V2 readmes, Krystal Mod's notes [C].
- Nova's library (`Nova_LibExt.cs`, run with Memstar) writes one per new id: `newObject` of the id,
  `storeObject(<vehicle>, "mods\\session\\<name> [ID-<id>].fvh")`, `deleteObject`. Then `setVehicleDir()`, not a retail
  command, points the list at that folder [C].

</details>

#### The Banshee's bombs

**The Banshee's two weapons, ids 10 and 11, are bombs, and only partly implemented.** No stock mission or multiplayer
map uses them, and the stock Banshee does not carry them.

- Each shot takes one from the count on each weapon panel.
- No bomb is drawn falling, neither from the cockpit nor from the outside view.
- It reaches the ground and hits all the same. The script gets `vehicle::onAttacked` for the vehicle below, naming the
  Banshee.
- **Not known:** what decides where a bomb comes down, ahead along the Flyer's motion or at the release point.

<details>
<summary>Evidence and details</summary>

- Only partly implemented, and used nowhere in stock: the data skill, Weapons and projectiles, "The two bombs". Stock
  `datProjectile.cs`: "launched with zero velocity and accelerate only due to gravity" [S].
- The outside view is Ctrl+O, `IDACTION_ORBIT_CAMERA`, as stock `keyMaps\EarthSiege2.cs` binds it [R; S].
- Released about 98 m up, a bomb called `vehicle::onAttacked` on a vehicle below about 4.4 s later. A Herc 33 lost no
  armor; a Talon with no shield was destroyed [R, retail 1.000 server, 1.003r client].
- That Banshee had 10 and 11 fitted in its vehicle file, with computer 801 [R]. The stock one carries neither
  (`defaultWeapons( 127, 127 );`, `datFlyer_tr_bans.cs`) [S].

</details>

## 3. Objects, ids, players and teams

Everything on a map is an object with a number, its **id**: buildings, vehicles, groups, triggers. You need this
section whenever a script must find something, act on it, or tell whose it is.

The four rules that prevent most mistakes:

1. Name a map object by its full path, `"MissionGroup\\Blue Base\\gate"`, or by its id.
2. Test with `isObject()` before you use an id.
3. A player and their vehicle are two objects, each with its own number.
4. Compare teams with a starred tag, `getTeam(%id) == *IDSTR_TEAM_RED`.

**In this section**

- Objects: [paths and ids](#object-paths-and-ids), [ids that name nothing](#an-id-that-names-nothing),
  [walking a group](#walking-a-group), [drop points](#drop-points),
  [buildings and generators](#buildings-generators-and-moved-objects)
- People: [players and vehicles](#a-player-and-the-vehicle-are-two-objects),
  [the `playerManager::` commands](#what-the-playermanager-commands-give), [teams](#teams-in-a-script),
  [deathmatch](#deathmatch-and-team-deathmatch)
- Client scripts: [your own vehicle](#on-a-client-your-own-vehicle),
  [no `MissionGroup`](#a-joined-client-has-no-missiongroup),
  [`remoteEval()`](#remoteeval-calling-a-function-on-the-other-side),
  [joining and dropping in](#joining-and-dropping-in-by-script), [the drop hook](#the-clients-drop-hook)
- The client's screen: [values the game keeps](#values-the-game-keeps-for-a-client-script),
  [the frame hook](#the-frame-hook-gameendframe), [the display device](#the-display-device),
  [the frame rate](#what-a-clients-frame-rate-follows)

### Object paths and ids

**Map objects** get their names in the mission editor. A script finds one by its path, which starts at `MissionGroup`,
the group that holds the whole map:

```
%gate = getObjectId("MissionGroup\\Blue Base\\gate");
%gate = getObjectId("MissionGroup/Blue Base/gate");
```

- Both slashes work. Inside `"..."` a backslash must be doubled. A name may hold spaces.
- **An id, the id as text, a `\\` path and a `/` path all work** for `getObjectId`, `isObject`, `getPosition`,
  `deleteObject`, `order` and `setPilotId`.
- **A bare name such as `"h1"` does not work** once the object is in `MissionGroup`. `getObjectId()` then gives
  nothing.
- **`getTeam()` wants the id.** Given a path it reads `Neutral`, whatever the team. Write `getTeam(getObjectId(path))`.
- **A group is passed as its path:** `order($herc, Guard, "MissionGroup/patrolPath")`. A group is a folder of objects,
  or of path markers.
- **Do not write the editor's number into a script.** The number beside an object in the editor can change each time
  the mission loads.

<details>
<summary>Evidence and details</summary>

- Both slash styles appear in stock scripts [S].
- What works with ids and paths, and that a bare name does not: [R, 1.003r and 1.000]. The case is the same for an
  object placed in the editor and for a script-made Herc moved into a group. `order` prints
  `parseOrder: unable to locate primary object`.
- `getTeam` with a path: [R, 1.003r and 1.000].
- `getObjectId(0)` is 2048 and `isObject(0)` is `True` [R, 1.003r and 1.000].
- `order($herc, Guard, "MissionGroup/patrolPath")` [S].
- The editor's number, shown beside an object in the tree view, "is usually the same, but can change each time you load
  the mission" [S, Mission Editor readme]. Dynamix's DrAwkward on the tJY forum (1999): "dont use this number to
  script. It can change when the mission is reloaded." [C].
- Type the number at the console to test: `damageObject(8284, 1000);`, `echo(getPosition(8282, z));`. A script names
  the object by its full path: `damageObject("MissionGroup/RedBase/Command Center", 1000);` [S].

</details>

#### A vehicle your script just made

**It answers to its bare name only until it is put in a group.** So keep the id that `newObject()` returns:

```
%v = newObject("MyHerc", Herc, 33);
addToSet("MissionGroup", %v);
redrop(%v);   // puts it at a drop point
```

After the first line, `getObjectId("MyHerc")` gives the vehicle's id. After the second line it does not, and `%v` still
does.

<details>
<summary>Evidence and details</summary>

- True of `newObject("Name", ...)` and `loadObject("Name", ...)` [R, 1.004, 1.000 and 1.003r]. The new vehicle sits at
  the root of the object tree.
- Before the move: `getObjectId("MyHerc")` gives its id, `isObject(MyHerc)` is True, and `MyHerc.mark` is the same
  dot-operator variable as `%v.mark`.
- After `addToSet("MissionGroup", %v)` the same reads give `False` with `Could not locate object: MyHerc`.

</details>

### An id that names nothing

**Test `isObject()` first, and never read a command's return value as success.** Given an id or a path that names no
object, a command may print a line in the console, and the script goes on. Some commands even return a true value.

```
if (isObject(%v))
   setPosition(%v, 0, 0, 200);
```

This was read in the game's program and has not been tried in a run.

<details>
<summary>Details: what each command returns for an id that names nothing</summary>

All of it [E, retail 1.000 and 1.004; not run].

- The line is only a print, such as `isGroupDestroyed: object not found: <id>`.
- `"true"`: `getPosition()`, `setPosition()`, `orbitCamera()`, `warpObject()`, `playAnimSequence()`,
  `stopAnimSequence()`, `editWG()`.
- `"True"`: `listObjects()`, `inspectObject()`.
- `0` or `False`: the others, among them `isObject()`, `getGroup()`, `isMember()`, `deleteObject()`, `storeObject()`,
  `focusCamera()`, `orbitPlayer()`, `setHercOwner()`, `setTurretOwner()`, `redrop()`, `cloneVehicle()`,
  `getVehicleName()`, `getWeaponCount()`, `getWeaponId()`, `getComponentCount()`, `getComponentId()`,
  `setShapeVisibility()`, `setVehicleRadarVisible()`, `forceScope()`, `playerManager::vehicleIdToPlayerNum()` (`0`).
- `addToSet()` returns `False` but still adds the members that exist.
- `objectsWithinRadius()` skips the id and counts the others.
- `isGroupDestroyed()` stops at that id (section 5).

</details>

### Walking a group

To visit every object in a group, ask for the first one, then for the one after it, until the answer is 0:

```
%o = getNextObject(%group, 0);
while (%o != 0)
{
   echo(getObjectName(%o));
   %o = getNextObject(%group, %o);
}
```

- **Do not delete an object during the walk.** Delete it afterwards.
- **To delete every object in a group,** ask `getNextObject(%group, 0)` again after each delete.
- **A walk can fail to end, and the server then hangs.** This happened once, on a community map; the cause is not
  known. A count limit in the loop would guard against it. That is a proposal, and no known script does it.
- `getGroup(%obj)` gives the group an object is in, and `getObjectName(%id)` gives its name.
- **Inside an `onDestroyed()` handler `getGroup()` still gives the destroyed object's group.** (A handler is a callback
  written for one kind of event.)

<details>
<summary>Evidence and details</summary>

- The walk with `getNextObject()`: [S].
- Deleting in the walk: `getNextObject(%group, %o)` with `%o` just deleted begins again at the first child, so children
  that are kept are met again [E, 1.004 and retail 1.000; not run]. With the next child read before the delete, a child
  was left unreached [R, retail 1.000].
- Deleting every child: the MissionCleanup loop does it this way.
- The walk that did not end: `getNextObject` over the map's own groups handed back two non-vehicle objects in turn, and
  the server hung [R, 1.004]. A proposal, in no script of the corpus (the collected scripts): give such a loop a count
  limit, or walk the map's own list of its vehicles instead.
- `getGroup()` and `getObjectName()`: [E].
- `getGroup()` inside `onDestroyed()` [S]: stock `HE1.cs` tests `if (getGroup(%this) == $delta)` in
  `cybrid::vehicle::onDestroyed(%this, %who)`, `HC2.cs` `if( getGroup(%this) == $nexusGroup )` in its own, and
  `ce4.cs`'s `base::structure::onDestroyed(%this,%who)` calls `destroyGroup(getGroup(%this));`.

</details>

### Drop points

A drop point is a marker where vehicles arrive on the map. Drop points stand in groups, and a group's points are used
in turn: the first vehicle at the first point, the second at the second. After the last comes the first again.

- A vehicle faces the way the point's arrow points.
- A point with a vehicle standing on it is skipped. When every point is taken, the last one tried is used.
- **The group follows `$server::TeamPlay`,** the server setting for team play:

| `$server::TeamPlay` | Where a vehicle drops |
|---|---|
| true | at its team's group: `DropPointGroup1` Yellow, `DropPointGroup2` Blue, `DropPointGroup3` Red, `DropPointGroup4` Purple |
| false | at `MissionGroup\DropPointGroup`, whatever its team |

- A missing or empty group falls back to every drop point of the map.
- Two Dynamix documents swap Blue and Red (2 for Red, 3 for Blue). Dynamix's own map follows the table above.
- **Keep nothing but drop points in a drop-point group.** With anything else in it a joining vehicle can land at a
  random spot, and the server can end. (Read in the program, not tried in a run.)

A script walks a drop-point group like any other group, and can read or move each point:

```
%ob = getNextObject("MissionGroup\\DropPointGroup", 0);
```

Then `getPosition(%ob, x)` and `setPosition(%ob, ...)`, and the next point with
`getNextObject("MissionGroup\\DropPointGroup", %ob)`.

<details>
<summary>Evidence and details</summary>

- The turn and the arrow: [S, Mission Editor readme]. Taken points: [E, retail 1.000 and 1.004].
- A group that is not an `ESDropPointGroup` starts at a random member [E, retail 1.000].
- Which group is used, and the fall-back: [E, 1.004].
- Anything else in the group [E, retail 1.000, not run]: the game asks every member for its place. A member that gives
  none (anything that is not a marker) leaves the place unset.
- Moving the points: Tem's `moveDPG()` in `DM_City_moving_code.cs` moves a city and its drop points together. It reads
  `x`, `y`, `z` and `rot` [C].
- `mis_tree.py --find DropPoint map.mis` lists a map's drop points with their groups (`--groups` the groups only).

**The group numbers in maps and documents**

- Stock `WAR_Martian_Standoff.mis`, Red against Yellow, holds only groups 1 and 3 [S]. The community's AI maps send
  Red to `"MissionGroup/DropPointGroup3"` (`$redHercDropGroup` in `WAR_AI_vs_Human.cs`) [C].
- Dynamix's Mission Editor readme and `STDLIBIN.DOC` give 2 for red and 3 for blue, which their own map does not
  follow.
- Of the 24 retail multiplayer `.mis` files, 20 hold `MissionGroup/DropPointGroup` and `DropPointGroup1`..`4` (class
  `ESDropPointGroup`), 3 only `1`..`4`, and `WAR_Martian_Standoff.mis` only `1` and `3` [S].

</details>

### Buildings, generators and moved objects

Three things about the objects a map is built of. A **StaticInterior** is a building made from a `.dis` file. A
**StaticShape** is a fixed shape, made from a `.dts` file.

- **Switching off `sensorable` hides a building from the radar.** It is a flag in the mission editor's inspector. The
  building still stops vehicles and shots, and a target behind it can still be selected. Not run: whether an AI sees or
  shoots through it.
- **`damageObject()` on a Zen generator placed in the map destroys that one only.** No chain of explosions was seen. Not
  run: a generator destroyed by weapon fire.
- **A map object that was just moved still reads its old place.** `getPosition()` in the same moment as `setPosition()`
  gives the old one; 2 seconds later it gives the new one.

<details>
<summary>Evidence and details</summary>

**`sensorable`**

- Radar, blocking and targeting of a StaticInterior: [R, 1.000 server, 1.003r client]. With the flag on, the building
  is a mark on the radar. With it off, it is not drawn there. It still stops a Herc driven into it and a Laser shot at
  a target behind it.
- SLaSh's `Mapper's_Lounge.cs` tells its players that "making objects un-sensorable helps to reduce map lag" [C]. On
  the client's frame rate it made no difference a run could measure, and 95 StaticInteriors in view took about 1 fps
  off [R, 1.000 server, 1.003r client, nothing moving].
- Not measured: the server and the link. Not run: whether an AI sees or shoots through an interior with it off.

**Generators**

- One generator only, no chain: [R, retail 1.000 server, 1.003r client; not run: weapon fire].
- sshmaps' `CTF_Fortresses map info.txt` (/ {HM} Sabre -*-) says destroying the base's Zen power generators "may cause
  lag" and that damage to one "will set off a chain reaction" [C].
- In that run, 30 of them (StaticShapes `xzen_dark.dts`) were destroyed in front of a joined client, by stock `CE2.cs`'s
  call `damageObject(<generator>, 50000)`. That did not lower its frame rate, and no structure handler ran (section 4,
  the `structure::` row).

**A moved object**

- A StaticShape of the `.mis` read back by `getPosition` in the tick (one step of the game's clock) of its
  `setPosition`, and 2 s later: [R, retail 1.000]. A nav marker just moved does the same.

</details>

### A player and the vehicle are two objects

A **player ID** is the number of a person on the server: 2049, 2050 and so on. A **vehicle ID** is the number of the
Herc, tank or flyer they drive. Do not use one in place of the other.

- **A join is not a spawn.** A player joins first, with no vehicle. Their vehicle arrives later, when they drop in.
- **Each command wants one of the two:**

| Commands | Give them |
|---|---|
| `say`, `messageBox`, `setHudTimer`, `fadeEvent`, `playSound` | a player ID |
| `getTeam`, `setPosition`, `healObject`, `order` | a vehicle ID or an object's id |
| `postAction` | the ID of a vehicle that exists |

- **To convert,** use `playerManager::vehicleIdToPlayerNum(%veh)` and `playerManager::playerNumToVehicleId(%player)`.
- **To tell a person from an AI,** test the player ID. It is 0, which reads as false, for an AI vehicle:

```
%player = playerManager::vehicleIdToPlayerNum(%vehicle);
if (%player)
   say(%player, 0, "You are a player.");
```

- **What must outlive the vehicle is kept on the player.** A dot-operator variable on a vehicle ID goes with that
  vehicle, and `%destroyer.points` is not `%player.points`.
- **The server itself is number 2048.** It acts as a player, and AI vehicles belong to it.
- A client script that acts at a join must still wait for the vehicle.

<details>
<summary>Evidence and details</summary>

- The host of a non-dedicated game is 2049 [R, 1.004].
- Keep it on the player: [C] ([`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md), "Players, vehicles and AI").
- `order()` and `setPilotId()` given a player's own vehicle act on it too (section 6).
- `postAction`: section 5, "Vehicle actions and client input".
- At a join the engine calls `InitQuickChat()` on the client, after `JOIN:`. There is no vehicle then.
- An AI vehicle's side in the console's `KILL` line is 2048 [R, 1.003r].
- An AI vehicle's pilot is only a name on the vehicle: `getHUDName(%veh)` returns that pilot name.
- `if (%player)` as the test for a person: [C, `OVStdLib.cs`].

</details>

### Loop over the players

To do something for everybody on the server:

```
%count = playerManager::getPlayerCount();
for (%i = 0; %i < %count; %i++)
{
   %player = playerManager::getPlayerNum(%i);
   %vehicle = playerManager::playerNumToVehicleId(%player);
   // ...
}
```

A player in the loop may have no vehicle, or a destroyed one. Test `%vehicle` with `isObject()` and
`isGroupDestroyed()` before you use it.

### What the `playerManager::` commands give

Write `playerManager::` in front of each name, as in the loop above. The **wait room** is the screen a player sees after
joining, with the JOIN GAME button. In the **vehicle bay** they choose their vehicle.

| Command | Gives | Watch out |
|---|---|---|
| `getPlayerCount()` | the number of joined players | AI are never counted |
| `getPlayerNum(%i)` | the player ID at place `%i`, counted from 0 | 0 past the last player |
| `getPlayer(%i)` | the player's name | `true` past the last player |
| `vehicleIdToPlayerNum(%veh)` | the player ID of a player's vehicle | 0 for everything else |
| `playerNumToVehicleId(%player)` | the vehicle ID | empty in the wait room before a vehicle exists; later it can be a wreck |

- **After the player's vehicle is destroyed, `playerNumToVehicleId()` goes on giving the wreck's id.** It does so even
  when the player is back at the vehicle choice.
- **A player who goes back to the wait room is still counted, and their vehicle still exists.** They do this with Esc,
  then YES. If they enter the vehicle bay from there, that vehicle is destroyed and `vehicle::onDestroyed()` runs.
- What `playerNumToVehicleId()` gives for a player who went back to the wait room was not run.

<details>
<summary>Evidence and details</summary>

All from [R, 1.004 and 1.000, one client joined], unless a line says otherwise.

- `vehicleIdToPlayerNum()` is 0 for an AI Herc, a Herc given no `setPilotId()`, a turret, a shape, a marker, a group,
  2049 itself, 2048, 0, -1 and text. It prints `vehicle id N not found` for a non-vehicle. For a player's wreck it
  still gives the player.
- `playerNumToVehicleId()` is empty for a player in the wait room and for anything but a player ID.
- `getPlayerNum(i)`: a text index reads as 0.
- `resetPlayerManager()` called mid-mission changed nothing these commands read.
- **Back to the wait room:** Esc, then YES to "Would you like to exit to the wait room?". `isObject` of the vehicle is
  True. After the wait room's EXIT GAME both player and vehicle are gone [R, 1.000 server, 1.003r client].
- A community arena (Gladiator, Mars Systems) warns its players in its `messagebox` texts: "DO NOT PRESS ESCAPE & EXIT
  TO WAIT ROOM" [C].

</details>

### Teams in a script

A team is a piece of text: `getTeam(%id)` gives it, and `setTeam(%id, %team)` takes it. The text comes from a **tag**,
a name that starts with `IDSTR_` and stands for a line of text. With a star in front, the tag gives the text itself:

```
if (getTeam(%vehicle) == *IDSTR_TEAM_RED)
   setTeam(%vehicle, *IDSTR_TEAM_BLUE);
```

| Team | Compare and assign with | Team number |
|---|---|---|
| Yellow | `*IDSTR_TEAM_YELLOW` | 1 |
| Blue | `*IDSTR_TEAM_BLUE` | 2 |
| Red | `*IDSTR_TEAM_RED` | 4 |
| Purple | `*IDSTR_TEAM_PURPLE` | 8 |
| none (neutral) | `*IDSTR_TEAM_NEUTRAL`, for `setTeam()` only | none |

- **`say()` is the exception.** To speak to a team it wants the tag without the star (section 5).
- **`getTeam()` of a neutral object returns `False`,** not the neutral team's name. A comparison with
  `*IDSTR_TEAM_NEUTRAL` never matches it.
- **`"Yellow"` is not a team, `"Yellow Team"` is.** With a wrong text `setTeam()` leaves the object neutral.
- A new Herc is Yellow until a `setTeam()`. A new StaticShape is neutral; in play it keeps the team
  it is given.
- **`setTeam()` does nothing on a group.** By a reading of the program it does nothing on a building (a StaticInterior)
  either; that was not run, and the checker `cs_lint.py` warns about it.
- `getTeam()` also takes a player ID, and gives that player's team.
- **A team closed to players is not closed to AI.** Your script can still put AI on it.

<details>
<summary>Evidence and details</summary>

- `getTeam` of a neutral object: [R, 1.004; 1.003r and 1.000]. `setTeam` with `*IDSTR_TEAM_NEUTRAL`, an unstarred tag,
  `"Yellow"` or 0 leaves `getTeam` reading `False`; the text `"Yellow Team"` works like the starred tag.
- `getTeam` given a player ID: [R, 1.004]. Given a path string, a group or 0 it reads `Neutral` (use the id).
- A new Herc is `Yellow Team` before any `setTeam`, a new StaticShape `False`; `setTeam` on a SimGroup (a group) does
  nothing [R, 1.003r and 1.000].
- `setTeam` on a `.dis` building does nothing [E, 1.004; not run]. In play a StaticShape keeps the team it is given
  [R, 1.003r and 1.000]. On a map built by script in the mission editor Pincushion found it sticks to neither [C]
  ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4, "`setTeam` on a building"). In the maps they saved, every `.dts` shape has its team and no `.dis`
  building [C].
- **There are four team bits,** 1, 2, 4 and 8 [R, 1.004 and 1.000; E, retail 1.000 and 1.004]. For 0, 3 and 16 to 256
  `getTeamNameFromTeamId()` returns `False`, and `setTeam()` with that makes the object neutral [R, 1.004 and 1.000].
- Which colours players may join is set by the server's `$server::AllowTeam<Colour>` (section 2.3, "What the config is
  read for") and, on the Create Game screen, by `$server::disableTeam<Colour>` (section 2.1).
- AI on a closed team: Overrun's `Server_OV.cs` allows Purple only, and its AI attackers are Red
  (`setTeam(%vid, *IDSTR_TEAM_RED);`, `OVStdLib.cs`) [C].

</details>

### Deathmatch and team deathmatch

A map on the stock library `DMstdLib.cs` can be played both ways. `$server::TeamPlay` decides: false is deathmatch,
true is team deathmatch. (**Stock** means made by Dynamix and shipped with the game.)

- **Without team play every player is Red.** A script's AI keep the team the script gives them, or Yellow if it gives
  none.
- **Without team play everyone fights everyone.** Every team is hostile to every other and to itself, so AI of one
  colour fight each other too.
- **With team play each colour keeps together,** and players keep their teams.
- A dedicated server takes the setting from its server file, a hosted game from the Create Game screen's game type
  (section 2.0).

<details>
<summary>Evidence and details</summary>

- Players on Red: the engine puts every new player on Red and accepts a later team request as sent [E, retail 1.000
  and 1.004]. `DMstdLib.cs`'s `vehicle::onAdd()` sets a player's vehicle Red again when `$server::TeamPlay != true`
  ("shouldn't have to do this, but oh well"). It returns first for a vehicle with no player
  (`if(%player == 0) // that's the server`) [S].
- The community's deathmatch maps give their AI a colour of its own: Purple in Gen. Raven's `DM_Death_From_Above.cs`
  and Orogogus's `HercRace.cs`, Yellow in dolf kooz's `santagoad.cs`. Nearly every corpus script that makes a vehicle
  calls `setTeam()` (164 of 174) [C].
- Everyone hostile to everyone: [R, 1.003r and retail 1.000; E, retail 1.000 and 1.004].
- A script that orders the AI's target each round keeps them on the player, except while it has none to give [R, retail
  1.000] ([`starsiege-ai-pilots`](AI_PILOTS.md), section 5).

</details>

### On a client: your own vehicle

This part is for **client scripts**, which run in the player's own copy of the game. There, the player's vehicle is the
first object of the group `squad`. Most scripts wrap it in a helper, as {GotLag?}'s GLClient.cs does:

```
function ClientVeh() { return GetNextObject("squad",0); }
```

**Test it before use:** `if (isObject(ClientVeh()))`.

- **A vehicle's id on a client is the client's own, not the server's.** Never send it to the server as if it were the
  same.
- **In the vehicle bay the call already gives an object,** at 0 0 0. A script that drives the vehicle waits for a
  non-zero position.
- **The client's target** is `getTargetId(getNextObject(squad, 0))`.
- **Another player's vehicle** is found by looping vehicle IDs through `playerManager::vehicleIdToPlayerNum()`.
  `playerNumToVehicleId()` does not answer on a client.
- The single-player scripts walk the group `PLAYERSQUAD` instead.

An example that posts actions to its own vehicle once at each spawn: `examples/ss_spawn_setup.cs`, with
`examples/ss_spawn_setup_hook.cs`.

<details>
<summary>Evidence and details: how the community's client scripts write it</summary>

- `getNextObject("squad", 0)` [C]. Every client script of the corpus that finds its own vehicle uses this form, the
  group written bare (`Squad`) or quoted (`"squad"`): {GotLag?}'s GLClient.cs, SQCGen, the quickchat.cs of
  RavensQchats and SentsQchats, RearView.cs, TargetInfo.cs, TargetInfoGL.cs, VirtualHud.cs, RocksSock.cs, Starsiege
  Nova.
- The test: `if(isObject(getnextobject(squad,0)))`, in Starsiege Nova's `Nova_Lib.cs` before its
  `postAction(getnextobject(squad,0), IDACTION_ZOOM_ADJ, -1)`; TargetInfo does the same [C].
- An object at 0 0 0 in the vehicle bay: [R, stock 1.004 client].
- Other helpers: `qcx::clientVid()` (SQCGen: "credit to GotLag"), `findMyVehicle()` (RavensQchats' quickchat.cs:
  "Thanks to {GotLag?} for the simplified version"). The same quickchat.cs keeps the older way, `oldFindMyVehicle()`:
  `for(%i=8000;%i<10000;%i++)` until `playermanager::vehicleidtoplayernum(%i)` equals `nameToId()` [C].
- Different ids: the same vehicle was 8241 on the server and 8247 on the client [R, 1.000 server, 1.003r client].
- Looping for another player's vehicle: SQCGen 4.0, [OF]Pincushion [C].
- `getVehicleName` returns `False` for an object that is not a vehicle [R, 1.003r]; on a pure client it answers with
  the vehicle type's name (`Emancipator`, `Paladin`).
- The single-player walk: `while(%cm = getNextObject(getObjectId("PLAYERSQUAD"),%cm))` (stock `missionStdLib.cs`,
  campaign `ce4.cs`) [S].
- What `examples/ss_spawn_setup.cs` posts: thermal diffuser, ECM, shield focus and tracking, a target, the firing
  chains.

**The target** [C]

- RocksSock.cs, TargetInfo.cs and VirtualHud.cs use it. RocksSock.cs: "Fulgore showed me this little trick.  It
  returns the vehicleID of whoever I have targeted.  The other 'correct' function-call only works on the server I
  guess."
- Its name: `GetVehicleHudName(GetTargetID(GetNextObject(Squad,0)))!="Unknown"` (TargetInfoGL.cs), `gethudname(%close)`
  (RavensQchats' quickchat.cs).
- TargetInfoGL.cs draws only
  `if((!IsObject(MissionGroup)) && (IsObject(Ghostgroup)) && (IsObject(GetNextObject(Squad,0))) && ...)`.

</details>

### A joined client has no `MissionGroup`

**Test `isObject(MissionGroup)` before a client script names a path under it.** The map's objects are on the server. A
client that asked for a path under `MissionGroup` froze, and the server dropped the player.

```
if (isObject(MissionGroup))
   %terrain = getObjectId("MissionGroup\\world\\terrain");
```

By a reading of the program, a joined client's script breaks off when it calls one of fourteen commands,
`getObjectId()`, `getDistance()`, `isShutdown()` and `getTeam()` of a vehicle among them. That was not run. The list,
and what client scripts use instead: [`client-server.md`](../skills/starsiege-cs-scripting/references/client-server.md), section 1.

<details>
<summary>Evidence and details</summary>

- `isObject("MissionGroup")` reads `False` on a joined client. `getObjectId("MissionGroup\\world\\terrain")` froze it:
  no result, no later frame; the server dropped the player after its timeout [R, retail 1.000 client and server].
- The community's client scripts test with `isObject()` first. Not run: other paths, other commands.
- The fourteen commands look only in the server's world and do not test that there is one, so the script of a joined
  client breaks off at the call [E, 1.004, not run].

</details>

### `remoteEval()`: calling a function on the other side

`remoteEval()` lets the server run a function on a client, and a client run one on the server. The function on the
other side must have `remote` in front of its name:

| You write | The other side runs |
|---|---|
| on the client: `remoteEval(2048, MyA, "x", 7)` | on the server: `remoteMyA(2049, "x", 7)` |
| on the server: `remoteEval(2049, MyB, "y", 8)` | on the client: `remoteMyB(2048, "y", 8)` |

- The first argument is the target: 2048 for the server, a player ID for a client.
- **The function gets the sender's number first,** then your arguments.
- **It runs later,** after the sender's script has returned. Every call returns `True`, so that says nothing about
  success.
- **Anybody can call a server's `remote...` function.** By a reading of the program nothing filters
  the name, so the function must check who calls it, by the sender's number it gets first.

<details>
<summary>Evidence and details</summary>

- The rule, `remoteEval(target, Name, args…)` runs `remoteName(<sender's id>, args…)` on the target, and the two
  examples: [R, 1.003r client with a 1.003r and a retail 1.000 server, the same lines].
- A plain `MyA` never ran. A name with `::` is kept (`remoteRI::Thing`).
- With no such function the receiver prints `remoteName: Unknown command.`. Target 0 or the sender's own id prints
  `remoteEval: bad managerId.`.
- `remoteEval(target, "eval", "Fn", …)` comes back: it runs the sender's own `remoteFn` (Rock's ping, the quick chats'
  ping) [R, 1.003r].
- Only `remote` + the word is ever looked up, however the word is written (bare, quoted, any case, in a variable, built
  with `@`). A plain function alone and engine commands (`say`, `echo`) are not reached [R, 1.003r and 1.004].
- The community's pairs work as written once each side holds its script [R, 1.003r client].
- Nothing filters the name [E]; the admin scripts check the caller [C].

</details>

### Joining and dropping in by script

**A client script can join a server by itself, but it cannot drop the player in.** What drops a player in is the wait
room's JOIN GAME button, pressed by real key presses. A scripted `drop()` makes a vehicle, but `onMissionStart()` never
runs on the server and the player's keys do not work.

**`$client::autoDrop` does not drop a player in either.** It stands in the client's `playerPrefs.cs`:

- `true`, or not set: the client waits in the wait room until JOIN GAME is pressed.
- `false`: JOIN GAME starts the mission, but the player gets no vehicle, only a still view with no HUD.
- How a player joined with `false` then drops in is not known.

<details>
<summary>Details: how a script joins a server</summary>

It is done in the client's own copy of the game, loaded at the end of its `console.cs` [R, 1.003r]. A start-up file,
run once by `schedule("exec(\"my_autostart.cs\");", 20)`, does this:

1. It adds the multiplayer folder to the search path, with the community NoCD patch's line:
   `$ConsoleWorld::DefaultSearchPath = $ConsoleWorld::DefaultSearchPath@";;multiplayer";`. Without it: "could not load
   volume ...ted.vol".
2. It sets `$client::Name` in `playerPrefs.cs` and `exec`s it. Otherwise there is no name: `JOIN: 2049 4 "" ""`.
3. It sets `$client::ConnectTo = "IP:<addr>:<port>";` and calls `joinServer($client::ConnectTo, "", "Join.gui");`, the
   menu's own call.

</details>

<details>
<summary>Details: the scripted drop, and $client::autoDrop</summary>

- A scripted `drop()` is not a player's drop: the server makes the vehicle but never runs `onMissionStart`, and the
  keys do not work. JOIN GAME by real key presses does it [R, 1.003r].
- The drop tried: `InitQuickChat()`, called in the wait room, keeps its stock body and adds
  `schedule("myDrop();", 10);`; `myDrop()` runs `GuiLoadContentCtrl("simCanvas", "play.gui"); drop();` (the pair at the
  end of stock `newmission.cs`). `drop()` with no wait gives a black screen: the map needs time to build.
- `$client::autoDrop`: [R, retail 1.000 server, 1.003r client]. The game writes `$client::autoDrop = "true";` as the
  first line of the client's `playerPrefs.cs`.
- Set `true` or `false` before `joinServer`, a client that never presses JOIN GAME stays in the wait room (no vehicle,
  no `onMissionStart`), as with it unset. Nor does it bring a new vehicle after the player's vehicle is destroyed
  (`"true"`, `true` and `1` alike).
- With `false`, after JOIN GAME: no `vehicle::onAdd`, `playerNumToVehicleId()` empty. Space (`IDACTION_RESPAWN`) brings
  none. Ctrl+O (`IDACTION_ORBIT_CAMERA`, stock `keyMaps\_gameActions.cs:19`) puts an orbit camera on a vehicle in the
  world ("Control: Camera"). So `false` joins a player as an onlooker (a reading).
- Not run: on the host of a non-dedicated game, or with a server-side setting.

</details>

### The client's drop hook

A **hook** is a function you define so that the game calls it at the right moment. On a joined client the moment of the
drop is `onCinematicStart()`: the game calls it at every drop, when the vehicle exists.

- **It is called again each time the map view closes.** So make your code run only once.
- **At a mission change it is not called,** even though the client stays joined. The next call comes at the next drop.
- **In a game hosted from that client it is replaced** at each mission load, by the empty one in stock
  `missionStdLib.cs`.

Joining and dropping in are two moments. At the join there is no vehicle yet.

<details>
<summary>Evidence and details</summary>

- Called at every drop, and when the map view closes: [R, 1.003r].
- **What runs when** [R, 1.003r]. At a join, before any vehicle, the client runs `joinServer`/`connect`, then in the
  wait room `clientCursorOn()`, `playerPrefs.cs`, `InitQuickChat()` and `setHudTimer(...)`. At the drop (the button
  that also starts the server's `onMissionStart` on the first drop) it runs `Building map`, `clientCursorOff()`, then
  `onCinematicStart()` ("Unknown command" when undefined: a joined client has no `missionStdLib.cs`).
- At a mission change the client enters the vehicle bay (`loadPlayerPref()` runs again), and `onCinematicStart()`
  comes once at its next drop [R, retail 1.000 server, 1.003r client].
- Dynamix meant it for cinematics. Their comment on the empty one: "called immediately after the player enters the
  sim. This call is valid only for cinematics. Do not use for multiplayer or single player" [S, `missionStdLib.cs`].
  Its use as a drop hook rests on the runs.
- One community multiplayer map defines it, for a cinematic, run once behind a `$cinStart` flag (`MartianNight.cs`)
  [C].

</details>

### Values the game keeps for a client script

The game keeps some facts in globals that a client script can read. **There is no known callback for the map view or
the command menu,** so a script has to look at the value from time to time.

| Global | What it holds |
|---|---|
| `$Client::InMapView` | true while the map view is open |
| `$Client::InCommandMenu` | true while the command menu is open |
| `$Client::DropPointName` | the drop point the player picked in the briefing of a campaign mission |
| `$Client::TrainingMissionStatus` | how a training mission stands; the training scripts set it |
| `$muteComputer` | set it to `true` and the computer's voice is silent |
| `$Gui::ServerCreated` | whether the server found a port; false when it did not |
| `$Gui::ResumeNoFade` | set it to `true` and the next fade from black is skipped, once |

<details>
<summary>Details: each value, and the stock scripts that use it</summary>

Each `$` name is one the engine writes or reads, from the stock scripts that use it [S]. The game writes the
`$Client::` values into `playerPrefs.cs` with the rest (`$Client::InMapView = "False";`).

- **Map view and command menu.** Not known: any event for either; no stock script uses a callback for them. Stock
  polls: `training2.cs`'s `checkForMapUp(%arg)` compares `$Client::InMapView == %arg` once a second (a `schedule` of
  itself). After ten checks with no change it calls `enterMap()` (or `exitMap()`) again, which repeats the
  instructor's prompt and schedules the check anew. `training4.cs`'s `checkForCommandMenu(%arg)` does the same for the
  menu.
- **`$Client::DropPointName`** holds the `name` text of the `DropPoint` block the player picked in the briefing, as
  the script wrote it (section 2.2, "The brief's three commands"). It is set by the time `onSPClientInit()` runs [S;
  E, retail 1.000]. `CC1.cs` compares it there (through its `init()` and `initNavPoints()`) with
  `"MissionGroup\\DropPointGroup1\\001"`, then with `...\\002` and `...\\003` (backslashes doubled inside the quotes).
  It lights the nav marker of that number: `setNavMarker($nav001, true, -1);`, where
  `$nav001 = myGetObjectId("MissionGroup\\NavPoints\\001");`. `myGetObjectId()` is a wrapper of `getObjectId()` that
  `CC1.cs`, `CA1.cs` and `CA2.cs` each define.
- **`$Client::TrainingMissionStatus`** is set by the training scripts (`training_fns.cs`: `"IN_PROGRESS"`,
  `"ALL_COMPLETED"`, `"ONE_OR_MORE_FAILED"`); no script reads it, the engine does [E].
- **`$muteComputer = true;`** stands at the top of campaign `HE1.cs` and in `ca0.cs`'s start-up; the HUD reads it [E].
- **`$Gui::ServerCreated`** is set by `server.cs` (and `newmission.cs`): true when `serverDelegate` was made, false
  when no port could be had. Then a hosted game runs `eval($Gui::OnErrScreen);` and sends the error message `110004`
  to the canvas; a dedicated one echoes "Could not obtain port number".
- **`$Gui::ResumeNoFade = true;`** works at the next return to play from the wait room (Esc, YES, then JOIN GAME): the
  view is at full brightness at once, where a rejoin otherwise fades in over about 3 s, HUD included [R, 1.000 server,
  1.003r client]. The game then sets it back to `False`. Opening the map view sets it `True` by itself. No script of
  the corpus names it.

</details>

### The frame hook: `Game::EndFrame()`

The game calls the script function `Game::EndFrame()` at the end of every picture it draws, on every screen. Use it for
something that must follow the view without a pause, such as a camera that stays with the vehicle.

```
function Game::EndFrame()
{
   echo($ConsoleWorld::FrameRate);
}
```

- **Keep it short,** because it runs at every frame.
- **Define it empty when its job is done:** `function Game::EndFrame(){}`.
- `echo()` in it prints only to the console.
- A dedicated server calls it too.
- **`$ConsoleWorld::Eval` does not do this job.** On a joined client in play the game ran none of the text put in it.

`$ConsoleWorld::FrameRate` holds text with its unit (`12.36 fps`), and `$ConsoleWorld::msecsPerFrame` holds the time
of a frame in milliseconds (`80.87`).

<details>
<summary>Evidence and details: the hook in stock and community scripts</summary>

- Called on the main menu, in the wait room, in play and in the map view, and by a dedicated server with nobody joined,
  about 21.6 times a second [R, retail 1.000 client and server; 1.003r client].
- The two frame values: [R, retail 1.000 client].
- Stock `show.cs` (run by `console.cs`) defines it three times, each inside another function, so that calling that
  function changes what is done every frame ("// redefine end frame script") [S]. `show()` holds an empty one (and
  `show.cs` calls `show();` at once). `showFPS()` holds one that runs `echo($ConsoleWorld::FrameRate);`. `showGfxSW()`
  holds one that echoes the frame rate with `$GFXMetrics::EmittedPolys`, `$GFXMetrics::RenderedPolys` and
  `$GFXMetrics::textureSpaceUsed`.
- PlagueDog's RearView Camera does the same [C]. While its rear-view window is on the play screen, its
  `game::endframe()` puts the `easycamera` over the player's vehicle
  (`SetPosition(easycamera, GetPosition($Client_Vehicle, X), GetPosition($Client_Vehicle, Y), GetPosition($Client_Vehicle, Z)+$RVHeight, ...);`).
  When the window goes it defines the hook empty again, `function game::endframe(){}`.

</details>

<details>
<summary>Details: polygon counters, and $ConsoleWorld::Eval</summary>

- **The polygon counters are empty until a script sets `$Console::updateMetrics = true;`** [R, retail 1.000 client,
  OpenGL; 1.003r]. With it, `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` hold the terrain squares
  and terrain polygons of a frame; `$GridMetrics::TransformedVertices` reads 0. It does not change the frame rate.
- Set back to `false`, the counters stop being written and the `$GridMetrics::` values keep their last values.
- On a 1.003r client without the switch, `$ITRMetrics::NumRenderedInteriors` and `$GFXMetrics::RenderedPolys` read
  empty [R, 1.003r].
- The names are those of Dynamix's aliases in stock `loadshow.cs`, all commented out
  (`//alias( showTerrain, show, S:'$GridMetrics::VisibleSquares', V:'$GridMetrics::TransformedVertices', P:'$GridMetrics::RenderedPolys' );`;
  `console.cs` has `//exec ("loadShow.cs" );`) [S].
- **`$ConsoleWorld::Eval`** is script text in a variable. Stock `console.cs` runs `show.cs` (line 68) and then defines
  `showGfxSW()` again (1.004 line 189). So the `showGfxSW()` in effect sets
  `$ConsoleWorld::Eval = "echo($ConsoleWorld::FrameRate, \" P:\", $GFXMetrics::EmittedPolys, ...);";`. The mission
  editor's "showGfx Software" entry calls it (`winmissioneditor.cs`) [S].
- On a joined client in play the engine ran none of it, a script's own text included [R, retail 1.000 client; not run:
  with the console open, on a hosting client].

</details>

### The display device

The **display device** is the part of the game that draws: `Software`, `Glide` or `OpenGL`. These are also the values
`$pref::GWC::SIM_FS_DEVICE` takes.

- **`setFullscreenDevice(simCanvas, NAME)` sets the device.** Setting the `$pref` alone changed nothing: the game went
  on drawing with the device it had.
- **`isGfxDriver(simCanvas, NAME)` says whether the game has a device of that name.** It does not say which one is
  drawing.

Starsiege Nova sets both the preference and the device (`Nova_start.cs`):

```
if(isGfxDriver(simcanvas,OpenGL)) { $pref::GWC::SIM_FS_DEVICE = "OpenGL"; setFullscreenDevice( simCanvas, OpenGL ); }
```

<details>
<summary>Evidence and details</summary>

- `isGfxDriver`: on a client drawing with OpenGL, with a Glide wrapper's `glide2x.dll` in the game folder, it read
  `True` for all three names [R, retail 1.000 client].
- Starsiege Nova lists its "Detected Graphic Renderers" with it and picks the device to set. Its line goes on with
  `else if(isGfxDriver(simcanvas,Glide)) ...` [C].
- Stock `console.cs` calls `setFullscreenDevice( simCanvas, Glide );` where it starts up the GUI, at every start that
  is not a command-line server [S].
- The pref alone was set by a script at the main menu (the `defaultPrefs.cs` row, section 2.4) [R, retail 1.000
  client].
- `isFullscreenMode(simCanvas)` read `TRUE` in play with the game shown in a window by the DxWnd wrapper [R, retail
  1.000 client].

</details>

### What a client's frame rate follows

**A client's frame rate follows how far the ground in view reaches,** more than the buildings on it. This was measured
on one PC; another graphics card was not tried.

How much ground is drawn is the player's own setting, `$pref::sceneryDetail`, from 0 to 1. It is SCENERY DETAIL on the
Options screen. **A client script that sets `$pref::sceneryDetail` in play changes it at once,** both ways, with no
menu or call:

```
$pref::sceneryDetail = 0.4;
```

At 0 the ground is a few very large squares and the hills at the horizon are gone. At about 0.4 and above it was drawn
in full on the map that was measured. Not run: a hilly map, or AI and buildings in view.

<details>
<summary>Evidence and details</summary>

- The ground in view against the buildings: [R, 1.000 server, 1.003r client, one PC; not run: another graphics card].
  The terrain in view is most of a frame's time [E, retail 1.000 client, OpenGL].
- The setting at 0 and at about 0.4: on a map whose view is 4,000 m [R, retail 1.000, OpenGL].
- Set in play: [R, retail 1.000 client].
- `$pref::autoDetail` (AUTO DETAIL AGGRESSIVENESS) at 0, 0.3 or 1 moved no detail setting while the client stood still
  [R, retail 1.000 client; not run: moving, a lower frame rate].
- The counters to measure it with: [The frame hook](#the-frame-hook-gameendframe).

</details>

## 4. Callbacks the engine calls

A **callback** is a function you write and the engine (the game's own program) calls when something happens. This is
how a map script reacts to anything: a player joins, a vehicle is destroyed, somebody drives into a trigger. A
callback for a vehicle, structure, turret or trigger is also called a **handler**.

1. Find the event in [the table of callbacks](#the-table-of-callbacks).
2. Write a function with exactly that name in your map's `.cs`.
3. Give it the arguments in the order of the table. Their names are yours to choose.

This one says who destroyed whom, by their numbers:

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   echo("destroyed: " @ %destroyed @ " by: " @ %destroyer);
}
```

**A stock library may already have a callback of the same name, and yours replaces it.** What the library did in it,
such as the score or the death message, is then gone unless you keep it. Copy its lines into yours first.

**In this section**

- [How the engine picks a handler](#how-the-engine-picks-a-handler): by name, by class, or the plain one
- [The table of callbacks](#the-table-of-callbacks), then an entry for each one with more to say
- [Triggers: size, place and use](#triggers-size-place-and-use)
- [Mines](#mines-and-the-callbacks)

### How the engine picks a handler

For a vehicle, structure, turret or trigger the engine looks for these three names, in this order:

| Order | Name | Runs for |
|---|---|---|
| 1 | `<objectName>::<kind>::<event>` | the object of that name |
| 2 | `<scriptClass>::<kind>::<event>` | every object of that script class |
| 3 | `<kind>::<event>` | everything else of that kind |

**It calls only the first one that exists.** A specific handler replaces the general one for that object. If both
should run, call the general function yourself:

```
function redGen1::structure::onDestroyed(%this, %attackerId)
{
   echo("The first red generator is gone.");
   structure::onDestroyed(%this, %attackerId);
}
```

**The kind must be one of four words:** `vehicle`, `structure`, `turret` or `trigger`. A building is a `structure`, so
`gate::building::onDestroyed` is never called. Neither is an event that is not in the table, such as
`vehicle::onKilled`.

<details>
<summary>Evidence and details</summary>

- The order, and only the first one: [E]. The class form, `pinball::structure::onScan`, is also in the M.I.B. tutorial
  [C].
- The 13 vehicle events looked up this way: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`,
  `onArrived`, `onScan`, `onSpot`, `onNewLeader`, `onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E]. Stock
  defines `vehicle::onAction` in `squadActions.cs` [S].
- There are no other `vehicle::` / `structure::` / `turret::` / `trigger::` events. A handler with any other name
  (`vehicle::onKilled`, `vehicle::onDestoyed`) is never called [E].

</details>

#### A handler for one name

- **It works for a vehicle your script makes,** by the name given to `newObject()`. After
  `newObject("ScCtl", Herc, 33)`, `ScCtl::vehicle::onDestroyed` runs for that Herc. Every vehicle made with one name
  gets that name's handlers.
- **It works for a trigger or a structure placed in the map,** by its name in the mission editor.
- **It does not work for a trigger made by script:** see [below](#a-trigger-made-by-script).
- **The handlers are fixed when the vehicle is made.** Define them at the top of a file, before the vehicles. One
  defined later is not used, and `renameObject()` changes nothing: the old name's handler still runs.

The checker warns on a vehicle handler defined inside a function, an `if` body or `eval`/`schedule` text, and on
`renameObject()` to a name that has handlers.

<details>
<summary>Evidence and details</summary>

- A script-made vehicle: [R, 1.004, 1.000 and 1.003r]. Its `onAdd` runs inside `newObject`, before the script's next
  line.
- A trigger placed in the `.mis` answers by its name before its class [R, 1.004 and 1.000]. Its form, and what it
  means for the stock pads: [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md).
- A structure of the `.mis`: stock `training4.cs` hears the scan of the object named `Bunker`, which has no class, with
  `bunker::structure::onScan` [S]; community maps hear hits and destruction so [C].
- Fixed when made, from the name the vehicle has then and its class [R, 1.004, 1.000 and 1.003r]. For one defined
  later the plain handler runs. After `renameObject()` the old name's handler still runs, on 1.000 also in the next
  mission.
- The engine resolves them again when a mission starts [E; not run].

</details>

#### A handler for one script class

A **script class** is a word written on an object in the mission editor, in its field "Script Class:". Give several
objects the same class, and one handler serves them all.

- **Only the mission editor can give a class.** No script command does, and `%v.class = ...` is a syntax error.
- **A copy keeps the class and its handlers.** This holds for copies by `storeObject()`/`loadObject()`, clones by
  `cloneVehicle()`, and a clone of a wreck.
- **A new name given to a copy picks no handler.** The copy goes on with its class's handler.
- **When a vehicle has a handler for its name and one for its class,** the name's wins. This does not count for the new
  name of a copy.
- **A script cannot read a class.** It knows the class by the handler that ran, and can tell vehicles apart by their
  group: `if (getGroup(%this) == $delta)`.

<details>
<summary>Evidence and details</summary>

- `%v.class` is a syntax error because `class` is reserved. `dataStore(%v, "class", ...)` or an array does nothing
  [R, 1.004, 1.000 and 1.003r].
- No command is named for reading a class [E, the names only]. `cybrid::vehicle::onDestroyed()` runs only for that
  class; the group test is stock `HE1.cs`'s [S].
- Copies, clones and the clone of a wreck: [R, 1.004, 1.000 and 1.003r]. A clone has no name: `getObjectName` reads
  `False`.
- A `loadObject(NewName, ...)` copy and a clone renamed by `renameObject()` get the class's handler. The name's
  handler wins over the class's [R, 1.004 and 1.000].

**Where the class is kept.** The editor's class field is saved in the `.mis` for every kind of object [S, the stock
`.mis` files read with a decoder of their records]. The mission editor shows each object's name first and its class
second.

- For structures, triggers and turrets the class is plain text in the record. WAR_Martian_Standoff's generators carry
  `redGen1` ... `yellowHQ`, the classes of its `redGen1::structure::onDestroyed` and the rest; DM_Bloody_Brunch's heal
  pad carries `ZenHeal`.
- A vehicle's record (Herc, Tank, Flyer) is stored compressed, so its class cannot be found by searching the file as
  text. About half the vehicle records of the corpus's `.mis` files hold one (144 different classes).
- HA1's vehicles carry `convoy`, `patrolA`, `patrolB`, `rebel` and `flyer` (its `convoy::vehicle::onDestroyed` and the
  rest), HB1's `impPatrol1` ... `impPatrol5`, CC1's `human` and `transport`.

</details>

#### A group's name is not a handler prefix

**The engine never looks at the groups above an object.** A vehicle put in a group with `addToSet()` gets the plain
handler, or its own name's if it has one. In stock maps some handlers look as if they were named after a group. They
work because those vehicles have a class with the same word.

<details>
<summary>Evidence and details</summary>

- [E; R, 1.004, 1.000 and 1.003r]. It holds for a group at any depth.
- The stock handlers: `HB1.cs` `impPatrol1::vehicle::onMessage` (for the Hercs `imp1`-`imp3` in
  `MissionGroup/impPatrol1`) and `CC1.cs` `human::vehicle::onAttacked` (for Hercs in
  `MissionGroup/vehicles/HUMAN/...`) [S].

</details>

### The table of callbacks

It is in three stretches: mission and players, vehicles, and everything else. A linked name has an entry
of its own further down, with its limits.

The table rests on two things: the program's own tables of callbacks, and the stock libraries' definitions.

<details>
<summary>Evidence and details</summary>

- Names and arguments: the exe's callback tables [E] and the stock libraries' definitions [S]. An entry's own tag says
  more.
- A trigger's `%obj`: stock `reload::trigger::onContact` passes it to `isShutdown` and `reloadObject` [S].

</details>

#### The table: mission and players

| Callback | When it is called | What the arguments hold |
|---|---|---|
| [`onMissionPreLoad()`](#onmissionpreload-and-onmissionload) | the map's objects are loaded | none |
| [`onMissionLoad()`](#onmissionpreload-and-onmissionload) | the mission has loaded, before any player is added | none |
| [`onMissionStart(%player)`](#onmissionstart) | the first player drops in | that player's ID; it may be left out |
| [`onMissionEnd()`](#onmissionend) | the mission ends | none |
| [`onSPClientInit()`](#onspclientinit) | a single-player mission is ready, after `onMissionStart()` | none |
| [`setDefaultMissionOptions()`](#setdefaultmissionoptions-and-setdefaultmissionitems) | a map is picked on the Create Game screen | none |
| [`setDefaultMissionItems()`](#setdefaultmissionoptions-and-setdefaultmissionitems) | a map is picked on the Create Game screen | none |
| [`player::onAdd(%player)`](#playeronadd-and-playeronremove) | a player joins | the player ID |
| [`player::onRemove(%player)`](#playeronadd-and-playeronremove) | a player leaves | the player ID |

#### The table: vehicles

| Callback | When it is called | What the arguments hold |
|---|---|---|
| [`vehicle::onAdd(%veh)`](#vehicleonadd) | a vehicle enters the world, a player's or an AI's | its vehicle ID |
| [`vehicle::onDestroyed(%destroyed, %destroyer)`](#vehicleondestroyed) | a vehicle is destroyed | the vehicle; its last attacker, or itself |
| [`vehicle::onAttacked(%attacked, %attacker)`](#vehicleonattacked) | a vehicle is hit, or bumped | the vehicle hit; the attacker |
| `vehicle::onScan(%scanned, %scanner, %string)` | a scan of a vehicle completes | the vehicle scanned; the one that scans; a text |
| [`vehicle::onTargeted(%targeted, %targeter)`](#vehicleontargeted) | a vehicle is taken as target | the target; the vehicle that took it |
| [`vehicle::onSpot(%spotter, %target)`](#vehicleonspot) | a Laser Targeting Module has spotted a target | the spotter; the target, empty when it is lost |
| [`vehicle::onArrived(%veh, %where)`](#vehicleonarrived) | a vehicle reaches a guard point or path marker | the vehicle; usually the point reached |
| [`vehicle::onNewLeader(%veh)`](#vehicleonnewleader) | the leader of a group changed | a vehicle ID |
| [`vehicle::onNewTarget(%veh, %target)`](#vehicleonnewtarget) | an AI has chosen another target by itself | the AI's vehicle; the new target, 0 for none |
| [`vehicle::onDisabled(%veh)`](#vehicleondisabled-and-vehicleonenabled) | a flyer on the ground has lost its lift | the flyer |
| [`vehicle::onEnabled(%veh)`](#vehicleondisabled-and-vehicleonenabled) | a vehicle is enabled again | the vehicle |
| [`vehicle::onAction(%action, %param1, %param2)`](#vehicleonaction) | campaign and training: the player's cloak or radar changes | the action; its value |
| [`vehicle::onMessage(%veh, %message, %_1, … %_9)`](#vehicleonmessage) | a target was destroyed, or an artillery gun reports | the vehicle told; the message; mostly the target |

#### The table: structures, turrets, triggers and cameras

| Callback | When it is called | What the arguments hold |
|---|---|---|
| [`structure::onAttacked(%this, %attacker)`](#the-structure-callbacks) | a structure is attacked | the structure; the attacker |
| [`structure::onDestroyed(%this, %destroyer)`](#the-structure-callbacks) | a structure is destroyed | the structure; the destroyer, not for a building |
| [`structure::onScan(%scanned, %scanner, %string)`](#the-structure-callbacks) | a scan of a structure completes | the structure; the vehicle that scans; a text |
| `structure::onAdd`, `structure::onDisabled`, `structure::onEnabled` | as named | the structure |
| `turret::onAttacked`, `turret::onDestroyed`, `turret::onAdd`, `turret::onDisabled`, `turret::onEnabled` | the `structure::` events, for a turret; not run | as for a structure |
| [`trigger::onEnter(%trigger, %obj)`](#the-trigger-callbacks) | an object enters a trigger | the trigger; the object, for a vehicle its vehicle ID |
| [`trigger::onContact(%trigger, %obj)`](#the-trigger-callbacks) | again and again while the object stays inside | the same |
| [`trigger::onLeave(%trigger, %obj)`](#the-trigger-callbacks) | the object leaves | the same |
| `trigger::onAdd`, `trigger::onEnabled`, `trigger::onDisabled` | as named | the trigger |
| `<path>::camera::waypointN(%this)` | a camera path reaches waypoint N, in a cinematic | not described |

### Mission callbacks

#### `onMissionPreLoad()` and `onMissionLoad()`

`onMissionLoad()` is the usual place for a map's set-up. It runs last in a load, when every object of the map exists
and no player is in yet. `onMissionPreLoad()` runs earlier, right after the map's objects are loaded.

<details>
<summary>Evidence and details</summary>

Both are called by the script function `loadMission()` in `stdlib.cs`, in that order. `onMissionLoad()` comes last,
"just after the mission has loaded, before any players are added" [S].

</details>

#### `onMissionStart()`

It is not called when the server starts, but when the first player comes in from the wait room.

<details>
<summary>Evidence and details</summary>

- "called when the first player enters the sim (from the wait room)" (stock `missionStdLib.cs` comment [S]).
- The argument, the first player's ID, may be left out [S, `HC2.cs`; E, 1.004].

</details>

#### `onMissionEnd()`

Clean up here what the next mission must not find. **In single player it was not called after `forceToDebrief()`**
(section 2.2).

<details>
<summary>Evidence and details</summary>

Not called after `forceToDebrief()`: [R, retail 1.000].

</details>

#### `onSPClientInit()`

The place for a campaign mission's set-up: the stock missions set up their actors (the mission's characters) here.
Details: section 2.2.

#### `setDefaultMissionOptions()` and `setDefaultMissionItems()`

They hold your map's default options and items for a hosted game. **Only the Create Game screen calls them.**
A dedicated server never does, so there the `$server::` values of the server file stand (section 2.0, step 2).

<details>
<summary>Evidence and details</summary>

Called when a map is picked [R, 1.004]. Never by a dedicated server or `loadMission()` [E, retail 1.000 and 1.004].

</details>

### Player callbacks

#### `player::onAdd()` and `player::onRemove()`

- `player::onAdd()` runs when a player joins. **They have no vehicle yet.**
- `player::onRemove()` runs when they leave. Inside it they are still counted, and their data can still be read.
- **A player who comes back finds nothing stored from before,** even under the same number. This was run with one
  player, alone on the server.
- **Do not `kick()` or `ban()` anybody directly inside `player::onRemove()`.** By a reading of the program it can
  crash the server or remove the wrong player. Use `schedule()` to kick them a moment later.
- A player who leaves is also reported to `vehicle::onDestroyed()`: see [a player who leaves](#a-player-who-leaves).

<details>
<summary>Evidence and details</summary>

- Still counted, data still readable; a player who left and joined again, alone on the server, got the same number
  (2049) with nothing stored under it from before [R, 1.003r].
- `kick()` or `ban()` [E, 1.004; not run]: for the leaving player it leaves the server's code reading a connection
  that is no longer there, which can crash it. For another player it can remove the wrong one's vehicle and record
  ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 8). None of the 356 definitions of `player::onRemove` in the corpus does it.

</details>

### Vehicle callbacks

#### `vehicle::onAdd()`

It runs for every vehicle that is added: each AI, and each drop-in of a player, the first one and every one after a
death. So "when a player spawned" code goes here.

- **For a vehicle your script makes, it runs inside `newObject()` or `loadObject()`,** before that call returns. What
  the script sets on the vehicle in its next lines is not there yet.
- **For a vehicle placed in the map, it runs while the map loads,** before `onMissionLoad()`.

<details>
<summary>Evidence and details</summary>

- Script-made: [R, 1.004; 1.003r and 1.000]. Placed in the `.mis`: [R, 1.003r and 1.000].
- The M.I.B. Scripting Tutorial puts its "when they spawned" code in it [C].

</details>

#### `vehicle::onDestroyed()`

**`%destroyer` is the vehicle's last attacker, or the vehicle itself when nothing had hit it.** It is not always a
vehicle.

To credit a player, test two things in this order:

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   if (%destroyed != %destroyer)
   {
      %player = playerManager::vehicleIdToPlayerNum(%destroyer);
      if (%player != 0)
         %player.points = %player.points + 1;
   }
}
```

- The first test leaves out a vehicle that nobody destroyed. Without it, that player would be credited with their own
  end.
- The second leaves out AI, turrets and everything else that is no player's vehicle.
- `getTeam(%destroyed)` still gives the wreck's team.

<details>
<summary>Evidence and details: who is credited in stock and community scripts</summary>

- The last attacker, or the vehicle itself: [S; R, 1.000]. `DMstdLib.cs`: "this is weird but %destroyer isn't
  necessarily a vehicle" [S].
- The first test is `Starsiege_Football.cs`'s ("If this player didn't kill themselves..."). The second,
  `%player = playerManager::vehicleIdToPlayerNum(%destroyer); if (%player != 0)`, is `CTFstdLib.cs`'s and
  `WAR_Martian_Standoff.cs`'s [S].
- `getTeam(%destroyed)`: stock `CTFstdLib.cs` [S].
- `vehicleIdToPlayerNum(%destroyer)` is 0 for anything but a player's vehicle, an AI Herc and a turret included
  (section 3, the `playerManager::` commands) [R, 1.004 and 1.000]. So no separate test that `%destroyer` is a vehicle
  is needed.
- The own id gives the destroyed player. Stock WAR's team test (`getTeam(%destroyer) != getTeam(%this)`) keeps it out
  there [S].

**Scripts that reward the destroyer** heal or reload `%destroyer` with no test of what it is:

- `DUELS.cs` (by {KOD}~Darkstar~HC) runs `reloadObject(%destroyer,10000);` and, once the destroyed vehicle is a
  player's, `healObject(%destroyer,50000);` [C].
- :e: Drake's `duelStdLib.cs` heals and reloads it after its own mark, `if(%destroyer.isAI)` [C].
- Stock `DM_Terran_Conquest.cs` gives `healObject(%destroyer, -10000)` in `Buddha::structure::onAttacked()` [S].

Stock calls `resetLastHitBy(v)` first in `antiTeamKill()`, which then kicks the player or uses `damageObject()`: "since
whatever we do will kill the offender, avoid recursion" [S].

</details>

##### A vehicle destroyed by the script

- **A script kill keeps the last attacker.** Someone hit the vehicle, then your script destroys it with
  `damageObject(%v, 100000)` or `healObject(%v, -50000)`: they are still `%destroyer`, and get the credit.
- **When nothing had hit it, it is its own destroyer.** So "nobody's kill" is `%destroyer == %destroyed`.
- **A `damageArea()` blast is the other case: `%destroyer` is -1.** Test for that number if your script uses blasts.
- The callback runs inside the command, before your script's next line.

<details>
<summary>Evidence and details</summary>

- Hit by an AI or a player, then destroyed by script: `%destroyer` is the hitter, and stock's death message credits
  it. For a player hitter `vehicleIdToPlayerNum(%destroyer)` is their player ID and the console prints
  `KILL: 2049 2048` [R, 1.000 server, 1.003r client; `healObject` after a player's hit not run].
- Nothing had hit it: `isObject(%destroyer)` True, `vehicleIdToPlayerNum(%destroyer)` 0, stock's message "<name>
  died.", no `KILL:` line [R, 1.000 server].
- Called inside the command: [R, 1.000 server].
- `%destroyer == %destroyed` is the test stock `DMstdLib.cs` makes before `antiTeamKill()` [S].
- `damageArea()` gives -1 [C; E, 1.004], and the earlier attacker is forgotten [E, 1.004; not run]. Gen. Raven's
  Command & Destroy maps test for it (`%destroyer == -1`) and credit a player number they kept [C].

</details>

##### A player who leaves

**A player who leaves is reported as destroyed.** `player::onRemove()` runs first, then `vehicle::onDestroyed()`, with
the last attacker as `%destroyer`, or the vehicle itself. To leave them out of a count, mark the player when they go:

```
function player::onRemove(%player)
{
   %player.late = true;
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   %player = playerManager::vehicleIdToPlayerNum(%destroyed);
   if (!%player.late)
      echo("a real kill");
}
```

**A player who goes back to the wait room and enters the vehicle bay,** as to change Hercs, has their vehicle reported
destroyed in the same way.

<details>
<summary>Evidence and details</summary>

- The order, and who `%destroyer` is: [R, 1.003r and 1.000; retail 1.000 server, 1.003r client].
- Dynamix's DrAwkward on the tJY forum (1999), asked whether a player quitting counts as being killed: "yes quiting is
  a death" [C].
- The mark: Com. Sentinal's `NASHERCstdLib.cs` does so with `.late`, {HM} Sabre's `TDM_Bombardment.cs` with `.dead`
  [C].
- **By way of the wait room** (Esc, then the vehicle bay), `%destroyer` is "the last person to hit you" (the game's own
  warning, `Gui.Strings.cs`) [S], or the vehicle itself when nothing had hit it or the last hit came from its own side.
  Esc alone destroys nothing [E, 1.004; not run].

</details>

##### After a ram into a structure

**A ram into a structure makes the rammer their own last attacker.** If they leave later, `%destroyer` is their own
vehicle, not the one that had hit them before. A server that wants to credit the last other attacker has to keep that
id itself, in `vehicle::onAttacked()`. That is a proposal, and no known script does it.

<details>
<summary>Evidence and details</summary>

- Each ram calls `vehicle::onAttacked` three times with the rammer's own vehicle as attacker, and no
  `structure::onAttacked`. After a later leave the console prints `KILL: 2049 2049` and stock's message is "<name>
  died." [R, retail 1.000 server, 1.003r client].
- Not run: a script kill after a ram. By the rule for a script kill it would keep the rammer as the last attacker (a
  reading).
- A ram does not destroy the rammer by itself: each ram takes a share of what is left of every part [R, 1.000].

</details>

#### `vehicle::onAttacked()`

- **Each projectile that hits is one call.**
- **It runs before the hit's damage lands,** the destroying hit included. So a heal in it can keep a vehicle alive
  (section 8, "A vehicle that does not die").
- **A bump is an attack too.** No argument tells weapons fire from a collision, so a script that counts attacks also
  counts a team mate's bump. In a ram the one named as attacked can be the rammer.
- **`damageObject()` calls no `onAttacked()` handler** of any form.
- By a reading of the program, a blast calls it once for each part of the vehicle it reaches. A script that counts
  calls then counts parts, not shots.

<details>
<summary>Evidence and details</summary>

- One call for each projectile: [R, 1.003r]. Physical contact is logged too (section 6).
- Before the damage, and for the destroying hit its `onAttacked`, then `vehicle::onDestroyed()`, in one tick: [R,
  retail 1.000 server].
- `damageObject()`: [R, 1.004, 1.000 and 1.003r].
- Read in 1.004's code [E, not run]:
  - It runs on the server only, while the vehicle is not destroyed, for plain weapon damage and collision damage.
  - The program's separate damage kinds fire, heat, electric and internal do not call it. These are not the `Therm %`
    and `Elec %` columns of `datProjectile.cs`: hits of Lasers, and of an Olympian with only Blasters, EMPs and Nanite
    Cannons (which of the three was not told apart), did call it [R, retail 1.000 server, 1.003r client; not run: the
    ELF].
  - Splash damage calls it once for each part of the vehicle the blast reaches.
- No argument tells weapons fire from a hull collision, here or in `turret::onAttacked` [E, 1.004; not run]. A ram
  into a building called no `structure::onAttacked` ([After a ram](#after-a-ram-into-a-structure)) [R].
- An AI Herc or tank that turns at once on an enemy within about 40 m calls it with no shot fired [E, 1.004; not run].

</details>

#### `vehicle::onTargeted()`

It runs when an AI or a player takes a vehicle as target. An AI that does not attack calls it too.

- **Test who targets before you speak to them.** `playerManager::vehicleIdToPlayerNum(%targeter)` is 0 for an AI, and
  `say(0, ...)` goes to everybody.
- **An `Attack` order does not always call it.** For an AI with no earlier order it sets the target silently.

<details>
<summary>Evidence and details</summary>

- An AI pilot, even one that does not attack [R, 1.003r]; a player [R, retail 1.000 server, 1.003r client].
- An `Attack` order to an AI with no earlier order sets the target without calling it: `getTargetId()` reads the
  target in the order's tick. A target the AI then takes by itself, or takes back after `order(%v, Attack, 0)`, calls
  it [R, 1.000 server].
- An `Attack` order to an AI standing on a `Guard` order calls it for its target inside the `order()` call [R, 1.000
  server, 1.003r client].

</details>

#### `vehicle::onSpot()`

**It is not a general "AI saw something".** It belongs to the artillery spotter's device, the Laser Targeting Module.
An empty `%target` means the target is lost, so test for that first.

<details>
<summary>Evidence and details</summary>

- The Laser Targeting Module is LTADS, component 860, "Enables vehicle to spot for artillery". The event comes once,
  about 6 s after the spotting starts, if the target is within 1500 m and in view (mike the goad, tJY forum, 2000) [C;
  not run].
- The three stock definitions test for the empty `%target` and hand `%target` to the campaign's guns [S].
- Gen. Raven's C&D maps order a player's turrets with it (`order(%player.turgroup, attack, %target);`) [C].

</details>

#### `vehicle::onArrived()`

It runs once for each arrival at a guard point or a path marker. **It runs for every vehicle, a player's too.** What
`%where` holds depends on where the order sent the vehicle:

| `Guard` order to | `%where` |
|---|---|
| a path or a group of markers | the point reached, sometimes the vehicle itself |
| one nav marker | the nav marker |
| one `SimMarker` (a plain marker) made by script | for a Herc the vehicle itself; for a flyer the marker |
| three numbers (a place) | **no object: do not use it.** Test the vehicle instead |

- **For an arrival, send the vehicle to a nav marker.** With three numbers a flyer gets repeated calls that name
  unrelated objects, from the first second on.
- **A path is walked in a loop, with no event at its end.** Scripts compare `%where` with the last marker's id and
  give a new order there (section 8, "Acting at a path's end").

<details>
<summary>Evidence and details</summary>

- A player's vehicle too: stock `HA5.cs` tests `%who == $playerId`.
- Once per arrival; `%where` is the point reached (a drop point of a patrolled group), sometimes the vehicle itself
  [R, 1.003r].
- After `Guard` to a single nav marker (`newObject(..., ESNavMarker)`) it was the marker [R, retail 1.000 server].
- After `Guard` to a single `SimMarker` made by `newObject(..., SimMarker)` it was the vehicle itself at every arrival
  of a Herc [R, 1.003r]. For a flyer it is the marker [S, `CA1.cs`; E, 1.004].
- After `Guard` to three numbers [R, retail 1.000 server]: test the vehicle (`%who`) there, not `%where`. A Herc gets
  one call with a number that `isObject()` reads False. A flyer gets repeated calls, about 0.3 s apart, naming
  unrelated existing objects, from the first second, while it still climbs at its start.
- The last marker's id: [S, C].

</details>

#### `vehicle::onNewLeader()`

It also runs inside `order(%v, MakeLeader, true)`, when your script names the leader.

<details>
<summary>Evidence and details</summary>

Inside the order: [R, 1.003r and 1.000].

</details>

#### `vehicle::onNewTarget()`

By a reading of the program it runs when a computer-driven Herc or tank picks something other than its present target.
`%target` is 0 when nothing is left. It does not run for:

- a player's vehicle without a pilot
- a flyer or a drone
- a target the script ordered
- a vehicle with `HoldPosition` on

No known script uses it, and it was not run. An order inside it: the skill's [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md).

<details>
<summary>Evidence and details</summary>

All of it [E, 1.004]. The choice is made at the AI's `targetFreq` check.

</details>

#### `vehicle::onDisabled()` and `vehicle::onEnabled()`

**`vehicle::onDisabled()` is for flyers only.** By a reading of the program it is called for a flyer on the ground
that has lost its lift. It is never called for one still in the air, and for no Herc or tank.

`vehicle::onEnabled()` means what its name says, the vehicle enabled again. When exactly it runs is not known.

<details>
<summary>Evidence and details</summary>

- `vehicle::onDisabled`: [E, 1.004; not run]. Stock uses it for flyers only, as `HA2.cs`'s cargo ship [S]
  ([`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md)).
- `vehicle::onEnabled`: when it runs is not read or run.

</details>

#### `vehicle::onAction()`

It tells the squad what the player did. By a reading of the program it is called only in the campaign and in training,
in two cases, and it names no vehicle:

| The player changes | The call holds |
|---|---|
| the cloak | `("Cloak", "true"/"false")` |
| the active radar | `("UseActiveRadar", "true"/"false")` |

<details>
<summary>Evidence and details</summary>

- The two calls, with no third value and no vehicle id: [E, 1.004; not run].
- Stock `squadActions.cs` ("Squadmate Action Defaults", run by `missionStdLib.cs`) echoes "Responding to player
  action" and passes it on as `order( PlayerSquad, %action, %param1, %param2 );` [S].

</details>

#### `vehicle::onMessage()`

A vehicle gets a message as text in `%message`. In most of them `%_1` is the target the message is about.

| Message | Comes when |
|---|---|
| `TargetDestroyed` | the vehicle's target was destroyed, by anybody |
| `ArtilleryInRange` | an artillery gun has its target in range |
| `ArtilleryFired` | the gun fires; once for each round |
| `ArtilleryHit` | a round hits; once for each hit |
| `ArtilleryMissed` | a round misses |
| `ArtilleryOutOfRange` | the target is too far, or the shell cannot reach it |
| `ArtilleryOutOfAmmo` | the gun is empty; `%_1` is empty too |

- **No `TargetDestroyed` comes in three cases:** when the target is removed by `deleteObject()`, when its player
  leaves, and when the target is a structure.
- **`ArtilleryOutOfRange` can come again and again.** By a reading of the program this happens when a target is within
  range but the shell cannot reach it. The gun then stands still.

<details>
<summary>Evidence and details: `TargetDestroyed`</summary>

- It comes to every vehicle whose target was destroyed, whoever destroyed it (Orogogus, tJY forum, 2000) [C], the
  player's vehicle too (stock `CB1.cs` has Nexus answer it for `$missionObject.playerId`) [S].
- It comes once, to the AI whose target it was in that tick (`%_1` the destroyed vehicle), after a script's
  `healObject(%t, -50000)` too. None comes at a `deleteObject()` of the target, at its player's leave, or when the
  target is a structure [R, retail 1.000]. `OVStdLib.cs` 3.5 retargets from `target::structure::onDestroyed` instead
  [C].
- Gen. Raven's C&D maps and `Harvest_StdLib.cs` read the destroyed turret from `%_1` [C].
- "None from turrets or drones. Turrets report turretOwner if such exists" (`SS function.doc`, an annotated copy of
  Orogogus's list) [C].

</details>

<details>
<summary>Evidence and details: the artillery messages</summary>

- `%_1` is the target: Dynamix's Nov 1998 beta `HA4.cs` echoes it for `ArtilleryMissed`, `ArtilleryOutOfRange` and
  `ArtilleryFired` (whose `%_2` is the shell's id) [S, beta].
- `ArtilleryFired` is in the beta [S, beta] and Dolf Kooz's `moonpatrol.cs` [C], `ArtilleryInRange` in `moonpatrol.cs`
  only [C]. Neither is in a retail stock script [S], and both are sent [R, retail 1.000].
- Artillery (Nikes) sends `ArtilleryInRange`, `ArtilleryFired` per round, `ArtilleryHit` per hit and
  `ArtilleryOutOfAmmo` (`%_1` empty) [R, retail 1.000].
- `ArtilleryOutOfRange` comes once when the target is beyond the range, and the gun then drives to it by itself. It
  comes again and again when the shell cannot reach a target within the range, and the gun stands [E, 1.004]
  ([`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md)).

</details>

### Structure, turret and trigger callbacks

#### The `structure::` callbacks

They serve two kinds of object: a StaticShape, and a building made of a `.dis` file (a StaticInterior).

- **A building gets no `structure::onScan()`,** and its `onDestroyed(%this)` is given no destroyer (read in the game's
  code, not run).
- **`damageObject()` on a map's generator called neither `onAttacked()` nor `onDestroyed()`.** Weapon fire on one was
  not run.
- **`structure::onScan()` runs at every finished scan.** A reward given in it needs a flag of its own, or the player
  gets it again with each scan. This was run on an improved build made from 1.004, not on the stock game.

To hear one structure of the map destroyed:

1. If it has a script class, write that class's handler, `redGen1::structure::onDestroyed`. The tool `mis_tree.py`
   prints an object's class.
2. If it has none, write the handler of its name, `<name>::structure::onDestroyed`.
3. Or write the plain handler and compare the id:

```
function structure::onDestroyed(%this, %attackerId)
{
   if (%this == getObjectId("MissionGroup\\Blue Base\\gate"))
      echo("The gate is gone.");
}
```

<details>
<summary>Evidence and details</summary>

- A building: no `onScan` [E, retail 1.000; not run]; `onDestroyed(%this)` with no destroyer [C; E, retail 1.000; not
  run].
- `.mis` StaticShapes (`xzen_dark.dts` generators) destroyed by `damageObject()` called neither: [R, retail 1.000; not
  run: by weapon fire].
- Read in 1.004's code [E, not run]: once someone has attacked a static shape, `structure::onAttacked` runs for every
  damage event on it, burn ticks included, with the last attacker's id. The `damageObject()` runs, with no attacker,
  fit this.
- `structure::onScan` at every finished scan: [R, a 1.004-based improved build, not stock]. Stock `ha6.cs`'s
  `cache::structure::onScan()` tests none and gives its weapons at each scan [S].
- The class's handler: `WAR_Martian_Standoff.cs`. The plain one with a comparison: `DM_City_on_the_Edge.cs`, for its
  three water towers [S].

</details>

#### The `trigger::` callbacks

A **trigger** is an unseen area. `trigger::onEnter()` runs when an object comes in, `trigger::onContact()` again and
again while it stays, and `trigger::onLeave()` when it goes. Handlers by name and by class work for a trigger placed
in the map. Its size, its use, and a trigger made by script: the next part.

### Triggers: size, place and use

**A trigger placed in the map is for a small area:** a doorway, a gate, a heal or repair pad. Large triggers are
not used. For a base or any wide area scripts measure the distance: [a wide area](#a-wide-area-measure-the-distance).

#### The size of a trigger

- **Set the size in the mission editor (F2),** in the trigger's properties. A normal heal pad is `40 40 40`, with "Is
  Sphere" unticked.
- **The trigger ends at its box, even with "Is Sphere" ticked.** A long box with "Is Sphere" works only around its
  middle.
- **A fast vehicle does not miss a thin trigger.** At about 32 m/s a Predator set off a box 1 m deep at every pass.
  Not run: a flyer, a smaller vehicle, or a gate under 1 m.
- A trigger a vehicle drives through is also the community's lap counter.
- A map's trigger moved by `setPosition()` works at its new place.

<details>
<summary>Evidence and details</summary>

- "a normal heal pad trigger" is `40 40 40`, with "Is Sphere" unticked (Com. Sentinal, M.I.B. Scripting Tutorial,
  chapter 1) [C].
- With "Is Sphere" set, the sphere's radius is the box's whole shortest side, but only a vehicle that touches the box
  is tested against it [E, 1.004]. A `40 40 40` sphere caught a Herc at 20 m and not at 50 m [R, 1.004 and retail
  1.000]. The long box: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 2.
- The contact rate is the time between `onContact` calls, 0.25 s in the stock pads [E, retail 1.000, the retail `.mis`
  files' trigger records read; not run].
- The thin trigger [R, retail 1.000 server and client]: a player's Predator called `onEnter` and `onLeave` on every
  pass, `onEnter` with its centre still a few metres short of the box. So the vehicle's own size is tested against the
  box, not its centre point (a reading). Not run either: a thin gate with "Is Sphere" ticked (by the reading above it
  would work only near its middle).
- The lap counter: the NASHERC race maps (Com. Sentinal's `NASHERCstdLib.cs`, 116 maps) place `.mis` triggers with
  script classes `finishline`, `checkpoint1`, `checkpoint2`, `pitroad`, `exitpitroad` across the track and count laps
  in `finishline::trigger::onEnter(%trigger, %vehicleId)` [C].
- A `.mis` trigger moved by `setPosition`: [R, 1.004 and 1.000].

</details>

#### A trigger made by script

**It gets only the plain handlers, and it is small.** After `newObject("Pad", SimTrigger)`, `addToSet()` and
`setPosition()` it works, but `Pad::trigger::onEnter` is never called. Test the name inside the plain handler, as the
Circular Logic mines do:

```
function trigger::onEnter(%trigger, %obj)
{
   if (getObjectName(%trigger) == "mine")
      echo("somebody is on the mine");
}
```

It caught a Herc at 5 m from its place, not at 20 m. Between 5 and 20 m was not run.

**For a larger one, copy a trigger of the map** with `storeObject()` and `loadObject()`. The copy has the size of the
original and calls the handlers of its class. It never calls those of the name you give it.

<details>
<summary>Evidence and details</summary>

- Only the plain `trigger::onAdd`, `onEnter`, `onContact`, `onLeave`, and the size: [R, 1.004 and 1.000].
  `getObjectName` reads `False` in its `onAdd`, which runs inside `newObject`.
- The Circular Logic mines, in the plain `trigger::onEnter`: `getObjectName(%trigger) == "mine"` [C].
- A copy works as the original does, with its class's handlers (`YellowHeal::trigger::`) [R, 1.004 and 1.000].
  SS_Mega_Arena makes its heal pads so, from templates kept in `MissionGroup/StoredObjects` of its `.mis`, handled by
  class [C].
- Not run: `renameObject()` on a trigger.

</details>

#### A wide area: measure the distance

`getDistance()` takes two objects. Use an object the base already has, such as its HQ building or a nav marker, and
measure to each vehicle:

```
if (getDistance(%vehicle, getObjectId("MissionGroup\\Alpha base\\navMarker")) < 1000)
   say(%player, 0, "You are near the base.");
```

- **To notice an arrival,** do this in a `schedule()` loop over the players. Or do it at the moment of another event.
- **To act once per visit,** keep a flag in a dot-operator variable on the player or the vehicle, and clear it when
  they leave.
- **To act for as long as they are inside,** act at every check that finds them there.
- **To act once, when the first player comes near or leaves,** copy Dolf Kooz's `MPcheckBoundary()`: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 2.

Which one you need depends on the game mode.

<details>
<summary>Evidence and details: maps that do it</summary>

- {HM} Sabre's Desolation: `checkstartbounds()` runs every 15 s. The map, a work in progress, checks
  `getdistance(%this, $humanbase.center) > 150`, `$HumanBase.center` holding the base's HQ building
  (`getobjectid("Missiongroup\\yellowbase\\HQ")`) [C].
- The proof-of-concept `dropship.cs` (dun_Starscaper; its doorways are triggers) picks the players near a base with
  `getDistance(%vehicle, getObjectId("MissionGroup\\Alpha base\\navMarker"))<1000` in a loop over the players. Its
  `say(0,%player,%string);` speaks to everybody: write `say(%player, 0, %text);` [C].
- Stock `HD1.cs` measures a vehicle's distance to a zone object
  (`getDistance( getObjectId($har), getObjectId($cZone) )`) [S].
- `MPcheckBoundary()` is a script function that stops after its callback (132 files) [C; not run].

</details>

#### A pad captured by standing shut down on it

**One `$global` count per pad breaks when two vehicles stand on it.** They set the count back in turn, and later the
capture runs at every contact. This was read in the script, not run.

<details>
<summary>Evidence and details</summary>

Stock `CTF_Circular_Logic.cs` counts a shut-down vehicle's `onContact` calls and gives it the turrets at the fourth.
Two shut-down vehicles set the count back to 1 in turn, and from the fourth contact on the capture function runs at
every contact [S, read; not run].

</details>

### Mines and the callbacks

- **A proximity mine laid by a vehicle names its layer as attacker.** Each hit on a vehicle that walks into one is a
  `vehicle::onAttacked()` with the layer's vehicle as `%attacker`.
- **A layer driving forward sets off its own mines.** They are laid in front of the vehicle, and the call then names
  it as both attacker and attacked.
- **The mine you can place in the mission editor is scenery.** The stock `LandMine` did nothing to a Herc or a tank
  placed on it.
- **A Mars mine on a Temperate map froze the client at the drop,** until the `.mis` also
  loaded `Mars.Sim.vol` in its `Volumes`.

<details>
<summary>Evidence and details</summary>

- The layer as attacker: [R, 1.000]. One mine took 217 of an Olympian's 10000 armor [R, 1.000].
- The `.mis` mine: the stock `LandMine` (`registerObjects.cs`: `hMarsMine`, a StaticShape, `hMarsMine.dts`; 16 in
  retail `ha6.mis`) did nothing [R, 1.000]. Stock `ha6.cs` only plays `mine_field_det.wav` when the player is within
  200 m of its `mineMarker` [S].
- The freeze: `Mars.Sim.vol` was missing from the `Volumes` of the Temperate map's `.mis` [R, a 1.003r client on a
  1.000 server].

</details>

## 5. Core commands

A command is a function built into the game. You call it by its name, and it acts at once. This section lists the
commands most scripts need, by subject. To look one up, search the page for its name, or start from its group:

- [Talking to players](#talking-to-players): chat, message boxes, timers, sounds, screen fades
- [Objects and world](#objects-and-world):
  [places and distances](#table-places-and-distances),
  [damage and repair](#table-damage-and-repair),
  [names, shapes and the world](#table-names-shapes-and-the-world),
  [making objects](#table-making-objects)
- [Vehicles and teams](#vehicles-and-teams):
  [teams and what players see](#table-teams-and-what-players-see),
  [loadout, copies and drops](#table-loadout-copies-and-drops),
  [scores, kicks and bans](#table-scores-kicks-and-bans)
- [Vehicle actions and client input](#vehicle-actions-and-client-input): throttle, turning, firing, key binds
- [Calls that end the game](#calls-that-end-the-game)
- [Time and flow](#time-and-flow): `schedule()`, clocks, chance, ending the map
- [Formatted text](#formatted-text): fonts, margins, line breaks
- [schedule() rules](#schedule-rules)

#### How to read the tables

- `[x]` is an argument you may leave out. `a | b` means one or the other.
- "More" leads to the command's own entry, with its rules and its dangers.
- `obj`, `id` and `veh` are an object's number, its id. Many commands also take its full path in quotes, such as
  `"MissionGroup/Center"` (section 3), but not all: `getTeam()` does not. With the id you are on the safe side.
- **"Not run"** means that nobody has tried it in the game for this reference. Try it before you rely on it.

A few words used from here on:

- **exe**: the game's program file. **"Read in the exe"** means worked out from its code, not seen in play.
- **corpus**: the collection of scripts, Dynamix's and the community's, that this reference was checked against.

The other words are in the list at the top of this page.

[`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), [`moving-things.md`](../skills/starsiege-cs-scripting/references/moving-things.md) and [`fixing-scripts.md`](FIXING_SCRIPTS.md) are files of the skill
`starsiege-cs-scripting`; they hold more on some commands.

<details>
<summary>Evidence and details</summary>

- Signatures use the engine's own usage text where it has one [E].
- A table row of this section that has no tag in its entry rests on that usage text and on the exe's handlers, the
  code that carries the command out [E].

</details>

### Talking to players

These commands put words, sounds and colours in front of the players. A map script on the server calls them, except
where the entry says that the client does.

| Command | What it does | More |
|---|---|---|
| `say(to, channel, text [, wav…])` | writes a chat line, with a sound if you name one; `to` 0 is everyone | [entry](#say) |
| `messageBox(player, text)` | opens a box that stays until the player closes it; `player` 0 is everyone | [entry](#messagebox) |
| `setHudTimer(seconds, direction, header, timerSet [, player])` | starts a clock on the HUD, counting up or down | [entry](#sethudtimer) |
| `playSound(player, sound, profile [, object \| x, y, z])` | plays a sound; `player` 0 is everyone | [entry](#playsound) |
| `fadeEvent(player, in\|out, seconds, r, g, b)` | fades the player's screen to a colour (`out`) or back from it (`in`) | [entry](#fadeevent) |
| `setGameInfo(text)` | sets the rules text shown in the game-info screen | |
| `killChannel(channel)`, `flushChannel(channel)`, `setChannel(channel, sounds, waiting)` | silence a chat channel, empty it, or set how much it holds | [entry](#killchannel-flushchannel-and-setchannel) |
| `echo(a, …)`, `dbecho(level, a, …)` | write a line in the console; a very long one can end the server, so keep it under about 500 characters ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 8) | |
| `setCursor(simCanvas, "file.bmp")` | sets the mouse cursor's picture, on the machine that calls it | [entry](#setcursor) |

Two kinds of text take layout codes for fonts and margins: [Formatted text](#formatted-text).

#### `say()`

`say()` writes a line in the players' chat. This is the plain form for an announcement, from the death message in
stock `DMstdLib.cs`:

```
say( 0, 0, %message);
```

**`to` says who reads it:**

- `0` or `"Everybody"`: everyone.
- A player's number: that player alone.
- A team's tag without a star, such as `IDSTR_TEAM_RED`: that team.
- `"Team"`, `"Target"` or `"TargetTeam"`: only when a player's own client runs the command, as a quick chat does.

What `say()` does with any other text there has not been run.

**`channel` is a number.** Pass 0 for a plain announcement, as most scripts do. Give each speaker a channel of their
own if you want to silence one speaker later with `killChannel()`.

- **The text** can be a starred tag (`*IDMULT_…`).
- **The sounds** come after the text. With several names, one is picked at random.
- **For a sound alone,** give its file name as the text: `say( 0, 1, "scene1.wav" );` (stock `cin_HA.cs`).
- **Lines on one channel wait for each other** when they have sounds, and at most three can wait (read in the exe, not
  run).

<details>
<summary>Details: channels in stock scripts, other values of `to`</summary>

- `channel` is a number so that `killChannel` can silence a speaker [S]. Dynamix's missions give each speaker its own:
  `actorTalks(%id, %tag, %wav)` is `say(0, %id, *(%tag), %wav);`, and `killChannel(%id)` runs when that actor dies.
  Cinematic narration is on 2 [S].
- 0 is by far the commonest value in the corpus. Stock `WAR_Martian_Standoff.cs`'s building messages pass 1234
  (`say(IDSTR_TEAM_YELLOW, 1234, %txt, "ene_struct_dest.wav");`) [S, C].
- OVStdLib 3.51 (dun_Starscaper, 2004) moved every `say(..., 0, ...)` to a channel of its own (10, 11, 12; ambient
  sounds 100-200) "to prevent interference" [C].
- On one channel a line with a sound makes the next wait until it is over, at most three waiting [E, 1.004; not run]
  ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 1, "Lines on one channel").
- A sound alone, with the file's name as the text: [S].
- Other text in `to`, such as SQCGen 3.1's `"MyTeam"` and `"MyTarget"`, is not run. A client reaches one player with
  that player's number, and itself with its own (SQCGen 4.0, `quickchat.cs` `qcx::say()`, `qcx::sayself()`) [C].

</details>

#### The chat flood guard

A player who sends too many chats in a short time is muted for a while. **The guard is in the sender's own client, and
a script's `say()` does not pass through it** (read in the exe, not run). A host answers a flood with `kick()`.

<details>
<summary>Details: the three settings of the guard</summary>

- All of this is a reading of retail 1.000 [E; not run]. Each chat typed, or sent by a chat hot key, is checked
  against `$chat::numConsecutiveAllowed` (default 5), `$chat::consecutiveThreshold` (default 5 s) and
  `$chat::mutePenalty` (default 15 s).
- When that many chats fall within the threshold, the client mutes itself for the penalty and shows
  `IDSTR_MUTE_CHAT_FLOODING`; nothing is sent.
- No stock script sets the three.

</details>

#### `messageBox()`

A message box stays until the player closes it with Enter or OK, so it is read. Dynamix's
`CTF_Stab_n_Grab.cs` ends a game with one:

```
messageBox(%curPlayerNum, strcat("GAME OVER! \n", %Team, " won the game!"));
```

- **Keep the text to 254 characters or fewer,** each `\n` and each tag counted. A longer box is drawn cut, sometimes
  to a few characters.
- **`\n` starts a new line and counts as one character.** `\n\n` leaves a blank line.
- **The box does not grow.** It wraps at about 53 characters, in the middle of a word. A seventh line lies under the
  OK button.
- **Several boxes queue** and are shown one at a time, in the order sent.
- **An open box takes the throttle keys:** they do not reach the vehicle until it is closed ([`fixing-scripts.md`](FIXING_SCRIPTS.md)).
- **A font tag is not read in a box:** `<F2>` is drawn as the text `<F2>`.

<details>
<summary>Details: how long texts are cut, line breaks, long help texts</summary>

The runs here are [R, 1.000 server, 1.003r client] unless another is named.

- Boxes over the limit were drawn cut, to 255 characters or to a few, unpredictably [R]. The community knew it was cut
  (Dolf Kooz, tJY forum, 2000: "it can only hold so much text"; G0liath, Clancore forum, 2004) [C].
- The queue: dun_Starscaper and Wetsun, Clancore [C; R]. The fixed size and the wrap by width: [R].
- The throttle keys: [R, 1.003r and 1.004].
- `\n`, `\n\n` and the box that does not grow: [R]. Dynamix's own boxes use `\n`
  (`messageBox(%curPlayerNum, strcat("GAME OVER! \n", %Team, " won the game!"));`, `CTF_Stab_n_Grab.cs`, the Players
  Council beta of Oct 1998; `"You've committed too many fouls!\nWelcome to The Penalty Box!"`,
  `Starsiege_Football.cs`) [S, pre-release]. The community uses `\n\n`
  (`messagebox(0,"GAME OVER\n\n" @getName(%playerNum)@" won the Game!");`, `SwarmStdLib.cs`) [C].
- `<F2>` at the start is drawn and counted [R], though two community scripts start a box so (CybriTron's
  `AI_CybriTron_Earth_Arena_systems.cs`, `TDM_Bombardment.cs`) [C].
- `localMessageBox()` on the client has the same limit and wrapping, so the limit is the box's [R, 1.003r client].
  Raven [M.I.B.]'s quick chat (2003) gives its help as 17 `localMessageBox()` calls in one function, numbered `(1/17)`
  ..., where its older help was 16 `say()` lines scheduled 4 s apart [C].
- `say()` draws long text whole, as several chat lines that "will scroll off the screen" (Dolf Kooz) [C; R].

</details>

**A box at join is the community's way to greet a player.** It is sent from `player::onAdd()` and drawn at once in the
wait room, before a vehicle is chosen. JOIN GAME cannot be reached until the player presses OK. The box is not shown
again at the drop-in.

<details>
<summary>Evidence and details</summary>

- 261 `player::onAdd()` bodies of the corpus greet so, e.g. NASHERC's "Welcome to NASHERC's " @ $missionName @ "! ..."
  [C].
- Drawn at once, taking the wait room's keys, not shown again: [R, 1.000 server, 1.003r client].

</details>

#### `setHudTimer()`

- **`direction`:** text that starts with `-` or `d` counts down, anything else counts up (`-1`, `1`, `down`, `up`).
- **`timerSet`** names which of the three HUD timers to set, as a string of the digits `1`, `2` and `3`. `12` sets two
  of them, and `a` sets all.
- **Without `player`** the timer goes to every player.
- **To clear a timer,** stock scripts write `setHudTimer(0, 0, "", 1, %player)`.

#### `playSound()`

The `profile` says how far the sound carries: `IDPRF_2D`, `IDPRF_NEAR`, `IDPRF_MEDIUM` or `IDPRF_FAR`. After it you
may name an object or a place for the sound to come from.

**At most 17 sounds play at once** (read in the exe, not run). Sounds of lower priority are held back, and one that
does not loop stops.

<details>
<summary>Details: the limit, and six file names in `sound.cs` that lead nowhere</summary>

- The limit of 17: the engine's test lets one past its limit of 16. `sfxSetMaxBuffers` raises it, to 32 at most. The
  rest are suspended by priority, and a sound that does not loop stops [E, 1.004, not run].
- Six `sfxAddPair()` lines of stock `sound.cs` name files that 1.004 does not hold [S]:
  - `repair_complete.wav` and `cy_repair_complete.wav` (shipped as `repairs_complete.wav`, `cy_repairs_complete.wav`);
  - `hercsmall.wav`, `hercmed.wav`, `hercbig.wav` (shipped as `herc_small.wav`, `herc_med.wav`, `herc_big.wav`);
  - `cy_yel_flag_sur.wav`.

</details>

#### `fadeEvent()`

`out` goes from the view to the colour over `seconds`; `in` goes from the colour back to the view. Use them as a pair,
with the `in` scheduled for when the `out` is done. Stock `randomTransport()` in `multiplayerStdLib.cs` flashes white:

```
fadeEvent(%playerNum, out, 1.0, 1.0, 1.0, 1.0);
schedule(strcat("fadeEvent(", %playerNum, ",in, 1.0, 1.0, 1.0, 1.0);"), 1.2);
```

- **The colour** is red, green, blue, each from 0 to 1. `0,0,1` is blue and `1,0,0` is red.
- **The seconds stand third,** before the colour.
- **`player` 0 fades every screen.** `vehicleIdToPlayerNum()` of an AI vehicle is 0 too, so test the number first when
  an AI may be meant: `if(%playerNum != 0)`.

<details>
<summary>Details: colours and times in stock scripts, and forms nothing explains</summary>

- `out` to the colour, `in` back from it: [S, every stock call].
- The cinematics use a black `out` before a camera change and an `in` at the next path's `waypoint1`
  ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), campaign) [S].
- `0` for every player: `CTFstdLib.cs` `winEvent()`. `randomTransport()` tests `if(%playerNum != 0)` first, because an
  AI vehicle's 0 would fade every screen [S].
- Dynamix's comment over `%orderFade = "fadeEvent(0, out, 5, 0,0,1 );";` is "Fade to Blue", over `1,0,0` "Fade to Red"
  (`Starsiege_Football.cs`) [S].
- `CTFstdLib.cs` fades to the winner's colour at half strength (red `0.5, 0, 0`, yellow `0.5, 0.5, 0`, purple
  `0.345, 0.1254, 0.254`). `WAR_Martian_Standoff.cs` fades to red `1.0, 0, 0` or yellow `1.0, 1.0, 0` before
  `missionEndConditionMet()` [S].
- Stock seconds run from `0.0` to `5` (`HE1.cs` once `100.0`) [S].
- Two of Dynamix's forms nothing explains, both in `HE2.cs` `getAwkward()`: `fadeEvent(0, out, 2, 250,250,250 );` then
  `schedule("fadeEvent(0, in, , 0,0,0 );",4);`. The first has colours over 1, the second an empty `seconds` [S].
- The community uses colours over 1 as well: `3,3,3` in Gen. Raven [M.I.B.]'s `C&D Antipode.cs`, there the blinding
  flash of his stun grenade [C]. Not run: whether a colour over 1 looks different from 1.
- The dunSiege site's cinematics tutorial writes the time last, `fadeEvent(%who, in|out, %r, %g, %b, %time)`. Every
  stock call, the exe's usage text (`fadeEvent id In/Out duration redF greenF blueF` [E]) and the same site's
  `dunStdLib` (`fadeEvent(0, "out", 10, 0.5, 0.5, 0);`) put the seconds third [S, C].

</details>

#### `killChannel()`, `flushChannel()` and `setChannel()`

These act on the channel number you gave to `say()`, from 0 to 65535. Their details below are read in the exe, not
run.

- **`flushChannel()`** stops the sound and drops the waiting lines.
- **`killChannel()`** does that and closes the channel, text included. It stays closed for every player who has had a
  line on it, until they leave the server.
- **`setChannel()`** sets how many sounds play at once (1 to 4) and how many lines may wait (1 to 8, and three unless
  you set it).

<details>
<summary>Evidence and details</summary>

- The three rules: [E, 1.004; not run]. More: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 1.
- `setChannel()` is in no script of the corpus. The checker `cs_lint.py` warns at a fifth line sent at once.

</details>

#### `setCursor()`

It acts on the machine that calls it. Stock sets `"cursor.bmp"`; another of the game's `.bmp` files works the same.

<details>
<summary>Evidence and details</summary>

- Stock `console.cs` sets `"cursor.bmp"` [S]; another of the game's `.bmp` files works the same [C].

</details>

### Objects and world

An object is anything on the map: a vehicle, a building, a marker, a group that holds others. With these commands a
script finds objects, moves them, damages and heals them, and makes new ones.

#### Table: places and distances

| Command | What it does | More |
|---|---|---|
| `getObjectId(path)`, `getObjectName(id)`, `isObject(idOrPath)` | give an object's id, its name, and whether it exists | [entry](#getobjectid-and-isobject) |
| `getPosition(obj [, x\|y\|z\|r\|d])` | gives where an object is, or one coordinate, or its heading | [entry](#getposition-and-setposition) |
| `setPosition(obj, x, y, z [, zrot [, xrot]])` | moves an object there at once, the game's "warp"; `zrot` is in degrees | [entry](#getposition-and-setposition) |
| `getDistance(a, b)`, `getGroupDistance(a, b)` | give the metres between two objects | [entry](#getdistance) |
| `getTerrainHeight(x, y)` | gives the ground's height at a point | [entry](#getterrainheight) |

#### `getObjectId()` and `isObject()`

- **Give an id or a full path.** A bare name works only while the object is at the root (in no group), not in
  `MissionGroup`.
- **`isObject(0)` is `True`** (section 3), so test for 0 yourself.
- **An id can be given out again.** After `deleteObject()` the next object made may get the same id at once. So
  `isObject()` of an old id, seconds later, does not tell you whether the old object is gone.

<details>
<summary>Evidence and details</summary>

- Ids, paths and bare names: [R, 1.003r and 1.000]. The id given out again: [R, 1.000 server].

</details>

#### `getPosition()` and `setPosition()`

With one argument `getPosition()` returns all three numbers, `"x y z"`. A second argument asks for one value, and only
its first letter counts:

| Letter | What you get |
|---|---|
| `x`, `y`, `z` | that coordinate, in metres |
| `r` (or `rot`) | the heading in radians, a unit where a full turn is about 6.28 |
| `d` | the heading in degrees |

**`setPosition()` takes the heading in degrees.** So to copy a heading, pass on what `getPosition(v, d)` gives, not
`rot`. A `z` you pass needs the ground's height in it: see [getTerrainHeight()](#getterrainheight).

**Directions on the map:**

- North is +y, and heading 0 faces north.
- A heading grows to the left: 90 is west (-x), -90 is east (+x).
- The point `%d` metres ahead of heading `%h` (in degrees) is `x + cos(%h + 90) * %d`, `y + sin(%h + 90) * %d`. The
  game has no `cos()` and `sin()`, so a script brings its own.

**A player's vehicle keeps its heading.** `setPosition()` moves it and ignores the heading you give. It faces the way
its drop point in the `.mis` faces. No way to turn a player's vehicle by script is known.

<details>
<summary>Evidence and details</summary>

- Letters, degrees, heading 0 as north: [R, 1.003r and 1.000]. Set 90, it read back `rot` 1.570796 and `d` 89.999995.
- `rot` passed back turned a heading of 90 into 1.57 degrees [R, 1.003r and 1.000].
- North is +y: Mercs' `MI_Mars_3_SandD.cs` calls a direction with `%dy >= 0.866` "north", and `BoostStdLib.cs`'s
  `forward()` moves a vehicle at heading 0 along +y [C].
- The sum for the point ahead: `forward()` [C]; `calcAndDrop()` of stock `CA4.cs` agrees [S]. The engine has no
  `cos()` or `sin()`.
- A player's vehicle ignores the heading, where a script-made Herc turns [R, retail 1.000 server, 1.003r and 1.000
  clients]. It takes its heading from its drop point in the `.mis` [R, the same].

</details>

#### The size and the middle of the map

**No command reads a map's size.** The terrain's main area is -4096 to 4096 on both axes. The map's middle, as its
maker set it, is in `$server::HudMapViewOffsetX` and `$server::HudMapViewOffsetY`, the centre of the HUD map. The HUD
map shows 8192 m by 8192 m around that point.

<details>
<summary>Evidence and details</summary>

- `loadMission()` sets both to 0 before the map script runs. The map script may set them (stock
  `DM_Heavens_Peak.cs`: -1500, 2500). Then they are passed to `setHudMapViewOffset()` [S].
- The 8192 m by 8192 m and the main area: [C, Super Powio's Terrain Exporter]. What lies outside the main area: the
  fold under `getTerrainHeight()`.

</details>

#### `setPosition()` onto a building

A script can put a vehicle on the roof of an interior, a building of class `StaticInterior`, made from a `.dis` file.
**It cannot put one on a destructible building** (a `StaticShape`, made from a `.dts` file): the vehicle ends inside
it.

Two such shapes were tried, and all of this in an improved build made from 1.004, not in the stock game.

To place such a shape itself, put it at `getTerrainHeight()` with nothing added.

<details>
<summary>Details: the buildings tried, all on the map City</summary>

All runs: [R, a 1.004-based improved build, not stock; dedicated server, City].

- A joined player's Herc set 5 m above the roof of an interior (City 8207, 92 m tall) stood on the roof, read back
  there 3 s and 10 s later (z 192.12).
- Set the same way above a destructible building (City 8244, 50 m tall; 8235, 18 m), it ended inside the shape (z
  105.47 on 8244, 5.5 m above the ground) and could not walk on it. 8235, already destroyed and drawn as its wreck
  shape, was not walkable either.
- Two such shapes were tried, City's 8244 and 8235.
- 8207 and 8244 read their base as their place (`getPosition` z = the ground, 100.0). Stock
  `DM_City_on_the_Edge.mis` stands its 15 StaticShapes at the ground's own height too (z 100) [S].

</details>

#### `setPosition()` on a group

You may pass a group or a set in place of one object. **Every member goes to the one point you give,** so the group
loses its spacing (read in the exe, not run). A script that keeps a squad's spacing: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2.

<details>
<summary>Evidence and details</summary>

- Stock campaign scripts pass one (`playerSquad`, `ca0.cs`; `$goad`, `HC2.cs`; `$squad3`, `CC2.cs`) [S].
- Members of groups inside it go to the point too. A vehicle that would stand on another is lifted 10 m at a time
  [E, 1.004; not run]. The checker `cs_lint.py` warns with `--strict`.

</details>

#### `getDistance()`

Give each object as an id or as a full path. Two stock forms, each a part of a longer
statement:

```
getDistance(%obj1, %obj2)
getDistance(getObjectId("MissionGroup/Center"), $playerId)
```

- **For a player, pass the vehicle ID,** as the scripts do. What a player ID gives has not been run.
- **Do not trust the distance to a deleted vehicle.** It read 0 most of the time and tens or hundreds of metres at
  other times. Test `isObject()` first.

<details>
<summary>Evidence and details</summary>

- The first form is from stock `missionstdlib.cs` `checkDistance()`, with a vehicle ID or a nav marker's id; the
  second from stock `CA2.cs` [S].
- In the stock campaign `$playerId` is a vehicle ID: `playerManager::playerNumToVehicleId($playerNum)` (`CA1.cs`) [S].
  The community's `getDistance(%player.car, $navRed)` reads a vehicle ID kept on the player (`RC_Rampage.cs`) [C].
- To the id of a deleted vehicle it read 0 in most ticks and 57-821 m in others [R, 1.000 server].

</details>

#### `getTerrainHeight()`

**Every z you pass is the ground's height plus a height above it.** That goes for `setPosition()`, `dropPod()`,
`setDropPodParams()`, a `Guard` order to a point, and a new object's place. Two stock lines:

```
setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );
%z = getTerrainHeight(%x, %y) + 60;
```

The exception is a point read from an object that is already there: then use that object's `getPosition(%obj, z)`.

- **Where there is no terrain** it gives a negative number, far outside -999.
- **It is the ground's height only.** A building or a vehicle standing there is not counted, so a vehicle placed by it
  can end up inside a building.

<details>
<summary>Details: terrain outside the main area, and a check for vehicles that landed badly</summary>

- Negative, and -999 far outside: [R, 1.003r and 1.000].
- A terrain of the stock size runs from -12288 to 12288 on both axes: the main area, -4096 to 4096, and round it one
  other area of the same size, repeated eight times (not a copy of the main one). Exactly 12288 counts as empty [C,
  Super Powio's Terrain Exporter; not run].
- Stock [S]: `setPosition(%object, %x, %y, getTerrainHeight(%x, %y) );` (CA4.cs),
  `dropPod( %x, %y, getTerrainHeight(%x, %y) );` (CC1.cs), `%z = getTerrainHeight(%x, %y) + 60;`
  (multiplayerStdLib.cs). From an existing object, in a scheduled text (CA4.cs):
  `schedule(   "dropPod(   getPosition(" @ $dropStart1 @ ", x),   getPosition(" @ $dropStart1 @ ", y),   getPosition(" @ $dropStart1 @ ", z),"` ...
- The community does the same in hundreds of files (`%z = getposition(%trigger,z);`,
  `%z = getTerrainHeight(%x,%y)+20;`, Gen. Raven's C&D maps) [C].
- Dolf Kooz's `checkPosition(%this)` mends a bad place [C]. It is in his `ovcStdlib.cs`, Over Run Convoy, and Moon
  Patrol maps, scheduled 5 s after a convoy vehicle is placed and 12 s after a new AI.
  - A vehicle more than 10 m above the ground ("on top of a building or another vehicle", his comment) is moved by up
    to 150 m in x and y, and checked again 4 s later.
  - One found below the ground is lifted to 3 m above it.
  - One placed inside a building stands at ground height and is not caught ("they can still get placed inside of
    buildings", tJY forum, 2000).

</details>

#### Table: damage and repair

| Command | What it does | More |
|---|---|---|
| `healObject(id, amount)` | repairs a vehicle by an amount | [entry](#healobject-and-reloadobject) |
| `reloadObject(id, amount)` | gives a vehicle ammunition | [entry](#healobject-and-reloadobject) |
| `damageObject(id, amount)` | damages a whole object; a very large amount destroys it | [entry](#damageobject) |
| `damageArea(obj, x, y, z, radius, damage)` | sets off a blast around `obj`; the offsets are counted from it | [entry](#damagearea) |
| `damage()`, `damageDetail()` | damage nothing: they print the state of your own vehicle's parts | [entry](#damage-and-damagedetail) |

No command damages one part of a vehicle. `damageObject()` takes a whole object, `damageArea()` a place.

#### `damageObject()`

- **To destroy a vehicle,** pass a very large amount. `healObject(id, -50000)` does the same.
- **The wreck is still an object afterwards.** `isObject()` says `True`, and its fields and stored values stay. Test
  for death with `isGroupDestroyed()`.
- **A wreck cannot be healed back to life.**
- **Who gets the kill:** `%destroyer` in `vehicle::onDestroyed()` is the last one who attacked the vehicle. If nothing
  had hit it, it is the vehicle itself.
- **The amount is not taken off exactly.** On an Olympian with 10000 armor, 100 took about 70.

<details>
<summary>Details: whether the damage comes off the armor or the parts</summary>

- Destroying by a large `damageObject` value or by `healObject(id, -50000)`: [S; C; R, 1.004, 1.003r and 1.000].
- `%destroyer`: section 4, the entry `vehicle::onDestroyed()` [R, 1.000].
- The wreck: `isObject` is `True`, its fields and `dataStore` keys stay, `isGroupDestroyed` is `True`.
  `healObject(%w, 50000)` returns `true` and `isGroupDestroyed` stays `True` [R, 1.003r, 1.000 and 1.004].
- `damageObject(v, 100)` on an Olympian (10000 armor) took about 70 [R, 1.000 and 1.004].
- **It lowers the armor of every part. With no armor component it takes the parts' and weapons' structure instead.** A
  Talon with armor: armor down, structure whole. One loaded from a vehicle file with empty armor and shield mounts:
  armor unchanged, every part and both weapons lost structure [R, 1.000 server; a weapon's hit on such a vehicle not
  run].
- No command damages one component: [E].

</details>

#### `healObject()` and `reloadObject()`

**On the server one `healObject(%v, 50000)` restores every part, armor and weapons.**

**For a player's vehicle, do as Rock does,** the author of a well-known server admin package: eight calls 0.1 s apart,
then a `reloadObject()`. Without that, the player's HUD can go on showing damage on a vehicle that is healed.

- **A damaged vehicle does not repair by itself.**
- **A new vehicle has full ammunition and armor.** So a heal or a reload in `vehicle::onAdd()` changes nothing; do it
  after damage or firing.
- **A smaller heal goes first to the head's armor,** then down a list of parts (in the fold).

<details>
<summary>Details: the order parts are healed in, weapons shot off, Rock's notes</summary>

- One heal of 50000 restores everything, on the server's own reading [R, 1.004 and retail 1.000].
- Rock's way is in `RocksServerAdmin.cs`, `RocksVehicleHeal()`: "I don't know why we have to do this so many times to
  achieve the heal". Spacing the calls fixed "the phantom-damage SS-glitch where damage appears on the HUD, yet the
  vehicle is healed" (his `version.txt` 2.2) [C].
- The order of a smaller heal [R, 1.004 and 1.000]:
  1. the Head's armor, the first part `dumpDamage` lists (a heal larger than its lack does not flow on to another
     part);
  2. the `Armor:` total alone;
  3. the other parts' armor together;
  4. the weapons one at a time, in `dumpDamage` order.
- A heal also puts back a weapon that was shot off, of its mount's type. It is one weapon per heal call, with a
  positive amount only, once that part's repair has nothing left to change. `reloadObject` skips an empty mount [E,
  1.004; not run].
- No repair by itself: [R, 1.004 and 1.000].
- A heal of an undamaged vehicle changes nothing.

</details>

#### `damageArea()`

The blast hits the vehicles and structures around `obj`.

- **It weakens with distance:** the damage falls with the square of it (read in the exe, not run).
- **A structure takes only 1 percent** on a 1.004 server, unless `$server::TeamDamage` is true (read in the exe, not
  run).
- **`%destroyer` is -1** for a vehicle it kills, so no one is named.
- **With damage 0** it only pushes the vehicle (not run).

<details>
<summary>Evidence and details</summary>

- The command and its offsets: [S, C]. The square of the distance and the 1 percent: [E, 1.004; not run].
  `%destroyer`: [C; E, 1.004]. Damage 0: [C; not run].
- The rest: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2, `damageArea`.

</details>

#### `damage()` and `damageDetail()`

They print one console line for each part of the vehicle that this game's own player controls. A dedicated server has
no such vehicle, so there they print nothing (read in the exe, not run).

<details>
<summary>Evidence and details</summary>

- `damage()` gives name, percent, current/full and armor; `damageDetail()` gives what each part contains [E, read in
  retail 1.000, not run in the game].

</details>

#### Table: names, shapes and the world

| Command | What it does | More |
|---|---|---|
| `deleteObject(obj)`, `renameObject(obj, name)` | remove an object, or give it another name | |
| `setShapeVisibility(obj, bool)` | shows or hides an object | |
| `dataStore(obj, key, value)`, `dataRetrieve(obj, key)` | keep a value on an object under a key, and read it back | |
| `forceScope(obj, seconds)` | keeps a far object on every player's machine; server only | [entry](#forcescope) |
| `playAnimSequence(shape, seq [, forward])`, `stopAnimSequence(shape, seq)`, `setAnimSequence(shape, seq, pos)` | move the parts of an animated static shape; doors and lifts: [`moving-things.md`](../skills/starsiege-cs-scripting/references/moving-things.md) | |
| `setStaticShapeShortName(shape, text)`, `setStaticShapeLongName(shape, text)` | set the name a player reads for a building or turret | [entry](#setstaticshapeshortname-and-setstaticshapelongname) |
| `activateObject(...)`, `deactivateObject(...)` | switch an object on or off; not every kind ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), sections 2 and 3) | [entry](#snow-setterraincontainer-and-activateobject) |
| `snow(...)`, `setTerrainContainer(...)` | make it snow; set the gravity ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), sections 2 and 3) | [entry](#snow-setterraincontainer-and-activateobject) |
| `lightTerrain("Terrain")`, `saveTerrain("Terrain", file)` | light the ground anew; write the terrain to a file ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2) | |
| `setTerrainVisibility(8, ...)`, `setTerrainDetail(8, ...)` | set how far a player sees, and how finely the ground is drawn | |

- **Two of these can end the game:** `saveTerrain()` under a new name, and `playAnimSequence()` with a number the shape
  lacks. See [Calls that end the game](#calls-that-end-the-game).
- [`moving-things.md`](../skills/starsiege-cs-scripting/references/moving-things.md) shows doors, lifts, rides, a shot that follows, and an object that a player carries.
- More on the last row: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2, and [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 9.

#### `forceScope()`

Normally a player's machine holds only what is near. This command, on the server, keeps an object there although it is
far away. **Give the seconds:** without them it lasts only 2 s (read in the exe, not run). Stock campaign missions
write 9999.

<details>
<summary>Evidence and details</summary>

- The 2 s: [E, 1.004; not run]. The 9999: [S]. More: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2.

</details>

#### `setStaticShapeShortName()` and `setStaticShapeLongName()`

To show the text of a tag, put the tag's name in quotes, as stock `HA5.cs` does:

```
setStaticShapeLongName( $SafeHouse, "IDSTR_HA5_SCN2" );
```

**Give the shape by its id.** A path does nothing, by a reading of the exe (not run).

<details>
<summary>Evidence and details</summary>

- The tag's name in quotes: [S]. Id only: [E, 1.004; not run]. More: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 2.

</details>

#### `snow()`, `setTerrainContainer()` and `activateObject()`

- **`snow()` called on the server reaches every player** and lasts into the next map, unless `snow(0)` stops it.
- **`setTerrainContainer()`, the gravity, reaches only players who join afterwards.**
- **`activateObject()` does nothing** to a trigger, a turret, a vehicle or a `.dts` building.

These rules are read in the exe and not run, except that community scripts show that `snow()` reaches everyone.

<details>
<summary>Evidence and details</summary>

- `snow()` reaches every player: [C; E, 1.004]. That it lasts into the next map, and the other two rules: [E, 1.004;
  not run].

</details>

#### Table: making objects

| Command | What it does | More |
|---|---|---|
| `newObject(name, Class, …)` | makes a vehicle, turret, building, group or marker | [entry](#newobject-the-forms) |
| `loadObject(name, "file")` | loads an object from a file, such as a vehicle, and returns its id | [entry](#loadobject-and-storeobject) |
| `storeObject(obj, "file")` | writes an object to a file, `.veh` for a vehicle | [entry](#loadobject-and-storeobject) |
| `dropPod(marker [, vehicle])`, `dropPod(x, y, z [, vehicle])`, `dropPod(x1, y1, z1, x2, y2, z2 [, vehicle])` | lets a drop pod fall, with a vehicle in it if you name one; server only | [entry](#droppod-and-setdroppodparams) |
| `setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])` | sets how drop pods fall; `dirZ` must be negative | |

#### `newObject()`: the forms

The class decides what comes after it. Keep to these forms:

| Class | What follows | What you get |
|---|---|---|
| `Herc`, `Tank` or `Flyer` | one vehicle id, a number of that kind of vehicle | the vehicle with its stock weapons and parts |
| `Tank` | a drone's id | a drone; there is no `Drone` class |
| `Turret` | a turret id | a turret |
| `StaticShape` | `"file.dts"` | a destructible building or another shape |
| `StaticInterior` | `"file.dis"` | an interior |
| `SimGroup`, `SimSet`, `SimTrigger`, `ESNavMarker`, `SimMarker` | | a group, a set, a trigger, a nav marker, a marker |

**A wrong form ends the server with no message.** These do it:

- a Herc with an id that is no Herc's, such as `"abc"`, 0, -1, 999, or 25 (a Tank's);
- `Tank, 1`, `Flyer, 1`, or `Turret, 999`;
- a `.dts` in a `StaticInterior`, or a `.dis` in a `StaticShape`.

Milder mistakes return 0 and make nothing: `Drone`, an unknown class, a missing name or class, or extra arguments
(`Herc, 1, 5, 6`).

<details>
<summary>Details: the stars, a turret's reach, the error for `Drone`</summary>

- The mission editor's own calls show the forms [S]. The wrong forms: [C; R, 1.003r and 1.000].
- `Drone` was tried in any case, quoted or not, with the drone ids 60, 65, 71, 94 and 134. The console prints
  `newObject: persistent create failed` [R, 1.004, 1.000 and 1.003r].
- Stars are a `SimStarField` (`RegisterObjects.cs`) [S]. The editor's New Mission makes none, as `newMission.cs` asks
  for `StarField` [S], a class the exe does not have [E, 1.004]. Add Stars from the object menu.
- **A script-made turret** should keep the reach of 200 m every turret starts with (not run): only the mission
  editor's "Activation distance" sets another, not the 500 of `datTurret.cs` [E, 1.004].

</details>

#### `newObject()`: what to do with a new vehicle

A new vehicle lies at 0,0,0, which is under most maps. Do these in order:

1. Give it a team with `setTeam()`.
2. Give it a pilot with `setPilotId()` (section 6).
3. Put it into a group in `MissionGroup` with `addToSet()`.
4. Place it above the ground, or call `redrop()`.
5. Give it its `order()` a second later, from `schedule()`. An order given at the moment the vehicle is made is
   often lost. With the vehicle's ID in `%v`:
   `schedule("order(" @ %v @ ", Guard, \"MissionGroup/patrolPath\");", 1);`

**Positions are one tick late,** a tick being one step of the game's clock. A new vehicle reads `0,0,0` until a tick
after `setPosition()` or `warp()` placed it. After `redrop()` its place can be read at once.

**A new or moved nav marker reads its old place in the tick it is placed.** So give a `Guard` order to
such a marker a second later, or the guard walks to the map's origin.

<details>
<summary>Evidence and details</summary>

- The new vehicle, its place and the order of the steps: [C; R].
- The lost order: [C].
- The position one tick late after `setPosition()` or `warp()`, at once after `redrop()`: [R, 1.003r]
  ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md)).
- The nav marker: a `Guard` order given in the same tick sent the guard to the map's origin, one given 1 s later to
  the marker [R, 1.003r].

</details>

#### `newObject()`: a Herc id of your own

A script can define a new Herc id in the middle of a mission, the way `datVehicle.cs`'s `buildHerc` does:
`newHerc(id, "H"); exec(file);` with a vehicle data file. After that `newObject()` with the id makes the vehicle.

**On a server with players, do not do this unless every client has defined the id too.** A client that never defined
it stops responding when the server makes such a vehicle, while the server goes on listing it as joined.

<details>
<summary>Evidence and details</summary>

- It worked with a new id (46) and with a stock one (33) [R, retail 1.000].
- A stock id defined again: a vehicle already in the game reads the new name but keeps its speed. Only vehicles made
  afterwards take the new values [R, retail 1.000].
- The client that stops responding: [R, a retail 1.000 server, 1.003r client].

</details>

#### `loadObject()` and `storeObject()`

`loadObject()` makes the vehicle a file describes, with its weapons, parts and skin (the picture on its hull). Files
that work:

- a stock `.fvh`, by its bare name (found in `Vehicles\`) or as `"vehicles\\Olympian.fvh"`;
- a `.veh` written by `storeObject()`;
- a `.veh` made with a vehicle-file tool.

The vehicle lies at 0,0,0. Then go on as for `newObject()`: group, team, pilot, place, order.

<details>
<summary>Details: skins from a vehicle file</summary>

- The three kinds of file and the vehicle at 0,0,0: [C; R, 1.003r and 1.000 for the load]. The vehicle moved and fired
  after a player's drop-in [R, 1.003r].
- `.veh` and `.fvh` are the same format. The vehicle is whatever the file holds, its skin included.
- Three Olympians from one `.veh`, two of them with only the file's skin field set (`skins\olyp_cow.bmp`,
  `skins\olyp_cs01.bmp`, bitmaps the client has in its `Skins\` folder), drew in three looks on a joined client. Each
  was still named `Olympian` by `getVehicleName` [R, 1.000 server, 1.003r client].
- Not run: a skin bitmap that the client lacks.

</details>

#### `dropPod()` and `setDropPodParams()`

A `z` you pass needs the ground's height in it: see [getTerrainHeight()](#getterrainheight). The form with six numbers
falls at 400 m/s.

<details>
<summary>Evidence and details</summary>

- `multiplayerStdLib.cs` times its meteorite by the 400 m/s [S]. More: [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 2, "Drop pods". A
  player's vehicle in a pod: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 8.

</details>

### Vehicles and teams

These commands ask who a vehicle belongs to and what it carries, change its side and its looks to others, and make
copies of it. The last table holds the scores and the ways to remove a player.

#### Table: teams and what players see

| Command | What it does | More |
|---|---|---|
| `getTeam(id)`, `setTeam(id, team)` | read and set the team, as the team name's text (section 3) | [entry](#getteam-and-setteam) |
| `getTeamNameFromTeamId(bit)` | gives the same text from a team's number | [entry](#getteam-and-setteam) |
| `getName(player)`, `getSquad(player)` | give a player's name and squad | |
| `getHUDName(id)` | gives the name the HUD shows for an object | [entry](#gethudname-and-getvehiclename) |
| `getVehicleName(id)` | gives the name of the vehicle's type, such as `Olympian` | [entry](#gethudname-and-getvehiclename) |
| `setHostile(team, hostileTeam…)` | says which teams are the enemies of `team` | [entry](#sethostile) |
| `setVehicleRadarVisible(vehicle, bool)` | `false` takes a vehicle off everyone's radar | [entry](#setvehicleradarvisible) |
| `setVehicleSpecialIdentity(veh, on\|off [Yellow\|Blue\|Red\|Purple])` | gives a vehicle a glowing marker, as a flag carrier has | |
| `setNavMarker(marker, active [, player])` | switches a nav point on or off | [entry](#setnavmarker) |

#### `getTeam()` and `setTeam()`

**A neutral object's team reads `False`.** So ask `getTeam(%v) == "False"`, never `== *IDSTR_TEAM_NEUTRAL`.

<details>
<summary>Evidence and details</summary>

- `False` for neutral: [R, 1.004, 1.003r and 1.000].
- `getTeamNameFromTeamId(bit)` gives the same text (stock `multiplayerStdLib.cs`, `getNumberOfPlayersOnTeam`) [S].

</details>

#### `getHUDName()` and `getVehicleName()`

`getVehicleName()` gives the type's name: `Olympian`, `Harabec's Predator`, `Goad`. For an object that is not a
vehicle it gives `False`. A script-made turret's `getHUDName()` was `Yellow Turret`.

<details>
<summary>Evidence and details</summary>

- `getVehicleName`: [C, M.I.B. Scripting Tutorial; R, 1.003r and 1.000]; `False`: [R, 1.003r].
- `Yellow Turret`: [R, 1.003r]. It is one of four such texts in `gui.strings.cs` (`IDSTR_YELLOW_TURRET`, Red, Blue,
  Purple) [S]. Not run: what it gives after a `setTeam()`.

</details>

#### `setHostile()`

**Name all the enemies of a team in one call.** Each call first forgets the team's old enemies, then makes the named
teams its enemies, both ways. With one team alone, that team is hostile to nobody.

**On a server the sides hold for the maps after it too,** until the server is created again. How a map sets them back:
[`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 4. Both rules are read in the exe; the second is not run.

<details>
<summary>Evidence and details</summary>

- Both ways, after forgetting the old ones: [E, 1.004]. Kept for the next maps: the sides are set back only when the
  server is created [E, 1.004; not run].
- In stock only campaign missions call it (section 2.2) [S]. Community multiplayer maps call it too [C].
- One team alone: `setHostile(*IDSTR_TEAM_PURPLE);  // no purple hostilities`, `KOTHstdLib.cs` of Dynamix's January 1999
  beta [S, pre-release].

</details>

#### `setVehicleRadarVisible()`

With `false` the vehicle also leaves the target keys (next and previous), the name tags and the map, and the sensors
of AI and turrets. It stays in sight, and a player can still target it by pointing at it. Called on the server, it
holds for every player. These effects are read in the exe, not run.

<details>
<summary>Evidence and details</summary>

- Stock hides waiting Hercs so (`HA3.cs`: "not visible on radar") [S].
- What else it leaves, that it can be pointed at, and that it holds for every player: [E, 1.004; not run]. More:
  [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 4.

</details>

#### `setNavMarker()`

A nav marker is a point on the map that a player can steer by. In multiplayer, stock `ctfStdLib.cs` switches one on
for a player with `setNavMarker(marker, true, %vehicle)`. Single player uses `-1` as the player, which also
selects the marker, so that its label shows at once (section 7.1, "Nav markers").

- **In multiplayer the player sees nothing until they press N.** Then the marker is labelled, for example
  `nav point (148 m)`. Below 125 m a flat green mark is drawn on the ground at it.
- **For a nav point with a name, place the marker in the `.mis`.** The label is the marker's string tag, and no
  command sets it. A marker made by script reads `nav point`.
- **Switch a `.mis` marker on too.** One left as loaded (neutral, with no `setNavMarker()`) showed no label in a run. It
  is not known whether the team or the missing call was the cause.

<details>
<summary>Details: labels seen, and a marker that showed none</summary>

- `-1` for single player: [S]. That it selects the marker: section 7.1 [S; R, 1.003r].
- On a script-made marker the call shows nothing until N (`IDACTION_NAVPOINT_NEXT`) is pressed, and N labels it with
  or without the call [R, 1.000 server, 1.003r client].
- A `.mis` marker holds a tag of `mission.strings.cs`, and N labels it with that text (training1's `Nav Alpha (57 m)`,
  `ctf_stab_n_grab.mis`'s `Blue Base (57 m)`). The object name is not the text [R, 1.000 server, 1.003r and 1.000
  clients, markers set Red with `setNavMarker`].
- A `.mis` marker left as loaded (Neutral, no `setNavMarker`) showed no label after N [R, 1.000]. Not known: whether
  the team or the call made the difference.

</details>

#### Table: loadout, copies and drops

| Command | What it does | More |
|---|---|---|
| `getVehicleTechBase(veh)` | gives whose technology it is, e.g. `"H"` for human | |
| `getWeaponCount(veh)`, `getWeaponId(veh, i)` | count the weapons, and give the id of one | [entry](#getweaponcount-and-getcomponentcount) |
| `getComponentCount(veh)`, `getComponentId(veh, i)` | the same for the other parts | [entry](#getweaponcount-and-getcomponentcount) |
| `isShutdown(veh)`, `isCloaked(veh)` | say whether the vehicle is shut down, or cloaked | |
| `getTargetId(veh)`, `getCurrentTargetID(veh)` | give the id of the vehicle's target | [entry](#gettargetid) |
| `cloneVehicle(id)` | makes an AI copy of a live vehicle, its loadout included | [entry](#clonevehicle) |
| `redrop(veh)` | moves the vehicle to the next drop point; server only | [entry](#redrop) |
| `violate(veh)` | shuts the vehicle down and strips its ammunition | |

#### `getWeaponCount()` and `getComponentCount()`

The index `i` runs from 0 to the count less 1. This loop writes the id of each part in the console:

```
%count = getComponentCount(%this);
%index = 0;
while (%index < %count)
{
   %id = getComponentId(%this, %index);
   echo(%id);
   %index++;
}
```

<details>
<summary>Evidence and details</summary>

- Stock `missionStdLib.cs`'s `vehicle::salvage()` walks the parts so: `%index = 0; while (%index < %componentCount) {
  %id = getComponentId(%this, %index);` [S]. The `"H"` of `getVehicleTechBase()`: [S].

</details>

#### `getTargetId()`

**With no target the two commands answer differently:** `getTargetId()` gave an empty text and `getCurrentTargetID()`
gave `0`. A test such as `if (!%vehicle)` is what a client script uses after `getTargetId()`.

<details>
<summary>Evidence and details</summary>

- Read of an AI that had just lost its target [R, 1.000 server].
- The client script is RocksSock.cs, after `getTargetId(getNextObject("Squad", 0))` [C].

</details>

#### `cloneVehicle()`

It returns the copy's id. Then give the copy its team, pilot, group, place and order, as for `newObject()`.

- **The game's `Temp` folder must exist.** Without it the command prints `ERROR WRITING` and fails.
- **Called on the dying vehicle in `vehicle::onDestroyed()`, it makes a live copy at once.**
- **Do not keep the id of a vehicle that is gone.** The game gives a deleted vehicle's id out again at once, so the
  old number may name another vehicle.

<details>
<summary>Evidence and details</summary>

- It writes `temp\temp.veh`; the copy and the failure without the folder: [S, stock WAR; R, 1.003r].
- The copy from `vehicle::onDestroyed()`: [R, retail 1.000]. Com. Sentinal's `AI_Rampage.cs` clones there too [C].
- A clone took the id of a wreck deleted 9 s before [R, retail 1.000].

</details>

#### `redrop()`

`redrop()` puts a vehicle on the next drop point of its group, in turn. Every vehicle that drops there moves the turn
on, so in play the place looks random. It returns `False`, which says nothing about success.

**Set the team before you call it.** The group depends on `$server::TeamPlay` and on the vehicle's team. A drop point
that is taken is skipped (section 3, "Drop points").

**When to use it:**

- **`redrop()`** for the vehicles of a standard deathmatch (DM), team deathmatch (TDM) or capture the flag (CTF) map,
  respawns included. A copy made by `cloneVehicle()` is placed with `redrop(%clone)` and needs no `setPosition()`.
- **`setPosition()`,** slightly above the terrain, for a spot you choose, and in novel game modes such as Overrun.
- **`setPosition()` also for the first load of more AI than there are drop points:** redropped, they stack.

<details>
<summary>Details: the counter, and Hercs placed in the `.mis`</summary>

- Each group keeps one counter, shared by every vehicle that drops there [R, 1.004 and 1.000, deathmatch map; E,
  1.004: each group its own counter, so in team play each team's group is walked the same way]. The M.I.B. tutorial
  calls it "a random drop point" [C].
- A Herc placed in the `.mis` takes the next point too and does not go back to its `.mis` place [R, 1.000 server,
  deathmatch map]. Not run: a `.mis`-placed Herc on a team map.
- When to use it: also in [`basics.md`](BASICS.md), "Making AI".

</details>

#### Table: scores, kicks and bans

| Command | What it does | More |
|---|---|---|
| `getKills(player)`, `getDeaths(player)` | give the player's kills and deaths | [entry](#getkills-and-getdeaths) |
| `getTeamKills(team)`, `getTeamDeaths(team)` | the same for a team | [entry](#getkills-and-getdeaths) |
| `getPing(player)`, `getTeamAvgPing(team)` | give the delay to a player's machine, or a team's average | [entry](#getping) |
| `kick(player [, reason])` | throws a player off the server | |
| `ban(player, minutes [, reason])` | keeps a player off for a time | [entry](#ban) |

#### `getKills()` and `getDeaths()`

The stock libraries read these for the scoreboard's Kills and Deaths columns and for the score.

**A map may define `getKills()` itself,** to return a count of its own. That function is then `getKills()` for every
caller. So read all the files the map loads before you say what a call returns. On a stock deathmatch map nothing
defines it, and the game's own command answers.

<details>
<summary>Evidence and details</summary>

- 45 map files define `getKills()` themselves, to return a count the map keeps in its own `vehicle::onDestroyed`
  (stock `WAR_Martian_Standoff.cs`: `%player.numKills`) [S, C]. How a map does it: [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 9, "How a
  map counts kills its own way".
- On a stock deathmatch map no file of the chain defines them: [S; R, 1.004 and 1.000] ([`basics.md`](BASICS.md), "Scoreboard").

</details>

#### `getPing()`

It reads 0 for a client on the server's own PC. What it gives for a client on another machine has not been run, and
Rock wrote that it always returns 0.

<details>
<summary>Evidence and details</summary>

- `0.0` in the wait room and in the field [R, 1.004 and 1.000]. Rock's remark: [C].

</details>

#### `ban()`

**A ban is forgotten when the server restarts.** For a lasting one, block the player's IP address in the server's
firewall. A negative number of minutes does nothing (read in the exe, not run).

<details>
<summary>Evidence and details</summary>

- Forgotten at a restart: [C]. The negative number: [E, 1.004; not run].

</details>

### Vehicle actions and client input

An action is what a key does in the cockpit: throttle, turn, fire. `postAction()` sends one from a script. Most of
this group is for a client's script that acts on its own vehicle, `getNextObject("squad", 0)` (section 3).

**A posted value is not a key's press and release: it holds until another post changes it.**

| Command or action | What it does | More |
|---|---|---|
| `postAction(veh, IDACTION_..., value)` | sends an action with its value to a vehicle | [entry](#postaction) |
| `IDACTION_SPEED`, `IDACTION_STOP`, `IDACTION_REVERSE_THROTTLE` | drive, stop, and turn the throttle's direction round | [entry](#idaction_speed-and-idaction_stop) |
| `IDACTION_YAW` | turns the vehicle: 1 left, -1 right | [entry](#idaction_yaw) |
| `IDACTION_FIRE` | 1 fires until a -1 stops it | [entry](#idaction_fire) |
| `IDACTION_TARGET_SELECTED` | posted with 0, selects a target at once | [entry](#idaction_target_selected) |
| shield actions, to an AI | work an AI's shield parts for it, on a loop | [entry](#shield-actions-for-an-ai) |
| `bindAction(device, make, [shift,] key, TO, IDACTION_..., value)` | binds a key or button to an action | [entry](#bindaction) |
| `inputRelease()` | returns `False` and releases no posted press | [entry](#idaction_fire) |
| `record(name)` | records the client's game to `recordings\<name>.rec` | [entry](#record) |

#### `postAction()`

- **Send it to a vehicle that exists,** never to a player ID.
- **Always give the value.** Without one it prints its usage and does nothing.
- **Write 0 and fractions as text with a sign:** `"-0"`, `"+0.5"`. A plain 0 or 0.5 arrives as another number (read in
  the exe, not run). The checker `cs_lint.py` warns.
- **`True` does not mean that it worked.** It answers `True` also when the vehicle has no power and the value is not
  applied.

Other actions are the cloak `IDACTION_CAMOUFLAGE`, `IDACTION_ECM_TOGGLE`, `IDACTION_THERMAL_DIFFUSER_TOGGLE`, the
radar's `IDACTION_SENSOR_MODE_TOGGLE`, and the shield focus.

**Do not drive a vehicle this way from a server's script.** `IDACTION_SPEED` 1 or `IDACTION_STOP` 1, posted by a
server's script to a Herc it had made, ended the server. That was on retail 1.000 with nobody joined; 1.004 has not
been tried. An AI is moved by `order()` (section 6).

<details>
<summary>Details: why a plain 0 goes wrong, and the runs that ended the server</summary>

- A posted value holds until another post changes it [R, a 1.003r client on a 1.000 server]. No value: [R, 1.003r
  client]. The action takes no make or break.
- A posted value that begins with a digit is first looked up as an object's id, and id 0 is the game's own object list
  (2048 on a server, another id on a client). So 0 and 0.5 arrive as that number [E, retail 1.000 and 1.004; not run
  in Starsiege; Dynamix's Tribes 1.2 release notes name the same fault]. More: [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 4, `postAction`.
- **The server that ended** (0xC0000005) [R, retail 1.000 server, nobody joined, the Herc with AI pilot 64 and given
  no `setPilotId()`]. `IDACTION_FIRE` 1 did not end it, but the Herc neither moved nor hit a Herc held in front of it.
- Not run: the same with a player joined (the AI started), on a player's vehicle, on 1.004. No corpus script posts
  `IDACTION_SPEED` or `IDACTION_STOP` from a server.

</details>

#### `IDACTION_SPEED` and `IDACTION_STOP`

| Posted | What the vehicle does |
|---|---|
| `IDACTION_SPEED` 1 or 0 | drives full forward: **0 is not a release** |
| `IDACTION_SPEED` -1 | drives full backward |
| `IDACTION_STOP` 1 | stops after a few metres and holds its place; nothing else stops it |
| `IDACTION_REVERSE_THROTTLE` 1 | turns the throttle's direction round; a second post turns it back; from a stop it does nothing |

The 0 here is a plain 0, which, by a reading of the game's code, arrives as another number (see
[`postAction()`](#postaction)). Whether `"-0"` ends a drive, a turn or a fire has not been run: use the ways given
here.

**After a -1 the vehicle takes a few seconds to turn round** when it was going full forward. So a backward time
counted from the -1 includes those seconds.

<details>
<summary>Evidence and details</summary>

- Each posted `IDACTION_SPEED` value sets the throttle, whatever came before [R, 1.000 server, 1.003r client].
  `IDACTION_STOP` and `IDACTION_REVERSE_THROTTLE`: [R, the same].
- The key maps bind `IDACTION_REVERSE_THROTTLE` with no value (stock `keyMaps\_defKeyboard.cs:21`,
  `bindaction( keyboard, make,  numpad0, TO, IDACTION_REVERSE_THROTTLE );`; `Joystick.cs`'s `button4`) [S, C].
- A Herc given `IDACTION_SPEED` 1.0 moves within a second [R, stock 1.004 client].

</details>

#### `IDACTION_YAW`

- **1 and a plain 0 turn left** (the heading rises), **-1 turns right.** A -1 posted into a left turn reverses it.
- **Only `IDACTION_STOP` 1 stops a turn.** The vehicle then holds its heading. A script ends every turn it started
  with it.
- **The rate is about 1.05 radians a second,** whatever the value.
- **After a stop, the value you had before does nothing.** `IDACTION_YAW` 1 posted after `IDACTION_STOP` gave no turn.
  Post a clearly different value in between (that cure is read in the exe).

<details>
<summary>Details: values that were ignored</summary>

- Each posted value sets the turn's direction, whatever came before; 1 and 0 turn the left arrow's way [R, 1.000
  server, 1.003r client]. -1 does as the right arrow's make does (`IDACTION_YAW, "-1.0"`, stock
  `keyMaps\_defKeyboard.cs:26`) [S], and reverses a left turn at the same rate [R, the same].
- `IDACTION_YAW` 1 after `IDACTION_STOP` did nothing [R, 1.000 server, 1.003r client]. After a stop the vehicle
  ignores a value within 0.25 of the one before it; another value in between frees it [E, 1.004].
- A -1 posted mid-turn was once ignored. `postAction` does not say what kind of device a value comes from, and taken
  for a mouse step it does almost nothing [E, 1.004].

</details>

#### `IDACTION_FIRE`

- **A posted 1 fires at every reload until the ammunition is gone.**
- **A posted -1 stops it.** These do not: 0, 0.5, 1, 2, `IDACTION_STOP` 1 and `inputRelease()`.
- **For one shot,** post 1, then -1 within the reload.

After a -1, a 1 fires again. A -1 with nothing before it fires nothing.

<details>
<summary>Details: the runs, the stock fire keys, and which weapons fire</summary>

- All of the above: [R, a 1.003r client on a 1.000 server]. 1, then -1 0.2 s later, laid one mine of a Proximity 6
  pack; 1 then 0 laid all six. A real tap of the bound fire key fires one shot.
- Stock binds a `make` (1) and a `break` (0) for its fire keys (`keyMaps\_defKeyboard.cs:63-64`:
  `bindaction( keyboard, make,  space, TO, IDACTION_FIRE, 1 );`, the same with `break` and 0;
  `Keyboard_Mouse.cs:31-32`, the left mouse button) [S].
- No corpus script posts `IDACTION_FIRE`.
- Which weapons it fires (the selected group, linked or in turn): [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 4, "Fire".
- `inputRelease()` returns `False`; `inputRelease(keyboard0)` prints its usage [R, 1.003r client].

</details>

<details>
<summary>Details: `IDACTION_FIRE` -1 in a key map</summary>

- -1 is a press value in stock. `keyMaps\WingmanLight.cs:29` binds
  `bindAction( mouse0, make, shift, button0, TO, IDACTION_FIRE, -1.0 );`, its `break` 0.0 (and the ATR2 pack's
  `Keyboard_Mouse.cs:29`) [S, C]. No script, comment or document of the corpus says what it is for.
- Bound so after `keyboard_mouse.cs`, neither a plain left press nor shift + left fired, and shift + left stopped a
  running posted fire. With the plain lines bound again after them, both fired [R, a 1.003r client on a 1.000 server,
  real mouse input].
- So the line bound last to `mouse0 button0` decides what the button does, shift or not (a reading, not tested).
- On the keyboard stock keeps the two apart: `keyMaps\_defKeyboard.cs:81` binds `n` to `IDACTION_NAVPOINT_NEXT`, line
  82 `shift, n` to `IDACTION_NAVPOINT_PREV` [S]. For a mouse button this is not run.

</details>

#### `IDACTION_TARGET_SELECTED`

This selects at once, and `onTargeted` runs in the same tick. The plain 0 worked here in a run:

```
postAction(%vehicleId, IDACTION_TARGET_SELECTED, 0);
```

<details>
<summary>Evidence and details</summary>

- [R, 1.000 server, 1.003r client]. A following 1 gave no new event.

</details>

#### Shield actions for an AI

AI do not work a shield modulator or a shield capacitor (two parts that manage the shield) as a good player does. A
script can do it for them:

1. Post the shield focus once.
2. Post `IDACTION_SHIELD_TRACK` again and again, on a loop.

**One `IDACTION_SHIELD_TRACK` post is a gamble,** because each post turns the tracking over, on or off. That is why
the scripts repeat it (read in the exe, not run).

<details>
<summary>Evidence and details</summary>

- Scripts post both to AI [C]. Rock's Killer Klones v2.0 (`RocksKlones.cs`, 2002: "Added the AI Auto-Scapping") does
  it every 250 ms.
- Each track post turns the tracking over, and a new vehicle's tracking has no fixed start, so one post is a gamble
  and a loop works [E, retail 1.000 and 1.004; not run].
- Why, the other scripts (Drake's `smodFocus()`, the fragment in mkhcybrids' `dm_avalanche.cs`), and the parts an AI
  uses by itself: [`AI_PILOTS.md`](AI_PILOTS.md), the rules to know first and section 8.

</details>

#### `bindAction()`

The second argument is `make` for the press of a key or `break` for its release. Stock binds both for the space bar.
This line is the press, and a second one with `break` and 0 is the release:

```
bindaction( keyboard, make,  space, TO, IDACTION_FIRE, 1 );
```

<details>
<summary>Evidence and details</summary>

- The stock key maps in `keyMaps\` do it so [S]. The command prints `False`, as it has no return value [R, 1.003r
  client].

</details>

#### `record()`

**Call it after the main menu has opened, directly before `joinServer()`.**

- **Too early,** in a start-up script, it makes no file: opening the main menu empties the name.
- **Too late,** once in the game, it prints `you must start recording BEFORE you enter a game`.
- **A game recorded on a 1.004 server does not play back** on any stock version.

The manual's own way is the Recordings option, a prompt at the start of each mission.

<details>
<summary>Evidence and details</summary>

- Where to call it, and the message: [R, a 1.003r client on a retail 1.000 server; R, 1.004].
- Opening the main menu empties the name [E, 1.004]. `record()` in a start-up script followed by `+connect` printed
  `Recording file set to ...` and made no file [R, an improved 1.004 build, not stock].
- The Recordings option: [S, manual]. No playback of a 1.004 server's game: [C; E, 1.004] ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 8).

</details>

### Calls that end the game

**Give the game's own commands every argument they need.** One that is left out is an old pointer from memory (a
leftover address), not an empty value. These calls ended the game:

- `fov(N)` on a server or in the main menu. It never changes the view anyway.
- `setTurretOwner()` on an object that is no turret. A group of turrets is right.
- `playAnimSequence()` with a number the shape lacks.
- `getFancyDeathMessage()` without the three counts of `$deathMessage`.
- `newObject()` with a vehicle id nothing defines, or in another [wrong form](#newobject-the-forms).
- `saveTerrain()` under a new name.
- `IDACTION_SPEED` or `IDACTION_STOP` posted from a server's script: see [postAction()](#postaction).

<details>
<summary>Evidence and details</summary>

- The first six: [R, stock 1.004 under Wine, one run each]. A group of turrets is right: [C]. The cases:
  [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 9.

</details>

#### Commands never to type bare

These ended or broke the game when they were called with nothing in the brackets:

- **Crashed:** `debug()`, `deleteClient()`, `loadSinglePlayMission()`, `preLoad()`, `Ted::attachToTerrain()`,
  `Ted::getMaxBrushDetail()`, `Ted::redo()`.
- **Stopped with a "Pure Virtual Function" error:** `inputOpen()`, `world()`, and `stopPlayerVehicle()` ("crashes
  server").
- **"Causes problems, eventually crashes":** `newServer()`, `deleteServer()`, `disconnect()`, `ME::ReloadMission()`.
- **Closed the client or the game:** `newClient()`, `createSSMutex()`, `quit()`.
- **"Kills all input on the client"** until the game is restarted: `inputClose()`.

`resetSimTimer(300);` froze the game, and Windows 98 with it, by one report. Stock calls it with nothing in the
brackets.

<details>
<summary>Details: where the list comes from, and one client per desktop</summary>

- The list is from `SS function.doc` [C], an annotated copy of Orogogus's function list, which called each console
  command with no arguments; made on 1.004. The report on `resetSimTimer(300);` is in an annotated copy of the same
  list [C]. Stock has `resetSimTimer();` in `loadMission()` [S].
- `createSSMutex();` makes a Windows mutex, a mark other programs can see, named `StarSiege`. Stock `console.cs` calls
  it for every start that is not `-s`. When it exists already (another client is running) the game ends at once with
  exit code 1, before any window or further script line [E, retail 1.000]. So there is one client per desktop. A
  dedicated server (`-s`) does not call it.
- Seen in runs: `newClient()` on a 1.004 server returned `True` and made no player, and `deleteClient()` after it
  ended the server ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md)) [R, 1.004].

</details>

### Time and flow

These commands run code later, read the clock, roll the dice, and end the map.

| Command | What it does | More |
|---|---|---|
| `schedule(codeText, seconds [, object])` | runs a text as code, later | [entry](#schedule), [rules](#schedule-rules) |
| `flushConsoleScheduler()` | cancels everything that is scheduled | [entry](#flushconsolescheduler) |
| `eval(codeText)` | runs a text as code now | |
| `exec(file)` | runs a file: `.cs`, `.mis`, `.dsc` or `.mac` | |
| `getCurrentTime()`, `getSimTime()` | give the time in the simulation: whole seconds, or with fractions | [entry](#getcurrenttime-and-getsimtime) |
| `randomInt(min, max)`, `randomFloat(min, max)` | give a random number; both need both arguments | [entry](#randomint-and-randomfloat) |
| `isGroupDestroyed(group [, more…])` | true when everything named is dead | [entry](#isgroupdestroyed) |
| `isSafe(team, centreObject, radius [, true])` | true when no enemy is near the object | [entry](#issafe) |
| `Pick(objOrSet, …)` | gives a random vehicle or shape from the objects or sets named | |
| `missionEndConditionMet()` | ends a multiplayer map | [entry](#missionendconditionmet) |
| `missionObjStatus()`, `forceToDebrief([reason])` | say how the objectives stand, and end a single-player mission (section 2.2) | |
| `deleteVariables(pattern)`, `deleteFunctions(pattern)` | remove globals or functions by name | [entry](#deletevariables-and-deletefunctions) |

#### `schedule()`

It keeps the text and runs it after that many seconds:

```
schedule("say(0, 1, \"Go!\");", 3);
```

- **It returns the time at which the text will run,** in whole seconds on the clock of `getCurrentTime()`. It returns
  `False` if nothing was scheduled.
- **With an object as third argument,** the text does not run if that object is deleted first. An object that is
  already gone at the call gives `False`, and `0` counts as no object.
- **A wreck is not deleted,** so a text tied to a vehicle still runs after the vehicle is destroyed. A text that must
  not run after a death tests the vehicle itself, with `isGroupDestroyed()`, on the server only.
- **Keep the text under 768 characters** (read in the exe, not run).

How to write the text, and the mistakes that hang the game: [schedule() rules](#schedule-rules).

<details>
<summary>Evidence and details</summary>

- It runs in global scope, and returns whole seconds: [S; R, 1.004, 1.003r, 1.000]. The example's form: [S].
- The third argument: [R, 1.003r and 1.000]. No script of the corpus passes one [S, C].
- The wreck: [R, 1.000 server, 1.003r client, tied to the client's own vehicle]. Not run: a vehicle deleted on the
  client before the time (a wreck cleared).
- 768 characters: [E, 1.004; not run] (the skill's [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 6).

</details>

#### `flushConsoleScheduler()`

**It cancels the stock libraries' scheduled texts too,** not only your own. Community scripts call it to stop
functions that go on scheduling themselves.

<details>
<summary>Details: what it cancels, and who calls it</summary>

- The stock libraries' texts it would cancel: `CTFstdLib.cs` `carrierDeath()`, `multiplayerStdLib.cs`
  `Zen::recharged()`, `missionStdLib.cs` `checkDistance()` [S].
- Stock `stdlib.cs` calls it at each mission load on a command-line server only (`if ($CmdLineServer)`) [S].
- Rock's admin package calls it in `onMissionEnd()` ("less crashes for schedule-intense implementations... like AIs
  and cloning"), Post-Prometheus `ab4.cs` "To prevent self-scheduling functions from ghosting over" [C].

</details>

#### `getCurrentTime()` and `getSimTime()`

- **Use `getCurrentTime()`** to compare with a time you stored; it gives whole seconds.
- **Use `getSimTime()`** when you need fractions.
- **`getSimTime()` stands still while a function runs.** You cannot measure how long a function takes with it.
- **After 100,000 seconds (28 hours)** `getSimTime()` shows whole seconds only (read in the exe).

<details>
<summary>Evidence and details</summary>

- Stock pads compare `getCurrentTime()` with stored reset times [S].
- In a scheduled call `getSimTime()` reads the time the call was scheduled for, to 0.01 s. A 0.01 s chain read 5,
  5.01, 5.02 ...; 1.004 prints 5.01999, its cut last digit [R, 1.004, 1.003r and 1.000]. A 0.01 s chain of 50 steps
  ran within one second of wall clock.
- It runs on a joined client too (Nova's and Gen. Raven's ping, SQCGen's timers) [C].
- It shows six digits in all, hence the 100,000 s [E, 1.004]. It stands still while a function runs [R, 1.004 and
  1.000].

</details>

#### `randomInt()` and `randomFloat()`

No command sets where the row of random numbers begins, so a scene with AI never plays the same twice (read in the
exe, not run).

<details>
<summary>Evidence and details</summary>

- `randomFloat` needs both arguments, though its usage text says one.
- Both are seeded from the clock when the game starts, the AI's shared generator at each vehicle made; no command sets
  a seed [E, 1.004; not run].

</details>

#### `isGroupDestroyed()`

It works on one vehicle, on a structure, on a group, and on several of them at once. A wreck counts as destroyed. One
live vehicle among them makes the answer false.

**Test `isObject()` first.** A vehicle removed by `deleteObject()` reads as not destroyed. The command also stops at
the first id that names nothing, returns `False`, and does not look at the rest (read in the exe, not run).

<details>
<summary>Evidence and details</summary>

- Wrecks, groups and lists: [R, 1.003r and 1.000].
- Structures: stock `CE2.cs` tests `isGroupDestroyed(myGetObjectId("MissionGroup/Metagens/Alpha"))` [S], and a
  structure destroyed by `damageObject()` reads True [R, retail 1.000].
- After `deleteObject()`: `isObject` False and `isGroupDestroyed` False, `object not found` printed [R, 1.000].
- The stop at the first id that names nothing: [E, retail 1.000 and 1.004; not run]. With no argument it prints its
  usage and returns lowercase `"true"` [E, the same; not run].

</details>

#### `isSafe()`

It looks for a living Herc, tank or turret that is hostile to `team` (a team name, not Neutral). It searches a box
that reaches `radius` metres each way from the object.

- **Flyers and drones never count.**
- **Any fourth argument leaves the turrets out.**

These rules are read in the exe, not run.

<details>
<summary>Evidence and details</summary>

- The rules: [E, 1.004; not run]. Stock `CA4.cs` passes `true` once the base has no power [S]. The rest:
  [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 5, `isSafe`.

</details>

#### `missionEndConditionMet()`

It takes no argument and names no winner. **The script says who won before the map ends.** Stock
`WAR_Martian_Standoff.cs` does it in `checkForWin()` with these lines, a fade in the winner's colour first:

```
fadeEvent( 0, out, 1.5, 1.0, 0, 0 );
schedule( "missionEndConditionMet();", 1.6 );
%txt = "Red team wins!";
messageBox(0, %txt);
```

Leave time to read the box: stock `CTFstdLib.cs` fades after 5 s and ends the map after 10 s.

<details>
<summary>Evidence and details</summary>

- Both stock forms: [S]; the second is `CTFstdLib.cs`'s `winEvent()`. Every call in the corpus has no argument [S, C].

</details>

#### `deleteVariables()` and `deleteFunctions()`

**Write the name as text, in quotes:** `deleteVariables("$navAlpha");`. Without the quotes the command gets what the
variable holds, and the `$global` stays (read from scripts, not run).

- **`*` stands for any ending,** as in `"$ScoreBoard::*"`. `"$my_st*"` clears `$my_stNote` but not `$my_st` itself, so
  name that one too.
- **`deleteFunctions()` takes the game's own commands away too,** until the server is restarted. Give it full names or
  your own prefix, never a short wildcard: `"red*"` fits `redrop`.

<details>
<summary>Evidence and details</summary>

- Without quotes: 107 community files do it [C, read; not run].
- After `deleteFunctions("getKills")` the command is gone until the server is restarted [R, 1.004 and 1.000]. More:
  [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 5.
- `deleteVariables("$my_st*")` cleared `$my_stNote` and `$my_stPlace` and left `$my_st` itself [R, retail 1.000].

</details>

### Formatted text

Briefing fields, `setGameInfo()` text and chat text accept layout codes in pointed brackets, for fonts, margins and
pictures. A [message box](#messagebox) does not read them. These codes are called layout tags; they are not the
`IDSTR_` kind of tag.

| Code | What it does |
|---|---|
| `<f0>`…`<f6>` | font: 0 normal green, 1 pale yellow, 2 bright yellow, 3 bright green, 4 gray, 5 red, 6 italic |
| `<jl>` `<jc>` `<jr>` | text to the left, centred, to the right |
| `<L#>`, `<R#>` | left and right margin, counted in spaces |
| `<n>` | new line |
| `<S#>` | line spacing; the digit is double the spacing: `<S2>` single, `<S3>` one and a half, `<S4>` double |
| `<Y#>` | moves up # pixels |
| `<b#,#:file.bmp>` | a picture |
| `<tIDSOME_TAG>` | the text of a tag |
| `<V name>`, `<V$name>` | the value of that global on the client that draws the text |
| `<<` | a plain `<` |

- **Upper and lower case both work.**
- **A `<` with no closing `>` drops the rest of the text.** So does a code longer than 255 characters.
- **Set the margins back** before the `\n` that starts the new line.

<details>
<summary>Details: Dynamix's notes on the codes, and what the parser takes</summary>

- The codes and where they work: [S]. The fonts are Dynamix's list in `esf.strings.cs` [S].
- `<S#>`, the margins counted in spaces (`<L##>` and `<R##>`), `<Bx.bmp>` for a bitmap, and the advice to reset the
  margins before the `\n`: Dynamix's note to translators in the 1.004 `sim.strings.cs`, lines 1262-1276 [S; not seen
  in a run].
- Case: Dynamix's note calls the commands "CASE SENSITIVE" and writes `<F#>`, `<Jl>`, `<Jr>`, `<Jc>`. Yet `<f2>`,
  `<f0>`, `<jl>`, `<jr>`, `<jc>` change font and alignment in the Game Info panel and in chat as the upper case does
  [E, retail 1.000; R, 1.003r and 1.004]. The stock scripts write both cases (`<Jl>` 305 times, `<jl>` 19; `<F#>` 170,
  `<f#>` 71; `<JC>` 38) [S].
- The parser, the part of the game that reads the codes [E, retail 1.000]:
  - `<Y#>` moves the pen up # pixels, unclamped (no limit is set on the number).
  - The `<S#>` digit is a value with default 2 and minimum 1 (so `<S0>` acts as `<S1>`), which fits Dynamix's note.
  - `<F#>` takes fonts 0-9, a number with no font loaded giving font 0.
  - At most 8 bitmaps per text.
  - `<<` gives a literal `<`; a `<` with no closing `>`, or a tag longer than 255 characters, drops the rest of the
    text.
- `<Y1>`, `<R1>` and `<B0,0:nosuch.bmp>` (no such file) print with the tag gone; `<S1>` draws only the top pixels of
  its line [R, retail 1.000].

</details>

#### A global in a text: `<V name>`

The value shown is the client's own, never the server's. That holds for a server's `setGameInfo()` and `say()` lines
too. A client that has not set the global shows an empty `[]`.

<details>
<summary>Evidence and details</summary>

- It works in the Game Info panel and in chat [R, 1.000 server, 1.003r client], only in controls that enable it [E].
  To the server the `$` inside the quotes is plain text.
- A `say()` line sent from `player::onAdd` reaches the joining player's wait-room chat [R, the same].

</details>

#### Codes that hang a player's game

**A margin wider than the line hangs the client that draws it.** So does a picture wider than the space left, by a
reading of the exe. Keep your own margins and pictures small.

**Players can put codes in chat and in their names.** So both need a guard against `<`:

- **Chat, on each player's machine:** "Censor Chat Messages" on (`$pref::chatCensor = "True"`), with `<l` in the censor
  list. Without `<l` in the list the client still hangs.
- **Names, on the server:** a script checks each name when the player joins, and kicks a player whose name holds such a
  code.

<details>
<summary>Details: how the hang comes about, censor lists, Rock's name check</summary>

- Chat lines go through the same parser on every receiving client (`<F#>` prefix + the message) [E].
- With `<L#>`/`<R#>` margins wider than the line, the word-wrap loop shortens the text past its start and writes zeros
  backwards through memory [E]. A server's `say(0, 0, ...)` with `<L999>` or `<R999>` at the head of the text hung the
  joined client, the server going on unharmed [R, retail 1.000 server and client]. A `<B…>` bitmap wider than the
  space left loops forever [E].
- With `$pref::chatCensor = "True"` a client's censor deletes the words of its `$censor::word` list from incoming
  chat, the server's `say()` text included [C; S, Pilot Guide; R, retail 1.000].
- **A censor list needs `<l`**, as the one in Anticrash.zip has: with `<l` listed, `<L999>` and `<R999>` are drawn
  blanked (`%!999>...`) and the client goes on. One edition of the M.I.B. "Server Crash Immunity" `censor.cs` lists
  only `"<r"`, `"<y"`, `"<s"`, `"<b"`, and `<L999>` still hung the client [R, retail 1.000]. The other edition has
  `"<l"` too [C].
- Rock's server admin package checks names from its `RocksPlayerOnAdd(%player)`: `RocksTagDetector(%player)` kicks a
  player whose `getName(%player)` holds a `<` that is not a font tag `<f1>` to `<f8>` [C].

</details>

### schedule() rules

`schedule()` stores **text** and runs it later, outside the function that scheduled it. Nearly every mistake with it
comes from that.

**Where to find what:** [putting a value in](#putting-a-value-into-the-text) ·
[quotes](#quotes-inside-the-text) · [passing a name](#passing-the-name-of-a-global) ·
[repeating](#a-function-that-repeats-itself) · [order and long timers](#when-the-text-runs)

#### Putting a value into the text

By the time the text runs, the function that scheduled it has ended, and its `%local` variables are gone. **So join
the value in with `@`:**

```
schedule("deleteObject(" @ %wreck @ ");", 5);
```

A `%wreck` written inside the quotes would be empty when the text runs.

**A `$global` can be used in two ways:**

- **Written inside the text,** it is read when the text runs. `schedule("order($lead, Attack, $target);", 10);` orders
  whoever `$target` is in 10 seconds.
- **Joined in with `@`,** it keeps the value it had at the call.

<details>
<summary>Evidence and details</summary>

- A `%local` named inside the text is empty then, and one inside escaped quotes is the literal text `%local`
  [R, 1.003r].
- Joining the value in is the M.I.B. tutorial's rule; about 9,400 corpus calls do it. The example deletes a wreck;
  deleting a player's own wreck while the player is at the vehicle choice is safe.
- A global inside or joined in: [R, 1.003r].

</details>

#### Quotes inside the text

**A quote inside the text is written `\"`.** A text value goes inside such quotes, joined in, so that its spaces and
commas stay one argument. From stock `CC2.cs`:

```
schedule("say(0," @ $playerId @ ", \"" @ %str @ "\");", 0.25);
```

- **A path needs the quotes too,** though it has no space. Without them `MissionGroup/base` is one word divided by
  another, with no message (read from scripts, not run). `schedule("f($path);", 5);` is right as well.
- **A value that may be empty needs them too,** since `f(1,)` is a syntax error.
- **Never build a text from a player's words.** A quote in them ends your text early, and the rest runs as code on
  your server.
- **A syntax error inside the text shows only when the text runs** (read in the exe).

<details>
<summary>Details: more stock forms, and how a player's words can run</summary>

- `schedule("say(0, 1, \"Go!\");", 3);` [S]. The example above is stock `CC2.cs:601` [S].
- `"repeatGeneralOrder(" @ %playerId @ ", \"" @ %order @ "\"" @ ");"` (stock `missionStdLib.cs:1519`) [S].
- A `$global` array indexed by a local's value: `"setPosition($Shockwave[\"" @ %team @ "\"], ...);"`
  (`Harvest_StdLib.cs`, `%team` holding `Red Team`) [C]. The `%local`'s value is fixed when the text is made, the
  `$global` named bare is read when it runs.
- The bare path, where the function gets the result of the division: [C, read; not run].
- Text built from a value holding a quote runs what follows the quote: the value `x"); $hack = 1; f("y` set `$hack`
  [R, 1.004, 1.000 and 1.003r].
- The syntax error that shows only when the text runs: [E].

</details>

#### Passing the name of a global

**A name inside escaped quotes arrives as text,** not as its value. `schedule("f(\"$g\");", 1)` calls `f` with the
text `$g`. In `eval()` text it is the same.

This can be used on purpose. A function that is handed a global's name can build new text from it, and so read or set
that global. It works for a `$global` only: a `%local` belongs to one call and is never reached this way.

<details>
<summary>Details: how stock does it, and names built in `eval()`</summary>

- Stock's form `schedule("trevorsCloneVehicle(\"$yellowHerc1\", ...);", ...)` (`WAR_Martian_Standoff.cs:222`) passes
  the global's **name** on purpose. `trevorsCloneVehicle(%globalVarName, ...)` builds new script text from it [S]:
  - `schedule(%globalVarName @ " = " @ %clone @ ";", 0)`, so `$yellowHerc1` is set to the clone's id;
  - `%path = %globalVarName @ "Path"`, put bare into the `order` text, so `$yellowHerc1Path` is read when it runs.
- In a run, `eval("%v = " @ %name @ ";")` gave the global's value when the text ran [R, 1.004, 1.000 and 1.003r].
- Eval text can build the name of a `%local` (`eval("%r = %" @ %name @ ";")`) or of a dot-operator variable
  (`eval("%v." @ %field @ " = 4;")`) [R, 1.004, 1.000 and 1.003r; no script of the corpus builds a `%local`'s name].

</details>

#### A function that repeats itself

A repeating check is a function that schedules itself again. Two rules keep it from doing harm:

1. **Give it a stop condition.**
2. **Never schedule it again with 0 seconds:** the game hangs. Use 0.1 or more (read in the exe, not run).

This one counts down in the console and stops at 0:

```
function countDown(%left)
{
   if (%left <= 0)
   {
      return;
   }
   echo(%left);
   %next = %left - 1;
   schedule("countDown(" @ %next @ ");", 1);
}
```

**Pass on every argument the function was given.** One that is left out is empty from the second round on.

**Do not poll for something the game reports.** Polling means asking again and again on a timer. If a callback or a
trigger reports the event, use that. Where no event reports it, polling is the last resort, with a stop condition.

<details>
<summary>Details: checks in stock and community scripts that miss something</summary>

- 0 seconds: [E, 1.004; not run].
- `distCheck()` of `cb3.cs` and `cd3.cs` leaves out its seventh argument, `%params`, so from the second check on its
  callback gets an empty value [S, read].
- A check every few seconds sees a moving vehicle only where it is then. Dolf Kooz's `checkConvoyArrive()` runs every
  10 s, 200 m written in its comparison; his `$OVendPointRadius = 200;` is read by no line: "smaller disatnces may be
  missed" [C]. His loss check runs from `vehicle::onDestroyed()` instead. A trigger at the point reports the arrival
  itself.
- A game mode may have no cheaper way than polling: stock `training2.cs` polls `$Client::InMapView` once a second [S].

</details>

#### When the text runs

- **Never before the function that scheduled it has ended,** even with 0 seconds.
- **Two texts due at the same moment** run in the order they were scheduled.
- **A long timer set in `onMissionLoad()` runs early on a dedicated server,** from the second mission on. It is early
  by as long as the server has been up. Start it from something after the load, such as a player's join (section 11).

<details>
<summary>Evidence and details</summary>

- After the function has ended: [R, 1.003r]. The order: [R, 1.003r and 1.000].
- The early timer: the clock restarts at 0 at the load and then catches up with the uptime [R, 1.003r and 1.000; E]
  ([`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 4).
- The scheduler ran 100,000 due texts in one second; 1,000,000 due at once held the game clock for 136 s [R, 1.003r].
- Pending text at a mission change, Dolf Kooz's note on it and the runs: [`schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md). Both files are
  references of the skill `starsiege-cs-scripting`.

</details>

## 6. AI vehicles: the script side

An AI vehicle gets two things from a script: a pilot, which says how well it fights, and an order, which says what it
does. This section is what you must type for both.

**What the AI then does** is in [`AI_PILOTS.md`](AI_PILOTS.md), which is also the skill [`starsiege-ai-pilots`](AI_PILOTS.md). There you find what
each `Pilot` field and each order makes it do, Dynamix's default pilots with their values, vehicles with no pilot,
what an AI can target, how many AI a server holds, and how to test AI.

- [The first steps](#the-first-steps)
- [The Pilot block](#the-pilot-block): [the ten numbers](#the-ten-numbers),
  [where a block may stand](#where-a-block-may-stand), [its fields in a script](#reading-and-writing-a-blocks-fields),
  [names](#giving-ai-vehicles-names)
- [setPilotId()](#setpilotid) and [which ids are whose](#which-ids-are-whose)
- [What a script hears of an AI's hits](#what-a-script-hears-of-an-ais-hits)
- [order()](#order), [its keywords](#order-keywords), [HoldPosition](#holdposition-with-other-orders) and
  [related commands](#related-commands)

### The first steps

With a vehicle's ID in `%herc`, and a group of path markers named `patrolPath` on your map, two calls make it a guard
that follows the path:

```
setPilotId(%herc, 21);
order(%herc, Guard, "MissionGroup/patrolPath");
```

1. **Pick a pilot.** 21 is one of Dynamix's default pilots, which every mission has. You need no block of your own.
2. **Give an order.** `order()` alone moves an AI vehicle. Its pilot works the throttle and stops by itself, so never
   post it `IDACTION_SPEED` or `IDACTION_STOP`.
3. **Drop in to see it move.** AI act only after the first player has dropped in (section 11). A pilot set in
   `onMissionLoad()` takes effect then.
4. **A vehicle your script has just made** gets its order a second later (section 5, "`newObject()`: what to do with a
   new vehicle").

<details>
<summary>Evidence and details</summary>

- The stock missions move AI by `order()` alone [S] ([`AI_PILOTS.md`](AI_PILOTS.md), the rules to know first).
- The pilot set in `onMissionLoad`, in effect at the first drop-in: [R, 1.003r and 1.000].

</details>

### The Pilot block

To make AI of your own strength, write a `Pilot` block in your map's `.cs`, outside any function:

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

Then give it to a vehicle by its id: `setPilotId(%herc, 28);`.

<details>
<summary>Evidence and details</summary>

- Dynamix's own list of a `Pilot` block's fields, each with its type and unit, is the comment block that opens the
  stock pilot files `datPilot_hu.cs` and `datPilot_cy.cs` [S].

</details>

#### The ten numbers

**Set all ten numbers,** from `skill` to `orderFreq`. A field left out is not 0: the AI uses whatever its memory held
there. The gap does not show from script, where the field reads empty. This is read in the exe, not run.

**The numbers are used as written.** Nothing keeps them inside 0 to 1, and values above 1 do odd things. An `accuracy`
of exactly 1.0 takes the shake out of the aim; 2.0 aims like 0.0 (read in the exe, not run).

<details>
<summary>Details: which fields are left out, and values above 1.0</summary>

- Retail 1.000 and stock 1.004 set none of the ten when they reset the pilots [E, retail 1.000 and 1.004; not run]. A
  script reading the field back (`Sentry.orderFreq`) gets empty all the same.
- `orderFreq` is the field most often left out: about one Pilot block in five of the corpus (496 of 2,696; 224 of the
  1,278 different blocks; the 136 stock blocks all have it). Two blocks named `Harabec` lack `activateDist` and
  `deactivateBuff` [C].
- `skill`, `accuracy` and `aggressiveness` above 1.0 reach the AI unchanged, and where it weighs one against 1 minus
  it, that side goes negative. `accuracy` exactly 1.0 switches the aim jitter off, and above 1.0 the jitter comes back
  [E, retail 1.000 and 1.004; the jitter 1.004; not run]. What each value then does: [`AI_PILOTS.md`](AI_PILOTS.md), section 1.

</details>

#### Where a block may stand

- **Outside any function,** it is made when the file runs.
- **Inside a function,** it is made each time that function runs. Before that it does not exist.
- **It is gone at the next mission load** unless it is made again.
- **A field's value may be a `$global`,** read when the block is made.
- **Two blocks with one id: the first one defined is the pilot.** No vehicle takes the later one. So a map's block on
  one of Dynamix's ids is never used.

<details>
<summary>Evidence and details</summary>

- Rock's Turkey Shoot (`RocksTurkeys.cs`) defines `Pilot Turkey` (id 33) and `Pilot Farmer` (34) in the function it
  runs at the start of every mission, before it makes the vehicles that use them [C].
- `WAR_AI_ShakeUp.cs` (starsparkle2 pack, "mods here by dolf kooz") makes its `Pilot Special` (id 33) again inside the
  function that clones a player's vehicle, with `name = $assasinName;` after
  `$assasinName = "Evil " @ getHUDName( %playerVeh );` [C].
- The rest: [R, 1.004, 1.000 and 1.003r]. `MyPilot` stands for the word after `Pilot`.
  - Before the block's function has run, `MyPilot.name` gives `False` and `Could not locate object: MyPilot`.
  - In the next mission the fields read `False`, and a vehicle given its id keeps its own name.
  - A later block on the same id is made (its own fields read back by its bare name), but no vehicle takes it, whether
    `setPilotId()` ran before or after it was made. A name written on it shows nowhere.
  - This is why a map's block on 16-24 does not name the pilot: stock `missionStdLib.cs` defines those ids first.

</details>

#### Reading and writing a block's fields

The word after `Pilot`, with a dot and a field's name, reads or sets that field: `MyPilot.name`, `MyPilot.id`,
`MyPilot.skill`. The case of the letters does not matter. A field the block did not set reads empty.

- **The word alone is not an object.** `isObject(MyPilot)` is `False`, and `getObjectId(MyPilot)` is empty.
- **You cannot add a field of your own.** Only the fields on Dynamix's list are kept. `MyPilot.mine = 5;` stores
  nothing.

<details>
<summary>Details: the campaign's own fields, and a script that uses one</summary>

- Reading, writing and the word alone: [R, 1.004, 1.000 and 1.003r]. `%n.name` with `%n` holding the text `MyPilot`
  reads the same.
- Reading a field not on the list gives `False` with the console line `object: "MyPilot" does not have a field:
  "mine"` [R, 1.004, 1.000 and 1.003r; run with `name`, `id`, `skill`, not with a campaign field].
- A float (a number with a fraction) read back may show its rounding: 0.9 written reads `0.899998` on 1.004 and 1.003r
  (`0.9` on 1.000).
- **The list** (the comment that opens `datPilot_hu.cs`): the twelve fields a multiplayer block sets, and the
  campaign's `callsign`, `headMedia`, `race`, `personality`, `soundVolName`, the voice lines `CR1` … `DC1` and the
  rest [S]. In the stock blocks each voice line holds a `.wav` file name in the volume `soundVolName` names (`CR1 =
  "sm_Jaguar_CR1.wav";`, `datpilot_hu.cs`) [S].
- **Two more are the campaign's alone** [S; not run]. A multiplayer block needs neither.
  - `generic = true;` marks, in Dynamix's words, 'a "selectable" generic pilot', one of "the initial pilots".
  - `isGenericReservoir = true;` marks a replacement, which "cannot be explicitly added to the missions" and appears
    only when a squad mate dies.
- A campaign field holds text a script can use. Orogogus's wingman script (tJY forum, "Notes on AI profiles", 2000)
  sets `CR1 = "My honor is to obey";` in its `Pilot Spirit` block and reads it back as `%wingmanName.CR1`, where
  `%wingmanName` holds `getHudName(%wingman)`. The block's bare name and its `name` are the same word, `Spirit` [C].

</details>

#### Giving AI vehicles names

The block's `name` is what a player reads when they target the vehicle. **To give several vehicles different names,
change the block's name before you make each vehicle.** Gen. Raven's `AI_Generator.cs` does it so:

```
Elite1.name = getName(%scanner) @ "'s Clone"; setPilotId($herc1, 38);
```

- **A player keeps the name the block had when their game received the vehicle.** A rename in play changes no label
  already shown to them.
- **A player who joins later sees one name for all of that pilot's vehicles:** the one the block holds at their join.
- **On the server** `getHUDName()` follows the block at once, for every vehicle on that pilot.

<details>
<summary>Evidence and details</summary>

- **On the server** a written `name` renames, in `getHUDName()`, every vehicle on that pilot at once, whether written
  before or after `setPilotId()`, with no new `setPilotId()` [R, 1.004, 1.000 and 1.003r].
- **On a client** the HUD keeps the name the block held when the client received the vehicle: at the client's join, or
  when the vehicle was made after it [R, retail 1.000 server and client].
- A client that joins later receives every vehicle at its join. A vehicle made while the block read "First" showed
  "Second", the name at the client's join [R, retail 1.000; not run: a second rename before a later join].
- Renaming before each vehicle: Gen. Raven, `AI_Generator.cs`; the same in Com. Sentinal's `SS_Millionaire.cs` [C; R].
  The names then differ only on clients already joined when each vehicle was made.
- Orogogus's tutorial (*Starsiege Scripting Tutorial: AIs*, 2000) describes the client's side: "Once setPilot() is run
  on an AI unit, however, the properties stick to it, and stay put even if the pilot profile is changed". His Wingman
  script names each player's clone `"Mecha-" @ getHudName(%vehicleId)` [C]. The run puts the moment the name sticks at
  the client's receipt of the vehicle, not at `setPilotId()` [R, retail 1.000].

</details>

### `setPilotId()`

`setPilotId(vehicleId, pilotId)` gives a vehicle its pilot. With a block of your own, `getHUDName()` then shows the
block's `name`.

- **Do not test what it returns.** It has no return value, which the console prints as `False`.
- **Give a vehicle its pilot once.** Each call takes about 2.6 KB of the server's memory until a restart.
- **Only a vehicle takes a pilot.** On a building, a shape, a turret or a marker it changes nothing and does no harm.
- **On a player's own vehicle it acts too:** it gives the player's aim the pilot's shake, and `setPilotId(%v, -1)`
  does not undo it (read in the exe).

<details>
<summary>Evidence and details</summary>

- No return value: [E, R]. The block's name in `getHUDName`: [R, 1.003r and 1.000].
- The 2.6 KB: [E, retail 1.000 and 1.004; R, an improved build with that code unchanged: 33,132 calls, 85.8 MB].
- Only a vehicle: [R, 1.003r].
- On a player's vehicle: the pilot's accuracy jitter [E, 1.004].

</details>

#### A vehicle with no pilot, or a wrong id

- **A vehicle you give no pilot flies pilot 0,** one of Dynamix's default pilots, and it fights.
- **An id that names no block changes nothing.** The vehicle keeps the pilot it had. This holds for 0 and for 16 and
  up; the ids 1 to 15 are [another case](#which-ids-are-whose).
- **A vehicle that never fires may have no pilot at all.** It drives and obeys orders but never looks for a target.
  This can happen to a vehicle placed in the mission editor, when its pilot's block was not loaded or its pilot is
  "None". A `setPilotId()` with an id that has a block mends it.

These rules are read in the exe; the runs agree with them where there are any.

**A vehicle placed in the mission editor** has its pilot id in the `.mis`. `setPilotId()` is for vehicles a script
makes or wants changed.

<details>
<summary>Details: pilot 0, and the ways a vehicle comes to have no pilot</summary>

- **Pilot 0** [E, retail 1.000 and 1.004; not run]: every vehicle starts with pilot id 0, and `newObject()` leaves it.
  At its spawn on the server it takes the first `Pilot` block with that id, stock `missionStdLib.cs`'s
  `pilotAverageAggressive` ("the original default"), which every mission loads before the map's script. This agrees
  with the runs: such Hercs fought [R, 1.003r and retail 1.000].
- **An id with no block** (0, or 16 and up) keeps the earlier pilot [E, retail 1.000 and 1.004; not run], so a
  script-made vehicle goes on flying pilot 0. This fits the runs, where such an id left the HUD name as it was [R,
  1.003r and 1.000; only `getHUDName` was read].
- **A vehicle with no pilot record** drives and obeys orders but never looks for a target and never fires [E, retail
  1.000 and 1.004; not run]. Read in the exe, it has none in these cases:
  - it spawned with pilot "None" (-1);
  - it spawned with an id whose block was not loaded: an editor vehicle, or any vehicle that spawned holding id 0
    while no id-0 block was loaded;
  - on 1.004, it was given an id of 1-15 in multiplayer.

  It stays so until a `setPilotId()` finds a block. What the AI then does: [`starsiege-ai-pilots`](AI_PILOTS.md), section 3.
- AI given id 28, whose block was in a file that was not loaded, never fired [R, a modified 1.004 build with an AI
  layer of its own, not stock]. In stock code a script-made vehicle so given keeps pilot 0 [E, retail 1.000 and 1.004;
  not run]. Both can hold.
- Not traced: a vehicle kept over a mission change.
- **Editor vehicles:** the pilot id is in the `.mis` [S; the saved id E]. The vehicle takes the id saved in its
  record; records too old to hold one read 0 [E, retail 1.000 and 1.004; not run].
- No stock script calls `setPilotId()` (stock 1.000 and 1.004) [S]. The community uses it widely [C].

</details>

#### Which ids are whose

| Ids | Whose they are | Use them? |
|---|---|---|
| 0 and 16-24 | Dynamix's default pilots, in every mission | yes, with no block in your map |
| 1 to 15 | the campaign's own pilots | **never on a map** |
| 25 to 27 | free | they work; scripts begin at 28 |
| 28 and up | free | yes, for blocks of your own |

- **On retail 1.000 an id from 1 to 15 ends the server,** with or without a block on it. On 1.004 the vehicle gets no
  pilot, with no crash.
- **The default pilots have no `name`.**

<details>
<summary>Evidence and details</summary>

- **0 and 16-24** stand at the top of stock `missionStdLib.cs` ("the default pilots -- very important!"), which every
  mission loads [S]: `setPilotId(v, 21);` works with no block in the map. A map's own block on one of these ids is not
  used, as stock's blocks come first [R, 1.004, 1.000 and 1.003r].
- **1 to 15** are looked up only in the campaign roster (the campaign's list of pilots), never in the `Pilot` blocks
  [E, 1.004]. Multiplayer never fills the roster; the campaign screen, training, a loaded game or the console command
  `CampaignLoad(<campaign>, <playerName>)` do [E, 1.004].
  - On 1.004 and 1.003r such a vehicle gets no pilot and keeps its own name, with no crash [R, 1.004 and 1.003r; E,
    1.004].
  - On retail 1.000 each such id ends the server (exit code 0xC0000005), whether or not the map defines a block on it
    or runs `exec("datpilot_hu.cs")` (that file's blocks are not the roster) [R, 1.000; E, retail 1.000].
  - What such a vehicle then does: [`starsiege-ai-pilots`](AI_PILOTS.md), section 3.
- **25 and up:** blocks with these ids named the pilot on all three exes [R, 1.004, 1.003r and 1.000]. Beginning at 28
  is the M.I.B. tutorial's way ("ID numbers start at 28 and go from there") and the corpus's [C].

</details>

### What a script hears of an AI's hits

Each direct hit is one call of `vehicle::onAttacked()`. A blast calls it once for each part it reaches. Which kinds of
damage do not call it: section 4, the entry `vehicle::onAttacked()`.

**A ram is reported the wrong way round.** When an AI Herc runs into a player's standing Herc, `onAttacked()` names
the AI as the one attacked and the player's vehicle as the attacker.

<details>
<summary>Evidence and details</summary>

- One call for each direct hit: [R, 1.003r]. A blast: [E, 1.004]. Energy weapons' hits count too.
- The ram: [R, 1.003r].

</details>

### `order()`

`order(obj, keyword [, value…])` tells an AI what to do. `obj` is a vehicle's ID, a group, or a full path in quotes. A
group passes the order on to every member.

- **It returns nothing,** so you cannot test whether an order worked. The console prints `False` for good and bad
  orders alike.
- **The case of a keyword does not matter.**
- **An unknown keyword** prints `parseOrder: unknown order: X`. X is the vehicle or path you gave, not the keyword.
- **A bare name as the object** prints `parseOrder: unable to locate primary object NAME`. Give the full path.
- **On a player's own Herc** `Guard`, `Attack`, `Formation` and `Retreat` drive it while the order lasts, and
  `order(%v, Clear)` hands it back to the player.

<details>
<summary>Evidence and details</summary>

- Return value, case and the two messages: [R, 1.003r and 1.000].
- A group: members of the groups inside it get the order too [E, 1.004; not run].
- On a joined player's Herc: [E, 1.004; R, 1.004]. The AI never fires for the player. What the order then makes the
  Herc do: [`AI_PILOTS.md`](AI_PILOTS.md), section 4.

</details>

#### `order()`: keywords

| Keyword | Value | What it is for |
|---|---|---|
| `Guard` | an object, a path or group in quotes, or `x, y, z` | go there and guard, or follow the path |
| `Attack` | a target's id, or `Pick(...)` | attack it; 0 empties the target |
| `Retreat` | none, or a group of markers | drive away from the enemy, or along the markers if you name them |
| `Clear` | none | drop its `Attack`, `Guard`, `Formation` and `Retreat` orders |
| `Speed` | `low`, `medium` or `high` | how fast; any other word means `low` |
| `Formation` | a formation's name | keep places in a formation |
| `MakeLeader` | `true` or `false` | make the vehicle its group's leader |
| `HoldFire`, `HoldPosition`, `Cloak`, `ShutDown`, `ZigZag`, `UseActiveRadar` | `true` or `false` | switch on or off what the word says |
| `Acknowledge` | `true` or `false` | only play the acknowledging radio message |
| `Rotation` | a number or `true` | deal the places in the formation out again |
| `Height` | min, max | flyers only: how high |
| `FlyThrough` | `true` or `false` | flyers only: pass the marker and do not land |

**Write `true` to switch something on, as stock does.** `1` and `yes` mean off, and so does a missing value.

**On a flyer, `ShutDown` and `HoldPosition` do the same with `false` as with `true`** (read in the exe, not run). What
each order makes an AI do: [`AI_PILOTS.md`](AI_PILOTS.md), section 4.

<details>
<summary>Details: `true`, `on` and `set`, and the two flyer orders that differ</summary>

- The keywords and the values they take: the exe's order parser [E] and the stock missions' use [S].
- **Order booleans (on or off values) accept only `true`, `on` or `set` as "on", in any case (`"true"` quoted too);
  any other value means off, `1`, `yes` and a missing value included** [E; R, 1.003r, run with `HoldFire`].
- Two exceptions, both for flyers [E, 1.004; not run]:
  - `ShutDown` and `HoldPosition` do the same with `false` as with `true` ([`AI_PILOTS.md`](AI_PILOTS.md), section 4);
  - `FlyThrough` is on for a word that begins with `t` or `1`, so `on` and `set` switch it off.
- Stock `WAR_Martian_Standoff.cs` writes `order( "MissionGroup/redBase/t1", shutdown, True );` to take a turret
  off-line [S].

</details>

#### `order()`: notes on single keywords

- **`Attack` with 0** empties the AI's target at once, but does not end a fight by itself: the AI may take a target
  again.
- **`Guard` with `x, y, z`:** the z needs the ground's height in it, as every position does. See
  [getTerrainHeight()](#getterrainheight).
- **`Formation`** needs a formation made by `newFormation(name, x,y,z, x,y,z, …)`. With a name that was never defined
  the order does nothing, and no message says so (read in the exe, not run).
- **`MakeLeader`** moves the vehicle to the front of its group. A loop that walks the group with `getNextObject()` and
  gives this order changes the walk under itself.

<details>
<summary>Details: each keyword's sources</summary>

- `Attack` 0: a guard goes home or takes the target again, an AI with no order takes one again; [`starsiege-ai-pilots`](AI_PILOTS.md),
  section 4 [R, 1.000 server, 1.003r client].
- `Guard`: Gen. Raven's C&D maps write `%z = getTerrainHeight(%x,%y);` with x and y read from the player's nav marker
  [C].
- `Retreat`: `order(%curTargetId, Retreat, "MissionGroup/Paths/Drone/Retreat");` (stock `training3.cs`) [S].
- `Formation`: stock has `Delta`, `SingleFile`, `Pickup`, `Att0`…`Att8` [S]. The undefined name: [E, 1.004; not run].
- `MakeLeader` calls `vehicle::onNewLeader` before `order` returns, and moves the vehicle to the front of its group's
  `getNextObject()` walk, the others keeping their order [R, 1.003r and 1.000].
- `Acknowledge` only plays the message [E, 1.004]. Stock `missionStdLib.cs` gives it to squad mates by
  `orderSquadMate()` [S].
- `Rotation`: accepted, no `unknown order` line [R, 1.003r and 1.000]. It deals the formation slots of the whole group
  out again, as the leader's `Formation` does [E, 1.004]. No script of the corpus uses it.
- `FlyThrough`: [`AI_PILOTS.md`](AI_PILOTS.md), section 4 [E, 1.004].

</details>

#### `HoldPosition` with other orders

**`Attack` releases an AI that holds its position.** Whether a `Guard` order does has not been run, so switch the hold
off beside it, as stock does. What the hold does to a vehicle on a path is not known either.

<details>
<summary>Evidence and details</summary>

- `Attack`: [R, 1.003r, 1.004 and 1.000]. Stock switches the hold off beside a `Guard` in `CA1.cs` [S].
- Stock also gives `HoldPosition` true beside a `Guard` on a path to vehicles meant to drive it (`HA1.cs`, `HA2.cs`,
  `HB4.CS`'s `CybridI`), and `HB4.CS` halts a convoy for 3 s with it [S].
- The runs of a held vehicle had no path order, so what the hold does to one is not known. More: [`AI_PILOTS.md`](AI_PILOTS.md),
  section 4.

</details>

#### Related commands

- **`orderSquadMate(...)`** is the same command as `order()`, with squad radio chatter.
- **`setHercOwner(slave, owner)`** attaches escorts to an owner.
- **Formations,** the stock pattern in three calls: section 7.1, Formations.

In the campaign the squad mates chosen on the campaign screen cloak when the player cloaks. Whether an owned vehicle
does: [`AI_PILOTS.md`](AI_PILOTS.md), section 4, `Cloak`.

## 7. Stock library helpers

The game comes with libraries of ready functions: a teleport, an explosion, a meteor shower, repair pads. Look here
before you write such a thing yourself. "Stock" means made by Dynamix and shipped with the game.

### Which library holds what

| Library | How your map gets it |
|---|---|
| `missionStdLib.cs` | the game runs it before every map's `.cs` |
| `multiplayerStdLib.cs` | your map runs it: `exec("multiplayerStdLib.cs");` |
| `DMstdLib.cs` or `CTFstdLib.cs`, the game-type library | your map runs one of them: `exec("DMstdLib.cs");` or `exec("CTFstdLib.cs");` |

A deathmatch map starts with these two lines (stock `DM_Requiem_for_Gen_Lanz.cs`):

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
```

<details>
<summary>Evidence and details</summary>

- The three libraries [S]. `missionStdLib.cs` is run by `loadMission()` in stock `stdlib.cs`. Every stock multiplayer
  map runs `multiplayerStdLib.cs` itself.
- Dynamix documented `multiplayerStdLib.cs` in `STDLIBIN.DOC`, "Multiplayer Standard Library" (Ryan R. Phay,
  1999-04-23, on the retail 1.02 disc in `EXTRAS\EDITOR\DOCO`) [S].
- All of section 7 rests on the stock scripts [S], unless a line says otherwise.

</details>

### The helpers in one table

These are in `multiplayerStdLib.cs`:

| Function | Use |
|---|---|
| `randomTransport(%obj, %x1, %y1, %x2, %y2)` | teleport to a random spot in a rectangle, with sound and fade |
| `warp(%obj1, %obj2)` | move `%obj1` to the position of `%obj2` |
| `withinDistance(%obj1, %obj2, %distance)` | true or false: are the two that near |
| `blast(%exploder, %range, %damage [, %exclude])` | damage players' vehicles around an object |
| `bigExplosion(%obj)` | the same with 10000 damage and a range of 200 m |
| `dropMeteor(%type, %rate, %count, ...)` | a meteor shower |
| `timeDifference(%t1, %t2)` | a text such as "1 minute, 32 seconds" |
| `getFullPath(%object)` | the object's path, `MissionGroup\...\name` |
| `antiTeamKill(%offender)` | the stock penalty for killing a team-mate |
| `vehicle::onAttacked()`, the library's own | the penalty for hitting a team-mate, off by default |
| `Zen::onEnter()`, `Zen::work()`, `Zen::onLeave()` | heal, ammo and Zen pads |

These are in other libraries:

| Function | Library | Use |
|---|---|---|
| `desertSounds()` and other sound sets | `missionStdLib.cs` | background sounds |
| `alarmSoundsOn()`, `alarmSoundsOff()` | `missionStdLib.cs` | a looping alarm at an object |
| `checkDistance()`, `checkBoundary()` | `missionStdLib.cs` | call a function while two objects are near each other |
| `missionLog(...)` | `missionStdLib.cs` | write to a log |
| `getPlayerScore(%p)`, `getTeamScore(%t)`, `initScoreBoard()`, `setRules()` | the game-type library | the score and the rules |
| `initGlobalVars()` | `CTFstdLib.cs` | a clean start for a capture-the-flag map |
| `saveMission("multiplayer\\<map>.mis")` | `stdlib.cs` | write `MissionGroup` as it stands into that `.mis`; not run |

`dbecho(level, ...)` also writes a line, but it is an engine command, one built into the game's program (section 10).

<details>
<summary>Details: saveMission()</summary>

- `saveMission()`: [S, C; not run]. More: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5.

</details>

### Teleports: randomTransport()

Give two opposite corners of a rectangle. The vehicle fades and appears at a random spot inside it. Stock
`DM_Requiem_for_Gen_Lanz.cs` does it like this:

```
function transportToBlueBase(%vehicleId)
{
	echo("Transporting to Blue Base");
	randomTransport(%vehicleId, 2151, 1078, 2185, 802);
}
```

- **The move comes 1 s after the call,** and the vehicle arrives 60 m above the ground.
- **A script from a beta of the game may give seven arguments,** with a z after each y. For 1.004, take the two z
  values out, or the vehicle lands in the wrong place (not run).

<details>
<summary>Evidence and details</summary>

- The library calls `setPosition()` 1 s later at `getTerrainHeight(%x, %y) + 60`. Its comment and `STDLIBIN.DOC` say
  40 m; the code adds 60 [S].
- The seven arguments of the betas' form [S; read, not run].

</details>

### Explosions: blast() and bigExplosion()

`blast()` damages players' vehicles, and only vehicles, within `%range` metres of an object. The damage is full at the
object and falls evenly to 0 at `%range`.

**Nobody gets the credit for a kill by `blast()` or `bigExplosion()`.** A vehicle that nothing had hit before counts as
its own `%destroyer` (section 4). A kill by a blast is not run.

<details>
<summary>Evidence and details</summary>

- `blast()` calls `resetLastHitBy()` before each `damageObject()`, so no attacker is credited [S]. Not run: a kill by a
  blast.
- `bigExplosion(%obj)` is `blast(%obj, 200, 10000, 0)`: 10000 damage at `%obj`, falling to 0 at 200 m, no attacker
  credited [S].

</details>

### Meteors: dropMeteor()

`dropMeteor(%type, %rate, %count, ...)` lets meteorites fall, one after the other. The numbers after `%count` are two
boxes: where the meteorites start, and where they land. Stock `DM_Impact.cs` calls
`dropMeteor("default", -40, -1, ...)`.

#### The arguments

| Argument | Meaning |
|---|---|
| `%type` | the pattern, in the next table |
| `%rate` | seconds to the next meteorite; negative: a random wait from 0 to that many seconds |
| `%count` | how many fall. **0 or below: the shower never ends** |
| arguments 4 to 7 | the box of the start points: x1, y1, x2, y2, two corners |
| arguments 8 to 11 | the box of the landing points, in the same form. Left out or all 0: the first box is used |

| `%type` | What the code does |
|---|---|
| `"focalStart"` | all start from one point, arguments 8 and 9 |
| `"focalEnd"` | all hit one point, arguments 8 and 9 |
| `"vertical"` | they fall straight down, at random points of the landing box |
| `"focus"` | start and end at arguments 4 and 5 |
| anything else, such as `"default"` | random start and end inside the two boxes |

#### What to watch for

- **The first meteorite falls at the call.** The library has no call to stop a shower. A dedicated server drops it at
  a mission change ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3).
- **Write the words exactly:** `"vertical"` and `"focalEnd"`. The examples in the library's own comment misspell them, and
  a word that does not match gives the random pattern.
- **For `"focalStart"` do not follow the order in the library's comment.** Give the start point as arguments 8 and 9, and
  the far corner of the landing box as 10 and 11 (read in the code, not run).
- **Each meteorite does damage where it lands,** like a `blast()` of 7000 with a range of 120 m.
- **To hit one point every time,** use `"default"` and give the point as both corners of the second box (not run).
- **Your map must hold the shape of the meteorite,** an object at `MissionGroup\meteorite`.

A map can make that shape by script (community map `CTF_Red_Star.cs`):

```
$meteorite=newObject("meteorite",staticshape,"xobstacle.dts");
addToSet("MissionGroup",$meteorite);
setShapeVisibility($meteorite,false);
```

<details>
<summary>Details: the comment against the code, and what falls</summary>

- The types `focalStart`, `focalEnd`, `vertical` and "anything else" are in Dynamix's comment above the function.
  `"focus"` is in no comment or document. The code compares the words case-sensitively. The comment's examples
  `"verticle"` and `"focalend"` match none of them and take the random path; `Playin'_God.cs` calls it with
  `"verticle"` [S, C].
- **Why a count of 0 never ends:** the code lowers `%count` every time, then schedules the next meteorite while `%count`
  is not 0. Its test `if(count != -1)` names the bare word `count`, not `%count` [S].
- **The boxes in the code:** start point at random in arguments 4-7 (`%xHigh1, %yHigh1, %xHigh2, %yHigh2`), landing
  point in arguments 8-11 (`%xLow1` ... `%yLow2`). `"focus"` uses `%xHigh1, %yHigh1`.
- **The order for `focalStart`:** it starts from arguments 8 and 9 and lands between (8, 9) and (10, 11), 0 when left
  out, while its comment line puts the landing box first. In the comment's order the shower lands between the start
  point and 0, 0. `focalEnd` lands on arguments 8 and 9, as its comment line says [S, read; not run].
- **Why `"default"` for one point:** the next call is scheduled with `%type` as a bare word. That word can come back in
  another case (section 1.1) and then match none of the words. `"default"` with the landing point as both corners hits
  that point all the same [S, read; not run].
- Each meteorite is `dropPod()` of the shape `MissionGroup\meteorite` from z 1800 to the ground, then `blast()` of 120 m
  and 7000 at its landing, the distance / 400 s later. Stock `DM_Impact.mis` holds a StaticShape
  `MissionGroup/Meteorite` [S].
- What falls is the game's own burning pod. The map's shape is put at the landing point when it lands, and is not drawn
  before [E, 1.004; not run].
- The shape made by script: [C]. The mission change: [S].

</details>

### The penalty for hitting team-mates

The library can punish a player who keeps shooting at their own team. It is off by default. This line in your map
turns it on, for team play only:

```
$enableTeamHittingPenalty = true;
```

- **Each hit on a team-mate adds 7 offence points,** at most once in 1.5 s. A point goes away every 1.5 s.
- **At 10 points the player's vehicle is shut down,** and the player is told.
- **A map with its own `vehicle::onAttacked()` loses the penalty,** unless it copies the library's code into it.
- **`$teamHittingPenalty` is not the switch.** The library's comment names it, but the library never reads it.

<details>
<summary>Evidence and details</summary>

- The numbers are variables: `$teamHitPenalty` (7), `$probeFrequency` (1.5 s), `$allowableOffenses` (10). The points fall
  by 1 every `$probeFrequency` (`countdownOffenses()`) [S].
- At the limit the library calls the engine's `violate(%attacker)`. Its comment: the Herc shut down, reactor, shields
  and ammo drained, probation for a time [S].
- The comment, and the library's line `$teamHittingPenalty = False;`, name the other switch. The community's
  `BoPstdlib.cs` reads it for its own maps. On the stock chain the maps that set it (`Tower_of_Doom.cs`,
  `SS_MADNESS.cs`) get no penalty [S, C].
- The penalty sits in `vehicle::onAttacked` in `multiplayerStdLib.cs` [S].

</details>

### Sounds and alarms

A sound set is one call, and it plays the background sounds of a place.

| Sets that play | Sets that play nothing |
|---|---|
| `desertSounds()`, `iceSounds()`, `marsSounds()`, `venusSounds()` | `mercurySounds()`, `moonSounds()`, `europaSounds()` |
| `avalancheSounds()`, `earthquakeSounds()`, `meteorSounds()`, `stormSounds()`, `windSounds()` | `plutoSounds()`, `temperateSounds()`, `titanSounds()` |

`alarmSoundsOn(%object, %sound)` starts a looping alarm at an object, and `alarmSoundsOff(%object)` stops it. **Give both
the object's id, not its path.** With a path the alarm should not stop (not run). The id comes from `getObjectId()`, as in
stock `HA2.cs`: `getObjectId( "MissionGroup/impBase/hq" )`.

<details>
<summary>Evidence and details</summary>

- Of the six sets that play nothing five are empty, and Titan's one sound is commented out [S].
- A set of your own: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5.
- The alarm plays on the id's channel, and the stop flushes the channel it is handed. So with a path (`HB4.CS`) it
  should not stop the alarm [S, read; not run].

</details>

### Watching a distance: checkDistance()

`checkDistance(%obj1, %obj2, %distance, %callback, %time)` calls your function `%callback()` while two objects are within
`%distance` of each other.

- **It calls at every check, every 5 s, and never stops by itself.** A function that should act once must test a flag of
  its own (a variable that says "already done").
- **`%time` is not used.** The check comes every 5 s whatever you pass.
- **Calling it again with the same callback adds more calls.**
- **`checkBoundary(enter, …)` calls back the same way.**

To act once, for any player: `MPcheckBoundary()` in the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 2.

<details>
<summary>Evidence and details</summary>

- `checkDistance()` and `checkBoundary()` check every 5 s. The campaign missions' own `checkDistance()` does use `%time`
  [S].
- The calls at every check, the added calls and `checkBoundary()`: [R, 1.004 and 1.000].

</details>

### The score and capture the flag

The game-type library defines the functions that count the score and build the scoreboard. How a scoreboard column works
and the board's limits: [`BASICS.md`](BASICS.md), "Scoreboard". What each game type puts in the columns: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md),
section 9.

**A CTF map must call `initGlobalVars()`** in its own `onMissionStart()` or `onMissionLoad()`. Without it nothing scores
on the map that follows one won by flags (not run).

<details>
<summary>Evidence and details</summary>

- The scoreboard reads `$ScoreBoard::PlayerColumnHeaderN` and `$ScoreBoard::PlayerColumnFunctionN` [S].
- `winEvent()` leaves `$scoringFreeze` true. Only `initGlobalVars()` (`CTFstdLib.cs`) sets it back and clears the flag
  counts [S, read; not run]. All six stock CTF maps call it.

</details>

### Heal, ammo and Zen pads

A pad is a place that repairs a vehicle, fills its ammo, or does both (a Zen pad). **Give a trigger the script class
`ZenHeal`, `ZenAmmo` or `ZenAll`, and it is a pad.** The library does the rest.

Twelve more pads work with a power generator, a building that players can destroy:

1. Pick a colour: `Yellow`, `Blue`, `Red` or `Purple`. The colour is not a team's: any player can use any pad.
2. Give the trigger the script class `<Color>Heal`, `<Color>Ammo` or `<Color>Zen`, such as `YellowHeal`.
3. Give the generator, a structure, the same script class.

**When the generator is destroyed, it explodes** and damages every player's vehicle within 200 m. The pad's
rate then drops:

| Pad | Rate | With the generator destroyed | Wait between uses |
|---|---|---|---|
| `<Color>Heal` | 200 | divided by 2 | none |
| `<Color>Ammo` | 25 | divided by 5 | 40 s |
| `<Color>Zen` | 1000 heal, 40 ammo | divided by 2 and by 5 | 70 s |

Who is served during a wait: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 5, "The Zen, heal and ammo pads".

#### Limits of the pads

- **An object has one script class.** A generator that gets another class for your own functions is no longer linked to
  its pad.
- **Use one coloured class for one trigger in a level.** All triggers of a class share one rate.
- **If your script has its own `player::onRemove()`, keep the library's pad code in it.** The library uses that callback
  to clear the pad of a player who leaves.

<details>
<summary>Evidence and details</summary>

- The library's functions: `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj,
  %healRate, %ammoRate, %reset, %shutdown)`, `Zen::onLeave(%trigger, %obj)` [S].
- The coloured pads' handlers run from `YellowHeal::trigger::onEnter` to `PurpleZen::structure::onDestroyed`. The
  explosion is `bigExplosion()` [S].
- The rates are variables: `$<color>HealRate` (200) is divided by `$damagedHealDenominator` (2), `$<color>AmmoRate` (25)
  by `$damagedAmmoDenominator` (5), `$<color>ZenHealRate` (1000) and `$<color>ZenAmmoRate` (40) by the same two. The
  waits: `$padWaitTime` (40) for ammo pads, `$zenWaitTime` (70) for Zen pads. The heal pads pass 0 [S].
- Each colour's rate is one `$global`, shared by every trigger of that class. So one script class serves one trigger in
  a level [S].
- Of the twelve coloured pads only `YellowAmmo` has a `::trigger::onLeave`. `Zen::onLeave` never runs for the other
  eleven [S].
- The library's `player::onRemove(%this)` clears the leaving player's pad (`%vehicle.pad.special`), under the comment
  `// player::onRemove must be run for triggers to handle "special" correctly`, `// any script that overrides this
  function should specifically include this code` [S].
- Overrun's base generators, given class `target`, lost the stock rate cut: `OVStdLib.cs` 3.5's
  `target::structure::onDestroyed` divides no rate (Orogogus, tJY forum, 2000) [S, C].

</details>

<details>
<summary>Details: Dynamix's own set-up of a pad in the mission editor</summary>

From `STDLIBIN.DOC` [S]:

- The pad's shape comes from the stock levels. Heal: a red cross. Ammo: a bullseye. Zen: the Starsiege bitmap (picture).
- A trigger stands at the same place, 40 40 40, with collisions with projectiles off. Its contact rate is 1 (Zen), 0.25
  (Heal) or 2 (Ammo).
- The generators are named `<Color>ZenGenerator` and so on. Their short name is `IDMULT_ZEN_POWER`, `IDMULT_HEAL_POWER`
  or `IDMULT_AMMO_POWER`, and their sustainable damage 25,000.

</details>

### 7.1 Campaign and cinematic idioms

These are the usual ways of the stock campaign missions: nav markers, order menus, camera scenes, rewards, and values
that go on to the next mission. A "mission" is one game on one map; a campaign is a row of missions for one player.
The nav markers and the cameras are used in multiplayer too.

#### Nav markers

A nav marker is a point that players see on their screen and can steer to. **Set the state of every marker at the start
of the mission,** as the stock missions do.

| Call | Effect |
|---|---|
| `setNavMarker(marker, true)` or `false` | switches a marker on or off |
| `setNavMarker(marker, true, -1)` | also selects it as the player's current nav point, as the N key does |
| `getNavMarkerStatus(marker)` | reads whether it is on |
| `enableNavMarker(%marker)`, `disableNavMarker(%marker)`, `selectNavMarker(%marker)` | switch on, switch off and select, as functions of the mission library |

**The screen shows a label only for the selected marker.** A marker that the `.mis` has on reads `true`, yet shows no
label until a script or the N key selects it. In multiplayer `setNavMarker(marker, true, %vehicle)` does not select it.

<details>
<summary>Evidence and details</summary>

- `selectNavMarker(%marker)` is `setNavMarker(%marker, True, -1);` in the library [S].
- The label only for the selected marker: [R, 1.003r; multiplayer: retail 1.000 server, 1.003r client]. The form with
  `%vehicle`: [R, same].
- Where stock missions set the markers: `training_fns.cs`'s `disableAllNavPoints()` in `onSPClientInit()`; the
  `initNavPoints()` of `HB3.cs` (`setNavMarker($navBravo, false);` and the rest) and `CC1.cs`; `ca3.cs`'s
  `initPlayer()`. `CB1.cs` calls `enableNavMarker()` then `selectNavMarker()` [S].

</details>

#### Order menu entries

`addGeneralOrder(label, "code();")` adds a line to the player's command menu. The code runs when the player picks the
line. `removeGeneralOrder(label)` takes the line away. The label is a tag with `*` in front, such as `*IDSTR_ORDER_…`.

`addSquadOrder(label, "code();")` does the same for orders to squad mates. The handler, your function that the line
calls, then gives the order:

```
orderSquadMate($Order::Recipient, Attack, $Order::Target);
```

`forceCommandPopup()` opens the menu.

<details>
<summary>Evidence and details</summary>

- When a squad order runs, the engine has set `$Order::Recipient`, and the library reads `$Order::Target` [S].
- The labels: [S].

</details>

#### The player's squad and formations

The player's squad is the set (a named list of objects) `PlayerSquad`. It holds `PlayerSquad\Player` and
`PlayerSquad\squadmate1`…`3`. Scripts use the name in `order(PlayerSquad, Formation, delta)` and `Pick(PlayerSquad)`.
`squawkEnabled(mate, false)` mutes a squad mate's radio and `true` opens it. `squawkEnabled(false);` mutes all of them.

`newFormation(name, x,y,z, x,y,z, …)` makes a formation of your own, with one offset (x, y and z) for
each slot. To put a group in formation, the stock scripts make three calls:

1. `order(leader, MakeLeader, true);`
2. `order(leader, Speed, Low);`
3. `order(groupPath, Formation, name);` on the whole group.

`datFormation.cs` already defines `Att0`…`Att8`, `Delta`, `Pickup` and `SingleFile`. More about squads: section 8,
"A squad of AI".

#### Cinematics

A cinematic is a scene that the game shows with a moving camera (stock `cin_*.cs`). Beginners start with the guide
[`CINEMATICS.md`](CINEMATICS.md), which has four outlines to copy. All the rules: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 2, "Cinematics".
A scene runs in this order:

1. `onMissionPreLoad()` calls `preLoadFile(...)`.
2. `onCinematicStart()` sets the scene: `setWidescreen(true)`, `setStarsVisibility`, `setSkyMaterialListTag`.
3. `focusCamera(splineCamera, path1);` starts a camera path, a line of points that the camera flies along.
4. At each point the game calls `path1::camera::waypointN(%this)`. There the script sets off fades, sounds, animations
   and the next `focusCamera`.

The main rules:

- **Points count from 1.** `waypoint1` runs as the path starts. The script uses the name of the path's
  rep, the object that stands for the path in the mission editor.
- **The path is a closed curve,** so change the camera before the last point.
- **Never put two points on one spot** (not run).
- **No point may look exactly south** (heading 180). Use 179.7.
- **`focusCamera()` and `setWidescreen()` act on the machine that calls them.** On a dedicated server the players see
  nothing of them.
- **Start a scene inside a mission from `onSPClientInit()` or an event,** not from `onCinematicStart()`, which runs again
  when the map view closes.

<details>
<summary>Evidence and details: times, fades and cuts</summary>

- From the twelve stock scenes, their `.mis` and Dynamix's recordings of them [S], unless a line says otherwise.
- **Seconds to a point:** each leg's length divided by the speed (m/s) of the point it starts at, and about 0.65 s once.
  The speed 0.000001 holds the camera still.
- Two points on one spot: [E, 1.004; not run]. Exactly south: [R, an improved build made from 1.004; E, 1.004].
- `focusCamera()` and `setWidescreen()` on the calling machine, so not on a dedicated server's players: [E, 1.004].
- 40 of the 52 changes of path are hidden by a fade, with the change 0.1 or 0.5 s after the fade has ended. 12 are hard
  cuts; `cin_HB3.cs` cuts six times in a row.
- `onCinematicStart()` running again when the map view closes: [R, 1.003r].
- The way back to the cockpit: `CA4.cs` and `ca0.cs`. `HE1.cs` changes the view before its fade has ended.

</details>

#### Cameras that need no path

`setFlybyCamera`, `setTowerCamera`, `setOrbitCamera`, `setDominantCamera`, `setCombatCamera` and `setPlayerCamera` change
the view in one call. Call them on the server only. They may take up to a third of a second to show. The forms and
default numbers: the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 10, "The cameras".

**In multiplayer,** `setFlybyCamera(%v, -15, 0, 15)` on a dedicated server moves a joined player's view to a camera
outside, close to `%v`, with no HUD (the instruments on the screen). `%v` may be the player's own vehicle or another one.
`setPlayerCamera()` puts the view back in the cockpit.

**With several players everybody's view moves,** so players wrote. No known form names one player. Not run: two players
joined, and driving during the fly-by.

<details>
<summary>Evidence and details</summary>

- Dave Scott of Dynamix described the six cameras in a mail posted in the Sierra forum on 12 January 2000. They are
  called on the server only, first bring the object they look at to every client, and so may take "up to about a third
  of a second to take effect on the client(s)" [S]. A client is the game on a player's machine.
- The fly-by on a dedicated server: [R, retail 1.000 server, 1.003r client, one client joined]. Another vehicle may be a
  held AI Herc, as Dolf Kooz's `assasination.cs` does. Neither call has a return value (the console prints `False`) [R,
  same].
- The M.I.B. RACE maps use it as their winner camera [C].
- That everybody's view moves: Deathrow [M.I.B.], January 2000; Dolf Kooz [C].

</details>

#### Films and recordings of a campaign

What the campaign shows between missions is a recording, a `.rec` file in the campaign's own folder. Three fields name
one:

| Field | Of which block | When it is shown |
|---|---|---|
| `cinematicRec` | `Campaign` | when a campaign starts |
| `endCinematicRec` | `MissionBriefInfo` | after the mission's debriefing, the report screen |
| `preDebriefRec` | `MissionBriefInfo` | before the debriefing, when all objectives are completed; not run |

<details>
<summary>Evidence and details</summary>

- `cinematicRec`: [S; R, 1.003r]. `endCinematicRec`: [S; E, retail 1.000]. `preDebriefRec`: [E, retail 1.000; not run].
  The last has one stock use, `HB3.cs` line 57: `preDebriefRec = "cinHB3.rec";` [S].
- Nine missions also name a film in `endCinematicSmk` (`ha6.cs`: `"cin_HB.smk"`). Those films are on Dynamix's test
  discs of November 1998 to January 1999 and not on the retail discs [S].

</details>

#### Campaign inventory: vehicles and weapons as rewards

A stock mission gives the player its rewards at the win: the mission's `win()` calls the library's
`updatePlanetInventory(key)`. The key is a bare word, the mission's name: `updatePlanetInventory(ha1);`.

**This does nothing for a mission of your own,** because the function only knows the stock missions. Make the calls
yourself in your mission:

| Call | Gives |
|---|---|
| `inventoryVehicleAdjust(planet, vehicleId, n)` | vehicles |
| `inventoryWeaponAdjust(-1, weaponId, n)` | weapons |
| `inventoryComponentAdjust(planet, componentId, n)` | components, the parts of a vehicle |

- **`-1` as the planet** means the player's own stash (their store of parts). **`-1` as the amount** means an endless
  supply.
- **Vehicles cannot go into the stash.** Name a planet for them (not run).
- **The calls work only with a saved game loaded.**
- **`inventoryList(planet, id);`** prints the component, weapon, vehicle and pilot entries of that number.

<details>
<summary>Evidence and details</summary>

- `updatePlanetInventory()` is one `if(%key == ...)` block per stock mission, so a key with no block of its own grants
  nothing [S].
- In the `...Set` forms of the planets' start-up files -1 as the id means all. Vehicles and pilots need a planet's name:
  they cannot go into the stash [S, Dynamix's comments; not run].
- Post-Prometheus makes the `...Adjust()` calls in a `doInventory()` called at the win (`ab1.cs`) [C].
- `inventoryList()`: [R, a 1.004-based improved build, not stock]. `-1` is again the stash. With no saved game it prints
  `inventoryList: no save game loaded` [R, retail 1.000].

</details>

#### Values that go on to the next mission

**To keep a value for the rest of a campaign, name it `$mission::something`.** Such a value goes on to the next mission
and into the saved game. A plain `$global` goes on to the next mission but not into the save. Stock `cb3.cs` counts in
one:

```
$mission::suppliesDestroyed = 0;
```

and later, in `convoy::vehicle::onDestroyed()`:

```
$mission::suppliesDestroyed++;
```

- **A save made inside a mission holds the values from the start of that mission,** not what the mission has set since.
  Loading it starts that mission again. A save made before the debriefing holds the previous debriefing's values.
- **Do not keep values on the player ID.** The player ID stays the same in the next mission (2049), but a dot-operator
  variable on it (`$playerNum.x`) is empty there.

<details>
<summary>Evidence and details</summary>

- What goes on and what is saved: [E, retail 1.000; R, retail 1.000 and 1.003r]. Stock `cb3.cs`: [S].
- **How:** at the debrief's accept the engine keeps every `$mission::*` variable. When the single-player main screen
  comes up, just before the next mission's script runs, it runs `deleteVariables("$mission::*");` and sets the kept
  ones again [E, retail 1.000].
- So a value set up to the debrief reaches the next mission and the save, also with `scrambleNextMission` set and in a
  mission that names itself as next [R, retail 1.000]. No console command reaches the kept list [E].
- Saves inside a mission and before the debrief: [R, 1.003r; E]. The console command `gameSave("name")` makes such a
  save. No script of the collection behind this document calls it. The name has no folder in it [E, 1.004].
- The player ID and its variables: [R, retail 1.000].

</details>

#### Which mission comes next

The next mission is the field `nextMission` of the live `MissionBriefInfo` block, the block at the top of a campaign
mission's script. **A mission can change it while it runs.** With a block named `missionData`:

```
missionData.nextMission = "gcc";
```

- The game reads the field when the player accepts the debriefing.
- A block that names its own mission as next loads it again.
- **The `Campaign` block has no `nextMission`.** Writing `campaignInfo.nextMission` prints an error and changes nothing.
  The console command `loadSinglePlayMission` does nothing (read on retail 1.000).
- A field of the block may take a `$global` that the previous mission set (`title = $my_gcTitle;`).
- `missionObjective1.shortTxt` written in `onSPClientInit()` shows in the debriefing.

<details>
<summary>Evidence and details</summary>

- The changed field sent the campaign to gcc, not to the block's own value [E, retail 1.000; R, retail 1.000]. A mission
  that names itself: [R, retail 1.000].
- At the accept the engine copies `nextMission` into the campaign's `curMission`, with `scrambleNextMission`,
  `endCinematicRec`/`endCinematicSmk` and `dateOnMissionEnd` beside it. The main screen then prints
  `loading mission: <name>` and runs `exec($temp);` with that name [E, retail 1.000]. `scrambleNextMission` set sends the
  Omniweb screen's continue to the scramble screen instead of the main one [E].
- The fields of the `Campaign` block: `name`, `usePlanetInv`, `scanX`, `encyclopedia`, `curMission`, `curDate`,
  `techLevel`, `playerTeam`, `playerRace`, `cinematicRec`, `cinematicSmk`, `campaignEndSmk` [E, retail 1.000].
- The error text is `object: "campaignInfo" does not have a field: "nextMission"` [R, retail 1.000]. Stock `stdlib.cs`'s
  `loadSinglePlayMission()` (`campaignInfo.nextMission = %mission;`) so writes a field the engine never reads. The
  console command `loadSinglePlayMission` is registered but does nothing on retail 1.000 (returns `"true"`) [E, retail
  1.000].
- The fields from `$globals` and the objective's text: [R, retail 1.000].

</details>

#### A campaign of your own

1. Make a folder `campaign\<name>\` with a file `campaign.cs` in it.
2. Define exactly one `Campaign` object in that file, or the game prints an error.
3. Look for the campaign in NEW GAME's CAMPAIGN list. **It is listed by its folder's name** (`MyGC`), not by the block's
   `name = "My GC"`.
4. Open BRIEFING first: START is greyed until then.

The game reads the news and encyclopedia texts from `.ddb` files, which `scanX.cs` and `encyclopedia.cs` write when they
are run. The rules for them: the skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 1.

<details>
<summary>Evidence and details</summary>

- Starting a campaign execs `campaign\<name>\campaign.cs` (training: `training\campaign.cs`). With none or several
  `Campaign` objects the game prints "multiple Campaign defin..." or "missing Campaign defini..." [E, retail 1.000].
- The folder's name in the list, and START greyed: [R, retail 1.000].
- The console command `CampaignLoad(campaign, playerName)` takes the campaign's folder name (`"Human"`). Given a path it
  loads nothing and prints nothing [R, a 1.004-based improved build, not stock].
- The files that the block's fields `scanX` and `encyclopedia` name are the `.ddb` files; the game reads only the `.ddb`
  [E, 1.004]. The rules in the skill: one write of each kind in a session, which dates show, one entry at or before the
  starting `curDate`, the old news after an empty `campaignEndSmk`.
- The clock (`getSimTime()`) runs on from one mission of a campaign to the next [R, retail 1.000].

</details>

#### A character who speaks

Stock missions write a small helper, `actorTalks(%id, %tag, %wav)`. It is one line:

```
say(0, %id, *(%tag), %wav);
```

They call `killChannel(%id)` when that character dies.

## 8. Patterns

This section holds ready ways to do common things: AI that come back, messages at a gate, timers, squads. Most of
them come from stock or community scripts. Start from the pattern nearest to your idea and change one thing at a time.
Longer versions of many are in the skill `starsiege-cs-scripting`; its file is named at the pattern.

### Respawning AI

An AI that is destroyed can come back: copy it when it dies, and place the copy. Two rules make this work:

- **Order a guard that stands in the `.mis` in `onMissionStart()` itself, with no `schedule()`.** If your map makes its
  AI by script, make them there too, and order them a second later (section 5).
- **Keep the library's own lines in `vehicle::onDestroyed()`.** Copy the function from `DMstdLib.cs`, then add your
  lines at the end, as here. The copy keeps the death messages.

This example is for a deathmatch (DM) or team deathmatch (TDM) map:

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

- `cloneVehicle()` needs the game's `Temp` folder (section 5).
- **The copy survives every mission change** unless it is in `MissionGroup` or deleted (section 11). The line with
  `addToSet()` takes care of that.
- **How long the wreck lies there is your choice.** Here it is 5 s.
- **The stock respawn gives the copy no pilot ID,** the number of a pilot (section 6). Whether a clone keeps the pilot of
  the original is not known. If you want a certain pilot, set one after cloning. Rock takes the number from a list of his
  own:

```
setPilotID(%clone, $RocksClone[%level]);
```

<details>
<summary>Evidence and details</summary>

- The first order with no `schedule()`: stock `WAR_Martian_Standoff.cs` (`order( $yellowHerc1, guard,
  $yellowHerc1Path );`) [S] and many community scripts [C]. Community maps that make AI at their start make them in
  `onMissionStart()`; none of the map files collected for this document does it in `onMissionLoad()` [C]. For a vehicle or
  nav marker made in the same tick (one step of the game's clock): section 5, "`newObject()`: what to do with a new
  vehicle".
- `DMstdLib.cs`'s handler is the last definition on the chain of a DM or TDM map, so it is the one copied.
- The wreck's delay: 5 s in most community scripts, 1 s in Rock's `RocksTurkeys.cs` (`RocksTurkeyDown()`),
  `$respawnDealNoHq + 10` s in stock `WAR_Martian_Standoff.cs` (`trevorsCloneVehicle()`) [S, C].
- The clone surviving: [R, 1.003r and 1.000].
- `WAR_Martian_Standoff.cs` calls no `setPilotId()` [S]. The line that sets a pilot is from Rock's `RocksKlones.cs` [C].

</details>

### Trigger with a per-player message

This function runs when a vehicle drives into a trigger. It warns the blue team of an enemy, and greets a team-mate. The
trigger's script class in the mission editor is `gateWarn`:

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

`return;` leaves the function at once, so an AI vehicle gets no message.

### Per-player state and a self-rescheduling timer

Two things in one example: a number kept for each player, and a countdown that calls itself once a second. The number is
a dot-operator variable on the player ID (`%player.visits`).

This is for a DM or TDM map. A CTF map copies `player::onAdd()` from `CTFstdLib.cs` instead, which says only
`*IDMULT_CTF_WELCOME`.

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

Call `startCountdown()` with the number of seconds to start it.

#### When the timer stops

- **This timer stops itself** at `$countdown <= 0`. Give every timer such an end.
- **A mission change stops it on a dedicated server only.** On a hosted game, one that a player started from the menu,
  the scheduled text runs on in the next mission.
- A timer that must stop at the mission's end can test a flag, a `$global` that `onMissionEnd()` clears. This is a
  proposal: no stock script does it.

<details>
<summary>Evidence and details</summary>

- `DMstdLib.cs` defines the last `player::onAdd` on the chain of a DM or TDM map [S].
- Stock `stdlib.cs`'s `loadMission()` calls `flushConsoleScheduler()` when `$CmdLineServer` is set, so on a dedicated
  server only [S; R, retail 1.000]. More: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3.

</details>

### An AI wingman for each player

A wingman is an AI that guards one player and obeys that player's keys. The script makes it when the player's vehicle
arrives:

1. `vehicle::onAdd()` runs for the vehicle. The script goes on only for a player's vehicle.
2. It schedules the rest: `cloneVehicle` of the vehicle, `setPilotId`, `redrop`, `setHercOwner(%herc, %vehicleId)`.
3. It orders `order(%herc, guard, %vehicleId)`.
4. It links the two with dot-operator variables: `%vehicleId.wingman` and `%herc.leader`.
5. The player binds keys that call functions on the server. A server function's name starts with `remote`.

A key bind on the player's machine, which calls `remoteAttackOrder(%playerId)` on the server:

```
bindCommand(keyboard0, break, control, "a", TO, "remoteEval(2048, AttackOrder);", None);
```

The whole script: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 11.

<details>
<summary>Evidence and details</summary>

- From Orogogus, tJY forum "Notes on AI profiles", 2000 [C].
- The server functions: `remoteAttackOrder(%playerId)` (`order(%wingman, Attack, getCurrentTargetID(%vehicle))`),
  `remoteGuardOrder`, and toggles of `HoldFire`, `HoldPosition` and `cloak`.
- The pilot answers with the text in its block's `CR1` field (section 6).

</details>

### A new target for every AI whose target was destroyed

When its target is gone, an AI goes back to its standing order (a `Guard`). With no such order it waits. **So the script
gives the next `Attack` itself, from `vehicle::onMessage()`.**

1. Return if the message is for a player's vehicle: `playerManager::vehicleIdToPlayerNum(%this) != 0`.
2. Test that `%message` is `"TargetDestroyed"`.
3. Pick a new target and order it: `%target = pickPlayer (); order (%this, attack, %target);`.

- **`pickPlayer()` is not a stock function.** It is Dolf Kooz's; your script needs a copy of it. It returns 0 when it
  finds no living player.
- **`order(x, attack, 0)` does not stop an AI** (section 6, "`order()`: notes on single keywords").
- What to order when no player is alive depends on your game mode.

Both functions whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 12.

<details>
<summary>Evidence and details</summary>

- What an AI does with its target gone: [`starsiege-ai-pilots`](AI_PILOTS.md), section 4 [S, C].
- Dolf Kooz's MP Campaigns maps (`Boot Camp.cs` and 59 more) do steps 1 and 3. They do not test `%message` [C].
  Orogogus's `Overrun.cs`, `OVStdLib.cs` and stock `CC3.cs` test `"TargetDestroyed"` [S, C].
- `pickPlayer()` tries up to 100 random player numbers for a vehicle that is not `""` and not `isGroupDestroyed()` [C].
- Some scripts give `order(x, attack, 0)` on purpose: Gen. Raven's C&D turret groups, Dynamix's Nov 1998 beta `HA4.cs`
  [C].

</details>

### A vehicle that does not die

No command makes a vehicle invincible. **The scripts heal it at every hit instead, in `vehicle::onAttacked()`,** which
runs for each hit, energy weapons' too. The heal comes before the hit's damage, so the vehicle lives on. Stock `HE3.cs`
keeps one vehicle alive like this, inside its handler:

```
if( %this == getObjectId( $caanon ) )
{
   // Caanon is indestructible in this mission
   healObject( getObjectId( $caanon ), 5000 );
}
```

- **A few kinds of damage do not call `vehicle::onAttacked()`,** and the heal does not cover them (section 4,
  "`vehicle::onAttacked()`").
- **Your handler replaces the library's team-hitting penalty,** unless you copy the last definition on the chain.
- **Protection for some seconds after a spawn:** `vehicle::onadd()` sets `%player.invincible = true;` and schedules its
  reset. `vehicle::onattacked()` does `healObject(%attacked,99999);` while it is set.

The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 13.

<details>
<summary>Evidence and details</summary>

- No command of the command list makes a vehicle invincible. The mission editor's "Indestructible:" box is a static
  shape's (`IDITG_SSP_INDESTRUCTIBLE`) [S, C].
- The kinds of damage that do not call it: [E, 1.004].
- **The order within a hit:** the handler reads the vehicle as before the hit. The destroying hit calls it first, then
  `vehicle::onDestroyed()`, in one tick. So a vehicle healed at every hit lives on [R, retail 1.000 dedicated server,
  1.003r client].
- The code from `HE3.cs`, comment included: [S].
- Gen. Raven [M.I.B.]'s C&D maps give 10 s of spawn protection this way: "Total invincibility instead of 4 heals per
  second" (`C&D Revision.txt`). The `RACE_` maps heal every hit before the start [C].
- D.I Juice's duel script (`DUELS_2.cs`) does it the other way. A player who hits anyone but the one they paired with by
  scanning is destroyed (`healObject(%attacker,-50000);`) [C].

</details>

### Acting at a path's end

**An AI with a `Guard` order on a group of path markers drives round for ever:** after the last marker it goes back to
the first. **No event marks the end of the path.** `vehicle::onArrived(%who, %where)` runs at each marker, so the script
tests for the last one. Inside that function, stock `HA3.cs` writes:

```
if( %who == getObjectId( $olympian ) && %where == getObjectId( "MissionGroup/olympianPath/endMmarker" ) )
{
   order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" );
   order( $olympian, HoldPosition, True );
}
```

- **Test the vehicle too, as here.** A `vehicle::` callback runs for every vehicle, a player's too.
- **The other way:** order one marker at a time, and give the next at each arrival.

The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 14.

<details>
<summary>Evidence and details</summary>

- The loop: the M.I.B. tutorial, chapter 8 [C]. The code from `HA3.cs`: [S].
- The same test in `CB4.cs` (`escapeMarker`) [S] and in the community's `DefendSaThauri.cs` (`$guardlast`, then a
  `Guard` on that marker alone), `rescue.cs`, `santagoad.cs`, `ab4.cs` [C].
- One marker at a time: stock `CC3.cs`, the community's `cin_gl0.cs` [S, C].
- Stock `HA5.cs` tests the player's own vehicle in the handler (`%who == $playerId`) [S].

</details>

### A place behind or ahead of the player

A script can place something 1000 m behind the player, or ahead of them. Seven stock missions do it with a function of
their own, `calcAndDrop()`. It reads the player's heading with `getPosition($playerId, r)`. By the quarter that the
heading lies in, it goes a fixed way along x or y, with a random offset to the side.

- **It needs the script's own `$PI`.** Stock `HC2.cs` never sets it.
- **Do not copy `dropNearPlayer()` for this.** It looks alike but reads the heading of the vehicle that it places, so the
  side has nothing to do with where the player looks. That is a slip.

<details>
<summary>Evidence and details</summary>

- All read in the stock scripts [S, read].
- Behind the player: 1000 m in `CC2.cs` and `CA4.cs`. Ahead of the player: `CC1.cs` (3500 m), `HE1.cs` (500 m), `CE2.cs`
  and `HB4.CS` (7500 m).
- `dropNearPlayer()` is in `ca3.cs` and `cd3.cs`.

</details>

### A squad of AI

A squad is a group of AI with one leader. **Which order goes to whom:**

| Order | Give it to |
|---|---|
| `MakeLeader` | the leader |
| `Formation`, `HoldFire`, `Speed` | the group |
| every move or attack order | the leader alone |

Dynamix keeps a squad as a group in the `.mis`, with its leader in a dot-operator variable on the group. Stock `HC2.cs`:

```
order($patrol1.lead, MakeLeader, true);
order($patrol1.lead, Attack, pick(playerSquad) );
```

- **Write `MakeLeader` before `Formation`.** What the reverse order does is not run.
- **When the leader is destroyed, name a new one yourself,** as the stock missions do in `vehicle::onNewLeader(%this)`.
  Whether the engine names one is not known.
- **The members do not take the leader's target.** Each picks its own (not run).
- `setPilotId()` can be given the path of a group. Whether that reaches each member is not known.

The whole: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 15.

<details>
<summary>Evidence and details</summary>

- The table: [S, C]. In `HC2.cs` the `Attack` line comes from `cybrid::vehicle::onAttacked()` [S].
- **A new leader:** `vehicle::onNewLeader(%this)` takes `getGroup(%this)`, keeps `%group.lead = %this;`, gives the
  formation again and orders the new leader (`HC2.cs`, `CC1.cs`, `HB3.cs`). It returns while `$missionStart` is not set.
  `CC3.cs` instead picks the next leader in `vehicle::onDestroyed()` ("// designate a new leader if the original one is
  destroyed") [S].
- **The community writes the same:** Com. Sentinal's `Defend_Alexandria.cs`, Louie McCrady's `TDM_TO_YOUR_KNEES.cs`,
  Mercs Inc.'s `MI_SandD_StdLib.cs`. The last makes squads by script: a `SimGroup` in `MissionCleanup`, the first Herc
  made leader, `formation, delta` on the group's id; a player's drones also in slots, `%player.MIDrone[%j]` [C].
- **A group path given to `setPilotId()`:** `TDM_TO_YOUR_KNEES.cs` writes `setPilotId("MissionGroup",28);`
  ("// Make all pilots Reapers"), as do three other maps, none stock [C].
- **Orders by who targets whom:** stock (`training4.cs` `BadAssHerc1::vehicle::onTargeted`) and Rock (`RocksTurkeys.cs`,
  `RocksTurkeyOnTargeted()`) re-order an AI from `vehicle::onTargeted` [S, C].
- **Why `MakeLeader` first:** the formation goes to the group's first vehicle, which hands out places only when it is the
  leader [E, 1.004]. Stock `HA3.cs` has the reverse order too [S]; what that does is not run.
- The members' own targets: [E, 1.004; not run].

</details>

### How server mods edited the stock libraries

A mod is a changed set of game files. **It ships its edited library as a loose copy, a file outside the volumes (the
game's `.vol` packages), and that copy replaces the stock one.** Two ways are usual:

- **Change one function or add one line** in the copy.
- **End the library with an `exec` of your own file.** Your definitions then win, because they load last. Rock's Server
  Admin Package adds only this line at the bottom of `DMstdLib.cs`:

```
exec("RocksStuff\\RocksDMlib.cs");
```

<details>
<summary>Evidence and details</summary>

- From edited copies of `DMstdLib.cs`, `CTFstdLib.cs` and `console.cs` compared with stock [C]. The mods that end the
  library with an `exec` are spoonherc, atrscoring, ssvote and Rock's.
- Mods start from `console.cs`: a launch switch on `$cargv1`, or a volume of their own mounted with
  `newObject(name, SimVolume, "file.vol")`. A volume named `Missions.vol` needs neither (section 2.0).
- Each form with its mods and code: the skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 5, "How server mods edited the stock libraries".
  How Rock's server restarted itself: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7.

</details>

### Counters that start again with each map

A `$global` keeps its value from one map to the next. **A library sets its own `$globals` back at its top level,** the
lines outside any function. These run at every load, since the map runs the library again: `DMstdLib.cs` has
`$killPoints = 3;` there.

- **Do not set them back in the library's own `onMissionLoad()` or `onMissionStart()`.** A map that defines one of these
  replaces the library's.
- **A count kept on the player ID stays from map to map too.** A map script sets it back in its own `onMissionLoad()`
  (section 1.3). A library does it at its top level, with a loop over the joined players (not run). The code: the
  skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 5.

<details>
<summary>Evidence and details</summary>

- `DMstdLib.cs`: [S]. The loop over the players: Orogogus's `SSVote.cs` [C, read; not run].

</details>

### More patterns in the skill

These stand whole only in the skill `starsiege-cs-scripting`. Most of them are not run.

| To build | Where |
|---|---|
| a door, a lift, a rise, a jump pad, a shot that follows, a ball, an object a player carries | [`moving-things.md`](../skills/starsiege-cs-scripting/references/moving-things.md) |
| a door for several vehicles: its trigger counts those inside (stock `DM_Impact.cs`) | [`moving-things.md`](../skills/starsiege-cs-scripting/references/moving-things.md) 2 |
| a class handler that also runs the general one | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 5 |
| saying why a vehicle died: mark it before the script kills it | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 5 |
| AI kept up from `vehicle::onDestroyed()`, with no timer | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 4 |
| a best list that survives a restart | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 6 |
| an AI ordered by scanning it; a repair by scanning | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 11, 13 |
| a control panel inside the map | [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 17 |
| a model of your own: its volume opened in `onMissionLoad()`, the model made in `onMissionStart()` | [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9 |

<details>
<summary>Evidence and details</summary>

- The patterns in the table are the community's [C; most not run], but for the door of stock `DM_Impact.cs`.

</details>

### 8.1 Menus and files: the resource index

You made a new map or script, and the game says it is not there. The reason is the resource index: the game's list of
the files that it can read. **A file that is not in the index cannot be read,** even when it lies in the right folder.

**After you add or change a map file:**

1. Back out to the main menu.
2. Press Multiplayer again. This rebuilds the index, as a new start of the game does. Typing `appendSearchPath();` in
   the console, the game's text window, does the same.
3. Go to Create Game and pick the map.

**Entering a mission whose file is not in the index can freeze the game.** The console then shows
`exec: invalid script file <name>.`, and for the mission's `.mis` `loadObject: Error reading file`.

<details>
<summary>Evidence and details</summary>

- That only a file in the index can be read, and when it is rebuilt (at start-up, when the main menu's Multiplayer button
  is pressed, or by `appendSearchPath();`): [E, 1.004]. `exec` asks the index, with no fallback to the disk [E].
- The two messages, the freeze in the empty world, and the way out through the main menu: [R, 1.004].
- The **Create Game** screen (Multiplayer → Create Game) lists the `Multiplayer` folder each time it is entered. So a new
  map appears in its Mission list after backing out of Create Game and entering it again; the game reads it only once
  the index has it [R, 1.004].
- `appendSearchPath()` re-applies `$consoleWorld::appendedSearchPath`. Setting `$consoleWorld::defaultSearchPath`
  rebuilds the index too [E]. The mission editor calls `appendSearchPath()` after writing new files for the same reason.

</details>

#### Files that arrive while the game runs

- **A file that your script writes** is not in the index either. `isFile` says `True`, yet `exec` does not find it. Call
  `appendSearchPath()` first.
- **Retail 1.000 has no `appendSearchPath()`.** The file stays unfound there. Ship the file with the map instead
  (section 8.2).
- **A file copied into the folder of a running dedicated server** is not found either. The server has no main menu: type
  `appendSearchPath();` first, or restart it. This way out is not run on a dedicated server.
- **Statements typed into the server's console one line at a time work.** A `$global` set on one line is read on the
  next.
- **`isFile(name)` returns `True` or `False` and does not search.** Give the path from the game folder, with `\\` or `/`.
  The letter case does not matter. `isFile("Olympian.fvh")` is `False` for a file that is only in `Vehicles\`.

<details>
<summary>Evidence and details</summary>

- After `fileWrite` made a file, `isFile` was `True` yet `exec` printed `exec: invalid script file`. After
  `appendSearchPath()` it loaded on 1.003r [R, 1.003r]. On retail 1.000 `appendSearchPath()` returns `False` and the file
  stays unfound [R, 1.000]: the command came with the 1.003 patch [E].
- The dedicated server: a file copied into the game folder after start-up printed
  `exec: invalid script file roofdrop.cs.` [R, a 1.004-based improved build, not stock; dedicated server]. Typed lines
  (`$v = ...;`, then `setPosition($v, x, y, z);`) work [R, the same build].
- `isFile()`: [R, 1.003r and 1.000]. `loadObject()` finds `Olympian.fvh` by that bare name.

</details>

#### A campaign mission on a dedicated server

The stock search path, the list of folders that the game looks in, has no campaign folder. Do this first
(run only on an improved build made from 1.004, not on the stock game):

1. Set `$consoleWorld::appendedSearchPath` to the folder, written from the game folder: `"campaign\\Human"`.
2. Call `appendSearchPath();`.

<details>
<summary>Evidence and details</summary>

- The stock search path is in `repath.cs` [S]. The two steps: [R, a 1.004-based improved build, not stock].
- The value's form follows Starsiege Nova's scripts [C].

</details>

#### What the Create Game screen does with your map

**Picking a map in the Mission list runs that map's `.cs` at once, before any server exists.** So the lines outside your
functions run there too.

- Before that, the screen clears all `$server::` variables of the previous choice.
- **To keep a team out in this screen, only `$server::disableTeam<Colour> = true;` works.** Picking a game type ticks all
  four team boxes again.
- Only this screen calls `setDefaultMissionOptions()`. On a dedicated server the `$server::` values of the server file
  count.
- Other globals and functions from a map picked before stay defined.

<details>
<summary>Evidence and details: the order of the calls</summary>

1. The game clears the previous choice with `deleteVariables("$server::*")` and empty `setDefaultMissionOptions` /
   `setDefaultMissionItems` [R, 1.004].
2. It sets `$server::AllowDeathmatch` and `$server::AllowTeamPlay` true [E, retail 1.000 and 1.004].
3. It runs the map's `.cs` [R, 1.004, from `console.log`].
4. It calls those two functions [R, 1.004].

Also [E, retail 1.000 and 1.004]: that only this screen calls `setDefaultMissionOptions()`, and the team boxes
(section 2.1, the team switches).

</details>

### 8.2 Files a script writes (`export`, `fileWrite`)

A script can save values in a file and read them back later, also after the server was restarted. `export()` writes
variables, and `fileWrite()` writes any text. `exec()` reads the file back.

1. **Make the file yourself, with starting values, and ship it with the map.** `exec()` finds a file that was there when
   the game started. It does not find one first made during the run (section 8.1).
2. Start the file anew with one `export()`. Its variable is only a placeholder.
3. Add one line for each value with `fileWrite()`.
4. Read the file with `exec()` and its bare name, for example each time the map loads.

An example, with a file `my_state.cs` in the folder `multiplayer\` that holds `$my_st = 1;`:

```
export("$my_stPlace", "multiplayer\\my_state.cs", overwrite);
fileWrite("multiplayer\\my_state.cs", append, "$my_st = " @ $my_st @ ";");
exec("my_state.cs");
```

- **Keep saved texts to plain letters.** `export` writes some characters, such as é, in a wrong form. `exec()` then
  stops there with a syntax error, and the values below are lost.
- **`export(pattern, file)` starts the file anew** unless its third argument is `true`. With `append` as the third
  argument the old lines are gone too.
- **Quotes:** `export()` puts them round the value for you. `fileWrite()` writes the text as you give it, so a text value
  needs its quotes written as `\"`.
- **The pattern** is one exact name, the start of a name with `*` behind it (`"$ConsoleWorld::*"`), or `"*"`, which means
  every variable that the game holds. A pattern that matches nothing writes nothing and still returns `True`.

<details>
<summary>Evidence and details</summary>

- `exec()` finds a shipped file also after an `export()` into it in the same run [R, 1.000]. Orogogus's Mercenaries, Inc.
  ships `MercsIncPlayerList.cs` so, and reads it back with `exec()` at each load of its lobby map [C].
- **The round trip** works in Mercenaries, Inc.'s form [R, retail 1.000]: `export("$my_stPlace",
  "multiplayer\\my_state.cs", overwrite);`, then one `fileWrite(file, append, "$my_st = " @ $my_st @ ";")` per value,
  the file shipped holding `$my_st = 1;`. `exec("my_state.cs")` then reads the new text in the same run, at the next
  mission and after a restart. The path written with `multiplayer\\` and the bare name given to `exec()` are one file,
  in `multiplayer\`. The lines end in CR LF.
- **Adding a value:** `export("$exactName", file, true)` adds the line with the value quoted for you (stock `stdlib.cs`'s
  second call is the form). `fileWrite(file, append, ...)` writes the text as given.
- **The third argument:** with none, `append`, `false` or `overwrite` only the new lines are left. `export` writes one
  assignment per line, with the value in quotes [R, 1.004 and 1.000].
- **The wrong characters:** `export` writes them as `\x` escapes, with their hex digits A to F wrong (`\xA9` comes out as
  `\xK9`, é as `\xO9`) [R, 1.004 and 1.000]. A call sign with an accent so cost the saved name and vehicle in
  `playerPrefs.cs` [R, 1.004, under Wine].
- **The pattern:** `export("$myEx1", file)` writes that one line, `$myEx1 = "plain";` [R, 1.004 and 1.000; `"*"`: retail
  1.000 client]. Nothing matched: [R, retail 1.000 client]. The commonest first argument in the scripts collected for
  this document is the exact name `"$MIplaceHolder"` (Mercenaries, Inc.) [C].
- **Without the `$`:** Starsiege Nova's `export("client::*", "playerPrefs.cs");` and
  `export("pref::*", "defaultPrefs.cs");`, and PlagueDog's `Export("RV_*","RVCSettings.cs");` [C].

</details>

### 8.3 Map files (`.mis`, `.ted.vol`, `.Sim.vol`)

**A new map is a `.mis` and a `.cs` of its own name. Never change or copy a `.ted.vol`.** The `.mis` points to the retail
`.ted.vol` that it was made from. (A downloaded map or mod may bring a `.ted.vol` of its own.)

The easiest new map: copy a retail `.mis` under a new name and write a new `.cs` of that name. It appears in the list as
a new map.

| File | What it holds |
|---|---|
| `.mis` | the objects: drop points, bases, triggers, pads. It points to the terrain |
| `.cs` | your script |
| `.ted.vol` | this map's own terrain, the ground and its heights, as `getTerrainHeight` reads them |
| the planet's `Terrain\*.Sim.vol` | what all missions on one planet share, such as textures and sky |

**A dedicated server needs all four files.** Without the planet's `.Sim.vol` the server starts, but it prints that
it could not make the terrain.

<details>
<summary>Evidence and details</summary>

- The copied `.mis` as a new map: [R, 1.004].
- A map's `.ted.vol` is generated from the planet's `.Sim.vol`, which the `.mis` also names.
- The missing `.Sim.vol`: the server prints `Failed to registerObject of type: SimVolume (terrainVol)` and
  `Failed to registerObject of type: SimTerrain (terrain)` after the map script [R, 1.003r, `Starsiege.exe -s`].

</details>

#### When a map file is wrong

- **A player whose `.ted.vol` differs from the server's, by even one byte, cannot join.** They see an ERROR box,
  `Could not verify Terrain: <map>.ted.dtf`, and are back in the menus. 1.004 has another text for it.
  The server's console does not say why.
- **A `.mis` can end the server while it loads.** This happened with shapes whose saved record held 0.0 as the duration
  of their animation, in two community maps on retail 1.000. It is not run on 1.004.
- **An object of the `.mis` is what its record says.** Edit a building's record to name another stock `.dis`, and that
  building stands there.

<details>
<summary>Evidence and details</summary>

- **The refused player:** the server logs `player::onAdd` then `player::onRemove`, no `onMissionStart`. Neither console
  carries the text, and a server that has the changed file loads it and says nothing [R, retail 1.000 server, 1.003r
  client]. 1.004's text: `The server has a different version of the map. ...` [E, 1.004].
- **The ended server** [R, 1.000 exe, 2021 volumes]: a `StaticShape` node whose saved record holds 0.0 in one float field
  ended retail 1.000 (0xC000008E, a division by zero). Nodes of the same shape with another value there (0.967, 1.0)
  loaded; set to 0.0, a loading node ended the server too.
- It was seen with `Drive_IN.DTS` and `fx_shock_lgT.DTS`. Other shapes with 0.0 there (trees, walls, debris) loaded; they
  had no animation switched on. The field is the duration of the shape's animation in seconds, by which the game divides
  [E, 1.004: the same code; not run on 1.004]. Not known: how the 0.0 got there.
- **The edited building:** a `StaticInterior` whose record names another stock `.dis` loads at its place and is drawn as
  that `.dis` [R, 1.000 server, 1.003r client]. Its team edited from 0 to 1 changed nothing a deathmatch player saw
  (radar included), and `getTeam` read `Neutral` both times [R, same; not run: team play, AI].

</details>

### 8.4 Attract mode and recordings

A recording is a `.rec` file: a game that was recorded and can be played again. Attract mode is what the game does when
nobody touches the main menu: it plays the `.rec` files of the `Recordings` folder by itself. You need this section only
to show your own recordings or to switch the waiting times.

| Setting on the player's machine | Meaning |
|---|---|
| `$pref::RecPlayTimeOut` | seconds from the main menu to the first recording |
| `$pref::NextRecordingTimeOut` | seconds on the SELECT RECORDING screen before the marked recording starts |
| `$playOldRecording` | true: recordings made by another version may play |

- **Set them in `autoexec.cs`,** in a line below its `exec("defaultPrefs.cs");`. For the last two this is not run: they
  worked from a file run at the end of `console.cs`.
- **If `$pref::RecPlayTimeOut` is not set,** do not count on attract mode: it had not started after 50 s. Whether the
  game has a default of its own is not known.
- With no `.rec` in the folder nothing plays.
- **A recording made on a 1.004 server plays on no stock version.**

<details>
<summary>Evidence and details: the settings</summary>

- Attract mode and `$pref::RecPlayTimeOut`: [R, 1.003r and retail 1.000 clients, each alone]. Not started after 50 s,
  and the empty folder: [R, 1.003r client].
- `$pref::NextRecordingTimeOut`, unset: about 15 s [R, 1.003r client].
- **Where they are set:** `autoexec.cs` is run by `datLoad.cs` (line 11), after `console.cs`'s own settings. No stock
  script sets either timeout or changes `$playOldRecording` later [S].
- `$pref::RecPlayTimeOut` set from `autoexec.cs` or from a file run at the end of `console.cs` worked [R, 1.003r and 1.000
  clients]. `$pref::NextRecordingTimeOut` and `$playOldRecording` set from a file run at the end of `console.cs` worked
  [R, 1.003r client; R, retail 1.000 client]. Not run: either of the two set from `autoexec.cs`.
- **`$playOldRecording`:** the four shipped recordings say `V 000.305r`; stock `console.cs` sets it true at every start
  without `-s` [S]. With it false a 1.000 client prints `obsolete recording (V 000.305r, current is V 001.000r)` and goes
  back to the menu, while a recording made on 1.000 (`V 001.000r`) plays [R, retail 1.000 client].
- A recording made on a 1.004 server: [C; E, 1.004] (the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 8).

</details>

#### In which order they play

The game plays the first recording of the SELECT RECORDING list. When that ends, it marks and plays the next one. After
the last, one still picture stays. The order of the list is not known for certain; it looks like name order.

#### A script beside a recording

**Before playing `test.rec`, the game runs the script `test.cs`,** if one lies beside it. That is the place for this
line, which skips from second 10 to second 20, with a fade out of 2 s and a fade in of 3 s:

```
ffEvent(10, 2, 20, 3);
```

Stock `ppStart();` shows the seconds. A recording with a `.cs` beside it is not run.

<details>
<summary>Evidence and details</summary>

- The order of play: when the first recording ends, the client goes to the SELECT RECORDING screen with the next one
  marked and plays it; after the last, the play view stays as one still picture [R, retail 1.000 client]. The name order
  leaves letter case aside.
- The script: "playing "test.rec" causes Starsiege to try to run the script "test.cs"" (Dave Scott of Dynamix, "Fun with
  the recorder", Starsiege Players site) [S]. `ffEvent` and `ppStart()`: [S].
- The console shows it as `exec($tempVar);`, and with no such file prints
  `exec: invalid script file recordings\<name>.cs` [R, retail 1.000 client].

</details>

### 8.5 Testing and checking

Check a script twice: with the checker before the game runs it, and in the game's console after.

#### Checking before a run

`cs_lint.py` reads a script and reports its mistakes without the game. Its manual is [`CS_LINT.md`](CS_LINT.md). It reports:

- syntax errors, unknown commands and wrong argument counts;
- bad `order` keywords, and callback names that the engine never calls;
- given the map's `.mis` file (`--mis` or `--mis-dir`): any complete `"MissionGroup/..."` path that is not in the
  mission.

`mis_tree.py file.mis` lists a mission's object paths, so you can write a script against the real names.

#### Testing in the game

1. Enable the console ([`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md), section 1), and pick the map on the Create Game screen.
2. Open the console with `~`.
3. Look for a line such as `Line: N - SYNTAX ERROR.` **Only the first error in a file is reported,** so fix it, reload,
   and look again until it is clean.
4. Read your own `echo()` and `dbecho()` lines there too.

**To keep the console in a file, set `$Console::logMode = 1;`.** The game then writes `console.log` in the game folder. It
adds to the old file at every start. Set at the top of a loose `console.cs`, it logs from the first script.

An AI test needs one player's drop-in for each mission (section 11).

<details>
<summary>Evidence and details</summary>

- Testing: [C]. The log file: [R, 1.004].
- `cs_lint.py` knows the argument range of 341 commands and checks the count for these. Every finding ends with its
  rule's name in brackets; `--rules` lists the rules, `--disable NAME` leaves one out.
- Stock `console.cs` sets `$Console::History = 150;`, `$Console::Prompt = "% ";` and
  `$Console::LastLineTimeout = 3000;` for a command-line server, and `$Console::LastLineTimeout = 0;` near the end of
  every start-up [S]. `$Console::LastLineTimeout` is the time the newest console line stays on the screen.

</details>

## 9. Checklist before delivering a script

Go through this list before you give a script to anyone. The checker `cs_lint.py` (section 8.5) finds many of these
mistakes for you. The numbers are fixed, because other documents name them.

### The thirteen points

1. **Every statement ends with `;`,** and so does a data block: it closes with `};`. A block closed with `}` alone is
   lost, with the rest of the file. A function's closing `}` takes **no** `;`. A lone `;` is a syntax error, and drops the
   rest of the file.
2. **Braces and parentheses balance.** No `/* */`; no `.5`; no `++%i`; `for` has all three parts.
3. **Callback names** use `::`, are spelt exactly as in section 4, and take the listed arguments.
4. **No function is named like an engine command** or starts with `ID`, unless you override on purpose.
5. **Every name that you call exists:** an engine command, a stock library function that the script `exec`s, or a
   function defined in the script.
6. **No `%local` inside `schedule()` text.** Every `%local` that is read was set in its function.
7. **Conditions use `==`,** not `=`.
8. **String comparisons match case exactly.** Team comparisons use `*IDSTR_TEAM_…`.
9. **Player IDs and vehicle IDs are converted before use.** AI vehicles (player ID 0) are handled.
10. **`order()` keywords are from section 6,** booleans are `true`/`false` (never `1`/`0`), speeds are
    `low|medium|high`. Do not test the value printed for `order()` or `setPilotId()`: there is none.
11. **A redefined callback is a copy** of the last definition on its chain. A comment above it says where it is from. Then
    come a blank line and your additions.
12. **Every vehicle that the script makes is handled from start to end:** the list below.
13. **Paths match the mission's object tree exactly,** with `\\` doubled inside quotes. Name objects by id or full path,
    not by a bare name, which reaches only an object still at the root. `getTeam` gets the id.

### Item 12 in full: what the script makes

For every vehicle made with `newObject`, `cloneVehicle` or `loadObject`:

- **Its class and id are valid.** A wrong one ends the server.
- **Its pilot id is allowed:** one of a default pilot (0, 16-24) or of a block of your own (28 or more), never 1-15
  (section 6).
- **It is placed above the ground,** or `reDrop`'d.
- **It is removed.** Either it is moved into `MissionGroup` (`addToSet`), or it is deleted when dead or in
  `onMissionEnd()`. Otherwise it survives every mission change.

And for the rest:

- **Shapes survive too** (`newObject` with StaticShape or StaticInterior). Put them in a group of the map's own: the
  skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 10.
- **A function that schedules itself again stops when the mission ends.** A dedicated server drops scheduled text at a
  mission change, a hosted game does not (section 8, "When the timer stops").

<details>
<summary>Evidence and details</summary>

- **Item 1:** every stock `Pilot` block, and all but one of the community's, closes with `};` [S, C]. A block closed with
  `}` alone is a syntax error on the line after it: the block itself and the rest of the file are lost, as `cs_lint.py`
  reports [R, 1.000].
- **Item 12:** vehicles that survive every mission change: [C; R, 1.003r and 1.000]. Shapes: [C].

</details>

### Mistakes found in the shipped game scripts

Dynamix made these mistakes too, so look for the same ones in yours:

- misspelt commands: `killChanel`, `dbehco`, `iSafe`;
- a misspelt order: `HoldPosision`;
- `Speed` values that do not exist: `meduim` and `slow`;
- `Formation` and `ShutDown` orders with no value;
- a handler name with a single colon: `…::vehicle:onAttacked`;
- one `=` in a condition: `if (x.status = …)`;
- a `%local` inside scheduled text;
- a commented-out `function` line that left its `{ … }` body behind, which cut off the rest of the file.

## 10. Engine command names (gameplay subset)

An engine command is one built into the game's program, so no library is needed for it. Use this list to see whether a name
exists. What each command does: section 5, and the skill's [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md).

- **A name that is in no list is unverified.** The lists are `cs_command_reference.csv` (all commands), the stock
  libraries and your own script. `cs_lint.py` checks this for you.
- **Four of these names are not in retail 1.000:** `convertSpaces`, `ignorePlayer`, `isEqualIP`, `unFocusCamera`.
  `cs_lint.py --exe 1000` checks a script against retail 1.000's list.
- **Four do nothing:** `nightVision`, `goto`, `playVoice` and `loadSinglePlayMission` (section 7.1). The first three print nothing.

<details>
<summary>Evidence and details</summary>

- These 244 names are registered by the 1.004 executable [E]. Editor, GUI, input, video and data-table commands are left
  out; the full 763 are in `cs_command_reference.csv`.
- The four that retail 1.000 lacks: [E].
- `nightVision`, `goto` and `playVoice` have no code behind them [E, 1.004] and print nothing [R, retail 1.000].

</details>

### The 244 names, by first letter

- **A:** `activateObject`, `addComponentToPlanetSalvage`, `addComponentToStashSalvage`, `addGeneralOrder`,
  `addSquadOrder`, `addToSet`, `addWeaponToPlanetSalvage`, `addWeaponToStashSalvage`, `allowComponent`,
  `allowVehicle`, `allowWeapon`
- **B:** `ban`
- **C:** `cameraLockFocus`, `cdAudioCycle`, `cdAudioFadeStop`, `cdAudioGetVolume`, `cdAudioNew`, `cdAudioStop`,
  `cdAudioStoponEndCurTrack`, `cloneVehicle`, `cls`, `combatCamera`, `componentIsInPlanetInventory`, `connect`,
  `convertSpaces`, `createServer`, `cycleCamera`
- **D:** `damage`, `damageArea`, `damageObject`, `dataRelease`, `dataRetrieve`, `dataStore`, `dbecho`,
  `deactivateObject`, `debug`, `deleteClient`, `deleteFunctions`, `deleteObject`, `deleteServer`, `deleteVariables`,
  `disconnect`, `dist`, `drop`, `dropPod`, `dumpDamage`
- **E:** `echo`, `eval`, `exec`, `export`, `exportFunctions`
- **F:** `fadeEvent`, `ffEvent`, `fileWrite`, `floor`, `flybyCamera`, `focus`, `focusCamera`, `focusClient`,
  `focusServer`, `forceCommandPopup`, `forceFrameRender`, `forceScope`, `forceToDebrief`, `fov`, `freeLookCamera`
- **G:** `getComponentCount`, `getComponentId`, `getConnectedClient`, `getConnection`, `getCurrentTargetID`,
  `getCurrentTime`, `getDate`, `getDeaths`, `getDistance`, `getFancyDeathMessage`, `getGroup`, `getGroupDistance`,
  `getHUDName`, `getKills`, `GetLeader`, `getMarkerName`, `getName`, `getNavMarkerStatus`, `getNextObject`,
  `getObjectId`, `getObjectName`, `getPathOf`, `getPing`, `getPlanet`, `getPosition`, `getShieldDirStr`,
  `getSimTime`, `getSquad`, `getTargetId`, `getTeam`, `getTeamAvgPing`, `getTeamBitsFromColor`,
  `getTeamColorFromBits`, `getTeamDeaths`, `getTeamKills`, `getTeamNameFromTeamId`, `getTerrainHeight`, `getTime`,
  `getVehicleHUDName`, `getVehicleName`, `getVehicleNavMarkerId`, `getVehicleNavMarkerLocation`,
  `getVehicleTechBase`, `getWeaponCount`, `getWeaponId`
- **H:** `healObject`
- **I:** `ignorePlayer`, `initializeServer`, `inventoryComponentAdjust`, `inventoryComponentSet`, `inventoryList`,
  `inventoryPilotSet`, `inventoryVehicleAdjust`, `inventoryVehicleSet`, `inventoryWeaponAdjust`,
  `inventoryWeaponSet`, `isCloaked`, `isEqualIP`, `isFile`, `isGroupDestroyed`, `isMember`, `isMultiplayer`,
  `isObject`, `isSafe`, `isShutdown`
- **J:** `joinServer`
- **K:** `killChannel`
- **L:** `loadExplosionTables`, `loadMissionSoundVolume`, `loadObject`, `loadSinglePlayMission`,
  `localNavIgnoreEverything`, `localNavIgnoreObject`
- **M:** `missionEndConditionMet`, `missionObjStatus`
- **N:** `nightVision`, `notifyMissionEnd`
- **O:** `objectsWithinRadius`, `orbitCamera`, `orbitPlayer`, `order`, `orderSquadMate`
- **P:** `Pick`, `PickStaticShape`, `PickVehicle`, `playAnimSequence`, `playDemo`, `PlayerDropNavMarker`,
  `playerFocusCamera`, `playerList`, `playerManager::getPlayer`, `playerManager::getPlayerCount`,
  `playerManager::getPlayerNum`, `playerManager::playerNumToVehicleId`, `playerManager::vehicleIdToPlayerNum`,
  `players`, `playSound`, `playVoice`, `preLoad`, `preLoadDTS`, `PreLoadExplosionTables`, `preLoadFile`,
  `preLoadMaterialList`, `purgeDebris`, `purgeResources`
- **Q:** `quit`
- **R:** `randomfloat`, `randomInt`, `record`, `redrop`, `reloadObject`, `remoteEval`, `removeGeneralOrder`,
  `removeSquadOrder`, `renameObject`, `resetGhostManager`, `resetLastHitBy`, `resetPlayerManager`, `resetSimTimer`
- **S:** `say`, `say3D`, `schedule`, `sensorMode`, `serverInitScoreBoard`, `serverResetScores`, `setAnimSequence`,
  `setChannel`, `setCombatCamera`, `setDominantCamera`, `setDropPodParams`, `setFlybyCamera`, `setGameInfo`,
  `setHercOwner`, `setHostile`, `setHudChatDisplayType`, `setHudLabel`, `setHudMapViewOffset`, `setHudTimer`,
  `setNavMarker`, `setObjectId`, `setOrbitCamera`, `setPilotId`, `setPlayerCamera`, `setPosition`,
  `setShapeVisibility`, `setSkyMaterialListTag`, `setStarsVisibility`, `setStaticShapeLongName`,
  `setStaticShapeShortName`, `setTeam`, `setTowerCamera`, `setTurretOwner`, `setVehicleRadarVisible`,
  `setVehicleSpecialIdentity`, `setWidescreen`, `smoothCameraPath`, `snow`, `sqrt`, `SquadVictoryYell`,
  `squawkChatEnabled`, `squawkEnabled`, `stopAnimSequence`, `stopPlayerVehicle`, `storeObject`, `strAlign`,
  `strcat`, `strlen`
- **T:** `tagGetString`, `targetPrimaryCamera`, `targetSecondaryCamera`, `towerCamera`, `trace`, `TRForceToDebrief`,
  `TRMissionObjStatus`
- **U:** `unfocus`, `unFocusCamera`
- **V:** `violate`
- **W:** `warpObject`


## 11. Servers and the mission lifecycle

How a server runs decides what your script may count on: when AI wake up, what is left from the last map, which files
the server needs. This section gives the rules that change how you write a script. The whole subject, with a short entry
for each finding, is in [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md).

### Rules for every map

- **AI start only when the first player drops in.** No script starts them. They then keep running until the next mission
  load, players or not.
- **Every vehicle a script makes survives every mission change unless the script removes it.** Move it into
  `MissionGroup`. That is the stock way, and it works on every version:

```
addToSet("MissionGroup", %v);
```

- **A `newObject` vehicle starts at 0,0,0, under the ground.** `reDrop` it or place it. After `setPosition()` or `warp()`
  its position reads `0,0,0` until a moment later; after `reDrop` it can be read at once.
- **Some commands work on one side only.** `setTeam`, `redrop` and `dropPod` work on the server, `drop` on the client, the
  game on a player's machine. The `side` column of `cs_command_reference.csv` lists them.

<details>
<summary>Evidence and details</summary>

- AI at the first drop-in: [R, 1.003r and 1.000].
- `addToSet()` as in stock WAR [S].
- **The other way to remove vehicles:** Hunter's loop deletes `MissionCleanup`'s members in `onMissionEnd`
  ([`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3). It catches only vehicles in `MissionCleanup`: 1.004 and the 2021 exe (1.003r)
  put every new vehicle there by themselves, retail 1.000 does not [R, 1.004, 1.003r and 1.000].
- The position reads `0,0,0` until a tick after `setPosition()` or `warp()` placed the vehicle, and at once after
  `reDrop` [R, 1.003r].

</details>

### The clock after a mission change

**On a dedicated server the clock starts again at 0 after a mission change, then jumps to the time that the server has
been up.** So a `schedule` made in `onMissionLoad()` that is shorter than that time runs at once. **Start long timers from
a player's join.**

`getSimTime()` has fractions of a second. `getCurrentTime()` gives whole seconds.

<details>
<summary>Evidence and details</summary>

- The jump comes at the first pass after the load [E; R, 1.003r and 1.000: `getSimTime()` runs up from 0 until it catches
  up].
- `getSimTime()` goes to 0.01 s in a scheduled call [R, 1.004 and 1.000].

</details>

### Cinematic shapes on a dedicated server

**A mission that uses cinematic shapes opens `cinematic.vol` itself,** in its own `.cs`:

```
newObject(cinematicsVol, SimVolume, "cinematic.vol");
```

A dedicated server never opens this volume by itself. The shapes probably load without the line, but that is not run.
Dynamix asks for the line: keep it.

<details>
<summary>Evidence and details</summary>

- Stock `sound.cs` opens `cinematic.vol` at start-up, but `console.cs` runs `sound.cs` only when the game is not a
  command-line server [S]. The line in the mission's `.cs`: [S, Dynamix's Mission Editor readme; C].
- **Why the shapes probably load anyway:** in every copy looked at `cinematic.vol` holds only sounds (`.wav`, 79 on the
  American disc). The copies were the American, German and French discs, the test discs from November 1998 on, and
  community installs. `cin_drop.dts`, `cin_cydrop.dts` and the other `cin_*.dts` are in `gameObjects.vol` [S], which
  `console.cs` opens at every start, a dedicated server's too.

</details>

### What a dedicated server needs

- **Files:** the `.mis`, the `.cs`, the `.ted.vol` and the planet's `.Sim.vol` (section 8.3).
- **A server that is not for the public lists** sets `$Server::HostPublicGame` and `$ServerHeartBeat` false (section 2.3).
  Why: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 7.
- **Its `$pref::` settings,** the packet rate (how often it sends data) among them, go in its server file (section 2.3,
  "What the config is read for").
- **Which team switches it reads,** and `$server::TeamDamage`: section 2.3.

## How we know

This document describes how the game behaves. It is a reconstruction, not the original source code. A tag in square
brackets says what a statement rests on. **The order of trust, strongest first:**

| Order | Tag | Where the fact comes from |
|---|---|---|
| 1 | no tag | a rule of the game, as an experienced scripter teaches it. It outranks everything below |
| 2 | [S] | the stock scripts, which Dynamix shipped with the game (retail 1.000 and the patches) |
| 3 | [C] | scripts and documents by the community, credited by handle |
| 4 | [R, 1.004] | seen in the running game, on that version |
| 5 | [E, 1.004] | read in the game's program file (the exe), on that version where it is named |

- **[E] is the weakest evidence.** It explains what the others show and never overrules them. A statement that rests on a
  reading of the exe alone has [E] and no other tag. Doubt it first when a working script or a run says otherwise.
- **A plain sentence outside a fold may rest on any of these.** Its tag stands in the fold beside it; where
  neither that fold nor the first fold of the section gives one, it is of the first kind.
- A tag on a sentence that opens a list or a table covers what is under it.
- "Not run" means that nobody has tried it in the game for this document. "Not known" means that no answer was found.
- Where a run or a later check corrected an earlier statement, only the corrected statement is given here.

### The versions

| Name in this document | What it is |
|---|---|
| 1.000, "retail 1.000" | the game as sold |
| 1.004 | the last retail version; it is what players run |
| 1.003r | the community's exe of 2021; it prints `V 001.003r` |
| 1.002, 1.003 | Dynamix's patches between 1.000 and 1.004 |
| an improved build made from 1.004 | a newer build of the game, not the stock game; what was seen only there says so |

**The versions mostly behave the same,** and later ones add commands. Where a run or a reading showed a difference, the
page names each version. Examples are the text of numbers (section 1.4) and `$server::TeamDamage` (section 2.3). The
skills state what 1.004 does. What only 1.000 does stays in this document, as the record of the run.

<details>
<summary>Details: how many scripts, and the files behind the retail 1.000 runs</summary>

- **[S]** is 293 files: the 276 of a stock 1.004 install, and the 17 loose files of the retail 1.000 disc that the 1.004
  patch rewrote.
- **[C]** is the M.I.B. tutorial, Console Stuff and about 3,400 scripts.
- **The runs written "retail 1.000"** used the 1.000 exe with the 2021 release's data volumes beside it. Its
  `gameobjects.vol` has 3273 members, where the 1999 one holds 1207. A result that needs a file only the 1999 volumes
  hold, or only the 2021 ones, says so.

</details>
