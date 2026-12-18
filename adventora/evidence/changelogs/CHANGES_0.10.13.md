# Adventora v0.10.13-test

Built on 0.10.12-test. Six redundancy cuts, no feature removed. Offline only, never run in the game client. All edits are in Core.lua unless noted.

1. Gear cards (dungeon prize, quest, outdoor, market, wild find): the separate Details/Less button is gone. Click the card to show or hide the stat changes. Waypoint / Entrance waypoint and Accept adventure stay. `showGear` and the Market buy loop in the Gear page render; new `toggleDetails`, `clickToToggle`, exposed as `A.toggleGearDetails(key)`.
2. One gain wording: `A.gearShortGain` gives "+43% upgrade", or plain "Upgrade" when the slot's current score is zero (no percentage exists). `A.gearGainText` fallbacks use the same style. The Swap score before/after text in Details is unchanged.
3. Market buy cards: one price line, "Auction price 8s · seen today" (or "seen yesterday", "seen N days ago"). The "estimated" and "Price seen" lines are merged.
4. Header (`A.boardHeader`): the "500 to next title" text is removed; the progress bar already shows "0 / 500 to Explorer". "Highest title" still shows at max rank.
5. Footer buttons: Reload data is now "Reload" (tooltip unchanged), Notepad is "Notes", Help is "?" with a Help tooltip, Settings and Tracker are narrower. Same functions. Frame setup near `local refreshButton=button(frame,'Reload'`.
6. The "Market buy" and "Wild find" labels above cards are hidden (those two categories use the compact card layout, `local compact=` in `card`). Dungeon prize, Quest reward, Outdoor upgrade and Special effect labels stay because they say something.

Tests: new `tests/declutter_0113_regression.lua`; updated `market_hidden_realm_017` and `rank_titles_030` for the new wording.
