# scene.py: everything around Pembrey's tarmac. Positions: OpenStreetMap contributors (ODbL); parts and materials: the game's own
import sys,circ,numpy as np
from pem import build,geo,HALF
from sur import load as osm
from part import load
from bake import Bag,write
LOG=[]; _part=Bag.part
def _lp(s,name,lod,xyz,yaw,sc=(1,1,1),centre=False): LOG.append((name,round(float(xyz[0]),1),round(float(xyz[1]),1))); return _part(s,name,lod,xyz,yaw,sc,centre)
Bag.part=_lp
C,*_=build(); N=len(C); t,n,k=geo(C); O,_=osm(); rng=np.random.default_rng(159); KW=1.1
COR=[(321,373,1),(459,515,1),(606,688,-1),(762,795,-1),(847,926,-1),(1087,1191,1),(1332,1426,1),(1694,1723,1),(1764,1800,-1),(1823,1854,1),(2030,2158,1)]
if circ.K: COR=circ.corners(k,N)
def dist(p): p=np.atleast_2d(p); d=((p[:,None]-C[None])**2).sum(2); j=d.argmin(1); return np.sqrt(d[np.arange(len(p)),j]),j
def dens0(p,step=3):
    p=np.asarray(p,float)
    if len(p)<2: return p
    l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; q=np.linspace(0,l[-1],max(int(l[-1]/step),1)+1); return np.stack([np.interp(q,l,p[:,i]) for i in(0,1)],1)
def beside(a,b,w): # a line w metres to the side of the lap, metres a..b after the finish; w may vary
    i=np.arange(a,b,2)%N; return C[i]+n[i]*np.broadcast_to(w,(len(i),))[:,None]
import dress as DR
if circ.K:
    O+=[({'highway':'service','made':2},p) for p in DR.ROADS]
    O[:]=[(g,p) for g,p in O if not('barrier' in g and (g['barrier'] in('hedge','gate','wall') or dist(dens0(p))[0].min()<circ.K['wall']+4))]
    for sd in(-1,1):
        w=np.full(N,float(circ.K['wall']))
        for a,b,s in COR:
            if s!=sd: w[np.arange(a-10,b+45)%N]=circ.K['wall']+7
        e=np.hanning(41)[1:-1]; e/=e.sum(); w=np.convolve(np.r_[w[-19:],w,w[:19]],e,'valid'); P=C+n*(sd*w)[:,None]; g=np.array([np.hypot(*(C-p).T).min() for p in P]); ok=g>circ.K['wall']-1.2
        if 'sparse' in circ.K:
            near=np.zeros(N,bool)
            for a,b,s in COR:
                if s!=sd: near[np.arange(a-15,b+55)%N]=1
            ok&=near
        if ok.all(): L=[np.r_[P[::2],P[:1]]]
        else:
            z=int(np.flatnonzero(~ok)[0]); o_=np.roll(ok,-z); q=np.roll(P,-z,0); e_=np.flatnonzero(np.diff(np.r_[0,o_,0])); L=[q[x:y][::2] for x,y in zip(e_[::2],e_[1::2]) if y-x>12]
        for p in L: O.append(({'barrier':'tyres','made':1},p))
    print('walls made',[len(p)*2 for g,p in O if 'made' in g])
def kerbs(): # which metres of each side carry a kerb: apex inside, exit (and tight entries) outside
    M={1:np.zeros(N,bool),-1:np.zeros(N,bool)}
    for a,b,s in COR: L=b-a; M[s][np.arange(int(a+.1*L),int(b-.05*L)+4)%N]=1; M[-s][np.arange(int(b-.3*L),b+28)%N]=1; M[-s][np.arange(a-26,a+int(.1*L))%N]=1
    for s in M:
        m=M[s]; e=np.flatnonzero(m!=np.roll(m,1))
        for i,j in zip(e,np.roll(e,-1)): # close gaps under 12 m
            if not m[i] and (j-i)%N<12: m[np.arange(i,i+(j-i)%N)%N]=1
    return M
def runs(m):
    e=np.flatnonzero(m&~np.roll(m,1)); return [np.arange(a,a+next(i for i in range(N) if not m[(a+i)%N])) for a in e]
def dens(p,step):
    p=np.asarray(p,float); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]; m=max(int(round(l[-1]/step)),1); s=np.linspace(0,l[-1],m+1); return np.stack([np.interp(s,l,p[:,i]) for i in(0,1)],1),l[-1]/m
