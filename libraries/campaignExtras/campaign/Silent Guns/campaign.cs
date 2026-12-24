// FILENAME: campaign.cs
//
// "Silent Guns": a campaign of three missions, the example for campaignExtrasLib.cs.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23
//
// Folder: campaign\Silent Guns\ in the game's folder. What else must lie in it: README.md, step by step.
// The form of Dynamix's campaign\Human\campaign.cs; pilots and stores are the stock Human campaign's.

// The news and the War Timeline of a campaign played before are taken out of the game's memory first (a proposal: no
// campaign.cs we know has these two lines).
scanXFlush();
encyclopediaFlush();

Campaign campaignInfo
{
   name = "Silent Guns";
   usePlanetInv = true;
   scanX = "campaign\\human\\scanX.ddb";                // the stock campaign's news, by its folder, as the community's
   encyclopedia = "campaign\\human\\encyclopedia.ddb";  // Haunts campaign (Mercurial, ShatteredStar) names its own
   curMission = "cpx1";
   curDate = 28281002;
   playerTeam = *IDSTR_TEAM_YELLOW;
   playerRace = *IDSTR_RACE_HUMAN_REBEL;
   techLevel = 3;
   campaignEndSmk = "";
};

exec("DatPilot_hu.cs");

function campaignInitInventories()
{
   exec("hu_planet_init.cs");
}
