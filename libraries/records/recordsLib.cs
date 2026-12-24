// FILENAME: recordsLib.cs
//
// Records that last: the best lap, the most kills in a row. The best value and the name of the player who made it are
// written to a file, so they are still there after a restart of the server. In a race every racer reads at each
// checkpoint how far he is ahead of the record or behind it, and everybody is told when somebody is about to beat it.
// Not yet played in the game; tried in a simulation of the script.
// starsiege-scripting, 2026-12-23; capitals in a key: 2026-12-24
//
// HOW TO USE IT (in a map's .cs, on the server; players need to download nothing)
//   1. Put this file and rcd_records.cs (the file the records are kept in) beside the map, in multiplayer\, and write
//      exec("recordsLib.cs");  after the exec of the other libraries.
//   2. Name each record, on a line below that exec:
//         rcd_board(key, title, kind, least, splits);
//      key     its name in the file: letters, digits and _ only, another one for each map and each record.
//              Small and capital letters are the same to the game: "Lap" and "lap" are one record
//      title   the words the players read, "lap" for instance
//      kind    "time": seconds, the shortest is the best. "most": a whole number, the highest is the best
//      least   a smaller value than this never counts, a lap of 5 seconds for instance. At least 1
//      splits  "time" only: how many checkpoints lie between start and finish. 0: none
//   3. Then call, wherever your map learns of it (%player is a player ID, never a vehicle ID):
//         rcd_try(key, %player, value);     somebody has finished with this value. A new record is told to everybody
//                                           and written down; the call then gives true, else false
//         rcd_near(key, %player, value);    "most" only: somebody has got this far. When one more would beat the
//                                           record, everybody is told
//         rcd_show(key)                     the record as a text, for say() or setGameInfo()
//      or, for a race, let the library hold the watch:
//         rcd_start(key, %player);          over the start line
//         rcd_split(key, %player, n);       at checkpoint n, from 1. One he has passed already, or one out of turn, is
//                                           left out
//         rcd_finish(key, %player);         over the finish line. It counts only when all the splits were passed, gives
//                                           true then, and calls rcd_try() by itself
//   Two maps that use it: RACE_WC_Atlanta_Records.cs (a race) and DM_Avalanche_Streak.cs (kills in a row).
//
// ON THE SERVER'S CONSOLE
//   rcd_clear("key");     takes one record out, of a cheat for instance. The next one then counts, whatever it is
//
// GOOD TO KNOW
//   * Only one server may use the file. Two servers in one game folder would write over each other's records.
//   * The file is read once, when the first map with this library loads. Change it by hand only while the server is off
//     (the whole game, if you host from the game itself).
//   * Computer pilots set no records: a call with the player ID 0 does nothing.
//   * A name is only a name: anybody can play under anybody's.
//   * Names are written with plain letters, digits and signs. Any other character becomes _ : the game's export() writes
//     many of those so that the file can no longer be read ({GotLag?}'s GLUtil.cs names the fault; seen in runs too),
//     and a < in a name could do harm in the chat.
//   * If the last line of the file ($rcd_end) is missing, the file is damaged: this library then leaves it alone and
//     keeps new records only until the server ends. Look on the console for "recordsLib:".
//   * On a server that has been up for more than a day the game's clock shows whole seconds only.
//
// WHOSE WORK THIS IS
//   The idea: the split times of Dynamix's Front Page Sports: Ski Racing, and the warning before a record falls of the
//   Hunters game in Tribes 2. Ideas only, no code.
//   Orogogus: a best list written with export() (StarsiegeAssault.cs), a file shipped with its first values and read back
//   with exec() (MercsInc.cs). {GotLag?}: a text read letter by letter with strAlign() (GLUtil.cs). Rock: a sign put
//   after both texts, so that they are never compared as numbers (RocksServerAdmin.cs).
//   A proposal, in no script we know: the splits, the warning, one file for many maps, the mark at the file's end.

// ---- settings: change them AFTER the exec ----
$rcd_near = true;               // false: nobody is told that a record is in danger
$rcd_quiet = 10;                // seconds at least between two such warnings, so that a full field does not fill the chat
$rcd_splits = true;             // false: the racer reads no split times (the warning still comes)

// ---- numbers of the library itself ----
$rcd_path = "multiplayer\\rcd_records.cs";     // $rcd_b... in it are the records; no other name here begins so
$rcd_serial++;                  // a new number at every load: a lap begun on the map before does not count
$rcd_said = -1000;              // when the last warning was given

