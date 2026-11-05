#!/usr/bin/env python3
"""Final private X-input diagnostic; native scripts are not changed."""
import argparse,hashlib,json,struct
from pathlib import Path
from read_beetle_state import sections
from inject_prologue_probe import field_offsets

def inject(state,build,out):
    if 'private' not in out.resolve().parts or out.exists():raise ValueError('fresh private output required')
    raw=state.read_bytes();sections(raw);fields=field_offsets(raw);off,n=fields['MAIN','WorkRAMH'];assert n==0x100000
    b=bytearray(raw)
    def read(addr,n):return bytes(b[off+((addr-0x6000000+i)^1)] for i in range(n))
    def write(addr,data):
        for i,v in enumerate(data):b[off+((addr-0x6000000+i)^1)]=v
    assert read(0x6003500,0xb00)==bytes(0xb00)
    spec=json.loads((build/'build.json').read_text())
    assert spec['trace']['base']==0x6003500 and spec['trace']['state_base']==0x6003c00
    assert spec['input']['base']==0x6003600 and spec['input']['state_base']==0x6003e00
    for name in ['trace','input']:
        code=(build/(name+'.bin')).read_bytes()
        assert len(code)==spec[name]['bytes'] and hashlib.sha256(code).hexdigest()==spec[name]['sha256']
        write(spec[name]['base'],code)
    s=spec['input']['symbols'];t=spec['trace']['symbols']
    for addr,old,new in [(0x60bbb6c,0x60692a8,t['trace_calc']),(0x60bbb70,0x606a66c,t['trace_commit']),
                         (0x60b8c68,0x601b114,s['enemy_input']),(0x60b8e5c,0x602118c,s['battle_condition']),
                         (0x60b8c8c,0x6003444,s['player_input'])]:
        assert read(addr,4)==struct.pack('>I',old);write(addr,struct.pack('>I',new))
    for cpu in ['SH2-M','SH2-S']:
        o,n=fields[cpu,'Cache->Tag'];b[o:o+n]=b'\xff'*n
    out.write_bytes(b)
    return {'input_sha256':hashlib.sha256(raw).hexdigest(),'output_sha256':hashlib.sha256(b).hexdigest(),'build':spec}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for n in ['state','build','out']:p.add_argument('--'+n,type=Path,required=True)
    a=p.parse_args();print(json.dumps(inject(a.state,a.build,a.out),indent=2))
