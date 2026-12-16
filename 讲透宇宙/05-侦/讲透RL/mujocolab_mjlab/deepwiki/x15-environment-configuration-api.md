<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Environment Configuration API · fetched 2026-12-07 -->

# Environment Configuration API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/managers.rst](docs/source/api/managers.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [docs/source/recorders.rst](docs/source/recorders.rst)
- [src/mjlab/envs/__init__.py](src/mjlab/envs/__init__.py)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/envs/types.py](src/mjlab/envs/types.py)
- [src/mjlab/managers/__init__.py](src/mjlab/managers/__init__.py)
- [src/mjlab/managers/manager_base.py](src/mjlab/managers/manager_base.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/managers/observation_manager.py](src/mjlab/managers/observation_manager.py)
- [src/mjlab/managers/recorder_manager.py](src/mjlab/managers/recorder_manager.py)
- [src/mjlab/managers/reward_manager.py](src/mjlab/managers/reward_manager.py)
- [src/mjlab/managers/termination_manager.py](src/mjlab/managers/termination_manager.py)
- [src/mjlab/rl/__init__.py](src/mjlab/rl/__init__.py)
- [src/mjlab/scene/__init__.py](src/mjlab/scene/__init__.py)
- [src/mjlab/sim/__init__.py](src/mjlab/sim/__init__.py)
- [src/mjlab/utils/noise/noise_cfg.py](src/mjlab/utils/noise/noise_cfg.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [tests/test_manager_config_immutability.py](tests/test_manager_config_immutability.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_observation_manager.py](tests/test_observation_manager.py)
- [tests/test_observation_noise.py](tests/test_observation_noise.py)
- [tests/test_recorder_manager.py](tests/test_recorder_manager.py)
- [tests/test_rewards.py](tests/test_rewards.py)

</details>



## Purpose and Scope

This page documents the configuration classes used to define RL environment behavior in mjlab. These classes provide a declarative API for specifying MDP components (observations, actions, rewards, events, terminations, commands, curriculum, and metrics) that are processed by the manager system.

The configuration system is designed for high-throughput, GPU-accelerated simulation, leveraging a "term-based composition" pattern where complex behaviors are built from modular, reusable functions.

---

## Configuration Architecture

The environment configuration system follows a **term-based composition pattern** where each aspect of the MDP is defined as a dictionary of individual terms. Each term specifies a function to call and its parameters.

### ManagerBasedRlEnvCfg Structure

Title: Manager-Based Environment Configuration Hierarchy
```mermaid
graph TB
    subgraph "ManagerBasedRlEnvCfg"
        SCENE["scene: SceneCfg"]
        OBS["observations: dict[str, ObservationGroupCfg]"]
        ACT["actions: dict[str, ActionTermCfg]"]
        REW["rewards: dict[str, RewardTermCfg]"]
        EVT["events: dict[str, EventTermCfg]"]
        TERM["terminations: dict[str, TerminationTermCfg]"]
        CMD["commands: dict[str, CommandTermCfg]"]
        CURR["curriculum: dict[str, CurriculumTermCfg]"]
        MET["metrics: dict[str, MetricsTermCfg]"]
        REC["recorders: dict[str, RecorderTermCfg]"]
        VIEW["viewer: ViewerConfig"]
        SIM["sim: SimulationCfg"]
        META["decimation: int<br/>episode_length_s: float"]
    end
    
    OBS --> OBSGRP["ObservationGroupCfg"]
    OBSGRP --> OBSTERMS["terms: dict[str, ObservationTermCfg]"]
    
    REW --> REWTERM["RewardTermCfg"]
    REWTERM --> REWFUNC["func: Any<br/>params: dict<br/>weight: float"]
    
    EVT --> EVTTERM["EventTermCfg"]
    EVTTERM --> EVTMODE["mode: 'reset' | 'interval' | 'startup'<br/>func: Any<br/>params: dict"]
    
    TERM --> TERMTERM["TerminationTermCfg"]
    TERMTERM --> TERMFUNC["func: Any<br/>params: dict<br/>time_out: bool"]
    
    MET --> METTERM["MetricsTermCfg"]
    METTERM --> METFUNC["func: Any<br/>per_substep: bool<br/>reduce: 'mean' | 'last' | 'max'"]

    REC --> RECTERM["RecorderTermCfg"]
    RECTERM --> RECFUNC["func: type[RecorderTerm]"]
    
    style SCENE fill:none
    style OBS fill:none
    style ACT fill:none
    style REW fill:none
    style EVT fill:none
    style TERM fill:none
    style MET fill:none
    style REC fill:none
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-164](), [src/mjlab/managers/metrics_manager.py:18-36](), [src/mjlab/managers/recorder_manager.py:18-25]()

---

## Core Configuration Classes

### ManagerBasedRlEnvCfg

The top-level configuration class that aggregates all MDP component definitions. The environment step duration is defined as `sim.mujoco.timestep * decimation` [src/mjlab/envs/manager_based_rl_env.py:59-61]().

| Field | Type | Description |
|-------|------|-------------|
| `scene` | `SceneCfg` | Scene configuration with entities, terrain, sensors [src/mjlab/envs/manager_based_rl_env.py:69-71]() |
| `observations` | `dict[str, ObservationGroupCfg]` | Observation groups (e.g., "actor", "critic") [src/mjlab/envs/manager_based_rl_env.py:73-76]() |
| `actions` | `dict[str, ActionTermCfg]` | Action terms defining control interface [src/mjlab/envs/manager_based_rl_env.py:78-80]() |
| `rewards` | `dict[str, RewardTermCfg]` | Reward terms with weights [src/mjlab/envs/manager_based_rl_env.py:114-115]() |
| `events` | `dict[str, EventTermCfg]` | Event terms for resets, randomization [src/mjlab/envs/manager_based_rl_env.py:82-92]() |
| `terminations` | `dict[str, TerminationTermCfg]` | Termination conditions [src/mjlab/envs/manager_based_rl_env.py:117-119]() |
| `metrics` | `dict[str, MetricsTermCfg]` | Custom metric terms for logging per-step values [src/mjlab/envs/manager_based_rl_env.py:127-128]() |
| `recorders` | `dict[str, RecorderTermCfg]` | Stateful recorders for data logging [src/mjlab/envs/manager_based_rl_env.py:130-132]() |
| `sim` | `SimulationCfg` | Simulation parameters [src/mjlab/envs/manager_based_rl_env.py:98-100]() |
| `decimation` | `int` | Physics steps per environment step [src/mjlab/envs/manager_based_rl_env.py:65-67]() |
| `scale_rewards_by_dt` | `bool` | Multiply rewards by step duration (default: True) [src/mjlab/envs/manager_based_rl_env.py:157-163]() |
| `is_finite_horizon` | `bool` | Whether task has a finite or infinite horizon [src/mjlab/envs/manager_based_rl_env.py:134-142]() |

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-164]()

---

### ManagerTermBaseCfg

All term configuration classes inherit from `ManagerTermBaseCfg`, which provides a unified interface for defining callables [src/mjlab/managers/manager_base.py:18-24]().

| Field | Type | Description |
|-------|------|-------------|
| `func` | `Any` | Function or class to compute term value [src/mjlab/managers/manager_base.py:56-58]() |
| `params` | `dict[str, Any]` | Parameters passed to `func` when called [src/mjlab/managers/manager_base.py:60-61]() |

The `func` field supports two patterns:
1. **Function-based**: Simple stateless computations where `func` is a callable receiving the environment [src/mjlab/managers/manager_base.py:27-31]().
2. **Class-based**: `func` is a class instantiated with `(cfg, env)`. The instance must be callable. If the class has a `reset` method, it is automatically called during environment resets [src/mjlab/managers/manager_base.py:33-52]().

**Sources:** [src/mjlab/managers/manager_base.py:18-63](), [src/mjlab/managers/reward_manager.py:174-175]()

---

## Observation Configuration

### ObservationGroupCfg

Defines a group of observations. Groups typically separate data for different consumers, such as an "actor" for the policy and a "critic" for the value function [src/mjlab/managers/observation_manager.py:69-75]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `terms` | `dict[str, ObservationTermCfg]` | - | Dictionary mapping names to configurations [src/mjlab/managers/observation_manager.py:77-78]() |
| `concatenate_terms` | `bool` | `True` | Concatenate all terms into a single tensor [src/mjlab/managers/observation_manager.py:80-82]() |
| `enable_corruption` | `bool` | `False` | Apply noise during training (Domain Randomization) [src/mjlab/managers/observation_manager.py:87-89]() |
| `nan_policy` | `Literal` | `"disabled"` | Handling for NaN/Inf values: `warn`, `sanitize`, `error` [src/mjlab/managers/observation_manager.py:100-107]() |
| `history_length` | `int \| None` | `None` | Group-level history override [src/mjlab/managers/observation_manager.py:91-94]() |

**Sources:** [src/mjlab/managers/observation_manager.py:69-114]()

---

### ObservationTermCfg

Defines a single observation term with a processing pipeline: `compute → noise → clip → scale → delay → history` [src/mjlab/managers/observation_manager.py:18-24]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `noise` | `NoiseCfg \| None` | `None` | Noise model to apply [src/mjlab/managers/observation_manager.py:26-27]() |
| `clip` | `tuple[float, float]` | `None` | Clipping range [src/mjlab/managers/observation_manager.py:29-30]() |
| `scale` | `float \| Tensor` | `None` | Scaling factor [src/mjlab/managers/observation_manager.py:32-33]() |
| `delay_min_lag` | `int` | `0` | Minimum lag in environment steps [src/mjlab/managers/observation_manager.py:35-37]() |
| `history_length` | `int` | `0` | Number of past observations to retain [src/mjlab/managers/observation_manager.py:57-58]() |
| `flatten_history_dim`| `bool` | `True` | Flatten history into feature dimension [src/mjlab/managers/observation_manager.py:60-65]() |

**Sources:** [src/mjlab/managers/observation_manager.py:18-67]()

---

## Reward and Metric Configuration

### RewardTermCfg

Defines a reward term with an associated weight. The `RewardManager` aggregates these terms, optionally scaling by `dt` to normalize across frequencies [src/mjlab/managers/reward_manager.py:33-49]().

| Field | Type | Description |
|-------|------|-------------|
| `func` | `Any` | Callable computing the reward value [src/mjlab/managers/reward_manager.py:23-24]() |
| `weight` | `float` | Weight multiplier for this term [src/mjlab/managers/reward_manager.py:26-27]() |

**Sources:** [src/mjlab/managers/reward_manager.py:19-28]()

### MetricsTermCfg

Metrics are used for logging custom values as episode averages. Unlike rewards, they have no weight or `dt` scaling [src/mjlab/managers/metrics_manager.py:40-46]().

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `per_substep` | `bool` | `False` | Evaluate once per physics substep inside decimation loop [src/mjlab/managers/metrics_manager.py:23-26]() |
| `reduce` | `Literal` | `"mean"` | Aggregation mode: `"mean"`, `"last"`, or `"max"` [src/mjlab/managers/metrics_manager.py:27-32]() |

**Sources:** [src/mjlab/managers/metrics_manager.py:18-36]()

---

## Recorder Configuration

### RecorderTermCfg

Defines a stateful recorder term. Recorders must be class-based (subclasses of `RecorderTerm`) to manage state like file handles [src/mjlab/managers/recorder_manager.py:18-24]().

| Lifecycle Method | Purpose |
|------------------|---------|
| `record_pre_reset` | Capture terminal transition `(obs_t, action_t, reward_t)` before reset [src/mjlab/managers/recorder_manager.py:69-91]() |
| `record_post_reset`| Initialize per-episode state or record initial observation [src/mjlab/managers/recorder_manager.py:94-111]() |
| `record_post_step` | Record data at the end of every environment step [src/mjlab/managers/recorder_manager.py:113-124]() |
| `close` | Finalize output and release resources [src/mjlab/managers/recorder_manager.py:126-129]() |

**Sources:** [src/mjlab/managers/recorder_manager.py:18-137]()

---

## Noise Configuration

Noise models are used to corrupt observations for domain randomization.

Title: Noise Configuration Hierarchy and Operations
```mermaid
graph LR
    subgraph "Noise Types"
        CONST["ConstantNoiseCfg"]
        UNIF["UniformNoiseCfg"]
        GAUSS["GaussianNoiseCfg"]
    end
    
    subgraph "Operations"
        ADD["'add'"]
        SCALE["'scale'"]
        ABS["'abs'"]
    end
    
    CONST --> ADD
    UNIF --> SCALE
    GAUSS --> ABS
```

### Noise Parameter Types
- **Scalar**: Applies the same noise value to all components of an observation.
- **Tuple**: Applies per-dimension noise values [src/mjlab/utils/noise/noise_cfg.py:13]().

### Available Noise Classes
- **`ConstantNoiseCfg`**: Applies a fixed `bias` [src/mjlab/utils/noise/noise_cfg.py:44-59]().
- **`UniformNoiseCfg`**: Samples noise from `[n_min, n_max]` [src/mjlab/utils/noise/noise_cfg.py:62-87]().
- **`GaussianNoiseCfg`**: Samples noise from `N(mean, std)` [src/mjlab/utils/noise/noise_cfg.py:90-114]().

**Sources:** [src/mjlab/utils/noise/noise_cfg.py:17-114]()

---

## Configuration Data Flow

The following diagram maps configuration entities to their corresponding manager logic.

Title: Mapping Configuration Space to Logic Space
```mermaid
graph TD
    subgraph "Configuration Space (Code Entities)"
        RL_CFG["ManagerBasedRlEnvCfg"]
        TERM_CFG["ManagerTermBaseCfg"]
        OBS_GRP_CFG["ObservationGroupCfg"]
        REC_CFG["RecorderTermCfg"]
    end

    subgraph "Logic Space (Implementation)"
        ENV["ManagerBasedRlEnv"]
        MGR_BASE["ManagerBase"]
        OBS_MGR["ObservationManager"]
        REW_MGR["RewardManager"]
        REC_MGR["RecorderManager"]
    end

    RL_CFG -- "defines" --> ENV
    TERM_CFG -- "base for" --> MGR_BASE
    OBS_GRP_CFG -- "configures" --> OBS_MGR
    REC_CFG -- "configures" --> REC_MGR
    
    MGR_BASE -- "instantiates" --> FUNC["term_cfg.func"]
    
    ENV -- "initializes" --> OBS_MGR
    ENV -- "initializes" --> REW_MGR
    ENV -- "initializes" --> REC_MGR
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:177-200](), [src/mjlab/managers/manager_base.py:131-150](), [src/mjlab/managers/recorder_manager.py:151-154]()

---

## Implementation Details

### Validation
Managers validate that every term function returns a tensor of shape `(num_envs, ...)` matching the expected dimensions. If a term returns an incorrect shape, a `ValueError` is raised during `compute()` to prevent silent broadcasting errors [src/mjlab/managers/manager_base.py:124-130]().

### NaN Policy
- **Rewards**: `RewardManager` automatically converts `NaN` or `Inf` values resulting from corrupted physics states to `0.0` [src/mjlab/managers/reward_manager.py:128-130]().
- **Observations**: `ObservationManager` provides configurable `nan_policy` (disabled, warn, sanitize, error) to handle numerical instability [src/mjlab/managers/observation_manager.py:100-107]().

### Caching
`NoiseCfg` implementations use a `_tensor_cache` to store converted tensors keyed by device string, ensuring that noise parameters are only moved to the GPU once [src/mjlab/utils/noise/noise_cfg.py:22-36]().

**Sources:** [src/mjlab/managers/manager_base.py:124-130](), [src/mjlab/managers/reward_manager.py:128-130](), [src/mjlab/managers/observation_manager.py:100-107](), [src/mjlab/utils/noise/noise_cfg.py:22-36]()

---

