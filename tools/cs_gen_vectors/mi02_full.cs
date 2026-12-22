// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
// Needs MI_SandD_StdLib.cs,
// not included with this file. The copy this script was made for has the sha256
// 1ccefbc382802bfce03818fe17884af54614e20e4b36df4f78a36b65aca33ddb
// (MI_SandD_StdLib.cs names no version, author or date in its own text.)
// The mod, Mercenaries, Inc., is by Orogogus
// (its lobby scripts, e.g. MercsIncPlutoA.cs: "AUTHORS:    Orogogus"); the copy is the one of
// mercs_0_2_2.zip (MercsInc_WhatsNew.txt: "7/11/01 v0.2.2"). That copy reads $MIminDistance and
// $MImaxDistance; the copies before it set them and never read them (MercsInc_WhatsNew.txt,
// 7/12/01: "weren't really working before").
//
// Mercenaries, Inc. Seek and Destroy map script. Save it as MI_Pluto_2a_SandD.cs beside MI_Pluto_2a_SandD.mis.
// The mod runs it only from a lobby: list "MI_Pluto_2a_SandD" in the mission template the lobby's script
// execs, as MercsIncMissionTemplatePlutoA.cs lists MI_Pluto_1a_SandD (%MImisTemplate[n], its
// Location, %MImisTemplateType[n] = "Seek and Destroy", parameters and pay), and the lobby
// MercsIncPlutoA in MercsIncLobbyList.cs, the file that "lists all available lobbies" (MercsInc_WhatsNew.txt).

$missionName = "Pluto, Omega Sector";  // DM_Fear_In_Isolation, Nighttime
$MissionCycling::Stage0 = "MercsIncPlutoA";

// Mercs::moveMarker places each enemy battle group's marker between these distances from player 0's
// vehicle; each vehicle of the group then goes 50 to 150 from the marker (MI_SandD_StdLib.cs)
$MIminDistance = 2000;
$MImaxDistance = 2500;

function onMissionStart()
{
  plutoSounds();
}

exec("MI_SandD_StdLib.cs");
