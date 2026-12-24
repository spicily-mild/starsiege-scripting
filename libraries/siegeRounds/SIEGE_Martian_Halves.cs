// FILENAME: SIEGE_Martian_Halves.cs
//
// An example map for siegeHalvesLib.cs. GAME TYPE: siege, Yellow against Red, in two halves.
// Yellow has ten minutes to destroy the headquarters and the five generators of the base in the west. Then the map is
// loaded once more, the base and its turrets belong to Yellow, and Red must do better.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; its own welcome: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\WAR_Martian_Standoff.MIS, unchanged, to multiplayer\SIEGE_Martian_Halves.mis.
//   2. Put this file and siegeHalvesLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  $server::AllowTeamRed = true;  and false for
//      Blue and Purple. $server::TimeLimit = 0;  or more than 15. The map stands in the mission list ONCE.
// From two players on, one in each team. In each half three computer Hercs guard the base and do not come back; three
// others go with the attackers. A generator that is destroyed takes its turret with it, as in the stock map.
// The map and the turrets' switch-off: Dynamix, WAR_Martian_Standoff.

$missionName = "SIEGE_Martian_Halves";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("siegeHalvesLib.cs");             // settings of your own go below this line

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = false;

   $server::disableTeamRed = false;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Purge", "Watching", "Mechsoul");

   sgr_hTeams(IDSTR_TEAM_YELLOW, IDSTR_TEAM_RED);

   // the base in the west is the defenders', the one in the east the attackers'
   sgr_hGive("MissionGroup/RedBase", sgr_hDefender());
   sgr_hGive("MissionGroup/redHercs", sgr_hDefender());
   setTeam(getObjectId("MissionGroup/PowerGenerators/RedHealGenerator"), sgr_hDefender());
   setTeam(getObjectId("MissionGroup/PowerGenerators/RedAmmoGenerator"), sgr_hDefender());
   sgr_hGive("MissionGroup/YellowBase", sgr_hAttacker());
   sgr_hGive("MissionGroup/yellowHercs", sgr_hAttacker());
   setTeam(getObjectId("MissionGroup/PowerGenerators/YellowHealGenerator"), sgr_hAttacker());
   setTeam(getObjectId("MissionGroup/PowerGenerators/YellowAmmoGenerator"), sgr_hAttacker());

   // The attackers start in the valley, 1200 to 1700 m from the base and not 2700: a line of eight, 100 m apart, facing
   // west. The ground there is flat (heights read every 100 m in the game: 1219 to 1234).
   sgr_hDrops("MissionGroup/DropPointGroup3", "MissionGroup/DropPointGroup1", -1200, -700, 0, 100, 90);

   setGameInfo("<F2>GAME TYPE:<F0>  Siege in two halves\n\n<F2>MISSION:<F0>  SIEGE_Martian_Halves\n\n<F2>HALF " @ $sgr_hHalf @ " OF 2:<F0> " @ sgr_hAttacker() @ " attacks, " @ sgr_hDefender() @ " defends the base in the west.\n\nThe attackers have " @ timeDifference($sgr_hSeconds, 0) @ " to destroy six buildings: the headquarters and five generators. Each generator feeds a turret. Then the map is loaded again and the sides change.\n\nThe team that destroyed more wins; with the same number the quicker one.");
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs, with a welcome of this map's own
   player::onAddLog(%this);
   say(%this, 0, "<F1>Welcome to the siege in two halves! Check the Game Info tab for rules and scoring information.");
}

