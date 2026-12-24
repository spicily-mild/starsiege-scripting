// FILENAME: smallModesLib.cs
//
// Two small games for deathmatch on any map. A map plays one of them.
//   CARRY IT OFF   One flag stands on the map. Drive to it and you have it. Take it off the map: so many metres away from
//                  where it stood, in any direction. Destroy the one who has it, and it lies there for anybody.
//   EVERY POINT    A few flags stand on the map. Who has been at all of them first, in any order, wins the round.
//                  Shooting is allowed.
// Untested: tried in a simulation of the script, not yet played in the game.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("smallModesLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. In your onMissionStart() write ONE of these, with places on your map (x is east, y is north):
//         smo_carry(x, y, edge);         the flag stands at x, y; "off the map" is edge metres away from there
//      or
//         smo_point(x, y);               one line for each point, 1 to 16 of them
//         smo_everyPoint();              after the last point
//      Your map has a marker there? Then  smo_point(getPosition("MissionGroup/redBase/NavRed", x),
//      getPosition("MissionGroup/redBase/NavRed", y));
//   4. In onMissionEnd() write  smo_stop();
//   5. If you want it on the scoreboard: smo_wins, smo_done and smo_where are ready for a column, and smo_score(%a) is
//      what a player's wins are worth. The two example maps show it: DM_Carry_It_Off.cs and DM_Every_Point.cs.
//   No vehicle:: or player:: function is replaced or needed.
//   Not beside baronLib.cs or leaderLib.cs: the carrier's glow and theirs would take each other away.
//
// GOOD TO KNOW
//   * A place counts only for a vehicle that drives up to it. Who stands there when the flag is put down, or drops in
//     beside it, must first leave it. So nobody gets anything by waiting on the spot or by being destroyed.
//   * With fewer than $smo_needed players on the server everything works, but a win is not counted. If they were enough
//     for a moment of this round, or since this flag was put out, it counts: leaving does not take a win from anybody.
//     Once everybody has left, that is over.
//   * Computer vehicles neither take the flag nor reach points. They may be on the map as enemies.
//   * It is made for deathmatch. In team play each player still plays for himself, and the team table shows no wins.
//
// WHOSE WORK THIS IS (more beside the lines)
//   The two games are the Recovery Mission and the Race of CyberStorm 2: their idea only.
//   Gen. Raven's flag tag (FTAG_Lunar_Crater.cs): the holder's distance from the middle looked at once a second.
//   Orogogus, [OF] Pincushion and Dolf Kooz: the names of the directions (OVBearing() in OVStdLib.cs).
//   Dynamix: the carrier's glow and the hidden flag (CTFstdLib.cs), a distance by sqrt() (multiplayerStdLib.cs).
//   Neither game is in a script we know: the rules here are proposals.
//
// WHAT IS NOT KNOWN
//   * Whether a vehicle can drive through a flag made by a script. It need not: $smo_near is enough.
//   * Whether somebody can destroy such a flag. The place would go on working, and a new flag is made: at the next round,
//     or as soon as the flag to carry is put down again.
//   * Whether every player sees the markers with the N key from far away. One made like this was seen from 148 m.

$smo_serial++;                  // a new number at every load: what an older mission still had running stops itself
$smo_mode = "";                 // "carry" or "points", once one of them is started
$smo_points = 0;
$smo_wide = 0;

// ---- settings: change them AFTER the exec ----
$smo_near = 40;                 // chosen here: metres within which a vehicle is at a flag
$smo_worth = 10;                // chosen here: points for a win, in smo_score(); a stock kill is worth 3
$smo_needed = 2;                // players on the server from which on a win counts; 1: also when you are alone
$smo_pause = 20;                // chosen here: seconds from a win to the next flag, or to the next round

$smo_holdTime = 180;            // carry: seconds one player may have the flag; then it is put back where it began
$smo_lieTime = 60;              // carry: seconds a dropped flag lies there; then it is put back
$smo_tell = 30;                 // carry: every so many seconds all are told where the carrier is; 0: never

