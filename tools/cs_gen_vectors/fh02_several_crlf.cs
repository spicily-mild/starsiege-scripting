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
//      $MissionCycling::Stage5 = "DM_My_Map";
//      $MissionCycling::Stage6 = "Old Quarry";
//      $MissionCycling::Stage7 = "DM_Edge";
//      $MissionCycling::Stage8 = "";
// Then look at the server's console: the lines with "horsemenNavs:" tell which bases were made.

exec("RocksStuff\\horsemenNavs.cs");

// The bases of each map: map, base, metres to the east, metres to the north
hmn_place("DM_My_Map", "YellowBase", -1200, 800);
hmn_place("DM_My_Map", "RedBase", 1300, 750);
hmn_place("DM_My_Map", "BlueBase", 1100, -900);
hmn_place("DM_My_Map", "PurpleBase", -1000, -1100);

hmn_place("Old Quarry", "YellowBase", -1000, -1100);
hmn_place("Old Quarry", "RedBase", 1100, -900);
hmn_place("Old Quarry", "BlueBase", 1300, 750);
hmn_place("Old Quarry", "PurpleBase", -1200, 800);

hmn_place("DM_Edge", "YellowBase", -12288, 12288);
hmn_place("DM_Edge", "RedBase", 12288, -12288);
hmn_place("DM_Edge", "BlueBase", 0, 0);
hmn_place("DM_Edge", "PurpleBase", 0, 896);