def inside(P,g):
    x,y=P[:,0],P[:,1]; r=np.zeros(len(P),bool); q=np.roll(g,-1,0)
    for a,b in zip(g,q):
        c=(a[1]>y)!=(b[1]>y); 
        with np.errstate(all='ignore'): r^=c&(x<(b[0]-a[0])*(y-a[1])/(b[1]-a[1])+a[0])
    return r
def ears(g):
    ix=list(range(len(g))); A=(g[:,0]*np.roll(g[:,1],-1)-np.roll(g[:,0],-1)*g[:,1]).sum(); ix=ix if A>0 else ix[::-1]; R=[]; cr=lambda a,b,c:(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    while len(ix)>2:
        for i in range(len(ix)):
            a,b,c=ix[i-1],ix[i],ix[(i+1)%len(ix)]
            if cr(g[a],g[b],g[c])<=1e-9: continue
            if any(cr(g[a],g[b],g[p])>=0 and cr(g[b],g[c],g[p])>=0 and cr(g[c],g[a],g[p])>=0 for p in ix if p not in(a,b,c)): continue
            R.append((a,b,c)); ix.pop(i); break
        else: break
    return np.array(R)
poly=lambda key,val=None:[(tg,p) for tg,p in O if key in tg and (val is None or tg[key]==val)]
KM=load('SM_SNE_Kerbs_01')[1]; kerbM=next(m for m in KM if m[1]=='MI_SNE_Kerbs'); RM=load('SM_SNE_Runnable')[1]; conc=next(m for m in RM if m[1]=='MI_SNE_Main_Concrete'); tarm=next(m for m in RM if m[1]=='MI_SNE_Main_Tarmac'); grass=next(m for m in load('SM_SNE_Terrain')[1] if m[1]=='MI_SNE_Terrain_Grass_06'); GR=.0049 # as road.py measures it
mats=dict(kerb=kerbM,conc=conc,tar=tarm,grass=grass); mats['lake']=('/Game/assets/graphics/objects_OUT/Flags/SM_razor_flags/MI_WaterBase','MI_WaterBase')+tuple(tarm[2:])
def face(P,I,up=False): # drawn faces point down in the game's convention; up=True for solid ones
    z=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])[:,2]; I=I.copy(); f=(z>0)!=up; I[f]=I[f][:,[0,2,1]]; return I
def flatT(P,I):
    N3=np.zeros_like(P); f=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]); 
    for j in range(3): np.add.at(N3,I[:,j],-f)
    N3/=np.linalg.norm(N3,axis=1)[:,None]+1e-9; T=np.zeros((len(P),8)); T[:,0]=N3[:,2]; T[:,2]=-N3[:,0]; T[:,4:7]=N3; T[:,3]=T[:,7]=1; return np.round(T*127)
def lay(bag,P,I,mat,uv,macro=None):
    P=np.c_[P[:,:2],P[:,2]+circ.hz(P[:,:2])]; I=face(P,I); U=np.repeat(uv[:,None],7,1); U=U if macro is None else macro(U); bag.add(mat[:3],P*100,flatT(P,I),U,None,I,mat[3])
