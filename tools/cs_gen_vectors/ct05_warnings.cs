// Author: cs_gen vectors
// Made with cs_gen.py 1.3 (Starsiege scripting tools)
// Untested until loaded in the game.
// Free to use and share; not to be sold.
//
// The War Timeline of a campaign. Save it as encyclopedia.cs in the campaign's own folder,
// campaign\The Long Campaign of the Rebels\ in the game's folder.
// The game does not read this file. It reads Encyclopedia.ddb, which this file makes when it is run once:
//   1. Put this file into its folder, then start the game (it finds new files only when it starts).
//   2. At the main menu, before you open any campaign, turn the console on: click the small white mark
//      under the version number. Press ~ to open it.
//   3. Type this line and press Enter:
//        exec("campaign\\The Long Campaign of the Rebels\\encyclopedia.cs");
//   4. Look for Encyclopedia.ddb in the same folder, and close the game.
// Start the game again before you do the same with scanX.cs, if you have one.
// These steps are a proposal: they follow from the forms of the scripts and were not tried in the game.
// campaign.cs names Encyclopedia.ddb in its encyclopedia line.
// The blocks and the last line are the form of Dynamix's campaign\Human\encyclopedia.cs.

EncyclopediaEntry cc1
{
	timelineTxt = "yyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyyy"
			@ "yyyyyyyyyyyyyyyyyyy";
   eventRichTxt = "It came down near Tharsis at dawn.";
	date = 8870;
};

EncyclopediaEntry cc2
{
	timelineTxt = "The first ship lands on Mars";
   eventRichTxt = "Every word of this text is counted. Every word of this text is counted. Every word of "
			@ "this text is counted. Every word of this text is counted. Every word of this text is "
			@ "counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is co.";
	date = 28290412;
};

EncyclopediaEntry cc3
{
	timelineTxt = "zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz"
			@ "zzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzzz";
   eventRichTxt = "Every word of this text is counted. Every word of this text is counted. Every word of "
			@ "this text is counted. Every word of this text is counted. Every word of this text is "
			@ "counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ "is counted. Every word of this text is counted. Every word of this text is counted. Every "
			@ "word of this text is counted. Every word of this text is counted. Every word of this text "
			@ ".";
	date = 28290412;
};

EncyclopediaEntry cc4
{
	timelineTxt = "The first ship lands on Mars";
   eventRichTxt = "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<"
			@ "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<"
			@ "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<"
			@ "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<"
			@ "<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<<";
	date = 28290414;
};

encyclopediaWrite("campaign\\The Long Campaign of the Rebels\\Encyclopedia.ddb");
