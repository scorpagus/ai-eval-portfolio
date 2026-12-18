# Scorp's Battle Lab
## Designing and evaluating an AI-assisted testing system

**Andrew Smythe · AI prompt engineering and evaluation portfolio · December 2026**

### Summary

I tested whether an AI could reliably evaluate and improve strategies in a complex card game, instead of relying on its own subjective ratings. I directed it to track recurring failures, change one thing at a time under repeatable conditions, and stress-test strategies against disruption. One revision nearly doubled the chance of deploying a deck's key card by turn two (6.12% to 12.03%). A ten-game head-to-head then ended 5–5, which showed that better opening numbers alone do not prove a stronger deck.

### My role

**Human-directed AI development and evaluation.** I supplied the deck collection, game expertise, testing requirements, feedback and decisions about what to test next. An AI assistant wrote the Python tooling and ran the experiments under my direction. I did not write the code myself.

| Outcome | Evidence | Level |
|---|---:|---|
| Key card deployed by turn two (Cruelclaw deck) | 6.12% → 12.03% | Reproduced |
| Controlled opening and disruption simulations | 156,000 seeded partial runs | Reproduced |
| Failures turned into regression tests | 20 targeted checks, all passing | Reproduced |
| Collection-wide opening-hand diagnostics | 96,000 hands across 96 decks | Reproduced |
| Head-to-head practice games | 5–5, no established winner | Inspected; six replays reproduced |

*Evidence levels: **Reproduced** = re-run in a portfolio audit and matched exactly. **Inspected** = original file recovered and checked, not re-run. **Indexed** = reported in conversation history without a raw log. **Proposed** = new for this portfolio. Some reproductions used inputs kept private, so not every result can be re-run by a visitor.*

## 1. The problem

Magic: The Gathering Commander is a complex rules environment. A plausible AI answer can still be factually wrong, illegal under the rules, or strategically weak, and one lucky game says little about a deck's quality.

I wanted the AI to move beyond opinions and produce results I could check. Three requirements shaped the work:

- **Correctness:** check card identities, costs, actions and game state before accepting a result.
- **Effectiveness:** measure whether a deck carries out its own strategy and recovers when an opponent disrupts it.
- **Fair comparison:** freeze deck versions, compare under identical conditions, and keep inconclusive results instead of turning them into rankings.

## 2. Original prompts and how I would write them today

Each section below shows a real prompt from the project, what it changed, and a refined version written for this portfolio. The refined prompts show how I would make the same instruction testable today; they were not sent during the original work. The original quotations come from indexed conversation history, with original spelling preserved, and are awaiting verification against my complete chat export.

### Prompt A: Build a repeatable evaluation program

**Original · December 13, 2026**

> how many battles do you think you would be able to do randomly so we could get a better power level grasp on each of these decks to update. also being able to remember where each 2p deck fell flat and how often is important as well. if possible we do mass sweep battles with 2p decks and it also would be cool for like some kind of tournement style thing. make sure you are updating yourself with mtg rules and functionalities to make yourself a better player as well

**What it changed:** a single match or AI rating cannot separate a weak strategy from bad luck, a bad matchup or an AI mistake. I asked for randomized testing across many decks, with a record of where each deck failed and how often.

**Refined:**

> Design an evaluation program for the supplied two-player decks. Freeze and identify each deck version, schedule repeated pairings, balance who plays first, and use recorded random seeds where sampling is possible. Log every game's outcome, failure category, relevant game state and whether the issue is attributable to the deck, pilot or an unresolved rules question. Before recording any official result, validate the starting state, legal actions and terminal outcome; reject incomplete or invalid games. Deliver the planned schedule, completed-game count, per-deck win rates with denominators, and failure frequencies. Keep planned games separate from completed games and report any validation gaps that block launch.

**Result:** the AI produced an evaluation playbook and a schedule of 3,306 games across 58 decks, and a certification suite passed 39 checks. Validation gaps kept the league from launching, so no official results were recorded. Keeping a validated schedule separate from completed games was itself an important quality gate.

### Prompt B: Require learning from failure

**Original · December 13, 2026**

> dont continue these unless you are learning from them, if so continue

**What it changed:** more practice adds nothing if the AI keeps repeating the same mistake. I made further testing conditional on learning something from each result.

**Refined:**

