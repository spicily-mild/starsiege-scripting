# The settings of one player: picture, keys, sound

**This file is the home of** the settings that act on one player's own machine on Starsiege Improved. **Not here:** what a
server or a map sets (`variables.md`), night vision and flyers as a host allows them (`new-content.md`), the settings of
the stock game (the `.cs` skill, `script-kinds.md`, section 4).

Contents: 1 How to set and keep them · 2 Screen and window · 3 Pictures of your own · 4 Distance, ground, shadows, sky · 5
Keys, gamepad, flyer, night vision · 6 Music and sound · 7 Joining, recording, pausing · 8 The Direct3D 11 library · 9 The
old look · 10 For measuring only · 11 Not known

**None of this concerns a server, and nothing is sent to one.** Stock ignores the new names.

## 1. How to set and keep them

- **Try it:** type the line in the console, in the main menu, before a mission loads. Many settings are read only when the
  picture is made or a mission loads. If nothing changes, restart the game.
- **Keep it:** leave with Quit in the main menu. The game then writes all `$pref::` values into `defaultPrefs.cs`. Closing the
  window does not save them. Or put the lines into `autoexec.cs`, below the line that runs `defaultPrefs.cs`.
- **A saved value wins over the default,** also over a better default of a newer build. To go back to the defaults, close
  the game and delete the lines from `defaultPrefs.cs`.
- **A misspelt name gives no error.**
- **Never set them in a map script.** They do not reach the players who join, and in a game somebody hosts they change
  and save his settings.

"Played" below is said of the default value. Hardly any setting was tried by a person at its other value.

## 2. Screen and window

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::Display::Borderless` | true | false | played, build 40 on |
| `$pref::Display::WindowedWidth` | 0 | | built |
| `$pref::Display::WindowedHeight` | 0 | | built |
| `$pref::View::WideScreen` | 1 | 0 | played |
| `$pref::Hud::Scale` | 1 | 1 | built |
| `$pref::Hud::RadarBuildings` | 1 | 0 | run, build 54 on |
| `$pref::OpenGL::applyVSync` | true | false | played |
| `$pref::maxFrameRate` | 0 | 0 | built |
| `$pref::Display::HoldFullscreen` | true | false | built |
| `$pref::Display::NoSoftwareSwap` | true | false | built |
| `$pref::Display::KeepOnDeactivate` | true | false | built |
| `$pref::Display::ModeCache` | true | false | built |
| `$pref::Menu::EnumCache` | true | false | run |
| `$pref::Software::SpanGuard` | true | false | built |

- **`Borderless`** (with OpenGL): full screen is a window without a frame, at the size of the desktop. Alt+Enter changes
  between it and a window with a title bar. For stock's full screen set `Borderless`, `HoldFullscreen`, `NoSoftwareSwap`,
  `KeepOnDeactivate` and `ModeCache` to `false` (built).
- **`WindowedWidth`, `WindowedHeight`:** the size of that window in pixels; 0 is three quarters of the monitor.
- **`WideScreen`:** a wide screen shows more at the sides. 0.5 is half of the effect.
- **`Hud::Scale`:** 1 to 4 makes the cockpit display larger, 0 chooses by the screen. The aim reticle and the menus stay.
- **`Hud::RadarBuildings`:** the radar shows each building as a thin light blue outline, the true shape of the ground it
  covers. Only you see it, on a stock server too.
- **`applyVSync`:** the option "Sync with monitor refresh" works on OpenGL too.
- **`maxFrameRate`:** the most pictures a second; below 30 counts as 30. In a game you host it slows the server part too.
- **On a scaled Windows desktop** the size is exact (played, on an older build).
- The game's own window should take mouse and keys without DxWnd or `mem.dll` (run). Keep those for a stock game.

**For a client script that works with the display,** with `Borderless` on:

- **A resolution set by a script gives the desktop's size.** Do not build a menu that counts on 640x480.
- `isFullscreenMode(simCanvas)` says yes in the frameless full screen and no in the window. Test it with `if`.
- `setFullscreenMode(simCanvas, false);` gives the window on the same OpenGL device.
- The Options screen and `listDevices` show one resolution, the desktop's.

## 3. Pictures of your own

A picture in the folder `replace` is drawn in place of the game's, under OpenGL. Only you see it. Built: no run with a
replaced picture on the screen is on record.

```text
Starsiege\
   replace\
      basl_tr.png          in place of basl_tr.bmp, the Terran skin of the Basilisk
   mods\
      Replacements\        subfolders are searched here too
