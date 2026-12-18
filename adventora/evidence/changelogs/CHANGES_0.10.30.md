# Adventora 0.10.30-test

Built on 0.10.29-test. New code lives in `NewAdventures.lua` (Core.lua is at a Lua 5.1 limit, so it only gets small hooks).

## Eight new adventure types
Each one appears on the daily board only where its data exists for the character's level, faction, class and professions, finishes from a game event or a 3-second check with no button press, and shows a banner with the XP and a sound when it completes (this banner now also shows for every older adventure type). All card text is flavour; none of it hedges and none of it shows sample sizes.

| Type | What you do | Offered when | Finishes on |
|---|---|---|---|
| The Delve | Defeat any 2 bosses of a dungeon, in any order, or its deepest boss | Level 10+, not Collector style, dungeon level range fits, 3+ bosses known | Boss kill inside that dungeon (`PARTY_KILL` / `UNIT_DIED`, instance name matched) |
| The Delve (upgrade) | Defeat the boss that holds a big armor upgrade for your slot (+8% or more by Adventora's own weights) | Comes only as a reroll | Boss kill |
| The Commission | Craft 3 of an item that sells for more than its materials | You have the profession, know the recipe, and your skill is below the recipe's green range | `UNIT_SPELLCAST_SUCCEEDED` of the recipe spell, counted per cast |
| The Menagerie | One each of three creature kinds (wolf, spider, boar, gnoll, ...) in your zone | Three kinds with level-fit creatures in the zone, creatures give XP | Kill of a creature of that kind in that zone that still gives XP at your level |
| The Wayfarer's Circuit | Visit three camps in order in your zone; XP grows with the walking distance | Three camps 0.08 map units apart in your zone | Arrival check (same as Scout), one stop at a time, the waypoint moves to the next stop |
| After Dark | Reach a camp between dusk and dawn | Server time 17:00 to 05:00 | Arrival while it is night (20:00 to 06:00) |
| The Scrap Heap | Disenchant 3 greens you will never wear, or smelt 3-5 times | Enchanting plus 3 green pieces that are not upgrades and that your skill can break down; or Mining plus ore for a smelt you know | `UNIT_SPELLCAST_SUCCEEDED` of Disenchant or the smelting spell |
| The Camp Kitchen | Catch a fish, cook it, eat it (three steps shown on the card) | Fishing and Cooking, a fish your Fishing skill lands, a dish you know that uses it and your Cooking skill fits | Fish in loot or bags, the cooking spell, then the dish leaving the bags outside a merchant window (or a Well Fed buff) |
| The Quiet Sale | Sell junk to a merchant, then buy something you can use: class reagent, hunter ammo for the equipped weapon, a drink (mana classes) or food that fits your level | Junk in your bags pays for it, vendor stock is uncapped (existing rule) | Money gained at a merchant window, then the item count rises |

## Not built, and why
- **The Named One**: the bundled rare data has 14 rares and no respawn time anywhere, and no usable respawn source exists in the data we are allowed to ship. I did not invent a whitelist. It can return as a card that learns respawn from your own kills.
- **The Windrider's Welcome**: no flight master locations are bundled, so the card could not name where to go or know that a flight path is undiscovered. The detection itself would work (`TAXIMAP_OPENED`). Building it needs the flight master positions from ForeverDB's NPC records, which needs a one-time extraction from your ForeverDB folder.
- Not in this batch by Ria's choice: The Standing, Set Chase, Master's Seal, Quest Circuit and Courier's Dash.

## Hooks in Core.lua (small, for the dev AI)
`A.adventureSlot` honours `m.slot`; `candidates()` appends `A.newAdventures`; `progress()` calls `A.ntProgress`; `claim()` calls `A.ntToast`; the 3 s scout ticker calls `A.ntTick`; `choose()` skips `rerollOnly` cards unless it is a reroll; `compactText`/`extraDetails`/card category read `m.summary`, `m.detailText`, `m.category`, `m.iconName`; `A.ntHooks` exports `make`, `claim`, `db`, `price` and friends. The helper frame registers `PARTY_KILL`, `COMBAT_LOG_EVENT_UNFILTERED`, `UNIT_SPELLCAST_SUCCEEDED`, `CHAT_MSG_LOOT`, `MERCHANT_SHOW`, `MERCHANT_CLOSED`, `PLAYER_MONEY`, `BAG_UPDATE_DELAYED`, `UNIT_AURA`; never `PLAYER_LOGIN`.
Weekly Grand Circuit stages count the new kinds.

## Tests
- `new_adventures_0130`: every level 1-60, both factions, nine classes, four profession loadouts (none, low, mid, capped) and day and night: about 9,900 cards checked for structure, XP, slot, progress, skill range, profession presence, no hedging words, no duplicate keys; preferences and Collector style; then every type driven from its event to completion (wrong unit, wrong zone, wrong dungeon, repeat kills, selling versus buying, upgrades, missing profession).
- `new_adventures_core_0130`: Core wiring in the full manifest (board generation, drawing, completion XP, toast, reroll-only cards).
- Not run in a live client.

## Check in the live game
1. The XP banner and sound on any completion (positions and look are untested).
2. Kills register: the addon listens to the `PARTY_KILL` event (Core already used it) and to the combat log. If Menagerie or Delve do not tick, tell me which client event fires.
3. Night hours use server time (`GetGameTime`): confirm the in-game lighting matches 20:00 to 06:00.
4. Disenchant skill rule is a guess of the Classic table (item level minus 20, times 5, plus 5 spare points); if a card asks for a green you cannot break down, tell me.
5. Reagent item IDs for the Quiet Sale come from memory of the Classic list and are only used when the vendor data lists them; bags and tooltips untested.
6. Disenchant spell ID 13262 and the Cooking eat detection (bag count drop or Well Fed).
