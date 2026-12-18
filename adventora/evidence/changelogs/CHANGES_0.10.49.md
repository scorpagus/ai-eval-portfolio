# Adventora 0.10.49-test

## Dungeon tracker value
- The tracker's third figure was direct coin only (0g 15s 23c) while the Dungeon Session card showed the estimate (95s 60c). It now shows "Est. value" = coin + grey + vendor + auction, from one function (A.sessionEstimatedValue in Core.lua) that the session card uses too. Drawn with coin icons.
- The "Add loot value to gold" switch in the tracker settings is removed (it showed credited loot, a third number).
- Other places checked: Dungeon Session card, Farming session panel and Bounty card already lead with the estimate and label direct coin separately; Chronicle "Direct coin" is labelled as such on purpose.

## Files changed
Core.lua, ExpeditionTools.lua, README.txt, tests/expedition_045_regression.lua, tests/dungeon_tracker_0147_regression.lua.
