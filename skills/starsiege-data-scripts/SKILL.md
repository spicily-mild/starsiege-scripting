---
name: starsiege-data-scripts
description: Read, explain or edit Starsiege (1999) data definition scripts (dat*.cs) - Hercs, tanks, flyers, drones, turrets, weapons, projectiles, engines, reactors, shields, sensors, armor and other components, formations - and what each column does in the game code. Use this whenever someone wants to mod or rebalance a Starsiege vehicle or weapon, add a new one, read datWeapon.cs / datProjectile.cs / datHerc_*.cs, or asks what a field like maxRVSlow, Passthru_Shield or chargeRate means, even if they just say "make the Apocalypse faster". Comes with dat_lint.py, which catches the shifted columns, duplicate ids and broken references that the game accepts silently. For mission and server scripts use starsiege-cs-scripting.
---

# Starsiege data scripts (`dat*.cs`)

**Home of:** what a line of a `dat*.cs` file defines (vehicles, weapons, projectiles, components, turrets, formations)
and how a vehicle id comes to exist. **Not here:** the language, mission and server scripts and what a script types for
a pilot (`starsiege-cs-scripting`); what an AI pilot then does (`starsiege-ai-pilots`).

Scope: the scripts that define vehicles, weapons and components in Starsiege retail 1.000–1.004.
They use the ordinary `.cs` language (see `starsiege-cs-scripting` for syntax); each line is an
engine command that fills one record, with positional arguments. Evidence tags, in the order of trust: **[S]** seen in
the stock files, **[C]** from community modding guides only, **[R]** seen in a game run (with its exe version),
**[E]** read from the executable (the weakest: it explains, it never overrules the others). A tag on a heading, or on
the sentence that opens a list, covers what is under it; a line's own tag overrides it. The rules in the next section
carry no tag: they are settled knowledge of the game, from players and modders who know it well, and outrank every tag.
Advice carries none either. Only the statements tagged [R] have been seen in the game, and no value here was checked by
changing it and playing. This is a description of behaviour, not original source code.

## Rules of the game

