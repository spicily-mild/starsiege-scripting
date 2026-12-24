// FILENAME: campaignExtrasLib.cs
//
// For single-player missions: a campaign that remembers what the player did, bonus goals (also hidden ones), scouting
// that must not be noticed, civilians who must not be shot at, radio talks written as a list, and a debriefing that
// names what happened. One player only: this is not for multiplayer maps.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; step 5: 2026-12-24
//
// WHAT CAN BE REMEMBERED. A lost mission offers only RETRY and ABORT CAMPAIGN, so nobody goes on from a loss. What
// changes the next mission is a goal that is NOT primary: the mission is won with it or without it.
//
// HOW TO USE IT (in a mission's .cs; the file lies in the campaign's own folder, beside the missions)
//   1. First line of the mission:  exec("campaignExtrasLib.cs");
//   2. Name the briefing block missionData and the objectives missionObjective1, missionObjective2 ... as HA1.cs does.
//      A hidden goal has  isPrimary = false;  and  status = *IDSTR_OBJ_IGNORE;  in its block.
//   3. Keep the player's number, as every stock mission does:
//         function player::onAdd(%this) { $playerNum = %this; }
//   4. In onSPClientInit():
//         cpx_start($playerNum);                       // first
//         cpx_goal("gate", 1, "must");                 // your name for it (letters, digits and _), the objective's
//                                                      // number, its kind:
//                      "must"    a primary objective. cpx_win() completes every one of them; cpx_fail() loses the mission
//                      "bonus"   a secondary one
//                      "hidden"  a secondary one the player does not know of until cpx_show()
//                      "keep"    a secondary one that is reached at the end, unless cpx_fail() came before
//   5. Hand the events on, one line in each of these functions of your mission:
//         function vehicle::onAttacked(%this, %who)    { cpx_attacked(%this, %who); }
//         function vehicle::onDestroyed(%this, %who)   { cpx_destroyed(%this, %who); }
//         function vehicle::onTargeted(%this, %who)    { cpx_targeted(%this, %who); }
//         function structure::onAttacked(%this, %who)  { cpx_attacked(%this, %who); }
//         function structure::onDestroyed(%this, %who) { cpx_buildingDestroyed(%this, %who); }
//         function turret::onAttacked(%this, %who)     { cpx_attacked(%this, %who); }
//      vehicle::onDestroyed() belongs in every mission. vehicle::onTargeted() is for cpx_unseen() only, the other four
//      are for cpx_unseen() and cpx_protect() only.
//      A vehicle or building whose script class has a function of its own for the event (HA1.cs's
//      convoy::vehicle::onDestroyed) does not reach the general one: write the line there too.
//   6. End the mission with  cpx_win("ha2");  (the next mission's file name; "" keeps the one of your briefing block)
//      or  cpx_lose("The gate is still shut.");
//
//   THE CALLS
//      cpx_done(name)  cpx_fail(name)  cpx_show(name)     a goal is reached, is lost, comes to light
//      cpx_state(name)                                    "open", "hidden", "done" or "failed"
//      cpx_remember(name, value)                          kept for the next missions and the saved game, IF this
//                                                         mission is won. Goals that are not "must" are kept by
//                                                         themselves under their names: 1 reached, 0 not
//      cpx_recall(name, value)                            what was kept; value: the answer when there is nothing
//      cpx_forget()                                       top of the FIRST mission: nothing is left of an older campaign
//      cpx_when("near", path, metres, "code();")          once, when the player comes that near to the object ("far":
//                                                         when he is farther away than that)
//      cpx_unseen(name, "code();")                        from now on nobody may notice the player or his squad: the
//                                                         goal is lost, and the code runs once, when an enemy pilot
//                                                         takes one of them as target or a shot of either side hits
//      cpx_protect(path, name)                            the object, or everything right in the group, is civilian.
//                                                         The player's own hits: two warnings, then the goal is
//                                                         lost; it is lost at once when he destroys one
//      cpx_line(talk, seconds, speaker, text, sound)      one line of a talk. seconds: the wait BEFORE it. speaker: the
//                                                         path of the vehicle that speaks, "" = the radio. sound: a
//                                                         .wav, or ""
//      cpx_talk(talk)                                     starts it. It breaks off when its speaker or the player is
//                                                         dead, when another talk starts, and at the mission's end
//      cpx_note(text)                                     one more line for the debriefing (six at most, short ones)
//
//   The first mission of the example campaign, cpx1.cs, uses nearly all of them.
//
// WHERE A VALUE IS READ. At the top of the mission's file, below the exec: the next mission's briefing can already be
// another one.
//      if (cpx_recall("unseen", 0) == 1) $my_brief = "They do not know of us."; else $my_brief = "They are waiting.";
//      MissionBriefInfo missionData { ... longDescRichText = $my_brief; ... };
//
// GOOD TO KNOW
//   * Values are written only when the mission is won. After RETRY everything is as it was before the first try.
//   * When the player's vehicle is destroyed, everything stops: nothing counts any more, and the game ends the mission.
//     The numbers up to then go into the text of the lost mission.
//   * Do not set the goals' objectives by hand as well: the library counts what it did itself.
//   * What you schedule() yourself can still wait when the next mission begins. Hand $cpx_serial over in it and begin the
//     function with  if (!cpx_live(%serial)) return;  as cpx2.cs does in cpx2_nav().
//   * In a text write no "<" (the debriefing reads it as a layout command) and no line break.
//   * Another library may write $mission:: names too: these here all begin with $mission::cpx_.
//
// WHOSE WORK THIS IS (more beside the lines)
//   The ideas: EarthSiege 1 and 2 (one mission changes the next, scouting without a fight, graded results), Silent
//     Thunder (secondary goals, civilians), King's Quest: Mask of Eternity (a scene that can be broken off).
//     Nothing of those games is in here but the idea.
//   Dynamix: $mission:: values (cb3.cs), an objective that starts as "Ignore" and comes later (CA2.cs), warnings before
//     a loss (HA1.cs, CA2.cs), the look at a distance (checkBoundary(), missionStdLib.cs), a talk that stops with its
//     speaker (HA1.cs, killChannel()).  dun_Starscaper: objectives by number in script text (ab2.cs).
//   Proposals, in no script we know: a later mission that reads what an earlier one kept, the talk list, the text of
//     the debriefing put together at the end.
//
// WHAT IS NOT KNOWN
//   * Whether the debriefing shows a text that was written at the mission's end. An objective's short line written
//     during the mission does show (seen on retail 1.000). So give the report an objective of its own too
//     ($cpx_reportGoal below): then the main numbers are there in any case.
//   * Whether an enemy pilot "takes a target" before the player can see him. If scouting is too hard, give the enemies
//     pilots with a shorter activateDist.
//   * How an objective looks in the list in the moment it goes from Ignore to Active.

