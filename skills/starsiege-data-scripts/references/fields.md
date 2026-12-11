# Data command fields

Generated from the stock data files and a table of how retail 1.000 reads each argument; do not edit by hand. For each command: the column names from the comment line Dynamix left above its first stock use (the best description of each argument) [S], the argument counts the stock files use [S], and how the game reads each argument, with the offset in the definition record it is stored at (the offset is useful only for reverse-engineering) [E, retail 1.000, read in the code, not run].

"Read as": `number` keeps a fraction; `whole number` is read as an integer, so a fraction in the file is cut (337.5 is 337); `letter` means only the first letter counts and picks a value (S/M/L/X, T/B/L/R, H/C/A/X, T/F); `never read` means the game ignores that argument, whatever it holds, but it still has to be there to keep the later columns in place; `read, store not found` and `read in a loop` are read (an id used as a key, a list), with no single place found. An argument is named only where the stock comment line has as many names as the calls have arguments; elsewhere it is given by number (count along the comment line, which may be off by one or more). Arguments past the stock count are read when given (a 26th of `newMine`).

**Cut to whole numbers (77):** `hercBase` 1, `hercBase` 7, `hercFootprint` 1, `TankBase` 1, `TankBase` 7, `tankSound` 1 engine_sound_tag, `droneBase` 1, `droneBase` 7, `droneSound` 1 engine_sound_tag, `FlyerBase` 1, `FlyerBase` 7, `FlyerSound` 1, `FlyerSound` 2, `FlyerSound` 3, `FlyerSound` 4, `turretBase` 1, `turretBase` 4, `turretBase` 9, `hardPointSpecial` 1, `newComponent` 5 identity_tag, `newWeapon` 4 Sound_Tag, `newWeapon` 7 Description Tag, `weaponInfo1` 1 ShortName_tag, `weaponInfo1` 2 Longname_tag, `weaponInfo2` 1 Techlevel, `weaponAmmo` 1 projectileId, `weaponAmmo` 2 maxAmmo, `weaponAmmo` 3 startAmmo, `weaponAmmo` 4 roundsPerVolley, `weaponEnergy` 1 projectileId, `newMissile` 34 Impaact Id, `newMissile` 35 Shield ImpactId, `newMissile` 36, `newBullet` 22, `newBullet` 23, `newBullet` 24, `newEnergy` 23, `newEnergy` 24, `newEnergy` 25, `newBeam` 31, `newBeam` 32, `newBeam` 33, `newMine` 24 Impaact Id, `newMine` 25 Shield ImpactId, `newMine` 26, `newBomb` 18 Impaact Id, `newBomb` 19 Shield ImpactId, `newBomb` 20, `mountInfo1` 1, `mountInfo1` 2, `mountInfo1` 7, `mountInfo2` 1 Tech Level, `engineInfo1` 1, `engineInfo1` 2, `engineInfo1` 7, `engineInfo2` 1 Tech Level, `sensorInfo1` 1 ShortName_tag, `sensorInfo1` 2 LongName_tag, `sensorInfo1` 7 Description Tag, `sensorInfo2` 1 Tech Level, `newReactor` 4 Meltdown, `reactorInfo1` 1, `reactorInfo1` 2, `reactorInfo1` 7, `reactorInfo2` 1 Tech Level, `shieldInfo1` 1 ShortName_tag, `shieldInfo1` 2 LongName_tag, `shieldInfo1` 7 Description Tag, `shieldInfo2` 1 Tech Level, `cloakInfo1` 1, `cloakInfo1` 2, `cloakInfo1` 7, `cloakInfo2` 1, `armorInfo1` 1 ShortName_tag, `armorInfo1` 2 LongName_tag, `armorInfo1` 7 Description Tag, `armorInfo2` 1 Tech Level.

**Read as a letter (38):** `newHerc` 2, `newTank` 2, `tankSound` 2 has_thrusters, `droneSound` 2 has_thrusters, `droneExplosion` 1, `vehiclePilotable` 1, `newHardPoint` 2, `newHardPoint` 3, `newMountPoint` 2 size, `newHardPointExt` 2, `newHardPointExt` 3, `newWeapon` 3 Size, `newWeapon` 6 Tech Base, `weaponMuzzle` 3 FaceCamera, `weaponGeneral` 3 Converge, `weaponGeneral` 4, `newMissile` 23 Track Type, `newMissile` 27 Cruising, `newMissile` 28 Cruise Hug Terrain, `newMissile` 30 Burn Fuel While Unarmed, `newMissile` 31 Explode on Miss, `newEnergy` 20, `newBeam` 6, `newBeam` 22, `mountInfo2` 2 Tech Base, `mountInfo2` 5 Mountpoint Size, `engineInfo2` 2 Tech Base, `engineInfo2` 5 Mountpoint Size, `sensorInfo2` 2 Tech Base, `sensorInfo2` 5 Mountpoint Size, `reactorInfo2` 2 Tech Base, `reactorInfo2` 5 MountPoint_Size, `shieldInfo2` 2 Tech Base, `shieldInfo2` 5 MountPoint_Size, `cloakInfo2` 2, `cloakInfo2` 5, `armorInfo2` 2 Tech Base, `armorInfo2` 5 Mountpoint Size.

