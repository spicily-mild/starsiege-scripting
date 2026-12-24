# GLUtil

GLUtil is one script file, `GLUtil.cs`, full of ready-made functions by `{GotLag?}`. You load it into your own script
and call the function you need: to find, cut and split text, to ask an object for its name, and more.

**Words used on this page**

| Word | Meaning |
|---|---|
| function | a named piece of script. You run it by writing its name and brackets: `ClientPing()` |
| argument | a value you put between the brackets |
| return | to hand back a value |
| library | a file of functions made for other scripts to use |
| global | a variable that starts with `$`. Every script can see it |
| local | a variable that starts with `%`. Only the function it is in can see it |
| array | a row of numbered variables, such as `$myList[0]` and `$myList[1]` |
| position | the place of a character in a text. **Positions count from 0**: the first character is 0 |
| hex | numbers written with the digits 0 to 9 and A to F |
| object ID, vehicle ID | the number of an object or a vehicle in the game |
| dot-operator variable | a variable that belongs to an ID, such as `%x.posx` |
| client, server | the player's copy of the game, and the copy that runs the mission |
| AI | a vehicle driven by the computer |

**On this page**

- [Before you start](#before-you-start)
- [The files](#the-files)
- [Installing it](#installing-it)
- [The functions](#the-functions): [text](#text), [characters and hex](#characters-hex-and-numbers),
  [files and commands](#files-and-commands), [objects](#objects-xgetname), [AI formation](#ai-formation),
  [ping](#ping)
- [What it replaces](#what-it-replaces)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

## Before you start

It is not a game mode. It has no maps, settings or scoreboard, and nothing happens until a script calls one of its
functions.

**Do not use it blindly.** Some of its functions do not do what their comments say, and two can run forever. The
tables below mark them; [Known problems](#known-problems) explains them.

What this page says was read in the scripts. It was not checked in a running game. You can skip **Evidence and
details** on a first read. General rules of the language are in [`BASICS.md`](../BASICS.md) and [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).

## The files

The library is not included with this document. This is where it is found:

| File | What it is | Found in |
|---|---|---|
| `GLUtil.cs` | the library, version 2.6 | `GLutils.zip`, inside `GLpack.zip` |

Version 2.6 is the only one known as a file.

<details>
<summary>Evidence and details</summary>

- The head of the file calls it "{GotLag?}'s Utility Library v2.6", copyright 2001 and 2002. The file in the zip is
  dated 26 January 2003.
- `GLpack.zip` also holds three other scripts by `{GotLag?}`: `GLClient.cs`, `GLToolbar.cs` and `ServerAdmin.cs`. None
  of them loads `GLUtil.cs`.
- `GLToolbar.cs` is a bar of buttons for making GUI files. Its button "Save the current GUI" asks for a file name and
  then writes to `~Autosave.gui` all the same. In `GLEdit::SaveGui()` the line would have to be
  `GuiSaveContentCtrl(simCanvas, $GLEdit::File);`, as `GLEdit::SaveGroup()` has it (read in the code, not run).
- The notes of 2.6 say that it added the dot operators, `ProcessCommand()`, `DynamicFormation()`, `ClientPing()` and
  `ServerPing()`.
- Some functions carry a number of their own: `FindString()` 1.5, `ExportEx()` 1.1, `GrabChars()` 3.0, `letterCheck()`
  2.0.

To check that you have the same file, compare its sha256:

```
5defd2690139d6ccb6a25616631d67c6b0360793977fe2e28f8d94c2485dc171  GLUtil.cs  2.6
```

**An older text of a few functions** survives in `ClientScript.cs` 3.0 and 3.1 (Gen. Raven [M.I.B.]), under the
comment "From {GotLag?}'s String Utilities". It differs for a user:

| | `GrabChars()` 2.5, in `ClientScript.cs` | `GrabChars()` 3.0, in `GLUtil.cs` |
|---|---|---|
| `%start` | the first character is 1, and that is the default | the number of characters to skip: the first is 0, the default |
| Direction | `l`, `c`, `r` or `left`, `center`, `right` | `l`, `c`, `r` only |
| Case conversion | complete | broken (see "Known problems") |
| Wrong arguments | prints the usage and returns | not checked |

</details>

## Installing it

**Use it with game version 1.003 or 1.004.** On retail 1.000 many of the text functions give wrong answers, because
the game lacks a command they need. The tables below mark these functions "1.003+". A function that needs a marked one
is meant too.

1. Take `GLUtil.cs` out of the zip. Put it in the `scripts` folder inside your Starsiege folder, or in the Starsiege
   folder itself. More on folders: [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
2. Load it from the script that uses it, before the first call: `exec("GLUtil.cs");`
3. Call a function.

A small map script that does this:

```
exec("GLUtil.cs");

function onMissionLoad()
{
   %place = FindString("red hill", "hill");
   echo("hill starts at position " @ %place);
}
```

`echo()` writes a line in the console, the game's text window. By the code of `FindString()`, the position here is 4.

**You can also copy only the functions you need** into your script. Copy those named in the "Needs" column too, and
what those need in turn. The author asks: "If you use this in whole or in part,
please give me some credit, just put a comment your script."

**Client or server?** The text functions run wherever the script that calls them runs. `ClientPing()` is for a client
and `ServerPing()` for a server. The other machine needs no file for either.

<details>
<summary>Evidence and details</summary>

- There is no readme and no install text. The head's only advice is a computer "with at least a 200Mhz Processor and
  32 MB of RAM", because of "the old GrabChars".
- `GLUtil.cs` execs nothing itself.
- The missing command is `convertSpaces()`: 1.003 and 1.004 have it, retail 1.000 does not [E]. On 1.000 the call is
  an unknown command that returns `False` [R, 1.000]. `FindString()` then looks for the word `False` in the word
  `False`, whatever you gave it.
- The functions this concerns have "1.003+" in the "Needs" column, or need a function that has it.
- GLUtil writes no logs. `ExportEx()` writes to a file, and only what you give it.

</details>

## The functions

### Text

**`GrabChars()` turns each `_` into a space, and so does every function that uses it.** A name such as `Red_Fox` comes
back as `Red Fox`. Those functions have `GrabChars()` or `FastGrabChars()` in the "Needs" column.

| Function | Use it to | What it returns | Needs |
|---|---|---|---|
| `FindString(%str, %c, %start)` | find the text `%c` in `%str` | its position, or -1 if it is not there | 1.003+ |
| `GrabChars(%str, %dir, %num, %start, %fast, %case)` | cut a piece out of a text | the piece | `letterCheck()`, `$HEX`, 1.003+ |
| `FastGrabChars(%str, %dir, %num, %start, %case)` | do the same with `%fast` set to 1 | the piece | `GrabChars()` |
| `letterCheck(%str, %fast, %case)` | get the last character. `GrabChars()` uses it | the character | `$HEX` |
| `ReplaceString(%str, %s, %r)` | replace every `%s` by `%r`. **Can run forever** | the new text. **Only right when `%s` and `%r` have the same length** | `FindString()`, `FastGrabChars()` |
| `sprintf(%str, %var0, ... %var15)` | fill values into a text: each `%v` becomes the next value. **15 at most: with 16 or more it never ends** | the new text | `FindString()`, `FastGrabChars()` |
| `strtok(%str, %tok, %array_name, %start)` | split a text such as `"red,blue"` into pieces | the number of pieces. The pieces go into globals | `FindString()`, `FastGrabChars()`, `abs()` |
| `strcmp(%a, %b)` | compare two texts | 0 when equal, otherwise -1 or 1 | none |
| `stricmp(%a, %b)` | meant to compare without upper and lower case. **Broken** | can be wrong | `FastGrabChars()` |
| `IsNumeric(%v)` | ask whether a value is a number. **Wrong for 0** | `True` or `False` | none |

`$HEX` is a table that `GLUtil.cs` fills when it is loaded.

#### Finding text: `FindString()`

- The search begins at `%start`. Leave it out to begin at 0.
- An upper-case letter does not match a lower-case one.
- A space and a `_` match each other.

#### Cutting text: `GrabChars()`

For the first characters of a text you do not need GLUtil. The game's own command is enough:
`strAlign(%num, left, %str)`. It fills a shorter text up with spaces.

For other pieces, `%dir` says where to cut:

| `%dir` | What you get |
|---|---|
| `l` | the first `%num` characters |
| `c` | `%num` characters after skipping `%start` |
| `r` | the last `%num` characters. Do not ask for more than the text has |

Three examples, with what they give by the code:

```
GrabChars("red hill", "l", 3);      // red
GrabChars("red hill", "c", 4, 4);   // hill
GrabChars("red hill", "r", 4);      // hill
```

**Leave `%case` empty:** the change to `lower` or `upper` case is broken.

<details>
<summary>Evidence and details</summary>

- With `l` and a `%start`, `%num` is the place where it stops: `%num` 5 and `%start` 2 give the third to the fifth
  character.
- With `r`, `%start` is not used.
- `%fast` 1 knows the characters from space to `~`, "which includes every keyboard key". 0 or empty also knows those
  above, up to hex `FF`, and takes longer.
- `FastGrabChars()` has one argument less, so `%case` is the fifth.
- Why every `_` comes out as a space: the function first runs `convertSpaces()`, which makes each space an underscore
  (so says a comment in Rock's `RocksServerAdmin.cs` 4.2 [C]). It then turns every underscore into a space.
- `GrabChars()` calls `letterCheck()` for each character it takes. `Dull` wrote the original of `letterCheck()`.

</details>

#### Splitting text: `strtok()`

The third argument is the name of a global array, as text and without the `$`:

```
%count = strtok("red,blue", ",", "myList");
```

The pieces belong in `$myList[0]` and `$myList[1]`, and `%count` is 2.

**Replace the file's `abs()` before you rely on this.** `strtok()` needs `abs()`, and the file's own has no `return`.
What `strtok()` gets from it in the game is not known. A version with a `return` is under
[`abs()` returns no value](#abs-returns-no-value).

- **The separator is one character.** The next piece starts one character after it was found.
- **A space as separator also splits at every `_`,** and the other way round.
- **Empty pieces are kept:** `"a,,b"` has three. Spaces around a separator are kept too.
- **An empty text gives 1** with an empty piece, never 0.
- **Loop to the count,** not to the first empty entry. Entries of an earlier, longer list stay above the new count.

This piece of a community script, `remoteInteract.cs`, fills a popup menu from one text such as `"Yes,No,Later"`:

```
%length = strtok("" @ %options, ",", "RI::Options");
for(%i = 0; %i < %length; %i++)
   Popup::AddLine(%control, $RI::Options[%i], %i);
```

<details>
<summary>Evidence and details</summary>

`remoteInteract.cs` is by Sentinal [MIB] and Super Powio [MIB]. It copies five of the text functions.

</details>

#### Comparing and testing: `strcmp()` and `IsNumeric()`

- **`strcmp()` compares two texts that look like numbers as numbers:** `"05"` and `"5"` give 0.
- **`IsNumeric()` reports 0 as text.** It reports a text that begins with another number, such as `"12abc"`, as a
  number.

<details>
<summary>Evidence and details</summary>

- `strcmp()` uses `==`, which is why number-like texts compare as numbers.
- The author's comment says that `IsNumeric()` "Has "issues" that need to be addressed, like E, e, and 0". The two
  cases above are read from its body.

</details>

### Characters, hex and numbers

A character has a code, a number from 0 to 255. These functions change a character, its code and its hex form into
one another.

| Function | Use it to get | Give it |
|---|---|---|
| `IntToHex(%n)` | two hex digits from a number | 0 to 255 |
| `HexToInt(%h)` | the number from hex | one or two digits, in quotes and upper case: `"4A"` |
| `HexToChar(%h)` | the character from hex | two digits, in quotes |
| `IntToChar(%n)` | the character from its code | 0 to 255 |
| `CharToHex(%c)` | two hex digits from a character | one character |
| `CharToInt(%c)` | the code of a character | one character |
| `abs(%n)` | a number without its minus sign. **It has no `return`** | a number |
| `GLRandomInt(%lowerbound, %upperbound)` | a random whole number. **The upper bound almost never comes** | the lowest and the highest number |

If you copy single functions, these need more than themselves:

| Function | Needs |
|---|---|
| `IntToHex()`, `HexToInt()` | the `$HEX` table, lines 381-402 |
| `IntToChar()`, `CharToHex()`, `CharToInt()` | `IntToHex()`, and so the `$HEX` table |
| `HexToInt()` with two digits | `FastGrabChars()`, so 1.003+ |

<details>
<summary>Evidence and details</summary>

- `IntToHex()` with a number outside 0 to 255 prints a message and returns nothing.
- `CharToHex()` and `CharToInt()` try the codes from 32 up.
- `GLRandomInt()` is not in the file's own list of contents. It divides a random number by 100 and cuts it, so from 0
  to 6 the 6 has 1 chance in 601.

</details>

### Files and commands

#### Saving a global: `ExportEx()`

`ExportEx(%variable, %file, %append)` writes one global to a script file, so that `exec()` can read it back. The
author's example, with the name in quotes and with its `$`:

```
ExportEx("$TEST","myfile.cs",append);
```

- **Always give the third argument,** as in the example. Without it the command it builds is a syntax error.
- **Keep the value to a few hundred characters.**
- It is slow, and it returns nothing.
- Characters such as a line break or a tab are left out.

<details>
<summary>Evidence and details</summary>

- It writes every character as a hex escape (`\x41`). The author made it because `export()` "exports invalid hex": a
  character whose hex code has a digit A to F is written wrongly by `export()` [R, 1.004 and 1.000].
- The characters left out are those below hex 20.
- Each character takes five in the text it runs, and such a text must stay well under 4,000 characters [R, 1.003r and
  1.000].
- It runs `eval()` 224 times for each character.

</details>

#### Running a command from words: `ProcessCommand()`

`ProcessCommand(%cmd)` turns words into a call and runs it. The first word is the function, the others are its
arguments. The file's examples show the call and, after the `==`, what it becomes. You type only the part before `==`:

```
ProcessCommand("echo moo"); == echo(moo);
ProcessCommand("order $MyAI attack 2049"); == order($MyAI,attack,2049);
```

- **Never give it text that came from another player.** The text is run as script.
- An argument cannot hold a space. A `_` becomes a space, so `$My_AI` does not work.
- It hands back what the called function returns.
- It needs `strtok()`, and with it a working `abs()`.

<details>
<summary>Evidence and details</summary>

The words are left in `$cmd_tmp0`, `$cmd_tmp1` and so on.

</details>

### Objects: `$x.getName()`

GLUtil lets you write a dot and a function name after an object ID. The file's example makes a Herc named `TEST` and
prints its name:

```
$x = newObject("TEST",Herc,1);
echo($x.getName());
```

These work on every object:

| Call | Use it to |
|---|---|
| `%x.GetName()` | get the object's name |
| `%x.SetName(%name)` | rename the object |
| `%x.GetParent()` | get the group the object is in |
| `%x.GetPosition()` | store its place on the map in the dot-operator variables `%x.posx`, `%x.posy`, `%x.posz`. It returns nothing |

These work on a group, which holds other objects:

| Call | Use it to |
|---|---|
| `%group.Add(%obj)` | add the object to the group |
| `%group.Remove(%obj)` | nothing useful: **as written it returns -1 and removes nothing** |
| `%group.GetNextObject(%obj)` | get the object after `%obj`; give 0 for the first |
| `%group.GetObjectCount()` | count the objects directly in the group |
| `%group.IndexObjects()` | store them in `%group.obj0`, `%group.obj1`, ... |
| `%group.GetObject(%index)` | get one of them, counted from 0 |
| `%group.GetRandomObject()` | get one of them at random. **It can miss** |

<details>
<summary>Evidence and details</summary>

- How it works: `%var1.var2(args)` calls the script function `dot_op_var2(%var1, args)` [R, 1.003r and 1.000]. GLUtil
  defines eleven such functions.
- `GetParent()` uses `getGroup()`, and `Add()` uses `addToSet()`.
- `GetObject()` indexes the whole group again at each call.
- `Remove()` and `GetRandomObject()`: see "Known problems".

</details>

### AI formation

A formation is a named set of places around a leader. `DynamicFormation(%name, %ai0, %ai1, ... %ai9)` makes one from
the places where the AI stand. "Place your AI where you want them", says the comment.

1. Give a name for the formation. Use one word.
2. Give the vehicle ID of the leader.
3. Give the vehicle IDs of up to nine others.
4. Use the name in `order()`. The function gives no order itself.

Here `%leader`, `%second` and `%third` hold vehicle IDs, and `%group` is the group these AI are in:

```
DynamicFormation(MyShape, %leader, %second, %third);
order(%leader, MakeLeader, true);
order(%group, Formation, MyShape);
```

It returns nothing and prints the line it ran. **It also replaces the game's command `dist()` for every script** (see
[What it replaces](#what-it-replaces)).

<details>
<summary>Evidence and details</summary>

- It calls `newFormation()`. Each place is the difference in map X and Y from the leader.
- Height is always 0, and the leader's heading is not taken into account.
- It needs `%x.GetPosition()` (`dot_op_GetPosition()`).
- The name is pasted into script text without quotes, which is why it must be one word.

</details>

### Ping

Ping is the time a message takes to the other machine and back.

| Function | Call it on | Use it to |
|---|---|---|
| `ClientPing()` | a client | show "Your estimated ping is: ... ms" in a message box |
| `ServerPing()` | a server | tell every player their own ping in chat |

Neither takes arguments or returns a value. The author calls `ServerPing()` "Not extremely useful in this format but
you can see how it works".

## What it replaces

**A function defined later replaces an earlier one of the same name, everywhere.** So GLUtil can collide with other
scripts:

| Name | What can go wrong |
|---|---|
| `dist()` | a game command. After the first `DynamicFormation()`, every script gets GLUtil's own function, which only subtracts |
| `abs()` | also defined in many maps. The last one loaded is in effect |
| `GrabChars()`, `FastGrabChars()`, `letterCheck()`, `IsNumeric()` | also in `ClientScript.cs`, where `GrabChars()` counts from 1. With both loaded, one script gets positions it does not expect |
| `letterCheck()` | also in some quick chat files. The script loaded last breaks the other |
| `remoteServerReply()`, `remoteClientReply()` | exist after `ClientPing()` and `ServerPing()` have run |

It takes nothing away from a map: no death messages, no scoring, and no code for pads (the places that repair or reload
a vehicle).

<details>
<summary>Evidence and details</summary>

- GLUtil defines no engine callback (a function that the game calls by itself). That is why it takes nothing away from
  a map.
- The game's `dist()` takes two positions. The first call of `DynamicFormation()` defines a script function
  `dist(%a, %b)` that returns `%b-%a`. Stock `training2.cs` uses the command [S].
- Every call of `ProcessCommand()` defines GLUtil's own `abs()` again.
- The quick chat files are the `quickchat.cs` of `RavensQchats.zip` and of `SentsQchats.zip`. Their `letterCheck()`
  has other arguments and is for digits only. This concerns a client that has one of them.
- The globals GLUtil sets are `$HEX...`, `$cmd_tmp...`, `$client::PingStart` and the arrays you name in `strtok()`.

</details>

## Techniques worth knowing

You do not need this section to use the library. It shows four ideas you can use in scripts of your own.

### Finding text with `strAlign()` alone

The language has no search command. `strAlign(n, left, text)` cuts a text to its first n characters, and that is
enough to search. This is the test inside `FindString()`:

```
if(strcat(strAlign(%x,left,%str),%c)==strAlign(%x+strlen(%c),left,%str))
{
return %x;
}
```

It takes the first x characters and adds the wanted text. If that equals the first x + length characters, the wanted
text stands at x.

### Handing back a list

A function returns one value. `strtok()` takes the name of an array, writes the entries through `eval()`, and returns
the count. `eval()` runs a text as script:

```
eval("$"@%array_name@%t@"=FastGrabChars(%str,c,abs(%i-%start),%start);");
```

Only the array's name is pasted into the text. `%str` and `%start` stay inside the quotes, because `eval()` sees the
function's own `%locals`. So a quote mark in the text that is split does no harm.

### Functions of your own after a dot

One function, line 592 of `GLUtil.cs`, gives every object ID a new `.name()`:

```
function dot_op_GetName(%this){return GetObjectName(%this);}
```

### A ping with nothing on the other side

`remoteEval()` runs a function on the other machine. It puts `remote` in front of the name it is given. The name
`eval` therefore runs `remoteEval()` itself over there, which sends the next name straight back. From `ClientPing()`:

```
$client::PingStart = getSimTime();

remoteeval(2048,"eval","ServerReply");
```

The answer runs the sender's own `remoteServerReply()`, which subtracts the times.

<details>
<summary>Evidence and details</summary>

- [OF]Pincushion's `SQCGen.cs` 4.0 carries `FindString()` as `qcx::findString()`, "written by GotLag", and searches
  the quick chats with it: `if (qcx::findString($qcT[%i],%text) != -1)` [C].
- The name `eval` running `remoteEval()` on the other machine: [R, 1.003r].
- Rock's `RocksServerAdmin.cs` does the same from the server, `remoteEval(%player, "eval", "PingReturn", %admin);`,
  with the comment "You can thank GotLag? for how this pair of functions work" [C].

</details>

## Known problems

Line numbers on this page are those of `GLUtil.cs` 2.6. The author states two of these problems. The rest were read
in the code, not seen in a game.

### The short list

| Function | What to do |
|---|---|
| `abs()`, and `strtok()` and `ProcessCommand()` that use it | replace `abs()` with the version below |
| `ReplaceString()` | use it only when both texts have the same length, and never in the three cases below |
| `sprintf()` | never more than 15 `%v` |
| `stricmp()`, and `%case` in `GrabChars()` | do not use them |
| `%group.Remove()` | do not use it |
| `%group.GetRandomObject()` | check what you get: it can be wrong |

### `abs()` returns no value

It works out the value and ends without `return`. What `strtok()` and `ProcessCommand()` get from it in the game is
not known. This version does not depend on it (a suggestion, not in the file):

```
function abs(%n) { if (%n < 0) %n = -%n; return %n; }
```

**Change it in both places:** line 59, and line 552 inside `ProcessCommand()`. Otherwise the second undoes the first.

**If you copy `strtok()`, copy `abs()` too.** The comment above `strtok()` does not say so.

<details>
<summary>Evidence and details</summary>

- A function without `return` hands back whatever its last expression left behind. For a negative number that is the
  assignment. For 0 or more, only the test `%n<0` was run.
- `strtok()` asks for `abs()` of a number of 0 or more for every piece but the last. `ProcessCommand()` uses
  `strtok()` and `abs()`.
- `remoteInteract.cs` copied `strtok()` without `abs()`.

</details>

### Functions that can run forever

**`ReplaceString()`** never ends in these cases:

- The new text begins with the old one.
- The new text is empty.
- A space is replaced by `_`, or `_` by a space.

**`sprintf()`** never ends with 16 or more `%v` in the text.

<details>
<summary>Evidence and details</summary>

- `ReplaceString()` goes on searching from the place of the replacement, not from behind it. So a new text that begins
  with the old one is found again and again.
- Replacing by an empty text removes nothing, so the loop does not end.
- `FindString()` takes a space and a `_` for the same.
- The loop of `sprintf()` also continues while `%v > 15`. The usage line in the code says 15 at most.

</details>

### Functions that give a wrong result

- **`ReplaceString()` cuts the rest of the text at the wrong place** when the two texts differ in length. Replacing
  "b" by "XYZ" in "abcdef" gives "aXYZef".
- **`stricmp()` and `%case` are broken.** The changed letters come out wrong, so different words can compare as equal.
- **`Remove()` does not remove** the object from the group.
- **`GetRandomObject()` can miss.** On a rare draw it gives an entry that is unset or out of date. For an empty group
  it always does.

<details>
<summary>Evidence and details</summary>

**`ReplaceString()`.** Line 106 subtracts `strlen(%r)`, the new text, where the old one's length, `strlen(%s)`,
belongs.

**Case conversion.** `letterCheck()` builds the converted letter from `%tmp2`, which is never set in this version. The
code of "a" to "o" becomes the same incomplete escape, and so does that of "p" to "z". In the older text in
`ClientScript.cs` the variable is set. A repair (a suggestion, not in the file) takes two steps:

1. Put `%tmp2=$HEX[%y];` first inside the `%y` loop.
2. The letters `e` and `E` are recognized early, at the place of `+`, with the wrong `%x` and `%y`. So change lines
   356 and 359 to `{%tmp3="e";%x=6;%tmp2=5;}` and `{%tmp3="E";%x=4;%tmp2=5;}`.

**`Remove()`.** The loop starts at the object after `%obj` and walks to the end of the group, so it does not meet
`%obj`. If it did, it would delete the object from the game with `deleteObject()`, not just take it out of the group.

**`GetRandomObject()`.** It draws from 0 to the count, and the last index is the count minus 1. On that rare draw (one
chance in 100 x count + 1), and always for an empty group, it reads an entry that is unset or left from an earlier,
longer index. The comment promises 0 for an empty group.

</details>

### Text that comes back changed or misread

- **Underscores become spaces** in everything that goes through `GrabChars()`. A player's name or a file name with `_`
  comes back changed.
- **Accented letters do not come through** `strtok()`, `ReplaceString()`, `sprintf()` and `ProcessCommand()`.
- **Text that begins with a number can be misread** by `FindString()`, `letterCheck()` and `ExportEx()`.

<details>
<summary>Evidence and details</summary>

- Functions that go through `GrabChars()`: also `strtok()`, `ReplaceString()`, `sprintf()` (once it has replaced
  something) and `ProcessCommand()`.
- The characters that do not come through are all those above `~`. The four functions use `FastGrabChars()`.
- `FindString()`, `letterCheck()` and `ExportEx()` compare pieces of text with `==`. Two pieces that look like numbers
  are compared as numbers.
- Rock's `RocksServerAdmin.cs` describes the effect for its own search: "a '.' 'e' '-' and '+' will all match almost
  anything" [C]. `letterCheck()` provides for `e` and `E` against `+` only.
- Rock's way out is to append `#` to both sides before comparing [C].

</details>

### Slow functions

**Do not call `letterCheck()`, `GrabChars()` or the functions that use them on long texts in a loop that runs often.**
They are slow.

<details>
<summary>Evidence and details</summary>

- `letterCheck()` runs up to 96 `eval()` calls for each character, 224 without `%fast`.
- The two problems that the author states: the limits of `IsNumeric()` and the load on the computer.

</details>

## Credits and sources

GLUtil is by `{GotLag?}`. The original of `letterCheck()` is by `Dull`.

These scripts credit `{GotLag?}` for code that is also here:

| Script | Author |
|---|---|
| `remoteInteract.cs` 2.0 | Sentinal [MIB], Super Powio [MIB] |
| `ClientScript.cs` 3.0 and 3.1 | Gen. Raven [M.I.B.] |
| `SQCGen.cs` 4.0 | [OF]Pincushion |
| `RocksServerAdmin.cs`, for the ping | Rock |
| the `quickchat.cs` of `RavensQchats.zip`, for the ping | Raven |

No known script loads `GLUtil.cs` itself.

<details>
<summary>Evidence and details</summary>

Read for this document: `GLUtil.cs` in full; the parts named above of `remoteInteract.cs`, `ClientScript.cs`,
`SQCGen.cs`, `RocksServerAdmin.cs`, the two `quickchat.cs` files and `ServerAdmin.cs`; stock `training2.cs`.

</details>

## How we know

What this page says a function of GLUtil does was read from the function's code, a community script. It was not
checked in a running game. The tags in the folded parts say how the other facts are known:

| Tag | Known from |
|---|---|
| none | the code of `GLUtil.cs`, unless another script is named |
| [C] | a community script, credited by handle |
| [S] | a script shipped with the game |
| [R, version] | a run of that version of the game |
| [E] | a reading of the game's program |

The facts tagged [R, version] and [E] are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md).
