// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_Edited.cs beside TDM_Edited.mis.
// All TDM's must include at least 2 teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// d4b51ef6bfeafb81978e6cf990f6e8a10ed917d6ebfaa8fcefcee5251eff150a
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI/blue come back by drop pod.
//    They arrive at the next free drop point, as players do: see DROP POINTS below.
//    They are a squad, 9 vehicles at most: one leads, the others follow in formation.
//    The leader guards the place where he stood at the start.
// DROP POINTS: this script cannot see whether the .mis has them. Look in the mission editor:
// with teams, MissionGroup/DropPointGroup1 is for Yellow, 2 for Blue, 3 for Red and 4 for Purple. A team without a
// group gets any drop point of the map, the players' too.
// Have as many drop points as vehicles that can come back at once: else some stand on top of each other.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// Give a squad no orders of your own, and put no player's vehicle into its group: the game would drive it for him.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
//
// The .mis must hold what this script names:
// - the computer vehicle or the group MissionGroup/AI/red
//   and what it guards or patrols, MissionGroup/AI/path
// - a trigger with the Script Class myGate

$missionName = "TDM_Edited";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// move the map
$server::HudMapViewOffsetX = 120;
$server::HudMapViewOffsetY = -340;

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
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/blue", "pod", "redrop", "");
   rwn_squad("MissionGroup/AI/blue", "");

   // where the computer vehicles go
   order(getObjectId("MissionGroup/AI/red"), Guard, "MissionGroup/AI/path");
}

// a vehicle enters a trigger of the Script Class myGate: everybody reads this
function myGate::trigger::onEnter(%this, %object)
{
   say(0, 0, "Somebody is here.");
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
