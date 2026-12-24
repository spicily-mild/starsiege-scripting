// FILENAME: TDM_BringHome.cs
//
// An example map for bringHomeLib.cs, together with respawnLib.cs. GAME TYPE: all players against the Cybrids.
// Kills count only when you bring them home: they become points on a repair or reload pad.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; the place of $rwn_wait: 2026-12-24
//
// TO INSTALL (the server only; players need to download nothing)
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_BringHome.mis.
//   2. Put this file, bringHomeLib.cs and respawnLib.cs (from the folder "respawns") in multiplayer\.
//      The game folder needs its folder "Temp": the command that copies a vehicle writes a file there.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamYellow = true;  and false for Red, Blue and Purple.
//
// WHAT HAPPENS: everybody is Yellow and starts in the yellow base, which has a repair and a reload pad. Three groups of
// three Cybrids stand 500 to 900 m round it: south, north-west and north-east. After one is destroyed another comes
// down in a drop pod at the same post, $rwn_wait seconds later. One group and home, or one more group first?
// It can be played alone. The yellow row of the team board adds up what everybody has brought home.

$missionName = "TDM_BringHome";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("respawnLib.cs");
$rwn_wait = 90;                        // chosen here: a group cleared stays quiet long enough to choose the way home
exec("bringHomeLib.cs");               // settings of your own go below this line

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
   setGameInfo("<F2>GAME TYPE:<F0>  All players against the Cybrids: bring your kills home\n\n<F2>MISSION:<F0>  TDM_BringHome\n\nA kill gives no points yet: your vehicle carries it. Drive onto a repair or reload pad, and the kills become points. You need not shut down for that.\n\nThe more you bring at once, the more each is worth: 1 kill " @ bhm_worth(1) @ ", 2 kills " @ bhm_worth(2) @ ", 3 kills " @ bhm_worth(3) @ ", 5 kills " @ bhm_worth(5) @ ".\n\nIf your vehicle is destroyed, or the map ends, what it carried is lost.\n\nThree groups of Cybrids stand south, north-west and north-east of the yellow base. Destroyed ones come back after " @ $rwn_wait @ " seconds.");
}

function onMissionStart()
{
   titanSounds();

   // the places are drop points of the stock .mis, so a vehicle can stand there
   bhmmap_group("bhmmap_south", -463, 814);
   bhmmap_group("bhmmap_west", -491, 1825);
   bhmmap_group("bhmmap_east", 600, 1688);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   rwn_stop();
}

// the stock scoreboard with the points brought home and the column "Carried"
function initScoreBoard()
{
   bhm_board();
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

   // added: the kill is carried, or what was carried is lost
   bhm_onDestroyed(%destroyed, %destroyer);

   // from respawnLib.cs: the dead Cybrid goes on the list
   rwn_onDestroyed(%destroyed);
}

// Three Cybrids 40 m apart: Goad, Shepherd, Seeker. They guard where they stand.
function bhmmap_group(%name, %x, %y)
{
   %g = newObject(%name, SimGroup);
   addToSet("MissionGroup", %g);       // the next mission load deletes the group and all in it
   bhmmap_make(%g, 21, %x, %y);
   bhmmap_make(%g, 22, %x + 40, %y);
   bhmmap_make(%g, 20, %x - 40, %y);
   rwn_add(%g, "pod", "", "");
}

function bhmmap_make(%group, %type, %x, %y)
{
   %v = newObject("bhmmap_cybrid", Herc, %type);
   setTeam(%v, *IDSTR_TEAM_PURPLE);
   setPilotId(%v, 18);                 // Dynamix's pilotAverageCautious: takes no first target beyond 300 m, so
                                       // no group sets out for the yellow base by itself
   addToSet(%group, %v);
   setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
   schedule("bhmmap_guard(" @ %v @ ", " @ %x @ ", " @ %y @ ", " @ $rwn_serial @ ");", 1);
}

function bhmmap_guard(%v, %x, %y, %serial)
{
   if (!isObject("MissionGroup/bhmmap_south"))
      return;                                        // another map: a hosted game keeps scheduled text
   if (%serial == $rwn_serial && isObject(%v))
      order(%v, Guard, %x, %y, getTerrainHeight(%x, %y));
}
