#!/usr/bin/env python3
"""mis_gen.py (A-021, 2026-12-18): node constructors for mis_tool.py specs ("fields" form; vehicles as "payload"), written from the
record layouts in scripts/mis_tool.py (rec_*) and scripts/build_vehicle_config.py (build_record). No bytes of a stock or held file are
used: every value here is typed in this file. Floats are rounded to float32 (f32) so that dump(build(spec)) gives the spec back.
Used by gen_vectors.py (test vectors) and gen_missions.py (the headless missions). Standard library only."""
import math, struct

ADDR = '00000000ffffffff00000000'          # a blank SimAddress as SimNetObject::write puts it (the reader ignores it)

def f32(x):
    return struct.unpack('<f', struct.pack('<f', x))[0]

def fl(v):
    return [f32(x) for x in v]

def net(id=0, flags=0x100):
    return {'id': id, 'netFlags': flags, 'address': ADDR}

def rotz(h):
    """the rows of the game's rotation by h radians about Z, h growing to the left (0 = north, +y): [c, s, 0, -s, c, 0, 0, 0, 1]
    (RMat3F::postRotateZ, m_mat3.h; m_RMat3F_set, m_euler.cpp; row 1 is the forward direction). Corrected 2026-12-22 (S-045): the first
    form had both s with the other sign, so every heading was mirrored east to west. Stock check: recon/notes/s045_415/count/dropdir.py
    (23 of 24 multiplayer missions face the middle read this way)."""
    c, s = math.cos(h), math.sin(h)
    return fl([c, s, 0.0, -s, c, 0.0, 0.0, 0.0, 1.0])

def group(name, children, cls='SimGroup'):
    hdr = {'SimGroup': 'SIMG', 'SimShapeGroup': 'Ssgp', 'ESDropPointGroup': 'ESDP', 'SimCameraPathGroup': 'SCPG'}[cls]
    return {'header': hdr, 'class': cls, 'version': 0, 'children': children, 'name': name}

def volume(name, filename):
    return {'header': 'SVol', 'class': 'SimVolume', 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140), 'SimVolume': {'fileName': filename}}}

def palette(name, filename):
    return {'header': 'ESpt', 'class': 'ESPalette', 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140), 'ESPalette': {'fileName': filename}}}

def terrain(ted_dtf, visible=2000.0, haze=900.0, gravity=-9.8, name='terrain'):
    return {'header': 'STER', 'class': 'SimTerrain', 'version': 3, 'name': name,
            'fields': {'SimNetObject': net(id=8, flags=0x140),        # id 8 = SimTerrainId (Tribes simEvDcl.h: SimRangeNum(SimIdRange,7))
                       'SimTerrain': {'position': fl([-12288.0, -12288.0, 0.0]), 'rotation': fl([0, 0, 0]),
                                      'visibleDist': f32(visible), 'hazeDist': f32(haze), 'hazeVerticalMin': f32(1100.0),
                                      'hazeVerticalMax': f32(1000.0), 'perspectiveDist': f32(120.0), 'screenSize': f32(140.0),
                                      'tedFile': ted_dtf, 'contGravity': fl([0, 0, gravity]), 'contDrag': f32(0.0),
                                      'contHeight': f32(5000.0)}}}

def sky(mat_list_tag, name='sky'):
    return {'header': 'SKYT', 'class': 'SimSky', 'version': 2, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140),
                       'SimSky': {'skyColor': fl([0, 0, 0]), 'matListTag': mat_list_tag, 'featurePosition': f32(0.0),
                                  'size': f32(18000.0), 'distance': f32(20000.0), 'textures': [0, 1, 2, 3] * 4}}}

def planet(texture_tag=0, name='planet'):
    return {'header': 'SKPL', 'class': 'SimPlanet', 'version': 1, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140),
                       'SimPlanet': {'textureTag': texture_tag, 'azimuth': f32(45.0), 'incidence': f32(30.0), 'castShadows': 1,
                                     'useLensFlare': 0, 'intensity': fl([0.8, 0.8, 0.8]), 'ambient': fl([0.3, 0.3, 0.3]),
                                     'size': f32(10.0), 'distance': f32(19000.0)}}}

def starfield(name='Starfield1'):
    return {'header': 'SKSF', 'class': 'SimStarField', 'version': 2, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140),
                       'SimStarField': {'inFrontOfSky': 0, 'color0': fl([1, 1, 1]), 'color1': fl([0.6, 0.6, 0.6]),
                                        'color2': fl([0.4, 0.4, 0.4])}}}

def snowfall(name='Snowfall1', intensity=0.5, rain=0):
    return {'header': 'SNOW', 'class': 'Snowfall', 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140),
                       'Snowfall': {'intensity': f32(intensity), 'wind': fl([0, 0, -30.0]), 'suspendRendering': 0, 'rain': rain}}}

