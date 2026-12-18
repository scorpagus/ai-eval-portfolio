# Adventora 0.10.22-test

Built on 0.10.21-test. One change: the login popup that lists optional helpers.

## Integrations popup (Integrations.lua)
- New layout: a gold title ("Adventora found 7 helpers"), a grey line under it ("Optional addons found on this account. None of them is required."), one row per helper (name in gold, one short grey line under it, and a dim line only where Adventora switched its own feature off), thin dividers above the list and above the buttons, and OK (gold, primary) and Options (muted) on the bottom right.
- The frame height is computed from the rows (`A.integrationsPopupHeight`), so nothing can run into the buttons. Each row is a fixed height; texts are one line (width-limited, at most 58 characters, enforced by the test).
- Wording: "Quest-giver, trainer and vendor locations." "Up-to-date creature, spawn and loot data." "Item names and levels." and so on. The replaced features read "Adventora's own market scan is off." and "Adventora's compass is off." The styling reuses `A.style.gold` and `A.styleButton`.
- Unchanged: the popup shows once per set of helpers found (`AdventoraDB.integrationsSeen`), lists only what was found, and the switches in Options > Integrations.
- Layout data is separate from the widgets: `A.integrationsPopupLayout`, `A.integrationsPopupRows`, `A.integrationsPopupTitle`, `A.integrationsPopupHeight`, `A.integrationsShowPopup`.

## Tests
`integrations_0121` now also checks the layout numbers, the height, row positions, the wording (short, no "install", no "Fresh ... records") and that eight helpers still fit. Other results are the same as 0.10.21: the same 8 older tests fail, and `gear_batches` on Lua 5.1 only.

## Not checked offline
How the popup looks in the game (the offline mock has no real fonts or textures).
