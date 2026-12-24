// FILENAME: TDM_Banter.cs
//
// An example map for banterLib.cs and deathSoundsLib.cs. GAME TYPE: all players and three computer wingmen (Yellow)
// against three Cybrids (Purple). One player is enough.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; a map change typed by hand: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing). In full: README.md
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_Banter.mis.
//   2. Put this file, banterLib.cs and deathSoundsLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Blue, Red and Purple.

$missionName = "TDM_Banter";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("banterLib.cs");
exec("deathSoundsLib.cs");

// a host can change the map with loadMission() in the console: no onMissionEnd() then, and a hosted game keeps what is
// scheduled. A new number at every load, and the map's name, stop it there
$bnrmap_load++;
$bnrmap_file = $server::MissionFileName;

// settings that you want different go here, for example:  $bnr_perMinute = 1;

$server::HudMapViewOffsetX = -463;     // where the two sides meet
$server::HudMapViewOffsetY = 814;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS3", "SS4", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  With computer wingmen against the Cybrids\n\n<F2>MISSION:<F0>  TDM_Banter\n\nThree computer pilots fight on your side, three Cybrids against you. They meet south-west of the yellow base. A destroyed one is replaced after 20 seconds.\n\nThe pilots talk now and then. You hear those who are near you.");
}

function onMissionStart()
{
   titanSounds();

   $bnrmap_load++;                     // an older mission's scheduled text finds another number and stops
   for (%i = 1; %i <= 6; %i++)
      bnrmap_make(%i, $bnrmap_load);
   bnr_start();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   bnr_stop();
   $bnrmap_load++;
}

function vehicle::onAdd(%this)
{
   // added by this map: before the lines of DMstdLib.cs, which leave here for a computer vehicle without team play
   bnr_onAdd(%this);

   // left over from DMstdLib.cs
   if($server::TeamPlay != true)
   {
      // see if it is a player
      %player = playerManager::vehicleIdToPlayerNum(%this);
      if(%player == 0)  // that's the server
         return;

      // so it's a player

      // shouldn't have to do this, but oh well
      setTeam(%this, *IDSTR_TEAM_RED);
   }
}

// missionStdLib.cs has this one with nothing in it
function vehicle::onTargeted(%targeted, %targeter)
{
   bnr_onTargeted(%targeted, %targeter);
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

   // added by this map
   bnr_onAttacked(%this, %attacker);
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

   // added by this map: the sound goes with the message, and before the rules, because antiTeamKill() destroys the
   // vehicle of one who shot a mate, and that death would take the sound
   bnr_deathSound(%destroyed, %destroyer);

   // left over from DMstdLib.cs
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

   // added by this map
   bnr_onDestroyed(%destroyed, %destroyer);
   if (%destroyed.bnrmap_place)
      schedule("bnrmap_again(" @ %destroyed @ ", " @ %destroyed.bnrmap_place @ ", " @ $bnrmap_load @ ");", 20);
}

// ---- the six computer vehicles: 1 to 3 Yellow, 4 to 6 Purple ----
function bnrmap_make(%place, %load)
{
   if (%load != $bnrmap_load)
      return;
   %team = *IDSTR_TEAM_YELLOW;
   %type = 33;                         // Olympian
   if (%place == 2)
      %type = 2;                       // Minotaur
   if (%place == 3)
      %type = 30;                      // Emancipator
   if (%place > 3)
   {
      %team = *IDSTR_TEAM_PURPLE;
      %type = 16 + %place;             // 20 Seeker, 21 Goad, 22 Shepherd
   }
   %v = newObject("bnrmap_herc", Herc, %type);       // it flies the game's pilot 0
   setTeam(%v, %team);
   addToSet("MissionGroup", %v);       // the next mission load deletes it
   %v.bnrmap_place = %place;
   reDrop(%v);                         // the drop points of its team
   schedule("bnrmap_go(" @ %v @ ", " @ %load @ ");", 1);     // an order in the moment it is made is often lost
}

function bnrmap_go(%v, %load)
{
   if (%load != $bnrmap_load || $server::MissionFileName != $bnrmap_file || !isObject(%v))
      return;
   if (isGroupDestroyed(%v))           // destroyed within that second
      return;
   %x = $server::HudMapViewOffsetX + randomInt(-60, 60);
   %y = $server::HudMapViewOffsetY + randomInt(-60, 60);
   order(%v, Guard, %x, %y, getTerrainHeight(%x, %y));
}

function bnrmap_again(%wreck, %place, %load)
{
   if (%load != $bnrmap_load || $server::MissionFileName != $bnrmap_file)
      return;
   if (isObject(%wreck))
      deleteObject(%wreck);
   bnrmap_make(%place, %load);
}
