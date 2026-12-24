// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A cinematic: a scene that plays by itself. Save it as cin_scene.cs beside cin_scene.mis.
// Host it with Create Game: on a dedicated server nothing starts it.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |   0.0 |  10.0 | camera path path1
// It ends in black, at 10.0.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path1, a camera path (the name of its Camera Path Rep)

$cin_scene_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

// The game calls this when you drop in, and again each time you close the map view: it must start only once
function onCinematicStart()
{
   if( $cin_scene_started == true )
      return;
   $cin_scene_started = true;

   setWidescreen(true);

   // shot 1
   focusCamera( splineCamera, path1 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 9.0 );
}
