// FILENAME: CTF_Lesson_Flag.cs
//
// An example map for lessonLib.cs. A lesson for one player: capture the flag, in seven steps, about ten minutes.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\CTF_City_on_the_Edge.mis, unchanged, to multiplayer\CTF_Lesson_Flag.mis.
//   2. Put this file and lessonLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  and false for Red, Yellow and Purple.
//
// WHAT HAPPENS: the player is Blue. He finds his own flag, uses a repair pad, takes the purple flag from one weak
// Cybrid, brings it home, and gets his own flag back from a thief. Then the next map comes. The rules, the flags and
// the points are the game's own, from CTFstdLib.cs. More players can join: they do the lesson together.
// The city and its flags: Chupie Doll & Youth in Asia, CTF_City_on_the_Edge.
// Left out of their script: the splash of water when a water tower is shot down.

$missionName = "CTF_Lesson_Flag";

$maxFlagCount  = 8;            // as CTF_City_on_the_Edge.cs
$flagValue     = 5;
$carrierValue  = 2;
$killPoints    = 1;
$deathPoints   = 1;
$flagTime      = 0;            // no clock for the carrier: a beginner may look for his way (stock: 180)

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");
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
   setGameInfo("<F2>GAME TYPE:<F0>  A lesson for one player: capture the flag\n\n<F2>MISSION:<F0>  CTF_Lesson_Flag\n\nYou are Blue. The messages tell you step by step what to do.\n\nTHE GAME: take the enemy's flag by driving over it, and bring it to your own flag. That is one capture. Your own flag must be there, or it does not count.\n\nKEYS of the game's own key map: T nearest enemy, N next nav point, Enter on the number pad reactor on and off.");
}

function onMissionStart()
{
   initGlobalVars();                   // as every CTF map: the stock onMissionStart() that this one replaces does it
   marsSounds();

   setFlag(*IDSTR_TEAM_PURPLE, true);

   lsn_step("say", "", 12, "Capture the flag, alone. You are Blue. Fetch the purple flag and bring it to your own: that is one capture.", "lsnmap_flagHome");
   lsn_step("go", "MissionGroup/BlueBase/NavPoint", 30, "First find your own flag. The N key shows the next nav point.", "");
   lsn_step("pad", "MissionGroup/BlueBase/NavHeal", 4, "Drive onto the repair pad and shut down. It works only then. (Reactor on/off: Enter on the number pad.)", "");
   lsn_step("wait", "taken", "MissionGroup/PurpleBase/NavPoint", "Start up again. Now fetch the purple flag: drive right over it. A Cybrid guards it. T targets him.", "lsnmap_guard");
   lsn_step("wait", "home", "MissionGroup/BlueBase/NavPoint", "You have it, and you glow, so all can see it. Go home and drive right over your own flag. If you are destroyed, the flag goes back.", "");
   lsn_step("destroy", "", "", "A thief has YOUR flag now. While it is away, you cannot capture. Destroy him, and it is home again.", "lsnmap_thief");
   lsn_step("say", "", 12, "That is the game: fetch theirs, guard yours. In a real game you have only a few minutes to bring a flag home.", "lsnmap_flagHome");
   lsn_start();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   lsn_stop();
}

// The purple flag is there only while Purple has a player (CTFstdLib.cs). The computer counts as one here. A proposal, in
// no script we know. The stored count is left alone, because it outlives the mission; this function does not: the next CTF
// map loads CTFstdLib.cs, which puts its own back.
function getTeamPlayerCount(%team)
{
   if (%team == *IDSTR_TEAM_PURPLE)
      return 1;

   // left over from CTFstdLib.cs
   %key = strcat(%team, "Count");
   return dataRetrieve(0, %key);
}

// The places are drop points of the stock .mis, so a vehicle can stand there.
function lsnmap_guard()
{
   lsn_clear();
   lsn_enemy(20, 140, 1007, "");       // a Seeker, 180 m from the purple flag
}

