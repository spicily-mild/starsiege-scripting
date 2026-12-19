# Starsiege scripting: skills, checkers and notes

Free to use and share; not to be sold. Compiled by mkhcybrids.

For Starsiege (Dynamix, 1999): how its `.cs` console scripts and `dat*.cs` data scripts work, as the game itself
shows it, with the stock scripts Dynamix shipped and the community's scripts and documents as the sources.

## What is here

| folder | what |
|---|---|
| `skills/` | three skills for an AI assistant (Claude): `starsiege-cs-scripting` (writing and checking map, mission, server and client scripts), `starsiege-ai-pilots` (what AI pilots do with the fields and orders a script gives them) and `starsiege-data-scripts` (vehicles, weapons and the other `dat*.cs` records). Each folder works on its own; the `.skill` files are the same, packed |
| `tools/` | the checkers, Python 3 with the standard library only: `cs_lint.py` (a `.cs` script; its manual is `tools/README.md`, and Windows users drag files onto `cs_lint.bat`), `dat_lint.py` (a `dat*.cs` file), `cs_read.py` (how the game loads a map), `mis_tree.py` (the object tree of a `.mis`), `log_errors.py` (the errors in a `console.log`), with the tables they read; `tools/from_reconstruction/` holds the reconstruction project's `.mis` and `.veh`/`.fvh` tools (dump, build and check missions and vehicle files; its own README) |
| `tools/cs_gen.py` | a script generator: writes a dedicated server config or a multiplayer map script (deathmatch, team deathmatch, capture the flag) from a small JSON spec, in the forms of the stock scripts, and refuses a spec that would make a broken script. Its manual is `docs/CS_GEN.md`; its test vectors and the facts it builds from are in `tools/cs_gen_vectors/` |
| `cs_lint-<version>.zip` | the `.cs` checker by itself, with its manual and its tests: for someone who wants only that |
| `starsiege-cs-lint-<version>.vsix` | the same checker as an extension for VS Code and VSCodium (Extensions, `...`, Install from VSIX): it checks a script when it is saved, underlines each finding and colours the script language. Python is still needed |
| `docs/` | the reference (`STARSIEGE_SCRIPTING.md`), the basics card (`BASICS.md`), the generator's manual (`CS_GEN.md`), what to read first (`LEARNING_PATH.md`), fixing a script that does nothing (`FIXING_SCRIPTS.md`), servers and the mission lifecycle (`SERVERS_AND_LIFECYCLE.md`), how to read a script as the game loads it (`READING_SCRIPTS.md`), AI pilots (`AI_PILOTS.md`, and its cases `AI_PILOTS_CASES.md`), the command table (`cs_command_reference.csv`) |
| `examples/` | scripts that were run in the game, each with what the run showed |

## Using the checkers

    python3 tools/cs_lint.py mymap.cs
    python3 tools/cs_lint.py mymap.cs --mis mymap.mis
    python3 tools/dat_lint.py datHerc_mine.cs
    python3 tools/cs_gen.py build myspec.json DM_My_Map.cs

They find their tables beside them. A finding names the line and why the game would not do what the script says;
the game itself mostly says nothing.

## The evidence

Every statement carries the kind of evidence it rests on: no mark for a rule of the game as an experienced scripter
teaches it, [S] the stock scripts, [C] community scripts and documents (credited by handle), [R] seen in a game run
(with the exe version: 1.004, 1.003r, 1.000), [E] read in the exe (the weakest: it explains, never overrules).
Stock and community scripts are cited, not included.
