# Banter and death sounds: a livelier server

**Not yet played in the game; tried in a simulation of the script.**

Two small libraries for your map. Use one of them or both.

- **`banterLib.cs`**: computer pilots talk now and then, as your squad mates do in the campaign.
- **`deathSoundsLib.cs`**: a sound comes with the death message, and it tells who won.

## What the players see and hear

Lines in the chat, most with a voice:

- `Olympian: I could use a smoke.` Nothing is going on.
- `Goad: Alert/alert/alert.` The pilot has seen an enemy.
- `Minotaur: I'm hit!` The first hit of a fight.
- `Emancipator: There's too many of them.` A mate was lost (team play only).
- `Shepherd: Target executed.` The pilot has won.

Human vehicles speak like humans, Cybrids like Cybrids. No line comes twice in a row. You get the lines of pilots within
600 metres of you, and all pilots together say two lines a minute at most.

With a death message comes one sound:

| What happened | You hear, for example |
|---|---|
| a human vehicle won | "Target destroyed." |
| a Cybrid won | "Target executed." |
| somebody shot the own side | "Shoot them, not me!" |
| nobody did it: a fall, a crash | a cry, or "Crash and burn." |

The death message itself stays as it is.

## What you need

- Your own server, dedicated or hosted with Create Game, version 1.004 or 1.000.
- Players need no files. All voices are in `Taunts.vol`, which every game has: they are the voices of the quick chat.
- For the talk: a map with computer vehicles. For the death sounds any map will do.
- One player is enough for the example `TDM_Banter`. `DM_DeathSounds` wants two.

## Files

| File | What it is |
|---|---|
| `banterLib.cs` | the talk |
| `deathSoundsLib.cs` | the death sounds |
| `TDM_Banter.cs` | example with both: you and three computer wingmen against three Cybrids |
| `DM_DeathSounds.cs` | example: a plain deathmatch with the death sounds alone |

All go into the folder `multiplayer` of the game.

## Try an example

1. Copy the four `.cs` files into `multiplayer`.
2. In the same folder make two copies of stock map files under new names. Change nothing in them, and do not touch any
   file that ends in `.ted.vol`.
   - `DM_Cold_Titan_Night.mis` becomes `TDM_Banter.mis`
   - `DM_Sacrifice_to_Bast.mis` becomes `DM_DeathSounds.mis`
3. **Hosting from the game's menu:** go back to the main menu, then Multiplayer, Create Game, and pick the map. Choose
   team play for `TDM_Banter`, deathmatch for `DM_DeathSounds`.
4. **On a dedicated server** (a server on its own, started with a server file) make a server file for the map. The server
   files lie in the game's main folder, where `Starsiege.exe` is.
   - Make a copy of `Server_TDM_ALL.cs` and name it `Server_Banter.cs`. Open the copy in Notepad.
   - Change these lines where they stand. Do not write them a second time, because a later line wins:

     ```
     $server::TeamPlay = true;
     $server::AllowTeamRed = false;
     $server::AllowTeamYellow = true;
     $server::AllowTeamBlue = false;
     $server::AllowTeamPurple = false;
     $MissionCycling::Stage0 = "TDM_Banter";
     ```

   - Delete the other lines that begin with `$MissionCycling::Stage`.
   - Start the server with `Starsiege.exe -s Server_Banter.cs`.

   `DM_DeathSounds` needs a server file of its own, because team play is set once for the whole server. Make a copy of
   `Server_DM_ALL.cs` and name it `Server_DeathSounds.cs`. Change its first map to
   `$MissionCycling::Stage0 = "DM_DeathSounds";` and delete the other lines that begin with `$MissionCycling::Stage`. The
   rest of that file is right. Start the server with `Starsiege.exe -s Server_DeathSounds.cs`.
5. Drop in. In `TDM_Banter` drive south-west, to where your wingmen go. Do not shoot them: the game's own rule destroys
   your vehicle the first time you destroy one of your side, and throws you off the server the second time.
6. **Before you host another map from the game's menu,** restart the game. `TDM_Banter` shuts out every team but Yellow, and
   the stock `DM_` maps do not open them again on the Create Game screen (read in the scripts, not tried in the game).

## Settings

Write the line into your map **after** the `exec` of the library.

| Setting | Standard | What it does |
|---|---|---|
| `$bnr_perMinute` | 2 | lines a minute at most, all pilots together. 0 is silence |
| `$bnr_idle` | 90 | about so many seconds from one idle line to the next |
| `$bnr_near` | 600 | metres: who is farther from the pilot does not get the line |
| `$bnr_ownSide` | false | `true`: in team play you get only the lines of your own side |
| `$bnr_dsWho` | "near" | who hears a death sound: `"near"`, `"both"` (only the two concerned) or `"all"` |
| `$bnr_dsNear` | 1000 | metres, for `"near"` |
| `$bnr_dsPause` | 4 | seconds: a death that follows sooner gets no sound |

