// FILENAME: cpx3.cs
//
// "Silent Guns", mission 3 of 3: The Base. An example for campaignExtrasLib.cs, on a copy of the stock HA4.mis.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; the hall, a direction: 2026-12-24
//
// WHAT HAPPENS: four hangars must fall, and the meeting hall with the townspeople must not be shot at.
// WHAT IT REMEMBERS:
//   carriers (cpx2)   each one destroyed: two of the four turrets have no power
//   codes (cpx1)      the patrol of three never comes
//   unseen (cpx1)     another text in the briefing
//
// The places and the vehicles are HA4.mis's; the orders are those of Dynamix's HA4.cs, without its story.

exec("campaignExtrasLib.cs");

$cpx_reportGoal = 3;

// ---- what the missions before have left ----
$cpx3_dark = 2 * cpx_recall("carriers", 0);
$cpx3_codes = cpx_recall("codes", 0);

if (cpx_recall("unseen", 0) == 1 && $cpx3_dark == 0)
   $cpx3_brief = "Their convoy came through. All four guns that guard the base are working.";
else if (cpx_recall("unseen", 0) == 1)
   $cpx3_brief = "You met their convoy on the road. Of the four guns that guard the base, " @ $cpx3_dark @ " have no power now.";
else
   $cpx3_brief = "They noticed you at the landing pad and brought the power cells in that same night. All four guns are working.";
if ($cpx3_codes == 1)
   $cpx3_brief = $cpx3_brief @ "\n\nWith the codes you copied we have sent their eastern patrol home. It will not come.";
else
   $cpx3_brief = $cpx3_brief @ "\n\nA patrol of three stands north-east of the base. It will come when the first hangar falls.";
$cpx3_brief = $cpx3_brief @ "\n\nDestroy the four hangars. The people of the town are in the meeting hall between the northern ones. Do not hit it.";

MissionBriefInfo missionData
{
   campaign = "Silent Guns";
   title = "The Base";
   planet = *IDSTR_PLANET_MARS;
   location = "Imperial base";
   dateOnMissionEnd = 99999999;        // the last mission, as in the stock campaign
   shortDesc = "Destroy the four hangars.";
   longDescRichText = $cpx3_brief;
   media = "";
   successDescRichText = "The hangars are gone. The base is of no use to them any more.";
   failDescRichText = "The base still stands.";
   nextMission = "";
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Destroy the four hangars";
   longTxt = "They stand in the base at Nav Bravo.";
   bmpName = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Do not fire on the meeting hall";
   longTxt = "The townspeople are in it. You are warned twice.";
   bmpName = "";
};

MissionBriefObjective missionObjective3
{
   isPrimary = false;
   status = *IDSTR_OBJ_IGNORE;         // the report's line: the library writes it at the end
   shortTxt = "Report";
   longTxt = "What you and your squad did: filled in at the end.";
   bmpName = "";
};

function player::onAdd(%this)
{
   $playerNum = %this;
}

function onMissionStart()
{
   newFormation("cpx3_wedge", 0,0,0, -20,-20,0, 20,-20,0);
   cdAudioCycle(Gnash, Terror, ss1);
}

function onSPClientInit()
{
   setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);
   setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);
   marsSounds();
   windSounds();

   cpx_start($playerNum);
   cpx_goal("hangars", 1, "must");
   cpx_goal("hall", 2, "must");
   cpx_protect("MissionGroup/base/hMeethall1", "hall");

   $cpx3_down = 0;

   // what has no part in this story stays asleep, as at the start of HA4.cs
   order("MissionGroup/vehicles/rebels/tacCom1", ShutDown, true);
   order("MissionGroup/vehicles/rebels/Artillery", ShutDown, true);
   order("MissionGroup/vehicles/imperials/droneGroup", ShutDown, true);

   // the guns without power (WAR_Martian_Standoff.cs shuts a turret down so); the two southern ones first
   if ($cpx3_dark >= 2)
   {
      order("MissionGroup/base/Turrets/turret1", ShutDown, true);
      order("MissionGroup/base/Turrets/turret4", ShutDown, true);
   }
   if ($cpx3_dark >= 4)
   {
      order("MissionGroup/base/Turrets/turret2", ShutDown, true);
      order("MissionGroup/base/Turrets/turret3", ShutDown, true);
   }

   order("MissionGroup/vehicles/imperials/Guard", Guard, "MissionGroup/baseRoute");
   order("MissionGroup/vehicles/imperials/imp3Group/imp3a", MakeLeader, true);
   order("MissionGroup/vehicles/imperials/imp3Group", Speed, Medium);
   order("MissionGroup/vehicles/imperials/imp3Group", Guard, "MissionGroup/imp3Route");
   if ($cpx3_codes == 1)
      order("MissionGroup/vehicles/imperials/imp2Group", ShutDown, true);
   else
   {
      order("MissionGroup/vehicles/imperials/imp2Group/imp2a", MakeLeader, true);
      order("MissionGroup/vehicles/imperials/imp2Group", Formation, "cpx3_wedge");
   }

   setNavMarker("MissionGroup/navMarkers/navAlpha", false);
   setNavMarker("MissionGroup/navMarkers/navBravo", true, -1);

   cpx_line("start", 4, "", "Radio: The base is at Nav Bravo, straight north, two kilometres. Four hangars, and the job is done.", "");
   if ($cpx3_dark > 0)
      cpx_line("start", 8, "", "Radio: " @ $cpx3_dark @ " of their guns are dark. Come in from the south.", "");
   else
      cpx_line("start", 8, "", "Radio: All four guns are live, one at each corner. Take them one at a time.", "");
   cpx_line("start", 8, "", "Radio: The meeting hall is full of townspeople. Check your fire.", "");
   cpx_line("patrol", 2, "", "Radio: The eastern patrol is on its way to you. Three of them.", "");
   cpx_talk("start");
}

function structure::onDestroyed(%this, %who)
{
   cpx_buildingDestroyed(%this, %who);
   // in the seconds between the last hangar and the debriefing: the note of cpx3_hangar() is no longer true
   if ($cpx_over && !$cpx_strikes && %this == getObjectId("MissionGroup/base/hMeethall1"))
      $cpx_noteText[$cpx_notes] = "The meeting hall was hit in the last moment.";
   if (getGroup(%this) == getObjectId("MissionGroup/base/hangers"))
      cpx3_hangar();
}

function cpx3_hangar()
{
   $cpx3_down++;
   if ($cpx3_down == 1 && $cpx3_codes != 1)
   {
      if (!isGroupDestroyed("MissionGroup/vehicles/imperials/imp2Group"))
      {
         cpx_talk("patrol");
         order("MissionGroup/vehicles/imperials/imp2Group", Attack, pick(playerSquad));
      }
   }
   if (isGroupDestroyed("MissionGroup/base/hangers"))
   {
      if ($cpx3_dark > 0)
         cpx_note("The guns without power: " @ $cpx3_dark @ " of 4. That was your work on the road.");
      if ($cpx3_codes == 1)
         cpx_note("The eastern patrol never came. Those were your codes.");
      if (!$cpx_strikes && !isGroupDestroyed("MissionGroup/base/hMeethall1"))      // a stray shot of others counts here too
         cpx_note("Not one of the townspeople was hurt.");
      cpx_win("");
   }
}

function vehicle::onAttacked(%this, %who)
{
   cpx_attacked(%this, %who);
}

function vehicle::onDestroyed(%this, %who)
{
   cpx_destroyed(%this, %who);
}

function structure::onAttacked(%this, %who)
{
   cpx_attacked(%this, %who);
}
