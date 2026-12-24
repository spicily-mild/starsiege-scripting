// FILENAME: DM_Baron_Bots.cs
//
// An example map for baronLib.cs. GAME TYPE: Get the Baron with four computer vehicles that play along.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TO INSTALL (the server only; a stock 1.004 client joins without a download)
//   1. Copy multiplayer\DM_Moonstrike.mis, unchanged, to multiplayer\DM_Baron_Bots.mis.
//   2. Put this file and baronLib.cs in multiplayer\.
//   3. A dedicated server needs these lines in its server file, because the game reads them only there:
//      $server::TeamPlay = false;  $server::FragLimit = 0;  $server::TimeLimit = 20;
//
// WHAT HAPPENS: Get the Baron on the moon, for one player or more. Four Cybrids (Seeker, Goad, Shepherd, Adjudicator)
// drop in like players. They set out for the nearest Baron, or for the nearest player while there is none, and shoot at
// what they meet on the way, at each other too. A Cybrid can become a Baron. Destroyed ones are back after 20 seconds.
// The rules are at the top of baronLib.cs.
// The map is DM_Moonstrike by Chupie Doll & Youth in Asia (Dynamix).

$missionName = "DM_Baron_Bots";

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("baronLib.cs");

$server::HudMapViewOffsetX = -1400;    // as in DM_Moonstrike.cs
$server::HudMapViewOffsetY = 2400;

// settings of this map
$brnmap_bots = 4;                      // computer vehicles, 0 to 8
$brnmap_pilot = 18;                    // Dynamix's pilots: 17 weak, 18 average, 20 good, 22 excellent, 24 elite
$brnmap_back = 20;                     // seconds from a Cybrid's death to its return

$brnmap_type[1] = 20;                  // Seeker
$brnmap_type[2] = 21;                  // Goad
$brnmap_type[3] = 22;                  // Shepherd
$brnmap_type[4] = 23;                  // Adjudicator
// a hosted game takes what is scheduled into the next map: a new number at every load, and the map's name, stop it there
$brnmap_serial++;
$brnmap_file = $server::MissionFileName;
for ($brnmap_i = 1; $brnmap_i <= 8; $brnmap_i++)
   $brnmap_bot[$brnmap_i] = 0;

function setDefaultMissionOptions()
{
   $server::TeamPlay = false;
   $server::AllowDeathmatch = true;
   $server::AllowTeamPlay = false;

   $server::AllowTeamRed = true;
   $server::AllowTeamBlue = true;
   $server::AllowTeamYellow = true;
   $server::AllowTeamPurple = true;
}

function onMissionStart()
{
   $zenWaitTime = 90;                  // seconds until the pad is ready again, as in DM_Moonstrike.cs

   moonSounds();

   // added by this map
   for (%i = 1; %i <= $brnmap_bots && %i <= 8; %i++)
      brnmap_make(%i);
}

function onMissionLoad()               // cs_lint: ok, as in the stock maps: it leaves out missionStdLib.cs's log line
{
   cdAudioCycle("Gnash", "Cloudburst", "Cyberntx");

   // added by this map: the rules on the game info page
   brn_rules();
}

function initScoreBoard()              // in place of DMstdLib.cs's
{
   brn_board();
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

   // added by this map: the rules in one line
   brn_welcome(%this);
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

   // added by this map: a player dropped in, somebody to hunt
   brnmap_huntSoon();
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

   // added by this map: titles and points
   brn_onDestroyed(%destroyed, %destroyer);

   // added by this map: the Cybrids come back and look for their next target
   brnmap_onDestroyed(%destroyed);
}

// ---- the computer vehicles ----

function brnmap_make(%i)
{
   %v = newObject("brnmap_bot", Herc, $brnmap_type[(%i - 1) % 4 + 1]);
   setTeam(%v, *IDSTR_TEAM_PURPLE);
   setPilotId(%v, $brnmap_pilot);
   addToSet("MissionGroup", %v);       // the next mission load deletes it
   reDrop(%v);
   brn_bot(%v);                        // it takes part in the game
   $brnmap_bot[%i] = %v;
   brnmap_huntSoon();                  // an order given in this moment is often lost
}

function brnmap_huntSoon()
{
   schedule("brnmap_hunt(" @ $brnmap_serial @ ");", 1);
}

// Everyone's target: the nearest Baron, or the nearest player while there is none.
function brnmap_hunt(%serial)
{
   if (%serial != $brnmap_serial || $server::MissionFileName != $brnmap_file)
      return;
   for (%i = 1; %i <= 8; %i++)
   {
      %v = $brnmap_bot[%i];
      if (%v != 0 && isObject(%v) && !isGroupDestroyed(%v))
      {
         %target = brnmap_nearest(%v);
         if (%target != 0 && %target != %v.brnmap_target)
         {
            %v.brnmap_target = %target;
            order(%v, Attack, %target);
         }
      }
   }
}

function brnmap_nearest(%v)
{
   %best = 0;
   for (%i = 1; %i <= 4; %i++)
      %best = brnmap_nearer(%v, %best, brn_baron(%i));
   if (%best != 0)
      return %best;

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      %best = brnmap_nearer(%v, %best, playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i)));
   return %best;
}

// the one of two that is nearer to %v; a new one that is gone, destroyed or %v itself does not count
function brnmap_nearer(%v, %old, %new)
{
   if (!%new || %new == %v)
      return %old;
   if (!isObject(%new))
      return %old;
   if (isGroupDestroyed(%new))
      return %old;
   if (%old == 0)
      return %new;
   if (getDistance(%v, %new) < getDistance(%v, %old))
      return %new;
   return %old;
}

function brnmap_onDestroyed(%destroyed)
{
   for (%i = 1; %i <= 8; %i++)
   {
      %v = $brnmap_bot[%i];
      if (%v != 0 && %v == %destroyed)
      {
         %v.brnmap_wreck = 1;
         schedule("brnmap_back(" @ %i @ ", " @ %v @ ", " @ $brnmap_serial @ ");", $brnmap_back);
      }
      else if (%v != 0 && isObject(%v))
      {
         if (%v.brnmap_target == %destroyed)
            %v.brnmap_target = 0;      // a new vehicle can get the old one's number
      }
   }
   brnmap_huntSoon();
}

// its wreck goes, a new one drops in
function brnmap_back(%i, %wreck, %serial)
{
   if (%serial != $brnmap_serial || $server::MissionFileName != $brnmap_file)
      return;
   if (isObject(%wreck))
   {
      if (%wreck.brnmap_wreck == 1)
         deleteObject(%wreck);
   }
   brnmap_make(%i);
}
