#!/usr/bin/env python3
"""Checked F/Final result-display media patch, using original private raw media."""
import argparse,hashlib,json,struct
from pathlib import Path
from mode1_sector import regenerated
SPECS={
 'f':{'sha':'c198a93007d46161abe769b6f579f01cae89e23737c0a2ff38ec314d43b3adf8',
      'hooks':[(0x60b5490,0x6073c14,0x6003400),(0x60b27ac,0x601b514,0x60035e0),
               (0x60b2788,0x601abe0,0x6003480),(0x60b28ec,0x601faa8,0x6003564)],
      'commit':(0x60b5354,0x6064220)},
 'ff':{'sha':'ff7192abc112d5c969a0e236f5061fc6853234eedc350525c46c0548c57dfbdb',
       'hooks':[(0x60bbcb4,0x607a79c,0x6003400),(0x60b8c8c,0x601ba48,0x60035e0),
                (0x60b8c68,0x601b114,0x6003480),(0x60b8e5c,0x602118c,0x6003564)],
       'commit':(0x60bbb70,0x606a66c)}}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def build(raw,adapter,out,in_place=False):
 if 'private' not in out.resolve().parts:raise ValueError('private output required')
 if in_place and raw.resolve()!=out.resolve():raise ValueError('in-place requires identical path')
 if not in_place and out.exists():raise ValueError('output exists')
 info=json.loads((adapter/'build.json').read_text());spec=SPECS[info['title']]
 payload=(adapter/'ip-adapter.bin').read_bytes()
 if len(payload)!=0xc00 or sha(raw)!=spec['sha'] or hashlib.sha256(payload).hexdigest()!=info['payload_sha256']:
  raise ValueError('unsupported source or build')
 edits=[(0xe0,struct.pack('>I',0x1800),struct.pack('>I',0x2000)),(0x1400,bytes(len(payload)),payload)]
 hooks=spec['hooks']+[(*spec['commit'],info['entry'])]
 for addr,old,new in hooks:
  edits.append((24*2048+addr-0x6004000,struct.pack('>I',old),struct.pack('>I',new)))
 changed={}
 with raw.open('rb') as f:
  for offset,before,after in edits:
   assert len(before)==len(after)
   pos=0
   while pos<len(before):
    lba,inner=divmod(offset+pos,2048);n=min(2048-inner,len(before)-pos)
    f.seek(lba*2352);s=f.read(2352)
    if regenerated(s)!=s or s[16+inner:16+inner+n]!=before[pos:pos+n]:
     raise ValueError(f'preimage/EDC mismatch at LBA {lba}, offset {inner}')
    b=bytearray(changed.get(lba,s));b[16+inner:16+inner+n]=after[pos:pos+n]
    changed[lba]=regenerated(b);pos+=n
 # All original-byte and ECC checks precede output mutation.
 if in_place:
  with out.open('r+b') as f:
   for lba,s in changed.items():f.seek(lba*2352);f.write(s)
 else:
  with raw.open('rb') as f,out.open('xb') as g:
   lba=0
   while block:=f.read(2352*1024):
    b=bytearray(block)
    for sector,s in changed.items():
     at=(sector-lba)*2352
     if 0<=at<len(b):b[at:at+2352]=s
    g.write(b);lba+=len(b)//2352
 report={'title':info['title'],'source_sha256':spec['sha'],'output_sha256':sha(out),
         'output_bytes':out.stat().st_size,'changed_sectors':sorted(changed),
         'payload_sha256':info['payload_sha256'],'ip_read_bytes':8192,
         'entry':info['entry'],'runtime_end':'0x06004000'}
 out.with_suffix('.build.json').write_text(json.dumps(report,indent=2)+'\n');return report
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__)
 for n in ['raw','adapter','out']:p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--in-place',action='store_true',help='only for an expendable private extraction')
 a=p.parse_args();print(json.dumps(build(a.raw,a.adapter,a.out,a.in_place),indent=2))
