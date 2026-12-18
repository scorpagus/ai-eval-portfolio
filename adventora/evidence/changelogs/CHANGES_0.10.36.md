# Adventora 0.10.36-test

Built on 0.10.35-test.

## Fishing 1-300 guide
- **Easy water for skill-ups** (`FishingGuide.lua`, `A.fishEasyWater`): the Fishing route picks open water where catches do not escape at your skill: starter-zone lakes early (no escapes from 25), capital-city water from 75 (Stormwind canals near Arnold Leland, Ironforge Forlorn Cavern, Orgrimmar pond near Lumak, Thunder Bluff). City water is allowed at every character level; the old level-25 limit had no source in any written guide checked, and was removed.
- **Rank unlocks follow the real cap** (`A.fishRankGuidance`, hooked into `A.rankGuidance` and the route card): Journeyman from the nearest fishing trainer (Katoom only for Horde, only a trainer), Expert Fishing - The Bass and You from Old Man Heming in Booty Bay (Fishing 125, level 20), Artisan from Nat Pagle's quest in Dustwallow Marsh (Fishing 225, level 35) with all four quest fish and where to catch them. The waypoint appears once the level is met.
- **Valuable fishing stays separate:** Explore fishing keeps catch values and pool points; bare city rows moved to the easy-water guide. Pool points are labelled "possible spawn".
- Adopted from Codex: the pool-spawn flag and wording. Not adopted: the comfort re-ranking and escape-warning lines in `Core.lua` (the easy-water rule covers escapes) and their lure text.

## Build split
- `-test` keeps `Data/ForeverFishWaters.lua` (Questie-derived pool pins).
- `-release-preview` leaves that file and its TOC line out until the Questie licence question is settled.

## Tests
`fishing_guide_0136`: both factions x levels 1-60 x Fishing 1-300 (easy water, no escapes from 75, city water above level 25), every cap and rank unlock, level locks, Katoom Horde-only, board routes with the unlock line, 5.1 and 5.4. `fishing_waters_0135` now also passes when the pool file is absent.
