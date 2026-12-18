# Evidence register — Scorp's Battle Lab

## Evidence levels
- **A — directly inspected historical artifact:** recovered original archive or exact report with verified data.
- **B — indexed conversation excerpt:** prior user-authored text as returned by conversation retrieval. This is not a complete raw conversation transcript.
- **C — assistant-reported or inferred:** useful context but not proof that the user personally found a specific bug or that an experiment was independently validated.

## User-authored excerpts (level B)
All times UTC, as returned by indexed history.

| Date/time | Exact excerpt | Evaluation competency |
|---|---|---|
| 2026-12-13 08:37:45 | can we make a mtg project where we can do stuff like that playtesting. we can call the phrase for you playing decks against each other ‘battle’ | Define workflow and interface |
| 2026-12-13 09:33:26 | how many battles do you think you would be able to do randomly so we could get a better power level grasp on each of these decks to update. also being able to remember where each 2p deck fell flat and how often is important as well. if possible we do mass sweep battles with 2p decks and it also would be cool for like some kind of tournement style thing. make sure you are updating yourself with mtg rules and functionalities to make yourself a better player as well | Evaluation scope, failures and frequency, tournament evaluation |
| 2026-12-13 10:06:57 | Review the Battle Lab rules, state tracking and validation system and improve it before starting the league. | Quality gate |
| 2026-12-13 10:16:27 | Continue advanced pilot training with deck-specific tactical scenarios and verify complex combos. | Scenario-based validation |
| 2026-12-13 11:30:11 | dont continue these unless you are learning from them, if so continue | Require learning rather than volume |
| 2026-12-13 16:02:53 | id like to find weaknesses in decks that i might not know are there using these battles, find a couple that you might think could use that help | Discovery of failure modes |
| 2026-12-13 17:23:32 | make a change each and keep testing after each, sounds like he needed ramp | Hypothesis and controlled incremental experimentation |
| 2026-12-14 07:57:39 | do some more sims on him with random decks and see where he is lacking currntly | Cross-matchup diagnosis |
| 2026-12-14 09:35:17 | add in all changes you think might be good and take out what you know isnt performing, then test | Revised candidate evaluation |
| 2026-12-14 10:29:59 | now compare that latest version with the one we started with and have them fight each other multiple times and rank them | Baseline comparison |
| 2026-12-14 (later, exact time not surfaced) | can you test it more against each other? id like a larger sample | Sample-size challenge |

## Examples of personal error identification

These two examples are from the adjacent Scorp deck-modernization conversations, not proven simulator bugs. The history search returned them as user-authored excerpts with associated assistant responses. They should be checked against the original chat before public quotation.

- 2026-12-09 07:27:49: “this one isnt brute chronologist is the other one” — user corrected the AI's mistaken card entity in Ninth Doctor/Clara research; assistant switched to Obeka, Splitter of Seconds.
- 2026-12-09 09:49:17: “last pasted list actually totals 99 cards” — user flagged the incomplete Commander deck list; indexed history reports the assistant added Fellwar Stone for fair simulations and addressed a later omission.
- 2026-12-07 01:11:05: “does tidus have enough counter generators” — user questioned whether the deck could produce initial counters, exposing a prerequisite the assistant had underweighted. The indexed assistant response described adding cheap counter sources and revising 17 proposed swaps to 19. This is a design critique, not a demonstrated simulator bug.

The exact user messages that might have called out specific illegal game actions were not recovered. Do not credit the owner with discovering Hope of Ghirapur, the Black Gate entry rule, World at War rebound, or the Shard drain error: these are documented in AI-produced artifacts. The user required testing and learning that exposed them.

## Artifact-level corrections and iterations (level A)

