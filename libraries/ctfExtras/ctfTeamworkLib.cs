// FILENAME: ctfTeamworkLib.cs
//
// Capture the flag: helping counts too. A few points for guarding your flag, for covering your carrier and for having
// carried the flag that somebody else brought home; and when both flags are away, each team is told where its flag is.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// WHAT THE PLAYERS SEE
//   * +1 for destroying an enemy near your own flag while it is at home.
//   * +1 for destroying an enemy near the team mate who carries a flag.
//   * +2 when a team mate captures the flag you carried and lost not long before.
//   * One short line to the player who gets them, and the points in the Score column. They never decide the match: only
//     flags do, as always.
//   * Both teams' flags are in enemy hands, so nobody can capture: after a minute each team is told who has its flag and
//     where, and again every half minute until a flag is home.
//
// HOW TO USE IT (in a map's .cs, on the server; players download nothing)
//   1. Put this file beside the map and write  exec("ctfTeamworkLib.cs");  after  exec("CTFstdLib.cs");
//   2. After the exec, change any setting below that you want different.
//   3. Your onMissionStart(), if you have one, calls  initGlobalVars();  as every map for CTFstdLib.cs must.
//   4. In onMissionLoad() call  setRules();  and the Game Info page tells the new rules.
//   5. If your map has a function of its own that is copied here (below), your map's wins and that part is lost. Take
//      the lines under "added by ctfTeamworkLib.cs" into yours.
//   A whole map that uses it: CTF_Teamwork.cs. More: README.md.
//
// WHAT IT REPLACES: getTeamPlayerCount(), and these, copied whole from CTFstdLib.cs with lines added: adjTeamCount(),
//   setRules(), vehicle::onDestroyed(), playerDropsFlag(), checkFlagRetrieved(), checkFlagStolen(), getPlayerScore().
//
// WHERE IT COMES FROM: the idea, points for guards and escorts and a call when both flags are away, is from Tribes 2's
//   capture the flag (Dynamix). Nothing of that game is in here. In Starsiege a lost flag flies home at once, so "helped
//   to carry it" is our reading: who lost it, and whose team mate brings it home within 3 minutes. We know no Starsiege
//   script that does any of this: all of it is a proposal, the numbers too. The compass is after the Mercs' map MI_Mars_3_SandD.cs.
//
// WHAT IS NOT KNOWN: whether 250 m is the right distance for Hercs. See README.md.

$cfx_load++;                       // a new number at every load: a text still waiting from an older map stops itself
$cfx_map = $server::Mission;       // the map these files are loaded for; the stock loadMission() sets the name on its right
$cfx_teamworkFor = $cfx_map;       // these rules are on for this map

// ---- settings: change them AFTER the exec ----
$cfx_guardPoints = 1;              // an enemy destroyed near your flag at home; 0: off
$cfx_guardRange = 250;             // metres from the flag
$cfx_escortPoints = 1;             // an enemy destroyed near your team's carrier; 0: off
$cfx_escortRange = 250;            // metres from the carrier
$cfx_assistPoints = 2;             // you lost the flag, a team mate captured it; 0: off
$cfx_assistTime = 180;             // seconds between your loss and the capture
$cfx_standoffAfter = 60;           // seconds with both flags away until the first call; 0: no calls
$cfx_standoffEvery = 30;           // seconds from one call to the next

// ---- the file's own ----
$cfx_lock = 0;                     // 1: a standoff is being watched
$cfx_lockSerial++;                 // which watch counts

// ------------------------------------------------------------------------------------------------------------
// Points
// ------------------------------------------------------------------------------------------------------------

function cfx_give(%player, %points, %text)
{
   if (%points <= 0)
      return;
   if (%player.cfx_pointsLoad != $cfx_load)          // a player's own variables outlive a map
   {
      %player.cfx_pointsLoad = $cfx_load;
      %player.cfx_points = 0;
   }
   %player.cfx_points = %player.cfx_points + %points;
   say(%player, 0, "<F2>+" @ %points @ " teamwork:<F0> " @ %text);
}

function cfx_points(%player)
{
   if (%player.cfx_pointsLoad != $cfx_load)
      return 0;
   return %player.cfx_points;
}

