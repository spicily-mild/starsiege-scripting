// FILENAME: WAR_Recall.cs
//
// An example map for recallLib.cs. GAME TYPE: WAR, Yellow against Red, with three squads of computer vehicles on each side.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\WAR_Martian_Standoff.mis, unchanged, to multiplayer\WAR_Recall.mis.
//   2. Put this file, recallLib.cs and respawnLib.cs in multiplayer\. The game folder needs its folder "Temp".
//   3. For a dedicated server copy Server_WAR.cs and name this map in it.
//
// WHAT HAPPENS: Dynamix's WAR_Martian_Standoff as it is, its own script loaded below: destroy the six buildings of the
// enemy's base. New are three squads of three on each side, which drive to the enemy's base and fight what they meet.
// They do not shoot at buildings, so the win is the players'. Hit a building of the enemy, and his squads that are less
// than halfway come back. A destroyed vehicle of a squad is back after a minute.

exec("WAR_Martian_Standoff.cs");       // the stock map's script, which loads multiplayerStdLib.cs
exec("respawnLib.cs");
exec("recallLib.cs");

$missionName = "WAR_Recall";

$rclmap_each = 3;                      // vehicles in a squad, 1 to 4: with 3 there are 24 computer vehicles, the stock six included

function onMissionStart()
{
   // left over from WAR_Martian_Standoff.cs
   $healRate = 100;
   $ammoRate = 3;
   $padWaitTime = 45;

   windSounds();
   marsSounds();

   initGlobalVars();

   order( $yellowHerc1, guard, $yellowHerc1Path );
   order( $yellowHerc2, guard, $yellowHerc2Path );
   order( $yellowHerc3, guard, $yellowHerc3Path );
   order( $redHerc1, guard, $redHerc1Path );
   order( $redHerc2, guard, $redHerc2Path );
   order( $redHerc3, guard, $redHerc3Path );

   // added by this map
   rcl_side(*IDSTR_TEAM_YELLOW, "MissionGroup/YellowBase/n1");
   rcl_side(*IDSTR_TEAM_RED, "MissionGroup/RedBase/n1");

   // Each squad attacks along the path of one of the enemy's own guards. The start places lie on the enemy's side of each
   // base, on even ground as the terrain was read. Herc 2 Minotaur, 5 Basilisk, 3 Gorgon: the same on both sides.
   rclmap_squad("rclmap_yellow1", *IDSTR_TEAM_YELLOW, 2, -800, -600, $redHerc3Path);
   rclmap_squad("rclmap_yellow2", *IDSTR_TEAM_YELLOW, 5, -800, -400, $redHerc1Path);
   rclmap_squad("rclmap_yellow3", *IDSTR_TEAM_YELLOW, 3, -800, -200, $redHerc2Path);
   rclmap_squad("rclmap_red1", *IDSTR_TEAM_RED, 2, -1900, -400, $yellowHerc3Path);
   rclmap_squad("rclmap_red2", *IDSTR_TEAM_RED, 5, -1900, -200, $yellowHerc1Path);
   rclmap_squad("rclmap_red3", *IDSTR_TEAM_RED, 3, -1900, 0, $yellowHerc2Path);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   rcl_stop();
   rwn_stop();
   flushConsoleScheduler();            // the stock map's guards that were to come back do not do so in the next map
}

function player::onAdd(%this)
{
   // left over from WAR_Martian_Standoff.cs
   say(%this, 0, *IDMULT_WAR_WELCOME);

   // added by this map
   say(%this, 0, "Three squads of the computer attack for each team. Hit the enemy's base, and those less than halfway turn back.");
}

function vehicle::onAdd(%this)
{
   // added by this map. It stands first: the stock lines below leave the function for a computer vehicle
   rcl_onAdd(%this);

   // left over from WAR_Martian_Standoff.cs
   // see if it is a player
   %player = playerManager::vehicleIdToPlayerNum(%this);
   if(%player == 0)
      return;

   schedule( "setEnemyNavPoint(" @ %this @ ");", 1 );
}

function structure::onAttacked(%this, %attacker)
{
   // missionStdLib.cs has nothing in it
   // added by this map
   rcl_baseHit(%this, %attacker);
}

