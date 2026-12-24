// FILENAME: baronLib.cs
//
// Get the Baron, a deathmatch game: the first kill makes a Baron, and he glows. Only kills with a Baron in them are
// worth points. Whoever destroys a Baron takes his place.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; a message too many: 2026-12-24
//
// THE RULES
//   * Nobody is a Baron at the start. While a title is free, the next one to destroy somebody takes it.
//   * Destroy a Baron: 1 point, and his title and colour are yours. Destroy anybody while you are a Baron: 2 points.
//     Every other kill gives no points, and a death costs none.
//   * One Baron for every four players: 1 with up to 7, 2 from 8, 3 from 12, 4 from 16.
//   * A Baron who destroys nobody for four minutes loses the title. So he cannot stop the game by hiding, by standing
//     shut down or by going to the wait room.
//   * A Baron who dies by himself frees the title. One who leaves counts as destroyed by the last one who hit him.
//
// HOW TO USE IT (in a deathmatch map's .cs, on the server; players need to download nothing)
//   1. Put this file beside the map and write  exec("baronLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. Copy the stock library's whole vehicle::onDestroyed() (DMstdLib.cs) into your map and write
//      brn_onDestroyed(%destroyed, %destroyer);  as its last line. Without this line there is no game.
//   4. Write  function initScoreBoard() { brn_board(); }  : the columns Baron and Score.
//   5. Call  brn_rules();  as the last line of your onMissionLoad(): the rules on the game info page.
//   6. If you like: copy the stock player::onAdd() (DMstdLib.cs) and write  brn_welcome(%this);  as its last line. It
//      tells a player who joins the rules in one line.
//   7. Computer vehicles take no part unless you write  brn_bot(vehicle);  once for each of them. Then they count as
//      players: they can become a Baron, and they are worth points. Guards and turrets are better left out, or a Baron
//      earns points on things that do not hunt him.
//   Whole maps that use it: DM_Baron.cs, and with computer vehicles DM_Baron_Bots.cs.
//
// GOOD TO KNOW
//   * Deathmatch only. In team play the glow would look like a team's colour, and team mates would be worth points: there
//     this library does nothing and says so on the console.
//   * $server::FragLimit counts every kill, the worthless ones too. Set it to 0 and let $server::TimeLimit end the map.
//   * Points last until the next map, or until the player leaves.
//   * In your own functions, brn_baron(1) to brn_baron(4) give the vehicle that holds a title, or 0.
//
// WHERE IT COMES FROM
//   The game: "Get the Baron" in Red Baron 3-D (Dynamix, 1998), one to eight Barons. There the title itself earned
//   nothing; for that rule set $brn_forBaron = 0; $brn_asBaron = 1;.
//   Its relatives here: Dynamix's Tag (tagStdLib.cs) and Swarm (SWARM_Mai_Lay_Dan.cs), the community's SwarmStdLib.cs,
//   and IT_is_King.cs by Some1 & pD with Com. Sentinal's code. All have one IT; here there are up to four Barons, a title
//   can run out, and a death costs nothing. 2 points for a kill and 1 for the title: Swarm's numbers for two players.
//   The glow: Swarm and Starsiege_Football.cs. A dead winner gets no title: Dynamix's later SWARMstdlib.cs.
//   Several titles with a colour each, and the title that runs out, are proposals: they are in no script we know.
//
// WHAT IS NOT KNOWN
//   * How far away the glow is seen, and whether the four colours are told apart in play.
//   * Whether four minutes and one Baron for four players are good numbers. They were chosen here.

// ---- settings: change them AFTER the exec ----
$brn_forBaron = 1;              // points for destroying a Baron
$brn_asBaron = 2;               // points for each kill of a Baron
$brn_players = 4;               // chosen here: one Baron for this many players; there is always at least one
$brn_most = 4;                  // never more Barons than this. 4 is the highest: there are four colours
$brn_hold = 240;                // chosen here: seconds without a kill after which a title is lost; 0: never,
                                // and then a Baron who hides can stop the game

// ---- the library's own ----
$brn_word[1] = "purple";  $brn_glow[1] = *IDSTR_TEAM_PURPLE;
$brn_word[2] = "yellow";  $brn_glow[2] = *IDSTR_TEAM_YELLOW;
$brn_word[3] = "blue";    $brn_glow[3] = *IDSTR_TEAM_BLUE;
$brn_word[4] = "red";     $brn_glow[4] = *IDSTR_TEAM_RED;

$brn_bots = 0;                  // living computer vehicles that take part

