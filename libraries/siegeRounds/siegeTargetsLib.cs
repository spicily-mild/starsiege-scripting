// FILENAME: siegeTargetsLib.cs
//
// Rotating targets: for a few minutes one team must destroy the buildings named, the other must hold them. Then the
// sides change and new targets are drawn. What is destroyed leaves the list. Most targets destroyed wins the map.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). A whole map: DD_Winter_Targets.cs
//   1. After the exec of the stock libraries:  exec("siegeTargetsLib.cs");  below it any setting you want different.
//   2. In onMissionStart(), once for each of the two teams, then its buildings, then the start:
//         sgr_tTeam(IDSTR_TEAM_BLUE, "MissionGroup/BlueBase/navPoint");     // its nav marker, or ""
//         sgr_tAdd("MissionGroup/BlueBase/hSnowChurch1", "church");         // four or more, the same number each
//         ... the other team ...
//         sgr_tStart();
//      A building must be a StaticShape (a .dts file), not an interior (.dis). One without a name, or with a name that
//      another has too, is found by its place:  sgr_tAdd(sgr_near("MissionGroup/RedBase", 7419, -5762), "dish");
//   3. As the last line of your map's copy of these stock functions (copy them whole, or see the example map):
//         vehicle::onAdd(%this)                     sgr_tJoined(%this);
//         player::onRemove(%this)                   sgr_tGone();
//         structure::onDestroyed(%this, %destroyer) sgr_tDestroyed(%this, %destroyer);
//      and in onMissionEnd():  sgr_tStop();
//      A building with a script class whose onDestroyed function exists does not reach the general one: call
//      sgr_tDestroyed() from that function.
//   4. For the scoreboard:  function initScoreBoard() { sgr_tBoard(); }
//
// GOOD TO KNOW
//   * Two teams, team play. The map ends itself: do not also use another library that ends it (siegeHalvesLib.cs).
//   * A building that is not a target now belongs to nobody. On a 1.004 server with team damage off that also protects
//     it: it takes 1 percent of the damage (read in the game's program, not seen). On older servers it can be destroyed
//     early: it is then off the list and counts for nobody.
//   * A target that falls counts for the attackers, whoever did it. A building that is not a target counts for nobody,
//     but if its own team shoots it down, it counts for the other team.
//   * Turns whose attackers have no player are passed over, and a turn in which no attacker is in the field for a minute
//     or two is ended. Computer vehicles may help on both sides, but do not count here.
//   * On a dedicated server the map ends 20 seconds after the last player has left: the next ones find a fresh one.
//   * It uses the first of the three HUD timers.
//   * Without team play on the server nothing starts; the chat and the console say so.
//
// WHOSE IDEAS: the rules of a Red Baron 3-D server (Dynamix, 1998): some targets for some time, then the sides change,
//   dead targets leave the list. The end of the map: CTFstdLib.cs. Names on buildings: Gen. Raven's maps. A target
//   repaired: OCC_Delta_Construct.cs. Turns, the draw and passing a turn over are proposals: in no script we know.
//
// NOT KNOWN: whether everybody sees the new name and colour of a building at once, whether the base's nav marker shows
//   after the N key, whether healObject() repairs a building, whether five minutes are right for the way.

// ---- settings: change them AFTER the exec ----
$sgr_tSeconds = 300;            // how long a turn lasts at most
$sgr_tTargets = 2;              // targets in one turn, 1 to 4
$sgr_tRounds = 6;               // turns in all: an even number, so that each team attacks as often as the other
$sgr_tBreak = 15;               // seconds before the first turn and between two

// ---- the library's own ----
$sgr_tSerial++;                 // a new number at every load: what an older map still had scheduled stops itself
$sgr_tFor = $server::Mission;   // the map this file is loaded for; the stock loadMission() sets the name on its right
$sgr_tStopped = false;
$sgr_tSides = 0;
$sgr_tRound = 0;
$sgr_tOpen = false;             // is a turn running
$sgr_tOver = false;             // the last turn is over
$sgr_tHits[1] = 0;
$sgr_tHits[2] = 0;

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function sgr_tTeam(%tag, %nav)
{
   if ($sgr_tSides >= 2)
   {
      echo("siegeTargetsLib: two teams, no more");
      return;
   }
   $sgr_tSides++;
   $sgr_tTag[$sgr_tSides] = %tag;
   $sgr_tNav[$sgr_tSides] = %nav;
   $sgr_tN[$sgr_tSides] = 0;
}

