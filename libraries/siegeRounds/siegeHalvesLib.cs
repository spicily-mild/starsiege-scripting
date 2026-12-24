// FILENAME: siegeHalvesLib.cs
//
// A siege in two halves: one team attacks a base against the clock. Then the same map is loaded once more, the base
// belongs to the other team, and the second attackers must do better than the first.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; exact time: 2026-12-24
//
// WHO WINS: the team that destroyed more of the named buildings; with the same number the one that was quicker. The
// second half ends as soon as that is decided. If the first team destroyed all of them, its time is the clock of the
// second half.
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). A whole map: SIEGE_Martian_Halves.cs
//   1. After the exec of the stock libraries:  exec("siegeHalvesLib.cs");  below it any setting you want different.
//   2. In onMissionLoad(), first of all, the two teams. The one named first attacks in the first half:
//         sgr_hTeams(IDSTR_TEAM_YELLOW, IDSTR_TEAM_RED);
//      then what belongs to whom, for this half. sgr_hDefender() and sgr_hAttacker() are the names of the teams:
//         sgr_hGive("MissionGroup/RedBase", sgr_hDefender());               // everything in a group
//         setTeam(getObjectId("MissionGroup/Turret1"), sgr_hDefender());    // one object
//      then the drop points, the group at the base first (as the map is made: the base is the SECOND team's):
//         sgr_hDrops("MissionGroup/DropPointGroup3", "MissionGroup/DropPointGroup1", "", "", 0, 0, 0);
//      In the second half the two groups change places. With numbers instead of "" the attackers start in a line nearer
//      to the base: the first at x, y, the next one step further, all with the same heading in degrees (0 north, 90 west).
//   3. In onMissionStart() the buildings to destroy, then the start:
//         sgr_hAdd("MissionGroup/RedBase/hMeethall1", "the headquarters");
//         sgr_hReady();
//      A building must be a StaticShape (a .dts file), not an interior (.dis). One without a name, or with a name that
//      another has too, is found by its place:  sgr_hAdd(sgr_near("MissionGroup/RedBase", -3121, 180), "a generator");
//   4. As the last line of your map's copy of these stock functions (copy them whole, or see the example map):
//         vehicle::onAdd(%this)                     sgr_hJoined(%this);
//         player::onRemove(%this)                   sgr_hGone();
//         structure::onDestroyed(%this, %destroyer) sgr_hDestroyed(%this);
//      and in onMissionEnd():  sgr_hStop();
//      A building with a script class whose onDestroyed function exists does not reach the general one: call
//      sgr_hDestroyed(%this) from that function.
//   5. For the scoreboard:  function initScoreBoard() { sgr_hBoard(); }
//
// GOOD TO KNOW
//   * The clock starts when the first attacker drops in (as in Temujin's SIEGE maps), at the latest a minute after the
//     first player. A half with nobody to attack is over after that minute, so one player alone attacks every other time.
//     A half in which no attacker is in the field for a minute or two is ended too (computer vehicles do not count).
//   * On a dedicated server the map ends half a minute after the last player has left, and no second half is due: the
//     next ones find a first half.
//   * It uses the first of the three HUD timers.
//   * Without team play on the server nothing starts; the chat and the console say so.
//   * $server::TimeLimit in the server file must be longer than a half and the minute before it, or 0.
//   * The mission list stays yours, with the map in it once. After the first half the library puts this map on the
//     first two places of the list, and the second load puts your own entries back. Do not use it together with an
//     add-on that changes the list while a map runs, such as a map vote.
//   * What belongs to whom changes only for .dts buildings, turrets and vehicles. A repair pad is an interior (.dis) and
//     keeps its colour, but it serves everybody.
//   * The map ends itself: do not also use another library that ends it (siegeTargetsLib.cs).
//
// WHOSE IDEAS: two halves with the first time as the clock of the second: Siege in Tribes 2 (Dynamix, 2001). A base
//   against the clock, and the clock from the first attacker on: Temujin's SIEGE maps. The end of the map:
//   CTFstdLib.cs. Moving drop points: Chupie Doll and Youth in Asia, DM_City_moving_code.cs. The same map twice on the
//   mission list: Rock's RocksServerFlipper.cs. Two halves in Starsiege are a proposal: in no script we know.
//
// NOT KNOWN: whether players keep their team over the map change, whether a moved drop point is used at once at the
//   first drop, whether a building given to the other team shows its new side to everybody, and whether two teams of
//   four need more or less than ten minutes.

