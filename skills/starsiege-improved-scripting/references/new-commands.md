# The commands Improved adds

**This file is the home of** the text, maths, asking and server admin commands that Starsiege Improved adds to 1.004, of
the stock commands that do more there, and of plugins: the form, the answer, the odd cases, how sure it is. **Not
here:** `Loadout::` and `Spawn::` (`spawning.md`), the `dbg` commands (`debugging.md`), `AIMAP` and `editAINet` (`ai.md`,
`ai-files.md`), the editor's commands (`map-making.md`), the test for both games and new callbacks (`SKILL.md`, sections
2 and 5), variables (`variables.md`, `player-settings.md`), commands that memstar has and Improved lacks
(`coming-from-memstar.md`).

Contents: 1 Rules for all of them · 2 Text · 3 Maths · 4 Asking and converting · 5 Server admin · 6 Stock commands that
do more · 7 Plugins and start switches · 8 Not known

## 1. Rules for all of them

- **On the stock game none of these exists.** The console prints `NAME: Unknown command.`, the call gives `False`, and
  the script goes on. Test first (`SKILL.md`, section 2).
- **Text, maths and asking commands work where the script runs:** on a server, or on a player's machine. The admin
  commands belong to the server.
- **How sure:** the 41 commands of sections 2 to 4 are "run", on a server without players, build 54. On a player's
  machine nobody has tried them.
- **A dagger †** marks a detail read in memstar's code. These commands follow memstar's names, argument order and
  answers, but were written anew, so on Improved the detail is likely and not stated.
- **A wrong number of arguments** prints `wrong argcount to NAME( ... );` for the text commands. The answer is then
  mostly the empty text †; `-1` for `String::findSubStr` and `getWord` †, `0` for `String::explode` †, true for
  `String::empty`, false for `sprintf`.
- **A text answer has room for 16,384 letters.** A longer one is cut or left as it was, depending on the command, with
  no error line.
- **A number with a fraction** comes back with at most six digits after the point.
- **`true` and `false` come in different letters** (`true`, `False`). Test with `if (...)` or `if (!...)`.

**A stand-in for the stock game.** Define the command only where it is missing; the rest of the script then calls one
name. The form is a proposal, not run as a whole:

```
if (!isFunction("String::left"))
{
   function String::left(%s, %n)
   {
      if (strlen(%s) <= %n)
         return %s;                 // strAlign alone would add spaces
      return strAlign(%n, left, %s);
   }
}
```

**Your own function with the same name wins.** The built-in commands are made just before `console.cs` runs. A script
that later defines `round()` replaces the command for every script, in later maps too. This is a run for the engine's
own commands and expected for these.

- **Do not delete your function to get the command back.** On stock, `deleteFunctions("getKills")` took the engine's
  command away as well, until the program was started again (run). So `deleteFunctions("String::*")` would take these.
- **What a map change deletes touches none of them** (the `vehicle::`, `structure::`, `turret::` and `trigger::`
  functions).

## 2. Text

Positions are counted from 0. The most useful ones, in a script for Improved only:

```
function my_textDemo()
{
   %line = "red,blue,,gold";
   %n = String::explode(%line, ",", "my_part");       // 4 pieces: $my_part[0] to $my_part[3]
   for (%i = 0; %i < %n; %i++)
      echo("piece " @ %i @ ": [" @ $my_part[%i] @ "]");

   if (String::findSubStr("Gen. Raven", "raven") != -1)    // 5: capitals do not matter; -1 is "not found"
      echo("found");

   echo(getWord("go to alpha", 2));                   // alpha: words are counted from 0
   echo(String::Replace("a_b_c", "_", " "));          // a b c
   echo(round(2.5) @ " " @ trunc(-2.9));              // 3 -2
   echo(sprintf("%1 has %2 kills", "Raven", 7));      // Raven has 7 kills
}
```

### Find and compare

| Form | Example | Gives |
|---|---|---|
| `String::findSubStr(text, find)` | `("hello World", "world")` | `6`; `-1` when not found |
| `String::starts(text, begin)` | `("Hello", "he")` | `true` |
| `String::ends(text, end)` | `("abab", "AB")` | `true` |
| `String::Compare(a, b)` | `("a", "a")` | `0` when equal |
| `String::ICompare(a, b)` | `("ABC", "abc")` | `0` when equal |
| `String::NCompare(a, b, n)` | `("abcx", "abcy", 3)` | `0` when the first n are equal |
| `String::empty(text)` | `("   ")` | `true` for nothing or only spaces |
| `String::len(text)`, `String::length(text)` | `("hello")` | `5` |

- **Capitals do not matter** for `findSubStr`, `Replace`, `starts`, `ends` and `ICompare`. They do for `Compare`, and for
  `NCompare` †.
