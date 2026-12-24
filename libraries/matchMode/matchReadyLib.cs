// FILENAME: matchReadyLib.cs
//
// Ready, countdown, go. Players practise until they are ready; then a countdown runs, every vehicle is repaired and put
// on a drop point, all scores are 0, and the match begins. To say "ready" a player shuts down the reactor for a moment.
// Everybody reads who is still missing. One who never gets ready holds the others up for a minute, not longer.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (deathmatch, team deathmatch or capture the flag; on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("matchReadyLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change a setting below if you want it different. In a CTF map write  $mtm_ctf = true;
//   3. Write  mtm_readyStart("");  as the last line of your onMissionStart().
//   4. Write  mtm_readyStop();  as the last line of your onMissionEnd(). No such function in your map: copy
//      the one of the example map, logStandardMissionEnd(); in it included.
//   5. Copy multiplayerStdLib.cs's whole vehicle::onAttacked() into your map and write  mtm_readyHit(%this);  as its
//      last line. Without this line the practice shots do damage.
//   A whole map that does this: CTF_MatchMode.cs. Together with matchRoundsLib.cs: DM_MatchMode.cs.
//
//   The text in mtm_readyStart("") is script that runs at the go: mtm_readyStart("mtm_roundsStart(true);"); starts the
//   rounds of matchRoundsLib.cs. A game started so ends the map by itself: $mtm_matchMinutes is not used then.
//
// GOOD TO KNOW
//   * It uses the second of the three HUD timers. What goes together with it and what does not: README.md.
//   * Stay shut down for about 3 seconds, then power up again: the script looks only every 2 seconds.
//   * Once ready, a player stays ready, also in a new vehicle. Anything else that shuts a vehicle down counts as well.
//   * Players who are on the server but not in the game yet are waited for too, for the same minute.
//   * $server::TimeLimit runs from the first drop-in, so the practice uses it up. Give it more minutes than practice
//     and match together. $server::FragLimit counts practice kills too: leave it at 0.
//   * The next map load begins with practice again. A server whose list has only this map plays match after match.
//   * The final scores go into the mission log, if your server file names one in $missionLogFile.
//   * Computer vehicles are neither waited for nor put back. Against computer opponents set $mtm_readyPlayers = 1.
//
// WHERE IT COMES FROM
//   The ideas: the tournament mode of Starsiege Tribes (nothing counts until all are ready; who holds things up is
//   named; a countdown) and Tribes Arena (nobody can hold a match up for ever).
//   Orogogus and Kore, Starsiege_Hockey.cs: repair, reload and redrop() of everybody before a round.
//   Rock, RocksServerAdmin.cs: eight repairs 0.1 s apart. The race maps (RACE_BSH_Atlanta.cs): a repair at every hit
//   until the start. Dynamix, CTF_Circular_Logic.cs: a vehicle that is shut down gives a sign to the script.
//   Shutting down to say "ready" is a proposal: no script we know does it.
//
// WHAT IS NOT KNOWN
//   * Whether serverResetScores() in the middle of a map shows at once on the players' scoreboards. Dynamix calls it
//     at each map load only.
//   * Whether a vehicle reads as shut down in the first moments after a drop-in. The script waits until it has once seen
//     it running.
//   * Whether one very strong hit can still destroy a vehicle in practice: the repair comes before the damage.

$mtm_readySerial++;             // a new number at every load: what an older mission still had running stops itself
$mtm_readyFor = $server::Mission;   // the map this file is loaded for; the stock loadMission() sets the name on its right
$mtm_readyState = "";           // "" off, "practice", "count", "match", "over"

