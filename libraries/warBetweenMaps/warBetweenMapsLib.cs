// FILENAME: warBetweenMapsLib.cs
//
// A war that goes on between the maps. Blue and Red fight over a line of stock maps. Who wins the battle on one map
// moves the front to the next one. The war is won behind the last map, and then a new one begins. The state is kept in a
// file, so the war goes on after a restart of the server.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; an emptied server, newcomers at the end, the double point: 2026-12-24
//
// HOW TO USE IT (team play, on the server; players need to download nothing). The whole map: TDM_Sector_War.cs
//   1. Put this file and wbm_state.cs (the file the war is kept in) into multiplayer\.
//   2. One map script is the whole war. In it, after the exec of this file, name the maps in a line from Blue's home to
//      Red's, 3 to 9 of them (an odd number, so that there is a middle):
//         wbm_sector("DM_Moonstrike", "the Moon");     the map's file name without .cs, and what the players read
//      then:
//         wbm_open();                  reads the state and picks the map where the front is
//         exec($wbm_here @ ".cs");     that map's own script: its pads, its sounds, its music
//         wbm_rules();                 the page "game info"
//   3. Four functions of the map call the library, each with its last line:
//         vehicle::onAdd(%this)                        wbm_onAdd(%this);
//         vehicle::onDestroyed(%destroyed, %destroyer) wbm_onDestroyed(%destroyed, %destroyer);
//         player::onRemove(%this)                      wbm_onRemove(%this);
//         onMissionEnd()                               wbm_stop();
//   Every map in the list needs drop points for Blue and for Red, and must be built on DMstdLib.cs. All stock DM_ maps
//   but one are fine (DM_Requiem_for_Gen_Lanz moves players about). In a game hosted from the menu leave out DM_Impact
//   too: its meteor showers would go on on the maps after it.
//
// THE RULES
//   * The battle begins when both sides have somebody in the field.
//   * An enemy vehicle destroyed: 1 point. 2 points while the other side has at least twice as many players;
//     what a computer vehicle destroys is always 1 point.
//   * The first side with $wbm_goal points wins. The side that has been driven back needs fewer.
//   * After $wbm_minutes the side with more points wins. As many on both sides: the front stands still.
//   * A side with no player gets computer vehicles until somebody joins it. With $wbm_bots at 0 the battle ends when a
//     side has left: the other one wins if it is ahead, else the front stands still. So nobody wins by leaving.
//   * A player who has been destroyed and stays out of the field for a minute counts as gone. With nobody at all in the
//     field the battle waits, until its time is up or the server is empty.
//   * Once the last player has left the server, the map ends, also when no battle had begun: the server's time limit
//     runs from the first drop-in, also while nobody is there (read in the game's program, not seen in play). So it
//     begins anew for whoever comes next.
//
// ON THE SERVER'S CONSOLE
//   wbm_show();     prints the state of the war
//   wbm_new();      ends this battle without a result and begins a new war
//
// GOOD TO KNOW
//   * $server::TimeLimit must be longer than $wbm_minutes and the wait before the battle: 60 is good. If the server ends
//     the map in the middle of a battle, the side with more points has won it. $server::FragLimit must be 0.
//   * One server for each game folder: two would write over each other's war.
//   * If the state file cannot be read, or the number of maps in the list has changed, a new war begins.
//   * Leave the letters in the maps' names plain. The game cannot read some others back from its own file.
//
// WHERE IT COMES FROM
//   The ideas: Red Baron II, CyberStorm and EarthSiege, where the war goes on from mission to mission. Ideas only.
//   Orogogus, MercsInc.cs: a state in a file that is shipped with its first values and read back with exec(), and the
//   script that says which map is next. [OF] Pincushion, MapVote.cs: one map script that decides the next map.
//   Dynamix, CTFstdLib.cs winEvent(): ten seconds between the last point and the end of the map.
//   Proposals, in no script we know: the front, the help for the side that is behind, and the next line.
//   $server::MissionFileName is changed by the map's script, so that one script can open the .mis of any stock map. The
//   stock loadMission() (stdlib.cs) sets it, runs the map's script and only then loads the file it names. No script we
//   know makes use of that.

