// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A cinematic: a scene that plays by itself. Save it as cin_intro.cs beside cin_intro.mis.
// Host it with Create Game: on a dedicated server nothing starts it.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |   0.0 |  33.0 | camera path path1
//      |       |       |    point 2 + 0.0  cin_ha_01.wav
//      |       |       |    point 4 + 0.0  cin_ha_02.wav
//    2 |  33.0 |  41.0 | camera path path2
//      |       |       |    39.5  cin_ha_03.wav
//    3 |  41.0 |  60.0 | camera path path3
// It ends in black, at 60.0.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path1, a camera path (the name of its Camera Path Rep)
//   path2, a camera path (the name of its Camera Path Rep)
//   path3, a camera path (the name of its Camera Path Rep)
//   MissionGroup/rebelGroup1
//   MissionGroup/rebelGroup1/rebel1
//   MissionGroup/rebelPath1
//   MissionGroup/rebelGroup2
//   MissionGroup/rebelPath2
//   MissionGroup/rebelGroup3
//   MissionGroup/rebelGroup3/rebel1
//   MissionGroup/rebelPath3
//   MissionGroup/rebelGroup3/rebel2
//   MissionGroup/rebelPath4
//   MissionGroup/rebelGroup3/tank1
//   MissionGroup/rebelPath5
// Sound files: scene1.wav,
//   cin_ha_01.wav,
//   cin_ha_02.wav,
//   cin_ha_03.wav

$cin_intro_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

// The game calls this when you drop in, and again each time you close the map view: it must start only once
function onCinematicStart()
{
   if( $cin_intro_started == true )
      return;
   $cin_intro_started = true;

   setWidescreen(true);
   say( 0, 1, "scene1.wav" );
   newFormation( cin_intro_form1, 0,0,0,  0,-30,0,  0,-60,0,  0,-90,0 );
   order( "MissionGroup/rebelGroup1/rebel1", MakeLeader, true );
   order( "MissionGroup/rebelGroup1/rebel1", Speed, High );
   order( "MissionGroup/rebelGroup1", Formation, cin_intro_form1 );
   order( "MissionGroup/rebelGroup1/rebel1", Guard, "MissionGroup/rebelPath1" );

   // shot 1
   focusCamera( splineCamera, path1 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 31.5 );
   schedule( "focusCamera( splineCamera, path2 );", 33.0 );
}

// shot 1: the camera is at point 2
function path1::camera::waypoint2( %this )
{
   say( 0, 2, "cin_ha_01.wav" );
   order( "MissionGroup/rebelGroup2", Guard, "MissionGroup/rebelPath2" );
}

// shot 1: the camera is at point 4
function path1::camera::waypoint4( %this )
{
   say( 0, 2, "cin_ha_02.wav" );
}

// shot 2, from 33.0 to 41.0 seconds
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
   schedule( "say( 0, 2, \"cin_ha_03.wav\" );", 6.5 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 1.0, 0 );", 6.5 );
   schedule( "focusCamera( splineCamera, path3 );", 8.0 );
}

// shot 3, from 41.0 to 60.0 seconds
function path3::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 1.0, 0 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 17.0 );
}

// shot 3: the camera is at point 2
function path3::camera::waypoint2( %this )
{
   order( "MissionGroup/rebelGroup3", Speed, Low );
   schedule( "order( \"MissionGroup/rebelGroup3/rebel1\", Guard, \"MissionGroup/rebelPath3\" );", 1.0 );
   schedule( "order( \"MissionGroup/rebelGroup3/rebel2\", Guard, \"MissionGroup/rebelPath4\" );", 2.0 );
   schedule( "order( \"MissionGroup/rebelGroup3/tank1\", Guard, \"MissionGroup/rebelPath5\" );", 3.0 );
}
