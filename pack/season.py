#!/usr/bin/env python3
"""season.py add|remove [SaveGames folder] [--rider "Name from the list"] [--name "Your name"] [--number N] [--choice FILE]
Puts the British Historic Racing 2027 and Bemsee 2027 seasons in your Race Creator competitions, or takes them out again. Your other competitions stay as they are, and a copy of the old file is kept.
--rider: you are one of the riders. You get your own number and colours, and Michael Wellington takes your place on the grid.
Without it you get the bike and the grid place of a rider picked at random in each season, with your --number if you give one
(build_mod.py paints it, so give both the same --choice file). Only Michael Wellington rides the white 159.
--name: the name shown for you in the races. --choice: a text file with the rider on line 1, the name on line 2 and the number on line 3 (the installer writes one)."""
import sys,os,re,shutil,time,json,argparse,random
H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,os.path.join(H,'scripts')]
from seasonlib import *
from riders import ALL,ME,EXTRA
NAMES=['British Historic Racing 2027','Bemsee 2027']; CH='CH_Honda_CB-500-RM-1994_Livery-'; NONE="I'm not on the list"
def name(r): return json.loads(body(r)[1])['name']
def sub(x,pat,new,c=1):
    x,k=re.subn(pat,lambda z:z[1]+new+z[2],x); assert k==c,(pat,k); return x
def segs(t): # 0 = everything up to and including the player, then one piece a rival
    m=[x.start() for x in re.finditer(r'"competitorType"',t)]; return [t[:m[1]]]+[t[a:b] for a,b in zip(m[1:],m[2:]+[len(t)])]
esc=lambda s:json.dumps(s,ensure_ascii=False)[1:-1]
def clean(s): return ' '.join(''.join(c for c in s if c.isprintable() and c not in '"\\{}[]<>|').split())[:32]
def swap(t,who):
    "the player gets WHO's own bike and number; if WHO is on this season's grid, Michael Wellington takes that place"
    S=segs(t); L=json.loads(t)['params']['competitors']['competitors_list']['competitors_list']; assert len(L)==len(S); num,nm,key,sur=ME
    hit=[k for k in range(1,len(L)) if L[k]['competitorSelection']['riderInfo']['name']==who]; assert len(hit)<2
    if hit:
        k=hit[0]; nn=L[k]['competitorSelection']['bikeData']['bikeCustomization']['elaboration']['cHASSIS'][-2:]; q=ALL[int(nn)-4]; assert q[1]==who; x=S[k]
        for p,v in((r'("riderInfo"\s*:\s*\{\s*"key"\s*:\s*")[^"]*(")',key),(r'("name"\s*:\s*")[^"]*(")',nm),(r'("surname"\s*:\s*")[^"]*(")',sur),(r'("competitorId"\s*:\s*")[^"]*(")',key),(r'("pilotNumber"\s*:\s*)\d+()',str(num)),(r'("number"\s*:\s*)\d+()',str(num)),(r'("cHASSIS"\s*:\s*")[^"]*(")',CH+'M'+nn)): x=sub(x,p,v)
        S[k]=x
    else: q=next(q for q in ALL if q[1]==who); nn=f'{ALL.index(q)+4:02d}' # not in this season: their own bike all the same
    for p,v in((r'("pilotNumber"\s*:\s*)\d+()',str(q[0])),(r'("number"\s*:\s*)\d+()',str(q[0])),(r'("cHASSIS"\s*:\s*")[^"]*(")',CH+'P'+nn)): S[0]=sub(S[0],p,v)
    return ''.join(S)
def player(t,full):
    f,_,l=full.partition(' '); S=segs(t); S[0],k=re.subn(r'("riderInfo"\s*:\s*\{\s*"key"\s*:\s*"None",\s*"name"\s*:\s*")[^"]*("\s*,\s*"surname"\s*:\s*")[^"]*(")',lambda m:m[1]+esc(f)+m[2]+esc(l)+m[3],S[0]); assert k==1; return ''.join(S)
def pick(t,num,last=''): # the rival who already has this number, or else the one from last time, or else anyone
    L=json.loads(t)['params']['competitors']['competitors_list']['competitors_list'][1:]; G=[ALL[int(c['competitorSelection']['bikeData']['bikeCustomization']['elaboration']['cHASSIS'][-2:])-4] for c in L]
    return random.choice([q for q in G if q[0]==num] or [q for q in G if q[1]==last] or G)[1]
