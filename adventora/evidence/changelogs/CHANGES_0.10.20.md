# Adventora 0.10.20-test

Built on 0.10.19-test. These fixes are rules, so they apply to every case of the same kind.

## Wayfarer buys, Wildcrafter farms (every material step, every profession)
- **Core.lua `A.acquire`** (used by every profession card and adventure): with Wildcrafter off (Wayfarer), a material that drops from mobs (Briarthorn, Linen Cloth, Light Leather and the rest) is now bought on the auction house when it has a price and can be traded. The mapped farm is shown as "Farm alternative" and is the step's waypoint. With no auction price, Wayfarer still farms. Wildcrafter always farms or gathers.
- Before this, any material with a mob-drop source was farmed unless a vendor sold it for 50c or less, so Wayfarer never offered the AH. Blacksmithing seemed to switch only because ore goes through the gather/smelt path.
- **StepText.lua**: "Buy N Item - AH price" becomes "Buy N Item on the auction house". The price moves to Details, like vendor prices.

## Economy chips
- **StepText.lua `A.economyEmptyChipText`**: the Leather chip without Skinning now reads "You don't have Skinning / Showing all loot instead." Players who have Skinning still see "No leather farms at your level". Cloth and Other materials need no profession, so their text is unchanged (the test checks all three chips). If the profession list can't be read, the generic text is shown.
- **StepText.lua `A.markChoiceButton`** (all choice rows: Economy modes, loot chips, other choice buttons): the active button stays bright, glows and has a gold label. The others are dimmed with gray text. Before, the active button was disabled (gray) and the others were bright red, which made it look as if the wrong one was selected.

## Wowhead data removed (release blocker B1)
- **Data/ReviewedBossSources.lua**: the `drops=`/`observations=` counts for all 4 bosses and the "Wowhead Forever report" label are removed. Only the item/boss link and entrance remain (`metric='SOURCE_ONLY'`, `rate=0`, the same form as the other catalog sources). PROVENANCE-REVIEWED-BOSSES.md is updated.
- A full scan finds no other shipped .lua file that mentions Wowhead, and the new test enforces that. Still open: Data/OneForAll/DungeonLeads.lua (OneForAll says its dungeon loot came partly from Wowhead pages), item C2 in the licensing report.

## Not fixed
- **Empty Vial / Mild Spices buy steps.** StepText keeps "Buy" lines as numbered steps (steptext_0117 checks this), so the lines are lost earlier, in SkillUp Forever's route steps (`p.steps`) or in `A.guideRoute`. Reproducing it needs the SkillUp Forever data from Ria's PC. Next step: allow read access to `Interface\AddOns\SkillUpForever`, or run `/dump` on the First Aid steps.
- **gear_batches_regression fails on Lua 5.1 only.** It patches Core's upvalues through the debug library (`debug.setupvalue(A.startGearJob,'frame',…)`). In 0.10.19 it passed, and here it fails with any two of the three small Core.lua changes. That points to the test's upvalue patching, not to the Gear logic: the Gear code didn't change. Core.lua is still close to Lua 5.1 limits, so new logic goes into helper files (StepText.lua).

## Tests
New: `wayfarer_0120` (Briarthorn, Linen Cloth, Light Leather in both modes, AH step text, gathered ore unchanged), `chips_0120` (all chips with and without the profession, active/inactive button marking, no Wowhead data in shipped files). Updated: first_player_018 and consolidation_016 (boss rows have no counts).
Lua 5.4: 74 of 82 pass, and the 8 failures are the same older ones. Lua 5.1: 73 of 82 pass, the same 8 plus gear_batches (see above).

## Finding: Empty Vial / Mild Spices buy steps (checked against SkillUp Forever on Ria's PC, 19:05 UTC)
- Adventora asks SkillUp Forever for up to 25 steps (`api.Professions({steps=25,recipes=25})`, Core.lua:216), so step truncation isn't the cause. SkillUp's own default is 3.
- SkillUp Forever `Core/API.lua` `Steps()` adds a buy/gather step for each craft's `raw` inputs. Its own comment says these are "what the bags lack for it" (`AcquireInputs(plan.crafts[i].raw)`). So when the vials and spices are already in your bags, SkillUp sends no buy step for them, and Adventora has nothing to show. That matches the card: Train, Farm Briarthorn (still missing), Craft.
- StepText keeps "Buy" lines as numbered steps, and guideRoute passes every buy/gather step through. So no Adventora code drops vendor reagents. This applies to all professions.
- Not changed. If you want owned reagents shown anyway (for example "Have 31 Empty Vial"), Adventora would have to rebuild the reagent list from the recipe itself (`A.bundledRecipeData` / `api.Recipe(spellID)`) instead of SkillUp's bag-aware list. That's a design choice, not a bug fix.
