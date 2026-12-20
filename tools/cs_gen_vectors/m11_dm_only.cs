// Author: cs_gen vectors
// Made with cs_gen.py 1.2 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_Only_Here.cs beside DM_Only_Here.mis.
// All DM's must include DropPointGroup.
// AllowTeamPlay false: deathmatch only (the Create Game menu does not offer it for teams).

$missionName = "DM_Only_Here";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}
