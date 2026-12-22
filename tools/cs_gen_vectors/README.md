# cs_gen_vectors: the test vectors of cs_gen.py

Version 1.3. Free to use and share; not to be sold.

These are test cases for the script generator `cs_gen.py` (one folder up), not scripts to put into the game. Each
vector is a small JSON spec and what `cs_gen.py` must make of it, byte for byte. The manual is `docs/CS_GEN.md`
(section 9: the vectors and the check; section 10: the gate for a port of `build()` to JavaScript).

252 vectors: 95 build, 157 are refused.

## The files

| file | what |
|---|---|
| `NAME.json` | a spec, as given to `cs_gen.py build` |
| `NAME.cs` | the script that spec must give, exactly |
| `NAME.files.txt` | for a spec that makes several files (`campaign_folder`): their paths, one per line, in order |
| `NAME/campaign/...` | each of those files, exactly |
| `NAME.refused.txt` | for a spec that must be refused: its messages, one per line, in order |
| `NAME.warnings.txt` | for a spec that builds with warnings: the warnings, one per line, in order |
| `facts.json` | the facts every vector was built with (made by `cs_gen.py facts` from the stock scripts, the checker's tables and the community libraries) |
| `vectors.csv` | `file, sha256, note` for every other file here, this README included |
| `README.md` | this file |

## The names

`NAME` starts with the kind it tests: `s` server_config, `m` map_script, `r` a refusal of either (or of a spec with
no kind); `ov` overrun_map, `sw` swarm_map, `oc` overrun_convoy_map, `mi` mercs_sandd_map, `pb` paintball_map, `ch`
cnh_map, `na` nasherc_map, `hu` hunter_map, `cp` campaign_definition, `cn` campaign_news, `ct`
campaign_timeline, `cm` campaign_mission, `cf` campaign_folder. For those, an `r` after the letters marks a
refusal (`ovr03_...`). The number and the words after it say what the case tests.

## Running them

    python3 -I tools/cs_gen.py check tools/cs_gen_vectors
    python3 -I tools/test_cs_gen.py

`check` rebuilds every vector from its spec and `facts.json`, compares the bytes and each file's sha256 with
`vectors.csv`, and runs `cs_lint.py` on every script; `--no-lint` skips the checker. Nothing here changes: a spec of
your own goes in a folder of your own, `python3 -I tools/cs_gen.py build myspec.json My_Map.cs`.