def marker(name, pos, heading=0.0, cls='SimMarker', mflags=2):
    hdr = {'SimMarker': 'mark', 'SimDropPoint': 'DPNT'}[cls]
    return {'header': hdr, 'class': cls, 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(), 'SimMarker': {'matrixFlags': mflags, 'matrix': rotz(heading), 'position': fl(pos)}}}

def droppoint(pos, heading=0.0, name='dropPoint1'):
    return marker(name, pos, heading, 'SimDropPoint')

def navmarker(name, pos, nav_type, name_tag, team_mask=15, enabled=1):
    return {'header': 'ESNM', 'class': 'ESNavMarker', 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(flags=0x140), 'SimMarker': {'matrixFlags': 2, 'matrix': rotz(0.0), 'position': fl(pos)},
                       'ESNavMarker': {'lead': 0x63, 'version': 4, 'navType': nav_type, 'teamMask': team_mask,
                                       'nameTag': name_tag, 'enabled': enabled}}}

def trigger(name, pos, script_class, radius_box=20.0, sphere=1, mask=0x280, rate=0.25):
    b = f32(radius_box)
    return {'header': 'trgr', 'class': 'SimTrigger', 'version': 0, 'name': name,
            'fields': {'SimNetObject': net(flags=0x300),
                       'SimTrigger': {'className': script_class, 'enabled': 1, 'sphere': sphere, 'rate': f32(rate),
                                      'collisionMask': mask, 'matrixFlags': 2, 'matrix': rotz(0.0), 'position': fl(pos),
                                      'boxMin': [-b, -b, -b], 'boxMax': [b, b, b]}}}

def _moving(pos, rot, sustainable=1000.0, explosion=0, shape_flags=0):
    return {'version': 2,
            'SimShape': {'version': 2, 'shapeFlags': shape_flags, 'damageDistribution': 0, 'destructionEvent': 0,
                         'sustainableDamage': f32(sustainable), 'currentDamage': f32(0.0), 'explosionTag': explosion,
                         'damageForwardAttenuation': f32(0.1), 'destructionDamage': f32(0.0), 'position': fl(pos),
                         'rotation': fl(rot)},
            'objectMask': -1, 'flags': 0, 'timeScale': f32(1.0), 'forwardDelay': f32(0.0), 'backwardDelay': f32(0.0),
            'startSoundId': 0, 'stopSoundId': 0, 'runningSoundId': 0, 'collisionMask': 0, 'collisionDamage': 0,
            'state': 0, 'time': f32(0.0), 'wayPoint': 0}

def _anims(n_used=0, duration=1.0):
    """8 slots; a slot in use needs a duration > 0 (a used slot with 0.0 ends retail 1.000 while the .mis loads: docs/MIS_FORMAT.md)"""
    return [{'isSet': 1 if i < n_used else 0, 'seqIndex': 0, 'autoStart': 1 if i < n_used else 0,
             'animDuration': f32(duration if i < n_used else 0.0)} for i in range(8)]

def static_shape(name, shape, pos, rot=(0, 0, 0), class_name='', query_id=0, version=7, hulk=None, anims=0, no_collide=0,
                 tag_val1=0, sustainable=1000.0, shape_flags=0):
    ss = {'version': version}
    if version > 4: ss.update({'queryOk2': 1, 'queryOk1': 1})
    ss.update({'queryId': query_id, 'className': class_name, 'facesAlive': 1, 'facesDestroyed': 1, 'translucent': 0,
               'noCollide': no_collide, 'i744': 0, 'hasTagName1': 0, 'tagVal1': tag_val1, 'hasTagName2': 0, 'tagVal2': 0,
               'saveFlags': 0xc1 | (4 if hulk else 0), 'slotFlags': 1,       # 0x80 required, 0x40 always written, 1 debris record
               'debrisId': f32(0.0), 'impulseOffset': fl([0, 0, 0]), 'f720': f32(60.0), 'f728': f32(0.0), 'f72c': f32(0.3),
               'f730': f32(0.0), 'f724': f32(0.25)})
    if version >= 6: ss['selfDestructDelay'] = f32(0.0)
    ss.update({'effectOffset0': fl([0, 0, 0]), 'effectTime0': f32(0.0), 'damageLimit': f32(1000.0), 'selfDamage': f32(100.0)})
    if version >= 7: ss.update({'flag670': 1, 'f66c': f32(1000.0)})
    return {'header': '#256', 'class': 'StaticShape', 'version': version, 'name': name,
            'fields': {'SimTSShape': {'version': 2, 'SimMovingShape': _moving(pos, rot, sustainable, shape_flags=shape_flags), 'shapeName': shape,
                                      'hulkName': hulk, 'currNumAnimations': anims, 'animParams': _anims(anims)},
                       'StaticShape': ss}}

