# Learning Starsiege scripting: what to read, in order

The language was taught by its community; these notes do not replace those texts, they point to them, credit them and
add the tools. The texts themselves are the community's: find them in the map packs and archives that carry them (the
M.I.B. documents come with the MIB map packs).

| step | read | by | what it teaches |
|---|---|---|---|
| 1 | M.I.B. Scripting Tutorial (`mib_scripting_tutorial_1.doc`, the cleaner copy) | Com. Sentinal [M.I.B.] | 13 chapters: functions and callbacks, script classes, player and vehicle ids, the basic commands, `if`, variables (`%local`, `$global`, dot-operator variables), `schedule`, AI pilots and `order`, your own functions, `newObject`, looping over players, finding syntax errors in the console |
| 2 | Console Basics, then Console Stuff v1.6 | Gen. Raven [M.I.B.] (ideas: Gen. Powio [MIB]) | the console, `focusServer()` / `focusClient()`, about 80 one-line recipes, the vehicle type and id table for `newObject` |
| 3 | a small stock map: `dm_avalanche.cs` | Chupie Doll & Youth in Asia (Dynamix) | the skeleton every multiplayer map script has |
| 4 | `multiplayerStdLib.cs`, `DMstdLib.cs`, `CTFstdLib.cs`, `missionStdLib.cs` | Dynamix | what the libraries already do for a map: pads (`Zen::work`), scoring, death messages, flags, logging |
| 5 | `WAR_Martian_Standoff.cs` | Dynamix ("TSL") | a full team mission: `Pilot` blocks, AI paths and respawn by cloning, team messages, a custom scoreboard |
| 6 | campaign missions (`HA1.cs` onward), cinematics (`cin_*.cs`) | Dynamix | objectives, briefings, polling loops, cameras |
| 7 | OVStdLib 3.2 to 3.51 (Overrun) | Orogogus, [OF] Pincushion, SDS Dolf Kooz; 3.51 edits by dun_Starscaper | a complete game mode as a library: AI waves, drop pods, weighted random choice, lists in global arrays, logging; how a library changed over five versions (`docs/COMMUNITY_SCRIPTS_READ.md`) |
| 8 | `arrayFunctions.cs` | :e: Drake (2010) | arrays built with `eval` |
| 9 | Multiple Terrain Creator (`newMission.cs`) | Sentinal, Raven, Powio | how the editor makes a mission, and how to bend it |
| 10 | data scripts: "Moding Hercs", "Moding Weapons" 1-3; "How to enable vehicles" | the guides' author (unnamed in the files); AlphaBlue (site by Kowh) | `datHerc_*.cs`, `datWeapon.cs`, `datProjectile.cs`, `sim.strings.cs`; `allowVehicle`, `vehiclePilotable` |

Then use the pages made from about 2,900 scripts together, in the `starsiege-cs-scripting` skill's `references/`:
`corpus-usage.md` (how real scripts call each command), `corpus-callbacks.md` (which callbacks scripts define, with
what parameters), `corpus-functions.md` (library functions others rely on), `corpus-variables.md` (`$server::`,
`$pref::` and the rest), and `FIXING_SCRIPTS.md` when something does not work.

Different on purpose: the 38 scripts inside `ted.vol` (the terrain editor's) are in an older console form, a command
word followed by space-separated arguments (`set X y`, `alias`, `editBox "..." Ted::var`), not `name(arguments);`.

The corpus pages in the skill's `references/` were made from about 2,900 scripts of the community's collections; most of
those scripts have not been read through one by one.