// a new map: no Baron, no points. In a hosted game what was scheduled goes on into the next map. $brn_turn is never set
// back and $brn_map keeps the map's name, so it finds nothing there, whether that map has this library or not
$brn_map = $server::MissionFileName;    // stock loadMission() sets it at every load, before this file runs
for ($brn_i = 1; $brn_i <= 4; $brn_i++)
{
   $brn_veh[$brn_i] = 0;        // the vehicle that holds the title
   $brn_num[$brn_i] = 0;        // its player; 0: a computer vehicle
   $brn_time[$brn_i] = 0;       // the number of its running time
}
for ($brn_i = 0; $brn_i < playerManager::getPlayerCount(); $brn_i++)
{
   $brn_p = playerManager::getPlayerNum($brn_i);
   $brn_p.brn_points = 0;       // it would stay on the player from map to map
}

// ---- what a map calls ----

// the last line of the map's vehicle::onDestroyed()
function brn_onDestroyed(%destroyed, %destroyer)
{
   if ($server::TeamPlay == true)
      return;
   if (!brn_takesPart(%destroyed))
      return;
   if (%destroyed.brn_bot == 1)
      $brn_bots--;

   %title = brn_find(%destroyed);       // 1 to 4 when a Baron fell, else 0
   %fell = %title;
   if (%title != 0)
      brn_clear(%title);

   // nobody's kill (stock: the vehicle is its own destroyer), or that of a turret or a guard
   if (%destroyed == %destroyer || !brn_takesPart(%destroyer))
   {
      if (%title != 0)
         brn_sayFree();
      return;
   }

   // a Baron's kill
   %his = brn_find(%destroyer);
   if (%his != 0)
   {
      brn_score(%destroyer, $brn_asBaron);
      brn_clock(%his);
      if (%title != 0)
         brn_sayFree();
      return;
   }

   // anybody else's: it counts if a Baron fell or a title was free
   if (%title != 0)
      brn_score(%destroyer, $brn_forBaron);
   else
      %title = brn_free();
   if (%title == 0)
      return;

   // his last shot may have hit after his own death
   if (!isGroupDestroyed(%destroyer))
      brn_give(%title, %destroyer);
   else if (%fell != 0)                 // a title that was free before is no news
      brn_sayFree();
}

// a computer vehicle that takes part: call it when it has been made. If you delete a living one, write $brn_bots--;
function brn_bot(%vehicle)
{
   if (%vehicle.brn_bot == 1)
      return;
   %vehicle.brn_bot = 1;
   $brn_bots++;
}

// the vehicle that holds title 1 to 4, or 0
function brn_baron(%i)
{
   if ($brn_veh[%i] != 0 && isObject($brn_veh[%i]))
      return $brn_veh[%i];
   return 0;
}

// the last line of the map's player::onAdd()
function brn_welcome(%player)
{
   if ($server::TeamPlay != true)
      say(%player, 0, "<F2>GET THE BARON:<F0> the first kill makes a Baron. Destroy a Baron: " @ brn_text($brn_forBaron) @ " and his title. Every kill as a Baron: " @ brn_text($brn_asBaron) @ ". Other kills: nothing.");
}

// the last line of the map's onMissionLoad()
function brn_rules()
{
   if ($server::TeamPlay == true)
   {
      echo("baronLib: this server is set to team play. Get the Baron needs $server::TeamPlay = false; in the server file.");
      return;
   }
   %text = "<F2>GAME TYPE:<F0>  Get the Baron (deathmatch)\n\n<F2>MISSION:<F0>  " @ $missionName @ "\n\n";
   %text = %text @ "The first kill makes a Baron. He glows, and he has a title until somebody destroys him.\n\n";
   %text = %text @ "Destroy a Baron: " @ brn_text($brn_forBaron) @ ", and you take his place.\n";
   %text = %text @ "Destroy anybody as a Baron: " @ brn_text($brn_asBaron) @ ".\n";
   %text = %text @ "Any other kill: no points, but it wins a title that is free.\n\n";
   if ($brn_most > 1)
      %text = %text @ "One Baron for every " @ $brn_players @ " players, each in a colour of its own.\n";
   if ($brn_hold > 0)
      %text = %text @ "A Baron who destroys nobody for " @ $brn_hold @ " seconds loses the title.\n";
   setGameInfo(%text);
}

