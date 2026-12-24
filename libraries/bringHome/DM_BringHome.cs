// FILENAME: DM_BringHome.cs
//
// An example map for bringHomeLib.cs. GAME TYPE: deathmatch (or two teams), players against players.
// Kills count only when you bring them home: they become points on a repair, reload or Zen pad.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\DM_City_on_the_Edge.mis, unchanged, to multiplayer\DM_BringHome.mis.
//   2. Put this file and bringHomeLib.cs in multiplayer\.
// From two players on. The six pads: three at each end of the city.
//
// Everything outside the lines marked "added" is the stock DM_City_on_the_Edge.cs (Chupie Doll & Youth in Asia).

$missionName = "DM_BringHome";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("bringHomeLib.cs");               // added; settings of your own go below this line

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   // what can the client choose for a team
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   // what can the server admin choose for available teams
   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
   marsSounds();
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Purge", "Terror", "Watching");

   // added: the stock rules text would still say 3 points for a kill
   setGameInfo("<F2>GAME TYPE:<F0>  Bring your kills home\n\n<F2>MISSION:<F0>  DM_BringHome\n\nA kill gives no points yet: your vehicle carries it. Drive onto a repair, reload or Zen pad, and the kills become points. You need not shut down for that.\n\nThe more you bring at once, the more each is worth: 1 kill " @ bhm_worth(1) @ ", 2 kills " @ bhm_worth(2) @ ", 3 kills " @ bhm_worth(3) @ ", 5 kills " @ bhm_worth(5) @ ".\n\nIf your vehicle is destroyed, or the map ends, what it carried is lost.\n\nEvery pad counts for everybody. They repair and reload as always.");
}

// added: the stock scoreboard with the points brought home and the column "Carried"
function initScoreBoard()
{
   bhm_board();
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs
   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // this is weird but %destroyer isn't necessarily a vehicle
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // enforce the rules
   if($server::TeamPlay == true)
   {
      if(
         (getTeam(%destroyed) == getTeam(%destroyer)) &&
         (%destroyed != %destroyer)
      )
      {
         antiTeamKill(%destroyer);
      }
   }

   // added: the kill is carried, or what was carried is lost
   bhm_onDestroyed(%destroyed, %destroyer);
}

// Water Tower splash functionality
function structure::onDestroyed(%this, %attackerId)
{
   // Which water tower was destroyed?
   if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower1"))
   {
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash1"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash1"), 0, true);
   }
   else if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower2"))
   {
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash2"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash2"), 0, true);
   }
   else if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower3"))
   {
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash3"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash3"), 0, true);
   }
}

function setDefaultMissionItems()
{
   allowVehicle("all", true);
   allowComponent("all", true);
   allowWeapon("all", true);
}
