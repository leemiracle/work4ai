<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · extra page Zulrah and PvP Encounters · fetched 2026-11-13 -->

# Zulrah and PvP Encounters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/encounter_nh_pvp.h](ocean/osrs/encounters/encounter_nh_pvp.h)
- [ocean/osrs/encounters/encounter_zulrah.h](ocean/osrs/encounters/encounter_zulrah.h)
- [ocean/osrs/osrs_encounter_player.h](ocean/osrs/osrs_encounter_player.h)
- [ocean/osrs/osrs_pathfinding.h](ocean/osrs/osrs_pathfinding.h)
- [ocean/osrs/osrs_pvp_actions.h](ocean/osrs/osrs_pvp_actions.h)
- [ocean/osrs/osrs_pvp_api.h](ocean/osrs/osrs_pvp_api.h)
- [ocean/osrs/osrs_pvp_movement.h](ocean/osrs/osrs_pvp_movement.h)
- [ocean/osrs/osrs_pvp_observations.h](ocean/osrs/osrs_pvp_observations.h)
- [ocean/osrs/tests/test_osrs_pvp_pending_hits.c](ocean/osrs/tests/test_osrs_pvp_pending_hits.c)
- [ocean/osrs/tests/test_zulrah_hit_delay.c](ocean/osrs/tests/test_zulrah_hit_delay.c)
- [ocean/osrs_colosseum/osrs_colosseum.c](ocean/osrs_colosseum/osrs_colosseum.c)
- [ocean/osrs_pvp/osrs_pvp.c](ocean/osrs_pvp/osrs_pvp.c)
- [ocean/osrs_zulrah/osrs_zulrah.c](ocean/osrs_zulrah/osrs_zulrah.c)

</details>



This page details the implementation of two distinct Old School RuneScape (OSRS) encounters within the PufferLib Ocean environment suite: Zulrah and the NH PvP encounter. It covers the simulation of Zulrah's rotation mechanics and the complex player-versus-player (PvP) dynamics, including movement, actions, observations, and pending-hit timing. It also describes their standalone environment wrappers.

## Zulrah Rotation Simulation

The Zulrah encounter simulates the boss fight against Zulrah, a serpentine boss with distinct attack styles and rotation phases. The environment is defined in [ocean/osrs/encounters/encounter_zulrah.h]().

### Zulrah State and Context

The `ZulrahState` struct holds the dynamic state of the Zulrah encounter, including the player's status, Zulrah's current form, position, and health, as well as active clouds and snakelings. The `ZulrahContext` struct provides static information about the arena, such as the `CollisionMap` and `EncounterArenaTopology` [ocean/osrs/encounters/encounter_zulrah.h:32-38]().

```c
typedef struct {
    const CollisionMap* collision_map;
    const EncounterArenaTopology* route_topology;
    OsrsActorRouteCache player_route_cache;
    int world_offset_x;
    int world_offset_y;
} ZulrahContext;
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:32-38]()

### Zulrah Forms and Positions

Zulrah can take on three forms: Green, Red, and Blue, each with different attack styles [ocean/osrs/encounters/encounter_zulrah.h:142-146](). It also moves between four fixed positions in the arena: North, South, East, and West [ocean/osrs/encounters/encounter_zulrah.h:39-50]().

```c
typedef enum {
    ZUL_FORM_GREEN = 0,
    ZUL_FORM_RED,
    ZUL_FORM_BLUE,
} ZulrahForm;

static const int ZUL_FORM_MONSTER_IDX[] = {
    [ZUL_FORM_GREEN] = MON_ZULRAH_GREEN,
    [ZUL_FORM_RED]   = MON_ZULRAH_RED,
    [ZUL_FORM_BLUE]  = MON_ZULRAH_BLUE,
};
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:142-146]()
- [ocean/osrs/encounters/encounter_zulrah.h:39-50]()

### Rotation Phases and Actions

The core of the Zulrah simulation is its rotation, which is a sequence of `ZulRotationPhase` structs. Each phase defines Zulrah's position, form, recommended player standing location, stall ticks, and a series of actions (`ZulAction`) [ocean/osrs/encounters/encounter_zulrah.h:174-181](). Actions can include ranged attacks, magic attacks, melee attacks, Jad-style attacks, cloud spawns, and snakeling spawns [ocean/osrs/encounters/encounter_zulrah.h:155-165](). There are four predefined rotations (`ZUL_ROT1` through `ZUL_ROT4`) that Zulrah follows [ocean/osrs/encounters/encounter_zulrah.h:226-228]().

