# The tools folder

Every tool needs Python 3 and nothing else. Run them from the release's top folder, for example
`python3 tools/cs_lint.py mymap.cs` (on Windows type `python` in place of `python3`). The tools in `from_reconstruction/`
are the exception: run them from their own folder, as their readme says. The files of one tool find each other here:
keep the folder together.

## Checking scripts

Manual: [CS_LINT.md](../docs/CS_LINT.md).

| file | what |
|---|---|
| `cs_lint.py` | the checker: reads a `.cs` script the way the game does and names the line of each mistake |
| `cs_lint.bat` | Windows: drag `.cs` files or a folder onto it to check them |
| `cs_read.py` | shows how the game loads a map, and which copy of each function counts |
| `mis_tree.py` | lists the objects in a `.mis` mission file |
| `log_errors.py` | picks the error lines out of a `console.log` |
| `cs_command_reference.csv`, `stock_functions.csv`, `cs_tags.txt` | the checker's tables: the game's commands, the functions of the stock libraries, the stock text tags |
| `improved_names.csv` | what Starsiege Improved adds, for `cs_lint.py --exe improved` |
| `cs_lint_demo.cs` | a script with a dozen mistakes in it, to try the checker on |
| `test_cs_lint.py` | the checker's own tests: `python3 tools/test_cs_lint.py` must end with `OK` |

## Writing scripts from settings

Manual: [CS_GEN.md](../docs/CS_GEN.md).

| file | what |
|---|---|
| `cs_gen.py` | the script generator: writes server configs, map scripts and campaign files from a settings file |
| `test_cs_gen.py` | the generator's own tests |
| `cs_gen_vectors/` | the generator's test vectors: settings files with the scripts they must give. They were not run in the game |

## Vehicle and weapon data

Manual: [the data skill](../skills/starsiege-data-scripts/SKILL.md).

| file | what |
|---|---|
| `dat_lint.py` | checks a `dat*.cs` data file (vehicles, weapons, projectiles and their parts) |
| `dat_stock.json` | the stock data that `dat_lint.py` compares a file with |

## Mission and vehicle files

Manual: [its readme](from_reconstruction/README.md).

| folder | what |
|---|---|
| `from_reconstruction/` | tools of another project for `.mis` mission files and `.veh`/`.fvh` vehicle files: take them apart, build and check them, and make the map file of a project file |
