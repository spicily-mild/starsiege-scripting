// FILENAME: addonsLib.cs
//
// One join point for small add-ons. An add-on signs up for what it wants to hear of (a player joined, a vehicle was
// destroyed ...), and several run side by side, instead of each replacing the other's functions.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; 2026-12-24: early kills
//
// WHO NEEDS IT: the server only. Players download nothing. It is a tool for scripters and hosts; by itself nobody
// sees anything of it. Two add-ons come with it: addonPractice.cs and addonStreaks.cs.
//
// TWO WAYS TO USE IT
//   A. For every map of a dedicated server: addonsServer.cs. Its first lines tell how. No map is changed.
//   B. In one map of your own:
//      1. After the exec of the stock libraries write
//            exec("addonsLib.cs");
//            exec("addonPractice.cs");          one line for each add-on
//      2. As the last line of your onMissionLoad() write  ado_onLoad();
//      3. Give the library its ears, one of these:
//         short    ado_watch();  as the last line of onMissionStart(), not of onMissionLoad(): there a dedicated
//                  server makes up for hours of looks at once. From the first drop-in on it looks at the players
//                  every 2 seconds and finds out the rest by itself, also in a map with callbacks of its own
//         exact    one line in each callback, which must be a copy of the stock library's with our line last:
//                     onMissionStart()              ado_onStart();
//                     player::onAdd(%this)          ado_onJoin(%this);
//                     player::onRemove(%this)       ado_onLeave(%this);
//                     vehicle::onAdd(%this)         ado_onSpawn(%this);
//                  DM_Addons.cs is a whole map done so
//      4. In onMissionEnd() write  ado_onEnd();  after  logStandardMissionEnd();
//      5. A map whose vehicle::onDestroyed() does not call vehicle::onDestroyedLog() (the stock ones do) needs one
//         line in it:  ado_onDestroyed(%destroyed, %destroyer);
//   All of these lines may be there at once: nothing is told twice.
//
// HOW TO WRITE AN ADD-ON: a file with one line at its top for each event, outside any function:
//      ado_add("joined", "my_joined");          and below it    function my_joined(%player) { ... }
//
//   event       your function gets            when
//   loaded      nothing                       the map is loaded. Set your counts back here: what is kept on a player
//                                             stays there from map to map
//   started     nothing                       the first player drops in
//   joined      the player ID                 once for each stay on the server, not again at the next map
//   left        the player ID                 the player may be gone already: his name can be empty
//   spawned     the vehicle ID, the player ID a player drops in, each time. Not for computer vehicles
//   destroyed   the vehicle ID, the ID of     computer vehicles too. 0 for the destroyer: not known. The destroyer can
//               what destroyed it             be the vehicle itself
//   over        nothing                       the mission ends
//
//   * Give your functions and $globals a prefix of your own. Do not define vehicle::, player:: or onMission...
//     functions in an add-on: that is what the join point is there to avoid.
//   * An add-on is loaded again at every map. Its settings go back to what the file says.
//   * Text that you schedule() may still wait when the mission is over: hand $ado_serial over in it and begin the
//     function with  if (!ado_alive(%serial)) return;
//
// WHOSE WORK THIS IS
//   The idea: Event::Attach() in scripts for Dynamix's Tribes, and MiniMod for Tribes. No code is from there.
//   A library that ends its callback with a call to an empty function for others: Harvest_StdLib.cs, NASHERCstdLib.cs,
//   and Rock's Server Admin Package (EXTVehicleOnDestroyed). Those have room for one; the list is a proposal.
//
// WHAT IS NOT KNOWN: nothing here has been run in the game.

// ado_onEnd() of the last map may not have been called; what it left running stops at the new number
$ado_serial++;
$ado_here = true;                       // addonsServer.cs leaves a map alone that has loaded this file itself
$ado_mission = $server::Mission;
$ado_isLoaded = false;
$ado_isStarted = false;
$ado_isOver = false;
$ado_watching = false;
$ado_turn = 0;
$ado_every = 2;                         // chosen here: seconds from one look of ado_watch() to the next, 1 or more
$ado_slots = 32;                        // more players than a server takes

// the lists start empty at every load: an add-on that is no longer loaded is no longer called
$ado_count["loaded"] = 0;
$ado_count["started"] = 0;
$ado_count["joined"] = 0;
$ado_count["left"] = 0;
$ado_count["spawned"] = 0;
$ado_count["destroyed"] = 0;
$ado_count["over"] = 0;

// ---- for add-ons ----

// Signs a function up for an event. The same one twice counts once.
function ado_add(%event, %function)
{
   %n = $ado_count[%event];
   if (strlen(%n) == 0)
   {
      echo("addonsLib: there is no event \"" @ %event @ "\", asked for by " @ %function);
      return false;
   }
   for (%i = 0; %i < %n; %i++)
   {
      if ($ado_list[%event, %i] == %function)
         return true;
   }
   if (%n >= 16)
   {
      echo("addonsLib: 16 functions are listed for " @ %event @ " already, no room for " @ %function);
      return false;
   }
   $ado_list[%event, %n] = %function;
   $ado_count[%event] = %n + 1;
   return true;
}

