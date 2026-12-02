---
name: starsiege-ai-pilots
description: Set up, tune and debug AI pilots in Starsiege (Dynamix, 1999) - what each field of a Pilot block (skill, accuracy, aggressiveness, activateDist, deactivateBuff, the ...Freq values) and each order (Guard, Attack, HoldPosition, HoldFire, Clear, Formation, Speed) makes a computer-controlled vehicle do, Dynamix's ten default pilots (ids 0 and 16-24, usable with no block of your own), vehicles with no pilot, what an AI can target, how many AI a server holds and how to test AI. Use this whenever someone wants AI opponents, bots, guards, patrols, escorts or a server filled with AI in Starsiege, asks how to make AI harder, easier or less laggy, or why AI ignore a player, fight each other, will not hold still or react slowly - even if they only say "the bots" or "the computer Hercs". It builds on starsiege-cs-scripting, which holds what a script must type (the Pilot block's syntax, safe pilot ids, setPilotId, the order keywords, callbacks, the checker) and why AI stand still until a player drops in: load that skill too before writing or reviewing the script. For vehicle and weapon data use starsiege-data-scripts.
---

# Starsiege AI pilots: what the AI does with what a script gives it

Scope: computer-controlled vehicles in **Starsiege retail 1.000–1.004** (Dynamix, 1999) and the 2021 community exe
(written 1.003r): what each field of a `Pilot` block and each order makes an AI do, Dynamix's own default pilots,
vehicles with no pilot, what an AI can target, how many AI a server holds, and how to test AI.

**What a script has to type is not here.** The `Pilot` block's syntax, the pilot ids that are safe, `setPilotId`, the
`order` keywords and the words they take, the callbacks an AI fires and the checker that catches the mistakes are in
the skill `starsiege-cs-scripting` (its section 8, "AI vehicles: the script side") and in the reference
(`STARSIEGE_SCRIPTING.md`, section 6). Read that first when writing or reviewing a script; come here for what the AI
then does. Each fact has one home: a line here that only names a rule of the other side says where its detail is.

Evidence, in the order of trust: no mark, a rule of the game as experienced scripters teach it; **[S]** the stock
scripts Dynamix shipped; **[C]** community scripts and documents, credited by handle; **[R]** seen in a game run, with
the exe version; **[E]** read in the exe (it explains, it never overrules the others). "Believed" marks what
experienced scripters expect but no run has shown: say so when a script depends on it.

## The rules to know first

- **AI do nothing until the first player has dropped in**, and then run until the next mission load, players or not;
  no script starts them [R, 1.003r and 1.000]. Detail: `servers-and-lifecycle.md`, section 2 (in the scripting skill).
- **An AI is driven by its orders, not by `postAction`:** given an order, the pilot works the throttle itself and stops
  by itself; nothing needs posting. The stock missions move their AI with `order()` alone (`order` in
  53 stock files, 1,551 calls with three arguments; no stock mission posts an `IDACTION_` to a vehicle) [S].
- **AI do not use a shield modulator (SMOD) or a shield capacitor (SCAP) by themselves; a script posts it for them.**
  In competitive multiplayer the two are the "meta", an almost insurmountable advantage over a pilot who does not use
  them, and the AI cannot use them by default: AI servers kept AI at a high level with a loop that posted SMOD focus and
  SCAP to each AI by `postAction` (that loop is lost). The community's forms: Drake's `duelStdLib.cs`, right after
  `setPilotId(%newAI, randomInt(30,33));`, calls `smodFocus(%newAI)`, which posts `IDACTION_SHIELD_FOCUS_ADJ` 1 six
  times, 0.1 s apart (`schedule("postAction(" @ %vehicleId @ ",  IDACTION_SHIELD_FOCUS_ADJ, 1);", 0.1);` ...), then
  `IDACTION_SHIELD_TRACK` 1; a fragment in `dm_avalanche.cs` (mkhcybrids) posts from `vehicle::onAdd()`
  `IDACTION_USE_SHIELD_CAPACITOR` 1, `IDACTION_SHIELD_FOCUS_SET` 1 and `IDACTION_SHIELD_TRACK` 1, under a
  commented-out `schedule("actiontest();",1);` that repeated it each second [C]. **Shield tracking does not hold for an AI:**
  with no client involved, one `IDACTION_SHIELD_TRACK` post turns the focus toward the vehicle's target and leaves it
  there; it does not follow the target as a player's does. So the loop posts it again at each pass: each post turns the focus to the target anew (it is not a switch that
  the next post turns off), and that kept the AI's shields turned to their targets; set and forget does not (a single post, as `smodFocus()` makes, aims once).
  No corpus script posts `IDACTION_SHIELD_ROTATION_SET` or `_ADJ`. Rock was the first to do this, in his Four Horsemen (v1.1, lost; his
  description: he "disabled the stock AI by setting various pilot parameters to zero and deleting the AI-herc sensors"
  and "completely rewritten the algorithm within the script"); four Apocalypses, one the leader, in a DM-style game mode for any DM map; started in `onMissionStart()`, his loop went
  through a linked list of the four (`%veh1.next = %veh2;`), and at each vehicle assigned a new leader if the old one
  no longer existed, gave the vehicle the leader's target, posted the shield capacitor and shield tracking, and went
  on to `.next`. The list held the loop to very few AI Hercs. A `for` loop over slot arrays (`$redTeam[%i]`; the scripting skill's `patterns.md` 9) ran about ten
  times as fast, so a server kept more AI at that level. **SCAP has a cost an AI cannot weigh:** posted too often it fails
  (the "scap pop": a death message reads "%s's scap popped when fighting %s.", `deathmessages_rated_r.txt` [C]); posted
  too seldom, to keep clear of the pop, it is not used at the tactically right time. AI servers ran a "no scap-pop"
  data mod and posted SCAP at a high frequency: together they give the outward behaviour of a skilled player. The mod
  sets the SCAP's `selfDamage` to 0 (`newCapacitor ( 845 , ShieldCapacitor, 1500 , 25.00 , 0.0 );`, stock `0.1`), on
  the server: the data skill, rule 5. A map that keeps the field even bans
  them instead: Nightfall's `AI_CybriTron_Earth_Arena.cs` `allowComponent(840, FALSE);   //   SMOD SHIELD MODULATOR: AI
  DON'T GOT IT, NEITHER CAN YOU!` [C]. Movement stays with the orders (above).
- **A vehicle with no pilot of its own still moves and fires** [R, 1.003r]: leaving out `setPilotId` does not make a
  still target (section 3).
- **A pilot is ten numbers and a name, attached by id.** Ids 0 and 16-24 are Dynamix's ten default pilots, ready to use
  with no block of your own [S]; ids 1-15 belong to the single-player squad; your own blocks start at 28 (section 2).
- **Slow-reacting AI on a server that has run long is the server, not the `Pilot` block:** rewriting the `…Freq`
  values does not cure it (section 6).
- **Every AI vehicle a script makes stays after a mission change unless the script removes it** [R]: the clean-up is in
  `servers-and-lifecycle.md`, section 3.

## How to work on a request about AI

1. Pick the pilot: one of Dynamix's ten by id (section 2), or a block of your own (its fields: section 1; its id: 28 or
   more).
