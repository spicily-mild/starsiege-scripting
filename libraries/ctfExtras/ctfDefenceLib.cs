// FILENAME: ctfDefenceLib.cs
//
// Capture the flag for few people: while a team is small, turrets guard its flag; when enough players are there, the
// turrets sleep.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// WHAT THE PLAYERS SEE
//   * With one or two players in a team its base turrets are awake, unless the team is the bigger one. From three on
//     they are switched off. One line to everybody when that changes.
//   * One against one: both bases are guarded. Two against one: only the single player's base is.
//
// HOW TO USE IT (in a map's .cs, on the server; players download nothing)
//   1. Put this file beside the map and write  exec("ctfDefenceLib.cs");  after  exec("CTFstdLib.cs");
//   2. After the exec, change any setting below that you want different.
//   3. In your onMissionStart(), after  initGlobalVars();  name each team's turrets. Colours in small letters:
//         cfx_guard("blue", "MissionGroup/BlueBase/turrets");   a turret that stands in the .mis, or a group of nothing
//                                                               but turrets. They are given to that team
//         cfx_newTurret("blue", 4, -190, -1045, 0);             or a new one: type, x, y, and where it faces (0 north,
//                                                               90 west, 180 south, -90 east). 4 is the short human laser
//      The type numbers: README.md. One the game does not have is refused, with a line in the console.
//   4. In onMissionLoad() call  setRules();  and the Game Info page tells the new rule.
//   5. Your map must not have an adjTeamCount() of its own, or that one must do what the copy here does.
//   A whole map that uses it, with ctfTeamworkLib.cs: CTF_HomeGuard.cs. More: README.md.
//
// WHAT IT REPLACES: getTeamPlayerCount(), and, copied whole from CTFstdLib.cs with lines added, adjTeamCount() and
//   setRules(). No callback: a map's own vehicle::onAdd() and vehicle::onDestroyed() go on working if they keep
//   CTFstdLib.cs's lines.
//
// WHO COUNTS: players who are alive, and for $cfx_away seconds those who were destroyed, so that a death does not wake
//   a turret. Who only sits in the wait room does not count. Computer vehicles do not count.
//
// WHERE IT COMES FROM: the idea, a base that defends itself while few people play, is from a server script for Tribes
//   (1.40). Nothing of it is in here. Stock WAR_Martian_Standoff.cs switches its turrets with the same order(). That the
//   number of players decides is a proposal: we know no Starsiege script that does it, and the numbers are ours.
//
// WHAT IS NOT KNOWN: whether a turret may be switched off and on many times in one game; how strong two are against one
//   Herc. A new turret should reach 200 m (read in the game's program). See README.md.

$cfx_load++;                       // a new number at every load: a text still waiting from an older map stops itself
$cfx_map = $server::Mission;       // the map these files are loaded for; the stock loadMission() sets the name on its right
$cfx_defenceFor = $cfx_map;        // this rule is on for this map

// ---- settings: change them AFTER the exec ----
$cfx_fullTeam = 3;                 // from this many players on a team guards itself
$cfx_away = 45;                    // seconds a destroyed player still counts
$cfx_turretTell = true;            // one line to everybody when turrets wake or sleep

// ---- the file's own ----
$cfx_slots = 12;                   // turrets a team can have
$cfx_turrets["yellow"] = 0;
$cfx_turrets["blue"] = 0;
$cfx_turrets["red"] = 0;
$cfx_turrets["purple"] = 0;
$cfx_awake["yellow"] = 2;          // 0 asleep, 1 awake, 2 not yet told
$cfx_awake["blue"] = 2;
$cfx_awake["red"] = 2;
$cfx_awake["purple"] = 2;
$cfx_outs = 0;                     // numbers those who are out

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// A turret of the .mis, or a group of turrets.
function cfx_guard(%color, %path)
{
   %o = getObjectId(%path);
   if (%o == "" || !isObject(%o))
   {
      echo("ctfDefenceLib: no such turret or group: ", %path);
      return;
   }
   %m = getNextObject(%o, 0);
   if (%m == 0)                                      // nothing in it: it is the turret itself
   {
      cfx_addTurret(%color, %o);
      return;
   }
   %walk = 0;
   while (%m != 0 && %walk < 32)                     // a walk is bounded: one that never ended has hung a server
   {
      cfx_addTurret(%color, %m);
      %walk++;
      %m = getNextObject(%o, %m);
   }
}

function cfx_isColor(%color)
{
   return (%color == "yellow" || %color == "blue" || %color == "red" || %color == "purple");
}

