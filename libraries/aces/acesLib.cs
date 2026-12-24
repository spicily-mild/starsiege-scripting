// FILENAME: acesLib.cs
//
// Named computer pilots ("aces") who fight on your map, whose kills are kept from map to map and over a restart of the
// server, and a kill board that ranks them together with the players. Unnamed computer pilots fill the rest.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; 2026-12-24: a comment
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). README.md has it step by step.
//   1. Put this file beside the map and write  exec("acesLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. In onMissionStart():      ace_start("");        they roam the map and look for a fight
//                          or    ace_start("MissionGroup/posts");   they guard the markers of that group. Team play
//                                only: in deathmatch the guards of one post would shoot each other
//   4. In onMissionEnd():        ace_stop();
//   5. Last line of your copy of the stock library's
//         vehicle::onAdd(%this)                        ace_onAdd(%this);
//         vehicle::onDestroyed(%destroyed, %destroyer) ace_onDestroyed(%destroyed, %destroyer);
//         vehicle::onScan(%this, %object, %string)     ace_onScan(%this, %object);
//         structure::onScan(%this, %object, %string)   ace_onScan(%this, %object);    // if you like
//   6. If you like, put  ace_info()  into the text of setGameInfo() in onMissionLoad(): the list of all aces.
//   Whole maps that use it: DM_Aces.cs, TDM_AceGuards.cs.
//
// GOOD TO KNOW
//   * The kills are in the file multiplayer\acesBoard.cs in the game folder. The library makes it. Delete it while the
//     server is off, and all begins anew. It is read once, when the server first needs it: after that the numbers stay
//     in memory, so a file written in this run never has to be found (retail 1.000 could not).
//   * An ace has one vehicle a map. Each makes one Pilot block and one setPilotId(), because every setPilotId() keeps
//     about 2.6 KB of the server's memory until it is restarted. The unnamed fly the game's pilot 0 without that call.
//   * With nobody on the server nothing is counted, and nothing new is made.
//
// WHOSE WORK THIS IS
//   The idea: the kill board and the aces of Dynamix's Red Baron II, the list of captains of its Aces of the Deep.
//   Drake: a Pilot block made with eval() (duelStdLib.cs). StarsiegeAssault.cs, Nightfall's arenas: a best list kept
//   with export(). ~BoP~Crow: isFile() before the exec() of a saved list (BoPstdlib.cs). Dynamix: the five steps of skill
//   (missionStdLib.cs, "the default pilots").
//   Proposals, in no script we have: that aces keep records, gain and lose skill, stay away for some maps; the choice
//   of a place to go to.
//
// WHAT IS NOT KNOWN
//   * How strong the five steps are against your players, and how well computer pilots find their way on a given map.
//   * Whether the name of an ace shows on a player's HUD before that player has scanned it: by reports, only after.

$ace_serial++;                  // a new number at every load: what an older mission still had running stops itself
$ace_on = false;

// ---- settings: change them AFTER the exec ----
$ace_total = 8;                 // computer vehicles on the field with nobody there ...
$ace_perPlayer = -1;            // ... and how many more (less: -1) for each player: 6 with two players, 2 with six
$ace_wait = 20;                 // seconds until a destroyed one is replaced
$ace_perMap = 4;                // so many aces come during one map ...
$ace_every = 240;               // ... one at the start, then at least so many seconds apart, each in the place of a destroyed one
$ace_away = 2;                  // a destroyed ace stays away for so many of the next maps that are played
$ace_stepKills = 5;             // so many kills raise an ace one step of skill, a loss takes one step (1 to 5)
$ace_side = *IDSTR_TEAM_PURPLE; // their side in team play

