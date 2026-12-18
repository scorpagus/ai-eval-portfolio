# Adventora 0.10.31-test

Built on 0.10.30-test.

## The Scrap Heap: disenchanting
- The guessed Enchanting skill table is gone. In this client an Enchanter can disenchant any item whatever its level or their skill, so the card needs only the Enchanting profession and three green pieces the character will not wear (never an upgrade for the slot). The bundled data has no skill-by-item-level table, so nothing in it contradicts this.

## The Quiet Sale: only verified items
- Every class reagent is checked at run time against the bundled item names (ItemDB) and the bundled merchant data (Efficient Games vendor list); an id whose name or merchant does not match is dropped. Blinding Powder had no match and was removed.
- Reagents by class (first level they are offered, uncapped merchant stock, same faction):
  - Rogue: Flash Powder (22)
  - Mage: Rune of Teleportation (20), Rune of Portals (40), Arcane Powder (56)
  - Druid: Maple Seed (20), Stranglethorn Seed (30), Ashwood Seed (40), Hornbeam Seed (50), Ironwood Seed (60); only the highest rank the character can use
  - Shaman: Ankh (30)
  - Paladin: Symbol of Divinity (30), Symbol of Kings (52)
  - Priest: Holy Candle (48), Sacred Candle (54); only the highest rank
  - Warrior, Hunter, Warlock: no merchant reagent
- Also offered, found from the merchant list by item class at run time (no remembered ids): hunter ammunition that matches the equipped bow, crossbow or gun and the level; a drink for mana classes; food that fits the level; and the cheapest bag a merchant always stocks when a bag slot is empty.
- The level at which each reagent matters comes from the class spell it feeds, not from the bundled data.

## Tests
- `new_adventures_0130` now loops every class at levels 1-60 over the reagent ladder, checks each id's bundled name and merchant, and checks bags, ammo, drinks and food for every class, level, faction, free-slot state and ranged weapon.
