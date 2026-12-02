# Examples: finished scripts worth copying

| file | what | checked |
|---|---|---|
| `claude_spawn_setup.cs` + `claude_spawn_setup_hook.cs` | a client script: sets each new vehicle up once at its spawn (thermal diffuser, ECM, shield focus x5, shield tracking, closest enemy, weapon linking); armed in `loadPlayerPref` (the vehicle bay), posts from `onCinematicStart`, then deletes the hook; loaded from `autoexec.cs` | run in the game by an experienced player, 2026-11-21, 1.003r: passed |
| `map_middle.cs` | for any map script: the middle the map maker gave the HUD map (`claude_mapMiddleX()`, `Y`, `Z`), a distance from it, a test for the HUD map's area, and placing an object from it | **server part run on 1.000; client part not run.** Retail 1.000 server, nobody joined, with no offset and with DM_Heavens_Peak's -1500 2500: the functions gave the offset the map set, and a Herc was placed 300 m north of it. Not run: where a client's HUD map shows it |
| `vehicle_state.cs` | is a vehicle alive, a wreck, or gone: `claude_vehicleIsAlive()`, `claude_vehicleIsWreck()`, `claude_vehicleIsDestroyed()`, `claude_liveVehicleOf(%player)` | **server part run on 1.000; client part not run.** Retail 1.000 server, nobody joined: a live Herc, a wreck (`healObject(%v, -50000)`), a deleted one, and `0`, `""`, `-1` read as the code says, with no console line. Not run: `claude_liveVehicleOf()` with a joined player |
| `claude_cleanup_lib.cs` | a library with no engine callback of its own: what a script makes goes into MissionGroup (`claude_cleanupTrack()`), wrecks are deleted a second later (`claude_cleanupWreckLater()`), MissionCleanup is emptied at the mission's end (`claude_cleanupMissionEnd()`) | **run on a 1.000 server; it has no client part.** Ten missions, 1000 script-made Hercs: none left at the eleventh load, ids used again, memory level (22.6 to 23.7 MB; a control without it climbed to 45.5 MB). The run was of these functions under their first names, without the `claude_` prefix. Not run: 1.004 |

The code of each is the code that was run; only the comments at its head were written again for a reader who has
only the file (and, in the library, the prefix was added to the four names).

What comes in here: a script that has been run in the game, with the run beside it (who ran it, the exe version) and a clean
`cs_lint.py`. A script that has only been written is a proposal, not an example.
