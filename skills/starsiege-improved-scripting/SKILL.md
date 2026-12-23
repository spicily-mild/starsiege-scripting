---
name: starsiege-improved-scripting
description: Write, port or review .cs scripts for Starsiege Improved (SlopSiege), the newer build of Starsiege made from 1.004 - its added commands (String::Replace, getWord, isFunction, Loadout::spawn, dbgPrint, unban), callbacks (server::onChat, onAIStuck, the third argument of vehicle::onAttacked), settings ($Server::startWithoutPlayers, $AI::System, $AI::retreatToPad, $server::ExtraVehicles, $pref::Display::Borderless), files (aitree.txt, datExtra.cs), AIAccess triggers and its new AI, which drives damaged vehicles to repair pads. Use this whenever someone scripts, makes maps or runs a server for "Starsiege Improved", "SlopSiege" or "the improved build", names one of these, wants one script for both the stock game and Improved, asks what of it has been played, or brings a memstar or Nova script to it. It holds only what is different there: load starsiege-cs-scripting with it, and starsiege-ai-pilots or starsiege-data-scripts when needed. Not for a script meant for the stock game alone (1.000 to 1.004).
---

# Scripting for Starsiege Improved

**A script for Improved is still a Starsiege script.** The language, the libraries, the maps and the data files are
those of stock 1.004. Load the skill `starsiege-cs-scripting` first and follow it; this skill holds only what is
different. Where the two disagree, this one is right for Improved and the base skill is right for the stock game.

"The `.cs` skill", "the AI skill" and "the data skill" below are `starsiege-cs-scripting`, `starsiege-ai-pilots` and
`starsiege-data-scripts`.

| You want | Read |
|---|---|
| a text, maths, asking or admin command | `references/new-commands.md` |
| to build a vehicle part by part and spawn it | `references/spawning.md` |
| a setting for a server, a map or the AI | `references/variables.md` |
| a setting for one player: picture, sound, keys, gamepad | `references/player-settings.md` |
| what computer pilots do differently | `references/ai.md` |
| to change their rules: `aitree.txt`, `aiutility.txt` | `references/ai-files.md` |
| a map: pads, open areas for the AI, the mission editor | `references/map-making.md` |
| extra vehicles, flyers for players, night vision, campaign, game types | `references/new-content.md` |
| to find a mistake: error lines, the debugger, limits, crash files | `references/debugging.md` |
| to bring over a script written for memstar or Nova | `references/coming-from-memstar.md` |

## 1. What Improved is, and how sure these facts are

Starsiege Improved is a newer build of the game, made on the base of 1.004. It will probably be released under the name
**SlopSiege**; both names mean the same game here. It adds commands, callbacks and settings, mends faults of the stock
game, and gives computer pilots a new AI. These facts are those of its test build 52; the few from build 54 say so.

Each fact carries one of three words:

- **played**: a person sat at the game and saw this very thing.
- **run**: the game ran by itself, started by a script, and its log showed it. Nobody played.
- **built**: it is in the game, and nobody has watched it work there.

**What a person has seen so far:**

- AI teams made with `Loadout::load`, `set` and `spawn`, in battles watched from a joined client;
- a server that sends and thinks faster, with about 200 AI;
- AI that drive to a repair pad and come back healed (build 41, before the present steering), and the new steering: in open
  battle much better than stock, still confused at pads and buildings;
- long battles without four stock faults: the crash of a copied game folder, the memory box at 200 AI, the memory lost
  by `setPilotId()`, the maths error box that stops the game;
- on the player's machine: full screen without a frame, the wide view, the ground, the textures, the shadows.

**What no person has used yet:** extra vehicles and the extra weapon, flyers flown by hand, night vision, map downloads,
King of the Hill and Swarm, a stop in the debugger, the mission editor's changes, `server::onChat`, the outlines of
buildings on the radar, AI that work their own shield modulator and other parts. Of the 41 text and maths commands only
`isFunction` has been called in the running game.

Say the word when you give someone a fact. Tell them to try a "built" thing alone before a map depends on it. A build
number stands beside a fact where it is known ("build 38 on").

## 2. One script for both games

**The rule: only a new command needs a test. New variables and new callbacks need none.**

| Added thing | On the stock game | So |
|---|---|---|
| a command | prints `NAME: Unknown command.`, gives `False`, the script goes on | ask first, with `isFunction()` |
| a variable | an unused `$global` | just set it |
| a callback | an ordinary function nobody calls | just define it |

