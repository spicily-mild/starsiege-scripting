# Four Horsemen on any map

**Four Horsemen** is Rock's game for a dedicated server: four strong computer-driven Hercs patrol a deathmatch map, and
the players hunt them together. They drive from base to base.

**Rock chose five maps for it, and it is made for those.** His server file says why: "These maps work well with the
Four Horsemen because they have four well spread-out bases". For maps made by players his script says: "You're on your
own with custom maps."

**On a map without such bases the game would hang the server.** This was read in the script, where the search for the
next base never ends. It was not tried in the game. Such maps are:

- `DM_Impact`, `DM_Mercury_Rising` and `DM_Sacrifice_to_Bast`, which came with Starsiege. Rock left them out of his list;
- many maps made by players.

`horsemenNavs.cs` is one small extra file for those other maps. It gives them the bases that Rock's game looks for.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

**Words used on this page**

| Word | Meaning |
|---|---|
| dedicated server | a server started on its own, for others to join |
| server file | the script that a dedicated server is started with |
| base, here | a hidden marker that the Horsemen steer by. Nothing is built, and players see nothing |
| drop point | a place in the map where vehicles arrive |
| console | the server's text window |

## What you need

1. A dedicated server that already runs Four Horsemen 1.1. Get **`RocksFourHorsemen.zip`** by Rock (rockshq.com, 2002)
   and set it up as the `RocksGameScripts.doc` inside it says. The game is Rock's work and is not included here.
2. `horsemenNavs.cs` from this folder.

Players download nothing.

## Setting it up

1. Copy `horsemenNavs.cs` into the folder `RocksStuff` in your Starsiege folder, beside `RocksHorsemen.cs`.
2. Make a copy of `Rocks4HServer.cs`, so that you can go back.
3. Open `Rocks4HServer.cs` in Notepad. Its last line loads `RocksHorsemen.cs`. Write this line **below** it:

   ```
   exec("RocksStuff\\horsemenNavs.cs");
   ```

   Type it by hand: quotes copied from some programs are not the ones the game takes.
4. In the same file, find the line `$MissionCycling::Stage5 = "";` below Rock's five maps and delete it: it ends the list.
   Write these lines in its place (the first one is there already), and leave no number out:

   ```
   $MissionCycling::Stage4		= "DM_The_Guardian";
   $MissionCycling::Stage5		= "DM_Impact";
   $MissionCycling::Stage6		= "DM_Mercury_Rising";
   $MissionCycling::Stage7		= "DM_Sacrifice_to_Bast";
   $MissionCycling::Stage8		= "";
   ```

   For a first try, change the map at `Stage0` to the new one: the server starts with that one. Afterwards put
   `DM_Terran_conquest` back there. With one map twice in the list, some of the others may never come.
5. Start the server and join it.

To take it out again, put back the copy of `Rocks4HServer.cs` that you made in step 2. Do not only delete lines: without the
file the new maps would hang the server, and some come back from the stock list that Rock's file loads first.

## Did it work?

The lines come when somebody joins. If everybody was on the server already when the map changed, they come when the first
vehicle drops in. For `DM_Impact` they should be these:

```
horsemenNavs: YellowBase at -736 768
horsemenNavs: RedBase at -239 -526
horsemenNavs: BlueBase at 143 944
horsemenNavs: PurpleBase at 1701 18
horsemenNavs: DM_Impact: 0 bases found, 4 made
horsemenNavs: 5 nav points round 482.5 209
```

| You see | It means |
|---|---|
| `4 bases found, 0 made` | the map has its own bases; nothing was changed |
| `RocksHorsemen.cs is not loaded` | the new line stands above Rock's, or his file is missing |
| `the bases stand in a ring` | the script found no two drop points far enough apart. The Horsemen drive about 480 m from the middle. That may be outside a small arena: choose places yourself |
| `0 bases found, 0 made` | a name in your list is misspelt: the names are `YellowBase`, `RedBase`, `BlueBase`, `PurpleBase` |
| `fewer than two bases` | the same, or you gave one place only. The Horsemen drive in a ring round the middle instead |
| `of 0 drop points` or `of 1 drop points` | the map may have more, but the script cannot tell them from other things. The Horsemen then circle one place: choose places yourself |
| `GetTeam: Object ... is not a vehicle or staticshape` | nothing is wrong: the script tells drop points without a name from other things that way |
| nothing at all, also after a vehicle has dropped in | Rock's own hooks do not run: the line in `DMstdLib.cs` is missing, or the map replaces his callbacks. Rock's notes explain how to mend such a map |

## Which places it takes

- **Bases that the map has already** always stay.
- **The map is in the list in `horsemenNavs.cs`:** the places written there. The three maps above are in it.
- **Any other map with two or more bases of its own:** nothing is added.
- **The rest:** up to four of the map's drop points, far apart and none in the middle. On maps made by players drop points
  often have no name. Then a building without a name can be taken for one: if a base stands in an odd place, choose the
  places yourself.

### Choosing the places yourself

Add one line for each base to the list in `horsemenNavs.cs`:

```
hmn_place("DM_My_Map", "YellowBase", -1200, 800);
hmn_place("DM_My_Map", "RedBase", 1300, 750);
hmn_place("DM_My_Map", "BlueBase", 1100, -900);
hmn_place("DM_My_Map", "PurpleBase", -1000, -1100);
```

- The first word is the map's file name without `.mis`.
- The two numbers are metres east and metres north of the map's zero point. Negative means west and south.
- The four names must stay as they are. The colours mean nothing here.
- Give at least two, better four, far apart. The Horsemen come down in the middle of them and drive a little over half
  the way out, so the ground between them counts too: no steep hills, no buildings.

If you have Python, `mis_tree.py` in the folder `tools` lists the drop points of a map: `python mis_tree.py --class SimDropPoint
DM_My_Map.mis`. The first two numbers after `pos` are the ones to write. Look on the map for hills, and for buildings between
the places.

## Maps to leave out

- **Cities, steep hills, mazes, small arenas and platforms in the sky.** Rock warns that computer drivers get lost in
  cities and behind hills, and stuck in buildings. This file does not change that.
- **Maps with computer vehicles of their own.** Rock's game counts each one destroyed as a Horseman.
- **Capture the flag and war maps.** Rock's game is for deathmatch.

For scripters: the head of `horsemenNavs.cs` says how it hooks into Rock's game and what it replaces.

## Credits

Four Horsemen, its idea, its scripts and its texts: Rock. The ring of places follows Rock's
`RocksMakePerimeterNavs()`. The maps named here are Dynamix's. The extra file is free to use and share, not to be sold.
