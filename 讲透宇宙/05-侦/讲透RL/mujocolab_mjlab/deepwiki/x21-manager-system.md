<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Manager System · fetched 2026-12-07 -->

# Manager System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/managers.rst](docs/source/api/managers.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [docs/source/recorders.rst](docs/source/recorders.rst)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/managers/__init__.py](src/mjlab/managers/__init__.py)
- [src/mjlab/managers/command_manager.py](src/mjlab/managers/command_manager.py)
- [src/mjlab/managers/curriculum_manager.py](src/mjlab/managers/curriculum_manager.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/managers/manager_base.py](src/mjlab/managers/manager_base.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/managers/observation_manager.py](src/mjlab/managers/observation_manager.py)
- [src/mjlab/managers/recorder_manager.py](src/mjlab/managers/recorder_manager.py)
- [src/mjlab/managers/reward_manager.py](src/mjlab/managers/reward_manager.py)
- [src/mjlab/managers/scene_entity_config.py](src/mjlab/managers/scene_entity_config.py)
- [src/mjlab/managers/termination_manager.py](src/mjlab/managers/termination_manager.py)
- [src/mjlab/tasks/manipulation/lift_cube_env_cfg.py](src/mjlab/tasks/manipulation/lift_cube_env_cfg.py)
- [src/mjlab/tasks/tracking/mdp/commands.py](src/mjlab/tasks/tracking/mdp/commands.py)
- [src/mjlab/tasks/velocity/mdp/velocity_command.py](src/mjlab/tasks/velocity/mdp/velocity_command.py)
- [src/mjlab/utils/noise/noise_cfg.py](src/mjlab/utils/noise/noise_cfg.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [tests/test_curriculum_manager.py](tests/test_curriculum_manager.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_manager_config_immutability.py](tests/test_manager_config_immutability.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_observation_manager.py](tests/test_observation_manager.py)
- [tests/test_observation_noise.py](tests/test_observation_noise.py)
- [tests/test_recorder_manager.py](tests/test_recorder_manager.py)
- [tests/test_rewards.py](tests/test_rewards.py)
- [tests/test_scene_entity_config.py](tests/test_scene_entity_config.py)

</details>



## Purpose and Scope

The Manager System provides a **modular, term-based framework** for defining Markov Decision Process (MDP) components in reinforcement learning environments. Each manager handles one aspect of the MDP: observations, rewards, terminations, events, curriculum, metrics, or recording. This system enables users to compose complex environment behaviors by combining independent, reusable term functions.

The system is designed to work with the `ManagerBasedRlEnv`, which orchestrates these managers to drive the simulation loop. [src/mjlab/envs/manager_based_rl_env.py:166-183]()

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:114-132](), [src/mjlab/managers/manager_base.py:11-12]()

---

## Overview

The Manager System decomposes environment behavior into **specialized managers**, each responsible for computing a specific aspect of the MDP. The system follows a "Manager-Term" pattern where a manager orchestrates multiple "terms" (individual functions or classes).

| Manager | Computes | Output Type | Primary Role |
|---------|----------|-------------|--------------|
| `ActionManager` | Control signals | `Tensor` | Maps policy output to actuators |
| `ObservationManager` | State observations | `dict[str, Tensor]` | Input for RL policies |
| `RewardManager` | Scalar rewards | `Tensor` | Training signal |
| `TerminationManager` | Done flags | `Tensor` (bool) | Episode boundaries |
| `EventManager` | Env modifications | None | DR and Resets |
| `CommandManager` | Task targets | `dict[str, Tensor]` | Goal generation |
| `CurriculumManager` | Difficulty state | `dict[str, Any]` | Adaptive training |
| `MetricsManager` | Custom logs | `dict[str, Tensor]` | Episode statistics |
| `RecorderManager` | Rollout data | None | Data collection |

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:13-37](), [src/mjlab/envs/manager_based_rl_env.py:73-132](), [src/mjlab/managers/observation_manager.py:115-122](), [src/mjlab/managers/reward_manager.py:30-49](), [src/mjlab/managers/termination_manager.py:26-32](), [src/mjlab/managers/metrics_manager.py:39-46]()

---

## Architecture

### Manager Base Classes

