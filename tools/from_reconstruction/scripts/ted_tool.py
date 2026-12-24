#!/usr/bin/env python3
"""Read, dump, check and BUILD Starsiege terrain volumes (.ted.vol), their GridFile (.dtf) and GridBlocks (.dtb), retail 1.000.

usage:  python3 -I ted_tool.py dump  FILE.ted.vol|FILE.dtf|FILE.dtb [OUT.json] [--grid|--full]
        python3 -I ted_tool.py check FILE.ted.vol [...]   (parse every member to its last byte; one line per file)
        python3 -I ted_tool.py heights FILE.ted.vol OUT.csv   (the whole terrain as one height grid: x, y, metres)
        python3 -I ted_tool.py build IN.json OUT        (IN.json from `dump --full`: writes the volume, .dtf or .dtb)
        python3 -I ted_tool.py make SPEC.json OUT.ted.vol   (a NEW terrain from a heightfield + material map: spec 'ted_make 1',
                                                  see make(); re-dumps what it wrote and compares; docs/TED_FORMAT.md 'For a generator')
        python3 -I ted_tool.py roundtrip [-j N] [--list FILE] [FILE ...]   (the gate: dump --full -> JSON text -> build, compared
                                                  byte for byte, members and whole file, plus the heights CSV; one line per file)
        python3 -I ted_tool.py dml-gate ROOT [...]      (every distinct .dml held, loose or in a volume: decode, JSON, build, compare)
        python3 -I ted_tool.py hrlm-selftest FILE.ted.vol   (the hi-res light map path on made data: no held block has any)
dump also takes a PERS TS::MaterialList (.dml) file, and any volume (its .dml members decoded, other members base64 with --full).
A-021 (2026-12-18): `make` (heightfield + material map -> new .ted.vol; vectors and limits: docs/TED_FORMAT.md "For a generator";
roundtrip over the 158 distinct held .ted.vol under data/ before and after the change: 158 of 158 both times).
Standard library only, with lzh_decode.py, lzh_encode.py and vol_hash.py beside it. Reader written 2026-11-25, the writer 2026-12-15.
The format, its evidence and the open points: docs/TED_FORMAT.md (moved there from this docstring).

JSON: {"format": "ted_tool 1", "file", "bytes", "sha256", "members": [{name, size, compression, status, sha256, kind}],
"grid_file": {...}, "blocks": [{name, detailCount, lightScale, heightRange, size, height_stats, material_counts,
pin_map_sizes, light_map, ...}]}; --grid adds "heights" (rows of floats, y outer) and "materials" (rows of [flags, index]) per block;
--full ("full": true) adds everything `build` needs: the volume layout ("volume"), every member's fields (pin maps, light map rows,
hi-res light maps, the v1-3 delta rows, pad bytes) and non-terrain members as base64. Floats are written as the double of the
stored float32, so the JSON round trip is exact. A file the tool cannot represent is refused with the reason (never misread):
`dump --full` builds every member back at once and stops if a member does not come out byte-identical.

GATE (2026-12-15): `roundtrip -j 15` over every distinct .ted.vol held under data/ (find data -iname '*.ted.vol' -type f, the
Wine prefix excluded: 514 files, 157 distinct by sha256): 157 of 157 byte-identical (the volume file and all 5,277 members: 157
GridFiles v1, 5,120 GridBlocks v1/v3/v4/v5), heights CSV of each rebuilt volume equal to the original's, 0 refused; the heights
CSV also equal to the reader's before this change for all 157. `dml-gate data`: 537 distinct .dml, 529 byte-identical, 8 refused
(text lists, not PERS). Hi-res light maps: none held; `hrlm-selftest` on made data. Places and details: docs/TED_FORMAT.md.
Reader gate (2026-11-25): `check` 157 of 157 parse to the last byte; v3 heights against the v4 resave within 1 mm.
348th, Tribes terrain: a Tribes `.ted` is either a PVOL volume (136 distinct files) or a ZIP archive of `NAME.dtf` + `NAME#0.dtb`
(130; zip_parse/zip_build, layout kept under "zip" in a --full dump, deflate stream kept as base64 where zlib does not reproduce it:
42 of 130 .dtf and 121 of 130 .dtb). `roundtrip` over the 266 distinct .ted of data/assets_corpus/tr1bes: 266 of 266 byte-identical
(container and members), heights CSV equal; `check`: 266 of 266 OK; a truncated or bit-flipped file is refused (exit 1; `check` now
exits 1 when any file is not OK). `check`/`dump` also take a folder of extracted members (X.ted.vol/): retail1000 73 of 73, starsiege_complete
73 of 73 OK. Format notes: docs/TERRAIN_FORMAT.md section 6.
Slow: pure-Python LZH, about 1 s per volume to read, 10-20 s to build; `roundtrip -j` runs files in parallel.
"""
import sys, os, struct, json, hashlib, math, collections, base64
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lzh_decode import lzh_decode
from lzh_encode import lzh_encode
from vol_hash import members_raw

B64 = lambda b: base64.b64encode(bytes(b)).decode('ascii')
UNB64 = lambda s: base64.b64decode(s.encode('ascii'))


def fval(b4):
    """a float32 as a JSON-safe value: the float, or 'f32:XXXXXXXX' (its bytes, big-endian hex) for a NaN, whose payload JSON
    would lose (the GridFile bounds of DM_Sacrifice_to_Bast hold 0xffffffff)"""
    v = struct.unpack('<f', b4)[0]
    return 'f32:%08x' % struct.unpack('<I', b4)[0] if v != v else v


def fbytes(x):
    return struct.pack('<I', int(x[4:], 16)) if isinstance(x, str) else struct.pack('<f', x)


class Refused(Exception):
    pass


class R:
    def __init__(self, d, p=0): self.d = d; self.p = p; self.end = len(d); self.pad = None
    def take(self, n):
        if self.p + n > len(self.d): raise ValueError('reads past the end at %d (+%d of %d)' % (self.p, n, len(self.d)))
        b = self.d[self.p:self.p + n]; self.p += n; return b
    def i32(self): return struct.unpack('<i', self.take(4))[0]
    def u16(self): return struct.unpack('<H', self.take(2))[0]
    def f(self, n=1):
        raw = self.take(4 * n); v = [fval(raw[4 * k:4 * k + 4]) for k in range(n)]; return v[0] if n == 1 else v
    def string(self):
        n = self.i32(); return self.take(n).decode('latin-1') if n else None
    def compressed(self, expect):
        n = self.i32()
        if n != expect: raise ValueError('compressed block at %d: size %d, expected %d' % (self.p - 4, n, expect))
        st = {}; out = lzh_decode(self.d[self.p:], max_out=n, stats=st)
        if len(out) < n: raise ValueError('LZH stream at %d ends after %d of %d bytes' % (self.p, len(out), n))
        self.p += (st['bits'] + 7) // 8 + 1
        return out[:n]


class W:
    def __init__(self): self.b = bytearray()
    def raw(self, x): self.b += x
    def i32(self, v): self.b += struct.pack('<i', v)
    def u32(self, v): self.b += struct.pack('<I', v)
    def u16(self, v): self.b += struct.pack('<H', v)
    def f(self, *v): self.b += b''.join(fbytes(x) for x in v)
    def string(self, s):
        if s is None: self.i32(0)
        else: e = s.encode('latin-1'); self.i32(len(e)); self.b += e
    def compressed(self, data): self.i32(len(data)); self.b += lzh_encode(bytes(data))   # writeCompressedBlock


def header(r, tag):
    t, size, ver = struct.unpack('<4sII', r.take(12))
    if t != tag: raise ValueError('tag %r, expected %r' % (t, tag))
    if size + 8 + (size & 1) != len(r.d): raise ValueError('object size %d + 8 (+ pad) != file %d' % (size, len(r.d)))
    r.end = size + 8; r.pad = r.d[-1] if size & 1 else None   # the pad is not always 0 (filler, 48 of 157 volumes)
    return ver


