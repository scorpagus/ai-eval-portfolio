# Adventora 0.10.56-test

## Recipe data on nearby builds
- Cause: A.bundledBuildSupported() is true only for 1.60.1 build 71346, and the bundled recipe numbers (Data/ProfessionRecipes.lua, crafted items, tool warnings, smelting) were gated by it. Ria's client reports 71427, so every profession plan came from the opened profession window only: "No suitable known recipe found" until a window was opened, then one-skill-point routes.
- New A.recipeDataSupported() (BundledSources.lua): true on 71346, and on 1.60.x builds above 71346 up to 71346 + A.RECIPE_BUILD_SPAN (400). Off for other game versions, older builds and far-off builds. Used by NativeCore bundledKnown and smelting, and Crafting recipeRequirements. All other data sets (drop tables, world data, loot) keep the exact-build rule.
- Safeguard unchanged: a recipe is planned only when the spellbook says it is learned (or the open window showed it learned); open-window data still wins for reagents.
- Test: tests/recipe_build_0156_regression.lua (71346, 71427, +400 edge, +401, 72500, 1.61, 71000, unlearned recipe on 71427). Fails with the span at 0.
- Not proven live: whether recipe numbers changed between 71346 and 71427 (the numbers are the same data Ria's other threads verified on 71346).
