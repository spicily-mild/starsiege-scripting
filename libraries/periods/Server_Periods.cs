// FILENAME: Server_Periods.cs
//
// An example server file for periodsLib.cs: deathmatch on four stock maps, one for each period, each on the world where
// that period plays: Mars, Mars, the Moon, Pluto. The maps are the stock ones, unchanged.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL: put this file in the game folder, beside Server_DM_ALL.cs, and periodsLib.cs in the folder multiplayer\.
// TO START:   Starsiege.exe -s Server_Periods.cs     (as with every server file; needs 1.004)

$server::Hostname = "The war, by periods";       // less than 22 characters
$server::Password = "";
$server::MaxPlayers = 8;
$server::TimeLimit = 20;                         // minutes for each map
$server::FragLimit = 0;
$server::TeamPlay = false;
$server::DropInProgress = true;
$server::AllowMixedTech = true;                  // human vehicles may carry Cybrid parts, when their period has come
$server::FactoryVehOnly = false;
$server::MassLimit = 0;
$server::CombatValueLimit = 0;
$server::TechLevelLimit = 0;                     // the periods take the place of this limit

// Not in the public list of servers. Take these two lines out for a public server.
$Server::HostPublicGame = false;
$ServerHeartBeat = false;

// As many maps as there are periods (or twice as many, three times ...): so each map always has the same period.
$MissionCycling::Stage0 = "DM_State_of_Confusion";     // Mars
$MissionCycling::Stage1 = "DM_City_on_the_Edge";       // Mars
$MissionCycling::Stage2 = "DM_Lunacy";                 // the Moon
$MissionCycling::Stage3 = "DM_Fear_in_Isolation";      // Pluto
$server::Mission = $MissionCycling::Stage0;

exec("periodsLib.cs");                                 // the last exec: it brings its own setAllowedItems()

// your own settings go here, for example  $prd_maps = 2;
