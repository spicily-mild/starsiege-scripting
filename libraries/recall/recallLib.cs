// FILENAME: recallLib.cs
//
// Squads of computer vehicles that turn back to defend their base. For a map with two teams, a base each, and squads that
// attack. When a base is hit, that side's squads that are less than halfway to the enemy's base go back, fight there, and
// set out again when it is quiet. Those further on carry on, and at least one squad in three always stays on the attack.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; this head, step 4: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). README.md has it step by step.
//   1. Put this file beside the map and write  exec("recallLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. In onMissionStart(), first the two sides, then one line for each squad:
//         rcl_side(*IDSTR_TEAM_YELLOW, "MissionGroup/YellowBase/n1");      team, a marker in the middle of its base
//         rcl_side(*IDSTR_TEAM_RED, "MissionGroup/RedBase/n1");
//         rcl_squad("MissionGroup/redOne", "MissionGroup/yellowPath");     the squad's group, where it attacks: one
//      marker, or a group of markers it patrols. "" = the middle of the enemy's base. Do not order the squads yourself.
//   4. In onMissionEnd():  rcl_stop();  If your map has none, write it with  logStandardMissionEnd();  as its first line:
//      yours replaces the stock one, which does that.
//   5. One line more in your copy of the stock library's
//         structure::onAttacked(%this, %attacker)        rcl_baseHit(%this, %attacker);
//         turret::onAttacked(%this, %attacker)           rcl_baseHit(%this, %attacker);
//         vehicle::onAttacked(%this, %attacker)          rcl_onAttacked(%this, %attacker);
//         vehicle::onDestroyed(%destroyed, %destroyer)   rcl_onDestroyed(%destroyed);
//         vehicle::onAdd(%this)                          rcl_onAdd(%this);    above any "return": it is for computer vehicles
//   A whole map that uses it: WAR_Recall.cs.
//
// GOOD TO KNOW
//   * A base is hit when an enemy hits a building or turret of its team, anywhere, or any vehicle of the side within
//     $rcl_base metres of its marker. A building with no team set in the map does not count, nor does any building made
//     of a .dis file (StaticInterior): getTeam() of it is Neutral, and prints "is not a vehicle or staticshape".
//   * In capture the flag: CTFstdLib.cs counts a team's vehicles, but adds only players' and takes off everybody's, so
//     a squad's losses can hide the team's flag. The cure of respawnLib.cs (a proposal), once, as the FIRST line of your
//     copy of vehicle::onDestroyed():
//        if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);
//   * A squad is where its leader is. A destroyed leader is replaced by the nearest of its squad.
//   * With respawnLib.cs: give the same group to rwn_add(), with "" as its orders. One that comes back guards its place
//     until its squad gets a new order or has nobody left in the field; a new squad sets out when all are back.
//   * A building whose script class has an onAttacked function of its own does not reach the general one: call
//     rcl_baseHit(%this, %attacker); from that function.
//   * What does not go as planned is told on the console: look for "recallLib:".
//
// WHOSE WORK THIS IS
//   Dynamix: a squad ordered from structure::onAttacked() and turret::onAttacked() (campaign CA4.cs), a base's defender
//   that goes for the attacker, with a pause between two orders (HB1.cs), leader, formation and one order to the leader
//   (HC2.cs), a new leader for a dead one (CC3.cs), a whole group sent at an attacker (cb3.cs). The call for help is an
//   idea from Dynamix's EarthSiege. Squads called back by how far they have come are a proposal, in no script we have:
//   so are the share that stays, the two pauses and the choice of who helps.
//
// WHAT IS NOT KNOWN
//   * What a vehicle does that is called back with an enemy close by. It may take that enemy again at once.
//   * Whether the members follow their leader over a long way: Rock found the order Formation unreliable. If they stand
//     about, set  $rcl_formation = "";  and each gets the squad's order itself.