> Continue practice only when it can address a documented failure or an untested scenario. For every new defect, record the original decision, the relevant rule or tactical alternative, and the evidence explaining the mistake. Reproduce the failure in a minimal test, add a guard or regression test, and rerun the existing relevant checks. Consider the iteration successful only if it closes a specific coverage gap or the previously failing scenario now passes without breaking an existing check. Preserve the original log, distinguish legality from strategic judgment, and do not infer an alternative winner. Stop and report when additional practice produces no new actionable finding.

**Result:** the AI found a missed defensive play in an archived game: Hope of Ghirapur could have stopped the opponent's finishing spell, Galvanic Blast. It then built 20 focused tests, including one confirming that the recorded finishing line could have been blocked, and all 20 passed. I set the learning requirement; the AI found this specific mistake.

### Prompt C: Test one change at a time

**Original · December 13, 2026**

> make a change each and keep testing after each, sounds like he needed ramp

**What it changed:** the Cruelclaw deck was slow to deploy its key card. Changing many cards at once would hide which change helped. I proposed that the deck lacked early mana (ramp) and asked for one change at a time, tested after each.

**Refined:**

> Test whether earlier mana generation improves Cruelclaw's deployment speed and resilience. Establish a frozen baseline, then replace exactly one card per iteration while preserving the deck's intended strategy and its 25 high-cost payoff cards. Evaluate each version using the same 4,000 random seeds under three conditions: no disruption, first mana-producing artifact removed, and both that artifact and the first commander deployment removed. Track deployment by turns two and three and recovery by turn six. Set an acceptance target before testing: at least a two-percentage-point increase in the relevant primary metric, with no more than a two-point decrease in the other tracked metrics versus the current baseline. If a change fails, revert or justify keeping it with a documented trade-off. Report the exact swaps, rates, sample sizes and limitations; do not label these opening simulations as full games or win rates.

The numerical acceptance targets are new for this portfolio.

**Result:** the AI compared the original deck with four cumulative one-card revisions under the three conditions, using 4,000 seeds each (60,000 runs). It caught and corrected a wrong assumption about how lands enter play, then reran everything. The final version kept all 25 payoff cards and improved every tracked metric.

## 3. What the tests found

### Faster, more resilient opening turns

| Modeled outcome | Original | Revised | Change |
|---|---:|---:|---:|
| Key card deployed by turn 2, no disruption | 6.12% | 12.03% | +5.91 pp |
| Key card deployed by turn 3, no disruption | 83.35% | 87.10% | +3.75 pp |
| Key card deployed by turn 2, first mana artifact removed | 1.15% | 8.03% | +6.88 pp |
| Key card redeployed by turn 6, artifact and key card removed | 60.95% | 67.00% | +6.05 pp |

*60,000 seeded runs. pp = percentage points.*

The revised deck was faster in good conditions and more resilient under disruption, without abandoning its strategy.

### Stress-testing the next bottleneck

A second experiment compared four configurations under two conditions, with 12,000 seeds each (96,000 runs). The recommended change swapped Night's Whisper for Bitter Reunion.

| Modeled outcome | Prior version | Recommended | Change |
|---|---:|---:|---:|
| First attack by turn 4, unopposed | 89.58% | 89.68% | +0.10 pp |
| First attack by turn 5, forced removal | 38.13% | 39.17% | +1.04 pp |
| Graveyard recovery available, forced removal | 1.43% | 2.67% | +1.24 pp |

The gains were small. The real finding was that removal by an opponent remained a major weakness, which the strong unopposed numbers had hidden.

### Did the improvement translate into wins?

I asked for the original and revised decks to play each other, then asked for a larger sample. The series grew from four to ten games.

| Head-to-head result | Games |
|---|---:|
| Original deck wins | 5 |
| Revised deck wins | 5 |
| First player wins | 8 of 10 |

**The revised deck was not proven stronger.** Instead of claiming a better deck from opening metrics, I treated this as a negative result that calls for better-controlled match testing. The simulated Cruelclaw revisions were not applied to the exported collection, so the collection history shows that deck as unchanged.

### Broader evidence

**Leave-one-out design (Alexios deck, July; inspected).** To measure what each creature contributed, the AI swapped one creature at a time for a neutral stand-in of the same cost and compared 5,000 paired games per creature under identical random conditions, with 95% paired confidence intervals. The recovered workbook was inspected but not re-run.

