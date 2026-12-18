"""Preseason executable subset. Not a general Magic rules engine.
Run: python certify.py COLLECTION_JSON [OUTPUT_JSON]
"""
import copy, json, pathlib, random, sys, collections
from prepare import initial_state, validate_inventory, digest, roster, schedule, test

ZONES=('library','hand','command','battlefield','graveyard','exile','stack')
COLORS=set('WUBRGC')

def base(s): return {k:(v['owner'],v['name'],v['commander']) for k,v in s['objects'].items() if not v['token']}

def validate(s, orig):
    errors=validate_inventory(s,orig)
    ids=set(s['players']); refs=[]; stack_ids=set()
    if s['active'] not in ids or (s['priority'] is not None and s['priority'] not in ids): errors.append('invalid active/priority seat')
    for pid,p in s['players'].items():
        if type(p['life']) is not int: errors.append('invalid life')
        if any(k not in COLORS or type(v) is not int or v<0 for k,v in p['mana'].items()): errors.append('invalid mana pool')
        if any(type(v) is not int or v<0 for v in [p['poison'],p['mulligans'],p['land_plays']]): errors.append('invalid player counter')
        expected={oid for oid,(owner,_,cmd) in orig.items() if owner==pid and cmd}
        if set(p['commander_casts'])!=expected: errors.append('incorrect commander tax keys')
        for oid,v in p['commander_damage'].items():
            if oid not in orig or not orig[oid][2] or type(v) is not int or v<0: errors.append('invalid commander damage')
    for e in s['stack']:
        if not isinstance(e,dict) or e.get('kind') not in ('spell','copy','ability') or not e.get('id') or e.get('controller') not in ids:
            errors.append('invalid stack entry');continue
        if e['id'] in stack_ids: errors.append('duplicate stack entry')
        stack_ids.add(e['id'])
        if e['kind']=='spell': refs.append(e.get('object'))
        elif 'object' in e: errors.append('virtual entry masquerades as physical card')
    listed=[oid for p in s['players'].values() for oid in p['stack']]
    if collections.Counter(refs)!=collections.Counter(listed): errors.append('stack reference mismatch')
    for oid,o in s['objects'].items():
        if o['owner'] not in ids or o['controller'] not in ids: errors.append('unknown object seat')
        if o['attached_to'] is not None and (o['zone']!='battlefield' or o['attached_to'] not in s['objects'] or s['objects'][o['attached_to']]['zone']!='battlefield'): errors.append('invalid attachment reference')
        if any(type(v) is not int or v<0 for v in o['counters'].values()): errors.append('invalid object counter')
        if type(o['damage']) is not int or o['damage']<0: errors.append('invalid marked damage')
    return errors

def view(s,pid):
    """Allowlisted setup/public view. Does not implement acquired/revealed knowledge.
    Refuse later states with private exile/face-down/stack effects rather than leak."""
    if s['stack'] or s['effects'] or s['pending_triggers'] or any(p['exile'] for p in s['players'].values()) or any(o['face']!='front' for o in s['objects'].values()): raise NotImplementedError('complex hidden information requires explicit adjudication')
    def names(z): return [s['objects'][i]['name'] for i in z]
    out={'active':s['active'],'phase':s['phase'],'turn':s['turn'],'priority':s['priority'],'players':{}}
    for seat,p in s['players'].items():
        row={k:p[k] for k in ('life','poison','mulligans','land_plays')}
        row.update(library_count=len(p['library']),hand_count=len(p['hand']),command=names(p['command']),graveyard=names(p['graveyard']),battlefield=names(p['battlefield']))
        if seat==pid: row['hand']=names(p['hand'])
        out['players'][seat]=row
    return out

def mulligan(s,pid,seed):
    p=s['players'][pid]
    if s['phase']!='setup' or p.get('kept') or p['mulligans']>=7: raise ValueError('mulligan not allowed')
    p['mulligans']+=1
    p['library']+=p['hand'];random.Random(int(digest([seed,pid,'mulligan',p['mulligans']]),16)).shuffle(p['library'])
    p['hand']=p['library'][:7];del p['library'][:7]
    for z in ('hand','library'):
        for oid in p[z]:s['objects'][oid]['zone']=z