2. Make or find the vehicle, give it its team, pilot and group, and place it: the order of those calls and the
   skeleton are in `starsiege-cs-scripting` (section 8 and `references/patterns.md`, 1 and 4).
3. Give it an order (section 4). Expect nothing to move before a player has dropped in.
4. Cap the number and remove what the script makes (section 6).
5. Say what is believed and what a run has shown; the list at the end names what nobody has run yet.

## 1. The `Pilot` block: what each field makes the AI do

| field | what it does | stock values [S] | commonest in the 1,759 blocks that are not stock |
|---|---|---|---|
| `name` | shown when the AI is targeted; "the one that shows up on the overhead map or in the HUD if the AI has been scanned or is on the same team. (If an enemy AI has not been scanned, it will be listed by the name of its vehicle, instead)" (Orogogus's tutorial, part 3) [C]; an enemy AI not scanned showed its vehicle's name (`Olympian`) on a joined client's HUD [R, retail 1.000 server and client, deathmatch]; left out in about one block in four | none in the default pilots | |
| `skill` | "float; 0.0 - 1.0 high" [S]; which part of the enemy it aims at (below) | 0.1 to 1.0 (one block has 2) | 1.0, 0.5, 0.4 |
| `accuracy` | "float; 0.0 - 1.0 high" [S]; how well it leads a moving target (below) | 0 to 1.0, never above | 1.0, 0.4, 0.5 |
| `aggressiveness` | "float; 0.0 - 1.0 high" [S]; what it changes is not known; the default pilots named "Aggressive" have 0.8, the "Cautious" 0.2 | 0.1 to 2 | 1.0, 0.5, 0.9 |
| `activateDist` | "float; distance in meters" [S]: "the distance at which the AI will sense an enemy and begin to attack. Basically, it is radar range" [C]. It decides the first engagement: with an 800 m radar, a guard with 700 went straight at a player about 600 m off before any fight; one with 200 did not [R, 1.003r] | median 500 | 500, 450, 850 |
| `deactivateBuff` | "float; distance in meters" [S]: "the distance beyond the activation distance that the AI will stop attacking" [C]. In runs it did not end a chase while the enemy lived (1 and 60 gave the same chase), but with `activateDist` it decided whether a guard switched to a nearer target (section 4) | median 200, all stock values hundreds | 200, 300, 100 |
| `targetFreq` | "float; seconds between target selection evaluations" [S]; "how often the AI checks to see if there is an enemy nearby" [C]. How a target is chosen: section 5 | median 2 | 2.0, 3.0, 4.0 |
| `trackFreq` | "float; seconds between target track evaulations" [S] | median 0.2 (0 twice in 136) | 0.1, 0.2; the M.I.B. tutorial advises 0.0 [C] |
| `fireFreq` | "float; seconds between firing evaluations" [S] | median 0.5 | 0.1, 0.2, 0.7 |
| `LOSFreq` | "float; seconds between collision detections" [S]; "how often the AI will try to shoot through solid objects" (Orogogus's tutorial, part 3) [C] | median 0.33 | 0.1, 0.2, 0.33 |
| `orderFreq` | "float; seconds between order evaulations" [S]; "how often the AI checks to see if it has been given an order" [C]; it also helps define how often the AI looks for targets, beside `targetFreq`: target choice is not `targetFreq` alone. An order takes effect at the next check; target priority is weighed again every `targetFreq` (section 4, "An order is taken up"); the runs that changed `orderFreq` alone timed target picks (section 4); missing in about 30% of community blocks | median 1.5 | 1.0, 2.0, 4.0 |

The meanings quoted with [S] are Dynamix's own: the comment block that opens the stock pilot files `datPilot_hu.cs`
and `datPilot_cy.cs` lists every field of a `Pilot` block with its type and unit (spelt as there). Those quoted with
[C] are the M.I.B. Scripting Tutorial's, chapter 8 (Com. Sentinal), unless another is named (Orogogus's *Starsiege Scripting Tutorial: AIs*, 2000). The counts are of the 1,895 `Pilot` blocks of the
script collection (136 stock).

- **`accuracy`** is how well the AI leads a moving target: it hits the part it aimed at while the target keeps its
  speed and heading. 1.0 is perfect aim, and each 0.1 less is drastically worse.
- **`skill`** decides which part it aims at: 1.0 the enemy's weapons first, 0.9 the legs first (closer to how a player
  fights), lower values choose parts less and less well.
- **Every `…Freq` value is the time between two polls**: 0.1 polls ten times as often as 1.0, so lower is faster, and
  costs more (section 6).
- Dynamix gives `skill`, `accuracy` and `aggressiveness` the range 0.0 to 1.0, 1.0 the high end [S]; the M.I.B.
  tutorial gives all three "a number between 0.1 and 2.0" [C], and community blocks go up to 3 [C]; stock never goes
  above 1.0 in `accuracy` [S]. What a value above 1.0 adds is not known.
- A multiplayer block keeps the values the script gives it. The campaign's saved pilots change with experience [E, a
  reading of retail 1.000; not seen in a run]: 2 rank points per combat drop and 1 per kill; each point adds 0.02 to
  `skill` and `accuracy` (up to 1.0) and takes 0.05 off `trackFreq`, `fireFreq` and `LOSFreq` (floors 0.2, 0.4, 0.2)
  and 0.2 off `orderFreq` (floor 2.0).
- The campaign's squad-mate records (about 380 blocks, the stock campaign pilot files and copies of them) add a person
  to the numbers: `callsign`, `race`, `affiliation`, `personality`, `headMedia`, `bioRichText`, `birthdate`,
  `combatDrops`, `kills`, `soundVolName` and some 45 voice lines (`cr1`, `gn1` … `dc1`) [S]. A multiplayer AI needs
  none of them.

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

- Community maps use them so [C]: `NTDF_Training.cs` (`setPilotID(%clone,24);`), `1on1.cs` (`setPilotId($cy1, 21);`),
  `MTC_Into_Thick_Air.cs` (`setPilotId(%vehicle, 0);`, commented "Average aggressive pilot").
- **A map's own block on one of these ids:** with a `name` it did not name the pilot (`getHUDName` kept the vehicle's
  name for ids 16-24, while blocks with ids 25 and up named theirs) [R, 1.004, 1.000 and 1.003r]. Stock does define
  one: the campaign mission `HB4.CS` has its own `Pilot recluse` with `id = 21` and `activateDist = 1.0` [S]. Of two
  blocks on one id the first defined is the pilot (its name shows, the later one's does not) [R, all three exes], and
  stock's come first: so such a block most likely changes nothing, though its numbers in play have not been run.
- Ids 1-15 are the single-player squad's; a multiplayer script does not use them (why: `starsiege-cs-scripting`,
  section 8). Your own blocks: 28 and up, as the M.I.B. tutorial ("ID numbers start at 28 and go from there") and the
  community's scripts have it [C].

## 3. A vehicle with no pilot

