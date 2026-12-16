<!-- source: DeepWiki mcp.deepwiki.com · repo PufferAI/PufferLib · extra page Colosseum Encounter · fetched 2026-11-13 -->

# Colosseum Encounter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc)
- [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc](ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc)
- [ocean/osrs/tests/test_colosseum_golden.c](ocean/osrs/tests/test_colosseum_golden.c)
- [ocean/osrs/tests/test_colosseum_modifiers.c](ocean/osrs/tests/test_colosseum_modifiers.c)
- [ocean/osrs_colosseum/colosseum_profile.h](ocean/osrs_colosseum/colosseum_profile.h)

</details>



The Fortis Colosseum encounter in PufferLib's OSRS environment suite is a detailed simulation of the Old School RuneScape Colosseum. This page describes its technical implementation, covering wave modifiers, NPC spawn and reset logic, player and NPC movement, combat mechanics, boss handling, observation masks, reward shaping, and the golden/modifier tests used for validation.

## Wave Modifiers

The Colosseum encounter features a dynamic modifier system that alters gameplay. Modifiers are selected by the agent at the start of each wave through a "draft" process.

### Modifier Selection
At the beginning of each wave, if `s->modifiers.draft_pending` is true, the agent is presented with a selection of modifiers. The `col_modifier_open_draft` function [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:47-82]() populates `s->modifiers.draft_options` with eligible modifiers. For the first wave, a fixed set of modifiers (`COLO_FIRST_DRAFT_OPTIONS`) is offered [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:34-45](). For subsequent waves, modifiers are drawn from a pool based on eligibility (`col_modifier_eligible`) and weighted by `col_modifier_draft_weight` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:27-33]().

The agent's action on `COLO_HEAD_MODIFIER_SELECT` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:12-12]() determines the chosen modifier. `col_modifier_apply_selection` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:84-103]() activates the selected modifier by setting the corresponding bit in `s->modifiers.active_mask` and incrementing its tier in `s->modifiers.tier`.

### Modifier Effects
Active modifiers influence various aspects of the encounter:
*   **`COLO_MOD_FRAILTY`**: Reduces player's maximum hitpoints [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:102-102]().
*   **`COLO_MOD_RED_FLAG`**: Changes Minotaur NPC behavior, preventing them from blocking other NPCs [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]().
*   **`COLO_MOD_VOLATILITY`**: Triggers explosions on NPC death [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc:143-148]().
*   **`COLO_MOD_MANTIMAYHEM`**: Affects Manticore orb attack patterns [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:77-96]().

The `col_mod_active` and `col_mod_tier` functions [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:5-11]() are used throughout the codebase to check for active modifiers and their tiers.

### Late Start State
The `late_start_state_mode` configuration [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:45-52]() allows starting the encounter at a later wave. When this is active, `col_apply_late_start_entry_state` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]() is called during reset. This function synthesizes a modifier history using `col_synthesize_draft_history` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:128-143]() and drains player supplies based on `late_start_supply_fraction_per_wave` [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:150-166]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:5-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:27-33]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:34-45]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:47-82]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:84-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:102-102]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:128-143]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc:150-166]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:12-12]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:45-52]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:77-96]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc:143-148]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]()

## Spawn and Reset Logic

The Colosseum environment manages NPC spawns and resets for each wave.

### Arena Layout
The Colosseum arena is defined by `COLO_ARENA_MIN_X`, `COLO_ARENA_MAX_X`, `COLO_ARENA_MIN_Y`, `COLO_ARENA_MAX_Y` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:3-6](). It includes static collision elements like walls (`COLO_WALL_SPANS`) and pillars (`COLO_PILLARS`) [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:38-81](). NPCs spawn from predefined `COLO_SPAWN_ANCHORS` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:86-91]().

