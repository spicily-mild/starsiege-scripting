# Kinds of script: skeletons, settings files and stock helpers

**Home of:** what each kind of script must contain and when the game loads it, the stock library helpers, the script
side of pilots, maps and files. **Not here:** a command's own behaviour (`commands.md`), a running server
(`servers-and-lifecycle.md`), what a `dat*.cs` line defines (`starsiege-data-scripts`).

Evidence tags as in SKILL.md. Contents:

1. Campaign and training missions
2. Campaign and cinematic idioms
3. Dedicated server configs
4. Settings files read at start-up
5. Stock library helpers
6. Vehicle ids
7. The order scripts load in, and what the server does when it loads a map
8. Pilots: the script side
9. Maps, menus and files
10. The multiplayer map script skeleton

## 1. Campaign and training missions [S]

A mission script declares its briefing data, then drives the mission from callbacks and
`schedule()` polling loops:

```
MissionBriefInfo missionData
{
   title = *IDSTR_XX_TITLE;
   planet = *IDSTR_PLANET_MARS;
   shortDesc = *IDSTR_XX_SHORTBRIEF;
   longDescRichText = *IDSTR_XX_LONGBRIEF;
   successDescRichText = *IDSTR_XX_DEBRIEF_SUCC;
   failDescRichText = *IDSTR_XX_DEBRIEF_FAIL;
   nextMission = *IDSTR_XX_NEXTMISSION;
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = *IDSTR_XX_OBJ1_SHORT;
   longTxt = *IDSTR_XX_OBJ1_LONG;
};

function onSPClientInit()              // single player: set up actors here
{
   $enemy = getObjectId("MissionGroup/enemies/lead");
   order($enemy, Guard, "MissionGroup/paths/patrol1");
}

function player::onAdd(%this) { $playerNum = %this; }

function vehicle::onAdd(%this)
{
   if (%this == playerManager::playerNumToVehicleId($playerNum))
      $playerNum.id = %this;
}

function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 5.0);
}
```

**The brief blocks** [S, C]:
- **Every campaign mission has a `MissionBriefInfo` block with its `planet`,** as all 34 playable stock missions do [S].
  Without the block the campaign screens end the game [E, 1.004; not run]. The planet also decides which vehicles and
  parts the player may choose from [E]. Stock's tags [S]: `*IDSTR_PLANET_MARS`, `_MERCURY`, `_VENUS`, `_MOON`, `_TITAN`,
  `_PLUTO`, `_ICE`, `_DESERT` and `_TEMPERATE`.
- Other `MissionBriefInfo` fields in stock missions: `planet`, `campaign`, `dateOnMissionEnd`, `media`, `location`,
  `successWavFile`, `soundvol`, and the scenes to show, `endCinematicRec`, `endCinematicSmk`, `preDebriefRec` (section
  2, "Cinematics").
- **`nextMission` holds the next mission's file name without the `.cs`**: plain text (`nextMission = "ha2";`, `HA1.cs`)
  or a tag with that text (`IDSTR_HA0_NEXTMISSION = 00206621, "HA1";`, `mission.strings.cs`). A campaign's last mission
  has the empty text (`IDSTR_HE3_NEXTMISSION = 00202349, "";`) [S].
- **The stock mission names are not all in one case.** Small: `ha0` (`campaign.cs`), `ha2` (`HA1.cs`), `hb1`, `hd1`,
  and in the Cybrid campaign `ca4`, `cd4`, `ce4`; the others are capital (`HA1`, `HA3` ...) [S]. The campaign hands the
  name to `loadMission()` [E, 1.004], which puts it into `$server::Mission` as it gets it [S], and `==` tells `ha2`
  from `HA2` [R, 1.004]. So a script that asks which mission runs should allow for both:
  `if ($server::Mission == "ha2" || $server::Mission == "HA2")` (a proposal, in no script of the corpus; not run).
- **A field takes plain text where stock has a tag** (`title = "Convergence";`, dun_Starscaper's Post-Prometheus
  campaign); objectives too: `shortTxt = "Find patrol"; longTxt = "Go to Nav Alpha and look for the patrol.";`
  (Post-Prometheus `ab2.cs`) [C].
- **`scrambleNextMission = true;`** sends the player from the debrief straight on to the next mission. It is written in
  the block of the mission being left, beside its `nextMission`; only that mission needs it (stock `HE1.cs` and
  `HE2.cs` each write it in their own block) [S]. The campaign screen is skipped: no vehicle bay and no save; only the
  briefing and the start are offered. The player's Herc is repaired and its ammunition refilled, and each living squad
  mate's vehicle is repaired; weapons lost and squad members lost stay lost.
- Objective status values: `*IDSTR_OBJ_ACTIVE`, `*IDSTR_OBJ_COMPLETED`, `*IDSTR_OBJ_FAILED`, `*IDSTR_OBJ_IGNORE`. A
  script sets a data-block field with `missionObjective1.status = …`.
- **An objective the player is not to have yet starts as `*IDSTR_OBJ_IGNORE`** and is set to `*IDSTR_OBJ_ACTIVE` when it
  begins; one that no longer counts goes back to it. 11 stock missions do so (`CE2.cs` declares five of its seven that
  way; `HE1.cs`'s `updateMissionObjectives()` puts 1-6 to Ignore, 7 and 8 to Active) [S]. dun_Starscaper's comment in
  Post-Prometheus `ab6.cs`: "Hide if not yours, else display failure" [C]; not run: what the screen shows.
- **A choice of drop points is one `DropPoint` block for each:**
  `DropPoint One { name = "MissionGroup\\DropPointGroup1\\001"; desc = "Drop Point 001"; };`
  (`CC1.cs`; `CB1.cs` and `cd1.cs` have three too),
  `name` the path of the drop point in the `.mis`. The player picks one in the briefing, and `$Client::DropPointName`
  holds its `name` (`client-server.md`, section 5). A mission with one drop point needs no block (`HA5.cs` has none)
  [S; E, retail 1.000]. Not run: a choice in a training mission; the four stock ones have one drop point each.
  In dun_Starscaper's `ab6.cs` an AI squad stands at each of the three points: `vehicle::onAdd()` finds the player's
  point from his place and destroys the squad that stands there [C; not run].
- Every tag a mission uses must be defined in a `*.strings.cs` file; stock missions name a few that are not, and those
  show as blank text.

**A campaign mission against a multiplayer map** (the 35 stock campaign missions against the 24 stock maps) [S]:
- **The chain is shorter.** No campaign mission calls `exec()`: the game loads `stdlib.cs`, `missionStdLib.cs` and the
  mission (`loadMission()` runs for it too, and deletes `onSPClientInit` with the other callbacks). With no game-type
  library there is no scoreboard, no death message and no drop-in handling: each callback is the mission's own or
  `missionStdLib.cs`'s empty one. For `vehicle::onDestroyed()` the library has not even an empty one: a mission's own
  (26 of the 35 have a plain one) replaces nothing, so there is no body to copy. The library's
  `vehicle::onDestroyedLog()`, which writes a kill to the mission log, is called by none of them.
- **It starts in `onSPClientInit()`** (all 35 define it and set their actors up there); `onMissionStart()` (33) holds
  the music and, in some, the starting flags, the formations and the sides; none defines `onMissionLoad()`.
- **`onMissionStart()` runs first, then the player's `vehicle::onAdd()`, then `onSPClientInit()`** [R, retail 1.000 and
  1.003r]. So reset a flag in `onMissionStart()` and set it in `onSPClientInit()`, as `CA4.cs` does with
  `$missionStart` (`false` in the first, `true` at the end of the set-up the second calls) [S]. The other way round the
  reset wipes what was set.
- **Many missions say their opening chat line from `onSPClientInit()` or a function it calls** [S]; in `HA3`, `HB3`,
  `HC2`, `CA4`, `CC1`, `CC2`, `CC3`, `CE3` and `ce4` nothing that `onSPClientInit()` calls says one. `HA1.cs` calls `actorTalks($rebel.harabec,
  IDSTR_HA1_HAR01, "HA1_HAR01.wav");` there; `hc1.cs` from `initPlayer()`, which its `onSPClientInit()` reaches through
  `initActors()`; `HE3.cs` schedules its first `Say(0, getObjectId($caanon), ...)` 2 s later from `init()`, which
  `onSPClientInit()` calls. `actorTalks()` is each mission's own function around `say()` (section 2).
- **There is one player.** All 35 define `player::onAdd()`, and most keep his number there (`$playerNum = %this;`);
  29 define `vehicle::onAdd()` (`HA1.cs` keeps his vehicle: `$playerNum.id = %this;`); none loops over
  `playerManager::getPlayerCount()`. The mission notices his death itself (`vehicle::onDestroyed()`:
  `if(%this == $playerNum.id) $playerNum.missionFailed = true;`, `HA1.cs`).
- **The squad comes with him:** the set `PlayerSquad` (section 2), named by 29 missions; enemies are sent at it
  (`order(%group.lead, Attack, pick(playerSquad) );`).
- **The sides are declared** by `setHostile()` in 9 missions, 8 of them in `onMissionStart()`, `HA1.cs` in
  `onSPClientInit()`: `setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED); setHostile(*IDSTR_TEAM_RED,
  *IDSTR_TEAM_YELLOW);` (`HA4.cs` and `HD1.cs` give only `setHostile( *IDSTR_TEAM_PURPLE );`; what one team alone
  means: `commands.md`, the `setHostile` row). Only 4 call `setTeam()`: the teams are in the `.mis`.
- **Every actor is in the `.mis`:** no stock campaign mission calls `newObject()`, `loadObject()`, `cloneVehicle()` or
  `deleteObject()`; they move what is there (`setPosition()` in 22, `dropPod()` in 15). Community campaigns do make
  vehicles in single player (dun_Starscaper's `NewObject("Dummy", Herc, 4 );`, the QSS library's `cloneVehicle()`) [C].
- **What every one of the 35 `.mis` files holds** [S, counted]: `SimVolume`, `SimTerrain`, `SimSky`, `SimPlanet`,
  `ESPalette`, at least one nav marker (`ESNavMarker`) and at least one drop point (`SimDropPoint`: one in 31 missions,
  two in 1, three in 3). The drop point's name and group do not matter: the player takes the first one of the mission,
  unless a `DropPoint` block's choice names another (above). The team groups `DropPointGroup1` to `4` of a multiplayer
  map are not needed [E, 1.004]. Not known: whether a mission runs with no nav marker or no drop point.
- **What none of them holds: a vehicle for the player, and `PlayerSquad`** [S]. The game makes both when the player drops
  in: the group `PlayerSquad` with `player` and, for the places that are filled, `squadmate1` to `squadmate3` [E, 1.004;
  not run]. So a script finds `PlayerSquad/squadmate1` only after the drop, and only if the player has that squad mate:
  test it with `isObject()`.
- **A vehicle a campaign script makes goes into MissionGroup** (`addToSet("MissionGroup", %v);`). Left out, it outlives
  the mission: the next mission's load never ended (1.003r) or its campaign screen was drawn broken (retail 1.000).
  Put in, it is gone in the next mission, and its id may be given to one of that mission's own vehicles, so test by
  path, not by `isObject(<old id>)` [R, 1.003r and 1.000]. Stock `CE2.cs` puts a vehicle into a MissionGroup subgroup
  the same way (`addToSet( myGetObjectId( "MissionGroup/Metagens" ), %vehicle );`) [S]. An enemy Herc made in
  `onSPClientInit()` (`newObject()`, `setTeam(..., *IDSTR_TEAM_RED)`, `setPilotId()`, `order(..., Attack,
  pick(playerSquad))`) fought the player with the stock `setHostile()` pair and without it [R, 1.003r].
- **It ends by `forceToDebrief()`** (all 35), **and the primary objectives decide whether it is won.** So set them
  first: `win()` sets every one `*IDSTR_OBJ_COMPLETED`, then runs `schedule("forceToDebrief();", 3.0);` (`HA2.cs`) [S].
  - **Won:** every primary objective is Completed (or Ignore) and the player is alive. Anything else is not won: one
    Failed, one still Active, the player dead, no primary objective at all. Secondary objectives do not count [E,
    1.004; the stock missions fit it, S].
  - **First comes a small box,** "Current Mission Status", then the DEBRIEFING screen [R, retail 1.000]. When the
    mission is not won the box has the buttons RETRY and ABORT CAMPAIGN. Left alone, it ends the mission after 20 s.
    The objectives are asked again when it closes, so what happens meanwhile can still change the result [E, 1.004;
    not run]; an enemy went on hitting the player while the box was up [R, 1.003r].
  - **The argument is only the text in that box.** With none (105 of the 146 stock calls) the box says "Mission
    Successful" or "Mission Failed" by the objectives. 22 calls pass `*IDSTR_MISSION_FAILED`, 18
    `*IDSTR_MISSION_SUCCESSFUL`, one its own words, `forceToDebrief("Mission scrubbed");` (`HD1.cs` `fail()`) [S]. The
    text changes nothing else: "MISSION SUCCESSFUL" with an objective still open ends in a failed debriefing [E, 1.004;
    not run].
  - **To show the player why he lost,** pass the reason: `forceToDebrief("Uplink Destroyed");`, as Dynamix's December
    1998 beta of `HD1.cs` does [S, beta]. The retail `HB3.cs`, `HC2.cs`, `CC1.cs`, `CC2.cs` and `CA4.cs` still put such
    a text into `%msg` (`"Player Left Mission Area"`), but call `forceToDebrief();` without it, so it is never shown
    [S].
- **A loss is an objective set to failed, or left open.** `HE1.cs`'s `caanon::structure::onDestroyed()` calls the
  mission's own `missionFailed(caanonDied)`, which sets objective 8 `*IDSTR_OBJ_FAILED`, then `forceToDebrief();`.
  `HA1.cs`'s objective 4, "Harabec Storm must survive.", is only left Active when he dies:
  `rebel::vehicle::onDestroyed()` sets `$playerNum.missionFailed = true;` and calls
  `schedule("forceToDebrief();", 5.0);` [S]. That flag is the script's own, for its later code (`actorTalks()` stays
  silent after it); the game does not read it, and sees the player's death by itself [E, 1.004].
- **An objective set active during the mission may already be done.** `cb3.cs`'s `startConvoy()` and `hd2.cs`'s
  `meetNTDF()` set one to `*IDSTR_OBJ_ACTIVE` without looking. If the player has destroyed its target before that, the
  completed status is lost and the mission cannot be won [S, read; not run]. A test before the line avoids it (a
  proposal): `if (missionObjective2.status != *IDSTR_OBJ_COMPLETED)`.
- **The debriefing's body** is the block's `successDescRichText` or `failDescRichText`. A win first calls
  `updatePlanetInventory(<mission>)` (all 35; section 2). No mission calls `missionEndConditionMet()` or `messageBox()`.
  The reward function also writes the campaign's block from inside a mission: `campaignInfo.techlevel=4;` (14 lines of
  `missionStdLib.cs`).
- **No mission defines `onMissionEnd()`** (none of the 35, no training mission, no community campaign mission of the
  corpus); `missionStdLib.cs`'s only calls `logStandardMissionEnd();`. A mission's closing work goes before its
  `forceToDebrief()` (`HA1.cs` sets the objective's `status`, then `schedule("forceToDebrief();", 5.0);`). In single
  player the engine did not call a mission's own `onMissionEnd()` at all [R, retail 1.000].
- **Training missions are a campaign folder of their own,** the game's `training\` folder [S]:
  - `campaign.cs`: a `Campaign campaignInfo` block and one `TrainingMission trainingMission<n>` block per lesson
    (`desc`, `name = "training1";`, `bmp`, `playerVeh = "TR_Emancipator.fvh";`, `squadMate1`-`3`, `squadMateVeh1`-`3`);
  - `training1.cs` to `training4.cs`, with their `.mis` of the same names; each `exec()`s `training_fns.cs` near
    its top;
  - `training_fns.cs` defines `onSPClientInit()` (reads the nav points, switches them all off with
    `disableAllNavPoints()`, calls `initTrainer()`), `onMissionStart()` (the music, a key map,
    `$Client::TrainingMissionStatus = "IN_PROGRESS";`), `player::onAdd()`, `vehicle::onAdd()` and the pass and fail
    helpers;
  - each lesson's own `initTrainer()` starts it: the instructor's lines as a `schedule()` list, then the first task
    (`schedule("setNavAlpha();", 115);`, `training1.cs`). So a lesson that runs `training_fns.cs` puts its
    start into `initTrainer()`: an `onSPClientInit()` of its own, below the `exec()`, would replace the library's, and
    the nav points would stay on;
  - the instructor speaks through `training_fns.cs`'s `msay()`: `msay(0, 1234, *IDSTR_TR1_HNTR01, "TR01_HNTR01.WAV");`
    is `say()` with the same arguments, silent once the lesson is passed or failed; `""` in place of the tag plays the
    voice with no text;
  - a lesson ends by `TRForceToDebrief(text)`, the training form of `forceToDebrief()`, called through
    `training_fns.cs`'s `onForceToDebrief(%string)` from its `onMissionCompleted()` and `onMissionFailed()`, which also
    set `$Client::TrainingMissionStatus`.
- **Commands only the campaign missions call:** the order menu (`addGeneralOrder`, `forceCommandPopup`), the cameras
  (`setDominantCamera`, `setPlayerCamera`, `setOrbitCamera`, `setWidescreen`, `lockUserInput`), `isSafe`, `pick`,
  `setHercOwner`, `killChannel`, the inventory commands. Only the maps call `allowVehicle` and its kin, `redrop`,
  `serverInitScoreBoard`, `getFancyDeathMessage`, `missionEndConditionMet`.

**From one mission to the next** [E, retail 1.000; R where marked]:
- **Only `$mission::*` variables are carried by the campaign and its save.** At the debrief's accept the engine keeps
  every `$mission::` variable (the save writes that list). When the single-player main screen comes up, just before
  the next mission's script runs, it runs `deleteVariables("$mission::*");` and sets the kept ones again. So a value set
  during a mission, up to its debrief, reaches the next mission and the save. No command is needed: set
  `$mission::name` and it is kept. Stock `cb3.cs` counts in one (`$mission::suppliesDestroyed++;` in
  `convoy::vehicle::onDestroyed()`, set to 0 at the mission's start) [S].
- **Straight on through the campaign screen** (also with `scrambleNextMission`, and in a mission that names itself as
  next), a `$mission::` value and a plain `$global` were both there in the next mission; a dot-operator variable on the
  player ID (`$playerNum.x`) was empty, though the player ID stayed the same [R, retail 1.000].
- **Across a save and a restart of the game** only the `$mission::` values come back: the save file holds the
  `$mission::` pairs and no other variable, and a plain `$global` was empty after the load [R, 1.003r]. Keep a
  campaign's state that must outlive a save in `$mission::` names.
- **Set every `$global` flag a mission tests at that mission's own start:** within one session it still holds what the
  last try, or an earlier mission, left in it. `CA1.cs` and `CE2.cs` never set `$missionEnd` back to false, and their
  `boundCheck()` returns at its first line when it is true. So the check no longer works after a try that failed at the
  boundary, nor in `CE2` when `CA2` was won in the same session (`CA2.cs` sets the flag true at its win; it resets it
  only in its own `onMissionStart()`) [S, read; not run].
- **A save made inside a mission** (the console command `gameSave("name")`; no script of the corpus calls it) holds the
  campaign as that mission began: the `$mission::` values as the previous debrief left them, not what the mission has
  set since. Its load starts that mission again [R, 1.003r]. A save made before the debrief therefore carries the
  previous mission's values. **Give the name without a folder:** with a folder in it the game opens a Windows message
  box and waits [E, 1.004; R, a newer build made from 1.004].
- The sim clock runs on from one mission to the next [R, retail 1.000]. In the campaign and in training the pause stops
  it, and one frame (one drawn picture) moves it by 0.1 s at most: scheduled lines wait with it, and come late when the
  computer is held up [E, 1.004; not run].
- **The next mission is read from the `MissionBriefInfo` block as it stands at the debrief's accept,** not from a copy
  made at load. Its `nextMission` becomes the campaign's current mission (with `scrambleNextMission`,
  `endCinematicRec`, `endCinematicSmk` and `dateOnMissionEnd`), and the main screen then runs `exec(<that name>);`, so
  `nextMission` is a script file name. A script's write counts: `missionData.nextMission = "gcc";` set during the
  mission sent the campaign to `gcc`, not to the block's own; a block that names its own mission loads it again
  [R, retail 1.000].
- **The `Campaign` block has no `nextMission` field.** Its fields: `name`, `usePlanetInv`, `scanX`, `encyclopedia`,
  `curMission`, `curDate`, `techLevel`, `playerTeam`, `playerRace`, `cinematicRec`, `cinematicSmk`, `campaignEndSmk`.
  Stock `stdlib.cs`'s `loadSinglePlayMission()` writes `campaignInfo.nextMission`, which the engine never reads, and
  the console command of that name does nothing on retail 1.000. A script's `campaignInfo.nextMission = "gcc";` prints
  `object: "campaignInfo" does not have a field: "nextMission"` [R, retail 1.000].
- **The campaign's news and its War Timeline are two `.ddb` files, and `scanX.cs` and `encyclopedia.cs` are only their
  source.** The `Campaign` block names the files (`scanX = "scanX.ddb";`, `encyclopedia = "encyclopedia.ddb";`) [S], and
  the game reads those, never the two scripts [E, 1.004].
  - **To change the news, change the script and run it once:** it writes its `.ddb` file again. From the console, in the
    form Post-Prometheus's `campaign.cs` has for other files of its folder: `exec("campaign\\<folder>\\scanX.cs");` (not
    run for these two).
  - **In a copied campaign, change the last line first.** It names the folder it writes to (`campaign\\human\\`): a copy
    run as it is overwrites the stock campaign's `.ddb` and leaves yours as it was [S, read from the script].
  - **The folder:** stock names the `.ddb` alone, and the game looks for it in the campaign's own folder [E, 1.004; not
    run]. The Haunts campaign (Mercurial, ShatteredStar) writes the folder too: `scanX = "campaign\\haunts\\scanX.ddb";`
    [C].

  Each script holds one block for each entry and, as its last line, the command that writes the file (stock
  `campaign\Human`) [S]:

  | Script | Block and its fields | Last line |
  |---|---|---|
  | `scanX.cs` | `ScanXEntry`: `shortTxt` (the ticker), `longTxt` (the news list), `date`, `type` (who sends it: `IDSTR_SCANX_NEWSNET` and others, listed at the head of stock's file) | `scanxWrite("campaign\\human\\ScanX.ddb");` |
  | `encyclopedia.cs` | `EncyclopediaEntry`: `timelineTxt` (the list), `eventRichTxt` (the event's text), `date` | `encyclopediaWrite("campaign\\human\\Encyclopedia.ddb");` |

  Write both texts into every block: one left out ends the game at the write [E, 1.004; not run]. Keep the
  one-line texts, `shortTxt` and `timelineTxt`, to 255 characters: the lists have no room for a longer line [E, 1.004;
  not run]; stock's longest is 110 [S]. The other two may be longer: stock's go to 527 (`longTxt`) and 871 characters
  (`eventRichTxt`), put together from several pieces with `@` [S]. A whole entry, from the Cybrid campaign's `scanX.cs`
  [S] (the `type` is the bare tag, with no `*`; the entries are sorted by `date`, by Dynamix's note a number of 8
  digits, shown with a point after the fourth):

  ```
  ScanXEntry aa1
  {
     shortTxt = "Cybrid brain found in accident victim skull.";
     longTxt = "NEWS NET:\n  Cybrids walk among us! Although officials have clamped down on "
             @ "further details, we do know that a hovercar accident in Mega-L.A. led to the discovery by "
             @ "startled medics of a cybernetic brain in one of the victims. How many more Cybrid spies "
             @ "are out there? ";
     date = 3430000;
     type = IDSTR_SCANX_NEWSNET;
  };
  ```
- **At most one `scanXWrite()` and one `encyclopediaWrite()` in one session of the game:** the second of the same kind
  ends it [E, 1.004; R, a 1.004-based build with that code unchanged]. The first write throws its blocks away but leaves
  them listed; `scanXFlush()` does not mend that. Give every block a name no other file uses (capitals make no
  difference): a name used again changes the first block, and one already used by the other kind is refused. The stock
  Human files have 89 names in common [S, counted], so run those two in separate sessions.
- **Which entries the player sees depends on two dates** [E, 1.004; not run]: the present one, which starts as the
  block's `curDate` and becomes the mission's `dateOnMissionEnd` at each debrief's accept, and the one before it (0 in a
  new campaign).
  - The news list and the War Timeline hold every entry dated up to the present date, that day included. They open at
    the first entry of the previous date or later; the older ones stand above it.
  - The ticker shows only the entries from the previous date to the present one, both days included. So an entry dated
    on the day a mission ends is in the ticker after that mission and once more after the next.
  - **Date at least one entry in each file at or before the campaign's starting `curDate`.** With none, the game reads
    in front of the list. Stock Human has 12 of its 178 news and 100 of its 237 timeline entries there, stock Cybrid 13
    of 119 and 44 of 95 [S, counted].
  - A date is a whole number, compared as a number: use one length in a campaign. The screen puts the point in, after
    the fourth digit (`28281002`, 2828.1002), or after the third where the block's `playerRace` is Cybrid (`3583860`,
    358.3860).
