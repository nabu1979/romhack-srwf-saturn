#!/usr/bin/env python3
"""Private enemy-X input experiment, no animation script mutation."""
import argparse,hashlib,json,struct
from pathlib import Path
from read_beetle_state import sections
from inject_prologue_probe import field_offsets


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['state','out']:p.add_argument('--'+name,type=Path,required=True)
    for name in ['trace','input','build']:p.add_argument('--'+name,type=Path)
    p.add_argument('--replace-input01',action='store_true')
    a=p.parse_args()
    if 'private' not in a.out.resolve().parts or a.out.exists():raise ValueError('fresh private output required')
    raw=a.state.read_bytes();sections(raw);fields=field_offsets(raw);off,n=fields['MAIN','WorkRAMH'];assert n==0x100000
    b=bytearray(raw)
    def read(addr,n):return bytes(b[off+((addr-0x6000000+i)^1)] for i in range(n))
    def write(addr,data):
        for i,v in enumerate(data):b[off+((addr-0x6000000+i)^1)]=v
    if a.replace_input01:
        assert hashlib.sha256(read(0x6003600,352)).hexdigest()=='f08f1ca96357adc407311ec2afe6d661a077e29219cceeeaa4627f915898c53a'
        assert hashlib.sha256(read(0x6003500,112)).hexdigest()=='1ebf6de52078c66c21a3021114534b60e21e78bda72075b5b07296f96fe998ac'
        assert read(0x6003e00,4)==bytes(4)
        for addr,old,new in [(0x60b5350,0x6003500,0x6062ec0),(0x60b5354,0x6003538,0x6064220),(0x60b2788,0x6003600,0x601abe0),(0x60b28ec,0x60036e4,0x601faa8)]:
            assert read(addr,4)==struct.pack('>I',old);write(addr,struct.pack('>I',new))
        write(0x6003500,bytes(0xb00))
    assert read(0x6003500,0xb00)==bytes(0xb00)
    if a.build:
        spec=json.loads((a.build/'build.json').read_text());a.trace=a.build/'trace.bin';a.input=a.build/'input.bin'
        for name in ['trace','input']:
            assert hashlib.sha256((a.build/(name+'.bin')).read_bytes()).hexdigest()==spec[name]['sha256']
        symbols=spec['input']['symbols']
    else:symbols={'enemy_input':0x6003600,'battle_condition':0x60036e4}
    patches=[(0x60b5350,0x6062ec0,0x6003500),(0x60b5354,0x6064220,0x6003538),(0x60b2788,0x601abe0,symbols['enemy_input']),(0x60b28ec,0x601faa8,symbols['battle_condition'])]
    if 'player_input' in symbols:patches.append((0x60b27ac,0x6003444,symbols['player_input']))
    for addr,old,new in patches:
        assert read(addr,4)==struct.pack('>I',old);write(addr,struct.pack('>I',new))
    trace=a.trace.read_bytes();code=a.input.read_bytes();assert len(trace)<=0x100 and len(code)<=0x600
    write(0x6003500,trace);write(0x6003600,code)
    for cpu in ['SH2-M','SH2-S']:
        o,n=fields[cpu,'Cache->Tag'];b[o:o+n]=b'\xff'*n
    a.out.write_bytes(b)
    print(json.dumps({'input_sha256':hashlib.sha256(raw).hexdigest(),'trace_sha256':hashlib.sha256(trace).hexdigest(),'code_sha256':hashlib.sha256(code).hexdigest(),'output_sha256':hashlib.sha256(b).hexdigest()},indent=2))

if __name__=='__main__':main()
