My Campaign
===========

A campaign for Starsiege. Author: cs_gen vectors
Made with cs_gen.py 1.7 (Starsiege scripting tools). Not tested in the game.
Free to use and share; not to be sold.

THIS CAMPAIGN IS NOT FINISHED. The scripts hold the briefings, the objectives
and the order of the missions. The maps, the enemies and the moment of victory
are yours to make.

This folder belongs in the game's folder, as campaign\My Campaign\


THE FILES THAT ARE HERE

  campaign.cs         the campaign: its first mission, its date, its player
  mc1.cs              mission 1: First Light
  readme.txt          this text


WHAT YOU STILL HAVE TO MAKE

1. A map for each mission. Make it in the game's mission editor and save it in
   this folder, with its terrain file (.ted.vol):
     mc1.mis             planet: mars
   Put into each map: a drop point (the place where the player starts), at least one
   nav marker, and every enemy and friend. Leave out the vehicles of the player and
   his squad: the game makes them when he drops in.

2. Your own code for each mission. Open the mission's .cs file and write below the
   line YOUR OWN CODE STARTS HERE. Without it no enemy moves, and nobody can win.
   When the player has won, your code calls  win();  once.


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
