from __future__ import annotations
from dataclasses import dataclass, field
from collections import Counter
from typing import Callable, List, Optional
import argparse, csv, json, os, random, statistics, math

import norin_sim_v2 as v2

"""NorinSim v3

A stricter event/priority layer on top of NorinSim v2.

Major changes:
* ETB and cast triggers are represented as stack objects and placed using APNAP order.
* State-based actions are checked before triggered abilities resolve.
* Opponents have persistent archetypes, boards, removal and combat pressure.
* A limited priority-response model lets the Norin pilot sacrifice threatened permanents.
* Temporary type-changing effects from Liquimetal Coating/Torque expire during cleanup.
* Token ownership and control are kept separate through control exchanges.
* Card diagnostics aggregate duplicate names and report cast, dead-hand and post-cast win rates.

This remains a deck-specific heuristic simulator, not a general implementation of every
Magic card and every possible player choice.
"""

COMMANDER=v2.COMMANDER; DECK=v2.DECK; LANDS=v2.LANDS; CREATURES=v2.CREATURES
ARTIFACTS=v2.ARTIFACTS; ENCHANTMENTS=v2.ENCHANTMENTS; PLANESWALKERS=v2.PLANESWALKERS
MV=v2.MV; RED_REQ=v2.RED_REQ; CARD_TYPE=v2.CARD_TYPE; POWER=v2.POWER; CREATURE_TYPES=v2.CREATURE_TYPES

@dataclass
class Trigger:
    controller: int
    source: str
    label: str
    resolve: Callable[[], None]
    priority: int = 0

@dataclass
class OpponentProfile:
    archetype: str
    spell_rate: float
    creature_rate: float
    artifact_rate: float
    removal_rate: float
    attack_rate: float
    pressure: float
    hand: int = 7
    mana: int = 0

PROFILES = {
    'aggro':   dict(spell_rate=.90, creature_rate=.78, artifact_rate=.14, removal_rate=.07, attack_rate=.92, pressure=1.30),
    'midrange':dict(spell_rate=.84, creature_rate=.58, artifact_rate=.25, removal_rate=.13, attack_rate=.72, pressure=1.00),
    'control': dict(spell_rate=.78, creature_rate=.28, artifact_rate=.30, removal_rate=.22, attack_rate=.38, pressure=.65),
    'combo':   dict(spell_rate=.88, creature_rate=.34, artifact_rate=.42, removal_rate=.09, attack_rate=.30, pressure=.70),
    'tokens':  dict(spell_rate=.87, creature_rate=.72, artifact_rate=.12, removal_rate=.08, attack_rate=.84, pressure=1.15),
}

REPORT_LIMITATIONS = [
    "The stack models deck-relevant triggers and responses, not every possible priority pass or tournament shortcut.",
    "Opponent archetypes are persistent stochastic models rather than complete named 99-card lists.",
    "Combat and target selection use deterministic heuristics with seeded randomness for ties.",
    "Continuous effects are modeled for control, copying, and temporary artifact type changes, not the entire layer system.",
]

