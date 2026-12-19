// FILENAME:	ss_spawn_setup_hook.cs
// AUTHOR:	the Starsiege scripting notes (compiled by mkhcybrids), 2026-11-21. Free to use and share; not to be sold. Part of ss_spawn_setup.cs (a
//		client script).
//
// The one-shot spawn hook. ss_spawn_setup.cs executes this file each time the player enters the vehicle bay (from its
// loadPlayerPref); the engine then calls onCinematicStart() at the spawn; ssPostOnce() deletes this function and sets the
// new vehicle up, so the second call when the map view closes finds nothing.
//------------------------------------------------------------------------------

function onCinematicStart()
{
   ssPostOnce();      // cs_lint: ok, defined in ss_spawn_setup.cs, which execs this file
}
