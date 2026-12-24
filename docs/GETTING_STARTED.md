# Getting started: your first Starsiege script

You make a small multiplayer map, start it in the game and see your own script run. After that come the few basics
that every script uses. You need the game and a plain text editor.

**Words used on this page**

| Word | Meaning |
|---|---|
| script | a text file ending in `.cs` that tells the game what to do |
| map, mission | one game on one map: a `.mis` file and a `.cs` file with the same name |
| stock | made by Dynamix and delivered with the game |
| function | a named group of commands, such as `iceSounds()` |
| library | a script full of ready-made functions that other scripts load |
| callback | a function that the game calls for you when something happens |
| console | the game's text window, for messages, errors and typed commands |
| server | the copy of the game that runs the mission and your script |
| join, drop in | a player who joins sits in the wait room; the drop-in brings their vehicle onto the map |
| volume | a `.vol` file: many game files packed into one |

**On this page**

Part 1, your first map:

1. [What a map is made of](#1-what-a-map-is-made-of)
2. [Make your two files](#2-make-your-two-files)
3. [Write the script](#3-write-the-script)
4. [Start your map](#4-start-your-map)
5. [Read an error](#5-read-an-error)
6. [Add something of your own](#6-add-something-of-your-own)
7. [Check the script with a tool](#7-check-the-script-with-a-tool)

Part 2, the basics:

8. [Players and vehicles have different IDs](#8-players-and-vehicles-have-different-ids)
9. [Variables: $global and %local](#9-variables-global-and-local)
10. [Dot-operator variables](#10-dot-operator-variables)
11. [Functions the game calls](#11-functions-the-game-calls)
12. [Loading files: the last definition wins](#12-loading-files-the-last-definition-wins)
13. [Doing something later: schedule()](#13-doing-something-later-schedule)
14. [Small rules that catch everyone](#14-small-rules-that-catch-everyone)

Then: [Where to go next](#15-where-to-go-next) and [How we know](#how-we-know).

## 1. What a map is made of

| File | What it holds |
|---|---|
| `DM_Avalanche.mis` | the objects on the map: buildings, and the drop points where vehicles appear |
| `DM_Avalanche.cs` | the script |
| `DM_Avalanche.ted.vol` | the ground |

All three are in the `Multiplayer` folder inside your Starsiege folder, the one the game is installed in. The letters
before the first `_` name the kind of game: `DM_` is deathmatch (everyone against everyone), `CTF_` is capture the
flag.

**A new map needs only the first two files, with the same new name.** Your `.mis` goes on using the ground of the map
you copied.

**Never change or copy the `.ted.vol`.** If yours differs from the server's by one byte, you cannot join that server.

<details>
<summary>Evidence and details</summary>

- Which file holds what, and that several `.mis` files can share one `.ted.vol`: Orogogus, *An Introduction to Mapping
  and Scripting* [C]. It adds that the `.mis` and `.cs` need to be on the server only, so others can join your map
  without them.
- An unchanged copy of a stock `.mis` under a new name, with a new `.cs`, is listed as a new map [R, 1.004].
- With a `.ted.vol` that differs, the player is shown `Could not verify Terrain` and is back in the menus
  [R, 1.000 server, 1.003r client]. 1.004 says `The server has a different version of the map. ...` [E, 1.004].
- Dynamix's Mission Editor readme copies the `.ted.vol` too, under a new name, but only for a map whose ground is to
  be changed [S]. That is not needed here.
- The ground also uses a file of the planet, `Terrain\*.Sim.vol`, with textures and sky. It is in the game already.

</details>

## 2. Make your two files

1. Open the `Multiplayer` folder.
2. Copy `DM_Avalanche.mis` and paste it in the same folder.
3. Rename the copy to `DM_MyMap.mis`.
4. In your text editor, make a new file and save it in the same folder as `DM_MyMap.cs`.

Two things go wrong here:

- **Save as plain text (ANSI), not as Unicode or UTF-8.** Use an editor such as Notepad, not a word processor. In
  Notepad's "Save as" window you choose this under "Encoding".
- **Look at the full file name.** Windows may hide a second ending, so that your file is really `DM_MyMap.cs.txt`.

<details>
<summary>The other stock scripts, and how to unpack a volume</summary>

You do not need this for your first map.

- The stock maps' scripts are ordinary files in `Multiplayer`: open and read them. In a 1.004 install the libraries
  `multiplayerStdLib.cs`, `DMstdLib.cs` and `CTFstdLib.cs` are there too [S]. In some installs they are inside
  `scripts.vol` instead.
- Other stock scripts, such as `missionStdLib.cs`, are inside `Scripts\scripts.vol` [S].
- Dynamix's patches brought three small programs for volumes: `extract`, `vt` and `vtlist` [S, Mission Editor readme].
  They run in a command prompt. Not known: whether every install has them.
- To unpack one file, copy `extract.exe` and `scripts.vol` into a new folder, open a command prompt there and type:

  ```
  extract scripts.vol missionStdLib.cs
  ```

  This is the form that the program prints as its own usage: `extract <volfile> <filename>`. The readme's example
  leaves the volume's name out; the community guide "Moding Hercs" puts it in, as here [C]. Neither was run for this
  page.
- **Keep unpacked files out of the game's folders** unless you mean to change the game. The game uses an unpacked file
  in place of the one inside the volume [S; R, 1.000 and 1.003r].
- An unpacked file can end in one to three stray bytes. Remove them before you add lines at its end [R, 1.000].
- Files saved as UTF-8 with a mark at the start stop at line 1 with a syntax error. Files saved as UTF-16 (Notepad's
  "Unicode") run nothing and print nothing [R, 1.004, 1.003r and 1.000].

</details>

## 3. Write the script

Type or paste this into `DM_MyMap.cs` and save it:

```
// DM_MyMap.cs
// My first map script, made from Dynamix's DM_Avalanche.cs.

$missionName = "DM_MyMap";
$Console::logMode = 1;          // for testing: keeps the console's text in console.log

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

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
   iceSounds();
}

function onMissionLoad()
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   echo("DM_MyMap: the mission is loaded");
}
```

What the parts do:

| Part | What it does |
|---|---|
| `//` | starts a comment: the game skips the rest of the line |
| `$missionName` | the map's name, shown in the game's rules text |
| `$Console::logMode` | writes the console's text to a file as well |
| `exec("multiplayerStdLib.cs");` | loads the library for all multiplayer maps: repair pads and more |
| `exec("DMstdLib.cs");` | loads the deathmatch library: scoring, death messages, the scoreboard |
| `setDefaultMissionOptions()` | fills in choices on the Create Game screen: deathmatch or teams, which team colours |
| `onMissionStart()` | runs when the first player drops in; here it starts the background sounds of an ice map |
| `onMissionLoad()` | runs when the mission has loaded; here it starts the music |
| `echo()` | prints a line in the console |

Every command ends with `;`. Every `{` needs its `}`.

<details>
<summary>Evidence and details</summary>

- The script is stock `DM_Avalanche.cs` by Chupie Doll & Youth in Asia (Dynamix) [S]. New in it: the name, the first
  comments, the `$Console::logMode` line and the `echo()` line.
- `$missionName` is put into the rules text by `setRules()` in `DMstdLib.cs` [S].
- `setDefaultMissionOptions()` is called by the Create Game screen only. A dedicated server takes these settings from
  its own file [R, 1.004; E, retail 1.000 and 1.004].
- `missionStdLib.cs` has an `onMissionLoad()` too, which writes the mission's start to the mission log. Stock
  `DM_Avalanche.cs` replaces it without copying that line, and so does this script [S].
- `iceSounds()` is a function of stock `missionStdLib.cs`, which the game loads before every map [S]. The same file
  has `marsSounds()`, `venusSounds()` and others. `moonSounds()` is there too, but it plays nothing [S].
- The checker finds nothing to report in this script. The script itself was not run in the game.

</details>

## 4. Start your map

1. Start Starsiege.
2. On the main menu, click the small white mark below the decimal point of the version number. This turns the console
   on.
3. Click **Multiplayer**, then **Create Game**.
4. Pick `DM_MyMap` from the list of missions. **Your script is read at this moment.**
5. Press the `~` key to open the console, and look for errors (section 5). The same key closes it.
6. If there are none, click **Create Server**.
7. In the wait room, choose a vehicle and press **JOIN GAME**.

**How to see that it ran:** open the console again. It should show the line from your `echo()`:

```
DM_MyMap: the mission is loaded
```

The same text is in the file `console.log` in your Starsiege folder. The game adds to this file every time, so the
newest lines are at the end. Take the `$Console::logMode` line out when your map is finished.

### After you change the script

Save the file, go back to the **main menu** and press **Multiplayer** again. Then pick the map again. Going back only
as far as the Create Game screen is not enough. If you are unsure, restart the game.

<details>
<summary>Evidence and details</summary>

- Turning the console on: the M.I.B. Scripting Tutorial, chapter 13, by Com. Sentinal [M.I.B.] [C]. Stock `console.cs`
  turns it off at every start [S]. To have it always on, put `Console::enable(true);` in `autoexec.cs`, in the
  `Scripts` folder [C].
- The button "Create Server" leads to the wait room, and "Join Game" there into the game: the game's Pilot Guide [S].
  "Create Server" is in the lower right: Orogogus [C].
- The script runs as soon as the map is picked [R, 1.004].
- `$Console::logMode = 1;` and `console.log`: [R, 1.004].
- The game knows only the files it has listed. It makes the list at start-up and when you press Multiplayer on the
  main menu; entering Create Game again only refreshes the names shown [R, 1.004].
- A game started this way ends when you leave it. A dedicated server goes on without you:
  [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md).

</details>

## 5. Read an error

Three error lines to know:

| The console says | What it means | What to do |
|---|---|---|
| `DM_MyMap.cs Line: N - SYNTAX ERROR.` | the game cannot read line N | look at line N and the lines just above it |
| `iceSound: Unknown command.` | no function has that name | correct the spelling |
| `exec: invalid script file DM_MyMap.cs.` | the game does not find the file | check name and folder; main menu, Multiplayer again |

A syntax error is a typing mistake that stops the game from reading the script. **It loses the rest of the file.** The
game drops the function that holds the mistake and everything below it. It names only the first error, so mend that
one and look again. The usual causes are a missing `;`, `)` or `}`.

**After `invalid script file`, do not create the server.** The mission loads empty, and the game can freeze.

**Some mistakes print nothing at all.** A misspelt `%local` is simply empty. A callback with a wrong name is never
called. Section 7 helps with those.

<details>
<summary>Evidence and details</summary>

- Try it: delete the `;` after `iceSounds()`, save, and pick the map again. The functions `onMissionStart()` and
  `onMissionLoad()` are then both lost, so there is no line from your `echo()`.
- A syntax error drops the statement it is in and all after it; what stands above still runs [R, 1.003r and 1.000].
- `Unknown command` appears only when the line runs, not when the file loads. The script then goes on
  [R, 1.004, 1.003r and 1.000].
- `invalid script file` and the freeze: [R, 1.004].
- More causes, and what to do about them: [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md).

</details>

## 6. Add something of your own

Now greet each player who joins. The game calls `player::onAdd()` at every join, so that is where the greeting
belongs.

But `DMstdLib.cs` already has a `player::onAdd()`. If you write your own, **yours replaces the whole of the
library's**, and what the library did there is lost. So copy the library's function first, then add your line below
it:

1. Open `DMstdLib.cs`, in the `Multiplayer` folder, and find `function player::onAdd`. If the file is not there, use the
   copy below.
2. Copy the function to the end of `DM_MyMap.cs`.
3. Add your line before the last `}`.

The result, to paste at the end of your file:

```
function player::onAdd(%this)
{
   // copied from DMstdLib.cs
   player::onAddLog(%this);
	
	if($server::TeamPlay == true)
	{
      say(%this,0, *IDMULT_TDM_WELCOME);	      
   }
	else
	{
      say(%this,0, *IDMULT_DM_WELCOME);
   }

   // my addition
   say(%this, 0, "Welcome to my first map!");
}
```

`%this` is the player who joined. `say(%this, 0, "...")` shows a chat line to that player only. With a `0` in the
place of `%this`, everyone sees it.

Start the map again (section 4). The library's own welcome line and yours should both appear in the chat.

<details>
<summary>Evidence and details</summary>

- The function is quoted from stock `DMstdLib.cs` [S]. The two comments and the `say()` line are new.
- `player::onAddLog(%this)` writes the join to the mission log. `*IDMULT_DM_WELCOME` is a text the game keeps under
  that name [S].
- A `DM_` map loads `missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`, then itself. Copy from the last file
  before your map that defines the function. For `player::onAdd()` in this map that is `DMstdLib.cs` [S].
- The tool `cs_read.py` prints which file's function counts: [`READING_SCRIPTS.md`](READING_SCRIPTS.md).
- A `say()` in `player::onAdd()` reached the joining player's chat in the wait room [R, 1.000 server, 1.003r client].
- The changed script passes the checker. This script itself was not run in the game.

</details>

## 7. Check the script with a tool

`cs_lint.py` reads your script and names the lines the game would not understand. It also finds many of the mistakes
that the game never mentions. It changes nothing and does not start the game.

1. Install Python 3 from python.org. On Windows, tick "Add python.exe to PATH" in the installer.
2. Get the `tools` folder of this release and keep its files together.
3. Drag `DM_MyMap.cs` onto `cs_lint.bat`.

Without the `.bat` file: open a command prompt in the `tools` folder, copy your script there and type
`python cs_lint.py DM_MyMap.cs`.

When all is well it prints:

```
1 file(s) checked, 0 with findings
```

With the `;` after `iceSounds()` missing, it prints a line that starts like this:

```
DM_MyMap.cs:24: E syntax error: missing ';' (found '}')
```

**Run it before every start of the game.** A clean result means correct syntax, real names and none of the mistakes
the checker knows. Whether the script does what you want, you see only in the game. The manual is [`CS_LINT.md`](CS_LINT.md).

After a run, `python log_errors.py console.log` lists the errors that the game wrote to its log. Copy `console.log`
into the `tools` folder first, or type its full path.

## 8. Players and vehicles have different IDs

The game knows things by number. **A player ID stands for the player, a vehicle ID for the vehicle.** They are never
the same number. A player has an ID from the join on, but has a vehicle only after dropping in.

Messages go to a player. Healing, moving and damage go to a vehicle. The command
`playerManager::vehicleIdToPlayerNum()` turns a vehicle ID into a player ID.

This example runs when a vehicle enters an area named `missionBoundary`. Such an area is called a trigger. The script
gets the vehicle ID, but the message box needs the player ID:

```
function missionBoundary::trigger::onEnter(%trigger, %vehicleId)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicleId);
   messageBox(%player, "WARNING: You have left the mission area!");
}
```

For a vehicle driven by the computer (an AI) the command gives `0`. So `if(%player != 0)` asks: is this a person?

<details>
<summary>Evidence and details</summary>

- The example is from the M.I.B. Scripting Tutorial, chapter 2, by Com. Sentinal [M.I.B.] [C]. It needs a map that has
  a trigger named `missionBoundary`; `DM_Avalanche` has none of that name.
- While a `messageBox()` is open, the player's throttle keys do not reach the vehicle [R, 1.003r and 1.004]. For news
  during play, use `say()`.
- The other way round: `playerManager::playerNumToVehicleId(%player)`. It gives nothing while the player is in the
  wait room before a first drop-in, and after a death it goes on giving the wreck [R, 1.004 and 1.000].
- Player IDs are 2049 and up; the server is 2048 [R, 1.004]. Vehicle IDs are in the 8000s.
- Buildings, turrets and AI have a vehicle ID too, says the tutorial: anything placed in the mission editor [C].

</details>

## 9. Variables: $global and %local

A variable is a name that holds a value. The sign in front says who can see it:

| Sign | Name | Who can see it | How long it lasts |
|---|---|---|---|
| `$` | global | every script | until the game closes |
| `%` | local | only the function it is in | until that function ends |

```
$my_healAmount = 5000;

function my_heal(%vehicleId)
{
   %amount = $my_healAmount;
   healObject(%vehicleId, %amount);
}
```

- **A global keeps its value when the map changes.** Set it at the start of your map if it must begin at a certain
  value.
- **Give your own names a beginning of their own,** such as `my_`. Otherwise you may replace a library's name by
  accident.
- `@` joins text: `"Kills: " @ %kills`.

<details>
<summary>Evidence and details</summary>

- Globals and locals: the M.I.B. tutorial, chapter 5 [C].
- Globals stay at a mission change: stock `loadMission()` deletes certain callbacks, not globals [S]. Picking a map on
  the Create Game screen does delete the `$server::` ones [E, retail 1.000 and 1.004].
- A variable that was never set is empty text [R, 1.003r and 1.000]. There is no error message for it.
- The example is new, made for this page. It passes the checker and was not run.

</details>

## 10. Dot-operator variables

A dot-operator variable belongs to one player or one vehicle. What it belongs to stands before the dot:

```
%player.kills = 0;
%vehicleId.name = getHudName(%vehicleId);
```

Lines like these stand inside a function, where `%player` or `%vehicleId` has its value. `getHudName()` gives the
name shown for that vehicle.

- One on a **player ID** lasts while that player is on the server.
- One on a **vehicle ID** goes when that vehicle is deleted. The player's next vehicle starts without it.
- `%player.kills` and `%vehicleId.kills` are two different variables.

<details>
<summary>Evidence and details</summary>

- The name and both lines are from the M.I.B. tutorial, chapter 10 [C].
- A player's stay across a mission change too [C; R, 1.000 server, 1.003r client]. To count anew on each map, set them
  back in `onMissionLoad()`.
- The tutorial says a vehicle's are deleted when it is destroyed. In runs the wreck still had them, until it was
  deleted [R, 1.004, 1.003r and 1.000].
- More cases: [`dot-operator-variables.md`](../skills/starsiege-cs-scripting/references/dot-operator-variables.md).

</details>

## 11. Functions the game calls

You write these functions; the game calls them when the thing happens. They are named callbacks:

| Callback | When it runs |
|---|---|
| `onMissionLoad()` | the mission has loaded |
| `onMissionStart()` | the first player drops in |
| `player::onAdd(%player)` | a player joins |
| `vehicle::onAdd(%vehicleId)` | a vehicle arrives on the map, a player's or an AI's |
| `vehicle::onDestroyed(%destroyed, %destroyer)` | a vehicle is destroyed |
| `onMissionEnd()` | the mission ends |

```
function onMissionEnd()
{
   logStandardMissionEnd();     // copied from missionStdLib.cs
   echo("The mission is over.");
}
```

**The name must be exact, with two colons.** `player:onAdd` is never called, and nothing tells you. The names in the
brackets are yours to choose: only their order counts.

**Before you write a callback, look whether a library has it,** and copy it as in section 6. `DMstdLib.cs` has
`player::onAdd()`, `vehicle::onAdd()` and `vehicle::onDestroyed()`, the last with the death messages. In the example
above, the first line is what the library's own `onMissionEnd()` does.

<details>
<summary>Evidence and details</summary>

- `onMissionEnd()` is defined in stock `missionStdLib.cs`. `logStandardMissionEnd()` writes the final scores to the
  mission log [S]. The example passes the checker and was not run.
- Capital letters do not matter in a function's name [R, 1.003r and 1.000].
- `vehicle::onAdd()` runs again at each drop-in after a death [C].
- `%destroyer` can be the destroyed vehicle itself, when nobody had damaged it [S; R, 1.000].
- `vehicle::onAdd()` also runs for every vehicle that a script makes [R, 1.004, 1.003r and 1.000].
- When each part of a map's script runs: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md). All callbacks: [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md).

</details>

## 12. Loading files: the last definition wins

`exec("file.cs");` runs another script at that point, as if its lines stood there. If a function or a `$global` is
defined twice, **the one that runs last counts**, and the game does not warn you:

```
exec("DMstdLib.cs");       // sets $killPoints to 3
$killPoints = 5;           // runs later: 5 is what counts
```

So put your own lines **below** the `exec()` lines. Above them, the library would replace yours.

<details>
<summary>Evidence and details</summary>

- The last definition wins, for functions and globals: [R, 1.003r and 1.000].
- `$killPoints` is the score for a kill in `DMstdLib.cs` [S]. The rules text is made while the library loads, so it
  still says 3 [S].
- Your functions stay on the server when the next map loads. Only the `vehicle::`, `structure::`, `turret::` and
  `trigger::` callbacks and `onSPClientInit()` are deleted [S, `stdlib.cs`]. This is another reason for names of your
  own.
- An unpacked file is used in place of the one inside a volume [S; R, 1.000 and 1.003r].

</details>

## 13. Doing something later: schedule()

`schedule()` runs a line of script after a number of seconds. The line is given as text, with its own `;` inside:

```
schedule("say(0, 1, \"Go!\");", 3);
schedule("healObject(" @ %vehicleId @ ", -50000);", 20);
```

- The first line says "Go!" to everyone after 3 seconds. Inside the text, a quotation mark is written `\"`.
- The second destroys a vehicle after 20 seconds: a negative heal does damage.
- **Never leave a `%local` inside the quotes.** The function has ended by then, so the local is empty. Close the text
  and join the value in with `@`, as the second line does.

<details>
<summary>Evidence and details</summary>

- The second line is from the M.I.B. tutorial, chapter 6 [C]. It calls the joining with `@` concatenation.
- The empty `%local`: [R, 1.003r]. A `$global` may stay inside; it is read when the text runs [R, 1.003r].
- What happens to waiting text when the map changes: [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md), section 3. More forms:
  [`schedule-and-eval.md`](../skills/starsiege-cs-scripting/references/schedule-and-eval.md).

</details>

## 14. Small rules that catch everyone

- **`=` sets, `==` compares.** `$x = 5;` puts 5 into `$x`. `if($x == 5)` asks whether it is 5.
- **Write `if`, `else`, `for`, `while`, `return` and `function` in small letters.** `If` is a syntax error, and the
  rest of the file is lost.
- **Text goes in quotes, on one line.** Numbers need none.
- **Capital letters count when you compare text:** `"guard"` is not `"Guard"`.
- **Write `0.5`, never `.5`.**

```
if(%player == 0)
   return;
```

These two lines leave a function when `%player` is 0. `return` means: stop here.

<details>
<summary>Evidence and details</summary>

- `If` and the lost rest of the file: [R, 1.003r and 1.000].
- Comparing text: [R, 1.004]. When both sides look like numbers they are compared as numbers [R, 1.004].
- `.5`: [E].
- The two lines are a form of stock `DMstdLib.cs`'s `vehicle::onAdd()` [S].
- This language is older than the Torque Script of other games. Many things you may know from there do not exist here:
  [`STARSIEGE_SCRIPTING.md`](STARSIEGE_SCRIPTING.md).

</details>

## 15. Where to go next

| I want to | Read |
|---|---|
| learn more, in a good order | [`LEARNING_PATH.md`](LEARNING_PATH.md) |
| have the rules on one page | [`BASICS.md`](BASICS.md) |
| find out why my script does nothing | [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md) |
| understand someone else's script | [`READING_SCRIPTS.md`](READING_SCRIPTS.md) |
| know what a server does, and when | [`SERVERS_AND_LIFECYCLE.md`](SERVERS_AND_LIFECYCLE.md) |
| add AI opponents | [`AI_PILOTS.md`](AI_PILOTS.md) |
| know what a command does | [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) |
| have a script written from a few settings | [`CS_GEN.md`](CS_GEN.md) |
| learn from a finished game mode | the community mods: [`docs/mods/README.md`](mods/README.md) in the release |
| put a ready game on my server without writing | the libraries: [`libraries/README.md`](../libraries/README.md) in the release |
| do it in the browser, with nothing to install | the browser tools: [`pages/README.md`](../pages/README.md) in the release |
| make a cinematic | [`CINEMATICS.md`](CINEMATICS.md) |
| change a vehicle or a weapon | the data skill: [`skills/starsiege-data-scripts/SKILL.md`](../skills/starsiege-data-scripts/SKILL.md) in the release |
| look up everything else | [`STARSIEGE_SCRIPTING.md`](STARSIEGE_SCRIPTING.md) |

Two habits help most: change one thing at a time, and look at the stock script that already does what you want.

Read the M.I.B. Scripting Tutorial too. Its 13 chapters explain these basics, and this page uses its words. It came
with the MIB map packs.

## How we know

| Tag | Known from |
|---|---|
| none | experienced scripters |
| [S] | the scripts and documents that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

`1.003r` is the community's version of 2021.

The basics follow the M.I.B. Scripting Tutorial by Com. Sentinal [M.I.B.]. The way to make a map from a copy is also
in Orogogus's *An Introduction to Mapping and Scripting*, which uses `DM_Bloody_Brunch`.
