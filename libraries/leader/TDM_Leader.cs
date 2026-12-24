// FILENAME: TDM_Leader.cs
//
// An example map for leaderLib.cs. GAME TYPE: team play, Blue against Red, protect your leader. From two against two;
// one against one is a duel.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players download nothing). In full: README.md
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_Leader.mis.
//   2. Put this file and leaderLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  $server::AllowTeamRed = true;  and false for Yellow
//      and Purple.

$missionName = "TDM_Leader";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("leaderLib.cs");

// settings of leaderLib.cs that you want different go here, for example:  $ldr_win = 3;

$server::HudMapViewOffsetX = -554;     // half way between the two bases
$server::HudMapViewOffsetY = -65;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS3", "SS4", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Protect your leader, Blue against Red\n\n<F2>MISSION:<F0>  " @ $missionName @ "\n\nIn every round each team has a leader and a decoy. Both glow in the colour of their team. Your team knows who is who, the enemy does not.\n\nThe leader is destroyed: the other team wins the round.\nThe decoy is destroyed: everybody knows that it was the decoy.\nNobody has won after " @ timeDifference($ldr_time, 0) @ ": no point.\n\nThe vehicle lab destroys your vehicle, so a leader who goes there loses the round.\n\nIn the team list, Score is the number of rounds won.");
}

function onMissionStart()
{
   titanSounds();
   ldr_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   ldr_stop();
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

   // added by this map: one who leaves is no fallen leader
   ldr_onRemove(%this);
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
   ldr_onAdd(%this);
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

   // added by this map: was it a leader?
   ldr_onDestroyed(%destroyed, %destroyer);
}

// The scoreboard's team list asks this for its column Score. It replaces DMstdLib.cs's kills and deaths.
function getTeamScore(%a)
{
   return ldr_rounds(getTeamNameFromTeamId(%a));
}
