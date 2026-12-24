# Making a cinematic

A cinematic is a scene that the game plays by itself. The camera leaves the cockpit, vehicles do what the script tells
them, a voice speaks, and the picture fades from one shot to the next. Dynamix made the Human campaign's opening this
way. You can do the same with a map, a script and a few sounds.

This page takes you from an idea to a scene you can watch. After that come four outlines to start from, an empty shot
list, and tables to look things up in.

**None of the scripts here has been played in the game yet.** Their lines follow lines of Dynamix's own scripts, and
they pass the script checker. Watch your scene, and change what does not look right.

## Before you start

You should have made one small map already: [`GETTING_STARTED.md`](GETTING_STARTED.md) shows how. You need no other experience.

### Words used on this page

| Word | Meaning |
|---|---|
| stock | made by Dynamix and delivered with the game |
| map, mission | a `.mis` file, which holds the objects, and a `.cs` file, the script, with the same name |
| function | a named group of commands |
| shot | what one camera shows, from one change of picture to the next |
| cut | the moment the picture changes to another camera |
| fade out, fade in | the picture turns slowly into one colour, or comes back from it |
| group | a folder in the editor's list. `MissionGroup/scene/herc1` is the object `herc1` in the group `scene` |
| drop point | the place where a player's vehicle appears |
| path marker | a point on the ground. Vehicles drive from marker to marker |
| camera path | a line of points in the air that the camera flies along |
| camera point | one point of a camera path |
| object camera | a camera that looks at one object by itself and needs no path |
| fly-by camera | stands at a spot measured from the object, and turns after it |
| tower camera | stands at a fixed place on the map, and turns after the object |
| widescreen | black bars above and below the picture |
| mission editor | the game's own tool for placing objects on a map |
| host | to start a game on your own machine with Create Game |
| recording | a `.rec` file: a played game that the game can show again |

## On this page

