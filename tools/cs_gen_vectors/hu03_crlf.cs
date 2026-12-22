// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Hunter map script. Save it as HUNT_Blue_Purple.cs beside HUNT_Blue_Purple.mis.
// Needs HunterStdLib.cs (dun_Starscaper, 08/13/2005),
// not included with this file. The copy this script was made for has the sha256
// da56ce2d85a61dd716d8aade46b73ebf64092300521089b6d30536816ab2625a
// (HunterStdLib.cs names no version in its own text.)
// HunterStdLib.cs runs exec("trigonometryStdLib.cs"): TrigonometryStdLib.cs version 2.1
// (Com. Sentinal [M.I.B.]), not included either. The copy this script was made for has the sha256
// 0d7311fdaef8881431694099133cdd29d031b9fd581e26c811bdbb526dd329b2
// A dedicated server does not run setDefaultMissionOptions(): its config's $server::TeamPlay
// picks Hunter (FALSE) or Team Hunter (TRUE: set these teams in the config too).
// HunterStdLib.cs says:
//$GreedEnabled and $HoardEnabled are for map-specific settings
//To override these and establish a server-wide rule, set
//$server::GreedMode and $server::HoardMode.
// HunterStdLib.cs says:
//Requirements for map design
//There must be a group located in MissionGroup called "Templates".
//    It must contain a 2x2x5 trigger called "Contact" with script class "flag"
//    It must contain a flag of each color called "[Color]Flag"
//    It must contain a nav point called "navYard" with label "King's Area"
//    It must contain a nav point called "navHoard" with label "Convoy"
//There must be a collisionless visual effect (such as the teleport filler) called "Nexus/NexusBeam" in MissionGroup
//There must be a small trigger with script class "nexus" centered on MissionGroup/Nexus/NexusBeam.
//There must be a nav point called "Nexus/navNexus" with label "Nav Alpha" centered on MissionGroup/Nexus/NexusBeam.
//There must be a 400x400x400 SPHERICAL trigger with script class "camper" and contact rate 1 centered on MissionGroup/Nexus/NexusBeam

$missionName = "HUNT_Blue_Purple";

$GreedEnabled = false;      //Whether game run under greed mode
$HoardEnabled = false;      //Whether game run under hoard mode

exec("multiplayerStdLib.cs");
exec("HunterStdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   // what can the client choose for a team
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = true;

   // what can the server admin choose for available teams
   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = false;
}

function onMissionLoad()
{
   titanSounds();
   cdAudioCycle("Purge", "Cyberntx", "Yougot");
}
