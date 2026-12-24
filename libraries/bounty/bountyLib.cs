// FILENAME: bountyLib.cs
//
// BOUNTY: a deathmatch in which every player hunts one named target at a time. Only the target scores.
// Untested: not yet played in the game; tried in a simulation of the script alone.
// starsiege-scripting, 2026-12-23
//
// WHAT THE PLAYERS GET
//   * Each player is told a name, the vehicle, how far and which way:  Target: Magpie (Seeker), 1200 m north-east.
//   * Destroy the target: one point and the next name. Whoever has $bnt_list points first wins, and the next map loads.
//   * Destroy the one who hunts you, or somebody who shot at you first: no point, no cost.
//   * Destroy anybody else: one point off.
//   * With few players, computer pilots with names fill the list. They are targets only: they never score.
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). A deathmatch only, not team play.
//   The short way: copy the example map DM_Bounty_Avalanche.cs and change its two or three lines. By hand:
//   1. Put this file beside the map and write  exec("bountyLib.cs");  after the exec of DMstdLib.cs.
//   2. After the exec, change any setting below that you want different.
//   3. onMissionLoad():       bnt_rules();          the rules on the game's information page
//      onMissionStart():      bnt_start();
//      onMissionEnd():        logStandardMissionEnd();  and then  bnt_stop();
//      initScoreBoard():      bnt_initScoreBoard();     and nothing else
//   4. Copy these stock functions whole into your map and write our line as the last one inside:
//      player::onRemove()     (multiplayerStdLib.cs)   bnt_onRemove(%this);
//      vehicle::onAdd()       (DMstdLib.cs)            bnt_onAdd(%this);
//      vehicle::onDestroyed() (DMstdLib.cs)            bnt_onDestroyed(%destroyed, %destroyer);
//      vehicle::onAttacked()  (multiplayerStdLib.cs)   bnt_onAttacked(%this, %attacker);
//      vehicle::onScan()      (missionStdLib.cs)       bnt_onScan(%this, %object);        only if you like
//
// GOOD TO KNOW
//   * The server file needs  $server::TeamPlay = false;  and  $server::FragLimit = 0;  (the game's own kill count also
//     counts computer pilots, so a frag limit would end the map too early).
//   * A vehicle whose name or script class has an onDestroyed or onAttacked function of its own does not reach the
//     general one: call our line from that function too.
//   * A target that nobody can get does not stop anybody: when it is destroyed by somebody else or leaves, there is a new
//     one at once; after $bnt_patience seconds without a hit on it, too.
//   * Who leaves, or goes back to the vehicle lab, after his hunter has hit him gives the hunter the point: the game
//     itself names the last one to hit him.
//   * Scan somebody and you read whether you may destroy him.
//
// WHERE IT COMES FROM
//   The idea: the game type Bounty of Tribes 2 (Dynamix, 2001). Only the rules were taken, and changed: nothing of its
//     script is in here. New here: the computer pilots, the right to shoot back, the change of target after a while.
//   Orogogus, [OF] Pincushion and SDS Dolf Kooz: distance and direction in words (OVBearing() in OVStdLib.cs).
//   Orogogus: setHercOwner() to keep computer pilots off somebody. Velax's C&D maps: a whole group as its own owner.
//   Dynamix: Attack on a player's vehicle (campaign HA1.cs), the 10 seconds from the win to the end (CTFstdLib.cs).
//   The choice of the next target and the right to shoot back are proposals, in no script we know.
//
// WHAT IS NOT KNOWN (nobody has played it)
//   * Whether the computer pilots leave each other alone in a deathmatch, where everybody is everybody's enemy. If they
//     do not, players lose targets to them now and then and get a new one.
//   * Whether a computer pilot who is somebody's target really comes to him, or stops for a fight on the way.
//   * Whether a wide column of the scoreboard shows a whole name.
//   * A collision counts as a hit for the game, and the one who rams can be the one it calls "attacked". So a collision
//     can give the right to shoot back.

$bnt_serial++;                  // a new number at every load: what an older mission still had running stops itself

// ---- settings: change them AFTER the exec ----
$bnt_list = 5;                  // points that win: names to clear
$bnt_fill = 5;                  // computer pilots come until this many are in the game, players counted; 0: none ever.
                                // At most 6 of them. Who is dead or away for a minute is not counted
