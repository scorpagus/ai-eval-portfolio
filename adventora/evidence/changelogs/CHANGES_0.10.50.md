# Adventora 0.10.50-test

## Gear: why the Market list is empty
- The Market list only offers items you can equip now (required level <= your level) and can pay for. The budget is capped by the gold you hold: min(cash, your Economy setting). A 9g setting with 3g 11s in the bags is a 3g 11s budget, so Thunderwood (8g 99s) was correctly left out, and Lesser Mystic Wand (level 26) and Wand of Eventide (level 27) are above level 22-25 characters.
- The empty card said only "Try All sources or All slots". It now lists up to 3 skipped upgrades for the chosen slot, e.g. "Thunderwood (+9.6%) costs 8g 99s, above your 3g 11s budget." / "Wand of Eventide (+7.3%) needs level 27." (A.noteNearMiss collects them while scanning, at most 60 checks; A.nearMissLines draws them.)

## Cards clipped until you resize
- The game reports a text's height from the previous layout until it has drawn once, so cards were measured too short on the first draw and their buttons covered the last line. Resizing drew a second time, which fixed it. A.queueRelayout now draws the page once more 0.05s after every draw (once, never a loop, skipped when the journal is hidden). Not proven in a live client: the cause is inferred from "resize fixes it".

## Low-value farms
- Scalding Elemental paid 46c per kill at level 28-29. From enemy level 20 on, a farm paying under 2 copper per enemy level per kill is no longer offered whenever at least 3 better farms exist.

## Files changed
Core.lua, README.txt, tests/gear_latency_019_regression.lua (over-budget scan now inspects up to 40 skipped items after the main pass), new tests/gear_nearmiss_0150_regression.lua and tests/relayout_0150_regression.lua.