BANK_=[]
def ground():
    g=Bag(7); K=kerbs(); solid=[]; base=0
    rows=np.array([(0,-.005,.5),(.35,.018,.3),(.9,.045,.06),(1.0,.04,.05),(KW,-.05,0)]) # sideways, height, across-texture (Snetterton's own profile, a little bolder)
    for s in(1,-1):
        for r in runs(K[s]):
            i=np.arange(r[0],r[-1]+2,1.); c=len(i); j=i.astype(int)%N; up=np.clip(np.minimum(i-i[0],i[-1]-i)/2,0,1)[:,None]; w=s*(HALF+rows[:,0]); m=len(rows); h=np.where(rows[None,:,1]>0,rows[None,:,1]*up-.004*(1-up),rows[None,:,1])
            P=np.stack([C[j,0][:,None]+n[j,0][:,None]*w,C[j,1][:,None]+n[j,1][:,None]*w,np.broadcast_to(h,(c,m))],2).reshape(-1,3); a=(np.arange(c-1)[:,None]*m+np.arange(m-1)).ravel(); I=np.concatenate([np.stack([a,a+1,a+m],1),np.stack([a+1,a+m+1,a+m],1)])
            uv=np.stack([np.repeat((i-i[0])/3,m),np.tile(rows[:,2],c)],1); road=np.stack([np.tile((w+HALF)/10.5+.4,c)*.88,np.repeat(i,m)/-10.3*1.03],1); U=np.repeat(uv[:,None],7,1); U[:,3,1]*=2; U[:,4]=0; U[:,1]=U[:,5]=U[:,6]=road; col=np.zeros((len(P),4),'u1'); col[:,3]=255; col[:,2]=255; q=np.tile(np.arange(m)==0,c); col[q]=(0,255,0,255)
            P[:,2]+=circ.road(np.repeat(i,m),np.tile(w,c))
            I=face(P,I); g.add(kerbM[:3],P*100,flatT(P,I),U,col,I,kerbM[3]); solid.append((P*100,face(P,I,True)))
    def strip(p,w,mat):
        p,_=dens(p,1.5); d,_j=dist(p); keep=d>HALF+.2; e=np.gradient(p,axis=0); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; nn=np.stack([-e[:,1],e[:,0]],1); q=0
        while q<len(p):
            if not keep[q]: q+=1; continue
            z=q
            while z<len(p) and keep[z]: z+=1
            a=np.arange(max(q-2,0),min(z+2,len(p))); q=z
            if len(a)<4: continue
            L=np.concatenate([p[a]-nn[a]*w/2,p[a]+nn[a]*w/2]); dd,_j=dist(L); P=np.c_[L,np.where(dd<HALF+3,-.009,.012 if not circ.HILLS else .13)]; c=len(a); b=np.arange(c-1); I=np.concatenate([np.stack([b,b+1,b+c],1),np.stack([b+1,b+c+1,b+c],1)]); lay(g,P,I,mat,np.c_[np.r_[np.zeros(c),np.full(c,w/10.5)]+.4,-np.tile(np.arange(c)*1.5/10.3,2)])
    for tg,p in O:
        if dist(p)[0].min()>450: continue
        if tg.get('highway')=='raceway' and tg.get('surface')!='grass':
            if dist(dens(p,3)[0])[0].max()>3: strip(p,8 if tg.get('name')=='Pit Lane' else 7,mats['tar'])
        elif tg.get('highway')=='service': strip(p,4.5,mats['tar' if circ.K else 'conc'])
        elif tg.get('highway')=='track' and tg.get('surface')=='concrete': strip(p,9,mats['tar' if circ.K else 'conc'])
        elif tg.get('aeroway')=='runway': strip(p,40,mats['tar' if circ.K else 'conc'])
        elif (tg.get('amenity')=='parking' or circ.T=='mallory' and tg.get('natural')=='water') and len(p)>3:
            wet=tg.get('natural')=='water'
            q=p[:-1] if np.allclose(p[0],p[-1]) else p
            if circ.HILLS: # park surface as small squares that follow the ground
                a,b=q.min(0),q.max(0); s_=3.; X_,Y_=np.meshgrid(np.arange(a[0],b[0],s_),np.arange(a[1],b[1],s_),indexing='ij'); m_=np.stack([X_,Y_],2).reshape(-1,2)+s_/2; m_=m_[inside(m_,q)]
                if len(m_): m_=m_[dist(m_)[0]>HALF+6]
                if len(m_): P=np.concatenate([m_+o_ for o_ in((-1.5,-1.5),(1.5,-1.5),(-1.5,1.5),(1.5,1.5))]); u_=np.arange(len(m_)); L_=len(m_); lay(g,np.c_[P,np.full(len(P),.03)],np.concatenate([np.stack([u_,u_+L_,u_+2*L_],1),np.stack([u_+L_,u_+3*L_,u_+2*L_],1)]),mats['lake' if wet else 'tar'],P[:,:2]/(40 if wet else 10.5))
                continue
            I=ears(q); lay(g,np.c_[q,np.full(len(q),.004)],I,mats['tar' if circ.K else 'conc'],q/10.5)
    if circ.T=='darley': # the old airfield's concrete beside the straights
        f=circ.K['fin']; [strip(beside(a-f,b-f,wd),ww,mats['tar']) for a,b,wd,ww in((1600,2000,-22,17),(660,1190,-22,11))]
    # low earth bank behind the long tyre walls, as in the photographs
    for tg,p in poly('barrier','tyres'):
        if circ.K: continue
        p,st=dens(p,4)
        if len(p)*4<75: continue
        d,j=dist(p); e=np.gradient(p,axis=0); e/=np.linalg.norm(e,axis=1)[:,None]; nn=np.stack([-e[:,1],e[:,0]],1); away=np.sign(((p-C[j])*nn).sum(1).mean()); R=[(1.2,-.03),(3,.9),(4.6,1.15),(6.2,.9),(9,-.05)]; c=len(p); up=np.clip(np.minimum(np.arange(c),np.arange(c)[::-1])/3,0,1)
        P=np.stack([np.c_[p+nn*away*w,np.where(h>0,h*up,h)] for w,h in R],1); 
        if dist(P[:,:,:2].reshape(-1,2))[0].min()<HALF+4: continue
        globals()['BANK_'].append(p[3:-3]+nn[3:-3]*away*4.6)
        m=len(R); P=P.reshape(-1,3); a=(np.arange(c-1)[:,None]*m+np.arange(m-1)).ravel(); I=np.concatenate([np.stack([a,a+1,a+m],1),np.stack([a+1,a+m+1,a+m],1)]); lay(g,P,I,mats['grass'],P[:,:2]*GR)
    lo=C.min(0)-140; hi=C.max(0)+140; hi=lo+np.ceil((hi-lo)/14)*14; far=1500; vv=25 if circ.HILLS else 0
    for x0,x1,y0,y1 in((lo[0]-far,hi[0]+far,lo[1]-far,lo[1]+vv),(lo[0]-far,hi[0]+far,hi[1]-vv,hi[1]+far),(lo[0]-far,lo[0]+vv,lo[1],hi[1]),(hi[0]-vv,hi[0]+far,lo[1],hi[1])):
        a=np.linspace(x0,x1,int((x1-x0)/(120 if not circ.HILLS else 45))+2); b=np.linspace(y0,y1,int((y1-y0)/(120 if not circ.HILLS else 45))+2); X,Y=np.meshgrid(a,b,indexing='ij'); r,c=X.shape; P=np.stack([X,Y,np.full_like(X,-.02 if not circ.HILLS else -1.2)],2).reshape(-1,3); q=(np.arange(r-1)[:,None]*c+np.arange(c-1)).ravel(); lay(g,P,np.concatenate([np.stack([q,q+c,q+1],1),np.stack([q+c,q+c+1,q+1],1)]),mats['grass'],P[:,:2]*GR)
    W=[];I=[];o=0
    for P,J in solid: W.append(P); I.append(J+o); o+=len(P)
    I=np.vstack(I); assert list(g.d)[0]==kerbM[:3]; write('SM_'+circ.PX+'_Ground',g,(np.vstack(W),I,np.zeros(len(I),int)),cast=False); np.save(circ.D+'kerbs.npy',np.stack([K[-1],K[1]])); return {s:[(int(r[0]),len(r)) for r in runs(K[s])] for s in K}
