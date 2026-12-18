import random, collections, json, statistics as st
# name|generic mana|colored pips|base power (0 noncreature)|tags
raw='''Ares, God of War|1|BR|4|g
Bast, Panther Goddess|2|GW|4|git
Birgi, God of Storytelling|2|R|3|g
Djeru and Hazoret|2|RRW|5|g
Esika, God of the Tree|1|GG|1|g
God-Eternal Rhonas|3|GG|5|g
Hazoret, Godseeker|1|R|5|gi
Inga and Esika|2|GU|4|g
Iroas, God of Victory|2|RW|7|gi
Karametra, God of Harvests|3|GW|6|gi
Klothys, God of Destiny|1|RG|4|gi
Nylea, God of the Hunt|3|G|6|gi
Nylea, Keen-Eyed|3|G|5|gi
Ojer Kaslem, Deepest Growth|3|GG|6|gt
Purphoros, Bronze-Blooded|4|R|7|gi
Reidane, God of the Worthy|2|W|2|gf
Rhonas the Indomitable|2|G|5|gi
Sab-Sunen, Luxa Embodied|3|GU|6|git
Thassa, God of the Sea|2|U|5|gi
The Warring Triad|3||5|gft
Valki, God of Lies|1|B|2|g
Xenagos, God of Revels|3|RG|6|gi
Abaddon the Despoiler|2|UBR|5|t
Hajar, Loyal Bodyguard|0|RG|3|
Katilda, Dawnhart Prime|0|GW|1|
Kellan, the Kid|0|GWU|3|ft
Kethis, the Hidden Hand|0|WBG|3|
Kinnan, Bonder Prodigy|0|GU|2|
Laelia, the Blade Reforged|2|R|2|h
Reki, the History of Kamigawa|2|G|1|
Roaming Throne|4||4|n
Sakashima of a Thousand Faces|3|U|3|
Shanid, Sleepers' Scourge|1|RWB|2|
Sisay, Weatherlight Captain|2|W|2|
Yidris, Maelstrom Wielder|0|UBRG|5|t
Zur, Eternal Schemer|0|WUB|1|f
Arcane Signet|2||0|na
Birds of Paradise|0|G|1|nf
Bloom Tender|1|G|1|n
Delighted Halfling|0|G|1|n
Faeburrow Elder|1|GW|1|n
Farseek|1|G|0|ns
Nature's Lore|1|G|0|ns
Relic of Legends|3||0|a
Three Visits|1|G|0|ns
Urza's Incubator|3||0|na
Annie Joins Up|1|RGW|0|e
Bard Class|0|RG|0|ne
Kellan Joins Up|0|GWU|0|e
Leyline of the Guildpact|0|GGGG|0|ne
Crop Rotation|0|G|0|ns
Demonic Tutor|1|B|0|ns
The Great Henge|7|GG|0|a
The One Ring|4||0|a
Assassin's Trophy|0|BG|0|ns
Boros Charm|0|RW|0|ns
Heroic Intervention|1|G|0|ns
Swan Song|0|U|0|ns
Swords to Plowshares|0|W|0|ns
Teferi's Protection|2|W|0|ns
Blasphemous Act|8|R|0|ns
Urza's Ruinous Blast|4|W|0|s
Akroma's Will|3|W|0|ns
Jodah, the Unifier|0|WUBRG|5|'''
D={}
for row in raw.splitlines():
 n,g,c,p,t=row.split('|');D[n]=(int(g),c,int(p),t)
