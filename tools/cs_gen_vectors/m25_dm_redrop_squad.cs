// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_Enemies_All.cs beside DM_Enemies_All.mis.
// All DM's must include DropPointGroup.
// AllowTeamPlay false: deathmatch only (the Create Game menu does not offer it for teams).
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// d4b51ef6bfeafb81978e6cf990f6e8a10ed917d6ebfaa8fcefcee5251eff150a
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI come back without a pod or a ship.
//    They arrive at the next free drop point, as players do: see DROP POINTS below.
//    They are a squad, 9 vehicles at most: one leads, the others follow in formation.
//    The leader guards the place where he stood at the start.
// DROP POINTS: this script cannot see whether the .mis has them. Look in the mission editor:
// In a deathmatch it is MissionGroup/DropPointGroup, the same as for the players.
// Have as many drop points as vehicles that can come back at once: else some stand on top of each other.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// Give a squad no orders of your own, and put no player's vehicle into its group: the game would drive it for him.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.

$missionName = "DM_Enemies_All";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI", "normal", "redrop", "");
   rwn_squad("MissionGroup/AI", "SingleFile");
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
