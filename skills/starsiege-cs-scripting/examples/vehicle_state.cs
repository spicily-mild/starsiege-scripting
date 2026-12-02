// vehicle_state.cs - is a vehicle alive, a wreck, or gone?
// SERVER PART RUN ON 1.000; CLIENT PART NOT RUN.
// The run (retail 1.000 server, nobody joined): a live Herc read alive true, wreck false, destroyed false; after
// healObject(%v, -50000): false, true, true; after deleteObject(): false, false, true; 0, "", -1 and a path that
// names nothing: false, false, true; the functions print no console line (a bare isGroupDestroyed() on a missing
// object prints "object not found") [R, 1.000]. Not run: claude_liveVehicleOf() (a joined player alive, destroyed,
// in the wait room).
//
// The question it answers: a community client mod (StarsiegeNova Beta 0.3, Nova_LibExt.cs) left its own
// claude_vehicleIsDestroyed(%id) commented out with the note "Does not work. Components remain on a vehicle even when if it has
// been destroyed thus causing this function to always return false": it summed getComponentId() over the slots [C].
//
// What it rests on:
// - A destroyed vehicle leaves a wreck that is still an object: isObject() True, isGroupDestroyed() True; healing it
//   returns true and leaves it destroyed; a live Herc isGroupDestroyed() False [R, 1.003r and 1.000].
// - The wreck keeps its id, its dot-operator variables and its dataStore() keys until something deletes it; nothing
//   [R, 1.004, 1.000, 1.003r]; 250 script-made wrecks outside MissionGroup were all still there after five mission
//   changes [R, 1.003r and 1.000]. A deleted vehicle: isObject() False [R].
// - isObject(0) is True [R]: 0 (no vehicle, e.g. playerNumToVehicleId() of a player in the wait room gives "") must be
//   caught before isObject().
// - playerManager::playerNumToVehicleId() goes on giving a player's wreck after the vehicle is destroyed [R, 1.004 and
//   1.000], so the id a script holds is no proof of a live vehicle.
// - The community's own test, in many maps: (%vehicleId != "") && (isGroupDestroyed(%vehicleId) == false)
//   (Arctic_Infiltration.cs, MTC MP1's multiCampaignStdlib.cs, dunStdLib) [C]. These functions add isObject() for a
//   deleted vehicle, and the 0 case.
//
// Use: exec("vehicle_state.cs"); then pass a vehicle ID (a number, not a name or a path). Server side; whether a
// client can read a vehicle this way has not been run.

// True for a vehicle that exists and is not destroyed.
function claude_vehicleIsAlive(%vehicleId)
{
   if (%vehicleId == "" || %vehicleId == 0)
      return false;
   if (!isObject(%vehicleId))
      return false;
   if (isGroupDestroyed(%vehicleId))
      return false;
   return true;
}

// True for a wreck: the object is still there, destroyed.
function claude_vehicleIsWreck(%vehicleId)
{
   if (%vehicleId == "" || %vehicleId == 0)
      return false;
   if (!isObject(%vehicleId))
      return false;
   if (isGroupDestroyed(%vehicleId))
      return true;
   return false;
}

// True when there is no live vehicle under this id: a wreck, a deleted vehicle, 0 or "".
// (The meaning Nova's claude_vehicleIsDestroyed() was written for.)
function claude_vehicleIsDestroyed(%vehicleId)
{
   if (claude_vehicleIsAlive(%vehicleId))
      return false;
   return true;
}

// The vehicle ID of a player's live vehicle, or 0 when the player has none (in the wait room, or only a wreck).
function claude_liveVehicleOf(%playerNum)
{
   %vehicleId = playerManager::playerNumToVehicleId(%playerNum);
   if (claude_vehicleIsAlive(%vehicleId))
      return %vehicleId;
   return 0;
}
