// ss_cleanup_lib.cs - everything a script makes is gone at the mission change, on every exe
// An object a script puts into MissionGroup is deleted with it at the next load, wreck included; one it leaves
// outside survives every mission change and keeps its memory. Object ids are used again after the change, so an id
// kept from one mission may name another object in the next.
// [R, 1.000 server]: with these functions nothing a script made was left after ten mission changes and memory stayed
// level; without them every vehicle stayed and memory rose. Not run: stock 1.004. It has no client part.
// The same one-second wreck delete in another server's script (a schedule() one second later, then deleteObject())
// ran 40,773 times in one mission of about 5.5 hours, and isObject() read False after every one [R, an improved
// build based on 1.004, not stock 1.004: dedicated server, 192 AI, a player joined].
//
// In no stock or community script as one file; its parts are theirs:
// - Without a clean-up every script-made vehicle survives every mission change, and memory rises about 5.4 MB per
//   100 vehicles and is never given back [R, 1.003r and 1.000].
// - Retail 1.000 puts a new vehicle in no set; 1.003r and 1.004 put it in MissionCleanup [R].
// - MissionGroup is deleted with its members at every load, so an object in it needs no delete in onMissionEnd();
//   stock moves its clones there: addToSet("MissionGroup", %clone); (WAR_Martian_Standoff.cs) [S; R, 1.000 server].
// - Hunter's loop over MissionCleanup (HunterStdLib.cs) [C] ended in every case tried, MissionGroup itself included
//   [R, 1.004 and 1.000]: no count limit is added here.
// - On a dedicated server a delete scheduled in one mission did not run in the next, also when an object of the next
//   mission had taken the same id [R, 1.004, 1.003r and 1.000, dedicated server]: stock loadMission() calls
//   flushConsoleScheduler() only there [S]. A wreck whose delete falls after the change goes with MissionGroup.
// - A hosted game keeps pending schedules: they run in the next mission at their time [S; R, retail 1.000 hosted].
//   There a ss_cleanupWreckLater() still pending at the change can delete an object of the next mission that took
//   the wreck's id (inferred from the two runs above; not run on a hosted game): isObject() cannot tell the two
//   apart. On a hosted game call flushConsoleScheduler() in
//   the map's onMissionEnd() (it cancels every pending schedule, the stock libraries' too) [S].
// - Rock deletes a destroyed object a second later, never inside the callback that reports it, and tests isObject()
//   first [C]. isObject(0) is True [R]: 0 and the empty value are tested first.
//
// Use: exec("ss_cleanup_lib.cs"); after the map's own libraries. This file defines NO engine callback, so it
// replaces none of the map's or of another library's: the map calls ss_cleanupTrack() for each object it makes,
// ss_cleanupWreckLater() from its own vehicle::onDestroyed(), and ss_cleanupMissionEnd() from its own
// onMissionEnd(). Server side.
//------------------------------------------------------------------------------

// Put an object the script made into MissionGroup, which the next load deletes with its members.
function ss_cleanupTrack(%obj)
{
   if (%obj != "" && %obj != 0 && isObject(%obj))
      addToSet("MissionGroup", %obj);
   return %obj;
}

// Remove a wreck later, never inside the callback that reports it (Rock: one second later). On a hosted game a delete
// still pending at a mission change runs in the next mission: see the head.
function ss_cleanupWreckLater(%obj, %seconds)
{
   schedule("ss_cleanupDelete(" @ %obj @ ");", %seconds);
}

function ss_cleanupDelete(%obj)
{
   if (%obj != "" && %obj != 0 && isObject(%obj))
      deleteObject(%obj);
}

// From the map's onMissionEnd: empty MissionCleanup as HunterStdLib.cs does, for what other scripts put there.
function ss_cleanupMissionEnd()
{
   for (%i = getNextObject("MissionCleanup", 0); %i != 0; %i = getNextObject("MissionCleanup", 0))
      deleteObject(%i);
}
