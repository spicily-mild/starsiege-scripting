// FILENAME: TDM_Lesson_Bases.cs
//
// An example map for lessonLib.cs. A lesson for one player: how bases are taken and held in Capture and Hold, and what
// the pads do, in eight steps, about ten minutes.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; its own welcome: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\DM_City_on_the_Edge.mis, unchanged, to multiplayer\TDM_Lesson_Bases.mis.
//   2. Put this file and lessonLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  and false for Red, Yellow and Purple.
//
// WHAT HAPPENS: the player is Blue. Three pads of the city are the bases Alpha, Bravo and Charlie. He takes them, scans
// and destroys a harmless Cybrid, and stops two that come for Alpha. Then the next map comes.
// The rules he learns are those of Capture and Hold (CnHStdLib.cs: Buckaroo Banzai, Kore, Orogogus): 5 seconds shut down
// take a base, 60 seconds held give 10 points. Here the lesson only teaches them: no base changes its colour and no
// points are given for holding. That library needs maps made for it, and none is needed here.
// The city and its pads: Chupie Doll & Youth in Asia, DM_City_on_the_Edge.
// Left out of their script: the splash of water when a water tower is shot down.

$missionName = "TDM_Lesson_Bases";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("lessonLib.cs");          // settings of your own go below this line

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Purge", "Terror", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  A lesson for one player: taking and holding bases\n\n<F2>MISSION:<F0>  TDM_Lesson_Bases\n\nYou are Blue. The messages tell you step by step what to do.\n\nTHE GAME, Capture and Hold: a team takes a base by standing on its pad, shut down, for 5 seconds. For every minute it holds the base it gets 10 points. This lesson only shows how; it gives no points for bases.\n\nKEYS of the game's own key map: T nearest enemy, I scan, N next nav point, Enter on the number pad reactor on and off.");
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs, with a welcome of this map's own
   player::onAddLog(%this);
   say(%this, 0, "<F1>Welcome to the lesson about bases! Check the Game Info tab for rules and keys.");
}

function onMissionStart()
{
   marsSounds();

   lsn_step("say", "", 12, "Capture and Hold, alone. You are Blue. Three pads are the bases. Stand on one, shut down, for 5 seconds, and it is your team's.", "");
   lsn_step("pad", "MissionGroup/blueBase/NavHeal", 5, "Take Alpha, the repair pad: drive onto it and shut down. (Reactor on/off: Enter on the number pad.)", "");
   lsn_step("pad", "MissionGroup/blueBase/NavAmmo", 5, "Alpha is yours. It stays yours when you drive off, until an enemy shuts down there. Start up and take Bravo, the reload pad.", "");
   lsn_step("scan", "", "", "In the real game each base gives 10 points a minute. Now Charlie. A Cybrid stands near it; this one will not shoot. T targets it, I scans it.", "lsnmap_target");
   lsn_step("destroy", "", "", "Now destroy it. Clear a base before you shut down there: on a pad you are an easy target.", "");
   lsn_step("pad", "MissionGroup/Triggers/BlueZen", 5, "Take Charlie. This pad repairs and reloads.", "");
   lsn_step("destroy", "", "", "Three bases. The Cybrids want Alpha back: two are on their way, and they shoot. Stop them.", "lsnmap_raid");
   lsn_step("say", "", 12, "That is the game: take a base, move on, come back when it is attacked.", "");
   lsn_start();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   lsn_stop();
}

// The places are drop points of the stock .mis, so a vehicle can stand there.
function lsnmap_target()
{
   lsn_clear();
   lsn_enemy(21, 234, -539, "still");  // a Goad, 260 m from Charlie
}

function lsnmap_raid()
{
   lsn_clear();
   lsn_enemy(20, -348, -177, "MissionGroup/blueBase/NavHeal");       // two Seekers, 240 and 570 m from Alpha
   lsn_enemy(20, -478, 185, "MissionGroup/blueBase/NavHeal");
}

function vehicle::onScan(%this, %object, %string)
{
   // left over from missionStdLib.cs
   // echo("onScan = ", %this, " ", %object);
   say(%object,0,%string);

   // added by this map
   lsn_onScan(%this, %object);
}
