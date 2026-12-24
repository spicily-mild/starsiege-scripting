// FILENAME: rescueLib.cs
//
// Search and rescue, all players together against computer vehicles. Damaged friendly Hercs lie shut down somewhere on
// the map. Find them, then keep the attackers off until help comes. For one to eight people.
// Untested: not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; scan, new vehicle: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("rescueLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. Add to your onMissionStart():
//         rsc_start(places, home);
//      places  the path of a group of drop points or markers: the Hercs lie at some of them, drawn anew at every call.
//              "MissionGroup/DropPointGroup" (the deathmatch drop points) is in nearly every stock map
//      home    the path of a marker in the players' base
//   4. In onMissionEnd() call  rsc_stop();
//   5. If you like: the Score column shows the points of this game when your map has
//         function getPlayerScore(%player) { return rsc_points(%player); }
//      The team board has a Score of its own: copy getTeamScore() from TDM_Rescue.cs too.
//   The server must run team play, with one team for the players (see $rsc_team). A whole map: TDM_Rescue.cs.
//
// WHAT HAPPENS
//   * A distress call: one Herc is down for one to three players on the field, two for four to six, three for more.
//     Who sits in the wait room does not count. Every player is told where the signal is that he should look for:
//     "900 m north-east of you", again every 45 seconds.
//   * Who scans the Herc, or comes within 150 m, has found it. Now the clock runs, and attackers come in waves.
//   * At the end of the clock help drops from the sky, the Herc is started again, and both walk home. The next call
//     follows. A Herc that nobody finds in five minutes, or that is destroyed, is lost.
//   * After five calls everybody reads how many were brought home, and the map ends.
//   Nothing waits for one certain player: who leaves, hides, dies or joins late stops nobody. When all have left the
//   server, the next one who comes begins at call 1.
//
// GOOD TO KNOW
//   * Points: 2 for finding, 1 for each attacker, 5 for everybody who stands within 400 m, not shut down, when help
//     comes. The number of attackers is bound to the clock, so waiting longer earns nothing.
//   * This file answers only for its own vehicles, by their names (rsc_man, rsc_raider). It replaces none of your map's
//     functions, and your vehicle::onDestroyed() still runs for them.
//   * What does not go as planned is told on the console: look for "rescueLib:".
//
// WHOSE WORK THIS IS
//   The idea: Dynamix's EarthSiege (Search & Rescue) and EarthSiege 2. In Starsiege maps before: Com. Sentinal's
//   Rescue_Technician.cs (a damaged friendly Herc is found, then guarded) and Dolf Kooz's rescue.cs. The pod that
//   carries a vehicle: Rock (RocksHorsemen.cs). Drawn places, several Hercs at once, the direction in words and the
//   list of attackers in slots are proposals: no script we know has them in this form.
//
// WHAT IS NOT KNOWN
//   * How long a shut-down Herc lasts under fire, and whether the attackers stay with it or turn to the players. If it
//     is lost too often: a smaller $rsc_help or $rsc_more, or a larger $rsc_waveEach. If never: the other way round.
//   * Whether a player sees the shut-down Herc on his radar, and from how far he can scan it.
//   * How three clocks at once look on the HUD.

$rsc_serial++;                  // a new number at every load: what an older mission still had running stops itself
$rsc_callNo++;                  // the number of a call, never used twice while the server runs
$rsc_open = 0;                  // 1: a game of this file is on
$rsc_n = 0;                     // Hercs of the call that is on, in slots from 1
$rsc_places = 0;
$rsc_home = 0;
$rsc_call = 0;
$rsc_saved = 0;
$rsc_lost = 0;

// ---- settings: change them AFTER the exec. All of them were chosen here ----
$rsc_team = *IDSTR_TEAM_YELLOW;     // the players' team, and that of the Hercs to rescue
$rsc_enemy = *IDSTR_TEAM_PURPLE;    // the attackers' team; it must be another one
$rsc_calls = 5;                 // the map ends after so many calls; 0: it goes on until the server's time limit
$rsc_per = 3;                   // one Herc is down for so many players on the field, three Hercs at the most
$rsc_near = 150;                // metres at which a Herc counts as found without a scan
$rsc_search = 300;              // seconds until a Herc that nobody has found is lost
$rsc_help = 150;                // seconds from the finding until help comes
$rsc_waveEach = 40;             // seconds from one wave to the next; the first comes 10 s after the finding
$rsc_more = 0;                  // so many attackers more in every wave (0: one, and one more for every two players)
$rsc_pilot = 18;                // how well they fight: Dynamix's pilots 16 (weak), 18, 20, 22, 24 (elite).
                                // Never 1 to 15: on version 1.000 of the game such a number ends the server