**Never read (12):** `vehicleArtillery` 1, `newMissile` 1 Abbr, `newBullet` 1, `newMine` 1 Abbr, `newBomb` 1 Abbr, `newModulator` 2 Type, `newAmplifier` 2 Type, `newRepair` 2 Type, `newECM` 2 Type, `newThermal` 2 Type, `newBattery` 2 Type, `newArmor` 2 Type.

Sections: Vehicles, Weapons and projectiles, Turrets, Components, Other. Search for the command name.

## Vehicles

### `buildDrone`  (2 argument(s); first stock use in datvehicle.cs)

    (no column comment in the stock file)

### `buildFlyer`  (2 argument(s); first stock use in datvehicle.cs)

    Support vehicles

### `buildHerc`  (3 argument(s); first stock use in datvehicle.cs)

    Terrain plain

### `buildTank`  (3 argument(s); first stock use in datvehicle.cs)

    More cybrid (can't change id's anymore)

### `defaultMountables`  (2 or 3 or 4 or 5 or 6 or 8 argument(s); first stock use in datdrone_cy_jamm.cs)

    defaultWeapons( 127, 127 );

Read as: arg 1: read in a loop; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop

### `defaultWeapons`  (1 or 2 or 3 or 4 or 6 argument(s); first stock use in datflyer_kn_bans.cs)

    (no column comment in the stock file)

Read as: arg 1: read in a loop; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop

### `droneAnim`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Read as: arg 1 TreadAnim_Rot_Coeff: number +18c; arg 2 Tread_Anim_Pos_Coeff: number +190

### `droneBase`  (8 argument(s); first stock use in datdrone_cy_jamm.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1: whole number +10; arg 2: text +14; arg 3: text +14; arg 4: number +58; arg 5: number +5c; arg 6: number +68; arg 7: whole number +64; arg 8: number +60

### `droneColl`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number +48; arg 2 sphOffstY: number +4c; arg 3 sphOffstZ: number +50; arg 4 sphereRad: number +54

### `droneExplosion`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    (no column comment in the stock file)

Read as: arg 1: letter +111; arg 2: number +114

### `dronePos`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1: number +70; arg 2: number +78; arg 3: number +7c; arg 4: number +80

### `droneRot`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Read as: arg 1: number +84; arg 2: number +88; arg 3: number +8c; arg 4: number +188

### `droneSound`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    engine_sound_tag has_thrusters

Read as: arg 1 engine_sound_tag: whole number +1a0; arg 2 has_thrusters: letter +1a4

### `flyerAI`  (1 argument(s); first stock use in datflyer_cy_advo.cs)

    (no column comment in the stock file)

Read as: arg 1: text +90; arg 2: text +b0; arg 3: text +d0; arg 4: text +f0

### `flyerBase`  (8 argument(s); first stock use in datflyer_cy_advo.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass Radar_Cross_Section Tech_Level Combat_Value

Read as: arg 1: whole number +10; arg 2: text +14; arg 3: text +19; arg 4: number +58; arg 5: number +5c; arg 6: number +68; arg 7: whole number +64; arg 8: number +60

### `flyerColl`  (4 argument(s); first stock use in datflyer_cy_advo.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1: number +48; arg 2: number +4c; arg 3: number +50; arg 4: number +20c

### `flyerCpit`  (3 argument(s); first stock use in datflyer_cy_advo.cs)

    offsetX offsetY offsetZ

Read as: arg 1: number +3c; arg 2: number +40; arg 3: number +44

### `flyerExhaust`  (3 argument(s); first stock use in datflyer_cy_drop.cs)

    ExhaustShapeT ExhaustShapeNT Number_of_sources

Read as: arg 1: text +188; arg 2: text +1a8

### `flyerExhaustOffset`  (4 argument(s); first stock use in datflyer_tr_conv.cs)

    (no column comment in the stock file)

Read as: arg 2: number +1cc; arg 3: number +1d0; arg 4: number +1d4

### `flyerNav`  (5 argument(s); first stock use in datflyer_cy_advo.cs)

    maxLean maxBank taxiRange shortRange mediumRange

Read as: arg 1: number +230; arg 2: number +234; arg 3: number +238; arg 4: number +23c; arg 5: number +240

### `flyerPos`  (6 argument(s); first stock use in datflyer_cy_advo.cs)

    maxPosAcc thrustMultiple maxLiftVel maxFallVel maxFlyVel fastLean (all_m/s)