function cfx_newTurret(%color, %type, %x, %y, %heading)
{
   if (!cfx_isColor(%color))
   {
      echo("ctfDefenceLib: the colour is yellow, blue, red or purple, in small letters, not: ", %color);
      return;
   }
   if (%type < 1 || %type > 35 || %type == 24 || %type != floor(%type))
   {
      echo("ctfDefenceLib: datTurret.cs has the types 1 to 35 without 24, not: ", %type);
      return;                                        // newObject() with a type nobody defined ends the server
   }
   %t = newObject("cfx_turret", Turret, %type);
   addToSet("MissionGroup", %t);                     // deleted with it at the next map
   setPosition(%t, %x, %y, getTerrainHeight(%x, %y), %heading);
   cfx_addTurret(%color, %t);
}

function cfx_addTurret(%color, %t)
{
   if (!cfx_isColor(%color))
   {
      echo("ctfDefenceLib: the colour is yellow, blue, red or purple, in small letters, not: ", %color);
      return;
   }
   if ($cfx_turrets[%color] >= $cfx_slots)
   {
      echo("ctfDefenceLib: no more than ", $cfx_slots, " turrets for ", %color);
      return;
   }
   setTeam(%t, colorToTeam(%color));
   $cfx_turrets[%color]++;
   %i = $cfx_turrets[%color];
   $cfx_turret[%color, %i] = %t;
   $cfx_awake[%color] = 2;
   if (%i == 1)
      schedule("cfx_look(" @ $cfx_load @ ");", 1);   // a second later, as orders are given to anything new
}

// ------------------------------------------------------------------------------------------------------------
// Who counts, and who sleeps
// ------------------------------------------------------------------------------------------------------------

// From cfx_look(), a second after a drop-in, a death or a leave.
function cfx_turrets()
{
   %n["yellow"] = 0;
   %n["blue"] = 0;
   %n["red"] = 0;
   %n["purple"] = 0;
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %v = cfx_vehicle(%player);
      if (%v)
      {
         %player.cfx_in = $cfx_load;
         %player.cfx_out = 0;
         %player.cfx_side = teamToColor(getTeam(%v));
      }
      if (%player.cfx_in == $cfx_load)
      {
         if (!%v && !%player.cfx_out)
         {
            $cfx_outs++;                             // just destroyed: he has a while to come back
            %player.cfx_out = $cfx_outs;
            schedule("cfx_gone(" @ $cfx_outs @ ", " @ $cfx_load @ ");", $cfx_away);
         }
         %side = %player.cfx_side;
         %n[%side] = %n[%side] + 1;
      }
   }
   cfx_decide("yellow", %n["yellow"], cfx_most(%n["blue"], %n["red"], %n["purple"]));
   cfx_decide("blue", %n["blue"], cfx_most(%n["yellow"], %n["red"], %n["purple"]));
   cfx_decide("red", %n["red"], cfx_most(%n["yellow"], %n["blue"], %n["purple"]));
   cfx_decide("purple", %n["purple"], cfx_most(%n["yellow"], %n["blue"], %n["red"]));
}

// He did not come back in time: the wait room, the vehicle lab, asleep at his desk.
function cfx_gone(%out, %load)
{
   if (%load != $cfx_load)
      return;
   %players = playerManager::getPlayerCount();
   for (%i = 0; %i < %players; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (%player.cfx_out == %out)
      {
         %player.cfx_in = 0;
         %player.cfx_out = 0;
      }
   }
   cfx_look(%load);
}

function cfx_most(%a, %b, %c)
{
   if (%b > %a)
      %a = %b;
   if (%c > %a)
      %a = %c;
   return %a;
}

// %mine: players of this team; %most: of the biggest other team.
function cfx_decide(%color, %mine, %most)
{
   if ($cfx_turrets[%color] == 0)
      return;
   %before = $cfx_awake[%color];
   %awake = 0;
   if (%mine > 0 && %mine < $cfx_fullTeam && %mine <= %most)
      %awake = 1;
   if (%before != 2 && (%mine == 0 || %most == 0))
      return;                                        // one side only: nothing to win or lose, so nothing is changed
   if (%awake == %before)
      return;

   $cfx_awake[%color] = %awake;
   for (%i = 1; %i <= $cfx_turrets[%color]; %i++)
   {
      %t = $cfx_turret[%color, %i];
      if (isObject(%t) && !isGroupDestroyed(%t))
      {
         if (%awake)
            order(%t, ShutDown, false);
         else
            order(%t, ShutDown, true);
      }
   }
   if (!$cfx_turretTell)
      return;
   if (%awake)
      say(0, 0, "<F2>" @ colorToTeam(%color) @ ":<F0> few players, the base turrets are on.");
   else if (%before == 1)
      say(0, 0, "<F2>" @ colorToTeam(%color) @ ":<F0> the base turrets are off.");
}

function cfx_defenceText()
{
   return "<F2>BASE TURRETS:<F0>\nThey guard a team's flag while the team has fewer than <F3>" @ $cfx_fullTeam @ "<F0> players and is not the bigger one.\n\n";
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
