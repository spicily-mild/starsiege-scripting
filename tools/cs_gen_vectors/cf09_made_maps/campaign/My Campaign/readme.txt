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
  mc1.cs              mission 1: First Light
  mc2.cs              mission 2: First Light
  mc3.cs              mission 3: First Light
  scanX.cs            the news; it makes ScanX.ddb
  readme.txt          this text


WHAT YOU STILL HAVE TO MAKE

1. The maps that are made from your project file. This tool does not make them:
   mission_to_spec.py with mis_tool.py does, or the web page that opened the project.
   Put them into this folder, if they are not here yet:
     mc1.mis
   A mission on ground of your own needs its terrain file (.ted.vol) here too.

2. A map for each of these missions. Make it in the game's mission editor and save
   it in this folder, with its terrain file (.ted.vol):
     mc2.mis             planet: mars
       its script needs the object MissionGroup/NavAlpha
       its script needs the object MissionGroup/Raiders
       its script needs the object MissionGroup/RaiderPath
       each vehicle in MissionGroup/Raiders needs the Script Class Raiders
     mc3.mis             planet: mars
   Put into each map: a drop point (the place where the player starts), at least one
   nav marker, and every enemy and friend. Leave out the vehicles of the player and
   his squad: the game makes them when he drops in.

3. Your own code. These missions load a file that you write, in this folder. It needs a
   function init(), which starts it. When the player has won, it calls  win();  once.
     mc1_code.cs         mission 1: First Light
   A script with the line YOUR OWN CODE STARTS HERE has its place for code there. Do
   not write into the others: the tool writes them anew each time.

4. The news. The game does not read the script. It reads ScanX.ddb, which the
   script makes. Do this once:
   - Put this folder in its place, then start the game.
   - At the main menu, before you open any campaign, click the small white mark
     under the version number. It turns the console on. Press ~ to open it.
   - Type this line and press Enter:
       exec("campaign\\My Campaign\\scanX.cs");
   - Look for the .ddb file in this folder, and close the game.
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
