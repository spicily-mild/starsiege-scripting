// FILENAME: bringHomeLib.cs
//
// Kills count only when you bring them home. A kill gives no points yet: your vehicle carries it. Drive onto a repair,
// reload or Zen pad and the kills become points: 1 for the first, 2 for the second, 3 for the third ... Lose the
// vehicle before that, and they are gone. The pads go on repairing and reloading.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (deathmatch or team deathmatch, on the server; players need to download nothing)
//   1. Use a map with pads. Put this file beside the map and write  exec("bringHomeLib.cs");  AFTER
//      exec("multiplayerStdLib.cs");  and  exec("DMstdLib.cs");
//   2. After the exec, change a setting below if you want it different.
//   3. Add this to your map's .cs. It is the stock scoreboard with our Score and one more column, "Carried":
//         function initScoreBoard()
//         {
//            bhm_board();
//         }
//   4. Copy DMstdLib.cs's whole vehicle::onDestroyed() into your map and write  bhm_onDestroyed(%destroyed, %destroyer);
//      as its last line. Without this line nobody carries anything.
//   A whole map that does this: DM_BringHome.cs. With computer opponents: TDM_BringHome.cs.
//
//   A map or library with a scoreboard of its own: leave out step 3 and write  bhm_start();  in that initScoreBoard(),
//   just before  serverInitScoreBoard();  and name "bhm_getPoints" (for a team "bhm_getTeamPoints") in a column.
//   A map or library with a Zen::onEnter() of its own: write  bhm_onPad(%object);  as the last line of that one.
//
// GOOD TO KNOW
//   * Every pad of the map is home to everybody, in team play too: the pad of the enemy's base counts as well.
//   * Points come when you drive ONTO the pad. You need not shut down. A kill made while you stand on it: drive off
//     and on again.
//   * What counts: every vehicle destroyed, the computer's too. Not a team mate, your own vehicle, a building or a
//     turret; nor a kill by a shot that hits after your own vehicle was destroyed.
//   * The vehicle lab, leaving the server and the end of the map lose what you carry. Esc alone does not.
//   * $server::FragLimit counts plain kills, not these points: leave it at 0 and end the map by time.
//   * The pads are the ones that call the stock Zen::onEnter(), as those of the stock deathmatch maps do.
//
// WHERE IT COMES FROM
//   The idea, that a success counts only once you are home: Aces of the Deep and Red Baron II (Dynamix). That each kill
//   is worth more than the one before is added here.
//   ][)ull's Harvest_StdLib.cs: what is carried is kept on the vehicle, so it goes with the vehicle.
//   Dynamix's DMstdLib.cs and multiplayerStdLib.cs: the two copies below.
//   Kills carried by the player who made them are a proposal: no script we know does it.

// ---- settings: change them AFTER the exec ----
$bhm_most = 5;                  // the most one kill can be worth. 5: 1 2 3 4 5 5 5 ... 1: every kill 1 point. A whole
                                // number from 1 up; anything below counts as 1
$bhm_tell = 3;                  // from this many carried kills on, everybody is told: who carries them, brings them home or
                                // loses them. 0: never

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// The whole of your map's initScoreBoard().
function bhm_board()
{
   // left over from DMstdLib.cs's initScoreBoard(); the two Score columns name this library's functions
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
      $ScoreBoard::PlayerColumnFunction3 = "bhm_getPoints";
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
      $ScoreBoard::PlayerColumnFunction2 = "bhm_getPoints";
      $ScoreBoard::PlayerColumnFunction3 = "getKills";
      $ScoreBoard::PlayerColumnFunction4 = "getDeaths";
   }

   // Team ScoreBoard column headings
   $ScoreBoard::TeamColumnHeader1 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;

   // Team ScoreBoard column functions
   $ScoreBoard::TeamColumnFunction1 = "bhm_getTeamPoints";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamKills";
   $ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";

   bhm_start();

   // tell server to process all the scoreboard definitions defined above
   serverInitScoreBoard();
}

// From initScoreBoard(), which the game calls at each map load: everybody at 0, and the column "Carried" behind the
// others. A player who joins later starts empty by himself; so does every new vehicle.
function bhm_start()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %player.bhm_points = 0;
   }
   for (%bit = 1; %bit <= 8; %bit = %bit * 2)
      $bhm_teamPoints[%bit] = 0;

   // a wrong setting must not make kills worth nothing, or take points away
   $bhm_most = floor($bhm_most);
   $bhm_tell = floor($bhm_tell);
   if ($bhm_most < 1)
   {
      echo("bringHomeLib: $bhm_most must be a whole number from 1 up; it is now 1");
      $bhm_most = 1;
   }

   // the first free column: the board ends at the first empty header. Or ours, where a board does not clear the old one
   %c = 1;
   while ($ScoreBoard::PlayerColumnHeader[%c] != "" && $ScoreBoard::PlayerColumnFunction[%c] != "bhm_getCarried" && %c < 49)
      %c++;
   $ScoreBoard::PlayerColumnHeader[%c] = "Carried";
   $ScoreBoard::PlayerColumnFunction[%c] = "bhm_getCarried";
}

