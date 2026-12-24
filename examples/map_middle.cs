// map_middle.cs - the middle of the map, for any map script
// The middle of a map is the centre the map maker gave the HUD map: $server::HudMapViewOffsetX and
// $server::HudMapViewOffsetY, 0 0 where the map does not set them [S]. North is +y [C].
// [R, 1.000 server]: the functions gave the centre the map set (none, and DM_Heavens_Peak.cs's -1500 2500), and
// placed a Herc 300 m north of it. Not run: the client part (where a client's HUD map shows it).
//
// What it rests on:
// - stock stdlib.cs, loadMission(): sets $server::HudMapViewOffsetX and $server::HudMapViewOffsetY to 0, then execs
//   the map script (which may set them), then passes them to setHudMapViewOffset() [S]. So, from the map script's
//   top level on, the two globals hold the centre the map maker gave the HUD map (the satellite map).
// - Stock maps that move it: DM_Heavens_Peak.cs (-1500 2500), DM_Twin_Siege.cs (7500 -6000) [S]. The community calls
//   it the map's centre: "Moves the map center" (SS function.doc), "They change the center point of the SAT Map"
//   (Super Powio's Terrain Exporter, M.I.B.); DM_BootHill.cs sets it from an object named Origin [C].
// - The Terrain Exporter: the HUD map shows 8192 m by 8192 m around that centre; the terrain's main area is
//   -4096 to 4096 on both axes; round it lies one other area of the same size, repeated eight times, out to -12288
//   and 12288 [C]. North is +y [C]. getTerrainHeight() is negative where there is no terrain, -999 far outside
//   [R, 1.003r and 1.000].
//
// Use: exec("map_middle.cs"); from the map script, then call these in onMissionLoad() or later (the map's objects,
// and a vehicle to place, exist only from then on). Server side.

// The middle's x and y: the HUD map's centre, 0 0 where the map does not move it (the stock default).
function ss_mapMiddleX()
{
   return $server::HudMapViewOffsetX + 0;
}

function ss_mapMiddleY()
{
   return $server::HudMapViewOffsetY + 0;
}

// The ground's height at the middle.
function ss_mapMiddleZ()
{
   return getTerrainHeight(ss_mapMiddleX(), ss_mapMiddleY());
}

// Put an object %east metres east and %north metres north of the middle (negative: west, south),
// %above metres above the ground there, facing %heading degrees (0 = north).
function ss_placeFromMiddle(%obj, %east, %north, %above, %heading)
{
   %x = ss_mapMiddleX() + %east;
   %y = ss_mapMiddleY() + %north;
   %z = getTerrainHeight(%x, %y) + %above;
   setPosition(%obj, %x, %y, %z, %heading + 0);
   return %z;
}

// Order an AI vehicle to guard the point %east, %north metres from the middle, on the ground there.
function ss_guardFromMiddle(%vehicleId, %east, %north)
{
   %x = ss_mapMiddleX() + %east;
   %y = ss_mapMiddleY() + %north;
   order(%vehicleId, Guard, %x, %y, getTerrainHeight(%x, %y));
}

// How far an object is from the middle, on the ground plane (metres).
function ss_distanceFromMiddle(%obj)
{
   %dx = getPosition(%obj, x) - ss_mapMiddleX();
   %dy = getPosition(%obj, y) - ss_mapMiddleY();
   return sqrt(%dx * %dx + %dy * %dy);
}

// True when x, y lies inside the square the HUD map shows (4096 m to each side of the middle).
function ss_isInHudMapArea(%x, %y)
{
   %dx = %x - ss_mapMiddleX();
   %dy = %y - ss_mapMiddleY();
   if (%dx < -4096 || %dx > 4096 || %dy < -4096 || %dy > 4096)
      return false;
   return true;
}