- **An empty `campaignEndSmk` leaves the old news loaded** [E, 1.004; not run]. After the last mission the game clears
  the news and the timeline only on the way through the end film; without one it goes to the main menu at once, and the
  next campaign shows the old one's entries. The debrief's button to the main menu leaves them too, in any campaign. In
  a run, all 178 news and 237 timeline entries of the Human campaign were still there in the Cybrid one [R, a
  1.004-based build with that code unchanged; the campaign left by a console command]. A player clears them at the main
  menu's console with `scanXFlush();` and `encyclopediaFlush();`. A way out (a proposal, in no `campaign.cs` of the
  corpus, not run): `scanXFlush();` and `encyclopediaFlush();` above the `Campaign` block; both do nothing when nothing
  is loaded [E, 1.004]. The SSPDEV pack's `Mods\German.cs` and `Mods\French.cs` call both, each before it loads another
  file (lines 35 and 38) [C]. Loading a saved game does not run `campaign.cs`.
- **The brief block takes script values:** its fields take `$globals` a previous mission set (`title = $my_gcTitle;`,
  an objective's `shortTxt = $my_gcObj;`), and `missionObjective1.shortTxt = "Destroy " @ 4 @ " vehicles";` written in
  `onSPClientInit()` shows in the debriefing's objectives [R, retail 1.000].
- **A campaign of one's own** is a folder `campaign\<Folder>\` with its `campaign.cs` and missions; NEW GAME's
  CAMPAIGN list names it by the folder, not by the block's `name` [R, retail 1.000; Post-Prometheus installs so, C].
  The campaign screen's START is greyed until BRIEFING has been opened [R, retail 1.000]. A library of the campaign's
  own lies in the same folder and is run by its bare name, as each stock lesson runs `exec("training_fns.cs");` from
  `training\`, a folder stock `repath.cs` does not list [S].
- **`CampaignLoad("Human", "<player name>");`** loads a campaign from the console by its folder's name; given a path it
  loads nothing and prints nothing [R, an improved 1.004 build; not run on a stock one]. No script of the corpus calls
  it.
- **A dedicated server does not find a campaign mission's files:** `campaign\<Folder>\` is not on stock `repath.cs`'s
  search path [S]. Set `$consoleWorld::appendedSearchPath` to that folder, then call `appendSearchPath();`, before the
  mission is loaded [R, an improved 1.004 build; not run on a stock one]. Nova's `Nova_Lib.cs` reads the variable as a
  path from the game folder with no `\` at its end (`$consoleWorld::appendedSearchPath @ "\\" @ $temp @ ".cs"`) [C], so
  write `"campaign\\Human"`. Retail 1.000 has no `appendSearchPath()`.
- `campaign.cs` must define exactly one `Campaign` object (with none, the exe makes `Campaign campaignInfo {
  usePlanetInv = true; };`).
- **A campaign's starting inventory goes into `campaignInitInventories()` in `campaign.cs`:** `function
  campaignInitInventories() { exec("hu_planet_init.cs"); }`, and that file holds the `Inventory...Set()` lines (section
  2, "Campaign inventory") [S, `campaign\Human\campaign.cs`; C, Post-Prometheus, the Haunts campaign]. No script calls
  the function: the game does, by its name [E, 1.004]; that this is at the start of a new campaign is a reading, not run.

## 2. Campaign and cinematic idioms [S]

- **Nav markers: set each one at the mission's start.** `setNavMarker(marker, true|false)` switches a marker on or off;
  `setNavMarker(marker, true, -1)` also selects it as the player's current nav point. The mission library wraps these
  as `enableNavMarker(%marker)`, `disableNavMarker(%marker)` and `selectNavMarker(%marker)` (stock `selectNavMarker()`
  is `setNavMarker(%marker, True, -1);`); `getNavMarkerStatus(marker)` reads the state [S].
  - Stock missions switch off every marker they do not want shown: `training_fns.cs`'s `disableAllNavPoints()`,
    `HB3.cs`'s `initNavPoints()` (`setNavMarker($navBravo, false);` and the rest), `CC1.cs`, `ca3.cs`'s
    `initPlayer()`; `CB1.cs` calls `enableNavMarker()` then `selectNavMarker()` [S].
  - The HUD draws the label of the **selected** marker only. A marker the `.mis` has on reads true from
    `getNavMarkerStatus()` before any call, yet shows no label until `setNavMarker(marker, true, -1)` or the player's N
    key (next nav point) selects it [R, 1.003r]. In multiplayer `setNavMarker(marker, true, %vehicle)` drew no label
    either; N drew it with or without the call [R, retail 1.000 server, 1.003r client].
  - **A nav point that travels with a vehicle:** a function moves the marker to it and schedules itself, as long as a
    `$global` is set (stock `CE2.cs`; `HB4.CS`'s has no such stop) [S]. Start it with `$navConvoyOn = true;
    navTheConvoy();`, once (a second call runs a second loop); `$navConvoyOn = false;` ends it:

    ```
    function navTheConvoy()
    {
       if($navConvoyOn)
       {
          %convoy = getObjectId("MissionGroup/Convoy/Leader");
          setPosition("MissionGroup/NAV/Nav001", getPosition(%convoy, x), getPosition(%convoy, y), getPosition(%convoy, z));
          schedule("navTheConvoy();", 0.1);
       }
    }
    ```
- **Order menu entries.** `addGeneralOrder(label, "code();")` adds a line to the player's command menu that runs the
  code when chosen; `removeGeneralOrder(label)` takes it away. `addSquadOrder(label, "code();")` does the same for
  squad-mate orders; when a squad order runs, the engine has set `$Order::Recipient` (and the library reads
  `$Order::Target`), so handlers look like `orderSquadMate($Order::Recipient, Attack, $Order::Target);`.
  `forceCommandPopup()` opens the menu. Labels are starred tags (`*IDSTR_ORDER_…`).
  - **A menu for AI that are not the player's squad mates:** `addGeneralOrder("Attack my target", "attackTarget();");`
    runs your own function, which orders their group: `order($squad, holdFire, false); order($squad, attack,
    $playerTarget);`. dun_Starscaper's `aa2.cs` sets `$playerTarget` in `<class>::vehicle::onTargeted()` when `%targeter`
    is the player's vehicle, and back to 0 when that vehicle is destroyed; with 0 it orders nothing and a wingman says so.
    `removeGeneralOrder()` takes the entries away at the win [C; not run].
- **What the engine sets before squad-order code runs** [E]:
  - `$Order::Target`: the player's current target id, or -1;
  - `$Order::PosX`/`PosY`: where the player's line of sight hits the ground, out to 2000 m (`$Order::LosDefaultLen` is
    read when nothing is hit);
  - `$Order::NavPosSet` (true when a nav point is selected) with `$Order::NavPosX`/`NavPosY`.
  It then evaluates `focusServer();`, sets `$Order::Recipient` to `PlayerSquad\squadmateN` and runs the order code once
  for each selected squad mate (1–3), then `focusClient();`. In one mode (probably "whole squad"; not known for sure)
  the code runs once and `$Order::Recipient` is **not** set, so it keeps its last value. The map view's cursor orders
  make the same kind of text (`order($Order::Recipient, "attack", id)`, `"guard"`, `"formation"`). All of this runs on
  the player's own machine through `focusServer`, so squad orders work only where the player hosts the server: single
  player.
- **The library's squad orders** (`missionStdLib.cs`, added at load by `addSquadmateOrders()`):
  attack my target = `Attack` + `HoldPosition`; join on me = `Formation` + `HoldPosition`;
  defend my target = `Guard` target; go to nav point = `Guard` at `$Order::NavPosX`, `NavPosY`
  (only when `$Order::NavPosSet`); hold fire / fire at will = `HoldFire` true / false;
  halt = `Clear` + `HoldPosition`. A mission overrides one by redefining `onAttackMyTarget()`
  etc., or removes them all with `removeSquadmateOrders()`.
- **A squad order of your own beside these:** define a tag with its text (`IDSTR_SQORDER_9 = 00700302, "Make Repairs";`),
  with a number that no other tag uses, then put `addSquadOrder(*IDSTR_SQORDER_9, "onFixUp();");` into your copy of
  `addSquadmateOrders()` and the matching `removeSquadOrder()` into `removeSquadmateOrders()`. ShatteredStar's `onFixUp()` (`QSS_libSequence_Haunts.cs`) gives
  `$Order::Recipient` the orders `Clear`, `HoldPosition`, `HoldFire` and `Shutdown`, then heals him 10 a second for as
  long as `isShutDown()` is true [C; not run]. Start such a loop a few seconds after the order, since the vehicle may not
  count as shut down in the same tick (a proposal).
- **Nagging for an order:** `repeatGeneralOrder(%player, %orderText)` opens the command menu every 20 s until
  `dataRetrieve(%player, %orderText)` is true; the mission's order code must `dataStore(%player, %orderText, true)` to
  stop it. `clearGeneralOrders()` (run when the library loads) removes the campaign's own order labels.
- **Polling helpers never stop:** `checkDistance`, `checkBoundary` and `cycleNavPoint` call back for as long as the
  condition holds, so the callback guards itself with a flag (section 5). One that stops after its callback: Dolf Kooz's
  `MPcheckBoundary()` (`patterns.md`, section 2).
- **Repair and reload triggers**: a trigger whose script class is `heal` or `reload` uses the library's
  `heal::trigger::onContact` / `reload::trigger::onContact`: only a **shut-down** vehicle (`isShutdown`) is healed by
  120 or reloaded by 10 per contact, and entering says "Entering repair area." (`heal`) or "Entering reload area."
  (`reload`) to the vehicle.
- **The player's squad** is the named set `PlayerSquad` (`PlayerSquad\Player`, `PlayerSquad\squadmate1`…`3`);
  `order(PlayerSquad, Formation, delta)` and `Pick(PlayerSquad)` use it. `squawkEnabled(mate, false)` mutes a squad
  mate's radio, `true` opens it; `squawkEnabled(false);` mutes all of them. "The player or one of his squad mates did it"
  is `if( getGroup(%attr) == getObjectId(playerSquad) )`, `%attr` the attacker (stock `HD1.cs`) [S].
- **Formations.** `newFormation(name, x,y,z, x,y,z, …)` gives one offset per slot. Stock pattern:
  `order(leader, MakeLeader, true);`, `order(leader, Speed, Low);`, then `order(groupPath, Formation, name);` on the
  whole group. `datFormation.cs` predefines `Att0`…`Att8`, `Delta`, `Pickup` and `SingleFile`.
- **Cinematics:** the subsection at the end of this section.
- **Drop pods** [E, S]: `dropPod(marker [, object])`, `dropPod(x, y, z [, object])` or
  `dropPod(x1, y1, z1, x2, y2, z2 [, object])` (server only) creates a pod that falls along the direction set by
  `setDropPodParams(dirX, dirY, dirZ [, height] [, speed] [, nearDist])`, or in the six-number form from the first
  point to the second. The optional object (a name or id) is looked up when the pod is added and **teleported to the
  landing point** when the pod lands; if it is deleted first the pod lands empty. It need not be a vehicle: the
  multiplayer library drops `MissionGroup\meteorite` this way. Stock campaign scripts call
  `setDropPodParams(0.25, 0.25, -0.935, getTerrainHeight(%x, %y) + 1000)` first, then `schedule("dropPod(...)", n)`
  per pod. **In the six-number form a pod falls at 400 m/s:** `multiplayerStdLib.cs` times its meteorite's blast by
  distance / 400 [S]. Not known: whether a speed set by `setDropPodParams()` changes that. No callback tells that it
  has landed: `schedule()` for that time; Rock's `RocksKlones.cs` drops from 3000 m (7.5 s) and gives the order 8 s
  later [C]. The game draws the falling pod as a fireball with a trail, not as a solid pod (the pictures of
  `fx_cyPod.dts`) [S].
  - **A blast timed to the landing:** `%t` is the length of the flight in metres / 400, `%mark` an object at the landing
    point: `schedule("damageArea(" @ %mark @ ", 0, 0, 0, 120, 5000);", %t);` (after Gen. Powio's `FTAG_Volcano.cs`, whose
    own length formula has a `distX` without its `%`) [C; not run].
  - **Pods as a show:** the second point may be above the first or level with it, and nothing need land.
    `dropPod(%x, %y, %z, %x, %y, %z + 1000);` ten times, 0.25 s apart, is a column (Gen. Raven's
    `DM_Ancient_Temple.cs`). Drake~{DWR}-;)'s fireworks (`SS_10th_Anniversary.cs`) send one up and, when it is there,
    hundreds from that point [C; how it looks: not run].
- **Campaign inventory.** A mission's `win()` calls the library's `updatePlanetInventory(key)`, the key a bare word, the
  mission's name (`updatePlanetInventory(ha1);`). The function is one `if (%key == ha0) { … }` block per stock mission,
  so a key with no block of its own grants nothing. A block grants rewards with `inventoryVehicleAdjust(planet,
  vehicleId, n)`, `inventoryWeaponAdjust(-1, weaponId, n)` and `inventoryComponentAdjust(planet, componentId, n)` (as
  the planet, `-1` means the player's own stash), and can set data-block fields (`campaignInfo.techlevel = 4;`). **As
  the amount, -1 means an infinite supply** (comments of `hu_planet_init.cs` and `cy_planet_init.cs`) [S]. The
  `...Adjust()` commands leave such an entry alone and never go below 0 [E, retail 1.000; not run]. A campaign of your
  own makes the `...Adjust()` calls in the mission itself, as Post-Prometheus does in a `doInventory()` called at the
  win (`ab1.cs`) [C]. These work only with a saved game loaded. A vehicle id handed out so must be below 64
  (`starsiege-data-scripts`, "Adding or changing a vehicle"). Planet start-up inventories (`cy_planet_init.cs`) use the
  `…Set` forms: `InventoryComponentSet`, `InventoryWeaponSet`, `InventoryPilotSet(planet, pilotId, bool)`. **There -1 as
  the id means all** components, weapons or vehicles; vehicles and pilots need a planet's name: they cannot go into the
  stash [S, the same comments; not run]. Where these lines go: section 1, `campaignInitInventories()`. To check a grant
  from the console, `inventoryList(planet, id);` (`-1` for the stash) prints the component, weapon, vehicle and pilot
  entries of that number [R, an improved 1.004 build]; it too needs a saved game loaded [R, retail 1.000].
- **Salvage** [S]: nothing is salvaged automatically. A mission calls the library's `vehicle::salvage(%vehicle)` from a
  destroy callback (`ambush::vehicle::onDestroyed(%this, %who) { vehicle::salvage(%this); }`, sometimes only on
  `randomInt(1, 4) == 1`). It does nothing in multiplayer. Otherwise every component and weapon of the wreck goes to
  the current planet's inventory when `componentIsInPlanetInventory` / `weaponIsInPlanetInventory` says the planet
  stocks it, else to the stash (`-1`), and is listed on the debrief with `add{Component|Weapon}To{Planet|Stash}Salvage(id,
  1)`. Those print "no save game loaded" when run without a campaign save. Stock bug: the planet branch for **weapons**
  calls `inventoryComponentAdjust` with the weapon id, so those weapons are credited as a component id instead; a copy
  of the function should use `inventoryWeaponAdjust` there. **Salvage by chance for each part:** ShatteredStar's
  `QSSP::salvage(%this, %prob)` (`QSS_libSequence_Haunts.cs`) keeps a component or weapon of the wreck when
  `randomInt(1, 100) < %prob`, and credits weapons the right way [C; not run].
- **Speaker helper.** Missions define `actorTalks(%id, %tag, %wav)` as `say(0, %id, *(%tag), %wav);` and call
  `killChannel(%id)` when that actor dies.

### Cinematics

A cinematic is a scene the game plays with its own engine, from a map, a script and a camera. The release's guide
`CINEMATICS.md` builds one step by step and has four outlines to copy. The rules here come from the twelve stock
`cin_*.cs` with their `.mis`, from Dynamix's recordings of them, and from the missions that show a scene in play [S].
The cameras one by one: `commands.md` 10.

**A scene stands in one of three places:**

| Where | What starts it | How it ends |
|---|---|---|
| a map of its own (`cin_*.cs`), recorded and shown by the campaign as a `.rec` (below) | `onCinematicStart()` | the last fade out; none of the twelve ends itself or gives the view back [S] |
| inside a mission: at its start (`HE1.cs`, `ca0.cs`) or in play (`CA4.cs`) | `onSPClientInit()` at the start, a function of the mission in play; **not `onCinematicStart()`** | the script gives the cockpit back, or `forceToDebrief()` follows (`cd1.cs`) [S] |
| a map to host yourself (Hetch's `MartianNight.cs`, {HM} Sabre's `SP_Dragonfly.cs`) [C] | `onCinematicStart()` (MartianNight) or an event of the map | `setPlayerCamera()` |

**A scene started by `onCinematicStart()` needs a run-once flag** wherever a player can open the map view: closing it
calls the function again [R, 1.003r, joined client and campaign]. `MartianNight.cs` has one (`$cinStart`) [C]. On a
dedicated server nothing calls it: start the scene from something the server sees (`client-server.md` 7).

**The order in `onCinematicStart()`** [S]: `setWidescreen(true);`, the sky and stars if the first shot is in space,
`focusCamera(splineCamera, path1);`, the music with `say(0, 1, "scene1.wav");`, the first voice, then formations and
orders. `onMissionPreLoad()` with its `preLoadFile("cin_ha.ted#2.dtb");` lines may stay out: `cin_CE.cs` has none.

**Camera paths.** A path is made in the mission editor: a Camera Path Group with one Camera Path Rep and two or more
Camera Waypoints. A script can make one too (below, "A path made by script"); none of the corpus does.

- **The script uses the name of the rep, not of the group,** as a bare word at any depth: in `CA4.mis` the group is
  `cameraPathGroup1`, the rep `path1`, and the script says `path1` [S]. So each rep needs a name of its own.
- **Points count from 1, and `waypoint1` runs at once** when `focusCamera()` starts the path [S, the recordings]. It is
  the place for the fade in and for the schedule of the shot. **For the first path put those lines into
  `onCinematicStart()` itself,** as stock does [S].
  - A `waypoint1` of that first path runs too [R, a newer build made from 1.004, a joined client]. In a game you host it
    comes just after `onCinematicStart()` has ended, never inside it [E, 1.004; not run].
  - If the path has not reached the player's machine yet, `focusCamera()` gives `False` and nothing runs [E, 1.004].
- Each point calls `path1::camera::waypointN(%this)`, else `camera::waypointN(%this)`, on the server only; a point
  without a function is passed over [E]. Show each path once: its functions would run again.
- **A point stores a place, a direction, a field of view and a speed in m/s.** It stores no target and no time. The
  field of view is half the angle across the picture, in radians: 0.6, the usual one, is 68.75 degrees in all. The
  mission editor shows the whole angle in degrees [E, 1.004; not run].
- **Seconds to a point = each leg's length divided by the speed of the point the leg starts at, summed, and about 0.65 s
  once for the start.** The length is that of the curve (next point), longer than the straight line at a bend. This fits
  28 of 29 stretches in Dynamix's recordings within 0.15 s. The 0.65 s come from the start: every path begins from rest,
  and the camera closes 5 percent of the gap to the set speed every 1/30 s [E, 1.004].
- **The path is a closed curve:** after the last point the camera flies back to the first, at the last point's speed,
  and `waypoint1` is called again [R, a newer build made from 1.004, one joined client; dun_Starscaper's tutorial, C].
  **So cut before the last point,** as every shot of the twelve but one does [S]. Where the last point stands behind
  the first to make the first leg straight (29 of the 38 stock paths of three points or more), cut before the last
  point but one [S].
- **To hold the camera still, give a point the speed 0.000001,** as 17 stock paths do; it stays until the script changes
  it [S]. Stock never writes a plain 0. In a run on a newer build made from 1.004 a true 0 at the last point ended the
  path too: the point's function still ran on arrival. At the first point it leaves the camera there for good [R, the
  same build].
  - **The camera coasts on past the stop,** about 0.65 m for each m/s it came with, along the curve towards point 1
    (from 20 m/s it stood 12.9 m further on) [R, the same build]. So place the stop that much before the spot where
    the camera shall stand (a proposal).
- **Never put two points on one spot.** The game finds the next point by its place, so it would fly the wrong leg or
  hang [E, 1.004; not run]. Post-Prometheus's `cin_ab2.cs` gave up such a path: "Camera path screwed up here, causes
  SS to freeze" [C]. Stock's nearest pair is 0.08 m apart.
- **Let no point look exactly south (heading 180).** The game divides by zero, and the direction of the view is lost
  along the whole path. Use 179.7, or 179.4 when the camera looks steeply up or down (more than about 73 degrees). A
  turn that passes through south stalls and swings; the same turn through north is even [R, a newer build made from
  1.004; E, the same code in 1.004].

**A path made by script** (a proposal, in no script of the corpus):

```
newObject("my_pathGroup", SimCameraPathGroup);
newObject("path9", SimCameraPathRep);                      // the name focusCamera() uses
newObject("my_p1", SimCameraWaypoint);
newObject("my_p2", SimCameraWaypoint);
setPosition("my_p1", 0, 0, 150, 0, 0);                     // x, y, z, heading, pitch, in degrees
setPosition("my_p2", 0, 200, 150, 0, 0);
addToSet("my_pathGroup", "path9");                         // the rep first
addToSet("my_pathGroup", "my_p1");                         // then the points, in their order
addToSet("my_pathGroup", "my_p2");
```

- Later: `focusCamera(splineCamera, path9);`. In the run that was 40 s after the path was made; how soon it works was
  not tried [R, a newer build made from 1.004].
- **Such points keep the field of view 0.6 and the speed 20:** no command that sets them was found. So the path has no
  stop at its end: change the camera in time.
- Like everything a script makes, the group is the script's to clear: `deleteObject("my_pathGroup");` when the mission
  ends.

**From one shot to the next.** 40 of the 52 changes of path in the twelve are hidden by a fade, 12 are hard cuts
(`cin_HB3.cs` cuts six times in a row) [S].

- **With a fade:** fade out, change the camera 0.1 or 0.5 s after the fade has ended, fade in with the same colour in
  the next path's `waypoint1`. The usual fade lasts 1.0 s (cut at +1.1 or +1.5), a short one 0.5 s (cut at +0.6) [S].
- **A hard cut** is the next `focusCamera()` alone. An object camera calls no waypoint, so schedule the way out of it
  before you go to it.
- Change the sky or the stars in the new path's `waypoint1`, while the screen is still black [S].
- **Sound:** the music on channel 1, the narrator or first speaker on 2, a second speaker on 3 [S]. A file name inside
  `schedule()` text is written `\"voice.wav\"`, or put into a `$global` first, as the twelve do.
- All twelve set `$AllowHercsToMove = True;` in line 1, but only `cin_HA.cs` reads it, to try the camera alone [S].

**Two shots inside a mission, and the view given back.** The way in and out has the times of `CA4.cs`, the change of
shot those of the twelve [S]; the whole is put together here (a proposal, not run):

```
$my_sceneShown = false;

function my_scene()                                          // called by the mission, for example at an arrival
{
   if ($my_sceneShown == true)
      return;
   $my_sceneShown = true;

   schedule("fadeEvent(0, out, 0.5, 0, 0, 0);", 0.5);
   schedule("setWidescreen(true);", 1.0);
   schedule("focusCamera(splineCamera, path1);", 1.25);      // black since 1.0
   schedule("cameraLockFocus(true);", 1.3);
   schedule("my_sceneEnd();", 17.5);                         // by the clock, not by a waypoint
}

function path1::camera::waypoint1(%this)                     // runs as path1 starts
{
   fadeEvent(0, in, 1.0, 0, 0, 0);
   schedule("fadeEvent(0, out, 1.0, 0, 0, 0);", 7.0);
   schedule("focusCamera(splineCamera, path2);", 8.1);       // the fade is over at 8.0
}

function path2::camera::waypoint1(%this)
{
   fadeEvent(0, in, 1.0, 0, 0, 0);
}

function my_sceneEnd()
{
   fadeEvent(0, out, 0.5, 0, 0, 0);
   schedule("cameraLockFocus(false);", 0.5);
   schedule("setPlayerCamera();", 0.75);                     // black since 0.5
   schedule("setWidescreen(false);", 0.85);
   schedule("fadeEvent(0, in, 1.0, 0, 0, 0);", 1.0);
}
```

- **The end by the clock** is the moment of the last cut plus the seconds its shot is to be seen. Here `path1` begins at
  1.25 and its cut comes 8.1 s later, at 9.35; so 17.5 leaves `path2` 8.15 s before the last fade starts. Change the 8.1
  and the 17.5 together.
- **Give everything back:** the camera, the widescreen, the picture, the keys if you locked them, the player's place if
  you moved the vehicle. The order in `CA4.cs` and `ca0.cs`: fade out, wait until the screen is black (0.25 and 0.5 s
  more), then `cameraLockFocus(false);` and `setPlayerCamera();` in either order, widescreen off, fade in. Do not copy
  this part from `HE1.cs`: it changes the view 0.25 s into its 0.5 s fade [S].
- **Do not hang the way back on a waypoint alone.** A player can skip a scene in play by opening the map view, a trick
  of the speedrunners; whether the path's functions still run then is not known, a scheduled line does. `ca0.cs` works
  by the clock, `CA4.cs` and `HE1.cs` by a waypoint [S].
- At a mission's start: `onSPClientInit()`, `lockUserInput(true);` at the beginning and `lockUserInput(false);` about
  when the last fade in begins (`HE1.cs`, `ca0.cs`) [S]. The game fades in by itself 1.5 s after `onSPClientInit()` is
  called (Dynamix's comment in `ca0.cs`) [S].
- One look at a thing needs no path and no fade: `setTowerCamera(...)`, then `schedule("setPlayerCamera();", 4);`
  (`HA4.cs`) [S].
- **A scene in which the player's own vehicle acts uses a stand-in** (single player). Under a full fade: `%c =
  cloneVehicle($veh);`, `setPilotId(%c, 32);` (a `Pilot` block of your own), the player's vehicle far away with
  `setPosition()`, the copy where it stood, then `setDominantCamera(<other actor>, %c);`. The copy takes orders like any
  actor (`campaign/haunts/aa0.cs`; Mercurial, ShatteredStar, Grailen, whose mission ends there) [C; not run]. Where play
  goes on, delete the copy and bring the player back (a proposal). {HM} Sabre's `SP_Dragonfly.cs` treats an AI ship so:
  its copy flies the scene while the keys are locked, and is deleted after it [C; not run].

**What the campaign shows** is a recording, named in a block. The file lies in the campaign's own folder, beside the
missions [S]:

| Line | Block | When it plays |
|---|---|---|
| `cinematicRec = "cinHA.rec";` | `Campaign` (`campaign.cs`) | when a new campaign starts [S; R, 1.003r] |
| `endCinematicRec = "cinHB.rec";` | `MissionBriefInfo` | after the debriefing, before the next chapter: accepting it copies the name into the campaign's `cinematicRec` [S; E, retail 1.000] |
| `preDebriefRec = "cinHB3.rec";` | `MissionBriefInfo` | before the debriefing, when all objectives are completed [E, retail 1.000; not run]; one stock use, `HB3.cs` [S] |

- While a recording plays `onCinematicStart()` is not called [R, 1.003r]. A `.cs` with the recording's name is run
  (section 9, attract mode); stock's names differ (`cinHA.rec`, `cin_HA.cs`), so `cin_HA.cs` is not.
- **Write the `.rec` line only.** Nine stock missions also name a film (`endCinematicSmk = "cin_HB.smk";`), but those
  films are on Dynamix's test discs of November 1998 to January 1999 and not on the retail discs [S]. The closing films
  of `campaignEndSmk` (`human_finale.smk`, `cybrid_finale.smk`) are there.
- Record on 1.000 to 1.003, not on 1.004: `commands.md` 8, `record`.

## 3. Dedicated server configs [S]

A server config (`Server_*.cs`, the file named by `-s`) is plain assignments at its top level, and in stock 1.004 a
`function setAllowedItems()` with the `allow*` calls (stock `Server_DM_ALL.cs`'s, below). The values here are an
example, not defaults:

```
$server::Hostname = "My Server";       // under 22 characters; may be changed while running [C]
$server::Password = "";
$server::MaxPlayers = 16;
$server::FragLimit = 0;                // 0 = no limit
$server::TimeLimit = 20;               // minutes
$server::TeamPlay = false;
$server::DropInProgress = true;
$MissionCycling::Stage0 = "DM_Avalanche";
$MissionCycling::Stage1 = "DM_Lunacy";
$server::Mission = $MissionCycling::Stage0;

function setAllowedItems()
{
   exec("defaultVehicles.cs");         // every vehicle off, then the stock list on
   allowComponent(all, TRUE);
   allowWeapon(all, TRUE);
}
```

**The stock files put your place in front of the name:** they begin with `exec(serverLocation);` and write
`strcat($Location, ": CTF")` as `$server::Hostname`. Set it in `serverLocation.cs`, to something short: `$Location =
"OR";`. The 1.004 patch brings that file, with "US" in it. If your copy does not have it, write the name out in
`$server::Hostname` instead, or the name begins with a colon [S; the last point read, not run].

Retail 1.000's configs make the `allow*` calls at the file's top level instead, and its `loadMission()` never calls
`setAllowedItems()` (below, "Where the allow calls go").

**The team switches are read once, when the server starts** [E, retail 1.000 and 1.004; S]:
- **`$server::TeamPlay` and `$server::AllowTeamRed/Blue/Yellow/Purple`** (each true unless set false) are read when
  `server.cs` creates the server, before the first map loads. They fix team play, which teams a player may join, who
  is hostile to whom and which drop-point group is used, for every map the server then runs. A later change (a map
  script, the console, a mission change) does not alter them; a map's `true` did not turn team play on on a dedicated
  server [R, 1.003r].
- The stock libraries read `$server::TeamPlay` again each time they run (`DMstdLib.cs`'s `setRules()` and
  `initScoreBoard()`, `multiplayerStdLib.cs`'s `vehicle::onDestroyed` and `vehicle::onAttacked`), so a map that sets it
  changes the rules text, the scoreboard and the team-kill check, not the game's team mode [S].
- **So a team server sets `$server::TeamPlay = TRUE;` and its teams' `AllowTeam<Colour>` lines in the config,** and
  cycles maps made for those teams: stock `Server_WAR.cs` (TeamPlay, Red and Yellow `TRUE`, Blue and Purple `FALSE`),
  `Server_TDM_ALL.cs` and `Server_CTF.cs` set it true, `Server_DM_TANKS.cs` false [S]. A team the config does not set
  false is allowed.
- **`AllowTeam<Colour> = false` closes a team to players, not to AI:** Overrun's `Server_OV.cs` allows Purple only,
  and its AI attackers are Red (`setTeam(%vid, *IDSTR_TEAM_RED);`, `OVStdLib.cs`) [C].
- **With team play off** every joining player is put on Red and every vehicle is hostile to every other, its own
  colour's included [E, retail 1.000 and 1.004; R, 1.003r, 1.000]. **With it on** a joining player is put on the allowed
  team with the fewest players (a tie goes to Yellow, then Blue, Red, Purple) [E, retail 1.000 and 1.004].
- **Drops follow `$server::TeamPlay`:** on, the team's `MissionGroup\DropPointGroup<n>` (Yellow 1, Blue 2, Red 3,
  Purple 4); off, the plain `MissionGroup\DropPointGroup` (section 9, "Drop points").

**What only the Create Game screen reads** [E, retail 1.000 and 1.004; S]:
- **`setDefaultMissionOptions()` and `setDefaultMissionItems()`** are called only by the Create Game screen, when a host
  picks the map; stock `loadMission()` never calls them, so on a dedicated server the config's values count [R, 1.004;
  E, retail 1.000 and 1.004].
- **The map's `$server::TeamPlay` there picks the first choice of the screen's game-type list**; when the map does not
  set it, the choice carries over from the map picked before [E, retail 1.000 and 1.004]. The list's two choices read
  Death Match and Team Play [S]; a team deathmatch is started as Team Play.
- **`$server::AllowDeathmatch` and `$server::AllowTeamPlay` are the modes the screen offers for the map;**
  `$server::TeamPlay` is the mode played. A map that may be played either way keeps both `true` (Dynamix's
  `DM_Template.cs`: "Do not edit") [S]. A team-only map sets `AllowDeathmatch` false, and the community's TDM maps say
  why: "$server::AllowDeathmatch = false; // reds would be dropped on 1 base", `TDM_Balance_of_Power.cs`; "// no DM
  dropPoints", `SS function.doc` [C]: a map with no plain `DropPointGroup` is not to be started as a deathmatch. Stock
  `WAR_Martian_Standoff.cs`'s `setDefaultMissionOptions()` sets `TeamPlay = True; AllowDeathmatch = False;
  AllowTeamPlay = True;` [S]. No stock config sets either switch, and a server config needs neither: a dedicated server
  never reads them.
- **Leaving a team out.** In Create Game, picking a game type ticks all four team boxes again; a box is greyed (not
  hidden) for a Deathmatch game or when `$server::disableTeam<Colour>` is true, so on a map played as a deathmatch
  `disableTeam<Colour>` changes nothing the host sees. At Start the screen writes each `$server::AllowTeam<Colour>` as
  true when its box is enabled and ticked, false otherwise. So in a hosted game only `disableTeam<Colour> = true`
  keeps a team out, and a dedicated server reads `AllowTeam<Colour>` alone, never `disableTeam` [E, retail 1.000 and
  1.004]. A map that leaves a team out sets both, opposite, as nine stock maps do in `setDefaultMissionOptions()`
  (`WAR_Martian_Standoff.cs`: `$server::AllowTeamBlue = false;` and `$server::disableTeamBlue = true;`;
  `CTF_Stab_n_Grab.cs`: Red and Yellow) [S].
- **Dynamix's `CTF_Template.cs` sets all four `disableTeam<Colour>` true beside four `AllowTeam<Colour>` true** (its
  comments: `Allow` "allow the client", `disable` "allow the server", under "Edit the following") [S]. Left so, every
  team box is greyed in Create Game, so a map made from it sets `disableTeam<Colour> = false` for each team it has
  [E, retail 1.000 and 1.004]. A hosted (non-dedicated) team game needs at least two teams enabled [C].

**`$server::DropInProgress = false;`** refuses a join while a game is under way; the joining client is told
`IDSTR_SERVER_NO_DROP_ERROR`: "This server does not allow drop-in progress.  You may only join this server while a game
is being set up." [S, `gui.strings.cs`]. A game mode that lets only some players back in keeps its own state instead
[C, `OVStdLib.cs` 3.5, Orogogus, Pincushion, Dolf Kooz]:
- `player::onAdd` marks each player (`%player.OVstate = "wait";`, then `"alive"`, `"dead"`, `"tked"`);
- its `vehicle::onAdd` destroys, 3 s after it is added, the vehicle of a player who drops once the game is under way
  (a late joiner or one already killed): `schedule("healObject(" @ %vehicle @ ", -50000);", 3);` (Dolf Kooz's comment:
  "i tried 1 second but wasn't long enough"), with `Say(%player,0,"Sorry, you can't join until the next game.");`;
- it lets the drop stand when `$OVjoinGameInProgress` is set or the game has not started; a team-killed player may
  drop again.

Not known: a way to refuse a drop that keeps the player joined other than destroying the vehicle.

**Starting a co-op or team map together** [C; not run]:
- **With a fence of triggers** (Com. Sentinal's six `DED_` maps, e.g. `DED_Arctic_Infiltration.cs`): four thin triggers
  stand round the drop zone. Whoever touches one too early is put back with `redrop(%object);` and told so. The fence
  opens after `$dropZoneTime` (60 s), or as soon as all joined players have dropped in (`vehicle::onAdd()` sets
  `%player.late = false;` and checks; `player::onRemove()` checks again, so one who quits holds nobody up). The first to
  cross starts the mission, and the number of extra enemies follows the number of players. Who drops in later is
  destroyed after 1 s, with a message.
- **Without triggers:** Dungat's `MPTeamCheckBoundary()` (`multiCampaignStdlib.cs`) measures once a second how far each
  living player is from a place of the team's own; in `MTC_Into_Thick_Air.cs` that is Yellow's starting place and, for
  Red, the Nexus. 300 m warns the team (Red's warning text lacks its closing `);`), 500 m starts the game. While another team still has no player, whoever goes that far is destroyed and told to wait for somebody to join.

**The mission list** [R, 1.004 and 1.000, nobody joined]:
- **The game steps through `$MissionCycling::Stage0`, `Stage1`, ... by itself** when a mission ends (the time or frag
  limit, or a script's `missionEndConditionMet();`), and after the last stage goes back to `Stage0`. No script has to
  cycle the maps.
- **The list may be changed while a map runs,** before `missionEndConditionMet();`: Orogogus set the stage that comes
  next (`$MissionCycling::Stage1` while `Stage0` ran), the `DED_` maps set `$server::Mission` and
  `$MissionCycling::Stage0` [C] (`commands.md`, section 6). A different map for each winner is Orogogus's proposal: no
  script of the corpus does it.
- **A hub map the server comes back to** (Gen. Deathrow's `Control_Center.cs`, with help from Com. Sentinal: one floating
  drone per map, and shooting it picks the map) [C; not run]. In the hub's script, for the drone of the script class
  `impact`:

  ```
  $hub_picked = false;                                  // at the top level: false again at each load of the hub

  function impact::structure::onAttacked(%this, %attacker)
  {
     if ($hub_picked == false)                          // only the first hit counts
     {
        $hub_picked = true;
        $MissionCycling::Stage0 = "DM_Impact";          // the map picked
        $MissionCycling::Stage1 = "Control_Center";     // the hub itself
        $server::Mission = $MissionCycling::Stage0;
        schedule("missionEndConditionMet();", 5);
     }
  }
  ```

  Let the server file list no stage after `Stage1`, or that map comes in between.
- A `$server::Mission` that is not in the list is played first, then `Stage0`.
- **A stage naming a map that does not exist stops the cycle:** `exec: invalid script file <name>.cs.` and
  `loadObject: Error reading file`, then the server stays up with no mission and no fall-back to `Stage0`. Check every
  stage's name.
- **An empty last stage, `$MissionCycling::Stage6 = "";`, is written as the end of the list,** not as a map: Dynamix's
  beta server files and Rock's server files end so [S, beta; C]. It changes nothing: two maps and `Stage2 = "";`
  played A, B, A, B, A, as two maps alone did. Leave it out, as every stock 1.004 config does [S]. Not run: an empty
  stage with more maps after it.
- **`$server::TimeLimit` counts in minutes from the first drop-in** (`onMissionStart`), not from the load; while
  nobody has dropped in (nobody joined, or a player joined who never pressed JOIN GAME) it ends nothing [R, retail
  1.000 server, 1.003r client]. It does not start again at a later drop-in or when everybody leaves, and it is read
  once, when the server starts, so a map cannot change it [E, 1.004; not run]. An example and the limits:
  `servers-and-lifecycle.md`, section 4, "The time limit".

**Other `$server::` variables:**
- In stock configs: `MassLimit`, `CombatValueLimit`, `TeamMassLimit`, `TeamCombatValueLimit`, `TechLevelLimit`
  (0–128), `AllowMixedTech`, `FactoryVehOnly`, `AllowTeamRed/Blue/Yellow/Purple` [S].
- `UDPPortNumber`: no stock config sets it; stock `server.cs` uses 29001 when it is unset [S].
- `SpawnLimit`: no stock config sets it (`stdlib.cs` has it only in a comment, `//   $server::SpawnLimit = 99;`);
  `missionStdLib.cs` writes it to the mission log when it is set [S]; the engine sends it to each joining client
  [E, retail 1.000]. The manual's spawn limit is how often a player comes back after being killed (below). Not run:
  what a server does when a player reaches it.
- **`$TelnetPassword = "a long password of your own";`, then `$TelnetPort = 15000;`, open a dedicated server's console
  to a telnet program** [R, 1.004]. **Never set the port without a password,** and set the password first. It goes over
  the net as plain text, so let your firewall admit only your own address. Without a port telnet is off [C; E, 1.004].
  Give each server on one computer a port of its own: when the port is taken, telnet stays off with no message [E,
  1.004]. Stock 1.004 `console.cs` has both lines in a comment (a port "greater than 10000 and less than 65000"), and
  Dynamix's lead programmer gave them for `autoexec.cs` (his .plan page, 22 June 1999) [S]; community guides put them in
  the server file [C].
- Seen in community configs [C]: `$server::NoneDedicatedPlayerLimit`.
- `$CmdLineServer` is true on a dedicated server; server mods test it before doing server-only work.
- A function a config defines stays defined at every mission change (only callbacks are deleted: section 7), so a
  server-wide function (a `remoteEval` target, say) can live in a file the config `exec`s
  (`servers-and-lifecycle.md`, what survives a mission change).

**`$server::dynamix = true;` and `$server::wonnet = true;`** on the host each put a logo before the server's name in a
client's JOIN GAME list: a red "Dynamix" logo, a red "WON" logo (the mark the public WON servers carry); with neither
set there is none [R, 1.000 server, 1.003r client, each set at the map file's top level]. Not run: both at once, set in
a server config, a 1.004 server, any effect besides the list. Stock `gui.strings.cs` names the two pictures,
`IDBMP_ICON_WON` (`icon_won.bmp`) and `IDBMP_ICON_DYNAMIX` (`icon_dyn.bmp`) [S]. No stock script sets either; 12
community maps (7 of them D.I Juice's) carry `// $server::wonnet = true;`, commented out [C].

**What the host's fields mean, in Dynamix's manual** (the Pilot Guide's Host Menu pages; the manual names no variable,
so each field is matched to the `$server::` variable of the same name by name only) [S, Pilot Guide]:
- the time limit is in minutes, blank for none; a multiplayer game lasts 24 hours (1,440 minutes) at most;
- the frag limit is kills by one player, and ends the game;
- the spawn limit is how often a player comes back after being killed; then "the game will end for that particular
  player";
- the tech level, combat value and mass limits are per vehicle; combat value and mass can be set per team too;
- at least two teams; drop in progress lets players enter a game already running; factory vehicles only allows only
  the preset vehicles;
- a dedicated server holds "about twice as many players" as a hosted one; a host sets up the vehicles before creating
  the server, as loading vehicles and components while hosting lags the players.

**A `$server::` switch does what its name says when `TRUE`, and the opposite when `FALSE`.**
**`$server::AllowMixedTech = TRUE;` lets human vehicles use Cybrid components and Cybrid vehicles human ones; `FALSE`
keeps each to its own,** as the manual's Vehicle Depot page says (it lists the other side's components "when the Tech
Mixing option is utilized"). It is a top-level line of the config: the two stock Cybrids-against-humans configs
(`Server_CVH_CTF.cs`, `Server_CVH_CTF_Limited.cs`) set `FALSE` ("no tech mixing", Dynamix's comment on such a map,
`CTF_Titanic_Assault.cs`), the other CTF configs `TRUE` [S]. The manual's Host Menu sentence, "If this option is
enabled, Cybrid vehicles are not allowed to use human components", reads the other way round.

**From Dynamix's patch readmes** (1.003 and 1.004) [S; not run unless said]:
- **`$server::TeamDamage = false;` turns off damage between team-mates.** 1.003 has team damage on by default, 1.004
  off. Set it at the top of the `Server_*.cs` config (dedicated) or the map script (hosted), or in `autoexec.cs` for
  every mission. In the 1.004 code "off" cuts friendly damage in multiplayer to 1 percent, not to none, unless
  `$server::TeamDamage` is true; in single player the cut is to 10 percent. "Friendly" is every pair that is not
  hostile: two red players of a deathmatch too, once the map has called `setHostile()` (`commands.md` 4). It also cuts
  what a script's `damageArea()` does to a structure in the same way [E, 1.004; not run] (`commands.md` 2). Retail 1.000
  has no such variable [E]; no stock script sets it [S]; about 200 community scripts set it [C].
- **Since 1.003 `allowVehicle(all, false)` acts on every vehicle,** cheat vehicles included, so `allowVehicle(all,
  false); allowVehicle(30, true);` allows only Emancipators. Earlier it left the cheat vehicles allowed.
- **`disallow.cs` is not run by the game in 1.003r or 1.004.** The 1.003 readme says it is "called on the server
  *after* the mission is setup and after any server scripts are called, so that it has the last word on what vehicles
  are allowed", disallowing the cheat vehicles by default. The German disc's `scripts.vol` holds one: 47 lines such as
  `allowVehicle( 9, false);`, under the note that some shipped maps call `allowVehicle(all,true);`, which undoes them;
  a fresh 1.004 install has none [S]. Sierra's Starsiege Players site offered nearly the same list (its author is not
  named). No stock script `exec`s it, and a loose `disallow.cs` (in the game folder or in `scripts\`) did not run at
  the first load, at a mission change, or with a player joined and dropped in [R, 1.004 and 1.003r]. A script
  that wants one `exec`s it: the community map `DM_Prometheus.cs` (NIFKIN) does, after `exec("defaultVehicles.cs");`,
  but in its `setDefaultMissionOptions()`, which only the Create Game screen runs [C].
- **1.004: "All vehicle data is now downloaded from the server".** A server admits only 1.004 clients unless
  `$allowOldClients = true;` (stock `console.cs` sets it `false`), which gives up that protection. Cheat commands such
  as `allowWeapon` no longer work from a multiplayer client; the server reaches them with `focusServer()` "for the
  purposes of setting up mods". Known issue: vehicle values are not reset between multiplayer sessions, so a client
  that played a modded 1.004 server can keep some of them on a 1.003 server.
- 1.004: chat wav files longer than 15 seconds are ignored; `ignorePlayer(id, true|false)` blocks a player's chat, with
  the id from `playerList()`.
- 1.004, read in its code [E, 1.004, not run]: text in the Internet Chat (IRC) is no longer read for markup tags,
  except fonts; a private "to target" chat sent with no target no longer goes to everyone.

**The `allow*` keywords** [S]:
- `allowVehicle`: `all all_tanks all_hercs all_human all_cybrid display`, or a vehicle id (section 6);
- `allowWeapon`: `all all_common all_human all_cybrid all_alien all_ammo all_energy all_locking display`, or a weapon
  id (stock `Server_TDM.cs`: `allowWeapon(all, FALSE);` then `allowWeapon(101, TRUE); //Laser` and one line per
  weapon); `allowWeapon(all, TRUE)` allows every weapon id;
- `allowComponent`: `all all_common all_human all_cybrid all_alien display`.
- `TRUE`/`FALSE` and `true`/`false` are the same, and the keyword may be bare or quoted: stock writes
  `allowComponent(200, TRUE);`, `allowComponent("all", true)` (retail 1.000) and `allowVehicle(all, FALSE);` [S].
- A client cannot use a vehicle the server disallows, whatever its own `defaultVehicles.cs` says [C].

**Where the `allow` calls go, and who has the last word** [S, C]:
- **Stock 1.004's configs put them in `function setAllowedItems()`** (`Server_ATR_DM.cs` and the others), under the
  comment "These items will be allowed by default -- your mission script can change these by calling allowVehicle,
  allowComponent, or allowWeapon"; so do 98 community server files. Retail 1.000's make the same calls at the file's
  top level, once when the server starts [S].
- **1.004's `loadMission()` calls `setAllowedItems();` just before `exec(<map>.cs)`** [S, 1.004]. So the config's list
  is set again at every mission, and a map's own calls at its top level, run after it, win: ShatteredStar's
  `MvI_BridgesSS.cs` calls `setRules();` at its top level, which disallows single ids (`allowComponent(845,FALSE);
  //scap`) and says so in its `setGameInfo` text [C].
- **A resetting `setAllowedItems()` makes each map's list stand alone.** The 40 community configs of one form, and stock
  1.004's `Server_DM_ALL.cs`, `Server_CTF_ALL.cs` and `Server_TDM_ALL.cs`, open it with `exec("defaultVehicles.cs");
  allowComponent(all, TRUE); allowWeapon(all, TRUE);` (the skeleton above), so no map's list carries into the next
  mission [S, C]. Every stock 1.004 config's `setAllowedItems()` turns all vehicles off first (`allowVehicle( all,
  false);`, or `exec("defaultVehicles.cs");`, which does), so a map's own `allowVehicle(9, true)` does not carry into
  the next map [S, read from the code; not run].
- **Stock `defaultVehicles.cs` turns every vehicle off and on again one by one** (`allowVehicle( all, false);   //
  first turn them all off`), leaving off the Flyers (9, 18, 19, 91-93, 110, 111, 130-132), the drones and the
  single-player, cinematic, pirate and special ids (27-29, 40, 42-45, 50, 51, 60-73, 90, 94-96, 133-138, 150) [S,
  stock 1.004's `multiplayer\defaultVehicles.cs`, added by the 1.004 patch; Dynamix's German disc's copy leaves 41 off
  too]. So the reset form turns the Flyers off on every map; a map that wants them allows them itself (section 6). The
  copy in M.I.B.'s Flyer Pack (`FlyerPack.zip`) opens with `allowVehicle( all, true);` under the same comment and
  allows the Flyers 9, 91 and 93 [C].
- **Under a retail 1.000 config, and in a hosted game, nothing sets the list again between missions** (1.000's
  `loadMission()` has no `setAllowedItems()` call; stock `console.cs`'s client branch defines `setAllowedItems()`
  empty), so a map's call stays in force on the next map unless that map or the config sets it again [S, read from the
  code; not run].
- **A map that defines its own `setAllowedItems()`** replaces the config's: functions are not deleted at a mission
  change, so on 1.004 the map's version is the one called before every later map [S, read from the load order; not
  run].
- **A server that bans an item for every map** puts the ban in `setAllowedItems()`, after the reset, and runs maps that
  do not allow it again.
- **`setDefaultMissionItems()` is not that place.** Dynamix's comment over it: "called by the create multiplayer shell
  to initialize the vehicle, component, and weapon list" (`multiplayerStdLib.cs`; its body is empty in 1.004, three
  allow-all lines in retail 1.000), the Create Game screen. Stock `WAR_Martian_Standoff.cs` bans four components there
  (`allowComponent( 830, FALSE );` and 831, 840, 914); retail 1.000's two City_on_the_Edge maps allowed all there
  (`CTF_City_on_the_Edge.cs`: `allowVehicle("all", true); allowComponent("all", true); allowWeapon("all", true);`;
  the 1.004 patch took the function out of both) [S].

**What a ban does not reach** [R, retail 1.000 server, 1.003r client]:
- **AI vehicles a script makes.** With `allowWeapon()` false for all of an Olympian's weapons (105, 107, 115; the
  `display` list showed them gone), an AI Olympian made by `newObject()` and one made by `loadObject(name,
  "Olympian.fvh")` kept them and hit with them (their stored files hold the stock loadout). Pincushion said the same in
  the tJY thread "OV - Overrun": "you can ban the Sguns (or anything) for players but the AI (including turrets) will
  still use them" [C]. Not run: turrets.
- **A player's vehicle that already carries the item.** Banned while the vehicle was in the field, it kept every
  component and weapon and went on hitting with them; after a mission change to a map that makes the same bans, the
  player dropped again with the same saved vehicle, with no message box, everything fitted and firing. Not run:
  whether the vehicle depot refuses a banned item when a player builds or changes a vehicle there.
- **So a script that keeps an item out of the field reads what a vehicle carries in `vehicle::onAdd()`.** Gen. Raven's
  Console Stuff, under "Ban Inviso Predators" ("Kills on spawn if they have a Predator with Carlam armor"), walks
  `getComponentCount(%v)` and `getComponentId(%v,%i)` and for id 926 gives
  `healobject(%v,-50000);messagebox(%p,"Inviso-Predators are not allowed in this server.");` (as printed there, its
  `while` loop lacks the `%i++`; his `CTF_Dark_Side.cs` has the loop whole, for the cloaks 830 and 831) [C]. Item checks
  mostly kill at once in the handler; `DF_SkillTest-r.cs` does it 3 s later by `schedule()`, after a `messagebox()`.
  Most delayed kills in `vehicle::onAdd()` are not item checks: they are for a player who joins late (1 s, Com.
  Sentinal's `DED_Defend_Alexandria.cs`; 3 s, `OVStdLib.cs`, above) [C]. `loadMission()` deletes `vehicle::` callbacks
  before each map (section 7), so such a check is part of each map's chain, not of the config. A server-wide way that
  needs no line in the map: one more line at the end of `loadMission()` in a loose copy of stock `stdlib.cs`, as [OF]
  Pincushion's InstantAI is installed (`exec("iai\\iai.cs");`) [C]. The file it names runs at every load, after the map
  script and `onMissionLoad()`, so its `vehicle::onAdd()` replaces the map's: copy the lines you keep. An
  `allowComponent(840, FALSE);` in it would come after the map's top-level calls (a proposal, not run). A map can still
  make an allow call later than that: `onMissionStart()` runs at the first drop-in, after all of `loadMission()`, and
  one map, Com. Sentinal's `IHI_Games.cs`, calls `allowvehicle(150,true);` there [C]. Not run: what such a late call
  changes.
- **To delete the forbidden vehicle instead of destroying it, schedule the `deleteObject()` a moment later:** Starsiege
  Nova's `Nova::checkVehicleValid()` tells the player why with `messageBox()` and deletes after 0.05 s, "Don't delete it
  too fast else Starsiege explodes" (PlagueDog) [C; not run]. Do not copy its loop: `getComponentID(%id, %iter++)`
  skips component 0.
- **A warning first:** 10 s after the first offence ShatteredStar's `cinnamon.cs` destroys the vehicle and warns the
  player; the second is meant to kick [C; not run]. Set such an "already punished" flag inside the branch that found the offence:
  his is set before the test, so only a vehicle's first weapon is ever judged.

## 4. Settings files read at start-up [S]

| File | Holds |
|---|---|
| `quickchat.cs` | `function QuickChat1()` … `QuickChat9()`, each one `say(...)` call. The client also calls `InitQuickChat()` if the file defines it, at each join, in the wait room [E; R, 1.003r client] |
| `deathmessages.cs` | `$deathMessage::genericCount`, `generic0…`, `activeCount`, `active0…` (killer `%s` first), `passiveCount`, `passive0…` (victim first). **A file of your own keeps the three counts:** without them a death message ends the server (`commands.md` 9) |
| `censor.cs` | `$censor::word0`..., lower case, the longest form of a word first. The words are blanked in the chat of the player who has the file, with Options, "Censor Chat Messages" on. Adding `<r`, `<y`, `<s`, `<l`, `<b` there protects that player from chat lines that hang the game (`patterns.md` 8) [C; R, retail 1.000]; it protects nobody else |
| `autoexec.cs` | the user's start-up file, loose in the game's `Scripts` folder (not in `scripts.vol`): runs `defaultPrefs.cs`, sets the `$Console::*` settings and binds Dynamix's alt camera views (below) [S] |
| `keyMaps\*.cs` | `newActionMap(Herc)` / `editActionMap(Herc)` then `bindAction(keyboard0, make\|break, [shift\|control\|alt,] key, TO, IDACTION_NAME [, value])` |
| `master.cs` | the master server lists, the broadcast addresses and the ping settings (below) [S] |
| `motd.cs` | `$motd`, the message of the day: each time a player joins a non-campaign game the server runs `exec("motd.cs")`, sends `$motd` to that player alone with `say`, then calls `player::onAdd` |
| `defaultVehicles.cs` | `allowVehicle(id, bool)` lines for local games (section 3) |
| `defaultPrefs.cs` | the Options screen's settings, written by the game (section 4.1) |
| `playerPrefs.cs` | the player's `$client::*` values, written by the game (below) |
| `ircdefaults.cs`, `datIRC.cs` | the Internet Chat (IRC) client's settings and preset channels (section 4.2) |
| `prefs133.cs` … `prefs333.cs` | seven detail presets, run by the exe at a first start (section 4.1) |

**`autoexec.cs`** [S, stock `autoexec.cs`]:
- It runs `if (isFile("defaultPrefs.cs") != "") exec("defaultPrefs.cs");`. That test is always true, as `isFile`
  returns `"True"` or `"False"`, so the `exec` is always tried [E, 1.004].
- Dynamix's alt camera views are nine lines, from `bind( keyboard, make, alt, 1, to, "flybyCamera(5, -6, 40, 2);");`
  to `bind( keyboard, make, alt, 9, to, "focusCamera(player);");`. 1.004's also binds `alt, f5` to
  `"meModetoggle();"` and turns the console on when `$me::enableMissionEditor` is set.
- Community copies add `Console::enable(true);` (][)ull's Player Admin) [C]. A key bind made with `bindCommand` goes in
  the player's key map, not here (`client-server.md` 4).
- **A client script sets a `$pref::` or `$IRC::` value below the `exec` of `defaultPrefs.cs`:** the later line wins.

**`master.cs`** (stock: a loose file in `Scripts`) [S]: `$Inet::Master1` to `3` (`"IP:ss1m1.masters.dynamix.com:29000"`
... `ss1m3`), `$inet::IPBroadcast1 = "IP:broadcast:29001";`, `$inet::IPXBroadcast1 = "IPX:broadcast:29001";`, and under
`# times here are in ms` `$pref::maxConcurrentPings = 20;`, `pingTimeoutTime = 1500;`, `pingRetryCount = 2;`,
`maxConcurrentRequests = 10;`, `requestTimeoutTime = 3000;`, `requestRetryCount = 2;`. A replacement keeps them all
(Artimae's 2013 community copy does, with new master addresses [C]). Which master servers are live is not in the
scripts: a pack takes the addresses its community gives. Stock `console.cs` runs `exec( "master.cs" );` before
`exec( "datLoad.cs" );` (section 7), so a value `defaultPrefs.cs` also holds replaces `master.cs`'s.

**When you edit the addresses** [E, 1.004; not run]:
- **Each begins with `IP:`,** as in `"IP:master.example.org:29000"`. A line without it is passed over with no message; a
  community copy of 2021 has two such lines [C].
- **Number them from 1 with no gap.** A public server reports to all of them up to the first number that is empty.
- **Put one that is alive in `Master1`.** The join screen asks only the first filled one of `Master1` to `Master3`, and
  goes on to the next only when that one does not answer. When its name no longer exists, the join screen stands still
  while it is looked up, then nobody is asked and the list stays empty.
- **Take dead names out:** each costs a public server a freeze (`servers-and-lifecycle.md`, section 7).
- **Keep the ping settings small.** The join screen asks for the servers' details only when no ping is open any more, so
  one game server that does not answer holds the whole list up for `pingTimeoutTime` times (`pingRetryCount` + 1): 4.5 s
  with stock's values, 12 s with that copy's 3000 and 3.

**`playerPrefs.cs`** [S, R]:
- The player's `$client::*` values in name order, written by the game (the exe holds
  `export("$client::*","playerPrefs.cs");` [E]; no stock script writes it): `$client::Name`, `SquadName`, `Team`,
  `Vehicle` (a vehicle file, `"Myrmidon2.veh"`), `InputConfig` (`"Keyboard_Mouse.cs"`), `ConnectionType`, `ConnectTo`
  (`"IP:<addr>:<port>"`), with `$client::autoDrop` first when set [R], and the column widths of the game's lists,
  `$client::GFLServerList0` ... (with `...Pos0`, `...Sort`, `...SortInc` in a later form).
- Names are not case-sensitive (SKILL.md 1.1): the file writes `$Client::Camera` and `$client::Name` side by side.
- **Keep the call sign to plain letters:** one with an accent can cost the player his saved name and vehicle
  (`commands.md` 8, `export`).
- It holds no `$pref::` value; two installers ship one (ATR 2's `Starsiege/playerPrefs.cs`, Nightfall 1.1's) [C].
- Stock `stdlib.cs`'s `loadPlayerPref()` runs it, `if( isFile("playerPrefs.cs")) exec( "playerPrefs.cs" );`, at each
  entry to the vehicle bay [S, R]; no other stock line runs it. The game first calls it at the main menu, after
  `master.cs` and `autoexec.cs` have run [R, 1.004, 1.003r and 1.000 clients]. So a line in those two files that needs
  `$client::name` goes below an `exec("playerPrefs.cs");` of its own, as in Starsiege Nova's `Nova_start.cs`:
  `if(isFile("defaultPrefs.cs")) { exec("defaultPrefs.cs"); exec("playerPrefs.cs"); ... }` [C]. Test for the file first,
  as `loadPlayerPref()` does (above): before the game has written it once it is not there. The name read there is the
  one last written to it, so a name changed in this session reaches such a line at the next start (a reading; not run,
  nor what the name reads there without the `exec`). One run saw the game rewrite the file at the press of JOIN GAME [R,
  1.003r client]; its other moments are not known.

### 4.1 `defaultPrefs.cs` and the detail presets

- **What it holds:** the Options screen's settings, `$pref::*` then `$IRC::*` assignments in name order, each value in
  quotes as text (`"0.0"`, `"True"`, `"10"`; the stock presets write them so too) [S].
- **Who writes it:** the game, all `$pref::*` and `$IRC::*`, at the main menu's Quit, from the Options screen, from the
  in-game prefs pop-up and at the first start; a dedicated server never writes it [E, 1.004: the only writers found].
  Stock `stdlib.cs`'s `saveDefaultPrefs()` holds the same, `export("$pref::*","defaultPrefs.cs");
  export("$IRC::*", "defaultPrefs.cs", true);`; no script calls it [S].
- **Who runs it:** `autoexec.cs`, at start-up, on a dedicated server too (section 7); on a client the engine also runs
  it once earlier, at the splash screen, before `master.cs` and `autoexec.cs` [R, 1.004, 1.003r and 1.000 clients]. A
  client script sets a pref below `autoexec.cs`'s `exec` of it. The Options screen's CANCEL runs the file once more, so
  a pref that a script has changed since the start goes back to its saved value [E, 1.004; not run].
- **Empty values take the engine's defaults:** a fresh stock folder's file sets `$pref::PacketRate = "";` and
  `$pref::PacketSize = "";` [R, retail 1.000 and 1.004], which the engine reads as 10 and 200 [E, 1.004].
- **The detail presets:** on a start with no `defaultPrefs.cs` (the first start, or after the file was deleted) the exe
  measures the processor's clock in MHz (one with no clock counter counts as 166), runs `exec("IRCDefaults.cs");`,
  then a preset, then `saveDefaultPrefs();` [E, retail 1.000]. Up to 140 MHz `prefs133`, 172 `prefs166`, 210
  `prefs200`, 240 `prefs233`, 280 `prefs266`, 310 `prefs300`, 450 `prefs333`. Above 450 MHz retail 1.000 runs
  `exec(prefs0);`, a file the game does not ship, so the sliders keep the exe's own values (not run). The Options
  screen's DEFAULT button measures again and runs `exec("Prefs%i.cs");` and `exec("IRCDefaults.cs");` [E, retail
  1.000]. A player's own `defaultPrefs.cs` is therefore never replaced by a preset at a start. The Pilot Guide:
  "Starsiege auto-detects your system capabilities the first time you run the game and sets your initial defaults
  accordingly" [S].
- **The seven presets** (`prefs133.cs` … `prefs333.cs`) set the four detail sliders (scenery, vehicle and effects
  `"0.0"` in 133 and 166, then `0.45`, `0.59`, `0.69`, `0.85`, `0.95`; `autoDetail` `0.0` to `0.3`) and the same other
  options (`packetRate` `"10"`, `RecordTimeOut` `"0"`, the volumes); no script runs them [S].

**Each name and its Options label** (matched by name only, from `gui.strings.cs` and the Pilot Guide's Options pages)
[S]:

| Name (`$pref::`) | Options label, values |
|---|---|
| `sceneryDetail`, `vehicleDetail`, `fxDetail`, `autoDetail` | the Graphics sliders SCENERY DETAIL, VEHICLE DETAIL, SPECIAL EFFECTS DETAIL, AUTO DETAIL AGGRESSIVENESS (`"0.0"` to `"1.000000"`) |
| `softwareTranslucency` | object translucency (software only) |
| `waitForVSync` | SYNC WITH MONITOR REFRESH (hardware only; in 1.004 it acts only under Glide [E, 1.004]) |
| `chatCensor` | CENSOR CHAT MESSAGES (the words of `censor.cs`, cut from incoming chat) |
| `backturnReversed` | INVERT REVERSE TURN |
| `packetRate` | PACKET RATE, 4-15 a second, 10 by default |
| `PromptToRecord`, `RecordTimeOut` | the Recordings option (`RecordTimeOut` in minutes, 0 for no limit) |
| `Display::gammaValue` | GAMMA |
| `CDAudioOn`, `CDAudioVolume`, `2DAudioVolume`, `3DAudioVolume`, `playShellMusic` | the sound settings |
| `SoundSystem` | None, Direct Sound or Direct Sound 3D (`useDSound`, `useDSound3D`, `useAureal3D`, `useLive3D` beside it, by their names the sound drivers) |
| `GWC::SIM_WINDOWED_DEVICE`, `SIM_FS_DEVICE`, `SIM_IS_FULLSCREEN`, `SIM_FS_WIDTH`, `SIM_FS_HEIGHT` | the display settings |
| `OpenGL::*`, `mipcap`, `3DCardType` | no Options label |

**What some of them do, in runs and readings:**
- **SCENERY DETAIL is the detail of the terrain as well, and the setting that moved a client's frame rate most:** at 0
  the ground is a few very large squares, the hills at the horizon are gone, and the frame rate was many times that at 1
  (268 against 11 to 13 fps, facing the length of a flat map) [R, retail 1.000 client and server, OpenGL, one PC]. **The
  slider limits how far the ground reaches:** 500 m at 0, 5,000 m at 0.5, 10,000 m at 1. A map whose own view is shorter
  keeps its own [E, 1.004]. So on the map of these runs, with a view of 4,000 m, the ground is drawn in full from about
  0.4 up: 0.398 and 1 drew the same terrain (12,016 polygons a frame). Below that the polygons fall steadily with the
  setting (0.3: 10,182; 0.2: 6,333; 0.1: 2,300; 0: 358) [R, same]. Set by a client script in play
  (`$pref::sceneryDetail = 0;`, later `= 1;`) it acted within a second, both ways, with no menu or call [R, retail 1.000
  client; not run: the slider moved in play, a hilly map, AI or buildings in view]. On the client the ground in view
  costs more frame time than the buildings on it (section 9, "Sensorable"); the counters behind these figures:
  `client-server.md`, section 5.
- **These frame rates are of a retail 1.000 client; 1.004 should do better under OpenGL.** 1.000 and 1.003 paint every
  piece of ground twice, 1.004 once, with a routine of its own [E; not measured]. Its readme speaks of a considerable
  gain on the TNT cards of the time [S].
- **`$pref::autoDetail`** set to 0, 0.3 or 1 in `defaultPrefs.cs` moved no detail pref and no polygon count while the
  client stood still [R, retail 1.000 client; not run: moving, a lower frame rate].
- **A lower `packetRate` makes a client lag more:** 4 against the stock 10, set by the client's script at the main menu
  before the join, doubled the time from the client to the server and back and the gap between where the client and
  the server had its moving vehicle; the frame rate stayed the same [R, retail 1.000 server, 1.003r client, one PC].
  A dedicated server sets `$pref::PacketRate` and `$pref::PacketSize` in its server file (section 7).
- **Of the server's and the player's packet settings the lower one counts** [E, 1.004]. `$pref::PacketRate` is packets a
  second (1 to 30, 10 when unset), `$pref::PacketSize` bytes in a packet (100 to 450, 200 when unset); a value outside
  is moved to the nearest limit. So the most the game allows needs both lines, `$pref::PacketRate = 30;` and
  `$pref::PacketSize = 450;`, in the server file **and** in each player's `autoexec.cs`, below its `exec` of
  `defaultPrefs.cs`, before the join (the Options slider ends at 15). What it changes in a big fight:
  `starsiege-ai-pilots`, section 6.
- **A dedicated server sends a player about 20 packets a second at most,** one each time round its loop [E, 1.004]: the
  loop runs about 21 times a second [R, retail 1.000], about 30 under Wine on Linux [R, 1.004]. With the two lines above
  that is about 9 KB a second of upload for each player in a big fight [R, a modified 1.003 build at the stock limits].
- **Do not leave the PACKET RATE box empty.** OK takes 4 to 15 only, but the empty box has stored 0 as soon as the
  cursor leaves it, and the key map buttons lead away without a check. A game hosted then sends one packet a second
  [E, 1.004; not run]. `echo($pref::packetRate);` shows the value.
- **`GWC::SIM_FS_DEVICE`** written as `"Glide"` or `"Software"` into `defaultPrefs.cs` before the start changed the
  device the game drew with; set by a script at the main menu, before a join, it changed nothing [R, retail 1.000
  client]. Scripts that switch the device also call `setFullscreenDevice()` (`client-server.md`, section 5).
- **`$pref::OpenGL::VisDistCap` does nothing in 1.004:** the name is there and nothing reads it [E, 1.004]. In 1.003 it
  is one more limit on how far the ground is drawn under OpenGL [E, 1.003]; on a retail 1.000 client 750 in place of
  4000 did not change the frame rate [R, retail 1.000, one run]. On a 1.003 or 1.003r client the value comes from
  `scripts\3DHardwareCard.cs`: at the splash screen the game runs the function that file names for
  `$pref::3DCardType`, `OptionsVideo::setUpGenericOpenGL()` for an unknown card, and it sets 750; community packs
  changed the file to 4000 [S, C; E, 1.003; not run]. How far a 1.004 player sees: section 9, "How far a player sees".
- **Colour steps in the sky or in smoke:** under OpenGL the game rounds its pictures to 32 steps of each colour, 16 in
  see-through ones. `$pref::OpenGL::Use32BitTex = true;`, set before the start, is Dynamix's switch for all 256; it is
  off by itself [E, 1.004; not run]. Leave `$pref::OpenGL::AlwaysRGBA` false on 1.004: with it on, the light and shade
  on buildings come out in wrong colours [E, 1.004; not run].
- **No shadows under the vehicles?** VEHICLE DETAIL (`$pref::vehicleDetail`) at 0.5 or lower gives none; between 0.5 and
  1 the distant vehicles lose theirs first. `$pref::neverDrawShadows = true;` takes away every shadow. A flyer never
  has one, nor has a vehicle whose model is more than 20 m in radius [E, 1.004; not run].
- **SPECIAL EFFECTS DETAIL (`$pref::fxDetail`):** dust clouds are drawn only from about 0.92 up, and 1,500 m away at
  most; debris gets no denser above 0.7 [E, 1.004; not run]. Lens flares (the light spots when you look at the sun):
  stock `CA4.cs` takes 0.91 for their limit (below) [S], a reading of the program gives 0.7 [E, 1.004]. At 1 all three
  are drawn.
- Stock `console.cs` sets `$pref::canvasCursorTrapped=false;` on a command-line server (with the console on) [S].
- **A stock mission changes one in play:** in its cinematic, when scenery detail is under 0.3 and effects detail 0.91
  or more, `CA4.cs` sets `$pref::fxDetail   = 0.8;` and puts the player's value back 20 s later (`$fxDetail =
  $pref::fxDetail;` first, then `schedule( "$pref::fxDetail = $fxDetail;", 20.0);`) [S].

### 4.2 `ircdefaults.cs`, `datIRC.cs`: the Internet Chat settings

All client side: no map, server or mod script of the corpus reads or sets a `$IRC::` value [S, C].
- **`ircdefaults.cs`** (in `scripts.vol`, `// Default IRC values`) sets `$IRC::Server = "";`, `$IRC::ServerPort =
  6667;`, `$IRC::NickName = "";`, `$IRC::RealName = "Starsiege Player";`, `$IRC::AutoReconnect = true;`,
  `$IRC::ShowJoinLeave = true;` [S] (the German disc's `RealName` is `"Starsiege-Spieler"`, the French `"Joueur de
  Starsiege"`). No script execs it: the exe runs it only on a start with no `defaultPrefs.cs`, before the detail
  preset (section 4.1), and from the Options screen's DEFAULT button [E, retail 1.000].
- **`datIRC.cs`,** the last `exec` of stock `datload.cs` (after `autoexec.cs`), defines the preset channels as data
  blocks, `IRCChannel channel1` ... `channel6`, each with `name` and `topic`: `#Starsiege`, `#Starsiege-Beginners`,
  `#Starsiege-Multiplayer`, `#Starsiege-Squads`, `#Starsiege-Tactics`, `#Starsiege-Troubleshooting` [S]. Every
  `IRCChannel` block of the corpus is named `channel` and a number, 1 to 7 [S, C]. Not known: whether a block numbered
  8 or more is listed, and which of two blocks of one name stands.
- **The game writes every `$IRC::` value into `defaultPrefs.cs`,** and a copy it wrote also holds `$IRC::MsgHistory
  "50"`, `$IRC::OnInSim "True"`, `$IRC::Server1 "irc.dynamix.com"`, `$IRC::Port1 "6667"` [C]. `Server<n>` and
  `Port<n>`, numbered from 1, are the CHAT SERVER LIST: read by the connect box's server list and the Options screen,
  written when the Options screen is left [E, retail 1.000]. Stock `gui.strings.cs` names the defaults
  `IDSTR_DEFAULT_IRC_SERVER` `"irc.dynamix.com"`, `IDSTR_DEFAULT_IRC_PORT` `"6667"`, `IDSTR_DEFAULT_IRC_SERVER2`
  `"irc.won.net"` [S].
- **Each name and its label** (by name only: `gui.strings.cs`, the Pilot Guide's Chat page and its Internet Chat connect
  screen) [S]: `NickName` NICKNAME:; `RealName` REAL NAME: (shown at a channel's join and leave and to `/whois`);
  `AutoReconnect` AUTOMATICALLY RECONNECT:; `ShowJoinLeave` the connect box's "show join/leave messages"; `Server` and
  `ServerPort` the server picked in the connect box's list (irc.dynamix.com:6667 is always in it; the Pilot Guide: it
  "may not be modified or removed"); `OnInSim` the Chat page's DISCONNECT FOR NETWORK GAME: (`IDSTR_DISCONNECT_IN_SIM`):
  true is No, stay connected; false is Yes, and the host and join screens disconnect the chat when a game starts only
  if it is false [E, retail 1.000]; `MsgHistory` has no label.
- The exe also reads `$IRC::LogFile`, `$IRC::UseLogFile`, `$IRC::censorChannel` and sets `$IRC::InviteChannel`,
  `$IRC::InvitePerson` when the player is invited [E]; no script of the corpus names them.
- **A community `master.cs` sets IRC values too** (Artimae's 2013 update): a seventh channel, `IRCChannel channel7{ name
  = "#wtc"; topic = "Connect to the new IRC channel."; };`, `$IRC::Server1 = "irc.dynamix.com";`, `$IRC::Server2 =
  "irc.freenode.net";`, `$IRC::NickName = $client::name;` (its comment: "Name you currently use in game is
  automatically set as your IRC Nickname") [C]. `master.cs` runs before `datLoad.cs`, whose `autoexec.cs` runs
  `defaultPrefs.cs` and whose last line is `datIRC.cs` [S]. So `channel7` stands beside `datIRC.cs`'s six (another
  name), but any `$IRC::` value `defaultPrefs.cs` holds replaces `master.cs`'s; as the game writes every `$IRC::` value
  into that file, a `master.cs` line such as `$IRC::NickName` stands only until the file has been written once [S,
  read from the order; not run]. A line in `autoexec.cs` below its `exec` of `defaultPrefs.cs` comes later.

## 5. Stock library helpers [S]

Each is defined in one stock library and is there once that library has run [S]: `stdlib.cs`, loaded at start-up and
kept all session, holds `kick` (`net::kick(%playerId, %reason);`); `missionStdLib.cs`, which `loadMission()` loads
before every map, holds the ambient sound sets, the alarm sounds, `checkDistance`, `checkBoundary`, `cycleNavPoint`,
`missionLog` and the nav helpers; `exec("multiplayerStdLib.cs")` adds `randomTransport` to `antiTeamKill`, the
team-hit penalty and the `Zen::` pads; `DMstdLib.cs` or `CTFstdLib.cs` the scoring functions (the last row):

| Function | Use |
|---|---|
| `randomTransport(%obj, %x1, %y1, %x2, %y2)` | teleport to a random spot in the rectangle, with sound and fade: `setPosition()` 1 s later at `getTerrainHeight(%x, %y) + 60`. Its comment and Dynamix's `STDLIBIN.DOC` say 40 m; the code, which is what runs, adds 60 [S]. **Scripts from the betas call it with seven arguments** (the object, then x1, y1, z1, x2, y2, z2): in 1.004 take the two z values out, or the vehicle lands in the wrong place [S; read, not run]. To one fixed spot: "Teleports", below |
| `warp(%obj1, %obj2)` | move obj1 to obj2's position |
| `withinDistance(%obj1, %obj2, %distance)` | true/false |
| `blast(%exploder, %range, %damage [, %exclude])` | damage players' vehicles within `%range` of an object, falling off linearly to 0 at `%range`; vehicles only (use `damageArea` for structures); it calls `resetLastHitBy()` before each `damageObject()`, so nobody is credited [S]: a vehicle it destroys is its own `%destroyer` [E, 1.004; not run] |
| `dropMeteor(%type, %rate, %count, %xHigh1, %yHigh1, %xHigh2, %yHigh2, %xLow1, %yLow1, %xLow2, %yLow2)` | a meteor shower (below) |
| `bigExplosion(%this)` | an effect |
| `timeDifference(%t1, %t2)` | "1 minute, 32 seconds" text |
| `getFullPath(%object)` | `MissionGroup\...\name` |
| `saveMission("multiplayer\\<map>.mis")` | `stdlib.cs`, retail 1.000's too: writes `MissionGroup` as it stands, with what a script added to it, into that `.mis` [S, C]. On a hosted game's console: `focusServer();saveMission("multiplayer\\My_Map.mis");focusClient();` (the note at the head of Nightfall's `CTF_Balance_of_Power_Revision.cs`) [C; not run] |
| `antiTeamKill(%offender)` | stock team-kill penalty |
| team-hit penalty (`vehicle::onAttacked` in `multiplayerStdLib.cs`) | off by default: turn it on with `$enableTeamHittingPenalty = true;` (team play only). Each hit on a team-mate adds `$teamHitPenalty` (7) offence points, at most once per `$probeFrequency` (1.5 s); at `$allowableOffenses` (10) the library calls the engine's `violate(%attacker)` (its comment: the Herc shut down, reactor, shields and ammo drained, probation for a time) and tells the player. The library also sets `$teamHittingPenalty = False;`, a name nothing reads: two community maps set it, with no effect. A map that defines its own `vehicle::onAttacked` loses the penalty [S] |
| `Zen::onEnter(%trigger, %obj, %message, %isReady, %countdown)`, `Zen::work(%trigger, %obj, %healRate, %ammoRate, %reset, %shutdown)`, `Zen::onLeave(%trigger, %obj)` | heal and reload pads (below) |
| `desertSounds()`, `iceSounds()`, `marsSounds()`, `venusSounds()`; `avalancheSounds()`, `earthquakeSounds()`, `meteorSounds()`, `stormSounds()`, `windSounds()` | ambient sound sets, called in `onMissionStart()` |
| `mercurySounds()`, `moonSounds()`, `europaSounds()`, `plutoSounds()`, `temperateSounds()`, `titanSounds()` | **these play nothing:** five are empty, and Titan's one sound is commented out. Dynamix's comments name others for three of the worlds: `earthquakeSounds()` "for Mercury", `meteorSounds()` "for Titan", `stormSounds()` "for Temperate" |
| `alarmSoundsOn(%object, %sound)`, `alarmSoundsOff(%object)` | a looping alarm at an object: `alarmSoundsOn( getObjectId( "MissionGroup/impBase/hq" ), "alarm2.wav" );` (`HA2.cs`). **Give both the object's id, not its path:** the sound plays on the channel of the id, and `alarmSoundsOff()` flushes the channel it is handed, so with a path (`HB4.CS`) it does not reach the sound [S, read; not run] |
| `checkDistance(%obj1, %obj2, %distance, %callback, %time)` | calls `%callback()` at every check (every 5 s) while the two are within `%distance`, and never stops by itself; `%time` is ignored. It called back at every check while the objects stayed in range, stopped while one was out of range, and a second `checkDistance` with the same callback doubled the calls [R, 1.004 and 1.000]: the callback sets a flag and ignores later calls |
| `checkBoundary("enter"\|"leave", %a, %b, %distance, %callback)` | the same for entering or leaving a range (it uses `getGroupDistance`); it calls back at every 5 s check like `checkDistance` [R, 1.004 and 1.000]. For any player, and once: `MPcheckBoundary()`, `patterns.md` 2 |
| `cycleNavPoint(%player, %nav, %next)` | switches from `%nav` to `%next` (and selects it) whenever the player is within 250 m, checking every 2 s, forever |
| `missionLog(...)` | one line in the mission log; writes only when `$missionLogFile` names a file [S]. What the stock maps write: section 10, "The mission log" |
| `getPlayerScore(%p)`, `getTeamScore(%t)`, `initScoreBoard()`, `setRules()`, `teamToColor(%team)` | defined by the game-type library, `DMstdLib.cs` or `CTFstdLib.cs` (`teamToColor` by `CTFstdLib.cs` only) |

**Teleports:**
- **`randomTransport()` to one fixed spot:** give the point twice, `randomTransport(%vehicleId, -1890, 1681, -1890,
  1681);` (stock `DM_State_of_Confusion.cs`) [S]. Mind the order x1, y1, x2, y2: `-5000, 5000, -5000, 5000`, meant as a
  wide area in some community maps, is always the one point -5000 5000 [C, read].
- **Not into another player:** `WAR_SearStrip.cs` (no author named) first measures from each exit marker to every
  player's vehicle, and an exit with one nearer than 15 m (`getDistance($transportExit1, %curVehicle) < 15`) is not
  taken; then it fades the screen and calls `warp(%vehicleId, $transportExit1);` 1 s later [C; not run]. In a copy look
  at AI vehicles too, tell the player when no exit is free, and check again at the moment of the move (a proposal).

**A background sound of your own** [S, `missionStdLib.cs`; not run], in `onMissionStart()` as the stock sets. Each player
needs the `.wav`:

```
%obj = getObjectId("MissionGroup\\World\\terrain");
createAmbientSoundSource(%obj, 0, 20, 40);                 // range in metres, then the wait: 20 to 40 s
addToAmbientSoundSource(%obj, "my_wind.wav", IDPRF_2D);    // one such line for each sound
```

- The first sound added plays at once; after that a random one of them every 20 to 40 s.
- **A range** (the 0 above) moves each sound to a random spot up to that many metres from the object. It needs a profile
  that has a place, as `IDPRF_NEAR` in stock `humanBaseSounds()`; `IDPRF_2D` is heard everywhere (`commands.md` 1).
- **One sound that loops:** the times 0, 0 and `IDPRF_2D_LOOPING`, as the rain of stock `stormSounds()`. A second sound
  added there is never played.
- **Two sources at once take two objects** (`stormSounds()`: `MissionGroup\World\terrainPal` and `MissionGroup\World`).
  A second set on the same object starts a second timer; the stock planet sets use `MissionGroup\World\terrain`, so do
  not call one beside the lines above.
- `stopAmbientSoundSource(%obj);` ends it: a loop at once, a timed set when its next sound is due.
- SoMeOnE's `gTDM_StrawberryHill.cs` makes a set of its own; `cdMusic.cs` (no author named) plays `.wav` copies of the
  music this way [C].

**`dropMeteor()`** [S, `multiplayerStdLib.cs` and its comment]:
- `%type`, in Dynamix's comment: `focalStart` (meteorites start from one point), `focalEnd` (they hit one point),
  `vertical` (they fall straight down inside the box), anything else (random start and end inside the two boxes). The
  code tests the words `"focus"` (start and end at `%xHigh1, %yHigh1`; in no comment or document), `"focalStart"`,
  `"focalEnd"` and `"vertical"`. The comment's examples write `"verticle"` and `"focalend"`; `"verticle"` is none of the
  code's words, so it takes the random path (`Playin'_God.cs` calls it so).
- **Each box is two corners (x1, y1, x2, y2).** The code takes the start point at random in the first box (arguments
  4-7) and the landing point in the second (arguments 8-11); when the second is left out or all 0, the first box serves
  for both. For the default type the comment gives the boxes in that order (`%xMinStart` ... then `%xMinEnd` ...).
  Its `focalStart` and `focalEnd` lines give a box and a single point in other orders: `focalEnd` the start box, then
  the point hit (`%xEnd, %yEnd`); `focalStart` the landing box first, then the start point (`%xStart, %yStart`), while
  the code takes the start point from arguments 8 and 9 and still lands between (8, 9) and (10, 11), 0 when left out
  [S, read; not run: `focalStart` in the comment's order]. With `"vertical"` each meteorite falls at a random point of
  the landing box.
- **To hit one point, use `"default"` and give the point as both corners of the second box** (`x, y, x, y`; four
  zeros count as left out, so for the point 0, 0 write `1, 1, 1, 1`). The other words are safe
  for the first meteorite only: each later one is a scheduled call with `%type` as a bare word, which can come back in
  another case (SKILL.md 1.1) and then match none of the code's words [S, read; not run]. For a `"vertical"` shower
  that goes on, ask for one meteorite at a time (a `%count` of 1) from a function of your own that schedules itself: a
  proposal, in no script of the corpus, not run. The corpus's calls use `"default"`, and `"verticle"` in SLaSh's
  `Playin'_God.cs`, so both take the random path.
- `%rate` is the seconds before the next meteorite (negative: 0 to that many seconds, at random); `%count` how many
  fall. The first falls at the call. The count is lowered by 1, and the next is scheduled while it is not 0, so a count
  of 0 or below never ends the shower, and the library has no call to stop it (stock `DM_Impact.cs`:
  `dropMeteor("default", -40, -1, ...)`). A dedicated server drops pending schedules at a mission change
  (`servers-and-lifecycle.md`).
- **What falls is the game's own burning pod,** as in every `dropPod()`. The map supplies the shape that lies there
  afterwards, `MissionGroup\meteorite`: it is not drawn while it falls, the server puts it at the landing point when the
  pod lands [E, 1.004; not run]. Each meteorite is a `dropPod()` of that shape from z 1800 to the ground, and `blast()`
  of 120 m and 7000 at its landing (the distance / 400 s later). Stock `DM_Impact.mis` holds a StaticShape
  `MissionGroup/Meteorite` [S]. A map can make it by script: `$meteorite=newObject("meteorite",staticshape,
  "xobstacle.dts");`, then `addToSet("MissionGroup",$meteorite);` and `setShapeVisibility($meteorite,false);` (community
  `CTF_Red_Star.cs`, RedStar.zip) [C]; the last line hides it. His storm function does this before each shower, with
  `deleteObject($meteorite);` first.

**The Zen, heal and ammo pads** [S]:
- Triggers with script class `ZenHeal`, `ZenAmmo`, `ZenAll` are already wired. So are twelve pads with a power
  generator: `<Color>Heal`, `<Color>Ammo`, `<Color>Zen` for `Yellow`, `Blue`, `Red`, `Purple`
  (`YellowHeal::trigger::onEnter` ... `PurpleZen::structure::onDestroyed`). Give the trigger that script class, and the
  generator (a structure) the same script class.
- When the generator is destroyed `bigExplosion()` plays and that colour's rate is divided: `$<color>HealRate` (200) by
  `$damagedHealDenominator` (2), `$<color>AmmoRate` (25) by `$damagedAmmoDenominator` (5), `$<color>ZenHealRate` (1000)
  and `$<color>ZenAmmoRate` (40) by the same two. `<Color>Ammo` pads wait `$padWaitTime` (40), `<Color>Zen` pads
  `$zenWaitTime` (70).
- **Who is served** (`Zen::work()`): only a vehicle that is shut down. `ZenHeal`, `ZenAmmo`, `ZenAll` and the
  `<Color>Heal` pads have no wait and serve everyone on them at once. A `<Color>Ammo` or `<Color>Zen` pad serves the
  first vehicle alone, for a third of its wait (13 and 23 s), and nobody after that until the wait is over.
- **Give a pad of your own that has a wait an `onLeave` too:**
  `function MyPad::trigger::onLeave(%this, %object) { Zen::onLeave(%this, %object); }`. It matters most for a pad that
  works without shutting down (last argument of `Zen::work()` false): there nothing else forgets the player who left,
  and he goes on getting the "depleted" and "recharged" messages [S, read; not run].
- The colour is not a team's: any player can use any pad. Each colour's rate is one `$global`, shared by every trigger
  of that class.
- **Dynamix's set-up** (`STDLIBIN.DOC`, "Multiplayer Standard Library", Ryan R. Phay, 1999-04-23, on the retail 1.02
  disc in `EXTRAS\EDITOR\DOCO`): the pad shape from the stock levels (heal: a red cross; ammo: a bullseye; Zen: the
  Starsiege bitmap), a trigger at the same place, 40 40 40, collisions with projectiles off, contact rate 1 (Zen), 0.25
  (Heal), 2 (Ammo); generators named `<Color>ZenGenerator` and so on, short name `IDMULT_ZEN_POWER`,
  `IDMULT_HEAL_POWER` or `IDMULT_AMMO_POWER`, sustainable damage 25,000; one script class per trigger in a level.
- **A generator made by `newObject()` has none of that:** no short name, team, script class or sustainable damage
  ([OF]Pincushion, `objlist.cs`) [C; not run]. Set them in the mission editor, or load an object saved with them.
- **An object has one script class,** so a generator given another class for a game mode's own handlers is no longer
  linked to its pad: Overrun's base generators, given class `target`, lost the stock rate cut (`OVStdLib.cs` 3.5's
  `target::structure::onDestroyed` divides no rate; Orogogus, tJY forum, 2000) [S, C].

### Capture the flag (`CTFstdLib.cs`) [S]

A CTF map needs, per team colour (`yellow`, `blue`, `red`, `purple`): a group
`MissionGroup\<color>Base` holding a shape `<color>Flag` and, optionally, a nav marker `NavPoint`,
and a trigger whose script class is `<color>FlagTrigger`. Settings come from the map script:
`$flagTime` (seconds a carrier may hold a flag; 0 = no limit), `$maxFlagCount` (captures to win),
`$flagValue`, `$carrierValue`, `$killPoints`, `$deathPoints`.

- **Placing flag and trigger** ([OF]Pincushion, `objlist.cs`) [C; not run]: he puts the trigger 5 m above the flag's
  place. A flag made by `newObject()` does not have "Collisions Disabled" ticked: tick it in the mission editor.
- State is kept in `dataStore(0, key, …)` on object 0: `<color>FlagCount` (1 = the flag is **not**
  at its base), `<color>FlagCarried`, `<color>FlagsCollected`, `<color>CarriersKilled`, and
  `<team>Count` (players alive on a team; the key is the team *name*). The carrier holds
  `dataStore(vehicle, "hasFlag", color)`. Per-player tallies are fields on the player number:
  `%player.flagsCollected`, `.carriersKilled`, `.genericKills`.
- A flag is shown at its base only while that team has a living player: `vehicle::onAdd`
  counts the player in and calls `setFlag(team, true)`; `vehicle::onDestroyed` counts them out
  and hides the flag when the team is empty.
- **An AI's death in a CTF map takes a player off its team's count** [S, read; not run]: `vehicle::onAdd` counts by the
  player number, which is 0 for an AI, so it adds nothing to the colour; `vehicle::onDestroyed` takes one off
  `getTeam(%destroyed)`, the AI's colour. With one player on Red, the first Red AI to die hides the Red flag, which can
  then not be stolen until a Red player drops in again. A map with AI needs one line above the `vehicle::onDestroyed`
  body it copies from `CTFstdLib.cs` (a proposal, in no script of the corpus):
  `if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);`
- Entering a flag trigger: an enemy with no flag **steals** it (`checkFlagStolen`: hides the
  base flag, `setVehicleSpecialIdentity(vehicle, true, color)` glow, a HUD timer of `$flagTime`
  and a `carrierDeath` schedule, selects the thief's home `NavPoint` for them); a team member
  who carries an enemy flag **captures** it at their own trigger, but only while their own flag
  is home (`checkFlagRetrieved`). Reaching `$maxFlagCount` calls `winEvent(team)`: a message box,
  a fade to the team colour after 5 s, `missionEndConditionMet()` after 10 s, and
  `$scoringFreeze = true`.
- A carrier who dies or whose time runs out drops the flag: it goes straight back to its base
  (there is no dropped flag in the world). Killing a carrier scores `CarriersKilled` for the
  flag's own team.
- A map that overrides `vehicle::onAdd` or `vehicle::onDestroyed` must call the same bookkeeping
  (`adjTeamCount`, `setFlag`, `playerDropsFlag`), or flags vanish or never return.
- Stock bug: `initFlagTrigger` stores `dataStore(0, %flagsCollected, 0)` with an unset local (the
  key variable is `%flagsCollectedKey`), so the per-colour capture count is not reset there;
  `initGlobalVars()` resets it at mission start anyway.
- **A CTF map with its own `onMissionStart()` calls `initGlobalVars();` in it,** as the library's does; all six stock
  CTF maps call it (`CTF_Stab_n_Grab.cs` in `onMissionLoad()`). Nothing else in the library clears `$scoringFreeze`,
  which `winEvent()` sets true: without the call, nothing scores on the map that follows one won by flags. The call
  also sets every flag and carrier count and finds the teams' nav points [S, read; not run].

## 6. Vehicle ids [S]

For `allowVehicle` and `newObject(name, Class, id)`:

| Ids | Vehicles |
|---|---|
| 1–8 | Herc/Tank (Terran): 1 Apocalypse, 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk, 6 Paladin (Tank), 7 Myrmidon (Tank), 8 Disrupter (Tank) |
| 10–17 | the Knight versions in the same order |
| 20–26, 29 | Cybrid: 20 Seeker, 21 Goad, 22 Shepherd, 23 Adjudicator, 24 Executioner, 25 Bolo (Tank), 26 Recluse (Tank), 29 Prometheus |
| 27, 28 | Platinum Guard Adjudicator / Executioner (single-player versions) |
| 30–33 | Rebel: 30 Emancipator, 31 Avenger (Tank), 32 Dreadlock (Tank), 33 Olympian |
| 35–39 | Metagen Seeker, Goad, Shepherd, Adjudicator, Executioner |
| 40–45 | 40 Harabec's Apocalypse, 41 Harabec's Predator (Tank), 42 Caanon's Basilisk, 43/44 cinematic Apocalypse/Basilisk, 45 Bek Storm's Predator (Tank; `datTank_SuperPred.cs`) |
| 50–56 | 50 Outrider Apocalypse, 51 Outrider Dreadlock (Tank), 52 Outrider Emancipator, 55/56 Platinum Guard Adjudicator/Executioner (selectable) |
| 9, 18, 19, 91–93, 110, 111, 130–132 | Flyers: 9 Banshee, 18 Cargo Ship, 19 Escape Ship, 91 Advocate, 92 Cybrid Dropship, 93 Consul Bomber, 110 Knight's Banshee, 111 Knight's Dropship, 130 Terran Dropship, 131 Draco Bomber, 132 Conveyor |
| 60–73, 94–96, 135, 136 | Drones (`buildDrone` in `datVehicle.cs`; scripts make them with class `Tank`: `NewObject("caravan", Tank, 71 );` [C]) |
| 90, 133, 134, 137, 138, 150 | Tanks: 90 Artillery (Cybrid), 133 Nike, 134 Suppressor, 137 Artillery (Rebel), 138 Pouncer Assault Bike, 150 Starsiege Magic Bus |

The authoritative list is `datVehicle.cs`: `buildHerc(id, …)`, `buildTank`, `buildFlyer`, `buildDrone`. **A class that
does not match the id ends the server with no message** (`Tank, 1`; `Flyer, 1`; a Herc with id 25, a Tank's; ids 0,
-1, 999) [C; R, 1.003r and 1.000]; `newObject(n, Drone, 65)` returns 0.

**A player in a Flyer** [C; R, 1.000 server, 1.003r client]. Dynamix never made Flyers fully playable; the community
has worked at it with limited success.
- **The community's way is `enableFlyers.cs`** (MIB Flyer Expansion Pack 2.0; the same code in Com. Sentinal's
  SentMod), run "at the top of your map's script" or from the console [C]. It:
  - calls `allowVehicle` for the eleven flyer ids between `focusserver();` and `focusclient();`;
  - defines `function vehicle::onAdd(%vehicleId) { order(%vehicleId, guard, 0); }` under the comment "Let flyers
    take-off on spawn". It replaces the chain's `vehicle::onAdd()`, and it orders every vehicle that is added, not only
    flyers;
  - reloads every player's Banshee, Knight's Banshee or Advocate every 5 s, "Auto-reload for the flyers"
    (`reloadObject(%vehicleId, 99999)` in a `schedule`d `autoReload()`; `isFlyer(%vehicleId)` is true when
    `getVehicleName(%vehicleId)` reads `Banshee`, `Knight's Banshee` or `Advocate`). The copy in the M.I.B. Map Pack 6-1
    reloads every player's vehicle, with no `isFlyer()` test.
  A map that lets players fly copies both the order and the reload.
- **That `vehicle::onAdd()` and `allowVehicle(9, true);` at the map script's top level** (no `focusserver()`, on a
  dedicated server) let a player fly a Banshee: it climbed from the ground and flew on, also after the client posted
  speed 0 and stop [R, 1.000 server, 1.003r client]. The throttle does nothing because the server keeps the autopilot
  on for every flyer; pitch and roll are taken, once the player has bound keys to them [E, 1.004]. Not run: the order
  with the deathmatch chain's `vehicle::onAdd()` body kept beside it.
