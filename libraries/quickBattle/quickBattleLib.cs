// FILENAME: quickBattleLib.cs
//
// Quick battle: waves of computer vehicles attack the players of one team, on a stock map as it is. One player alone or
// eight together. Each wave comes from other places than the one before. The difficulty is shown in percent.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; an emptied server, waves ended by time: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). README.md has it step by step.
//   1. Put this file beside the map and write  exec("quickBattleLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. As the last line of onMissionStart():   qbt_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);
//      The first is the players' team, the second the enemies'.
//   4. As the last line of your copy of DMstdLib.cs's whole vehicle::onDestroyed():
//         qbt_onDestroyed(%destroyed, %destroyer);
//   5. In onMissionEnd():   qbt_stop();
//   6. For the points on the score board, two functions of the map's own:
//         function getPlayerScore(%a) { return qbt_getPoints(%a); }
//         function getTeamScore(%a) { return qbt_getTeamPoints(%a); }
//   A whole map that does all this: TDM_QuickBattle.cs.
//
// WHAT IT NEEDS
//   * Team play, and only the players' team open to them. In deathmatch it does not start and says so.
//   * A map with drop points for more than one team: every stock DM_ and CTF_ map has them.
//
// HOW IT GOES
//   * The first vehicle that drops in starts the pause before the first wave. A wave ends when its last vehicle is
//     destroyed, at the latest after $qbt_longest seconds: then those that are left destroy themselves, for no points.
//     So nobody can hold up the battle. While nobody has a vehicle, no new wave begins. When all have left the
//     server, the next to come starts a new battle at wave 1: a dedicated server begins the map anew, or the next one of
//     its list, because the time limit of a map runs on while the server is empty.
//   * A wave has $qbt_enemies vehicles for each player who has a vehicle at that moment.
//   * An enemy destroyed gives the player who did it as many points as the difficulty has percent. Each enemy counts
//     once, and the number of waves is fixed.
//   * After the last wave comes the result, and 20 seconds later the next map (a hosted game: this one again).
//
// WHERE THE ENEMIES STAND: on the map's own drop points. Its makers chose them for vehicles, so nobody should stand in a
//   building or under the ground. Left out are those close to the players' own, and those high above the ground (on a
//   roof). Of the rest it draws places at least $qbt_near metres from every player. On a map too small for that it takes
//   the farthest there is.
//
// WHOSE WORK THIS IS
//   The ideas: Aces of the Deep and EarthSiege (one screen for a quick mission, the difficulty in percent), EarthSiege 2
//   (never in the same place twice). Nothing was copied from them.
//   Dynamix: the pilots (missionStdLib.cs). Orogogus, [OF] Pincushion and Dolf Kooz: waves with a cap on their number,
//   and the end of vehicles that are stuck (Overrun, OVStdLib.cs). Dolf Kooz and Slade: places drawn at random within a
//   shortest and a longest distance (findSquadDropPoint()). Rock: the repair in eight steps (RocksServerAdmin.cs).
//   Proposals, in no script we know: waves on the map's drop points, a vehicle that is stuck put on another place, the
//   difficulty in percent, the points taken from it.
//
// WHAT IS NOT KNOWN
//   * How hard a wave really is. The weights in qbt_difficulty() are our own guess: change them when you have played.
//   * How long computer vehicles need for the way. They plan none: behind a steep hill or a big building they can get
//     stuck. After 30 seconds without a step, far from their target, they are put on another place.
//   * Whether a helper keeps up with a player.

$qbt_serial++;                  // a new number at every load: what an older mission still had running stops itself
$qbt_state = "";                // "" not started, "pause", "wave", "over"

// ---- settings: change them AFTER the exec ----
$qbt_enemies = 2;               // enemies in a wave for each player, 0.5 to 6. "One against all": 4 or more
$qbt_vehicles = "rising";       // "light", "heavy" or "rising": the first waves light, the last ones heavy
$qbt_skill = 2;                 // the enemies' pilots, 1 weak, 2 average, 3 good, 4 excellent, 5 elite
$qbt_helpers = 0;               // computer vehicles on the players' side, 0 to 4. Lost ones come back with the next wave
$qbt_pause = 30;                // seconds between two waves, 10 to 180
$qbt_ammo = "full";             // "full": who has a vehicle is repaired and rearmed after each wave
                                // "limited": nobody is, and the coloured pads of the map give no ammunition
$qbt_waves = 8;                 // waves in a battle, 1 to 30

