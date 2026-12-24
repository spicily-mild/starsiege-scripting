// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs movingSwarmStdLib.cs,
// not included with this file. The copy this script was made for has the sha256
// becee525776e68b8bd23287c8f8a95e455bad42db20c6e2a19d44662d60747a0
// (movingSwarmStdLib.cs names no version, author or date in its own text.)
//
// Swarm map script. Save it as swarm_titan_run2.cs beside swarm_titan_run2.mis.
// movingSwarmStdLib.cs's setDefaultMissionOptions() sets TeamPlay true with Blue and Purple; a
// dedicated server does not run it: set TeamPlay TRUE and those teams in its config.
// movingSwarmStdLib.cs says:
// Don't forget to move the overhead map.  This should be defined in
// the map script where centerX and CenterY are the values

// before the exec: the library's rules text is made from it when the library is exec'd
$missionName = "swarm_titan_run2";

exec("movingSwarmStdLib.cs");

//----------------------------------
//--- Default variable settings ----
//==================================
// after the exec: the library sets each of these at its top level
$winScore = 150;
$movingSphereSpeed = 100;

//============================
//--------MOVE THE MAP--------
//============================
$server::HudMapViewOffsetX = 0;
$server::HudMapViewOffsetY = 0;