function turret::onAttacked(%this, %attacker)
{
   // no stock library has this function
   // added by this map
   rcl_baseHit(%this, %attacker);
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
   rcl_onAttacked(%this, %attacker);
}

function vehicle::onDestroyed( %this, %destroyer )
{
   // left over from WAR_Martian_Standoff.cs
   if( getTeam( %this ) == *IDSTR_TEAM_RED )
   {
      $yellowKills++;
   }
   else
   {
      $redKills++;
   }

   // award the player a kill ( if the enemy is a different color )
   if( getTeam( %destroyer ) != getTeam( %this ) )
   {
      %player = playerManager::vehicleIdToPlayerNum( %destroyer );
      if(%player != 0)
      {
         %player.numKills++;
      }
   }

   //----------------------------------------------------------------
   // If any of our AI hercs die, give a message and re-clone/drop them
   //----------------------------------------------------------------
   if( %this == $yellowHerc1 )
   {
      $yellowHercsDestroyed++;

      if( $yellowHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc1\", " @ %this @ ", -320, -385, 1312);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc1\", " @ %this @ ", -320, -385, 1312);", $respawnDelayNoHq);
      }
   }
   if( %this == $yellowHerc2 )
   {
      $yellowHercsDestroyed++;

      if( $yellowHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc2\", " @ %this @ ", -120, -15, 1328);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc2\", " @ %this @ ", -120, -15, 1328);", $respawnDelayNoHq);
      }
   }
   if( %this == $yellowHerc3 )
   {
      $yellowHercsDestroyed++;

      if( $yellowHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc3\", " @ %this @ ", -63, -612, 1312);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$yellowHerc3\", " @ %this @ ", -63, -612, 1312);", $respawnDelayNoHq);
      }
   }

   if( %this == $redHerc1 )
   {
      $redHercsDestroyed++;

      if( $redHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$redHerc1\", " @ %this @ ", -2318, -38, 1478);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$redHerc1\", " @ %this @ ", -2318, -38, 1478);", $respawnDelayNoHq);
      }
   }
   if( %this == $redHerc2 )
   {
      $redHercsDestroyed++;

      if( $redHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$redHerc2\", " @ %this @ ", -2654, -249, 1431);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$redHerc2\", " @ %this @ ", -2654, -249, 1431);", $respawnDelayNoHq);
      }
   }
   if( %this == $redHerc3 )
   {
      $redHercsDestroyed++;

      if( $redHqDestroyed == false )
      {
         schedule( "trevorsCloneVehicle(\"$redHerc3\", " @ %this @ ", -2514, -253, 1438);", $respawnDelay);
      }
      else
      {
         schedule( "trevorsCloneVehicle(\"$redHerc3\", " @ %this @ ", -2514, -253, 1438);", $respawnDelayNoHq);
      }
   }

   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%this, %destroyer);

   // give the death messages...
   %message = getFancyDeathMessage(getHUDName(%this), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // rules enforcement
   if(
      (getTeam(%this) == getTeam(%destroyer)) &&
      (%this != %destroyer)
   )
   {
      antiTeamKill(%destroyer);
   }

   // added by this map
   rcl_onDestroyed(%this);
   rwn_onDestroyed(%this);
}

// Squads side by side, 200 m apart; the vehicles of one behind each other, 40 m apart.
function rclmap_squad(%name, %team, %type, %x, %y, %goal)
{
   %g = newObject(%name, SimGroup);
   addToSet("MissionGroup", %g);       // the next mission load deletes it with all that is in it
   for (%i = 0; %i < $rclmap_each && %i < 4; %i++)
   {
      %v = newObject("rclmap_herc", Herc, %type);
      setTeam(%v, %team);
      setPilotId(%v, 19);              // Dynamix's pilotGoodAggressive, stock missionStdLib.cs
      addToSet(%g, %v);
      %vy = %y + %i * 40 - 40;
      setPosition(%v, %x, %vy, getTerrainHeight(%x, %vy) + 5);
   }
   rwn_add(%g, "normal", "", "");
   rcl_squad(%g, %goal);
}