// ---- numbers of the library itself ----
$qbt_most = 12;                 // chosen here: enemies at once, at most (24 is the limit). From about 30 computer vehicles
                                // on, servers become too slow to play on
$qbt_longest = 300;             // chosen here: seconds until a wave ends by itself
$qbt_near = 400;                // chosen here: metres between a new enemy and the nearest player, at least
$qbt_far = 1500;                // chosen here: farther places only when no nearer one is left
$qbt_group = 4;                 // chosen here: so many enemies come from one side, the next ones from another
$qbt_home = 250;                // chosen here: metres round the players' drop points that stay free
$qbt_high = 10;                 // chosen here: a drop point higher than this above the ground stands on something
$qbt_every = 5;                 // seconds between two looks at the enemies

// the enemies' vehicles, from light to heavy. All must be Hercs: another number can end the server
$qbt_type[1] = 20;              // Seeker
$qbt_type[2] = 21;              // Goad
$qbt_type[3] = 22;              // Shepherd
$qbt_type[4] = 23;              // Adjudicator
$qbt_type[5] = 24;              // Executioner
$qbt_helper = 2;                // the helpers' vehicle: Minotaur

// Dynamix's pilots, two for each step: the bold one and the careful one (missionStdLib.cs)
$qbt_bold[1] = 16;   $qbt_careful[1] = 17;
$qbt_bold[2] = 0;    $qbt_careful[2] = 18;
$qbt_bold[3] = 19;   $qbt_careful[3] = 20;
$qbt_bold[4] = 21;   $qbt_careful[4] = 22;
$qbt_bold[5] = 23;   $qbt_careful[5] = 24;

// ------------------------------------------------------------------------------------------------------------
// The difficulty
// ------------------------------------------------------------------------------------------------------------

// In percent. THE WEIGHTS ARE OUR OWN CHOICE, nobody has measured them. The five parts can give 100 together.
function qbt_difficulty(%wave, %foes, %players, %helpers)
{
   // how many against how many: 35 for four to one or worse. A helper counts as half a player
   %crowd = (%foes / (%players + %helpers * 0.5)) / 4;
   if (%crowd > 1)
      %crowd = 1;
   %sum = %crowd * 35;

   %sum += $qbt_skill * 5;                   // the pilots: 5 to 25
   %sum += qbt_heaviest(%wave) * 4;          // the vehicles: 8 to 20
   if ($qbt_pause < 60)
      %sum += (60 - $qbt_pause) / 5;         // no time to breathe: up to 10
   if ($qbt_ammo == "limited")
      %sum += 10;
   return floor(%sum + 0.5);
}

// The heaviest vehicle of a wave, a number in $qbt_type: 2 to 5. The wave is drawn from this one and those below it.
function qbt_heaviest(%wave)
{
   if ($qbt_vehicles == "light")
      return 2;
   if ($qbt_vehicles == "heavy")
      return 5;
   if ($qbt_waves < 2)
      return 3;
   return 2 + floor(3 * (%wave - 1) / ($qbt_waves - 1));
}

// How many enemies come for so many players.
function qbt_size(%players)
{
   %n = floor(%players * $qbt_enemies + 0.99);
   return qbt_limit(%n, 1, $qbt_most);
}

function qbt_limit(%x, %low, %high)
{
   if (%x < %low)
      return %low;
   if (%x > %high)
      return %high;
   return %x;
}

function qbt_settings()
{
   $qbt_enemies = qbt_limit($qbt_enemies, 0.5, 6);
   $qbt_skill = floor(qbt_limit($qbt_skill, 1, 5));
   $qbt_helpers = floor(qbt_limit($qbt_helpers, 0, 4));
   $qbt_pause = qbt_limit($qbt_pause, 10, 180);
   $qbt_waves = floor(qbt_limit($qbt_waves, 1, 30));
   $qbt_most = floor(qbt_limit($qbt_most, 1, 24));
   $qbt_longest = qbt_limit($qbt_longest, 60, 3600);
   $qbt_near = qbt_limit($qbt_near, 100, 100000);
   $qbt_every = qbt_limit($qbt_every, 1, 30);        // 0 would hang the game
   if ($qbt_vehicles != "light" && $qbt_vehicles != "heavy")
      $qbt_vehicles = "rising";
   if ($qbt_ammo != "limited")
      $qbt_ammo = "full";
}