// ---- settings: change them AFTER the exec ----
$sgr_hSeconds = 600;            // how long a half lasts at most
$sgr_hGrace = 60;               // seconds from the first drop-in until the clock starts without an attacker

// ---- the library's own. $sgr_hDue and the names that begin with $sgr_hFirst are kept from the first half ----
$sgr_hSerial++;                 // a new number at every load: what an older map still had scheduled stops itself
$sgr_hFor = $server::Mission;   // the map this file is loaded for; the stock loadMission() sets the name on its right
$sgr_hStopped = false;
$sgr_hOver = false;
$sgr_hRunning = false;
$sgr_hHalf = 1;
$sgr_hTotal = 0;                // buildings named
$sgr_hDown = 0;                 // of them destroyed
$sgr_hLast = 0;                 // when the last of these fell, in seconds of this half

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// First thing in onMissionLoad(): is this the first half or the second?
function sgr_hTeams(%first, %second)
{
   sgr_hListBack();
   $sgr_hAtt = %first;
   $sgr_hDef = %second;
   if ($sgr_hDue == $missionName && $sgr_hDueBy == %first)
   {
      $sgr_hHalf = 2;
      $sgr_hAtt = %second;
      $sgr_hDef = %first;
   }
   $sgr_hDue = "";                                   // a second half broken off is not played again
}

function sgr_hAttacker()
{
   return *($sgr_hAtt);
}

function sgr_hDefender()
{
   return *($sgr_hDef);
}

function sgr_hGive(%group, %team)
{
   %walk = 0;
   %o = getNextObject(%group, 0);
   while (%o != 0 && %walk < 200)
   {
      setTeam(%o, %team);                            // an interior (.dis) keeps its own, without a message
      %walk++;
      %o = getNextObject(%group, %o);
   }
   if (%walk == 0)
      echo("siegeHalvesLib: nothing in ", %group);
}

// All places are read before the first is changed: a moved object still reads its old place in the same moment.
function sgr_hDrops(%atBase, %atHome, %x, %y, %stepX, %stepY, %heading)
{
   sgr_hRead(1, %atBase);
   sgr_hRead(2, %atHome);
   if ($sgr_hDrops[1] < 1 || $sgr_hDrops[2] < 1)
   {
      echo("siegeHalvesLib: a drop point group is empty or not there");
      return;
   }
   if (%x != "")
   {
      for (%i = 1; %i <= $sgr_hDrops[2]; %i++)
      {
         $sgr_hDropX[2, %i] = %x + %stepX * (%i - 1);
         $sgr_hDropY[2, %i] = %y + %stepY * (%i - 1);
         $sgr_hDropZ[2, %i] = getTerrainHeight($sgr_hDropX[2, %i], $sgr_hDropY[2, %i]) + 5;
         $sgr_hDropD[2, %i] = %heading;
      }
   }
   if ($sgr_hHalf == 2)
   {
      sgr_hWrite(1, 2);
      sgr_hWrite(2, 1);
   }
   else if (%x != "")
      sgr_hWrite(2, 2);
}

function sgr_hAdd(%object, %name)
{
   %id = getObjectId(%object);
   if (%id < 1 || !isObject(%id) || %id.sgr_hSlot)
   {
      echo("siegeHalvesLib: no such building, or named twice: ", %object, " ", %name);
      return;
   }
   $sgr_hTotal++;
   %id.sgr_hSlot = $sgr_hTotal;
   $sgr_hName[$sgr_hTotal] = %name;
   setStaticShapeShortName(%id, "TARGET: " @ %name);
   setStaticShapeLongName(%id, "TARGET: " @ %name);
}

function sgr_hReady()
{
   if ($sgr_hTotal < 1)
      echo("siegeHalvesLib: no building named: nobody can win");
   if ($server::TeamPlay != true)
   {
      $sgr_hStopped = true;
      echo("siegeHalvesLib: $server::TeamPlay is not true: nothing starts");
      say(0, 0, "This map needs a server with team play: no siege today.");
      return;
   }
   $sgr_hSeconds = sgr_least($sgr_hSeconds, 30, 600, "$sgr_hSeconds");
   $sgr_hGrace = sgr_least($sgr_hGrace, 5, 60, "$sgr_hGrace");
   if ($server::TimeLimit > 0 && $server::TimeLimit * 60 < $sgr_hSeconds + $sgr_hGrace + 15)
      echo("siegeHalvesLib: $server::TimeLimit may end the map before the half is over");
   schedule("sgr_hGo(" @ $sgr_hSerial @ ");", $sgr_hGrace);
}

