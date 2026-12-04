# Mission and vehicle file tools (from the Starsiege reconstruction project)

Byte copies (2026-12-04, reconstruction commit e83f637; sha256 below) of the reconstruction project's tools for `.mis` mission
files and `.veh`/`.fvh` vehicle files. The reconstruction keeps the maintained copies; fixes come in later releases.

Python 3, standard library only. Run them from this folder (`tools/from_reconstruction/`): `python3 -I scripts/TOOL.py ...`
(the probes find `scripts/mis_tool.py` from here). The first lines of each file say what it does and how to call
it (`mis_tool.py`, `build_vehicle_config.py` and `decode_vehicle_config.py` print that when run without arguments; the others
stop with an error then).

| tool | what |
|---|---|
| `scripts/mis_tool.py` | dump, build and check `.mis` mission files at container level (the object tree), retail 1.000 |
| `scripts/parse_mission.py` | parse a `.mis` (Darkstar persistent object stream) into an object tree |
| `scripts/build_vehicle_config.py` | build `.veh` / `.fvh` vehicle files (HERC or TANK objects) from a JSON spec, and dump existing ones to that spec |
| `scripts/decode_vehicle_config.py` | decode vehicle configurations (`.fvh`/`.veh`, and HERC/TANK/FLYR objects inside a `.mis`) |
| `scripts/lzh_decode.py`, `scripts/lzh_encode.py` | the LZH compression the vehicle files use (imported by the two vehicle tools) |
| `scripts/probes/mis_field_coverage.py` | per object class, how many `.mis` objects `mis_tool.py` decodes field by field and how many it keeps as hex |
| `scripts/probes/shape_anim_scan.py` | the animation slots of the StaticShape records in `.mis` files |
| `scripts/probes/trigger_gate.py` | a self-test of `mis_tool.py`'s SimTrigger decoding (170 of 170 missions of the 1.000 install) |

sha256:
    147c2f6eb585242c6e146675a8bdeb6d06b960e80face187aa18a0cb31a91e93  build_vehicle_config.py
    133910ba9abfc89be68f205451e0f4bb16109209564f0099085719b39c37b416  decode_vehicle_config.py
    e800ca233888de73f2b49fd2379b5646195773f4b70f32fdcc78f0d4e841fd64  lzh_decode.py
    760da5dba339f85dff276a127e55eedf387b64a0d3e86f276f585b0224eeaf6d  lzh_encode.py
    b4bed22c77d6913fc6243b7edebebe9b600b3b328ffba5ff93a5d6172eca619b  mis_tool.py
    828150a81191e4bf4b0b7c28a4c2d9743376c037c0bef7859a210ac888ac1b7c  parse_mission.py
    5b5b0de528541de11d9234d27ad56d7739c1f1b9c1feffd9024ad6ac79256244  probes/mis_field_coverage.py
    6c061994cae1a495cc5b109a6f3c872905c0508402df60505bd2f2c5ab59012e  probes/shape_anim_scan.py
    62b9fa288cc4d3c8e40d3048f6de1eda04e0f220fc8475da67b2f44e5f6d0cad  probes/trigger_gate.py