// The text for setGameInfo() in the map's onMissionLoad().
function qbt_info()
{
   qbt_settings();
   %first = qbt_difficulty(1, qbt_size(1), 1, $qbt_helpers);
   %last = qbt_difficulty($qbt_waves, qbt_size(1), 1, $qbt_helpers);
   %text = "<F2>GAME TYPE:<F0>  Quick battle, all players against " @ $qbt_waves @ " waves\n\n";
   %text = %text @ "<F2>DIFFICULTY:<F0>  " @ %first @ "% in the first wave, " @ %last @ "% in the last (one player)\n\n";
   %text = %text @ "More players, more enemies: " @ $qbt_enemies @ " for each, " @ $qbt_most @ " at most.\n";
   %text = %text @ "Each enemy you destroy gives as many points as the wave's difficulty.\n";
   if ($qbt_ammo == "limited")
      %text = %text @ "Ammunition is limited: there is none between the waves.";
   else
      %text = %text @ "After each wave your vehicle is repaired and rearmed.";
   return %text;
}

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart(), as its last line. The two teams as *IDSTR_TEAM_BLUE and so on.
function qbt_start(%side, %foe)
{
   $qbt_state = "";
   if ($server::TeamPlay != true)
   {
      echo("quickBattleLib: no team play, so no battle. Set $server::TeamPlay = true; in the server file.");
      say(0, 0, "<F2>Quick battle needs a server with team play.");
      return;
   }
   if (!qbt_isTeam(%side) || !qbt_isTeam(%foe) || %side == %foe)
   {
      echo("quickBattleLib: qbt_start() needs two different teams, as *IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED. No battle");
      say(0, 0, "<F2>No quick battle: the map's script names the teams wrongly.");
      return;
   }
   qbt_settings();
   $qbt_side = %side;
   $qbt_foe = %foe;
   $qbt_map = $server::MissionFileName;              // stock loadMission() sets it at every load
   qbt_places(qbt_groupOf(%side));
   if ($qbt_places < 1)
   {
      echo("quickBattleLib: no place for the enemies on this map, so no battle");
      return;
   }
   echo("quickBattleLib: places for the enemies: ", $qbt_places);

   for (%i = 1; %i <= $qbt_most; %i++)
      $qbt_enemy[%i] = 0;
   for (%i = 1; %i <= 4; %i++)
      $qbt_ally[%i] = 0;
   $qbt_coming = 0;
   qbt_fresh();
   $qbt_vehicleGroup = newObject("qbt_vehicles", SimGroup);
   addToSet("MissionGroup", $qbt_vehicleGroup);      // the next mission load deletes it and all that is in it

   if ($qbt_ammo == "limited")
   {
      // the coloured pads. multiplayerStdLib.cs sets these again when the next map loads it
      $ammoRate = 0;                                 // pads that the map defines itself, as in DM_Cold_Titan_Night.cs
      $yellowAmmoRate = $blueAmmoRate = $redAmmoRate = $purpleAmmoRate = 0;
      $yellowZenAmmoRate = $blueZenAmmoRate = $redZenAmmoRate = $purpleZenAmmoRate = 0;
   }
   qbt_callHelpers();
   qbt_pause();
   schedule("qbt_look(" @ $qbt_serial @ ");", $qbt_every);
}

// The counts of a battle that begins.
function qbt_fresh()
{
   $qbt_empty = 0;
   $qbt_wave = 0;
   $qbt_lost = 0;
   $qbt_beaten = 0;
   $qbt_since = getSimTime();
}

// From onMissionEnd(). In a hosted game text already scheduled goes on into the next mission; this stops ours.
function qbt_stop()
{
   if ($qbt_state != "")
      setHudTimer(0, 0, "", 1);                      // no clock of ours on the next map
   $qbt_serial++;
   $qbt_state = "";
}

// Is a scheduled text left over from an earlier mission? A host can also change the map with loadMission() in the console.
// Then onMissionEnd() is not called: the battle ends here.
function qbt_isOld(%serial)
{
   if (%serial != $qbt_serial)
      return true;
   if ($server::MissionFileName == $qbt_map)
      return false;
   qbt_stop();
   return true;
}

