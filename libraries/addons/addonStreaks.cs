// FILENAME: addonStreaks.cs
//
// An add-on for addonsLib.cs: it tells everybody when a player has destroyed 3, 5 or 10 others without being destroyed,
// and who ended such a row. At the end of the mission it names the longest one.
// New and not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// GOOD TO KNOW
//   * It gives no points and changes no score.
//   * Computer vehicles do not count, so with two people it is about the two of you. $ado_streakAI = true; counts them.
//   * A team mate or yourself does not count.
//   * On a map that does not tell who destroyed whom (see addonsServer.cs) it stays silent.
//
// The idea is old in shooters. WhackAApoc.cs keeps a player's best row of hits in Starsiege.

// ---- settings ----
$ado_streakAI = false;                  // true: computer vehicles count too
$ado_streakFrom = 3;                    // chosen here: the shortest row worth a line, 2 or more

$ado_streakBest = 0;
$ado_streakName = "";

ado_add("loaded", "ado_streakLoaded");
ado_add("spawned", "ado_streakSpawned");
ado_add("destroyed", "ado_streakDestroyed");
ado_add("over", "ado_streakOver");

function ado_streakLoaded()
{
   if ($ado_streakFrom < 2)
      $ado_streakFrom = 2;

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      %player.ado_row = 0;
   }
}

// a new vehicle is a new row, also where nobody told of the loss of the last one
function ado_streakSpawned(%vehicle, %player)
{
   %player.ado_row = 0;
}

function ado_streakDestroyed(%vehicle, %by)
{
   %victim = playerManager::vehicleIdToPlayerNum(%vehicle);
   %winner = 0;
   if (%by && %by != %vehicle)
      %winner = playerManager::vehicleIdToPlayerNum(%by);

   if (%victim)
   {
      if (%victim.ado_row >= $ado_streakFrom && %winner)
         say(0, 1, "<F2>" @ getName(%winner) @ " ends the row of " @ getName(%victim) @ ": " @ %victim.ado_row @ ".");
      %victim.ado_row = 0;
   }

   if (!%winner || %winner == %victim)
      return;
   if (!%victim && !$ado_streakAI)
      return;
   if ($server::TeamPlay == true && getTeam(%vehicle) == getTeam(%by))
      return;

   %winner.ado_row++;
   if (%winner.ado_row > $ado_streakBest)
   {
      $ado_streakBest = %winner.ado_row;
      $ado_streakName = getName(%winner);
   }
   if (%winner.ado_row < $ado_streakFrom)
      return;
   if (%winner.ado_row == $ado_streakFrom || %winner.ado_row == 5 || %winner.ado_row == 10)
      say(0, 1, "<F2>" @ getName(%winner) @ ": " @ %winner.ado_row @ " in a row.");
}

function ado_streakOver()
{
   if ($ado_streakBest >= $ado_streakFrom)
      say(0, 1, "<F2>The longest row of this mission: " @ $ado_streakName @ ", " @ $ado_streakBest @ ".");
}
