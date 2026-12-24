// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// King of the Hill on DM_Bloody_Brunch, a map that came with the game and was not made for this mode.
// Not yet run in the game: the way it uses the map's own pads is new.
//
// Needs KOTHstdLib.cs (RedPhoenix),
// not included with this file. The copy this script was made for has the sha256
// 63a0501fc4fba51e7450e22d786f9c6e61feec73550d4783c0605f7e9d2bc8a0
// (KOTHstdLib.cs names no version or date in its own text.)
//
// HOW TO USE IT
// 1. In the game's multiplayer folder, make a copy of DM_Bloody_Brunch.mis. Name the copy KOTH_Brunch.mis.
//    Do not change it. If a file of that name is there already, keep it, and give the spec another mission_name.
// 2. This file is its script. Save it as KOTH_Brunch.cs in the same folder. KOTHstdLib.cs goes there too.
// 3. The texts of the mode are in its own multiplayer.strings.cs. Put that file into the main Starsiege folder and start
//    the game again. Only one file of that name can be there: it takes the place of another mod's.
// The throne is the pad YellowAmmo. A flag stands on it. KOTHstdLib.cs has some faults; the page KING_OF_THE_HILL.md,
// given with this tool, says how to mend them.
// A dedicated server reads team play and the teams only once, at its start. Write this into its server file,
// without the two slashes in front:
//      $server::TeamPlay = TRUE;
//      $server::AllowTeamRed = FALSE;
//      $server::AllowTeamYellow = TRUE;
//      $server::AllowTeamBlue = FALSE;
//      $server::AllowTeamPurple = TRUE;
// Players need no .mis and no .cs, as the ground of the map came with the game. So say two readmes of other maps; it
// was not tried. A player without the mode's multiplayer.strings.cs may not see the text of the rules.

$missionName = "KOTH_Brunch";

// The flag on the throne. The King's distances are measured from it
$objPerimeter = "MissionGroup\\xKingFlag";

$dist1 = 300; // Max distance
$dist2 = 250; // Prewarn Distance

exec("multiplayerStdLib.cs");
exec("KOTHstdLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;

   $server::disableTeamRed = true;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = false;
}

// The crowning, copied whole from KOTH_Tundra.cs by RedPhoenix
function KingMe::trigger::onEnter(%this, %vehicleId)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicleId);
   %player.name = getName(%player);
   %team = getTeam(playerManager::vehicleIdToPlayerNum(%vehicleId));
   // Global Variable
   if($activeKing == 1)
   {
   }
   else
   {
      playAnimSequence($objPerimeter, 0.0, 1.0 ); // Activate the flag
      Say("Everybody", 1, "" @ %player.name @ *IDMULT_CHAT_KING_CROWNED_2 @ %player.name @ "!");
      $activeKing = 1; // Simple, 1 for yes, 0 for none!
      setVehicleSpecialIdentity(%vehicleId, true, *IDSTR_TEAM_PURPLE);
      schedule("CheckBoundary(" @ %vehicleId @ ");", 2); // Start dist check every 2 secs.
      %playerNum = playerManager::vehicleIdToPlayerNum(%vehicleId);
      dataStore(%playerNum, "isKing", "Yes"); // Remember he is the new king
      dataStore(%playerNum, "crowned", getCrowns(%playerNum) + 1); // & that he has been crowned + 1

      if($server::TeamPlay == true)
      {
         // Handles team colors for crown points
         if(%team == *IDSTR_TEAM_RED)
         {
            $redCrowns++;
         }
         else if(%team == *IDSTR_TEAM_BLUE)
         {
            $blueCrowns++;
         }
         else if(%team == *IDSTR_TEAM_YELLOW)
         {
            $yellowCrowns++;
         }
         else if(%team == *IDSTR_TEAM_PURPLE)
         {
            $purpleCrowns++;
         }
      }
   }
}

// The throne is this pad of the map. The stock line stays, so it goes on working as a pad. Then a player is handed over
// to the crowning. The test for players is this tool's own: without it a computer vehicle would close the throne
function YellowAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
   if(playerManager::vehicleIdToPlayerNum(%object) != 0) // players only
   {
      KingMe::trigger::onEnter(%this, %object);
   }
}
function ZenAmmo::trigger::onEnter(%this, %object)
{
   Zen::onEnter(%this, %object, *IDMULT_CHAT_AMMOPAD, true, true);
   if(playerManager::vehicleIdToPlayerNum(%object) != 0) // players only
   {
      KingMe::trigger::onEnter(%this, %object);
   }
}

function onMissionLoad()
{
   // the flag, put on the pad: the place of its trigger, at the height of the pad itself
   %flag = newObject("xKingFlag", StaticShape, "xMarsFlag_Rebel.dts");
   addToSet("MissionGroup", %flag);
   setPosition(%flag, -1515, -949, 404.7);

   venusSounds();
   cdAudioCycle("SS3", "Gnash");
}