$rcl_serial++;                  // a new number at every load: what an older mission still had running stops itself
$rcl_sides = 0;
$rcl_squads = 0;

// ---- settings: change them AFTER the exec ----
$rcl_keep = 3;                  // one squad in so many, and always at least one, is never called back
$rcl_quiet = 45;                // seconds without a hit until the squads set out again
$rcl_rest = 120;                // seconds after that in which the same squad is not called back a second time
$rcl_base = 700;                // metres round the marker in which a hit on a vehicle counts as an attack on the base
$rcl_formation = "Delta";       // the squad's formation (stock datFormation.cs: 9 places); "": none, each for itself
$rcl_help = true;               // a vehicle under fire away from its base calls the nearest squad that has no target
$rcl_say = true;                // the side's players are told when squads turn back or set out

// ---- numbers of the library itself, chosen here ----
$rcl_most = 16;                 // squads, both sides together
$rcl_step = 20;                 // seconds at least between two looks at who is to be called back
$rcl_moved = 250;               // metres from the last place that was hit at which the defenders are sent to the new one
$rcl_aside = 50;                // they stop so far from the thing that was hit, on the side of the base's middle
$rcl_joinAfter = 10;            // seconds after a vehicle was made: by then another library has placed and ordered it
$rcl_gather = 45;               // a squad that is forming anew waits so long after its first member for the others
$rcl_helpNear = 600;            // metres in which help is looked for
$rcl_helpEvery = 40;            // seconds between two calls for help of one side
$rcl_helpFor = 60;              // seconds until the helpers go on with what they did

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart(), twice: before the squads.
function rcl_side(%team, %home)
{
   %h = getObjectId(%home);
   if ($server::TeamPlay != true || $rcl_sides >= 2 || rcl_tag(%team) == "" || %h == "" || !isObject(%h))
   {
      echo("recallLib: rcl_side() wants team play, two sides, a team and a marker, not: ", %team, ", ", %home);
      return;
   }
   $rcl_sides++;
   %s = $rcl_sides;
   $rcl_team[%s] = %team;
   $rcl_home[%s] = %h;
   $rcl_alarm[%s] = false;
   $rcl_hitAt[%s] = 0;                               // when the base was last hit
   $rcl_asked[%s] = 0;                               // when it was last asked who is to come back
   $rcl_heard[%s] = 0;                               // before this time no hit on a vehicle is looked at
   $rcl_helpAt[%s] = 0;                              // before this time nobody is asked for help
   $rcl_map = $server::MissionFileName;              // stock loadMission() sets it at every load
}

// From onMissionStart(), once for each squad.
function rcl_squad(%group, %goal)
{
   %g = getObjectId(%group);
   if ($rcl_sides != 2 || $rcl_squads >= $rcl_most || %g == "" || !isObject(%g))
   {
      echo("recallLib: two rcl_side() lines first, then up to ", $rcl_most, " squads. Left out: ", %group);
      return;
   }
   %v = rcl_nextLeader(%g, 0);
   %s = 0;
   if (%v)
      %s = rcl_sideOf(%v);
   if (%s == 0)
   {
      echo("recallLib: no vehicle of the two sides in ", %group);
      return;
   }
   if (%goal == "")
      %goal = $rcl_home[3 - %s];
   else if (!isObject(%goal))
   {
      echo("recallLib: no such place to attack: ", %goal);
      %goal = $rcl_home[3 - %s];
   }
   $rcl_squads++;
   %q = $rcl_squads;
   $rcl_group[%q] = %g;
   $rcl_of[%q] = %s;
   $rcl_goal[%q] = %goal;
   $rcl_size[%q] = rcl_count(%g);
   $rcl_lead[%q] = 0;
   $rcl_state[%q] = "wait";                          // "wait" forming, "out" on the attack, "back" at the base
   $rcl_free[%q] = 0;                                // before this time it is not called back
   $rcl_turn[%q] = 0;
   // an order in the moment a vehicle is made is often lost; and not all squads in the same moment
   schedule("rcl_go(" @ %q @ ", " @ $rcl_serial @ ");", 1 + %q * 0.3);
}