$wbm_serial++;                  // a new number at every load: what an older map still had running stops itself
$wbm_mission = $server::Mission;     // the map script this file is loaded for, see wbm_live()

// ---- settings: change them AFTER the exec, before wbm_open() ----
$wbm_goal = 8;                  // points that win a battle
$wbm_help = 1;                  // so many points fewer for each step the front is away from the middle; 0: no help
$wbm_minutes = 12;              // a battle lasts at most so long, from the moment both sides are in the field
$wbm_bots = 4;                  // so many computer vehicles at most for a side with no player; 0: none
$wbm_pilot = 18;                // their pilot, Dynamix's own: 17 weak, 18 average, 20 good, 22 excellent, 24 elite
$wbm_file = "wbm_state.cs";     // the file the war is kept in, in multiplayer\. A second war takes a second file

// ---- numbers of the library itself ----
$wbm_away = 60;                 // seconds after which one who left the field counts as gone
$wbm_early = 30;                // seconds after a drop-in before the computer takes the empty side
$wbm_back = 10;                 // seconds until a destroyed computer vehicle is replaced
$wbm_type[1] = 21;              // Goad
$wbm_type[2] = 22;              // Shepherd
$wbm_type[3] = 23;              // Adjudicator
$wbm_type[4] = 21;              // Goad

// ---- this map, set back at every load. Side 1 is Blue, side 2 is Red ----
$wbm_sectors = 0;
$wbm_here = "";
$wbm_state = "wait";            // "wait", "on", "over"
$wbm_ends = 0;
for ($wbm_i = 1; $wbm_i <= 2; $wbm_i++)
{
   $wbm_points[$wbm_i] = 0;
   $wbm_stand[$wbm_i] = false;  // the computer fights for this side
   $wbm_left[$wbm_i] = -1000;   // when a player of this side last left the server
}
for ($wbm_i = 1; $wbm_i <= 4; $wbm_i++)
   $wbm_bot[$wbm_i] = 0;

// ------------------------------------------------------------------------------------------------------------
// What the map calls
// ------------------------------------------------------------------------------------------------------------

function wbm_sector(%map, %name)
{
   $wbm_sectors++;
   $wbm_map[$wbm_sectors] = %map;
   $wbm_name[$wbm_sectors] = %name;
}

function wbm_open()
{
   if ($wbm_sectors < 1)
   {
      echo("warBetweenMaps: no wbm_sector() before wbm_open()");
      return;
   }
   // the file is read once; after that the war is in memory, because globals stay over a change of map
   if ($wbm_read != $wbm_file)
   {
      $wbm_read = $wbm_file;
      deleteVariables("$wbm_s_*");
      $wbm_end = 0;
      exec($wbm_file);
      if ($wbm_end != 1)                             // the last line; a syntax error loses every line below it
         $wbm_s_front = 0;
   }
   if (!($wbm_s_front >= 1 && $wbm_s_front <= $wbm_sectors && $wbm_s_sectors == $wbm_sectors))
   {
      echo("warBetweenMaps: a new war begins");
      wbm_reset();
   }
   // settings that would do harm: pilots 1 to 15 end a retail 1.000 server, and 0 minutes end every battle at its start
   if ($wbm_pilot < 16)
      $wbm_pilot = 18;
   if ($wbm_minutes < 1)
      $wbm_minutes = 12;

   $wbm_s_front = floor($wbm_s_front);
   $wbm_here = $wbm_map[$wbm_s_front];
   $server::MissionFileName = $wbm_here @ ".mis";    // proposal: loadMission() loads this after the map's script
}

