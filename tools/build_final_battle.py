#!/usr/bin/env python3
"""Combine the verified prologue adapter and battle input in loaded IP padding."""
import argparse,hashlib,json,struct
from pathlib import Path
from build_final_prologue import build
CODE_SHA = '8ab33e1e0d43773c1276cd60307ef439fcea4ca3929d7d0df5bd77584abec7ad'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ['work-raw','prologue','battle','out']:p.add_argument('--'+name,type=Path,required=True)
    p.add_argument('--write-media',action='store_true');a=p.parse_args()
    if 'private' not in a.out.resolve().parts or a.out.exists():raise ValueError('fresh private directory required')
    prologue=a.prologue.read_bytes();assert hashlib.sha256(prologue).hexdigest()==CODE_SHA
    spec=json.loads((a.battle/'build.json').read_text())['input'];code=(a.battle/'input.bin').read_bytes()
    assert spec['base']==0x6003480 and spec['state_base']==0x6003700
    assert hashlib.sha256(code).hexdigest()==spec['sha256'] and len(code)<=0x280
    # All executable bytes end before mutable state; IP read length remains 0x1800.
    image=bytearray(0x400);image[:len(prologue)]=prologue;image[0x80:0x80+len(code)]=code
    assert not any(image[0x300:])
    a.out.mkdir(parents=True);payload=a.out/'ip-adapter.bin';payload.write_bytes(image)
    syms=spec['symbols'];edits=[]
    for addr,old,sym in [(0x60b8c68,0x601b114,'enemy_input'),(0x60b8e5c,0x602118c,'battle_condition')]:
        edits.append((24*2048+addr-0x6004000,struct.pack('>I',old),struct.pack('>I',syms[sym])))
    report={'scope':'Prologue and guarded battle input; no map damage display yet',
            'payload_sha256':hashlib.sha256(image).hexdigest(),'input':spec,
            'runtime_state_address':'0x06003700','runtime_end':'0x06003800','extra_ram':False,
            'media_written':a.write_media}
    if a.write_media:
        report['media'] = build(a.work_raw,payload,report['payload_sha256'],input_address=syms['player_input'],extra_edits=edits)
    (a.out/'build.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