// A building of the team named last.
function sgr_tAdd(%object, %name)
{
   %id = getObjectId(%object);
   if (%id < 1 || !isObject(%id) || $sgr_tSides < 1 || %id.sgr_tMine)
   {
      echo("siegeTargetsLib: no such building, named twice, or no team yet: ", %object, " ", %name);
      return;
   }
   $sgr_tN[$sgr_tSides]++;
   %n = $sgr_tN[$sgr_tSides];
   $sgr_tId[$sgr_tSides, %n] = %id;
   $sgr_tName[$sgr_tSides, %n] = %name;
   $sgr_tFell[$sgr_tSides, %n] = false;
   %id.sgr_tMine = true;
   sgr_tSleep(%id, %name);
}

function sgr_tStart()
{
   if ($sgr_tSides != 2 || $sgr_tN[1] < 1 || $sgr_tN[2] < 1)
   {
      echo("siegeTargetsLib: it needs two teams with a building each");
      return;
   }
   if ($server::TeamPlay != true)
   {
      $sgr_tStopped = true;
      echo("siegeTargetsLib: $server::TeamPlay is not true: nothing starts");
      say(0, 0, "This map needs a server with team play: no targets today.");
      return;
   }
   $sgr_tSeconds = sgr_least($sgr_tSeconds, 30, 300, "$sgr_tSeconds");
   $sgr_tTargets = sgr_least($sgr_tTargets, 1, 2, "$sgr_tTargets");
   $sgr_tRounds = sgr_least($sgr_tRounds, 1, 6, "$sgr_tRounds");
   $sgr_tBreak = sgr_least($sgr_tBreak, 5, 15, "$sgr_tBreak");
   if ($server::TimeLimit > 0 && $server::TimeLimit * 60 < $sgr_tRounds * ($sgr_tSeconds + $sgr_tBreak) + 15)
      echo("siegeTargetsLib: $server::TimeLimit may end the map before the last turn");
   $sgr_tFirst = randomInt(1, 2);
   schedule("sgr_tNext(" @ $sgr_tSerial @ ");", $sgr_tBreak);
}

function sgr_tStop()
{
   if ($sgr_tOpen)
      setHudTimer(0, 0, "", 1);                     // the clock does not go on into the next map
   $sgr_tStopped = true;
   $sgr_tOpen = false;
}

// A player's vehicle is new: he is told what to do, two seconds later.
function sgr_tJoined(%vehicle)
{
   if (playerManager::vehicleIdToPlayerNum(%vehicle) != 0)
      schedule("sgr_tTell(" @ %vehicle @ ", " @ $sgr_tSerial @ ");", 2);
}

// Somebody left. He is still counted now, and may come back: look in twenty seconds.
function sgr_tGone()
{
   schedule("sgr_tCheck(" @ $sgr_tSerial @ ", " @ $sgr_tRound @ ");", 20);
}

function sgr_tDestroyed(%this, %destroyer)
{
   if (!%this.sgr_tMine || $sgr_tOver || $sgr_tStopped)
      return;                                        // some other building, or too late
   %s = 1;
   %i = sgr_tSlot(1, %this);
   if (%i == 0)
   {
      %s = 2;
      %i = sgr_tSlot(2, %this);
   }
   if ($sgr_tFell[%s, %i])
      return;                                        // told a second time
   $sgr_tFell[%s, %i] = true;                        // off the list for good
   if (!$sgr_tOpen || !%this.sgr_tOn)
   {
      sgr_tNoTarget(%s, %i, %destroyer);
      return;
   }

   $sgr_tHits[$sgr_tAtt]++;
   $sgr_tLeft--;
   if (isObject(%destroyer))
   {
      %player = playerManager::vehicleIdToPlayerNum(%destroyer);
      if (%player != 0 && getTeam(%player) == *($sgr_tTag[$sgr_tAtt]))
      {
         %player.sgr_tHits = sgr_tPlayerHits(%player) + 1;
         %player.sgr_tMap = $sgr_tSerial;
      }
   }
   say(0, 0, "<F5>Down: the " @ $sgr_tName[%s, %i] @ ". " @ sgr_tScore());
   if ($sgr_tLeft < 1)
      sgr_tClose("All targets of this turn are down.");
}