function wbm_rules()
{
   if ($wbm_here == "")
      return;
   %text = "<F2>GAME TYPE:<F0>  A war over " @ $wbm_sectors @ " maps, Blue against Red\n\n";
   %text = %text @ "<F2>THE FRONT\n<F0>Blue holds: " @ wbm_held(1) @ "\nBattle now: " @ $wbm_name[$wbm_s_front] @ "\nRed holds: " @ wbm_held(2) @ "\n\n";
   if ($wbm_s_news != "")
      %text = %text @ "<F2>LAST BATTLE\n<F0>" @ $wbm_s_news @ "\n\n";
   %text = %text @ "<F2>THIS BATTLE\n<F0>Destroy enemy vehicles: 1 point each, 2 points while they have at least twice as many players as you. Blue needs " @ wbm_need(1) @ ", Red needs " @ wbm_need(2) @ ". The side that has been driven back needs fewer. After " @ $wbm_minutes @ " minutes the side with more points wins.\n\n";
   if ($wbm_bots > 0)
      %text = %text @ "A side with no player gets computer vehicles until somebody joins it. What they destroy is always 1 point.\n\n";
   %text = %text @ "<F2>THE WAR\n<F0>The winner moves the front one map on. Who wins on the enemy's last map has won the war. Wars won: Blue " @ $wbm_s_won1 @ ", Red " @ $wbm_s_won2 @ ".";
   setGameInfo(%text);
}

// the last line of vehicle::onAdd()
function wbm_onAdd(%this)
{
   %player = playerManager::vehicleIdToPlayerNum(%this);
   if (%player == 0 || $wbm_here == "" || $wbm_state == "over")      // 0: a computer vehicle; over: the next map tells him
      return;
   %side = wbm_side(getTeam(%player));
   if (%player.wbm_told != $wbm_serial)
   {
      %player.wbm_told = $wbm_serial;
      if (%side == 0 || $server::TeamPlay != true)
         say(%player, 0, "This war is Blue against Red. It needs a server with team play and these two teams.");
      else
         say(%player, 0, "THE WAR: Blue holds " @ wbm_held(1) @ ". Red holds " @ wbm_held(2) @ ". This battle: " @ $wbm_name[$wbm_s_front] @ ". Blue needs " @ wbm_need(1) @ " points, Red " @ wbm_need(2) @ ".");
   }
   if (%side == 0 || $server::TeamPlay != true)
      return;
   schedule("wbm_look(" @ $wbm_serial @ ");", $wbm_early);
   %player.wbm_in = $wbm_serial;                     // he has been in the field on this map
   %player.wbm_out = 0;                              // and is in it now
   wbm_try();
   if ($wbm_state == "on")
      wbm_clock(%player);
   if ($wbm_stand[1] == true || $wbm_stand[2] == true)
      schedule("wbm_hunt(" @ $wbm_serial @ ");", 1);
}

// the last line of vehicle::onDestroyed()
function wbm_onDestroyed(%destroyed, %destroyer)
{
   if ($wbm_state == "over" || $wbm_here == "")
      return;
   %player = playerManager::vehicleIdToPlayerNum(%destroyed);
   if (%player != 0)
   {
      %player.wbm_out = getSimTime();
      schedule("wbm_look(" @ $wbm_serial @ ");", $wbm_away + 1);
   }
   else
   {
      for (%i = 1; %i <= 4; %i++)
      {
         if ($wbm_bot[%i] == %destroyed)
         {
            $wbm_bot[%i] = 0;
            schedule("wbm_look(" @ $wbm_serial @ ");", $wbm_back);
         }
      }
   }

   // -1: a blast with no owner. Himself: nobody had hit him
   if ($wbm_state != "on" || %destroyer == -1 || %destroyer == %destroyed)
      return;
   %lost = wbm_side(getTeam(%destroyed));
   %won = wbm_side(getTeam(%destroyer));
   if (%lost == 0 || %won == 0 || %lost == %won)
      return;
   %own = wbm_players(%won);
   $wbm_points[%won]++;
   // the double point is for few players, not for the computer vehicles that fight on beside them
   if (%own > 0 && playerManager::vehicleIdToPlayerNum(%destroyer) != 0 && wbm_players(%lost) >= 2 * %own)
      $wbm_points[%won]++;
   if ($wbm_points[%won] >= wbm_need(%won))
   {
      $wbm_points[%won] = wbm_need(%won);
      wbm_over(%won);
   }
   else
      wbm_clocks();
}

// the last line of player::onRemove()
function wbm_onRemove(%this)
{
   if ($wbm_state == "over" || $wbm_here == "")
      return;
   if (%this.wbm_in == $wbm_serial)                  // one who never left the wait room keeps nobody waiting
      $wbm_left[wbm_side(getTeam(%this))] = getSimTime();
   schedule("wbm_look(" @ $wbm_serial @ ");", $wbm_away + 1);
}

// the last line of onMissionEnd()
function wbm_stop()
{
   if ($wbm_state == "on")                           // the server's time limit, or an admin, ended the map
      wbm_settle(wbm_ahead());
   $wbm_state = "over";
   $wbm_serial++;
   setHudTimer(0, 0, "", 1);                         // no clock is taken along into the next map
}

// for the scoreboard's team column: function getTeamScore(%a) { return wbm_score(%a); }
function wbm_score(%bit)
{
   %side = wbm_side(getTeamNameFromTeamId(%bit));
   if (%side == 0)
      return 0;
   return $wbm_points[%side];
}

// ---- for the console ----

function wbm_show()
{
   echo("warBetweenMaps: Blue holds ", wbm_held(1), "; battle at ", $wbm_name[$wbm_s_front], "; Red holds ", wbm_held(2));
   echo("warBetweenMaps: this battle ", wbm_line(), "; battles fought ", $wbm_s_battles, "; wars won: Blue ", $wbm_s_won1, ", Red ", $wbm_s_won2);
}

function wbm_new()
{
   $wbm_state = "over";
   wbm_reset();
   wbm_save();
   missionEndConditionMet();
}

// ------------------------------------------------------------------------------------------------------------
// The battle
// ------------------------------------------------------------------------------------------------------------

// Is this still the map a scheduled call was made on? A hosted game takes such calls along into the next map, and a
// loadMission() typed on the console ends a map without onMissionEnd(). The script's name is asked, not the .mis: the
// next map can be the very stock map whose .mis the war had opened.
function wbm_live(%serial)
{
   return (%serial == $wbm_serial && $server::Mission == $wbm_mission);
}

function wbm_side(%team)
{
   if (%team == *IDSTR_TEAM_BLUE)
      return 1;
   if (%team == *IDSTR_TEAM_RED)
      return 2;
   return 0;
}

// The points a side needs. Whose maps are fewer needs fewer, so that the last map is the hardest to take.
function wbm_need(%side)
{
   %behind = $wbm_sectors + 1 - 2 * $wbm_s_front;    // how many maps fewer Blue holds than Red
   if (%side == 2)
      %behind = 0 - %behind;
   %need = $wbm_goal;
   if (%behind > 0)
      %need = %need - floor(%behind / 2) * $wbm_help;
   if (%need < 1)
      %need = 1;
   return %need;
}

// The players of a side who are in the field, or were in it less than a minute ago.
function wbm_players(%side)
{
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      if (%p.wbm_in == $wbm_serial && wbm_side(getTeam(%p)) == %side)
      {
         if (%p.wbm_out == 0 || getSimTime() - %p.wbm_out < $wbm_away)
            %n++;
      }
   }
   return %n;
}

function wbm_try()
{
   if ($wbm_state != "wait")
      return;
   for (%i = 1; %i <= 2; %i++)
   {
      if (wbm_players(%i) == 0 && $wbm_stand[%i] != true)
         return;
   }
   $wbm_state = "on";
   $wbm_ends = getSimTime() + $wbm_minutes * 60;
   schedule("wbm_timeUp(" @ $wbm_serial @ ");", $wbm_minutes * 60);
   say(0, 0, "The battle for " @ $wbm_name[$wbm_s_front] @ " begins.");
   wbm_clocks();
}

function wbm_timeUp(%serial)
{
   if (wbm_live(%serial) && $wbm_state == "on")
      wbm_over(wbm_ahead());
}

// More points, not nearer to the goal: the help for the side behind wins nothing by itself, and hiding does not either.
function wbm_ahead()
{
   if ($wbm_points[1] > $wbm_points[2])
      return 1;
   if ($wbm_points[2] > $wbm_points[1])
      return 2;
   return 0;
}

// Is a side empty? Asked after a drop-in, a death and a leaving; never on a timer of its own.
function wbm_look(%serial)
{
   if (!wbm_live(%serial) || $wbm_state == "over")
      return;
   %n[1] = wbm_players(1);
   %n[2] = wbm_players(2);
   if (%n[1] > 0 && %n[2] > 0)
   {
      $wbm_stand[1] = false;                         // the computer vehicles still there fight on, no new ones come
      $wbm_stand[2] = false;
      return;
   }
   // who has just left may be back within the minute; his own wbm_look() comes at its end
   for (%i = 1; %i <= 2; %i++)
   {
      if (%n[%i] == 0 && getSimTime() - $wbm_left[%i] < $wbm_away)
         return;
   }
   if (%n[1] == 0 && %n[2] == 0)
   {
      // somebody is still here, choosing a vehicle: the battle waits for him, at most until its time is up
      if (playerManager::getPlayerCount() == 0)
      {
         if ($wbm_state == "on")
            wbm_over(0);
         else if ($wbm_left[1] >= 0 || $wbm_left[2] >= 0)
            missionEndConditionMet();                // somebody was in the field: the server's time limit runs, begin it anew
      }
      return;
   }
   %full = 1;
   if (%n[1] == 0)
      %full = 2;
   if ($wbm_bots > 0)
      wbm_fill(3 - %full, %n[%full] + 1);
   else if ($wbm_state == "on")
   {
      if (wbm_ahead() == %full)
         wbm_over(%full);
      else
         wbm_over(0);
   }
}

function wbm_over(%winner)
{
   $wbm_state = "over";
   wbm_settle(%winner);
   say(0, 0, $wbm_s_news @ " Next battle: " @ $wbm_name[$wbm_s_front] @ ".");
   setHudTimer(10, -1, "Next battle in:", 1);
   schedule("wbm_next(" @ $wbm_serial @ ");", 10);
}

function wbm_next(%serial)
{
   if (!wbm_live(%serial))
      return;
   missionEndConditionMet();
}

// The result goes into the war, and the war into the file.
function wbm_settle(%winner)
{
   %name = $wbm_name[$wbm_s_front];
   $wbm_s_battles++;
   if (%winner == 0)
      $wbm_s_news = "Nobody wins the battle for " @ %name @ ", " @ $wbm_points[1] @ " to " @ $wbm_points[2] @ ".";
   else
   {
      %who = wbm_word(%winner);
      $wbm_s_news = %who @ " wins the battle for " @ %name @ ", " @ $wbm_points[%winner] @ " to " @ $wbm_points[3 - %winner] @ ".";
      if (%winner == 1)
         $wbm_s_front++;
      else
         $wbm_s_front--;
      if ($wbm_s_front < 1 || $wbm_s_front > $wbm_sectors)
      {
         $wbm_s_won[%winner]++;
         $wbm_s_news = %who @ " HAS WON THE WAR after " @ $wbm_s_battles @ " battles. Wars won: Blue " @ $wbm_s_won1 @ ", Red " @ $wbm_s_won2 @ ".";
         wbm_middle();
      }
   }
   wbm_save();
}

// ------------------------------------------------------------------------------------------------------------
// The state
// ------------------------------------------------------------------------------------------------------------

function wbm_middle()
{
   $wbm_s_front = floor(($wbm_sectors + 1) / 2);
   $wbm_s_battles = 0;
}

function wbm_reset()
{
   $wbm_s_sectors = $wbm_sectors;
   $wbm_s_won1 = floor($wbm_s_won1);                 // the wars won stay; nothing yet becomes 0
   $wbm_s_won2 = floor($wbm_s_won2);
   $wbm_s_news = "";
   wbm_middle();
}

