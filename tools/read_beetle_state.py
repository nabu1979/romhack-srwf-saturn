#!/usr/bin/env python3
"""Read named Mednafen state fields; extracted bytes stay in a private path."""
import argparse
import hashlib
import json
import struct
from pathlib import Path


def sections(blob):
    if blob[:8] != b'MDFNSVST':
        raise ValueError('not a Mednafen state')
    end = struct.unpack_from('<I', blob, 20)[0] & 0x7fffffff
    if not 32 <= end <= len(blob):
        raise ValueError('invalid state length')
    p = 32
    result = {}
    while p < end:
        if p + 36 > end:
            raise ValueError('truncated section')
        name = blob[p:p+32].split(b'\0')[0].decode('ascii')
        size = struct.unpack_from('<I', blob, p+32)[0]
        p += 36
        stop = p + size
        if stop > end or name in result:
            raise ValueError('invalid section')
        fields = {}
        while p < stop:
            n = blob[p]; p += 1
            if p+n+4 > stop:
                raise ValueError('truncated field')
            key = blob[p:p+n].decode('ascii'); p += n
            count = struct.unpack_from('<I', blob, p)[0]; p += 4
            if p+count > stop or key in fields:
                raise ValueError('invalid field')
            fields[key] = blob[p:p+count]; p += count
        result[name] = fields
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('state', type=Path)
    a = p.parse_args()
    blob = a.state.read_bytes()
    obj = sections(blob)
    print(json.dumps({'state_sha256': hashlib.sha256(blob).hexdigest(),
        'sections': {s: {k: len(v) for k,v in fields.items()} for s,fields in obj.items()},
        'pc': {s: hex(int.from_bytes(obj[s]['PC'], 'little')) for s in ['SH2-M','SH2-S']}}, indent=2))


if __name__ == '__main__':
    main()