// The aces: the name (plain letters: no " or \, no accents) and the number of a Herc. 8 to 16. A changed name starts at 0 kills.
// Use the same names in all your maps: change them here, not in one map.
$ace_count = 12;
$ace_name[1] = "Kestrel";       $ace_herc[1] = 4;      // Talon
$ace_name[2] = "Old Iron";      $ace_herc[2] = 1;      // Apocalypse
$ace_name[3] = "Vesper";        $ace_herc[3] = 3;      // Gorgon
$ace_name[4] = "Magpie";        $ace_herc[4] = 30;     // Emancipator
$ace_name[5] = "Cinder";        $ace_herc[5] = 5;      // Basilisk
$ace_name[6] = "Halfmoon";      $ace_herc[6] = 2;      // Minotaur
$ace_name[7] = "Bramble";       $ace_herc[7] = 33;     // Olympian
$ace_name[8] = "Sexton";        $ace_herc[8] = 10;     // Knight's Apocalypse
$ace_name[9] = "Juniper";       $ace_herc[9] = 13;     // Knight's Talon
$ace_name[10] = "Flint";        $ace_herc[10] = 11;    // Knight's Minotaur
$ace_name[11] = "Tumbler";      $ace_herc[11] = 12;    // Knight's Gorgon
$ace_name[12] = "Rook";         $ace_herc[12] = 14;    // Knight's Basilisk

// ---- numbers of the library itself ----
$ace_file = "multiplayer\\acesBoard.cs";
$ace_first = 2;                 // the step a new ace starts with
$ace_pilot = 70;                // the aces' pilot ids are 71 and up: far from the 28 and up that maps use
$ace_most = 12;                 // never more computer vehicles than this ...
$ace_least = 2;                 // ... and never fewer
$ace_look = 5;                  // seconds between two looks at who is missing and who stands idle
$ace_goal = 45;                 // seconds after which one who has met nobody is sent to another place
$ace_clearAt = 20;              // seconds until a wreck is taken away
$ace_near = 300;                // nobody is put at a post with a player nearer than this
$ace_atOnce = 7;                // roaming: no more are made in one look. A map has few drop points, and two on one get stuck

// the unnamed: Goad, Shepherd, Seeker, Adjudicator, in turn
$ace_plain[0] = 21;   $ace_plain[1] = 22;   $ace_plain[2] = 20;   $ace_plain[3] = 23;

// The five steps are Dynamix's own five pilots, ids 16, 0, 19, 21 and 23 of missionStdLib.cs, number by number.
$ace_skill[1] = "skill = 0.2; accuracy = 0.2; aggressiveness = 0.8; activateDist = 400.0; deactivateBuff = 200.0; targetFreq = 2.0; trackFreq = 2.3; fireFreq = 2.0; LOSFreq = 1.2; orderFreq = 8.0;";
$ace_skill[2] = "skill = 0.4; accuracy = 0.4; aggressiveness = 0.8; activateDist = 400.0; deactivateBuff = 200.0; targetFreq = 1.8; trackFreq = 2.0; fireFreq = 1.5; LOSFreq = 2.0; orderFreq = 7.0;";
$ace_skill[3] = "skill = 0.6; accuracy = 0.6; aggressiveness = 0.8; activateDist = 400.0; deactivateBuff = 200.0; targetFreq = 1.6; trackFreq = 1.2; fireFreq = 1.0; LOSFreq = 0.8; orderFreq = 6.0;";
$ace_skill[4] = "skill = 0.8; accuracy = 0.8; aggressiveness = 0.8; activateDist = 400.0; deactivateBuff = 200.0; targetFreq = 1.4; trackFreq = 1.0; fireFreq = 0.5; LOSFreq = 0.6; orderFreq = 5.0;";
$ace_skill[5] = "skill = 1.0; accuracy = 1.0; aggressiveness = 0.8; activateDist = 400.0; deactivateBuff = 200.0; targetFreq = 1.2; trackFreq = 0.4; fireFreq = 0.2; LOSFreq = 0.4; orderFreq = 4.0;";

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart(). %posts: "" or the path (or id) of a group of markers.
function ace_start(%posts)
{
   ace_load();

   $ace_map = $server::MissionFileName;              // stock loadMission() sets it at every load
   $ace_group = newObject("ace_group", SimGroup);
   addToSet("MissionGroup", $ace_group);             // the next mission load deletes it with all that is in it
   for (%s = 1; %s <= $ace_most; %s++)
   {
      $ace_veh[%s] = 0;
      $ace_due[%s] = 0;
      $ace_tried[%s] = 0;
   }
   ace_readPosts(%posts);
   if ($ace_posts > 0 && $server::TeamPlay != true)
      echo("acesLib: guards at posts want $server::TeamPlay = true; without it they shoot each other.");

   // a map counts when somebody plays it: one map less to stay away
   $ace_rec_maps++;
   for (%i = 1; %i <= $ace_count; %i++)
   {
      $ace_now[%i] = 0;                              // kills on this map
      if ($ace_rec_away[%i] > 0)
         $ace_rec_away[%i]--;
   }
   ace_chooseToday();
   ace_save();

   $ace_called = 0;
   $ace_next = 0;
   $ace_run = 0;
   $ace_on = true;
   if ($ace_posts > 0)                               // markers made in this moment can be read a second later
      schedule("ace_watch(" @ $ace_serial @ ");", 1);
   else
      ace_watch($ace_serial);
}

