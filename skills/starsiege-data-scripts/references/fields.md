# Data command fields

Generated from the stock data files and the traced record layouts; do not edit by hand. For each command: the column names from the comment line Dynamix left above its first stock use (the best description of each argument) [S], the argument counts the stock files use [S], and, where the handler was traced, the offset in the definition record each argument is stored at (useful only for reverse-engineering) [E].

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

### `defaultWeapons`  (1 or 2 or 3 or 4 or 6 argument(s); first stock use in datflyer_kn_bans.cs)

    (no column comment in the stock file)

### `droneAnim`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Stored as: arg 1 TreadAnim_Rot_Coeff → +0x18c float; arg 2 Tread_Anim_Pos_Coeff → +0x190 float

### `droneBase`  (8 argument(s); first stock use in datdrone_cy_jamm.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Stored as: arg 1 Identity_Tag → +0x10 int32; arg 4 Mass → +0x58 float; arg 5 MaxMass → +0x5c float; arg 6 RCS → +0x68 float; arg 7 Tech_Level → +0x64 int32; arg 8 Combat_Value → +0x60 float

### `droneColl`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Stored as: arg 1 sphOffstX → +0x48 float; arg 2 sphOffstY → +0x4c float; arg 3 sphOffstZ → +0x50 float; arg 4 sphereRad → +0x54 float

### `droneExplosion`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    (no column comment in the stock file)

Stored as: arg 2 ? → +0x114 float

### `dronePos`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Stored as: arg 1 maxPosAcc → +0x70 float; arg 2 minPosVel → +0x78 float; arg 3 maxForPosVel → +0x7c float; arg 4 maxRevPosVel → +0x80 float

### `droneRot`  (4 argument(s); first stock use in datdrone_cy_jamm.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Stored as: arg 1 minRotVel → +0x84 float; arg 2 maxRVSlow → +0x88 float; arg 3 maxRVFast → +0x8c float; arg 4 maxRVTurret → +0x188 float

### `droneSound`  (2 argument(s); first stock use in datdrone_cy_jamm.cs)

    engine_sound_tag has_thrusters

Stored as: arg 1 engine_sound_tag → +0x1a0 int32

### `flyerAI`  (1 argument(s); first stock use in datflyer_cy_advo.cs)

    (no column comment in the stock file)

### `flyerBase`  (8 argument(s); first stock use in datflyer_cy_advo.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass Radar_Cross_Section Tech_Level Combat_Value

Stored as: arg 1 Identity_Tag → +0x10 int32; arg 4 MaxMass → +0x58 float; arg 5 Radar_Cross_Section → +0x5c float; arg 6 Tech_Level → +0x68 float; arg 7 Combat_Value → +0x64 int32; arg 8 Combat_Value → +0x60 float

### `flyerColl`  (4 argument(s); first stock use in datflyer_cy_advo.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Stored as: arg 1 sphOffstX → +0x48 float; arg 2 sphOffstY → +0x4c float; arg 3 sphOffstZ → +0x50 float; arg 4 sphereRad → +0x20c float

### `flyerCpit`  (3 argument(s); first stock use in datflyer_cy_advo.cs)

    offsetX offsetY offsetZ

Stored as: arg 1 offsetX → +0x3c float; arg 2 offsetY → +0x40 float; arg 3 offsetZ → +0x44 float

### `flyerExhaust`  (3 argument(s); first stock use in datflyer_cy_drop.cs)

    ExhaustShapeT ExhaustShapeNT Number_of_sources

### `flyerExhaustOffset`  (4 argument(s); first stock use in datflyer_tr_conv.cs)

    (no column comment in the stock file)

### `flyerNav`  (5 argument(s); first stock use in datflyer_cy_advo.cs)

    maxLean maxBank taxiRange shortRange mediumRange

Stored as: arg 1 maxLean → +0x230 float; arg 2 maxBank → +0x234 float; arg 3 taxiRange → +0x238 float; arg 4 shortRange → +0x23c float; arg 5 mediumRange → +0x240 float

### `flyerPos`  (6 argument(s); first stock use in datflyer_cy_advo.cs)

    maxPosAcc thrustMultiple maxLiftVel maxFallVel maxFlyVel fastLean (all_m/s)

