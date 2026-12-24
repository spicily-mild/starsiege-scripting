// FILENAME: DD_Winter_Targets.cs
//
// An example map for siegeTargetsLib.cs. GAME TYPE: defend and destroy, Blue against Purple, the sides change.
// Every few minutes two buildings of one base are named. One team destroys them, the other holds them; then the other
// way round. After six turns the team with more targets destroyed wins.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; its own welcome: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\CTF_Winter_Wasteland.mis, unchanged, to multiplayer\DD_Winter_Targets.mis.
//   2. Put this file and siegeTargetsLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  $server::AllowTeamPurple = true;  and false for
//      Red and Yellow. $server::TimeLimit = 0;  or more than 40.
// From two players on, one in each team. The map: Chupie Doll and Youth in Asia, CTF_Winter_Wasteland.

$missionName = "DD_Winter_Targets";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("siegeTargetsLib.cs");            // settings of your own go below this line

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = true;

   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = false;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS3", "Gnash", "Cloudburst");

   // no capture the flag here
   setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\blueFlag"), false);
   setShapeVisibility(getObjectId("MissionGroup\\purpleBase\\purpleFlag"), false);

   setGameInfo("<F2>GAME TYPE:<F0>  Rotating targets\n\n<F2>MISSION:<F0>  DD_Winter_Targets\n\n" @ $sgr_tTargets @ " buildings of one base are named. One team has " @ timeDifference($sgr_tSeconds, 0) @ " to destroy them, the other holds them. Then the sides change.\n\nA building that is destroyed does not come back. After " @ $sgr_tRounds @ " turns the team that destroyed more targets wins.\n\nThe chat and the clock on your HUD tell you whether you attack or defend. When you aim at a building that counts, its name begins with TARGET. Other buildings give nothing.");
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs, with a welcome of this map's own
   player::onAddLog(%this);
   say(%this, 0, "<F1>Welcome to the rotating targets! Check the Game Info tab for rules and scoring information.");
}

function onMissionStart()
{
   windSounds();
   iceSounds();

   sgr_tTeam(IDSTR_TEAM_BLUE, "MissionGroup/BlueBase/navPoint");
   sgr_tAdd("MissionGroup/BlueBase/hSnowSolar1", "solar station");
   sgr_tAdd("MissionGroup/BlueBase/hSnowGath1", "gathering hall");
   sgr_tAdd("MissionGroup/BlueBase/hSnowCom1", "radio station");
   sgr_tAdd("MissionGroup/BlueBase/hSnowRes1", "residence");
   sgr_tAdd("MissionGroup/BlueBase/hSnowChurch1", "church");

   sgr_tTeam(IDSTR_TEAM_PURPLE, "MissionGroup/purpleBase/navPoint");
   sgr_tAdd("MissionGroup/purpleBase/hOffice1", "office");
   sgr_tAdd("MissionGroup/purpleBase/hSnowSolar1", "solar station");
   sgr_tAdd("MissionGroup/purpleBase/hSnowLand1", "landing pad");
   sgr_tAdd("MissionGroup/purpleBase/hSnowRes1", "residence");
   sgr_tAdd("MissionGroup/purpleBase/hSnowStor1", "storehouse");

   sgr_tStart();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   sgr_tStop();
}

function initScoreBoard()
{
   sgr_tBoard();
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
   sgr_tJoined(%this);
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
   sgr_tGone();
}

// missionStdLib.cs's own is empty
function structure::onDestroyed(%this, %destroyer)
{
   sgr_tDestroyed(%this, %destroyer);
}
