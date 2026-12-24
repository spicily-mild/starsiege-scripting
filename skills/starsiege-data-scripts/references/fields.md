# Data command fields

Generated from the stock data files and a table of how retail 1.000 reads each argument; do not edit by hand. For each command: the comment lines Dynamix left directly above its first stock use (the column names, the best description of each argument, sometimes with a note) [S], the argument counts the stock files use [S], and how the game reads each argument [E, retail 1.000, read in the code, not run].

"Read as": `number` keeps a fraction; `whole number` is read as an integer, so a fraction in the file is cut (337.5 is 337); `letter` means only the first letter counts and picks a value (sizes S/M/L/X and I for internal, sides T/B/L/R/I, H/C/A/X, T/F), so a whole word reads as its first letter (`Medium` is M); `never read` means the game ignores that argument, whatever it holds, but it still has to be there to keep the later columns in place; `read, store not found` and `read in a loop` are read (an id used as a key, a list), with no single place found. An argument is named where the stock comment line has as many names as the longest stock call has arguments (a closing unit note such as `(all_m/s)` is not a name; `Glow Color (R)`, `(G)`, `(B)` are three); elsewhere it is given by number: count along the comment line, which may be off by one or more. Arguments past the stock count are read when given (a 26th of `newMine`).

**Cut to whole numbers (77):** `hercBase` 1 Identity_Tag, `hercBase` 7 Tech_Level, `hercFootprint` 1 Special Footprint type, `TankBase` 1 Identity_Tag, `TankBase` 7 Tech_Level, `tankSound` 1 engine_sound_tag, `droneBase` 1 Identity_Tag, `droneBase` 7 Tech_Level, `droneSound` 1 engine_sound_tag, `FlyerBase` 1 Identity_Tag, `FlyerBase` 7 Tech_Level, `FlyerSound` 1, `FlyerSound` 2, `FlyerSound` 3, `FlyerSound` 4, `turretBase` 1, `turretBase` 4, `turretBase` 9, `hardPointSpecial` 1, `newComponent` 5 identity_tag, `newWeapon` 4 Sound_Tag, `newWeapon` 7 Description Tag, `weaponInfo1` 1 ShortName_tag, `weaponInfo1` 2 Longname_tag, `weaponInfo2` 1 Techlevel, `weaponAmmo` 1 projectileId, `weaponAmmo` 2 maxAmmo, `weaponAmmo` 3 startAmmo, `weaponAmmo` 4 roundsPerVolley, `weaponEnergy` 1 projectileId, `newMissile` 34 Impaact Id, `newMissile` 35 Shield ImpactId, `newMissile` 36, `newBullet` 22 ImpactId, `newBullet` 23 Shield ImpactId, `newBullet` 24 TerrainImpactId, `newEnergy` 23 ImpactId, `newEnergy` 24 Shield ImpactId, `newEnergy` 25 TerrainImpactId, `newBeam` 31 Impact ID, `newBeam` 32 Shield Impact Id, `newBeam` 33 Terrain Impact ID, `newMine` 24 Impaact Id, `newMine` 25 Shield ImpactId, `newMine` 26, `newBomb` 18 Impaact Id, `newBomb` 19 Shield ImpactId, `newBomb` 20, `mountInfo1` 1 ShortName_tag, `mountInfo1` 2 LongName_tag, `mountInfo1` 7 Description tag, `mountInfo2` 1 Tech Level, `engineInfo1` 1, `engineInfo1` 2, `engineInfo1` 7, `engineInfo2` 1 Tech Level, `sensorInfo1` 1 ShortName_tag, `sensorInfo1` 2 LongName_tag, `sensorInfo1` 7 Description Tag, `sensorInfo2` 1 Tech Level, `newReactor` 4 Meltdown, `reactorInfo1` 1, `reactorInfo1` 2, `reactorInfo1` 7, `reactorInfo2` 1 Tech Level, `shieldInfo1` 1 ShortName_tag, `shieldInfo1` 2 LongName_tag, `shieldInfo1` 7 Description Tag, `shieldInfo2` 1 Tech Level, `cloakInfo1` 1, `cloakInfo1` 2, `cloakInfo1` 7, `cloakInfo2` 1, `armorInfo1` 1 ShortName_tag, `armorInfo1` 2 LongName_tag, `armorInfo1` 7 Description Tag, `armorInfo2` 1 Tech Level.

