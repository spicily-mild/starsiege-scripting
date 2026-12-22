// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs movingSwarmStdLib.cs,
// not included with this file. The copy this script was made for has the sha256
// becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0
// (movingSwarmStdLib.cs names no version, author or date in its own text.)
//
// Swarm map script. Save it as SWARM_Rolling.cs beside SWARM_Rolling.mis.
// movingSwarmStdLib.cs's setDefaultMissionOptions() sets TeamPlay true with Blue and Purple; a
// dedicated server does not run it: set TeamPlay TRUE and those teams in its config.
// movingSwarmStdLib.cs says:
// Don't forget to move the overhead map.  This should be defined in
// the map script where centerX and CenterY are the values

// before the exec: the library's rules text is made from it when the library is exec'd
$missionName = "SWARM_Rolling";

exec("movingSwarmStdLib.cs");

//----------------------------------
//--- Default variable settings ----
//==================================
// after the exec: the library sets each of these at its top level
$winScore = 100;
$dropRadius = 450;
$warningDistance = 800;
$warningBuffer = 0;
$movingSphereSpeed = 0;

//============================
//--------MOVE THE MAP--------
//============================
$server::HudMapViewOffsetX = -2576;
$server::HudMapViewOffsetY = 2111;