def turret(name, shape, pos, definition_id, weapons, rot=(0, 0, 0), acquire=800.0, fire_net='turretFire.ai', hulk='HULK_10X10.DTS',
           team=1, indestructible=False, sustainable=5000.0, class_name=''):
    """team: the StaticShape queryId, a team bit (1 Yellow, 2 Blue, 4 Red, 8 Purple; getTeamName 0x4193d0, results.md).
    indestructible: SimShape.shapeFlags bit 0 = SFIndestructible (Tribes darkstar/common/Sim/Inc/simShape.h:92); the 10 turrets of
    WAR_Martian_Standoff have shapeFlags 1, the 42 of the Cybrid campaign missions 0 (docs/MIS_GENERATOR.md, Turret row).
    class_name: the script class (StaticShape className; 33 of the 124 stock turrets have one)."""
    n = static_shape(name, shape, pos, rot, class_name=class_name, query_id=team, hulk=hulk, sustainable=sustainable,
                     shape_flags=1 if indestructible else 0)
    n['header'] = 'TRRT'; n['class'] = 'Turret'; n['version'] = 6
    n['fields']['Turret'] = {'definitionId': definition_id, 'angularRate': f32(1.0), 'aimAccuracy': f32(1.0),
                             'acquireRange': f32(acquire), 'mountTeardownInterval': f32(2.0), 'mountCount': len(weapons),
                             'weaponTypeIds': list(weapons), 'fireNetName': fire_net, 'weaponArrayScale': f32(0.8),
                             'firingSolutionInterval': f32(0.4), 'aiEvaluateInterval': f32(0.8),
                             'ghostRefreshInterval': f32(7.0), 'spareInterval': f32(9.0), 'acquireRangeMargin': f32(200.0)}
    return n

def interior(name, dis, pos, rot=(0, 0, 0), team=0):
    return {'header': '#268', 'class': 'StaticInterior', 'version': 4, 'name': name,
            'fields': {'StaticInterior': {'version': 3, 'team': team, 'className': '', 'sensorable': 0},
                       'SimInteriorShape': {'version': 4, 'SimMovingShape': _moving(pos, rot, 1.0, shape_flags=1),
                                            'fileName': dis, 'isContainer': 0, 'initialState': 0, 'destroyedState': -1,
                                            'lightState': 0, 'maxLightUpdatePerSec': 15, 'disableCollisions': 0,
                                            'lightAnimCount': 0, 'lightAnimParams': []}}}

def vehicle(cls, name, vehicle_id, mounts, weapons, pos, heading=0.0, team=1, pilot=-1, skin=None, script_class='', groups=None):
    """Herc / Tank / Flyer as "payload" (build_vehicle_config.py's record spec; mis_tool.py's payload hook writes the LZH stream).
    mounts and weapons must suit the vehicle datablock (take them from a .veh: build_vehicle_config.py dump)."""
    hdr = {'Herc': 'HERC', 'Tank': 'TANK', 'Flyer': 'FLYR'}[cls]
    return {'header': hdr, 'class': cls, 'version': 0, 'name': name,
            'payload': {'object_id': 0, 'net_flags': 0x100, 'address_hex': ADDR, 'record_version': 6, 'vehicle_id': vehicle_id,
                        'mounts': list(mounts), 'ai_driven': 1, 'ai_targeting': 1, 'power_on': 1, 'team': team,
                        'script_class': script_class, 'weapons': list(weapons), 'position': fl(pos), 'heading': f32(heading),
                        'groups': groups if groups is not None else [[1, 1, 1] for _ in weapons], 'skin': skin, 'pilot': pilot,
                        'veh_file': '', 'class_version': 1}}

def look(heading, pitch=0.0, roll=0.0):
    """rows of the rotation: heading as rotz(), pitch up from the horizon, roll with the right side going down; radians. Row 0 = right,
    row 1 = forward, row 2 = up. With roll 0 it is what setPosition(id, x, y, z, heading, pitch) makes (postRotateX, then postRotateZ;
    the script command takes degrees). Not rounded."""
    ch, sh, cp, sp, cr, sr = math.cos(heading), math.sin(heading), math.cos(pitch), math.sin(pitch), math.cos(roll), math.sin(roll)
    r, f, u = (ch, sh, 0.0), (-sh * cp, ch * cp, sp), (sh * sp, -ch * sp, cp)
    return ([a * cr - b * sr for a, b in zip(r, u)] + list(f) + [b * cr + a * sr for a, b in zip(r, u)])

