# campaignExtras: a campaign that remembers

For single-player missions of Starsiege (1.000 to 1.004). **Not yet played in the game; tried in a simulation of the
script.**

A library for people who write missions, and a small campaign that shows it. The library gives a mission:

- **a memory:** what you did in one mission changes the next one: its briefing, its enemies, even which mission it is;
- **bonus goals,** also hidden ones that come up when you find them;
- **scouting:** a goal that is lost when an enemy notices you;
- **civilians:** two warnings, then the goal is lost, and with it the mission if you made it a main goal;
- **radio talks as a list,** which stop when the speaker is dead;
- **a debriefing that names what you did.**

The ideas come from Dynamix's other games: EarthSiege 1 and 2, Silent Thunder, and King's Quest: Mask of Eternity.

## The example campaign: Silent Guns

Three missions on maps of the stock Human campaign. **One player,** with or without computer squad mates. It is not for two
people: the game's campaign has one player.

| mission | what you do | what is remembered |
|---|---|---|
| 1. A Quiet Look | Look at an Imperial landing pad and get away. | Did anybody notice you? Did you find the hidden goal? |
| 2. The Road | Stop a convoy with two carriers. | How many carriers were destroyed |
| 3. The Base | Destroy four hangars. Do not hit the townspeople. | |

- **The fork:** nobody noticed you in mission 1, then you get mission 2. Somebody did, then you go straight to mission 3.
- **Mission 3 changes:** each carrier you destroyed leaves two of the four guns without power. The hidden goal keeps a patrol
  of three away.
- **You always go on** when you come back alive from mission 1 or 2, also when the convoy got through.

## The files

| file | what it is | where it goes |
|---|---|---|
| `campaignExtrasLib.cs` | the library | `campaign\Silent Guns\` |
| `campaign\Silent Guns\campaign.cs`, `cpx1.cs`, `cpx2.cs`, `cpx3.cs` | the campaign | `campaign\Silent Guns\` |
| `repath.cs` | tells the game to look for map files in `campaign\Human\` too | the game's main folder |

## Install and play

1. In the game's folder open `campaign` and make a new folder in it: `Silent Guns`.
2. Copy `campaign.cs`, `cpx1.cs`, `cpx2.cs`, `cpx3.cs` and `campaignExtrasLib.cs` into it.
3. Open `campaign\Human`. **Copy** three map files from there into `Silent Guns` and give the copies new names. Do not change
   what is in them, and leave the old ones where they are:

   | copy | new name |
   |---|---|
   | `ha2.mis` | `cpx1.mis` |
   | `ha1.mis` | `cpx2.mis` |
   | `ha4.mis` | `cpx3.mis` |

4. Copy `repath.cs` into the game's main folder, where `Starsiege.exe` is. If there is a `repath.cs` already, keep it: open it in
   Notepad, find the line that begins with `$basePath = ".;` and write `;campaign\\human` before that line's closing quote. The
   game reads the file when it starts, so close the game first.
5. Start the game. Choose NEW GAME, then CAMPAIGN, then Silent Guns.
6. Open BRIEFING first: START is grey until you have.

**The ground does not load?** Look at step 4 first: the file must be in the main folder, and the game started again after that. The
ground files (`.ted.vol`) stay where they are: do not copy or change them.

**To undo it:** delete the folder `Silent Guns` and the `repath.cs` you copied (if you had one of your own, take the added words out
of it again). Nothing of the game was changed. Saved games of this campaign do not load any more after that.

## In a mission of your own

A campaign of your own needs a folder of its own, beside `Silent Guns`:

1. Make a new folder in `campaign`. Copy `campaign.cs` and `campaignExtrasLib.cs` into it.
2. Open the new `campaign.cs` in Notepad. In the line `name` write your campaign's name in place of `Silent Guns`. In the
   line `curMission` write the file name of your first mission, without `.cs`, in place of `cpx1`. Keep the quotes.
