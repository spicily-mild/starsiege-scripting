# Learning Starsiege scripting: what to read, in order

Start with a small script of your own, then read what others wrote, in the order given here. The community taught this
language. This page does not replace its texts: it points to them, credits them and adds the tools.

**Words used on this page**

| Word | Meaning |
|---|---|
| script | a text file ending in `.cs` that tells the game what to do |
| stock | made by Dynamix and delivered with the game |
| function | a named group of commands, such as `iceSounds()` |
| callback | a function that the game calls for you when something happens, such as `onMissionStart()` |
| map, mission | a `.mis` file with the objects, and a `.cs` file with the script |
| library | a script full of ready-made functions that other scripts load and use |
| variable | a name that holds a value. `%local` works inside one function, `$global` in every script |
| player ID, vehicle ID | two different numbers: one stands for the player, the other for a vehicle |
| dot-operator variable | a variable attached to a player ID or a vehicle ID, such as `%vehicleId.variable` |
| console | the game's command line, where you type commands and read messages |
| data script | a `.cs` file that describes a vehicle or a weapon |
| AI | a vehicle driven by the computer |

**On this page**

- [Start here](#start-here)
- [The ten steps](#the-ten-steps)
- [Steps 1 and 2: the community's tutorials](#steps-1-and-2-the-communitys-tutorials)
- [Steps 3 to 6: the game's own scripts](#steps-3-to-6-the-games-own-scripts)
- [Steps 7 to 9: larger community scripts](#steps-7-to-9-larger-community-scripts)
- [Step 10: data scripts](#step-10-data-scripts)
- [Pages to keep open while you write](#pages-to-keep-open-while-you-write)
- [Scripts that look different](#scripts-that-look-different)
- [How we know](#how-we-know)

## Start here

1. Work through [`GETTING_STARTED.md`](GETTING_STARTED.md). It builds a first map script step by step, then explains the basics.
2. Read the basics card, [`BASICS.md`](BASICS.md), before you write a line of your own.
3. Follow the ten steps below, in order.
4. To read a finished game mode with its notes, pick one of the community mods: the folder `docs/mods/` of the
   release, with its list in [`docs/mods/README.md`](mods/README.md). Ready-made games for a server are in the folder `libraries/`
   ([`libraries/README.md`](../libraries/README.md)).

Two more pages help along the way:

- **Before you change, review or describe a script**, read it by the fixed steps in [`READING_SCRIPTS.md`](READING_SCRIPTS.md). The tool
  `cs_read.py` does those steps for a map.
- **When something does not work**, open [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md).

## The ten steps

| Step | Read | By |
|---|---|---|
| 1 | M.I.B. Scripting Tutorial | Com. Sentinal [M.I.B.] |
| 2 | Console Basics, then Console Stuff v1.6 | Gen. Raven [M.I.B.] (ideas: Gen. Powio [MIB]) |
| 3 | a small stock map: `dm_avalanche.cs` | Chupie Doll & Youth in Asia (Dynamix) |
| 4 | the stock libraries: `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs`, `missionStdLib.cs` | Dynamix |
| 5 | a full team mission: `WAR_Martian_Standoff.cs` | Dynamix ("TSL") |
| 6 | campaign missions (`HA1.cs` onward) and cinematics (`cin_*.cs`) | Dynamix |
| 7 | OVStdLib 3.2 to 3.51 (Overrun) | Orogogus, [OF] Pincushion, SDS Dolf Kooz; 3.51 edits by dun_Starscaper |
| 8 | `arrayFunctions.cs` | :e: Drake (2010) |
| 9 | Multiple Terrain Creator (`newMission.cs`) | Sentinal, Raven, Powio |
| 10 | the guides to data scripts: "Moding Hercs", "Moding Weapons" 1-3; "How to enable vehicles" | the guides' author (unnamed in the files); AlphaBlue (site by Kowh) |

The community's texts belong to the community and are not included here. Look for them in the map packs and archives
that carry them. The M.I.B. documents come with the MIB map packs. The scripts of steps 3 to 6 came with your game.

## Steps 1 and 2: the community's tutorials

**Step 1, the M.I.B. Scripting Tutorial**, has 13 chapters. It teaches:

- functions and callbacks;
- script classes: a name in front of a callback, which ties it to the objects of that class;
- player IDs and vehicle IDs;
- the basic commands, and `if`;
- variables: `%local`, `$global` and dot-operator variables;
- `schedule`, which runs a command later;
- AI pilots, and `order`, which tells them what to do;
- writing your own functions;
- `newObject`, which makes a new object;
- doing something for every player in turn (looping over players);
- finding syntax errors (typing mistakes the game cannot read) in the console.

If you find more than one copy, take `mib_scripting_tutorial_1.doc`: it is the cleaner one.

The M.I.B. squad's own maps, read with notes, are on three pages of the community mods: [`MIB_WEAPON_MAPS.md`](mods/MIB_WEAPON_MAPS.md),
[`MIB_GAME_MAPS.md`](mods/MIB_GAME_MAPS.md) and [`MIB_CAMPAIGN.md`](mods/MIB_CAMPAIGN.md).

**Step 2, Console Basics and Console Stuff**, teaches:

- the console, with `focusServer()` and `focusClient()`;
- about 80 recipes of one line each;
- the table of vehicle types and ids (the numbers of the vehicles) that `newObject` needs.

## Steps 3 to 6: the game's own scripts

Where to find these files in the game folder:

| File | Place |
|---|---|
| multiplayer maps | the folder `multiplayer` |
| `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs` | the folder `multiplayer` |
| `missionStdLib.cs` | inside the archive file `scripts.vol`, in the folder `Scripts` |
| campaign missions and cinematics | the folders inside `campaign`; `HA1.cs` is in `Human` |

A script inside `scripts.vol` has to be unpacked before you can read it. The tools that come with this page do not
unpack it. You can start with the other three libraries, which are plain files.

<details>
<summary>Evidence and details</summary>

- These are the places in a fresh install of version 1.004 [S].
- An install changed by add-ons can differ: the three libraries may be inside `scripts.vol` instead.

</details>

**Step 3, `dm_avalanche.cs`**, is short, and shows the skeleton that every multiplayer map script has. Two parts of it:

```
exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
```

```
function onMissionStart()
{
	iceSounds();
}
```

- `exec()` loads another script. These two lines load two of the libraries of step 4.
- `onMissionStart()` is a callback: the map writes it, the game calls it.
- `iceSounds()` is a function the map did not have to write. It comes from the library `missionStdLib.cs`,
  which the game loads by itself before every map.

**Step 4, the libraries**, shows what is already done for a map:

- pads, the places on a map that repair a vehicle or refill its ammunition (`Zen::work`);
- scoring and death messages;
- flags;
- logging.

**Step 5, `WAR_Martian_Standoff.cs`**, is a full team mission. It has:

- `Pilot` blocks, which describe AI pilots;
- paths for the AI, and AI that come back by cloning (copying a vehicle);
- team messages;
- a scoreboard of its own.

**Step 6, campaign missions and cinematics** (the scenes the game plays like a film), shows:

- objectives and briefings;
- polling loops: functions that check something again and again;
- cameras.

## Steps 7 to 9: larger community scripts

**Step 7, OVStdLib**, is a complete game mode written as a library. It has:

- waves of AI;
- drop pods;
- random choice with weights, so that some results come up more often;
- lists kept in global arrays: numbered `$global` variables, such as `$array[0]`, `$array[1]`;
- logging.

It also shows how a library changed over five versions: compare 3.2 with 3.51. Its page in the community mods:
[`OVERRUN.md`](mods/OVERRUN.md).

**Step 8, `arrayFunctions.cs`**, builds arrays with `eval`, a command that runs a piece of text as script.

**Step 9, the Multiple Terrain Creator**, shows how the editor makes a mission, and how to bend it.

## Step 10: data scripts

These guides show how to change a vehicle or a weapon, and how to let players use a vehicle:

| Read | It covers |
|---|---|
| "Moding Hercs"; "Moding Weapons" 1-3 | the files `datHerc_*.cs`, `datWeapon.cs`, `datProjectile.cs`, `sim.strings.cs` |
| "How to enable vehicles" | the commands `allowVehicle` and `vehiclePilotable` |

## Pages to keep open while you write

These four pages were made from about 4,800 scripts together. They are in the folder `references/` of the skill
`starsiege-cs-scripting`. A skill is a folder of notes packed for an AI assistant; you can read its pages yourself.

| You want to know | Page |
|---|---|
| how real scripts call a command | [`corpus-usage.md`](../skills/starsiege-cs-scripting/references/corpus-usage.md) |
| which callbacks scripts define, and with what parameters | [`corpus-callbacks.md`](../skills/starsiege-cs-scripting/references/corpus-callbacks.md) |
| which library functions other scripts rely on | [`corpus-functions.md`](../skills/starsiege-cs-scripting/references/corpus-functions.md) |
| the variables: `$server::`, `$pref::` and the rest | [`corpus-variables.md`](../skills/starsiege-cs-scripting/references/corpus-variables.md) |

<details>
<summary>Evidence and details</summary>

The same `references/` folder holds copies of three pages named under "Start here":

| Page | Its copy in the skill's `references/` folder |
|---|---|
| [`BASICS.md`](BASICS.md) | basics.md |
| [`READING_SCRIPTS.md`](READING_SCRIPTS.md) | reading-scripts.md |
| [`FIXING_SCRIPTS.md`](FIXING_SCRIPTS.md) | fixing-scripts.md |

</details>

## Scripts that look different

The terrain editor's own scripts, inside `ted.vol`, are written in an older form. They are different on
purpose. Map scripts use the other form:

| Where | Form |
|---|---|
| the scripts this page teaches | `name(arguments);` |
| the terrain editor's scripts | a command word, then its arguments with spaces between them: `set X y` |

<details>
<summary>Evidence and details</summary>

- `ted.vol` holds 38 scripts in this older console form.
- More examples of the form: `alias`, `editBox "..." Ted::var`.

</details>

## How we know

This page is a reading list, so almost no line needs a tag. This page and the others use these tags:

| Tag | Known from |
|---|---|
| none | experienced scripters |
| [S] | the scripts and documents that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |
