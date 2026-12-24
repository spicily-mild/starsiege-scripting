// FILENAME: respawnLib.cs
//
// Computer-controlled vehicles that are destroyed come back: where they stood, by drop pod out of the sky, or in a
// dropship. Shoot the dropship down before it has unloaded, and the vehicles aboard never come. One of them gets out:
// it jumps while the ship is high in the air, or climbs out when the ship lies on the ground without lift.
// A group can be one squad: a leader, the others in formation behind it, and whoever comes back joins it again.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-22; the one who gets out: 2026-12-23; the place "redrop" and squads: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("respawnLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. Add to your onMissionStart() one line for each group of computer vehicles (Hercs and tanks) that come back:
//         rwn_add(group, way, place, orders);
//      group   the path of the group in the .mis, inside MissionGroup. One side to a group. Vehicles in a group
//              inside it are not seen, nor is a vehicle put into it later
//      way     "normal" (it simply stands there again), "pod" or "ship"
//      place   "redrop" = the next free drop point of its team, as for players: see WHICH PLACE below. Not for a ship.
//              "" = where each stood at the start; else the path of a marker or another object (they arrive there), or
//              of a group of markers or drop points (one of them at random). Its own height counts: it may stand on
//              a building. Give a ship a marker of its own with open ground for 100 m round it
//      orders  "" = each guards the place where it stood at the start; else the path of what they guard, a patrol's
//              markers for instance. This is for those that come back: the first order at the start is your map's
//   4. Copy the stock library's whole vehicle::onDestroyed() (DMstdLib.cs, in a CTF map CTFstdLib.cs) into your map and
//      write  rwn_onDestroyed(%destroyed);  as its last line. Without this line nobody comes back.
//      Do not delete the wrecks yourself: a vehicle comes back as a copy of its wreck.
//   5. In onMissionEnd() call  rwn_stop();
//   6. If you like: the fireball comes down where a player drops in, and leaves nothing on the ground. Write
//      rwn_playerPod(%this);  as the last line of your map's copy of vehicle::onAdd().
//
//   Example (two groups in the map, "red" and "blue", and a marker "redLanding"):
//      exec("respawnLib.cs");
//      $rwn_wait = 90;
//      function onMissionStart()
//      {
//         rwn_add("MissionGroup/red", "ship", "MissionGroup/redLanding", "");
//         rwn_add("MissionGroup/blue", "pod", "", "");
//      }
//      function onMissionEnd()
//      {
//         logStandardMissionEnd();        // what the stock onMissionEnd() does
//         rwn_stop();
//      }
//      function vehicle::onDestroyed(%destroyed, %destroyer)
//      {
//         // here stands everything that is in DMstdLib.cs's vehicle::onDestroyed(), unchanged
//         rwn_onDestroyed(%destroyed);
//      }
//   Whole maps that use it: TDM_Respawns.cs (all three ways) and TDM_Squads.cs ("redrop", two squads).
//
// WHICH PLACE
//   * "redrop" is the usual choice on a normal deathmatch, team deathmatch or capture the flag map. The game's own
//     command redrop() picks the point, so a pod can come down there too ("pod", "redrop").
//   * It needs drop points of that team in the .mis: MissionGroup/DropPointGroup1 is Yellow's, 2 Blue's, 3 Red's,
//     4 Purple's; without team play it is MissionGroup/DropPointGroup. If the team has none, the command takes any drop
//     point of the map, the players' too. With more vehicles than free points the last ones stand on top of each other.
//   * On a map without any drop point the vehicle comes back where it stood at the start, and the console says so.
//   * "" or a marker is for guards with a post of their own, and for new kinds of game whose drop points were not made
//     for these vehicles. With "redrop" and "" as the orders, each drives from the drop point back to its old place.
//
// SQUADS
//   One line more in onMissionStart(), below the group's rwn_add(), makes the group one squad:
//         rwn_squad(group, formation);        rwn_squad("MissionGroup/red", "");
//      formation  "" = "Delta", a wedge; else another name of stock datFormation.cs ("SingleFile"), or one that your map
//                 has made with newFormation() before this line. A squad has 9 vehicles at most, as many as Delta has
//                 places. The leader takes one of them. "Pickup" has places for 7. Where a formation has too few, the
//                 last ones are sent to some place or other (read in 1.004's program)
//   * The squad is formed two seconds later, so its first orders come from here: give it none yourself. The leader gets
//     the orders of rwn_add(); with "" it guards its own place of the start. The others follow it in the formation.
//   * When the leader is destroyed, the next living one leads at once. One that comes back, by any way, joins half a
//     second after it could take orders. When nobody else is alive, it leads.
//   * Whoever joins, the places are dealt again to all: MakeLeader (a new leader only), Formation, the leader's Guard.
//     No script we know deals them to a squad on its way without a new order to its leader, so this one gives it too.
//     Its price: a leader on a patrol starts again at the nearest marker, a leader in a fight is called back from it,
//     and the others drop their targets for a moment (read in 1.004's program). Where many die, give the leader one
//     marker, not a long patrol. Or set  $rwn_squadGuard = false;  then a living leader gets no new order and his patrol
//     goes on: the order Formation reaches only the others (read there too, not seen in play).
//   * Several who join within half a second, a whole ship's load for instance, are one deal, not one each. Orders
//     lie on a pile (read in 1.004's program): one given twice lies on top of the same one, which does no harm.
//   * A wreck in the group takes no place in the formation: the order passes it over (read in 1.004's program). The
//     place of a dead one stays empty until the next deal.
//   * vehicle::onNewLeader() belongs to your map; this file defines none. If you have one, the game runs it inside
//     MakeLeader, before this library's Formation and Guard. So its orders end up below them. When a leader is destroyed
//     it runs twice: the game first names a leader itself, just before vehicle::onDestroyed() (read in 1.004's program).
//     Let it return at once for these groups, and do not write MakeLeader in it.
//   * Put no player's vehicle into the group. The order Formation gives it a place too, and the game would then drive
//     it for him (read in 1.004's program).
//   * recallLib.cs leads its squads itself: a group in its rcl_squad() must not be in rwn_squad(). rwn_add() is fine.
//   * Do not hold a squad with order(..., HoldPosition, true): see below, the ship that leaves. A squad gets many orders.
//   * In deathmatch the members are each other's enemies. The squad is formed, but they will fight.
//
// CAPTURE THE FLAG needs two lines more.
//   * initGlobalVars();  as the first line of your onMissionStart(): yours replaces CTFstdLib.cs's own, which does it.
//   * CTFstdLib.cs counts a team's vehicles, but adds only players' and takes off everybody's. So a computer vehicle's
//     death can hide its team's flag while players are still there. A cure (a proposal, in no script we know): this as
//     the FIRST line of your copy of vehicle::onDestroyed(). The stock lines' own "-1" then takes it off again:
//        if (playerManager::vehicleIdToPlayerNum(%destroyed) == 0) adjTeamCount(getTeam(%destroyed), 1);
//
// GOOD TO KNOW
//   * The game folder needs its folder "Temp": the command that copies a vehicle writes a file there.
//   * Ships are for team play. In deathmatch every vehicle is everybody's enemy, the ship's own side too, so there
//     "ship" becomes "pod".
//   * Where a vehicle or a wreck already is, the next free one of 16 places round it is taken. More than that at one
//     place end up on top of each other.
//   * What comes back is a copy. It has no object name, so a path like "MissionGroup/red/leader" finds nothing any
//     more, and your own %vehicle.something variables are not on it.
//   * A ship collects: it sets out as soon as 4 of a group wait for it ($rwn_shipLoad), or fewer when nobody of the
//     group is left alive, and at the latest 3 minutes after the death of the one that waits longest
//     ($rwn_shipLongest). Give a group with "ship" at least 4 vehicles.
//   * One of those aboard gets out ($rwn_shipJumper) when the ship is shot down on its way in and more than 60 m up: it
//     falls beside the wreck, and a fall hurts nobody. A ship shot down lower, or over its landing place, takes all of
//     them with it. A ship that lies on the ground without lift blows up 3 to 8 seconds later, when one has climbed out.
//     One who is alone aboard gets out too: a last vehicle is not lost with its ship. With $rwn_shipJumper = 0; nobody
//     gets out.
//   * What is lost with a ship stays lost until the map is loaded again, also when everybody has left. So let the map end
//     when the last player leaves, or the next one finds half a game: player::onRemove() in TDM_Respawns.cs.
//   * A group with "ship" can die out: that is meant. While all of a group are waiting it counts as destroyed, so a map
//     must not end on isGroupDestroyed(group).
//   * In a map with ships do not hold computer vehicles with order(..., HoldPosition, true). A ship that leaves is
//     deleted, and a held vehicle that had it as its target can end a 1.004 server at its next order (read in the
//     game's program, not seen).
//   * A vehicle whose name or script class has an onDestroyed function of its own does not reach the general one: call
//     rwn_onDestroyed(%destroyed); from that function.
//   * What does not go as planned is told on the console: look for "respawnLib:".
//
// WHOSE WORK THIS IS (more beside the lines)
//   Dynamix: the wreck copied a minute later (WAR_Martian_Standoff.cs), one of several markers (HE3.cs), a ship that
//     brings vehicles (campaign CE3.cs) or comes from above (hc1.cs), the empty pod where a player drops in
//     (Starsiege_Football.cs; [GoP]~SoMeOnE~TL and pLaGUe-DoG too, GoP_A_Maze_ing_Arena.cs).
//   Rock: the pod that carries a vehicle (RocksHorsemen.cs). Velax: a player's own (S&S Dark Night of the Soul.cs).
//   dun_Starscaper: a ship shot down takes its passengers with it (ab2.cs). Dolf Kooz and Slade: a ship made by script.
//   Dynamix: leader, formation, one order to the leader (campaign HC2.cs), a new leader for a dead one (CC3.cs). A new
//     leader who takes up the squad's path again: HB4.CS. A copy put down by redrop(), back in its squad under the living
//     leader: the battle library tk_lib.cs of the Starsiege reconstruction project, whose maps did it 40,780 times in
//     5.5 hours with 192 computer vehicles. That was on a changed build of the game, not on stock 1.004, and it was that
//     library, not this one.
//   One who jumps out of the falling ship is a proposal: no script we have does it.
//   A dropship that brings dead vehicles back, and can be shot down, is a proposal: no multiplayer script we have does
//     it. So are the waiting list, the search for a free place and the look every 5 seconds.
//
// WHAT IS NOT KNOWN
//   * Whether a ship flies round a hill in its way. It comes down from high up as the campaign's do (hc1.cs).
//   * Whether the ship stands on the ground. Probably it does. This library hangs its marker 5 m over the ground. In a
//     run (retail 1.000) a Terran Dropship stopped 12 m above such a marker and stayed there. But a ship's position is
//     its middle, and this ship is 35 m high: so its underside was at the ground (worked out from its shape, not seen).
//     A Guard order to one marker ON the ground is a landing (read in 1.004's program, and seen in a rebuilt 1.004,
//     not stock).
//   * How long a ship lasts under fire, whether other computer vehicles and turrets shoot at it, and whether it leaves
//     its place to ram an enemy close by: it has no weapons.
//   * How the jump looks. The wreck that falls is drawn by each player's own game (read in 1.004's program, not seen).
//     The one who jumps starts 65 m to the side of the place where the ship was hit, one second later.
//   * Whether a ship comes down that has only lost its engines, still flying. The game tells a script nothing at that
//     moment (read in 1.004's program). If it falls and breaks up on the ground, nobody gets out. See $rwn_shipFall,
//     which is switched off.
//   * Whether a copy keeps its pilot. What is copied holds the pilot's number (read, not run). If yours fly differently
//     after a death, give them their pilot in rwn_bring(), after cloneVehicle(), as Rock's RocksKlones.cs does.
//   * How well a squad keeps together. Rock found the order Formation unreliable and sent his Horsemen to places of their
//     own. One who comes back far away has to drive after the others alone.
//   * Whether the order Formation does something to one who still hangs in his pod. He gets it again when he has landed.
//   * Whether a copy keeps the Speed, HoldFire and other switches your map gave the first one. Do not count on it.
//   * What a vehicle does when its pod comes down on a building, or on somebody who came there in the meantime.
//   * $rwn_playerPods = "inside": Com. Sentinal's tutorial warns that a player's vehicle in a pod "has a tendency to
//     crash the game"; Velax's two maps did it at every drop-in. Try it on a server of your own first.

