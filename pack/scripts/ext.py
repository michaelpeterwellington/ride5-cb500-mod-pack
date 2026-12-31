# ext.py REGEX OUTDIR [MAX]: extract matching files (read-only on the game)
import sys,re,os,struct,zlib
from pak import R,index
def entry(enc,o):
    b,=struct.unpack_from('<I',enc,o); o+=4
    bs=(b&0x3f)<<11
    if (b&0x3f)==0x3f: bs,=struct.unpack_from('<I',enc,o); o+=4
    def rd(bit):
        nonlocal o
        f='<I' if b>>bit&1 else '<Q'; v,=struct.unpack_from(f,enc,o); o+=struct.calcsize(f); return v
    off=rd(31); us=rd(30); cm=(b>>23)&0x3f; sz=rd(29) if cm else us
    ec=(b>>22)&1; n=(b>>6)&0xffff; blk=[]
    hdr=8+8+8+4+20+1+4+((4+16*n) if cm else 0)
    if n==1 and not ec: blk=[(off+hdr,sz)]
    elif n:
        p=off+hdr
        for _ in range(n): s,=struct.unpack_from('<I',enc,o); o+=4; blk.append((p,s)); p+=(s+15&~15) if ec else s
    return off,us,sz,cm,ec,blk,hdr
def read(f,enc,e):
    off,us,sz,cm,ec,blk,hdr=entry(enc,e)
    if ec: raise ValueError('encrypted')
    if not cm: f.seek(off+hdr); return f.read(us)
    r=b''
    for p,s in blk: f.seek(p); r+=zlib.decompress(f.read(s))
    assert len(r)==us; return r
if __name__=='__main__':
    rx=re.compile(sys.argv[1],re.I); mx=int(sys.argv[3]) if len(sys.argv)>3 else 200; want={}
    for l in open('index.tsv'):
        p,q=l.rstrip('\n').split('\t')
        if rx.search(q): want.setdefault(p,[]).append(q)
    n=0
    for p in want:
        m,x,enc=index(R+p); m=m.replace('../../../',''); f=open(R+p,'rb')
        inv={(m+k).replace('//','/'):v for k,v in x.items()}
        for q in want[p]:
            if n>=mx: break
            try: d=read(f,enc,inv[q])
            except Exception as ex: print(q,'ERR',ex); continue
            o=os.path.join(sys.argv[2],q); os.makedirs(os.path.dirname(o),exist_ok=True); open(o,'wb').write(d); n+=1
    print('extracted',n)
