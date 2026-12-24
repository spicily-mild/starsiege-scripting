// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as mc1.cs in the campaign's own folder, beside mc1.mis.
//
// NOT YET RUN IN THE GAME. It holds the briefing, the objectives and the fixed functions. And this:
//   objective 1 is completed when every vehicle in MissionGroup/Raiders is destroyed (their Script Class: Raiders)
//   the mission is won when the last primary objective is completed in this way
//
// DO NOT WRITE INTO THIS FILE: the tool writes it anew each time.
// For code of your own, write "own_code": true for this mission. The code then goes into mc1_code.cs.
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
   shortTxt             = "Destroy the raiders";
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
   marsSounds();
}

function Raiders::vehicle::onDestroyed(%this, %who)
{
   if(isGroupDestroyed("MissionGroup/Raiders") && missionObjective1.status == *IDSTR_OBJ_ACTIVE)
   {
      missionObjective1.status = *IDSTR_OBJ_COMPLETED;
      if(missionObjStatus() == ALL_COMPLETED)
         schedule("forceToDebrief();", 3.0);
   }
}

// Nothing in this file calls this. Typed into the console of the game, it ends the mission as won.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 3.0);
}
