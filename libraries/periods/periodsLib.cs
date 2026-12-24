// FILENAME: periodsLib.cs
//
// The war goes on from map to map. The first map allows only the vehicles, weapons and parts of the first period, the
// next map those of the second too, and so on. Each player reads once what is new.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; one map of a dedicated server: 2026-12-24
//
// WHAT IT NEEDS: a 1.004 server. Players need no file, and the maps are not changed. One player or sixteen.
//
// HOW TO USE IT ON A DEDICATED SERVER
//   1. Put this file in the folder multiplayer\.
//   2. Write as the LAST line of your server file:   exec("periodsLib.cs");
//      It has to be the last: it replaces the function setAllowedItems() of the server file.
//   A short server file that uses it: Server_Periods.cs. TO UNDO: take the line out again and start the server anew.
//   All maps then have the periods. For one map only, in the list of a server without that line: DM_Periods.cs shows
//   the lines the map needs. The other maps are then left alone.
//
// HOW TO USE IT IN A GAME OF YOUR OWN (the Create Game screen)
//   Write  exec("periodsLib.cs");  into the map's .cs, below the exec lines of the stock libraries. When the map is over
//   it is loaded again, with the next period. Below that line write  if ($prd_map == "") $prd_map = "DM_MyMap";  with the
//   map's file name: other maps are then left alone. An example: DM_Periods.cs. TO UNDO: start the game anew.
//
// WHAT THE GAME DOES WITH A VEHICLE THAT IS NOT ALLOWED (this script adds nothing to it but a line of text)
//   * The vehicle itself: at JOIN GAME the player gets a box, "Your Vehicle Type is not allowed on this server", and
//     stays in the wait room until he has chosen another one. (Read in 1.004's program, not seen in a run.)
//   * A weapon or a part: a vehicle that already carries it comes in with it and can use it (seen on a 1.000 server).
//     Here its player reads once a map that he carries something of a later period. Nothing is taken from him.
//   * The list in the vehicle lab is the one a player got when he joined the server. So a player who stays over a change
//     of maps finds the new vehicles in his list only after he has left and joined again. (Read in the program.) He is
//     told so.
//   * Computer vehicles are not touched by any of this.
//
// RETAIL 1.000 never calls setAllowedItems(), so there nothing changes from map to map. A map of your own can do it
//   itself: DM_Periods.cs shows the line. What it has forbidden stays forbidden on the maps after it.
//
// WITH OTHER SCRIPTS
//   * An allowVehicle(), allowWeapon() or allowComponent() line in a map's .cs runs after this and wins, on that map.
//   * Where a map loads this file, and not the server file, the periods are for that map only. At the next other map, or
//     a campaign mission, all is allowed again that stock Server_DM_ALL.cs allows. So do not put such a map into the
//     list of a server that forbids something itself, as Server_TDM.cs does.
//   * A map that defines a setAllowedItems() of its own ends the periods until the server is started again.
//   * $server::TechLevelLimit and the limits of mass and combat value count as well. Set them to 0.
//
// WHOSE WORK THIS IS
//   The idea is from the server of Dynamix's Red Baron 3-D, whose aircraft change with the days of the war.
//   Dynamix: setAllowedItems(), which stdlib.cs calls before each map, and the first line of defaultVehicles.cs ("first
//   turn them all off"). The four periods are OURS. They follow the dates in the game's encyclopedia, what the human
//   campaign hands out (missionStdLib.cs, updatePlanetInventory()) and the tech levels in the data scripts.
//   A proposal, in no script we know: a list that changes with each map.

// ---- settings: write a different value below the exec line ----

$prd_maps = 1;                         // maps in each period
$prd_again = true;                     // after the last period: true, the first one again; false, the last one stays

// $prd_loads counts the maps of this server. In the console of the server,  $prd_loads = 2;  makes the next map the third.

// ---- the library's own ----

// When a server file brings this library, no map has been loaded yet. Then the periods are for every map. loadMission()
// in stdlib.cs sets this name before it runs a map's .cs.
if ($CmdLineServer && $server::MissionFileName == "")
   $prd_all = true;

// Else: the map the periods are for. While a map is only being picked in Create Game there is no $server::Mission: the
// screen deletes every $server:: variable before it runs the map's .cs.
$prd_map = "";
if (!$prd_all)
   $prd_map = $server::Mission;