// From vehicle::onDestroyed(). %color: the flag the destroyed one carried, "" for none.
function cfx_onKill(%destroyed, %destroyer, %color)
{
   if ($scoringFreeze || %color != "")
      return;                                        // a carrier has a value of his own in CTFstdLib.cs
   %player = playerManager::vehicleIdToPlayerNum(%destroyer);
   if (%player == 0)
      return;                                        // a turret, a computer vehicle, nobody
   %team = getTeam(%destroyer);
   if (getTeam(%destroyed) == %team)
      return;

   // one kill, one reward: the flag first, then the carrier
   %mine = teamToColor(%team);
   %flag = cfx_flagObject(%mine);                    // "" on a map where this team has no flag
   if ($cfx_guardPoints > 0 && %flag != "" && dataRetrieve(0, strcat(%mine, "FlagCount")) == 0)
   {
      if (getDistance(%destroyed, %flag) <= $cfx_guardRange)
      {
         cfx_give(%player, $cfx_guardPoints, "you guarded your flag.");
         return;
      }
   }
   if ($cfx_escortPoints <= 0)
      return;
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %mate = playerManager::getPlayerNum(%i);
      if (%mate != %player)
      {
         %v = cfx_vehicle(%mate);
         if (%v)
         {
            if (getTeam(%v) == %team && dataRetrieve(%v, "hasFlag") != "")
            {
               if (getDistance(%destroyed, %v) <= $cfx_escortRange)
               {
                  cfx_give(%player, $cfx_escortPoints, "you covered " @ getName(%mate) @ ".");
                  return;
               }
            }
         }
      }
   }
}

// From playerDropsFlag(): who has lost a flag, which one, when. One line a player, so no list grows.
function cfx_onLost(%player, %color)
{
   if (%player == 0 || $scoringFreeze)
      return;                                        // nobody, or a flag given back when nothing counts (matchMode)
   %player.cfx_ranFor = %color;
   %player.cfx_ranLoad = $cfx_load;
   %player.cfx_ranAt = getSimTime();
}

// From checkFlagRetrieved(): the flag %color is brought home by %player.
function cfx_onCapture(%player, %color)
{
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %mate = playerManager::getPlayerNum(%i);
      if (%mate.cfx_ranFor == %color && getTeam(%mate) == getTeam(%player))
      {
         if (%mate != %player && %mate.cfx_ranLoad == $cfx_load)
         {
            if (getSimTime() - %mate.cfx_ranAt <= $cfx_assistTime)
               cfx_give(%mate, $cfx_assistPoints, "you helped to bring the flag home.");
         }
         %mate.cfx_ranFor = "";                      // a loss counts for one capture only
      }
   }
}

// ------------------------------------------------------------------------------------------------------------
// The standoff
// ------------------------------------------------------------------------------------------------------------

function cfx_color(%i)
{
   if (%i == 1)
      return "yellow";
   if (%i == 2)
      return "blue";
   if (%i == 3)
      return "red";
   return "purple";
}

function cfx_flagObject(%color)
{
   return getObjectId(strcat("MissionGroup\\", %color, "Base\\", %color, "Flag"));
}

// Nobody can capture: at least two flags are carried, and every carrier's own flag is away too.
function cfx_locked()
{
   if ($scoringFreeze)
      return 0;
   %n = 0;
   for (%i = 1; %i <= 4; %i++)
   {
      %color = cfx_color(%i);
      if (dataRetrieve(0, strcat(%color, "FlagCarried")))
      {
         %v = cfx_carrier(%color);
         if (%v)
         {
            %n++;
            if (!dataRetrieve(0, strcat(teamToColor(getTeam(%v)), "FlagCarried")))
               return 0;                             // he can bring it home
         }
      }
   }
   if (%n < 2)
      return 0;
   return 1;
}

// After every theft and every loss: does a standoff begin, or has it ended?
function cfx_standoff()
{
   if (!cfx_locked())
   {
      $cfx_lock = 0;
      return;
   }
   if ($cfx_lock || $cfx_standoffAfter <= 0)
      return;                                        // watched already, or not wanted
   $cfx_lock = 1;
   $cfx_lockSerial++;
   schedule("cfx_call(" @ $cfx_lockSerial @ ");", $cfx_standoffAfter);
}

