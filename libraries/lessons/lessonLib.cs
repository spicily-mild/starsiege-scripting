// FILENAME: lessonLib.cs
//
// A lesson on a map: a list of steps that a player does one after the other, alone, with computer vehicles as the
// enemy. Each step tells him what to do, sees by itself that he has done it, and goes on to the next.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("lessonLib.cs");  after the exec of the stock libraries.
//   2. In onMissionStart() write the steps in their order, then  lsn_start();
//         lsn_step(kind, what, how much, text, function);
//      kind       what                              how much      the step is done when
//      "say"      ""                                seconds       the time is over: something to read, or a pause
//      "go"       path of a marker or building      metres        a player is that near to it
//      "pad"      path of a pad's marker or trigger seconds       a player has stood on it that long, shut down
//      "scan"     "" = a vehicle of lsn_enemy(),    ""            a player has scanned it (it needs step 4 below), or it
//                 or the path of an object                        is destroyed
//      "destroy"  "" = all vehicles of lsn_enemy(), ""            all of it is destroyed
//                 or a path: a vehicle, a group
//      "wait"     a word of your own, "taken"       "" or a path  your map has said  lsn_did("taken");  The path is only
//                                                                 for the distance that is shown
//      text       what the player reads: 200 characters at most. Every "go", "pad" and so on adds the way:
//                 "(320 m, north-east)"
//      function   "" or the name of a function of yours, without (), that runs when the step begins. In it make the
//                 enemies:  lsn_enemy(vehicle number, x, y, mood);
//                 mood  "" = it guards the place; "still" = it stands there and does not shoot; a path = it goes there
//                 It can run twice (all left, or lsn_undo()): begin it with  lsn_clear();  if old enemies are to go.
//   3. In onMissionEnd() call  lsn_stop();
//   4. Only for "scan": copy missionStdLib.cs's vehicle::onScan() into your map (for a building structure::onScan())
//      and write as its last line  lsn_onScan(%this, %object);
//   5. Two calls for "wait":  lsn_did("taken");  it has happened.  lsn_undo("taken");  it is lost again: when the step
//      right after it is a "wait" too and still open, the lesson goes one step back.
//
//   Whole maps that use it: CTF_Lesson_Flag.cs, TDM_Lesson_Bases.cs.
//
// GOOD TO KNOW
//   * There is one lesson on the server, for all who play. What one of them does counts for all. Who joins late or
//     drops in again reads the step that is on. When all have left it begins again with step 1.
//   * Nobody can block it: after $lsn_skip seconds a step is left out. While nobody is in a vehicle, time stands still,
//     also when somebody stays in the wait room: give the server a time limit.
//   * If the place of a "go" or "pad" step is deleted, the step is left out.
//   * No path is needed for the enemies: at most 8 alive or lying there at once, Hercs only. The wrecks are removed.
//   * One look a second, as Dynamix's own training does (training_fns.cs, playerDistanceCheck()): a distance, a shut-down
//     vehicle and a waiting time have no event to hook. The same look finds out who is new and what is destroyed, so
//     no vehicle:: function of your map has to be changed.
//   * What does not go as planned is told on the console: look for "lessonLib:".
//
// WHOSE WORK THIS IS
//   Dynamix: the way to teach (training1.cs to training4.cs, training_fns.cs): a hint, a check every second, the hint
//     once more. "Shut down on a pad for some seconds": CnHStdLib.cs, Capture and Hold by Buckaroo Banzai and Kore,
//     later Orogogus. The idea of lessons for the games people really play: the training missions of Tribes.
//   Proposals, in no script we know: the list of steps, one lesson for several players, going back a step, leaving a
//     step out.
//
// WHAT IS NOT KNOWN
//   * How long a beginner needs for a step, and whether 60 seconds between two hints is right.
//   * Whether getDistance() to a trigger reads the pad's place (SS_Sorcery.cs does it; no run). The markers of a pad
//     are the safer choice.
//   * Whether a "still" vehicle stays quiet when it is shot at. Its pilot takes no target farther off than 1 m, and it
//     has the order to hold its fire. In a run HoldFire did not hold for good after an Attack order.

$lsn_serial++;                  // a new number at every load: what an older mission still had running stops itself
$lsn_steps = 0;                 // steps made by lsn_step(), numbered from 1
$lsn_now = 0;                   // the step that is on; 0: not begun; $lsn_steps + 1: the lesson is over