class Game(v2.Game):
    stack: List[Trigger]
    resolving_stack: bool
    temp_artifact_uids: set
    opponent_profiles: dict

    def setup(self):
        self.stack=[]; self.resolving_stack=False; self.temp_artifact_uids=set()
        self.opponent_profiles={}
        names=list(PROFILES)
        for p in range(1,4):
            archetype=self.rng.choice(names)
            self.opponent_profiles[p]=OpponentProfile(archetype, **PROFILES[archetype])
            self.stats[f'opponent_{p}_{archetype}']=1
        super().setup()
        # Treat the kept opening hand as cards seen for card-confidence reporting.
        for c in self.hand: self.card_draws[c] += 1

    # ---------- stack / SBA ----------
    def push_trigger(self, trigger:Trigger):
        self.stack.append(trigger)
        self.stats['triggers_created'] += 1

    def put_triggers_apnap(self, triggers:List[Trigger]):
        """APNAP: active player's triggers are put on first, then each other player in turn order.
        The last group placed resolves first. Within a controller's group, the pilot orders
        high-priority effects to resolve first by placing them last.
        """
        if not triggers: return
        order=[(self.active_player+i)%4 for i in range(4)]
        for controller in order:
            group=[t for t in triggers if t.controller==controller]
            group.sort(key=lambda t:t.priority)
            self.stack.extend(group)

    def check_state_based_actions(self):
        # Legend rule. Triggered abilities already collected remain on stack.
        for player in range(4):
            ns=[p for p in self.controlled(player,COMMANDER)]
            if len(ns)>1:
                keep=next((p for p in ns if not p.token),ns[0])
                for p in list(ns):
                    if p.uid!=keep.uid:
                        self.move_to_graveyard(p,'legend_rule')
                        self.stats['legend_rule_actions']+=1
        # Creatures represented with lethal marker from interaction.
        for p in list(self.battlefield):
            if getattr(p,'marked_lethal',False): self.move_to_graveyard(p,'lethal_damage')

    def resolve_stack(self):
        if self.resolving_stack: return
        self.resolving_stack=True
        while self.stack:
            self.check_state_based_actions()
            trig=self.stack.pop()
            self.stats['triggers_resolved'] += 1
            trig.resolve()
            self.check_state_based_actions()
        self.resolving_stack=False

    # ---------- ETB collection ----------
    def put_onto_battlefield(self,perms:List[v2.Permanent],process_triggers=True):
        self.battlefield.extend(perms)
        if not process_triggers:
            self.check_state_based_actions(); return
        triggers=[]
        for p in list(perms): triggers.extend(self.collect_etb_triggers(p))
        self.check_state_based_actions()
        self.put_triggers_apnap(triggers)
        self.resolve_stack()

    def collect_etb_triggers(self,p:v2.Permanent)->List[Trigger]:
        T=[]
        ctrl=p.controller
        mult=self.trigger_multiplier(ctrl) if (p.creature or p.artifact) else 1
        def add(source,label,fn,priority=0,controller=ctrl,count=1):
            for _ in range(count): T.append(Trigger(controller,source,label,fn,priority))

        # Global creature-entry triggers use the post-entry battlefield state.
        if p.creature and ctrl==0:
            if self.has('Impact Tremors'): add('Impact Tremors','damage each opponent',lambda:self.damage_all_opponents(1,'Impact Tremors'),40,count=mult)
            if self.has('Purphoros, God of the Forge') and p.name!='Purphoros, God of the Forge':
                add('Purphoros, God of the Forge','damage each opponent',lambda:self.damage_all_opponents(2,'Purphoros, God of the Forge'),45,count=mult)
            if self.has('Molten Gatekeeper'): add('Molten Gatekeeper','damage each opponent',lambda:self.damage_all_opponents(1,'Molten Gatekeeper'),40,count=mult)
            if self.has('Agate Instigator') and p.name!='Agate Instigator':
                add('Agate Instigator','damage each opponent',lambda:self.damage_all_opponents(1,'Agate Instigator'),40,count=mult)
            if self.has('Terror of the Peaks') and p.name!='Terror of the Peaks':
                add('Terror of the Peaks','targeted damage',lambda p=p:self.damage_best_target(POWER[p.name],'Terror of the Peaks'),42,count=mult)
            if self.has('Rose Room Treasurer') and p.name!='Rose Room Treasurer':
                add('Rose Room Treasurer','alliance',lambda:self.resolve_rose(),25,count=mult)
            if self.has('Irreverent Gremlin') and p.name!='Irreverent Gremlin' and POWER[p.name]<=2:
                add('Irreverent Gremlin','rummage',lambda:self.resolve_gremlin(),20,count=mult)
            if self.has('Weftstalker Ardent') and p.name!='Weftstalker Ardent':
                add('Weftstalker Ardent','creature entry damage',lambda:self.resolve_weft(),40,count=mult)
            if self.has('Genesis Chamber') and not p.token:
                chambers=self.controlled(0,'Genesis Chamber')
                if chambers and not chambers[0].tapped:
                    add('Genesis Chamber','create Myr',lambda ctrl=ctrl:self.create_token('Myr token',ctrl,artifact=True,creature=True,source='Genesis Chamber'),30,count=mult)

        if p.artifact and ctrl==0:
            if self.has('Reckless Fireweaver'): add('Reckless Fireweaver','artifact entry damage',lambda:self.damage_all_opponents(1,'Reckless Fireweaver'),40,count=mult)
            if self.has('Weftstalker Ardent'): add('Weftstalker Ardent','artifact entry damage',lambda:self.resolve_weft(),40,count=mult)

        # Intrinsic ETBs.
        if ctrl==0:
            if p.name=='Ichor Wellspring': add(p.name,'draw',lambda:self.draw(1,p.name),20,count=mult)
            elif p.name=='Mycosynth Wellspring': add(p.name,'search Mountain',lambda:self.search_mountain_to_hand(1),15,count=mult)
            elif p.name=='Solemn Simulacrum': add(p.name,'ramp Mountain',lambda:self.search_mountain_to_battlefield(1),18,count=mult)
            elif p.name=='Pia and Kiran Nalaar':
                add(p.name,'create two Thopters',lambda:self.create_n_tokens(2,'Thopter token',artifact=True,creature=True,source=p.name),30,count=mult)
            elif p.name=='Myr Battlesphere':
                add(p.name,'create four Myr',lambda:self.create_n_tokens(4,'Myr token',artifact=True,creature=True,source=p.name),30,count=mult)
            elif p.name=='Zealous Conscripts': add(p.name,'gain control',lambda:self.steal_best_permanent(until_eot=True,source=p.name),35,count=mult)
            elif p.name=='Knowledge Pool': add(p.name,'imprint three',self.knowledge_pool_imprint,10,count=mult)

        # Mirror March and Molten Echoes are controlled by us and trigger on our nontoken creature.
        if ctrl==0 and p.creature and not p.token and self.has('Mirror March'):
            add('Mirror March','coin flips',lambda p=p:self.resolve_mirror_march(p),32,count=self.trigger_multiplier(0))
        if ctrl==0 and p.creature and not p.token and self.has('Molten Echoes') and 'Human' in CREATURE_TYPES[p.name]:
            add('Molten Echoes','copy Human',lambda p=p:self.make_copy_token(p,'Molten Echoes'),33,count=self.trigger_multiplier(0))

        # Confusion triggers for every player, based on that permanent's current controller.
        if self.has('Confusion in the Ranks') and (p.creature or p.artifact or p.card_type=='enchantment'):
            confusion_controller=self.controlled(0,'Confusion in the Ranks')[0].controller
            c_mult=self.trigger_multiplier(confusion_controller) if (p.creature or p.artifact) else 1
            add('Confusion in the Ranks','exchange control',lambda p=p:self.resolve_confusion_v3(p),50,controller=confusion_controller,count=c_mult)
        return T

    def create_n_tokens(self,n,name,artifact=False,creature=True,source='token',controller=0):
        for _ in range(n): self.create_token(name,controller,artifact,creature,source)

    def resolve_rose(self):
        key=f"rose_resolutions_{self.turn}_{self.active_player}"
        self.stats[key]+=1
        if self.stats[key]<=2:
            self.treasures+=1; self.stats['treasures_created']+=1; self.card_contrib['Rose Room Treasurer']+=1

    def resolve_gremlin(self):
        key=f"gremlin_{self.turn}_{self.active_player}"
        if not self.stats[key]: self.stats[key]=1; self.rummage('Irreverent Gremlin')

    def resolve_weft(self):
        self.damage_all_opponents(1,'Weftstalker Ardent'); self.stats['weftstalker_triggers']+=1

    def damage_best_target(self,amount,source):
        alive=[i for i in range(1,4) if self.life[i]>0]
        if alive: self.damage_opponent(min(alive,key=lambda i:self.life[i]),amount,source)

    def resolve_mirror_march(self,p):
        wins=0
        # Correct process: flip until a loss, then create that many tokens simultaneously.
        while self.rng.random()<.5: wins+=1
        self.stats['mirror_march_coin_wins']+=wins
        copies=[]
        for _ in range(wins):
            copies.append(self.make_perm(p.name,owner=0,controller=0,token=True,artifact=p.artifact,creature=p.creature,
                                         card_type=p.card_type,delayed_exile=True))
            self.card_contrib['Mirror March']+=1
        if copies:
            self.stats['mirror_march_copies']+=wins
            self.put_onto_battlefield(copies,True)

    def resolve_confusion_v3(self,entering):
        if entering not in self.battlefield: return
        controller=entering.controller
        candidates=[q for q in self.battlefield if q.controller!=controller and q.shares_type(entering)]
        if not candidates: return
        target=max(candidates,key=lambda q:q.generic_value or MV.get(q.name,0))
        a,b=entering.controller,target.controller
        entering.controller=b; target.controller=a
        self.stats['confusion_exchanges']+=1
        if a==0 or b==0: self.stats['permanents_gained_control']+=1
        if target.controller==0:
            self.card_contrib['Confusion in the Ranks']+=(target.generic_value or MV.get(target.name,2))

    # ---------- cast/priority ----------
    def on_cast(self,c):
        # Casting any spell triggers Norin before the spell resolves.
        self.trigger_norin()
        self.resolve_stack()

    def opponent_removal(self,target,player):
        """Limited priority window: sacrifice the target if that yields concrete value."""
        if target not in self.battlefield:return
        saved=False
        if target.controller==0 and target.creature and self.has('Goblin Bombardment'):
            self.move_to_graveyard(target,'sacrificed_in_response')
            self.damage_best_target(1,'Goblin Bombardment'); self.stats['response_sacrifices']+=1; saved=True
        elif target.controller==0 and self.has("Ashnod's Altar") and target.creature:
            self.move_to_graveyard(target,'sacrificed_in_response')
            self.treasures+=2; self.stats['response_sacrifices']+=1; saved=True
        if not saved and target in self.battlefield:
            self.move_to_graveyard(target,'opponent_removal'); self.stats['permanents_removed']+=1

    # ---------- temporary continuous effects ----------
    def activate_liquimetal(self):
        sources=self.controlled(0,'Liquimetal Coating')+self.controlled(0,'Liquimetal Torque')
        source=next((p for p in sources if not p.tapped),None)
        if not source:return
        # Prefer turning a valuable opposing nonartifact into an artifact for Tyrant, Welder-style lines, or Vandalblast.
        candidates=[p for p in self.battlefield if p.controller!=0 and not p.artifact and p.card_type!='land']
        if not candidates:return
        target=max(candidates,key=lambda p:p.generic_value or MV.get(p.name,1))
        source.tapped=True; target.artifact=True; self.temp_artifact_uids.add(target.uid)
        self.stats['liquimetal_activations']+=1
        self.card_contrib[source.name]+=1

    def use_activated_abilities(self):
        self.activate_liquimetal()
        super().use_activated_abilities()

    def cleanup_temporary_effects(self):
        for p in self.battlefield:
            if p.uid in self.temp_artifact_uids and CARD_TYPE.get(p.name,p.card_type)!='artifact': p.artifact=False
        self.temp_artifact_uids.clear()

    # ---------- opponents ----------
    def opponent_turn(self,player):
        self.active_player=player
        profile=self.opponent_profiles[player]
        profile.mana=min(12,2+self.turn)
        for p in self.controlled(player): p.tapped=False; p.summoning_sick=False

        if self.rng.random()<profile.spell_rate:
            self.trigger_norin(); self.resolve_stack(); profile.hand=max(0,profile.hand-1)
            roll=self.rng.random()
            if roll<profile.creature_rate:
                self.create_generic_perm(player,'creature')
                if profile.archetype=='tokens' and self.rng.random()<.5:
                    self.create_generic_perm(player,'creature')
            elif roll<profile.creature_rate+profile.artifact_rate:
                self.create_generic_perm(player,'artifact')
            else:
                self.create_generic_perm(player,'enchantment')

        # Threat-aware target selection. Opponents do not dogpile the Norin player by default.
        our_threat=(self.count_creatures(0)+self.count_artifacts(0)+self.stats['aggregate_damage']/12)
        rival_threats=[]
        for q in range(1,4):
            if q==player: continue
            rival_threats.append(self.count_creatures(q)+self.count_artifacts(q)+2)
        target_us_weight=max(2,our_threat)
        total_weight=target_us_weight+sum(rival_threats)
        targets_us=self.rng.random() < min(.72,target_us_weight/total_weight)

        # Removal scales with threat and archetype, then chooses among all opponents.
        removal_chance=min(.45,profile.removal_rate + .012*max(0,self.turn-3))
        if targets_us and self.rng.random()<removal_chance:
            targets=[p for p in self.controlled(0) if p.card_type!='land' and p.name!=COMMANDER]
            if targets:
                target=max(targets,key=lambda p:self.priority(p.name)+self.card_contrib[p.name]*.1)
                self.opponent_removal(target,player)

        # Combat pressure uses actual creatures, but only damages us when we are selected.
        attackers=[p for p in self.controlled(player) if p.creature and not p.summoning_sick]
        if attackers and self.rng.random()<profile.attack_rate:
            self.trigger_norin(); self.resolve_stack()
            if targets_us:
                raw=sum(max(1,p.generic_value or POWER[p.name]) for p in attackers)
                blockers=sorted([p for p in self.controlled(0) if p.creature and p.name!=COMMANDER],key=lambda p:POWER[p.name],reverse=True)
                blocked=min(raw,sum(max(1,POWER[p.name]) for p in blockers[:min(len(blockers),len(attackers))]))
                dmg=max(0,int((raw-blocked)*profile.pressure*.72))
                self.life[0]-=dmg; self.stats['opponent_combat_damage']+=dmg

        if self.has('Knowledge Pool') and self.rng.random()<.65:
            self.pool_exile.append(f"Opponent {player} spell {self.new_uid()}"); self.stats['opponent_pool_triggers']+=1
        self.return_norin_end_step()

    def end_step(self):
        super().end_step()
        self.cleanup_temporary_effects()

    def run(self):
        g=super().run()
        self.stats['died']=int(self.life[0]<=0)
        self.stats['final_hand_cards']='|'.join(sorted(self.hand))
        return g


