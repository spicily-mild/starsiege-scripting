// Author: cs_gen vectors
// Made with cs_gen.py 1.6 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// The news of a campaign, shown on its OmniWeb screen and in the ticker. Save it as scanX.cs in the
// campaign's own folder, campaign\My Campaign\ in the game's folder.
// The game does not read this file. It reads ScanX.ddb, which this file makes when it is run once:
//   1. Put this file into its folder, then start the game (it finds new files only when it starts).
//   2. At the main menu, before you open any campaign, turn the console on: click the small white mark
//      under the version number. Press ~ to open it.
//   3. Type this line and press Enter:
//        exec("campaign\\My Campaign\\scanX.cs");
//   4. Look for ScanX.ddb in the same folder, and close the game.
// Start the game again before you do the same with encyclopedia.cs, if you have one.
// These steps are a proposal: they follow from the forms of the scripts and were not tried in the game.
// campaign.cs names ScanX.ddb in its scanX line.
// The blocks and the last line are the form of Dynamix's campaign\Human\scanX.cs.

ScanXEntry aa1
{
   shortTxt = "From news_net";
   longTxt = "NEWS NET:\nText 1.";
   date = 28300200;
   type = IDSTR_SCANX_NEWSNET;
};

ScanXEntry aa2
{
   shortTxt = "From mars_rebel";
   longTxt = "VOICE OF FREE MARS:\nText 2.";
   date = 28300201;
   type = IDSTR_SCANX_MARS;
};

ScanXEntry aa3
{
   shortTxt = "From cybrid";
   longTxt = "<EXEMPLAR SECT>:\nText 3.";
   date = 28300202;
   type = IDSTR_SCANX_CYBRID;
};

ScanXEntry aa4
{
   shortTxt = "From alliance";
   longTxt = "VOICE OF THE ALLIANCE:\nText 4.";
   date = 28300203;
   type = IDSTR_SCANX_ALLI;
};

ScanXEntry aa5
{
   shortTxt = "From inquisitor";
   longTxt = "<INQUISITOR SECT>:\nText 5.";
   date = 28300204;
   type = IDSTR_SCANX_INQU;
};

ScanXEntry aa6
{
   shortTxt = "From machinator";
   longTxt = "<MACHINATOR SECT>:\nText 6.";
   date = 28300205;
   type = IDSTR_SCANX_MACH;
};

ScanXEntry aa7
{
   shortTxt = "From melanie";
   longTxt = "MELANIE:\nText 7.";
   date = 28300206;
   type = IDSTR_SCANX_MELAN;
};

ScanXEntry aa8
{
   shortTxt = "From imperial_navy";
   longTxt = "IMPERIAL NAVY:\nText 8.";
   date = 28300207;
   type = IDSTR_SCANX_NAVY;
};

ScanXEntry aa9
{
   shortTxt = "From orbital_guard";
   longTxt = "ORBITAL GUARD:\nText 9.";
   date = 28300208;
   type = IDSTR_SCANX_ORBIT;
};

ScanXEntry aa10
{
   shortTxt = "From venus_rebel";
   longTxt = "UMBRAL THORN:\nText 10.";
   date = 28300209;
   type = IDSTR_SCANX_VENUS;
};

ScanXEntry aa11
{
   shortTxt = "From police";
   longTxt = "IMPERIAL POLICE (Mars):\nText 11.";
   date = 28300210;
   type = IDSTR_SCANX_POLICE;
};

ScanXEntry aa12
{
   shortTxt = "From provocateur";
   longTxt = "<PROVOCATEUR SECT>:\nText 12.";
   date = 28300211;
   type = IDSTR_SCANX_PROVOCATEURS;
};

ScanXEntry aa13
{
   shortTxt = "From dystopian";
   longTxt = "DYSTOPIAN SNO-MEN:\nText 13.";
   date = 28300212;
   type = IDSTR_SCANX_DYSTOPIAN;
};

ScanXEntry aa14
{
   shortTxt = "From cardinal_spear";
   longTxt = "CARDINAL SPEAR:\nText 14.";
   date = 28300213;
   type = IDSTR_SCANX_CARDINAL;
};

ScanXEntry aa15
{
   shortTxt = "From caanon";
   longTxt = "ICEHAWK:\nText 15.";
   date = 28300214;
   type = IDSTR_SCANX_CAANON;
};

ScanXEntry aa16
{
   shortTxt = "From harabec";
   longTxt = "PHOENIX:\nText 16.";
   date = 28300215;
   type = IDSTR_SCANX_HARABEC;
};

 scanxWrite("campaign\\My Campaign\\ScanX.ddb");
