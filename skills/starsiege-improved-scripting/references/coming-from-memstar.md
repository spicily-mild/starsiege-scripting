# Coming from memstar or Starsiege Nova

**This file is the home of** what a script written for memstar (`mem.dll`) or for Starsiege Nova meets on Improved: what
is there, what is missing, what answers differently. **Not here:** what each command does (`new-commands.md`), the test
for both games (`SKILL.md`, section 2).

Everything here is "built", except `isFunction` (run): no run of a memstar or Nova script on Improved is reported.

## The short answer

- **Text and maths: yes.** Improved has 41 of memstar's commands built in, under the same names, with no `mem.dll`.
- **Drawing on the screen, windows, cursor and most file and mod commands: no.** About 180 of memstar's other commands
  are missing. One mod command is there: `Memstar::addReplacement`.
- **Nova as a whole: no.** A single Nova script works only when it calls none of the missing names.

A script that uses only text commands asks for one of them, and then runs on Improved and under memstar:

```
if ($my_hasText == "")
   $my_hasText = isFunction("String::left");
```

## `mem.dll` is not loaded

When a `mem.dll` lies in the game folder, Improved leaves it alone and prints `SSX: mem.dll found and not loaded`. It
changes fixed places of the old exe, and a rebuilt one has other code there. So the missing names stay missing, even in a
folder with memstar installed. A start switch `-memdll` exists: **do not use it, and do not advise it** as a way to get
the drawing commands. Improved mends many of the faults that memstar mended by itself (`debugging.md`, section 6).

## What is there

- All the `String::` commands, `getWord`, `chr`, `ord`, `sprintf`, `escapeString`.
- `cos`, `sin`, `tan`, `round`, `fmod`, `trunc`, `pow`.
- `isFunction`, `isNumeric`, `int2hex`, `flt2hex`.
- `Memstar::addReplacement(key, file)`, with memstar's keys, so a pack of replacement pictures made for Nova can work. Nova's
  own keys for ground pictures do not. Without a script the folder `mods\Replacements` is read: `player-settings.md`,
  section 3.
- `strcat`, `isFile` and `fov` are the game's own here. Memstar replaces them, Improved does not. The game's `strcat`
  writes into 1,024 bytes without a limit, so long texts that memstar took are not safe.
- **Take every `fov(N);` out of a script that comes from memstar or Nova.** The game's own `fov` never changes the
  view: up to build 54 it ends the game on a server and in the main menu, from build 55 on it does nothing (built).

**These answer differently than under memstar:**

| Call | Memstar | Improved |
|---|---|---|
| `String::convertSpaces` on a text with a space | never ends | works |
| `String::explode` with an empty separator | never ends | 1 piece |
| `String::ends("abab", "ab")` | looks at the first match only: no | `true` |
| `String::insert` with a negative index | writes in front of its text | adds at the front |
| `String::Replace` with an empty search text | fills its text | gives the text unchanged |
| `String::NCompare` with a negative length | compares everything | compares nothing: `0` |
| the longest result | 64 KB | 16 KB |

## What is missing

A call to one of these prints `NAME: Unknown command.` and gives `False`.

- **Drawing:** `glDrawString`, `glRectangle`, `glColor4ub`, `glDrawTexture`, `glSetFont`, `glGetStringDimensions`,
  `glTexEnvi`, `glEnable`, `glRescanTextureDirectory`.
- **The drawing hooks** `ScriptGL::playGui::onPreDraw()` and `onPostDraw()`: nothing calls them.
- **Screen and HUD size:** `HudManager::Multiplier`, `OpenGL::scaleGUI`, `OpenGL::shiftGUI`, `OpenGL::flipScaler`. The
  player has settings for these jobs: `$pref::Hud::Scale`, `$pref::View::WideScreen` (`player-settings.md`, section 2).
- **Window and cursor:** `getWindowSize`, `setWindowPos`, `setCursorPos`.
- **Screen objects:** the `setGuiObject...` and `getGuiObject...` families.
- **Mods and files:** `addReplacementDirectory`, `setVehicleDir`, `getFileSize`, `getSHA1`,
  `getDirectory`, `stripFilePath`, `getTerrainGridFile`.
- **Other:** `isCampaign`, `quitGame`, `client::sendKeyInput`, `Memstar::version`, `memstar::dumpaddons`.

This list holds the ones scripts use most, not all, as of December 2026. A later build may add some: `isFunction()`
answers. For any other name, look in `new-commands.md` and in the `.cs`
skill's `command-index.md`: a name in neither is not on Improved.

**There is no other way to draw freely on the HUD.** A script that shows text uses what the stock game has (`.cs` skill,
`commands.md`, sections 1 and 10).

## `memstar::dumpaddons()` as a test

Some scripts ask "is memstar here" with `if (memstar::dumpaddons())`. On Improved the answer is `False`, and the guarded
part does nothing. That is right when the part draws. When it only works on text, ask `isFunction("String::left")`
instead.

## Nova scripts

About 20 of the commands Nova's scripts (PlagueDog) call are there: the text and maths ones, `isFunction` and
`isNumeric`. About 100 more are missing, the drawing and mod commands above first of all.

- Names that begin with `Nova::` or `Net::` belong to Nova's own scripts or its `mem.dll`, not to the game.
- **`Nova_Lib.cs` hides three commands.** It defines its own `String::Char` (counts from 1, not 0), `String::Len` and
  `String::getSubStr` (fills a piece that is too long with spaces). Where that file is loaded, those answer.

## How to bring a script over

1. Run the checker with `--exe improved` (`SKILL.md`, section 9). Every `unknown-call` it still reports is a name
   Improved lacks.
2. If one of them draws or changes the window, stop: that part does not work on Improved. Say so.
3. Replace a `memstar::dumpaddons()` test as above.
4. Look for own functions named `sin`, `cos`, `round` or `String::Char` (`new-commands.md`, sections 1 and 3).
