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
//    1 |   0.0 |  30.0 | camera path path1
//      |       |       |    0.0  one.wav
//      |       |       |    1.99  two.wav
//      |       |       |    3.0  three.wav
//      |       |       |    point 3 + 25.0  late.wav
//    2 |  30.0 |  42.0 | camera path path2
// It ends in black, at 42.0.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path1, a camera path (the name of its Camera Path Rep)
//   path2, a camera path (the name of its Camera Path Rep)
//   MissionGroup/door
// Sound files: one.wav,
//   two.wav,
//   three.wav,
//   late.wav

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
   say( 0, 2, "one.wav" );
   schedule( "say( 0, 2, \"two.wav\" );", 1.99 );
   schedule( "say( 0, 3, \"three.wav\" );", 3.0 );
   schedule( "focusCamera( splineCamera, path2 );", 30.0 );
}

// shot 1: the camera is at point 3
function path1::camera::waypoint3( %this )
{
   schedule( "say( 0, 2, \"late.wav\" );", 25.0 );
}

// shot 2, from 30.0 to 42.0 seconds
function path2::camera::waypoint1( %this )
{
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 11.0 );
}

// shot 2: the camera is at point 3
function path2::camera::waypoint3( %this )
{
   playAnimSequence( "MissionGroup/door", 0.0, 1.0 );
}