```mermaid
classDiagram
    class ManagerBase {
        <<abstract>>
        +_env: ManagerBasedRlEnv
        +num_envs: int
        +device: str
        +active_terms: list~str~
        +reset(env_ids) dict
        #_prepare_terms()* void
        #_resolve_common_term_cfg(term_name, term_cfg) void
    }
    
    class ObservationManager {
        +cfg: dict~str, ObservationGroupCfg~
        +compute(update_history) dict
        -_group_obs_dim: dict
    }
    
    class RewardManager {
        +cfg: dict~str, RewardTermCfg~
        +compute(dt) Tensor
        -_reward_buf: Tensor
        -_episode_sums: dict
    }
    
    class MetricsManager {
        +cfg: dict~str, MetricsTermCfg~
        +compute() void
        +compute_substep() void
        -_episode_sums: dict
    }
    
    class TerminationManager {
        +cfg: dict~str, TerminationTermCfg~
        +dones: Tensor
        +compute() Tensor
    }
    
    ManagerBase <|-- ObservationManager
    ManagerBase <|-- RewardManager
    ManagerBase <|-- TerminationManager
    ManagerBase <|-- MetricsManager
```

**`ManagerBase`** provides the common interface and lifecycle methods:
- **`_prepare_terms()`**: Abstract method implemented by child classes to parse configuration dictionaries. [src/mjlab/managers/manager_base.py:11-12]()
- **`_resolve_common_term_cfg()`**: Resolves `SceneEntityCfg` references and instantiates class-based terms. [src/mjlab/managers/metrics_manager.py:181-189]()
- **`reset()`**: Called when environments reset; returns logging info for the current step. [src/mjlab/managers/metrics_manager.py:107-133]()

**Sources:** [src/mjlab/managers/reward_manager.py:30-176](), [src/mjlab/managers/metrics_manager.py:39-175]()

---

### Configuration Immutability

The system uses a deep-copy strategy to prevent cross-contamination between different environment instances or observation groups.

```mermaid
graph TB
    subgraph "Natural Language Space (User Config)"
        A["RewardTermCfg: 'joint_pos_limits'"]
        B["ObservationGroupCfg: 'actor'"]
    end
    
    subgraph "Code Entity Space (Manager Logic)"
        C["ManagerBasedRlEnvCfg.rewards"]
        D["ManagerBasedRlEnvCfg.observations"]
        E["RewardManager._prepare_terms()"]
        F["ObservationManager._prepare_terms()"]
        G["deepcopy(cfg)"]
    end
    
    A --> C
    B --> D
    C --> E
    D --> F
    E --> G
    F --> G
```

**Sources:** [src/mjlab/managers/reward_manager.py:65-66](), [src/mjlab/managers/observation_manager.py:124-125](), [src/mjlab/managers/metrics_manager.py:57-58]()

---

## Core Managers

### ObservationManager

**Purpose:** Computes observation tensors organized into groups (e.g., "actor", "critic").

**Processing Pipeline:** `compute` → `noise` → `clip` → `scale` → `delay` → `history`. [src/mjlab/managers/observation_manager.py:19-24]()

- **Delay Modeling**: `delay_min_lag` and `delay_max_lag` simulate sensor latency by sampling lag from a uniform range. [src/mjlab/managers/observation_manager.py:35-41]()
- **History**: `history_length` provides temporal context by stacking past observations. [src/mjlab/managers/observation_manager.py:57-65]()
- **Corruption**: `enable_corruption` toggle allows disabling noise during evaluation while keeping it for training. [src/mjlab/managers/observation_manager.py:87-89]()
- **NaN Policy**: Supports `disabled`, `warn`, `sanitize`, or `error` policies for handling invalid values. [src/mjlab/managers/observation_manager.py:100-107]()

**Sources:** [src/mjlab/managers/observation_manager.py:17-113](), [src/mjlab/managers/observation_manager.py:123-148]()

### RewardManager

**Purpose:** Aggregates weighted reward terms into a single scalar signal.

