# The stock library callbacks, whole

Copied from the stock scripts of 1.004 (`missionStdLib.cs`, `multiplayerStdLib.cs`, `DMstdLib.cs`,
`CTFstdLib.cs`, in the order the game loads them) [S].

**The home of** the code of the callbacks and scoreboard functions a map inherits. What each does in short, and the
skeleton of a map: `script-kinds.md`, section 10. How to redefine one (copy the last definition on the chain, a
comment saying where it is from, a blank line, then the additions): `SKILL.md`, section 2.2. Every other stock
function: read it in the game's own copy (`scripts.vol`) or with `cs_read.py` on your map.

Also inherited, not given here: `onCinematicStart()` and the `heal::trigger::` and `reload::trigger::` callbacks
(`missionStdLib.cs`); `setDefaultMissionItems()`, `Zen::onEnter()`, `Zen::onLeave()` and the trigger and
structure callbacks of the Zen, Heal and Ammo pads (`ZenHeal::trigger::onEnter()`, `YellowHeal::trigger::onEnter()`
...: `multiplayerStdLib.cs`); the flag trigger callbacks (`yellowFlagTrigger::trigger::onEnter()` ...: `CTFstdLib.cs`).

**A callback this card does not name is defined by none of the four libraries** (`vehicle::onArrived()`,
`vehicle::onSpot()`, `vehicle::onNewTarget()`, `vehicle::onNewLeader()`, `vehicle::onAction()` among them), so a
map's definition of it replaces nothing [S]. Each library's section below lists every callback and scoreboard
function that library defines: `multiplayerStdLib.cs`, for one, defines no `player::onAdd()` and no
`getPlayerScore()`.

Each heading says, for a stock deathmatch map (`DM_`, which execs `multiplayerStdLib.cs` and `DMstdLib.cs`) and a
stock CTF map (`CTF_`, `multiplayerStdLib.cs` and `CTFstdLib.cs`), whether this definition is the last **among the
libraries**: a later file on the chain that defines the same name replaces it. The map's own file comes after the
libraries, and its own definition of a name replaces all of them; every stock `DM_` and `CTF_` map defines its own
`onMissionLoad()` and `onMissionStart()`, and the headings of those two say so. A map that execs another library
(a community game type) has that library after these: check with `cs_read.py`.

## missionStdLib.cs

### `onMissionPreLoad()` (last among the libraries on DM_ and CTF_ maps)

```
function onMissionPreLoad()
{
   // base function does nothing
}
```

### `onMissionLoad()` (last among the libraries on DM_ and CTF_ maps; every stock DM_ and CTF_ map defines its own)

```
function onMissionLoad()
{
   // called just after the mission has loaded, before any players are added
   logStandardMissionStart();
}
```

### `onMissionStart()` (last among the libraries on DM_ maps; on CTF_ maps replaced by `CTFstdLib.cs`; every stock DM_ and CTF_ map defines its own)

```
function onMissionStart()
{
   // called when the first player enters the sim (from the wait room)
   //echo("onMissionStart");
}
```

### `onMissionEnd()` (last among the libraries on DM_ and CTF_ maps)

```
function onMissionEnd()
{
   logStandardMissionEnd();
   //echo("onMissionEnd");
}
```

### `player::onAddLog()` (last among the libraries on DM_ and CTF_ maps)

```
function player::onAddLog(%this)
{
   missionLog(getName(%this), " (", %this, ", ", getConnection(%this), ") joined the game.");
}
```

### `player::onRemoveLog()` (last among the libraries on DM_ and CTF_ maps)

```
function player::onRemoveLog(%this) 
{
   missionLog(getName(%this), " (", %this, ", ", getConnection(%this), ") left the game.");
}
```

### `player::onRemove()` (on DM_ maps replaced by `multiplayerStdLib.cs`; on CTF_ maps replaced by `multiplayerStdLib.cs`)

```
function player::onRemove(%this)
{
   player::onRemoveLog(%this);
   //echo("player::onRemove ", getName(%this));
}
```

### `vehicle::onAdd()` (on DM_ maps replaced by `DMstdLib.cs`; on CTF_ maps replaced by `CTFstdLib.cs`)

