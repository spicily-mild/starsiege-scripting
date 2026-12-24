# Post-Prometheus

Post-Prometheus is a single-player campaign of twelve missions for Starsiege, by dun_Starscaper and others. It tells what
happens after humanity has destroyed Prometheus.

With this page you can install and start it, see what it changes in your game, and learn how a campaign of your own is
put together. Scripters find its library, `PPcampaignStdLib.cs`, as a table of functions.

This page describes version 1.22, dated 26 September 2001. The author called it a beta and later stopped the project:
about forty missions were planned. **Everything here was read in the files. It was not checked in a running game.**

## Before you start

- It is for one player. It is not a multiplayer mode.
- It replaces one file of the game, `console.cs`. Keep a copy of yours if you have one.
- It needs its own shortcut. Without it, missions 3, 10 and 12 load incorrectly.

**Words used on this page**

| Word | Meaning |
|---|---|
| campaign | a chain of single-player missions, started from the NEW GAME screen |
| mission | two files with one name: the `.mis` holds the objects, the `.cs` is the script |
| library | a script that several missions load; here `PPcampaignStdLib.cs` |
| `exec` | the command that loads another script |
| stock | as it came with the game |
| data file | a script that defines vehicles or weapons, such as `datWeapon.cs` |
| search path | the list of folders in which the game looks for a file |
| global | a variable that starts with `$`. Every script can see it |
| vehicle ID | the number the game gives a vehicle |
| callback | a function that the game calls when something happens |
| script class | a word set on an object in the `.mis`. It decides which callback answers for it |
| strings file | a script that gives names to texts |
| AI | a vehicle driven by the computer |

### Contents

**On this page**

