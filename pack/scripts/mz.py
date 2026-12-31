from sm import *
R0='trk/ride5/Content/assets/graphics/environments/Snetterton/'
def mesh(f):
    q=Pkg(R0+f,'.uasset'); i=next(k for k in range(q.p.ne) if q.p.cls(k)=='StaticMesh'); D=walk(q,i,lambda *a:0)['lods'][0]; b=q.x[i][1]; nv,o=D['pos']; P=np.frombuffer(b,'<f4',nv*3,o).reshape(-1,3); nt,full,(e,c,uo)=D['uv']; U=np.frombuffer(b,'<f4',nv*nt*2,uo).reshape(nv,nt,2); Tn=np.frombuffer(b,'i1',nv*8,D['tan'][2]).reshape(-1,8); w=4 if D['ib'][0][0] else 2; I=np.frombuffer(b,'<u%d'%w,D['ib'][0][1][1]//w,D['ib'][0][1][2]); return q,i,D,b,P,U,Tn,I
