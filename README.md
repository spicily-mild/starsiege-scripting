# Starsiege scripting

How to script and mod **Starsiege** (Dynamix, 1999): guides, checking tools, example scripts, and notes on the
community's mods.

Free to use and share; not to be sold. Compiled by mkhcybrids.

## Start here

| I want to... | Go to |
|---|---|
| write my first script | [Getting started](docs/GETTING_STARTED.md) |
| learn more, in a good order | [Learning path](docs/LEARNING_PATH.md) |
| have the rules on one page | [Basics card](docs/BASICS.md) |
| find out why my script does nothing | [Fixing scripts](docs/FIXING_SCRIPTS.md) |
| run a server | [Servers and the mission lifecycle](docs/SERVERS_AND_LIFECYCLE.md) |
| add AI opponents | [AI pilots](docs/AI_PILOTS.md) |
| change a vehicle or a weapon (`dat*.cs`) | [Vehicle and weapon data](skills/starsiege-data-scripts/SKILL.md) |
| understand someone else's script | [Reading scripts](docs/READING_SCRIPTS.md) |
| use or learn from a community mod | [Community mods](docs/mods/README.md) |
| check a script for mistakes | [The checker](docs/CS_LINT.md) |
| have a script written from a few settings | [The script generator](docs/CS_GEN.md) |
| make a cinematic | [Making a cinematic](docs/CINEMATICS.md) |
| put a new game on my server, without writing a script | [Libraries](libraries/README.md) |
| do any of this in the browser, with nothing to install | [Browser tools](pages/README.md) |
| script for Starsiege Improved (SlopSiege) | [What is different there](skills/starsiege-improved-scripting/SKILL.md) |
| look something up | [Full reference](docs/STARSIEGE_SCRIPTING.md), [command table](docs/cs_command_reference.csv) |

## Tools

All need Python 3 and nothing else. Run them from this folder (on Windows type `python` in place of `python3`):

```
python3 tools/cs_lint.py mymap.cs                          check a script
python3 tools/cs_lint.py mymap.cs --mis mymap.mis          check it against its mission file
python3 tools/cs_lint.py mymap.cs --exe improved           check a script for Starsiege Improved
python3 tools/dat_lint.py datHerc_mine.cs                  check a vehicle or weapon data file
python3 tools/cs_gen.py build myspec.json DM_My_Map.cs     write a script from a settings file
```

A finding names the line and says why the game would not do what the script says. The game itself mostly says nothing.

| Tool | What it does |
|---|---|
| `cs_lint.py` | checks a `.cs` script. On Windows, drag files onto `cs_lint.bat` |
| `dat_lint.py` | checks a `dat*.cs` data file. [How to use it](skills/starsiege-data-scripts/SKILL.md) |
| `cs_gen.py` | writes server configs, map scripts and campaign files. [Its manual](docs/CS_GEN.md) lists every kind |
| `cs_read.py` | shows how the game loads a map, and which copy of each function counts |
| `mis_tree.py` | lists the objects in a `.mis` |
| `log_errors.py` | picks the errors out of a `console.log` |
| `from_reconstruction/` | makes the map file of a project file; takes apart, builds and checks missions and vehicle files. [Its readme](tools/from_reconstruction/README.md) |

What each file in `tools/` is, with its manual: [the tools folder's index](tools/README.md).

Two downloads hold only the checker:

- **`cs_lint-<version>.zip`**: the checker, its manual and its tests.
- **`starsiege-cs-lint-<version>.vsix`**: an extension for VS Code and VSCodium. It checks a script each time you save.
  Install it with Extensions > `...` > Install from VSIX. It needs Python too.

## Libraries

[Twenty-one ready-made games and parts](libraries/README.md) for people who host: bounty hunts, waves of Cybrids, computer vehicles that come back
by dropship, and more. Copy a few files, start the game, pick the map. Players download nothing.
**None of them has been played in the game yet.** Try one on a server of your own first.
Took them before 24 December 2026? [What changed, and which files to copy again](libraries/README.md#6-changed-on-24-december-2026-what-to-copy-again).

## Browser tools

[Eleven tools](pages/README.md), each one file that opens with a double click: find a command, check a script, add computer opponents
to a map, change a server file, and more. Your files stay on your computer. Nobody has tried in the game yet what they make.

## Other folders

- **`examples/`**: scripts that were run in the game, each with what the run showed.
- **`skills/`**: the same knowledge packed for an AI assistant (Claude). There are four: scripting, AI pilots,
  vehicle and weapon data, and Starsiege Improved. You do not need them to use the guides.

## Starsiege Improved (SlopSiege)

A newer build of the game, made from 1.004, which will probably be released as SlopSiege. It adds commands, settings and a
new AI. All guides in `docs/` are about the original game; what is different on Improved stands in
[one place](skills/starsiege-improved-scripting/SKILL.md), and it says of each thing whether it was played, only run in
tests, or only built. For Claude, `skills/starsiege-improved-package.zip` holds all four skills in one download.

## What the tags mean

Many statements end in a tag that says how we know:

| Tag | Known from |
|---|---|
| none | experienced scripters |
| [S] | the scripts and documents that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

Scripts by Dynamix and the community are quoted and credited, not included. Three exceptions: the browser tools "Check a script" and "Add a
ready part to my script" carry four of the game's own scripts; "Add computer opponents to a map" carries the places and the ground of the game's 24
multiplayer maps, so that you can pick one from a list; and where a library or an example replaces a function of the game, it starts from Dynamix's own lines and
says from which file.
