# v0.10.42-test
- Details: single rule A.cardDetailsFor; gear cards show "Replaces: <item>" plus stat differences; mechanics, profile, score and source lines stripped.
- Profession cards: all steps numbered, gold "Objective: reach skill N" above the bar, Materials heading, bars fill from 0.
- Tailoring/any route: A.routeScale trims steps to the goal (no 448-silk overshoot); looped tests.
- Text: no pipes/coin icons in cards (A.noPipes), "Estimated" labels, header "N more in progress", duplicate fishing titles, Chronicle/Merchant wording.
- Blocked actions: removed C_Map.OpenWorldMap (restricted); secret-value guards on PARTY_KILL/UNIT_SPELLCAST_SUCCEEDED; chat sends skipped under lockdown; tests/blocked_guard_0142_regression.lua scans all files against Forever's restricted list.
- Tests: cards_text_0142 (writes a text render with RENDER_OUT), details_all_types_0140, blocked_guard_0142.
- Forever-added dungeons/bosses (e.g. City of Dalaran) are valid; never renamed. Boss/loot coverage still pending.
