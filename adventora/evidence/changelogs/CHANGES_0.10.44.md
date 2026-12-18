# v0.10.44-test
- Money: Core money() and A.noPipes (A.coinIcons) emit the gold/silver/copper icon textures; letter amounts (12s, 3g) are converted on every card. Chat share lines to other players stay letters.
- NPC zones: Buy/Train steps keep (Zone) even in the player's own zone.
- Tests: tests/render_0144_regression.lua renders 5 characters x all tabs plus guide-format step fixtures in 5 cities (inside/outside), fails on letter coins and on NPC steps without zone. Updated economy_0110, standalone_loot_028, cards_text_0142 for icons.
- handoff: ui-render-0.10.44-characters.txt, test-summary-0.10.44.txt.
