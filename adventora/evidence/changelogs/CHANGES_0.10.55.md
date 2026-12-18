# Adventora 0.10.55-test

Six profession features, built on 0.10.54. New file ProfessionExtras.lua (both TOCs, before Core.lua); small hooks in Core.lua and NewAdventures.lua.

1. Reagent tooltip (A.reagentTooltipLine, A.installReagentTooltip): TooltipDataProcessor post-call on item tooltips, pcall-guarded, secret-value guarded, one line per tooltip. Only items in the shopping list of a chosen, unfinished profession or crafted-gear adventure. Hook errors never reach the player (A.reagentTooltipError).
2. Crafts and gold per skill point (A.craftEffortLine): shown under Buy cost on profession cards; absent when any price is missing.
3. Bank and alt holdings (A.materialCount, A.extraHoldings, A.snapshotHoldings): plans now use bags + this character's bank + the last saved counts of other characters (reagent ids only; saved on login after 8 s, bank close and logout in db.holdings). Cards say "Already yours, not in your bags: ..." (m.holdingsLine, kept out of recipeWarnings because warnings count against a recipe when routes are compared). /adv holdings lists saved characters.
4. Shopping list actions (A.shoppingWindow, /adv shopping): select-to-copy box, Auctionator CreateShoppingList ("Adventora materials"), Auctionator MultiSearch while the AH is open. Nothing is bought automatically.
5. Provisions for the Road (A.ntProvisions in NewAdventures.lua): learned Alchemy elixir/flask or Cooking dish within your level, lowest known material cost, craft then use. Completes from the cast signal and the bag count dropping (not at a merchant, not at the AH). No new data tables.
6. Craftable gear upgrades: the Gear tab's Crafted upgrades and "An artisan's upgrade" already existed. New: their material counts use bank and alt stock and the card names where it is.

Tests: tests/profession_extras_0155_regression.lua (features 1-4), provisions block in new_adventures_0130_regression.lua, bank block in mage35_042_regression.lua; blocked_guard_0142 still passes.
Licence: ideas only; no SkillUp code or data copied.
Not proven live: tooltip post-call on Forever, item counts of bank items when the bank was not opened this session, Auctionator API names.
