// FILENAME: DM_Avalanche_Streak.cs
//
// An example map for recordsLib.cs: deathmatch with a lasting record for the most kills in a row.
// GAME TYPE: Deathmatch, 2 players and up. Destroyed computer vehicles do not count.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; the players download nothing)
//   1. Copy multiplayer\DM_Avalanche.mis, unchanged, to multiplayer\DM_Avalanche_Streak.mis.
//   2. Put this file, recordsLib.cs and rcd_records.cs in multiplayer\.
//
// THE RULE: kills count in a row until you are destroyed, leave, or the map ends. A kill counts only when the other one
// had hit somebody since he dropped in: so standing targets, and players who have just dropped in, bring nothing. The
// game calls a collision a hit too, so ramming a standing one can make him count.

$missionName = "DM_Avalanche_Streak";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("recordsLib.cs");

$streakKey = "avalanche_streak";                     // another one for each map
rcd_board($streakKey, "kills in a row", "most", 3);  // 3: a row of fewer than 3 is no record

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

function onMissionLoad()                             // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");  // DM_Avalanche.cs
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch, with a record for kills in a row\n\nAs this map began: " @ rcd_show($streakKey) @ "\n\nYour kills count in a row until you are destroyed, leave, or the map ends. A kill counts only when the other one had hit somebody since dropping in. The record stays when the server is restarted.");

   // a player who stays for the next map keeps his variables: back to 0
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %player.streak_row = 0;
   }
}

function onMissionStart()
{
   iceSounds();                                      // DM_Avalanche.cs
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: the rows that are still running count too
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      streak_end(playerManager::getPlayerNum(%i));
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

   // added by this map
   say(%this, 0, rcd_show($streakKey));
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

   // added by this map: who leaves in the middle of a row keeps what he has
   streak_end(%this);
}

function vehicle::onAttacked(%this, %attacker)
{
   // left over from multiplayerStdLib.cs
   if( $enableTeamHittingPenalty == True )
   {
      if($server::TeamPlay == true)
      {
         if( %this != %attacker )
         {
            if(getTeam(%this) == getTeam(%attacker))
            {
               if(dataRetrieve(%attacker, "onProbation") != True)
               {
                  dataStore(%attacker, "onProbation", True);
                  schedule("dataStore(" @ %attacker @ ", \"onProbation\", False);", $probeFrequency);
                  dataStore(%attacker, "totalOffenses", (dataRetrieve(%attacker, "totalOffenses") + $teamHitPenalty));

                  if( dataRetrieve(%attacker, "hasCountdownSpawned") != True)
                  {
                     countdownOffenses(%attacker);
                     dataStore(%attacker, "hasCountdownSpawned", True);
                  }

                  if( dataRetrieve(%attacker, "totalOffenses") >= $allowableOffenses )
                  {
                     violate(%attacker);
                     %player = playerManager::vehicleIdToPlayerNum(%attacker);
                     if(%player != 0)
                     {
                        say(%player, 1234, *IDMULT_SPANKED, "rules_violated.wav");
                     }
                  }
               }
            }
         }
      }
   }

   // added by this map: this one fights back. A collision counts as a hit too
   if (%this != %attacker && playerManager::vehicleIdToPlayerNum(%attacker) != 0)
      %attacker.streak_fights = 1;                   // on the vehicle: each drop-in begins without it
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
   streak_kill(%destroyed, %destroyer);
}

function streak_kill(%destroyed, %destroyer)
{
   %dead = playerManager::vehicleIdToPlayerNum(%destroyed);
   %killer = playerManager::vehicleIdToPlayerNum(%destroyer);
   if (%dead == 0)
      return;                                        // a computer's vehicle
   %destroyed.streak_dead = 1;
   streak_end(%dead);
   // a shot that lands after its owner is destroyed brings nothing: his row has ended
   if (%killer == 0 || %killer == %dead || %destroyer.streak_dead || !%destroyed.streak_fights)
      return;
   if ($server::TeamPlay == true && getTeam(%destroyed) == getTeam(%destroyer))
      return;
   %killer.streak_row++;
   rcd_near($streakKey, %killer, %killer.streak_row);
}

function streak_end(%player)
{
   if (!isObject(%player))                           // his connection broke: nothing of his can be read any more
      return;
   %row = %player.streak_row;
   %player.streak_row = 0;
   if (%row > 0)
      rcd_try($streakKey, %player, %row);
}
