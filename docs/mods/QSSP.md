# QSSP, the Ghosts' single-player library

QSSP is a library for single-player campaign missions, made by the Ghosts: ShatteredStar, SoMeOnE and Mercurial. It is
part of the Ghosts Starsiege Expansion (GSE), a large package of vehicles, weapons and campaigns. Two campaigns of the
package use it: **Haunts** (2001) and **Traces** (2003 to 2004).

The idea is simple. You put a **tag** on an enemy, and the library notices when that enemy is destroyed. When enough
of them are gone, it calls the next **step** of your mission.

With this page you can read those missions, write one of the same kind, or take the idea into a mission of your own.
**The files are not included:** see [The files](#the-files). It was all read in the scripts and the `.mis` files. **It
was not checked in a running game.**

**A warning from the author.** SoMeOnE wrote at the release that the mod sets "were never fully completed" and that
there are still things that "can possibly crash Starsiege or even your computer (mostly it comes from the campaigns,
Haunts in particular)".

## Before you start

- This page is about the scripts. The vehicles and weapons of the expansion are only named.
- You need to know what a function and a variable are. [`GETTING_STARTED.md`](../GETTING_STARTED.md) explains both.
- A campaign mission has parts that every mission has, such as the briefing. They are in [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md),
  section 2.2.

### The words

**Words used on this page**

| Word | Meaning |
|---|---|
| mission | two files of the same name: the `.mis` holds the ground and the objects, the `.cs` is the script |
| campaign | a folder of missions played one after the other, with a file `campaign.cs` |
| library | a script that several missions load |
| `exec` | the command that loads another script |
| callback | a function that the game calls when something happens, such as `vehicle::onDestroyed()` |
| global | a variable that starts with `$`. Every script can see it |
| vehicle ID | the number that the game gives to a vehicle |
| dot-operator variable | a value kept on an object, such as `%v.DFlag` |
| tag | here: the word that a mission writes into an object's `.DFlag` |
| step | here: one of the functions `QSSP::seq1()` to `QSSP::seq4()` |
| objective | one line of the player's list of tasks. A primary one decides the mission |
| debriefing | the screen after the mission: won or lost |
| order | a command to a vehicle driven by the computer: attack, guard, shut down |
| pilot id | the number of a set of values that says how a computer driver behaves |
| group | a folder of objects in the `.mis`, such as `MissionGroup/enemy/quad1` |
| salvage | parts of destroyed vehicles that the player keeps |

