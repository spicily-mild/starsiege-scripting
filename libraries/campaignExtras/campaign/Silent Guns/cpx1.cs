// FILENAME: cpx1.cs
//
// "Silent Guns", mission 1 of 3: A Quiet Look. An example for campaignExtrasLib.cs, on a copy of the stock HA2.mis.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; a direction: 2026-12-24
//
// WHAT HAPPENS: the player looks at an Imperial landing pad and comes away again.
//   Nobody noticed him   the next mission is cpx2, the convoy
//   He was noticed       the next mission is cpx3, the base, with all its guns
//   A hidden goal        the comm tower in the base. With its codes one patrol of cpx3 stays at home
//
// The places, the patrols and their ways are HA2.mis's; the orders are those of Dynamix's HA2.cs, without its story.

exec("campaignExtrasLib.cs");

cpx_forget();                          // the first mission: nothing is left of an older campaign
$cpx_reportGoal = 4;

Pilot cpx1_patrol                      // the .mis gives 28 to the patrol of two Basilisks
{
   id = 28;
   name = "Patrol";
   skill = 0.4;
   accuracy = 0.4;
   aggressiveness = 0.2;
   activateDist = 300.0;               // HA2.cs: 450. Shorter here, so that one can pass
   deactivateBuff = 300.0;
   targetFreq = 4.0;
   trackFreq = 0.2;
   fireFreq = 0.7;
   LOSFreq = 0.4;
   orderFreq = 4.0;
};

Pilot cpx1_lookout                     // and 29 to the friend beside the drop point
{
   id = 29;
   name = "Dust One";
   skill = 0.4;
   accuracy = 0.7;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 100.0;
   targetFreq = 2.8;
   trackFreq = 2.0;
   fireFreq = 0.3;
   LOSFreq = 0.4;
   orderFreq = 4.0;
};

MissionBriefInfo missionData
{
   campaign = "Silent Guns";
   title = "A Quiet Look";
   planet = *IDSTR_PLANET_MARS;
   location = "Imperial landing pad";
   dateOnMissionEnd = 28281003;
   shortDesc = "Look at the landing pad and get away.";
   longDescRichText = "An Imperial cargo ship has come down north-east of here. We want to know what it brought.\n\nGo close enough to see the landing pad, then come away. You do not have to fire a shot. If nobody notices you, we can catch their convoy on the road before it reaches the base. If they do notice you, they will hurry, and we must take the base as it is.\n\nSquad mates may shoot at what they see. It is quieter without them.";
   media = "";
   successDescRichText = "We have the picture. The ship brought power cells for heavy guns.";
   failDescRichText = "Nobody came back with a picture.";
   nextMission = "cpx3";               // the fork is in cpx1_away()
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Look at the landing pad, then get away";
   longTxt = "Go within 500 metres of Nav Alpha, then more than 1800 metres away from it.";
   bmpName = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary = false;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Stay unnoticed";
   longTxt = "No enemy pilot may take you or your squad as a target, and nobody may fire.";
   bmpName = "";
};

MissionBriefObjective missionObjective3
{
   isPrimary = false;
   status = *IDSTR_OBJ_IGNORE;         // hidden: it comes up near the comm tower
   shortTxt = "Get the codes from the comm tower";
   longTxt = "Go within 120 metres of the comm tower, north-west of the landing pad.";
   bmpName = "";
};

MissionBriefObjective missionObjective4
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
   newFormation("cpx1_line", 0,0,0, 0,-40,0);
   cdAudioCycle(Purge, Terror, Gnash);
}

function onSPClientInit()
{
   setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);
   setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);
   marsSounds();
   windSounds();

   cpx_start($playerNum);
   cpx_goal("look", 1, "must");
   cpx_goal("unseen", 2, "keep");
   cpx_goal("codes", 3, "hidden");

   order("MissionGroup/impBase/cargoShip", ShutDown, true);
   cpx1_patrol("MissionGroup/impPatrol1", "MissionGroup/impPath1_alt", High);
   cpx1_patrol("MissionGroup/impPatrol2", "MissionGroup/impPath2", Low);
   cpx1_patrol("MissionGroup/impPatrol3", "MissionGroup/impPath3", Medium);

   setNavMarker("MissionGroup/navPoints/navAlpha", true, -1);
   cpx_unseen("unseen", "cpx1_alarm();");
   cpx_when("near", "MissionGroup/navPoints/navAlpha", 500, "cpx1_looked();");
   cpx_when("near", "MissionGroup/impBase/hMarsCommTower1", 450, "cpx1_tower();");

   cpx_line("start", 4, "MissionGroup/harGroup/Harabec", "Dust One: The landing pad is at Nav Alpha, north-east of us. Look at it from 500 metres and come away.", "");
   cpx_line("start", 8, "MissionGroup/harGroup/Harabec", "Dust One: Two Basilisks patrol the plain in between. Let them pass, 300 metres is close.", "");
   cpx_line("start", 8, "MissionGroup/harGroup/Harabec", "Dust One: If nobody notices you, tomorrow is easier. I keep watch here.", "");
   cpx_line("looked", 1, "", "Radio: We see it. Those crates are power cells, for guns. Now get out of there, 1800 metres.", "");
   cpx_line("alarm", 1, "", "Radio: They have noticed you! Get your look if you still can, then run.", "");
   cpx_line("tower", 1, "", "Radio: That comm tower sends their patrol orders. Go up to it, 120 metres, and we can copy the codes.", "");
   cpx_line("codes", 1, "", "Radio: We have the codes.", "");
   cpx_talk("start");
}

function cpx1_patrol(%group, %path, %speed)
{
   %lead = %group @ "/imp1";
   order(%lead, MakeLeader, true);
   order(%group, Formation, "cpx1_line");
   order(%group, Speed, %speed);
   order(%lead, Guard, %path);
}

function cpx1_looked()
{
   setNavMarker("MissionGroup/navPoints/navAlpha", false);
   cpx_talk("looked");
   cpx_when("far", "MissionGroup/navPoints/navAlpha", 1800, "cpx1_away();");
}

function cpx1_tower()
{
   cpx_show("codes");
   cpx_talk("tower");
   cpx_when("near", "MissionGroup/impBase/hMarsCommTower1", 120, "cpx1_codes();");
}

function cpx1_codes()
{
   cpx_done("codes");
   cpx_talk("codes");
}

function cpx1_alarm()
{
   cpx_talk("alarm");
   order("MissionGroup/impPatrol1", Attack, pick(playerSquad));
   order("MissionGroup/impPatrol2", Attack, pick(playerSquad));
   order("MissionGroup/impPatrol3", Attack, pick(playerSquad));
}

// The fork. A lost mission could not lead anywhere but back here, so what decides is a secondary objective.
function cpx1_away()
{
   if (cpx_state("codes") == "done")
      cpx_note("You brought the codes of their patrols.");
   updatePlanetInventory(ha1);         // the stock reward of HA1: an Avenger, an Emancipator
   if (cpx_state("unseen") == "failed")
   {
      cpx_note("They noticed you. The convoy leaves tonight, and we cannot catch it.");
      cpx_win("cpx3");
   }
   else
   {
      cpx_note("Nobody noticed you. The convoy leaves in the morning, and we know the road.");
      cpx_win("cpx2");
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

function vehicle::onTargeted(%this, %who)
{
   cpx_targeted(%this, %who);
}

function structure::onAttacked(%this, %who)
{
   cpx_attacked(%this, %who);
}
