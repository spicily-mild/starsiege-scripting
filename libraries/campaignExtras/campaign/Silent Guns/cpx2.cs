// FILENAME: cpx2.cs
//
// "Silent Guns", mission 2 of 3: The Road. An example for campaignExtrasLib.cs, on a copy of the stock HA1.mis.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// Only who stayed unnoticed in cpx1 comes here.
// WHAT HAPPENS: a convoy with two carriers drives along its road. The mission ends when both are destroyed or when the
//   convoy is through. It is won either way, if the player lives: the war goes on after a half failure. Each carrier
//   destroyed leaves two of the four guns of cpx3 without power.
//
// The places and the vehicles are HA1.mis's; the orders are those of Dynamix's HA1.cs, without its story.

exec("campaignExtrasLib.cs");

$server::HudMapViewOffsetX = 5000;     // HA1.cs
$server::HudMapViewOffsetY = 500;
$cpx_reportGoal = 3;

Pilot cpx2_wing                        // the .mis gives 28 and 29 to the two friends; the values are HA1.cs's
{
   id = 28;
   name = "Dust Two";
   skill = 0.7;
   accuracy = 0.7;
   aggressiveness = 0.2;
   activateDist = 300.0;
   deactivateBuff = 100.0;
   targetFreq = 4.0;
   trackFreq = 0.2;
   fireFreq = 0.5;
   LOSFreq = 0.4;
   orderFreq = 4.0;
};

Pilot cpx2_lead
{
   id = 29;
   name = "Dust One";
   skill = 1.0;
   accuracy = 1.0;
   aggressiveness = 0.9;
   activateDist = 250.0;
   deactivateBuff = 100.0;
   targetFreq = 5.0;
   trackFreq = 1.0;
   fireFreq = 0.2;
   LOSFreq = 0.1;
   orderFreq = 3.0;
};

MissionBriefInfo missionData
{
   campaign = "Silent Guns";
   title = "The Road";
   planet = *IDSTR_PLANET_MARS;
   location = "Convoy road";
   dateOnMissionEnd = 28281004;
   shortDesc = "Catch the convoy with the power cells.";
   longDescRichText = "They do not know that we have seen their cargo ship. The convoy is on its way with two carriers full of power cells. Four Basilisks go with it.\n\nGo with Dust One and Dust Two and destroy the carriers. Each one that does not arrive leaves two guns at the base without power. You do not have to beat the escort: when both carriers burn, we break off.\n\nA patrol stands farther north on the road. Be quick.";
   media = "";
   successDescRichText = "The road is quiet again.";
   failDescRichText = "You did not come back from the road.";
   nextMission = "cpx3";
};

MissionBriefObjective missionObjective1
{
   isPrimary = true;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Meet the convoy and come back alive";
   longTxt = "The mission is over when both carriers are destroyed, or when the convoy is through.";
   bmpName = "";
};

MissionBriefObjective missionObjective2
{
   isPrimary = false;
   status = *IDSTR_OBJ_ACTIVE;
   shortTxt = "Destroy both carriers";
   longTxt = "Each carrier has the power cells for two guns of the base.";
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
   newFormation("cpx2_rebels", 0,0,0, 15,-10,0);
   newFormation("cpx2_convoy", 0,0,0, 10,80,0, 10,-40,0, 10,-120,0, -40,-150,0, 40,-150,0);
   cdAudioCycle(Newtech, ss4, Gnash);
}

