// Author: cs_gen vectors
// Made with cs_gen.py 1.7 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs PBstdLib.cs (:e: PyRo),
// not included with this file. The copy this script was made for has the sha256
// 1e7c0a68b6ffa765bc0d5c3b6ef0cf6f6f17b75a7121adf3e8b958a850c48504
// (PBstdLib.cs names no version or date in its own text.)
//
// Paintball map script. Save it as PB_Two_Towers.cs beside PB_Two_Towers.mis.
// PB Readme.txt says:
//    PB Maps are pretty simple to make expecially with the PBstdLib.cs file. All you do under
//    exec("DMstdLib.cs"); is add exec("PBstdLib.cs); and you are set. If you wish to make
//    PB maps that is all it takes is adding that to your script.
// (The readme's second exec lacks the quote after .cs. Write exec("PBstdLib.cs"); as below.)
// PBstdLib.cs says (over its setAllowedItems()):
//    This is to allow certain weapons only. It is very useful in banning waeapons and components that cause lag
//    it is useful because you dont have to set it in the Server Setup part you just make your server and they are banned.
// On a dedicated server the bans start with the mission after the first PB map: stdlib.cs calls
// setAllowedItems() before it execs a map's script. In a hosted game they should start with the
// first map: the Create Game screen execs the script when the map is picked (read in the game's
// program, not tried). They stay until a file defines setAllowedItems() again.
// PBstdLib.cs's vehicle::onAttacked() (healObject(%attacked, -50000);) is in effect in this map.
// A dedicated server does not run setDefaultMissionOptions(): set TeamPlay TRUE and the teams
// red and blue in its config.

$missionName = "PB_Two_Towers";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("PBstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   // what can the client choose for a team
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;

   // what can the server admin choose for available teams
   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionStart()
{
   marsSounds();
}

function onMissionLoad()
{
   cdAudioCycle("NewTech", "Terror");
   setGameInfo("<F2>GAME TYPE:<F0>  Paintball\n\n<F2>MISSION:<F0>  Two Towers\n\n<F2>MISSION CREATOR:<F0> Some Mapper \n\n<F2>RULES:<F0>\n\n 1. No seeking weapons of any kind this includes mines.\n 2. Try to keep it fair.\n 3. Try to keep from doing Kamakazi kills \n <F0>\n\n<F2>DOWNLOAD INFO:<F0>\n\nYou can download this and other missions at example.org");
}