// At the end of the map's vehicle::onDestroyed().
function bhm_onDestroyed(%destroyed, %destroyer)
{
   if (%destroyed.bhm_dead)
      return;                                        // told a second time
   %destroyed.bhm_dead = 1;

   %lost = %destroyed.bhm_load;
   %destroyed.bhm_load = 0;
   if (bhm_big(%lost))
      say(0, 0, getHUDName(%destroyed) @ " lost " @ bhm_kills(%lost) @ " on the way home.");

   if (%destroyer == %destroyed)
      return;
   %player = playerManager::vehicleIdToPlayerNum(%destroyer);
   if (%player == 0)
      return;                                        // the computer, a building, a blast
   if (%destroyer.bhm_dead)
      return;                                        // his last shot: that vehicle brings nothing home any more
   if ($server::TeamPlay == true && getTeam(%destroyed) == getTeam(%destroyer))
      return;

   %destroyer.bhm_load++;
   %n = %destroyer.bhm_load;
   say(%player, 0, "You carry " @ bhm_kills(%n) @ ", worth " @ bhm_worth(%n) @ ". Drive onto a pad before you are destroyed.");
   if (%n == $bhm_tell)
      say(0, 0, getHUDName(%destroyer) @ " carries " @ bhm_kills(%n) @ ".");
}

// From Zen::onEnter(): somebody has driven onto a pad.
function bhm_onPad(%vehicle)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;                                        // the computer's
   %n = %vehicle.bhm_load;
   if (!%n || %vehicle.bhm_dead)
      return;
   %vehicle.bhm_load = 0;

   %points = bhm_value(%n);
   %player.bhm_points += %points;
   if ($server::TeamPlay == true)
   {
      %team = getTeam(%vehicle);
      for (%bit = 1; %bit <= 8; %bit = %bit * 2)
      {
         if (getTeamNameFromTeamId(%bit) == %team)
            $bhm_teamPoints[%bit] += %points;
      }
   }

   if (bhm_big(%n))
      say(0, 0, getHUDName(%vehicle) @ " brought home " @ bhm_kills(%n) @ ": " @ bhm_worth(%n) @ ".");
   else
      say(%player, 0, "Brought home: " @ bhm_kills(%n) @ ", " @ bhm_worth(%n) @ ".");
}

// ------------------------------------------------------------------------------------------------------------
// The scoreboard's functions
// ------------------------------------------------------------------------------------------------------------

function bhm_getPoints(%player)
{
   if (%player.bhm_points == "")
      return "0";
   return %player.bhm_points;
}

function bhm_getTeamPoints(%bit)
{
   return $bhm_teamPoints[%bit];
}

function bhm_getCarried(%player)
{
   %vehicle = playerManager::playerNumToVehicleId(%player);
   if (!%vehicle || !isObject(%vehicle))
      return "0";                                    // not in the field yet
   if (!%vehicle.bhm_load)
      return "0";
   return %vehicle.bhm_load;
}

// ------------------------------------------------------------------------------------------------------------
// Small helpers
// ------------------------------------------------------------------------------------------------------------

// The points for %n carried kills: 1 + 2 + 3 ..., each at most $bhm_most.
function bhm_value(%n)
{
   if (%n <= $bhm_most)
      return %n * (%n + 1) / 2;
   return $bhm_most * ($bhm_most + 1) / 2 + (%n - $bhm_most) * $bhm_most;
}

function bhm_big(%n)
{
   return ($bhm_tell > 0 && %n >= $bhm_tell);
}

function bhm_kills(%n)
{
   if (%n == 1)
      return "1 kill";
   return %n @ " kills";
}

function bhm_worth(%n)
{
   %points = bhm_value(%n);
   if (%points == 1)
      return "1 point";
   return %points @ " points";
}

// ------------------------------------------------------------------------------------------------------------
// The pads. All stock pads call this one function when a vehicle comes onto them; repairing and reloading is
// another one, Zen::work(), which stays as it is.
// ------------------------------------------------------------------------------------------------------------

function Zen::onEnter(%trigger, %object, %message, %isReady, %countdown)
{
   // left over from multiplayerStdLib.cs (1.000 and 1.004: the same), whole
   // %trigger has been entered
   // %object is the one who hit it
   // %message is a string to display (could be empty).
   // %isReady is a boolean -- if we report, do we tell if trigger is ready?
   // %countdown is a boolean -- if we report, and we tell player if trigger
   //   is ready, and trigger is not ready, do we tell player when trigger
   //   will be ready?
   
   // in all cases, this function will only send one message to the player,
   // since all of the above information will be concatenated.
   
   if(%message != "")
   {
      // the basic message
      %output = %message;
      
      // check for which soundfile we should play
      %soundFile = "";
      if(%message == *IDMULT_CHAT_HEALPAD)
      {
         %soundFile = "repair_ent.wav";
      }
      else if(%message == *IDMULT_CHAT_AMMOPAD)
      {
         %soundFile = "reload_ent.wav";
      }
      
      if(%isReady == true)
      {
         // make space for the next part
         %output = %output @ " ";
      
         // see whether or not it is ready
         if(
            %trigger.wait == false ||
            %trigger.wait == "" ||
            (%trigger.reset <= getCurrentTime())    
         )
         {
            // it's ready
            %output = %output @ *IDMULT_READY; 
         }
         else
         {
            %output = %output @ *IDMULT_NOT_READY;
            
            // trigger isn't ready, but do we display the countdown
            if(
               %countdown == true &&   // display countdown?
               %trigger.reset != ""    // is there one to display?
            )
            {
               %output = %output @ " " @ *IDMULT_READY_IN_1;
            
               // show the countdown
               %remaining = timeDifference(%trigger.reset, getCurrentTime());
               
               %output = %output @ %remaining @ *IDMULT_READY_IN_2;            
            }         
         }
      }
      
      // finally display the message
      %player = playerManager::vehicleIdToPlayerNum(%object);
      if(%player != 0)
      {
         say(%player, %trigger, %output, %soundFile);
      }
   }

   // added by bringHomeLib.cs: the kills brought home
   bhm_onPad(%object);
}
