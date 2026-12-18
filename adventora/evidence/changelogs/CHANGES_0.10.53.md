# Adventora 0.10.53-test

## Wand of Eventide missing from Gear > Market: cause found
- Ria's 0.10.52 /adv whynot output: the search finds the wand alone, it is in the candidate list, the last search was complete (3613 checked), yet the last result did not contain it.
- Cause: in the full search, an affordable item whose data the game had not loaded yet was asked for only while fewer than 40 had been requested and retried only if fewer than 40 were queued, and retried only once. Every unloaded affordable item beyond the first 40 was dropped silently (counted as pending, never shown). Run alone, the wand's data had loaded (it had been hovered), so it was found.
- Now up to 400 items are requested and queued, and the retry runs up to 3 rounds, re-queueing items still missing. tests/market_pending_0152_regression.lua: 251 affordable items with uncached data (the last is the Wand of Eventide case) inside a real job coroutine; all 251 must be listed. With the old caps the same test lists 40.
- Items are still ordered Auction-House-seen first (0.10.52), cheapest first.

## The list fixes itself without Reload
- Ria: after pressing Reload on Gear the wands (Wand of Eventide +27%, Lesser Mystic Wand +19%) appeared. Reload throws away the cached Gear search (outdoor, dungeon, quest, crafted and market results) and runs it again. Until then the tab shows the cached result, and the cached result was built while the game had not yet delivered some items' data; the data arrived afterwards but nothing re-ran the search. That is also why the wands showed up after Reload: the data was loaded by then.
- A.queueGearRetry: when a search finishes with items whose data was unread (pending or metadataMissing above 0), its market part runs once more 4 seconds later (A.startGearJob market-only), once per search, never in a loop, not during combat or while a search runs. tests/gear_autoretry_0153_regression.lua and tests/market_tooltip_0153_regression.lua. GearReview.lua (profession line patterns).
- The Reload button stays: it re-reads everything (also gear you just equipped, prices you just scanned), but the missing-wand case no longer needs it.

## Items vanishing at random after a scan (Ria, 0.10.52)
- Second cause, same family: the full class check reads the item's tooltip and returned false when the tooltip was not readable yet, so the item was skipped silently with no retry. Which items had readable tooltips changed with every scan and reload, so different items vanished each time (after Reload only Flying Tiger Goggles and Gloves of Meditation were left).
- Now an affordable item whose tooltip is unreadable is requested and put in the retry queue (3 rounds, up to 400 items), counted as pending, and the automatic market rerun above covers what is still missing. tests/market_tooltip_0153_regression.lua: 120 items with unreadable tooltips must all be listed (0 with the old code).

## Profession-locked items (Flying Tiger Goggles)
- The Market list must not offer an item that needs a profession the character lacks. The check existed (A.missingProfessionRequirement, "Requires Engineering (50)") and passes its unit test, yet the Goggles were offered in the live client, so the live tooltip text or timing differs from what the code expects. Hardened: lines without a skill number ("Requires Engineering"), "Requires skill in Engineering (50)" and colour-coded lines are recognised, and an item whose tooltip is unreadable is deferred instead of passing. Same test file: Engineering absent, too low, coloured line, line without number are not offered; enough skill or no requirement is offered.
- Not proven for the real Goggles tooltip: /adv whynot now prints the item's "Requires"/Engineering/"Classes" tooltip lines. If the Goggles still appear, run `/adv whynot [Flying Tiger Goggles]` and send the lines.

## /adv whynot: display stage
- When the item is in the last result it now says whether your Slot filter hides it, whether it is in the top 5 shown, or its rank below. When it is not in the result it reports how many items in the last search had unread game data.

## Files changed
Core.lua (caps and retry rounds in A.cheapGear; A.queueGearRetry), GearWhy.lua, README.txt, tests/whynot_0150_regression.lua, new tests/market_pending_0152_regression.lua and tests/gear_autoretry_0153_regression.lua and tests/market_tooltip_0153_regression.lua. GearReview.lua (profession line patterns).

## Live check needed
Press Reload on Gear and see whether Wand of Eventide appears; not proven in a client.