- [What a cinematic is](#what-a-cinematic-is)
- [The parts](#the-parts)
- [Your first scene, step by step](#your-first-scene-step-by-step)
- [Camera paths](#camera-paths)
- [Fades and sound](#fades-and-sound)
- [Let the script generator write it](#let-the-script-generator-write-it)
- [Before you use an outline](#before-you-use-an-outline)
- [Outline 1: a campaign intro](#outline-1-a-campaign-intro)
- [Outline 2: a convoy on the road](#outline-2-a-convoy-on-the-road)
- [Outline 3: an arrival](#outline-3-an-arrival)
- [Outline 4: a scene inside a mission](#outline-4-a-scene-inside-a-mission)
- [An empty shot list](#an-empty-shot-list)
- [Making a recording](#making-a-recording)
- [Scenes in multiplayer](#scenes-in-multiplayer)
- [The commands](#the-commands)
- [Common mistakes](#common-mistakes)
- [What is not known](#what-is-not-known)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip every **Evidence and details** on a first read.

## What a cinematic is

It is not a film. The game draws it with its own engine, from a map and a script, as it draws a mission. That makes it
small, and you can build it yourself.

### Three ways to show one

| Way | How it works | Stock example |
|---|---|---|
| recorded | you play the scene once and record it. The campaign then shows only the recording | `cin_HA.cs`, the Human opening |
| inside a mission | the mission takes the camera for some seconds and gives it back | `CA4.cs`, the artillery arrives |
| on a hosted map | a map of its own whose scene starts when you drop in | none in stock; the community's `MartianNight.cs` |

**Start with a map of its own that you host.** You can watch it at once, and you can record it later.

A scene inside a mission is watched while the player's vehicle stands on the map. Speedrunners know a trick against
it: they open the map view, and the scene is skipped. [Outline 4](#outline-4-a-scene-inside-a-mission) takes care of
that.

<details>
<summary>Evidence and details</summary>

- The game ships twelve such small missions, `cin_*.mis` with `cin_*.cs`, and a recording of each, for example
  `cinHA.rec` [S]. They last 48 to 85 seconds and use 3 to 8 camera paths each [S, read from the recordings].
- The campaign's opening is named in `campaign.cs`: `cinematicRec = "cinHA.rec";` [S]. When a new campaign starts the
  game plays that recording [R, 1.003r].
- Scenes inside stock missions with a camera path: `HE1.cs`, `CA4.cs`, `cd1.cs`. With other cameras: `ca0.cs`, `HA1.cs`,
  `HA4.cs`, `HB4.CS`, `HD1.cs`, `HE3.cs` and more [S].
- Two community maps with camera paths are made to be hosted: `MartianNight.cs` by Hetch and `SP_Dragonfly.cs` by
  {HM} Sabre [C].
- Closing the map view runs `focusCamera("player")`, which shows the cockpit again [R, 1.003r]. That fits the trick.
  The trick itself was not tested for this page.

</details>

## The parts

| Part | Where it is | What it does |
|---|---|---|
| the actors | in the `.mis` | the vehicles, buildings and ships you see |
| path markers | in the `.mis` | the way each group of vehicles drives |
| camera paths | in the `.mis` | the way the camera flies. You can also do without |
| sounds | `.wav` files | the music, and one file for each spoken line |
| the script | the `.cs` | says who moves, what is heard and which camera is on, and when |

**The script is a chain.** The first shot starts when you drop in. While it runs, the script has already ordered the
next one: "in 9 seconds fade out, in 10.5 seconds change the camera". Each shot orders the one after it.

That is all there is. The stock scripts have no list of shots and no counter.

### The function that starts it

The game calls `onCinematicStart()` when the player drops in. All twelve stock cinematics begin there.

**Use it only in a map that is nothing but a cinematic.** The game calls it again each time the player closes the map
view, so in a normal mission the scene would start over. Dynamix's own comment also says that it is only for
cinematics.

### The function that schedules

`schedule( "text", seconds );` runs a command later. The command stands in quotes. If the command has quotes of its
own, write each of them as `\"`:

```
schedule( "say( 0, 2, \"cin_ha_01.wav\" );", 4.0 );
```

<details>
<summary>Evidence and details</summary>

- `onCinematicStart()` in all twelve `cin_*.cs` [S]. It is called after the drop and again when the map view closes, in
  the campaign too [R, 1.003r]. The comment is in `missionStdLib.cs`: "This call is valid only for cinematics. Do not use
  for multiplayer or single player" [S].
- Dynamix's drafts of November 1998 started from `onMissionStart()` instead, with the first camera after 0.2 s [S,
  pre-release].
- The stock cinematics put a file name into a global variable first (`$S1 = "x.wav"; schedule( "say( 0, 2, $S1 );",
  4.0 );`). The missions write `\"`, as here (`HA2.cs`) [S]. With `\"`, a later line cannot change the name by accident.

</details>

## Your first scene, step by step

You will film one Herc in two shots, then get your cockpit back. It needs no camera path.

### Step 1: write it down

Before you open anything, write the shots as a table. This is the whole scene:

| Shot | Seconds | Camera | Vehicles | Sound | Fade |
|---|---|---|---|---|---|
| 1 | 0 to 10.5 | 60 m in front of the Herc | it walks along its markers | music; voice at 4 | out at 9 |
| 2 | 10.5 to 20.5 | 80 m in front, 30 m up | it walks on | the voice ends at 12.5 | in at 11, out at 19 |
| end | 20.5 | your cockpit | | | in at 21 |

### Step 2: make the two files

1. In the `Multiplayer` folder, copy a stock map, for example `DM_Avalanche.mis`.
2. Rename the copy to `cin_first.mis`.
3. Make a text file `cin_first.cs` beside it. For now it holds one line only: `// cin_first.cs`. With the finished
   script in it, the scene would run while you work in the editor.
4. **Copy `DM_Avalanche.ted.vol` to a safe place outside the game's folder.** This file is the ground, and saving in the
   editor can write it anew. If it differs from other players' file, you cannot join them on that map.

Your new map needs no `.ted.vol` of its own. It uses the ground of the map you copied.

### Step 3: place the actors

1. Start the game with `-me`: that is `Starsiege.exe -me`. It turns the mission editor on.
2. Click **Multiplayer**, then **Create Game**, pick `cin_first` and enter the game, as in
   [step 5](#step-5-watch-it).
3. Press F3 for the list of things you can add, and F2 for the window with an object's values.
4. Click `MissionGroup` in the list of objects. Add a Sim Group (in "Mission Logic") and name it `scene`.
5. Click `scene`, then add a Herc (in "Terran Vehicles"). Name it `herc1`. A new thing appears in the middle of your
   view.
6. **Click `MissionGroup` again.** Otherwise the next group lands inside `scene`. Add a Sim Group named `scenePath`.
7. Click `scenePath`, then add three or four Path Markers in a line, about 100 m apart. The first one stands in front
   of the Herc.
8. Turn the Herc towards the first marker: hold Shift and drag it with the mouse.

Now your own vehicle, which must not be in the picture:

1. Delete the groups `DropPointGroup1`, `DropPointGroup2`, `DropPointGroup3` and `DropPointGroup4`.
2. In `DropPointGroup` delete all drop points but one. Move that one far away, where the camera never looks.

Save with Ctrl+S, then leave the game completely. Put your safe copy of `DM_Avalanche.ted.vol` back into the
`Multiplayer` folder.

In mission editor mode, do not join other games and do not play the campaign: Dynamix warns that this can crash the
game.

### Step 4: write the script

Put this into `cin_first.cs`:

```
// cin_first.cs
// A first cinematic: one Herc, two shots, no camera path.

$first_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

function onCinematicStart()
{
   if( $first_started == true )
      return;
   $first_started = true;

   $first_herc = "MissionGroup/scene/herc1";

   setWidescreen(true);
   say( 0, 1, "scene1.wav" );

   order( $first_herc, Speed, Low );
   order( $first_herc, Guard, "MissionGroup/scenePath" );

   // shot 1
   schedule( "setFlybyCamera( $first_herc, -8, 60, 0 );", 0.5 );
   schedule( "say( 0, 2, \"cin_ha_02.wav\" );", 4.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 9.0 );

   // shot 2
   schedule( "setFlybyCamera( $first_herc, -20, 80, 30 );", 10.5 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 11.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 19.0 );

   // back to the cockpit
   schedule( "setPlayerCamera();", 20.5 );
   schedule( "setWidescreen(False);", 20.5 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 21.0 );
}
```

### What the lines do

| Line | What it does |
|---|---|
| `setDefaultMissionOptions()` | sets the Create Game screen to a team game. All stock cinematics have it |
| `$first_started` | makes the scene run once, even if the game calls the function again |
| `setWidescreen(true);` | puts black bars above and below |
| `say( 0, 1, "scene1.wav" );` | plays Dynamix's music of the Human opening, on channel 1 |
| `order( ..., Speed, Low );` | the Herc walks slowly |
| `order( ..., Guard, path );` | the Herc walks along the markers of that group |
| `setFlybyCamera( herc, -8, 60, 0 );` | puts the camera 8 m to one side and 60 m ahead. It stays there and turns to follow the Herc |
| `fadeEvent( 0, out, 1.0, 0, 0, 0 );` | fades to black in 1 second |
| `setPlayerCamera();` | back to the cockpit |

The sounds are Dynamix's, so you can hear something at once. The music lasts 58 seconds, so it plays on after the scene.
How to use sounds of your own: [Sound](#sound).

### Step 5: watch it

1. Start the game without `-me`. Turn on the console: click the small white mark under the version number on the main
   menu.
2. **Multiplayer**, **Create Game**, pick `cin_first`. Press `~` and look for `SYNTAX ERROR`.
3. Click **Create Server**, choose a vehicle and press **JOIN GAME**. The scene starts.

Then change one thing, go back to the main menu, and watch again. Expect to do this many times.

### If something is wrong

| You see | Look at this |
|---|---|
| nothing happens | the console: a syntax error drops everything after it in the file |
| the camera does not move to the Herc | the path `MissionGroup/scene/herc1`: every name must match the editor |
| the Herc stands still | the group `scenePath` and its markers |
| the Herc leaves its way | it has seen an enemy, perhaps you. Move your drop point farther off |
| your own vehicle is in the picture | the drop points: only one may be left on the map |
| a black screen that stays | a fade out with no fade in after it |
| no voice | the file name |

<details>
<summary>Evidence and details</summary>

- Where each form comes from [S]: the order of the opening lines, `cin_HA.cs` and `cin_CA.cs`; the first fly-by numbers,
  `CIN_HE2.cs`; the second, `HA2.cs`; a fly-by scheduled from `onCinematicStart()`, `cin_HB3.cs`; the way back,
  `CA4.cs`; the run-once variable, `HA4.cs` and `ca0.cs`.
- The one-time guard inside `onCinematicStart()` itself: Hetch's `MartianNight.cs` [C].
- The mission editor's steps and warnings: Dynamix's Mission Editor readme [S]. It also says not to use the numbers beside
  the objects in a script, since they can change at each load.
- The same readme says that a save writes two files, the `.ted.vol` and the `.mis`, and advises a full copy of the
  `Multiplayer` folder [S]. Ctrl+S is bound to `MESave()` in stock `move.cs` [S].
- The drop point out of the way: dun_Starscaper's tutorial [C]. All twelve stock cinematics have one drop point [S].
- Why the numbered groups must go: in a team game each team drops in a numbered group of its own, and the script asks for
  a team game. When a team's group is missing, the game takes any drop point of the map [E, 1.004]. The stock cinematics
  have no numbered groups [S].
- A computer vehicle placed in the editor fights like any other when it sees an enemy, and a guard goes after him.
  Vehicles of one team leave each other alone in a team game. The editor's window shows a vehicle's team as "Team:" [S].
- `scene1.wav` and the `cin_ha_*.wav` files are in the game's `cinematic.vol` [S]. The game opens that volume when it
  starts, except on a dedicated server.
- That a Herc given `Guard` and a group of markers walks from one to the next is said in the readme [S]. It goes to the
  nearest one first.
- Computer vehicles act only after the first player has dropped in [R, 1.003r and 1.000]. `onCinematicStart()` comes
  after that.

</details>

## Camera paths

An object camera looks at one vehicle. A camera path can do anything: fly over a base, turn slowly, stand still. Most
shots in the stock cinematics are camera paths.

### What a path is made of

A group with two kinds of things in it:

| In the editor's list | What it is |
|---|---|
| Camera Path Group | the group that holds the rest |
| Camera Path Rep | stands for the path. **The script uses its name** |
| Camera Waypoint, two or more | the camera points, in the order they were added |

Each camera point stores a place, a direction, a field of view and a speed. It does not store a target to look at, and
it does not store a time.

### Making one in the mission editor

1. Click `MissionGroup` and press F3. Under "Mission Logic" add a Camera Path Group. Click it, then add a Camera Path
   Rep.
2. **Name the rep now, before you add any point.** The editor has no field for its name. Use the console, with the
   number the editor shows beside the rep:

   ```
   focusServer(); renameObject(8349, "path1"); focusClient();
   ```

3. Press O for the options and choose "Drop with Rotate at Camera". A new object then takes your place and direction.
4. Press F1 to hide the windows. Fly to the place you want and look where the camera should look.
5. Press F3, click the Camera Path Group, and add a Camera Waypoint. Repeat steps 4 and 5 for each point.
6. Press F2 on each point and set its speed ("Velocity") and field of view.

If you name the rep later, the path forgets its points. New points can only go at the end.

Flying: W, S, A and D move you, E goes up, C goes down, the mouse turns, and 1 to 0 change your speed.

<details>
<summary>Evidence and details</summary>

- The steps are from dun_Starscaper's *Cinematics Tutorial* [C]; the names in the lists from stock `RegisterObjects.cs`,
  and the keys from the Mission Editor readme and `move.cs` [S]. None was tried for this page.
- "Drop with Rotate at Camera" is a text in the 1.004 program [E]. The tutorial calls it "camera with rotation" [C]. That
  it stands in the options window is likely, not seen.
- That the script uses the rep's name and not the group's: in `CA4.mis` and `cd1.mis` the group is `cameraPathGroup1`,
  the rep `path1`, and the scripts say `path1` [S]. In the twelve cinematics both have the same name.
- The editor's labels are "Field of View (degrees):" and "Velocity (m/s):" [S, `Itag.Strings.cs`].

</details>

### Using one in the script

`focusCamera( splineCamera, path1 );` starts the camera on `path1`. Write `splineCamera` just like that.

When the camera reaches a point, the game calls a function named after the path and the point. The count starts at 1:

```
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 7.0 );
   schedule( "focusCamera( splineCamera, path3 );", 8.1 );
}
```

`waypoint1` runs the moment the path starts. So it is the place for the fade in, and for ordering the next shot. You
write a function only for the points where something should happen.

**For the first path, put those lines into `onCinematicStart()` itself,** as every stock cinematic does. A `waypoint1`
function of that path runs too, but only just after `onCinematicStart()` has ended.

### Speed and time

A leg is the way from one camera point to the next. Its time depends on the speed of the point **where the leg
starts**:

> seconds = metres divided by speed. Add about 0.65 seconds once, because the camera starts from rest.

100 m at 5 m/s is 20 seconds, and about 20.7 with the start.

| Shot | Speed | Height above ground |
|---|---|---|
| almost still | 0.02 to 2.5 m/s | 2 to 8 m |
| walking pace along a scene | 2.5 to 20 m/s | 3 to 60 m |
| low flight | 25 to 100 m/s | 3 to 30 m |
| fast opening flight | 50 to 150 m/s | 3 to 170 m |
| space | 1 to 200 m/s | 760 m and more |

**To hold the camera still,** give a point the speed 0.000001. The camera comes to rest there and stays until the script
changes it. Dynamix never wrote a plain 0, so take their number. At the first point it keeps the
camera there for good: right for a still picture, wrong for a flight.

The camera does not stop dead. It coasts on, about 0.65 m for each m/s it came with: 3 m at 5 m/s, 13 m at 20 m/s. Set
the stop that much before the spot where you want the camera to stand.

The usual field of view is 68.75 degrees across the picture. A smaller number brings things closer.

### Keep the path longer than the shot

The camera's line is a closed loop. After the last point the camera turns back towards the first. So change the camera
before it gets there. Every shot of the stock cinematics but one does.

**When the camera gets round to the first point, the path's functions run again:** the picture fades in anew, the voice
speaks again. So the last path of a scene needs a place to stop: a point with the speed 0.000001.

### The two extra points

The loop also bends the line near both ends. A recipe against it, for a path of three or more points:

1. Place the points you really want.
2. Add one more, as far ahead again as the last leg is long, in the same direction.
3. Add one more behind the first point, in line with the first leg, half as far away as that leg is long.
4. End the shot at or soon after your last real point, before the extra ones.
5. In the last path of the scene, give the extra point ahead the speed 0.000001.

A path of two points is a straight line. It needs the extra points only if the shot goes on past the second one.

### Two things a point must not do

- **Never put two points on exactly the same spot.** A community cinematic with such a path froze the game.
- **Never let a point look exactly south** (heading 180). The view is then lost along the whole path. Use 179.7. When
  the camera looks steeply up or down, use 179.4. A turn that passes through south stalls and swings, so let the
  camera turn through north where you can.

<details>
<summary>Evidence and details</summary>

- Metres per second: the editor's label [S], and the times in Dynamix's recordings agree. The 0.65 s and the closed loop
  are fitted to those recordings: the rule gives 28 of 29 stretches within 0.15 s. The program agrees: every path starts
  from rest, and the camera closes 5 percent of the gap to the set speed every 1/30 s [E, 1.004].
- When the speed changes from point to point, the camera needs a moment to follow, less than a second in most shots.
- The table: 63 stock shots, measured in the maps [S]. The middle shot lasts 10 s, starts 4.7 m up and moves at 7.5 m/s.
- The field of view is stored in radians, as half the angle: 0.6 at 222 of 283 stock points, which is 68.75 degrees in
  all; the others have 50 to 75 degrees [S]. The editor shows the whole angle in degrees [E, 1.004].
- Of 38 stock paths with three points or more, 29 have the last point behind the first [S]. The extra point ahead is
  dun_Starscaper's advice [C]. The two together, as in the recipe, are a proposal: calculated, not tried. With the point
  behind alone, the camera overshoots on the way into the last point but one.
- The path that froze: `path4` of Post-Prometheus's `cin_ab2.mis`, two equal points. The script replaced it and says
  "Camera path screwed up here, causes SS to freeze" [C]. The game finds the next point by its place, so with equal
  points it would fly the wrong leg or hang [E, 1.004]. The nearest stock pair is 0.076 m apart [S].
- After the last point the camera flies back to the first, at the last point's speed, and `waypoint1` is called again
  [R, a newer build made from 1.004, one joined player]. The tutorial says so too, and the same author's `cin_ab2.cs`
  guards a `waypoint1` function with `if($Path3Reached != false) return;` [C].
- A `waypoint1` of the path that `onCinematicStart()` starts: it ran too when a joined player's machine flew
  the path [R, the same build]. In a game you host it comes just after `onCinematicStart()` [E, 1.004].
- A plain 0 was tried on that build: at the last point it ended the path, and the point's function still ran; at the
  first point the camera stood for good [R, the same build].
- The view to the south: the game divides by zero there [R, the same build; E, 1.004]. 179.4 is worked out from the
  code.
- Stops at the end of a shot: `cin_CA` `path5` and `cin_CB` `path6`, each the last of its scene [S].
- The coasting past the stop: from 20 m/s the camera stood 12.9 m further on, along the curve towards point 1 [R, the
  same build].

</details>

## Fades and sound

### Fades

`fadeEvent( who, out or in, seconds, red, green, blue );`

- `who` is 0 for everybody.
- `out` hides the picture, `in` brings it back.
- The three colours go from 0 to 1. Black is `0, 0, 0` and white is `1, 1, 1`.

**Every `out` needs an `in` of the same colour.** Dynamix's usual change of shot takes these three steps:

| Second | What happens |
|---|---|
| 0 | fade out, 1.0 second long |
| 1.1 (or 1.5) | the next camera starts, while the screen is black |
| the same moment | fade in, 1.0 second long |

Start the next camera **after** the fade has ended, never before. An object camera can take a third of a second to
appear. Start the fade in a quarter to half a second after it.

You can also cut without a fade. Stock does so when voices answer each other, or in a fight.

### Sound

`say( who, channel, "file.wav" );` plays a sound. A channel is a number. A second sound on the same channel waits until
the first has ended. Stock uses three:

| Channel | For |
|---|---|
| 1 | the music of the scene, one file for the whole scene |
| 2 | the narrator, or the first speaker |
| 3 | the second speaker |

**Write the length of every voice file into your shot list.** The script does not know how long a sound lasts. The
outlines below use some of Dynamix's files as stand-ins:

| File | Seconds | | File | Seconds |
|---|---|---|---|---|
| `scene1.wav` (music) | 57.7 | | `cin_ha_03.wav` | 13.1 |
| `scene3.wav` (music) | 71.8 | | `cin_hc_01.wav` | 7.7 |
| `cin_ha_01.wav` | 18.9 | | `cin_hc_02.wav` | 15.9 |
| `cin_ha_02.wav` | 8.5 | | | |

Do not use CD music: a viewer may not hear it.

**Your own sounds:** put the `.wav` files into the main Starsiege folder, the one with `Starsiege.exe`. Everybody who
is to hear them needs the files too.

<details>
<summary>Evidence and details</summary>

- In the twelve stock cinematics 40 of 52 changes of path are behind a fade and 12 are plain cuts. The new camera comes
  0.1 s after the fade's end in 18 of the 40 and 0.5 s after it in 15 [S].
- One pair of fades in `cin_HA.cs` is green, and `HE1.cs` uses white [S].
- When the sky changes too, stock does it in the new path's `waypoint1`, while the screen is still black (`cin_HB.cs`,
  `cin_CD.cs`, `cin_CE.cs`) [S].
- The third of a second: a mail by Dave Scott of Dynamix, posted by DrAwkward of Dynamix in January 2000 [S].
- dun_Starscaper's tutorial prints the time last in `fadeEvent`. That is a slip: every stock call has it third [S].
- The `.wav` files in the main folder: the community's sound packs, such as MIB_Taunts, are installed that way [C].
  Dynamix's cinematic sounds are plain 8-bit files of 22,050 Hz, voices mono and music stereo [S].
- That CD music depends on the viewer's own settings: the same tutorial [C]. The stock files have their CD lines switched
  off and a `.wav` in their place [S].

</details>

## Let the script generator write it

`cs_gen.py` makes the script of a scene from a list of shots: which camera, how many seconds, what is said, who drives. It
works out the fades and the delays. Its manual, [`CS_GEN.md`](CS_GEN.md), section 30, goes through one example, and the four
outlines below are there as finished starting files (`tools/cs_gen_vectors/ci01` to `ci04`). You still need a map with the
vehicles and the camera paths in it. Not yet played in the game either.

## Before you use an outline

The outlines are starting points. Change the names, the times and the shots as you like.

1. Make the map as in steps 2 and 3 of [your first scene](#your-first-scene-step-by-step). The script has the same name
   as the `.mis`.
2. Place the groups, vehicles and markers the outline names. The names must match letter for letter.
3. Make its [camera paths](#camera-paths). "2 extra" means [the two extra points](#the-two-extra-points).
4. The seconds hold for the distances and speeds given. With others they change.

### Watching one live

Outlines 1 to 3 end in black, as a recording should. To watch one on a hosted map, add two things:

- **The run-once lines** of `cin_first.cs`: the line `$first_started = false;` at the top, and the first three lines
  inside `onCinematicStart()`. Without them the scene starts again when you close the map view.
- **The way back**, at the end of the function named here:

| Outline | Function | Times for the three lines |
|---|---|---|
| 1 | `path3::camera::waypoint2` | 10.5, 10.5, 11 |
| 2 | `path2::camera::waypoint1` | 20.5, 20.5, 21 |
| 3 | `path2::camera::waypoint1` | 24.5, 24.5, 25 |

The three lines, here with the times of outline 1:

```
schedule( "setPlayerCamera();", 10.5 );
schedule( "setWidescreen(False);", 10.5 );
schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 11.0 );
```

## Outline 1: a campaign intro

It follows `cin_HA.cs`, the opening of the Human campaign: a fast flight, a short look from above, then a quiet end
among vehicles that set off. It has three camera paths and lasts about 60 seconds.

### Outline 1: the shots

| Shot | Seconds | Camera | Vehicles | Sound | Fade |
|---|---|---|---|---|---|
| 1 | 0 to 33 | `path1`: low and fast over the ground | group 1 is on its way; group 2 sets off at 9 | music; voices at 9 and 31 | out at 31.5 |
| 2 | 33 to 41 | `path2`: straight ahead, 20 to 100 m up | none needed | voice at 39.5 | in at 33, green out at 39.5 |
| 3 | 41 to 60 | `path3`: slow, 2 to 3 m up | three set off at 51, 52 and 53 | the music ends at 58 | green in at 41, out at 58 |

### Outline 1: what goes on the map

| Group | What is in it |
|---|---|
| `rebelGroup1` | `rebel1`, the leader, and up to three more vehicles |
| `rebelGroup2` | any vehicles that set off during shot 1 |
| `rebelGroup3` | `rebel1`, `rebel2` and `tank1`, near `path3` |
| `rebelPath1` | path markers for group 1 |
| `rebelPath2` | path markers for group 2 |
| `rebelPath3`, `rebelPath4`, `rebelPath5` | path markers for the three vehicles of group 3 |

And three camera paths:

| Path | Points | Speeds, m/s | Distance |
|---|---|---|---|
| `path1` | 4, then 2 extra | 50, 75, 100, 100, 100, 50 | 400, 900 and 1000 m between the four |
| `path2` | 2, then 2 extra | 100 at each | 600 m between the two |
| `path3` | 3, then 2 extra | 2.5, 3.5, 5, 0.000001, 2.5 | 20 and 40 m between the three |

### Outline 1: the script

```
// cin_intro.cs
// Outline of a campaign intro. It follows Dynamix's cin_HA.cs.

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

function onCinematicStart()
{
   setWidescreen(true);
   say( 0, 1, "scene1.wav" );

   // four places in a line, 30 m apart
   newFormation( intro_line, 0,0,0,  0,-30,0,  0,-60,0,  0,-90,0 );

   order( "MissionGroup/rebelGroup1/rebel1", MakeLeader, true );
   order( "MissionGroup/rebelGroup1/rebel1", Speed, High );
   order( "MissionGroup/rebelGroup1", Formation, intro_line );
   order( "MissionGroup/rebelGroup1/rebel1", Guard, "MissionGroup/rebelPath1" );

   focusCamera( splineCamera, path1 );
}

// shot 1, about 9 seconds in
function path1::camera::waypoint2( %this )
{
   say( 0, 2, "cin_ha_01.wav" );
   order( "MissionGroup/rebelGroup2", Guard, "MissionGroup/rebelPath2" );
}

// shot 1, about 31 seconds in
function path1::camera::waypoint4( %this )
{
   say( 0, 2, "cin_ha_02.wav" );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 0.35 );
   schedule( "focusCamera( splineCamera, path2 );", 1.75 );
}

// shot 2
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
}

function path2::camera::waypoint2( %this )
{
   fadeEvent( 0, out, 1.0, 0, 1.0, 0 );
   schedule( "focusCamera( splineCamera, path3 );", 1.5 );
   say( 0, 2, "cin_ha_03.wav" );
}

// shot 3
function path3::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 1.0, 0 );
}

function path3::camera::waypoint2( %this )
{
   $intro_v1 = "MissionGroup/rebelGroup3/rebel1";
   $intro_v2 = "MissionGroup/rebelGroup3/rebel2";
   $intro_v3 = "MissionGroup/rebelGroup3/tank1";
   $intro_p1 = "MissionGroup/rebelPath3";
   $intro_p2 = "MissionGroup/rebelPath4";
   $intro_p3 = "MissionGroup/rebelPath5";

   order( "MissionGroup/rebelGroup3", Speed, Low );
   schedule( "order( $intro_v1, Guard, $intro_p1 );", 1.0 );
   schedule( "order( $intro_v2, Guard, $intro_p2 );", 2.0 );
   schedule( "order( $intro_v3, Guard, $intro_p3 );", 3.0 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 8.0 );
}
```

The scene ends in black and stays there. That is right for a recording. For a live scene see
[Watching one live](#watching-one-live).

<details>
<summary>Evidence and details</summary>

- `cin_HA.cs` itself: `path1` has 14 points and is left at point 10, after 33.9 s; `path2` runs from 33.9 to 42.2 s;
  `path3` begins at 42.2 s, and its last fade starts at 58.2 s [S, and its recording].
- This outline uses fewer points and neutral names. The seconds are calculated.
- Stock scripts add `onMissionPreLoad()` with lines such as `preLoadFile("cin_ha.ted#2.dtb");`. `cin_CE.cs` has none and
  was recorded all the same, so you can leave it out [S].

</details>

## Outline 2: a convoy on the road

Vehicles start, pass a camera at the roadside, and drive away under a flying camera. It puts together three stock
shots: the slow first shot of `cin_CC.cs`, the roadside camera of `cin_HB.cs` and the low flight of `cin_CE.cs`. It
lasts about 45 seconds.

### Outline 2: the shots

| Shot | Seconds | Camera | Vehicles | Sound | Fade |
|---|---|---|---|---|---|
| 1 | 0 to 11.75 | `path1`: nearly still, 3 m up | the convoy stands, and sets off at 3 | music; voice at 4 | out at 11 |
| 2 | 11.75 to 25 | tower camera beside the road | the convoy passes | voice at 14 | in at 12, out at 24 |
| 3 | 25 to 45 | `path2`: low flight along the road | the convoy drives away | voice at 28 | in at 25, out at 43 |

### Outline 2: what goes on the map

- A group `convoy` with `lead`, the first vehicle, and up to three more vehicles.
- A group `roadPath` with a path marker at every bend of the road.
- `path1`: 2 camera points, 20 m apart, at 1 m/s.
- `path2`: 4 camera points, 200 m apart, at 30 m/s, then the 2 extra points. The one ahead gets the speed 0.000001.

The tower camera needs a place on the map in numbers. **To find them, put a path marker where the camera should
stand,** press F2 and copy its position. Two markers in stock `CIN_HE2.mis` stand exactly where its tower cameras are.

### Outline 2: the script

```
// cin_convoy.cs
// Outline: a convoy on the road.
// It follows shots of Dynamix's cin_CC.cs, cin_HB.cs and cin_CE.cs.

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

function onCinematicStart()
{
   setWidescreen(true);
   focusCamera( splineCamera, path1 );
   say( 0, 1, "scene1.wav" );

   $convoy_lead = "MissionGroup/convoy/lead";
   $convoy_road = "MissionGroup/roadPath";

   newFormation( convoy_line, 0,0,0,  0,-30,0,  0,-60,0,  0,-90,0 );

   order( "MissionGroup/convoy/lead", MakeLeader, true );
   order( "MissionGroup/convoy/lead", Speed, Low );
   order( "MissionGroup/convoy", Formation, convoy_line );

   // shot 1
   schedule( "order( $convoy_lead, Guard, $convoy_road );", 3.0 );
   schedule( "say( 0, 2, \"cin_ha_02.wav\" );", 4.0 );
   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 11.0 );

   // shot 2: replace the three numbers with a place beside your road
   schedule( "setTowerCamera( $convoy_lead, -285, 1640, 57.5 );", 11.75 );
   schedule( "fadeEvent( 0, in, 0.5, 0, 0, 0 );", 12.0 );
   schedule( "say( 0, 2, \"cin_ha_03.wav\" );", 14.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 24.0 );

   schedule( "focusCamera( splineCamera, path2 );", 25.1 );
}

// shot 3
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
   schedule( "say( 0, 2, \"cin_hc_02.wav\" );", 3.0 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 18.0 );
}
```

If the convoy is not at the camera in shot 2, change the time in the first `schedule` line, or move the vehicles. A
script cannot see where they are in the picture.

<details>
<summary>Evidence and details</summary>

- `cin_CC.cs`: `path1` has 2 points 19.2 m apart at 1 m/s and is shown for 11.5 s. `cin_HB.cs`: out 0.5 s, the tower
  camera 0.75 s after the fade began, in 0.5 s a quarter second later. `cin_CE.cs`: `path2` flies 3 to 29 m up at 75 to
  55 m/s for 22.7 s [S, and the recordings].
- In these files whole groups follow one group of markers. The line formation with 30 m between vehicles is that of
  `cin_HA.cs` [S].
- `$convoy_lead` stands inside the scheduled text without quotes. The game looks its value up when the line runs.

</details>

## Outline 3: an arrival

Drop pods fall, and the vehicles that came in them walk off. The second shot follows `cin_HC.cs`, the arrival in the
Human campaign. The falling pods follow the missions `HE1.cs` and `HE2.cs`. The scene lasts about 36 seconds.

### Outline 3: the shots

| Shot | Seconds | Camera | Vehicles | Sound | Fade |
|---|---|---|---|---|---|
| 1 | 0 to 12 | `path1`: nearly still, looks at the landing place | pods fall from 0.5, 1.5 and 2.5 | music; voice at 2 | out at 11.5 |
| 2 | 12 to 25 | `path2`: slow, along the landing place | the first sets off at 14.5, the second at 17 | voice at 15 | in at 12, out at 24 |
| 3 | 25 to 36 | fly-by camera on the first vehicle | it walks past | | in at 26, out at 34 |

### Outline 3: what goes on the map

- A group `lander` with `herc1`, `herc2` and `herc3`. Place them where no camera looks. When a pod lands, the game puts
  its Herc at the landing place.
- A group `landing` with three path markers, `spot1` to `spot3`: the landing places.
- Two groups with path markers, `walkPath1` and `walkPath2`.
- `path1`: 2 camera points, 20 m apart, at 1 m/s.
- `path2`: 3 camera points, 40 and 45 m apart, at 5 m/s, then the 2 extra points. The one ahead gets the speed 0.000001.

### Outline 3: the script

```
// cin_arrival.cs
// Outline: an arrival by drop pod.
// It follows Dynamix's HE1.cs, HE2.cs and cin_HC.cs.

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

function onCinematicStart()
{
   setWidescreen(true);
   focusCamera( splineCamera, path1 );
   say( 0, 1, "scene3.wav" );

   $arrive_h1 = "MissionGroup/lander/herc1";
   $arrive_h2 = "MissionGroup/lander/herc2";
   $arrive_p1 = "MissionGroup/walkPath1";
   $arrive_p2 = "MissionGroup/walkPath2";

   order( "MissionGroup/lander", Speed, Low );

   // shot 1: dropPod( landing place, vehicle )
   schedule( "dropPod( \"MissionGroup/landing/spot1\", \"MissionGroup/lander/herc1\" );", 0.5 );
   schedule( "dropPod( \"MissionGroup/landing/spot2\", \"MissionGroup/lander/herc2\" );", 1.5 );
   schedule( "dropPod( \"MissionGroup/landing/spot3\", \"MissionGroup/lander/herc3\" );", 2.5 );

   schedule( "say( 0, 2, \"cin_hc_01.wav\" );", 2.0 );
   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 11.5 );
   schedule( "focusCamera( splineCamera, path2 );", 12.1 );
}

function path2::camera::waypoint1( %this )
{
   // shot 2
   fadeEvent( 0, in, 0.5, 0, 0, 0 );
   schedule( "order( $arrive_h1, Guard, $arrive_p1 );", 2.5 );
   schedule( "order( $arrive_h2, Guard, $arrive_p2 );", 5.0 );
   schedule( "say( 0, 2, \"cin_hc_02.wav\" );", 3.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 12.0 );

   // shot 3
   schedule( "setFlybyCamera( $arrive_h1, -8, 60, 0 );", 13.25 );
   schedule( "fadeEvent( 0, in, 0.5, 0, 0, 0 );", 13.75 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 22.0 );
}
```

How long a pod falls is not in the script. Stock `HE2.cs` gives the vehicles their orders 8 seconds after the first pod.
Watch your pods and move the times. The game draws a falling pod as a ball of fire with a trail.

### Outline 3: with a dropship

Dynamix's landing dropship is a shape with a landing movement built in: `cin_drop.dts`. The editor's list does not show it
at first; the folded part below says how to add it. Place it, name it, and start its movement at the second you want:

```
newObject( cinematicsVol, SimVolume, "cinematic.vol" );

function my_landShip()
{
   playAnimSequence( "MissionGroup/dropships/dropship1", 0.0, 1.0 );
}
```

Then put `schedule( "my_landShip();", 2.0 );` into the shot that shows the ship.

`cin_HB.cs` lands four such ships in this way, 2 to 4 seconds apart, and the vehicles already stand beside them. The
first line stands at the top of the file. Dynamix asks for it in every mission that uses its cinematic shapes.

<details>
<summary>Evidence and details</summary>

- The pod's look: the pictures of `fx_cyPod.dts` [S].
- `dropPod( marker, vehicle );`: `HE2.cs`, `hd2.cs`. `HE1.cs` gives start and landing place in numbers instead, and
  drops five empty pods into its own arrival scene [S]. The vehicle is put at the landing place when the pod lands [E].
- In `cin_HC.cs` and `CIN_HE2.cs` the pods are shapes (`cin_cydrop.dts`) that open with `playAnimSequence()`; nothing
  falls [S]. `cin_HC.cs` sends its two leaders off 2.5 and 5 s into the shot.
- `cin_HB.cs` calls the ships by the editor's numbers. `cin_HB3.cs` uses the name, as here [S]. Numbers can change.
- To add such shapes to the editor's list, the Mission Editor readme says to run `cinematics.cs` in the console [S]:
  `exec("cinematics.cs");`. The American 1.000, 1.003 and 1.004 installs looked at do not have that file; the German disc
  does. Its line for this ship can be typed instead, not tried:
  `ME::RegisterObject( "Cinematic Shapes", "drop", ME::CreateObject, cin_drop, StaticInterior, "cin_drop.dts" );`
- In those installs the shape itself is in `gameObjects.vol`, and `cinematic.vol` holds only sounds [S]. Dynamix's
  readme asks for the line all the same.
- A shape whose animation is switched on in the map with a length of 0.0 seconds ended the server while the map loaded
  [R, 1.000]. Give it a length.

</details>

## Outline 4: a scene inside a mission

The mission goes on while the player watches something for some seconds. Then he gets his cockpit back. It follows
`CA4.cs`, where the artillery arrives in the middle of play. It lasts about 13 seconds.

### Outline 4: the shots

| Shot | Seconds | Camera | Vehicles | Sound | Fade |
|---|---|---|---|---|---|
| in | 0.5 to 1.25 | still the cockpit | all go on | | out at 0.5 |
| 1 | 1.25 to 11.75 | `path1`: slow flight past the truck | the truck has arrived | voice at 5 | in at 1.5, out at 11 |
| back | 11.75 to 13 | the cockpit | | | in at 12 |

`path1` has 4 camera points, 25 m apart, at 5, 4, 3 and 3 m/s, then the 2 extra points.

### Outline 4: the script

This is a part to put into your mission's script, not a whole script:

```
// Outline: a short scene inside a mission. It follows Dynamix's CA4.cs.

$gate_shown = false;

// Call this once, for example from onMissionStart().
function gate_wait()
{
   $gate_truck = getObjectId( "MissionGroup/convoy/truck1" );
   $gate_marker = getObjectId( "MissionGroup/markers/gate" );
   checkDistance( $gate_truck, $gate_marker, 10, "gate_scene", 5 );
}

function gate_scene()
{
   if( $gate_shown == true )
      return;
   $gate_shown = true;

   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 0.5 );
   schedule( "setWidescreen(true);", 1.0 );
   schedule( "focusCamera( splineCamera, path1 );", 1.25 );
   schedule( "cameraLockFocus(true);", 1.30 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 1.5 );
   schedule( "say( 0, 1234, \"GEN_OC01.wav\" );", 5.0 );

   schedule( "gate_sceneEnd();", 11.0 );
}

// give the view back
function gate_sceneEnd()
{
   fadeEvent( 0, out, 0.5, 0, 0, 0 );
   schedule( "cameraLockFocus(false);", 0.5 );
   schedule( "setPlayerCamera();", 0.75 );
   schedule( "setWidescreen(False);", 0.85 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 1.0 );
}
```

`checkDistance()` is a stock function. It looks every 5 seconds whether two things are within 10 m of each other, and if
so it calls `gate_scene()`. It does not stop by itself, so `$gate_shown` is needed.

On the map, `gate` is a path marker in a group `markers`. A fast truck can drive through 10 m between two looks, so let
it stop there or write a larger number.

### Outline 4: three rules

1. **Give everything back:** the camera, the widescreen, the picture, and the keys if you locked them.
2. **Wait until the screen is black** before `setPlayerCamera()`. `CA4.cs` waits a quarter second, `ca0.cs` half a second.
3. **Do not let the way back hang on the camera.** Here it is a scheduled line, not a `waypoint` function. If the
   player opens the map and leaves the scene, the mission should still go on.

The player's vehicle stands on the map all this time, and enemies can shoot at it. For a scene in the middle of a fight,
keep it short.

**If the player's own vehicle has to act, use a stand-in.** While the screen is black, copy it with `cloneVehicle()`, move
the real one far away, and point the camera at the copy (`campaign/haunts/aa0.cs`; Mercurial, ShatteredStar, Grailen;
their mission ends there) [C; not run]. If play goes on, delete the copy and bring the player back (a proposal).

### Outline 4: at the start of a mission

`HE1.cs` and `ca0.cs` show a scene before the player can move. They start it from `onSPClientInit()`, the function the
game calls when a single-player mission is ready. They also lock the keys:

```
lockUserInput(true);       // at the beginning
lockUserInput(false);      // about when the last fade in begins
```

### Outline 4: the shortest form

Often one camera for a few seconds is enough. `HA4.cs` shows its artillery in this form, without a fade:

```
setTowerCamera( "MissionGroup/vehicles/rebels/artillery/art2", -2549, -47, 226.5 );
schedule( "setPlayerCamera();", 4 );
```

<details>
<summary>Evidence and details</summary>

- The times of the opening and of the way back are those of `CA4.cs` [S]. There the way back hangs on the camera's fourth
  point; the fixed time here is the way of `ca0.cs`.
- `checkDistance()` in `missionStdLib.cs` ignores its last number and always waits 5 seconds. `CA4.cs` and some other
  missions have a `checkDistance()` of their own, which uses the number and stops after the call [S].
- `CA4.cs` locks no keys. `HE1.cs` moves the player's vehicle out of the way first, and puts it back before the end [S].
- `HE1.cs` gives the view back while its last fade is still running, so do not copy that part [S].
- That scheduled lines run on when the player leaves the scene is how `schedule()` works; it was not watched in this case.
  What `cameraLockFocus(true)` stops the player from doing is not written anywhere; by its name, it is changing the
  camera.
- `cd1.cs` shows a flight when the mission is won and goes to the debriefing 18 s later, so it gives nothing back [S].

</details>

## An empty shot list

Copy this and fill it in before you write any script.

```
Title:
Shown as:        [ ] recorded   [ ] inside a mission   [ ] on a hosted map
Follows:         (a stock cinematic you like)
Length:          about      seconds
Music:                               (channel 1)

Shot | from - to | camera (path or object) | vehicles and orders | sound, channel | fade in / out
-----+-----------+-------------------------+---------------------+----------------+--------------
 1   |  0  -     |                         |                     |                |
 2   |     -     |                         |                     |                |
 3   |     -     |                         |                     |                |
 4   |     -     |                         |                     |                |
end  |           |                         |                     |                |

Camera paths
name   | points | speed of each point | metres between them | seconds | shot needs
-------+--------+---------------------+---------------------+---------+-----------
path1  |        |                     |                     |         |
path2  |        |                     |                     |         |

Vehicles
group           | leader          | speed           | formation       | path markers
----------------+-----------------+-----------------+-----------------+-------------

Sounds
file            | seconds long    | starts at       | channel
----------------+-----------------+-----------------+--------
```

Check it before you go on:

- Does each camera path last longer than its shot?
- Is each voice over before the next one on its channel?
- Does each fade out have a fade in?
- Does the last shot have an end: black, the cockpit, or the debriefing?
- Does the last camera path have a point to stop at?

## Making a recording

Only a scene for the campaign needs a recording.

**Record it with version 1.000 to 1.003, not with 1.004.** A game recorded on 1.004 does not play back, players
reported, and the program's code agrees. Speedrunners record with 1.003.

1. In the game's options, under General, set Recording to Yes. Set the time to 0 for no limit.
2. Host your cinematic. The game asks whether to record, and for a name.
3. Watch the scene to its end, then leave the game.
4. Look in the `Recordings` folder for `<name>.rec`. If the name was taken, the game added a number.
5. Copy the file into your campaign's own folder.
6. Name it in a script, as below.
7. When you give the campaign away, add the map's ground (its `.ted.vol`) and your own sound files.

| When it plays | Where the line stands | Line |
|---|---|---|
| when a new campaign starts | `campaign.cs`, in the `Campaign` block | `cinematicRec = "cinHA.rec";` |
| after a mission | the mission's script, in its `MissionBriefInfo` block | `endCinematicRec = "cinHB.rec";` |

Expect many takes. One community team wrote in 1999 that it ran its intro 20 times. The times and places change a little
each time you play it.

### Cutting the ends off

The game can skip parts of a recording. Put a script with the recording's name beside it, for example `myintro.cs` for
`myintro.rec`:

```
ffEvent( 10, 2, 20, 3 );
```

This jumps from second 10 to second 20, with a 2-second fade out and a 3-second fade in. To find the seconds, play the
recording and type `ppStart();` in the console. The time is then shown.

<details>
<summary>Evidence and details</summary>

- 1.004: {LKS} Phoenix and Mad Dog^WP^, January 2000; PlagueDog, 2012 [C]; the code [E, 1.004]. Mad Dog^WP^ added that an
  older version can play such a file. The code says no; nobody has it on record as tried.
- The box "WOULD YOU LIKE TO RECORD THIS BATTLE?" came at Create Server and at the start of a campaign mission, and the
  file took the typed name [R, 1.000]. As long as the time is not changed it stops after 10 minutes [R, 1.000].
- How Dynamix started a `cin_*` map to record it is not written anywhere. That hosting is the way is likely:
  dun_Starscaper's tutorial calls the person who records "you, the host" [C].
- The 20 takes: Waddi, "Waddi's Weekly Wrapup", 27 October 1999, about the squad's own campaign [C].
- A third line exists, `preDebriefRec`, in one stock mission (`HB3.cs`): a recording before the debriefing [S]. By the
  code it plays when all objectives are completed [E, 1.000; not run].
- The recording needs the ground beside it, says dun_Starscaper; the script and the `.mis` are added by custom [C].
- `ffEvent()` and `ppStart()`: Dave Scott of Dynamix, "Fun with the recorder" [S]. While the console is closed the keys 0
  to 9 change the speed, 6 is normal.
- A stock mission may also name a film, `endCinematicSmk`. The retail discs do not hold those films [S].

</details>

## Scenes in multiplayer

**Use object cameras and fades there, not camera paths.** One run showed that a server can move a joined player's view
with `setFlybyCamera()`, and give the cockpit back with `setPlayerCamera()`. `focusCamera()` and `setWidescreen()`
act only on the machine that calls them, so on a dedicated server they do nothing for the players [E, 1.004]. A script on the
player's own machine can start a camera path.

- A server's camera takes the view of **every** player, players reported. No known form names one player.
- `onCinematicStart()` is called on a player's own machine, and only the host has your map's script. On a dedicated server
  nothing would start it. Start the scene from something the server sees, such as a destroyed vehicle.
- If the map uses Dynamix's cinematic shapes, write the `cinematic.vol` line from [outline 3](#outline-3-with-a-dropship):
  Dynamix's readme asks for it. The shapes probably load without it, because `gameObjects.vol` holds them; not tried.

A good model is Com. Sentinal's community map `DED_Defend_Alexandria.cs`. When all enemies are destroyed, its function
`cinematic()` shows eleven shots in 95 seconds, all with object cameras, and then the map ends.

<details>
<summary>Evidence and details</summary>

- The run: a retail 1.000 server and one client of the 2021 community version, which prints `V 001.003r` [R].
- Every player's view: Deathrow [M.I.B.], 11 January 2000, and Dolf Kooz [C].
- On a joined client, a map's `onCinematicStart()` does not exist [R, 1.003r].
- What a player sees who joins in the middle of a scene is not known.

</details>

## The commands

In these tables, square brackets mark what you may leave out. `obj` is an object: its path in quotes, or its number.

### Cameras

| Command | What it shows |
|---|---|
| `focusCamera( splineCamera, path1 );` | the camera path whose rep is named `path1` |
| `setFlybyCamera( obj, [x, y, z, [ox, oy, oz]] );` | stands at a spot measured from the object, and turns after it |
| `setTowerCamera( obj, X, Y, Z, [ox, oy, oz] );` | stands at a place on the map, and turns after the object |
| `setOrbitCamera( obj, [distance, azimuth, incidence] );` | looks at the object from outside |
| `setDominantCamera( a, b, [x, y, z] );` | over the shoulder of `a` towards `b` |
| `setCombatCamera( a, b, L or R, angle );` | both on the screen, equally far away |
| `setPlayerCamera();` | the cockpit |
| `cameraLockFocus( true or false );` | on during a scene inside a mission, then off again |

If you leave the numbers out:

| Camera | The game uses |
|---|---|
| fly-by | -6, 40, 2; it looks 5 m above the object's base |
| tower | it looks 5 m above the object's base |
| dominant | 0, -25, 12 |
| orbit | distance 20, incidence 20. Write the azimuth yourself: 0 is behind the object, 180 most likely in front |

For the fly-by camera `y` is ahead of the vehicle and `x` to its side. The three `o` numbers move the point it looks at.

What to know when you choose a camera:

- **Cockpit:** each viewer sees his own HUD layout. It is not in the recording.
- **Below the ground:** only the cockpit camera goes there. The others usually stop at the surface, so tunnels are
  nearly impossible to film.
- **Combat:** the camera looks at the angle only. A ridge can stand between it and the fight. Above about 60 the two
  vehicles tend to leave the picture.
- **Orbit:** the chat box stays, and the viewer can sometimes move the camera.
- **An exploding ship:** film it from below, so that the debris flies past.

### Picture and sound

| Command | What it does |
|---|---|
| `fadeEvent( 0, out or in, seconds, r, g, b );` | fades to a colour, or back from it |
| `setWidescreen( true or false );` | the black bars. The chat box goes away with them |
| `setStarsVisibility( true or false );` | the stars, for a shot in space |
| `setSkyMaterialListTag( IDDML_SKY_MARS_DAY );` | another sky; 0 for none |
| `say( 0, channel, "file.wav" );` | plays a sound to all |
| `say( 0, channel, *IDSTR_..., "file.wav" );` | the same, with a line of text |

### Vehicles and shapes

| Command | What it does |
|---|---|
| `order( leader, MakeLeader, true );` | makes this vehicle its group's leader |
| `order( obj, Speed, Low );` | `Low`, `Medium` or `High` |
| `newFormation( name, 0,0,0, x,y,z, ... );` | a formation: one place for each vehicle, the leader first |
| `order( group, Formation, name );` | the group keeps that formation |
| `order( obj, Guard, markers );` | drives along the markers of a group |
| `order( obj, Attack, target );` | attacks |
| `damageObject( obj, amount );` | hurts a thing at the second you choose |
| `dropPod( marker, obj );` | a pod falls to the marker and brings the vehicle |
| `playAnimSequence( obj, 0, 1 );` | starts a shape's movement: a dropship, a door |
| `setPosition( obj, x, y, z );` | puts a thing somewhere else |
| `forceScope( obj, seconds );` | keeps a far object visible for the camera |

### Inside a mission

| Command | What it does |
|---|---|
| `lockUserInput( true or false );` | takes the player's keys away, and gives them back |
| `squawkEnabled( false or true );` | the squad's radio off and on |
| `forceToDebrief( *IDSTR_MISSION_SUCCESSFUL );` | ends the mission, for a scene at its end. The text is only shown: whether the mission is won, the primary objectives decide |

<details>
<summary>Evidence and details</summary>

- The arguments: the usage texts of the 1.004 program [E] and the stock calls [S]. The camera commands beginning with
  `set` run on the server only [R, 1.000]; a hosted game and a campaign mission have one.
- The numbers used when you leave them out: Dave Scott's mail [S]. It gives the orbit camera's azimuth as 90, "a good
  frontal view", and also says that 0 shows the back. By that rule the front is 180, which stock's own key for the front
  view uses as well. It was not tried.
- No live line in the stock scripts uses `setCombatCamera`. Community scripts use angles of 45 and 60 [C].
- What to know when you choose a camera: dun_Starscaper's *Cinematics Tutorial* [C].
- The stock cinematics write `setFlybyCamera( $HAR, cameraOffset -8, 60, 0 );`. The word before the number is not needed.
  It works only because the number is negative: with a positive one it is a syntax error [S].
- `damageObject()` with 4500 to 25000 kills a Herc in the stock cinematics [S]. How much is enough for a given one is not
  written there.
- `flybyCamera`, `towerCamera` and `combatCamera`, without `set`, are other commands for a player's own keys. Called with
  nothing in the brackets they hung or crashed the game [R, 1.000].

</details>

## Common mistakes

### The picture

| Mistake | Do this |
|---|---|
| the time stands last in `fadeEvent` | it is the third value: `fadeEvent( 0, out, 1.0, 0, 0, 0 );` |
| the camera changes before the screen is black | change it 0.1 to 0.5 s after the fade has ended |
| a fade out and no fade in | write both at once, in the same colour |
| widescreen stays on after the scene | `setWidescreen(False);` on the way back |
| the shot is longer than the path | the camera turns back. Make the path longer or slower |

### The camera path

| Mistake | Do this |
|---|---|
| the script uses the group's name | use the rep's name |
| the rep was named last | name it before the first point |
| two points on one spot | move them apart; to stand still, use the speed 0.000001 |
| a point looks exactly south, heading 180 | turn it to 179.7 |
| one path in two shots | make a second path. Its functions would run again |
| the last path has no point to stop at | the camera goes round, and the scene's lines run again. Use the speed 0.000001 |
| a `waypoint3` function, but the shot ends before point 3 | it never runs, and there is no message. Move its lines to an earlier point |

### The script

| Mistake | Do this |
|---|---|
| `"MissionGroup\convoy"` | inside quotes, write `/` or two backslashes: `"MissionGroup\\convoy"` |
| the number the editor shows is used as a name | use the full path. The number can change |
| a `%local` name inside `schedule` text | it is empty when the line runs. Use a `$global` |
| two voices on one channel at once | the second waits. Give each speaker a channel |
| the scene starts again after the map view | a run-once variable, as in `cin_first.cs` |
| the scene runs while you edit the map | keep only a comment line in the script until the map is done |

Dynamix made some of these too. `cin_CE.cs` ends in a syntax error, and in `cin_HB3.cs` one fade never comes, because
its shot ends first. Run a checker on your script: `cs_lint.py` finds syntax errors, and with your `.mis` also wrong
paths. How to read its messages: [`CS_LINT.md`](CS_LINT.md).

## What is not known

Nothing we have read or run answers these. If you find out, tell others.

**Cameras**

- How the direction and the field of view change between two points: evenly, or gently at the ends.
- How soon a camera path that a script makes can be used. No known script makes one. It worked 40 seconds later in a
  newer build made from 1.004, without a stop at its end: no command that sets a point's speed was found.
- What `smoothCameraPath()` does. Even the author who used it was not sure.
- Whether the functions of a path still run while an object camera has the view.
- What exactly `cameraLockFocus(true)` stops.

**Showing a scene**

- Whether the game fades the first shot in by itself in a cinematic. In a campaign mission it does, 1.5 seconds after the
  start, says a comment of Dynamix.
- What happens when a stock cinematic's map is played live and its script comes to an end.
- What opening the map does to each stock scene.
- Which key ends a recording while it plays.
- How a scene looks to several joined players at once. The map of a dedicated server cannot start a camera path for
  them; a player's own script can.

**Making one**

- How long a pod falls that was dropped with a marker only.
- Whether a map without `exec("multiplayerStdLib.cs");`, as here and in the stock cinematics, hosts without trouble.

## Credits and sources

- **Dynamix:** the twelve `cin_*.cs` with their maps and recordings, the missions named above, the Mission Editor readme,
  Dave Scott's mail on the cameras and his "Fun with the recorder".
- **dun_Starscaper:** the *Cinematics Tutorial* of the dunSiege site, and with ShatteredStar the cinematics of the
  campaigns Post-Prometheus and Ghosts of the Antipode.
- **Hetch, {HM} Sabre, Com. Sentinal [M.I.B.]:** the hosted and multiplayer scenes named above.
- **Deathrow [M.I.B.], Dolf Kooz, mike the goad, {LKS} Phoenix, Mad Dog^WP^, PlagueDog, Waddi:** what they wrote in the
  forums and on their pages.

To read a stock cinematic, open `Campaign\Human\cin_HA.cs` in a text editor. `cin_HC.cs` is a good second one.

## How we know

The letters in the folded parts say how a thing is known:

| Mark | Meaning |
|---|---|
| [S] | it stands in Dynamix's own scripts, maps, recordings or texts |
| [C] | the community's scripts and tutorials say or do it |
| [R, version] | it was seen in the running game, in that version. 1.003r is the community's version of 2021 |
| [E, version] | it was read in the program and not tried |

All twelve stock scripts were read in 1.000 and 1.004: they are the same files. Times in seconds come from the recordings
or were calculated from the maps. The five scripts of this page passed the script checker for 1.000 and 1.004. They were
not run.
