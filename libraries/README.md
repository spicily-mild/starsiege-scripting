# Libraries: ready-made games and parts for your server

Twenty-one small collections of scripts for people who host Starsiege. Most bring a finished example map: you copy a few files,
start the game and pick the map. You need not write a script. Players download nothing.

**None of them has been played in the game yet.** Each was read by a second reader and tried in a simulation of
the script. The simulation cannot show how computer vehicles fight, how things look, or whether a game is fun.

Try one on a server of your own before you invite people. What nobody knows yet stands
at the end of each `README.md`, or in the first lines of the library.

## Words used on this page

| Word | Meaning |
|---|---|
| host | whoever runs the game that the others join |
| dedicated server | a server started on its own, with nobody playing at it |
| server file | the script a dedicated server starts with, for example `Server_TDM.cs` |
| library | a file such as `bountyLib.cs`, which one line in a map's script loads |
| computer vehicle | a Herc or tank driven by the computer |
| deathmatch | everybody against everybody, no teams |
| pad | a place on the map that repairs or reloads vehicles |
| scan | the key that reads what another vehicle is (`I` in the standard keys) |
| HUD clock | a clock on the player's screen; there are three places for one |
| pilot number | the number by which a script chooses the driver of a computer vehicle |

## On this page

1. [Which one do I want?](#1-which-one-do-i-want)
2. [What each one is like](#2-what-each-one-is-like)
3. [What you need](#3-what-you-need)
4. [What goes together, and what does not](#4-what-goes-together-and-what-does-not)
5. [Clocks and pilot numbers that are taken](#5-clocks-and-pilot-numbers-that-are-taken)
6. [Changed on 24 December 2026: what to copy again](#6-changed-on-24-december-2026-what-to-copy-again)

## 1. Which one do I want?

### By the number of people

| You are | Look at first | Also good |
|---|---|---|
| one, against the computer | `quickBattle` | `aces`, `bounty`, `rescue`, `respawns`, `warBetweenMaps` |
| one, to learn or practise | `lessons` | `addons` (the practice switch) |
| one, without a server | `campaignExtras`: a single-player campaign | |
| two, on the same side | `rescue`, `quickBattle` | `bringHome` (its map with Cybrids), `aces` |
| two, against each other | `bounty` (the computer fills up) | `baron` (its map with Cybrids), `matchMode`, `ctfExtras`, `siegeRounds` |
| three or four | `bounty`, `smallModes` (carry it off) | `siegeRounds`, `bringHome`, `warBetweenMaps` |
| four to eight | `leader`, `siegeRounds` | `baron`, `matchMode`, `ctfExtras`, `smallModes` |
| a regular group, evening after evening | `warBetweenMaps`, `periods` | `aces`, `records` |

### By the kind of game

| Kind | Take |
|---|---|
| deathmatch | `bounty`, `baron`, `bringHome`, `smallModes`, `aces`, `matchMode`, `horsemen` |
| two teams | `leader`, `siegeRounds`, `matchMode`, `warBetweenMaps` |
| war: two bases with computer squads | `recall` |
| capture the flag | `ctfExtras`, `matchMode`, `lessons` (the flag lesson) |
| all players together against the computer | `quickBattle`, `rescue`, `respawns`, `bringHome`, `aces` (guarded posts), `horsemen` |
| race | `records` |
| any map you already run | `periods`, `addons` |

### By what happens in it

| You want | Take |
|---|---|
| a named person to hunt | `bounty`, `baron` |
| somebody to protect | `leader`, `rescue` |
| something to carry | `smallModes`, `bringHome` |
| a base to attack or to hold | `siegeRounds`, `rescue` (data posts) |
| wave after wave of enemies | `quickBattle` |
| enemies with names, who get better with every kill | `aces` |
| a fair, arranged match with "ready" and "go" | `matchMode` |
| computer vehicles that come back, by pod or by dropship | `respawns` |
| computer squads that drive in formation and get a new leader | `respawns`, `recall` |
| computer pilots who talk, sounds with the death messages | `banter` |
| computer squads that turn back to defend their base | `recall` |
| something that is still there tomorrow | `warBetweenMaps`, `aces`, `records` |

## 2. What each one is like

These are honest guesses from reading the scripts, not from playing.

### Games of players against each other

| Folder | What it is | Our honest opinion |
|---|---|---|
| `bounty/` | You get one name to hunt; the first with five points wins | Probably fun with three to eight. Alone or with two it hangs on the computer pilots, which nobody has watched |
| `baron/` | Whoever destroys somebody first glows and is worth points | One sentence explains it. But a Baron who hides stops the scoring for up to four minutes |
| `bringHome/` | A kill counts only when you reach a pad alive | One more kill or home now is a real choice. With two people it is close to plain deathmatch |
| `smallModes/` | Carry a flag off the map; or be first at five points | Carrying the flag is the better one. Five points means long lonely drives with fewer than four people |
| `leader/` | Each team has a leader and a decoy; destroy the right one | Good from three a side. With two a side the bluff is thin, with one a side it is a duel |
| `siegeRounds/` | Named buildings to destroy in turns; or a siege in two halves | The turns are the safer one, with long drives. The siege is the better story, but rests on two things nobody has seen |
| `warBetweenMaps/` | Blue and Red fight over a line of maps; the front is remembered | A reason to come back tomorrow, if changing the map this way works at all. Each battle is plain team deathmatch |

### Games against the computer, and for one person

| Folder | What it is | Our honest opinion |
|---|---|---|
| `quickBattle/` | Waves of Cybrids that get heavier | Quick to set up, and always something to do. Every wave is the same task, and you cannot lose |
| `rescue/` | Guard a disabled Herc until help comes; or stay at a post while data runs | For two to four who like playing together. Whether a disabled Herc lives long enough is not known |
| `aces/` | Computer pilots with names whose kills are kept | The field is never empty, and names that return give regulars a reason. The map with guarded posts is thin |
| `lessons/` | A map that teaches the flag game, or taking a base | Useful once, for a newcomer alone. The flag lesson is the better of the two |
| `campaignExtras/` | A three-mission campaign that changes with what you did | About half an hour for one person. The changing third mission is the good part; the first is a long drive |

### Parts that go into other maps

| Folder | What it is | Our honest opinion |
|---|---|---|
| `matchMode/` | Practice, "ready", countdown, go; and rounds | Right for people who arrange a match. "Ready" alone is the stronger half; big maps suit the rounds less |
| `ctfExtras/` | Points for helping in capture the flag; base turrets while a team is small | Pleasant, no reason to come by itself. The turrets may be a great help or make every steal deadly |
| `periods/` | The vehicles you may take change from map to map with the war's years | A light theme for a group's evening. Players probably have to rejoin to see the new vehicles |
| `records/` | Best lap or most kills in a row, kept in a file | Worth it for races. The deathmatch record is a small extra |
| `addons/` | A practice switch and "three in a row" lines on every map of a server | Practice is useful from the first minute. Not for matches: its jump is a free escape and repair |
| `respawns/` | Destroyed computer vehicles come back: where they stood, at their team's drop points, by pod, or by a dropship you can shoot down. A group can be a squad with a leader | The ship is a clear target for two or more. In a short visit you may never see it. How well a squad keeps together is not known |
| `banter/` | Computer pilots talk now and then; a sound comes with each death message | Small, and it goes into almost any map. Whether two lines a minute are pleasant, only an evening will show |
| `recall/` | Computer squads less than halfway to the enemy turn back when their base is attacked, then set out again | Could make a war map feel alive, also for one player. Whether the squads really break off a fight and stay together is not known |
| `horsemen/` | Rock's Four Horsemen on maps without bases | For a server that already runs Rock's game. Its places were chosen on paper |

## 3. What you need

- **Your own game or server.** Only the host needs the files. They go into the folder `multiplayer` of the game; each
  `README.md` says it step by step.
- **A copy of one map file.** The example maps use Dynamix's maps. You copy the `.mis` file under a new name and change
  nothing in it. Never copy or change a file that ends in `.ted.vol`.
- **The right teams.** On a dedicated server the server file says which teams may play, once for all its maps. So do not
  mix, on one server, maps for one team with maps for two.
- **No frag limit** (0, or the field left empty). It counts kills, also those of computer vehicles, and would end these games
  too early.

**Some need more:**

| Folder | Needs also |
|---|---|
| `bringHome/` with Cybrids, `leader/` with computer vehicles, the example of `recall/` | `respawnLib.cs` from `respawns/` |
| those three, and `respawns/` | a folder named `Temp` in the game's main folder |
| `periods/` | version 1.004 of the game |
| `records/` for races | the NASHERC Racing Fan Pack, or an M.I.B. Map Pack from number 6 on |
| `horsemen/` | Rock's own `RocksFourHorsemen.zip`, and a dedicated server |
| `campaignExtras/` | copies of three mission files of the Human campaign, and `repath.cs` in the main folder |

**When you host from the game's menu:** restart the game before you pick a stock deathmatch map after one of these. Many of the
maps shut out teams, and the boxes may stay grey.
Do the same after the game's own map `DM_Impact`: in a game you host yourself its meteor showers do not stop on the next map.

## 4. What goes together, and what does not

**On one server, one map after the other,** they do not disturb each other, as long as the teams fit. Two things to know:

- **Give `WAR_Recall` a server of its own,** and the game's own `WAR_Martian_Standoff` too. After them the Kills on the
  scoreboard are wrong on every later map, until the server or your own game is started again.
- **Do not put `DM_Periods` into the list of a server file that forbids vehicles or weapons itself,** such as `Server_TDM.cs`.
  After that map the server's own list is lost until the server is started again. `periods/README.md` says more.

**To go to the next map before the time is up,** type `missionEndConditionMet();` in the console of a dedicated server, not
`loadMission(...)`. Only then does the old map end properly: records are saved, and the final scores are written down.

The rest of this section is about two of them **in the same map**.

**The simple rule:** take one game, and add parts to it. Two games in one map do not fit: both want the scoreboard, and many
want to end the map.

### Fits

These pairs were tried side by side in the simulation:

| Together | Remember |
|---|---|
| `respawns` with `bounty`, `baron`, `bringHome`, `leader` or the siege in two halves | the vehicles that come back bring nothing in `bounty` and `baron` |
| "ready" of `matchMode` with the rotating targets of `siegeRounds` | not with the siege in two halves |
| `matchMode` with `ctfExtras` | load `ctfExtras` directly behind `CTFstdLib.cs` |
| `records` with `respawns` or `warBetweenMaps` | nothing |
| `records` with `periods` | on a dedicated server write the line of `periods` into the server file only, not into the map |
| `bringHome` with `smallModes` | one scoreboard for both: see the first one's `README.md` |
| `banter` with `aces` and `respawns` | in `vehicle::onDestroyed()` the line of `respawns` comes last; in `vehicle::onAdd()` the line of `banter` comes first |
| `recall` with `respawns` and `aces` | give the squads' groups to `rwn_add()` with `""` as their orders, but not to `rwn_squad()`; never give the aces' group to `recall` |

`periods` changes only what may be chosen, so by its script it stands beside any game here.

### Does not fit

| Not together | Why |
|---|---|
| `baron`, `leader`, `smallModes`, capture the flag | each marks a vehicle with a glow; one would take the other's away |
| practice (`addons`) with `matchMode` | shutting down means "back to my mark" in one, "I am ready" in the other |
| practice with `rescue`, `siegeRounds` or any contest | free repairs, and with `rescue` the same clock |
| `warBetweenMaps` with `respawns` | the first forbids a function that the second needs |
| the flag lesson with `ctfExtras` | both replace the same functions of the flag game |
| the leash of `aces` with vehicles that return by ship, at drop points (`"redrop"`) or at a marker | the leash holds them where they arrived |
| the leash of `aces` on a squad of `recall` or of `respawns` | the leash calls each vehicle back to a place of its own |
| `rwn_squad()` of `respawns` on a squad of `recall` | both would lead the same vehicles |
| two that share a HUD clock | see the next section |

**Two libraries that want a line in the same function:** write the function once and put both lines into it, one below the
other. Of two functions with one name the game keeps only the last, and says nothing.

## 5. Clocks and pilot numbers that are taken

### HUD clocks

| Clock | Used by |
|---|---|
| 1 | `leader`, `quickBattle`, `siegeRounds`, `warBetweenMaps`, `rescue` (both games), and the game itself for the flag in capture the flag |
| 2 | `matchMode`, practice (`addons`), `rescue` (both games) |
| 3 | `rescue` (only when three Hercs are down) |

No clock: `aces`, `banter`, `baron`, `bounty`, `bringHome`, `campaignExtras`, `ctfExtras`, `horsemen`, `lessons`, `periods`,
`recall`, `records`, `respawns`, `smallModes`. But a map with `ctfExtras` has the flag clock of the game (1), and a NASHERC race
with `records` has the race's own (1).

### Pilot numbers

| Numbers | Whose |
|---|---|
| 0 and 16 to 24 | Dynamix's own pilots; every script may use them |
| 1 to 15 | never: they read only the campaign roster; on 1.004 the vehicle gets no pilot, on 1.000 the server ends |
| 28 and 29 | the missions of `campaignExtras` |
| 71 to 86 | `aces` |
| 91 | `respawns` |
| 94 | `rescue` |
| 97 | `lessons` |
| 101 to 106 | `bounty` |

For a pilot of your own take a number from 30 to 70: none here uses those.

## 6. Changed on 24 December 2026: what to copy again

This is for you if you took the libraries before 24 December 2026. If you take them for the first time, skip it.

**How to copy again:**

- A library file (a name ending in `Lib.cs`, and `horsemenNavs.cs`) can be replaced as it is. Your settings stand in your
  own map's `.cs`, below its `exec` line, and stay as they are.
- An example map (`DM_Periods.cs`, `TDM_Rescue.cs` and the like) that you changed loses your changes when you copy it again.
  Copy your lines over into the new file.
- The `README.md` files changed too. Most of all the step for a dedicated server: it now says which stock server file to
  copy, to change its lines where they stand, and to delete the other map lines. Read that step again if you run one.

Still true for every file here: none of it has been played in the game yet.

**Change what the game does:**

| Folder | Files | What was wrong, or what is new |
|---|---|---|
| `addons` | `addonsLib.cs` | A kill made in the first seconds after the killer dropped in reached the add-ons before his drop-in did. Now the drop-in comes first. |
| `addons` | `addonPractice.cs` | A player who changes sides now loses his old mark: it lay in the enemy's base. |
| `banter` | `TDM_Banter.cs` | When the host changed the map by typing `loadMission()` in the console, what the old map had started went on. Now it stops. |
| `baron` | `baronLib.cs` | It no longer says "the title is free" when the title was free already. |
| `bringHome` | `DM_BringHome.cs` | It allowed every vehicle and weapon, whatever the server file said. Now the server file decides, as in the game's own map of 1.004. |
| `campaignExtras` | `cpx1.cs`, `cpx3.cs` | Two directions in the texts were wrong (west, east): now north-west and north-east. In mission 3 a hit on the meeting hall in the last seconds now shows in the debriefing. |
| `horsemen` | `horsemenNavs.cs` | It now also finds the copies of a drop point that the map editor leaves without a name. Worked out from the script, not seen in the game. |
| `leader` | `leaderLib.cs` | With more players on a side than the map has drop points (the new setting `$ldr_spots`, 7), the others were put on top of each other. Now they are repaired where they stand. A round no longer starts when only computer vehicles are in the field. |
| `matchMode` | `matchRoundsLib.cs` | In capture the flag no points are counted before the first round. When everybody leaves during a match that `matchReadyLib.cs` started, the server goes back to practice and "ready". Texts: "No opponent is left". |
| `periods` | `periodsLib.cs`, `DM_Periods.cs` | `DM_Periods` can now stand in the list of a dedicated server: then only that map has the periods. Do not put it into the list of a server that forbids something itself, such as `Server_TDM.cs`. A map of your own made from the old `DM_Periods.cs` needs two of its new lines for that: the changed line above `setAllowedItems();`, and `prd_onMissionStart();` as the last line of `onMissionStart()`. |
| `quickBattle` | `quickBattleLib.cs` | When everybody had left a dedicated server, the map's time limit ran on. Now the map ends, and the next who comes finds it anew, or the next map of the server's list, with the whole time limit. Enemies of a wave that ends by time no longer count as a player's kill. |
| `quickBattle` | `TDM_QuickBattle.cs` | The purple pad works again after 90 seconds, as in the game's own `DM_Moonstrike`. |
| `records` | `recordsLib.cs` | A name for a record written once with capitals and once without (`"Lap"`, `"lap"`) was two names. Now it is one. |
| `rescue` | `rescueLib.cs` | Scanning a Herc that was saved already no longer counts it as found again. A new vehicle with the number of an old one now gets its messages. |
| `rescue` | `TDM_Rescue.cs`, `TDM_Data_Posts.cs` | The team board now shows the team's points (a new function `getTeamScore()`). Each map greets players with its own welcome. |
| `respawns` | `respawnLib.cs` | New: the place `"redrop"` (back at the team's drop points) and squads (`rwn_squad()`). Maps written for the old file work with the new one unchanged. A map that sets the next map in mid-game no longer stops the vehicles coming back. The example maps of `bringHome`, `leader` and `recall` load this file too: copy it once for all. |
| `respawns` | `TDM_Respawns.cs`, new `TDM_Squads.cs` | The southern group is now a squad. `TDM_Squads` is a second, smaller example. |
| `siegeRounds` | `siegeHalvesLib.cs` | Two attacks with the same number of buildings were compared by whole seconds. Now by the exact time. |
| `siegeRounds` | `DD_Winter_Targets.cs`, `SIEGE_Martian_Halves.cs` | Each map greets players with its own welcome, not the one for team deathmatch. |
| `lessons` | `TDM_Lesson_Bases.cs` | The same: its own welcome. |
| `warBetweenMaps` | `warBetweenMapsLib.cs` | When everybody left before a battle had begun, the map did not end, and the server's time limit ran on. Now it begins anew for the next who comes. A player who joins after the battle is over is told by the next map. The double point for the smaller side is now only for kills by players, not by computer vehicles. Its head now counts `DM_Fear_in_Isolation` among the stock maps that fit, and leaves out `DM_Impact` in a game hosted from the menu. |

**Only words in the file's head, or one line moved (no need to copy them again):** `acesLib.cs` (what `$ace_every` means), `leashLib.cs`
(two warnings: not for a squad of `respawnLib.cs`, and for Hercs and tanks only), `deathSoundsLib.cs` (where its line goes
in capture the flag), `campaignExtrasLib.cs` (step 5), `recallLib.cs` (step 4), `TDM_BringHome.cs` (one line moved, the
same in play).

Files not named here have not changed.

<details>
<summary>Where these come from</summary>

Each line above rests on the note with the date 2026-12-24 in the head of its file, and on the changes in that file. All
were tried in a simulation of the script, none in the game. That the time limit of a dedicated server runs on while it is
empty was read in the game's program, not seen in play [E]. That a flyer does not obey the leash's order to break
off was read there too, not seen in play [E].

</details>

## Credits

Each folder names the people and games its ideas come from. Free to use and share, not to be sold.