**Read as a letter (38):** `newHerc` 2, `newTank` 2, `tankSound` 2 has_thrusters, `droneSound` 2 has_thrusters, `droneExplosion` 1, `vehiclePilotable` 1, `newHardPoint` 2 size, `newHardPoint` 3 side, `newMountPoint` 2 size, `newHardPointExt` 2 size, `newHardPointExt` 3 side, `newWeapon` 3 Size, `newWeapon` 6 Tech Base, `weaponMuzzle` 3 FaceCamera, `weaponGeneral` 3 Converge, `weaponGeneral` 4, `newMissile` 23 Track Type, `newMissile` 27 Cruising, `newMissile` 28 Cruise Hug Terrain, `newMissile` 30 Burn Fuel While Unarmed, `newMissile` 31 Explode on Miss, `newEnergy` 20 Face Camera, `newBeam` 6 Target Track, `newBeam` 22 Face Camera, `mountInfo2` 2 Tech Base, `mountInfo2` 5 Mountpoint Size, `engineInfo2` 2 Tech Base, `engineInfo2` 5 Mountpoint Size, `sensorInfo2` 2 Tech Base, `sensorInfo2` 5 Mountpoint Size, `reactorInfo2` 2 Tech Base, `reactorInfo2` 5 MountPoint_Size, `shieldInfo2` 2 Tech Base, `shieldInfo2` 5 MountPoint_Size, `cloakInfo2` 2, `cloakInfo2` 5, `armorInfo2` 2 Tech Base, `armorInfo2` 5 Mountpoint Size.

**Never read (14):** `vehicleArtillery` 1, `newMissile` 1 Abbr, `newBullet` 1 Abbr, `newEnergy` 1 Abbr, `newBeam` 1 Abbr, `newMine` 1 Abbr, `newBomb` 1 Abbr, `newModulator` 2 Type, `newAmplifier` 2 Type, `newRepair` 2 Type, `newECM` 2 Type, `newThermal` 2 Type, `newBattery` 2 Type, `newArmor` 2 Type.

Sections: Vehicles, Weapons and projectiles, Turrets, Components, Other. Search for the command name.

## Vehicles

### `buildDrone`  (2 argument(s); first stock use in datVehicle.cs)

    (no column comment in the stock file)

### `buildFlyer`  (2 argument(s); first stock use in datVehicle.cs)

    (no column comment in the stock file)

### `buildHerc`  (3 argument(s); first stock use in datVehicle.cs)

    (no column comment in the stock file)

### `buildTank`  (3 argument(s); first stock use in datVehicle.cs)

    (no column comment in the stock file)

### `defaultMountables`  (2 or 3 or 4 or 5 or 6 or 8 argument(s); first stock use in datDrone_cy_jamm.cs)

    (no column comment in the stock file)

Read as: arg 1: read in a loop; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop

### `defaultWeapons`  (1 or 2 or 3 or 4 or 6 argument(s); first stock use in datFlyer_kn_bans.cs)

    (no column comment in the stock file)

Read as: arg 1: read in a loop; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop

### `droneAnim`  (2 argument(s); first stock use in datDrone_cy_jamm.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Read as: arg 1 TreadAnim_Rot_Coeff: number; arg 2 Tread_Anim_Pos_Coeff: number

### `droneBase`  (8 argument(s); first stock use in datDrone_cy_jamm.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1 Identity_Tag: whole number; arg 2 Abbreviation: text; arg 3 Shape: text; arg 4 Mass: number; arg 5 MaxMass: number; arg 6 RCS: number; arg 7 Tech_Level: whole number; arg 8 Combat_Value: number

### `droneColl`  (4 argument(s); first stock use in datDrone_cy_jamm.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number; arg 2 sphOffstY: number; arg 3 sphOffstZ: number; arg 4 sphereRad: number

### `droneExplosion`  (2 argument(s); first stock use in datDrone_cy_jamm.cs)

    (no column comment in the stock file)

Read as: arg 1: letter; arg 2: number

### `dronePos`  (4 argument(s); first stock use in datDrone_cy_jamm.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1 maxPosAcc: number; arg 2 minPosVel: number; arg 3 maxForPosVel: number; arg 4 maxRevPosVel: number

### `droneRot`  (4 argument(s); first stock use in datDrone_cy_jamm.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Read as: arg 1 minRotVel: number; arg 2 maxRVSlow: number; arg 3 maxRVFast: number; arg 4 maxRVTurret: number

### `droneSound`  (2 argument(s); first stock use in datDrone_cy_jamm.cs)

    engine_sound_tag has_thrusters

Read as: arg 1 engine_sound_tag: whole number; arg 2 has_thrusters: letter

### `flyerAI`  (1 argument(s); first stock use in datFlyer_cy_advo.cs)

    (no column comment in the stock file)

Read as: arg 1: text; arg 2: text; arg 3: text; arg 4: text

### `flyerBase`  (8 argument(s); first stock use in datFlyer_cy_advo.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass Radar_Cross_Section Tech_Level Combat_Value

Read as: arg 1 Identity_Tag: whole number; arg 2 Abbreviation: text; arg 3 Shape: text; arg 4 Mass: number; arg 5 MaxMass: number; arg 6 Radar_Cross_Section: number; arg 7 Tech_Level: whole number; arg 8 Combat_Value: number

### `flyerColl`  (4 argument(s); first stock use in datFlyer_cy_advo.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number; arg 2 sphOffstY: number; arg 3 sphOffstZ: number; arg 4 sphereRad: number

