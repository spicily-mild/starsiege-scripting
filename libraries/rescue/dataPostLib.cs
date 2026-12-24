// FILENAME: dataPostLib.cs
//
// Hold the post while the data runs, all players together against computer vehicles. A player scans a building, the data
// begins to run, and somebody must stay near until it is through. When nobody is near, it breaks off.
// Untested: not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file and rescueLib.cs beside the map (the attackers, points and directions are made there) and write
//         exec("rescueLib.cs");
//         exec("dataPostLib.cs");
//      after the exec of the stock libraries.
//   2. After them, change any setting below that you want different, and $rsc_team and $rsc_enemy of rescueLib.cs.
//   3. Add to your onMissionStart() one line for each building, eight at the most, and then the start:
//         rsc_dataPost(building, name);
//         rsc_dataStart(home);
//      building  the path of a building in the .mis. It must be a StaticShape: another kind tells no script of a scan
//      name      how the players read it: "the red headquarters"
//      home      the path of a marker in the players' base
//   4. Your map needs these two functions. The first line of each is what the stock one does, the second is new:
//         function structure::onScan(%this, %object, %string)
//         {
//            say(%object, 0, %string);
//            rsc_dataScan(%this, %object);
//         }
//         function structure::onDestroyed(%this, %destroyer)
//         {
//            rsc_dataDestroyed(%this);
//         }
//      A building with a script class that has such a function of its own does not reach these: add the line there.
//   5. In onMissionEnd() call  rsc_stop();
//   The server must run team play, with one team for the players. A whole map: TDM_Data_Posts.cs.
//   A map has one game: rsc_start() or rsc_dataStart(), not both.
//
// WHAT HAPPENS
//   * One post after the other is named, in a drawn order, and every player is told where it is.
//   * A player scans it from within 200 m. The data needs 90 seconds. Any player near keeps it running: who scanned it
//     may die or leave. Attackers come, one and one more for every two players on the field, and go for the players at
//     the post.
//   * With nobody near for 10 seconds it breaks off, and the post must be scanned again: the data starts from the
//     beginning. A post is open for seven minutes in all.
//   * A post that is destroyed, or not read out in time, is lost. After the last one the map ends.
//   * When all have left the server, the next one who comes begins anew, with every post that still stands.
//
// WHOSE WORK THIS IS
//   Com. Sentinal [M.I.B.]: Martian_Recon.cs has the whole form: the timer "Downloading Data:", the transfer that is
//   aborted when nobody is left in the area, the other player who takes over, the post that must not be destroyed.
//   There a trigger of the map starts it; here a scan and a distance, so that it fits any map. The idea is in Dynamix's
//   EarthSiege and EarthSiege 2 too. The voices are Dynamix's own.
//
// WHAT IS NOT KNOWN
//   * From how far a player can scan a building, and whether every kind can be scanned. If yours cannot, set
//     $rsc_dataByScan = false; then it starts when a player comes near.
//   * How much a building stands. The attackers are not sent against it, but shots that miss may hit it.

$rsc_dataCount = 0;             // posts named by the map, in slots from 1
$rsc_dataState = "";            // "wait", "open", "run"

// ---- settings: change them AFTER the exec. All of them were chosen here ----
$rsc_dataTime = 90;             // seconds the data runs (Martian_Recon.cs: 180)
$rsc_dataNear = 200;            // metres from the building that count as near
$rsc_dataGrace = 10;            // seconds with nobody near until it breaks off
$rsc_dataLimit = 420;           // seconds from the naming of a post until it is lost
$rsc_dataEach = 35;             // seconds from one wave of attackers to the next
$rsc_dataByScan = true;         // false: it starts as soon as a player is near

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function rsc_dataPost(%building, %name)
{
   %b = getObjectId(%building);
   if (%b == "" || !isObject(%b))
   {
      echo("dataPostLib: no such building: ", %building);
      return;
   }
   if ($rsc_dataCount >= 8)
   {
      echo("dataPostLib: eight posts at the most, left out: ", %building);
      return;
   }
   $rsc_dataCount++;
   $rsc_post[$rsc_dataCount] = %b;
   $rsc_postName[$rsc_dataCount] = %name;
   $rsc_postDone[$rsc_dataCount] = 0;
}

