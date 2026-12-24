// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// More maps for Four Horsemen, the game by Rock (rockshq.com). Save it as horsemenMaps.cs in the folder RocksStuff.
//
// Needs horsemenNavs.cs beside it (given with this tool; not yet run in the game).
// The copy this script was made for has the sha256
// 8d2b576a4b3342b12f1be513f54d70d472e16aab3563efb39764f01cc296f973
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
//      $MissionCycling::Stage5 = "DM_Two";
//      $MissionCycling::Stage6 = "DM_Close";
//      $MissionCycling::Stage7 = "";
// Then look at the server's console: the lines with "horsemenNavs:" tell which bases were made.

exec("RocksStuff\\horsemenNavs.cs");

// The bases of each map: map, base, metres to the east, metres to the north
hmn_place("DM_Two", "YellowBase", -1200, 800);
hmn_place("DM_Two", "RedBase", 1300, 750);

hmn_place("DM_Close", "YellowBase", 0, 0);
hmn_place("DM_Close", "RedBase", 895, 0);
hmn_place("DM_Close", "BlueBase", 0, 895);
hmn_place("DM_Close", "PurpleBase", 2000, 2000);
