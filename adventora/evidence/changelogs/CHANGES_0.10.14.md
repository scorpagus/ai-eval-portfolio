# Adventora v0.10.14-test

Built on 0.10.13-test. Visual polish only; no feature removed. Offline only, never run in the game client. All edits are in Core.lua unless noted. Nothing visual could be previewed offline.

New shared helpers (one palette, defined next to `button()`): `A.style`, `A.green`, `A.qualityColor`, `A.itemQuality`, `A.styleButton`, `A.styleTab`, `A.setIconBorder`. Style helpers are wrapped in pcall so a missing widget part can never break a page.

1. Color by meaning: card body text is soft grey (`r.body:SetTextColor` in `card`), titles keep the existing gold, upgrade gains on gear cards are green (`showGear` and the Market buy loop wrap `A.gearShortGain` in `A.green`; the function itself is unchanged).
2. Spacing: gap between cards 6 -> 10 (`local gap=` in `card`), and more room under card titles (`A.pageCardBodyTop`).
3. Buttons: card buttons 150 -> 132 wide, 144 step. The main action is gold-lettered and bright (Accept adventure, or the first button when there is none); the others are muted with grey lettering (`A.styleButton`, called in `card`). Button art is still the stock red template, not replaced.
4. Icon borders: a ring in the item's quality color (green, blue, purple, orange) behind the icon when the card has an item and its quality is known; none for common items (`A.setIconBorder`, `A.itemQuality`).
5. Active tab: gold underline and brighter lettering (`A.styleTab`, called where tabs are created and in `A.selectPage`).
6. Coin colors: `money()` already used WoW gold/silver/copper colors everywhere, so no change.
- Click hint: the Gear header card now says "Click any card to see the actual stat changes" (it used to refer to the removed Details button). One hint, not one per card.

Tests: new `tests/polish_0114_regression.lua` (palette, quality colors, button/tab/border helpers, spacing). Not checkable offline: how the colors, spacing, border ring, tab underline and button lettering actually look in the client.
