// FILENAME: matchRoundsLib.cs
//
// A match in rounds. The last one (or the last team) with a vehicle wins the round, and the best of five rounds wins the
// match. When the time of a round is up, sudden death: the next hit destroys. Who is out drives on at a place far away
// from the round, against the others who are out, and is back in the next round.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; an empty server, texts: 2026-12-24
//
// HOW TO USE IT (deathmatch, team deathmatch or capture the flag; on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("matchRoundsLib.cs");  after the exec of the stock libraries.
//   2. After the exec, choose the kind of round and change a setting below if you want it different:
//         $mtm_roundKind = "last";     the last one or the last team alive wins the round (deathmatch, team deathmatch)
//         $mtm_roundKind = "third";    deathmatch for 4 and more: after each round the third with the fewest kills is out
//                                      of the match. Destroyed vehicles come back. The last two fight a final
//         $mtm_roundKind = "flag";     capture the flag: the first flag brought home wins the round. Destroyed vehicles
//                                      come back until sudden death
//   3. Write  mtm_roundsStart(false);  as the last line of your onMissionStart().
//   4. Write  mtm_roundsStop();  as the last line of your onMissionEnd(). No such function in your map: copy
//      the one of the example map, logStandardMissionEnd(); in it included.
//   5. Copy multiplayerStdLib.cs's whole vehicle::onAttacked() into your map and write  mtm_roundHit(%this, %attacker);
//      as its last line. Without this line there is no sudden death, and shots between the rounds do damage.
//   Together with matchReadyLib.cs, which waits until all are ready: in place of step 3 write
//         mtm_readyStart("mtm_roundsStart(true);");
//   A whole map that does this: DM_MatchMode.cs.
//
// GOOD TO KNOW
//   * It uses the second of the three HUD timers. What goes together with it and what does not: README.md.
//   * The first round begins when two sides have a vehicle on the field. Who drops in during the first 15 seconds of a
//     round is in it too.
//   * Who stays away does not hold the others up: after 30 seconds the one who is there gets the round. When
//     no opponent is on the server for 30 seconds, the match is over.
//   * A round lasts 4 minutes at most. If then more than one is left: the team with more vehicles wins it. As many on
//     both sides, or a deathmatch: nobody does. So hiding wins no round.
//   * A deathmatch map becomes a team match by the server file alone: $server::TeamPlay = true;
//   * The scoreboard gets one column more, "Rounds" (with "third": "Match", in or out). The Kills column counts the
//     shots of those who are out too; the rounds do not.
//   * In sudden death a collision with an enemy counts as a hit.
//   * Who leaves the server and comes back begins with no round won.
//   * $server::TimeLimit must be longer than the whole match (best of five: 25 minutes), $server::FragLimit 0. At the
//     end of the match this library ends the map.
//   * Computer vehicles count for no side. For players against the computer this is the wrong library.
//   * "third" does not work in team play, "flag" not without CTFstdLib.cs: "last" is played there.
//   * Who is out first is alone at the place for those who are out until a second one comes.
//
// WHERE IT COMES FROM
//   The ideas: CyberGladiators (bouts; when the clock has run out, the first hit decides) and Trophy Bass 4 (after
//   each round the last ones drop out, the final starts fresh).
//   Elimination.cs (no author named in it): the teams alive are counted. Orogogus and Kore, Starsiege_Hockey.cs: repair,
//   reload and redrop() between rounds. Rock, RocksServerAdmin.cs: eight repairs 0.1 s apart. The race maps
//   (RACE_BSH_Atlanta.cs): a repair at every hit until the start.
//   Rounds that are counted, sudden death and the place for those who are out are proposals: no script we know has them.
//
// WHAT IS NOT KNOWN
//   * The place for those who are out is worked out from the map: 1800 m outside of the drop points (1260 m on a few
//     tight maps; the common weapons reach 1200 m), where the ground is nearly level. Whether
//     a building stands there is not known to the script. If you do not like the place it takes, name one with
//     $mtm_sideX and $mtm_sideY. The console says where it is.
//   * Whether three minutes are enough on a big map for the last ones to find each other.
//   * Whether a repair in the moment of a hit saves a vehicle from one very strong hit: it comes before the damage.