// From onMissionEnd().
function ace_stop()
{
   if ($ace_on)
      ace_save();
   $ace_on = false;
   $ace_serial++;                                    // on a hosted game scheduled text goes on into the next mission
}

// Is a scheduled text left over from an earlier mission? A host can also change the map with loadMission() in the console.
// Then onMissionEnd() is not called, and a map without this library raises no $ace_serial: the map's name tells it.
function ace_isOld(%serial)
{
   if (%serial != $ace_serial)
      return true;
   if ($server::MissionFileName == $ace_map)
      return false;
   ace_stop();
   return true;
}

// At the end of vehicle::onAdd(): each player is told once a map who may come.
function ace_onAdd(%this)
{
   %player = playerManager::vehicleIdToPlayerNum(%this);
   if (!%player || !$ace_on || %player.ace_told == $ace_serial)
      return;
   %player.ace_told = $ace_serial;
   %who = "nobody, they are all away";
   for (%n = 1; %n <= $ace_todayN; %n++)
   {
      %name = $ace_name[$ace_today[%n]];
      if (%n == 1)
         %who = %name;
      else
         %who = %who @ ", " @ %name;
   }
   say(%player, 0, "<F2>Aces on this map:<F0> " @ %who @ ". Scan any vehicle to see the kill board.");
}

// At the end of vehicle::onDestroyed().
function ace_onDestroyed(%destroyed, %destroyer)
{
   if (!$ace_on || %destroyed.ace_dead)
      return;
   %destroyed.ace_dead = 1;
   %counts = playerManager::getPlayerCount();        // 0: they fight on, but nothing is written down

   if (%destroyer > 0 && %destroyer != %destroyed && %counts > 0)      // -1 after a damageArea()
   {
      if (isObject(%destroyer))
      {
         %by = %destroyer.ace_no;
         if (%by)
         {
            if ($server::TeamPlay != true || getTeam(%destroyed) != getTeam(%destroyer))
               ace_credit(%by);
         }
      }
   }

   %slot = %destroyed.ace_slot;
   if (!%slot)
      return;                                        // a player's vehicle, or one of the map's own
   if ($ace_veh[%slot] == %destroyed)
   {
      $ace_veh[%slot] = 0;
      $ace_due[%slot] = getSimTime() + $ace_wait;
   }
   schedule("ace_clear(" @ %destroyed @ ", " @ %destroyed.ace_run @ ", " @ $ace_serial @ ");", $ace_clearAt);

   %i = %destroyed.ace_no;
   if (%i && %counts > 0)
   {
      $ace_rec_lost[%i]++;
      $ace_rec_run[%i] = 0;
      if ($ace_rec_step[%i] > 1)
         $ace_rec_step[%i]--;
      $ace_rec_away[%i] = $ace_away + 1;             // the start of the next map takes one off already
      ace_save();
      say(0, 0, "<F2>Ace down: " @ $ace_name[%i] @ ", " @ ace_kills($ace_rec_kills[%i]) @ " in all.<F0> " @ ace_awayText());
   }
}

