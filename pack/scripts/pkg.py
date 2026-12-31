# pkg.py: list a cooked UE4.27 package's imports and exports (offsets kept so files can be patched)
import struct,re
class P:
    def __init__(s,base,ext='.umap'):
        s.base=base; s.ext=ext; s.u=u=open(base+ext,'rb').read(); s.d=open(base+'.uexp','rb').read()
        f=lambda k,o:struct.unpack_from('<'+k,u,o)
        o=0; tag,leg,l3,v4,lic,nc=f('Iiiiii',0); o=24+20*nc; s.hdr=f('i',o)[0]; o+=4; n=f('i',o)[0]; o+=4+n; s.flags=f('I',o)[0]; o+=4
        s.nn,s.no=f('ii',o); o+=8; o+=8; s.at_exp=o; s.ne,s.eo,s.ni,s.io,s.do=f('5i',o); o+=20
        q=s.no; N=[]
        for _ in range(s.nn):
            k,=f('i',q); q+=4
            if k>=0: N.append(u[q:q+k-1].decode('latin1')); q+=k
            else: N.append(u[q:q-2*k-2].decode('utf-16le')); q-=2*k
            q+=4
        s.N=N; nm=lambda a:N[a[0]]+(f'_{a[1]-1}' if a[1] else '')
        s.I=[]
        for i in range(s.ni): a=f('7i',s.io+28*i); s.I.append(dict(cp=nm(a[:2]),cls=nm(a[2:4]),outer=a[4],name=nm(a[5:7])))
        s.E=[]; z=(s.do-s.eo)//s.ne if s.do>s.eo else 104; s.esz=104
        for i in range(s.ne): a=f('4i2iIqq',s.eo+104*i) if False else struct.unpack_from('<iiiiiiIqq',u,s.eo+104*i); s.E.append(dict(cls=a[0],sup=a[1],tmpl=a[2],outer=a[3],name=nm(a[4:6]),size=a[7],off=a[8]-s.hdr,at=s.eo+104*i))
    def ref(s,i): return 'None' if i==0 else s.E[i-1]['name'] if i>0 else s.I[-i-1]['name']
    def cls(s,i): return s.ref(s.E[i]['cls'])
if __name__=='__main__':
    import sys,collections
    for b in sys.argv[1:]:
        p=P(b); print('==',b.split('/')[-1],'exports',p.ne,'imports',p.ni,'names',p.nn,'dir',p.do-p.eo-104*p.ne); print(collections.Counter(p.cls(i) for i in range(p.ne)).most_common(40))