$rwn_serial++;                  // a new number at every load: what an older mission still had running stops itself
$rwn_mission = $server::MissionFileName;     // the map this file is loaded for, see rwn_live()
$rwn_lanes = 0;                 // groups taken in by rwn_add(), numbered from 1
$rwn_run = 0;                   // ships sent, all groups together

// ---- settings: change them AFTER the exec ----
$rwn_wait = 60;                 // seconds from a death to the return, "normal" and "pod" (WAR_Martian_Standoff.cs: 60)
$rwn_podHeight = 3000;          // metres above the ground where a pod starts (Rock). It falls 400 m a second
$rwn_podSound = false;          // true: everybody hears a meteor (Overrun's OVStdLib.cs, "sfx_meteor.wav")
$rwn_shipLoad = 4;              // a ship is sent when this many of a group wait, and carries them (CE3.cs: 3); at most
                                // 8. When nobody of the group is left alive it is sent with the ones there are
$rwn_shipLongest = 180;         // chosen here: seconds after which it is sent without being full, so that one survivor
                                // far away does not keep the others from coming back; 0: it always waits until full
$rwn_shipHover = 20;            // seconds over the landing place before the vehicles are out (ab2.cs: 20; hc1.cs: 30)
$rwn_shipLost = "for_good";     // the vehicles in a ship shot down never come; "next_ship": they wait for the next one
$rwn_shipText = "<F2>A dropship has been shot down.";       // told to everybody; "": nothing is said
$rwn_shipJumper = 1;            // how many aboard get out of a ship that is lost: 0 nobody; never all of them, but one
                                // who is alone aboard gets out
$rwn_shipJumperText = "<F2>One got out!";                   // told to everybody for each of them; "": nothing is said
$rwn_human = 130;               // the ship for human vehicles: Terran Dropship (111 Knight's Dropship, 132 Conveyor)
$rwn_cybrid = 92;               // the ship for Cybrid vehicles: Cybrid Dropship, the one with the most armor
$rwn_shipFrom = 700;            // metres to the side at which a ship appears (hc1.cs's ships: 230 to 925)
$rwn_shipHeight = 600;          // chosen here: metres above the landing place at which it appears (hc1.cs: 1330 and up)
$rwn_shipFlight = 120;          // chosen here: seconds until a ship that has not arrived is put over the landing place.
                                // The way is about 920 m; in the run a ship made 25 to 35 m a second
