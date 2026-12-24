// FILENAME: TDM_Squads.cs
//
// An example map for respawnLib.cs: squads that come back at their own team's drop points. GAME TYPE: the players
// together (Blue) against two squads of Cybrids (Red).
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-24
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_City_on_the_Edge.mis, unchanged, to multiplayer\TDM_Squads.mis.
//   2. Put this file and respawnLib.cs in multiplayer\. The game folder needs its folder "Temp".
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  and false for Red, Yellow and Purple.
//
// WHAT HAPPENS: Dynamix's map as it is, its own script loaded below. The players start in the south of the city. In the
// north, round the red base, are two squads of four Cybrids:
//   the patrol   drives round four places of the red base. A destroyed one is back after 40 seconds at one of Red's
//                drop points and drives after its squad
//   the guard    stands at the middle of the red base. A destroyed one comes down in a drop pod after 40 seconds at
//                one of Red's drop points, and joins its squad again
// Destroy a leader, and the next one of its squad leads at once.
// The .mis has ten drop points for Red (MissionGroup/DropPointGroup3), and there are eight Cybrids: room for all.

exec("DM_City_on_the_Edge.cs");        // the stock map's script, which loads multiplayerStdLib.cs and DMstdLib.cs
exec("respawnLib.cs");

$missionName = "TDM_Squads";

$rwn_wait = 40;                        // chosen here: a little shorter than usual, so that a short visit shows more

function setDefaultMissionOptions()
{
   $server::TeamPlay = true;
   $server::AllowDeathmatch = false;
   $server::AllowTeamPlay = true;
   $server::AllowTeamRed = false;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = false;
   $server::AllowTeamPurple = false;
   $server::disableTeamRed = true;
   $server::disableTeamBlue = false;
   $server::disableTeamYellow = true;
   $server::disableTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock map: it leaves out missionStdLib.cs's log line
{
   // left over from DM_City_on_the_Edge.cs
   cdAudioCycle("Purge", "Terror", "Watching");

   // added by this map
   setGameInfo("<F2>GAME TYPE:<F0>  All players against the Cybrids\n\n<F2>MISSION:<F0>  TDM_Squads\n\nTwo squads of four Cybrids hold the red base in the north. One drives round it, one stands in the middle.\n\nA destroyed Cybrid is back after " @ $rwn_wait @ " seconds and joins its squad again. When a leader is destroyed, the next one leads.");
}

function onMissionStart()
{
   // left over from DM_City_on_the_Edge.cs
   marsSounds();

   // added by this map
   %patrol = squadmap_group("squadmap_patrol");
   %guard = squadmap_group("squadmap_guard");

   // the patrol's way: four of Red's own drop points in the stock .mis, so a vehicle can stand there
   %way = newObject("squadmap_way", SimGroup);
   addToSet("MissionGroup", %way);
   squadmap_spot(%way, -210, 845);
   squadmap_spot(%way, 149, 844);
   squadmap_spot(%way, 143, 1061);
   squadmap_spot(%way, -175, 1101);

   rwn_add(%patrol, "normal", "redrop", %way);
   rwn_squad(%patrol, "");

   rwn_add(%guard, "pod", "redrop", "MissionGroup/redBase/NavRed");
   rwn_squad(%guard, "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   // added by this map
   rwn_stop();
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

   // added by this map: the dead one goes on the list
   rwn_onDestroyed(%destroyed);
}

// Four Cybrids at Red's drop points: Goad, Shepherd, Seeker, Goad.
function squadmap_group(%name)
{
   %g = newObject(%name, SimGroup);
   addToSet("MissionGroup", %g);
   squadmap_make(%g, 21);
   squadmap_make(%g, 22);
   squadmap_make(%g, 20);
   squadmap_make(%g, 21);
   return %g;
}

function squadmap_make(%group, %type)
{
   %v = newObject("squadmap_cybrid", Herc, %type);
   setTeam(%v, *IDSTR_TEAM_RED);       // before redrop(), which looks for the team's own drop points
   setPilotId(%v, 18);                 // Dynamix's pilotAverageCautious: takes no first target beyond 300 m
   addToSet(%group, %v);               // inside MissionGroup: the next mission load deletes it
   redrop(%v);
}

function squadmap_spot(%group, %x, %y)
{
   %m = newObject("squadmap_spot", SimMarker);
   addToSet(%group, %m);
   setPosition(%m, %x, %y, getTerrainHeight(%x, %y));
}
