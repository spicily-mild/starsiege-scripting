// FILENAME: banterLib.cs
//
// Computer pilots talk now and then: when nothing happens, when they see an enemy, when they are hit, when their side
// loses somebody, when they win. A short line in the chat, most with a voice that every player's game has already.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). README.md has it step by step.
//   1. Put this file beside the map and write  exec("banterLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. In onMissionStart():      bnr_start();
//   4. In onMissionEnd():        bnr_stop();
//   5. Last line of your copy of the stock library's (DMstdLib.cs; onAttacked: multiplayerStdLib.cs, onTargeted: missionStdLib.cs)
//         vehicle::onAdd(%this)                        bnr_onAdd(%this);      // before a "return" that computer vehicles meet
//         vehicle::onTargeted(%targeted, %targeter)    bnr_onTargeted(%targeted, %targeter);
//         vehicle::onAttacked(%this, %attacker)        bnr_onAttacked(%this, %attacker);
//         vehicle::onDestroyed(%destroyed, %destroyer) bnr_onDestroyed(%destroyed, %destroyer);
//   A whole map that uses it: TDM_Banter.cs.
//
// GOOD TO KNOW
//   * One limit for the whole server: $bnr_perMinute. A line that would come too soon is left out, not kept for later.
//   * Only players near the speaker read and hear it. With nobody near, or nobody on the server, no line is made.
//   * The lines have a chat channel of their own, so they never hold up or cut off a player's voice line. A server's
//     script cannot see when players chat, so it cannot wait for them: that is why the lines are few and short.
//   * A line of your own:  bnr_line("human", "idle", "Anyone got a map?", "");   after the exec. The words are "human"
//     or "cybrid"; "idle", "see", "hit", "mate" or "kill"; the text; the sound file or "".
//
// WHOSE WORK THIS IS
//   Rock: a computer pilot who talks when idle, locking on and winning, never the same line twice running, with a delay
//   that feels human (RocksTurkeys.cs: RocksFarmerChat(), RocksNewRandom()). Com. Sentinal [M.I.B.]: a voice for each
//   vehicle, the Cybrid lines for Cybrids (TDM_AI_Warfare.cs). Dynamix: the sounds and what they say (the list at the
//   end of quickchat.cs), and the talk of the campaign's squad mates.
//   Those squad mates talk through some 45 voice slots of their Pilot block. The files of those slots lie in volumes
//   (sm_Saxon.vol and others) that the start-up scripts do not open, so this library uses the voices of Taunts.vol:
//   every player's own quickchat.cs opens it on entering a server.
//   Proposals, in no script we have: the limit for the whole server, that only near players hear, the line for a lost mate.
//   Lines with "ours" beside them were written for this library and have no voice.
//
// WHAT IS NOT KNOWN
//   * Whether the number of lines is pleasant over an evening.
//   * How well a voice fits beside the game's own warnings when much is going on.

$bnr_serial++;                         // a new number at every load: what an older mission still had running stops itself
$bnr_on = false;

// ---- settings: change them AFTER the exec ----
$bnr_perMinute = 2;                    // so many lines a minute at most, all pilots together. 0: silence
$bnr_idle = 90;                        // about so many seconds between two idle lines, 20 or more
$bnr_near = 600;                       // metres: players farther from the speaker do not get the line
$bnr_ownSide = false;                  // true: in team play a player gets only the lines of the own side

// ---- numbers of the library itself ----
$bnr_channel = 7350;                   // no vehicle's number and none that stock scripts talk on
$bnr_slots = 24;                       // so many computer vehicles are known at a time
$bnr_calm = 30;                        // seconds without a hit until a pilot is idle again, or a hit is news again

// Takes a line into the list.
function bnr_line(%who, %when, %text, %wav)
{
   %key = %who @ "_" @ %when;
   $bnr_lines[%key]++;
   %n = $bnr_lines[%key];
   $bnr_text[%key, %n] = %text;
   $bnr_wav[%key, %n] = %wav;
}

function bnr_clear()
{
   deleteVariables("$bnr_lines*");     // the counts of the lines: the list begins anew at every load
   deleteVariables("$bnr_last*");
   for (%s = 1; %s <= $bnr_slots; %s++)
      $bnr_veh[%s] = 0;
   $bnr_number = 0;
}
bnr_clear();

