---
name: starsiege-data-scripts
description: Read, explain or edit Starsiege (1999) data definition scripts (dat*.cs) - Hercs, tanks, flyers, drones, turrets, weapons, projectiles, engines, reactors, shields, sensors, armor and other components, formations - and what each column does in the game code. Use this whenever someone wants to mod or rebalance a Starsiege vehicle or weapon, add a new one, read datWeapon.cs / datProjectile.cs / datHerc_*.cs, or asks what a field like maxRVSlow, Passthru_Shield or chargeRate means, even if they just say "make the Apocalypse faster". Comes with dat_lint.py, which catches the shifted columns, duplicate ids and broken references that the game accepts silently. For mission and server scripts use starsiege-cs-scripting.
---

# Starsiege data scripts (`dat*.cs`)

**Home of:** what a line of a `dat*.cs` file defines (vehicles, weapons, projectiles, components, turrets, formations)
and how a vehicle id comes to exist. **Not here:** the language, mission and server scripts and what a script types for
a pilot (`starsiege-cs-scripting`); what an AI pilot then does (`starsiege-ai-pilots`).

Scope: the scripts that define vehicles, weapons and components in Starsiege retail 1.000–1.004; where the builds
differ, this skill states 1.004. They use the ordinary `.cs` language (syntax: `starsiege-cs-scripting`). Each line is
an engine command that fills one record, with positional arguments.

Evidence tags, in the order of trust: **[S]** the stock files; **[C]** community guides and mods, named; **[R, exe]** a
game run, with its exe version; **[E, exe]** read in the executable (the weakest: it explains, it never overrules the
others). A line with no tag in "Rules of the game" is a rule of the game, settled by players and modders who know it
well; it outranks every tag, and "also [R, ...]" beside it names further evidence. A tag on a heading, or on the
sentence that opens a list, covers what is under it; a line's own tag overrides it, and a sentence with a tag of its
own rests on that tag's evidence alone. Advice carries no tag. Only the
statements tagged [R] have been seen in the game. This is a description of behaviour, not original source code.

## Rules of the game

