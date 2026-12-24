# Maps for Improved: pads, open ground for the AI, the mission editor

**This file is the home of** what a map maker can do for the AI of Starsiege Improved, what a player sees differently on a
map, and what changed in the mission editor. **Not here:** when an AI goes to a pad (`ai.md`, section 2), the AI's rule
file (`ai-files.md`), triggers as such (the `.cs` skill, `patterns.md`, section 2), extra vehicles (`new-content.md`).

Contents: 1 A pad that AI use · 2 `AIAccess`: open ground inside a building · 3 What AI take for an obstacle · 4 What a
player sees · 5 The mission editor · 6 Not known

**One map serves both games.** Everything here is harmless on a stock server.

## 1. A pad that AI use

A pad is two things: a platform you see, and an invisible trigger over it whose script heals.

**AI find a pad by its trigger's object name or Script Class** (run, build 35 on):

| Ends in | Gives |
|---|---|
| `Heal` | repair |
| `Ammo` | ammunition |
| `Zen`, `ZenAll` | both |

- **A name that begins with a colour belongs to a team.** `BlueHeal` is not used by those at war with blue. A name without
  a colour, such as `CampHeal`, is open to everybody.
- AI know pads up to 1,500 m away.
- **The name is a promise.** AI drive to a `FakeHeal` that heals nobody, wait 10 seconds and leave.

**A pad class of your own** needs two functions, in a multiplayer map that loads `multiplayerStdLib.cs`. They do what the
stock `YellowHeal` does. The checker passed them, no run is on record:

```
function CampHeal::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_HEALPAD, true, true);
}

function CampHeal::trigger::onContact(%this, %object)
{
   Zen::work(%this, %object, 200, 0, 0, true);
}
```

The numbers of `Zen::work` are: how much to heal, how much ammunition, the seconds until the pad is ready again, and
whether the vehicle must be shut down. AI shut themselves down there, as every stock pad wants it.

**Build it so that AI get onto it:**

- The centre of the trigger lies over the platform, and the platform is at most 4 m tall. Then the platform is open ground
  on the AI's map (played; AI still tended to walk round pads).
- Keep the whole box free of walls, the middle above all.
- **The box you see in the editor is the area that works,** plus the size of the vehicle, on both games. With "Is Sphere"
  ticked the ball is twice as wide as the box, but a vehicle outside the box is never asked.
- A pad with a reset time of 0 serves everybody inside at once. One with a reset time serves one vehicle.
- A larger trigger serves more vehicles.

## 2. `AIAccess`: open ground inside a building

On the AI's map a building is a closed box. A trigger named `AIAccess` opens a hall, a deck or a passage in it.

**How sure:** the game reads these triggers on every map, but no map that has one has been run (built, build 42 on). If you
make one, look at the log lines below first.

1. In the mission editor choose Mission Logic, Trigger, and place it over the hall, deck or passage.
2. Open its properties with F2 and set the size, for example `60 20 10` along a bridge of 60 m.
3. **Untick "Is Sphere".** It is ticked at first, and would open a circle.
4. Under Script Class type `AIAccess`. A name that begins with it works too: `AIAccess_bridge1`.
5. Untick the collisions with players, vehicles and projectiles. Then no `trigger::onEnter` of your map runs for it.
6. Turn it with the building, and save. No script is needed.

The server's log then says, with your numbers:

```text
AIMAPDECK: pad triggers 6, pad objects drivable (not stamped) 6 | AIAccess areas 1, fine cells cleared 75 | ...
AIMAPDECK: access 8351 (hall, class AIAccess) centre 120 -340 | box 60 x 20 m
```

`fine cells cleared 0` means that it opened nothing.

- **Make it 16 m wide or more.**
- **Keep walls and pillars out of it.** Everything inside counts as open, and the AI believes you.
- **Do not open a deck that has no ramp.** The AI cannot tell that it drives under it.
- Steep ground stays closed.

## 3. What AI take for an obstacle

- Something lower than 1.5 m is no obstacle.
- **The map has one floor.** A bridge with a road beneath it cannot be both. A building with 20 m of air under it is left
  out.