def base(): return [body(r)[1] for r in parts(open(os.path.join(H,'season.bin'),'rb').read())[1]]
def whole(s): s=s.strip(); return int(s) if s.isascii() and s.isdigit() else 0
def ischoice(who,full): return ME[1].lower() in (who.lower(),'' if who else full.strip().lower())
def extra(who): return next(((n,x) for n,x in EXTRA if x.lower()==who.lower()),None) # a rider who is not on a grid
def choice(f):
    "rider, name, number and the riders picked at random for the two seasons (kept in the file, also for the next version)"
    c=[x.strip() for x in open(f,encoding='utf-16' if open(f,'rb').read(2)==b'\xff\xfe' else 'utf-8').read().split('\n')]+['']*4; who='' if c[0]==NONE else c[0]; num=whole(c[2]); e=extra(who)
    if e: who='';num=e[0]; c[1]=c[1] or e[1]
    P=c[3].split('|') if c[3] else []
    if who or ischoice(who,c[1]): return who,c[1],0,[]
    O=P if len(P)==len(NAMES) else ['']*len(NAMES); P=[pick(t,num,o) for t,o in zip(base(),O)] # an update keeps your place on the grid, so a season you have started goes on as it was
    if P!=O: open(f,'w',encoding='utf-8').write('\n'.join([c[0],c[1],c[2],'|'.join(P)])+'\n')
    return who,c[1],num,P
def topaint(f):
    "{paint: number} for build_mod.py: the paints that get the player's own number"
    who,full,num,P=choice(f); R={}
    if num:
        if num==ME[0] or num>999: raise ValueError(f'number {num} cannot be used: pick one from 1 to 999, but not {ME[0]}, which is Michael Wellington\'s.')
        for t,w in zip(base(),P):
            k=number(swap(t,w))
            if ALL[k-4][0]!=num: R[k]=num
    return R
def number(t): return int(re.search(r'"cHASSIS"\s*:\s*"[^"]*(..)"',segs(t)[0])[1])
def ours(who,full,mine,num=0,P=()): # mine: Michael Wellington himself, on his own bike
    global RODE; RODE=[]
    th,tr,cs=parts(open(os.path.join(H,'season.bin'),'rb').read()); out=[]
    for i,r in enumerate(tr):
        s,t=body(r)[:2]; t=t if mine else swap(t,who or (P[i] if P else pick(t,num))); RODE.append(ME[0] if mine else num or ALL[number(t)-4][0])
        if num:
            S=segs(t)
            for p in(r'("pilotNumber"\s*:\s*)\d+()',r'("number"\s*:\s*)\d+()'): S[0]=sub(S[0],p,str(num))
            t=''.join(S)
        t=player(t,full); json.loads(t); out.append(join(r,[(s,t)]))
    return th,records(th),out,cs
def main():
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('what',choices=['add','remove']); a.add_argument('folder',nargs='?'); a.add_argument('--rider',default=''); a.add_argument('--name',default=''); a.add_argument('--number',default=''); a.add_argument('--choice'); a=a.parse_args(); who,full,num,P=a.rider,a.name,whole(a.number),[]
    if a.choice and os.path.exists(a.choice):
        w,n,num,P=choice(a.choice); who,full=who or w,full or n
    who='' if who==NONE else who; e=extra(who)
    if e: who='';num=e[0]; full=full or e[1]
    L0={n.lower():n for _,n,_ in ALL}
    mine=ischoice(who,full)
    if mine: who,full='',full or ME[1] # number 159 is his
    if who and who.lower() not in L0: print(f'"{who}" is not one of the riders; nothing was changed.'); return 4
    if mine or who: num,P=0,[]
    if num==ME[0] or num>999: print(f'Pick a number from 1 to 999, but not {ME[0]}: that is Michael Wellington\'s. Nothing was changed.'); return 5
    who=L0.get(who.lower(),''); full=clean(full) or who or 'Player'
    d=a.folder or os.path.join(os.environ.get('LOCALAPPDATA',''),'Ride5','Saved','SaveGames'); f=os.path.join(d,'RCPersonalPresets.sav')
    if not os.path.exists(f): print('No RIDE 5 saves found in',d,'- start the game once, close it, then run this again.'); return 2
    b=open(f,'rb').read(); th,tl,tr,cs=ours(who,full,mine,num,P)
    if TAG in b: h,R,cs=parts(b); L=records(h); assert len(L)==len(R),'this save file has a form I do not know; nothing was changed'
    else: h,L,R=None,[],[]
    old=[name(r) in NAMES for r in R]; L=[x for x,y in zip(L,old) if not y]; R=[x for x,y in zip(R,old) if not y]
    if a.what=='add':
        if len(L)+len(tl)>25: print('There are not two free competition slots (25 at most); delete some in the game first. Nothing was changed.'); return 3
        L=L+tl; R=R+tr; h=h or th # an empty file has no list yet: use the head of ours
    elif not any(old): print('The seasons are not there.'); return 0
    o=both(h,list(zip(L,R)),cs) if L else open(os.path.join(H,'empty.bin'),'rb').read(); x,y,_=parts(o) if L else (o,[],0); assert len(y)==len(R) and [name(r) for r in y]==[name(r) for r in R]
    shutil.copy2(f,f+time.strftime('.before-cb500-%Y%m%d-%H%M%S')); open(f+'.new','wb').write(o); os.replace(f+'.new',f)
    print((f'Seasons added for {full}'+(', on the white 159.' if mine else f', riding number {RODE[0]} in British Historic Racing and {RODE[1]} in Bemsee. Michael Wellington has that place on the grid.')+' Race > Race Creator > My Competitions.') if a.what=='add' else 'Seasons removed.'); return 0
if __name__=='__main__': sys.exit(main())