$rsc_nearest = 500;             // metres: places nearer to home than this are not used,
$rsc_farthest = 1800;           // nor those farther away

// ---- numbers of the library itself ----
$rsc_man[1] = 5;                // the Hercs to rescue: Basilisk, Minotaur, Apocalypse. Only numbers of Hercs may stand
$rsc_man[2] = 2;                // here: a wrong number ends the server with no message
$rsc_man[3] = 1;
$rsc_raider[1] = 20;            // the attackers: Seeker, Goad, Shepherd. The same warning
$rsc_raider[2] = 21;
$rsc_raider[3] = 22;
$rsc_relief = 2;                // who comes to help: a Minotaur
$rsc_hurt = 3000;               // damageObject() at the start; in a run on an Olympian (10000) about 70 of 100 counted
$rsc_most = 10;                 // attackers alive at once, on the whole map
$rsc_from = 500;                // metres from the Herc at which a wave appears
$rsc_off = 250;                 // no wave appears nearer to a player than this
$rsc_guard = 400;               // metres within which a player counts as a defender
$rsc_hint = 45;                 // seconds from one direction to the next
$rsc_first = 15;                // seconds from the start to the first call
$rsc_pause = 20;                // seconds from the end of a call to the next one
$rsc_offMap = -900;             // getTerrainHeight() reads -999 off the map

$rsc_dx[0] = 0;      $rsc_dy[0] = 1;
$rsc_dx[1] = 0.7;    $rsc_dy[1] = 0.7;
$rsc_dx[2] = 1;      $rsc_dy[2] = 0;
$rsc_dx[3] = 0.7;    $rsc_dy[3] = -0.7;
$rsc_dx[4] = 0;      $rsc_dy[4] = -1;
$rsc_dx[5] = -0.7;   $rsc_dy[5] = -0.7;
$rsc_dx[6] = -1;     $rsc_dy[6] = 0;
$rsc_dx[7] = -0.7;   $rsc_dy[7] = 0.7;

Pilot rsc_Survivor
{
   id = 94;                     // chosen here: far from the 28 and up that maps use for their own
   name = "Survivor";
   skill = 0.4;
   accuracy = 0.4;
   aggressiveness = 0.2;
   activateDist = 300.0;
   deactivateBuff = 100.0;
   targetFreq = 4.0;
   trackFreq = 1.0;
   fireFreq = 2.0;
   LOSFreq = 0.8;
   orderFreq = 2.0;
};

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function rsc_start(%places, %home)
{
   if (!rsc_begin(%home))
      return;
   $rsc_placeGroup = %places;
   // a marker made by the map in this same moment still reads 0 0 0
   schedule("rsc_ready(" @ $rsc_serial @ ");", 2);
}

// From the map's onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next
// mission; this makes all of this library's stop. A clock that still runs is taken off the players' screens.
function rsc_stop()
{
   if ($rsc_open)
   {
      for (%i = 1; %i <= 3; %i++)
         setHudTimer(0, 0, "", %i);
   }
   $rsc_serial++;
   $rsc_open = 0;
   $rsc_n = 0;
}

// Is a scheduled text left over from an earlier mission? A host can also change the map with loadMission() in the console.
// Then onMissionEnd() is not called, and a map without this library raises no $rsc_serial: the map's name tells it.
function rsc_isOld(%serial)
{
   if (%serial != $rsc_serial)
      return true;
   if ($server::MissionFileName == $rsc_map)         // stock loadMission() sets it at every load
      return false;
   rsc_stop();
   return true;
}

// For the Score column. Points of an earlier map do not count.
function rsc_points(%player)
{
   if (%player.rsc_stamp == $rsc_serial && %player.rsc_sum)
      return %player.rsc_sum;
   return 0;
}

