// repath.cs: Dynamix's file with one folder more, campaign\human, so that a campaign of your own finds the ground of
// the stock missions. The form is the community's (M.I.B. Map Pack 6). It goes into the game's main folder; the game
// runs it at the start in place of its own copy. To undo it: delete it.
$basePath = ".;keymaps;faces;scripts;vehicles;logos;movies;sounds;campaign\\human";
if ($CDROM_drive != "")
{
   $basePath = $basePath @ ";"
            @ $CDROM_drive @ "data\\movies;"
            @ $CDROM_drive @ "data\\faces;"
            @ $CDROM_drive @ "data\\logos;"
            @ $CDROM_drive @ "data\\sounds";
}
$consoleWorld::defaultSearchPath = $basePath;
