# Starsiege AI pilots: the cases behind the rules

This file is the AI skill's [`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md). It holds the detail behind the rules of the skill's [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md):
measured values, the stock and community scripts' worked forms, and the readings of the exe that a rule rests on. The
rules themselves, what each `Pilot` field and each order does and what a script must do, are in [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md); each
section here is named from there ("[`references/cases.md`](../skills/starsiege-ai-pilots/references/cases.md), section N"). What a script types (the `Pilot` block's
syntax, `setPilotId()`, the order keywords, the callbacks) is in the skill `starsiege-cs-scripting`, not here.

Evidence marks as in [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md): no mark, a rule of the game as experienced scripters teach it; **[S]** the stock
scripts; **[C]** community scripts and documents, credited by handle; **[R, exe]** seen in a game run, with its exe;
**[E, exe]** read in the exe (it explains, it never overrules the others).

## 1. Pilot fields in detail

- **`aggressiveness` in the retreat choice** [E, 1.004 code and the shipped `.ai` tables; not run]. The retreat table
  is `hercRetreat.ai`. It is weighed on the target timer while the AI has a target, and never for an artillery
  vehicle. The AI retreats, with a radio message, when P(retreat) is above 0.6. The shipped values (aggressive /
  cautious):

  | state | aggressive | cautious |
  |---|---|---|
  | armed and healthy | 0.00 | 0.15 |
  | armed and damaged | 0.15 | 0.50 |
  | empty and healthy | 0.30 | 0.65 |
  | empty and damaged | 0.75 | 1.00 |

  The inputs blend these. "Armed" is a sum over the AI's mounts: a loaded four-weapon Herc reads 4 (the same in retail
  1.000). So a stock AI retreats only when its weapons together hold less than about one weapon's worth.
  At `aggressiveness` 1.0 an AI retreats only below about a third of its health, and only when every mount is empty,
  charge included. Like every retreat this needs a target, and an artillery vehicle never retreats [E, 1.004; not
  run].
- **`aggressiveness` in the maneuver choice** [E, 1.004; not run]: of the maneuvers (section 5 of [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md)) only
  Snipe and Ram read it. Snipe: a rookie first attacker weighs it 0.8 when cautious against 0.2 when aggressive; a
  veteran second attacker 1.0 aggressive against 0.8. Ram: the cautious pilot gets the higher weight (veteran 0.7-0.8
  against 0.4-0.6), but the ram weight does not simply fall as `aggressiveness` rises: it neither rises nor falls
  steadily between the two ends.