function sgr_hStop()
{
   if ($sgr_hRunning)
      setHudTimer(0, 0, "", 1);                     // the clock does not go on into the next map
   $sgr_hStopped = true;
   $sgr_hRunning = false;
}

// A player's vehicle is new: he is told what to do two seconds later, and the first attacker starts the clock.
function sgr_hJoined(%vehicle)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;
   if (getTeam(%player) == *($sgr_hAtt))
      schedule("sgr_hGo(" @ $sgr_hSerial @ ");", 1);
   schedule("sgr_hTell(" @ %vehicle @ ", " @ $sgr_hSerial @ ");", 2);
}

// Somebody left. He is still counted now, and may come back: look in half a minute.
function sgr_hGone()
{
   schedule("sgr_hCheck(" @ $sgr_hSerial @ ");", 30);
}

function sgr_hDestroyed(%this)
{
   if (!%this.sgr_hSlot || %this.sgr_hFell || $sgr_hOver || $sgr_hStopped)
      return;                                        // some other building, told a second time, or too late
   %this.sgr_hFell = true;
   if (!$sgr_hRunning)
      sgr_hGo($sgr_hSerial);
   if ($sgr_hOver)
      return;
   $sgr_hDown++;
   $sgr_hLast = getSimTime() - $sgr_hBegan;          // not rounded: it decides between two equal attacks
   if ($sgr_hLast < 1)
      $sgr_hLast = 1;
   say(0, 0, "<F5>Down: " @ $sgr_hName[%this.sgr_hSlot] @ ", number " @ $sgr_hDown @ " of " @ $sgr_hTotal @ ", after " @ sgr_hText($sgr_hLast) @ ".");

   if ($sgr_hHalf == 2)
   {
      if ($sgr_hDown > $sgr_hFirstDown || ($sgr_hDown == $sgr_hFirstDown && $sgr_hLast < $sgr_hFirstLast))
         sgr_hSecondOver(true);
   }
   else if ($sgr_hDown >= $sgr_hTotal)
      sgr_hFirstOver();
}

function sgr_hBoard()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_TEAM;
   $ScoreBoard::PlayerColumnHeader2 = "Task";
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::PlayerColumnFunction1 = "getTeam";
   $ScoreBoard::PlayerColumnFunction2 = "sgr_hTaskOf";
   $ScoreBoard::PlayerColumnFunction3 = "getKills";
   $ScoreBoard::PlayerColumnFunction4 = "getDeaths";

   $ScoreBoard::TeamColumnHeader1 = "Destroyed";
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::TeamColumnFunction1 = "sgr_hTeamDown";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamKills";
   $ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";

   serverInitScoreBoard();
}

function sgr_hTaskOf(%player)
{
   if (getTeam(%player) == *($sgr_hAtt))
      return "Attack";
   if (getTeam(%player) == *($sgr_hDef))
      return "Defend";
   return "";
}

