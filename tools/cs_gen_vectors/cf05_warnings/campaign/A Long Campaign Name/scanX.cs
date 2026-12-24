// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// The news of a campaign, shown on its OmniWeb screen and in the ticker. Save it as scanX.cs in the
// campaign's own folder, campaign\A Long Campaign Name\ in the game's folder.
// The game does not read this file. It reads ScanX.ddb, which this file makes when it is run once:
//   1. Put this file into its folder, then start the game (it finds new files only when it starts).
//   2. At the main menu, before you open any campaign, turn the console on: click the small white mark
//      under the version number. Press ~ to open it.
//   3. Type this line and press Enter:
//        exec("campaign\\A Long Campaign Name\\scanX.cs");
//   4. Look for ScanX.ddb in the same folder, and close the game.
// Start the game again before you do the same with encyclopedia.cs, if you have one.
// These steps are a proposal: they follow from the forms of the scripts and were not tried in the game.
// campaign.cs names ScanX.ddb in its scanX line.
// The blocks and the last line are the form of Dynamix's campaign\Human\scanX.cs.

ScanXEntry aa1
{
   shortTxt = "Freighter reaches Earth.";
   longTxt = "NEWS NET:\nA freighter reached Nova Alexandria this morning.";
   date = 28300101;
   type = IDSTR_SCANX_NEWSNET;
};

ScanXEntry aa2
{
   shortTxt = "tttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttttt";
   longTxt = "NEWS NET:\nA freighter reached Nova Alexandria this morning.";
   date = 28300120;
   type = IDSTR_SCANX_NEWSNET;
};

ScanXEntry aa3
{
   shortTxt = "Freighter reaches Earth.";
   longTxt = "NEWS NET:\nA freighter reached Nova Alexandria this morning.";
   date = 28300121;
   type = IDSTR_SCANX_NEWSNET;
};

ScanXEntry aa4
{
   shortTxt = "Freighter reaches Earth.";
   longTxt = "NEWS NET:\nA freighter reached Nova Alexandria this morning.";
   date = 28300122;
   type = IDSTR_SCANX_NEWSNET;
};

 scanxWrite("campaign\\A Long Campaign Name\\ScanX.ddb");