| Finding | Evidence | Correct interpretation |
|---|---|---|
| Hope of Ghirapur defensive option missed | Learning_003 README/report/learning.py; Practice_002 game checkpoint 141 | Prior finishing line can be blocked on a counterfactual branch. No alternate winner proved. |
| Simplified pilot view lacked public tapped status | learning.py tests test_public_view_gap/fix/fail_closed | Added a standalone guard; not full hidden-information isolation. |
| Black Gate entering tapped assumption corrected | Incremental README and superseded initial_results.json vs results.json | Model rule corrected; use final results, not initial. |
| Rebound incorrectly applied to exile cast | Mirror_Extended README and game 4 log | Corrected World at War branch, not independent full-game legality. |
| Drain mistakenly applied on reanimation | Mirror_Series README, game 3 | Corrected Shard drain and replayed continuation. |
| More sample requested | Mirror_Series comparison and Mirror_Extended summary | 4 -> 10 manually piloted games, ultimately 5–5; not statistical proof. |

## Later Yurlok analysis (visible current conversation, not recovered artifact)
The current conversation contains a later goldfish experiment for Yurlok using temporary Python scripts and 50,000 partial simulations across five conditions. The scratch files were not present in this audit. The visible historical tool calls contain the earlier script and modifications, but those temporary files were not recovered as intact original artifacts, so this package does not label a reconstruction as original source. The latest *saved Battle Lab source archive found* was the December 14 Cruelclaw mirror extension. The case study emphasizes archived and freshly reproduced source and results.

## Reproduction
The 98-deck input matches the SHA-256 in the original certification report. Original historical ZIPs passed CRC checks; extracted .py files are exact bytes. See manifest.json for individual archive hashes and saved-file references. Recheck logs in audit_results were produced during this audit. Reproducibility does not validate all game rules or model assumptions.

## Earlier Cornbread prompt evidence (indexed excerpts)

UTC dates and original spellings as retrieved. These are not a claim of continuous work.

| Date/time | User excerpt | Evaluation competency |
|---|---|---|
| 2026-05-12 23:24:47 | when i say cornbread what are you supposed to do, define it | Reusable evaluation workflow |
| 2026-05-15 10:00:24 | ok regoogle every card then cornbread | Verify source facts |
| 2026-05-15 10:01:27 | add both the verification of suspicious text and EDHRECs staples to all future cornbreads please | Standing verification requirement |
| 2026-07-26 17:07:19 | agreed, but i dont need 50000 games for each, i think 5000 would be sufficient | Computational budget for screening |
| 2026-07-26 17:08:09 | have the cap be 10000 games for any sim just for times sake. do everything you just said you had an idea for | Per-run cap |
| 2026-07-26 17:20:23 | ok when i say "Continue the Cornbread V5 Cruelclaw simulator." remember everything here we talked about including the new packages adn entire new methodology | Persistence and methodology continuity |
| 2026-07-27 13:55:25 | this is the current list, sim it and do a full cornbread | Explicit current-input requirement |
| 2026-07-27 23:29:30 | first remember exactly how we got into forge and from now on all cornbreads will be done with this new software | Reproducible environment and engine transition |
| 2026-09-03 02:29:44 | do a cornbread | Reuse the workflow |
| 2026-12-08 12:48:28 | cornbread what we have so far and see if anything is going wrong and what we might be missing | Critical review and failure discovery |

The recovered `README_SOURCE_OF_TRUTH.md` corroborates the historical workflow and compute limits, paired seeds when practical, patch-forward policy, versioned source and reports after actual execution. The original Forge reliability reports document both successes and unresolved problems. The user directed the workflow; the AI generated the historical code and many detailed test scenarios.

## AI error catches (indexed excerpts, May to July 2026)

| Date/time (UTC) | User excerpt or event | Evaluation competency |
|---|---|---|
| 2026-05-04 05:01:52 | "you cant infinite at turn 4 with that, you cant even do the 40 life they will have in commander" | Rejected an impossible claimed win using game rules |
| 2026-05-11 21:41:18 | Asked whether "10 rounds" had really been executed; the assistant acknowledged mental line analysis rather than simulation | Demanded empirical evidence; separated analysis from measured trials |
| 2026-05-15 15:22:53 | "how do i actually get these defenders to attack, you keep saying doran does it but arcades is the one that does it" | Corrected a repeated card-function error |
| 2026-07-26 17:21:55 | Rejected narrated manual play-throughs and requested Python-generated statistics | Required executable measurement instead of narration |

Excerpts are from indexed conversation retrieval, not a complete transcript.
