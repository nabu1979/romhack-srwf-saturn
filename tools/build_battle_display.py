#!/usr/bin/env python3
"""Compile authored result overlay and combine it with checked input adapters.

Output remains private. The 8 KiB IP load ends immediately before EXE0.
This builder does not itself modify game media.
"""
import argparse, hashlib, json, subprocess
from pathlib import Path


def build(toolchain, title, combined, out):
    if 'private' not in out.resolve().parts or out.exists():
        raise ValueError('fresh private output directory required')
    root=Path(__file__).resolve().parents[1]
    source=root/'common/src/battle_display.c'
    config=root/title/'src/battle_display_config.h'
    old=combined.read_bytes()
    allowed={"f":"98645d07aa285df77161b39444ceb3c7b31d8f8eb32ad8d6f2d243c884aad5b6",
             "ff":"127a67e09406d2db888be8c4c5a927e92e35175f0530fdf5b804e23a35011c59"}
    if hashlib.sha256(old).hexdigest()!=allowed[title] or len(old)!=1024 or any(old[0x300:]):
        raise ValueError('expected prior 1 KiB adapter with zero runtime state')
    out.mkdir(parents=True)
    def run(name,*args):
        return subprocess.check_output([str(toolchain/('sh-elf-'+name)),*map(str,args)],text=True)
    obj=out/'display.o';elf=out/'display.elf';binary=out/'display.bin'
    run('gcc','-m2','-mb','-Os','-ffreestanding','-fno-builtin',
        '-DDISPLAY_CONFIG="'+str(config)+'"','-c',source,'-o',obj)
    lib=run('gcc','-m2','-mb','-print-libgcc-file-name').strip()
    run('ld','-e','_display_commit','-Ttext=0x06003800','-o',elf,obj,lib)
    run('objcopy','-O','binary','--only-section=.text','--only-section=.rodata',elf,binary)
    syms={r.split()[2]:int(r.split()[0],16) for r in run('nm',elf).splitlines() if len(r.split())==3}
    code=binary.read_bytes()
    if len(code)>0x700 or syms['_end']>0x06003f00:
        raise ValueError('display code overlaps private state')
    image=bytearray(0xc00);image[:1024]=old;image[1024:1024+len(code)]=code
    assert not any(image[0xb00:])
    (out/'ip-adapter.bin').write_bytes(image)
    report={'title':title,'experimental':True,'source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),
            'config_sha256':hashlib.sha256(config.read_bytes()).hexdigest(),
            'base_adapter_sha256':hashlib.sha256(old).hexdigest(),
            'code_sha256':hashlib.sha256(code).hexdigest(),'code_bytes':len(code),
            'entry':syms['_display_commit'],'code_base':0x06003800,
            'state_base':0x06003f00,'runtime_end':0x06004000,'ip_read_bytes':8192,
            'payload_sha256':hashlib.sha256(image).hexdigest()}
    (out/'build.json').write_text(json.dumps(report,indent=2)+'\n')
    return report

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--bin',type=Path,required=True);p.add_argument('--title',choices=['f','ff'],required=True)
    p.add_argument('--combined',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();print(json.dumps(build(a.bin,a.title,a.combined,a.out),indent=2))
