#!/usr/bin/env python3
"""Build private SH-2 diagnostics; no media generation."""
import argparse,subprocess,json,hashlib
from pathlib import Path


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--bin',type=Path,required=True);p.add_argument('--out',type=Path,required=True);p.add_argument('--production',action='store_true');p.add_argument('--title',choices=['f','ff'],default='f');a=p.parse_args()
    if 'private' not in a.out.resolve().parts or a.out.exists():raise ValueError('fresh private output')
    a.out.mkdir(parents=True);root=Path(__file__).resolve().parents[1];result={}
    for name,base,entry in [('trace',0x6003500,'trace_calc'),('input',0x6003480 if a.production else 0x6003600,'enemy_input')]:
        source=root/a.title/'src'/('battle_trace.s' if name=='trace' else 'battle_input_probe.s');obj=a.out/(name+'.o');elf=a.out/(name+'.elf');binary=a.out/(name+'.bin')
        subprocess.run([str(a.bin/'sh-elf-as'),'--isa=sh2','-big','--defsym','TRACE_BASE=0x06003c00','--defsym','SKIP_STATE='+hex(0x6003700 if a.production else 0x6003e00),str(source),'-o',str(obj)],check=True)
        subprocess.run([str(a.bin/'sh-elf-ld'),'-e',entry,'-Ttext='+hex(base),str(obj),'-o',str(elf)],check=True)
        subprocess.run([str(a.bin/'sh-elf-objcopy'),'-O','binary','--only-section=.text',str(elf),str(binary)],check=True)
        nm=subprocess.check_output([str(a.bin/'sh-elf-nm'),str(elf)],text=True)
        symbols={row.split()[2]:int(row.split()[0],16) for row in nm.splitlines() if len(row.split())==3 and row.split()[1]=='T' and not row.split()[2].startswith('_')}
        code=binary.read_bytes();assert len(code)<= (0x100 if name=='trace' else 0x600)
        result[name]={'state_base':(0x6003700 if a.production else 0x6003e00) if name=='input' else 0x6003c00,'base':base,'symbols':symbols,'bytes':len(code),'sha256':hashlib.sha256(code).hexdigest(),'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest()}
    (a.out/'build.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))

if __name__=='__main__':main()
