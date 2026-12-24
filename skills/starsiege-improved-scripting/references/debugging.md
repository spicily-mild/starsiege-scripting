# Finding a mistake: error lines, the debugger, limits, crash files

**This file is the home of** what Starsiege Improved offers to find a fault in a script, of the limits it has, and of the
stock faults it no longer has. **Not here:** the checker (`SKILL.md`, section 9), how to go about a broken script (the
`.cs` skill, `fixing-scripts.md`), the lines about AI (`ai.md`, section 9).

Contents: 1 Error lines that say where · 2 Print a value at a line · 3 Stop at a line · 4 Limits · 5 Commands on a joined
client · 6 Stock faults that are mended · 7 Crash files and memory · 8 Console lines that are no errors · 9 Not known

## 1. Error lines that say where

Run. An error line ends with the function, the file and the line:

```text
noSuchFunction: Unknown command. (in my_errC, my_test.cs:10)
```

- A call written over several lines is reported with the line of the called name.
- Outside a function only file and line are given. Typed text and `eval()` text print as on stock.
- The start of each line is the stock text, so a log filter that compares the start still works.
- `$Console::errorLocation = false;` gives the stock text back.

**Who called it?** `$Console::traceOnError = true;` lists the calls that led there, the innermost first, at most 16:

```text
noSuchFunction: Unknown command. (in my_errC, my_test.cs:10)
  trace 0: my_errC()
  trace 1: my_errB("7", "2")
  trace 2: my_errA("7")
```

## 2. Print a value at a line

Run, build 50 on. Type these in the console. The script is not changed, the game goes on, and players may be joined.

| Command | Shows |
|---|---|
| `dbgPrint("my_test.cs", 13, "%c");` | `%c`, each time line 13 is about to run |
| `dbgPrint("my_test.cs", 13);` | that line 13 was reached |
| `dbgPrintCall("my_work");` | every call of a function, its values, who called it |
| `dbgWatch("$my_count");` | each change of a global: old, new, and the line that did it |
| `dbgList();` | what is set, and how often each was reached |
| `dbgClear(2);`, `dbgClear(all);` | ends number 2, or everything |

- **The value is the one before the line runs.** To see what line 12 made, ask at line 13.
- Several values at once: `"%a @ ' and ' @ %b"`. A call such as `getTeam(%x)` works too. An assignment in it really changes
  the variable.
- A line with only a comment or a brace is moved to the next line that runs, and the game says so.
- The map need not be loaded yet. At most 32 requests at a time, 20 printed lines a second for each.
- **Line numbers do not follow your changes.** Set the request again after an edit.
- "Ready", and then nothing: look for a `SYNTAX ERROR` of the file. A lost function never runs.

**You see the scripts of the machine you type on.** A server does not see a player's key binds. No client can call these
commands on your server.

## 3. Stop at a line

Run on a test build before 50; nobody has yet typed at a stop with a real keyboard. The whole game stands still before that
line, and you look around.

**It works only when you are alone.** A stop is refused while anybody else is connected, when your game has joined another
server, and when you play on a dedicated server, because there you count as a player. Host the game yourself, or print.

Save this as `my_test.cs` in the game folder:

```
// my_test.cs
function my_inner(%x)
{
   %y = %x * 10;
   return %y;
}

function my_work(%n)
{
   %a = %n * 2;
   %b = %a + 1;
   %c = my_inner(%b);
   echo("a=" @ %a @ " b=" @ %b @ " c=" @ %c);
}
```

Then type, one line at a time:

```
appendSearchPath();                // so that the game finds the new file
exec("my_test.cs");
dbgBreak("my_test.cs", 10);
my_work(7);
```

The game answers, and shows the line that runs next:

```text
dbg 1: stopped at my_test.cs:10 in my_work()
dbg 1:    %a = %n * 2;
```

| Type at the stop | Does |
|---|---|
| `%n` | shows the value; a name alone is enough here |
| `dbgLocals();` | shows all `%` variables of this function |
| `dbgStep();` | runs one line, and goes into a called function |
| `dbgNext();` | runs one line, called functions in one go |
| `dbgWhere();` | shows who called whom |
| `%x = 100;` | changes a value |
| `dbgGo();` | goes on until the next stop |

- Only looking, changing variables, `echo` and the `dbg` commands are allowed. Even `getSimTime()` is refused.
- After 10 minutes without typing the game goes on by itself.
- A stop has no condition. Put an `if` with a line of its own into the script, and stop at that line.
- **`dbgClear(all);` when you are done.** `dbgBreak(off);` turns stops into printed reports.

**Take every `dbg` line out before you give a map away.** On stock each prints `Unknown command.`.

## 4. Limits

| Thing | Stock 1.004 | Improved | Sure |
|---|---|---|---|
| calls inside calls | the game ends at about 200 to 250 | 1000; the next is skipped | run |
| `eval()` inside `eval()` | not tried | 500, and the server goes on | run |
| `eval()` text with a syntax error | ends the game from about 950 letters | the error line shows its first 896 letters | run, build 49 on |
| one quoted piece in an `eval()` text | ends the server at 4,096 letters | the text is thrown away with a line | built |
| `schedule()` text | below 768 letters | no limit known | built |
| one `echo()` line on a dedicated server | a line of 1,500 ended it | cut at 1,023 | run |
| `messageBox` text | keep to 254 | the first 255 arrive | built |
| reason of a kick or ban | near 512 it writes over memory | cut at 255 | built |
| `remoteEval` | 31 words, 512 characters in all | the same: nothing is sent, nothing is said | built |

