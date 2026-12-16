<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Events and MDP API · fetched 2026-12-07 -->

# Events and MDP API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actions.rst](docs/source/actions.rst)
- [docs/source/entity/entity_data.rst](docs/source/entity/entity_data.rst)
- [docs/source/events.rst](docs/source/events.rst)
- [docs/source/randomization.rst](docs/source/randomization.rst)
- [src/mjlab/envs/mdp/actions/__init__.py](src/mjlab/envs/mdp/actions/__init__.py)
- [src/mjlab/envs/mdp/actions/actions.py](src/mjlab/envs/mdp/actions/actions.py)
- [src/mjlab/envs/mdp/actions/differential_ik.py](src/mjlab/envs/mdp/actions/differential_ik.py)
- [src/mjlab/envs/mdp/dr/__init__.py](src/mjlab/envs/mdp/dr/__init__.py)
- [src/mjlab/envs/mdp/dr/_core.py](src/mjlab/envs/mdp/dr/_core.py)
- [src/mjlab/envs/mdp/dr/_types.py](src/mjlab/envs/mdp/dr/_types.py)
- [src/mjlab/envs/mdp/dr/geom.py](src/mjlab/envs/mdp/dr/geom.py)
- [src/mjlab/envs/mdp/dr/material.py](src/mjlab/envs/mdp/dr/material.py)
- [src/mjlab/envs/mdp/dr/pair.py](src/mjlab/envs/mdp/dr/pair.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/envs/mdp/rewards.py](src/mjlab/envs/mdp/rewards.py)
- [src/mjlab/managers/action_manager.py](src/mjlab/managers/action_manager.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/viewer/model_sync.py](src/mjlab/viewer/model_sync.py)
- [tests/test_action_manager.py](tests/test_action_manager.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_differential_ik_action.py](tests/test_differential_ik_action.py)
- [tests/test_domain_randomization.py](tests/test_domain_randomization.py)
- [tests/test_events.py](tests/test_events.py)

</details>



This page provides API reference documentation for event functions, domain randomization utilities, and MDP helper functions. These functions are orchestrated by the `EventManager` during environment initialization, resets, and periodic intervals.

**Scope**: This page covers functions in `src/mjlab/envs/mdp/events.py`, the `dr` (Domain Randomization) module, and related MDP components.

---

## Overview

The MDP API provides three categories of functions:

1.  **Reset Functions**: Initialize entity states (position, velocity, joints) when environments reset [src/mjlab/envs/mdp/events.py:71-109]().
2.  **Disturbance Functions**: Apply external forces or velocity changes during episodes [src/mjlab/envs/mdp/events.py:1-50]().
3.  **Domain Randomization (DR) Functions**: Randomize physics parameters to improve sim-to-real transfer [src/mjlab/managers/event_manager.py:101-122]().

### System Interaction Diagram

The following diagram maps natural language concepts to the code entities responsible for them.

```mermaid
graph TB
    subgraph "Reset Events (events.py)"
        RSC["reset_scene_to_default()"]
        RSU["reset_root_state_uniform()"]
        RSF["reset_root_state_from_flat_patches()"]
        RJO["reset_joints_by_offset()"]
    end
    
    subgraph "Disturbances (events.py)"
        PSV["push_by_setting_velocity()"]
        AEF["apply_external_force_torque()"]
    end
    
    subgraph "Domain Randomization (dr/)"
        GF["dr.geom_friction()"]
        BM["dr.body_mass()"]
        JD["dr.joint_damping()"]
        RPG["dr.pd_gains()"]
        REL["dr.effort_limits()"]
    end

    subgraph "Managers (managers/)"
        EM["EventManager"]
        AM["ActionManager"]
        RM["RewardManager"]
    end
    
    RSC & RSU & RSF & RJO -.->|mode='reset'| EM
    PSV & AEF -.->|mode='interval'| EM
    GF & BM & JD & RPG & REL -.->|DR terms| EM
    AM -.->|action_rate_l2| RM
```

**Sources**: [src/mjlab/envs/mdp/events.py:1-192](), [src/mjlab/managers/event_manager.py:1-143](), [src/mjlab/envs/mdp/rewards.py:58-80](), [docs/source/randomization.rst:1-43]()

---

## Reset Event Functions

Reset functions restore entity states to initial or randomized configurations.

### reset_scene_to_default
Resets all entities in the scene to their default states defined in `EntityCfg`.
*   **Floating-base**: Resets root state via `write_root_state_to_sim()` [src/mjlab/envs/mdp/events.py:100]().
*   **Fixed-base mocap**: Resets mocap pose via `write_mocap_pose_to_sim()` [src/mjlab/envs/mdp/events.py:95]().
*   **Articulated**: Resets joints via `write_joint_state_to_sim()` [src/mjlab/envs/mdp/events.py:106-108]().
Automatically applies `env.scene.env_origins` offset [src/mjlab/envs/mdp/events.py:93-99]().

### reset_root_state_uniform
Resets root state with uniform random offsets.
*   **Parameters**: `pose_range` (dict with x, y, z, roll, pitch, yaw) and `velocity_range` [src/mjlab/envs/mdp/events.py:134-137]().
*   **Note**: This is the primary way to position fixed-base robots per-environment. Without this, fixed-base robots stack at (0,0,0) [src/mjlab/envs/mdp/events.py:123-130]().

