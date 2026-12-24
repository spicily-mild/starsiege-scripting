// FILENAME: DM_Every_Point.cs
//
// An example map for smallModesLib.cs. GAME TYPE: deathmatch, be the first at every point.
// Untested: tried in a simulation of the script, not yet played in the game.
// starsiege-scripting, 2026-12-23. The map and the lines marked "left over" are Dynamix's (Chupie Doll & Youth in Asia).
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Moonstrike.mis, unchanged, to multiplayer\DM_Every_Point.mis.
//   2. Put this file and smallModesLib.cs in multiplayer\.
//   3. A dedicated server: its server file says  $server::TeamPlay = false;
//
// WHAT HAPPENS: five blue flags, one at each of the four bases and one in the middle. Be at all of them, in any order,
// before anybody else. A round is about 5 km of driving, four to six minutes. Two bases have a repair pad beside the flag's
// place.

$missionName = "DM_Every_Point";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("smallModesLib.cs");

// left over from DM_Moonstrike.cs
$server::HudMapViewOffsetX = -1400;
$server::HudMapViewOffsetY = 2400;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch, every point\n\n<F2>MISSION:<F0>  DM_Every_Point\n\nFive blue flags stand on the map: one at each of the four bases and one in the middle. Be the first who was at all of them, in any order, and you win " @ $smo_worth @ " points. Then a new round starts.\n\nDrive up to a flag and it counts. What you have reached stays yours when you are destroyed. A flag beside which you drop in counts when you have left it and come back.\n\nThe N key shows the points. The scoreboard shows each player the way to the nearest one he still needs. A kill is worth " @ $killPoints @ " points, a death costs " @ $deathPoints @ ".\n\nWins count from " @ $smo_needed @ " players on.");
}

function onMissionStart()
{
   // left over from DM_Moonstrike.cs
   $healRate = 100;
   $ammoRate = 3;
   $zenWaitTime = 90;

   moonSounds();

   // added by this map: open places beside the buildings of each base, looked up in the .mis
   smo_point(300, 2235);               // yellow
   smo_point(-760, 1082);              // blue
   smo_point(-2263, 1686);             // red, 55 m from its healing pad
   smo_point(-1345, 2670);             // purple, 66 m from its zen pad
   smo_point(-834, 1963);              // the middle
   smo_everyPoint();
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

   // added by this map: the three columns of the game first, for a narrow board shows only the first ones
   $ScoreBoard::PlayerColumnHeader1 = "Rounds won";
   $ScoreBoard::PlayerColumnFunction1 = "smo_wins";
   $ScoreBoard::PlayerColumnHeader2 = "Points";
   $ScoreBoard::PlayerColumnFunction2 = "smo_done";
   $ScoreBoard::PlayerColumnHeader3 = "Nearest";
   $ScoreBoard::PlayerColumnFunction3 = "smo_where";
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::PlayerColumnFunction4 = "getPlayerScore";
   $ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnFunction5 = "getKills";
   $ScoreBoard::PlayerColumnHeader6 = *IDMULT_SCORE_DEATHS;
   $ScoreBoard::PlayerColumnFunction6 = "getDeaths";
   if($server::TeamPlay == "True")
   {
      $ScoreBoard::PlayerColumnHeader7 = *IDMULT_SCORE_TEAM;
      $ScoreBoard::PlayerColumnFunction7 = "getTeam";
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

// left over from DM_Moonstrike.cs
// ZenAll Pad Functionality
//------------------------------------------------------------------------------
function ZenAll::trigger::onEnter(%this, %object)
{
      Zen::onEnter(%this, %object, *IDMULT_CHAT_ALLPAD, true, true);  
}
function ZenAll::trigger::onContact(%this, %object)
{
      Zen::work(%this, %object, $healRate, $ammoRate, $zenWaitTime, true); 
}