3. Put your missions into the same folder. Each is a `.cs` and a `.mis` of the same name. If a `.mis` is a copy of a mission of
   the stock Human campaign, you need `repath.cs` too (step 4 above). It opens the folder of that campaign only.

The first lines of `campaignExtrasLib.cs` list every call. The short form, for a mission with one goal and one bonus:

```
exec("campaignExtrasLib.cs");

// ... your briefing block, named missionData, and missionObjective1 and missionObjective2 ...

function player::onAdd(%this)
{
   $playerNum = %this;
}

function onSPClientInit()
{
   cpx_start($playerNum);
   cpx_goal("gate", 1, "must");
   cpx_goal("truck", 2, "bonus");
}

function vehicle::onDestroyed(%this, %who)
{
   cpx_destroyed(%this, %who);
   if (%this == getObjectId("MissionGroup/truck"))
      cpx_done("truck");
   if (%this == getObjectId("MissionGroup/gateGuard"))
      cpx_win("mission2");
}
```

At the top of `mission2.cs`, below its own `exec` line:

```
if (cpx_recall("truck", 0) == 1)
   $my_brief = "Their truck never came. They are short of shells.";
else
   $my_brief = "Their truck came through.";
```

Then write `longDescRichText = $my_brief;` into the briefing block. Test `cpx_recall()` the same way in `onSPClientInit()` to send
more or fewer enemies.

**Rules**

- **Only a won mission goes on.** After a loss the game offers RETRY and ABORT CAMPAIGN, nothing else. So let a bonus goal decide
  what comes next, never a primary one.
- **In the first mission** write `cpx_forget();` below the `exec` line. It clears what an older campaign has left.
- **Every mission name you give to `cpx_win()`** needs its `.cs` and its `.mis` in the folder.
- **Values are kept when the mission is won,** not before. A try that was lost leaves nothing behind.
- **Names** of goals and of remembered values: letters, digits and `_` only.

### Settings

Change them in your mission, below the `exec` line.

| setting | default | what it does |
|---|---|---|
| `$cpx_reportGoal` | 0 | the number of a spare secondary objective that shows the report's numbers at the end; 0: none |
| `$cpx_goalSound` | `"GEN_OC01.wav"` | the sound when a goal is reached; `""`: none |
| `$cpx_showText` | "New objective. Look at your list." | said when a hidden goal comes up |
| `$cpx_warn[1]`, `$cpx_warn[2]` | two texts | the two warnings about civilians, for each goal |
| `$cpx_warnLost` | "You fired on civilians." | the reason shown when it is over |
| `$cpx_warnRest` | 6 | seconds in which more hits count as the same one |
| `$cpx_lookEvery` | 2 | seconds between two looks at a distance; never less than 0.5 |
| `$cpx_endWait` | 3 | seconds from the end of the mission to the debriefing |
| `$cpx_radio` | 1234 | the sound channel of the radio voice |

### Beside another library

All names here begin with `cpx_`. Functions such as `vehicle::onDestroyed()` exist only once in a mission: if another library needs
the same one, write both libraries' lines into one function. This library does not replace any function of the game.

## What is not known

- Whether the game finds the ground through `repath.cs` in a campaign. Map packs do it so for multiplayer maps. In the one
  test of a home-made campaign that we know of, the ground file lay in the campaign's own folder.
- Whether the debriefing shows a text that was put together at the end. The main numbers are also in the objective "Report", where
  such a text has been seen in the game.
- How a hidden goal, and the "Report" line, look in the list before they come up. The stock missions have such goals too.
- How hard it is to pass the patrols of mission 1 unnoticed, and how hard missions 2 and 3 are.
- Whether the news screen shows the stock campaign's news, as `campaign.cs` asks for.
- What the memory looks like after saving and loading in this campaign. In a test of its own, a value of this kind came back.
- There is no edge of the map in these missions: who drives away is not called back.

Free to use and share; not to be sold.