Stored as: arg 1 maxPosAcc → +0x70 float; arg 2 thrustMultiple → +0x22c float; arg 3 maxLiftVel → +0x210 float; arg 4 maxFallVel → +0x214 float; arg 5 maxFlyVel → +0x218 float; arg 6 fastLean → +0x21c float

### `flyerRot`  (3 argument(s); first stock use in datflyer_cy_advo.cs)

    maxRotXVel maxRotYVel maxRotZVel

Stored as: arg 1 maxRotXVel → +0x220 float; arg 2 maxRotYVel → +0x224 float; arg 3 maxRotZVel → +0x228 float

### `flyerSound`  (4 argument(s); first stock use in datflyer_cy_advo.cs)

    flyerSound(startup,shutdown,fly,damagedFly);

Stored as: arg 1 ? → +0x1fc int32; arg 2 ? → +0x200 int32; arg 3 ? → +0x204 int32; arg 4 ? → +0x208 int32

### `genericDrone`  (1 argument(s); first stock use in datdrone_rb_ammo.cs)

    (no column comment in the stock file)

### `HardPointDamage`  (1 argument(s); first stock use in datherc_ha_apoc.cs)

    (no column comment in the stock file)

Stored as: arg 1 ? → +0x10 float

### `hardPointSpecial`  (1 argument(s); first stock use in datflyer_tr_bans.cs)

    (no column comment in the stock file)

Stored as: arg 1 ? → +0x58 int32

### `hercAI`  (3 or 4 argument(s); first stock use in datherc_ca_basl.cs)

    fireBayesNetName

### `hercAnim`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    toStandVel toRunVel toFastRunVel toFastTurnVel(deg/s)

Stored as: arg 1 toStandVel → +0x188 float; arg 2 toRunVel → +0x18c float; arg 3 toFastRunVel → +0x190 float; arg 4 toFastTurnVel → +0x194 float

### `hercBase`  (8 argument(s); first stock use in datherc_ca_basl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Stored as: arg 1 Identity_Tag → +0x10 int32; arg 4 Mass → +0x58 float; arg 5 MaxMass → +0x5c float; arg 6 RCS → +0x68 float; arg 7 Tech_Level → +0x64 int32; arg 8 Combat_Value → +0x60 float

### `hercColl`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Stored as: arg 1 sphOffstX → +0x48 float; arg 2 sphOffstY → +0x4c float; arg 3 sphOffstZ → +0x50 float; arg 4 sphereRad → +0x54 float

### `hercCpit`  (3 argument(s); first stock use in datherc_ca_basl.cs)

    offsetX offsetY offsetZ

Stored as: arg 1 offsetX → +0x3c float; arg 2 offsetY → +0x40 float; arg 3 offsetZ → +0x44 float

### `hercFootprint`  (1 argument(s); first stock use in datherc_cy_adju.cs)

    Special Footprint type

Stored as: arg 1 Special → +0x1a4 int32

### `hercPos`  (4 argument(s); first stock use in datherc_ca_basl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Stored as: arg 1 maxPosAcc → +0x70 float; arg 2 minPosVel → +0x78 float; arg 3 maxForPosVel → +0x7c float; arg 4 maxRevPosVel → +0x80 float

### `hercRot`  (3 argument(s); first stock use in datherc_ca_basl.cs)

    minRotVel maxRVSlow maxRVFast (all_deg/s)

Stored as: arg 1 minRotVel → +0x84 float; arg 2 maxRVSlow → +0x88 float; arg 3 maxRVFast → +0x8c float

### `newComponent`  (5 argument(s); first stock use in datdrone_cy_jamm.cs)

    Internal Components
    id type parent max_dmg identity_tag

### `newConfiguration`  (3 argument(s); first stock use in datdrone_cy_jamm.cs)

    Armor Components

### `newHardPoint`  (11 argument(s); first stock use in datflyer_kn_bans.cs)

    Hard Points
    (sizes:SMLX sides:TBLR) Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X___ Y___ Z___ min__ max_ min__ max__

