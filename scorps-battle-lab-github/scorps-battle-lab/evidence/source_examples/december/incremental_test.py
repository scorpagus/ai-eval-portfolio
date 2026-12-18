import json,random,glob,collections,functools,pathlib
P=pathlib.Path(__file__).parent
x=json.load(open(glob.glob('/mnt/data/Scorp_EDH_Collection_Updated*.json')[0]));d=next(d for d in x['decks'] if d['summary']['commander_name']=='The Infamous Cruelclaw'); rows=[c for c in d['detail']['cards'] if c['zone']=='main'];base=[c['name'] for c in rows for _ in range(c['quantity'])];mv={c['name']:c['cmc'] for c in rows};lands={c['name'] for c in rows if 'Land' in c['type_line']}
black={'Swamp','Bojuka Bog',"Shizo, Death's Storehouse",'Takenuma, Abandoned Mire','The Black Gate'};red={'Mountain','Arena of Glory'};gray={'Access Tunnel',"Rogue's Passage"};fetch={'Bloodstained Mire','Marsh Flats','Polluted Delta','Prismatic Vista','Scalding Tarn','Wooded Foothills'}
rock={'Sol Ring':1,'Arcane Signet':2,'Fellwar Stone':2,'Talisman of Indulgence':2,'Rakdos Signet':2,'Mind Stone':2}; swaps=[("Chandra's Ignition",'Rakdos Signet'),('Whispersilk Cloak','Dark Ritual'),('Cruel Tutor','Mind Stone'),('Scheming Symmetry','Fell the Profane // Fell Mire')];mv.update({'Rakdos Signet':2,'Dark Ritual':1,'Mind Stone':2,'Fell the Profane // Fell Mire':4});lands.add('Fell the Profane // Fell Mire');black.add('Fell the Profane // Fell Mire')
# B,R,generic-only,flexible B/R. Signet needs one input, then produces BR.
def add(p,k,n=1):q=list(p);q['BRGF'.index(k)]+=n;return tuple(q)
@functools.lru_cache(None)
def pay(p,sg,g,b,r):
    opts=[(p,sg)];out=[]
    if sg:
        for i,n in enumerate(p):
            if n:
                q=list(p);q[i]-=1;q[0]+=1;q[1]+=1;opts.append((tuple(q),False))
    for q,s in opts:
        for fb in range(b+1):
            for fr in range(r+1):
                z=[q[0]-b+fb,q[1]-r+fr,q[2],q[3]-fb-fr]
                if min(z)<0 or sum(z)<g:continue
                rem=g
                for i in (2,0,1,3):k=min(rem,z[i]);z[i]-=k;rem-=k
                out.append((tuple(z),s))
    return max(out,key=lambda a:(sum(a[0])+int(a[1]),a[0][3],min(a[0][0],a[0][1]),a[0][2],a[1])) if out else None

def landopts(n,board,h,lib):
    ty=[a[2] for a in board];sw=any('B' in a for a in ty);mo=any('R' in a for a in ty);basics=sum(a[0] in ('Mountain','Swamp') for a in board)
    if n in fetch:
        opts=[]
        if n in ('Bloodstained Mire','Marsh Flats','Polluted Delta','Prismatic Vista') and 'Swamp' in lib:opts.append(('B',True,'B','Swamp'))
        if n in ('Bloodstained Mire','Scalding Tarn','Wooded Foothills','Prismatic Vista') and 'Mountain' in lib:opts.append(('R',True,'R','Mountain'))
        if n!='Prismatic Vista' and 'Blood Crypt' in lib:opts.append(('F',True,'BR','Blood Crypt'))
        return opts
    k='B' if n in black else 'R' if n in red else 'G' if n in gray else 'F';typed='BR' if n in ('Blood Crypt','Smoldering Marsh') else 'B' if n=='Swamp' else 'R' if n=='Mountain' else ''
    u=not(n in ('Luxury Suite','Bojuka Bog') or n=='Arena of Glory' and not mo or n=='Blackcleave Cliffs' and len(board)>2 or n=='Dragonskull Summit' and not(sw or mo) or n=='Haunted Ridge' and len(board)<2 or n=='Smoldering Marsh' and basics<2 or n=='Foreboding Ruins' and not any(y in ('Swamp','Mountain','Blood Crypt','Smoldering Marsh') for y in h if y!=n))
    if n.startswith('Blightstep Pathway'):return [('B',True,'',None),('R',True,'',None)]
    return [(k,u,typed,None)]
