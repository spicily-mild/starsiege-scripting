My Campaign
===========

A campaign for Starsiege. Author: cs_gen vectors
Made with cs_gen.py 1.7 (Starsiege scripting tools). Not tested in the game.
Free to use and share; not to be sold.

NOBODY HAS PLAYED THIS CAMPAIGN YET. The scripts hold the briefings, the objectives
and the order of the missions, and the head of each says what else it does.
What is still to be done stands below.

This folder belongs in the game's folder, as campaign\My Campaign\


THE FILES THAT ARE HERE

  campaign.cs         the campaign: its first mission, its date, its player
  om1.cs              mission 1: First Light
  om2.cs              mission 2: First Light
  scanX.cs            the news; it makes ScanX.ddb
  encyclopedia.cs     the War Timeline; it makes Encyclopedia.ddb
  readme.txt          this text


WHAT YOU STILL HAVE TO MAKE

1. A map for each mission. Make it in the game's mission editor and save it in
   this folder, with its terrain file (.ted.vol):
     om1.mis             planet: mars
       its script needs the object MissionGroup/north
       its script needs the object MissionGroup/Nav/B
       its script needs the object MissionGroup\Nav\A
     om2.mis             planet: venus
   Put into each map: a drop point (the place where the player starts), at least one
   nav marker, and every enemy and friend. Leave out the vehicles of the player and
   his squad: the game makes them when he drops in.

2. Your own code. These missions load a file that you write, in this folder. It needs a
   function init(), which starts it. When the player has won, it calls  win();  once.
     om2_code.cs         mission 2: First Light
   Do not write into the scripts of the missions: the tool writes them anew each time.

3. The news and the War Timeline. The game does not read the two scripts. It reads
   ScanX.ddb and Encyclopedia.ddb, which the scripts make. Do this once for each:
   - Put this folder in its place, then start the game.
   - At the main menu, before you open any campaign, click the small white mark
     under the version number. It turns the console on. Press ~ to open it.
   - Type this line and press Enter:
       exec("campaign\\My Campaign\\scanX.cs");
   - Look for the .ddb file in this folder, and close the game.
   Then start the game again, and do the same with this line:
       exec("campaign\\My Campaign\\encyclopedia.cs");
   These steps were not tried in the game.


HOW TO START IT

1. Put this folder in its place, then start the game. It finds new files only when
   it starts.
2. Choose NEW GAME, then CAMPAIGN, then "My Campaign" in the list.
3. Open BRIEFING first. START works only after that.

campaign.cs is read only when a new game starts. After a change in it, start a new
game: a saved game keeps the old values.
The campaign ends after its last mission: the game goes back to the main menu.

To end a mission as won without playing it: at the main menu, click the small white
mark under the version number (it turns the console on). In the mission press ~, type
win();  and press Enter. This was not tried in the game.
