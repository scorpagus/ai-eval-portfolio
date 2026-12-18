# Adventora 0.10.38-test

Built on 0.10.37-test (route logic unchanged; Codex's work merged only where it added something missing).

## From the Codex trainer review
- **Trainers:** 17 added to `FishingGuide.lua` (Lee Brown, Paxton Ganter, Androl Oakhand, Brannock, Donald Rabonne, Harold Riggs, Matthew Hooper, Warg Deepwater, Uthan Stillwater, Lau'Tiki, Clyde Kellen, Kil'Hiwana, Lui'Mala and the neutral Myizz Luckycatch, Fenn Fairweather, Baelann Swiftcurrent, Krix). Neutral trainers serve both factions; the nearest trainer for your faction wins. Zephras Isle (map 2521) and Riverglades (2548) ids come from Codex and are not checked in a live client.
- **Water leads:** Menethil Harbor, Southshore, Tidefury Cove, Verdantis River, Steamwheedle Port, Westfall coast, Darkshore coast and the Redridge river are shown in Explore fishing as search areas, only for characters whose Fishing meets the zone's base +10. They are not pool spawns and no catches are claimed.
- **Not taken from Codex:** its older route logic and the comfort re-ranking; Bay of Storms (needs lures/bonus skill) stays out.

## Fixed
- **Explore fishing visibility:** the list showed only five cards, so low-value leads could never appear. It now shows the best five catch spots plus up to three water leads (`A.fishDisplaySpots`).
- **Barrens waters:** Lushwater Oasis was pinned at 59,40; it is at 46.7, 38.9. Stagnant Oasis (55.6, 42.7) and Ratchet coast (62.7, 38.7) added, with their catch lists (foreverfishing.co Barrens page; icy-veins describes Lushwater).
- Feralas Ahi point moved to 63.5, 53.6 (goldgoblin and the Nat Pagle screenshots agree).

## Tests
`fishing_guide_0137` now also checks trainer choice by faction and neutral trainers over 14 maps, display caps and lead visibility, lead skill and faction fit, and the Barrens pins. `fishing_0110` and `fishing_0121` no longer assume every shown spot has catches.

## Provenance and rights
Trainer, landmark and Barrens positions are numeric facts from owner-supplied guides (goldgoblin, gamingcy, method.gg, icy-veins, foreverfishing.co, outof.games, warcrafttavern); no maps or prose are copied and those sites do not license their content for copying. Unresolved: QuestieDB historic contributor rights (the Dustwallow and Azshara pool pins in `-test`; the same caveat covers the bundled world and gather catalogs in both builds). The `-release-preview` omits only the pool-pin file.
