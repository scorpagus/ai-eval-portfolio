# Adventora 0.10.54-test

## Enchanting adventures (Codex brief, Ria's open-slot idea)
Already there before this build: the profession mission machinery (learned recipes only, materials and amounts, skill-based goal via auto='skill', tool warnings from A.recipeRequirements, accepted missions not replaced).

New in this build (Enchanting.lua, small hooks in Core.lua):
- Open worn slot: A.openEnchantSlots reads the worn chest, boots, bracer, gloves, cloak, weapon and shield links; a slot with an item and no enchant is open. When you know an enchant for an open slot (slot word taken from "Enchant <Slot> - ..."), that recipe is chosen unless another recipe is clearly cheaper (same 25% + 1 silver rule as below). The card says "Your <slot> has no enchant yet, so this craft is a real upgrade you keep wearing." Existing enchants are never planned over. Without an open slot the card says to enchant a spare piece, since each enchant replaces the last.
- SkillUp Forever route: if SkillUp's public API is present, its first step that you have learned is preferred when its cost is within 25% plus 1 silver of the best and has no more unpriced materials. API errors fall back to the bundled recipe data. Labelled "Route: SkillUp Forever route" or "Route: Adventora recipe data".
- Prices: unpriced materials add "Scan the Auction House to price N of M materials."; saved prices 3+ days old add the age line.
- Nothing is called or claimed "cheapest".
- Licence: SkillUp is read only through its public API at runtime; no SkillUp, QuestieDB or AtlasLoot data is copied.
- Tests: tests/enchanting_0154_regression.lua (standalone, no learned recipe, price lines, skill progress, SkillUp API mock, broken API, open slot, all enchanted, empty slot, cost guard).
- Not proven live: real GetInventoryItemLink enchant field in Forever, Enchanting recipe names in the live client.
