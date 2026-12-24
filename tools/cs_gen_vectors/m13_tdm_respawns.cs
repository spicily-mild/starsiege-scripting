// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_They_Return.cs beside TDM_They_Return.mis.
// All TDM's must include at least 2 teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 43ca8a2da7a9da5abffb0a960a653679a5f183b99133ba91d5a9c261ed5a5abc
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI/walkers come back without a pod or a ship.
//    Each arrives where it stood at the start.
//    Then each guards the place where it stood at the start.
// 2. The vehicles in the group MissionGroup/AI/droppers come back by drop pod.
//    They arrive at MissionGroup/AI/podMarkers:
//    a marker, or a group of markers (one is taken at random).
//    Then they guard MissionGroup/AI/path 1:
//    an object, or a group of markers they patrol.
// 3. The vehicles in the group MissionGroup/AI/riders come back by dropship.
//    It lands at MissionGroup/AI/landing:
//    a marker (or a group of markers, one is taken at random) with open ground for 100 m round it.
//    Then each guards the place where it stood at the start.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// This script gives them no order at the start: only those that come back get one.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
// A ship carries 6 at most: give a group that comes by ship at least as many vehicles.
// Nobody gets out of a ship that is shot down.
// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that
// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).
//
// Where a player drops in, a fireball comes down from the sky too. It leaves nothing on the ground.

$missionName = "TDM_They_Return";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// Settings of respawnLib.cs that this map changes
$rwn_wait = 90;
$rwn_podHeight = 2000;
$rwn_podSound = true;
$rwn_shipLoad = 6;
$rwn_shipLongest = 0;
$rwn_shipHover = 30;
$rwn_shipLost = "next_ship";
$rwn_shipJumper = 0;
$rwn_human = 132;
$rwn_cybrid = 111;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;

   $server::disableTeamRed = true;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = false;
}

function onMissionStart()
{
   titanSounds();

   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/walkers", "normal", "", "");
   rwn_add("MissionGroup/AI/droppers", "pod", "MissionGroup/AI/podMarkers", "MissionGroup/AI/path 1");
   rwn_add("MissionGroup/AI/riders", "ship", "MissionGroup/AI/landing", "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: what respawnLib.cs still had running stops
   rwn_stop();
}

function vehicle::onAdd(%this)
{
   // left over from DMstdLib.cs
   if($server::TeamPlay != true)
   {
      // see if it is a player
      %player = playerManager::vehicleIdToPlayerNum(%this);
      if(%player == 0)  // that's the server
         return;

      // so it's a player

      // shouldn't have to do this, but oh well
      setTeam(%this, *IDSTR_TEAM_RED);
   }

   // added by this map: a fireball where a player drops in
   rwn_playerPod(%this);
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
