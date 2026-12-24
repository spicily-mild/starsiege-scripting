// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Capture and Hold on WAR_Martian_Standoff, a map that came with the game and was not made for this mode.
// Not yet run in the game: the way it uses the map's own pads is new.
//
// Needs CnHStdLib.cs v1.003 (Orogogus, 6/3/00),
// not included with this file. The copy this script was made for has the sha256
// 778d509cccf841fd9b39b68074c37dcf7040780c8fd7adad1d996b313821a3e5
//
// HOW TO USE IT
// 1. In the game's multiplayer folder, make a copy of WAR_Martian_Standoff.mis. Name the copy CnH_Standoff.mis.
//    Do not change it. If a file of that name is there already, keep it, and give the spec another mission_name.
// 2. This file is its script. Save it as CnH_Standoff.cs in the same folder. CnHStdLib.cs goes there too.
// The first team with the points of $server::PointLimit wins. Without that line, below, nobody does.
// A dedicated server reads team play and the teams only once, at its start. Write this into its server file,
// without the two slashes in front:
//      $server::TeamPlay = TRUE;
//      $server::AllowTeamRed = TRUE;
//      $server::AllowTeamYellow = TRUE;
//      $server::AllowTeamBlue = FALSE;
//      $server::AllowTeamPurple = FALSE;
//      $server::PointLimit = 500;
// Players need no new file, as the ground of the map came with the game. So say two readmes of other maps; it was
// not tried.

$missionName = "CnH_Standoff";

exec("multiplayerStdLib.cs");
exec("CnHStdLib.cs");

// The pads that are bases. The stock lines stay, so each goes on working as a pad. The last line hands over to
// CnHStdLib.cs

// the Yellow Depot
function YellowAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
   Capture::trigger::onEnter(%this, %object);
}
function YellowAmmo::trigger::onLeave(%this, %object)
{
   Zen::onLeave(%this, %object);
   Capture::trigger::onLeave(%this, %object);
}

// the Red Depot
function RedAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
   Capture::trigger::onEnter(%this, %object);
}
function RedAmmo::trigger::onLeave(%this, %object)
{
   Capture::trigger::onLeave(%this, %object);
}

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = false;

   $server::disableTeamRed = false;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
  %capture1 = getObjectId("MissionGroup\\Triggers\\YellowAmmo");
  %capture1.timeToCapture = 5;
  %capture1.timeCounted = 0;
  %capture1.lastVehicle = 0;
  %capture1.owner = 0;
  %capture1.secondsToHold = 60;
  %capture1.heldFor = 0;
  %capture1.name = "the Yellow Depot";
  %capture1.points = 10;
  %capture1.zen = 0;
  %capture1.spoils = 0;

  %capture2 = getObjectId("MissionGroup\\Triggers\\RedAmmo");
  %capture2.timeToCapture = 5;
  %capture2.timeCounted = 0;
  %capture2.lastVehicle = 0;
  %capture2.owner = 0;
  %capture2.secondsToHold = 60;
  %capture2.heldFor = 0;
  %capture2.name = "the Red Depot";
  %capture2.points = 10;
  %capture2.zen = 0;
  %capture2.spoils = 0;

  marsSounds();
  windSounds();
}

function onMissionLoad()
{
   cdAudioCycle("Purge", "Watching", "Mechsoul");
}
