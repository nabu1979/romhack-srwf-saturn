#!/usr/bin/env python3
"""Summarize private Beetle state combat counters and raw result/resource tables."""
import argparse, gzip, hashlib, json, struct
from pathlib import Path
from read_beetle_state import sections


def inspect(path, trace_base=0x06003700):
    raw=path.read_bytes()
    if path.suffix=='.gz':raw=gzip.decompress(raw)
    s=sections(raw);ram={}
    for name in ['WorkRAMH','WorkRAML']:
        x=s['MAIN'][name];b=bytearray(x);b[::2],b[1::2]=x[1::2],x[::2];ram[name]=b
    def read(addr,n):
        addr &= 0x1fffffff
        if 0x06000000<=addr<0x06100000:base,name=0x06000000,'WorkRAMH'
        elif 0x00200000<=addr<0x00300000:base,name=0x00200000,'WorkRAML'
        else:raise ValueError(hex(addr))
        if addr-base+n>len(ram[name]):raise ValueError('read crosses RAM')
        return bytes(ram[name][addr-base:addr-base+n])
    def u32(a):return struct.unpack('>I',read(a,4))[0]
    actor_base=u32(0x060b207c);unit_base=u32(0x060b2088)
    actors=[]
    for i in range(74):
        row=read(actor_base+16*i,16)
        if row[0]==255:continue
        unit=read(unit_base+row[2]*30,30)
        actors.append({'actor':i,'position':list(row[:2]),'unit_id':row[2],
                       'hp':int.from_bytes(unit[22:24],'big'),'en':int.from_bytes(unit[24:26],'big'),
                       'actor_raw':row.hex(),'unit_raw':unit.hex()})
    depth=read(0x060c0944,1)[0]
    return {'state_sha256':hashlib.sha256(raw).hexdigest(),'vm_pc':hex(u32(0x060c0900)),
            'depth':depth,'return_stack':[hex(u32(0x060c0904+i*4)) for i in range(min(depth,16))],
            'calculation_count':u32(trace_base),'commit_count':u32(trace_base+4),
            'result_after_calc':read(trace_base+0x40,160).hex(),
            'result_before_commit':read(trace_base+0xe0,160).hex(),'actors':actors,
            'unit_table_sha256':hashlib.sha256(read(unit_base,30*128)).hexdigest(),
            'actor_table_sha256':hashlib.sha256(read(actor_base,16*74)).hexdigest()}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('state',type=Path);p.add_argument('--out',type=Path);p.add_argument('--trace-base',type=lambda s:int(s,0),default=0x06003700)
    a=p.parse_args();r=inspect(a.state,a.trace_base);text=json.dumps(r,indent=2)+'\n'
    if a.out:a.out.write_text(text)
    else:print(text)
