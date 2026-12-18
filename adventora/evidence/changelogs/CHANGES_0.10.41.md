# Adventora 0.10.41-test

Fixes the "blocked from an action only available to the Blizzard UI" popup on login.

- NewAdventures.lua no longer registers COMBAT_LOG_EVENT_UNFILTERED, which Forever restricts. A taint log (found by Codex) pointed at that registration loop. Kills still count through PARTY_KILL.
- Only creatures that die without you or your party killing them are no longer seen. They never counted for the adventures anyway.
- Test updated: the combat log event must not be registered.
