// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A mission of a campaign. Save it as om1.cs in the campaign's own folder, beside om1.mis.
//
// NOT YET RUN IN THE GAME. It holds the briefing, the objectives and the fixed functions. And this:
//   the player is shown the way to MissionGroup\Nav\A
// Nothing in this file completes objective 1.
//
// DO NOT WRITE INTO THIS FILE: the tool writes it anew each time.
// For code of your own, write "own_code": true for this mission. The code then goes into om1_code.cs.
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
   nextMission          = "om2";
   soundVol             = "";
   successWavFile       = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Clear the road";
   longTxt              = "";
   bmpName              = "";
};

DropPoint dropPoint1
{
   name = "MissionGroup/north";
   desc = "North";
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
   checkBoundary(leave, $playerId, "MissionGroup/Nav/B", 3000, leavingArea);
   checkBoundary(leave, $playerId, "MissionGroup/Nav/B", 3500, leftArea);
   schedule("setNavMarker(\"MissionGroup\\\\Nav\\\\A\", true, -1);", 2.0);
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

// Nothing in this file calls this. Typed into the console of the game, it ends the mission as won.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   schedule("forceToDebrief();", 3.0);
}