Read as: arg 1: number +70; arg 2: number +22c; arg 3: number +210; arg 4: number +214; arg 5: number +218; arg 6: number +21c

### `flyerRot`  (3 argument(s); first stock use in datflyer_cy_advo.cs)

    maxRotXVel maxRotYVel maxRotZVel

Read as: arg 1: number +220; arg 2: number +224; arg 3: number +228

### `flyerSound`  (4 argument(s); first stock use in datflyer_cy_advo.cs)

    flyerSound(startup,shutdown,fly,damagedFly);

Read as: arg 1: whole number +1fc; arg 2: whole number +200; arg 3: whole number +204; arg 4: whole number +208

### `genericDrone`  (1 argument(s); first stock use in datdrone_rb_ammo.cs)

    (no column comment in the stock file)

### `HardPointDamage`  (1 argument(s); first stock use in datherc_ha_apoc.cs)

    (no column comment in the stock file)

Read as: arg 1: number +10

### `hardPointSpecial`  (1 argument(s); first stock use in datflyer_tr_bans.cs)

    (no column comment in the stock file)

Read as: arg 1: whole number +58

### `hercAI`  (3 or 4 argument(s); first stock use in datherc_ca_basl.cs)

    fireBayesNetName

Read as: arg 1: text +90; arg 2: text +b0; arg 3: text +d0; arg 4: text +f0

### `hercAnim`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    toStandVel toRunVel toFastRunVel toFastTurnVel(deg/s)

Read as: arg 1 toStandVel: number +188; arg 2 toRunVel: number +18c; arg 3 toFastRunVel: number +190; arg 4 toFastTurnVel(deg/s): number +194

### `hercBase`  (8 argument(s); first stock use in datherc_ca_basl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1: whole number +10; arg 2: text +14; arg 3: text +19; arg 4: number +58; arg 5: number +5c; arg 6: number +68; arg 7: whole number +64; arg 8: number +60

### `hercColl`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1 sphOffstX: number +48; arg 2 sphOffstY: number +4c; arg 3 sphOffstZ: number +50; arg 4 sphereRad: number +54

### `hercCpit`  (3 argument(s); first stock use in datherc_ca_basl.cs)

    offsetX offsetY offsetZ

Read as: arg 1 offsetX: number +3c; arg 2 offsetY: number +40; arg 3 offsetZ: number +44

### `hercFootprint`  (1 argument(s); first stock use in datherc_cy_adju.cs)

    Special Footprint type

Read as: arg 1: whole number +1a4

### `hercPos`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1: number +70; arg 2: number +78; arg 3: number +7c; arg 4: number +80

### `hercRot`  (3 argument(s); first stock use in datherc_ca_basl.cs)

    minRotVel maxRVSlow maxRVFast (all_deg/s)

Read as: arg 1: number +84; arg 2: number +88; arg 3: number +8c

### `newComponent`  (5 argument(s); first stock use in datdrone_cy_jamm.cs)

    Internal Components
    id type parent max_dmg identity_tag

Read as: arg 1 id: read, store not found; arg 2 type: read, store not found; arg 3 parent: read through a function +8; arg 4 max_dmg: number +10; arg 5 identity_tag: whole number +c

### `newConfiguration`  (3 argument(s); first stock use in datdrone_cy_jamm.cs)

    Armor Components

Read as: arg 1 containee: read, store not found; arg 2 container: read, store not found; arg 3 percent/100: number +8

### `newHardPoint`  (11 argument(s); first stock use in datflyer_kn_bans.cs)

    Hard Points
    (sizes:SMLX sides:TBLR) Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X___ Y___ Z___ min__ max_ min__ max__

Read as: arg 1: read, store not found; arg 2: letter +4; arg 3: letter +8; arg 4: read, store not found; arg 5: read, store not found; arg 6: read, store not found; arg 7: read, store not found; arg 8: read, store not found; arg 9: read, store not found; arg 10: read, store not found; arg 11: read, store not found

### `newHardPointExt`  (11 argument(s); first stock use in datturret.cs)

    Hard Points (sizes:SMLX sides:TBLR)
    Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X____ Y___ Z___ min__ max_ min__ max__

Read as: arg 1: read, store not found; arg 2: letter +4; arg 3: letter +8; arg 4: text +14; arg 5: read, store not found; arg 6: read, store not found; arg 7: read, store not found; arg 8: read, store not found; arg 9: read, store not found; arg 10: read, store not found; arg 11: read, store not found

### `newMountPoint`  (4 or 5 or 6 or 10 or 11 or 16 or 17 or 19 or 20 argument(s); first stock use in datdrone_cy_jamm.cs)

    id size Dmg_Parent Allowed_Mountables