// ---- settings: change them AFTER the exec ----
$lsn_remind = 60;               // chosen here: seconds until a step's text is said once more; 0: never
$lsn_skip = 300;                // chosen here: seconds until a step nobody does is left out; 0: never
$lsn_end = 20;                  // chosen here: seconds from the end of the lesson to the next map; 0: the map goes on
$lsn_pilot = 17;                // who drives the enemies: Dynamix's pilotWeakCautious; 18 average, 20 good
$lsn_team = *IDSTR_TEAM_PURPLE; // the enemies' side
$lsn_near = 15;                 // metres from the middle of a pad that count as on it (the stock pads: 15 to 20)
$lsn_doneText = "Lesson finished. Well done.";

// ---- numbers of the library itself ----
$lsn_rest = 2;                  // chosen here: seconds between a step that is done and the next text
$lsn_most = 8;                  // enemies at once
$lsn_wreck = 20;                // chosen here: seconds a wreck lies there

Pilot lsn_Sleepy
{
   id = 97;                     // chosen here: far from the 28 and up that maps use for their own
   name = "Target";
   skill = 0.1;
   accuracy = 0.0;
   aggressiveness = 0.1;
   activateDist = 1.0;          // it takes no target of its own
   deactivateBuff = 1.0;
   targetFreq = 10.0;
   trackFreq = 5.0;
   fireFreq = 10.0;
   LOSFreq = 5.0;
   orderFreq = 1.0;
};

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function lsn_step(%kind, %what, %how, %text, %do)
{
   if (%kind != "say" && %kind != "go" && %kind != "pad" && %kind != "scan" && %kind != "destroy" && %kind != "wait")
   {
      echo("lessonLib: no such kind of step: ", %kind);
      return;
   }
   %path = %what;
   if (%kind == "wait" || %kind == "say")
      %path = "";
   if (%path == "" && (%kind == "go" || %kind == "pad"))
   {
      echo("lessonLib: a step \"", %kind, "\" needs a place: ", %text);
      return;
   }
   if (%path != "" && !isObject(%path))
   {
      echo("lessonLib: no such object, the step is left out: ", %path);
      return;
   }
   if (%kind == "wait")
      %path = %how;                                  // the place that is shown
   if (%path != "" && !isObject(%path))
      %path = "";
   $lsn_steps++;
   %i = $lsn_steps;
   $lsn_kind[%i] = %kind;
   $lsn_what[%i] = %what;
   $lsn_how[%i] = %how;
   $lsn_text[%i] = %text;
   $lsn_do[%i] = %do;
   $lsn_path[%i] = %path;
}

function lsn_start()
{
   for (%i = 1; %i <= $lsn_most; %i++)
      $lsn_e[%i] = 0;                                // the last mission's went with its MissionGroup
   $lsn_map = $server::MissionFileName;              // stock loadMission() sets it at every load
   lsn_reset();
   schedule("lsn_tick(" @ $lsn_serial @ ");", 1);
}

// From the map's onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next
// mission; this makes the lesson's stop.
function lsn_stop()
{
   $lsn_serial++;
   $lsn_steps = 0;
   $lsn_now = 0;
}

// Is a scheduled text left over from an earlier mission? A host can also change the map with loadMission() in the console.
// Then onMissionEnd() is not called, and a map without this library raises no $lsn_serial: the map's name tells it.
function lsn_isOld(%serial)
{
   if (%serial != $lsn_serial)
      return true;
   if ($server::MissionFileName == $lsn_map)
      return false;
   lsn_stop();
   return true;
}

// "It has happened". Said too early it is remembered: that step is then left out.
function lsn_did(%word)
{
   $lsn_has[%word] = 1;
}

// "It is lost again".
function lsn_undo(%word)
{
   $lsn_has[%word] = 0;
   %before = $lsn_now - 1;
   if (%before < 1 || $lsn_now > $lsn_steps)
      return;
   if ($lsn_kind[$lsn_now] != "wait" || $lsn_kind[%before] != "wait")
      return;
   if ($lsn_what[%before] != %word)
      return;
   lsn_goto(%before);
}

