# Adventora 0.10.29-test

Built on 0.10.28-test.

## Reroll
- Reroll left the "..." menu. It is a small slate button with a gold refresh arrow on the main card row beside Waypoint and Accept, not a red text button. The tooltip says what it does and how many rerolls are left; the arrow dims when none are. The "..." menu keeps Details and Abandon/Dismiss.

## Bounty size
- A bounty goal is capped by character level: `A.bountyGoalCap(level)` = level squared times 2.5 copper, rounded to the silver (level 10: 3s, level 28: 2g, level 40: 4g, level 60: 9g). Applies to zone bounties, quest-gold bounties, recorded and community bounties. Kill counts follow from the goal.

## Level-appropriate creatures
- `A.grayLevel` and `A.mobXP` (BountyRules.lua): a creature gives experience only above the game's grey level (level 28: 21 or lower gives none). Every planner that sends the player after a creature now requires the whole creature level range to give experience: zone bounties, farms, jackpot and treasure hunts, gear hunts, scout camps, collection and supply hunts, world catalog and world baseline sources, Economy lists (steady, easy, jackpot) and FarmAtlas corpse estimates. Materials, skinning and dungeon bosses are unchanged.

## Details
- Details no longer opens on mechanics a card already implies ("loot counts automatically", "arrival counts", "completes when you turn in the quest"). Bounties, farms, jackpots and gear hunts show real facts from the loot index: how much better than the zone's usual kill the creature pays and what else it drops. A card with nothing to show has no Details button.
- The bundled data has no creature lore, weaknesses or elements, so none are shown.

## Tests
- New: `bounty_level_0129` (grey level for every level, goal cap for every level and loot value, every planner at levels 1-60), `details_0129`. `economy_100` updated: a creature below grey is not an easy target.
- 101 test files pass on Lua 5.4 and 5.1. Not run in a live client.
- Doc for Ria: handoff/Adventora_quest_archetypes_v0.10.29.md
