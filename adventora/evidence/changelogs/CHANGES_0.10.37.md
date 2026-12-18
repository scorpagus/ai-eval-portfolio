# Adventora 0.10.37-test

Built on 0.10.36-test.

## Capital-city water now stops at skill 150
Ria read the sources together and concluded capital-city fishing stops at 150. The written guides agree (Wowhead Forever, misti.services, classicwowforever, timesaver: capitals for 75-150; fishing trainers listed only to 150); only one guide (bytetavern) says 75-300 works in Orgrimmar or Stormwind, and the video transcript is auto-generated.
- Easy water by skill: starters 1-149, capital cities 75-149, Redridge / Hillsbrad / Wetlands (Alliance) or Ashenvale (Horde) 150-224, Booty Bay or Dustwallow Marsh (Nat Pagle's cove) 225-300. These are the zones where catches stop escaping at 150 and 225 (zone base + 95).
- City water is still allowed at any character level from 75 to 149. Rank unlocks are unchanged.
- Test `fishing_guide_0137` (replaces 0136): both factions x levels 1-60 x Fishing 1-300, no city water from 150, Stranglethorn or Dustwallow from 225.
- Builds: `-test` keeps Data/ForeverFishWaters.lua; `-release-preview` leaves it out (Questie licence).