// The characters a name keeps. The first 63 are those a key may have. In the order of how often they come, more or less.
$rcd_c0 = "e";   $rcd_c1 = "a";   $rcd_c2 = "r";   $rcd_c3 = "n";   $rcd_c4 = "i";   $rcd_c5 = "o";   $rcd_c6 = "t";
$rcd_c7 = "s";   $rcd_c8 = "l";   $rcd_c9 = "d";   $rcd_c10 = "h";  $rcd_c11 = "c";  $rcd_c12 = "u";  $rcd_c13 = "m";
$rcd_c14 = "g";  $rcd_c15 = "k";  $rcd_c16 = "y";  $rcd_c17 = "p";  $rcd_c18 = "b";  $rcd_c19 = "w";  $rcd_c20 = "f";
$rcd_c21 = "v";  $rcd_c22 = "x";  $rcd_c23 = "z";  $rcd_c24 = "j";  $rcd_c25 = "q";  $rcd_c26 = "_";  $rcd_c27 = "S";
$rcd_c28 = "M";  $rcd_c29 = "D";  $rcd_c30 = "R";  $rcd_c31 = "B";  $rcd_c32 = "C";  $rcd_c33 = "A";  $rcd_c34 = "T";
$rcd_c35 = "G";  $rcd_c36 = "H";  $rcd_c37 = "K";  $rcd_c38 = "P";  $rcd_c39 = "L";  $rcd_c40 = "W";  $rcd_c41 = "E";
$rcd_c42 = "N";  $rcd_c43 = "I";  $rcd_c44 = "O";  $rcd_c45 = "F";  $rcd_c46 = "J";  $rcd_c47 = "V";  $rcd_c48 = "X";
$rcd_c49 = "Z";  $rcd_c50 = "U";  $rcd_c51 = "Y";  $rcd_c52 = "Q";  $rcd_c53 = "0";  $rcd_c54 = "1";  $rcd_c55 = "2";
$rcd_c56 = "3";  $rcd_c57 = "4";  $rcd_c58 = "5";  $rcd_c59 = "6";  $rcd_c60 = "7";  $rcd_c61 = "8";  $rcd_c62 = "9";
$rcd_c63 = " ";  $rcd_c64 = ".";  $rcd_c65 = "-";  $rcd_c66 = "[";  $rcd_c67 = "]";  $rcd_c68 = "{";  $rcd_c69 = "}";
$rcd_c70 = "(";  $rcd_c71 = ")";  $rcd_c72 = "|";  $rcd_c73 = "*";  $rcd_c74 = "~";  $rcd_c75 = "!";  $rcd_c76 = "=";
$rcd_c77 = "+";  $rcd_c78 = "'";  $rcd_c79 = "/";  $rcd_c80 = "^";  $rcd_c81 = "#";  $rcd_c82 = "&";  $rcd_c83 = ":";
$rcd_c84 = ",";  $rcd_c85 = ";";  $rcd_c86 = "?";  $rcd_c87 = "@";  $rcd_c88 = "$";  $rcd_c89 = "%";

// ------------------------------------------------------------------------------------------------------------
// What a map calls
// ------------------------------------------------------------------------------------------------------------

function rcd_board(%key, %title, %kind, %least, %splits)
{
   if (%key == "" || rcd_clean(%key, 63) @ "#" != %key @ "#")
   {
      echo("recordsLib: a key is made of letters, digits and _ and has 40 at most, not: ", %key);
      return;
   }
   if (%kind != "time" && %kind != "most")
   {
      echo("recordsLib: the kind is \"time\" or \"most\", not: ", %kind);
      return;
   }
   if (%least < 1)
      %least = 1;
   $rcd_on[%key] = $rcd_serial;
   $rcd_count++;
   $rcd_no[%key] = $rcd_count;                       // "Lap" and "lap" share it: a name does not mind capitals, == does
   $rcd_title[%key] = %title;
   $rcd_kind[%key] = %kind;
   $rcd_least[%key] = %least;
   $rcd_gates[%key] = floor(%splits);
}