function rsc_dataStart(%home)
{
   if ($rsc_dataCount < 1)
   {
      echo("dataPostLib: no posts: there is no game");
      return;
   }
   if (!rsc_begin(%home))
      return;
   $rsc_dataState = "wait";
   $rsc_callAt = getSimTime() + $rsc_first;
   schedule("rsc_dataTick(" @ $rsc_serial @ ");", 1);
}

// From the map's structure::onScan().
function rsc_dataScan(%this, %scanner)
{
   if ($rsc_dataState != "open" || !$rsc_open || %this != $rsc_post[$rsc_dataNow])
      return;
   %player = playerManager::vehicleIdToPlayerNum(%scanner);
   if (%player == 0)
      return;
   if (rsc_car(%player) != %scanner)
      return;
   if (getDistance(%scanner, %this) > $rsc_dataNear)
   {
      say(%player, 2, "<F4>Too far for the data link: come within " @ $rsc_dataNear @ " m and scan again.");
      return;
   }
   rsc_dataRun();
}

// From the map's structure::onDestroyed(). A post that falls before its turn is lost as well.
function rsc_dataDestroyed(%this)
{
   if (!$rsc_open)
      return;
   for (%i = 1; %i <= $rsc_dataCount; %i++)
   {
      if ($rsc_post[%i] == %this && !$rsc_postDone[%i])
         rsc_dataLost(%i, "has been destroyed.");
   }
}

// ------------------------------------------------------------------------------------------------------------
// The posts
// ------------------------------------------------------------------------------------------------------------

// Once a second. Polling, because no event tells that nobody is near any more; it runs only while the map does.
function rsc_dataTick(%serial)
{
   if (rsc_isOld(%serial) || !$rsc_open)
      return;
   schedule("rsc_dataTick(" @ %serial @ ");", 1);
   %now = getSimTime();
   if (playerManager::getPlayerCount() == 0)         // everybody has left
   {
      rsc_dataAnew(%now);
      return;
   }
   if ($rsc_dataState == "wait")
   {
      if (%now >= $rsc_callAt && rsc_fighters() > 0)
         rsc_dataNext();
      return;
   }
   %post = $rsc_post[$rsc_dataNow];
   if (isGroupDestroyed(%post) || !isObject(%post))
   {
      rsc_dataLost($rsc_dataNow, "has been destroyed.");       // no event came (seen in a run after damageObject())
      return;
   }
   %player = rsc_nearestTo(%post, $rsc_dataNear);
   if ($rsc_dataState == "run")
   {
      if (%player)
         $rsc_dataSeen = %now;
      if (%now >= $rsc_dataEnd && %player)
      {
         rsc_dataSaved();
         return;
      }
      if (%now - $rsc_dataSeen > $rsc_dataGrace)
         rsc_dataBreak();
      else if (%now >= $rsc_dataWaveAt && %player)
      {
         $rsc_dataWaveAt = %now + $rsc_dataEach;     // kept when the data breaks off: starting again brings none early
         rsc_wave(rsc_car(%player), rsc_size(1));
      }
   }
   else if (%now >= $rsc_dataShut)
   {
      rsc_dataLost($rsc_dataNow, "is closed. Too late.");
      return;
   }
   else if (%player && !$rsc_dataByScan)
      rsc_dataRun();
   rsc_dataTellAll(%now);
}

// The next one who comes finds a new game: every post that still stands is open again.
function rsc_dataAnew(%now)
{
   if ($rsc_dataState != "wait")
      rsc_dataClocks();
   $rsc_dataState = "wait";
   $rsc_callAt = %now + 5;
   $rsc_saved = 0;
   $rsc_lost = 0;
   for (%i = 1; %i <= $rsc_dataCount; %i++)
   {
      $rsc_postDone[%i] = !rsc_stands($rsc_post[%i]);
      if ($rsc_postDone[%i])
         $rsc_lost++;
   }
   rsc_noRaiders();
   if ($rsc_lost >= $rsc_dataCount)
      rsc_finish("No post is left.");
}