// From onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next mission; this
// makes all of this library's stop.
function rcl_stop()
{
   $rcl_serial++;
   $rcl_sides = 0;
   $rcl_squads = 0;
}

// From structure::onAttacked() and turret::onAttacked().
function rcl_baseHit(%this, %attacker)
{
   if ($rcl_sides != 2 || %this == %attacker)
      return;
   %s = rcl_sideOf(%this);
   if (%s != 0 && rcl_isEnemy(%attacker, %s))
      rcl_alarm(%s, %this);
}

// From vehicle::onAttacked(), which runs for every shot that hits: the cheap questions come first.
function rcl_onAttacked(%this, %attacker)
{
   if ($rcl_sides != 2 || %this == %attacker)
      return;
   %s = rcl_sideOf(%this);
   if (%s == 0 || getSimTime() < $rcl_heard[%s])
      return;
   if (!rcl_isEnemy(%attacker, %s))
      return;
   $rcl_heard[%s] = getSimTime() + 1;
   if (getDistance(%this, $rcl_home[%s]) < $rcl_base)
      rcl_alarm(%s, %this);
   else if ($rcl_help == true && getSimTime() >= $rcl_helpAt[%s])
      rcl_callHelp(%s, %this, %attacker);
}

// From vehicle::onDestroyed().
function rcl_onDestroyed(%destroyed)
{
   %q = rcl_squadOf(%destroyed);
   if (%q == 0)
      return;
   if ($rcl_lead[%q] != %destroyed)
      return;
   %new = rcl_nextLeader($rcl_group[%q], %destroyed);
   if (%new)
   {
      $rcl_turn[%q]++;                               // these orders end a call for help too
      rcl_lead(%q, %new);
      rcl_orders(%q);
      return;
   }
   // nobody left in the field: those who come back form it anew
   $rcl_lead[%q] = 0;
   $rcl_state[%q] = "wait";
   $rcl_turn[%q]++;
   rcl_share($rcl_of[%q]);
   schedule("rcl_joined(" @ %q @ ", " @ $rcl_serial @ ");", 1);       // some may be back already
}

// From vehicle::onAdd(). The vehicle is not in its group yet in this moment.
function rcl_onAdd(%this)
{
   if ($rcl_squads < 1 || playerManager::vehicleIdToPlayerNum(%this) != 0)
      return;
   schedule("rcl_arrived(" @ %this @ ", " @ $rcl_serial @ ");", $rcl_joinAfter);
}

// ------------------------------------------------------------------------------------------------------------
// The base is hit
// ------------------------------------------------------------------------------------------------------------

function rcl_alarm(%s, %at)
{
   %now = getSimTime();
   $rcl_hitAt[%s] = %now;
   if ($rcl_alarm[%s] != true)
   {
      $rcl_alarm[%s] = true;
      rcl_place(%s, %at);
      %wait = $rcl_quiet;
      if (%wait < 5)
         %wait = 5;
      schedule("rcl_isQuiet(" @ %s @ ", " @ $rcl_serial @ ");", %wait);
   }
   else
   {
      if (%now - $rcl_asked[%s] < $rcl_step)
         return;
      %dx = getPosition(%at, x) - $rcl_atX[%s];
      %dy = getPosition(%at, y) - $rcl_atY[%s];
      if (%dx > $rcl_moved || %dx < -$rcl_moved || %dy > $rcl_moved || %dy < -$rcl_moved)
      {
         rcl_place(%s, %at);
         for (%q = 1; %q <= $rcl_squads; %q++)
         {
            if ($rcl_of[%q] == %s && $rcl_state[%q] == "back")
               rcl_orders(%q);
         }
      }
   }
   rcl_callBack(%s);
}

