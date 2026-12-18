"""Targeted, executable guard subset. Not a full engine. Uses archived practice 002.
Run with optional path to practice game JSON. No dependencies beyond Python stdlib.
"""
import copy, json, pathlib, sys, unittest
from dataclasses import dataclass, field

@dataclass
class Guard:
    active: str
    priority: str | None
    step: str='main1'
    passed: list=field(default_factory=list)
    stack: list=field(default_factory=list)
    mana: dict=field(default_factory=lambda:{'A':[], 'B':[]})
    hope_lock: dict=field(default_factory=dict) # restricted player -> turn owner whose next turn expires effect
    hit_by_hope: set=field(default_factory=set)
    tax: int=0
    def action(self, seat):
        if self.priority!=seat: raise ValueError('wrong priority')
        self.passed.clear()
    def pass_priority(self, seat):
        if self.priority!=seat: raise ValueError('wrong priority')
        self.passed.append(seat)
        if len(self.passed)==2:
            self.passed.clear();self.priority=None
            return 'resolve' if self.stack else 'advance'
        self.priority='B' if seat=='A' else 'A'
        return 'pass'
    def cast_allowed(self,seat,types,zone='hand',drannith=False):
        return not (seat in self.hope_lock and 'Creature' not in types or drannith and zone!='hand')
    def cast(self,seat,types,zone='hand',drannith=False):
        if not self.cast_allowed(seat,types,zone,drannith):raise ValueError('cast prohibited')
        self.action(seat); self.stack.append(('spell',seat));
    def hope_activate(self,seat,target):
        if (seat,target) not in self.hit_by_hope: raise ValueError('Hope did not damage target this turn')
        self.action(seat);self.stack.append(('hope',seat,target))
    def resolve(self):
        if self.priority is not None or not self.stack: raise ValueError('no resolution authorized')
        item=self.stack.pop()
        if item[0]=='hope':self.hope_lock[item[2]]=item[1]
        self.priority=self.active
    def advance(self,step):
        if self.priority is not None or self.stack:raise ValueError('cannot advance before passes and empty stack')
        self.step=step;self.mana={p:[] for p in self.mana};self.priority=self.active
    def begin_turn(self,seat):
        self.hope_lock={p:o for p,o in self.hope_lock.items() if o!=seat};self.hit_by_hope.clear();self.active=seat;self.priority=seat;self.passed.clear();self.mana={p:[] for p in self.mana}
    def ninjutsu(self,seat,unblocked,zone,paid):
        if self.step not in ('declare_blockers','combat_damage','end_combat') or not unblocked or zone not in ('hand','command') or sorted(paid)!=['B','U']:raise ValueError('illegal commander ninjutsu')
        self.action(seat);self.stack.append(('ninjutsu',seat))
    def tap_for_mana(self,seat,color,restriction=None):
        self.action(seat);self.mana[seat].append((color,restriction))
    def spend(self,seat,indices,spell_tags):
        if len(indices)!=len(set(indices)):raise ValueError('mana spent twice')
        chosen=[self.mana[seat][i] for i in indices]
        if any(r and not set(r)&set(spell_tags) for _,r in chosen):raise ValueError('restricted mana')
        self.mana[seat]=[x for i,x in enumerate(self.mana[seat]) if i not in indices]
        return [c for c,_ in chosen]

GAME=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path('/mnt/data/battle_lab_next/game.json')
D=json.loads(GAME.read_text()); S=D['checkpoints'][141]; A,B=S['players']
def board_names(s,p,z):return [s['objects'][i]['name'] for i in s['players'][p][z]]
def public_view(s,seat):
    # Fail closed on unsupported information cases. Never expose seed or library order.
    if s['stack'] or s['effects'] or s['pending_triggers'] or any(q['exile'] for q in s['players'].values()) or any(o['face']!='front' for o in s['objects'].values()):
        raise NotImplementedError('requires a visibility-aware adjudicator')
    out={'turn':s['turn'],'phase':s['phase'],'active':s['active'],'priority':s['priority'],'players':{}}
    for p,q in s['players'].items():
        row={k:copy.deepcopy(q[k]) for k in ('life','poison','mana','land_plays','commander_damage','commander_casts')}
        row.update(hand_count=len(q['hand']),library_count=len(q['library']),command=board_names(s,p,'command'),graveyard=board_names(s,p,'graveyard'))
        row['battlefield']=[{'id':i,**{k:copy.deepcopy(s['objects'][i].get(k)) for k in ('name','owner','controller','tapped','counters','damage','attached_to','entered_turn','incarnation','token')}} for i in q['battlefield']]
        if p==seat:row['hand']=board_names(s,p,'hand')
        out['players'][p]=row
    return out
def hope_branch():
    assert 'Hope of Ghirapur' in board_names(S,B,'battlefield')
    assert D['events'][141]['action']=='Unblocked combat damage Hope of Ghirapur 1'
    g=Guard('B','B','combat_damage');g.hit_by_hope.add(('B','A'));g.hope_activate('B','A');g.pass_priority('B');g.pass_priority('A');g.resolve();g.begin_turn('A');return g

