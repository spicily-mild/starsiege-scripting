// FILENAME: RACE_WC_Atlanta_Records.cs
//
// An example map for recordsLib.cs: a NASHERC race with split times and a lap record that lasts.
// GAME TYPE: NASHERC Racing, series Winston Cup. At least 2 players.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// TRACK CREATOR: Gen. Deathrow [M.I.B.] (the track, and the lines down to the hooks: his RACE_WC_Atlanta.cs)
// NASHERC Racing script created by Com. Sentinal [M.I.B.] (NASHERCstdLib.cs, version 2.0)
//
// TO INSTALL (the server only)
//   1. You need the NASHERC Racing Fan Pack or an M.I.B. Map Pack from 6 on: NASHERCstdLib.cs and the track's .mis.
//   2. Copy multiplayer\RACE_WC_Atlanta.mis, unchanged, to multiplayer\RACE_WC_Atlanta_Records.mis.
//   3. Put this file, recordsLib.cs and rcd_records.cs in multiplayer\.
//
// ANY OTHER TRACK: copy the part below "THE RECORDS" to the end of its .cs and give the record a key of its own.

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");
exec("NASHERCstdLib.cs");

$missionName = "Atlanta Motor Speedway";
$Series = "Winston Cup";
$SeriesAbbreviation = "WC";
$missionCreator = "Gen. Deathrow [M.I.B.]";
$downloadMessage = "The track is by " @ $missionCreator @ ".";

// where a racer who was destroyed goes on: the last checkpoint he passed
$checkpoint1x = 968.682;
$checkpoint1y = 142.599;
$checkpoint1z = 96.2706;
$checkpoint1rot = 0;

$checkpoint2x = 1153.12;
$checkpoint2y = 1989.74;
$checkpoint2z = 102.711;
$checkpoint2rot = 180;

function NashercOnMissionStart()
{
   temperateSounds();
}

function NashercOnMissionLoad()
{
   cdAudioCycle("CloudBurst", "NewTech", "Mechsoul");
}

// ---- THE RECORDS -------------------------------------------------------------------------------------------
// NASHERCstdLib.cs calls these five functions and leaves them empty for the map.

exec("recordsLib.cs");

$raceKey = "atlanta_wc_lap";                         // another one for each track and series
rcd_board($raceKey, "lap", "time", 60, 2);           // 60: no lap of less than a minute (it is over 4 km long);
                                                     // 2: checkpoints 1 and 2

function NashercPlayerOnAdd(%player)
{
   say(%player, 0, rcd_show($raceKey));
}

function NashercOnStartRace()
{
   say(0, 0, rcd_show($raceKey));
}

function NashercCheckpoint1OnArrived(%trigger, %vehicleId)
{
   rcd_split($raceKey, playerManager::vehicleIdToPlayerNum(%vehicleId), 1);
}

function NashercCheckpoint2OnArrived(%trigger, %vehicleId)
{
   rcd_split($raceKey, playerManager::vehicleIdToPlayerNum(%vehicleId), 2);
}

function NashercFinishLineOnArrived(%trigger, %vehicleId)
{
   %player = playerManager::vehicleIdToPlayerNum(%vehicleId);
   if (!%player)
      return;
   // The end of a lap is the start of the next one. Before the first checkpoint of lap 1 the library starts its own
   // clock again at every crossing, so this one does too. And should the trigger have missed his first crossing, his
   // watch starts with the next lap.
   if (rcd_finish($raceKey, %player) || (!%player.check1 && (%player.points == 0 || !rcd_running($raceKey, %player))))
      rcd_start($raceKey, %player);
}