Read as: arg 1 id: read, store not found; arg 2 size: letter +4; arg 3 Dmg_Parent: read through a function +8; arg 4 Allowed_Mountables: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop; arg 9: read in a loop; arg 10: read in a loop; arg 11: read in a loop

### `tankAI`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    fireBayesNetName

Read as: arg 1: text +90; arg 2: text +b0; arg 3: text +d0; arg 4: text +f0

### `tankAnim`  (2 argument(s); first stock use in dattank_cy_artl.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Read as: arg 1 TreadAnim_Rot_Coeff: number +18c; arg 2 Tread_Anim_Pos_Coeff: number +190

### `tankBase`  (8 argument(s); first stock use in dattank_cy_artl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Read as: arg 1: whole number +10; arg 2: text +14; arg 3: text +14; arg 4: number +58; arg 5: number +5c; arg 6: number +68; arg 7: whole number +64; arg 8: number +60

### `tankColl`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Read as: arg 1: number +48; arg 2: number +4c; arg 3: number +50; arg 4: number +54

### `tankCpit`  (3 argument(s); first stock use in dattank_cy_artl.cs)

    offsetX offsetY offsetZ

Read as: arg 1: number +3c; arg 2: number +40; arg 3: number +44

### `tankPos`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Read as: arg 1: number +70; arg 2: number +78; arg 3: number +7c; arg 4: number +80

### `tankRot`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Read as: arg 1: number +84; arg 2: number +88; arg 3: number +8c; arg 4: number +188

### `tankSlide`  (1 argument(s); first stock use in dattank_ha_pred.cs)

    slide_coeff, 1= no slide (normal tank), 0= pure slide (hovercraft)

Read as: arg 1: number +19c

### `tankSound`  (2 argument(s); first stock use in dattank_cy_artl.cs)

    engine_sound_tag has_thrusters

Read as: arg 1 engine_sound_tag: whole number +1a0; arg 2 has_thrusters: letter +1a4

### `translucentCockpit`  (0 argument(s); first stock use in datherc_cin_apoc.cs)

    (no column comment in the stock file)

### `vehicleArtillery`  (1 argument(s); first stock use in dattank_cy_artl.cs)

    (no column comment in the stock file)

Read as: arg 1: never read

### `vehiclePilotable`  (1 argument(s); first stock use in datflyer_kn_bans.cs)

    datFlyer_kn_bans.cs
    Knights Banshee

Read as: arg 1: letter +d

## Weapons and projectiles

### `NewBeam`  (32 or 33 argument(s); first stock use in datprojectile.cs)

    beams are potentially tracking, non-animating projectiles that are not affected by gravity. They may face the camera -- if not, will face the firing vehicle's up vector
    useful for mocking up energy // beams, at present, can't glow //modify damage only in summary sheet
    Modify Range only in summary sheet //Modify Velocity only in summary sheet // Modify S,T,U,V rows only in Summary Sheet
    Abbr Id Range Beam Length Seg Length Target Track Turn Jitter Velocity Psuedo Mass Damage Var% Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Near Width Far Width Bitmap 

Read as: arg 3: number +6c; arg 4: number +f8; arg 6: letter +108; arg 7: number +10c; arg 8: number +110; arg 9: number +60; arg 10: number +68; arg 12: number +94; arg 13: number +140; arg 14: number +144; arg 15: number +148; arg 16: number +14c; arg 17: number +150; arg 18: number +154; arg 19: number +158; arg 20: number +15c; arg 21: number +160; arg 22: letter +7b; arg 23: number +9c; arg 24: number +a0; arg 25: text +a5; arg 26: text +a5; arg 30: number +f4; arg 31: whole number +44; arg 32: whole number +48; arg 33: whole number +4c

### `newBomb`  (19 argument(s); first stock use in datprojectile.cs)

    some notes on bombs
    bombs are potentially tracking, non-accelerating, animating projectiles. They are launched with zero velocity and accelerate only due to gravity
    Abbr Id TermVel Pseudo Mass Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Shape Transparent Shape Impaact Id Shield ImpactId

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 TermVel: number +64; arg 4 Pseudo Mass: number +68; arg 5 Damage: number +120; arg 6 Blast R: number +140; arg 7 Concussion %: number +144; arg 8 Elec %: number +148; arg 9 Therm%: number +14c; arg 10 Spec %: number +150; arg 11 Passthru Shield: number +154; arg 12 Passthru Armor: number +158; arg 13 Effect v. Shield: number +15c; arg 14 Effect v. Armor: number +160; arg 15 Turn Rate: number +10c; arg 16 Shape: text +4; arg 17 Transparent Shape: text +24; arg 18 Impaact Id: whole number +44; arg 19 Shield ImpactId: whole number +48; arg 20: whole number +4c

### `newBullet`  (23 or 24 argument(s); first stock use in datprojectile.cs)

    some notes on bullets
    bullets are non-tracking, non-animating projectiles that are affected by gravity. They never face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Shape Transparent Shape ImpactId Shield ImpactId TerrainImpact