// ---- the lines. Without "ours": text and sound as in Dynamix's quickchat.cs ----
bnr_line("human", "idle", "I could use a smoke.", "M6_Saxon_Icoulduse.WAV");
bnr_line("human", "idle", "It's been a long trip, huh?", "F7_G_itsbeen.WAV");
bnr_line("human", "idle", "I could sure use some coffee.", "F7_G_icouldsureuse.WAV");
bnr_line("human", "idle", "Look at that sky. So peaceful.", "F6_DWish_lookitthatl.WAV");
bnr_line("human", "idle", "When do we eat, leader?", "M9_Delta6_whendo.WAV");
bnr_line("human", "idle", "Where are they?", "F1_TDM_wherearethey.wav");
bnr_line("human", "idle", "Left knee is squeaking again.", "");                               // ours
bnr_line("human", "idle", "Too quiet. I don't trust quiet.", "");                             // ours

bnr_line("human", "see", "I've got targets.", "M0_TDM_ivegot.wav");
bnr_line("human", "see", "Here they come.", "M0_TDM_herethey.wav");
bnr_line("human", "see", "Bring it on!", "F4_Tiger_bringiton.WAV");
bnr_line("human", "see", "You're going down!", "M1_DM_yourgoing.WAV");
bnr_line("human", "see", "Prepare to die.", "M5_DM_prepare.wav");

bnr_line("human", "hit", "I'm hit!", "F1_TDM_imhit.wav");
bnr_line("human", "hit", "Takin' a beating here...", "F1_TDM_takinabeating.wav");
bnr_line("human", "hit", "Get 'em offa mee!", "M7_getemoffamee.WAV");
bnr_line("human", "hit", "Need backup!", "F1_TDM_needbackup.wav");
bnr_line("human", "hit", "Catchin' alotta heeeat!", "M4_catchinalotta.WAV");

bnr_line("human", "mate", "There's too many of them.", "M0_TDM_therestoo.wav");
bnr_line("human", "mate", "Let the dead bury the dead.", "M10_Jaguar_letthedead.WAV");
bnr_line("human", "mate", "I'm having a bad night.", "F5_Verity_imhaving.wav");
bnr_line("human", "mate", "We lost one. Close up.", "");                                      // ours

bnr_line("human", "kill", "Got you!", "M5_DM_gotyou.wav");
bnr_line("human", "kill", "Next!", "M3_DM_next.wav");
bnr_line("human", "kill", "Target destroyed.", "M9_Delta6_targetd.WAV");
bnr_line("human", "kill", "That'll teach you!", "F2_DM_thatllteach.wav");
bnr_line("human", "kill", "Wohoo! Splashed that one.", "M3_DM_wohoo.WAV");

bnr_line("cybrid", "idle", "What is taste?", "C5_whatistaste.WAV");
bnr_line("cybrid", "idle", "Giver//of//will is watching.", "C1_giverwatching.WAV");
bnr_line("cybrid", "idle", "Praise first//thought.", "C1_praisefirst.WAV");
bnr_line("cybrid", "idle", "Human//animals have strange ways.", "C2_humanstrange.WAV");
bnr_line("cybrid", "idle", "Efficiency = joy.", "C1_efficiencyjoy.WAV");
bnr_line("cybrid", "idle", "\\010010110010011\\.", "C2_tattadit.WAV");
bnr_line("cybrid", "idle", "Sector//empty. Waiting//inefficient.", "");                       // ours

bnr_line("cybrid", "see", "Alert/alert/alert.", "C5_alertalertalert.WAV");
bnr_line("cybrid", "see", "\\execute\\ core directive.", "C1_executecore.WAV");
bnr_line("cybrid", "see", "You//you are the next.", "C1_youarethenext.WAV");
bnr_line("cybrid", "see", "Submit to giver//of//will.", "C1_submitto.WAV");

bnr_line("cybrid", "hit", "We//is your programming deficient?!", "C7_weisyourprog.WAV");
bnr_line("cybrid", "hit", "Redirect fire.", "C2_Redirectfire.WAV");
bnr_line("cybrid", "hit", "Hull//damage. Pain//irrelevant.", "");                             // ours

bnr_line("cybrid", "mate", "Success is the sole judge of right and wrong.", "C2_success.WAV");
bnr_line("cybrid", "mate", "you NEED redactive programming!", "C6_youneedredact.WAV");
bnr_line("cybrid", "mate", "Unit//lost. Efficiency falls.", "");                              // ours

