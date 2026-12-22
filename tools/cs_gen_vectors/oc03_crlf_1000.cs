// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs ovcStdlib.cs 1.0.1 (dolf),
// not included with this file. The copy this script was made for has the sha256
// 31b694bf5bdd22e476332bf32af6d16c40dcb6973c086cddd4a4ab4a68b00c1b
// (ovcStdlib.cs names no date in its own text.)
//
// Overrun Convoy map script. Save it beside the map's .mis, under the same name.
// A dedicated server keeps its config's TeamPlay and teams: set TeamPlay TRUE with Yellow and Blue there.
// ovcStdlib.cs says:
// create the drop group DropPointGroup2 near the pad and start nav
// (This tool: the players are yellow, whose group is DropPointGroup1. Use that name, not DropPointGroup2.)
// create a zen pad and trigger, name them:
// trigger ->  $OVCtriggerText = "MissionGroup/Starter";
// zenpad ->   $OVCzenPadText  = "MissionGroup/StarterPad";
// Create a nav point for the start and the end
//  start nav point -> $StartNavText = "MissionGroup/startNavPoint";
//  end nav Point   -> $endNav = "MissionGroup/endNavPoint";
// Create the 4 paths the convoy would take
//   $transportPath1  = "MissionGroup/TankPath1" ;
//   $transportPath2  = "MissionGroup/TankPath2" ;
//   $transportPath3  = "MissionGroup/TankPath3" ;
//   $transportPath4  = "MissionGroup/TankPath4" ;

$missionName = "Cybrid Setback";

$rock1 = "xMarsrock1.DTS";
$numRocks = 1;

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("ovcStdlib.cs");

// extra AI, more than the ratio
$extraAI = 5;

function onMissionStart()
{
   titanSounds();
   OCVonMissionStart();
}

function onMissionLoad()
{
   cdAudioCycle("SS3");

// AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 3;
   $OVconvoyTech = 3;

   OVConMissionLoad();
}
