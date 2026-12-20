// Author: cs_gen vectors
// Made with cs_gen.py 1.2 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// Campaign definition. Save it as campaign.cs in the campaign's own folder, campaign\<Folder>\ in
// the game's folder: the NEW GAME screen's campaign list names the campaign by that folder.
// The missions are not made here: each is <name>.cs with <name>.mis in the same folder, the first
// named by curMission, each next one by the nextMission of its MissionBriefInfo block.
// The forms of Dynamix's campaign\Human\campaign.cs and campaign\Cybrid (Advanced)\campaign.cs;
// the comment block below is theirs.

//------------------------------------------------------------------------------
// Campaign Data
//
// Campaign campaignInfo
// {
//    name;                // string: name of the campaign
//    usePlanetInv;        // bool:   otherwise, infinite amounts of all components
//    scanX;               // string: scanX file to use
//    encyclopedia;        // string: encyclopedia to use
//    curMission;          // string: mission to start on the campaign
//    playerTeam;          // string: team of the player
//                         //         *IDSTR_TEAM_YELLOW
//                         //         *IDSTR_TEAM_BLUE
//                         //         *IDSTR_TEAM_RED
//                         //         *IDSTR_TEAM_PURPLE
//    playerRace;          // string: race of player
//                         //         *IDSTR_RACE_HUMAN_IMPERIAL
//                         //         *IDSTR_RACE_HUMAN_REBEL
//                         //         *IDSTR_RACE_CYBRID
//    techLevel;           // int:    current tech level access for the player
//    cinematicRec;        // string: in game <*.rec> cinematic to be played
//    cinematicSmk;        // string: in game <*.smk> cinematic to be played
//    campaignEndSmk;      // string: in game <*.smk> cinematic to be played at campaign end
// }
//------------------------------------------------------------------------------
Campaign campaignInfo
{
   name = "Post-Prometheus (Alliance)";
   usePlanetInv = false;
   scanX = "campaign\\Post-Prometheus\\scanX.ddb";
   encyclopedia = "campaign\\Post-Prometheus\\encyclopedia.ddb";
   curMission = "aa1";
   curDate = 28324784;
   playerTeam = *IDSTR_TEAM_PURPLE;
   playerRace = *IDSTR_RACE_HUMAN_IMPERIAL;
   techLevel = 10;
   cinematicRec = "cin_AA1.rec";
   cinematicSmk = "mission1.smk";
   campaignEndSmk = "haunts_finale.smk";
};

//------------------------------------------------------------------------------

exec("campaign\\Post-Prometheus\\DatPilot_pp.cs");

function campaignInitInventories()
{
exec("campaign\\Post-Prometheus\\pp_planet_init.cs");
}
