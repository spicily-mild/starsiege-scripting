# Examples: finished scripts worth copying

Each script here was run in the game and passes `cs_lint.py`. The **checked** column names the run behind it as a tag
(`[R, 1.000 server]`: a run on retail 1.000 as a server) and what was not run. A script that has only been written is
a proposal, not an example.

| file | what | checked |
|---|---|---|
| `ss_spawn_setup.cs` + `ss_spawn_setup_hook.cs` | a client script: sets each new vehicle up once at its spawn (thermal diffuser, ECM, shield focus x5, shield tracking, closest enemy, weapon linking); armed in `loadPlayerPref()` (the vehicle bay), posts from `onCinematicStart()`, then deletes the hook; loaded from `autoexec.cs` | [R, 1.003r client]: passed. Not run: the start state of each toggle on a new vehicle |
| `map_middle.cs` | for any map script: the middle the map maker gave the HUD map (`ss_mapMiddleX()`, `ss_mapMiddleY()`, `ss_mapMiddleZ()`), a distance from it, a test for the HUD map's area, and placing an object from it (north is +y) | [R, 1.000 server], with no offset and with `DM_Heavens_Peak.cs`'s -1500 2500. Not run: the client part (where a client's HUD map shows it) |
| `vehicle_state.cs` | is a vehicle alive, a wreck, or gone: `ss_vehicleIsAlive()`, `ss_vehicleIsWreck()`, `ss_vehicleIsDestroyed()`, `ss_liveVehicleOf(%player)` | [R, 1.000 server]: a live Herc, a wreck, a deleted one, and `0`, `""`, `-1`. Not run: `ss_liveVehicleOf()` with a joined player; the client part |
| `ss_cleanup_lib.cs` | a library with no engine callback of its own: what a script makes goes into MissionGroup (`ss_cleanupTrack()`), wrecks are deleted a second later (`ss_cleanupWreckLater()`), MissionCleanup is emptied at the mission's end (`ss_cleanupMissionEnd()`). Object ids are used again after a mission change, so a script never keeps an id from one mission to the next | [R, 1.000 server]: nothing it made was left after ten mission changes, and memory stayed level. Not run: 1.004 |

The code of each is the code that was run; only the comments at its head were written again for a reader who has
only the file (and the names were given the prefix `ss_`). Give your own names a short prefix of your own in the same
way, so that they cannot meet a stock or community name (the `.cs` skill, section 1.2; `GETTING_STARTED.md`, section 9).

The script generator's test vectors (in the release, `tools/cs_gen_vectors/`) are not examples: they were not run in
the game (`CS_GEN.md`, section 9).