A complete example. It asks once, keeps the answer, and has a stock way:

```
// at the top of the map's .cs, outside any function
if ($my_hasReplace == "")
   $my_hasReplace = isFunction("String::Replace");

// a player's name with spaces in place of underscores
function my_niceName(%player)
{
   %name = getName(%player);
   if ($my_hasReplace)
      return String::Replace(%name, "_", " ");    // Improved
   return %name;                                  // stock: the name as it is
}

function onMissionStart()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      say(%player, 1, "Welcome, " @ my_niceName(%player) @ "!");
   }
}
```

Why it is written this way:

- **`isFunction()` is itself one of the added commands.** On stock the question prints one line,
  `isFunction: Unknown command.`, and gives `False`, so the stock way is taken. That line is expected.
- **Store the answer.** Stock prints the line at every question. The stored text is `true` or `False`, never empty,
  so each name is asked once until the game is closed. Test it with `if ($my_hasReplace)` or `if (!$my_hasReplace)`.
- **Ask for the command you are about to call,** by its bare name, without `()`. Memstar has an `isFunction` too, so
  "is `isFunction` there" does not mean Improved. To ask for Improved's own part, use a name memstar lacks:
  `isFunction("SSX::version")`, or `isFunction("Loadout::load")` for the vehicle commands.
- **`$version` is no help:** Improved prints `V 001.004r`, as stock does (run).
- **Put the test into the function that makes the call.** The checker does not look from one function into another.
- **Test before you compare.** An unguarded call goes the wrong way on stock without a stop, because `False` counts as
  0: `String::findSubStr(%a, %b) != -1` reads "found", and `String::Compare(%a, %b) == 0` reads "equal".

A stand-in for a missing command, so that the rest of the script calls one name: `references/new-commands.md`, section 1.

**If the stock game can do the job, write the stock way for both games:** `strlen()` rather than `String::len()`,
`floor(%x + 0.5)` rather than `round()` for a number of zero or more.

How sure: the form is a proposal, in no script of the corpus. Its parts were run: on stock 1.004 what an unknown name
returns and how `if` reads it, on Improved `isFunction`.

## 3. Who needs Improved for what

**A command, callback or setting works only on the machine whose game has it.**

| Needs Improved on | What |
|---|---|
| the server only | the AI, `Loadout::` and `Spawn::`, `server::onChat`, `onAIStuck`, `%type` in `onAttacked`, bans, all `$Server::` and `$AI::` settings, flyers for players |
| the player's machine only | picture, window, sound, keys, night vision; new commands in that player's own scripts |
| both | the full packet rate; extra vehicles; map downloads; your own `remote` function that uses a new command |

- **Stock players can join an Improved server, and Improved players a stock server.** Each was run with 200 AI for 225
  seconds, with no bad packet and no lost connection. One setting changes that: with `$server::ExtraVehicles` on, stock
  players are turned away.
- So a client script you send to stock players must stay a stock script, even when your server is Improved.
- An Improved player on a stock server meets the stock AI: AI runs on the server.

## 4. The new commands

| Group | Commands | Sure |
|---|---|---|
| find | `String::findSubStr`, `String::starts`, `String::ends` | built |
| cut out | `String::getSubStr`, `String::left`, `String::right`, `String::char`, `String::trim` | built |
| split | `String::explode`, `getWord` | built |
| change, build | `String::Replace`, `String::insert`, `String::toupper`, `String::tolower`, `sprintf`, padding | built |
| compare | `String::Compare`, `String::ICompare`, `String::NCompare`, `String::empty` | built |
| maths | `round`, `trunc`, `fmod`, `pow`, `sin`, `cos`, `tan` | built |
| ask | `isFunction` | run |
| convert | `isNumeric`, `chr`, `ord`, `int2hex`, `flt2hex` | built |
| vehicles | ten `Loadout::`, five `Spawn::` commands | played or run |
| testing | `dbgPrint`, `dbgWatch`, `dbgPrintCall`, `dbgBreak` and more | run |
| server admin | `listBans`, `unban` / `getPlayerAddress`, `playerListEx` | run / built |

- **Positions and words are counted from 0.** "Not found" is `-1`, which is true in an `if`: always compare with `-1`.
- **`sin`, `cos` and `tan` take radians.** Community functions of the same names take degrees.
- **Your own function with one of these names replaces the command,** for every script and in later maps too. Give your
  functions a prefix (the `.cs` skill, section 1.2).

