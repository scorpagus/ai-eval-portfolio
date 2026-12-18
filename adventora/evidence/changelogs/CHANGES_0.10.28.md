# Adventora 0.10.28-test

Built on 0.10.27-test.

## Vendor items are always a vendor buy
- Root cause: merchant data (Data/VendorObservations.lua) was only read on the exact bundled client build, so on newer Forever builds Ice Cold Milk had no merchant and the step became "Solo farm ... Venture Co. Drone". It is now read on every supported 1.60 Forever build.
- `A.acquire` buys from the merchant first (Buy N item - vendor price, merchant, zone, with a waypoint) ahead of fishing, gathering, farming and Auction House steps, in Wildcrafter and Wayfarer. In Wayfarer a cheaper Auction House price still wins.
- Farm, hunt and collection offers never target an item a merchant sells without a stock cap: material supplies, "Stock the satchel", shared supply contracts, material leads, treasure and jackpot hunts, recipe-source hunts (`VendorStock.lua`: `A.vendorStocked`).
- Limited stock is never recommended. The bundled merchant list holds only unlimited stock. Merchants you open are checked: an item with a numbered stock is recorded as limited (`A.limitedVendorStock`, saved in `db.limitedStock`) and the step falls back to another source.

## Bounty targets
- `BountyRules.lua`: a bounty target must be a creature with a loot table. Totems, wards, traps, mirror images and rank-numeral summons (Healing Ward V) are never targets. A per-kill bounty must also beat the zone's normal per-mob loot (`A.bountyZoneAvg`). Applies to zone bounties, quest-gold bounties, recorded and community bounties and the Economy detail bounty.

## Gear weights
- Cause of the false upgrade: spirit was weighed far below its Geared Forever value (Affliction 0.25 against spell power 1.9, about 0.13 per spell power; the community weights give 0.6 below level 50, 0.3 above).
- The licensed Geared Forever weights (GPL-3.0, already bundled and credited) now apply on every supported 1.60 Forever build. They were limited to build 71346, so builds like 71427 used the native weights.
- Native fallback weights now follow the same spirit ratio for Affliction, Demonology, Destruction, Shadow, Arcane, Fire, Frost, Elemental and Balance, and carry the secondary schools (Demonology and Destruction fire, Balance arcane, Elemental fire and frost, mage off-schools).
- Result: Robes of the Disgraced Thane against Leftover Abomination Skin for an Affliction Warlock is no longer an upgrade.
- Source: Geared Forever 1.4 weights (GPL-3.0) through OneForAll, plus game mechanics. No Wowhead or unlicensed data.

## Tests
- New: `vendor_stock_0128` (every bundled merchant item, both factions, both play styles, three levels, limited-stock fallback, merchant window), `bounty_targets_0128`, `spirit_school_0128` (every caster spec and level 10-46, licensed and native weights).
- All 99 test files pass on Lua 5.4 and 5.1. Not run in a live client.