$cpx_serial++;                  // a new number at every load: what an older mission still had waiting stops itself
$cpx_mission = $server::Mission;     // the mission this file is loaded for (stock loadMission() sets the name first), see
                                // cpx_live()
$cpx_over = false;              // the end has been called
$cpx_player = "";
$cpx_goals = 0;
$cpx_keeps = 0;
$cpx_whens = 0;
$cpx_looking = false;
$cpx_guarded = 0;
$cpx_strikes = 0;
$cpx_strikeRests = false;
$cpx_lines = 0;
$cpx_talkRun = 0;
$cpx_notes = 0;
$cpx_seenGoal = "";
$cpx_seenCode = "";
$cpx_killsPlayer = 0;
$cpx_killsSquad = 0;
$cpx_mates = 0;
$cpx_matesLost = 0;

// ---- settings: change them AFTER the exec ----
$cpx_reportGoal = 0;            // the number of a spare secondary objective (status Ignore in its block) that shows the
                                // report's numbers in the debriefing; 0: none
$cpx_goalSound = "GEN_OC01.wav";     // "objective completed", as HA1.cs plays it; "": none
$cpx_showText = "New objective. Look at your list.";
$cpx_warn[1] = "Check your fire! There are civilians in there.";
$cpx_warn[2] = "Last warning: one more hit on the civilians and this is over.";
$cpx_warnLost = "You fired on civilians.";      // the reason in the box, when the goal is a "must"
$cpx_warnRest = 6;              // chosen here: seconds in which more hits still count as the same one
$cpx_lookEvery = 2;             // chosen here: seconds between two looks for cpx_when() (stock checkBoundary(): 5)
$cpx_endWait = 3;               // seconds from cpx_win() or cpx_lose() to the end (HA2.cs's win(): 3)
$cpx_radio = 1234;              // the channel of the radio voice (HA2.cs)

