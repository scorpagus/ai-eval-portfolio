# Adventora 0.10.33-test

Built on 0.10.32-test. Result of the all-types audit (report: handoff/Adventora_audit_v0.10.32.md).

## Fixed
- **Bounty goal cap was ten times too low.** 0.10.29 meant "about 2g at level 28" but the formula produced 20s (2000 copper). The cap is now level squared times 25 copper, rounded to the silver: 25s at level 10, about 2g at 28, 9g at 60. A 20s-per-kill creature now gives a goal near 2g (about 10 kills) instead of 20s (1 kill).
- **Fishing routes follow level and skill.** The "Gain N Fishing skill" card used a fixed list: every Alliance character from 20 to 60 got the Loch Modan shore, every Horde character the Orgrimmar pond. It now takes the water from the fishing-spot list that fits the level and skill and is nearest the player (for example Lakeshire at 20, Booty Bay at 36). The fixed list stays as the last resort.
- **"Complete any quest in <zone>" card** no longer says "Optional" or "No specific eligible quest is indexed".

## Added
- `A.boardCandidates`, `A.boardChoose` exports (audit hooks, no behaviour change).
- Test `board_audit_0133`; `bounty_level_0129` updated to the corrected cap.

## Not changed (needs Ria's decision, see the report)
Fortune slot balance, fishing water above level 50, Jackpot/Gear/Recipe odds that could not be simulated without live item data.
