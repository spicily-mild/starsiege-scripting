# How the engine finds a handler

**Home of:** how the engine picks the handler it calls, and what each callback is told, case by case.
**Not here:** the list of callbacks and their arguments (`SKILL.md` section 4); patterns built on a callback
(`patterns.md`). A tag covers the sentence it ends.

## The lookup order

**The engine calls only the first handler that exists** of `<objectName>::<kind>::<event>`,
`<scriptClass>::<kind>::<event>` and the plain `<kind>::<event>`, for a vehicle, structure, turret or trigger [E; the
class form, `pinball::structure::onScan`, also in the M.I.B. tutorial, C]. The script class is the "Script Class:"
field set on the object in the mission editor. A specific handler replaces the general one for that object: call the
general function yourself if both should run (how: `patterns.md`, section 5).

- **For an event that names two vehicles, the name and class are those of the first argument**, the object the event
  is for: stock `HA1.cs`'s `Convoy::vehicle::onAttacked(%this, %who)` runs for an attacked convoy vehicle and tests
  `getTeam(%this) != getTeam(%who)` [S], and `HD1.cs`'s `a::vehicle::onTargeted(%targeted, %targeter)` is written for its
  Cybrid squad A being targeted [S; not run].
- **The name form works for a script-made vehicle**, by the name given in `newObject("ScCtl", Herc, 33)`:
  `ScCtl::vehicle::onDestroyed` runs for it, and several vehicles made with one name all get that name's handlers
  [R, 1.004, 1.000 and 1.003r]. On a vehicle that has both, the name's handler wins over the class's [R, 1.004 and
  1.000].
- **It works for a trigger placed in the `.mis` too, and wins over the class there** [R, 1.004 and 1.000]. So a pad's
  name counts before its script class: stock `DM_Avalanche`'s pad named `PurpleZen` has the class `PurpleAmmo` [S].
- **And for a structure of the `.mis`:** stock `training4.cs` hears the scan of the object named `Bunker`, which has no
  class, with `bunker::structure::onScan` [S]; Com. Sentinal's `DM_Mini_Base.cs` and mike the goad's `Move it.cs` do the
  same, and other maps hear hits and destruction so [C]. On an object that has a class too, each event is looked up by
  itself: `TDM_City_on_Edge.cs`'s `nGen`, class `RedZen`, is scanned through `nGen::structure::onScan` and destroyed
  through `RedZen::structure::onDestroyed` [C].
- **The handlers are fixed when the vehicle is made**, from the name it has then and its class [R, 1.004, 1.000 and
  1.003r]. A handler of its name defined after it was made is not used (the plain one runs); after `renameObject()`
  the old name's handler still runs, on 1.000 also in the next mission. So define a name's handlers at the top of a
  file, before the vehicles are made. The checker warns on a vehicle handler defined inside a function, an `if` body
  or `eval`/`schedule` text, and on `renameObject()` to a name that has handlers. The engine resolves the handlers
  again when a mission starts [E]; not run.
- **A class comes only from the `.mis`.** No script command gives a vehicle a script class: `%v.class = ...` is a
  syntax error (`class` is reserved), and `dataStore(%v, "class", ...)` and an array do nothing [R, 1.004, 1.000 and
  1.003r]. No command of the index is named for reading a class [E, the names only]. A script knows the class by the
  handler that ran (`cybrid::vehicle::onDestroyed()` runs only for that class) and tells vehicles apart by their group
  (`if (getGroup(%this) == $delta)`, stock `HE1.cs`) [S].
- **A class handler meant for the map's AI tests that the vehicle is no player's,**
  `playerManager::vehicleIdToPlayerNum(%v) == 0`: a saved vehicle file keeps its class for `loadObject()` (next line),
  and whether a joining player's vehicle can bring one along is not known. Velax's `S&S Check Your Seals.cs` destroys a
  player's vehicle that arrives in such a `vehicle::onAdd()` [C].
- **A copy keeps the class and its handlers, not a new name.** `<class>::vehicle::onAdd` and `onDestroyed` run for
  Hercs given a class in the `.mis`, for their `storeObject()`/`loadObject()` copies, for their `cloneVehicle()` clones
  and for a clone of a wreck [R, 1.004, 1.000 and 1.003r]. A clone has no name (`getObjectName` reads `False`). A
  `loadObject(NewName, ...)` copy and a clone renamed by `renameObject()` get the class's handler, not the new name's
  [R, 1.004 and 1.000]. So a clone of a player's vehicle has no class, and `AIherc::vehicle::onArrived` never runs for
  it: use the plain handler and leave players out with `if(playerManager::vehicleIdToPlayerNum(%this) != 0) return;`, as
  `WAR_City_on_the_Edge.cs` does [C; not run].
- `damageObject()` calls no `onAttacked` handler of any form [R, 1.004, 1.000 and 1.003r].
- The 13 vehicle events looked up this way: `onAdd`, `onAttacked`, `onEnabled`, `onDisabled`, `onDestroyed`,
  `onArrived`, `onScan`, `onSpot`, `onNewLeader`, `onNewTarget`, `onTargeted`, `onMessage`, `onAction` [E].

### A trigger made by script