def wilson_interval(wins,n,z=1.959963984540054):
    if not n:return (0,0)
    phat=wins/n; denom=1+z*z/n
    center=(phat+z*z/(2*n))/denom
    margin=z*math.sqrt((phat*(1-phat)+z*z/(4*n))/n)/denom
    return center-margin,center+margin


def simulate(n=100,seed=260726,max_turns=10,outdir='/mnt/data/norin_sim'):
    os.makedirs(outdir,exist_ok=True)
    games=[]; turns=[]; events=[]
    for i in range(n):
        g=Game(random.Random(seed+i),i,max_turns).run(); games.append(g); turns.extend(g.turn_log)
        all_names=[COMMANDER]+list(dict.fromkeys(DECK))
        for c in all_names:
            if g.card_casts[c] or g.card_draws[c] or g.card_contrib[c] or c in g.hand:
                events.append({'game':i,'card':c,'drawn':g.card_draws[c],'cast':g.card_casts[c],
                               'dead_in_hand':int(c in g.hand),'won':g.stats['win'],
                               'contribution':round(g.card_contrib[c],3)})
    keys=sorted(set().union(*(g.stats.keys() for g in games)))
    prefix='v3_validation'
    with open(f'{outdir}/{prefix}_games_{n}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['game']+keys);w.writeheader()
        for g in games:w.writerow({'game':g.game_id,**{k:g.stats.get(k,0) for k in keys}})
    with open(f'{outdir}/{prefix}_turns_{n}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(turns[0].keys()));w.writeheader();w.writerows(turns)
    with open(f'{outdir}/{prefix}_card_events_{n}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['game','card','drawn','cast','dead_in_hand','won','contribution']);w.writeheader();w.writerows(events)

    wins=sum(g.stats['win'] for g in games); lo,hi=wilson_interval(wins,n)
    summary={
        'version':'NorinSim v3','games':n,'seed':seed,'max_turns':max_turns,
        'table_wins':sum(g.stats['win_type_table'] for g in games),
        'hellkite_tyrant_wins':sum(g.stats['win_type_hellkite_tyrant'] for g in games),
        'deaths':sum(g.stats['died'] for g in games),'win_rate':wins/n,
        'win_rate_95ci':[lo,hi],
        'avg_win_turn':statistics.mean([g.stats['win_turn'] for g in games if g.stats['win']]) if wins else None,
        'avg_norin_returns':statistics.mean(g.stats['norin_returns'] for g in games),
        'avg_aggregate_damage':statistics.mean(g.stats['aggregate_damage'] for g in games),
        'avg_cards_drawn':statistics.mean(g.stats['cards_drawn'] for g in games),
        'avg_tokens':statistics.mean(g.stats['final_tokens'] for g in games),
        'avg_artifacts':statistics.mean(g.stats['final_artifacts'] for g in games),
        'avg_confusion_exchanges':statistics.mean(g.stats['confusion_exchanges'] for g in games),
        'avg_response_sacrifices':statistics.mean(g.stats['response_sacrifices'] for g in games),
        'avg_opponent_combat_damage':statistics.mean(g.stats['opponent_combat_damage'] for g in games),
        'limitations':REPORT_LIMITATIONS,
    }
    with open(f'{outdir}/{prefix}_summary_{n}.json','w') as f: json.dump(summary,f,indent=2)

    rows=[]
    for c in [COMMANDER]+list(dict.fromkeys(DECK)):
        drawn=sum(g.card_draws[c]>0 for g in games)
        cast_games=sum(g.card_casts[c]>0 for g in games)
        casts=sum(g.card_casts[c] for g in games)
        dead=sum(c in g.hand for g in games)
        wins_after_cast=sum(g.stats['win'] and g.card_casts[c]>0 for g in games)
        total=sum(g.card_contrib[c] for g in games)
        rows.append({'card':c,'games_drawn':drawn,'cast_games':cast_games,'times_cast':casts,
                     'cast_rate_when_drawn':round(cast_games/drawn,4) if drawn else 0,
                     'dead_hand_rate_when_drawn':round(dead/drawn,4) if drawn else 0,
                     'win_rate_after_cast':round(wins_after_cast/cast_games,4) if cast_games else 0,
                     'total_contribution':round(total,3),'avg_contribution_per_game':round(total/n,4)})
    rows.sort(key=lambda r:r['avg_contribution_per_game'],reverse=True)
    with open(f'{outdir}/{prefix}_card_diagnostics_{n}.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
    return summary

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('-n',type=int,default=100);ap.add_argument('--seed',type=int,default=260726);ap.add_argument('--turns',type=int,default=10)
    a=ap.parse_args();print(json.dumps(simulate(a.n,a.seed,a.turns),indent=2))
