# col.py: PhysX 3.4 cooked triangle mesh (RTree midphase, stored big-endian): read, and rewrite in place with new geometry
import struct,numpy as np
def parse(b):
    i=b.index(b'NXS\x01MESH'); ver,mid,fl,nv,nt=struct.unpack_from('<5I',b,i+8); o=i+28; D=dict(at=i,fl=fl,nv=nv,nt=nt,v=o); o+=12*nv; w=2 if fl&8 else 1 if fl&4 else 4; D['w']=w; D['t']=o; o+=3*w*nt; D['m']=o; o+=2*nt*(fl&1)
    D['maxid']=struct.unpack_from('<I',b,o)[0]; o+=4; z=4 if D['maxid']>65535 else 2 if D['maxid']>255 else 1; D['remap']=(o,z); o+=z*nt; j=b.index(b'RTRE',o); D['gap']=(o,j,bytes(b[o:j])[:32].hex()); D['r']=j
    D['bmin']=struct.unpack_from('>4f',b,j+8); D['bmax']=struct.unpack_from('>4f',b,j+24); D['x']=struct.unpack_from('>8f',b,j+40); D['ps'],D['roots'],D['lev'],D['nodes'],D['pages'],D['un']=struct.unpack_from('>6I',b,j+72); D['pg']=j+96; D['end']=j+96+112*D['pages']; return D
def pages(b,D): p=np.frombuffer(b,'>u4',28*D['pages'],D['pg']).reshape(-1,28); return np.frombuffer(b,'>f4',28*D['pages'],D['pg']).reshape(-1,28)[:,:24].reshape(-1,6,4),p[:,24:]
if __name__=='__main__':
    from tag import *
    for f in('Runnable/SM_SNE_Runnable','Terrain/SM_SNE_Terrain'):
        q=Pkg('trk/ride5/Content/assets/graphics/environments/Snetterton/'+f,'.uasset'); b=q.x[0][1]; D=parse(b); print(D); B,p=pages(b,D); V=np.frombuffer(b,'<f4',3*D['nv'],D['v']).reshape(-1,3); T=np.frombuffer(b,'<u%d'%D['w'],3*D['nt'],D['t']).reshape(-1,3)
        print('page0',B[0].round(0).tolist(),p[0]); lf=p[(p&1)==1]; inn=p[(p&1)==0]; print('leaf',len(lf),lf[:4],'inner',len(inn),np.unique(inn%112)[:4],inn.max()//112,'empty boxes',(B[:,0]>B[:,3]).sum()); lf=lf.astype(np.int64)
        c=((lf>>1)&15)+1; s=lf>>5; e=np.zeros(D['nt']+1,int); ok=s+c<=D['nt']; print('counts',c.min(),c.max(),'sum',c[ok].sum(),'nt',D['nt'],'bad',(~ok).sum())
        k=np.argwhere((p&1)==1)[5]; z=int(p[tuple(k)]); n=((z>>1)&15)+1; t=V[T[(z>>5):(z>>5)+n]].reshape(-1,3); print('leaf box',B[k[0],:,k[1]].round(1),'tris',t.min(0).round(1),t.max(0).round(1))
        e=D['end']; t=b[e:]; print('after tree',len(t),t[:16].hex()); print('  LE floats',np.frombuffer(t[:96],'<f4').round(3).tolist()); print('  LE ints',np.frombuffer(t[:96],'<i4').tolist()); print('  end',t[-60:].hex())