// ---- writing a list ----

// Forget the periods below. Write this first when you write periods of your own.
function prd_clear()
{
   for (%i = 0; %i < $prd_items; %i++)
      $prd_from[$prd_kind[%i], $prd_id[%i]] = "";
   $prd_items = 0;
   $prd_count = 0;
}

// A new period begins here. %when: where and when, %new: what is new in it. Each a short line that the players read.
function prd_period(%when, %new)
{
   $prd_count++;
   $prd_when[$prd_count] = %when;
   $prd_new[$prd_count] = %new;
}

// What comes with this period, up to ten numbers in a line. It stays in all the later ones.
function prd_vehicles(%a, %b, %c, %d, %e, %f, %g, %h, %i, %j)
{
   prd_ten("v", %a, %b, %c, %d, %e, %f, %g, %h, %i, %j);
}

function prd_weapons(%a, %b, %c, %d, %e, %f, %g, %h, %i, %j)
{
   prd_ten("w", %a, %b, %c, %d, %e, %f, %g, %h, %i, %j);
}

function prd_parts(%a, %b, %c, %d, %e, %f, %g, %h, %i, %j)
{
   prd_ten("c", %a, %b, %c, %d, %e, %f, %g, %h, %i, %j);
}

function prd_ten(%kind, %a, %b, %c, %d, %e, %f, %g, %h, %i, %j)
{
   prd_add(%kind, %a);
   prd_add(%kind, %b);
   prd_add(%kind, %c);
   prd_add(%kind, %d);
   prd_add(%kind, %e);
   prd_add(%kind, %f);
   prd_add(%kind, %g);
   prd_add(%kind, %h);
   prd_add(%kind, %i);
   prd_add(%kind, %j);
}

function prd_add(%kind, %id)
{
   if (!%id || $prd_from[%kind, %id])  // not given, or already there from an earlier period
      return;
   %from = $prd_count;
   if (%from < 1)                      // written above the first prd_period(): it belongs to the first one
      %from = 1;
   $prd_from[%kind, %id] = %from;
   $prd_kind[$prd_items] = %kind;
   $prd_id[$prd_items] = %id;
   $prd_items++;
}

// ---- the four periods (ours) ----
// Each vehicle finds the weapons and parts it carries from the factory in its own period or an earlier one.

prd_clear();

// The game opens in 2828, when the rebels use what they found in the Tharsis cache. The two sides have what the campaign
// hands out up to its first Knights. Weapons: human and common ones up to tech level 5. The Heavy Blaster (108, level 6)
// is here because the Dreadlock and Harabec's Predator carry it. The one MFAC (113) the campaign gives early is left out.
prd_period("Mars, 2828. Rebels against the Imperial Police.", "Human vehicles only, no Knights yet.");
prd_vehicles(1, 2, 3, 4, 5, 6, 7);                          // Terran: Apocalypse, Minotaur, Gorgon, Talon, Basilisk, Paladin, Myrmidon
prd_vehicles(30, 31, 32, 33, 41, 52);                       // Emancipator, Avenger, Dreadlock, Olympian, Harabec's Predator, Outrider Emancipator
prd_weapons(101, 102, 103, 105, 106, 107, 108, 115);        // lasers, EMP, ELF, blasters, nanite cannon
prd_weapons(116, 117, 119, 120);                            // autocannons, blast cannons
prd_weapons(124, 125, 126, 127, 128, 129, 147);             // missiles
prd_weapons(134, 135, 136);                                 // mines
prd_parts(100, 101, 102, 103, 104, 105, 106, 107, 108, 109);    // human engines
prd_parts(110, 111, 112, 113, 114);
prd_parts(200, 201, 202, 203, 204, 205);                    // human reactors
prd_parts(300, 301, 302, 303, 304, 305, 306);               // human shields
prd_parts(400, 401, 408, 409, 410, 411, 412, 413, 414);     // human sensors
prd_parts(800, 801, 802);                                   // human computers
prd_parts(810, 811, 820, 830, 831);                         // ECM, thermal diffuser, cloaks
prd_parts(840, 845, 850, 860, 865, 870, 875);               // shield parts, laser targeting, battery, capacitor, stabilizer
prd_parts(880, 885, 900, 914);                              // boosters, life support, ammo pack
prd_parts(926, 927, 928, 929, 930);                         // armor

