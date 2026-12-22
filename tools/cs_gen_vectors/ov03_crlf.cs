// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs OVStdLib.cs 3.5 (Orogogus, [OF] Pincushion, SDS Dolf Kooz, Mar 17, 2000),
// not included with this file. The copy this script was made for has the sha256
// bca781f40ea3fd526db30dcf8d206673a8807cd3c24a9c929e775b6ba99c51e4
//
// This is an Overrun mission.  It requires multiplayer/OVStdLib.cs.
// Save it in the multiplayer folder beside its .mis, under the same name.
//
// OVStdLib.cs says:
// Want to design an Overrun mission?
//
// REQUIREMENTS:
// - A nav point called "MissionGroup/purpleBase/NavPurple" must exist.
//   It defines the center of the attackers' drop zone. Set "Team: Purple".
// - At least 3 SimShape objects should be designated as targets, typically
//   2 generators and a radar.  These objects (and human players) will be
//   attacked by the AI.  The name of one special object should be "radar".
//   All should be given meaningful "Short Names".  Also set "Team: Purple"
//   and "Script Class: target".  All targets should be Visible, Sensorable,
//   take 4000-20000 damage, and be Targetable.  Never Indestructible.
//   Do NOT make turrets targets.  AI will attack them anyway.
// - There must be a SimGroup "MissionGroup/Triggers" containing an object
//   called "Starter".  Script class: Starter.
// - The Starter trigger should be placed on a Zen pad called
//   "MissionGroup/StarterPad".
//
// OPTIONS:
// - A set of up to 4 posts called "MissionGroup/DirPosts/*Spawn" where * is
//   n, s, e, or w.  These will allow players to select spawn directions.
//   The posts must have Script Class set to their object name, eg. nSpawn.
//------------------------------------------------------------------------------

$missionName = "Venus, the last stand";

exec("multiplayerStdLib.cs");
exec("OVStdLib.cs");

function onMissionStart()
{
   venusSounds();
   OVMissionStart();
}

function onMissionLoad()
{
   cdAudioCycle("Watching", "Cyberntx", "Cloudburst");

   // AI Attackers: 1 = Cybrid, 2 = Human, 3 = mixed.
   $OVattackerTech = 3;

   // Drop zones. Set an entry to 0 to disable drops from that direction.
   // Non-zero integer values indicate relative frequency.
   // Eg. setting $OVdz[0]=3 $OVdz[4]=1 and all the rest to 0 will cause
   // 3 out of 4 drops to be north of the base.
   // 0=N, 1=NE, 2=E, 3=SE, 4=S, 5=SW, 6=W, 7=NW
   $OVdz[0]=1; $OVdz[1]=1; $OVdz[2]=1; $OVdz[3]=1;
   $OVdz[4]=1; $OVdz[5]=1; $OVdz[6]=1; $OVdz[7]=1;

   OVMissionLoad();
}