$mtm_roundSerial++;             // a new number at every load: what an older mission still had running stops itself
$mtm_roundFor = $server::Mission;   // the map this file is loaded for; the stock loadMission() sets the name on its right
$mtm_roundState = "";           // "" off, "wait", "pause", "on", "sudden", "over"

// ---- settings: change them AFTER the exec ----
$mtm_roundKind = "last";        // "last", "third" or "flag", see above
$mtm_bestOf = 5;                // so many rounds at most; the match ends as soon as nobody can catch up. Not for "third"
$mtm_roundTime = 180;           // seconds until sudden death ("third": until the round ends)
$mtm_suddenTime = 60;           // seconds of sudden death
$mtm_roundPause = 10;           // seconds between two rounds
$mtm_sideX = "";                // the place for those who are out, map coordinates; both "": it is worked out
$mtm_sideY = "";

// ---- numbers of the library itself, all chosen here ----
$mtm_roundOpen = 15;            // seconds in which a new vehicle still joins the round
$mtm_roundWait = 30;            // seconds after which one who is alone gets the round
$mtm_sideOff = 1800;            // metres from the outermost drop points to the place for those who are out
$mtm_sideLeash = 300;           // metres from its middle; who goes farther is put back

// the four sides of the map, then the four corners
$mtm_dx[0] = 1;    $mtm_dy[0] = 0;
$mtm_dx[1] = -1;   $mtm_dy[1] = 0;
$mtm_dx[2] = 0;    $mtm_dy[2] = 1;
$mtm_dx[3] = 0;    $mtm_dy[3] = -1;
$mtm_dx[4] = 1;    $mtm_dy[4] = 1;
$mtm_dx[5] = -1;   $mtm_dy[5] = 1;
$mtm_dx[6] = 1;    $mtm_dy[6] = -1;
$mtm_dx[7] = -1;   $mtm_dy[7] = -1;

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// The last line of onMissionStart(): mtm_roundsStart(false). From matchReadyLib.cs's go: mtm_roundsStart(true), and the
// first round begins in the same moment.
function mtm_roundsStart(%now)
{
   $mtm_roundSerial++;
   $mtm_roundNo = 0;
   $mtm_roundAlone = 0;                              // since when only one side is on the server
   $mtm_final = false;                               // the last two of "third"
   $mtm_closed = false;                              // "third": nobody new can come in any more
   $mtm_roundGo = %now;                              // true: all have had their time to get ready
   if ($mtm_roundKind != "last" && $mtm_roundKind != "third" && $mtm_roundKind != "flag")
   {
      echo("matchMode: no such kind of round: ", $mtm_roundKind);
      $mtm_roundKind = "last";
   }
   if ($mtm_roundKind == "third" && $server::TeamPlay == true)
   {
      echo("matchMode: \"third\" is for deathmatch; \"last\" is played");
      $mtm_roundKind = "last";
   }
   if ($mtm_roundKind == "flag" && ($server::TeamPlay != true || $teamFlagPoints == ""))
   {
      echo("matchMode: \"flag\" needs team play and CTFstdLib.cs; \"last\" is played");
      $mtm_roundKind = "last";
   }
   if ($mtm_roundKind == "flag")
   {
      if ($maxFlagCount != 999)
         $mtm_flagCount = $maxFlagCount;             // mtm_roundsStop() puts it back
      $maxFlagCount = 999;                           // CTFstdLib.cs would end the map
      $scoringFreeze = true;                         // no points before the first round: mtm_roundFlags() ends it
   }
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
      $mtm_teamWon[%bit] = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);          // these marks stay on a player from map to map
      %p.mtm_won = 0;
      %p.mtm_in = 0;                                 // plays in this round
      %p.mtm_lost = 0;                               // was destroyed in this round and is out of it
      %p.mtm_cut = 0;                                // "third": out of the match
      %p.mtm_seat = 0;
      %p.mtm_veh = 0;
      %p.mtm_told = 0;
   }
   mtm_roundBoard();
   mtm_sideFind();
   mtm_roundToWait();
   if (%now == true && mtm_roundSides("field") > 1)
      mtm_roundBegin(true);
   schedule("mtm_roundLook(" @ $mtm_roundSerial @ ");", 1);
}

