<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · extra page Inferno Encounter · fetched 2026-11-13 -->

# Inferno Encounter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/inferno/encounter_inferno_combat.inc](ocean/osrs/encounters/inferno/encounter_inferno_combat.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc](ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc](ocean/osrs/encounters/inferno/encounter_inferno_lab.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_model.inc](ocean/osrs/encounters/inferno/encounter_inferno_model.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_movement.inc](ocean/osrs/encounters/inferno/encounter_inferno_movement.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc](ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc](ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc](ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc](ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc)
- [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc](ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc)
- [ocean/osrs/osrs_item_obs_generated.h](ocean/osrs/osrs_item_obs_generated.h)
- [ocean/osrs/osrs_render.h](ocean/osrs/osrs_render.h)
- [ocean/osrs/tests/test_inferno_attack_styles.c](ocean/osrs/tests/test_inferno_attack_styles.c)
- [ocean/osrs/tests/test_inferno_golden.c](ocean/osrs/tests/test_inferno_golden.c)
- [ocean/osrs/tests/test_inferno_lab.c](ocean/osrs/tests/test_inferno_lab.c)
- [ocean/osrs/tests/test_inferno_render_lab_forecast.c](ocean/osrs/tests/test_inferno_render_lab_forecast.c)
- [ocean/osrs/tools/gen_osrs_item_obs_table.c](ocean/osrs/tools/gen_osrs_item_obs_table.c)
- [ocean/osrs_inferno/osrs_inferno.c](ocean/osrs_inferno/osrs_inferno.c)

</details>



The Inferno encounter is a core component of the Old School RuneScape (OSRS) environment suite within PufferLib. This page details its implementation, covering wave spawns, NPC models, player action heads, prayer and eating mechanics, observation masks, reward shaping, and debugging tools like the forecast and lab modes, as well as golden tests for verification.

## Wave Spawns and NPC Models

The Inferno environment simulates the progression through waves of various Non-Player Characters (NPCs). The arena dimensions and starting player/NPC positions are defined by macros such as `INF_ARENA_MIN_X`, `INF_ARENA_MAX_X`, `INF_PLAYER_START_X`, and `INF_ZUK_X` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:2-24](). The environment supports a total of `INF_NUM_WAVES` (69) waves [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:46-47](), culminating in the TzKal-Zuk encounter.

NPCs are categorized by `InfNPCType` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:52-68](), which includes types like `INF_NPC_NIBBLER`, `INF_NPC_BAT`, `INF_NPC_BLOB`, `INF_NPC_MELEER`, `INF_NPC_RANGER`, `INF_NPC_MAGER`, `INF_NPC_JAD`, `INF_NPC_ZUK`, and various healers. Each `InfNPCType` is associated with a unique OSRS definition ID (`INF_NPC_DEF_IDS`) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:75-90]() and a human-readable name [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:92-107]().

The combat statistics and behaviors for each NPC type are stored in `InfNPCStats` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:112-139]() and `InfNPCOverlay` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:141-152]() structures. These include attributes like hitpoints (`hp`), attack speed (`attack_speed`), attack range (`attack_range`), size (`size`), default attack style (`default_style`), and combat levels (`att_level`, `str_level`, etc.) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:113-139](). The `inf_build_npc_stats` function initializes these statistics from a global `MONSTER_DATABASE` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:190-196]().

Pillars, which are crucial for player strategy, are defined by `INF_NUM_PILLARS` (3) and their positions (`INF_PILLAR_POS`) [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:26-34]().

### NPC Type to Monster Index Mapping