// true while the mission still runs in which $ado_serial had this value
function ado_alive(%serial)
{
   if (%serial != $ado_serial || $ado_isOver || $ado_mission != $server::Mission)
      return false;
   return true;
}

// Calls every function on the list. A call built as text from a table: stock missionTypes.cs does the like.
function ado_tell(%event, %arguments)
{
   %n = $ado_count[%event];
   for (%i = 0; %i < %n; %i++)
      eval($ado_list[%event, %i] @ "(" @ %arguments @ ");");
}

// ---- what happens on the server: called from the map's callbacks, from addonsServer.cs or by ado_watch() ----

function ado_onLoad()
{
   if ($ado_isLoaded)
      return;
   $ado_isLoaded = true;
   ado_tell("loaded", "");

   // who is there already: player::onAdd() is not called again at the next map
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      ado_onJoin(playerManager::getPlayerNum(%i));
}

function ado_onStart()
{
   if ($ado_isStarted || $ado_isOver)
      return;
   ado_onLoad();
   $ado_isStarted = true;
   ado_tell("started", "");
}

function ado_onEnd()
{
   $ado_clock = getSimTime();           // for ado_watch()
   if (!$ado_isLoaded || $ado_isOver)
      return;
   ado_tell("over", "");
   $ado_isOver = true;
}

function ado_onJoin(%player)
{
   if (%player.ado_in)
      return;

   // A number is given out again. If its last owner left unseen, he is told of first
   ado_onLeave(%player);

   for (%i = 0; %i < $ado_slots; %i++)
   {
      if (!$ado_slot[%i])
      {
         $ado_slot[%i] = %player;
         %player.ado_in = true;
         ado_tell("joined", %player);
         return;
      }
   }
}

function ado_onLeave(%player)
{
   for (%i = 0; %i < $ado_slots; %i++)
   {
      if ($ado_slot[%i] == %player)
      {
         $ado_slot[%i] = 0;
         ado_tell("left", %player);
         return;
      }
   }
}

function ado_onSpawn(%vehicle)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (!%player || %vehicle.ado_in || %vehicle.ado_dead || $ado_isOver)     // ado_dead: two destroyed each other
      return;
   %vehicle.ado_in = true;
   ado_onStart();
   ado_onJoin(%player);
   ado_tell("spawned", %vehicle @ ", " @ %player);
}

function ado_onDestroyed(%destroyed, %destroyer)
{
   if (%destroyed.ado_dead || $ado_isOver)
      return;
   %destroyed.ado_dead = true;
   %by = 0;
   if (%destroyer > 0)                  // -1 after damageArea()
   {
      %by = %destroyer;
      ado_onSpawn(%by);                 // ado_watch() may not have seen his drop-in yet
   }
   ado_tell("destroyed", %destroyed @ ", " @ %by);
}

// The stock vehicle::onDestroyed() of every game type calls this one, and so do most maps with a copy of their own.
// So the join point hears of a destroyed vehicle without touching vehicle::onDestroyed().
function vehicle::onDestroyedLog(%destroyed, %destroyer)
{
   // left over from missionStdLib.cs
   %destroyedNum = playerManager::vehicleIdToPlayerNum(%destroyed);
   %c0 = getConnection(%destroyedNum);
   %destroyerNum = playerManager::vehicleIdToPlayerNum(%destroyer);
   %c1 = getConnection(%destroyerNum);
   missionLog(strcat(getName(%destroyedNum), " (", %destroyedNum, ", ", %c0, ")  killed by ", getName(%destroyer), " (", %destroyerNum, ", ", %c1, ")."));

   // added by addonsLib.cs
   ado_onDestroyed(%destroyed, %destroyer);
}

// ---- for maps whose callbacks do not call us: look at the players every $ado_every seconds (a proposal) ----

function ado_watch()
{
   if ($ado_watching)
      return;
   $ado_watching = true;

   // A dedicated server sets its clock to 0 at a load and then lets it run through all its time since the start at
   // once. Looks begun at the load would all be made up for in that moment, 1800 for each hour. So the first one waits
   // for the time at which the last mission ended (a proposal). A hosted game has no such jump, and the clock of a new
   // one begins at 0: there it would wait as long as the last game was
   %wait = $ado_clock - getSimTime();
   if (%wait < 0 || !$CmdLineServer)
      %wait = 0;
   schedule("ado_look(" @ $ado_serial @ ");", %wait + 2);
}

function ado_look(%serial)
{
   if (!ado_alive(%serial))
      return;
   if ($ado_every < 1)                  // 0 would hang the game
      $ado_every = 1;
   schedule("ado_look(" @ %serial @ ");", $ado_every);

   $ado_turn++;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      $ado_seen[%player] = $ado_turn;   // player numbers are given out again, so this list stays short
      ado_onJoin(%player);

      %vehicle = playerManager::playerNumToVehicleId(%player);
      if (%vehicle && isObject(%vehicle))
      {
         if (isGroupDestroyed(%vehicle))
            ado_onDestroyed(%vehicle, 0);
         else
            ado_onSpawn(%vehicle);
      }
   }

   for (%i = 0; %i < $ado_slots; %i++)
   {
      %player = $ado_slot[%i];
      if (%player && $ado_seen[%player] != $ado_turn)
         ado_onLeave(%player);
   }
}
