// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A cinematic: a scene that plays by itself. Save it as cin_arrival.cs beside cin_arrival.mis.
// Host it with Create Game: on a dedicated server nothing starts it.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |   0.0 |  12.1 | camera path path1
//      |       |       |    2.0  cin_hc_01.wav
//    2 |  12.1 | 25.35 | camera path path2
//      |       |       |    15.1  cin_hc_02.wav
//    3 | 25.35 |  36.1 | fly-by of MissionGroup/lander/herc1
// It ends in black, at 36.1.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path1, a camera path (the name of its Camera Path Rep)
//   path2, a camera path (the name of its Camera Path Rep)
//   MissionGroup/lander
//   MissionGroup/lander/herc1
//   MissionGroup/landing/spot1
//   MissionGroup/lander/herc2
//   MissionGroup/landing/spot2
//   MissionGroup/lander/herc3
//   MissionGroup/landing/spot3
//   MissionGroup/walkPath1
//   MissionGroup/walkPath2
// Sound files: scene3.wav,
//   cin_hc_01.wav,
//   cin_hc_02.wav

$cin_arrival_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

// The game calls this when you drop in, and again each time you close the map view: it must start only once
function onCinematicStart()
{
   if( $cin_arrival_started == true )
      return;
   $cin_arrival_started = true;

   setWidescreen(true);
   say( 0, 1, "scene3.wav" );
   order( "MissionGroup/lander", Speed, Low );

   // shot 1
   focusCamera( splineCamera, path1 );
   schedule( "say( 0, 2, \"cin_hc_01.wav\" );", 2.0 );
   schedule( "dropPod( \"MissionGroup/landing/spot1\", \"MissionGroup/lander/herc1\" );", 0.5 );
   schedule( "dropPod( \"MissionGroup/landing/spot2\", \"MissionGroup/lander/herc2\" );", 1.5 );
   schedule( "dropPod( \"MissionGroup/landing/spot3\", \"MissionGroup/lander/herc3\" );", 2.5 );
   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 11.5 );
   schedule( "focusCamera( splineCamera, path2 );", 12.1 );
}

// shot 2, from 12.1 to 25.35 seconds
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 0.5, 0, 0, 0 );
   schedule( "say( 0, 2, \"cin_hc_02.wav\" );", 3.0 );
   schedule( "order( \"MissionGroup/lander/herc1\", Guard, \"MissionGroup/walkPath1\" );", 2.5 );
   schedule( "order( \"MissionGroup/lander/herc2\", Guard, \"MissionGroup/walkPath2\" );", 5.0 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 12.0 );
   schedule( "cin_arrival_shot3();", 13.25 );
}

// shot 3, from 25.35 to 36.1 seconds
function cin_arrival_shot3()
{
   setFlybyCamera( "MissionGroup/lander/herc1", -8, 60, 0 );
   schedule( "fadeEvent( 0, in, 0.5, 0, 0, 0 );", 0.25 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 8.75 );
}