// Is this scheduled text left over from an older map? A hosted game keeps such texts over a map change. A next map without
// this file does not raise the number, so the name is compared too.
function mtm_roundOld(%serial)
{
   return (%serial != $mtm_roundSerial || $mtm_roundFor != $server::Mission);
}

// The last line of onMissionEnd().
function mtm_roundsStop()
{
   if ($mtm_roundState != "")
   {
      setHudTimer(0, 0, "", 2);                      // the clock does not go on into the next map
      if ($mtm_roundKind == "flag")
         $maxFlagCount = $mtm_flagCount;
   }
   $mtm_roundSerial++;
   $mtm_roundState = "";
}

// The last line of the map's copy of vehicle::onAttacked().
function mtm_roundHit(%this, %attacker)
{
   if ($mtm_roundState == "wait" || $mtm_roundState == "pause" || $mtm_roundState == "over")
      healObject(%this, 50000);
   if ($mtm_roundState != "sudden" || %this == %attacker)
      return;
   %p = playerManager::vehicleIdToPlayerNum(%this);
   %q = playerManager::vehicleIdToPlayerNum(%attacker);
   if (%p == 0 || %q == 0)
      return;
   if (!%p.mtm_in || !%q.mtm_in || mtm_sideOf(%p) == mtm_sideOf(%q))
      return;
   // a moment later: then the hit itself has landed, and the kill is the shooter's
   schedule("mtm_roundStrike(" @ %this @ ", " @ $mtm_roundNo @ ", " @ $mtm_roundSerial @ ");", 0.1);
}

function mtm_roundStrike(%v, %no, %serial)
{
   if (!mtm_roundOld(%serial) && %no == $mtm_roundNo && $mtm_roundState == "sudden" && mtm_roundField(%v))
      healObject(%v, -50000);
}

// ------------------------------------------------------------------------------------------------------------
// The scoreboard: one column more
// ------------------------------------------------------------------------------------------------------------

function mtm_roundBoard()
{
   if ($server::TeamPlay == true)
   {
      %n = 1;
      while (%n < 40 && $ScoreBoard::TeamColumnHeader[%n] != "" && $ScoreBoard::TeamColumnFunction[%n] != "mtm_getTeamRounds")
         %n++;
      $ScoreBoard::TeamColumnHeader[%n] = "Rounds";
      $ScoreBoard::TeamColumnFunction[%n] = "mtm_getTeamRounds";
   }
   else
   {
      %n = 1;
      while (%n < 40 && $ScoreBoard::PlayerColumnHeader[%n] != "" && $ScoreBoard::PlayerColumnFunction[%n] != "mtm_getRounds")
         %n++;
      $ScoreBoard::PlayerColumnHeader[%n] = "Rounds";
      if ($mtm_roundKind == "third")
         $ScoreBoard::PlayerColumnHeader[%n] = "Match";
      $ScoreBoard::PlayerColumnFunction[%n] = "mtm_getRounds";
   }
   serverInitScoreBoard();
}

function mtm_getRounds(%p)
{
   if ($mtm_roundKind == "third")
   {
      if (%p.mtm_cut)
         return "out";
      return "in";
   }
   if (%p.mtm_won)
      return %p.mtm_won;
   return 0;
}

function mtm_getTeamRounds(%bit)
{
   return $mtm_teamWon[%bit];
}

// ------------------------------------------------------------------------------------------------------------
// Sides: in team play a team's bit (1, 2, 4, 8), else the player ID
// ------------------------------------------------------------------------------------------------------------