$bnt_tell = 30;                 // seconds between two reports where the target is (at least 10)
$bnt_patience = 240;            // seconds without a hit on the target until there is another one (at least 60)

// ---- numbers of the library itself ----
$bnt_near = 400;                // metres: nearer than this no report is given, the target is on the radar
$bnt_botWait = 10;              // seconds from a computer pilot's death to his return; the wreck goes then
$bnt_fresh = 5;                 // seconds: a bystander costs a point only if the last hit on him is not older. Somebody who
                                // was hit long ago and then leaves the game is not a kill
$bnt_away = 60;                 // seconds: who is dead or in the wait room for longer is not counted for $bnt_fill
$bnt_bots = 6;                  // places 1 to 6 are the computer pilots'; the players' places come after them

// name, vehicle (only Hercs: another number can end the server) and pilot of each place
$bnt_name[1] = "Magpie";     $bnt_type[1] = 20;   $bnt_pilot[1] = 101;    // Seeker
$bnt_name[2] = "Old Saul";   $bnt_type[2] = 30;   $bnt_pilot[2] = 102;    // Emancipator
$bnt_name[3] = "Nine Toes";  $bnt_type[3] = 21;   $bnt_pilot[3] = 103;    // Goad
$bnt_name[4] = "Copperhead"; $bnt_type[4] = 4;    $bnt_pilot[4] = 104;    // Talon
$bnt_name[5] = "Widow Kane"; $bnt_type[5] = 5;    $bnt_pilot[5] = 105;    // Basilisk
$bnt_name[6] = "Brimstone";  $bnt_type[6] = 2;    $bnt_pilot[6] = 106;    // Minotaur

$bnt_on = 0;                    // 1 from bnt_start() to bnt_stop()
$bnt_over = 0;                  // 1: somebody has won
$bnt_map = "";                  // the map bnt_start() was called on

// Every place empty, those of the last mission too. A place (a "slot") is a small number, so the lists stay short.
if ($bnt_top < $bnt_bots)
   $bnt_top = $bnt_bots;        // the highest place ever used on this server
for ($bnt_i = 1; $bnt_i <= $bnt_top; $bnt_i++)
{
   $bnt_who[$bnt_i] = 0;        // the player ID; 0 for a computer pilot or an empty place
   $bnt_veh[$bnt_i] = 0;        // the vehicle ID, also of a wreck
   $bnt_up[$bnt_i] = 0;         // 1: the vehicle is alive
   $bnt_coming[$bnt_i] = 0;     // 1: a computer pilot in his first second
   $bnt_target[$bnt_i] = 0;     // the place of the one he hunts
   $bnt_points[$bnt_i] = 0;
}

// All six fly alike: a little better than Dynamix's "average". Harder: skill and accuracy nearer to 1.0.
Pilot bnt_Pilot1
{
   id = 101;                    // chosen here, beyond the numbers that maps use for their own
   name = "Magpie";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};
Pilot bnt_Pilot2
{
   id = 102;
   name = "Old Saul";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};
Pilot bnt_Pilot3
{
   id = 103;
   name = "Nine Toes";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};
Pilot bnt_Pilot4
{
   id = 104;
   name = "Copperhead";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};
Pilot bnt_Pilot5
{
   id = 105;
   name = "Widow Kane";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};
Pilot bnt_Pilot6
{
   id = 106;
   name = "Brimstone";
   skill = 0.5;
   accuracy = 0.5;
   aggressiveness = 0.5;
   activateDist = 400.0;
   deactivateBuff = 200.0;
   targetFreq = 3.0;
   trackFreq = 0.8;
   fireFreq = 1.0;
   LOSFreq = 0.8;
   orderFreq = 3.0;
};

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// Settings that would stop the game or fill the chat are put right.
function bnt_settings()
{
   if ($bnt_list < 1)
      $bnt_list = 1;
   if ($bnt_tell < 10)
      $bnt_tell = 10;
   if ($bnt_patience < 60)
      $bnt_patience = 60;
}

