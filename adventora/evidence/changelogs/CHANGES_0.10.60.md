# Adventora 0.10.60-test

## Enchanting card read like a broken machine (Ria: "makes literally 0 sense")
- Notes and the "Materials to buy or gather" heading were numbered as steps. Cause: the card cut its tail at the heading, but the heading carries a colour code, so the cut never matched. The cut now allows the colour code, and note lines (spare-gear note, scan note, price-age note, "no enchant yet" note) are never numbered. Only real steps get numbers.
- "Enchant a spare piece of gear" no longer appears on crafts that are not enchants (oils, rods). Mixed Enchanting routes keep it.
- "Never destroy an upgrade" now reads "Never disenchant an upgrade".
- Tests: enchanting_0154 and steptext_0117 extended. Full suite on Lua 5.4 passes except two tests that need io.popen (not available in this test runner; they passed on 0.10.58).
- Enchant note reworded: "Enchant a spare <slot> you do not mind losing; a new enchant overwrites the old one, so the same piece works for every craft."
- Maple Seed and other vendor items: when a merchant is known only by name and zone (bundled Classic reference), the step is now "Buy N X - vendor price · Name (Zone)" instead of "Obtain N X". New file VendorFallback.lua (A.historicalVendorShop); no waypoint without coordinates.
- One button name on every profession card: "Details" (it used to be "Materials" when a card had a shopping list and "Details" otherwise). Opening it shows the price notes and the materials list together.
- Hover tooltips: every material the planner names is now registered for the item tooltip on step lines (before, only SkillUp route items were), and names are also matched against the bundled item names.
- "Sells for about..." and "N crafts for N skill" lines are notes, not numbered steps.