// ------------------------------------------------------------------------------------------------------------
// These answer for this library's own vehicles only; no other handler is replaced
// ------------------------------------------------------------------------------------------------------------

function rsc_man::vehicle::onScan(%scanned, %scanner, %string)
{
   vehicle::onScan(%scanned, %scanner, %string);     // what a scan always does
   %player = playerManager::vehicleIdToPlayerNum(%scanner);
   if (%player != 0)
   {
      // one that was saved before still walks home, with the same slot
      if (rsc_car(%player) == %scanner && $rsc_body[%scanned.rsc_slot] == %scanned)
         rsc_found(%scanned.rsc_slot, %player);
   }
}

function rsc_man::vehicle::onDestroyed(%destroyed, %destroyer)
{
   vehicle::onDestroyed(%destroyed, %destroyer);     // the death message and the rules, as for any vehicle
   schedule("rsc_wipe(" @ %destroyed @ ", " @ %destroyed.rsc_run @ ", " @ $rsc_serial @ ");", 20);
   %i = %destroyed.rsc_slot;
   if (%i <= $rsc_n && $rsc_body[%i] == %destroyed && $rsc_state[%i] != "done")
      rsc_lost(%i, "has been destroyed.");
}

function rsc_raider::vehicle::onDestroyed(%destroyed, %destroyer)
{
   vehicle::onDestroyed(%destroyed, %destroyer);
   if (%destroyed.rsc_down)
      return;                                        // told a second time
   %destroyed.rsc_down = 1;
   schedule("rsc_wipe(" @ %destroyed @ ", " @ %destroyed.rsc_run @ ", " @ $rsc_serial @ ");", 20);
   %player = playerManager::vehicleIdToPlayerNum(%destroyer);
   if (%player != 0)
      rsc_give(%player, 1);
}

// ------------------------------------------------------------------------------------------------------------
// The calls
// ------------------------------------------------------------------------------------------------------------

// The places that are not too near and not too far; if they are too few, all of them.
function rsc_ready(%serial)
{
   if (rsc_isOld(%serial))
      return;
   rsc_takePlaces($rsc_nearest, $rsc_farthest);
   if ($rsc_places < 4)
   {
      echo("rescueLib: only ", $rsc_places, " places between ", $rsc_nearest, " and ", $rsc_farthest, " m from home: all are used");
      rsc_takePlaces(0, 100000);
   }
   if ($rsc_places < 1)
   {
      echo("rescueLib: no places in ", $rsc_placeGroup, ": there is no game");
      $rsc_open = 0;
      return;
   }
   $rsc_callAt = getSimTime() + $rsc_first;
   rsc_tick(%serial);
}

function rsc_takePlaces(%least, %most)
{
   $rsc_places = 0;
   %walk = 0;
   %o = getNextObject($rsc_placeGroup, 0);
   while (%o != 0 && %walk < 64)                     // a walk is bounded: one that never ended has hung a server
   {
      %far = getDistance(%o, $rsc_home);
      if (rsc_hasPlace(%o) && %far >= %least && %far <= %most)
      {
         $rsc_places++;
         $rsc_place[$rsc_places] = %o;
         $rsc_used[$rsc_places] = 0;
      }
      %walk++;
      %o = getNextObject($rsc_placeGroup, %o);
   }
}

// getPosition() of a group reads 0 (seen in a run).
function rsc_hasPlace(%o)
{
   return (getPosition(%o, x) != 0 || getPosition(%o, y) != 0);
}

