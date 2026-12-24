// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Capture the flag map script. Save it as CTF_They_Return.cs beside CTF_They_Return.mis.
// All CTF's must include 2 or more teams.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 43ca8a2da7a9da5abffb0a960a653679a5f183b99133ba91d5a9c261ed5a5abc
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup\AI\red come back by dropship.
//    It lands at MissionGroup\AI\redLanding:
//    a marker (or a group of markers, one is taken at random) with open ground for 100 m round it.
//    Then they guard MissionGroup\redBase:
//    an object, or a group of markers they patrol.
// 2. The vehicles in the group MissionGroup/AI/blue come back by drop pod.
//    Each arrives where it stood at the start.
//    Then each guards the place where it stood at the start.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// This script gives them no order at the start: only those that come back get one.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
// A ship carries 4 at most: give a group that comes by ship at least as many vehicles.
// One of those aboard jumps out of a ship that is shot down high in the air. He lands and goes to his post.
// Who does not get out is lost until the map is loaded again, also when all players have left the server.
// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that
// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).
//
// Where a player drops in, a fireball comes down from the sky too. It leaves nothing on the ground.

$missionName = "CTF_They_Return";

$maxFlagCount = 4;
$flagValue = 5;
$carrierValue = 2;
$killPoints = 1;
$deathPoints = 1;
$flagTime = 240;

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");
exec("respawnLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
   initGlobalVars();

   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup\\AI\\red", "ship", "MissionGroup\\AI\\redLanding", "MissionGroup\\redBase");
   rwn_add("MissionGroup/AI/blue", "pod", "", "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: what respawnLib.cs still had running stops
   rwn_stop();
}

function vehicle::onAdd(%this)
{
   // left over from CTFstdLib.cs
   %team = getTeam(playerManager::vehicleIdToPlayerNum(%this));
   %color = teamToColor(%team);
   %flagKey = strcat(%color, "FlagCount");

      adjTeamCount(%team, 1);

   //if the flag isn't at the base, but no one has it, correct situation
   if(dataRetrieve(0, %flagKey) && !dataRetrieve(0, strcat(%color, "FlagCarried")))
   {
      setFlag(%team, true);
   }

   // added by this map: a fireball where a player drops in
   rwn_playerPod(%this);
}

function vehicle::onDestroyed(%destroyed,%destroyer)
{
   // A proposal, in no script we know. CTFstdLib.cs counts the vehicles of a team: it adds only players',
   // but takes off everybody's. So a computer vehicle's death could hide its team's flag while players are
   // still there. This line adds one for it; the stock lines below take it off again.
   if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);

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

   // added by this map: the computer vehicle comes back later
   rwn_onDestroyed(%destroyed);
}
