#!/usr/bin/env python3
"""Private diagnostic injection, never a substitute for cold-boot testing."""
import argparse,gzip,json,struct
from pathlib import Path
from inject_prologue_probe import field_offsets
from read_beetle_state import sections

def inject(src,build,out):
    if 'private' not in out.resolve().parts:raise ValueError('private output required')
    raw=src.read_bytes()
    if src.suffix=='.gz':raw=gzip.decompress(raw)
    sections(raw);b=bytearray(raw);fields=field_offsets(b);off,n=fields['MAIN','WorkRAMH'];assert n==0x100000
    spec=json.loads((build/'build.json').read_text());payload=(build/'ip-adapter.bin').read_bytes()
    def write(a,data):
        assert 0x06000000<=a and a+len(data)<=0x06100000
        for i,v in enumerate(data):b[off+((a-0x06000000+i)^1)]=v
    write(0x06003400,payload)
    if spec['title']=='ff':
        edits=[(0x60bbb6c,0x60692a8),(0x60bbb70,spec['entry']),(0x60b8c68,0x6003480),
               (0x60b8e5c,0x6003564),(0x60b8c8c,0x60035e0),(0x60bbcb4,0x6003400)]
    else:
        edits=[(0x60b5350,0x6062ec0),(0x60b5354,spec['entry']),(0x60b2788,0x6003480),
               (0x60b28ec,0x6003564),(0x60b27ac,0x60035e0),(0x60b5490,0x6003400)]
    for a,v in edits:write(a,struct.pack('>I',v))
    for cpu in ['SH2-M','SH2-S']:
        x,n=fields[cpu,'Cache->Tag'];b[x:x+n]=b'\xff'*n
    out.write_bytes(b)

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['state','build','out']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();inject(a.state,a.build,a.out)