$rwn_squadGuard = true;         // when somebody joins a squad, its leader gets his order again; false: not, see SQUADS
$rwn_playerPods = "meteor";     // rwn_playerPod(): "meteor", the player drops in as always and a fireball comes down
                                // where they stand, nothing is left there; "inside", it carries them down, see above
$rwn_playerPodHeight = 1200;    // metres for that empty pod: 3 s of fall, as long as in Starsiege_Football.cs

// ---- numbers of the library itself ----
$rwn_gap = 40;                  // metres from a place that is taken to the next one tried (CE3.cs: 19 to 50 apart)
$rwn_shipGap = 65;              // the same round a ship (CE3.cs: the nearest was put 65 m from the ship's marker)
$rwn_apart = 150;               // chosen here: metres between the landing places of two ships in the air at once
$rwn_room = 25;                 // chosen here: a vehicle nearer than this to a place takes it
$rwn_squadMost = 9;             // vehicles in a squad: the places of "Delta" (datFormation.cs)
$rwn_offMap = -900;             // getTerrainHeight() reads -999 off the map
$rwn_arrive = 60;               // chosen here: metres from its marker within which a ship has arrived (it stops at 12)
$rwn_pause = 10;                // chosen here: seconds at least from one ship of a group to its next
$rwn_wreck = 20;                // chosen here: seconds a ship shot down is left; from 600 m it falls for about 11
$rwn_jumpFrom = 60;             // chosen here: metres; from a ship shot down lower than this nobody jumps
$rwn_fuse = 3;                  // chosen here: a ship without lift blows up this many seconds later, or up to 5 more,
                                // and a second more for each one after the first who gets out

// Switched off (0), a proposal that no game has shown: somebody jumps from a ship that has lost its engines but not yet
// been destroyed. The game tells a script nothing then (read in 1.004's program), so rwn_fallLook() measures: 4 seconds
// after a hit, how many metres does the ship sink in one second? A ship that falls: about 44 (worked out, 9.8 m/s2).
// One that comes in to land: up to 23 (25 to 35 m a second in the run), at its top speed 45. To try it: 35.
// What a run must show first: does a Terran Dropship with both engines shot out fall at all, and how fast?
$rwn_shipFall = 0;

// the place itself, then the eight round it; rwn_clear() goes round twice, the second time twice as far out
$rwn_dx[0] = 0;    $rwn_dy[0] = 0;
$rwn_dx[1] = 1;    $rwn_dy[1] = 0;
$rwn_dx[2] = -1;   $rwn_dy[2] = 0;
$rwn_dx[3] = 0;    $rwn_dy[3] = 1;
$rwn_dx[4] = 0;    $rwn_dy[4] = -1;
$rwn_dx[5] = 1;    $rwn_dy[5] = 1;
$rwn_dx[6] = -1;   $rwn_dy[6] = 1;
$rwn_dx[7] = 1;    $rwn_dy[7] = -1;
$rwn_dx[8] = -1;   $rwn_dy[8] = -1;

Pilot rwn_Pilot
{
   id = 91;                     // chosen here: far from the 28 and up that maps use for their own
   name = "Dropship";
   skill = 0.6;
   accuracy = 0.6;
   aggressiveness = 0.2;
   activateDist = 1.0;          // it must fly on, not take a target (as in the run named above)
   deactivateBuff = 1.0;
   targetFreq = 4.0;
   trackFreq = 1.0;
   fireFreq = 2.0;
   LOSFreq = 1.0;
   orderFreq = 0.5;             // takes up a new order quickly
};

// These four answer for the ships only (the vehicles named "rwn_ship"); no other handler is replaced.
function rwn_ship::vehicle::onArrived(%this, %where)
{
   %lane = %this.rwn_carrier;
   if (%lane <= $rwn_lanes && $rwn_ship[%lane] == %this)      // after rwn_stop() there are no lanes
      rwn_arrived(%lane);
}

// Out of action is as good as shot down: CE2.cs ends its dropship in the same way. Else it could hang or lie there with
// its vehicles still "aboard". It is told once the ship lies on the ground (read in 1.004's program).
function rwn_ship::vehicle::onDisabled(%this)
{
   %lane = %this.rwn_carrier;
   if (%lane <= $rwn_lanes && $rwn_ship[%lane] == %this)
   {
      if ($rwn_state[%lane] == "down")
         return;                                     // told already: rwn_watch() blows it up
      if ($rwn_state[%lane] == "in" || $rwn_state[%lane] == "unload")
      {
         if (rwn_getOut(%lane, false))
         {
            rwn_shipDown(%lane);                     // he needs a moment to get away from it
            return;
         }
      }
   }
   damageObject(%this, 50000);
}

function rwn_ship::vehicle::onAttacked(%this, %attacker)
{
   vehicle::onAttacked(%this, %attacker);            // the general one, as for any vehicle
   if ($rwn_shipFall <= 0)
      return;
   %lane = %this.rwn_carrier;
   if (%lane > $rwn_lanes || $rwn_ship[%lane] != %this || $rwn_state[%lane] != "in" || %this.rwn_look)
      return;
   %this.rwn_look = 1;                               // one look at a time, however often it is hit
   schedule("rwn_fallLook(" @ %lane @ ", " @ $rwn_shipRun[%lane] @ ", " @ $rwn_serial @ ");", 4);
}

function rwn_ship::vehicle::onDestroyed(%destroyed, %destroyer)
{
   vehicle::onDestroyed(%destroyed, %destroyer);     // the death message and the rules, as for any vehicle
   %lane = %destroyed.rwn_carrier;
   if (%lane > $rwn_lanes || $rwn_ship[%lane] != %destroyed)
      return;                                        // the mission has ended, or it was already told
   if ($rwn_state[%lane] != "out")                   // a crash counts too: nobody asks who did it
   {
      echo("respawnLib: ship down, vehicles aboard: ", $rwn_load[%lane], ", ", $rwn_shipLost);
      if ($rwn_shipText != "")
         say(0, 0, $rwn_shipText);
      if ($rwn_state[%lane] == "in" && rwn_isHigh(%destroyed))
         rwn_getOut(%lane, true);
      if ($rwn_shipLost != "next_ship")
      {
         rwn_take(%lane, $rwn_load[%lane]);          // off the list: their copies are never made; the wrecks stay
         $rwn_jumped[%lane] = 0;                     // he was the first of them
      }
   }
   rwn_shipDone(%lane, $rwn_wreck);
}

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

