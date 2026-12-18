# Adventora 0.10.23-test

Built on 0.10.22-test. One rule: a drop chance only counts when enough corpses stand behind it.

## Why
A farm or gear card sent players to Juvenile Paletusk for Insignia Cap at "20%". ForeverDB had recorded the item once in 6 corpses. Insignia Cap is a world-drop item with 422 sources, nearly all under 1%. Nothing was misattributed; the sample was tiny. In the installed ForeverDB, 5,305 of 5,352 recorded green-or-better creature rows come from fewer than 50 corpses or fewer than 5 drops, and 1,714 of those show 10% or more.

## The rule (Evidence.lua, loaded before Providers.lua)
- `A.dropEvidenceEnough(rate,sample)`: at least 50 corpses (or opens), at least 5 drops, and a rate of 95% or more needs 200 corpses. This was already the farm rule; it now covers everything.
- Applied to: ForeverDB farms, dungeon boss rows and fishing (`reliableRate`); ForeverDB gear leads (they used 5 corpses and 1 drop before; the lead path now uses the same rule); `A.bossReportedEvidence` (was 1 corpse); Everloot reported loot (was 20); your own recorded loot (`PersonalObservations`, was 20 opens, now 50 opens and 5 drops).
- Below the threshold a drop is ignored for ranking and is not shown with a hedge.
- Sources with no sample count (loot-table values, Classic data) keep their existing handling: they carry the labels "Reference rate" or "Estimated" and never claim a measured chance. For stored chances with no sample, `A.impliedSample` and `A.thinChance` flag fractions such as 1 in 5 or 1 in 3 (under 30 corpses). The dungeon boss generator uses them: a boss row for an item with more than 3 sources needs a recorded chance that is not thin. Items with at most 3 sources are boss loot and stay.
- `Data/DungeonBossDrops.lua` regenerated: 188 bosses, 781 pairs (was 223 bosses, 5,438 pairs). Most of what went was world-drop pool filler (for example about 56 of 64 items on Targorr the Dread). It now covers 560 of the 2,711 pairs Dungeon Quest Atlas listed (was 1,429, much of it filler). Your own boss loot and EG Link fill the rest over time.
- `A.huntedDropOK(class,quality,sources,rate,sample)` is in place for a future Hunted drops list (gear and recipes, green or better, at most 5 sources, enough corpses). Nothing shows it yet.

## Tests
- New: `evidence_0123` (Paletusk rows, a grid of 36 thin sample and hit combinations that must all be ignored, a well-sampled row that must be kept, boss evidence, hunted-drop gate).
- Updated mocks for the new minimums: `gear_coverage_015`, `gear_latency_019`, `boss_loot_0121`; Evidence.lua added to the test loaders.
- Results (Lua 5.1 and 5.4): same 8 older failures as before (clarity_037, dated_loot_057, economy_100, expedition_045, gear_patch_050, mage35_042, provider, treasure_039) plus gear_batches on 5.1 only. Everything else passes.
- Not run in a live client.