**A vehicle with the parts you choose,** on the server:

```
function my_makeGuard(%x, %y)
{
   if (!Loadout::new("my_guard", 5))            // 5 = Basilisk, with its default parts
      return 0;
   Loadout::set("my_guard", "engine", 101);
   Loadout::set("my_guard", "weapon3", 102);
   Loadout::set("my_guard", "team", 3);         // 1 yellow, 2 blue, 3 red, 4 purple
   Loadout::set("my_guard", "pilot", 28);       // a Pilot block of the map's own
   if (!Loadout::check("my_guard"))             // prints one line for each fault
      return 0;
   %v = Loadout::spawn("my_guard", "Guard1", %x, %y, getTerrainHeight(%x, %y) + 5, 90);
   if (%v)
      addToSet("MissionGroup", %v);
   return %v;                                   // give orders a second later
}
```

The record is an order form, not a vehicle; `Loadout::spawn` makes the vehicle. A part that does not fit is refused: the
old one stays, and `Loadout::check` finds no fault. To have no vehicle then, test the answer of that `Loadout::set`.
Every field and command: `references/spawning.md`.

## 5. New callbacks

No test is needed: stock never calls the first two, and calls the third with two arguments.

**`server::onChat(%sender, %recipient, %text)`** (built): the server calls it for each chat text that a player sends.
Return `false` to drop the text, `true` to let it through.

```
function server::onChat(%sender, %recipient, %text)
{
   if (%sender.my_muted)
      return false;                 // dropped: nobody sees it
   return true;                     // always end with an explicit return
}

function my_mute(%player, %on)      // my_mute(2049, true); from the console or an admin script
{
   if (%on)
      %player.my_muted = true;
   else
      %player.my_muted = "";
}

function onMissionEnd()             // the mute ends with this map
{
   logStandardMissionEnd();         // left over from missionStdLib.cs
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      my_mute(playerManager::getPlayerNum(%i), false);
}
```

- **`%sender`** is the player's number, and on Improved it can be trusted.
- **`%recipient`** is 0 or 15 for everybody, another number below 16 for teams, or one player's number.
- **`%text`** can be empty: quick chat. A long message arrives in pieces, each a call of its own.
- `false` or `0` drops the text. Every other answer lets it through, the empty one too.
- `say()` from a script does not call it, so a `say()` inside it is safe.
- **The function and the marks on the players outlive the map.** So this map clears its marks when it ends.
- **A mark in an array** (`$mute[%player]`) has to be cleared in `player::onRemove`: after a kick the next player who
  joins can get the same number at once.

**`onAIStuck(%vehicleId)`** (run): called once for an AI vehicle that has made no progress for about 15 seconds, after
it has tried to free itself. Give it a new order there, or move it with `setPosition()`. The example: `references/ai.md`,
section 6.

**`vehicle::onAttacked(%this, %attacker, %type)`** (run, build 37 on): `%type` is `0` for a weapon, `1` for a
collision. Use it to leave out bumps:

```
function vehicle::onAttacked(%this, %attacker, %type)
{
   // first the lines of the last definition on the map's chain (the .cs skill, section 2.2)

   // added: count shots, not bumps
   if (%type == 1)
      return;                       // Improved: a collision
   if (%this != %attacker)          // a vehicle can be named as its own attacker (handlers.md)
      %attacker.my_hits++;
}
```

- **The test stands below the copied lines.** Above them its `return` would switch off what the library does for a bump
  too, such as the penalty for hitting team mates.
- **Test for `%type == 1`, a collision for sure.** `%type == 0` proves nothing: an empty value equals 0 too. It is empty
  on stock, and on Improved in one case: a call for a hostile vehicle close to a damaged one, with no hit behind it.
- `turret::onAttacked` and `structure::onAttacked` get `%type` too. Buildings with rooms (interiors) do not.
- A handler with two parameters works as before. One blast can still call it several times.

**`onMissionStart(%id)` can get 0** when the server starts the mission with nobody joined: section 7.

## 6. What is different for AI

The rules for scripts; everything else is in `references/ai.md`.

- **The new AI is on by default.** `$AI::System = 0;` in the server file switches its main part off (played).
- **A damaged AI may leave its place for a repair pad, even under an order.** There are two ways it comes to that:
  - with no order, its rules send it: below 30 % health to a repair pad, below a quarter of its ammunition to an
    ammunition pad (run);
  - when it decides by itself to flee, it tries a pad first, whatever your order says (run).
