"""Battle Lab v2: deterministic duel bookkeeping, NOT a comprehensive Magic rules engine.
Only the public actions here are validated. Card-specific effects and costs require manual
Oracle/rules checks. The pilot must never inspect the opponent's hand or future library.
"""
import collections as co
import copy, hashlib, json, random, re
from pathlib import Path

VERSION='2.0'
PHASES=('untap','upkeep','draw','main1','begin_combat','attackers','blockers','first_damage','damage','end_combat','main2','end','cleanup')
COLORS='WUBRGC'
ZONES={'library','hand','battlefield','graveyard','exile','command','stack','void'}

def require(ok,msg):
    if not ok: raise ValueError(msg)
def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def read(p): return json.loads(Path(p).read_text())
def save(p,x): Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
def deck_cards(d):
    return [(c['zone'],c['name'],c.get('card_id',''),c.get('type_line',''),c.get('mana_cost','')) for c in d['detail']['cards'] for _ in range(c['quantity'])]
def fingerprint(d): return digest(sorted(deck_cards(d)))

def scheduled_game(collection,league,game_id):
    require(hashlib.sha256(Path(collection).read_bytes()).hexdigest()==league['source_file_sha256'],'Collection changed; register a new version')
    decks={d['id']:d for d in read(collection)['decks']}
    g=next(x for x in league['schedule'] if x['game_id']==game_id)
    require(g['status']=='pending','Game not pending')
    a,b=decks[g['on_play']],decks[g['on_draw']]
    roster={r['deck_id']:r for r in league['roster']}
    for d in (a,b):
        require(fingerprint(d)==roster[d['id']]['tracker_fingerprint'],'Deck fingerprint mismatch')
        require(not roster[d['id']].get('preflight_flags'),'Deck has unresolved preflight flags')
    return Duel(a,b,int(g['shuffle_seed']),game_id)

