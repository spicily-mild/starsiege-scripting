// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// The news of a campaign, shown on its OmniWeb screen and in the ticker. Save it as scanX.cs in the
// campaign's own folder, campaign\Dawn_2-A (Mars)\ in the game's folder.
// The game does not read this file. It reads ScanX.ddb, which this file makes when it is run once:
//   1. Put this file into its folder, then start the game (it finds new files only when it starts).
//   2. At the main menu, before you open any campaign, turn the console on: click the small white mark
//      under the version number. Press ~ to open it.
//   3. Type this line and press Enter:
//        exec("campaign\\Dawn_2-A (Mars)\\scanX.cs");
//   4. Look for ScanX.ddb in the same folder, and close the game.
// Start the game again before you do the same with encyclopedia.cs, if you have one.
// These steps are a proposal: they follow from the forms of the scripts and were not tried in the game.
// campaign.cs names ScanX.ddb in its scanX line.
// The blocks and the last line are the form of Dynamix's campaign\Human\scanX.cs.

ScanXEntry aa1
{
   shortTxt = "\"Phoenix\" seen again. ";
   longTxt = "NEWS NET (Mars):\nWitnesses say: \"It was him.\"\nThe Police say \\nothing\\.\n\nMore at the "
           @ "hour. ";
   date = 28299988;
   type = IDSTR_SCANX_NEWSNET;
};

ScanXEntry aa2
{
   shortTxt = "<PRIME> speaks";
   longTxt = "  ACKNOWLEDGE//SUBMIT! Unit loss unacceptable//hindrance to insertion progress. "
           @ "Conclusion: human\\animal dissectors "
           @ "xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
           @ "xxxxx end.";
   date = 28300106;
   type = IDSTR_SCANX_CYBRID;
};

ScanXEntry aa3
{
   shortTxt = "TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT UUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUUU";
   longTxt = "VOICE OF FREE MARS:\nEvery word of this text is counted. Every word of this text is "
           @ "counted. Every word of this text is counted. Every word of this text is counted. Every "
           @ "word of this text is counted. Every word of this text is counted. Every word of this text "
           @ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
           @ "word of this text is counted. Every word of this text is counted. Every word of this text "
           @ "is counted. Every word of this text is counted. Every word of this text is counted..";
   date = 99999999;
   type = IDSTR_SCANX_MARS;
};

 scanxWrite("campaign\\Dawn_2-A (Mars)\\ScanX.ddb");