### `flyerCpit`  (3 argument(s); first stock use in datFlyer_cy_advo.cs)

    offsetX offsetY offsetZ

Read as: arg 1 offsetX: number; arg 2 offsetY: number; arg 3 offsetZ: number

### `flyerExhaust`  (3 argument(s); first stock use in datFlyer_cy_drop.cs)

    ExhaustShapeT ExhaustShapeNT Number_of_sources

Read as: arg 1 ExhaustShapeT: text; arg 2 ExhaustShapeNT: text; arg 3 Number_of_sources: read in a loop

### `flyerExhaustOffset`  (4 argument(s); first stock use in datFlyer_tr_conv.cs)

    (no column comment in the stock file)

Read as: arg 1: read, store not found; arg 2: number; arg 3: number; arg 4: number

### `flyerNav`  (5 argument(s); first stock use in datFlyer_cy_advo.cs)

    maxLean maxBank taxiRange shortRange mediumRange

Read as: arg 1 maxLean: number; arg 2 maxBank: number; arg 3 taxiRange: number; arg 4 shortRange: number; arg 5 mediumRange: number

### `flyerPos`  (6 argument(s); first stock use in datFlyer_cy_advo.cs)

    maxPosAcc thrustMultiple maxLiftVel maxFallVel maxFlyVel fastLean (all_m/s)

Read as: arg 1 maxPosAcc: number; arg 2 thrustMultiple: number; arg 3 maxLiftVel: number; arg 4 maxFallVel: number; arg 5 maxFlyVel: number; arg 6 fastLean: number

### `flyerRot`  (3 argument(s); first stock use in datFlyer_cy_advo.cs)

    maxRotXVel maxRotYVel maxRotZVel

Read as: arg 1 maxRotXVel: number; arg 2 maxRotYVel: number; arg 3 maxRotZVel: number

### `flyerSound`  (4 argument(s); first stock use in datFlyer_cy_advo.cs)

    flyerSound(startup,shutdown,fly,damagedFly);

Read as: arg 1: whole number; arg 2: whole number; arg 3: whole number; arg 4: whole number

### `genericDrone`  (1 argument(s); first stock use in datDrone_rb_ammo.cs)

    (no column comment in the stock file)

### `HardPointDamage`  (1 argument(s); first stock use in datHerc_ha_apoc.cs)

    (no column comment in the stock file)

Read as: arg 1: number

### `hardPointSpecial`  (1 argument(s); first stock use in datFlyer_kn_bans.cs)

    (no column comment in the stock file)

Read as: arg 1: whole number

### `hercAI`  (3 or 4 argument(s); first stock use in datHerc_ca_basl.cs)

    fireBayesNetName

Read as: arg 1: text; arg 2: text; arg 3: text; arg 4: text

### `hercAnim`  (4 argument(s); first stock use in datHerc_ca_basl.cs)

    toStandVel toRunVel toFastRunVel toFastTurnVel(deg/s)

Read as: arg 1 toStandVel: number; arg 2 toRunVel: number; arg 3 toFastRunVel: number; arg 4 toFastTurnVel: number

### `hercBase`  (8 argument(s); first stock use in datHerc_ca_basl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1 Identity_Tag: whole number; arg 2 Abbreviation: text; arg 3 Shape: text; arg 4 Mass: number; arg 5 MaxMass: number; arg 6 RCS: number; arg 7 Tech_Level: whole number; arg 8 Combat_Value: number

### `hercColl`  (4 argument(s); first stock use in datHerc_ca_basl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number; arg 2 sphOffstY: number; arg 3 sphOffstZ: number; arg 4 sphereRad: number

### `hercCpit`  (3 argument(s); first stock use in datHerc_ca_basl.cs)

    offsetX offsetY offsetZ

Read as: arg 1 offsetX: number; arg 2 offsetY: number; arg 3 offsetZ: number

### `hercFootprint`  (1 argument(s); first stock use in datHerc_cy_adju.cs)

    Special Footprint type

Read as: arg 1 Special Footprint type: whole number

### `hercPos`  (4 argument(s); first stock use in datHerc_ca_basl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1 maxPosAcc: number; arg 2 minPosVel: number; arg 3 maxForPosVel: number; arg 4 maxRevPosVel: number

### `hercRot`  (3 argument(s); first stock use in datHerc_ca_basl.cs)

    minRotVel maxRVSlow maxRVFast (all_deg/s)

Read as: arg 1 minRotVel: number; arg 2 maxRVSlow: number; arg 3 maxRVFast: number

### `newComponent`  (5 argument(s); first stock use in datDrone_cy_jamm.cs)

    id type parent max_dmg identity_tag

Read as: arg 1 id: read, store not found; arg 2 type: read, store not found; arg 3 parent: read through a function; arg 4 max_dmg: number; arg 5 identity_tag: whole number

### `newConfiguration`  (3 argument(s); first stock use in datDrone_cy_jamm.cs)

    Distribution of internal components among external components
    containee container percent/100

