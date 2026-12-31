# life.py: race-day dressing for the five extra circuits: spectators where people really watch, fences, boards, stands, marshals, gazebos, parked cars, rough grass
# metres after the finish; side -1 = left, +1 = right of the direction of travel. Places from the circuits' own visitor pages and maps.
import numpy as np, circ
from part import load
Z=dict(
 mallory=dict(crowd=[(1945,2069,-1,1.1),(4,150,-1,1.0),(1585,1672,-1,1.2),(1035,1112,-1,.8),(1705,1775,1,.5),(1205,1262,-1,.5)],cars=[(690,850,-1),(300,390,-1)],stand=[('SM_tribune_02',2010,-1),('SM_tribune_02',45,-1)],boards=[(1950,2060,-1),(6,110,-1),(2020,2062,1),(330,400,-1),(1600,1645,-1),(1040,1075,1),(1225,1265,-1)],tower=(2050,1),big=[(200,-1),(900,-1)]),
 pem=dict(crowd=[(300,420,-1,1.2),(2255,2338,-1,.9),(1335,1430,-1,.8),(2045,2140,-1,.7),(470,560,-1,.6)],cars=[(2140,2230,-1),(1180,1300,-1)],stand=[('SM_tribune_02',60,-1)],boards=[(2240,2335,-1),(6,110,-1),(330,385,-1),(1350,1400,-1),(2060,2120,-1),(470,520,-1)],tower=(2330,1),big=[(200,-1),(1500,-1)]),
 darley=dict(crowd=[(215,290,-1,.8),(1665,1755,-1,1.0),(2150,2285,-1,.6),(460,560,-1,.35),(1330,1420,-1,.45),(815,880,-1,.3)],cars=[(900,1000,-1)],stand=[],boards=[(2180,2285,-1),(6,70,-1),(230,280,-1),(1690,1745,-1),(1370,1405,1),(830,870,-1)],tower=(2275,1),big=[]),
 lydden=dict(crowd=[(1370,1455,-1,1.0),(4,90,-1,1.5),(150,335,-1,1.0),(925,1012,-1,.8),(1240,1318,-1,.8)],cars=[(345,470,-1),(1040,1160,-1)],stand=[],boards=[(1380,1455,-1),(5,95,-1),(180,250,-1),(290,340,-1),(945,1000,-1),(1255,1310,-1),(660,720,1)],tower=(1450,-1),big=[(480,-1)]),
 anglesey=dict(crowd=[(1605,1712,-1,1.0),(1845,1970,-1,1.0),(405,512,-1,.8),(2605,2695,-1,.7),(3225,3290,1,.6),(1535,1590,1,.5)],cars=[(1975,2060,-1),(520,600,-1)],stand=[('SM_tribune_02',3262,1)],boards=[(3225,3290,1),(6,70,1),(430,490,-1),(1625,1690,-1),(1870,1945,-1),(2625,2680,-1),(2140,2200,1)],tower=(20,-1),big=[(100,1)]))