// Not a target now: it counts for nobody. Only a team that shoots down its own, to leave the others nothing, pays for it.
function sgr_tNoTarget(%side, %i, %destroyer)
{
   if (%destroyer < 1 || !isObject(%destroyer) || getTeam(%destroyer) != *($sgr_tTag[%side]))
      return;
   $sgr_tHits[3 - %side]++;
   say(0, 0, "<F5>" @ *($sgr_tTag[%side]) @ " shot down its own building, the " @ $sgr_tName[%side, %i] @ ". It counts for the others. " @ sgr_tScore());
}

function sgr_tSlot(%side, %id)
{
   for (%i = 1; %i <= $sgr_tN[%side]; %i++)
   {
      if ($sgr_tId[%side, %i] == %id)
         return %i;
   }
   return 0;
}

function sgr_tBoard()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_TEAM;
   $ScoreBoard::PlayerColumnHeader2 = "Targets";
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::PlayerColumnFunction1 = "getTeam";
   $ScoreBoard::PlayerColumnFunction2 = "sgr_tPlayerHits";
   $ScoreBoard::PlayerColumnFunction3 = "getKills";
   $ScoreBoard::PlayerColumnFunction4 = "getDeaths";

   $ScoreBoard::TeamColumnHeader1 = "Targets";
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::TeamColumnFunction1 = "sgr_tTeamHits";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamKills";
   $ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";

   serverInitScoreBoard();
}

function sgr_tPlayerHits(%player)
{
   if (%player.sgr_tMap != $sgr_tSerial)             // never, or on an earlier map
      return 0;
   return %player.sgr_tHits;
}

function sgr_tTeamHits(%bit)
{
   %team = getTeamNameFromTeamId(%bit);
   for (%s = 1; %s <= $sgr_tSides; %s++)
   {
      if (*($sgr_tTag[%s]) == %team)
         return $sgr_tHits[%s];
   }
   return 0;
}

// The object of a group that stands at x, y (three metres either way), or "". This and the next two functions are in both
// siege libraries. python mis_tree.py of the script tools, or getPosition() in the mission editor's console, shows the places.
function sgr_near(%group, %x, %y)
{
   %walk = 0;
   %o = getNextObject(%group, 0);
   while (%o != 0 && %walk < 200)
   {
      %dx = getPosition(%o, x) - %x;
      %dy = getPosition(%o, y) - %y;
      if (%dx < 3 && %dx > -3 && %dy < 3 && %dy > -3)
         return %o;
      %walk++;
      %o = getNextObject(%group, %o);
   }
   echo("siege: nothing at ", %x, " ", %y, " in ", %group);
   return "";
}

// A setting that is no number, or too small, would end a turn or a half at once, again and again: the usual one instead.
function sgr_least(%value, %least, %usual, %name)
{
   if (%value + 0 >= %least)                         // + 0: a word counts as nothing
      return %value;
   echo("siege: ", %name, " must be ", %least, " or more: ", %usual, " is used");
   return %usual;
}

// Has this player a vehicle in the field? A wreck is none.
function sgr_inField(%player)
{
   %vehicle = playerManager::playerNumToVehicleId(%player);
   if (!%vehicle || !isObject(%vehicle))
      return false;
   return !isGroupDestroyed(%vehicle);
}

// ------------------------------------------------------------------------------------------------------------
// A turn
// ------------------------------------------------------------------------------------------------------------

// Is this scheduled text left over from an older map? A hosted game keeps such texts over a map change. A next map without
// this file does not raise the number, so the name is compared too.
function sgr_tOld(%serial)
{
   return (%serial != $sgr_tSerial || $sgr_tFor != $server::Mission);
}

function sgr_tNext(%serial)
{
   if (sgr_tOld(%serial) || $sgr_tStopped || $sgr_tOpen)
      return;
   while ($sgr_tRound < $sgr_tRounds)
   {
      $sgr_tRound++;
      %att = $sgr_tFirst;
      if ($sgr_tRound % 2 == 0)
         %att = 3 - $sgr_tFirst;
      %def = 3 - %att;
      if (sgr_tPlayers(%att) > 0 || sgr_tPlayers(%def) < 1)
      {
         if (sgr_tDraw(%def) > 0)
         {
            sgr_tOpen(%att, %def);
            return;
         }
      }
      else
         say(0, 0, "Nobody is there to attack for " @ *($sgr_tTag[%att]) @ ": their turn is passed over.");
   }
   sgr_tEnd();
}