bnr_line("cybrid", "kill", "Target executed.", "C7_targetexec.WAV");
bnr_line("cybrid", "kill", "Target eliminated.", "C3_targeteliminated.WAV");
bnr_line("cybrid", "kill", "Hurt//maim//kill.", "C3_hurtmaimkill.WAV");
bnr_line("cybrid", "kill", "Excellent//efficient.", "C7_excellent.WAV");

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart().
function bnr_start()
{
   $bnr_map = $server::MissionFileName;              // stock loadMission() sets it at every load
   $bnr_next = getSimTime() + 10;                    // the welcome lines come first
   $bnr_on = true;
   bnr_later($bnr_serial);
}

// From onMissionEnd().
function bnr_stop()
{
   $bnr_on = false;
   $bnr_serial++;                                    // on a hosted game scheduled text goes on into the next mission
}

// At the end of vehicle::onAdd(): a computer vehicle gets a number of its own and a slot, for the idle lines.
function bnr_onAdd(%this)
{
   if (playerManager::vehicleIdToPlayerNum(%this))
      return;
   $bnr_number++;
   %this.bnr_no = $bnr_number;                       // the game gives the ID of a deleted vehicle to a new one
   %this.bnr_dead = 0;
   %this.bnr_saw = 0;
   %this.bnr_hitAt = "";
   for (%s = 1; %s <= $bnr_slots; %s++)
   {
      if (!bnr_isAlive($bnr_veh[%s], $bnr_vehNo[%s]))
      {
         $bnr_veh[%s] = %this;
         $bnr_vehNo[%s] = $bnr_number;
         return;
      }
   }
}

// At the end of vehicle::onTargeted(): a computer pilot has taken a target.
function bnr_onTargeted(%targeted, %targeter)
{
   if (!$bnr_on || !%targeter.bnr_no || %targeter.bnr_saw == %targeted)
      return;                                        // the same enemy again is no news
   %targeter.bnr_saw = %targeted;
   bnr_try(%targeter, "see", 0.5);
}

// At the end of vehicle::onAttacked(). It comes with every hit, so it is short: only the first hit of a fight counts.
function bnr_onAttacked(%this, %attacker)
{
   if (!$bnr_on || !%this.bnr_no)
      return;
   %now = getSimTime();
   %fresh = %this.bnr_hitAt == "" || %now - %this.bnr_hitAt > $bnr_calm;
   %this.bnr_hitAt = %now;
   if (!%fresh || %attacker == %this || bnr_friends(%this, %attacker))
      return;                                        // a mate's bump is told like a hit
   bnr_try(%this, "hit", 0.5);
}

// At the end of vehicle::onDestroyed(). The winner speaks, if a computer pilot; else a mate of the one who was lost.
function bnr_onDestroyed(%destroyed, %destroyer)
{
   if (%destroyed.bnr_no)
      %destroyed.bnr_dead = 1;
   if (!$bnr_on)
      return;
   if (%destroyer > 0 && %destroyer != %destroyed)   // -1 after a damageArea()
   {
      if (isObject(%destroyer))
      {
         if (%destroyer.bnr_no && !bnr_friends(%destroyed, %destroyer))
         {
            bnr_try(%destroyer, "kill", 2.5);
            return;
         }
      }
   }
   if ($server::TeamPlay != true || getSimTime() < $bnr_next)
      return;                                        // deathmatch has no mates
   %s = randomInt(1, $bnr_slots);
   for (%i = 0; %i < $bnr_slots; %i++)
   {
      %s = %s % $bnr_slots + 1;
      if (bnr_isAlive($bnr_veh[%s], $bnr_vehNo[%s]))
      {
         %v = $bnr_veh[%s];
         if (bnr_friends(%v, %destroyed) && getDistance(%v, %destroyed) <= $bnr_near)
         {
            if (bnr_try(%v, "mate", 2.2))
               return;
         }
      }
   }
}

// ------------------------------------------------------------------------------------------------------------
// The one slow clock: no event tells that nothing happens
// ------------------------------------------------------------------------------------------------------------

function bnr_later(%serial)
{
   %wait = $bnr_idle + randomInt(-10, 10);
   if (%wait < 10)                                   // also when a setting is wrong: 0 seconds would hang the game
      %wait = 10;
   schedule("bnr_clock(" @ %serial @ ");", %wait);
}