def wrap(tag, ver, body, pad):
    """Persistent object: tag, u32 size (bytes after this field), u32 version, body; an odd size gets one pad byte"""
    size = len(body) + 4
    out = tag + struct.pack('<II', size, ver) + bytes(body)
    if size & 1: out += bytes([pad or 0])
    return out


# ------------------------------------------------------------------ GridFile (.dtf)
def grid_file(d, full=False):
    r = R(d); ver = header(r, b'GFIL')
    g = {'tag': 'GFIL', 'version': ver, 'matListName': r.string(), 'lastBlockId': r.i32(), 'detailCount': r.i32(),
         'scale': r.i32(), 'bounds': r.f(6), 'origin': [r.i32(), r.i32()], 'heightRange': r.f(2), 'size': [r.i32(), r.i32()]}
    if ver == 1: g['blockPattern'] = r.i32()
    elif ver != 0: raise Refused('GridFile version %d: only 0 and 1 exist (GridFile::version() is 1)' % ver)
    sx, sy = g['size']
    ids = [r.i32() for _ in range(sx * sy)]
    g['blockMap'] = [ids[y * sx:(y + 1) * sx] for y in range(sy)]
    g['blockList'] = [{'blockId': r.i32(), 'name': r.string()} for _ in range(r.i32())]
    g['square_m'] = 1 << g['scale']
    if r.p != r.end: raise ValueError('GridFile: %d bytes left after the block list' % (r.end - r.p))
    if r.pad not in (None, 0): g['pad_byte'] = r.pad
    return g


def build_grid_file(g):
    w = W(); w.string(g['matListName'])
    w.i32(g['lastBlockId']); w.i32(g['detailCount']); w.i32(g['scale']); w.f(*g['bounds']); w.i32(g['origin'][0])
    w.i32(g['origin'][1]); w.f(*g['heightRange']); w.i32(g['size'][0]); w.i32(g['size'][1])
    if g['version'] == 1: w.i32(g['blockPattern'])
    for row in g['blockMap']:
        for v in row: w.i32(v)
    w.i32(len(g['blockList']))
    for e in g['blockList']: w.i32(e['blockId']); w.string(e['name'])
    return wrap(b'GFIL', g['version'], w.b, g.get('pad_byte'))


# ------------------------------------------------------------------ GridBlock (.dtb)
HRLM = struct.Struct('<hhBBBBI')     # HiresLightMap, 12 B: Point2S pos; u8 flags, compression, resolutions, nColors; color (Idx)


