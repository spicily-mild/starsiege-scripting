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
// The mission is lost when the player goes too far away: leftArea().
//
// The blocks have the form of dun_Starscaper's Post-Prometheus campaign (aa6.cs), the functions that of
// Dynamix's missions (HA0.cs, HA2.cs, HE2.cs).

MissionBriefInfo missionBriefInfo
{
   campaign             = "Dawn Patrol";
   title                = "First Light";
   planet               = *IDSTR_PLANET_TEMPERATE;
   location             = "Tharsis";
   dateOnMissionEnd     = 28300110;
   shortDesc            = "Clear the road.";
   longDescRichText     = "Go to Nav Alpha and clear the road.";
   media                = "mc1_brief.bmp";
   successDescRichText  = "The road is open.";
   failDescRichText     = "The road stays closed.";
   nextMission          = "a_mission_with_31_letters_as_na";
   scrambleNextMission  = true;
   soundVol             = "mc1.vol";
   successWavFile       = "mc1_won.wav";
   endCinematicRec      = "cin_mc2.rec";
   endCinematicSmk      = "cin_mc2.smk";
};

MissionBriefObjective missionObjective1
{
   isPrimary            = true;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Clear the road";
   longTxt              = "";
   bmpName              = "mc1_obj1.bmp";
};

MissionBriefObjective missionObjective2
{
   isPrimary            = false;
   status               = *IDSTR_OBJ_ACTIVE;
   shortTxt             = "Look around";
   longTxt              = "";
   bmpName              = "MC1_OBJ1.BMP";
};

DropPoint dropPoint1
{
   name = "MissionGroup\\DropPointGroup1\\north";
   desc = "North End";
};

DropPoint dropPoint2
{
   name = "MissionGroup/NavPoints/NavAlpha";
   desc = "Nav Alpha";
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
   temperateSounds();
   checkBoundary(leave, $playerId, "MissionGroup/NavPoints/NavAlpha", 3800, leavingArea);
   checkBoundary(leave, $playerId, "MissionGroup/NavPoints/NavAlpha", 4200, leftArea);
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

function doInventory()
{
   campaignInfo.techlevel=10;
   inventoryVehicleAdjust(temperate, 1, 1); //Terran Apocalypse
}

// Your own code calls this when the player has won. Call it once: each call gives the rewards again.
function win()
{
   missionObjective1.status = *IDSTR_OBJ_COMPLETED;
   missionObjective2.status = *IDSTR_OBJ_COMPLETED;
   doInventory();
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
//   $client::DropPointName      the path of the drop point the player chose (the game sets it)
//   missionObjective1.status    how an objective stands: *IDSTR_OBJ_ACTIVE, *IDSTR_OBJ_COMPLETED,
//                               *IDSTR_OBJ_FAILED or *IDSTR_OBJ_IGNORE
//------------------------------------------------------------------------------
