# Vehicles by period: the war goes on from map to map

On the first map of the evening there are only the vehicles and weapons of the war's beginning. The next map brings the
Knights, the one after that the Cybrids, and the last one everything.

**Not yet played in the game; tried in a simulation of the script.** Try it on a server of your own first.

The idea is from the server of Dynamix's *Red Baron 3-D*, whose aircraft change with the days of the war. Nothing of that
game's files is used here.

## What the players see

One line in the chat on each map, for example:

> Period 2 of 4: Mars, 2829. The Knights land. New: Knights' vehicles, Disrupter tank, plasma cannon, Medusa shield. To
> see them in your vehicle list, leave the server and join again.

The four periods:

| Period | New in it |
|---|---|
| 1. Mars, 2828: rebels against the Imperial Police | the rebels' vehicles, the plain Terran ones but the Disrupter, Harabec's Predator; human weapons and parts |
| 2. Mars, 2829: the Knights land | the eight Knights' vehicles, the Disrupter, plasma cannon, Medusa shield, Electrohull |
| 3. Luna, late 2829: the Cybrids attack | the seven Cybrid vehicles, all Cybrid weapons and parts |
| 4. Pluto, 2832: the last battle | Metagen and Platinum Guard vehicles, Quantum Gun, MFAC, SMART Gun, Quicksilver armor, NanoRepair, Agrav Generator, the largest human engine |

What has come stays. After the fourth period the first one begins again. Every vehicle you may take can carry what it
has from the factory.

**The periods are ours, not the game's.** They follow the dates in the game's encyclopedia, what the human campaign hands
out after its missions, and the tech levels in the data files.

## Who can play

- Alone, with two people or with sixteen; deathmatch, teams or capture the flag. Players need no files.
- The server must be **version 1.004**. Retail 1.000 does not have the step that changes the list before each map (see
  "Retail 1.000" below).
- Computer vehicles are not touched: they keep their vehicle and weapons in every period.
- For a game "Cybrids against humans" it does not fit: in the first two periods there is no Cybrid vehicle.

## When a vehicle is not allowed any more

This happens when the war begins again. The game does all of it; the script only tells the player.