- **Another way lifts the flyer from the server's side** (`cinnamon.cs`; ShatteredStar, Mercurial): 5 s after the
  drop-in `setPosition()` puts it at half its ceiling, and the player's keys send `remoteEval(2048, CinnamonFlyer, 1);`
  to raise it 10 m a second for 60 s, 2 to land, 3 to climb [C; not run]. It knows only its own mod's flyers.
- **A Flyer needs a computer in its loadout.** A vehicle file whose Banshee had none was refused in the wait room with
  "THIS VEHICLE IS UNPILOTABLE BECAUSE IT DOES NOT HAVE A COMPUTER." and nothing dropped; the same file with computer
  801 in that mount flew [R, 1.000 server, 1.003r client]. The file was built from stock `HA1.mis`'s Banshee record.
  Stock has no loadout file of a Flyer; the xj9 mod ships 46, 36 of them Banshees (`BANS_KN_Cloak_Carlam_Agile.veh`)
  [C]. The stock Banshee 9 gives its computer mount nothing
  (`defaultMountables( 100, 200, 0, 926 )`, stock `datFlyer_tr_bans.cs`: the data skill, Weapons and projectiles,
  "Both stock Banshees") [S]. Stock `gui.strings.cs` has the same text for a missing reactor and a missing engine (`IDSTR_MISSING_REACTOR`, `_ENGINE`, `_COMPUTER`) [S]. Not run: computers
  other than 801.