### `newHardPointExt`  (11 argument(s); first stock use in datturret.cs)

    Hard Points (sizes:SMLX sides:TBLR)
    Dmg Offset_fm_Node X_rot_rnge Z_rot_rnge
    id size side Prnt X____ Y___ Z___ min__ max_ min__ max__

### `newMountPoint`  (4 or 5 or 6 or 10 or 11 or 16 or 17 or 19 or 20 argument(s); first stock use in datdrone_cy_jamm.cs)

    id size Dmg_Parent Allowed_Mountables

### `tankAI`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    fireBayesNetName

### `tankAnim`  (2 argument(s); first stock use in dattank_cy_artl.cs)

    TreadAnim_Rot_Coeff Tread_Anim_Pos_Coeff

Stored as: arg 1 TreadAnim_Rot_Coeff → +0x18c float; arg 2 Tread_Anim_Pos_Coeff → +0x190 float

### `tankBase`  (8 argument(s); first stock use in dattank_cy_artl.cs)

    Identity_Tag Abbreviation Shape Mass MaxMass RCS Tech_Level Combat_Value

Stored as: arg 1 Identity_Tag → +0x10 int32; arg 4 Mass → +0x58 float; arg 5 MaxMass → +0x5c float; arg 6 RCS → +0x68 float; arg 7 Tech_Level → +0x64 int32; arg 8 Combat_Value → +0x60 float

### `tankColl`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    sphOffstX sphOffstY sphOffstZ sphereRad

Stored as: arg 1 sphOffstX → +0x48 float; arg 2 sphOffstY → +0x4c float; arg 3 sphOffstZ → +0x50 float; arg 4 sphereRad → +0x54 float

### `tankCpit`  (3 argument(s); first stock use in dattank_cy_artl.cs)

    offsetX offsetY offsetZ

Stored as: arg 1 offsetX → +0x3c float; arg 2 offsetY → +0x40 float; arg 3 offsetZ → +0x44 float

### `tankPos`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    maxPosAcc minPosVel maxForPosVel maxRevPosVel (all_m/s)

Stored as: arg 1 maxPosAcc → +0x70 float; arg 2 minPosVel → +0x78 float; arg 3 maxForPosVel → +0x7c float; arg 4 maxRevPosVel → +0x80 float

### `tankRot`  (4 argument(s); first stock use in dattank_cy_artl.cs)

    minRotVel maxRVSlow maxRVFast maxRVTurret (all_deg/s)

Stored as: arg 1 minRotVel → +0x84 float; arg 2 maxRVSlow → +0x88 float; arg 3 maxRVFast → +0x8c float; arg 4 maxRVTurret → +0x188 float

### `tankSlide`  (1 argument(s); first stock use in dattank_ha_pred.cs)

    slide_coeff, 1= no slide (normal tank), 0= pure slide (hovercraft)

Stored as: arg 1 no → +0x19c float

### `tankSound`  (2 argument(s); first stock use in dattank_cy_artl.cs)

    engine_sound_tag has_thrusters

Stored as: arg 1 engine_sound_tag → +0x1a0 int32

### `translucentCockpit`  (0 argument(s); first stock use in datherc_cin_apoc.cs)

    (no column comment in the stock file)

### `vehicleArtillery`  (1 argument(s); first stock use in dattank_cy_artl.cs)

    (no column comment in the stock file)

### `vehiclePilotable`  (1 argument(s); first stock use in datflyer_kn_bans.cs)

    datFlyer_kn_bans.cs
    Knights Banshee

## Weapons and projectiles

### `NewBeam`  (32 or 33 argument(s); first stock use in datprojectile.cs)

    beams are potentially tracking, non-animating projectiles that are not affected by gravity. They may face the camera -- if not, will face the firing vehicle's up vector
    useful for mocking up energy // beams, at present, can't glow //modify damage only in summary sheet
    Modify Range only in summary sheet //Modify Velocity only in summary sheet // Modify S,T,U,V rows only in Summary Sheet
    Abbr Id Range Beam Length Seg Length Target Track Turn Jitter Velocity Psuedo Mass Damage Var% Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Near Width Far Width Bitmap 