Read as: arg 1 containee: read, store not found; arg 2 container: read, store not found; arg 3 percent/100: number

### `newHardPoint`  (11 argument(s); first stock use in datFlyer_kn_bans.cs)

    (sizes:SMLX sides:TBLR) Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X___ Y___ Z___ min__ max_ min__ max__

Read as: arg 1 id: read, store not found; arg 2 size: letter; arg 3 side: letter; arg 4 Prnt: read, store not found; arg 5 X___: read, store not found; arg 6 Y___: read, store not found; arg 7 Z___: read, store not found; arg 8 min__: read, store not found; arg 9 max_: read, store not found; arg 10 min__: read, store not found; arg 11 max__: read, store not found

### `newHardPointExt`  (11 argument(s); first stock use in datTurret.cs)

    Hard Points (sizes:SMLX sides:TBLR)
    Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X____ Y___ Z___ min__ max_ min__ max__

Read as: arg 1 id: read, store not found; arg 2 size: letter; arg 3 side: letter; arg 4 Prnt: text; arg 5 X____: read, store not found; arg 6 Y___: read, store not found; arg 7 Z___: read, store not found; arg 8 min__: read, store not found; arg 9 max_: read, store not found; arg 10 min__: read, store not found; arg 11 max__: read, store not found

### `newMountPoint`  (4 or 5 or 6 or 10 or 11 or 16 or 17 or 19 argument(s); first stock use in datDrone_cy_jamm.cs)

    id size Dmg_Parent Allowed_Mountables

Read as: arg 1 id: read, store not found; arg 2 size: letter; arg 3 Dmg_Parent: read through a function; arg 4 Allowed_Mountables: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop; arg 9: read in a loop; arg 10: read in a loop; arg 11: read in a loop; arg 12: read in a loop; arg 13: read in a loop; arg 14: read in a loop; arg 15: read in a loop; arg 16: read in a loop

### `tankAI`  (4 argument(s); first stock use in datTank_cy_artl.cs)

    fireBayesNetName

Read as: arg 1: text; arg 2: text; arg 3: text; arg 4: text

### `tankAnim`  (2 argument(s); first stock use in datTank_cy_artl.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Read as: arg 1 TreadAnim_Rot_Coeff: number; arg 2 Tread_Anim_Pos_Coeff: number

### `tankBase`  (8 argument(s); first stock use in datTank_cy_artl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1 Identity_Tag: whole number; arg 2 Abbreviation: text; arg 3 Shape: text; arg 4 Mass: number; arg 5 MaxMass: number; arg 6 RCS: number; arg 7 Tech_Level: whole number; arg 8 Combat_Value: number

### `tankColl`  (4 argument(s); first stock use in datTank_cy_artl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number; arg 2 sphOffstY: number; arg 3 sphOffstZ: number; arg 4 sphereRad: number

### `tankCpit`  (3 argument(s); first stock use in datTank_cy_artl.cs)

    offsetX offsetY offsetZ

Read as: arg 1 offsetX: number; arg 2 offsetY: number; arg 3 offsetZ: number

### `tankPos`  (4 argument(s); first stock use in datTank_cy_artl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1 maxPosAcc: number; arg 2 minPosVel: number; arg 3 maxForPosVel: number; arg 4 maxRevPosVel: number

### `tankRot`  (4 argument(s); first stock use in datTank_cy_artl.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Read as: arg 1 minRotVel: number; arg 2 maxRVSlow: number; arg 3 maxRVFast: number; arg 4 maxRVTurret: number

### `tankSlide`  (1 argument(s); first stock use in datTank_ha_pred.cs)

    slide_coeff, 1= no slide (normal tank), 0= pure slide (hovercraft)

Read as: arg 1: number

### `tankSound`  (2 argument(s); first stock use in datTank_cy_artl.cs)

    engine_sound_tag has_thrusters

Read as: arg 1 engine_sound_tag: whole number; arg 2 has_thrusters: letter

### `translucentCockpit`  (0 argument(s); first stock use in datHerc_cin_apoc.cs)

    (no column comment in the stock file)

### `vehicleArtillery`  (1 argument(s); first stock use in datTank_cy_artl.cs)

    (no column comment in the stock file)

Read as: arg 1: never read

### `vehiclePilotable`  (1 argument(s); first stock use in datHerc_ca_basl.cs)

    (no column comment in the stock file)

Read as: arg 1: letter

## Weapons and projectiles

### `NewBeam`  (32 or 33 argument(s); first stock use in datProjectile.cs)

    beams are potentially tracking, non-animating projectiles that are not affected by gravity. They may face the camera -- if not, will face the firing vehicle's up vector
    useful for mocking up energy // beams, at present, can't glow //modify damage only in summary sheet
    Modify Range only in summary sheet //Modify Velocity only in summary sheet // Modify S,T,U,V rows only in Summary Sheet
    Abbr Id Range Beam Length Seg Length Target Track Turn Jitter Velocity Psuedo Mass Damage Var% Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Near Width Far Width Bitmap 

