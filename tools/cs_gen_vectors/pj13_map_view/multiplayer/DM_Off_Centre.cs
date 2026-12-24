// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_Off_Centre.cs beside DM_Off_Centre.mis.
// All DM's must include DropPointGroup.

$missionName = "DM_Off_Centre";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

// move the map
$server::HudMapViewOffsetX = 3000;
$server::HudMapViewOffsetY = 0;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}