// the map's initScoreBoard(): DMstdLib.cs's board for deathmatch, with one column more
function brn_board()
{
   deleteVariables("$ScoreBoard::PlayerColumn*");
   deleteVariables("$ScoreBoard::TeamColumn*");

   $ScoreBoard::PlayerColumnHeader1 = *IDMULT_SCORE_SQUAD;
   $ScoreBoard::PlayerColumnHeader2 = "Baron";
   $ScoreBoard::PlayerColumnHeader3 = *IDMULT_SCORE_SCORE;
   $ScoreBoard::PlayerColumnHeader4 = *IDMULT_SCORE_KILLS;
   $ScoreBoard::PlayerColumnHeader5 = *IDMULT_SCORE_DEATHS;

   $ScoreBoard::PlayerColumnFunction1 = "getSquad";
   $ScoreBoard::PlayerColumnFunction2 = "brn_getTitle";
   $ScoreBoard::PlayerColumnFunction3 = "brn_getPoints";
   $ScoreBoard::PlayerColumnFunction4 = "getKills";
   $ScoreBoard::PlayerColumnFunction5 = "getDeaths";

   serverInitScoreBoard();
}

// ---- the two columns ----

function brn_getPoints(%player)
{
   if (%player.brn_points != "")
      return %player.brn_points;
   return "0";
}

function brn_getTitle(%player)
{
   for (%i = 1; %i <= 4; %i++)
   {
      if ($brn_num[%i] == %player)
         return $brn_word[%i];
   }
   return "-";
}

// ---- inside ----

// a player's vehicle, or a computer vehicle that brn_bot() was told of
function brn_takesPart(%vehicle)
{
   if (playerManager::vehicleIdToPlayerNum(%vehicle) != 0)
      return 1;
   if (isObject(%vehicle) && %vehicle.brn_bot == 1)
      return 1;
   return 0;
}

// which title a vehicle holds, or 0
function brn_find(%vehicle)
{
   for (%i = 1; %i <= 4; %i++)
   {
      if ($brn_veh[%i] == %vehicle)
         return %i;
   }
   return 0;
}

// a title that may be given now, or 0
function brn_free()
{
   %most = floor((playerManager::getPlayerCount() + $brn_bots) / $brn_players);
   if (%most > $brn_most)
      %most = $brn_most;
   if (%most > 4)
      %most = 4;
   if (%most < 1)
      %most = 1;

   %held = 0;
   %free = 0;
   for (%i = 4; %i >= 1; %i--)
   {
      if (brn_baron(%i) != 0)
         %held++;
      else
         %free = %i;
   }
   if (%held < %most)
      return %free;
   return 0;
}

function brn_give(%i, %vehicle)
{
   $brn_veh[%i] = %vehicle;
   $brn_num[%i] = playerManager::vehicleIdToPlayerNum(%vehicle);
   setVehicleSpecialIdentity(%vehicle, true, $brn_glow[%i]);
   say(0, 0, "<F2>" @ getHUDName(%vehicle) @ " is a Baron now (" @ $brn_word[%i] @ ").");
   if ($brn_num[%i] != 0)
      say($brn_num[%i], 1, "You are a Baron. Each kill: " @ brn_text($brn_asBaron) @ ".", "sfx_siren.wav");
   brn_clock(%i);
}

function brn_clear(%i)
{
   if (brn_baron(%i) != 0)
      setVehicleSpecialIdentity($brn_veh[%i], false);
   $brn_veh[%i] = 0;
   $brn_num[%i] = 0;
   $brn_time[%i] = 0;
}

// the Baron's time starts anew. Nothing can be taken off the schedule, so an old one is known by its number
function brn_clock(%i)
{
   $brn_turn++;
   $brn_time[%i] = $brn_turn;
   if ($brn_hold > 0)
      schedule("brn_timeUp(" @ %i @ ", " @ $brn_turn @ ");", $brn_hold);
}

function brn_timeUp(%i, %turn)
{
   if ($brn_time[%i] != %turn || $server::MissionFileName != $brn_map)
      return;
   if (brn_baron(%i) != 0)
      say(0, 0, "<F2>" @ getHUDName($brn_veh[%i]) @ " is a Baron no more: " @ $brn_hold @ " seconds without a kill. The next kill can win the title.");
   brn_clear(%i);
}

function brn_score(%vehicle, %points)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicle);
   if (%player != 0)
      %player.brn_points += %points;
}

// only when the next kill does win it: after players have left there can be a Baron too many
function brn_sayFree()
{
   if (brn_free() != 0)
      say(0, 0, "<F2>A Baron has fallen. The next kill wins the title.");
}

function brn_text(%points)
{
   if (%points == 1)
      return "1 point";
   return %points @ " points";
}