function cfx_call(%serial)
{
   if (%serial != $cfx_lockSerial || !$cfx_lock || $cfx_map != $server::Mission)
      return;                                        // that one is over
   if (!cfx_locked())
   {
      $cfx_lock = 0;
      return;
   }
   for (%i = 1; %i <= 4; %i++)
   {
      %color = cfx_color(%i);
      %v = cfx_carrier(%color);
      if (%v)
         say(cfx_tag(%color), 0, "<F2>Standoff:<F0> " @ getName(%v) @ " has your flag, " @ cfx_where(%v) @ ".");
   }
   %next = $cfx_standoffEvery;
   if (%next < 5)
      %next = 5;
   schedule("cfx_call(" @ %serial @ ");", %next);
}

// say() to a team wants the tag's number, without the star
function cfx_tag(%color)
{
   if (%color == "yellow")
      return IDSTR_TEAM_YELLOW;
   if (%color == "blue")
      return IDSTR_TEAM_BLUE;
   if (%color == "red")
      return IDSTR_TEAM_RED;
   return IDSTR_TEAM_PURPLE;
}

// "about 350 m northeast of the Purple Team's flag stand": from the base of the carrier's own team, to 50 m.
function cfx_where(%v)
{
   %team = getTeam(%v);
   %base = cfx_flagObject(teamToColor(%team));
   %dx = getPosition(%v, x) - getPosition(%base, x);
   %dy = getPosition(%v, y) - getPosition(%base, y);
   %distance = sqrt(%dx * %dx + %dy * %dy);
   if (%distance < 75)
      return "at the " @ %team @ "'s flag stand";
   %dx = %dx / %distance;
   %dy = %dy / %distance;
   %dir = "";
   if (%dy > 0.38)
      %dir = "north";                                // north is +y, east is +x
   if (%dy < -0.38)
      %dir = "south";
   if (%dx > 0.38)
      %dir = %dir @ "east";
   if (%dx < -0.38)
      %dir = %dir @ "west";
   return "about " @ (floor(%distance / 50 + 0.5) * 50) @ " m " @ %dir @ " of the " @ %team @ "'s flag stand";
}

function cfx_teamworkText()
{
   %text = "<F2>TEAMWORK:<F0>\n";
   if ($cfx_guardPoints > 0)
      %text = %text @ "Destroying an enemy within " @ $cfx_guardRange @ " m of your flag at home: <F3>" @ $cfx_guardPoints @ "<F0> more.\n\n";
   if ($cfx_escortPoints > 0)
      %text = %text @ "Destroying an enemy within " @ $cfx_escortRange @ " m of your team's flag carrier: <F3>" @ $cfx_escortPoints @ "<F0> more.\n\n";
   if ($cfx_assistPoints > 0)
      %text = %text @ "You lost the enemy flag and a team mate captures it within " @ $cfx_assistTime @ " seconds: <F3>" @ $cfx_assistPoints @ "<F0>.\n\n";
   if ($cfx_standoffAfter > 0)
      %text = %text @ "When both flags are away, each team is told where its flag is.\n\n";
   return %text;
}

// ------------------------------------------------------------------------------------------------------------
// CTFstdLib.cs's functions, whole, each with a few lines added
// ------------------------------------------------------------------------------------------------------------

