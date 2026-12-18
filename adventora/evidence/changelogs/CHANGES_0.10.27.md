# Adventora 0.10.27-test

Built on 0.10.26-test.

## Characters with Fishing catch their fish first
- `A.fishFirst` (FishingSpots.lua) runs inside `A.acquire`: when the character has Fishing and the fish is catchable at their skill, the material step reads "Fish N <fish> - <water> (<zone>)" with a waypoint, ahead of any vendor or Auction House buy. It applies to every recipe material, in Wildcrafter and Wayfarer alike, and costs nothing. The shopping summary lists these under "Fish".
- Water is chosen by level fit, closest to the player first. A skill-1 fish may come from an older zone when no water fits the level.
- `A.fishMinSkill` holds the lowest Fishing skill per fish (anything unlisted needs 100). Starter waters added for Redridge, Elwynn, the Barrens oasis; coordinates are approximate.

## Fishing spots fit skill as well as level
- `A.fishingSpots` drops any catch the Fishing skill cannot land and any water left with none. Fishing 11 no longer lists Sagefish or Darkshore Grouper.

## Cooking route
- Cooking (`A.goalProfessions`, extend the table for other fish professions) plans toward `A.professionGoal`: about twice the character level, at least 5 points, capped at the rank. The route search now looks as far as the goal (was 5 points while the header promised more).
- Steps read "Cook" instead of "Craft" for Cooking (`A.craftVerb`).
- The cash line is hidden when the gain is under 5 silver. Losses always show.

## Tests
- New: `fishing_first_0127`, `cooking_route_0127` (loop levels, factions, both play styles, Fishing skills). `remaining_work_021` expects "Cook".
- Not run in a live client.
