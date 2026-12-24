// FILENAME: DM_MatchMode.cs
//
// An example map for matchReadyLib.cs and matchRoundsLib.cs together. GAME TYPE: deathmatch or team deathmatch in rounds.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need no download)
//   1. Copy multiplayer\DM_City_on_the_Edge.mis, unchanged, to multiplayer\DM_MatchMode.mis.
//   2. Put this file, matchReadyLib.cs and matchRoundsLib.cs in multiplayer\.
//   3. In the server file: $server::TimeLimit = 40;  $server::FragLimit = 0;  and for a team match
//      $server::TeamPlay = true;  with $server::AllowTeamRed and $server::AllowTeamBlue true, Yellow and Purple false.
//
// WHAT HAPPENS: practice until everybody has shut down once to say "ready" (a minute after the first one at the latest),
// a countdown, then five rounds at most. The last one or the last team alive wins a round. Then the map loads again.

$missionName = "DM_MatchMode";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("matchReadyLib.cs");
exec("matchRoundsLib.cs");

// Change the libraries' settings here, below the exec lines, for example:
// $mtm_roundKind = "third";     // deathmatch for 4 and more: the third with the fewest kills is out after each round
// $mtm_bestOf = 3;

// left over from DM_City_on_the_Edge.cs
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
   // left over from DM_City_on_the_Edge.cs
   marsSounds();

   // added by this map: practice first; at the go the rounds begin
   mtm_readyStart("mtm_roundsStart(true);");
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   // left over from DM_City_on_the_Edge.cs
   cdAudioCycle("Purge", "Terror", "Watching"); 

   // added by this map. It describes the kind "last": with another $mtm_roundKind write another text
   setGameInfo("<F2>GAME TYPE:<F0>  Match in rounds\n\n<F2>MISSION:<F0>  DM_MatchMode\n\n<F2>PRACTICE:<F0>  no damage, no points. Shut down your reactor for 3 seconds to say you are ready.\n\n<F2>ROUNDS:<F0>  the last one, or the last team, with a vehicle wins the round. Destroyed? Drop in again: you can fight the others who are out until the next round.\n\n<F2>SUDDEN DEATH:<F0>  after " @ $mtm_roundTime @ " seconds the next hit destroys.\n\nBest of " @ $mtm_bestOf @ " rounds wins the match.");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   mtm_readyStop();
   mtm_roundsStop();
}

function vehicle::onAttacked(%this, %attacker)
{
   // left over from multiplayerStdLib.cs
   if( $enableTeamHittingPenalty == True )
   {
      if($server::TeamPlay == true)
      {
         if( %this != %attacker )
         {
            if(getTeam(%this) == getTeam(%attacker))
            {
               if(dataRetrieve(%attacker, "onProbation") != True)
               {
                  dataStore(%attacker, "onProbation", True);
                  schedule("dataStore(" @ %attacker @ ", \"onProbation\", False);", $probeFrequency);         
                  dataStore(%attacker, "totalOffenses", (dataRetrieve(%attacker, "totalOffenses") + $teamHitPenalty));
                  
                  if( dataRetrieve(%attacker, "hasCountdownSpawned") != True)
                  {
                     countdownOffenses(%attacker);
                     dataStore(%attacker, "hasCountdownSpawned", True);
                  }

                  if( dataRetrieve(%attacker, "totalOffenses") >= $allowableOffenses )
                  {
                     violate(%attacker);
                     %player = playerManager::vehicleIdToPlayerNum(%attacker);
                     if(%player != 0)
                     {
                        say(%player, 1234, *IDMULT_SPANKED, "rules_violated.wav");
                     }
                  }
               }   
            }
         }
      }
   }

   // added by this map: no damage in practice and between the rounds; sudden death
   mtm_readyHit(%this);
   mtm_roundHit(%this, %attacker);
}

// left over from DM_City_on_the_Edge.cs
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