- **Never write `if (String::findSubStr(...))`.** A hit at the start is `0` (false), and "not found" is `-1` (true).
  Write `!= -1`.
- **`if (String::Compare(...))` means "different".** Write `== 0` for "equal". Unlike `==`, it never compares two texts
  as numbers. With a wrong number of arguments it gives the empty text †, which equals 0 as well.
- An empty search text is found at `0`.
- `strlen()` does the same as `String::len()` on both games: use it.
- **`String::NCompare` with a length below 0** compares nothing and gives `0`, which reads as "equal".

```
if (String::Compare(%word, "stop") == 0)
   echo("equal, capitals too");
```

### Cut out

| Form | Example | Gives |
|---|---|---|
| `String::getSubStr(text, start, length)` | `("hello", 1, 3)` | `ell` |
| `String::left(text, n)` | `("hello", 2)` | `he` |
| `String::right(text, n)` | `("hello", 2)` | `lo` |
| `String::char(text, index)` | `("hello", 2)` | `l` |
| `String::trim(text)` | `("  a b  ")` | `a b` |

- `getSubStr`: a length past the end is cut (`("hello", 3, 99)` is `lo`). A start below 0, or at the end or after it,
  gives the empty text.
- `left`, `right`: a longer n gives the whole text, without added spaces (for `left` †). Stock's `strAlign(n, left,
  text)` cuts the same way and fills up with spaces.
- `char`: an index past the end gives the empty text.
- `trim`: only the space character is taken off, not tabs †.

### Split

| Form | Example | Gives |
|---|---|---|
| `getWord(text, n)` | `("  a b  c", 1)` | `b`; `-1` when there is no such word |
| `String::explode(text, separator, arrayName)` | `("a,b,,c", ",", "my_part")` | `4`, the number of pieces |

- **`String::explode` puts the pieces into globals:** `$my_part[0]` to `$my_part[3]`, which are the same as `$my_part0` to
  `$my_part3`. Give the name as text, without `$`, with a prefix of your own.
- An empty piece counts: `b,,c` holds one.
- **Loop to the returned number.** Older entries of a longer list are not cleared.
- The separator is one whole text, and its capitals matter †. An empty separator gives 1 piece. One at the very end adds
  no empty piece, and an empty text gives 0 †.
- `getWord` separates words by spaces only †, and skips several in a row.

### Change and build

| Form | Example | Gives |
|---|---|---|
| `String::Replace(text, find, put)` | `("abcAbc", "a", "X")` | `XbcXbc` |
| `String::insert(text, add, index)` | `("hello", "XX", 2)` | `heXXllo` |
| `String::toupper(text)` | `("aBc1")` | `ABC1` |
| `String::tolower(text)` | `("aBc1")` | `abc1` |
| `String::convertSpaces(text)` | `("a b c")` | `a_b_c` |
| `String::Dup(text, count)` | `("ab", 3)` | `ababab` |
| `String::rpad(text, width [, fill])` | `("ab", 4)` | `ab` and two spaces |
| `String::lpad(text, width [, fill])` | `("ab", 4, ".")` | `..ab` |
| `String::cpad(text, width [, fill])` | `("ab", 5, "-")` | `--ab-` |
| `String::Escape(text)`, `escapeString(text)` | | the text made safe to stand inside quotes |
| `sprintf(format, a, b, ...)` | `("%1 of %2", 3, 9)` | `3 of 9` |

- `Replace`: every match, capitals do not matter. An empty search text changes nothing.
- `insert`: an index past the end adds at the end, a negative one at the front.
- The pads never cut: a text longer than the width stays whole. They fill with spaces, or with the first character of
  `fill`. `cpad` puts the odd one on the left.
- `Escape`: a backslash is put before `"` and `\`, and a line end becomes `\n` (run). A tab is escaped too, and other
  characters outside plain ASCII become `\xHH` †. It is meant for text that goes into `schedule()` or `eval()`.
- `sprintf` is not C's: the marks are `%1` to `%9`, not `%d` or `%s`. `%%` is one percent sign. A mark without an
  argument becomes nothing.
- Stock has `convertSpaces()` without `String::`; it works on both games.

## 3. Maths

| Form | Example | Gives |
|---|---|---|
| `round(x)` | `round(2.5)`, `round(-2.5)` | `3`, `-3` |
| `trunc(x)` | `trunc(2.9)`, `trunc(-2.9)` | `2`, `-2` |
| `fmod(a, b)` | `fmod(7, 3)` | `1`, the rest with fractions; `0` when b is 0 |
| `pow(base, power)` | `pow(2.25, 0.5)` | `1.5` |
| `sin(r)`, `cos(r)`, `tan(r)` | `sin(1)` | `0.841471`: **radians** |

- **Degrees to radians:** multiply by 3.14159 and divide by 180. `getPosition(obj, rot)` gives radians already;
  `setPosition()` takes degrees (`.cs` skill, section 5).