// From onMissionStart(), once for each group.
function rwn_add(%group, %way, %place, %orders)
{
   %g = getObjectId(%group);
   if (%g == "" || !isObject(%g))
   {
      echo("respawnLib: no such group: ", %group);
      return;
   }
   if (%way != "normal" && %way != "pod" && %way != "ship")
   {
      echo("respawnLib: the way is \"normal\", \"pod\" or \"ship\", not: ", %way);
      %way = "normal";
   }
   if (%way == "ship" && $server::TeamPlay != true)
   {
      echo("respawnLib: no team play: a pod in place of a ship for ", %group);
      %way = "pod";
   }
   %redrop = false;
   if (%place == "redrop" || %place == "reDrop")
   {
      %place = "";
      if (%way == "ship")
         echo("respawnLib: a ship needs a landing place, a marker, not \"redrop\": ", %group);
      else
         %redrop = true;
   }
   if (%way == "ship" && %place == "")
      echo("respawnLib: no landing place for ", %group, ": the ship comes down where the first one dead had stood");
   if (%orders != "" && !isObject(%orders))
   {
      echo("respawnLib: no such orders: ", %orders);
      %orders = "";
   }

   $rwn_lanes++;
   %lane = $rwn_lanes;
   $rwn_group[%lane] = %g;
   $rwn_way[%lane] = %way;
   $rwn_orders[%lane] = %orders;
   $rwn_n[%lane] = 0;                                // how many wait for a ship: $rwn_q[lane, 1] and up
   $rwn_due[%lane] = 0;                              // 1: a ship is to come at the latest time, 2: a full one now
   $rwn_call[%lane] = 0;                             // which call counts: a later one replaces an earlier one
   $rwn_state[%lane] = "";                           // the ship: "" none, "in", "unload", "out"; "down": lost
   $rwn_ship[%lane] = 0;
   $rwn_load[%lane] = 0;
   $rwn_jumped[%lane] = 0;                           // how many have got out of it: the first ones on the list
   $rwn_land[%lane] = 0;                             // its two markers, made for the first ship
   $rwn_away[%lane] = 0;
   $rwn_place[%lane] = %place;
   $rwn_redrop[%lane] = %redrop;                     // the game's own drop points
   $rwn_squad[%lane] = "";                           // the formation, when rwn_squad() has made the group a squad
   $rwn_lead[%lane] = 0;                             // who leads it; 0: nobody is there
   $rwn_forming[%lane] = false;                      // the places are to be dealt in a moment
   $rwn_places[%lane] = 0;                           // how many places: $rwn_placeAt[lane, 1] and up

   %count = 0;
   %walk = 0;
   %v = getNextObject(%g, 0);
   while (%v != 0 && %walk < 64)                     // a walk is bounded: one that never ended has hung a server
   {
      if (getVehicleName(%v) != false)               // a marker or a building in the group is no vehicle
      {
         %v.rwn_lane = %lane;
         %count++;
      }
      %walk++;
      %v = getNextObject(%g, %v);
   }
   $rwn_size[%lane] = %count;
   if (%count == 0)
      echo("respawnLib: no vehicle in ", %group);

   // a vehicle or a marker made and placed in this same moment still reads 0 0 0
   schedule("rwn_ready(" @ %lane @ ", " @ $rwn_serial @ ");", 1);
}

// From onMissionStart(), after the group's rwn_add(): the group is one squad.
function rwn_squad(%group, %formation)
{
   %g = getObjectId(%group);
   %lane = 0;
   for (%i = 1; %i <= $rwn_lanes; %i++)
   {
      if ($rwn_group[%i] == %g)
         %lane = %i;
   }
   if (%lane == 0)
   {
      echo("respawnLib: rwn_squad() wants a group that rwn_add() has taken in, not: ", %group);
      return;
   }
   if ($rwn_size[%lane] > $rwn_squadMost)
   {
      echo("respawnLib: more than ", $rwn_squadMost, " vehicles are no squad, make two groups of: ", %group);
      return;
   }
   if ($server::TeamPlay != true)
      echo("respawnLib: no team play: the members of a squad are enemies: ", %group);
   if (%formation == "")
      %formation = "Delta";
   $rwn_squad[%lane] = %formation;
   rwn_formIn(%lane, 2);                             // after rwn_ready(), which reads where they stand
}

// At the end of the map's vehicle::onDestroyed().
function rwn_onDestroyed(%destroyed)
{
   %lane = %destroyed.rwn_lane;
   if (!%lane || %lane > $rwn_lanes || %destroyed.rwn_dead)
      return;                                        // a player's vehicle, a ship or a stranger; or told a second time
   %destroyed.rwn_dead = 1;
   %destroyed.rwn_team = getTeam(%destroyed);        // here it still gives the wreck's team (CTFstdLib.cs)
   rwn_keepHome(%destroyed);

   if ($rwn_squad[%lane] != "" && $rwn_lead[%lane] == %destroyed)
   {
      $rwn_lead[%lane] = 0;
      rwn_newLeader(%lane);                          // at once, as stock CC3.cs
   }

   if ($rwn_way[%lane] != "ship")
   {
      schedule("rwn_bring(" @ %destroyed @ ", " @ %lane @ ", " @ $rwn_serial @ ");", $rwn_wait);
      return;
   }
   %destroyed.rwn_tech = getVehicleTechBase(%destroyed);
   %destroyed.rwn_since = getSimTime();
   $rwn_n[%lane]++;
   %n = $rwn_n[%lane];
   $rwn_q[%lane, %n] = %destroyed;
   rwn_callShip(%lane);
}

// At the end of the map's vehicle::onAdd(). The place is read a moment later: nobody has shown that a vehicle already
// stands on its drop point inside vehicle::onAdd().
function rwn_playerPod(%this)
{
   if (playerManager::vehicleIdToPlayerNum(%this) == 0)
      return;                                        // the computer's
   schedule("rwn_podFor(" @ %this @ ", " @ $rwn_serial @ ");", 0.1);
}

// From the map's onMissionEnd(). On a game hosted with Create Game, text already scheduled goes on into the next
// mission; this makes all of this library's stop.
function rwn_stop()
{
   $rwn_serial++;
   $rwn_lanes = 0;
}

// Is this still the map a scheduled call was made on? A loadMission() typed on the console of a hosted game ends a map
// without onMissionEnd(), and the next one may be without this library. Stock loadMission() sets both names; but
// $server::Mission a script may write in mid-game, to choose the next map.
function rwn_live(%serial)
{
   return (%serial == $rwn_serial && $server::MissionFileName == $rwn_mission);
}

// ------------------------------------------------------------------------------------------------------------
// Places
// ------------------------------------------------------------------------------------------------------------

// A second after rwn_add(): where the vehicles stand, and the places they come back to.
function rwn_ready(%lane, %serial)
{
   if (!rwn_live(%serial))
      return;
   %walk = 0;
   %v = getNextObject($rwn_group[%lane], 0);
   while (%v != 0 && %walk < 64)
   {
      if (%v.rwn_lane == %lane)
         rwn_keepHome(%v);
      %walk++;
      %v = getNextObject($rwn_group[%lane], %v);
   }
   rwn_addPlaces(%lane, $rwn_place[%lane]);
}

// getPosition() of a group reads 0 (seen in a run): so a marker is told from a group of markers.
function rwn_hasPlace(%o)
{
   return (getPosition(%o, x) != 0 || getPosition(%o, y) != 0 || getPosition(%o, z) != 0);
}

// One object, or the members of a group, into $rwn_placeAt[lane, 1] and up.
function rwn_addPlaces(%lane, %place)
{
   if (%place == "")
      return;
   %p = getObjectId(%place);
   if (%p == "" || !isObject(%p))
   {
      echo("respawnLib: no such place: ", %place);
      return;
   }
   %n = 0;
   if (rwn_hasPlace(%p))
   {
      %n = 1;
      $rwn_placeAt[%lane, 1] = %p;
   }
   else
   {
      %walk = 0;
      %o = getNextObject(%p, 0);
      while (%o != 0 && %walk < 64)
      {
         if (rwn_hasPlace(%o))
         {
            %n++;
            $rwn_placeAt[%lane, %n] = %o;
         }
         %walk++;
         %o = getNextObject(%p, %o);
      }
   }
   if (%n == 0)
      echo("respawnLib: an empty group, or a group of groups, is no place: ", %place);
   $rwn_places[%lane] = %n;
}