def aim(pos, target):
    """(heading, pitch) of the direction from pos to target"""
    x, y, z = (b - a for a, b in zip(pos, target))
    return math.atan2(-x, y), math.atan2(z, math.hypot(x, y))

CAMERA_MIN_W = 0.002

def camera_quat(m):
    """QuatF::set(RMat3F) (m_quat.cpp): [x, y, z, w], w >= 0; None when w is too small for the game (see camera_path)"""
    w = math.sqrt(max(0.0, m[0] + m[4] + m[8] + 1.0)) * 0.5
    if w < CAMERA_MIN_W: return None
    c = 4.0 * w
    return [(m[7] - m[5]) / c, (m[2] - m[6]) / c, (m[3] - m[1]) / c, w]

def camera_path(name, points):
    """A camera path for focusCamera(splineCamera, NAME): the group, its SimCameraPathRep (first, same name) and one SimCameraWaypoint
    per point (S-056, 2026-12-22). Put it at the top level of the mission. A point is a dict:
      pos      [x, y, z]; required
      look_at  [x, y, z], or heading, pitch, roll in radians (0 = north, left grows; up grows; right side down grows); all default 0
      fov      HALF the horizontal angle of view, radians, as the file holds it; default 0.6 (68.75 degrees in all, the editor's
               "Field of View (degrees)" = fov * 360 / pi)
      speed    metres per second wanted on the way FROM this point; default 20 (the class's own default)
      name     default cameraWaypoint1, 2, ...
    What the camera does (ssCameraSpline.cpp of the 1.004 tree): every path starts from rest and the speed closes 5 % of the gap to the
    wanted one each 1/30 s, so speed 0 at the first point never leaves it, and speed 0 at the last one coasts on for about 0.65 m per
    m/s and stops there (the stock cinematics end their paths so). With any other last speed the camera flies on from the last point to
    the first and round again: the curve is closed.
    ValueError: fewer than two points (the camera lets go), two points at one place (the game finds a point by its place: it would
    fly the wrong span or hang), a speed below 0 or an fov outside 0..pi/2. A view due south (w of the quaternion 0) makes
    QuatF::set divide by zero (seen on b54: the direction reads +NAN all along the path): such a heading is turned by 0.005 rad
    (0.3 degrees; 0.01 rad when the view is steeper than about 73 degrees up or down). A path whose view turns THROUGH south turns unevenly there (seen): lay the turn through north, or use more points."""
    if len(points) < 2: raise ValueError('camera path %r: two points at least' % name)
    seen, kids = set(), [{'header': 'SCPR', 'class': 'SimCameraPathRep', 'version': 0, 'name': name,
                          'fields': {'SimNetObject': net(flags=0x140), 'SimCameraPathRep': {'version': 1}}}]
    for i, p in enumerate(points):
        extra = set(p) - {'pos', 'look_at', 'heading', 'pitch', 'roll', 'fov', 'speed', 'name'}
        if extra: raise ValueError('camera path %r point %d: unknown %s' % (name, i + 1, sorted(extra)))
        pos, fov, speed = fl(p['pos']), p.get('fov', 0.6), p.get('speed', 20.0)
        if tuple(pos) in seen: raise ValueError('camera path %r point %d: a second point at one place' % (name, i + 1))
        seen.add(tuple(pos))
        if speed < 0 or not 0 < fov < math.pi / 2: raise ValueError('camera path %r point %d: speed or fov' % (name, i + 1))
        h, t, r = p.get('heading', 0.0), p.get('pitch', 0.0), p.get('roll', 0.0)
        if 'look_at' in p: h, t = aim(p['pos'], p['look_at'])
        m = look(h, t, r)
        for more in (0.005, 0.01):
            if camera_quat(m) is None: m = look(h + more, t, r)
        q = camera_quat(m)
        if q is None: raise ValueError('camera path %r point %d: this direction and roll cannot be stored' % (name, i + 1))
        kids.append({'header': 'SCPW', 'class': 'SimCameraWaypoint', 'version': 0, 'name': p.get('name', 'cameraWaypoint%d' % (i + 1)),
                     'fields': {'SimNetObject': net(), 'SimMarker': {'matrixFlags': 3, 'matrix': fl(m), 'position': pos},
                                'SimCameraWaypoint': {'pos': list(pos), 'rot': fl(q), 'fov': f32(fov), 'speed': f32(speed)}}})
    return group(name, kids, 'SimCameraPathGroup')

def mission(children):
    root = group(None, children); del root['name']           # the top object is no group's child: it has no name entry
    return {'format': 'mis_tool 1', 'objects': [root], 'trailer': ''}
