# Adventora 0.10.40-test

Card and Economy cleanup from Ria's 0.10.38 screenshots.

- Buttons: one layout for every card. The left row (Waypoint, Accept/Track, Reroll, Abandon) runs left to right with real widths and a fixed gap; the right row ("..." then Details) runs right to left. Abandon no longer clips Track adventure on any card.
- "..." menu: shown only when it holds Details with real information, or Abandon/Dismiss.
- Details: one rule for every card type. A card gets Details only if the expanded view has real information beyond the card. Mechanics sentences ("Actual loot still counts.", "Net bag gain counts toward completion.") never open it.
- Reroll arrow: stays hoverable when dim; the tooltip says "No rerolls left today. A new board brings them back." (or why else it is dim). Clicking a dim arrow does nothing.
- Auction House: "Adventora: Scan" button docked in the Auction House title bar, shown only while the window is open, shown even when Auctionator is installed. It starts the same full scan as Economy > Scan market from the player's own click; no protected calls.
- Economy tab: the Market snapshot card (also on Professions) and the Adventurer's Economy card replayed while the Auction House is open are gone. With the Auction House closed, the Steady/Easy/Jackpot and loot chips still live on that card.
- Old saved cards: why they survived: the board is saved per day and was never re-checked, so a card made by an older build stayed until the next day. Now, whenever the board loads, an unaccepted card that breaks today's rules (grey creature, goal above the level cap, creature that cannot be looted, vendor item) is replaced in its slot without spending a reroll, or dropped when nothing fits. Accepted cards and cards with progress stay; abandon them yourself.
- Tests: tests/ui_cleanup_0140_regression.lua, tests/details_all_types_0140_regression.lua; provider_regression follows the new Details function.