// At the end of the map's vehicle::onDestroyed().
function qbt_onDestroyed(%destroyed, %destroyer)
{
   if ($qbt_state == "")
      return;
   if (%destroyed.qbt_kind == "")
   {
      if (playerManager::vehicleIdToPlayerNum(%destroyed) != 0 && $qbt_state != "over")
         $qbt_lost++;                                // only for the result
      return;
   }
   if (%destroyed.qbt_out)
      return;                                        // told a second time
   %destroyed.qbt_out = 1;
   schedule("qbt_tidy(" @ %destroyed @ ", " @ $qbt_serial @ ");", 15);
   %slot = %destroyed.qbt_slot;
   if (%destroyed.qbt_kind == "helper")
   {
      $qbt_ally[%slot] = 0;
      return;
   }
   $qbt_enemy[%slot] = 0;

   // %destroyer is the vehicle itself, or -1, when nobody did it
   if (!%destroyed.qbt_late && %destroyer > 0 && %destroyer != %destroyed)
   {
      %player = playerManager::vehicleIdToPlayerNum(%destroyer);
      if (%player != 0 && getTeam(%destroyer) == $qbt_side)
      {
         %player.qbt_points = qbt_getPoints(%player) + $qbt_percent;
         %player.qbt_battle = $qbt_serial;
      }
   }
   if (qbt_enemiesLeft() == 0)
      schedule("qbt_waveOver(" @ $qbt_serial @ ", " @ $qbt_wave @ ");", 1);     // after the death message
}

// Points of this battle: those of an older one do not count.
function qbt_getPoints(%player)
{
   if (%player.qbt_battle != $qbt_serial || !%player.qbt_points)
      return "0";
   return %player.qbt_points;
}

// For the team table, which asks with the team's number (1, 2, 4 or 8).
function qbt_getTeamPoints(%bit)
{
   %team = getTeamNameFromTeamId(%bit);
   %sum = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (getTeam(%player) == %team)
         %sum += qbt_getPoints(%player);
   }
   return %sum;
}

// ------------------------------------------------------------------------------------------------------------
// The waves
// ------------------------------------------------------------------------------------------------------------

function qbt_pause()
{
   $qbt_state = "pause";
   setHudTimer($qbt_pause, -1, "Next wave", 1);
   schedule("qbt_begin(" @ $qbt_serial @ ");", $qbt_pause);
}

function qbt_begin(%serial)
{
   if (qbt_isOld(%serial) || $qbt_state != "pause")
      return;
   qbt_findPlayers();
   if ($qbt_players < 1)                             // nobody has a vehicle: wait for the first
   {
      if (playerManager::getPlayerCount() < 1)
         $qbt_empty = 1;                             // all have left the server
      schedule("qbt_begin(" @ $qbt_serial @ ");", 5);
      return;
   }
   if ($qbt_empty)                                   // whoever comes to an empty server gets a battle from wave 1
   {
      qbt_fresh();
      qbt_pause();
      return;
   }
   setHudTimer(0, 0, "", 1);
   qbt_callHelpers();
   $qbt_wave++;
   $qbt_state = "wave";
   $qbt_age = 0;
   $qbt_timeUp = 0;
   qbt_measure();
   %count = qbt_limit(qbt_size($qbt_players), 1, qbt_limit($qbt_free, 1, $qbt_most));     // each on a place of its own
   $qbt_coming = %count;
   $qbt_percent = qbt_difficulty($qbt_wave, %count, $qbt_players, $qbt_helpers);

   // one every half second, so that the game does not stop for a moment
   %together = $qbt_group;
   for (%i = 1; %i <= %count; %i++)
   {
      if (%together >= $qbt_group)
      {
         %first = qbt_draw(0);
         %place = %first;
         %together = 0;
      }
      else
         %place = qbt_draw(%first);
      %together++;
      $qbt_used[%place] = $qbt_wave;
      schedule("qbt_make(" @ %i @ ", " @ %place @ ", " @ $qbt_serial @ ");", %i * 0.5);
   }
   %what = " enemies";
   if (%count == 1)
      %what = " enemy";
   say(0, 0, "<F2>Wave " @ $qbt_wave @ " of " @ $qbt_waves @ ": " @ %count @ %what @ ", difficulty " @ $qbt_percent @ "%");
}

function qbt_make(%slot, %place, %serial)
{
   if (qbt_isOld(%serial) || $qbt_state != "wave")   // "pause": all have left meanwhile
      return;
   $qbt_coming--;
   %top = qbt_heaviest($qbt_wave);
   %low = 1;
   if (%top > 3)
      %low = %top - 2;
   %type = $qbt_type[randomInt(%low, %top)];
   %pilot = $qbt_bold[$qbt_skill];
   if (randomInt(0, 1) == 1)
      %pilot = $qbt_careful[$qbt_skill];

   %v = newObject("qbt_enemy", Herc, %type);
   if (!%v)
      return;
   setTeam(%v, $qbt_foe);
   setPilotId(%v, %pilot);
   addToSet($qbt_vehicleGroup, %v);
   qbt_put(%v, %place);
   %v.qbt_kind = "enemy";
   %v.qbt_slot = %slot;
   $qbt_enemy[%slot] = %v;
   schedule("qbt_send(" @ %slot @ ", " @ $qbt_serial @ ");", 1);     // an order in the moment it is made is often lost
}

