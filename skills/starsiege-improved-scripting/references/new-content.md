# New things to play with: extra vehicles, flyers, night vision, campaign additions

**This file is the home of** the content Starsiege Improved adds for hosts, map makers and modders: what switches it on,
who can join, what a script writes. **Not here:** how a vehicle is defined line by line (the data skill), how a script
spawns one (`spawning.md`), one player's settings (`player-settings.md`).

Contents: 1 Extra vehicles · 2 An extra weapon: the Finger of God · 3 Flyers flown by hand · 4 King of the Hill and
Swarm · 5 Night vision · 6 The campaign · 7 Map download, in work · 8 Not known

**No person has used any of this yet,** except that AI and test clients did in runs. Say so when you offer it. All of it is
off by default, except the campaign additions.

| Thing | Setting in the server file | Can stock players join? |
|---|---|---|
| extra vehicles | `$server::ExtraVehicles = true;` | **no** |
| the extra weapon | `$server::ExtraParts = true;` | yes |
| flyers flown by hand | `$server::AllowFlyers = true;` | yes |
| night vision | a line in the map | yes |

## 1. Extra vehicles

Run, build 51 on. On stock a new vehicle makes the list of vehicles longer, and then a player cannot join servers that
lack it. On Improved such vehicles stand in a list of their own, so their owner can still join every server.

**Step 1, on the server and on every player's machine:** a file `datExtra.cs` in the game folder. The game runs it by
itself after the stock data scripts:

```
// datExtra.cs
exec("datTank_mine.cs");
```

`datTank_mine.cs` starts with `newTank(120, "H");` (the id and the letter of its tech base) and defines the vehicle as for
any mod (the data skill). Its id is from 1 to 255 and one that stock does not
use. There is room for 32 vehicles. Restart the game after a change.

**Step 2, in the server file:**

```
$server::ExtraVehicles = true;

function setAllowedItems()
{
   exec("defaultVehicles.cs");
   allowVehicle(120, true);      // after the exec: that file begins by forbidding every vehicle
   // your other allow lines (weapons, components) stay here
}
```

The game calls `setAllowedItems()` before each map, so a line outside it is undone when your server file has that function
(the `.cs` skill, `script-kinds.md`, section 3).

120 stands for the id of your vehicle.

**Who can join:** only players who have Improved *and* the same `datExtra.cs` with its files. Everybody else, stock players
included, is turned away with a sentence that says why.

- The console prints how many extra vehicles there are, and a checksum. It must be the same on the server and on every
  player's machine.
- A line that would change a stock vehicle is refused with one console line.
- **On a server without them** the player's extra vehicles are hidden until he leaves. Joining a stock 1.004 server that way
  was run.
- They never appear in a campaign.
- A tank whose shape has no part `head0` gets a head that does not turn (built).
- A stock player cannot play a recording in which one appears.
- The file is for vehicles. Whether weapons or parts may stand in it is not known.

## 2. An extra weapon: the Finger of God

Run, build 52 on; nobody has seen or heard it. Dynamix wrote weapon 146 and switched it off. It calls a beam down from the
sky on the locked target.

```
$server::ExtraParts = true;      // in the server file; read once, when the server is made
allowWeapon(146, true);
```

- It is inside the program: players install nothing, and stock players can join. They are told of a stock part in its place.
- 30 seconds of lock, 1,000 m of range, one round, a fall of 5 seconds, 5,000 damage, a blast of 30 m. The caller is hurt
  too if he is near.
- **It falls on the place where the target stood at the call.** The target has to be something that moves.
- If a mod uses the id 146, the mod's weapon wins.
- Turrets never carry it, and it is never in a campaign.
- **A vehicle file saved with it has a second file beside it:** `Hunter.fvh.xtr` beside `Hunter.fvh`. Give both away
  together. The vehicle file itself holds the stock part, so every game can read it.

**A vehicle file with a weapon nobody defines** loads on Improved with that mount empty. Stock crashes on it (built).

## 3. Flyers flown by hand

Run, build 50 on.

```
$server::AllowFlyers = true;     // in the server file
```

Players can then pick a Banshee (9), a Knight's Banshee (110) or an Advocate (91) and steer it: the throttle climbs and
sinks, tilting moves it, letting go hovers. The Advocate has no weapon mounts.

- **Stock players can join and even fly one.** Their vehicle list does not show the flyers, and they have no levelling, no
  tilt limit and no default keys.
- The server adds a line about it to its game info.

**A map forbids one flyer** in `onMissionLoad()`; the map has the last word:

```
function onMissionLoad()
{
   // first the lines of the definition that is there already
   allowVehicle(91, false);      // no Advocate here
}
```

**A script takes a flyer from its pilot,** for a scene, and gives it back:

```
function my_takeOver(%v, %x, %y, %z)
{
   order(%v, Guard, %x, %y, %z);
   schedule("order(" @ %v @ ", Clear);", 20);        // 20 seconds later the player flies again
}
```

- On stock a flyer ignores `Clear`. `HoldPosition` and `ShutDown` end the order too.
- Older flyer maps that give `order(..., guard, 0)` at the spawn stay on autopilot until that order is cleared.
- **Flown by hand, a flyer goes 63 m a second at most,** also a faster one of a mod. Under a script's order it flies at its
  own speed: a mod's Banshee made for 200 m a second flew 199.9 so, and slowed to 63 when `Clear` gave it back (run).
