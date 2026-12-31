# seasonlib.py: read and write RCPersonalPresets.sav (tested: unpack + pack of an unchanged file gives the same bytes)
import struct,zlib,re,json
TAG=bytes.fromhex('c1832a9e'); fs=lambda s:struct.pack('<i',len(s)+1)+s.encode()+b'\0'
def unpack(b):
    "-> head (everything before the packed part's length), packed part unpacked, chunk size"
    i=b.find(TAG); tag,cs,ct,ut=struct.unpack_from('<4Q',b,i); p=i+32; s=0; c=[]
    while s<ct: q=struct.unpack_from('<2Q',b,p); c.append(q[0]); s+=q[0]; p+=16
    r=b''
    for n in c: r+=zlib.decompress(b[p:p+n]); p+=n
    assert len(r)==ut and p==len(b); return b[:i-4],r,cs
def pack(h,r,cs):
    c=[zlib.compress(r[q:q+cs],6) for q in range(0,len(r),cs)]; return h+struct.pack('<i',len(r))+TAG+bytes(4)+struct.pack('<3Q',cs,sum(map(len,c)),len(r))+b''.join(struct.pack('<QQ',len(x),len(r[q*cs:(q+1)*cs])) for q,x in enumerate(c))+b''.join(c)
PRE=7 # packed part: 3 bytes, int32 number of seasons, then per season: settings, then its text
def body(r):
    "one-season packed part -> settings bytes, text. The game writes the text as plain letters (length positive) or, if a name has an accent, as UTF-16 (length negative)"
    assert struct.unpack_from('<i',r,3)[0]==1
    j=r.find('{\r\n'.encode('utf-16le'))
    if j>0: n=-struct.unpack_from('<i',r,j-4)[0]; t=r[j:j+2*(n-1)].decode('utf-16le'); assert j+2*n==len(r)
    else: j=r.find(b'{\r\n'); n=struct.unpack_from('<i',r,j-4)[0]; t=r[j:j+n-1].decode('ascii'); assert j+n==len(r)
    return r[PRE:j-4],t
def wide(r):
    "same season with its text as UTF-16, which the game also reads"
    s,t=body(r); return join(r,[(s,t)])
def join(pre,L): return pre[:3]+struct.pack('<i',len(L))+b''.join(s+struct.pack('<i',-len(t)-1)+t.encode('utf-16le')+b'\0\0' for s,t in L)
AR=fs('PresetData')+fs('ArrayProperty')
def elems(h):
    "head -> (before array size, bytes between size and count, inner tag up to its size, after its size, element bytes, rest)"
    k=h.find(AR)+len(AR); z=struct.unpack_from('<q',h,k)[0]; o=k+8+len(fs('StructProperty'))+1; assert h[k+8:o-1]==fs('StructProperty'); e=o+z; n=struct.unpack_from('<i',h,o)[0]; q=o+4+len(fs('PresetData')+fs('StructProperty')); zz=struct.unpack_from('<q',h,q)[0]; s=q+8+len(fs('RCPresetData'))+17; assert e-s==zz,(e-s,zz); return k,o,q,s,e,n
def heads(h,L):
    "same head with these season records instead"
    k,o,q,s,e,n=elems(h); X=b''.join(L); return h[:k]+struct.pack('<q',s-o+len(X))+h[k+8:o]+struct.pack('<i',len(L))+h[o+4:q]+struct.pack('<q',len(X))+h[q+8:s]+X+h[e:]
def setp(x,name,typ,val,extra=b''):
    "change one Name/Int property inside a season record, and the size of MetaData that holds it"
    a=fs(name)+fs(typ); assert x.count(a)==1,name; i=x.find(a)+len(a); z=struct.unpack_from('<q',x,i)[0]; v=fs(val) if typ=='NameProperty' else struct.pack('<i',val); y=x[:i]+struct.pack('<q',len(v))+x[i+8:i+9]+v+x[i+9+z:]
    m=fs('MetaData')+fs('StructProperty'); j=y.find(m)+len(m); assert j<i; return y[:j]+struct.pack('<q',struct.unpack_from('<q',y,j)[0]+len(v)-z)+y[j+8:]
def parts(b):
    "file with any number of seasons -> head, [packed part of each], chunk size"
    i=b.find(TAG); h=b[:i-4]; p=i-4; R=[]; cs=None
    while p<len(b):
        n,=struct.unpack_from('<i',b,p); _,cs,ct,ut=struct.unpack_from('<4Q',b,p+4); q=p+36; s=0; c=[]
        while s<ct: z,_u=struct.unpack_from('<2Q',b,q); c.append(z); s+=z; q+=16
        r=b''
        for z in c: r+=zlib.decompress(b[q:q+z]); q+=z
        assert len(r)==ut==n; R.append(r); p=q
    return h,R,cs
def recend(h,p):
    "end of the list of named values that starts at p"
    f=lambda p:(lambda n:(h[p+4:p+3+n].decode('latin1'),p+4+n))(struct.unpack_from('<i',h,p)[0])
    while True:
        nm,p=f(p)
        if nm=='None': return p
        ty,p=f(p); z,=struct.unpack_from('<q',h,p); p+=8
        if ty=='StructProperty': _,p=f(p); p+=16
        elif ty in('ByteProperty','EnumProperty','ArrayProperty','SetProperty'): _,p=f(p)
        elif ty=='MapProperty': _,p=f(p); _,p=f(p)
        elif ty=='BoolProperty': p+=1
        p+=1+z
def records(h):
    "the season records in a head, one by one"
    if AR not in h: return []
    k,o,q,s,e,n=elems(h); out=[]; p=s
    for _ in range(n): z=p; p=recend(h,p); out.append(h[z:p])
    assert p==e; return out
def packed(r,cs):
    "one season's packed block, with its length in front"
    return pack(b'',r,cs)
def both(h,seasons,cs):
    "several seasons in one file: all records in the head, then one packed block per season (one shared block made the game hang while loading saves)"
    return heads(h,[x for x,_ in seasons])+b''.join(packed(r,cs) for _,r in seasons)