$smo_carryShape = "team1.dts";  // the yellow flag of the stock CTF maps; team2.dts blue, team4.dts purple
$smo_pointShape = "team2.dts";

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function smo_carry(%x, %y, %edge)
{
   if (!smo_begin())
      return;
   if (%edge < 200)
   {
      echo("smallModesLib: ", %edge, " metres to the edge is too near, 200 is taken");
      %edge = 200;
   }
   // is there ground on all four sides? -999 is read where there is none
   if (getTerrainHeight(%x + %edge, %y) < -900 || getTerrainHeight(%x - %edge, %y) < -900 ||
       getTerrainHeight(%x, %y + %edge) < -900 || getTerrainHeight(%x, %y - %edge) < -900)
      echo("smallModesLib: the ground ends before ", %edge, " metres: take a smaller number");
   $smo_x[1] = %x;
   $smo_y[1] = %y;
   $smo_wide = %edge;
   smo_marker(%x, %y);
   $smo_flag = smo_shape($smo_carryShape, %x, %y);
   $smo_mode = "carry";
   smo_flagHome();
   schedule("smo_look(" @ $smo_serial @ ");", 1);
}

function smo_point(%x, %y)
{
   if ($smo_mode != "")
   {
      echo("smallModesLib: smo_point() is too late, the game is already running");
      return;                                        // else the round would need a point that has no flag
   }
   if ($smo_points >= 16)
   {
      echo("smallModesLib: 16 points are the most");
      return;
   }
   $smo_points++;
   $smo_x[$smo_points] = %x;
   $smo_y[$smo_points] = %y;
}

function smo_everyPoint()
{
   if ($smo_points < 1 && $smo_mode == "")
   {
      echo("smallModesLib: no point: smo_point(x, y); comes first");
      return;
   }
   if (!smo_begin())
      return;
   %bit = 1;
   for (%i = 1; %i <= $smo_points; %i++)
   {
      smo_marker($smo_x[%i], $smo_y[%i]);
      $smo_shape[%i] = smo_shape($smo_pointShape, $smo_x[%i], $smo_y[%i]);
      $smo_bit[%i] = %bit;
      %bit = %bit * 2;
   }
   $smo_mode = "points";
   smo_newRound();
   schedule("smo_look(" @ $smo_serial @ ");", 1);
}

// From the map's onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next
// mission; this makes the one of this library stop.
function smo_stop()
{
   $smo_serial++;
   $smo_mode = "";
}

// For the scoreboard: each gets a player ID.
function smo_score(%player)
{
   return smo_wins(%player) * $smo_worth;
}

function smo_wins(%player)
{
   if (%player.smo_serial != $smo_serial)
      return 0;                                      // what he won on an earlier map is over
   return %player.smo_won;
}

// How far he is in this round: "3 of 5".
function smo_done(%player)
{
   if ($smo_mode != "points")
      return "";
   %n = 0;
   if (%player.smo_serial == $smo_serial && %player.smo_round == $smo_round)
      %n = %player.smo_n;
   return %n @ " of " @ $smo_points;
}

// The way to the flag, to the nearest point he still needs, or (for the carrier) how far it still is to the edge.
function smo_where(%player)
{
   %v = smo_vehicle(%player);
   if ($smo_mode == "" || %v == 0)
      return "";
   if ($smo_state == "pause")
      return "soon";
   if ($smo_mode == "points")
   {
      %i = smo_nearest(%player, %v);
      if (%i == 0)
         return "";
      return smo_way(%v, $smo_x[%i], $smo_y[%i]);
   }
   if ($smo_state == "carried" && $smo_player == %player)
      return "edge " @ smo_round10($smo_wide - smo_dist($smo_flagX, $smo_flagY, $smo_x[1], $smo_y[1])) @ " m";
   return smo_way(%v, $smo_flagX, $smo_flagY);
}

// ------------------------------------------------------------------------------------------------------------
// Both games
// ------------------------------------------------------------------------------------------------------------

function smo_begin()
{
   if ($smo_mode != "")
   {
      echo("smallModesLib: a map plays one of the two games, and ", $smo_mode, " is already running");
      return false;
   }
   %g = newObject("smo_things", SimGroup);
   addToSet("MissionGroup", %g);                     // so the next mission load deletes everything in it
   $smo_round = 0;
   $smo_age = 0;
   return true;
}

// The marker for the N key. A run showed one made and set up like this (retail 1.000 and 1.003r).
function smo_marker(%x, %y)
{
   %m = newObject("smo_nav", ESNavMarker);
   addToSet("MissionGroup/smo_things", %m);
   setPosition(%m, %x, %y, getTerrainHeight(%x, %y));
   if ($server::TeamPlay != true)
      setTeam(%m, *IDSTR_TEAM_RED);                  // DMstdLib.cs makes every player Red
   setNavMarker(%m, true);
}

