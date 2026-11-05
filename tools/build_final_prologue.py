#!/usr/bin/env python3
"""Patch an expendable private Final raw extraction in place; retain original CHD."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from mode1_sector import regenerated

RAW_SHA = 'ff7192abc112d5c969a0e236f5061fc6853234eedc350525c46c0548c57dfbdb'

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()

def build(raw, code, expected_code_sha, *, input_address=0x06003444, extra_edits=()):
    if 'private' not in raw.resolve().parts:
        raise ValueError('expendable private raw extraction required')
    if sha(raw) != RAW_SHA or sha(code) != expected_code_sha:
        raise ValueError('unsupported input or adapter')
    payload = code.read_bytes()
    if len(payload) not in (124,1024):
        raise ValueError('expected prologue adapter or 1 KiB combined package')
    edits = [(0x1400, bytes(len(payload)), payload),
             (24*2048+0xbbcb4-0x4000, struct.pack('>I',0x0607a79c),struct.pack('>I',0x06003400)),
             (24*2048+0xb8c8c-0x4000, struct.pack('>I',0x0601ba48),struct.pack('>I',input_address))]
    edits.extend(extra_edits)
    changed = {}
    with raw.open('rb') as f:
        for offset, before, after in edits:
            lba, inner = divmod(offset,2048)
            f.seek(lba*2352); sector = f.read(2352)
            if regenerated(sector) != sector or sector[16+inner:16+inner+len(before)] != before:
                raise ValueError(f'preimage or EDC/ECC mismatch at sector {lba}')
            patched = bytearray(changed.get(lba,sector))
            patched[16+inner:16+inner+len(after)] = after
            changed[lba] = regenerated(patched)
    # All checks precede mutation. This path must be an expendable extraction.
    with raw.open('r+b') as f:
        for lba,sector in changed.items():
            f.seek(lba*2352); f.write(sector)
    result = dict(source_sha256=RAW_SHA, adapter_sha256=expected_code_sha,
                  output_sha256=sha(raw), output_bytes=raw.stat().st_size,
                  changed_sectors=sorted(changed), scope='Final V2.000 prologue and battle skip' if extra_edits else 'Final V2.000 prologue only')
    raw.with_suffix('.build.json').write_text(json.dumps(result,indent=2)+'\n')
    return result

if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--work-raw',required=True,type=Path,help='expendable extraction; overwritten in place')
    p.add_argument('--code',required=True,type=Path)
    p.add_argument('--code-sha256',required=True)
    a=p.parse_args();print(json.dumps(build(a.work_raw,a.code,a.code_sha256),indent=2))
