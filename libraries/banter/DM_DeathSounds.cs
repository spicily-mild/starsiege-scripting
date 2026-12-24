// FILENAME: DM_DeathSounds.cs
//
// An example map for deathSoundsLib.cs alone. GAME TYPE: deathmatch, as Dynamix's DM_Sacrifice_to_Bast.cs.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need to download nothing). In full: README.md
//   1. Copy multiplayer\DM_Sacrifice_to_Bast.mis, unchanged, to multiplayer\DM_DeathSounds.mis.
//   2. Put this file and deathSoundsLib.cs in multiplayer\.

$missionName = "DM_DeathSounds";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("deathSoundsLib.cs");

// settings that you want different go here, for example:  $bnr_dsWho = "all";

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS1", "Newtech", "Yougot");
}

function onMissionStart()
{
   desertSounds();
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

   // added by this map: the sound goes with the message, and before the rules, because antiTeamKill() destroys the
   // vehicle of one who shot a mate, and that death would take the sound
   bnr_deathSound(%destroyed, %destroyer);

   // left over from DMstdLib.cs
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
}
