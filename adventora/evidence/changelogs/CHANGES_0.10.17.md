# Adventora 0.10.17-test

Built on 0.10.16-test.

## Stress test (new `tests/stress_0117_regression.lua`)
Generates characters from a seed: 9 classes, 8 races on both factions, levels 1 to 60, starting zones and capitals, 0 to 4 professions at random skills, build 71346 or 71427, no auction data, no Questie, fresh saves. Six fixed edge cases cover no map, no money, two corrupt saves, no professions and level 1. Each character renders all 8 tabs (Economy in all 3 modes) through the real addon code. It fails on Lua errors, nil/NaN/table text, hedging, wrong-faction towns, instance routes and farm levels out of range. About 600 characters were run across 5 seeds. Default is 40 per run (`STRESS_N`, `STRESS_SEED`, `STRESS_DUMP=1` to list cards).

Fixed:
- Professions crashed with no map (loading screen). `zone()` in Core.lua now copes with a nil map.
- A saved variable with a wrong-typed field (text where a number belongs) broke every tab. New `A.repairSave` in Core.lua resets only the mismatched fields at login.
- "Top 1 farms" / "Top 2 farms" now read "1 farm" / "2 farms"; "Top 8 farms" is unchanged.
- Empty Steady/Easy/Jackpot messages no longer mention the removed zone filter.
- "No dungeon upgrade found" filler card now shows only in the Dungeon view, not All.
- "historical world drops" wording removed from the Loot tab.

## Economy controls (B)
Row 1: Steady income, Easy farming, Jackpot hunts (3 equal buttons). Row 2: loot-type chips, all visible at once: All loot, Cloth, Leather, Other (Jackpot: All loot, Directed, Materials, World). The active one is grayed like the active mode. No cycling button, no extra words. Core.lua `A.economyControlPosition(i,total)` and both layout paths.

## Profession cards (C, D)
- New `StepText.lua` (`A.tidyProfessionSteps`, in both TOCs). Steps are short and numbered, one action per line. Vendor prices, drop rates and "AH alternative" text move to Details. "(Zone)" is dropped when it is where you stand. "Solo farm 31 Briarthorn - Defias Drone (Westfall, Lv 22, 21.1%, ~148 kills)" becomes "Farm 31 Briarthorn: Defias Drone, Westfall (Lv 22)". Flavor text is untouched.
- Details now expands inside the card and collapses on a second click (button reads Details / Hide details). It no longer prints to chat, which also removes the duplicated "Cash estimate..." chat line; that sentence is now the last Details line.
- Core.lua card text is wrapped, so long lines wrap inside the card instead of running off it.

## Tests
New: stress_0117, steptext_0117, saves_0117. Updated: clarity_037 (7 economy controls), window_061 (control rows), journal_design_020 (earlier). Test harness support/hedge_harness.lua now takes class, race, professions, no-map and no-money options.
Remaining failures are the same 8 older tests that failed before any change.

## Not checked offline
Chip and step text fit, wrapping and the Details expansion need a live client. The mock cannot see real map names, real auction prices, taint, performance in the real UI, or items that exist only in the live game.