Read as: arg 1: never read; arg 2: read, store not found; arg 3: number +60; arg 4: number +6c; arg 5: number +68; arg 6: number +80; arg 7: read, store not found; arg 8: read, store not found; arg 9: read, store not found; arg 10: number +120; arg 11: number +140; arg 12: number +144; arg 13: number +148; arg 14: number +14c; arg 15: number +150; arg 16: number +154; arg 17: number +158; arg 18: number +15c; arg 19: number +160; arg 20: text +4; arg 21: text +24; arg 22: whole number +44; arg 23: whole number +48; arg 24: whole number +4c

### `NewEnergy`  (24 or 25 argument(s); first stock use in datprojectile.cs)

    some notes on energy
    energy are non-tracking, animating projectiles that are not affected by gravity. They may face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Radius Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Shape Transparent Shape ImpactId Shield Imp

Read as: arg 3: number +60; arg 4: number +6c; arg 5: number +68; arg 6: number +80; arg 10: number +120; arg 11: number +140; arg 12: number +144; arg 13: number +148; arg 14: number +14c; arg 15: number +150; arg 16: number +154; arg 17: number +158; arg 18: number +15c; arg 19: number +160; arg 20: letter +7b; arg 21: text +4; arg 22: text +24; arg 23: whole number +44; arg 24: whole number +48; arg 25: whole number +4c

### `newMine`  (25 argument(s); first stock use in datprojectile.cs)

    some notes on mines
    mines are potentially tracking and accelerating, animating projectiles that are affected by gravity. Their velocity is zeroed when they hit the ground
    Abbr Id StartVel TermVel Accel Duration Arming Delay Pseudo Mass Proximity Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Cruise Envelope Shape Transparent Shape Im

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 StartVel: number +60; arg 4 TermVel: number +64; arg 5 Accel: number +5c; arg 6 Duration: number +74; arg 7 Arming Delay: number +12c; arg 8 Pseudo Mass: number +68; arg 9 Proximity: number +124; arg 10 Damage: number +120; arg 11 Blast R: number +140; arg 12 Concussion %: number +144; arg 13 Elec %: number +148; arg 14 Therm%: number +14c; arg 15 Spec %: number +150; arg 16 Passthru Shield: number +154; arg 17 Passthru Armor: number +158; arg 18 Effect v. Shield: number +15c; arg 19 Effect v. Armor: number +160; arg 20 Turn Rate: number +10c; arg 21 Cruise Envelope: number +13c; arg 22 Shape: text +4; arg 23 Transparent Shape: text +24; arg 24 Impaact Id: whole number +44; arg 25 Shield ImpactId: whole number +48; arg 26: whole number +4c

### `newMissile`  (35 argument(s); first stock use in datprojectile.cs)

    some notes on missiles
    missiles are tracking, animating projectiles that are essentially unaffected by gravity. They never face the camera
    Modify Range only in summary sheet //modify damage only in summary sheet
    Abbr Id StartVel TermVel Accel Range Min Range Pseudo Mass GlowRng Glow Color (R) (G) (B) Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Track Type Turn Rate 1 Rate1 Timeout 

Read as: arg 1 Abbr: never read; arg 2 Id: read, store not found; arg 3 StartVel: number +60; arg 4 TermVel: number +64; arg 5 Accel: number +5c; arg 6 Range: number +6c; arg 7 Min Range: number +70; arg 8 Pseudo Mass: number +68; arg 9 GlowRng: number +80; arg 10 Glow Color (R): read, store not found; arg 11 (G): read, store not found; arg 12 (B): read, store not found; arg 13 Damage: number +120; arg 14 Blast R: number +140; arg 15 Concussion %: number +144; arg 16 Elec %: number +148; arg 17 Therm%: number +14c; arg 18 Spec %: number +150; arg 19 Passthru Shield: number +154; arg 20 Passthru Armor: number +158; arg 21 Effect v. Shield: number +15c; arg 22 Effect v. Armor: number +160; arg 23 Track Type: letter +10a; arg 24 Turn Rate 1: number +10c; arg 25 Rate1 Timeout: number +118; arg 26 Turn Rate2: number +110; arg 27 Cruising: letter +136; arg 28 Cruise Hug Terrain: letter +138; arg 29 Cruise Envelope: number +13c; arg 30 Burn Fuel While Unarmed: letter +7a; arg 31 Explode on Miss: letter +11c; arg 32 Shape: text +4; arg 33 Transparent Shape: text +24; arg 34 Impaact Id: whole number +44; arg 35 Shield ImpactId: whole number +48; arg 36: whole number +4c

### `newWeapon`  (6 or 7 argument(s); first stock use in datweapon.cs)

    Laser { common }
    Id Shape Size Sound_Tag Damage Tech Base Description Tag

