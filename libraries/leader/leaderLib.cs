// FILENAME: leaderLib.cs
//
// Team play for two teams. In every round each team has a leader and a decoy. Both glow in the colour of their team,
// so the other side sees two glowing vehicles and does not know which one counts. The leader's fall ends the round.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; 2026-12-24: big teams, empty field
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("leaderLib.cs");  after the exec of the stock libraries
//      (multiplayerStdLib.cs and DMstdLib.cs). Not on a capture-the-flag map: there the flag's carrier glows.
//   2. After the exec, change any setting below that you want different.
//   3. In onMissionStart(), name the two teams:
//         ldr_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);
//      and, if you like, each group of computer vehicles that may lead a team with fewer than two players in the field:
//         ldr_bots("MissionGroup/redHercs");
//   4. In onMissionEnd():  ldr_stop();
//   5. Copy these four functions of the stock libraries whole into your map, and add one line to each:
//         vehicle::onAdd(%this)                         last line   ldr_onAdd(%this);
//         vehicle::onDestroyed(%destroyed, %destroyer)  last line   ldr_onDestroyed(%destroyed, %destroyer);
//         player::onRemove(%this)                       last line   ldr_onRemove(%this);
//         getTeamScore(%a)                              its only line   return ldr_rounds(getTeamNameFromTeamId(%a));
//      The first two are in DMstdLib.cs, the third in multiplayerStdLib.cs, the last in DMstdLib.cs.
//   A whole map that does all this: TDM_Leader.cs. One with computer vehicles: TDM_LeaderBots.cs.
//
// THE RULES
//   * The two are drawn by chance from the vehicles of the team that are in the field. Each of the two is told by chat
//     what he is, and his team mates are told both names. The enemy is told nothing.
//   * At the start of a round every player's vehicle goes back to its base, repaired and reloaded. With more than
//     $ldr_spots on a side, only so many go back; the others are repaired where they stand.
//   * The leader's vehicle is destroyed: the other team wins the round, whoever did it. Going to the vehicle lab
//     destroys the vehicle too.
//   * The decoy's vehicle is destroyed: everybody is told that it was the decoy. There is no new decoy in that round.
//   * The leader leaves the server: if the enemy was the last to hit him, he counts as shot down (the game itself gives
//     that enemy the kill). If not, the decoy becomes leader, or another one of the team.
//   * Nobody has won after $ldr_time seconds: no point, and the next round.
//   * A team with one vehicle in the field has a leader and no decoy.
//   * Everybody has left the server: the rounds won are back at 0, and who comes next begins a new game.
//
// GOOD TO KNOW
//   * The library looks at the field only between rounds, and only while a team is empty and computer vehicles are named.
//   * Computer vehicles do not come back by themselves: respawnLib.cs does that, beside this one.
//   * The chat names a computer vehicle by its pilot, or by its type if its pilot has no name. Give those of a team
//     that may lead different names or types, or nobody can tell the leader from the decoy.
//   * A vehicle whose name or script class has an onDestroyed function of its own does not reach the general one: call
//     ldr_onDestroyed(%destroyed, %destroyer); from that function.
//
// WHERE THE FORMS COME FROM
//   The idea, a leader and a decoy with equal looks: VIP Assassination by Nagorak, for Starsiege: Tribes.
//   The glow: Dynamix's CTFstdLib.cs (the flag's carrier) and Brother Youth in Asia's Starsiege_Football.cs. One player
//     whom his team protects, freed when he leaves: KOTHstdLib.cs, by Dynamix (beta, January 1999) and by RedPhoenix.
//   The heal in several steps: Rock's RocksVehicleHeal() (RocksServerAdmin.cs). The end of the map: CTFstdLib.cs,
//     winEvent(). The clock: CTFstdLib.cs, setHudTimer().
//   Proposals, in no script we know: the decoy, the drawing by chance, the successor, and rounds in this form.
//
// WHAT IS NOT KNOWN
//   * How well the glow is seen from far away, by day, or on a cloaked vehicle, and whether it stays on after reDrop().
//   * Whether a scan or the target display shows anything that tells the leader from the decoy. The script gives nothing.
//   * What a player sees when reDrop() takes the vehicle back to its base in the middle of a fight.

$ldr_call++;                    // changes with every load and every new step: whatever an older step still had running
                                // sees an old number and does nothing

// ---- settings: change them AFTER the exec ----
$ldr_time = 300;                // seconds for one round, then it ends without a winner; at least 30
$ldr_pause = 15;                // seconds between two rounds: time to choose a vehicle and drop in; at least 5
$ldr_spots = 7;                 // drop points of one team in the map: 7 in nearly every stock map. With more players on a side
                                // than this, the rest are repaired where they stand: two on one point would stand on each other
