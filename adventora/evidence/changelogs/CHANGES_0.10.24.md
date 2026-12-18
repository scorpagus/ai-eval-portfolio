# Adventora 0.10.24-test

Built on 0.10.23-test.

## Classic boss loot restored (Data/DungeonBossDrops.lua, tools/gen_dungeon_boss_drops.lua)
- 0.10.23 dropped a lot of filler but also left out Classic boss loot that the bundled WhatItDrops tables (CMaNGOS classic-db, GPL-3.0) already hold. The generator now reads all four WhatItDrops partitions (Instances, EasternKingdoms, Kalimdor, Misc) for every boss in its registry: specific rows only (no world-drop rows), green or better, 1% or more. A creature whose chances were measured over fewer than 50 corpses is skipped, so the evidence rule holds.
- Boss file: 199 bosses and 1,345 pairs (was 188 and 781). 564 of the pairs are new Classic rows. Against Dungeon Quest Atlas's 2,711 pairs, the boss file plus the other bundled sources now cover 1,003 from this file alone (was 560).
- Gear cards label these rows "Classic loot table" (items below ID 200000) and keep "ForeverDB dungeon drops" for Forever items. No drop chance is shown for either; the Gear card does not claim one.
- Measurement that led here: of the Classic dungeon gear in AtlasLoot that Adventora seemed to lack, most (all but 13 of 387) sat on bosses already present in the other WhatItDrops partitions. Remaining gaps are Forever-only items with no recorded chance.

## Market scan pacing (NativeCore.lua)
- The scan used to read 250 listings per frame, and only 96 per 30 ms when the frame rate was under 30. In a crowded city that is slow (about 2 minutes for 227,000 listings). It now uses a fixed time slice (6 ms, 3 ms when under 30 fps), a 3,000-listing ceiling and the next frame. The batch no longer shrinks when the frame rate dips. Same API calls and the same cancellation rules.
- Not measured in a live client. Expect a clear speed-up; the exact factor depends on the frame rate.

## Score display (Core.lua, A.gearShortGain)
- A swap that more than doubles the slot score shows "Big upgrade" instead of a runaway percentage (a 3-stamina ring replaced by a good ring read "+475%"). Up to +100% the percentage stays. Details still show score points.

## Dungeon tracker (ExpeditionTools.lua, DungeonNames.lua)
- Root cause of "Boss roster unavailable": the roster was looked up by the instance name the game reports ("Stormwind Stockade") against the bundled dungeon name ("The Stockade"). Names differ for many dungeons, so the roster came up empty. Not a regression from the boss file changes. New `A.dungeonNameMatches` (DungeonNames.lua) resolves same name, an alias, and wings of a bigger instance ("Scarlet Monastery" covers its four wings). The roster and your recorded boss loot (BossLoot) both use it, so boss loot recorded under the game's name now finds the dungeon entrance too.
- Mob XP: starts at 0 (was a dash) and every client format that carries a single number counts (named and unnamed). Formats with a bonus or penalty number are still left out. Coin was not changed: it reads the same money events as the Loot tab.
- Look: progress reads "2 of 5 bosses defeated"; tiles sit on a dark slot with a gold border when alive and a green border with a check when defeated. Settings are rebuilt as switch rows (Show time, mob XP, gold, boss tiles, boss names; Add loot value to gold, which uses your price scan; Lock position) and steppers (Bosses per row, Visible bosses, Opacity), plus New run. All saved per character as before.
- Tracker, settings and roster are built from Adventora's own code and styles.

## Hunted drops: not built
- Jackpot already lists named drops from specific creatures when a price and a measured sample (50 corpses, 5 drops) exist. The Hunted drops idea would add gear and recipes from creatures with at most 5 sources; with the evidence rule that is about 10 measured creature and recipe pairs (80 with loot-table rates, none under level 20) and most would already be in Jackpot when priced. Too small to justify a list. `A.huntedDropOK` from the draft was removed.

## Tests
- New: `scan_pacing_0124`, `boss_classic_0124`, `dungeon_tracker_0124` (every bundled dungeon loads a roster under its own and the game's name, Stockade tiles and kill, XP formats, settings, own boss loot). Updated: `expedition_044` (wording). `first_player_018` (new pacing numbers).
- Lua 5.1 and 5.4: the same 8 older failures as before (clarity_037, dated_loot_057, economy_100, expedition_045, gear_patch_050, mage35_042, provider, treasure_039) plus gear_batches on 5.1 only.
- Not run in a live client: the tracker's look, whether Forever's XP and money messages reach the tracker (coin and XP counters), the scan speed, the Gear dungeon cards with the new rows, the "Big upgrade" wording.

## Dungeon tracker coverage and boss loot popup (follow-up)
- New Data/DungeonRosters.lua: 250 bosses in 32 dungeons, from cMaNGOS instance boss lists and ForeverDB names. The tracker now has a roster for Dire Maul (3 wings), Lower/Upper Blackrock Spire, the Temple of Atal'Hakkar and Onyxia's Lair, and fuller rosters for Blackrock Depths, Scholomance, Stratholme, Maraudon, Wailing Caverns, Zul'Farrak and Gnomeregan. Against OneForAll's 261 bosses this covers 205 by creature ID.
- Not covered (about 56): mostly Forever-added bosses in the Temple of Atal'Hakkar, Lower/Upper Blackrock Spire, Stratholme and Blackrock Depths, plus Bruegal Ironknuckle in the Stockade.
- Raids (Onyxia) are now tracked like dungeons.
- Clicking a boss tile opens a loot popup: item icons, quality-coloured names, upgrade marks, item tooltips, shift-click to link, click again to close.
- Tests: dungeon_tracker_0124 extended. Full suite: same 8 older failures on Lua 5.1 and 5.4. Not run in a live client.

## Roster fill and Shift tooltips
- Data/DungeonRosters.lua now has 294 bosses in 33 dungeons (was 250). The generator adds vanilla bosses (names and creature IDs from ForeverDB, GPL-3.0) in Blackrock Depths, Dire Maul, Blackrock Spire, Stratholme, Temple of Atal'Hakkar, Zul'Farrak, Scholomance and others, and Data/DungeonBossDrops.lua gains 15 more bosses with their loot (1,457 rows from the minimum-evidence filters). Only 12 OneForAll bosses remain unmatched (outdoor/new-zone Forever dungeons such as Blackmaw Hold, The Drowned City, Shaper's Terrace, Krol'dok Stronghold, Ruins of Lordaeron, Gordok Tribute event).
- Mob tooltips show the top 3 drops (existing sort order and evidence rules). Holding Shift shows up to 8 more; a grey "Hold Shift for more" line appears when more exist. The tooltip redraws when Shift is pressed or released. The old drop-count setting no longer changes this. New test mob_tooltip_shift_0124. Not run in a live client.

## Drop Tables refresh (2026-12-16)
- Data/CommunityLoot.lua re-extracted from Forever Drop Tables 2026.12.16 (CC BY-SA 4.0): 1,357 creatures (was 1,324; +33 new, none removed, 301 with more kills), 17,690 item pairs (was 17,116), 922 map matches (was 903). Test counts updated.
- SkillUp Forever 1.23.2: trainer sets, recipe sets and rank trainers re-checked against the installed data; identical, nothing to change.
- ForeverDB unchanged (v2026.12.14.238). AtlasLoot, Dungeon Journal and OneForAll data are not bundled and were not touched.