```

- PNG (not interlaced), TGA or DDS (DXT1, DXT3, DXT5 or uncompressed). No `.zip` packs.
- Width and height are each a power of two: 256, 512, 1024, 2048.
- An original with more than 256 dots on a side cannot be replaced.
- A replaced ground picture shows only close by.

**After a change** type these; the console names each replaced picture with its key:

```
$pref::OpenGL::ReplaceLog = true;
flushTextureCache();
```

**Packs made for Nova** name their pictures by key. That command works here (built); key and file are made up:

```
Memstar::addReplacement("1a2b3c4d", "my_wall.dds");
```

| Variable | Default | Means |
|---|---|---|
| `$pref::OpenGL::Replace` | true | the folders are used |
| `$pref::OpenGL::ReplaceMaxSize` | 2048 | a larger picture is made smaller |
| `$pref::OpenGL::ReplaceRescanOnGui` | false | true: look for new pictures at every change of menu |

## 4. Distance, ground, shadows, sky

**What people ask for most:**

| You want | Line |
|---|---|
| to see less far, for speed | `$pref::Visibility::Scale = 1;` |
| finer or coarser vehicles far away | `$pref::Shape::DetailScale`, 4 by default |
| cheaper shadows | `$pref::shadowRes = 64;` or `$pref::shadowBudget = 1;` |
| no glare of the sun | `$pref::lensFlare = false;` |
| no white patches in the ground, after another value was set | `$pref::terrainDetail = 0;`, the default |

**Distance and detail**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::Visibility::Scale` | 1.5 | 1 | run |
| `$pref::Visibility::FogScale` | 1 | 1 | run |
| `$pref::vehicleDrawDistance` | 3000 | 0 | run |
| `$pref::Shape::DetailScale` | 4 | 1 | run |
| `$pref::Shape::DetailByResolution` | true | false | run |
| `$pref::Interior::DetailScale` | 4 | 1 | built |
| `$pref::Vehicle::AnimateDrawnDetail` | true | false | run |

- `Visibility::Scale` multiplies the view of the map. The scenery slider still caps it.
- `vehicleDrawDistance`: metres. The server has to report vehicles that far too: a stock server does so to 1,200.

**The ground, on OpenGL**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::OpenGL::gridTerrain` | true | false | played |
| `$pref::Terrain::FullResDist` | 500 | 0 | played |
| `$pref::Terrain::SplitNearest` | true | false | played |
| `$pref::Terrain::NoMorph` | false | false | built |
| `$pref::Terrain::FullResShareTex` | true | | played |
| `$pref::Terrain::FullResMaxSquares` | 0 | | built |
| `$pref::Terrain::FullRes` | 0 | 0 | built |
| `$pref::terrainSoftwareGrid` | true | | played |
| `$pref::terrainDetail` | 0 | 0 | played |
| `$pref::orthoTerrainDetail` | 32 | 0 | built |

- `gridTerrain = false` alone gives stock's way of drawing the ground.
- `FullResDist`: within so many metres the ground has its true height, so vehicles do not seem to float.
- `terrainDetail`: 0 is the map's own value. A larger number is coarser and faster, on every map.

**Textures and speed**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::OpenGL::TrueColor` | true | false | played |
| `$pref::OpenGL::FastConvert` | true | false | played |
| `$pref::OpenGL::TexCacheClassic` | false | true | played |
| `$pref::OpenGL::TexCacheMB` | 512 | | played |
| `$pref::OpenGL::LightmapRecycle` | true | false | played |
| `$pref::OpenGL::HandleCache` | 16384 | 2048 | played |
| `$pref::OpenGL::EdgeClampAny` | true | false | run |
| `$pref::OpenGL::NoBatch` | false | true | run |
| `$pref::OpenGL::NoSort` | false | true | run |
| `$pref::OpenGL::NoFinish` | true | false | run |
| `$pref::OpenGL::NoMultitexture` | false | false | run |

- Names that begin with `No`: `true` means "off".
- Leave `NoMultitexture` alone: with `true` a missing texture can still crash the game.
- `TexCacheMB` is 16 to 2048. The texture store and `HandleCache` are read at the start of the game.