function rcd_try(%key, %player, %value)
{
   if (!rcd_known(%key) || !rcd_here(%player))
      return false;
   %v = rcd_whole(%key, %value);
   if (%v < rcd_whole(%key, $rcd_least[%key]) || %v > 900000)     // above that the game would write 1e+06
      return false;
   %old = $rcd_b[%key @ "_v"];
   if (%old > 0)                                     // an equal one does not take the record away from the first
   {
      if ($rcd_kind[%key] == "time" && %v >= %old)
         return false;
      if ($rcd_kind[%key] == "most" && %v <= %old)
         return false;
   }
   %text = "NEW RECORD, " @ $rcd_title[%key] @ ": " @ rcd_text(%key, %v) @ ", " @ rcd_name(%player) @ ".";
   if (%old > 0)
      %text = %text @ " Before: " @ rcd_text(%key, %old) @ ", " @ $rcd_b[%key @ "_n"] @ ".";
   $rcd_b[%key @ "_v"] = %v;
   $rcd_b[%key @ "_n"] = rcd_name(%player);
   rcd_save();
   say(0, 0, %text);
   return true;
}

function rcd_near(%key, %player, %value)
{
   if (!rcd_known(%key) || $rcd_kind[%key] != "most" || !rcd_here(%player))
      return;
   if ($rcd_b[%key @ "_v"] > 0 && rcd_whole(%key, %value) == $rcd_b[%key @ "_v"])
      rcd_warn(rcd_name(%player) @ " has " @ %value @ ". One more beats the record, " @ rcd_record(%key) @ ".");
}

function rcd_show(%key)
{
   if (!rcd_known(%key))
      return "";
   if ($rcd_b[%key @ "_v"] > 0)
      return "The record, " @ rcd_record(%key) @ ".";
   return "The record, " @ $rcd_title[%key] @ ": none yet.";
}

function rcd_start(%key, %player)
{
   if (!rcd_known(%key) || !rcd_here(%player))
      return;
   %player.rcd_run = $rcd_serial;
   %player.rcd_key = %key;
   %player.rcd_gate = 0;
   %player.rcd_from = getSimTime();
}

function rcd_split(%key, %player, %n)
{
   if (!rcd_running(%key, %player) || %n != %player.rcd_gate + 1 || %n > $rcd_gates[%key])
      return;
   %t = rcd_whole(%key, getSimTime() - %player.rcd_from);
   %player.rcd_gate = %n;
   %player.rcd_s[%n] = %t;
   %best = $rcd_b[%key @ "_s" @ %n];
   if (!(%best > 0) || !($rcd_b[%key @ "_v"] > 0))
      return;                                        // nobody to compare with yet
   if (%n == $rcd_gates[%key] && %t < %best)
   {
      if (rcd_warn(rcd_name(%player) @ " is " @ rcd_tenths(%best - %t) @ " s ahead at split " @ %n @ " of the record, " @ rcd_record(%key) @ "."))
         return;                                     // the racer has read it too
   }
   if ($rcd_splits)
      say(%player, 0, "Split " @ %n @ ": " @ rcd_gap(%key, %player, %t - %best));
}

function rcd_finish(%key, %player)
{
   if (!rcd_running(%key, %player) || %player.rcd_gate != $rcd_gates[%key])
      return false;
   %player.rcd_run = 0;                              // the watch stands until the next rcd_start()
   %time = getSimTime() - %player.rcd_from;
   %old = $rcd_b[%key @ "_v"];
   %t = rcd_whole(%key, %time);
   if (%t < rcd_whole(%key, $rcd_least[%key]))
      return true;                                   // too short to be true: nothing is said
   // the splits go in first: rcd_try() writes the file
   if (!(%old > 0) || %t < %old)
   {
      for (%i = 1; %i <= $rcd_gates[%key]; %i++)
         $rcd_b[%key @ "_s" @ %i] = %player.rcd_s[%i];
   }
   if (!rcd_try(%key, %player, %time) && %old > 0 && $rcd_splits)
      say(%player, 0, rcd_text(%key, %t) @ ": " @ rcd_gap(%key, %player, %t - %old));
   return true;
}

// For the console.
function rcd_clear(%key)
{
   if (!($rcd_b[%key @ "_v"] > 0))
   {
      echo("recordsLib: no record under this key: ", %key);
      return;
   }
   $rcd_b[%key @ "_v"] = 0;
   $rcd_b[%key @ "_n"] = "nobody";
   rcd_save();
   echo("recordsLib: taken out: ", %key);
}

// ------------------------------------------------------------------------------------------------------------
// The file
// ------------------------------------------------------------------------------------------------------------

