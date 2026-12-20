// Author: cs_gen vectors
// Made with cs_gen.py 1.2 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs CnHStdLib.cs v1.003 (Orogogus, 6/3/00),
// not included with this file. The copy this script was made for has the sha256
// 778d509cccf841fd9b39b68074c37dcf7040780c8fd7adad1d996b313821a3e5
// CnHStdLib.cs says:
// In the .cs file for your map, you must include a line to run this file, i.e.
//
// exec("CnHStdLib.cs");
//
// and also you must specify the paths of the various pad triggers.  These must
// have a script class of Capture, and the path specification should follow
// this format:
//
// That format is the onMissionStart() below: one block for each such trigger.
// Capture and Hold map script. Save it as CnH_Five_Bases.cs beside CnH_Five_Bases.mis.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.

$missionName = "CnH_Five_Bases";

exec("multiplayerStdLib.cs");
exec("CnHStdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
  %capture1 = getObjectId("MissionGroup\\Bases\\Alpha\\trigger");
  %capture1.timeToCapture = 5;
  %capture1.timeCounted = 0;
  %capture1.lastVehicle = 0;
  %capture1.owner = 0;
  %capture1.secondsToHold = 30;
  %capture1.heldFor = 0;
  %capture1.name = "Alpha Base";
  %capture1.points = 20;
  %capture1.zen = 1;
  %capture1.spoils = 3;
  %capture1.spoil[0] = "MissionGroup\\Bases\\Alpha\\T1";
  %capture1.spoil[1] = "MissionGroup\\Bases\\Alpha\\T2";
  %capture1.spoil[2] = "MissionGroup\\Bases\\Alpha\\nav";

  %capture2 = getObjectId("MissionGroup\\B2\\trigger");
  %capture2.timeToCapture = 5;
  %capture2.timeCounted = 0;
  %capture2.lastVehicle = 0;
  %capture2.owner = 0;
  %capture2.secondsToHold = 60;
  %capture2.heldFor = 0;
  %capture2.name = "Bravo Base";
  %capture2.points = 15;
  %capture2.zen = 1;
  %capture2.spoils = 5;
  %capture2.spoil[0] = "MissionGroup\\B2\\T1";
  %capture2.spoil[1] = "MissionGroup\\B2\\T2";
  %capture2.spoil[2] = "MissionGroup\\B2\\T3";
  %capture2.spoil[3] = "MissionGroup\\B2\\T4";
  %capture2.spoil[4] = "MissionGroup\\B2\\nav";

  %capture3 = getObjectId("MissionGroup\\Bases\\OmegaTrigger");
  %capture3.timeToCapture = 5;
  %capture3.timeCounted = 0;
  %capture3.lastVehicle = 0;
  %capture3.owner = 0;
  %capture3.secondsToHold = 1;
  %capture3.heldFor = 0;
  %capture3.name = "Omega Base";
  %capture3.points = 0;
  %capture3.zen = 1;
  %capture3.spoils = 0;

  temperateSounds();
  stormSounds();
  windSounds();
}

function onMissionLoad()
{
   cdAudioCycle("CloudBurst", "Newtech", "Mechsoul");
}