### The page

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files) and [Installing and running](#installing-and-running)
- [A whole mission, step by step](#a-whole-mission-step-by-step) and [Writing your own
  mission](#writing-your-own-mission)
- [The functions your mission writes](#the-functions-your-mission-writes) and [the functions the library
  offers](#the-functions-the-library-offers)
- [Settings](#settings)
- [How the three libraries differ](#how-the-three-libraries-differ)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing) and [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources) and [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

The library does what every mission needs, and the mission writes only its own story. The library starts the
mission, finds the player's vehicle, counts what is destroyed and ends the mission. The mission makes the enemies,
gives the orders and writes the steps.

### The tags

**One line ties an enemy to a step.** This one is from `gl2.cs` (Haunts; Mercurial, ShatteredStar):

```
 $Sim::q1.q1.DFlag = "count1";
```

`$Sim::q1.q1` holds the vehicle ID of an enemy. When that enemy is destroyed, the library reads the tag:

| Tag | What the library does when the object is destroyed |
|---|---|
| `"count1"` to `"count4"` | adds 1 to the counter of that number. At the goal it calls the step |
| `"seq1"` to `"seq4"` | calls that step at once |
| `"obj1"` to `"obj4"` | calls `QSSP::obj1()` to `QSSP::obj4()` at once |

- The counter of `"count1"` is `$Sim::count1`, its goal is `$Sim::count1goal`. The mission sets the goal.
- Vehicles and buildings can both have a tag. An object has one tag at a time.
- Write a tag exactly as in the table, in small letters.
- **Tags on turrets work only with the Origins library.**

<details>
<summary>Evidence and details</summary>

- The tag is read in `vehicle::onDestroyed(%v, %d)` and `structure::onDestroyed(%s, %d)`, lines 44 to 88 of
  `QSS_libSequence_Haunts.cs` [C]. `QSS_libSequence_Origins.cs` has the same in `turret::onDestroyed()`.
- `QSSP::count1()` to `QSSP::count4()`, lines 92 to 98, compare each counter with its goal (`>=`).
- `==` tells capital from small letters: `"Count1"` is not `"count1"` [R, 1.004].
- The missions use `count1` to `count4`, and `"seq4"` once (`TA3.cs`, a repair drone). None uses an `obj` tag or writes
  `QSSP::obj1()`.

</details>

### The start

Within five seconds of the start the library calls three functions of your mission: `QSSP::actors()` makes the
vehicles, `QSSP::counts()` sets the goals, `QSSP::patrols()` gives the first orders.

### Winning and losing

- **The mission is won when your step calls `QSSP::win()`.** Set your primary objectives to completed first: the game
  judges by them.
- **It is lost when something calls `QSSP::lose()`.** The library marks every objective that is still active as
  failed, shows a message and ends the mission.
- In Haunts the mission is also lost when a squad mate is destroyed. For one who may be lost, write
  `%vehicle.letDie = true;`.
- The library does nothing when the player's own vehicle is destroyed. The game sees that by itself.

<details>
<summary>Evidence and details</summary>

- The start is `onSPClientInit()`, line 15 of the Haunts library.
- "Squad mate" is any vehicle of team Yellow that is not the player's: line 66 [C].
- `forceToDebrief()` gives a win when every primary objective is completed or ignored and the player is alive [E,
  1.004].

</details>

## The files

The files are not included with this document. They are all in one download, `GhostSSExp.zip`.

| File | What it is |
|---|---|
| `QSS_libSequence_Haunts.cs` | the library for Haunts |
| `QSS_libSequence_Traces.cs` | the library for Traces |
| `QSS_libSequence_Origins.cs` | the library for Origins. Its missions are not in the zip |
| `QSS_libVehicles.cs` | `GSE::preLoadVeh()`, which makes a ready vehicle from a list |
| `GSE_libPreLoad.cs` | helper functions that the library calls |
| `GSE_libSinglePlayer.cs` | the texts of the missions |
| `GSE_logMissions.cs` | the mission log of Traces |
| `datLoad.cs`, `SSLoad.cs`, `SSStrings.cs` | load the package when the game starts |
| `GSE_Vehicles.vol` | the saved vehicles that `GSE::preLoadVeh()` loads |
| `QSS_Haunts_inventory.cs`, `QSS_Traces_inventory.cs` | what the player's vehicle bay holds at the start |
| `Campaign/Haunts/`, `Campaign/Traces/` | the campaigns: `campaign.cs`, the missions, their terrain |

| Campaign | Missions in the zip |
|---|---|
| Haunts | `gl0` to `gl5`, `gh1`, `gh2`. `gh3.cs` has no `.mis` |
| Traces | `TA0` to `TA5`, all |

**Haunts is not complete.** After `gh2` comes `GH3`, and its map file is missing. SoMeOnE's release was described as
having Traces finished.

<details>
<summary>Evidence and details</summary>

- `GSE_libSinglePlayer.cs` names the next mission of each: `IDSTR_GH2_NEXTMISSION = 00701075, "GH3";`, and after it
  `"GH4"`, which is not in the zip either.
- `gh3.cs` is a changed copy of `gh2.cs`, and still has the title of GH2.
- `aa3.cs` in the Haunts folder is an older mission (25 May 2001) that does not use the library. `cin_gl0`, `cin_gl1`
  and `cin_gl5` are scenes, not missions.
- The Haunts scripts name files that are not in the zip: the sound volume `GSE_Campaign_Haunts.vol`, the briefing
  films (`GL0_Briefing.smk` ...), `encyclopedia.ddb` and `scanX.ddb`.
- `GSE_Vehicles.vol` lacks 13 vehicles that the Origins lists 115010 and 115011 name (`OA0_captain.gse`, `OA_po_1.gse`
  ...).
- The heads: `QSS_libSequence_Haunts.cs` v1.05x, 24 Oct 2001, ShatteredStar; `QSS_libSequence_Traces.cs` and
  `QSS_libSequence_Origins.cs` v1.05x, 7 Mar 2004, ShatteredStar, SoMeOnE; `QSS_libVehicles.cs` v1.10x, 27 Nov 2001,
  ShatteredStar (the lists for Traces were added later, under the old date).

sha256 of the files (a number that tells you whether you have the same file):

```
1d9f364252d1ed6825e65b1d9ce0f990e416926db9a9aa93791fc44ef8628e60  QSS_libSequence_Haunts.cs
3b261eeef277396c5436c2d6293eb48aeb1c93350a7eda7b8c59ea999807fa0d  QSS_libSequence_Traces.cs
497bf58a9018a668f9adf6402fa3344a18aa68dce97bc39d91951989ff30fe20  QSS_libSequence_Origins.cs
6c88cf5d10f4e933f71e13687a00caac57564dc13953ac44ab7b373f87b4c426  QSS_libVehicles.cs
9e4ab018328c5c1ff600e88fa6b0ccc970ec921e0f421f0b31d312c430037451  GhostSSExp.zip
```

</details>

## Installing and running

**Use a second copy of your game folder.** The package replaces two of the game's own files, `datLoad.cs` and
`RegisterObjects.cs`. With them the whole game loads other vehicles and weapons, not only the campaigns.

The zip has no readme. These steps follow from its folders and from SoMeOnE's words at the release:

1. Copy your whole game folder.
2. Unpack the zip into the copy, with its folders.
3. Open `datLoad.cs` in a text editor and look at the line `$YEAR = 2797;`. The number picks the set of vehicles.
4. Leave 2797 for Haunts and Traces. "To play regular Starsiege, simply put in the number 2828" (SoMeOnE).
5. Start the game and choose the campaign under NEW GAME. The list shows the names of the folders.

The third set is 4101. It has no campaign.

<details>
<summary>Evidence and details</summary>

- The comment in `datLoad.cs` says "THIS FILE WILL LOAD STANDARD STARSIEGE" and speaks of "the included bat files".
  The file in the zip has 2797, and there are no bat files in it. SoMeOnE's text of January 2006 agrees with the code.
- 2797 is the set of the two campaigns: the zip's ready vehicles are named "2797 [Haunts] ..." and "2797 [Traces]
  ...".
- The NEW GAME list goes by folder name [R, retail 1.000].
- Which version of the game the authors used is not known.

</details>

### What is written to your disk

The package writes log files as web pages (`.htm`) as you play. They stay on your computer.

- `GSE_logServers.htm` (Haunts): each part that you salvaged. To stop it, set `$GSEL::LogWriteDisable = true;` after
  `GSE_libPreLoad.cs` has run.
- `GSE_Mission.htm` (Traces): who destroyed whom, the objectives, date and time. The names are those shown on the
  screen, so your own player name can be among them. It has no switch.

When the game starts, the package also makes three pages with little in them: `GSE_logIndex.htm`,
`GSE_logActions.htm` and `GSE_logConfigs.htm`. The single-player files write no network address.

## A whole mission, step by step

The shortest good example is `gl2.cs` of Haunts, "Into the Light", by Mercurial and ShatteredStar. Its story: destroy
four Cybrids, then four more, within 20 minutes. The code is from that file; `// ...` marks what is left out.

### 1. Load the library, then the settings

```
exec( "QSS_libSequence_Haunts.cs" );
exec( "QSS_libVehicles.cs" );
// ...
$Sim::mission = "GL2";
$Sim::time = 1200;
$Sim::salvage = 20;
```

Between these lines stand the briefing, two objectives and the drop point.

**The order matters.** The library deletes every variable that starts with `$Sim::` when it loads. Settings written
above the `exec` are gone.

Objective 1 starts as active. Objective 2 starts as `*IDSTR_OBJ_IGNORE`: the player does not have it yet.

### 2. Make the enemies and tag them

```
function QSSP::actors(){
 if( $Sim::actors == true ){ return; }
 $Sim::actors  = true;
 $Sim::q1 = "MissionGroup/enemy/quad1";
 $Sim::q1.q1 = GSE::preLoadVeh(107122, 0, 40, *IDSTR_TEAM_RED, "MissionGroup\\Sim\\Points\\p1", 120);
 addToSet($Sim::q1, $Sim::q1.q1);
 $Sim::q1.q1.DFlag = "count1";
 // ... the same for three more ...
 $Sim::sandal3 = GSE::preLoadVeh(107120, 0, 30, *IDSTR_TEAM_YELLOW, "MissionGroup\\Sim\\Points\\p1",  30); }
```

Read it like this:

- `$Sim::q1` names a group of the `.mis`, "quad 1". The `.mis` holds it empty.
- `GSE::preLoadVeh()` makes one vehicle: list 107122, entry 0, pilot id 40, team Red, within 120 metres each way of
  the object `p1`.
- `addToSet()` puts the vehicle into the group, so that one order can reach all four.
- `.DFlag` is the tag.
- `$Sim::sandal3` is the player's squad mate, on team Yellow.

### 3. Set the goals and the clock

```
function QSSP::counts(){
 if( $Sim::counts == true ){ return; }
 $Sim::counts = true;
 $Sim::count1goal = 4;
 $Sim::count2goal = 4;
 schedule( "QSSP::bell();", $Sim::time ); }
```

After 1200 seconds `QSSP::bell()` ends the mission as lost.

### 4. Give the first orders

```
function QSSP::patrols(){
 if( $Sim::patrols == true ){ return; }
 $Sim::patrols = true;
 tellIt( $Sim::sandal3, guard, $Sim::veh, high, one, $Sim::veh );
 schedule("tellIt( $Sim::q1.q3, guard, $Sim::veh, high, one, $Sim::q1.q3 );", 30);
 schedule("tellIt( $Sim::q1.q4, guard, $Sim::veh, high, one, $Sim::q1.q4 );", 45); }
```

`$Sim::veh` is the player's vehicle. The library has found it. Two of the enemies come after 30 and 45 seconds.

### 5. The first step: four destroyed

The library calls `QSSP::seq1()` when the fourth enemy with the tag `count1` is gone:

```
function QSSP::seq1(){
 if(missionObjective1.status == *IDSTR_OBJ_COMPLETED){ return; }
 missionObjective1.status = *IDSTR_OBJ_COMPLETED;
 actorTalks($Sim::veh, *IDSTR_CHAT_OBJECTIVE, "GEN_OC01.wav");
 schedule( "QSSP::new();", 10 ); }
```

`QSSP::new()` is the mission's own function. It sets objective 2 to active, makes four more enemies near the player
(within 1600 metres each way) and tags them `"count2"`.

### 6. The last step: won

`QSSP::seq2()` sets objective 2 to completed and calls `QSSP::win()`. That gives the reward for `"GL2"` and opens the
debriefing.

<details>
<summary>Evidence and details</summary>

- What `GL2.mis` holds: `DropPoint1`; the empty groups `Friendly` and `Enemy/Quad1` to `Quad4`; the groups `Sim/Paths`
  and `Sim/nav`; twelve nav markers without a name; and `Sim/Points/p1`, a shape that only marks a place.
- The reward stands in the library, in `QSSP::inventory()`: weapon 130 twice and component 411 once.
- `GSE::preLoadVeh(107122, 0, ...)` picks one of three saved vehicles, `GL2_Seek_1.gse` to `GL2_Seek_3.gse`.

</details>

## Writing your own mission

**You need no part of the package to use the idea.** The tag, the counter and the steps are plain script. To build on
the library itself, copy a mission:

1. Copy `gl2.cs` and `GL2.mis` under a new name, into the folder of your campaign. The `.mis` names a ground file,
   `Sunshine_Rifts.ted.vol`. It lies in `Campaign/Haunts/`; the package keeps such files beside the missions.
2. In the `.mis`, move the drop point and the shape `Sim/Points/p1`. Add more places like `p1` where enemies should
   appear. **Keep them more than 200 metres from the player** (see below).
3. In the `.cs`, write your texts into the briefing and the objectives. Plain text in quotes will do.
4. Set `$Sim::mission` to the new name, and `$Sim::time` in seconds.
5. In `QSSP::actors()`, make your vehicles, put them into a group and tag them.
6. In `QSSP::counts()`, set a goal for every counter that you use.
7. Write a step for every goal. The last one completes the objectives and calls `QSSP::win()`.
8. For a reward, write your own `QSSP::inventory(%which)` in the mission. The library knows only its own missions.
9. Name your mission in the `nextMission` of the one before it, or as `curMission` in `campaign.cs`.

Such a mission runs only in a game that has the package.

### A new name changes two things

**The Haunts library treats missions by their name.** Two things change when the name is no longer `"GL2"`:

- Enemies that appear within 200 metres of the player are moved away after 3 seconds, to a wrong place. In `GL2.mis`
  the enemies' place `p1` is 2 metres from the drop point.
- The squad mate's fire control works only when the name begins with `GL`.

**Use `%vehicle.letDie = true;` for friendly vehicles** if you build on the Haunts library and they may be lost.

### What else to know

The tool `tools/cs_gen.py` writes `campaign.cs` and the fixed parts of a campaign mission for the unchanged game. See
[`CS_GEN.md`](../CS_GEN.md), sections 21 and 24. It does not write missions for this library.

The Haunts maps hold a drop point, the empty groups `enemy/quad1` to `quad4` and `friendly`, and named shapes or markers
where vehicles appear. The names are the missions' own choice; Traces uses others.

## The functions your mission writes

| Function | When it runs | Who must write it |
|---|---|---|
| `QSSP::actors()` | 2 seconds after the start | every mission: the vehicles, their tags, often the first nav marker |
| `QSSP::counts()` | 3 seconds after the start | every mission: the goals, and the clock that ends it |
| `QSSP::patrols()` | 5 seconds after the start | every mission: the first orders, or nothing (`TA5.cs`) |
| `QSSP::seq1()` to `seq4()` | at the goal of `count1` to `count4`, or by a `"seq"` tag | one for each tag you use |
| `QSSP::obj1()` to `obj4()` | by an `"obj"` tag | one for each tag you use |
| `QSSP::inventory(%which)` | when the mission is won | with the Origins library; with the others, for a reward of your own |

**A step can run more than once.** The library asks for "goal or more", so each further tagged enemy calls it again.
`gl3.cs` tags 12 enemies and has a goal of 3. That is why its step starts with a test of the objective.

## The functions the library offers

### Ending the mission and moving vehicles

| Function | What it does | Library |
|---|---|---|
| `QSSP::win()` | gives the reward and ends the mission as won | all |
| `QSSP::lose(%how)` | fails the active objectives and ends the mission. `"timeup"` gives a text | all |
| `QSSP::bell()` | the same as `QSSP::lose("timeup")`, for a clock | all |
| `QSSP::cloneMe(%v)` | copies a vehicle and puts it at a random place | Haunts |
| `QSSP::cloneMe(%v, %p, %w, %s)` | copies a vehicle, with pilot id, place and group | Traces, Origins |
| `QSSP::bounceDrop(%v)` | moves a vehicle to a random place | all |
| `QSSP::setVehiclePos(%veh, %where)` | puts a vehicle on the ground at an object | Traces, Origins |
| `QSSP::randomTransport(%v, %x1, %y1, %x2, %y2)` | puts a vehicle at a random place between two corners | Origins |

### Other functions

| Function | What it does | Library |
|---|---|---|
| `QSSP::offCourse()` | warns the player. At the fifth warning four enemies appear | Haunts |
| `QSSP::salvage(%this, %prob)` | keeps parts of a wreck, each with the chance `%prob` in 100 | Haunts |
| `QSSP::sandal3FireControl()` | the squad mate `$Sim::sandal3` fires only after the player has hit an enemy. Names with `GL` only | Haunts |
| `QSSP::allowFire(%v, %a)` | wakes a vehicle, shows it on radar and sends it at `%a` | Traces, Origins |
| `QSSP::objective1(%status)`, and so on | sets an objective, with sound and log | Traces (1 to 5), Origins (1 to 6) |
| `QSSP::TracesPunish(%level, %who)` | makes three enemies that attack `%who`. `%level` is 0, 1 or 2 | Traces |
| `QSSP::AddVehicleSet(%vehicle)` | gives `Talon`, `Paladin`, `Zephyr` or `Hailstorm`, with parts, to the player's store | Traces |

`QSSP::objective1()` takes one of the words `active`, `ignore`, `failed` and `complete`.

### Two helpers from other files

- `GSE::preLoadVeh(%mission, %situation, %pilot, %team, %at, %dist)`, in `QSS_libVehicles.cs`, makes a vehicle from a
  list, near `%at`, and returns its vehicle ID. For a list of your own, add lines to its table with a new number for
  `%mission`. Each line names a saved vehicle, a `.gse` file.
- `tellIt(%subject, %do, %object, %speed, %formation, %leader)`, in `GSE_libPreLoad.cs`, gives an order, and if you
  like a speed, a formation and a leader.

## Settings

All of them go into the mission's `.cs`, below the two `exec` lines.

| Setting | Default | Meaning |
|---|---|---|
| `$Sim::mission` | none | name of the mission. It picks the reward |
| `$Sim::time` | none | length in seconds. Haunts shows it as a countdown |
| `$Sim::salvage` | none | chance of each part in 100, or `false`. Use `false` in Traces and Origins |
| `$Sim::count1goal` to `$Sim::count4goal` | none | how many must be destroyed. Set in `QSSP::counts()` |
| `$Sim::boundLast`, `$Sim::boundWarn` | none | for the off-course warning. Four Haunts missions set 20000 and 0 |
| `$map::name`, `$map::data` | none | name and version. Traces writes them to its log |

**Two dot-operator variables on vehicles:** `.letDie` (Haunts) is `true` for a friendly vehicle whose loss does not
end the mission. `.aFire` (Traces, Origins) is `"true"` for a sleeping enemy that wakes when the player hits it.

These globals the library sets for you to use: `$Sim::cli` (the player's ID) and `$Sim::veh` (the player's vehicle
ID).

## How the three libraries differ

The heart is the same in all three: the start, the tags, the counters and the steps.

| | Haunts | Traces | Origins |
|---|---|---|---|
| Squad mate lost | mission lost | nothing | nothing |
| Countdown on the screen | yes | no | no |
| Air for the pilot | no | 10 minutes without a life support part | no |
| Salvage | yes | no | no |
| Off course | warning, then enemies | `QSSP::TracesPunish()`, called by the mission | nothing |
| Tags on turrets | no | no | yes |
| Rewards | in the library | in the library | the mission writes them |
| Objectives with sound and log | no | 1 to 5 | 1 to 6 |
| Squad orders "Go Ghost" and "Make Repairs" | yes | no | no |
| Pilot ids | 30 to 34, 36, 37, 40 to 43 | 32 to 42 | 43 to 45 |

**Take the Haunts library for a mission with a squad mate, and the Traces library for one without.** The Origins
library calls `tracesSounds()`, which only the Traces library defines.

<details>
<summary>Evidence and details</summary>

- In Traces `QSSP::CheckLife()` looks for component 900 in the player's vehicle, 1 second after the vehicle is added.
  Without it a timer of 600 seconds is shown, and `QSSP::Lose("nolife")` runs after 610.
- `QSSP::lose()` fails objectives 1 to 4 in Haunts and Traces, 1 to 6 in Origins.
- `QSSP::allowFire()` has one name and two meanings. In Haunts, `QSSP::allowFire(%a)` lets the squad mate fire.
- Haunts moves enemies near the player in `QSSP::insideRadius()`, except when `$Sim::mission` is `"GL2"`. The test for
  `GL` in the fire control is in `QSSP::allowFire()`.

</details>

## How it hooks into the game

The library defines these callbacks. **A mission that writes one of them again replaces the library's.**

| Callback | What is lost if you replace it |
|---|---|
| `onSPClientInit()` | the start: nothing calls `QSSP::actors()` and the others |
| `player::onAdd()` | `$Sim::cli`, and with it `$Sim::veh` |
| `vehicle::onAdd()` | `$Sim::veh` |
| `vehicle::onDestroyed()` | the tags on vehicles, the salvage, the squad mate rule |
| `structure::onDestroyed()` | the tags on buildings |
| `turret::onDestroyed()` (Origins) | the tags on turrets |
| `vehicle::onAttacked()` | the fire control of the squad mate, or the sleeping enemies |
| `onMissionLoad()` | the music |

If you need one of them, copy the library's function into your mission and add your lines. `gl0.cs` does this with
`vehicle::onAttacked()`: its first line is the library's, the rest is new.

**Copy all of it.** `gh1.cs` copied only a part of `vehicle::onDestroyed()`: the counters work there, but the `"seq"`
and `"obj"` tags and `.letDie` do nothing.

**No stock behaviour is lost.** The game's own library has no `vehicle::onDestroyed()` for a campaign mission.

<details>
<summary>Evidence and details</summary>

- The chain of a campaign mission is `stdlib.cs`, `missionStdLib.cs`, the mission; here the mission execs the two QSS
  files first, so its own functions come last and are in effect [S, C].
- The Haunts library also redefines `addSquadmateOrders()` and `removeSquadmateOrders()`, with the seven stock orders
  and two more.
- The library needs `tellIt()`, `actorTalks()`, `nameStuff()`, `mercurySounds()` and `GSEL::logToServers()` from
  `GSE_libPreLoad.cs`, which the package loads at the start of the game.
- There are no remote commands. A handler for one script class, such as `pir01::structure::onDestroyed()` in `TA0.cs`,
  takes the place of the plain one for those objects.

</details>

## Techniques worth knowing

The tag is the first: a few lines, for any mission or map. Two more follow.

### A chain of distance checks

`gl0.cs` (Mercurial, ShatteredStar) looks every 5 seconds how far the player is from the goal. It schedules the next
look only while there is something to wait for, so it stops by itself.

```
 if( %d < 3000 && getDistance($Sim::veh, $Sim::sandal3) < 300 ){ QSSP::seq2(); }
 else{ schedule( "QSSP::distance();", 5 ); } }
```

### Sleeping enemies

In `TA4.cs` (SoMeOnE) eight pirates start shut down and hidden from radar. `QSSP::allowFire()` wakes them, two at a time
as the steps go by, or when the player hits one.

## Known problems

All of these were seen in the code. None was tried in the game.

### A clock runs on into the next mission

**The game's own scripts cancel waiting `schedule()` calls only on a dedicated server.** `QSSP::bell()` is scheduled at
the start, and a win does not cancel it.

So if you win early and start the next mission, the old clock may run out there and end that mission as lost. The 10
minutes of air in Traces have the same problem.

A remedy is in another campaign, Post-Prometheus by dun_Starscaper. Its mission `ab4.cs` begins `onMissionStart()`
with this line, which cancels everything that is waiting:

```
	flushConsoleScheduler();	//To prevent self-scheduling functions from ghosting over
```

The library has no `onMissionStart()` of its own, so your mission may write one.

### Vehicles outside MissionGroup

A vehicle that a mission makes should be put into `MissionGroup`. Left out, it can outlive the mission and disturb the
loading of the next one. In your own mission, add each vehicle with `addToSet()`.

The package leaves out several: the squad mate `$Sim::sandal3`, `$Sim::maria` in `gh1.cs` and `gh2.cs`, the four Cybrids
of `TA5.cs`, and the enemies of `QSSP::TracesPunish()`.

### Things that do not work as meant

| Where | What happens |
|---|---|
| all: the healing pad `ghostZen` | it never heals. Its function takes the trigger for the vehicle |
| Haunts: the squad mate's fire control | asks for pilot id 35, which does not exist. The block for 35 has `id = 34;` |
| Haunts: enemies too near the player | are moved to a wrong place: the x value is used for y as well |
| Haunts: off course | the count is never set back, so after the fifth warning each further one brings enemies |
| Traces, Origins: `QSSP::objective1(primary)` | does not make the objective primary, and spoils its status |
| Origins: the formation `convoy` | has a comma missing, so the places after it are shifted |
| Traces: missions after `TA0` | the log functions are loaded by `TA0.cs` only. Without it in the same session there is no log |
| `gh1.cs`, `gh2.cs` | time runs out and nothing happens: they call `QSSP::end()`, which only `gl3.cs` has |

<details>
<summary>Evidence and details</summary>

- **The clock.** Stock `loadMission()` cancels waiting calls only on a dedicated server [S]; in a hosted game they
  ran on in the next mission [R, retail 1.000]. In a campaign this was not tried. The game's clock runs on from
  one mission of a campaign to the next [R, retail 1.000]. `QSS::keepAlive()` in `gl5.cs` heals the player every half
  second and never stops, so it may run on too.
- **MissionGroup.** Seen with vehicles made by `newObject()`: the next load never ended (1.003r), or its campaign
  screen was drawn broken (1.000) [R]. The library uses `loadObject()`, which was not tried.
- **ghostZen.** `ghostZen::trigger::onEnter(%v)` has one parameter; the game passes the trigger first, then the
  vehicle. Its `$QSS:zen = 0;` is misspelt too, for `$QSSP::zen`. `GH1.mis` and `GH2.mis` have the object.
- **Too near.** `%y = getPosition(%v, x);` in `QSSP::insideRadius()`, line 155.
- **Off course.** `QSSP::forgiveCourse()` sets `$Sim::boundaryWarn`; the count is `$Sim::boundWarn`.
- **Objectives.** `%staus` for `%status` in the test for `"primary"`; `"secondary"` works.
- **Convoy.** `newFormation(convoy, 0, 0, 0,  0, 20, 0  -20, 0, 0, ...`: the game reads `0  -20` as a subtraction.
- **`QSSP::end()`.** The function of `gl3.cs` stays defined after that mission, so in one sitting it may still answer.

</details>

## Credits and sources

- **ShatteredStar:** the library, `QSS_libVehicles.cs`, the Haunts missions alone or with Mercurial.
- **Mercurial:** Haunts missions `gl0`, `gl2`, `gh1` and `gh2`, with ShatteredStar.
- **SoMeOnE:** the Traces missions, the Traces and Origins libraries with ShatteredStar, the release.
- **Velax:** named beside SoMeOnE in the version line (`$map::data`) of every Traces mission.
- **S-110, WaveFunction, Temujin, Orogogus, Crow:** named in the heads of other files of the package.
- **dun_Starscaper:** `ab4.cs` of Post-Prometheus.

<details>
<summary>Files read for this page</summary>

- From `GhostSSExp.zip`: the three `QSS_libSequence` files, `QSS_libVehicles.cs`, the inventory and pilot files of
  Haunts and Traces, `GSE_libPreLoad.cs`, `GSE_logMissions.cs`, `datLoad.cs`, `SSLoad.cs`, `SSLoad2797.cs`.
- In parts: `GSE_libSinglePlayer.cs`, `SSStrings.cs`.
- The missions `gl0` to `gl5`, `gh1` to `gh3` and `TA0` to `TA5` (`.cs`), and the object lists of their `.mis` files.
- `ab4.cs` of Post-Prometheus, from `PPcampaignAB122.zip`.
- SoMeOnE's words: in the news item "StarSiege: GSE mod" on The Junkyard, 29 January 2006, posted by IVIaedhros.

</details>

## How we know

This page was read in the files; nothing was checked in a running game. The code is what "the script does", not a
promise that it works. Line numbers are those of `QSS_libSequence_Haunts.cs`. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script: here the package's own files |
| [S] | a script that came with the game |
| [R, version] | a run of that version of the game |
| [E, version] | reading that version of the game's program. This is the weakest: doubt it first |
| none | the package's own files too |

Facts tagged [R] or [E] are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md). 1.003r is the community's 1.003 build of 2021.