// Is this still the mission a scheduled call was made in? The next one may be without this library, after ABORT CAMPAIGN
// for instance, and the game takes scheduled calls along into it.
function cpx_live(%serial)
{
   return (%serial == $cpx_serial && $server::Mission == $cpx_mission);
}

// ==== start =========================================================================================================
function cpx_start(%player)
{
   $cpx_player = %player;
   $cpx_mates = 0;
   for (%i = 1; %i <= 3; %i++)
   {
      $cpx_mate[%i] = "";
      if (isObject("PlayerSquad/squadmate" @ %i))
      {
         $cpx_mate[%i] = getObjectId("PlayerSquad/squadmate" @ %i);
         $cpx_mates++;
      }
   }
}

function cpx_dead()                    // is the player's vehicle destroyed?
{
   %v = playerManager::playerNumToVehicleId($cpx_player);
   if (!isObject(%v))
      return true;
   return isGroupDestroyed(%v);
}

function cpx_side(%v)                  // "player", "squad" or "" for a vehicle ID
{
   if (%v == "" || %v == 0)
      return "";
   if (%v == playerManager::playerNumToVehicleId($cpx_player))
      return "player";
   for (%i = 1; %i <= 3; %i++)
      if ($cpx_mate[%i] == %v)
         return "squad";
   return "";
}

// ==== memory ========================================================================================================
// $mission:: is the one kind of variable that the campaign and its saved game carry on (seen on retail 1.000 and in a
// 2021 build of the game).
function cpx_remember(%name, %value)
{
   for (%i = 1; %i <= $cpx_keeps; %i++)
      if ($cpx_keepName[%i] == %name)
         break;
   if (%i > $cpx_keeps)
      $cpx_keeps = %i;
   $cpx_keepName[%i] = %name;
   $cpx_keepValue[%i] = %value;
}

function cpx_recall(%name, %value)
{
   %kept = $mission::cpx_[%name];           // asked by its length: a kept 0 may compare equal to the empty text
   if (strlen(%kept) == 0)
      return %value;
   return %kept;
}

function cpx_forget()
{
   deleteVariables("$mission::cpx_*");
}

// ==== goals =========================================================================================================
function cpx_goal(%name, %number, %kind)
{
   $cpx_goals++;
   $cpx_goalName[$cpx_goals] = %name;
   $cpx_goalNumber[$cpx_goals] = %number;
   $cpx_goalKind[$cpx_goals] = %kind;
   $cpx_goalState[$cpx_goals] = "open";
   $cpx_goalStrikes[$cpx_goals] = 0;
   if (%kind == "hidden")
   {
      $cpx_goalState[$cpx_goals] = "hidden";
      cpx_objective(%number, "IDSTR_OBJ_IGNORE");
   }
   else if (%kind != "must" && %kind != "bonus" && %kind != "keep")
      echo("campaignExtrasLib: the goal " @ %name @ " has the unknown kind " @ %kind);
}

function cpx_find(%name)               // the goal's place in the list, 0 when there is none
{
   for (%i = 1; %i <= $cpx_goals; %i++)
      if ($cpx_goalName[%i] == %name)
         return %i;
   echo("campaignExtrasLib: there is no goal " @ %name);
   return 0;
}

// The form of dun_Starscaper's ab2.cs: the objective's name put together in script text.
function cpx_objective(%number, %tag)
{
   eval("missionObjective" @ %number @ ".status = *" @ %tag @ ";");
}

function cpx_state(%name)
{
   %i = cpx_find(%name);
   if (%i == 0)
      return "";
   return $cpx_goalState[%i];
}

function cpx_show(%name)
{
   %i = cpx_find(%name);
   if ($cpx_over || %i == 0)
      return;
   if ($cpx_goalState[%i] != "hidden")
      return;
   $cpx_goalState[%i] = "open";
   cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_ACTIVE");
   if ($cpx_showText != "")
      say(0, $cpx_radio, $cpx_showText);
}

function cpx_done(%name)
{
   %i = cpx_find(%name);
   if ($cpx_over || %i == 0)
      return;
   if ($cpx_goalState[%i] != "open" && $cpx_goalState[%i] != "hidden")
      return;
   $cpx_goalState[%i] = "done";
   cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_COMPLETED");
   if ($cpx_goalSound != "")
      playSound(0, $cpx_goalSound, IDPRF_2D);
}

