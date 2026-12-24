// FILENAME: addonsServer.cs
//
// Runs add-ons on every map of a dedicated server, the stock ones and other people's, without changing a map.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players download nothing)
//   1. Put this file, addonsLib.cs and the add-ons (addonPractice.cs, addonStreaks.cs) in the folder multiplayer\.
//   2. In ado_serverLoad() below, keep one line for each add-on you want and put // before the others.
//   3. Make a copy of your server file, for example Server_TDM.cs as Server_TDM_Addons.cs, and write as its last line
//         exec("addonsServer.cs");
//   4. Start the server with the copy.
// TO UNDO: start the server with your old server file. Nothing else was changed.
//
// WHAT WORKS ON WHICH MAP
//   Joined, left, dropped in, map loaded, mission start and end: on every map.
//   Who destroyed whom: on every map whose vehicle::onDestroyed() calls vehicle::onDestroyedLog(), as the stock
//   libraries do: every stock map but Starsiege_Football, and about 960 of the 1380 maps we looked through.
//   Elsewhere only a player's own loss is seen, up to 2 seconds late, with no destroyer, and nothing of computer
//   vehicles.
//   What an add-on says at a mission's end (the longest row) comes when the next map begins to load, unless the map
//   itself calls ado_onEnd().
//   A map that loads addonsLib.cs itself keeps its own add-ons; the list below is not used there.
//
// Do not use it with a mod that has a loadMission() of its own (InstantAI, for one): only one of the two can be in
// effect. For a hosted game (Create Game) use a map of your own, DM_Addons.cs.

// Runs at the end of every map load.
function ado_serverLoad()
{
   exec("addonsLib.cs");

   // the add-ons
   exec("addonPractice.cs");
   exec("addonStreaks.cs");

   // settings that differ from the add-ons' files go here, for example
   // $ado_practiceOn = false;
   // or only on maps with matchReadyLib.cs or matchRoundsLib.cs, where shutting down means "ready":
   // if ($mtm_readyFor == $server::Mission || $mtm_roundFor == $server::Mission) $ado_practiceOn = false;

   ado_onLoad();
   ado_watch();
}

function loadMission(%mission)
{
   // added by addonsServer.cs
   ado_serverEnd();

   // left over from stdlib.cs (1.004)
   deleteObject("MissionGroup");
   deleteObject("MissionCleanup");
   purgeDebris();
   resetPlayerManager();
   setGameInfo("");

   $server::MissionFileName = %mission @ ".mis";

   $server::Mission = %mission;
   flushPilots();
   flushDustManager();
   deleteFunctions("*::vehicle::*");
   deleteFunctions("vehicle::*");
   deleteFunctions("*::structure::*");
   deleteFunctions("structure::*");
   deleteFunctions("*::turret::*");
   deleteFunctions("turret::*");
   deleteFunctions("*::trigger::*");
   deleteFunctions("trigger::*");
   deleteFunctions("onSPClientInit");

   if ($CmdLineServer)
   {
      resetSimTimer();
      flushConsoleScheduler();
   }

   exec("missionStdLib.cs");
   $server::HudMapViewOffsetX = 0;
   $server::HudMapViewOffsetY = 0;
   if ($version != "V 001.000r")        // the one change: retail 1.000's stdlib.cs does not have the next line
      setAllowedItems();
   exec(strcat(%mission, ".cs"));
   loadMissionSoundVolume();
   setHudMapViewOffset($server::HudMapViewOffsetX, $server::HudMapViewOffsetY);
   loadObject("MissionGroup", $server::MissionFileName);
   newObject("MissionCleanup", "SimSet");
   onMissionPreLoad();
   preLoadExplosionTables();
   preLoad();
   resetGhostManager();

   serverResetScores();
   initScoreBoard();
   onMissionLoad();
   $ME::Loaded = false;

   // added by addonsServer.cs, at the place where InstantAI has its line: after everything the map defines
   if (!$ado_here)
      ado_serverLoad();
}

// Before the old map is taken away: many maps have an onMissionEnd() of their own, so none is counted on.
function ado_serverEnd()
{
   $ado_here = false;
   $ado_clock = getSimTime();           // for ado_watch()
   if ($ado_isLoaded)
      ado_onEnd();
}
