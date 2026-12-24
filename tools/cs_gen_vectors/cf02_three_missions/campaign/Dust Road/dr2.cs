// Author: me
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as dr2.cs in the campaign's own folder, beside dr2.mis.
//
// THIS IS NO FINISHED MISSION. It holds the briefing, the objectives and the fixed functions. Nothing in it
// makes an enemy, gives an order or notices a victory. That is your own code: its place is marked at the
// end of this file. When the player has won, your code calls  win();
// The mission is lost when the player goes too far away: leftArea().
//
// The blocks have the form of dun_Starscaper's Post-Prometheus campaign (aa6.cs), the functions that of
// Dynamix's missions (HA0.cs, HA2.cs, HE2.cs).

MissionBriefInfo missionBriefInfo
{
   campaign             = "Dust Road";
   title                = "The Convoy";
   planet               = *IDSTR_PLANET_MARS;
   location             = "Tharsis";
   dateOnMissionEnd     = 28300205;
   shortDesc            = "Bring the convoy through.";
   longDescRichText     = "Three trucks must reach Nav Bravo.";
   media                = "";
   successDescRichText  = "The trucks are through.";
   failDescRichText     = "The trucks are lost.";
   nextMission          = "dr3";
   soundVol             = "";
   successWavFile       = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Protect the trucks";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary            = false;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Lose no truck at all";
   longTxt              = "";
   bmpName              = "";
};

function player::onAdd(%this)
{
   $playerNum = %this;
}

function vehicle::onAdd(%this)
{
   if(playerManager::vehicleIdToPlayerNum(%this) == $playerNum)
   {
      $playerId = %this;
   }
}

function onMissionStart()
{
   flushConsoleScheduler();     // stops the repeating checks of the mission before
   cdAudioCycle("SS4");
}

function onSPClientInit()
{
   marsSounds();
   checkBoundary(leave, $playerId, "MissionGroup/NavPoints/NavBravo", 3800, leavingArea);
   checkBoundary(leave, $playerId, "MissionGroup/NavPoints/NavBravo", 4200, leftArea);
}

function leavingArea()
{
   if($playerId.leavingArea != True)
   {
      $playerId.leavingArea = True;
      Say(0, 9999, *IDSTR_GEN_TCM1, "GEN_TCM01.wav");
   }
}

function leftArea()
{
   if($playerId.leftArea != True)
   {
      $playerId.leftArea = True;
      Say(0, 9999, *IDSTR_GEN_TCM2, "GEN_TCM02.wav");
      forceToDebrief(*IDSTR_MISSION_FAILED);
   }
}

// Your own code calls this when the player has won. Call it once.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   missionObjective2.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 3.0);
}

//------------------------------------------------------------------------------
// YOUR OWN CODE STARTS HERE
//
// What may stand here, as in the missions of Dynamix and dun_Starscaper:
//   your own functions: vehicles, orders, talk, checks
//   function vehicle::onDestroyed(%this, %who): the game calls it when a vehicle is destroyed
//   function trigger::onEnter(%this, %object): the game calls it when something enters a trigger
//   your own Pilot blocks and newFormation() lines
//
// The start: add a line to onSPClientInit() above that calls your own set-up function.
// Won:  win();
// Lost: set a primary objective to *IDSTR_OBJ_FAILED, then forceToDebrief();
// Do not write a function again that stands above: the game keeps only the last one.
//
// What this file has set for you:
//   $playerNum      the player's number
//   $playerId       the player's vehicle
//   missionObjective1.status    how an objective stands: *IDSTR_OBJ_ACTIVE, *IDSTR_OBJ_COMPLETED,
//                               *IDSTR_OBJ_FAILED or *IDSTR_OBJ_IGNORE
//------------------------------------------------------------------------------