function rwn_keepHome(%v)
{
   if (%v.rwn_home)
      return;
   %v.rwn_home = 1;
   %v.rwn_homeX = getPosition(%v, x);
   %v.rwn_homeY = getPosition(%v, y);
   %v.rwn_homeZ = getPosition(%v, z);
   %v.rwn_homeD = getPosition(%v, d);
}

// Where %v comes back, before anybody asks whether that place is free: $rwn_x, $rwn_y, $rwn_z, $rwn_face.
function rwn_place(%v, %lane)
{
   $rwn_x = %v.rwn_homeX;
   $rwn_y = %v.rwn_homeY;
   $rwn_z = %v.rwn_homeZ;
   $rwn_face = %v.rwn_homeD;
   if ($rwn_places[%lane] < 1)
      return;
   %i = randomInt(1, $rwn_places[%lane]);
   %p = $rwn_placeAt[%lane, %i];
   if (!isObject(%p))
      return;
   $rwn_x = getPosition(%p, x);
   $rwn_y = getPosition(%p, y);
   $rwn_z = getPosition(%p, z);
   $rwn_face = getPosition(%p, d);
}

// The game's own command puts %v, its team already set, on the next drop point, and its place can be read at once (seen
// in a run). false: there is none on this map. Then it would stand at 0 0 0, under the ground (read, not seen).
function rwn_dropPoint(%v, %lane)
{
   redrop(%v);
   if (!rwn_hasPlace(%v))
   {
      echo("respawnLib: no drop points on this map: vehicles come back where they stood at the start");
      $rwn_redrop[%lane] = false;
      return false;
   }
   $rwn_x = getPosition(%v, x);
   $rwn_y = getPosition(%v, y);
   $rwn_z = getPosition(%v, z);
   $rwn_face = getPosition(%v, d);
   return true;
}

// Proposal. Moves $rwn_x, $rwn_y, $rwn_z to the first free place: the place itself (%from 0) or one of the sixteen
// round it (%from 1), %gap metres apart.
function rwn_clear(%from, %gap)
{
   %cx = $rwn_x;
   %cy = $rwn_y;
   for (%i = %from; %i < 17; %i++)
   {
      %k = %i;
      %far = %gap;
      if (%i > 8)
      {
         %k = %i - 8;
         %far = %gap * 2;
      }
      %x = %cx + $rwn_dx[%k] * %far;
      %y = %cy + $rwn_dy[%k] * %far;
      %ground = getTerrainHeight(%x, %y);
      if (%ground > $rwn_offMap && !rwn_taken(%x, %y))
      {
         $rwn_x = %x;
         $rwn_y = %y;
         if (%i > 0 || $rwn_z < %ground)
            $rwn_z = %ground;                        // else its own height: it may stand on a building
         return;
      }
   }
   echo("respawnLib: no free place round ", %cx, " ", %cy, ": a vehicle is put there all the same");
   %ground = getTerrainHeight(%cx, %cy);
   if ($rwn_z < %ground)
      $rwn_z = %ground;
}

// Does a player's vehicle, or one of the vehicles that come back, stand there? Wrecks count.
function rwn_taken(%x, %y)
{
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %v = playerManager::playerNumToVehicleId(playerManager::getPlayerNum(%i));
      if (%v)                                        // none: he is in the vehicle bay
      {
         if (rwn_isNear(%v, %x, %y))
            return true;
      }
   }
   for (%lane = 1; %lane <= $rwn_lanes; %lane++)
   {
      %walk = 0;
      %v = getNextObject($rwn_group[%lane], 0);
      while (%v != 0 && %walk < 64)
      {
         if (%v.rwn_lane && rwn_isNear(%v, %x, %y))
            return true;
         %walk++;
         %v = getNextObject($rwn_group[%lane], %v);
      }
   }
   return false;
}

function rwn_isNear(%v, %x, %y)
{
   if (!isObject(%v))
      return false;
   if (%v.rwn_till && %v.rwn_till > getSimTime())    // on its way: the place it is going to
   {
      %dx = %v.rwn_toX - %x;
      %dy = %v.rwn_toY - %y;
   }
   else
   {
      %dx = getPosition(%v, x) - %x;
      %dy = getPosition(%v, y) - %y;
   }
   return rwn_within(%dx, %dy, $rwn_room);
}

// A square, not a circle: the square of a distance beyond 1000 m is kept as text like 1.23456e+06.
function rwn_within(%dx, %dy, %far)
{
   return (%dx < %far && %dx > -%far && %dy < %far && %dy > -%far);
}

// ------------------------------------------------------------------------------------------------------------
// One vehicle comes back
// ------------------------------------------------------------------------------------------------------------

function rwn_alive(%v)
{
   if (!%v || !isObject(%v))
      return false;
   if (isGroupDestroyed(%v))
      return false;
   return true;
}

// Is this still the wreck that was put on the list? The number of a deleted wreck is given to the next object made.
function rwn_isWreck(%old, %lane)
{
   if (!isObject(%old))
      return false;
   return (%old.rwn_lane == %lane && %old.rwn_dead == 1);
}

// The copy of a wreck, not yet put anywhere; 0: there is none. The wreck is deleted, so never call this from its event.
function rwn_copy(%old, %lane)
{
   if (!rwn_isWreck(%old, %lane))
   {
      echo("respawnLib: the wreck ", %old, " is gone, so that vehicle does not come back");
      return 0;
   }

   // the copy has the loadout, the script class, the team and (read in the file format, not run) the pilot of the wreck
   %clone = cloneVehicle(%old);
   if (!%clone)
   {
      echo("respawnLib: no copy of ", %old, ": is there a folder Temp in the game folder?");
      return 0;
   }
   if (%old.rwn_team != false)                       // neutral reads False
      setTeam(%clone, %old.rwn_team);                // Com. Sentinal's respawnVehicle()
   %clone.rwn_home = 1;
   %clone.rwn_homeX = %old.rwn_homeX;
   %clone.rwn_homeY = %old.rwn_homeY;
   %clone.rwn_homeZ = %old.rwn_homeZ;
   %clone.rwn_homeD = %old.rwn_homeD;

   // Proposal: the wreck goes in the same moment (stock: 10 s later; in a run: 1 s). One killed at its post lies on the
   // very place its copy wants.
   deleteObject(%old);
   return %clone;
}

// Always from schedule(), see rwn_copy().
function rwn_bring(%old, %lane, %serial)
{
   if (!rwn_live(%serial))
      return;
   %clone = rwn_copy(%old, %lane);
   if (!%clone)
      return;
   %stands = false;                                  // true: redrop() has put it down already
   if ($rwn_way[%lane] == "ship")
   {
      $rwn_x = $rwn_landX[%lane];
      $rwn_y = $rwn_landY[%lane];
      $rwn_z = $rwn_offMap;                          // the ground's height is taken, wherever the ship hangs
      $rwn_face = %clone.rwn_homeD;
      rwn_clear(1, $rwn_shipGap);                    // round the ship, not under it
   }
   else
   {
      if ($rwn_redrop[%lane])
         %stands = rwn_dropPoint(%clone, %lane);
      if (!%stands)
      {
         rwn_place(%clone, %lane);
         rwn_clear(0, $rwn_gap);
      }
   }
   // only now, or the copy itself would have been in the way. In MissionGroup: the next mission load deletes it
   addToSet($rwn_group[%lane], %clone);
   %clone.rwn_lane = %lane;

   %wait = 1;                                        // an order in the moment a vehicle is made is often lost
   if ($rwn_way[%lane] == "pod")
   {
      // Rock's form: the vehicle waits up at the pod's start. All six numbers are given, so nothing depends on
      // setDropPodParams(), and nothing is left set for the next map
      %high = $rwn_z + $rwn_podHeight;
      setPosition(%clone, $rwn_x, $rwn_y, %high, $rwn_face);
      dropPod($rwn_x, $rwn_y, %high, $rwn_x, $rwn_y, $rwn_z + 10, %clone);
      %wait = $rwn_podHeight / 400 + 1;              // 400 m a second: Dynamix's own sum, multiplayerStdLib.cs
      if ($rwn_podSound == true)
         say(0, 0, "sfx_meteor.wav");
   }
   else if (!%stands)
      setPosition(%clone, $rwn_x, $rwn_y, $rwn_z + 5, $rwn_face);
   rwn_onItsWay(%clone, %lane, %wait);
}

