# tag.py: read / change / write tagged properties of cooked UE4.27 exports, sizes recalculated
import struct
RAW={'Vector','Vector2D','Vector4','Rotator','Quat','LinearColor','Color','Guid','IntPoint','Box','SoftClassPath','SoftObjectPath','PerPlatformFloat','PerPlatformInt','RichCurveKey','MovieSceneFrameRange','DateTime','Timespan'}
class T: # one property
    __slots__="name type size ai extra guid v st N".split()
    def __repr__(s): return f'<{s.name} {s.type} {s.st}>'
class A(list): # array of tagged structs
    hdr=None
class Tags:
    def __init__(s,N): s.N=N; s.ix={n:i for i,n in enumerate(N)}
    def nm(s,d,o): a,b=struct.unpack_from('<ii',d,o); assert 0<=a<len(s.N) and 0<=b<1<<24,(o,a,b); return s.N[a]+(f'_{b-1}' if b else '')
    def raw(s,n): 
        if n in s.ix: return struct.pack('<ii',s.ix[n],0)
        a,b=n.rsplit('_',1); return struct.pack('<ii',s.ix[a],int(b)+1)
    def read(s,d,o):
        L=[]
        while True:
            n=s.nm(d,o)
            if n=='None': return L,o+8
            t=T(); t.name=n; t.type=s.nm(d,o+8); z,t.ai=struct.unpack_from('<ii',d,o+16); o+=24; t.extra=b''; t.st=None
            k={'StructProperty':24,'BoolProperty':1,'EnumProperty':8,'ByteProperty':8,'ArrayProperty':8,'SetProperty':8,'MapProperty':16}.get(t.type,0)
            t.extra=d[o:o+k]
            if k>=8: t.st=s.nm(d,o)
            o+=k; g=d[o]; t.guid=d[o:o+1+16*(g!=0)]; o+=len(t.guid); b=d[o:o+z]; t.v=b
            if t.type=='StructProperty' and t.st not in RAW:
                try:
                    v,e=s.read(d,o)
                    if e==o+z: t.v=v
                except Exception: pass
            elif t.type=='ArrayProperty' and t.st=='StructProperty' and z>4:
                try:
                    c,=struct.unpack_from('<i',d,o); x=o+4; h=d[x:x+49]; it=s.nm(x and d,x+24); x+=49; a=A(); a.hdr=h
                    if it not in RAW:
                        for _ in range(c): v,x=s.read(d,x); a.append(v)
                        if x==o+z: t.v=a
                except Exception: pass
            o+=z; L.append(t)
    def write(s,L):
        r=[]
        for t in L:
            v=t.v
            if isinstance(v,A): body=b''.join(s.write(x) for x in v); v=struct.pack('<i',len(v))+t.v.hdr[:16]+struct.pack('<i',len(body))+t.v.hdr[20:]+body
            elif isinstance(v,list): v=s.write(v)
            r+=[s.raw(t.name),s.raw(t.type),struct.pack('<ii',len(v),t.ai),t.extra,t.guid,v]
        return b''.join(r)+s.raw('None')
def get(L,path):
    for k in path.split('.'):
        x=next((t for t in L if t.name==k),None)
        if x is None: return None
        L=x.v
    return x
class Pkg:
    "whole package: exports as (props, tail bytes); save() rebuilds offsets"
    def __init__(s,base,ext):
        from pkg import P
        s.p=p=P(base,ext); s.t=Tags(p.N); s.x=[]
        for e in p.E:
            b=p.d[e['off']:e['off']+e['size']]
            try: L,o=s.t.read(b,0); s.x.append([L,b[o:]])
            except Exception: s.x.append([None,b])
        s.end=p.d[max(e['off']+e['size'] for e in p.E):]; s.order=sorted(range(p.ne),key=lambda i:p.E[i]['off'])
    def blob(s,i): L,b=s.x[i]; return b if L is None else s.t.write(L)+b
    def build(s):
        u=bytearray(s.p.u); r=[]; o=0
        for i in s.order: b=s.blob(i); struct.pack_into('<qq',u,s.p.E[i]['at']+28,len(b),o+s.p.hdr); r.append(b); o+=len(b)
        d=b''.join(r)+s.end; g=len(d)-len(s.p.d)
        old=struct.pack('<q',len(s.p.u)+len(s.p.d)-4); k=bytes(s.p.u[:600]).find(old)
        if k>0: struct.pack_into('<q',u,k,len(u)+len(d)-4)
        return bytes(u),d,k
if __name__=='__main__':
    import sys,os
    for f in sys.argv[1:]:
        b,e=os.path.splitext(f); q=Pkg(b,e); u,d,k=q.build(); print(b.split('/')[-1],'same uasset',u==q.p.u,'same uexp',d==q.p.d,'bulk at',k,'unread',sum(x[0] is None for x in q.x),'gaps',sum(q.p.E[i]['size'] for i in q.order)+4==len(q.p.d))
