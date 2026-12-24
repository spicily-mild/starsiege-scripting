// FILENAME: DM_Addons.cs
//
// An example map for addonsLib.cs: a deathmatch with two add-ons at once, the practice switch and the kills in a row.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server or the host only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Avalanche.mis, unchanged, to multiplayer\DM_Addons.mis.
//   2. Put this file, addonsLib.cs, addonPractice.cs and addonStreaks.cs in multiplayer\.
//   3. Go back to the main menu, choose Multiplayer again and pick DM_Addons in Create Game.
// TO UNDO: delete those five files.
//
// Every line that belongs to the join point begins with ado_. The rest is a stock map.

$missionName = "DM_Addons";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

exec("addonsLib.cs");
exec("addonPractice.cs");
exec("addonStreaks.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = true;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch with practice\n\n<F2>MISSION:<F0>  DM_Addons\n\nShut down and power up (reactor key, usually Numpad Enter): you are back at your mark, repaired and reloaded, and the stopwatch starts anew.\n\nStay shut down for " @ $ado_practiceHold @ " seconds: your mark is where you stand.");

   ado_onLoad();
}

function onMissionStart()
{
   iceSounds();

   ado_onStart();
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   ado_onEnd();
}

function player::onAdd(%this)
{
   // left over from DMstdLib.cs
   player::onAddLog(%this);

   if($server::TeamPlay == true)
   {
      say(%this,0, *IDMULT_TDM_WELCOME);
   }
   else
   {
      say(%this,0, *IDMULT_DM_WELCOME);
   }

   // added by this map
   ado_onJoin(%this);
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
   ado_onLeave(%this);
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
   ado_onSpawn(%this);
}