// The computer cannot take a flag: CTFstdLib.cs gives it to players only. So this one gets it from the script, with the
// same marks that checkFlagStolen() leaves. When he is destroyed, the stock lines bring it home. A proposal.
function lsnmap_thief()
{
   lsn_clear();
   %v = lsn_enemy(21, 351, -320, "");  // a Goad, 370 m from the blue flag
   if (!%v)
      return;
   setFlag(*IDSTR_TEAM_BLUE, false);
   dataStore(0, "blueFlagCarried", 1);
   dataStore(%v, "hasFlag", "blue");
   setVehicleSpecialIdentity(%v, true, "blue");
}

// The thief is gone, but was not destroyed: the step was left out, or all had left.
function lsnmap_flagHome()
{
   if (dataRetrieve(0, "blueFlagCarried") == 1)
   {
      dataStore(0, "blueFlagCarried", 0);
      setFlag(*IDSTR_TEAM_BLUE, true);
   }
}

function purpleFlagTrigger::trigger::onEnter(%this, %object)
{
   // left over from CTFstdLib.cs
   flagTriggerOnEnter(*IDSTR_TEAM_PURPLE, %object);

   // added by this map
   if (dataRetrieve(%object, "hasFlag") == "purple")
      lsn_did("taken");
}

function blueFlagTrigger::trigger::onEnter(%this, %object)
{
   %had = dataRetrieve(%object, "hasFlag");          // added by this map

   // left over from CTFstdLib.cs
   flagTriggerOnEnter(*IDSTR_TEAM_BLUE, %object);

   // added by this map: he came with the purple flag and it is no longer on him
   if (%had == "purple" && dataRetrieve(%object, "hasFlag") == "")
      lsn_did("home");
}

function vehicle::onDestroyed(%destroyed,%destroyer)
{
   // added by this map, before the stock lines: they take one off the team's players for every vehicle, but counted only
   // the players' in. A proposal, in no script we know
   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0)
      adjTeamCount(getTeam(%destroyed), 1);

   // left over from CTFstdLib.cs
   %team = getTeam(%destroyed);
   adjTeamCount(%team, -1);
   %teamCount = getTeamPlayerCount(%team);

   if(%teamCount < 1)
   {
      setFlag(%team, false);
   }

   %color = dataRetrieve(%destroyed, "hasFlag");
   %flagTeam = colorToTeam(%color);

   // if the destroyed vehicle has a flag, it goes back to it's base
   if (%color != "")
   {
      playerDropsFlag(%destroyed);

      // let everyone know this guy drops the flag
      %str =
         *IDMULT_CHAT_SURRENDER_FLAG_1 @
         getName( %destroyed )         @
         *IDMULT_CHAT_SURRENDER_FLAG_2 @
         %flagTeam                     @
         *IDMULT_CHAT_SURRENDER_FLAG_3;

      %soundFile = "";
      if(%flagTeam == *IDSTR_TEAM_RED)
      {
         %soundFile = "red_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_BLUE)
      {
         %soundFile = "blue_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_YELLOW)
      {
         %soundFile = "yel_flag_sur.wav";
      }
      else
      {
         %soundFile = "purp_flag_sur.wav";
      }

      say( 0, 0, %str, %soundFile );


      if($scoringFreeze == false)
      {
         // destroyer's team gets credit for killing the carrier
         %destroyerTeam = getTeam(%destroyer);

         // only give points if destroyed recovered his/her own flag
         if(%destroyerTeam == colorToTeam(%color))
         {
            %key = strcat(teamToColor(getTeam(%destroyer)), "CarriersKilled");
            dataStore(0, %key, 1 + dataRetrieve(0, %key));

            // player gets credit, too
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.carriersKilled = %player.carriersKilled + 1;
            }
         }

         // echo the surrender to the console for logging
         echo(*IDSTR_CONSOLE_CTF_SURRENDER @ " " @ playerManager::vehicleIdToPlayerNum(%destroyed));
      }
   }
   else
   {
      // not a flag carrier ... is it an enemy?
      if($scoringFreeze == false)
      {
         if(getTeam(%destroyed) != getTeam(%destroyer))
         {
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.genericKills = %player.genericKills + 1;
            }
         }
      }
   }

   // enforce the rules
   if(
      (getTeam(%destroyed) == getTeam(%destroyer)) &&
      (%destroyed != %destroyer)
   )
   {
      antiTeamKill(%destroyer);
   }

   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // give the death messages...
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // added by this map: who carried the purple flag has to fetch it again
   if (%color == "purple")
      lsn_undo("taken");
}
