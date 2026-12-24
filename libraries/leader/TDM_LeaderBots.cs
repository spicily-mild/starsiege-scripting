// FILENAME: TDM_LeaderBots.cs
//
// An example map for leaderLib.cs together with respawnLib.cs. GAME TYPE: team play, Blue against Red, protect your
// leader, with five computer vehicles on each side. For an evening with few people: it goes from one player up, on
// either side.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; players download nothing). In full: README.md
//   1. Copy multiplayer\DM_Cold_Titan_Night.mis, unchanged, to multiplayer\TDM_LeaderBots.mis.
//   2. Put this file, leaderLib.cs and respawnLib.cs (from the folder "respawns") in multiplayer\.
//   3. The folder "Temp" must be there in the game folder: the command that copies a vehicle writes a file in it.
//   4. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = true;  $server::AllowTeamBlue = true;  $server::AllowTeamRed = true;  and false for Yellow
//      and Purple.
//
// THE COMPUTER VEHICLES, on each side: three guards stay at the base, and one of them may be the leader or the decoy
// when the team has fewer than two players in the field. Two raiders drive to the enemy's base and fight there. A
// destroyed one stands at its place again after $rwn_wait seconds.

$missionName = "TDM_LeaderBots";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("leaderLib.cs");
exec("respawnLib.cs");

// settings of leaderLib.cs that you want different go here, for example:  $ldr_win = 3;
$rwn_wait = 20;                        // respawnLib.cs: seconds until a destroyed computer vehicle is back
$ldr_pause = 25;                       // longer than that, so that the guards are back before the next round

$server::HudMapViewOffsetX = -554;     // half way between the two bases
$server::HudMapViewOffsetY = -65;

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

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS3", "SS4", "Watching");
   setGameInfo("<F2>GAME TYPE:<F0>  Protect your leader, Blue against Red\n\n<F2>MISSION:<F0>  " @ $missionName @ "\n\nIn every round each team has a leader and a decoy. Both glow in the colour of their team. Your team knows who is who, the enemy does not.\n\nThe leader is destroyed: the other team wins the round.\nThe decoy is destroyed: everybody knows that it was the decoy.\nNobody has won after " @ timeDifference($ldr_time, 0) @ ": no point.\n\nThe vehicle lab destroys your vehicle, so a leader who goes there loses the round.\n\nComputer vehicles fight on both sides. In a team with fewer than two players in the field, one of them may be the leader or the decoy.\n\nIn the team list, Score is the number of rounds won.");
}

function onMissionStart()
{
   titanSounds();

   // posts at the two bases, 45 m and more from every building and drop point of the stock .mis
   %blueGuards = ldrmap_group("ldrmap_blueGuards");
   ldrmap_make(%blueGuards, *IDSTR_TEAM_BLUE, 5, 100, 150);
   ldrmap_make(%blueGuards, *IDSTR_TEAM_BLUE, 2, -130, 60);
   ldrmap_make(%blueGuards, *IDSTR_TEAM_BLUE, 3, -10, 10);
   %redGuards = ldrmap_group("ldrmap_redGuards");
   ldrmap_make(%redGuards, *IDSTR_TEAM_RED, 5, -1087, -330);
   ldrmap_make(%redGuards, *IDSTR_TEAM_RED, 2, -1130, -110);
   ldrmap_make(%redGuards, *IDSTR_TEAM_RED, 3, -940, -260);
   %blueRaiders = ldrmap_group("ldrmap_blueRaiders");
   ldrmap_make(%blueRaiders, *IDSTR_TEAM_BLUE, 4, -130, -70);
   ldrmap_make(%blueRaiders, *IDSTR_TEAM_BLUE, 4, -230, 50);
   %redRaiders = ldrmap_group("ldrmap_redRaiders");
   ldrmap_make(%redRaiders, *IDSTR_TEAM_RED, 4, -1200, -60);
   ldrmap_make(%redRaiders, *IDSTR_TEAM_RED, 4, -960, -130);
   schedule("ldrmap_orders(" @ %blueGuards @ ", " @ %redGuards @ ", " @ %blueRaiders @ ", " @ %redRaiders @ ", " @ $rwn_serial @ ");", 1);

   // who comes back, and how: respawnLib.cs
   rwn_add(%blueGuards, "normal", "", "");
   rwn_add(%redGuards, "normal", "", "");
   rwn_add(%blueRaiders, "normal", "", "MissionGroup/redBase/NavRed");
   rwn_add(%redRaiders, "normal", "", "MissionGroup/blueBase/NavBlue");

   ldr_start(*IDSTR_TEAM_BLUE, *IDSTR_TEAM_RED);
   ldr_bots(%blueGuards);
   ldr_bots(%redGuards);
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   ldr_stop();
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

   // added by this map: one who leaves is no fallen leader
   ldr_onRemove(%this);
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
   ldr_onAdd(%this);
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

   // added by this map: was it a leader?
   ldr_onDestroyed(%destroyed, %destroyer);

   // added by this map: a computer vehicle goes on the list of those that come back. After the line above, so that the
   // glow is off before the wreck is copied
   rwn_onDestroyed(%destroyed);
}

// The scoreboard's team list asks this for its column Score. It replaces DMstdLib.cs's kills and deaths.
function getTeamScore(%a)
{
   return ldr_rounds(getTeamNameFromTeamId(%a));
}

function ldrmap_group(%name)
{
   %g = newObject(%name, SimGroup);
   addToSet("MissionGroup", %g);
   return %g;
}

// 2 Minotaur, 3 Gorgon, 4 Talon, 5 Basilisk: the same on both sides. The three guards of a side are of three types,
// because the chat names a computer vehicle by its type: "Protect your leader, Gorgon."
function ldrmap_make(%group, %team, %type, %x, %y)
{
   %v = newObject("ldrmap_herc", Herc, %type);
   setTeam(%v, %team);
   setPilotId(%v, 18);                 // Dynamix's pilotAverageCautious: takes no first target beyond 300 m
   addToSet(%group, %v);               // inside MissionGroup: the next mission load deletes it
   setPosition(%v, %x, %y, getTerrainHeight(%x, %y) + 5);
}

// A second later: an order in the moment a vehicle is made is often lost.
function ldrmap_orders(%blueGuards, %redGuards, %blueRaiders, %redRaiders, %serial)
{
   if (%serial != $rwn_serial || !isObject("MissionGroup/ldrmap_blueGuards"))
      return;                                        // another map: a hosted game keeps scheduled text
   ldrmap_hold(%blueGuards);
   ldrmap_hold(%redGuards);
   order(%blueRaiders, Guard, "MissionGroup/redBase/NavRed");
   order(%redRaiders, Guard, "MissionGroup/blueBase/NavBlue");
}

// Each of a group guards the place where it stands.
function ldrmap_hold(%group)
{
   %v = getNextObject(%group, 0);
   for (%walk = 0; %v != 0 && %walk < 8; %walk++)
   {
      order(%v, Guard, getPosition(%v, x), getPosition(%v, y), getPosition(%v, z));
      %v = getNextObject(%group, %v);
   }
}
