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
| understand someone else's script | [Reading scripts](docs/READING_SCRIPTS.md) |
| use or learn from a community mod | [Community mods](docs/mods/README.md) |
| check a script for mistakes | [The checker](tools/README.md) |
| have a script written from a few settings | [The script generator](docs/CS_GEN.md) |
| script for Starsiege Improved (SlopSiege) | [What is different there](skills/starsiege-improved-scripting/SKILL.md) |
| look something up | [Full reference](docs/STARSIEGE_SCRIPTING.md), [command table](docs/cs_command_reference.csv) |

## Tools

All need Python 3 and nothing else. Run them from this folder:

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
| `dat_lint.py` | checks a `dat*.cs` data file |
| `cs_gen.py` | writes server configs, map scripts and campaign files. [Its manual](docs/CS_GEN.md) lists every kind |
| `cs_read.py` | shows how the game loads a map, and which copy of each function counts |
| `mis_tree.py` | lists the objects in a `.mis` |
| `log_errors.py` | picks the errors out of a `console.log` |
| `from_reconstruction/` | takes apart, builds and checks missions and vehicle files. [Its readme](tools/from_reconstruction/README.md) |

Two downloads hold only the checker:

- **`cs_lint-<version>.zip`**: the checker, its manual and its tests.
- **`starsiege-cs-lint-<version>.vsix`**: an extension for VS Code and VSCodium. It checks a script each time you save.
  Install it with Extensions > `...` > Install from VSIX. It needs Python too.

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
| [S] | the scripts that came with the game |
| [C] | community scripts and documents, credited by handle |
| [R, 1.004] | a run of that version of the game |
| [E] | reading the game's program. This is the weakest: doubt it first |

Scripts by Dynamix and the community are quoted and credited, not included.