- A loose data file of the same name in the game folder overrides the one inside `scripts.vol` (also [R, 1.004]).
- The armor's `RCS_MOD` (`newArmor`) is added to the vehicle's `RCS`.
- Projectile 43 (the Disrupter's) stuns movement on a heavy hit; a working field stabilizer softens it.
- Projectile 42 (the Radiation Gun's) does extra damage to the pilot, which a working life support blocks.
- The Shield Modulator is what allows shield tracking, focus and rotation (also read in the exe [E]). Without one the
  HUD's shield meter shows the ring and `SHIELDS: 100%` only, and the focus and rotation keys change nothing; with no
  shield generator there is no meter [R, 1.000 server, 1.003r client: the `.cs` skill's `client-server.md` 4].
- **Computers** (`newComputer`, `datintmounts.cs`). Dynamix's comment over them [S]: `zoom` runs "0 to 1. If 0, no
  zoom. If 1, current level of zoom."; `scanRange` is the "identify target range" in metres: the distance at which the scan key works (I,
  `IDACTION_SCAN_TARGET`, stock `keyMaps\_defKeyboard.cs` line 77); the other four
  (`leadIndicator, targetLabels, targetClosest, autoTarget`) take true or false, "which enables or disables that
  feature. Or it can take a number between 0 and 1, which specifies how damaged the computer can be and still support
  this feature. So true is equivalent to 0.0 (feature works until the computer is destroyed) and false is equivalent
  to 2 (never works)." The stock rows [S], `zoom, scanRange, leadIndicator, targetLabels, targetClosest, autoTarget`,
  then `mountInfo2`'s mass:

  | Human | Cybrid | Row | Mass (human / cybrid) |
  |---|---|---|---|
  | 800 Basic | 805 Basic Systems Control | `0.7, 150, f, f, f, f` | 1.0 / 0.5 |
  | 801 Improved | 806 Enhanced Systems Control | `1, 300, t, f, t, f` | 1.5 / 1.0 |
  | 802 Advanced | 807 Advanced Systems Control | `1, 500, t, t, t, t` | 2.0 / 1.5 |

  The lightest computers, 800 and 805, cannot select a target with the T key (`IDACTION_TARGET_CLOSEST_ENEMY`, stock
  `keyMaps\_defKeyboard.cs` line 69: their `targetClosest` is f) and give no lead indicator (`leadIndicator` f). The lead indicator is
  the target circle moved to where the player must fire for the projectile to hit, allowing for the drop over the
  distance and for the target's speed against the projectile's, as long as the target keeps its speed and heading.
  With 800 the circle stood on a target crossing at 250 m (about 2-3 px of 2160 off the brackets' centre), with 801
  about 13 px ahead, the vehicle otherwise the same (Autocannon 116); brackets, circle and range text were drawn with
  both [R, 1.000 server, 1.003r client, three runs]. Every computer, these
  included, still selects the target under the aim reticle (`IDACTION_TARGET_SELECTED`, "Target Under Aim Reticle" in
  stock `action.strings.cs`): only T needs 801/806 or better. Stock `keyMaps\_newKeyMap.cs` binds it to the right
  mouse button, with no value (line 8), beside the left button's fire (line 3):
  `bindAction(mouse0, break, button1, TO, IDACTION_TARGET_SELECTED);`,
  `bindAction(mouse0, make, button0, TO, IDACTION_FIRE, 1.000000);` (the Pilot Guide: "The right mouse button targets
  vehicles or buildings"; the left one fires). What `targetLabels` and `autoTarget` do in play no script, comment or document says: the
  community readmes only list them by name per computer (Ocean's Mod, the Community Balance Patch by Jammer), and stock
  has a key action `IDACTION_AUTOTARGET`, "Autotarget on/off" (`action.strings.cs`), that no corpus key map binds. Each heavier computer of a tech also gives a longer zoom distance. How the `zoom` value sets it is not known: 801 and 802 both have 1 (not yet
  run). Seen too: a posted closest-enemy action from a vehicle
  with 805 selected nothing [R, 1.000 server, 1.003r client]; with 801 the target circle sat about 12 px (of 2160)
  ahead of a target crossing at 250 m for the Autocannon (116), on the target for the Laser (101) [R, same exes].
  The target circle turns from a bright to a dull green once the target is past the weapon's range (Autocannon, range
  650: bright to 640 m, dull from 660; Blast Cannon 1050: dull at 1200; Laser 750: dull at 900); the range text, the
  yellow triangle and the brackets are drawn the same at every distance from 25 to 1200 m. The fixed crosshair takes
  the same two greens: bright while its centre is within about 12 px (of 2160) of the circle's centre, inside the
  drawn ring (radius about 21 px), dull beyond (whether that scales with the resolution not run). For a
  still target a bullet's circle stands above it, higher with distance and for the slower bullet (both are
  `newBullet` rows of stock `datProjectile.cs`, `ATC` and `BC`; the ranges above are their Range column; Autocannon 116,
  velocity 500: about 20 px at 600 m, 33 at 1200; Blast Cannon 119, velocity 350: about 38, 50, 68 px at 600, 900,
  1200 m), the Laser's on it [R, same exes]; that it allows for the bullet's drop ("bullets ... are affected by gravity", stock `datProjectile.cs`) is a guess, not run.
  A computer's whole block, stock 800 (`datintmounts.cs`; the second argument is the word `Computer` in all six) [S]:

  ```
  newComputer(	800 ,	Computer,	0.7,	150 ,	f,	f,	f,	f	);
  mountInfo1 (	IDMNT_CMP_HUM1,	IDMNT_CMP_HUM1_L,	"hu_computerS_S.BMP",	"hu_computerS_SD.BMP",	"hu_computerS_L.BMP",	"hu_computerS_LD.BMP",	IDCSPEC_CMP_HUM1	);
  #	Tech Level	Tech Base	Combat Value	Mass	Mountpoint Size	Damage
  mountInfo2 (	1 ,	H ,	25 ,	1.0 ,	S ,	400	);
  ```

  The others follow the same pattern: `IDMNT_CMP_HUM2`/`3`, `IDMNT_CMP_CYB1`-`3`, bitmaps `hu_computerM_`, `hu_computerL_`,
  `cy_computerS_` ..., description `IDCSPEC_CMP_...`; combat value 25, 100, 150 (human), 75, 150, 200 (cybrid);
  damage 400, 450, 500.
- A weapon with no target selected shoots straight ahead from its own mount; with a target selected, the shots
  converge at the target's distance at the moment they are fired, and a shot that misses goes on along its line (on
  an Olympian the upper mounts may hit the ground, the lower ones fly up).
- Projectiles of ammunition weapons drop off with distance; energy weapons go on along their line. The control (also [R, 1.000 server, 1.003r client, two runs each]): a standing
  Olympian at 500 m from a standing, selected target, one weapon in the same mount: the Laser (101, a beam) hit once a
  second; the Autocannon (116, a bullet: velocity 500, range 650) fired and hit nothing. At what distance it starts to
  hit was not run. Mines are
  affected by gravity: they fall on a shallow arc (under about 20 m), bounce off the ground and are laid in front of
  the vehicle, so a layer that drives forward sets off its own (also [R, 1.000]). The blast radius (`Blast R`) is the
  splash damage.
- A held trigger fires once per reload time (energy weapons at their recharge); each shot uses one round. Example:
  the Proximity 6 pack, weapon 134, `weaponGeneral(1.5, 0.0, F)` and `weaponAmmo(32, 6, 6, 1)`: one held press lays
  six mines, 1.5 s apart [S; R, 1.000].
- A vehicle spawns with its weapons' ammunition as `datWeapon.cs` gives it, and a reload fills it back to that.
- A vehicle file's name means nothing: `.fvh` (the default list) and `.veh` (the custom list) are one format, and the
  vehicle is whatever the file holds (also [R]).

## How to work

1. **Get the right file.** The stock files live inside `scripts.vol`; a loose file of the same
   name in the game folder overrides it (above). Edit a copy of the stock file, not a file written
   from memory: the stock files carry a comment line of column names above each command [S], and
   those names are the best documentation there is. Keep them.
2. **Change values, not shapes.** Every command takes a fixed number of positional arguments. A
   missing or extra value shifts every later column, and the game accepts it silently [E]. Not everything is silent:
   a data-definition command (`newArmor`, `hercPos`, ...) called with no arguments at all ends a dedicated server and
   mostly hangs a client [R, 1.000].
3. **Keep ids unique and in the family's range** (tables below). Saved games, vehicle files and
   network loadouts store these ids; a reused id replaces the earlier record [E].
4. **Check every edit:**

   ```
   python -I <this skill>/scripts/dat_lint.py datWeapon.cs datProjectile.cs datHerc_tr_apoc.cs
   ```

   It knows the argument count of every stock data command and every stock id, and reports
   shifted columns, duplicate ids, weapons pointing at missing projectiles, default loadouts naming
   missing parts, damage parents that are not components of the vehicle, `newConfiguration`
   fractions that do not total 1, undefined tags and syntax errors. It also runs on the stock
   files themselves, where it reports a handful of real inconsistencies Dynamix shipped.
5. **Say what is and is not known.** Mark claims from code [E] apart from column names [S] and
   modders' explanations [C]. Edits change balance for everyone on a server. Before 1.004 a client's own edited data
   was a way to cheat: Dynamix's patch notes list fixes for "hacked vehicles" entering a server and artillery guns
   mounted on conventional vehicles (1.003), and for "a hack that allowed vehicles to turn faster than normal" (1.004),
   when "all vehicle data is now downloaded from the server" [S, the patch readmes]; a 1.004 server that sets
   `$allowOldClients = true;` admits older clients again. A community server admin wrote in 2002 that a client without the server's
   data mod keeps its own limits [C], and a 1.003r client hung when a 1.000 server made a Herc of an id only the
   server's script defined [R]. On retail 1.000 the cheats work as the notes say: a client's own loose `datHerc_rb_oly.cs` with `hercRot` doubled turned its Olympian in place at 99 deg/s against the stock 75 on a stock server, and a client's vehicle file with AntiGrav on both special mounts (5 t lighter: it accelerates and turns faster) was kept as sent, both with no kick and no message [R, retail 1.000 server and client, lab ClientData]. Not run on a 1.004 server. The community's "no scap-pop" mod is one column: the shield capacitor's `selfDamage` set to 0, `newCapacitor ( 845 , ShieldCapacitor, 1500 , 25.00 , 0.0 );` in place of stock's `0.1` (`datintmounts.cs`). It must run on the server: changed on a client it has no effect on 1.004. Say so when asked to change stock data. State that the change is untested until it has been tried in the game.

Field-by-field tables for every command are in `references/fields.md`; read the section for the
record being edited.

## Load order [S]

`datLoad.cs` runs, in order: `datProjectile.cs`, `datWeapon.cs`, `datTurret.cs`, `datSensor.cs`,
`datReactor.cs`, `datShield.cs`, `datEngine.cs`, `datIntMounts.cs`, `datArmor.cs`,
`datVehicle.cs`, `autoexec.cs`, `datFormation.cs`, `datIRC.cs`. A weapon names its projectile by
id and a vehicle names its default weapons and components by id, so the order matters.

`datVehicle.cs` defines helpers and then registers every vehicle:
`buildHerc(id, techBase, "datHerc_xx.cs")`, `buildTank(id, techBase, file)`, `buildFlyer(id, file)`,
`buildDrone(id, file)` (the stock ids with each vehicle's name and class: the skill
`starsiege-cs-scripting`, its vehicle ids (script kinds, section 6)). Each helper calls `newHerc(id, techBase)` (or `newTank`, `newFlyer(id)`,
`newDrone(id)`) and then `exec`s the vehicle's own file, whose commands apply to the vehicle just
created. Drones are built on the tank record [E]. A Herc id can also be defined mid-mission, as `datVehicle.cs`'s
`buildHerc` does: `newHerc(id, "H"); exec(file);` with a vehicle data file, then `newObject` with that id makes the
vehicle, a new id (46) or a stock one (33) [R, retail 1.000]. A stock id defined again: a vehicle already in the game
reads the new name but keeps its speed; only vehicles made afterwards take the new values [R, retail 1.000]. With
`hercPos`'s `minPosVel` above its `maxForPosVel` (3 and 2) both Hercs of the id stood still, the one made before the
redefinition too; with `minPosVel` 1 below 2 the one made before kept the stock speed and the one made after crept
about 0.5 m/s [R, retail 1.000, one run each]. The new definition outlives a mission change in the
same server process: a Herc 33 made in the next mission still read the new name (only the name was read) [R, 1.004 and
1.000]; a server restart brings the stock data back. The client
must hold the same number of vehicle chassis as the server at the join: one more or one fewer and the server refuses it
with "CONNECTION REJECTED. CLIENT AND SERVER DISAGREE ON THE NUMBER OF VEHICLE CHASSES AVAIALABLE" (stock
`gui.strings.cs`'s `IDSTR_CN_ERR_BAD_NUM_VEHICLES`; beside it `..._BAD_NUM_WEAPONS` and `..._BAD_NUM_COMPONENTS`) [S;
R, 1.000 server, 1.003r and 1.000 clients]. With the new id defined on both sides before the join, the client joined
and drew the new Herc's fight. Defined on the server only after the join, the client (1.003r or 1.000) stopped drawing,
while the server went on listing it as joined [R, a retail 1.000 server]. In the run that worked the server defined it at
the top of the map's `.cs` (it runs at the map's load, the server's first map, before anyone joined) and the client
ran the same two lines before `joinServer`; a map loaded later, with players already joined: not run; a definition with the same count but other values on
the client: not run.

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

Tanks use `tankBase`, `tankPos`, `tankRot` (a fourth value, `maxRVTurret`), `tankAnim`
(tread animation coefficients), `tankSound`, `tankCpit`, `tankColl`, `tankAI`, and optionally
`tankSlide(coeff)` (1 = normal tank, 0 = hovercraft). Flyers use `flyerBase`, `flyerPos`
(`maxPosAcc, thrustMultiple, maxLiftVel, maxFallVel, maxFlyVel, fastLean`), `flyerRot`,
`flyerNav` (`maxLean, maxBank, taxiRange, shortRange, mediumRange`), `flyerCpit`, `flyerColl`,
`flyerAI`, `flyerExhaust`, `flyerSound`. Drones use the `drone…` forms plus
`droneExplosion(alwaysFieryDeath, extraImpulse)` and `genericDrone(n)`. Other optional lines:
`vehicleArtillery(true)`, `HardPointDamage(n)`, `hardPointSpecial(id)` (after a `newHardPoint`: the special weapon of that hard point, `references/fields.md`), `translucentCockpit()`.

What the code does with these [E]:
- **Turning.** The turn limit is (`maxRVSlow` + |speed| / `maxForPosVel` × (`maxRVFast` − `maxRVSlow`)) × a
  per-vehicle factor from the engine and the mass: it runs from `maxRVSlow` at a standstill to `maxRVFast` at
  `hercPos`'s `maxForPosVel` (and on past it above that speed), and the result, factor included, is never more than
  100°/s, for Hercs, tanks and the AI alike (one expression at 21 places of retail 1.000). Every stock Herc has
  `maxRVSlow` larger than `maxRVFast`; the highest stock value is the Seeker's, `hercRot(6.00, 90.00, 60.00)`
  (`datHerc_cy_seek.cs`); a mod value above 100 (ATR 2.1's Seeker 150, Dynamix's Dec 1998 beta's
  Promethean 160) turns no faster than 100°/s. (A community guide
  guesses that `hercRot` turns the torso; the code says body turning.) Turn speed depends on the acceleration value
  as well, so a lighter vehicle turns faster: the stock Olympian, `hercRot(6.00, 45.00, 18.50)`, turned in place at
  75 deg/s, not the 45 the column's "deg/s" comment suggests, and with the three values doubled at 99 deg/s, near the
  cap [R, retail 1.000, lab ClientData; the Adjudicator about 60 deg/s].
- **Top speed and acceleration come from the engine component**, limited by the chassis:
  with m = 1/(100 × mass), top speed = min(`maxForPosVel`, `maxForPosVel` × `Vel_Rating` × m) and
  acceleration = min(`maxPosAcc`, `maxPosAcc` × `Accel_Rating` × m). A destroyed engine halves
  top speed. Very high speeds make Hercs leave the ground over hills [C].
- **Hard points** take weapons: sizes `S M L X`, sides `T B L R` (and `I` for internal); the X/Z
  rotation ranges stop a weapon firing into its own vehicle. When the damage parent is destroyed
  the weapon goes with it. Stock vehicles have at most 6 hard points [S].
- **Mount points** list the component types they accept (`Engine, Reactor, Computer, Shield,
  Armor, Sensors, ECM, ThermalDiffuser, LaserTargeting, NanoRepair, Battery, Cloak,
  FieldStabilizer, ammoPack, LifeSupport, ShieldModulator, ShieldCapacitor, ShieldAmplifier,
  Capacitor, AgravGenerator, TurbineBoost, RocketBooster`); the game checks size and type when a
  component is mounted. A vehicle needs at least an engine, a reactor and a computer to run [C].
  The armor mount point has damage parent `none` [S].
- **`newComponent` / `newConfiguration`** build the damage model. Internal systems (`Armor`,
  `LeftServos`, `RightServos`) have parent `none`; external parts (Pelvis, Head, legs, pods…) chain
  by parent. `newConfiguration(Armor, part, f)` gives that part the fraction `f` of the internal
  part's damage; the fractions for one containee should total 1. The stock comment
  `total internals = …` with `# 0.12`-style notes shows how external `max_dmg` values were set.
- **`defaultWeapons` / `defaultMountables`** give one id per hard point / mount point, in id order.
- **`hercAI`** names four Bayesian-network files: fire, target part, maneuver, retreat. Stock
  flyers pass an empty name [S]. `vehicleArtillery(true)` marks an artillery vehicle: its AI always
  snipes and never retreats.
- `TechLevel`, `CombatValue` and mass feed the server limits (`$server::TechLevelLimit`, …); the
  only enforcement found is in the vehicle customisation screen. `RCS` is the radar cross-section:
  higher is easier to detect. The armor's `RCS_MOD` adds to it (Rules of the game); of the six stock armors only 926
  has one, -0.50 [S].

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

- `newWeapon`'s `Damage` is how much damage **the weapon itself** takes before it is destroyed,
  not what it deals [C]; damage dealt is in the projectile. `size` is the hard-point size it
  needs. Tech base: `A` common, `H` human, `C` cybrid, `X` alien. The shape may be the bare word
  `internal` (no model; such weapons and bombs have no `weaponMuzzle` line).
- `weaponGeneral`: `lockTime` is the seconds a tracking weapon needs to lock (0 otherwise). A lock
  needs a selected target (T, or the target under the reticle: Computers, above); the Pilot Guide
  calls the lock shown "a TA (Target Acquisition) box around the targeting crosshairs", and a missile
  fired with no lock "your chance of scoring a hit is very low";
  `converge` is `T` for guns and `F` for missiles and bombs.
- Several `weaponShot` lines make a burst; `fireTime` is the delay after the trigger. Retail weapons
  use 1, 2 or 3 lines [S]. The game keeps at most 3: a fourth line prints an error [E, retail 1.000
  reading]. The community patch's `datWeapon.cs` gives weapons 158 (`IDWEA_HRNT`) and 159
  (`IDWEA_LILP`) 5 lines each with `roundsPerVolley` 5 [S]; what the game fires for them has not
  been seen in a game run.
- An energy weapon fires when its charge is at least a quarter of `chargeLimit` and spends all of
  it; charge is drawn from the vehicle's reactor pool [E]. The stock header says charge rate is
  half the charge limit over the reload time [S].
- Weapon ids: most stock weapons are 101–150; ids 1–15, 20 and 21 are special or turret weapons
  (1 Nike siege gun, 2 artillery missile launcher, 4 Electrohull, 10 laser-guided bomb, 11 Hades,
  20/21 artillery guns). The two bombs, 10 LGB and 11 Hades, are never used in the campaign or in
  multiplayer and are only partly implemented: both use the railgun's shape `wc_rail.dts`, and every planet's
  stock `hu_planet_init.cs` / `cy_planet_init.cs` line sets them to 0 (`InventoryWeaponSet(mars, 10, 0);`) [S]; in
  runs a player's Banshee fired them, the count fell and no bomb was seen, yet the drop hit the vehicle below 4.4 and 4.5 s later (a
  shielded Herc 33 lost no armor, a Talon with no shield was destroyed) [R, 1.000 server, 1.003r client; the runs: the skill `starsiege-cs-scripting`, `script-kinds.md`]. Both are size `M`, `weaponGeneral(1.0, 2.0, F)` (a 2 s lock), `weaponAmmo(22, 5, 5, 1)` and `(23, 5, 5, 1)`, mass 1.00 and 3.00; projectiles 22 `LGB` and 23 `HAD` are `newBomb` lines of `datProjectile.cs` [S]. Where they sit: the Banshee (flyer 9, `datFlyer_tr_bans.cs`) has two `M` hard points on the wings, 0 followed by `hardPointSpecial( 10 );` and 1 by `hardPointSpecial( 11 );`, its `defaultWeapons( 127, 127 )` (Sparrow Missile Pack 10 on both) and `defaultMountables( 100, 200, 0, 926 )`: engine, reactor, no computer, armor, mounts 4 and 5 empty; the Knight's Banshee (110, `datFlyer_kn_bans.cs`) has two `L` hard points with no special, the same 127s and `100, 200, 802, 926, 412` [S]. So the stock Banshee 9 as it stands is refused as unpilotable (step 4 of Adding or changing a vehicle) until a vehicle file gives it a computer. Com. Sentinal's SentMod (v14, `datWeapon.cs`) redefines weapon 11 as a second LGB ("second LGB for mod purposes, replaces Hades": shape, sound and tags of 10, projectile 22) and gives both `weaponAmmo(22, 15, 15, 1)` [C]. The community patch adds 151–159, and defines 157 twice (the second
  record replaces the first). Electrohull exists twice: as
  weapon 4, an internal energy weapon fired automatically on collision, and as mountable 912 [S].

Projectiles are defined first, one command per kind: `newBullet`, `newMissile`, `NewEnergy`,
`NewBeam`, `newMine`, `newBomb`. Each starts with an abbreviation and the projectile id, then
velocity, range ("how far it still causes damage"), pseudo-mass, glow, `Damage`, blast radius,
the damage-type shares (`Concussion_%`, `Elec_%`, `Therm_%`, `Spec_%`), `Passthru_Shield`,
`Passthru_Armor`, `Effect_v_Shield`, `Effect_v_Armor`, then shapes and impact ids. The column
order differs by kind; `references/fields.md` has each one.

- Projectiles 42 and 43 have effects of their own (Rules of the game).
- The stock header says damage is "armor + structure" [S].

## Components [S] with effects from the code [E]

| Command | Columns after the id | Stock ids |
|---|---|---|
| `newEngine` | `Vel_Rating, Accel_Rating, AccelMax_V` | 100–115, 128–143 |
| `newReactor` | `Output, Battery, Meltdown` | 200–205, 225–230 |
| `newShield` | `chargeLimit, chargeRate, decay_time, constant` | 300–307, 326–333 |
| `newSensor` + two `sensorMode` lines (`a` active, `p` passive) | `Sweep_Time`; per mode: `base, range, shutdown, squat, stop, slow, fast, activ, camo, jam, shld, tjam` | 400–434 |
| `newComputer` | type, `zoom, scanRange, Lead_Indicator, targetLabels, targetClosest, autoTarget` | 800–802, 805–807 (no 803, 804) |
| `newECM`, `newThermal` | type, `Rating, ChargeRate, JammingDistance, JammingChance` | 810–813, 820 |
| `newCloak` | `rating, dmg_amt_glitch, glitch_coef, dmg_amt_fail, fail_coef` | 830, 831 |
| `newModulator` | type, `FocusBoost` | 840 |
| `newCapacitor` | type, `capacity, chargeRate, selfDamage` | 845, 870 |
| `newAmplifier` | type, `multiplier` | 850 |
| `newBattery` | type, `Capacity` | 865 |
| `newBooster` | type, `boostRatio, energyCapacity, burnRate, chargeRate` | 880, 885 |
| `newRepair` | type, `Repair_Rate, Energy_Drain` | 890 |
| `newMountable(id, Type)` | none (LaserTargeting, FieldStabilizer, LifeSupport, AgravGenerator, electroHull, ammoPack, …) | 860, 875, 900–914 |
| `newArmor` | type, `Con_shrug, Elec_shrug, Thrm_shrug, Con_eff, Elec_eff, Thrm_eff, RCS_MOD, reAlloc_rate, regen_rate` | 926–931 |

Every component is followed by `xxxInfo1(ShortNameTag, LongNameTag, four bitmaps, DescriptionTag)`
and `xxxInfo2(TechLevel, TechBase, CombatValue, Mass, MountpointSize, Damage)`; armor's
`armorInfo2` has density in place of mass. `armorInfoSpecial(projectileId, shrug, effective)` gives
an armor a special case against one projectile.

Effects traced in the code:
- **Reactor.** Supply each tick is the stored level plus `Output` × time, scaled by the reactor's
  health; when demand exceeds supply every consumer is cut by the same proportion.
- **Shield Modulator:** shield tracking, focus and rotation need it (Rules of the game).
- **electroHull:** ramming damage dealt × up to 2.5 and collision damage taken × down to 0.5,
  scaled by its health. **ammoPack:** doubles every weapon's ammunition capacity. **LTADS:** lets
  the Spot action designate the current target for artillery out to 1500 m × its health.
- **Boosters** (turbine and rocket) force full throttle while engaged.

## Adding a new weapon [C, checked against the stock files]

1. `datProjectile.cs`: add a projectile under its kind with an unused id (copy a similar line).
2. `datWeapon.cs`: add a block with an id above every existing one; point `weaponEnergy` or
   `weaponAmmo` at the new projectile id.
3. `sim.strings.cs`: add `IDWEA_x` (short name), `IDWDESC_x` (long name) inside that weapon
   type's number range, and `IDSPEC_WEA_x` (the depot text) at the end of the weapon
   specification group. Weapon tag ranges: energy 301201, quantum 301240, ballistic 301280,
   bombs 301320, missiles 301360, mines 301400, artillery 301440, special 301480, turret-only
   301700, end 301999.
4. Put the weapon on a vehicle (`defaultWeapons`) or allow it on the server, then run
   `dat_lint.py` over all three files together so cross-file ids are checked.

The community guide's own worked example forgets to repoint `weaponEnergy` at its new projectile;
check that link every time.

## Adding or changing a vehicle [C]

1. Copy a similar `datHerc_*.cs` (or tank/flyer) file and edit it; `vehiclePilotable(true)` makes
   it playable.
2. Register it in `datVehicle.cs` with an unused id: `buildHerc(id, techBase, "datHerc_new.cs");`.
3. For the mission editor's object menu, add it to `registerObjects.cs`.
4. Allow it with `allowVehicle(id, true)` in `defaultVehicles.cs` or the server config. A client
   cannot enable a vehicle the server disallows.
   Defining and allowing an id does not put it in the vehicle lab's STANDARD list: a Flyer 47 made by `buildFlyer` and
   allowed, with no `.fvh`, was not on it [R, retail 1.000 client hosting]. That list is the `.fvh` files in `Vehicles\`;
   the mods ship a `.fvh` holding the new vehicle for that folder (modherc.txt: "If you use the fvh it will be in your
   default vehicle directory"; Shadow Army Mod, advanced_flyers, SS_Skin_Mod_V2, Krystal Mod) [C]. A `.fvh` can be
   written by script: Nova's library (`Nova_LibExt.cs`) makes a vehicle of each new id with `newObject`, writes it with
   `storeObject(<vehicle>, "mods\\session\\<name> [ID-<id>].fvh")`, then `deleteObject`s it, and points the list at
   that folder with `setVehicleDir()`, which is not a retail command (not in `cs_command_reference.csv`; Nova runs with
   Memstar) [C]. With retail alone, `storeObject(%v, "vehicles\\<name> [ID-47].fvh")` (path from the game folder,
   spaces and `[` `]` kept) wrote the file into `Vehicles\`, and STANDARD then offered the Flyer as `<name> [ID-47]`:
   the label is the file's name without `.fvh`, not the vehicle's (`Banshee`), as the stock entries are named by their
   files; a file written in play was listed the next time the vehicle lab opened [R, retail 1.000 client hosting]. On
   a client joined to a server, the list was built from the client's own `Vehicles\`: the file there put the entry in
   the wait room's STANDARD list; the same file in the server's `Vehicles\` only did not [R, retail 1.000 server and
   client, one run each]. Not run: whether the entry drops as Flyer 47 (and whether the server accepts it from a
   client's `.fvh` it does not have).
   A vehicle file without a reactor, an engine or a computer is refused in the wait room ("This vehicle is unpilotable
   because it does not have a computer.", stock `gui.strings.cs`) [S; R, 1.000, a Banshee]; a player in a Flyer:
   `starsiege-cs-scripting`, its vehicle ids (script kinds, section 6).
5. A depot entry is a vehicle file (one format, whatever its name: Rules of the game). `storeObject(vehicle, "file.veh")` writes
   one from a live vehicle and `loadObject(name, "file")` loads one [C; R, 1.003r and 1.000]; the mission editor's
   "save macros" output renamed to `.fvh` is another community route [C].

## Other data files [S]

- `datFormation.cs`: `newFormation(name, x,y,z, x,y,z, …)`, one offset per slot (`Att0`…`Att8`,
  `Delta`, `Pickup`, `SingleFile`).
- `datPilot*.cs` and mission scripts: `Pilot name { id = …; skill = …; … };` AI pilot records; the comment block that
  opens `datPilot_hu.cs` and `datPilot_cy.cs` lists every field with its type and unit [S]. What each field makes
  the AI do, and Dynamix's default pilots: the skill `starsiege-ai-pilots`; which ids are safe for a pilot of your
  own (28 or more): `starsiege-cs-scripting`, section 8.
- `datTurret.cs`: `newTurret(id)`, `turretBase(...)`, `turretAI(...)`, `newHardPointExt(...)`,
  grouped in functions (`humanLaser()`, `humanMissile()` …).
- `sound.cs`: `sfxAdd2DProfile`, `sfxAdd3DProfile`, `sfxAddPair(id, profileId, "file.wav")`.
- `*.strings.cs`: tag definitions, `IDNAME = number, "text";`. A tag is defined once (a second definition of its id
  is refused, the first text stays): to change a stock name or description, a loose edited copy of the whole
  `sim.strings.cs` in the game folder, read at start-up; for a mod's own text, new tags and ids in a file of its own
  (`starsiege-cs-scripting`, section 1.2).
- `defaultVehicles.cs`, `registerObjects.cs`: the vehicle list and the mission editor's object
  menu (`MissionRegObject(category, label, MissionCreateObject, name, Class, args…)`).

## Checklist for an edit

1. Same number of arguments as the stock line; column comment kept above it.
2. Ids unique; projectile ids used by weapons exist; component ids in `defaultMountables` exist
   and fit the mount point's size and type list; one default weapon per hard point at most.
3. Damage parents and `newConfiguration` names are components of the same file; fractions per
   containee still total 1.
4. Tags used (`IDVEH_…`, `IDWEA_…`, `IDCOM_…`) are defined in a `*.strings.cs` file.
5. `dat_lint.py` is clean on all edited files together, or each finding is explained.
6. State that the change is untested until it has been tried in the game.