function mtm_roundField(%v)
{
   if (!%v || !isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;
   return true;
}

function mtm_sideOf(%p)
{
   if ($server::TeamPlay != true)
      return %p;
   %team = getTeam(%p);
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
   {
      if (%team == getTeamNameFromTeamId(%bit))
         return %bit;
   }
   return 0;
}

function mtm_sideName(%side)
{
   if ($server::TeamPlay == true)
      return getTeamNameFromTeamId(%side);
   return getName(%side);
}

// How many sides there are among the players %what: "in" (they play this round), "field" (they have a vehicle), "here"
// (they are on the server). Who is out of the match is never counted. $mtm_sideTop is the side with the most players of
// them, 0 when two have as many.
function mtm_roundSides(%what)
{
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
      $mtm_sideCount[%bit] = 0;
   %sides = 0;
   %most = 0;
   $mtm_sideTop = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      %take = false;
      if (!%p.mtm_cut)
      {
         if (%what == "here")
            %take = true;
         else if (%what == "in" && %p.mtm_in)
            %take = true;
         else if (%what == "field")
            %take = mtm_roundField(playerManager::playerNumToVehicleId(%p));
      }
      %side = mtm_sideOf(%p);
      if (%take && %side != 0)                       // 0: a player who is in none of the four teams
      {
         %n = 1;
         if ($server::TeamPlay == true)
         {
            $mtm_sideCount[%side]++;
            %n = $mtm_sideCount[%side];
         }
         if (%n == 1)
            %sides++;
         if (%n > %most)
         {
            %most = %n;
            $mtm_sideTop = %side;
         }
         else if (%n == %most)
            $mtm_sideTop = 0;
      }
   }
   return %sides;
}

// ------------------------------------------------------------------------------------------------------------
// The rounds
// ------------------------------------------------------------------------------------------------------------

// Does a destroyed vehicle come back into the round?
function mtm_roundBack()
{
   if ($mtm_roundKind == "third" && !$mtm_final)
      return true;
   return ($mtm_roundKind == "flag" && $mtm_roundState != "sudden");
}

function mtm_roundToWait()
{
   $mtm_roundState = "wait";
   $mtm_roundUntil = getSimTime() + $mtm_roundWait;
   mtm_roundClocks();
}

function mtm_roundToPause()
{
   $mtm_roundState = "pause";
   $mtm_roundUntil = getSimTime() + $mtm_roundPause;
   mtm_roundClocks();
}

// The clock of one player, or off.
function mtm_roundClock(%p)
{
   %left = $mtm_roundUntil - getSimTime();
   if ($mtm_roundState == "on")
      setHudTimer(%left, -1, "Round " @ $mtm_roundNo, 2, %p);
   else if ($mtm_roundState == "sudden")
      setHudTimer(%left, -1, "Sudden death", 2, %p);
   else if ($mtm_roundState == "pause")
      setHudTimer(%left, -1, "Next round", 2, %p);
   else
      setHudTimer(0, 0, "", 2, %p);
}

function mtm_roundClocks()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      mtm_roundClock(playerManager::getPlayerNum(%i));
}

// %placed: everybody has just been repaired and put on a drop point.
function mtm_roundBegin(%placed)
{
   $mtm_roundNo++;
   if ($mtm_roundKind == "third" && mtm_roundSides("here") < 3)
      $mtm_final = true;
   if ($mtm_roundKind == "flag")
      mtm_roundFlags();
   if ($mtm_roundNo == 1)
      serverResetScores();
   $mtm_roundState = "on";
   $mtm_roundUntil = getSimTime() + $mtm_roundTime;
   $mtm_roundShut = getSimTime() + $mtm_roundOpen;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      %v = playerManager::playerNumToVehicleId(%p);
      %p.mtm_in = 0;
      %p.mtm_lost = 0;
      %p.mtm_kills = getKills(%p);
      %p.mtm_deaths = getDeaths(%p);
      if (!%p.mtm_cut && mtm_roundField(%v))
      {
         %p.mtm_in = 1;
         %p.mtm_veh = %v;
         if (%placed != true)
            mtm_roundFresh(%v);
      }
   }
   mtm_roundClocks();
   if ($mtm_final)
      say(0, 0, "<F2>The final. Go!");
   else
      say(0, 0, "<F2>Round " @ $mtm_roundNo @ ". Go!");
}

