# Adventora 0.10.59-test

## Enchanting card read like a broken machine (Ria: "makes literally 0 sense")
- Notes and the "Materials to buy or gather" heading were numbered as steps. Cause: the card cut its tail at the heading, but the heading carries a colour code, so the cut never matched. The cut now allows the colour code, and note lines (spare-gear note, scan note, price-age note, "no enchant yet" note) are never numbered. Only real steps get numbers.
- "Enchant a spare piece of gear" no longer appears on crafts that are not enchants (oils, rods). Mixed Enchanting routes keep it.
- "Never destroy an upgrade" now reads "Never disenchant an upgrade".
- Tests: enchanting_0154 and steptext_0117 extended. Full suite on Lua 5.4 passes except two tests that need io.popen (not available in this test runner; they passed on 0.10.58).
- Not done: clickable item links in steps (Maple Seed etc.). Cards use plain text, which cannot hold links; needs a UI change, waiting on Ria's go-ahead.