- **Scaling**: By default, rewards are multiplied by `dt` to normalize cumulative rewards across simulation frequencies. [src/mjlab/envs/manager_based_rl_env.py:157-163]()
- **NaN Guarding**: Corrupted physics states (NaN/Inf) are typically handled to prevent policy crashes. [src/mjlab/envs/manager_based_rl_env.py:98-100]()
- **Class-based Rewards**: Supports stateful rewards (e.g., tracking air time) via classes with `reset()` methods. [tests/test_rewards.py:46-62]()

**Sources:** [src/mjlab/managers/reward_manager.py:30-133](), [tests/test_rewards.py:125-142]()

### MetricsManager

**Purpose:** Logs per-step values as episode averages without affecting the training gradient.

- **Aggregation Modes**: Supports `"mean"` (default) for averages, `"last"` for reporting final episode values, and `"max"` for peak values. [src/mjlab/managers/metrics_manager.py:27-36](), [src/mjlab/managers/metrics_manager.py:116-126]()
- **Substep Averaging**: If `per_substep=True`, the term is evaluated inside the physics decimation loop via `compute_substep()` for high-frequency tracking. [src/mjlab/managers/metrics_manager.py:35-36](), [src/mjlab/managers/metrics_manager.py:135-146]()

**Sources:** [src/mjlab/managers/metrics_manager.py:18-46](), [src/mjlab/managers/metrics_manager.py:147-166]()

### TerminationManager

**Purpose:** Computes boolean done signals.

- **Truncation vs. Termination**: Distinguishes between environment failure (termination) and artificial time limits (truncation) for bootstrapping. [src/mjlab/envs/manager_based_rl_env.py:134-142]()
- **Episode Length**: `episode_length_s` defines the time-out boundary. [src/mjlab/envs/manager_based_rl_env.py:107-112]()

**Sources:** [src/mjlab/managers/termination_manager.py:26-32](), [src/mjlab/envs/manager_based_rl_env.py:117-119]()

---

## Advanced Managers

### ActionManager
Maps the raw policy output to actuator commands. It handles configuration of action terms that control specific entities. [src/mjlab/envs/manager_based_rl_env.py:78-80]()

### EventManager
Orchestrates environment modifications across different modes:
- **`startup`**: One-time setup (e.g., initial parameter randomization). [src/mjlab/managers/event_manager.py:109-111]()
- **`reset`**: Initial state randomization per episode. [src/mjlab/managers/event_manager.py:113-115]()
- **`interval`**: Periodic randomization during an episode. [src/mjlab/managers/event_manager.py:116-118]()
- **`step`**: Every environment step (e.g., applying persistent forces). [src/mjlab/managers/event_manager.py:120-122]()

**Sources:** [src/mjlab/managers/event_manager.py:100-143](), [src/mjlab/envs/mdp/events.py:71-110]()

### CurriculumManager
Adjusts task parameters based on agent performance or training steps.
- **Stateful tracking**: Maintains `_curriculum_state` for logging. [src/mjlab/managers/curriculum_manager.py:47-50]()
- **Null Pattern**: Uses `NullCurriculumManager` to avoid overhead when curriculum is disabled. [src/mjlab/managers/curriculum_manager.py:132-156]()

**Sources:** [src/mjlab/managers/curriculum_manager.py:29-118]()

---

## Data Flow Diagram

```mermaid
graph TD
    subgraph "Natural Language Space"
        Target["Target Velocity"]
        Penalty["Joint Torque Penalty"]
        Obs["Joint Position Obs"]
    end

    subgraph "Code Entity Space"
        CmdM["CommandManager.command"]
        RewM["RewardManager.compute()"]
        ObsM["ObservationManager.compute()"]
        Sim["Simulation.data"]
        ActM["ActionManager"]
    end

    Target --> CmdM
    Penalty --> RewM
    Obs --> ObsM
    
    Sim -- "qpos/qvel" --> ObsM
    Sim -- "qfrc_actuator" --> RewM
    CmdM -- "velocity_target" --> RewM
    ObsM -- "Tensor" --> Policy["RL Policy"]
    Policy -- "Raw Action" --> ActM
    ActM -- "Processed Command" --> Sim
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:166-189](), [src/mjlab/tasks/velocity/mdp/velocity_command.py:58-60](), [tests/test_rewards.py:207-213](), [src/mjlab/managers/observation_manager.py:115-122]()

---