// Once, at the first load. After that the records are in memory: globals stay over a change of map.
function rcd_load()
{
   if ($rcd_file != "")
      return;
   $rcd_end = 0;
   $rcd_file = "ok";
   exec("rcd_records.cs");
   if ($rcd_end == 1)
      return;
   if (isFile($rcd_path))                            // a syntax error loses every line below it, the mark too
   {
      $rcd_file = "damaged";
      echo("recordsLib: rcd_records.cs is damaged, or was put there after the game had started.");
      echo("recordsLib: it is left as it is, new records last until the server ends.");
   }
   else
      echo("recordsLib: no rcd_records.cs. The first record makes one.");
}

// export() with no third argument begins the file anew; with true it adds. The mark comes last.
function rcd_save()
{
   if ($rcd_file != "ok")
      return;
   $rcd_end = 1;
   export("$rcd_b*", $rcd_path);
   export("$rcd_end", $rcd_path, true);
}

// ------------------------------------------------------------------------------------------------------------
// Texts and numbers
// ------------------------------------------------------------------------------------------------------------

function rcd_known(%key)
{
   if ($rcd_on[%key] == $rcd_serial)
      return true;
   echo("recordsLib: no rcd_board() on this map for: ", %key);
   return false;
}

// A player who is on the server. 0 is a computer's vehicle; a number nobody has any more is no object.
function rcd_here(%player)
{
   return (%player && isObject(%player));
}

function rcd_running(%key, %player)
{
   return (rcd_here(%player) && %player.rcd_run == $rcd_serial && $rcd_no[%player.rcd_key] == $rcd_no[%key]);
}

// What is kept and compared: whole tenths of a second, or a whole number. So nothing hangs on the last digit.
function rcd_whole(%key, %value)
{
   if ($rcd_kind[%key] == "time")
      return floor(%value * 10 + 0.5);
   return floor(%value);
}

function rcd_tenths(%t)
{
   %s = floor(%t / 10);
   return %s @ "." @ (%t - %s * 10);
}

// 834 is 1:23.4
function rcd_text(%key, %v)
{
   if ($rcd_kind[%key] != "time")
      return %v;
   %m = floor(%v / 600);
   %rest = %v - %m * 600;
   if (%m == 0)
      return rcd_tenths(%rest) @ " s";
   if (%rest < 100)
      return %m @ ":0" @ rcd_tenths(%rest);
   return %m @ ":" @ rcd_tenths(%rest);
}

function rcd_record(%key)
{
   return $rcd_title[%key] @ ": " @ rcd_text(%key, $rcd_b[%key @ "_v"]) @ ", " @ $rcd_b[%key @ "_n"];
}

function rcd_gap(%key, %player, %t)
{
   %whose = $rcd_b[%key @ "_n"] @ "'s record.";
   if (%whose == rcd_name(%player) @ "'s record.")
      %whose = "your own record.";
   if (%t < 0)
      return rcd_tenths(0 - %t) @ " s ahead of " @ %whose;
   if (%t > 0)
      return rcd_tenths(%t) @ " s behind " @ %whose;
   return "level with " @ %whose;
}

// To everybody, but not often. Gives true when it was said.
function rcd_warn(%text)
{
   if (!$rcd_near || getSimTime() - $rcd_said < $rcd_quiet)
      return false;
   $rcd_said = getSimTime();
   say(0, 0, %text);
   return true;
}

// Worked out once for each player while he is on the server.
function rcd_name(%player)
{
   if (%player.rcd_name == "")
      %player.rcd_name = rcd_clean(getName(%player), 90);
   return %player.rcd_name;
}

// %text with _ for every character that is not among the first %many of $rcd_c; 40 characters at most.
function rcd_clean(%text, %many)
{
   %out = "";
   %len = strlen(%text);
   if (%len > 40)
      %len = 40;
   for (%i = 0; %i < %len; %i++)
   {
      %head = "#" @ strAlign(%i, left, %text);
      %want = "#" @ strAlign(%i + 1, left, %text) @ "#";
      %c = "_";
      for (%k = 0; %k < %many; %k++)
      {
         if (%head @ $rcd_c[%k] @ "#" == %want)
         {
            %c = $rcd_c[%k];
            break;
         }
      }
      %out = %out @ %c;
   }
   if (%out == "")
      return "nobody";
   return %out;
}

rcd_load();
