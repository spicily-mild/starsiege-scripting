// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Hunter map script. Save it as HUNT_Two_Sides.cs beside HUNT_Two_Sides.mis.
// Needs HunterStdLib.cs (dun_Starscaper, 08/13/2005),
// not included with this file. The copy this script was made for has the sha256
// da56ce2d85a61dd716d8aade46b73ebf64092300521089b6d30536816ab2625a
// (HunterStdLib.cs names no version in its own text.)
// HunterStdLib.cs runs exec("trigonometryStdLib.cs"): TrigonometryStdLib.cs version 2.1
// (Com. Sentinal [M.I.B.]), not included either. The copy this script was made for has the sha256
// 0d7311fdaef8881431694099133cdd29d031b9fd581e26c811bdbb526dd329b2
// A dedicated server does not run setDefaultMissionOptions(): its config's $server::TeamPlay
// picks Hunter (FALSE) or Team Hunter (TRUE: set these teams in the config too).
// The .mis needs triggers of script class ZenHeal, ZenAmmo or ZenAll: the pad functions below run
// only for those.
// HunterStdLib.cs says:
//$GreedEnabled and $HoardEnabled are for map-specific settings
//To override these and establish a server-wide rule, set
//$server::GreedMode and $server::HoardMode.
// HunterStdLib.cs says:
//Requirements for map design
//There must be a group located in MissionGroup called "Templates".
//    It must contain a 2x2x5 trigger called "Contact" with script class "flag"
//    It must contain a flag of each color called "[Color]Flag"
//    It must contain a nav point called "navYard" with label "King's Area"
//    It must contain a nav point called "navHoard" with label "Convoy"
//There must be a collisionless visual effect (such as the teleport filler) called "Nexus/NexusBeam" in MissionGroup
//There must be a small trigger with script class "nexus" centered on MissionGroup/Nexus/NexusBeam.
//There must be a nav point called "Nexus/navNexus" with label "Nav Alpha" centered on MissionGroup/Nexus/NexusBeam.
//There must be a 400x400x400 SPHERICAL trigger with script class "camper" and contact rate 1 centered on MissionGroup/Nexus/NexusBeam

$missionName = "HUNT_Two_Sides";

$GreedEnabled = true;       //Whether game run under greed mode
$HoardEnabled = true;       //Whether game run under hoard mode

exec("multiplayerStdLib.cs");
exec("HunterStdLib.cs");

// after the exec() lines: multiplayerStdLib.cs sets $padWaitTime and $zenWaitTime when it is run
$healRate = 100;            //Amount of healing per pad tick
$ammoRate = 3;              //Amount of reloading per pad tick
$padWaitTime = 45;          //Heal or Ammo Pad recharge time, in seconds
$zenWaitTime = 90;          //Zen Pad recharge time, in seconds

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

function onMissionLoad()
{
   temperateSounds();
   cdAudioCycle("Cyberntx", "Terror", "Mechsoul", "NewTech");
}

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
