Dawn_2-A (Mars)
===============

A campaign for Starsiege. Author: cs_gen vectors
Made with cs_gen.py 1.3 (Starsiege scripting tools). Not tested in the game.
Free to use and share; not to be sold.

THIS CAMPAIGN IS NOT FINISHED. The scripts hold the briefings, the objectives
and the order of the missions. The maps, the enemies and the moment of victory
are yours to make.

This folder belongs in the game's folder, as campaign\Dawn_2-A (Mars)\


THE FILES THAT ARE HERE

  campaign.cs         the campaign: its first mission, its date, its player
  mc1.cs              mission 1: First Light
  a_mission_with_31_letters_as_na.cs mission 2: The "Long" Road
  encyclopedia.cs     the War Timeline; it makes Encyclopedia.ddb
  readme.txt          this text


WHAT YOU STILL HAVE TO MAKE

1. A map for each mission. Make it in the game's mission editor and save it in
   this folder, with its terrain file (.ted.vol):
     mc1.mis             planet: temperate
       its script needs the object MissionGroup\DropPointGroup1\north
       its script needs the object MissionGroup/NavPoints/NavAlpha
     a_mission_with_31_letters_as_na.mis planet: europa
   Put into each map: a drop point (the place where the player starts), at least one
   nav marker, and every enemy and friend. Leave out the vehicles of the player and
   his squad: the game makes them when he drops in.

2. Your own code for each mission. Open the mission's .cs file and write below the
   line YOUR OWN CODE STARTS HERE. Without it no enemy moves, and nobody can win.
   When the player has won, your code calls  win();  once.

3. The War Timeline. The game does not read the script. It reads
   Encyclopedia.ddb, which the script makes. Do this once:
   - Put this folder in its place, then start the game.
   - At the main menu, before you open any campaign, click the small white mark
     under the version number. It turns the console on. Press ~ to open it.
   - Type this line and press Enter:
       exec("campaign\\Dawn_2-A (Mars)\\encyclopedia.cs");
   - Look for the .ddb file in this folder, and close the game.
   These steps were not tried in the game.

4. The files your spec names. Put each into this folder (one with a path, where the
   path says), unless it comes with the game. But a scene (.rec) or a picture (.bmp)
   of the game's own campaigns has to be copied here too. They lie in campaign\Human
   and campaign\Cybrid (Advanced), and your campaign does not look there (by
   reading, not by a test).
     campaign\Dawn_2-A (Mars)\datPilot_dawn.cs the pilots
     cin_mc1.rec         the opening scene
     human_finale.smk    the film at the end
     mc1_brief.bmp       the picture or film of the briefing of mission 1
     mc1.vol             the sounds of mission 1
     mc1_won.wav         inside the sound volume: the debriefing of mission 1
     cin_mc2.rec         the scene at the end of mission 1
     cin_mc2.smk         the film at the end of mission 1
     mc1_obj1.bmp        the picture of objective 1 of mission 1


HOW TO START IT

1. Put this folder in its place, then start the game. It finds new files only when
   it starts.
2. Choose NEW GAME, then CAMPAIGN, then "Dawn_2-A (Mars)" in the list.
3. Open BRIEFING first. START works only after that.

campaign.cs is read only when a new game starts. After a change in it, start a new
game: a saved game keeps the old values.
The campaign ends after its last mission: the film, the credits, the main menu.

To end a mission as won without playing it: at the main menu, click the small white
mark under the version number (it turns the console on). In the mission press ~, type
win();  and press Enter. This was not tried in the game.