```mermaid
graph TD
    subgraph "InfNPCType Enum"
        INF_NPC_NIBBLER["INF_NPC_NIBBLER (0)"]
        INF_NPC_BAT["INF_NPC_BAT (1)"]
        INF_NPC_BLOB["INF_NPC_BLOB (2)"]
        INF_NPC_MELEER["INF_NPC_MELEER (6)"]
        INF_NPC_RANGER["INF_NPC_RANGER (7)"]
        INF_NPC_MAGER["INF_NPC_MAGER (8)"]
        INF_NPC_JAD["INF_NPC_JAD (9)"]
        INF_NPC_ZUK["INF_NPC_ZUK (10)"]
        INF_NPC_HEALER_JAD["INF_NPC_HEALER_JAD (11)"]
        INF_NPC_HEALER_ZUK["INF_NPC_HEALER_ZUK (12)"]
        INF_NPC_ZUK_SHIELD["INF_NPC_ZUK_SHIELD (13)"]
    end

    subgraph "MonsterIndex Enum"
        MON_JAL_NIB["MON_JAL_NIB"]
        MON_JAL_MEJRAH["MON_JAL_MEJRAH"]
        MON_JAL_AK["MON_JAL_AK"]
        MON_JAL_IMKOT["MON_JAL_IMKOT"]
        MON_JAL_XIL["MON_JAL_XIL"]
        MON_JAL_ZEK["MON_JAL_ZEK"]
        MON_JALTOK_JAD["MON_JALTOK_JAD"]
        MON_TZKAL_ZUK["MON_TZKAL_ZUK"]
        MON_YT_HURKOT["MON_YT_HURKOT"]
        MON_JAL_MEJJAK["MON_JAL_MEJJAK"]
        MON_ZUK_SHIELD["MON_ZUK_SHIELD"]
    end

    INF_NPC_NIBBLER --> MON_JAL_NIB
    INF_NPC_BAT --> MON_JAL_MEJRAH
    INF_NPC_BLOB --> MON_JAL_AK
    INF_NPC_MELEER --> MON_JAL_IMKOT
    INF_NPC_RANGER --> MON_JAL_XIL
    INF_NPC_MAGER --> MON_JAL_ZEK
    INF_NPC_JAD --> MON_JALTOK_JAD
    INF_NPC_ZUK --> MON_TZKAL_ZUK
    INF_NPC_HEALER_JAD --> MON_YT_HURKOT
    INF_NPC_HEALER_ZUK --> MON_JAL_MEJJAK
    INF_NPC_ZUK_SHIELD --> MON_ZUK_SHIELD
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:52-68](), [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:154-168]()

## Action Heads

The Inferno environment uses a factored action space, defined by `INF_NUM_ACTION_HEADS` [ocean/osrs/encounters/inferno/encounter_inferno_model.inc:50]() and `INF_ACTION_DIMS` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:12](). These action heads allow for distinct control over different aspects of the player's behavior.

Key action heads include:
*   `INF_HEAD_PRIMARY`: Handles movement and primary attacks. The primary attack actions are mapped to observation slots of NPCs using `inf_primary_attack_action_for_obs_slot` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:19-26]().
*   `INF_HEAD_PRAYER`: Controls overhead prayers.
*   `INF_HEAD_EQUIP_SLOT(slot)`: Manages equipping items into specific gear slots.
*   `INF_HEAD_EAT`: Triggers eating consumables.
*   `INF_HEAD_DRINK`: Triggers drinking potions.
*   `INF_HEAD_SPELL`: Selects and casts spells.
*   `INF_HEAD_SPEC`: Activates special attacks.
*   `INF_HEAD_OFFENSIVE`: Controls offensive prayers.

The total size of the action mask is `INF_ACTION_MASK_SIZE` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:13](). The `inf_action_head_mask_offset` function calculates the starting index for a given action head within the flattened action mask [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:15-17]().

### Inferno Action Heads

```mermaid
graph TD
    A[Player Actions] --> B{Action Heads}

    B --> PrimaryHead["INF_HEAD_PRIMARY"]
    B --> PrayerHead["INF_HEAD_PRAYER"]
    B --> EquipHead["INF_HEAD_EQUIP_SLOT(slot)"]
    B --> EatHead["INF_HEAD_EAT"]
    B --> DrinkHead["INF_HEAD_DRINK"]
    B --> SpellHead["INF_HEAD_SPELL"]
    B --> SpecHead["INF_HEAD_SPEC"]
    B --> OffensiveHead["INF_HEAD_OFFENSIVE"]

    PrimaryHead --> Movement["Movement (e.g., North, South)"]
    PrimaryHead --> AttackNPC["Attack NPC (via obs_slot)"]

    PrayerHead --> OverheadPrayers["Overhead Prayers"]
    EquipHead --> GearSlots["Equip items to GEAR_SLOT_HEAD, etc."]
    EatHead --> ConsumablesEat["Eat food items"]
    DrinkHead --> ConsumablesDrink["Drink potions"]
    SpellHead --> Spells["Cast spells (e.g., Blood Barrage)"]
    SpecHead --> SpecialAttacks["Activate special attacks"]
    OffensiveHead --> OffensivePrayers["Offensive Prayers"]

    style PrimaryHead fill:#f9f,stroke:#333,stroke-width:2px
    style PrayerHead fill:#bbf,stroke:#333,stroke-width:2px
    style EquipHead fill:#bfb,stroke:#333,stroke-width:2px
    style EatHead fill:#ffb,stroke:#333,stroke-width:2px
    style DrinkHead fill:#ffb,stroke:#333,stroke-width:2px
    style SpellHead fill:#fbb,stroke:#333,stroke-width:2px
    style SpecHead fill:#fbf,stroke:#333,stroke-width:2px
    style OffensiveHead fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:2-13]()

