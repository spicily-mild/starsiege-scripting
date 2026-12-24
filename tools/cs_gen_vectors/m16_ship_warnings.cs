// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_Either_Way.cs beside TDM_Either_Way.mis.
// All TDM's must include at least 2 teams.
// AllowDeathmatch true: a host may also start it as a deathmatch, which drops at
// MissionGroup\DropPointGroup: the .mis needs that group beside the teams' groups.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// d4b51ef6bfeafb81978e6cf990f6e8a10ed917d6ebfaa8fcefcee5251eff150a
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI/red come back by dropship.
//    It lands where the first one destroyed had stood.
//    Then they guard missiongroup\ai\red\path:
//    an object, or a group of markers they patrol.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// This script gives them no order at the start: only those that come back get one.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
// A ship carries 4 at most: give a group that comes by ship at least as many vehicles.
// One of those aboard jumps out of a ship that is shot down high in the air. He lands and goes to his post.
// Who does not get out is lost until the map is loaded again, also when all players have left the server.
// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that
// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).

$missionName = "TDM_Either_Way";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// Settings of respawnLib.cs that this map changes
$rwn_wait = 45;
$rwn_podHeight = 100;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/red", "ship", "", "missiongroup\\ai\\red\\path");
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