### reset_root_state_from_flat_patches
Places the entity on a randomly selected flat patch from the terrain.
*   **Logic**: Selects a random flat patch from the terrain for each environment and positions the asset there [src/mjlab/envs/mdp/events.py:193-197]().
*   **Fallback**: Normalizes `env_ids` and uses terrain origin randomization [src/mjlab/envs/mdp/events.py:58-69]().

**Sources**: [src/mjlab/envs/mdp/events.py:44-197]()

---

## Domain Randomization (DR)

Domain randomization modifies MuJoCo model fields per-environment. In `mjlab`, DR is implemented via the `dr` module, which uses the `@requires_model_fields` decorator to ensure `mjwarp` allocates per-world memory for randomized parameters [src/mjlab/managers/event_manager.py:70-97]().

### DR Field Resolution

```mermaid
graph LR
    SEC["SceneEntityCfg"] -->|resolve()| Entity["Entity Object"]
    Entity -->|Indexing| IDS["Global Indices (geom_ids, body_ids, etc.)"]
    IDS -->|Used by| DRFunc["dr.* Functions"]
    DRFunc -->|Write to| SimModel["sim.model.field[env_ids, IDS]"]
```

**Sources**: [src/mjlab/envs/mdp/dr/_core.py:48-149](), [tests/test_domain_randomization.py:100-112]()

### Recomputation Levels
Modifying certain fields requires recomputing derived constants (e.g., mass matrix factorization). The `RecomputeLevel` enum controls this:
*   `none`: No recompute (e.g., `geom_friction`, `dof_damping`) [src/mjlab/managers/event_manager.py:37-38]().
*   `set_const_fixed`: Recomputes `body_subtreemass` [src/mjlab/managers/event_manager.py:40-41]().
*   `set_const_0`: Recomputes inverse weights, tendon lengths, and `qpos0` related constants [src/mjlab/managers/event_manager.py:43-46]().
*   `set_const`: Full recomputation (superset of all lower levels). Use after modifying `body_mass` or `body_ipos` [src/mjlab/managers/event_manager.py:48-51]().

### Core DR Functions
| Function | MuJoCo Field | Description |
| :--- | :--- | :--- |
| `dr.geom_friction` | `geom_friction` | Sliding, torsional, and rolling friction [docs/source/randomization.rst:70-73]() |
| `dr.body_mass` | `body_mass` | Body mass; triggers `set_const` [docs/source/randomization.rst:105-108]() |
| `dr.joint_damping` | `dof_damping` | Passive joint damping [docs/source/randomization.rst:133-136]() |
| `dr.pd_gains` | N/A | Randomizes Kp/Kd for `IdealPdActuator` or builtin actuators [tests/test_events.py:104-108]() |
| `dr.effort_limits` | `actuator_forcerange` | Actuator torque/force limits [tests/test_events.py:109-113]() |
| `dr.mat_rgba` | `mat_rgba` | Material color and texture modulation [src/mjlab/envs/mdp/dr/material.py:20-68]() |

**Sources**: [src/mjlab/managers/event_manager.py:25-66](), [docs/source/randomization.rst:45-154](), [src/mjlab/envs/mdp/dr/material.py:1-189]()

---

## MDP Reward Functions

MDP reward functions compute scalar signals based on the environment state, often penalizing energy consumption or smoothing movement.

### action_rate_l2
Penalizes the rate of change of the actions using L2 squared kernel. It operates on raw policy output before any per-term scale/offset [src/mjlab/envs/mdp/rewards.py:58-66]().

### action_acc_l2
Penalizes the acceleration of actions (second-order difference) to encourage smooth transitions [src/mjlab/envs/mdp/rewards.py:68-79]().

### joint_torques_l2
Penalizes the squared norm of applied actuator forces [src/mjlab/envs/mdp/rewards.py:32-40]().

**Sources**: [src/mjlab/envs/mdp/rewards.py:1-160]()

---

## MDP Helper Utilities

The MDP API includes utilities for math and coordinate transformations used during resets and randomization.

### Coordinate Transforms
*   `quat_apply`: Rotates a vector by a quaternion [src/mjlab/envs/mdp/events.py:13]().
*   `quat_from_euler_xyz`: Converts Euler angles to MuJoCo-style quaternions (wxyz) [src/mjlab/envs/mdp/events.py:14]().
*   `quat_mul`: Composes two quaternions [src/mjlab/envs/mdp/events.py:15]().

### Sampling Utilities
*   `sample_uniform`: Samples from a uniform distribution [src/mjlab/envs/mdp/events.py:16]().
*   `sample_log_uniform`: Samples from a log-uniform distribution, useful for scales [tests/test_domain_randomization.py:195-214]().
*   `sample_gaussian`: Samples from a normal distribution defined by mean and std [tests/test_domain_randomization.py:216-235]().

**Sources**: [src/mjlab/envs/mdp/events.py:12-17](), [tests/test_domain_randomization.py:195-235]()

---