// Once a second. Polling, because no event tells that a player has come near; it runs only while the map does.
function rsc_tick(%serial)
{
   if (rsc_isOld(%serial) || !$rsc_open)
      return;
   schedule("rsc_tick(" @ %serial @ ");", 1);
   %now = getSimTime();
   if (playerManager::getPlayerCount() == 0)         // everybody has left: the next one who comes begins at call 1
   {
      rsc_callOff();
      return;
   }
   if ($rsc_n == 0)
   {
      if (%now >= $rsc_callAt && rsc_fighters() > 0)
         rsc_call();
      return;
   }
   for (%i = 1; %i <= $rsc_n; %i++)
   {
      if ($rsc_state[%i] != "done" && !rsc_alive($rsc_body[%i], $rsc_bodyRun[%i]))
         rsc_lost(%i, "is gone.");                   // deleted by something else: nothing told us
      if ($rsc_state[%i] == "hidden")
      {
         %finder = rsc_nearestTo($rsc_body[%i], $rsc_near);
         if (%finder)
            rsc_found(%i, %finder);
         else if (%now >= $rsc_end[%i])
            rsc_lost(%i, "was not found in time.");
      }
      else if ($rsc_state[%i] == "found")
      {
         if (%now >= $rsc_end[%i])
            rsc_saved(%i);
         else if (%now >= $rsc_waveAt[%i])
         {
            $rsc_waveAt[%i] = %now + $rsc_waveEach;
            rsc_wave($rsc_body[%i], rsc_size($rsc_n));
         }
      }
   }
   if ($rsc_n > 0)
      rsc_tellAll(%now);
}

function rsc_call()
{
   $rsc_call++;
   $rsc_callNo++;
   %n = floor((rsc_fighters() + $rsc_per - 1) / $rsc_per);
   if (%n > 3)
      %n = 3;
   if (%n > $rsc_places)
      %n = $rsc_places;
   if (%n < 1)
      %n = 1;
   for (%i = 1; %i <= %n; %i++)
   {
      $rsc_n = %i;                                   // rsc_draw() looks at the ones before
      rsc_makeMan(%i, rsc_draw(%i));
   }
   $rsc_hintAt = getSimTime() + $rsc_hint;
   %text = "<F4>Distress call " @ $rsc_call;
   if ($rsc_calls > 0)
      %text = %text @ " of " @ $rsc_calls;
   %down = ": one Herc is down.";
   if (%n > 1)
      %down = ": " @ %n @ " Hercs are down.";
   say(0, 2, %text @ %down @ " Find it: scan it or come within " @ $rsc_near @ " m.");
}

// A place that is free: at first also none of the last call, and none near another Herc or a player.
function rsc_draw(%i)
{
   for (%try = 0; %try < 40; %try++)
   {
      %k = randomInt(1, $rsc_places);
      %good = ($rsc_used[%k] != $rsc_callNo);
      if (%good && %try < 20 && $rsc_used[%k] == $rsc_callNo - 1)
         %good = false;
      if (%good && %try < 30)
      {
         if (rsc_nearestTo($rsc_place[%k], $rsc_off))
            %good = false;
         for (%j = 1; %j < %i; %j++)
         {
            if (getDistance($rsc_place[%k], $rsc_placeOf[%j]) < $rsc_guard)
               %good = false;
         }
      }
      if (%good)
         return %k;
   }
   for (%k = 1; %k <= $rsc_places; %k++)
   {
      if ($rsc_used[%k] != $rsc_callNo)
         return %k;
   }
   return 1;
}

function rsc_makeMan(%i, %k)
{
   $rsc_used[%k] = $rsc_callNo;
   $rsc_placeOf[%i] = $rsc_place[%k];
   %x = getPosition($rsc_place[%k], x);
   %y = getPosition($rsc_place[%k], y);
   %z = getTerrainHeight(%x, %y);
   if (getPosition($rsc_place[%k], z) > %z + 15)
      %z = getPosition($rsc_place[%k], z);           // the drop point stands on a building
   %v = rsc_make("rsc_man", $rsc_man[%i], $rsc_team, 94, %x, %y, %z + 5);
   %v.rsc_slot = %i;
   $rsc_body[%i] = %v;
   $rsc_bodyRun[%i] = %v.rsc_run;
   $rsc_state[%i] = "hidden";
   $rsc_end[%i] = getSimTime() + $rsc_search;
   schedule("rsc_shut(" @ %v @ ", " @ %v.rsc_run @ ", " @ $rsc_serial @ ");", 1);
}

// Damaged and without power, as Com. Sentinal's technician was damaged (healObject($Technician, -13000)).
function rsc_shut(%v, %run, %serial)
{
   if (rsc_isOld(%serial) || !rsc_alive(%v, %run))
      return;
   order(%v, ShutDown, true);
   damageObject(%v, $rsc_hurt);
}