- **The lists of vehicle types in the wait room and on Create Game leave Flyers out,** allowed ones too [E, 1.004; not
  run]: the player needs a vehicle file that holds one. Leave `$server::FactoryVehOnly` off on such a server: it
  rebuilds every player's Herc or tank with standard parts, and a player who asks for a Flyer gets nothing to drop in
  [E, 1.004; not run]. The variable `$server::AllowFlyers` of Dynamix's 1998 server files is read by no release [S,
  pre-release; E].
- **The vehicle lab's STANDARD list comes from the `.fvh` files in `Vehicles\`,** not from a script's `buildFlyer()`:
  a Flyer defined and allowed by a start-up script did not appear there [R, 1.000 client hosting] (the data skill,
  "Adding or changing a vehicle").
- **A player's Flyer can end the server at its first drop, or be placed too high.** `flyerColl` sets no collision
  radius, so a Flyer's keeps whatever was in memory when `datVehicle.cs` ran, once per server process, and the
  placement at a drop point adds it to the height; no script can set it [E, retail 1.000 and 1.004, a crash dump; R,
  1.000 server: the server ended, exit code 0xC0000005, as the player pressed JOIN GAME in about one run in three]
  (`patterns.md` 8; the data skill, `flyerColl`).
- **The Banshee's two weapons (ids 10 and 11) are bombs** that no stock mission or multiplayer map uses, only partly
  implemented (stock `datProjectile.cs`: "launched with zero velocity and accelerate only due to gravity") [S; the data
  skill, Weapons and projectiles, "The two bombs"]. **A player's Banshee can drop them,** once its vehicle file
  has them fitted (the stock loadout is two Sparrow packs): a shot takes one from the weapon panel's count; no bomb is
  drawn falling, from the cockpit or from the outside view (Ctrl+O, `IDACTION_ORBIT_CAMERA`, as stock
  `keyMaps\EarthSiege2.cs` binds it), yet it reaches the ground and hits. Vehicles below get `vehicle::onAttacked`
  calls naming the Banshee; a shielded Olympian lost no armor, a Talon with no shield was destroyed [R, retail 1.000
  server, 1.003r client]. Not known: what decides where a bomb lands (ahead along the Banshee's motion or at the
  release point: both were seen). Not run: bombs on structures.