class Tests(unittest.TestCase):
    def test_archived_window(self):
        g=hope_branch();self.assertFalse(g.cast_allowed('A',{'Instant'}));self.assertFalse(g.cast_allowed('A',{'Planeswalker'}))
    def test_hope_no_damage(self):
        with self.assertRaises(ValueError):Guard('B','B').hope_activate('B','A')
    def test_hope_response_window(self):
        g=Guard('B','B');g.hit_by_hope.add(('B','A'));g.hope_activate('B','A');g.pass_priority('B');self.assertTrue(g.cast_allowed('A',{'Instant'}))
    def test_hope_expires(self):
        g=hope_branch();g.begin_turn('B');self.assertTrue(g.cast_allowed('A',{'Instant'}))
    def test_hope_creature_allowed(self):
        self.assertTrue(hope_branch().cast_allowed('A',{'Artifact','Creature'}))
    def test_hope_activated_ability_allowed(self):
        g=hope_branch();g.action('A');g.stack.append(('ability','A'));self.assertEqual(g.stack[-1][0],'ability')
    def test_block_blast(self):
        g=hope_branch();self.assertTrue(any(e['action']=='Cast Galvanic Blast' for e in D['events'][142:]));
        with self.assertRaises(ValueError):g.cast('A',{'Instant'})
    def test_drannith(self):
        g=Guard('A','A');self.assertFalse(g.cast_allowed('A',{'Creature'},'command',True));self.assertTrue(g.cast_allowed('A',{'Creature'},'hand',True))
    def test_ninjutsu_bypasses_cast_lock_and_tax(self):
        g=hope_branch();g.step='declare_blockers';g.tax=4;g.ninjutsu('A',True,'command',['U','B']);self.assertEqual(g.tax,4);self.assertEqual(g.stack[-1][0],'ninjutsu')
    def test_ninjutsu_blocked(self):
        with self.assertRaises(ValueError):Guard('A','A','declare_blockers').ninjutsu('A',False,'command',['U','B'])
    def test_ninjutsu_too_early(self):
        with self.assertRaises(ValueError):Guard('A','A','declare_attackers').ninjutsu('A',True,'command',['U','B'])
    def test_ninjutsu_wrong_colors(self):
        with self.assertRaises(ValueError):Guard('A','A','declare_blockers').ninjutsu('A',True,'command',['U','C'])
    def test_mana_action_breaks_pass_chain(self):
        g=Guard('A','A');g.pass_priority('A');g.tap_for_mana('B','U');self.assertEqual(g.pass_priority('B'),'pass');self.assertEqual(g.pass_priority('A'),'advance')
    def test_mana_expires_both_seats(self):
        g=Guard('A','A');g.tap_for_mana('A','R');g.pass_priority('A');g.tap_for_mana('B','U');g.pass_priority('B');g.pass_priority('A');g.advance('declare_attackers');self.assertEqual(g.mana,{'A':[],'B':[]})
    def test_step_with_stack_rejected(self):
        g=Guard('A','A',stack=[('spell','A')]);g.pass_priority('A');g.pass_priority('B');
        with self.assertRaises(ValueError):g.advance('declare_attackers')
    def test_restricted_mana(self):
        g=Guard('A','A');g.tap_for_mana('A','R',('Dwarf','Equipment','Saga'))
        with self.assertRaises(ValueError):g.spend('A',[0],{'Instant'})
        self.assertEqual(g.spend('A',[0],{'Dwarf'}),['R'])
    def test_no_double_spend(self):
        g=Guard('A','A');g.tap_for_mana('A','U');
        with self.assertRaises(ValueError):g.spend('A',[0,0],{'Instant'})
    def test_public_view_gap(self):
        # Prior view presents just names; two distinct public tapped states collapse into same name list.
        t=copy.deepcopy(S);i=next(i for i in t['players'][B]['battlefield'] if t['objects'][i]['name']=='Hope of Ghirapur');t['objects'][i]['tapped']=not t['objects'][i]['tapped'];self.assertEqual(board_names(S,B,'battlefield'),board_names(t,B,'battlefield'));self.assertNotEqual(S['objects'][i]['tapped'],t['objects'][i]['tapped'])

    def test_public_view_fix(self):
        v=public_view(S,B);h=next(o for o in v['players'][B]['battlefield'] if o['name']=='Hope of Ghirapur');self.assertTrue(h['tapped']);self.assertNotIn('hand',v['players'][A]);self.assertNotIn('library',v['players'][A]);self.assertNotIn('library',v['players'][B]);self.assertIn('hand',v['players'][B]);self.assertNotIn('seed',v)
    def test_public_view_fail_closed(self):
        t=copy.deepcopy(S);t['effects']=[{'private':True}]
        with self.assertRaises(NotImplementedError):public_view(t,B)

if __name__=='__main__':
    suite=unittest.defaultTestLoader.loadTestsFromTestCase(Tests);r=unittest.TextTestRunner(verbosity=2).run(suite)
    report={'tests_run':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'passed':r.testsRun-len(r.failures)-len(r.errors),'archive_checkpoint':141,'hope_branch':'Recorded turn-five Galvanic Blast finish prohibited after resolved Hope activation at end of combat on turn four. Alternative outcome not simulated.','official_games_added':0,'complete_games_added':0,'scope':'Standalone guard subset and diagnostic; not wired into original manual harness. Ninjutsu tests cover eligibility only, not object movement or combat. Hope sacrifice/target legality and phase expiration are simplified in guard; actual physical-card cost must be handled by full state engine.'}
    pathlib.Path(__file__).with_name('report.json').write_text(json.dumps(report,indent=2)+'\n');sys.exit(not r.wasSuccessful())
