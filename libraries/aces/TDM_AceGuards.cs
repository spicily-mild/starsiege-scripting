// FILENAME: TDM_AceGuards.cs
//
// An example map for acesLib.cs and leashLib.cs together. GAME TYPE: the players together against guarded posts.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_AceGuards.mis.
//   2. Put this file, acesLib.cs and leashLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Red, Blue and Purple.
//
// WHAT HAPPENS: everybody is Yellow and starts in the yellow base. Three posts lie round it, south (506 m), north-west
// (626 m) and north-east (756 m). Four guards with one player, one more for each further player; some are aces. Who is
// chased farther than 300 m from the guard's post gets away: the guard goes home. A destroyed guard is replaced after
// 40 seconds, at a post with no player near it.

$missionName = "TDM_AceGuards";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("acesLib.cs");
exec("leashLib.cs");

$ace_total = 3;
$ace_perPlayer = 1;
$ace_wait = 40;

$server::HudMapViewOffsetX = -222;     // the yellow base's nav marker in the .mis
$server::HudMapViewOffsetY = 1259;

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = false;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = true;
   $server::disableTeamYellow = false;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS3", "SS4", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  All players against the guards\n\n<F2>MISSION:<F0>  TDM_AceGuards\n\nGuards stand at three posts south, north-west and north-east of the yellow base. They do not follow you far. Some are aces with a name: if you destroy one: " @ ace_awayText() @ "\nScan any vehicle or building to see the kill board.\n\n" @ ace_info());
}

function onMissionStart()
{
   titanSounds();

   // The posts are drop points of the stock .mis, so a vehicle can stand there.
   %posts = newObject("acemap_posts", SimGroup);
   addToSet("MissionGroup", %posts);
   acemap_post(%posts, -463, 814);
   acemap_post(%posts, -491, 1825);
   acemap_post(%posts, 472, 1556);

   ace_start(%posts);
   ace_leash($ace_group, 300);         // the group acesLib.cs puts its vehicles in
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   ace_stop();
   ace_leashStop();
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
   ace_onAdd(%this);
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

   // added by this map
   ace_onDestroyed(%destroyed, %destroyer);
}

function vehicle::onScan(%this, %object, %string)
{
   // left over from missionStdLib.cs
   say(%object,0,%string);

   // added by this map
   ace_onScan(%this, %object);
}

function structure::onScan(%this, %object, %string)
{
   // left over from missionStdLib.cs
   say(%object,0,%string);

   // added by this map
   ace_onScan(%this, %object);
}

function acemap_post(%group, %x, %y)
{
   %m = newObject("acemap_post", SimMarker);
   addToSet(%group, %m);
   setPosition(%m, %x, %y, getTerrainHeight(%x, %y));
}
