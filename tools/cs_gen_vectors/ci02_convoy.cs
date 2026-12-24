// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A cinematic: a scene that plays by itself. Save it as cin_convoy.cs beside cin_convoy.mis.
// Host it with Create Game: on a dedicated server nothing starts it.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |   0.0 | 11.75 | camera path path1
//      |       |       |    4.0  cin_ha_02.wav
//    2 | 11.75 |  25.1 | tower, looks at MissionGroup/convoy/lead
//      |       |       |    14.0  cin_ha_03.wav
//    3 |  25.1 |  45.1 | camera path path2
//      |       |       |    28.1  cin_hc_02.wav
// It ends in black, at 45.1.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path1, a camera path (the name of its Camera Path Rep)
//   path2, a camera path (the name of its Camera Path Rep)
//   MissionGroup/convoy
//   MissionGroup/convoy/lead
//   MissionGroup/roadPath
// Sound files: scene1.wav,
//   cin_ha_02.wav,
//   cin_ha_03.wav,
//   cin_hc_02.wav

$cin_convoy_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

// The game calls this when you drop in, and again each time you close the map view: it must start only once
function onCinematicStart()
{
   if( $cin_convoy_started == true )
      return;
   $cin_convoy_started = true;

   setWidescreen(true);
   say( 0, 1, "scene1.wav" );
   newFormation( cin_convoy_form1, 0,0,0,  0,-30,0,  0,-60,0,  0,-90,0 );
   order( "MissionGroup/convoy/lead", MakeLeader, true );
   order( "MissionGroup/convoy/lead", Speed, Low );
   order( "MissionGroup/convoy", Formation, cin_convoy_form1 );

   // shot 1
   focusCamera( splineCamera, path1 );
   schedule( "order( \"MissionGroup/convoy/lead\", Guard, \"MissionGroup/roadPath\" );", 3.0 );
   schedule( "say( 0, 2, \"cin_ha_02.wav\" );", 4.0 );
   schedule( "fadeEvent( 0, out, 0.5, 0, 0, 0 );", 11.0 );
   schedule( "cin_convoy_shot2();", 11.75 );
}

// shot 2, from 11.75 to 25.1 seconds
function cin_convoy_shot2()
{
   setTowerCamera( "MissionGroup/convoy/lead", -285, 1640, 57.5 );
   schedule( "fadeEvent( 0, in, 0.5, 0, 0, 0 );", 0.25 );
   schedule( "say( 0, 2, \"cin_ha_03.wav\" );", 2.25 );
   schedule( "fadeEvent( 0, out, 1.0, 0, 0, 0 );", 12.25 );
   schedule( "focusCamera( splineCamera, path2 );", 13.35 );
}

// shot 3, from 25.1 to 45.1 seconds
function path2::camera::waypoint1( %this )
{
   fadeEvent( 0, in, 1.0, 0, 0, 0 );
   schedule( "say( 0, 2, \"cin_hc_02.wav\" );", 3.0 );
   schedule( "fadeEvent( 0, out, 2.0, 0, 0, 0 );", 18.0 );
}