function rsc_dataNext()
{
   %left = 0;
   for (%i = 1; %i <= $rsc_dataCount; %i++)
   {
      if (!$rsc_postDone[%i])
         %left++;
   }
   %skip = randomInt(1, %left);
   for (%i = 1; %i <= $rsc_dataCount; %i++)
   {
      if (!$rsc_postDone[%i])
      {
         %skip--;
         if (%skip == 0)
            $rsc_dataNow = %i;
      }
   }
   $rsc_callNo++;
   %now = getSimTime();
   $rsc_dataState = "open";
   $rsc_dataShut = %now + $rsc_dataLimit;
   $rsc_dataWaveAt = 0;
   $rsc_hintAt = %now + $rsc_hint;
   %do = "Scan it, then stay near.";
   if (!$rsc_dataByScan)
      %do = "Go there and stay near.";
   say(0, 2, "<F4>We need the data of " @ $rsc_postName[$rsc_dataNow] @ ". " @ %do, "mission_obj_new.wav");
}

function rsc_dataRun()
{
   %now = getSimTime();
   $rsc_dataState = "run";
   $rsc_dataEnd = %now + $rsc_dataTime;
   $rsc_dataSeen = %now;
   if ($rsc_dataWaveAt < %now + 8)
      $rsc_dataWaveAt = %now + 8;
   setHudTimer(0, 0, "", 1);
   setHudTimer($rsc_dataTime, -1, "Downloading Data:", 2);
   say(0, 2, "<F4>Data-link engaged. Somebody must stay within " @ $rsc_dataNear @ " m of " @ $rsc_postName[$rsc_dataNow] @ ".", "dlink_engaged.wav");
}

function rsc_dataBreak()
{
   $rsc_dataState = "open";
   %left = floor($rsc_dataShut - getSimTime());
   setHudTimer(0, 0, "", 2);
   if (%left > 0)
      setHudTimer(%left, -1, "Post open:", 1);
   say(0, 2, "<F4>Data transfer aborted: nobody was near. Start it again.", "dlink_abort.wav");
}

function rsc_dataSaved()
{
   $rsc_saved++;
   rsc_reward($rsc_post[$rsc_dataNow], 5);
   say(0, 2, "<F4>Data transfer complete.", "dlink_complete.wav");
   rsc_dataDone($rsc_dataNow);
}

function rsc_dataLost(%i, %how)
{
   $rsc_lost++;
   say(0, 2, "<F4>Lost: " @ $rsc_postName[%i] @ " " @ %how);
   rsc_dataDone(%i);
}

function rsc_dataClocks()
{
   setHudTimer(0, 0, "", 1);
   setHudTimer(0, 0, "", 2);
}

function rsc_dataDone(%i)
{
   $rsc_postDone[%i] = 1;
   if ($rsc_dataState != "wait" && %i == $rsc_dataNow)
   {
      rsc_dataClocks();
      $rsc_dataState = "wait";
      $rsc_callAt = getSimTime() + $rsc_pause;
   }
   if ($rsc_saved + $rsc_lost >= $rsc_dataCount)
      rsc_finish("Data saved from " @ $rsc_saved @ " of " @ $rsc_dataCount @ " posts.");
}

// The clocks to a player who is new or in a new vehicle; the direction to him, and every $rsc_hint seconds to all who
// are not at the post.
function rsc_dataTellAll(%now)
{
   %all = (%now >= $rsc_hintAt);
   if (%all)
      $rsc_hintAt = %now + $rsc_hint;
   %post = $rsc_post[$rsc_dataNow];
   %count = playerManager::getPlayerCount();
   for (%p = 0; %p < %count; %p++)
   {
      %player = playerManager::getPlayerNum(%p);
      %car = rsc_car(%player);
      if (%car)
      {
         %new = rsc_isNew(%player, %car);
         if (%new && $rsc_dataState == "run")
            setHudTimer(floor($rsc_dataEnd - %now), -1, "Downloading Data:", 2, %player);
         if (%new && $rsc_dataState == "open")
            setHudTimer(floor($rsc_dataShut - %now), -1, "Post open:", 1, %player);
         if ((%new || %all) && getDistance(%car, %post) > $rsc_dataNear)
            say(%player, 2, "<F4>" @ $rsc_postName[$rsc_dataNow] @ ": " @ rsc_where(%car, %post) @ ".");
      }
   }
}