In the stock line `Alpha Impact ID` is two names, with a space where a tab belongs [S, by the calls below it]: argument 30 is the alpha, 31 the impact ID, 32 the shield impact ID, 33 the terrain impact ID.

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 Range: number; arg 4 Beam Length: number; arg 5 Seg Length: read, store not found; arg 6 Target Track: letter; arg 7 Turn: number; arg 8 Jitter: number; arg 9 Velocity: number; arg 10 Psuedo Mass: number; arg 11 Damage: read, store not found; arg 12 Var%: number; arg 13 Blast: number; arg 14 Concussion %: number; arg 15 Elec %: number; arg 16 Therm %: number; arg 17 Spec %: number; arg 18 Passthru Shield: number; arg 19 Passthru Armor: number; arg 20 Effect v. Shield: number; arg 21 Effect v. Armor: number; arg 22 Face Camera: letter; arg 23 Near Width: number; arg 24 Far Width: number; arg 25 Bitmap: text; arg 26 Trans Bitmap: text; arg 27 Glow Color (R): read, store not found; arg 28 (G): read, store not found; arg 29 (B): read, store not found; arg 30 Alpha: number; arg 31 Impact ID: whole number; arg 32 Shield Impact Id: whole number; arg 33 Terrain Impact ID: whole number

### `newBomb`  (19 argument(s); first stock use in datProjectile.cs)

    bombs are potentially tracking, non-accelerating, animating projectiles. They are launched with zero velocity and accelerate only due to gravity
    Abbr Id TermVel Pseudo Mass Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Shape Transparent Shape Impaact Id Shield ImpactId

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 TermVel: number; arg 4 Pseudo Mass: number; arg 5 Damage: number; arg 6 Blast R: number; arg 7 Concussion %: number; arg 8 Elec %: number; arg 9 Therm%: number; arg 10 Spec %: number; arg 11 Passthru Shield: number; arg 12 Passthru Armor: number; arg 13 Effect v. Shield: number; arg 14 Effect v. Armor: number; arg 15 Turn Rate: number; arg 16 Shape: text; arg 17 Transparent Shape: text; arg 18 Impaact Id: whole number; arg 19 Shield ImpactId: whole number; arg 20: whole number

### `newBullet`  (23 or 24 argument(s); first stock use in datProjectile.cs)

    bullets are non-tracking, non-animating projectiles that are affected by gravity. They never face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Shape Transparent Shape ImpactId Shield ImpactId TerrainImpact

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 Veloc: number; arg 4 Range: number; arg 5 Pseudo Mass: number; arg 6 Glow Range: number; arg 7 Glow Color (R): read, store not found; arg 8 (G): read, store not found; arg 9 (B): read, store not found; arg 10 Damage: number; arg 11 Blast: number; arg 12 Concussion %: number; arg 13 Elec %: number; arg 14 Therm %: number; arg 15 Spec %: number; arg 16 Passthru Shield: number; arg 17 Passthru Armor: number; arg 18 Effect v. Shield: number; arg 19 Effect v. Armor: number; arg 20 Shape: text; arg 21 Transparent Shape: text; arg 22 ImpactId: whole number; arg 23 Shield ImpactId: whole number; arg 24 TerrainImpactId: whole number

### `NewEnergy`  (24 or 25 argument(s); first stock use in datProjectile.cs)

    energy are non-tracking, animating projectiles that are not affected by gravity. They may face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Radius Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Shape Transparent Shape ImpactId Shield Imp

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 Veloc: number; arg 4 Range: number; arg 5 Pseudo Mass: number; arg 6 Glow Range: number; arg 7 Glow Color (R): read, store not found; arg 8 (G): read, store not found; arg 9 (B): read, store not found; arg 10 Damage: number; arg 11 Blast Radius: number; arg 12 Concussion %: number; arg 13 Elec %: number; arg 14 Therm %: number; arg 15 Spec %: number; arg 16 Passthru Shield: number; arg 17 Passthru Armor: number; arg 18 Effect v. Shield: number; arg 19 Effect v. Armor: number; arg 20 Face Camera: letter; arg 21 Shape: text; arg 22 Transparent Shape: text; arg 23 ImpactId: whole number; arg 24 Shield ImpactId: whole number; arg 25 TerrainImpactId: whole number

