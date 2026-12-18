# Adventora 0.10.19-test

Built on 0.10.18-test.

## Profession waypoints follow the numbered steps (Ria's First Aid test)
- **Core.lua `A.guideRoute`** now also returns `ordered`: one waypoint per numbered step, in step order. A step's own map point (trainer, vendor or farm spot) is used first, then SkillUp's indexed waypoint for that step.
- **Core.lua `routeNav`**: when a card has `waypoints`, the Waypoint button walks them in step order (1 Train, 2 Buy, 3 Farm, 4 Craft), one step per press, and wraps after the last. Before this, it visited every map point first and every SkillUp step after, so the order didn't match the list.
- The "Gain N skill" adventure (`waypoints=ordered`), the Supply Board copy and the fallback card (no adventure yet, via `A.profFallbackNav`) all use the same order.
- **StepText.lua**: new `A.stepWaypointNav` and `A.profFallbackNav`. When a step is done and drops off the route, the next press starts at the new step 1.
- `A.routeNav` is now exposed (read-only use).

## No hedging text (Ria's standing rule)
Removed text that players still saw:
- Core.lua fishing: "pool availability varies".
- Core.lua crafting detail: "AH resale is an estimate, not a guaranteed sale" and "Skill-ups and node availability vary".
- Core.lua recipe detail: "Craft cooldown, tools and exact output may require the profession window".
- Core.lua quest-giver lead: "Availability and group requirements must be checked in game".
- Core.lua companion card: "(may be historical or outdated)". It now reads "Offer estimate / enemy".
- Core.lua Economy route: "spawn availability may vary".
- Core.lua `/adv listedloot`: "Raw entries may be quest-only or historical".
- LicensedSources.lua: "spawn may require extra steps. Check group and any entrance requirements." Optional bosses now read only "Optional/rare boss."
- ConsolidatedSources.lua: "Catalog source; check current loot and group requirements." removed (`access=nil`, which is nil-safe in Core).
- Core.lua dropped the two `line:match` keeps for those removed phrases.

## Stale login message
- Core.lua printed "Adventora 0.10.11" at every login, plus a one-time "New in 0.10.11" line. The new `A.addonVersion()` reads the version from the TOC, and the "New in" line is gone.

## Licensing
- THIRD_PARTY_LICENSES.txt is replaced with the clean version from `handoff/Adventora_addons_and_attributions.md` (section E). Every file it names exists.
- Two zips: `Adventora_v0.10.19-test.zip` (with tests/tools, for development) and `Adventora_v0.10.19-release-preview.zip` (no `tests/`, so no real save file).

## Tests
- New: `hedging_0119` (scans every TOC-listed file for hedging phrases; checks that the login version comes from the TOC) and `waypoints_0119` (step order, per-press advance, restart after a finished step).
- `no_hedging_0110`: more banned phrases.
- Lua 5.1 (WoW's Lua) fixes, all in the test harness only: `read('a')` changed to `read('*a')`, a `table.unpack`/`loadfile` env shim, and `collector_first_login_027` now picks the lowest-rank recipe instead of depending on `pairs()` order.
- Result: see the bottom of this file.

## Found, not fixed (for 0.10.20)
- **Lua 5.1 limit risk in Core.lua's page render function.** Adding one closure and two locals inside the Professions branch made the Gear page fail on Lua 5.1 ("bad argument to ipairs", got nil, at the `merge` call in `A.startGearJob`), while 5.4 passed. Moving the code into StepText.lua fixed it. The render function is close to a 5.1 limit, so any new code there should go into helpers in other files. This also argues for B4 (reformat and split Core.lua).
- **Buy steps (Empty Vial, Mild Spices) missing on the First Aid card.** StepText keeps "Buy" lines as numbered steps (see `steptext_0117`), so the lines are missing before tidying, in `A.guideRoute`/`A.acquire`. Likely causes to check with live data: `A.acquire` returns "Already have" when bags cover the count, or the SkillUp route for this rank has no buy step. Needs a live `/adv` dump.
- **First Aid card shows Alchemy steps** ("Train Lesser Healing Potion", Briarthorn) in Ria's screenshot. Check which SkillUp profession index feeds `p.steps` for First Aid.
- **Wayfarer vs Wildcrafter for mob drops** (Briarthorn): `A.acquire` picks `farm` before vendor/AH whenever a drop source exists and either Wildcrafter is on or the vendor price is over 50c, so Wayfarer never offers the AH. Fix: in Wayfarer mode, prefer the AH when `ah*qty` is below the farm effort's value, and keep farming as the alternative.
- **Leather chip without Skinning**: show "You don't have Skinning" (or disable the chip) instead of "No leather farms at your level". Also make the active chip's highlight differ from the inactive ones.
- **B1 Wowhead counts** in `Data/ReviewedBossSources.lua` (`drops=`/`observations=` for 4 bosses) are still there. Removing them makes `rate` nil, so the REPORTED_LOOT consumers need a nil-safe path first.

## Test result
Lua 5.4: 72 of 80 pass. The 8 failures are the same 8 older tests that failed in 0.10.18 (clarity_037, dated_loot_057, economy_100, expedition_045, gear_patch_050, mage35_042, provider, treasure_039). Lua 5.1: the 6 earlier 5.1-only failures and gear_batches pass, and the full 5.1 run matched 5.4 up to the cutoff.