function cpx_fail(%name, %reason)      // %reason: for a "must", the words in the box at the end; may be left out
{
   %i = cpx_find(%name);
   if ($cpx_over || %i == 0)
      return;
   if ($cpx_goalState[%i] != "open" && $cpx_goalState[%i] != "hidden")
      return;
   $cpx_goalState[%i] = "failed";
   cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_FAILED");
   if ($cpx_goalKind[%i] == "must")
      cpx_lose(%reason);
}

// ==== near and far ==================================================================================================
// Stock checkBoundary() (missionStdLib.cs) never stops and calls again and again. This look runs each code once, and
// stops at the mission's end and when nothing is left to look for.
function cpx_when(%way, %path, %metres, %code)
{
   %id = getObjectId(%path);
   if (!isObject(%id) || (%way != "near" && %way != "far"))
   {
      echo("campaignExtrasLib: cpx_when(" @ %way @ ", " @ %path @ "): no such object, or neither near nor far");
      return;
   }
   for (%i = 1; %i <= $cpx_whens; %i++)
      if ($cpx_whenWay[%i] == "")
         break;
   if (%i > $cpx_whens)
      $cpx_whens = %i;
   $cpx_whenWay[%i] = %way;
   $cpx_whenObject[%i] = %id;
   $cpx_whenMetres[%i] = %metres;
   $cpx_whenCode[%i] = %code;
   cpx_lookLater();
}

function cpx_lookLater()
{
   if ($cpx_looking)
      return;
   $cpx_looking = true;
   %wait = $cpx_lookEvery;
   if (%wait < 0.5)
      %wait = 0.5;                     // a look that calls itself again with 0 seconds would hang the game
   schedule("cpx_look(" @ $cpx_serial @ ");", %wait);
}

function cpx_look(%serial)
{
   if (!cpx_live(%serial))
      return;
   $cpx_looking = false;
   if ($cpx_over || cpx_dead())
      return;
   %v = playerManager::playerNumToVehicleId($cpx_player);
   %left = 0;
   for (%i = 1; %i <= $cpx_whens; %i++)
   {
      if ($cpx_whenWay[%i] == "" || !isObject($cpx_whenObject[%i]))
         continue;
      %metres = getDistance(%v, $cpx_whenObject[%i]);
      if (($cpx_whenWay[%i] == "near" && %metres <= $cpx_whenMetres[%i]) || ($cpx_whenWay[%i] == "far" && %metres >= $cpx_whenMetres[%i]))
      {
         $cpx_whenWay[%i] = "";
         eval($cpx_whenCode[%i]);      // it may end the mission or call cpx_when() itself
         if ($cpx_over)
            return;
      }
      else
         %left++;
   }
   if (%left > 0)
      cpx_lookLater();
}

// ==== events ========================================================================================================
function cpx_unseen(%goal, %code)
{
   $cpx_seenGoal = %goal;
   $cpx_seenCode = %code;
}

function cpx_seen()                    // your mission may call it too, for an alarm of its own
{
   if ($cpx_over || $cpx_seenGoal == "")
      return;
   %goal = $cpx_seenGoal;
   %code = $cpx_seenCode;
   $cpx_seenGoal = "";                 // first, so that the orders in the code cannot call this again
   cpx_fail(%goal, "You have been seen.");
   if (%code != "")
      eval(%code);
}

function cpx_targeted(%targeted, %targeter)
{
   if ($cpx_seenGoal == "" || cpx_side(%targeted) == "")
      return;
   if (getTeam(%targeted) != getTeam(%targeter))
      cpx_seen();
}

function cpx_attacked(%attacked, %attacker)
{
   if ($cpx_over)
      return;
   %by = cpx_side(%attacker);
   if ($cpx_seenGoal != "" && isObject(%attacker) && (%by != "" || cpx_side(%attacked) != ""))     // a damageArea() blast has -1
      if (getTeam(%attacked) != getTeam(%attacker))         // a bump inside the own team, and driving into a rock, do not count
         cpx_seen();
   if (%by != "player")
      return;
   %goal = cpx_guardedBy(%attacked);
   if (%goal != "")
      cpx_strike(%goal);
}

