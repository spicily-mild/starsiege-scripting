// FILENAME: horsemenNavs.cs
//
// Rock's Four Horsemen 1.1 on any map. His game drives from base to base, and it finds a base by a nav marker in the
// map's group YellowBase, RedBase, BlueBase or PurpleBase. On a map that has none its search for the next one never
// ends (read in the script). This file makes the missing groups and markers just before his game looks for them.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-22; 2026-12-24: drop points without a name
//
// Four Horsemen is Rock's (rockshq.com, version 1.1, 17 February 2002). None of his files is here, none is changed.
// You need his RocksFourHorsemen.zip, set up as his RocksGameScripts.doc says. Then put this file beside his, in the
// folder RocksStuff, and write this as the very last line of the server file, Rocks4HServer.cs, below the line that
// loads RocksStuff\\RocksHorsemen.cs:
//      exec("RocksStuff\\horsemenNavs.cs");
// README.md has the steps one by one, what the console then shows, and which maps to leave out.
//
// ADDING A MAP: one line per base, in the list below. Take four places far apart, on open ground:
//      hmn_place("DM_My_Map", "YellowBase", x, y);
// The map's name is its file name without .mis; big and small letters are the same. His Horsemen come down in the
// middle of the four places and drive to points 0.6 of the way out to each: keep that ground free of buildings too.
//
// WHAT IT REPLACES, AND HOW
//   * EXTMissionStart(), one of the functions Rock made for such extensions. His has one line, the call of
//     Rocks4HMissionStart(). The one below makes that call too, after the bases are there. No callback of the game is
//     defined here.
//   * It runs when his does: on the first map when the first player joins, after a map change when the first vehicle
//     drops in. The map is loaded by then.
//   * A new object's place reads as 0 0 0 for a moment. So a second later his own functions measure the bases once
//     more. His first use of what they find comes 5 seconds after the start.
//   * A group that is there but has no marker (stock DM_Mercury_Rising) gets a marker, not a second group of that name:
//     a path finds only the first of two. Dynamix keeps a nav marker in such groups too (stock CTFstdLib.cs).
//   * A new group YellowBase could mislead a map script that asks whether there is one: use deathmatch maps.

$hmn_base[0] = "YellowBase";    // the four names his RocksMakeAreaNavs() asks for
$hmn_base[1] = "RedBase";
$hmn_base[2] = "BlueBase";
$hmn_base[3] = "PurpleBase";

$hmn_maxDrops = 100;            // chosen here: drop points looked at, at most (stock deathmatch maps: 17 to 32)
$hmn_maxWalk = 1000;            // chosen here: objects looked at in one search for drop points, at most
$hmn_small = 0.1;               // chosen here: km. Drop points that all lie within this of their middle are one place.
                                // Small on purpose: in an arena a drop point is safer than a ring whose markers
                                // stand 800 m out; his Horsemen would then drive about 480 m from the middle

// ---- the list of maps ----
function hmn_place(%map, %base, %x, %y)
{
   $hmn_listed[%map] = true;
   $hmn_listX[%map, %base] = %x;
   $hmn_listY[%map, %base] = %y;
}

// The zen pad, the ammunition pad and the healing pad of the map, and a drop point in the east
hmn_place("DM_Impact", "YellowBase", -736, 768);
hmn_place("DM_Impact", "RedBase", -239, -526);
hmn_place("DM_Impact", "BlueBase", 143, 944);
hmn_place("DM_Impact", "PurpleBase", 1701, 18);

// The four bases of the map; its own nav markers for them stand in another group
hmn_place("DM_Mercury_Rising", "YellowBase", 1864, 2099);
hmn_place("DM_Mercury_Rising", "RedBase", 1738, 5461);
hmn_place("DM_Mercury_Rising", "BlueBase", -1521, 3916);
hmn_place("DM_Mercury_Rising", "PurpleBase", -671, 1350);

