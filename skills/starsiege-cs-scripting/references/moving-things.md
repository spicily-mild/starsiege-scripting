# Moving things: doors, lifts, rides, shots, balls, things carried

**Home of:** how a script moves an object or a vehicle: doors, slow rises, glides and lifts, vehicles thrown, lifted or
carried along, a shot that follows its target, a ball, an object a player carries. **Not here:** what
`playAnimSequence()`, `setPosition()` and `getTerrainHeight()` do (`commands.md`, section 2: their rows and
"`playAnimSequence` and moving shapes"); teleports by a trigger and what a trigger notices (`patterns.md`, section 2);
making a shape by script and clearing it away (`patterns.md`, section 10); flyers under orders (the skill
`starsiege-ai-pilots`).

Evidence tags as in SKILL.md. Everything here was read in the scripts; no run has shown it in play unless a line says
[R]. Code marked "a proposal" was written for this guide after the scripts named beside it and has not been run.

Contents: 1 Two ways to move a thing · 2 Doors · 3 A slow rise, a glide, a lift · 4 Vehicles thrown, lifted or carried ·
5 A shot that follows its target · 6 A ball · 7 An object a player carries · 8 A ship that carries players.

## 1. Two ways to move a thing

- **An animation inside the model** (`playAnimSequence()`): smooth, but only for a shape that has one, such as the
  stock doors.
- **`setPosition()` in steps:** a function moves the thing a little and schedules itself again. It works for every
  object and vehicle, and it looks like steps, not a glide [E, 1.004; not run].

**The rules for every function that moves in steps** (sections 3 to 7):

1. **Steps of 0.1 to 0.2 s.** Shorter ones gain nothing on a dedicated server (SKILL.md, section 6).
2. **It must have an end that always comes:** a count of steps passed on in the text. "Until the end trigger is
   reached" alone never ends for a vehicle that leaves sideways.
3. **Hand ids and numbers on in the text,** `schedule("f(" @ %id @ ", " @ %steps @ ");", 0.1);`, not in one `$global`
   that the next user overwrites.
4. **Test the thing first:** `isObject(%id)`, and `isGroupDestroyed(%vehicle)` for a vehicle that is now a wreck. If the
   id may be 0, test that too: `isObject(0)` is `True` [R, 1.003r and 1.000].
5. **Pass the heading at every step** for an object that is not turned to 0, as the scripts do:
   `setPosition(%id, %x, %y, %z, 90);` [C]. A player's vehicle keeps its own [R] (`commands.md`, `setPosition`).
6. **Set the start values back in `onMissionStart()`:** a `$global` keeps its value into the next map.

## 2. Doors

### A door that opens for whoever drives up [S]

**The door's trigger counts the vehicles inside it:** the first one opens the door, the last one out closes it. Place a
trigger round the door in the mission editor and give it a script class, here `door1` (its size and the boxes to tick:
`patterns.md`, section 2). Stock `DM_Impact.cs`:

```
function door1::trigger::onEnter(%this, %vehicleId){
	if($hercsAtDoor1 == 0){
		playAnimSequence(getObjectId("MissionGroup\\Stuff\\Door1"), 0, true);
	}
	$hercsAtDoor1 = $hercsAtDoor1 + 1;
}
function door1::trigger::onLeave(%this, %vehicleId){
	$hercsAtDoor1 = $hercsAtDoor1 - 1;
	if($hercsAtDoor1 == 0){
		playAnimSequence(getObjectId("MissionGroup\\Stuff\\Door1"), 0, false);
	}
}
```

- Set the count to 0 in `onMissionStart()`, as `DM_Impact.cs` does.
- **Each door needs a count of its own.** With one count for all, a vehicle at one door keeps every other door shut:
  `IHI_Prison.cs` (`*IHI*FATHER*Plague Dog`) shares one between six doors [C].