- **So an order alone does not keep every sentry off the pads.** This does (built: by the code, no run compared it):

  ```
  $AI::retreatToPad = 0;                         // server file: an AI that flees no longer drives to a pad
  order(%v, Guard, "MissionGroup/NavAlpha");     // map: a second after it was made, and again after each Clear
  ```

  One that can no longer fire may still run to cover (`references/ai.md`, section 5).

- **No AI at the pads at all:** set `$AI::Tree = 0;` and `$AI::retreatToPad = 0;` in the server file. The first ends
  the rules, the guarding of the own flag among them; how to end only the pad rules: `references/ai.md`, section 2.
- **`Clear` is not "stay here".** 30 seconds after `Clear` or `Retreat` the rules may act.
- **A `Guard` or `Formation` order given while the AI is on its way to a pad waits** until the visit is over.
  `Clear`, `Attack` and `HoldPosition` win at once (built).
- **AI work their own shield modulator, capacitors, jammer and thermal diffuser** (run, build 54 on). The first
  `postAction()` of your script for such a part takes that part from the AI for the rest of that vehicle's life (built).
  So the stock loop for the shield can stay, and is no longer needed (`references/ai.md`, section 5).
- **Pads are found by the name or script class of their trigger:** it ends in `Heal`, `Ammo` or `Zen`.
- **AI that stand still or push at walls in a city:** try `$AI::Move = 0;` in the server file (`references/ai.md`,
  section 6).
- **Give every AI a pilot whose block is loaded, and write all ten fields,** `skill`, `accuracy` and `aggressiveness`
  from 0.0 to 1.0. Above 1.0 the new AI reads 1.0 (built).

## 7. Server settings

All of them, with defaults: `references/variables.md`. Put them in the server file; on a stock server they do nothing.

**Run the AI with nobody joined** (run). On stock, AI stand still until the first player drops in. Here the server can
start the mission by itself:

```
// in Server_MyBattle.cs
$server::DropInProgress = true;          // needed
$Server::startWithoutPlayers = 5;        // seconds after the map has loaded; 0 or not set: as stock
```

The game gives `onMissionStart()` the ID of the player whose drop-in starts the mission (read in the code). Here it gives
**0**, so a map that uses the argument tests it first:

```
function onMissionStart(%player)
{
   if (%player)
      say(%player, 1, "You are the first one here.");
   else
      echo("started with nobody joined");
   // what the map does for everybody follows here
}
```

- A player who joins later does not start the mission again (built). What a map does for each player belongs in
  `player::onAdd` and `vehicle::onAdd`.
- Calling `onMissionStart(0)` from a script does not start the AI, here or on stock.
- An AI still takes up a fight only when an enemy comes within its `activateDist`.

**The same dice again** (run, build 38 on). `$Game::randomSeed = 7;` starts all random numbers from the same place:

```
$Game::randomSeed = 7;           // the first line of the map's .cs, outside any function: from the load on

function my_scene()
{
   $Game::randomSeed = 8;        // set again later: the numbers start anew here
   // the scene follows
}
```

- In the server file it is lost: every map load sets it back to 0 before the map's script runs.
- It fixes the dice, not the game. Frame timing, the network and the players still differ, and some effects, beams and
  turrets are not covered. Two runs of 15 minutes with 192 AI and one seed ended with 379 and 460 kills.

**Off by default, for a host to switch on:** extra vehicles, one extra weapon, flyers flown by hand, campaign pilots, AI on
the scoreboard. What each does and who can still join: `references/variables.md`, section 1. Map download
(`$server::MapDownload`) is still in work: do not build on it.

**What acts without any setting:**

- **Packets:** an Improved server offers 60 packets a second (played). An old file's `$pref::PacketRate = 30;` no longer
  limits it. A stock player still needs the two packet lines in his own `autoexec.cs` (`references/variables.md`,
  section 2).
- **`remoteEval` has a rate limit,** 100 calls a second from one client (built). A client script that sends a long list
  spreads it with `schedule()`.
- **Bans last beyond a restart** and hit everybody behind the same address: `references/new-commands.md`, section 5.

## 8. Stock advice: what no longer holds, and what still does

### No longer holds on Improved

A script for both games keeps the stock advice.