class Duel:
    def __init__(self,a,b,seed,game_id='exhibition'):
        self.seed=seed; self.game_id=game_id; self.rng=random.Random(seed); self.decks=[a['id'],b['id']]; self.versions=[fingerprint(a),fingerprint(b)]
        self.cards={}; self.z={str(p):{z:[] for z in ZONES if z!='stack'} for p in range(2)}
        self.stack=[]; self.abilities={}; self.life=[40,40]; self.poison=[0,0]; self.commander_damage=[{},{}]; self.tax={}; self.mana=[{c:0 for c in COLORS} for _ in range(2)]
        self.turn=0; self.active=0; self.phase='setup'; self.kept=[False,False]; self.mulls=[0,0]; self.landplays=0; self.landlimit=1; self.drew=False
        self.events=[]; self.pending=[]; self.result=None; self.declared=False; self.blocked={}; self.observations=[]
        for p,d in enumerate((a,b)):
            rows=deck_cards(d); require(len([r for r in rows if r[0] in ('main','commander','partner')])==100,'Deck must have 100 starting cards')
            for i,(zone,name,card_id,typ,cost) in enumerate(rows):
                require(zone in ('main','commander','partner'),'Unsupported external zone')
                uid=f'{p}:{i}'; commander=zone!='main'
                self.cards[uid]={'name':name,'owner':p,'controller':p,'type':typ,'cost':cost,'commander':commander,'token':False,'tapped':False,'since':0,'counters':{},'damage':0,'face':None,'attacking':False,'blocked':False,'incarnation':0}
                self.z[str(p)]['command' if commander else 'library'].append(uid)
                if commander:self.tax[uid]=0
            self.rng.shuffle(self.z[str(p)]['library']); self._draw(p,7)
        self.initial={str(p):{'hand':list(self.z[str(p)]['hand']),'library':list(self.z[str(p)]['library']),'command':list(self.z[str(p)]['command'])} for p in range(2)}
        self.validate()
    def _zone(self,uid):
        require(uid in self.cards,'Unknown card ID')
        for p,zs in self.z.items():
            for z,items in zs.items():
                if uid in items:return int(p),z,items
        if uid in self.stack:return self.cards[uid]['controller'],'stack',self.stack
        raise ValueError('Card not in any zone')
    def _move(self,uid,to,controller=None,bottom=False):
        require(to in ZONES,'Unknown destination'); p,old,items=self._zone(uid); c=self.cards[uid]; items.remove(uid)
        if c['token'] and old=='battlefield' and to!='battlefield': to='void' # token cessation tracked; death triggers manually logged before this
        c.update(tapped=False,damage=0,counters={},face=None,attacking=False,blocked=False,incarnation=c['incarnation']+1)
        c['controller']=c['owner'] if controller is None else controller
        if to=='battlefield':c['since']=self.turn
        q=c['controller'] if to=='battlefield' else c['owner']
        (self.stack if to=='stack' else self.z[str(q)][to]).append(uid) if bottom or to!='library' else self.z[str(q)][to].insert(0,uid)
    def _draw(self,p,n):
        require(n>=0,'Negative draw'); drawn=[]
        for _ in range(n):
            lib=self.z[str(p)]['library']
            if not lib: self.pending.append({'player':p,'reason':'empty_library_draw'}); break
            uid=lib[0]; self._move(uid,'hand'); drawn.append(uid)
        return drawn
    def _pay(self,p,cost,payment):
        # supports literal WUBRGC, generic, hybrid and phyrexian with explicitly chosen alternatives
        # full total cost must be independently derived for modified casts/abilities
        require(isinstance(payment,dict) and all(c in COLORS and type(n)==int and n>=0 for c,n in payment.items()),'Invalid mana allocation')
        symbols=re.findall(r'\{([^}]+)\}',cost); require(''.join('{'+s+'}' for s in symbols)==cost,'Cost must use literal mana symbols')
        generic=0; fixed=co.Counter()
        for s in symbols:
            if s.isdigit():generic+=int(s)
            else:require(s in COLORS,'Resolve X/hybrid/Phyrexian manually before payment'); fixed[s]+=1
        require(sum(payment.values())==generic+sum(fixed.values()),'Wrong total mana payment')
        for c in COLORS:require(fixed[c]<=payment.get(c,0)<=self.mana[p][c],'Missing colored mana or overdraft: '+c)
        for c,n in payment.items():self.mana[p][c]-=n
    def _proof(self,note):require(isinstance(note,str) and len(note.strip())>=12,'Supply explicit card/rule justification')
    def act(self,action,**args):
        """Atomic action: rollback on failure; append exact inputs and resulting state hash."""
        require(not self.result,'Game already finished'); snap=copy.deepcopy(self.__dict__)
        try:
            out=getattr(self,'do_'+action)(**args); self.validate()
            self.events.append({'n':len(self.events)+1,'action':action,'args':copy.deepcopy(args),'output':out,'state_hash':self.state_hash()})
            return out
        except Exception:
            self.__dict__.clear();self.__dict__.update(snap);raise
    def state_hash(self):
        return digest({k:v for k,v in self.__dict__.items() if k not in ('rng','events','initial') }|{'rng_state':self.rng.getstate()})
    def validate(self):
        flat=[uid for zs in self.z.values() for l in zs.values() for uid in l]+[u for u in self.stack if u not in self.abilities]
        require(set(self.abilities)=={u for u in self.stack if u.startswith('a:')},'Ability stack mismatch')
        require(len(flat)==len(set(flat)) and set(flat)==set(self.cards),'Card duplicated or lost')
        require(all(n>=0 for pool in self.mana for n in pool.values()),'Negative mana')
        for uid in self.cards:
            p,z,_=self._zone(uid); c=self.cards[uid]
            require(z=='battlefield' or not c['attacking'],'Nonbattlefield attacker')
            require(z!='command' or c['commander'],'Noncommander in command zone (special cards unsupported)')
            require(z in ('battlefield','stack') or p==c['owner'],'Card in wrong owner zone')
        require(self.landplays<=self.landlimit,'Too many land plays')
    def do_mulligan(self,p):
        require(self.phase=='setup' and not self.kept[p] and self.mulls[p]<7,'Mulligan not permitted')
        for uid in list(self.z[str(p)]['hand']):self._move(uid,'library',bottom=True)
        self.rng.shuffle(self.z[str(p)]['library']);self.mulls[p]+=1;return self._draw(p,7)
    def do_keep(self,p,bottom):
        require(self.phase=='setup' and not self.kept[p] and len(bottom)==self.mulls[p] and len(set(bottom))==len(bottom),'Invalid London mulligan bottom count')
        for uid in bottom:
            require(uid in self.z[str(p)]['hand'],'Bottom card not in hand');self._move(uid,'library',bottom=True)
        self.kept[p]=True
    def do_start(self):
        require(self.phase=='setup' and all(self.kept),'Both players must keep');self.turn=1;self.phase='untap'
    def do_next(self):
        require(self.phase in PHASES and not self.stack and not self.pending,'Resolve stack/pending checks before advancing')
        require(self.phase!='draw' or self.drew,'Record mandatory draw or skip')
        if self.phase=='cleanup':
            require(len(self.z[str(self.active)]['hand'])<=7,'Default cleanup hand size exceeded; use audited exception if appropriate')
            self.turn+=1;self.active=1-self.active;self.phase='untap';self.landplays=0;self.landlimit=1;self.drew=False;self.declared=False
            for uid in self.z[str(self.active)]['battlefield']:self.cards[uid]['tapped']=False
            for c in self.cards.values():c['damage']=0;c['attacking']=False;c['blocked']=False
            self.blocked={}
        else:
            self.phase=PHASES[PHASES.index(self.phase)+1]
            if self.phase=='main2':
                for c in self.cards.values():c['attacking']=False;c['blocked']=False
                self.blocked={}
        self.mana=[{c:0 for c in COLORS} for _ in range(2)]
    def do_turn_draw(self):
        require(self.phase=='draw' and not self.drew,'Not an unused draw step');self.drew=True
        return [] if self.turn==1 else self._draw(self.active,1)
    def do_draw(self,p,n,note):self._proof(note);return self._draw(p,n)
    def do_land(self,uid,tapped=False,face=None,note=''):
        p,z,_=self._zone(uid);c=self.cards[uid];require(p==self.active and z=='hand' and self.phase in ('main1','main2') and not self.stack,'Illegal normal land timing or zone')
        require(self.landplays<self.landlimit,'No land plays left')
        require(c['type'].split(' // ')[0].startswith(('Land','Basic Land','Legendary Land','Snow Land','Basic Snow Land')) or bool(face and note),'Not a land; MDFC requires face and proof')
        if note:self._proof(note)
        self._move(uid,'battlefield',p);c['face']=face;c['tapped']=tapped;self.landplays+=1
    def do_mana(self,p,uid,produce,note='',tap=True,life_cost=0):
        q,z,_=self._zone(uid);c=self.cards[uid];require(z=='battlefield' and q==p,'Mana source not controlled on battlefield')
        require(all(k in COLORS and type(n)==int and n>=0 for k,n in produce.items()),'Invalid production')
        require(type(life_cost)==int and 0<=life_cost<=self.life[p],'Invalid life payment')
        basic={'Plains':'W','Island':'U','Swamp':'B','Mountain':'R','Forest':'G','Wastes':'C'}
        if c['name'] in basic:require(tap and produce=={basic[c['name']]:1} and life_cost==0,'Wrong basic land production')
        else:self._proof(note)
        if tap:
            require(not c['tapped'],'Already tapped')
            if 'Creature' in c['type'].split(' // ')[0] and c['since']>=self.turn:self._proof(note) # haste or other valid exception requires audit
            c['tapped']=True
        self.life[p]-=life_cost
        for k,n in produce.items():self.mana[p][k]+=n
    def do_cast(self,p,uid,payment,cost=None,note='',targets=None):
        q,z,_=self._zone(uid);c=self.cards[uid];require(z in ('hand','command','exile','graveyard','library'),'Cannot cast from current zone')
        if z in ('hand','command'):require(q==p,'Cannot cast opponent hand/command card')
        else:self._proof(note)
        original=c['cost'].split(' // ')[0]; tax=self.tax.get(uid,0)*2 if z=='command' else 0
        default=original+(f'{{{tax}}}' if tax else '')
        require(not c['type'].split(' // ')[0].startswith(('Land','Basic Land','Legendary Land')) or bool(note),'Cannot cast land')
        if not (p==self.active and self.phase in ('main1','main2') and not self.stack) and 'Instant' not in c['type'].split(' // ')[0]:self._proof(note)
        require(bool(default) or bool(note),'No printed casting cost; verify alternate cost')
        if cost is not None and cost!=default:self._proof(note)
        self._pay(p,default if cost is None else cost,payment)
        if z=='command':self.tax[uid]+=1
        for t in targets or []:require(t in self.cards or t in ('player0','player1'),'Unknown target')
        self._move(uid,'stack',p)
    def do_resolve(self,uid,destination,note,tapped=False,face=None):
        self._proof(note);require(self.stack and self.stack[-1]==uid,'Only top spell resolves/counters here');p=self.cards[uid]['controller']
        require(destination in ('battlefield','graveyard','exile','hand','library'),'Unsupported resolution zone');self._move(uid,destination,p if destination=='battlefield' else None)
        if destination=='battlefield':self.cards[uid]['tapped']=tapped;self.cards[uid]['face']=face
    def do_push_ability(self,p,source,description,note,targets=None):
        self._proof(note);require(source in self.cards,'Unknown ability source')
        for t in targets or []:require(t in self.cards or t in ('player0','player1'),'Unknown target')
        uid=f'a:{len(self.events)+1}';self.abilities[uid]={'controller':p,'source':source,'source_incarnation':self.cards[source]['incarnation'],'description':description,'targets':targets or []};self.stack.append(uid);return uid
    def do_resolve_ability(self,uid,note):
        self._proof(note);require(self.stack and self.stack[-1]==uid and uid in self.abilities,'Ability is not top of stack');self.stack.pop();del self.abilities[uid]
    def do_move(self,uid,to,note,controller=None,bottom=False,tapped=False,face=None):
        self._proof(note); self._move(uid,to,controller,bottom)
        if to=='battlefield':self.cards[uid]['tapped']=tapped;self.cards[uid]['face']=face
    def do_shuffle(self,p,note):self._proof(note);self.rng.shuffle(self.z[str(p)]['library'])
    def do_token(self,p,name,note,typ='Creature',tapped=False,attacking=False):
        self._proof(note);uid=f't:{len(self.cards)}';self.cards[uid]={'name':name,'owner':p,'controller':p,'type':typ,'cost':'','commander':False,'token':True,'tapped':tapped,'since':self.turn,'counters':{},'damage':0,'face':None,'attacking':attacking,'blocked':False,'incarnation':0};self.z[str(p)]['battlefield'].append(uid);return uid
    def do_attack(self,uids,vigilance=None,note=''):
        require(self.phase=='attackers' and not self.declared and len(set(uids))==len(uids),'Illegal attack declaration');vigilance=vigilance or []
        if vigilance:self._proof(note)
        for uid in uids:
            c=self.cards[uid];require(uid in self.z[str(self.active)]['battlefield'] and not c['tapped'],'Unavailable attacker')
            require('Creature' in c['type'] or bool(note),'Not a creature');
            if c['since']>=self.turn:self._proof(note)
            c['attacking']=True;c['tapped']=uid not in vigilance
        self.declared=True
    def do_block(self,assignments,note):
        self._proof(note);require(self.phase=='blockers','Wrong blocking step');used=set()
        for a,bs in assignments.items():
            require(self.cards[a]['attacking'],'Not an attacker')
            for b in bs:
                require(b not in used and b in self.z[str(1-self.active)]['battlefield'] and not self.cards[b]['tapped'],'Invalid blocker');used.add(b)
            if bs:self.cards[a]['blocked']=True
        self.blocked=assignments
    def do_combat_damage(self,uid,p,n,note):
        self._proof(note);require(self.phase in ('first_damage','damage') and type(n)==int and n>=0,'Invalid combat damage');c=self.cards[uid];require(c['attacking'] and c['controller']!=p,'Not attacking this player')
        self.life[p]-=n
        if c['commander']:self.commander_damage[p][uid]=self.commander_damage[p].get(uid,0)+n
    def do_life(self,p,delta,note):self._proof(note);require(type(delta)==int,'Invalid life delta');self.life[p]+=delta
    def do_poison(self,p,n,note):self._proof(note);require(type(n)==int and self.poison[p]+n>=0,'Invalid poison');self.poison[p]+=n
    def do_counter(self,uid,kind,n,note):
        self._proof(note);c=self.cards[uid];require(self._zone(uid)[1]=='battlefield' and type(n)==int and c['counters'].get(kind,0)+n>=0,'Invalid counter');c['counters'][kind]=c['counters'].get(kind,0)+n
    def do_pay_ability(self,p,cost,payment,note):self._proof(note);self._pay(p,cost,payment)
    def do_note(self,note):self._proof(note)
    def do_observe(self,p,tag,detail,evidence,opportunity=True):
        require(p in (0,1) and detail and evidence and all(type(i)==int and 1<=i<=len(self.events) for i in evidence),'Observation requires event evidence');self.observations.append({'p':p,'tag':tag,'detail':detail,'evidence':evidence,'opportunity':opportunity})
    def do_finish(self,winner,reason,note):
        self._proof(note);require(winner in (0,1,'draw'),'Invalid finish')
        lost=[p for p in (0,1) if self.life[p]<=0 or self.poison[p]>=10 or max(self.commander_damage[p].values(),default=0)>=21 or any(x['player']==p for x in self.pending)]
        if reason=='state_based':require((winner=='draw' and len(lost)==2) or (winner in (0,1) and lost==[1-winner]),'No recorded lethal state')
        else:require(reason in ('alternate_win','mandatory_loop','concession'),'Unsupported end reason')
        self.result={'winner':winner,'reason':reason,'turn':self.turn,'life':self.life.copy(),'note':note}
    def view(self,p):
        """Pilot-safe snapshot; no future library or opponent hand identities."""
        pub={z for z in ('battlefield','graveyard','command')}
        visible={str(q):{z:[{'id':u,**self.cards[u]} for u in us] if z in pub or (q==p and z=='hand') else len(us) for z,us in self.z[str(q)].items()} for q in (0,1)}
        return {'player':p,'turn':self.turn,'active':self.active,'phase':self.phase,'life':self.life.copy(),'poison':self.poison.copy(),'zones':visible,'mana':copy.deepcopy(self.mana),'tax':self.tax.copy(),'stack':[{'id':u,**(self.abilities[u] if u in self.abilities else self.cards[u])} for u in self.stack],'commander_damage':copy.deepcopy(self.commander_damage)}
    def export(self):return {'tracker_version':VERSION,'game_id':self.game_id,'seed':self.seed,'deck_ids':self.decks,'versions':self.versions,'initial':self.initial,'events':self.events,'result':self.result,'observations':self.observations,'final_hash':self.state_hash(),'status':'pending_manual_audit'}

def replay(a,b,log):
    g=Duel(a,b,log['seed'],log['game_id']);require(g.versions==log['versions'] and g.initial==log['initial'],'Opening state mismatch')
    for e in log['events']:
        g.act(e['action'],**e['args']);require(g.events[-1]==e,'Replay mismatch at event '+str(e['n']))
    require(g.state_hash()==log['final_hash'] and g.result==log['result'] and g.observations==log['observations'],'Final state mismatch');return g
