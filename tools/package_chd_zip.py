#!/usr/bin/env python3
"""Write a standard ZIP as byte-split parts, then verify CRC without a duplicate ZIP."""
import argparse,hashlib,io,json,zipfile
from pathlib import Path


class PartsWriter(io.RawIOBase):
    def __init__(self, prefix, limit):
        self.prefix=prefix;self.limit=limit;self.position=0;self.part_bytes=0
        self.current=None;self.paths=[];self.digest=hashlib.sha256()
    def writable(self):return True
    def tell(self):return self.position
    def write(self,data):
        original=len(data);view=memoryview(data)
        while view:
            if self.current is None or self.part_bytes==self.limit:
                if self.current:self.current.close()
                p=Path(str(self.prefix)+f'.{len(self.paths)+1:03}')
                self.current=p.open('xb');self.paths.append(p);self.part_bytes=0
            n=min(len(view),self.limit-self.part_bytes);piece=view[:n]
            self.current.write(piece);self.digest.update(piece);self.position+=n;self.part_bytes+=n;view=view[n:]
        return original
    def flush(self):
        if self.current and not self.current.closed:self.current.flush()
    def close(self):
        self.flush()
        if self.current:self.current.close()
        super().close()


class PartsReader(io.RawIOBase):
    def __init__(self, paths):
        self.paths=paths;self.sizes=[p.stat().st_size for p in paths];self.total=sum(self.sizes);self.position=0
    def readable(self):return True
    def seekable(self):return True
    def tell(self):return self.position
    def seek(self,offset,whence=0):
        p=offset+(self.position if whence==1 else self.total if whence==2 else 0)
        if whence not in (0,1,2) or p<0:raise ValueError('invalid seek')
        self.position=p;return p
    def read(self,n=-1):
        remaining=max(0,self.total-self.position)
        n=remaining if n is None or n<0 else min(n,remaining);out=bytearray();base=0
        for p,size in zip(self.paths,self.sizes):
            if n and base<=self.position<base+size:
                take=min(n,base+size-self.position)
                with p.open('rb') as f:f.seek(self.position-base);b=f.read(take)
                if len(b)!=take:raise OSError('short part')
                out.extend(b);self.position+=take;n-=take
            base+=size
        return bytes(out)


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--chd',type=Path,required=True);p.add_argument('--readme',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    if 'private' not in a.out.resolve().parts or a.out.exists():raise ValueError('fresh private output directory required')
    a.out.mkdir(parents=True);writer=PartsWriter(a.out/(a.chd.stem+'.zip'),90*1024*1024)
    with zipfile.ZipFile(writer,'w',compression=zipfile.ZIP_STORED,allowZip64=False) as z:
        z.write(a.chd,a.chd.name);z.write(a.readme,'README_JA.txt')
    writer.close()
    with zipfile.ZipFile(PartsReader(writer.paths)) as z:
        if z.testzip() is not None:raise ValueError('ZIP CRC failure')
        with z.open(a.chd.name) as f:
            if hashlib.file_digest(f,'sha256').hexdigest()!=sha(a.chd):raise ValueError('CHD roundtrip mismatch')
    parts=[{'name':x.name,'size':x.stat().st_size,'sha256':sha(x)} for x in writer.paths]
    report={'chd_sha256':sha(a.chd),'chd_bytes':a.chd.stat().st_size,'zip_sha256':writer.digest.hexdigest(),'zip_bytes':writer.position,'zip_crc_verified':True,'zip_chd_sha256_verified':True,'parts':parts}
    (a.out/'package.json').write_text(json.dumps(report,indent=2)+'\n')
    (a.out/'README_JA.txt').write_bytes(a.readme.read_bytes())
    (a.out/'SHA256SUMS.txt').write_text(''.join(x['sha256']+'  '+x['name']+'\n' for x in parts))
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