// 2829.3851 in the encyclopedia: "Caanon arrives on Mars". Weapons of tech level 6.
prd_period("Mars, 2829. The Knights land.", "Knights' vehicles, Disrupter tank, plasma cannon, Medusa shield.");
prd_vehicles(10, 11, 12, 13, 14, 15, 16, 17);               // the eight Knights' vehicles
prd_vehicles(8);                                            // Terran Disrupter
prd_weapons(3, 110);                                        // Disrupter, plasma
prd_parts(307, 912);                                        // Medusa shield, Electrohull

// 2829.7895: "Cybrids attack Luna".
prd_period("Luna, late 2829. The Cybrids attack.", "All seven Cybrid vehicles, with Cybrid weapons and parts.");
prd_vehicles(20, 21, 22, 23, 24, 25, 26);                   // Seeker, Goad, Shepherd, Adjudicator, Executioner, Bolo, Recluse
prd_weapons(104, 109, 111, 114, 118, 121, 142);             // twin laser, particle beam, blink, nano infuser, EMC, rail, radiation
prd_weapons(130, 131, 132, 133);                            // Shrike, Arachnitrons
prd_parts(128, 129, 130, 131, 132, 133, 134, 135, 136, 137);    // Cybrid engines
prd_parts(138, 139, 140, 141, 142, 143);
prd_parts(225, 226, 227, 228, 229, 230);                    // Cybrid reactors
prd_parts(326, 327, 328, 329, 330, 331, 332, 333);          // Cybrid shields
prd_parts(426, 427, 428, 429, 430, 431, 432, 433, 434);     // Cybrid sensors
prd_parts(805, 806, 807, 812, 813);                         // Cybrid computers, ECM

// 2832.4789: the last battle, on Pluto. Now all is allowed that stock Server_TDM.cs allows of weapons and parts, and
// every vehicle of stock defaultVehicles.cs that a player can choose.
prd_period("Pluto, 2832. The last battle.", "Metagen and Platinum Guard vehicles, Quantum Gun, MFAC, SMART Gun, Quicksilver armor.");
prd_vehicles(35, 36, 37, 55, 56);                           // Metagen Seeker, Goad, Shepherd; Platinum Guard Adjudicator, Executioner
prd_weapons(112, 113, 150);
prd_parts(115, 890, 910, 931);                              // largest human engine, NanoRepair, Agrav Generator, Quicksilver

// ---- before each map ----

// stdlib.cs (1.004) calls this in loadMission(), just before it runs the map's .cs
function setAllowedItems()
{
   $prd_serial++;                      // ends the looks of the map before
   if (!$prd_all && (!isMultiplayer() || ($prd_map != "" && $server::Mission != $prd_map)))
   {
      prd_giveBack();                  // a campaign mission or another map after the map with the periods: this function
      return;                          // is still there, and loadMission() calls it
   }
   if ($prd_count < 1)
   {
      echo("periodsLib: there is no period in the list, so nothing is changed");
      return;
   }
   %maps = $prd_maps;
   if (%maps < 1)
      %maps = 1;
   if ($prd_loads < 0)
      $prd_loads = 0;
   %n = floor($prd_loads / %maps);
   if (%n >= $prd_count)
   {
      if ($prd_again)
         %n = %n % $prd_count;
      else
         %n = $prd_count - 1;
   }
   $prd_loads++;
   $prd_now = %n + 1;
   $prd_text = "Period " @ $prd_now @ " of " @ $prd_count @ ": " @ $prd_when[$prd_now];
   $prd_info = $prd_text @ "\n" @ $prd_new[$prd_now];       // for a setGameInfo() of your own
   echo("periodsLib: ", $prd_text);

   allowVehicle(all, false);           // as defaultVehicles.cs: first turn them all off
   allowWeapon(all, false);
   allowComponent(all, false);
   for (%i = 0; %i < $prd_items; %i++)
   {
      %id = $prd_id[%i];
      %kind = $prd_kind[%i];
      if ($prd_from[%kind, %id] <= $prd_now)
      {
         if (%kind == "v")
            allowVehicle(%id, true);
         else if (%kind == "w")
            allowWeapon(%id, true);
         else
            allowComponent(%id, true);
      }
   }

   // The maps' own callbacks would tell when somebody joins or drops in, but no map is changed here: so a look every 10
   // seconds. A dedicated server sets its clock to 0 at a load and then lets it jump to the time it has been up. So there
   // the first look is asked for by the time of the last one before the load, or it would run too early, and many times.
   // After a map without the periods that time is not known: there the map itself asks, prd_onMissionStart().
   %wait = 30;
   if ($CmdLineServer)
   {
      if (!$prd_all)
         return;
      %wait += $prd_clock;
   }
   schedule("prd_look(" @ $prd_serial @ ", 0);", %wait);
}