// ---- settings: change them AFTER the exec ----
$mtm_readyPlayers = 2;          // players needed to start a match; in team play they must be on two teams. 1: one is enough
$mtm_readyLongest = 60;         // seconds the others have after the first one is ready; then it starts all the same
$mtm_readyCount = 10;           // seconds of countdown: time to power up again
$mtm_matchMinutes = 10;         // minutes from the go to the end of the match; 0: the map ends as it always does
$mtm_ctf = false;               // true in a map with CTFstdLib.cs: flags and flag points start fresh too

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// The last line of onMissionStart(). %then: script text to run at the go, or "".
function mtm_readyStart(%then)
{
   $mtm_readySerial++;
   $mtm_readyThen = %then;
   $mtm_readyState = "practice";
   $mtm_readyEnd = 0;                                // when the longest wait is over; 0: nobody is ready yet
   $mtm_readyRemind = getSimTime() + 60;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);          // these marks stay on a player from map to map
      %p.mtm_ready = 0;
      %p.mtm_ran = 0;
      %p.mtm_here = 0;
   }
   if ($mtm_ctf == true)
      $scoringFreeze = true;                         // CTFstdLib.cs's own switch: no points for flags and kills
   schedule("mtm_readyLook(" @ $mtm_readySerial @ ");", 2);
}

// Is this scheduled text left over from an older map? A hosted game keeps such texts over a map change. A next map without
// this file does not raise the number, so the name is compared too.
function mtm_readyOld(%serial)
{
   return (%serial != $mtm_readySerial || $mtm_readyFor != $server::Mission);
}

// The last line of onMissionEnd().
function mtm_readyStop()
{
   if ($mtm_readyState != "")
      setHudTimer(0, 0, "", 2);                      // the clock does not go on into the next map
   $mtm_readySerial++;
   $mtm_readyState = "";
}

// The last line of the map's copy of vehicle::onAttacked().
function mtm_readyHit(%this)
{
   if ($mtm_readyState == "practice" || $mtm_readyState == "count" || $mtm_readyState == "over")
      healObject(%this, 50000);
}

// ------------------------------------------------------------------------------------------------------------
// Practice
// ------------------------------------------------------------------------------------------------------------

function mtm_readyField(%v)
{
   if (!%v || !isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;
   return true;
}

// Enough players for a match? Those count who have dropped in since the map began and are still on the server, so that
// nobody stops the clock by a visit to the vehicle bay.
function mtm_readyEnough()
{
   %n = 0;
   %teams = 0;
   %first = "";
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      if (%p.mtm_here)
      {
         %n++;
         %team = getTeam(%p);
         if (%teams == 0)
         {
            %first = %team;
            %teams = 1;
         }
         else if (%team != %first)
            %teams = 2;
      }
   }
   if (%n < 1 || %n < $mtm_readyPlayers)
      return false;
   if ($server::TeamPlay == true && $mtm_readyPlayers > 1 && %teams < 2)
      return false;
   return true;
}

