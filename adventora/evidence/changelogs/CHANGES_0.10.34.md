# Adventora 0.10.34-test

Built on 0.10.33-test.

## Board balance
- **Type first, then card.** Each board slot now picks an adventure type, then a card of that type. A type with many cards (Stock the satchel) no longer crowds out a type with few (Bounty).
- **Fun weights.** Types judged more fun come up a little more often: Fortune hunter 1.4, Delve, After Dark, Gear, two-birds Expedition and Fishing treasure 1.3, Bounty 1.25, Commission, Kitchen, Circuit, Menagerie, Artisan chain 1.2; plain profession routes, Scrap Heap, Quiet Sale, First chapter 1.0; Quest and Explore 0.9; Stock the satchel and Battleground 0.8. (`A.FUN_WEIGHT`.)
- **Bad-luck protection, saved per character.** Each day's board counts, for every type that was on offer, how many boards in a row it did not appear (`typeMisses` in the save, capped at 8). Each missed board adds 0.6 to the type's weight multiplier, so a type that keeps missing becomes likely; a pick resets it.
- **Bounties are near you.** A Bounty or hunt whose creature is in the character's own zone now counts as a local offer in the Fortune and Discovery slots (before only Stock the satchel did).

## Odds (share of board slots, simulated noon boards; before -> after)
| Type | 1-9 | 10-19 | 20-29 | 30-39 | 40-49 | 50-60 |
|---|---|---|---|---|---|---|
| Bounty | 8->8 | 12->20 | 6->15 | 0.9->18 | 9->26 | 0.9->16 |
| Stock the satchel / detour | 18->18 | 25->16 | 31->22 | 37->19 | 28->10 | 37->20 |
| Delve | 0->0 | 10->7 | 14->11 | 14->11 | 14->12 | 14->11 |
| Circuit | 2->3 | 6->7 | 9->10 | 9->10 | 11->11 | 9->10 |
| Explore | 20->22 | 10->12 | 6->9 | 6->9 | 7->10 | 6->9 |
| Menagerie | 4->5 | 5->6 | 8->9 | 8->9 | 6->7 | 8->9 |
| Profession | 11->11 | 14->13 | 16->14 | 16->14 | 16->14 | 14->13 |
| Scrap Heap | 11->11 | 8->10 | 7->9 | 7->9 | 7->9 | 8->10 |
| Battleground | 0->0 | 1->1.5 | 2->2.3 | 1.4->2.3 | 2.2->2.5 | 1.3->2.3 |

## Tests
`board_balance_0134` (weights, pity cap and reset, near bounties, a 300-board run where every offered type shows at least 10 times). Suite passes on Lua 5.1 and 5.4.
