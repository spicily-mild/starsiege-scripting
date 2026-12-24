My Campaign
===========

A campaign for Starsiege. Author: cs_gen vectors
Made with cs_gen.py 1.6 (Starsiege scripting tools). Not tested in the game.
Free to use and share; not to be sold.

NOBODY HAS PLAYED THIS CAMPAIGN YET. The scripts hold the briefings, the objectives
and the order of the missions, and the head of each says what else it does.
What is still to be done stands below.

This folder belongs in the game's folder, as campaign\My Campaign\


THE FILES THAT ARE HERE

  campaign.cs         the campaign: its first mission, its date, its player
  mc1.cs              mission 1: First Light
  readme.txt          this text


WHAT YOU STILL HAVE TO MAKE

1. The maps that are made from your project file. This tool does not make them:
   mission_to_spec.py with mis_tool.py does, or the web page that opened the project.
   Put them into this folder, if they are not here yet:
     mc1.mis
   A mission on ground of your own needs its terrain file (.ted.vol) here too.

2. Your own code, if you want some: write "own_code": true for the mission.
   Do not write into the scripts of the missions: the tool writes them anew each time.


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
