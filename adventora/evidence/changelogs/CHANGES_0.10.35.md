# Adventora 0.10.35-test

Built on 0.10.34-test.

## Fishing waters above level 40
- **New pins:** Azshara (Patch of Elemental Water, 4 points) and Dustwallow Marsh (Shipwreck Debris, 4 points), real object spawn points from the Forever QuestieDB catalog (`Data/ForeverFishWaters.lua`, extractor `tools/extract_fish_waters.py`). Characters at level 45-50 with Fishing 140+ are sent to Dustwallow, 55-60 with Fishing 215+ to Azshara, instead of the Loch Modan shore.
- **Skill rule:** a new pool point is offered only when the zone's base fishing skill is at most the character's Fishing minus 10 (`A.fishZoneSkillOK`). The base numbers come from FishMate's `ZONE_BASE` (MIT licence, credited in THIRD_PARTY_LICENSES.txt and `Data/LICENSE-FISHMATE.txt`); facts only, no code copied.
- **What was checked and not used:** FishMate keeps no static coordinates and its recorded pool list on the user's account was empty; GatherMate2_Data has no fishing data; web guides (wow-professions, warcrafttavern, wowf.io) give zones without coordinates and wowf.io forbids bulk copying.
- **Still open:** no pool points exist in the source for Feralas, Tanaris, Hinterlands, Un'Goro or Winterspring, so those zones are not offered.

## Tests
`fishing_waters_0135`: levels 1-60 x both factions x Fishing 1-300, 10,000+ offered spots, each with a pin, level fit and skill fit.
