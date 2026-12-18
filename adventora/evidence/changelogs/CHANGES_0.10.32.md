# Adventora 0.10.32-test

Built on 0.10.31-test.

## The Quiet Sale: only real upgrades
- **Bags:** a bag is offered only when it has more slots than the smallest bag (or empty bag slot) it would replace, and it is the biggest such bag a merchant always stocks (cheapest on a tie). The slot count is read from the item's tooltip; a bag whose size cannot be read is not offered.
- **Ammunition:** only ammunition for the equipped bow, crossbow or gun, usable at the character's level, that does more damage per second than the best of that kind the character carries or has equipped. Equal damage counts only when the character holds fewer than 100. The damage is read from the item's tooltip; ammunition whose damage cannot be read is not offered.
- Both are rules on the whole kind of item, not on single items.

## Tests
- `new_adventures_0130` loops 9 classes x levels 5-60 x six bag sets x three carried-ammo states x both ammunition kinds x both factions, asserting every offered bag is larger than the smallest carried and every offered ammunition beats what is carried.
