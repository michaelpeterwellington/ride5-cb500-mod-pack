# sur.py: what stands around Pembrey (OpenStreetMap), in the track's own metres (x east, y south) 
import json,numpy as np
from pem import lap,resample,smooth
def frame():
    "the same moves build() makes, so map points land in the right place"
    j=json.load(open('../pem/osm.json')); P,_=lap(); return P
def load():
    import circ
    if circ.K: return circ.around()
    from pem import build
    import pem
    P,nm=lap(); W=[w for w in json.load(open('../pem/osm.json'))['elements'] if w['tags'].get('name')=='Hatchets Hairpin'][0]['geometry'][0]
    la0=W['lat']+P[0][1]/111270; lo0=W['lon']-P[0][0]/68990; X0,L=resample(P,2341); X0=smooth(X0,6); _,L=resample(X0,2343); k=2343/L; O=[]
    for e in json.load(open('../pem/around.json'))['elements']:
        g=e.get('geometry') or ([{'lat':e['lat'],'lon':e['lon']}] if 'lat' in e else [])
        if g: O.append((e['tags'],np.array([((p['lon']-lo0)*68990,-(p['lat']-la0)*111270) for p in g])*k))
    return O,k
if __name__=='__main__':
    from pem import build,geo
    O,k=load(); C,*_=build(); t,n,_=geo(C); print('scale',round(k,5))
    r=[p for tg,p in O if tg.get('name')=='Brooklands Hairpin'][0]; print('check: road points off my centre line',max(np.sqrt(((C-p)**2).sum(1)).min() for p in r).round(2))
    for tg,p in O:
        key=next((a for a in('barrier','building','natural','landuse','man_made','aeroway','amenity') if a in tg),None)
        if not key: continue
        d=np.array([np.sqrt(((C-q)**2).sum(1)).min() for q in p]); j=((C-p[len(p)//2])**2).sum(1).argmin(); side=np.sign((p[len(p)//2]-C[j])@n[j]); l=np.linalg.norm(np.diff(p,axis=0),axis=1).sum()
        if key in('landuse','natural') and d.min()>300: continue
        print(key,tg[key],{a:b for a,b in tg.items() if a in('name','height','building:levels','fence_type')},'pts',len(p),'len %.0f'%l,'at',j,'side','R' if side>0 else 'L','dist %.0f-%.0f'%(d.min(),d.max()),'c',p.mean(0).round().astype(int).tolist())