```
function vehicle::onAdd(%this)
{
   //echo("onInit_herc = ", %this);
}
```

### `vehicle::onDestroyedLog()` (last among the libraries on DM_ and CTF_ maps)

```
function vehicle::onDestroyedLog(%destroyed, %destroyer)
{
   %destroyedNum = playerManager::vehicleIdToPlayerNum(%destroyed);
   %c0 = getConnection(%destroyedNum);
   %destroyerNum = playerManager::vehicleIdToPlayerNum(%destroyer);
   %c1 = getConnection(%destroyerNum);
   missionLog(strcat(getName(%destroyedNum), " (", %destroyedNum, ", ", %c0, ")  killed by ", getName(%destroyer), " (", %destroyerNum, ", ", %c1, ")."));
}
```

### `vehicle::onTargeted()` (last among the libraries on DM_ and CTF_ maps)

```
function vehicle::onTargeted(%targeted, %targeter)
{
}
```

### `vehicle::onAttacked()` (on DM_ maps replaced by `multiplayerStdLib.cs`; on CTF_ maps replaced by `multiplayerStdLib.cs`)

```
function vehicle::onAttacked(%this, %attacker)
{
}
```

### `vehicle::onScan()` (last among the libraries on DM_ and CTF_ maps)

```
function vehicle::onScan(%this, %object, %string)
{
   // echo("onScan = ", %this, " ", %object);
   say(%object,0,%string);
}
```

### `vehicle::onMessage()` (last among the libraries on DM_ and CTF_ maps)

```
function vehicle::onMessage(%this, %message, %_1, %_2, %_3, %_4, %_5, %_6, %_7, %_8, %_9)
{
   // message distpatch
}
```

### `structure::onAdd()` (last among the libraries on DM_ and CTF_ maps)

```
function structure::onAdd(%this)
{
   //echo("onInit_structure = ", %this);
}
```

### `structure::onAttacked()` (last among the libraries on DM_ and CTF_ maps)

```
function structure::onAttacked(%this, %object)
{
   //echo("onAttacked_structure = ", %this, " ", %object);
}
```

### `structure::onDisabled()` (last among the libraries on DM_ and CTF_ maps)

```
function structure::onDisabled(%this)
{
   //echo("structure::onDisabled = ", %this);
}
```

### `structure::onDestroyed()` (last among the libraries on DM_ and CTF_ maps)

```
function structure::onDestroyed(%this)
{
   //echo("onDestroyed_structure = ", %this);
}
```

### `structure::onScan()` (last among the libraries on DM_ and CTF_ maps)

```
function structure::onScan(%this, %object, %string)
{
   // echo("onScan = ", %this, " ", %object);
   say(%object,0,%string);
}
```

### `turret::onAdd()` (last among the libraries on DM_ and CTF_ maps)

```
function turret::onAdd(%this)
{
   //echo("onInit_turret = ", %this);
}
```

### `trigger::onEnter()` (last among the libraries on DM_ and CTF_ maps)

```
function trigger::onEnter(%this, %object)
{
   //echo("onEnter_trigger");
   //echo("  ", %this);
   //echo("  ", %object);
}
```

### `trigger::onLeave()` (last among the libraries on DM_ and CTF_ maps)

```
function trigger::onLeave(%this, %object)
{
   //echo("onLeave_trigger = ", %this, " ", %object);
}
```

## multiplayerStdLib.cs

