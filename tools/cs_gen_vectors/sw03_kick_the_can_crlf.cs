// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs swarmStdLib.cs,
// not included with this file. The copy this script was made for has the sha256
// 7a3b2990e1661eeae65ee428a66188858f62e8ba64035f27e97c7494a456bc8b
// (swarmStdLib.cs names no version, author or date in its own text.)
//
// Swarm map script. Save it as SWARM_Kick_Can.cs beside SWARM_Kick_Can.mis.
// swarmStdLib.cs's setDefaultMissionOptions() sets TeamPlay true with Blue and Purple; a
// dedicated server does not run it: set TeamPlay TRUE and those teams in its config.
// swarmStdLib.cs says:
// Don't forget to move the overhead map.  This should be defined in
// the map script where centerX and CenterY are the values

// before the exec: the library's rules text is made from it when the library is exec'd
$missionName = "SWARM_Kick_Can";

exec("swarmStdLib.cs");

//----------------------------------
//--- Default variable settings ----
//==================================
// after the exec: the library sets each of these at its top level
$winScore = 150;
$dropRadius = 400;
$warningDistance = 550;
$warningBuffer = 250;

//============================
//--------MOVE THE MAP--------
//============================
$server::HudMapViewOffsetX = -1203;
$server::HudMapViewOffsetY = 5493;