// No event tells a script that a player shuts down, so this looks every 2 seconds while the practice lasts.
function mtm_readyLook(%serial)
{
   if (mtm_readyOld(%serial))
      return;
   if ($mtm_readyState == "match")
   {
      mtm_readyWatch();
      schedule("mtm_readyLook(" @ %serial @ ");", 5);
      return;
   }
   if ($mtm_readyState != "practice")
      return;                                        // the countdown runs, or the match is over

   %now = getSimTime();
   %ready = 0;
   %missing = 0;
   %names = "";
   %new = "";
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      %v = playerManager::playerNumToVehicleId(%p);
      if (mtm_readyField(%v))
      {
         if (!%p.mtm_here)
         {
            %p.mtm_here = 1;
            say(%p, 0, "<F2>Practice: no damage, no points. Shut down your reactor for 3 seconds to say you are ready for the match.");
            if ($mtm_readyEnd > 0)
               setHudTimer($mtm_readyEnd - %now, -1, "Get ready", 2, %p);
         }
         if (isShutdown(%v) != true)
            %p.mtm_ran = 1;
         else if (%p.mtm_ran && !%p.mtm_ready)
         {
            %p.mtm_ready = 1;
            if (%new != "")
               %new = %new @ ", ";
            %new = %new @ getName(%p);
         }
      }
      if (%p.mtm_ready)
         %ready++;
      else
      {
         %missing++;
         if (%missing == 1)
            %names = getName(%p);
         else if (%missing < 5)
            %names = %names @ ", " @ getName(%p);    // four names; the text stays short
      }
   }
   if (%missing > 4)
      %names = %names @ " and " @ (%missing - 4) @ " more";

   if (!mtm_readyEnough() || %ready == 0)
   {
      if (%new != "" && $server::TeamPlay == true && $mtm_readyPlayers > 1)
         say(0, 0, "<F2>Ready: " @ %new @ ". Waiting for players on two teams.");
      else if (%new != "")
         say(0, 0, "<F2>Ready: " @ %new @ ". Waiting for more players.");
      if ($mtm_readyEnd > 0)
         setHudTimer(0, 0, "", 2);                   // somebody left: the clock is off again
      $mtm_readyEnd = 0;
      if (%now > $mtm_readyRemind)
      {
         $mtm_readyRemind = %now + 60;
         if (mtm_readyEnough())
            say(0, 0, "<F2>Nobody is ready yet. Shut down your reactor for 3 seconds to say you are ready.");
      }
      schedule("mtm_readyLook(" @ %serial @ ");", 2);
      return;
   }

   if ($mtm_readyEnd == 0)
   {
      $mtm_readyEnd = %now + $mtm_readyLongest;
      if (%missing > 0)
         setHudTimer($mtm_readyLongest, -1, "Get ready", 2);
   }
   if (%missing > 0 && %now < $mtm_readyEnd)
   {
      if (%new != "")
         say(0, 0, "<F2>Ready: " @ %new @ ". Holding things up: " @ %names @ ".");
      schedule("mtm_readyLook(" @ %serial @ ");", 2);
      return;
   }

   if (%missing > 0)
      say(0, 0, "<F2>We start without waiting for " @ %names @ ".");
   say(0, 0, "<F2>The match begins in " @ $mtm_readyCount @ " seconds. Power up!");
   setHudTimer($mtm_readyCount, -1, "Match begins", 2);
   $mtm_readyState = "count";
   schedule("mtm_readyGo(" @ %serial @ ");", $mtm_readyCount);
}

// ------------------------------------------------------------------------------------------------------------
// The match
// ------------------------------------------------------------------------------------------------------------

function mtm_readyGo(%serial)
{
   if (mtm_readyOld(%serial))
      return;
   $mtm_readyEnd = 0;
   if (!mtm_readyEnough())
   {
      $mtm_readyState = "practice";                  // who was ready still is
      say(0, 0, "<F2>Too few players are left. The practice goes on.");
      setHudTimer(0, 0, "", 2);
      mtm_readyLook(%serial);
      return;
   }

   if ($mtm_ctf == true)
      mtm_readyFlags();
   serverResetScores();
   $mtm_readyState = "";
   setHudTimer(0, 0, "", 2);

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      %p.mtm_here = 0;                               // the clock is still to be shown to this one
      %v = playerManager::playerNumToVehicleId(%p);
      if (mtm_readyField(%v))
      {
         %p.mtm_here = 1;
         reDrop(%v);
         // Rock's way: eight repairs, 0.1 s apart, then the ammunition
         for (%k = 0; %k < 8; %k++)
            schedule("healObject(" @ %v @ ", 50000);", %k * 0.1);
         schedule("reloadObject(" @ %v @ ", 50000);", 0.8);
      }
   }
   say(0, 0, "<F2>Go!");

   if ($mtm_readyThen != "")
   {
      eval($mtm_readyThen);
      return;
   }
   if ($mtm_matchMinutes > 0)
   {
      $mtm_readyState = "match";
      $mtm_readyAlone = 0;
      $mtm_readyEnd = getSimTime() + $mtm_matchMinutes * 60;
      setHudTimer($mtm_matchMinutes * 60, -1, "Match", 2);
      schedule("mtm_readyOver(" @ %serial @ ");", $mtm_matchMinutes * 60);
      schedule("mtm_readyLook(" @ %serial @ ");", 5);
   }
}

