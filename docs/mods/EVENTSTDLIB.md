# EventStdLib

EventStdLib is one script file, `EventStdLib.cs`, by Super Powio. Its head calls it "Event Scheduler v1.0" and gives
the date 3-13-04 (13 March 2004). It does the job of the game's own command `schedule()`, which runs a line of script
after a number of seconds. The difference: **you can still call the line off, or run it early.**

**You can use it** when you write a script and need a timer that may be stopped, such as a bomb that can be disarmed.
Many scripts do not need it: see [When plain schedule() is enough](#when-plain-schedule-is-enough).

## Before you start

- It is not a game mode. Nothing happens until a script of yours calls its functions.
- **Danger: `Event::Reset()` stops every waiting `schedule()`,** not only the events of this library. Call it at the
  start of a map and nowhere else.
- No script that was searched for this page uses the library. So there is no real map to copy from, and the example
  below was made for this page.
- What this page says was read in the script. It was not checked in a running game.

**Words used on this page**

| Word | Meaning |
|---|---|
| function | a named piece of script |
| library | a file of functions made for other scripts to use |
| `exec()` | the command that loads a script file |
| `schedule()` | the game's command that runs a line of script later |
| event | here: one line of script that waits for its time |
| event number | the number the library gives an event. It starts at 0 |
| global | a variable that starts with `$`. Every script can see it |
| console | the window that shows the game's messages |
| stock | as it came with the game |

**On this page:** [What it does](#what-it-does) · [When plain schedule() is enough](#when-plain-schedule-is-enough) ·
[The files](#the-files) · [Installing it](#installing-it) · [Using it in a script](#using-it-in-a-script) ·
[The functions](#the-functions) · [Techniques](#techniques-worth-knowing) · [Known problems](#known-problems) ·
[Credits](#credits-and-sources) · [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

With the game's own command, a line that waits will run:

```
schedule("myMap_bombGoesOff();", 30);
```

With the library you write this instead, and you get a number back:

```
$myMap_bombEvent = Event::Add("myMap_bombGoesOff();", 30);
```

With that number you can do two things before the 30 seconds are over:

- **Call it off:** `Event::Enable($myMap_bombEvent, false);`
- **Run it now:** `Event::Play($myMap_bombEvent);` It then does not run again when its time comes.

If you do neither, the line runs after 30 seconds, as with `schedule()`.

## When plain schedule() is enough

| What you need | What to use |
|---|---|
| The line always runs, such as a message or a fade | `schedule()` |
| The line may run, but must do nothing if things have changed | `schedule()`, and a test in the function |
| One timer that starts again and again | `schedule()` with a counter: [`VOTING.md`](VOTING.md), "Techniques worth knowing" |
| Several timers, each called off or run early on its own | this library |

A test in the function is often enough. Its first line can be `if ($myMap_gateDestroyed) return;`: the function still
runs, but does nothing. More on `schedule()`: [`GETTING_STARTED.md`](../GETTING_STARTED.md), section 13.

## The files

The library is not included with this page.

| File | What it is | Found in |
|---|---|---|
| `EventStdLib.cs` | the library, version 1.0 | `EventStdLib.zip`; also `Starsiege Tools v3.1.zip`, folder `Extras` |

Only version 1.0 is known. There is no readme: the head of the file explains the functions.

<details>
<summary>Evidence and details</summary>

Both zips hold the same file: 158 lines, dated 13 March 2004. To check that you have the same file, compare its sha256:

```
e8cbd2d18b8d37309dfbd0fc1462ddd492c075edea6415174f12d5d6022b3bf3  EventStdLib.cs  1.0
```

</details>

## Installing it

The file does not say where it goes. These steps follow what other map libraries do.

1. Put `EventStdLib.cs` into the `multiplayer` folder, beside your map's script.
2. Load it at the top of your map's script.
3. Call `Event::Reset();` on the next line. It must come before anything that uses `schedule()` or `Event::Add()`.

```
exec("EventStdLib.cs");
Event::Reset();
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
```

**Why reset at each start?** The library's list outlives the map. Without a reset, events of the last map can stay in
it.

**The machine that runs the script needs the file.** For a map script that is the server. Players do not need it.

<details>
<summary>Evidence and details</summary>

- The head says of `Event::Reset()`: "Recommend running at the beginning of a map." [C]
- Dedicated server: stock `loadMission()` (`stdlib.cs`) has just cleared all waiting text when the map's script is
  loaded, so a reset there costs nothing more [S]. The library's globals stay, though, and its numbers would never
  become free.
- A game hosted from the Create Game screen: `loadMission()` does not clear the waiting text [S]. The reset then also
  stops what the last map left behind, and any waiting `schedule()` of the host's own scripts.
- Whether players need a map's files: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".

</details>

## Using it in a script

A bomb that goes off after 30 seconds, unless somebody disarms it. **This example was made for this page.** It was
checked for mistakes in the writing, but not played.

```
exec("EventStdLib.cs");
Event::Reset();                     // stops every waiting schedule() too: only here, at the start
$myMap_bombEvent = "";              // no bomb is waiting

function myMap_startBomb()
{
   if ($myMap_bombEvent != "")
      return;                       // one is waiting already
   $myMap_bombEvent = Event::Add("myMap_bombGoesOff();", 30);
   say(0, 1, "The bomb goes off in 30 seconds.");
}

function myMap_bombGoesOff()
{
   $myMap_bombEvent = "";           // the number is used up: forget it
   say(0, 1, "Boom!");
}

function myMap_cancelBomb()
{
   if ($myMap_bombEvent == "")
      return;                       // nothing to cancel
   Event::Enable($myMap_bombEvent, false);
   $myMap_bombEvent = "";
   say(0, 1, "The bomb is disarmed.");
}

function myMap_bombNow()
{
   if ($myMap_bombEvent != "")
      Event::Play($myMap_bombEvent);
}
```

You decide what calls `myMap_startBomb()`, `myMap_cancelBomb()` and `myMap_bombNow()`: a trigger that a player drives
into, or a scan.

**The line you give to `Event::Add()` follows the rules of `schedule()`.** It stands in quotes and has its own `;`. A
`%local` inside the quotes is empty when the line runs, so join its value in with `@`:

```
Event::Add("myMap_warn(" @ %player @ ");", 10);
```

**Three things to copy from the example:**

- **Forget the number when the event is over.** The line that sets it to `""` does that. The library gives old numbers
  to new events, so an old number may call off the wrong one.
- **Ask `!= ""`, not `if ($myMap_bombEvent)`.** The first event has the number 0, and `if` reads 0 as "no".
- **Do not begin your own globals with `$Event`.** `Event::Reset()` deletes every global that begins so.

<details>
<summary>Evidence and details</summary>

- A number becomes free when the event's time has passed, also for an event that was called off or played early: only
  then does `Event::Remove()` run (line 62) [C].
- `if` reads the text `0` as false [R, 1.000, 1.003r and 1.004].
- `0` and the empty text are different for `==` and `!=` [E, 1.004]. The library itself needs that: it tests
  `%index == ""` before it plays an event, and the first number is 0.

</details>

## The functions

| Function | What it does |
|---|---|
| `Event::Add("command;", seconds)` | adds an event and returns its number |
| `Event::Enable(number, false)` | calls the event off; `true` switches it on again |
| `Event::Play(number)` | runs the event now, if it is switched on, and then switches it off |
| `Event::isClear()` | `TRUE` when no event is waiting, else `FALSE` |
| `Event::Reset()` | empties the list. **Stops every waiting `schedule()` too** |

**The head of the file has one name wrong.** It says `Event::Enabled`, but the function is `Event::Enable`.

**Leave two more functions alone:** `Event::Remove()` and `Event::ResetMaxIndex()`. The library calls them itself. The
author asks: "Please do not use Event::Remove()."

<details>
<summary>Evidence and details</summary>

- If you call `Event::Remove()` yourself, the waiting text is not stopped. It still runs at the old time. If a new
  event has the number by then, that one is played too early and removed [C].
- An event that was called off can be switched on again until its time has passed. So can one that was played early; it
  then runs a second time [C].
- `Event::isClear()` counts an event that was called off or played early until its time has passed [C].
- Before the first `Event::Reset()`, `Event::isClear()` says `FALSE` though nothing waits: it compares the unset
  `$Event::MaxIndex` with -1 [C].
- `Event::Add()` without a time adds nothing and prints a hint in the console. For "at once", write 0 [C].

The library has no settings. It defines no function that the game calls by itself, so it changes nothing in how your
map works until you call it. Its three globals are `$Event::Command[number]` (the text), `$Event::Enabled[number]`
(empty when the number is free) and `$Event::MaxIndex` (the highest number in use).

</details>

## Techniques worth knowing

**Schedule a question, not the deed.** The library never gives your line to `schedule()`. It keeps the line in a global
and schedules only a call with the number. From `Event::Add()`, by Super Powio:

```
$Event::Command[%index] = %command;
$Event::Enabled[%index] = TRUE;
schedule("	Event::Play( " @ %index @ " ); Event::Remove( " @ %index @ " ); " , %time );
```

When the time comes, `Event::Play()` looks whether the event is still switched on. Only then does it run your line, with
`eval()`, which runs a text as script. So the waiting call always comes, but it may find nothing to do.

## Known problems

**`Event::Reset()` in the middle of a game breaks other things.** It calls the game's command
`flushConsoleScheduler()`, which drops every waiting `schedule()`. A pad that is waiting to recharge, for example, then
stays used up. The author warns in capitals: "WARNING: STOPS ALL SCHEDULE() COMMANDS". To call off one event, use
`Event::Enable(number, false)`.

**On a dedicated server, do not add a long event in `onMissionLoad()`.** From the second map on it runs too early, as
`schedule()` does there. Add it in `onMissionStart()` or later: [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), section 4.

**`flushConsoleScheduler()` in another script stops your events too.** Some maps call it when they end. The numbers
then stay taken until the next `Event::Reset()`.

**The message "Bad boolean in event 3"** means that you used a number whose event is over, or that never was one.
Nothing else happens.

<details>
<summary>Evidence and details</summary>

- What a reset during play drops in the stock libraries, for example [S]: the recharging of pads (`Zen::recharged()`,
  `multiplayerStdLib.cs`), and the timer that makes a flag carrier drop the flag (`carrierDeath()`, `CTFstdLib.cs`).
- The long timer that runs too early was seen with `schedule()` [R, 1.004, 1.003r and 1.000]. The library calls
  `schedule()` inside (line 62), so the same must be expected of its events.
- The message comes from `Event::Play()` (line 137) or `Event::Enable()` (line 83) [C].

</details>

## Credits and sources

EventStdLib is by **Super Powio**; its head gives the copyright year 2004. The downloads page of the Starsiege
Men in Black (M.I.B.) offered it, and it came with Super Powio's Starsiege Tools v3.

Read for this page: `EventStdLib.cs` in full; the M.I.B. downloads page; the announcement of Starsiege Tools v3 (18
November 2005); stock `stdlib.cs`, and the `schedule()` calls of `missionStdLib.cs`, `multiplayerStdLib.cs` and
`CTFstdLib.cs`.

## How we know

This page was read in the scripts; nothing was checked in a running game. Line numbers are those of `EventStdLib.cs`.
The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script; here the library itself |
| [S] | a script that came with the game |
| [R, version] | a run of that version of the game; taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and [`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md) |
| [E, 1.004] | reading that version of the game's program. This is the weakest: doubt it first |

1.003r is the community's 1.003 build of 2021.