J='Jodah, the Unifier'; G=[n for n,v in D.items() if 'g' in v[3]]
L=dict(zip(['Arid Mesa','Bloodstained Mire','Flooded Strand','Marsh Flats','Misty Rainforest','Polluted Delta','Scalding Tarn','Verdant Catacombs','Windswept Heath','Wooded Foothills'],['RW','BR','WU','WB','GU','UB','UR','BG','GW','RG']))
fetch=set(L); L.update(dict(zip(['Blood Crypt','Breeding Pool','Godless Shrine','Hallowed Fountain','Overgrown Tomb','Sacred Foundry','Steam Vents','Stomping Ground','Temple Garden','Watery Grave'],['BR','GU','WB','WU','BG','RW','UR','RG','GW','UB'])))
L.update({'Forest':'G','Island':'U','Mountain':'R','Plains':'W','Swamp':'B','Boseiju, Who Endures':'G','City of Brass':'WUBRG','Command Tower':'WUBRG','Exotic Orchard':'WUBRG','Forbidden Orchard':'WUBRG','Mana Confluence':'WUBRG','Plaza of Heroes':'WUBRG~','Reflecting Pool':'WUBRG','Starting Town':'WUBRG','The World Tree':'G','Yavimaya Coast':'GU'})
DECK=list(L)+[n for n in D if n!=J];assert len(DECK)==99 and len(G)==22,(len(DECK),len(G))
DEV={'Iroas, God of Victory':('RW',7),'Karametra, God of Harvests':('GW',7),'Klothys, God of Destiny':('RG',7),'Nylea, God of the Hunt':('G',5),'Nylea, Keen-Eyed':('G',5),'Purphoros, Bronze-Blooded':('R',5),'Thassa, God of the Sea':('U',5),'Xenagos, God of Revels':('RG',7)}
ramp={'Birds of Paradise','Bloom Tender','Delighted Halfling','Faeburrow Elder','Arcane Signet','Farseek',"Nature's Lore",'Three Visits','Relic of Legends','Esika, God of the Tree','The Warring Triad','Katilda, Dawnhart Prime','Kinnan, Bonder Prodigy','Birgi, God of Storytelling','Urza\'s Incubator','Bard Class'}
protection={'Boros Charm','Heroic Intervention','Teferi\'s Protection','Swan Song'}
# simplified model, not a rules engine; source allocation is exact for modeled colors, mana abilities simplified.
def game(seed,opp,mode):
 r=random.Random(seed);lib=DECK.copy();r.shuffle(lib);hand=lib[:7];del lib[:7]
 if not 2<=sum(n in L for n in hand)<=4 or not any(n in ramp for n in hand):
  lib+=hand;r.shuffle(lib);hand=lib[:7];del lib[:7]
 board={};lands=[];grave=0;speed=0;tax=0;life=[40]*opp;cd=[0]*opp;blocks=[0]*opp;first=None;firstkill=None;firstchain=None;free=0;maxchain=0;maxspells=0;casted=set();seen=set(hand);attacked=set();snap={};removed=0;why=collections.Counter();turn=0;mana=[];spells=0;chain=0;damage=0;connected=False;plot=None;rh=False;bard=False;ring=0;counts=collections.Counter();lastwin=None; crest=False; tokens=0; token_ready=0; stats=collections.Counter()
 def draw(k=1):
  for _ in range(k):
   if lib: n=lib.pop(0);hand.append(n);seen.add(n)
 def active(n):
  if n=='Kolvori, God of Kinship' and crest:return False
  if not D[n][2]:return False
  if n in DEV:
   colors,req=DEV[n];return counts['dev'+n]>0 or sum(sum(D[x][1].count(c) for c in colors) for x in board)+ (sum(c in 'WUBRG' for c in colors) if 'Leyline of the Guildpact' in board else 0)>=req
  return n!='The Warring Triad' or grave>=8
 def legend(n):return 'n' not in D[n][3]
 def jcount():return int(J in board)+int('Sakashima of a Thousand Faces' in board and counts['copy'])
 def numleg():return sum(active(n) and legend(n) for n in board)
 def power(n):return D[n][2]+(jcount()*numleg() if legend(n) else 0)+counts[n]+(4 if n=='Kolvori, God of Kinship' and numleg()>=3 else 0)
 def addland(n=None,tapped=False):
  nonlocal grave
  if n is None:
   options=[x for x in lib if x in L and x not in fetch and (len(L[x])==2 or x in ['Forest','Plains','Swamp','Island','Mountain'])]
   if not options:return
   n=min(options,key=lambda x:sum(sum(c in q for q in lands) for c in L[x])/len(L[x]));lib.remove(n);r.shuffle(lib)
  if n in fetch:
   options=[x for x in lib if x in L and x not in fetch and len(L[x])<=2 and any(c in L[x] for c in L[n]) and x!='Yavimaya Coast' and x!='Boseiju, Who Endures' and x!='The World Tree']
   if options:
    n=min(options,key=lambda x:sum(sum(c in q for q in lands) for c in L[x])/len(L[x]));lib.remove(n);r.shuffle(lib);grave+=1
   else:return
  lands.append(L[n]);
  if not tapped and n!='The World Tree':mana.append(L[n])
 def pay(n,do=False):
  g,c,_,tags=D[n];g+=tax if n==J else 0
  if n=='Kolvori, God of Kinship' and J not in board:g,c=1,'G'
  if 'Kethis, the Hidden Hand' in board and legend(n):g=max(0,g-1)
  if 'Nylea, Keen-Eyed' in board and D[n][2]:g=max(0,g-1)
  if "Urza's Incubator" in board and 'g' in tags:g=max(0,g-2)
  if n=='The Great Henge':g=max(0,g-max([power(x) for x in board if active(x)]+[0]))
  if n=='Blasphemous Act':g=max(0,g-numleg()-sum(blocks))
  if bard and legend(n):c=c.replace('R','',1).replace('G','',1)
  if n=='Leyline of the Guildpact':c='';g=4 # hybrid approximation
  if len(mana)<g+len(c):return False
  def match(i,avail):
   if i==len(c):return avail
   for k in sorted(avail,key=lambda k:len(mana[k])):
    if c[i] in mana[k]:
     a=match(i+1,[x for x in avail if x!=k]);
     if a is not None:return a
   return None
  a=match(0,[i for i,q in enumerate(mana) if ("!" not in q or D[n][2]) and ("~" not in q or legend(n))])
  if a is None or len(a)<g:return False
  if do:
   valid=set(i for i,q in enumerate(mana) if ('!' not in q or D[n][2]) and ('~' not in q or legend(n)))
   keep=set(sorted(a,key=lambda k:len(mana[k]),reverse=True)[:len(a)-g]) | (set(range(len(mana)))-valid);mana[:]=[x for i,x in enumerate(mana) if i in keep]
  return True
 def mult(n):return 1+int('Annie Joins Up' in board)+int('Roaming Throne' in board and n in [J,'Kellan, the Kid','Shanid, Sleepers\' Scourge','Djeru and Hazoret','Inga and Esika','The Mighty Thor, Jane Foster'])
 def mv(n):return D[n][0]+len(D[n][1])
 def search(threshold,leg):
  nonlocal chain
  exile=[]
  while lib:
   x=lib.pop(0)
   if x not in L and mv(x)<threshold and (not leg or legend(x)):
    if 'Laelia, the Blade Reforged' in board:counts['Laelia, the Blade Reforged']+=len(exile)+1
    r.shuffle(exile);lib.extend(exile);cast(x,'exile');return
   exile.append(x)
  if 'Laelia, the Blade Reforged' in board:counts['Laelia, the Blade Reforged']+=len(exile)
  r.shuffle(exile);lib.extend(exile)
 def cast(n,origin='hand'):
  nonlocal free,spells,chain,first,grave,speed,plot,rh,ring,bard,crest,tokens
  if spells>=70:return
  spells+=1;casted.add(n)
  if origin=='hand':hand.remove(n)
  if n=='Kolvori, God of Kinship' and origin=='hand' and J not in board:crest=True;stats['crest']+=1;board[n]=turn;mana.append('G!');return
  if D[n][2] and 'God-Eternal Oketra' in board:
   k=1+int('Annie Joins Up' in board);tokens+=k;stats['zombies']+=k
  if D[n][2]>=5 and 'Gwenna, Eyes of Gaea' in reserve:
   reserve.remove('Gwenna, Eyes of Gaea');counts['Gwenna, Eyes of Gaea']+=1;stats['gwenna_untap']+=1
   if board.get('Gwenna, Eyes of Gaea',turn)<turn:
    mana.extend(['WUBRG!']*2);reserve.add('Gwenna, Eyes of Gaea')
  if origin in ('exile','kellan'):free+=1;chain+=1;why[origin]+=1
  if 'Birgi, God of Storytelling' in board:mana.extend(['R']*(1+int('Annie Joins Up' in board)))
  if legend(n) and 'Reki, the History of Kamigawa' in board:draw(mult('Reki, the History of Kamigawa'))
  if legend(n) and "Shanid, Sleepers' Scourge" in board:draw(mult("Shanid, Sleepers' Scourge"))
  if D[n][2] and 'Karametra, God of Harvests' in board:addland(tapped=True)
  # Inga's restricted mana and conditional draw are not implemented.
  if origin in ('hand','kellan'):
   if legend(n):
    for _ in range(jcount()*mult(J)):search(mv(n),True)
   c=int(connected and 'Yidris, Maelstrom Wielder' in board)*mult('Yidris, Maelstrom Wielder')+int('Abaddon the Despoiler' in board and damage>=mv(n))
   for _ in range(c):search(mv(n),False)
  if origin=='exile' and 'Kellan, the Kid' in board:
   for _ in range(mult('Kellan, the Kid')):
    opts=[x for x in hand if x not in L and 's' not in D[x][3] and mv(x)<=mv(n)]
    if opts:
     x=max(opts,key=mv);hand.remove(x);cast(x,'kellan')
    elif any(x in L for x in hand):x=next(x for x in hand if x in L);hand.remove(x);addland(x)
  if n in ('Farseek',"Nature's Lore",'Three Visits'):addland(tapped=n=='Farseek');grave+=1;return
  if n=='Demonic Tutor':
   opts=[x for x in ['Kellan, the Kid','Annie Joins Up','Relic of Legends','Reki, the History of Kamigawa'] if x in lib]
   if opts:x=opts[0];lib.remove(x);hand.append(x);r.shuffle(lib)
  if 's' in D[n][3]:grave+=1;return
  if n in board:return
  board[n]=turn
  if n==J and first is None:first=turn
  if n=='Ruby, Daring Tracker':mana.append('RG');reserve.add(n)
  if n=='Mox Amber':
   cols=''.join(sorted(set(''.join(D[y][1] for y in board if active(y) and legend(y)))))
   if cols:mana.append(cols)
  if n=='Hazoret, Godseeker' and not speed:speed=1
  if n=='Sakashima of a Thousand Faces':counts['copy']=int(J in board)
  if n=='Kellan Joins Up':
   opts=[x for x in hand if x not in L and mv(x)<=3 and 's' not in D[x][3]]
   if opts:plot=max(opts,key=mv);hand.remove(plot)
  if n=='God-Eternal Rhonas':rh=True
  if n=='The Great Henge':mana.extend(['G','G'])
  if n in ('Arcane Signet','Relic of Legends','The Warring Triad'):mana.append('WUBRG');grave+=int(n=='The Warring Triad')
  if D[n][2] and 'The Great Henge' in board:draw();counts[n]+=1
  if n!='Kellan Joins Up' and legend(n) and 'Kellan Joins Up' in board:
   for x in board:
    if active(x):counts[x]+=1
 def phase():
  nonlocal chain,maxchain,firstchain,bard
  for _ in range(25):
   if J not in board and pay(J):n=J;origin='command'
   else:
    opts=[x for x in hand if x not in L and 's' not in D[x][3] and pay(x)]
    opts += [x for x in hand if x in ['Farseek',"Nature's Lore",'Three Visits','Demonic Tutor'] and pay(x)]
    if not opts:break
    def priority(x):
     if J not in board:return (20 if x in ramp and (x!='Mox Amber' or any(active(y) and legend(y) for y in board)) else 7 if x in ['Reki, the History of Kamigawa','Kellan, the Kid','Annie Joins Up'] else 0)-mv(x)*.5
     return (12 if x in ['Kellan, the Kid','Annie Joins Up','Sakashima of a Thousand Faces','Reki, the History of Kamigawa','Shanid, Sleepers\' Scourge'] else 8 if legend(x) else 5 if x in ramp else 0)+mv(x)*.4
    n=max(opts,key=priority);origin='hand'
   pay(n,True);chain=0;cast(n,origin);maxchain=max(maxchain,chain)
   if chain and firstchain is None:firstchain=turn
   if 'Bard Class' in board and not bard and len(mana)>=2 and any('R' in x for x in mana) and any('G' in x for x in mana):mana.pop();mana.pop();bard=True
 for turn in range(1,21):
  spells=0;damage=0;connected=False;rh=False;draw();mana=[];reserve=set();token_ready=tokens
  if turn==1 and 'Leyline of the Guildpact' in hand:hand.remove('Leyline of the Guildpact');board['Leyline of the Guildpact']=0
  mana.extend(['WUBRG' if 'Leyline of the Guildpact' in board or len(lands)>=6 and 'G' in lands and counts['world'] else x for x in lands])
  for x in list(board):
   if x in ['Arcane Signet','Relic of Legends','The Warring Triad']:mana.append('WUBRG');grave+=int(x=='The Warring Triad');reserve.add(x) if x=='The Warring Triad' and active(x) else None
   if x=='The Great Henge':mana.extend(['G','G'])
   if x=='Kolvori, God of Kinship' and crest:mana.append('G!')
   if x=='Mox Amber':
    cols=''.join(sorted(set(''.join(D[y][1] for y in board if active(y) and legend(y)))))
    if cols:mana.append(cols)
   if x=='Ruby, Daring Tracker':mana.append('RG');reserve.add(x)
   if x=='Gwenna, Eyes of Gaea' and board[x]<turn:mana.extend(['WUBRG!']*2);reserve.add(x)
   if x in ['Birds of Paradise','Delighted Halfling','Esika, God of the Tree','Bloom Tender','Faeburrow Elder'] and board[x]<turn:
    colors=set(''.join(D[y][1] for y in board));mana.extend(sorted(colors) if x in ['Bloom Tender','Faeburrow Elder'] else ['WUBRG']);
    if 'Kinnan, Bonder Prodigy' in board:mana.append('WUBRG')
   if x=='Klothys, God of Destiny' and turn>board[x]:mana.append('RG') if r.random()<.45 else None
   if x=='Sab-Sunen, Luxa Embodied':counts[x]+=1;draw(2 if counts[x]%2 else 0)
   if x=='The One Ring':ring+=1;draw(ring)
  if 'Relic of Legends' in board or 'Esika, God of the Tree' in board: # reserve some creatures for attack, approximate using summoning sick/low power legends
   oldreserve=set(reserve);reserve.update(x for x in board if active(x) and legend(x) and x not in ['Esika, God of the Tree','Bloom Tender','Faeburrow Elder','Katilda, Dawnhart Prime'] and (board[x]==turn-1 or D[x][2]<=2));mana.extend(['WUBRG']*len(reserve-oldreserve))
  ls=[x for x in hand if x in L]
  if ls:
   def score(x):return (2 if 'G' in L[x] and not any('G' in q for q in lands) else 0)+sum(1/(1+sum(c in q for q in lands)) for c in ('WUBRG' if x in fetch else L[x]))/len('WUBRG' if x in fetch else L[x])+.08*len(L[x])-.8*(x=='The World Tree')
   x=max(ls,key=score);hand.remove(x);counts['world']+=int(x=='The World Tree');addland(x)
  if plot: x=plot;plot=None;chain=0;cast(x,'exile');maxchain=max(maxchain,chain)
  # opponent pressure: independent blockers plus commander-only removal, no opponent win clock
  for i in range(opp):
   if life[i]>0 and mode!='gold' and turn>=3:blocks[i]+=int(r.random()<.65)
  if mode in ('removal','wipe') and J in board and r.random()<.22:
   opts=[x for x in hand if x in protection and pay(x)]
   if opts:x=opts[0];pay(x,True);hand.remove(x);grave+=1
   else:del board[J];tax+=2;removed+=1
  if mode=='wipe' and turn==6:
   # one unconditional destroy-all-creatures event before main phase; protection checked conservatively
   if 'Hajar, Loyal Bodyguard' in board:
    del board['Hajar, Loyal Bodyguard'];grave+=1
    victims=[x for x in board if active(x) and not legend(x) and 'i' not in D[x][3]]
   else:
    opts=[x for x in hand if x in ['Boros Charm','Heroic Intervention',"Teferi's Protection"] and pay(x)]
    if opts:x=opts[0];pay(x,True);hand.remove(x);grave+=1;victims=[]
    else:victims=[x for x in board if active(x) and 'i' not in D[x][3]]
   if victims:tokens=0;token_ready=0
   for x in victims:
    del board[x];grave+=1
    if x==J:tax+=2;removed+=1
   # Rebuild mana conservatively from lands and surviving mana rocks after the wipe.
   mana[:]=[('WUBRG' if 'Leyline of the Guildpact' in board else q) for q in lands]
   for x in ('Arcane Signet','Relic of Legends','The Warring Triad'):
    if x in board:mana.append('WUBRG')
   if 'The Great Henge' in board:mana.extend(['G','G'])
  phase()
  # optional Zur animation (pay 1W), simplified persistent activation
  if 'Zur, Eternal Schemer' in board:
   for x in DEV:
    if x in board and not active(x) and len(mana)>=2 and any('W' in q for q in mana):
     mana.remove(next(q for q in mana if 'W' in q));mana.pop();counts['dev'+x]=1;break
  attackers=[];haste='Purphoros, Bronze-Blooded' in board
  if 'Goro-Goro, Disciple of Ryusei' in board and any('R' in q and '!' not in q and '~' not in q for q in mana) and any(active(x) and board[x]==turn and x not in reserve for x in board):
   mana.remove(next(q for q in mana if 'R' in q and '!' not in q and '~' not in q));haste=True;stats['goro_haste']+=1
  eligible=[x for x in board if active(x) and (board[x]<turn or haste or 'h' in D[x][3] or x=='The Warring Triad' or (x=='Djeru and Hazoret' and len(hand)<=1))]
  if 'Xenagos, God of Revels' in board:
   candidates=[x for x in board if active(x) and x!='Xenagos, God of Revels'];xx=max(candidates,key=power,default=None)
   if xx and xx not in eligible:eligible.append(xx)
  else:xx=None
  for x in eligible:
   if x=='Hazoret, Godseeker' and speed<4 or x=='Bast, Panther Goddess' and sum(active(y) for y in board)<3 or x=='Sab-Sunen, Luxa Embodied' and counts[x]%2 or x=='Rhonas the Indomitable' and not any(y!=x and active(y) and power(y)>=4 for y in board):continue
   attackers.append(x)
  # mana creatures used for ramp may not attack; conservative omit low-base-power dorks always
  attackers=[x for x in attackers if x not in reserve and x not in ['Birds of Paradise','Delighted Halfling','Bloom Tender','Esika, God of the Tree','Faeburrow Elder','Katilda, Dawnhart Prime']]
  # Djeru: top six, one legendary spell free; no Jodah trigger, Kellan does trigger
  if 'The Mighty Thor, Jane Foster' in attackers:
   i=min([i for i in range(opp) if life[i]>0 and cd[i]<21],key=lambda i:life[i],default=None)
   if i is not None and blocks[i]>0:blocks[i]-=1;stats['thor_blocker']+=1
  if 'Djeru and Hazoret' in attackers and lib:
   top=lib[:6];del lib[:6];opts=[x for x in top if x not in L and legend(x)]
   if opts:x=max(opts,key=mv);top.remove(x);cast(x,'exile')
   r.shuffle(top);lib.extend(top)
  powers={x:power(x) for x in attackers};
  if xx in powers:powers[xx]*=2
  if rh:powers={x:p*(1 if x=='God-Eternal Rhonas' else 2) for x,p in powers.items()}
  if 'Bast, Panther Goddess' in board and attackers:powers[max(attackers,key=lambda x:powers[x])]+=(sum(active(y) for y in board)+tokens)*(1+int('Annie Joins Up' in board))
  ak="Akroma's Will" in hand and pay("Akroma's Will") and sum(powers.values())>=15
  if ak:pay("Akroma's Will",True);hand.remove("Akroma's Will");grave+=1;spells+=1
  extra=False
  for x in sorted(attackers,key=lambda x:powers[x],reverse=True):
   living=[i for i in range(opp) if life[i]>0 and cd[i]<21]
   if not living:break
   i=min(living,key=lambda i:life[i]);p=powers[x]*(2 if (ak and J in board) or x=='God-Eternal Oketra' else 1);attacked.add(x)
   tr='t' in D[x][3] or 'Nylea, God of the Hunt' in board
   unblock=ak or 'f' in D[x][3] or ('Thassa, God of the Sea' in board and x==J and len(mana)>=2)
   need=2 if 'Iroas, God of Victory' in board or "Shanid, Sleepers' Scourge" in board and legend(x) else 1
   if blocks[i]>=need and not unblock:
    if x=='Anzrag, the Quake-Mole':extra=True;stats['anzrag_extra']+=1
    blocks[i]-=need;p=max(0,p-3*need) if tr else 0
   life[i]-=p;damage+=p
   if x==J:cd[i]+=p
   if x=='Yidris, Maelstrom Wielder' and p:connected=True
   if x=='Laelia, the Blade Reforged':counts[x]+=1 # exile draw omitted
   if x=='Ojer Kaslem, Deepest Growth' and p:
    top=lib[:p];del lib[:p];opts=[z for z in top if z not in L and D[z][2]]
    if opts:z=max(opts,key=mv);top.remove(z);board[z]=turn
    opts=[z for z in top if z in L]
    if opts:z=opts[0];top.remove(z);addland(z)
    r.shuffle(top);lib.extend(top)
   if life[i]<=0 or cd[i]>=21:
    if firstkill is None:firstkill=turn
    lastwin='commander damage' if cd[i]>=21 else 'Akroma\'s Will' if ak else 'army combat'
  # One bounded Anzrag extra combat; conservative omit repeated trigger chains.
  for p in ([4]*(tokens if haste else token_ready)+([powers[x] for x in attackers] if extra else [])):
   living=[i for i in range(opp) if life[i]>0 and cd[i]<21]
   if not living:break
   i=min(living,key=lambda i:life[i]);need=2 if 'Iroas, God of Victory' in board else 1
   if blocks[i]>=need and not ak:blocks[i]-=need;p=max(0,p-3*need) if 'Nylea, God of the Hunt' in board else 0
   life[i]-=p;damage+=p
   if life[i]<=0:
    if firstkill is None:firstkill=turn
    lastwin='army combat'
  if damage and speed:speed=min(4,speed+1)
  phase();maxspells=max(maxspells,spells)
  snap[turn]={'gods':sum(x in board for x in G),'active':sum(x in board and active(x) for x in G),'ready':sum(x in attackers for x in G),'free':free,'hand':len(hand)}
  if all(life[i]<=0 or cd[i]>=21 for i in range(opp)):break
 return dict(win=turn if all(life[i]<=0 or cd[i]>=21 for i in range(opp)) else None,first=first,firstkill=firstkill,firstchain=firstchain,free=free,maxchain=maxchain,maxspells=maxspells,snap=snap,seen=list(seen),casted=list(casted),attacked=list(attacked),removed=removed,why=dict(why),lastwin=lastwin,stats=dict(stats))

