// FILENAME: CTF_HomeGuard.cs
//
// An example map for ctfDefenceLib.cs, together with ctfTeamworkLib.cs. GAME TYPE: capture the flag, Blue against Purple.
// While a team is small, two turrets guard its flag.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23. The map and its settings are Dynamix's CTF_Balance_of_Power (Chupie Doll & Youth in Asia).
//
// TO INSTALL (the server only; players download nothing)
//   1. Copy multiplayer\CTF_Balance_of_Power.mis, unchanged, to multiplayer\CTF_HomeGuard.mis.
//   2. Put this file, ctfDefenceLib.cs and ctfTeamworkLib.cs in multiplayer\.
//      Without the points for helping: leave ctfTeamworkLib.cs out and delete its exec line below.
//   3. A dedicated server needs $server::TeamPlay = true; and the teams Blue and Purple in its server file, as in the
//      game's own Server_CTF.cs. The game reads them only there.
// TO UNDO: delete the four files.

$missionName = "CTF_HomeGuard";

$maxFlagCount  = 8;          // no of flags required by a team to end the game
$flagValue     = 5;          // points your team gets for capturing
$carrierValue  = 2;          //  "      "    "    "    " killing carrier
$killPoints    = 1;
$deathPoints   = 1;
$flagTime = 240;

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");
exec("ctfTeamworkLib.cs");            // may be left out
exec("ctfDefenceLib.cs");

// your own settings here, after the exec, for example:  $cfx_fullTeam = 4;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = true;

   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = false;
}

function onMissionLoad()
{
   logStandardMissionStart();

   cdAudioCycle("Cyberntx", "Cloudburst", "Terror");
   setRules();                         // again, now that the settings stand
}

function onMissionStart()
{
   initGlobalVars();

   temperateSounds();

   // Two short human laser turrets a base, about 70 m from the flag. Looked up in the .mis: level ground, 50 m and more
   // from the nearest drop point but one (45 m), inside the walls. They face the gate.
   cfx_newTurret("blue", 4, -190, -1045, 0);
   cfx_newTurret("blue", 4, -125, -1060, 0);
   cfx_newTurret("purple", 4, -190, 1270, 180);
   cfx_newTurret("purple", 4, -118, 1275, 180);
}
