# pak.py: read-only UE4 v11 pak index reader. Writes index.tsv: pak, path
import struct,glob,os,sys
R=os.environ.get('RIDE5_PAKS','')
def s(b,o):
    n,=struct.unpack_from('<i',b,o); o+=4
    if n>=0: return b[o:o+n-1].decode('latin1') if n else '',o+n
    return b[o:o-2*n-2].decode('utf-16le'),o-2*n
def index(p):
    f=open(p,'rb'); f.seek(0,2); n=f.tell(); f.seek(n-300); t=f.read(); i=t.rfind(struct.pack('<I',0x5A6F12E1))
    v,off,size=struct.unpack_from('<IQQ',t,i+4); f.seek(off); b=f.read(size)
    mount,o=s(b,0); cnt,seed=struct.unpack_from('<IQ',b,o); o+=12
    h,=struct.unpack_from('<I',b,o); o+=4
    if h: o+=36
    h,=struct.unpack_from('<I',b,o); o+=4
    if not h: return mount,{},b''
    fo,fs=struct.unpack_from('<QQ',b,o); o+=36
    es,=struct.unpack_from('<I',b,o); o+=4; enc=b[o:o+es]
    f.seek(fo); d=f.read(fs); o=0; nd,=struct.unpack_from('<I',d,o); o+=4; out={}
    for _ in range(nd):
        dn,o=s(d,o); nf,=struct.unpack_from('<I',d,o); o+=4
        for _ in range(nf):
            fn,o=s(d,o); e,=struct.unpack_from('<i',d,o); o+=4; out[dn+fn]=e
    return mount,out,enc
if __name__=='__main__':
    w=open('index.tsv','w'); tot=0
    for p in sorted(glob.glob(R+'*.pak')):
        try: m,x,e=index(p)
        except Exception as ex: print(os.path.basename(p),'ERR',ex); continue
        tot+=len(x)
        for k in x: w.write(os.path.basename(p)+'\t'+(m+k).replace('../../../','').replace('//','/')+'\n')
    print('files',tot)
