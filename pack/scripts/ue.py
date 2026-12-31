import struct
def names(p):
    b=open(p,'rb').read()
    for k in range(20,400):
        n,off=struct.unpack_from('<ii',b,k)
        if 3<n<5000 and 100<off<1200:
            r=[];q=off
            try:
                for _ in range(n):
                    l,=struct.unpack_from('<i',b,q); q+=4; assert 0<l<300; r.append(b[q:q+l-1].decode()); q+=l+4
                return r
            except Exception: pass
def refskel(up,nm):
    "find FReferenceSkeleton: count, (name,num,parent)*, count, (quat,pos,scale)*"
    d=open(up,'rb').read()
    for o in range(0,min(len(d),20000)):
        n,=struct.unpack_from('<i',d,o)
        if not 1<n<400: continue
        q=o+4; B=[]
        for i in range(n):
            a,num,par=struct.unpack_from('<iii',d,q); q+=12
            if not(0<=a<len(nm)) or not(0<=num<100) or not(-1<=par<max(i,1)) or (i==0)!=(par==-1): break
            B.append((nm[a]+(f'_{num-1}' if num else ''),par))
        else:
            if struct.unpack_from('<i',d,q)[0]!=n: continue
            q+=4; return [(b,p,struct.unpack_from('<10f',d,q+40*i)) for i,(b,p) in enumerate(B)]