def keep(s,pid,bottom,free=0):
    p=s['players'][pid]; n=max(0,p['mulligans']-free)
    if s['phase']!='setup' or p.get('kept') or len(bottom)!=n or len(set(bottom))!=n or not set(bottom)<=set(p['hand']): raise ValueError('invalid keep')
    for oid in bottom:
        p['hand'].remove(oid);p['library'].append(oid);s['objects'][oid]['zone']='library'
    p['kept']=True

def move(s,oid,zone,holder=None):
    """Bookkeeping only: caller must independently authorize each move."""
    o=s['objects'][oid]; old=o['zone']; candidates=[p for p in s['players'].values() if oid in p[old]]
    if len(candidates)!=1 or zone not in ZONES: raise ValueError('ambiguous movement')
    new=holder or o['owner']
    if zone in ('hand','library','graveyard','command') and new!=o['owner']:raise ValueError('wrong owner zone')
    if new not in s['players']:raise ValueError('unknown holder')
    candidates[0][old].remove(oid);s['players'][new][zone].append(oid)
    if old!=zone:
        o.update(zone=zone,incarnation=o['incarnation']+1,counters={},damage=0,tapped=False,attached_to=None,face='front',controller=new)
        for other in s['objects'].values():
            if other['attached_to']==oid: other['attached_to']=None
    elif zone=='battlefield':o['controller']=new

def draw(s,pid):
    p=s['players'][pid]
    if not p['library']:p['failed_draw']=True;return None
    oid=p['library'][0];move(s,oid,'hand');return oid

def pay(pool, colored, generic):
    """Unrestricted mana subset only; no hybrid, alternative/restricted costs or effects."""
    if generic<0 or any(k not in COLORS or v<0 for k,v in colored.items()):raise ValueError('unsupported cost')
    p=pool.copy()
    for k,v in colored.items():
        if p.get(k,0)<v:raise ValueError('insufficient colored mana')
        p[k]-=v
    if sum(p.values())<generic:raise ValueError('insufficient generic mana')
    # Deterministic payment for test; real pilot chooses generic source allocation.
    for k in sorted(p):
        v=min(generic,p[k]);p[k]-=v;generic-=v
    return p

def losses(s):
    """Normal loss conditions only. Not valid with continuous/replacement effects."""
    if s['effects']:raise NotImplementedError('effects must be adjudicated first')
    return {pid for pid,p in s['players'].items() if p['life']<=0 or p['poison']>=10 or p.get('failed_draw') or any(v>=21 for v in p['commander_damage'].values())}

def cancel_counters(c):
    x=min(c.get('+1/+1',0),c.get('-1/-1',0));return {k:v-(x if k in ('+1/+1','-1/-1') else 0) for k,v in c.items() if v-(x if k in ('+1/+1','-1/-1') else 0)>0}

def return_modes(c): return [x for x,k in [('persist','-1/-1'),('undying','+1/+1')] if not c.get(k,0)]

def priority_pass(s,pid,passed):
    """Two-player priority handoff subset; caller adjudicates triggered/SBA checkpoints."""
    if s['priority']!=pid:raise ValueError('not your priority')
    other=next(x for x in s['players'] if x!=pid)
    if passed==[other]:return ('resolve_top' if s['stack'] else 'advance_step',[])
    if passed:raise ValueError('bad pass sequence')
    s['priority']=other;return ('pass',[pid])

def result_gate(ledger,gid,status,validation,terminal,log_hash):
    """Prevent duplicate or incomplete entries; does NOT verify legal game by itself."""
    if gid in ledger or status!='official' or validation!='certified' or terminal not in ('win','draw') or not isinstance(log_hash,str) or len(log_hash)!=64:raise ValueError('result not committable')
    ledger.add(gid)

