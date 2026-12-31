# part.py: read any cooked static mesh of the game (every inlined level of detail, half or full UVs)
import struct,glob,os,numpy as np
from mesh import R
from tag import *
import hdr
G='trk/ride5/Content/'
def find(name):
    r=[f for f in glob.glob(G+'assets/graphics/**/'+name+'.uasset',recursive=True)]; assert r,name; return r[0]
def lods(q,i):
    b=q.x[i][1]; r=R(b,0); r.o=0; g=r.u('i'); r.o+=16 if g else 0; r.u('BB');r.u('I');r.u('i');r.u('i'); r.o+=16; r.u('i'); n=r.u('i'); O=[]
    for l in range(n):
        s=dict(strip=r.u('BB')); k=r.u('i'); s['sec']=[r.u('i4I4I') for _ in range(k)]; r.u('f'); out=r.u('I'); inl=r.u('I'); assert inl and not out,('streamed',l,out,inl)
        r.u('BB'); st,nv=r.u('II'); e,c=r.u('II'); P=np.frombuffer(b,'<f4',nv*3,r.o).reshape(-1,3); r.o+=e*c; r.u('BB'); nt,n2,full,hi=r.u('4I'); a=r.bulk(); T=np.frombuffer(b,'i1' if a[0]==8 else '<i2',nv*8,a[2]).reshape(-1,8); T=T if a[0]==8 else (T>>8).astype('i1')
        a=r.bulk(); U=np.frombuffer(b,'<f4' if full else '<f2',nv*nt*2,a[2]).reshape(nv,nt,2).astype('f4'); r.u('BB'); cs,cn=r.u('II'); C=None
        if cn: a=r.bulk(); C=np.frombuffer(b,'u1',4*nv,a[2]).reshape(-1,4)
        for j in range(5):
            w=r.u('I'); a=r.bulk(); r.u('I')
            if j==0: I=np.frombuffer(b,'<u%d'%(4 if w else 2),a[1]//(4 if w else 2),a[2]).astype(int)
        for j in range(k+1): 
            for _ in range(2): m=r.u('i'); r.o+=4*m
            r.u('f')
        s['size']=r.u('III'); s.update(P=P,T=T,U=U,C=C,I=I); O.append(s)
    return O,r.o
def load(name,lod=0):
    f=name if name.endswith('.uasset') else find(name); q=Pkg(f[:-7],'.uasset'); i=next(k for k in range(q.p.ne) if q.p.cls(k)=='StaticMesh'); O,_=lods(q,i); u=q.p.u; F=hdr.fields(u); g=lambda o:struct.unpack_from('<i',u,o)[0]; N=[x[0][:-1].decode('latin1') for x in hdr.names(u,F)[0]]
    nm=lambda a,n:N[a]+(f'_{n-1}' if n else '')
    def imp(j): a=struct.unpack_from('<7i',u,g(F['io'])+28*(-j-1)); return nm(a[2],a[3]),nm(a[5],a[6]),a[4]
    M=[]
    for t in q.x[i][0]:
        if t.name=='StaticMaterials':
            for e in t.v:
                j=struct.unpack('<i',next(x for x in e if x.name=='MaterialInterface').v)[0]; c,o,p=imp(j); uv=get(e,'UVChannelData'); D=[struct.unpack('<f',x.v)[0] for x in uv.v if x.name=='LocalUVDensities'] if uv else [100.]*4; M.append((imp(p)[1],o,c,D))
    return O,M
if __name__=='__main__':
    import sys
    for n in sys.argv[1:]:
        try:
            O,M=load(n); print(n,[m[1] for m in M]); [print('   lod',l,'v',len(o['P']),'t',[(s[0],s[2]) for s in o['sec']],'nt',o['U'].shape[1],'col',None if o['C'] is None else np.unique(o['C'],axis=0)[:4].tolist(),'size',(np.ptp(o['P'],0)/100).round(2).tolist(),'min',(o['P'].min(0)/100).round(2).tolist()) for l,o in enumerate(O)]
        except Exception as e: print(n,'ERR',repr(e)[:120])