### Resetting the Encounter
The `col_reset_ctx` function [ocean/osrs/tests/test_colosseum_golden.c:72-72]() initializes the `ColosseumState` and `ColosseumContext`. This involves:
1.  Clearing all NPCs and collision flags [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:153-156]().
2.  Setting the player's starting position (`COLO_PLAYER_START_X`, `COLO_PLAYER_START_Y`) [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:10-11]().
3.  Applying any `late_start_state_mode` configurations [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]().
4.  Spawning the first wave of NPCs via `col_spawn_wave` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:4-7]().

### Wave Spawning
`col_spawn_wave` is responsible for populating the arena with NPCs for the current wave.
*   It first clears any existing NPCs [ocean/osrs/tests/test_colosseum_modifiers.c:116-123]().
*   It then selects spawn locations from `COLO_SPAWN_ANCHORS` that are not too close to the player (`col_spawn_excluded_near_player`) and are free of other collisions (`col_spawn_footprint_free`) [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:178-195]().
*   NPCs are initialized using `col_init_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:107-137]() and placed in the arena using `col_spawn_npc_at` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:139-145]().
*   The `wave_spawn_delay` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:19-26]() introduces a delay before the next wave fully begins, during which the agent might be able to select modifiers.

### NPC Management
*   `COLO_MAX_NPCS` defines the maximum number of NPCs in the arena [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:34-34]().
*   `col_find_free_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:41-46]() finds an available slot for a new NPC.
*   `col_deactivate_npc` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:61-74]() marks an NPC as inactive and clears its collision footprint.
*   `col_stamp_npc_collision` [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:28-32]() updates the `npc_collision_flags` grid.

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:4-7]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:29-30]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:3-6]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:10-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:19-26]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:34-34]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:38-81]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:86-91]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:41-46]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:28-32]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:61-74]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:107-137]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:139-145]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:153-156]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:178-195]()
*   [ocean/osrs/tests/test_colosseum_golden.c:72-72]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:116-123]()

## Movement and Combat

Both the player and NPCs engage in movement and combat within the arena.

### Player Movement
Player movement is handled by actions on `COLO_HEAD_PRIMARY` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3](). The `col_primary_action_valid` function [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:3-23]() checks if a movement action is valid, considering arena boundaries and collisions. The `col_player_walkable_ctx` function determines if a tile is walkable.

### NPC Movement
NPCs have their own movement logic, which can be influenced by modifiers. For example, Minotaurs usually block other NPCs, but not when the `COLO_MOD_RED_FLAG` modifier is active [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26](). The `col_tick_npcs_ctx` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:8-8]() orchestrates NPC actions, including movement.

### Combat Mechanics
Combat involves both player and NPC attacks, damage calculation, and status effects.
*   **Player Attacks**: The agent selects targets using `COLO_HEAD_PRIMARY` actions [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3](). `col_resolve_player_projectiles_on_npcs_ctx` [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:12-13]() processes player attacks that land on NPCs.
*   **NPC Attacks**: NPCs attack the player based on their type and attack speed. Damage is calculated and applied to the player's hitpoints.
*   **Damage Scaling**: Incoming damage to the player can be scaled by `ctx->config.player_damage_received_scale` [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:123-129]().
*   **Special Attacks**: The player can use special attacks via `COLO_HEAD_SPEC` [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:10-10]().
*   **Prayers**: The agent can activate overhead prayers (`COLO_HEAD_PRAYER`) and offensive prayers (`COLO_HEAD_OFFENSIVE`) [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:4-4, 11-11](). Prayer switching can fail based on `prayer_switch_fail_prob` [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:115-122]().
*   **Consumables**: The agent can eat food (`COLO_HEAD_EAT`) and drink potions (`COLO_HEAD_DRINK`) from their inventory [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:7-8](). Divine potions have specific effects and timers [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:122-146]().
*   **Thralls**: The player can summon thralls, which have a limited lifetime and attack NPCs [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:46-57]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:8-8]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:12-13]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:46-57]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:3-23]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:3-3]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:4-4]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:7-8]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:10-10]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:11-11]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:122-146]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:115-122]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:123-129]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc:24-26]()

## Boss Handling

