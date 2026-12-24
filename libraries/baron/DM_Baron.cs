// FILENAME: DM_Baron.cs
//
// An example map for baronLib.cs. GAME TYPE: Get the Baron, a deathmatch in which only Barons are worth points.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Sacrifice_to_Bast.mis, unchanged, to multiplayer\DM_Baron.mis.
//   2. Put this file and baronLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = false;  $server::FragLimit = 0;  $server::TimeLimit = 20;
//
// WHAT HAPPENS: a deathmatch among the pyramids, on one of the smaller stock maps. For two players or more. The rules
// are at the top of baronLib.cs.
// The map is DM_Sacrifice_to_Bast by Chupie Doll & Youth in Asia (Dynamix).

$missionName = "DM_Baron";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("baronLib.cs");

// your own settings go here, for example:
// $brn_hold = 180;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   desertSounds();
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS1", "Newtech", "Yougot");

   // added by this map: the rules on the game info page
   brn_rules();
}

function initScoreBoard()              // in place of DMstdLib.cs's
{
   brn_board();
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs
   player::onAddLog(%this);

   if($server::TeamPlay == true)
   {
      say(%this,0, *IDMULT_TDM_WELCOME);
   }
   else
   {
      say(%this,0, *IDMULT_DM_WELCOME);
   }

   // added by this map: the rules in one line
   brn_welcome(%this);
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs
   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // this is weird but %destroyer isn't necessarily a vehicle
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // enforce the rules
   if($server::TeamPlay == true)
   {
      if(
         (getTeam(%destroyed) == getTeam(%destroyer)) &&
         (%destroyed != %destroyer)
      )
      {
         antiTeamKill(%destroyer);
      }
   }

   // added by this map: titles and points
   brn_onDestroyed(%destroyed, %destroyer);
}
