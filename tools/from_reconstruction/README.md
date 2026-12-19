# Mission and vehicle file tools (from the Starsiege reconstruction project)

Byte copies of the reconstruction project's tools for `.mis` mission files and `.veh`/`.fvh` vehicle files, as it
published them on 2026-12-15 to 2026-12-19 (sha256 below). The reconstruction keeps the maintained copies; fixes come in
later releases. The release of 2026-12-04 had older copies of the same tools and three probes (below).

Python 3, standard library only. Run them from this folder (`tools/from_reconstruction/`): `python3 -I scripts/TOOL.py ...`.
The first lines of each file say what it does and how to call it (`mis_tool.py`, `build_vehicle_config.py` and
`decode_vehicle_config.py` print that when run without arguments; `parse_mission.py` stops with an error then). Game
files are untrusted data: always run with `-I`.

| tool | what |
|---|---|
| `scripts/mis_tool.py` | dump, build and check `.mis` mission files (the object tree, with the fields it decodes), retail 1.000; reads `tables/persist_classes_retail.csv` |
| `scripts/parse_mission.py` | parse a `.mis` into a flat list of its objects (`mission_objects.csv`); it wants the class table as `persist_classes.csv` in the output folder: `mkdir out && cp tables/persist_classes_retail.csv out/persist_classes.csv && python3 -I scripts/parse_mission.py out FILE.mis` |
| `scripts/build_vehicle_config.py` | build `.veh` / `.fvh` vehicle files (HERC, TANK or FLYR objects) from a JSON spec, dump existing ones to that spec, and `check` / `checkmis` a file or a mission's vehicles (dump, build, compare) |
| `scripts/decode_vehicle_config.py` | one line per vehicle configuration (`.fvh`/`.veh`, and the HERC/TANK/FLYR objects inside a `.mis`) |
| `scripts/lzh_decode.py`, `scripts/lzh_encode.py` | the LZH compression the vehicle files use (imported by the tools above) |
| `tables/persist_classes_retail.csv` | the object classes a `.mis` can hold, with their tags and ids (read by `mis_tool.py`) |

`build_vehicle_config.py checkrec` reads the reconstruction's network recordings and needs modules that are not here; every
other command works from this folder.

Checked on 2026-12-19 from a clean copy of this folder: `mis_tool.py check` on 27 stock `.mis` files (multiplayer, campaign,
training): 27 the same after dump and build; `build_vehicle_config.py checkmis` on the same
files: 8 vehicle objects, 8 byte-identical; `build_vehicle_config.py check` on three `.veh` files: 3
byte-identical.

**Not carried any more:** the three probes of the 2026-12-04 release (`probes/mis_field_coverage.py`,
`probes/shape_anim_scan.py`, `probes/trigger_gate.py`). They read the older dump form of `mis_tool.py` (the `data`
field, now given only with `--legacy`): with the current `mis_tool.py` two of them find nothing and the third
miscounts. They return if the reconstruction publishes versions that match.

sha256:
    84630baf125b51332934d729b72c1f535dbf70ae565bc1de13668e27a985b2e2  scripts/build_vehicle_config.py
    22bed346f48ca296ac493b48b7bc1cb9b83c64779fe2499d5c134b10c857bff0  scripts/decode_vehicle_config.py
    7bc1826168badeec194bc376b2d04927a9178e60e86714e77745b624728d9768  scripts/lzh_decode.py
    d435f5d3a18d8410b548c58ac64ab5b73e57bf004fbe016d258c0a9f8be9ab1e  scripts/lzh_encode.py
    6a276956ce2978056661ab784fe528d692d29aee56667c6b425d58167451c43f  scripts/mis_tool.py
    828150a81191e4bf4b0b7c28a4c2d9743376c037c0bef7859a210ac888ac1b7c  scripts/parse_mission.py
    bf350dd2ca1f72f034277022368c5e1f5ad3839e80df9ad4688644890a494470  tables/persist_classes_retail.csv