function sgr_tPlayers(%side)
{
   %found = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      if (getTeam(playerManager::getPlayerNum(%i)) == *($sgr_tTag[%side]))
         %found++;
   }
   return %found;
}

// Up to $sgr_tTargets buildings of a side that still stand, from a random one on.
function sgr_tDraw(%side)
{
   %n = $sgr_tN[%side];
   %k = randomInt(1, %n);
   $sgr_tLeft = 0;
   $sgr_tWhat = "";
   for (%i = 0; %i < %n && $sgr_tLeft < $sgr_tTargets; %i++)
   {
      %id = $sgr_tId[%side, %k];
      if (!$sgr_tFell[%side, %k])
      {
         $sgr_tLeft++;
         if ($sgr_tLeft > 1)
            $sgr_tWhat = $sgr_tWhat @ " and ";
         $sgr_tWhat = $sgr_tWhat @ "the " @ $sgr_tName[%side, %k];
         %id.sgr_tOn = true;
         healObject(%id, 50000);                     // so that nobody prepares it in an earlier turn
         setTeam(%id, *($sgr_tTag[%side]));
         setStaticShapeShortName(%id, "TARGET: " @ $sgr_tName[%side, %k]);
         setStaticShapeLongName(%id, "TARGET: " @ $sgr_tName[%side, %k]);
      }
      %k++;
      if (%k > %n)
         %k = 1;
   }
   return $sgr_tLeft;
}

function sgr_tSleep(%id, %name)
{
   %id.sgr_tOn = false;
   setTeam(%id, *IDSTR_TEAM_NEUTRAL);
   setStaticShapeShortName(%id, %name);
   setStaticShapeLongName(%id, %name);
}

function sgr_tOpen(%att, %def)
{
   $sgr_tOpen = true;
   $sgr_tAtt = %att;
   $sgr_tDef = %def;
   $sgr_tEnds = getSimTime() + $sgr_tSeconds;
   say($sgr_tTag[%att], 0, sgr_tTask(%att));
   say($sgr_tTag[%def], 0, sgr_tTask(%def));

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (sgr_inField(%player))
         %player.sgr_tTold = sgr_tMark(%player);     // the others are told again when they drop in
      sgr_tClock(%player);
   }
   $sgr_tEmpty = 0;
   schedule("sgr_tWatch(" @ $sgr_tSerial @ ", " @ $sgr_tRound @ ");", 60);
   schedule("sgr_tTime(" @ $sgr_tSerial @ ", " @ $sgr_tRound @ ");", $sgr_tSeconds);
}

function sgr_tTask(%side)
{
   if (%side == $sgr_tAtt)
      return "<F5>ATTACK: destroy " @ $sgr_tWhat @ " of " @ *($sgr_tTag[$sgr_tDef]) @ ". The N key points to their base.";
   return "<F5>DEFEND " @ $sgr_tWhat @ " in your base!";
}

function sgr_tSideOf(%player)
{
   %team = getTeam(%player);
   if (%team == *($sgr_tTag[1]))
      return 1;
   if (%team == *($sgr_tTag[2]))
      return 2;
   return 0;
}

// What he was told: which map, which turn, for which side.
function sgr_tMark(%player)
{
   return "told_" @ $sgr_tSerial @ "_" @ $sgr_tRound @ "_" @ sgr_tSideOf(%player);
}

// The time left on his HUD, and for an attacker the way.
function sgr_tClock(%player)
{
   %side = sgr_tSideOf(%player);
   %left = floor($sgr_tEnds - getSimTime());
   if (%side == 0 || %left < 1)
      return;
   if (%side == $sgr_tDef)
   {
      setHudTimer(%left, -1, "Defend", 1, %player);
      return;
   }
   setHudTimer(%left, -1, "Attack", 1, %player);
   %vehicle = playerManager::playerNumToVehicleId(%player);
   if (%vehicle && $sgr_tNav[$sgr_tDef] != "")
      setNavMarker($sgr_tNav[$sgr_tDef], true, %vehicle);
}