$ldr_win = 5;                   // rounds a team needs to win; then the next map comes. 0: it goes on until the time limit

// ---- numbers of the library itself ----
$ldr_wait = 5;                  // seconds: the next look for the second player of a team who is still choosing
$ldr_waits = 3;                 // how many such looks, then the round starts without him
$ldr_game = $ldr_call;          // this load of the map: tells what belongs to an earlier one
$ldr_map = "";                  // the map ldr_start() was called on
$ldr_state = "";                // "" off, "empty" a team has nobody, "pause" a round is coming, "round", "over"
$ldr_round = 0;
$ldr_look = 0;
$ldr_until = 0;
$ldr_groups = 0;                // groups of computer vehicles: $ldr_group[1] and up
$ldr_team[1] = "";              // the two sides are 1 and 2 in every array
$ldr_team[2] = "";
$ldr_won[1] = 0;
$ldr_won[2] = 0;
$ldr_leader[1] = 0;             // vehicle IDs
$ldr_leader[2] = 0;
$ldr_decoy[1] = 0;
$ldr_decoy[2] = 0;
$ldr_shot[1] = false;           // true: the decoy of this round has fallen
$ldr_shot[2] = false;

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart(): two team names, *IDSTR_TEAM_BLUE and so on.
function ldr_start(%one, %two)
{
   if ($server::TeamPlay != true)
   {
      echo("leaderLib: no team play on this server, so there are no leaders");
      return;
   }
   // a round or a pause of 0 seconds would start the next one in the same moment, and the game would hang
   if ($ldr_time + 0 < 30)
   {
      echo("leaderLib: $ldr_time is at least 30");
      $ldr_time = 30;
   }
   if ($ldr_pause + 0 < 5)
   {
      echo("leaderLib: $ldr_pause is at least 5");
      $ldr_pause = 5;
   }
   $ldr_map = $server::MissionFileName;
   setHudTimer(0, 0, "", 1);                         // a clock left over from a map that ended without onMissionEnd()
   $ldr_team[1] = %one;
   $ldr_team[2] = %two;
   ldr_empty();
}

// From onMissionStart(), once for each group: the path of a group inside MissionGroup.
function ldr_bots(%group)
{
   if (!isObject(%group))
   {
      echo("leaderLib: no such group: ", %group);
      return;
   }
   $ldr_groups++;
   $ldr_group[$ldr_groups] = getObjectId(%group);
   if ($ldr_groups == 1 && $ldr_state == "empty")    // called after ldr_start(), as in the example
      schedule("ldr_again(" @ $ldr_call @ ");", $ldr_pause);
}

// At the end of vehicle::onAdd(). A second later the vehicle stands on its drop point.
function ldr_onAdd(%this)
{
   if (playerManager::vehicleIdToPlayerNum(%this) != 0)
      schedule("ldr_dropped(" @ %this @ ", " @ $ldr_game @ ");", 1);
}

// At the end of vehicle::onDestroyed().
function ldr_onDestroyed(%destroyed, %destroyer)
{
   if ($ldr_state != "round")
      return;
   if (%destroyed == $ldr_leader[1] || %destroyed == $ldr_decoy[1])
      %side = 1;
   else if (%destroyed == $ldr_leader[2] || %destroyed == $ldr_decoy[2])
      %side = 2;
   else
      return;

   setVehicleSpecialIdentity(%destroyed, false);
   %player = playerManager::vehicleIdToPlayerNum(%destroyed);
   %quits = false;
   if (%player != 0)
   {
      // %destroyer is the last who hit him, or he himself. No enemy: he only leaves
      if (%player.ldr_leaves == $ldr_game && getTeam(%destroyer) != $ldr_team[3 - %side])
         %quits = true;
   }

   if (%destroyed == $ldr_decoy[%side])
   {
      $ldr_decoy[%side] = 0;
      if (%quits)
         ldr_later(%side);
      else
      {
         $ldr_shot[%side] = true;
         say(0, 0, "<F2>" @ getHUDName(%destroyed) @ " was only the decoy of the " @ $ldr_team[%side] @ ".");
      }
      return;
   }

   $ldr_leader[%side] = 0;
   if (%quits)
   {
      ldr_later(%side);
      return;
   }

   // a leader has fallen, whoever did it: the round goes to the other side
   ldr_over(3 - %side, getHUDName(%destroyed));
}