// Found by a scan or by coming near; the second time nothing happens.
function rsc_found(%i, %player)
{
   if (%i < 1 || %i > $rsc_n || $rsc_state[%i] != "hidden")
      return;
   $rsc_state[%i] = "found";
   $rsc_end[%i] = getSimTime() + $rsc_help;
   $rsc_waveAt[%i] = getSimTime() + 10;
   rsc_give(%player, 2);
   setHudTimer($rsc_help, -1, "Survivor " @ %i @ ", help in:", %i);
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %who = playerManager::getPlayerNum(%p);
      %text = "<F4>" @ getName(%player) @ " has found survivor " @ %i;
      %car = rsc_car(%who);
      if (%car && %who != %player)
         %text = %text @ ", " @ rsc_where(%car, $rsc_body[%i]);
      say(%who, 2, %text @ ". Attackers are coming. Hold until help is there.", "mission_obj_new.wav");
   }
}

function rsc_saved(%i)
{
   $rsc_state[%i] = "done";
   $rsc_saved++;
   setHudTimer(0, 0, "", %i);
   %man = $rsc_body[%i];
   rsc_reward(%man, 5);
   say(0, 2, "<F4>Help has reached survivor " @ %i @ ". He will be home soon.");

   // Rock's form: the vehicle waits up at the pod's start, and all six numbers are given
   %x = getPosition(%man, x) + 60;
   %y = getPosition(%man, y);
   %z = getTerrainHeight(%x, %y);
   %run = 0;
   %v = 0;
   if (%z > $rsc_offMap)
   {
      %v = rsc_make("rsc_relief", $rsc_relief, $rsc_team, $rsc_pilot, %x, %y, %z + 3000);
      dropPod(%x, %y, %z + 3000, %x, %y, %z + 10, %v);
      %run = %v.rsc_run;
   }
   // the pod falls 400 m a second
   schedule("rsc_homeward(" @ %man @ ", " @ %man.rsc_run @ ", " @ $rsc_serial @ ");", 10);
   schedule("rsc_homeward(" @ %v @ ", " @ %run @ ", " @ $rsc_serial @ ");", 10);
   rsc_settled();
}

// Started again and on the way home. A minute later the two are taken off the map.
function rsc_homeward(%v, %run, %serial)
{
   if (rsc_isOld(%serial))
      return;
   schedule("rsc_wipe(" @ %v @ ", " @ %run @ ", " @ %serial @ ");", 60);       // a wreck too
   if (!rsc_alive(%v, %run))
      return;
   order(%v, ShutDown, false);                       // only this wakes a Herc that is shut down (stock HA3.cs)
   order(%v, Guard, $rsc_home);
}

function rsc_lost(%i, %how)
{
   if ($rsc_state[%i] == "hidden")                   // still in its place: nobody is to find it any more
      schedule("rsc_wipe(" @ $rsc_body[%i] @ ", " @ $rsc_bodyRun[%i] @ ", " @ $rsc_serial @ ");", 1);
   $rsc_state[%i] = "done";
   $rsc_lost++;
   setHudTimer(0, 0, "", %i);
   say(0, 2, "<F4>Survivor " @ %i @ " " @ %how);
   rsc_settled();
}

// Is the call over?
function rsc_settled()
{
   for (%i = 1; %i <= $rsc_n; %i++)
   {
      if ($rsc_state[%i] != "done")
         return;
   }
   $rsc_n = 0;
   $rsc_callAt = getSimTime() + $rsc_pause;
   if ($rsc_calls > 0 && $rsc_call >= $rsc_calls)
      rsc_finish("Brought home: " @ $rsc_saved @ " of " @ ($rsc_saved + $rsc_lost) @ " survivors.");
}

function rsc_callOff()
{
   for (%i = 1; %i <= $rsc_n; %i++)
   {
      if ($rsc_state[%i] != "done")
         schedule("rsc_wipe(" @ $rsc_body[%i] @ ", " @ $rsc_bodyRun[%i] @ ", " @ $rsc_serial @ ");", 1);
      setHudTimer(0, 0, "", %i);
   }
   $rsc_n = 0;
   $rsc_call = 0;
   $rsc_saved = 0;
   $rsc_lost = 0;
   $rsc_callAt = getSimTime() + 5;
   rsc_noRaiders();
}