The final wave of the Colosseum encounter features the boss, Sol Heredit.

### Boss Arena
When the boss wave (`COLO_WAVE_BOSS`) is reached, the player is moved to a specific boss arena defined by `COLO_BOSS_ARENA_MIN_X`, `COLO_BOSS_ARENA_MIN_Y`, etc. [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:127-131](). The player's starting position in the boss arena is `COLO_BOSS_PLAYER_START_X`, `COLO_BOSS_PLAYER_START_Y` [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:133-134](). The `col_sol_begin_boss_arena` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:21-21]() initiates this transition.

### Sol Heredit Mechanics
Sol Heredit has unique attack patterns and phases. The `col_sol_boss_tick` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:20-20]() manages the boss's actions, including:
*   **Parry Cues**: The boss provides parry cues (`COLO_SOL_PARRY_CUE_LEAD_TIME`, etc.) [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:37-44]() that the agent must react to by using the `COLO_HEAD_GRAPPLE_PARRY` action [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:14-14]().
*   **Hazards**: Sol Heredit can deploy various hazards like AOEs, crystal lasers, and molten sand [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:46-51]().
*   **Phases**: The boss fight progresses through multiple phases, tracked by `s->sol.phase`. Rewards are given for advancing through phases [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:164-168]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:20-20]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:21-21]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:127-131]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:133-134]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc:16-17]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:37-44]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:46-51]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc:14-14]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:164-168]()

## Observation Masks

The Colosseum environment provides a comprehensive observation space to the agent, including various masks to indicate valid actions.

### Observation Structure
The total observation size `COLO_NUM_OBS` [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:79-82]() is a sum of several components:
*   `OSRS_SHARED_OBS_SIZE`: Shared OSRS observations (player stats, etc.).
*   `COLO_NPC_OBS_SIZE`: Information about NPCs, including their type, core stats, and "tells" [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:21-28]().
*   `COLO_MODIFIER_OBS_SIZE`: Flags for active modifiers and draft options [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:32-34]().
*   `COLO_WAVE_OBS_SIZE`: Current wave information.
*   `COLO_BOSS_OBS_SIZE`: Boss-specific observations, including parry cues and hazard information [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:64-65]().
*   `COLO_PENDING_HIT_OBS_SIZE`: Details about incoming hits.
*   `COLO_THREAT_LOS_OBS_SIZE`: Line-of-sight information for threats.
*   `COLO_THRALL_DC_OBS_SIZE`: Thrall-related observations.
*   `COLO_SPAWN_OBS_SIZE`: Spawn phase and blocked anchor information [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:77-78]().

The `col_write_obs_ctx` function [ocean/osrs/tests/test_colosseum_modifiers.c:81-81]() populates the observation array.

### Action Masks
The `col_write_mask_ctx` function [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:25-144]() generates a mask indicating which actions are currently valid.
*   **Primary Actions**: Masks movement and attack actions based on walkability and live NPC targets [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:35-39]().
*   **Prayer Actions**: Masks prayer switches based on current prayer points [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:41-50]().
*   **Inventory Actions**: Masks equip, eat, and drink actions based on inventory contents and player state, unless `mask_inventory_heads` is disabled [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:52-91]().
*   **Spell Actions**: Masks spell casts, including `OSRS_SPELL_DEATH_CHARGE` based on cooldowns and draft state [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:93-103]().
*   **Special Attack Actions**: Masks special attacks based on special energy and armed status [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:105-112]().
*   **Modifier Selection**: Masks modifier selection actions during the draft phase [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:128-135]().
*   **Grapple Parry**: Masks grapple parry actions when the boss's grapple is active [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:137-143]().

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:21-28]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:32-34]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:64-65]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:77-78]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_obs_mask.inc:79-82]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:25-144]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:35-39]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:41-50]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:52-91]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:93-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:105-112]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:128-135]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc:137-143]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:81-81]()

## Reward Steps

The reward function in the Colosseum environment is designed to encourage agents to progress through waves, deal damage, and defeat the boss efficiently.