function smo_shape(%file, %x, %y)
{
   %s = newObject("smo_flag", StaticShape, %file);
   addToSet("MissionGroup/smo_things", %s);
   setPosition(%s, %x, %y, getTerrainHeight(%x, %y));
   return %s;
}

// The flag if it still stands, else a new one in its place.
function smo_whole(%s, %file, %x, %y)
{
   if (isObject(%s))
   {
      if (!isGroupDestroyed(%s))
         return %s;
      deleteObject(%s);
   }
   return smo_shape(%file, %x, %y);
}

// Once a second. The game has no event for "so far away from a place", and a trigger made by a script is small. So the
// look also sees that a carrier is gone, and no vehicle::onDestroyed() has to be copied for it.
function smo_look(%serial)
{
   if (%serial != $smo_serial || !isObject("MissionGroup/smo_things"))
      return;                                        // the mission has ended
   schedule("smo_look(" @ %serial @ ");", 1);
   $smo_age++;                                       // seconds since the flag or the round last changed
   %count = playerManager::getPlayerCount();
   if (%count >= $smo_needed)
      $smo_enough = 1;                               // this flag or round counts, also if somebody leaves before its end
   else if (%count == 0)
      $smo_enough = 0;                               // all have left: who comes next and is alone wins nothing by them
   if ($smo_mode == "carry")
      smo_lookCarry();
   else
      smo_lookPoints();
}

// The vehicle a player has in the field, or 0. After a death playerNumToVehicleId() goes on giving the wreck.
function smo_vehicle(%player)
{
   %v = playerManager::playerNumToVehicleId(%player);
   if (!%v || !isObject(%v))
      return 0;
   if (isGroupDestroyed(%v))
      return 0;
   return %v;
}

// The first time a player is seen on this map: what he won before is over.
function smo_fresh(%player)
{
   if (%player.smo_serial == $smo_serial)
      return;
   %player.smo_serial = $smo_serial;
   %player.smo_won = 0;
   %player.smo_round = 0;
}

function smo_win(%player)
{
   if ($smo_enough)
      %player.smo_won++;
   else
      say(%player, 0, "It does not count: " @ $smo_needed @ " players are needed for that.");
}

function smo_dist(%x1, %y1, %x2, %y2)
{
   %dx = %x2 - %x1;
   %dy = %y2 - %y1;
   return sqrt(%dx * %dx + %dy * %dy);
}

function smo_round10(%m)
{
   if (%m < 0)
      return 0;
   return floor(%m / 10 + 0.5) * 10;
}

// "north-west 640 m": from a vehicle to a place.
function smo_way(%v, %x, %y)
{
   return smo_fromTo(getPosition(%v, x), getPosition(%v, y), %x, %y);
}

// The sectors are those of OVBearing() (OVStdLib.cs): 0.866 is the cosine of 30 degrees.
function smo_fromTo(%x1, %y1, %x2, %y2)
{
   %m = smo_dist(%x1, %y1, %x2, %y2);
   if (%m < 10)
      return "0 m";
   %dx = (%x2 - %x1) / %m;
   %dy = (%y2 - %y1) / %m;
   %ns = "";
   if (%dy >= 0.5)
      %ns = "north";
   if (%dy <= -0.5)
      %ns = "south";
   %ew = "";
   if (%dx > 0.5)
      %ew = "east";
   if (%dx < -0.5)
      %ew = "west";
   if (%ns != "" && %ew != "")
      %ns = %ns @ "-";
   return %ns @ %ew @ " " @ smo_round10(%m) @ " m";
}

// ------------------------------------------------------------------------------------------------------------
// Carry it off
// ------------------------------------------------------------------------------------------------------------
// $smo_state: "home" it stands where it began, "lies" somebody dropped it, "carried", "pause" it has been carried off.
// $smo_flagX, $smo_flagY: where it is, or where its carrier was a second ago.

function smo_flagHome()
{
   $smo_state = "home";
   $smo_age = 0;
   $smo_enough = 0;
   $smo_put = 1;                                     // who stands there at the next look must first leave
   smo_flagAt($smo_x[1], $smo_y[1]);
}