```c
typedef enum {
    ZA_END = 0,
    ZA_RANGED,
    ZA_MAGIC_RANGED,
    ZA_MELEE,
    ZA_JAD_RM,
    ZA_JAD_MR,
    ZA_CLOUDS,
    ZA_SNAKELINGS,
    ZA_SNAKECLOUD_ALT,
    ZA_CLOUDSNAKE_ALT,
} ZulActionType;

typedef struct {
    uint8_t type;
    uint8_t count;
} ZulAction;

typedef struct {
    uint8_t position;
    uint8_t form;
    uint8_t stand;
    uint8_t stall;
    uint8_t phase_ticks;
    ZulAction actions[ZUL_MAX_PHASE_ACTIONS];
} ZulRotationPhase;
```
Sources:
- [ocean/osrs/encounters/encounter_zulrah.h:174-181]()
- [ocean/osrs/encounters/encounter_zulrah.h:155-165]()
- [ocean/osrs/encounters/encounter_zulrah.h:226-228]()

### Observation and Action Space

The Zulrah environment provides a detailed observation space (`ZUL_NUM_OBS`) and action space (`ZUL_NUM_ACTION_HEADS`, `ZUL_ACTION_MASK_SIZE`) for the agent. These include shared OSRS observations, as well as Zulrah-specific information like its current form, position, and the state of clouds and snakelings [ocean/osrs/encounters/encounter_zulrah.h:115-140]().

### Standalone Environment Wrapper

The `osrs_zulrah.c` file provides a standalone wrapper for the Zulrah encounter, enabling it to be run as a visual simulation. It defines `OSRS_VISUAL_DEFAULT_ENCOUNTER` as "zulrah" and `OSRS_VISUAL_WINDOW_TITLE` as "OSRS Zulrah Simulator" [ocean/osrs_zulrah/osrs_zulrah.c:1-4]().

## NH PvP Encounter

The NH (No-Honor) PvP encounter simulates a player-versus-player combat scenario in a wilderness setting. This environment focuses on complex interactions between two agents, including movement, combat, and item usage. The environment is defined in [ocean/osrs/encounters/encounter_nh_pvp.h]().

### PvP State and Context

The `NhPvpState` struct encapsulates the entire OSRS environment (`OsrsEnv`) for the PvP encounter [ocean/osrs/encounters/encounter_nh_pvp.h:15-17](). The `NhPvpContext` struct holds static information like the `CollisionMap` and `EncounterArenaTopology` for pathfinding [ocean/osrs/encounters/encounter_nh_pvp.h:20-23]().

```c
typedef struct {
    OsrsEnv env;
} NhPvpState;

typedef struct {
    const CollisionMap* collision_map;
    const EncounterArenaTopology* route_topology;
    OsrsActorRouteCache player_route_cache[NUM_AGENTS];
} NhPvpContext;
```
Sources:
- [ocean/osrs/encounters/encounter_nh_pvp.h:15-17]()
- [ocean/osrs/encounters/encounter_nh_pvp.h:20-23]()

### PvP Movement

PvP movement is crucial and involves pathfinding within the wilderness arena. The `pvp_topology_destination_selectable` function checks if a tile is within the wilderness and is walkable according to the `EncounterArenaTopology` [ocean/osrs/osrs_pvp_movement.h:10-27](). The `select_closest_candidate_tile` and `select_closest_adjacent_tile` functions help agents find optimal movement targets [ocean/osrs/osrs_pvp_movement.h:29-89]().

A `PvpRouteTopologyOwner` caches local move routes to optimize pathfinding for common movement actions [ocean/osrs/osrs_pvp_movement.h:92-98](). This cache is built by `pvp_local_move_routes_build` [ocean/osrs/osrs_pvp_movement.h:118-159]() and looked up by `pvp_local_move_route_lookup` [ocean/osrs/osrs_pvp_movement.h:161-188]().

#### Diagram: PvP Movement Data Flow

```mermaid
graph TD
    A[Player Action] --> B{Is Move Action?};
    B -- Yes --> C[Calculate Target Tile];
    C --> D{Is Target Selectable?};
    D -- Yes --> E[Find Closest Candidate Tile];
    E --> F[Build/Lookup Local Move Route];
    F --> G[Apply Route to Player Position];
    D -- No --> H[No Movement];

    subgraph "osrs_pvp_movement.h"
        D -- "pvp_topology_destination_selectable" --> E;
        E -- "select_closest_candidate_tile" --> F;
        F -- "pvp_local_move_routes_build" --> F;
        F -- "pvp_local_move_route_lookup" --> G;
    end

    subgraph "osrs_encounter_player.h"
        G -- "osrs_player_step_apply_route" --> PlayerState;
    end

    subgraph "osrs_pathfinding.h"
        D -- "encounter_arena_topology_tile_blocked" --> D;
    end
```
Sources:
- [ocean/osrs/osrs_pvp_movement.h:10-27]()
- [ocean/osrs/osrs_pvp_movement.h:29-89]()
- [ocean/osrs/osrs_pvp_movement.h:92-98]()
- [ocean/osrs/osrs_pvp_movement.h:118-159]()
- [ocean/osrs/osrs_pvp_movement.h:161-188]()
- [ocean/osrs/osrs_pathfinding.h]()
- [ocean/osrs/osrs_encounter_player.h]()

### PvP Actions