// It stands on the ground %wait seconds from now: its place is kept free until then, and then it gets its order.
function rwn_onItsWay(%clone, %lane, %wait)
{
   %clone.rwn_toX = $rwn_x;
   %clone.rwn_toY = $rwn_y;
   %clone.rwn_till = getSimTime() + %wait;

   schedule("rwn_order(" @ %clone @ ", " @ %lane @ ", " @ $rwn_serial @ ");", %wait);
}

function rwn_order(%v, %lane, %serial)
{
   if (!rwn_live(%serial) || !rwn_alive(%v))
      return;
   if (%v.rwn_lane != %lane)
      return;
   if ($rwn_squad[%lane] != "")
      rwn_formIn(%lane, 0.5);
   else
      rwn_send(%v, %lane);
}

// The orders of rwn_add(), for one vehicle or for the leader of a squad.
function rwn_send(%v, %lane)
{
   if ($rwn_orders[%lane] != "")
      order(%v, Guard, $rwn_orders[%lane]);
   else
      order(%v, Guard, %v.rwn_homeX, %v.rwn_homeY, getTerrainHeight(%v.rwn_homeX, %v.rwn_homeY));
}

// ------------------------------------------------------------------------------------------------------------
// A squad
// ------------------------------------------------------------------------------------------------------------

// One deal for all who join within this time.
function rwn_formIn(%lane, %wait)
{
   if ($rwn_forming[%lane])
      return;
   $rwn_forming[%lane] = true;
   schedule("rwn_form(" @ %lane @ ", " @ $rwn_serial @ ");", %wait);
}

function rwn_form(%lane, %serial)
{
   if (!rwn_live(%serial))
      return;
   $rwn_forming[%lane] = false;
   %lead = $rwn_lead[%lane];
   if (!rwn_alive(%lead) || !%lead.rwn_leads)        // the second: a deleted leader's number was given to another one
   {
      rwn_newLeader(%lane);
      return;
   }
   order($rwn_group[%lane], Formation, $rwn_squad[%lane]);
   if ($rwn_squadGuard == true)
      rwn_send(%lead, %lane);
}

// The first of the group that lives and stands on the ground. Nobody: the next one to come back asks again.
function rwn_newLeader(%lane)
{
   %walk = 0;
   %new = 0;
   %v = getNextObject($rwn_group[%lane], 0);
   while (%v != 0 && %walk < 64)
   {
      if (!%new && %v.rwn_lane == %lane && !%v.rwn_dead)
      {
         if (rwn_alive(%v) && !(%v.rwn_till && %v.rwn_till > getSimTime()))
            %new = %v;
      }
      %walk++;
      %v = getNextObject($rwn_group[%lane], %v);
   }
   $rwn_lead[%lane] = %new;
   if (!%new)
      return;
   %new.rwn_leads = 1;

   // Stock's order of the calls (HC2.cs): MakeLeader also moves the vehicle to the front of its group, where the order
   // Formation looks for the leader
   order(%new, MakeLeader, true);
   order($rwn_group[%lane], Formation, $rwn_squad[%lane]);
   rwn_send(%new, %lane);
}

// ------------------------------------------------------------------------------------------------------------
// The ship
// ------------------------------------------------------------------------------------------------------------

// Proposal: the waiting list. The dead of a group are collected: the ship is sent when it is full. One ship at a time
// for a group. Nobody waits twice, so the list is never longer than the group.
function rwn_callShip(%lane)
{
   if ($rwn_due[%lane] == 2 || $rwn_state[%lane] != "" || $rwn_n[%lane] < 1)
      return;
   %wait = $rwn_pause;
   // the second: what is left of a lost ship's load does not wait for the one who got out
   if (rwn_isFull(%lane) || $rwn_jumped[%lane] > 0)
      $rwn_due[%lane] = 2;                           // now: this call takes the place of the one for the latest time
   else
   {
      if ($rwn_due[%lane] == 1 || $rwn_shipLongest <= 0)
         return;
      $rwn_due[%lane] = 1;
      %first = $rwn_q[%lane, 1];                     // the one that has waited longest
      %wait = $rwn_shipLongest;
      if (rwn_isWreck(%first, %lane))
         %wait = $rwn_shipLongest - (getSimTime() - %first.rwn_since);
      if (%wait < $rwn_pause)
         %wait = $rwn_pause;
   }
   rwn_launchIn(%lane, %wait);
}

function rwn_launchIn(%lane, %wait)
{
   $rwn_call[%lane]++;
   schedule("rwn_launch(" @ %lane @ ", " @ $rwn_call[%lane] @ ", " @ $rwn_serial @ ");", %wait);
}

// How many go into one ship: 1 to 8, a whole number.
function rwn_shipMax()
{
   %max = floor($rwn_shipLoad);
   if (%max < 1)
      return 1;
   if (%max > 8)
      return 8;
   return %max;
}

// Enough for a ship, or nobody left alive who could still join them.
function rwn_isFull(%lane)
{
   if ($rwn_n[%lane] >= rwn_shipMax())
      return true;
   %walk = 0;
   %v = getNextObject($rwn_group[%lane], 0);
   while (%v != 0 && %walk < 64)
   {
      if (%v.rwn_lane == %lane && !%v.rwn_dead)
      {
         if (rwn_alive(%v))
            return false;
      }
      %walk++;
      %v = getNextObject($rwn_group[%lane], %v);
   }
   return true;
}

// A number that is no Flyer's ends the server with no message: only the ships that carry somebody in the campaign.
function rwn_shipId(%id, %else)
{
   if (%id == 92 || %id == 111 || %id == 130 || %id == 132)
      return %id;
   echo("respawnLib: no dropship has the number ", %id);
   return %else;
}