### `newMine`  (25 argument(s); first stock use in datProjectile.cs)

    mines are potentially tracking and accelerating, animating projectiles that are affected by gravity. Their velocity is zeroed when they hit the ground
    Abbr Id StartVel TermVel Accel Duration Arming Delay Pseudo Mass Proximity Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Cruise Envelope Shape Transparent Shape Im

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 StartVel: number; arg 4 TermVel: number; arg 5 Accel: number; arg 6 Duration: number; arg 7 Arming Delay: number; arg 8 Pseudo Mass: number; arg 9 Proximity: number; arg 10 Damage: number; arg 11 Blast R: number; arg 12 Concussion %: number; arg 13 Elec %: number; arg 14 Therm%: number; arg 15 Spec %: number; arg 16 Passthru Shield: number; arg 17 Passthru Armor: number; arg 18 Effect v. Shield: number; arg 19 Effect v. Armor: number; arg 20 Turn Rate: number; arg 21 Cruise Envelope: number; arg 22 Shape: text; arg 23 Transparent Shape: text; arg 24 Impaact Id: whole number; arg 25 Shield ImpactId: whole number; arg 26: whole number

### `newMissile`  (35 argument(s); first stock use in datProjectile.cs)

    missiles are tracking, animating projectiles that are essentially unaffected by gravity. They never face the camera
    Modify Range only in summary sheet //modify damage only in summary sheet
    Abbr Id StartVel TermVel Accel Range Min Range Pseudo Mass GlowRng Glow Color (R) (G) (B) Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Track Type Turn Rate 1 Rate1 Timeout 

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 StartVel: number; arg 4 TermVel: number; arg 5 Accel: number; arg 6 Range: number; arg 7 Min Range: number; arg 8 Pseudo Mass: number; arg 9 GlowRng: number; arg 10 Glow Color (R): read, store not found; arg 11 (G): read, store not found; arg 12 (B): read, store not found; arg 13 Damage: number; arg 14 Blast R: number; arg 15 Concussion %: number; arg 16 Elec %: number; arg 17 Therm%: number; arg 18 Spec %: number; arg 19 Passthru Shield: number; arg 20 Passthru Armor: number; arg 21 Effect v. Shield: number; arg 22 Effect v. Armor: number; arg 23 Track Type: letter; arg 24 Turn Rate 1: number; arg 25 Rate1 Timeout: number; arg 26 Turn Rate2: number; arg 27 Cruising: letter; arg 28 Cruise Hug Terrain: letter; arg 29 Cruise Envelope: number; arg 30 Burn Fuel While Unarmed: letter; arg 31 Explode on Miss: letter; arg 32 Shape: text; arg 33 Transparent Shape: text; arg 34 Impaact Id: whole number; arg 35 Shield ImpactId: whole number; arg 36: whole number

### `newWeapon`  (6 or 7 argument(s); first stock use in datWeapon.cs)

    Id Shape Size Sound_Tag Damage Tech Base Description Tag

Read as: arg 1 Id: read, store not found; arg 2 Shape: text; arg 3 Size: letter; arg 4 Sound_Tag: whole number; arg 5 Damage: number; arg 6 Tech Base: letter; arg 7 Description Tag: whole number

### `weaponAmmo`  (4 argument(s); first stock use in datWeapon.cs)

    projectileId maxAmmo startAmmo roundsPerVolley

Read as: arg 1 projectileId: whole number; arg 2 maxAmmo: whole number; arg 3 startAmmo: whole number; arg 4 roundsPerVolley: whole number

### `weaponEnergy`  (3 argument(s); first stock use in datWeapon.cs)

    projectileId Charge_limit Charge_rate

Read as: arg 1 projectileId: whole number; arg 2 Charge_limit: number; arg 3 Charge_rate: number

### `weaponGeneral`  (3 argument(s); first stock use in datWeapon.cs)

    Reload/anim_time Lock_time Converge

Read as: arg 1 Reload/anim_time: number; arg 2 Lock_time: number; arg 3 Converge: letter; arg 4: letter

### `weaponInfo1`  (6 argument(s); first stock use in datWeapon.cs)

    ShortName_tag Longname_tag SmallBmp SmDisabledBmp LargeBmp LgDisabledBmp

Read as: arg 1 ShortName_tag: whole number; arg 2 Longname_tag: whole number; arg 3 SmallBmp: text; arg 4 SmDisabledBmp: text; arg 5 LargeBmp: text; arg 6 LgDisabledBmp: text

### `weaponInfo2`  (3 argument(s); first stock use in datWeapon.cs)

    Techlevel CombatValue Mass

Read as: arg 1 Techlevel: whole number; arg 2 CombatValue: number; arg 3 Mass: number

### `weaponMuzzle`  (7 argument(s); first stock use in datWeapon.cs)

    MuzzleShape Trans MuzzleShape FaceCamera FlashColor (R) (G) (B) FlashRange

Read as: arg 1 MuzzleShape: text; arg 2 Trans MuzzleShape: text; arg 3 FaceCamera: letter; arg 4 FlashColor (R): read, store not found; arg 5 (G): read, store not found; arg 6 (B): read, store not found; arg 7 FlashRange: number

### `weaponShot`  (3 or 4 argument(s); first stock use in datWeapon.cs)

    FireOffset (X) (Y) (Z) FireTime

Read as: arg 1 FireOffset (X): read, store not found; arg 2 (Y): read, store not found; arg 3 (Z): read, store not found; arg 4 FireTime: number

## Turrets