### Reward Components
The `col_shaped_reward` function [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:153-170]() calculates the immediate reward for each tick, composed of:
*   **Damage Dealt**: `damage_reward_coeff` multiplied by `fresh_damage_dealt` (damage to new HP pools) and `boss_damage_reward_coeff` for damage to the boss [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:90-90, 100-101]().
*   **Boss Phase Bonus**: `boss_phase_bonus` is awarded when the agent progresses to a new boss phase [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:103-103]().
*   **Wave Clear Bonus**: `wave_clear_bonus` is awarded upon clearing a wave [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:102-102]().
*   **Win Bonus**: `win_bonus` is given for successfully completing the entire encounter [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:104-104]().
*   **Death Penalty**: `death_penalty_coeff` is applied if the player dies [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:105-105]().
*   **Timeout Penalty**: `timeout_penalty` is applied if the episode ends due to a timeout [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:106-106]().

### Episode Outcome Score
The `col_episode_outcome_score` function [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:77-86]() calculates a final score for the episode, which is a function of waves cleared and progress within the current wave or boss fight. This score is recorded in `s->log.outcome_score` at the end of the episode [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:88-90]().

### Reward Accumulation and Logging
The `col_accumulate_tick_stats` function [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:3-3]() aggregates various statistics and rewards per tick into the `s->log` structure. This includes total damage dealt, damage received, prayer correctness, and avoidance metrics.

Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc:3-3]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:77-86]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:88-90]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc:153-170]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:90-90]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:100-101]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:102-102]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:103-103]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:104-104]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:105-105]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc:106-106]()

## Golden and Modifier Tests

The Colosseum environment includes robust testing to ensure deterministic behavior and correct modifier application.

### Golden Tests
The `test_colosseum_golden.c` file [ocean/osrs/tests/test_colosseum_golden.c:1-236]() implements "golden" tests. These tests run a fixed set of episodes with predefined seeds and actions, then compare the resulting FNV hash of observations, rewards, and state variables against a baseline [ocean/osrs/tests/test_colosseum_golden.c:185-198]().
*   `run_episode` [ocean/osrs/tests/test_colosseum_golden.c:61-93]() simulates an episode, collecting observations and calculating the hash.
*   `fill_actions` [ocean/osrs/tests/test_colosseum_golden.c:45-59]() generates actions using a pseudo-random number generator (`splitmix64`) to ensure reproducibility.
*   The `CONFIGS` array [ocean/osrs/tests/test_colosseum_golden.c:95-180]() defines various test scenarios, including different starting waves and seeds.

### Modifier Tests
The `test_colosseum_modifiers.c` file [ocean/osrs/tests/test_colosseum_modifiers.c:1-9366]() specifically tests the behavior of individual modifiers. It uses a similar approach of setting up specific scenarios and asserting expected outcomes.
*   `assert_child_aborts` [ocean/osrs/tests/test_colosseum_modifiers.c:23-41]() is a utility to test conditions that are expected to cause an `abort()`, such as invalid configuration values.
*   Functions like `advance_to_wave_spawn` [ocean/osrs/tests/test_colosseum_modifiers.c:84-98]() and `complete_open_draft` [ocean/osrs/tests/test_colosseum_modifiers.c:107-114]() are used to control the environment state for testing modifier interactions.

### Determinism
The use of fixed seeds (`env_seed`, `action_seed`) and deterministic pseudo-random number generators (`splitmix64`) is crucial for ensuring that the environment behaves identically across runs, which is a cornerstone of reinforcement learning research.

Sources:
*   [ocean/osrs/tests/test_colosseum_golden.c:1-236]()
*   [ocean/osrs/tests/test_colosseum_golden.c:45-59]()
*   [ocean/osrs/tests/test_colosseum_golden.c:61-93]()
*   [ocean/osrs/tests/test_colosseum_golden.c:95-180]()
*   [ocean/osrs/tests/test_colosseum_golden.c:185-198]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:1-9366]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:23-41]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:84-98]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c:107-114]()