// Takes the attackers off the map.
function rsc_noRaiders()
{
   for (%k = 1; %k <= $rsc_most; %k++)
   {
      if (rsc_alive($rsc_raid[%k], $rsc_raidRun[%k]))
         deleteObject($rsc_raid[%k]);
      $rsc_raid[%k] = 0;
   }
}

// The directions: to a player who is new or in a new vehicle at once, to all every $rsc_hint seconds.
function rsc_tellAll(%now)
{
   %all = (%now >= $rsc_hintAt);
   if (%all)
      $rsc_hintAt = %now + $rsc_hint;
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %player = playerManager::getPlayerNum(%p);
      %car = rsc_car(%player);
      if (%car)
      {
         if (rsc_isNew(%player, %car))
         {
            for (%i = 1; %i <= $rsc_n; %i++)
            {
               %header = "Survivor " @ %i @ ", help in:";
               if ($rsc_state[%i] == "hidden")
                  %header = "Survivor " @ %i @ ", signal:";
               if ($rsc_state[%i] != "done")
                  setHudTimer(floor($rsc_end[%i] - %now), -1, %header, %i, %player);
            }
            rsc_tell(%player, %car, %p);
         }
         else if (%all)
            rsc_tell(%player, %car, %p);
      }
   }
}

// Each player is sent to one of the Hercs, in turn: so a group splits up by itself. Who defends one is left alone.
function rsc_tell(%player, %car, %turn)
{
   %open = 0;
   for (%i = 1; %i <= $rsc_n; %i++)
   {
      if ($rsc_state[%i] == "found")
      {
         if (getDistance(%car, $rsc_body[%i]) < $rsc_guard)
            return;
      }
      if ($rsc_state[%i] != "done")
         %open++;
   }
   if (%open == 0)
      return;
   %skip = %turn % %open;
   %i = 1;
   while (%i < $rsc_n && ($rsc_state[%i] == "done" || %skip > 0))
   {
      if ($rsc_state[%i] != "done")
         %skip--;
      %i++;
   }
   %text = "Your signal: survivor ";
   if ($rsc_state[%i] == "found")
      %text = "Needs defenders: survivor ";
   say(%player, 2, "<F4>" @ %text @ %i @ ", " @ rsc_where(%car, $rsc_body[%i]) @ ".");
}

// ------------------------------------------------------------------------------------------------------------
// Parts that dataPostLib.cs uses too
// ------------------------------------------------------------------------------------------------------------

function rsc_begin(%home)
{
   if ($server::TeamPlay != true)
   {
      echo("rescueLib: no team play: there is no game. Set $server::TeamPlay = true; in the server file");
      return false;
   }
   if ($rsc_team == $rsc_enemy)
   {
      echo("rescueLib: $rsc_team and $rsc_enemy are the same team: there is no game");
      return false;
   }
   %h = getObjectId(%home);
   if (%h == "" || !isObject(%h))
   {
      echo("rescueLib: no such home: ", %home);
      return false;
   }
   if ($rsc_open)
   {
      echo("rescueLib: a game is on already; the second one is left out");
      return false;
   }
   $rsc_home = %h;
   $rsc_map = $server::MissionFileName;
   $rsc_open = 1;
   $rsc_call = 0;
   $rsc_saved = 0;
   $rsc_lost = 0;
   for (%k = 1; %k <= $rsc_most; %k++)
      $rsc_raid[%k] = 0;
   return true;
}

// Is it still that object, and not destroyed? The number of a deleted one is given to the next object made.
function rsc_alive(%v, %run)
{
   if (!%v || !isObject(%v))
      return false;
   if (%v.rsc_run != %run || isGroupDestroyed(%v))
      return false;
   return true;
}

// The living vehicle of a player of our team, or 0.
function rsc_car(%player)
{
   %v = playerManager::playerNumToVehicleId(%player);
   if (!%v || !isObject(%v))
      return 0;                                      // in the wait room
   if (isGroupDestroyed(%v) || getTeam(%v) != $rsc_team)
      return 0;
   return %v;
}

