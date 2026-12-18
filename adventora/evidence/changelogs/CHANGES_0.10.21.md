# Adventora 0.10.21-test

Built on 0.10.20-test. Goal: Adventora works with no other addon installed, with legal built-in data instead of the helpers it used to need, and lists any helper it finds once.

## What changed
- **Dungeon Quest Atlas removed.** Its licence forbids reuse, so the integration, its `OptionalDeps` entry and its diagnostics line are gone. `A.atlasDungeonSources` returns nothing.
- **Dungeon boss drops without it.** New `Data/DungeonBossDrops.lua` (223 bosses, 5,438 boss and item pairs, from ForeverDB, GPL-3.0; generator `tools/gen_dungeon_boss_drops.lua`) and new `BossLoot.lua`. `A.dungeonBossSources(level,faction)` feeds Gear cards from the bundled table plus the loot the player gets from dungeon bosses (`AdventoraDB.bossLoot[npcID]`, saved on LOOT_OPENED inside a dungeon, boss corpses only). A rate shows only where ForeverDB recorded loot for that exact boss and item. Measured against Dungeon Quest Atlas's 2,711 boss-item pairs, the bundled table plus existing data covers 1,429 of them. Scholomance, Stratholme, Blackrock Spire and Dire Maul wings are covered mostly through recorded loot until the player has seen a boss.
- **Quest data without QuestDB.** `Data/QuestGivers.lua` (ForeverDB, GPL-3.0) holds 5,997 quests and 2,240 NPCs. The 1,119 NPCs that had only world coordinates are converted to map positions with the ForeverDB map bounds (`umaa`); 2,164 of 2,240 now have a waypoint, and the conversion matches ForeverDB's own map spots for 88% of the NPCs that have both. Rewards seen in quest windows are saved by `QuestRewards.lua` and used first. QuestDB is removed from `OptionalDeps`, the diagnostics list and `A.questLibrary()`.
- **Integrations.** `Integrations.lua`: one list of optional helpers (Auctionator, TomTom, Questie, ForeverDB, Drop Tables Data, FarmAtlas Data, SkillUp Forever, ItemDB). A one-time popup lists only the helpers found (signature in `AdventoraDB.integrationsSeen`); Options > Integrations has a switch for each helper that replaces something. With Auctionator found, Adventora's own market scan and its button step aside ("Scan anyway" brings them back); with TomTom found, waypoints use the TomTom arrow instead of the compass. FarmAtlas Data and Drop Tables Data can be switched off. FarmAtlas stays a runtime extra; none of its data is bundled.
- "Install ..." text removed from the shipped files.
- Credits: `THIRD_PARTY_LICENSES.txt`, `Data/PROVENANCE-QUESTGIVERS.md`, `Data/PROVENANCE-DUNGEON-BOSSES.md`, `Data/ItemDB/LICENSE-WoWSims.txt`. The Drop Tables Data (2026.12.14.14), ItemDB (v1.17.0) and ForeverDB (2026-12-14) snapshots bundled before are the same versions as the ones installed, so they were not refreshed.
- Buy steps still disappear for reagents the player already owns (SkillUp Forever behaviour, unchanged).

## Tests
New: `quest_rewards_0121`, `boss_loot_0121`, `integrations_0121`, `integrations_options_0121`, `fishing_0121`. Updated: `libraries`, `gear_latency_019`, `gear_batches`, `provider` (mock names). Results on Lua 5.1 and 5.4 are the same as 0.10.20: the same 8 older tests fail on both (clarity_037, dated_loot_057, economy_100, expedition_045, gear_patch_050, mage35_042, provider, treasure_039), and `gear_batches` fails on 5.1 only. Everything else passes.

## Not checked offline
Everything above was run against mocked game APIs. Not confirmed in a live client: the login popup layout, the new Integrations page, the LOOT_OPENED recording, the TomTom handover.