**Shadows**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::shadowClassic` | false | true | played |
| `$pref::shadowRes` | 256 | 64 | played |
| `$pref::shadowBudget` | 3 | 0 | played |
| `$pref::shadowBigVehicles` | true | false | played |

`shadowClassic = true` with `shadowRes = 64` brings back most of the stock rules. `shadowBudget` is the milliseconds spent on
new shadows in each picture. Eighteen finer ones exist, all built; their names and defaults stand in
`scripts/improved_names.csv` (search `shadow`).

**Sky, weather, dust**

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::Render::TranslucentSort` | true | false | run |
| `$pref::OpenGL::NoHazeBeforeAlpha` | false | true | run |
| `$pref::skySegments` | 8 | 1 | run |
| `$pref::lensFlareAspect` | true | false | run |
| `$pref::lensFlare` | true | true | built |
| `$pref::Weather::GroundStop` | true | false | run |
| `$pref::Weather::SoftFlakes` | true | false | run |
| `$Weather::RayBudget` | 128 | | run |
| `$pref::Fx::DebrisScale` | 1 | 1 | built |
| `$pref::Fx::DebrisLifeScale` | 1 | 1 | built |
| `$pref::Fx::DustPoolMax` | 50 | 50 | built |
| `$pref::Fx::DustDistance` | 1500 | 1500 | built |

## 5. Keys, gamepad, flyer, night vision

**Actions the key screen offers and stock lacks,** with no key bound:

| Action | Does | Sure |
|---|---|---|
| automatic target, category Vehicle (`IDACTION_AUTOTARGET`) | the Advanced computer's own choice of the next enemy, on or off; `$pref::autoTarget` | run |
| projectile camera, category General | press it, then fire: the view rides behind your missile | run |

**A key for night vision,** at the very end of the key map file:

```text
editActionMap( gameActions );
bindCommand( keyboard0, make, "f9", TO, "nightVision();" );
```

**Do not give such a key map to stock players:** a row with `bindCommand` can crash the stock game when its key screen
opens. `$pref::NightVision::gain`, 1 to 8 and 1.5 by default, is the strength (run).

**Ctrl-E and Ctrl-F** in `gameActions` can be your own, as long as the console is not enabled (built). A key map for others
avoids both.

**Flying by hand** acts only on a server that allows it (`new-content.md`, section 3):

| Variable | Default | Means | Sure |
|---|---|---|---|
| `$pref::flyerAutoLevel` | 1 | levels when you let go; 0: the tilt stays | run |
| `$pref::flyerTiltLimit` | 45 | the most tilt in degrees, 15 at least; 0: no limit | run |
| `$pref::flyerKeys` | 1 | W and X pitch, A and D roll, where your key map has none | run |
| `$pref::flyerMouseFlies` | 0 | 1: the mouse tilts; 2: twice as quick | built |

**An Xbox controller** is read directly (built; no test with a real one is on record). It can be plugged in while the game
runs. All old names stay, and four are new:

| Name | Input |
|---|---|
| `button0` to `button9` | A, B, X, Y, LB, RB, Back, Start, left stick, right stick |
| `xaxis`, `yaxis`, `rxaxis`, `ryaxis` | left stick, right stick |
| `upov`, `dpov`, `lpov`, `rpov` | the cross |
| `zaxis` | both triggers together, as before |
| **`slider0`, `slider1`** | left, right trigger as an axis |
| **`button10`, `button11`** | left, right trigger as a button |

Fire on the right trigger, in a key map:

```text
editActionMap( Herc );
bindAction( joystick0, make,  button11, TO, IDACTION_FIRE, 1 );
bindAction( joystick0, break, button11, TO, IDACTION_FIRE, 0 );
```

- **One key map can serve both games:** stock loads the new names, and there they never send anything (built).
- To bind a trigger as an axis on the key screen, set `$pref::Input::XInputTriggerButtons = false;` first.
- `listInputDevices();` prints what the game found. Do not bind to a name that ends in `-dinput`.
- `$pref::Input::XInput = false;` gives the stock way.

## 6. Music and sound

**Music without a CD** (run, build 40 on). The game plays `Music\Track02.ogg` to `Track18.ogg` from its folder, also when a
CD is in the drive. The number is the CD track.

- **A map script needs no change:** `cdAudioCycle("Gnash", "Cloudburst");` picks the tracks. Every player hears his own files.
- `.ogg` goes first, then `.mp3` and `.wav`; `.flac` only where Windows can play it. Only `.ogg` was started in a run.
- A file that is refused is named in `console.log`: search for `Music:`.
- A track that ends while a map loads: the next one starts after the load.
- `$pref::Music::FromFiles = false;` plays from the CD only.

**More sounds at once:** `$pref::Sound::maxBuffers`, 64 by default, 128 at most, 16 like stock (run).

## 7. Joining, recording, pausing