// The last line of the map's vehicle::onScan() or structure::onScan().
function lsn_onScan(%scanned, %scanner)
{
   if (!$lsn_open || $lsn_kind[$lsn_now] != "scan" || playerManager::vehicleIdToPlayerNum(%scanner) == 0)
      return;
   if ($lsn_what[$lsn_now] == "")
   {
      if (%scanned.lsn_enemy == $lsn_serial)
         $lsn_ok = 1;
   }
   else if (getObjectId($lsn_what[$lsn_now]) == %scanned)
      $lsn_ok = 1;
}

// A Herc of the computer's. Returns its vehicle ID, 0 when there is none.
function lsn_enemy(%type, %x, %y, %mood)
{
   %slot = 0;
   for (%i = 1; %i <= $lsn_most; %i++)
   {
      if (!lsn_ours($lsn_e[%i]))
         %slot = %i;
   }
   if (%slot == 0)
   {
      echo("lessonLib: no more than ", $lsn_most, " enemies at once");
      return 0;
   }
   if (!lsn_isHerc(%type))
   {
      echo("lessonLib: this library knows no Herc with the number ", %type, ": a Seeker comes in its place");
      %type = 20;
   }
   %v = newObject("lsn_enemy", Herc, %type);
   if (!%v)
      return 0;
   setTeam(%v, $lsn_team);
   if (%mood == "still")
      setPilotId(%v, 97);
   else
   {
      if ($lsn_pilot >= 1 && $lsn_pilot <= 15)       // one of these ends a 1.000 server
      {
         echo("lessonLib: $lsn_pilot must not be 1 to 15: 17 is taken");
         $lsn_pilot = 17;
      }
      setPilotId(%v, $lsn_pilot);
   }
   addToSet("MissionGroup", %v);                     // the next mission load deletes it
   setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
   %v.lsn_enemy = $lsn_serial;
   %v.lsn_x = %x;
   %v.lsn_y = %y;
   %v.lsn_mood = %mood;
   %v.lsn_dead = 0;
   $lsn_e[%slot] = %v;
   schedule("lsn_order(" @ %v @ ", " @ $lsn_serial @ ");", 1);      // in the moment it is made an order is often lost
   return %v;
}

// Takes the enemies away, wrecks too.
function lsn_clear()
{
   for (%i = 1; %i <= $lsn_most; %i++)
   {
      if (lsn_ours($lsn_e[%i]))
         deleteObject($lsn_e[%i]);
      $lsn_e[%i] = 0;
   }
}

// ------------------------------------------------------------------------------------------------------------
// The steps
// ------------------------------------------------------------------------------------------------------------

function lsn_tick(%serial)
{
   if (lsn_isOld(%serial))
      return;                                        // the mission has ended
   %wait = 1;
   if (playerManager::getPlayerCount() == 0)
   {
      if ($lsn_now != 0)
         lsn_reset();                                // the next one who comes begins at the beginning
      %wait = 5;
   }
   else
   {
      lsn_look();
      if ($lsn_ins > 0)
         lsn_second();
   }
   schedule("lsn_tick(" @ %serial @ ");", %wait);
}

function lsn_reset()
{
   lsn_clear();
   for (%i = 1; %i <= $lsn_steps; %i++)
   {
      if ($lsn_kind[%i] == "wait")
      {
         %word = $lsn_what[%i];
         $lsn_has[%word] = 0;
      }
   }
   $lsn_now = 0;
   $lsn_open = 0;
}

// Who is in a vehicle that is not destroyed: $lsn_in[1] to $lsn_in[$lsn_ins], vehicle IDs.
function lsn_look()
{
   $lsn_ins = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %v = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i));
      if (lsn_alive(%v))
      {
         $lsn_ins++;
         $lsn_in[$lsn_ins] = %v;
      }
   }
}

// One second of the lesson, with somebody there.
function lsn_second()
{
   if ($lsn_steps == 0)
      return;
   lsn_wrecks();
   if ($lsn_now == 0)
      lsn_goto(1);
   if (!$lsn_open)
   {
      $lsn_for++;
      if ($lsn_for < $lsn_rest)
         return;
      lsn_begin();
      return;
   }
   $lsn_for++;
   if ($lsn_now > $lsn_steps)
   {
      lsn_tellAll();
      if ($lsn_end > 0 && $lsn_for >= $lsn_end && $lsn_for < $lsn_end + 1)     // once
         missionEndConditionMet();
      return;
   }
   // getDistance() to an object that is gone reads 0: everybody would seem to be there
   %kind = $lsn_kind[$lsn_now];
   if ((%kind == "go" || %kind == "pad") && !isObject($lsn_what[$lsn_now]))
   {
      echo("lessonLib: the place of step ", $lsn_now, " is gone, the step is left out: ", $lsn_what[$lsn_now]);
      lsn_leaveOut();
      return;
   }
   if (lsn_isDone())
   {
      lsn_goto($lsn_now + 1);
      return;
   }
   lsn_tellAll();
   if ($lsn_skip > 0 && $lsn_for >= $lsn_skip && $lsn_kind[$lsn_now] != "say")
      lsn_leaveOut();
}

