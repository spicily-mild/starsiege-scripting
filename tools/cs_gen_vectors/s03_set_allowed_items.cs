// Author: cs_gen vectors
// Made with cs_gen.py 1.1 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>
// Use notepad, not a word processor. File must be saved as text only.

// Must be less then 22 characters
$server::Hostname = "Per-map lists";
// Password protection. Leave blank for none.
$server::Password = "";
$server::MaxPlayers = 16;
// Number of kills before server cycles. If zero, kills are never reset.
$server::FragLimit = 0;
// Time limit in minutes before server cycles.
$server::TimeLimit = 20;
$server::MassLimit = 0;
$server::CombatValueLimit = 0;
// TeamPlay false = deathmatch. TeamPlay true = teams
$server::TeamPlay = FALSE;
$server::TeamMassLimit = 0;
$server::TeamCombatValueLimit = 0;
$server::TechLevelLimit = 0;
$server::DropInProgress = TRUE;
$server::AllowMixedTech = TRUE;
$server::FactoryVehOnly = FALSE;

// Mission rotation list. This is the order the worlds will cycle in.
$MissionCycling::Stage0 = "DM_Impact";
$MissionCycling::Stage1 = "DM_Moonstrike";
$server::Mission = $MissionCycling::Stage0;

// These items will be allowed by default -- your mission script can change these
// by calling allowVehicle, allowComponent, or allowWeapon
function setAllowedItems()
{
   //Vehicles
   exec("defaultVehicles.cs");
   allowVehicle(29, FALSE); //Prometheus
   //Components
   allowComponent(all, TRUE);
   allowComponent(875, FALSE); //Field Stabilizer
   //Weapons
   allowWeapon(all, TRUE);
   allowWeapon(3, TRUE); //Disrupter
}