WALL=[]
def banked(q): return bool(BANK_) and np.hypot(*(np.vstack(BANK_)-q).T).min()<4.4
def wall(p,h,th):
    p=np.asarray(p,float); e=np.gradient(p,axis=0); e/=np.linalg.norm(e,axis=1)[:,None]+1e-9; nn=np.stack([-e[:,1],e[:,0]],1); WALL.append((np.stack([np.c_[p-nn*th/2,np.full(len(p),-.5)],np.c_[p-nn*th/2,np.full(len(p),h)],np.c_[p+nn*th/2,np.full(len(p),h)],np.c_[p+nn*th/2,np.full(len(p),-.5)]],1)+np.c_[p*0,circ.hz(p)][:,None]))
def rect(g): # smallest rectangle round a footprint: centre, length, width, angle of the long side
    b=None
    for i in range(len(g)-1):
        v=g[i+1]-g[i]; a=np.arctan2(v[1],v[0]); R=np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]); q=g@R.T; lo,hi=q.min(0),q.max(0); s=hi-lo
        if b is None or s[0]*s[1]<b[0]: b=(s[0]*s[1],((lo+hi)/2)@R,s,a)
    _,c,s,a=b; return (c,s[0],s[1],np.degrees(a)) if s[0]>=s[1] else (c,s[1],s[0],np.degrees(a)+90)
