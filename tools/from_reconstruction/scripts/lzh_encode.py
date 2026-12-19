#!/usr/bin/env python3
"""Encoder for Darkstar LZH streams (LZHWStream), the counterpart of lzh_decode.py: classic LZHUF (4 KB window, lookahead 60,
threshold 2, adaptive Huffman over 314 symbols, window pre-filled with spaces, binary-tree match search, fixed prefix code for the
upper 6 position bits, bits written MSB-first, the last bits padded with zeros and one zero byte after them; no length header). Written for request S-004
(the scripting project builds .veh/.fvh files to spawn by script), 2026-11-21.

usage (library):  from lzh_encode import lzh_encode; payload = lzh_encode(plain_bytes[, log=list][, fill=byte])
  log: every symbol written is appended (length, position); fill: the byte assumed in the text buffer past the end of the data
  (2026-12-15). The game's LZHWStream (Tribes lzhwstrm.cpp, in the relink as recon/core/code/lzhwstrm.cpp) allocates that buffer
  with new and fills only the first N-F bytes with spaces, so the bytes the match search sees past the end are stale heap: 0 gives
  every held vehicle file and 2,460 of 2,462 distinct mission vehicle streams; two community missions need a non-zero byte (any).
usage (cli):      python3 -I lzh_encode.py <in> <out>
GATE (2026-11-21): scored against the shipped and community vehicle files (see build_vehicle_config.py's docstring for the figures):
re-encoding the decoded record (cut at its real end, the Herc/Tank `01` byte) reproduces the compressed payload byte for byte
in 117 of 117 distinct .veh/.fvh files (data/archive, data/extract, data/inbox_extract; 217 files with duplicates)."""
import sys

N, F, THRESHOLD = 4096, 60, 2
NIL = N
N_CHAR = 256 - THRESHOLD + F
T = N_CHAR * 2 - 1
R = T - 1
MAX_FREQ = 0x8000

# position upper-6-bit prefix code, the same groups as lzh_decode.py: code value = first 8-bit pattern of the group
P_LEN, P_CODE = [0] * 64, [0] * 64
_u = 0; _byte = 0
for _length, _count in ((3, 1), (4, 3), (5, 8), (6, 12), (7, 24), (8, 16)):
    for _ in range(_count):
        P_LEN[_u] = _length; P_CODE[_u] = _byte; _byte += 1 << (8 - _length); _u += 1
assert _byte == 256 and _u == 64


class _BitOut:
    def __init__(self):
        self.out = bytearray(); self.buf = 0; self.n = 0
    def put(self, nbits, code16):
        """the top NBITS bits of the 16-bit value CODE16"""
        for k in range(nbits):
            self.buf = (self.buf << 1) | ((code16 >> (15 - k)) & 1); self.n += 1
            if self.n == 8: self.out.append(self.buf); self.buf = 0; self.n = 0
    def flush(self):
        # Darkstar's LZHWStream ends with the pending bits padded with zeros and then ONE MORE zero byte, always (all 117 distinct
        # vehicle files on 2026-11-21). A decoder that runs to the end of the input may turn that padding into one extra symbol
        # (0x74 in 100 of the 117 records); the game's reader stops at the record's end and never sees it.
        if self.n: self.out.append((self.buf << (8 - self.n)) & 0xff)
        self.out.append(0); self.buf = 0; self.n = 0
        return bytes(self.out)


