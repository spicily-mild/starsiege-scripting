// cs_lint_demo.cs: a small deathmatch map script with mistakes in it, to try cs_lint.py on.
// The game loads every line of it without a word and then does not do what the script says.
// Run:   python cs_lint.py cs_lint_demo.cs
// AUTHOR: Claude (Anthropic AI model), 2026-11-29. Free to use and share; not to be sold. Wrong on purpose: not a map to play.

exec("multiplayerStdLib.cs");
exec("DMstdLib.cs");

function onMissionStart()
{
   $demo_guard = newObject("DemoGuard", Herc, 20);
   setTeam($demo_guard, IDSTR_TEAM_PURPLE);
   order($demo_guard, HoldPosition, 1);
   schedule("say(0, 1, \"Go!\")", 5);
}

function vehicle::onDestoryed(%destroyed, %destroyer)
{
   %killer = playerManager::vehicleIdToPlayerNum(%destroyer);
   if (%killer = 0)
      return;
   %kiler.kills++;
   if (killer != 2048)
      schedule("messageBox(%killer, \"Nice shot\");", 2);
   sayy(%killer, 1, "Kills: " @ %killer.kills);
}

function demo_lastOne()
{
   echo("a bracket is missing here";
}

function demo_neverLoaded()
{
   echo("the game drops everything below the first syntax error");
}