**A trigger made by `newObject("Pad", SimTrigger)` (then `addToSet` and `setPosition`) gets only the plain
`trigger::` handlers** (`trigger::onAdd`, `onEnter`, `onContact`, `onLeave`), never `Pad::trigger::` [R, 1.004 and
1.000]. Its `onAdd` runs inside `newObject`, and `getObjectName` reads `False` there. Test the name in the plain
handler, as the Circular Logic mines do: `getObjectName(%trigger) == "mine"` in `trigger::onEnter` [C]. The checker
warns on a `<name>::trigger::` handler whose name is made by `newObject(name, SimTrigger)`; no corpus script has one.

- It is small: it caught a Herc 5 m from its place, where a `.mis` trigger catches at 20 m [R, 1.004 and 1.000].
  Not run: a size between 5 and 20 m.
- A `storeObject()`/`loadObject()` copy of a `.mis` trigger works as the original: its class's handlers run
  (`YellowHeal::trigger::`), never those of the name `loadObject` gave it, and it has the original's size (caught at
  20 m, not 50 m) [R, 1.004 and 1.000]. SS_Mega_Arena makes its heal pads so, from templates kept in
  `MissionGroup/StoredObjects` of its `.mis`, handled by class [C].
- A `.mis` trigger moved by `setPosition` catches at its new place [R, 1.004 and 1.000]. Not run: `renameObject()` on
  a trigger.
- **Many `.mis` triggers, one handler:** give them one script class and names that end in a number, and ask
  `getObjectName(%trigger)` which one it was. Gen. Raven [M.I.B.]'s `CTF_Mirage.cs` has 30 flag triggers at each base,
  `purpleTrigger1` to `purpleTrigger30`, class `purpleFlagTrigger`; only the one named `"purpleTrigger" @
  $purpleActiveFlag`, drawn anew with `randomInt()`, is the real flag [C].
- **No command switches a trigger off,** made by script or in the `.mis`: test a variable of your own first in its
  handler (`commands.md` 2, "`activateObject` and `deactivateObject`").

### Where the editor's class field is kept

**The mission editor saves each object's class ("Script Class:") in the `.mis`, beside its name** [S, the stock `.mis`
files read with a decoder of their records]. For structures, triggers and turrets it is plain text in the record:
WAR_Martian_Standoff's generators carry `redGen1` ... `yellowHQ`, the classes of its `redGen1::structure::onDestroyed`
and the rest; DM_Bloody_Brunch's heal pad carries `ZenHeal`. A vehicle's record (Herc, Tank, Flyer) is compressed, so
its class cannot be found by searching the file as text. Read with the decoder, 1,452 of the 3,044 vehicle records in
778 `.mis` files hold a class, 144 different ones: HA1's vehicles carry `convoy`, `patrolA`, `patrolB`, `rebel` and
`flyer` (its `convoy::vehicle::onDestroyed` and the rest), HB1's `impPatrol1` ... `impPatrol5`, CC1's `human` and
`transport`.

### A group's name is not a handler prefix

