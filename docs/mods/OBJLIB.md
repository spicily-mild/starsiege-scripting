# objlib

objlib is a tool for map makers, by `[OF]Pincushion`. It is a script library that places a map's objects for you: pads,
walls, nav points, flags and drop points. You describe a base once, and the script builds it for each team.

**What you can do with it:** run a ready-made script and get four bases in the mission editor. Then change the numbers,
or write a script of your own. The result is an ordinary map. Players and servers do not need objlib.

One version is known: "objlib 0.0", "Last modified: 7 July 2001". Its manual, `objlib.html`, comes with it. This page
sums up the manual and adds what the files show. Nothing here was checked in a running game.

## Before you start

- You need the mission editor. It came with the 1.003 patch and starts when the game is started with `-me`.
- objlib places objects. It does not make ground, and it does not write the map's own `.cs` file.
- Save your work before you try a script. A wrong shape name can crash the game.
- **Keep a copy of the ground file of your map** (for the test map, `Starsiege_Football.ted.vol`) in a safe place. The
  editor can write that file anew when it saves, and then you cannot join other players on that ground. Put your copy
  back after you have saved.
- Read [Known problems](#known-problems): three of the ready-made pieces have a mistake that you can repair.

### Words used on this page

| Word | Meaning |
|---|---|
| `.mis` | the mission file: the map's objects |
| console | where you type commands in the game |
| `exec` | the command that runs a script |
| function, argument | a named piece of script; a value you put between its brackets |
| `$global`, `%local` | a variable every script sees; one that only its function or file sees |
| `MissionGroup` | the top group of a map. Every object is in it, or in a group inside it |
| group | an object that holds other objects, like a folder |
| ID | the number the game gives an object |
| pad, trigger | the plate you see; the invisible box on it that repairs or reloads |
| script class | a word on an object that says which functions belong to it |
| drop point | a place where a player's vehicle appears |
| `.dts`, `.dis` | the two kinds of model file |

**On this page**

- Start: [what it does](#what-it-does), [the files](#the-files), [installing and trying it](#installing-and-trying-it),
  [your first base, step by step](#your-first-base-step-by-step)
- Look up: [places and turns](#places-and-turns), [the functions](#the-functions),
  [the ready-made objects](#the-ready-made-objects), [settings](#settings)
- More: [saving an object of your own](#saving-an-object-of-your-own),
  [techniques worth knowing](#techniques-worth-knowing), [known problems](#known-problems),
  [credits and sources](#credits-and-sources), [how we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

You place one marker by hand. A script reads its position and builds everything else around it.

- **It makes objects in two ways.** `nobj()` makes a new object from a model file. `lobj()` loads a ready-made object
  from a file.
- **It measures from an origin.** You set the middle of a base and its turn. Each object then says how far it stands
  from that middle.
- **It leaves existing objects alone.** If a group already has an object of that name, nothing is made or moved. So you
  can run a script again.
- **It changes the map only in memory.** Nothing is kept until you save the mission in the editor.

It has no part in play: it redefines none of the functions that the game calls when something happens.

<details>
<summary>Evidence and details</summary>

- All of this is from `objlib.cs` and `objlib.html` [C].
- `objchk()` (line 226) looks for the name in the group. `lobj()` and `nobj()` hand back the ID of the object they find.
- The first command of the library is `focusServer();`. It makes the commands that follow act on the server's side,
  where the map's objects are.

</details>

## The files

The library comes in `objlib00.zip`. It is not included with this page.

| File | What it is |
|---|---|
| `multiplayer\objlib.cs` | the library |
| `multiplayer\mktest.cs` | sample: a whole map with four walled bases, for CTF or deathmatch |
| `multiplayer\mkctf.cs` | sample: the core of a CTF map, blue and purple |
| `multiplayer\mktdm.cs` | sample: the core of a deathmatch or team deathmatch map |
| `multiplayer\mkov.cs` | sample: the core of an [Overrun](OVERRUN.md) map |
| `multiplayer\ObjlibTest.mis`, `.cs` | an almost empty map to try the scripts on; not for play |
| `obj\Obj_*.dat` | 40 ready-made objects |
| `obj\objlist.cs` | lines to copy into your script; not meant to be run |
| `obj\objlib.html` | the manual |

Two finished scripts came later, inside map packs: `mkDunes.cs` in `dm_dunes.zip`, and `mkSiddhartha.cs` in
`dm_siddhartha.zip`. `PinDMTDM.zip` has both. They are good examples to read.

<details>
<summary>Evidence and details</summary>

To see whether you have the same files, compare their sha256 checksums:

```
9e02f2f3fc21f6d26bc603c806315383feb007f3893d18b968eb19200e3c6d0b  objlib.cs
012d92ecdad5a6e009171b8683c1a1310c204835c13127b83d43e4486e83e87b  mktest.cs
3bfab1cb706754e91a3f673332763a7688e84c654444376461ef366b5c52b8d5  mkctf.cs
6b38b61feb6648ad9aa71e267e34f53272cb82d71c295a6e5278197bb7cba9bb  mktdm.cs
f6edd7ee3f1d372f91c498fcc08de179bbcd5799f776741c0cbdbf130fd7a8e8  mkov.cs
34f1f157ecc72e6ebd1ed5b8b4780dc0b7a4ac849aa0d8b6771dc90b43b3417a  objlist.cs
305724cc67943ccc62f7b570550740b93531439bef1bad8d0d2a1ba977f8f367  mkDunes.cs
162893c99a83047649b4842c6e2496040231e4307b81e9f1bdf77c269835d4b2  mkSiddhartha.cs
```

The manual says that `mktest.cs` "was used as-is to create the CTF_Arbeit and DM_Arbeit missions". Five more map
scripts carry the line "Object layout by ObjLib.": `CTF_Dunes.cs`, `DM_Dunes.cs`, `TDM_Dunes.cs`, `CTF_Siddhartha.cs`
and `DM_Siddhartha.cs` [C].

</details>

## Installing and trying it

There is no installer. The folders in the zip show where the files go.

1. Unpack `objlib00.zip` into your Starsiege folder and keep its folders. You now have an `obj` folder there, and new
   files in `multiplayer`.
2. Start the game with `-me`, on your own machine.
3. Host the mission `ObjlibTest` and enter it. It has ground, sky and one nav point, `NavOmega`.
4. Open the console with the `~` key and type:

   ```
   exec("mktest.cs");
   ```

5. The console should print `objlib 0.0 loaded.` The manual says that you then have four bases around `NavOmega`, with
   walls, pads, generators and drop points.
6. Do you like it? Save the mission with Ctrl+S. If not, delete the groups it made, change `mktest.cs` and
   run it again. You need not restart the editor.

`mktest.cs` has a switch near its top. `$ctf = 1;` builds a CTF map, `$ctf = 0;` a deathmatch map. The switch changes
the objects only. `ObjlibTest.cs` holds CTF rules, so a deathmatch map needs another `.cs` file.

**On a map of your own, place the marker first.** The scripts look for it by its name:

| Script | Marker in `MissionGroup` | If it is missing |
|---|---|---|
| `mktest.cs` | `NavOmega` | the script does not check |
| `mkctf.cs`, `mktdm.cs` | `NavOmega` | they build around the place 0, 0 |
| `mkov.cs` | `PurpleBase/NavPurple` | it makes the marker at 0, 0 |
| `mkDunes.cs`, `mkSiddhartha.cs` | `Origin` | the scripts do not check |

<details>
<summary>Evidence and details</summary>

- Steps 3, 4 and 6 follow `objlib.html` [C]. Step 1 is from the folder names in the zip.
- `-me`: the 1.003 readme and the Mission Editor readme [S].
- `lobj()` looks for `obj/Obj_<type>.dat`, counted from the game folder. That is why the `obj` folder must be there.
- `ObjlibTest.mis` uses the ground of the stock map `Starsiege_Football` [C, S].
- The manual calls what `mktest.cs` makes "ready-to-play". The finished maps to compare with are `CTF_Arbeit` and
  `DM_Arbeit` [C].

</details>

## Your first base, step by step

This builds one blue base with a heal pad, an ammo pad and twelve drop points.

1. **Make a copy to work on.** In `multiplayer`, copy `ObjlibTest.mis` and `ObjlibTest.cs` under a new name, such as
   `CTF_MyBase.mis` and `CTF_MyBase.cs`. In the new `.cs`, change `$missionName` to the new name too.
2. **Write the script.** Make a plain text file `mkmybase.cs` in `multiplayer` with these lines:

   ```
   exec("objlib.cs");
   objsetverbosity(1);

   $x = getPosition("MissionGroup/NavOmega", x);
   $y = getPosition("MissionGroup/NavOmega", y);

   objsetteam(2);
   objsetorigin($x, $y-300, -10000, 0);

   %id = objsimshapegroup(0, objgetteambase());
   lobj(%id,"NavPoint",ESNavMarker_NavBlue,"",0,0,-1,0);
   lobj(%id,"HealTrigger",SimTrigger_BlueHeal,"",-100,0,0,0);
   nobj(%id,"HealPad",StaticInterior,"hHeallite.dis",-100,0,0,0);
   lobj(%id,"AmmoTrigger",SimTrigger_BlueAmmo,"", 100,0,0,0);
   nobj(%id,"AmmoPad",StaticInterior,"hAmmolite.dis", 100,0,0,0);

   %dpgid = objdpgroup();
   objdpline(%dpgid,12,25,0,-50,0,0);
   ```

3. **Start the game with `-me`,** host your new map and enter it.
4. **Run the script:** type `exec("mkmybase.cs");` in the console. With `objsetverbosity(1)` it prints a line for each
   object.
5. **Look at the result.** There should be a group `blueBase` and a group `DropPointGroup2`.
6. **Change something.** Delete both groups, change a number, and run the script again. If you do not delete an object,
   its new numbers have no effect.
7. **Save the mission** with Ctrl+S when you are content. Do small corrections by hand, after the last run of
   the script.

**Did you write the script while the game was running?** Then type `appendSearchPath();` before the `exec`. Until then
the game does not find a new file.

### What the lines mean

| Line | Meaning |
|---|---|
| `objsetteam(2);` | everything that follows is for team 2, blue |
| `objsetorigin(...)` | the base's middle: 300 meters south of `NavOmega`, on the ground, not turned |
| `objsimshapegroup(0, ...)` | makes the group `blueBase` in `MissionGroup` and keeps its ID in `%id` |
| `lobj(...)`, `nobj(...)` | put an object into that group |
| `-100,0,0,0` | 100 meters to the left of the middle, same height, not turned |
| `objdpgroup();` | makes the group that holds the team's drop points |
| `objdpline(...)` | twelve drop points in a line, 25 meters apart, 50 meters behind the middle |

### From one base to four

Put the lines of a base into a function, and call it once for each team. `mktdm.cs` does this with a function `Base()`:

```
Base(1,$x,$y-$radius,$z,0);
Base(2,$x+$radius,$y,$z,90);
Base(3,$x-$radius,$y,$z,-90);
Base(4,$x,$y+$radius,$z,180);
```

The values are the team, the place (x, y, z) and the turn. All four bases look toward the middle.

### What is still missing

- **For CTF:** a purple base, and a flag with its trigger in both bases. `mkctf.cs` has the lines. The `.cs` file that
  you copied in step 1 already holds CTF rules for blue and purple.
- **For deathmatch:** the group `DropPointGroup`, and a `.cs` file with deathmatch rules. `DM_Arbeit.cs` is a short one:
  it loads `multiplayerStdLib.cs` and `DMstdLib.cs`.

[`GETTING_STARTED.md`](../GETTING_STARTED.md) explains a map's `.cs` file. The tool `cs_gen.py` can write one for you ([`CS_GEN.md`](../CS_GEN.md), section 5).

On ground that comes with the game, only the server needs the finished `.mis` and `.cs`. For ground of your own, see
[`SERVERS_AND_LIFECYCLE.md`](../SERVERS_AND_LIFECYCLE.md), "When a player cannot join".

<details>
<summary>Evidence and details</summary>

- The script in step 2 was put together for this page from lines of `mktdm.cs` and `mkctf.cs`. It is in no known package
  and was not run.
- A pad needs two objects at the same place: the plate and the trigger. The samples always make both [C].
- The names `YellowHeal`, `BlueAmmo` and so on are script classes of the stock `multiplayerStdLib.cs`, which does the
  repair [S].
- `appendSearchPath()` came with 1.003. Without it, the game did not find a file added while it was running
  [R, 1.004 and 1.003r].

</details>

## Places and turns

**Think of a base that you stand in, looking at its front.** `%dx` is meters to the right, `%dy` meters forward, `%dz`
meters up. Negative numbers mean left, back and down.

The turn `%r` of the origin decides where the front looks:

| Base stands | Turn `%r` | Its front looks |
|---|---|---|
| south of the middle | 0 | north |
| east of the middle | 90 | west |
| north of the middle | 180 | south |
| west of the middle | -90 | east |

The last value of each object, `%dr`, turns that object alone. It is added to the turn of the base.

**The height follows the origin, not each object.** With `-10000` as the origin's `%z`, objlib takes the height of the
ground at the origin. Every object of the base gets that height plus its own `%dz`.

- On flat ground that is just right.
- On a slope, objects far from the middle float or sink. Move the base to flat ground, change `%dz`, or correct them by
  hand.

<details>
<summary>Evidence and details</summary>

- The sums are in `xobj()`, lines 196-224 of `objlib.cs` [C].
- Use whole degrees: `sin()` and `cos()` round to one. With a turn of 22.5 the objects face 22.5, but stand a little off
  their places.
- **The published hill maps differ from the script.** `mkDunes.cs` gives the drop points of a line one height. In
  `DM_Dunes.mis` the twelve points of `DropPointGroup1` lie at twelve heights, from 213.68 to 235.19. The pads differ
  too. How that was done, by hand or with a later library, is not known.
- In `DM_Siddhartha.mis`, on flat ground, the positions are those of the script, except for the teams' drop points.
  `mkSiddhartha.cs` makes those only for CTF; the saved deathmatch map has them all the same.

</details>

## The functions

In the tables, `%id` is the ID of the group that the object goes into.

### Team and origin

| Function | What it does |
|---|---|
| `objsetteam(%t)` | team for all later objects: 0 neutral, 1 yellow, 2 blue, 3 red, 4 purple |
| `objsetorigin(%x,%y,%z,%r)` | middle and turn for all later objects; `%z` of -10000: ground height |
| `objsetx()`, `objsety()`, `objsetz()`, `objsetr()` | set one of the four alone |
| `objgetteam()`, `objgetx()`, `objgety()`, `objgetz()`, `objgetr()` | give back the last value set |
| `objgetteamcolor()` | `Yellow`, `Blue`, `Red`, `Purple`; `Neutral` for 0 |
| `objgetteambase()` | `yellowBase`, `blueBase`, `redBase`, `purpleBase`; `Base` for 0 |
| `objgetteamsym()` | the team's name in the form that the game's `setTeam()` takes |

### Making objects

| Function | What it does |
|---|---|
| `objsimgroup(%id,%name)` | makes a group; with 0 for `%id` it goes into `MissionGroup` |
| `objsimshapegroup(%id,%name)` | the same, as a `SimShapeGroup`. The samples use this kind for a base |
| `nobj(%id,%name,%type,%shape,%dx,%dy,%dz,%dr)` | makes a new object from a model file |
| `lobj(%id,%name,%type,%shape,%dx,%dy,%dz,%dr)` | loads a ready-made object. `%shape` is not used: write `""` |
| `svobj(%id,%type)` | saves the object with this ID to a file, for `lobj()` |

All of them but `svobj()` give back the ID of the object, or 0 if it could not be made.

**The type and the file name must fit together in `nobj()`.** `StaticShape` needs a name that ends in `.dts`,
`StaticInterior` one that ends in `.dis`. The manual warns: "or Starsiege will crash". To be safe, copy the lines from
`objlist.cs`.

**When do you need `lobj()`?** For objects with a script class, a short name or a team that a script cannot set: flags,
triggers, generators, nav points and drop points.

### Drop points

First make the group with `%dpgid = objdpgroup();`. Then use **one** of these for it:

| Function | What it lays |
|---|---|
| `objdp(%dpgid,%k,%dx,%dy,%dz,%dr)` | one drop point, named `D` and the number `%k` |
| `objdpline(%dpgid,%n,%g,%dx,%dy,%dz,%dr)` | a line of `%n`, `%g` meters apart |
| `objdpbox(%dpgid,%nc,%nr,%gc,%gr,%dx,%dy,%dz,%dr)` | `%nc` columns and `%nr` rows, `%gc` and `%gr` meters apart |
| `objdpcircle(%dpgid,%n,%rad,%dx,%dy,%dz,%dr)` | a circle of `%n` with radius `%rad`, all facing in |

`objdpgroup()` names the group after the team: `DropPointGroup1` for yellow up to `DropPointGroup4` for purple. For team
0 it is `DropPointGroup`, the group for deathmatch.

### Messages

| Function | What it does |
|---|---|
| `objsetverbosity(%v)` | 0: errors only. 1: a line in the console for each object |
| `objsetlogfn(%fn)` | also writes every message to the file `%fn`. An old file of that name is lost |
| `objgetverbosity()`, `objgetlogfn()` | give back the value set |

**Keep the log in the Starsiege folder or in `multiplayer`.** For other folders the manual warns that
"the engine could crash". The log holds object names and places, and no data about players.

<details>
<summary>Evidence and details</summary>

- The lines, box and circle are centered on `%dx`, `%dy` [C].
- `objdpcircle()` does not use its last value, `%dr`: it works out each point's turn itself (line 321).
- The library also has `xobj()`, `objchk()`, `objmsg()`, `sin()` and `cos()`. The manual does not describe them; the
  other functions use them.
- With a log file set, all messages go into it, at any verbosity.
- A `.dis` file in a `StaticShape` or a `.dts` in a `StaticInterior` ended the server [R, 1.003r and 1.000].

</details>

## The ready-made objects

The third value of `lobj()` is the file name without `Obj_` and `.dat`. For example `SimTrigger_BlueHeal` stands for
`Obj_SimTrigger_BlueHeal.dat`.

| Names | What they are | Colors |
|---|---|---|
| `ESNavMarker_NavBlue` ... | nav points | all four |
| `SimTrigger_BlueHeal`, `...Ammo`, `...Zen` ... | triggers for heal, ammo and Zen pads (Zen: both in one) | all four |
| `StaticShape_BlueHealGenLite`, `...AmmoGenLite`, `...ZenGenLite` ... | generators for these pads | all four |
| `StaticShape_BlueFlag`, `SimTrigger_BlueFlag` ... | flag and its trigger | blue and purple only |
| `SimDropPoint` | a drop point; `objdp()` loads it | none |
| `SimTrigger_Starter`, `StaticShape_nSpawn` ... | Overrun: start trigger and four direction posts | none |
| `StaticShape_HGenTarget`, `StaticShape_CGenTarget` | Overrun: two generators as targets | none |

- **Put a flag's trigger 5 meters above the flag.** `objlist.cs` says so, and the samples do it.
- **Pads, walls and turrets come from `nobj()`.** `objlist.cs` has the lines for pads in many styles and for turrets.
- **A turret takes a number, not a file name,** as its shape. Use only the numbers in `objlist.cs`.

<details>
<summary>Evidence and details</summary>

- The library's four colors come from the team set last, so one line serves all teams:
  `lobj(%id,"NavPoint","ESNavMarker_Nav"@%color,"",0,0,-1,0);` with `%color = objgetteamcolor();` (`mktdm.cs`) [C].
- Why flags and generators are loaded: a flag made by `nobj()` lacks the setting "Collisions Disabled". A generator
  needs its short name, team, script class and "Sustainable Damage" (`objlist.cs`) [C].
- `objlist.cs` has turret numbers 1 to 35, without 24. A number that does not exist (999) ended the server
  [R, 1.003r and 1.000].

</details>

## Settings

You set these with the functions above. **Each `exec("objlib.cs")` puts them back to the default,** so call the
functions after that line.

| Global | Default | Set by |
|---|---|---|
| `$objv` | 0 | `objsetverbosity()` |
| `$objt` | 0 | `objsetteam()` |
| `$objx`, `$objy`, `$objr` | 0 | `objsetorigin()` |
| `$objz` | -10000 (ground height) | `objsetorigin()` |
| `$objlogfn` | `""` (no log) | `objsetlogfn()` |

The samples have three settings of their own near the top: `$ctf` (only in `mktest.cs`), `$z`, and `$radius`, the
distance from the middle to each base in meters. `mkov.cs` has no `$radius`.

## Saving an object of your own

Use this for an object that needs a short name, a script class or other values that `nobj()` cannot give.

1. In the editor, place the object and set its values.
2. If you have not run an objlib script yet, type `exec("objlib.cs");`.
3. Save it under a type name of your choice. For an object named `MyGen` in `MissionGroup`:

   ```
   svobj(getObjectId("MissionGroup/MyGen"), "StaticShape_MyGen");
   ```

4. **Move the new file `Obj_StaticShape_MyGen.dat` from the Starsiege folder to `obj` at once.** The manual says that
   the editor deletes such files at its next start.
5. Load it in your script:

   ```
   lobj(%id,"MyGen",StaticShape_MyGen,"",0,40,0,0);
   ```

6. Look at the loaded object's values in the editor. The manual says that not all of them survive. Set the rest by hand.

<details>
<summary>Evidence and details</summary>

The steps are from the manual's text on `svobj()` and `lobj()` [C]. The name `MyGen` is an example made for this page.
`svobj()` uses the game's `storeObject()`, and `lobj()` its `loadObject()`.

</details>

## Techniques worth knowing

### Turn a whole base with one sum

Each offset is turned around the origin before the object is placed (`objlib.cs`, `xobj()`):

```
%rx = %dx * %cos - %dy * %sin;
%ry = %dx * %sin + %dy * %cos;
```

The same two lines work wherever a script places things around a point.

### One script, two maps

`mkDunes.cs` makes a CTF map and a deathmatch map from the same bases. One switch at the top decides:

```
if ($ctf && ((%t==2) || (%t==4))) {
```

Flags are made only for blue and purple, and only for CTF.

### Move the middle with a marker

`mkDunes.cs` reads the middle from a marker, `MissionGroup/Origin`, that you place by hand. To build the map elsewhere,
you move the marker. `DM_Dunes.cs` uses it again, to set where the map view opens:

```
$server::HudMapViewOffsetX = getPosition("MissionGroup/Origin",x);
```

## Known problems

### In the ready-made pieces

- **The red heal generator belongs to blue.** Its script class is `BlueHeal`. When it is destroyed, blue's heal pads get
  weaker and red's do not. `mktest.cs` and `mktdm.cs` use it. **Repair:** in the editor, set the script class of
  `HealGen` in `redBase` to `RedHeal`. Correct its short name too: that is also blue's.
- **`mktdm.cs` makes no drop points for plain deathmatch.** It forgets to make their group. **Repair:** put this line
  above the line with `objdpcircle`:

  ```
  %dpgid = objdpgroup();
  ```

- **`mkov.cs` puts the start pad in the wrong group.** Overrun looks for `MissionGroup/StarterPad`, to remove it when
  the game begins. The script puts it in `PurpleBase`, so the pad would stay. **Repair:** move it to `MissionGroup`.
- **`mkov.cs` makes no radar.** Its author says so, and also advises more targets. The [Overrun page](OVERRUN.md) says
  what such a map needs.

### In the library

- **A second line of drop points in the same group is not made.** The names start at `D1` each time, and an existing
  name is left alone. Use one line, box or circle for each group, or `objdp()` with numbers of your own.
- **A building may not keep its team.** The manual says so of both kinds, `StaticShape` and `StaticInterior`. In the
  saved maps the `.dts` shapes do have their team, and no `.dis` building has one. Look at the values in the editor
  before you save.
- **Three names in the documents are wrong:**

  | Written | Right |
  |---|---|
  | `objverbosity()` (manual) | `objsetverbosity()` |
  | `objorigin()` (manual) | `objsetorigin()` |
  | `objteamcolor()` (`objlist.cs`) | `objgetteamcolor()` |

- **`sin()`, `cos()`, `$x`, `$y` and `Base()` are common names.** Another script loaded in the same session can replace
  them. Run the `mk...` script again from its first line, not single lines of it.

### By hand after `mkSiddhartha.cs`

Its comments say that you must make `Pedestal` and `Buddha` indestructible, and give `Buddha` the script class `Buddha`.

<details>
<summary>Evidence and details</summary>

- **Red generator:** `Obj_StaticShape_RedHealGenLite.dat` and `Obj_StaticShape_BlueHealGenLite.dat` are the same file,
  byte for byte. The saved maps `CTF_Arbeit.mis` and `DM_Arbeit.mis` show it: `redBase/HealGen` has the
  script class `BlueHeal` and the team red [C]. In the stock `multiplayerStdLib.cs`,
  `BlueHeal::structure::onDestroyed()` halves `$blueHealRate` [S].
- **`mktdm.cs`:** line 37 passes `%dpgid`, which is set only inside `Base()`. `objdpcircle()` returns at once when its
  group is 0 or empty. `mktest.cs` has the missing line [C]. The four team groups are made as they should.
- **`mkov.cs`:** line 27 puts `StarterPad` into the group `%id`, which is `PurpleBase`. The path that `OVStdLib.cs`
  deletes is in its `$OVstarterPad` [C].
- **Teams in saved maps:** in the `Dunes` and `Arbeit` maps every `.dts` shape has a team, and no `.dis` building has
  one [C]. The red generator comes from blue's file and is red in the maps, which the manual says needed no work by hand.
  So the script's `setTeam()` seems to work on a `.dts` shape. On a `.dis` building it does nothing [E, 1.004; not run].

</details>

## Credits and sources

| Who | What |
|---|---|
| `[OF]Pincushion` | objlib, its manual and samples, and the maps built with it |
| MIB Sentinal | the sine table, from `TrigonometryStdlib.cs`; see [its page](TRIGONOMETRY.md) |
| Brother Youth in Asia, clan NHMK | the ground of `Starsiege_Football`, used by the test map |

`mkDunes.cs` and `mkSiddhartha.cs` name no author. They came with `[OF]Pincushion`'s maps.

<details>
<summary>Evidence and details</summary>

Read for this page:

- everything in `objlib00.zip`;
- `mkDunes.cs`, `DM_Dunes` and `CTF_Dunes` (`.cs` and `.mis`; 9 December 2001);
- `mkSiddhartha.cs`, `DM_Siddhartha` (`.cs` and `.mis`; 25 November 2001) and the head of `CTF_Siddhartha.cs`;
- `DM_Arbeit` and `CTF_Arbeit` (`.cs` and `.mis`);
- stock `multiplayerStdLib.cs` and `RegisterObjects.cs`; `OVStdLib.cs` for the names an Overrun map needs.

</details>

## How we know

Everything here was read in the scripts, the manual and the map files. Nothing was checked in a running game for this
page.

| Tag | Known from |
|---|---|
| [C] | community scripts and documents: here the files of the package and the maps |
| [S] | a script or readme that came with the game or its patches |
| [E, version] | read in the program file of that version of the game |
| [R, version] | seen in a run of that version of the game, made for another page |
