# Adventora 0.10.25-test

Built on 0.10.24-test. The five top items from the 0.10.24 review (handoff/Adventora_review_v0.10.24.md).

## 1. Version text comes from the TOC (Core.lua)
- The journal title and the Options footer said "v0.10.18 Test" in a 0.10.24 build. The About line and `/adv` diagnostics also had the old number.
- New `A.versionLabel()` and `A.titleText()` read the TOC version: "v0.10.25 Test" for a `-test` build, "v1.0.0" for a release, nothing if the TOC has no version. A release build drops the word Test by itself.
- README header bumped. Test: `polish_0125` (mocked metadata for test, release and missing versions; no hard-coded old version in any shipped file).

## 2. Hedging text removed
- Gone from cards, tooltips, the loot advisor and the Loot tab: "no estimated odds", "Estimates vary by provider", "Historical loot reference, not measured on Forever", "totals are partial", "item entries awaiting value", "Rate unavailable", "Auction quote stale or age unknown", "Output AH resale unavailable/stale", "Crafting margin unavailable", "No current probability estimate", "Limited evidence; not a dependable targeted farm", "Very small sample / Limited sample", "older patch", "seen dropping on Forever", "Active time unavailable", the "Partial results" note, "No result shared" (the loot advisor only lists party members who shared a result), and the mob tooltip's "No measured loot estimate" and "resale prices unavailable" lines (no line when there is no value).
- Reworded to plain source names: "Classic loot table", "Forever drop", "Loot source", "Forever source", "Dropped by". "Historical treasure leads" is now "Classic treasure leads"; "HISTORICAL CONTRACT" is "ESTIMATED FARM". "observed loot sources" is "loot sources". The Loot tab shows nothing (not "Pending") for an item without a price yet.
- Internal fix that came with it: the Loot tab's unpriced-item check used to look for the word "Awaiting" in the reason text; it now checks the two reason codes directly, so rewording cannot break it again.
- Gate: new `hedging_0125` is the 0.10 render gate with 15 more banned words (observed, listed, historical, unavailable, awaiting, partial, stale, pending, unresolved, estimates vary and others). It renders every tab for 5 character, faction and build cases plus the owner save (1,953 strings). Run against 0.10.24 it flagged "observed loot sources" and "historical estimate"; it passes now. `polish_0125` also scans the source for each removed phrase.

## 3. One wording for drop chances (Evidence.lua, Core.lua, Metrics.lua, CommunityLoot.lua)
- New `A.rateText(rate, metric, n, hits)`. Results: "12.5% measured · 340 kills", "3.60% estimated · 3 drops in 50 corpses", "20.0% estimated · 20 drops in 100 loots", "5.00% estimated · 12 players", "5.00% estimated · Classic", and the short form "5.00% estimated" on cards. Measured is used only for per-kill counts; everything else is estimated.
- Routed through it: Gear source line (`A.gearSourceText`), Gear short form (`A.gearShortEvidence`), Jackpot detail (`A.reportedHuntText`), Jackpot lead (`A.jackpotLeadText`), material hunt lines, the "per node" line and the mob tooltip's top drops. About ten wordings are now one.
- The rate shown is the same as before; only the words changed. Test: `polish_0125` checks 8 wordings and all 9 providers' metric names through each producer.

## 4. One name for each control
- The button is Reload and the window is Options. Messages said "Use Refresh to retry", "Press Refresh for updated quotes", "Refresh Gear", "Settings lets you enable more categories", "Enable Developer mode in Settings". They now say Reload and Options; the Prices hint reads "Prices load when you open the auction house". FIRST_ADVENTURE.txt says Options. `/adv options` now opens Options like `/adv settings`.
- Test: `polish_0125` fails on the old words.

## 5. Tests: the 8 older failures are fixed
The 8 tests that failed since 0.10.18 were not code bugs. Each still expected an older rule. They now check the current rule:
- `dated_loot_057`, `economy_100`, `mage35_042`: evidence order is measured kind first, then larger sample, then newer date (this has been so since 0.10.12; the tests still expected date first). Test data now has equal samples where "newer wins" is meant, plus one case for "larger sample beats newer". Tooltip checks use the 0.10.24 top-three list with a Shift hint.
- `expedition_045`: a party member who shared nothing gets no line (was "Unknown"); sessions from before active-time tracking show no rate, new ones do; the mock frame has `GetWidth` for the redesigned tracker settings.
- `clarity_037`: a paused Economy search is kept and resumes where it stopped (51 of 200 visited, then 200), not restarted.
- `gear_patch_050`, `provider`: newer 1.60 builds count as Forever (since 0.10.17), so the "unknown build" cases use a different client. `provider` also uses the 0.10.20 Wayfarer rule (AH purchase with a farm alternative; farm when no price), 8 tabs, the 5-unit minimum for a material hunt, and no longer tests the removed Dungeon Quest Atlas.
- `treasure_039`: personal solo and group rows need the 0.10.23 minimum (50 corpses, 5 drops).
- Also updated for the new wording: `clarity_037`, `community_loot_035`, `gear_0116`, `jackpot_105`, `mob_tooltip_036`, `performance_evidence`, `player_feedback_023`, `quality_sweep`, `spec_evidence`, `standalone_loot_028`. Loaders that read Core directly now load Evidence.lua first (`market_hidden_realm_017`, `performance_evidence`, `spec_evidence`, `mob_tooltip_shift_0124`, `dated_loot_057`).
- `gear_batches` passed on Lua 5.1 and 5.4 in this build.

## Results
Syntax check of all Lua files and the full suite (94 test files, including the new `polish_0125` and `hedging_0125`): all pass on Lua 5.4.6 and Lua 5.1.5, with no remaining failures. The 8 older failures and the Lua-5.1-only `gear_batches` failure noted in 0.10.19 to 0.10.24 are gone. Not run in a live client.

## Not checked without a live client
- How the new title, Options footer and tooltips look; whether the tab strip crowds at the minimum 746 px width.
- Whether the loot advisor and mob tooltip are better with fewer lines (they now stay silent when nothing is known).
- Everything listed as unchecked in CHANGES_0.10.24.md (tracker look, XP and coin counters, scan speed, boss popup, Shift tooltips).
- Decision for Ria: evidence order. Code and tests now agree on "measured kind, then larger sample, then date". The older tests assumed "newest date first". If a newer small sample should beat an older larger one, that is a one-line change in `A.preferDropEvidence` plus three test cases.