## 7. The order scripts load in [S]

Read from the stock scripts themselves (`console.cs`, `datLoad.cs`, `stdlib.cs`, `server.cs`) and matched against
`console.log` of a real session [R, 1.004]. Everything a map script can call was loaded by this chain.

1. **Start-up.** The exe runs `exec("console.cs");` (the only script it names itself). `console.cs` then, in order:
   - reads the command line (`$cargv1`: `-me` mission editor, `-s <prefs file>` dedicated server, `+connect <address>`);
   - `$cargc` is the count of command-line words, the exe's name included (`console.cs`: `if ($cargc > 2)` before reading `$cargv1`, `$cargv2`, `$cargc == 4` for a password); `-s` sets `$CmdLineServer = true;` and `$CmdLineServerPrefs`, `+connect` `$CmdLineJoin = true;`, `$CmdLineJoinAddr`, `$CmdLineJoinPassword`, which the main menu reads [E]; with no `-s` (and no `dbstarsiege.ilc` or `rbstarsiege.ilc` file) it runs `verifyCDRomInDrive();` and sets `$playOldRecording = true;` [S];
   - `3DHardwareCard.cs`, `keyboardSetup.cs`;
   - the string tables: `editor.strings.cs`, `darkstar.strings.cs`, `gui.strings.cs`, `addendum.strings.cs`, `esf.strings.cs`,
     `commonEditor.strings.cs`, `mission.strings.cs`, `sim.strings.cs`, `itag.strings.cs`, `sfx.strings.cs`,
     `action.strings.cs`, `multiplayer.strings.cs` (this is where every `IDSTR_...` tag comes from);
   - `show.cs`, `deathMessages.cs`, `censor.cs`, `squadActions.cs`, `cdAudioTracks.cs` (no Dynamix `console.cs` runs
     `nocd.cs`: community server packages add `exec( "nocd.cs" );` after this line, the SSP 7-1-2021 package's
     `console.cs` among them [C]);
   - `exec(repath);`: stock `repath.cs` sets `$basePath`, the folders searched for files, to
     `".;keymaps;faces;scripts;vehicles;logos;movies;sounds"`, and when `$CDROM_drive` (set by `getCDRomDrive();` earlier
     in `console.cs`) is not empty adds the CD's `data\\movies`, `faces`, `logos`, `sounds` [S]. It runs only here, so a
     changed `repath.cs` counts from the next start. In the `nocd.cs` packages, `nocd.cs`'s `noCD3()` and `noCD4()` set
     `$Gui::MainMenuTab` to `142003` (`IDMMT_SP`, "single-player") or `142002` (`IDMMT_MP`, "multi-player",
     `gui.strings.cs`) before the main menu loads, which then opens on that tab [C];
   - **`exec(stdlib);`**: `stdlib.cs` is loaded once, here, and stays for the whole session. It holds `loadMission()`,
     which loads **every** mission, plus `kick`, `guiLoad`, `loadPlayerPref`, `loadServerPref`, the editor helpers;
   - the canvas, `sound.cs`, `quickchat.cs` (not on a dedicated server); the volumes (`patch.vol` if present, `Darkstar.vol`,
     `Editor.vol`, `gameObjects.vol`, `shell.vol`, then `Missions.vol` if present); the splash screen (on a client the
     engine runs `defaultPrefs.cs` once here [R, 1.004, 1.003r and 1.000 clients]); `master.cs`; `$pref::PacketRate = 10;`;
   - **`Missions.vol` is a free place for a mod's volume.** Stock `console.cs` opens a volume of that name when the game
     finds one: `if (isFile("Missions.vol")) { newObject( Missions, SimVolume, "Missions.vol" ); }`. So a mod's files
     packed under that name would be there at the start, before `datLoad.cs`, with no script changed [S, read in the
     1.000 and 1.004 `console.cs`; not run]. Dynamix's test releases of 1998 kept their maps in it; no mod we know of uses it.
     Whether the retail game plays a map out of a volume is in doubt: "Starsiege doesn't actually support loading
     missions from volumes" (PlagueDog, Starsiege Nova's `console_old.cs`) [C; not run]. Keep a map's `.mis` and `.cs`
     loose in `multiplayer\`;
   - between the splash screen and `master.cs`, Dynamix's `console.cs` calls `regOk(...)`: in a game folder copied, not
     installed, it plants a crash 4 to 7 minutes after the start; the community's "5-Min & Portable Crash Fix" `console.cs`
     comments it out, the other copies in the corpus still call it (`patterns.md` 8);
   - **`exec("datLoad.cs");`** which runs the data scripts (`datProjectile`, `datWeapon`, `datTurret`, `datSensor`, `datReactor`,
     `datShield`, `datEngine`, `datIntMounts`, `datArmor`, `datVehicle`, which execs each `datHerc_*`, `datTank_*`, ... file),
     then **`exec("autoexec.cs");`** (the user's configuration file; it execs `defaultPrefs.cs`), then `datFormation.cs`, `datIRC.cs`.
     `defaultPrefs.cs` runs here on a dedicated server too, so its values replace `master.cs`'s and that `10`; the server
     file runs after it and is where a dedicated server sets `$pref::PacketRate` and `$pref::PacketSize` [S; R, 1.004].
     1.004 runs `datLoad.cs` again when Single Player is chosen, and so `autoexec.cs` and `defaultPrefs.cs` [E,
     1.004];
   - then either the dedicated server branch (`exec(<prefs file>)`, the server file of `-s`, then `exec("server.cs")`) or the client branch
     (`easyCamera.cs`, `actionTable.cs`, the client delegate, and an empty `function setAllowedItems() {}`).
   - **A script does not learn an engine default by reading its `$` name; it sets the value it wants.** Names the exe
     reads and no script sets (`$client::autoDrop`, `$server::dynamix`, `$server::wonnet` and most others) read empty
     at a map's top level and in `onMissionLoad`; those the folder's `defaultPrefs.cs` sets hold its values; eight the
     exe sets itself: `$OpenGL::ET`, `FogEnd`, `FogStart`, `HSL`, `LMDL`, `TexDL` read `0`,
     `$pref::OpenGL::DontBuildMipMaps` `True`, `$pref::OpenGL::NoMipmapping` `False` [R, 1.000 server, nobody joined;
     not run: a client's start-up values].
2. **Create Game screen:** `defaultVehicles.cs`, `serverPrefs.cs`, `playerPrefs.cs`. Picking a map runs
   `deleteVariables("$server::*")`, blanks `setDefaultMissionItems` / `setDefaultMissionOptions`, execs `<map>.cs` once
   (so the map's top-level code and its library `exec`s run here already), then calls those two functions. Other
   globals and functions of a map picked before stay defined [R, 1.004].
3. **Starting the mission:** `loadMission($server::Mission)`, from the Create Game screen, or from `server.cs` on a
   dedicated server after `newServer(); focusServer(); initializeServer();` and the network delegate. Its steps: below.
4. **Players:** a join runs `motd.cs` and `player::onAdd`; `onMissionStart()` runs when the first player enters the sim from
   the wait room; `vehicle::onAdd` for each vehicle that appears.

**A later definition of a function replaces an earlier one,** so the one in effect is the last of: `stdlib.cs`, then
`missionStdLib.cs`, then `multiplayerStdLib.cs`, then `DMstdLib.cs` or `CTFstdLib.cs`, then the map's own functions (a
map `exec`s its libraries first, then defines its own).

### What the server does when it loads a map [S]

The stock `loadMission()` (in `stdlib.cs`) runs these steps in order, and a map script has to fit them:

1. Deletes the old `MissionGroup` and `MissionCleanup`, then **deletes every `vehicle::`, `structure::`, `turret::`
   and `trigger::` callback** (plain, and with an object's name or a class in front) and `onSPClientInit`. Other functions and all
   globals stay. A dedicated server also cancels every pending `schedule()`.
2. `exec("missionStdLib.cs")`: default pilots, default callbacks, ambient sounds, nav and logging helpers; it execs
   `squadActions.cs`.
3. `setAllowedItems();` (1.004; not in retail 1.000) then `exec("<Map>.cs")`, which execs `multiplayerStdLib.cs` and
   `DMstdLib.cs` or `CTFstdLib.cs` (or its own libraries). **The map's objects do not exist yet**, so
   top-level code must not call `getObjectId` or touch `MissionGroup`; do that in `onMissionLoad`
   or `onMissionStart`.
4. `loadObject("MissionGroup", <map>.mis)` loads the `.mis` (each object's `onAdd` callback fires now), then it calls
   `onMissionPreLoad()`, resets scores, `initScoreBoard()`, and finally `onMissionLoad()`. It calls
   `preLoadExplosionTables()` in between [S], so a map need not. That loads the explosions early for the player who
   hosts; a joined player's game reads each explosion, shape and sound when it is first used, and a large new one may
   stop his picture for a moment [E, 1.004; not run].
5. A join runs `motd.cs` and `player::onAdd`; the engine calls `onMissionStart()` "when the first player enters
   the sim (from the wait room)" (stock `missionStdLib.cs` comment), and `vehicle::onAdd` for each vehicle that appears.
   With one client [R, 1.003r and 1.000]: `onMissionLoad`; `player::onAdd` at the join; `onMissionStart`
   then the player's `vehicle::onAdd` in one tick at JOIN GAME; at the leave `player::onRemove`, then
   `vehicle::onDestroyed` with the vehicle as its own destroyer; `onMissionEnd`.

**A loose file beats a volume:** a loose `console.cs` in the launch folder ran in place of the one in `scripts.vol`
[R]. Dynamix's Mission Editor readme says the same, as written: "Starsiege will only used [sic] the volumized version if
there is not one extracted" [S].

## 8. Pilots: the script side [R]

What each field makes the AI do, Dynamix's ten default pilots with their values, and how a vehicle with no pilot
behaves are in the skill `starsiege-ai-pilots`. Here: the block as a script writes it, and what `setPilotId` does with
an id.

A `Pilot` data block, as map scripts write it [S]:

```
Pilot Sentry
{
   id = 28;                  // unique per pilot; 28 or more for a block of your own (below)
   name = "Sentry";          // shown when the AI is targeted; may be left out
   skill = 0.9;              // what the ten numbers do: starsiege-ai-pilots, section 1
   accuracy = 1.0;
   aggressiveness = 0.6;
   activateDist = 600.0;     // metres
   deactivateBuff = 300.0;   // metres
   targetFreq = 2.0;         // the ...Freq values are seconds
   trackFreq = 0.0;
   fireFreq = 0.3;
   LOSFreq = 0.4;
   orderFreq = 2.0;
};
```

The numbers are one block's, not a recommendation for any role: what each does is in `starsiege-ai-pilots`, and a
default pilot (ids 16-24, below) needs no block at all. Dynamix's own list of a `Pilot` block's fields, each with its
type and unit, is the comment block that opens the stock pilot files `datPilot_hu.cs` and `datPilot_cy.cs` [S].

**`setPilotId()` is for vehicles a script makes or changes** (329 community scripts) [C]. The stock scripts never call
it (0 of 293 files, retail 1.000 and 1.004): a vehicle placed in the mission editor carries its pilot id in the `.mis`
[S; the saved id E].

**A block may stand inside a function;** it is then made each time that function runs. Rock's Turkey Shoot
(`RocksTurkeys.cs`) defines its two blocks, `Pilot Turkey` (id 33) and `Pilot Farmer` (34), in the function it runs at
the start of every mission, before it makes the vehicles that use them [C]. **A field's value may be a `$global`,**
read when the block is made: `WAR_AI_ShakeUp.cs` (in the starsparkle2 pack; "mods here by dolf kooz") makes its `Pilot
Special` (id 33) again inside the function that clones a player's vehicle, with `name = $assasinName;` after
`$assasinName = "Evil " @ getHUDName( %playerVeh );`, under the comment "this gets the name to work, dunno how to
display it on the HUD by default / it only displays after scanning" [C].

**What a Pilot block is to a script** [R, 1.004, 1.000 and 1.003r]. Its bare name (the word after `Pilot`, `MyPilot`
below) is no object with an id: `isObject(MyPilot)` is False and `getObjectId(MyPilot)` empty. Yet the bare name
before a dot reaches the block's fields, to read and to write:

- **`MyPilot.name`, `MyPilot.id`, `MyPilot.skill` read what the block holds** (the case of the name does not matter;
  `%n.name` with `%n` holding the text `MyPilot` reads the same); a field the block did not set reads empty.
- **A written `name` shows at once on the server** in `getHUDName()` of every vehicle on that pilot, whether written
  before or after `setPilotId()`, with no new `setPilotId()` [R, nobody joined]. Community scripts use this to name a
  pilot after a player: `Elite1.name = getName(%scanner) @ "'s Clone"; setPilotId($herc1, 38);` (Gen. Raven,
  `AI_Generator.cs`), the same in Com. Sentinal's `SS_Millionaire.cs` [C].
- **A joined client of the same team shows the name the block held when the client received the vehicle** (at its
  join, or when the vehicle was made later), and a rename in play changes no label already shown, while the server's
  `getHUDName()` follows every rename [R, retail 1.000 server and client; not run: a client that joins after the
  rename]. Not run: a client of another team (a comment in the community map `WAR_AI_ShakeUp.cs` says of a pilot's
  name "it only displays after scanning"). So the name
  "sticks" on the client, as Orogogus's tutorial says (*Starsiege Scripting Tutorial: AIs*, 2000: "Once setPilot() is
  run on an AI unit, however, the properties stick to it, and stay put even if the pilot profile is changed", so one
  block makes several pilots; his Wingman script names each player's clone `"Mecha-" @ getHudName(%vehicleId)`) [C],
  though as the name at the client's receipt, not at `setPilotId()`.
- **The fields are those of Dynamix's list** (the comment that opens `datPilot_hu.cs`): the twelve a multiplayer block
  sets, and the campaign's `callsign`, `headMedia`, `race`, `personality`, `soundVolName`, the voice lines `CR1` … `DC1`
  and the rest [S]. **Two more are the campaign's alone,** in Dynamix's words: `generic = true;` marks 'a "selectable"
  generic pilot', one of "the initial pilots"; `isGenericReservoir = true;` marks a replacement, which "cannot be
  explicitly added to the missions" and appears only when a squad mate dies [S; not run]. A multiplayer block needs
  neither. In the stock blocks each voice line holds a `.wav` file name in the volume `soundVolName` names
  (`CR1 = "sm_Jaguar_CR1.wav";`, `datpilot_hu.cs`) [S]. A campaign field can hold text a script uses: Orogogus's wingman
  script (tJY forum, "Notes on AI profiles", 2000) sets `CR1 = "My honor is to obey";` in its `Pilot Spirit` block and
  reads it back as `%wingmanName.CR1`, `%wingmanName` holding `getHudName(%wingman)` (so the block's bare name and its
  `name` are the same word, `Spirit`) [C]. Not run: reading a campaign field back (the runs read `name`, `id`, `skill`
  and `mine`), and whether the engine plays a voice-line field in multiplayer. The campaign's pilot page never shows
  `primaryRedactorConcern`, nor `planetOfBirth` and `occupation`, which the game reads but the list leaves out: put such
  a text into the biography [E, 1.004].
  - **In a human campaign pilot's block `name` holds the call sign and `callsign` the full name,** the reverse of what
    the words say: `name = *IDPLT_CALL_COLOSSA;` ("Jaguar"), `callsign = *IDPLT_NAME_COLOSSA;` ("Colossa Eun Alba")
    (stock `datPilot_hu.cs`). A Cybrid block has only `name` [S].
  - **The voice lines,** by dun_Starscaper's comments in Post-Prometheus `datPilot_pp.cs` [C]: CR reports in, GN
    acknowledges, AT attacking, GD defends your target, FM forms on you, RE retreating, GO going to a nav point, AW
    arrived there, HF holds fire, FW fires at will, SD and SU reactor off and on, CC battle comments, HT hit, VB injured,
    VD disabled, DC death, TS enemy spotted, TD target destroyed, WT "What target?", FU "Watch it!", AM out of
    ammunition, VI victory, GC idle talk.
- **A name not on the list cannot be added:** `MyPilot.mine = 5;` stores nothing, and reading it gives `False` with the
  console line `object: "MyPilot" does not have a field: "mine"`. A float read back may show its rounding: 0.9 written
  reads `0.899998` on 1.004 and 1.003r (`0.9` on 1.000).
- **The block exists from the moment its definition runs:** in a function, only after that function has run (before
  it, `MyPilot.name` gives `False` and `Could not locate object: MyPilot`). It is gone at the next mission load unless
  it is made again: a block made in mission 1 only read `False` in mission 2, and its id then left a vehicle its own
  name.
- **Two blocks on one id: the first defined is the pilot.** A later block on the same id is made (its own fields
  read back by its bare name) but no vehicle takes it, whether `setPilotId()` ran before or after it was made; a name
  written on it shows nowhere. This is why a map's block on 16-24 does not name the pilot: stock `missionStdLib.cs`
  defines those ids first.
  - A copied block with its old `id` line is such a case. The `id` inside counts, not the block's name: in
    `QSS_libSequence_Haunts.cs` (ShatteredStar) the block `pilotData35` has `id = 34;`, so `setPilotId(%mate, 35);` finds
    no block [C, read; not run].
- A vehicle with the block's name: once it is in MissionGroup, the bare name reads the block [R, 1.004, 1.000 and
  1.003r] (`dot-operator-variables.md`, "What may stand before the dot").

**setPilotId in the game** [R, 1.003r and 1.000]: it has no return value; the console prints that as `False` [E, R],
so do not test it. With a map `Pilot` block it sets the pilot (`getHUDName` shows its `name`). On a vehicle that
already had a pilot, an id with no block left the vehicle's HUD name as it was (only `getHUDName` was read). Read in
the exe, an id of 0 or 16 and up that names no block keeps the earlier pilot, and a vehicle given no `setPilotId()`
holds pilot 0, stock's `pilotAverageAggressive` [E, retail 1.000 and 1.004; not run]. Which vehicles have no pilot
record and what they then do: `starsiege-ai-pilots`, section 3. Only a
vehicle takes a pilot (buildings, shapes, turrets, markers: no change, no harm). Which ids are whose:

- **0 and 16-24: Dynamix's default pilots**, defined at the top of stock `missionStdLib.cs` ("the default pilots --
  very important!"), which every mission loads [S]: `setPilotId(v, 21);` works with no block in the map. They have no
  `name`. A map's own block on one of these ids does not name the pilot: `getHUDName` kept the vehicle's name for ids
  16-24 [R, 1.004, 1.000 and 1.003r], as stock's blocks come first (above). Stock campaign `HB4.CS` defines a block
  of its own on one of these ids, `Pilot recluse` with `id = 21;` [S].
- **1 to 15: the single-player squad's slots** [E]. These ids are looked up only in the campaign's roster, which the
  campaign screen, training, a loaded game or `CampaignLoad()` fill and multiplayer never does; on 1.004 an id with no roster entry leaves the vehicle with no pilot and ends nothing
  [E, 1.004]. On 1.004 and 1.003r none of 0-30 ended the server, but ids 5 and 12, which had Pilot blocks in the map,
  read the vehicle's name, not the block's [R, 1.004]; on retail 1.000 `setPilotId` with any id of 1-15 ended the
  server, with or without a block for it [R, 1.000]: leave 1-15 to the campaign.
- **25 and up: free.** Blocks with these ids named the pilot on all three exes [R, 1.004, 1.003r and 1.000]. Use 28 or
  more for a block of your own, as the M.I.B. tutorial ("ID numbers start at 28 and go from there") and the corpus do
  [C].
- **On a player's vehicle:** what `setPilotId()` and `order()` do to a joined player's vehicle: `SKILL.md`, section 8.

**What an AI's hits report:** each projectile that hits is one `vehicle::onAttacked`. Physical contact is reported
too, the other way round: when AI Hercs ran into a player's standing Herc, the calls named the AI (the one that
rammed) as attacked and the player's vehicle as attacker, and the rebound moved the Herc [R, 1.003r]. A pilot set in
`onMissionLoad` counts after the first drop-in. A vehicle with no `setPilotId` is not a still one
(`starsiege-ai-pilots`, section 3).

A campaign keeps its pilots in the saved game: a changed pilot file counts only for a campaign started afterwards [E,
1.004; not run]. How a campaign's saved pilots change with experience: `starsiege-ai-pilots`, section 1. What a campaign
carries from one mission to the next: section 1.

## 9. Maps, menus and files

- **A new map is a `.mis` and a `.cs` of the same name.** The `.mis` can be an unchanged copy of a stock one, which
  names the retail `.ted.vol`. The terrain is the `.ted.vol`; the `.mis` points to it and holds the default objects;
  the planet's `Terrain\*.Sim.vol` holds textures and sky, and a dedicated server needs it too. The `.mis` is edited in
  the mission editor, or with a tool that writes its format.
- **Do not change a stock `.ted.vol`:** a client whose copy differs from the server's by a single byte cannot join. It
  is shown an ERROR box, `Could not verify Terrain: <map>.ted.dtf` (1.004's text: `servers-and-lifecycle.md` 7), and is
  back in the shell; the server logs `player::onAdd` then `player::onRemove`, no `onMissionStart`; neither console
  carries the text, and the server, which alone loads the changed file, says nothing [R, retail 1.000 server, 1.003r
  client]. Dynamix's Mission Editor readme warns the same; for new terrain it copies and renames both the `.mis` and the
  `.ted.vol`.
- **An object of the `.mis` is what its record says:** a stock building (a `StaticInterior`) whose record was edited to
  name another stock `.dis` was drawn as that `.dis`; its team edited from 0 to 1 changed nothing a deathmatch player
  saw (radar included), and `getTeam` read `Neutral` both times [R, 1.000 server, 1.003r client; team play and AI not
  run].
- **Never leave the duration of a moving shape's animation at 0.** In the mission editor give it the seconds you want.
  A `StaticShape` whose animation is on and whose duration is 0.0 ends the server while the map loads, with no message
  [R, retail 1.000; E, 1.004: the same code, not run]. `Downtown.mis` and `IHI_HELL.mis` each hold one such shape [C]. A
  shape whose animation is off may hold 0.
- **The game reads only files in its resource index,** rebuilt at start-up, by the main menu's Multiplayer button, or by
  `appendSearchPath();` (1.003r; on retail 1.000 it returned False and a file written during the run stayed unfound
  [R, 1.000]). After adding a map file: back to the main menu, Multiplayer again, then pick it. Otherwise `exec: invalid
  script file`, `loadObject: Error reading file`, and entering that empty world froze the game [R, 1.004]. The mission
  editor calls `appendSearchPath()` after writing new files [E].
  - **`exec` typed into a running dedicated server's console is no different:** a file copied into the game folder
    after start-up printed `exec: invalid script file roofdrop.cs.` [R, a 1.004-based improved build, not stock;
    dedicated server]. A dedicated server has no main menu: type `appendSearchPath();` first, or restart it (not
    run on a stock dedicated server). Statements typed one line at a
    time work, and a `$global` set on one line is read on the next (`$v = ...;`, then `setPosition($v, x, y, z);`) [R,
    the same build].
- **Picking a map in Create Game runs its `.cs` at once** (section 7, step 2). An unchanged copy of a stock `.mis` under
  a new name, with a new `.cs`, is listed as a new map [R, 1.004].
- **The picture of a map on the server set-up screen** is `prev_MAPNAME.bmp`, MAPNAME being the `.mis` name without its
  ending. It lies loose in a searched folder or in an open volume. A new map can have one; without it the place stays
  empty. Dynamix's are 196 x 132 with 8 bits, in Dynamix's own bitmap form; whether the colours of a plain 8-bit `.bmp`
  come out right is not known. The screen lists only `Multiplayer\*.mis` [E, 1.004; not run with a new map].
- **A pilot's face or a squad logo of your own** has to be an 8-bit `.bmp` made for the menu's colours; a plain
  picture from a paint program most likely shows wrong ones [E, 1.004; not run]. Dynamix's `RemapArt.exe`, in the game
  folder, makes the right form: put a 24-bit picture into `faces\` (100 x 100) or `logos\` (50 x 50), then run it. It
  changes the file, so keep a copy [S, Pilot Guide]. Other players see neither [E, 1.004].
- **A shape in another size** on the stock game is an enlarged copy of the model as a file of its own, under a new name;
  every player needs that file [E, 1.004; not run].
- **Attract mode:** left untouched at the main menu, the game plays the `.rec` files of its `Recordings` folder [R,
  1.004] (one made on a 1.004 server does not play: `commands.md` 8, `record`). No stock script sets the prefs below; a
  client sets them in `autoexec.cs` below its `exec("defaultPrefs.cs");`, which comes after stock `console.cs` sets
  `$playOldRecording = true;` (`autoexec.cs` runs later, after `datLoad.cs`), and no later stock line sets them [S].
  `$pref::RecPlayTimeOut` set from `autoexec.cs` or from a line at the end of `console.cs` worked [R, 1.003r and 1.000
  clients]. `$pref::NextRecordingTimeOut` and `$playOldRecording` set from a line at the end of `console.cs` worked [R,
  1.003r client; R, retail 1.000 client]. Not run: either of the two set from `autoexec.cs`.
  - **`$pref::RecPlayTimeOut`** is the wait in seconds at the main menu before the first recording plays; unset, none
    had played after 50 s [R, 1.003r client]; not known: whether the exe has a default of its own. With no `.rec` in
    the folder nothing plays [R, retail 1.000 and 1.003r clients alone]. When a recording ends
    the client goes to the SELECT RECORDING screen with the next recording marked and plays it; after the last the play
    view stays as one still picture [R, retail 1.000 client].
  - **The first recording is the first line of the SELECT RECORDING list,** which looks like name order, letter case
    aside. Not known for sure (a reading, not tested).
  - **`$pref::NextRecordingTimeOut`** is the wait in seconds on the SELECT RECORDING screen before the marked recording
    starts; unset acts as about 15 s [R, 1.003r client alone].
  - **`$playOldRecording`** decides whether a recording of another version plays. False: a recording of another version
    prints `obsolete recording (V 000.305r, current is V 001.000r)` and the game goes back to the menu; true: it plays.
    The four shipped recordings say `V 000.305r`; a recording made on 1.000 plays on 1.000 with it false [R, retail 1.000
    client alone]. Stock `console.cs` sets it true at every start without `-s`.
  - **Before the play the game runs a `.cs` with the recording's name,** if one lies beside it: "playing "test.rec"
    causes Starsiege to try to run the script "test.cs"" (Dave Scott of Dynamix, "Fun with the recorder") [S]. With none
    the console prints `exec: invalid script file recordings\<name>.cs` [R, retail 1.000 client]. Its use: `ffEvent(10,
    2, 20, 3);` skips from second 10 to 20, with a fade out of 2 s and a fade in of 3 s that is done at 20, as three
    recordings on Dynamix's 1998 test discs do (`No Guns 4U.cs`); `ppStart();` in the console shows the seconds while a
    recording plays [S].

**Testing** [C]: enable the console (click the small white mark under the version number on the
main menu, or put `console::enable(true);` in `autoexec.cs`), host the map, and open the console
with `~`. A load problem shows as `Line: N - SYNTAX ERROR.`; `echo()` output appears there too.
Functions can be redefined live by typing them on one console line. `$Console::logMode = 1;` writes the console to
`console.log` in the game folder [R, 1.004]; read it back with `scripts/log_errors.py`.
- **Cinematic shapes on a dedicated server.** Stock `sound.cs` opens `cinematic.vol` at start-up, but `console.cs` runs
  `sound.cs` only when the game is not a command-line server, so a dedicated server never opens it [S]. A mission that
  uses cinematic shapes opens it in its own `.cs`: `newObject(cinematicsVol, SimVolume, "cinematic.vol");` [S, Mission
  Editor readme; community maps do it, C]. **The shapes themselves lie in `gameObjects.vol`,** which every start opens,
  a dedicated server's too: in all copies looked at (the American, German and French discs, the test discs, community
  installs) `cin_drop.dts` and `cin_cydrop.dts` are there and `cinematic.vol` holds only sounds [S]. So the shapes
  probably load without the line (not run); Dynamix asks for it, so keep it.
- **Models of your own in a volume: open the volume in `onMissionLoad()`, make the model in `onMissionStart()`.** With
  both at one moment a player who is already in the game runs into the model and does not see it [R, 1.004 server].
  The `true` makes the players' games open the volume too [E, 1.004]. Every player needs the file: one without it was
  sent back to the main menu, "Could not load Volume: ..." [R, 1.004 server].

  ```
  function onMissionLoad()
  {
     newObject(my_models, SimVolume, "my_models.vol", true);
  }

  function onMissionStart()
  {
     $my_house = newObject("my_house", StaticShape, "my_house.dts");
     addToSet("MissionGroup", $my_house);
     setPosition($my_house, 100, 200, getTerrainHeight(100, 200));
  }
  ```

**The terrain editor's `$TED::` values** [S; the engine side E]. Only the stock editor scripts set or read them; no
map, server or client script of the corpus does. In the mission editor (`-me`) F4 runs `MEShowTed()` (stock `move.cs`)
and O the TED options box, "different from the options menu you will see with the ME" (Mission Editor readme).
`ted()` sets every value and passes it to the editor (`Ted::setHeightVal($TED::heightVal);` and the others). Two
definitions: stock `stdlib.cs` and `ted.cs`; `editor.cs` runs `exec("ted.cs")` when the editor first loads, so in the
editor `ted.cs`'s is the one in effect. It differs from `stdlib.cs`'s in `$TED::pinMaxVal` (12, not 6), the three
`...DisplayFill` values (false, not true), `$TED::terrainExt` (`"ted"`, not `"ted.vol"`), no `$SimTerrain::InteriorMask`
line (`stdlib.cs`'s: `( 1 << 13 ); // from defs.h`), and it shows its window only `if( !$ME::Loaded )`.
- **The options box's fields, by name** (the readme's labels; the match is by name only): Height Adjust (Elevate,
  Depress, RaiseHeight, LowerHeight) `$TED::adjustVal` 5; Height Set `$TED::heightVal` 50; Scale Factor `$TED::scaleVal`
  1; Pin Detail Min `$TED::pinDetailVal` 0, Max `$TED::pinMaxVal` 12; Smooth Adjust `$TED::smoothVal` 0.5; Flag Mask
  `$TED::flagCorner`, `flagEdit`, `flagEmpty1`..`3` (holes of 1, 2x2, 4x4 tiles), `flagFlipX`, `flagFlipY`, `flagRotate`,
  all false; Paste Mode `$TED::pasteHeight`, `$TED::pasteMaterial` (true: "defaulted to on"); Brush Snap and Feather
  `$TED::brushSnap`, `$TED::brushFeather` (true); Display Options `$TED::selection...`, `hilight...`, `shadow...`
  (`DisplayFrame`, `DisplayOutline`, `DisplayFill`, `ColorFrame`, `ColorFill`, a palette index) and
  `$TED::blockDisplayOutline`. Seed Value, Gen. Random and Quick Light are `$ME::terrainSeed`, `$ME::genRandSeed`,
  `$ME::LightQuick` (`editor.cs`'s `ME::init()`). The material list sets `$TED::matIndexVal` through
  `Ted::setMatIndexVal()`. When the box shuts, `MEHideOptions()` calls `Ted::GetConsoleOptions();`, which reads the
  values back into the editor [S; the names it reads E].
- **The others:** `$TED::success` is set by each `Ted::` query, and stock tests it after one (`%i =
  Ted::getNumTerrainTypes(); if( $TED::success == true )`, `editor.cs`); `$TED::currPath` is the folder a new mission's
  files are named in (`newmission.cs`: `strcat( $Ted::currPath, %missionName, ".ted.vol" )`, the `.cs` and `.mis` the
  same); `$TED::currFile`, `$TED::diskName` the open terrain file, set by the editor's open and save [E];
  `$TED::mainWindow` the canvas (`"simCanvas"` when `ted()` gets no argument); `$TED::castInteriorShadows` true;
  `$TED::castHiresShadows` is read by the engine [E] and set by no script.
- **`ted.cs`'s `ted()`, in outline** (stock `ted.cs`; the lines elided are the `$TED::` assignments named above, each
  `$TED::name = value;`, in the order of the list):
  ```
  function ted( %window )
  {
     if( %window == "" )
     {
        $TED::mainWindow = "simCanvas";
     }
     else
     {
        $TED::mainWindow = %window;
     }
     $TED::flagCorner                 = false;
     // ... every other $TED:: value, through $TED::editValue = "";
     Ted::initTed();
     Ted::attachToTerrain();
     Ted::setHeightVal( $TED::heightVal );
     Ted::setAdjustVal( $TED::adjustVal );
     // ... setScaleVal, setPinDetailVal, setPinDetailMax, setSmoothVal, setMatIndexVal, the Show/Color calls
     Ted::setSnap( $TED::brushSnap );
     Ted::setFeather( $TED::brushFeather );
     Ted::setBlockOutline( $TED::blockDisplayOutline );
     // only show if not in new editor
     if( !$ME::Loaded )
     {
        Ted::window( $Ted::mainWindow );
        setMainWindow( $Ted::mainWindow );
        cursorOn( simCanvas );
        GuiNewContentCtrl( simCanvas, SimGui::TSControl );
     }
  }
  ```
  A copy is taken whole from the game's own `ted.cs` (in `scripts.vol`), not rebuilt from this outline.
