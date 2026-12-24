// FILENAME: TDM_Data_Posts.cs
//
// An example map for dataPostLib.cs. GAME TYPE: hold the post while the data runs, all players together against
// Cybrids, 1 to 8 people.
// Untested: not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; team score, welcome: 2026-12-24
//
// TO INSTALL (the server only; players with the game need no download)
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_Data_Posts.mis.
//   2. Put this file, dataPostLib.cs and rescueLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Red, Blue and Purple.
//
// Everybody is Yellow and starts in the yellow base. There are four posts: a building in each of the map's bases, 1100
// to 1400 m from one to the next.

$missionName = "TDM_Data_Posts";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("rescueLib.cs");
exec("dataPostLib.cs");

$server::HudMapViewOffsetX = -790;     // the middle of the four bases
$server::HudMapViewOffsetY = 600;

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
   cdAudioCycle("SS3", "SS4", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Hold the post, all players together\n\n<F2>MISSION:<F0>  TDM_Data_Posts\n\nYou read which building holds the data, and where it is. Scan it from within " @ $rsc_dataNear @ " m. The data runs for " @ $rsc_dataTime @ " seconds, and somebody must stay near. Cybrids will come. When nobody is near for " @ $rsc_dataGrace @ " seconds, it breaks off.\n\nPOINTS: 1 for a Cybrid, 5 for all who stand near, not shut down, when the data is through.");
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs, with a welcome of this map's own
   player::onAddLog(%this);
   say(%this, 0, "<F1>Welcome to the data posts! Check the Game Info tab for rules and scoring information.");
}

function onMissionStart()
{
   $healRate = 100;                    // the pads, as in DM_Cold_Titan_Night.cs
   $ammoRate = 3;
   $padWaitTime = 45;
   $zenWaitTime = 90;

   rsc_dataPost("MissionGroup/yellowBase/Uplink", "the uplink in the yellow base");
   rsc_dataPost("MissionGroup/purpleBase/House", "the house in the purple base");
   rsc_dataPost("MissionGroup/redBase/trooperhq", "the headquarters in the red base");
   rsc_dataPost("MissionGroup/blueBase/hTitanrefinery1", "the refinery in the blue base");
   rsc_dataStart("MissionGroup/yellowBase/navigationMarker1");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   rsc_stop();
}

function structure::onScan(%this, %object, %string)
{
   // left over from missionStdLib.cs
   say(%object, 0, %string);

   // added by this map
   rsc_dataScan(%this, %object);
}

// missionStdLib.cs's own does nothing.
function structure::onDestroyed(%this, %destroyer)
{
   rsc_dataDestroyed(%this);
}

// The Score column: the points of this game instead of kills and deaths.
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
