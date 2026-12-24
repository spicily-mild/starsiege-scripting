// Author: me
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as fl2.cs in the campaign's own folder, beside fl2.mis.
//
// NOT YET RUN IN THE GAME. It holds the briefing, the objectives and the fixed functions. And this:
//   the player is shown the way to MissionGroup/NavAlpha
// Nothing in this file completes objective 1.
//
// DO NOT WRITE INTO THIS FILE: the tool writes it anew each time.
// Your own code goes into fl2_code.cs, in the same folder. This file loads it with its last line, and
// onSPClientInit() calls your function init() when the mission is ready. When the player has won, your code
// calls  win();
//
// The blocks have the form of dun_Starscaper's Post-Prometheus campaign (aa6.cs), the functions that of
// Dynamix's missions (HA0.cs, HA2.cs, HE2.cs).

MissionBriefInfo missionBriefInfo
{
   campaign             = "Dawn Patrol";
   title                = "The Depot";
   planet               = *IDSTR_PLANET_MARS;
   location             = "Tharsis";
   dateOnMissionEnd     = 99999999;
   shortDesc            = "Reach the depot.";
   longDescRichText     = "Go to Nav Alpha and hold it until the trucks come.";
   media                = "";
   successDescRichText  = "The depot is ours.";
   failDescRichText     = "The trucks never came.";
   nextMission          = "";
   soundVol             = "";
   successWavFile       = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Hold Nav Alpha";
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
   cdAudioCycle("SS3");
}

function onSPClientInit()
{
   marsSounds();
   schedule("setNavMarker(\"MissionGroup/NavAlpha\", true, -1);", 2.0);
   init();
}

// Your own code calls this when the player has won. Call it once.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 3.0);
}

// Your own code. It is read last: a function in it replaces one of the same name above.
exec("fl2_code.cs");