**Lines of your own**, also after the `exec`:

```
bnr_line("human", "idle", "Anyone got a map?", "");
bnr_deathWav("human", "M11_murdered.WAV");
```

- First `"human"` or `"cybrid"`, then when: `"idle"`, `"see"`, `"hit"`, `"mate"` or `"kill"`. Then the text, then the name of
  a sound file, or `""` for none.
- For a death sound: `"human"`, `"cybrid"`, `"ownSide"`, `"alone"` or `"cybridAlone"`, then the sound file.
- The file `quickchat.cs` in the game's folder `scripts` ends with a list of all these sounds and what they say.
- A line that enemies hear also tells them that a pilot is near. If you do not want that, set `$bnr_ownSide = true;`.

## Death sounds in your own map

Your map's `.cs` file starts, as every stock deathmatch map's, with `exec("multiplayerStdLib.cs");` and `exec("DMstdLib.cs");`.

1. Below those two write `exec("deathSoundsLib.cs");`.
2. Copy the function `vehicle::onDestroyed()` from `DM_DeathSounds.cs` into your map. **Has your map such a function
   already?** Then keep yours, and put `bnr_deathSound(%destroyed, %destroyer);` right below the lines that say the death
   message. Does your function call `antiTeamKill()` before that message? Then put the line above the `if` that belongs to
   that call, not inside its brackets.

That is all. In a Capture the Flag map copy the function from `CTFstdLib.cs` and put the line right above
`// enforce the rules`: there the rules come before the death message. That use was tried in a simulation only.

## Talk in your own map

These steps are for deathmatch and team deathmatch maps. For Capture the Flag see below the list.

1. Below the two stock lines write `exec("banterLib.cs");`.
2. In `onMissionStart()` write `bnr_start();`.
3. In `onMissionEnd()` write `logStandardMissionEnd();` (what the stock function does) and `bnr_stop();`.
4. Copy these functions from `TDM_Banter.cs` into your map: `vehicle::onAdd()`, `vehicle::onTargeted()`,
   `vehicle::onAttacked()` and `vehicle::onDestroyed()`. Take out of the last one the lines with `bnrmap_`, and the line with
   `bnr_deathSound` if you do not use the death sounds. **Has your map such a function already?** Keep yours and add only
   our line, the one that starts with `bnr_`.
5. In `vehicle::onAdd()` our line stands **first**. In a deathmatch the stock lines leave the function when the vehicle is a
   computer's, and a line below them would never be reached.

**In a Capture the Flag map** the functions of `CTFstdLib.cs` must stay, or the flags stop working. Copy `vehicle::onAdd()` and
`vehicle::onDestroyed()` from that file, not from ours, and add our lines. The other two, `vehicle::onTargeted()` and
`vehicle::onAttacked()`, take from `TDM_Banter.cs`: `CTFstdLib.cs` has none. If you write an `onMissionStart()`, its first line
is `initGlobalVars();`. That use was tried in a simulation only.

**Nobody talks?** Look for these: a player must be within 600 metres. The map needs `bnr_start();` and all four functions.
And the first line comes at least ten seconds after the start.

**Beside another library** (`acesLib.cs` and `respawnLib.cs` were tried with both): each writes its own line into the same
function. In `vehicle::onDestroyed()` put the line of `respawnLib.cs` last. No clock on the screen, no scoreboard column
and no pilot number is used.

## Undo it

Delete the files you put into `multiplayer`, the two copied `.mis` files and your server files. No file of the game was changed.

## Good to know

- The talk has a chat channel of its own, so it never holds up or cuts off a voice line of a player. But a server's script
  cannot see when players chat, so a line can come at the same moment. That is why there are few of them.
- With both libraries, a pilot who has just won writes a line but does not speak it: the death sound was the voice.
- With nobody near, or nobody on the server, nothing is said.
- The game's quick chat has rough words. We left out the worst, but "Call a damn tow truck!" is in the list of death sounds.
- Version 1.004 of the game stops with an error when a script asks for a death message and the texts are not loaded (read in
  the game's code). `deathSoundsLib.cs` looks for them when the map loads, and loads them if they are gone.
- The campaign's squad mates have voices of their own. Those files are not open in a multiplayer game, so they are not used here.

## What is not known

- Everything about how it feels: whether two lines a minute are too many or too few.
- Whether a voice is heard over the explosion in the same moment.
- Whether a computer pilot takes a target so often in a big fight that other lines get no turn.

## Credits

Rock's *Turkey Shoot* has the first form of this: a computer "Farmer" who talks when idle, when attacking and when winning.
Com. Sentinal [M.I.B.] gave each vehicle its own voice in *TDM AI Warfare*, and Gen. Raven [M.I.B.] the cry of the
destroyed pilot. The voices and most of the texts are Dynamix's. Free to use and share, not to be sold.