def lzh_encode(data, log=None, fill=0):
    """log: an optional list; every symbol written is appended as (length, position) (length 1, position None for a literal)"""
    # ---- adaptive Huffman tree (identical to the decoder's)
    freq = [0] * (T + 1); prnt = [0] * (T + N_CHAR); son = [0] * T
    for i in range(N_CHAR):
        freq[i] = 1; son[i] = i + T; prnt[i + T] = i
    i, j = 0, N_CHAR
    while j <= R:
        freq[j] = freq[i] + freq[i + 1]; son[j] = i; prnt[i] = prnt[i + 1] = j
        i += 2; j += 1
    freq[T] = 0xFFFF; prnt[R] = 0

    def reconst():
        j = 0
        for i in range(T):
            if son[i] >= T:
                freq[j] = (freq[i] + 1) // 2; son[j] = son[i]; j += 1
        i, j = 0, N_CHAR
        while j < T:
            k = i + 1; f = freq[j] = freq[i] + freq[k]
            k = j - 1
            while f < freq[k]: k -= 1
            k += 1
            freq[k + 1:j + 1] = freq[k:j]; freq[k] = f
            son[k + 1:j + 1] = son[k:j]; son[k] = i
            i += 2; j += 1
        for i in range(T):
            k = son[i]
            prnt[k] = i
            if k < T: prnt[k + 1] = i

    def update(c):
        if freq[R] == MAX_FREQ: reconst()
        c = prnt[c + T]
        while True:
            freq[c] += 1; k = freq[c]
            l = c + 1
            if k > freq[l]:
                while k > freq[l + 1]: l += 1
                freq[c] = freq[l]; freq[l] = k
                i = son[c]; prnt[i] = l
                if i < T: prnt[i + 1] = l
                j = son[l]; son[l] = i
                prnt[j] = c
                if j < T: prnt[j + 1] = c
                son[c] = j
                c = l
            c = prnt[c]
            if c == 0: break

    bits = _BitOut()

    def encode_char(c):
        code = 0; ln = 0; k = prnt[c + T]
        while True:
            code >>= 1
            if k & 1: code += 0x8000
            ln += 1
            k = prnt[k]
            if k == R: break
        # more than 16 bits cannot happen with MAX_FREQ 0x8000 and 314 symbols in practice; guard anyway
        assert ln <= 16, 'Huffman code longer than 16 bits'
        bits.put(ln, code)
        update(c)

    def encode_position(c):
        i = c >> 6
        bits.put(P_LEN[i], P_CODE[i] << 8)
        bits.put(6, (c & 0x3f) << 10)

    # ---- binary-tree dictionary (Okumura's InsertNode/DeleteNode)
    text = bytearray([fill]) * (N + F - 1)
    lson = [NIL] * (N + 1); rson = [NIL] * (N + 257); dad = [NIL] * (N + 1)
    m = {'len': 0, 'pos': 0}

    def insert_node(r):
        cmp = 1; key = r; p = N + 1 + text[key]
        rson[r] = lson[r] = NIL; m['len'] = 0
        while True:
            if cmp >= 0:
                if rson[p] != NIL: p = rson[p]
                else: rson[p] = r; dad[r] = p; return
            else:
                if lson[p] != NIL: p = lson[p]
                else: lson[p] = r; dad[r] = p; return
            i = 1
            while i < F:
                cmp = text[key + i] - text[p + i]
                if cmp != 0: break
                i += 1
            if i > THRESHOLD:
                if i > m['len']:
                    m['pos'] = ((r - p) & (N - 1)) - 1
                    m['len'] = i
                    if i >= F: break
                elif i == m['len']:
                    c = ((r - p) & (N - 1)) - 1
                    if c < m['pos']: m['pos'] = c
        dad[r] = dad[p]; lson[r] = lson[p]; rson[r] = rson[p]
        dad[lson[p]] = r; dad[rson[p]] = r
        if rson[dad[p]] == p: rson[dad[p]] = r
        else: lson[dad[p]] = r
        dad[p] = NIL

    def delete_node(p):
        if dad[p] == NIL: return
        if rson[p] == NIL: q = lson[p]
        elif lson[p] == NIL: q = rson[p]
        else:
            q = lson[p]
            if rson[q] != NIL:
                while True:
                    q = rson[q]
                    if rson[q] == NIL: break
                rson[dad[q]] = lson[q]; dad[lson[q]] = dad[q]
                lson[q] = lson[p]; dad[lson[p]] = q
            rson[q] = rson[p]; dad[rson[p]] = q
        dad[q] = dad[p]
        if rson[dad[p]] == p: rson[dad[p]] = q
        else: lson[dad[p]] = q
        dad[p] = NIL

    src = memoryview(bytes(data)); si = 0
    s = 0; r = N - F
    for i in range(s, r): text[i] = 0x20
    ln = 0
    while ln < F and si < len(src):
        text[r + ln] = src[si]; si += 1; ln += 1
    if ln == 0: return bits.flush()
    for i in range(1, F + 1): insert_node(r - i)
    insert_node(r)
    while True:
        if m['len'] > ln: m['len'] = ln
        if m['len'] <= THRESHOLD:
            m['len'] = 1; encode_char(text[r])
            if log is not None: log.append((1, None))
        else:
            encode_char(255 - THRESHOLD + m['len']); encode_position(m['pos'])
            if log is not None: log.append((m['len'], m['pos']))
        last = m['len']; i = 0
        while i < last and si < len(src):
            c = src[si]; si += 1
            delete_node(s); text[s] = c
            if s < F - 1: text[s + N] = c
            s = (s + 1) & (N - 1); r = (r + 1) & (N - 1)
            insert_node(r); i += 1
        while i < last:
            delete_node(s); s = (s + 1) & (N - 1); r = (r + 1) & (N - 1)
            ln -= 1
            if ln: insert_node(r)
            i += 1
        if ln <= 0: break
    return bits.flush()


if __name__ == '__main__':
    open(sys.argv[2], 'wb').write(lzh_encode(open(sys.argv[1], 'rb').read()))
