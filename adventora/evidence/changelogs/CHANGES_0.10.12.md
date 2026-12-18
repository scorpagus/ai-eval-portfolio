# Adventora v0.10.12-test

Built on 0.10.11-test. Declutter pass from Ria's screenshots. Offline only, never run in the game client.

- Gear cards: "(historical pool)" and "(partial range)" removed. A world drop now reads "World drop · Forever observed enemy levels 23–24". `LootPools.lua` `A.lootPoolText`.
- Market buys: items whose tooltip says "Requires <profession> (N)" are dropped when the player lacks that profession or skill. Unknown tooltips never exclude. `GearReview.lua` `A.playerProfessionRank`, `A.missingProfessionRequirement`, `result.needsProfession` in `A.gearReview`; used in `A.cheapGear` (Core.lua).
- Options > Gear: removed the "Scoring source" button (only one source remains). Profile list is the class's spec profiles only (a feral druid sees Balance, Feral damage, Feral tank, Restoration), without the "Adventora" prefix and without the duplicate generic Caster/Healing/Agility/Tank rows. `NativeCore.lua` `A.nativeProfiles`; Core.lua options Gear section.
- Economy: single "Top 8 farms" header. The "Top 8 of N farms" bar and "Show 8 more" are gone, list is always 8. Core.lua economy render (`local shown=8`).
- Farm details: one headline value, then the loot list. Removed the duplicate source-total line, "(source evidence)", "Recorded coin: 0c", "Other evidence available in Details", and the Evidence / Less evidence button.
- Close by clicking: opening a farm or jackpot detail is a click on its row, and clicking the detail card closes it. The "Back to results" button is gone. `closeOnClick` and `A.economyCloseDetail` in Core.lua.
- README no longer mentions Pawn (fixes `no_pawn_0110_regression`).
- Tests: new `tests/declutter_0112_regression.lua`; updated `clarity_037`, `economy_0110`, `loot_pools_059`.
