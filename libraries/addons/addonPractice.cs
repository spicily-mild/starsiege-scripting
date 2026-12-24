// FILENAME: addonPractice.cs
//
// An add-on for addonsLib.cs: any map becomes a practice ground. Shut your vehicle down (the reactor key, Numpad Enter in
// the game's standard keys) and power it up again, and you are back at your mark, repaired and reloaded, and a stopwatch
// starts anew.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; 2026-12-24: marks by team
//
// WHAT PLAYERS DO (nothing to download, no keys to set)
//   Your first mark is where you stand a few seconds after you drop in.
//   Shut down, power up after 2 seconds  you jump back to your mark. You read how long you were away
//   Stay shut down for 10 seconds        your mark is now here, and you are repaired and reloaded too
//   A mark stays yours after a death, until the map changes or you change sides.
//
// THE SWITCH, in the server's console:   ado_practice(true);   ado_practice(false);   At the next map it is as
// $ado_practiceOn below says. (On a hosted game first focusServer(); and afterwards focusClient();)
//
// GOOD TO KNOW
//   * It is for practice, not for a match: repair is free for everybody, and kills still count on the board.
//   * On a repair or reload pad you shut down too. Power up within 10 seconds there and you jump away.
//   * With a flag of the stock game you cannot jump. What a map of its own kind lets you carry goes with you.
//   * In a flyer land first: a flyer that is shut down in the air falls.
//   * You arrive facing the way you faced: the game does not let a server turn a player's vehicle.
//   * It uses the second of the three HUD timers. A map that shows a countdown there will fight with it.
//
// WHOSE WORK THIS IS
//   The idea: Classic for Tribes 2, its practice mode. No code is from there.
//   Something happens when a player shuts down: stock heal pads, and the community's Circular Logic and C&D maps.
//   Eight small repairs and then the ammunition: Rock (RocksServerAdmin.cs), who found one is not always enough.
//   Shutting down as the key for a jump is a proposal, in no script we know.
//
// WHAT IS NOT KNOWN
//   * How long a vehicle still counts as shut down while it powers up. If that is long, raise $ado_practiceHold.
//   * How a jump over a long way looks on the player's screen, and what happens if somebody stands on your mark.
//   * Whether a vehicle put out by an EMP weapon counts as shut down. If so, it jumps when it wakes.

// ---- settings ----
$ado_practiceOn = true;                 // on when a map starts
$ado_practiceHold = 10;                 // chosen here: seconds to stay shut down until the mark is moved, 3 or more

$ado_practiceLooking = false;

ado_add("loaded", "ado_practiceLoaded");
ado_add("joined", "ado_practiceForget");
ado_add("spawned", "ado_practiceSpawned");
ado_add("over", "ado_practiceOver");

function ado_practiceForget(%player)
{
   %player.ado_marked = false;
   %player.ado_down = 0;
}

function ado_practiceLoaded()
{
   // whole seconds, and time enough between a jump and a new mark
   $ado_practiceHold = floor($ado_practiceHold);
   if ($ado_practiceHold < 3)
      $ado_practiceHold = 3;

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      ado_practiceForget(playerManager::getPlayerNum(%i));
}

// takes the stopwatches off the players' screens
function ado_practiceClear()
{
   setHudTimer(0, 0, "", 2);
}

function ado_practiceOver()
{
   if ($ado_practiceOn)
      ado_practiceClear();
}

function ado_practiceSpawned(%vehicle, %player)
{
   %player.ado_down = 0;
   if (%player.ado_markTeam != getTeam(%vehicle))   // he has changed sides: his old mark is in the enemy's base
      %player.ado_marked = false;
   %player.ado_markTeam = getTeam(%vehicle);
   %vehicle.ado_map = $ado_serial;      // a vehicle left over from the last map does not have this number
   %vehicle.ado_since = getSimTime();
   if (!$ado_practiceOn)
      return;
   ado_practiceClock(%player);
   ado_practiceStart();
}

// the switch
function ado_practice(%on)
{
   if (%on)
   {
      ado_practiceLoaded();
      $ado_practiceOn = true;
      say(0, 1, "<F2>Practice is on.");
      ado_practiceStart();
   }
   else
   {
      $ado_practiceOn = false;
      ado_practiceClear();
      say(0, 1, "<F2>Practice is off.");
   }
}