- `round()` takes one number. There is no second one for decimal places.
- A missing argument counts as 0.
- `tan(1)` gives `1.557408`.
- **Never compare such numbers as text.** Up to build 54 the sixth digit after the point can change while the server
  runs: after a `pow()` with a power that is not whole, `sin(1)` reads `0.841471`, before it `0.84147`, and 0.1 + 0.2
  reads `0.3` instead of `0.299999` (run). It is mended after build 54; stock does not have this fault.
- There is no `abs`, `min` or `max`. Write your own (`.cs` skill, `patterns.md`, section 7).

**Libraries that already use these names mean something else:**

| Name | In community scripts |
|---|---|
| `sin`, `cos` | whole **degrees**: Com. Sentinal's `TrigonometryStdLib.cs` and the maps that copy it, [OF]Pincushion's `objlib.cs` |
| `round` | 79 files define one; the common body gives `-2` for `-2.5`, the command `-3` |
| `sprintf` | {GotLag?}'s `GLUtil.cs` fills `%v` marks, not `%1` |
| `isNumeric` | `ClientScript.cs` answers `False` for 0; `GLUtil.cs` accepts more than whole numbers |

- **Never load a degree library "only if `cos` is missing".** On Improved `cos` is there and means radians.
- Once a map has loaded such a library, `cos()` is in degrees for every later script on that server.
- **One meaning on both games:** use your own prefixed function, `my_cosDeg()`.

## 4. Asking and converting

| Form | Example | Gives |
|---|---|---|
| `isFunction(name)` | `isFunction("echo")`, `isFunction("nope")` | `true`, `False` |
| `isNumeric(text)` | `isNumeric("0123")`, `isNumeric("-1")` | `true`, `False` |
| `chr(code)` | `chr(65)` | `A` |
| `ord(text)` | `ord("A")` | `65`, the first character's code |
| `int2hex(number [, 1])` | `int2hex(4660)`, `int2hex(4660, 1)` | `1234`, `3412` |
| `flt2hex(number [, 1])` | `flt2hex(1)`, `flt2hex(1, 1)` | `3F800000`, `0000803F` |
| `SSX::version()` | | `1.0`, the version of the plugin interface, not of the game |

- `isFunction` answers for commands and for script functions. Give the bare name, without `()`.
- **No variable tells the build.** `SSX::version()` stays the same from build to build (run), and `$Version` says
  `V 001.004r` as on stock. Ask `isFunction()` for the command you need.
- **`isNumeric` means "digits only".** A minus sign, letters a point and the empty text give `False`: `-1` and `2.5` are
  not "numeric".
- `int2hex`, `flt2hex`: a second argument of `1` gives the bytes in the opposite order. Leave it out otherwise: `0` gives
  `False` †.
- **`int2hex(0)` and `flt2hex(0)` give `False`**, not `0`, and print their usage line.

Eight places on a circle, in radians (6.283185 is a full turn):

```
function my_circle(%centreX, %centreY, %radius)
{
   for (%i = 0; %i < 8; %i++)
   {
      %angle = %i * 6.283185 / 8;
      echo("post " @ %i @ ": " @ (%centreX + %radius * cos(%angle)) @ " " @ (%centreY + %radius * sin(%angle)));
   }
}
```

## 5. Server admin

They belong to the server and are in build 52. On stock none of them exists: ask `isFunction("unban")` first when the
script also runs there.

| Form | Gives | Sure |
|---|---|---|
| `listBans()` | prints the bans | run |
| `unban(address)` | the number of bans it lifted; `0` for none | run |
| `getPlayerAddress(playerId)` | the address as text: `IP:192.0.2.7:51234` | built |
| `playerListEx()` | prints the player list with a column for the address | run |

- **`listBans()` and `playerListEx()` answer `true`;** the list goes to the console only (run). Without a server they
  print "no server" and still answer `true` (built).

- **`unban` takes the address as `getPlayerAddress` gives it,** `IP:` in front, with or without the port at the end.
- **Ask for the address before the ban.** Afterwards the player is gone.

```
function my_banHour(%player)
{
   %address = getPlayerAddress(%player);        // before the ban, not after
   ban(%player, 60, "One hour");
   echo("to lift it: my_pardon(\"" @ %address @ "\");");
}

function my_pardon(%address)
{
   if (unban(%address) > 0)
      echo("lifted: " @ %address);
   else
      echo("no ban for " @ %address);
}
```

**`ban(playerId, minutes, reason)`** is called as on stock. Different is:

- It is kept over a restart, in the file `banlist.txt` (run).
- It covers the whole address (built). So it also hits everybody else behind that address: a family, a student house, a
  LAN party. `$Server::banByPort = true;` gives the stock way back.
- **Keep the reason short,** 255 characters at most. Never pass on text a player typed without cutting it.

