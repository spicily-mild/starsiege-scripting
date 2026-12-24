// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// A cinematic: a scene that plays by itself. Save it as cin_everything.cs beside cin_everything.mis.
// Host it with Create Game: on a dedicated server nothing starts it.
// No cinematic of this tool has been run in the game yet. Watch it, and change what does not look right.
//
// The shots, in seconds from the start:
// shot |  from |    to | camera, and the sounds with their time
//    1 |   0.5 |   8.5 | orbit of MissionGroup/scene/herc1
//    2 |   8.5 |  14.5 | orbit of MissionGroup/scene/herc1
//      |       |       |    8.5  one.wav
//      |       |       |    9.0  two.WAV
//    3 |  14.5 |  23.5 | over the shoulder of MissionGroup/scene/herc1
//    4 |  23.5 |  30.5 | over the shoulder of MissionGroup/scene/herc1
//    5 |  30.5 |  34.5 | camera path path_2
//    6 |  34.5 | 40.05 | fly-by of MissionGroup/scene/herc1
// Then the cockpit comes back, from 40.55 on.
//
// What the map must hold, with these very names:
//   one drop point, far away, where the camera never looks
//   path_2, a camera path (the name of its Camera Path Rep)
//   MissionGroup/red
//   MissionGroup/red/herc1
//   MissionGroup/redPath
//   MissionGroup/blue
//   MissionGroup/bluePath
//   MissionGroup/scene/herc1
//   MissionGroup/scene/herc2
//   MissionGroup/blue/herc1
//   MissionGroup/ships/ship1
// Sound files: one.wav,
//   two.WAV

$cin_everything_started = false;

function setDefaultMissionOptions()
{
   $server::TeamPlay = True;
}

function onMissionPreLoad()
{
   preLoadFile("cin_ha.ted#2.dtb");
   preLoadFile("cin_ha.ted#5.dtb");
}

// The game calls this when you drop in, and again each time you close the map view: it must start only once
function onCinematicStart()
{
   if( $cin_everything_started == true )
      return;
   $cin_everything_started = true;

   setWidescreen(true);
   setStarsVisibility(true);
   newFormation( cin_everything_form1, 0,0,0,  20,-20,0,  -20,-20,0,  -40,-40,0 );
   order( "MissionGroup/red/herc1", MakeLeader, true );
   order( "MissionGroup/red/herc1", Speed, Low );
   order( "MissionGroup/red", Formation, cin_everything_form1 );
   order( "MissionGroup/red/herc1", Guard, "MissionGroup/redPath" );
   order( "MissionGroup/blue", Speed, Medium );

   // shot 1
   schedule( "setOrbitCamera( \"MissionGroup/scene/herc1\", 20, 180, 20 );", 0.5 );
   schedule( "cin_everything_shot2();", 8.5 );

   // the way back. It does not wait for the camera: it comes even if the player has left the scene by the map view
   schedule( "cin_everything_end();", 38.55 );
}

// shot 2, from 8.5 to 14.5 seconds
function cin_everything_shot2()
{
   setOrbitCamera( "MissionGroup/scene/herc1", 45.5, -90, 12.125 );
   order( "MissionGroup/blue", Guard, "MissionGroup/bluePath" );
   say( 0, 2, "one.wav" );
   schedule( "say( 0, 3, \"two.WAV\" );", 0.5 );
   schedule( "fadeEvent( 0, out, 1.0, 0.76, 0.5, 1 );", 4.5 );
   schedule( "cin_everything_shot3();", 6.0 );
}

// shot 3, from 14.5 to 23.5 seconds
function cin_everything_shot3()
{
   setDominantCamera( "MissionGroup/scene/herc1", "MissionGroup/scene/herc2", 0, -25, 12 );
   schedule( "fadeEvent( 0, in, 2.0, 0.76, 0.5, 1 );", 0.25 );
   cin_everything_own3();
   schedule( "fadeEvent( 0, out, 1.0, 1, 1, 1 );", 5.0 );
   schedule( "cin_everything_shot4();", 9.0 );
}

// shot 4, from 23.5 to 30.5 seconds
function cin_everything_shot4()
{
   setDominantCamera( "MissionGroup/scene/herc1", "MissionGroup/scene/herc2", -0.5, -100, 25.001 );
   schedule( "fadeEvent( 0, in, 1.0, 1, 1, 1 );", 0.25 );
   order( "MissionGroup/red", Attack, "MissionGroup/blue" );
   schedule( "order( \"MissionGroup/red\", Speed, High );", 1.0 );
   schedule( "order( \"MissionGroup/blue\", Speed, Medium );", 1.25 );
   schedule( "damageObject( \"MissionGroup/blue/herc1\", 25000 );", 2.0 );
   schedule( "playAnimSequence( \"MissionGroup/ships/ship1\", 0.0, 1.0 );", 3.0 );
   schedule( "focusCamera( splineCamera, path_2 );", 7.0 );
}

// shot 5, from 30.5 to 34.5 seconds
function path_2::camera::waypoint1( %this )
{
   schedule( "cin_everything_shot6();", 4.0 );
}

// shot 6, from 34.5 to 40.05 seconds
function cin_everything_shot6()
{
   setFlybyCamera( "MissionGroup/scene/herc1", -6, 40, 2 );
}

// gives the view back
function cin_everything_end()
{
   fadeEvent( 0, out, 1.5, 0, 1.0, 0 );
   schedule( "setPlayerCamera();", 1.75 );
   schedule( "setWidescreen(False);", 1.85 );
   schedule( "fadeEvent( 0, in, 1.0, 0, 1.0, 0 );", 2.0 );
}

// the author's own lines for shot 3
function cin_everything_own3()
{
   // a line of the author's own
   if( $x == 1 )
   {
      echo( "a \" ( quote", '{' ); # and {
   }

   setSkyMaterialListTag( 0 );
}
