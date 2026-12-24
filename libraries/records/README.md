# Records that last

**Not yet played in the game; tried in a simulation of the script.**

The best lap, or the most kills in a row, with the name of the player who made it. The record is written to a file, so
it is still there when the server is started again.

## What the players see

In a race:

- `Split 1: 2.0 s behind Bob's record.` The racer alone reads it, at each checkpoint. `Ahead` or `behind` is the time
  against the best lap at the same place.
- `Ann is 1.2 s ahead at split 2 of the record, lap: 1:23.4, Bob.` Everybody reads it when a racer is faster than the
  record at the last checkpoint.
- `NEW RECORD, lap: 1:22.9, Ann. Before: 1:23.4, Bob.` Everybody reads it at the finish line.

In deathmatch:

- `Ann has 4. One more beats the record, kills in a row: 4, Bob.`
- `NEW RECORD, kills in a row: 6, Ann. Before: 4, Bob.` It comes when Ann's row ends.

Whoever joins reads the record that stands.

## Who can play

- Two people are enough for both examples. NASHERC starts no race with fewer than 2.
- Any vehicle the map allows.
- Computer-controlled vehicles set no records, and destroying one does not count in the deathmatch example.
- Only the server needs these files. The players download nothing.

## The files

| File | What it is |
|---|---|
| `recordsLib.cs` | the library |
| `rcd_records.cs` | the records. The library writes this file |
| `DM_Avalanche_Streak.cs` | example: deathmatch, most kills in a row |
| `RACE_WC_Atlanta_Records.cs` | example: a NASHERC race, best lap |

All of them go into the folder `multiplayer` of the game.

## Try it: kills in a row

1. In `multiplayer`, copy `DM_Avalanche.mis` and call the copy `DM_Avalanche_Streak.mis`. Change nothing in it.
2. Put `recordsLib.cs`, `rcd_records.cs` and `DM_Avalanche_Streak.cs` beside it.
3. Start the game, choose Multiplayer, Create Game, and pick `DM_Avalanche_Streak` as deathmatch.

**On a dedicated server** (one that runs on its own, with a server file) do this in place of step 3. The server files lie in
the game's main folder, where `Starsiege.exe` is.

1. Make a copy of `Server_DM_ALL.cs` and name it `Server_Records.cs`. Open the copy in Notepad.
2. Change this line where it stands. Do not write it a second time, because a later line wins:
   `$MissionCycling::Stage0 = "DM_Avalanche_Streak";`
3. Delete the other lines that begin with `$MissionCycling::Stage`.
4. Start the server with `Starsiege.exe -s Server_Records.cs`.

The rule of this map: your kills count in a row until you are destroyed, leave, or the map ends. A kill counts only when
the other player had hit somebody since dropping in. So a friend who stands still, or a player who has only just
dropped in, brings nothing. The game calls a collision a hit too, so ramming can make him count. A row of fewer than 3
is no record.

## Try it: a race

1. You need the NASHERC Racing Fan Pack, or an M.I.B. Map Pack from number 6 on. From it, put `NASHERCstdLib.cs` and
   `RACE_WC_Atlanta.mis` into `multiplayer`. The race is by Com. Sentinal [M.I.B.], the track by Gen. Deathrow [M.I.B.].
2. Copy `RACE_WC_Atlanta.mis` and call the copy `RACE_WC_Atlanta_Records.mis`. Change nothing in it.
3. Put `recordsLib.cs`, `rcd_records.cs` and `RACE_WC_Atlanta_Records.cs` beside it.
4. Host it like any NASHERC track, as deathmatch.

**On a dedicated server** take the pack's own server file. Put a copy of `Server_NASHERC_WC.cs` into the game's main folder,
where `Starsiege.exe` is, not into `multiplayer`, and name it `Server_Race.cs`. Then go on as above from step 2, with
`$MissionCycling::Stage0 = "RACE_WC_Atlanta_Records";` and `Starsiege.exe -s Server_Race.cs`. The other tracks in its list
must go: they are not in your folder.

**Any other NASHERC track:** open its `.cs` and `RACE_WC_Atlanta_Records.cs` in Notepad. Copy the part below
`THE RECORDS` to the end of the track's file. Change two things in it:

