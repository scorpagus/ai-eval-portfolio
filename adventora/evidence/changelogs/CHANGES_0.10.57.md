# Adventora 0.10.57-test

## Recipe data: no build gate (supersedes the 400-build range of 0.10.56)
- Ria's rule: Forever does not change recipe skill ranges; if it ever does, the data is corrected. A build number must never switch the mechanism off.
- A.recipeDataSupported() (BundledSources.lua) now always returns true; its callers (NativeCore bundledKnown and smelting, Crafting recipeRequirements) are unchanged. The learned-spell check stays: a recipe is planned only when the spellbook (or the open window) says it is learned.
- The data files keep only their client-type check (interface 16001 = WoW Forever), which is not a build number.
- Loot, drop and world data keep their exact-build rule.
- Test: tests/recipe_build_0156_regression.lua now asserts that 71346, 71427, a far-off build, another game version, an older build and an unreadable build all plan from the bundled numbers, and that an unlearned recipe is never planned.