- **A locked door still counts.** If `onEnter` returns early, add 1 before the `return`, or the `onLeave` that follows
  takes the count below 0 (dun_Starscaper's `dropship.cs`) [C].
- **One trigger may move several shapes:** Raxon's `DM_Diry_Dirty.cs` plays three doors from each [C].
- **A door with no animation** is moved with `setPosition()` in the same two places: Temujin's `WAR_The_Stand.cs` puts
  it 160 m lower and back [C].
- **A vehicle destroyed inside:** not known whether `onLeave` runs for it; if not, the door stays open. Mark the vehicle
  and take 1 off only while the mark is set. Velax's `S&S Black Ice.cs` marks it and tests the mark in
  `vehicle::onDestroyed()` [C]; the same test in `onLeave`, so that it is counted once either way, is a proposal:

```
// a proposal. In door1::trigger::onEnter() add:       %vehicleId.atDoor1 = true;
// door1::trigger::onLeave() then holds one line only: my_leaveDoor1(%vehicleId);
// in your copy of vehicle::onDestroyed() add:        my_leaveDoor1(%destroyed);
function my_leaveDoor1(%vehicle)
{
   if (%vehicle.atDoor1 != true)
      return;
   %vehicle.atDoor1 = false;
   $hercsAtDoor1 = $hercsAtDoor1 - 1;
   if ($hercsAtDoor1 == 0)
      playAnimSequence(getObjectId("MissionGroup\\Stuff\\Door1"), 0, false);
}
```

(`vehicle::onDestroyed()` is a callback the libraries already define: SKILL.md, section 2.2, says how to add to it.)

### A door that opens when it is shot [C]

Give the switch, or the door itself, a script class in the mission editor (here `sesame`) and move the door in that
class's handler. Maj. Stormtrooper [M.I.B.], `DM_SS_Castle.cs`: the door goes 1000 m down for 5 s, then back.

```
function sesame::structure::onAttacked(%attacked, %attacker)
{
   setPosition($cprmdoor, $okx, $oky, $okz, -90, 90);
   schedule("setPosition($cprmdoor, $okx, $oky, $okooz, -90, 90);", 5);
}
```

His set-up reads the door's id and place once: `$cprmdoor` from `getObjectId()`, `$okx`, `$oky` and `$okooz` from
`getPosition()`, and `$okz` is `$okooz` less 1000. The last two values are its heading and tilt (`commands.md`,
`setPosition`). Each further shot orders one more closing. Dynamix's December 1998 `DM_Galilean_Legacy.cs` has an
earlier form of it [S, beta].

**Inside a building made of a `.dis` file (a StaticInterior) let the switch be shot, not scanned.** Two authors write
that what stands inside one cannot be targeted or scanned: dun_Starscaper in `dropship.cs` ("it is not possible to
target anything located inside") and the readme of the Multi-Team Campaign, on pylons "inside a ZED shape, making them
unscannable" [C; not run]. `dropship.cs` starts its ship so, with `launchTrigger::structure::onAttacked()`.

## 3. A slow rise, a glide, a lift

**A rise** (or a sinking) adds a little to the height until it is reached. `TDM_City_on_Edge.cs` (no author named) lets
a bridge come out of the ground, 0.5 m every 0.2 s [C]:

```
function br()
{
   setPosition($br,0,320,$brz);
   $brz = ($brz + 0.5);
   if($brz < 133)
   {
      schedule("br();",0.2);
   }
}
```

**A glide to a place** (Com. Sentinal's `SS_Chess.cs`, `move()` and `slide()`, 3 m every 0.1 s) [C]: the distance
divided by the step length gives the number of steps; the x and y still to go, divided by that number, give one step;
the height is `getTerrainHeight()` at each place. The number left travels on in the text, and the last step sets the
piece exactly on its target.

**A lift must move the vehicle too.** The scripts that have one raise the platform and the vehicle together, step by
step: Slade's `Alien Maze.cs` (0.1 m every 0.05 s), Gen. Deathrow's `DM_NY.cs` (every 0.5 s the platform 3 m and the
vehicle 4 m, started by a shot at a pillar), Temujin's `OCC_Alpha_Construct.cs` (a whole base, 50 m in 1 s) [C]. The
form below is a proposal after them; the trigger stands on the platform and has the class `myLift`:

```
function myLift::trigger::onEnter(%this, %vehicle)
{
   if ($myLiftBusy == true)             // it is under way: do not start it twice
      return;
   $myLiftBusy = true;                  // set it to false in onMissionStart() too
   %lift = getObjectId("MissionGroup\\Stuff\\Lift");
   my_liftStep(%lift, %vehicle, 90, 0.5);                       // up 45 m in 9 s
   schedule("my_liftStep(" @ %lift @ ", 0, 90, -0.5);", 30);    // 0: it goes down with nobody
   schedule("$myLiftBusy = false;", 40);
}

function my_liftStep(%lift, %vehicle, %steps, %up)
{
   if (%steps <= 0 || !isObject(%lift))
      return;
   %z = getPosition(%lift, z) + %up;
   setPosition(%lift, getPosition(%lift, x), getPosition(%lift, y), %z, getPosition(%lift, d));
   if (%vehicle != 0 && isObject(%vehicle))
      setPosition(%vehicle, getPosition(%vehicle, x), getPosition(%vehicle, y), getPosition(%vehicle, z) + %up);
   schedule("my_liftStep(" @ %lift @ ", " @ %vehicle @ ", " @ (%steps - 1) @ ", " @ %up @ ");", 0.1);
}
```

- **Guard a lift against its own trigger.** `onContact` repeats while the vehicle stands there, and each call would
  start the lift anew, several at once. Slade moves the trigger away 1 s later and brings it back after 55 s [C].
- **Take a StaticInterior (a `.dis`) for the platform,** as Temujin does: a vehicle stands on one, but sank into the two
  StaticShape buildings tried [R, an improved build, not stock] (`commands.md`, `setPosition`, "On a building").

## 4. Vehicles thrown, lifted or carried [C]

**A trigger that throws or carries a vehicle moves it with `setPosition()` every 0.1 s.**

- **A jump pad** (Temujin's `DM_Psychotic_Night.cs`, `leap()` and `addZ()`): `onEnter` notes the vehicle's x and y;
  0.2 s later `leap()` reads them again, and the difference gives the direction and the speed. Twenty `schedule()`
  calls, 0.1 s apart, move it on by three times that difference and raise it, fast at first and slower towards the top:
  0.098, 0.19, 0.278 ... 1 of the full height. Then it falls by itself. Every step keeps it above the ground:
  `if(%z < (getTerrainHeight(%x, %y) + 10)) %z = getTerrainHeight(%x, %y) + 10;`.
- **A throw to a platform** (his `DM_Plutonium.cs`, `LiftToPad()`): ten such steps in 1 s, straight up, the last two
  over to a place on the platform.
- **A lift with no shape:** the trigger at the foot starts a function that puts the vehicle 5 m higher every 0.1 s, the
  trigger at the top ends it (`Club Virus.cs`, map by `*~Milliardo~*`, trigger by 1Cav BlackRainbow).
- **A belt:** the same function, moving the vehicle 5 m along (Raxon's `DM_High_Motions.cs`).
- **A flight across the map:** 10 m on and 3 m up every 0.15 s, after 1000 m 3 m down, until it is less than 30 m above
  the ground (`TDM_City_on_Edge.cs`, no author named).
- **A ride with no timer:** the trigger's own `onContact` moves the trigger, the shape and the vehicle one step
  together, so the vehicle is still inside at the next contact (`IHI_CARGO.cs`, no author named: a truck drives while
  the vehicle on it is shut down). Its place is one `$global`: one rider at a time.
- **A flight started by a key:** Com. Sentinal's `BoostStdLib.cs` moves the player's own vehicle by such a loop.

The belt and the lift with no shape end only by a mark that the far trigger sets. A vehicle that leaves sideways never
gets it, so count the steps as well (a proposal after Raxon's):

```
function myBelt::trigger::onEnter(%this, %vehicle)
{
   %vehicle.beltStop = false;
   my_beltStep(%vehicle, 60);           // at most 60 steps of 5 m
}
function myBeltEnd::trigger::onEnter(%this, %vehicle)
{
   %vehicle.beltStop = true;
}
function my_beltStep(%vehicle, %steps)
{
   if (%steps <= 0 || !isObject(%vehicle))
      return;
   if (isGroupDestroyed(%vehicle) || %vehicle.beltStop == true)
      return;
   setPosition(%vehicle, getPosition(%vehicle, x), getPosition(%vehicle, y) + 5, getPosition(%vehicle, z));
   schedule("my_beltStep(" @ %vehicle @ ", " @ (%steps - 1) @ ");", 0.1);
}
```

## 5. A shot that follows its target [C]

**Move a StaticShape one step nearer to the target every 0.1 s; within 10 m delete it and call `damageArea()`.** This is
Com. Sentinal [M.I.B.]'s `homing()` (`ES2_Plasma_Cannons.cs`; also in [GoP] Payton's `Payton's_Plasma_City.cs`). His
step is 7 m, the speed (70 m a second) divided by ten. In his `SS_Sorcery.cs` a ghost follows its victim likewise.
Shortened, with the test of the target written anew (a proposal); he fires from `vehicle::onScan(%scanned, %scanner)`,
here `my_fire(%scanner, %scanned);`:

```
function my_fire(%from, %target)        // two vehicle IDs
{
   %shot = newObject("shot", StaticShape, "pr_empT.dts");
   addToSet("MissionGroup\\shots", %shot);     // an empty group made in the mission editor
   setPosition(%shot, getPosition(%from, x), getPosition(%from, y), getPosition(%from, z) + 5);
   schedule("my_homing(" @ %shot @ ", " @ %target @ ", 100);", 0.1);
}

function my_homing(%shot, %target, %steps)
{
   if (!isObject(%shot))
      return;
   if (%steps <= 0 || !isObject(%target) || isGroupDestroyed(%target))
   {
      deleteObject(%shot);
      return;
   }
   %distance = getDistance(%shot, %target);
   if (%distance <= 10)
   {
      deleteObject(%shot);
      damageArea(%target, 0, 0, 0, 50, 1200);
      return;
   }
   %n = %distance / 7;                  // steps still to go
   %x1 = getPosition(%shot, x);
   %y1 = getPosition(%shot, y);
   %x = %x1 + (getPosition(%target, x) - %x1) / %n;
   %y = %y1 + (getPosition(%target, y) - %y1) / %n;
   setPosition(%shot, %x, %y, getTerrainHeight(%x, %y) + 5);
   schedule("my_homing(" @ %shot @ ", " @ %target @ ", " @ (%steps - 1) @ ");", 0.1);
}
```

- **Three ends:** the step count (his 100 steps are a range of 700 m), the target destroyed, the mission's end. He keeps
  all shots in one group and in `onMissionEnd()` calls `flushConsoleScheduler();` and deletes the group.
- **For a flyer** work out z as x and y, from the target's height. The shot goes through hills and buildings.
- `damageArea()` names no attacker, so he keeps the shooter in a variable of the victim for the message and the points
  (`handlers.md`, "Who `%destroyer` is"; it names a slip in his script not to copy).
- **A missile that arrives after a fixed time and can be shot down** (Slade's `Missle Strike.cs`, `Bomb1a()`): every
  0.2 s the shape is set at the player's place plus an offset, 1500 m in x and in y at first and 5 m less each time. At
  200 m the script kills the shape with a negative `healObject()`, and `structure::onDestroyed()` does the
  `damageArea()`; shot down earlier, it explodes where it is through the same lines. In a copy, test if the player still
  has a vehicle, and end the loop when the shape is destroyed.

## 6. A ball: an object pushed by shots [C]

**In the ball's `structure::onAttacked(%target, %attacker)` work out the direction away from the shooter, then let a
function that schedules itself move the ball a small step at a time.** Orogogus and Kore's `Starsiege_Hockey.cs`:

- The direction is the ball's x less the shooter's x, divided by `getDistance()`, and the same for y: a step of
  about 1 m. It is kept on the ball (`%target.vectorX`, `%target.vectorY`), as is the count of steps left.
- **A new shot ends the old run:** each one raises `%target.shotNumber` and hands the number on in the text; the moving
  function returns when the number has changed.
- At the edge of the field the direction is turned round (`%target.vectorX * -1`).
- Orogogus's `Lumberjack.cs` pushes a flag and its trigger in this way.

**A ball that rolls out:** `DF_soccer-r.cs` (by its prefix Dangerfreak's) keeps place and speed in four `$globals` and
takes 0.5 percent off the speed at each step. Driving into the ball pushes it too: a trigger moves with it, and
`KICK::trigger::onContact` pushes half as hard as a shot, at every contact.

**A ball that flies and bounces:** Com. Sentinal's `SS_HyperBall.cs`, `goBall()`, hands the new x, y and z on in the
scheduled text every 0.1 s. At a side wall it first puts the place back inside (`while(%x <= $wallX1)`), then turns that
axis's step round. Each bounce takes 1 off the speed.

**Keep the place yourself, in the text or in `$globals`:** `getPosition()` right after `setPosition()` still gives the
old place (`servers-and-lifecycle.md`, section 5). Turn a direction round only while the ball is going outward, or it can
hang in the wall.

Take a large object: Orogogus's first puck, a drone, "was too hard to hit". Their steps are 0.01 and 0.03 s; 0.1 s and a
longer step is a proposal (section 1).

## 7. An object a player carries [C]

**Scan it to take it, scan it again to put it down.** The idea is mike the goad's (`Move it.cs`); Slade (`Boot Camp.cs`,
a flag; with Filthy Clyde `SaltRiverCanyon.cs`, a crate) and ][)ull (`Harv_Desert_of_Ice-1.5.cs`) took it over. The
scan keeps the scanner's vehicle ID in a `$global`; a function sets the object beside that vehicle every 0.1 or 0.2 s;
when the `$global` is empty it puts the object on the ground and stops. The form below is after `Move it.cs`, with
`isObject()` as the test (so a proposal); the object has the class `myCrate`:

```
function myCrate::structure::onScan(%this, %scanner)
{
   if ($myCarrier != "")
   {
      $myCarrier = "";                  // the next step puts it down
      return;
   }
   $myCarrier = %scanner;
   my_towStep(%this);
}

function my_towStep(%crate)
{
   %d = getPosition(%crate, d);         // its heading, passed on at every step
   if ($myCarrier == "" || !isObject($myCarrier))
   {
      $myCarrier = "";
      %x = getPosition(%crate, x);
      %y = getPosition(%crate, y);
      setPosition(%crate, %x, %y, getTerrainHeight(%x, %y), %d);
      return;
   }
   %x = getPosition($myCarrier, x) + 50;
   setPosition(%crate, %x, getPosition($myCarrier, y), getPosition($myCarrier, z) + 5, %d);
   schedule("my_towStep(" @ %crate @ ");", 0.2);
}
```

- **Empty the `$global` at every end, not only at the second scan.** A wreck keeps its place, so the object would hang
  beside it. In `vehicle::onDestroyed()`: `if (%destroyed == $myCarrier) $myCarrier = "";`. In
  `player::onRemove(%player)`: `if (playerManager::playerNumToVehicleId(%player) == $myCarrier) $myCarrier = "";`
  (`TDM_City_on_Edge.cs` has both). Both are callbacks a library already defines: add the line to a copy
  (SKILL.md, section 2.2). Empty it in `onMissionStart()` as well.
- **Do not copy the test `if(%x == %z)` ("he died or left").** It works only because `getPosition()` gives the same
  word, `true`, for every axis of an id that names nothing.
- **Anyone's scan puts it down,** in all these scripts. One `$global` means one carrier at a time.
- **A pad or a small base can be carried,** but its shape, generator and trigger are separate objects, each with its own
  `setPosition()`. A `.mis` trigger so moved catches at its new place [R, 1.004 and 1.000]. `Move it.cs` moves the
  team's drop point too when the base is put down.
- **As a flag** (`Boot Camp.cs`, 10 m above the carrier): `setVehicleSpecialIdentity(%scanner, true, Red);` makes the
  carrier glow. Switch it off with his vehicle ID before you empty the `$global`: `Boot Camp.cs` does it after, on an
  empty id.
- **For several objects write one function with an argument, not a numbered copy for each.** `Boris&Natasha.cs` (Slade
  and Filthy Clyde) has `mt1()` to `mt8()`, and its `mt4()` still reads `$tm1`: object 4 follows the carrier of
  object 1.

## 8. A ship that carries players [C]

**The inside of the ship is a room of its own, high above the map, and the hatch is a teleport.** In dun_Starscaper's
`dropship.cs` an AI dropship flies between two bases while its passengers stand in that room:

- **The hatch's trigger moves the vehicle by the distance between the two doors,** so that the player keeps his
  place in the doorway: for x, `getPosition(%vehicle,x) - getPosition(<old door>,x) + getPosition(<new door>,x)`, and
  the same for y and z. After the landing the room's exit trigger does the same to that base's door.
- A `$global` (`"air"`, `"alpha"`, `"bravo"`) says where the ship is and so which hatches open.
- **All these rooms must face the same way,** the author writes, since the vehicle is moved and not turned.
- `setVehicleRadarVisible(%vehicle, false);` hides a passenger from radar when he boards, `true` ends it when he leaves.
- **If you copy it, mend its `thedropship::vehicle::onDestroyed()`:** the lines under
  `if (getPosition(%vehicle,z)>2000)` have no braces, so only the first belongs to the `if`, and the crash moves every
  player on the map to where the ship fell.