- A loose data file of the same name in the game folder overrides the one inside `scripts.vol` (also [R, 1.004]).
- The armor's `RCS_MOD` (`newArmor`) is added to the vehicle's `RCS`.
- Projectile 43 (the Disrupter's) stuns movement on a heavy hit; a working field stabilizer softens it.
- Projectile 42 (the Radiation Gun's) does extra damage to the pilot, which a working life support blocks.
- **The Shield Modulator (840) is what allows shield tracking, focus and rotation.** The shield meter shows what is
  fitted [R, 1.000 server, 1.003r client]: with no shield generator there is no meter (the weapon panel still
  lists `Shield Amplifier On`); with a generator (e.g. the Standard Shield Generator, 300) and no Modulator, the ring
  and `SHIELDS: 100%` only, with no focus line and no numbers, and the focus and rotation keys change nothing; with the
  Modulator, the focus line and the two numbers (`50 / 50`), which the keys shift and turn. Not run: a generator or
  Modulator destroyed in play. The keys (PgUp, Delete): `starsiege-cs-scripting`, `client-server.md` 4. By default
  only the Basilisks (5, 14), the Knight's Minotaur (11), the Goad (21), the Emancipator (30) and the Metagen Shepherd
  (37) carry a Modulator, and only the Shepherd (22) a Shield Capacitor (845) [S, `defaultMountables`]: a vehicle
  `newObject()` makes with any other stock id has neither. Most stock Hercs have two mounts that take
  either part, so both fit; the Cinematic Apocalypse has one, and no stock tank has any [S, `newMountPoint`].
- **The lightest computers, 800 and 805, cannot select the closest enemy (the T key) nor the next enemy (the Y key),
  and give no lead indicator.
  Every computer selects the target under the aim reticle.** Each heavier computer of a tech also gives a longer zoom
  distance. The columns, the HUD and the stock rows: Components, Computers.
- **A weapon with no target selected shoots straight ahead from its own mount; with a target selected, the shots
  converge at the target's distance at the moment they are fired.** A shot that misses goes on along its line (on an
  Olympian the upper mounts may hit the ground, the lower ones fly up). `weaponGeneral`'s third column, Converge, is
  `T` on every stock bullet, energy and beam weapon and `F` on every missile, mine and bomb [S]. Not known: what `F`
  changes (no script, comment or document says).
- **Gravity acts by projectile kind** (Dynamix's comments in `datProjectile.cs`) [S]: `newBullet`, `newMine` and
  `newBomb` projectiles fall; `newMissile` ("essentially unaffected by gravity"), `NewEnergy` and `NewBeam` go on along
  their line (also [R, 1.000 server, 1.003r client]). A bullet fired at a still, selected target 500 m away missed it,
  though 500 m is inside its range: the Autocannon 116 (bullet `ATC`, velocity 500, range 650) hit nothing where the
  Laser 101 (a beam) hit [R, 1.000 server, 1.003r client]. Not run: the distance below which such a bullet hits.
- **Mines fall on a shallow arc (under about 20 m), bounce off the ground and come to rest in front of the layer**, so
  a layer that drives forward sets off its own (also [R, 1.000]). The blast radius (`Blast R`) is the splash damage.
- **A held trigger fires once per reload time** (`weaponGeneral`'s first column; energy weapons at their recharge).
  Each shot uses one round where `weaponAmmo`'s fourth column, `roundsPerVolley`, is 1, as on most stock weapons; a
  firing spends `roundsPerVolley` rounds [E, retail 1.000]. Example: the Proximity 6 pack, weapon 134,
  `weaponGeneral(1.5, 0.0, F)` and `weaponAmmo(32, 6, 6, 1)`: one held press lays six mines, 1.5 s apart [S; R, 1.000].
- A vehicle spawns with its weapons' ammunition as `datWeapon.cs` gives it, and a reload fills it back to that.
- **A vehicle file's name means nothing:** `.fvh` (the default list) and `.veh` (the custom list) are one format, and
  the vehicle is whatever the file holds (also [R, 1.003r and 1.000]).

## How to work

1. **Get the right file.** The stock files live inside `scripts.vol`; a loose file of the same name in the game folder
   overrides it (above). Edit a copy of the stock file, not a file written from memory: the stock files carry a
   comment line of column names above each command [S], the best documentation there is. Keep them. To get a stock
   file out, the 1.003 patch ships Dynamix's command-line volume tools (its Mission Editor readme): `vtlist *.cs
   scripts.vol` lists the scripts in the volume, `extract` writes one out as a loose file, `vt` puts files into a
   volume [S]. The community's guides write it `extract scripts.vol datWeapon.cs`, run from a command prompt in the
   game folder [C].
2. **Change values, not shapes.** Every command takes a fixed number of positional arguments. A missing or extra value
   shifts every later column, and the game accepts it silently [E]. One case is not silent: a data-definition command
   (`newArmor`, `hercPos`, ...) called with no arguments at all ends a dedicated server and in most cases hangs a
   client [R, 1.000].
3. **Keep ids unique and in the family's range** (Dynamix's ranges: Components, below; the stock vehicle ids:
   `starsiege-cs-scripting`, `script-kinds.md` section 6). Saved games, vehicle files and network loadouts store these
   ids; a reused id replaces the earlier record [E].
4. **Check every edit:**

   ```
   python -I <this skill>/scripts/dat_lint.py datWeapon.cs datProjectile.cs datHerc_tr_apoc.cs
   ```

   It knows the argument count of every stock data command and every stock id. It reports a value too many or too few
   (a shifted column; values swapped within the right count are not caught), duplicate ids among the files given (give
   the stock file too, unless yours replaces it), weapons pointing at missing projectiles, default loadouts naming
   missing parts, damage parents that are not components of the vehicle, `newConfiguration` fractions that do not
   total 1, tags that no stock string table and no file given defines (give your own strings file in the same run),
   and syntax errors. A note, `N`, says that a default component is larger than its mount point, which leaves it out of
   the vehicle [E, 1.004; not run]. **It does not check the mount point's list of allowed types:** do that by hand
   (Checklist 2).
   On the retail files it reports what Dynamix shipped [S]: the misspelt damage parent `RighThigh` in eight Cybrid Herc
   files; configuration fractions that do not total 1 in `datFlyer_cy_advo.cs` and `datFlyer_cy_cons.cs`; the wing
   damage parents `Left_WingA`/`Right_WingA` in both Banshees; two default weapons on the one-hard-point
   `datTank_tr_supr.cs`; four turret tags (`IDTRT_H_DESERT_*`, `datTurret.cs`) that no string table defines. On the
   Shadow Army Mod's (Buzzbum) `datWeapon.cs`, given with the mod's own `Sim.Strings.cs` and `datProjectile.cs`, it
   reports weapon 157 defined twice [C]. Given alone, it also reports the tags of weapons 151–159 and their
   projectiles 51–59, which those two files define: give a mod's files together.
5. **Data edits are server-side; say what is and is not known.** Mark claims from code [E] apart from column names
   [S] and modders' explanations [C]. An edit changes balance for everyone on the server. A 1.004 client takes its
   vehicle data from the server (Server and clients, below), so an edit must run on the server. Example: the
   community's "no scap-pop" mod is one column, the shield capacitor's `selfDamage` set to 0:
   `newCapacitor ( 845 , ShieldCapacitor, 1500 , 25.00 , 0.0 );` in place of stock's `0.1` (`datintmounts.cs`).
   Changed on a client only, it has no effect on 1.004. Say which parts of a change no run has shown (a new vehicle id
   with 1.004 clients, an argument count beyond stock); a value changed in a named column needs no such note.

Field-by-field tables for every command are in `references/fields.md`; read the section for the record being edited.

## Load order [S]

`datLoad.cs` runs, in order: `datProjectile.cs`, `datWeapon.cs`, `datTurret.cs`, `datSensor.cs`, `datReactor.cs`,
`datShield.cs`, `datEngine.cs`, `datIntMounts.cs`, `datArmor.cs`, `datVehicle.cs`, `autoexec.cs`, `datFormation.cs`,
`datIRC.cs`. A weapon names its projectile by id and a vehicle names its default weapons and components by id, so the
order matters. `autoexec.cs` (the user's start-up file) runs `defaultPrefs.cs`, the saved `$pref::` values, when it is
there [S]; the whole start-up order: `starsiege-cs-scripting`, `script-kinds.md` section 7.

**A mod can hold several complete data sets behind one switch:** its loose `datLoad.cs` sets a `$global`
(`$YEAR = 2797;`) and execs one loader. The loader opens the mod's volumes once, then execs the load-order file of the
chosen set, which runs the whole order above with the mod's files in place of some stock ones (ShatteredStar's
`SSLoad.cs`, `SSLoad2797.cs`, `SSLoad4101.cs`) [C]. Server and clients need the same set.

`datVehicle.cs` defines helpers and then registers every vehicle: `buildHerc(id, techBase, "datHerc_xx.cs")`,
`buildTank(id, techBase, file)`, `buildFlyer(id, file)`, `buildDrone(id, file)` (the stock ids with each vehicle's
name and class: `starsiege-cs-scripting`, `script-kinds.md` section 6). `techBase` is `"H"` for every human vehicle,
Knights and Rebels included (`buildHerc( 33, "H", "datHerc_rb_oly.cs" );`), and `"C"` for every Cybrid one. Each
helper calls `newHerc(id, techBase)` (or `newTank`, `newFlyer(id)`, `newDrone(id)`) and then `exec`s the vehicle's own
file, whose commands apply to the vehicle just created. Drones are built on the tank record [E].

**A Herc id can also be defined while the game runs**, as `buildHerc` does it: `newHerc(id, "H"); exec(file);` with a
vehicle data file. `newObject` with that id then makes the Herc, for a new id (46) or a stock one (33)
[R, retail 1.000]. Not run: the same with `newTank`, `newFlyer` or `newDrone`. What a redefinition does
[R, retail 1.000]:
- A stock Herc id defined again: a Herc already in the game reads the new name but keeps its old speed (no other
  value was read); only Hercs made afterwards take the new speed. Exception: a `hercPos` whose `minPosVel` is above
  its `maxForPosVel` (3 and 2) held every Herc of the id still, the one made before too. With `minPosVel` 1 and
  `maxForPosVel` 2 the one made before kept the stock speed and the one made after crept at about 0.5 m/s.
- The new definition outlives a mission change in the same server process (a Herc 33 made in the next mission read
  the new name; only the name was read) [R, 1.004 and 1.000]. A server restart brings the stock data back.
- A new id and the clients: Server and clients, next.

## Server and clients

- **On 1.004 the server sends all vehicle data to each client**: "All vehicle data is now downloaded from the server"
  (the 1.004 readme) [S]. A change of values therefore goes into the server's files (How to work, 5).
- **The client must hold the same number of vehicle chassis as the server at the join.** One more or one fewer and the
  server refuses it: "CONNECTION REJECTED. CLIENT AND SERVER DISAGREE ON THE NUMBER OF VEHICLE CHASSES AVAIALABLE"
  (stock `gui.strings.cs`, `IDSTR_CN_ERR_BAD_NUM_VEHICLES`) [S; R, 1.000 server, 1.003r and 1.000 clients]. So a new
  vehicle id goes into every client's data files too. Beside it stand `..._BAD_NUM_WEAPONS` and
  `..._BAD_NUM_COMPONENTS`, the same refusal for weapons and components [S]; not run. A 1.004 server compares all three
  numbers too [E, 1.004; not run]. Every id, vehicle, weapon or component, is to match between server and client: a new
  one goes into every client's files. What an existing vehicle or component does, the server may change, and its clients
  get the change. A client may not add anything of its own: a server disallows that, as cheating. **When you replace a
  type by another, give every player the same files:** the join looks only at how many types there are, and a player with
  the old files would see the server's list of allowed types fall on the wrong ones [E, 1.004; not run]. A total
  conversion can keep the counts by reusing the stock ids: ShatteredStar's set 4101 defines exactly stock 1.004's 82
  vehicle ids and 53 weapon ids, with other vehicles and weapons behind them; his set 2797 leaves out weapons 10 and 11,
  so its weapon count differs [C, the ids counted; no join run].
- **A new id defined on both sides before the join works**: the client joined and drew the new Herc [R, retail 1.000
  server, 1.003r client]. There the server defined it at the top of the map's `.cs` (run at the map's load, before
  anyone joined) and the client ran the same two lines before `joinServer`. Defined on the server only, after a client
  had joined, the client stopped drawing while the server went on listing it as joined [R, retail 1.000 server, 1.003r
  and 1.000 clients]. The mods register a new id in their own data files on the server and every client (Adding or
  changing a vehicle, step 2) [C]. Not run: either way with 1.004 clients; `autoexec.cs` (which `datLoad.cs` runs right
  after `datVehicle.cs`) as the place for the definition; a map loaded later, with players already joined; the same
  count with other values on the client.
- **Older clients.** A 1.004 server that sets `$allowOldClients = true;` admits clients older than 1.004 again; what
  data they then use: not run. Before 1.004 a client's own edited data was a way to cheat: Dynamix's patch notes list
  fixes for "hacked vehicles" entering a server and artillery guns mounted on conventional vehicles (1.003), and for "a
  hack that allowed vehicles to turn faster than normal" (1.004) [S, the patch readmes]. On retail 1.000 a stock server
  kept both a client's own `hercRot` (a loose `datHerc_rb_oly.cs`) and a client's vehicle file with AntiGrav on both
  special mounts (5 t lighter), with no kick and no message [R, retail 1.000 server and client]. Not run on a 1.004
  server. A community server
  admin: a client without the server's data mod keeps its own limits [C].

## A vehicle file [S]

```
vehiclePilotable(true|false);                 // false: AI only (not in the player's list)
hercBase(IdentityTag, "ABBR", "shape.dts", Mass, MaxMass, RCS, TechLevel, CombatValue);
hercPos(maxPosAcc, minPosVel, maxForPosVel, maxRevPosVel);        // m/s; maxRevPosVel negative
hercRot(minRotVel, maxRVSlow, maxRVFast);                         // deg/s
hercAnim(toStandVel, toRunVel, toFastRunVel, toFastTurnVel);
hercCpit(offsetX, offsetY, offsetZ);                              // cockpit camera
hercColl(sphOffstX, sphOffstY, sphOffstZ, sphereRad);
hercAI("fire.ai", "targetPart.ai", "maneuver.ai", "retreat.ai");
hercFootprint(IDBMP_..._FOOTPRINT_3);                             // optional
newHardPoint(id, size, side, damageParent, x, y, z, xRotMin, xRotMax, zRotMin, zRotMax);
newMountPoint(id, size, damageParent, AllowedType, AllowedType, ...);
newComponent(id, type, parent, maxDamage, IdentityTag);
newConfiguration(containee, container, fraction);
defaultWeapons(weaponId per hard point ...);
defaultMountables(componentId per mount point ...);
```

Tanks use `tankBase`, `tankPos`, `tankRot` (a fourth value, `maxRVTurret`), `tankAnim` (tread animation coefficients),
`tankSound`, `tankCpit`, `tankColl`, `tankAI`, and optionally `tankSlide(coeff)` (1 = normal tank, 0 = hovercraft).
Flyers use `flyerBase`, `flyerPos` (`maxPosAcc, thrustMultiple, maxLiftVel, maxFallVel, maxFlyVel, fastLean`),
`flyerRot`, `flyerNav` (`maxLean, maxBank, taxiRange, shortRange, mediumRange`), `flyerCpit`, `flyerColl`, `flyerAI`,
`flyerExhaust`, `flyerSound`. Drones use the `drone…` forms plus `droneExplosion(alwaysFieryDeath, extraImpulse)` and
`genericDrone(n)`. Other optional lines: `vehicleArtillery(true)` (`hercAI`, below), `HardPointDamage(n)`,
`hardPointSpecial(id)` (Hard points, below), `translucentCockpit()`.

What the code does with these [E]:
- **Turning.** The turn limit is (`maxRVSlow` + |speed| / `maxForPosVel` × (`maxRVFast` − `maxRVSlow`)) × a per-vehicle
  factor from the engine and the mass. It runs from `maxRVSlow` at a standstill to `maxRVFast` at `hercPos`'s
  `maxForPosVel` (and on past it above that speed). The result, factor included, is never more than 100°/s, for Hercs,
  tanks and the AI alike (one expression at 21 places of retail 1.000). Every stock Herc has `maxRVSlow` larger than
  `maxRVFast`; the highest stock value, 90, is in `hercRot(6.00, 90.00, 60.00)` of the Seekers
  (`datHerc_cy_seek.cs`, `datHerc_mg_seek.cs`) and the Promethean (`datHerc_cy_prom.cs`) [S]. A mod value above 100
  (ATR 2.1's Seeker 150, Dynamix's Dec 1998 beta's Promethean 160) turns no faster than 100°/s. Turn speed depends on
  the acceleration value as well, so a lighter vehicle turns faster: the stock Olympian, `hercRot(6.00, 45.00, 18.50)`,
  turned in place at 75 deg/s, not the 45 the column's "deg/s" comment suggests, and at 99 deg/s, near the cap, with
  the three values doubled [R, retail 1.000; the Adjudicator about 60 deg/s].
- **Top speed and acceleration come from the engine component**, limited by the chassis. Dynamix's header in
  `datEngine.cs` [S]: "Vel_Rating/tons = percentage of chassis top speed (capped). Accel_Rating/tons = percentage of
  chassis max accleration (capped)." In the code, with m = 1/(100 × the vehicle's total mass in tons, as loaded):
  top speed = min(`maxForPosVel`, `maxForPosVel` × `Vel_Rating` × m) and acceleration = min(`maxPosAcc`, `maxPosAcc` ×
  `Accel_Rating` × m) [E, retail 1.000]. So an engine reaches the chassis's top speed when its `Vel_Rating` is at
  least 100 × the total mass. A destroyed engine halves top speed. Very high speeds make Hercs leave the ground over
  hills [C].
  An engine, like every component, weapon and projectile, is one record shared by id [S]. A change to engine 108
  reaches every vehicle fitted with it (the default engine of `datHerc_tr_apoc.cs` and of five other stock vehicle
  files, and any loadout a player fits it to); a projectile's `Damage` reaches every weapon and turret that fires it.
  The Apocalypse is five definitions (ids 1, 10, 40, 43, 50) with four different default engines (108, 109, 110, 113)
  [S]. To change one vehicle alone, change its own file (`hercPos`, its default loadout).
- **A flyer's speed reaches the players only up to 64 m/s in each direction.** Beyond it the sign turns over, and
  their game moves the flyer the wrong way [E, 1.004; not run]. Stock's own `flyerPos` rows pass it (fall 100, flight
  55 or 70) [S]; keep a new flyer's below 64. A flyer that comes down whole falls with 9.8 m/s2 up to its
  `maxFallVel`: 100 m/s for the Terran Dropship, from 600 m in about 11 s [E, 1.004; not run]; so by the same rule its
  fall can look wrong to the players. The columns are not a hard limit: a Banshee flown by the computer reached about
  165 m/s with 55 in its row, why is not known [R, a 1.004-based build].
- **Collision sphere.** `hercColl`, `tankColl` and `droneColl` store a centre offset and the radius (`sphereRad`). **No
  data command sets a flyer's collision radius, and no script can:** `flyerColl` takes the same four columns but stores
  the fourth as a settling distance. A flyer's radius keeps whatever was in memory when `datVehicle.cs` ran, once per
  server process, and the drop-point placement adds it to the height. So a player's flyer on a server can end the server
  at its first drop or be placed too high, depending on the process [E, retail 1.000 and 1.004 read alike, and a crash
  dump of a retail 1.000 server] (the runs: `starsiege-cs-scripting`, `script-kinds.md` section 6). The centre is also
  the point an AI's line of fire starts from and ends at, so moving it changes over which walls the AI shoots and is
  shot at [E, 1.004; not run] (`starsiege-ai-pilots`, section 5).
- **A tank's shape must have a part named `head0`,** the turning head, and the points its weapons sit on. With a `.dts`
  that lacks one the game reads memory that is not its own and can crash [E, 1.004; not run]: look before you give a
  tank a shape made for something else.
- **Skins** come from the tag (the abbreviation, `hercBase`'s second argument, `"BASL"`; `tankBase`, `flyerBase`,
  `droneBase` alike). A vehicle file's skin (`skins\basl_xxx.bmp`) replaces every texture of the shape whose bitmap name
  starts with the first 4 letters of the tag and `_` (`basl_*`, any case); the vehicle lab lists
  `skins\<whole tag>_*.bmp`. A skin name of 32 characters or more, one the game cannot find, or one on a shape with no such bitmap is
  refused with no message: the vehicle keeps its stock look, and a saved vehicle file keeps the name [E, retail 1.000
  and 1.004 read alike; the refusals not run; a skin that drew: `starsiege-cs-scripting`, `commands.md`, `loadObject`].
  With retail 1.000's data scripts 35 of the 82 vehicle definitions have no such bitmap, so no skin ever shows on them:
  all 19 drones; the flyers CY_CONS, CY_DROP, KN_DROP, TR_CARG, TR_CONV, TR_DRAC, TR_DROP, TR_ESCAPE; the Herc CY_PROM
  (its bitmap is `cy_PROM.BMP`); the tanks CY_ARTL, RB_ARTL, RB_PNCR, SS_BUS, HA_SUPER_PRED (tag `SPRED`), TR_NIKE,
  TR_SUPR (tag `TRUPSR`) (the `IDVEH_` names) [E, the same reading]. Jenetrix's SS Skin Mod gives 12 of these vehicles a
  tag that matches their bitmaps (e.g. `"PRED"` for `"SPRED"` in `datTank_superPred.cs`, `"SUPR"` for `TRUPSR` in
  `datTank_tr_supr.cs`, `"NIKE"`, `"BUS"`, `"OMNI"`); its first version keeps Dynamix's line as a comment above its own,
  and its readme lists 16 vehicles it makes skinnable [C]. An install with these short tags carries that mod, not
  Dynamix's files.
- **A skin given by hand** (Raven [M.I.B.]) [C]: open a map in the mission editor and drop in with your vehicle. Copy and
  paste it (Ctrl+C, Ctrl+V), select the copy, press F2, write a bitmap of the game into `skin` and press Apply. Note the
  copy's id, then type in the console `focusserver(); storeObject(<id>, "vehicles\\new_name.veh"); focusclient();`. Load
  the new vehicle once in the vehicle lab and save it again: without that the skin falls back when you join another
  server. A shape with no matching bitmap keeps its stock look (above).
- **Hard points** take weapons: sizes `S M L X`, sides `T B L R` (and `I` for internal); the X/Z rotation ranges stop a
  weapon firing into its own vehicle. When the damage parent is destroyed the weapon goes with it. Stock vehicles have
  at most 6 hard points [S]. **A weapon with an id below 100 fits only a hard point whose
  `hardPointSpecial(id)`, the line after its `newHardPoint`, names that id** (outside the campaign); a weapon with an id
  of 100 or more is checked by size alone, on such a hard point too [E, 1.004; not run]. Stock names the vehicle's own
  special weapon there [S]: the bombs 10 and 11 on the two Banshees' wing hard points, 1 (the Nike siege gun) on
  `datTank_tr_nike.cs`, 3 on the Disrupter tanks, the artillery guns 20 and 21 on the artillery tanks, the bus and the
  Super Predator. The Banshees and the Super Predator carry ordinary weapons by default on those same hard points (127
  and 113) [S]. Mods give their own weapons a mount the same way: the Dark Lord mod's `datTank_DL_char.cs` has
  `hardPointSpecial(6)` and carries weapon 6 by default, X ModSet 2's `DatTank_tr_snpk.cs` has `HardPointSpecial(9)` and
  weapon 9 [C].
- **The X, Y and Z of `newHardPoint` count from the part named `head0` in the model;** its fourth argument names only
  the part whose loss takes the weapon away. All stock vehicles with hard points have a `head0` [E, 1.004, and
  measured in the models; not run].
- **Mount points** list the component types they accept (`Engine, Reactor, Computer, Shield, Armor, Sensors, ECM,
  ThermalDiffuser, LaserTargeting, NanoRepair, Battery, Cloak, FieldStabilizer, ammoPack, LifeSupport, ShieldModulator,
  ShieldCapacitor, ShieldAmplifier, Capacitor, AgravGenerator, TurbineBoost, RocketBooster`); the game checks size and
  type when a component is mounted. A component that does not fit is left out with no message; a weapon that does not
  fit its hard point leaves a line in the console [E, 1.004; not run]. Give a vehicle 12 mount points at most: the game
  has room for no more [E, 1.004; not run]; stock's most is 8 [S].
  A vehicle needs at least an engine, a reactor and a computer to run [C]. A Herc's or tank's armor mount point has
  damage parent `none`; a flyer's has `FlyerBody` [S].
- **A drone** has only an engine and a reactor in stock, all 19 of them (id 94, `datDrone_cy_omni.cs`, armor too) [S].
  By the code a shield, jammer or thermal diffuser that the data file mounts should work on a drone as on a tank; the
  file needs a mount point that takes such a part. A weapon would not fire: a drone has no weapon update [E, 1.004;
  not run].
- **`newComponent` / `newConfiguration`** build the damage model. Internal systems (`Armor`, `LeftServos`,
  `RightServos`) have parent `none`; external parts (Pelvis, Head, legs, pods…) chain by parent.
  The servos work for Hercs and tanks only: a flyer's movement never reads them, its engine parts carry lift, pitch and
  roll [E, 1.004], and the stock Banshee's six servo lines are switched off with `#` (`datFlyer_tr_bans.cs`) [S].
  `newConfiguration(Armor, part, f)` gives that part the fraction `f` of the internal part's damage; the fractions for
  one containee should total 1. The stock comment `total internals = …` with `# 0.12`-style notes shows how external
  `max_dmg` values were set.
- **`defaultWeapons` / `defaultMountables`** give one id per hard point / mount point, in id order.
  A data file is a script, so it can roll a loadout: Orogogus's `MI_datHerc_cy_goad.cs` (Mercenaries, Inc. 0.0.6) picks
  each weapon and part by `randomInt()` against a table of odds and ends with `defaultWeapons(%weapon1, %weapon2);`. The
  roll happens when the file runs, there once per server session, so every vehicle of that id is alike until then [C;
  not run].
- **`hercAI`** names four Bayesian-network files: fire, target part, maneuver, retreat. **Leave the fourth name out and
  the vehicle's AI never retreats by itself** [E, 1.004; not run]: of the stock Hercs and tanks only the Prometheus is
  so (`datHerc_cy_prom.cs`, the name behind a `#`) [S]. Stock flyers pass an empty name, `flyerAI ( "" );` [S], and no
  file names make a flyer fight: the files are loaded, but only a Herc's or tank's update asks them whom to attack, when
  to fire and how to move [E, 1.004] (what a flyer then does: `starsiege-ai-pilots`, section 5). **A
  `vehicleArtillery(...)` line marks an artillery vehicle whatever its argument** (the argument is never read [E, retail
  1.000]): leave the line out for a vehicle that is not artillery. Stock writes `vehicleArtillery(true);` in
  `datTank_cy_artl.cs`, `datTank_rb_artl.cs` and `datTank_tr_nike.cs` [S]. What an artillery vehicle's AI does:
  `starsiege-ai-pilots`.
- **The `.ai` files are no text files.** Dynamix's editor for them is still in the game, and stock has no command for
  it; Starsiege Nova 0.5 has a button ("Bayesian Network Editor", once per session) [C]. Save into the game folder:
  saving elsewhere, opening it a second time and its Debug button end the game [E, 1.004]. A changed file in the game
  folder replaces the stock one after a restart, on the machine that runs the server; players need nothing [E, 1.004;
  not run].
- `TechLevel`, `CombatValue` and mass feed the server limits (`$server::TechLevelLimit`, …); the only enforcement
  found is in the vehicle customisation screen. `RCS` is the radar cross-section: higher is easier to detect. The
  armor's `RCS_MOD` adds to it (Rules of the game); of the six stock armors only 926 has one, -0.50 [S].
- **`MaxMass` is what the finished vehicle may weigh,** parts and weapons included. The vehicle lab refuses a heavier
  one (it rounds to one decimal, so 50.04 t passes a limit of 50), and the server asks again when the player drops in. A
  vehicle a script makes is not weighed [E, 1.004; not run].

## Weapons and projectiles [S]

```
newWeapon(id, "shape.dts", size, SoundTag, Damage, techBase, DescriptionTag);
weaponInfo1(ShortNameTag, LongNameTag, "small.bmp", "smallDisabled.bmp", "large.bmp", "largeDisabled.bmp");
weaponInfo2(TechLevel, CombatValue, Mass);
weaponMuzzle("muzzle.dts", "muzzleTranslucent.dts", faceCamera, flashR, flashG, flashB, flashRange);
weaponGeneral(reloadTime, lockTime, converge);
weaponShot(fireOffsetX, fireOffsetY, fireOffsetZ [, fireTime]);    // several lines = a burst
weaponEnergy(projectileId, chargeLimit, chargeRate);               // energy weapons
weaponAmmo(projectileId, maxAmmo, startAmmo, roundsPerVolley);     // ammunition weapons
```

- **`newWeapon`'s `Damage` is how much damage the weapon itself takes before it is destroyed**, not what it deals [C];
  damage dealt is in the projectile. The header of `datWeapon.cs` notes "damage is armor + structure" [S], without
  naming the column. `size` is the hard-point size it needs, `S M L X`; weapon 13, the turrets' Internal Sentry
  (`wc_pbw.dts`), has `I` (internal), a size no stock hard point has [S]. Tech base: `A` common, `H` human, `C` cybrid,
  `X` alien. The shape may be the bare word `internal` (no model; such weapons and bombs have no `weaponMuzzle` line).
- **`weaponGeneral`: `lockTime` is the seconds a tracking weapon needs to lock** (0 otherwise). Stock gives a lock time
  to every missile and bomb weapon and to the Arachnitron packs 131–133, whose projectile 31 is a `newMine` [S]. A
  lock needs a selected target (T, or the target under the reticle: Components, Computers). The Pilot Guide calls the
  lock shown "a TA (Target Acquisition) box around the targeting crosshairs", and of a missile fired with no lock says
  "your chance of scoring a hit is very low". The crosshair need not be on the selected target: it is enough that the
  target is "inside a missile launcher's firing arc" (Pilot Guide). With no lock "the missiles will not track the
  target" (Dynamix's `Herc Systems and Tactics`, Aug 1998) [S]. Not known: whether a lock under way survives the
  target being deselected. A lock forms with every computer, the lightest (800, 805) included. `converge`: Rules of
  the game.
- **Several `weaponShot` lines make a burst**; `fireTime` is the delay after the trigger. Two stock weapons fire a
  burst: 103, the Compression Laser (CLAS, 3 lines: 0, 0.2, 0.4 s), and 104, the Twin Laser (TLAS, 2 lines: 0, 0.3 s);
  every other stock weapon has 1 line [S]. Their recharge starts at the first shot of the burst. Their description texts
  give `Reload/Lock Time` 1.9 and 1.8, the reload of 1.5 plus the last line's `fireTime` (`IDSPEC_WEA_CLAS`,
  `IDSPEC_WEA_TLAS`, stock `Sim.Strings.cs`) [S].
- **The game keeps a weapon's first 3 lines:** each further one prints `no room for more shots on this weapon` and is
  left out; the rest of the weapon stays as written. **The first line's `fireTime` is not read:** that shot leaves at
  the trigger, so a delay belongs on the second and third line [both E, retail 1.000 and 1.004; not run]. By this
  reading the Shadow Army Mod's weapons 158 (`IDWEA_HRNT`) and 159 (`IDWEA_LILP`), 5 lines each with `roundsPerVolley` 5
  [C], fire three projectiles and spend five rounds, and the 15 and 30 s on the first line of the Dark Lord mod's
  weapons 1, 3 and 245 (`datWeaponDLord.cs`) [C] do nothing, though its author meant them to: the depot text of 245
  promises "Suicide Weapon, 30 Second Delay." (`Darklord.Strings.cs`) [C].
- **The offset columns** are X, Y and Z in Dynamix's column comment. X is 0 on every stock line, Y 1 to 3.3 on the
  weapons 101–150 and 11 to 18 on the big guns (1, 9, 12, 20, 21), Z 0 to 1.5 [S], so Y reads as the distance along the
  barrel and Z as the height (a reading). Community mods also give missile weapons two or three lines, mostly with
  `roundsPerVolley` equal to their number, and set tubes side by side with X: the Dark Lord mod's launcher 120 has
  `weaponShot(0.00, 2.00, 1.00);` `weaponShot(0.50, 1.00, 1.00, 0.33);` `weaponShot(-0.50, 1.00, 1.00, 0.66);` and
  `weaponAmmo(32, 60, 60, 3);` [C; not run].
  **The offsets may be hundreds of metres: the shot then starts there, not at the barrel.** The same mod makes its
  airstrikes so: the first line of weapon 133 is `weaponShot(20.00, 500.00, 500.0);`, about 500 m ahead and 500 m up, and
  weapon 3, "Rains Bolts from the Sky.", has the offsets 20, -50, 1000 [C; not run]. The offset turns
  with the weapon's mount, so the place moves with the aim [E, retail 1.000; not run].
- **More than three shots in a row:** the reload counts from the trigger, for an ammunition weapon too, and a firing
  takes all of `roundsPerVolley` at that moment; with fewer rounds left it still fires every line [E, retail 1.000; not
  run]. So three lines at 0, 0.2 and 0.4 s, a `reloadTime` of 0.6, `roundsPerVolley` 3 and the trigger held should give
  a shot about every 0.2 s (a proposal, in no script of the corpus, not run). A second weapon linked to the first cannot
  start later than it: its first line's `fireTime` is not read. Two weapons fire on one press only when linked:
  `starsiege-cs-scripting`, `commands.md` 4, "Fire".
- **`roundsPerVolley` is the rounds one firing spends** [E, retail 1.000] (Rules of the game, held trigger), not the
  number of `weaponShot` lines: the stock Autocannon 116 has one line and `weaponAmmo(16, 9000, 9000, 31)` [S].
- **An energy weapon's shot does the projectile's `Damage` × charge / `chargeLimit`, and spends the whole charge.**
  Once its reload time has passed it may fire from a charge of 0.25 units on (units, not a share of the limit), so a
  lower `chargeRate` makes weaker shots, not only slower ones. Charge is drawn from the vehicle's reactor pool [E,
  retail 1.000 and 1.004; not run].
- **For a new weapon copy a neighbouring weapon's numbers, not the notes in the file:** the stock numbers do not follow
  them. `// charge rate is 1/2 charge limit over reload time`: `chargeRate` × `reloadTime` / `chargeLimit` is 0.67 to
  1.00 for the energy weapons a player fits (101–113, 142, 150), and 0.5 only for weapons 6 and 8. `// reload time is
  half lock time`: it is 0.67 to 0.80 of it for the missile packs (124–133, 147), and half only for 2, 7, 10 and 11 [S,
  1.004, counted].
- **Weapon ids:** most stock weapons are 101–150; ids 1–4, 6–15, 20 and 21 are special or turret weapons (5 is
  commented out in the stock file): 1 Nike siege gun, 2 artillery missile launcher, 4 Electrohull, 10 laser-guided
  bomb, 11 Hades, 20/21 artillery guns. Electrohull exists twice: as weapon 4, an internal energy weapon fired
  automatically on collision, and as mountable 912 [S].
- **The two bombs, 10 LGB and 11 Hades, are used in no stock mission or multiplayer map and are only partly
  implemented:** both use the railgun's shape `wc_rail.dts`, and every planet's stock `hu_planet_init.cs` /
  `cy_planet_init.cs` sets them to 0 (`InventoryWeaponSet(mars, 10, 0);`: the campaign's inventories; a multiplayer
  server goes by `allowWeapon()`) [S]. Both are size `M`, `weaponGeneral(1.0, 2.0, F)` (a 2 s lock),
  `weaponAmmo(22, 5, 5, 1)` and `(23, 5, 5, 1)`, mass 1.00 and 3.00; projectiles 22 `LGB` and 23 `HAD` are `newBomb`
  lines of `datProjectile.cs` [S]. A player's Banshee can fire them: the count falls and no bomb is drawn, yet the
  drop hits the vehicle below [R, 1.000 server, 1.003r client; the runs: `starsiege-cs-scripting`, `script-kinds.md`
  section 6].
- **Weapon 146, the "FOG" (Finger of God), is commented out in stock `datWeapon.cs`.** Dynamix's note there says that
  its beam "will originate from the sky" [S], but nothing in the game does that: with the lines switched on it is an
  ordinary beam from the vehicle, with no weapon to be seen on it [E, 1.004; not run]. The Dark Lord mod's version of it,
  weapon 1, uses the offsets instead: 0, -1000, 2000 (The offset columns, above) [C; not run].
- **Both stock Banshees, 9 (`datFlyer_tr_bans.cs`) and 110 (`datFlyer_kn_bans.cs`), have no default computer** [S]: two
  `M` wing hard points, 0 with `hardPointSpecial( 10 )` and 1 with `hardPointSpecial( 11 )`;
  `defaultWeapons( 127, 127 )` (Sparrow Missile Pack 10 on both); `defaultMountables( 100, 200, 0, 926 )` (9: engine,
  reactor, no computer, armor, mounts 4 and 5 empty) and `( 101, 200, 0, 926, 811 )` (110). So both are refused as
  unpilotable until a vehicle file gives them a computer (Adding or changing a vehicle, step 4). The Advocate (91,
  `datFlyer_cy_advo.cs`) has no computer either, `defaultMountables( 102, 200, 0, 926, 0 )`, and no hard point: it
  cannot carry a weapon [S].
- **Give a Herc or tank you define a computer, one for AI too.** The computer's spoken warnings (low energy, a critical
  shield, a lost weapon, a destroyed reactor) look up its data, and by the code a vehicle without one can end the game
  there [E, 1.004; not run; memstar's list of repairs names it, C]. Stock's flyers and drones all come without one [S],
  so for simple traffic it is no must.
- **Mods:** Com. Sentinal's SentMod (v14, `datWeapon.cs`) redefines weapon 11 as a second LGB ("second LGB for mod
  purposes, replaces Hades": shape, sound and tags of 10, projectile 22) and gives both `weaponAmmo(22, 15, 15, 1)`
  [C]. The Shadow Army Mod's `datWeapon.cs` adds weapon 5 (the Seismic Probe, commented out in stock) and 151–159,
  and defines 157 twice (the second record replaces the first) [C]; retail has none of them [S]. To let vehicles mount
  the turret weapons, PlagueDog's `ExampleMod_TurretWeapons.cs` (for Starsiege Nova) copies the stock blocks 20, 21, 6–9
  and 13–15 unchanged, tags included, under the new ids 151–159, and leaves the originals to the turrets [C] (why the
  id matters: A vehicle file, Hard points). Seven of them are size `X`, 154 is `S`, and 157, a copy of 13, is `I`, which
  fits no stock hard point [C, S].

Projectiles are defined first, one command per kind: `newBullet`, `newMissile`, `NewEnergy`, `NewBeam`, `newMine`,
`newBomb`. Each starts with an abbreviation (never read [E, retail 1.000]) and the projectile id; the rest differs by
kind [S]. `newBullet` and `NewEnergy` go on with velocity, range, pseudo-mass, glow, `Damage`, blast radius;
`newMissile`, `newMine` and `newBomb` start with velocities and acceleration (`newBomb` with its terminal velocity
only); `NewBeam` with range and beam length. All carry `Damage`, the blast radius, the damage-type shares
(`Concussion_%`, `Elec_%`, `Therm_%`, `Spec_%`), `Passthru_Shield`, `Passthru_Armor`, `Effect_v_Shield`,
`Effect_v_Armor`, then shapes (bitmaps for `NewBeam`) and impact ids. `references/fields.md` has each kind's columns.

- **A `NewBeam` damages only the one object it hits:** its blast radius column is not used [E, 1.004; not run].
- **A weapon that repairs its target has a negative `Damage` in its projectile line.** The two in the script collection
  are `NewBeam`s with `Passthru_Shield` 1.00, so that the shield does not stop them: the Dark Lord mod's Heal Probe (-30,
  range 40 m, "Heals target in small increments.") and the Cure Laser, projectile 51 (-500 in the Shadow Army Mod) [C;
  not run]. Leave the weapon's own `Damage` in `newWeapon` positive: that is what the weapon itself withstands (above).
