// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Team deathmatch map script. Save it as TDM_They_Follow.cs beside TDM_They_Follow.mis.
// All TDM's must include at least 2 teams.
// AllowDeathmatch true: a host may also start it as a deathmatch, which drops at
// MissionGroup\DropPointGroup: the .mis needs that group beside the teams' groups.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and these teams in its config.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// d4b51ef6bfeafb81978e6cf990f6e8a10ed917d6ebfaa8fcefcee5251eff150a
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI/red come back without a pod or a ship.
//    They arrive at the next free drop point, as players do: see DROP POINTS below.
//    They are a squad, 9 vehicles at most: one leads, the others follow in formation.
//    The leader guards MissionGroup/AI/path:
//    an object, or a group of markers he patrols.
// 2. The vehicles in the group MissionGroup\AI\blue come back by drop pod.
//    They arrive at the next free drop point, as players do: see DROP POINTS below.
//    They are a squad, 7 vehicles at most: one leads, the others follow in formation.
//    The leader guards the place where he stood at the start.
// 3. The vehicles in the group MissionGroup/AI/riders come back by dropship.
//    It lands at MissionGroup/AI/landing:
//    a marker (or a group of markers, one is taken at random) with open ground for 100 m round it.
//    They are a squad, 9 vehicles at most: one leads, the others follow in formation.
//    The leader guards the place where he stood at the start.
// 4. The vehicles in the group MissionGroup/AI/guards come back by drop pod.
//    Each arrives where it stood at the start.
//    Then each guards the place where it stood at the start.
// DROP POINTS: this script cannot see whether the .mis has them. Look in the mission editor:
// with teams, MissionGroup/DropPointGroup1 is for Yellow, 2 for Blue, 3 for Red and 4 for Purple. A team without a
// group gets any drop point of the map, the players' too.
// In a deathmatch it is MissionGroup/DropPointGroup, the same as for the players.
// Have as many drop points as vehicles that can come back at once: else some stand on top of each other.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// No order at the start, only for those that come back: group 4.
// Give a squad no orders of your own, and put no player's vehicle into its group: the game would drive it for him.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.
// A ship carries 4 at most: give a group that comes by ship at least as many vehicles.
// One of those aboard jumps out of a ship that is shot down high in the air. He lands and goes to his post.
// Who does not get out is lost until the map is loaded again, also when all players have left the server.
// If you add order() lines: do not hold a computer vehicle with HoldPosition on a map with ships. A ship that
// leaves is deleted. A held vehicle that aimed at it could end the server at its next order (read, not seen).

$missionName = "TDM_They_Follow";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI/red", "normal", "redrop", "MissionGroup/AI/path");
   rwn_squad("MissionGroup/AI/red", "");
   rwn_add("MissionGroup\\AI\\blue", "pod", "redrop", "");
   rwn_squad("MissionGroup\\AI\\blue", "Pickup");
   rwn_add("MissionGroup/AI/riders", "ship", "MissionGroup/AI/landing", "");
   rwn_squad("MissionGroup/AI/riders", "myWedge");
   rwn_add("MissionGroup/AI/guards", "pod", "", "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map: what respawnLib.cs still had running stops
   rwn_stop();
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

   // added by this map: the computer vehicle comes back later
   rwn_onDestroyed(%destroyed);
}