function onMissionStart()
{
   $padWaitTime = 45;

   windSounds();
   marsSounds();

   sgr_hAdd("MissionGroup/RedBase/hMeethall1", "the headquarters");
   // the generators have no name of their own in the .mis: found by their places
   sgr_hAdd(sgr_near("MissionGroup/RedBase", -3121, 180), "the north-west generator");
   sgr_hAdd(sgr_near("MissionGroup/RedBase", -2334, 178), "the north-east generator");
   sgr_hAdd(sgr_near("MissionGroup/RedBase", -2518, -35), "the middle generator");
   sgr_hAdd(sgr_near("MissionGroup/RedBase", -2963, -383), "the south-west generator");
   sgr_hAdd(sgr_near("MissionGroup/RedBase", -2360, -386), "the south-east generator");
   sgr_hReady();

   // the base's guards on the stock map's own patrols; the others go to the base
   sgrmap_pilot("MissionGroup/redHercs");
   sgrmap_pilot("MissionGroup/yellowHercs");
   order("MissionGroup/redHercs/h1", Guard, "MissionGroup/redHerc1Path");
   order("MissionGroup/redHercs/h2", Guard, "MissionGroup/redHerc2Path");
   order("MissionGroup/redHercs/h3", Guard, "MissionGroup/redHerc3Path");
   order("MissionGroup/yellowHercs/h1", Guard, "MissionGroup/RedBase/n1");
   order("MissionGroup/yellowHercs/h2", Guard, "MissionGroup/RedBase/n1");
   order("MissionGroup/yellowHercs/h3", Guard, "MissionGroup/RedBase/n1");
}

// The pilots saved in the .mis (28 and 29) are defined in the stock map's script only.
function sgrmap_pilot(%group)
{
   %walk = 0;
   %v = getNextObject(%group, 0);
   while (%v != 0 && %walk < 16)
   {
      setPilotId(%v, 19);              // Dynamix's pilotGoodAggressive: sees an enemy at 400 m, no crack shot
      %walk++;
      %v = getNextObject(%group, %v);
   }
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   sgr_hStop();
}

function initScoreBoard()
{
   sgr_hBoard();
}

function vehicle::onAdd(%this)
{
   // left over from DMstdLib.cs
   if($server::TeamPlay != true)
   {
      // see if it is a player
      %player = playerManager::vehicleIdToPlayerNum(%this);
      if(%player == 0)  // that's the server
         return;

      // so it's a player

      // shouldn't have to do this, but oh well
      setTeam(%this, *IDSTR_TEAM_RED);
   }

   // added by this map
   sgr_hJoined(%this);
   schedule("sgrmap_way(" @ %this @ ");", 1);
}

function player::onRemove(%this)
{
   // left over from multiplayerStdLib.cs
   %vehicle = playerManager::playerNumToVehicleId(%this);
   if(%vehicle != 0)
   {
      if(%vehicle.pad != "")
      {
         // reset the special for the pad this guy was on
         %vehicle.pad.special = "";
      }
   }

   // added by this map
   sgr_hGone();
}

// as WAR_Martian_Standoff.cs's setEnemyNavPoint(): the attackers get the base's nav marker
function sgrmap_way(%vehicle)
{
   if (!isObject(%vehicle) || playerManager::vehicleIdToPlayerNum(%vehicle) == 0)
      return;
   if (getTeam(%vehicle) == sgr_hAttacker())
      setNavMarker("MissionGroup/RedBase/n1", true, %vehicle);
}

// The six buildings have script classes in the .mis. As in the stock map a generator takes its turret with it.
function redHQ::structure::onDestroyed(%this, %destroyer)
{
   sgr_hDestroyed(%this);
}

function redGen1::structure::onDestroyed(%this, %destroyer)
{
   order("MissionGroup/RedBase/t1", ShutDown, true);
   sgr_hDestroyed(%this);
}

function redGen2::structure::onDestroyed(%this, %destroyer)
{
   order("MissionGroup/RedBase/t2", ShutDown, true);
   sgr_hDestroyed(%this);
}

function redGen3::structure::onDestroyed(%this, %destroyer)
{
   order("MissionGroup/RedBase/t3", ShutDown, true);
   sgr_hDestroyed(%this);
}

function redGen4::structure::onDestroyed(%this, %destroyer)
{
   order("MissionGroup/RedBase/t4", ShutDown, true);
   sgr_hDestroyed(%this);
}

function redGen5::structure::onDestroyed(%this, %destroyer)
{
   order("MissionGroup/RedBase/t5", ShutDown, true);
   sgr_hDestroyed(%this);
}
