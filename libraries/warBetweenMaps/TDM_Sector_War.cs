// FILENAME: TDM_Sector_War.cs
//
// An example for warBetweenMapsLib.cs. GAME TYPE: team deathmatch, Blue against Red, a war over five stock maps from
// Venus to Titan. This one script is all five: it opens the map where the front is.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players download nothing). In full: README.md
//   1. Copy multiplayer\DM_Moonstrike.mis, unchanged, to multiplayer\TDM_Sector_War.mis. The game wants a .mis of this
//      name to be there; the map that is played comes from the list below.
//   2. Put this file, warBetweenMapsLib.cs and wbm_state.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  $server::AllowTeamRed = true;  false for Yellow and
//      Purple,  $server::TimeLimit = 60;  $server::FragLimit = 0;  and one map,
//      $MissionCycling::Stage0 = "TDM_Sector_War";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("warBetweenMapsLib.cs");

// settings of warBetweenMapsLib.cs that you want different go here, for example:  $wbm_goal = 12;

// the line of maps, from Blue's home to Red's
wbm_sector("DM_Bloody_Brunch", "Venus");
wbm_sector("DM_Heavens_Peak", "Earth");
wbm_sector("DM_Moonstrike", "the Moon");
wbm_sector("DM_City_on_the_Edge", "Mars");
wbm_sector("DM_Cold_Titan_Night", "Titan");

wbm_open();
exec($wbm_here @ ".cs");               // the stock map's own script. What stands below comes after it and so replaces it
wbm_rules();

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = false;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   wbm_stop();
}

function player::onRemove(%this)
{
   // left over from multiplayerStdLib.cs
   %vehicle = playerManager::playerNumToVehicleId(%this);
   if(%vehicle != 0)
   {
      if(%vehicle.pad != "")
      {
         // reset the special for the pad this guy was on
         %vehicle.pad.special = "";
      }
   }

   // added by this map
   wbm_onRemove(%this);
}

function vehicle::onAdd(%this)
{
   // left over from DMstdLib.cs
   if($server::TeamPlay != true)
   {
      // see if it is a player
      %player = playerManager::vehicleIdToPlayerNum(%this);
      if(%player == 0)  // that's the server
         return;

      // so it's a player

      // shouldn't have to do this, but oh well
      setTeam(%this, *IDSTR_TEAM_RED);
   }

   // added by this map
   wbm_onAdd(%this);
}

function vehicle::onDestroyed(%destroyed, %destroyer)
{
   // left over from DMstdLib.cs
   // left over from missionStdLib.cs
   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // this is weird but %destroyer isn't necessarily a vehicle
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // enforce the rules
   if($server::TeamPlay == true)
   {
      if(
         (getTeam(%destroyed) == getTeam(%destroyer)) &&
         (%destroyed != %destroyer)
      )
      {
         antiTeamKill(%destroyer);
      }
   }

   // added by this map: the points of the battle
   wbm_onDestroyed(%destroyed, %destroyer);
}

// The scoreboard's team list asks this for its column Score: the points of this battle, in place of DMstdLib.cs's sum.
function getTeamScore(%a)
{
   return wbm_score(%a);
}