// How many players of our team are on the field with a living vehicle. The wait room does not count.
function rsc_fighters()
{
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      if (rsc_car(playerManager::getPlayerNum(%p)))
         %n++;
   }
   return %n;
}

// The player whose vehicle is nearest to %o, if it is nearer than %far; else 0.
function rsc_nearestTo(%o, %far)
{
   %best = 0;
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %player = playerManager::getPlayerNum(%p);
      %car = rsc_car(%player);
      if (%car)
      {
         %d = getDistance(%car, %o);
         if (%d < %far)
         {
            %far = %d;
            %best = %player;
         }
      }
   }
   return %best;
}

// The first time in this call, or in another vehicle than before.
function rsc_isNew(%player, %car)
{
   if (%player.rsc_told == $rsc_callNo && %car.rsc_toldTo == %player)
      return false;
   %player.rsc_told = $rsc_callNo;
   %car.rsc_toldTo = %player;                        // on the vehicle: its number may be given out again
   return true;
}

function rsc_give(%player, %points)
{
   if (%player.rsc_stamp != $rsc_serial)
   {
      %player.rsc_stamp = $rsc_serial;
      %player.rsc_sum = 0;
   }
   %player.rsc_sum = %player.rsc_sum + %points;
}

// Points for everybody who stands near %o and is not shut down.
function rsc_reward(%o, %points)
{
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %player = playerManager::getPlayerNum(%p);
      %car = rsc_car(%player);
      if (%car)
      {
         if (getDistance(%car, %o) < $rsc_guard && !isShutDown(%car))
            rsc_give(%player, %points);
      }
   }
}

// "900 m north-east of you": from the vehicle %car to %o.
function rsc_where(%car, %o)
{
   %dx = getPosition(%o, x) - getPosition(%car, x);
   %dy = getPosition(%o, y) - getPosition(%car, y);
   %ns = "north";
   %ew = "east";
   if (%dy < 0)
   {
      %ns = "south";
      %dy = -%dy;
   }
   if (%dx < 0)
   {
      %ew = "west";
      %dx = -%dx;
   }
   %way = %ns @ "-" @ %ew;
   if (%dx > %dy * 2.4)                              // 2.4: half way between two of the eight directions
      %way = %ew;
   if (%dy > %dx * 2.4)
      %way = %ns;
   %m = floor(getDistance(%car, %o) / 50 + 0.5) * 50;
   if (%m < 50)
      %m = 50;
   return %m @ " m " @ %way @ " of you";
}

function rsc_make(%name, %type, %team, %pilot, %x, %y, %z)
{
   $rsc_run++;
   %v = newObject(%name, Herc, %type);
   setTeam(%v, %team);
   setPilotId(%v, %pilot);
   addToSet("MissionGroup", %v);                     // the next mission load deletes it
   setPosition(%v, %x, %y, %z, randomInt(0, 359));
   %v.rsc_run = $rsc_run;
   return %v;
}

function rsc_wipe(%v, %run, %serial)
{
   if (rsc_isOld(%serial) || !isObject(%v))
      return;
   if (%run && %v.rsc_run == %run)
      deleteObject(%v);
}

// Attackers in a wave: one, and one more for every two players on the field, shared out among the %parts places.
function rsc_size(%parts)
{
   return 1 + $rsc_more + floor(rsc_fighters() / (2 * %parts));
}

// %count attackers appear $rsc_from metres from %target and are ordered onto it.
function rsc_wave(%target, %count)
{
   // those that lost sight of what they came for are sent again; if it is gone, they are sent here
   for (%k = 1; %k <= $rsc_most; %k++)
   {
      %v = $rsc_raid[%k];
      if (rsc_alive(%v, $rsc_raidRun[%k]))
      {
         if (!getTargetId(%v) && (%v.rsc_for == %target || !rsc_stands(%v.rsc_for)))
         {
            %v.rsc_for = %target;
            order(%v, Attack, %target);
         }
      }
   }
   if (!rsc_side(%target))
   {
      echo("rescueLib: no ground for a wave round ", getPosition(%target));
      return;
   }
   for (%n = 0; %n < %count; %n++)
   {
      %k = rsc_freeSlot();
      if (!%k)
         return;                                     // enough of them on the map
      %x = $rsc_x + %n * 40;
      %z = getTerrainHeight(%x, $rsc_y);
      if (%z > $rsc_offMap)
      {
         %v = rsc_make("rsc_raider", $rsc_raider[randomInt(1, 3)], $rsc_enemy, $rsc_pilot, %x, $rsc_y, %z + 5);
         %v.rsc_for = %target;
         $rsc_raid[%k] = %v;
         $rsc_raidRun[%k] = %v.rsc_run;
         $rsc_raidAt[%k] = getSimTime();
         // an order in the moment a vehicle is made is often lost
         schedule("rsc_attack(" @ %v @ ", " @ %v.rsc_run @ ", " @ %target @ ", " @ $rsc_serial @ ");", 1);
      }
   }
}

