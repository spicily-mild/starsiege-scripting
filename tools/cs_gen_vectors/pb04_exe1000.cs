// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs PBstdLib.cs (:e: PyRo),
// not included with this file. The copy this script was made for has the sha256
// 1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504
// (PBstdLib.cs names no version or date in its own text.)
//
// Paintball map script. Save it as PB_Old_Arena.cs beside PB_Old_Arena.mis.
// PB Readme.txt says:
//    PB Maps are pretty simple to make expecially with the PBstdLib.cs file. All you do under
//    exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set. If you wish to make
//    PB maps that is all it takes is adding that to your script.
// (The readme's second exec lacks the quote after .cs. Write exec("PBstdLib.cs"); as below.)
// PBstdLib.cs says (over its setAllowedItems()):
//    This is to allow certain weapons only. It is very useful in banning waeapons and components that cause lag
//    it is useful because you dont have to set it in the Server Setup part you just make your server and they are banned.
// Retail 1.000's loadMission() never calls setAllowedItems(): on 1.000 its vehicle, weapon and
// component bans do not run.
// PBstdLib.cs's vehicle::onAttacked() (healObject(%attacked, -50000);) is in effect in this map.

$missionName = "PB_Old_Arena";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("PBstdLib.cs");
