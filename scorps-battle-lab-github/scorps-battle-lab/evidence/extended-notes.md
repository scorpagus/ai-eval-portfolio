# Extended notes

Background and supporting experiments moved out of the [main case study](../case-study.md) to keep it short. Content is unchanged from the full draft.

## Development history

| Period | Evaluation development |
|---|---|
| May 2026 | Defined a reusable workflow called Cornbread and specified recurring card-text and external-data verification. |
| July 2026 | Set simulation budgets and directed paired-seed candidate screening, card-level diagnostics, loss attribution and incremental revisions. |
| July 2026 | Directed a transition toward the Forge game engine, with recorded reliability testing, timeouts and warnings. |
| December 2026 | Modernized a deck collection, audited historical changes, and developed collection-wide pilot profiles, opening-hand diagnostics, and tactical drills. |
| December 2026 | Expanded Battle Lab's state tracking, validation gates, regression tests and controlled deployment/recovery comparisons. |

This is a timeline of documented milestones, not a claim of continuous full-time development or complete testing of all decks. July Cornbread and December Battle Lab were related evaluation efforts, not a single fully integrated engine.

## Earlier prompts: verification and computing budget

**Original prompt · May 15, 2026, 10:01:27 UTC**

> add both the verification of suspicious text and EDHRECs staples to all future cornbreads please

I established a standing requirement to verify suspicious card text and compare recommendations with external data rather than trust the AI's memory. EDHREC is a community deck-data service; its popularity data is not independent proof that a card is effective.

**Refined prompt (written for this portfolio):**

> For each proposed change, verify the current card identity and relevant rules text against an authoritative source. Use community inclusion and synergy data as discovery evidence only. Record the source, exact add/cut pair and strategy-specific justification. Flag discrepancies or unresolved interactions instead of treating popularity or a generated explanation as proof.

**Original prompt · July 26, 2026, 17:08:09 UTC**

> have the cap be 10000 games for any sim just for times sake. do everything you just said you had an idea for

I had also requested 5,000 rather than 50,000 screening games in the preceding exchange. The historical Cornbread Source of Truth then documented a per-run cap of 10,000, approximately 5,000 for screens, paired seeds where practical, version preservation and the requirement to run executable code before reporting a result.

**Refined prompt (written for this portfolio):**

> Screen candidate changes with 5,000 modeled runs per configuration; validate promising finalists with up to 10,000 per configuration. Freeze inputs, record seeds and model assumptions, distinguish completed from unfinished runs, and preserve prior versions. Report denominators and uncertainty before accepting a candidate; do not claim a result unless executable testing produced it.

The saved Source of Truth and July Norin screening/finalist tables document these requirements. The refined wording is retrospective; it does not imply every historical experiment complied.

## Collection-wide evaluation and data quality

The four dated collection exports contained 75, 76, 96 and 98 decks. Matching stable deck identities and counting card copies by deck and zone showed that 66 of the original 75 decks changed, nine retained the original composition, and 23 additional decks appeared. Across existing decks, 1,343 card copies were added and 1,340 removed. The snapshots show observed list changes, not experimental outcomes or proof that Battle Lab caused them. The catalogue flags a 105-card Obeka list and a newly observed 90-card Child of Alara draft; a 102-card Minstrel list reached 100. The source marked both incomplete final lists as valid, which illustrates why independent checks matter.

The recovered pilot handbook includes 98 provisional deck profiles: 96 complete lists with 1,000 raw opening hands each and two held for incomplete lists. During this portfolio audit, the saved seeds, original deck inventory and Python sampling were used to reproduce **all 96 opening-hand histograms and the first three recorded hands for every sampled deck**, for a total of 96,000 sampled hands. The combined distribution exactly matched the archived summary. This counts front-face lands only; it does not model mulligans, mana colors, acceleration, opponent actions or full games.

A separate advanced-drill file contains 33 manually constructed scenarios across 22 decks. The audit independently confirmed all 93 listed card references against the corresponding source deck inventories. These checks establish card membership, not tactical correctness in every scenario. Twelve earlier manual rules drills and four reviewed example hands were documented in the handbook itself. The league schedule contained 58 candidate decks and 3,306 planned games, but its official result list remained empty.


## Earlier and broader controlled experiments

The following results were recalculated from archived output or read from saved benchmark tables. Unlike the reproduced tests identified elsewhere, these underlying historical engines were not rerun during the portfolio audit.

| Experiment | Modeled outcome | Evidence |
|---|---|---|
| July Norin finalist | 24.12% → 28.44% modeled win rate after one substitution | 10,000 runs per configuration; same recorded seed; +4.32 pp |
| July Alexios V10.2 | 5,126/10,000 modeled table wins by round 8 | 3,447/4,874 losses or unfinished tables attributed to commander removal/tax pressure |
| December Jodah V2→V3 | Mean completion under forced removal: turn 8.39 → 7.72 | 300 runs per version in a three-player scenario |
| December Child of Alara V11→V12 | Completion by turn 10 with forced removal: 38.33% → 48.33% | 120 runs per version in a three-player scenario |

The July Cruelclaw opening experiment separately contains 20,000 individual records; recounting confirmed 35.135% commander deployment by turn four and 68.23% first attack by turn six. These results belong to an earlier model and are not a statistically valid comparison with the later December revisions.

**Engine reliability matters as much as game results.** I directed the transition toward Forge in July. The archived V12 pilot's reliability summary reports ten attempted games, nine completions, one timeout, nine wins among completed games, nine invalid-attack warnings and 76 zone corrections. That is useful as integration evidence, not a reliable estimate of strategy strength. The preserved V12/V13 harness, logs and reports document actual testing and unresolved reliability issues.

## Additional July and December evidence

**Alexios leave-one-out evaluation (July 2026).** To measure each creature's value, the AI replaced one creature at a time with a neutral stand-in (a plain 3-mana 3/3) and compared 5,000 paired games per creature, reporting 95% paired confidence intervals. The workbook is in [data/alexios_creature_loo_corrected_5000.xlsx](data/alexios_creature_loo_corrected_5000.xlsx); its Method sheet explains the design and states that it is a comparative model, not a full rules engine. Some related Alexios experiments used oversized 110 to 113-card test shells and are not treated as legal-deck results.

**Exhibition games thrown out after a rules audit (December 2026).** Five early exhibition games were excluded from the official standings after a rules audit. One reported winning line, a Kira Nerys blink sequence, turned out to be illegal under the rules. Those games are kept as failure-analysis material, not as results.

**Earlier interaction-aware Cruelclaw models (July 2026).** Five saved output files hold 220,000 rows of model diagnostics across five opponent profiles (removal, counterspells, blockers, commander tax, graveyard hate). Their outcome labels are proxy classifications such as "probable win", not real victories, and the models were not re-run during the audit, so they are kept in the private archive.

The full deck-by-deck search that found these items is in [commander-audit/](commander-audit/README.md).