// At the end of vehicle::onScan() and, if you like, structure::onScan().
function ace_onScan(%scanned, %scanner)
{
   %player = playerManager::vehicleIdToPlayerNum(%scanner);
   if (!%player || !$ace_on)
      return;
   %now = getSimTime();
   if (%player.ace_asked && %now >= %player.ace_asked && %now - %player.ace_asked < 5)
      return;                                        // the clock goes back to 0 at a mission load
   %player.ace_asked = %now;

   %i = %scanned.ace_no;
   if (%i)
      say(%player, 0, "<F2>" @ $ace_name[%i] @ ":<F0> " @ ace_kills($ace_rec_kills[%i]) @ " in all, losses " @ $ace_rec_lost[%i] @ ", skill " @ $ace_rec_step[%i] @ " of 5.");

   // this map: the players' kills are those of the scoreboard; an ace's are counted by the same rule
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%k = 0; %k < %count; %k++)
   {
      %p = playerManager::getPlayerNum(%k);
      %n++;
      $ace_rName[%n] = getName(%p);
      $ace_rKills[%n] = getKills(%p);
      if (%p == %player)
         %me = %n;
   }
   for (%k = 1; %k <= $ace_called; %k++)
   {
      %i = $ace_today[%k];
      %n++;
      $ace_rName[%n] = $ace_name[%i];
      $ace_rKills[%n] = $ace_now[%i];
   }
   say(%player, 0, "<F2>Kills on this map:<F0> " @ ace_rank(%n, 6, %me, "  "));
   say(%player, 0, "<F2>Aces, all maps:<F0> " @ ace_rank(ace_listAll(false), 6, 0, "  "));
}

// For setGameInfo() in onMissionLoad(): all aces, one on a line.
function ace_info()
{
   ace_load();
   return "<F2>THE ACES, kills on all maps:<F0>\n" @ ace_rank(ace_listAll(true), $ace_count, 0, "\n");
}

// ------------------------------------------------------------------------------------------------------------
// The record: $ace_rec_...[1] to [16], kept in the file
// ------------------------------------------------------------------------------------------------------------

function ace_load()
{
   if ($ace_loaded != "yes")                         // once for as long as the server program runs
   {
      $ace_loaded = "yes";
      $ace_keep = true;
      if (isFile($ace_file))
      {
         exec($ace_file);
         if ($ace_rec_maps == "" || !ace_isWhole())
         {
            $ace_keep = false;                       // rather nothing kept today than an old record written over
            echo("acesLib: ", $ace_file, " is there and cannot be read, or not all of it. Nothing is saved until the server is started again.");
         }
      }
   }
   if ($ace_count > 16)
      $ace_count = 16;
   for (%i = 1; %i <= $ace_count; %i++)
   {
      if (strlen($ace_name[%i]) == 0)                // a number in $ace_count larger than the list of names
      {
         echo("acesLib: ace ", %i, " has no name. There are ", %i - 1, " aces.");
         $ace_count = %i - 1;
         return;
      }
      if ($ace_rec_name[%i] @ " " != $ace_name[%i] @ " ")
      {
         $ace_rec_name[%i] = $ace_name[%i];
         $ace_rec_kills[%i] = 0;
         $ace_rec_lost[%i] = 0;
         $ace_rec_run[%i] = 0;                       // kills since the last change of step
         $ace_rec_step[%i] = $ace_first;
         $ace_rec_away[%i] = 0;                      // maps still to stay away
      }
      if ($ace_rec_step[%i] < 1)                     // a file changed by hand
         $ace_rec_step[%i] = 1;
      if ($ace_rec_step[%i] > 5)
         $ace_rec_step[%i] = 5;
   }
}

// A line that was lost or cannot be read (a letter like an o with two dots does it) takes the ones after it along:
// then an ace has some of his six values and not the others.
function ace_isWhole()
{
   for (%i = 1; %i <= 16; %i++)
   {
      %n = 0;
      if (strlen($ace_rec_name[%i]) > 0)
         %n++;
      if (strlen($ace_rec_kills[%i]) > 0)
         %n++;
      if (strlen($ace_rec_lost[%i]) > 0)
         %n++;
      if (strlen($ace_rec_run[%i]) > 0)
         %n++;
      if (strlen($ace_rec_step[%i]) > 0)
         %n++;
      if (strlen($ace_rec_away[%i]) > 0)
         %n++;
      if (%n > 0 && %n < 6)
         return false;
   }
   return true;
}

function ace_save()
{
   if ($ace_keep)
      export("$ace_rec*", $ace_file);
}