Read as: arg 1 Id: read, store not found; arg 2 Shape: text +ac; arg 3 Size: letter +a4; arg 4 Sound_Tag: whole number +98; arg 5 Damage: number +cc; arg 6 Tech Base: letter +94; arg 7 Description Tag: whole number +90

### `weaponAmmo`  (4 argument(s); first stock use in datweapon.cs)

    projectileId maxAmmo startAmmo roundsPerVolley

Read as: arg 1 projectileId: whole number +a8; arg 2 maxAmmo: whole number +134; arg 3 startAmmo: whole number +130; arg 4 roundsPerVolley: whole number +138

### `weaponEnergy`  (3 argument(s); first stock use in datweapon.cs)

    projectileId Charge_limit Charge_rate

Read as: arg 1 projectileId: whole number +a8; arg 2 Charge_limit: number +13c; arg 3 Charge_rate: number +140

### `weaponGeneral`  (3 argument(s); first stock use in datweapon.cs)

    Reload/anim_time Lock_time Converge

Read as: arg 1 Reload/anim_time: number +d0; arg 2 Lock_time: number +12c; arg 3 Converge: letter +d6; arg 4: letter +d7

### `weaponInfo1`  (6 argument(s); first stock use in datweapon.cs)

    ShortName_tag Longname_tag SmallBmp SmDisabledBmp LargeBmp LgDisabledBmp

Read as: arg 1 ShortName_tag: whole number +9c; arg 2 Longname_tag: whole number +a0; arg 3 SmallBmp: text +10; arg 4 SmDisabledBmp: text +30; arg 5 LargeBmp: text +50; arg 6 LgDisabledBmp: text +70

### `weaponInfo2`  (3 argument(s); first stock use in datweapon.cs)

    Techlevel CombatValue Mass

Read as: arg 1 Techlevel: whole number +4; arg 2 CombatValue: number +8; arg 3 Mass: number +c

### `weaponMuzzle`  (7 argument(s); first stock use in datweapon.cs)

    MuzzleShape Trans MuzzleShape FaceCamera FlashColor (R) (G) (B) FlashRange

Read as: arg 1 MuzzleShape: text +d9; arg 2 Trans MuzzleShape: text +f9; arg 3 FaceCamera: letter +119; arg 4 FlashColor (R): read, store not found; arg 5 (G): read, store not found; arg 6 (B): read, store not found; arg 7 FlashRange: number +128

### `weaponShot`  (3 or 4 argument(s); first stock use in datweapon.cs)

    FireOffset (X) (Y) (Z) FireTime

Read as: arg 1: read, store not found; arg 2: read, store not found; arg 3: read, store not found; arg 4: number +154

## Turrets

### `humanLaser`  (0 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

### `humanMissile`  (0 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

### `newTurret`  (1 argument(s); first stock use in datturret.cs)

    Identity_Tag |Shape |Hulk |RadarXsection |turretVel |teamId
    |activateDist |checkFreq |numHardpts

Read as: arg 1: read, store not found

### `turretAI`  (1 argument(s); first stock use in datturret.cs)

    fireBayesNetworkName

Read as: arg 1: text +8

### `turretBase`  (10 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

Read as: arg 1: whole number +4; arg 2: text +8; arg 3: text +8; arg 4: whole number (kept as a float) +10; arg 5: number +14; arg 6: number +18; arg 7: number +1c; arg 8: read, store not found; arg 9: whole number +28; arg 10: read, store not found

## Components

### `armorInfo1`  (7 argument(s); first stock use in datarmor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number +a8; arg 2 LongName_tag: whole number +ac; arg 3 SmallBmp: text +25; arg 4 SmallDisBmp: text +25; arg 5 LargeBmp: text +25; arg 6 LargeDisBMP: text +25; arg 7 Description Tag: whole number +20

### `armorInfo2`  (6 argument(s); first stock use in datarmor.cs)

    Tech Level Tech Base Combat Value Density Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Density: number +1c; arg 5 Mountpoint Size: letter +8; arg 6 Damage: number +c

### `armorInfospecial`  (3 argument(s); first stock use in datarmor.cs)

    Projectile_ID Shrug Effective

Read as: arg 2: number +d8; arg 3: number +dc

### `engineInfo1`  (7 argument(s); first stock use in datengine.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Read as: arg 1: whole number +a8; arg 2: whole number +ac; arg 3: text +25; arg 4: text +25; arg 5: text +25; arg 6: text +25; arg 7: whole number +20

### `engineInfo2`  (6 argument(s); first stock use in datengine.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Mass: number +1c; arg 5 Mountpoint Size: letter +8; arg 6 Damage: number +c

### `mountInfo1`  (7 argument(s); first stock use in datintmounts.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description tag

