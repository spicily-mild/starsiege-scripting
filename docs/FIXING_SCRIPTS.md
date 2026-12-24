# Fixing a Starsiege script that misbehaves

What to do when a `.cs` file "does nothing" or does the wrong thing. Start with the five steps in section 1, then look
up your fault in section 2.

**Words used on this page**

| Word | Meaning |
|---|---|
| script | a text file ending in `.cs` that tells the game what to do |
| console | the window where the game prints its messages. The `~` key opens it |
| function | a named piece of script, written `function myName() { ... }` |
| command | a function built into the game, such as `say()` |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| `$global` | a variable that every script can see. It keeps its value |
| `%local` | a variable of one function, gone when that function ends |
| library | a script of ready-made functions that maps load, such as `DMstdLib.cs` for deathmatch |
| map | two files of one name: the `.mis` (mission file) holds the objects, the `.cs` is the script |
| volume | a `.vol` file: many game files packed into one. A file outside it is called loose |
| player ID, vehicle ID | two different numbers: the person's and their vehicle's |
| dot-operator variable | a value kept on an ID, written with a dot: `%player.numKills` |
| AI | a vehicle driven by the computer |

**On this page**

1. [The first five minutes](#1-the-first-five-minutes)
2. [What the game does with a mistake (mostly: nothing you can see)](#2-what-the-game-does-with-a-mistake-mostly-nothing-you-can-see)
3. [Narrowing a fault down](#3-narrowing-a-fault-down)
4. [Getting more into the log](#4-getting-more-into-the-log)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read: sources, test conditions and rare cases.

## 1. The first five minutes

1. **Run the checker.** `cs_lint.py` reads your script and lists its mistakes by line. It does not start the game.

   ```
   python3 -I tools/cs_lint.py file.cs
   python3 -I tools/cs_lint.py file.cs --mis map.mis
   ```

   The second line also checks the paths of map objects (`MissionGroup/...`) against the mission file.
   Fix every line marked `E` first. One syntax error removes the statement it is in **and everything after it in the
   file**. How to get and run the checker: [`CS_LINT.md`](CS_LINT.md). On Windows you can also drag your file onto `cs_lint.bat`.

2. **Look in the game's console.**

   1. On the main menu, click the small white mark under the decimal point of the version number. This enables the
      console.
   2. Go to Multiplayer, then Create Game, and pick your map. **The map's `.cs` runs the moment you pick it.**
   3. Press `~`. A broken line shows as `<file> Line: N - SYNTAX ERROR.`, where N is the line number.

3. **Keep the console text.** Put this line at the top of your map script. Everything the console prints from then on
   is also written to `console.log` in the game folder.

   ```
   $Console::logMode = 1;
   ```

4. **After you change a file while the game runs,** go back to the main menu and press Multiplayer again. Going back
   into Create Game is not enough: it only refreshes the list.

   **Do not start the server if the console says `exec: invalid script file <name>.`** The game cannot read that
   file. The mission loads empty and the game can freeze.

5. **Look a command up before you blame it.** [`corpus-usage.md`](../skills/starsiege-cs-scripting/references/corpus-usage.md) has a card for each command. It shows how Dynamix and
   the community call it.

<details>
<summary>Evidence and details</summary>

- A syntax error drops the rest of the file: [R, 1.003r and 1.000].
- The white mark on the main menu: Console Basics, Gen. Raven [M.I.B.] [C].
- The other way to enable the console is `Console::enable(true);` in `autoexec.cs`. The stock `console.cs` calls
  `Console::enable(false);` at start-up, and `true` only for a command-line server [S].
- The map's `.cs` runs when the map is picked: [R, 1.004]. Reading the syntax error there: M.I.B. tutorial, ch. 13 [C].
- `$Console::logMode = 1;` writes to `console.log`: [R, 1.004]. At the top of a map script it logs from the moment the
  map is picked.
- To log from the first moment of start-up, put the line at the top of a loose copy of `console.cs` in the launch
  folder. A loose `.cs` overrides the one in the volume.
- Pressing Multiplayer again, and what `exec: invalid script file <name>.` leads to: [R, 1.004].
- [`corpus-usage.md`](../skills/starsiege-cs-scripting/references/corpus-usage.md) is in the `references` folder of the skill `starsiege-cs-scripting`.

</details>

## 2. What the game does with a mistake (mostly: nothing you can see)

The game seldom tells you about a mistake. Find what you see here first:

| What you see | Where to look |
|---|---|
| `SYNTAX ERROR` in the console, or functions late in the file never work | [The rest of the file is gone](#the-rest-of-the-file-is-gone) |
| `Unknown command` or `Unknown class` in the console | [A name is wrong](#a-name-is-wrong) |
| a function never runs, and no message | [A name is wrong](#a-name-is-wrong) |
| a value is empty, or an `if` goes the wrong way | [A value is wrong or empty](#a-value-is-wrong-or-empty) |
| a line has no effect, and no message | [Lines that load and do not do their job](#lines-that-load-and-do-not-do-their-job) |
| death messages, scoring or pads stopped | [Your function replaced another one](#your-function-replaced-another-one) |
| the wrong player is named or gets the kill | [Players, vehicles and AI](#players-vehicles-and-ai) |
| the game hangs, or AI get slower and slower | [Other faults](#other-faults) |

### The rest of the file is gone

Each of these is a syntax error. **The game drops that statement and everything below it in the file.**

| Mistake | Wrong | Right |
|---|---|---|
| a missing `;` | `%vehicle = $lastDrop` | `%vehicle = $lastDrop;` |
| a missing bracket or parenthesis | `return(newObject(%objname,Tank,138);` | `return(newObject(%objname,Tank,138));` |
| a comma before the last `)` | `say(0, 1, "hello", );` | `say(0, 1, "hello");` |
| two semicolons | `echo("hello");;` | `echo("hello");` |
| a `;` straight after an `if` | `if (%x);` | `if (%x)` |
| a `{ }` block outside any function | a body whose `function` line is commented out | comment out the body too |
| a `"` inside a text | `say(0, 1, "Welcome to "The_Islands"!");` | `say(0, 1, "Welcome to \"The_Islands\"!");` |
| a `\"` outside a text | `say(0, 0, \"Estri is dead.\");` | `say(0, 0, "Estri is dead.");` |
| a note without `//`, or its second line | `within 150 meters of here` | `// within 150 meters of here` |
| a space in a function's name | `function my pad::trigger::onEnter(%t, %v)` | letters, digits, `_` and `:` only |

A `\"` often stays behind when a line is taken out of `schedule()` text.

<details>
<summary>Evidence and details</summary>

- The missing bracket is line 3 of `Bike.cs` of InstantAI ([OF] Pincushion): `return(newObject(%objname,Tank,138);` [C].
- A comma before a call's `)`, a `;;`, `if (...);` and a `{ }` block left at file scope: [R, 1.003r and 1.000].
- The missing `;` is line 448 of `HaS_BridgesSS.cs` (ShatteredStar): every `allowVehicle()` and `allowWeapon()` line of
  the map stands below it and is lost [C; the checker reports this and the next four; not run].
- The quote inside a text: `The_Islands.cs` line 36 ({VTTK}Zoltar~/-|-|~), which loses `onMissionStart()`. The `\"`
  outside one: `GhostTown.cs` line 254. The note: `Complexity.cs` line 104 (Maj. DarkRaven [M.I.B.]). The space:
  `DM_Ship(2).cs` line 149, `function nothing here::trigger::onContact(...)` [C].
- A real comma case: community `FlyerPack` (M.I.B. downloads), `datFlyer_kn_bans.cs` line 95,
  `defaultMountables( 100 , 200, 802, 926, 412, 0, );` [C].
- A real block case: stock `cin_CE.cs` line 106, a body whose `function` line is commented out [S].

</details>

### A name is wrong

| Mistake | What happens |
|---|---|
| a command name misspelt | the console prints `Unknown command`, the call returns `False`, and the script carries on |
| a callback name wrong | it is never called, and there is no message |
| a command written without brackets | the console prints `Unknown class echo` (for `echo`), and the file goes on |

- **A callback needs two colons in each place.** `patrolA::vehicle:onAttacked` never runs, because its second pair has
  only one. The right name is `patrolA::vehicle::onAttacked`.
- **A callback with a script class or a name in front still needs the game's word for the kind of thing:** `vehicle`,
  `structure`, `turret` or `trigger`. A building is a `structure`: `reactor::building::onDestroyed` never runs,
  `reactor::structure::onDestroyed` does.
- **After you rename a function, search for the old name inside `schedule()` texts too.** The game reports it only when
  the text runs, and the checker does not see a name in a text joined with `@`.
- **Capitals do not matter.** `PLAYer::OnADd` is the same as `player::onAdd`.
- **Every command needs its brackets.** Write `echo("hello");`, not `echo hello;`.

<details>
<summary>Evidence and details</summary>

- A misspelt command: stock `HA2.cs` line 461 calls `iSafe(` for `isSafe(` [S].
- The one-colon callback, `patrolA::vehicle:onAttacked`, is in stock `HA1.cs`, line 605 [S].
- A wrong kind: `freact::building::ondestroyed` (`DM_NightStalker.cs`, Maj. DarkRaven [M.I.B.]), so the reactor's blast
  never comes; `Scrap::struture::onDestroyed` (`Harvest_StdLib_26.cs`, ][)ull WR) [C, read; not run].
- An old name in a text: `GSE_libMultiplayer.cs` (Mercurial, ShatteredStar) schedules `"QSMP::tagFollow("@%v@");"`
  from `QSMP::scanTagFollow()`; no file defines that name, so its marker moves once [C, read; not run].
- `echo hello;` declares an object of the class `echo`, which does not exist: `Unknown class echo` [R, 1.003r and
  1.000]. The checker warns about it.

</details>

### A value is wrong or empty

**A misspelt variable reads as empty text.** So does a parameter that you use under another name. In this function the
names in the first line are the ones to use. You may choose any names, but their order is what counts:

```
function vehicle::onAttacked(%attacked, %attacker)
{
   echo(getHUDName(%attacker) @ " hit " @ getHUDName(%attacked));
}
```

(It is an example of names. In a real map it may replace a library's function: see
[below](#your-function-replaced-another-one).)

**A wrong symbol or a misspelt key makes another variable, too.** `$howMany` is not `%howMany`,
`$allow["Metagan"]` is not `$allow["Metagen"]`, and `objective2` without its `$` is only a word. Look for this first when
a function that schedules itself never stops: its test may read a variable that nothing sets.

**`=` sets a value, `==` compares.** `if (%x = 5)` puts 5 into `%x`, and the condition is then that 5. Write
`if (%x == 5)`.

**Put `{ }` round everything an `if` is for.** Without them an `if` covers one statement only, however the lines are
laid out:

```
if (%player != 0) %player.points++; say(%player, 0, "A point!");         // wrong: the say() always runs
if (%player != 0) { %player.points++; say(%player, 0, "A point!"); }     // right
```

**An `else` belongs to the last `if` alone.** After two tests in a row it also runs when the first one was true. Write
`else if` for the second test:

```
if (%r == 1) one(); if (%r == 2) two(); else three();         // wrong: for 1, one() and three() run
if (%r == 1) one(); else if (%r == 2) two(); else three();    // right
```

**Set an "already done" mark inside the branch that did it.** Set before the test, it lets a loop judge only the first
thing: a check for forbidden weapons then looks at one weapon and at no other.

**Text for `schedule()`, `eval()` and `remoteEval()` is script too.** Two rules:

1. A call inside the text needs its own `;`, inside the quotes.
2. Do not name a `%local` inside the quotes of `schedule()`: it is empty when the text runs, because the function has
   ended by then. Join its value in with `@`.

```
schedule("deleteObject(" @ %wreck @ ");", 5);       // a number, such as an ID
schedule("say(0, 1, \"" @ %msg @ "\");", 1);        // text goes inside \" and \"
```

A `$global` may be named inside the quotes. It is read when the text runs.

#### Lines that load and do not do their job

The game prints nothing about these when it loads the file.

| Mistake | Wrong | Right |
|---|---|---|
| the quotes and `@` of `schedule()` text in a direct call | `deleteObject(" @ %ai @ ");` | `deleteObject(%ai);` |
| `return` without its `;`: the next line becomes the value to return (straight before a `}` it is a syntax error) | `if (%done) return` | `if (%done) return;` |
| a loop's test turned round: it says when to go **on** | `for (%i = 0; %i >= 32; %i++)` | `for (%i = 0; %i < 32; %i++)` |
| a bracket closed too late | `getTeam(%v == *IDSTR_TEAM_RED)` | `getTeam(%v) == *IDSTR_TEAM_RED` |
| a `%` before the axis | `getPosition(%v, %x)` | `getPosition(%v, x)` |
| the object before the group | `addToSet(%v, "MissionGroup/ai");` | `addToSet("MissionGroup/ai", %v);` |
| a joined text taken for the thing of that name: this reads no status, it is only the words `RedObjective1Status` | `"Red" @ Objective1Status` | `%n = "Red" @ "Objective1";`, then `%n.status` |
| a parameter set to hand a value back | `%out = %clone;` | `return %clone;`, and the caller writes `$herc1 = my_clone($herc1);` |

<details>
<summary>Evidence and details</summary>

**Names and conditions**

- Misspelt variables: OVStdLib 3.51 says `$GameMessageCannel` twice, and `%OVnVeh` for `$OVnVeh` [C]. Dynamix's
  `titan.terrain.cs` writes `$TTS3_...` on all 47 texture lines, where `stdlib.cs` sets `$TS3_...` [S, read].
- Wrong symbols and keys [C, read; not run]: `if (%howMany > 4) $howMany = 4;`, a cap that never works (ACrisp's
  `Invasion.cs`); `if ( objective2 == true ) return;`, which never holds (Dolf Kooz's `rescue.cs`);
  `$allow["Metagan"]` set and `$allow["Metagen"]` asked (^TFW^ Wilzuun's `getNPC.cs`).
- An `if` without `{ }` [C, read; not run]: GM Mad Dog^WP^'s `Canyon_Crusade_SE.cs` has `if(%player != 0)` above three
  lines, and its two `say()` lines run for an AI too. Dungat's `resetTeam()` (`multiCampaignStdlib.cs`) has
  `if(...) setTeam(...); return;` three times in a row and never gets past the first.
- The `else` after two tests: Orogogus's `MI_datHerc_cy_shep.cs`. The mark set too early: `if( %this.kissed != true ){
  %this.kissed = true; ...` in ShatteredStar's `cinnamon.cs` [C, read; not run].
- Another name for a parameter: the M.I.B. tutorial's ch. 7 example declares `(%destroyed, %destroyer)` and then uses
  `%attacker` [C].
- `=` for `==`: stock campaign scripts do it four times, twice each in `CA1.cs` and `CA2.cs`
  (`if( missionObjective3.status = *IDSTR_OBJ_ACTIVE )`) [S]. The value there is the text `Active`, and an `if` reads
  such text as false: the body never runs, and the status is overwritten (this line read, not run; the rule for text:
  [R, 1.000, 1.003r and 1.004]).

**Lines that load and do not do their job** [C, S; read, not run]

- The quotes in a direct call: `deleteObject(" @ %player.AI[%i] @ ");` and `order(" @ %herc @ ", attack, ...)` in six
  map scripts, among them Nightfall[oAo]'s arenas.
- `return` without `;`: `MTC_New_Turkhazakstan.cs` (Dungat). The loop: Starsiege Nova's `Nova_NetLib.cs`. The bracket:
  stock `cc3.cs`, and `getGroup(%destroyer==$Artil2)` in dun_Starscaper's `ab6.cs`.
- The axis: `gh2.cs` (ShatteredStar, Mercurial). The group and the object turned round: `AA2.cs` (ShatteredStar).
- The joined text: Dungat's `countObjectives()` (`multiCampaignStdlib.cs`), which so counts 0 every
  time. The parameter: `WAR_Titanic_Hotzone.cs` (Maj. DarkRaven [M.I.B.]).

**Scheduled text**

- 941 of 942 stock `schedule` texts end with `;` [S].
- The empty `%local`: [R, 1.003r]; the M.I.B. tutorial, ch. 6 [C].
- A `%local` inside escaped quotes does not come out empty. It is the literal text `%local`.
- A text value that is joined in goes inside `\"` or inside single quotes in the text.
- Real scripts make this mistake: stock `ca3.cs` (`schedule("order($cybrid.guard, Attack, %who);", 3.0);`) [S], and 378
  calls in 82 community scripts. For them too, the local is empty when the text runs.

</details>

### Your function replaced another one

**When two functions have the same name, the last one loaded wins.** The other one is gone, with all it did. If your map
defines a callback that its library also defines, the library's death messages, scoring or pads stop.

**The cure: copy the library's function into yours, then add your lines.** Copy the one that yours replaces, which is
the last one loaded before it. For a deathmatch map, this is `vehicle::onDestroyed()` from `DMstdLib.cs`, with one line
added at the end:

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);
   
   // this is weird but %destroyer isn't necessarily a vehicle
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }
   
   // enforce the rules
   if($server::TeamPlay == true)
   {
      if(
         (getTeam(%destroyed) == getTeam(%destroyer)) &&
         (%destroyed != %destroyer)
      )
      {
         antiTeamKill(%destroyer);
      }
   }   

   // my addition
   echo("my_map: a vehicle was destroyed");
}
```

**Do not give your own function the name of a game command.** Yours replaces the command for every script loaded
afterwards. A map's `getKills()` stays for every later map, until the server is restarted. `deleteFunctions("getKills")`
does not bring the command back: it deletes the command too.

A scoreboard column does not need a command's name. It calls whatever function `$ScoreBoard::PlayerColumnFunctionN`
names, where N is the column's number. So name one of your own, such as `getCredits`.

<details>
<summary>Evidence and details</summary>

- The function to copy is the last definition on the chain, the order in which the game loads the scripts.
- Your lines may go before or after the library's; both orders keep the death messages. [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 2.2, puts the
  copy first and the additions below it.
- The M.I.B. tutorial, ch. 8 [C], and stock `WAR_Martian_Standoff.cs` [S] put the map's own code first and the library's
  lines below it (`// left over from missionStdLib.cs`).
- Replacing a command can be deliberate: stock `WAR_Martian_Standoff.cs` defines `getKills` and `getTeamKills` for the
  scoreboard [S]. It is a bug when unintended.
- Columns with functions of their own: Gen. Raven's `getCredits` and `getAllKills` [C].
- A replaced `getKills` staying for later maps, and `deleteFunctions("getKills")` deleting the engine command too
  (`getKills: Unknown command.`) for the rest of that server process: [R, 1.004 and 1.000].
- A restarted server has the command again: [R, 1.000].

</details>

### Players, vehicles and AI

**Check that a vehicle has a player before you use a player's command on it.** Given an AI vehicle, such a command does
nothing, or acts on the wrong player. `playerManager::vehicleIdToPlayerNum()` returns 0 for an AI, so test for 0 first.

**Do not trust `%destroyer` in `vehicle::onDestroyed()`.** It is the vehicle's last attacker. When nothing had hit the
vehicle, `%destroyer` is the destroyed vehicle itself, and the death message reads as if the player had left. A vehicle
that nothing had hit can still be destroyed when:

- a script does it, with `damageObject()` or a negative `healObject()`
- its player leaves
- its player changes Hercs

So make both tests before you credit a player with a kill. These lines go inside `vehicle::onDestroyed()`. They count the
kill in a dot-operator variable, `%player.numKills`:

```
   %player = playerManager::vehicleIdToPlayerNum(%destroyer);
   if ((%destroyer != %destroyed) && (%player != 0))
   {
      %player.numKills++;
   }
```

**Keep what must outlive the vehicle on the player ID.** A dot-operator variable on a vehicle ID goes with that vehicle,
and `%destroyer.points` and `%player.points` are two different variables. If the kills are raised on one and the shop
reads the other, the kills buy nothing. Turn the vehicle ID into the player ID first, as in the lines above.

**A vehicle is never equal to its group.** To ask whether a vehicle belongs to a group, compare the group's ID, which
`getObjectId()` gives:

```
   if (getGroup(%this) == getObjectId("MissionGroup/vehicles/guards"))
```

In the campaign, "the player or a squad mate did it" is `if( getGroup(%attr) == getObjectId(playerSquad) )`.

**Empty a `$global` that holds a vehicle ID when that vehicle dies.** The game gives the ID to a new vehicle once the
wreck is deleted, and a test on the old `$global` then answers for the newcomer:

```
   if (%destroyed == $truck)
   {
      $truck = "";
      // what the truck's end means for the mission
   }
```

<details>
<summary>Evidence and details</summary>

- 0 counts as false. The stock WAR map tests `if (%player != 0)` first [S].
- `%destroyer` being the destroyed vehicle itself: [R, 1.000 for the script kills and the leave]; for the player who
  changes Hercs undamaged [E, 1.004; not run].
- After a `damageArea()` blast `%destroyer` is -1 [C; E, 1.004]. The two tests keep that case out as well: its player
  number is 0. More: [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md), "Who `%destroyer` is".
- `%destroyer != %destroyed` is stock `DMstdLib.cs`'s test. With it goes
  `playerManager::vehicleIdToPlayerNum(%destroyer) != 0` [S; R, 1.000].
- `%player.numKills++;` is how stock `WAR_Martian_Standoff.cs` counts a player's kill [S]. The scoreboard shows it only
  through a function that returns it.
- A count on the wrong ID [C, read; not run]: `%destroyer.points++` in :e: Drake's `Stage_Of_Epicness.cs`, whose shop
  reads `%player.points`; the 100 points everybody starts with hide it. In Dolf Kooz's `moonpatrol.cs` (the lines are in
  120 files) `%this.state = "tked";` marks the wreck, but `vehicle::onAdd()` tests `%player.state`, so a player killed by
  his team is still refused. Overrun's `OVStdLib.cs` does it right: `%player.OVstate = "tked";`.
- The group's ID: stock `HE1.cs`, `if (getGroup(%this) == $delta)`; the squad: stock `HD1.cs` [S]. The other way is
  `if ( isMember( $cybridA, %this ) == true )`, with a group's ID in `$cybridA` (Dolf Kooz's `DefendSaThauri.cs`) [C].
  Never true: `%this == $CargoProtect`, which holds a group's path (`FiRe_Origins.cs`), and `getGroup(%destroyer)==$Player`
  (dun_Starscaper's `aa4.cs`) [C, read; not run].
- IDs used again: [R, 1.004, 1.003r and 1.000]. mike the goad's `Move it.cs` empties its `$global`:
  `if(%destroyed == $tm) { $tm = ""; ... }` [C]. Slade's `Long Patrol.cs` does not, and he noted that AI "are blowing
  up with the same explosion as the fuel trucks". A used ID would explain it; not run.

</details>

### Other faults

| Fault | What to do |
|---|---|
| The game or server stands still, with no crash. | It may wait behind a small Windows box: press Alt+Tab, or look at the server's screen. What the boxes mean: [The game stands still](#the-game-stands-still). |
| The server ends while a map loads, with no message. | Look at the map's moving shapes: an animation duration of 0 does it ([`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 9). |
| The game hangs in a loop. | Make sure the loop's counter moves: `while(%i<%C)` needs a `%i++;` inside it. |
| The game hangs, and a function calls itself again with `schedule()`. | Give it 0.1 seconds or more. With 0 the next call is due at once, without end. |
| The throttle keys do not work while a `messageBox()` is open. | Give instructions during play with `say()`. |
| `randomTransport()` in an old script puts vehicles in the wrong place. | Scripts from the betas give it seven values. Take the two heights out: `randomTransport(%obj, %x1, %y1, %x2, %y2);` |
| AI react more and more slowly on a server that has run long. | Restart the server; servers are reset about hourly. Your `Pilot` block is not at fault. |
| A new map was made by copying a terrain volume. | A map is a `.mis` and a `.cs` of its own name. Never change or copy a `.ted.vol`. |
| The server's console shows `BAD_PACKET_RECEIVED:` with a player's number and address. | Your script is not at fault. The server closed a connection whose data it could not read. If one address does it again and again, block it in the firewall. |
| The checker warns that a file uses an older console form. | Nothing: that form is not an error. |

<details>
<summary>Evidence and details</summary>

- **The loop:** Console Stuff v1.6, "Ban Inviso Predators", has `while(%i<%C)` without `%i++` [C].
- **`schedule()` with 0 seconds:** [E, 1.004; not run]. A single one that does not repeat is fine: stock
  `missionStdLib.cs` has them [S].
- **The boxes, and a server that ends at a map's load:** [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 7, and [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md),
  section 9. The crash that could not end: [E, 1.004], seen on a modified 1.003 build with nGlide. `BAD_PACKET_RECEIVED`:
  [E, 1.004; not run].
- **`messageBox()`:** while the box was open, the player's throttle keys did not reach the vehicle. Before it, and after
  Enter closed it, they did [R, 1.003r and 1.004].
  - Not run: a box opened at the join (`player::onAdd`), while the player is in the wait room.
  - Stock uses the box for the team-kill warning and for the end of a match [S].
- **`randomTransport()`:** the betas' `multiplayerStdLib.cs` takes x1, y1, z1, x2, y2, z2 after the object; 1.004's
  takes four numbers and finds the height itself [S; read, not run].
- **Slow AI:** this is the ghost-object build-up, a rule of the game and not a script fault. The pilot values do not
  change, but the loop that runs them is overwhelmed.
- **Terrain volumes:** a rule of the game.
- **The old console form:** command words with space-separated arguments, and no brackets. `ted.vol` has 38 such files [S].

</details>

### The game stands still

- A box with `sqrt: DOMAIN error`: a script gave `sqrt()` a negative number ([`commands.md`](../skills/starsiege-cs-scripting/references/commands.md), section 7).
- A box with `Error allocating virtual memory`: too many AI for too long ([`starsiege-ai-pilots`](AI_PILOTS.md), section 6).
- No box, and one processor core fully busy: a loop without end (the table above), or a crash that could not end.
  nGlide's `glide2x.dll` in the game folder can cause such a crash.

### Even the shipped scripts have mistakes

The game's own scripts contain many of the mistakes above. So a line is not right just because it is in a stock script.

<details>
<summary>Evidence and details</summary>

More mistakes in the shipped game scripts, for calibration [S]:

- misspelt commands: `killChanel`, `dbehco`, `iSafe`
- a misspelt order, `HoldPosision`
- `Speed` values `meduim` and `slow`
- `Formation` and `ShutDown` orders with no value
- a single-colon handler name (`…::vehicle:onAttacked`)
- `if (x.status = …)`
- a `%local` inside scheduled text
- a parameter declared as `%wave` and used as `%wav`
- `setTeam(x, IDSTR_TEAM_RED)` without the star
- a commented-out `function` line that left its `{ … }` body behind and cut off the rest of the file

</details>

## 3. Narrowing a fault down

1. **Print your way through the function.** The last `reached` line in the console is just before the fault.

   ```
   function my_test(%vehicle)
   {
      echo("reached A");
      setTeam(%vehicle, *IDSTR_TEAM_RED);
      echo("reached B");
      healObject(%vehicle, 1000);
      echo("reached C");
   }
   ```

2. **Try single commands in the console.** Type `focusServer();` first, so that commands run on your own server. Type
   `focusClient();` when you are done. **If you forget it, chat and the F-keys stop working.** You can also define a
   whole function again by typing it on one line.

3. **Look at text before the game runs it.** Text built for `schedule()` or `eval()` is easy to get wrong, above all
   when the two are combined or `$globals` are involved. Put it in a variable and print it: the console shows exactly
   what the game will run.

   ```
   %text = "say(0, 1, \"" @ %msg @ "\");";
   echo(%text);
   schedule(%text, 1);
   ```

4. **Compare with a script that works.** Take the stock map closest to yours, or the community script your idea came
   from. Where two versions of a script differ, the one with fewer mistakes is the better guide.

5. **Still unclear? Ask an experienced scripter, then test it in the game.** Try one new thing per run. Write down
   the conditions and the version of the game: a run is one observation.

<details>
<summary>Evidence and details</summary>

- `focusServer();` and `focusClient();`: Console Basics, Gen. Raven [M.I.B.] [C].

</details>

## 4. Getting more into the log

The console and `console.log` show only what scripts print and what commands report. Nothing here reaches below the
script level.

Try the first two before the others:

| To get | Use |
|---|---|
| the whole session, from the first script on | `$Console::logMode = 1;` at the top of a loose `console.cs` |
| your own lines in a file of your own | `fileWrite("name.txt", append, text);` |
| every call the game makes into a library, in order | a loose copy of the library, with an `echo()` first in each function |
| the value of many `$globals` at once | `export("$pattern*", "file.cs");` writes all that match, as script |
| a time on each line | `getCurrentTime()`, `getTime()` or `getSimTime()` in the echoed text |
| a vehicle's damage, part by part | `dumpDamage(%vehicle);` |
| who called this function | `trace();` inside it |
| which objects exist | walk a group with `getNextObject()`, or try IDs with `getObjectName(%i)` |
| the server's talk with the list servers and players' join screens | `$Console::printLevel = 2;` prints `SimNET:` lines for heartbeats, pings and requests, 3 more of them. A heartbeat line does not prove that it was sent |
| Dynamix's own debug lines (`dbecho()`) | raise `$Console::printLevel`. Which level shows them is not tested |
| polygon counts on a client | `$Console::updateMetrics = true;` |

### Before you use them

A loose copy of `console.cs` goes in the launch folder, the folder the game starts from. The game then uses it in place
of the one in the volume.

This writes one line with a time to a file, apart from the log. `append` adds to the end of the file.

```
fileWrite("my_notes.txt", append, getSimTime() @ " the bridge was destroyed");
```

`console.log` itself is added to at every launch. Your newest lines are at its end.

**Take care when you walk a group.** On one server, a `getNextObject()` walk over one map's group never ended and hung
the server. If your script keeps its vehicles in an array (a numbered list of variables), go through that with
`isObject()` instead.

**Who called this function?** Put `trace();` inside it. The console then shows the chain of script functions that led
there, the outermost first:

```
TRACE: outer->inner
```

**Never call `debug();`.** It hands the game to a programmer's debugger, and without one the program ends.

**Some commands are known by name only.** The game has commands such as `showMem` that no script we have seen calls.
What they do is unknown. The full list is below; try one at a time.

<details>
<summary>Evidence and details: the log, your own file, the libraries, <code>export()</code> and times</summary>

The methods are ordered by how sure each is.

- `$Console::logMode = 1;` in a loose `console.cs`, `echo(...)`, `fileWrite(...)`, and `console.log` being appended to
  across launches: [R, 1.004].
- **A loose copy of a stock library** (`missionStdLib.cs`, `DMstdLib.cs`, `stdlib.cs`) with an `echo` as the first line
  of each callback and function shows every call the game makes into script, with its arguments and order. This follows
  from "a loose file beats a volume". It was done on a client, where it logged every load and every call into script
  [R, 1.003r].
- **`export()`:** stock calls `export("$pref::*","defaultPrefs.cs")` [S], and 63 community files use it. It is a
  snapshot of state at that moment.
- **Times:** `getSimTime()` has fractions, `getCurrentTime()` whole seconds [R, 1.003r and 1.000]. Used in [S] and [C]
  scripts (52 and 10 community files).

</details>

<details>
<summary>Evidence and details: <code>dumpDamage()</code></summary>

- It prints a vehicle's damage state: the armor total and each part (`Armor ... 10000/10000`), and the armor's name. It
  prints nothing for a wreck. There is one stock call [S; R, 1.003r and 1.000].
- There is one line per damage part, in the order the vehicle's data built them:
  `<part>: <health %> (<health>/<max>)`. A part that carries armor adds `, armor: <armor %> (<armor>/<limit>)` [E].
- `<part>` is its string tag, else its shape node's name, else `unknown` [E].
- Retail 1.000 prints each armor maximum one higher than 1.003r and 1.004 (`1000/1000` against `999/999`). The damage
  values are the same [R].

</details>

<details>
<summary>Evidence and details: counting objects, debug lines, polygon counts, unknown commands</summary>

**Counting objects**

- It shows how many named objects exist, and what is left after a mission change: `isObject` on stored ids, the member
  count of `MissionCleanup`, the ids that new objects get.
- Used in Orogogus's `MercsIncMarsA.cs` and {GotLag?}'s `GLUtil.cs` [C]. Leftovers were counted this way
  [R, 1.003r and 1.000]: [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 3.
- The walk that never ended was over one map's group array [R, 1.004-based server]. Where the script keeps its vehicles
  in slot arrays, read those with `isObject()`.

**Dynamix's debug lines**

- The `SimNET:` lines at print level 2 and 3: [E, 1.004; not run].
- They are `dbecho(level, ...)` calls: 233 of them, mostly in campaign missions (`dbecho($LEVEL, "onMissionStart(" ...`),
  and `checkDistance` in `missionStdLib.cs` at levels 3 and 5 [S].
- Community `VirtualHud.cs` sets `$console::printlevel` to 0 and 1 [C].

**Polygon counts**

- With `$Console::updateMetrics = true;`, `$GridMetrics::VisibleSquares` and `$GridMetrics::RenderedPolys` hold numbers
  [R, retail 1.000 and 1.003r clients].

**Commands known by name only**

- The 1.004 exe registers these, and no script in the collection calls them: `showMem`, `netStats`, `logPacketStats`,
  `listVolumes`, `inspectObject`, `listHostilities`, `exportFunctions`, `toggleFPS` [E, names only].
- Two more, in no script either, are known now: `trace()` printed `TRACE: <function>` [R, retail 1.000], the chain
  `outer->inner` is read [E, 1.004]; `debug()` ended a dedicated server [R, retail 1.000].
- The variable `$Console::logBufferEnabled`: [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 7.
- `listObjects()` is also called by no script. It lists the client's top-level objects [R, 1.003r].
- `playerList()` is called in 3 community files.

</details>

## How we know

A statement with no tag is settled knowledge of the game. The tags in the folded blocks mean:

| Tag | Where the fact comes from |
|---|---|
| [S] | the stock scripts: those that came with the game |
| [C] | community scripts and documents, credited by handle (nickname) |
| [R, 1.004] | seen in a run of that version of the game |
| [E] | read in the game's program (the exe). It explains, and never overrules the others |

Versions: 1.000 is the game as first sold (retail), 1.004 is the latest release, and 1.003r is a community version from
2021. The real examples come from stock and released community scripts.