Stored as: arg 3 Range → +0x6c float; arg 4 Beam_Length → +0xf8 float; arg 7 Turn → +0x10c float; arg 8 Jitter → +0x110 float; arg 9 Velocity → +0x60 float; arg 10 Psuedo_Mass → +0x68 float; arg 12 Var% → +0x94 float; arg 13 Blast → +0x140 float; arg 14 Concussion_% → +0x144 float; arg 15 Elec_% → +0x148 float; arg 16 Therm_% → +0x14c float; arg 17 Spec_% → +0x150 float; arg 18 Passthru_Shield → +0x154 float; arg 19 Passthru_Armor → +0x158 float; arg 20 Effect_v_Shield → +0x15c float; arg 21 Effect_v_Armor → +0x160 float; arg 23 Near_Width → +0x9c float; arg 24 Far_Width → +0xa0 float; arg 25 Bitmap → +0x8 int32 (stricmp); arg 30 Alpha_Impact_ID → +0xf4 float; arg 31 Shield_Impact_Id → +0x44 int32; arg 32 Terrain_Impact_ID → +0x48 int32; arg 33 ? → +0x4c int32

### `newBomb`  (19 argument(s); first stock use in datprojectile.cs)

    some notes on bombs
    bombs are potentially tracking, non-accelerating, animating projectiles. They are launched with zero velocity and accelerate only due to gravity
    Abbr Id TermVel Pseudo Mass Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Shape Transparent Shape Impaact Id Shield ImpactId

Stored as: arg 3 TermVel → +0x64 float; arg 4 Pseudo_Mass → +0x68 float; arg 5 Damage → +0x120 float; arg 6 Blast_R → +0x140 float; arg 7 Concussion_% → +0x144 float; arg 8 Elec_% → +0x148 float; arg 9 Therm% → +0x14c float; arg 10 Spec_% → +0x150 float; arg 11 Passthru_Shield → +0x154 float; arg 12 Passthru_Armor → +0x158 float; arg 13 Effect_v_Shield → +0x15c float; arg 14 Effect_v_Armor → +0x160 float; arg 15 Turn_Rate → +0x10c float; arg 18 Impaact_Id → +0x44 int32; arg 19 Shield_ImpactId → +0x48 int32; arg 20 ? → +0x4c int32; arg 20 ? → +0x110 int32; arg 20 ? → +0x118 int32; arg 20 ? → +0x70 int32

### `newBullet`  (23 or 24 argument(s); first stock use in datprojectile.cs)

    some notes on bullets
    bullets are non-tracking, non-animating projectiles that are affected by gravity. They never face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Shape Transparent Shape ImpactId Shield ImpactId TerrainImpact

Stored as: arg 3 Veloc → +0x60 float; arg 4 Range → +0x6c float; arg 5 Pseudo_Mass → +0x68 float; arg 6 Glow_Range → +0x80 float; arg 10 Damage → +0x120 float; arg 11 Blast → +0x140 float; arg 12 Concussion_% → +0x144 float; arg 13 Elec_% → +0x148 float; arg 14 Therm_% → +0x14c float; arg 15 Spec_% → +0x150 float; arg 16 Passthru_Shield → +0x154 float; arg 17 Passthru_Armor → +0x158 float; arg 18 Effect_v_Shield → +0x15c float; arg 19 Effect_v_Armor → +0x160 float; arg 22 ImpactId → +0x44 int32; arg 23 Shield_ImpactId → +0x48 int32; arg 24 TerrainImpactId → +0x4c int32; arg 24 TerrainImpactId → +0x74 int32

### `NewEnergy`  (24 or 25 argument(s); first stock use in datprojectile.cs)

    some notes on energy
    energy are non-tracking, animating projectiles that are not affected by gravity. They may face the camera
    Modify Velocity & Range only in summary sheet //modify damage only in summary sheet
    Abbr Id Veloc Range Pseudo Mass Glow Range Glow Color (R) (G) (B) Damage Blast Radius Concussion % Elec % Therm % Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Face Camera Shape Transparent Shape ImpactId Shield Imp