- **Changing one** (a reading of the order; no script of the corpus does it): when the editor first loads, `editor.cs`'s
  `ME::init()` runs, in this order, `exec("move.cs")`, `exec("med.cs")`, `exec("ted.cs")`, `exec("terrains.cs")`,
  `exec("RegisterObjects.cs")`, then the user's `editorconfig.cs` "to allow overriding of ted/med variables", then calls
  `ted();`, which sets every `$TED::` value again. Stock calls `ted()` in two places: there, at the editor's first
  load, and in the mission editor's "Run TED" entry (`winMissionEditor.cs`: `simTreeRegScript( MissionEditor, "Run
  TED", "Ted(simCanvas);" );`). F4's `MEShowTed()` (`editor.cs`) does not call it [S]. Stock `stdlib.cs` defines a
  `ted()` too; `ME::init()`'s `exec("ted.cs")` comes later, so `ted.cs`'s is the one in effect [S, read from the order].
  A `$ME::` line at the top level of `editorconfig.cs` stands (`ME::init()` set those before it), a `$TED::` line is
  reset. The definition executed later wins, so a `ted()` defined in `editorconfig.cs`, copied from `ted.cs` with the
  value changed, is the one `editor.cs` then calls. A loose `editorconfig.cs` replaces the stock one (in
  `scripts.vol`), which holds the editor's T, G and B keys (select, deselect, smooth while held): copy the stock file
  and add `ted()` at its end [S]. `exec("editorconfig.cs")` finds the file like any script, on the search path of
  `repath.cs` (section 7: the game folder, `scripts` and the others) [S, read; not run]. Calling `Ted::setAdjustVal()`
  and the like by hand after `ted()` has run is not shown by any script either. Names are not case-sensitive: stock
  writes `$Ted::mainWindow` and `$TED::mainWindow` for one value.