## Prayer and Eating Logic

The player's interaction with prayers and consumables is a critical aspect of the Inferno encounter.

### Prayer
The `inf_record_offensive_prayer_attack` function [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:33-51]() tracks whether the player's offensive prayer matches the NPC's attack style. This is used for reward shaping. The `encounter_offensive_prayer_for_style` function determines the required prayer for a given attack style.

### Eating and Drinking
Consumables like brews and super restores are managed through the player's inventory. The `inf_seed_potion_cells` function [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:15-32]() populates the inventory with potions based on the `InfSupplyDoses` structure [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:5-11](). The `inf_seed_inventory_cells` function [ocean/osrs/encounters/inferno/encounter_inferno_reset_spawn.inc:35-71]() handles seeding the entire inventory, including gear and consumables. The `OSRS_CONSUMABLE_BREW` and `OSRS_CONSUMABLE_SUPER_RESTORE` are examples of consumables [ocean/osrs/tools/gen_osrs_item_obs_table.c:28-35]().

The healing amounts for brews and restores are defined by `INF_BREW_HEAL` and `INF_RESTORE_AMOUNT` [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:161-162](). The `inf_apply_blood_barrage_heal_damage` function [ocean/osrs/encounters/inferno/encounter_inferno_player_actions.inc:188-193]() applies healing from blood barrage spells.

## Observation Masks

The observation space for the Inferno environment is carefully constructed to provide relevant information to the agent. The total observation size is `INF_NUM_OBS` (530) [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:26-49]().

Key observation components include:
*   `INF_ENCOUNTER_OBS_SIZE` (14 features): General encounter-specific observations [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:2]().
*   `INF_PILLAR_OBS_SIZE` (9 features): Information about the pillars, with `INF_PILLAR_FEATURES` (3) features per pillar [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:3-4]().
*   `INF_TOTAL_NPC_OBS_SIZE` (182 features): Detailed information about observed NPCs, with `INF_NPC_SLOT_FEATURES` (13) features per NPC slot [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:5-6](). The `INF_OBS_SLOT_ORDER` [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:112-120]() defines the priority order for NPC observation slots.
*   `INF_PENDING_HIT_OBS_SIZE` (96 features): Details about incoming hits, with `INF_FEATURES_PER_HIT` (3) features per hit [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:7-11]().
*   `INF_PENDING_SPARK_OBS_SIZE` (128 features): Information about pending sparks, with `INF_FEATURES_PER_SPARK` (4) features per spark [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:8-13]().

The `inf_refresh_current_obs_slots_ctx` function [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:145-183]() dynamically updates the `current_obs_slots` based on active and phantom NPCs, ensuring that the most relevant NPCs are observed.

### Inferno Observation Space Structure

