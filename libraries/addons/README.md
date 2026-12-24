# Add-ons: several small features on one server, and a practice switch

**Not yet played in the game; tried in a simulation of the script.**

Usually only one script can listen when a player joins or a vehicle is destroyed: the last one loaded replaces the
others. `addonsLib.cs` is a list that small features sign up on. All of them are told, and no map has to be changed.

Two ready add-ons come with it.

## What the players see

**Practice** (`addonPractice.cs`), on any map:

- Shut the vehicle down and power it up again: you are back at your mark, repaired and reloaded. The key is the one
  that switches the reactor off and on, Numpad Enter in the game's standard keys.
- A stopwatch on the screen starts anew, and a line tells how long you were away.
- Stay shut down for 10 seconds, and the mark is where you stand.
- The first mark is where you stand a few seconds after you drop in. It stays yours after a death, until the map changes.

**In a row** (`addonStreaks.cs`): "Ann: 3 in a row." comes at 3, 5 and 10 enemies destroyed without a loss of your own.
Who ends such a row is named, and at the end of the mission the longest one (with `addonsServer.cs`: as the next map
begins to load). It gives no points.

## Who can play

- Practice works alone, with two people or with eight, with computer vehicles or without. Any vehicle will do; in a
  flyer, land before you shut down.
- "In a row" needs two people. Computer vehicles count only if you switch that on.
- Only the server needs the files. Players download nothing and set no keys.
- Practice is not for a match: repair is free for everybody, and kills still count on the board.

## The files

| File | What it is |
|---|---|
| `addonsLib.cs` | the list itself; always needed |
| `addonPractice.cs`, `addonStreaks.cs` | the two add-ons; take one or both |
| `addonsServer.cs` | runs them on every map of a dedicated server |
| `DM_Addons.cs` | an example map with both |

All go into the folder `multiplayer` of the game.

## On every map of a dedicated server

1. Copy the first four files into `multiplayer`.
2. Open `addonsServer.cs` in Notepad. Put `//` before the line of an add-on you do not want.
3. Copy your server file under a new name, for example `Server_TDM.cs` as `Server_TDM_Addons.cs`.
4. Write as the last line of the copy: `exec("addonsServer.cs");`
5. Start the server with the copy.

**To undo it:** start the server with your old server file.

## As one map, also for Create Game

1. Copy all five `.cs` files into `multiplayer`.
2. Copy `multiplayer\DM_Avalanche.mis` as `multiplayer\DM_Addons.mis`. Do not change it.
3. Go to the main menu, choose Multiplayer again and pick `DM_Addons`.

**To undo it:** delete the six files.

## Settings

Each stands near the top of its file. For the server way, write a changed value into `ado_serverLoad()` in
`addonsServer.cs`, below the add-ons. In a map, write it below the `exec` lines.

| Setting | Now | What it does |
|---|---|---|
| `$ado_practiceOn` | `true` | practice is on when a map starts |
| `$ado_practiceHold` | `10` | seconds to stay shut down until the mark moves; whole seconds, 3 or more |
| `$ado_streakAI` | `false` | `true`: computer vehicles count too |
| `$ado_streakFrom` | `3` | the shortest row that is told, 2 or more |
| `$ado_every` | `2` | seconds between two looks at the players, where the map itself tells nothing; 1 or more |

**The switch while you play**, in the server's console: `ado_practice(false);` and `ado_practice(true);`. At the next map
it is as `$ado_practiceOn` says.

## On which maps it works

| What is told | Where |
|---|---|
| joined, left, dropped in, map loaded, mission start and end | every map, up to 2 seconds late |
| who destroyed whom, computer vehicles too | maps whose `vehicle::onDestroyed()` calls `vehicle::onDestroyedLog()` |

The second line holds for every stock map but `Starsiege_Football`, and for 958 of 1382 maps we looked through.

- **Many maps with functions of their own are among them,** because their authors kept that line of the stock script.
- **On the others** (most race maps, for example) a player's own loss is seen, but not who did it, and nothing of
  computer vehicles. Practice works there all the same. "In a row" stays silent.
- **Where shutting down already means something,** the two mix. On a repair pad, stay down for 10 seconds or you jump away
  when you power up. `CTF_Circular_Logic` and maps where you capture a base by shutting down are not good for
  practice.
- **Not together with the match files** (`matchReadyLib.cs`, `matchRoundsLib.cs`): there shutting down means "I am ready", and both
  use the second clock. On a server that runs the add-ons on every map, write below the add-ons in `ado_serverLoad()`:
  `if ($mtm_readyFor == $server::Mission || $mtm_roundFor == $server::Mission) $ado_practiceOn = false;`
- **The rescue and data post libraries** use the second clock too: practice off there. On the siege and targets maps
  its free repairs spoil the game.
- With a flag of the stock game you cannot jump. What other modes let you carry (a ball, a bomb) goes with you.

## In a map of your own

1. Below the `exec` of the stock libraries write `exec("addonsLib.cs");` and one `exec` line for each add-on.
2. As the last line of your `onMissionLoad()` write `ado_onLoad();`
3. As the last line of your `onMissionStart()` write `ado_watch();`
4. In your `onMissionEnd()` write `ado_onEnd();` after `logStandardMissionEnd();`

If your map has no `onMissionStart()` or `onMissionEnd()`, write one with the lines named here.
In a map that execs `CTFstdLib.cs`, the first line of such an `onMissionStart()` must be `initGlobalVars();`, as in that library:
without it the flags do not work.

That is all. From the first drop-in on, `ado_watch()` looks at the players every 2 seconds. If you want everything told at once, put one line into each
callback instead, as `DM_Addons.cs` does; the head of `addonsLib.cs` has the list.

**Beside another library:** leave its lines as they are and add these. Nothing here defines a callback such as
`vehicle::onDestroyed()`, except `vehicle::onDestroyedLog()`. If the other library has one of those too, load it after
this one and write `ado_onDestroyed(%destroyed, %destroyer);` as its last line.

## Writing an add-on

An add-on is a file with a function and a line that signs it up:

```
ado_add("joined", "my_joined");

function my_joined(%player)
{
   say(%player, 1, "Hello, " @ getName(%player) @ "!");
}
```

The events are `loaded`, `started`, `joined`, `left`, `spawned`, `destroyed` and `over`. What each one gives your function
stands in the head of `addonsLib.cs`.

## What is not known

- How long the game still counts a vehicle as shut down while it powers up. If a short stop moves your mark instead of
  taking you back, raise `$ado_practiceHold`.
- How a jump over a long way looks on the player's screen, whether he always lands on his feet, and
  what happens if somebody stands on his mark.
- Whether a vehicle that an EMP weapon has put out counts as shut down.
- Whether the stopwatch looks right on the screen. It uses the second of the three timers there.

## Where the ideas come from

- The list: `Event::Attach()` in scripts for Tribes, and MiniMod for Tribes.
- Practice: the practice mode of Classic for Tribes 2.
- A line kept for one more script is in Harvest, NASHERC and Rock's Server Admin Package for Starsiege.
- The eight repairs in a row are Rock's.

No file, code or text of another game was used.