function lsn_goto(%step)
{
   $lsn_now = %step;
   $lsn_open = 0;
   $lsn_for = 0;
   $lsn_ok = 0;
}

function lsn_begin()
{
   $lsn_for = 0;
   $lsn_open = 1;
   $lsn_turn++;                                      // whose vehicle has this number has read the step
   if ($lsn_now > $lsn_steps)
   {
      lsn_tellAll();
      return;
   }
   // a "wait" that has already happened needs no text
   %word = $lsn_what[$lsn_now];
   if ($lsn_kind[$lsn_now] == "wait" && $lsn_has[%word] == 1)
   {
      lsn_goto($lsn_now + 1);
      return;
   }
   // all are destroyed already, in the "scan" step before: nobody is told to destroy them
   if ($lsn_kind[$lsn_now] == "destroy" && $lsn_do[$lsn_now] == "" && lsn_isDone())
   {
      lsn_goto($lsn_now + 1);
      return;
   }
   if ($lsn_do[$lsn_now] != "")
      eval($lsn_do[$lsn_now] @ "();");
   schedule("lsn_first(" @ $lsn_turn @ ", " @ $lsn_serial @ ");", 0.5);  // an enemy just made still reads 0 0 0
}

function lsn_first(%turn, %serial)
{
   if (lsn_isOld(%serial) || %turn != $lsn_turn || !$lsn_open)
      return;
   lsn_look();
   lsn_tellAll();
}

function lsn_isDone()
{
   %kind = $lsn_kind[$lsn_now];
   %what = $lsn_what[$lsn_now];
   if (%kind == "say")
      return ($lsn_for >= $lsn_how[$lsn_now]);
   if (%kind == "wait")
      return ($lsn_has[%what] == 1);
   if (%kind == "scan" && $lsn_ok)
      return true;
   if (%kind == "scan" || %kind == "destroy")
   {
      if (%what == "")
         return (lsn_enemyLeft() == 0);
      if (!isObject(%what))
         return true;
      return isGroupDestroyed(%what);
   }
   for (%i = 1; %i <= $lsn_ins; %i++)
   {
      %v = $lsn_in[%i];
      %far = getDistance(%v, %what);
      if (%kind == "go" && %far <= $lsn_how[$lsn_now])
         return true;
      if (%kind == "pad")
      {
         if (%far <= $lsn_near && isShutDown(%v))
            %v.lsn_off++;
         else
            %v.lsn_off = 0;
         if (%v.lsn_off >= $lsn_how[$lsn_now])
            return true;
      }
   }
   return false;
}

// Nobody has done it: the lesson goes on. A "wait" takes the ones right after it along: they build on it.
function lsn_leaveOut()
{
   for (%i = 1; %i <= $lsn_ins; %i++)
      say(playerManager::vehicleIdToPlayerNum($lsn_in[%i]), 0, "<F2>We leave this step out.");
   %step = $lsn_now + 1;
   if ($lsn_kind[$lsn_now] == "wait")
   {
      while (%step <= $lsn_steps && $lsn_kind[%step] == "wait")
         %step++;
   }
   if ($lsn_kind[$lsn_now] == "destroy" && $lsn_what[$lsn_now] == "")
      lsn_clear();
   lsn_goto(%step);
}

// ------------------------------------------------------------------------------------------------------------
// What the players read
// ------------------------------------------------------------------------------------------------------------

function lsn_tellAll()
{
   %again = false;
   if ($lsn_remind >= 1 && $lsn_for > 0 && $lsn_now <= $lsn_steps && $lsn_kind[$lsn_now] != "say")
   {
      if ($lsn_for % $lsn_remind == 0)
         %again = true;
   }
   for (%i = 1; %i <= $lsn_ins; %i++)
   {
      %v = $lsn_in[%i];
      if (%v.lsn_told != $lsn_turn || %again)
      {
         if (%v.lsn_told != $lsn_turn)
            %v.lsn_off = 0;
         %v.lsn_told = $lsn_turn;
         lsn_tell(%v);
      }
   }
}

