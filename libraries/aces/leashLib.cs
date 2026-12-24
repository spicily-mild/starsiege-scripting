// FILENAME: leashLib.cs
//
// A leash for guards: a computer-controlled vehicle that has chased somebody too far from its post goes home again.
// By itself it does not: in test runs guards followed an enemy at any distance, until an order called them back.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; 2026-12-24: two warnings
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). It needs no other library.
//   1. Put this file beside the map and write  exec("leashLib.cs");  after the exec of the stock libraries.
//   2. In onMissionStart(), one line for each group of guards:
//         ace_leash("MissionGroup/guards", 400);
//      the path (or id) of the group, and how many metres they may go from home. Vehicles put into the group later are
//      found too; those in a group inside it are not.
//   3. In onMissionEnd():  ace_leashStop();
//   A whole map that uses it: TDM_AceGuards.cs.
//
// GOOD TO KNOW
//   * Home is where the vehicle stands when it is first seen, about a second after ace_leash(). To name another place,
//     set  %vehicle.ace_homeX  and  %vehicle.ace_homeY  yourself, as acesLib.cs does.
//   * When a guard wakes is its pilot's matter: activateDist, 300 or 400 m in Dynamix's own pilots. Make the leash no
//     shorter than that.
//   * With respawnLib.cs only for groups that come back where they stood: a vehicle that arrives by ship or at another
//     place would have its home there, and be held away from its post.
//   * Never for a group that respawnLib.cs leads as a squad, rwn_squad(): the leash would order each vehicle back to a
//     home of its own, out of the formation.
//   * For Hercs and tanks only. A flyer does not obey the order to break off (read in the game's program, not seen in
//     play), and would be sent down to the ground.
//   * Not for a patrol along markers: its home would be one place, and it would be called back from every round.
//   * An enemy who stays close is fought on the way home too: after three looks without
//     coming nearer it is ordered home again.
//
// WHOSE WORK THIS IS
//   The idea: the guards of King's Quest: Mask of Eternity, with a home, a chase and a way back.
//   Dynamix bounds a chase by hand with a new order on a timer (campaign CA1.cs, boundCheck()). A leash as a library
//   that serves any group is a proposal, in no script we have.
//
// WHAT IS NOT KNOWN: how a guard behaves that is called home while its enemy is still close.

$ace_leashSerial++;             // a new number at every load: what an older mission still had running stops itself
$ace_leashes = 0;

$ace_leashLook = 3;             // seconds between two looks. A setting: change it after the exec

// From onMissionStart(), once for each group.
function ace_leash(%group, %far)
{
   %g = getObjectId(%group);
   if (%g == "" || !isObject(%g))
   {
      echo("leashLib: no such group: ", %group);
      return;
   }
   if (%far < 50)
   {
      echo("leashLib: ", %far, " is too short a leash for ", %group, ": 50 m");
      %far = 50;
   }
   $ace_leashes++;
   $ace_leashGroup[$ace_leashes] = %g;
   $ace_leashFar[$ace_leashes] = %far;
   $ace_leashMap = $server::MissionFileName;         // stock loadMission() sets it at every load
   if ($ace_leashes == 1)                            // a vehicle made in this moment still reads 0 0 0
      schedule("ace_leashWatch(" @ $ace_leashSerial @ ");", 1);
}

// From onMissionEnd().
function ace_leashStop()
{
   $ace_leashes = 0;
   $ace_leashSerial++;
}

// No event tells that a vehicle is too far from a place, so this looks, as CA1.cs does.
function ace_leashWatch(%serial)
{
   if (%serial != $ace_leashSerial)
      return;
   if ($server::MissionFileName != $ace_leashMap)    // the host has typed loadMission(): onMissionEnd() was not called
   {
      ace_leashStop();
      return;
   }
   if ($ace_leashLook < 1)                           // 0 seconds would hang the game
      $ace_leashLook = 1;
   schedule("ace_leashWatch(" @ %serial @ ");", $ace_leashLook);
   for (%n = 1; %n <= $ace_leashes; %n++)
   {
      %walk = 0;
      %v = 0;
      if (isObject($ace_leashGroup[%n]))
         %v = getNextObject($ace_leashGroup[%n], 0);
      while (%v != 0 && %walk < 64)                  // a walk is bounded: one that never ended has hung a server
      {
         if (getVehicleName(%v) != false)            // a marker or a building in the group is no vehicle
         {
            if (!isGroupDestroyed(%v))
               ace_leashOne(%v, $ace_leashFar[%n]);
         }
         %walk++;
         %v = getNextObject($ace_leashGroup[%n], %v);
      }
   }
}

function ace_leashOne(%v, %far)
{
   if (playerManager::vehicleIdToPlayerNum(%v) != 0)
      return;                                        // a player goes where he likes
   if (!%v.ace_seen)
   {
      %v.ace_seen = 1;                               // it may have been made in this very moment: looked at the next time
      if (strlen(%v.ace_homeX) != 0)
         return;
   }
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   if (strlen(%v.ace_homeX) == 0)
   {
      if (%x != 0 || %y != 0)                        // 0 0: not placed yet
      {
         %v.ace_homeX = %x;
         %v.ace_homeY = %y;
      }
      return;
   }
   %dx = %x - %v.ace_homeX;
   %dy = %y - %v.ace_homeY;
   %away = sqrt(%dx * %dx + %dy * %dy);
   if (%v.ace_goingHome)
   {
      if (%away < %far / 2)
         %v.ace_goingHome = 0;                       // near enough; the Guard order takes it the rest of the way
      else if (%away < %v.ace_was - 3)
         %v.ace_heldUp = 0;                          // it is coming
      else
      {
         %v.ace_heldUp++;
         if (%v.ace_heldUp >= 3)                     // it needs time to turn; but after three looks somebody holds it up
            ace_goHome(%v);
      }
   }
   else if (%away > %far)
      ace_goHome(%v);
   %v.ace_was = %away;
}

// Clear ends the chase, Guard brings it home: seen in test runs with the enemy far away.
function ace_goHome(%v)
{
   %v.ace_goingHome = 1;
   %v.ace_heldUp = 0;
   order(%v, Clear);
   order(%v, Guard, %v.ace_homeX, %v.ace_homeY, getTerrainHeight(%v.ace_homeX, %v.ace_homeY));
}