AD=['Motul','Bridgestone','Dainese','Arai','Michelin','Shoei','DID','Brembo','Castrol']
def life(g,S):
    T=circ.T; K=Z[T]; C,n,t,N,HALF,dist,BLD,LOG=(S[x] for x in('C','n','t','N','HALF','dist','BLD','LOG')); r=np.random.default_rng(7); W=np.vstack([w[:,:,:2].mean(1) for w in S['WALL']]); cnt={}
    veh=np.array([(x,y) for m,x,y in LOG if any(z in m.lower() for z in('van','camper','car','ambul','tents','marsh'))] or [(9e9,9e9)]); used=[]; built=[(b,s) for b,s in BLD]
    grd=np.arange(N)
    r2=np.random.default_rng(11)
    def add(name,lod,q,yaw,sc=(1,1,1),z=0.,v=None):
        cnt[name]=cnt.get(name,0)+1
        if 'Pose' in name: # mixed clothes: one of the colour variants of the crowd material
            v=int(r2.integers(11)) if v is None else v; k=f'{name}#{v}'
            if (k,lod) not in g.cache:
                O,M=load(name); o=O[min(lod,len(O)-1)]; vr=lambda m:(m[0]+f'_c{v}',m[1]+f'_c{v}')+tuple(m[2:]) if '_LODA' in m[1] else m
                g.cache[(k,lod)]=(o,[(vr(M[m]),lo,hi+1,o['I'][a:a+3*t].reshape(-1,3)-lo) for m,a,t,lo,hi,*_ in o['sec']])
            name=k
        g.part(name,lod,(q[0],q[1],z),yaw,sc)
    # where there is tarmac or concrete: no grass clumps there
    O_,M_=load(f"{S['circ'].OUT if T!='pem' else 'pemout'}/SM_{circ.PX}_Ground.uasset"); o_=O_[0]; lo_=C.min(0)-90; HG=np.zeros(tuple(((C.max(0)+90-lo_)*2).astype(int)+2),bool)
    for m,a,c,*_ in o_['sec']:
        if any(w in M_[m][1].lower() for w in('grass','lake')): continue
        X=o_['P'][o_['I'][a:a+3*c]].reshape(-1,3,3)[:,:,:2]/100; L_=np.ptp(X,1).max(1)
        for x in X[L_<400]:
            a0=np.maximum(((x.min(0)-lo_)*2).astype(int)-1,0); a1=np.minimum(((x.max(0)-lo_)*2).astype(int)+2,HG.shape)
            if (a1<=a0).any(): continue
            gx,gy=np.meshgrid(np.arange(a0[0],a1[0])/2+lo_[0],np.arange(a0[1],a1[1])/2+lo_[1],indexing='ij'); e=[(x[(i+1)%3,0]-x[i,0])*(gy-x[i,1])-(x[(i+1)%3,1]-x[i,1])*(gx-x[i,0]) for i in range(3)]; HG[a0[0]:a1[0],a0[1]:a1[1]]|=((e[0]>=-.3)&(e[1]>=-.3)&(e[2]>=-.3))|((e[0]<=.3)&(e[1]<=.3)&(e[2]<=.3))
    def hard(q): i=((q-lo_)*2).astype(int); return (i<4).any() or (i>=np.array(HG.shape)-4).any() or HG[i[0]-3:i[0]+4,i[1]-3:i[1]+4].any()
    print('   hard ground materials',sorted({M_[m][1] for m,*_ in o_['sec']}),'share of area',HG.mean().round(3))
    def off(s,sd): # how far out the barrier is here
        q=W-C[s%N]; al=q@t[s%N]; ac=q@n[s%N]*sd; m=(abs(al)<4)&(ac>HALF+.5)&(ac<75); return float(ac[m].max()) if m.any() and ac[m].min()>30 else float(ac[m].min()) if m.any() else None
    def offs(a,b,sd,step=1.): 
        s=np.arange(a,b,step); o=[off(int(x),sd) for x in s]; d=[x for x in o if x]; base=float(np.median(d)) if d else HALF+9; o=np.array([x or base for x in o]); e=np.ones(9)/9; return s,np.convolve(np.r_[[o[0]]*4,o,[o[-1]]*4],e,'valid')
    at=lambda s,sd,w:C[int(s)%N]+(s-int(s))*t[int(s)%N]+n[int(s)%N]*sd*w
    yaw=lambda f:float(np.degrees(np.arctan2(f[1],f[0])))-90 # turn the +y front of a part towards f
    def ok(q,rad,gap=5.,behind=0): # room here: not on any bit of track, building, vehicle or barrier
        return dist(q)[0][0]>HALF+gap and all(np.hypot(*(q-b))>s/2+rad for b,s in built) and np.hypot(*(veh-q).T).min()>rad+3 and np.hypot(*(W-q).T).min()>behind
    lift=(lambda w:float(np.interp(w,[1.2,3,4.6,6.2,9],[0,.9,1.13,.9,0]))) if T=='pem' else (lambda w:0.)
    def bank(q): # Pembrey's walls have an earth bank behind them
        return lift(np.hypot(*(W-q).T).min()) if T=='pem' and S['banked'](q) else 0.
    # stands first, with people on the seats
    seat=['SM_Pose_%s_%s_Seated_0%d'%(a,b,i) for a,b in(('MAN','Summer'),('WOMAN','Autumn'),('MAN','Autumn'),('WOMAN','Summer')) for i in(4,5,6,7,8)]
    for name,s,sd in K['stand']:
        o,M=load(name); o=o[0]; L,Dp=np.ptp(o['P'],0)[:2]/100; w=(off(s,sd) or HALF+10)+Dp/2+7
        for extra in(0,4,8,14):
            q=at(s,sd,w+extra); a_=t[s%N]*L/2
            if all(ok(q+a_*u,Dp/2,8) for u in(-1,-.5,0,.5,1)): break
        else: print('   no room for',name,s); continue
        y=yaw(-n[s%N]*sd); add(name,1,q,y); built.append((q,Dp+2)); [built.append((q+a_*u,Dp+1)) for u in(-1,-.5,.5,1)]; BLD.append((q,L))
        # seats: level bits of the seat material (or of the whole stand), 40 cm or more above the ground
        pick=[k for k,m in enumerate(M) if 'seat' in m[1].lower()] or range(len(M)); P=o['P']/100; Q=[]
        for m,a,c,lo,hi,*_ in o['sec']:
            if m not in pick: continue
            I=o['I'][a:a+3*c].reshape(-1,3); nz=o['T'][I].mean(1)[:,6]; I=I[nz>100]; 
            if len(I): A=np.linalg.norm(np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]),axis=1); j=r.choice(len(I),1500,p=A/A.sum()); b=r.dirichlet((1,1,1),1500); Q.append((P[I[j]]*b[:,:,None]).sum(1))
        Q=np.vstack(Q); Q=Q[(Q[:,2]>.4)&(Q[:,2]<4.4)&(abs(Q[:,0])<L/2-.6)]; take=[]; ca,sa=np.cos(np.radians(y)),np.sin(np.radians(y))
        for p in Q:
            if len(take)<70 and all(np.hypot(p[0]-z[0],p[1]-z[1])>.75 for z in take): take.append(p)
        for p in take: add(seat[r.integers(len(seat))],3,q+[p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca],y+r.normal(0,12),z=float(p[2])+.02+float(circ.hz(q)-circ.hz(q+[p[0]*ca-p[1]*sa,p[0]*sa+p[1]*ca])))
    # spectators behind the fence, in small groups
    stand=['SM_Pose_MAN_std_Summer_%s'%i for i in('01','10','12','13')]+['SM_Pose_MAN_std_Autumn_%s'%i for i in(10,12,13)]+['SM_Pose_WOMAN_std_Rain_10']*3; sit=['SM_Pose_%s_seated_0%d'%(a,i) for a in('MAN_Summer','WOMAN_Summer','MAN_Autumn','WOMAN_Autumn') for i in(1,2)]
    for a,b,sd,dn in K['crowd']:
        s,o=offs(a,b,sd); near=2.8 if T=='pem' else 4.5
        if T!='pem': # wire fence between the tyres and the people
            p=np.array([at(x,sd,w+near-1.3) for x,w in zip(s,o)]); p=S['dens'](p,2.74)[0]
            for u,v in zip(p,p[1:]):
                q=(u+v)/2; 
                if dist(q)[0][0]>HALF+6 and np.hypot(*(W-q).T).min()>1.6: add('SM_Net_Rust_01',2,q,float(np.degrees(np.arctan2(*(v-u)[::-1]))),(np.hypot(*(v-u))/2.74,1,1))
        x=a+r.uniform(0,3)
        while x<b-1:
            i=min(int(x-a),len(o)-1); m=1+r.poisson(1.7); w=o[i]+near+abs(r.normal(0,1.5 if T=='pem' else 3.2)); down=r.random()<.27
            for j in range(m):
                q=at(x+j*.72+r.uniform(-.12,.12),sd,w+r.uniform(-.35,.35))
                if ok(q,.9,8,1.5) and all(np.hypot(*(q-z))>.6 for z in used[-160:]): f=C[int(x+j)%N]-q+r.normal(0,6,2); nm=(sit if down else stand)[r.integers(8 if down else 10)]; add(nm,2 if dist(q)[0][0]<24 else 3,q,yaw(f),(1,1,r.uniform(.94,1.04)),bank(q)); used.append(q)
            if r.random()<.16*dn: # a gazebo or a parasol a few steps back
                q=at(x,sd,w+(6.5 if T=='pem' else 5.5)+r.uniform(0,3)); nm=('SM_Tent_05','SM_tent_004','SM_umbrella_01')[r.choice(3,p=(.45,.25,.3))]
                if ok(q,3.2,12,5) and all(np.hypot(*(q-z))>4.2 for z in used[-160:]): add(nm,0,q,yaw(n[int(x)%N]*sd*-1)+r.normal(0,8)); used.append(q)
            x+=m*.72+r.exponential(3.4/dn)
        BLD.extend((at(x,sd,w+5),8) for x,w in zip(s[::8],o[::8])) # keeps the trees out
        q=at(b+3,sd,o[-1]+near+7) # toilets and bins at the end of the bank
        if ok(q,3,12,5): [add('SM_wc',1,q+t[b%N]*1.35*j,yaw(-n[b%N]*sd)) for j in range(3)]
        q=at(a-1,sd,o[0]+near+2.5); ok(q,1,8,2) and add('SM_bin',0,q,0)
    # park and view: cars nose-on to the track
    for a,b,sd in K['cars']:
        s,o=offs(a,b,sd); x=float(a)
        while x<b:
            i=int(x-a); nm=('SM_car_group_001','SM_car_group_002','SM_car_group_01a')[r.integers(3)] if r.random()<.75 else 'SM_pickup_001'; q=at(x,sd,o[i]+13.5+r.uniform(-.5,.5))
            if ok(q,5,14,7) and r.random()<.8: add(nm,2,q,yaw(-n[int(x)%N]*sd)+r.normal(0,2.5)); BLD.append((q,10)); used.append(q); p=at(x+2,sd,o[i]+7.5); ok(p,1,10,2) and add(stand[r.integers(10)],3,p,yaw(-n[int(x)%N]*sd)+r.normal(0,15))
            x+=6.4 if 'group' in nm else 4.2
    # boards on the track side of the tyres; one firm's board two or three times running, as at a real circuit
    for a,b,sd in K['boards']:
        s,o=offs(a,b,sd,.5); p=np.array([at(x,sd,w-.62) for x,w in zip(s,o)]); p=S['dens'](p,4.75)[0]; k=int(r.integers(len(AD))); left=0
        for u,v in zip(p,p[1:]):
            q=(u+v)/2; d=np.hypot(*(W-q).T).min()
            if left==0: k=(k+1+int(r.integers(3)))%len(AD); left=int(r.integers(2,4))
            left-=1
            if dist(q)[0][0]<HALF+1.6 or d>2.2: continue
            y=float(np.degrees(np.arctan2(*(v-u)[::-1]))); f=C[dist(q)[1][0]]-q
            if (-np.sin(np.radians(y))*f[0]+np.cos(np.radians(y))*f[1])<0: y+=180
            add(f'SM_Sponsor_{AD[k]}_40_9_Panels',0,q,y,z=.04)
    # marshals: two people and an orange flag at every post near the track, a tractor and a quad at two of them
    posts=[(x,y) for m,x,y in LOG if 'Marshall_Booth' in m and dist(np.array((x,y)))[0][0]<45]
    if T=='pem': # Pembrey had no posts by the corners yet
        for s,sd in((352,-1),(487,-1),(646,1),(884,1),(1150,-1),(1380,-1),(1709,-1),(1839,-1),(2110,-1),(100,-1)):
            for e in(12,15,19):
                q=at(s-22,sd,(off(s-22,sd) or HALF+9)+e)
                if ok(q,4,12,9): add('SM_SNE_Marshall_Booth_02',1,q,yaw(C[(s-22)%N]-q)); posts.append(tuple(q)); built.append((q,5)); BLD.append((q,5)); break
    for i,q in enumerate(posts):
        q=np.array(q); j=int(dist(q)[1][0]); f=C[j]-q; f/=np.hypot(*f); d=dist(q)[0][0]
        for e in np.arange(d-HALF,3,-.5):
            p=C[j]-f*(HALF+e)
            if np.hypot(*(W-p).T).min()<1.7: p=p-f*1.0; break
        else: p=q+f*2.2 # no wall between the post and the track: stay by the hut
        for u in(-.7,.6): z=p+t[j]*u; add('SM_Pose_MAN_std_Autumn_%d'%(10,12)[u>0],2,z,yaw(f)+u*25,z=bank(z),v=11)
        z=p+t[j]*1.15; add('SM_orangeflag_001',0,z,yaw(f),z=bank(z))
        if i%4==1:
            z=q+t[j]*6.5; nm=('SM_tractor02','SM_quad')[(i//4)%2]; ok(z,2.5,12,3) and add(nm,1,z,yaw(f)+20)
    # commentary/timing tower at the finish line, flags along the paddock side, big boards at the ends of the straight
    s,sd=K['tower']; w=off(s,sd) or HALF+8
    for e in(4,7,10,14):
        q=at(s,sd,w+e)
        if ok(q,3,7,2.5): add('SM_SNE_tower_01',1,q,yaw(-n[s%N]*sd)+180); built.append((q,5)); BLD.append((q,6)); break
    for j in range(8):
        q=at(s-12-7*j,sd,(off(s-12-7*j,sd) or w)+2.6); ok(q,.8,6,1.2) and add('SM_razor_flag_02',1,q,yaw(t[(s-12-7*j)%N]))
    for s,sd in K['big']:
        q=at(s,sd,(off(s,sd) or HALF+9)+9); f=t[s%N]*-1*.8-n[s%N]*sd*.6; ok(q,5,12,5) and (add('SM_BigSponsor_01_'+('Castrol','Brembo')[s%2],0,q,yaw(f)+180,z=.2),BLD.append((q,9)))
    # rough grass at the foot of the barriers and along the fences, longer than the mown verge
    for sd in(-1,1):
        x=0.
        while x<N:
            o=off(int(x),sd)
            if o:
                for w in(o+r.uniform(.9,2.2),o+r.uniform(3.5,11)):
                    q=at(x,sd,w); h=r.uniform(.22,.42)
                    if ok(q,1.5,6,.6) and not hard(q): add(('SM_Grass_05','SM_Grass_06','SM_Grass_07','SM_GrassOnly_03')[r.integers(4)],1,q,r.uniform(0,360),(r.uniform(.6,.95),r.uniform(.6,.95),h),bank(q)-.03)
            x+=r.uniform(3.5,6.5)
    pe=sum(v for k,v in cnt.items() if 'Pose' in k); print('life: people',pe,'boards',sum(v for k,v in cnt.items() if '_40_9' in k),'posts',len(posts),{k[3:]:v for k,v in cnt.items() if 'Pose' not in k and '_40_9' not in k})
