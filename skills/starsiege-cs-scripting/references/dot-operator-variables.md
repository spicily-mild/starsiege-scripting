# Dot-operator variables: the cases

**Home of:** every case of dot-operator variables: what may stand before the dot, how long one lasts, chains, the
function form. **Not here:** the rule in short (`SKILL.md`, section 1.3); `dataStore()` (`commands.md`). A tag covers
the sentence it ends.

## What it is

**A dot-operator variable is a variable that belongs to an object** (the M.I.B. Scripting Tutorial's name, chapter
10): `%vehicleId.variable`, `%player.variable`. Before the dot stands the object it belongs to (a player ID or a
vehicle ID), after it the variable. `%vehicleId.name = getHudName(%vehicleId);` gives the vehicle a variable of its
own; `%p.kills[%other]` indexes one [C].

- Every variable that holds the same vehicle ID names the same dot-operator variable: `%scanner.name` is
  `%vehicleId.name` for that vehicle [C].
- `%player.kills` and `%vehicleId.kills` are two different variables, because a player ID is not a vehicle ID [C].
  A player's dot-operator variables, its `dataStore()` keys and its vehicle's are separate stores [R, 1.004 and 1.000].
- **The entries of an array on a player ID cannot be listed, so keep a numbered list of the keys beside it:** Dull's
  `StatStdLib.cs` counts `%killer.killsVs[%edName]++;` by the opponent's name, and keeps the names in `%player.opp[1]`,
  `%player.opp[2]` ... with their number in `%player.opps`. At the mission's end it walks that list to tell each player
  his figures, then to empty every entry. Use one kind of key everywhere: his scan handler reads by the player number,
  which is another variable, so it always says 0 [C, read].
- No rule is set for the names after the dot; prefixing the ones a library hangs on a player ID or vehicle ID is a
  proposal (`SKILL.md` 1.2).

## How long it lasts

- **A player's last while the player is on the server, across a mission change too** (in multiplayer; in a campaign
  a dot-operator variable on the player ID is empty in the next mission, `script-kinds.md` [R, retail 1.000])
  [C; R, retail 1.000 server, 1.003r client]: its dot-operator variables and `dataStore()` keys are there in the next
  mission's `onMissionLoad()`, and `player::onAdd` does not run again. A player who leaves and joins again gets the
  same number with nothing stored under it from before [R, 1.003r, alone on the server]. So a map that counts per map
  sets its own back in `onMissionLoad()` (`patterns.md` 9).
- **A vehicle's last until the vehicle is deleted; a wreck keeps them** [R, 1.004, 1.003r and 1.000]. So
  `vehicle::onDestroyed()` reads the destroyed vehicle's: Com. Sentinal's NASHERC race maps (60 files) set
  `%vehicleId.name = getHUDName(%vehicleId);` in `vehicle::onAdd()` and print `%destroyed.name` there, Gen. Raven's C&D maps read `%destroyed.owner` and
  `%destroyed.hitamine` [C]; stock `CTFstdLib.cs` reads its `dataStore()` key there (`%color = dataRetrieve(%destroyed,
  "hasFlag");`) [S].
- **Each life starts empty:** each drop-in adds a new vehicle (`handlers.md`, `vehicle::onAdd`), and a new vehicle that
  takes a deleted wreck's id inherits none of the wreck's variables or keys [R, 1.004, 1.003r and 1.000]. A mark meant
  for one life goes on the vehicle ID; one meant for the player's whole stay goes on the player ID.
- Not run: whether a structure (a static shape) keeps its dot-operator variables once destroyed. A destroyed one stays
  on the map as rubble, and `isGroupDestroyed()` reads it True [R, retail 1.000].
- After a mission change the old vehicle's id may still read `isObject()` True with its variable and key; after a
  later drop it read True with both empty [R, retail 1.000 server, 1.003r client], read as the id given to another
  object (a reading). So a vehicle ID kept across a mission change may name another object.

## Reading one never set

**One never set reads empty on an object, a joined player's ID included,** and it is not `== false`: test `!%v.flag`
[R, 1.004, 1.003r and 1.000]. On an id that is no object the read prints `Could not locate object: <id>` and gives
`False` [R, the same three]. A joined player's number is an object (`isObject(2049)` True) with nothing of the game
behind its dot (`2049.name` is empty); on the server's 2048 `dataStore()` stores nothing [R, 1.004 and 1.000].

## What may stand before the dot

- **An id** (in a variable, or the bare literal `2049`), as above.
- **A bare name** reaches a Pilot block's fields (`SKILL.md`, section 8) and a vehicle just made by
  `newObject("Name", ...)` while it is still at the root, not once it is in MissionGroup [R, 1.004, 1.000 and
  1.003r]. Once the vehicle is in MissionGroup, a bare name it shares with a Pilot block reads the block (Rock's
  `Farmer.name` order) [R, the same three].
- **A quoted full path** reaches a vehicle in MissionGroup: `"MissionGroup/MyHerc".mark`, `getObjectId(path).mark`, or a
  variable holding the path [R, 1.004, 1.000 and 1.003r].

## Chains

**A chain (`%var1.var2.var3`) works when every level before a dot holds an object's id** [R, 1.004 and 1.000]:
`%a.next = %b; %a.next.mark = "x";` sets `%b.mark`. Three levels, `++`, `+=`, an array entry at the end
(`%a.next.slot[3] = 7;` sets `%b.slot[3]`) and a chain in `schedule()` text work the same. The stock scripts write and
read two levels: the campaign's `$imperial.hs1.leader = getObjectId(...);` then `order($imperial.hs1.leader, Attack,
...);`, the pads' `%trigger.special.pad = "";` (137 lines in 8 stock files, the same in 1.000 and 1.004) [S].

- A level that holds no object (text, an unset variable, the id of a deleted object, `2048` on a dedicated server)
  reads `False` and prints `Could not locate object: <its value>`, for a write as for a read; `%z = 0; %z.mark` reads
  empty with no console line [R, 1.004 and 1.000].
- A player number in the middle works: `%a.owner = %player; %a.owner.kills = 5;` sets the player's own
  `%player.kills`, and the vehicle's `%a.kills` stays empty [R, retail 1.000 server, 1.003r client, a joined player].
- A chain written before a dot-operator function passes it the inner value [R, 1.003r and 1.000].

## Written as a function

**`%var1.var2(args)` calls the script function `dot_op_var2(%var1, args)`** [R, 1.003r and 1.000]: any value may stand
before the dot (a variable, an array entry, a word, a number), passed as text. It works as a statement, in an
assignment, a condition, an argument, nested, and in `eval`/`schedule` text; with no `dot_op_var2` the console prints
`dot_op_var2: Unknown command.` and the value is `False`. {GotLag?}'s `GLUtil.cs` and Drake's `DUAL_newFunctions.cs`
use it [C].