- It is not a still one: after the first drop-in, Hercs made with no `setPilotId` and no order closed in on a player's
  vehicle and hit it, and hit each other [R, 1.003r]. Stock calls pilot 0 "the original default" [S], which fits a
  vehicle that was given no pilot flying with it; no run has shown that it is pilot 0.
- To keep a vehicle still, hold it with an order (section 4), not by leaving the pilot out.
- **Stock never calls `setPilotId`** (0 of the 278 stock scripts; 329 community scripts do): Dynamix's AI get their
  pilot in the mission editor, which saves a pilot id in each vehicle's record of the `.mis` [S for the scripts; E for
  the record, a reading of the 755 vehicles in the stock missions: 462 hold 0, 273 hold 16 to 30, 9 hold 50 to 52, 11
  hold -1]. Id 0 is `pilotAverageAggressive`, "the original default" (section 2) [S]. So a vehicle placed in the editor
  and left at 0 most likely flies on that default pilot: not yet seen in a run.
- Only a vehicle takes a pilot: `setPilotId` on a building, a shape, a turret or a marker changes nothing [R, 1.003r].

## 4. Orders: what the AI does under each

The keywords, their value words and the mistakes the game hides (only `true`, `on` and `set` switch a yes/no order on;
a `Speed` word other than `low`, `medium`, `high`) are in `starsiege-cs-scripting`, section 8. What runs and scripts
show of the behaviour:

- **`Guard`** an object, a place or a group of path markers: the AI moves there and guards. It drives there and stops
  there under its own throttle: no `postAction`, no `HoldPosition` is needed to end the drive. A group of markers is
  patrolled in a loop [C]: the closest marker first, then the next in the group, after the last back to the first [S,
  Mission Editor readme]. To stop or re-order the AI at the last marker, a script tests `%where` in
  `vehicle::onArrived()`: `starsiege-cs-scripting`, `patterns.md` 14.
- **Give the `Guard` order a moment after the marker is made.** A nav marker a script has just made
  (`newObject(name, ESNavMarker)`, `setPosition`) reads `0 0` in that tick. A guard ordered in that tick went to the
  place read, the map's origin, and stayed there; ordered 1 s later it went to the marker and stood within about 8 m
  of it [R, 1.003r]. A marker just moved by `setPosition` reads its old place in that tick too; a Guard order given in
  that tick has not been run [R, 1.003r]. The checker warns on a Guard order on a marker made earlier in the same
  function. A marker moved later is followed only after a
  new `Guard` order on it; with its marker deleted, the guard stays where it is [R, 1.003r]. The runs below were made
  with the order 1 s after the marker, or were run again so, unless they say otherwise.
