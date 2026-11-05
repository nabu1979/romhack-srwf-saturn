#!/usr/bin/env python3
"""Final private diagnostic pair: native battle vs fixed animation bypass; not a release."""
import argparse, hashlib, json, struct
from pathlib import Path
from read_beetle_state import sections
from inject_prologue_probe import field_offsets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--state',type=Path,required=True)
    p.add_argument('--code',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if 'private' not in a.out.resolve().parts or a.out.exists():
        raise ValueError('fresh private directory required')
    raw=a.state.read_bytes();sections(raw);fields=field_offsets(raw)
    code=a.code.read_bytes()
    if not 0<len(code)<=0x200:raise ValueError('code length')
    def pos(addr):
        addr &= 0x1fffffff
        if 0x06000000<=addr<0x06100000: name,base='WorkRAMH',0x06000000
        elif 0x00200000<=addr<0x00300000:name,base='WorkRAML',0x00200000
        else:raise ValueError(hex(addr))
        off,size=fields['MAIN',name];assert size==0x100000
        return off+((addr-base)^1)
    def read(b,addr,n):return bytes(b[pos(addr+i)] for i in range(n))
    def write(b,addr,data):
        for i,v in enumerate(data):b[pos(addr+i)]=v
    assert read(raw,0x060bbb6c,8)==struct.pack('>II',0x060692a8,0x0606a66c)
    assert read(raw,0x06003500,0x380)==bytes(0x380)
    assert read(raw,0x2021e3df,4)==bytes.fromhex('f000000d')
    # 01 is a relative jump; 03 is a CALL on Saturn and must not be used here.
    assert 0x2021e3e1+13 == 0x2021e3e0+14 == 0x2021e3ee
    common=bytearray(raw);write(common,0x06003500,code)
    write(common,0x060bbb6c,struct.pack('>II',0x06003500,0x06003538))
    for cpu in ['SH2-M','SH2-S']:
        off,n=fields[cpu,'Cache->Tag'];common[off:off+n]=b'\xff'*n
    a.out.mkdir(parents=True)
    receipt={'input_sha256':hashlib.sha256(raw).hexdigest(),'code_sha256':hashlib.sha256(code).hexdigest(),'outputs':{},'limits':['Fixed bypass diagnostic, no input or damage display','Both variants receive identical tracing and cache invalidation']}
    for name in ['normal','bypass']:
        b=bytearray(common)
        if name=='bypass':write(b,0x2021e3df,bytes.fromhex('01000e00'))
        (a.out/(name+'.state')).write_bytes(b)
        receipt['outputs'][name]=hashlib.sha256(b).hexdigest()
    (a.out/'input.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
