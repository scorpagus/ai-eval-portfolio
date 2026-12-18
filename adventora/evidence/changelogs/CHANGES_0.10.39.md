# Adventora 0.10.39-test

Fix for "Adventora has been blocked from an action only available to the Blizzard UI".

- The addon no longer calls ShowUIPanel(WorldMapFrame) or WorldMapFrame:SetMapID. Those taint Blizzard's secure panel layout. The map now opens only through Blizzard's own ToggleWorldMap, never during combat.
- The TomTom waypoint path no longer touches the map frame at all.
- If the client blocks an Adventora action anyway, the addon records which function and prints it. Type /adv blocked to list them.