- **Every `newMissile` tracks** ("missiles are tracking", `datProjectile.cs`) [S]. Its `Track Type` letter says by
  what [S]: `H` thermal (Pit Viper 24, Shrike 28), `R` radar (Sparrow 25, Swarm 26, Minion 27, the artillery missile
  41, Aphid 47); the depot texts say it in words ("Missile tracking type: Thermal", `Sim.Strings.cs`). An ECM jammer
  can make a radar-guided missile in flight lose its target, a Thermal Diffuser a heat-seeker (Pilot Guide) [S].
  `JammingChance` is tried once a second: the chance at distance 0, falling with the square of the distance
  (`datIntMounts.cs`) [S]. It covers only the vehicle that carries it, not those beside it [E, 1.004]. Not known: whether
  a jammer keeps a lock from forming before the shot.
- **Mines and bombs are "potentially tracking"** (`datProjectile.cs`) [S]: the Arachnitron 31 ("Mines Seek Target",
  `Sim.Strings.cs`) has `Turn Rate` 2.00 and the LGB 22 0.25, the Proximity 32 and the Hades 23 0.00 [S]. So 0 reads
  as "does not track" (a reading of the rows; not run).
- **`newMine`'s ninth value, `Proximity`,** is by its name how near a target must come to set the mine off: 10 for the
  Proximity 32, 0 for the Arachnitron 31 [S]. The program measures such lengths up to 6 percent too long, so a 10 goes
  off somewhere between 9.4 and 10 m; sensor distances and impact speeds carry the same small error [E, 1.004; not
  run].