- **`Guard` to three numbers** (`order(%v, Guard, %x, %y, %z);`, 83 lines of the community's maps [C]): a Herc drove to
  x, y and arrived as one ordered to a nav marker there did, whatever the z (0, the ground's height, 500 above the
  ground's 100); a flyer (Terran Dropship, 130) took a height from it (z 300 held it at 358 m, z 0 and the ground's
  height at 212-252 m), passed over the point without stopping and circled back, where one ordered to a nav marker
  stopped over it [R, retail 1.000 server, flat ground, lab GuardZ]. Not run: a z under the ground on a slope, another
  flyer. What `vehicle::onArrived()` is told then: `starsiege-cs-scripting`, SKILL.md 4 (the callback table).
- **With no enemy near, a guard stands at its point.** A guard with `activateDist` 200 stood at its marker until a
  player was put 250 m off; one with no sensor walked to its marker and stayed, with a player 250 to 600 m away
  [R, 1.003r].
- **A guard does not give up an enemy that is still alive.** A Herc ordered to guard a marker (its pilot's
  `activateDist` 300, `deactivateBuff` 100) engaged a player 250 m away, then chased and fired at every distance the
  player was put at, up to 900 m, drove at a player 2000 m off (its sensor's active range is 1500), and did not return
  to the marker or follow it when the marker was moved [R, 1.003r; the 900 m run also 1.004; the same on flat ground
  and with the order 1 s after the marker]. No pair of values changed that: with an 800 m radar, guards with
  `activateDist`/`deactivateBuff` of 200/50, 700/400, 200/400 and 700/50 all chased and hit a player put 1000 m away,
  and with a `deactivateBuff` of 1 and of 60 a guard chased a player put 2000 m away in the same way, to a few metres
  [R, 1.003r]; so did a fast AI (a Talon with two Heavy Lasers, 900 m range), with 1 and 60 alike, hitting again once
  the gap fell under the weapon's range [R, 1.003r; its order in the marker's first tick]. The player was alive in
  every one of these runs. Before any fight, `activateDist` 700 sent a guard with an 800 m radar at a player about
  600 m off; 200 did not [R, 1.003r].
- **Once its only enemy is gone, a guard walks back to its guard point and stays there.** The same whether the enemy
  was destroyed by the guard, destroyed by the script (`healObject(E, -50000)`), deleted (`deleteObject(E)`), or
  destroyed with its wreck deleted 5 s later: the guard, 100 to 350 m off, stood within about 10 m of its nav marker
  20 to 60 s later, and did not fire at the wreck [R, 1.003r and 1.004; one guard, one unarmed enemy with no pilot; the
  order in the marker's first tick, yet it ended at the marker].
- **A second enemy coming in while a guard fights the first.** A guard (800 m radar, `activateDist` 800,
  `deactivateBuff` 100, every `...Freq` 0.1) on a target 700 m off was sent a second one, put 100 m nearer every 3 s
  from 850 m. It changed target, flipping between the two for a moment first, at 349 m with unarmed held targets that
  had no pilot (449 and 551 m in two other layouts, run with the order in the marker's first tick), and at 746 and
  748 m with piloted targets armed with mines, in deathmatch and in team play [R, 1.003r]. The guard stayed within
  about 30 m of its place in all of these. Unarmed held targets: once on the new one it kept it as it was taken back
  out to 1200 m, beyond its radar and beyond `activateDist` + `deactivateBuff`, and never went back to the first.
  Piloted targets armed with mines: it flipped between the two while the new one was 550 to 800 m off and went back
  to the first for good once the new one was past 800 m [R, 1.003r]. Which of these two is the rule, and why, is
  open. In deathmatch the two targets hit each other; in team play, both on one team, they did not.
- **Which of two enemies a guard takes.** With two held, unpiloted Hercs in its 800 m radar, 150 m and 300 m off, a
  standing guard (`activateDist` 400, `deactivateBuff` 100) went for the nearer and only that one; so did the same
  guard with `deactivateBuff` 0 or 400 and with `orderFreq` 10. With `activateDist` 700 it targeted each twice before
  keeping the nearer; with 150 it took neither [R, 1.003r]. When the two were then swapped (its target put 450 m off,
  the other 100 m), it switched to the new nearer one where `activateDist` + `deactivateBuff` was 500 or 800, and kept
  the farther, old target where it was 400 (400 + 0); the guard with 150, which had no target, took the one 100 m off.
  `orderFreq` 10 against 2 changed neither the pick nor its timing (about 52 s after the swap). With both then put
  1000 m off, beyond the radar, each guard went after the target it had last and did not go back to its marker
  [R, 1.003r]. Not run: a sum between 400 and 500, or more than two enemies.
- **Distance alone does not make a guard drop the target it is fighting.** A guard fighting its one target
  (`activateDist` + `deactivateBuff` 400) still held it 40 s after the script put the target 800 m off (twice the
  sum), and 1700 m off (beyond its 1500 m radar and its weapons' reach): `getTargetId()` read it to the end, the guard
  drove after it and did not go back to its guard point, as in the control at 350 m [R, retail 1.000 server, 1.003r
  client; lab GuardSum, GuardSumFar]; once fighting, no pair of values made a guard let go at 1000 or 2000 m (GuardRadar,
  GuardBuff, above) [R, 1.003r]. What sends a guard back is an order: `Attack, 0` with no target inside
  `activateDist` (below), or `Clear` and a new `Guard`. Not run: a target that drives away from a slower guard by
  itself, or a run longer than 40 s. No further guard-range run is asked.
- **Many AI on one target.** With 3 AI and one target destroyed, the next target is chosen quickly; with many, 30 or
  40 of them destroying a single nearby target, the AI take much longer to choose their next target, visible in real
  time. A run [R, 1.000 server, 1.003r client; held AI, one run each]: 30 Blue Hercs (pilot `activateDist` 1500,
  `targetFreq` and `orderFreq` 2.0, skill 1) on `HoldPosition`, 20 m apart in a row, one held Red Herc 300 m off;
  at 20 s the script destroyed it (`healObject(%t, -50000)`) and made a second 200 m beyond it. Game time
  (`getSimTime()`) and the wall clock agreed over each 79 s trial. Only 18 of the 30 had any target before the kill
  (the east end of the row had none), and 19 or 20 of 30 took the new target within 60 s; the rest had none at the
  end. The first picks after the kill came in batches in one tick (sixteen at 3.43 s in one run, at 1.18 s in
  another, then single ones up to 12.5 s; nine had first taken the wreck at 1.56 s); with 3 AI all 3 took it, at
  1.04 s. `orderFreq` 10 gave the same pattern (fourteen at 0.21 s); `orderFreq` helps define how often an AI looks for targets
  (section 1), so this one run with held AI does not settle what it does here. Open: AI not held, which close in (the case
  described above), and two or three targets for 30 AI; a reading of retail 1.000 scores a target lower for each
  other AI already on it, which past about 18 would leave an AI with none [E, not shown by a run].
- **An order ends the chase.** With the enemy about 1850 m off, `order(ai, Clear);` stopped a chasing guard within
  about 4 s, where it stood, and it did not fire again; `order(ai, Guard, G);` given again sent it straight back to
  its marker, where it stayed [R, 1.003r]. So a script that wants a guard home orders it home. Not run: the enemy
  near when the order is given, or coming back after it.
- **How Dynamix's campaign scripts bound a chase** [S; none of these lines has been run]: the stock missions do not
  leave the end of a fight to the pilot; they give a new order. A timer that re-orders while a distance holds
  (`CA1.cs`, `boundCheck()` every 15 s: within 2000 m of the base, `HoldPosition` true, false 10 s later, and `Guard`
  on the base's power); `Retreat` followed 40 s later by a scheduled `Guard` on the road's end (`CE2.cs`,
  `Convoy::vehicle::onAttacked`, the only `Retreat` in the campaigns); the script choosing the target by distance and
  ordering `Attack` itself (`HE1.cs`, `updateOrder()`, the player within 400 m); `Attack` together with
  `HoldPosition` true, so the attacker stands where it is; `HoldFire` true to end a fight (`HA0.cs`,
  `imperialsRetreat()`); and vehicles more than 1500 m from the player destroyed with `damageObject(%id, 50000)`
  (`CE2.cs`, `metagensAreEscaping()`). No campaign script calls `setPilotId`: their pilots are set in the `.mis`.
- **`Clear`** drops every order the vehicle has [E]; **`Attack`** sends it against one target.
- **`order(%v, Attack, 0);`** (given on purpose in Gen. Raven's C&D maps, `order(%player.turgroup, attack, 0);`, and in
  Dynamix's Nov 1998 beta `HA4.cs`, `order($art, Attack, 0);`; by accident in Dolf Kooz's retarget handler when
  `pickPlayer()` returns 0 [C; S, beta]) did not stop an AI or its firing: an AI Herc ordered to `Attack` a held Herc,
  that had then taken the nearer player's vehicle by itself, took the first `Attack` target again in the tick of the
  order (`vehicle::onTargeted` ran inside the `order()` call; the player was nearer, 68 m against 75 m), and later
  went between the two by itself; with the player hidden (ECM, diffuser) the same: no target in that tick, the earlier
  `Attack` target from 3 s later, hits went on [R, 1.000 server, 1.003r client; lab AttackZero, two runs and a control].
  Given to a guard (`Guard` on a nav marker, then at its arrival `Attack` on a held Herc 384 m off), `Attack, 0` 5 s
  into the attack, the target about 330 m off, emptied `getTargetId()` from that tick; no hit after it; the guard went
  back and stood 7-8 m from its guard point 14 s later, to the end (the control kept its target, 202 hits). Given 25 s
  in, the target 115 m off, inside the pilot's `activateDist` (200), the guard took that target again 0.8 s later
  (`getTargetId()` empty at the order, `vehicle::onTargeted` for that target 0.8 s after it, before the next 1 s
  `getTargetId()` reading showed it) and fought on (one run). After `Attack, 0` the guard holds no target, so the
  re-take is a pick like a standing guard's first one, and a guard with no target takes one within `activateDist`
  (700 went for the player before any fight, 200 did not; 150 took neither of two Hercs 150 and 300 m off: above,
  "Which of two enemies a guard takes") [R, 1.003r]; `deactivateBuff` changed only whether a guard already holding a
  target switched to a nearer one (above), never what it took with none [R, 1.000 server, 1.003r client, two runs and a control]. With no standing
  order, an AI took again within 1-2 s the vehicle that was its only or nearest one: the player's vehicle it had taken
  by itself; a second held Herc, after the `Attack` target was deleted in the tick of the order (as it did with no
  order) [R, same exes]; with no standing order, the player 450 m off already its target and a second Herc made 100 m from it (122-126 m at the order, the player 377-384 m), `getTargetId()` read empty in the tick of the order and the next, then the player again from about 1 s later to the end, every hit on the player, none on the nearer Herc (two runs; the controls, no order, kept the player) [R, 1.000 server, 1.003r client]: it took back its earlier target, not the nearest one (whether because it was its earlier target or because it was a player was not told apart). So `Attack, 0` clears the target, and the standing order (a `Guard`) or the
  AI's own next choice takes over; a guard did not go back to its last `Attack` target, alive 330 m off. With its
  target gone, an AI resumes what it was already doing (a `Guard` order); with no other standing order it waits,
  so what a script orders next depends on the game mode.
- **`HoldPosition`** on keeps the vehicle where it is, and its body does not turn: a held Herc's heading stayed the
  same in 60 of 60 readings while a player went round it at 150 m, and it still hit the player (2 hits on 1.003r, 13
  on 1.004; whether its torso turned was not read) [R, 1.003r and 1.004]. So the order holds the vehicle, not its
  fire: use `HoldFire` for that. A Herc with no pilot and a piloted one, held 60 m apart, stood still and did not fire
  for 30 s (whether they had targeted each other was not logged); the same pair without the order fought each other
  from 5 s on [R, 1.003r].
- **What a held vehicle hits without turning** [R, 1.000 server]: a new guard (Herc 33, `skill` 1, `HoldPosition` true, no
  `HoldFire`) made facing north, a held target meant to stand 200 m off at one bearing per trial: it targeted the
  target in every trial and its heading read 0 throughout; it hit it in some trials (up to 72 hits in 14 s) and not in
  others. Where each target really stood was not logged (read in the tick it was made, a new vehicle reads the origin),
  so these runs do not say which bearings a held Herc hits; a run that reads the positions follows. A tank's weapons
  are mounted on its turret, which turns, so a tank fires all round: a held Bolo guard (Tank 25), its body's heading
  at 0, hit at most of the bearings meant, behind and beside it included, with the same uncertainty about where each
  target stood.
- **Releasing a held vehicle:** `Clear` alone left held Hercs still and silent (4 runs of 4); `HoldPosition` off alone
  mostly did too (3 of 4); `Attack`, with the hold switched off first or still on, set them moving every time, mostly
  to fight each other [R, two runs each on 1.003r and 1.004, no difference between the exes]; on the flat map the same
  (`HoldPosition` off alone: no move in 30 s, with no other order standing, and both kept firing at the player;
  `Clear` alone: no move, the fire stopped) [R, retail 1.000 server, 1.003r client]. The stock campaign releases with
  `HoldPosition` false and an order beside it (`HA4.cs`, `CA1.cs`) or a standing one (`HB4.CS`, a convoy on its
  path) [S]. So a new order releases
  a held vehicle; switching the hold off is not reliable by itself. Give `HoldPosition` again after every `Clear`.
- **`HoldFire`** on kept a shooter from firing (the word `on` let 4 hits through in 1 trial of 4); switching it off
  turned a holding shooter's fire back on [R, 1.003r]. It holds the fire, not the target: AI that have targeted each
  other and hold their fire get stuck charging towards each other or circling each other. To part them, the
  target itself has to go and another order take its place (`Attack, 0`, then a `Guard` or formation order).
  A `HoldFire` given at the load did not outlast a later `Attack` order (the first hits came 0.4 s after it); given
  again after the `Attack`, it held 15 s, then three held attackers fired within 1 s of each other; unarmed AI on an
  `Attack` order rammed their targets [R, retail 1.000, lab OnMessageLog; met on the way, one run each]. One given
  inside `vehicle::onDestroyed()` of the AI's target did not hold either: the AI took the next vehicle and hit it
  from 3.8 s later [R, retail 1.000, lab AttackUntargetable; met on the way].
- **`Cloak`**: `order(%v, Cloak, true)` and `false` cloak and uncloak an AI vehicle; the stock campaign gives it 16
  times in 10 files, on vehicles the mission placed (`ce4.cs:223` `order($harabec,Cloak,true);`, `ce4.cs:248` `false`)
  [S]. In the campaign the squadmates chosen on the campaign screen also cloak their vehicles during a mission at the
  time the player cloaks. Whether the engine does the same for any vehicle owned by the player through
  `setHercOwner`, as a script's wingman is, is open (not run); Orogogus's wingman script cloaks its wingman
  by an order of its own (the `.cs` skill's `patterns.md` 11) [C]. Dynamix's betas (Players Council, October and November 1998) gave the squad
  a menu order `addSquadOrder("Cloak", "onCloak();")`, `onCloak()` being `orderSquadMate($Order::Recipient, Cloak,
  True);`; retail `missionStdLib.cs`'s `addSquadmateOrders()` has seven orders and no cloak [S]. No engine callback for
  a player's cloak is in the corpus: stock `training4.cs`'s `onCloaked()` is the tutorial's own function, run from a
  scheduled `isCloaked($playerId)` check while it waits for the player [S]; Orogogus's player presses a key bound to
  `remoteEval(2048, CloakOrder);` and the server orders the wingman [C].
- **`Formation`**: the slots come from `newFormation(name, x,y,z, …)`, and the group's leader assigns them;
  `MakeLeader` makes a vehicle its group's leader [E]. Stock sets a formation up in three calls: make the leader, set
  its speed, give the group the formation [S]. How the scripts keep and lead a squad (the leader ordered alone,
  `vehicle::onNewLeader`, a new leader after the old one's death): `starsiege-cs-scripting`, `patterns.md` 15. Whether
  the members take the leader's `Attack` target, and whether the engine names a new leader when the leader is
  destroyed: not run (lab SquadLead).
- **`Speed`**, **`ZigZag`**: `order(v, Speed, low);` and `order(v, ZigZag, false);` slow an AI and stop it dodging,
  which is how a shooting test keeps its targets honest (section 7). Eight guarding Olympians on one pilot, one word
  each, from 10 to 30 s after the order: `low` 4.2 m/s, `medium` 8.1, `high` 15.9; `slow`, `fast` and the order with
  no value word ran at the speed of `low`; `Medium` ran as `medium` and `"high"` as `high` (case and quotes do not
  matter) [R, 1.004]. So stock's `slow` (27 times) is `low`. Run again with the orders 1 s after the markers, the two on
  `high` reached their markers 800 m off and stopped there (796 m) [R, 1.004].
- **`Height`**, **`FlyThrough`**: flyers only [E].
- An order is taken up at the pilot's next `orderFreq` check, not when `order()` is called (Dynamix: "seconds between
  order evaulations" [S]), and the pilot weighs its possible targets again every `targetFreq` seconds; so a new
  target after a kill is a `targetFreq` matter. The runs that changed `orderFreq` alone (10 against 2) timed such
  picks with `targetFreq` 2.0 throughout: a guard after an enemy swap and 30 held AI gave the same timing; 3 held
  attackers after one script kill took the new target together 4.16 s after it at 2, 0.66 s at 10 (one run each)
  [R, 1.003r; retail 1.000 server, 1.003r client]. (A reading of retail 1.000 has an order act when it arrives [E].) A Herc told to guard
  something that moves follows it (a guarded nav marker moved by `setPosition()` was followed only after a new order,
  above).

## 5. What an AI can target

- Only what shows on its radar, or what attacks it. A vehicle with any radar sees almost every vehicle within the
  radar's range; with one, the pilot's `activateDist` and `deactivateBuff` did not limit how far it chased an enemy, though they decided whether it switched to a nearer one (section 4).
- In runs: the AI did not see a player's stealth Predator, whose radar cross-section is low (an armor's `RCS_MOD` in
  `datArmor.cs` is added to the vehicle's) [R, 1.003r]; and an Olympian built with its sensor mount empty never fired
  at a player 132 m away, while the same vehicle with its stock sensor chased and hit him 236 times [R, 1.003r]. Run
  again with `vehicle::onTargeted` logged, the sensorless guard never targeted the player (250 to 600 m off) and never
  fired; the one with the sensor targeted him once, at 252 m, and then fired and chased [R, 1.003r]. That sensorless
  Herc had a `Guard` order only and nothing attacked it: whether it would attack on an `Attack` order or fire back at
  an attacker has not been run.
- **How a pilot picks its target** [E: a reading of retail 1.000, not yet set against a run term by term; where a run
  differs, the run stands]. Every `targetFreq` seconds ("seconds between target selection evaluations", Dynamix [S]) it
  scores the hostile vehicles and turrets on its sensor that are closer than `activateDist`; the target it already has
  stays in the list out to `activateDist` + `deactivateBuff`, so `deactivateBuff` only keeps a target and never adds
  one. A target scores higher when it is nearer, ahead, in line of sight, targeting this vehicle, or already the
  target, and when fewer others are on it; an unarmed one scores lower; a lower `skill` adds more chance. The winner,
  if it is not the current target, becomes a new `Attack` order, so `order(v, Attack, X);` lasts only until the next
  choice unless X also wins. With no target, the first hostile within 40 m is attacked at once. The vehicle's class,
  the damage it has taken and who hit it last are not in the choice. One run the reading does not explain: the guard
  with 400 + 0 that kept its old target 450 m off (section 4).
- **"Ahead" in the choice: a target abeam scores lowest** [R, 1.000 server]. A new guard (Herc 33, `skill` 1.0,
  `activateDist` 400, `targetFreq` 2.0) made facing north with two held, unpiloted Herc 33 200 m off: one ahead and one
  abeam, it took the one ahead first 8 times of 8; one astern and one abeam, the one astern 8 of 8; one ahead and one
  astern, the one ahead 5 of 8, and the astern one in the other 3 only in the same tick as its first hit on the guard
  (the pilot-65 target hit it in spite of `HoldFire`; not looked into). The order the two were made in did not decide it. After an astern pick the guard
  targeted the abeam one 2.9-3.7 s after it was made, in all 8 trials (whether its turn brought that one ahead: not
  logged). So a pilot weighs a target's line from its nose, ahead or astern, over its side; the exe reading's term is a
  sine of the angle off the nose [E]. Held, unpiloted Herc 33 280-400 m apart targeted and shot each other in the same runs.
- **A target moving the way the pilot faces scores higher** [R, 1.000 server]. The same guard facing north, two Herc 33
  at equal distance east and west (209-266 m), driving at about 8 m/s: the one driving north was taken first over the one
  driving south 8 of 8, on either side; a north mover over a standing target 8 of 8; one driving east against one west:
  no fixed winner (3 to 1). With both standing and all else equal the western one was taken 8 of 8, whichever was made
  first: a tie is broken by something fixed, not by the order the vehicles were made in (what: not known).
- **A target that has the pilot as its target scores higher** [R, 1.000 server]. Two equal held Herc 33 east and west of
  a new guard: the one whose `vehicle::onTargeted` had named the guard was its first pick 8 of 8, east as well as west;
  with neither targeting it, the western one (the tie above). Both were at equal distance and standing.
- **Fewer others on a target, perhaps** [R, 1.000 server]: with two other vehicles targeting the western of two equal
  targets, a new guard took the eastern one 4 of 4; with the same two vehicles targeting nothing, 2 and 2. That fits the
  exe reading's term for fewer others on a target [E]; four trials do not show it alone.
- **Being hit first, not a rule for the pick** [R, 1.000 server]. Two attackers (`order(%v, Attack, guard)`) 200 m east
  and west of the point where a guard (pilot `activateDist` 400) was put, facing north, at the first hit on it: the
  attacker made facing the guard hit it first 8 of 8, 1.5-3.0 s after it was made; the guard's first pick was the first
  hitter in 7 of 12 trials. With both attackers facing it, the eastern one was picked 4 of 4 whichever hit first;
  with neither attacking, the western one 4 of 4 (the tie above). Here the guard was moved to the point at the hit; in
  the ahead-astern trials above it stood there when hit: whether that is the difference has not been run.
- **AI change targets in mid-fight.** A vehicle already fighting one enemy takes another when its choice favours
  it: seen with three AI dropped around one player, and common knowledge among players; the guards of section 4
  switched to a nearer enemy [R, 1.003r]. A server admin of 2002 stopped it in his AI game by zeroing pilot fields and
  removing the sensors, then choosing targets by script [C]. A script that wants an AI to keep one target orders it
  again (next item).
- **Scripts that want a certain target order it again** [C]: every AI whose target is destroyed gets `TargetDestroyed`,
  whoever destroyed it, so one handler retargets all the attackers of one victim (Orogogus, tJY forum, 2000: "no one
  ends up standing idle just because someone else killed their target for them"). How the next target is chosen is the
  script's own: Dolf Kooz's `pickPlayer()` (126 files) tries random player numbers up to 100 times for a vehicle that
  is not `""` and not `isGroupDestroyed()`, returning 0 if none; Orogogus's `findNearestFoe()` (`ODM_City_on_the_Edge.cs`)
  takes the nearest of the other team's roster by `getDistance()`; stock `CC3.cs` picks one of `PlayerSquad` and
  schedules the order 1 s later. Dolf Kooz's handler and `pickPlayer()` whole: the `.cs` skill's `references/patterns.md` 12. `vehicle::onMessage` with `TargetDestroyed` picks the
  next target and gives a new `order(%this, Attack, ...);` (`Boot Camp.cs` of the MP Campaigns pack, in 78 copies;
  `OVStdLib.cs`, `OVSelectTarget`), and `OVStdLib.cs` re-orders a fifth of its attackers every 4 s ("order() seems like
  a cpu drain, dole them out to only 1/%skip at a time"). Its authors' forum thread ("OV - Overrun", tJY, 2000)
  says why: attackers that stood idle; and that it did not help: "I suspect the order()s given by OVRenewAttack aren't
  really having an affect ... unless maybe it were used to select a fresh target" (Pincushion), "Repeating their attack
  orders didn't seem to help much" (Orogogus). So 3.2 calls `OVSelectTarget()` there (a fresh target), 3.4 replaces it
  with `OVReviewAI` (an attacker that has not moved for 3 checks destroys itself), and 3.5 names the two causes found:
  "maps with items that have Script Class \"target\" but are not designated as Targetable" and a script bug. Its
  header asks of every structure the AI are ordered to attack: "Visible, Sensorable, take 4000-20000 damage, and be
  Targetable. Never Indestructible. Do NOT make turrets targets. AI will attack them anyway." Its attackers' pilot
  has `activateDist = 3000.0` (200, then 1000, in earlier versions: AI more than 1000 m off stood until a player came
  within 1000 m, Pincushion) [C]. **AI pick no structure but a turret as their own target:** in
  the stock WAR maps, whose win is destroying the buildings, the AI pilots ignore every structure besides turrets
  (stock `WAR_Martian_Standoff.cs` orders its six AI Hercs to `guard` paths and gives no `Attack` order), as the
  reading above has it. Orogogus's "Even if not ordered to, AIs love to attack destructible buildings that belong to
  enemy teams" (tJY, 2000) is not borne out there; `OVStdLib.cs`, the script he was watching, orders its attackers onto the base's
  structures (`OVSelectTarget()`). A turret is the exception because it attacks enemy vehicles: the AI fire back, as the
  reading's score for a target that is targeting this vehicle has it (and an unarmed target scores lower). A turret
  carries weapons on mounts (the editor's turret page: "Weapon........ Left:", "Right:", "Top Left:", "Top Right:",
  `itag.strings.cs` [S]), and the weapons take damage of their own. A flag in the map makes the turret itself
  destructible or indestructible (indestructible in the WAR maps; "Turrets are indestructible" in the OCC maps' and
  Canyon Crusade SE's rules text [C]), and it does not keep the mounted weapons from being destroyed: a turret whose
  weapons are gone attacks nothing. Stock WAR also takes its turrets off-line by script: each generator's
  `structure::onDestroyed` gives `order( "MissionGroup/redBase/t1", shutdown, True );` (`WAR_Martian_Standoff.cs`; its
  rules text: "Destroy nearby power generators to bring the turrets off-line", `IDMULT_WAR_TURRETS`) [S]. Which editor
  box is the flag, and whether AI go on targeting a turret that is shut down or has lost its weapons: lab
  TurretOffline. **An `Attack`
  order on a structure is carried out:** an AI Olympian ordered onto a stock WAR generator (`RedBase/gen`, set
  Purple, 300 m off) drove at it (from 289 m to 66 m in 25 s), hit it from 1.4 s after the order and destroyed it in
  20 s, `structure::onAttacked` and `structure::onDestroyed` naming it as attacker and destroyer; 0.1 s after the
  structure fell it had taken another vehicle as its target by itself. It got no `vehicle::onMessage` then, where
  the control, ordered onto a Herc, got `TargetDestroyed` 0.1 s after that Herc's `vehicle::onDestroyed` [R, retail
  1.000 server, 1.003r client, lab AttackUntargetable; one run and its control; a second structure and a turret
  target not run]. So attackers of structures get their next target from the structure's handler: in
  `OVStdLib.cs` 3.5 `target::structure::onDestroyed` calls `OVDeleteTarget()`, which calls `OVSelectTarget()` for
  every attacker whose victim it was, and its `vehicle::onMessage` returns at once ("targets selected via
  OVDeleteTarget now") [C]. With Targetable off the order leaves the AI idle, by the OV authors' finding above [C];
  not run (no pair of structures with the box on and off could be built).
- `vehicle::onTargeted` fired once for each target taken, not again while the AI kept firing at the same one
  (one run, 1.003r; seen, not a rule); a guard flipping between two targets fired it at each flip [R, 1.003r]. An
  AI's sight is its vehicle's sensor (`datSensor.cs`: the Olympian's has an active range of 1500 and a passive one of
  700 [S]): what a sensor's values do is in `starsiege-data-scripts`.
- Deathmatch has no teams: AI given one team colour in a deathmatch fought each other [R, 1.003r]. Red, the colour
  `DMstdLib.cs` gives every player's vehicle (a script's AI keeps its own: `starsiege-cs-scripting`, section 3), attacks Red and every other colour. Purple does too: four AI
  Apocalypses all set Purple (`setTeam(%v, *IDSTR_TEAM_PURPLE)`) on a deathmatch map attacked each other [R, retail 1.000
  server, a player joined], and two Red AI hit each other 236 times in deathmatch and 0 times with
  `$server::TeamPlay` true in the server config (a map's `setDefaultMissionOptions()` did not turn it on) [R, 1.003r].
  Rock's Four Horsemen kept one colour's AI from "shooting each other, which is only a problem because it runs in DM mode"
  by turning their own target choice off ("various pilot parameters to zero", the sensors deleted) and choosing targets
  in the script [C]. The zeros and no sensor alone did not do it: four Purple Apocalypses (skill, accuracy,
  aggressiveness 0.9, every other Pilot field 0, a Herc file with its sensor taken out) took no target for 7.5 minutes,
  then each other; with the script choosing the target and ordering `Attack` on it each round, 259 of 273 readings
  of `getTargetId()` were the player, and every reading of one on another came while the script had no target to give
  (the player dead or out of range) [R, retail 1.000 server, 1.003r client, one run each]. So a script that chooses the
  targets also decides what the AI do when it has none. `HoldFire` alone does not do it (section 4: it holds the fire,
  not the target); a proposal, in no script of the corpus: with no target, give `Attack, 0` and at once a route or
  formation order (section 4, `HoldFire`; the `Attack, 0` row).
  Whether two Blue vehicles hold fire on each other in a deathmatch without team play has not been run.
- `vehicle::onSpot(%spotter, %target)` is the artillery spotter's event, not "the AI has seen something": the three
  stock definitions are campaign artillery missions, where it hands the target to the guns (`artAttack(%target)` in
  `HA4.cs`, `setArtilleryTarget(%target)` in `ha6.cs` and `CA4.cs`) [S]. For "has it picked a target", use
  `vehicle::onTargeted` (section 7).
- A ram is reported the other way round: when AI Hercs ran into a standing Herc, `vehicle::onAttacked` named the one
  that rammed as attacked. Detail: `starsiege-cs-scripting`, `references/script-kinds.md`, section 8.

## 6. How many AI a server holds

- Usually the game becomes unplayable at around 30 AI. The load comes from the number of objects in the map and from
  the `…Freq` values of the pilots.
- In runs a 1.003r server held 90 to 97 AI with no hang, at about 8% of one processor core, while a client joined to
  it ended at about 60 AI; kills per minute rose with the crowd up to 72 AI, and one AI's delay to its first hit
  showed no trend from 0 to 50 AI [R, 1.003r]. The limit a player meets may be the client's, not the server's.
  The same ramp with the client on OpenGL (a 1.003r client, a retail 1.000 server) reached 81 AI with the client up
  to the end of the 80-minute run [R, one run]; two things changed (the renderer and the server's exe), and the AI
  patrolled a city around the client with no picture taken, so neither run shows how many it drew.
- Many AI on one target re-pick more slowly, while game time keeps pace with the clock: section 4, "Many AI on one
  target".
- **The AI count and the client's frame rate:** 0, 6, 12 and 24 heavy Hercs fighting each other 500 m in front of a
  joined client gave no step in its frame rate (median 18.6, 17.2, 18.1, 17.6 fps; a first 12-AI run read 14.5 and its
  repeat 18.1), and the crowd's hits per AI per minute did not fall; their mean speed fell with the count (24 AI: 3.2
  to 4.8 m/s, 6 AI: 3.8 to 7.9) [R, retail 1.000 server, a 1.003r OpenGL client]. On one PC at that distance the
  terrain set the frame rate more than the AI (SCENERY DETAIL: the `.cs` skill's `script-kinds.md` 9). With more AI
  they fire less often and change heading and speed less often; the load limits how much each AI does. A hit count
  is not a shot count: the run did not count shots or heading changes. Six Compression Lasers (three bolts a shot) on each of 6 such Hercs gave 18.81 fps against 17.48 with six Lasers [R, same; one run each]. From farther off, a crowd guarding one spot (Rock's BattleHerc, a community loadout file, grown from 20 to 200, one every 10 s): with the client 2.4 km away its frame rate stayed at the empty spot's (about 11 fps, 11.6 to 11.7 with no crowd) and no Herc could be made out in its pictures; 1 km away the crowd showed as a row on the horizon and the frame rate fell with its size, 16.7 fps with 20 to 29 AI to 8.6 with 180 to 200 (no crowd: 16.2 to 18.3); the client stayed up to 200 AI both times, and the crowd's hits per AI per minute fell from 199 at 25 AI to 148 at 199 [R, retail 1.000 server, 1.003r OpenGL client, one run each]. The spot's own view of the terrain counts too: the two spots differed by 6 fps with no crowd.
- **How overload shows:** the AI's response time degrades. With `LOSFreq = 0.1` they come to act as if it were 0.5 or
  1.0 before the game ends; the pilot values do not change. Nothing in the console says so: it shows in play. The
  usual practice on long-running servers was a mission change every hour and a full restart every day.
- **Under load the clients go out of step with the server**, in more ways than network lag: a hit effect plays on a
  shot that missed; a shot drawn going on into the horizon does damage, most of all on fast vehicles and on shots at a
  Herc's legs (they swing like a lever, so the feet of a slow Herc still move fast); AI move in bursts, slow down and
  fire less; the client stops responding. Rock saw damage on the HUD of a vehicle that was healed, gone once his heal
  script made fewer calls (`RocksServerAdmin` `version.txt`, 2001) [C]. A server measured alone keeps exact time (the
  run with 90 to 97 AI at the head of this section: its game clock kept step with the wall clock): this shows only with clients joined, and which load brings each on has not been run.
- What the community capped at [C]: `cybridassault.cs` (the MP Campaigns pack) `$maxAI = 20;` and
  `%maxAI = $maxAIRatio * %playerCount;` with a ratio of 2; `WAR_AI_vs_Human.cs` `$maxAI = 13;` with a running count.
- Reported by server admins [C]: large numbers of AI make servers unstable after a few map cycles; AI flyers only
  behave on a server that is not dedicated. Crash causes, a pilot on a drone vehicle among them:
  `starsiege-cs-scripting`, `references/patterns.md`, section 8.
- Reported by Rock for his Turkey Shoot (20 AI "turkeys" and one AI "Farmer", made by script) [C]: a 300 MHz
  Pentium II with 128 MB as a dedicated server used 40% of the processor and 93% of the memory with 8-10 players; AI
  get lost in cities and on the far side of steep hills, and AI dropped at a building site end up inside the building
  (he left the city maps out of the list).
- Believed, not seen in a run: Hercs with more weapon mounts and pilots with lower `…Freq` values weigh more, on the
  server and on the clients in different ways.
- AI the script makes must be removed by the script (the first rules above): vehicles left behind cost about 5.4 MB
  per 100 at every mission change, never given back [R]. The ways that work: `servers-and-lifecycle.md`, section 3.

## 7. Testing AI

- One player's drop-in per mission starts the AI; the player may leave after it. It must be a player's drop: a
  scripted `drop()` does not count (`servers-and-lifecycle.md`, section 2).
- **A shooting test:** give the shooter high `accuracy` so the shots connect; spawn the vehicles facing each other,
  within the Herc's radar or weapon range, never below the map. The weapons are not hitscan: a projectile has a speed
  and a range (`datProjectile.cs`: the Olympian's EMP 700 m/s and 1000 m, its Blaster 500 m/s and 1200 m [S]). Slow
  the vehicles so that they do not dodge and spoil the test with missed shots: `order(v, Speed, low)`,
  `order(v, ZigZag, false)`, and for a target `order(v, HoldPosition, true)`; or use a heavy Herc with the smallest
  engine, built in the game and copied with `cloneVehicle` (no command sets a live vehicle's loadout). A target with
  no pilot is not a still one (section 3).
- **Counting hits:** each projectile that hits is one `vehicle::onAttacked` [R, 1.003r].
- **Seeing whether an AI is aware of a vehicle:** `vehicle::onTargeted(%targeted, %targeter)` shows an AI pilot's
  awareness of another vehicle, even when it does not attack; in runs it fired on the server when an AI targeted a
  player's vehicle [R, 1.003r]. An `Attack` order to an AI with no earlier order sets the target without it; given to an AI on
  a `Guard` order it called it inside the `order()` call (`starsiege-cs-scripting`, section 4's callback table): wait
  on `getTargetId()`, not on `onTargeted`, for the ordered target. Log it beside `onAttacked` in every AI test: it tells an AI that has not seen its
  enemy from one that sees it and does not fire. (`vehicle::onSpot` is not that event: section 5.)
- **`$Gui::DebugAI`** (a client variable named in the exe [E], in no script of the corpus): set to `true` by a
  client joined to a dedicated server, it drew nothing seen beside a held AI Herc, with no target selected [R,
  retail 1.000 server, 1.003r client]; with the AI Herc selected as the player's target (computer 801,
  `IDACTION_TARGET_CLOSEST_ENEMY`), the HUD showed the same marks as without it (brackets, circle, crosshair, triangle,
  range, target box) [R, retail 1.000 server, 1.003r client, one run each]; the same on a retail 1.000 client: the
  same marks with and without it, the HUD's green and blue pixel counts all but equal [R, 1.000 server, 1.000 client,
  one run and a control]; the same with the retail 1.000 client as the host of a non-dedicated game, four held AI 150 m off on every side, no target selected [R, one run and a control]; and the same with that host's AI selected (computer 801, the T key): brackets, `150m`, circle, arrow, target box, the bracket pixels as in the control [R, retail 1.000 client hosting, one run and a control]. Every case has now been run (joined and hosting, with and without a target): none drew anything more with it.
- **Finding a load threshold:** add Hercs slowly, a few at a time, and let the test run at each step until something
  changes.
- A vehicle that does not show on radar and does not fire is not a target (section 5): a player watching from one
  does not disturb a test.

## Not known yet

No run or script has settled these; say so when a script depends on one:
what `aggressiveness` changes; whether the target choice read in the exe (section 5) holds in play term by term (one
run it does not explain: a sum of 400 kept the old target 450 m off, 500 switched; and an incoming second enemy was
taken at 349 m unarmed, at about 750 m armed and piloted); whether a map's block on a default pilot's id (16-24) changes
how the AI plays (its `name` does not show: the first block on an id is the pilot, and stock's come first); whether a guard
called home by an order fights again when the enemy comes near; whether an AI
with no sensor attacks on an `Attack` order or fires back when attacked; whether a held
Herc's torso turns; whether a vehicle left at pilot 0 in the mission editor flies as the default pilot 0 (section 3);
what a `skill`, `accuracy` or `aggressiveness` above 1.0 adds (Dynamix's range ends at 1.0); whether a vehicle owned through `setHercOwner` cloaks when its owner does (section 4, `Cloak`).
