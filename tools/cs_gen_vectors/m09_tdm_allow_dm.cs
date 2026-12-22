// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as DM_Either_Way.cs beside DM_Either_Way.mis.
// All TDM's must include at least 2 teams.
// AllowDeathmatch true: a host may also start it as a deathmatch, which drops at
// MissionGroup\DropPointGroup: the .mis needs that group beside the teams' groups.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.

$missionName = "DM_Either_Way";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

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