// Rock's way: eight repairs, 0.1 s apart, then the ammunition.
function mtm_roundFresh(%v)
{
   reDrop(%v);
   for (%k = 0; %k < 8; %k++)
      schedule("healObject(" @ %v @ ", 50000);", %k * 0.1);
   schedule("reloadObject(" @ %v @ ", 50000);", 0.8);
}

// Capture the flag: who carries a flag gives it back, and the flags brought home are counted from 0.
function mtm_roundFlags()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %v = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i));
      if (mtm_roundField(%v))
      {
         if (dataRetrieve(%v, "hasFlag") != "")
            playerDropsFlag(%v);
      }
   }
   for (%bit = 1; %bit < 9; %bit = %bit * 2)
      dataStore(0, strcat(teamToColor(getTeamNameFromTeamId(%bit)), "FlagsCollected"), 0);
   $scoringFreeze = false;
}

// Once a second from the start to the end. One look for all: players who leave, vehicles that are lost or new, who has
// gone too far from the place for those who are out, a flag brought home. Three of these have no event.
function mtm_roundLook(%serial)
{
   if (mtm_roundOld(%serial) || $mtm_roundState == "over" || $mtm_roundState == "")
      return;
   schedule("mtm_roundLook(" @ %serial @ ");", 1);

   %now = getSimTime();
   %count = playerManager::getPlayerCount();
   if (%count == 0)
   {
      if ($mtm_roundNo > 0 || $mtm_roundGo == true)
      {
         $mtm_roundSerial++;                         // all have gone: the next ones find a new match
         if ($mtm_roundGo == true && $mtm_readyFor == $server::Mission && $mtm_readyThen != "")
         {
            mtm_roundsStop();                        // matchReadyLib.cs had started the rounds: practice and "ready" again
            for (%bit = 1; %bit < 9; %bit = %bit * 2)
               $mtm_teamWon[%bit] = 0;               // the scoreboard goes on showing them
            mtm_readyStart($mtm_readyThen);          // cs_lint: ok, only when that file is there
         }
         else
            mtm_roundsStart(false);
      }
      return;
   }
   %play = ($mtm_roundState == "on" || $mtm_roundState == "sudden");
   %back = mtm_roundBack();
   for (%i = 0; %i < %count; %i++)
      mtm_roundPlayer(playerManager::getPlayerNum(%i), %play, %back, %now);

   %here = mtm_roundSides("here");
   if ($mtm_roundNo > 0)
   {
      if (%here > 1)
         $mtm_roundAlone = 0;
      else if ($mtm_roundAlone == 0)
         $mtm_roundAlone = %now + $mtm_roundWait;    // whose connection broke may come back
      else if (%now >= $mtm_roundAlone)
      {
         say(0, 0, "<F2>No opponent is left.");
         mtm_roundsOver($mtm_sideTop);
         return;
      }
   }

   if ($mtm_roundState == "wait")
   {
      %sides = mtm_roundSides("field");
      if (%sides > 1)
         mtm_roundToPause();
      else if (%sides == 0 || ($mtm_roundNo == 0 && (!$mtm_roundGo || %here < 2)))
         $mtm_roundUntil = %now + $mtm_roundWait;    // nobody is out there, or no match has begun yet
      else if (%now >= $mtm_roundUntil)
      {
         if ($mtm_roundKind == "third")
         {
            if (%here > 2)
            {
               mtm_roundBegin(false);                // the others can still come in
               return;
            }
            $mtm_final = true;
         }
         $mtm_roundNo++;
         mtm_roundOver($mtm_sideTop);
      }
      return;
   }
   if ($mtm_roundState == "pause")
   {
      if (%now < $mtm_roundUntil)
         return;
      if (mtm_roundSides("field") > 1)
         mtm_roundBegin(false);
      else
         mtm_roundToWait();
      return;
   }

   // the round is on
   if ($mtm_roundKind == "flag")
   {
      for (%bit = 1; %bit < 9; %bit = %bit * 2)
      {
         if (dataRetrieve(0, strcat(teamToColor(getTeamNameFromTeamId(%bit)), "FlagsCollected")) > 0)
         {
            mtm_roundOver(%bit);
            return;
         }
      }
   }
   if (!%back)
   {
      if (mtm_roundSides("in") < 2)
      {
         mtm_roundOver($mtm_sideTop);                // 0 when nobody is left: a draw
         return;
      }
   }
   if (%now < $mtm_roundUntil)
      return;
   if ($mtm_roundKind == "third" && !$mtm_final)
      mtm_roundThird();
   else if ($mtm_roundState == "on")
   {
      $mtm_roundState = "sudden";
      $mtm_roundUntil = %now + $mtm_suddenTime;
      mtm_roundClocks();
      say(0, 0, "<F2>Sudden death: the next hit destroys!");
   }
   else
   {
      mtm_roundSides("in");
      if ($server::TeamPlay == true)
         mtm_roundOver($mtm_sideTop);
      else
         mtm_roundOver(0);
   }
}