def along(bag,name,lod,p,size,z=0,side=0,every=None):
    p,st=dens(p,size); m=(p[1:]+p[:-1])/2; d=np.diff(p,axis=0)
    for i,(q,v) in enumerate(zip(m,d)): bag.part(name if isinstance(name,str) else name[i%len(name)],lod,(*q,z),np.degrees(np.arctan2(v[1],v[0])),(st/size,1,1))
def barriers():
    g=Bag(2); cnt=dict(tyres=0,rail=0,fence=0); T=[]
    for tg,p in poly('barrier'):
        d=dist(dens(p,3)[0])[0]
        if d.min()>150: continue
        kind=tg['barrier']
        if d.min()<HALF+1.3: p=dens(p,2)[0]; d,j=dist(p); p=p+(p-C[j])/d[:,None]*np.maximum(HALF+1.3-d,0)[:,None]; d=dist(p)[0]; assert d.min()>HALF+1.2 # room for the kerb
        q,st=dens(p,.63 if kind=='tyres' else 3.47 if kind=='guard_rail' else 2.74); wp=dens(p,6)[0]
        if kind=='tyres':
            dq=dist(q)[0]
            for a,z in zip(q,dq): g.part('SM_Tyrewall_02',4 if z<42 else 5,(*a,0),rng.uniform(0,360),(1,1,rng.uniform(.93,1.03)))
            cnt['tyres']+=len(q); T.append(q); wall(wp,1.1,.7)
        elif kind=='guard_rail': along(g,'SM_Guardrail_01C_mid',0,p,3.47); cnt['rail']+=len(q); wall(wp,1.2,.3)
        else: along(g,'SM_Net_Rust_01',1 if d.min()<32 else 2,p,2.74); cnt['fence']+=len(q); (wall(wp,1.6,.2) if d.min()<70 else None)
    # red and white blocks in front of the tyres where a bike would run off
    for s,side,m in((352,-1,9),(500,-1,7),(660,1,5),(1395,-1,9),(1790,1,6),(1845,-1,6),(2090,-1,8)) if not circ.K else [((a+b)//2,-s_,7) for a,b,s_ in COR if b-a>45]:
        at=C[s]+n[s]*side*30; q=min(T,key=lambda q:((q-at)**2).sum(1).min()); j=((q-at)**2).sum(1).argmin(); 
        if dist(q[j])[0][0]>70: continue
        a=q[max(j-int(m*3),0):j+int(m*3)]; a,_=dens(a,1); d,jj=dist(a); a=a+(C[jj]-a)/d[:,None]*1.25; along(g,('SM_Tyrewall_Covered_02_Mid_Red','SM_Tyrewall_Covered_02_Mid_White'),1,a,3.75); wall(dens(a,6)[0],.95,1.4)
    for s,side in((321,-1),(1332,-1),(2030,-1)) if not circ.K else [(a,-s_) for a,b,s_ in COR if abs(k[np.arange(a,b)%N].sum())>1.4]: # braking boards
        for m in(150,100,50): q=C[(s-m)%N]+n[(s-m)%N]*side*(HALF+2.7); a=np.degrees(np.arctan2(*t[(s-m)%N][::-1])); g.part(f'SM_Vertical_Sign_{m}',0,(*q,0),a+90)
    for s,w in((6,-HALF-3.1),): g.part('SM_SNE_semaphore_01',0,(*(C[s]+n[s]*w),0),np.degrees(np.arctan2(*t[s][::-1])))
    if circ.K: # low field hedges from the photographs
        for p in DR.LOW:
            q=dens(p,4.5)[0]; ok=dist(q)[0]>circ.K['wall']+5
            for a_,b_ in zip(np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])==1),np.flatnonzero(np.diff(np.r_[0,ok.astype(int),0])==-1)):
                if b_-a_>3: along(g,'SM_Country_hedge_mid',1,q[a_:b_],4.5); cnt['hedge']=cnt.get('hedge',0)+b_-a_
    write('SM_'+circ.PX+'_Barriers',g); return cnt,T