Stored as: arg 3 Veloc → +0x60 float; arg 4 Range → +0x6c float; arg 5 Pseudo_Mass → +0x68 float; arg 6 Glow_Range → +0x80 float; arg 10 Damage → +0x120 float; arg 11 Blast_Radius → +0x140 float; arg 12 Concussion_% → +0x144 float; arg 13 Elec_% → +0x148 float; arg 14 Therm_% → +0x14c float; arg 15 Spec_% → +0x150 float; arg 16 Passthru_Shield → +0x154 float; arg 17 Passthru_Armor → +0x158 float; arg 18 Effect_v_Shield → +0x15c float; arg 19 Effect_v_Armor → +0x160 float; arg 23 ImpactId → +0x44 int32; arg 24 Shield_ImpactId → +0x48 int32; arg 25 TerrainImpactId → +0x4c int32; arg 25 TerrainImpactId → +0x74 int32

### `newMine`  (25 argument(s); first stock use in datprojectile.cs)

    some notes on mines
    mines are potentially tracking and accelerating, animating projectiles that are affected by gravity. Their velocity is zeroed when they hit the ground
    Abbr Id StartVel TermVel Accel Duration Arming Delay Pseudo Mass Proximity Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Turn Rate Cruise Envelope Shape Transparent Shape Im

Stored as: arg 3 StartVel → +0x60 float; arg 4 TermVel → +0x64 float; arg 5 Accel → +0x5c float; arg 6 Duration → +0x74 float; arg 7 Arming_Delay → +0x12c float; arg 8 Pseudo_Mass → +0x68 float; arg 9 Proximity → +0x124 float; arg 10 Damage → +0x120 float; arg 11 Blast_R → +0x140 float; arg 12 Concussion_% → +0x144 float; arg 13 Elec_% → +0x148 float; arg 14 Therm% → +0x14c float; arg 15 Spec_% → +0x150 float; arg 16 Passthru_Shield → +0x154 float; arg 17 Passthru_Armor → +0x158 float; arg 18 Effect_v_Shield → +0x15c float; arg 19 Effect_v_Armor → +0x160 float; arg 20 Turn_Rate → +0x10c float; arg 21 Cruise_Envelope → +0x13c float; arg 24 Impaact_Id → +0x44 int32; arg 25 Shield_ImpactId → +0x48 int32; arg 26 ? → +0x4c int32; arg 26 ? → +0x74 int32; arg 26 ? → +0x110 int32; arg 26 ? → +0x118 int32

### `newMissile`  (35 argument(s); first stock use in datprojectile.cs)

    some notes on missiles
    missiles are tracking, animating projectiles that are essentially unaffected by gravity. They never face the camera
    Modify Range only in summary sheet //modify damage only in summary sheet
    Abbr Id StartVel TermVel Accel Range Min Range Pseudo Mass GlowRng Glow Color (R) (G) (B) Damage Blast R Concussion % Elec % Therm% Spec % Passthru Shield Passthru Armor Effect v. Shield Effect v. Armor Track Type Turn Rate 1 Rate1 Timeout 

Stored as: arg 3 StartVel → +0x60 float; arg 4 TermVel → +0x64 float; arg 5 Accel → +0x5c float; arg 6 Range → +0x6c float; arg 7 Min_Range → +0x70 float; arg 8 Pseudo_Mass → +0x68 float; arg 9 GlowRng → +0x80 float; arg 13 Damage → +0x120 float; arg 14 Blast_R → +0x140 float; arg 15 Concussion_% → +0x144 float; arg 16 Elec_% → +0x148 float; arg 17 Therm% → +0x14c float; arg 18 Spec_% → +0x150 float; arg 19 Passthru_Shield → +0x154 float; arg 20 Passthru_Armor → +0x158 float; arg 21 Effect_v_Shield → +0x15c float; arg 22 Effect_v_Armor → +0x160 float; arg 24 Turn_Rate_1 → +0x10c float; arg 25 Rate1_Timeout → +0x118 float; arg 26 Turn_Rate2 → +0x110 float; arg 29 Cruise_Envelope → +0x13c float; arg 34 Impaact_Id → +0x44 int32; arg 35 Shield_ImpactId → +0x48 int32; arg 36 ? → +0x4c int32; arg 36 ? → +0x12c int32; arg 36 ? → +0x130 int32; arg 36 ? → +0x118 int32

### `newWeapon`  (6 or 7 argument(s); first stock use in datweapon.cs)

    Laser { common }
    Id Shape Size Sound_Tag Damage Tech Base Description Tag