// One player at one look.
function mtm_roundPlayer(%p, %play, %back, %now)
{
   if ($mtm_roundKind == "third" && %p.mtm_seat != $mtm_roundSerial)
   {
      if ($mtm_closed)
         %p.mtm_cut = 1;                             // came when the first ones were out already
      %p.mtm_seat = $mtm_roundSerial;
   }
   %v = playerManager::playerNumToVehicleId(%p);
   %on = mtm_roundField(%v);
   %new = (%on && %p.mtm_veh != %v);
   if (%play && %p.mtm_in && !%back && (!%on || %new))
   {
      %p.mtm_in = 0;
      %p.mtm_lost = 1;
   }
   if (%new)
   {
      %p.mtm_veh = %v;
      mtm_roundClock(%p);
      if ($mtm_roundNo == 0 && $mtm_roundState == "wait" && !%p.mtm_told)
      {
         %p.mtm_told = -2;
         say(%p, 0, "<F2>A match in rounds. The first one begins when an opponent is here too. Until then: no damage.");
      }
   }
   if (!%on)
      return;
   if (%play && !%p.mtm_in && !%p.mtm_lost && !%p.mtm_cut)
   {
      if (%back || %now < $mtm_roundShut)
         %p.mtm_in = 1;
   }
   if (%p.mtm_cut || (%play && !%p.mtm_in))
      mtm_sideKeep(%p, %v);
}

// %side has won the round; 0: nobody.
function mtm_roundOver(%side)
{
   if ($mtm_roundKind == "flag")
      $scoringFreeze = true;                         // CTFstdLib.cs's own switch: no flag counts in the pause
   if ($mtm_final)
   {
      mtm_roundsOver(%side);
      return;
   }
   if (%side == 0)
      say(0, 0, "<F2>Nobody wins round " @ $mtm_roundNo @ ".");
   else
   {
      if ($server::TeamPlay == true)
      {
         $mtm_teamWon[%side]++;
         %has = $mtm_teamWon[%side];
      }
      else
      {
         %side.mtm_won++;
         %has = %side.mtm_won;
      }
      say(0, 0, "<F2>" @ mtm_sideName(%side) @ " wins round " @ $mtm_roundNo @ ". Rounds won: " @ %has @ ".");
   }

   // the two best, and whether the second can still catch up
   %best = 0;
   %second = 0;
   %lead = 0;
   if ($server::TeamPlay == true)
   {
      for (%bit = 1; %bit < 9; %bit = %bit * 2)
      {
         %has = $mtm_teamWon[%bit];
         if (%has > %best)
         {
            %second = %best;
            %best = %has;
            %lead = %bit;
         }
         else if (%has > %second)
            %second = %has;
      }
   }
   else
   {
      %count = playerManager::getPlayerCount();
      for (%i = 0; %i < %count; %i++)
      {
         %p = playerManager::getPlayerNum(%i);
         %has = mtm_getRounds(%p);
         if (%has > %best)
         {
            %second = %best;
            %best = %has;
            %lead = %p;
         }
         else if (%has > %second)
            %second = %has;
      }
   }
   %left = $mtm_bestOf - $mtm_roundNo;
   if (%best - %second > %left)
      mtm_roundsOver(%lead);
   else if (%left < 1)
      mtm_roundsOver(0);
   else
      mtm_roundToPause();
}