// Four drop points, chosen so that the middle and the points between keep clear of the pyramids and houses: 296 and
// 121 m at the nearest. The zen pads of this map would send the Horsemen through them. Slopes were not looked at.
hmn_place("DM_Sacrifice_to_Bast", "YellowBase", 513, 1244);
hmn_place("DM_Sacrifice_to_Bast", "RedBase", 1257, -937);
hmn_place("DM_Sacrifice_to_Bast", "BlueBase", 2038, 1076);
hmn_place("DM_Sacrifice_to_Bast", "PurpleBase", 2359, -511);

// ---- the places of this map ----
// Square of the distance in kilometres. In metres it would pass 999,999, and such a number is kept as 1.2e+06.
function hmn_far(%x1, %y1, %x2, %y2)
{
   %dx = (%x1 - %x2) / 1000;
   %dy = (%y1 - %y2) / 1000;
   return %dx * %dx + %dy * %dy;
}

function hmn_addSpot(%x, %y)
{
   $hmn_spotX[$hmn_spots] = %x;
   $hmn_spotY[$hmn_spots] = %y;
   $hmn_spots = $hmn_spots + 1;
}

// A place that reads as 0 0 or as nothing is an empty group, not a drop point. One that really stands there is lost too.
function hmn_addDrop(%drop)
{
   %x = getPosition(%drop, x);
   %y = getPosition(%drop, y);
   if (%x == 0 && %y == 0)
      return;
   $hmn_dropX[$hmn_drops] = %x;
   $hmn_dropY[$hmn_drops] = %y;
   $hmn_drops = $hmn_drops + 1;
}

// A drop point, or a group with more of them inside. What a group reads as its place is not known, so it must not be
// taken for a drop point. An object with nothing in it gives 0 here (so asked in Starsiege Nova's Nova_GuiLib.cs).
function hmn_take(%object, %depth)
{
   if (getNextObject(%object, 0) == 0)
   {
      if ($hmn_drops < $hmn_maxDrops)
         hmn_addDrop(%object);
   }
   else if (%depth > 0)
      hmn_dropsIn(%object, %depth - 1);
}

// The drop points of one group and of the groups in it. The count ends the walk also if a group should never end.
function hmn_dropsIn(%group, %depth)
{
   if (!isObject(%group))
      return;
   %drop = getNextObject(%group, 0);
   while (%drop != 0 && $hmn_steps < $hmn_maxWalk)
   {
      $hmn_steps = $hmn_steps + 1;
      hmn_take(%drop, %depth);
      %drop = getNextObject(%group, %drop);
   }
}

// Drop points that lie in no group: dropPoint1, DropPoint2 ... or a group of such a name, and the copies without a name
// right behind one. The console prints a line "GetTeam: Object ... is not a vehicle or staticshape" for each copy.
function hmn_looseDrops()
{
   %object = getNextObject("MissionGroup", 0);
   for (%i = 0; %i < $hmn_maxWalk && %object != 0; %i++)
   {
      %name = getObjectName(%object);
      %start = strAlign(9, left, %name);
      // The editor's copies of a drop point have no name and come right behind it. A building without a name cannot be
      // told from them; other shapes can: they have a team, or none (False), where a drop point should read Neutral
      // (worked out, not seen in the game; if it does not, the copies are not found, no more)
      if (%copy && %name == false)
         %copy = (getTeam(%object) == "Neutral");
      else
         %copy = ((%start == "dropPoint" || %start == "DropPoint") && strlen(%name) < 14);
      if (%copy)
         hmn_take(%object, 2);          // 14 letters and more: DropPointGroup, DropPointGroup1
      %object = getNextObject("MissionGroup", %object);
   }
}

function hmn_findDrops()
{
   $hmn_drops = 0;
   $hmn_steps = 0;
   hmn_dropsIn("MissionGroup/DropPointGroup", 2);       // the one that deathmatch uses
   if ($hmn_drops < 2)
   {
      for (%i = 1; %i < 5; %i++)
         hmn_dropsIn("MissionGroup/DropPointGroup" @ %i, 2);
   }
   if ($hmn_drops < 2)
      hmn_dropsIn("MissionGroup/DropPoints", 2);        // the group that the editor's New Mission makes
   if ($hmn_drops < 2)
      hmn_dropsIn("MissionGroup/Drop Points", 2);
   if ($hmn_drops < 2)
      hmn_looseDrops();
}