// Where the defenders go: near what was hit, a little toward the middle of the base, so not into the building itself.
function rcl_place(%s, %at)
{
   %x = getPosition(%at, x);
   %y = getPosition(%at, y);
   $rcl_atX[%s] = %x;                                // the thing itself, to know whether the next hit is elsewhere
   $rcl_atY[%s] = %y;
   %dx = getPosition($rcl_home[%s], x) - %x;
   %dy = getPosition($rcl_home[%s], y) - %y;
   %far = sqrt(%dx * %dx + %dy * %dy);
   %part = 1;
   if (%far > $rcl_aside)
      %part = $rcl_aside / %far;
   $rcl_toX[%s] = %x + %dx * %part;
   $rcl_toY[%s] = %y + %dy * %part;
}

// How many squads of a side may be at the base: all that are in the field, less the share that stays on the attack.
function rcl_mayDefend(%s)
{
   %n = 0;
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_of[%q] == %s && $rcl_state[%q] != "wait")
         %n++;
   }
   %keep = $rcl_keep;
   if (%keep < 1)
      %keep = 1;
   return %n - floor((%n + %keep - 1) / %keep);
}

function rcl_atBase(%s)
{
   %n = 0;
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_of[%q] == %s && $rcl_state[%q] == "back")
         %n++;
   }
   return %n;
}

// The nearest first, until the share that stays is reached.
function rcl_callBack(%s)
{
   $rcl_asked[%s] = getSimTime();
   %room = rcl_mayDefend(%s) - rcl_atBase(%s);
   %called = 0;
   while (%called < %room)
   {
      %best = 0;
      %near = 0;
      for (%q = 1; %q <= $rcl_squads; %q++)
      {
         if ($rcl_of[%q] == %s && $rcl_state[%q] == "out" && $rcl_free[%q] <= getSimTime())
         {
            %v = $rcl_lead[%q];
            if (rcl_alive(%v))
            {
               %own = getDistance(%v, $rcl_home[%s]);
               if (%own < getDistance(%v, $rcl_home[3 - %s]) && (%best == 0 || %own < %near))
               {
                  %best = %q;
                  %near = %own;
               }
            }
         }
      }
      if (%best == 0)
         %room = 0;                                  // nobody else is less than halfway
      else
      {
         $rcl_state[%best] = "back";
         rcl_orders(%best);
         %called++;
      }
   }
   if (%called > 0)
      rcl_tell(%s, "Our base is under attack. Squads turning back: " @ %called);
}

// Asked again until nothing has hit the base for $rcl_quiet seconds.
function rcl_isQuiet(%s, %serial)
{
   if (rcl_isOver(%serial))
      return;
   %left = $rcl_hitAt[%s] + $rcl_quiet - getSimTime();
   if (%left > 0.5)
   {
      if (%left < 1)
         %left = 1;
      schedule("rcl_isQuiet(" @ %s @ ", " @ %serial @ ");", %left);
      return;
   }
   $rcl_alarm[%s] = false;
   %sent = 0;
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_of[%q] == %s && $rcl_state[%q] == "back")
      {
         rcl_setOut(%q);
         %sent++;
      }
   }
   if (%sent > 0)
      rcl_tell(%s, "Our base is quiet. Squads setting out again: " @ %sent);
}

function rcl_setOut(%q)
{
   $rcl_state[%q] = "out";
   $rcl_free[%q] = getSimTime() + $rcl_rest;
   rcl_orders(%q);
}

// A squad of the attack is gone. If too few are left there, one leaves the base before it is quiet.
function rcl_share(%s)
{
   if (rcl_atBase(%s) <= rcl_mayDefend(%s))
      return;
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_of[%q] == %s && $rcl_state[%q] == "back")
      {
         rcl_setOut(%q);
         return;
      }
   }
}

// ------------------------------------------------------------------------------------------------------------
// A squad
// ------------------------------------------------------------------------------------------------------------

