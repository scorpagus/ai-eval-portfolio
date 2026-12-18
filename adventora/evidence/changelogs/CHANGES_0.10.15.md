# Adventora v0.10.15-test

Built on 0.10.14-test. Offline only, never run in the game client. Every change is a rule on level, skill, faction, class or setting; nothing is tied to one character. Files and functions are listed so the other AI can port them.

## Farm values and prices
1. Cause of the Rockjaw Backbreaker and Vorlus numbers: Tough Jerky (vendor 1c) had an auction price of 8g 99s 99c, and the old guard only rejected white items at 100g or more. Tough Jerky at 6.75% drop times that price was almost all of the "57s 80c" per kill.
2. `A.implausibleAuctionPrice` (Core.lua, called in `auctionPriceLive`): for poor/common items the auction price is ignored (value falls back to vendor) when it is more than 60x vendor and over 5s for food and drink, more than 150x vendor and over 50s for other common items, or 10g+ when no vendor price is known. Ignored prices are recorded in `A.priceOutliers`. Green and better items are not affected. Everything that values items goes through this (farms, Economy, Loot, gear market).
3. `A.chooseMarketQuote`: when Auctionator and your own scan differ by more than 5x, the lower is used.
4. Headline = coin + sum of drop chance x price. `A.economyFullFarmEstimate` already did this; a test now pins it.
5. "0 saved prices" next to "2d old": the label counted only Adventora's own scans, while prices came from Auctionator. The header now says "N saved prices", or "Auctionator prices" when Auctionator supplies them, or nothing. (Core.lua, FARMING card.)
6. One kill wording: list and details both say "/ kill" (`A.economyUnits` in Metrics.lua and the farm detail headline).
7. Steady income window: enemies within 2 levels of you (`A.economyLevelAllowed`, Metrics.lua). Jackpot keeps its wide window; Easy farming is unchanged.

## Professions
8. Hedging removed: "(Classic)" and "estimated" in solo farm steps; the "No trainer of your faction teaches this recipe" sentence (dropped in `A.guideRoute` and filtered in `A.playerWords`); the "Trainer listed in Forever data; exact rank availability needs confirmation" line.
9. Blacksmithing: "requires Mining 125 to smelt (you 113)" now reads "smelting unlocks at Mining 125" (`A.acquire`). For Wildcrafter, `A.miningRaiseForSmelting` says to mine in a level-fit zone until the skill opens smelting, with a waypoint, instead of buying.
10. AH alternatives: no "AH alternative" on steps bought from a vendor, and none for items that cannot be traded (`A.acquire`, `ahText`).
11. Trainers for both factions (new `Trainers.lua`, `Data/SkillUp/TrainerSets.lua`): `A.recipeTrainerLead` and `A.rankTrainerLead` pick a trainer of your faction nearest your map. `A.guideRoute` adds the trainer name, zone and a waypoint to train steps, and `A.licensedTrainerLead` (LicensedSources.lua) uses the same data for ranks, including First Aid, Cooking and Fishing where a trainer teaches the rank. If no trainer of your faction can be placed, nothing is shown.
   - Sources, in the order asked: (a) the addon's own `ProfessionTrainers.lua` rows for names and positions; (b) your WoW folder, read-only: SkillUp Forever `Data/Trainer.lua` and `Data/Sources.lua` (which trainer NPCs teach which recipe and rank; cjber, GPL-3.0-or-later, from CMaNGOS classic-db). Credit in `Data/SkillUp/PROVENANCE.md`. Only numeric IDs were copied; (c) QuestieDB is read at runtime for any trainer not in (a), as the addon already does for vendors. I did not search online.
   - Not done: class trainers (spells) and quest-giver locations; those still use the existing checklist.
12. Mining card (`gatheringRoute`, `A.gatherLine`, RoutePolicy.lua): the ore follows skill (`A.MINING_TIERS`: copper 1, tin 65, iron 125, mithril 175, thorium 245), gems like Moss Agate can no longer be the target (`A.gatherTargetItem`), the card says "Mine Tin Ore in <zone>; the next ore opens at Mining 125. Follow 4 marked spots.", and the AH lines and "Smelting guide purchase alternative ... (guide quantity)" are gone. If the guide needs bars it adds "Smelt what you mine into bars at a forge." Herb cards lose their AH lines too. Skinning lost its "skill gains depend on the creature" line.

## Tests
New `tests/fixes_0115_regression.lua` and `tests/rules_0115_regression.lua` (44 cases: levels 10, 21, 36, 55; mining skills 1 to 300; Alliance and Horde trainers; price guard at four vendor prices; herbs). Updated: `gear_patch_050`, `provider_regression`, `world_regression`, `first_impression_029`.
Not covered offline: the real Questie lookups, the zone and waypoint a given character gets, the Wildcrafter mining-raise text (needs the SkillUp API), the saved-prices label in a live window, and how any of it looks in game.
