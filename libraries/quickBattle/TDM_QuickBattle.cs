// FILENAME: TDM_QuickBattle.cs
//
// An example map for quickBattleLib.cs. GAME TYPE: quick battle, all players against waves of Cybrids.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; the purple pad: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\DM_Moonstrike.mis, unchanged, to multiplayer\TDM_QuickBattle.mis.
//   2. Put this file and quickBattleLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  and false for Yellow, Red and Purple.
//      Also  $server::TimeLimit = 90;  and  $server::FragLimit = 0;  or a long battle is cut off.
//
// WHAT HAPPENS: everybody is Blue and starts at the blue moon base. Half a minute after the first one has dropped in,
// the first of eight waves comes, two Cybrids for each player. README.md explains the settings.

$missionName = "TDM_QuickBattle";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("quickBattleLib.cs");

// ---- your own quick battle: change these ----
$qbt_enemies = 2;                      // enemies in a wave for each player
$qbt_vehicles = "rising";              // "light", "heavy" or "rising"
$qbt_skill = 2;                        // 1 weak to 5 elite
$qbt_helpers = 1;                      // computer vehicles on your side
$qbt_pause = 30;                       // seconds between two waves
$qbt_ammo = "full";                    // "full" or "limited"
$qbt_waves = 8;

$server::HudMapViewOffsetX = -1400;    // as in DM_Moonstrike.cs
$server::HudMapViewOffsetY = 2400;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   setGameInfo(qbt_info());
}

function onMissionStart()
{
   $zenWaitTime = 90;                  // as in DM_Moonstrike.cs: seconds until the purple pad works again
   moonSounds();
   qbt_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   qbt_stop();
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

   // added by this map
   qbt_onDestroyed(%destroyed, %destroyer);
}

// The Score columns show the points of the battle. The next map's DMstdLib.cs or CTFstdLib.cs puts its own back.
function getPlayerScore(%a)
{
   return qbt_getPoints(%a);
}

function getTeamScore(%a)
{
   return qbt_getTeamPoints(%a);
}