Stored as: arg 4 Sound_Tag → +0x98 int32; arg 5 Damage → +0xcc float; arg 7 Description_Tag → +0x90 int32

### `weaponAmmo`  (4 argument(s); first stock use in datweapon.cs)

    projectileId maxAmmo startAmmo roundsPerVolley

Stored as: arg 1 projectileId → +0xa8 int32; arg 2 maxAmmo → +0x134 int32; arg 3 startAmmo → +0x130 int32; arg 4 roundsPerVolley → +0x138 int32

### `weaponEnergy`  (3 argument(s); first stock use in datweapon.cs)

    projectileId Charge_limit Charge_rate

Stored as: arg 1 projectileId → +0xa8 int32; arg 2 Charge_limit → +0x13c float; arg 3 Charge_rate → +0x140 float

### `weaponGeneral`  (3 argument(s); first stock use in datweapon.cs)

    Reload/anim_time Lock_time Converge

Stored as: arg 1 Reload/anim_time → +0xd0 float; arg 2 Lock_time → +0x12c float; arg 3 Converge → +0xd6 int8 (T/t); arg 4 (optional fourth argument) → +0xd7 int8 (false only for F/f)

### `weaponInfo1`  (6 argument(s); first stock use in datweapon.cs)

    ShortName_tag Longname_tag SmallBmp SmDisabledBmp LargeBmp LgDisabledBmp

Stored as: arg 1 ShortName_tag → +0x9c int32; arg 2 Longname_tag → +0xa0 int32

### `weaponInfo2`  (3 argument(s); first stock use in datweapon.cs)

    Techlevel CombatValue Mass

Stored as: arg 1 Techlevel → +0x4 int32; arg 2 CombatValue → +0x8 float; arg 3 Mass → +0xc float

### `weaponMuzzle`  (7 argument(s); first stock use in datweapon.cs)

    MuzzleShape Trans MuzzleShape FaceCamera FlashColor (R) (G) (B) FlashRange

Stored as: arg 1 MuzzleShape → +0xd9 char[0x20] (string; empty clears); arg 2 Trans_MuzzleShape → +0xf9 char[0x20] (string; empty clears); arg 3 FaceCamera → +0x119 int8 (T/t); arg 4 FlashColor (R G B) → +0x11c Point3F (each times a constant); arg 7 FlashRange → +0x128 float

### `weaponShot`  (3 or 4 argument(s); first stock use in datweapon.cs)

    FireOffset (X) (Y) (Z) FireTime

Stored as: arg 1 FireOffset (X Y Z), line n → +0x148 Point3F, line n at +16n; at most 3 lines, a fourth prints an error; arg 4 FireTime, line n > 0 → +0x154 float, line n at +16n

## Turrets

### `humanLaser`  (0 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

### `humanMissile`  (0 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

### `newTurret`  (1 argument(s); first stock use in datturret.cs)

    Identity_Tag |Shape |Hulk |RadarXsection |turretVel |teamId
    |activateDist |checkFreq |numHardpts

### `turretAI`  (1 argument(s); first stock use in datturret.cs)

    fireBayesNetworkName

### `turretBase`  (10 argument(s); first stock use in datturret.cs)

    (no column comment in the stock file)

## Components

### `armorInfo1`  (7 argument(s); first stock use in datarmor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 Description_Tag → +0x28 int32

### `armorInfo2`  (6 argument(s); first stock use in datarmor.cs)

    Tech Level Tech Base Combat Value Density Mountpoint Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Density → +0x24 float; arg 6 Damage → +0x14 float

### `armorInfospecial`  (3 argument(s); first stock use in datarmor.cs)

    Projectile_ID Shrug Effective

### `engineInfo1`  (7 argument(s); first stock use in datengine.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 ? → +0x28 int32

### `engineInfo2`  (6 argument(s); first stock use in datengine.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Mass → +0x24 float; arg 6 Damage → +0x14 float

### `mountInfo1`  (7 argument(s); first stock use in datintmounts.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description tag

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 Description_tag → +0x28 int32

### `mountInfo2`  (6 argument(s); first stock use in datintmounts.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Mass → +0x24 float; arg 6 Damage → +0x14 float

