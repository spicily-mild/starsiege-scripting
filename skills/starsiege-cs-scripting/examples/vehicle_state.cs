// vehicle_state.cs - is a vehicle alive, a wreck, or gone?
// A destroyed vehicle is still an object (a wreck) until something deletes it, so isObject() alone does not tell a
// live vehicle from a wreck: test isGroupDestroyed() too, and catch 0 and "" first (isObject(0) is True).
// [R, 1.000 server]: a live Herc reads alive; after healObject(%v, -50000) a wreck; after deleteObject() destroyed;
// 0, "", -1 and a path that names nothing read destroyed; no console line is printed (a bare isGroupDestroyed() on a
// missing object prints "object not found"). Not run: ss_liveVehicleOf() with a joined player; the client part.
//
// The question it answers: a community client mod (StarsiegeNova Beta 0.3, Nova_LibExt.cs) left its own
// vehicleIsDestroyed(%id) commented out with the note "Does not work. Components remain on a vehicle even when if it has
// been destroyed thus causing this function to always return false": it summed getComponentId() over the slots [C].
//
// What it rests on:
// - A destroyed vehicle leaves a wreck that is still an object: isObject() True, isGroupDestroyed() True; healing it
//   returns true and leaves it destroyed; a live Herc isGroupDestroyed() False [R, 1.003r and 1.000].
// - The wreck keeps its id, its dot-operator variables and its dataStore() keys until something deletes it
//   [R, 1.004, 1.000, 1.003r]; a script-made wreck outside MissionGroup survives mission changes [R, 1.003r and
//   1.000]. A deleted vehicle: isObject() False [R].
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
function ss_vehicleIsAlive(%vehicleId)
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
function ss_vehicleIsWreck(%vehicleId)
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
// (The meaning Nova's vehicleIsDestroyed() was written for.)
function ss_vehicleIsDestroyed(%vehicleId)
{
   if (ss_vehicleIsAlive(%vehicleId))
      return false;
   return true;
}

// The vehicle ID of a player's live vehicle, or 0 when the player has none (in the wait room, or only a wreck).
function ss_liveVehicleOf(%playerNum)
{
   %vehicleId = playerManager::playerNumToVehicleId(%playerNum);
   if (ss_vehicleIsAlive(%vehicleId))
      return %vehicleId;
   return 0;
}
