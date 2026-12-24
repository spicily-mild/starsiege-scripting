// FILENAME: CTF_Teamwork.cs
//
// An example map for ctfTeamworkLib.cs. GAME TYPE: capture the flag, Blue against Purple, with points for helping.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23. The map and its settings are Dynamix's CTF_Balance_of_Power (Chupie Doll & Youth in Asia).
//
// TO INSTALL (the server only; players download nothing)
//   1. Copy multiplayer\CTF_Balance_of_Power.mis, unchanged, to multiplayer\CTF_Teamwork.mis.
//   2. Put this file and ctfTeamworkLib.cs in multiplayer\.
//   3. A dedicated server needs $server::TeamPlay = true; and the teams Blue and Purple in its server file, as in the
//      game's own Server_CTF.cs. The game reads them only there.
// TO UNDO: delete the three files.

$missionName = "CTF_Teamwork";

$maxFlagCount  = 8;          // no of flags required by a team to end the game
$flagValue     = 5;          // points your team gets for capturing
$carrierValue  = 2;          //  "      "    "    "    " killing carrier
$killPoints    = 1;
$deathPoints   = 1;
$flagTime = 240;

exec("multiplayerStdLib.cs");
exec("CTFstdLib.cs");
exec("ctfTeamworkLib.cs");

// your own settings here, after the exec, for example:  $cfx_guardRange = 300;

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
}