- The `ted.vol` menu scripts (`new.cs`, `open.cs`, `sethval.cs` ...) are in the older console form and use `$Ted::`
  names of their own (`Ted::bW`, `Ted::undoLim`): the checker does not check that form (`fixing-scripts.md`).

**Saving in the mission editor** [E, 1.004; not run]:

- **Before you save, make one stroke with the terrain brush.** Dynamix's readme says that a save writes both files, the
  `.mis` and the `.ted.vol` [S]. 1.004 leaves the terrain out, without a message, when since the load it was changed
  only by undo, redo, relighting, `LS::ApplyTextures()` or `LS::ApplyLandscape()`. One stroke is enough for the later
  saves too.
- **Copy both files before each save.** A crash or a full disk in the middle leaves half a file, and the old one is
  gone.
- Load the map again and look before you go on: the save can report success although the terrain was not written.
- **Undo for objects takes back the last move and nothing else.** A deleted or cut object does not come back, and redo
  does nothing (`ME::Undo()`, `ME::Redo()`). The terrain editor has an undo of its own, `Ted::undo()`.
- **With OpenGL, save before you change a building's settings:** Apply can crash the game.
- Do not change a player's vehicle, your own included, in the settings window: the values land in the wrong fields. AI
  vehicles are safe.

**How far a player sees.** The terrain object of the map holds it, in metres: in the mission editor the fields
`Visible Distance:` and `Haze Distance:` [S, `editor.strings.cs`]. A script changes them with `setTerrainVisibility()`
(`commands.md` 2).