### `humanLaser`  (0 argument(s); first stock use in datTurret.cs)

    (no column comment in the stock file)

### `humanMissile`  (0 argument(s); first stock use in datTurret.cs)

    (no column comment in the stock file)

### `newTurret`  (1 argument(s); first stock use in datTurret.cs)

    (no column comment in the stock file)

Read as: arg 1: read, store not found

### `turretAI`  (1 argument(s); first stock use in datTurret.cs)

    fireBayesNetworkName

Read as: arg 1 fireBayesNetworkName: text

### `turretBase`  (10 argument(s); first stock use in datTurret.cs)

    Identity_Tag |Shape |Hulk |RadarXsection |turretVel |teamId
    |activateDist |checkFreq |numHardpts

Read as: arg 1: whole number; arg 2: text; arg 3: text; arg 4: whole number (kept as a float); arg 5: number; arg 6: number; arg 7: number; arg 8: read, store not found; arg 9: whole number; arg 10: read, store not found

## Components

### `armorInfo1`  (7 argument(s); first stock use in datArmor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number; arg 2 LongName_tag: whole number; arg 3 SmallBmp: text; arg 4 SmallDisBmp: text; arg 5 LargeBmp: text; arg 6 LargeDisBMP: text; arg 7 Description Tag: whole number

### `armorInfo2`  (6 argument(s); first stock use in datArmor.cs)

    Tech Level Tech Base Combat Value Density Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Density: number; arg 5 Mountpoint Size: letter; arg 6 Damage: number

### `armorInfospecial`  (3 argument(s); first stock use in datArmor.cs)

    Projectile_ID Shrug Effective

Read as: arg 1 Projectile_ID: read, store not found; arg 2 Shrug: number; arg 3 Effective: number

### `engineInfo1`  (7 argument(s); first stock use in datEngine.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Read as: arg 1: whole number; arg 2: whole number; arg 3: text; arg 4: text; arg 5: text; arg 6: text; arg 7: whole number

### `engineInfo2`  (6 argument(s); first stock use in datEngine.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Mass: number; arg 5 Mountpoint Size: letter; arg 6 Damage: number

### `mountInfo1`  (7 argument(s); first stock use in datIntMounts.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description tag

Read as: arg 1 ShortName_tag: whole number; arg 2 LongName_tag: whole number; arg 3 SmallBmp: text; arg 4 SmallDisBmp: text; arg 5 LargeBmp: text; arg 6 LargeDisBMP: text; arg 7 Description tag: whole number

### `mountInfo2`  (6 argument(s); first stock use in datIntMounts.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Mass: number; arg 5 Mountpoint Size: letter; arg 6 Damage: number

### `newAmplifier`  (3 argument(s); first stock use in datIntMounts.cs)

    Shield Amplifier (increases shield constant)
    id Type multiplier

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 multiplier: number

### `newArmor`  (11 argument(s); first stock use in datArmor.cs)

    id Type Con_shrug Elec_shrug Thrm_shrug Con_eff Elec_eff Thrm_eff RCS_MOD reAlloc_rate regen_rate

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Con_shrug: number; arg 4 Elec_shrug: number; arg 5 Thrm_shrug: number; arg 6 Con_eff: number; arg 7 Elec_eff: number; arg 8 Thrm_eff: number; arg 9 RCS_MOD: number; arg 10 reAlloc_rate: number; arg 11 regen_rate: number

### `newBattery`  (3 argument(s); first stock use in datIntMounts.cs)

    id Type Capacity

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Capacity: number

### `newBooster`  (6 argument(s); first stock use in datIntMounts.cs)

    id Type boostRatio energyCapacity burnRate chargeRate

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function; arg 3 boostRatio: number; arg 4 energyCapacity: number; arg 5 burnRate: number; arg 6 chargeRate: number

### `newCapacitor`  (5 argument(s); first stock use in datIntMounts.cs)

    id Type capacity chargeRate selfDamage

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function; arg 3 capacity: number; arg 4 chargeRate: number; arg 5 selfDamage: number

### `newCloak`  (6 argument(s); first stock use in datIntMounts.cs)

    id rating dmg_amt_glitch glitch_coef dmg_amt_fail fail_coef

Read as: arg 1 id: read, store not found; arg 2 rating: number; arg 3 dmg_amt_glitch: number; arg 4 glitch_coef: number; arg 5 dmg_amt_fail: number; arg 6 fail_coef: number

### `newComputer`  (8 argument(s); first stock use in datIntMounts.cs)

    Human Basic Computer newComputer(id,type,zoom, scanRange, leadIndicator, targetLabels,targetClosest,autoTarget);
    id Type zoom scanRange Lead Indicator targetLabels targetClosest autoTarget

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function; arg 3 zoom: number; arg 4 scanRange: number; arg 5 Lead Indicator: number; arg 6 targetLabels: number; arg 7 targetClosest: number; arg 8 autoTarget: number