// The orders for what the squad does now. Clear ends a chase; then stock's own way: leader, formation, one order.
function rcl_orders(%q)
{
   %g = $rcl_group[%q];
   %who = %g;
   %speed = medium;                                  // so that the others can keep up
   if ($rcl_state[%q] == "back")
      %speed = high;
   order(%g, Clear);
   order(%g, Speed, %speed);
   if ($rcl_formation != "")
   {
      order(%g, Formation, $rcl_formation);
      %who = $rcl_lead[%q];
   }
   if ($rcl_state[%q] == "back")
   {
      %s = $rcl_of[%q];
      order(%who, Guard, $rcl_toX[%s], $rcl_toY[%s], getTerrainHeight($rcl_toX[%s], $rcl_toY[%s]));
   }
   else
      order(%who, Guard, $rcl_goal[%q]);
}

// MakeLeader also moves the vehicle to the front of its group, where the order Formation looks for the leader.
function rcl_lead(%q, %v)
{
   $rcl_lead[%q] = %v;
   order(%v, MakeLeader, true);
}

// A new squad sets out: at the start, and when it has formed anew.
function rcl_go(%q, %serial)
{
   if (rcl_isOver(%serial) || $rcl_state[%q] != "wait")
      return;
   %v = rcl_nextLeader($rcl_group[%q], 0);
   if (!%v)
      return;                                        // the next one to come back asks again
   rcl_lead(%q, %v);
   $rcl_turn[%q]++;
   $rcl_state[%q] = "out";
   $rcl_free[%q] = 0;
   %s = $rcl_of[%q];
   if ($rcl_alarm[%s] == true)
      rcl_callBack(%s);                              // it is needed here: it does not leave first
   if ($rcl_state[%q] == "out")
      rcl_orders(%q);
}

// Ten seconds after a computer vehicle was made: does it lead a squad already, or belong to one that is forming?
function rcl_arrived(%v, %serial)
{
   if (rcl_isOver(%serial) || !rcl_alive(%v))
      return;
   %q = rcl_squadOf(%v);
   if (%q == 0)
      return;
   // it became the leader just after it was made: the order may be lost, or respawnLib.cs has sent it home since
   if ($rcl_lead[%q] == %v && $rcl_turn[%q] > 1)
      rcl_orders(%q);
   rcl_joined(%q, %serial);
}

function rcl_joined(%q, %serial)
{
   if (rcl_isOver(%serial) || $rcl_state[%q] != "wait")
      return;
   %n = rcl_count($rcl_group[%q]);
   if (%n >= $rcl_size[%q])
      rcl_go(%q, %serial);
   else if (%n > 0)
      schedule("rcl_late(" @ %q @ ", " @ $rcl_turn[%q] @ ", " @ %serial @ ");", $rcl_gather);
}

// Not all came back in time: the squad goes with those who are there.
function rcl_late(%q, %turn, %serial)
{
   if (!rcl_isOver(%serial) && $rcl_turn[%q] == %turn)
      rcl_go(%q, %serial);
}

// The first living vehicle of a group; or, for a dead leader, the one nearest to it and not farther off than
// $rcl_base: one that came back and waits at home does not lead from there.
function rcl_nextLeader(%g, %dead)
{
   %best = 0;
   %near = $rcl_base;
   %walk = 0;
   %v = getNextObject(%g, 0);
   while (%v != 0 && %walk < 64)                     // a walk is bounded: one that never ended has hung a server
   {
      if (%v != %dead && rcl_alive(%v))
      {
         if (!%dead)
            return %v;
         %far = getDistance(%v, %dead);
         if (%far < %near)
         {
            %best = %v;
            %near = %far;
         }
      }
      %walk++;
      %v = getNextObject(%g, %v);
   }
   return %best;
}

function rcl_count(%g)
{
   %n = 0;
   %walk = 0;
   %v = getNextObject(%g, 0);
   while (%v != 0 && %walk < 64)
   {
      if (rcl_alive(%v))
         %n++;
      %walk++;
      %v = getNextObject(%g, %v);
   }
   return %n;
}

