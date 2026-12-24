// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as all1.cs in the campaign's own folder, beside all1.mis.
//
// NOT YET RUN IN THE GAME. It holds the briefing, the objectives and the fixed functions. And this:
//   objective 1 is completed when every vehicle in MissionGroup/Raiders is destroyed (their Script Class: Raiders)
//   objective 2 is completed when every vehicle in MissionGroup/2nd is destroyed (their Script Class: Second)
//   the mission is won when the last primary objective is completed in this way
//   the vehicles in MissionGroup/2nd go along MissionGroup/air
//   the player is shown the way to MissionGroup/n1
// Nothing in this file completes objective 3.
//
// DO NOT WRITE INTO THIS FILE: the tool writes it anew each time.
// For code of your own, write "own_code": true for this mission. The code then goes into all1_code.cs.
// The mission is lost when the player goes too far away: leftArea().
//
// The blocks have the form of dun_Starscaper's Post-Prometheus campaign (aa6.cs), the functions that of
// Dynamix's missions (HA0.cs, HA2.cs, HE2.cs).

MissionBriefInfo missionBriefInfo
{
   campaign             = "Dawn Patrol";
   title                = "First Light";
   planet               = *IDSTR_PLANET_MARS;
   location             = "Tharsis";
   dateOnMissionEnd     = 28300110;
   shortDesc            = "Clear the road.";
   longDescRichText     = "Go to Nav Alpha and clear the road.";
   media                = "";
   successDescRichText  = "The road is open.";
   failDescRichText     = "The road stays closed.";
   nextMission          = "";
   soundVol             = "";
   successWavFile       = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "a";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary            = false;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "b";
   longTxt              = "";
   bmpName              = "";
};

MissionBriefObjective missionObjective3
{
   isPrimary            = false;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "c";
   longTxt              = "";
   bmpName              = "";
};

DropPoint dropPoint1
{
   name = "MissionGroup/start";
   desc = "Here";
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
   marsSounds();
   checkBoundary(leave, $playerId, "MissionGroup/air/marker2", 3000, leavingArea);
   checkBoundary(leave, $playerId, "MissionGroup/air/marker2", 3500, leftArea);
   schedule("setNavMarker(\"MissionGroup/n1\", true, -1);", 2.0);
   order("MissionGroup/2nd", Guard, "MissionGroup/air");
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

function Raiders::vehicle::onDestroyed(%this, %who)
{
   if(isGroupDestroyed("MissionGroup/Raiders") && missionObjective1.status == *IDSTR_OBJ_ACTIVE)
   {
      missionObjective1.status = *IDSTR_OBJ_COMPLETED;
      if(missionObjStatus() == ALL_COMPLETED)
      {
         doInventory();
         schedule("forceToDebrief();", 3.0);
      }
   }
}

function Second::vehicle::onDestroyed(%this, %who)
{
   if(isGroupDestroyed("MissionGroup/2nd") && missionObjective2.status == *IDSTR_OBJ_ACTIVE)
   {
      missionObjective2.status = *IDSTR_OBJ_COMPLETED;
   }
}

function doInventory()
{
   campaignInfo.techlevel=4;
}

// Nothing in this file calls this. Typed into the console of the game, it ends the mission as won.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   missionObjective2.status = *IDSTR_OBJ_COMPLETED;
   missionObjective3.status = *IDSTR_OBJ_COMPLETED;
   doInventory();
   schedule("forceToDebrief();", 3.0);
}