- **The haze starts nearer than its number:** at haze x haze / visible. With visible 2000 and haze 1000 it starts at
  500 m, not at 1000, and at 2000 m it is complete [E, 1.004; not run]. For a start at F write the square root of
  F x visible. It never starts beyond three quarters of the visible distance, and Dynamix advises a haze no larger than
  the visible distance [S, Mission Editor readme]. The stock maps have 1000 to 5000 visible, 470 to 4000 haze [S].
- Buildings, shapes and vehicles are drawn to 85 percent of the visible distance, the ground to all of it [E, 1.004].
- **The player can only shorten this,** with SCENERY DETAIL (section 4.1).
- **Haze distance and ambient light may be changed on a stock map** without keeping players out: Slade did so in the
  mission editor on `WAR_Martian_Standoff`'s map for his `Long Patrol`, and left the terrain editor and the editor's
  lighting section alone [C; not run].
- **Another vehicle appears only at about 1,200 m, however far the map's view reaches.** A multiplayer server does not
  tell a player's game of one that is farther off (how it measures, and the exceptions: `client-server.md` 1). In the
  campaign it is 1,200 m all round, and 3,000 m for a flyer [E, 1.004]. In two runs a crowd of 200 Hercs was seen from
  1,000 m and not from 2,400 m [R, retail 1.000 server, 1.003r client].
- **`Screen Size:` is how large a square of ground may look before it is drawn as four smaller ones.** A smaller number
  gives finer ground and fewer frames a second; 0 draws all the ground in view at its finest. Dynamix used 140 in
  nearly every map, 110 to 160 in the rest [S]. It acts for players on Software and Glide; 1.004 under OpenGL does not
  use it, nor, by the same reading, a pinned spot (one that the map maker marked to keep its exact shape) [E, 1.004].
  Pin in Glide or Software, as the 1.004 readme advises [S].
- **Place things by `getTerrainHeight(%x, %y)`, not by a distant picture.** Far ground is drawn coarser than it is, so a
  building or a Herc on a hill can seem to float or to sink, and a shot can stop at a ridge that is not on the screen.
  The height the command gives is the one vehicles stand on and shots hit [E, 1.004].
- **Keep the ground of your map between 0 and 2047 m, in squares of 32 m** (the usual size). Under OpenGL 1.004 draws a
  valley below 0 as if it were at 0, while the vehicles in it stand lower, and squares of any other size as 32 m ones
  [E, 1.004; not run]. A terrain changed or loaded again in the mission editor can end the game under OpenGL [E, 1.004;
  not run]: edit in Software or Glide.
- **Give every map a terrain object, and send along every texture your own buildings and shapes name.** Under OpenGL the
  game of a player ends without a message at the first picture of a map with no ground, and when a building or a shape
  whose texture file he does not have comes into view [E, 1.004; not run]. A map that works for you alone: compare the
  `.dml` lists of your buildings (the lists of texture names) with the files in your `.vol`.
- **Keep a shape, building or rock made for one planet on that planet's maps.** Some take their textures from the
  planet's own file and can end the game elsewhere, in the mission editor too. Named so: the Mars cache (`mwarehouse.dis`,
  two of whose textures are only in `Mars.Sim.vol`), the Mars mine's flash (`hMarsMine_FLASH.DTS`) and "the various
  rocks" (Buzzbum's readme to `ROMOD.cs`), a Mars rock on a Venus map (SLaSh's `Mapper's_Lounge.cs`) [C; not run].
- **A distant building whose foot the ground cuts off is not wrongly placed.** Under OpenGL some graphics drivers
  (AMD's, and Mesa on Linux) cannot tell two surfaces apart that lie close together far away: 0.4 m at 100 m, 1.5 m at
  200 m, about 10 m at 500 m [E, 1.004; seen with a 1.003 client, R, 1.003]. Do not raise the building: it would float
  from near by. A flat thing exactly level with the ground flickers on every card: lift it a little.

**Editor numbers and drop points** [S, Mission Editor readme]:

- **Editor numbers are not ids to keep.** The number the mission editor shows left of an object "is usually the same,
  but can change each time you load the mission": type it at the console to test (`damageObject(8284, 1000);`), but a
  script names the object by its full path (`damageObject("MissionGroup/RedBase/Command Center", 1000);`; a name may
  hold spaces).
- **Whose a nav marker is** stands in its `navType` in the `.mis`. On the stock multiplayer maps 240 is yellow, 241
  blue, 242 red, 243 purple and 249 nobody's, with a few exceptions. The campaign mostly uses 241, for the human and
  the Cybrid side alike [S, counted over the 75 stock missions]. Which picture each number draws is not known.
- **Drop points:** vehicles drop at the drop points of the group in turn (the first vehicle at the first, the second at
  the second; after the last the first again), facing the way the point's arrow points. A Herc or tank whose point lies
  a little below the ground is lifted onto it [E, 1.004; not run]. `mis_tree.py --find DropPoint map.mis` lists a map's
  drop points with their groups (`--groups` lists the groups only).
- **Which group:** with team play on, a vehicle drops at its team's group: `DropPointGroup1` yellow, `DropPointGroup3`
  red (stock `WAR_Martian_Standoff`, which allows only red and yellow, holds only groups 1 and 3; the community writes
  `$redHercDropGroup = "MissionGroup/DropPointGroup3";`) [S; C], `DropPointGroup2` blue and `DropPointGroup4` purple
  [E, 1.004]; with team play off every vehicle drops at the plain `MissionGroup\DropPointGroup` [E, 1.004]. The group
  follows `$server::TeamPlay` as the server read it at its start (section 3), not the allowed teams, so a team map
  holds a group for each team it allows. Dynamix's Mission Editor readme and `STDLIBIN.DOC` name group 2 red and 3
  blue; the stock maps and the engine have red at 3.
- Of the 24 retail multiplayer `.mis` files, 20 hold `MissionGroup/DropPointGroup` and `DropPointGroup1`..`4` (class
  `ESDropPointGroup`), 3 only `1`..`4`, and `WAR_Martian_Standoff.MIS` only `1` and `3` [S].
- **Keep nothing but drop points in a drop-point group:** the game asks every member of the group for its place, and in
  retail 1.000 a member that gives none (anything that is not a marker) leaves the place unset, so a joining vehicle can
  land at a random spot and the server can end [E, read in retail 1.000, not run in the game].
- **A script walks a drop-point group like any other group** and reads or moves each point: `%ob =
  getNextObject("MissionGroup\\DropPointGroup", 0);`, then `getPosition(%ob, x)` (`y`, `z`, `rot`) and
  `setPosition(%ob, ...)`, the next with `getNextObject("MissionGroup\\DropPointGroup", %ob)` (Tem's `moveDPG()` in
  `DM_City_moving_code.cs`, which moves a city and its drop points together) [C].
- **A team base that travels:** in Velax's `S&S Check Your Seals.cs` a function runs every 10 s and puts one of the team's
  ten drop points, in turn, beside the tank that leads the team's caravan
  (`setPosition("MissionGroup\\dropPointGroup3\\droppoint" @ $dpn, $x + 10, $y + 10, $z + 20);`), and the team's nav
  marker on it, so players come in at the convoy [C; not run].
- **A map can do without drop points:** four maps of the pack `lowLag_Maps.zip` (SoMeOnE's `TDM_Winter_Wasteland.cs` is
  one) have none and place each vehicle in `vehicle::onAdd()` with `setPosition()`, stepping through a row of places per
  team with a `$global`, "to reduce download on cycle" [C]. The heading passed there does not turn a player's vehicle
  (`commands.md`, `setPosition`), and `reDrop()` has no point to use (a reading).
- **Sensorable** (a flag of a StaticInterior in the mission editor's inspector): with it off, the building is not drawn
  on the radar (with it on, a mark), yet it still stops a Herc driven into it and a Laser shot at a target behind it,
  and that target can still be selected [R, 1.000 server, 1.003r client]. SLaSh's `Mapper's_Lounge.cs` tells its
  players that "making objects un-sensorable helps to reduce map lag" [C]; on a client's frame rate `sensorable` 0 made
  no difference the runs could tell apart, and StaticInteriors in view cost about 1 fps at most [R, 1.000 server, 1.003r
  client, nothing moving]. **What costs a client frames is the ground in view:** a frame takes longer the farther the
  ground in view reaches, more than the buildings on it, and a trace puts most of the frame in drawing the terrain
  [R, E, retail 1.000 client, OpenGL, one PC; not run: another graphics card]. How much ground is drawn is the
  player's SCENERY DETAIL (section 4.1). Not measured: the server and the link; whether an AI sees or shoots through an
  interior with the flag off.
- **`damageObject()` destroys one Zen power generator only, with no chain, and calls neither
  `structure::onDestroyed()` nor `structure::onAttacked()`, though the map defined both** [R, retail 1.000 server,
  1.003r client; stock `CE2.cs`'s call, `damageObject(<generator>, 50000)`, on a map's `xzen_dark.dts` generators].
  Thirty destroyed in front of a joined client did not lower its frame rate. sshmaps' `CTF_Fortresses map info.txt`
  (/ {HM} Sabre -*-) says that destroying them "may cause lag" and that damage to one "will set off a chain reaction"
  [C].
- **A generator destroyed by an AI's weapon fire calls `structure::onAttacked()` and `structure::onDestroyed()`** (the
  plain form), naming the AI [R, retail 1.000 server, 1.003r client; a stock WAR generator, `hMoongenerator.dts`]
  (`handlers.md`, "Structure callbacks"). Not run: a player's fire; a Zen generator destroyed by weapon fire.

## 10. The multiplayer map script skeleton [S]

What a stock deathmatch map script does, written from scratch (`SKILL.md` section 2.2 says what each part is for and what happens when a map redefines a library callback):

```
$missionName = "DM_My_Map";            // stock maps use the file name; shown in the rules text

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");                   // or CTFstdLib.cs

// read only by the Create Game screen: a dedicated server takes
// TeamPlay and the AllowTeam lines from its config (section 3)
function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   $healRate = 100;                    // read only by pad triggers a map defines itself (DM_Cold_Titan_Night.cs);
                                       // multiplayerStdLib.cs's Zen pads use fixed numbers
   $ammoRate = 3;
   $padWaitTime = 45;                  // these two: read by the team pads (multiplayerStdLib.cs sets 40 and 70);
                                       // set here they do not reach the rules text (below)
   $zenWaitTime = 90;
   marsSounds();                       // ambient sound set from the mission library
}

function onMissionLoad()
{
   // left over from missionStdLib.cs
   logStandardMissionStart();          // the mission log; most stock maps leave this line out

   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
}
```

**The pads' waiting times in the rules text.** `DMstdLib.cs` and `CTFstdLib.cs` write the rules text at their `exec`
(`setRules();` at their top level), while the times are still 40 and 70. So a map that sets others in
`onMissionStart()`, as stock `DM_Impact.cs` does (45 and 90), still shows 40 and 70 in its rules text.
To show the map's own times, set the two at the top level under the `exec` lines and call `setRules();` after them
("anything that redefines the rules needs to do this", `CTFstdLib.cs`) [S, read from the order; not run].

**Dynamix's templates** [S]: `DM_Template.cs` and `CTF_Template.cs` (author "Youth in Asia", on the retail 1.02 disc
in `EXTRAS\EDITOR\DOCO`, beside `STDLIBIN.DOC`, which says a DM or 4-team TDM map needs only `DM_Template.cs` renamed).
- `DM_Template.cs` is this skeleton without the `logStandardMissionStart();` line, with the ambient sound lines
  commented out to pick one. Its comments: `$server::AllowDeathmatch` and `$server::AllowTeamPlay` "Do not edit this
  line!!!", the two `exec()` lines likewise; "All DM's must include DropPointGroup", "All TDM's must include at least 2
  teams", "For straight DM's, everyone is red" (`DMstdLib.cs`'s `vehicle::onAdd` puts a player's vehicle on red outside
  team play).
- `CTF_Template.cs` sets `$maxFlagCount` (4), `$flagValue` (5), `$carrierValue` (2), `$killPoints` (1), `$deathPoints`
  (1), `$flagTime` (240) before its `exec()` lines, `$server::TeamPlay = true` and `AllowDeathmatch = false` ("Do not
  edit"), and its `onMissionStart()` calls `initGlobalVars()` (`CTFstdLib.cs`'s) before the sound line. Its
  `disableTeam` lines: section 3.

**Testing for team play:** the stock libraries write `if($server::TeamPlay == true)` (and `!= true`), once
`== "True"` (`DMstdLib.cs` `initScoreBoard()`); the community writes the same (`== true` in over 300 files, `== "true"`
in about 200, a bare `if($server::TeamPlay)` in about 30) [S, C]. Any of these reads the switch; copy the stock form.

**What the stock libraries' callbacks do: repeat it when a map script defines one again** [S]. A function the map
script defines replaces the library's of the same name, whole. The code of each, whole: `stock-callbacks.md`. The facts
of each, so that a map's own version can keep them:

*Deathmatch and team deathmatch, `DMstdLib.cs`:*
- `player::onAdd(%player)`: `player::onAddLog(%player);`, then the welcome line to that player
  (`say(%player, 0, *IDMULT_DM_WELCOME);`, `*IDMULT_TDM_WELCOME` in team play).
- `vehicle::onAdd(%vehicle)`: only when `$server::TeamPlay` is not true, and only for a player's vehicle
  (`playerManager::vehicleIdToPlayerNum(%vehicle)` not 0): `setTeam(%vehicle, *IDSTR_TEAM_RED);`. For an AI vehicle, and
  in team play, it does nothing. The `return` for an AI stands inside the test for no team play, so lines appended to a
  copy run for players only in deathmatch, but for AI too in team play: test the player number again before them.
- `vehicle::onDestroyed(%destroyed, %destroyer)`, three steps: `vehicle::onDestroyedLog(%destroyed, %destroyer);`; then
  `%message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));` said to everyone (`say(0, 0,
  %message);`) when it is not empty; then, in team play only, a team kill is when `getTeam(%destroyed) ==
  getTeam(%destroyer)` and the two are not the same vehicle: `antiTeamKill(%destroyer);`. The checker warns when a
  deathmatch map's own `vehicle::onDestroyed` has neither of the first two steps (220 of the 269 deathmatch maps that
  define their own keep them [C]).
- **The score:** `vehicle::onDestroyed` keeps none: the game counts kills and deaths itself (`getKills(%player)`,
  `getDeaths(%player)`), and `getPlayerScore(%player)` is kills times `$killPoints` (3) less deaths times
  `$deathPoints` (2). `DMstdLib.cs` sets those two at its top level (`$killPoints = 3;` `$deathPoints = 2;`) and then
  calls `setRules();`, which writes them into the rules text, so a map that sets them before its
  `exec("DMstdLib.cs")` line is overwritten. A deathmatch map changes the points in its `onMissionStart()`
  (`$killPoints = 5; $deathPoints = 1;`, community `Cybrid_Hall_Ways.cs`) [C]; the rules text, written once when
  `DMstdLib.cs` runs, then still shows 3 and 2, so stock `DM_Requiem_for_Gen_Lanz.cs` writes its own rules text with
  `$killPoints` (`setGameInfo(%rules);` in its `onMissionLoad()`) [S]. (`CTFstdLib.cs` does not set them, so
  `CTF_Template.cs` sets them before its `exec()` lines.)
- `initScoreBoard()`: deletes `$ScoreBoard::PlayerColumn*` and `$ScoreBoard::TeamColumn*`, sets the columns, and ends
  with `serverInitScoreBoard();`. Player columns: Squad `getSquad`, Score `getPlayerScore`, Kills `getKills`, Deaths
  `getDeaths` (headers `*IDMULT_SCORE_SQUAD`, `_SCORE`, `_KILLS`, `_DEATHS`); team play puts Team `getTeam`
  (`*IDMULT_SCORE_TEAM`) first. Team columns: Score `getTeamScore`, Players `getNumberOfPlayersOnTeam`, Kills
  `getTeamKills`, Deaths `getTeamDeaths`. The player's name needs no column. **To add a column,** define
  `initScoreBoard()` again in the map script with these lines and one more pair before `serverInitScoreBoard();`:
  `$ScoreBoard::PlayerColumnHeader5 = "AI Kills"; $ScoreBoard::PlayerColumnFunction5 = "mym_getAIKills";` (5 without
  team play; with it Team takes 1, so the new pair is 6), and a function `mym_getAIKills(%player)` that returns the value
  (a prefix of the map's own, SKILL.md 1.2); plain text works as a header (community maps use up to 8 columns [C]).
  Where to reset a count and what the columns hold by game type: `patterns.md`, section 9.

*Capture the flag, `CTFstdLib.cs`:* `player::onAdd` says the welcome line; `vehicle::onAdd` counts a player's vehicle into its
team (`adjTeamCount(%team, 1);`) and puts that team's flag back in play when it is the first; `vehicle::onDestroyed`
counts it out, drops a flag the vehicle carried (with its message and sound) and scores a carrier kill;
`getPlayerScore` is flags times `$flagValue` plus carriers killed times `$carrierValue` plus other kills times
`$killPoints` less deaths times `$deathPoints`. These are long: a CTF map that needs lines of its own in one of them
starts from a copy of the library's function, as the community's edited libraries do (`patterns.md`, section 5) [C].

*Every map, `missionStdLib.cs`* (`loadMission()` loads it before the map) [S]: `onMissionLoad()` calls
`logStandardMissionStart();`, which writes "Mission Started" and the server's settings to the mission log;
`onMissionEnd()` calls `logStandardMissionEnd();`, the final scores; `player::onRemove` calls
`player::onRemoveLog(%this);`, a line for each leave. `player::onAddLog(%this)`, a line for each join, is defined here too, but
`missionStdLib.cs` has no `player::onAdd` of its own: `DMstdLib.cs`'s calls it, `CTFstdLib.cs`'s does not. Each writes only when
`$missionLogFile` is set. 23 of the 24 stock maps with an `onMissionLoad()` of their own leave `logStandardMissionStart();`
out (`CTF_Balance_of_Power.cs` keeps it), so on those maps the log has no "Mission Started".

**The mission log: what the stock maps write** when `$missionLogFile` names a file [S, read; not run]:
- each kill (all maps but `Starsiege_Football`), each join (the `DM_` maps only), and the final scores (all maps, but
  the map's name is not in them);
- nothing when a player leaves: `multiplayerStdLib.cs`'s own `player::onRemove` replaces the one above.
- **It holds the players' network addresses: do not pass it on.**

**The checker warns on any callback a map defines again that calls none of what the chain's earlier definition calls**
(itself or through the map's own functions), and names those calls; a call the map makes in another of its functions
counts as kept (stock `CTF_Stab_n_Grab.cs` calls CTFstdLib's `initGlobalVars()` in its `onMissionLoad()`, not in its
`onMissionStart()`). Where all that is left out is a mission-log call (those above, or `vehicle::onDestroyedLog()`), it says so only with `--strict`
(rule `mission-log`): the stock maps and Dynamix's `DM_Template.cs` leave `logStandardMissionStart();` out themselves.