BLD=[]
def free(q,r): return not any(np.hypot(*(q-b))<z/2+r for b,z in BLD)
def dressing(g): # awnings, a row of vans on Darley's old runway, marshal posts
    m=0; F=circ.K['fin']; W0=circ.K['wall']; sp=[]
    if 'row' in DR.K:
        a,b,w=DR.K['row']
        for s in np.arange(a,b,8.5):
            if rng.random()>.68: continue
            j=int(s-F)%N; q=C[j]+n[j]*(w+rng.uniform(-.6,.6)); y=np.degrees(np.arctan2(*t[j][::-1]))
            if dist(q)[0][0]<W0+8 or not free(q,6): continue
            v=[('SM_Van_001',1),('SM_camper_002',1),('SM_caravan_01',1),('SM_Van_002',1)][rng.integers(4)]; g.part(*v,(*q,.01),y+180*rng.integers(2)+rng.normal(0,3)); m+=1; sp.append(q)
            if rng.random()<.6: g.part('SM_PaddockTents',2,(*(q-n[j]*5.4),.01),y); m+=1
    for p in DR.PAD: # awnings between the vans
        lo,hi=p.min(0),p.max(0)
        for q in rng.uniform(lo,hi,(60,2)):
            if inside(q[None],np.vstack([p,p[:1]]))[0] and dist(q)[0][0]>W0+10 and free(q,7) and all(np.hypot(*(q-z))>14 for z in sp) and len(sp)<14: g.part('SM_PaddockTents',2,(*q,.01),rng.uniform(0,360)); sp.append(q); m+=1
    mp=[((a+b)//2,-s) for a,b,s in COR]; L_=sorted(a for a,_ in mp); mp+=[((a+((b-a)%N)//2)%N,1) for a,b in zip(L_,L_[1:]+L_[:1]) if (b-a)%N>420]; done=[]
    for s,sd in mp:
        for w in(W0+11.5,W0+15,W0+19):
            q=C[s%N]+n[s%N]*sd*w
            if dist(q)[0][0]>=W0+10 and free(q,5) and not any(inside(q[None],np.vstack([p,p[:1]]))[0] for p in DR.PAD) and all(np.hypot(*(q-z))>60 for z in done): 
                f=C[s%N]-q; g.part('SM_SNE_Marshall_Booth_02',1,(*q,0),float(np.degrees(np.arctan2(f[1],f[0])))-90); done.append(q); break
    print('awnings and vans',m,'marshal posts',len(done)); return m
def buildings():
    g=Bag(3); used=[]
    for tg,p in poly('building'):
        c,L,W,a=rect(p); d=dist(p)[0].min()
        if d>950: continue
        sm=L<6; name,lod=('SM_SNE_Marshall_Booth_02',0) if sm else ('SM_Hangar_01',0) if tg['building']=='hangar' or L>55 and d>300 else ('SM_SNE_Building_02',0) if tg.get('building:levels')=='3' else ('SM_SNE_Paddock_02',0) if L>50 else ('SM_SNE_Paddock_03',0) if L>30 else ('SM_SNE_Building_03',0) if L>18 else ('SM_SNE_Building_05',1) if L*W>90 else ('SM_SNE_Building_04',0)
        o=load(name)[0][lod]['P']/100; sx,sy=np.ptp(o,0)[:2]; tn=0
        if sy>sx: sx,sy=sy,sx; tn=90
        fx,fy=np.clip(L/sx,.6,1.6),np.clip(W/sy,.6,1.6); 
        if name=='SM_Hangar_01': fx,fy=L/sx,W/sy
        fz=np.clip((fx*fy)**.5,.85,1.25); sc=(fy,fx,fz) if tn else (fx,fy,fz); yaw=a-tn; f=C[dist(c)[1][0]]-c
        if ((np.array([-np.sin(np.radians(a)),np.cos(np.radians(a))]))@f)*FRONT.get(name,1)<0: yaw+=180
        g.part(name,lod,(*c,0),yaw,sc,True); used.append((name,c.round().tolist(),round(L),round(W),round(d))); BLD.append((c,max(L,W)))
        if d<120: u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); wall(np.stack([c-u*L/2,c+u*L/2]),3,W)
    big=[p for tg,p in poly('amenity','parking') if 200<np.linalg.norm(np.diff(p,axis=0),axis=1).sum() and dist(p)[0].min()<120]; V=[('SM_Van_001',1,.17),('SM_camper_002',1,.14),('SM_caravan_01',1,.14),('SM_camper_001',2,.1),('SM_cargroup02a',1,.16),('SM_cargroup01b',1,.16),('SM_cargroup_02b',1,.13)]; nv=0
    if circ.K: big+=[np.vstack([p,p[:1]]) for p in DR.PAD if not any(np.hypot(*(p.mean(0)-q.mean(0)))<40 for q in big)]
    for p in big:
        c,L,W,a=rect(p); u=np.array([np.cos(np.radians(a)),np.sin(np.radians(a))]); v=np.array([-u[1],u[0]]); lane=np.array([c+u*x+v*y for x in np.arange(-L/2+6,L/2-4,11.5) for y in np.arange(-W/2+7,W/2-5,13)]); ok=inside(lane,p)&(dist(lane)[0]>22)
        for q in lane[ok]:
            if any(np.hypot(*(q-b))<s/2+8 for b,s in BLD) or rng.random()>.62: continue
            i=rng.choice(len(V),p=[x[2] for x in V]); g.part(V[i][0],V[i][1],(*(q+rng.uniform(-.8,.8,2)),.01),a+90*(rng.random()<.0)+180*rng.integers(2)+rng.normal(0,2.5)+90); nv+=1
    if circ.K: nv+=dressing(g)
    for s,w in((300,-34),(1420,-30),(2235,18)) if not circ.K else ((N//4,-24),(N*2//3,-24)): 
        q=C[s]+n[s]*w
        if not any(np.hypot(*(q-b))<z/2+5 for b,z in BLD): g.part('SM_ambulance_002',1,(*q,0),float(rng.uniform(0,360)))
    import life; life.life(g,globals())
    write('SM_'+circ.PX+'_Buildings',g); return used,nv
FRONT={}
CON=[('SM_Spruce_Norway_Blb_02',.75,1.0,.27),('SM_Spruce_Norway_Desktop_Forest_Blb_01',.75,1.0,.23),('SM_RedSpruce_Blb',.55,.75,.2),('SM_Spruce_Norway_Blb_01',.6,.78,.2),('SM_FRE_Spruce_White_Blb_01',.9,1.2,.1)] # chosen from a line-up in the game: name, sizes, share
def trees(T):
    g=Bag(1); cnt={}; F=[p for tg,p in O if (tg.get('landuse')=='forest' or tg.get('natural')=='wood')]; S=[p for tg,p in O if tg.get('natural') in('scrub','heath')]; lo,hi=C.min(0)-200,C.max(0)+200; B=np.vstack(T)
    def grid(s): a=np.stack(np.meshgrid(np.arange(lo[0],hi[0],s),np.arange(lo[1],hi[1],s),indexing='ij'),2).reshape(-1,2); return a+rng.uniform(-.38,.38,a.shape)*s
    def put(q,name,sc): g.part(name,0,(*q,-.15),rng.uniform(0,360),sc); cnt[name]=cnt.get(name,0)+1
    def clear(P,m): 
        d=np.concatenate([np.sqrt(((P[i:i+500,None]-B[None,::4])**2).sum(2)).min(1) for i in range(0,len(P),500)]) if len(P) else np.zeros(0); k=d>m
        for b,s in BLD: k&=np.hypot(*(P-b).T)>s/2+5
        return k
    for s,a,b in((5.2,0,95),(9,95,200)):
        P=grid(s); d=np.concatenate([dist(P[i:i+400])[0] for i in range(0,len(P),400)]); P=P[(d>=max(a,26))&(d<b)]; P=P[np.any([inside(P,p) for p in F],0)] if F else P[:0]; P=P[clear(P,7)]
        if not len(P): continue
        e=np.concatenate([np.sqrt(((P[i:i+300,None]-np.vstack([dens(p,6)[0] for p in F])[None])**2).sum(2)).min(1) for i in range(0,len(P),300)])
        for q,z in zip(P,e):
            if z<7 and s<6: put(q,('SM_tree_Blb_3plane_01','SM_tree_Blb_3plane_02')[rng.integers(2)],rng.uniform(.28,.45))
            else: m,lo_,hi_,_p=CON[rng.choice(len(CON),p=[c[3] for c in CON])]; put(q,m,rng.uniform(lo_,hi_))
    if circ.K: # single trees and hedges from the map
        for tg,p in O:
            if tg.get('natural')=='tree': q=p[:1]; z=(.5,.9)
            elif tg.get('natural')=='tree_row': q=dens(p,9)[0]; z=(.45,.8)
            elif tg.get('barrier')=='hedge' and 0: q=dens(p,4)[0]; z=(.15,.25)
            else: continue
            d=dist(q)[0]; q=q[(d>circ.K['wall']+3)&(d<420)]
            for a in q: put(a,('SM_tree_Blb_3plane_01','SM_tree_Blb_3plane_02')[rng.integers(2)],rng.uniform(*z))
    if circ.K: # hedgerow trees and edge bushes from the photographs
        F_=circ.K['fin']; ctr=C.mean(0)
        for p in DR.TALL:
            q=dens(p,7)[0]; q=q+rng.uniform(-1.5,1.5,q.shape); q=q[dist(q)[0]>circ.K['wall']+6]
            for a in q: put(a,('SM_tree_Blb_3plane_01','SM_tree_Blb_3plane_02')[rng.integers(2)],rng.uniform(.28,.5))
        for a,b in DR.K['bushes']:
            s=a
            while s<b:
                j=int(s-F_)%N; q=C[j]+n[j]*rng.uniform(circ.K['wall']+5.5,circ.K['wall']+9); s+=rng.uniform(7,24)
                if dist(q)[0][0]>circ.K['wall']+5 and free(q,3): put(q,('SM_tree_Blb_3plane_01','SM_tree_Blb_3plane_02')[rng.integers(2)],rng.uniform(.13,.27)); cnt['bush']=cnt.get('bush',0)+1
    P=grid(6.5); 
    if S: P=P[np.any([inside(P,p) for p in S],0)]; P=P[(dist(P)[0]>24) if len(P) else []]; P=P[clear(P,7)]; [put(q,'SM_tree_Blb_3plane_01',rng.uniform(.2,.4)) for q in P]
    c=(C.min(0)+C.max(0))/2
    for r,h in((760,1.0),(1150,1.25)): # hedgerows and woods on the skyline
        m=int(2*np.pi*r/172)
        for i in range(m): a=2*np.pi*(i+.5*(r>900))/m; g.part('SM_Treeline_02',0,(*(c+r*np.array([np.cos(a),np.sin(a)])),-.4),np.degrees(a)+90,(1.06,1,h*rng.uniform(.55,.9)))
    write('SM_'+circ.PX+'_Trees',g); return cnt
def solidwall():
    W=[];I=[];o=0
    for q in WALL:
        c=len(q); P=q.reshape(-1,3); a=(np.arange(c-1)[:,None]*4+np.arange(3)).ravel(); J=np.concatenate([np.stack([a,a+1,a+4],1),np.stack([a+1,a+5,a+4],1),[[0,1,2],[0,2,3]],np.array([[0,2,1],[0,3,2]])+4*(c-1)]); J=np.asarray(J)
        ctr=(q[:-1].mean(1)+q[1:].mean(1))/2; f=np.cross(P[J[:,1]]-P[J[:,0]],P[J[:,2]]-P[J[:,0]]); mid=P[J].mean(1); seg=np.r_[np.tile(np.repeat(np.arange(c-1),3),2),0,0,c-2,c-2]; b=(f*(mid-ctr[seg])).sum(1)<0; J[b]=J[b][:,[0,2,1]]; W.append(P*100); I.append(J+o); o+=len(P)
    W=np.vstack(W); I=np.vstack(I); g=Bag(1); m=conc; g.add(m[:3],W,np.tile([[127,0,0,127,0,0,127,127]],(len(W),1)),np.zeros((len(W),1,2)),None,I[:,[0,2,1]],m[3]); write('SM_'+circ.PX+'_Walls',g,(W,I,np.zeros(len(I),int)),cast=False,complex_=True); return len(WALL),len(I),round(float(min(dist(q[:,:,:2].reshape(-1,2))[0].min() for q in WALL)),2)
if __name__=='__main__':
    print('kerbs',ground()); c,T=barriers(); print('barriers',c); b,nv=buildings(); print('vehicles',nv); [print('  ',x) for x in b]; print('trees',trees(T)); print('walls (runs, triangles, nearest to centre line m)',solidwall())
    import json; json.dump(LOG,open(circ.D+'parts.json','w'))
    np.savez(circ.D+'scene.npz',C=C,T=np.vstack(T),W=np.vstack([w[:,0,:2] for w in WALL]))