// The first order: the wave is shared out, so that every player has somebody to fight.
function qbt_send(%slot, %serial)
{
   if (qbt_isOld(%serial))
      return;
   %v = $qbt_enemy[%slot];
   if (!qbt_alive(%v))
      return;
   %v.qbt_ready = 1;
   qbt_findPlayers();
   if ($qbt_players < 1)
      return;
   %i = %slot;
   while (%i > $qbt_players)
      %i -= $qbt_players;
   order(%v, Attack, $qbt_player[%i]);
}

function qbt_waveOver(%serial, %wave)
{
   if (qbt_isOld(%serial) || $qbt_state != "wave" || $qbt_wave != %wave)
      return;                                        // told already
   %how = " is over.";
   if (!$qbt_timeUp)
   {
      $qbt_beaten++;
      %how = " is beaten.";
   }
   if ($qbt_wave >= $qbt_waves)
   {
      $qbt_state = "over";
      %minutes = floor((getSimTime() - $qbt_since) / 60 + 0.5);
      say(0, 0, "<F2>The battle is over. Waves beaten: " @ $qbt_beaten @ " of " @ $qbt_waves @ ". Minutes: " @ %minutes @ ". Vehicles lost: " @ $qbt_lost @ ". Difficulty at the end: " @ $qbt_percent @ "%");
      setHudTimer(20, -1, "Next battle", 1);
      schedule("qbt_nextMap(" @ $qbt_serial @ ");", 20);
      return;
   }
   if ($qbt_ammo == "full")
   {
      say(0, 0, "<F2>Wave " @ $qbt_wave @ %how @ " Your vehicle is repaired and rearmed.");
      qbt_findPlayers();
      for (%i = 1; %i <= $qbt_players; %i++)
         qbt_refit($qbt_player[%i]);
      for (%i = 1; %i <= 4; %i++)
         qbt_refit($qbt_ally[%i]);
   }
   else
      say(0, 0, "<F2>Wave " @ $qbt_wave @ %how);
   qbt_pause();
}

function qbt_nextMap(%serial)
{
   if (!qbt_isOld(%serial))
      missionEndConditionMet();
}

// Rock's RocksVehicleHeal(): eight repairs a tenth of a second apart, then the ammunition.
function qbt_refit(%v)
{
   if (!qbt_alive(%v))
      return;
   for (%i = 0; %i < 8; %i++)
      schedule("qbt_refitStep(" @ %v @ ", 0, " @ $qbt_serial @ ");", %i * 0.1);
   schedule("qbt_refitStep(" @ %v @ ", 1, " @ $qbt_serial @ ");", 0.8);
}

function qbt_refitStep(%v, %ammo, %serial)
{
   if (qbt_isOld(%serial) || !qbt_alive(%v))
      return;
   if (%ammo == 1)
      reloadObject(%v, 50000);
   else
      healObject(%v, 50000);
}

function qbt_callHelpers()
{
   for (%i = 1; %i <= $qbt_helpers; %i++)
   {
      if (!qbt_alive($qbt_ally[%i]))
      {
         %v = newObject("qbt_helper", Herc, $qbt_helper);
         if (%v)
         {
            setTeam(%v, $qbt_side);
            setPilotId(%v, 20);                      // Dynamix's pilotGoodCautious
            addToSet($qbt_vehicleGroup, %v);
            reDrop(%v);                              // its own team's drop points, one after the other
            %v.qbt_kind = "helper";
            %v.qbt_slot = %i;
            $qbt_ally[%i] = %v;
            schedule("qbt_helperReady(" @ %i @ ", " @ $qbt_serial @ ");", 1);
         }
      }
   }
}

function qbt_helperReady(%slot, %serial)
{
   if (!qbt_isOld(%serial) && qbt_alive($qbt_ally[%slot]))
   {
      %v = $qbt_ally[%slot];
      %v.qbt_ready = 1;
   }
}

// ------------------------------------------------------------------------------------------------------------
// The look at the vehicles. A proposal, and a repeated one because the game tells a script neither that a computer
// vehicle is stuck nor that its target has left.
// ------------------------------------------------------------------------------------------------------------

