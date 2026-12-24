// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Dedicated server config. Start the server with:  Starsiege.exe -s <the name of this file>
// Use notepad, not a word processor. File must be saved as text only.
//
// This server keeps a log: the file my_server_log.txt in the game's main folder, beside Starsiege.exe.
// THE LOG HOLDS THE NAMES AND NETWORK ADDRESSES (IP) OF THE PLAYERS. Do not pass it on or put it on the web as it is.
// It gets the kills, the final scores of each map and, on DM_ and TDM_ maps, the players who join. The script of a
// map can leave lines out. The file only grows: delete it now and then, while the server is off.

// Must be less then 22 characters
$server::Hostname = "League Night";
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

// Keep the server off the public server lists
$serverHeartBeat = false;
$Server::HostPublicGame = false;

// The game's mission log. Leave blank for none.
$missionLogFile = "my_server_log.txt";

// Mission rotation list. This is the order the worlds will cycle in.
$MissionCycling::Stage0 = "DM_Avalanche";
$server::Mission = $MissionCycling::Stage0;

//Vehicles
allowVehicle(all, TRUE);
//Components
allowComponent(all, TRUE);
//Weapons
allowWeapon(all, TRUE);
