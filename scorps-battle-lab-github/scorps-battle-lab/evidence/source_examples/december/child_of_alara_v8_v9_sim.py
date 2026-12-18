import random, collections, statistics, itertools, math
C='WUBRG'
fetch=dict(zip('Arid Mesa|Bloodstained Mire|Flooded Strand|Marsh Flats|Misty Rainforest|Polluted Delta|Scalding Tarn|Verdant Catacombs|Windswept Heath|Wooded Foothills'.split('|'),['RW','BR','WU','WB','UG','UB','UR','BG','WG','RG']))
typed=dict(zip('Blood Crypt|Breeding Pool|Godless Shrine|Hallowed Fountain|Overgrown Tomb|Sacred Foundry|Steam Vents|Stomping Ground|Temple Garden|Watery Grave|Indatha Triome|Ketria Triome|Zagoth Triome|Forest|Island|Mountain|Plains|Swamp'.split('|'),['BR','UG','WB','WU','BG','RW','UR','RG','WG','UB','WBG','URG','UBG','G','U','R','W','B']))
other={'Boseiju':'G','City of Brass':C,'Command Tower':C,'Exotic Orchard':C,'Field of the Dead':'X','Mana Confluence':C,'Otawara':'U','Reflecting Pool':C,'The World Tree':'G'}
# spells: generic cost, colored pips
raw='''Erebos:3B
God-Eternal Rhonas:3GG
Iroas:2RW
Karametra:3GW
Klothys:1RG
Nylea:3G
Purphoros:4R
Rhonas:2G
Sab-Sunen:3GU
Thassa:2U
The Scarab God:3UB
Xenagos:3RG
Zur:WUB
Birds: G
Bloom Tender:1G
Chrome Mox:0
Delighted Halfling:G
Farseek:1G
Mox Diamond:0
Nature's Lore:1G
Sakura-Tribe Elder:1G
Search for Tomorrow:2G
Skyclave Relic:3
Skyshroud Claim:3G
Sol Ring:1
The Mind Stone:1W
The Soul Stone:1B
Three Visits:1G
Urza's Incubator:3
Burnt Offering:B
Diabolic Intent:1B
Eldritch Evolution:1GG
Greater Gargadon:R
Life's Legacy:1G
Natural Order:2GG
Village Rites:B
Gift of Immortality:2W
Kaya's Ghostform:B
Malakir Rebirth:B
Not Dead After All:B
Reanimate:B
Mystic Remora:U
Rhystic Study:2U
Sylvan Library:1G
The One Ring:4
Assassin's Trophy:BG
Boros Charm:RW
Deflecting Swat:2R
Heroic Intervention:1G
Path to Exile:W
Swan Song:U
Swords to Plowshares:W
Teferi's Protection:2W
Crop Rotation:G
Demonic Tutor:1B
Wargate:GWU
Akroma's Will:3W
Berserk:G
Chandra's Ignition:3RR
Coalition Victory:3WUBRG
Leyline of the Guildpact:0
Tainted Strike:B'''
# Leyline costs 4 hybrid; approximate 4 any of W/G/U/B/R, pregame if opening
cost={};
for s in raw.splitlines():
 n,k=s.split(':');k=k.strip();cost[n]=(int(k[0]) if k[0].isdigit() else 0,''.join(x for x in k if x in C))
