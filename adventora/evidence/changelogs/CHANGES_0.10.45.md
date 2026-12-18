# v0.10.45-test
- Gather-only: A.creatureDropExcluded now covers ore/stone ids (A.gatheredOre) besides herbs, recipes, quest items; reagentSources, observedMaterialLead, bestSelfFarm and the farm-row builder skip them; Wildcrafter without the skill buys at AH.
- Elixir of Ogre's Strength recipe: warcraft.wiki.gg says world drop (no creature); the economy row builder was not filtered, now is.
- A.profitBreakdown sentence on profession cards (sale, gold spent, left, value of farmed materials).
- A.trackerStep: tracker shows the numbered step the waypoint cursor points at.
- AH scan button: UIParent child, HIGH strata, anchored to the window, retry up to 12 x 0.25s until the window exists, OnShow/OnHide hooks.
- A.blankLines: blank lines get a space so the game's measured height counts them (cause of button/text overlap on farm detail cards).
- A.gearCategory: any dungeon source is DUNGEON PRIZE (previously only with priorBuild, and special effect overrode it).
- noPipes collapses "· ·".
- Tests: cards_text_0142 sections 14-19, render_0144 overlap check, ui_cleanup_0140 late AH window.
