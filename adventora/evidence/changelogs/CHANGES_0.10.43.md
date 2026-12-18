# v0.10.43-test
- Coins: A.noPipes no longer turns coin icons into letters.
- Chat: Details/Price details buttons that printed status removed (facts now in card text); every player-facing print rewritten in plain words; technical lines stay behind /adv marketstatus and /adv diagnostics.
- StepText: vendor/trainer steps keep zone and price on the line; extra clauses name their item ("Briarthorn on the auction house: ...").
- Fishing: shore landmarks carry fish, A.fishMergeNearby merges landmark into closest real spot (<=0.4) and close spots (<=0.08), "Also near" line.
- Economy: HINT line (no card), Top N farms card removed; Leather chip only with Skinning; leather never counted as ordinary loot (A.isLeatherMaterial).
- Sources: A.creatureDropExcluded / A.pruneCreatureDrops drop herbs (7/9), recipes (9) and quest items (12) from rank-0 creatures after all providers merge; reagentSources, creatureFacts also skip them.
- Profession goal: A.placeObjective (quest font, gold) + A.profFlavor line; A.setStepHover gives item tooltips on step lines.
- AH alternative is never shown for vendor-sold items; the jargon "Cash estimate subtracts..." line removed.
- Tests: cards_text_0142 sections 7-13, steptext_0117 NPC-zone loop, updated fishing/clarity tests.
