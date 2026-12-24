# Building and spawning vehicles: `Loadout::` and `Spawn::`

**This file is the home of** the fifteen commands with which a script on Starsiege Improved chooses the parts of a
vehicle and puts it into the world. **Not here:** what a vehicle a script made needs afterwards (the `.cs` skill, section
8), component and weapon numbers (the data skill), new kinds of vehicles (`new-content.md`, section 1), the test for both
games (`SKILL.md`, section 2).

Contents: 1 The idea · 2 A guard with chosen parts · 3 The fields · 4 The commands · 5 Vehicle files · 6 Change a vehicle
in play · 7 One line with default parts · 8 A chassis of your own · 9 Not known

## 1. The idea

On stock, `newObject()` gives a vehicle its default parts, and only a saved file gives it others. Here a script fills in
an **order form** first, a named record. Then it makes a vehicle from it.

1. `Loadout::new` or `Loadout::load` starts the record.
2. `Loadout::set` changes a field.
3. `Loadout::check` tests it.
4. `Loadout::spawn` makes the vehicle, as often as you call it.

**Only the server needs Improved.** The commands are always there; no setting switches them on.

**How sure:** `Loadout::load`, `set` and `spawn` were played: a city map made its AI teams with them, and a person watched
from a joined client. The rest was seen in test runs, on a server without a window and in a hosted game, except where it
says "built". No stock client has been joined to such a server in a test; by the code it sees ordinary vehicles.

## 2. A guard with chosen parts

A function for both games. On stock the guard has the default parts:

```
if ($my_hasLoadout == "")
   $my_hasLoadout = isFunction("Loadout::new");

// a red Basilisk (5) at x, y; gives the vehicle ID, or 0
function my_makeGuard(%name, %x, %y)
{
   %z = getTerrainHeight(%x, %y) + 5;
   if ($my_hasLoadout)
   {
      if (!Loadout::new("my_guard", 5))             // starts with the default parts
         return 0;
      Loadout::set("my_guard", "engine", 101);
      Loadout::set("my_guard", "weapon3", 102);
      Loadout::set("my_guard", "weapon4", 0);       // 0: the mount stays empty
      Loadout::set("my_guard", "group1", "12");     // the first weapon is in weapon groups 1 and 2
      Loadout::set("my_guard", "team", 3);          // red
      Loadout::set("my_guard", "pilot", 28);        // a Pilot block of the map's own
      if (!Loadout::check("my_guard"))              // prints one line for each fault
         return 0;
      %v = Loadout::spawn("my_guard", %name, %x, %y, %z, 90);
      if (!%v)
         return 0;
   }
   else
   {
      %v = newObject(%name, Herc, 5);
      if (!%v)
         return 0;
      setTeam(%v, *IDSTR_TEAM_RED);
      setPilotId(%v, 28);
      setPosition(%v, %x, %y, %z, 90);
   }
   addToSet("MissionGroup", %v);                    // so that it goes with the mission
   schedule("order(" @ %v @ ", Guard, " @ %x @ ", " @ %y @ ", " @ %z @ ");", 1);
   return %v;
}
```

It is a proposal, not run as a whole. It needs a `Pilot` block with the id 28.

- **Test every answer.** `Loadout::new` gives `True`, `Loadout::spawn` the vehicle ID or 0.
- **A refused part does not show in `Loadout::check`.** `Loadout::set` keeps the old part, and that one fits. If you want no
  vehicle without the part, test the line itself: `if (!Loadout::set("my_guard", "weapon3", 102)) return 0;`
- **The team number is not the team's bit.** Red is 3 here, and 4 in some other commands.
- **`vehicle::onAdd` runs inside the spawn.** Name, class, place, team and pilot are set before it, so it can use them.
  No `setTeam()`, `setPilotId()` or `setPosition()` is needed afterwards.
- After that it is an ordinary vehicle: orders, dot-operator variables, `cloneVehicle()` and `reDrop()` work on it (run).

## 3. The fields

`Loadout::get("my_guard", "fields")` gives the names of all fields this chassis has. Print it with `echo()` first.

| Field | Value |
|---|---|
| `engine`, `shield`, ... | a component number, for a place that takes one kind |
| `internal1`, `internal2`, ... | a component number, for a place that takes several kinds |
| `weapon1`, `weapon2`, ... | a weapon number; `0` leaves the mount empty |
| `group1`, `group2`, ... | the weapon groups of that weapon: `"12"` is groups 1 and 2 |
| `team` | 0 neutral, 1 yellow, 2 blue, 3 red, 4 purple |
| `pilot` | the id of a `Pilot` block |
| `class` | the script class |
| `skin` | the name of a skin, 31 characters at most |
| `powerOn` | `1`: started up |
| `massCheck` | `0` allows a vehicle that is too heavy |
| `mass`, `maxMass` | to read only: the weight, and the most it may weigh |

- **`Loadout::set` refuses a part that does not fit.** It prints one line with the reason, and the old value stays:

  ```text
  Loadout::set: t.engine = 301: a shield does not fit (this slot takes: engine)
  ```

- `Loadout::get("my_guard", "slotInfointernal2")` prints the size and the kinds of one place.
- A part of another tech base is allowed, with a warning.
- **A skin that does not exist still answers `True`.** The vehicle then keeps the look it had.
- **`class`** gives handlers of your own. With `gateGuard` the game calls `gateGuard::vehicle::onDestroyed`. It looks for
  the object's name first, then the class, then plain `vehicle::onDestroyed`.
- `team`, `pilot`, `powerOn` and `massCheck` were played, the others run.

