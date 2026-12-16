<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · extra page OSRS Core Engine · fetched 2026-11-13 -->

# OSRS Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_movement.inc)
- [ocean/osrs/encounters/encounter_colosseum.h](ocean/osrs/encounters/encounter_colosseum.h)
- [ocean/osrs/encounters/encounter_nh_pvp.h](ocean/osrs/encounters/encounter_nh_pvp.h)
- [ocean/osrs/encounters/encounter_zulrah.h](ocean/osrs/encounters/encounter_zulrah.h)
- [ocean/osrs/osrs_collision.h](ocean/osrs/osrs_collision.h)
- [ocean/osrs/osrs_combat.h](ocean/osrs/osrs_combat.h)
- [ocean/osrs/osrs_encounter.h](ocean/osrs/osrs_encounter.h)
- [ocean/osrs/osrs_encounter_player.h](ocean/osrs/osrs_encounter_player.h)
- [ocean/osrs/osrs_pathfinding.h](ocean/osrs/osrs_pathfinding.h)
- [ocean/osrs/osrs_pvp_movement.h](ocean/osrs/osrs_pvp_movement.h)
- [ocean/osrs/osrs_terrain.h](ocean/osrs/osrs_terrain.h)
- [ocean/osrs/osrs_types.h](ocean/osrs/osrs_types.h)
- [ocean/osrs/osrs_visual_net.h](ocean/osrs/osrs_visual_net.h)
- [ocean/osrs/tests/test_osrs_inventory_actions.c](ocean/osrs/tests/test_osrs_inventory_actions.c)
- [ocean/osrs/tests/test_osrs_npc_movement.c](ocean/osrs/tests/test_osrs_npc_movement.c)
- [ocean/osrs/tests/test_osrs_player_step.c](ocean/osrs/tests/test_osrs_player_step.c)

</details>



## Purpose and Scope
The OSRS Core Engine provides the shared foundational systems for all Old School RuneScape (OSRS) environments within the PufferLib Ocean suite (`ocean/osrs/`). It implements tick-accurate simulation models, deterministic spatial pathfinding, collision maps, line-of-sight (LoS) calculations, combat math, inventory/equipment management, and entity state representations. These shared systems are consumed by specialized encounter environments such as the Inferno, Colosseum, Zulrah, and NH PvP.

---

## 1. Tick Model and Encounter Framework
The encounter framework revolves around the central `EncounterState` and `EncounterContext` abstractions defined in `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:25-28](). The engine operates on a strict 0.6-second tick model. Every tick processes agent commands, updates world entities, resolves movement and collisions, updates pending damage queues, and computes observation vectors and action masks.

Delayed damage and incoming hits are tracked via `EncounterPendingHit` structures managed inside an `EncounterPendingHitQueue` [ocean/osrs/osrs_encounter.h:63-83](). Hits are resolved when thrown using `encounter_pending_hit_resolved_at_throw`, which computes protection prayers and determines accuracy and frozen damage [ocean/osrs/osrs_encounter.h:85-105]().

```mermaid
graph TD
    A["EncounterTickInit"] --> B["osrs_encounter_player_step"]
    B --> C["encounter_pending_hit_queue_push"]
    C --> D["osrs_barrage_resolve"]
    D --> E["encounter_pending_hit_queue_earliest"]
    E --> F["EncounterStateUpdate"]
    
    sub: "Code Entities"
    A["osrs_encounter.h"]
    B["osrs_encounter_player.h"]
    C["encounter_pending_hit_queue_push"]
    D["osrs_barrage_resolve"]
    E["encounter_pending_hit_queue_earliest"]
```
*Sources: `ocean/osrs/osrs_encounter.h` [ocean/osrs/osrs_encounter.h:25-137]*, `ocean/osrs/osrs_encounter_player.h` [ocean/osrs/osrs_encounter_player.h:51-85]*

---

## 2. Collision and Pathfinding System
Spatial queries and movement rely on `CollisionMap` and `CollisionRegion` arrays (`ocean/osrs/osrs_collision.h`) [ocean/osrs/osrs_collision.h:38-52](). Regions are hashed spatially using bit shifts [ocean/osrs/osrs_collision.h:54-58](), and tile flags store directional walls, impenetrable barriers, and blocked states [ocean/osrs/osrs_collision.h:12-34]().

Line-of-sight and reachability checks are handled through `OsrsLosQuery` structures (`ocean/osrs/osrs_pathfinding.h`), which support open, blocker-based, tile-blocked, and flag-based query modes [ocean/osrs/osrs_pathfinding.h:65-117](). The `osrs_los_clear` function validates raycasts between entities based on these query configurations [ocean/osrs/osrs_pathfinding.h:150-214]().

```mermaid
graph TD
    H["SpatialQuery"] --> I["collision_get_flags"]
    I --> J["CollisionMap"]
    H --> K["osrs_los_clear"]
    K --> L["OsrsLosQuery"]
    H --> M["encounter_route_solve"]
    
    sub: "Code Entities"
    H["osrs_pathfinding.h"]
    I["collision_get_flags"]
    J["CollisionMap"]
    K["osrs_los_clear"]
    L["OsrsLosQuery"]
    M["encounter_route_solve"]
```
*Sources: `ocean/osrs/osrs_collision.h` [ocean/osrs/osrs_collision.h:38-129]*, `ocean/osrs/osrs_pathfinding.h` [ocean/osrs/osrs_pathfinding.h:65-214]*

---

## 3. Combat Math and Pending Hits
Combat calculations in `ocean/osrs/osrs_combat.h` implement official OSRS accuracy and max-hit formulas. The core hit probability is computed via `osrs_hit_chance`, mapping attack and defense rolls to a success probability between 0 and 1 [ocean/osrs/osrs_combat.h:13-18](). Specialized mechanics, such as the Twisted Bow accuracy and damage multipliers (`osrs_tbow_acc_mult`, `osrs_tbow_dmg_mult`), adjust multipliers based on target magic levels [ocean/osrs/osrs_combat.h:20-41]().

Area-of-effect spells like Ancient Magicks are resolved via `osrs_barrage_resolve`, which evaluates primary targets with optional double accuracy rolls and propagates splash damage and freeze timers to adjacent entities within a 1-tile Chebyshev radius [ocean/osrs/osrs_combat.h:145-192]().

*Sources: `ocean/osrs/osrs_combat.h` [ocean/osrs/osrs_combat.h:13-192]*

---

## 4. Player Commands and Inventory Actions
Player interactions enforce the strict OSRS rule of **one click per tick**, preventing simultaneous initiation of attacks and ground movement [ocean/osrs/osrs_encounter_player.h:23-28](). Player actions are encapsulated in `OsrsPlayerCommand` and evaluated through `osrs_encounter_player_step` [ocean/osrs/osrs_encounter_player.h:30-75]().

Inventory management handles equipment slot assignments, consumption of food and potions (such as restoring prayer points or tracking dose counts), and two-handed weapon constraints (`ocean/osrs/tests/test_osrs_inventory_actions.c`) [ocean/osrs/tests/test_osrs_inventory_actions.c:41-101]().

*Sources: `ocean/osrs/osrs_encounter_player.h` [ocean/osrs/osrs_encounter_player.h:23-137]*, `ocean/osrs/tests/test_osrs_inventory_actions.c` [ocean/osrs/tests/test_osrs_inventory_actions.c:41-150]*

---

