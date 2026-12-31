# sm.py: walk a cooked UE4.27 static mesh and its PhysX collision; reports every offset (relative to its export)
import struct,numpy as np
from mesh import R
from tag import *
def walk(q,i,say=print):
    L,b=q.x[i]; r=R(b,0); D={}; say('tail',len(b),b[:4].hex()); r.o=0
    g=r.u('i'); 
    if g: r.o+=16
    say('strip',r.u('BB'),'cooked',r.u('I'),'body',r.u('i'),'nav',r.u('i')); r.o+=16; say('sockets',r.u('i')); n=r.u('i'); D['lods']=[]; say('lods',n)
    for l in range(n):
        s=dict(strip=r.u('BB')); k=r.u('i'); s['sec_at']=r.o; s['sec']=[]
        for _ in range(k): s['sec'].append(r.u('i4I4I')); 
        s['dev']=r.u('f'); s['out']=r.u('I'); s['inl']=r.u('I'); say('LOD',l,s)
        if not s['inl']: D['lods'].append(s); D['stop']=r.o; break
        r.u('BB'); st,nv=r.u('II'); e,c=r.u('II'); s['pos']=(nv,r.o); r.o+=e*c; r.u('BB'); nt,n2,full,hi=r.u('4I'); a=r.bulk(); s['tan']=a; a=r.bulk(); s['uv']=(nt,full,a); r.u('BB'); cs,cn=r.u('II'); s['col']=(cs,cn,r.o)
        if cn: a=r.bulk(); s['col']=(cs,cn,a)
        s['ib']=[]
        for z in range(1): w=r.u('I'); a=r.bulk(); x=r.u('I'); s['ib'].append((w,a,x))
        say({k:v for k,v in s.items() if k not in('sec','strip')},'next',b[r.o:r.o+64].hex()); D['lods'].append(s); D['stop']=r.o; break
    return D
if __name__=='__main__':
    import sys
    R0='trk/ride5/Content/assets/graphics/environments/Snetterton/'
    for f in ('Runnable/SM_SNE_Runnable','Terrain/SM_SNE_Terrain'):
        q=Pkg(R0+f,'.uasset'); print('==',f,[(q.p.cls(i),q.p.E[i]['name'],q.p.E[i]['size'],len(q.x[i][1]),[(t.name,t.st or '') for t in q.x[i][0]]) for i in range(q.p.ne)],'end',len(q.end))
        for i in range(q.p.ne):
            if q.p.cls(i)=='StaticMesh':
                for t in q.x[i][0]:
                    if t.name=='StaticMaterials':
                        for m in t.v: print('   mat',[(x.name,q.p.ref(struct.unpack('<i',x.v)[0]) if x.type=='ObjectProperty' else q.t.nm(x.v,0) if x.type=='NameProperty' else '') for x in m])
                    if t.name=='ExtendedBounds': print('  bounds',[(x.name,np.frombuffer(x.v,'<f4')) for x in t.v])
                walk(q,i)
            if q.p.cls(i)=='BodySetup': print('body tail',q.x[i][1][:120].hex())
