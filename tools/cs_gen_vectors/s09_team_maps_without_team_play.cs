// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>
// Use notepad, not a word processor. File must be saved as text only.

// Must be less then 22 characters
$server::Hostname = "My Maps";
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
$MissionCycling::Stage0 = "CTF_Friends";
$MissionCycling::Stage1 = "tdm_Yard";
$MissionCycling::Stage2 = "My_Arena";
$server::Mission = $MissionCycling::Stage0;

//Vehicles
allowVehicle(all, TRUE);
//Components
allowComponent(all, TRUE);
//Weapons
allowWeapon(all, TRUE);
allowWeapon(101, TRUE); //Laser