def rmana(n,foe):return ('G',2) if n=='Sol Ring' else ('G',1) if n=='Mind Stone' or n=='Fellwar Stone' and foe=='green' else ('F',1)
def run(deck,seed,mode):
    rng=random.Random(seed);onplay=seed%2==0;foe='green' if seed%4<2 else 'rakdos'
    for m in range(3):
        lib=list(deck);rng.shuffle(lib);h=lib[:7];lib=lib[7:];lc=sum(n in lands for n in h)
        if 2<=lc<=4 or m==2:break
    for _ in range(m):
        n=max((n for n in h if n not in lands and n not in rock and n!='Dark Ritual'),key=lambda n:mv[n],default=h[-1]);h.remove(n);lib.append(n)
    board=[];rocks=[];first=99;second=99;destroyed=False;removed=False;cast=False
    for t in range(1,7):
        if t>1 or not onplay:h.append(lib.pop(0))
        opts=[]
        for n in dict.fromkeys(h):
            if n not in lands:continue
            for k,u,ty,f in landopts(n,board,h,lib):
                ks=[a[1] for a in board]+[k];both=int(('B' in ks and 'R' in ks) or ('F' in ks and len([v for v in ks if v!='G'])>=2));colors=int('B' in ks or 'F' in ks)+int('R' in ks or 'F' in ks)
                opts.append(((int(u),both,colors,int(k=='F'),int(n in ('Swamp','Mountain','Blood Crypt'))),n,k,u,ty,f or ''))
        p=(0,0,0,0)
        for _,k,_ in board:p=add(p,k)
        if opts:
            _,n,k,u,ty,f=max(opts);h.remove(n)
            if f:lib.remove(f);rng.shuffle(lib)
            board.append((f or n,k,ty));p=add(p,k) if u else p
        sg='Rakdos Signet' in rocks
        for n in rocks:
            if n!='Rakdos Signet':k,v=rmana(n,foe);p=add(p,k,v)
        for _ in range(8):
            cost=3 if first==99 else 5
            if not cast:
                a=pay(p,sg,cost-2,1,1)
                if a:
                    p,sg=a;cast=True
                    if first==99:first=t
                    else:second=t
                    break
                if 'Dark Ritual' in h:
                    a=pay(p,sg,0,1,0)
                    if a:
                        q,s=a;q=add(q,'B',3)
                        if pay(q,s,cost-2,1,1):h.remove('Dark Ritual');p,sg=q,s;continue
            found=False
            for n in rock:
                if n not in h:continue
                a=pay(p,sg,rock[n],0,0)
                if a:
                    p,sg=a;h.remove(n);rocks.append(n)
                    if n=='Rakdos Signet':sg=True
                    else:k,v=rmana(n,foe);p=add(p,k,v)
                    found=True;break
            if not found:break
        if mode!='normal' and rocks and not destroyed:rocks.pop(0);destroyed=True
        if mode=='double' and cast and not removed:cast=False;removed=True
        if mode!='double' and first!=99:break
        if second!=99:break
    return first,second

def main():
    N=4000;results=[];deck=base.copy();assert len(deck)==99
    for i in range(5):
        if i:old,new=swaps[i-1];assert new not in deck;deck[deck.index(old)]=new
        rec={'version':i,'swaps':swaps[:i],'large_spells':sum(mv[n]>=7 for n in deck),'lands':sum(n in lands for n in deck),'rocks':sum(n in rock for n in deck)}
        for mode in ('normal','rock','double'):
            a=[run(deck,100000+j,mode) for j in range(N)];rec[mode]={f'cast_by_{t}':round(100*sum(z[0]<=t for z in a)/N,2) for t in (2,3,4,5,6)}
            if mode=='double':rec[mode].update({f'recast_by_{t}':round(100*sum(z[1]<=t for z in a)/N,2) for t in (4,5,6)})
        results.append(rec);print(rec,flush=True)
    (P/'results.json').write_text(json.dumps({'N_per_version_scenario':N,'results':results},indent=2));(P/'Cruelclaw_candidate.txt').write_text('1 The Infamous Cruelclaw\n\n'+'\n'.join(f'{v} {k}' for k,v in collections.Counter(deck).items())+'\n')
if __name__=='__main__':main()