- the key `"atlanta_wc_lap"`: another one for each track and each series
- the `60`: seconds, a little less than the fastest lap you think possible

The track's file has these five functions already, most of them with nothing in them. That does no harm: of two functions
with one name the game keeps the last. But if there are lines in one of them, copy those lines into yours, or the track
loses them. In the Fan Pack that is so on California, Deep Space, Phoenix, Sewer and Sidewinder.

## Settings

Write them in your map's `.cs`, below the line `exec("recordsLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$rcd_near` | `true` | `false`: nobody is told that a record is in danger |
| `$rcd_quiet` | `10` | seconds at least between two such warnings |
| `$rcd_splits` | `true` | `false`: the racer reads no split times |

## In a map of your own

Two lines name the record. This one is for the most flags in one life:

```
exec("recordsLib.cs");
rcd_board("mymap_flags", "flags in one life", "most", 2);
```

- `"mymap_flags"` is the key, the record's name in the file. Letters, digits and `_` only. Small and capital letters are
  the same.
- `"flags in one life"` is what the players read.
- `"most"`: the highest number wins. `"time"`: seconds, and the shortest wins.
- `2`: a smaller value never counts.

Then call the library where your map learns of it. `%player` is a player ID, `%flags` your map's own count:

| Line | When |
|---|---|
| `rcd_near("mymap_flags", %player, %flags);` | each time the count goes up |
| `rcd_try("mymap_flags", %player, %flags);` | when it is over: the vehicle is destroyed, the player leaves, the map ends |
| `say(%player, 0, rcd_show("mymap_flags"));` | when you want to show the record |

For a race there are `rcd_start()`, `rcd_split()` and `rcd_finish()`. The head of `recordsLib.cs` explains them, and the
race example uses them.

**Beside another library:** this one replaces none of the game's functions and runs nothing by the clock, so it can stand
beside any other. Write its `exec` line after theirs. All its names begin with `rcd_`. If your map already has its own
`vehicle::onDestroyed()`, for instance, add your line at the end of that one: a second function of the same name would
switch the first one off.

## Good to know

- **Back up `rcd_records.cs`** if you care for the records. If you copy a newer version of this library over the old one,
  leave your `rcd_records.cs` where it is.
- **To remove one record,** type `rcd_clear("avalanche_streak");` on the server's console while the map runs.
  **To remove all,** stop the server and put the first `rcd_records.cs` back.
- **Change the file by hand only while the server is off.** If you host from the game itself, leave the game first. The
  last line, `$rcd_end = "1";`, must stay the last.
- **If the console says `rcd_records.cs is damaged`,** the library does not write to the file any more. Stop the server,
  open the file in Notepad, delete the line that looks broken, and write `$rcd_end = "1";` again as the last line.
- **One server for each game folder.** Two would write over each other's records.
- **A name is only a name.** Anybody can play under anybody's. The file holds names and numbers, nothing else about a
  player.
- Unusual letters in a name become `_`, because the game cannot read its own file back with some of them in it.
- Start a dedicated server again once a day. After about 28 hours the game's clock gives scripts whole seconds only.

## Undo it

Delete the four files, the two `.mis` copies and your server files. In a
map of your own, take out the `exec` line and the lines with `rcd_`. Nothing else in the game was changed.

## What is not known

- Everything the simulation cannot show: whether the messages come at a good moment and are not too many, and whether the
  game stands still for a moment when it writes the file.
- How exact the times are. A checkpoint notices a vehicle a few times a second, so a tenth more or less is luck.
- Whether the row of a player whose connection breaks is still counted. It is when he leaves by himself.
- Whether the last message of a map, for a row that was still running, is read by anybody. The record is written all the
  same.

## Where the ideas come from

The split times are from Front Page Sports: Ski Racing, the warning before a record falls from the Hunters game in
Tribes 2. Only the ideas were taken. Orogogus kept best lists in a file in his `StarsiegeAssault.cs`, and {GotLag?} wrote
down the game's fault with unusual letters in `GLUtil.cs`.