// The last line of a map's onMissionStart(), for a dedicated server that has the periods on this map only. The clock is
// right by then: the first player has dropped in. Everywhere else this does nothing.
function prd_onMissionStart()
{
   if ($CmdLineServer && !$prd_all)
      schedule("prd_look(" @ $prd_serial @ ", 0);", 10);
}

// What stock Server_DM_ALL.cs allows. A dedicated server gets it before each map without the periods, as from its own
// server file. A hosted game once: Create Game itself sets the vehicles anew, but not the weapons and parts.
function prd_giveBack()
{
   if ($prd_now == "" && !$CmdLineServer)
      return;
   $prd_now = "";
   if ($version == "V 001.000r")
      allowVehicle(all, true);         // it has no defaultVehicles.cs; as its own setDefaultMissionItems()
   else
      exec("defaultVehicles.cs");
   allowWeapon(all, true);
   allowComponent(all, true);
}

// ---- what a player reads ----

function prd_look(%serial, %empty)
{
   if (%serial != $prd_serial || (!$prd_all && $server::Mission != $prd_map))      // of the map before
      return;
   $prd_clock = getSimTime();
   %count = playerManager::getPlayerCount();
   if (%count > 0)
      %empty = 0;
   else
      %empty++;
   if (%empty > 5 && !$CmdLineServer)  // a game of one's own that is over
      return;
   schedule("prd_look(" @ %serial @ ", " @ %empty @ ");", 10);

   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      prd_tell(%player);
      prd_check(%player);
   }
}

// Once to each player, and again when the period has changed.
function prd_tell(%player)
{
   %before = %player.prd_period;       // empty: he has joined since
   if (%before == $prd_now)
      return;
   %player.prd_period = $prd_now;
   if (!%before)
      say(%player, 0, $prd_text @ " " @ $prd_new[$prd_now]);
   else if (%before < $prd_now)
      say(%player, 0, $prd_text @ " New: " @ $prd_new[$prd_now] @ " To see them in your vehicle list, leave the server and join again.");
   else
      say(%player, 0, $prd_text @ " The war begins again: " @ $prd_new[$prd_now] @ " If your vehicle is refused, choose an older one.");
}

// Each vehicle once, and a line to its player once a map. The walk is stock's own, vehicle::salvage() in missionStdLib.cs.
function prd_check(%player)
{
   if (%player.prd_warned == $prd_serial)
      return;
   %vehicle = playerManager::playerNumToVehicleId(%player);
   if (!%vehicle || !isObject(%vehicle))
      return;
   if (playerManager::vehicleIdToPlayerNum(%vehicle) != %player || %vehicle.prd_seen)
      return;
   %vehicle.prd_seen = 1;

   %late = 0;
   %count = getWeaponCount(%vehicle);
   for (%i = 0; %i < %count; %i++)
      %late += prd_isLate("w", getWeaponId(%vehicle, %i));
   %count = getComponentCount(%vehicle);
   for (%i = 0; %i < %count; %i++)
      %late += prd_isLate("c", getComponentId(%vehicle, %i));
   if (%late > 0)
   {
      %player.prd_warned = $prd_serial;
      say(%player, 0, "Your vehicle carries weapons or parts that are not of this period (" @ %late @ "). Please change them in the vehicle lab.");
   }
}

function prd_isLate(%kind, %id)
{
   if (!%id)                           // an empty place
      return 0;
   %from = $prd_from[%kind, %id];
   if (%from && %from <= $prd_now)
      return 0;
   return 1;
}