function cpx_destroyed(%destroyed, %destroyer)              // for vehicles
{
   killChannel(%destroyed);                                 // HA1.cs: the dead do not speak on
   if ($cpx_over)
      return;
   if (cpx_side(%destroyed) == "player")                    // the game ends the mission by itself: only the text is ours
   {
      $cpx_over = true;
      cpx_report();
      missionData.failDescRichText = missionData.failDescRichText @ "\n\n" @ $cpx_reportText;
      return;
   }
   if (cpx_side(%destroyed) == "squad")
   {
      $cpx_matesLost++;
      return;
   }
   if (cpx_guardedBy(%destroyed) != "")                     // civilians in a vehicle
   {
      cpx_buildingDestroyed(%destroyed, %destroyer);
      return;
   }
   if (%destroyed == %destroyer || getTeam(%destroyed) == getTeam(%destroyer))
      return;
   %by = cpx_side(%destroyer);
   if (%by == "player")
      $cpx_killsPlayer++;
   else if (%by == "squad")
      $cpx_killsSquad++;
}

// ==== civilians =====================================================================================================
function cpx_protect(%path, %goal)
{
   %id = getObjectId(%path);
   if (!isObject(%id))
   {
      echo("campaignExtrasLib: cpx_protect(): there is no " @ %path);
      return;
   }
   $cpx_guarded++;
   $cpx_guard[$cpx_guarded] = %id;
   $cpx_guardGoal[$cpx_guarded] = %goal;
}

function cpx_guardedBy(%id)            // the goal that protects this object, "" when none does
{
   for (%i = 1; %i <= $cpx_guarded; %i++)
      if (%id == $cpx_guard[%i] || getGroup(%id) == $cpx_guard[%i])
         return $cpx_guardGoal[%i];
   return "";
}

function cpx_buildingDestroyed(%destroyed, %destroyer)
{
   if ($cpx_over || cpx_side(%destroyer) != "player")
      return;
   %goal = cpx_guardedBy(%destroyed);
   if (%goal != "")
   {
      $cpx_strikes++;
      cpx_fail(%goal, $cpx_warnLost);
   }
}

function cpx_strike(%goal)
{
   %i = cpx_find(%goal);
   if ($cpx_strikeRests || %i == 0)
      return;
   if ($cpx_goalState[%i] != "open" && $cpx_goalState[%i] != "hidden")
      return;                                               // lost already: no more warnings
   $cpx_strikeRests = true;
   schedule("cpx_strikeAgain(" @ $cpx_serial @ ");", $cpx_warnRest);
   $cpx_strikes++;                                          // all of them; the warnings are counted for each goal
   $cpx_goalStrikes[%i]++;
   %n = $cpx_goalStrikes[%i];
   if (%n <= 2)
      say(0, $cpx_radio, $cpx_warn[%n]);
   else
      cpx_fail(%goal, $cpx_warnLost);
}

function cpx_strikeAgain(%serial)
{
   if (cpx_live(%serial))
      $cpx_strikeRests = false;
}

// ==== talks =========================================================================================================
function cpx_line(%talk, %seconds, %speaker, %text, %sound)
{
   $cpx_lines++;
   $cpx_lineTalk[$cpx_lines] = %talk;
   $cpx_lineWait[$cpx_lines] = %seconds;
   $cpx_lineBy[$cpx_lines] = %speaker;
   $cpx_lineText[$cpx_lines] = %text;
   $cpx_lineSound[$cpx_lines] = %sound;
}

function cpx_talk(%talk)
{
   if ($cpx_over)
      return;
   $cpx_talkRun++;                     // whatever talk was running breaks off here
   cpx_talkNext(%talk, 1);
}

function cpx_talkNext(%talk, %from)    // waits for the talk's next line in the list
{
   for (%i = %from; %i <= $cpx_lines; %i++)
      if ($cpx_lineTalk[%i] == %talk)
      {
         schedule("cpx_talkSay(" @ $cpx_serial @ ", " @ $cpx_talkRun @ ", " @ %i @ ");", $cpx_lineWait[%i]);
         return;
      }
}

function cpx_talkSay(%serial, %run, %i)
{
   if (!cpx_live(%serial) || %run != $cpx_talkRun || $cpx_over || cpx_dead())
      return;
   %channel = $cpx_radio;
   if ($cpx_lineBy[%i] != "")
   {
      %channel = getObjectId($cpx_lineBy[%i]);
      if (!isObject(%channel) || isGroupDestroyed(%channel))
         return;                       // the speaker is gone: the rest of the talk is not said
   }
   if ($cpx_lineSound[%i] != "")
      say(0, %channel, $cpx_lineText[%i], $cpx_lineSound[%i]);
   else
      say(0, %channel, $cpx_lineText[%i]);
   cpx_talkNext($cpx_lineTalk[%i], %i + 1);
}

