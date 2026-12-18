# Adventora 0.10.51-test

## /adv whynot
- Ria's level-28 character did not see Lesser Mystic Wand (level 26, 37s) or Wand of Eventide (level 27) in Gear > Market, so the level rule is not the reason, and nothing offline explains it. `/adv whynot <item link>` (new GearWhy.lua, A.whyNotMarket) runs the same checks the Market list runs, in order, and names the first one that fails: item data, bind type, quality, level, class, owned, score, price and its age (Auctionator and Adventora scan), budget, utility-only, profession, caster accessory. If the item is already in the list it says so.
- Shift-click the item into chat after the command, for example `/adv whynot [Lesser Mystic Wand]`.

## Files changed
GearWhy.lua (new, in both TOCs), Core.lua (command, A.eligibleGear export), README.txt, new tests/whynot_0150_regression.lua.
