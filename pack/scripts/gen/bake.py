# bake.py: write one big static mesh (clone of SM_PEM_Runnable's file layout) from any number of placed parts, with its own collision
import os,struct,sys,numpy as np,circ
from mesh import R
from tag import *; import hdr,col
from part import load
TMP='.t'+circ.T; BASE='pemout/SM_PEM_Runnable'; DIR='/Game/assets/graphics/environments/Snetterton/Runnable/'; sys.setrecursionlimit(9999)
class Bag:
    def __init__(s,nt): s.nt=nt; s.d={}; s.dens={}; s.cache={}
    def add(s,mat,P,T,U,C,I,dens=None):
        "mat=(package,object,class); P cm; T 8 signed bytes; U (n,k,2); C rgba or None; I (t,3), drawn side as the game has it"
        U=np.asarray(U,'f4'); U=np.concatenate([U]+[U[:,:1]]*(s.nt-U.shape[1]),1)[:,:s.nt] if U.shape[1]<s.nt else U[:,:s.nt]
        e=s.d.setdefault(mat,[[],[],[],[],[],0]); e[0].append(P.astype('f4')); e[1].append(T.astype('i1')); e[2].append(U); e[3].append(np.full((len(P),4),255,'u1') if C is None else C); e[4].append(np.asarray(I)+e[5]); e[5]+=len(P)
        if dens: s.dens[mat]=dens
    def part(s,name,lod,xyz,yaw,sc=(1,1,1),centre=False):
        xyz=(xyz[0],xyz[1],xyz[2]+float(circ.hz(np.array(xyz[:2],float))))
        k=(name,lod)
        if k not in s.cache:
            O,M=load(name); o=O[min(lod,len(O)-1)]; L=[]
            for m,a,t,lo,hi,*_ in o['sec']: L.append((M[m],lo,hi+1,o['I'][a:a+3*t].reshape(-1,3)-lo))
            s.cache[k]=(o,L)
        o,L=s.cache[k]; a=np.radians(yaw); c,sn=np.cos(a),np.sin(a); sc=np.array(sc if np.ndim(sc) else (sc,)*3,float); P=o['P'].astype(float); 
        if centre: P=P-np.r_[(P.min(0)+P.max(0))[:2]/2,0]
        P=P*sc; Q=np.stack([P[:,0]*c-P[:,1]*sn,P[:,0]*sn+P[:,1]*c,P[:,2]],1)+np.asarray(xyz,float)*100; T=o['T'].astype(float).copy()
        for j in(0,4): x=T[:,j]*c-T[:,j+1]*sn; T[:,j+1]=T[:,j]*sn+T[:,j+1]*c; T[:,j]=x
        T=np.clip(np.round(T),-127,127)
        for M,lo,hi,I in L: s.add(M[:3],Q[lo:hi],T[lo:hi],o['U'][lo:hi],None if o['C'] is None else o['C'][lo:hi],I,M[3])
