// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_Ships_Only.cs beside TDM_Ships_Only.mis.
// All TDM's must include at least 2 teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 43ca8a2da7a9da5abffb0a960a653679a5f183b99133ba91d5a9c261ed5a5abc
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI/red come back by dropship.
//    It lands at MissionGroup/AI/landing:
//    a marker (or a group of markers, one is taken at random) with open ground for 100 m round it.
//    Then each guards the place where it stood at the start.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// This script gives them no order at the start: only those that come back get one.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
// A ship carries 4 at most: give a group that comes by ship at least as many vehicles.
// One of those aboard jumps out of a ship that is shot down high in the air. He lands and goes to his post.
// Who does not get out is lost until the map is loaded again, also when all players have left the server.
// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that
// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).

$missionName = "TDM_Ships_Only";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// Settings of respawnLib.cs that this map changes
$rwn_wait = 45;
$rwn_podSound = true;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/red", "ship", "MissionGroup/AI/landing", "");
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
