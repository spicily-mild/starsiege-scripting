// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_Whispers.cs beside DM_Whispers.mis.
// All DM's must include DropPointGroup.
//
// The .mis must hold what this script names:
// - a trigger with the Script Class _pit

$missionName = "DM_Whispers";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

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

// a vehicle enters a trigger of the Script Class _pit: everybody reads this
function _pit::trigger::onEnter(%this, %object)
{
   say(0, 0, "A step too far.");
}
