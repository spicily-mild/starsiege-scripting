// FILENAME: DM_Aces.cs
//
// An example map for acesLib.cs. GAME TYPE: deathmatch, the players and named computer aces, all against all.
// Not yet played in the game; read, checked and tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Sacrifice_to_Bast.mis, unchanged, to multiplayer\DM_Aces.mis.
//   2. Put this file and acesLib.cs in multiplayer\.
//   3. $server::TeamPlay must be false, as in every deathmatch.
//
// WHAT HAPPENS: with two players six computer vehicles are on the field, with six or more players two. Up to four of
// them in a map are aces with a name and a record. Scan a vehicle or a building: the kill board of players and aces.

$missionName = "DM_Aces";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("acesLib.cs");

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("SS1", "Newtech", "Yougot");
   setGameInfo("<F2>GAME TYPE:<F0>  Deathmatch with aces\n\n<F2>MISSION:<F0>  DM_Aces\n\nAll against all: the players, the computer's aces and its unnamed pilots. An ace keeps his kills from map to map and gets better with them. If he is destroyed: " @ ace_awayText() @ "\nScan any vehicle or building to see the kill board.\n\n" @ ace_info());
}

function onMissionStart()
{
   desertSounds();

   ace_start("");
}

function onMissionEnd()
{
   // left over from missionStdLib.cs
   logStandardMissionEnd();

   ace_stop();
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