function ace_credit(%i)
{
   $ace_now[%i]++;
   $ace_rec_kills[%i]++;
   $ace_rec_run[%i]++;
   if ($ace_rec_run[%i] >= $ace_stepKills)
   {
      $ace_rec_run[%i] = 0;
      if ($ace_rec_step[%i] < 5)
         $ace_rec_step[%i]++;                        // felt from the next map on, with the next vehicle
   }
}

// ------------------------------------------------------------------------------------------------------------
// The board
// ------------------------------------------------------------------------------------------------------------

function ace_kills(%n)
{
   if (%n == 1)
      return "1 kill";
   return %n @ " kills";
}

// Also for the text of setGameInfo().
function ace_awayText()
{
   if ($ace_away < 1)
      return "Back on the next map.";
   if ($ace_away == 1)
      return "Away for the next map.";
   return "Away for the next " @ $ace_away @ " maps.";
}

function ace_listAll(%long)
{
   for (%i = 1; %i <= $ace_count; %i++)
   {
      $ace_rName[%i] = $ace_name[%i];
      if (%long && $ace_rec_away[%i] > 1)            // 1: back on the map that is about to start
         $ace_rName[%i] = $ace_name[%i] @ " (away)";
      $ace_rKills[%i] = $ace_rec_kills[%i];
   }
   return $ace_count;
}

// The first %show of $ace_rName, $ace_rKills [1] to [%n] as text, with %me (0: nobody) added if he is not among them.
function ace_rank(%n, %show, %me, %between)
{
   %text = "";
   for (%k = 1; %k <= %n; %k++)
      $ace_rDone[%k] = 0;
   for (%place = 1; %place <= %n; %place++)
   {
      %best = 0;
      for (%k = 1; %k <= %n; %k++)
      {
         if (!$ace_rDone[%k])                        // it has no place yet
         {
            if (%best == 0)
               %best = %k;
            else if ($ace_rKills[%k] > $ace_rKills[%best])
               %best = %k;
         }
      }
      if (%place <= %show || %best == %me)
      {
         if (%place > 1)
            %text = %text @ %between;
         %text = %text @ %place @ ". " @ $ace_rName[%best] @ " " @ $ace_rKills[%best];
      }
      $ace_rDone[%best] = 1;
      if (%place >= %show && (!%me || $ace_rDone[%me]))
         return %text;
   }
   return %text;
}

// ------------------------------------------------------------------------------------------------------------
// Who comes
// ------------------------------------------------------------------------------------------------------------

// $ace_today[1] to [$ace_todayN]: aces that are not away, drawn by lot, each with a Pilot block of his present step.
// The blocks are gone at the next mission load (stock loadMission()), so the numbers can be used again.
function ace_chooseToday()
{
   %free = 0;
   for (%i = 1; %i <= $ace_count; %i++)
   {
      if (!$ace_rec_away[%i])
      {
         %free++;
         $ace_hat[%free] = %i;
      }
   }
   $ace_todayN = 0;
   while (%free > 0 && $ace_todayN < $ace_perMap)
   {
      %k = randomInt(1, %free);
      %i = $ace_hat[%k];
      $ace_hat[%k] = $ace_hat[%free];
      %free--;
      $ace_todayN++;
      $ace_today[$ace_todayN] = %i;
      eval("Pilot ace_Pilot" @ %i @ " { id = " @ ($ace_pilot + %i) @ "; name = \"" @ $ace_name[%i] @ "\"; " @ $ace_skill[$ace_rec_step[%i]] @ " };");
   }
}

// One timer for the whole library: no event tells that a player has come to an empty server, that a vehicle was
// deleted, or that a computer pilot stands idle.
function ace_watch(%serial)
{
   if (ace_isOld(%serial))
      return;
   if ($ace_look < 1)                                // 0 seconds would hang the game
      $ace_look = 1;
   schedule("ace_watch(" @ %serial @ ");", $ace_look);

   %players = playerManager::getPlayerCount();
   if (%players < 1)
      return;
   %want = $ace_total + $ace_perPlayer * %players;
   if (%want < $ace_least)
      %want = $ace_least;
   if (%want > $ace_most)
      %want = $ace_most;
   %now = getSimTime();
   %made = 0;
   for (%s = 1; %s <= $ace_most; %s++)
   {
      if ($ace_veh[%s])
      {
         if (ace_isAlive($ace_veh[%s], %s))
            ace_idle($ace_veh[%s], %now);
         else
         {
            $ace_veh[%s] = 0;                        // deleted by something else
            $ace_due[%s] = %now + $ace_wait;
         }
      }
      else if (%s <= %want && %now >= $ace_due[%s] && ($ace_posts > 0 || %made < $ace_atOnce))
      {
         %made++;
         ace_make(%s, %now);
      }
   }
}