### `vehicle::onDestroyed()` (on DM_ maps replaced by `DMstdLib.cs`; on CTF_ maps replaced by `CTFstdLib.cs`)

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // a generic enforcement of rules
 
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
```

### `player::onRemove()` (last among the libraries on DM_ and CTF_ maps)

```
function player::onRemove(%this)
{
   %vehicle = playerManager::playerNumToVehicleId(%this);
   if(%vehicle != 0)
   {
      if(%vehicle.pad != "")
      {
         // reset the special for the pad this guy was on
         %vehicle.pad.special = "";
      }
   }
}
```

### `vehicle::onAttacked()` (last among the libraries on DM_ and CTF_ maps)

```
function vehicle::onAttacked(%this, %attacker)
{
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
}
```

## DMstdLib.cs

### `player::onAdd()` (last among the libraries on DM_ maps)

```
function player::onAdd(%this)
{
   player::onAddLog(%this);
   
   if($server::TeamPlay == true)
   {
      say(%this,0, *IDMULT_TDM_WELCOME);         
   }
   else
   {
      say(%this,0, *IDMULT_DM_WELCOME);
   }
}
```

### `vehicle::onAdd()` (last among the libraries on DM_ maps)

```
function vehicle::onAdd(%this)
{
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
}
```

### `vehicle::onDestroyed()` (last among the libraries on DM_ maps)

```
function vehicle::onDestroyed(%destroyed, %destroyer)
{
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
}
```

### `getPlayerScore()` (last among the libraries on DM_ maps)

```
function getPlayerScore(%a)
{
   return((getKills(%a) * $killPoints) - (getDeaths(%a) * $deathPoints));
}
```

### `getTeamScore()` (last among the libraries on DM_ maps)

```
function getTeamScore(%a)
{
   return((getTeamKills(%a) * $killPoints) - (getTeamDeaths(%a) * $deathPoints));
}
```

### `initScoreBoard()` (last among the libraries on DM_ maps)

```
function initScoreBoard()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   if($server::TeamPlay == "True")   
   {
      // Player ScoreBoard column headings
      $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_TEAM;
      $ScoreBoard::PlayerColumnHeader2 = *IDMULT_SCORE_SQUAD;
      $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_SCORE;
      $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_KILLS;
      $ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_DEATHS;

      // Player ScoreBoard column functions
      $ScoreBoard::PlayerColumnFunction1 = "getTeam";
      $ScoreBoard::PlayerColumnFunction2 = "getSquad";
      $ScoreBoard::PlayerColumnFunction3 = "getPlayerScore";
      $ScoreBoard::PlayerColumnFunction4 = "getKills";
      $ScoreBoard::PlayerColumnFunction5 = "getDeaths";
   }
   else
   {
       // Player ScoreBoard column headings
      $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_SQUAD;
      $ScoreBoard::PlayerColumnHeader2 = *IDMULT_SCORE_SCORE;
      $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_KILLS;
      $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_DEATHS;

      // Player ScoreBoard column functions
      $ScoreBoard::PlayerColumnFunction1 = "getSquad";
      $ScoreBoard::PlayerColumnFunction2 = "getPlayerScore";
      $ScoreBoard::PlayerColumnFunction3 = "getKills";
      $ScoreBoard::PlayerColumnFunction4 = "getDeaths";
   }

   // Team ScoreBoard column headings
   $ScoreBoard::TeamColumnHeader1 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;

   // Team ScoreBoard column functions
   $ScoreBoard::TeamColumnFunction1 = "getTeamScore";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamKills";
   $ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";

   // tell server to process all the scoreboard definitions defined above
   serverInitScoreBoard();
}
```

## CTFstdLib.cs

### `onMissionStart()` (last among the libraries on CTF_ maps; every stock DM_ and CTF_ map defines its own)

```
function onMissionStart()
{
   initGlobalVars();
}
```

### `player::onAdd()` (last among the libraries on CTF_ maps)

```
function player::onAdd(%this)
{
   say(%this, 0, *IDMULT_CTF_WELCOME);
}
```

### `vehicle::onAdd()` (last among the libraries on CTF_ maps)

```
function vehicle::onAdd(%this)
{
   %team = getTeam(playerManager::vehicleIdToPlayerNum(%this));
   %color = teamToColor(%team);
   %flagKey = strcat(%color, "FlagCount");
   
      adjTeamCount(%team, 1);
   
   //if the flag isn't at the base, but no one has it, correct situation
   if(dataRetrieve(0, %flagKey) && !dataRetrieve(0, strcat(%color, "FlagCarried")))
   {
      setFlag(%team, true);
   }
}
```

### `vehicle::onDestroyed()` (last among the libraries on CTF_ maps)

```
function vehicle::onDestroyed(%destroyed,%destroyer)
{
   %team = getTeam(%destroyed);
   adjTeamCount(%team, -1);
   %teamCount = getTeamPlayerCount(%team);      

   if(%teamCount < 1)
   {
      setFlag(%team, false);               
   }

   %color = dataRetrieve(%destroyed, "hasFlag");
   %flagTeam = colorToTeam(%color);
   
   // if the destroyed vehicle has a flag, it goes back to it's base
   if (%color != "")
   {
      playerDropsFlag(%destroyed);
      
      // let everyone know this guy drops the flag
      %str =
         *IDMULT_CHAT_SURRENDER_FLAG_1 @
         getName( %destroyed )         @
         *IDMULT_CHAT_SURRENDER_FLAG_2 @ 
         %flagTeam                     @
         *IDMULT_CHAT_SURRENDER_FLAG_3;
      
      %soundFile = "";   
      if(%flagTeam == *IDSTR_TEAM_RED)
      {
         %soundFile = "red_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_BLUE)
      {
         %soundFile = "blue_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_YELLOW)
      {
         %soundFile = "yel_flag_sur.wav";
      }
      else
      {
         %soundFile = "purp_flag_sur.wav";
      }   
      
      say( 0, 0, %str, %soundFile );

            
      if($scoringFreeze == false)
      {     
         // destroyer's team gets credit for killing the carrier
         %destroyerTeam = getTeam(%destroyer);  
      
         // only give points if destroyed recovered his/her own flag
         if(%destroyerTeam == colorToTeam(%color))
         {
            %key = strcat(teamToColor(getTeam(%destroyer)), "CarriersKilled");
            dataStore(0, %key, 1 + dataRetrieve(0, %key));
            
            // player gets credit, too
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.carriersKilled = %player.carriersKilled + 1;
            }
         }

         // echo the surrender to the console for logging
         echo(*IDSTR_CONSOLE_CTF_SURRENDER @ " " @ playerManager::vehicleIdToPlayerNum(%destroyed));                        
      }     
   }
   else
   {
      // not a flag carrier ... is it an enemy?
      if($scoringFreeze == false)
      {
         if(getTeam(%destroyed) != getTeam(%destroyer))
         {
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.genericKills = %player.genericKills + 1;
            }
         }
      }
   }
   
   // enforce the rules
   if(
      (getTeam(%destroyed) == getTeam(%destroyer)) &&
      (%destroyed != %destroyer)
   )
   {
      antiTeamKill(%destroyer);
   }

   vehicle::onDestroyedLog(%destroyed, %destroyer);
   
   // give the death messages...
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }
}
```

### `getPlayerScore()` (last among the libraries on CTF_ maps)

```
function getPlayerScore(%a)
{
   return(
      (getPlayerFlags(%a) * $flagValue) + 
      (getPlayerCarriersKilled(%a) * $carrierValue) +
      (getPlayerGenericKills(%a) * $killPoints) -
      (getDeaths(%a) * $deathPoints)
   );
}
```

### `getTeamScore()` (last among the libraries on CTF_ maps)

```
function getTeamScore(%a)
{
   return(getTeamFlags(%a) * $teamFlagPoints);
}
```

### `initScoreBoard()` (last among the libraries on CTF_ maps)

```
function initScoreBoard()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   // Player ScoreBoard column headings
   $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_TEAM;
   $ScoreBoard::PlayerColumnHeader2 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_FLAGS;
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_CARRIER_KILLS;
   $ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnHeader6 = *IDMULT_SCORE_DEATHS;   

   // Player ScoreBoard column functions
   $ScoreBoard::PlayerColumnFunction1 = "getTeam";
   $ScoreBoard::PlayerColumnFunction2 = "getPlayerScore";
   $ScoreBoard::PlayerColumnFunction3 = "getPlayerFlags";
   $ScoreBoard::PlayerColumnFunction4 = "getPlayerCarriersKilled";
   $ScoreBoard::PlayerColumnFunction5 = "getPlayerGenericKills";
   $ScoreBoard::PlayerColumnFunction6 = "getDeaths";


   //Team ScoreBoard column headings
   $ScoreBoard::TeamColumnHeader1 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_FLAGS;
    
   // Team ScoreBoard column functions
   $ScoreBoard::TeamColumnFunction1 = "getTeamScore";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamFlags";

   
   // tell server to process all the scoreboard definitions defined above
   serverInitScoreBoard();   
}
```
