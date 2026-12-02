// claude_cleanup_lib.cs - everything a script makes is gone at the mission change, on every exe
// RUN ON A 1.000 SERVER; IT HAS NO CLIENT PART.
// The run (retail 1.000 server, DM_Impact, ten missions of 100 script-made Hercs each, half of them destroyed): at the
// eleventh load none of the 1000 vehicles was left, wrecks included; the next new id was the same at every load (ids
// used again); memory stayed level (22.6 to 23.7 MB), where a control of ten missions without the library kept all
// 500 vehicles it made and climbed from 23.8 to 45.5 MB [R, 1.000]. The run was of these four functions under their first names,
// without the claude_ prefix. Not run: 1.004.
//
// In no stock or community script as one file; its parts are theirs:
// - Without a clean-up every script-made vehicle survives every mission change, and memory rises about 5.4 MB per
//   100 vehicles and is never given back [R, 1.003r and 1.000].
// - Retail 1.000 puts a new vehicle in no set; 1.003r and 1.004 put it in MissionCleanup [R].
// - MissionGroup is deleted with its members at every load; stock moves its clones there:
//   addToSet("MissionGroup", %clone); (WAR_Martian_Standoff.cs) [S].
// - Hunter's loop over MissionCleanup (HunterStdLib.cs) [C] ended in every case tried, MissionGroup itself included
//   [R, 1.004 and 1.000]: no count limit is added here.
// - A delete scheduled in one mission did not run in the next, also when an object of the next mission had taken the
//   same id [R, 1.004 and 1.000]: a wreck whose delete falls after the change goes with MissionGroup.
// - Rock deletes a destroyed object a second later, never inside the callback that reports it, and tests isObject()
//   first [C]. isObject(0) is True [R]: 0 and the empty value are tested first.
//
// Use: exec("claude_cleanup_lib.cs"); after the map's own libraries. This file defines NO engine callback, so it
// replaces none of the map's or of another library's: the map calls claude_cleanupTrack() for each object it makes,
// claude_cleanupWreckLater() from its own vehicle::onDestroyed(), and claude_cleanupMissionEnd() from its own
// onMissionEnd(). Server side.
//------------------------------------------------------------------------------

// Put an object the script made into MissionGroup, which the next load deletes with its members.
function claude_cleanupTrack(%obj)
{
   if (%obj != "" && %obj != 0 && isObject(%obj))
      addToSet("MissionGroup", %obj);
   return %obj;
}

// Remove a wreck later, never inside the callback that reports it (Rock: one second later).
function claude_cleanupWreckLater(%obj, %seconds)
{
   schedule("claude_cleanupDelete(" @ %obj @ ");", %seconds);
}

function claude_cleanupDelete(%obj)
{
   if (%obj != "" && %obj != 0 && isObject(%obj))
      deleteObject(%obj);
}

// From the map's onMissionEnd: empty MissionCleanup as HunterStdLib.cs does, for what other scripts put there.
function claude_cleanupMissionEnd()
{
   for (%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0))
      deleteObject(%i);
}