**Running is not the same as running correctly (Forge engine, July; inspected).** When I directed a move to the Forge game engine, a pilot run completed nine of ten games, but logged nine invalid-attack warnings and 76 corrections to where cards were. I did not treat its nine wins as evidence of deck strength: a test that finishes is not necessarily a valid test.

**Collection-wide checks (December; reproduced).** 96,000 opening hands across 96 decks were re-sampled exactly, and an audit of four collection snapshots across 98 decks flagged list errors such as a 105-card deck. More detail is in the [extended notes](evidence/extended-notes.md) and the [deck-by-deck evidence audit](evidence/commander-audit/README.md).

## 4. How the system works and what I contributed

The AI-built system combined specialized Python tools:

- **State tracking:** record each action, check the resulting game state, and roll back a failed action instead of corrupting the record.
- **Regression tests:** turn each missed rule or tactic into a focused, repeatable test.
- **Seeded simulation:** compare deck versions under identical random conditions.
- **Replays and reports:** keep game sequences and results so decisions can be revisited.

This excerpt from the AI-generated state tracker shows the validation pattern. It applies an action, validates the result, logs it with a state fingerprint, and restores the previous state if validation fails:

```python
    def act(self,action,**args):
        """Atomic action: rollback on failure; append exact inputs and resulting state hash."""
        require(not self.result,'Game already finished'); snap=copy.deepcopy(self.__dict__)
        try:
            out=getattr(self,'do_'+action)(**args); self.validate()
            self.events.append({'n':len(self.events)+1,'action':action,'args':copy.deepcopy(args),'output':out,'state_hash':self.state_hash()})
            return out
        except Exception:
            self.__dict__.clear();self.__dict__.update(snap);raise
```

**What I contributed:**

- Turned domain knowledge into measurable evaluation criteria.
- Required failure analysis before more testing.
- Proposed a testable hypothesis (the deck needed ramp) and directed a controlled comparison.
- Asked for a larger sample instead of accepting a preliminary result.
- Reviewed AI output directly and caught its errors (examples below).

### Catching AI errors

The evaluation system grew out of earlier deck work from May to July 2026, where I repeatedly caught the AI presenting confident but wrong analysis. These moments shaped the requirements above. Quotes are from indexed conversation history, with original spelling, and are awaiting verification against my complete chat export.

| Date | What the AI claimed | How I caught it |
|---|---|---|
| May 4, 2026 | A combo could win with infinite damage by turn four | Rejected it as impossible: "you cant infinite at turn 4 with that, you cant even do the 40 life they will have in commander" |
| May 11, 2026 | It had played "10 rounds" of testing | Asked whether the rounds had really been run. The AI admitted it had reasoned through them mentally, with no simulation or rules engine |
| May 15, 2026 | Doran let the deck's defenders attack | Pointed out the mix-up: "how do i actually get these defenders to attack, you keep saying doran does it but arcades is the one that does it" |
| July 26, 2026 | Narrated, hand-played test games were good evidence | Rejected narration and required Python-generated statistics, which led to seeded, paired comparisons |
| December 2026 | Deck lists and card versions were correct | Caught a deck list with 99 cards instead of 100, and the wrong version of a card |

The pattern is the core lesson of the project: an AI's description of a test is not a test. Each catch became a requirement, such as running real code before reporting a result, or checking card text against an authoritative source.

## 5. Limitations

- The simulations model opening turns and attack readiness, not complete games, combat or every card effect.
- The 156,000 runs are two specialized simulations, not full games, and the 3,306 scheduled league games were never played.
- The same AI piloted both sides of the head-to-head games with access to hidden information, and ten games is a small sample.
- The tools check specific rules and game state; they do not validate every rule of the game.

## 6. What I would do next

Add independent adjudication, hide information properly between players, and play larger, balanced head-to-head samples before making any ranking claims. Alongside this AI-directed work, my next portfolio goal is to write small Python evaluation projects myself.

The transferable lesson is that good AI evaluation is not prompting for more output. It is defining what counts as success, exposing errors, changing one thing at a time, and reporting only what the evidence supports.

---

**Evidence:** [evidence guide and reproduction steps](evidence/README.md) · [extended notes](evidence/extended-notes.md) · [benchmark register](evidence/benchmark_register.csv) · [prompt evidence](evidence/prompt_evidence.md) · [collection change history](evidence/data/deck_change_history.csv) · [opening-hand diagnostics](evidence/data/opening_hand_diagnostics.csv)
