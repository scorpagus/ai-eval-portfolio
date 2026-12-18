# Adventora 0.10.48-test

## Forever dungeons: every boss, and what they drop
- Rosters: 16 bosses added so the dungeon tracker lists every boss of the nine Forever-added five-player dungeons. Ruins of Lordaeron: Lordaeron Captain. The Drowned City: Zul'Alai, Var'Taka, Captain Dreadrise, Deathless Marrow, Gill, Min'loth the Serpent. Krol'dok Stronghold: Kroog. Blackmaw Hold: Moontouched Wanderer, Gortek the Apprentice, Tunnelweb Matriarch, Sabella No-Eyes, Mopes. Shaper's Terrace: Titanosaur, Tor'Rel, King Op. Forever-added names (City of Dalaran, Arcane Anomaly and the rest) are untouched.
- Loot: 170 boss-to-item rows added from ForeverDB (GPL-3.0, credited in THIRD_PARTY_LICENSES.txt). 44 bosses got a loot row for the first time. 65 of the 66 bosses in the nine dungeons now have loot (before: 21 of the 50 rostered bosses had any).
- Why the rows were missing: the generator only accepted items ForeverDB's `iinfo` table knows, and it does not know the new Forever items. The new tool reads ForeverDB's `item` table instead.
- 128 of the added rows have no recorded drop chance. They are listed with no percentage and no wording about it. The 42 rows that carry a chance keep the measured/estimated rule (shown only when ForeverDB's own kill record supports it).
- Left out on purpose: items that 5 or more bosses of one dungeon share (Linken's Boots of Iron in The Drowned City) and the Lordaeron Captain's 18 Plans/Patterns, which ForeverDB also lists on 18 old-world instance bosses (a world recipe pool, not that boss's loot).
- Every boss item is a Dungeon prize (A.gearCategory), checked on all bundled rows.
- 0.10.47 tracker fixes (Loading… item names, portrait retries, skull tile) cover the new bosses; the loop test opens every popup.

## The Delve
- The "Defeat one boss" Delve card used to exist only because Hall of Thanes had a single loot row (a lone row looked like the "deepest boss"). With every boss now covered, no dungeon has a unique deepest level, so that card would have vanished. Now, when the bundled levels name no single deepest boss, the card picks one boss of the dungeon by the day's seed (A.ntDelve in NewAdventures.lua). Kill credit works for any rostered boss.

## Not covered
- Hyjal Summit and Barrow Deeps: ForeverDB has no boss or drop records for either raid and nothing open can fill them. No roster or loot was invented. They fill from your own recorded kills.
- Izha'Rel (Shaper's Terrace) has no loot row: ForeverDB lists the encounter's loot on Tor'Rel.
- Old-world gap bosses from the 0.10.26 list (Lord Valthalak, Mor Grayhoof and others) are not part of this change.
- Not run in a live client.

## Files changed
Data/DungeonRosters.lua, Data/DungeonBossDrops.lua, NewAdventures.lua, Data/PROVENANCE-DUNGEON-BOSSES.md, THIRD_PARTY_LICENSES.txt, new tools/add_forever_dungeon_bosses.lua, new tests/forever_dungeons_0148_regression.lua (9 dungeons, 66 bosses, every popup), tests/cards_text_0142_regression.lua (Dungeon prize check over every bundled row), TOCs and README (version).