function onSPClientInit()
{
   setHostile(*IDSTR_TEAM_YELLOW, *IDSTR_TEAM_RED);
   setHostile(*IDSTR_TEAM_RED, *IDSTR_TEAM_YELLOW);
   marsSounds();
   windSounds();

   cpx_start($playerNum);
   cpx_goal("meet", 1, "must");
   cpx_goal("bothCarriers", 2, "bonus");

   $cpx2_convoy = getObjectId("MissionGroup/convoyGroup");
   $cpx2_carrier1 = getObjectId("MissionGroup/convoyGroup/convoy1");       // it leads
   $cpx2_carrier2 = getObjectId("MissionGroup/convoyGroup/convoy4");
   $cpx2_end = getObjectId("MissionGroup/convoyGroup/convoyRoute/marker5");
   $cpx2_burning = 0;
   $cpx2_fight = false;

   order($cpx2_carrier1, MakeLeader, true);
   order($cpx2_convoy, Formation, "cpx2_convoy");
   order($cpx2_carrier1, Speed, Medium);
   schedule("order($cpx2_carrier1, Guard, \"MissionGroup/convoyGroup/convoyRoute\");", 1);

   order("MissionGroup/rebelGroup/Harabec", MakeLeader, true);
   order("MissionGroup/rebelGroup", Formation, "cpx2_rebels");
   order("MissionGroup/rebelGroup/Harabec", Speed, High);
   schedule("order(\"MissionGroup/rebelGroup/Harabec\", Guard, \"MissionGroup/rebelGroup/rebelRoute1\");", 1);
   setVehicleRadarVisible(getObjectId("MissionGroup/flyerGroup/Flyer1"), false);

   cpx2_nav($cpx_serial);
   setNavMarker("MissionGroup/navMarkers/navAlpha", true, -1);
   cpx_when("near", "MissionGroup/convoyGroup/convoy1", 900, "cpx2_contact();");

   cpx_line("start", 4, "MissionGroup/rebelGroup/Harabec", "Dust One: Stay with us, west along the valley. The leading truck is your nav point.", "");
   cpx_line("start", 8, "MissionGroup/rebelGroup/Squadmate", "Dust Two: The carriers are the two cargo trucks. One of them leads.", "");
   cpx_line("contact", 0, "MissionGroup/rebelGroup/Harabec", "Dust One: There they are. Carriers first!", "");
   cpx_line("first", 1, "", "Radio: One carrier is burning. Two guns less.", "");
   cpx_talk("start");
}

// The nav point goes with a living carrier, so that nobody has to search for it. HB4.cs moves its nav point in the same
// way, ten times a second; every five seconds is enough to find a truck. The same look sees when the convoy is through.
function cpx2_nav(%serial)
{
   if (!cpx_live(%serial) || $cpx_over)              // another mission, or the end
      return;
   %v = $cpx2_carrier1;
   if (isGroupDestroyed(%v))
      %v = $cpx2_carrier2;
   setPosition("MissionGroup/navMarkers/navAlpha", getPosition(%v, x), getPosition(%v, y), getPosition(%v, z));
   if (getDistance(%v, $cpx2_end) < 250)
   {
      cpx2_over("Radio: The convoy is through. Let it go and come home.");
      return;
   }
   schedule("cpx2_nav(" @ $cpx_serial @ ");", 5);
}

function cpx2_contact()                // the player, or the two friends, have reached the convoy
{
   if ($cpx2_fight || $cpx2_burning > 0)
      return;
   $cpx2_fight = true;
   cpx_talk("contact");
   order("MissionGroup/rebelGroup", Attack, pick("MissionGroup/convoyGroup"));
}

function vehicle::onArrived(%this, %where)
{
   if (%this == getObjectId("MissionGroup/rebelGroup/Harabec") && %where == getObjectId("MissionGroup/rebelGroup/rebelRoute1/marker6"))
      cpx2_contact();
}

function cpx2_burnt(%this)             // called for each carrier destroyed, whoever did it
{
   $cpx2_burning++;
   if ($cpx2_burning == 2)
   {
      cpx_done("bothCarriers");
      cpx2_over("Radio: Both carriers are gone. Break off!");
      return;
   }
   cpx_talk("first");
   if (%this == $cpx2_carrier1)        // the leader is gone: the other one takes the road, as in HA1.cs
      order($cpx2_carrier2, Guard, "MissionGroup/convoyGroup/convoyRoute");
}

function cpx2_over(%text)
{
   if ($cpx_over)
      return;
   say(0, $cpx_radio, %text);
   cpx_remember("carriers", $cpx2_burning);
   cpx_note("Carriers destroyed: " @ $cpx2_burning @ " of 2. Guns without power at the base: " @ 2 * $cpx2_burning @ " of 4.");
   cpx_win("");                        // on to cpx3, as the briefing block has it
}

function vehicle::onAttacked(%this, %who)
{
   cpx_attacked(%this, %who);
}

function vehicle::onDestroyed(%this, %who)
{
   cpx_destroyed(%this, %who);
   if (%this == $cpx2_carrier1 || %this == $cpx2_carrier2)
      cpx2_burnt(%this);
}
