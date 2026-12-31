# circ.py: the extra circuits. TRK=darley|lydden|anglesey picks one; without it everything stays Pembrey.
import os,json,sys,numpy as np
T=os.environ.get('TRK','pem'); B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
CFG={
 'darley':dict(NAME='Darley',PX='DAR',half=4.35,fin=2010,wall=9.2,uid=98,names=['PADDOCK','CHICANE','PARK','DARESS','HAIRPIN'],long='Darley Moor',ui=87,lui=45,spm=.0272),
 'lydden':dict(NAME='Lydden',PX='LYD',half=5.6,fin=272,wall=13,uid=99,names=['PILGRIMS','CHESSONS','DEVILS','NORTHBEND','LYDPAD'],long='Lydden Hill',ui=88,lui=46,spm=.0275),
 'anglesey':dict(NAME='Anglesey',PX='ANG',half=6.0,fin=610,wall=16,uid=100,pick=[400,1608,1848,2603,3128],sparse=1,names=['ANGA','ANGB','ANGC','ANGD','ANGE'],long='Anglesey Circuit',ui=89,lui=47,spm=.027),
 'mallory':dict(NAME='Mallory',PX='MAL',half=4.9,fin=121,wall=11,uid=101,pick=[278,1024,1213,1594,1720],names=['MALA','MALB','MALC','MALD','MALE'],long='Mallory Park',ui=90,lui=48,spm=.026)}
TURN=dict(DARESS='Esses',PADDOCK='Paddock',CHICANE='Chicane',PARK='Park',HAIRPIN='Hairpin',CHESSONS='Chessons Drift',PILGRIMS='Pilgrims',DEVILS="Devil's Elbow",NORTHBEND='North Bend',LYDPAD='Paddock Bend',ANGA='Banking',ANGB='Rocket',ANGC='Peel',ANGD='Hairpin',ANGE='Last Corner',MALA="Gerard's Bend",MALB="Edwina's",MALC='John Cooper Esses',MALD="Shaw's Hairpin",MALE='Bus Stop')
K=CFG.get(T); D=f'../trk/{T}/' if K else '../pem/'; PX=K['PX'] if K else 'PEM'; OUT=f'{T}out' if K else 'pemout'; WIDE=f'{T}wide' if K else 'pemwide'
OUT=os.environ.get('OUTD',OUT); WIDE=os.environ.get('WIDED',WIDE)
_c={}
def plan():
    if 'p' not in _c: _c['p']=np.load(D+'plan.npz')
    return _c['p']
def org(): X=plan()['X']; return (X.min(0)+X.max(0))/2  # grid easting/northing of the local origin
def build():
    "centre line, one point per metre, from the finish line on; x east, y south"
    X=np.roll(plan()['X'],-K['fin'],0)-org(); X=np.c_[X[:,0],-X[:,1]]; return X,float(len(X)),X,None
def corners(k,N,tight=110,least=18):
    k=np.convolve(np.r_[k[-10:],k,k[:10]],np.ones(21)/21,'valid'); on=abs(k)>1/tight; r=[]; i=0
    while i<N:
        if on[i]:
            j=i
            while j<N and on[j] and k[j]*k[i]>0: j+=1
            if j-i>least: r.append((i,j,1 if k[i]>0 else -1))
            i=j
        else: i+=1
    return r
def around():
    "map shapes near the track, in local metres"
    sys.path.insert(0,B+'trk'); from osgb import en; o=org(); O=[]
    for e in json.load(open(D+'full.json'))['elements']:
        g=e.get('geometry') or ([{'lat':e['lat'],'lon':e['lon']}] if 'lat' in e else [])
        if g: q=np.array([en(p['lat'],p['lon']) for p in g])-o; O.append((e['tags'],np.c_[q[:,0],-q[:,1]]))
    return O,1.
# ---- hills: heights in metres above the lowest ground nearby, from the 1 m laser scan
HILLS=bool(K) and T!='darley'
def _sm(a,s,ax):
    r=int(3*s)+1; g=np.exp(-.5*(np.arange(-r,r+1)/s)**2); g/=g.sum(); p=[(0,0)]*a.ndim; p[ax]=(r,r); b=np.pad(a,p,'edge'); return np.apply_along_axis(lambda v:np.convolve(v,g,'valid'),ax,b)