- Projectiles 42 and 43 have effects of their own (Rules of the game).

## Components [S] with effects from the code [E]

Dynamix's id ranges, from each file's header [S]: engines 100–199, reactors 200–299, shields 300–399, sensors 400–499,
the other components 800–925 (`datIntMounts.cs`), armors 926–950 (`datArmor.cs`).

| Command | Columns after the id | Stock ids |
|---|---|---|
| `newEngine` | `Vel_Rating, Accel_Rating, Accel@Max_V` | 100–115, 128–143 |
| `newReactor` | `Output, Battery, Meltdown` | 200–205, 225–230 |
| `newShield` | `chargeLimit, chargeRate, decay_time, constant` | 300–307, 326–333 |
| `newSensor` + two `sensorMode` lines (`a` active, `p` passive) | `Sweep_Time`; per mode: `base, range, shutdown, squat, stop, slow, fast, activ, camo, jam, shld, tjam` | 400, 401, 408–414, 426–434 |
| `newComputer` | type, `zoom, scanRange, leadIndicator, targetLabels, targetClosest, autoTarget` | 800–802, 805–807 (no 803, 804) |
| `newECM`, `newThermal` | type, `Rating, ChargeRate, JammingDistance, JammingChance` | 810–813, 820 |
| `newCloak` | `rating, dmg_amt_glitch, glitch_coef, dmg_amt_fail, fail_coef` | 830, 831 |
| `newModulator` | type, `FocusBoost` | 840 |
| `newCapacitor` | type, `capacity, chargeRate, selfDamage` | 845 Shield Capacitor (type `ShieldCapacitor`), 870 Energy Capacitor (type `Capacitor`) |
| `newAmplifier` | type, `multiplier` | 850 |
| `newBattery` | type, `Capacity` | 865 |
| `newBooster` | type, `boostRatio, energyCapacity, burnRate, chargeRate` | 880, 885 |
| `newRepair` | type, `Repair_Rate, Energy_Drain` | 890 |
| `newMountable(id, Type)` | none (the type: LaserTargeting, FieldStabilizer, LifeSupport, AgravGenerator, electroHull, ammoPack) | 860, 875, 900, 910, 912, 914 |
| `newArmor` | type, `Con_shrug, Elec_shrug, Thrm_shrug, Con_eff, Elec_eff, Thrm_eff, RCS_MOD, reAlloc_rate, regen_rate` | 926–931 |