// ==== the end and the debriefing ====================================================================================
function cpx_note(%text)
{
   if ($cpx_notes >= 6 || $cpx_over)
      return;
   $cpx_notes++;
   $cpx_noteText[$cpx_notes] = %text;
}

function cpx_win(%next)
{
   if ($cpx_player == "")
      echo("campaignExtrasLib: cpx_start($playerNum) was not called: the mission cannot be won");
   if ($cpx_over || cpx_dead())
      return;
   $cpx_over = true;
   schedule("cpx_endWon(" @ $cpx_serial @ ", \"" @ %next @ "\");", $cpx_endWait);
}

function cpx_lose(%reason)
{
   if ($cpx_over)
      return;
   $cpx_over = true;
   $cpx_reason = %reason;
   schedule("cpx_endLost(" @ $cpx_serial @ ");", $cpx_endWait);
}

function cpx_endWon(%serial, %next)
{
   if (!cpx_live(%serial) || cpx_dead())                    // killed in the last seconds: nothing is written, the game
      return;                                               // ends the mission itself, as in every stock mission

   for (%i = 1; %i <= $cpx_goals; %i++)
   {
      %kind = $cpx_goalKind[%i];
      if ($cpx_goalState[%i] == "open")
      {
         if (%kind == "must" || %kind == "keep")
         {
            $cpx_goalState[%i] = "done";
            cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_COMPLETED");
         }
         else
         {
            $cpx_goalState[%i] = "failed";
            cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_FAILED");
         }
      }
      if (%kind != "must")
      {
         if ($cpx_goalState[%i] == "done")
            cpx_remember($cpx_goalName[%i], 1);
         else
            cpx_remember($cpx_goalName[%i], 0);
      }
   }
   for (%i = 1; %i <= $cpx_keeps; %i++)
      $mission::cpx_[$cpx_keepName[%i]] = $cpx_keepValue[%i];

   if (%next != "")
      missionData.nextMission = %next;                      // read at the end of the debriefing (seen on retail 1.000)
   cpx_report();
   missionData.successDescRichText = missionData.successDescRichText @ "\n\n" @ $cpx_reportText;
   forceToDebrief();
}

function cpx_endLost(%serial)
{
   if (!cpx_live(%serial))
      return;
   for (%i = 1; %i <= $cpx_goals; %i++)                     // an open primary objective is a loss as well; this names one
      if ($cpx_goalKind[%i] == "must" && $cpx_goalState[%i] == "open")
      {
         $cpx_goalState[%i] = "failed";
         cpx_objective($cpx_goalNumber[%i], "IDSTR_OBJ_FAILED");
         break;
      }
   cpx_report();
   missionData.failDescRichText = missionData.failDescRichText @ "\n\n" @ $cpx_reportText;
   if ($cpx_reason != "")
      forceToDebrief($cpx_reason);                          // the reason in the box, as in Dynamix's 1998 beta of HD1.cs
   else
      forceToDebrief();
}

function cpx_report()                  // puts the text together
{
   $cpx_reportShort = "Vehicles destroyed by you: " @ $cpx_killsPlayer;
   if ($cpx_mates > 0)
      $cpx_reportShort = $cpx_reportShort @ ", by your squad: " @ $cpx_killsSquad @ ". Squad mates lost: " @ $cpx_matesLost;
   $cpx_reportShort = $cpx_reportShort @ ".";
   $cpx_reportText = $cpx_reportShort;
   for (%i = 1; %i <= $cpx_notes; %i++)
      $cpx_reportText = $cpx_reportText @ "\n" @ $cpx_noteText[%i];
   if ($cpx_reportGoal > 0)
   {
      eval("missionObjective" @ $cpx_reportGoal @ ".shortTxt = $cpx_reportShort;");
      eval("missionObjective" @ $cpx_reportGoal @ ".longTxt = $cpx_reportText;");
      cpx_objective($cpx_reportGoal, "IDSTR_OBJ_COMPLETED");
   }
}