function vehicle::onDestroyed(%destroyed,%destroyer)
{
   // left over from CTFstdLib.cs
   %team = getTeam(%destroyed);
   adjTeamCount(%team, -1);
   %teamCount = getTeamPlayerCount(%team);

   if(%teamCount < 1)
   {
	   setFlag(%team, false);
   }

   %color = dataRetrieve(%destroyed, "hasFlag");
   %flagTeam = colorToTeam(%color);

   // if the destroyed vehicle has a flag, it goes back to it's base
   if (%color != "")
   {
      playerDropsFlag(%destroyed);

      // let everyone know this guy drops the flag
      %str =
         *IDMULT_CHAT_SURRENDER_FLAG_1 @
         getName( %destroyed )         @
         *IDMULT_CHAT_SURRENDER_FLAG_2 @
         %flagTeam                     @
         *IDMULT_CHAT_SURRENDER_FLAG_3;

      %soundFile = "";
      if(%flagTeam == *IDSTR_TEAM_RED)
      {
         %soundFile = "red_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_BLUE)
      {
         %soundFile = "blue_flag_sur.wav";
      }
      else if(%flagTeam == *IDSTR_TEAM_YELLOW)
      {
         %soundFile = "yel_flag_sur.wav";
      }
      else
      {
         %soundFile = "purp_flag_sur.wav";
      }

      say( 0, 0, %str, %soundFile );


      if($scoringFreeze == false)
      {
         // destroyer's team gets credit for killing the carrier
         %destroyerTeam = getTeam(%destroyer);

         // only give points if destroyed recovered his/her own flag
         if(%destroyerTeam == colorToTeam(%color))
         {
            %key = strcat(teamToColor(getTeam(%destroyer)), "CarriersKilled");
            dataStore(0, %key, 1 + dataRetrieve(0, %key));

            // player gets credit, too
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.carriersKilled = %player.carriersKilled + 1;
            }
         }

         // echo the surrender to the console for logging
         echo(*IDSTR_CONSOLE_CTF_SURRENDER @ " " @ playerManager::vehicleIdToPlayerNum(%destroyed));
      }
   }
   else
   {
      // not a flag carrier ... is it an enemy?
      if($scoringFreeze == false)
      {
         if(getTeam(%destroyed) != getTeam(%destroyer))
         {
            %player = playerManager::vehicleIdToPlayerNum(%destroyer);
            if(%player != 0)
            {
               %player.genericKills = %player.genericKills + 1;
            }
         }
      }
   }

   // enforce the rules
   if(
      (getTeam(%destroyed) == getTeam(%destroyer)) &&
      (%destroyed != %destroyer)
   )
   {
      antiTeamKill(%destroyer);
   }

   vehicle::onDestroyedLog(%destroyed, %destroyer);

   // give the death messages...
   %message = getFancyDeathMessage(getHUDName(%destroyed), getHUDName(%destroyer));
   if(%message != "")
   {
      say( 0, 0, %message);
   }

   // added by ctfTeamworkLib.cs
   cfx_onKill(%destroyed, %destroyer, %color);
}

function playerDropsFlag(%vehicle)
{
   // left over from CTFstdLib.cs
	// figure out which color of flag the guy is carrying
   %color = dataRetrieve(%vehicle, "hasFlag");
   %team = colorToTeam(%color);
   // the player is no longer carrying this or any flag
   dataRelease(%vehicle, "hasFlag");
   setVehicleSpecialIdentity(%vehicle, false);
   dataStore(0, strcat(%color, "FlagCarried"), 0);

   %teamPlayerCount = getTeamPlayerCount(%team);

   if(%teamPlayerCount < 1)
   {
      setFlag(%team, false);
   }
   else
   {
   	setFlag(%team, true);
   }

   // reset the timer for this person
   %vehicle.timer = 0;

   // turn off the hudtimer
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   setHudTimer(0, 0, "", 1, %player);

   // added by ctfTeamworkLib.cs
   cfx_onLost(%player, %color);
   cfx_standoff();
}