def grid_block(d, grid=False, full=False):
    r = R(d); ver = header(r, b'GBLK')
    if ver < 1: raise Refused('GridBlock version 0 (uncompressed, "resave GridFile to upgrade"): not read by this tool')
    if ver > 5: raise Refused('GridBlock version %d: GridBlock::version() is 5' % ver)
    raw_name = r.take(16)
    b = {'tag': 'GBLK', 'version': ver, 'nameId': raw_name.split(b'\0')[0].decode('latin-1'), 'detailCount': r.i32(),
         'lightScale': r.i32(), 'heightRange': r.f(2), 'size': [r.i32(), r.i32()]}
    if full and raw_name != b['nameId'].encode('latin-1').ljust(16, b'\0'): b['nameId_raw'] = raw_name.hex()
    sx, sy = b['size']
    if ver >= 4:
        hraw = r.compressed(4 * (sx + 1) * (sy + 1)); hs = [fval(hraw[k:k + 4]) for k in range(0, len(hraw), 4)]
        mats = r.compressed(2 * sx * sy)
    else:   # versions 1-3 (GridBlock::read): top row; per middle row a float scale, the leading height, (size.x-1) signed
        rw = sx + 1                                      # bytes as deltas from the left neighbour times scale, the trailing height
        top = list(r.f(rw)) if rw > 1 else [r.f()]; h = list(top); mid = []
        for y in range(1, sy):
            scale = r.f(); row = [r.f()]; deltas = []
            for x in range(1, sx):
                dl = struct.unpack('<b', r.take(1))[0]; deltas.append(dl)
                row.append(row[-1] + float(dl) * scale)
            row.append(r.f()); h += row
            mid.append({'scale': scale, 'first': row[0], 'deltas': deltas, 'last': row[-1]})
        bottom = list(r.f(rw)) if rw > 1 else [r.f()]
        h += bottom; hs = h
        mats = r.take(2 * sx * sy)
        if full: b['height_rows_v1'] = {'top': top, 'middle': mid, 'bottom': bottom}
    fh = [h for h in hs if not isinstance(h, str)]; b['height_nan'] = len(hs) - len(fh)
    if not b['height_nan']: del b['height_nan']
    b['height_stats'] = {'min': min(fh), 'max': max(fh), 'mean': sum(fh) / len(fh)}
    b['heightRange_matches'] = all(not isinstance(v, str) for v in b['heightRange']) and \
        math.isclose(min(fh), b['heightRange'][0], abs_tol=1e-3) and math.isclose(max(fh), b['heightRange'][1], abs_tol=1e-3)
    b['material_counts'] = {str(k): v for k, v in sorted(collections.Counter(mats[1::2]).items())}
    b['empty_squares'] = sum(1 for fl in mats[0::2] if (fl >> 3) & 7)
    pins = []; pin_data = []
    if ver >= 2:
        for _ in range(11):
            n = r.u16(); pins.append(n); pin_data.append(r.take(n).hex())
    b['pin_map_sizes'] = pins
    if r.pad not in (None, 0): b['pad_byte'] = r.pad
    if b['lightScale'] != -1:
        lw = (sx << b['lightScale']) + 1
        lm = r.compressed(2 * lw * lw) if ver >= 4 else r.take(2 * lw * lw)
        b['light_map'] = {'width': lw, 'bytes': len(lm)}
    if ver > 4:
        n = r.i32(); b['hiresLightMapSize'] = n; hires = r.take(n)
    if ver >= 3:
        hv = r.i32(); b['hrlm_version'] = hv; cnt = r.i32() if hv > 0 else 0; b['hrlm_count'] = cnt
        if hv == 3:      # GridHrlmList::Version: the pools and the entries (GridBlock::read)
            pools = [r.i32(), r.i32(), r.i32()]; b['hrlm_pools'] = pools
            if min(pools + [cnt]) < 0: raise ValueError('hrlm: negative count %d or pool sizes %s' % (cnt, pools))
            ents = [HRLM.unpack(r.take(12)) for _ in range(cnt)]
            cp = r.take(2 * pools[0]); it = r.take(pools[1]); tt = r.take(4 * pools[2])
            b['hrlm'] = {'entries': [{'pos': [e[0], e[1]], 'flags': e[2], 'compression': e[3], 'resolutions': e[4],
                                      'nColors': e[5], 'color': e[6]} for e in ents],
                         'colorPool': list(struct.unpack('<%dH' % pools[0], cp)), 'indexTable': it.hex(),
                         'treeTable': list(struct.unpack('<%dI' % pools[2], tt))}
        elif r.end - r.p in (12, 16) and not cnt and not any(r.d[r.p:r.end]):
            # GridBlock::write always writes count and the three pool sizes; the reader reads the count only for version > 0
            # and the pools only for version 3, so retail leaves these zeros unread (hrlm versions 0, 1, 2 seen)
            b['hrlm_unread'] = [r.i32() for _ in range((r.end - r.p) // 4)]
    if r.p != r.end: raise ValueError('GridBlock %s: %d bytes left at the end (%s; fields %s)' % (b['nameId'], r.end - r.p,
        r.d[r.p:r.end].hex(), {k: b.get(k) for k in ('lightScale', 'pin_map_sizes', 'hiresLightMapSize', 'hrlm_version', 'hrlm_count')}))
    if grid or full:
        b['heights'] = [list(hs[y * (sx + 1):(y + 1) * (sx + 1)]) for y in range(sy + 1)]
        b['materials'] = [[[mats[2 * (y * sx + x)], mats[2 * (y * sx + x) + 1]] for x in range(sx)] for y in range(sy)]
    if full:
        b['pin_maps'] = pin_data
        if b['lightScale'] != -1:
            lw = b['light_map']['width']; v = struct.unpack('<%dH' % (lw * lw), lm)
            b['light_map']['rows'] = [list(v[y * lw:(y + 1) * lw]) for y in range(lw)]
        if ver > 4: b['hiresLightMap'] = hires.hex()
    return b


def build_grid_block(b):
    ver = b['version']; w = W(); sx, sy = b['size']
    w.raw(bytes.fromhex(b['nameId_raw']) if 'nameId_raw' in b else b['nameId'].encode('latin-1').ljust(16, b'\0'))
    w.i32(b['detailCount']); w.i32(b['lightScale']); w.f(*b['heightRange']); w.i32(sx); w.i32(sy)
    mats = bytes(v for row in b['materials'] for sq in row for v in sq)
    if ver >= 4:
        w.compressed(b''.join(fbytes(h) for row in b['heights'] for h in row))
        w.compressed(mats)
    else:
        hr = b['height_rows_v1']; w.f(*hr['top'])
        for m in hr['middle']:
            w.f(m['scale']); w.f(m['first']); w.raw(struct.pack('<%db' % len(m['deltas']), *m['deltas'])); w.f(m['last'])
        w.f(*hr['bottom']); w.raw(mats)
    if ver >= 2:
        for p in b['pin_maps']: pd = bytes.fromhex(p); w.u16(len(pd)); w.raw(pd)
    if b['lightScale'] != -1:
        lm = struct.pack('<%dH' % (b['light_map']['width'] ** 2), *[v for row in b['light_map']['rows'] for v in row])
        if ver >= 4: w.compressed(lm)
        else: w.raw(lm)
    if ver > 4:
        hr = bytes.fromhex(b['hiresLightMap']); w.i32(len(hr)); w.raw(hr)
    if ver >= 3:
        hv = b['hrlm_version']; w.i32(hv)
        if hv > 0: w.i32(b['hrlm_count'])
        if hv == 3:
            h = b['hrlm']; it = bytes.fromhex(h['indexTable'])
            w.i32(len(h['colorPool'])); w.i32(len(it)); w.i32(len(h['treeTable']))
            for e in h['entries']:
                w.raw(HRLM.pack(e['pos'][0], e['pos'][1], e['flags'], e['compression'], e['resolutions'], e['nColors'], e['color']))
            w.raw(struct.pack('<%dH' % len(h['colorPool']), *h['colorPool'])); w.raw(it)
            w.raw(struct.pack('<%dI' % len(h['treeTable']), *h['treeTable']))
        for v in b.get('hrlm_unread', []): w.i32(v)
    return wrap(b'GBLK', ver, w.b, b.get('pad_byte'))


# ------------------------------------------------------------------ material list (.dml: PERS TS::MaterialList)
MAT_VER_BYTES = {1: 48, 2: 48, 3: 60, 4: 64}   # TS::Material::read per version (Params is 64 B; v1 map file char[16], v2 without the
                                              # last four fields, v3 without fUseDefaultProps)
SURFACE = ['Default', 'Concrete', 'Carpet', 'Metal', 'Glass', 'Plastic', 'Wood', 'Marble', 'Snow', 'Ice', 'Sand', 'Mud', 'Stone',
           'SoftEarth', 'PackedEarth']


def material_list(d):
    """PERS block (Persistent::Base::store): 'PERS', u32 size, u16 class-name length n, the name padded to (n+1)&~1 bytes, u32
    version, then MaterialList::write: i32 fnDetails, i32 fnMaterials, fnDetails*fnMaterials Material::Params"""
    r = R(d)
    if r.take(4) != b'PERS': raise Refused('not a PERS object')
    size = struct.unpack('<I', r.take(4))[0]
    if size + 8 + (size & 1) != len(d): raise Refused('PERS size %d + 8 (+ pad) != file %d' % (size, len(d)))
    r.end = size + 8; pad = d[-1] if size & 1 else None
    n = struct.unpack('<h', r.take(2))[0]; nm = r.take((n + 1) & ~1)
    cls = nm[:n].decode('latin-1')
    if cls != 'TS::MaterialList': raise Refused('PERS class %s, not TS::MaterialList' % cls)
    ver = r.i32()
    if ver not in MAT_VER_BYTES: raise Refused('MaterialList version %d (known 1-4)' % ver)
    t = {'tag': 'PERS', 'class': cls, 'version': ver, 'nDetails': r.i32(), 'nMaterials': r.i32(), 'materials': []}
    if (n & 1) and nm[n:] != b'\0': t['name_pad_hex'] = nm[n:].hex()
    if pad not in (None, 0): t['pad_byte'] = pad
    mlen = 16 if ver == 1 else 32
    for _ in range(t['nDetails'] * t['nMaterials']):
        raw = r.take(MAT_VER_BYTES[ver])
        fl, _, idx, rgb = struct.unpack_from('<ifi4s', raw, 0); alpha = fval(raw[4:8]); mf = raw[16:16 + mlen]
        m = {'flags': fl, 'type': ['Null', 'Palette', 'RGB', 'Texture'][fl & 15] if fl & 15 < 4 else fl & 15,
             'alpha': alpha, 'index': idx, 'rgb': list(rgb), 'mapFile': mf.split(b'\0')[0].decode('latin-1')}
        if mf != m['mapFile'].encode('latin-1').ljust(mlen, b'\0'): m['mapFile_raw'] = mf.hex()
        if ver >= 3:
            o = 16 + mlen; st = struct.unpack_from('<i', raw, o)[0]
            m.update(surfaceType=st, elasticity=fval(raw[o + 4:o + 8]), friction=fval(raw[o + 8:o + 12]))
            if 0 <= st < len(SURFACE): m['surface'] = SURFACE[st]
        if ver == 1: m['tail_hex'] = raw[16 + mlen:].hex()   # v1: the 48 bytes are read over the v2+ layout (retail does so)
        if ver == 4: m['useDefaultProps'] = struct.unpack_from('<I', raw, 60)[0]
        t['materials'].append(m)
    if r.p != r.end: raise Refused('MaterialList: %d bytes left' % (r.end - r.p))
    return t


def build_material_list(t):
    w = W(); cls = t['class'].encode('latin-1'); w.raw(struct.pack('<h', len(cls)))
    w.raw(cls + (bytes.fromhex(t['name_pad_hex']) if 'name_pad_hex' in t else b'\0' * (len(cls) & 1)))
    w.i32(t['version']); w.i32(t['nDetails']); w.i32(t['nMaterials']); ver = t['version']; mlen = 16 if ver == 1 else 32
    for m in t['materials']:
        w.i32(m['flags']); w.f(m['alpha']); w.i32(m['index']); w.raw(bytes(m['rgb']))
        w.raw(bytes.fromhex(m['mapFile_raw']) if 'mapFile_raw' in m else m['mapFile'].encode('latin-1').ljust(mlen, b'\0'))
        if ver == 1: w.raw(bytes.fromhex(m['tail_hex']))
        elif ver >= 3: w.i32(m['surfaceType']); w.f(m['elasticity'], m['friction'])
        if ver == 4: w.u32(m['useDefaultProps'])
    body = bytes(w.b); size = len(body)
    out = b'PERS' + struct.pack('<I', size) + body
    if size & 1: out += bytes([t.get('pad_byte') or 0])
    return out


# ------------------------------------------------------------------ volume container (' VOL' / 'PVOL')
def vol_parse(d):
    """the whole volume as an ordered list of blocks (BlockRWStream: tag, u32 size | 0x80000000 when DWORD-aligned, data, zero
    fill to a 4-byte (flag) or 2-byte (no flag) boundary, Tribes blkstrm.h getBlockSize): 'VBLK' member blocks from offset 8 up to
    the table offset in the header, then the tables ('vols' names, 'voli' index, written WORD-aligned; ' VOL' files have an empty
    pair first). Refuses what it cannot represent exactly."""
    if len(d) < 8 or d[:4] not in (b'PVOL', b' VOL'): raise Refused('not a Darkstar volume (first bytes %r)' % d[:4])
    tab = struct.unpack_from('<I', d, 4)[0]
    if tab + 8 > len(d): raise Refused('truncated volume: table offset %#x, file ends at %#x (no member names)' % (tab, len(d)))

    def block(o, limit):
        wd = struct.unpack_from('<I', d, o + 4)[0]; ln = wd & 0xFFFFFF; e = o + 8 + ln
        a = (e + 3) & ~3 if wd & 0x80000000 else (e + 1) & ~1
        if e > limit: raise Refused('block %r at %#x runs past %#x' % (d[o:o + 4], o, limit))
        return {'offset': o, 'tag': d[o:o + 4], 'flags': wd >> 24, 'data': d[o + 8:e], 'pad': d[e:min(a, limit)],
                'pad_cut': max(0, a - limit)}, min(a, limit)
    blocks = []; o = 8
    while o < tab:
        if d[o:o + 4] != b'VBLK': raise Refused('no VBLK at %#x (before the tables at %#x)' % (o, tab))
        b, o = block(o, tab); blocks.append(b)
    if o != tab: raise Refused('blocks end at %#x, tables at %#x' % (o, tab))
    tables = []
    while o < len(d):
        if d[o:o + 4] not in (b'vols', b'voli') or o + 8 > len(d): raise Refused('unknown table %r at %#x' % (d[o:o + 4], o))
        b, o = block(o, len(d)); b['tag'] = b['tag'].decode(); tables.append(b)
    return d[:4], blocks, tables


def vol_layout(d):
    """dump form of the volume: members in index order with their data (decompressed), the order of the blocks in the file, the
    tables; every field build_vol would otherwise derive is checked here, and kept only when it differs"""
    magic, blocks, tables = vol_parse(d)
    ni = max(i for i, t in enumerate(tables) if t['tag'] == 'vols'); ii = max(i for i, t in enumerate(tables) if t['tag'] == 'voli')
    names = tables[ni]['data']; idx = tables[ii]['data']
    if len(idx) % 17: raise Refused('index of %d bytes is not a multiple of 17' % len(idx))
    by_off = {b['offset']: k for k, b in enumerate(blocks)}
    ents = [struct.unpack_from('<IIIIB', idx, 17 * k) for k in range(len(idx) // 17)]
    members = []; used = {}
    for k, (ident, no, off, size, comp) in enumerate(ents):
        if off not in by_off: raise Refused('index entry %d points at %#x, not a VBLK' % (k, off))
        if off in used: raise Refused('index entries %d and %d share the block at %#x' % (used[off], k, off))
        used[off] = k; blk = blocks[by_off[off]]
        if no >= len(names) or b'\0' not in names[no:]: raise Refused('entry %d: name offset %d outside the name table' % (k, no))
        name = names[no:names.index(b'\0', no)].decode('latin-1')
        m = {'name': name, 'compression': comp, 'size': size}
        if ident: m['id'] = ident
        if comp == 0:
            data = blk['data']
            if len(data) != size: raise Refused('%s: stored member of %d bytes, index says %d' % (name, len(data), size))
        elif comp == 3:
            data = lzh_decode(blk['data'])[:size]
            if len(data) != size: raise Refused('%s: LZH member decodes to %d of %d bytes' % (name, len(data), size))
            if lzh_encode(data) != blk['data']: m['stored_b64'] = B64(blk['data'])   # re-encoding differs: keep the stream
        else: raise Refused('%s: compression %d (only 0 stored and 3 LZH are known)' % (name, comp))
        if blk['flags'] != 0x80: m['vblk_flags'] = blk['flags']
        if any(blk['pad']) or blk['pad_cut']: m['pad_hex'] = blk['pad'].hex()
        m['_data'] = data; m['_block'] = by_off[off]; members.append(m)
    orphans = [k for k in range(len(blocks)) if blocks[k]['offset'] not in used]
    if orphans: raise Refused('%d VBLK blocks not in the index (first at %#x)' % (len(orphans), blocks[orphans[0]]['offset']))
    vol = {'magic': magic.decode('latin-1')}
    order = sorted(range(len(members)), key=lambda k: members[k]['_block'])
    vol['block_order'] = order                    # member index of the 1st, 2nd, ... block in the file
    # name table: derived = names in index order, each with its NUL; offsets derived from it
    derived = b''.join(m['name'].encode('latin-1') + b'\0' for m in members)
    offs = []; p = 0
    for m in members: offs.append(p); p += len(m['name'].encode('latin-1')) + 1
    if names != derived or [e[1] for e in ents] != offs:
        vol['names_b64'] = B64(names); vol['name_offsets'] = [e[1] for e in ents]
    tl = []
    for i, t in enumerate(tables):
        e = {'tag': t['tag']}
        if i == ni: e['role'] = 'names'
        elif i == ii: e['role'] = 'index'
        else: e['data_b64'] = B64(t['data'])
        if t['flags']: e['flags'] = t['flags']
        last = i == len(tables) - 1     # the last block's filler is never written: the stream cannot seek past the end of the
        if (t['pad'] if last else (any(t['pad']) or t['pad_cut'])): e['pad_hex'] = t['pad'].hex()   # file (157 of 157)
        tl.append(e)
    vol['tables'] = tl
    return vol, members


def build_vol(vol, members_data):
    """members_data: per member (index order) its bytes (decompressed); returns the volume file"""
    mem = vol['members']; out = bytearray(vol['magic'].encode('latin-1') + b'\0\0\0\0'); offs = [None] * len(mem)
    for k in vol['block_order']:
        m = mem[k]; data = members_data[k]
        if m['compression'] == 3: payload = UNB64(m['stored_b64']) if 'stored_b64' in m else lzh_encode(data)
        else: payload = data
        offs[k] = len(out)
        fl = m.get('vblk_flags', 0x80)
        out += b'VBLK' + struct.pack('<I', len(payload) | (fl << 24)) + payload
        out += bytes.fromhex(m['pad_hex']) if 'pad_hex' in m else bytes((-len(out)) % (4 if fl & 0x80 else 2))
    struct.pack_into('<I', out, 4, len(out))
    if 'names_b64' in vol: names = UNB64(vol['names_b64']); noffs = vol['name_offsets']
    else:
        names = b''.join(m['name'].encode('latin-1') + b'\0' for m in mem); noffs = []; p = 0
        for m in mem: noffs.append(p); p += len(m['name'].encode('latin-1')) + 1
    idx = b''.join(struct.pack('<IIIIB', m.get('id', 0), noffs[k], offs[k], m['size'], m['compression']) for k, m in enumerate(mem))
    for i, t in enumerate(vol['tables']):
        data = names if t.get('role') == 'names' else idx if t.get('role') == 'index' else UNB64(t['data_b64'])
        fl = t.get('flags', 0)
        out += t['tag'].encode() + struct.pack('<I', len(data) | (fl << 24)) + data
        if 'pad_hex' in t: out += bytes.fromhex(t['pad_hex'])
        elif i < len(vol['tables']) - 1: out += bytes((-len(out)) % (4 if fl & 0x80 else 2))
    return bytes(out)



# ------------------------------------------------------------------ Tribes .ted: a ZIP archive of the .dtf and .dtb members (348th)
def zip_parse(d):
    """a ZIP archive (the Tribes community's .ted form) -> (layout dict, [(name, data)]). Layout: everything the archive holds that
    the members do not (per entry the DOS time and date, version made by / needed, flag, attributes, the extra fields and comment,
    how the data was packed; the archive comment). Entries must be contiguous (local header + data, no data descriptor), in the
    order of the central directory, with nothing before, between or after: anything else is refused with the reason."""
    import zlib
    e = d.rfind(b'PK\x05\x06')
    if e < 0 or e + 22 > len(d): raise Refused('zip: no end-of-central-directory record')
    disk, cdisk, nd, nt, csize, coff, clen = struct.unpack_from('<HHHHIIH', d, e + 4)
    if disk or cdisk or nd != nt: raise Refused('zip: multi-disk archive')
    if e + 22 + clen != len(d): raise Refused('zip: %d bytes after the end record and its comment' % (len(d) - e - 22 - clen))
    if coff + csize != e: raise Refused('zip: central directory not directly before the end record')
    lay = {'archive_comment_b64': B64(d[e + 22:]), 'entries': []}; mems = []; pos = 0; q = coff
    for k in range(nt):
        if d[q:q + 4] != b'PK\x01\x02': raise Refused('zip: bad central header %d' % k)
        (vm, vn, fl, meth, tm, dt, crc, cs, us, nl, el, cl, dsk, ia, ea, lo) = struct.unpack_from('<HHHHHHIIIHHHHHII', d, q + 4)
        name = d[q + 46:q + 46 + nl]; cex = d[q + 46 + nl:q + 46 + nl + el]; com = d[q + 46 + nl + el:q + 46 + nl + el + cl]; q += 46 + nl + el + cl
        if lo != pos: raise Refused('zip: entry %d starts at %d, expected %d (gap or reorder)' % (k, lo, pos))
        if d[lo:lo + 4] != b'PK\x03\x04': raise Refused('zip: bad local header %d' % k)
        (lvn, lfl, lmeth, ltm, ldt, lcrc, lcs, lus, lnl, lel) = struct.unpack_from('<HHHHHIIIHH', d, lo + 4)
        if fl & 8: raise Refused('zip: data descriptor (flag bit 3) in entry %d' % k)
        if (lfl, lmeth, ltm, ldt, lcrc, lcs, lus) != (fl, meth, tm, dt, crc, cs, us) or d[lo + 30:lo + 30 + lnl] != name:
            raise Refused('zip: local header of entry %d differs from the central one' % k)
        lex = d[lo + 30 + lnl:lo + 30 + lnl + lel]; o = lo + 30 + lnl + lel; comp = d[o:o + cs]; pos = o + cs
        if len(comp) != cs: raise Refused('zip: entry %d data past the end' % k)
        if meth == 0: data = comp
        elif meth == 8: data = zlib.decompress(comp, -15)
        else: raise Refused('zip: compression method %d' % meth)
        if len(data) != us or zlib.crc32(data) != crc: raise Refused('zip: entry %d size or CRC differs' % k)
        ent = {'name': name.decode('latin-1'), 'version_made': vm, 'version_needed_central': vn, 'version_needed_local': lvn, 'flag': fl,
               'method': meth, 'dos_time': tm, 'dos_date': dt, 'internal_attr': ia, 'external_attr': ea,
               'local_extra_b64': B64(lex), 'central_extra_b64': B64(cex), 'comment_b64': B64(com)}
        if meth == 8:
            for lv in (6, 5, 9, 1, 2, 3, 4, 7, 8):
                co = zlib.compressobj(lv, 8, -15)
                if co.compress(data) + co.flush() == comp: ent['deflate_zlib_level'] = lv; break
            else: ent['deflate_stream_b64'] = B64(comp)   # not zlib's output (another packer): the stream is kept as it is
        lay['entries'].append(ent); mems.append((ent['name'], data))
    if pos != coff: raise Refused('zip: %d bytes between the last entry and the central directory' % (coff - pos))
    return lay, mems


def zip_build(lay, datas):
    import zlib
    out = bytearray(); cen = bytearray()
    for ent, data in zip(lay['entries'], datas):
        name = ent['name'].encode('latin-1'); lex = UNB64(ent['local_extra_b64']); cex = UNB64(ent['central_extra_b64']); com = UNB64(ent['comment_b64'])
        if ent['method'] == 0: comp = bytes(data)
        elif 'deflate_stream_b64' in ent: comp = UNB64(ent['deflate_stream_b64'])
        else:
            co = zlib.compressobj(ent['deflate_zlib_level'], 8, -15); comp = co.compress(bytes(data)) + co.flush()
        crc = zlib.crc32(bytes(data)); off = len(out)
        out += struct.pack('<4sHHHHHIIIHH', b'PK\x03\x04', ent['version_needed_local'], ent['flag'], ent['method'], ent['dos_time'],
                           ent['dos_date'], crc, len(comp), len(data), len(name), len(lex)) + name + lex + comp
        cen += struct.pack('<4sHHHHHHIIIHHHHHII', b'PK\x01\x02', ent['version_made'], ent['version_needed_central'], ent['flag'],
                           ent['method'], ent['dos_time'], ent['dos_date'], crc, len(comp), len(data), len(name), len(cex), len(com),
                           0, ent['internal_attr'], ent['external_attr'], off) + name + cex + com
    ac = UNB64(lay['archive_comment_b64']); n = len(lay['entries'])
    return bytes(out + cen + struct.pack('<4sHHHHIIH', b'PK\x05\x06', 0, 0, n, n, len(cen), len(out), len(ac)) + ac)


# ------------------------------------------------------------------ dump / build
def member_kind(name, data):
    if data[:4] == b'GFIL': return 'GridFile'
    if data[:4] == b'GBLK': return 'GridBlock'
    if data[:4] == b'PERS': return 'PERS %s' % data[10:10 + struct.unpack_from('<h', data, 8)[0]].decode('latin-1')
    return 'other: %s' % (data[:4].hex() if data else 'empty')


def dump_dir(path, grid=False):
    """a folder of extracted members (X.ted.vol/ holding X.ted.dtf-or-X.dtf and X.ted#N.dtb, as data/assets_corpus keeps them): read
    like a volume, without the rebuild proof (the volume file itself is not there)"""
    out = {'format': 'ted_tool 1', 'file': os.path.basename(path.rstrip('/')), 'folder': True, 'members': [], 'blocks': []}
    for n in sorted(os.listdir(path)):
        fp = os.path.join(path, n)
        if not os.path.isfile(fp) or not n.lower().endswith(('.dtf', '.dtb')): continue
        data = open(fp, 'rb').read(); m = {'name': n, 'size': len(data), 'sha256': hashlib.sha256(data).hexdigest(), 'kind': member_kind(n, data)}
        if data[:4] == b'GFIL': out['grid_file'] = grid_file(data); out['grid_file']['member'] = n
        elif data[:4] == b'GBLK': blk = grid_block(data, grid); blk['member'] = n; out['blocks'].append(blk)
        out['members'].append(m)
    if 'grid_file' not in out: raise Refused('folder %s holds no GridFile (.dtf)' % path)
    return out


def dump(path, grid=False, full=False, verify=True):
    if os.path.isdir(path):
        if full: raise Refused('a folder of members cannot be dumped --full (the volume file is not there)')
        return dump_dir(path, grid)
    d = open(path, 'rb').read()
    out = {'format': 'ted_tool 1', 'file': os.path.basename(path), 'bytes': len(d), 'sha256': hashlib.sha256(d).hexdigest()}
    if full: out['full'] = True
    if d[:4] in (b'PVOL', b' VOL') or d[:2] == b'PK':
        out['members'] = []; out['blocks'] = []
        if d[:2] == b'PK':   # Tribes .ted (348th): the zip's members are the .dtf and the .dtb files
            lay, zm = zip_parse(d); out['container'] = 'zip'
            if full: out['zip'] = lay
            src = [(n, len(x), 'zip', 'ok', x, None) for n, x in zm]
        elif full:
            vol, mems = vol_layout(d); vol['members'] = []; out['volume'] = vol
            src = [(m['name'], m['size'], m['compression'], 'ok', m['_data'], m) for m in mems]
        else:
            src = [(n, s, c, st, data, None) for n, s, c, st, data in members_raw(d)]
        for name, size, comp, status, data, vm in src:
            m = {'name': name, 'size': size, 'compression': comp, 'status': status}
            if data is not None:
                m['sha256'] = hashlib.sha256(data).hexdigest(); m['kind'] = member_kind(name, data)
                if data[:4] == b'GFIL': out['grid_file'] = grid_file(data, full); out['grid_file']['member'] = name
                elif data[:4] == b'GBLK': blk = grid_block(data, grid, full); blk['member'] = name; out['blocks'].append(blk)
                elif m['kind'] == 'PERS TS::MaterialList':
                    ml = material_list(data); ml['member'] = name; out.setdefault('material_lists', []).append(ml)
                elif full: m['data_b64'] = B64(data)
            out['members'].append(m)
            if vm is not None:
                vol['members'].append({k: v for k, v in vm.items() if not k.startswith('_')})
    elif d[:4] == b'GFIL': out['grid_file'] = grid_file(d, full)
    elif d[:4] == b'GBLK': out['blocks'] = [grid_block(d, grid, full)]
    elif d[:4] == b'PERS': out['material_lists'] = [material_list(d)]
    else: raise Refused('not a volume, GFIL, GBLK or PERS TS::MaterialList: %r' % d[:4])
    if full and verify:   # prove the dump is complete: every member and the file must build back byte-identical
        verify_full(json.loads(json.dumps(out)), d)
    return out


def verify_full(t, d):
    if 'volume' in t or 'zip' in t:
        mb = member_bytes(t, check=True)
        for m, (bad, got) in zip(t['members'], mb):
            if bad: raise Refused('member %s does not build back byte-identical (%s)' % (m['name'], bad))
        got = zip_build(t['zip'], [x for _, x in mb]) if 'zip' in t else build_vol(t['volume'], [x for _, x in mb])
    else: got = build(t)
    if got != d: raise Refused('the file does not build back byte-identical%s' % (' (its members do)' if 'volume' in t else ''))
    return got


def member_bytes(t, check=False):
    """bytes of each member of a full dump, in index order; with check, (problem or None, bytes) against the dump's sha256"""
    gf = t.get('grid_file'); bl = {b['member']: b for b in t.get('blocks', [])}; res = []
    ml = {x['member']: x for x in t.get('material_lists', []) if 'member' in x}
    for m in t['members']:
        if gf is not None and gf.get('member') == m['name']: data = build_grid_file(gf)
        elif m['name'] in bl: data = build_grid_block(bl[m['name']])
        elif m['name'] in ml: data = build_material_list(ml[m['name']])
        else: data = UNB64(m['data_b64'])
        if check:
            res.append((None if hashlib.sha256(data).hexdigest() == m['sha256'] else 'sha256 differs, %d bytes, held %d' % (
                len(data), m['size']), data))
        else: res.append(data)
    return res


def build(t):
    if not t.get('full'): raise Refused('the JSON is not a full dump (make it with dump --full)')
    if 'zip' in t: return zip_build(t['zip'], member_bytes(t))
    if 'volume' in t: return build_vol(t['volume'], member_bytes(t))
    if 'grid_file' in t: return build_grid_file(t['grid_file'])
    if t.get('material_lists'): return build_material_list(t['material_lists'][0])
    return build_grid_block(t['blocks'][0])


def heights(path, out_csv, t=None):
    """the whole terrain: each blockMap id -> member '<file>#<id>.dtb' (GridBlockList::loadBlock, makeBlockName); each block's
    (size+1)^2 grid, the edge shared with the next block written once; x east, y in the order the rows are stored"""
    t = t or dump(path, grid=True); g = t['grid_file']
    by_id = {}
    for b in t['blocks']:
        m = b['member'].rsplit('#', 1)
        if len(m) == 2 and m[1].lower().endswith('.dtb'): by_id[int(m[1][:-4])] = b
    sq = g['square_m']; n = 0; rows = g['blockMap']
    with open(out_csv, 'w') as fh:
        fh.write('x_m,y_m,height_m,block_id\n')
        for by, row in enumerate(rows):
            for bx, bid in enumerate(row):
                b = by_id.get(bid)
                if b is None: raise ValueError('block id %s at %d,%d: no member #%s.dtb' % (bid, bx, by, bid))
                sx, sy = b['size']
                for y in range(sy + (by == len(rows) - 1)):
                    for x in range(sx + (bx == len(row) - 1)):
                        fh.write('%d,%d,%.4f,%d\n' % ((bx * sx + x) * sq, (by * sy + y) * sq, b['heights'][y][x], bid)); n += 1
    return n


def roundtrip_one(p):
    """dump --full -> JSON text -> build -> compare; then the heights CSV of the original and of the rebuilt file"""
    import tempfile
    try:
        d = open(p, 'rb').read()
        t = dump(p, full=True, verify=False)
        got = verify_full(json.loads(json.dumps(t)), d)   # refuses unless every member and the file build back identical
        res = 'OK'
        extra = ''
        if 'grid_file' in t and t.get('blocks'):
            with tempfile.TemporaryDirectory() as td:
                rp = os.path.join(td, 'rebuilt.ted.vol'); open(rp, 'wb').write(got)
                a, b = os.path.join(td, 'a.csv'), os.path.join(td, 'b.csv')
                heights(p, a); heights(rp, b)
                same = open(a, 'rb').read() == open(b, 'rb').read()
                extra = ', heights CSV %s' % ('same' if same else 'DIFFERENT')
                if not same: res = 'DIFF'
        vers = collections.Counter(b['version'] for b in t.get('blocks', []))
        kinds = collections.Counter(m.get('kind', '?') for m in t.get('members', []))
        return '%s %s: %d bytes, members %d (%s), block versions %s%s' % (res, p, len(d), len(t.get('members', [])),
            ', '.join('%s %d' % kv for kv in sorted(kinds.items())), dict(sorted(vers.items())), extra)
    except Refused as e:
        return 'REFUSED %s: %s' % (p, e)
    except Exception as e:
        return 'FAIL %s: %s: %s' % (p, type(e).__name__, e)


def dml_gate(roots):
    """every distinct .dml held: loose files and members of every Darkstar volume under the roots (stored or LZH), by sha256;
    each decoded, written to JSON text, read back, built and compared"""
    seen = {}; vols = 0; errs = collections.Counter()
    for root in roots:
        for dp, dn, fn in os.walk(root):
            dn[:] = sorted(x for x in dn if 'wineprefix' not in x)
            for f in sorted(fn):
                p = os.path.join(dp, f)
                if os.path.islink(p): continue
                try:
                    if f.lower().endswith('.dml'):
                        d = open(p, 'rb').read(); seen.setdefault(hashlib.sha256(d).hexdigest(), (p, d)); continue
                    with open(p, 'rb') as fh:
                        if fh.read(4) not in (b'PVOL', b' VOL'): continue
                    d = open(p, 'rb').read(); vols += 1
                    s0 = d.rfind(b'vols'); n = struct.unpack_from('<I', d, s0 + 4)[0] & 0xFFFFFF
                    if b'.dml' not in d[s0:s0 + 8 + n].lower(): continue
                    for name, size, comp, st, data in members_raw(d):
                        if name.lower().endswith('.dml'):
                            if data is None: errs['dml member not readable: ' + st] += 1
                            else: seen.setdefault(hashlib.sha256(data).hexdigest(), (p + '#' + name, data))
                except Exception as e:
                    errs[type(e).__name__] += 1
    c = collections.Counter(); vers = collections.Counter(); refused = collections.Counter()
    for h, (p, d) in sorted(seen.items(), key=lambda kv: kv[1][0]):
        try:
            t = json.loads(json.dumps(material_list(d)))
            ok = build_material_list(t) == d; c['OK' if ok else 'DIFF'] += 1; vers[t['version']] += 1
            if not ok: print('DIFF', p)
        except Refused as e:
            c['REFUSED'] += 1; refused[str(e)[:60]] += 1
    print('volumes read %d (unreadable %s); distinct .dml %d: %s; versions %s' % (vols, dict(errs), len(seen), dict(c), dict(vers)))
    for k, v in refused.most_common(): print('  refused %d: %s' % (v, k))


def hrlm_selftest(path):
    """no held block has hi-res light maps (hrlm version 3 with entries): take the first block of PATH, give it two made-up
    entries, a 5-word color pool, a 3-byte index table and a 2-node tree, and prove read -> JSON -> build is exact; made data,
    not a gate on held files"""
    d = open(path, 'rb').read()
    data = next(x for n, s, c, st, x in members_raw(d) if x and x[:4] == b'GBLK') if d[:4] in (b'PVOL', b' VOL') else d
    b = grid_block(data, full=True)
    if b['version'] < 3: raise Refused('block version %d has no hrlm field' % b['version'])
    b.pop('hrlm_unread', None)
    b.update(hrlm_version=3, hrlm_count=2, hrlm={'entries': [
        {'pos': [3, 7], 'flags': 0, 'compression': 5, 'resolutions': 3, 'nColors': 0, 'color': 0},
        {'pos': [-1, 2], 'flags': 1, 'compression': 0, 'resolutions': 1, 'nColors': 0, 'color': 0x1234}],
        'colorPool': [1, 2, 3, 4, 65535], 'indexTable': '00ff7f', 'treeTable': [0, 4294967295]})
    made = build_grid_block(json.loads(json.dumps(b)))
    back = grid_block(made, full=True); again = build_grid_block(json.loads(json.dumps(back)))
    ok = again == made and back['hrlm'] == b['hrlm']
    print('%s: hrlm v3 block of %d bytes (2 entries, pools [5, 3, 2]) %s' % (path, len(made), 'reads and builds back exactly' if ok else 'DIFFERS'))
    return ok


# ------------------------------------------------------------------ make: a new terrain from a heightfield + a material map (A-021)
MAKE_DEFAULTS = {'blocks': [12, 12], 'squares': 64, 'scale': 5, 'detailCount': 7, 'blockPattern': 2, 'origin': [0, 0],
                 'version': 5, 'magic': 'PVOL', 'light': {'mode': 'full'}}   # every stock 1.004 multiplayer terrain (stock_terrains.csv)


def _f32(x): return struct.unpack('<f', struct.pack('<f', x))[0]


def _grid_csv(path, conv):
    return [[conv(v) for v in ln.split(',')] for ln in open(path) if ln.strip() and not ln.lstrip().startswith('#')]


def lixel(r, g, b):
    """GridBlock::buildLightMapTest's packing (recon/terrain/code/grdBlock.cpp, retail 1.000): bits 12-15 the intensity
    (.22 r + .67 g + .11 b, at most 1), 8-11 red, 4-7 green, 0-3 blue, each channel saturated to 0..1 first"""
    r, g, b = (min(1.0, max(0.0, v)) for v in (r, g, b))
    inten = min(1.0, r * .22 + g * .67 + b * .11)
    return (int(inten * 65535) & 0xF000) | (int(r * 15.9) << 8) | (int(g * 15.9) << 4) | int(b * 15.9)


def make_light(H, W, hs, light, scale):
    """whole-terrain lixel grid (lightScale 0: one lixel per height point). modes: full (0xffff, what GridBlock::setLightScale
    fills a new map with), lixel (one u16 value everywhere), sun (no shadows: ambient + colour * max(0, n . -aim), n from the
    neighbouring heights as buildLightMapTest makes it, here over the whole grid instead of per block). The game's own relight:
    console lightTerrain(terrainObj) then saveTerrain (tested headless on a dedicated server: docs/TED_FORMAT.md 'Light map')"""
    mode = light.get('mode', 'full')
    if mode == 'full': return [[0xFFFF] * W for _ in range(H)]
    if mode == 'lixel':
        v = int(light['lixel'])
        if not 0 <= v <= 0xFFFF: raise Refused('lixel %r is not a u16' % v)
        return [[v] * W for _ in range(H)]
    if mode != 'sun': raise Refused('light mode %r (full, lixel, sun)' % mode)
    ax, ay, az = light['aim']; al = math.sqrt(ax * ax + ay * ay + az * az)
    if not al: raise Refused('sun aim is a zero vector')
    ax, ay, az = ax / al, ay / al, az / al
    col = light.get('color', [0.6, 0.6, 0.6]); amb = light.get('ambient', [0.2, 0.2, 0.2]); nz = float(1 << (scale + 1)); out = []
    for y in range(H):
        row = []
        for x in range(W):
            nx = hs[y][max(x - 1, 0)] - hs[y][min(x + 1, W - 1)]; ny = hs[max(y - 1, 0)][x] - hs[min(y + 1, H - 1)][x]
            n = math.sqrt(nx * nx + ny * ny + nz * nz); d = max(0.0, -(nx * ax + ny * ay + nz * az) / n)
            row.append(lixel(*(amb[k] + col[k] * d for k in range(3))))
        out.append(row)
    return out


def make(spec, base_dir='.'):
    """spec 'ted_make 1' -> (volume bytes, the full-dump dict it was built from). Fields (defaults: MAKE_DEFAULTS):
    name (members NAME.ted.dtf, NAME.ted#ID.dtb), matListName (the world's .dml, e.g. Mars.terrain.dml), heights (rows, y outer
    (row j toward world +y, column i toward +x: tested headless), of
    blocks.x*squares+1 floats; blocks.y*squares+1 rows) or heights_csv, materials (rows of blocks.x*squares entries, each an index or
    [flags, index]; or one int for every square) or materials_csv, nMaterials (optional: refuse an index >= it), light, blocks, squares,
    scale, detailCount, blockPattern, origin, version (4 or 5), magic ('PVOL' or ' VOL'). One block per cell, id = y * blocks.x + x."""
    s = dict(MAKE_DEFAULTS); s.update(spec)
    if s.get('format') != 'ted_make 1': raise Refused('format must be "ted_make 1"')
    name = s['name']; nx, ny = s['blocks']; sq = s['squares']; W = nx * sq + 1; H = ny * sq + 1
    if not name or any(c in name for c in '\\/#\0'): raise Refused('name %r' % name)
    if sq < 1 or sq & (sq - 1): raise Refused('squares %r is not a power of two' % sq)
    if s['version'] not in (4, 5): raise Refused('version %r: make writes GridBlock 4 or 5' % s['version'])
    hs = s.get('heights') or _grid_csv(os.path.join(base_dir, s['heights_csv']), float)
    if len(hs) != H or any(len(r) != W for r in hs): raise Refused('heights must be %d rows of %d (blocks %dx%d of %d squares, +1)' % (H, W, nx, ny, sq))
    hs = [[_f32(float(v)) for v in r] for r in hs]
    if any(not math.isfinite(v) for r in hs for v in r): raise Refused('a height is not a finite float32')
    m = s.get('materials', 0) if 'materials_csv' not in s else _grid_csv(os.path.join(base_dir, s['materials_csv']), int)
    if isinstance(m, int): m = [[m] * (W - 1) for _ in range(H - 1)]
    if len(m) != H - 1 or any(len(r) != W - 1 for r in m): raise Refused('materials must be %d rows of %d squares' % (H - 1, W - 1))
    m = [[list(v) if isinstance(v, list) else [0, v] for v in r] for r in m]
    lim = s.get('nMaterials', 256)
    for r in m:
        for fl, ix in r:
            if not (0 <= fl <= 255 and 0 <= ix < min(lim, 256)): raise Refused('material [%r, %r]: flags 0..255, index 0..%d' % (fl, ix, min(lim, 256) - 1))
    lm = make_light(H, W, hs, s['light'], s['scale'])
    blocks = []
    for cy in range(ny):
        for cx in range(nx):
            i = cy * nx + cx; x0 = cx * sq; y0 = cy * sq
            bh = [hs[y][x0:x0 + sq + 1] for y in range(y0, y0 + sq + 1)]
            b = {'tag': 'GBLK', 'version': s['version'], 'nameId': 'block-%d' % i, 'detailCount': s['detailCount'], 'lightScale': 0,
                 'heightRange': [min(map(min, bh)), max(map(max, bh))], 'size': [sq, sq], 'heights': bh,
                 'materials': [m[y][x0:x0 + sq] for y in range(y0, y0 + sq)], 'pin_maps': [''] * 11,
                 'light_map': {'width': sq + 1, 'rows': [lm[y][x0:x0 + sq + 1] for y in range(y0, y0 + sq + 1)]},
                 'hrlm_version': 3, 'hrlm_count': 0, 'hrlm': {'entries': [], 'colorPool': [], 'indexTable': '', 'treeTable': []},
                 'member': '%s.ted#%d.dtb' % (name, i)}
            if s['version'] == 5: b['hiresLightMap'] = ''
            blocks.append(b)
    lo = min(map(min, hs)); hi = max(map(max, hs)); side = float(sq << s['scale'])
    g = {'tag': 'GFIL', 'version': 1, 'matListName': s['matListName'], 'lastBlockId': nx * ny, 'detailCount': s['detailCount'],
         'scale': s['scale'], 'bounds': [0.0, 0.0, lo, _f32(nx * side), _f32(ny * side), hi], 'origin': list(s['origin']),
         'heightRange': [lo, hi], 'size': [nx, ny], 'blockPattern': s['blockPattern'],
         'blockMap': [[cy * nx + cx for cx in range(nx)] for cy in range(ny)], 'blockList': [{'blockId': i, 'name': None} for i in range(nx * ny)],
         'member': '%s.ted.dtf' % name}
    import vol_pack   # the one volume writer (vol_pack.pack -> build_vol)
    datas = [build_grid_file(g)] + [build_grid_block(b) for b in blocks]
    names = [g['member']] + [b['member'] for b in blocks]
    return vol_pack.pack([(n, d, 0) for n, d in zip(names, datas)], s['magic']), {'grid_file': g, 'blocks': blocks}


def make_check(path, made):
    """re-dump the written volume (the reader, not the writer's dict) and compare heights, materials, light maps and GridFile"""
    t = dump(path, full=True); by = {b['member']: b for b in t['blocks']}; bad = []
    for b in made['blocks']:
        r = by.get(b['member'])
        if r is None: bad.append('%s missing' % b['member']); continue
        for k in ('heights', 'materials', 'heightRange', 'size', 'lightScale', 'detailCount', 'version'):
            if r[k] != b[k]: bad.append('%s %s' % (b['member'], k))
        if r['light_map']['rows'] != b['light_map']['rows']: bad.append('%s light_map' % b['member'])
    g = t['grid_file']
    for k in ('matListName', 'scale', 'size', 'blockMap', 'heightRange', 'detailCount', 'origin', 'blockPattern'):
        if g[k] != made['grid_file'][k]: bad.append('GridFile ' + k)
    return bad


def main():
    a = sys.argv[1:]
    if len(a) < 2: sys.exit(__doc__)
    grid = '--grid' in a; full = '--full' in a; a = [x for x in a if x not in ('--grid', '--full')]
    if a[0] == 'dump':
        t = dump(a[1], grid, full); s = json.dumps(t, indent=None if full else 1)
        if len(a) > 2: open(a[2], 'w').write(s); print('wrote', a[2])
        else: print(s)
    elif a[0] == 'build':
        data = build(json.load(open(a[1]))); open(a[2], 'wb').write(data); print('wrote', a[2], len(data), 'bytes')
    elif a[0] == 'roundtrip':
        jobs = 1; files = []; k = 1
        while k < len(a):
            if a[k] == '-j': jobs = int(a[k + 1]); k += 2
            elif a[k] == '--list': files += [x for x in open(a[k + 1]).read().split('\n') if x]; k += 2
            else: files.append(a[k]); k += 1
        if jobs > 1:
            import multiprocessing
            pool = multiprocessing.Pool(jobs); lines = pool.imap(roundtrip_one, files)
        else: lines = map(roundtrip_one, files)
        c = collections.Counter()
        for ln in lines: print(ln, flush=True); c[ln.split(' ', 1)[0]] += 1
        print('files %d: %s' % (len(files), ', '.join('%s %d' % kv for kv in sorted(c.items()))))
    elif a[0] == 'hrlm-selftest':
        sys.exit(0 if hrlm_selftest(a[1]) else 1)
    elif a[0] == 'make':
        spec = json.load(open(a[1])); data, made = make(spec, os.path.dirname(os.path.abspath(a[1])))
        open(a[2], 'wb').write(data); bad = make_check(a[2], made)
        print('wrote %s: %d bytes, %d members, sha256 %s; re-dump %s' % (a[2], len(data), 1 + len(made['blocks']),
              hashlib.sha256(data).hexdigest(), 'equal to the inputs' if not bad else 'DIFFERS: %s' % bad[:5]))
        sys.exit(1 if bad else 0)
    elif a[0] == 'dml-gate':
        dml_gate(a[1:])
    elif a[0] == 'check':
        bad = 0
        for p in a[1:]:
            try:
                t = dump(p); bl = t.get('blocks', []); g = t.get('grid_file', {})
                mism = [b['member'] if 'member' in b else b['nameId'] for b in bl if not b['heightRange_matches'] and b['version'] >= 4]
                old = sum(1 for b in bl if b['version'] < 4); loose = sum(1 for b in bl if b['version'] < 4 and not b['heightRange_matches'])
                print('%-4s %s: %d blocks, grid %s x %d m, pattern %s, materials %s, height %s..%s%s' % (
                    'OK' if not mism else 'DIFF', p, len(bl), g.get('size'), g.get('square_m', 0), g.get('blockPattern'),
                    g.get('matListName'), round(min(b['height_stats']['min'] for b in bl), 2) if bl else '-',
                    round(max(b['height_stats']['max'] for b in bl), 2) if bl else '-', '; range differs: %s' % mism if mism else '') +
                    (' (%d blocks of version 1-3, stored range not tight in %d)' % (old, loose) if old else ''))
                bad += bool(mism)
            except Exception as e:
                print('FAIL %s: %s' % (p, e)); bad += 1
        print('files %d, not OK %d' % (len(a) - 1, bad))
        sys.exit(1 if bad else 0)   # 348th: the exit code follows the verdict (a truncated or damaged file is exit 1)
    elif a[0] == 'heights':
        print('rows', heights(a[1], a[2]))
    else: sys.exit(__doc__)


if __name__ == '__main__':
    main()