- **The maneuver an AI flies at its target** [E, drafts of retail 1.000's code; not run]. About every 15 seconds, at a
  new target and at a new `Attack` order it weighs circle, flank, snipe, ram and straffe. A target with two or more
  weapon mounts counts as unarmed here, however many guns it has [E, retail 1.000 and 1.004; not run]. The inputs:
  whether it is under fire, its pilot's `skill` and `aggressiveness`, its own ammunition and charge, the target's arms,
  damage and facing, and who targets it. The highest wins; straight-and-stop wins when it beats them all. Then fixed
  rules: no ram when the target is not a vehicle; no snipe beyond its weapons' greatest range; with no ammunition and no
  charge left it rams; an artillery vehicle always snipes (`vehicleArtillery`, the data skill).
- **Rock's low `aggressiveness`** [C]: Rock set every pilot's `aggressiveness` to 0.1 in Killer Klones 1.4: "This makes
  the pilot more like an actual pilot in that it won't take such wide swings when it turns" (its `version.txt`, 2001).
  His Four Horsemen's pilots have 0.1 too.
- **The campaign's saved pilots change with experience** [E, retail 1.000; not run]: 2 rank points per combat drop and
  1 per kill. Each point adds 0.02 to `skill` and `accuracy` (up to 1.0), takes 0.05 off `trackFreq`, `fireFreq` and
  `LOSFreq` (floors 0.2, 0.4, 0.2) and 0.2 off `orderFreq` (floor 2.0). A multiplayer block keeps the values the script
  gives it.
- **The campaign's squad-mate records** (about 380 blocks, the stock campaign pilot files and copies of them) add a
  person to the numbers [S]: `callsign`, `race`, `affiliation`, `personality`, `headMedia`, `bioRichText`, `birthdate`,
  `combatDrops`, `kills`, `soundVolName` and some 45 voice lines (`cr1`, `gn1` … `dc1`). A multiplayer AI needs none of
  them.
- **Community maps on the default pilots** [C]: `NTDF_Training.cs` (`setPilotID(%clone,24);`), `1on1.cs`
  (`setPilotId($cy1, 21);`), `MTC_Into_Thick_Air.cs` (`setPilotId(%vehicle, 0);`, commented "Average aggressive
  pilot").

## 2. Guards and targets: the measured values

Each item gives the values behind a rule of [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 4 or 5.

- **What each part of the target choice is worth** ([`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 5) [E, 1.004; not run]:

  | part | points |
  |---|---|
  | distance | 2 beside the AI, 0 at `activateDist` |
  | direction | 1 straight ahead or behind, 0 at about 20 degrees off, almost -2 straight to the side |
  | the target drives north on the map | up to 2; standing or driving south 0 |
  | others already on it | 1 with none, one less for every two |
  | its weapons | 1 all in order, 0 some gone, -2 none left |
  | it targets this AI | 1 |
  | the line of fire | free: 3 more, then the sum times 1.5; blocked: -2 |
  | chance | 0 to 2 at `skill` 0, none at `skill` 1 |
  | it is the present target | 0.5 |

  A free line of fire outweighs everything else (for an artillery vehicle it always counts as free [E, retail 1.000]),
  and at `skill` 1.0 an AI's choice holds no chance.
- **A guard holding a target, with a nearer enemy coming in** [R, 1.003r]: with its target put 450 m off and an enemy
  100 m off (inside `activateDist` 400), the guard switched where `activateDist` + `deactivateBuff` was 500 or 800,
  and kept the old target where it was 400 (400 + 0). The exe reading of the target choice ([`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 5)
  does not explain the keeping. Not known: a sum between 400 and 500.
- **A second enemy coming in while a guard fights a first** [R, 1.003r], with `activateDist` 800, `deactivateBuff`
  100 and the first target 700 m off (inside the sum):
  - The guard switched at 349 to 551 m to an unarmed second enemy given no `setPilotId()`, and at about 750 m to an
    armed one given a pilot. It stood within about 30 m of its place throughout.
  - After the switch it kept an unarmed one while that was taken back out to 1200 m, and never went back to the first.
  - It flipped between an armed, piloted one and the first while the new one was 550 to 800 m off, and went back to
    the first for good once the new one was past 800 m.
  - Not known: why the two differ; more than two enemies.
- **A guard's chase** [R, 1.003r; retail 1.000 server, 1.003r client; 1.004]: guards chased and hit players put up to
  2000 m off, beyond their radar, with every pair of `activateDist` and `deactivateBuff` tried, and `getTargetId()`
  kept reading the target. Not run: an enemy that drives away by itself from a slower guard; a chase longer than 40 s.
- **`Clear` on a chasing guard** [R, 1.003r]: it stopped within about 4 s, where it stood, and did not fire again;
  `Guard` given again sent it straight back to its marker. Not run: the enemy near when the order is given, or coming
  back after it.
- **Many AI on one target** [R, retail 1.000 server]: when 30 held AI lost their one target and a new one was put beyond
  it, about a third had no target 60 s later. Before the kill 18 to 21 of the 30 had the target. The exe reading [E,
  retail 1.000 and 1.004]: every two vehicles on a target, players' included, take one point off its score, and an AI
  that has no target accepts none that scores -1 or less.
  - How many fit, worked out from the score: about 18 on a standing target ahead in plain view, about 8 on one behind
    cover, fewer on one off to the side. A turret stops at about 12.
  - A larger `activateDist`, or a `skill` a little under 1.0, lets a few more in.
  - A conclusion from the same reading, not run: an `Attack` order puts an AI onto a full target too, and it keeps it
    until another enemy scores better.
  - Attackers line up by the stock formations `Att0` to `Att8` ("generic attack formations", `datFormation.cs` [S]).
    From the ninth on they all head for the one place of `Att0`, so a large crowd bunches up [E, 1.004; not run].
- **`order(%v, Attack, 0)`** [R, retail 1.000 server, 1.003r client]: an AI with no standing order took a target again
  within 1-2 s, in the runs its earlier target (an earlier `Attack` target, or the player's vehicle it had taken by
  itself) rather than a nearer vehicle. Not known: whether it went back because that was its earlier target or because
  it was a player. A guard with `activateDist` 200, ordered onto a held Herc 384 m off, went home when `Attack, 0` came
  5 s later, the target about 330 m off (two runs), and took the target again when it came 25 s later, the target 115 m
  off (one run). Not run: the distance changed alone. Scripts give `Attack, 0` on purpose (Gen. Raven's C&D maps,
  `order(%player.turgroup, attack, 0);`; Dynamix's Nov 1998 beta `HA4.cs`, `order($art, Attack, 0);`) or by accident
  (Dolf Kooz's retarget handler when `pickPlayer()` returns 0) [C; S, beta].
- **`HoldPosition` and fire** [R, 1.003r]: two held Hercs 60 m apart did not fire at each other in 30 s, where the same
  pair unheld fought; whether they had targeted each other was not logged. A held tank hit at most of the bearings
  tried, behind and beside included (where each target stood was not logged) [R, retail 1.000 server]; its weapons
  are on its turret, which turns. Not known: whether a held Herc's torso turns, and at which bearings a held Herc hits.
- **Releasing a held vehicle** [R, 1.003r, 1.004; retail 1.000 server, 1.003r client]: `Attack`, with the hold switched
  off first or still on, set held Hercs moving every time; `Clear` alone left them still and silent; `HoldPosition`
  off alone mostly left them still. The stock campaign releases with `HoldPosition` false and an order beside it
  (`HA4.cs`) or one already standing (`CA1.cs`, a `Guard`; `HB4.CS`, a convoy on its path) [S].
- **`HoldFire` and later orders** [R, retail 1.000]: an `Attack` order ends an earlier `HoldFire`. One given again after
  the `Attack` held only for a time. One given inside `vehicle::onDestroyed()` of the AI's target did not hold: the AI
  took the next vehicle and fired. With the word `on`, `HoldFire` did not always hold [R, 1.003r].
- **`orderFreq` and target picks** [R, 1.003r; retail 1.000 server, 1.003r client]: with `targetFreq` 2.0, `orderFreq`
  10 against 2 did not slow target picks after a swap or a kill, 30 AI on one target included (one run each). Not run:
  a lower `orderFreq` or `targetFreq` with 30 AI.
- **Fewer others on a target** [R, retail 1.000 server]: with two other vehicles targeting one of two equal targets, a
  new guard took the other. That fits the exe reading's term [E], but too few trials show it.
- **Being hit first** [R, retail 1.000 server]: of two attackers, the guard's first pick was the first to hit it only
  about half the time. Not run: whether a guard that stands at its point when hit picks otherwise than one just moved
  there.

## 3. How Dynamix's campaign scripts bound a chase [S; not run]

The stock campaign gives a new order rather than leave the end of a fight to the pilot. Their pilots are set in the
`.mis` ([`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 3). The forms:

- A timer that re-orders while a distance holds: `CA1.cs`, `boundCheck()` every 15 s: within 2000 m of the base,
  `HoldPosition` true, false 10 s later, and `Guard` on the base's power.
- `Retreat` followed 40 s later by a scheduled `Guard` on the road's end: `CE2.cs`, `Convoy::vehicle::onAttacked`, the
  only `Retreat` in the campaigns.
- The script choosing the target by distance and ordering `Attack` itself: `HE1.cs`, `updateOrder()`, the player within
  400 m.
- `Attack` with `HoldPosition` true after it: `HB1.cs`, the patrols; `hc3.cs`; the squad menu's `onAttackMyTarget()`
  in `missionStdLib.cs`. What the hold does there: [`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 4, `HoldPosition`.
- `HoldFire` true to end a fight: `HA0.cs`, `imperialsRetreat()`.
- Vehicles more than 1500 m from the player destroyed with `damageObject(%id, 50000)`: `CE2.cs`,
  `metagensAreEscaping()`.

## 4. Retarget handlers and what the OV authors found [C]

- **One handler retargets all the attackers of one victim**: every AI whose target is destroyed gets
  `TargetDestroyed` in `vehicle::onMessage`, whoever destroyed it (Orogogus, tJY forum, 2000: "no one ends up standing
  idle just because someone else killed their target for them"). The next target is the script's own choice:
  - Dolf Kooz's `pickPlayer()` (126 files) tries random player numbers up to 100 times for a vehicle that is not `""`
    and not `isGroupDestroyed()`, and returns 0 if none. His handler whole: the `.cs` skill's
    [`references/patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 12.
  - Orogogus's `findNearestFoe()` (`ODM_City_on_the_Edge.cs`) takes the nearest of the other team's roster by
    `getDistance()`.
  - Stock `CC3.cs` picks one of `PlayerSquad` and schedules the order 1 s later [S].
  - Handlers of the same kind (`TargetDestroyed` in `vehicle::onMessage`, then a new `Attack` order) are in
    `Boot Camp.cs` of the MP Campaigns pack (78 copies) and in `OVStdLib.cs` (`OVSelectTarget()`).
- **Re-ordering the same target did not help idle attackers.** `OVStdLib.cs` re-ordered a fifth of its attackers every
  4 s ("order() seems like a cpu drain, dole them out to only 1/%skip at a time"); its authors found it did not help
  ("Repeating their attack orders didn't seem to help much", Orogogus; "OV - Overrun", tJY, 2000). Its later versions:
  - choose a fresh target instead (3.2);
  - destroy an attacker that has not moved for 3 checks (3.4, `OVReviewAI`);
  - name the causes found (3.5): "maps with items that have Script Class \"target\" but are not designated as
    Targetable" and a script bug.
- **What `OVStdLib.cs` asks of a structure the AI are ordered to attack** (its header): "Visible, Sensorable, take
  4000-20000 damage, and be Targetable. Never Indestructible. Do NOT make turrets targets. AI will attack them anyway."
  Its attackers' pilot has `activateDist = 3000.0`. Earlier versions had 200, then 1000; with 1000, AI more than
  1000 m off stood until a player came within 1000 m (Pincushion).
- **Stock's own form of the next target after a structure** [S], `HA4.cs`: a group of AI attacks the hangars, the
  target given as the path of the hangars' group, and each hangar that falls to them renews the order in its handler,
  at once:

  ```
  function hang::structure::onDestroyed(%destroyed, %destroyer)
  {
      if( %destroyed == getObjectId($cage) )
      {
          // ... the hangar that must not fall: the mission is lost
      }
      else if( (%destroyed != $cage) && (getGroup(%destroyer) == getObjectId($imp3)) )
      {
          order($imp3, attack, "MissionGroup\\base\\hangers" );
      }
  }
  ```

  `MartianNight.cs` (its author is not named) sends three AI Hercs from a tower to the next building the same way, one
  `order()` each [C]. Not run: whether the pilots' own choice in that moment can take over the order.
- **The next target after a structure** comes from the structure's handler: in `OVStdLib.cs` 3.5
  `target::structure::onDestroyed` calls `OVDeleteTarget()`, which calls `OVSelectTarget()` for every attacker whose
  victim it was. 3.5 also calls `OVSelectTarget()` on a timer, for each attacker every 10 s with a chance of one in
  eight (`OVReviewAI()`); it orders the attacker onto the nearest target on the library's list, structures and players'
  vehicles alike.
- **"AIs love to attack destructible buildings"** (Orogogus, tJY, 2000) is not borne out in the stock WAR maps:
  `WAR_Martian_Standoff.cs` orders its six AI Hercs to `guard` paths and gives no `Attack` order, and the AI ignore
  every structure besides turrets [S]. `OVStdLib.cs`, the script he was watching, orders its attackers onto the base's
  structures.

## 5. Server load: the measured values and the reports

- **The limit a player meets** [R, 1.003r]: a 1.003r server held 90 to 97 AI with no hang, at about 8% of one
  processor core, while a client joined to it ended at about 60 AI. On OpenGL a client stayed up through 81 AI, the end
  of its run [R, 1.003r client, retail 1.000 server], and with a crowd 1 km off through 200 [R, retail 1.000 server,
  1.003r OpenGL client]. One AI's delay to its first hit showed no trend from 0 to 50 AI [R, 1.003r].
- **The client's frame rate** [R, retail 1.000 server, 1.003r OpenGL client]: 0 to 24 heavy Hercs fighting 500 m in
  front of the client gave no step in its frame rate, and a crowd of up to 200 2.4 km off none either; 1 km off, the
  frame rate fell with the crowd's size (about 17 fps at 20 AI to 9 at 200).
- **Each AI does less** [R, retail 1.000 server, 1.003r client]: their mean speed fell with the count, and the hits per
  AI per minute held at up to 24 AI and fell from about 200 to 150 between 25 and 199 AI. No run counted shots or
  heading changes.
- **The "Error allocating virtual memory ... 120 MB free disk swapfile space" box** [E, 1.003; seen with about 200 AI in
  a modified 1.003 build]: the engine keeps one 32-byte header for each live allocation, in a table made for 200,000 of
  them, and the box comes when the table is full. 1.004 has the same number in its code; no run on it. With 200 AI the
  table was full about 5 minutes after the start [R, a modified 1.003 build]. Each `setPilotId()` on a vehicle already
  in the world adds about 70 entries, so somewhat under 3,000 such calls fill it by themselves [E, 1.004, a calculation;
  not run]. Swap space, RAM and the 2 GB limit play no part; the same box with few players on a small mission has
  another cause.
- **Rock's report on his Turkey Shoot** (20 AI "turkeys" and one AI "Farmer", made by script) [C]: a 300 MHz Pentium II
  with 128 MB as a dedicated server used 40% of the processor and 93% of the memory with 8-10 players. AI get lost in
  cities and on the far side of steep hills, and AI dropped at a building site end up inside the building (he left the
  city maps out of the list).
- **Rock's heal and the HUD** [C]: Rock saw damage on the HUD of a vehicle that was healed, gone once his heal script
  made fewer calls (`RocksServerAdmin` `version.txt`, 2001).
- **The community's caps** [C]: `cybridassault.cs` (the MP Campaigns pack) `$maxAI = 20;` and
  `%maxAI = $maxAIRatio * %playerCount;` with a ratio of 2; `WAR_AI_vs_Human.cs` `$maxAI = 13;` with a running count.
- **Vehicles left behind** [R, 1.003r and 1.000]: about 5.4 MB per mission change for each 50 Hercs and 50 wrecks,
  never given back.

## 6. Rock's surviving scripts [C]

Rock (rockshq.com) put his AI game modes out as packs: a `RocksStuff` folder of scripts beside the game's. Three of his
game modes survive whole (the third, Turkey Shoot, is not described here); a Four Horsemen later than v1.1 is not known to survive.

**How his scripts reach the AI vehicles.** His `RocksDMLib.cs` holds copies of the stock `DMstdLib.cs` callbacks
(`vehicle::onAdd`, `vehicle::onAttacked`, ...): "each function has one line added to it", a call of his own
(`RocksVehicleOnAdd(%this);`). `RocksAdminStubs.cs` passes each on to the game mode's `EXTVehicleOnAdd`,
`EXTVehicleOnAttacked` and so on. Stock's deathmatch `vehicle::onAdd` returns early for a vehicle that is no player's;
in his `RocksDMLib.cs`, the packs' and the admin package's, that `return` is commented out, so his added call runs for AI vehicles
too.

**Four Horsemen v1.1** (`RocksHorsemen.cs` and the server file `Rocks4HServer.cs`, 2002): four hard AI whose targets
the script chooses. It runs as written [R, retail 1.000 server, 1.003r client]: the four were made, patrolled,
respawned and ran their three rounds, and all four went for a player put near them. What the file does:

- **The pilots:** four `Pilot` blocks, `Horseman1`..`Horseman4`, ids 34-37, defined inside the function that runs once
  at the mission's start: `skill` 1.0, `accuracy` 1.0, `aggressiveness` 0.1, `ActivateDist` 1000, `deactivateBuff`
  100, `targetFreq` 0.0, `trackFreq` 0.0, `fireFreq`, `LOSFreq` and `orderFreq` 0.2.
- **The vehicles:** 20 s after the first player's vehicle is added (`$Rocks4HStartDelay`), each Horseman is made from
  its own `.veh` file with `loadObject()`, put in `MissionGroup`, given `setPilotID(%obj, 34+%which)`, its team and the
  colour `setVehicleSpecialIdentity(%obj, on, $RocksAITeamColor);` (`"YELLOW"`), and kept in a slot array,
  `$RocksHorsemen[%which] = %obj;`. The leader is the first live slot (`Rocks4HSetLeader()`). A destroyed one's slot is
  zeroed and it respawns near the leader after 120 s; three rounds a mission (`$RocksMax4HCycles`).
- **The targets:** chosen every 8 s unless an order went out meanwhile (`$Rocks4HTargetFreq`), and at each kill.
  `RocksAllocateTargets()` sorts the players within 800 m of the leader nearest first and gives each Horseman
  `order(%horseman, attack, %victim)`. Rock: "We allocate targets from closest to farthest because the closest targets
  represent the largest threat", and "If victimcount is greater than horsemencount, then the horsemen will double-up on
  the closest players until the odds are even (one-for-one allocation)". As the code stands [C, read from the code]:
  - As many players in range as Horsemen: one each. Fewer players: the list starts again at the nearest one, so some
    players get two Horsemen or more.
  - More players than Horsemen: they double up only with three Horsemen alive. The count becomes 2, so the three share
    the two nearest players. With four or two alive it becomes 2.5 or 1.5, which the loop's whole number never equals,
    so each takes a different one of the nearest.
- **With no target in range:** a player farther off who targets or hits one of them becomes the "lone target" the
  group drives toward, `holdfire` on. With no one to go after, the four are sent to nav points of the script's own,
  `holdfire` on too.
- **Its own formation:** "Since the formation-order doesn't work well (the hercs scoot and teleport around like they
  were catching up to the game-positions), I do my own formations by plotting a group of 4 positions at each of the
  four navpoints, thus simulating a Line formation. Then I just order the horsemen to those grouped positions." Each
  Horseman gets `order(%horseman, guard, x, y, 0)` to its position.
- **AI against AI:** when one Horseman hits another, the script gives the group its route order again: "If the AI is
  attacking another AI (they ran into each other), then we need to re-issue the formation command"
  (`Rocks4HOnAttacked`). Rock kept one colour's AI from "shooting each other, which is only a problem because it runs
  in DM mode" by turning their own target choice off ("various pilot parameters to zero", the sensors deleted) and
  choosing targets in the script.
- No `postAction()`, no shield or SCAP posting and no linked list are in it.

**Killer Klones v2.0** (`RocksKlones.cs` and `RocksKKServer.cs`, 2001-2002; 1.1 "Placed the package into the public
domain"; 2.0 "Added the AI Auto-Scapping"). The oldest surviving script that posts SMOD and SCAP to AI:

- **The clones:** each player's vehicle is copied with `cloneVehicle()`, dropped by `dropPod()` "outside a ring of at
  least 500 meters" from it, given one of five pilots (`RocksClone0`..`4`, ids 28-32, `skill` and `accuracy` 0.2 to
  1.0, `aggressiveness` 0.1, `ActivateDist` 2000, `targetFreq` 1200.0), and 8 s later ordered `attack` on that
  player's vehicle.
- **Names:** "Turns out that you can't set a unique name on a clone. The next herc that gets this pilot would overwrite
  the name for all hercs that use the same pilotID."
- **The hooks:** `EXTVehicleOnAdd` calls `RocksCloneVehicleOnAdd()`, which calls `RocksScapSniffer(%vehicle)`;
  `EXTVehicleOnAttacked` calls `RocksCloneVehicleOnAttacked()`, which calls `RocksScapHit(%attackee)` for a vehicle
  with a SCAP. The vehicle is unlinked in `vehicle::onDestroyed()`.
- **`RocksScapSniffer()`** returns at once unless `$RocksAIScap` (TRUE) or `$RocksHumanScap` (FALSE) chooses the
  vehicle (AI only: "it would clash with the player who is trying to do his own scap control"). Then it walks the
  vehicle's components with `getComponentCount()` and `getComponentId(%vehicle, %i)`: 840 is a SMOD, 845 a SCAP, and
  the shield's id gives the estimate's values from a table in the script (below). It posts
  `postAction(%vehicle, IDACTION_SHIELD_FOCUS_ADJ, 1);` to a vehicle with a SMOD, and links a vehicle that carries
  either.
- **Rock's shield table** (`RocksKlones.cs`, `RocksScapSniffer()`; `scapeff` the efficiency, `scapload` the full load,
  `scaprate` the charge per second):

  | id | shield (Rock's comment) | scapeff | scapload | scaprate |
  |---|---|---|---|---|
  | 300 | Stnd Shield | 1.6 | 1500 | 25.0 |
  | 301 | Prtctr Shield | 1.8 | 1800 | 25.0 |
  | 302 | Guardn Shield | 1.67 | 2000 | 30.0 |
  | 303 | FstChrg Shield | 2.5 | 2125 | 50.0 |
  | 304 | Centrn Shield | 1.92 | 2300 | 30.0 |
  | 305 | Replsr Shield | 1.8 | 2880 | 35.0 |
  | 306 | Titan Shield | 2.0 | 2400 | 35.0 |
  | 307 | Medusa Shield | 1.8 | 3600 | 40.0 |
  | 326 | Alpha Shield | 1.5 | 1500 | 25.0 |
  | 327 | Beta Shield | 1.8 | 1620 | 25.0 |
  | 328 | Gamma Shield | 1.64 | 1800 | 30.0 |
  | 329 | Delta Shield | 1.8 | 2160 | 30.0 |
  | 330 | Epsilon Shield | 1.9 | 2470 | 35.0 |
  | 331 | Zeta Shield | 1.95 | 3120 | 40.0 |
  | 332 | Eta Shield | 1.95 | 2730 | 35.0 |
  | 333 | Theta Shield | 2.6 | 3900 | 35.0 |

  A vehicle with a SCAP and none of these shields gets no SCAP posts (`%vehicle.scap = 0`, "catch the case of no
  shields"). `scaprate` and `scapeff` are stock `datShield.cs`'s `chargeRate` and last column (`constant`), rounded;
  `scapload` is the shield's `chargeLimit` times that value (Standard Shield: 938 × 1.6 = 1500) [S, `datShield.cs`;
  C, Rock]. Rock calls them "known values right out of the game". The script holds them as constants and does not read
  the data file; only `$RocksHitFactor` is his estimate.
- **The list:** a doubly linked list over two dot-operator variables. `RocksLink(%object)` puts a vehicle at the head
  (`%object.head = $ListHead;` ... `$ListHead = %object;`); `RocksUNLink(%object)` takes it out from anywhere. Rock's
  warning: "Because of the way SS works, the object BETTER EXIST! ... A nonexistent object will corrupt the list and
  will most likely crash your machine. So make sure you create objects BEFORE you link them, and then unlink objects
  BEFORE you delete them."
- **The loop:** `RocksScapVisit()` walks the list every `$RocksVisitTime = 250` ms (in milliseconds; the script turns it
  into visits per second, `floor(1000.0 / $RocksVisitTime)`), scheduling itself again. It posts
  `postAction(%next, IDACTION_SHIELD_TRACK, 1);` to each vehicle with a SMOD, "to simulate shield-tracking". For each
  with a SCAP it calls `RocksScapCharge()`, which raises the estimate by the charge rate divided by the visits per
  second, up to the full load.
- **The SCAP from an estimate:** "Since I can't seem to directly determine the real-time shield level of a vehicle, I
  have to simulate it with estimations." Each `vehicle::onAttacked` takes `scaprate * scapeff * $RocksHitFactor` off the
  estimate in `RocksScapHit()` (Rock: "arbitraryFactor = 1.0 is just about right"). When it reaches 0 the script posts
  `postAction(%vehicle, IDACTION_USE_SHIELD_CAPACITOR, 1);` and starts again from the full load. It does not time the
  SCAP with `getSimTime()`; that command's unit (seconds, with fractions) is in the `.cs` skill's
  [`references/commands.md`](../skills/starsiege-cs-scripting/references/commands.md). How often that is, worked out from the table: after 34 to 50 hits that come quickly (17 with
  the shield 303), and later when they are spread out, since the estimate charges in between. The pack holds no data
  file, so it leaves the SCAP's `selfDamage` as the server has it; whether his AI's SCAPs failed, the script does not
  say.
- Not known: the SCAP rate the AI servers with the no-scap-pop mod used; whether shield posts to AI are safe before a
  player has joined (Rock's AI are all made after a player's vehicle is added).

## 7. Other community forms of the shield loop [C]

- **Slot arrays, not a list:** Rock was the first to post SMOD and SCAP to AI by script, in his Four Horsemen (the
  surviving v1.1 has no such loop); a linked list held such a loop to very few AI Hercs. A `for` loop over slot arrays
  (`$redTeam[%i]`; the `.cs` skill's [`patterns.md`](../skills/starsiege-cs-scripting/references/patterns.md) 9, "The plain way: slots filled at the spawn") ran about ten times
  as fast, so a server could run it for more AI.
- **Drake's `smodFocus()`** (`duelStdLib.cs`): soon after `setPilotId()` on a new AI (the next line in the 2017 copy,
  seven lines on in the 2020 one) it calls `smodFocus(%newAI)`. That posts `IDACTION_SHIELD_FOCUS_ADJ` 1 six times,
  one at once and five scheduled 0.1 s apart
  (`schedule("postAction(" @ %vehicleId @ ",  IDACTION_SHIELD_FOCUS_ADJ, 1);", 0.1);` ...), and
  `IDACTION_SHIELD_TRACK` 1 at once, before the scheduled ones: a single track post, which is not enough for an AI
  ([`SKILL.md`](../skills/starsiege-cs-scripting/SKILL.md), section 8, "Why the tracking is posted on a loop").
- **A fragment in `dm_avalanche.cs`** (mkhcybrids): `vehicle::onAdd()` calls `actiontest()`, which posts
  `IDACTION_SHIELD_FOCUS_SET` 1 and `IDACTION_SHIELD_TRACK` 1 to `$THIS`. Its SCAP post and its repeating
  `schedule("actiontest();",1);` are commented out. `$THIS` is set after the call, so each post goes to the vehicle
  added before.
- **The no-scap-pop data mod** sets the SCAP's `selfDamage` to 0 (`newCapacitor ( 845 , ShieldCapacitor, 1500 ,
  25.00 , 0.0 );`, stock `0.1`). A map that keeps the field may ban the parts instead: Nightfall's
  `AI_CybriTron_Earth_Arena.cs`, `allowComponent(840, FALSE);   //   SMOD SHIELD MODULATOR: AI DON'T GOT IT, NEITHER
  CAN YOU!`.
