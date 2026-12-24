// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// More maps for Four Horsemen, the game by Rock (rockshq.com). Save it as horsemenMaps.cs in the folder RocksStuff.
//
// Needs horsemenNavs.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 00da8da1e113c1ec5e7f7e03b687a2e39130dd9f7c28a65ce2d4cd06f3db4d12
// Needs RocksHorsemen.cs 1.1,
// not included with this file. The copy this script was made for has the sha256
// 3af5bf434388ad01a2e6142dea13abbff0600aaddaafe03d358848a3e936d497
// (RocksHorsemen.cs names no author or date in its own text.)
//
// HOW TO USE IT
// 1. Set up Rock's game first: RocksFourHorsemen.zip, as the RocksGameScripts.doc in it says. Then put this file
//    and horsemenNavs.cs into the folder RocksStuff, beside RocksHorsemen.cs.
// 2. Write this as the very last line of his server file, Rocks4HServer.cs, without the two slashes in front.
//    If it has a line that loads horsemenNavs.cs, put this one in its place:
//      exec("RocksStuff\\horsemenMaps.cs");
// 3. In the same file, put the maps on the server's list. Rock's own list ends with an empty line: write
//    these in its place, without the two slashes in front. If you changed the list, count on from its last
//    number and leave none out:
//      $MissionCycling::Stage5 = "dm_impact";
//      $MissionCycling::Stage6 = "DM_Sacrifice_to_Bast";
//      $MissionCycling::Stage7 = "DM_Lunacy";
//      $MissionCycling::Stage8 = "DM_City_on_the_Edge";
//      $MissionCycling::Stage9 = "CTF_Titanic_Assault";
//      $MissionCycling::Stage10 = "";
// Then look at the server's console: the lines with "horsemenNavs:" tell which bases were made.

exec("RocksStuff\\horsemenNavs.cs");

// The bases of each map: map, base, metres to the east, metres to the north
hmn_place("dm_impact", "YellowBase", -1200, 800);
hmn_place("dm_impact", "RedBase", 1300, 750);
hmn_place("dm_impact", "BlueBase", 1100, -900);
hmn_place("dm_impact", "PurpleBase", -1000, -1100);

hmn_place("DM_Sacrifice_to_Bast", "YellowBase", -1200, 800);
hmn_place("DM_Sacrifice_to_Bast", "RedBase", 1300, 750);
hmn_place("DM_Sacrifice_to_Bast", "BlueBase", 1100, -900);

hmn_place("DM_Terran_conquest", "YellowBase", -1200, 800);
hmn_place("DM_Terran_conquest", "RedBase", 1300, 750);
hmn_place("DM_Terran_conquest", "BlueBase", 1100, -900);
hmn_place("DM_Terran_conquest", "PurpleBase", -1000, -1100);

hmn_place("DM_Lunacy", "YellowBase", -1200, 800);
hmn_place("DM_Lunacy", "RedBase", 1300, 750);
hmn_place("DM_Lunacy", "BlueBase", 1100, -900);
hmn_place("DM_Lunacy", "PurpleBase", -1000, -1100);

hmn_place("DM_City_on_the_Edge", "YellowBase", -1200, 800);
hmn_place("DM_City_on_the_Edge", "RedBase", 1300, 750);
hmn_place("DM_City_on_the_Edge", "BlueBase", 1100, -900);

hmn_place("CTF_Titanic_Assault", "YellowBase", -1200, 800);
hmn_place("CTF_Titanic_Assault", "RedBase", 1300, 750);
