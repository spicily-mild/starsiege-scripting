// Author: cs_gen vectors
// Made with cs_gen.py 1.1 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>
// Use notepad, not a word processor. File must be saved as text only.

// Must be less then 22 characters
$server::Hostname = "Warnings";
// Password protection. Leave blank for none.
$server::Password = "";
$server::MaxPlayers = 20;
// Number of kills before server cycles. If zero, kills are never reset.
$server::FragLimit = 0;
// Time limit in minutes before server cycles.
$server::TimeLimit = 0;
$server::MassLimit = 0;
$server::CombatValueLimit = 0;
// TeamPlay false = deathmatch. TeamPlay true = teams
$server::TeamPlay = TRUE;
$server::TeamMassLimit = 0;
$server::TeamCombatValueLimit = 0;
$server::TechLevelLimit = 0;
$server::DropInProgress = TRUE;
$server::AllowMixedTech = TRUE;
$server::FactoryVehOnly = FALSE;
$server::AllowTeamRed = TRUE;
$server::AllowTeamYellow = TRUE;
$server::AllowTeamBlue = FALSE;
$server::AllowTeamPurple = FALSE;

// Mission rotation list. This is the order the worlds will cycle in.
$MissionCycling::Stage0 = "CTF_Balance_of_Power";
$MissionCycling::Stage1 = "WAR_Martian_Standoff";
$server::Mission = $MissionCycling::Stage0;

// These items will be allowed by default -- your mission script can change these
// by calling allowVehicle, allowComponent, or allowWeapon
function setAllowedItems()
{
   //Vehicles
   exec("defaultVehicles.cs");
   allowVehicle(150, TRUE);
   allowVehicle(20, TRUE); //Seeker
   //Components
   allowComponent(all, FALSE);
   allowComponent(840, TRUE); //Shield Modulator
   allowComponent(875, TRUE); //Field Stabilizer
   //Weapons
   allowWeapon(all, TRUE);
}
