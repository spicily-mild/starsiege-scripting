// FILENAME: DM_Periods.cs
//
// An example map for periodsLib.cs, for a game of your own (the Create Game screen). GAME TYPE: deathmatch.
// Each time the map is loaded again, the war is one period further. On a dedicated server use Server_Periods.cs instead:
// there no map has to be changed.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need nothing)
//   1. Copy multiplayer\DM_Avalanche.mis, unchanged, to multiplayer\DM_Periods.mis.
//   2. Put this file and periodsLib.cs in multiplayer\.
// The .mis is by Chupie Doll & Youth in Asia.

$missionName = "DM_Periods";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("periodsLib.cs");

// your own settings go here, for example  $prd_maps = 2;

// The periods are for this map only. Create Game runs this file when you pick the map, before the map has a name.
if ($prd_map == "")
   $prd_map = $missionName;

// Only for retail 1.000, whose loadMission() does not call it. 1.004 has called it before it runs this file.
if ($version == "V 001.000r")
   setAllowedItems();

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

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch\n\n<F2>MISSION:<F0>  DM_Periods\n\n<F2>THE WAR:<F0>  " @ $prd_info @ "\n\nEach time this map begins again, the war is one period further, and more vehicles, weapons and parts are allowed. After the last period it starts anew.\n\nThe list in your vehicle lab is from the moment you joined. To see what is new, leave the server and join again.");
}

function onMissionStart()
{
   iceSounds();
}