// The middle of the drop points, and half the width of the ground they cover, in kilometres.
function hmn_measure()
{
   $hmn_midX = $server::HudMapViewOffsetX + 0;          // no drop point at all: the middle of the HUD map
   $hmn_midY = $server::HudMapViewOffsetY + 0;
   $hmn_half = 0;
   if ($hmn_drops == 0)
      return;
   %minX = $hmn_dropX[0];
   %maxX = %minX;
   %minY = $hmn_dropY[0];
   %maxY = %minY;
   for (%i = 1; %i < $hmn_drops; %i++)
   {
      if ($hmn_dropX[%i] < %minX) %minX = $hmn_dropX[%i];
      if ($hmn_dropX[%i] > %maxX) %maxX = $hmn_dropX[%i];
      if ($hmn_dropY[%i] < %minY) %minY = $hmn_dropY[%i];
      if ($hmn_dropY[%i] > %maxY) %maxY = $hmn_dropY[%i];
   }
   $hmn_midX = (%minX + %maxX) / 2;
   $hmn_midY = (%minY + %maxY) / 2;
   $hmn_half = (%maxX - %minX) / 2000;
   if ((%maxY - %minY) / 2000 > $hmn_half)
      $hmn_half = (%maxY - %minY) / 2000;
}

// The drop point farthest from every spot so far; the first time, the one farthest from the middle. -1: none is left.
// Chosen here, as in map_hints.py: none nearer to the middle than a fourth of the half width, no two nearer to each
// other than half of it.
function hmn_nextDrop()
{
   %square = $hmn_half * $hmn_half;
   %best = -1;
   %take = -1;
   for (%i = 0; %i < $hmn_drops; %i++)
   {
      %near = hmn_far($hmn_dropX[%i], $hmn_dropY[%i], $hmn_midX, $hmn_midY);
      %good = (%near >= %square / 16);
      for (%j = 0; %j < $hmn_spots; %j++)
      {
         %d = hmn_far($hmn_dropX[%i], $hmn_dropY[%i], $hmn_spotX[%j], $hmn_spotY[%j]);
         if (%j == 0 || %d < %near) %near = %d;
         if (%d < %square / 4) %good = false;
      }
      if (%good && %near > %best)
      {
         %best = %near;
         %take = %i;
      }
   }
   return %take;
}

// East, north, west and south of a point, as far as his attack distance.
function hmn_ring(%x, %y)
{
   %r = $Rocks4HDistance;
   hmn_addSpot(%x + %r, %y);
   hmn_addSpot(%x, %y + %r);
   hmn_addSpot(%x - %r, %y);
   hmn_addSpot(%x, %y - %r);
}

// Adds spots until there are four, or no drop point is left that is far enough from the others.
function hmn_chooseSpots()
{
   hmn_findDrops();
   hmn_measure();
   if ($hmn_half > $hmn_small)
   {
      for (%i = $hmn_spots; %i < 4; %i++)
      {
         %take = hmn_nextDrop();
         if (%take >= 0)
            hmn_addSpot($hmn_dropX[%take], $hmn_dropY[%take]);
      }
   }
   if ($hmn_spots < 2)
   {
      echo("horsemenNavs: of " @ $hmn_drops @ " drop points no two are far enough apart: the bases stand in a ring");
      if ($hmn_spots == 1)
         hmn_ring($hmn_spotX[0], $hmn_spotY[0]);
      else
         hmn_ring($hmn_midX, $hmn_midY);
   }
}

// ---- the bases ----
// One hidden marker in the base's group; the group too, when the map has none. The marker as in his RocksMakeNav().
function hmn_makeBase(%base, %x, %y)
{
   %path = "MissionGroup/" @ %base;
   if (isObject(%path))
      %group = getObjectId(%path);
   else
   {
      %group = newObject(%base, SimGroup);
      addToSet("MissionGroup", %group);                 // so it goes with the map at the next one
   }
   %nav = newObject("navHorsemen", ESNavMarker);        // his RocksGetBaseNav() wants a name that begins with nav
   addToSet(%group, %nav);
   setPosition(%nav, %x, %y, getTerrainHeight(%x, %y));
   setTeam(%nav, $RocksAITeam);
   setNavMarker(%nav, false);                           // players do not see it
   echo("horsemenNavs: " @ %base @ " at " @ %x @ " " @ %y);
}