Read as: arg 1: whole number +a8; arg 2: whole number +ac; arg 3: text +25; arg 4: text +25; arg 5: text +25; arg 6: text +25; arg 7: whole number +20

### `mountInfo2`  (6 argument(s); first stock use in datintmounts.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Mass: number +1c; arg 5 Mountpoint Size: letter +8; arg 6 Damage: number +c

### `newAmplifier`  (3 argument(s); first stock use in datintmounts.cs)

    Shield Amplifier (increases shield constant)
    id Type multiplier

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 multiplier: number +b4

### `newArmor`  (11 argument(s); first stock use in datarmor.cs)

    Armor ids 926-950
    Tech base H = Human, C = Cybrid, A = All, X = Alien
    Armor Carbon Fiber
    id Type Con_shrug Elec_shrug Thrm_shrug Con_eff Elec_eff Thrm_eff RCS_MOD reAlloc_rate regen_rate

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Con_shrug: number +b4; arg 4 Elec_shrug: number +c0; arg 5 Thrm_shrug: number +cc; arg 6 Con_eff: number +b8; arg 7 Elec_eff: number +c4; arg 8 Thrm_eff: number +d0; arg 9 RCS_MOD: number +154; arg 10 reAlloc_rate: number +158; arg 11 regen_rate: number +15c

### `newBattery`  (3 argument(s); first stock use in datintmounts.cs)

    Extra Battery
    id Type Capacity

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Capacity: number +b4

### `newBooster`  (6 argument(s); first stock use in datintmounts.cs)

    Rocket Booster
    id Type boostRatio energyCapacity burnRate chargeRate

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function +4; arg 3 boostRatio: number +b4; arg 4 energyCapacity: number +b8; arg 5 burnRate: number +bc; arg 6 chargeRate: number +c0

### `newCapacitor`  (5 argument(s); first stock use in datintmounts.cs)

    Shield Capacitor
    id Type capacity chargeRate selfDamage

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function +4; arg 3 capacity: number +b4; arg 4 chargeRate: number +b8; arg 5 selfDamage: number +bc

### `newCloak`  (6 argument(s); first stock use in datintmounts.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage
    mountInfo2 ( 1 , A , 100 , 1.0 , S , 500 );
    Chameleon
    id rating dmg_amt_glitch glitch_coef dmg_amt_fail fail_coef

Read as: arg 1 id: read, store not found; arg 2 rating: number +b4; arg 3 dmg_amt_glitch: number +b8; arg 4 glitch_coef: number +bc; arg 5 dmg_amt_fail: number +c0; arg 6 fail_coef: number +c4

### `newComputer`  (8 argument(s); first stock use in datintmounts.cs)

    Human Basic Computer newComputer(id,type,zoom, scanRange, leadIndicator, targetLabels,targetClosest,autoTarget);
    id Type zoom scanRange Lead Indicator targetLabels targetClosest autoTarget

Read as: arg 2: read through a function +4; arg 3: number +b4; arg 4: number +b8; arg 5: number +bc; arg 6: number +c0; arg 7: number +c4; arg 8: number +c8

### `newECM`  (6 argument(s); first stock use in datintmounts.cs)

    Notes about jammers: Jamming chance is applied once per second. Value in the jamming chance field is the maximum chance attained at a distance of zero.
    Jamming chance falls with the square of distance
    Guardian ECM
    id Type ECM Rating ChargeRate JammingDistance JammingChance

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 ECM Rating: number +c0; arg 4 ChargeRate: number +bc; arg 5 JammingDistance: number +b4; arg 6 JammingChance: number +b8

### `newEngine`  (4 argument(s); first stock use in datengine.cs)

    Tech Level Combat Value Mass Mountpoint_Size Damage
    engineInfo2
    Human Light Vehicle Engine
    id Vel_Rating Accel_Rating Accel@Max_V

Read as: arg 1 id: read, store not found; arg 2 Vel_Rating: number +b4; arg 3 Accel_Rating: number +b8; arg 4 Accel@Max_V: number +bc

### `newModulator`  (3 argument(s); first stock use in datintmounts.cs)

    Shield Modulator FocusBoost determines relative effectiveness of shields front to back. Valid values are 0-1. 1==2x effective front, 1/2 rear.
    id Type FocusBoost

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 FocusBoost: number +b4

### `newMountable`  (2 argument(s); first stock use in datintmounts.cs)

    Laser Targeting Module
    id Type

Read as: arg 1 id: read, store not found; arg 2 Type: read through a function +4

### `newReactor`  (4 argument(s); first stock use in datreactor.cs)

    Reactor data script
    Reactor id numbers: 200-299 IMPORTANT: ONLY MODIFY DATA PARAMETERS IN SUMMARY SHEET
    Human Micro Reactor
    id Output Battery Meltdown

Read as: arg 1 id: read, store not found; arg 2 Output: number +b4; arg 3 Battery: number +b8; arg 4 Meltdown: whole number (kept as a float) +c0