**`banlist.txt`** lies in the game folder. One ban stands on each line: the end in seconds since 1970, a space, the
address.

```text
2000000000 IP:10.0.0.3
```

- Write lines by hand only while the server is down. It reads the file once, at the first use of the list (run).
- For "for ever" write a very large number: the server keeps it as a day in January 2038 (run).
- **One damaged line makes the server ignore the whole file.** It names the line in the console. Repair it before the
  next ban, because a ban writes the file anew (built).

**In `player::onRemove`:**

- **The leaving player** may be banned there on Improved, build 43 on, and the ban is kept (built). On stock the call can
  end the server, so test first. The reason is not sent to him.

  ```
  function my_banLeaver(%player)               // call it from your player::onRemove
  {
     if (isFunction("unban"))
        ban(%player, 10, "Left during the round");
  }
  ```

- **Another player** must not be kicked or banned there, on both games: by the code the wrong player can be hit. Do it a
  second later: `schedule("kick(" @ %other @ ");", 1);`.

**A kicked player's number is free at once** (built). The next player who joins can get it. So clear what you keep in an
array by player number in `player::onRemove`, and let no `schedule()` act on a number long after a kick.

## 6. Stock commands that do more

| Command | On stock 1.004 | On Improved | Sure |
|---|---|---|---|
| `Control::performClick("name");` | does nothing to a button | presses it, unless it is grey | run, build 51 on |
| `Control::performClick("name", x, y);` | prints its usage line | clicks at that point of a list | run, build 51 on |
| `isFile("name")` | quotation marks inside the name spoil it | they are ignored | built |
| `flushTextureCache();` | loads the textures again | also reads the replacement folders again | built |
| `sfxSetMaxBuffers(100);` | gives 32 | gives 100; 128 at most | built |
| `nightVision();` | does nothing | `new-content.md`, section 5 | run, build 50 on |

**`setShapeScale(id, scale);`** (run, build 55 on) draws a StaticShape at 0.05 to 200 times its size. Call it on the
server. It answers `True`, or `False` with a console line. `getShapeScale(id)` reads the size. Ask first:

```
if (isFunction("setShapeScale"))
   setShapeScale(getObjectId("MissionGroup/bigRock"), 4);
```

What such a shape can and cannot do, and who sees it: `map-making.md`, section 5.

- `performClick` was tried in the vehicle lab. Not every button was, and one click on SAVE had no result.
- `sfxGetMaxBuffers();` also prints how many sounds were cut off.
- **`Memstar::addReplacement("key", "file");`** exists too: `player-settings.md`, section 3.

**`schedule()` takes a text of any length** (built); on stock one of 768 letters or more runs over its memory. For both
games schedule a call of a function instead.

**File commands stay inside the game folder** (built). A name that leads out of it is refused: the command prints
`NAME: cannot reach files outside of the game directory (...)` and gives `False`.

- A full path, or one with `..`, is fine as long as it ends inside the folder the game was started in.
- It holds for `exec`, `export`, `fileWrite`, `isFile`, `loadObject`, `storeObject`, `record`, `screenShot`, the save and
  load commands of the editor and the campaign, and most others that write.
- There is no switch. A mod that keeps its data elsewhere has to move the folder inside.

A name that is right on both games counts from the game folder:

```
function my_saveNote(%text)
{
   fileWrite("multiplayer\\myNotes.txt", append, %text);
}
```

## 7. Plugins and start switches

**For a host; all "built": no plugin has been run in the game.** Improved loads every `plugins\*.dll` in the game folder, in
name order, just before `console.cs`. Commands and variables of a plugin are then there for all scripts.

- **A plugin has all rights of the game.** Load only those you trust.
- A script asks for a plugin's command as for any other: `isFunction("Hello::greet")`.
- `SSX::listPlugins();` prints the plugins and gives their number.
- A plugin cannot replace a command that exists. One that fails, or asks for another version of the interface, is taken
  out again with one console line.
- A plugin command whose name begins with `remote` prints a warning: every client can call it with `remoteEval`.

**To write one** you need a C or C++ compiler for 32-bit Windows programs and the header `ssx_plugin.h` that comes with
Improved. A plugin can add commands, read and set variables, run a script line and print. It gets no access to vehicles:
it names them by id, as a script does.

| Start switch | Does |
|---|---|
| `-noplugins` | starts without the plugins; the added commands stay |
| `-memdll` | loads memstar's `mem.dll`: do not use it (`coming-from-memstar.md`) |
| `-memstats` | writes memory counters (`debugging.md`, section 7) |

The first two are hidden from the scripts, so `-s Server_X.cs` works beside them.

## 8. Not known

- What `int2hex` and `flt2hex` give for a negative number.
- Whether very long texts are safe in stock's `strcat()`, which writes into 1,024 bytes without a limit.
