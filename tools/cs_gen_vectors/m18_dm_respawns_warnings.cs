// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Deathmatch map script. Save it as DM_Same_Spot.cs beside DM_Same_Spot.mis.
// All DM's must include DropPointGroup.
//
// Needs respawnLib.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 43ca8a2da7a9da5abffb0a960a653679a5f183b99133ba91d5a9c261ed5a5abc
//
// COMPUTER VEHICLES THAT COME BACK, and what the .mis must hold (you make it in the mission editor):
// 1. The vehicles in the group MissionGroup/AI come back without a pod or a ship.
//    Each arrives where it stood at the start.
//    Then each guards the place where it stood at the start.
// One side to a group. The vehicles stand in the group itself, not in a group inside it.
// This script gives them no order at the start: only those that come back get one.
// The game folder needs its folder Temp: the command that copies a vehicle writes a file there.

$missionName = "DM_Same_Spot";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

// Settings of respawnLib.cs that this map changes
$rwn_podHeight = 10000;
$rwn_shipLoad = 8;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionLoad()
{
   cdAudioCycle("SS3");
}

function onMissionStart()
{
   $healRate = 100;
   $ammoRate = 3;
   $padWaitTime = 45;
   $zenWaitTime = 90;

   // the vehicles that come back: group, way, place, orders
   rwn_add("MissionGroup/AI", "normal", "", "");
}

// The pads, as stock DM_Cold_Titan_Night.cs writes them

// Healing Pad Functionality
//------------------------------------------------------------------------------
function ZenHeal::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_HEALPAD, true, true);
}
function ZenHeal::trigger::onContact(%this, %object)
{
   Zen::work(%this, %object, $healRate, 0, $padWaitTime, true);
}

// Ammo Pad Functionality
//------------------------------------------------------------------------------
function ZenAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
}
function ZenAmmo::trigger::onContact(%this, %object)
{
   Zen::work(%this, %object, 0, $ammoRate, $padWaitTime, true);
}

// ZenAll Pad Functionality
//------------------------------------------------------------------------------
function ZenAll::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_ALLPAD, true, true);
}
function ZenAll::trigger::onContact(%this, %object)
{
   Zen::work(%this, %object, $healRate, $ammoRate, $padWaitTime, true);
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