// At the end of player::onRemove(). It runs before the vehicle of the one who leaves is destroyed.
function ldr_onRemove(%this)
{
   %this.ldr_leaves = $ldr_game;
   if (playerManager::getPlayerCount() == 1)         // he still counts, so nobody is left now
      schedule("ldr_alone(" @ $ldr_game @ ");", 1);
}

// From onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next mission; this
// makes all of this library's stop.
function ldr_stop()
{
   $ldr_call++;
   $ldr_state = "";
   setHudTimer(0, 0, "", 1);
}

// True for scheduled text of a map that is over. loadMission() typed on the console ends a map without onMissionEnd(),
// and in a hosted game the text then still runs, on a map that may not have this library: so the map's name is compared.
function ldr_otherMap()
{
   return ($server::MissionFileName != $ldr_map);
}

// The same, and for a step that a newer one has replaced.
function ldr_old(%call)
{
   return (%call != $ldr_call || ldr_otherMap());
}

// For the scoreboard: the rounds a team has won.
function ldr_rounds(%team)
{
   if (%team == $ldr_team[1])
      return $ldr_won[1];
   if (%team == $ldr_team[2])
      return $ldr_won[2];
   return 0;
}

// ------------------------------------------------------------------------------------------------------------
// Who is there
// ------------------------------------------------------------------------------------------------------------

function ldr_alive(%v)
{
   if (!%v)
      return false;                                  // also: isObject(0) is true
   if (!isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;                                  // a wreck
   return true;
}

// The living vehicles of a side into $ldr_pick[1] and up; returns how many. The computer's only if the players are
// fewer than two.
function ldr_list(%side)
{
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %v = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i));
      if (ldr_alive(%v))
      {
         if (getTeam(%v) == $ldr_team[%side])
         {
            %n++;
            $ldr_pick[%n] = %v;
         }
      }
   }
   if (%n > 1)
      return %n;

   for (%g = 1; %g <= $ldr_groups; %g++)
   {
      %walk = 0;
      %v = getNextObject($ldr_group[%g], 0);
      while (%v != 0 && %walk < 64)                  // a walk is bounded: one that never ended has hung a server
      {
         if (getVehicleName(%v) != false && ldr_alive(%v))
         {
            if (getTeam(%v) == $ldr_team[%side])
            {
               %n++;
               $ldr_pick[%n] = %v;
            }
         }
         %walk++;
         %v = getNextObject($ldr_group[%g], %v);
      }
   }
   return %n;
}

// One of a side by chance, but not the vehicle named; 0: there is none.
function ldr_draw(%side, %not)
{
   %n = ldr_list(%side);
   if (%n == 0)
      return 0;
   %i = randomInt(1, %n);
   if ($ldr_pick[%i] == %not)
   {
      if (%n == 1)
         return 0;
      %i++;
      if (%i > %n)
         %i = 1;
   }
   return $ldr_pick[%i];
}

// Is a player of any side in the field?
function ldr_anybody()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      if (ldr_alive(playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i))))
         return true;
   }
   return false;
}

// How many players a side has, in the field or not.
function ldr_joined(%side)
{
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      if (getTeam(playerManager::getPlayerNum(%i)) == $ldr_team[%side])
         %n++;
   }
   return %n;
}

// ------------------------------------------------------------------------------------------------------------
// The rounds
// ------------------------------------------------------------------------------------------------------------

// A team has nobody in the field. The next player who drops in starts it (ldr_dropped()); for computer vehicles that
// come back there is no such call, so with them it looks again now and then.
function ldr_empty()
{
   $ldr_call++;
   $ldr_state = "empty";
   if ($ldr_groups > 0)
      schedule("ldr_again(" @ $ldr_call @ ");", $ldr_pause);
}

function ldr_again(%call)
{
   if (ldr_old(%call))
      return;
   if (!ldr_both())
      schedule("ldr_again(" @ %call @ ");", $ldr_pause);
}

// The server is empty. Who comes next finds no half-played round and no rounds won by others: it starts at 0.
function ldr_alone(%game)
{
   if (%game != $ldr_game || ldr_otherMap() || playerManager::getPlayerCount() > 0)
      return;
   if ($ldr_state == "" || $ldr_state == "over")
      return;
   ldr_dark();
   $ldr_won[1] = 0;
   $ldr_won[2] = 0;
   $ldr_round = 0;
   ldr_empty();
}

