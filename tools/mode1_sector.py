# SPDX-License-Identifier: MIT
"""CD-ROM sector equations adapted from romhack-srwf-rebuild/tools/xa_sector.py.
No title geometry or original game content is included.
"""
import struct
RAW,DATA=2352,2048
SYNC=b"\0"+b"\xff"*10+b"\0"
FIELDS={"edc":(2072,2076),"ecc_p":(2076,2248),"ecc_q":(2248,2352)}
def need(v,m):
 if not v:raise ValueError(m)
def gf_mul(a, b):
    out = 0
    while b:
        if b & 1:
            out ^= a
        a <<= 1
        if a & 256:
            a ^= 0x11d
        b >>= 1
    return out


TIMES2 = tuple(gf_mul(x, 2) for x in range(256))
INV3 = next(x for x in range(256) if gf_mul(3, x) == 1)
DIV3 = tuple(gf_mul(x, INV3) for x in range(256))


def crc_table():
    result = []
    for value in range(256):
        for _ in range(8):
            value = (value >> 1) ^ (0xd8018001 if value & 1 else 0)
        result.append(value)
    return tuple(result)


CRC = crc_table()


def edc(data):
    value = 0
    for b in data:
        value = (value >> 8) ^ CRC[(value ^ b) & 255]
    return struct.pack('<I', value)


def rs_pair(values):
    """Solve the two Annex A parity-check equations, using Horner evaluation."""
    total = weighted = 0
    for value in values:
        total ^= value
        weighted = TIMES2[weighted] ^ value
    # Appending p,q must yield sum=0 and evaluation at alpha=2 equal to 0.
    p = DIV3[TIMES2[TIMES2[weighted]] ^ total]
    return p, p ^ total


def parity(data, columns, count, start_step, stride):
    need(len(data) == columns * count, 'invalid ECC source span')
    out = bytearray(columns * 2)
    for col in range(columns):
        start = (col // 2) * start_step + col % 2
        seq = (data[(start + i * stride) % len(data)] for i in range(count))
        out[col], out[col + columns] = rs_pair(seq)
    return bytes(out)


def regenerated(sector):
    """CD-ROM Mode 1 sector, including address/mode in ECC."""
    need(len(sector) == RAW and sector[15] == 1, 'not a Mode 1 sector')
    s = bytearray(sector)
    s[2064:2068] = edc(s[:2064])
    s[2068:2076] = bytes(8)
    s[2076:2248] = parity(s[12:2076], 86, 24, 2, 86)
    s[2248:2352] = parity(s[12:2248], 52, 43, 86, 88)
    return bytes(s)
