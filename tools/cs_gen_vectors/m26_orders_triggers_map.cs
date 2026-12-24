// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_On_Patrol.cs beside TDM_On_Patrol.mis.
// All TDM's must include at least 2 teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// d4b51ef6bfeafb81978e6cf990f6e8a10ed917d6ebfaa8fcefcee5251eff150a
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group missiongroup\ai\walkers come back by drop pod.
//    Each arrives where it stood at the start.
//    Then they guard MissionGroup/AI/path:
//    an object, or a group of markers they patrol.
// 2. The vehicles in the group MissionGroup/AI/guards come back without a pod or a ship.
//    Each arrives where it stood at the start.
//    Then each guards the place where it stood at the start.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
//
// The .mis must hold what this script names:
// - the computer vehicle or the group MissionGroup/AI/walkers
//   and what it guards or patrols, MissionGroup/AI/path
// - the computer vehicle or the group MissionGroup\AI\guards\one
//   and what it guards or patrols, MissionGroup\RedBase
// - a trigger with the Script Class northGate
// - a trigger with the Script Class cave

$missionName = "TDM_On_Patrol";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// move the map
$server::HudMapViewOffsetX = -1400;
$server::HudMapViewOffsetY = 2400;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
   marsSounds();

   // the vehicles that come back: group, way, place, orders
   rwn_add("missiongroup\\ai\\walkers", "pod", "", "MissionGroup/AI/path");
   rwn_add("MissionGroup/AI/guards", "normal", "", "");

   // where the computer vehicles go
   order(getObjectId("MissionGroup/AI/walkers"), Guard, "MissionGroup/AI/path");
   order(getObjectId("MissionGroup\\AI\\guards\\one"), Guard, "MissionGroup\\RedBase");
}

// a vehicle enters a trigger of the Script Class northGate: everybody reads this
function northGate::trigger::onEnter(%this, %object)
{
   say(0, 0, "<F2>Somebody is at the north gate.");
}

// a vehicle enters a trigger of the Script Class cave: everybody reads this
function cave::trigger::onEnter(%this, %object)
{
   say(0, 0, "It's dark.");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: what respawnLib.cs still had running stops
   rwn_stop();
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs
   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // this is weird but %destroyer isn't necessarily a vehicle
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // enforce the rules
   if($server::TeamPlay == true)
   {
      if(
         (getTeam(%destroyed) == getTeam(%destroyer)) &&
         (%destroyed != %destroyer)
      )
      {
         antiTeamKill(%destroyer);
      }
   }

   // added by this map: the computer vehicle comes back later
   rwn_onDestroyed(%destroyed);
}