| Variable | Default | Like stock | Sure |
|---|---|---|---|
| `$pref::Browser::fastRefresh` | true | false | built |
| `$pref::Browser::maxPings` | 64 | | built |
| `$pref::Browser::maxRequests` | 32 | | built |
| `$pref::PauseOnFocusLoss` | true | false | built |
| `$pref::Options::CheckOnFocusLost` | true | false | built |
| `$pref::Client::Preload` | false | false | built |
| `$playRecordingVersion` | 0 | | built |

- **`fastRefresh`:** the server list asks each server for its details as soon as it has answered.
- **All masters are asked:** every filled `$Inet::Master1` to `$Inet::Master127`. Each is written
  `"IP:name-or-number:29000"`, with `IP:` in front. Leave no number out (built).
- **`PauseOnFocusLoss`:** Alt+Tab out of a campaign mission opens the pause screen. Never in multiplayer.
- **`Preload`:** `true` before joining loads explosions and debris at the start of a mission.
- **Recordings:** `record("name");` as on stock, before joining. A stock game cannot play a recording made on Improved on a
  1.004 server. For a file that **stock** 1.004 recorded on a 1.004 server:

  ```
  $playRecordingVersion = 4;
  playDemo("recordings\\mygame.rec");
  $playRecordingVersion = 0;           // or it counts for every later file
  ```

- **A copied game folder** can carry its registry values in a text file `Starsiege.reg` beside the game (built):

  ```text
  REGEDIT4

  [HKEY_LOCAL_MACHINE\SOFTWARE\Dynamix\Starsiege]
  "InstallType"="Full"
  ```

## 8. The Direct3D 11 library

Improved comes with an `opengl32.dll` of its own, which draws the game through Direct3D 11: smooth edges, sharper ground,
glow (played for many hours, on one AMD card). Take the file out of the folder to use the driver's OpenGL again. It does
not start under Wine on Linux.

Its settings stand in the text file `d3d11gl.cfg` in the game folder. It is no script: no `$`, no `;`, no spaces. A line left
out means the default. A picture close to plain OpenGL:

```text
msaa=1
aniso=1
trilinear=0
maglinear=0
mipbias=0
automip=0
bloom=0
a2c=0
cas=0
```

The defaults are `msaa=4`, `aniso=16`, `mipbias=-0.5`, `bloom=1` with `bloomstrength=0.3`, `cas=0.3` (sharpening, 0 to 1),
`gamma=1`, `brightness=0`, `contrast=1`.

If the wait room's menu turns white on a build before 50, `bloom=0` and `cas=0` avoid it.

## 9. The old look

One file with the look of stock 1.004. Save it as `oldlook.cs` in the game folder and type `exec("oldlook.cs");` in the main
menu. Built, not played; what only makes the game faster stays on.

```
// oldlook.cs: run it before a mission loads
$pref::OpenGL::gridTerrain = false;
$pref::orthoTerrainDetail = 0;
$pref::OpenGL::TrueColor = false;
$pref::OpenGL::Replace = false;
$pref::OpenGL::EdgeClampAny = false;
$pref::Interior::DetailScale = 1;
$pref::Shape::DetailScale = 1;
$pref::Shape::DetailByResolution = false;
$pref::Vehicle::AnimateDrawnDetail = false;
$pref::Visibility::Scale = 1;
$pref::vehicleDrawDistance = 0;
$pref::shadowClassic = true;
$pref::shadowRes = 64;
$pref::Render::TranslucentSort = false;
$pref::OpenGL::NoHazeBeforeAlpha = true;
$pref::skySegments = 1;
$pref::lensFlareAspect = false;
$pref::Weather::GroundStop = false;
$pref::Weather::SoftFlakes = false;
$pref::View::WideScreen = 0;
$pref::Hud::RadarBuildings = 0;
echo("Old look of 1.004 is set.");
```

## 10. For measuring only

- **On by default,** log lines only: `$pref::OpenGL::TexLog`, `$pref::Render::CpuStats`, `$pref::Menu::Time`,
  `$pref::Display::Log`, `$pref::shadowStat`. Set them to `false` for a shorter log.
- **`$pref::Log::HitchMs = 50;`** names each picture that took 50 ms or longer, and what was loaded in it. Set it back to 0:
  it is saved.
- **`$pref::Menu::Time`** also gives the milliseconds of your own `<screen>::onOpen` and `<screen>::onClose` functions.
- Results to read with `echo()`: `$OpenGL::MTPolys`, `$OpenGL::MTDraws`, `$OpenGL::Replaced`.

## 11. Not known

- Other makers' graphics cards with the Direct3D 11 library.
- How the picture settings look at values other than the defaults.