## Colosseum Encounter Architecture

```mermaid
graph TD
    subgraph "PufferLib OSRS Colosseum Environment"
        A[puf_init] --> B(ColosseumContext col_init_context_typed)
        B --> C{ColosseumState col_reset_ctx}
        C -- "Initial State" --> D[col_spawn_wave]
        D -- "Wave NPCs" --> E[col_init_npc]
        E --> F[col_stamp_npc_collision]

        subgraph "Main Loop (puf_step)"
            G[col_player_pretick] --> H{Player Actions}
            H -- "COLO_HEAD_MODIFIER_SELECT" --> I[col_modifier_apply_selection]
            H -- "COLO_HEAD_PRIMARY (Move/Attack)" --> J[col_primary_action_valid]
            H -- "COLO_HEAD_PRAYER/OFFENSIVE" --> K[encounter_apply_overhead_action/offensive_action]
            H -- "COLO_HEAD_EAT/DRINK" --> L[osrs_can_eat_consumable_kind/col_drink_has_effect]
            H -- "COLO_HEAD_SPEC" --> M[osrs_spec_cost]
            H -- "COLO_HEAD_GRAPPLE_PARRY" --> N[Sol Heredit Parry Logic]

            O[col_tick_player_ctx] --> P[col_resolve_player_projectiles_on_npcs_ctx]
            P --> Q[col_apply_npc_death]
            Q --> R[col_hazard_on_npc_death]
            Q --> S[col_mod_on_owner_death]

            T[col_tick_npcs_ctx] --> U[NPC Movement Logic]
            U --> V[NPC Attack Logic]
            V --> W[col_damage_player_from]

            X[col_sol_boss_tick] -- "If COLO_WAVE_BOSS" --> Y[Sol Heredit Mechanics]

            Z[col_accumulate_tick_stats] --> AA[col_shaped_reward]
            AA --> BB[Reward Calculation]
            BB --> CC[col_record_reward_clamp_headroom]

            DD[col_write_obs_ctx] --> EE[Observation Generation]
            DD --> FF[col_write_mask_ctx]
            FF --> GG[Action Masking]

            HH{Episode Over?} -- "col_is_terminal_ctx" --> II[col_episode_outcome_score]
        end
    end

    subgraph "Configuration and Testing"
        J[INI Config] --> B
        J --> C
        J --> I
        J --> AA

        K[test_colosseum_golden.c] --> C
        K --> G
        K --> DD
        K --> AA
        K --> HH

        L[test_colosseum_modifiers.c] --> C
        L --> I
        L --> DD
    end

    style A fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style B fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style C fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style D fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style E fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style F fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style G fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style H fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style I fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style J fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style K fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style L fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style M fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style N fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style O fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style P fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Q fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style R fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style S fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style T fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style U fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style V fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style W fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style X fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Y fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style Z fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style AA fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style BB fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style CC fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style DD fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style EE fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style FF fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style GG fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style HH fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style II fill:#DDEEFF,stroke:#336699,stroke-width:2px
    style J fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
    style K fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
    style L fill:#CCEEFF,stroke:#0055AA,stroke-width:2px
```
Title: Colosseum Encounter High-Level Data Flow
Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc]()
*   [ocean/osrs/tests/test_colosseum_golden.c]()
*   [ocean/osrs/tests/test_colosseum_modifiers.c]()

