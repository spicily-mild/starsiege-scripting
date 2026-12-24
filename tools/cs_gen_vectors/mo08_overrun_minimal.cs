// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Overrun on DM_Avalanche, a map that came with the game and was not made for this mode.
// Not yet run in the game: the way it uses the map's own pads is new.
//
// Needs OVStdLib.cs 3.5 (Orogogus, [OF] Pincushion, SDS Dolf Kooz, Mar 17, 2000),
// not included with this file. The copy this script was made for has the sha256
// bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4
//
// HOW TO USE IT
// 1. In the game's multiplayer folder, make a copy of DM_Avalanche.mis. Name the copy OV_Avalanche.mis.
//    Do not change it. If a file of that name is there already, keep it, and give the spec another mission_name.
// 2. This file is its script. Save it as OV_Avalanche.cs in the same folder. OVStdLib.cs goes there too.
// To start a game, drive onto the pad PurpleZen at the purple base and stay there for the countdown.
// The attackers go for the purple generators and the players. A generator that falls explodes, as on the stock map:
// keep away from it.
// A dedicated server reads team play and the teams only once, at its start. Write this into its server file,
// without the two slashes in front:
//      $server::TeamPlay = TRUE;
//      $server::AllowTeamRed = FALSE;
//      $server::AllowTeamYellow = FALSE;
//      $server::AllowTeamBlue = FALSE;
//      $server::AllowTeamPurple = TRUE;
// Players need no new file, as the ground of the map came with the game. So say two readmes of other maps; it was
// not tried.

$missionName = "OV_Avalanche";

exec("multiplayerStdLib.cs");
exec("OVStdLib.cs");

// The purple generators are the targets. The stock lines stay, and the last line hands over to OVStdLib.cs
function PurpleAmmo::structure::onAdd(%this)
{
   target::structure::onAdd(%this);
}
function PurpleAmmo::structure::onDestroyed(%this, %vehicleId)
{
   bigExplosion(%this);
   $purpleAmmoRate = $purpleAmmoRate / $damagedAmmoDenominator;
   target::structure::onDestroyed(%this, %vehicleId);
}

// The pad that starts the game. It goes on working as a pad
function PurpleZen::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_ALLPAD, true, true);
   starter::trigger::onEnter(%this, %object);
}
function PurpleZen::trigger::onLeave(%this, %object)
{
   starter::trigger::onLeave(%this, %object);
}
function PurpleAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
   starter::trigger::onEnter(%this, %object);
}
function PurpleAmmo::trigger::onLeave(%this, %object)
{
   starter::trigger::onLeave(%this, %object);
}

function onMissionStart()
{
   iceSounds();
   OVMissionStart();
}

function onMissionLoad()
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");

   // AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 1;

   // Drop zones. Set an entry to 0 to disable drops from that direction.
   // Non-zero integer values indicate relative frequency.
   // Eg. setting $OVdz[0]=3 $OVdz[4]=1 and all the rest to 0 will cause
   // 3 out of 4 drops to be north of the base.
   // 0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW
   $OVdz[0]=1; $OVdz[1]=1; $OVdz[2]=1; $OVdz[3]=1;
   $OVdz[4]=1; $OVdz[5]=1; $OVdz[6]=1; $OVdz[7]=1;

   OVMissionLoad();
}
