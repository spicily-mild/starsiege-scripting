// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A scene inside a mission. This is no script of its own: copy the lines below this head into your mission's script,
// and call  cin_scene_play();  where the scene shall begin. It plays once in a mission.
// It takes the view of every player. It is meant for a mission with one.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |  1.25 |  8.25 | fly-by of MissionGroup/scene/herc1
//    2 |  8.25 | 20.25 | camera path path1
//      |       |       |    8.25  won.wav
// Then the mission ends and the debriefing comes, at 20.75. The primary objectives decide whether it is won:
// set each one's status to *IDSTR_OBJ_COMPLETED before you call cin_scene_play();
//
// What the map must hold, with these very names:
//   path1, a camera path (the name of its Camera Path Rep)
//   MissionGroup/scene/herc1
// Sound files: won.wav

$cin_scene_started = false;

function cin_scene_play()
{
   if( $cin_scene_started == true )
      return;
   $cin_scene_started = true;

   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 0.5 );
   // shot 1
   schedule( "setFlybyCamera( \"MissionGroup/scene/herc1\", -20, 80, 30 );", 1.25 );
   schedule( "cameraLockFocus(true);", 1.3 );
   schedule( "fadeEvent( 0, in, 0.5, 0, 0, 0 );", 1.5 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 6.75 );
   schedule( "focusCamera( splineCamera, path1 );", 8.25 );

   // the way back. It does not wait for the camera: it comes even if the player has left the scene by the map view
   schedule( "cin_scene_end();", 19.25 );
}

// shot 2, from 8.25 to 20.25 seconds
function path1::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
   say( 0, 2, "won.wav" );
}

// ends the mission
function cin_scene_end()
{
   fadeEvent( 0, out, 1.0, 1, 1, 1 );
   schedule( "cameraLockFocus(false);", 1.0 );
   schedule( "forceToDebrief();", 1.5 );
}