Agents in the PvP environment can perform a wide range of actions, including:
*   **Movement**: Controlled by `OSRS_HEAD_PRIMARY` action head, allowing movement to adjacent tiles or specific destinations [ocean/osrs/osrs_pvp_actions.h:63-77]().
*   **Prayer**: Activating overhead prayers (`OSRS_HEAD_OVERHEAD`) and offensive prayers (`OSRS_HEAD_OFFENSIVE`) [ocean/osrs/osrs_pvp_actions.h:78-79]().
*   **Attacks**: Basic weapon attacks, or casting spells like Ice Barrage or Blood Barrage (`OSRS_HEAD_SPELL`) [ocean/osrs/osrs_pvp_actions.h:81-86]().
*   **Consumables**: Eating food (`OSRS_HEAD_EAT`) like sharks or karambwans, and drinking potions (`OSRS_HEAD_DRINK`) such as brews, restores, or combat potions [ocean/osrs/osrs_pvp_actions.h:88-110](). The `pvp_apply_drink_one_dose_effect` function applies the effects of drinking potions [ocean/osrs/osrs_pvp_actions.h:127-170]().
*   **Special Attacks**: Using special attacks (`OSRS_HEAD_SPECIAL`) [ocean/osrs/osrs_pvp_actions.h:124-125]().
*   **Equipment Swapping**: Equipping items from the inventory (`OSRS_HEAD_EQUIP_SLOT`) [ocean/osrs/osrs_pvp_actions.h:35-37]().

The `human_to_pvp_actions` function translates human input commands into the environment's action format [ocean/osrs/osrs_pvp_actions.h:57-125]().

### PvP Observations

The observation space for the NH PvP environment (`NH_PVP_NUM_OBS`) includes shared OSRS observations and PvP-specific details. These include the opponent's health, prayer, relative position, active prayers, special energy, attack timer, consumable timers, frozen status, vengeance status, and observed spellbook [ocean/osrs/osrs_pvp_observations.h:125-156]().

```c
#define NH_PVP_SPECIFIC_OBS_SIZE 32
#define NH_PVP_NUM_OBS (OSRS_SHARED_OBS_SIZE + NH_PVP_SPECIFIC_OBS_SIZE)
```
Sources:
- [ocean/osrs/osrs_pvp_observations.h:12-13]()
- [ocean/osrs/osrs_pvp_observations.h:125-156]()

### Pending-Hit Timing

A critical aspect of OSRS combat, including PvP, is the timing of pending hits. Attacks do not deal damage instantly but are queued and resolved on subsequent ticks. The `test_zulrah_hit_delay.c` test file demonstrates how hit delays are calculated based on distance and attack style, matching game mechanics [ocean/osrs/tests/test_zulrah_hit_delay.c:7-19](). The `ticks_until_player_hit` and `ticks_until_zulrah_hit` functions simulate this process for Zulrah [ocean/osrs/tests/test_zulrah_hit_delay.c:64-95]().

The `test_osrs_pvp_pending_hits.c` file includes tests for the pending hit queue in PvP, ensuring it handles capacity and compaction correctly [ocean/osrs/tests/test_osrs_pvp_pending_hits.c:36-85]().

#### Diagram: Pending Hit Resolution

```mermaid
graph TD
    A[Attack Initiated] --> B{Queue Hit};
    B --> C[Pending Hit Queue];
    C --> D{Tick Advances};
    D --> E[Resolve Pending Hits];
    E -- "Damage Applied" --> F[Player/NPC Health Update];
    E -- "Hit Lands" --> G[Visual Event];

    subgraph "osrs_combat.h"
        B -- "queue_hit" --> C;
    end

    subgraph "osrs_encounter.h"
        E -- "encounter_resolve_player_pending_hits_observed" --> F;
    end

    subgraph "ocean/osrs/tests/test_zulrah_hit_delay.c"
        A -- "zul_attack_ranged/magic" --> B;
        E -- "ticks_until_player_hit" --> F;
        E -- "ticks_until_zulrah_hit" --> F;
    end

    subgraph "ocean/osrs/tests/test_osrs_pvp_pending_hits.c"
        B -- "queue_test_hit" --> C;
    end
```
Sources:
- [ocean/osrs/tests/test_zulrah_hit_delay.c:7-19]()
- [ocean/osrs/tests/test_zulrah_hit_delay.c:64-95]()
- [ocean/osrs/tests/test_osrs_pvp_pending_hits.c:36-85]()

### Standalone Environment Wrapper

Similar to Zulrah, the `osrs_pvp.c` file provides a standalone wrapper for the NH PvP encounter, allowing it to be run as a visual simulation. It sets `OSRS_VISUAL_DEFAULT_ENCOUNTER` to "nh_pvp" and `OSRS_VISUAL_WINDOW_TITLE` to "OSRS NH PvP Simulator" [ocean/osrs_pvp/osrs_pvp.c:1-4]().

Sources:
- [ocean/osrs_pvp/osrs_pvp.c:1-4]()

---