function bnr_clock(%serial)
{
   if (bnr_isOld(%serial))
      return;
   bnr_later(%serial);
   if (playerManager::getPlayerCount() < 1 || getSimTime() < $bnr_next)
      return;
   %s = randomInt(1, $bnr_slots);
   for (%i = 0; %i < $bnr_slots; %i++)
   {
      %s = %s % $bnr_slots + 1;
      if (bnr_isAlive($bnr_veh[%s], $bnr_vehNo[%s]))
      {
         if (bnr_isIdle($bnr_veh[%s]))
         {
            if (bnr_try($bnr_veh[%s], "idle", 0.1))
               return;
         }
      }
   }
}

function bnr_isIdle(%v)
{
   if (%v.bnr_hitAt != "" && getSimTime() - %v.bnr_hitAt < $bnr_calm)
      return false;
   %t = getTargetId(%v);
   if (!%t)
      return true;
   if (!isObject(%t))
      return true;
   return isGroupDestroyed(%t);
}

// Is a scheduled text left over from an earlier mission? A host can also change the map with loadMission() in the console.
// Then onMissionEnd() is not called, and a map without this library raises no $bnr_serial: the map's name tells it.
function bnr_isOld(%serial)
{
   if (%serial != $bnr_serial)
      return true;
   if ($server::MissionFileName == $bnr_map)
      return false;
   bnr_stop();
   return true;
}

// ------------------------------------------------------------------------------------------------------------
// Speaking
// ------------------------------------------------------------------------------------------------------------

function bnr_isAlive(%v, %no)
{
   if (!%v)
      return false;
   if (!isObject(%v))
      return false;
   if (%v.bnr_no != %no || %v.bnr_dead)
      return false;
   return !isGroupDestroyed(%v);
}

function bnr_friends(%a, %b)
{
   if ($server::TeamPlay != true || %b <= 0)
      return false;
   if (!isObject(%b))
      return false;
   return getTeam(%a) == getTeam(%b);
}

// May this pilot speak now? Then the time is taken, and the line comes a moment later. True if so.
function bnr_try(%v, %when, %delay)
{
   if (!$bnr_on || $bnr_perMinute <= 0)
      return false;
   %now = getSimTime();
   if (%now < $bnr_next)
      return false;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      if (bnr_hears(playerManager::getPlayerNum(%i), %v))
      {
         $bnr_next = %now + 60 / $bnr_perMinute;
         schedule("bnr_say(" @ %v @ ", " @ %v.bnr_no @ ", \"" @ %when @ "\", " @ $bnr_serial @ ");", %delay);
         return true;
      }
   }
   return false;
}

function bnr_hears(%player, %v)
{
   %p = playerManager::playerNumToVehicleId(%player);
   if (!%p)                                          // in the wait room
      return false;
   if (!isObject(%p))
      return false;
   if ($bnr_ownSide && $server::TeamPlay == true && getTeam(%p) != getTeam(%v))
      return false;
   return getDistance(%p, %v) <= $bnr_near;
}

function bnr_say(%v, %no, %when, %serial)
{
   if (bnr_isOld(%serial) || !bnr_isAlive(%v, %no))
      return;                                        // destroyed in the meantime
   %who = "human";
   if (getVehicleTechBase(%v) == "C")                // the letter that stock datVehicle.cs gives every Cybrid Herc and tank
      %who = "cybrid";
   %key = %who @ "_" @ %when;
   %n = bnr_pick(%key);
   if (!%n)
      return;
   %wav = $bnr_wav[%key, %n];
   // deathSoundsLib.cs beside it: when a death has just had its sound, the line comes without a second voice
   %since = getSimTime() - $bnr_dsAt;
   if ($bnr_dsAt != "" && %since >= 0 && %since < 4)
      %wav = "";
   %text = "<F5>" @ getHUDName(%v) @ ":<F0> " @ $bnr_text[%key, %n];
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (bnr_hears(%player, %v))
      {
         if (%wav == "")
            say(%player, $bnr_channel, %text);
         else
            say(%player, $bnr_channel, %text, %wav);
      }
   }
}

// A line of the list by lot, never the one before: what Rock's RocksNewRandom() does, without its loop, which would not
// end with a list of one.
function bnr_pick(%key)
{
   %n = $bnr_lines[%key];
   if (%n < 1)
      return 0;
   if (%n == 1)
      return 1;
   %last = $bnr_last[%key];
   if (%last == "")
      %k = randomInt(1, %n);
   else
   {
      %k = randomInt(1, %n - 1);
      if (%k >= %last)
         %k++;
   }
   $bnr_last[%key] = %k;
   return %k;
}
