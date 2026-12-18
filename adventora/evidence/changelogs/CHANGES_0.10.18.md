# Adventora 0.10.18-test

Built on 0.10.17-test.

## Empty Jackpot / Steady / Easy lists
Finding: the Jackpot list was not empty in the real data (it has candidates from level 10 up); the earlier empty result in my stress run was the mock having no item data. But two real defects showed up while tracing it:
1. Jackpot "scouting" hunts had no lower level limit, so at level 52 the list was mostly level 11 to 47 mobs (junk), while the verified hunts had a fixed 9-level window and could run short.
2. The Jackpot loot chips (Directed, Materials, World) added in 0.10.17 did nothing; removed. Jackpot now shows just the three mode buttons. Cloth/Leather/Other chips on Steady and Easy are unchanged.

Fix (rule for every level): new `A.economyTierFilter` in Metrics.lua. Each list starts with the tight window (Steady within 2 levels, Easy 15 below your cap, Jackpot 5 below your level) and widens in steps (Steady 5, 9, 14; Easy 25, 40; Jackpot 9, 15) only while it has fewer than 3 (Jackpot 5) entries. Nothing above your range is ever shown, and if even the widest step is empty the nearest lower hunts are used. `A.economyLevelAllowed` gets an optional `upperOnly` argument; its normal behavior is unchanged. Core.lua applies the filter at the end of `A.buildEconomyRows`.
Also in Core.lua: if a Cloth/Leather/Other chip has no farms at your level, the list shows all loot with a one-line note instead of an empty page; while item details are still loading, the empty message says "Loading item details" instead of "No matching opportunities".
Data floor: no Jackpot candidates exist below level 10 in the bundled data, so levels 1 to 9 show the "New ones appear as you gain levels" message.

## Stat weights (NativeCore.lua)
Audit of all 28 profiles against game mechanics (see STAT_WEIGHTS_CREDITS.md). Fixed:
- Hunter Strength was weighted like a Rogue's (0.7); Strength gives a Hunter only melee attack power, now 0.3. Hunters now also count Ranged Attack Power at the same value as Attack Power.
- Feral druids got no weapon upgrades at all (weapon damage weight was 0, which skipped every weapon) and ignored Feral Attack Power. Now weapons score by their stats incl. Feral Attack Power (cat 0.7, bear 0.35); cat Strength 1.4 / Agility 1.35 (Strength gives 2 AP, Agility 1 AP plus crit); bear armor 0.12.
- Off-hand weapons were never scored. Rogues, Fury warriors and Enhancement shamans now count the off hand at half weapon damage; a one-hand weapon is compared in both hands. Two-hand specs and tanks are unchanged.
- Spell damage of a single school is worth the same as generic spell power for Shadow priests and Affliction warlocks (factor 1.0, was 0.8); 0.9 for Arcane/Fire/Frost mages; 0.8 where specs mix schools.
- Casters now value mp5 (0.8); melee and agility specs value armor a little (0.02); Enhancement Intellect 0.95 to 0.7.
- New read-only `A.nativeProfileWeights(key)` for tests.
- Not changed: tank, healer and caster core weights, which already differ correctly (Stamina 1.6 tank vs 0.45 caster vs 0.35 healer; healing 1.2 and mp5 2 for healers).
Could not verify offline: how the numbers compare with simulations or the live item stats; Classic gear often carries its crit/hit as "Equip:" text that the item-stat API does not return, so those stats are not scored.
Not done (proposals): rogue weapon speed rules (slow daggers for Assassination/Subtlety, fast off hand for Combat), talent-aware weights (for example Shaman dual wield only with the talent), hit/crit from equip text.

## Tests
New: economy_lists_0118 (720 level/mode/faction/build lists, levels 1 to 60), weights_0118 (58 checks: all 28 profiles, Strength/Agility follow attack power, tank/healer/caster differences, known-good and known-bad items per role, off hand, feral, rings/cloaks/trinkets, no Pawn). Updated: spec_evidence (shadow school factor), clarity_037 (Jackpot has 3 controls). Remaining failures are the same 8 older tests that failed before any change.

## Not checked offline
Real item stats and tooltips, live auction prices, and the look of the controls need a live client.
