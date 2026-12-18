import random, sys
sys.path.insert(0,'/mnt/data/norin_sim')
import norin_sim_v3 as n

def fresh():
    g=n.Game(random.Random(1),1,10); g.setup(); g.battlefield=[]; g.hand=[]; g.library=[]; return g

def test_apnap_resolution():
    g=fresh(); g.active_player=0; order=[]
    ts=[n.Trigger(0,'a','a',lambda:order.append('A'),1),n.Trigger(1,'b','b',lambda:order.append('B'),1)]
    g.put_triggers_apnap(ts); g.resolve_stack(); assert order==['B','A'],order

def test_legend_rule_after_triggers_collected():
    g=fresh();
    original=g.make_perm(n.COMMANDER,0,0); g.battlefield=[original]
    copy=g.make_perm(n.COMMANDER,0,0,token=True)
    g.put_onto_battlefield([copy],True)
    assert len(g.controlled(0,n.COMMANDER))==1
    assert g.stats['legend_rule_actions']==1

def test_confusion_preserves_ownership():
    g=fresh(); conf=g.make_perm('Confusion in the Ranks',0,0,card_type='enchantment'); g.battlefield=[conf]
    ours=g.make_perm('Sol Ring',0,0,card_type='artifact'); theirs=g.make_perm('Opponent artifact',1,1,card_type='artifact',generic_value=5)
    g.battlefield.append(theirs); g.put_onto_battlefield([ours],True)
    assert ours.owner==0 and theirs.owner==1
    assert ours.controller==1 and theirs.controller==0

def test_liquimetal_expires():
    g=fresh(); coat=g.make_perm('Liquimetal Coating',0,0,card_type='artifact'); target=g.make_perm('Opponent enchantment',1,1,card_type='enchantment',generic_value=5)
    g.battlefield=[coat,target]; g.activate_liquimetal(); assert target.artifact
    g.cleanup_temporary_effects(); assert not target.artifact

def test_diagnostics_unique_names():
    assert len(list(dict.fromkeys(n.DECK))) < len(n.DECK)

if __name__=='__main__':
    for fn in [test_apnap_resolution,test_legend_rule_after_triggers_collected,test_confusion_preserves_ownership,test_liquimetal_expires,test_diagnostics_unique_names]: fn()
    print('all NorinSim v3 tests passed')