- A building more than 1,000 m wide is not on the map.
- `localNavIgnoreObject(%object);` takes an object out, as on stock.

**Goals for your orders:**

- Do not put a nav marker or a drop point inside a building's outline, not even in an open courtyard: it is closed ground.
- Leave about 24 m between two buildings, for the largest vehicles.
- An AI that flees looks for hills 150 to 400 m behind it. A flat city offers it none.

**Look at the AI's map.** Type `AIMAP();` in the server's console (run). It writes two files into the game folder:

- `aimap_L1.pgm`, a picture of the closed squares with north at the top;
- `aimap.txt`, a list of the objects and vehicles the AI knows.

It is the first thing to look at when AI act strangely at one place.

## 4. What a player sees

A player with Improved sees your map differently. The map file is the same, and stock players see it as before.

| On Improved | For the map maker | Sure |
|---|---|---|
| the view reaches one and a half times as far | set the numbers for stock players | run |
| a wide screen shows more at the sides | turn the view at the drop points and in filmed scenes, and look | played |
| near ground is drawn at its true height | nothing | played |
| distant buildings no longer sink into the ground | do not raise a building to hide it | played |
| snow and rain stop at the ground and under roofs of interiors | nothing | run |

- **Haze starts nearer than the number says, on both games:** at haze x haze / view. With a view of 2,000 and a haze of
  1,000 it starts at 500. For a start at F and a view of V write the square root of F x V as the haze distance.
- **Place buildings by `getTerrainHeight(x, y)`,** not by a distant picture.
- **Leave a terrain object in every map,** and send along every texture your buildings and shapes name. Stock OpenGL
  crashes where either is missing; Improved is meant to go on (built).
- **Write the length of an animation as a number above 0.** A map shape with a duration of 0 can end a stock server at the
  load. It should no longer end Improved (built).
- **Write a `MissionBriefInfo` block with a `planet`** in every campaign map. Some screens still use it without a test.

**Terrain files:** a map on a stock ground needs no download. If you change a ground file, give it a new name.

## 5. The mission editor

All "built": nobody has worked with it in the running editor. So keep copies of your files.

| Changed | How |
|---|---|
| undo and redo | up to 32 steps: `ME::Undo();` and `ME::Redo();`; `$ME::UndoSteps = 0;` gives stock's single undo |
| saving | the state before stays as `NAME.mis.bak` and `NAME.dtf.bak`, one generation |
| terrain | changes by undo, relighting, `LS::ApplyTextures` and `LS::ApplyLandScape` are saved too |
| Apply | no longer crashes on a building, and writes the right fields of a player's vehicle; see the warning below |
| size of a shape, build 55 on | a field Scale for a StaticShape |
| extra vehicles | a group "Vehicles, Extra" |

**Save before you press Apply on a shape, a light or a nav marker.** Up to build 54 that ended the game, a fault stock
does not have. It is mended for build 55; only shapes were tried since (run).

**A shape in another size** (run, build 55 on), with the field Scale or by script with `setShapeScale()`
(`new-commands.md`, section 6):

- It works for a StaticShape only, from 0.05 to 200 times its size. Turrets, vehicles and buildings with rooms keep
  theirs.
- **It is not solid and has no shadow.** Its explosion and fire keep their size, and a destroyed one takes no new
  size. For something big and solid use an enlarged copy of the model file (the `.cs` skill, `script-kinds.md`,
  section 9).
- It is saved in the mission. Stock players can join; they see the shape in its normal size.
- Not seen: how it looks in OpenGL and Direct3D.

**More on the table:**

- The undo covers move, delete, cut, paste, duplicate and create. Values changed in the settings window are not covered.
- **An object brought back has a new id.** Its name is the same: use names in scripts.
- **Read the console after `ME::Save`.** It answers `False` when a file could not be written, and also when no object is named
  `terrain`, although the mission was written.
- **On stock,** make one stroke with the terrain brush before you save. Otherwise a ground changed only by undo or
  relighting is not saved.
- A saved mission holds the stock stand-in of an extra weapon. Give extra weapons by script.

## 6. Not known

- Whether an `AIAccess` trigger does what it should in a game.
- Whether a map without a terrain object loads.