// From onMissionLoad(): the page a player reads in the wait room.
function bnt_rules()
{
   if ($server::TeamPlay == true)
      return;                                        // nothing is hunted there: the page of DMstdLib.cs stays
   bnt_settings();
   %text = "<F2>GAME TYPE:<F0>  Bounty\n\n<F2>MISSION:<F0>  " @ $missionName;
   %text = %text @ "\n\nYou hunt one named target at a time. Destroy it: one point, and the next name.";
   %text = %text @ "\n\nThe first with " @ $bnt_list @ " points wins.";
   %text = %text @ "\n\nWho hunts you, or shot at you first, may be destroyed: no point, no cost.";
   %text = %text @ "\n\nAnybody else costs you a point.";
   %text = %text @ "\n\nThe scoreboard shows who hunts whom. Scan somebody to read whether you may shoot.";
   setGameInfo(%text);
}

// From onMissionStart(), when the first player drops in.
function bnt_start()
{
   if ($server::TeamPlay == true)
   {
      echo("bountyLib: this server is in team play. Bounty is a deathmatch: $server::TeamPlay = false; in the server file");
      return;                                        // everything else in here then does nothing
   }
   bnt_settings();
   $bnt_map = $server::MissionFileName;
   $bnt_on = 1;
   $bnt_over = 0;
   $bnt_group = newObject("bnt_bots", SimGroup);
   addToSet("MissionGroup", $bnt_group);             // the next mission load deletes it with all that is in it
   schedule("bnt_fillUp(" @ $bnt_serial @ ");", 1);  // a moment later: then the first player is counted
   schedule("bnt_look(" @ $bnt_serial @ ");", $bnt_tell);
}

// From onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next mission.
function bnt_stop()
{
   $bnt_serial++;
   $bnt_on = 0;
}

// True for scheduled text of a game that is over. The map's name is compared too: loadMission() typed on the console ends
// a map without onMissionEnd(), and in a hosted game the text then still runs, on a map that may not have this library.
function bnt_old(%serial)
{
   return (%serial != $bnt_serial || $server::MissionFileName != $bnt_map);
}

// The map's whole initScoreBoard(): the form of DMstdLib.cs's, with two columns of our own.
function bnt_initScoreBoard()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::PlayerColumnHeader2 = "Hunts this target";       // a wide title, so that a name fits below it
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_DEATHS;

   $ScoreBoard::PlayerColumnFunction1 = "bnt_getScore";
   $ScoreBoard::PlayerColumnFunction2 = "bnt_getTarget";
   $ScoreBoard::PlayerColumnFunction3 = "getKills";
   $ScoreBoard::PlayerColumnFunction4 = "getDeaths";

   serverInitScoreBoard();
}

// At the end of the map's vehicle::onAdd(): somebody drops in, for the first time or again.
function bnt_onAdd(%this)
{
   %player = playerManager::vehicleIdToPlayerNum(%this);
   if (%player == 0)
      return;                                        // the computer's
   if (!$bnt_on)
   {
      if ($server::TeamPlay == true)
         say(%player, 0, "<F2>Bounty needs a deathmatch server: this one is in team play, so nothing is hunted here.");
      return;
   }
   %s = bnt_placeOf(%player);
   $bnt_veh[%s] = %this;
   $bnt_up[%s] = 1;
   %this.bnt_slot = %s;
   // three seconds later he sees something, his vehicle has its place, and the first computer pilots are there
   schedule("bnt_arrived(" @ %s @ ", " @ %this @ ", " @ $bnt_serial @ ");", 3);
}

// At the end of the map's player::onRemove(). The game tells his vehicle's end right AFTER this, with the last one who hit
// it; so his place is cleared a moment later, and a hunter who had him under fire gets his point.
function bnt_onRemove(%player)
{
   if (!$bnt_on)
      return;
   %s = bnt_findPlace(%player);
   if (%s)
   {
      $bnt_who[%s] = -1;                             // gone: the same number can be given to the next one who joins
      schedule("bnt_free(" @ %s @ ", " @ $bnt_serial @ ");", 0.5);
   }
}