- **The deep-call limit** prints `NAME: script call depth limit (1000) reached; call ignored.` The present
  builds have it from build 52 on. On build 54 a depth of 900 was right; 1,200, 3,000 and 20,000 stopped at 1,000 with
  that line, and the server went on (run).
- **`eval()` inside `eval()`** ran 499 times there and then said `eval nesting limit (500) reached` (run).
- **A script for both games stays well below 200 calls.** Use a loop, or let the game breathe between the steps:

```
function my_countdown(%n)
{
   echo("still " @ %n);
   if (%n > 0)
   {
      %next = %n - 1;
      schedule("my_countdown(" @ %next @ ");", 1);
   }
}
```

- **Never 0 seconds** in such a `schedule()`: by the code the game hangs, on both games. Use 0.1 or more.
- `Game::EndFrame()` runs much more often on an Improved server than on stock. Keep it short; use `schedule()` for
  anything regular.
- **Names of variables are never forgotten,** on both games. A script that makes new names for ever, such as
  `$hit[%time]`, grows.

## 5. Commands on a joined client

These fourteen are unsafe in a stock client's script after it joined a server. On Improved they answer as if the object
did not exist, and the script goes on (built; not tried on a client that really joined). They do not find it for you.

`getObjectName`, `getObjectId`, `getTeam`, `getDistance`, `getGroupDistance`, `getCurrentTargetID`, `getShieldDirStr`,
`getVehicleNavMarkerLocation`, `getVehicleNavMarkerId`, `isShutdown`, `isCloaked`, `isGroupDestroyed`, `squawkEnabled`,
`SquadVictoryYell`

`Control::getValue` with one value too many still prints its usage line and answers `True`, as on stock.

## 6. Stock faults that are mended

A script for both games still avoids them.

| Fault on stock | On Improved | Sure |
|---|---|---|
| a copied game folder crashes after 4 to 7 minutes | goes on; one `regOk:` line | played |
| "120 MB free disk swapfile space" box at about 200 AI | gone | played |
| each `setPilotId()` call loses memory | mended | played |
| `acos: DOMAIN error` box stops the game | a `MATHERR:` line instead | played: no freeze |
| `sqrt()` of a negative number opens that box | a `MATHERR:` line | built |
| a dead master server stops the server for 30 seconds | it waits a quarter of a second, once for each name | run |
| a player's Banshee can end the server | stands at its drop point | run |
| a posted throttle value is ignored now and then | always taken, build 50 on | run |
| `disconnect()` with the map view open crashes | goes on | run |
| a margin tag such as `<L999>` in chat freezes the reader | the tag is ignored | built |
| a picture tag wider than its margins freezes the reader | the picture is left out, build 52 on | built |
| a damaged `.vol`, or a file with an unknown ending, ends the game | counts as missing | built |
| a vehicle without a computer ends the game at a warning | stays silent | built |
| an object at an impossible place ends the server | may be missed by searches | built |
| content the player does not have hangs his game | `Invalid packet.`, back to the menu | built |

**From build 55 on the calls that end stock 1.004** (the `.cs` skill, `commands.md`, section 9) no longer do (built):

- `fov()` does nothing. A wrong call prints a line or does nothing. A left-out argument reads as empty text.
- `strAlign()` stops at 129 characters. So use it to cut a text only up to that length.
- A letter with an accent is saved in a form that both games read (`\xE9`).

**More on the table:**

- **Margin and picture tags:** the reader's own game draws them. An Improved server cannot protect a stock player.
- **`Invalid packet.` at a player:** compare the data scripts on both sides.
- **After `IDACTION_STOP`** a posted throttle within 0.25 of the last one is ignored, on both games: post a clearly
  different value first (built).
- **`BAD_PACKET_RECEIVED:`** in the server's console also names a message that only a server may send. That player's
  connection is closed.
- A misspelt formation name in an order gives no message. Improved takes the first formation, stock any.
- A number of a calculation can differ in its last digit from stock. Do not test two fractions for equality
  (`new-commands.md`, section 3).

## 7. Crash files and memory

**`crash_filter.log`** in the game folder (run: a real crash was traced with it). Each crash adds a block. Lines that begin
with `script` name the functions, files and lines that were running. Send it with the build number when you report a
crash.

**`crash_....dmp`** beside it is a picture of the memory, about 13 MB (run). It can hold names and chat: give it only to
somebody you trust. None is made while ten lie there already.

**Does my script grow?** `$pref::Mem::Stats = 1;`, or the start switch `-memstats` for a dedicated server, writes a line a
minute into `memstat.log`. Compare the first and the last line of a run of hours: pieces that only rise are the sign. The
number after the `/` of `heap` counts them.

## 8. Console lines that are no errors

Lines that begin with `Connect: request from`, `Chat: sender`, `Ban:`, `Telnet:`, `RANDOMSEED:`, `DISPLAY`, `MENUTIME`,
`RENDERCPU`, `TEXCACHE`, `SHADOWSTAT`, `Playback:`, `mission add-on`, `AISYSTEM:`, `AISTAT:`, `AIMAP`, and
`kick: player N is already being removed`.

`log_errors.py` of the `.cs` skill finds the `Unknown command` lines with a place at their end too; a `MATHERR:` line
stands under "other lines".

## 9. Not known

- How a stop in the debugger feels at the keyboard, in a campaign mission or in the editor.
- Whether the fourteen commands of section 5 are fully safe on a client that joined.