function checkFlagRetrieved(%team, %vehicle)
{
   // left over from CTFstdLib.cs
   %color = teamToColor(%team);

   // you made it back to your own base, do you have any other teams' flags?
   if (dataRetrieve(%vehicle, "hasFlag") == "")
      { return; }

   // is the player's team flag at his base when he brings back the enemy's flag?
   if (dataRetrieve(0, strcat(%color, "FlagCount")) != 0)
      { return; }

   // player is no longer carrying the flag
   %hasColor = dataRetrieve(%vehicle, "hasFlag");
   %flagTeam = colorToTeam(%hasColor);
   playerDropsFlag(%vehicle);

   if($scoringFreeze == false)
   {
      // player's team gets credit for stealing the flag
      %collectedKey = strcat(teamToColor(getTeam(%vehicle)), "FlagsCollected");
      %collectedCount = dataRetrieve(0, %collectedKey);
      %collectedCount = %collectedCount + 1;
      dataStore(0, %collectedKey, %collectedCount);

      // player gets credit also
      %player = playerManager::vehicleIdToPlayerNum(%vehicle);
      %player.flagsCollected = %player.flagsCollected + 1;

      // added by ctfTeamworkLib.cs: here, before winEvent() stops the scoring
      cfx_onCapture(%player, %hasColor);

      // echo the capture to the console for logging
      echo(*IDSTR_CONSOLE_CTF_CAPTURE @ " " @ playerManager::vehicleIdToPlayerNum(%vehicle));

      %needMore = $maxFlagCount - %collectedCount;
      if (%needMore <= 0)
      {
         winEvent(getTeam(%vehicle));
      }
   }

   // let everyone know what happened
   %str =
      *IDMULT_CHAT_CAPTURE_FLAG_1 @
      getName( %vehicle ) @
      *IDMULT_CHAT_CAPTURE_FLAG_2 @
      colorToTeam(%hasColor) @
      *IDMULT_CHAT_CAPTURE_FLAG_3;

   %soundFile = "";
   if(%flagTeam == *IDSTR_TEAM_RED)
   {
      %soundFile = "red_flag_cap.wav";
   }
   else if(%flagTeam == *IDSTR_TEAM_BLUE)
   {
      %soundFile = "blue_flag_cap.wav";
   }
   else if(%flagTeam == *IDSTR_TEAM_YELLOW)
   {
      %soundFile = "yel_flag_cap.wav";
   }
   else
   {
      %soundFile = "purp_flag_cap.wav";
   }

   say( 0, 0, %str, %soundFile );
}

function checkFlagStolen(%team, %vehicle)
{
   // left over from CTFstdLib.cs
   %color = teamToColor(%team);

   // you just hit the trigger at an enemy base, is there a flag here?
   %flagCountKey = strcat(%color, "FlagCount");
   %flagCount = dataRetrieve(0, %flagCountKey);

   if (%flagCount != 0 || dataRetrieve(%vehicle, "hasFlag") != "")
   {
      return;
   }

   if (playerManager::vehicleIdToPlayerNum(%vehicle) == 0)
   {
      return;
   }

   // stop the flag shape from rendering
   setFlag(%team, false);

   // setup the vehicle to carry the flag
   setVehicleSpecialIdentity(%vehicle, true, %color);
   dataStore(%vehicle, "hasFlag", %color);

   // increment flag count so nobody else can pickup this flag
   dataStore(0, %flagCountKey, 1);

   // set global bool for flag of that color
   dataStore(0, strcat(%color, "FlagCarried"), 1);

   // let everyone know what happened
   %str =
         *IDMULT_CHAT_STEAL_FLAG_1 @
         getName( %vehicle ) @
         *IDMULT_CHAT_STEAL_FLAG_2 @
         colorToTeam(%color) @
         *IDMULT_CHAT_STEAL_FLAG_3;

   %soundFile = "";
   if(%team == *IDSTR_TEAM_RED)
   {
      %soundFile = "red_flag_stol.wav";
   }
   else if(%team == *IDSTR_TEAM_BLUE)
   {
      %soundFile = "blue_flag_stol.wav";
   }
   else if(%team == *IDSTR_TEAM_YELLOW)
   {
      %soundFile = "yel_flag_stol.wav";
   }
   else
   {
      %soundFile = "purp_flag_stol.wav";
   }

   say( 0, 0, %str, %soundFile );

   // echo the steal to the console for logging
   echo(*IDSTR_CONSOLE_CTF_STEAL @ " " @ playerManager::vehicleIdToPlayerNum(%vehicle));

   if($flagTime != 0)
   {
      // start a hud timer on the flag carrier
      %player = playerManager::vehicleIdToPlayerNum(%vehicle);

      %vehicle.timer = schedule("carrierDeath(" @ %vehicle @ ");", $flagTime);

      // here we should set the hudtimer
      if(%team == *IDSTR_TEAM_YELLOW)
      {
         %title = *IDMULT_CHAT_YELLOW_FLAG;
      }
      else if(%team == *IDSTR_TEAM_BLUE)
      {
         %title = *IDMULT_CHAT_BLUE_FLAG;
      }
      else if(%team == *IDSTR_TEAM_RED)
      {
         %title = *IDMULT_CHAT_RED_FLAG;
      }
      else if(%team == *IDSTR_TEAM_PURPLE)
      {
         %title = *IDMULT_CHAT_PURPLE_FLAG;
      }

      setHudTimer($flagTime, -1, %title, 1, %player);
   }

   // tell the vehicle where his or her base is
   %playerTeam = getTeam(%vehicle);

   if(%playerTeam == *IDSTR_TEAM_YELLOW)
   {
      if($yellowNavPoint != 0)
         setNavMarker($yellowNavPoint, true, %vehicle);
   } else if(%playerTeam == *IDSTR_TEAM_BLUE)
   {
      if($blueNavPoint != 0)
         setNavMarker($blueNavPoint, true, %vehicle);
   } else if(%playerTeam == *IDSTR_TEAM_RED)
   {
      if($redNavPoint != 0)
         setNavMarker($redNavPoint, true, %vehicle);
   } else if(%playerTeam == *IDSTR_TEAM_PURPLE)
   {
      if($purpleNavPoint != 0)
         setNavMarker($purpleNavPoint, true, %vehicle);
   }

   // added by ctfTeamworkLib.cs
   cfx_standoff();
}

