// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Capture the flag map script. Save it as CTF_Watched.cs beside CTF_Watched.mis.
// All CTF's must include 2 or more teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// The .mis must hold what this script names:
// - the computer vehicle or the group MissionGroup/BlueBase/guard
//   and what it guards or patrols, MissionGroup/BlueBase/blueFlag

$missionName = "CTF_Watched";

$maxFlagCount = 8;
$flagValue = 5;
$carrierValue = 2;
$killPoints = 1;
$deathPoints = 1;
$flagTime = 240;

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = true;

   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = false;
}

function onMissionStart()
{
   initGlobalVars();

   // where the computer vehicles go
   order(getObjectId("MissionGroup/BlueBase/guard"), Guard, "MissionGroup/BlueBase/blueFlag");
}
