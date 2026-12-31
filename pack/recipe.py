# recipe.py: the shareable format. A recipe rebuilds one mod file from the player's own game files plus only the bytes that are ours.
#   data = list of steps: copy(source, offset, length) from a game file, or literal bytes of ours.
import struct,zlib,numpy as np
B=16; MIN=24 # match on 16-byte blocks, keep copies of 24 bytes or more
def win(a): # 8-byte value starting at every byte
    a=np.frombuffer(a,'u1'); n=len(a)-7
    if n<=0: return np.zeros(0,'u8')
    r=np.zeros(n,'u8')
    for k in range(8): r|=a[k:k+n].astype('u8')<<np.uint64(8*k)
    return r
def make(src,dst):
    "steps that turn src into dst: [(0,offset,length) | (1,bytes)]"
    s=np.frombuffer(src,'u1'); d=np.frombuffer(dst,'u1'); out=[]
    if len(src)<B or len(dst)<B: return [(1,bytes(dst))] if len(dst) else []
    ws=win(src); at=np.arange(0,len(src)-B+1,B); ks=ws[at]*np.uint64(0x9E3779B97F4A7C15)^ws[at+8]; o=np.argsort(ks,kind='stable'); ks=ks[o]; at=at[o]
    wd=win(dst); n=len(dst)-B+1; kd=wd[:n]*np.uint64(0x9E3779B97F4A7C15)^wd[8:8+n]; i=np.searchsorted(ks,kd); i[i==len(ks)]=0; hit=np.flatnonzero(ks[i]==kd); pos=at[i]
    p=0; lit=0; shift=0
    def ext(a,b): # equal bytes forward from src a, dst b
        m=0
        while True:
            z=min(1<<16,len(s)-a-m,len(d)-b-m)
            if z<=0: return m
            q=s[a+m:a+m+z]!=d[b+m:b+m+z]; j=int(q.argmax())
            if q[j]: return m+j
            m+=z
    h=0
    while h<len(hit):
        t=int(hit[h])
        if t<p: h=int(np.searchsorted(hit,p)); continue
        a=int(pos[t]); c=t+shift # prefer carrying on at the same shift: files here are mostly the same with small insertions
        if 0<=c<len(s)-B and np.array_equal(s[c:c+B],d[t:t+B]): a=c
        m=ext(a,t); b=0
        while b<t-p and b<a and s[a-b-1]==d[t-b-1]: b+=1
        if m+b>=MIN:
            if t-b>lit: out.append((1,dst[lit:t-b]))
            out.append((0,a-b,m+b)); p=lit=t+m; shift=a-t
        else: p=t+1
        h=int(np.searchsorted(hit,p))
    if lit<len(dst): out.append((1,dst[lit:]))
    return out
def pack(steps):
    lit=b''.join(x[1] for x in steps if x[0]); return zlib.compress(struct.pack('<I',len(steps))+b''.join(struct.pack('<BQQ',0,x[1],x[2]) if x[0]==0 else struct.pack('<BQQ',1,0,len(x[1])) for x in steps),9),lit
def apply(src,z,lit):
    r=zlib.decompress(z); n,=struct.unpack_from('<I',r); o=[]; p=4; q=0
    for _ in range(n):
        k,a,m=struct.unpack_from('<BQQ',r,p); p+=17
        if k==0: o.append(src[a:a+m])
        else: o.append(lit[q:q+m]); q+=m
    return b''.join(o)
if __name__=='__main__':
    rng=np.random.default_rng(1); a=rng.integers(0,256,300000,'u1').tobytes(); b=a[:1000]+b'hello'+a[1000:200000]+a[250000:]+b'new'*50; s=make(a,b); z,l=pack(s); assert apply(a,z,l)==b; print('self test ok: steps',len(s),'our bytes',len(l),'of',len(b))
