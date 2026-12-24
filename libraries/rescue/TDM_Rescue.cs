// FILENAME: TDM_Rescue.cs
//
// An example map for rescueLib.cs. GAME TYPE: search and rescue, all players together against Cybrids, 1 to 8 people.
// Untested: not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; team score, welcome: 2026-12-24
//
// TO INSTALL (the server only; players with the game need no download)
//   1. Copy multiplayer\DM_Avalanche.mis, unchanged, to multiplayer\TDM_Rescue.mis.
//   2. Put this file and rescueLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Blue, Red and Purple.
//
// Everybody is Yellow and starts in the yellow base, which has a healing and an ammunition pad. The Hercs lie at drop
// points of the map 800 to 1900 m from there.

$missionName = "TDM_Rescue";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("rescueLib.cs");

$rsc_farthest = 1950;                  // nine of the map's seventeen drop points

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   setGameInfo("<F2>GAME TYPE:<F0>  Search and rescue, all players together\n\n<F2>MISSION:<F0>  TDM_Rescue\n\nFriendly Hercs are down somewhere on the map. You read where the signal comes from. Scan the Herc or come within " @ $rsc_near @ " m: then the clock runs and Cybrids attack. Keep them off until help comes.\n\nPOINTS: 2 for finding, 1 for a Cybrid, 5 for all who stand within " @ $rsc_guard @ " m, not shut down, when help comes.");
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs, with a welcome of this map's own
   player::onAddLog(%this);
   say(%this, 0, "<F1>Welcome to the rescue! Check the Game Info tab for rules and scoring information.");
}

function onMissionStart()
{
   iceSounds();

   rsc_start("MissionGroup/DropPointGroup", "MissionGroup/yellowBase/NavYellow");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   rsc_stop();
}

// The Score column: the points of the rescue instead of kills and deaths.
function getPlayerScore(%player)
{
   return rsc_points(%player);
}

// The team board's Score: the points of its players together.
function getTeamScore(%bit)
{
   %sum = 0;
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %player = playerManager::getPlayerNum(%p);
      if (getTeam(%player) == getTeamNameFromTeamId(%bit))
         %sum = %sum + rsc_points(%player);
   }
   return %sum;
}