function qbt_look(%serial)
{
   if (qbt_isOld(%serial) || $qbt_state == "over")
      return;
   schedule("qbt_look(" @ $qbt_serial @ ");", $qbt_every);
   if (playerManager::getPlayerCount() < 1)
   {
      if ($CmdLineServer)
         missionEndConditionMet();                   // a new map, and so the whole time limit for the next who comes
      else
         qbt_allGone();
      return;
   }
   qbt_findPlayers();

   for (%i = 1; %i <= $qbt_helpers; %i++)
   {
      %v = $qbt_ally[%i];
      if (qbt_alive(%v))
         qbt_leadHelper(%v);
   }
   if ($qbt_state != "wave")
      return;

   $qbt_age += $qbt_every;
   if ($qbt_age >= $qbt_longest)
   {
      %left = 0;
      for (%i = 1; %i <= $qbt_most; %i++)
      {
         %v = $qbt_enemy[%i];
         if (qbt_alive(%v))
         {
            %left++;
            %v.qbt_late = 1;                         // no points for it
            resetLastHitBy(%v);                      // nobody's kill, as in stock antiTeamKill()
            healObject(%v, -50000);                  // as Overrun ends a vehicle that is stuck
         }
      }
      if (%left > 0)
      {
         $qbt_timeUp = 1;
         say(0, 0, "<F2>Time is up. The last of this wave destroyed themselves.");
      }
   }
   if (qbt_enemiesLeft() == 0)                       // also when something else has deleted one
   {
      schedule("qbt_waveOver(" @ $qbt_serial @ ", " @ $qbt_wave @ ");", 1);
      return;
   }
   if ($qbt_players < 1)
      return;
   for (%i = 1; %i <= $qbt_most; %i++)
   {
      %v = $qbt_enemy[%i];
      if (qbt_alive(%v))
         qbt_leadEnemy(%v, %i);
   }
}

// All have left a hosted game. A wave that is on is taken away; qbt_begin() waits for the next one who comes.
function qbt_allGone()
{
   $qbt_empty = 1;
   if ($qbt_state != "wave")
      return;                                        // in the pause qbt_begin() is on its way already
   for (%i = 1; %i <= $qbt_most; %i++)
   {
      if (qbt_alive($qbt_enemy[%i]))
         deleteObject($qbt_enemy[%i]);
      $qbt_enemy[%i] = 0;
   }
   $qbt_state = "pause";
   schedule("qbt_begin(" @ $qbt_serial @ ");", 5);
}

// Has it a target that is alive, let it fight. If not, it gets the nearest player.
function qbt_leadEnemy(%v, %slot)
{
   if (!%v.qbt_ready)
      return;                                        // just made: its place still reads 0 0 0
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   %near = qbt_nearestPlayer(%x, %y);
   %far = qbt_metres(%x, %y, $qbt_playerX[%near], $qbt_playerY[%near]);

   // stuck: for 30 seconds not 5 metres from where it was, and no player near. Or it has fallen under the ground
   if (%v.qbt_seen && %far > $qbt_near && qbt_metres(%x, %y, %v.qbt_x, %v.qbt_y) < 5)
      %v.qbt_still += $qbt_every;
   else
   {
      %v.qbt_still = 0;
      %v.qbt_x = %x;
      %v.qbt_y = %y;
   }
   %v.qbt_seen = 1;
   if (%v.qbt_still >= 30 || getPosition(%v, z) < getTerrainHeight(%x, %y) - 20)
   {
      %v.qbt_still = 0;
      %v.qbt_seen = 0;
      qbt_measure();
      %place = qbt_draw(0);
      $qbt_used[%place] = $qbt_wave;
      qbt_put(%v, %place);
      echo("quickBattleLib: a vehicle was stuck at ", %x, " ", %y, " and is put on another place");
      schedule("qbt_send(" @ %slot @ ", " @ $qbt_serial @ ");", 1);
      return;
   }
   if (!qbt_alive(getTargetId(%v)))
      order(%v, Attack, $qbt_player[%near]);
}