function getPlayerScore(%a)
{
   // left over from CTFstdLib.cs
   return(
      (getPlayerFlags(%a) * $flagValue) +
      (getPlayerCarriersKilled(%a) * $carrierValue) +
      (getPlayerGenericKills(%a) * $killPoints) +
      cfx_points(%a) -                               // added by ctfTeamworkLib.cs
      (getDeaths(%a) * $deathPoints)
   );
}

// ============================================================================================================
// SHARED: this part stands word for word in ctfTeamworkLib.cs and in ctfDefenceLib.cs, so that each works alone and
// both work together, in any order. A change here must be made in both files.
//
// CTFstdLib.cs shows a flag only while its team has somebody alive, and keeps that number in a counter. The counter goes
// wrong: a computer vehicle's death is taken off though it was never added, and it is not set back at a new map. Then a
// flag can stay hidden while its team is playing. So here the players are counted anew each time, and a second after
// every drop-in and every death the flags are looked over.
// ============================================================================================================

// The player's living vehicle, or 0. Nobody has shown what playerNumToVehicleId() gives for a player who went to the
// wait room with Esc while his vehicle still stands there: so the vehicle seen last is kept, with its owner's name on it.
function cfx_vehicle(%player)
{
   %v = playerManager::playerNumToVehicleId(%player);
   if (%v && isObject(%v))
   {
      %player.cfx_vehicle = %v;
      %v.cfx_owner = %player;
   }
   else
   {
      %v = %player.cfx_vehicle;
      if (!%v)
         return 0;
      if (!isObject(%v))
         return 0;
      if (%v.cfx_owner != %player)                   // the number was given to a new object
         return 0;
   }
   if (isGroupDestroyed(%v))
      return 0;                                      // a wreck
   return %v;
}

// How many players of a team are alive. Computer vehicles are not players.
function cfx_count(%team)
{
   %n = 0;
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %v = cfx_vehicle(playerManager::getPlayerNum(%i));
      if (%v)
      {
         if (getTeam(%v) == %team)
            %n++;
      }
   }
   return %n;
}

// The vehicle that carries the flag of this colour, or 0.
function cfx_carrier(%color)
{
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %v = cfx_vehicle(playerManager::getPlayerNum(%i));
      if (%v)
      {
         if (dataRetrieve(%v, "hasFlag") == %color)
            return %v;
      }
   }
   return 0;
}

// Replaces CTFstdLib.cs's counter. Its vehicle::onDestroyed() and playerDropsFlag() ask this function.
function getTeamPlayerCount(%team)
{
   return cfx_count(%team);
}

// CTFstdLib.cs calls this from vehicle::onAdd() and vehicle::onDestroyed(), a map's own copies too: so it is called at
// every drop-in, death and leave.
function adjTeamCount(%team, %amount)
{
   // left over from CTFstdLib.cs
	%key = strcat(%team, "Count");
	dataStore(0, %key, dataRetrieve(0, %key) + %amount);

   // added by ctfExtras: a second later, when the new vehicle or the wreck is there for everybody
   schedule("cfx_look(" @ $cfx_load @ ");", 1);
}

