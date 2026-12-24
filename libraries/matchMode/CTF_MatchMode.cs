// FILENAME: CTF_MatchMode.cs
//
// An example map for matchReadyLib.cs alone. GAME TYPE: capture the flag, blue against purple, as a match.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need no download)
//   1. Copy multiplayer\CTF_Winter_Wasteland.mis, unchanged, to multiplayer\CTF_MatchMode.mis.
//   2. Put this file and matchReadyLib.cs in multiplayer\.
//   3. In the server file: $server::TimeLimit = 40;  $server::FragLimit = 0;  $server::TeamPlay = true;
//      $server::AllowTeamBlue and $server::AllowTeamPurple true, Red and Yellow false (as stock Server_CTF.cs does it
//      for its own maps).
//
// WHAT HAPPENS: practice until everybody has shut down once to say "ready" (a minute after the first one at the latest),
// a countdown, then 15 minutes of capture the flag, everything from 0. Eight flags end it earlier, as in the stock map.
//
// IN ROUNDS (the first flag brought home wins one): put matchRoundsLib.cs in the folder too, take the // away from the
// two lines that say so, and follow the notes at onMissionStart(), onMissionEnd() and vehicle::onAttacked(). The game
// info screen still names 8 flags then; the rounds decide.

$missionName = "CTF_MatchMode";

// left over from CTF_Winter_Wasteland.cs
$maxFlagCount  = 8;           // no of flags required by a team to end the game
$flagValue     = 5;          // points your team gets for capturing
$carrierValue  = 2;          //  "      "    "    "    " killing carrier
$killPoints    = 1;
$deathPoints   = 1;
$flagTime = 240;

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");
exec("matchReadyLib.cs");
// exec("matchRoundsLib.cs");          // in rounds
// $mtm_roundKind = "flag";            // in rounds

$mtm_ctf = true;
$mtm_matchMinutes = 15;

// left over from CTF_Winter_Wasteland.cs
function setDefaultMissionOptions()
{
	$server::TeamPlay = true;
	$server::AllowDeathmatch = false;
	$server::AllowTeamPlay = true;	

	$server::AllowTeamRed = false;
	$server::AllowTeamBlue = true;
	$server::AllowTeamYellow = false;
	$server::AllowTeamPurple = true;

   // what can the server admin choose for available teams
   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = false;
}

function onMissionStart()
{
   // left over from CTF_Winter_Wasteland.cs
	initGlobalVars(); // a necessary call to CTFstdlib.cs
   
   windSounds();
	iceSounds();

   // added by this map, after initGlobalVars(). In rounds: mtm_readyStart("mtm_roundsStart(true);");
   mtm_readyStart("");
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   // left over from CTF_Winter_Wasteland.cs
   cdAudioCycle("SS3", "Gnash", "Cloudburst"); 
}   

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map. In rounds, one line more: mtm_roundsStop();
   mtm_readyStop();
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

   // added by this map: no damage in practice. In rounds, one line more: mtm_roundHit(%this, %attacker);
   mtm_readyHit(%this);
}
