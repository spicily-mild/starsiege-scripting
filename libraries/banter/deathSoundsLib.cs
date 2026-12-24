// FILENAME: deathSoundsLib.cs
//
// A sound with the death message, chosen by how it happened: a human pilot won, a Cybrid won, one shot the own side, or
// nobody did it. The game's death message stays as it is. The sounds are ones every player's game has already.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; capture the flag: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing). README.md has it step by step.
//   1. Put this file beside the map and write  exec("deathSoundsLib.cs");  after the exec of the stock libraries.
//   2. After the exec, change any setting below that you want different.
//   3. In your copy of the stock library's vehicle::onDestroyed(%destroyed, %destroyer), right below the lines that say
//      the death message and above "// enforce the rules":
//         bnr_deathSound(%destroyed, %destroyer);
//      As the last line it works too, but then the sound for a shot at the own side is lost: antiTeamKill() destroys the
//      one who did it, and that death comes first.
//      In a copy of CTFstdLib.cs's function the rules stand above the message: there put the line right above
//      "// enforce the rules".
//   Nothing to start and nothing to stop: it has no clock.   A whole map that uses it: DM_DeathSounds.cs.
//
// GOOD TO KNOW
//   * getFancyDeathMessage() ends a 1.004 server when the texts of deathMessages.cs are not loaded (read in the game's
//     code). The game loads them when it starts. Should they be missing, this file loads them, or puts three plain ones there.
//   * A sound of your own choice:  bnr_deathWav("human", "M11_murdered.WAV");   after the exec. The words are "human",
//     "cybrid", "ownSide", "alone" and "cybridAlone".
//   * A gun turret that destroys somebody counts as human.
//
// WHOSE WORK THIS IS
//   Rock: a voice line when somebody is destroyed (RocksTurkeys.cs). Com. Sentinal [M.I.B.]: Cybrid voices when a Cybrid
//   wins (TDM_AI_Warfare.cs). Gen. Raven [M.I.B.]: the cry of the one who is destroyed (Artificial_Intelligence_02.cs).
//   Dynamix: the sounds and what they say (the list at the end of quickchat.cs). Proposals, in no script we have: the
//   choice by who won, who hears it, and the pause between two sounds.
//
// WHAT IS NOT KNOWN
//   * Whether the voice is heard well over the explosion at the same moment.

// ---- settings: change them AFTER the exec ----
$bnr_dsWho = "near";                   // "near": players near the wreck, and the two concerned wherever they are
                                       // "both": only the two concerned      "all": everybody
$bnr_dsNear = 1000;                    // metres, for "near"
$bnr_dsPause = 4;                      // seconds: a death that follows sooner has its message but no sound

$bnr_dsAt = "";                        // when the last sound was played; banterLib.cs reads it

function bnr_deathWav(%how, %wav)
{
   $bnr_dsCount[%how]++;
   %n = $bnr_dsCount[%how];
   $bnr_dsWav[%how, %n] = %wav;
}

// the list begins anew at every load
$bnr_dsCount["human"] = 0;
$bnr_dsCount["cybrid"] = 0;
$bnr_dsCount["ownSide"] = 0;
$bnr_dsCount["alone"] = 0;
$bnr_dsCount["cybridAlone"] = 0;

