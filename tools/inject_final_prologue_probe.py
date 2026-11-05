#!/usr/bin/env python3
"""Final diagnostic state injection only; this does not produce a bootable game patch."""
import argparse
import hashlib
import struct
from pathlib import Path
from read_beetle_state import sections


def field_offsets(b):
    p = 32
    end = struct.unpack_from('<I', b, 20)[0] & 0x7fffffff
    out = {}
    while p < end:
        name = b[p:p+32].split(b'\0')[0].decode()
        stop = p+36+struct.unpack_from('<I', b, p+32)[0]
        p += 36
        while p < stop:
            n = b[p]; p += 1
            key = b[p:p+n].decode(); p += n
            size = struct.unpack_from('<I', b, p)[0]; p += 4
            out[name, key] = (p, size); p += size
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state', type=Path, required=True)
    p.add_argument('--code', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    if 'private' not in a.out.resolve().parts:
        raise ValueError('private output required')
    raw = a.state.read_bytes()
    sections(raw)  # Validate every length before editing.
    b = bytearray(raw); fields = field_offsets(raw)
    off, size = fields['MAIN', 'WorkRAMH']
    assert size == 0x100000
    def read(addr, n):
        return bytes(b[off+((addr-0x06000000+i)^1)] for i in range(n))
    def write(addr, data):
        for i, v in enumerate(data):
            b[off+((addr-0x06000000+i)^1)] = v
    assert read(0x060bbcb4,4) == struct.pack('>I',0x0607a79c)
    assert read(0x060b8c8c,4) == struct.pack('>I',0x0601ba48)
    code = a.code.read_bytes()
    assert 0 < len(code) <= 0x400
    assert read(0x06003400,len(code)) == bytes(len(code))
    write(0x06003400,code)
    write(0x060bbcb4,struct.pack('>I',0x06003400))
    write(0x060b8c8c,struct.pack('>I',0x06003444))
    # Impossible physical tags force refetch of changed RAM tables/code.
    for cpu in ['SH2-M','SH2-S']:
        pos, length = fields[cpu,'Cache->Tag']
        b[pos:pos+length] = b'\xff'*length
    a.out.write_bytes(b)
    print('diagnostic_state_sha256',hashlib.sha256(b).hexdigest())


if __name__ == '__main__':
    main()