function smo_flagAt(%x, %y)
{
   $smo_flagX = %x;
   $smo_flagY = %y;
   $smo_flag = smo_whole($smo_flag, $smo_carryShape, %x, %y);
   setPosition($smo_flag, %x, %y, getTerrainHeight(%x, %y));
   setShapeVisibility($smo_flag, true);
}

function smo_lookCarry()
{
   if ($smo_state == "carried")
      smo_carrier();
   else if ($smo_state == "pause" && $smo_age >= $smo_pause)
   {
      smo_flagHome();
      say(0, 0, "<F2>A new flag stands in the middle.");
   }
   else if ($smo_state == "lies" && $smo_age >= $smo_lieTime)
   {
      smo_flagHome();
      say(0, 0, "<F2>Nobody took the flag. It is back in the middle.");
   }

   // everybody in the field: who is new, who is at the flag, and who of them is the nearest
   %free = ($smo_state == "home" || $smo_state == "lies");
   %best = $smo_near;
   %taker = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      smo_fresh(%player);
      %v = smo_vehicle(%player);
      if (%v)
      {
         %m = smo_dist(getPosition(%v, x), getPosition(%v, y), $smo_flagX, $smo_flagY);
         %new = !%v.smo_seen;
         %v.smo_seen = 1;
         if (%free && %m <= $smo_near)
         {
            if (%new || $smo_put)
            {
               %v.smo_wait = 1;
               say(%player, 0, "<F2>To take the flag, drive away from it and come back.");
            }
            if (!%v.smo_wait && %m <= %best)
            {
               %best = %m;
               %taker = %player;
            }
         }
         else
            %v.smo_wait = 0;
         if (%new && %player.smo_round != 1)
         {
            %player.smo_round = 1;                   // told once a map, at his first drop-in
            say(%player, 0, "<F2>Carry the flag " @ $smo_wide @ " m away from the middle, in any direction. The N key shows the middle.");
         }
         if (%new && $smo_state != "pause" && %m > $smo_near)
            say(%player, 0, "<F2>The flag: " @ smo_way(%v, $smo_flagX, $smo_flagY) @ " from you.");
      }
   }
   if (%free)
      $smo_put = 0;
   if (%taker)
      smo_take(%taker);
}

function smo_take(%player)
{
   $smo_state = "carried";
   $smo_age = 0;
   $smo_player = %player;
   $smo_carrier = smo_vehicle(%player);
   $smo_name = getName(%player);                     // kept: he may leave the server with it
   setShapeVisibility($smo_flag, false);
   setVehicleSpecialIdentity($smo_carrier, true, "Yellow");     // the glow of CTFstdLib.cs's carrier
   say(0, 0, "<F2>" @ $smo_name @ " has the flag!");
   say(%player, 0, "<F2>Away from the middle with it, any direction, until you are " @ $smo_wide @ " m from it. You have " @ $smo_holdTime @ " seconds.");
}

function smo_carrier()
{
   // destroyed, gone from the server, or in another vehicle: a new one may have the old one's number, but not its smo_seen
   %v = smo_vehicle($smo_player);
   if (%v != $smo_carrier || !%v.smo_seen)
   {
      if (isObject($smo_carrier))
         setVehicleSpecialIdentity($smo_carrier, false);
      $smo_state = "lies";
      $smo_age = 0;
      smo_flagAt($smo_flagX, $smo_flagY);
      say(0, 0, "<F2>" @ $smo_name @ " has lost the flag, " @ smo_fromMiddle() @ ".");
      return;
   }
   $smo_flagX = getPosition($smo_carrier, x);
   $smo_flagY = getPosition($smo_carrier, y);
   if (smo_dist($smo_x[1], $smo_y[1], $smo_flagX, $smo_flagY) >= $smo_wide)
   {
      setVehicleSpecialIdentity($smo_carrier, false);
      $smo_state = "pause";
      $smo_age = 0;
      say(0, 0, "<F2>" @ $smo_name @ " has carried the flag off the map! The next one comes in " @ $smo_pause @ " seconds.");
      smo_win($smo_player);
      return;
   }
   if ($smo_age >= $smo_holdTime)
   {
      setVehicleSpecialIdentity($smo_carrier, false);
      smo_flagHome();
      say(0, 0, "<F2>" @ $smo_name @ " was too slow. The flag is back in the middle.");
      return;
   }
   if ($smo_tell >= 1 && $smo_age % $smo_tell == 0)
      say(0, 0, "<F2>" @ $smo_name @ " has the flag, " @ smo_fromMiddle() @ ".");
}

