// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_Five_Tracks.cs beside TDM_Five_Tracks.mis.
// All TDM's must include at least 2 teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.

$missionName = "TDM_Five_Tracks";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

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

function onMissionLoad()
{
   cdAudioCycle("Cyberntx", "SS1", "Newtech", "Yougot", "Mechsoul");
}