function rwn_launch(%lane, %call, %serial)
{
   if (!rwn_live(%serial) || $rwn_call[%lane] != %call)
      return;                                        // the mission has ended, or a full ship was called in its place
   $rwn_due[%lane] = 0;

   // who is still there
   %n = 0;
   for (%i = 1; %i <= $rwn_n[%lane]; %i++)
   {
      %old = $rwn_q[%lane, %i];
      if (rwn_isWreck(%old, %lane))
      {
         %n++;
         $rwn_q[%lane, %n] = %old;
      }
      else
         echo("respawnLib: the wreck ", %old, " is gone, so that vehicle does not come back");
   }
   $rwn_n[%lane] = %n;
   if (%n < 1)
      return;
   %first = $rwn_q[%lane, 1];

   rwn_place(%first, %lane);
   %x = $rwn_x;
   %y = $rwn_y;
   %z = getTerrainHeight(%x, %y);
   if ($rwn_z > %z)
      %z = $rwn_z;                                   // the marker stands on a building

   // two groups can have one landing place: while the other's ship is there, this one waits
   for (%other = 1; %other <= $rwn_lanes; %other++)
   {
      if ($rwn_state[%other] != "")
      {
         if (rwn_within($rwn_landX[%other] - %x, $rwn_landY[%other] - %y, $rwn_apart))
         {
            $rwn_due[%lane] = 2;                     // it was due: asked again soon, whoever is alive by then
            rwn_launchIn(%lane, $rwn_pause);
            return;
         }
      }
   }
   $rwn_landX[%lane] = %x;
   $rwn_landY[%lane] = %y;

   // it comes from one of the four quarters, where there is ground. Headings: 0 north, 90 west
   %quarter = randomInt(1, 4);
   %try = 0;
   while (%try < 4)
   {
      %sx = %x + $rwn_dx[%quarter] * $rwn_shipFrom;
      %sy = %y + $rwn_dy[%quarter] * $rwn_shipFrom;
      %try++;
      if (getTerrainHeight(%sx, %sy) > $rwn_offMap)
         %try = 4;
      else
      {
         %quarter++;
         if (%quarter > 4)
            %quarter = 1;
      }
   }
   %face = 90;
   if (%quarter == 2)
      %face = -90;
   if (%quarter == 3)
      %face = 180;
   if (%quarter == 4)
      %face = 0;

   // It flies to a marker. Sent to x, y, z it passes over the place, and vehicle::onArrived comes 45 times, the first
   // after 0.2 s (seen in a run)
   if (!$rwn_land[%lane])
   {
      $rwn_land[%lane] = rwn_marker("rwn_land");
      $rwn_away[%lane] = rwn_marker("rwn_away");
   }
   setPosition($rwn_land[%lane], %x, %y, %z + 5);
   setPosition($rwn_away[%lane], %sx, %sy, %z + $rwn_shipHeight);

   %id = rwn_shipId($rwn_human, 130);
   if (%first.rwn_tech == "C")
      %id = rwn_shipId($rwn_cybrid, 92);
   %v = newObject("rwn_ship", Flyer, %id);
   if (!%v)
   {
      rwn_callShip(%lane);
      return;
   }
   setTeam(%v, %first.rwn_team);
   setPilotId(%v, 91);
   addToSet("MissionGroup", %v);
   setPosition(%v, %sx, %sy, %z + $rwn_shipHeight, %face);

   $rwn_run++;
   %v.rwn_carrier = %lane;
   %v.rwn_run = $rwn_run;
   $rwn_ship[%lane] = %v;
   $rwn_shipRun[%lane] = $rwn_run;
   $rwn_load[%lane] = rwn_shipMax();
   if ($rwn_load[%lane] > %n)
      $rwn_load[%lane] = %n;
   $rwn_state[%lane] = "in";
   $rwn_seen[%lane] = 0;
   $rwn_since[%lane] = getSimTime();

   // the markers have moved, the ship is new: the order comes a second later
   schedule("rwn_fly(" @ %lane @ ", " @ $rwn_run @ ", " @ %serial @ ");", 1);
   schedule("rwn_watch(" @ %lane @ ", " @ $rwn_run @ ", " @ %serial @ ");", 5);
}

function rwn_marker(%name)
{
   %m = newObject(%name, ESNavMarker);
   addToSet("MissionGroup", %m);
   setNavMarker(%m, true);                           // as in the run; whether players see the marker is not known
   return %m;
}

// Is the group's ship still there, and still that ship? The number of a deleted one is given to the next object made.
function rwn_isShip(%lane, %run)
{
   %ship = $rwn_ship[%lane];
   if ($rwn_shipRun[%lane] != %run || !rwn_alive(%ship))
      return false;
   return (%ship.rwn_run == %run);
}

function rwn_fly(%lane, %run, %serial)
{
   if (!rwn_live(%serial) || !rwn_isShip(%lane, %run))
      return;
   order($rwn_ship[%lane], HoldFire, true);          // as in the run
   order($rwn_ship[%lane], Speed, high);
   if ($rwn_state[%lane] == "in")
      order($rwn_ship[%lane], Guard, $rwn_land[%lane]);
   if ($rwn_state[%lane] == "out")
      order($rwn_ship[%lane], Guard, $rwn_away[%lane]);
}

// The ship has reached the place it was sent to. Asked twice, it answers once: "a dropship will pass through the point
// twice" (SoMeOnE, dropship.cs).
function rwn_arrived(%lane)
{
   %ship = $rwn_ship[%lane];
   if ($rwn_state[%lane] == "in")
   {
      if (rwn_isAt(%ship, $rwn_land[%lane]))
      {
         $rwn_state[%lane] = "unload";
         schedule("rwn_unload(" @ %lane @ ", " @ $rwn_shipRun[%lane] @ ", " @ $rwn_serial @ ");", $rwn_shipHover);
      }
      else if (!%ship.rwn_early)                     // told once: it says how a ship comes down
      {
         %ship.rwn_early = 1;
         %up = getPosition(%ship, z) - getPosition($rwn_land[%lane], z);
         %off = getDistance(%ship, $rwn_land[%lane]);
         echo("respawnLib: vehicle::onArrived came too early, ", %off, " m from the marker, ", %up, " m above it");
      }
   }
   else if ($rwn_state[%lane] == "out" && rwn_isAt(%ship, $rwn_away[%lane]))
      rwn_shipDone(%lane, 1);
}

// ---- one gets out of a ship that is lost: a proposal, in no script we have ----

function rwn_isHigh(%ship)
{
   %ground = getTerrainHeight(getPosition(%ship, x), getPosition(%ship, y));
   return (getPosition(%ship, z) - %ground > $rwn_jumpFrom);
}

// The first ones on the list jump, or climb out on the ground (%high false), one after the other. Gives back how many.
// The ship's place is read now: it may be gone when they are made.
function rwn_getOut(%lane, %high)
{
   %count = floor($rwn_shipJumper);
   %most = $rwn_load[%lane] - 1;
   if (%most < 1)
      %most = 1;                                     // he is alone
   if (%count > %most)
      %count = %most;
   if (%count < 1 || $rwn_load[%lane] < 1)
      return 0;
   %ship = $rwn_ship[%lane];
   %x = floor(getPosition(%ship, x));                // whole metres: a tiny number is written 1e-05, no form for text
   %y = floor(getPosition(%ship, y));
   %z = floor(getTerrainHeight(%x, %y));
   if (%z <= $rwn_offMap)
   {
      echo("respawnLib: the ship is off the map: nobody gets out");
      return 0;                                      // he would fall for ever
   }
   if (%high)
      %z = floor(getPosition(%ship, z));
   %from = %x @ ", " @ %y @ ", " @ %z;
   for (%i = 1; %i <= %count; %i++)
      schedule("rwn_jump(" @ $rwn_q[%lane, %i] @ ", " @ %lane @ ", " @ %from @ ", " @ $rwn_serial @ ");", %i);
   $rwn_jumped[%lane] = %count;                      // rwn_shipDone() takes them off the list
   return %count;
}

