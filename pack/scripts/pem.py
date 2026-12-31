# pem.py: Pembrey's lap from OpenStreetMap: centre line, edges, racing line (metres, local, x=east y=south)
import json,math,numpy as np,sys
sys.path.insert(0,'../pem')
HALF=5.5
import circ
def lap():
    j=json.load(open('../pem/osm.json')); W=[w for w in j['elements'] if w['tags'].get('sport')=='motor' and w['tags'].get('name') not in('Rallycross','Pit Lane')]; k=lambda g:(round(g['lat'],7),round(g['lon'],7)); G={}
    for w in W:
        for a,b in zip(w['geometry'],w['geometry'][1:]): G.setdefault(k(a),[]).append((k(b),math.hypot((a['lon']-b['lon'])*68990,(a['lat']-b['lat'])*111270),w['tags'].get('name','')))
    s=k(next(w for w in W if w['tags'].get('name')=='Hatchets Hairpin')['geometry'][0]); best=None; st=[(s,0,[s],[])]
    while st:
        n,L,p,nm=st.pop()
        for b,l,t in G.get(n,[]):
            if b==s:
                if abs(L+l-2341)<1.5: best=(p,nm+[t])
            elif b not in p: st.append((b,L+l,p+[b],nm+[t]))
    p,nm=best; a=np.array(p); la0,lo0=a[:,0].mean(),a[:,1].mean(); return np.stack([(a[:,1]-lo0)*68990,-(a[:,0]-la0)*111270],1),nm
def resample(X,n):
    Y=np.vstack([X,X[:1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(Y,axis=0),axis=1))]; q=np.linspace(0,s[-1],n,endpoint=False); return np.stack([np.interp(q,s,Y[:,k]) for k in range(X.shape[1])],1),s[-1]
def smooth(X,sg):
    n=len(X); f=np.fft.fftfreq(n)*2*np.pi; return np.fft.ifft(np.fft.fft(X,axis=0)*np.exp(-.5*(f*sg)**2)[:,None],axis=0).real
def geo(X): 
    d=(np.roll(X,-1,0)-np.roll(X,1,0))/2; h=np.linalg.norm(d,axis=1); t=d/h[:,None]; dd=np.roll(X,-1,0)-2*X+np.roll(X,1,0); k=(d[:,0]*dd[:,1]-d[:,1]*dd[:,0])/h**3; return t,np.stack([-t[:,1],t[:,0]],1),k # n = right-hand side (y is south/right)
def build():
    P,nm=lap(); X,L=resample(P,2341); X=smooth(X,6); X,L=resample(X,2343); X*=2343/L; X,L=resample(X,2343)
    # finish line on the Cowles (pit) straight, a third of the way before Hatchets
    N=[i for i,t in enumerate(nm) if t=='Hatchets Hairpin']; h=((X-P[0])**2).sum(1).argmin(); X=np.roll(X,-(h-330),0); return X,L,P,nm
if circ.K: build=circ.build; HALF=circ.K['half']
def race(X,lim):
    "racing line: least curvature inside the edges (exact bounded least squares, ADMM)"
    m=3; Y=X[::m]; n=len(Y); t,nr,k=geo(Y); I=np.eye(n); D=np.roll(I,1,0)-2*I+np.roll(I,-1,0); M=np.vstack([D*nr[:,0][None],D*nr[:,1][None]]); d=np.r_[D@Y[:,0],D@Y[:,1]]
    H=M.T@M+1e-7*I; g=M.T@d; r=.02; K=np.linalg.inv(H+r*I); z=np.zeros(n); u=np.zeros(n)
    for it in range(6000): o=K@(r*(z-u)-g); z=np.clip(o+u,-lim,lim); u+=o-z
    o=z; o=np.interp(np.arange(len(X)),np.arange(n+1)*m,np.r_[o,o[0]]); return smooth(o[:,None],4)[:,0]
if __name__=='__main__':
    X,L,P,nm=build(); t,n,k=geo(X); print('length',round(L,1),'turns: left' ,(k<-.004).sum(),'m right',(k>.004).sum(),'m min radius',round(1/abs(k).max(),1)); o=race(X,HALF-1.1); Z=X+n*o[:,None]; kz=geo(Z)[2]; print('racing line min radius',round(1/abs(kz).max(),1),'length',round(np.linalg.norm(np.diff(np.vstack([Z,Z[:1]]),axis=0),axis=1).sum()),'offset',o.min().round(1),o.max().round(1),'net turn',round(np.degrees(np.unwrap(np.arctan2(t[:,1],t[:,0]))[-1]-np.arctan2(t[0,1],t[0,0]))))
    np.savez("../pem/lap.npz",X=X,n=n,t=t,Z=Z); sys.exit()
    a=X.min(0)-20; c=lambda q:[((x-a[0])*2,(y-a[1])*2) for x,y in q]; im=Image.new('RGB',tuple(int(v) for v in (np.ptp(X,0)+40)*2),(60,95,50)); d=ImageDraw.Draw(im); 
    for i in range(len(X)): d.polygon(c([X[i]-n[i]*HALF,X[i]+n[i]*HALF,X[(i+1)%len(X)]+n[(i+1)%len(X)]*HALF,X[(i+1)%len(X)]-n[(i+1)%len(X)]*HALF]),fill=(90,90,95))
    d.line(c(np.vstack([Z,Z[:1]])),fill=(255,220,0),width=3); d.line(c([X[0]-n[0]*9,X[0]+n[0]*9]),fill=(255,255,255),width=5); d.line(c([X[0],X[0]+t[0]*40]),fill=(255,0,0),width=5); im.save('../pem/lap.png'); print(im.size)