function lsn_tell(%v)
{
   %player = playerManager::vehicleIdToPlayerNum(%v);
   if ($lsn_now > $lsn_steps)
   {
      say(%player, 0, "<F2>" @ $lsn_doneText);
      return;
   }
   %place = $lsn_path[$lsn_now];
   if (%place == "" && ($lsn_kind[$lsn_now] == "scan" || $lsn_kind[$lsn_now] == "destroy"))
      %place = lsn_nearest(%v);
   say(%player, 0, "<F2>" @ $lsn_now @ "/" @ $lsn_steps @ "  " @ $lsn_text[$lsn_now] @ lsn_way(%v, %place));
}

// " (320 m, north-east)". North is +y, east is +x.
function lsn_way(%v, %place)
{
   if (%place == "" || !isObject(%place))
      return "";
   %dx = getPosition(%place, x) - getPosition(%v, x);
   %dy = getPosition(%place, y) - getPosition(%v, y);
   if (getPosition(%place, x) == 0 && getPosition(%place, y) == 0 && getPosition(%place, z) == 0)
      return "";                                     // a group has no place
   if (%dx == 0 && %dy == 0)
      return "";                                     // he stands on it
   %ax = %dx;
   if (%ax < 0)
      %ax = 0 - %dx;
   %ay = %dy;
   if (%ay < 0)
      %ay = 0 - %dy;
   %wind = "";
   if (%ay * 2.4 > %ax)
   {
      %wind = "south";
      if (%dy > 0)
         %wind = "north";
   }
   if (%ax * 2.4 > %ay)
   {
      if (%wind != "")
         %wind = %wind @ "-";
      if (%dx > 0)
         %wind = %wind @ "east";
      else
         %wind = %wind @ "west";
   }
   return " (" @ floor(getDistance(%v, %place)) @ " m, " @ %wind @ ")";
}

// ------------------------------------------------------------------------------------------------------------
// The enemies
// ------------------------------------------------------------------------------------------------------------

function lsn_isHerc(%id)
{
   return ((%id >= 1 && %id <= 5) || (%id >= 10 && %id <= 14) || (%id >= 20 && %id <= 24) || %id == 29 || %id == 30 || %id == 33);
}

function lsn_alive(%v)
{
   if (!%v || !isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;
   return true;
}

// Is this still the vehicle we made? The number of a deleted one is given to the next object made.
function lsn_ours(%v)
{
   if (!%v || !isObject(%v))
      return false;
   return (%v.lsn_enemy == $lsn_serial);
}

function lsn_enemyLeft()
{
   %n = 0;
   for (%i = 1; %i <= $lsn_most; %i++)
   {
      if (lsn_ours($lsn_e[%i]) && lsn_alive($lsn_e[%i]))
         %n++;
   }
   return %n;
}

function lsn_nearest(%v)
{
   %best = "";
   for (%i = 1; %i <= $lsn_most; %i++)
   {
      %e = $lsn_e[%i];
      if (lsn_ours(%e) && lsn_alive(%e))
      {
         %far = getDistance(%v, %e);
         if (%best == "" || %far < %least)
         {
            %best = %e;
            %least = %far;
         }
      }
   }
   return %best;
}

function lsn_wrecks()
{
   for (%i = 1; %i <= $lsn_most; %i++)
   {
      %e = $lsn_e[%i];
      if (lsn_ours(%e) && !lsn_alive(%e))
      {
         %e.lsn_dead++;
         if (%e.lsn_dead > $lsn_wreck)
         {
            $lsn_e[%i] = 0;
            deleteObject(%e);
         }
      }
   }
}

function lsn_order(%v, %serial)
{
   if (lsn_isOld(%serial) || !lsn_ours(%v) || !lsn_alive(%v))
      return;
   if (%v.lsn_mood == "still")
      order(%v, HoldFire, true);
   if (%v.lsn_mood != "" && %v.lsn_mood != "still" && isObject(%v.lsn_mood))
      order(%v, Guard, %v.lsn_mood);
   else
      order(%v, Guard, %v.lsn_x, %v.lsn_y, getTerrainHeight(%v.lsn_x, %v.lsn_y));
}
