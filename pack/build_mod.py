#!/usr/bin/env python3
"""CB500 mod pack for RIDE 5: builds the mod from YOUR OWN copy of the game. Contains no files from the game.
   python3 build_mod.py "<RIDE 5 folder>" ["<output folder>"] [--choice FILE]      needs Python 3.9 or newer and numpy (pip install numpy)
   --choice: the same file as for season.py; the number on its third line is painted on your bike"""
import sys,os,json,hashlib,struct,subprocess,shutil,lzma,time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.path.insert(0,os.path.join(H,'scripts'))
def stop(m): print('\nSTOPPED:',m,'\nNothing in your game has been changed.'); sys.exit(1)
def main():
    mark={}; cf=None
    if '--choice' in sys.argv: i=sys.argv.index('--choice'); cf=(sys.argv[i+1:] or [''])[0]; del sys.argv[i:i+2]
    if len(sys.argv)<2: print(__doc__); sys.exit(1)
    try: import numpy
    except ImportError: stop('numpy is missing. Run: pip install numpy')
    paks=os.path.join(sys.argv[1],'ride5','Content','Paks',''); out=sys.argv[2] if len(sys.argv)>2 else os.path.join(H,'output'); t0=time.time()
    if not os.path.isdir(paks): stop(f'no RIDE 5 found at {sys.argv[1]} (looked for ride5/Content/Paks)')
    os.environ['RIDE5_PAKS']=paks; import recipe,ext; from pak import index
    if cf:
        import season
        try: mark=season.topaint(cf)
        except (OSError,ValueError) as e: stop(str(e))
    M=json.load(open(os.path.join(H,'manifest.json'))); L=open(os.path.join(H,'patches.bin'),'rb'); cache={}
    def game(p,q):
        if p not in cache:
            if not os.path.exists(paks+p): stop(f'your game does not have {p}. It may need an update, or a file check in Steam.')
            m,x,enc=index(paks+p); m=m.replace('../../../',''); cache[p]=({(m+a).replace('//','/'):v for a,v in x.items()},enc)
        inv,enc=cache[p]
        if q not in inv: stop(f'{q} is not in {p}: this pack was made for a different version of the game.')
        with open(paks+p,'rb') as f: return ext.read(f,enc,inv[q])
    sha=lambda b:hashlib.sha1(b).hexdigest(); W=os.path.join(out,'work'); final=os.path.join(out,'pakchunk999-WindowsNoEditor_P.pak'); os.makedirs(out,exist_ok=True)
    if shutil.disk_usage(out).free<6e9: stop('about 6 GB of free disk space is needed.')
    print('1/3 Reading the parts needed from your game'); S=os.path.abspath(os.path.join(W,'mod')); shutil.copytree(os.path.join(H,'scripts'),S,dirs_exist_ok=True); [shutil.copytree(os.path.join(H,'data',d),os.path.join(W,d),dirs_exist_ok=True) for d in('pem','trk')]
    for p,q,h in M['inputs']:
        b=game(p,q)
        if sha(b)!=h: stop(f'{q} is different in your game: this pack was made for another game version.')
        f=os.path.join(S,'trk',*q.split('/')); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,'wb').write(b)
    print('2/3 Building the five circuits (a few minutes)')
    def run(t,s):
        e=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',PYTHONUTF8='1'); e.pop('TRK',None)
        if t!='pem': e['TRK']=t
        return subprocess.Popen([sys.executable,'-c','import sys,runpy; sys.path[:0]=[sys.argv[1],sys.argv[2]]; sys.argv=[sys.argv[3]]; runpy.run_path(sys.argv[0],run_name="__main__")',os.path.join(S,'gen'),S,os.path.join('gen',s)],cwd=S,env=e,stdout=open(os.path.join(W,f'{t}-{s}.log'),'w'),stderr=subprocess.STDOUT)
    C=['pem','darley','lydden','anglesey','mallory']; [os.makedirs(os.path.join(S,t+'out'),exist_ok=True) for t in C]
    for group in ([('pem','road.py')],[(t,'road.py') for t in C[1:]],[(t,'scene.py') for t in C[:2]],[(t,'scene.py') for t in C[2:4]],[(t,'scene.py') for t in C[4:]]):
        for (t,s),p in [(g,run(*g)) for g in group]:
            if p.wait(): stop(f'building {t} failed; see {W}/{t}-{s}.log')
    print('3/3 Putting the mod together'); st=lambda s:(lambda b:struct.pack('<i',len(b))+b)(s.encode()+b'\0'); idx=[]; soft=0
    with open(final+'.tmp','wb') as o:
        tex=lambda s,e:f'/Chassis253/textures/livery253_{s:03d}_d{e}'; F={k[k.index('/Chassis253/textures/'):]:f for f in M['files'] for k in [f[0]] if '/Chassis253/textures/' in k}; new={}
        def make(k,n,h,kind,src,a,z,c,l):
            nonlocal soft
            if kind=='built': d=open(os.path.join(S,*src[0].split('/')),'rb').read()
            else:
                s=[game(p,q) for p,q,_ in src]; bad=[q for b,(p,q,x) in zip(s,src) if sha(b)!=x]
                if bad: stop(f'{bad[0]} is different in your game: this pack was made for another game version.')
                if kind=='copy': d=s[0]
                else: L.seek(a); r=L.read(z); L.seek(c); d=recipe.apply(b''.join(s),r,lzma.decompress(L.read(l)) if l else b'')
            if sha(d)!=h:
                if kind!='built' or abs(len(d)-n)>n*.02: stop(f'{k} did not come out right.')
                soft+=1
            return d
        if mark:
            import paint
            for s,num in mark.items():
                both=lambda s:tuple(make(*F[tex(s,e)]) for e in('.uexp','.ubulk')); r=paint.number(num,both(2+(s-3)%2),both(s),os.path.join(H,'data','digits.npz'))
                for e,x in zip(('.uexp','.ubulk'),r): new[F[tex(s,e)][0]]=x
            print('Your bike has number',num)
        for f in M['files']:
            k=f[0]; d=new.get(k) or make(*f); off=o.tell(); rec=lambda q:struct.pack('<QQQI',q,len(d),len(d),0)+hashlib.sha1(d).digest()+b'\0'+struct.pack('<I',0); o.write(rec(0)+d); idx.append(st(k)+rec(off))
        i=st('../../../')+struct.pack('<i',len(idx))+b''.join(idx); q=o.tell(); o.write(i+struct.pack('<IIQQ',0x5A6F12E1,3,q,len(i))+hashlib.sha1(i).digest())
    os.replace(final+'.tmp',final); print(f'Done in {round(time.time()-t0)} s: {len(idx)} files'+(f' ({soft} scenery files differ slightly from the author\'s, which is fine)' if soft else '')+f'\nThe mod is here: {final}\nREADME.txt says how to add it to the game and how to remove it.')
if __name__=='__main__': main()
