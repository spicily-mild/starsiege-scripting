# Mission and vehicle file tools (from the Starsiege reconstruction project)

## Make the map file of a project file

`tools/cs_gen.py project` writes the scripts of a project file ([its manual](../../docs/CS_GEN.md), section 31). The map file (`.mis`) comes from the same
file with `scripts/mission_to_spec.py`:

```
python3 -I scripts/mission_to_spec.py build my.ssproject.json DM_My_First DM_My_First.mis --game "C:\Dynamix\Starsiege"
```

`DM_My_First` is the name of the mission in the project file. After `--game` stands your game's folder: the tool reads the ground of the stock map there and
changes nothing. If it says that it found two files of one name, give a smaller folder, such as `C:\Dynamix\Starsiege\multiplayer`.

New: five maps made this way were read back and found in order, but **none has been loaded in the game yet**.

## About these copies

Byte copies of the reconstruction project's tools for `.mis` mission files and `.veh`/`.fvh` vehicle files, as it
published them on 2026-12-15 to 2026-12-22 (sha256 below). The reconstruction keeps the maintained copies; fixes come in
later releases. The release of 2026-12-04 had older copies of the same tools and of the three probes in `scripts/probes/`.

Python 3, standard library only. Run them from this folder (`tools/from_reconstruction/`): `python3 -I scripts/TOOL.py ...`.
The first lines of each file say what it does and how to call it (`mis_tool.py`, `build_vehicle_config.py` and
`decode_vehicle_config.py` print that when run without arguments; `parse_mission.py` stops with an error then). Game
files are untrusted data: always run with `-I`.

| tool | what |
|---|---|
| `scripts/mis_tool.py` | dump, build and check `.mis` mission files (the object tree, with the fields it decodes), retail 1.000; reads `tables/persist_classes_retail.csv` |
| `scripts/mission_to_spec.py` | makes the `.mis` of one mission of a project file, as above; it needs `scripts/ted_tool.py`, `scripts/vol_hash.py` and the two files in `recon/` |
| `scripts/ted_tool.py` | read, check and build terrain files (`.ted.vol`); one line of its description was shortened here |
| `scripts/vol_hash.py` | lists what is in the game's volumes (`.vol`) |
| `scripts/parse_mission.py` | parse a `.mis` into a flat list of its objects (`mission_objects.csv`), for its CSV listing (`mis_tool.py` reads and edits); it wants the class table `persist_classes.csv` in the output folder: `mkdir out && cp tables/persist_classes.csv out/ && python3 -I scripts/parse_mission.py out FILE.mis` |
| `scripts/build_vehicle_config.py` | build `.veh` / `.fvh` vehicle files (HERC, TANK or FLYR objects) from a JSON spec, dump existing ones to that spec, and `check` / `checkmis` a file or a mission's vehicles (dump, build, compare) |
| `scripts/decode_vehicle_config.py` | one line per vehicle configuration (`.fvh`/`.veh`, and the HERC/TANK/FLYR objects inside a `.mis`) |
| `scripts/lzh_decode.py`, `scripts/lzh_encode.py` | the LZH compression the vehicle files use (imported by the tools above) |
| `tables/persist_classes_retail.csv` | the object classes a `.mis` can hold, with their tags and ids (read by `mis_tool.py`) |
| `tables/persist_classes.csv` | the larger class table (tags, ids, read functions of retail 1.000) that `parse_mission.py` reads from its output folder |
| `scripts/probes/trigger_gate.py` | every distinct `SimTrigger` record under a folder decodes and writes back to the same bytes; counts the spheres: `python3 -I scripts/probes/trigger_gate.py DIR` |
| `scripts/probes/shape_anim_scan.py` | the animation slots of each `StaticShape`; prints a slot in use with duration 0.0, which stops the game while the `.mis` loads (a zero divide): `python3 -I scripts/probes/shape_anim_scan.py FILE.mis\|DIR ...` |
| `scripts/probes/mis_field_coverage.py` | per class, how many `.mis` objects `mis_tool.py` decodes whole, in part, or keeps only as hex: `python3 -I scripts/probes/mis_field_coverage.py DIR [--payload] [--legacy]` |