function cfx_look(%load)
{
   if (%load != $cfx_load || $cfx_map != $server::Mission)
      return;                                        // left over from an earlier map, with these files or without
   cfx_flag("yellow");
   cfx_flag("blue");
   cfx_flag("red");
   cfx_flag("purple");
   if ($cfx_defenceFor == $server::Mission)
      cfx_turrets();                                 // cs_lint: ok, it is in ctfDefenceLib.cs, which sets $cfx_defenceFor
}

// Is this flag as it should be? Carried: somebody has it. Else: shown while its team has a player alive.
function cfx_flag(%color)
{
   if (dataRetrieve(0, strcat(%color, "FlagCarried")))
   {
      if (cfx_carrier(%color))
         return;
      dataStore(0, strcat(%color, "FlagCarried"), 0);          // the carrier is gone and nobody was told
      echo("ctfExtras: nobody carries the ", %color, " flag any more");
   }
   %hidden = dataRetrieve(0, strcat(%color, "FlagCount"));     // 1: not at its base
   %count = cfx_count(colorToTeam(%color));
   if (%count > 0 && %hidden == 1)
      setFlag(colorToTeam(%color), true);
   if (%count < 1 && %hidden == 0 && isObject(strcat("MissionGroup\\", %color, "Base\\", %color, "Flag")))
      setFlag(colorToTeam(%color), false);
}

// The lines about these files for the Game Info page.
function cfx_rulesText()
{
   %text = "";
   if ($cfx_teamworkFor == $server::Mission)
      %text = %text @ cfx_teamworkText();            // cs_lint: ok, it is in ctfTeamworkLib.cs, which sets $cfx_teamworkFor
   if ($cfx_defenceFor == $server::Mission)
      %text = %text @ cfx_defenceText();             // cs_lint: ok, it is in ctfDefenceLib.cs, which sets $cfx_defenceFor
   return %text;
}

function setRules()
{
   // left over from CTFstdLib.cs
   // compose a big "rich text" string of the rules to be displayed in the
   // game info panel

   %rules = "<tIDMULT_CTF_GAMETYPE>"      @
            "<tIDMULT_CTF_MAPNAME>"       @
            $missionName                  @
            "<tIDMULT_CTF_OBJECTIVES>"    @
            "<tIDMULT_CTF_OBJECTIVES_2>"  @
            timeDifference($flagTime,0)   @
            "<tIDMULT_CTF_OBJECTIVES_3>"  @
            "<tIDMULT_CTF_SCORING_1>"     @
            "<tIDMULT_CTF_SCORING_2>"     @
            $flagValue                    @
            "<tIDMULT_CTF_SCORING_3>"     @
            "<tIDMULT_CTF_SCORING_4>"     @
            $carrierValue                 @
            "<tIDMULT_CTF_SCORING_5>"     @
            "<tIDMULT_CTF_SCORING_6>"     @
            $deathPoints                  @
            "<tIDMULT_CTF_SCORING_7>"     @
            "<tIDMULT_CTF_SCORING_8>"     @
            $killPoints                   @
            "<tIDMULT_CTF_SCORING_9>"     @
            "<tIDMULT_CTF_SCORING_10>"    @
            $maxFlagCount                 @
            "<tIDMULT_CTF_SCORING_11>"    @
            cfx_rulesText()               @      // added by ctfExtras
            "<tIDMULT_STD_ITEMS>"         @
            "<tIDMULT_CTF_FLAGS>"         @
            "<tIDMULT_CTF_GLOW>"          @
            "<tIDMULT_STD_HEAL>"          @
            "<tIDMULT_STD_RELOAD_1>"      @
            $PadWaitTime                  @
            "<tIDMULT_STD_RELOAD_2>"      @
            "<tIDMULT_STD_ZEN_1>"         @
            $ZenWaitTime                  @
            "<tIDMULT_STD_ZEN_2>";

   setGameInfo(%rules);
}

// ============================================================================================================
// END OF THE SHARED PART
// ============================================================================================================

setRules();                                          // as CTFstdLib.cs does: the page is made anew with our lines
