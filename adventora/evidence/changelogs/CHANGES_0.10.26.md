# Adventora 0.10.26-test

Built on 0.10.25-test.

## Drop chances show no sample sizes
- A chance reaches the screen only after the evidence rule (at least 50 corpses and 5 drops, or 200 corpses at 95% and up), so the count adds nothing and can make a reader think Adventora uses a different standard from other addons. Cards, tooltips, the Loot table, Jackpot details and the tracker popup now read "12.5% measured", "3.60% estimated" or "5.00% estimated · Classic".
- `A.rateText(rate, metric, n, hits, counts)`: the shared formatter ignores `n` and `hits` unless `counts=true`. Diagnostics and tests can still ask for "12.5% measured · 340 kills".
- Also removed from Jackpot details: "N kills" after a rate, "N drops / N opened", "N loots" after a community rate, and the opened count on personal solo/group rates. The effort line "~N kills" on a hunt (how many kills to expect) stays, since it is an expectation, not a sample size.
- Rates and the evidence rule are unchanged.
- Tests: `polish_0125` (counts only with the flag; no count in any producer), `treasure_039`, `player_feedback_023`, `quality_sweep`, `spec_evidence`, `performance_evidence` updated.
- Results: all Lua files compile and the full suite passes on Lua 5.4 and 5.1 (see the run recorded in the thread). Not run in a live client.
