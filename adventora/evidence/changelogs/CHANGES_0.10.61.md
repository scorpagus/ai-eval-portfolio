# Adventora 0.10.61-test

## Enchanting card vs Tailoring card (Ria: "do you see the difference here")
- Cause of "Obtain 10 Maple Seed": the game found a merchant for Maple Seed (through Questie or SkillUp) but with no price, so the planner had no buy price and fell through to "Obtain". A located merchant without a price now gets the bundled merchant price (A.pricedShop, A.vendorBuyPrice in VendorFallback.lua), so the step reads "Buy 10 Maple Seed · Merchant (Zone) · price", like Tailoring's thread and dye steps.
- The 0.10.59 fallback used the item's sell price as its buy price (Maple Seed 50c instead of 2s). It now uses the merchant buy price from bundled merchant rows, and never a sell price. If no price is known, the step still names the merchant and zone.
- Merchants from bundled rows show their name (from the bundled reference) instead of "Merchant #777".
- Details: every "AH alternative" line names its item ("Soul Dust on the auction house: 5s 19c"), for every step verb (Disenchant, Obtain, Buy).
- Materials list: disenchanted, skinned and container items get their own headings (Disenchant, Hunt and skin, Open containers) instead of "Other sources"; merchant leads go under "Buy from vendor".

## Auction House full scan timed out
- If the server does not answer within two minutes, the list already in the client is read at once if there is one. Otherwise the message says the game allows one full scan every 15 minutes per account, and Adventora keeps listening, so a late answer is still read while the Auction House is open.
- Before, Adventora stopped listening at two minutes, and with Auctionator installed a late answer could be skipped.
- New test tests/market_timeout_0161_regression.lua.

Not live-tested.