| Stock advice | On Improved |
|---|---|
| AI wait for the first drop-in | not with `$Server::startWithoutPlayers` (run) |
| no search, split, rounding or sine | there are commands: section 4 (built) |
| no seed can be set | `$Game::randomSeed` (run) |
| no server script sees chat | `server::onChat` (built) |
| a bump cannot be told from a shot | `%type` (run) |
| a ban ends with the server and holds for one address and port | it is kept (run), and the port does not count (built) |
| `setPilotId()` leaks at each call | mended (played) |
| a missing `Pilot` field is random | gets a default, build 36 on (built) |
| a copied game folder crashes after 4 to 7 minutes | it does not (played); one `regOk:` line says so |
| stay below 200 nested calls | the limit is 1000, with an error line and no crash (run) |
| `eval()` text with a syntax error under 950 letters | longer ones are safe, build 49 on (run) |
| `order()` after a held AI's target was deleted can crash | mended (played) |
| `getTeam()`, `getObjectId()` and twelve more are unsafe on a joined client | they answer "not found" (built) |
| `kick()` or `ban()` of the leaving player in `player::onRemove` can crash | it does not, build 43 on; the ban is kept (built) |
| one `scanXWrite()` a session | any number, build 52 on (run) |
| AI do not work a shield modulator; a script posts the tracking in a loop | they do it themselves, build 54 on (run) |
| about 30 AI are the limit | about 200 were played: `references/ai.md`, section 7 |

More faults that are mended, with their limits: `references/debugging.md`, sections 4 to 6.

### Still holds: do not drop these

- **Every vehicle a script makes** goes into `MissionGroup` or is deleted. One from `newObject()` starts at 0,0,0: place
  it. `Loadout::spawn` and `Spawn::vehicle` take the place themselves. Order it a second later.
- **Pilot ids 1 to 15** give no pilot in multiplayer, unless the host sets `$server::CampaignPilots`.
- **A posted 0 or fraction** is written `"-0"`, `"+0.5"` (`.cs` skill, section 7).
- **No long `schedule()` in `onMissionLoad()`** on a dedicated server: the clock still jumps after a load. Start long
  timers in `onMissionStart()`.
- **A function never schedules itself with 0 seconds:** the game hangs. Use 0.1 or more.
- **No command changes the parts of a player's vehicle in play.** For an AI vehicle `Loadout::replace` puts a new one in
  its place.
- **No `kick()` or `ban()` of another player in `player::onRemove`:** the wrong player can be hit. Use
  `schedule("kick(" @ %other @ ");", 1);`.
- **Every player's client can call every `remote` function with any values.** Only the first value, the caller, is
  true.
- **Both texts in every news block** of a campaign; `record()` before joining; the base skills' advice on a campaign on a
  dedicated server and on `CampaignLoad()`.

## 9. The checker, and finding a mistake

Use the `.cs` skill's checker with the target `improved`:

```text
python -I <the .cs skill>/scripts/cs_lint.py mymap.cs --exe improved     a script for Improved
python -I <the .cs skill>/scripts/cs_lint.py mymap.cs                    the same script for the stock game
```

- **A script for both games must pass both lines.** Without `--exe improved` an unguarded new command is reported, and
  one behind the `isFunction()` test is not.
- The checker takes the new names from this skill's `scripts/improved_names.csv`. It finds the file when the two skill
  folders lie side by side. If it says that the file was not found, copy it beside `cs_lint.py`.
- **A misspelt variable is no error,** in the checker or in the game: look it up in `references/variables.md` or
  `references/player-settings.md`.
- **It does not see:** a bare `if (String::findSubStr(...))`, or degrees given to `sin()`. A name spelt wrong inside
  `isFunction("...")` shows only in the second line above, as an unguarded `isFunction`.

**In the game an error line says where it happened** (run):
`noSuchFunction: Unknown command. (in my_errC, my_test.cs:10)`. To see a value while the game runs, without a change to
the script, type in the console (run, build 50 on):

```
dbgPrint("my_test.cs", 13, "%c");        // shows %c each time line 13 is about to run
dbgClear(all);                           // ends all such requests
```

Everything else about it, the stops included: `references/debugging.md`.

## 10. Not known yet

Say so when a task touches one of these, and do not guess.

- The final name (probably SlopSiege) and version number of the release.
- Whether a stock client sees vehicles from `Loadout::spawn` as it should. By the code it does.
- Whether campaign missions can be started without players.
- What `listBans()` and `playerListEx()` return. Both print.
- Why a server with the new AI crashed twice after 3 to 15 minutes. `$AI::System = 0;` does not use that code.
- More, by subject, at the end of each file in `references/`.
