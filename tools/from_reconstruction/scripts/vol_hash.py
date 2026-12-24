#!/usr/bin/env python3
"""Index every Darkstar volume (PVOL / ' VOL') under a folder, with sha256 per member and per volume; read-only.

usage: python3 -I vol_hash.py <root> <out.tsv>
Columns (the archive's vol_members.tsv form, A-009 2026-11-23):
  vol_path vol_bytes member size compression status sha256 vol_sha256
vol_path is relative to <root>. sha256 is of the member as extract_vol.py unpacks it (stored: the bytes after VBLK;
compression 3: lzh_decode, cut to size); other compressions get status 'skipped: compressed' and no sha256.
The layout is the one in extract_vol.py (last 'vols' and 'voli' tables). Nothing is written but <out.tsv>.
Gate (2026-11-23): the Nightfall v1.1 folder gives the same 10,527 rows (vol_path, member, size, compression, status) as
tables/nightfall_v1.1_vol_members.tsv made earlier with extract_vol.py, and member hashes equal sha256 of extract_vol.py output
for a sample volume (see PROGRESS_LOG, A-009).
"""
import sys, os, struct, hashlib, csv
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def members_raw(d):
    """(name, size, compression, status, data or None) per member; also used by ted_tool.py"""
    s = d.rfind(b'vols'); i = d.rfind(b'voli')
    names = d[s + 8:s + 8 + struct.unpack_from('<I', d, s + 4)[0]]
    n = struct.unpack_from('<I', d, i + 4)[0] // 17
    for k in range(n):
        _, no, off, size, comp = struct.unpack_from('<IIIIB', d, i + 8 + 17 * k)
        name = names[no:names.index(b'\0', no)].decode('latin-1')
        if d[off:off + 4] != b'VBLK':
            yield name, size, comp, 'bad VBLK', None; continue
        if comp == 3:
            from lzh_decode import lzh_decode
            blen = struct.unpack_from('<I', d, off + 4)[0] & 0xFFFFFF
            data = lzh_decode(d[off + 8:off + 8 + blen])[:size]
        elif comp != 0:
            yield name, size, comp, 'skipped: compressed', None; continue
        else:
            data = d[off + 8:off + 8 + size]
        yield name, size, comp, 'ok', data


def members(d):
    for name, size, comp, status, data in members_raw(d):
        yield name, size, comp, status, '' if data is None else hashlib.sha256(data).hexdigest()


def main():
    root, out = sys.argv[1], sys.argv[2]
    rows = []
    for dp, dn, fn in os.walk(root):
        dn.sort()
        for f in sorted(fn):
            p = os.path.join(dp, f)
            d = open(p, 'rb').read()
            if d[:4] not in (b'PVOL', b' VOL'):
                continue
            vs = hashlib.sha256(d).hexdigest()
            rel = os.path.relpath(p, root)
            for name, size, comp, st, h in members(d):
                rows.append((rel, len(d), name, size, comp, st, h, vs))
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh, delimiter='\t', lineterminator='\n')
        w.writerow(['vol_path', 'vol_bytes', 'member', 'size', 'compression', 'status', 'sha256', 'vol_sha256'])
        w.writerows(rows)
    print('volumes', len({r[0] for r in rows}), 'members', len(rows), 'ok', sum(r[5] == 'ok' for r in rows))


if __name__ == '__main__':
    main()
