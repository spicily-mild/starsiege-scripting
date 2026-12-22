// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>
// Use notepad, not a word processor. File must be saved as text only.

// Must be less then 22 characters
$server::Hostname = "TDM Night";
// Password protection. Leave blank for none.
$server::Password = "pw";
$server::MaxPlayers = 12;
// Number of kills before server cycles. If zero, kills are never reset.
$server::FragLimit = 25;
// Time limit in minutes before server cycles.
$server::TimeLimit = 30;
$server::MassLimit = 100;
$server::CombatValueLimit = 3000;
// TeamPlay false = deathmatch. TeamPlay true = teams
$server::TeamPlay = TRUE;
$server::TeamMassLimit = 400;
$server::TeamCombatValueLimit = 9000;
$server::TechLevelLimit = 128;
$server::DropInProgress = FALSE;
$server::AllowMixedTech = FALSE;
$server::FactoryVehOnly = TRUE;
$server::AllowTeamRed = TRUE;
$server::AllowTeamYellow = FALSE;
$server::AllowTeamBlue = TRUE;
$server::AllowTeamPurple = FALSE;
// Damage between team-mates: TRUE full, FALSE cut to 1 percent (1.003 patch on; not in retail 1.000)
$server::TeamDamage = FALSE;

// Keep the server off the public server lists
$serverHeartBeat = false;
$Server::HostPublicGame = false;

// Mission rotation list. This is the order the worlds will cycle in.
$MissionCycling::Stage0 = "DM_Avalanche";
$MissionCycling::Stage1 = "DM_Terran_conquest";
$MissionCycling::Stage2 = "DM_Lunacy";
$server::Mission = $MissionCycling::Stage2;

//Vehicles
allowVehicle(all, FALSE);
allowVehicle(20, TRUE); //Seeker
allowVehicle(30, TRUE); //Emancipator
allowVehicle(2, TRUE); //Terran Minotaur
//Components
allowComponent(all, TRUE);
allowComponent(840, FALSE); //Shield Modulator
allowComponent(914, FALSE); //UAP
//Weapons
allowWeapon(all, TRUE);
allowWeapon(112, FALSE); //Qgun
allowWeapon(113, FALSE); //MFAC