// In a wave a helper takes the nearest enemy, in the pause it goes to the nearest player.
function qbt_leadHelper(%v)
{
   if (!%v.qbt_ready || qbt_alive(getTargetId(%v)))
      return;
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   %best = 0;
   for (%i = 1; %i <= $qbt_most; %i++)
   {
      %e = $qbt_enemy[%i];
      if (qbt_alive(%e) && %e.qbt_ready)             // one just made still reads 0 0 0
      {
         %d = qbt_metres(%x, %y, getPosition(%e, x), getPosition(%e, y));
         if (%best == 0 || %d < %least)
         {
            %best = %e;
            %least = %d;
         }
      }
   }
   if (%best != 0)
   {
      %v.qbt_x = "";
      order(%v, Attack, %best);
      return;
   }
   if ($qbt_players < 1)
      return;
   %near = qbt_nearestPlayer(%x, %y);
   %px = $qbt_playerX[%near];
   %py = $qbt_playerY[%near];
   if (%v.qbt_x != "")
   {
      if (qbt_metres(%px, %py, %v.qbt_x, %v.qbt_y) < 100)
         return;                                     // he is where the helper was sent
   }
   %v.qbt_x = %px;
   %v.qbt_y = %py;
   %gx = %px + 40;                                   // beside him, not onto him
   order(%v, Guard, %gx, %py, getTerrainHeight(%gx, %py));
}

function qbt_alive(%v)
{
   if (!%v)
      return false;
   if (!isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;
   return true;
}

function qbt_enemiesLeft()
{
   %n = $qbt_coming;
   for (%i = 1; %i <= $qbt_most; %i++)
   {
      if (qbt_alive($qbt_enemy[%i]))
         %n++;
   }
   return %n;
}

// Every player who has a vehicle that is not a wreck, except one in the enemies' colour: $qbt_player[1] and up.
function qbt_findPlayers()
{
   $qbt_players = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %v = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i));
      if (qbt_alive(%v))
      {
         if (getTeam(%v) != $qbt_foe)
         {
            $qbt_players++;
            $qbt_player[$qbt_players] = %v;
            $qbt_playerX[$qbt_players] = getPosition(%v, x);
            $qbt_playerY[$qbt_players] = getPosition(%v, y);
         }
      }
   }
}

function qbt_nearestPlayer(%x, %y)
{
   %best = 1;
   for (%i = 1; %i <= $qbt_players; %i++)
   {
      %d = qbt_metres(%x, %y, $qbt_playerX[%i], $qbt_playerY[%i]);
      if (%i == 1 || %d < %least)
      {
         %best = %i;
         %least = %d;
      }
   }
   return %best;
}

// The number of a deleted wreck is given to the next object made: so only what is marked is deleted.
function qbt_tidy(%v, %serial)
{
   if (qbt_isOld(%serial) || !isObject(%v))
      return;
   if (%v.qbt_out == 1)
      deleteObject(%v);
}

// ------------------------------------------------------------------------------------------------------------
// Places: the drop points of the map
// ------------------------------------------------------------------------------------------------------------

// The number in the name of a team's drop point group. Red is 3 and blue 2, as in the stock maps.
function qbt_groupOf(%team)
{
   if (%team == *IDSTR_TEAM_YELLOW)
      return 1;
   if (%team == *IDSTR_TEAM_BLUE)
      return 2;
   if (%team == *IDSTR_TEAM_RED)
      return 3;
   return 4;
}

function qbt_isTeam(%team)
{
   return (%team == *IDSTR_TEAM_YELLOW || %team == *IDSTR_TEAM_BLUE || %team == *IDSTR_TEAM_RED || %team == *IDSTR_TEAM_PURPLE);
}

function qbt_places(%own)
{
   $qbt_homes = 0;
   $qbt_places = 0;
   qbt_readGroup("MissionGroup/DropPointGroup" @ %own, 0);

   // round 1 is strict. Where it finds fewer than eight, round 2 takes those high above the ground too, and round 3
   // those near the players' own
   for (%round = 1; %round < 4 && $qbt_places < 8; %round++)
   {
      qbt_readGroup("MissionGroup/DropPointGroup", %round);
      for (%g = 1; %g < 5; %g++)
      {
         if (%g != %own)
            qbt_readGroup("MissionGroup/DropPointGroup" @ %g, %round);
      }
   }
}

function qbt_readGroup(%group, %round)
{
   if (!isObject(%group))
      return;
   %walk = 0;
   %o = getNextObject(%group, 0);
   while (%o != 0 && %walk < 64)                     // a walk is bounded: one that never ended has hung a server
   {
      qbt_readPoint(%o, %round);
      %walk++;
      %o = getNextObject(%group, %o);
   }
}