V2D=D.copy();V2DEV=DEV.copy();V2R=ramp.copy();V2DECK=DECK.copy()
SWAPS={"Hazoret, Godseeker":("Anzrag, the Quake-Mole",(2,"RG",8,"g")),"The Warring Triad":("Kolvori, God of Kinship",(2,"GG",2,"g")),"Sab-Sunen, Luxa Embodied":("God-Eternal Oketra",(3,"WW",3,"g")),"Klothys, God of Destiny":("The Mighty Thor, Jane Foster",(1,"WU",3,"gf")),"Crop Rotation":("Mox Amber",(0,"",0,"a")),"Urza's Incubator":("Gwenna, Eyes of Gaea",(2,"G",2,"")),"Kethis, the Hidden Hand":("Ruby, Daring Tracker",(0,"RG",1,"h")),"Kellan Joins Up":("Goro-Goro, Disciple of Ryusei",(1,"R",2,""))}
def setup(v):
 global D,DEV,ramp,DECK,G
 D=V2D.copy();DEV=V2DEV.copy();ramp=V2R.copy();DECK=V2DECK.copy()
 if v==3:
  for old,(new,data) in SWAPS.items():
   D.pop(old);D[new]=data;DECK[DECK.index(old)]=new;DEV.pop(old,None);ramp.discard(old)
  ramp.update(["Mox Amber","Gwenna, Eyes of Gaea","Ruby, Daring Tracker","Kolvori, God of Kinship"])
 G=[n for n,v in D.items() if "g" in v[3]]
 assert len(DECK)==99 and len(G)==22
if __name__=="__main__":
 import sys
 N=int(sys.argv[1]) if len(sys.argv)>1 else 300
 with open('/mnt/data/jodah_v2_v3_results.jsonl','w') as f:
  for v in (2,3):
   setup(v)
   for opp in (1,2,3):
    for mode in (('gold','block','removal','wipe') if opp==2 else ('gold','block','removal')):
     for i in range(N):
      a=game(240000+opp*10000+i,opp,mode);a.update(v=v,opp=opp,mode=mode);f.write(json.dumps(a)+'\n')
