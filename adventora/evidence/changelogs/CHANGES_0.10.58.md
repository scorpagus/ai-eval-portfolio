# Adventora 0.10.58-test

## Self-sourced materials are not free (Ria: "if i grind for a week and make 50 gold and spend 49 on an enchant i didnt just make 1 gold, i lost 49")
- Cause: in Wildcrafter style, Enchanting materials from "Disenchant spare gear" (and farm/gather steps) had no cash cost, so Lesser Striking (Soul Dust + Large Glimmering Shard, about 61s per craft at auction) ranked as free and beat cheaper enchants. The card showed no cost at all.
- A.hiddenMaterialCost(m) (ProfessionExtras.lua): value of the recipe's materials at Auction House quotes minus the gold actually spent; set as m.hiddenCost in recursiveRoute. Added to the candidate score in both routes of professionMission, to A.wildRecipeScore (x10 like cash), and to A.preferRouteCandidate. If a material has no quote the value is unknown and counts as 0 (no guess).
- Card: "N crafts for M skill . X per skill point" now includes that value; new line "Materials you farm or disenchant cost no gold, but would sell for X at auction." (skipped when the profit line already says it).
- Test: profession_extras_0155 (Lesser Striking vs a Soul Dust only enchant in Wildcrafter style; the cheaper one wins; hidden cost and lines; Wildcrafter score ordering).
- Not proven live: Ria's exact recipe list; the choice depends on which orange recipes she has learned.