function sgr_hTeamDown(%bit)
{
   %team = getTeamNameFromTeamId(%bit);
   if (%team == *($sgr_hAtt))
      return $sgr_hDown;
   if (%team == *($sgr_hDef) && $sgr_hHalf == 2)
      return $sgr_hFirstDown;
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
// Drop points
// ------------------------------------------------------------------------------------------------------------

function sgr_hRead(%g, %group)
{
   $sgr_hDrops[%g] = 0;
   %o = getNextObject(%group, 0);
   while (%o != 0 && $sgr_hDrops[%g] < 64)
   {
      $sgr_hDrops[%g]++;
      %n = $sgr_hDrops[%g];
      $sgr_hDropId[%g, %n] = %o;
      $sgr_hDropX[%g, %n] = getPosition(%o, x);
      $sgr_hDropY[%g, %n] = getPosition(%o, y);
      $sgr_hDropZ[%g, %n] = getPosition(%o, z);
      $sgr_hDropD[%g, %n] = getPosition(%o, d);
      %o = getNextObject(%group, %o);
   }
}

// The points of one group to the places of another. More points than places: the places are used again.
function sgr_hWrite(%g, %from)
{
   %k = 0;
   for (%i = 1; %i <= $sgr_hDrops[%g]; %i++)
   {
      %k++;
      if (%k > $sgr_hDrops[%from])
         %k = 1;
      setPosition($sgr_hDropId[%g, %i], $sgr_hDropX[%from, %k], $sgr_hDropY[%from, %k], $sgr_hDropZ[%from, %k], $sgr_hDropD[%from, %k]);
   }
}

// ------------------------------------------------------------------------------------------------------------
// The clock
// ------------------------------------------------------------------------------------------------------------

// Is this scheduled text left over from an older map? A hosted game keeps such texts over a map change. A next map without
// this file does not raise the number, so the name is compared too.
function sgr_hOld(%serial)
{
   return (%serial != $sgr_hSerial || $sgr_hFor != $server::Mission);
}

function sgr_hGo(%serial)
{
   if (sgr_hOld(%serial) || $sgr_hRunning || $sgr_hOver || $sgr_hStopped)
      return;
   $sgr_hRunning = true;
   $sgr_hBegan = getSimTime();
   $sgr_hLength = $sgr_hSeconds;
   if ($sgr_hHalf == 2 && $sgr_hFirstDown >= $sgr_hTotal)
      $sgr_hLength = $sgr_hFirstLast;                // the first attackers took everything in this time
   if ($sgr_hLength < 1)
      $sgr_hLength = 1;
   $sgr_hEmpty = 0;
   schedule("sgr_hTime(" @ %serial @ ");", $sgr_hLength);
   schedule("sgr_hWatch(" @ %serial @ ");", 60);
   sgr_hCheck(%serial);
   if ($sgr_hOver)
      return;
   say(0, 0, "<F5>" @ *($sgr_hAtt) @ " attacks. The clock runs.");
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      sgr_hClock(playerManager::getPlayerNum(%i));
}

function sgr_hClock(%player)
{
   %left = floor($sgr_hBegan + $sgr_hLength - getSimTime());
   if (!$sgr_hRunning || %left < 1 || sgr_hTaskOf(%player) == "")
      return;
   setHudTimer(%left, -1, sgr_hTaskOf(%player), 1, %player);
}

function sgr_hTell(%vehicle, %serial)
{
   if (sgr_hOld(%serial) || $sgr_hStopped || $sgr_hOver || !isObject(%vehicle))
      return;
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player == 0)
      return;
   sgr_hClock(%player);
   %mark = "told_" @ $sgr_hSerial @ "_" @ sgr_hTaskOf(%player);
   if (%player.sgr_hTold == %mark)
      return;                                        // once a half, and again if he has changed his team
   %player.sgr_hTold = %mark;
   if (sgr_hTaskOf(%player) == "")
   {
      say(%player, 0, "Only " @ *($sgr_hAtt) @ " and " @ *($sgr_hDef) @ " play here: leave the field and choose one of them.");
      return;
   }
   if (getTeam(%player) != *($sgr_hAtt))
   {
      say(%player, 0, "<F5>Half " @ $sgr_hHalf @ " of 2: DEFEND the base. " @ sgr_hMark(false));
      return;
   }
   say(%player, 0, "<F5>Half " @ $sgr_hHalf @ " of 2: ATTACK the base, destroy the " @ $sgr_hTotal @ " buildings named TARGET. " @ sgr_hMark(true));
}

// What the second attackers have to beat.
function sgr_hMark(%attacks)
{
   if ($sgr_hHalf != 2)
      return "";
   if (!%attacks)
      return "Your own attack: " @ $sgr_hFirstDown @ " destroyed.";
   if ($sgr_hFirstDown < 1)
      return "The others destroyed none: one is enough.";
   return "The others destroyed " @ $sgr_hFirstDown @ ", the last after " @ sgr_hText($sgr_hFirstLast) @ ". Do more, or as many in less time.";
}

function sgr_hTime(%serial)
{
   if (sgr_hOld(%serial) || !$sgr_hRunning)
      return;
   if ($sgr_hHalf == 2)
      sgr_hSecondOver(false);
   else
      sgr_hFirstOver();
}

// Nobody there to attack, but somebody who waits for them: the half is over.
function sgr_hCheck(%serial)
{
   if (sgr_hOld(%serial) || $sgr_hStopped || $sgr_hOver)
      return;
   %count = playerManager::getPlayerCount();
   // Everybody has left: the map ends, so that the next ones do not find a half played one, or a second half without a
   // first. Not in a hosted game, where the host is always there. $sgr_hTotal is 0 as long as nobody has dropped in.
   if (%count < 1 && $CmdLineServer && ($sgr_hTotal > 0 || $sgr_hHalf == 2))
   {
      $sgr_hOver = true;
      $sgr_hRunning = false;
      sgr_hLeave(%serial);
      return;
   }
   if (!$sgr_hRunning)
      return;
   %attack = 0;
   for (%i = 0; %i < %count; %i++)
   {
      if (getTeam(playerManager::getPlayerNum(%i)) == *($sgr_hAtt))
         %attack++;
   }
   if (%attack < 1 && %count > 0)
      sgr_hTime(%serial);
}

