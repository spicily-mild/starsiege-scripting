// FILENAME:	claude_spawn_setup.cs
// AUTHOR:	Claude (Anthropic AI model), 2026-11-21. Free to use and share; not to be sold. A CLIENT script: it runs in
//		the player's own game, not on a server. With claude_spawn_setup_hook.cs beside it.
//
// WHAT IT DOES: at each spawn, once, it posts the actions that turn on the thermal diffuser and the ECM, narrow the
// shield focus, turn on shield tracking, target the closest enemy and link the firing chains. It runs once when the
// vehicle is created and at no other time (no timer, no loop): the hook it arms removes itself after the first call.
//
// HOW IT WORKS (the instrumented client runs of 2026-11-21, 1.003r):
//   ARM   loadPlayerPref() (stock stdlib.cs) runs each time the player enters the vehicle bay, at the join and after
//         every death, before every spawn. This file's loadPlayerPref() keeps the stock body, then executes
//         claude_spawn_setup_hook.cs, which defines onCinematicStart().
//   POST  the engine calls onCinematicStart() on the client at the spawn, with the new vehicle already the first member
//         of "squad". The hook calls ssPostOnce(): it deletes the hook (deleteFunctions) and sets that vehicle up once;
//         the second call when the map view closes finds nothing.
//   CAMPAIGN  a campaign mission's loadMission executes missionStdLib.cs and the mission script before its spawn, so
//         their onCinematicStart replaces ours, and the campaign calls no loadPlayerPref before the spawn: this never
//         arms there; the cinematics are untouched.
// THE ACTIONS (stock names, action.strings.cs; the forms of SQCGen's LockAndLoad, [OF]Pincushion 1999-2002):
//   thermal diffuser on, ECM on (toggles); shield focus narrowed $ssFocusSteps times (5) (IDACTION_SHIELD_FOCUS_ADJ, 0.1 s
//   apart as SQCGen does, so each one takes); shield tracking on; target the closest enemy; weapon linking on for groups
//   0-2 as a player's key map does it (IDACTION_WEAPON_GROUP_SELECT, then IDACTION_WEAPON_MODE_SELECT), back to group 0. Nothing is posted to an object that is not a vehicle.
// [Untested: the start state of each toggle on a new vehicle (they are assumed off).]
// Load it from autoexec.cs, or in the client's console once per game session:  exec("claude_spawn_setup.cs");
//------------------------------------------------------------------------------

$ssFocusSteps = 5;       // shield focus steps (SQCGen: 4; the trial of 2026-11-21 needed one more)

// the stock body (stdlib.cs), then the arm
function loadPlayerPref()
{
   if( isFile("playerPrefs.cs"))
   {
      exec( "playerPrefs.cs" );
   }
   exec("claude_spawn_setup_hook.cs");
}

// the spawn: remove the hook, then set the new vehicle up once
function ssPostOnce()
{
   deleteFunctions("onCinematicStart");
   %v = getNextObject("squad", 0);
   if (getVehicleName(%v) == "False" || getVehicleName(%v) == "")
   {
      echo("CLAUDE spawn setup: no vehicle at this spawn: nothing posted");
      return;
   }
   postAction(%v, IDACTION_THERMAL_DIFFUSER_TOGGLE, 1);
   postAction(%v, IDACTION_ECM_TOGGLE, 1);
   for (%i = 0; %i < $ssFocusSteps; %i++)
      schedule("postAction(" @ %v @ ", IDACTION_SHIELD_FOCUS_ADJ, 1);", %i * 0.1);
   postAction(%v, IDACTION_SHIELD_TRACK, 1);
   postAction(%v, IDACTION_TARGET_CLOSEST_ENEMY, 1);
   // weapon linking on for groups 0, 1, 2, as a player's key map does it (Keymaps\keyboard_mouse.cs: "tab" is
   // IDACTION_WEAPON_MODE_SELECT, "1"-"3" are IDACTION_WEAPON_GROUP_SELECT 0-2): select a group, link it; then group 0
   // again. postAction needs a value where a key binding may leave it out (the trial of 2026-11-21: without one it
   // answered "postAction: objectName actionName value"), so 1 is given. SQCGen stepped with WEAPON_GROUP_ADJ and found
   // its sequence "doesn't work".
   for (%g = 0; %g < 3; %g++)
   {
      schedule("postAction(" @ %v @ ", IDACTION_WEAPON_GROUP_SELECT, " @ %g @ ");", 0.6 + %g * 0.2);
      schedule("postAction(" @ %v @ ", IDACTION_WEAPON_MODE_SELECT, 1);", 0.7 + %g * 0.2);
   }
   schedule("postAction(" @ %v @ ", IDACTION_WEAPON_GROUP_SELECT, 0);", 1.3);
   echo("CLAUDE spawn setup: thermal diffuser, ECM, shield focus x" @ $ssFocusSteps @ ", shield tracking, closest enemy, weapon linking posted once to vehicle " @ %v);
}

echo("CLAUDE spawn setup loaded: armed in the vehicle bay, sets the vehicle up once at the next spawn");