// "third": the third with the fewest kills in this round is out of the match; at least one, and two are left at least.
function mtm_roundThird()
{
   %n = mtm_roundSides("here");
   %out = floor(%n / 3);
   if (%out < 1)
      %out = 1;
   if (%n - %out < 2)
      %out = %n - 2;
   %names = "";
   %count = playerManager::getPlayerCount();
   for (%k = 0; %k < %out; %k++)
   {
      // The lowest one. With as many kills the one with more deaths goes; without a kill or with the same the lot decides,
      // so that hiding is not better than fighting without luck. Who was not on the field at all goes before them.
      %pick = 0;
      %low = 0;
      %same = 0;
      for (%i = 0; %i < %count; %i++)
      {
         %p = playerManager::getPlayerNum(%i);
         if (!%p.mtm_cut)
         {
            %did = (getKills(%p) - %p.mtm_kills) * 100;
            if (%did > 0)
               %did = %did - (getDeaths(%p) - %p.mtm_deaths);
            else
               %did = 0;
            if (!%p.mtm_in)
               %did = -1;
            if (%pick == 0 || %did < %low)
            {
               %pick = %p;
               %low = %did;
               %same = 1;
            }
            else if (%did == %low)
            {
               %same++;
               if (randomInt(1, %same) == 1)
                  %pick = %p;
            }
         }
      }
      %pick.mtm_cut = 1;
      %pick.mtm_in = 0;
      if (%k > 0)
         %names = %names @ ", ";
      %names = %names @ getName(%pick);
   }
   $mtm_closed = true;
   if (%out > 0)                                     // two are left already when somebody has gone in this round
      say(0, 0, "<F2>Out after round " @ $mtm_roundNo @ ": " @ %names @ ". Still in: " @ (%n - %out) @ ".");
   mtm_roundToPause();
}

function mtm_roundsOver(%side)
{
   $mtm_roundState = "over";
   mtm_roundClocks();
   if (%side == 0)
      %text = "The match is a draw.";
   else
   {
      %text = mtm_sideName(%side) @ " wins the match.";
      if ($mtm_roundKind != "third")
      {
         if ($server::TeamPlay == true)
            %text = %text @ " Rounds won: " @ $mtm_teamWon[%side];
         else
            %text = %text @ " Rounds won: " @ mtm_getRounds(%side);
      }
   }
   messageBox(0, %text);
   echo("matchMode: ", %text);
   missionLog(%text);
   schedule("mtm_roundsNext(" @ $mtm_roundSerial @ ");", 10);    // as long as CTFstdLib.cs's winEvent(): the box is read
}

function mtm_roundsNext(%serial)
{
   if (!mtm_roundOld(%serial))
      missionEndConditionMet();
}

// ------------------------------------------------------------------------------------------------------------
// The place for those who are out (a proposal)
// ------------------------------------------------------------------------------------------------------------