// Capture the flag: who carries a flag gives it back, and all that CTFstdLib.cs counts starts at 0.
function mtm_readyFlags()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      %p.carriersKilled = 0;
      %p.flagsCollected = 0;
      %p.genericKills = 0;
      %v = playerManager::playerNumToVehicleId(%p);
      if (mtm_readyField(%v))
      {
         if (dataRetrieve(%v, "hasFlag") != "")
            playerDropsFlag(%v);
      }
   }
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
   {
      %color = teamToColor(getTeamNameFromTeamId(%bit));
      dataStore(0, strcat(%color, "FlagsCollected"), 0);
      dataStore(0, strcat(%color, "CarriersKilled"), 0);
   }
   $scoringFreeze = false;
}

// During the match, every 5 seconds: the clock for those who came late, and the end when nobody is left to fight.
function mtm_readyWatch()
{
   %now = getSimTime();
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      if (!%p.mtm_here)
      {
         if (mtm_readyField(playerManager::playerNumToVehicleId(%p)))
         {
            %p.mtm_here = 1;
            setHudTimer($mtm_readyEnd - %now, -1, "Match", 2, %p);
         }
      }
   }
   // On the server is enough here: one who is choosing a vehicle will be back.
   // $mtm_readyPlayers is needed for the start only: of four, three may play on.
   %need = 2;
   if ($mtm_readyPlayers < 2)
      %need = 1;
   if (%count >= %need && mtm_readyTeams() > 1)
      $mtm_readyAlone = 0;
   else if ($mtm_readyAlone == 0)
      $mtm_readyAlone = %now + 60;                   // a minute for somebody to come back
   else if (%now > $mtm_readyAlone)
      mtm_readyOver($mtm_readySerial);
}

// How many teams have a player on the server; without team play, or when one player is enough, always 2.
function mtm_readyTeams()
{
   if ($server::TeamPlay != true || $mtm_readyPlayers < 2)
      return 2;
   %teams = 0;
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
   {
      if (getNumberOfPlayersOnTeam(%bit) > 0)
         %teams++;
   }
   return %teams;
}

// The best score wins, as the stock scoreboard counts it.
function mtm_readyOver(%serial)
{
   if (mtm_readyOld(%serial) || $mtm_readyState != "match")
      return;
   $mtm_readyState = "over";
   if ($mtm_ctf == true)
   {
      if ($scoringFreeze == true)
         return;                                     // the last flag is home: winEvent() is ending the map already
      $scoringFreeze = true;
   }
   %who = "";
   %best = 0;
   %same = 0;
   if ($server::TeamPlay == true)
   {
      for (%bit = 1; %bit < 9; %bit = %bit * 2)
      {
         if (getNumberOfPlayersOnTeam(%bit) > 0)
         {
            %score = getTeamScore(%bit);
            if (%who == "" || %score > %best)
            {
               %who = getTeamNameFromTeamId(%bit);
               %best = %score;
               %same = 0;
            }
            else if (%score == %best)
               %same = 1;
         }
      }
   }
   else
   {
      %count = playerManager::getPlayerCount();
      for (%i = 0; %i < %count; %i++)
      {
         %p = playerManager::getPlayerNum(%i);
         %score = getPlayerScore(%p);
         if (%i == 0 || %score > %best)
         {
            %who = getName(%p);
            %best = %score;
            %same = 0;
         }
         else if (%score == %best)
            %same = 1;
      }
   }
   if (%same)
      %text = "The match is a draw. Best score: " @ %best;
   else
      %text = %who @ " wins the match. Score: " @ %best;
   if (%who != "")
   {
      messageBox(0, %text);
      echo("matchMode: ", %text);
      missionLog(%text);
   }
   setHudTimer(0, 0, "", 2);
   schedule("mtm_readyNext(" @ %serial @ ");", 10);  // as long as CTFstdLib.cs's winEvent(): the box is read
}

function mtm_readyNext(%serial)
{
   if (!mtm_readyOld(%serial))
      missionEndConditionMet();
}