function sgr_tTell(%vehicle, %serial)
{
   if (sgr_tOld(%serial) || $sgr_tStopped || !isObject(%vehicle))
      return;
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;
   if ($sgr_tOpen)
      sgr_tClock(%player);
   if (%player.sgr_tTold == sgr_tMark(%player))
      return;                                        // a new vehicle in the same turn: he knows
   %player.sgr_tTold = sgr_tMark(%player);
   if (sgr_tSideOf(%player) == 0)
      say(%player, 0, "Only " @ *($sgr_tTag[1]) @ " and " @ *($sgr_tTag[2]) @ " play here: leave the field and choose one of them.");
   else if ($sgr_tOpen)
      say(%player, 0, sgr_tTask(sgr_tSideOf(%player)));
   else if ($sgr_tRound == 0)
      say(%player, 0, "Rotating targets: the first are drawn in a moment.");
}

function sgr_tTime(%serial, %round)
{
   if (!sgr_tOld(%serial) && %round == $sgr_tRound && $sgr_tOpen)
      sgr_tClose("Time is up. " @ sgr_tScore());
}

function sgr_tCheck(%serial, %round)
{
   if (sgr_tOld(%serial) || $sgr_tStopped || $sgr_tOver)
      return;
   // Everybody has left: the map ends, so that the next ones do not find a half played one. Not in a hosted game, where
   // the host is always there. $sgr_tSides is 0 as long as nobody has dropped in.
   if (playerManager::getPlayerCount() < 1 && $CmdLineServer && $sgr_tSides > 0)
   {
      $sgr_tOver = true;
      $sgr_tOpen = false;
      sgr_tLeave(%serial);
      return;
   }
   if (%round != $sgr_tRound || !$sgr_tOpen)
      return;
   if (sgr_tPlayers($sgr_tAtt) < 1 && sgr_tPlayers($sgr_tDef) > 0)
      sgr_tClose("All attackers have left.");
}

// Somebody of the attackers may sit in the wait room and keep the others waiting. No event tells that, so once a
// minute: at the second look in a row with none of them in the field the turn is over.
function sgr_tWatch(%serial, %round)
{
   if (sgr_tOld(%serial) || %round != $sgr_tRound || !$sgr_tOpen)
      return;
   $sgr_tEmpty++;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (sgr_tSideOf(%player) == $sgr_tAtt && sgr_inField(%player))
         $sgr_tEmpty = 0;
   }
   if ($sgr_tEmpty > 1 && sgr_tPlayers($sgr_tDef) > 0)
   {
      sgr_tClose("None of the attackers is in the field.");
      return;
   }
   schedule("sgr_tWatch(" @ %serial @ ", " @ %round @ ");", 60);
}

function sgr_tClose(%why)
{
   $sgr_tOpen = false;
   for (%i = 1; %i <= $sgr_tN[$sgr_tDef]; %i++)
   {
      %id = $sgr_tId[$sgr_tDef, %i];
      if (%id.sgr_tOn && !$sgr_tFell[$sgr_tDef, %i])
         sgr_tSleep(%id, $sgr_tName[$sgr_tDef, %i]);
   }
   setHudTimer(0, 0, "", 1);
   say(0, 0, "<F5>" @ %why);
   schedule("sgr_tNext(" @ $sgr_tSerial @ ");", $sgr_tBreak);
}

// ------------------------------------------------------------------------------------------------------------
// The end
// ------------------------------------------------------------------------------------------------------------

function sgr_tScore()
{
   return *($sgr_tTag[1]) @ " " @ $sgr_tHits[1] @ ", " @ *($sgr_tTag[2]) @ " " @ $sgr_tHits[2] @ ".";
}

function sgr_tEnd()
{
   $sgr_tOver = true;
   %text = "A draw.";
   if ($sgr_tHits[1] > $sgr_tHits[2])
      %text = *($sgr_tTag[1]) @ " wins!";
   if ($sgr_tHits[2] > $sgr_tHits[1])
      %text = *($sgr_tTag[2]) @ " wins!";
   // as CTFstdLib.cs's winEvent() does it: the box, five seconds later the fade, five more and the map ends
   messageBox(0, %text @ " Targets destroyed: " @ sgr_tScore());
   schedule("sgr_tFade(" @ $sgr_tSerial @ ");", 5);
   schedule("sgr_tLeave(" @ $sgr_tSerial @ ");", 10);
}

function sgr_tFade(%serial)
{
   if (!sgr_tOld(%serial) && !$sgr_tStopped)
      fadeEvent(0, "out", 5, 0, 0, 0);
}

function sgr_tLeave(%serial)
{
   if (!sgr_tOld(%serial) && !$sgr_tStopped)
      missionEndConditionMet();
}