function ado_practiceStart()
{
   if ($ado_practiceLooking)
      return;
   $ado_practiceLooking = true;
   schedule("ado_practiceLook(" @ $ado_serial @ ");", 1);
}

// Once a second while somebody is in the field: the game calls no function when a player shuts down.
function ado_practiceLook(%serial)
{
   if (!ado_alive(%serial))
      return;
   $ado_practiceLooking = false;
   if (!$ado_practiceOn)
      return;

   %living = 0;
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %vehicle = playerManager::playerNumToVehicleId(%player);
      if (ado_practiceDrives(%vehicle))
      {
         %living++;
         ado_practiceOne(%player, %vehicle);
      }
      else
         %player.ado_down = 0;
   }

   // the next drop-in starts it again
   if (%living > 0)
      ado_practiceStart();
}

function ado_practiceDrives(%vehicle)
{
   if (%vehicle && isObject(%vehicle))
   {
      if (!isGroupDestroyed(%vehicle))
         return true;
   }
   return false;
}

function ado_practiceOne(%player, %vehicle)
{
   if (%vehicle.ado_map != $ado_serial)
      return;

   // Nothing before it was seen powered up, and not at once: a new vehicle may not stand at its place yet
   if (!%vehicle.ado_awake)
   {
      if (isShutdown(%vehicle) || getSimTime() - %vehicle.ado_since < 0.5)
         return;
      %vehicle.ado_awake = true;
   }

   if (!%player.ado_marked)
   {
      ado_practiceMark(%player, %vehicle);
      ado_practiceClock(%player);
      say(%player, 1, "<F2>Practice: shut down and power up (reactor key, usually Numpad Enter) to jump back to your mark, repaired and reloaded. Stay down " @ $ado_practiceHold @ " seconds to move the mark.");
   }

   if (isShutdown(%vehicle))
   {
      %player.ado_down++;
      if (%player.ado_down == $ado_practiceHold)
      {
         if (ado_practiceFlag(%player, %vehicle))
            return;
         ado_practiceMark(%player, %vehicle);
         ado_practiceRepair(%player, %vehicle, 0);
         say(%player, 1, "<F2>Your mark is here now.");
      }
      return;
   }

   if (%player.ado_down > 0)
   {
      if (%player.ado_down < $ado_practiceHold)
         ado_practiceJump(%player, %vehicle);
      else
         ado_practiceClock(%player);
      %player.ado_down = 0;
   }
}

function ado_practiceMark(%player, %vehicle)
{
   %player.ado_markX = getPosition(%vehicle, x);
   %player.ado_markY = getPosition(%vehicle, y);
   %player.ado_markZ = getPosition(%vehicle, z);
   %player.ado_marked = true;
}

function ado_practiceClock(%player)
{
   %player.ado_from = getSimTime();
   setHudTimer(0, 1, "Practice", 2, %player);
}

// Carrying a flag? Stock CTFstdLib.cs keeps it on the vehicle under this name.
function ado_practiceFlag(%player, %vehicle)
{
   if (dataRetrieve(%vehicle, "hasFlag") == "")
      return false;
   say(%player, 1, "<F2>Not while you carry a flag.");
   return true;
}

function ado_practiceJump(%player, %vehicle)
{
   if (ado_practiceFlag(%player, %vehicle))
      return;
   %seconds = floor(getSimTime() - %player.ado_from + 0.5);

   // the height too: a mark may be on a building. 3 m above it, chosen here
   setPosition(%vehicle, %player.ado_markX, %player.ado_markY, %player.ado_markZ + 3);
   ado_practiceRepair(%player, %vehicle, 0);
   ado_practiceClock(%player);
   say(%player, 1, "<F2>Back at your mark after " @ %seconds @ " seconds.");
}

// Rock's way: eight repairs a tenth of a second apart, then the ammunition
function ado_practiceRepair(%player, %vehicle, %n)
{
   // he may have died or left in the meantime
   if (playerManager::playerNumToVehicleId(%player) != %vehicle)
      return;
   if (!ado_practiceDrives(%vehicle))
      return;
   if (%n >= 8)
   {
      reloadObject(%vehicle, 50000);
      return;
   }
   healObject(%vehicle, 50000);
   schedule("ado_practiceRepair(" @ %player @ ", " @ %vehicle @ ", " @ %n + 1 @ ");", 0.1);
}