def lod_bytes(b,bag,cast):
    "one level of detail, laid out like the donor's"
    mats=list(bag.d); V=[];TT=[];UU=[];CC=[];II=[]; sec=[]; nv=ni=0
    for k,m in enumerate(mats):
        P,T,U,C,I,_=bag.d[m]; P=np.vstack(P);I=np.vstack(I)+nv; sec.append((k,ni,len(I),nv,nv+len(P)-1,1,int(cast),0,1)); nv+=len(P); ni+=3*len(I); V.append(P);TT.append(np.vstack(T));UU.append(np.concatenate(U));CC.append(np.vstack(C));II.append(I)
    V=np.vstack(V);T=np.vstack(TT);U=np.concatenate(UU);C=np.vstack(CC);I=np.vstack(II).astype('<u4'); blk=lambda e,a:struct.pack('<II',e,len(a.tobytes())//e)+a.tobytes()
    r=R(b,0); r.o=0; g=r.u('i'); r.o+=16 if g else 0; r.u('BB');r.u('I');r.u('i');r.u('i'); r.o+=16; r.u('i'); r.u('i'); head=b[:r.o]; st=b[r.o:r.o+2]; r.o+=2; k=r.u('i'); r.o+=36*k+4+8; s1=b[r.o:r.o+2]; r.o+=2+8; e,c=r.u('II'); r.o+=e*c; s2=b[r.o:r.o+2]; r.o+=2; nt,n2,full,hi=r.u('4I'); assert full and not hi; r.bulk(); r.bulk(); s3=b[r.o:r.o+2]; r.o+=2; cs,cn=r.u('II'); assert cn==0
    for _ in range(5): r.u('I'); r.bulk(); r.u('I')
    r.o+=12*(k+1); old=r.u('III'); tail=b[r.o:]
    o=[head,st,struct.pack('<i',len(sec)),*[struct.pack('<iIIII4I',*x) for x in sec],struct.pack('<fII',0,0,1),s1,struct.pack('<II',12,nv),blk(12,V.astype('<f4')),s2,struct.pack('<4I',bag.nt,nv,1,0),blk(8,T),blk(8,U.astype('<f4')),s3,struct.pack('<II',4,nv),blk(4,C)]
    f=I.ravel(); rv=np.concatenate([x[::-1] for x in np.split(f,[s[1] for s in sec[1:]])]); ad=I[:,[0,1,2,0,1,1,2,2,0,0,1,2]].ravel()
    for a in(f,rv,f,rv,ad): x=a.astype('<u4').tobytes(); o+=[struct.pack('<III',1,1,len(x)),x,struct.pack('<I',0)]
    tot=V.astype('f4').nbytes+T.nbytes+U.nbytes+C.nbytes+4*f.nbytes+ad.astype('<u4').nbytes; return b''.join(o)+bytes(12*(len(sec)+1))+struct.pack('<III',tot,f.nbytes,2*f.nbytes)+tail,V,mats,nv,ni//3
def collide(b,W,T,M):
    "solid triangles: W corners (cm), T triangles whose cross product points to the solid side's outside, M material number"
    b=bytearray(b); D=col.parse(b); W=np.asarray(W,float); T=np.asarray(T); M=np.asarray(M); u,T=np.unique(T,return_inverse=True); T=T.reshape(-1,3); W=W[u]; assert len(W)<=min(D['nv'],65535) and len(T)<=D['nt'],(len(W),len(T)); lo=W[T].min(1); hi=W[T].max(1); mid=(lo+hi)/2; order=[];B=[];Q=[]
    def split(ix,k):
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
    page(np.arange(len(T))); o=np.array(order); assert len(o)==len(T)==len(set(order)); T=T[o]; M=M[o]; assert len(B)<=D['pages']
    P=np.tile(W[:1],(D['nv'],1)); P[:len(W)]=W; b[D['v']:D['v']+12*D['nv']]=P.astype('<f4').tobytes(); Z=np.zeros((D['nt'],3),'<u2'); Z[:len(T)]=T; Z[len(T):]=T[0]; b[D['t']:D['t']+6*D['nt']]=Z.tobytes(); m=np.zeros(D['nt'],'<u2'); m[:len(T)]=M; b[D['m']:D['m']+2*D['nt']]=m.tobytes()
    a,z=D['remap']; b[a:a+4*D['nt']]=np.arange(D['nt'],dtype='<u4').tobytes(); l=W.min(0)-.05; h=W.max(0)+.05; j=D['r']; struct.pack_into('>4f',b,j+8,*l,0); struct.pack_into('>4f',b,j+24,*h,0); struct.pack_into('>4f',b,j+56,*((h-l)/65535),0)
    pg=np.zeros((D['pages'],28),'>u4'); f=np.array(B,dtype='>f4').reshape(len(B),24); pg[:len(B),:24]=np.frombuffer(f.tobytes(),'>u4').reshape(-1,24); pg[:len(B),24:]=Q; pg[len(B):]=pg[0]; b[D['pg']:D['end']]=pg.tobytes(); e=D['end']; struct.pack_into('<6f',b,e+4,*l,*h); return bytes(b)
def write(name,bag,coll=None,cast=True,complex_=False):
    q=Pkg(BASE,'.uasset'); b=q.x[1][1]; P0=q.x[1][0]; new,V,mats,nv,nt=lod_bytes(b,bag,cast); lo,hi=V.min(0),V.max(0); org=(lo+hi)/2; ext=(hi-lo)/2
    old=b''.join(get(P0,'ExtendedBounds.'+k).v for k in('Origin','BoxExtent','SphereRadius')); nb=struct.pack('<7f',*org,*ext,float(np.linalg.norm(ext))); i=new.rfind(old); assert i>len(new)-400; new=new[:i]+nb+new[i+28:]
    for k,x in zip(('Origin','BoxExtent','SphereRadius'),(nb[:12],nb[12:24],nb[24:])): get(P0,'ExtendedBounds.'+k).v=x
    if coll is None: z=lo[2]-5000; coll=(np.array([[0,0,z],[100,0,z],[0,100,z]]),np.array([[0,1,2]]),np.array([0]))
    q.x[1][1]=new; q.x[0][1]=collide(q.x[0][1],*coll)
    u=hdr.edit(q.p.u,{DIR+'SM_PEM_Runnable':DIR+name,'SM_PEM_Runnable':name} if DIR+'SM_PEM_Runnable' in q.p.N else {'SM_PEM_Runnable':name},['CollisionTraceFlag','ECollisionTraceFlag','CTF_UseComplexAsSimple']) 
    u,at=hdr.addimp(u,[(p,o,c,'/Script/Engine') for p,o,c in mats],{1:list(range(len(mats)))}); open(TMP+'.uasset','wb').write(u); open(TMP+'.uexp','wb').write(q.p.d); z=Pkg(TMP,'.uasset') # reopen with the new name table
    import copy; z.x=[[l,t] for l,t in q.x]; SM=get(z.x[1][0],'StaticMaterials'); e0=SM.v[0]; L=[]
    for j,m in enumerate(mats):
        e=copy.deepcopy(e0); get(e,'MaterialInterface').v=struct.pack('<i',at[j]); d=[x for x in get(e,'UVChannelData').v if x.name=='LocalUVDensities']
        for x,y in zip(d,bag.dens.get(m) or [500.]*4): x.v=struct.pack('<f',y)
        L.append(e)
    SM.v[:]=L
    b=z.x[1][1]; assert struct.unpack_from('<i',b,len(b)-4-36*3)[0]==3; t=b[len(b)-36*3:]; ent=t[4:12]; o=b[:-4-36*3]+struct.pack('<i',len(mats)) # the list is stored a second time at the very end
    for j,m in enumerate(mats): o+=struct.pack('<i',at[j])+ent+struct.pack('<ii4f',1,0,*(bag.dens.get(m) or [500.]*4))
    z.x[1][1]=o
    if complex_:
        t=T(); t.name='CollisionTraceFlag'; t.type='ByteProperty'; t.ai=0; t.st='ECollisionTraceFlag'; t.extra=z.t.raw('ECollisionTraceFlag'); t.guid=b'\0'; t.v=z.t.raw('CTF_UseComplexAsSimple'); z.x[0][0].append(t)
    u,d,_=z.build(); open(f'{circ.OUT}/{name}.uasset','wb').write(u); open(f'{circ.OUT}/{name}.uexp','wb').write(d); os.remove(TMP+'.uasset'); os.remove(TMP+'.uexp'); w=Pkg(f'{circ.OUT}/{name}','.uasset')
    from part import load as ld; O,M=ld(f'{circ.OUT}/{name}.uasset'); assert len(O)==1 and len(O[0]['I'])==3*nt and O[0]['I'].max()==nv-1; assert len(O[0]['P'])==nv and [m[1] for m in M]==[m[1] for m in mats]; print(name,'corners',nv,'triangles',nt,'materials',len(mats),'MB',round(len(d)/1e6,1),'reads back OK')