cost['Leyline of the Guildpact']=(4,'');cost['Child']=(0,C)
lands=set(fetch)|set(typed)|set(other); deck=list(fetch)+list(typed)+list(other)+[x for x in cost if x!='Child'];assert len(deck)==99,len(deck)
gods={'Erebos':(5,'B',5),'God-Eternal Rhonas':(5,'',0),'Iroas':(7,'RW',7),'Karametra':(6,'GW',7),'Klothys':(4,'RG',7),'Nylea':(5,'G',5),'Purphoros':(7,'R',5),'Rhonas':(5,'',0),'Sab-Sunen':(6,'',0),'Thassa':(5,'U',5),'The Scarab God':(5,'',0),'Xenagos':(6,'RG',7)}
# Sab-Sunen 6/6 starts, counter upkeep; verify separately
ind=set(gods)-{'God-Eternal Rhonas','The Scarab God'}|{'The One Ring','Skyclave Relic','The Mind Stone','The Soul Stone'}
rocks={'Sol Ring':('X',2),'Chrome Mox':(C,1),'Mox Diamond':(C,1),'Skyclave Relic':(C,1),'The Mind Stone':('W',1),'The Soul Stone':('B',1)}
dorks={'Birds','Bloom Tender','Delighted Halfling'}
ramps={'Farseek','Nature\'s Lore','Three Visits','Skyshroud Claim','Search for Tomorrow','Sakura-Tribe Elder'}
engines={'Mystic Remora','Rhystic Study','Sylvan Library','The One Ring'}
sacs={'Burnt Offering','Diabolic Intent','Eldritch Evolution','Life\'s Legacy','Natural Order','Village Rites'}
rev={'Gift of Immortality','Kaya\'s Ghostform','Malakir Rebirth','Not Dead After All','Reanimate'}
rem={'Assassin\'s Trophy','Path to Exile','Swords to Plowshares'}
class Game:
 def __init__(self,seed,n,defense):
  self.r=random.Random(seed);self.n=n;self.defense=defense;self.lib=deck[:];self.r.shuffle(self.lib);self.h=self.lib[:7];self.lib=self.lib[7:];self.b={};self.l=[];self.t=0;self.tax=0;self.grave=False;self.anim=set();self.wipes=0;self.firstchild=0;self.firstgod=0;self.firstwipe=0;self.tree=0;self.destroyed=0;self.hp=[40]*n;self.cd=[0]*n;self.poison=[0]*n;self.blocks=[0]*n;self.used=[];self.garg=0;self.zombies=[];self.sab=0;self.suspend=0;self.prewipe=None;self.postwipe=None;self.lostmana=0;self.ring=0;self.stats=collections.Counter();self.aura=None;self.chrome='';self.floating=[]
  if not 2<=sum(x in lands or x=='Malakir Rebirth' for x in self.h)<=5:
   self.lib+=self.h;self.r.shuffle(self.lib);self.h=self.lib[:7];self.lib=self.lib[7:]
  if 'Leyline of the Guildpact' in self.h:self.h.remove('Leyline of the Guildpact');self.b['Leyline of the Guildpact']=0
 def draw(self,n=1):self.h+=self.lib[:n];self.lib=self.lib[n:]
 def addland(self,x,tapped=False):
  self.l.append((x,self.t if tapped else -1));
  if any(y=='Field of the Dead' for y,_ in self.l) and len(self.l)>=7:self.zombies.append(self.t)
 def getland(self,allowed,tapped=False,basic=False):
  opts=[x for x in self.lib if x in typed and set(typed[x])&set(allowed) and (not basic or len(typed[x])==1)]
  if not opts:return False
  coverage=collections.Counter(c for x,_ in self.l for c in typed.get(x,other.get(x,'')))
  x=max(opts,key=lambda x:sum(1/(1+coverage[c]) for c in typed[x])-.75*(len(typed[x])==3));self.lib.remove(x);self.addland(x,tapped or len(typed[x])==3);return True
 def landplay(self):
  opts=[x for x in self.h if x in lands or x=='Malakir Rebirth']
  if not opts:return False
  coverage=collections.Counter(c for x,_ in self.l for c in typed.get(x,other.get(x,'')))
  def score(x):
   if x=='The World Tree':return 5 if len(self.l)>=4 else -.5
   if x=='Field of the Dead':return 4 if len(self.l)>=5 else -2
   if x in fetch:return 4+sum(1/(1+coverage[c]) for c in fetch[x])*.2
   s=typed.get(x,other.get(x,'B'));return sum(1/(1+coverage[c]) for c in s)+ (1.8 if 'G' in s and coverage['G']==0 else 0) -(1.2 if len(s)==3 else 0)-(2 if x=='Malakir Rebirth' else 0)
  x=max(opts,key=score);self.h.remove(x)
  if x in fetch:
   if any(y=='Field of the Dead' for y,_ in self.l) and len(self.l)>=6:self.zombies.append(self.t)
   self.getland(fetch[x]);
  else:self.addland(x,x in ('The World Tree','Field of the Dead','Malakir Rebirth') or len(typed.get(x,''))==3)
  return True
 def sources(self):
  allc='Leyline of the Guildpact' in self.b or (len(self.l)>=6 and any(x=='The World Tree' for x,_ in self.l));a=[]
  for x,t in self.l:
   if t!=self.t:a.append((x,C if allc else typed.get(x,other.get(x,'B'))))
  for x in self.b:
   if x in rocks:
    s,n=rocks[x];s=self.chrome if x=='Chrome Mox' else s;a.extend((x+str(i),s) for i in range(n))
   if x in dorks and self.b[x]<self.t:
    if x=='Bloom Tender':
     colors=set('G')
     for y in self.b:colors.update(cost.get(y,(0,''))[1]);
     if 'Leyline of the Guildpact' in self.b:colors=set(C)
     a.extend((x+c,c) for c in colors)
    else:a.append((x,C))
  return [(x,s) for x,s in a+self.floating if x not in self.used]
 def pay(self,g,p,commit=False,exclude=''):
  a=[(x,s) for x,s in self.sources() if x!=exclude];p=list(p);p.sort(key=lambda c:sum(c in s for x,s in a));chosen=[]
  def f(i,left):
   if i==len(p):return left if len(left)>=g else None
   seen=set()
   for x,s in sorted(left,key=lambda z:len(z[1])):
    if s in seen:continue
    seen.add(s)
    if p[i] in s:
     res=f(i+1,[(y,q) for y,q in left if y!=x]);
     if res is not None:return res
   return None
  if len(a)<g+len(p):return False
  left=f(0,a)
  if left is None:return False
  if commit:
   self.used.extend(x for x,s in a if (x,s) not in left);self.used.extend(x for x,s in sorted(left,key=lambda z:len(z[1]))[:g])
   if 'Lotus Petal0' in self.used:self.b.pop('Lotus Petal',None)
  return True
 def castpay(self,x,commit=False):
  g,p=cost[x];g+=self.tax if x=='Child' else 0
  if x in gods:g=max(0,g-(2 if 'Urza\'s Incubator' in self.b else 0)-(1 if 'Nylea' in self.b else 0))
  return self.pay(g,p,commit)
 def put(self,x):
  self.b[x]=self.t
  if x in gods:
   if not self.firstgod:self.firstgod=self.t
   if x=='Sab-Sunen':self.sab=0
  if x=='Child':
   if not self.firstchild:self.firstchild=self.t
  if x=='The One Ring':self.ring=0
 def creature(self,x):
  if x not in gods:return x in dorks or x in {'Child','Zur','Greater Gargadon'}
  _,colors,k=gods[x];dev=sum(sum(c in colors for c in cost.get(y,(0,''))[1]) for y in self.b)
  if 'Leyline of the Guildpact' in self.b and colors:dev+=sum(bool(set(colors)&set(h)) for h in ['GW','GU','BG','RG']) # optimistic hybrid match for W/G etc; corrected below in note
  if x=='Rhonas':return True
  return x in self.anim or not k or dev>=k
 def power(self,x):
  if x in self.anim:return sum(cost[x][0:1])+len(cost[x][1])
  if x=='Sab-Sunen':return 6+self.sab
  return gods.get(x,(6 if x=='Child' else 9 if x=='Greater Gargadon' else 1 if x in dorks else 1,'',0))[0]
 def attackers(self):
  return [(x,self.power(x)) for x in self.b if self.creature(x) and x not in dorks and (x!='Rhonas' or any(y!=x and self.creature(y) and self.power(y)>=4 for y in self.b)) and (self.b[x]<self.t or 'Purphoros' in self.b) and not (x=='Sab-Sunen' and self.sab%2==1)]+[('Zombie'+str(i),2) for i,t in enumerate(self.zombies) if t<self.t or 'Purphoros' in self.b]
 def wipe(self):
  if self.prewipe is None:
   self.prewipe=len(self.l)+sum(rocks[x][1] for x in self.b if x in rocks and x!='Lotus Petal');self.postwipe=len(self.l)+sum(rocks[x][1] for x in self.b if x in rocks and x in ind);self.lostmana=self.prewipe-self.postwipe
  self.wipes+=1;self.firstwipe=self.firstwipe or self.t;self.blocks=[0]*self.n;self.b.pop('Child',None);self.grave='Reanimate' in self.h or bool(self.aura)
  for x in list(self.b):
   if x not in ind:
    self.b.pop(x);self.destroyed+=1
    if x=='The Scarab God':self.h.append(x)
    if x=='God-Eternal Rhonas':self.lib.insert(min(2,len(self.lib)),x)
  self.zombies=[]
  if self.aura:self.put('Child');self.grave=False;self.aura=None
 def tutor(self,x):
  if x in self.lib:self.lib.remove(x);self.h.append(x);return True
  return False
 def choosegod(self,eligible):
  opts=[x for x in ['Xenagos','Sab-Sunen','Karametra','Purphoros','Thassa','Nylea','Rhonas','Iroas','The Scarab God','God-Eternal Rhonas','Klothys','Erebos'] if x in self.lib and eligible(x)]
  if opts:x=opts[0];self.lib.remove(x);self.put(x)
 def step(self):
  self.used=[];self.floating=[]
  if self.suspend:
   self.suspend-=1
   if not self.suspend:self.getland(C,False,True)
  if self.t>1 or self.n>1:self.draw()
  if self.defense and self.t>=3:
   for i in range(self.n):
    if self.alive(i) and self.r.random()<.65:self.blocks[i]=min(5,self.blocks[i]+1)
  if 'Sab-Sunen' in self.b:
   self.sab+=1
   if self.sab%2==0:self.draw(2)
  if 'The One Ring' in self.b:self.ring+=1;self.draw(self.ring)
  if 'Rhystic Study' in self.b:self.draw(sum(self.r.random()<.65 for i in range(self.n)))
  if 'Mystic Remora' in self.b:
   if self.t-self.b['Mystic Remora']<=2:self.draw(sum(self.r.random()<.6 for i in range(self.n)));self.pay(self.t-self.b['Mystic Remora'],'',True)
   else:self.b.pop('Mystic Remora')
  if 'Sylvan Library' in self.b:self.draw(1)
  if 'Klothys' in self.b and self.t>3:
   for i in range(self.n):self.hp[i]-=2
  if self.garg:
   self.garg-=1
   if not self.garg:self.put('Greater Gargadon')
  self.landplay()
  if 'Exploration' in self.b:self.landplay()
  # mana development first; tutor and board development next
  for _ in range(30):
   action=False
   if 'Coalition Victory' in self.h and self.coalition() and self.castpay('Coalition Victory',True):return 'Coalition Victory'
   if any(x=='The World Tree' and t!=self.t for x,t in self.l) and self.tree==0 and 'The World Tree' not in self.used and self.pay(0,C*2,True,exclude='The World Tree'):
    self.tree=self.t;self.l=[(x,t) for x,t in self.l if x!='The World Tree'];
    for x in list(self.lib):
     if x in gods:self.lib.remove(x);self.put(x)
    action=True
   if action:continue
   order=['Burgeoning','Exploration','Lotus Petal','Mox Diamond','Chrome Mox','Sol Ring','Birds','Delighted Halfling','Bloom Tender','Nature\'s Lore','Three Visits','Farseek','Rampant Growth','Shared Roots','Into the North','Edge of Autumn','Explore','Harrow','Sakura-Tribe Elder','Search for Tomorrow','The Mind Stone','The Soul Stone','Skyclave Relic','Urza\'s Incubator','Skyshroud Claim','The One Ring','Rhystic Study','Sylvan Library','Mystic Remora','Greater Gargadon','Leyline of the Guildpact','Zur']
   if self.t>=5:order=['The One Ring','Rhystic Study','Sylvan Library']+[x for x in order if x not in ['The One Ring','Rhystic Study','Sylvan Library']]
   for x in order:
    if x not in self.h:continue
    if x=='Search for Tomorrow' and self.t<3 and self.pay(0,'G',True):
     self.h.remove(x);self.suspend=2;action=True;break
    if not self.castpay(x):continue
    if x=='Mox Diamond' and not any(y in lands for y in self.h):continue
    if x=='Chrome Mox' and not any(y in cost and cost[y][1] and y not in gods and y!=x for y in self.h):continue
    if x=='Harrow' and (len(self.l)<3 or sum(y in basics for y in self.lib)<2):continue
    if x=='Edge of Autumn' and len(self.l)>4:continue
    if x=='Greater Gargadon' and (self.garg or 'Greater Gargadon' in self.b):continue
    self.castpay(x,True);self.h.remove(x);self.stats[x]+=1
    if x=='Mox Diamond':self.h.remove(next(y for y in self.h if y in lands));self.put(x)
    elif x=='Chrome Mox':
     y=next(y for y in self.h if y in cost and cost[y][1] and y not in gods);self.chrome=cost[y][1];self.h.remove(y);self.put(x)
    elif x=='Lotus Petal':self.put(x)
    elif x=='Exploration':self.put(x);self.landplay()
    elif x=='Explore':self.draw();self.landplay()
    elif x=='Burgeoning':self.put(x)
    elif x=='Harrow':
     self.l.pop(next((i for i,(y,t) in enumerate(self.l) if y in self.used),0));self.getland(C,False,True);self.getland(C,False,True)
    elif x in ramps:
     for _ in range(2 if x=='Skyshroud Claim' else 1):self.getland('G' if x in ("Nature's Lore",'Three Visits','Skyshroud Claim') else 'WUBR' if x=='Farseek' else C,x not in ("Nature's Lore",'Three Visits','Skyshroud Claim','Search for Tomorrow'),x in ('Search for Tomorrow','Sakura-Tribe Elder','Rampant Growth','Shared Roots','Into the North','Edge of Autumn'))
    elif x=='Greater Gargadon':self.garg=10
    else:self.put(x)
    action=True;break
   if action:continue
   # search for tree at high mana or victory if Child is present
   for x in ['Crop Rotation','Demonic Tutor','Wargate']:
    if x not in self.h or not self.castpay(x):continue
    goal='The World Tree' if x!='Demonic Tutor' or len(self.l)<6 or 'Child' not in self.b else 'Coalition Victory'
    if goal not in self.lib:continue
    if x=='Crop Rotation' and (len(self.l)<3 or 'The World Tree' in [y for y,t in self.l]):continue
    self.castpay(x,True);self.h.remove(x);self.lib.remove(goal);self.stats[x]+=1
    if x=='Demonic Tutor':self.h.append(goal)
    else:
     if x=='Crop Rotation':self.l.pop(0)
     self.addland(goal,True)
    action=True;break
   if action:continue
   # commander recovery, or cast if available
   if 'Child' not in self.b:
    if self.grave and 'Reanimate' in self.h and self.castpay('Reanimate',True):self.h.remove('Reanimate');self.put('Child');self.grave=False;continue
    if not self.grave and self.castpay('Child',True):self.put('Child');self.tax+=2;continue
    if self.grave and self.castpay('Child',True):self.put('Child');self.tax+=2;self.grave=False;continue
   # protect and wipe when blockers meaningful; don't wipe if holding Victory and approaching 8
   need=self.defense and sum(self.blocks)>=max(2,self.n) and 'Coalition Victory' not in self.h
   if need and 'Child' not in self.b and sum(self.blocks)>=3:
    for z in ['Damn','Blasphemous Act']:
     if z in self.h and (self.pay(2,'WW',True) if z=='Damn' else self.pay(max(0,8-sum(self.blocks)-sum(self.creature(y) for y in self.b)),'R',True)):
      self.h.remove(z);self.blocks=[0]*self.n;self.b={y:t for y,t in self.b.items() if y in ind or not self.creature(y)};break
   if 'Child' in self.b and need:
    for x in ['Gift of Immortality',"Kaya's Ghostform",'Not Dead After All','Malakir Rebirth']:
     if not self.aura and x in self.h and self.castpay(x,True):self.h.remove(x);self.aura=x;break
    if 'Damn' in self.h and self.pay(0,'BB',True):self.h.remove('Damn');self.wipe();continue
    if 'Blasphemous Act' in self.h and self.pay(max(0,8-sum(self.blocks)-sum(self.creature(y) for y in self.b)),'R',True):self.h.remove('Blasphemous Act');self.wipe();continue
    if self.garg:
     self.garg=max(1,self.garg-1);self.wipe();continue
    for x in ['Burnt Offering','Life\'s Legacy','Village Rites','Eldritch Evolution','Natural Order','Diabolic Intent']:
     if x in self.h and self.castpay(x,True):
      self.h.remove(x);self.stats[x]+=1;self.wipe()
      if x in ['Life\'s Legacy','Village Rites']:self.draw(6 if x=="Life's Legacy" else 2)
      if x in ['Natural Order','Eldritch Evolution']:self.choosegod(lambda y:x!='Natural Order' or 'G' in cost[y][1])
      if x=='Diabolic Intent':self.tutor('Coalition Victory') or self.tutor('The World Tree')
      if x=='Burnt Offering':self.floating.extend(('offering'+str(j),'BR') for j in range(5))
      action=True;break
    if action:continue
   # natural order / evolution on dork (only eligible green for order; dork MV cap)
   fodder=next((x for x in self.b if x in dorks),None)
   if fodder:
    for x in ['Natural Order','Eldritch Evolution']:
     if x in self.h and self.castpay(x,True):self.h.remove(x);self.b.pop(fodder);self.choosegod(lambda y:('G' in cost[y][1]) if x=='Natural Order' else cost[y][0]+len(cost[y][1])<= (4 if fodder=='Bloom Tender' else 3));action=True;break
   if action:continue
   for x in ['Xenagos','Sab-Sunen','Karametra','Purphoros','Thassa','Nylea','Rhonas','Iroas','The Scarab God','God-Eternal Rhonas','Klothys','Erebos']:
    if x in self.h and self.castpay(x,True):
     self.h.remove(x);self.put(x);self.stats[x]+=1
     if 'Karametra' in self.b and x!='Karametra':self.getland('GW',True)
     action=True;break
   if action:continue
   if 'Zur' in self.b:
    for x in self.b:
     if x in gods and gods[x][2] and x not in self.anim and not self.creature(x) and self.pay(1,'W',True):self.anim.add(x);action=True;break
   if not action:break
  # combat; save mana for ignition combo if present
  atk=self.attackers();atk.sort(key=lambda x:x[1],reverse=True)
  if self.b.get('God-Eternal Rhonas')==self.t:atk=[(x,p*2 if x!='God-Eternal Rhonas' else p) for x,p in atk];atk.sort(key=lambda z:z[1],reverse=True)
  if atk and 'Xenagos' in self.b:atk[0]=(atk[0][0],atk[0][1]*2)
  # ignition with infect can win before/after combat; xenagos boost requires combat first but damage tracked here
  if atk and atk[0][1]>=9 and 'Chandra\'s Ignition' in self.h and 'Tainted Strike' in self.h and self.pay(3,'RRB',True):return 'Ignition + infect'
  if atk and 'Chandra\'s Ignition' in self.h and all(not self.alive(i) or self.hp[i]<=atk[0][1] for i in range(self.n)) and self.castpay("Chandra's Ignition",True):return 'Ignition damage'
  # burst only when useful; evaluate remaining opponents
  burst=None
  if atk and 'Akroma\'s Will' in self.h and 'Child' in self.b and self.castpay("Akroma's Will") and sum(p for _,p in atk)*2>=20:
   self.castpay("Akroma's Will",True);self.h.remove("Akroma's Will");atk=[(x,p*2) for x,p in atk];burst='Akroma\'s Will'
  elif atk and 'Berserk' in self.h and self.castpay('Berserk') and (atk[0][1]>=10):
   self.castpay('Berserk',True);self.h.remove('Berserk');atk[0]=(atk[0][0],atk[0][1]*2);burst='Berserk'
  elif atk and 'Boros Charm' in self.h and self.castpay('Boros Charm') and atk[0][1]>=10:
   self.castpay('Boros Charm',True);self.h.remove('Boros Charm');atk[0]=(atk[0][0],atk[0][1]*2);burst='Boros Charm'
  last='Ordinary combat';
  for x,p in atk:
   alive=[i for i in range(self.n) if self.alive(i)]
   if not alive:break
   i=min(alive,key=lambda i:min(self.hp[i],21-self.cd[i]) if x=='Child' else self.hp[i]);block=self.blocks[i]
   evade=burst=="Akroma's Will" or ('Iroas' in self.b and block<2)
   if not evade and 'Thassa' in self.b and block and self.pay(1,'U',True):evade=True
   trample=x in ('Child','Sab-Sunen') or x=='Greater Gargadon' and False or burst=='Berserk'
   if self.defense and block and not evade:
    self.blocks[i]-=1;p=max(0,p-3) if trample else 0
   if p>=9 and 'Tainted Strike' in self.h and self.castpay('Tainted Strike',True):self.h.remove('Tainted Strike');self.poison[i]+=p+1;last='Combat poison'
   else:
    self.hp[i]-=p
    if x=='Child':self.cd[i]+=p
    last='Commander damage' if self.cd[i]>=21 else ('World Tree combat' if self.tree else 'Burst combat' if burst else 'Ordinary combat')
  if not any(self.alive(i) for i in range(self.n)):return last
  if self.aura in ('Malakir Rebirth','Not Dead After All'):self.aura=None
  if 'Burgeoning' in self.b:
   for _ in range(self.n):self.landplay()
  return None
 def alive(self,i):return self.hp[i]>0 and self.cd[i]<21 and self.poison[i]<10
 def coalition(self):
  types=set(c for x,t in self.l for c in typed.get(x,''));colors=set(c for x in self.b if self.creature(x) for c in cost.get(x,(0,''))[1]);
  if 'Leyline of the Guildpact' in self.b and self.l and (any(self.creature(x) for x in self.b) or self.zombies):return True
  return set(C)<=types and set(C)<=colors
 def run(self):
  for self.t in range(1,21):
   w=self.step()
   if w:return self.t,w
  return 21,'Unfinished'

