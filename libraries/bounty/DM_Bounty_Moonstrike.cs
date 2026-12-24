// FILENAME: DM_Bounty_Moonstrike.cs
//
// An example map for bountyLib.cs. GAME TYPE: Bounty, a deathmatch in which everybody hunts one named target.
// Untested: not yet played in the game; tried in a simulation of the script alone.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock client joins without a download)
//   1. Copy multiplayer\DM_Moonstrike.mis, unchanged, to multiplayer\DM_Bounty_Moonstrike.mis.
//   2. Put this file and bountyLib.cs in multiplayer\.
//   3. A dedicated server needs in its server file:  $server::TeamPlay = false;  $server::FragLimit = 0;
//
// FOR ANOTHER DEATHMATCH MAP copy this file under a new name and change: $missionName, the sounds in onMissionStart(),
// the music in onMissionLoad(), and add what the stock map's own .cs has more than this one (its pads, for instance).
//
// THE MAP: the moon, with pads that repair and reload.

$missionName = "DM_Bounty_Moonstrike";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("bountyLib.cs");

// Settings of the game, if you want them different (all are explained in bountyLib.cs):
// $bnt_list = 5;
// $bnt_fill = 5;

$server::HudMapViewOffsetX = -1400;    // as in DM_Moonstrike.cs
$server::HudMapViewOffsetY = 2400;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;     // Bounty has no teams

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   bnt_rules();
}

function onMissionStart()
{
   $healRate = 100;                    // the pads, as in DM_Moonstrike.cs
   $ammoRate = 3;
   $zenWaitTime = 90;

   moonSounds();

   bnt_start();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   bnt_stop();
}

function initScoreBoard()              // cs_lint: ok, the whole board is in bountyLib.cs, serverInitScoreBoard() too
{
   bnt_initScoreBoard();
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
   bnt_onRemove(%this);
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
   bnt_onAdd(%this);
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
   bnt_onDestroyed(%destroyed, %destroyer);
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

   // added by this map
   bnt_onAttacked(%this, %attacker);
}

function vehicle::onScan(%this, %object, %string)
{
   // left over from missionStdLib.cs
   say(%object,0,%string);

   // added by this map
   bnt_onScan(%this, %object);
}

// ZenAll pad: left over from DM_Moonstrike.cs
//------------------------------------------------------------------------------
function ZenAll::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_ALLPAD, true, true);
}
function ZenAll::trigger::onContact(%this, %object)
{
   Zen::work(%this, %object, $healRate, $ammoRate, $zenWaitTime, true);
}