function rwn_jump(%old, %lane, %x, %y, %z, %serial)
{
   if (!rwn_live(%serial))
      return;
   %clone = rwn_copy(%old, %lane);
   if (!%clone)
      return;
   $rwn_x = %x;
   $rwn_y = %y;
   $rwn_z = $rwn_offMap;                             // rwn_clear() puts the ground's height here
   rwn_clear(1, $rwn_shipGap);                       // beside the ship, over a place where nobody stands
   addToSet($rwn_group[%lane], %clone);
   %clone.rwn_lane = %lane;
   if (%z < $rwn_z + 5)
      %z = $rwn_z + 5;
   setPosition(%clone, $rwn_x, $rwn_y, %z, %clone.rwn_homeD);
   // A fall from 1000 m did no damage and called nothing (seen in runs). The time is worked out from 9.8 m/s2; in the
   // runs they fell faster, so he stands when his order comes
   %wait = sqrt((%z - $rwn_z) / 4.9) + 1;
   %blown = $rwn_fuse + $rwn_jumped[%lane] + 4;      // see rwn_watch()
   if ($rwn_state[%lane] == "down" && %wait < %blown)
      %wait = %blown;                                // his way may lead past the ship: he waits until it has blown up
   rwn_onItsWay(%clone, %lane, %wait);
   if ($rwn_shipJumperText != "")
      say(0, 0, $rwn_shipJumperText);
}

// The ship is lost but still there: it neither unloads nor flies on. rwn_watch() blows it up.
function rwn_shipDown(%lane)
{
   $rwn_state[%lane] = "down";
   $rwn_since[%lane] = getSimTime();
}

// Only when $rwn_shipFall is set: twice for a hit, a second apart. A ship that sinks too fast to be landing is lost.
function rwn_fallLook(%lane, %run, %serial)
{
   if (!rwn_live(%serial) || !rwn_isShip(%lane, %run) || $rwn_state[%lane] != "in")
      return;
   %ship = $rwn_ship[%lane];
   if (%ship.rwn_look == 1)
   {
      %ship.rwn_look = 2;
      %ship.rwn_lookZ = getPosition(%ship, z);
      schedule("rwn_fallLook(" @ %lane @ ", " @ %run @ ", " @ %serial @ ");", 1);
      return;
   }
   %ship.rwn_look = 0;                               // the next hit may look again
   %sunk = %ship.rwn_lookZ - getPosition(%ship, z);
   if (%sunk <= $rwn_shipFall || !rwn_isHigh(%ship))
      return;
   echo("respawnLib: the ship falls, ", %sunk, " m in a second");
   if (rwn_getOut(%lane, true))
      rwn_shipDown(%lane);
}

// The height is asked by itself: whether getDistance() counts it, nobody has shown.
function rwn_isAt(%ship, %marker)
{
   %up = getPosition(%ship, z) - getPosition(%marker, z);
   return (getDistance(%ship, %marker) < $rwn_arrive && %up < $rwn_arrive && %up > -$rwn_arrive);
}

function rwn_unload(%lane, %run, %serial)
{
   if (!rwn_live(%serial) || $rwn_shipRun[%lane] != %run || $rwn_state[%lane] != "unload")
      return;                                        // shot down in the meantime
   $rwn_state[%lane] = "out";                        // from here on its death takes nobody with it
   $rwn_seen[%lane] = 0;
   $rwn_since[%lane] = getSimTime();
   for (%i = 1; %i <= $rwn_load[%lane]; %i++)
      rwn_bring($rwn_q[%lane, %i], %lane, %serial);
   rwn_take(%lane, $rwn_load[%lane]);
   schedule("rwn_fly(" @ %lane @ ", " @ %run @ ", " @ %serial @ ");", 3);
}

// Takes the first %count off the list; the others move up.
function rwn_take(%lane, %count)
{
   %left = $rwn_n[%lane] - %count;
   for (%i = 1; %i <= %left; %i++)
   {
      %from = %i + %count;
      $rwn_q[%lane, %i] = $rwn_q[%lane, %from];
   }
   $rwn_n[%lane] = %left;
}

// This ship is finished with: it goes %wait seconds later, never inside its own event, and the next one is called.
function rwn_shipDone(%lane, %wait)
{
   schedule("rwn_shipGone(" @ $rwn_ship[%lane] @ ", " @ $rwn_shipRun[%lane] @ ", " @ $rwn_serial @ ");", %wait);
   $rwn_state[%lane] = "";
   $rwn_ship[%lane] = 0;
   $rwn_load[%lane] = 0;
   rwn_callShip(%lane);                              // before he who got out is taken off: the others wait no longer
   rwn_take(%lane, $rwn_jumped[%lane]);
   $rwn_jumped[%lane] = 0;
}

function rwn_shipGone(%v, %run, %serial)
{
   if (!rwn_live(%serial) || !isObject(%v))
      return;
   if (%v.rwn_run == %run)
      deleteObject(%v);
}

// Proposal. vehicle::onArrived decides; this look every 5 s is for a ship that is held up, so that its group is not
// left waiting for ever, and it says so on the console.
function rwn_watch(%lane, %run, %serial)
{
   if (!rwn_live(%serial) || $rwn_shipRun[%lane] != %run || $rwn_state[%lane] == "")
      return;
   %ship = $rwn_ship[%lane];
   if (!rwn_isShip(%lane, %run))
   {
      echo("respawnLib: the ship was removed by something else; who was aboard waits for the next one");
      rwn_shipDone(%lane, 1);
      return;
   }
   if ($rwn_state[%lane] == "down")
   {
      // the last one is out $rwn_jumped seconds after the first sign: a second more for each one after the first
      if (getSimTime() - $rwn_since[%lane] >= $rwn_fuse + $rwn_jumped[%lane] - 1)
         damageObject(%ship, 50000);
   }
   else if ($rwn_state[%lane] != "unload")
   {
      %to = $rwn_land[%lane];
      if ($rwn_state[%lane] == "out")
         %to = $rwn_away[%lane];
      if (rwn_isAt(%ship, %to))
      {
         $rwn_seen[%lane]++;
         if ($rwn_seen[%lane] > 3)                   // 15 s there: in the run the last 60 m took 7 s
         {
            echo("respawnLib: the ship has been at its marker for 15 s without vehicle::onArrived: it goes on");
            rwn_arrived(%lane);
         }
      }
      else if (getSimTime() - $rwn_since[%lane] > $rwn_shipFlight)
      {
         if ($rwn_state[%lane] == "out")
         {
            rwn_shipDone(%lane, 1);
            return;
         }
         echo("respawnLib: the ship did not arrive in time; it is put over its landing place");
         setPosition(%ship, getPosition(%to, x), getPosition(%to, y), getPosition(%to, z) + 12);     // 12: the run
         $rwn_state[%lane] = "unload";               // as ab2.cs: no second arrival is waited for
         schedule("rwn_unload(" @ %lane @ ", " @ %run @ ", " @ %serial @ ");", $rwn_shipHover);
      }
   }
   schedule("rwn_watch(" @ %lane @ ", " @ %run @ ", " @ %serial @ ");", 5);
}

// ------------------------------------------------------------------------------------------------------------
// A pod for a player
// ------------------------------------------------------------------------------------------------------------

function rwn_podFor(%v, %serial)
{
   if (!rwn_live(%serial) || !rwn_alive(%v))
      return;
   %x = getPosition(%v, x);
   %y = getPosition(%v, y);
   %z = getPosition(%v, z);                          // his own height: a drop point may stand on a building
   if (!rwn_hasPlace(%v))
      return;                                        // not placed yet
   if ($rwn_playerPods == "inside")
   {
      setPosition(%v, %x, %y, %z + $rwn_podHeight);
      dropPod(%x, %y, %z + $rwn_podHeight, %x, %y, %z + 10, %v);
   }
   else
      dropPod(%x, %y, %z + $rwn_playerPodHeight, %x, %y, %z);
}