**The engine never looks at the groups above an object** [E]: putting a vehicle in a group with `addToSet` gives it no
handler of the group's name, at any depth, and a vehicle whose own name has a handler gets that one [R, 1.004, 1.000
and 1.003r]. Stock handlers named like a group (`HB1.cs`'s `impPatrol1::vehicle::onMessage` for the Hercs `imp1`-`imp3`
in `MissionGroup/impPatrol1`; `CC1.cs`'s `human::vehicle::onAttacked` for Hercs in `MissionGroup/vehicles/HUMAN/...`)
work because Dynamix gave those vehicles a class of the same word [S]. To act on a group's members, test the group in
the plain handler: stock `HE1.cs` sets `$delta = myGetObjectId("MissionGroup\\vehicles\\CYBRID\\Delta");` (an id) and
tests `if (getGroup(%this) == $delta)` [S]. It works inside `vehicle::onDestroyed()` too, where the destroyed
vehicle still reads its group (`commands.md` 2, the `getGroup` row): stock `HC2.cs` counts a group's losses so and
completes an objective at 0 [S].

## When `vehicle::onAdd(%veh)` runs

- **Every vehicle added runs it**, a player's or an AI's. Each drop-in, the first and every one after a death, adds a
  new vehicle; the M.I.B. Scripting Tutorial puts its "when they spawned" code here [C]. A new vehicle's dot-operator
  variables start empty (`dot-operator-variables.md`).
- For a script-made vehicle it runs inside `newObject` / `loadObject`, before the call returns [R, 1.004, 1.003r and
  1.000]. For one placed in the `.mis` it runs during `loadObject("MissionGroup", <map>.mis)`, before `onMissionLoad`
  [R, 1.003r and 1.000].
- A vehicle is added with full ammunition and full armor, so a `reloadObject()` or `healObject()` here changes nothing
  (`commands.md`, the heal and reload row).

## Who `%destroyer` is in `vehicle::onDestroyed(%destroyed, %destroyer)`

**`%destroyer` is the vehicle's last attacker, and it is not always a vehicle.** Dynamix says so in `DMstdLib.cs`:
"this is weird but %destroyer isn't necessarily a vehicle" [S]. To say why a vehicle died by script, mark it before the
kill: `patterns.md`, section 5, "Saying why a vehicle died".

- **When nothing hit the vehicle, it is its own `%destroyer`.** A Herc destroyed by `damageObject(%v, 100000)` or
  `healObject(%v, -50000)` with nothing fired at it gives `isObject(%destroyer)` True,
  `playerManager::vehicleIdToPlayerNum(%destroyer)` 0, stock's message "<name> died." and no `KILL:` console line; the
  engine calls `vehicle::onDestroyed()` inside the command, before the script's next line [R, 1.000 server]. So
  "nobody's kill" is tested as `%destroyer == %destroyed`, the test stock `DMstdLib.cs` makes before `antiTeamKill()`
  [S].
- **A script kill keeps the last attacker.** `damageObject(%v, 100000)` or `healObject(%v, -50000)` on a vehicle that
  another had hit gives the hitter as `%destroyer`, and stock's death message credits it [R, 1.000 server]. When the
  hitter is a player's vehicle, `vehicleIdToPlayerNum(%destroyer)` is the player's number and the console prints
  `KILL: <killer's player number> <victim>` (`KILL: 2049 2048`) [R, 1.000 server, 1.003r client; `healObject` with a
  player hitter not run]. Stock clears the last attacker with `resetLastHitBy(%v)` before its own `damageObject()`
  (`antiTeamKill()`: "since whatever we do will kill the offender, avoid recursion"; `blast()`, so that no attacker is
  credited) [S]. After it the vehicle counts as hit by nobody, so a script kill then gives the
  vehicle's own id [E, 1.004; not run].
- **A blast by `damageArea()` gives -1,** which names no object [C; E, 1.004]; who had hit the vehicle before is
  forgotten [E, 1.004; not run]. Gen. Raven's Command & Destroy maps know their satellite strike by it, and pay the
  player whose number the script kept when the strike was ordered. Inside `vehicle::onDestroyed(%destroyed,
  %destroyer)`:

  ```
  %player = playerManager::vehicleIdToPlayerNum(%destroyer);
  if ((%player == 0) && (%destroyer == -1))
  {
     %owner = $lastKSAT;            // the player who ordered the strike
     %owner.extraKills++;
  }
  ```

  (shortened; Com. Sentinal's `SS_Sorcery.cs` makes the same test) [C]. `%destroyer == %destroyed` does not catch this
  case; `vehicleIdToPlayerNum(%destroyer)` is 0 for it [R, 1.004 and 1.000]. When the blast destroys only the pilot or
  the reactor, the vehicle dies 2.5 to 3 s later as its own `%destroyer`, unless somebody hits it in between [E, 1.004;
  not run].
  - **When several players can cause a blast, write the shooter on the victim just before it** and take the note away
    soon after (after Com. Sentinal's `ES2_Plasma_Cannons.cs`) [C; not run]:

    ```
    function my_blast(%shooter, %target)              // two vehicle IDs
    {
       %player = playerManager::vehicleIdToPlayerNum(%target);
       if (%player != 0)
       {
          %player.killer = playerManager::vehicleIdToPlayerNum(%shooter);
          schedule("my_noKiller(" @ %player @ ");", 2);
       }
       damageArea(%target, 0, 0, 0, 50, 1200);
    }
    function my_noKiller(%player) { %player.killer = 0; }
    ```

    In `vehicle::onDestroyed()` take the player of `%destroyed` as `%player` and pay `%player.killer` when
    `(%destroyer == -1) && (%player.killer != 0)`. Two faults of his script are put right here: it does not test for
    -1, so a later kill by an AI pays the shooter; and its `noKiller(%player)` clears `%player2.killer`, a name it was
    never given, so the note stays until the next drop-in.
  - **When several weapons blast,** a second `$global`, set beside the shooter's, says which it was, for the death
    message (`C&D Starsparkle.cs`, Gen. Raven and :e: [TA] Ghost Velax @) [C].
  - **To pay whoever hit him last before the blast,** keep him yourself: `%this.attacker = %object;` in
    `vehicle::onAttacked(%this, %object)` when the two differ, 0 in `vehicle::onAdd()`, read in
    `vehicle::onDestroyed()` ({HM} Sabre's `DM_Burst_Arena.cs`) [C].
- **To credit a player, do what stock does:** `%player = playerManager::vehicleIdToPlayerNum(%destroyer); if (%player
  != 0)` (`CTFstdLib.cs`, `WAR_Martian_Standoff.cs`) [S]. It is 0 for anything but a player's vehicle, an AI Herc and a
  turret included [R, 1.004 and 1.000], and a player's wreck still gives the player's number [R, 1.004]
  (`commands.md` 13), so no separate test that `%destroyer` is a vehicle is needed, and
  `vehicleIdToPlayerNum(%destroyed)` works on the destroyed vehicle inside the handler. Test `%destroyed !=
  %destroyer` first, or the own-id case credits the destroyed player himself; `Starsiege_Football.cs` does so ("If this
  player didn't kill themselves...") [S]. Stock WAR's team test (`getTeam(%destroyer) != getTeam(%this)`) keeps that
  case out there.
- **Rewarding the destroyer:** scripts heal or reload `%destroyer` with no test of what it is, keeping out only the
  own id, so a vehicle nobody destroyed earns nothing. `DUELS.cs` (by {KOD}~Darkstar~HC) runs
  `reloadObject(%destroyer,10000);` and, once the destroyed vehicle is a player's, `healObject(%destroyer,50000);`;
  `duelStdLib.cs` (by the handle `:e: Drake`) heals and reloads it after its own test, `if(%destroyer.isAI)` [C].
  Stock `DM_Terran_Conquest.cs` acts on an attacker the same way: `Buddha::structure::onAttacked(%destroyed,
  %destroyer)` calls `healObject(%destroyer, -10000);` five times, destroying whoever shoots the statue [S]. How a
  full heal is written: `commands.md`, the heal and reload row. Not run: a `%destroyer` that was itself destroyed in
  the same moment.
- **Ramming a structure makes the rammer his own last attacker.** Each ram into a building calls `vehicle::onAttacked`
  three times with the rammer's own vehicle as attacker, and calls no `structure::onAttacked` [R, retail 1.000 server,
  1.003r client]. A ram does not destroy the rammer by itself: each ram takes a share of what is left of every part
  (20 rams took a part from 16% to 5%) [R, 1.000]. Players used it to deny an attacker the kill: after a ram, a leave
  gives `vehicle::onDestroyed()` the rammer as his own `%destroyer` (`KILL: 2049 2049`, stock's "<name> died."), where
  without the ram the AI that had hit him is `%destroyer` and its kill message is printed [R, retail 1.000 server,
  1.003r client].
- **A leave, or a return to the vehicle bay, destroys the old vehicle.** At a leave `player::onRemove` runs first, then
  `vehicle::onDestroyed`, with the vehicle as its own `%destroyer` when nothing had hit it [R, 1.003r and 1.000] and
  with the last attacker when something had (unless a ram came after the hits, above) [R, retail 1.000 server, 1.003r
  client]. Dynamix's DrAwkward on the tJY forum (1999), asked whether a player quitting counts as being killed: "yes
  quiting is a death" [C]. To leave him out of a count or a message, mark the player in `player::onRemove(%player)`
  (`%player.late = true;`) and test the mark in `vehicle::onDestroyed()`:
  `%player = playerManager::vehicleIdToPlayerNum(%destroyed); if (!%player.late)`. Com. Sentinal's `NASHERCstdLib.cs`
  does so with `.late`, {HM} Sabre's `TDM_Bombardment.cs` with `.dead` [C].
- **Esc alone destroys nothing.** Esc, then YES, brings a player to the wait room; his vehicle stays in the world [R,
  1.000 server, 1.003r client], no callback tells the script, and JOIN GAME puts him back into it while it lives [E,
  1.004]. If he then opens the VEHICLE LAB (the vehicle bay), his vehicle is reported destroyed, as at a leave. The
  game's own warning says who gets the kill: "By entering the vehicle lab, you sacrifice your current vehicle and give
  the last person to hit you credit for the kill." (`gui.strings.cs`) [S]. So `%destroyer` is that last attacker, or
  the vehicle itself when nothing had hit it; the vehicle is deleted after the handler [E, 1.004; not run].
- **Who counts as the last attacker, at a leave and in the vehicle lab** [E, 1.004; not run]: only the very last hit,
  however long ago, one the shield took whole included. A hit by a vehicle of the player's own side gives the player's
  own vehicle as `%destroyer`, and hides an enemy's earlier hit. Nothing in the arguments tells a real kill from a
  vehicle given up after a hit.
- **Do not `kick()` or `ban()` anybody directly inside `player::onRemove`:** for the leaving player it can crash the
  server, for another player it can remove the wrong one's vehicle; kick another one a second later, by `schedule()`
  [E, 1.004; not run] (`patterns.md` 8).

## What `vehicle::onAttacked(%attacked, %attacker)` is told

- **Each hit is one call:** each projectile that hits [R, 1.003r]; each hit of a proximity mine, naming the vehicle
  that laid it [R, 1.000]; physical contact too (a ram, above; `script-kinds.md`, section 8).
- **It runs before the hit's damage lands,** the destroying hit too: that hit's `onAttacked`, then
  `vehicle::onDestroyed()`, in one tick [R, retail 1.000 server]. A heal here keeps a vehicle alive: `patterns.md` 13.
- **Energy weapons count as weapon hits like any other.** Lasers call it (all thermal in `datProjectile.cs`), and so
  did an Olympian that carried only Blasters, EMPs and Nanite Cannons (all electric or special there; which of the
  three hit was not told apart) [R, retail 1.000 server, 1.003r client]. Not run: the ELF.
- Read in 1.004's code [E, 1.004; not run]: it runs on the server only, while the vehicle is not destroyed, for plain
  weapon damage and collision damage. The program's separate damage kinds fire, heat, electric and internal do not
  call it; these are not the `Therm %` and `Elec %` columns of `datProjectile.cs` (the hits above). Splash damage calls
  it once for each part of the vehicle the blast reaches, so a script that counts calls counts parts, not shots.
- **A collision is told the same way as a hit:** no argument tells weapons fire from a hull collision, for
  `vehicle::onAttacked` and `turret::onAttacked` alike [E, 1.004; not run] (a ram into a building called no
  `structure::onAttacked`, above [R]). A script that counts attacks also counts a team mate's bump; in a ram the one
  named attacked can be the rammer (above).
- **It can run with no shot fired:** an AI Herc or tank that turns at once on an enemy within about 40 m calls it too
  [E, 1.004; not run]. Not known: which of the two vehicles is then named as the one attacked.
- `damageObject()` calls none (above).

## When `vehicle::onTargeted(%targeted, %targeter)` runs

- **A vehicle has been taken as a target,** by an AI pilot, even one that does not attack [R, 1.003r], or by a player who
  selects it [R, retail 1.000 server, 1.003r client]. `playerManager::vehicleIdToPlayerNum(%targeter)` tells which, 0
  for an AI. Test it before a `say()` to him: `say(0, ...)` goes to everybody.
- **Uses:** stock `HD1.cs` cloaks its Cybrid squad A when the player targets one of it (`if( %targeter == $thePlayer )`)
  [S]; ShatteredStar's `gl4.cs` completes the objective "get a target lock" with it; dun_Starscaper's `aa2.cs` keeps the
  player's present target; Nightfall[oAo]'s arenas tell a player whom he has targeted [C].
- **An `Attack` order does not always call it** [R, retail 1.000 server]: a first `Attack` to an AI without another
  order called nothing in 57 s, though its target could be read in the same tick; `Attack` on a guard, and
  `order(%v, Attack, 0)` that sent an AI back to an earlier target, called it inside the `order()` call. To learn what
  an order did, read `getTargetId(%ai)`; do not wait for this callback.
- **It runs again when an AI takes the same target again** after `order(%v, Attack, 0)` [R, retail 1.000 server].
- **An order given inside it is in stock:** `training4.cs`'s `BadAssHerc1::vehicle::onTargeted(%this, %who)` calls
  `attackPlayer()`, which gives `order(..., Attack, $playerId)` once, under a `$playedDeltaMessage` guard [S]. An
  `Attack` order can call `onTargeted` inside the `order()` call (`starsiege-ai-pilots`, section 4), so a handler that
  orders should act once, as stock's does (a reading; not run). Not run: an order given inside the handler.

## When `vehicle::onNewTarget(%veh, %target)` runs

An AI has just chosen another target by itself. `%veh` is the AI, `%target` what it chose, 0 when nothing is left to
choose [E, 1.004]. No script of the corpus uses it; a handler looks like this (an example, not run):

```
function vehicle::onNewTarget(%veh, %target)
{
   if (%target != 0)
      echo(getHUDName(%veh), " now goes for ", getHUDName(%target));
}
```

- **It runs on the server, for a computer Herc or tank,** when the choice it makes every `targetFreq` seconds falls on
  something other than its present target [E, 1.004].
- **It does not run** for a player's vehicle without a pilot, a flyer or a drone; for a target your script ordered;
  while `HoldPosition` is on (the target then changes without a word); or when the AI turns at once on an enemy within
  about 40 m or on one that hit it [E, 1.004].
- **An `Attack` order given inside it is lost:** right after the handler the game gives its own `Attack` order on
  `%target`. To send the AI elsewhere, give the order from `schedule()` a moment later [E, 1.004; not run].
- `vehicle::onTargeted` (above) is told from the other side: it names the vehicle that was chosen first, and some
  `Attack` orders call it too.
- Seen for two AI Hercs in a rebuilt 1.004 that had an AI system of its own [R, that build only]; not run on a stock
  exe.

## What `vehicle::onAction(%action, %value)` is told

The player has switched the cloak or the active radar, in the campaign or in training. The game calls it with
`("Cloak", "true")`, `("UseActiveRadar", "false")` and the like, nothing else, and with no vehicle ID; `Cloak` only when
the vehicle has a working cloaking device. A dedicated server never calls it [E, 1.004; not run].

- Stock `squadActions.cs` defines it, with a third argument that stays empty, and hands the word on as an order to the
  squad: `order( PlayerSquad, %action, %param1, %param2 );` [S]. A campaign script that defines it again keeps that
  line, or the squad no longer follows the player's cloak and radar.
- Starsiege Nova's copy puts the same lines inside `if(isCampaign())` [C].

## What `vehicle::onSpot(%spotter, %target)` is told

- **It is the event of the Laser Targeting Module (LTADS), component 860,** whose text reads "Enables vehicle to spot
  for artillery." (`Sim.Strings.cs`). A server's component list has to leave it allowed, as stock `Server_CTF.cs` does
  with `allowComponent(860, TRUE);` [S].
- **`%target` is empty when the target is lost,** and all three stock definitions test for it. `CA4.cs` and `ha6.cs`
  call `clearArtilleryTarget();` when `%target == ""` and `setArtilleryTarget(%target);` otherwise; `HA4.cs` does the
  same with functions of its own [S].
- **It comes once, about 6 s after the spotting starts,** and only if the target is within 1500 m and in the spotter's
  view; it comes a second time, with the empty `%target`, when the target is destroyed, goes beyond 1500 m or leaves the
  view (mike the goad's report, tJY forum, 2000) [C; the 1500 m, times the health of the part: E; not run].
- **To undo something done to the target, keep its ID when it is spotted:** the second call no longer names it. Stock
  `HA4.cs` keeps it in `$artilleryTarget`, and at `(%target == "") && ($artilleryTarget != "")` stops its guns and
  empties the `$global` [S].
- **Multiplayer maps use it for more than artillery:** in Gen. Raven's C&D maps it orders the player's turrets,
  `order(%player.turgroup, attack, %target);`, and with an empty `%target` clears them and says "Target lost. You must
  maintain target lock." [C].

## What `vehicle::onMessage(%veh, %message, %_1, … %_9)` is told

The engine calls it on the vehicle a message is for; `%message` is a word. Stock `missionStdLib.cs` defines it empty
("message distpatch"), so a map that defines it replaces nothing.

- **`TargetDestroyed`** goes to every vehicle whose target was destroyed, whoever destroyed it. Orogogus (tJY forum,
  2000): "all five attackers give off a message when their target dies, no matter who killed it" [C]. A player's
  vehicle gets it too: stock `CB1.cs` has Nexus answer it with `if( %this == $missionObject.playerId && %message ==
  "TargetDestroyed" )` [S]. So the handlers that retarget AI return first for a player's vehicle: Dolf Kooz's (60
  maps) opens `%who1 = playerManager::vehicleIdToPlayerNum (%this); if ( %who1 != 0 ) return;` [C]. His code whole, and
  the other ways scripts choose the next target: `patterns.md` 12.
  - It comes once, to the AI whose target the destroyed vehicle was at that moment, after a kill by fire and after a
    script's `healObject(%t, -50000)` alike. `%_1` is the destroyed vehicle: inside the handler `isObject(%_1)` and
    `isGroupDestroyed(%_1)` read True, and `getTargetId(%this)` is already empty. An AI ordered onto that vehicle
    earlier but on another target by then gets none. About 1 s later the AI has taken a new target by itself [R, retail
    1.000 dedicated server, 1.003r client].
  - **An `Attack` order given inside the handler is taken at once,** and one scheduled 1 s later is taken too; by then
    the AI had picked a nearer vehicle itself, so waiting gains nothing. Neither order held for long against a vehicle
    200 m nearer than the ordered one: the AI was on the nearer one 3 s after the kill (order in the handler) and 6 s
    after it (order 1 s later) [R, the same, one trial each]. Not run: two attackers on one target at the kill.
- **None for a destroyed structure:** an AI ordered onto a generator destroyed it and got no `vehicle::onMessage`,
  where an AI ordered onto a Herc got `TargetDestroyed` [R, retail 1.000 server, 1.003r client; a turret target not
  run]. A script gives such attackers their next target from the structure's own handler: `OVStdLib.cs` 3.5's
  `target::structure::onDestroyed` calls `OVDeleteTarget(%this.OVtix);`, which calls `OVSelectTarget()` for every
  attacker whose victim it was (that function gives `order(%vid, attack, %victim);` there and then), and its
  `vehicle::onMessage` returns at its first line ("targets selected via OVDeleteTarget now") [C]. An artillery gun gets
  no message either when its building falls [E, 1.004; not run].
- **No message** at a `deleteObject()` of an AI's current target, nor when the target's player leaves the game (the
  leave destroys the vehicle): AI whose target was the leaving player's vehicle got none [R, retail 1.000].
  `OVStdLib.cs` asks the same: "Do attackers get onMessage (so they can retarget) when a player leaves?" [C].
- **The artillery's:** `ArtilleryOutOfAmmo` (stock `CA4.cs`, `CE3.cs`, `HB3.cs`, `ha6.cs`: shut the gun down, or
  `reloadObject(%this, 30);`), `ArtilleryOutOfRange`, `ArtilleryMissed`, `ArtilleryHit` (stock `cd1.cs`) [S];
  `ArtilleryInRange`, in Dolf Kooz's `moonpatrol.cs` and in no stock script [C]; `ArtilleryFired`, in Dynamix's Nov
  1998 beta `HA4.cs` and `HA5.cs` and in Dolf Kooz's `moonpatrol.cs`, in no retail stock script [S, beta; C]. From
  script-made Nikes (`newObject(%n, Tank, 133)`) the engine sends `ArtilleryInRange` at the drop-in and at each new
  target, `ArtilleryFired` once per round (`%_2` the shell's id) and `ArtilleryHit` many times per shell, each with
  `%_1` the target, and, after the last round of the load, `ArtilleryOutOfAmmo` with `%_1` empty [R, retail 1.000].
  `ArtilleryMissed` came from Nikes firing at a Herc 3500 to 4600 m off [R, a rebuilt 1.004, not stock].
- **`ArtilleryOutOfRange` is sent in two cases, and only in the first does the gun move** [E, 1.004; R, a rebuilt
  1.004, not stock; not run on a stock exe]:
  - **The target is farther off than the weapon's range** (5000 m for the stock guns, `datProjectile.cs` [S]): one
    message, then the gun drives toward the target by itself. Stock `HA4.cs` prints it so: `" out of range, moving into
    position"` [S]. How far it drives: `starsiege-ai-pilots`, section 5.
  - **The target is within the range and the shell cannot reach it:** the message comes again and again, at each
    `trackFreq` check of the pilot (once a second with pilot 21), and the gun neither moves nor fires. The shell of the
    Cybrid and the Rebel guns flies at 200 m/s in an arc and falls short beyond about 4000 m on level ground on Earth.
    A `say()` for this message needs a flag, or it repeats.
  - Stock `cd1.cs` and `CE3.cs` take the target away on this message, `order(%this, clear, true);`, and then choose
    another [S].
- **`%_1` is the target the message is about.** The beta `HA4.cs` echoes it: `echo("Artillery: target ", %_1, " out of
  range, moving into position");` and, for `ArtilleryFired`, `echo("Artillery: fired at ", %_1, " shell id is ",
  %_2);` [S, beta]. For `TargetDestroyed` Gen. Raven's C&D maps name the parameters `(%destroyer, %message, %target)`
  and read the destroyed turret from the third, and `Harvest_StdLib.cs` does the same [C]. Not run: what `%_1` holds
  when the destroyed target was a player's vehicle.
- A community command list (`SS function.doc`, an annotated copy of Orogogus's): "None from turrets or drones. Turrets
  report turretOwner if such exists" [C].

## What `vehicle::onArrived(%veh, %where)` is told

- **It runs for every vehicle that reaches a guard point or path marker,** a player's too, once per arrival: stock
  `HA5.cs` tests `%who == $playerId` in it [S]. A handler meant for one AI names it.
- **A retreating AI calls it too,** after each 100 m or so, also when it chose the retreat by itself [E, 1.004; not run]
  (`starsiege-ai-pilots`, section 4, `Retreat`). So a handler that sends an AI to its next marker tests which marker
  `%where` is, and does nothing for anything else. Not known: what `%where` holds then.
- After `Guard` to a path or a group, `%where` is the point reached (a drop point of a patrolled group), sometimes the
  vehicle itself [R, 1.003r]. After `Guard` to a single nav marker (made by `newObject(..., ESNavMarker)`), `%where`
  was the marker, for a Herc and for a flyer [R, retail 1.000 server].
- After `Guard` to a single `SimMarker` made by `newObject(..., SimMarker)`, `%where` was the vehicle itself at every
  arrival of a Herc [R, 1.003r]: a handler for that order tests the vehicle (`%veh`), not `%where`. Not run: a Herc at
  a single `SimMarker` placed in the `.mis`.
- **For a flyer `%where` is the marker,** a single `SimMarker` too [E, 1.004; R, a rebuilt 1.004, not stock]. Stock
  `CA1.cs` tests it so for its two cargo ships: `if(%where == myGetObjectId("MissionGroup/Away"))` [S]
  (`myGetObjectId()` is that file's own function; write `getObjectId`).
- **When a flyer "arrives"** [E, 1.004; R, a rebuilt 1.004, not stock]: at one marker once, when it has come down to it,
  not while it is still above; with `FlyThrough` on once, as it passes; on a group of two or more markers at each one,
  round and round.
- **After `Guard` to three numbers (`order(%v, Guard, %x, %y, %z);`) `%where` is no object,** though the handler is
  called at the arrival too: for a Herc, once, with one number that `isObject()` reads `False`; for a flyer, which
  circles the point, with a run of unrelated existing objects about 0.3 s apart, from the first second, while it
  still climbs at its start [R, retail 1.000 server, the Terran Dropship]. So a handler for such an order tests the
  vehicle (`%veh`), not `%where`; for a flyer that shows no arrival either: order it to a nav marker, where it is
  called once. The reason in the code: the order carries the object number 0, which is the server's own list of
  objects, and the flyer goes through that list as if it were a group of markers [E, 1.004].
- **To act when a vehicle has come to a turret or a building,** send it to a nav marker placed beside the thing and test
  for the marker, as stock `HC3.cs` does with its repair truck: `order($repair.id, Guard,
  getTurretMarkerId($repair.currentOrder));`, then `%where == getTurretMarkerId($repair.currentOrder)` in
  `repair::vehicle::onArrived(%this, %where)` (`getTurretMarkerId()` is that file's own) [S]. Not known: what `%where`
  holds after a `Guard` order on the turret itself.
- A path is patrolled in a loop, with no end event: scripts test `%where` against the last marker's id and give a new
  order there [S, C] (`patterns.md` 14).
- What the AI does under the order (the flyer's height, the circling): `starsiege-ai-pilots`, section 4.

## When `vehicle::onDisabled(%veh)` runs

**It is the event of a flyer that stands on the ground and has lost its lift** [E, 1.004; not run]. Stock uses it for
flyers only: in `HA2.cs` the objective is to "disable an Imperial cargo ship" ("Target its thrusters"), and it is
completed here [S]:

```
function cargoShip::vehicle::onDisabled()
{
   $cargoShip.disabled = True;
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
}
```

(shortened). `CA1.cs` and `CE2.cs` destroy the disabled ship in it [S]. Dolf Kooz's multiplayer `exchange.cs` makes it
an objective: shoot the engines off two flyers on their landing pads, and lose if one is destroyed [C]. It is not called
for a Herc or a tank, however damaged, nor by a `ShutDown` order [E, 1.004; not run]. One community mission,
dun_Starscaper's `ab6.cs` (Post-Prometheus), defines it for an artillery tank, with the debug line `"DEBUG: Artillery
disabled. No function parameters, though."` [C]: that reads as if its author saw it run for a tank, so do not count on
it either way.

**No event tells a script that a flyer in the air has lost its engines.** `vehicle::onDisabled` comes once, later, when
the flyer lies at rest on the ground [E, 1.004; not run]. What a script can use is `vehicle::onAttacked`, and the
flyer's height read twice with `getPosition(%v, z)`. Whether it comes down at all: `starsiege-ai-pilots`, section 4.

**A flyer destroyed in the air stays, for the server, where it died** [E, 1.004; not run]. `getPosition()` goes on
giving that place as long as the object exists. The wreck that falls is made on each player's machine, and no script
can read it. So nothing of the server's falls on a vehicle placed below. A flyer that comes down whole does damage
where it hits.

## Structure callbacks

`structure::onAttacked(%this, %attacker)`, `onDestroyed(%this, %destroyer)`, `onScan(%scanned, %scanner, %string)`,
`onAdd`, `onDisabled`, `onEnabled`, for static shapes. **A building made of a `.dis` file (a StaticInterior) has them
too, except `onScan`;** its `onDestroyed(%this)` is given no destroyer [E, retail 1.000; `onAttacked` also 1.004; not
run]. `up::structure::onAttacked` in Maj. Stormtrooper [M.I.B.]'s `DM_Dullsville.cs` lifts whoever shoots a building of
that class; Com. Sentinal's `Interactive_Mission_Editor.cs` deletes, moves or turns the building the player shoots, the
delete 0.5 s later by `schedule()` and a flag on the player so that a burst counts once [C]. Which form runs follows the
lookup order above: a handler named for the structure's class (its "Script Class:" in the `.mis`) runs in place of the
plain `structure::` one, so a map whose generators have a class handler of their own does not reach the plain one for
them [E].

- `onAdd` runs while the `.mis` loads, before `onMissionLoad` [R, 1.003r].
- **`onScan` runs again when the structure is scanned again:** Gen. Raven's C&D maps sell by it, one purchase a scan
  (`buyitem::structure::onscan(%scanned,%scanner)` calls `buyItem(%player);`) [C]. So a reward meant to be given once
  needs a flag that the handler tests first. Stock `ha6.cs`'s `cache::structure::onScan` tests none [S]; in a rebuilt
  1.004, not the stock exe, it gave its weapons again at each scan (2, 4, 6) [R, that build only].
- **Stock hears a generator destroyed in play by its class handler,** `WAR_Martian_Standoff.cs`'s
  `redGen1::structure::onDestroyed` [S]; `OVStdLib.cs` uses `target::structure::onDestroyed` (above) [C].
- **Which form to write for one structure of the `.mis`:** the handler of its script class when it has one
  (`scripts/mis_tree.py map.mis` prints `script class NAME` beside the object). When it has none, the handler of its
  name (`bunker::structure::onScan`, the lookup order above), or the plain handler with the id compared, as stock
  `DM_City_on_the_Edge.cs` does for its three water towers (here the first, shortened) [S]:

  ```
  function structure::onDestroyed(%this, %attackerId)
  {
     if (%this == getObjectId("MissionGroup\\BlueBase\\WaterTower1"))
     {
        setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash1"), true);
     }
  }
  ```

  The plain handler it replaces, `missionStdLib.cs`'s, is empty [S].
- **Destroyed by an AI's weapon fire, a structure's `structure::onAttacked` and `structure::onDestroyed` run** and name
  the AI as attacker and destroyer [R, retail 1.000 server, 1.003r client; the plain form of both handlers, on a stock
  WAR generator] (`starsiege-ai-pilots`, section 5). Not run: a player's fire; the name and class forms there.
- `.mis` StaticShapes (`xzen_dark.dts` generators) destroyed by `damageObject()` called neither `onAttacked` nor
  `onDestroyed` [R, retail 1.000].
- **Destroyed by a `damageArea()` blast,** a structure's `onDestroyed` runs inside the call. `%destroyer` is whoever had
  attacked it before the blast, or 0 when nobody had; `onAttacked` runs only in the first case, with that same earlier
  attacker [E, 1.004; not run].
- Read in 1.004's code [E, 1.004; not run]: once someone has attacked a static shape, `structure::onAttacked` runs for
  every damage event on it, burn ticks included, with the last attacker's id. The `damageObject()` runs, with no
  attacker, fit this.
- **Inside `structure::onDestroyed` the structure that fell already counts for `isGroupDestroyed()`:** stock `CA2.cs`'s
  `CommTower::structure::onDestroyed()` completes its objective on `if(isGroupDestroyed("MissionGroup/CommTowers"))`,
  the towers' own group [S; not run].
- `isGroupDestroyed()` reads a structure destroyed by `damageObject()` True [R, retail 1.000]. Not run: a
  dot-operator variable on a destroyed structure.
  Stock WAR keeps its own count instead: each building's class handler raises a `$global` per team
  (`$yellowBuildingsDestroyed`; `patterns.md` 9) [S].