// ------------------------------------------------------------------------------------------------------------
// Help
// ------------------------------------------------------------------------------------------------------------

function rcl_callHelp(%s, %this, %attacker)
{
   $rcl_helpAt[%s] = getSimTime() + 5;               // nobody there: not asked again at every shot
   if (!rcl_alive(%attacker))
      return;                                        // a wreck whose last shot hit; or a turret: in many maps it cannot
                                                     // be destroyed, the attack would not end
   %mine = rcl_squadOf(%this);
   %best = 0;
   %near = $rcl_helpNear;
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_of[%q] == %s && $rcl_state[%q] == "out" && %q != %mine)
      {
         %v = $rcl_lead[%q];
         if (rcl_alive(%v))
         {
            %far = getDistance(%v, %this);
            if (%far < %near && !getTargetId(%v))
            {
               %best = %q;
               %near = %far;
            }
         }
      }
   }
   if (%best == 0)
      return;
   $rcl_helpAt[%s] = getSimTime() + $rcl_helpEvery;
   order($rcl_group[%best], Attack, %attacker);
   schedule("rcl_helped(" @ %best @ ", " @ $rcl_turn[%best] @ ", " @ $rcl_serial @ ");", $rcl_helpFor);
   %player = playerManager::vehicleIdToPlayerNum(%this);
   if (%player != 0 && $rcl_say == true)
      say(%player, 0, "A squad is coming to help you.");
}

// A chase has no end of its own: seen in test runs. So the helpers are sent on their way again.
function rcl_helped(%q, %turn, %serial)
{
   if (!rcl_isOver(%serial) && $rcl_turn[%q] == %turn && $rcl_state[%q] == "out")
      rcl_orders(%q);
}

// ------------------------------------------------------------------------------------------------------------
// Small ones
// ------------------------------------------------------------------------------------------------------------

function rcl_isOver(%serial)
{
   if (%serial != $rcl_serial)
      return true;
   return ($server::MissionFileName != $rcl_map);    // the host has typed loadMission(): onMissionEnd() was not called
}

function rcl_alive(%v)
{
   if (!%v || !isObject(%v))
      return false;
   if (getVehicleName(%v) == false)                  // a marker or a building in the group is no vehicle
      return false;
   return !isGroupDestroyed(%v);
}

// 1 or 2, or 0 for a third team and for things without one.
function rcl_sideOf(%o)
{
   %team = getTeam(%o);
   if (%team == $rcl_team[1])
      return 1;
   if (%team == $rcl_team[2])
      return 2;
   return 0;
}

function rcl_squadOf(%v)
{
   %g = getGroup(%v);
   for (%q = 1; %q <= $rcl_squads; %q++)
   {
      if ($rcl_group[%q] == %g)
         return %q;
   }
   return 0;
}

// Anybody of another team, a third one too. -1 and 0 stand for a blast by a script.
function rcl_isEnemy(%who, %s)
{
   if (%who < 1 || !isObject(%who))
      return false;
   %team = getTeam(%who);
   return (rcl_tag(%team) != "" && %team != $rcl_team[%s]);
}

// The team's number for say(); "" for what is no team.
function rcl_tag(%team)
{
   if (%team == *IDSTR_TEAM_YELLOW)
      return IDSTR_TEAM_YELLOW;
   if (%team == *IDSTR_TEAM_BLUE)
      return IDSTR_TEAM_BLUE;
   if (%team == *IDSTR_TEAM_RED)
      return IDSTR_TEAM_RED;
   if (%team == *IDSTR_TEAM_PURPLE)
      return IDSTR_TEAM_PURPLE;
   return "";
}

function rcl_tell(%s, %text)
{
   if ($rcl_say == true)
      say(rcl_tag($rcl_team[%s]), 0, %text);
}