```mermaid
graph TD
    ObsSpace["Inferno Observation Space (INF_NUM_OBS)"] --> SharedObs["OSRS_SHARED_OBS_SIZE (101)"]
    ObsSpace --> EncounterObs["INF_ENCOUNTER_OBS_SIZE (14)"]
    ObsSpace --> PillarObs["INF_PILLAR_OBS_SIZE (9)"]
    ObsSpace --> NPCObs["INF_TOTAL_NPC_OBS_SIZE (182)"]
    ObsSpace --> PendingHitObs["INF_PENDING_HIT_OBS_SIZE (96)"]
    ObsSpace --> PendingSparkObs["INF_PENDING_SPARK_OBS_SIZE (128)"]

    SharedObs --> PlayerStats["Player Stats (HP, Prayer, etc.)"]
    EncounterObs --> WaveInfo["Wave, Zuk Attack Timer, Stamina"]
    PillarObs --> PillarFeatures["Pillar Active, HP, etc. (3 features/pillar)"]
    NPCObs --> NPCFeatures["NPC Type, Position, HP, Attack Timer, Target (13 features/NPC)"]
    PendingHitObs --> HitFeatures["Damage, Type, Target (3 features/hit)"]
    PendingSparkObs --> SparkFeatures["Position, Ticks Remaining (4 features/spark)"]

    style ObsSpace fill:#f9f,stroke:#333,stroke-width:2px
    style SharedObs fill:#bbf,stroke:#333,stroke-width:2px
    style EncounterObs fill:#bfb,stroke:#333,stroke-width:2px
    style PillarObs fill:#ffb,stroke:#333,stroke-width:2px
    style NPCObs fill:#fbb,stroke:#333,stroke-width:2px
    style PendingHitObs fill:#fbf,stroke:#333,stroke-width:2px
    style PendingSparkObs fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [ocean/osrs/encounters/inferno/encounter_inferno_obs_mask.inc:2-49]()

## Reward Shaping

Reward shaping in the Inferno environment is crucial for guiding the agent's learning. The `inf_compute_reward_ctx` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:169-180]() calculates the reward at each step.

Key reward components and coefficients are configurable via the `InfConfig` structure and set through `inf_put_float_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:71-141]():
*   `damage_reward_coeff`: Reward for dealing damage [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:80]().
*   `offensive_prayer_reward_coeff`: Bonus for using the correct offensive prayer [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:81-83](). This is calculated by `inf_offensive_prayer_damage_reward` [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:128-135]().
*   `shield_penalty_coeff`: Penalty for taking damage while behind a shield [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:85]().
*   `tag_reward_coeff`: Reward for "tagging" NPCs, especially healers [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:86]().
*   `death_penalty_coeff`: Penalty for player death [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:88-91]().
*   `phase_900_bonus`, `phase_600_bonus`, `phase_300_bonus`: Bonuses for reaching specific Zuk HP thresholds [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:92-94]().
*   `supply_milestone_brew_reward_coeff`, `supply_milestone_restore_reward_coeff`: Rewards for reaching supply milestones [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:120-127](). The `test_supply_milestone_surplus_reward` function [ocean/osrs/tests/test_inferno_attack_styles.c:86-92]() is used in tests to evaluate this.
*   `jad_damage_reward_coeff`, `zuk_healer_damage_reward_coeff`, `set_damage_reward_coeff`: Specific damage rewards for different NPC types [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:128-130]().
*   `jad_kill_bonus`, `zuk_healer_kill_bonus`, `set_kill_bonus`: Bonuses for killing specific NPC types [ocean/osrs/encounters/inferno/encounter_inferno_render_snapshot.inc:131-133]().

The `inf_zuk_low_watermark_reward` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:74-108]() provides rewards based on Zuk's HP dropping below certain thresholds. The `inf_joseph_heal_damped_damage` function [ocean/osrs/encounters/inferno/encounter_inferno_reward_step.inc:110-115]() applies a damping factor to damage dealt to healing NPCs, preventing agents from exploiting healing mechanics for excessive reward.

## Forecast and Lab Debugging

The Inferno environment includes powerful debugging and analysis tools: the "lab" mode and the "forecast" system.

