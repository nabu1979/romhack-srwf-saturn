#!/usr/bin/env python3
"""Compare private post-battle states without publishing original RAM tables."""
import argparse,gzip,hashlib,json
from pathlib import Path
from read_beetle_state import sections

class State:
    def __init__(self,path):
        data=path.read_bytes()
        if path.suffix=='.gz':data=gzip.decompress(data)
        self.sha=hashlib.sha256(data).hexdigest();self.ram={}
        parsed=sections(data)
        for name,base in [('WorkRAMH',0x06000000),('WorkRAML',0x00200000)]:
            x=parsed['MAIN'][name];b=bytearray(x);b[::2],b[1::2]=x[1::2],x[::2];self.ram[base]=b
    def read(self,address,size):
        address &= 0x1fffffff
        for base,ram in self.ram.items():
            if base<=address and address+size<=base+len(ram):return bytes(ram[address-base:address-base+size])
        raise ValueError('address outside work RAM')
    def u32(self,address):return int.from_bytes(self.read(address,4),'big')

def compare(title,result,control):
    a,b=State(result),State(control);ap,up=(0x060b207c,0x060b2088) if title=='f' else (0x060b855c,0x060b8568)
    if a.u32(ap)!=b.u32(ap) or a.u32(up)!=b.u32(up):raise ValueError('table bases differ')
    report={'title':title,'result_state_sha256':a.sha,'control_state_sha256':b.sha,'tables':{}}
    for name,base,n in [('units',a.u32(up),3840),('actors',a.u32(ap),1184),('pilots',0x202014a0,1536),('resources',0x20200000,1440)]:
        x,y=a.read(base,n),b.read(base,n);offsets=[i for i in range(n) if x[i]!=y[i]]
        report['tables'][name]={'equal':x==y,'result_sha256':hashlib.sha256(x).hexdigest(),
            'control_sha256':hashlib.sha256(y).hexdigest(),'different_offsets':offsets,
            'cursor_blink_only':bool(offsets) and name=='actors' and all(i%16==3 and x[i]^y[i]==0x40 for i in offsets)}
    report['combat_tables_equal']=all(report['tables'][k]['equal'] for k in ['units','pilots','resources'])
    report['capacity_faults']=a.u32(0x06003f10)
    report['display_finished']=a.u32(0x06003f04)==0 and a.u32(0x06003f08)==0
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--title',choices=['f','ff'],required=True)
    for n in ['result','control']:p.add_argument('--'+n,type=Path,required=True)
    p.add_argument('--out',type=Path);a=p.parse_args();r=compare(a.title,a.result,a.control)
    text=json.dumps(r,indent=2)+'\n'
    if a.out:a.out.write_text(text)
    else:print(text)
    if not r['combat_tables_equal'] or r['capacity_faults'] or not r['display_finished']:raise SystemExit(1)