// Both teams have somebody: the next round is coming.
function ldr_both()
{
   if (!ldr_anybody())
      return false;                                  // the computer's vehicles do not play by themselves
   if (ldr_list(1) == 0 || ldr_list(2) == 0)
      return false;
   say(0, 0, "<F2>Both teams are in the field. The round starts in " @ $ldr_pause @ " seconds.");
   ldr_next();
   return true;
}

function ldr_next()
{
   $ldr_call++;
   $ldr_state = "pause";
   $ldr_look = 0;
   schedule("ldr_begin(" @ $ldr_call @ ");", $ldr_pause);
}

function ldr_begin(%call)
{
   if (ldr_old(%call))
      return;
   %one = ldr_list(1);
   %two = ldr_list(2);
   if (%one == 0 || %two == 0 || !ldr_anybody())
   {
      say(0, 0, "<F2>Nobody is in the field for one of the teams. The next round waits.");
      ldr_empty();
      return;
   }
   // a leader who stands there without a decoy is no secret: wait a little for the second one
   if ($ldr_look < $ldr_waits)
   {
      if ((%one == 1 && ldr_joined(1) > 1) || (%two == 1 && ldr_joined(2) > 1))
      {
         $ldr_look++;
         schedule("ldr_begin(" @ %call @ ");", $ldr_wait);
         return;
      }
   }

   $ldr_call++;
   $ldr_state = "round";
   $ldr_round++;
   $ldr_until = getSimTime() + $ldr_time;
   ldr_fresh();
   for (%side = 1; %side <= 2; %side++)
   {
      $ldr_shot[%side] = false;
      $ldr_leader[%side] = 0;
      $ldr_decoy[%side] = 0;
      ldr_fill(%side);
   }
   ldr_tellAll(0);
   setHudTimer($ldr_time, -1, "Round " @ $ldr_round, 1);
   schedule("ldr_timeUp(" @ $ldr_call @ ");", $ldr_time);
}

// Everybody whole again, the players back at their base.
function ldr_fresh()
{
   for (%side = 1; %side <= 2; %side++)
   {
      %n = ldr_list(%side);
      for (%i = 1; %i <= %n; %i++)
      {
         if (playerManager::vehicleIdToPlayerNum($ldr_pick[%i]) != 0 && %i <= $ldr_spots)
            reDrop($ldr_pick[%i]);                   // in team play: the team's own drop points
         ldr_heal($ldr_pick[%i], 7);
      }
   }
}

// Rock heals a player's vehicle eight times, 0.1 s apart, then reloads it.
function ldr_heal(%v, %more)
{
   if (ldr_otherMap() || !ldr_alive(%v))
      return;
   healObject(%v, 50000);
   if (%more > 0)
      schedule("ldr_heal(" @ %v @ ", " @ (%more - 1) @ ");", 0.1);
   else
      reloadObject(%v, 50000);
}

// Fills what is empty on a side; true if it changed something. The first to follow a leader is the decoy: he glows
// already, so the enemy sees no difference.
function ldr_fill(%side)
{
   %new = false;
   if (!ldr_alive($ldr_leader[%side]))
   {
      if (ldr_alive($ldr_decoy[%side]))
      {
         $ldr_leader[%side] = $ldr_decoy[%side];
         $ldr_decoy[%side] = 0;
      }
      else
      {
         $ldr_leader[%side] = ldr_draw(%side, 0);
         if ($ldr_leader[%side] != 0)
            setVehicleSpecialIdentity($ldr_leader[%side], true, $ldr_team[%side]);
      }
      if ($ldr_leader[%side] != 0)
         %new = true;
   }
   if ($ldr_leader[%side] != 0 && !$ldr_shot[%side] && !ldr_alive($ldr_decoy[%side]))
   {
      $ldr_decoy[%side] = ldr_draw(%side, $ldr_leader[%side]);
      if ($ldr_decoy[%side] != 0)
      {
         setVehicleSpecialIdentity($ldr_decoy[%side], true, $ldr_team[%side]);
         %new = true;
      }
   }
   return %new;
}

// Somebody with a part has left the server. The rest a second later, when he and his vehicle are gone.
function ldr_later(%side)
{
   schedule("ldr_successor(" @ %side @ ", " @ $ldr_call @ ");", 1);
}

function ldr_successor(%side, %call)
{
   if (ldr_old(%call))
      return;
   if (ldr_fill(%side))
      ldr_tellAll(%side);
}