Every component is followed by `xxxInfo1(ShortNameTag, LongNameTag, four bitmaps, DescriptionTag)` and
`xxxInfo2(TechLevel, TechBase, CombatValue, Mass, MountpointSize, Damage)`; armor's `armorInfo2` has density in place
of mass. `armorInfoSpecial(projectileId, shrug, effective)` gives an armor a special case against one projectile.
Their tags are in `sim.strings.cs`, in Dynamix's groups [S]: names by kind (components 301,000–301,099, reactors
302,000–302,099, sensors 302,100–302,199, shields 302,200–302,299, engines 302,300–302,399, internal mounts such as
`IDMNT_CMP_HUM1` 302,400–302,599); the description tags (`IDCSPEC_...`, and the weapons' `IDSPEC_WEA_...`) in the
"Internal Component Specification group", 303,000–303,500. A mod's own tags: Adding a new weapon, step 3. Adding a
component: Adding a new component.

### Computers (`newComputer`, `datintmounts.cs`)

Lines in bold without a tag are rules of the game (as in Rules of the game), not stock statements; a sentence with a
tag rests on that tag. Dynamix's comment over them [S]: `zoom` runs "0 to 1. If 0, no zoom. If 1, current level of
zoom."; `scanRange` is the "identify target range" in metres, the distance at which the scan key works (I,
`IDACTION_SCAN_TARGET`, stock `keyMaps\_defKeyboard.cs`). The other four (`leadIndicator, targetLabels,
targetClosest, autoTarget`) take true or false, "which enables or disables that feature. Or it can take a number
between 0 and 1, which specifies how damaged the computer can be and still support this feature. So true is
equivalent to 0.0 (feature works until the computer is destroyed) and false is equivalent to 2 (never works)." So a
number is the share of health the computer must keep for the feature: 0.5 keeps it until the computer is half
destroyed [E, 1.004, read for `targetLabels` and `autoTarget`; not run].