// At the end of the map's vehicle::onAttacked(): once for every hit, so it is short.
function bnt_onAttacked(%attacked, %attacker)
{
   if (!$bnt_on || $bnt_over || %attacked == %attacker)
      return;
   %a = bnt_slotOf(%attacked);
   %b = bnt_slotOf(%attacker);
   if (!%a || !%b)
      return;
   $bnt_hitAt[%a] = getSimTime();
   if (!$bnt_up[%a] || !$bnt_up[%b])
      return;                                        // a shot that arrives after the end of the one who fired it
   if ($bnt_target[%b] == %a)                        // a hunter hits his target
   {
      $bnt_since[%b] = $bnt_hitAt[%a];               // so his patience starts again
      if (!$bnt_known[%b])
      {
         $bnt_known[%b] = 1;
         if ($bnt_who[%a] > 0)
            say($bnt_who[%a], 0, "<F2>" @ $bnt_name[%b] @ " hunts you. You may shoot back.");
      }
      return;
   }
   if ($bnt_target[%a] == %b || $bnt_right[%b, %a] || $bnt_right[%a, %b])
      return;                                        // he shoots at his hunter, or back; or it is known already
   $bnt_right[%a, %b] = 1;                           // from now on %a may destroy %b, until one of them is dead
   if ($bnt_who[%b] > 0)
      say($bnt_who[%b], 0, "<F2>" @ $bnt_name[%a] @ " is not your target: a kill costs you a point.");
}

// At the end of the map's vehicle::onDestroyed().
function bnt_onDestroyed(%destroyed, %destroyer)
{
   if (!$bnt_on)
      return;
   %v = bnt_slotOf(%destroyed);
   if (!%v)
      return;                                        // a stranger
   if ($bnt_veh[%v] != %destroyed || (!$bnt_up[%v] && !$bnt_coming[%v]))
      return;                                        // told a second time
   $bnt_coming[%v] = 0;
   %k = 0;
   if (%destroyed != %destroyer)
      %k = bnt_slotOf(%destroyer);
   if ($bnt_who[%k] < 1)
      %k = 0;                                        // nobody, a computer pilot, or one who has left: they never score
   if (%k && !$bnt_over)
      bnt_judge(%k, %v);
   if (%v <= $bnt_bots)
      schedule("bnt_botBack(" @ %v @ ", " @ %destroyed @ ", " @ $bnt_serial @ ");", $bnt_botWait);
   bnt_gone(%v, %k);
}

// At the end of the map's vehicle::onScan(): the one who scans reads what the other is to him.
function bnt_onScan(%scanned, %scanner)
{
   if (!$bnt_on || $bnt_over)
      return;
   %a = bnt_slotOf(%scanned);
   %b = bnt_slotOf(%scanner);
   if (!%a || $bnt_who[%b] < 1)
      return;
   if ($bnt_target[%b] == %a)
      %text = " is your target.";
   else if ($bnt_target[%a] == %b)
      %text = " hunts you: you may shoot back.";
   else if ($bnt_right[%b, %a])
      %text = " shot at you first: you may shoot back.";
   else
      %text = " is not your target: a kill costs you a point.";
   say($bnt_who[%b], 0, "<F2>" @ $bnt_name[%a] @ %text);
}

// ------------------------------------------------------------------------------------------------------------
// The scoreboard's two columns
// ------------------------------------------------------------------------------------------------------------

function bnt_getScore(%player)
{
   %s = bnt_findPlace(%player);
   if (%s)
      return $bnt_points[%s];
   return "0";
}

function bnt_getTarget(%player)
{
   %s = bnt_findPlace(%player);
   if (%s)
   {
      %t = $bnt_target[%s];
      if (%t)
         return $bnt_name[%t];
   }
   return "-";
}

// ------------------------------------------------------------------------------------------------------------
// Places
// ------------------------------------------------------------------------------------------------------------

// The place a vehicle belongs to, 0 for none. What the game names as destroyer is not always a vehicle: -1 is a blast.
function bnt_slotOf(%vehicle)
{
   if (%vehicle < 1)
      return 0;
   if (!isObject(%vehicle))
      return 0;
   %s = %vehicle.bnt_slot;
   if (%s > 0)
      return %s;
   return 0;
}

// The place of a player who has dropped in, else 0.
function bnt_findPlace(%player)
{
   for (%s = $bnt_bots + 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_who[%s] == %player)
         return %s;
   }
   return 0;
}

// The same, and a new place for somebody new: the first empty one.
function bnt_placeOf(%player)
{
   %s = bnt_findPlace(%player);
   if (%s)
      return %s;
   %s = $bnt_bots + 1;
   while (%s <= $bnt_top && $bnt_who[%s] != 0)
      %s++;
   if (%s > $bnt_top)
      $bnt_top = %s;
   $bnt_who[%s] = %player;
   $bnt_name[%s] = getName(%player);
   $bnt_points[%s] = 0;
   $bnt_target[%s] = 0;
   $bnt_last[%s] = 0;
   $bnt_new[%s] = 1;
   for (%i = 1; %i <= $bnt_top; %i++)
   {
      $bnt_done[%s, %i] = 0;
      $bnt_done[%i, %s] = 0;
   }
   bnt_forget(%s);
   return %s;
}