// export() with no third argument begins the file anew; with true it adds. The mark comes last.
function wbm_save()
{
   $wbm_end = 1;
   export("$wbm_s_*", "multiplayer\\" @ $wbm_file);
   export("$wbm_end", "multiplayer\\" @ $wbm_file, true);
}

// ------------------------------------------------------------------------------------------------------------
// Texts
// ------------------------------------------------------------------------------------------------------------

function wbm_word(%side)
{
   if (%side == 1)
      return "Blue";
   return "Red";
}

function wbm_held(%side)
{
   %from = 1;
   %to = $wbm_s_front - 1;
   if (%side == 2)
   {
      %from = $wbm_s_front + 1;
      %to = $wbm_sectors;
   }
   %text = "";
   for (%i = %from; %i <= %to; %i++)
   {
      if (%text != "")
         %text = %text @ ", ";
      %text = %text @ $wbm_name[%i];
   }
   if (%text == "")
      return "nothing";
   return %text;
}

function wbm_line()
{
   return "Blue " @ $wbm_points[1] @ " of " @ wbm_need(1) @ ", Red " @ $wbm_points[2] @ " of " @ wbm_need(2);
}

// The points stand beside the clock, so that no kill needs a line in the chat.
function wbm_clock(%player)
{
   setHudTimer(floor($wbm_ends - getSimTime()), -1, wbm_line(), 1, %player);
}

function wbm_clocks()
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      wbm_clock(playerManager::getPlayerNum(%i));
}

// ------------------------------------------------------------------------------------------------------------
// The computer vehicles
// ------------------------------------------------------------------------------------------------------------

// Up to %want of them for %side. Only the missing ones are made. Those that once stood in for the other side go first:
// that side has players now, and they hold the places.
function wbm_fill(%side, %want)
{
   if (%want > $wbm_bots)
      %want = $wbm_bots;
   for (%i = 1; %i <= 4; %i++)
   {
      if ($wbm_bot[%i] != 0 && wbm_side(getTeam($wbm_bot[%i])) != %side)
      {
         deleteObject($wbm_bot[%i]);
         $wbm_bot[%i] = 0;
      }
   }
   for (%i = 1; %i <= %want && %i <= 4; %i++)
   {
      if ($wbm_bot[%i] == 0)
      {
         %v = newObject("wbm_bot", Herc, $wbm_type[%i]);
         if (%side == 1)
            setTeam(%v, *IDSTR_TEAM_BLUE);
         else
            setTeam(%v, *IDSTR_TEAM_RED);
         setPilotId(%v, $wbm_pilot);
         addToSet("MissionGroup", %v);               // the next mission load deletes it
         reDrop(%v);                                 // at a drop point of its team
         $wbm_bot[%i] = %v;
      }
   }
   $wbm_stand[%side] = true;
   wbm_try();
   schedule("wbm_hunt(" @ $wbm_serial @ ");", 1);    // an order in the moment a vehicle is made is often lost
}

// Each computer vehicle attacks a player of the other side; the players are shared out in turn.
function wbm_hunt(%serial)
{
   if (!wbm_live(%serial) || $wbm_state == "over")
      return;
   %n = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %p = playerManager::getPlayerNum(%i);
      if (%p.wbm_in == $wbm_serial && %p.wbm_out == 0)
      {
         %n++;
         %foe[%n] = playerManager::playerNumToVehicleId(%p);
      }
   }
   %turn = 0;
   for (%i = 1; %i <= 4; %i++)
   {
      %v = $wbm_bot[%i];
      if (%v != 0)
      {
         for (%k = 1; %k <= %n; %k++)
         {
            %turn++;
            if (%turn > %n)
               %turn = 1;
            if (getTeam(%foe[%turn]) != getTeam(%v))
            {
               order(%v, Attack, %foe[%turn]);
               break;
            }
         }
      }
   }
}
