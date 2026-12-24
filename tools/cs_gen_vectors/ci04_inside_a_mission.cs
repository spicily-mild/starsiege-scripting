// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A scene inside a mission. This is no script of its own: copy the lines below this head into your mission's script,
// and call  gate_play();  where the scene shall begin. It plays once in a mission.
// It takes the view of every player. It is meant for a mission with one.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |  1.25 |  11.5 | camera path path1
//      |       |       |    5.0  GEN_OC01.wav
// Then the cockpit comes back, from 12.0 on.
//
// What the map must hold, with these very names:
//   path1, a camera path (the name of its Camera Path Rep)
// Sound files: GEN_OC01.wav

$gate_started = false;

function gate_play()
{
   if( $gate_started == true )
      return;
   $gate_started = true;

   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 0.5 );
   schedule( "setWidescreen(true);", 1.0 );
   // shot 1
   schedule( "focusCamera( splineCamera, path1 );", 1.25 );
   schedule( "cameraLockFocus(true);", 1.3 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 1.5 );
   schedule( "say( 0, 2, \"GEN_OC01.wav\" );", 5.0 );

   // the way back. It does not wait for the camera: it comes even if the player has left the scene by the map view
   schedule( "gate_end();", 11.0 );
}

// gives the view back
function gate_end()
{
   fadeEvent( 0, out, 0.5, 0, 0, 0 );
   schedule( "cameraLockFocus(false);", 0.5 );
   schedule( "setPlayerCamera();", 0.75 );
   schedule( "setWidescreen(False);", 0.85 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 0, 0 );", 1.0 );
}
