#!/usr/bin/env python3
"""Decoder for Darkstar LZH streams (LZHRStream), written from the algorithm description.

Parameters match the Tribes headers (analysis only): window N=4096, lookahead F=60,
threshold 2, adaptive Huffman over N_CHAR = 256-2+60 symbols, window pre-filled with
spaces, write position starting at N-F, bits read MSB-first. The upper 6 bits of a match
position use a fixed prefix code (lengths 3..8, assigned canonically); the low 6 bits
are raw. There is no length header: decoding stops when input runs out, so the tail of
the output may be padding the writer flushed.

usage (library):  from lzh_decode import lzh_decode; data = lzh_decode(payload_bytes)
usage (cli):      python3 -I lzh_decode.py <in> <out> [skip_bytes]
"""
import sys

N, F, THRESHOLD = 4096, 60, 2
N_CHAR = 256 - THRESHOLD + F
T = N_CHAR * 2 - 1
R = T - 1
MAX_FREQ = 0x8000

# position upper-6-bit prefix code: (length, count) groups, codes assigned in order
_D_CODE, _D_LEN = [0] * 256, [0] * 256
_u = 0; _byte = 0
for _length, _count in ((3, 1), (4, 3), (5, 8), (6, 12), (7, 24), (8, 16)):
    for _ in range(_count):
        for _k in range(1 << (8 - _length)):
            _D_CODE[_byte] = _u; _D_LEN[_byte] = _length; _byte += 1
        _u += 1
assert _byte == 256 and _u == 64


class _Bits:
    def __init__(self, data):
        self.d, self.i, self.buf, self.n = data, 0, 0, 0
    def bit(self):
        if self.n == 0:
            if self.i >= len(self.d): raise EOFError
            self.buf = self.d[self.i]; self.i += 1; self.n = 8
        self.n -= 1
        return (self.buf >> self.n) & 1
    def byte(self):
        v = 0
        for _ in range(8): v = (v << 1) | self.bit()
        return v


def lzh_decode(data, max_out=1 << 24, stats=None):
    """stats: an optional dict; 'bits' is set to the number of input bits consumed; when it holds the key 'tokens' (a list), every
    decoded symbol is appended as (output offset, length, position): length 1 and position None for a literal, the match length and
    its window distance-1 for a match (what lzh_encode's encoder chose; used to find where another encoder chose differently)"""
    toks = stats.get('tokens') if stats is not None else None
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

    bits = _Bits(data)
    text = bytearray(b' ' * (N - F)) + bytearray(N + F - (N - F))
    r = N - F; out = bytearray()
    try:
        while len(out) < max_out:
            c = son[R]
            while c < T: c = son[c + bits.bit()]
            c -= T
            update(c)
            if c < 256:
                if toks is not None: toks.append((len(out), 1, None))
                out.append(c); text[r] = c; r = (r + 1) & (N - 1)
            else:
                b = bits.byte(); hi = _D_CODE[b]; ln = _D_LEN[b] - 2
                for _ in range(ln): b = (b << 1) | bits.bit()
                pos = (hi << 6) | (b & 0x3f)
                start = (r - pos - 1) & (N - 1)
                if toks is not None: toks.append((len(out), c - 255 + THRESHOLD, pos))
                for k in range(c - 255 + THRESHOLD):
                    ch = text[(start + k) & (N - 1)]
                    out.append(ch); text[r] = ch; r = (r + 1) & (N - 1)
    except EOFError:
        pass
    if stats is not None: stats['bits'] = bits.i * 8 - bits.n
    return bytes(out)


if __name__ == '__main__':
    src = open(sys.argv[1], 'rb').read()[int(sys.argv[3]) if len(sys.argv) > 3 else 0:]
    open(sys.argv[2], 'wb').write(lzh_decode(src))