| What is not allowed | What happens |
|---|---|
| the vehicle | at JOIN GAME a box says "Your Vehicle Type is not allowed on this server". The player picks another one and joins. (Read in the game's program, not seen in a run) |
| a weapon or part it carries | the vehicle comes in with it and may use it (seen on a 1.000 server). The player reads once a map that he carries things of another period, and is asked to change them. Nothing is taken from him |

**New vehicles are not in your list?** A player gets the list of allowed things when he joins the server. Who stays while
the map changes keeps the old list. Leave the server and join again, and it is up to date. (Read in the program too.)

So this is a rule among friends, not a lock: a banned weapon on an old vehicle still shoots.

## The files

| File | What it is | Goes into |
|---|---|---|
| `periodsLib.cs` | the periods and the script; always needed | `multiplayer` |
| `Server_Periods.cs` | example for a dedicated server (a server on its own): four stock maps, one for each period | the game folder |
| `DM_Periods.cs` | example map for a game of your own (Create Game), or for one map among others on a dedicated server | `multiplayer` |

## On a dedicated server

1. Copy `periodsLib.cs` into the folder `multiplayer`.
2. Copy `Server_Periods.cs` into the game folder, beside `Server_DM_ALL.cs`.
3. Start it as you start every server file: `Starsiege.exe -s Server_Periods.cs`
4. Join. Within half a minute you read "Period 1 of 4". The window of the server says it too, at each map.

**With other maps:** the server files lie in the game's main folder, where `Starsiege.exe` is. Make a copy of the one that
fits, for example `Server_DM_ALL.cs`, under a new name, and open the copy in Notepad. See that `$server::TechLevelLimit`,
`$server::MassLimit` and `$server::CombatValueLimit` are 0: change them where they stand. Then write as the **last line**
of the copy:

```
exec("periodsLib.cs");
```

If the number of your maps is a multiple of four, each map always has the same period.

**The periods on one map only:** make the map first (steps 1 and 2 of the next section). Make the copy of the server file
in the same way, but leave that last line out. Write `DM_Periods` into the list of maps in place of another one, for
example `$MissionCycling::Stage3 = "DM_Periods";`. Each time its turn comes, the war is one period further. All other maps
allow what the game's own `Server_DM_ALL.cs` allows. So do not do this with a server file that forbids something itself,
such as `Server_TDM.cs`: after `DM_Periods` its list is lost until the server is started again. It needs version 1.004.

**To undo it,** start the server with your old server file. No map and no stock file was changed.

`Server_Periods.cs` is not in the public list of servers. Take out the two lines under "Not in the public list" when it
shall be.

## In a game of your own (Create Game)

1. Copy `periodsLib.cs` and `DM_Periods.cs` into `multiplayer`.
2. In `multiplayer`, make a copy of `DM_Avalanche.mis` and name it `DM_Periods.mis`. Change nothing in it, and copy no
   other file.
3. Go to the main menu, choose Multiplayer again, and pick `DM_Periods`, with a time limit of 20 minutes.

When the time is up the map is loaded again, one period further. What you chose for vehicles and weapons on the screen
does not count: the period decides.

**If you leave the game and create it again,** the war goes on where it was. To begin with period 1, close Starsiege and
start it anew.

**Another map or a campaign afterwards:** in such a game the periods are for `DM_Periods` only. When you next load
another map, the script allows everything again that the game's own `Server_DM_ALL.cs` allows. It does so once, and in
that one game what you switched off for vehicles and weapons on the Create Game screen does not count. Retail 1.000 has
no such step: there start the game anew first.

**To undo it,** delete the three files and start the game anew.

## Settings

Write them **below** the line `exec("periodsLib.cs");`.

| Setting | At first | What it does |
|---|---|---|
| `$prd_maps` | 1 | maps in each period |
| `$prd_again` | true | after the last period: `true`, the first one again; `false`, the last one stays |
| `$prd_map` | the map that loads the file | the map the periods are for. When the server file has the `exec` line, every map has them and this counts for nothing |

To jump: `$prd_loads` counts the maps so far. In the window of the server, `$prd_loads = 2;` makes the next map the third
one (period 3, when `$prd_maps` is 1).

## Periods of your own

Below the `exec` line write `prd_clear();` and then your list:

```
prd_clear();

prd_period("Day one.", "Talon and Goad, lasers and autocannons.");
prd_vehicles(4, 21);
prd_weapons(101, 102, 116, 117);
prd_parts(101, 202, 801, 300, 926, 410, 850, 810);
prd_parts(132, 227, 806, 328, 929, 432, 812, 840);

prd_period("Day two.", "The Apocalypse.");
prd_vehicles(1);
prd_weapons(105);
prd_parts(108, 304, 928, 400, 820);
```

- `prd_clear();` comes first. Without it your periods are put behind the four of the file.
- `prd_period("where and when", "what is new")` opens a period. Players read both texts, so keep them short.
- The three lines below it take up to ten numbers each, and you may write as many lines as you need.
- What you write once stays in all later periods.
- Give each vehicle the weapons and parts it has from the factory. The numbers stand in stock `defaultVehicles.cs`
  (vehicles) and `Server_TDM.cs` (weapons and parts).

## In a map of your own, and beside other scripts

- When the server file has the `exec` line, your map needs nothing, and it is better without an `exec` line of its own:
  a second one brings back the four periods and the settings of the file. For Create Game it needs the `exec` line,
  below those of the stock libraries, and under it `if ($prd_map == "") $prd_map = "DM_MyMap";` with your map's file
  name, spelled exactly. Without that second line another map can get the periods, if you pick yours first and then
  change your mind. To stand in the list of a dedicated server whose file does not have the line, it also needs the two
  lines with `setAllowedItems();` from `DM_Periods.cs`, and `prd_onMissionStart();` as the last line of its
  `onMissionStart()`. `$prd_info` holds the period and what is new, for your `setGameInfo()`: see `DM_Periods.cs`.
- It adds nothing to `player::onAdd()`, `vehicle::onAdd()` or `vehicle::onDestroyed()`, so it stands beside any game
  library here. With `addonsServer.cs` write both lines at the end of the server file.
- An `allowVehicle()`, `allowWeapon()` or `allowComponent()` line in a map runs later and wins, on that map only.
- Two maps with the periods in one evening share the count: `$prd_loads` goes on.
- A map with a function `setAllowedItems()` of its own ends the periods until the server is started again.

**Retail 1.000** has no call of `setAllowedItems()` before a map, so on stock maps nothing changes and nobody reads
anything. A map of your own can call it, as `DM_Periods.cs` does; what it has forbidden then stays forbidden on the
maps after it, so let it be the only map of its server. One thing differs there: the hidden "cheat" vehicles stay
allowed.

## What is not known

- Whether a player who stays sees the line when his computer is slow to load the map. It comes 20 to 30 seconds after the
  change. With the periods on one map only, it comes about ten seconds after the first player has dropped in.
- Whether the box and the old list are as we read them. If players find new vehicles without joining again, the better.
- Whether the first period is fun for long. If not, make the maps shorter
  (`$server::TimeLimit`).
- When a hosted game is over, the script looks for players for about a minute more and then stops. Whether the console
  prints a line then is not known.

## Credits

The idea: Dynamix's Red Baron 3-D. The step before each map, the lists and the dates: Dynamix (`stdlib.cs`,
`defaultVehicles.cs`, `Server_TDM.cs`, `missionStdLib.cs`, the campaign's `encyclopedia.cs`). The map under `DM_Periods`
is by Chupie Doll & Youth in Asia. Free to use and share, not to be sold.