// Nobody has a right to shoot back at him any more, nor he at anybody.
function bnt_forget(%s)
{
   for (%i = 1; %i <= $bnt_top; %i++)
   {
      $bnt_right[%s, %i] = 0;
      $bnt_right[%i, %s] = 0;
   }
}

// Half a second after a player has left.
function bnt_free(%s, %serial)
{
   if (bnt_old(%serial))
      return;
   if ($bnt_up[%s])
      bnt_gone(%s, 0);                               // his vehicle went without a word
   $bnt_who[%s] = 0;
   $bnt_veh[%s] = 0;
   $bnt_target[%s] = 0;
   bnt_fillUp(%serial);
}

// ------------------------------------------------------------------------------------------------------------
// Targets
// ------------------------------------------------------------------------------------------------------------

function bnt_arrived(%s, %vehicle, %serial)
{
   if (bnt_old(%serial) || $bnt_over || !$bnt_up[%s] || $bnt_veh[%s] != %vehicle)
      return;
   if ($bnt_new[%s])
   {
      $bnt_new[%s] = 0;
      say($bnt_who[%s], 0, "<F2>BOUNTY: only your target counts. The first with " @ $bnt_list @ " points wins.");
      bnt_fillUp(%serial);
   }
   if ($bnt_target[%s])
   {
      $bnt_since[%s] = getSimTime();                 // he kept his target; the way to it starts again
      bnt_report(%s, "");
   }
   else
      bnt_give(%s, "", true);
   bnt_giveAll();
}

// Those who had to do without a target: one has just come.
function bnt_giveAll()
{
   for (%s = $bnt_bots + 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_who[%s] > 0 && $bnt_up[%s] && !$bnt_target[%s] && !$bnt_new[%s])
         bnt_give(%s, "", false);
   }
}

// A new target for place %s. %why goes in front of the message. %tell: say it too when there is none.
function bnt_give(%s, %why, %tell)
{
   %t = bnt_pick(%s);
   $bnt_target[%s] = %t;
   $bnt_since[%s] = getSimTime();
   $bnt_known[%s] = 0;
   if (%t)
   {
      if ($bnt_done[%s, %t])                         // everybody has been on his list: it starts again
      {
         for (%i = 1; %i <= $bnt_top; %i++)
            $bnt_done[%s, %i] = 0;
      }
      bnt_report(%s, %why);
   }
   else if (%tell)
      say($bnt_who[%s], 0, "<F2>" @ %why @ "Nobody to hunt right now. You get the next one who drops in.");
}

// Proposal: the living one with the fewest marks against him. The one he had last comes only when there is nobody else;
// then those he has cleared already, those who are hunted by others, computer pilots, and those who are far away.
function bnt_pick(%s)
{
   if (!isObject($bnt_veh[%s]))
      return 0;                                      // his own is gone: a distance to nothing reads 0
   %best = 0;
   %few = 0;
   %same = 0;
   for (%i = 1; %i <= $bnt_top; %i++)
   {
      if ($bnt_up[%i] && %i != %s && isObject($bnt_veh[%i]))      // a script may have deleted it
      {
         %marks = getDistance($bnt_veh[%s], $bnt_veh[%i]) / 500;
         if (%marks > 6)
            %marks = 6;
         if (%i == $bnt_last[%s])
            %marks += 100;
         if ($bnt_done[%s, %i])
            %marks += 14;
         if (%i <= $bnt_bots)
            %marks += 3;
         for (%h = $bnt_bots + 1; %h <= $bnt_top; %h++)
         {
            if ($bnt_target[%h] == %i && %h != %s)
               %marks += 6;
         }
         if (!%best || %marks < %few)
         {
            %best = %i;
            %few = %marks;
         }
      }
   }
   return %best;
}