### `newAmplifier`  (3 argument(s); first stock use in datintmounts.cs)

    Shield Amplifier (increases shield constant)
    id Type multiplier

Stored as: arg 3 multiplier → +0xbc float

### `newArmor`  (11 argument(s); first stock use in datarmor.cs)

    Armor ids 926-950
    Tech base H = Human, C = Cybrid, A = All, X = Alien
    Armor Carbon Fiber
    id Type Con_shrug Elec_shrug Thrm_shrug Con_eff Elec_eff Thrm_eff RCS_MOD reAlloc_rate regen_rate

Stored as: arg 3 Con_shrug → +0xbc float; arg 4 Elec_shrug → +0xc8 float; arg 5 Thrm_shrug → +0xd4 float; arg 6 Con_eff → +0xc0 float; arg 7 Elec_eff → +0xcc float; arg 8 Thrm_eff → +0xd8 float; arg 9 RCS_MOD → +0x15c float; arg 10 reAlloc_rate → +0x160 float; arg 11 regen_rate → +0x164 float

### `newBattery`  (3 argument(s); first stock use in datintmounts.cs)

    Extra Battery
    id Type Capacity

Stored as: arg 3 Capacity → +0xbc float

### `newBooster`  (6 argument(s); first stock use in datintmounts.cs)

    Rocket Booster
    id Type boostRatio energyCapacity burnRate chargeRate

Stored as: arg 3 boostRatio → +0xbc float; arg 4 energyCapacity → +0xc0 float; arg 5 burnRate → +0xc4 float; arg 6 chargeRate → +0xc8 float

### `newCapacitor`  (5 argument(s); first stock use in datintmounts.cs)

    Shield Capacitor
    id Type capacity chargeRate selfDamage

Stored as: arg 3 capacity → +0xbc float; arg 4 chargeRate → +0xc0 float; arg 5 selfDamage → +0xc4 float

### `newCloak`  (6 argument(s); first stock use in datintmounts.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage
    mountInfo2 ( 1 , A , 100 , 1.0 , S , 500 );
    Chameleon
    id rating dmg_amt_glitch glitch_coef dmg_amt_fail fail_coef

Stored as: arg 2 rating → +0xbc float; arg 3 dmg_amt_glitch → +0xc0 float; arg 4 glitch_coef → +0xc4 float; arg 5 dmg_amt_fail → +0xc8 float; arg 6 fail_coef → +0xcc float

### `newComputer`  (8 argument(s); first stock use in datintmounts.cs)

    Human Basic Computer newComputer(id,type,zoom, scanRange, leadIndicator, targetLabels,targetClosest,autoTarget);
    id Type zoom scanRange Lead Indicator targetLabels targetClosest autoTarget

Stored as: arg 3 zoom → +0xbc float; arg 4 scanRange → +0xc0 float; arg 5 Lead_Indicator → +0xc4 float; arg 6 targetLabels → +0xc8 float; arg 7 targetClosest → +0xcc float; arg 8 autoTarget → +0xd0 float

### `newECM`  (6 argument(s); first stock use in datintmounts.cs)

    Notes about jammers: Jamming chance is applied once per second. Value in the jamming chance field is the maximum chance attained at a distance of zero.
    Jamming chance falls with the square of distance
    Guardian ECM
    id Type ECM Rating ChargeRate JammingDistance JammingChance

Stored as: arg 3 ECM_Rating → +0xc8 float; arg 4 ChargeRate → +0xc4 float; arg 5 JammingDistance → +0xbc float; arg 6 JammingChance → +0xc0 float

### `newEngine`  (4 argument(s); first stock use in datengine.cs)

    Tech Level Combat Value Mass Mountpoint_Size Damage
    engineInfo2
    Human Light Vehicle Engine
    id Vel_Rating Accel_Rating Accel@Max_V

Stored as: arg 2 Vel_Rating → +0xbc float; arg 3 Accel_Rating → +0xc0 float; arg 4 AccelMax_V → +0xc4 float

### `newModulator`  (3 argument(s); first stock use in datintmounts.cs)

    Shield Modulator FocusBoost determines relative effectiveness of shields front to back. Valid values are 0-1. 1==2x effective front, 1/2 rear.
    id Type FocusBoost

