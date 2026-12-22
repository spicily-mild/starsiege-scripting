// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as mc1.cs in the campaign's own folder, beside mc1.mis.
//
// THIS IS NO FINISHED MISSION. It holds the briefing, the objectives and the fixed functions. Nothing in it
// makes an enemy, gives an order or notices a victory. That is your own code: its place is marked at the
// end of this file. When the player has won, your code calls  win();
//
// The blocks have the form of dun_Starscaper's Post-Prometheus campaign (aa6.cs), the functions that of
// Dynamix's missions (HA0.cs, HA2.cs, HE2.cs).

MissionBriefInfo missionBriefInfo
{
   campaign             = "Dawn Patrol";
   title                = "First Light";
   planet               = *IDSTR_PLANET_DESERT;
   location             = "Tharsis";
   dateOnMissionEnd     = 99999999;
   shortDesc            = "Clear the road.";
   longDescRichText     = "Go to Nav Alpha and clear the road.";
   media                = "";
   successDescRichText  = "The road is open.";
   failDescRichText     = "The road stays closed.";
   nextMission          = "";
   soundVol             = "";
   successWavFile       = "";
   endCinematicRec      = "";
   endCinematicSmk      = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Objective 1";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 2";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective3
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 3";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective4
{
   isPrimary            = false;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 4";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective5
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 5";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective6
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 6";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective7
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 7";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective8
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 8";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective9
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_IGNORE;
   shortTxt             = "Objective 9";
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
   cdAudioCycle("SS3", "Cyberntx");
}

function onSPClientInit()
{
   desertSounds();
}

// Your own code calls this when the player has won. Call it once.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   missionObjective2.status = *IDSTR_OBJ_COMPLETED;
   missionObjective3.status = *IDSTR_OBJ_COMPLETED;
   missionObjective4.status = *IDSTR_OBJ_COMPLETED;
   missionObjective5.status = *IDSTR_OBJ_COMPLETED;
   missionObjective6.status = *IDSTR_OBJ_COMPLETED;
   missionObjective7.status = *IDSTR_OBJ_COMPLETED;
   missionObjective8.status = *IDSTR_OBJ_COMPLETED;
   missionObjective9.status = *IDSTR_OBJ_COMPLETED;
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
