// FILENAME: TDM_Respawns.cs
//
// An example map for respawnLib.cs. GAME TYPE: the players together against three groups of Cybrids.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-22; the one who gets out of the ship: 2026-12-23; the squad: 2026-12-24
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_Respawns.mis.
//   2. Put this file and respawnLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Red, Blue and Purple.
//
// WHAT HAPPENS: everybody is Yellow and starts in the yellow base. Round it stand three groups of Cybrids, two of
// three and one of four. Each group comes back in its own way:
//   south (506 m)            half a minute after a death they simply stand there again. These three are a squad: one
//                            leads, the others stay in formation behind it, and one that is back joins them again
//   north-west (626 m)       half a minute after a death, in drop pods, at one of three markers
//   north-east (927 m)       in a dropship. It sets out when all four are dead (or three minutes after the first death,
//                            with those that are) and should have unloaded about a minute later, south-west of their
//                            posts. Shoot it down before that, and the Cybrids aboard never come,
//                            but for one: it jumps out if the ship is still high in the air
// Where a player drops in, a fireball comes down too. It leaves nothing on the ground.
// "redrop", the usual place on a map with drop points of the vehicles' own team, is shown in TDM_Squads.cs. Here every
// group has a post of its own, away from Purple's drop points.
// When the last player leaves the server, the map ends: the next one who comes finds all three groups again.

$missionName = "TDM_Respawns";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");

$rwn_wait = 30;                        // chosen here: half the usual wait, so that a short visit shows more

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
   setGameInfo("<F2>GAME TYPE:<F0>  All players against the Cybrids\n\n<F2>MISSION:<F0>  TDM_Respawns\n\nThree groups of Cybrids stand round the yellow base. Destroyed ones come back:\n\nSOUTH, by the wreck of the big ship: after " @ $rwn_wait @ " seconds they stand there again. They are a squad with a leader.\nNORTH-WEST: after " @ $rwn_wait @ " seconds, in drop pods. Look up.\nNORTH-EAST: when all four are destroyed, a dropship sets out with them. It needs about a minute. Shoot it down before it has unloaded, and those Cybrids never come back. But hit it high up and one of them jumps out.");
}

function onMissionStart()
{
   titanSounds();

   // The places are drop points of the stock .mis, so a vehicle can stand there.
   // false: the squad gets no Guard order of the map's own; true: each vehicle guards its place
   %walk = rwnmap_group("rwnmap_walk", -463, 814, false);
   %pods = rwnmap_group("rwnmap_pods", -491, 1825, true);
   %ship = rwnmap_group("rwnmap_ship", 600, 1688, true);
   rwnmap_make(%ship, 21, 600, 1648, true);     // a fourth: with $rwn_shipLoad at 4 a ship carries the whole group

   // three markers in a group: a pod comes down at one of them
   %spots = newObject("rwnmap_spots", SimGroup);
   addToSet("MissionGroup", %spots);
   rwnmap_spot(%spots, -491, 1825);
   rwnmap_spot(%spots, -611, 1825);
   rwnmap_spot(%spots, -491, 1945);

   // The ship's own landing place, one marker. Looked up in the map's terrain: 184 m from their posts, no steeper than
   // 8 degrees where the vehicles are put down, and more than 300 m (see rwnmap_make) from Yellow's drop points.
   %landing = rwnmap_spot("MissionGroup", 472, 1556);

   rwn_add(%walk, "normal", "", "");
   rwn_squad(%walk, "");               // the formation "Delta"; this group gets no order of the map's own: the
                                       // squad's first orders come from rwn_squad()
   rwn_add(%pods, "pod", %spots, "");
   rwn_add(%ship, "ship", %landing, "");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   rwn_stop();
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

   // added by this map: here the player who leaves still counts, a second later he is gone
   if (playerManager::getPlayerCount() == 1)
      schedule("rwnmap_empty(" @ $rwn_serial @ ");", 1);
}

// A group that was lost with its ship would be missing for the next one who comes. Gen. Raven's Flag Tag maps end in the
// same way when the last player leaves.
function rwnmap_empty(%serial)
{
   if (rwn_live(%serial) && playerManager::getPlayerCount() == 0)
      missionEndConditionMet();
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

   // added by this map: an empty pod where a player drops in
   rwn_playerPod(%this);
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

// Three Cybrids 40 m apart: Goad, Shepherd, Seeker. %guard true: each gets a Guard order on its place a second later.
function rwnmap_group(%name, %x, %y, %guard)
{
   %g = newObject(%name, SimGroup);
   addToSet("MissionGroup", %g);
   rwnmap_make(%g, 21, %x, %y, %guard);
   rwnmap_make(%g, 22, %x + 40, %y, %guard);
   rwnmap_make(%g, 20, %x - 40, %y, %guard);
   return %g;
}

function rwnmap_make(%group, %type, %x, %y, %guard)
{
   %v = newObject("rwnmap_cybrid", Herc, %type);
   setTeam(%v, *IDSTR_TEAM_PURPLE);
   setPilotId(%v, 18);                 // Dynamix's pilotAverageCautious: takes no first target beyond 300 m, so
                                       // no group sets out for the yellow base by itself
   addToSet(%group, %v);               // inside MissionGroup: the next mission load deletes it
   setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
   if (%guard)
      schedule("rwnmap_guard(" @ %v @ ", " @ %x @ ", " @ %y @ ", " @ $rwn_serial @ ");", 1);
}

function rwnmap_guard(%v, %x, %y, %serial)
{
   if (rwn_live(%serial) && rwn_alive(%v))
      order(%v, Guard, %x, %y, getTerrainHeight(%x, %y));
}

function rwnmap_spot(%group, %x, %y)
{
   %m = newObject("rwnmap_spot", SimMarker);
   addToSet(%group, %m);
   setPosition(%m, %x, %y, getTerrainHeight(%x, %y));
   return %m;
}