# V8/V9 configuration. Internal Forest2 and Swamp2 distinguish identical basic copies.
base_cost=cost.copy();base_deck=deck[:];base_rocks=rocks.copy()
for x in ['The Scarab God','God-Eternal Rhonas']:gods.pop(x)
for x in ['Field of the Dead']:other.pop(x)
other['Yavimaya Coast']='UG'
typed.update({'Forest2':'G','Swamp2':'B'})
basics={x for x in typed if len(typed[x])==1}
lands=set(fetch)|set(typed)|set(other)
remove={'The Scarab God','God-Eternal Rhonas','Birds','Bloom Tender','Delighted Halfling','Skyshroud Claim',"Urza's Incubator",'Village Rites','Path to Exile','Berserk',"Chandra's Ignition",'Tainted Strike','Field of the Dead'}
add={'Burgeoning':(0,'G'),'Exploration':(0,'G'),'Lotus Petal':(0,''),'Rampant Growth':(1,'G'),'Shared Roots':(1,'G'),'Harrow':(2,'G'),'Damn':(0,'BB'),'Blasphemous Act':(8,'R'),'Mana Drain':(0,'UU'),'Flusterstorm':(0,'U')}
ramps.update({'Rampant Growth','Shared Roots','Into the North','Edge of Autumn'})
dorks.clear()
# fixes: separate permanent land types from mana production; unique names; conditional draw engines remain heuristic
def configure(v):
 global deck,cost,rocks
 cost={x:y for x,y in base_cost.items() if x not in remove};cost.update(add)
 deck=[x for x in base_deck if x not in remove]+list(add)+['Forest2','Swamp2','Yavimaya Coast']
 rocks=base_rocks.copy();rocks['Lotus Petal']=(C,1)
 if v==9:
  for x in ['Chrome Mox','Mox Diamond','Sol Ring']:deck.remove(x);cost.pop(x);rocks.pop(x)
  cost.update({'Into the North':(1,'G'),'Edge of Autumn':(1,'G'),'Explore':(1,'G')});deck+=['Into the North','Edge of Autumn','Explore']
 assert len(deck)==99,(v,len(deck))