```mermaid
graph TD
    subgraph "ColosseumState (s)"
        S_Player[Player player]
        S_Npcs[ColoNPC npcs[COLO_MAX_NPCS]]
        S_Modifiers[ColoModifiers modifiers]
        S_Sol[ColoSolState sol]
        S_Wave[int wave, wave_spawn_delay]
        S_Rng[uint32_t rng_state]
        S_Log[ColoLog log]
        S_TickScratch[ColoTickScratch tick_scratch]
        S_LoadoutStats[EncounterLoadoutStats loadout_stats_live]
        S_Effects[OsrsEquipmentEffectProfile effects_live]
        S_Reward[float reward]
        S_EpisodeOver[int episode_over]
    end

    subgraph "ColosseumContext (ctx)"
        C_Config[ColConfig config]
        C_Topology[EncounterArenaTopology* route_topology]
        C_RenderHits[int npc_render_hit_count[], npc_render_hit_damage[][]]
    end

    subgraph "Key Functions"
        F_InitContext(col_init_context_typed)
        F_Reset(col_reset_ctx)
        F_Step(col_step_ctx)
        F_WriteObs(col_write_obs_ctx)
        F_WriteMask(col_write_mask_ctx)
        F_GetReward(col_get_reward_ctx)
        F_IsTerminal(col_is_terminal_ctx)
        F_SpawnWave(col_spawn_wave)
        F_ApplyModifier(col_modifier_apply_selection)
        F_TickPlayer(col_tick_player_ctx)
        F_TickNpcs(col_tick_npcs_ctx)
        F_TickBoss(col_sol_boss_tick)
        F_ShapedReward(col_shaped_reward)
        F_AccumulateStats(col_accumulate_tick_stats)
    end

    S_Player -- "Player state" --> F_TickPlayer
    S_Npcs -- "NPC states" --> F_TickNpcs
    S_Npcs -- "NPC states" --> F_WriteObs
    S_Modifiers -- "Active modifiers" --> F_ApplyModifier
    S_Modifiers -- "Active modifiers" --> F_WriteMask
    S_Sol -- "Boss state" --> F_TickBoss
    S_Wave -- "Current wave" --> F_SpawnWave
    S_Rng -- "Randomness" --> F_Reset
    S_Rng -- "Randomness" --> F_SpawnWave
    S_Log -- "Episode stats" --> F_AccumulateStats
    S_TickScratch -- "Tick-specific stats" --> F_ShapedReward
    S_LoadoutStats -- "Player combat stats" --> F_TickPlayer
    S_Effects -- "Player item effects" --> F_TickPlayer
    S_Reward -- "Current reward" --> F_GetReward
    S_EpisodeOver -- "Terminal flag" --> F_IsTerminal

    C_Config -- "Environment parameters" --> F_Reset
    C_Config -- "Environment parameters" --> F_ShapedReward
    C_Topology -- "Arena layout" --> F_SpawnWave
    C_RenderHits -- "Render data" --> F_TickPlayer
    C_RenderHits -- "Render data" --> F_TickNpcs

    F_InitContext --> C_Config
    F_Reset --> S_Player
    F_Reset --> S_Npcs
    F_Reset --> S_Modifiers
    F_Reset --> S_Sol
    F_Reset --> S_Wave
    F_Reset --> S_Rng
    F_Reset --> S_Log
    F_Reset --> S_TickScratch

    F_Step -- "Updates" --> S_Player
    F_Step -- "Updates" --> S_Npcs
    F_Step -- "Updates" --> S_Modifiers
    F_Step -- "Updates" --> S_Sol
    F_Step -- "Updates" --> S_Wave
    F_Step -- "Updates" --> S_Log
    F_Step -- "Updates" --> S_TickScratch
    F_Step -- "Updates" --> S_Reward
    F_Step -- "Updates" --> S_EpisodeOver

    F_TickPlayer --> F_ShapedReward
    F_TickNpcs --> F_ShapedReward
    F_TickBoss --> F_ShapedReward
    F_ShapedReward --> S_Reward
    F_AccumulateStats --> S_Log
```
Title: Colosseum Encounter State and Context Interaction
Sources:
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_combat.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_helpers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_mask_render.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_modifiers.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_player_actions.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reward_step.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_reset_spawn.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_model.inc]()
*   [ocean/osrs_colosseum/colosseum_profile.h]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_boss.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_render_snapshot.inc]()
*   [ocean/osrs/encounters/colosseum/encounter_colosseum_lab_json.inc]()

---