// A player has dropped in.
function ldr_dropped(%v, %game)
{
   if (%game != $ldr_game || ldr_otherMap() || !ldr_alive(%v))
      return;
   %player = playerManager::vehicleIdToPlayerNum(%v);
   if ($ldr_state == "")
      return;
   if (getTeam(%v) != $ldr_team[1] && getTeam(%v) != $ldr_team[2])
   {
      say(%player, 0, "<F2>Only the " @ $ldr_team[1] @ " and the " @ $ldr_team[2] @ " play this game.");
      return;                                        // and he is not told who leads
   }
   if ($ldr_state == "empty")
   {
      if (!ldr_both())
         say(%player, 0, "<F2>The round starts when both teams have somebody in the field.");
   }
   else if ($ldr_state == "round")
   {
      setHudTimer(floor($ldr_until - getSimTime()), -1, "Round " @ $ldr_round, 1, %player);
      %side = 1;
      if (getTeam(%v) == $ldr_team[2])
         %side = 2;
      if (ldr_fill(%side))
         ldr_tellAll(%side);
      else
         ldr_tell(%player, %v, %side);
   }
}

function ldr_timeUp(%call)
{
   if (!ldr_old(%call))
      ldr_over(0, "");
}

// No leader, no decoy, no glow, no clock.
function ldr_dark()
{
   for (%side = 1; %side <= 2; %side++)
   {
      if (ldr_alive($ldr_leader[%side]))
         setVehicleSpecialIdentity($ldr_leader[%side], false);
      if (ldr_alive($ldr_decoy[%side]))
         setVehicleSpecialIdentity($ldr_decoy[%side], false);
      $ldr_leader[%side] = 0;
      $ldr_decoy[%side] = 0;
   }
   setHudTimer(0, 0, "", 1);
}

// The round is over. %winner: the side, 0 for nobody; %fallen: the name of the leader who fell.
function ldr_over(%winner, %fallen)
{
   ldr_dark();
   if (%winner == 0)
      %text = "Time is up, both leaders live: nobody wins the round. ";
   else
   {
      $ldr_won[%winner]++;
      %text = %fallen @ " was the leader of the " @ $ldr_team[3 - %winner] @ ". " @ $ldr_team[%winner] @ " wins the round. ";
   }
   %text = %text @ ldr_score() @ ".";

   if (%winner != 0 && $ldr_win > 0 && $ldr_won[%winner] >= $ldr_win)
   {
      $ldr_call++;
      $ldr_state = "over";
      say(0, 0, "<F2>" @ %text);
      messageBox(0, $ldr_team[%winner] @ " wins the game.\n\n" @ ldr_score());
      schedule("ldr_leave(" @ $ldr_call @ ");", 10);
      return;
   }
   say(0, 0, "<F2>" @ %text @ " Next round in " @ $ldr_pause @ " seconds, everybody back at base.");
   ldr_next();
}

function ldr_leave(%call)
{
   if (!ldr_old(%call))
      missionEndConditionMet();
}

// ------------------------------------------------------------------------------------------------------------
// What the players are told
// ------------------------------------------------------------------------------------------------------------

function ldr_score()
{
   return $ldr_team[1] @ " " @ $ldr_won[1] @ ", " @ $ldr_team[2] @ " " @ $ldr_won[2];
}

// Every player in the field, of one side or (0) of both: each gets one line, his own team's names only.
function ldr_tellAll(%only)
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %v = playerManager::playerNumToVehicleId(%player);
      if (ldr_alive(%v))
      {
         for (%side = 1; %side <= 2; %side++)
         {
            if (getTeam(%v) == $ldr_team[%side] && (%only == 0 || %only == %side))
               ldr_tell(%player, %v, %side);
         }
      }
   }
}

function ldr_tell(%player, %v, %side)
{
   %leader = "";
   if (ldr_alive($ldr_leader[%side]))
      %leader = getHUDName($ldr_leader[%side]);
   %decoy = "";
   if (ldr_alive($ldr_decoy[%side]))
      %decoy = getHUDName($ldr_decoy[%side]);

   if (%v == $ldr_leader[%side])
   {
      %text = "YOU ARE THE LEADER. If you fall, your team loses the round.";
      if (%decoy != "")
         %text = %text @ " Your decoy: " @ %decoy @ ".";
   }
   else if (%v == $ldr_decoy[%side])
      %text = "YOU ARE THE DECOY. Draw the enemy's fire away from your leader, " @ %leader @ ".";
   else if (%leader == "")
      %text = "Your team has no leader at the moment.";
   else
   {
      %text = "Protect your leader, " @ %leader @ ".";
      if (%decoy != "")
         %text = %text @ " The decoy is " @ %decoy @ ".";
   }
   say(%player, 0, "<F2>" @ %text);
}