The three probes find `mis_tool.py` one folder up (`scripts/`), so keep the layout: `scripts/probes/` under `scripts/`.
They search a folder recursively for `*.mis` in any case.

`build_vehicle_config.py checkrec` reads the reconstruction's network recordings and needs modules that are not here; every
other command works from this folder.

Checked on 2026-12-19 from a clean copy of this folder: `mis_tool.py check` on 27 stock `.mis` files (multiplayer, campaign,
training): 27 the same after dump and build; `build_vehicle_config.py checkmis` on the same
files: 8 vehicle objects, 8 byte-identical; `build_vehicle_config.py check` on three `.veh` files: 3
byte-identical.

**The probes are back** (2026-12-19): the 2026-12-04 copies read the older dump form of `mis_tool.py` and found nothing
or miscounted with the current one; the maker's fixed copies read both forms. The maker measured them on the 75 `.mis`
files of a retail 1.000 install (the stock 1.004 install holds the same 75 files): `trigger_gate.py` 180 trigger objects,
178 distinct records written back byte for byte, 160 spheres; `shape_anim_scan.py` 2,085 `StaticShape`s, none with a slot
in use at 0.0; `mis_field_coverage.py` 7,852 objects, 7,097 whole, 755 in part, 0 hex only. These copies are checked here
by sha256 only.

sha256:
    49a8b547b4a33b775bb09990074085948ce8a893ffe27d3da0e69ee38305a9c8  recon/notes/a021/mis/mis_gen.py
    e355d7ff7c82cb0e6480b5b85cb5d64d4086083bfa234b12a111979597fda708  recon/notes/s045_415/vehicles.csv
    1a1aec2db7af81cded2eb5d1dddd04f451456f5eb69b37b31462a9a8dddb0699  scripts/mission_to_spec.py
    5c9de37f4222a66ce766f18866fdbce2e5ace0eba87dd65993c966da48812517  scripts/ted_tool.py
    56143bf50ec4fe9be7025c6138c6b9d474d377a4d0b3cc40fd62dbfb865016d4  scripts/vol_hash.py
    84630baf125b51332934d729b72c1f535dbf70ae565bc1de13668e27a985b2e2  scripts/build_vehicle_config.py
    22bed346f48ca296ac493b48b7bc1cb9b83c64779fe2499d5c134b10c857bff0  scripts/decode_vehicle_config.py
    7bc1826168badeec194bc376b2d04927a9178e60e86714e77745b624728d9768  scripts/lzh_decode.py
    d435f5d3a18d8410b548c58ac64ab5b73e57bf004fbe016d258c0a9f8be9ab1e  scripts/lzh_encode.py
    6a276956ce2978056661ab784fe528d692d29aee56667c6b425d58167451c43f  scripts/mis_tool.py
    e323f382b44e76aa57fd0e411966b694c5524f3218285b3acd64150cfc412303  scripts/parse_mission.py
    ccc17ce6473720d512675851517791ede0001ae424a4b955b0c7f055ca83ccf0  scripts/probes/mis_field_coverage.py
    ec522a819a931530a7e8af2b51255066b4b1505363aa3b1a1775866c68beb5b5  scripts/probes/shape_anim_scan.py
    2991bdfa9f110fc2cc8950030e0e75e414ff71f8601e317e66390d2e85a80000  scripts/probes/trigger_gate.py
    268e07254206f3b869744cc9b87ebded6d743481b3ec7e378a567a6c9fed4d6c  tables/persist_classes.csv
    bf350dd2ca1f72f034277022368c5e1f5ad3839e80df9ad4688644890a494470  tables/persist_classes_retail.csv