function smo_fromMiddle()
{
   return smo_fromTo($smo_x[1], $smo_y[1], $smo_flagX, $smo_flagY) @ " from the middle";
}

// ------------------------------------------------------------------------------------------------------------
// Every point
// ------------------------------------------------------------------------------------------------------------
// $smo_state: "on" or "pause". What a player has reached is one number, %player.smo_got: a bit for each point.

function smo_newRound()
{
   $smo_round++;
   $smo_state = "on";
   $smo_age = 0;
   $smo_enough = 0;
   for (%i = 1; %i <= $smo_points; %i++)
      $smo_shape[%i] = smo_whole($smo_shape[%i], $smo_pointShape, $smo_x[%i], $smo_y[%i]);
}

function smo_lookPoints()
{
   if ($smo_state == "pause")
   {
      if ($smo_age < $smo_pause)
         return;
      smo_newRound();
      say(0, 0, "<F2>A new round: be the first at all " @ $smo_points @ " points.");
   }
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count && $smo_state == "on"; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      smo_fresh(%player);
      %v = smo_vehicle(%player);
      if (%v)
         smo_racer(%player, %v);
   }
}

function smo_racer(%player, %v)
{
   if (%player.smo_round != $smo_round)
   {
      %player.smo_round = $smo_round;
      %player.smo_got = 0;
      %player.smo_n = 0;
      %player.smo_from = getCurrentTime();           // his own clock: a late one is not measured from the round's start
   }
   %at = smo_pointAt(%v);
   if (%v.smo_seen != $smo_round)
   {
      // the first look at this vehicle in this round. Where it stands already does not count
      %v.smo_seen = $smo_round;
      %v.smo_at = %at;
      if (%at)
         say(%player, 0, "<F2>This point counts when you drive away and come back.");
      else
         say(%player, 0, "<F2>" @ %player.smo_n @ " of " @ $smo_points @ " points. Nearest: " @ smo_where(%player) @ ". The N key shows the points.");
      return;
   }
   if (%at == %v.smo_at)
      return;
   %v.smo_at = %at;
   if (!%at || (%player.smo_got & $smo_bit[%at]))
      return;

   %player.smo_got = %player.smo_got | $smo_bit[%at];
   %player.smo_n++;
   if (%player.smo_n < $smo_points)
   {
      say(%player, 0, "<F2>" @ %player.smo_n @ " of " @ $smo_points @ " points. Nearest: " @ smo_where(%player) @ ".");
      if (%player.smo_n == $smo_points - 1 && $smo_points > 2)
         say(0, 0, "<F2>" @ getName(%player) @ " needs one more point!");
      return;
   }
   $smo_state = "pause";
   $smo_age = 0;
   say(0, 0, "<F2>" @ getName(%player) @ " was at all " @ $smo_points @ " points, in " @ smo_clock(getCurrentTime() - %player.smo_from) @ ". The next round starts in " @ $smo_pause @ " seconds.");
   smo_win(%player);
}

// The number of the point a vehicle is at, or 0.
function smo_pointAt(%v)
{
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   for (%i = 1; %i <= $smo_points; %i++)
   {
      if (smo_dist(%x, %y, $smo_x[%i], $smo_y[%i]) <= $smo_near)
         return %i;
   }
   return 0;
}

// The nearest point he still needs, or 0.
function smo_nearest(%player, %v)
{
   %got = 0;
   if (%player.smo_serial == $smo_serial && %player.smo_round == $smo_round)
      %got = %player.smo_got;
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   %best = 0;
   for (%i = 1; %i <= $smo_points; %i++)
   {
      if (!(%got & $smo_bit[%i]))
      {
         %m = smo_dist(%x, %y, $smo_x[%i], $smo_y[%i]);
         if (%best == 0 || %m < %least)
         {
            %best = %i;
            %least = %m;
         }
      }
   }
   return %best;
}

// 192 seconds as 3:12.
function smo_clock(%s)
{
   %min = floor(%s / 60);
   %sec = %s - %min * 60;
   if (%sec < 10)
      %sec = "0" @ %sec;
   return %min @ ":" @ %sec;
}
