// map_middle.cs - the middle of the map, for any map script
// SERVER PART RUN ON 1.000; CLIENT PART NOT RUN.
// The run (retail 1.000 server, a flat test map, nobody joined): with no offset set the functions gave 0 0 and the
// ground's height there; with $server::HudMapViewOffsetX = -1500 and ...Y = 2500 at the map's top level (the values of
// DM_Heavens_Peak.cs) they gave -1500 2500; claude_placeFromMiddle(%v, 0, 300, 5, 0) put a Herc 300 m north of the
// middle in both, claude_distanceFromMiddle() read 300, claude_isInHudMapArea() true at the middle and false 5000 m
// east [R, 1.000]. Not run: where a client's HUD map shows that Herc.
//
// What it rests on:
// - stock stdlib.cs, loadMission(): sets $server::HudMapViewOffsetX and $server::HudMapViewOffsetY to 0, then execs
//   the map script (which may set them), then passes them to setHudMapViewOffset() [S]. So, from the map script's
//   top level on, the two globals hold the centre the map maker gave the HUD map (the satellite map).
// - Stock maps that move it: DM_Heavens_Peak.cs (-1500 2500), DM_Twin_Siege.cs (7500 -6000) [S]. The community calls
//   it the map's centre: "Moves the map center" (SS function.doc), "They change the center point of the SAT Map"
//   (Super Powio's Terrain Exporter, M.I.B.); DM_BootHill.cs sets it from an object named Origin [C].
// - The Terrain Exporter: the HUD map shows 8192 m by 8192 m around that centre; the terrain's main area is
//   -4096 to 4096 on both axes, and it repeats outside [C]. North is +y [C]. getTerrainHeight() is negative where
//   there is no terrain [C].
//
// Use: exec("map_middle.cs"); from the map script, then call these in onMissionLoad() or later (the map's objects,
// and a vehicle to place, exist only from then on). Server side.

// The middle's x and y: the HUD map's centre, 0 0 where the map does not move it (the stock default).
function claude_mapMiddleX()
{
   return $server::HudMapViewOffsetX + 0;
}

function claude_mapMiddleY()
{
   return $server::HudMapViewOffsetY + 0;
}

// The ground's height at the middle.
function claude_mapMiddleZ()
{
   return getTerrainHeight(claude_mapMiddleX(), claude_mapMiddleY());
}

// Put an object %east metres east and %north metres north of the middle (negative: west, south),
// %above metres above the ground there, facing %heading degrees (0 = north).
function claude_placeFromMiddle(%obj, %east, %north, %above, %heading)
{
   %x = claude_mapMiddleX() + %east;
   %y = claude_mapMiddleY() + %north;
   %z = getTerrainHeight(%x, %y) + %above;
   setPosition(%obj, %x, %y, %z, %heading + 0);
   return %z;
}

// Order an AI vehicle to guard the point %east, %north metres from the middle, on the ground there.
function claude_guardFromMiddle(%vehicleId, %east, %north)
{
   %x = claude_mapMiddleX() + %east;
   %y = claude_mapMiddleY() + %north;
   order(%vehicleId, Guard, %x, %y, getTerrainHeight(%x, %y));
}

// How far an object is from the middle, on the ground plane (metres).
function claude_distanceFromMiddle(%obj)
{
   %dx = getPosition(%obj, x) - claude_mapMiddleX();
   %dy = getPosition(%obj, y) - claude_mapMiddleY();
   return sqrt(%dx * %dx + %dy * %dy);
}

// True when x, y lies inside the square the HUD map shows (4096 m to each side of the middle).
function claude_isInHudMapArea(%x, %y)
{
   %dx = %x - claude_mapMiddleX();
   %dy = %y - claude_mapMiddleY();
   if (%dx < -4096 || %dx > 4096 || %dy < -4096 || %dy > 4096)
      return false;
   return true;
}