// Somebody of the attackers may sit in the wait room and keep the others waiting. No event tells that, so once a
// minute: at the second look in a row with none of them in the field the half is over.
function sgr_hWatch(%serial)
{
   if (sgr_hOld(%serial) || !$sgr_hRunning)
      return;
   $sgr_hEmpty++;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (getTeam(%player) == *($sgr_hAtt) && sgr_inField(%player))
         $sgr_hEmpty = 0;
   }
   if ($sgr_hEmpty > 1 && %count > 0)
   {
      sgr_hTime(%serial);
      return;
   }
   schedule("sgr_hWatch(" @ %serial @ ");", 60);
}

// ------------------------------------------------------------------------------------------------------------
// The end of a half
// ------------------------------------------------------------------------------------------------------------

function sgr_hFirstOver()
{
   $sgr_hFirstDown = $sgr_hDown;
   $sgr_hFirstLast = $sgr_hLast;
   %text = *($sgr_hAtt) @ " destroyed " @ $sgr_hDown @ " of " @ $sgr_hTotal;
   if ($sgr_hDown > 0)
      %text = %text @ ", the last after " @ sgr_hText($sgr_hLast);
   sgr_hClose(%text @ ". Now the sides change: " @ *($sgr_hDef) @ " attacks.");
}

function sgr_hSecondOver(%better)
{
   if (%better && $sgr_hDown == $sgr_hFirstDown)
      sgr_hClose(*($sgr_hAtt) @ " wins: as many destroyed, but sooner.");
   else if (%better)
      sgr_hClose(*($sgr_hAtt) @ " wins: " @ $sgr_hDown @ " destroyed, against " @ $sgr_hFirstDown @ ".");
   else if ($sgr_hDown == 0 && $sgr_hFirstDown == 0)
      sgr_hClose("A draw: nobody destroyed anything.");
   else if ($sgr_hDown == $sgr_hFirstDown)
      sgr_hClose(*($sgr_hDef) @ " wins: as many destroyed, but sooner.");
   else
      sgr_hClose(*($sgr_hDef) @ " wins: " @ $sgr_hFirstDown @ " destroyed, against " @ $sgr_hDown @ ".");
}

// As CTFstdLib.cs's winEvent() does it: the box, five seconds later the fade, five more and the map ends.
function sgr_hClose(%text)
{
   $sgr_hOver = true;
   $sgr_hRunning = false;
   setHudTimer(0, 0, "", 1);
   messageBox(0, %text);
   schedule("sgr_hFade(" @ $sgr_hSerial @ ");", 5);
   schedule("sgr_hLeave(" @ $sgr_hSerial @ ");", 10);
}

function sgr_hFade(%serial)
{
   if (!sgr_hOld(%serial) && !$sgr_hStopped)
      fadeEvent(0, "out", 5, 0, 0, 0);
}

function sgr_hLeave(%serial)
{
   if (sgr_hOld(%serial) || $sgr_hStopped)
      return;
   // The second half is due only from here on: a map ended by something else in these ten seconds starts anew next time.
   // With nobody left on the server there is none either.
   if ($sgr_hHalf == 1 && playerManager::getPlayerCount() > 0)
   {
      $sgr_hDue = $missionName;
      $sgr_hDueBy = $sgr_hAtt;
      sgr_hListOurs();
   }
   missionEndConditionMet();
}

// "6 minutes, 20 seconds": multiplayerStdLib.cs's
function sgr_hText(%seconds)
{
   return timeDifference(floor(%seconds), 0);
}

// A dedicated server looks for the map it plays in its mission list and takes the next entry. The first two entries
// become this map until it has been loaded. A hosted game loads the same map again by itself.
function sgr_hListOurs()
{
   $sgr_hStage0 = $MissionCycling::Stage0;
   $sgr_hStage1 = $MissionCycling::Stage1;
   $sgr_hListKept = true;
   $MissionCycling::Stage0 = $server::Mission;
   $MissionCycling::Stage1 = $server::Mission;
}

function sgr_hListBack()
{
   if ($sgr_hListKept != true)
      return;
   $MissionCycling::Stage0 = $sgr_hStage0;
   $MissionCycling::Stage1 = $sgr_hStage1;
   $sgr_hListKept = false;
}