function qbt_readPoint(%o, %round)
{
   %x = getPosition(%o, x);
   %y = getPosition(%o, y);
   if (%round == 0)
   {
      $qbt_homes++;
      $qbt_homeX[$qbt_homes] = %x;
      $qbt_homeY[$qbt_homes] = %y;
      return;
   }
   %ground = getTerrainHeight(%x, %y);
   if (%ground < -900)
      return;                                        // off the map
   %z = getPosition(%o, z);
   if (%z - %ground > $qbt_high && %round < 2)
      return;
   for (%i = 1; %i <= $qbt_homes && %round < 3; %i++)
   {
      if (qbt_metres(%x, %y, $qbt_homeX[%i], $qbt_homeY[%i]) < $qbt_home)
         return;
   }
   for (%i = 1; %i <= $qbt_places; %i++)             // two points on one spot, as in DM_Terran_Conquest
   {
      if (qbt_metres(%x, %y, $qbt_placeX[%i], $qbt_placeY[%i]) < 25)
         return;
   }
   if (%z < %ground)
      %z = %ground;
   $qbt_places++;
   $qbt_placeX[$qbt_places] = %x;
   $qbt_placeY[$qbt_places] = %y;
   $qbt_placeZ[$qbt_places] = %z;
   $qbt_used[$qbt_places] = -1;                      // the wave that used it last
}

// How far each place is from the nearest player, and whether one of our vehicles stands there. qbt_findPlayers() first.
function qbt_measure()
{
   for (%p = 1; %p <= $qbt_places; %p++)
   {
      %near = qbt_nearestPlayer($qbt_placeX[%p], $qbt_placeY[%p]);
      $qbt_dist[%p] = qbt_metres($qbt_placeX[%p], $qbt_placeY[%p], $qbt_playerX[%near], $qbt_playerY[%near]);
      $qbt_taken[%p] = 0;
   }
   for (%i = 1; %i <= $qbt_most; %i++)
      qbt_markTaken($qbt_enemy[%i]);
   for (%i = 1; %i <= 4; %i++)
      qbt_markTaken($qbt_ally[%i]);
   $qbt_free = 0;                                    // how many are good for an enemy
   for (%p = 1; %p <= $qbt_places; %p++)
   {
      if (!$qbt_taken[%p] && $qbt_dist[%p] >= $qbt_near)
         $qbt_free++;
   }
}

function qbt_markTaken(%v)
{
   if (!qbt_alive(%v))
      return;
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   for (%p = 1; %p <= $qbt_places; %p++)
   {
      if (qbt_metres(%x, %y, $qbt_placeX[%p], $qbt_placeY[%p]) < 25)
         $qbt_taken[%p] = 1;
   }
}

// A place that is free and not near a player. %by 0: any within reach that the last wave did not use, by chance; if
// there is none, the nearest. %by a place: the nearest to that one.
function qbt_draw(%by)
{
   %good = 0;
   %best = 0;
   %farthest = 1;
   for (%p = 1; %p <= $qbt_places; %p++)
   {
      if (!$qbt_taken[%p])
      {
         %d = $qbt_dist[%p];
         if (%d > $qbt_dist[%farthest] || $qbt_taken[%farthest])
            %farthest = %p;
         if (%d >= $qbt_near)
         {
            %cost = %d;
            if (%by != 0)
               %cost = qbt_metres($qbt_placeX[%p], $qbt_placeY[%p], $qbt_placeX[%by], $qbt_placeY[%by]);
            if ($qbt_used[%p] == $qbt_wave - 1)
               %cost += $qbt_far;                    // used by the wave before: only when the others are that much farther
            if (%best == 0 || %cost < %least)
            {
               %best = %p;
               %least = %cost;
            }
            if (%by == 0 && %cost <= $qbt_far)
            {
               %good++;
               if (randomInt(1, %good) == 1)
                  %pick = %p;
            }
         }
      }
   }
   if (%good > 0)
      %best = %pick;
   if (%best == 0)
      %best = %farthest;                             // a small map: the farthest from the players there is
   $qbt_taken[%best] = 1;
   return %best;
}

function qbt_put(%v, %place)
{
   %v.qbt_ready = 0;                                 // until its next order, a second later
   setPosition(%v, $qbt_placeX[%place], $qbt_placeY[%place], $qbt_placeZ[%place] + 5);
}

// Metres on the map. In hundreds inside: the square of 1000 and more is kept as text like 1.23456e+06.
function qbt_metres(%x1, %y1, %x2, %y2)
{
   %dx = (%x1 - %x2) / 100;
   %dy = (%y1 - %y2) / 100;
   return sqrt(%dx * %dx + %dy * %dy) * 100;
}