### `newRepair`  (4 argument(s); first stock use in datintmounts.cs)

    NanoRepair
    id Type Repair Rate Energy Drain

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Repair Rate: number +b4; arg 4 Energy Drain: number +b8

### `newSensor`  (2 argument(s); first stock use in datsensor.cs)

    Sensor ID numbers: 400-499
    IMPORTANT: ONLY MODIFY DATA PARAMETERS IN SUMMARY SHEET
    Basic Human Sensor
    id Sweep_Time

Read as: arg 1 id: read, store not found; arg 2 Sweep_Time: number +b4

### `newShield`  (5 argument(s); first stock use in datshield.cs)

    Shield id numbers: 300-399
    IMPORTANT: ONLY MODIFY DATA IN SUMMARY SHEET
    Human Standard Shield
    id chargeLimit chargeRate decay time constant

Read as: arg 1 id: read, store not found; arg 2 chargeLimit: number +b4; arg 3 chargeRate: number +b8; arg 4 decay time: number +bc; arg 5 constant: number +c0

### `newThermal`  (6 argument(s); first stock use in datintmounts.cs)

    Thermal Diffuser
    id Type Rating ChargeRate JammingDistance JammingChance

Read as: arg 1 id: read, store not found; arg 2 Type: never read; arg 3 Rating: number +c0; arg 4 ChargeRate: number +bc; arg 5 JammingDistance: number +b4; arg 6 JammingChance: number +b8

### `reactorInfo1`  (7 argument(s); first stock use in datreactor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Read as: arg 1: whole number +a8; arg 2: whole number +ac; arg 3: text +25; arg 4: text +25; arg 5: text +25; arg 6: text +25; arg 7: whole number +20

### `reactorInfo2`  (6 argument(s); first stock use in datreactor.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Mass: number +1c; arg 5 MountPoint_Size: letter +8; arg 6 Damage: number +c

### `sensorInfo1`  (7 argument(s); first stock use in datsensor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number +a8; arg 2 LongName_tag: whole number +ac; arg 3 SmallBmp: text +25; arg 4 SmallDisBmp: text +25; arg 5 LargeBmp: text +25; arg 6 LargeDisBMP: text +25; arg 7 Description Tag: whole number +20

### `sensorInfo2`  (6 argument(s); first stock use in datsensor.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Mass: number +1c; arg 5 Mountpoint Size: letter +8; arg 6 Damage: number +c

### `sensorMode`  (13 argument(s); first stock use in datsensor.cs)

    [a/p] base range shutdown squat stop slow fast activ camo jam shld tjam

Read as: arg 1 [a/p]: read, store not found; arg 2 base: number +0; arg 3 range: number +4; arg 4 shutdown: number +8; arg 5 squat: number +c; arg 6 stop: number +10; arg 7 slow: number +14; arg 8 fast: number +18; arg 9 activ: number +1c; arg 10 camo: number +20; arg 11 jam: number +24; arg 12 shld: number +28; arg 13 tjam: number +2c

### `shieldInfo1`  (7 argument(s); first stock use in datshield.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Read as: arg 1 ShortName_tag: whole number +a8; arg 2 LongName_tag: whole number +ac; arg 3 SmallBmp: text +25; arg 4 SmallDisBmp: text +25; arg 5 LargeBmp: text +25; arg 6 LargeDisBMP: text +25; arg 7 Description Tag: whole number +20

### `shieldInfo2`  (6 argument(s); first stock use in datshield.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Read as: arg 1 Tech Level: whole number +10; arg 2 Tech Base: letter +14; arg 3 Combat Value: number +18; arg 4 Mass: number +1c; arg 5 MountPoint_Size: letter +8; arg 6 Damage: number +c

## Other

### `newFormation`  (4 or 7 or 10 or 13 or 16 or 19 or 22 or 25 or 28 or 31 argument(s); first stock use in datformation.cs)

    generic attack formations

Read as: arg 1: text +10; arg 2: read in a loop; arg 3: read in a loop; arg 4: read in a loop; arg 5: read in a loop; arg 6: read in a loop; arg 7: read in a loop; arg 8: read in a loop; arg 9: read in a loop; arg 10: read in a loop; arg 11: read in a loop; arg 12: read in a loop; arg 13: read in a loop; arg 14: read in a loop; arg 15: read in a loop; arg 16: read in a loop; arg 17: read in a loop; arg 18: read in a loop; arg 19: read in a loop; arg 20: read in a loop; arg 21: read in a loop; arg 22: read in a loop; arg 23: read in a loop; arg 24: read in a loop; arg 25: read in a loop; arg 26: read in a loop; arg 27: read in a loop; arg 28: read in a loop; arg 29: read in a loop; arg 30: read in a loop; arg 31: read in a loop