// Is it still there and not destroyed?
function rsc_stands(%o)
{
   if (!isObject(%o))
      return false;
   return !isGroupDestroyed(%o);
}

function rsc_attack(%v, %run, %target, %serial)
{
   if (rsc_isOld(%serial) || !rsc_alive(%v, %run) || !isObject(%target))
      return;
   if (!isGroupDestroyed(%target))
      order(%v, Attack, %target);
}

// Where a wave appears: one of eight sides, into $rsc_x and $rsc_y. First one that is not steep and not in a player's
// back, else any with ground.
function rsc_side(%target)
{
   %side = randomInt(0, 7);
   for (%try = 0; %try < 16; %try++)
   {
      %side = (%side + 1) % 8;
      $rsc_x = getPosition(%target, x) + $rsc_dx[%side] * $rsc_from;
      $rsc_y = getPosition(%target, y) + $rsc_dy[%side] * $rsc_from;
      if (getTerrainHeight($rsc_x, $rsc_y) > $rsc_offMap)
      {
         if (%try > 7)
            return true;
         if (rsc_isFlat($rsc_x, $rsc_y) && !rsc_isSeen($rsc_x, $rsc_y))
            return true;
      }
   }
   return false;
}

// Less than 7 m up or down in 15.
function rsc_isFlat(%x, %y)
{
   %z = getTerrainHeight(%x, %y);
   for (%side = 0; %side < 8; %side += 2)
   {
      %up = getTerrainHeight(%x + $rsc_dx[%side] * 15, %y + $rsc_dy[%side] * 15) - %z;
      if (%up > 7 || %up < -7)
         return false;
   }
   return true;
}

// Is a player's vehicle nearer than $rsc_off? A square, not a circle.
function rsc_isSeen(%x, %y)
{
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %car = rsc_car(playerManager::getPlayerNum(%p));
      if (%car)
      {
         %dx = getPosition(%car, x) - %x;
         %dy = getPosition(%car, y) - %y;
         if (%dx < $rsc_off && %dx > -$rsc_off && %dy < $rsc_off && %dy > -$rsc_off)
            return true;
      }
   }
   return false;
}

// A slot whose attacker is dead, or one that has gone astray: a minute and a half old, with no player within 800 m and
// far from every Herc that is being defended. That one is taken off the map.
function rsc_freeSlot()
{
   for (%k = 1; %k <= $rsc_most; %k++)
   {
      if (!rsc_alive($rsc_raid[%k], $rsc_raidRun[%k]))
         return %k;
   }
   for (%k = 1; %k <= $rsc_most; %k++)
   {
      %v = $rsc_raid[%k];
      if (getSimTime() - $rsc_raidAt[%k] > 90 && !rsc_nearestTo(%v, 800))
      {
         %stray = true;
         for (%i = 1; %i <= $rsc_n; %i++)
         {
            if ($rsc_state[%i] == "found")
            {
               if (getDistance(%v, $rsc_body[%i]) < 600)
                  %stray = false;
            }
         }
         if (%stray)
         {
            deleteObject(%v);
            return %k;
         }
      }
   }
   return 0;
}

// The last words, then the next map.
function rsc_finish(%text)
{
   $rsc_open = 0;
   say(0, 2, "<F4>The mission is over. " @ %text, "mission_comp.wav");
   schedule("rsc_over(" @ $rsc_serial @ ");", 15);
}

function rsc_over(%serial)
{
   if (!rsc_isOld(%serial))
      missionEndConditionMet();
}