if __name__=='__main__':
 import json,sys
 N=int(sys.argv[1]) if len(sys.argv)>1 else 300
 for v in [8,9]:
  configure(v)
  for n in (1,2,3):
   for d in (False,True):
    rows=[]
    for k in range(N):
     g=Game(100000*n+10000*d+k,n,d);t,w=g.run();rows.append((t,w,g.firstchild,g.firstgod,g.firstwipe,g.wipes,g.prewipe,g.postwipe,g.lostmana))
    wins=[r for r in rows if r[0]<=20]; wiped=[r for r in rows if r[6] is not None];a=lambda i:round(statistics.mean(r[i] for r in wiped),2) if wiped else None
    print(json.dumps(dict(v=v,p=n+1,d=d,N=N,complete=len(wins),avg=round(statistics.mean(r[0] for r in wins),2),cdf={t:sum(r[0]<=t for r in rows) for t in [6,7,8,9,10,12,15,20]},routes=dict(collections.Counter(r[1] for r in wins)),child3=sum(0<r[2]<=3 for r in rows),child4=sum(0<r[2]<=4 for r in rows),child5=sum(0<r[2]<=5 for r in rows),wipe5=sum(0<r[4]<=5 for r in rows),wipe_games=len(wiped),pre=a(6),post=a(7),lost=a(8),wipes=round(statistics.mean(r[5] for r in rows),2))),flush=True)