bnr_deathWav("human", "M9_Delta6_targetd.WAV");              // Target destroyed.
bnr_deathWav("human", "M5_DM_gotyou.wav");                   // Got you!
bnr_deathWav("human", "F7_G_dustedthatbaby.WAV");            // Dusted that baby.
bnr_deathWav("human", "M3_DM_wohoo.WAV");                    // Wohoo! Splashed that one.
bnr_deathWav("human", "F5_Verity_othats.WAV");               // Oh that's gotta hurt!
bnr_deathWav("cybrid", "C7_targetexec.WAV");                 // Target executed.
bnr_deathWav("cybrid", "C3_targeteliminated.WAV");           // Target eliminated.
bnr_deathWav("cybrid", "C3_hurtmaimkill.WAV");               // Hurt//maim//kill.
bnr_deathWav("cybrid", "C1_meatdeath.WAV");                  // Meat deserves death.
bnr_deathWav("ownSide", "M0_TDM_shootthem.wav");             // Shoot them, not me!
bnr_deathWav("ownSide", "M3_TDM_dontshoot.wav");             // Don't shoot! I'm on your side.
bnr_deathWav("ownSide", "M0_TDM_watchforf.wav");             // Watch for friendlies.
bnr_deathWav("alone", "GEN_DTH03.WAV");                      // a cry
bnr_deathWav("alone", "GEN_DTH05.WAV");                      // a cry
bnr_deathWav("alone", "M5_crashandburn.wav");                // Crash and burn.
bnr_deathWav("alone", "M10_Jaguar_calladam.WAV");            // Call a damn tow truck!
bnr_deathWav("cybridAlone", "C6_hwawach.WAV");               // \11001001001011101\ (a Cybrid's noise)
bnr_deathWav("cybridAlone", "C5_pbbbbbt.WAV");               // \pbbbbbt\

// The texts of the death messages: are they there? The game loads them at its start; a script may have deleted them.
function bnr_deathTexts()
{
   if ($deathMessage::genericCount > 0 && $deathMessage::activeCount > 0 && $deathMessage::passiveCount > 0)
      return true;
   exec("deathMessages.cs");
   if ($deathMessage::genericCount > 0 && $deathMessage::activeCount > 0 && $deathMessage::passiveCount > 0)
      return true;
   echo("deathSoundsLib: deathMessages.cs cannot be read. Three plain texts stand in for it.");
   $deathMessage::genericCount = 1;
   $deathMessage::generic0 = "%s died.";
   $deathMessage::activeCount = 1;
   $deathMessage::active0 = "%s destroyed %s.";
   $deathMessage::passiveCount = 1;
   $deathMessage::passive0 = "%s was destroyed by %s.";
   return false;
}
bnr_deathTexts();

// In vehicle::onDestroyed(), below the death message.
function bnr_deathSound(%destroyed, %destroyer)
{
   %now = getSimTime();
   if ($bnr_dsAt != "" && %now >= $bnr_dsAt && %now - $bnr_dsAt < $bnr_dsPause)
      return;                                        // the clock goes back to 0 at a mission load

   %how = "alone";
   if (getVehicleTechBase(%destroyed) == "C")        // the letter that stock datVehicle.cs gives every Cybrid Herc and tank
      %how = "cybridAlone";
   %winner = 0;
   if (%destroyer > 0 && %destroyer != %destroyed)   // -1 after a damageArea(), the vehicle itself after a fall
   {
      if (isObject(%destroyer))
      {
         %winner = %destroyer;
         if ($server::TeamPlay == true && getTeam(%destroyed) == getTeam(%destroyer))
            %how = "ownSide";
         else if (getVehicleTechBase(%destroyer) == "C")
            %how = "cybrid";
         else
            %how = "human";
      }
   }
   %n = $bnr_dsCount[%how];
   if (%n < 1)
      return;
   %k = randomInt(1, %n);
   %wav = $bnr_dsWav[%how, %k];

   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
   {
      %player = playerManager::getPlayerNum(%i);
      if (bnr_dsHears(%player, %destroyed, %winner))
      {
         playSound(%player, %wav, IDPRF_2D);
         $bnr_dsAt = %now;
      }
   }
}

function bnr_dsHears(%player, %destroyed, %winner)
{
   if ($bnr_dsWho == "all")
      return true;
   %p = playerManager::playerNumToVehicleId(%player);
   if (!%p)                                          // in the wait room
      return false;
   if (%p == %destroyed || %p == %winner)
      return true;
   if ($bnr_dsWho == "both" || !isObject(%p))
      return false;
   return getDistance(%p, %destroyed) <= $bnr_dsNear;
}
