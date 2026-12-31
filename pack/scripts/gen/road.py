# road.py: Pembrey's tarmac, white edge lines and grass as one static mesh (clone of SM_SNE_Runnable) with working collision
import os,sys,circ; import numpy as np, struct
from mz import *; from tag import get; import col, hdr
from pem import build,geo,HALF
RUN='trk/ride5/Content/assets/graphics/environments/Snetterton/Runnable/SM_SNE_Runnable'; OUT=circ.OUT; ORG=np.array([65000.,60000.,3600.])
def hilly():
    "road ribbon, edge lines, grass verge and a ground grid that is fine beside the road; all from the scanned heights"
    X,L,_,_=build(); t,n,k=geo(X); N=len(X); V=[];UV=[];TX=[];S=[[],[],[]]; H=HALF
    def strip(ws,dz,us,vs,sec,step=1,ex=True):
        i=np.arange(0,N,step); base=sum(len(v) for v in V); m=len(ws); c=len(i); dz=np.broadcast_to(dz,(m,))
        P=np.stack([np.c_[X[i]+n[i]*w_,(circ.road(i,w_) if ex or abs(w_)<H+3.3 else circ.hz(X[i]+n[i]*w_))+z_] for w_,z_ in zip(ws,dz)],1); P=np.concatenate([P,P[:1]],0); q=np.r_[i,N].astype(float); u=np.broadcast_to(np.array(us)[None],(c+1,m)); v=np.broadcast_to((q*vs)[:,None],(c+1,m)); V.append(P.reshape(-1,3)*100)
        UV.append(P[:,:,:2].reshape(-1,2) if sec==2 else np.stack([u,v],2).reshape(-1,2)); TX.append(np.tile([[1.,0.]],(len(P)*m,1)) if sec==2 else np.repeat(np.vstack([n[i],n[i[:1]]]),m,0)); a=(np.arange(c)[:,None]*m+np.arange(m-1)[None]).ravel()+base; b=a+1; d=a+m; e=d+1; S[sec].append(np.concatenate([np.stack([a,b,d],1),np.stack([b,e,d],1)]))
    st=1 if N<2000 else 2; w=np.linspace(-H,H,7); strip(w,0,(w+H)/10.5+.4,-1/10.3,0,st)
    for sd in(-1,1):
        a=sd*(H-.25); strip(sorted((a-.09,a+.09)),.006,(0,.5),-.35,1,st)
        strip(sorted(sd*np.array([H-.3,H+1.5,H+3.2,H+5,H+6.6])),[-.02,-.02,-.02,-.02,-.07][::sd],(0,)*5,1,2,st,False)
    G_=14; F_=5; lo=X.min(0)-140; hi=X.max(0)+140; g=[np.arange(lo[a],hi[a]+G_,G_) for a in(0,1)]; r,c=len(g[0]),len(g[1]); ctr=np.stack(np.meshgrid(g[0][:-1]+G_/2,g[1][:-1]+G_/2,indexing='ij'),2); D_=np.array([np.sqrt(((X[None,::4]-q[:,None])**2).sum(2)).min(1) for q in ctr]); fine=D_<(26 if N<3000 else 21)
    def under(P): # ground height, pushed below the road and the inner verge
        z=circ.hz(P)-.02; d=np.concatenate([np.sqrt(((q[:,None]-X[None,::2])**2).sum(2)).min(1) for q in np.array_split(P,max(1,len(P)//1500))]); return z-np.where(d<H+2.4,.4,0)
    base=sum(len(v) for v in V); K={}; P=[]; T_=[]
    def vid(i,j): # i,j in fifths of a coarse cell
        if (i,j) not in K: K[i,j]=len(P); P.append((i,j))
        return K[i,j]
    for i in range(r-1):
        for j in range(c-1):
            f=1 if fine[i,j] else F_
            for a in range(0,F_,f):
                for b in range(0,F_,f): A=[vid(i*F_+a+x,j*F_+b+y) for x,y in((0,0),(f,0),(0,f),(f,f))]; T_+=[(A[0],A[1],A[2]),(A[1],A[3],A[2])]
    P=np.array(P); Q=lo+P*(G_/F_); z=under(Q); I={tuple(p):q for q,p in enumerate(P.tolist())} # no cracks: fine points on a coarse edge follow that edge
    for (i,j),q in I.items():
        for ax in(0,1):
            o=(i,j)[ax]; p=(i,j)[1-ax]
            if p%F_==0 and o%F_:
                ca,cb=(o//F_,p//F_); cells=[(ca,cb),(ca,cb-1)] if ax==0 else [(cb,ca),(cb-1,ca)]
                if any(not(0<=x<r-1 and 0<=y<c-1) or not fine[x,y] for x,y in cells):
                    e0=(o//F_*F_,p) if ax==0 else (p,o//F_*F_); e1=(e0[0]+F_,p) if ax==0 else (p,e0[1]+F_); f=o%F_/F_; z[q]=z[I[e0]]*(1-f)+z[I[e1]]*f
    V.append(np.c_[Q,z]*100); UV.append(Q); TX.append(np.tile([[1.,0.]],(len(Q),1))); S[2].append(np.array(T_)+base); V=np.vstack(V); S=[np.concatenate(s) for s in S]
    for s in S: z=np.cross(V[s[:,1]]-V[s[:,0]],V[s[:,2]]-V[s[:,0]])[:,2]; f=z>0; s[f]=s[f][:,[0,2,1]]
    return V.astype('<f4'),np.vstack(UV),np.vstack(TX),S
def surface():
    if circ.HILLS: return hilly()
    X,L,_,_=build(); t,n,k=geo(X); N=len(X); V=[];UV=[];TX=[];S=[[],[],[]]
    def strip(ws,z,us,vs,sec,step=1):
        "ribbon along the lap; ws = sideways positions (m, + = right)"
        i=np.arange(0,N,step); base=sum(len(v) for v in V); m=len(ws); c=len(i)
        P=np.concatenate([np.stack([X[i,0]+n[i,0]*w,X[i,1]+n[i,1]*w,np.full(c,z)],1)[:,None] for w in ws],1); P=np.concatenate([P,P[:1]],0) # repeated first row: texture runs on
        q=np.r_[i,N].astype(float); u=np.broadcast_to(np.array(us)[None],(c+1,m)); v=np.broadcast_to((q*vs)[:,None],(c+1,m)); V.append(P.reshape(-1,3)*100); UV.append(np.stack([u,v],2).reshape(-1,2)); TX.append(np.repeat(np.vstack([n[i],n[i[:1]]]),m,0))
        a=(np.arange(c)[:,None]*m+np.arange(m-1)[None]).ravel()+base; b=a+1; d=a+m; e=d+1; S[sec].append(np.concatenate([np.stack([a,b,d],1),np.stack([b,e,d],1)]))
    w=np.linspace(-HALF,HALF,7); strip(w,0,(w+HALF)/10.5+.4,-1/10.3,0)
    for s in(-1,1): a=s*(HALF-.25); strip(sorted((a-.09,a+.09)),.006,(0,.5),-.35,1)
    lo=X.min(0)-140; hi=X.max(0)+140; g=[np.arange(lo[k],hi[k]+14,14) for k in(0,1)]; gx,gy=np.meshgrid(*g,indexing='ij'); base=sum(len(v) for v in V); r,c=gx.shape
    z=np.full_like(gx,-.02) # flat; SM_PEM_Ground carries the grass on to the horizon
    V.append(np.stack([gx,gy,z],2).reshape(-1,3)*100); UV.append(np.stack([gx,gy],2).reshape(-1,2)); TX.append(np.tile([[1.,0.]],(r*c,1)))
    a=(np.arange(r-1)[:,None]*c+np.arange(c-1)[None]).ravel()+base; S[2].append(np.concatenate([np.stack([a,a+c,a+1],1),np.stack([a+c,a+c+1,a+1],1)]))
    V=np.vstack(V); S=[np.concatenate(s) for s in S]
    for s in S: # every triangle faces up the way the game's own do (cross product pointing down)
        z=np.cross(V[s[:,1]]-V[s[:,0]],V[s[:,2]]-V[s[:,0]])[:,2]; f=z>0; s[f]=s[f][:,[0,2,1]]
    return V.astype('<f4'),np.vstack(UV),np.vstack(TX),S
def render(b,D,V,UV,TX,S):
    b=bytearray(b); nv,o=D['pos']; n=len(V); assert n<=nv,(n,nv); P=np.tile(V[:1],(nv,1)); P[:n]=V; b[o:o+12*nv]=P.astype('<f4').tobytes()
    T=np.zeros((nv,8),'i1'); T[:,[3,6,7]]=127; T[:n,0]=np.round(TX[:,0]*127); T[:n,1]=np.round(TX[:,1]*127); b[D['tan'][2]:D['tan'][2]+8*nv]=T.tobytes()
    nt,full,(e,c,uo)=D['uv']; U=np.zeros((nv,nt,2),'<f4'); U[:n]=UV[:,None]; road=np.zeros(n,bool); road[np.unique(S[0])]=1
    U[:n,1]=UV*[.88,1.03]; U[:n,4]=0; U[:n,5]=U[:n,1]; U[:n,6]=U[:n,1]; g=np.unique(S[2]); U[g]=UV[g][:,None]*GR; b[uo:uo+8*nt*nv]=U.tobytes()
    tot=c0=D['ib'][0][1][1]//4; k=0; so=D['sec_at']; I=np.zeros(tot,'<u4'); R_=np.zeros(tot,'<u4')
    for i,s in enumerate(S): f=s.ravel(); struct.pack_into('<iIIII',b,so+36*i,i,k,len(s),int(s.min()),int(s.max())); I[k:k+len(f)]=f; R_[k:k+len(f)]=f[::-1]; k+=len(f)
    assert k<=tot; r=R(bytes(b),0); r.o=D['ib'][0][1][2]-12
    for j in range(5):
        w=r.u('I'); e,c,o=r.bulk(); r.u('I'); A=[I,R_,I,R_][j] if j<4 else np.concatenate([I.reshape(-1,3)[:,[0,1,2,0,1,1,2,2,0,0,1,2]].ravel()]); assert w==1 and len(A)==c//4,(w,c,len(A)); b[o:o+c]=A.astype('<u4').tobytes()
    return b
def collide(b,V,S):
    b=bytearray(b); D=col.parse(b); T=np.concatenate([S[0],S[2]]); M=np.r_[np.zeros(len(S[0]),int),np.full(len(S[2]),2)]; u,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3)[:,[0,2,1]]; W=V[u]; assert (np.cross(W[T[:,1]]-W[T[:,0]],W[T[:,2]]-W[T[:,0]])[:,2]>0).all(); # solid side faces up, opposite to the drawn mesh
    assert len(W)<=D['nv'] and len(T)<=D['nt'],(len(W),len(T)); lo=W[T].min(1); hi=W[T].max(1); mid=(lo+hi)/2
    order=[]; B=[]; Q=[]
    def split(ix,k): # k near-equal groups along the longest side
        if k==1: return [ix]
        e=np.ptp(mid[ix],0).argmax(); ix=ix[np.argsort(mid[ix,e],kind='stable')]; h=len(ix)//2; return split(ix[:h],k//2)+split(ix[h:],k//2)
    def page(ix):
        p=len(B); B.append(None); Q.append(None); bx=np.empty((6,4)); bx[:3]=3.4e38; bx[3:]=-3.4e38; q=[0]*4
        for j,g in enumerate(split(ix,4) if len(ix)>=4 else [ix]):
            bx[:3,j]=lo[g].min(0)-.05; bx[3:,j]=hi[g].max(0)+.05
            if len(g)<=6: q[j]=(len(order)<<5)|((len(g)-1)<<1)|1; order.extend(g.tolist())
            else: q[j]=112*page(g)
        for j in range(4):
            if q[j]==0: q[j]=q[0] if q[0]&1 else 1
        B[p]=bx; Q[p]=q; return p
    sys.setrecursionlimit(9999); page(np.arange(len(T))); o=np.array(order); assert len(o)==len(T)==len(set(order)); T=T[o]; M=M[o]; assert len(B)<=D['pages'],(len(B),D['pages'])
    P=np.tile(W[:1],(D['nv'],1)); P[:len(W)]=W; b[D['v']:D['v']+12*D['nv']]=P.astype('<f4').tobytes(); Z=np.zeros((D['nt'],3),'<u2'); Z[:len(T)]=T; Z[len(T):]=T[0]; b[D['t']:D['t']+6*D['nt']]=Z.tobytes(); m=np.zeros(D['nt'],'<u2'); m[:len(T)]=M; b[D['m']:D['m']+2*D['nt']]=m.tobytes()
    a,z=D['remap']; b[a:a+4*D['nt']]=np.arange(D['nt'],dtype='<u4').tobytes(); l=W.min(0)-.05; h=W.max(0)+.05; j=D['r']; struct.pack_into('>4f',b,j+8,*l,0); struct.pack_into('>4f',b,j+24,*h,0); struct.pack_into('>4f',b,j+56,*((h-l)/65535),0)
    pg=np.zeros((D['pages'],28),'>u4'); f=np.array(B,dtype='>f4').reshape(len(B),24); pg[:len(B),:24]=np.frombuffer(f.tobytes(),'>u4').reshape(-1,24); pg[:len(B),24:]=Q; pg[len(B):]=pg[0]; b[D['pg']:D['end']]=pg.tobytes()
    e=D['end']; struct.pack_into('<6f',b,e+4,*l,*h); assert struct.unpack_from('<I',b,e+28)[0]==D['nt']; b[e+32:e+32+D['nt']]=bytes(D['nt']); return b
def ray(b,x,y):
    "drop a ray through my own tree, as the physics would"
    D=col.parse(b); B,p=col.pages(b,D); V=np.frombuffer(b,'<f4',3*D['nv'],D['v']).reshape(-1,3); T=np.frombuffer(b,'<u2',3*D['nt'],D['t']).reshape(-1,3); M=np.frombuffer(b,'<u2',D['nt'],D['m']); st=[0]; best=(-1e9,None); vis=0
    while st:
        q=st.pop(); vis+=1
        for j in range(4):
            if B[q,0,j]<=x<=B[q,3,j] and B[q,1,j]<=y<=B[q,4,j]:
                c=int(p[q,j])
                if c&1==0: st.append(c//112); continue
                for t in range(c>>5,(c>>5)+((c>>1)&15)+1):
                    a,d,e=V[T[t]].astype(float); den=(d[1]-e[1])*(a[0]-e[0])+(e[0]-d[0])*(a[1]-e[1])
                    if den==0: continue
                    l1=((d[1]-e[1])*(x-e[0])+(e[0]-d[0])*(y-e[1]))/den; l2=((e[1]-a[1])*(x-e[0])+(a[0]-e[0])*(y-e[1]))/den
                    if min(l1,l2,1-l1-l2)>=-1e-9: best=max(best,(l1*a[2]+l2*d[2]+(1-l1-l2)*e[2],int(M[t])))
    return best,vis
GR=.02 # grass texture repeats per metre
if __name__=='__main__':
    g=mesh('Terrain/SM_SNE_Terrain'); s=g[2]['sec'][2]; T=g[7][s[1]:s[1]+3*s[2]].reshape(-1,3); a=np.stack([(g[4][T[:,k],:2]-g[4][T[:,0],:2])/100 for k in(1,2)],1); y=np.stack([g[5][T[:,k],0]-g[5][T[:,0],0] for k in(1,2)],1); ok=abs(np.linalg.det(a))>1; G=np.linalg.solve(a[ok],y[ok]); GR=float(np.median(np.linalg.norm(G[:,:,0],axis=1))); print('grass repeats per m',round(GR,4))
    V,UV,TX,S=surface(); print('verts',len(V),'tris',[len(s) for s in S]); q,i,D,b,*_=mesh('Runnable/SM_SNE_Runnable'); P0=q.x[i][0]
    nb=render(b,D,V,UV,TX,S); lo,hi=V.min(0),V.max(0); org=(lo+hi)/2; ext=(hi-lo)/2; old=b''.join(get(P0,'ExtendedBounds.'+k).v for k in('Origin','BoxExtent','SphereRadius')); new=struct.pack('<7f',*org,*ext,float(np.linalg.norm(ext))); c=bytes(b).count(old); at=bytes(b).find(old,D['ib'][0][1][2]); print('bounds copies in tail',c,at); assert c==1; nb[at:at+28]=new
    for k,x in zip(('Origin','BoxExtent','SphereRadius'),(new[:12],new[12:24],new[24:])): get(P0,'ExtendedBounds.'+k).v=x
    q.x[i][1]=bytes(nb); q.x[0][1]=bytes(collide(q.x[0][1],V,S)); X,*_=build(); t,n,k=geo(X); rng=np.random.default_rng(1); bad=0; vi=[]
    for _ in range(1500):
        j=rng.integers(len(X)); w=rng.uniform(-9,9) if not circ.HILLS else rng.uniform(-HALF-12,HALF+12); r,v=ray(q.x[0][1],*((X[j]+n[j]*w)*100)); vi.append(v); d=np.sqrt(((X-(X[j]+n[j]*w))**2).sum(1)).min(); want=(0.,0) if d<HALF-.1 else (-2.,2) if d>HALF+.1 else None
        if circ.HILLS: g_=float(circ.hz((X[j]+n[j]*w)))*100; e_=abs(r[0]-g_); worst=max(globals().get('worst',0),e_); bad+=want is not None and (e_>(6 if d<HALF else 10) or r[1]!=want[1]); continue
        bad+=want is not None and (abs(r[0]-want[0])>.6 or r[1]!=want[1])
    print('test rays 1500, wrong',bad,'worst cm',round(globals().get('worst',0),1),'mean pages visited',np.mean(vi).round(1)); u,d,_=q.build(); E='/Game/assets/graphics/environments/Snetterton/'
    u=hdr.edit(u,{E+'Runnable/SM_SNE_Runnable':E+'Runnable/SM_'+circ.PX+'_Runnable','SM_SNE_Runnable':'SM_'+circ.PX+'_Runnable',E+'Runnable/MI_SNE_Main_Concrete':E+'Runnable/MI_SNE_OverlayLines_White','MI_SNE_Main_Concrete':'MI_SNE_OverlayLines_White',E+'Runnable/MI_SNE_Main_TRS_Sand':E+'Terrain/MI_SNE_Terrain_Grass_06','MI_SNE_Main_TRS_Sand':'MI_SNE_Terrain_Grass_06'})
    os.makedirs(OUT,exist_ok=True); open(OUT+'/SM_'+circ.PX+'_Runnable.uasset','wb').write(u); open(OUT+'/SM_'+circ.PX+'_Runnable.uexp','wb').write(d); z=Pkg(OUT+'/SM_'+circ.PX+'_Runnable','.uasset'); print('reads back',[(z.p.cls(k),z.p.E[k]['name'],z.x[k][0] is not None) for k in range(z.p.ne)],len(u),len(d))