The stock rows [S], `zoom, scanRange, leadIndicator, targetLabels, targetClosest, autoTarget`, then `mountInfo2`'s
mass:

| Human | Cybrid | Row | Mass (human / cybrid) |
|---|---|---|---|
| 800 Basic | 805 Basic Systems Control | `0.7, 150, f, f, f, f` | 1.0 / 0.5 |
| 801 Improved | 806 Enhanced Systems Control | `1, 300, t, f, t, f` | 1.5 / 1.0 |
| 802 Advanced | 807 Advanced Systems Control | `1, 500, t, t, t, t` | 2.0 / 1.5 |

- **800 and 805 have no closest-enemy selection (T)** (`IDACTION_TARGET_CLOSEST_ENEMY`, stock
  `keyMaps\_defKeyboard.cs`; their `targetClosest` is f): a posted closest-enemy action from a vehicle with 805
  selected nothing [R, 1.000 server, 1.003r client]. **Nor the next enemy (Y)** (`IDACTION_TARGET_ADJ_ENEMY`, `y` and
  shift-`y` in `_defKeyboard.cs`). **Every computer still selects the target under the aim reticle**
  (`IDACTION_TARGET_SELECTED`, "Target Under Aim Reticle" in stock `action.strings.cs`): T and Y need 801/806 or
  better. Stock `keyMaps\_newKeyMap.cs` binds it to the right mouse button, with no value, beside the left button's
  fire: `bindAction(mouse0, break, button1, TO, IDACTION_TARGET_SELECTED);`,
  `bindAction(mouse0, make, button0, TO, IDACTION_FIRE, 1.000000);` (the Pilot Guide: "The right mouse button targets
  vehicles or buildings"; the left one fires).
- **The lead indicator is the target circle moved to where the player must fire for the projectile to hit**,
  allowing for the projectile's drop over the distance and for the target's speed against the projectile's, as long as
  the target keeps its speed and heading. 800 and 805 give none (`leadIndicator` f): with 800 the circle stays on a
  crossing target; with 801 it sits ahead of a crossing target for a bullet and on it for the Laser, a beam
  [R, 1.000 server, 1.003r client]. For a still target a bullet's circle stands above it, higher with distance and
  for the slower bullet (the Autocannon 116 and the Blast Cannon 119, `newBullet` rows `ATC` and `BC` of stock
  `datProjectile.cs`); the Laser's stays on it [R, same exes].
- **The target circle turns from a bright to a dull green once the target is past the weapon's range** (the Range
  column of its projectile) [R, same exes: three weapons, each over 25–1200 m; a switch to a shorter-ranged weapon at
  one distance: not run]. The range text, the yellow triangle and the brackets are drawn the same at every distance.
  The fixed crosshair takes the same two greens: bright while its centre is within about 12 px of the circle's centre,
  dull beyond (on a 2160-line screen, where the drawn ring's radius is about 21 px: the edge lies inside the ring)
  [R, same exes]. Not run: whether these sizes scale with the screen resolution.
- **Each heavier computer of a tech gives a longer zoom distance.** Not known: how the `zoom` value sets it (801 and
  802 both have 1).
- **`autoTarget` (t on 802 and 807): when the player's target is lost, his own machine selects the nearest enemy**, as
  long as the computer's health is above the column's value [E, 1.004; not run]. Their depot text promises it:
  "Advanced computer with Automatic Target Selection" (`Sim.Strings.cs`) [S]. No key switches it: the action
  `IDACTION_AUTOTARGET`, "Autotarget on/off" (`action.strings.cs`), has nothing behind it [E, 1.004].
- **`targetLabels` (t on 802 and 807) allows the labels over vehicles:** a triangle in the team's colour, with the
  vehicle's name. They are off at first; the pilot switches them on and off with `;`, or holds `'`
  (`IDACTION_TOGGLE_NAME_TAG`, `IDACTION_SET_NAME_TAG`, stock `keyMaps\_defKeyboard.cs`) [S]. The Pilot Guide calls this
  Label Mode, "at a range of 250 meters or less", and says it needs "at least an Advanced Computer Suite" [S]. In the
  code the triangle stands over every vehicle on the pilot's radar and only the name ends at 250 m [E, 1.004; not run].
  - To allow the labels with every computer, write `t` in this column of 800, 801, 805 and 806; to forbid them, `f` in
    802 and 807. The players still press the key. AI do not use it.
  - Write it in the server's `datintmounts.cs`: a 1.004 server sends the value to the players with the vehicle. A map
    script cannot change it: once the game has loaded its data files, a `newComputer` line for an id that exists is
    ignored [E, 1.004; not run].
- A computer's whole block, stock 800 (`datintmounts.cs`; the second argument is the word `Computer` in all six) [S]:

  ```
  newComputer(	800 ,	Computer,	0.7,	150 ,	f,	f,	f,	f	);
  mountInfo1 (	IDMNT_CMP_HUM1,	IDMNT_CMP_HUM1_L,	"hu_computerS_S.BMP",	"hu_computerS_SD.BMP",	"hu_computerS_L.BMP",	"hu_computerS_LD.BMP",	IDCSPEC_CMP_HUM1	);
  #	Tech Level	Tech Base	Combat Value	Mass	Mountpoint Size	Damage
  mountInfo2 (	1 ,	H ,	25 ,	1.0 ,	S ,	400	);
  ```

  The others follow the same pattern: `IDMNT_CMP_HUM2`/`3`, `IDMNT_CMP_CYB1`-`3`, bitmaps `hu_computerM_`,
  `hu_computerL_`, `cy_computerS_` ..., description `IDCSPEC_CMP_...`; combat value 25, 100, 150 (human), 75, 150, 200
  (cybrid); mass 1.0, 1.5, 2.0 (human), 0.5, 1.0, 1.5 (cybrid); damage 400, 450, 500; mount size `S` for all six, so any
  of them fits the smallest computer mount. A new computer is such a block with an unused id in 800–925 and tags of its own
  (above).

### Effects traced in the code

- **Reactor.** Supply each tick is the stored level plus `Output` × time × 0.5 × (1 + the reactor's share of health),
  so a wrecked reactor still gives half; when demand exceeds supply every consumer is cut by the same proportion.
  **While the supply falls short the vehicle's computer is off:** the HUD meters go dark, missiles do not lock, guided
  weapons fly unguided, and a shield still charging switches off [E, retail 1.000 and 1.004; not run]. So a mod whose
  HUD goes dark may be asking too much of the reactor. On an AI that shield stays off: `starsiege-ai-pilots`, section 8.
- **Shield Modulator:** shield tracking, focus and rotation need it (Rules of the game).
- **electroHull:** ramming damage dealt × up to 2.5 and collision damage taken × down to 0.5, scaled by its health.
  **ammoPack:** doubles every weapon's ammunition capacity. **LTADS:** lets the Spot action designate the current
  target for artillery out to 1500 m × its health.
- **Boosters** (turbine and rocket) force full throttle while engaged. The reactor goes on filling the store while it
  burns, so a full booster lasts `energyCapacity` / (`burnRate` - `chargeRate`) seconds: the stock turbine 20 / (8 - 4),
  about 5 s, not 2.5 [E, 1.004; not run]. It is less when the reactor is short of energy. By the same sum the stock
  rocket booster would last 130 / (15 - 5), 13 s: a calculation, the code was read for the turbine only. The depot
  texts fit: "a short high speed burst" (turbine), "for extended duration" (rocket) (`Sim.Strings.cs`) [S].
  A negative `boostRatio` is one mod's way to a brake: `newBooster( 880, RocketBooster, -1.5, 15, 15, 5 );`, named
  Retrorockets (`4101IntMounts.cs`, ShatteredStar, Mercurial, Stormtrooper and others) [C; not run].
- `newReactor`'s `Meltdown` is read as a whole number: stock's 386.25 counts as 386 [E, 1.004]. Not known: what it does
  in play.

## Adding a new weapon [C, checked against the stock files]

1. `datProjectile.cs`: add a projectile under its kind with an unused id from 1 to 63 (copy a similar line). The id
   goes to the clients in 6 bits [E, 1.004; not run]; stock's highest is 60 [S], and no mod of the script collection
   goes past 63 [C]. Starsiege Nova's own cap is 127 (`//Projectile ID cap is 127`, PlagueDog, `Nova_NetLib.cs`) [C]; for
   the stock game stay at 63.
2. `datWeapon.cs`: add a block with an id above every existing one, never below 100 (such a weapon fits no ordinary
   hard point: A vehicle file, Hard points); point `weaponEnergy` or `weaponAmmo` at the new projectile id.
3. Tags: `IDWEA_x` (short name), `IDWDESC_x` (long name) and `IDSPEC_WEA_x` (the depot text). Two ways [C]:
   - in a loose copy of the whole `sim.strings.cs` (the community guide's way): `IDWEA_x` and `IDWDESC_x` inside that
     weapon type's number range, `IDSPEC_WEA_x` at the end of the weapon specification group. Weapon tag ranges:
     energy 301201, quantum 301240, ballistic 301280, bombs 301320, missiles 301360, mines 301400, artillery 301440,
     special 301480, turret-only 301700, end 301999;
   - in a strings file of the mod's own, with new tag names and ids, run once before the data files that name them:
     ShatteredStar's Tarazedi mod (`datGSE.cs`) execs its `gse.Strings.cs` and `gsIM.Strings.cs` inside
     `if( $initGSEstrings != true ){ $initGSEstrings = true; ... }`, then its data files.
   A tag is defined once (Other data files).
4. Put the weapon on a vehicle (`defaultWeapons`) or allow it on the server, then run `dat_lint.py` over all the files
   together (your strings file included), so cross-file ids and tags are checked.

**When you take a weapon mod out, take its vehicle files out of `Vehicles\` too:** a file that names a weapon your data
files do not define crashes the game that loads it [E, 1.004; not run]. Two mods' notes warn of it too, for components
as well ("SS crashes when a vehicle is selected that has components not defined to the current version you are playing",
Ocean's Mod; Krystal Mod) [C]. So tell your players to delete such vehicles when they remove the mod, and, as Ocean's Mod
asks, to put the mod's name into the name of each.

The community guide's own worked example forgets to repoint `weaponEnergy` at its new projectile; check that link every
time.

## Adding a new component [C, checked against the stock files]

Many mods add components: engines, reactors, shields, sensors, computers, ECMs, armors and the rest (43 files of the
corpus define ids no stock file has). The steps:

1. **The block.** Copy a stock block of the same kind, the `newX` line with its `xxxInfo1` and `xxxInfo2` (Components),
   and give it an unused id. The mods put it in one of three places [C]:
   - a loose copy of the whole stock file with the new blocks added (Krystal Mod's and the oceans mod's
     `datIntMounts.cs`, `datArmor.cs`, `datReactor.cs`, `datShield.cs`);
   - a file of the mod's own, named in a loose `datLoad.cs` in place of the stock one (the Dark Lord mod, DLBeta 1.02:
     `datIntMountsDLord.cs`, `datShieldDLord.cs`, `datReactorDLord.cs`, `datArmorDLord.cs`);
   - a file of the mod's own that its loose `datLoad.cs` execs before the stock files (ShatteredStar's Tarazedi mod:
     `exec( "datGSE.cs" );` first, which execs `datComponentsTarazedi.cs`, armors, computers, ECMs, a battery, a
     booster, a repair and two sensors in one file).

   ```
   // Tarazedi Basic Processor
   newComputer( 941, Computer, 1, 800, t, f, t, t );
   mountInfo1( IDMNT_CMP_TZD1, IDMNT_CMP_TZD1_L, "huShieldGen3_S.BMP", "huShieldGen3_SD.BMP", "tzd_com1.BMP", "tzd_com1d.BMP", IDCSPEC_CMP_TZD1 );
   mountInfo2( 4, H, 400, 1.6, M, 800 );
   ```
   (`datComponentsTarazedi.cs`, ShatteredStar: a stock small bitmap, large bitmaps of its own.) The mods take ids next
   to the stock ones in Dynamix's ranges (the oceans mod's computers 803 and 804, Krystal Mod's shield 308) and
   outside them (Tarazedi's computers 941 and 942, the oceans mod's engines from 700) [C].
2. **Type and size decide where it fits.** The type word (`Computer`, `ECM`, `Battery`, ...) and `MountpointSize` in
   `xxxInfo2` are checked against each mount point's size and `AllowedType` list when the component is mounted (A
   vehicle file).
3. **Tags**, as for a weapon (Adding a new weapon, step 3): a loose copy of the whole `sim.strings.cs`, or a strings
   file of the mod's own run before the data files (Tarazedi's `gsIM.Strings.cs` from `datGSE.cs`; the Dark Lord mod's
   `darklord.strings.cs` from its loose `console.cs`).
4. **Use it:** put its id in a vehicle's `defaultMountables`, or let players pick it in the vehicle lab. A server whose
   `setAllowedItems()` allows all components (`allowComponent(all, TRUE);`) has nothing more to do; one that allows
   ids one by one adds `allowComponent(<id>, TRUE);` (`starsiege-cs-scripting`: where the `allow` calls go, in its
   server configs).
5. **Every client gets the same files** (Server and clients). Run `dat_lint.py` over all the files together, your
   strings file included.

## Adding or changing a vehicle [C]

1. Copy a similar `datHerc_*.cs` (or tank/flyer) file and edit it; `vehiclePilotable(true)` makes it playable.
2. Register it in `datVehicle.cs` with an unused id (the stock ids: `starsiege-cs-scripting`, `script-kinds.md` section
   6): `buildHerc(id, techBase, "datHerc_new.cs");`. **Take an id from 1 to 255:** a vehicle file keeps it in one byte.
   A vehicle that a campaign hands out (`inventoryVehicleAdjust()`, `inventoryVehicleSet()`) needs an id below 64: the
   campaign's table has 64 places, and a higher id writes over other memory [E, 1.004; not run]. Stock's highest there
   is 52 [S]. Define the `hercBase` identity tag (`IDVEH_...`) in a `*.strings.cs` file (Checklist 4). The new id goes
   into every client's data files too: a client with one vehicle chassis more or fewer than the server is refused at the
   join (Server and clients) [S; R, 1.000 server, 1.003r and 1.000 clients].
3. For the mission editor's object menu, add it to `registerObjects.cs`.
4. Allow it with `allowVehicle(id, true)` in `defaultVehicles.cs` or the server config. A client cannot enable a
   vehicle the server disallows.
   **Defining and allowing an id does not put it in the vehicle lab's STANDARD list** [R, retail 1.000 client
   hosting]: that list is the `.fvh` files in `Vehicles\`. The mods ship a `.fvh` holding the new vehicle for that
   folder (modherc.txt: "If you use the fvh it will be in your default vehicle directory"; Shadow Army Mod,
   advanced_flyers, SS_Skin_Mod_V2, Krystal Mod) [C]. A script can write one: `storeObject(%v, "vehicles\\<name>
   [ID-47].fvh")` on a vehicle just made with `newObject` in the hosted map's `onMissionLoad()`, not placed (path from
   the game folder, spaces and `[` `]` kept) puts the file in `Vehicles\`. STANDARD lists it the next time the
   vehicle lab opens, under the file's name without `.fvh` (`<name> [ID-47]`), not the vehicle's, as the stock entries
   are named [R, retail 1.000 client hosting]. Nova's library (`Nova_LibExt.cs`) does the same for each new id into a
   folder of its own and points the list there with `setVehicleDir()`, which is not a retail command (the `.cs` skill's
   command list has no such name; Nova's library needs Memstar) [C]. On a client joined to a server the list comes from
   the client's own `Vehicles\`, not the server's [R, retail 1.000 server and client]. Not run: whether the entry drops
   as the new id, and whether the server accepts it from a client's `.fvh` it does not have.
   **A vehicle file without a reactor, an engine or a computer is refused in the wait room** ("This vehicle is
   unpilotable because it does not have a computer.", stock `gui.strings.cs`) [S; R, 1.000, a Banshee]; the missing
   part is filled by any component of that type that fits the mount point (Mount points, above). A player in a Flyer:
   `starsiege-cs-scripting`, `script-kinds.md` section 6.
5. A depot entry is a vehicle file (one format, whatever its name: Rules of the game). `storeObject(vehicle,
   "file.veh")` writes one from a live vehicle and `loadObject(name, "file")` loads one [C; R, 1.003r and 1.000]; the
   mission editor's "save macros" output renamed to `.fvh` is another community route [C]. A loadout a player sends to
   a multiplayer server goes with an 8-bit length, so the vehicle record must compress to 255 bytes or less (the file's
   size less its 8-byte header) [E, retail 1.000].

## Other data files [S]

- `datFormation.cs`: `newFormation(name, x,y,z, x,y,z, …)`, one offset per slot (`Att0`…`Att8`, `Delta`, `Pickup`,
  `SingleFile`).
- `datPilot*.cs` and mission scripts: `Pilot name { id = …; skill = …; … };` AI pilot records; the comment block that
  opens `datPilot_hu.cs` and `datPilot_cy.cs` lists every field with its type and unit [S]. What each field makes the AI
  do, and Dynamix's default pilots: `starsiege-ai-pilots`; which ids are safe for a pilot of your own (28 or more):
  `starsiege-cs-scripting`, section 8.
- `datTurret.cs`: `newTurret(id)`, `turretBase(...)`, `turretAI(...)`, `newHardPointExt(...)`, grouped in functions
  (`humanLaser()`, `humanMissile()` …). `turretBase` takes 10 arguments. The stock comment names 9 (`Identity_Tag,
  Shape, Hulk, RadarXsection, activateDist, turretVel, checkFreq, teamId, numHardpts`); the game's own usage text,
  printed for a wrong call, names the 10th `reArmable` ("turretBase: idTag shapeName hulkName xSection activeDistance
  turretVelocity checkFrequency teamIndex reArmable", a string in the 1.000 and 1.004 exes [E]; the community's "SS
  function.doc" lists it so [C]). Stock gives it 1 on the 13 missile turrets and on turrets 32–35, which sit under the
  comment "respawning turrets" and are turrets 27, 1, 10 and 26 again with only this argument changed from 0; 0 on the
  other 17 [S]. With 1, a turret whose weapons are all empty folds and has them back after an interval; with 0 it shuts
  down [E, 1.004; not run]. **`xSection`, `activeDistance`, `turretVelocity` and `checkFrequency` are stored and never
  read, so changing them changes nothing** [E, 1.004; not run]; all 34 stock lines have the same four values there
  (1.0, 500.0, 1.0, 0.2) [S]. A turret starts with a reach of 200 m and a check every 0.2 s, and one placed in the
  mission editor takes its reach from there [E, 1.004] ("Activation distance", `itag.strings.cs` [S]).
- `sound.cs`: `sfxAdd2DProfile`, `sfxAdd3DProfile`, `sfxAddPair(id, profileId, "file.wav")`. Six stock pairs name a file
  that 1.004 does not have [S]: `repair_complete.wav` and `cy_repair_complete.wav` (they ship as `repairs_complete.wav`
  and `cy_repairs_complete.wav`), `hercsmall.wav`, `hercmed.wav` and `hercbig.wav` (they ship as `herc_small.wav`,
  `herc_med.wav`, `herc_big.wav`), and `cy_yel_flag_sur.wav` (only the human `yel_flag_sur.wav` ships).
- `*.strings.cs`: tag definitions, `IDNAME = number, "text";`. **A tag is defined once** (a second definition of its id
  is refused, the first text stays). To change a stock name or description, use a loose edited copy of the whole
  `sim.strings.cs` in the game folder, read at start-up; for a mod's own text, new tags and ids in a file of its own
  (Adding a new weapon, step 3; `starsiege-cs-scripting`, section 1.2). **Translating:** leave the `IDSTR_PLANET_*`
  texts in `gui.strings.cs` as they are, because scripts use them as fixed words; the planet names to translate are
  `IDSTR_ADN_PLANET_*` in `addendum.strings.cs` [S, Dynamix's comment].
- `defaultVehicles.cs`, `registerObjects.cs`: the vehicle list and the mission editor's object menu
  (`ME::RegisterObject(category, text, ME::CreateObject, name, Class, args...);`; `ME::RegisterObject(category,
  $separator);` draws a line between entries) [S, 1.004]. `winMissionEditor.cs` still has the older form,
  `MissionRegObject(...)` [S]. **To add your own shapes or vehicles to the menu,** add such lines to a copy of
  `registerObjects.cs` and put it loose in the game folder:
  `ME::RegisterObject( "Special Vehicles", "Rebel Bike", ME::CreateObject, Tank, Tank, 138 );` (Buzzbum's map mod; 138 is
  a vehicle id) [C]. A category name that is not there yet becomes a new category. Give each entry of a category its own
  text: of two with the same text both run the later one [S, `editor.cs`, read; not run].

## Checklist for an edit

1. Same number of arguments as the stock line; column comment kept above it.
2. Ids unique; projectile ids used by weapons exist (a missing one can end the game [E, 1.004; not run]); component ids
   in `defaultMountables` exist and fit the mount point's size and type list; one default weapon per hard point at most.
3. Damage parents and `newConfiguration` names are components of the same file; fractions per containee still total 1.
4. Tags used (`IDVEH_…`, `IDWEA_…`, a component's `IDMNT_…` and `IDCSPEC_…`) are defined in a `*.strings.cs` file.
5. `dat_lint.py` is clean on all edited files together, or each finding is explained.
6. Say which parts of the change no run has shown (How to work, 5).