- A straight landing hurts from 15 m a second on.
- With `$server::FactoryVehOnly` on, the three have standard loadouts too.
- The pilot's own settings: `player-settings.md`, section 5.

## 4. King of the Hill and Swarm

Two game types from Dynamix's beta of January 1999, repaired **in script alone** (run with test clients). So they are no
difference of Improved: they run on stock 1.004 servers too, and stock players can join. Whether their files come with the
game is not known. If you have `SSI_KOTHstdLib.cs`, a map of your own begins so:

```
$crownPoints = 1;         // for being crowned
$killPoints = 3;          // for killing the King
$taxPoints = 1;           // the King earns this many
$taxRate = 30;            //    every this many seconds
$executionPoints = 1;     // for each player the King kills
$gameEnd = 30;            // points to win
$kingDistance = 400;      // metres the King may go from the throne
$kingTimer = 30;          // seconds he has to come back
$KOTH::freeForAll = false;

exec("multiplayerStdLib.cs");
exec("SSI_KOTHstdLib.cs");

function onMissionStart()
{
   SSI_kothStart();       // cs_lint: ok, a function of SSI_KOTHstdLib.cs
}
```

- The map needs a trigger with the Script Class `Throne` at `MissionGroup\Castle\throne`.
- `$server::TeamPlay` is `false`. Never load `DMstdLib.cs` after the library.
- An `onMissionEnd()` of your own calls `SSI_kothEnd();`.
- Swarm is alike: `SSI_SWARMstdLib.cs`, `SSI_swarmStart()`, `SSI_swarmEnd()`, `$SWARM::freeForAll`, and a marker at
  `MissionGroup\center`. Every drop point lies within three quarters of `$itDistance` from it.

## 5. Night vision

Run, build 50 on, under OpenGL. `nightVision();` in the player's console turns it on and off: the world gets brighter and
green. On stock the command does nothing.

**In multiplayer the server has to allow it, player by player:**

```
function player::onAdd(%player)
{
   // first the lines of the definition that is there already, then:
   remoteEval(%player, NightVision, true);
}

function onMissionLoad()
{
   // first the lines of the definition that is there already, then:
   %count = playerManager::getPlayerCount();
   for (%i = 0; %i < %count; %i++)
      remoteEval(playerManager::getPlayerNum(%i), NightVision, true);
}
```

- Both functions belong into the map's own `.cs`, below its `exec` lines. The two together were not run as a whole.
- `false` takes the leave back. Send it before a direct `loadMission()`, if the next map shall be without it.
- A stock player gets one line, `remotenightVision: Unknown command.`, and plays on.
- It ends at death, with a new vehicle and at the mission's end.
- It is no protection against cheating.

A key for it: `player-settings.md`, section 5.

## 6. The campaign

**Additions to three missions,** on by default (run, build 50 on; nobody has played them through). Improved runs a piece of
script of its own right after `ha6.cs`, `training4.cs`, `ca4.cs` and `missionStdLib.cs`.

- **It runs only after exactly the stock file.** One changed letter stops it, so a changed copy of your own is left alone.
  The console says which: `mission add-on: ha6.cs` or `mission add-on skipped: ha6.cs is not the stock file`.
- If you change only the `.mis` and keep the stock script, it still runs.
- `$Campaign::addons = false;` in `autoexec.cs` gives the stock missions.

**Salvage** (run). Stock's `vehicle::salvage()` gives a component in place of a weapon when the planet already stocks that
weapon. The piece for `missionStdLib.cs` mends it. **A mission of your own mends stock 1.004 too:** copy the stock
`vehicle::salvage()` into the mission's script and change one word. After `if (weaponIsInPlanetInventory(%id))` stock has
`inventoryComponentAdjust(getPlanet(), %id, 1);`, and it has to be `inventoryWeaponAdjust(getPlanet(), %id, 1);`.

**A pilot with a past** (run, build 50 on). The squad page shows two fields of a `Pilot` block that stock reads and never
shows: `planetOfBirth = "Mars";` and, for a human, `occupation = "Miner";`. A changed file reaches only campaigns started
afterwards. `$Campaign::pilotFiles = false;` gives the stock page; `$Campaign::pilotFilesLog = true;` prints where each part
landed.

**News files** (run, build 52 on). `scanXWrite()` and `encyclopediaWrite()` may be called any number of times in one session;
on stock the second call ends the game. Each campaign shows its own news after a change from one to the other. For stock
players:

- write one file a session;
- give each campaign an entry at or before its beginning;
- never leave out one of the two texts of a block: that ends the write on both games.

## 7. Map download, in work

Off by default and not finished: do not build a public map on it. With `$server::MapDownload = true;` and
`$pref::Net::MapDownload = true;` on the player's side, the server sends a missing ground file (`.ted.vol`) to a player
with Improved. It ran on one PC only (build 51 on). Stock players still need the file. Its limits (size, rate, time) are
in `scripts/improved_names.csv`: search `MapDownload`.

What works for everybody today: use a stock ground, or give a changed ground file a new name.

**`loadMission()` typed with players joined** skips `onMissionEnd()` and leaves their old vehicles in the new map, on both
games. Use `missionEndConditionMet();`.

## 8. Not known

- What extra vehicles, the extra weapon and hand-flown flyers are like for a person.
- A real stock client on a server with extra parts.
- Whether flyers can be allowed in a game hosted from the menu. That screen has no box for it.