- [What it does](#what-it-does)
- [The files](#the-files)
- [Installing and running](#installing-and-running)
- [What it changes in your game](#what-it-changes-in-your-game)
- [Making a campaign of your own](#making-a-campaign-of-your-own)
- [Using the library in a mission](#using-the-library-in-a-mission)
- [What the library offers](#what-the-library-offers)
- [How it hooks into the game](#how-it-hooks-into-the-game)
- [Techniques worth knowing](#techniques-worth-knowing)
- [Known problems](#known-problems)
- [Credits and sources](#credits-and-sources)
- [How we know](#how-we-know)

You can skip **Evidence and details** on a first read.

## What it does

You fight for the Human Alliance, first on Titan and then on Earth.

| No. | File | Title | What you are sent to do |
|---|---|---|---|
| 1 | `aa1` | Stitch in Time | help the defenders, then hold a new line |
| 2 | `aa2` | Defused | destroy the Cybrid artillery and come back |
| 3 | `aa3` | The Wave | hold the line and keep the general alive |
| 4 | `aa4` | Last Stand | hold out |
| 5 | `aa5` | Unfair Game | destroy a base and return to the dropship |
| 6 | `aa6` | Unacceptable Heresy | destroy a moving Nexus before it gets away |
| 7 | `ab1` | Unwelcome Guests | take a base without destroying its command center |
| 8 | `ab2` | Jam Sandwich | find a lost patrol among radar jammers |
| 9 | `ab3` | King Kong | rescue Striker One |
| 10 | `ab4` | Dropout | bring a convoy through falling drop pods |
| 11 | `ab5` | Roles Reversed | patrol, then defend the headquarters |
| 12 | `ab6` | Convergence | the last battle, with three places to start |

### Rules of most missions

- **Stay near the mission.** Too far out, you get a warning. Farther still, the mission ends. Missions 4 and 6 have no
  such limit.
- **Do not destroy your own side.** In missions 2, 10, 11 and 12, your squad and the Alliance are then ordered to
  attack you.
- **Rewards.** Most missions give you vehicles, weapons, parts or pilots when you win. Some give more for secondary
  objectives.
- **Salvage.** In missions 6, 11 and 12, vehicles that your squad destroys give you their parts and weapons.
- **A choice in mission 12.** The place where you start decides which secondary objectives you get.

<details>
<summary>Evidence and details</summary>

- Titles are those of `readme.txt`. The tasks are the objectives in each mission's `.cs` [C].
- **Mission limits.** The warning comes at `$WarnDistance`: from 2,000 m in `aa3.cs` to 8,500 m in `ab5.cs`. The end
  comes at 3,000 to 9,000 m. In mission 7 the checks start only when the base has raised the alarm [C].
- **Friendly fire.** The function is `retaliateAgainstPlayer()`. In mission 10 it also answers for turrets of your
  team, in missions 11 and 12 for buildings [C].
- **Rewards** are in `doInventory()` of each mission. Those of `ab4.cs` and `ab6.cs` are empty, and `aa1.cs` to
  `aa3.cs` have none [C].
- **No vehicle bay between the first missions.** `aa1.cs` to `aa3.cs` set `scrambleNextMission = true;`, which sends
  you from the debriefing straight on to the next mission. You are repaired and reloaded, but squad mates you lost
  stay lost [S; `STARSIEGE_SCRIPTING.md`].
- **The end of the project.** dun_Starscaper's web site, dunSiege, calls it "My sadly doomed attempt at making a sequel
  campaign" and says that it is discontinued. It lists 41 missions, most of them "Not Started" [C].

</details>

## The files

The campaign's files are not included with this page.

| Download | What it is |
|---|---|
| `PPcampaignAB122.zip` | the whole campaign, version 1.22 |
| `PP-Patch.zip` | brings an older version to 1.22 |

The full zip puts these files into your game folder:

| File | What it is | Where it goes |
|---|---|---|
| `console.cs` | the game's start script, with the switch for this campaign | the game folder |
| `campaign.cs` | the campaign's definition | `campaign\post-prometheus\` |
| `aa1` to `aa6`, `ab1` to `ab6` | the missions, `.mis` and `.cs` | the same folder |
| `PPcampaignStdLib.cs` | the library | the same folder |
| `PPcampaign.strings.cs` | the texts: briefings and radio messages | the same folder |
| `TrigonometryStdLib.cs` | Com. Sentinal's library for angles, version 2.1 | the same folder |
| `repath.cs` | adds the campaign's folder to the search path | the same folder |
| `datPilot_pp.cs`, `pp_planet_init.cs` | the pilots, and what is in stock on each planet | the same folder |
| other `dat*.cs` | the changed vehicles and weapons | the same folder |
| `cin_*` | the cinematics | the same folder |

It also holds the terrain, the pictures and the sounds. The patch has only the files that changed.

<details>
<summary>Evidence and details</summary>

- **Versions,** from `readme.txt` [C]: 1.1 made the shortcut option necessary. 1.2 made missions 1 and 2 easier, and the
  player is no longer immortal. 1.21 has a possible fix for mission 3. 1.22 reworked mission 10 and salvage. The date of
  1.0 is not known.
- Some files inside the 1.22 zips are dated 11 December 2001, later than the version.
- The full zip also holds second copies of `aa1.mis` to `aa6.mis` that land in the game folder itself. They are the
  same files, byte for byte. The readme says that only itself and `console.cs` belong there.
- Missions 1 to 4 share one terrain file, `AA1.ted.vol`. Missions 7 and 11 share `ab1.ted.vol`.

The sha256 checksums of the files this page describes:

```
0bcc0e394b20af8b0e33f15757ca9206d31862ca4833508bee2661d45a34bf29  PPcampaignStdLib.cs
4b7ce6cd4f61a3d4f77dc0891399521ff290880a313d8adfd259f83f5e53d122  campaign.cs
8f5f84f19f0fc0d4ec9e333fd5053243f4ce9de1a645fb390f6530666f4bbe20  PPcampaign.strings.cs
49bca01acb7110fa407f938f460c19a2a907f0dfb6dd9e007871ce1489ce1a23  console.cs
1044aaba1d1e54cec1bc151e0be56e9c4d49b5f1645114065642c55fd479c087  repath.cs
```

</details>

## Installing and running

1. Look in your game folder. If a `console.cs` is there, copy it to a safe place.
2. Unzip `PPcampaignAB122.zip` into the game folder, with its folders kept. You now have `campaign\post-prometheus\`.
3. Copy your Starsiege shortcut. Open the properties of the copy.
4. Add a space and `-PPcampaign` to the end of its command line:

   ```
   C:\Dynamix\Starsiege\Starsiege.exe -PPcampaign
   ```

   Your folder may have another name. The option must be the first word after the program.
5. Start the game with the new shortcut and choose NEW GAME.
6. In the list of campaigns, pick the one with the name of the folder, `post-prometheus`.

**Use the new shortcut for this campaign only.** It loads changed weapon and vehicle files. For everything else, use
your old shortcut.

**To remove it,** delete `campaign\post-prometheus\` and the shortcut. Then delete `console.cs` from the game folder, or
put your own copy back.
The zip also left `AA1.mis` to `aa6.mis` and `readme.txt` in the game folder itself. You can delete these too, and
`SPDebugLog.txt` if it is there.

### If you use another console.cs

The campaign's copy is the file of version 1.004 with three lines added. It would undo a patch or fix that has a changed
`console.cs`, and it differs from the file of older versions. In these cases keep your file, and add the three lines to
it, near the top, below those about `-me`:

```
if($cargv1== "-PPcampaign")
	exec("campaign\\Post-Prometheus\\repath.cs");
else exec(repath);
```

### The log

Missions 9 to 12 write to `SPDebugLog.txt`: the date, the time and short notes for finding errors. In mission 11 the
notes include the names of pilots, and yours can be among them. No script empties this file. You may delete it.

<details>
<summary>Evidence and details</summary>

- Steps 2 to 4 are the readme's [C]. The option is compared with `$cargv1`, the first word after the program [C].
- In an unpatched game `console.cs` is inside `scripts.vol`: take it out, and put it in the game folder to change it.
- NEW GAME lists a campaign by the name of its folder, and START stays grey until BRIEFING has been opened [R, retail
  1.000].
- A loose `console.cs` in the game folder is used in place of the one in `scripts.vol` [R].
- Which game version the campaign needs is not known: the readme does not say.
- The log is written by `debugLog()`. In `ab5.cs`, `ambush::vehicle::onDestroyed()` gives it `getHUDName()` of both
  sides [C].

</details>

## What it changes in your game

**With your old shortcut,** the new `console.cs` does the same as the stock one of version 1.004.

**With the `-PPcampaign` shortcut,** the campaign's folder joins the search path, at its end. The game then finds the
campaign's data files there and uses them in place of the packed stock ones:

| File | Compared with stock |
|---|---|
| `datVehicle.cs` | adds vehicle 46, Striker One's Gorgon |
| `datHerc_str_gorg.cs` | that vehicle: a lighter, slightly faster Knight's Gorgon |
| `datTank_tr_supr.cs` | the Suppressor tank becomes artillery with a new weapon |
| `datWeapon.cs` | adds weapon 146, the Suppressor Cannon, and a new weapon 13 |
| `datProjectile.cs` | adds the beam that the new weapon 13 fires |

**Weapon 13 is not a free number.** The stock game already has a weapon 13, and the file now defines it twice.

<details>
<summary>Evidence and details</summary>

- `repath.cs` sets `$basePath` to the stock list plus `campaign\\post-prometheus` [C].
- `console.cs` runs `repath` twice: once in the new lines, and once later as in the stock file, by its bare name. By
  then the campaign's folder is on the path, and a loose file goes before one in a volume. So the second run should
  find the campaign's `repath.cs` again. This is read, not run [C, S].
- `datWeapon.cs` calls the new weapon 13 "Gatling MK I Anti-Drop Pod Laser" and notes "Same ID as sentry" [C]. The
  stock weapon 13, "Turret Internal Sentry", stands higher up in the same file [S]. The new one is written second.
  Which of the two the game uses was not checked.
- The Suppressor: `vehicleArtillery(true);`, `defaultWeapons(146);`, and a turret that turns at 10 where stock has
  75 [C, S].

</details>

## Making a campaign of your own

A campaign is one folder below `campaign\`. The scripts in it name each other.

1. **Make the folder,** for example `campaign\MyCampaign\`. NEW GAME will list this name.
2. **Write `campaign.cs`** in it. Its `Campaign` block names the first mission in `curMission`.
3. **Make each mission** as a `.mis` and a `.cs` with one name, in the same folder.
4. **Chain them.** Each mission's `MissionBriefInfo` block names the next one in `nextMission`. In the last mission
   that text is empty.
5. **Put shared functions in a library** and shared texts in a strings file. Each mission loads them with `exec`.
6. **Say what the player owns** in a planet inventory file, and who can be hired in a pilot file. The stock ones will do
   for a start.

From dun_Starscaper's `campaign.cs`, shortened:

```
Campaign campaignInfo
{ 
   name = "Post-Prometheus (Alliance)";
   ...
   curMission = "aa1";
   ...
};

exec("campaign\\Post-Prometheus\\DatPilot_pp.cs");

function campaignInitInventories()
{
exec("campaign\\Post-Prometheus\\pp_planet_init.cs");
}
```

And the link to the next mission, in `aa1.cs`:

```
   nextMission          = "aa2";
```

**You do not need `console.cs`, `repath.cs` or a shortcut option** if you leave the game's vehicles and weapons as they
are. This campaign needs them only for its own data files.

### Let the tool write the frame

`tools/cs_gen.py` writes the scripts that are the same in every campaign. It makes no maps and no battles. In
[`CS_GEN.md`](../CS_GEN.md), **section 25** makes a whole campaign with its missions chained. Its parts can also be made alone:
`campaign.cs` (section 21), the news (22), the War Timeline (23) and one mission's briefing and objectives (24).

<details>
<summary>Evidence and details</summary>

- The stock training folder also keeps a library of its own beside its lessons and loads it by its bare name:
  `exec("training_fns.cs");` [S].
- **Saved games.** `campaign.cs` runs when a new game starts, and not when a saved one is loaded [R, 1.003]. So a
  change in it should show only in a new campaign.
- **Texts.** A field takes plain text (`title = "Stitch in Time";`) or a name from a strings file
  (`longDescRichText = *IDSTR_AA1_BRF;`). The campaign uses both [C]. Each name in a strings file has a number that no
  other text may have.
- **News and encyclopedia** come as ready `.ddb` files, `ScanX.ddb` and `Encyclopedia.ddb`, without the scripts that
  made them. The strings file names three senders of its own for the news, with the note "dont work yet" [C].
- **Cinematics.** `campaign.cs` plays `cin_AA1.rec` at the start. `aa6.cs` and `ab5.cs` name one to play after them,
  in `endCinematicRec` [C]. [`CINEMATICS.md`](../CINEMATICS.md) explains how to make one.

</details>

## Using the library in a mission

**The library expects one thing from every mission: `$Player`, the vehicle ID of the player.** It does not set it
itself. Do these steps in this order, as the campaign's missions do:

1. Set `$missionName` and `$WarnDistance`.
2. Load the library, before your own functions.
3. Write your briefing and objectives.
4. Set `$Player` when the player's vehicle appears.
5. In `onMissionStart()`, get your nav points. Set `$HQ` there too if you want battle reports.
6. Start the distance checks a few seconds later.

These lines are from `aa5.cs`, with the rest left out:

```
$missionName = "aa5";
$WarnDistance=3500;

exec("PPcampaignStdLib.cs");

function player::onAdd(%who)
{
	$THEPLAYER=%who;
}

function vehicle::onAdd(%what)
{
	if(playerManager::vehicleIdToPlayerNum(%what)==$THEPLAYER) {$Player=%what;}
}

function initDistanceChecks()
{
	checkBoundary("leave", $Player, $NavAlpha, $Warndistance, "warn");
	checkBoundary("leave", $Player, $NavAlpha, 4000, "leave");
}
```

`onMissionStart()` sets `$navAlpha` and starts the checks with `schedule("initDistanceChecks();",5);`. Capitals do not
matter: `$navAlpha` and `$NavAlpha` are the same global.

**Why the order matters:** what is loaded last wins. A function of your own with the name of a library function must
stand below the `exec`. And the library sets `$HQ` to 0 when it is loaded.

### What the map must hold

- **For the distance checks:** a nav point. In `aa5.mis` it is `MissionGroup\Nav\navAlpha`.
- **For `retaliateAgainstPlayer()`:** a group `MissionGroup/Alliance` with the player's allies.
- **For the thumpers:** a trigger with the script class `Thumper` round each machine.
- **For `dropAPod()`:** the vehicle to be dropped, placed far from the fighting.

### Settings

| Global | Who sets it | Meaning |
|---|---|---|
| `$Player` | the mission | vehicle ID of the player |
| `$WarnDistance` | the mission | meters from the center at which the warning comes |
| `$NavAlpha` | the mission | the center from which `warn()` measures again |
| `$HQ` | the mission; the library sets 0 | the object that sends battle reports; they stop when it is destroyed |

The library loads `PPcampaign.strings.cs` and `trigonometryStdLib.cs`. A mission that uses it needs those two files too.

## What the library offers

The numbers are the missions that use a function. Missions 9, 10 and 12 replace some with versions of their own.

### Checks, reports and orders

`dir` is `"enter"` or `"leave"`. `kind` is `kill`, `destroy`, `dropPod` or `misc`.

| Function | What it does | Used in |
|---|---|---|
| `checkBoundary(dir, a, b, m, "name")` | calls `name()` once when `a` comes within `m` meters of `b`, or leaves | 1-3, 5, 7-12 |
| `warn()` | shows the warning, and checks again after 60 seconds | 1-3, 5, 7-12 |
| `leave()` | shows a message and ends the mission | 1-3, 5, 7-12 |
| `tacticalUpdate(kind, x, y)` | tells the player of a falling drop pod; writes kills to the console only | 9-12 |
| `dropAPod(x, y, vehicle)` | drops an empty pod, and 7.5 seconds later puts the vehicle there | 10, 11 |
| `retaliateAgainstPlayer()` | orders the squad and the Alliance to attack the player | 2, 10-12 |
| `copyObject(object)` | makes a copy of an object, through a file on the disk | 10 |
| `debugLog(text)` | writes a line to the console and to `SPDebugLog.txt` | 9-12 |

### Names, texts and helpers

| Function | What it does | Used in |
|---|---|---|
| `static(text)` | replaces about seven letters in ten with `*`, for a jammed message | 8 |
| `isHerc(vehicle)` | true for a Herc on its list of names | 3, by the thumpers |
| `warpFrom(vehicle, x, y, z)` | throws a vehicle back from a point | 3, by the thumpers |
| `OVBearing(dx, dy)` | gives a direction in words, such as `northeast` | 9-11, by the reports |
| `strAlignR(n, text)` | gives the last `n` characters of a text | 8, by `static()` |
| `getWeaponName(id)` | gives a weapon's name | none |
| `getComponentName(id)` | gives a part's name | none |
| `kamikaze(vehicle)` | blows a vehicle up with its reactor and ammunition | none |

**Do not call `kamikaze()` as it is:** see [Known problems](#problems-in-the-library).

<details>
<summary>Evidence and details</summary>

- **`checkBoundary()`** looks every 5 seconds until it has made its call. If that never happens, it goes on asking.
- **Formations.** The library also makes two, `metagen` and `protect`. The second is a ring round one vehicle.
- **Own versions** [C]. `ab3.cs` and `ab6.cs` have a `tacticalUpdate()` that also shows kills to the player. `ab4.cs`
  has its own `retaliateAgainstPlayer()`, and `ab6.cs` its own `checkBoundary()`.
- **A thumper** is a machine that destroys Hercs near it. A trigger with the script class `Thumper` round it warns the
  player on entering, moves other friendly Hercs away, and destroys any Herc still inside. The library's head says:
  "Thumper functions assume Yellow Team is friendly" [C]. In `aa3.mis` two such triggers stand round `Thumper1` and
  `Thumper2`.
- **`dropAPod()`:** the vehicle waits elsewhere in the `.mis` until then.

</details>

## How it hooks into the game

- **`checkBoundary()` replaces a stock function of that name.** The stock one calls back every 5 seconds for as long as
  the condition holds. This one calls once and stops.
- **The change does not last.** The game loads the stock library again with each mission, so a mission that does not
  load this library has the stock function.
- **The library fills in two callbacks,** `Thumper::trigger::onEnter()` and `Thumper::trigger::onContact()`. They answer
  only for triggers with that script class.
- **Your mission writes all other callbacks itself.** The library has no `player::onAdd()`, no `vehicle::onAdd()` and no
  `onMissionStart()`.

<details>
<summary>Evidence and details</summary>

Stock `checkBoundary()` is in `missionStdLib.cs`, which `stdlib.cs` loads with each mission [S]. `ab6.cs` replaces the
function once more: there the last value is a whole command, `"leave();"` [C].

</details>

## Techniques worth knowing

This section is for people who write scripts.

### A check that stops by itself

A function that schedules itself again needs a way to end. The library notes in `%run` whether the call was made, and
goes on only if it was not:

```
if (!%run) schedule("checkBoundary("@%dir@","@%obj1@","@%obj2@","@%distance@","@%callback@");",5);
```

**Loops can live on into the next mission.** `ab4.cs` and `ab5.cs` therefore begin `onMissionStart()` with a command
that cancels everything scheduled:

```
flushConsoleScheduler();	//To prevent self-scheduling functions from ghosting over
```

### An order menu for wingmen who are not your squad

In mission 2, two wingmen belong to the map, so the game's squad orders do not reach them. `aa2.cs` puts entries of its
own in the player's order menu:

```
addGeneralOrder( "Attack my target", "attackTarget();" );
addGeneralOrder( "Join on me", "defendPlayer();" );
```

- The first text is what the player sees. The second is the command that runs.
- `attackTarget()` orders the group: `order($squad, attack, $playerTarget);`.
- `$playerTarget` is set in the callback `vehicle::onTargeted()` when the player targets something. It goes back to 0
  when that vehicle is destroyed.
- At the end, `removeGeneralOrder( "Attack my target" );` takes the entry away.

### Jammers that can be destroyed

In mission 8 four vehicles jam radar and radio within 1,500 meters. Once a second `ab2.cs` goes through a list
of vehicles and hides those that are jammed:

```
function hideVehicle(%who)
{
	if ((isJammed(%who))||(isJammed($Player)))	//If player is jammed, all vehicles are invisible
		setVehicleRadarVisible(%who,false);
	else setVehicleRadarVisible(%who,true);
	setVehicleRadarVisible($Player, true);	//Player won't tell, but 'brids will attack! >)
}
```

`isJammed()` measures the distance to each jammer and skips those that are destroyed. The last line keeps the player
visible, so that the enemies still attack. Messages from a jammed vehicle go through `static()`.

### Patrols that take a random way

Also in `ab2.cs`. The map has crossing points, numbered 1 to 6. Each way between two of them is a group of markers with
a name such as `Paths/1to3`, and its last marker is named `end`.

When a patrol arrives at an `end`, the script picks one of the ways that start there:

```
function goFromPoint1(%who)
{
	%temp=randomInt(1,3);
	if (%temp==1)
		order(%who, guard, "MissionGroup/Paths/1to3");
	...
```

The callback `hunters::vehicle::onArrived()` decides which of these functions to call. No timer is needed.

### Boarding a drop ship

In mission 12 Cybrids board ships that land (`ab6.cs`):

1. A ship reaches its marker `touchdown`.
2. Each passenger is ordered to `guard` the ship, and a distance check of 75 meters starts for it.
3. When it is near, the script notes it on the ship and moves it far off the map.
4. If the ship is destroyed, the script destroys everyone noted on it.

The note is a dot-operator variable, a value kept on the ship itself: `%dropship.passenger[%i]= %passenger;`. **Mend
the search for a free place before you copy this:** see [Known problems](#problems-in-the-missions).

<details>
<summary>Evidence and details</summary>

- All of this is the campaign's own code [C].
- The jammers are tanks in `ab2.mis`, in the group `MissionGroup/Jammers`. While the player is jammed, the script also
  takes away the squad orders and silences the squad mates.

</details>

## Known problems

### Stated by the author

- **Other mods can crash missions 3, 10 and 12.** If that happens, rename or move their copies of `datWeapon.cs`,
  `datProjectile.cs` and `datVehicle.cs`.
- **Few sounds and no briefing videos.** The readme says that this will probably stay so.
- **Large battles are slow.** The readme advises lower graphics quality, with F11 in the game. Missions 1 to 4 and 10
  to 12 are the heaviest.

### When you start it

These were read in the code.

- **Another `repath.cs` can switch the campaign's data off.** Some map packs put one into the game folder. The game
  looks there, and in `scripts\`, first. Move it away while you play this campaign.
- **The option does nothing without the changed `console.cs`.** A later patch may replace that file.

### Problems in the missions

- **Mission 4 gives no salvage.** Its test compares a group with a vehicle, so it is never true.
- **Mission 12: most drop ships stay on the ground.** Only the one that takes the Mobile Nexus is told to leave. Every
  passenger is noted in place 0, so only the last one is destroyed with the ship.
- **Mission 12 warns only once** when you leave the area. The end of the mission still comes.

### Problems in the library

- **`kamikaze()` explodes with the reactor only.** The commands with which it
  looks for weapons and ammunition do not exist in the game.
- **`warn()` always measures from `$NavAlpha` the second time,** whatever your first check used. Name your center so,
  or write your own `warn()`.
- **`warpFrom()` puts a vehicle in the wrong place:** it calculates the new `y` from the height.
- **`static()` loses the last letter** of a text.

<details>
<summary>Evidence and details</summary>

All read in the code [C], unless another tag is given.

- **`repath.cs`.** The campaign's folder is the last on its path, and the later `exec(repath);` in `console.cs` takes
  the first loose file it finds. The author's advice about other mods' data files fits this order.
- **Mission 4.** `getGroup(%destroyer)==$Player`; missions 6, 11 and 12 compare with `getObjectID("PlayerSquad")`.
- **Mission 12, boarding.** In `loadDropship()` the loop `while((%dropship.passenger[%i]!=0)&&(%i>15))` never runs, since
  `%i` starts at 0. The second test should be `(%i<15)`. The ship would leave when `%i` is 15; now only the Mobile Nexus
  sets it off.
- **Mission 12, warning.** The library's `warn()` hands over `"warn"`, but the `checkBoundary()` of `ab6.cs` needs a
  whole command, `"warn();"`.
- **`warn()`.** Missions 1 to 3, 10 and 11 measure from another point than Nav Alpha at first.
- **`kamikaze()`** calls `getComponentNum()` and `getWeaponNum()`. The game's commands are `getComponentCount()` and
  `getWeaponCount()` [S, `missionStdLib.cs`]. `getWeaponAmmo(%weapon)` then reads `%componentID`, which it never gets.
- **`warpFrom()`** has `%z2+%z2-%z` where `%y2+%y2-%y` belongs.
- **`static()`** counts from 0 to one less than the length of the text. It is slow with long texts: for each letter it
  works through the text from the start again.

</details>

## Credits and sources

The readme gives these credits:

| Part | By |
|---|---|
| Storyline | dun_Starscaper, "loosely based on Tribes timeline" |
| Mission design | dun_Starscaper |
| Mission code | Dull, dun_Starscaper, johnrich, Pincusion, Sentinal [M.I.B.], ShatteredStar |
| Graphics | Broken Fate, dun_Starscaper |
| Testing | (=*=) BreeZe~, Orogogus |

Special thanks go to the Starsiege Editing and Scripting Community, "from whom I either begged, borrowed, or stole
numerous code fragments." The handles are spelled as in the readme.

<details>
<summary>Files read for this page</summary>

- `PPcampaignAB122.zip`: the library, `campaign.cs`, `console.cs`, `repath.cs`, the twelve mission scripts, the three
  cinematic scripts and `readme.txt`. The data files were compared with those of stock 1.004. The object lists of
  `aa3.mis`, `ab2.mis`, `ab4.mis` and `ab6.mis` were read too.
- `PP-Patch.zip`: `patch_readme122.txt`. Its scripts are the same as in the full zip.
- The library has no author line. Its head says that most functions were made for this campaign, "though a couple are
  imported". `OVBearing()` is also in the Overrun library, `OVStdLib.cs`. `strAlignR()` is credited to Dull in the readme
  of QBan: see [QBAN.md](QBAN.md).
- `TrigonometryStdLib.cs` is by Com. Sentinal [M.I.B.]: see [TRIGONOMETRY.md](TRIGONOMETRY.md).
- dun_Starscaper's web site, dunSiege: the pages on this campaign.
- Stock `console.cs`, `repath.cs`, `stdlib.cs`, `missionStdLib.cs` and the data files of 1.004.

</details>

## How we know

This page was read in the campaign's files; it was not checked in a running game. The tags in the folded parts mean:

| Tag | Known from |
|---|---|
| [C] | a community script or readme; here mostly the campaign's own |
| [S] | a script that came with the game |
| [R] | a run of the game, with its version where it is known |

Facts with an [R] tag are taken from [`STARSIEGE_SCRIPTING.md`](../STARSIEGE_SCRIPTING.md) and [`CS_GEN.md`](../CS_GEN.md).