function ace_isAlive(%v, %slot)
{
   if (!isObject(%v))
      return false;
   if (%v.ace_slot != %slot)                         // the number of a deleted vehicle is given out again
      return false;
   return !isGroupDestroyed(%v);
}

function ace_make(%slot, %now)
{
   if ($ace_posts > 0)
   {
      if (!ace_findPost(%slot))
      {
         $ace_tried[%slot]++;                        // players stand at every post: the next look tries again
         return;
      }
   }

   %i = 0;
   if ($ace_called < $ace_todayN && %now >= $ace_next)
   {
      $ace_called++;
      %i = $ace_today[$ace_called];
      $ace_next = %now + $ace_every;
   }
   %k = %slot % 4;
   %type = $ace_plain[%k];
   if (%i)
      %type = $ace_herc[%i];
   if (!%type)
      %type = 33;                                    // a name with no Herc: an Olympian
   %v = newObject("ace_vehicle", Herc, %type);
   if (!%v)
      return;
   setTeam(%v, $ace_side);                           // in deathmatch the colour means nothing
   if (%i)
      setPilotId(%v, $ace_pilot + %i);               // the unnamed fly pilot 0, which every new vehicle has
   addToSet($ace_group, %v);
   $ace_run++;
   %v.ace_run = $ace_run;
   %v.ace_slot = %slot;
   %v.ace_no = %i;
   $ace_veh[%slot] = %v;
   $ace_tried[%slot] = 0;
   if ($ace_posts > 0)
   {
      %v.ace_homeX = $ace_x;                         // leashLib.cs reads these two
      %v.ace_homeY = $ace_y;
      setPosition(%v, $ace_x, $ace_y, getTerrainHeight($ace_x, $ace_y) + 5);
   }
   else
      reDrop(%v);

   // an order in the moment a vehicle is made is often lost
   schedule("ace_go(" @ %v @ ", " @ %slot @ ", " @ $ace_run @ ", " @ $ace_serial @ ");", 1);
   if (%i)
      say(0, 0, "<F2>Ace on the field: " @ $ace_name[%i] @ ".<F0> " @ ace_kills($ace_rec_kills[%i]) @ " in all.");
}

function ace_go(%v, %slot, %run, %serial)
{
   if (ace_isOld(%serial) || !ace_isAlive(%v, %slot))
      return;
   if (%v.ace_run != %run)
      return;
   if ($ace_posts > 0)
      order(%v, Guard, %v.ace_homeX, %v.ace_homeY, getTerrainHeight(%v.ace_homeX, %v.ace_homeY));
   else
   {
      order(%v, Speed, high);                        // the ways on a deathmatch map are long
      ace_sendOut(%v);
   }
}

function ace_clear(%v, %run, %serial)
{
   if (ace_isOld(%serial) || !isObject(%v))
      return;
   if (%v.ace_run == %run)
      deleteObject(%v);
}

// ------------------------------------------------------------------------------------------------------------
// Where they go
// ------------------------------------------------------------------------------------------------------------

// Without posts: who has no enemy is sent, now and then, to where somebody else is. So nobody can hide, stand switched
// off or wait far away for long, and those who met nobody (or got stuck) do not stand there for ever.
function ace_idle(%v, %now)
{
   if ($ace_posts > 0 || !%v.ace_goalAt || %now - %v.ace_goalAt < $ace_goal)
      return;
   %t = getTargetId(%v);
   if (%t)
   {
      if (isObject(%t) && !isGroupDestroyed(%t))
         return;                                     // it is busy
   }
   ace_sendOut(%v);
}