### Lab Mode
The lab mode allows for precise control over the environment state, enabling developers to set up specific scenarios for testing and analysis. Commands are applied using `inf_lab_apply_command_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc:184-228]().

Available lab commands (`InfLabCommandKind`) include [ocean/osrs/encounters/inferno/encounter_inferno_lab.inc:4-18]():
*   `INF_LAB_COMMAND_RESET`: Resets the environment.
*   `INF_LAB_COMMAND_SET_PLAYER`: Sets the player's position.
*   `INF_LAB_COMMAND_SPAWN_NPC`: Spawns an NPC at a specific location with optional HP and timer.
*   `INF_LAB_COMMAND_MOVE_NPC`: Moves an existing NPC.
*   `INF_LAB_COMMAND_DELETE_NPC`, `INF_LAB_COMMAND_KILL_NPC`: Removes or kills an NPC.
*   `INF_LAB_COMMAND_SET_NPC_HP`, `INF_LAB_COMMAND_SET_NPC_TIMER`: Modifies NPC attributes.
*   `INF_LAB_COMMAND_SET_PILLAR`: Changes pillar state (active/removed, HP).
*   `INF_LAB_COMMAND_SPAWN_WAVE`: Spawns a specific wave of NPCs.
*   `INF_LAB_COMMAND_CLEAR_NPCS`: Clears all NPCs.
*   `INF_LAB_COMMAND_STEP_TICKS`: Advances the simulation by a specified number of ticks.

The `test_lab_typed_commands_mutate_state` [ocean/osrs/tests/test_inferno_lab.c:36-94]() and `test_lab_spawn_wave_and_delete` [ocean/osrs/tests/test_inferno_lab.c:158-171]() tests demonstrate the usage and verification of these commands. The `inf_lab_alloc_json_ctx` function [ocean/osrs/tests/test_inferno_lab.c:140]() can dump the current state and forecast into a JSON string for external analysis.

### Forecast System
The forecast system, implemented by `inf_build_step_out_forecast_ctx` [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:10-11](), predicts the outcomes of various player actions over a short horizon. This is particularly useful for understanding the immediate consequences of actions, such as which NPCs will attack and when.

The `test_lab_script_reaches_exact_forecast` test [ocean/osrs/tests/test_inferno_lab.c:111-131]() verifies the accuracy of the forecast system by setting up a specific scenario and checking the predicted outcomes. The `InfStepOutForecast` structure [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:13-24]() contains details about the forecast, including `InfStepOutForecastAction` [ocean/osrs/encounters/inferno/encounter_inferno_forecast.inc:26-39]() for each possible action.

## Golden Tests

Golden tests are used to ensure the deterministic behavior and correctness of the Inferno environment. The `test_inferno_golden.c` file [ocean/osrs/tests/test_inferno_golden.c]() implements these tests.

The `run_episode` function [ocean/osrs/tests/test_inferno_golden.c:105-170]() simulates an episode for a given `start_wave` and `seed`, collecting hashes of the environment state, reward, action mask, and observations at each tick. These hashes are stored in a `TraceHashes` structure [ocean/osrs/tests/test_inferno_golden.c:53-55]().

The `hash_core_state` function [ocean/osrs/tests/test_inferno_golden.c:56-76]() computes a hash of the core environment state, including player attributes, pillars, NPCs, pending hits, and inventory. The `hash_semantic_mask` function [ocean/osrs/tests/test_inferno_golden.c:78-103]() hashes the action mask, ensuring that the available actions are consistent across runs.

A set of predefined `GoldenConfig` [ocean/osrs/tests/test_inferno_golden.c:173-176]() entries, such as "wave1_a", "meleer_a", "jad_a", and "zuk_a" [ocean/osrs/tests/test_inferno_golden.c:178-194](), are used to run episodes with specific starting conditions and seeds. The generated hashes are then compared against known "golden" values to detect any regressions or non-deterministic behavior.

Sources: [ocean/osrs/tests/test_inferno_golden.c:1-198]()

## Rendering

The Inferno environment supports rendering for visualization and human play. The `osrs_render.h` file [ocean/osrs/osrs_render.h]() defines the rendering constants and structures.

Key rendering components include:
*   `RENDER_TILE_SIZE`, `RENDER_WINDOW_W`, `RENDER_WINDOW_H`: Define the tile size and window dimensions [ocean/osrs/osrs_render.h:35-37]().
*   `COLOR_BG`, `COLOR_GRID`, `COLOR_HP_GREEN`, `COLOR_HP_RED`: Various color definitions for rendering elements [ocean/osrs/osrs_render.h:77-97]().
*   `FlightProjectile`: Structure for rendering projectiles, including their trajectory and animation [ocean/osrs/osrs_render.h:105-142]().
*   `PlayerComposite`: Structure for rendering the player model, handling equipped gear and animations [ocean/osrs/osrs_render.h:148-168]().
*   `ConvexHull2D`: Used for computing click hulls for interactive elements [ocean/osrs/osrs_render.h:178-180]().

The rendering system integrates with `raylib` for graphics [ocean/osrs/osrs_render.h:4]().

Sources: [ocean/osrs/osrs_render.h:1-206]()

---