Stored as: arg 3 FocusBoost → +0xbc float

### `newMountable`  (2 argument(s); first stock use in datintmounts.cs)

    Laser Targeting Module
    id Type

### `newReactor`  (4 argument(s); first stock use in datreactor.cs)

    Reactor data script
    Reactor id numbers: 200-299 IMPORTANT: ONLY MODIFY DATA PARAMETERS IN SUMMARY SHEET
    Human Micro Reactor
    id Output Battery Meltdown

Stored as: arg 2 Output → +0xbc float; arg 3 Battery → +0xc0 float

### `newRepair`  (4 argument(s); first stock use in datintmounts.cs)

    NanoRepair
    id Type Repair Rate Energy Drain

Stored as: arg 3 Repair_Rate → +0xbc float; arg 4 Energy_Drain → +0xc0 float

### `newSensor`  (2 argument(s); first stock use in datsensor.cs)

    Sensor ID numbers: 400-499
    IMPORTANT: ONLY MODIFY DATA PARAMETERS IN SUMMARY SHEET
    Basic Human Sensor
    id Sweep_Time

Stored as: arg 2 Sweep_Time → +0xbc float

### `newShield`  (5 argument(s); first stock use in datshield.cs)

    Shield id numbers: 300-399
    IMPORTANT: ONLY MODIFY DATA IN SUMMARY SHEET
    Human Standard Shield
    id chargeLimit chargeRate decay time constant

Stored as: arg 2 chargeLimit → +0xbc float; arg 3 chargeRate → +0xc0 float; arg 4 decay_time → +0xc4 float; arg 5 constant → +0xc8 float

### `newThermal`  (6 argument(s); first stock use in datintmounts.cs)

    Thermal Diffuser
    id Type Rating ChargeRate JammingDistance JammingChance

Stored as: arg 3 Rating → +0xc8 float; arg 4 ChargeRate → +0xc4 float; arg 5 JammingDistance → +0xbc float; arg 6 JammingChance → +0xc0 float

### `reactorInfo1`  (7 argument(s); first stock use in datreactor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 ? → +0x28 int32

### `reactorInfo2`  (6 argument(s); first stock use in datreactor.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Mass → +0x24 float; arg 6 Damage → +0x14 float

### `sensorInfo1`  (7 argument(s); first stock use in datsensor.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 Description_Tag → +0x28 int32

### `sensorInfo2`  (6 argument(s); first stock use in datsensor.cs)

    Tech Level Tech Base Combat Value Mass Mountpoint Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Mass → +0x24 float; arg 6 Damage → +0x14 float

### `sensorMode`  (13 argument(s); first stock use in datsensor.cs)

    [a/p] base range shutdown squat stop slow fast activ camo jam shld tjam

Stored as: arg 2 base → +0x0 float; arg 3 range → +0x4 float; arg 4 shutdown → +0x8 float; arg 5 squat → +0xc float; arg 6 stop → +0x10 float; arg 7 slow → +0x14 float; arg 8 fast → +0x18 float; arg 9 activ → +0x1c float; arg 10 camo → +0x20 float; arg 11 jam → +0x24 float; arg 12 shld → +0x28 float; arg 13 tjam → +0x2c float

### `shieldInfo1`  (7 argument(s); first stock use in datshield.cs)

    ShortName_tag LongName_tag SmallBmp SmallDisBmp LargeBmp LargeDisBMP Description Tag

Stored as: arg 1 ShortName_tag → +0xb0 int32; arg 2 LongName_tag → +0xb4 int32; arg 7 Description_Tag → +0x28 int32

### `shieldInfo2`  (6 argument(s); first stock use in datshield.cs)

    Tech Level Tech Base Combat Value Mass MountPoint_Size Damage

Stored as: arg 1 Tech_Level → +0x18 int32; arg 1 Tech_Level → +0x10 int32; arg 3 Combat_Value → +0x20 float; arg 4 Mass → +0x24 float; arg 6 Damage → +0x14 float

## Other

### `newFormation`  (4 or 7 or 10 or 13 or 16 or 19 or 22 or 25 or 28 or 31 argument(s); first stock use in datformation.cs)

    generic attack formations
