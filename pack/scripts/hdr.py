# hdr.py: rename / add names in a cooked package header; every offset behind the name table moves along
import struct
def fields(u):
    f=lambda k,o:struct.unpack_from('<'+k,u,o); nc,=f('i',20); o=24+20*nc; F=dict(hdr=o); o+=4; n,=f('i',o); o+=4+(n if n>=0 else -2*n); o+=4
    for k in('nn','no','gc','go','ec','eo','ic','io','do','sc','so','sn','th'): F[k]=o; o+=4
    o+=16; g,=f('i',o); F['gen']=o+4; F['ng']=g; o+=4+8*g
    for _ in range(2): o+=10; n,=f('i',o); o+=4+(n if n>=0 else -2*n)
    o+=4; n,=f('i',o); assert n==0; o+=4; o+=4; n,=f('i',o); assert n==0; o+=4; F['ar']=o; F['bulk']=o+4; F['wt']=o+12; o+=16; n,=f('i',o); o+=4+4*n; F['pc']=o; F['po']=o+4; F['end']=o+8; return F
def names(u,F):
    nn,no=struct.unpack_from('<ii',u,F['nn']); q=no; R=[]
    for _ in range(nn):
        k,=struct.unpack_from('<i',u,q); z=k if k>=0 else -2*k; R.append((u[q+4:q+4+z],k,u[q+4+z:q+8+z])); q+=8+z
    return R,no,q
def edit(u,ren={},add=()):
    u=bytes(u); F=fields(u); R,no,q=names(u,F); B=b''; have=set(); done=set()
    enc=lambda s:struct.pack('<i',len(s)+1)+s.encode()+b'\0'
    for b,k,h in R:
        s=b[:-1].decode('latin1') if k>=0 else None; have.add(s)
        if s in ren: B+=enc(ren[s])+h; done.add(s)
        else: B+=struct.pack('<i',k)+b+h
    assert done==set(ren),set(ren)-done
    ad=[a for a in add if a not in have]; B+=b''.join(enc(a)+b'\0\0\0\0' for a in ad); dl=len(B)-(q-no); v=bytearray(u[:no]+B+u[q:]); g=lambda o:struct.unpack_from('<i',u,o)[0]
    for k in('go','eo','io','do','so','sn','th','ar','wt','po'):
        x=g(F[k])
        if x>=q: struct.pack_into('<i',v,F[k],x+dl)
    struct.pack_into('<i',v,F['hdr'],g(F['hdr'])+dl); struct.pack_into('<q',v,F['bulk'],struct.unpack_from('<q',u,F['bulk'])[0]+dl); struct.pack_into('<i',v,F['nn'],len(R)+len(ad))
    struct.pack_into('<i',v,F['gen']+8*(F['ng']-1)+4,len(R)+len(ad)); eo=g(F['eo'])+dl
    for i in range(g(F['ec'])): p=eo+104*i+36; struct.pack_into('<q',v,p,struct.unpack_from('<q',v,p)[0]+dl)
    return bytes(v)
def addimp(u,objs,deps):
    """add imports to a cooked header. objs = [(package path, object, class, class package)]; deps = {export number (0-based): [indices into objs]}. Returns header, {object position: import index}"""
    u=edit(u,{},sorted({x for p,o,c,k in objs for x in(p,o,c,k)}|{'Package','/Script/CoreUObject'})); F=fields(u); g=lambda o,b=u:struct.unpack_from('<i',b,o)[0]; N=[x[0][:-1].decode('latin1') for x in names(u,F)[0]]; ix={n:i for i,n in enumerate(N)}
    ic,io=g(F['ic']),g(F['io']); nm=lambda s:(ix[s],0); have={}; new=b''; n=ic; at={}; pk={}
    for i in range(ic): a=struct.unpack_from('<7i',u,io+28*i); (pk.__setitem__(N[a[5]],-i-1) if a[4]==0 and a[6]==0 else None)
    for j,(p,o,c,k) in enumerate(objs):
        if p not in pk: new+=struct.pack('<7i',*nm('/Script/CoreUObject'),*nm('Package'),0,*nm(p)); n+=1; pk[p]=-n
        new+=struct.pack('<7i',*nm(k),*nm(c),pk[p],*nm(o)); n+=1; at[j]=-n
    end=io+28*ic; dl=len(new); v=bytearray(u[:end]+new+u[end:]); struct.pack_into('<i',v,F['ic'],n)
    for k in('eo','do','so','sn','th','ar','wt','po'):
        x=g(F[k])
        if x>=end: struct.pack_into('<i',v,F[k],x+dl)
    eo=struct.unpack_from('<i',v,F['eo'])[0]; ec=g(F['ec']); po=struct.unpack_from('<i',v,F['po'])[0]; pc=g(F['pc']); L=list(struct.unpack_from(f'<{pc}i',v,po)); E=[list(struct.unpack_from('<5i',v,eo+104*i+84)) for i in range(ec)]
    for e,js in deps.items(): # goes to the end of that export's "create before serialise" group
        a=E[e]; p=a[0]+a[1]+a[2]; L[p:p]=[at[j] for j in js]; a[2]+=len(js)
        for i,b in enumerate(E):
            if i!=e and b[0]>=p and b[0]>=0 and b is not a: b[0]+=len(js)
    for i,a in enumerate(E): struct.pack_into('<5i',v,eo+104*i+84,*a)
    dd=4*(len(L)-pc); v=bytearray(v[:po]+struct.pack(f'<{len(L)}i',*L)+v[po+4*pc:]); struct.pack_into('<i',v,F['pc'],len(L)); t=dl+dd
    struct.pack_into('<i',v,F['hdr'],g(F['hdr'])+t); struct.pack_into('<q',v,F['bulk'],struct.unpack_from('<q',u,F['bulk'])[0]+t)
    for i in range(ec): p=eo+104*i+36; struct.pack_into('<q',v,p,struct.unpack_from('<q',v,p)[0]+t)
    return bytes(v),at
if __name__=='__main__':
    import glob
    for f in glob.glob('trk/ride5/Content/maps/tracks/Snetterton/Game/*C.umap')+['trk/ride5/Content/assets/graphics/environments/Snetterton/Runnable/SM_SNE_Runnable.uasset']:
        u=open(f,'rb').read(); F=fields(u); print(f.split('/')[-1],{k:struct.unpack_from('<i',u,o)[0] for k,o in F.items() if k not in('ng','end','gen')},'gen',struct.unpack_from('<2i',u,F['gen']),'names start',F['end'],'same',edit(u)==u)