def _loop(v,s): r=int(3*s)+1; g=np.exp(-.5*(np.arange(-r,r+1)/s)**2); g/=g.sum(); return np.convolve(np.r_[v[-r:],v,v[:r]],g,'valid')
def field():
    if 'f' in _c: return _c['f']
    fn=D+'height.npz'
    if not os.path.exists(fn):
        os.chdir(B); sys.path.insert(0,B+'trk'); from laps import dem; A,x0,y1=dem(T); os.chdir(B+'mod'); A=np.where(np.isfinite(A)&(A>-50),A,0.).astype(float); o=org(); C,*_=build(); N=len(C)
        m=700; c0=int(max(0,C[:,0].min()+o[0]-x0-m)); c1=int(C[:,0].max()+o[0]-x0+m); r0=int(max(0,y1-(o[1]-C[:,1].min())-m)); r1=int(y1-(o[1]-C[:,1].max())+m); A=A[r0:r1,c0:c1]; A=_sm(_sm(A,1.5,0),1.5,1)
        fx=x0+c0+.5-o[0]; fy=-(y1-r0-.5-o[1]) # local position of cell [0,0]
        f=lambda P:_bil(A,P[...,0]-fx,P[...,1]-fy)
        d=(np.roll(C,-1,0)-np.roll(C,1,0)); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.stack([-d[:,1],d[:,0]],1); h=K['half']; W=np.linspace(-h*.85,h*.85,9); S=np.stack([f(C+n*w) for w in W],1)
        cb=np.clip(_loop((S*W).sum(1)/(W**2).sum(),7),-.09,.09); zc=_loop(S.mean(1),5); print('residual road to scan: mean %.3f worst %.2f m'%(abs(zc-S[:,4]).mean(),abs(zc-S[:,4]).max()),'camber %.1f..%.1f%%'%(cb.min()*100,cb.max()*100))
        s=np.zeros_like(A); c=np.zeros_like(A); q=np.arange(0,N,.5); j=q.astype(int); u=(q-j)[:,None]; k=(j+1)%N
        for w in np.arange(-h-3.5,h+3.51,.5):
            P=(1-u)*(C[j]+n[j]*w)+u*(C[k]+n[k]*w); z=(1-u[:,0])*(zc[j]+cb[j]*w)+u[:,0]*(zc[k]+cb[k]*w); a=np.round(P[:,1]-fy).astype(int); b=np.round(P[:,0]-fx).astype(int); np.add.at(s,(a,b),z); np.add.at(c,(a,b),1)
        M=c>0; E=np.where(M,s/np.maximum(c,1)-A,0); G=E.copy()
        for _ in range(160): G=.985*.25*(np.roll(G,1,0)+np.roll(G,-1,0)+np.roll(G,1,1)+np.roll(G,-1,1)); G[M]=E[M]
        F=A+G; base=float(F.min()); np.savez(fn,F=(F-base).astype('f4'),fx=fx,fy=fy,zc=zc-base,cb=cb)
    z=np.load(fn); _c['f']=(z['F'].astype(float),float(z['fx']),float(z['fy']),z['zc'],z['cb']); return _c['f']
def _bil(A,x,y):
    x=np.clip(x,0,A.shape[1]-1.001); y=np.clip(y,0,A.shape[0]-1.001); i=y.astype(int); j=x.astype(int); u,v=y-i,x-j; return A[i,j]*(1-u)*(1-v)+A[i+1,j]*u*(1-v)+A[i,j+1]*(1-u)*v+A[i+1,j+1]*u*v
def hz(P):
    "ground height at local points (m)"
    P=np.asarray(P,float)
    if not HILLS: return np.zeros(P.shape[:-1])
    F,fx,fy,_,_=field(); return _bil(F,P[...,0]-fx,P[...,1]-fy)
def road(s,w=0):
    "road surface height s metres after the finish, w metres right of the middle"
    s=np.asarray(s,float)
    if not HILLS: return np.zeros(np.broadcast(s,w).shape)
    _,_,_,zc,cb=field(); N=len(zc); s=s%N; i=s.astype(int)%N; u=s-np.floor(s); j=(i+1)%N; return (1-u)*(zc[i]+cb[i]*w)+u*(zc[j]+cb[j]*w)