def run(src):
    raw=src.read_bytes();data=json.loads(raw);import hashlib
    h=hashlib.sha256(raw).hexdigest();entries=roster(data);games=schedule(entries,h);decks={d['id']:d for d in data['decks']};g=games[0];s=initial_state(decks,g);orig=base(s);a,b=s['players'];p=s['players'][a];oid=p['hand'][0];cmd=p['command'][0];results=[]
    def check(name,fn):
        try: assert fn() is True; results.append({'test':name,'status':'pass'})
        except Exception as e:results.append({'test':name,'status':'fail','error':repr(e)})
    def rejects(fn):
        try:fn();return False
        except (ValueError,NotImplementedError):return True
    def corrupt(fn):
        t=copy.deepcopy(s);fn(t);return bool(validate(t,orig))
    check('baseline inventory',lambda:not validate(s,orig))
    check('duplicate physical card',lambda:corrupt(lambda t:t['players'][a]['hand'].append(oid)))
    check('missing physical card',lambda:corrupt(lambda t:t['players'][a]['hand'].remove(oid)))
    check('altered physical identity',lambda:corrupt(lambda t:t['objects'][oid].update(name='fabrication')))
    check('negative mana',lambda:corrupt(lambda t:t['players'][a]['mana'].update(G=-1)))
    check('unknown mana color',lambda:corrupt(lambda t:t['players'][a]['mana'].update(Z=1)))
    check('unknown active player',lambda:corrupt(lambda t:t.update(active='ghost')))
    check('invalid commander damage source',lambda:corrupt(lambda t:t['players'][b]['commander_damage'].update({oid:21})))
    check('missing tax ledger key',lambda:corrupt(lambda t:t['players'][a]['commander_casts'].pop(cmd)))
    check('dangling stack reference',lambda:corrupt(lambda t:t['stack'].append({'kind':'spell','id':'1','controller':a,'object':oid})))
    check('dangling attachment',lambda:corrupt(lambda t:t['objects'][oid].update(attached_to='ghost')))
    check('negative object counter',lambda:corrupt(lambda t:t['objects'][oid]['counters'].update({'+1/+1':-1})))
    def all_openings():
        for game in games:
            t=initial_state(decks,game);o=base(t)
            if len(o)!=200 or validate(t,o) or any(len(q['hand'])!=7 or len(q['library'])+len(q['command'])!=93 for q in t['players'].values()):return False
        return True
    check('all 3306 scheduled opening states',all_openings)
    check('deterministic seed replay',lambda:s==initial_state(decks,g))
    check('pilot view excludes opponent hand and both library orders',lambda:'hand' not in view(s,a)['players'][b] and 'library' not in view(s,a)['players'][a] and 'seed' not in view(s,a) and 'objects' not in view(s,a))
    check('complex face-down view fails closed',lambda:rejects(lambda:view({**s,'effects':[{'hidden':True}]},a)))
    def mull():
        t=copy.deepcopy(s);u=copy.deepcopy(s);mulligan(t,a,g['seed']);mulligan(u,a,g['seed']);assert t==u;hand=t['players'][a]['hand'];keep(t,a,hand[:1]);return len(t['players'][a]['hand'])==6 and not validate(t,orig) and t['players'][b]==s['players'][b]
    check('1v1 London mulligan replay and six-card keep',mull)
    def free():
        t=copy.deepcopy(s);mulligan(t,a,g['seed']);keep(t,a,[],free=1);return len(t['players'][a]['hand'])==7 and not validate(t,orig)
    check('free-mulligan parameter (multiplayer rule fixture)',free)
    check('illegal bottom choice rejected',lambda:rejects(lambda:keep(copy.deepcopy(s),a,[oid])))
    check('colored payment',lambda:pay({'G':1,'C':2},{'G':1},2)=={'G':0,'C':0})
    check('colorless cannot pay colored costs',lambda:rejects(lambda:pay({'C':3},{'G':1},2)))
    check('insufficient total mana',lambda:rejects(lambda:pay({'G':1},{'G':1},1)))
    def transfer():
        t=copy.deepcopy(s);move(t,oid,'battlefield',a);inc=t['objects'][oid]['incarnation'];move(t,oid,'battlefield',b);assert t['objects'][oid]['incarnation']==inc;move(t,oid,'graveyard');return oid in t['players'][a]['graveyard'] and not validate(t,orig)
    check('stolen permanent returns to owner graveyard',transfer)
    def newobject():
        t=copy.deepcopy(s);move(t,oid,'battlefield');t['objects'][oid].update(tapped=True,damage=2,counters={'+1/+1':2});move(t,oid,'graveyard');move(t,oid,'battlefield');o=t['objects'][oid];return o['incarnation']==3 and not o['tapped'] and not o['damage'] and not o['counters'] and not validate(t,orig)
    check('zone changes reset object state and increment incarnation',newobject)
    def stack():
        t=copy.deepcopy(s);move(t,oid,'stack');t['stack']=[{'kind':'spell','id':'1','controller':a,'object':oid},{'kind':'copy','id':'2','controller':a}];return not validate(t,orig)
    check('spell copy is virtual, original counted once',stack)
    def drawtop():
        t=copy.deepcopy(s);top=t['players'][a]['library'][0];return draw(t,a)==top and top in t['players'][a]['hand'] and not validate(t,orig)
    check('draw consumes actual top card',drawtop)
    def lifeloss():
        t=copy.deepcopy(s);t['players'][a]['life']=0;return losses(t)=={a}
    check('zero life loss',lifeloss)
    def poison():
        t=copy.deepcopy(s);t['players'][a]['poison']=10;return losses(t)=={a}
    check('ten poison loss',poison)
    def cmdloss():
        t=copy.deepcopy(s);other=t['players'][b]['command'][0];t['players'][b]['commander_damage']={cmd:11,other:10};assert not losses(t);t['players'][b]['commander_damage'][cmd]=21;return losses(t)=={b}
    check('commander damage not aggregated across commanders',cmdloss)
    def empty():
        t=copy.deepcopy(s);q=t['players'][a];
        for i in q['library'][:]:move(t,i,'graveyard')
        assert not losses(t);draw(t,a);return losses(t)=={a} and not validate(t,orig)
    check('empty library loses only after attempted draw',empty)
    check('loss override fails closed',lambda:rejects(lambda:losses({**s,'effects':[{'cannot_lose':True}]})))
    check('opposite counters cancel pairwise',lambda:cancel_counters({'+1/+1':3,'-1/-1':2,'charge':1})=={'+1/+1':1,'charge':1})
    check('Mikaeus persist/undying eligibility alternates',lambda:return_modes({})==['persist','undying'] and return_modes({'-1/-1':1})==['undying'] and return_modes({'+1/+1':1})==['persist'])
    def passes():
        t=copy.deepcopy(s);t['priority']=a;status,seq=priority_pass(t,a,[]);return status=='pass' and priority_pass(t,b,seq)==('advance_step',[])
    check('consecutive passes on empty stack advance step',passes)
    def resolv():
        t=copy.deepcopy(s);t['priority']=a;t['stack']=[{'kind':'ability','id':'1','controller':a}];_,seq=priority_pass(t,a,[]);return priority_pass(t,b,seq)==('resolve_top',[])
    check('consecutive passes with stack resolve top only',resolv)
    check('out-of-priority action rejected',lambda:rejects(lambda:priority_pass({**s,'priority':a},b,[])))
    def commits():
        l=set();result_gate(l,'fixture','official','certified','win','a'*64);return rejects(lambda:result_gate(l,'fixture','official','certified','win','a'*64)) and len(l)==1
    check('duplicate result rejected in fixture',commits)
    check('unfinished result rejected',lambda:rejects(lambda:result_gate(set(),'fixture','official','certified','unfinished','a'*64)))
    check('practice result cannot enter official ledger',lambda:rejects(lambda:result_gate(set(),'fixture','practice','certified','win','a'*64)))
    report={'source_sha256':h,'rules_version':'2.1-preseason','prior_structural_tests':test(data,entries,games),'tests':results,'passed':sum(t['status']=='pass' for t in results),'failed':sum(t['status']=='fail' for t in results),'official_games_played':0,'complete_practice_games':0,'full_rules_engine':False,'launch_gate':'blocked'}
    return report
if __name__=='__main__':
    r=run(pathlib.Path(sys.argv[1]));pathlib.Path(sys.argv[2] if len(sys.argv)>2 else 'certification_report.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
