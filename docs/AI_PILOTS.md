# Starsiege AI pilots: what the AI does with what a script gives it

Scope: computer-controlled vehicles in **Starsiege retail 1.000–1.004** (Dynamix, 1999) and the 2021 community exe
(written 1.003r): what each field of a `Pilot` block and each order makes an AI do, Dynamix's own default pilots,
vehicles with no pilot, what an AI can target, how many AI a server holds, and how to test AI.

**What a script has to type is not here.** The `Pilot` block's syntax, the pilot ids that are safe, `setPilotId()`,
the `order` keywords and the words they take, the callbacks an AI fires and the checker that catches the mistakes are
in the skill `starsiege-cs-scripting` (its section 8, "AI vehicles: the script side", and
[`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 8) and in the reference ([`STARSIEGE_SCRIPTING.md`](STARSIEGE_SCRIPTING.md),
section 6). Read that first when writing or reviewing a script; come here for what the AI then does. Each fact has
one home: a line here that only names a rule of the other side says where its detail is.

**This file holds the rules; [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md) holds the cases behind them**: the measured values, Dynamix's and
the community's worked forms (Rock's scripts whole, the retarget handlers, the shield loops) and the exe readings in
detail. A rule here names the section there ("[`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6").

Evidence, in the order of trust: no mark, a rule of the game as experienced scripters teach it; **[S]** the stock
scripts Dynamix shipped; **[C]** community scripts and documents, credited by handle; **[R, exe]** seen in a game run,
with the exe version (and the side, where server and client differ); **[E, exe]** read in the exe (it explains, it
never overrules the others). "Believed" marks what experienced scripters expect but no run has shown; "Not known" and
"Not run" mark what nobody has settled. Say so when a script depends on one of them.

## The rules to know first

- **AI do nothing until the first player has dropped in**, and then run until the next mission load, players or not;
  no script starts them [R, 1.003r and 1.000]. Turrets wait too: they pick no target before it [E, 1.004]. Detail:
  [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 2 (in the scripting skill).
- **An AI is driven by its orders, not by `postAction()`.** Given an order, the pilot works the throttle and stops by
  itself; nothing needs posting. The stock missions move their AI with `order()` alone and post no `IDACTION_` to a
  vehicle [S].
- **Without team play every vehicle is hostile to every other, whatever its colour.** AI of one colour on a deathmatch
  map attack each other [R, 1.000 and 1.003r; E, 1.000 and 1.004]. `$server::TeamPlay = true;` in the server file
  makes the colours sides; it also makes the stock libraries play the map as a team game (`starsiege-cs-scripting`,
  section 2.2). Detail: section 5.
- **AI do not work a shield modulator (SMOD) or a shield capacitor (SCAP) as a good player does; a script does it for
  them** with `postAction()` [C]. The focus is posted once. The tracking is posted again and again, from a loop:

  ```
  postAction(%ai, IDACTION_SHIELD_FOCUS_ADJ, 1);    // once for each AI: all of the shield on one side
  postAction(%ai, IDACTION_SHIELD_TRACK, 1);        // for each AI, every 250 ms: turn that side to its target
  ```

  - **One tracking post is not enough for an AI.** AI servers found that the focus stayed where it was and had to be
    aimed again by a loop. Rock's loop does the same (`RocksKlones.cs`) [C]. Why, and why not to post at each new
    target instead: section 8, "Why the tracking is posted on a loop".
  - **Post the focus too.** With an even shield (focus 0) the tracking changes nothing [E, retail 1.000 and 1.004; not
    run].
  - **A SCAP posted too often fails** (the "scap pop" of community death messages, `deathmessages_rated_r.txt` [C]). AI
    servers set the SCAP's `selfDamage` to 0 on the server and post it often (the data skill, rule 5).
  - The community's forms of the loop: section 8. Most stock vehicles carry neither part by default:
    `starsiege-data-scripts`, Rules of the game.
- **Four parts an AI does use by itself, with no script** [E, 1.004; not run]:
  - the shield capacitor: when it was hit in the last 10 seconds and its shield is under 10 percent;
  - the reactor capacitor: when it was hit in the last 10 seconds and an energy weapon is under 10 percent charged;
  - the ECM jammer and the thermal diffuser: when a missile is fired at it.

  So it takes the SCAP only when the shield is almost gone. More on that: section 8.
- **A vehicle given no `setPilotId()` still moves and fires** [R, 1.003r]: it flies pilot 0, Dynamix's default
  [E, retail 1.000 and 1.004], so leaving the pilot out does not make a still target (section 3).
- **A pilot is ten numbers and a name, attached by id.** Ids 0 and 16-24 are Dynamix's ten default pilots, ready to use
  with no block of your own [S]; ids 1-15 belong to the single-player squad; your own blocks start at 28 (section 2).
- **Slow-reacting AI on a server that has run long is the server, not the `Pilot` block:** rewriting the `…Freq`
  values does not cure it (section 6).
- **Every AI vehicle a script makes stays after a mission change unless the script removes it** [R, 1.003r and
  1.000]: the clean-up is in [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 3.

## When AI misbehave: where the cause is

- **AI never move, in the order to check:**
  1. No player has dropped in since the mission loaded (the rules above).
  2. The vehicle was never placed: one made by `newObject` starts at 0,0,0, under the ground on most maps, and falls
     there; `reDrop` it or place it ([`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 5).
  3. The order was given in the tick the vehicle or its nav marker was made. A `Guard` order to a marker made in that
     tick sends the guard to the map's origin, where it stays [R, 1.003r] (section 4); an order given in the tick
     `newObject` made the vehicle is often lost [C]. Give the order from `schedule()` a second later
     (`starsiege-cs-scripting`, section 8).
  4. The order did not find its object: a path names no object, or a bare object name is used once the object is in
     `MissionGroup`. The console prints `parseOrder: unable to locate primary object` [R, 1.003r and 1.000]; give its
     id or its full path (`starsiege-cs-scripting`, section 8).
  5. A `HoldPosition` is still on, which `Clear` does not end (section 4).
  6. It is a drone: a drone does only what it is ordered (section 5).
- **AI move but never fire:** the vehicle has no pilot record: it was placed in the editor with pilot "None" or with
  an id whose block was not loaded when the `.mis` loaded, or was given one of 1-15 in multiplayer on 1.004 (section 3;
  check that the file holding the block is loaded); the vehicle is neutral (section 5); `HoldFire` is on (section 4);
  it is a flyer (section 5); a low wall stands between the middle of its body and the middle of its target (section 5).
- **AI ignore a player:** the player is beyond the pilot's `activateDist` (section 1) or does not show on the AI's
  sensor, as a low-RCS stealth vehicle does not (section 5); the AI keeps the enemy it is fighting (section 4); the
  player is on the AI's team with team play on (section 5); the AI has no sensor (section 5).
- **AI fight each other:** team play is off (the rules above; section 5). To keep chosen ones apart without it:
  `setHercOwner` (section 5).
- **AI ignore buildings:** AI pick no structure but a turret as a target of their own; an `Attack` order on one is
  carried out (section 5).
- **AI will not hold still:** a vehicle given no `setPilotId()` flies pilot 0 and moves and fires; hold it with
  `HoldPosition` (sections 3 and 4); a guard chases an enemy that is alive (section 4).
- **AI react slowly:** large `…Freq` values (section 1); a server that has run long or holds many AI (section 6); many
  AI on one target (section 4).
- **Some AI of a crowd stand idle:** about 18 take one target, the rest none (section 4, "Many AI on one target").
- **AI get stuck, or do not come out of a town:** they plan no route (section 4, "How an AI finds its way").

## How to work on a request about AI

1. Pick the pilot: one of Dynamix's ten by id (section 2), or a block of your own (its fields: section 1; its id: 28 or
   more).
2. Make or find the vehicle, give it its team, pilot and group, and place it: the order of those calls and the
   skeleton are in `starsiege-cs-scripting` (section 8 and [`starsiege-cs-scripting/references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), 1 and 4).
3. Give it an order (section 4). Expect nothing to move before a player has dropped in.
4. Cap the number and remove what the script makes (section 6).
5. Say what is believed and what a run has shown; the list at the end names what nobody has run yet.

## 1. The `Pilot` block: what each field makes the AI do

| field | what it does | stock values [S] | commonest in the 2,560 blocks that are not stock |
|---|---|---|---|
| `name` | shown when the AI is targeted: on the HUD and the overhead map when the AI has been scanned or is on the viewer's team; an enemy AI not scanned shows its vehicle's name instead (Orogogus's tutorial, part 3) [C; R, retail 1.000 server and client]. Left out in about one block in four (608 of 2,696) | none in the default pilots | |
| `skill` | "float; 0.0 - 1.0 high" [S]; which part of the enemy it aims at (below) | 0.1 to 1.0 (one block has 2) | 0.5, 1.0, 0.1 |
| `accuracy` | "float; 0.0 - 1.0 high" [S]; how well it leads a moving target (below) | 0 to 1.0, never above | 0.4, 0.5, 1.0 |
| `aggressiveness` | "float; 0.0 - 1.0 high" [S]; read only when the AI decides to retreat and which maneuver to fly (below) [E, 1.004]; the default pilots named "Aggressive" have 0.8, the "Cautious" 0.2 | 0.1 to 2 | 0.5, 1.0, 0.2 |
| `activateDist` | "float; distance in meters" [S]: "the distance at which the AI will sense an enemy and begin to attack. Basically, it is radar range" [C]. An AI with no target takes a first one only inside it [R, 1.003r] | median 500 | 500, 450, 300 |
| `deactivateBuff` | "float; distance in meters" [S]: how far beyond `activateDist` the target the AI already has still counts when it weighs a nearer one (section 5) [E, 1.000; R, 1.003r]. It does not end the chase of a live enemy [R, 1.003r]: the tutorial's "the distance beyond the activation distance that the AI will stop attacking" [C] did not hold in runs | median 200, all stock values hundreds | 200, then 100 and 300 |
| `targetFreq` | "float; seconds between target selection evaluations" [S]; "how often the AI checks to see if there is an enemy nearby" [C]. How a target is chosen: section 5 | median 2 | 2.0, 4.0, 3.0 |
| `trackFreq` | "float; seconds between target track evaulations" [S] | median 0.2 (0 twice in 136) | 0.1, 0.2; the M.I.B. tutorial advises 0.0 [C] |
| `fireFreq` | "float; seconds between firing evaluations" [S] | median 0.5 | 0.2, 0.1, 0.7 |
| `LOSFreq` | "float; seconds between collision detections" [S]; "how often the AI will try to shoot through solid objects" (Orogogus's tutorial, part 3) [C] | median 0.33 | 0.1, 0.2, 0.33 |
| `orderFreq` | "float; seconds between order evaulations" [S]: as scripters teach it, how often the pilot looks for a new order and, beside `targetFreq`, for targets; the runs and the code show no effect of it (section 4, "`orderFreq`: what is taught"). The field most often left out (about one block in five: 496 of 2,696, 224 of the 1,278 different blocks; every stock block sets it); a field left out holds whatever was in memory [E, retail 1.000 and 1.004; not run]: set all ten (`starsiege-cs-scripting`, section 8) | median 1.5 | 1.0, then 1.5 and 2.0 |

The meanings quoted with [S] are Dynamix's own: the comment block that opens the stock pilot files `datPilot_hu.cs`
and `datPilot_cy.cs` lists every field of a `Pilot` block with its type and unit (spelt as there). Those quoted with
[C] are the M.I.B. Scripting Tutorial's, chapter 8 (Com. Sentinal), unless another is named (Orogogus's *Starsiege
Scripting Tutorial: AIs*, 2000). The counts are of the 2,696 `Pilot` blocks of the script collection (1,278 different texts; 136 blocks stock); the
stock values and medians are of the 136 stock blocks.

- **`accuracy`** is how well the AI leads a moving target: it hits the part it aimed at while the target keeps its
  speed and heading. 1.0 is perfect aim, and each 0.1 less is drastically worse. At exactly 1.0 the weapons' aim
  jitter is switched off [E, 1.004]. Above 1.0 the jitter comes back: its size is how far `accuracy` lies from 1.0 on
  either side, so 2.0 aims like 0.0 [E, 1.004; not run].
- **`skill`** decides which part it aims at: 1.0 the enemy's weapons first, 0.9 the legs first; lower values choose
  parts less and less well. This is about its guns: they aim at the head, a weapon, a leg or a random part. Its missiles
  are never aimed at a weapon, whatever the `skill` [E, 1.004; not run].
- **`aggressiveness` is read only by the retreat choice and the maneuver choice** [E, 1.004 code and the shipped `.ai`
  tables; not run]: not by target choice, aim or the target part, and campaign experience never changes it. A stock
  AI retreats, with a radio message, only while it has a target and only when its weapons together hold less than
  about one weapon's worth; never an artillery vehicle. Of the maneuvers only Snipe and Ram read it. The retreat
  table, the maneuver weights, and Rock's pilots at 0.1 ("won't take such wide swings when it turns") [C]:
  [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 1.
- **Every `…Freq` value is the time between two polls**: 0.1 polls ten times as often as 1.0, so lower is faster, and
  costs more (section 6). Two community uses do not fit that rule and are not explained: Rock set `targetFreq` and
  `trackFreq` to 0 meaning "off" (section 5, team play) [C], and Killer Klones gives `targetFreq = 1200.0` to AI it
  orders onto a target itself ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6) [C]. In the code 0 is not "off" but the fastest: the
  clock has run out at every step, so the check is made each time, at the highest cost [E, 1.004; not run]. In the one
  run of Rock's zeros the sensor was gone too (section 5), and an AI without a sensor takes no target.
- **What each clock asks** [E, retail 1.000 and 1.004; not run]: `targetFreq` which enemy, and right after it whether to
  retreat; `trackFreq` which part of the enemy to aim at; `fireFreq` for each weapon whether to fire it now; `LOSFreq`
  whether the line of fire is free, an answer that stands until the next check. **How to fight has no field:** the
  maneuver (section 5) is chosen anew about every 15 seconds, at a new target and at a new `Attack` order, for every
  pilot alike.
- **Ranges:** Dynamix gives `skill`, `accuracy` and `aggressiveness` 0.0 to 1.0, 1.0 the high end, and never goes
  above 1.0 in `accuracy` [S]; the M.I.B. tutorial gives all three "a number between 0.1 and 2.0" [C], and community
  blocks go up to 3 [C]. Nothing clamps `skill`, `accuracy` or `aggressiveness`: the AI reads each as written
  [E, retail 1.000 and 1.004, `skill` and `aggressiveness` also 1.003; not run]. Where it weighs a value against 1 minus it (the noise in its target
  choice, the target part, the maneuver, the retreat), a value above 1.0 makes that other side negative: 2 reads as 2
  and -1. `accuracy` above 1.0 brings the aim jitter back (above). Only the campaign's experience caps `skill` and
  `accuracy`, at 1.0 (below). Not run: what a value above 1.0 in any of the three does in play.
- **`activateDist` does not switch an AI on or off.** It counts only when the pilot weighs a target. An order is carried
  out whatever the distance [E, 1.004]: AI with `activateDist` 1 drove 350 m to their guard points [R, retail 1.000
  server].
- **A difficulty that follows the players** (a row of blocks of rising skill): `starsiege-cs-scripting`, [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 4.
- **A multiplayer block keeps the values the script gives it.** The campaign's saved pilots change with experience
  [E, retail 1.000; not run]: rank points per drop and kill raise `skill` and `accuracy` and lower the `…Freq` values
  (the steps and floors: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 1).
- The campaign's squad-mate records (about 380 blocks) add a person to the numbers: `callsign`, `race`, voice lines and
  more [S]. A multiplayer AI needs none of them (the fields: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 1).

## 2. Dynamix's default pilots [S]

Stock `missionStdLib.cs`, which every mission loads before its own script, opens with ten pilots under the comment "the
default pilots -- very important!". None has a `name`. Use one by its id, with no block of your own:
`setPilotId(%v, 21);`.

| id | block | skill | accuracy | aggressiveness | activateDist | deactivateBuff | targetFreq | trackFreq | fireFreq | LOSFreq | orderFreq |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 16 | `pilotWeakAggressive` | 0.2 | 0.2 | 0.8 | 400 | 200 | 2.0 | 2.3 | 2.0 | 1.2 | 8.0 |
| 17 | `pilotWeakCautious` | 0.2 | 0.2 | 0.2 | 300 | 100 | 6.0 | 1.5 | 3.0 | 1.0 | 4.0 |
| 0 | `pilotAverageAggressive` ("the original default") | 0.4 | 0.4 | 0.8 | 400 | 200 | 1.8 | 2.0 | 1.5 | 2.0 | 7.0 |
| 18 | `pilotAverageCautious` | 0.4 | 0.4 | 0.2 | 300 | 100 | 5.4 | 1.0 | 2.0 | 0.8 | 3.5 |
| 19 | `pilotGoodAggressive` | 0.6 | 0.6 | 0.8 | 400 | 200 | 1.6 | 1.2 | 1.0 | 0.8 | 6.0 |
| 20 | `pilotGoodCautious` | 0.6 | 0.6 | 0.2 | 300 | 100 | 4.8 | 0.8 | 1.5 | 0.6 | 3.0 |
| 21 | `pilotExcellentAggressive` | 0.8 | 0.8 | 0.8 | 400 | 200 | 1.4 | 1.0 | 0.5 | 0.6 | 5.0 |
| 22 | `pilotExcellentCautious` | 0.8 | 0.8 | 0.2 | 300 | 100 | 4.2 | 0.6 | 1.0 | 0.4 | 2.5 |
| 23 | `pilotEliteAggressive` | 1.0 | 1.0 | 0.8 | 400 | 200 | 1.2 | 0.4 | 0.2 | 0.4 | 4.0 |
| 24 | `pilotEliteCautious` | 1.0 | 1.0 | 0.2 | 300 | 100 | 3.6 | 0.2 | 0.75 | 0.2 | 2.0 |

- **Easier or harder AI:** Dynamix's ladder runs from Weak (16, 17) through Average (0, 18), Good (19, 20) and
  Excellent (21, 22) to Elite (23, 24), with `skill` and `accuracy` from 0.2 to 1.0 [S]; the weaker pilots also have
  larger `…Freq` values, so they poll less often [S]. `accuracy` decides the aim: each 0.1 less is drastically worse
  (section 1). Community maps use them by id the same way [C] ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 1).
- **A map's own block on one of these ids is never used:** the first block defined on an id is the pilot, and stock's
  come first [R, 1.004, 1.000 and 1.003r] ([`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 8). Stock
  does it once itself: the campaign mission `HB4.CS` has its own `Pilot recluse` with `id = 21` and
  `activateDist = 1.0` [S].
- Ids 1-15 are the single-player campaign's: in multiplayer on 1.004 (and 1.003r) they give the vehicle no
  pilot (section 3); on retail 1.000 they end the server. Your
  own blocks: 28 and up (`starsiege-cs-scripting`, section 8).

## 3. Which pilot a vehicle flies, and a vehicle with none

- **A vehicle never given `setPilotId()` flies pilot 0 and fights:** after the first drop-in, Hercs made with no
  `setPilotId()` and no order closed in on a player's vehicle and hit it, and hit each other [R, 1.003r]; held Herc 33
  given no `setPilotId()` targeted and shot each other [R, retail 1.000 server]. The exe reading explains it [E, retail
  1.000 and 1.004; not run]: every vehicle starts with pilot id 0, which `newObject()` leaves as it is, and when it
  spawns on the server it takes the first `Pilot` block with the id it holds then. Stock `missionStdLib.cs`, loaded
  before the map's script, defines id 0 first: `pilotAverageAggressive`, "the original default" (section 2) [S]. So a
  vehicle a script makes flies `pilotAverageAggressive` until a `setPilotId()` finds a block. The runs and the reading
  agree.
- **To keep a vehicle still, hold it with an order** (section 4), not by leaving the pilot out.
- **A vehicle with no pilot record is not weighed at all:** no target choice, no maneuver, no retreat, and no default
  values stand in [E, retail 1.000 and 1.004; not run]. It drives and obeys its orders but never looks for a target
  and never fires. Read in the exe, a vehicle a map meets is left with no record in these cases [E, retail 1.000 and
  1.004; not run]:
  - it was placed in the mission editor with pilot "None" (-1), or saved with an id whose block is not loaded when the
    `.mis` loads (an editor vehicle takes the pilot id saved in its `.mis` record; see the stock bullet below);
  - it spawned while no block with id 0 was loaded and held id 0 (made before stock `missionStdLib.cs` was loaded,
    or in a mission that does not load it);
  - on 1.004 it was given an id of 1-15 in multiplayer: those ids read only the campaign's roster, which multiplayer
    never fills, and a miss clears the record [E, 1.004] (on retail 1.000 such an id ends the server:
    [`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 8).
  Such a vehicle stays so until a `setPilotId()` finds a block. So when AI move but "will not fight", check first that
  the file holding the block with that id is loaded.
- **`setPilotId()` with an id of 0 or 16 and up that names no block keeps the earlier pilot** [E, retail 1.000 and
  1.004; not run]: a script-made vehicle so given goes on flying pilot 0. This fits the runs: an id with no block of
  the map's left the vehicle's HUD name as it was [R, 1.003r and 1.000; only `getHUDName()` was read]
  ([`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 8). AI whose pilot id 28 named a block in a file that
  was not loaded drove and obeyed orders but never looked for a target and never fired [R, a modified 1.004
  build with an AI layer of its own, not stock]; in stock code such a vehicle, made by script, keeps pilot 0 [E, retail 1.000 and 1.004; not run]. Both
  can hold: the sighting was not on a stock exe.
- **A player's vehicle:** `setPilotId()` on it makes the player's own aim jitter when a target is tracked, and
  `setPilotId(%v, -1)` does not undo it [E, 1.004] (`starsiege-cs-scripting`, section 8).
- **Stock never calls `setPilotId()`** (over 300 community scripts do): Dynamix's AI get their pilot in the mission
  editor, which saves a pilot id in each vehicle's record of the `.mis` [S for the scripts; E for the record: of the
  755 vehicles in the stock missions 462 hold 0, 273 hold 16 to 30, 9 hold 50 to 52, 11 hold -1]. The vehicle takes
  that id when it spawns, as above, so a vehicle placed in the editor and left at 0 flies `pilotAverageAggressive`,
  "the original default" (section 2), and one set to "None" (-1) has no pilot [E, retail 1.000 and 1.004; not run].
  Records saved before the pilot id was stored read 0.
- Only a vehicle takes a pilot: `setPilotId()` on a building, a shape, a turret or a marker changes nothing [R, 1.003r]
  (`starsiege-cs-scripting`, section 8).

## 4. Orders: what the AI does under each

The keywords, their value words and the mistakes the game hides (only `true`, `on` and `set` switch a yes/no order on;
a `Speed` word other than `low`, `medium`, `high`) are in `starsiege-cs-scripting`, section 8. Here is what the AI does
under each. The measured values behind these rules: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2.

- **Orders lie on a pile.** `Attack`, `Guard`, `Formation` and `Retreat` go on for a while: a new one is laid on top of
  the one being carried out, and when it is finished the one below goes on [E, 1.004]. So an AI given `Guard` and then
  `Attack` guards again once its target is gone. A target the pilot picks by itself lies on the pile as an `Attack` too,
  and the guards in the runs went home after such a fight [R, 1.003r and 1.004]. `Clear` takes the whole pile away.
  **`Clear` and the next order may stand in the same tick, `Clear` first.** Stock does it: `order($ar1, Clear);` then
  `order($ar1, Guard, $evacDroneEscape);` (`HB3.cs`); `clear`, `guard`, `speed` and `holdposition` one after the other
  (`CE3.cs`); `Clear`, then `Attack` (`HE3.cs`) [S]. This is for Hercs and tanks: a flyer drops a `Clear` (section 5).
- **`Guard`** an object, a place or a group of path markers: the AI drives there and stops there under its own
  throttle; no `postAction()` and no `HoldPosition` is needed to end the drive. On one nav marker, with no enemy near,
  it stands within about 8 m of the marker [R, 1.003r]. The marker may be given by its path string, as stock does
  (`HA3.cs`: `order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" );`) [S], or by its id (the `.cs` skill's
  order table). A group of markers is patrolled in a loop [C]: the closest marker first, then the next in the group,
  after the last back to the first [S, Mission Editor readme]. To stop or re-order the AI at the last marker, a script
  tests `%where` in `vehicle::onArrived()`: `starsiege-cs-scripting`, [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 14, which also has a patrol that
  takes a random way, one that bends towards the players, and one trigger as the whole route.
- **`Guard` on a vehicle:** the stock campaign gives it on the player's vehicle (`HA1.cs`:
  `order($patrolA.leader, Guard, $playerNum.id);`) [S]. Believed, not run: the guard goes to it and follows it when it
  moves away. A nav marker is different: one moved by `setPosition()` is followed only after a new `Guard` order on
  it, and a guard whose marker is deleted stays where it is [R, 1.003r].
- **Give the `Guard` order a moment after the marker is made.** A nav marker a script has just made
  (`newObject(name, ESNavMarker)`, `setPosition()`) reads `0 0` in that tick, and a guard ordered then goes to the
  map's origin and stays; ordered 1 s later it goes to the marker [R, 1.003r]. The checker warns on a `Guard` order on
  a marker made earlier in the same function. A marker just moved reads its old place in that tick too [R, 1.003r].
  Not run: a `Guard` order in the tick a marker was moved. An order given in the tick `newObject` made the vehicle is
  often lost [C] (`starsiege-cs-scripting`, section 8); not run.
- **`Guard` to three numbers** (`order(%v, Guard, %x, %y, %z);`, 83 lines of the community's maps [C]): a Herc drives to
  x, y and arrives as one ordered to a nav marker there does, whatever the z; a flyer takes its height from the z,
  passes over the point without stopping and circles back (the checker warns), where one ordered to a nav marker comes
  to rest over it [R, retail 1.000 server, flat ground] (landing: below). Not run: a z under the ground on a slope; a
  flyer other than the Terran Dropship. What `vehicle::onArrived()` is told then:
  [`starsiege-cs-scripting/references/handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md), "What vehicle::onArrived is told".
- **To keep a guard at its point whatever comes, give `HoldPosition` true as well:** stock `HA3.cs` does so in
  `vehicle::onArrived()` at the path's end (`order( $olympian, Guard, "MissionGroup/NavPoints/NavBravo" ); order(
  $olympian, HoldPosition, True );`) [S]. Without it a guard leaves its point to chase an enemy (next items).
  `HoldPosition` keeps the vehicle where it is when the order is given, so a guard held in `vehicle::onArrived()` stays
  where it stopped, within about 8 m of a nav marker [R, 1.003r]. It still fires; add `HoldFire` only to stop the fire.
  `HoldFire` does not stop a guard driving: Rock's Four Horsemen go to their nav points with `holdfire` on [C], and they
  patrolled in a run [R, retail 1.000 server] ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6).
- **A guard takes a first target only inside its pilot's `activateDist`** [R, 1.003r]. Of two enemies inside it, it
  took the nearer and only that one [R, 1.003r]. An AI with no sensor takes no target by itself (section 5).
- **A guard chases an enemy that is alive, at any distance, and does not go back to its point by itself.** No pair of
  `activateDist` and `deactivateBuff` values changed it, beyond the radar included (tried to 2000 m and 40 s), and
  `getTargetId()` kept reading the target [R, 1.003r; retail 1.000 server, 1.003r client; 1.004]. An order sends the
  guard back (below: `Clear`, `Attack, 0`).
- **A guard holding a target switches to a nearer enemy while its own target is still inside `activateDist` +
  `deactivateBuff`, and keeps its target when that lies beyond the sum** [R, 1.003r]. Not every case fits the exe
  reading of section 5 ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2).
- **A second enemy coming in while a guard fights a first can take it over** [R, 1.003r], at distances that differed
  for an unarmed and an armed, piloted enemy; the guard stayed near its place (the values: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md),
  section 2). Not known: why the two differ; more than two enemies.
- **Once its only enemy is gone, a guard walks back to its guard point and stays there**, whether the enemy was
  destroyed (by the guard or by the script), deleted, or its wreck deleted; it does not fire at the wreck [R, 1.003r
  and 1.004; one guard and one unarmed enemy given no `setPilotId()`].
- **Many AI on one target re-pick slowly.** With 3 AI the next target after a kill is chosen quickly; with 30 or 40 on
  one target it takes visibly longer: the server's AI load (section 6). **About 18 AI take one target; the next ones
  take none.** Of 30 held AI 18 to 21 had the one target there was, and 19 or 20 the next one, a minute after the first
  was gone [R, retail 1.000 server; AI that are free to move: not run]. The reason: a target's score falls with the
  number of vehicles already on it [E, retail 1.000 and 1.004]. The limit is one per target, not per server, so give a
  crowd more than one enemy ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2). A script that retargets every attacker at the kill:
  section 5, "Scripts that want a certain target". Rock's Four Horsemen script shares the players out among its four AI,
  nearest first, mostly one each while there are players enough [C] ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6). Not known:
  whether script-chosen targets spread many AI better than their own choice.
- **An order ends the chase:** `order(%ai, Clear);` stops a chasing guard where it stands, and it does not fire again;
  `order(%ai, Guard, %G);` given again sends it straight back to its marker, where it stays [R, 1.003r]. So a script
  that wants a guard home orders it home. Not run: the enemy near when the order is given, or coming back after it.
- **Dynamix's campaign scripts bound a chase with a new order** rather than leave the end of a fight to the pilot
  [S; not run]: a timer that re-orders while a distance holds, `Retreat` then a scheduled `Guard`, targets chosen by
  the script, `Attack` with `HoldPosition`, `HoldFire` to end a fight, far vehicles destroyed (the files:
  [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 3).
- **`Clear`** drops the vehicle's `Attack`, `Guard`, `Formation` and `Retreat` orders. It does not switch off
  `HoldPosition`, `HoldFire`, `Speed`, `ZigZag` or `Cloak` [E]; a held vehicle stays held after `Clear`
  [R, 1.003r, 1.004, 1.000].
- **`Retreat` never ends by itself** [E, 1.004; not run]: the AI drives 100 m straight away from the enemy it had (in a
  random direction when it had none), at full speed, then the next 100 m, until the edge of the map. It looks for no
  cover and no repair pad. End it with another order, as stock `CE2.cs` does with a `Guard` 40 s later [S]. The retreat
  an AI chooses by itself (section 1, `aggressiveness`) runs the same way.
- **`Retreat` with a group of markers names the way:** `order(%v, Retreat, "MissionGroup/Paths/Drone/Retreat");`, a group
  of three markers in stock `training3.cs` [S]. The vehicle drives at full speed to the nearest marker, then from one to
  the next, round and round [E, retail 1.000; not run].
- **`Attack`** sends the AI against one target; it lasts until the pilot's own next choice favours another (section 5).
- **An order given to a joined player's own vehicle drives it** while the order lasts, and `order(%v, Clear);` hands it
  back (`starsiege-cs-scripting`, section 8). The AI never targets or fires for a player's vehicle [E, 1.004; seen
  once in a run]. A use of it: a key that makes the player's vehicle follow his selected target. A `remote` function on
  the server takes `%x = getCurrentTargetID(%v);`, returns when that is 0 (nothing selected), then gives
  `order(%v, guard, %x);` (`GSE_keyAdd.cs`, Mercurial and ShatteredStar). It has no `Clear`: give your copy a second key
  that hands the vehicle back [C; not run].
- **`order(%v, Attack, 0);` empties the AI's target at once; what follows is the AI's own choice** [R, retail 1.000
  server, 1.003r client]. A guard whose target is beyond its pilot's `activateDist` when the order is given goes back to
  its guard point and stays there; one whose target is inside `activateDist` by then takes it again within about 1 s and
  fights on ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2). An AI with no standing order takes a target again within 1-2 s, its
  earlier one rather than a nearer vehicle in the runs. So `Attack, 0` does not end a fight by itself; to end a chase,
  `Clear` and a new `Guard` [R, 1.003r] (a `Formation` order there: not run). Scripts that give it:
  [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2.
- **`HoldPosition`** on keeps the vehicle where it is, and its body does not turn; it still fires at what it targets
  [R, 1.003r and 1.004]. So the order holds the vehicle, not its fire: use `HoldFire` for that. A held tank's weapons
  are on its turret, which turns [R, retail 1.000 server]. Not known: whether a held Herc's torso turns, and at which
  bearings a held Herc hits ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2).
- **Stock also gives `HoldPosition` true to vehicles that are to move:** beside a `Guard` on a path (`HA1.cs`, the
  convoy and Harabec; `HA2.cs`, two patrols; `HA3.cs`, the Olympian, whose arrival the script then waits for), right
  after an `Attack` (`HB1.cs`, the patrols; `hc3.cs`) and after the squad menu's `Formation` (`missionStdLib.cs`,
  `onJoinOnMe()`) [S]. So it reads as "carry out the order, and do not leave it for a target", which fits section 5:
  the pilot of a held vehicle makes no `Attack` order of its own (a reading). Against it, `HB4.CS` halts a convoy on
  its path with `HoldPosition` true and lets it go 3 s later with false [S]. Not run: a held vehicle with a path order.
- **An `Attack` order releases a held vehicle;** switching the hold off is not reliable by itself. It sets held Hercs
  moving, with the hold switched off first or still on; `Clear` alone, or `HoldPosition` off alone, leaves them still
  [R, 1.003r, 1.004; retail 1.000 server, 1.003r client]. The stock campaign releases with `HoldPosition` false and an
  order beside it (`HA4.cs`) or one already standing (`CA1.cs`, `HB4.CS`) [S]: write both. Not run: a `Guard` order to a
  vehicle still held.
- **`HoldFire`** on keeps a shooter from firing, and off turns its fire back on [R, 1.003r]; with the word `on` it did
  not always hold [R, 1.003r]. It holds the fire, not the target: AI that have targeted each other and hold their fire
  keep closing on each other or circle each other. A proposal, in no script of the corpus, to part them:
  `order(%v, Attack, 0);` and at once a `Guard` or formation order, then `HoldFire` true again. An `Attack` order ends
  an earlier `HoldFire`, and a `HoldFire` given after it does not hold for good [R, retail 1.000]
  ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2). By the code an `Attack` order, `Attack, 0` too, switches `HoldPosition` and
  `HoldFire` off [E, 1.004]. That fits both runs, since the pilot's own next choice is an `Attack` order as well
  (section 5; the link is a reading): give the hold again after it. Unarmed AI on an `Attack` order ram their targets
  [R, retail 1.000].
- **`Cloak`**: `order(%v, Cloak, true)` and `false` cloak and uncloak an AI vehicle; the stock campaign gives it on
  vehicles the mission placed (`ce4.cs`: `order($harabec,Cloak,true);`) [S]. In the campaign the squadmates chosen on
  the campaign screen also cloak when the player cloaks. Not known: whether a vehicle owned through `setHercOwner()`,
  as a script's wingman is, cloaks when its owner does. **In multiplayer no callback tells
  a script of a player's cloak;** in the campaign and in training `vehicle::onAction` does, and through it the squad
  cloaks with the player [S, `squadActions.cs`; E, 1.004] ([`starsiege-cs-scripting/references/handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md)). Stock
  `training4.cs` polls `isCloaked($playerId)` from a scheduled check [S], and Orogogus's player presses a key bound to
  `remoteEval(2048, CloakOrder);`, on which the server orders the wingman's cloak (the `.cs` skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 11)
  [C]. **On a vehicle with no cloaking device the order does nothing,** and no message says so; an order within half a
  second of the last uncloaking is refused the same way [E, 1.004; not run]. So scan the components first, as the
  community does ([`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 11), or read `isCloaked(%v)` afterwards. Not run: `isCloaked()` on a joined player's
  vehicle, read by the server.
- **`UseActiveRadar`**: `order(%v, UseActiveRadar, true)` on a vehicle does not change what its own sensor sees. It only
  marks the vehicle as using active radar, which makes it easier for others to see; `false` takes the mark off. On a
  turret the order does change the sensor, active or passive [E, 1.004; not run]. Stock `CD4.cs` gives a hidden group
  `false` and, 5 s after it comes out, `true` [S].
- **`Formation`**: the slots come from `newFormation(name, x,y,z, …)`, and the group's leader assigns them; `MakeLeader`
  makes a vehicle its group's leader [E]. Stock sets a formation up in three calls: make the leader, set its speed, give
  the group the formation [S]. How the scripts keep and lead a squad: `starsiege-cs-scripting`, [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 15. **The
  members do not take the leader's `Attack` target:** each picks its own [E, 1.004; not run]. Not run: whether the
  engine names a new leader when the leader is destroyed. **A follower is not driven while no player is near:** when it
  and its leader are both farther from every player than vehicles are shown (about 1200 m, up to 1700 m diagonally
  across the map), the server sets it on its place beside the leader again and again [E, 1.004; not run]. A follower
  that is just turning at that moment can afterwards stand for good while its leader drives off [E, 1.003 and 1.004;
  seen in a modified 1.003 build, not run on a retail exe]. A new order should wake it, the `Formation` order once more
  for example (a conclusion from the code). So judge a formation near a player. Rock found the order unreliable and sent
  his Horsemen to positions of his own instead (section 8) [C].
- **`Speed`**, **`ZigZag`**: `order(%v, Speed, low);` slows an AI and `order(%v, ZigZag, false);` stops it dodging. An
  Olympian guard ran at 4.2 m/s on `low`, 8.1 on `medium` and 15.9 on `high` [R, 1.004]; any other word (`slow`,
  `fast`) or no word runs as `low`, and case and quotes do not matter (`Medium`, `"high"`) [R, 1.004]. So stock's
  `slow` (`CE3.cs`) is `low`.
- **To land a flyer, order it to one marker on the ground:**

  ```
  order(%flyer, Guard, "MissionGroup/LandingPad");     // one marker, standing on the ground
  ```

  - Stock lands its ships this way (`hc1.cs`, `CE3.cs`, `CA1.cs`). No `ShutDown` is needed: `hc1.cs`'s transports get
    none, stay 30 s and leave on a `Guard` to another marker [S].
  - The flyer brakes over the marker, comes down and stands there with its engines off. `vehicle::onArrived()` runs when
    it is down, not when it is over the marker. A marker in the air gives a hover at the marker's height [E, 1.004;
    R, a rebuilt 1.004, not stock].
  - **`getPosition()` gives a flyer's middle, not its underside.** A cargo ship that stood on the ground read 8.7 m above
    it; its shape is 16 m high [R, a rebuilt 1.004, not stock].
  - On a stock server a Terran Dropship was sent to a nav marker 5 m over the ground. It stopped with its middle 12 m
    above the marker, so 17 m over the ground, and stayed there [R, retail 1.000 server]. Its shape is 35 m high, so it
    probably stood on the ground (worked out, not seen). A marker on the ground was not run there.
- **What does not land** [E, 1.004; R, a rebuilt 1.004, not stock]:
  - a flyer ordered to a group of two or more markers: it flies over each in turn, round and round, as with
    `FlyThrough` on;
  - one with `FlyThrough` true: it passes a single marker once and flies straight on;
  - one ordered to three numbers (`Guard, x, y, z`, above; the checker warns).
- **To fly a route and land at its end,** give a new order at the last marker, in `vehicle::onArrived()` [C].
  dun_Starscaper's `dropship.cs` sends the ship along the group, then gives `Clear` and `Guard` on the last marker
  alone; the handler then runs a second time for that marker, so his has a flag. Nightfall's
  `CTF_Balance_of_Power_Revision.cs` sends its ship from marker to marker with `FlyThrough` true, and gives `FlyThrough`
  false with the last one.
- **`Height`**, **`FlyThrough`**: flyers only [E]. `Height` takes the lowest and the highest flying height
  (`order( $dropship, Height, 15, 55 );`, stock `HA2.cs`) [S]. A flyer given none hit a hill on its round after about
  three minutes [R, a rebuilt 1.004, not stock].
- **A flyer that climbs to a higher marker does not look ahead** [E, 1.004; not run]: it rises just fast enough to be at
  the marker's height when it arrives, and flies into a hill or a building on the way. Level or on the way down it looks
  ten seconds ahead, but only for the ground and for `.dis` buildings, not for `.dts` shapes such as towers.
  - Put a marker above each ridge, not only behind it, and give `Height` a larger first number: too near to the ground a
    flyer climbs, whatever else is true.
  - Give each flyer a marker of its own: in 11 minute battles 20 to 32 flyers were lost with no enemy involved, most of
    them near the marker where several gathered [R, 1.004 among others; the cause is not settled].
- **`ShutDown` drops a flyer that is in the air:** "IF YOU SHUTDOWN THE FLYER, IT SMACKS INTO THE GROUND" (Dynamix's
  comment in `HA3.cs`, over a line switched off) [S].
  - **`ShutDown` false drops it just as true does** (the checker warns, unless a `Guard` follows) [E, 1.004; R, a
    rebuilt 1.004, not stock]. The next `Guard` is what takes it up again: stock `CE3.cs` and `HA3.cs` write `ShutDown`
    false and then the `Guard`, `CA1.cs` gives the `Guard` alone [S].
  - **`ShutDown` with `Speed` `high`: the first touch of the ground destroys the flyer** [E, 1.004; R, a rebuilt 1.004,
    not stock: a Banshee 8 m up]. Stock `hc1.cs` gives both orders to the transport it names `dead` [S]. At the speed
    they start with, two Banshees dropped from 100 m were damaged and not destroyed [R, the same].
  - Stock gives it to a ship that has landed: `CA1.cs` in `vehicle::onArrived()`; `CE3.cs` gives `Speed` `slow` there
    (it runs as `low`) and `ShutDown` 3 s later [S].
- **Engines shot out do not surely bring a flyer down;** the `ShutDown` above does. It falls once its lift is smaller than
  its weight [E, 1.004; not run]:
  - The lift is multiplied by the mean health of four engine places; a place the vehicle does not have counts as whole.
    It is halved when one is under 10 percent, and divided by 8 when two or more are.
  - For the Terran Dropship the code does not settle whether two dead engines are enough.
  - How hard it lands: belly down, only what is faster than 15 m/s counts, times its mass. On its back it is destroyed at
    once. Whether a whole dropship lives through a fall at full speed is not worked out.
  - What a script is told of it: `starsiege-cs-scripting`, [`handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md), "When `vehicle::onDisabled(%veh)` runs".
- **`HoldPosition` makes a flyer hover where it is, true and false alike** [E, 1.004; R, a rebuilt 1.004, not stock]:
  one on its way stops there, and one that has landed climbs into the air again.
- **A Herc or tank that is shut down is woken only by `ShutDown` false,** not by a new order:
  `order(%v, ShutDown, false);` `order(%v, Guard, "MissionGroup/NavPoints/NavAlpha");`. Stock wakes its sleeping
  vehicles so (`HA3.cs`, `HB4.CS`, `HE1.cs`) [S]. While it is off, it stands still and looks for no new target; an order
  given meanwhile is kept and carried out once it has power, so which of the two comes first does not matter [E, 1.004;
  not run]. `isShutdown(%v)` reads the state. A joined player can switch his own vehicle on again with his reactor key
  [E, 1.004; not run].
- **An AI never goes to a repair or ammunition pad by itself** [E, 1.004], and a stock pad serves only a vehicle that is
  shut down [S]. A script does both. Gen. Raven's `Artificial_Intelligence_01.cs` orders the AI to a nav marker on the
  pad, `order(%this,guard,%pad);`, and in `vehicle::onArrived()`, when `%where` is a pad [C]:

  ```
  order(%this,clear);
  order(%this,shutdown,true);
  schedule("order("@%this@",shutdown,false);",15);
  schedule("order("@%this@",guard,$path1);",16);
  ```

  - **When to send it:** the same script keeps `%v.weaponcount = getWeaponCount(%v);` from when the AI is made, and counts
    again at the end of each path and 4 s after each kill. Fewer means that a weapon has been shot off: the AI goes to
    the nearest pad [C; not run].
  - **A shorter stop, after each fight** (`WAR_City_on_the_Edge.cs`, no author named): `vehicle::onMessage()` returns for
    a player's vehicle and orders an AI to a marker on the pad. `vehicle::onArrived()` there schedules `ShutDown`
    true after 1 s and false after 5 s, and gives the guard path at once. The pad's trigger has a class of its own that
    returns for players and fills up fast:
    `Zen::work(%this, %object, 1000, 1000, 0, true);` [C; not run]. In your copy test `%message == "TargetDestroyed"`
    first: his handler sends the AI off at any message.
  - The pad's plate is one more obstacle to the AI, so it may walk round it instead of onto it [E, 1.004]: try the pad.
  - Who is served, and how long: [`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), "The Zen, heal and ammo pads".
- **`Rotation`** (a number or `true`) deals the formation slots of the group out again, as the leader's `Formation`
  does [E, 1.004; not run]; no script of the corpus uses it. **`Acknowledge`** only plays the acknowledging radio
  message [E, 1.004; not run]: stock `missionStdLib.cs` gives it to the campaign's squadmates, after the squad
  menu's `Guard` on the player's target and after its halt (`orderSquadMate($Order::Recipient, Acknowledge, True );`) [S].
- **`orderFreq`: what is taught, and what runs and code show.** Dynamix's comment calls it the seconds "between order
  evaulations" [S], and scripters read it as how often the pilot looks for a new order. In the runs an order worked at
  once: `Attack` on a guard called `vehicle::onTargeted` inside the `order()` call, and `Attack, 0` emptied the target
  in the same tick [R, retail 1.000 server]. `orderFreq` 10 against 2 did not slow target picks after a swap or a kill
  [R, 1.003r; retail 1.000 server, 1.003r client]. The game sets this clock and never asks it [E, retail 1.000 and
  1.004]. So set it, as every stock block does, but do not count on it to make an AI quicker.
- **A new target after a kill is a `targetFreq` matter:** the pilot weighs its possible targets again every
  `targetFreq` seconds [S].

### How an AI finds its way

[E, 1.004; not run, where no other mark stands]

- **It plans no route: it drives straight at its goal** and feels ahead with straight test lines, 40 m long for a slow
  vehicle and longer for a fast one. It goes round what they meet. The way round a large building, or out of a street
  closed at its far end, it does not know. That fits the reports of AI lost in cities and behind steep hills [C]
  (section 6). So lay the way yourself: a group of markers round the obstacle, given as the path of a `Guard` order.
- **Nothing tells it that it is stuck.** A touch with scenery makes it turn, several in a row make it back off. A touch
  with another vehicle it ignores while it drives, so two can push each other for good. With 72 computer vehicles on
  `WAR_Martian_Standoff` nine, in three runs together, stood still for a minute or longer near their base; on a flat
  field with nothing on it none did [R, 1.004]. Why they stood is not known.
- **A script finds a stuck AI by comparing its position at several checks,** as `OVStdLib.cs` does
  ([`starsiege-cs-scripting/references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 4) [C]. No callback tells of it.
- **It turns before it drives:** with the goal more than 45 degrees off its nose it turns first. Most tanks drive
  backwards to a goal behind them, a Herc only to a near one.
- **A place in a formation can lie inside a building:** it is an offset from the leader, and nothing tests it.

## 5. What an AI can target

- **Only what shows on its sensor, or what attacks it.** A vehicle with any radar sees almost every vehicle within the
  radar's range. An AI's sight is its vehicle's sensor (`datSensor.cs`: the Olympian's has an active range of 1500 and
  a passive one of 700 [S]); what a sensor's values do is in `starsiege-data-scripts`.
- **A low-RCS vehicle is not seen:** the AI did not see a player's stealth Predator [R, 1.003r] (an armor's `RCS_MOD`
  in `datArmor.cs` is added to the vehicle's).
- **A cloak hides a vehicle only from an AI that has not taken it as its target yet** [E, 1.004; not run]. An AI that
  has it as its target already keeps it when it cloaks, and goes on firing. An AI with no target can still take a cloaked
  vehicle that is closer than about 40 m. So if a cloak is to shake off the AI on your map, a script has to take the
  target away, with `Clear` or `Attack, 0` (section 4) [not run on a cloaked target]. How a script learns of a cloak:
  section 4, `Cloak`.
- **A script can take a vehicle off radar,** `setVehicleRadarVisible(%v, false);`, and then no AI or turret has it on
  its sensor [E, 1.004; not run]. What the command hides from players: `starsiege-cs-scripting`, [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md),
  section 4.
- **An AI with no sensor takes no target by itself:** an Olympian guard with its sensor mount empty never targeted or
  fired at a player 250 to 600 m off, where the same vehicle with its stock sensor did [R, 1.003r]. Not run: whether
  it attacks on an `Attack` order or fires back at an attacker.
- **How a pilot picks its target** [E, retail 1.000; not set against a run term by term; where a run differs, the run
  stands] (the points: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2). Every `targetFreq` seconds it scores the hostile vehicles and
  turrets on its sensor that are closer than `activateDist`; the target it already has stays in the list out to
  `activateDist` + `deactivateBuff`, so `deactivateBuff` only keeps a target and never adds one. A target scores higher
  when it is nearer, ahead, in line of sight, targeting this vehicle, or already the target, and when fewer others are
  on it; an unarmed one scores lower; a lower `skill` adds more chance. The current target starts each choice with its
  last score, which decays by 0.95 per choice, so with no rival it is kept beyond the list's range. Without
  `HoldPosition` the winner, if it is not the current target, becomes a new `Attack` order, so `order(%v, Attack, %X);`
  lasts only until the next choice unless `%X` also wins; on `HoldPosition` it only becomes the target, with no order.
  With no target and no `HoldPosition`, the first hostile within 40 m is attacked at once. The vehicle's class, the
  damage it has taken and who hit it last are not in the choice. One run the reading does not explain: a guard that kept
  its old target (section 4; [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2).
- **A turret picks its target by another rule** [E, 1.004; not run]. An enemy that faces away from it and creeps wins
  over one that is shooting at it, whatever the distance, the weapons and the line of fire; one that stands still gets
  nothing for that. And a turret can hold on to a target that has left its reach, until that is destroyed, or the turret
  is out of ammunition, changes its team or is ordered onto another: `order(%turret, Attack, %v);`. In a stock battle of
  11 minutes one to three of the vehicles the turrets destroyed were of their own side [R, 1.004].
- **The maneuver it flies at its target** is weighed about every 15 seconds from circle, flank, snipe, ram and straffe,
  with fixed rules after: no ram on a target that is not a vehicle, a ram when it has no ammunition and no charge left,
  and an artillery vehicle always snipes [E, drafts of retail 1.000's code; not run] (the inputs: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md),
  section 1).
- **A Herc or tank that snipes stays 150 to 350 m from its target, whatever weapon it carries** [E, 1.004; not run]: a
  weapon with a longer range does not make it stand farther off. Too near or too far, it drives along the straight line
  between the two. Only on arrival does it test whether a hill is in the way; if one is, it goes straight in instead.
  Artillery is different (below).
- **A drone never picks a target by itself** [E, 1.004; seen in a modified 1.004 build's logs]: a vehicle whose
  definition is a drone (`newDrone`) skips the sensor update on the server, so it does only what it is ordered, or
  follows its formation leader. In the campaign, HA2's drones (a drone leading) had no target, and HA0's recovery
  drones in a Minotaur's formation had one object as their target, not the player [E, 1.004; seen in the same logs].
  A drone that runs into a player is following its leader through the player's place.
- **A computer flyer never picks a target and never fires by itself** [E, 1.004; an armed Banshee with a pilot, shot at
  by two Hercs, took no target: R, a rebuilt 1.004, not stock]. Only a Herc's or tank's update asks the pilot whom to
  attack, when to fire and how to move, so a flyer flies by `Guard`, `Height`, `Speed` and `FlyThrough` alone; an
  `Attack` or a `Clear` order to one is dropped [E, 1.004; not run]. AI Hercs do take a flyer as their target
  [R, a rebuilt 1.004, not stock].
- **An artillery gun ordered onto a target beyond its range drives there by itself** [E, 1.004; R, a rebuilt 1.004, not
  stock]. A Nike ordered to attack a Herc 5600 m off set out at once, began to fire at just under 5000 m, still driving,
  and stood still 120 s after the order, at 2800 m: the order is run again every 120 s, and the gun was then in range.
  - `HoldPosition` true, which keeps a Herc where it is (section 4), did not stop this drive when given straight after
    the `Attack` [R, the same].
  - To keep the gun where it is, take its target away when the message `ArtilleryOutOfRange` comes, as stock `cd1.cs`
    and `CE3.cs` do with `Clear` [S]. When it is sent: [`starsiege-cs-scripting/references/handlers.md`](../skills/starsiege-cs-scripting/references/handlers.md),
    `vehicle::onMessage`.
  - When the building it was ordered onto falls, the gun drops the target and the order, takes up an earlier one (a
    `Guard`), and its `HoldPosition` and `HoldFire` are off too [E, 1.004; not run]: give the next target and the hold
    again in the building's `structure::onDestroyed`.
- **A target ahead or astern is taken over one abeam** [R, retail 1.000 server], in line with the reading's term, a
  sine of the angle off the nose [E]. Between one ahead and one astern, the one ahead mostly won.
- **A target driving north was taken over one driving south or standing,** by a pilot that faced north itself [R, retail
  1.000 server]. In the code it is north on the map that counts, not the way the pilot faces [E, retail 1.000 and 1.004;
  not run with a pilot facing another way]. A tie between two equal standing targets is broken by something fixed, not
  by the order the vehicles were made in. Not known: what breaks it.
- **A target that has the pilot as its target is taken first** [R, retail 1.000 server]: the one whose
  `vehicle::onTargeted` had named the pilot's vehicle, at equal distance.
- **Fewer others on a target, perhaps; being hit first is not a rule for the pick** [R, retail 1.000 server]
  ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2).
- **An AI Herc or tank fires only when the straight line from the middle of its own body to the middle of its target is
  free** [E, 1.004; not run]. Behind a wall that hides its lower half it holds its fire, though its guns look over the
  wall; and an enemy that shows only its top is not fired at. For a map, worked out from that: a wall of about 3 m close
  in front of an AI Adjudicator silences it, one of about 5 m an Olympian (their middles are 2.9 m and 4.9 m up,
  `hercColl` in their data files [S]). Not known: whether artillery is bound by it.
- **AI change targets in mid-fight** when the choice favours another enemy [R, 1.003r]. A script that wants an AI to
  keep one target orders it again (next item); a 2002 admin stopped the change by zeroing pilot fields, removing the
  sensors and choosing targets by script [C] (the team-play item below).
- **Scripts that want a certain target order it again** [C]: every AI whose target is destroyed gets `TargetDestroyed`
  in `vehicle::onMessage`, whoever destroyed it, so one handler retargets all the attackers of one victim. The next
  target is the script's own choice: Dolf Kooz's `pickPlayer()` (random players; his handler whole:
  [`starsiege-cs-scripting/references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 12), Orogogus's `findNearestFoe()` (the nearest of the other
  team), stock `CC3.cs` [S] (the forms: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 4). A boss that turns on whoever shoots him, at
  most once in 2 s: [`starsiege-cs-scripting/references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 12 [S, beta; not run].
- **Re-ordering the same target did not help idle attackers** [C]: the OV authors found it did not, and their later
  `OVStdLib.cs` chose a fresh target instead and named a cause, structures with Script Class "target" that are not
  Targetable ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 4).
- **AI pick no structure but a turret as their own target.** In the stock WAR maps, whose win is destroying the
  buildings, the AI ignore every structure besides turrets (stock `WAR_Martian_Standoff.cs` orders its six AI Hercs to
  `guard` paths and gives no `Attack` order) [S], as the reading above has it. A turret is the exception because it
  attacks enemy vehicles: the AI fire back (the reading's score for a target that targets this vehicle).
- **A turret's weapons can be destroyed even when the turret cannot.** A turret carries weapons on mounts (the
  editor's turret page: "Weapon........ Left:", "Right:", "Top Left:", "Top Right:", `itag.strings.cs` [S]), and the
  weapons take damage of their own. A flag in the map makes the turret itself destructible or indestructible
  (indestructible in the WAR maps; "Turrets are indestructible" in the OCC maps' and Canyon Crusade SE's rules text
  [C]); it does not keep the mounted weapons from being destroyed, and a turret whose weapons are gone attacks
  nothing. Not known: which editor box is the flag; whether AI go on targeting a turret that is shut down or has lost
  its weapons.
- **Stock WAR takes its turrets off-line by script:** each generator's `structure::onDestroyed` gives
  `order( "MissionGroup/redBase/t1", shutdown, True );` (`WAR_Martian_Standoff.cs`; its rules text: "Destroy nearby
  power generators to bring the turrets off-line", `IDMULT_WAR_TURRETS`) [S]. Not known: whether the engine links a
  generator to a turret by itself; a map that wants the link writes it so.
- **An `Attack` order on a structure is carried out**, and the structure's handlers see the AI [R, retail 1.000 server,
  1.003r client]: `structure::onAttacked` and `structure::onDestroyed` name it as attacker and destroyer. It gets no
  `TargetDestroyed` in `vehicle::onMessage` then, and takes another vehicle as its target by itself at once. The order
  held while it was tested: for about 20 s, until the generator fell in one run and until the AI itself was destroyed in
  the other, an Olympian kept the generator as its target, though a hostile one 400 to 570 m off, inside its
  `activateDist`, was hitting it [R, the same]. So attackers of structures get their next target from the structure's
  handler, the order given there at once, as stock `HA4.cs` does [S] and `OVStdLib.cs` 3.5 [C] ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md),
  section 4). Not run: a turret target; a structure with Targetable off (which leaves the AI idle by the OV authors'
  finding [C]).
- `vehicle::onTargeted` fired once for each target taken, not again while the AI kept firing at the same one
  [R, 1.003r; seen in one run, not shown as a rule]; a guard flipping between two targets fired it at each flip
  [R, 1.003r]. When it fires for an ordered target: section 7.
- **Team play in detail.** The engine reads `$server::TeamPlay` once, when the server starts, and sets the hostility
  from it: team against team, or all against all [E, retail 1.000 and 1.004]. A map's `setDefaultMissionOptions()`
  runs only in the Create Game screen, so on a dedicated server only the server file's value counts [E]
  (`starsiege-cs-scripting`, section 2.2). Deathmatch has no teams: AI of one colour fought each other there, Red
  [R, 1.003r] and Purple [R, retail 1.000], and two Red AI that fought in deathmatch did not with
  `$server::TeamPlay` true in the server file [R, 1.003r]. Red is the colour `DMstdLib.cs` gives every player's
  vehicle; a script's AI keeps its own (`starsiege-cs-scripting`, section 3). Whether team-mates' hits do full damage
  is the server setting `$server::TeamDamage` ([`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 3).
- **A script that chooses the targets also decides what the AI do when it has none** [R, retail 1.000 server, 1.003r
  client]. Pilot fields at 0 and no sensor alone did not keep one colour's AI apart in deathmatch: such AI took no
  target for minutes, then each other. With the script ordering `Attack` on its chosen target each round, the AI took
  each other only while the script had no target to give (the player dead or out of range). Rock's Four Horsemen do
  this, and re-issue the route order when one AI hits another (section 8) [C]. `HoldFire` alone does not do it
  (section 4: it holds the fire, not the target).
- **To make an AI leave a vehicle alone, in deathmatch too, name that vehicle as its owner:**
  `setHercOwner(%ai, %friend);`. The AI named first then does not pick the second as its target. Stock `CE2.cs` uses it
  so [S]:

  ```
  setHercOwner("MissionGroup/Metagens/Alpha", "MissionGroup/Convoy");      //keep the metas from killing the convoy
  setHercOwner("MissionGroup/Metagens/Alpha", "MissionGroup/Imps/Flyers"); //keep the metas from killing the escape
  ```

  - A second call for the same AI adds an owner, as the two lines show: one line for each vehicle or group it must
    leave alone [S]. The lines name the vehicles there are when they run: `CE2.cs` writes both again for a squad mate
    who turns traitor and joins the Metagens later [S]. Do the same for an AI that respawns.
  - For a turret the command is `setTurretOwner(%turret, %vehicleId);` (`starsiege-cs-scripting`, [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md),
    section 4).
  - Either name may be a group. Orogogus's wingman script gives it for each wingman and its player,
    `setHercOwner(%herc, %vehicleId);` [C]. The C&D maps give a player's AI group as both,
    `setHercOwner(%player.group, %player.group);`, and then the group and the player's vehicle [C].
  - The code agrees: the choice skips what is on the AI's own list [E, retail 1.000 and 1.004; not run]. Not known:
    whether an AI named second spares the first as well.
- **An AI made neutral attacks nothing** [E, retail 1.000]: `setTeam()` with anything but a team's starred tag
  (`*IDSTR_TEAM_RED`) or its full name (`"Red Team"`) makes a vehicle neutral (`starsiege-cs-scripting`, section 3);
  a new Herc is `Yellow Team` before any `setTeam()`.
- **An AI that leaves everyone alone until it is shot:** keep it neutral, `setTeam(%ai, "Neutral");`, and at the first hit
  give it a team other than the attacker's (`Imp Valley.cs`, mike the goad) [C]:

  ```
  function vehicle::onAttacked(%this, %attacker)
  {
     // ... the lines of the library's vehicle::onAttacked() stay here, above the additions
     if (getTeam(%this) != false) return;         // it has a team: awake already, or a player's vehicle
     if (getTeam(%attacker) == "Red Team") setTeam(%this, "Blue Team");
     else setTeam(%this, "Red Team");
  }
  ```

  The test makes it run once: `getTeam()` of a neutral vehicle returns `False` [R, 1.004, 1.003r and 1.000]. From then
  on the AI is an enemy of every other team too, not only of the one who shot it (without team play, of everyone).
  `formations.cs` (no author named) does the same for an AI that is shut down, and wakes it with
  `order(%this, shutdown, false);` [C]. Not run: how soon the AI fires back.
- **`vehicle::onSpot(%spotter, %target)` is the artillery spotter's event**, not "the AI has seen something": the three
  stock definitions are campaign artillery missions, where it hands the target to the guns (`artAttack(%target)` in
  `HA4.cs`, `setArtilleryTarget(%target)` in `ha6.cs` and `CA4.cs`) [S]. For "has it picked a target", use
  `vehicle::onTargeted` (section 7).
- **A ram is reported the other way round:** when AI Hercs ran into a standing Herc, `vehicle::onAttacked` named the
  one that rammed as attacked. Detail: [`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 8.

## 6. How many AI a server holds

The measured values and the server admins' reports behind this section: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 5.

- **Usually the game becomes unplayable at around 30 AI.** The load comes from the number of objects in the map and
  from the `…Freq` values of the pilots.
- **The limit a player meets may be the client's, not the server's:** a 1.003r server held over 90 AI where a client
  joined to it ended at about 60 [R, 1.003r]; an OpenGL client went further [R, 1.003r client, retail 1.000 server].
- **The terrain in view sets a client's frame rate more than the AI do** [R, retail 1.000 server, 1.003r OpenGL
  client]: fights in front of the client gave no step in its frame rate; a large crowd 1 km off lowered it. SCENERY
  DETAIL: the `.cs` skill's [`script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md) 9.
- **With more AI each one does less:** they fire less often and change heading and speed less often [R, retail 1.000
  server, 1.003r client: their mean speed fell with the count, and the hits per AI fell past about 24 AI].
- Many AI on one target re-pick more slowly: section 4, "Many AI on one target".
- **How overload shows:** the AI's response time degrades. With `LOSFreq = 0.1` they come to act as if it were 0.5 or
  1.0 before the game ends; the pilot values do not change. Nothing in the console says so: it shows in play. The
  usual practice on long-running servers was a mission change every hour and a full restart every day.
- **A freeze of about 30 s every 2 minutes is not AI load:** a server whose file leaves `$Server::HostPublicGame` and
  `$ServerHeartBeat` unset (both true by default; no stock server file sets them) looks the master servers up on its
  main thread, and joined clients freeze meanwhile [R, 1.004; E, 1.004]. Set both false
  ([`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 7).
- **Under load the clients go out of step with the server**, in more ways than network lag: a hit effect plays on a
  shot that missed; a shot drawn going on into the horizon does damage, most of all on fast vehicles and on shots at a
  Herc's legs (they swing like a lever, so the feet of a slow Herc still move fast); AI move in bursts, slow down and
  fire less; the client stops responding. A server with nobody joined keeps exact time [R, 1.003r]: this shows only
  with clients joined. Not known: which load, or how many AI, brings each on.
- **Why far vehicles jump and shots are missing in a big fight** [E, 1.004]: what the server tells a player's game has
  to fit into small packets. His own vehicle and his target always go in, then near vehicles before far ones; the rest
  waits. A vehicle that was left out moves up each time, a shot does not, so many a shot has hit before his game hears
  of it. With about 50 AI and the largest packets, about half of the vehicles and one shot in ten or fewer got into a
  packet [R, a modified 1.003 build at the stock limits]. What helps: the packet settings on both sides
  ([`starsiege-cs-scripting/references/script-kinds.md`](../skills/starsiege-cs-scripting/references/script-kinds.md), section 4.1), fewer AI, and AI spread over the map: only those
  within about 1,200 m of a player are sent to him.
- **Cap the number:** community AI servers cap it with a fixed `$maxAI` or a ratio to the player count [C]
  ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 5).
- Reported by server admins [C]: large numbers of AI make servers unstable after a few map cycles; AI flyers only
  behave on a server that is not dedicated; AI get lost in cities and behind steep hills (Rock). Crash causes, an
  `order()` given after a held AI's target was deleted (stock 1.004) among them:
  [`starsiege-cs-scripting/references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md), section 8.
- **The "Error allocating virtual memory ... 120 MB free disk swapfile space" box on a server with about 200 AI** is
  not memory running out: the game can keep track of 200,000 pieces of memory, and the list is full [E, 1.003 and
  1.004; seen in a modified 1.003 build]. Disk space and RAM play no part. The server stands still until somebody
  clicks OK, then it ends. Use fewer AI, give each vehicle its pilot once, and restart the server between long sessions
  ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 5).
- Believed, not seen in a run: Hercs with more weapon mounts and pilots with lower `…Freq` values weigh more, on the
  server and on the clients in different ways.
- **AI the script makes must be removed by the script** (the rules above): vehicles left behind cost memory at every
  mission change, never given back [R, 1.003r and 1.000]. The ways that work: [`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 3.

## 7. Testing AI

- **One player's drop-in per mission starts the AI;** the player may leave after it. It must be a player's drop: a
  scripted `drop()` does not count ([`servers-and-lifecycle.md`](SERVERS_AND_LIFECYCLE.md), section 2).
- **A shooting test:** give the shooter high `accuracy` so the shots connect; spawn the vehicles facing each other,
  within the Herc's radar or weapon range, never below the map. The weapons are not hitscan: a projectile has a speed
  and a range (`datProjectile.cs`: the Olympian's EMP 700 m/s and 1000 m, its Blaster 500 m/s and 1200 m [S]). Slow
  the vehicles so that they do not dodge: `order(%v, Speed, low)`, `order(%v, ZigZag, false)`, and for a target
  `order(%v, HoldPosition, true)`; or use a heavy Herc with the smallest engine, built in the game and copied with
  `cloneVehicle()` (no command sets a live vehicle's loadout). A target given no `setPilotId()` is not a still one
  (section 3).
- **Counting hits:** each projectile that hits is one `vehicle::onAttacked` [R, 1.003r].
- **Seeing whether an AI is aware of a vehicle:** `vehicle::onTargeted(%targeted, %targeter)` fires on the server when
  an AI targets a vehicle, even when it does not attack [R, 1.003r]. For an ordered target it is not reliable: an
  `Attack` order to an AI with no earlier order sets the target without it, and one given to an AI on a `Guard` order
  calls it inside the `order()` call [R, retail 1.000]. Wait on `getTargetId()` for the ordered target. Log
  `onTargeted` beside `onAttacked` in every AI test: it tells an AI that has not seen its enemy from one that sees it
  and does not fire. (`vehicle::onSpot` is not that event: section 5.) Not run: an `order()` given inside
  `vehicle::onTargeted`.
- **`$Gui::DebugAI`** (a client variable, in no script of the corpus) only lets the HUD write a contact's name above
  its box at any distance, not just within 250 m [E, retail 1.000]; it shows nothing of an AI's thinking [R, retail
  1.000 and 1.003r clients].
- **A map for trying orders without the console:** [OF] Pincushion's `AI_Test.cs` (2000). Scan one building to drop an AI,
  others to choose its target (AI, player, turret, building, path) and to give it an order: `Attack`, `Guard`, `Clear`,
  `Cloak`, `ShutDown`, `HoldFire`, `HoldPosition` or `Speed`. Scan an AI to make it the one that gets the orders. Every
  order and every `vehicle::onMessage()` is printed to all [C; not run]. Its Retreat and ZigZag buildings do nothing:
  `doOrder()` has no branch for them.
- **Finding a load threshold:** add Hercs slowly, a few at a time, and let the test run at each step until something
  changes.
- **One run proves little:** in two runs of the same mission on the stock game the same vehicle's way differed by up to
  several kilometres, and other vehicles died [R, 1.004]. The game's random numbers start from the clock. So change one
  thing at a time, and run each side several times.
- A vehicle that does not show on radar and does not fire is not a target (section 5): a player watching from one
  does not disturb a test.

## 8. Script-driven AI: Rock's two surviving scripts [C]

A script can take the target choice and the shields off the pilot. The oldest surviving scripts that do so are Rock's
(rockshq.com), and their whole account is in [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6; the other community shield loops are in
section 7 there.

- **How a script reaches AI vehicles in a deathmatch chain:** stock `DMstdLib.cs`'s `vehicle::onAdd` returns early for
  a vehicle that is no player's. Rock's copy of it in his server admin package (`RocksDMlib.cs`) comments that
  `return` out and adds one call of his own, so his code runs for AI vehicles too.
- **Four Horsemen v1.1** (2002): four AI on ids 34-37, `skill` and `accuracy` 1.0, whose targets the script chooses.
  Every 8 s and at each kill it orders each Horseman `attack` on the players within 800 m of the leader, nearest first.
  It moves them in a line of its own, `order(%horseman, guard, x, y, 0)` to positions it plots, because the
  `Formation` order "doesn't work well". It runs as written [R, retail 1.000 server, 1.003r client].
- **Killer Klones v2.0** (2001-2002): clones of each player's vehicle, ordered to attack that player, whose shields the
  script runs. At the vehicle's add it posts `IDACTION_SHIELD_FOCUS_ADJ` 1 to a vehicle with a SMOD (840). A loop every
  250 ms posts `IDACTION_SHIELD_TRACK` 1 to each such vehicle, and raises an estimate of the shield of each vehicle with
  a SCAP (845). Each `vehicle::onAttacked` lowers that estimate and, when it reaches 0, posts
  `IDACTION_USE_SHIELD_CAPACITOR`. Rock's per-shield estimate table: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6.
- **A pilot's `name` is shared by every vehicle on its id** [C]: Rock found that "you can't set a unique name on a
  clone"; the next vehicle given that pilot id renames them all.
- **Rock's rule for a linked list of vehicles** [C]: "make sure you create objects BEFORE you link them, and then
  unlink objects BEFORE you delete them"; a nonexistent object corrupts the list. A `for` loop over slot arrays did
  the same work about ten times as fast ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 7).
- **Other forms** [C]: Drake's `smodFocus()` in `duelStdLib.cs` posts focus six times and track once, soon after
  `setPilotId()`; the no-scap-pop data mod sets the SCAP's `selfDamage` to 0; a map may ban the parts with
  `allowComponent()` instead ([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 7).
- **The shield's direction:** the AI scripts above aim with `IDACTION_SHIELD_TRACK`; none of them posts a direction.
  `IDACTION_SHIELD_ROTATION_SET` sets one and `..._ADJ` adds to it, in parts of a turn, growing to the left: stock
  `keyMaps\HG.cs` binds `..._SET` 0 to numpad8 (ahead), 0.25 to numpad4 (left), 0.5 to numpad2 (behind) and 0.75 to
  numpad6 (right) [S], and a player's key with `..._ADJ` 0.125 turned the focus 45 degrees to the left [R, retail 1.000
  server, 1.003r client]. {GotLag?}'s `GLClient.cs` posts `..._ADJ` -0.2 once a second to its own player's vehicle [C].
  A posted 0.25 needs a sign, `"+0.25"`; without it the value arrives as whole turns, which is straight ahead [E, 1.004]
  (`starsiege-cs-scripting`, [`commands.md`](../skills/starsiege-cs-scripting/references/commands.md) 4, `postAction`). While tracking is on and the vehicle has a target, the
  tracking turns the shield back to the target; a posted direction does not switch the tracking off [E, 1.004]. Not run:
  a direction posted to an AI.

### Why the tracking is posted on a loop

**Each `IDACTION_SHIELD_TRACK` post turns the tracking over: on, off, on.** The number posted is not looked at. And a
new vehicle's tracking has no fixed start: it may be off or on. So one post switches it on for one AI and off for
another. A loop works for both [E, retail 1.000 and 1.004; not run]. That fits what the AI servers and Rock found.

- **While it is on,** the focus jumps to the vehicle's present target at once and follows it.
- **While it is off,** the focus keeps its direction on the vehicle, and turns with it.
- **With a loop of 250 ms** it is on for half of the time, so the direction is never more than about a quarter of a
  second old.
- **For an AI only another post changes it.** A target lost, destroyed or changed does not, nor does an order,
  `ShutDown` or a cloak. The new vehicle after a death starts afresh.
- **Do not post once at each `vehicle::onNewTarget` instead of the loop.** Every second target would switch the tracking
  off.
- **No command reads whether it is on,** nor which way the shield points.
- A proposal, in no script of the corpus and not run: two posts about 0.1 s apart, repeated less often than Rock's loop.
  Whichever way the tracking stood, it is on for one moment, and the direction is fresh.

**The capacitor an AI uses by itself** (the rules to know first) has no pause: while the shield is under 10 percent the
AI draws on it again and again. With stock's `selfDamage` of 0.1, one draw in ten fails, and a failure empties both the
shield and the capacitor [E, 1.004; not run]. That may be one reason why AI servers set `selfDamage` to 0 (a guess).

**A shield that an empty reactor switched off stays off on an AI** [E, 1.004; not run]. When the reactor cannot meet the
demand, a shield that is still charging goes off; a full one does not. A player can switch it on again with the Home key
(Pilot Guide) [S]. An AI does not: by itself its shield comes on again only when the hit points of its shield generator
change, by a hit or a repair. Until then it takes hits with the charge it had left. A new vehicle starts with its shield
on.

- **Do not post `IDACTION_SHIELD` to AI on a loop.** It is a switch: "Toggles Shield on/off, no number needed" (Dynamix's
  `Docs\Input.txt`, Aug 1998) [S]. A 1 does not mean "on", and no known command reads whether a shield is on, so each
  post may switch a good shield off.
- **What avoids it:** a reactor that can feed all the weapons and the shield of the AI's vehicle, or fewer energy weapons.

Not known: how fast a stock SCAP may be posted before it fails (its depot text: "Increasing risk of damage with each
use.", `Sim.Strings.cs` [S]), though Rock's script posts it about once in 34 to 50 quick hits (17 with one shield)
([`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 6); the SCAP rate the AI servers with the no-scap-pop mod used; whether shield posts to
AI are safe before a player has joined (Rock's AI are all made after a player's vehicle is added); what the tracking
does when the SMOD is shot away.

## Not known yet

No run or script has settled these; say so when a script depends on one: whether the retreat and maneuver choices read
in the code (section 1, `aggressiveness`; section 5) show so in play; whether the target choice read in the exe (section
5) holds in play term by term (two runs it does not explain: [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section 2); whether a guard called
home by an order fights again when the enemy comes near; whether an AI with no sensor attacks on an `Attack` order or
fires back when attacked; whether a held Herc's torso turns; whether a held vehicle drives a path it is ordered to guard
(section 4); what a `skill`, `accuracy` or `aggressiveness` above 1.0 does in play (Dynamix's range ends at 1.0);
whether a vehicle owned through `setHercOwner()` cloaks when its owner does (section 4, `Cloak`); whether a guard
ordered onto a vehicle follows it when it moves away (section 4); whether the pilot the exe reading gives a vehicle with
no `setPilotId()`, one given an id that names no block, and an editor vehicle left at 0 or set to "None" is the one that
flies it in play (section 3; the runs show only that a vehicle given no `setPilotId()` fights); which pilot flies a
vehicle kept over a mission change until a `setPilotId()` finds a block (the exe reading did not trace it).