// Makes what this map lacks. Returns how many bases it made.
function hmn_makeBases()
{
   %map = $server::Mission;
   $hmn_spots = 0;
   for (%i = 0; %i < 4; %i++)
   {
      %nav = RocksGetBaseNav($hmn_base[%i]);            // cs_lint: ok, in RocksHorsemen.cs: his own look
      $hmn_has[%i] = false;
      if (%nav)
      {
         $hmn_has[%i] = true;
         hmn_addSpot(getPosition(%nav, x), getPosition(%nav, y));
      }
   }
   %found = $hmn_spots;
   %made = 0;
   if (%found < 2 && !$hmn_listed[%map])
      hmn_chooseSpots();
   %next = %found;                                      // the spots from here on are new ones
   for (%i = 0; %i < 4; %i++)
   {
      if (!$hmn_has[%i] && $hmn_listed[%map] && $hmn_listX[%map, $hmn_base[%i]] != "")
      {
         hmn_makeBase($hmn_base[%i], $hmn_listX[%map, $hmn_base[%i]], $hmn_listY[%map, $hmn_base[%i]]);
         %made++;
      }
      if (!$hmn_has[%i] && !$hmn_listed[%map] && %next < $hmn_spots)
      {
         hmn_makeBase($hmn_base[%i], $hmn_spotX[%next], $hmn_spotY[%next]);
         %next++;
         %made++;
      }
   }
   echo("horsemenNavs: " @ %map @ ": " @ %found @ " bases found, " @ %made @ " made");
   return %made;
}

// A second later the new markers can be measured: his own functions make his route once more. Then the last look: with
// fewer than three nav points, the middle and two more, there is no route, and with one alone the server would hang.
function hmn_lookAgain(%made)
{
   if (%made > 0)
   {
      RocksDeleteNavPoints();                           // cs_lint: ok, in RocksHorsemen.cs
      $RocksCenterX = RocksFindCenterX();               // cs_lint: ok, in RocksHorsemen.cs
      $RocksCenterY = RocksFindCenterY();               // cs_lint: ok, in RocksHorsemen.cs
      RocksMakeAreaNavs($RocksCenterX, $RocksCenterY);  // cs_lint: ok, in RocksHorsemen.cs
   }
   if ($RocksNavCount < 3)
   {
      echo("horsemenNavs: fewer than two bases: check the names in the list. The Horsemen drive in a ring instead");
      hmn_findDrops();
      hmn_measure();
      RocksDeleteNavPoints();                           // cs_lint: ok, in RocksHorsemen.cs
      $RocksCenterX = $hmn_midX;
      $RocksCenterY = $hmn_midY;
      RocksMakePerimeterNavs($RocksCenterX, $RocksCenterY, $Rocks4HDistance);   // cs_lint: ok, in RocksHorsemen.cs
   }
   echo("horsemenNavs: " @ $RocksNavCount @ " nav points round " @ $RocksCenterX @ " " @ $RocksCenterY);
}

// ---- the hook ----
if ($Rocks4HVersion == "")
   echo("horsemenNavs: RocksHorsemen.cs is not loaded. Load it first; nothing is done now.");
else
{
   function EXTMissionStart()
   {
      if (!isObject("MissionCleanup"))
      {
         // The map is still being loaded: a vehicle placed in the map came first. stdlib.cs makes MissionCleanup right
         // after the map's objects. Wait for the next join or vehicle.
         $RocksMissionFlag = 0;
         return;
      }
      %made = hmn_makeBases();

      Rocks4HMissionStart();                            // cs_lint: ok, in RocksHorsemen.cs: all that his has

      schedule("hmn_lookAgain(" @ %made @ ");", 1);
   }
}