// Name, vehicle, distance, direction and points, in one line.
function bnt_report(%s, %why)
{
   %t = $bnt_target[%s];
   %me = $bnt_veh[%s];
   %he = $bnt_veh[%t];
   if (!isObject(%me) || !isObject(%he))
      return;                                        // a script deleted one of the two: bnt_look() puts that right
   $bnt_told[%s] = getSimTime();
   %text = "<F2>" @ %why @ "Target: " @ $bnt_name[%t] @ " (" @ getVehicleName(%he) @ "), " @ bnt_where(%me, %he);
   say($bnt_who[%s], 0, %text @ " Points: " @ $bnt_points[%s] @ " of " @ $bnt_list @ ".");
   if (%t <= $bnt_bots)
      order(%he, Attack, %me);                       // a computer pilot comes to meet his hunter, so nobody walks for long
}

// "1200 m north-east." The words are OVBearing()'s, OVStdLib.cs. North is +y, east is +x.
function bnt_where(%from, %to)
{
   %dx = getPosition(%to, x) - getPosition(%from, x);
   %dy = getPosition(%to, y) - getPosition(%from, y);
   %east = %dx;
   if (%east < 0)
      %east = 0 - %dx;
   %north = %dy;
   if (%north < 0)
      %north = 0 - %dy;
   %word = "";
   if (%north * 2.4 > %east)                         // not within 22 degrees of due east or west
   {
      %word = "south";
      if (%dy > 0)
         %word = "north";
   }
   if (%east * 2.4 > %north)
   {
      if (%word != "")
         %word = %word @ "-";
      if (%dx > 0)
         %word = %word @ "east";
      else
         %word = %word @ "west";
   }
   %far = floor(getDistance(%from, %to) / 100 + 0.5) * 100;
   if (%far < 100 || %word == "")
      return "close by.";
   return %far @ " m " @ %word @ ".";
}

// The one timer: no event tells that a target is far away or sits hidden. It stops with the mission.
function bnt_look(%serial)
{
   if (bnt_old(%serial) || $bnt_over)
      return;
   for (%s = 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_up[%s])
      {
         if (!isObject($bnt_veh[%s]))
         {
            bnt_gone(%s, 0);                         // a vehicle that a script deleted: no event tells that
            if (%s <= $bnt_bots)
               $bnt_veh[%s] = 0;
         }
      }
   }
   %now = getSimTime();
   for (%s = $bnt_bots + 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_who[%s] > 0 && $bnt_up[%s] && $bnt_target[%s])
      {
         if (%now - $bnt_since[%s] >= $bnt_patience)
            bnt_change(%s);
         else if (%now - $bnt_told[%s] > $bnt_tell - 5)
         {
            %t = $bnt_target[%s];
            if (getDistance($bnt_veh[%s], $bnt_veh[%t]) > $bnt_near)
               bnt_report(%s, "");
         }
      }
   }
   bnt_fillUp(%serial);
   bnt_giveAll();
   schedule("bnt_look(" @ %serial @ ");", $bnt_tell);
}

// He has not hit his target for a long time. Another one, if there is another.
function bnt_change(%s)
{
   $bnt_last[%s] = $bnt_target[%s];
   $bnt_since[%s] = getSimTime();
   if (bnt_pick(%s) == $bnt_target[%s])
      return;
   if ($bnt_known[%s])
      $bnt_right[$bnt_target[%s], %s] = 1;           // that one has read "You may shoot back": it still holds
   $bnt_target[%s] = 0;
   bnt_give(%s, "Your target takes too long. ", true);
}

// ------------------------------------------------------------------------------------------------------------
// A kill
// ------------------------------------------------------------------------------------------------------------

// Player %k has destroyed %v: target, somebody he may destroy, or a bystander.
function bnt_judge(%k, %v)
{
   if ($bnt_target[%k] == %v)
   {
      $bnt_points[%k]++;
      $bnt_done[%k, %v] = 1;
      if ($bnt_points[%k] >= $bnt_list)
      {
         bnt_win(%k);
         return;
      }
      if (!$bnt_up[%k])                              // his shot arrived after his own end
         say($bnt_who[%k], 0, "<F2>Target destroyed. Points: " @ $bnt_points[%k] @ " of " @ $bnt_list @ ".");
      if ($bnt_points[%k] == $bnt_list - 1)
         say(0, 0, "<F2>" @ $bnt_name[%k] @ " needs one more target.");
      return;
   }
   if ($bnt_target[%v] == %k || $bnt_right[%k, %v])
      return;
   if (getSimTime() - $bnt_hitAt[%v] > $bnt_fresh)
      return;                                        // a hit long ago, and then he gave his vehicle up
   $bnt_points[%k]--;
   say($bnt_who[%k], 0, "<F2>" @ $bnt_name[%v] @ " was not your target: one point off. Points: " @ $bnt_points[%k] @ " of " @ $bnt_list @ ".");
}

