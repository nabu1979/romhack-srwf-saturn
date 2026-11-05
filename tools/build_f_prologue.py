#!/usr/bin/env python3
"""Build F Rev B prologue-only candidate; original media stays private."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from mode1_sector import regenerated

RAW_SHA = 'c198a93007d46161abe769b6f579f01cae89e23737c0a2ff38ec314d43b3adf8'
CODE_SHA = 'fb15b532c6a284a28a4f39b59fcfcd916400ef0b4349672f89e42a686f8c62bc'


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def build(src, code_path, out, *, code_sha=CODE_SHA, input_address=0x06003444, extra_edits=()):
    if 'private' not in out.resolve().parts:
        raise ValueError('output must be private')
    if out.exists():
        raise ValueError('output exists')
    if sha(src) != RAW_SHA or sha(code_path) != code_sha:
        raise ValueError('unsupported input or adapter build')
    code = code_path.read_bytes()
    edits = [(0x1400, bytes(len(code)), code),
             (24*2048+0xb5490-0x4000, struct.pack('>I',0x06073c14),struct.pack('>I',0x06003400)),
             (24*2048+0xb27ac-0x4000, struct.pack('>I',0x0601b514),struct.pack('>I',input_address))]
    edits.extend(extra_edits)
    changed = {}
    with src.open('rb') as f:
        for offset, before, after in edits:
            lba, inner = divmod(offset,2048)
            f.seek(lba*2352); s = f.read(2352)
            if regenerated(s) != s:
                raise ValueError(f'original EDC/ECC mismatch at {lba}')
            if s[16+inner:16+inner+len(before)] != before:
                raise ValueError(f'preimage mismatch at {lba}')
            b = bytearray(changed.get(lba,s))
            b[16+inner:16+inner+len(after)] = after
            changed[lba] = regenerated(b)
    out.parent.mkdir(parents=True,exist_ok=True)
    h = hashlib.sha256()
    with src.open('rb') as f, out.open('xb') as g:
        lba = 0
        while block := f.read(2352*1024):
            b = bytearray(block)
            for sector, patched in changed.items():
                start = (sector-lba)*2352
                if 0 <= start < len(b): b[start:start+2352] = patched
            g.write(b); h.update(b); lba += len(b)//2352
    receipt = {'source_sha256':RAW_SHA,'adapter_sha256':code_sha,
               'output_sha256':h.hexdigest(),'output_bytes':out.stat().st_size,
               'changed_sectors':sorted(changed),'code_address':'0x06003400',
               'scope':'F Rev B prologue only' if not extra_edits else 'F Rev B prologue and battle input candidate'}
    out.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--raw',required=True,type=Path)
    p.add_argument('--code',required=True,type=Path)
    p.add_argument('--out',required=True,type=Path)
    a=p.parse_args();build(a.raw,a.code,a.out)
