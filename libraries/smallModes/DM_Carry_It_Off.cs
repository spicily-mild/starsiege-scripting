// FILENAME: DM_Carry_It_Off.cs
//
// An example map for smallModesLib.cs. GAME TYPE: deathmatch, carry the flag off the map.
// Untested: tried in a simulation of the script, not yet played in the game.
// starsiege-scripting, 2026-12-23. The map and the lines marked "left over" are Dynamix's (Chupie Doll & Youth in Asia).
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_City_on_the_Edge.mis, unchanged, to multiplayer\DM_Carry_It_Off.mis.
//   2. Put this file and smallModesLib.cs in multiplayer\.
//   3. A dedicated server: its server file says  $server::TeamPlay = false;
//
// WHAT HAPPENS: a yellow flag stands at a crossing in the middle of the city. Drive to it and you have it. Get 900 m
// away from that crossing, in any direction: that is well outside the city. All the others are after you.

$missionName = "DM_Carry_It_Off";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("smallModesLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Purge", "Terror", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch, carry it off\n\n<F2>MISSION:<F0>  DM_Carry_It_Off\n\nA yellow flag stands in the middle of the city. Drive to it and you have it. Carry it 900 metres away from there, in any direction, and you win " @ $smo_worth @ " points. A new flag comes " @ $smo_pause @ " seconds later.\n\nYou have " @ $smo_holdTime @ " seconds. If you are destroyed, the flag lies where you fell and anybody may take it.\n\nThe N key shows the middle and how far away it is. The scoreboard shows each player the way to the flag. A kill is worth " @ $killPoints @ " points, a death costs " @ $deathPoints @ ".\n\nWins count from " @ $smo_needed @ " players on.");
}

function onMissionStart()
{
   marsSounds();

   // a crossing between four big buildings. The way out is flat, then a gentle slope on every side (heights of the map)
   smo_carry(170, 340, 900);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   smo_stop();
}

function getPlayerScore(%a)
{
   // left over from DMstdLib.cs, and what this map's wins are worth
   return((getKills(%a) * $killPoints) - (getDeaths(%a) * $deathPoints) + smo_score(%a));
}

function initScoreBoard()
{
   // left over from DMstdLib.cs, with the player columns in this map's order and without Squad
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   // added by this map: the two columns of the game first, for a narrow board shows only the first ones
   $ScoreBoard::PlayerColumnHeader1 = "Carried off";
   $ScoreBoard::PlayerColumnFunction1 = "smo_wins";
   $ScoreBoard::PlayerColumnHeader2 = "The flag";
   $ScoreBoard::PlayerColumnFunction2 = "smo_where";
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::PlayerColumnFunction3 = "getPlayerScore";
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnFunction4 = "getKills";
   $ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::PlayerColumnFunction5 = "getDeaths";
   if($server::TeamPlay == "True")
   {
      $ScoreBoard::PlayerColumnHeader6 = *IDMULT_SCORE_TEAM;
      $ScoreBoard::PlayerColumnFunction6 = "getTeam";
   }

   // Team ScoreBoard column headings
   $ScoreBoard::TeamColumnHeader1 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::TeamColumnHeader2 = *IDMULT_SCORE_PLAYERS;
   $ScoreBoard::TeamColumnHeader3 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::TeamColumnHeader4 = *IDMULT_SCORE_DEATHS;

   // Team ScoreBoard column functions
   $ScoreBoard::TeamColumnFunction1 = "getTeamScore";
   $ScoreBoard::TeamColumnFunction2 = "getNumberOfPlayersOnTeam";
   $ScoreBoard::TeamColumnFunction3 = "getTeamKills";
   $ScoreBoard::TeamColumnFunction4 = "getTeamDeaths";

   // tell server to process all the scoreboard definitions defined above
   serverInitScoreBoard();
}

// left over from DM_City_on_the_Edge.cs, whole
// Water Tower splash functionality
function structure::onDestroyed(%this, %attackerId){
   // Which water tower was destroyed?
   if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower1")){
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash1"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash1"), 0, true);
   }
   else if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower2")){
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash2"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash2"), 0, true);
   }
   else if(%this == getObjectId("MissionGroup\\BlueBase\\WaterTower3")){
      setShapeVisibility(getObjectId("MissionGroup\\BlueBase\\Splash3"), true);
      playAnimSequence(getObjectId("MissionGroup\\BlueBase\\Splash3"), 0, true);
   }
}
