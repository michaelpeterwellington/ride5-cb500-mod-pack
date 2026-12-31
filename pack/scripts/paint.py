# paint.py: paints a race number on a plain CB500 (front board and both sides of the tail). Pictures are DXT1, 4096 wide: the big sizes are in the .ubulk, 64 and smaller inside the .uexp.
import os,math,struct,numpy as np
PLATES=[(3806,272,470,330,0),(3025.38,357.53,370.15,163.04,6),(472.62,2040.53,370.15,163.04,-6)] # middle x, y, widest, tallest, tilt
INK=np.array((16,16,18),'f4'); TOP=4096
def mask(n,digits):
    "how much ink every pixel gets, 0 to 1"
    D=np.load(digits); t=np.concatenate([D['d'+c] for c in str(n)],1).astype('f4')/255; on=t>0; c=np.flatnonzero(on.any(0)); r=np.flatnonzero(on.any(1)); t=np.pad(t[r[0]:r[-1]+1,c[0]:c[-1]+1],1); h,w=t.shape; A=np.zeros((TOP,TOP),'f4')
    for cx,cy,mw,mh,tilt in PLATES:
        z=min(mw/(w-2),mh/(h-2),1.6*mh/400); a=math.radians(tilt); R=int(math.hypot(w,h)*z/2)+3; x0,y0=max(0,int(cx)-R),max(0,int(cy)-R); x1,y1=min(TOP,int(cx)+R),min(TOP,int(cy)+R); s=np.zeros((y1-y0,x1-x0),'f4')
        for oy in(.25,.75):
            for ox in(.25,.75):
                Y,X=np.mgrid[y0:y1,x0:x1].astype('f4'); X+=ox-cx; Y+=oy-cy; u=(X*math.cos(a)-Y*math.sin(a))/z+w/2-.5; v=(X*math.sin(a)+Y*math.cos(a))/z+h/2-.5
                i=np.floor(u).astype(int); j=np.floor(v).astype(int); fu=u-i; fv=v-j; ok=(i>=0)&(j>=0)&(i<w-1)&(j<h-1); i=np.where(ok,i,0); j=np.where(ok,j,0)
                s+=np.where(ok,(t[j,i]*(1-fu)+t[j,i+1]*fu)*(1-fv)+(t[j+1,i]*(1-fu)+t[j+1,i+1]*fu)*fv,0)/4
        A[y0:y1,x0:x1]=np.maximum(A[y0:y1,x0:x1],s)
    return A
u565=lambda e:np.stack([(e>>11)*255/31,((e>>5)&63)*255/63,(e&31)*255/31],-1).astype('f4')
def pal(A,B):
    a,b=u565(A),u565(B); f=(A>B)[:,None]; return np.stack([a,b,np.where(f,(2*a+b)/3,(a+b)/2),np.where(f,(a+2*b)/3,0)],1)
def decode(q):
    A,B=q['a'].astype(int),q['b'].astype(int); ix=(q['c'][:,None]>>(2*np.arange(16,dtype='u4')))&3; return pal(A,B)[np.arange(len(q))[:,None],ix]
def encode(b):
    mu=b.mean(1,keepdims=True); c=b-mu; cov=np.einsum('nki,nkj->nij',c,c); v=np.ones((len(b),3),'f4')
    for _ in range(6): v=np.einsum('nij,nj->ni',cov,v); v/=np.linalg.norm(v,axis=1,keepdims=True)+1e-6
    t=np.einsum('nki,ni->nk',c,v); q=lambda x:(np.clip(np.round(x[:,0]*31/255),0,31).astype(int)<<11)|(np.clip(np.round(x[:,1]*63/255),0,63).astype(int)<<5)|np.clip(np.round(x[:,2]*31/255),0,31).astype(int)
    A,B=q(mu[:,0]+t.max(1)[:,None]*v),q(mu[:,0]+t.min(1)[:,None]*v); A,B=np.maximum(A,B),np.minimum(A,B); ix=((b[:,:,None]-pal(A,B)[:,None])**2).sum(-1).argmin(-1); ix[A==B]=0
    r=np.empty(len(b),BL); r['a'],r['b'],r['c']=A,B,(ix.astype('u4')<<(2*np.arange(16,dtype='u4'))).sum(1); return r
BL=np.dtype([('a','<u2'),('b','<u2'),('c','<u4')])
def inline(d):
    i=0; n=64
    while n: z=max(1,(n+3)//4)**2*8; i=d.find(struct.pack('<III',0x48,z,z),i); assert i>0; yield n,i+20,z; i+=20+z; n//=2
def number(n,plain,own,digits):
    "plain, own: (uexp,ubulk) of the plain paint in the right colour and of the paint to change. Returns the new (uexp,ubulk)"
    A=mask(n,digits); bulk=bytearray(plain[1]); uexp=bytearray(own[0]); assert len(own[1])==len(bulk); at=0; small={k:(o,z) for k,o,z in inline(plain[0])}; mine={k:o for k,o,_ in inline(own[0])}; m=TOP
    while m:
        if m>64: z=(m//4)**2*8; raw=bytes(bulk[at:at+z])
        else: o,z=small[m]; raw=plain[0][o:o+z]
        if m>=4:
            q=np.frombuffer(raw,BL).copy(); a=A.reshape(m//4,4,m//4,4).swapaxes(1,2).reshape(-1,16); hit=np.flatnonzero((a>.002).any(1)); x=a[hit][:,:,None]; q[hit]=encode((decode(q[hit])*(1-x)+INK*x).astype('f4')); raw=q.tobytes()
        if m>64: bulk[at:at+z]=raw; at+=z
        else: uexp[mine[m]:mine[m]+z]=raw
        m//=2
        if m: A=A.reshape(m,2,m,2).mean((1,3))
    assert at==len(bulk); return bytes(uexp),bytes(bulk)
