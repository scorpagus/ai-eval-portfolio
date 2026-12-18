# Adventora 0.10.52-test

## Wand of Eventide missing from Gear > Market: likely cause fixed
- Ria's /adv whynot output for Wand of Eventide (level 27, +26.7%, 4200c, budget 12470c) passed every per-item rule, and a reproduction of the real search with only that item returns it. What differs in the live search is the order of the candidates: with Auctionator installed the search checked the whole item catalog first and appended the items seen on the Auction House last. The search has a time limit (90 active seconds or 1200 slices) and keeps a partial result when it hits it, so a long catalog could end the search before it reached the wand.
- Now the items seen on the Auction House (cheapest first) are checked before the catalog. tests/market_order_0152_regression.lua: 300 catalog items plus Wand of Eventide as the only Auction House item (Warlock level 28, Auctionator, 4200c, budget 12470c); the wand must be the first item checked and must be returned. The test fails on the old order (first checked item was catalog item 1).
- Not proven in a live client: the time limit is the likely reason, not a measured one. /adv whynot now also runs the real search on the single item, says whether the item is in the candidate list, and prints the last search (candidates, checked, complete or INCOMPLETE, budget); if the wand is still missing, that output names the stage.

## Files changed
Core.lua (candidate order; A.cheapGear optional single-item argument; A.gearIgnored export), GearWhy.lua, README.txt, tests/whynot_0150_regression.lua, new tests/market_order_0152_regression.lua.