// %v is no more: everybody who hunted him gets another target. %k, if not 0, is the player who destroyed him.
function bnt_gone(%v, %k)
{
   $bnt_up[%v] = 0;
   $bnt_downAt[%v] = getSimTime();
   bnt_forget(%v);
   if ($bnt_over)
      return;
   for (%s = $bnt_bots + 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_target[%s] == %v)
      {
         $bnt_target[%s] = 0;
         $bnt_last[%s] = %v;
         if ($bnt_who[%s] > 0 && $bnt_up[%s])        // who is dead himself gets his when he drops in again
         {
            if (%s == %k)
               bnt_give(%s, "Target destroyed. ", true);
            else
               bnt_give(%s, "Your target is gone. ", true);
         }
      }
   }
}

function bnt_win(%k)
{
   $bnt_over = 1;
   echo("bountyLib: won by ", $bnt_name[%k]);
   say(0, 0, "<F2>" @ $bnt_name[%k] @ " has cleared the list and WINS. The next game starts in 10 seconds.");
   schedule("bnt_end(" @ $bnt_serial @ ");", 10);    // CTFstdLib.cs: 10
}

function bnt_end(%serial)
{
   if (!bnt_old(%serial))
      missionEndConditionMet();
}

// ------------------------------------------------------------------------------------------------------------
// Computer pilots
// ------------------------------------------------------------------------------------------------------------

// As many as are missing. Whoever sits in the wait room for long is not counted: the others need somebody to hunt.
// One too many is not taken away: he is not replaced when he is destroyed.
function bnt_fillUp(%serial)
{
   if (bnt_old(%serial) || $bnt_over)
      return;
   %want = $bnt_fill;
   for (%s = $bnt_bots + 1; %s <= $bnt_top; %s++)
   {
      if ($bnt_who[%s] > 0)
      {
         if ($bnt_up[%s] || getSimTime() - $bnt_downAt[%s] < $bnt_away)
            %want--;
      }
   }
   for (%s = 1; %s <= $bnt_bots; %s++)
   {
      if ($bnt_veh[%s] && ($bnt_up[%s] || $bnt_coming[%s]))
         %want--;
   }
   for (%s = 1; %s <= $bnt_bots; %s++)
   {
      if (%want > 0 && !$bnt_veh[%s])
      {
         bnt_makeBot(%s);
         %want--;
      }
   }
}

function bnt_makeBot(%s)
{
   %v = newObject("bnt_bot", Herc, $bnt_type[%s]);
   if (!%v)
      return;
   setTeam(%v, *IDSTR_TEAM_PURPLE);                  // in a deathmatch a colour is no side
   setPilotId(%v, $bnt_pilot[%s]);
   addToSet($bnt_group, %v);
   setHercOwner($bnt_group, $bnt_group);             // Velax: so they should not choose each other as targets
   reDrop(%v);
   %v.bnt_slot = %s;
   $bnt_veh[%s] = %v;
   $bnt_coming[%s] = 1;
   $bnt_last[%s] = 0;
   // an order in the moment a vehicle is made is often lost: he is nobody's target before
   schedule("bnt_botReady(" @ %s @ ", " @ %v @ ", " @ $bnt_serial @ ");", 1);
}

function bnt_botReady(%s, %v, %serial)
{
   if (bnt_old(%serial) || $bnt_veh[%s] != %v || !$bnt_coming[%s])
      return;
   $bnt_coming[%s] = 0;
   $bnt_up[%s] = 1;
   bnt_giveAll();
}

// Ten seconds after his death: the wreck goes, and he comes back if he is still needed.
function bnt_botBack(%s, %wreck, %serial)
{
   if (bnt_old(%serial) || $bnt_veh[%s] != %wreck || $bnt_up[%s])
      return;
   if (isObject(%wreck))
   {
      if (%wreck.bnt_slot == %s)
         deleteObject(%wreck);                       // it is still his: the number of a deleted one is given out again
   }
   $bnt_veh[%s] = 0;
   bnt_fillUp(%serial);
}