### `newECM`  (6 argument(s); first stock use in datIntMounts.cs)

    id Type ECM Rating ChargeRate JammingDistance JammingChance

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 ECM Rating: number; arg 4 ChargeRate: number; arg 5 JammingDistance: number; arg 6 JammingChance: number

### `newEngine`  (4 argument(s); first stock use in datEngine.cs)

    id Vel_Rating Accel_Rating Accel@Max_V

Read as: arg 1 id: read, store not found; arg 2 Vel_Rating: number; arg 3 Accel_Rating: number; arg 4 Accel@Max_V: number

### `newModulator`  (3 argument(s); first stock use in datIntMounts.cs)

    Shield Modulator FocusBoost determines relative effectiveness of shields front to back. Valid values are 0-1. 1==2x effective front, 1/2 rear.
    id Type FocusBoost

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 FocusBoost: number

### `newMountable`  (2 argument(s); first stock use in datIntMounts.cs)

    id Type

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function

### `newReactor`  (4 argument(s); first stock use in datReactor.cs)

    id Output Battery Meltdown

Read as: arg 1 id: read, store not found; arg 2 Output: number; arg 3 Battery: number; arg 4 Meltdown: whole number (kept as a float)

### `newRepair`  (4 argument(s); first stock use in datIntMounts.cs)

    NanoRepair
    id Type Repair Rate Energy Drain

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Repair Rate: number; arg 4 Energy Drain: number

### `newSensor`  (2 argument(s); first stock use in datSensor.cs)

    id Sweep_Time

Read as: arg 1 id: read, store not found; arg 2 Sweep_Time: number

### `newShield`  (5 argument(s); first stock use in datShield.cs)

    id chargeLimit chargeRate decay time constant

Read as: arg 1 id: read, store not found; arg 2 chargeLimit: number; arg 3 chargeRate: number; arg 4 decay time: number; arg 5 constant: number

### `newThermal`  (6 argument(s); first stock use in datIntMounts.cs)

    id Type Rating ChargeRate JammingDistance JammingChance

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Rating: number; arg 4 ChargeRate: number; arg 5 JammingDistance: number; arg 6 JammingChance: number

### `reactorInfo1`  (7 argument(s); first stock use in datReactor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Read as: arg 1: whole number; arg 2: whole number; arg 3: text; arg 4: text; arg 5: text; arg 6: text; arg 7: whole number

### `reactorInfo2`  (6 argument(s); first stock use in datReactor.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Mass: number; arg 5 MountPoint_Size: letter; arg 6 Damage: number

### `sensorInfo1`  (7 argument(s); first stock use in datSensor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number; arg 2 LongName_tag: whole number; arg 3 SmallBmp: text; arg 4 SmallDisBmp: text; arg 5 LargeBmp: text; arg 6 LargeDisBMP: text; arg 7 Description Tag: whole number

### `sensorInfo2`  (6 argument(s); first stock use in datSensor.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Mass: number; arg 5 Mountpoint Size: letter; arg 6 Damage: number

### `sensorMode`  (13 argument(s); first stock use in datSensor.cs)

    [a/p] base range shutdown squat stop slow fast activ camo jam shld tjam

Read as: arg 1 [a/p]: read, store not found; arg 2 base: number; arg 3 range: number; arg 4 shutdown: number; arg 5 squat: number; arg 6 stop: number; arg 7 slow: number; arg 8 fast: number; arg 9 activ: number; arg 10 camo: number; arg 11 jam: number; arg 12 shld: number; arg 13 tjam: number

### `shieldInfo1`  (7 argument(s); first stock use in datShield.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number; arg 2 LongName_tag: whole number; arg 3 SmallBmp: text; arg 4 SmallDisBmp: text; arg 5 LargeBmp: text; arg 6 LargeDisBMP: text; arg 7 Description Tag: whole number

### `shieldInfo2`  (6 argument(s); first stock use in datShield.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Read as: arg 1 Tech Level: whole number; arg 2 Tech Base: letter; arg 3 Combat Value: number; arg 4 Mass: number; arg 5 MountPoint_Size: letter; arg 6 Damage: number

## Other

### `newFormation`  (4 or 7 or 10 or 13 or 16 or 19 or 22 or 25 or 28 or 31 argument(s); first stock use in datFormation.cs)

    (no column comment in the stock file)

Read as: arg 1: text; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop; arg 9: read in a loop; arg 10: read in a loop; arg 11: read in a loop; arg 12: read in a loop; arg 13: read in a loop; arg 14: read in a loop; arg 15: read in a loop; arg 16: read in a loop; arg 17: read in a loop; arg 18: read in a loop; arg 19: read in a loop; arg 20: read in a loop; arg 21: read in a loop; arg 22: read in a loop; arg 23: read in a loop; arg 24: read in a loop; arg 25: read in a loop; arg 26: read in a loop; arg 27: read in a loop; arg 28: read in a loop; arg 29: read in a loop; arg 30: read in a loop; arg 31: read in a loop