// Once at the start: the box round the drop points of the map, then the first nearly level place outside of it.
function mtm_sideFind()
{
   $mtm_sideKnown = false;
   if (strlen($mtm_sideX) != 0 && strlen($mtm_sideY) != 0)
   {
      $mtm_atX = $mtm_sideX;
      $mtm_atY = $mtm_sideY;
      $mtm_sideKnown = true;
      return;
   }
   %n = 0;
   %from = 0;                                        // deathmatch: DropPointGroup
   %to = 0;
   if ($server::TeamPlay == true)
   {
      %from = 1;                                     // the teams: DropPointGroup1 to 4
      %to = 4;
   }
   for (%g = %from; %g <= %to; %g++)
   {
      %path = "MissionGroup/DropPointGroup";
      if (%g > 0)
         %path = %path @ %g;
      %group = getObjectId(%path);
      if (%group != "" && isObject(%group))
      {
         %walk = 0;
         %o = getNextObject(%group, 0);
         while (%o != 0 && %walk < 64)               // a walk is bounded: one that never ended has hung a server
         {
            %x = getPosition(%o, x);
            %y = getPosition(%o, y);
            if (%n == 0 || %x < %x1)
               %x1 = %x;
            if (%n == 0 || %x > %x2)
               %x2 = %x;
            if (%n == 0 || %y < %y1)
               %y1 = %y;
            if (%n == 0 || %y > %y2)
               %y2 = %y;
            %n++;
            %walk++;
            %o = getNextObject(%group, %o);
         }
      }
   }
   // three times round the map: on a mountainous one steeper ground is taken the second time, steeper and
   // nearer ground the third time
   for (%k = 0; %k < 24 && %n > 0; %k++)
   {
      %i = %k % 8;
      %steep = 20;
      %off = $mtm_sideOff;
      if (%k > 7)
         %steep = 40;
      if (%k > 15)
      {
         %steep = 60;
         %off = $mtm_sideOff * 0.7;
      }
      %x = (%x1 + %x2) / 2 + $mtm_dx[%i] * ((%x2 - %x1) / 2 + %off);
      %y = (%y1 + %y2) / 2 + $mtm_dy[%i] * ((%y2 - %y1) / 2 + %off);
      if (mtm_sideLevel(%x, %y, %steep))
      {
         $mtm_atX = floor(%x);
         $mtm_atY = floor(%y);
         $mtm_sideKnown = true;
         echo("matchMode: who is out goes to ", $mtm_atX, " ", $mtm_atY);
         return;
      }
   }
   echo("matchMode: no place found for those who are out: set $mtm_sideX and $mtm_sideY");
}

// Nearly level: 60 m to each side the ground is not more than %steep metres higher or lower. getTerrainHeight() reads -999 off
// the map, so $mtm_sideLeash to each side must be on it too.
function mtm_sideLevel(%x, %y, %steep)
{
   %z = getTerrainHeight(%x, %y);
   if (%z < -900)
      return false;
   for (%i = 0; %i < 4; %i++)
   {
      %up = getTerrainHeight(%x + $mtm_dx[%i] * 60, %y + $mtm_dy[%i] * 60) - %z;
      if (%up > %steep || %up < -%steep)
         return false;
      if (getTerrainHeight(%x + $mtm_dx[%i] * $mtm_sideLeash, %y + $mtm_dy[%i] * $mtm_sideLeash) < -900)
         return false;
   }
   return true;
}

// Brings a player who is out to that place, and back to it when he drives away.
function mtm_sideKeep(%p, %v)
{
   if ($mtm_sideKnown)
   {
      %dx = getPosition(%v, x) - $mtm_atX;
      %dy = getPosition(%v, y) - $mtm_atY;
      if (%dx > $mtm_sideLeash || %dx < -$mtm_sideLeash || %dy > $mtm_sideLeash || %dy < -$mtm_sideLeash)
      {
         %x = $mtm_atX + randomInt(-3, 3) * 40;      // not all on one spot
         %y = $mtm_atY + randomInt(-3, 3) * 40;
         setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
      }
   }
   if (%p.mtm_cut)
   {
      if (%p.mtm_told != -1)
         say(%p, 0, "<F2>You are out of this match. You can fight the others who are out.");
      %p.mtm_told = -1;
   }
   else
   {
      if (%p.mtm_told != $mtm_roundNo)
         say(%p, 0, "<F2>You are out until the next round. You can fight the others who are out.");
      %p.mtm_told = $mtm_roundNo;
   }
}