## 4. The commands

| Form | Gives |
|---|---|
| `Loadout::new(name, chassis)` | `True`; a record with the default parts |
| `Loadout::load(name, file)` | `True` or `False`; a record from a vehicle file |
| `Loadout::fromVehicle(name, vehicle)` | `True` or `False`; a record copied from a vehicle in play |
| `Loadout::set(name, field, value)` | `True` when the value was accepted |
| `Loadout::get(name, field)` | the value |
| `Loadout::check(name)` | `True`, or one console line for each fault |
| `Loadout::spawn(name, objectName, x, y, z [, rotation])` | the vehicle ID, or `0` |
| `Loadout::save(name, file)` | `True` or `False`; writes a vehicle file |
| `Loadout::replace(name, vehicle)` | the new vehicle's ID, or `0`; a new vehicle in place of an AI one |
| `Loadout::delete(name)` | `True` or `False`; frees the record |

- The rotation is in degrees.
- **Nearly every `False` or `0` comes with a console line that names the reason.** Two cases are silent: `delete` of a
  record that does not exist, and `fromVehicle` when all 64 records are in use (built).
- There is room for 64 records. The same name can be used again for the next vehicle.
- **A record outlives a map change** (run). It ends with `Loadout::delete`, with a `Loadout::new` of the same name, or
  when the program ends. So delete what you no longer need.
- **`check` tests everything, `spawn` less:** the weight, and the parts you set. Default parts you did not touch are not
  tested at the spawn, so that a stock vehicle which breaks a rule still appears.

## 5. Vehicle files

`Loadout::load` reads a saved vehicle (`.veh`). It refuses a damaged file with one line; stock's `loadObject()` trusts
every number in it.

```
// a Blue vehicle from a file, for a script that runs on Improved only
function my_fromFile(%file, %name, %x, %y)
{
   if (!Loadout::load("my_pick", %file))
      return 0;
   Loadout::set("my_pick", "team", 2);
   Loadout::set("my_pick", "pilot", 28);
   Loadout::set("my_pick", "powerOn", 1);
   Loadout::set("my_pick", "massCheck", 0);         // players' files are often a little too heavy
   %v = Loadout::spawn("my_pick", %name, %x, %y, getTerrainHeight(%x, %y) + 10);
   if (%v)
      addToSet("MissionGroup", %v);
   return %v;
}
```

- The path counts from the game folder, for example `"vehicles\\guard1.veh"`.
- `Loadout::load` looks on the disk first, then in the open volumes. There the file has to be stored without compression
  (built).
- **`True` does not mean that every part fits.** `load` names the parts that do not, and `Loadout::spawn` refuses the
  record until they are mended (built). So ask `Loadout::check` after it.
- `Loadout::save` writes a file that `loadObject()` and the vehicle lab read. The file holds no place: `loadObject()`
  puts such a vehicle at 0,0,0. A chassis number above 255 is refused.

## 6. Change a vehicle in play

**An AI vehicle gets other parts by being replaced.** The players' games learn the parts only when a vehicle first
appears, so a new one has to come. `Loadout::replace` puts it where the old one stands and deletes the old one (run):

```
function my_rearm(%v)
{
   Loadout::fromVehicle("my_rearm", %v);
   if (Loadout::set("my_rearm", "weapon3", 102))
      Loadout::replace("my_rearm", %v);             // do not use %v after this: it is a new vehicle
}
```

- **It is a new vehicle.** Do in `vehicle::onAdd` what the new one needs, such as an order.
- **`replace` answers the new vehicle's ID,** and the old vehicle is gone. `0` means refused, and the old one stays
  (run).
- **A player's vehicle is refused.** Nothing changes the parts of a player's vehicle in play.

| Form | Does | Sure |
|---|---|---|
| `Spawn::setSkin(vehicle, skin)` | another skin | built: how it looks was not checked |
| `Spawn::setClass(vehicle, class)` | another script class; answers `True` or `False` | run; its handler was never seen to run |

**A skin has to be a picture file.** With another kind of file stock 1.004 does not draw the vehicle at all. Improved
shows the stock skin instead, build 52 on (built). A stock player still does not see such a vehicle.

## 7. One line with default parts

```
function my_quick(%x, %y)
{
   %v = Spawn::vehicle(5, "Guard2", %x, %y, getTerrainHeight(%x, %y) + 5, 90, 3, "gateGuard", 28);
   if (%v)
      addToSet("MissionGroup", %v);
   return %v;
}
```

- The values are: chassis, object name, x, y, z, rotation, team, class, pilot. **The first five are needed.** The
  others may be left out from the end, or given as `""` to skip one. Without a team the vehicle is Yellow.
- **The team is a number from 0 to 4 or a starred tag,** `*IDSTR_TEAM_RED`. The word `red` is refused and gives `0`.
- `Spawn::object(objectName, className, x, y, z, rotation, team, ...)` is `newObject()` with a place and a team.

Both were run.

## 8. A chassis of your own

**A chassis has to be in data scripts that every player has, loaded before the mission.** One that a script defines
during the mission is unknown to the players' games and can hang them. So `Loadout::` and `Spawn::` refuse it (built).

- `Spawn::isSharedChassis(chassis)` gives 1 when the server knew the chassis at the start of the mission. It does not see
  that a player has other data scripts than the server.
- `$SSX::spawnRuntimeChassis = true;` lifts the refusal. Leave it alone on a server with players.
- For vehicles that stock players need not have: `new-content.md`, section 1.

## 9. Not known

- Whether `allowVehicle()` limits a spawn.
- Whether the commands work in single player.