function ace_sendOut(%v)
{
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%k = 0; %k < %count; %k++)
   {
      %p = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%k));
      if (%p)                                        // none: he is in the vehicle bay
      {
         if (isObject(%p) && !isGroupDestroyed(%p) && ($server::TeamPlay != true || getTeam(%p) != getTeam(%v)))
         {
            %n++;
            $ace_who[%n] = %p;
         }
      }
   }
   if ($server::TeamPlay != true)                    // everybody's enemy: the other computer vehicles too
   {
      for (%s = 1; %s <= $ace_most; %s++)
      {
         if ($ace_veh[%s] && $ace_veh[%s] != %v)
         {
            if (ace_isAlive($ace_veh[%s], %s))
            {
               %n++;
               $ace_who[%n] = $ace_veh[%s];
            }
         }
      }
   }
   %v.ace_goalAt = getSimTime();
   if (%n < 1)
      return;
   %k = randomInt(1, %n);
   %x = getPosition($ace_who[%k], x);
   %y = getPosition($ace_who[%k], y);
   order(%v, Clear);                                 // without it the old goals are kept under the new one
   order(%v, Guard, %x, %y, getTerrainHeight(%x, %y));
}

// The markers of the group into $ace_postX, $ace_postY [0] and up.
function ace_readPosts(%posts)
{
   $ace_posts = 0;
   if (%posts == "")
      return;
   %g = getObjectId(%posts);
   if (%g == "" || !isObject(%g))
   {
      echo("acesLib: no such group of posts: ", %posts, ". They roam the map.");
      return;
   }
   %walk = 0;
   %o = getNextObject(%g, 0);
   while (%o != 0 && %walk < 32)                     // a walk is bounded: one that never ended has hung a server
   {
      $ace_post[$ace_posts] = %o;                    // read when it is used: a marker just made still reads 0 0
      $ace_posts++;
      %walk++;
      %o = getNextObject(%g, %o);
   }
   if ($ace_posts < 1)
      echo("acesLib: no marker in ", %posts, ". They roam the map.");
}

// $ace_x, $ace_y: a free place round a post. The slots go round the posts in turn. A post with a player near it is
// passed over, so that nobody waits there for easy kills; when all are, for a minute at most.
function ace_findPost(%slot)
{
   for (%t = 0; %t < $ace_posts; %t++)
   {
      %k = (%slot + %t) % $ace_posts;
      if (isObject($ace_post[%k]))                   // one that is gone would read 0 0
      {
         %x = getPosition($ace_post[%k], x);
         %y = getPosition($ace_post[%k], y);
         if ($ace_tried[%slot] >= 12 || !ace_playerNear(%x, %y))
            return ace_findSpot(%x, %y);
      }
   }
   return false;
}

// A square, not a circle: the square of a long distance is kept as text like 1.23456e+06.
function ace_playerNear(%x, %y)
{
   %count = playerManager::getPlayerCount();
   for (%k = 0; %k < %count; %k++)
   {
      %p = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%k));
      if (%p)
      {
         if (isObject(%p) && !isGroupDestroyed(%p))
         {
            %dx = getPosition(%p, x) - %x;
            %dy = getPosition(%p, y) - %y;
            if (%dx < $ace_near && %dx > -$ace_near && %dy < $ace_near && %dy > -$ace_near)
               return true;
         }
      }
   }
   return false;
}

function ace_findSpot(%x, %y)
{
   for (%t = 0; %t < 12; %t++)
   {
      $ace_x = %x + randomInt(-60, 60);
      $ace_y = %y + randomInt(-60, 60);
      %free = getTerrainHeight($ace_x, $ace_y) > -900;       // -999: off the map
      for (%s = 1; %s <= $ace_most; %s++)
      {
         if ($ace_veh[%s])
         {
            if (isObject($ace_veh[%s]))
            {
               %dx = $ace_veh[%s].ace_homeX - $ace_x;
               %dy = $ace_veh[%s].ace_homeY - $ace_y;
               if (%dx < 25 && %dx > -25 && %dy < 25 && %dy > -25)
                  %free = false;                     // another one's place
            }
         }
      }
      if (%free)
         return true;
   }
   return false;                                     // the next look tries again
}
