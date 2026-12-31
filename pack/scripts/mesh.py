# mesh.py: decode a cooked UE4.27 skeletal mesh; keeps every offset so data can be patched in place
import struct,numpy as np
from ue import names,refskel
class R:
    def __init__(s,d,o): s.d=d; s.o=o
    def u(s,f):
        v=struct.unpack_from('<'+f,s.d,s.o); s.o+=struct.calcsize('<'+f); return v[0] if len(v)==1 else v
    def arr(s,sz): n=s.u('I'); o=s.o; s.o+=n*sz; return n,o
    def bulk(s): sz,n=s.u('II'); o=s.o; s.o+=n*sz; return sz,n,o
def load(p,maxlod=1,verbose=True):
    nm=names(p+'.uasset'); d=open(p+'.uexp','rb').read(); sk=refskel(p+'.uexp',nm)
    for o in range(60000):
        if struct.unpack_from('<i',d,o)[0]==len(sk) and all(struct.unpack_from('<iii',d,o+4+12*i)[2]==sk[i][1] for i in range(len(sk))): break
    r=R(d,o+4+12*len(sk)+4+40*len(sk)); r.arr(12); assert r.u('I')==1; nl=r.u('I'); L=[]
    for l in range(min(nl,maxlod)):
        r.u('BB'); out=r.u('I'); inl=r.u('I'); r.arr(2); S=[]; ns=r.u('I'); assert ns<40,ns
        for _ in range(ns):
            st=r.u('BB'); s={'off':r.o}; s['mat']=r.u('H'); s['base'],s['tris']=r.u('II'); r.u('I'); r.u('B'); r.u('I'); s['bv']=r.u('I'); r.arr(64)
            n,o=r.arr(2); s['bones']=list(struct.unpack_from(f'<{n}H',d,o)); s['nv'],s['inf']=r.u('ii'); r.u('h'); r.o+=20
            if not st[1]&1: r.arr(4); r.arr(8)
            s['dis']=r.u('I'); S.append(s)
        r.arr(2); r.u('I'); D={'sections':S,'lod':l,'inl':inl}
        if verbose:
            print('LOD',l,'inlined',inl,'at',r.o)
            for s in S: print('   ',s)
        if not inl: L.append(D); break
        r.u('BB'); isz=r.u('B'); a=r.bulk(); D['idx']=(isz,a[1],a[2])
        stride,nv=r.u('II'); a=r.bulk(); D['pos']=(nv,a[2]); assert a[0]==12 and a[1]==nv,(a,nv)
        r.u('BB'); nt,n2,full,hi=r.u('4I'); t=r.bulk(); u=r.bulk(); D['tan']=t; D['uv']=(nt,full,u); 
        r.u('BB'); D['skin_hdr']=struct.unpack_from('<8I',d,r.o); D['skin_at']=r.o
        if verbose: print('   verts',nv,'indices',D['idx'],'uvsets',nt,'fulluv',full,'tan',t,'uv',u,'skin',D['skin_hdr'])
        L.append(D)
    return nm,sk,d,nl,L
if __name__=='__main__':
    import sys
    load('bike/ride5/Content/assets/graphics/vehicles/bikes/'+sys.argv[1])
