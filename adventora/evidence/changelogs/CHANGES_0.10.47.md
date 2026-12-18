# Adventora 0.10.47-test

## Dungeon tracker: item names
- Boss loot rows never print "Item <id>". An uncached item shows a grey "Loading…", the game is asked for the item once (A.requestBossItem), and the open popup redraws with the real name when GET_ITEM_INFO_RECEIVED arrives (A.refreshBossLoot). Quality colours and icons are kept.
- Same rule everywhere else: Core.lua itemName and its refreshes, FishingSpots.lua, CommunityLoot.lua, NativeCore.lua (recipe names) use "Loading…" (A.waitingName in UIParts.lua) instead of "item 123 (loading)", "Item #123", "Recipe 123".

## Dungeon tracker: boss icons
- Cause of only the first portrait: the resolver marked each boss as "tried" before the hidden model finished loading, and never asked again after a timeout. It now retries up to 4 times per boss.
- Bosses without a portrait show one consistent skull icon (A.BOSS_ICON) with a short name, never "?".
- Short names (A.bossShortName): first word that is not a title, at most 7 letters (no more "Ham…", "Kam De").

## Files changed
Core.lua, ExpeditionTools.lua, UIParts.lua, FishingSpots.lua, CommunityLoot.lua, NativeCore.lua, tests/dungeon_portraits_056_regression.lua (longer tick window), new tests/dungeon_tracker_0147_regression.lua (33 dungeons, 309 bosses, all rows; also scans all files for placeholder text).
