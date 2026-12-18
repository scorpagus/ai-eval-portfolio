# Adventora 0.10.16-test

Built on 0.10.15-test. Gear tab cleanup.

## Changes
- **Core.lua**
  - Removed the "Outdoor coverage" and "Quest coverage" filler cards from every Gear view (All, Crafted, Dungeon, and the rest). The real "No matches in this view" message stays and appears only when a filtered view is empty.
  - The "Some results may be missing" card now reads "Search incomplete / Some sources did not finish loading." and keeps its Retry button.
  - Filter row: now Source, Slot and Spec only. New `A.gearSpecButtonLabel` drops any "Adventora" prefix and the "(role)" suffix when the label would be longer than 24 characters. Button text is clipped to the button width, so words can no longer spill out.
  - "Recheck market" button removed. Gear prices now refresh by themselves: opening the Auction House marks the market for re-check, and the Gear page re-prices when the Auction House closes. A finished scan still triggers the same refresh as before.
  - The one-line hint "Prices refresh when you open the auction house." appears only when prices are missing or the market search was partial. It replaces the old "Visit an auctioneer, then open Economy..." and "Recheck market" texts. The "Price help" tooltip text was updated to match.
- **tests**: new `gear_0116_regression.lua`; `journal_design_020_regression.lua` now expects 3 filter buttons.
- Version 0.10.16-test in both TOCs, README and Core.lua.

## Not checked offline
Button text fit and the AH-close refresh need a live client. Tests cover the label rule and the event wiring only.
