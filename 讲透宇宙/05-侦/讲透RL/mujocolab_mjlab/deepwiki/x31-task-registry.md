<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Task Registry · fetched 2026-12-07 -->

# Task Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [src/mjlab/asset_zoo/robots/__init__.py](src/mjlab/asset_zoo/robots/__init__.py)
- [src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py](src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py)
- [src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml](src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml)
- [src/mjlab/asset_zoo/robots/unitree_go1/go1_constants.py](src/mjlab/asset_zoo/robots/unitree_go1/go1_constants.py)
- [src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml](src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml)
- [src/mjlab/envs/mdp/observations.py](src/mjlab/envs/mdp/observations.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/sensor/__init__.py](src/mjlab/sensor/__init__.py)
- [src/mjlab/tasks/registry.py](src/mjlab/tasks/registry.py)
- [src/mjlab/tasks/tracking/config/g1/__init__.py](src/mjlab/tasks/tracking/config/g1/__init__.py)
- [src/mjlab/tasks/tracking/config/g1/env_cfgs.py](src/mjlab/tasks/tracking/config/g1/env_cfgs.py)
- [src/mjlab/tasks/tracking/tracking_env_cfg.py](src/mjlab/tasks/tracking/tracking_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/__init__.py](src/mjlab/tasks/velocity/config/g1/__init__.py)
- [src/mjlab/tasks/velocity/config/go1/__init__.py](src/mjlab/tasks/velocity/config/go1/__init__.py)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_g1_constants.py](tests/test_g1_constants.py)
- [tests/test_go1_constants.py](tests/test_go1_constants.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_projected_gravity_sensor.py](tests/test_projected_gravity_sensor.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)

</details>



The Task Registry is a centralized system for registering and managing task configurations in mjlab. It maps unique task identifiers to their associated environment configurations, RL configurations, and optional custom runner classes. The registry enables dynamic task loading for training, evaluation, and deployment workflows.

For information about defining tasks and their configurations, see [Task System](#3.6). For details about training workflows that use the registry, see [Training Workflows](#4.1).

---

## Overview

The task registry serves as the single source of truth for all available tasks in mjlab. Each registered task consists of:

- **Task ID**: A unique identifier string (e.g., `"Mjlab-Velocity-Rough-Unitree-Go1"`) [[src/mjlab/tasks/velocity/config/g1/__init__.py:11]()]
- **Environment Configuration**: A `ManagerBasedRlEnvCfg` instance for training mode [[src/mjlab/tasks/registry.py:12]()]
- **Play Environment Configuration**: A separate `ManagerBasedRlEnvCfg` for evaluation/playback [[src/mjlab/tasks/registry.py:13]()]
- **RL Configuration**: A `RslRlOnPolicyRunnerCfg` instance with training hyperparameters [[src/mjlab/tasks/registry.py:14]()]
- **Custom Runner Class**: An optional custom `OnPolicyRunner` subclass for specialized training logic [[src/mjlab/tasks/registry.py:15]()]

The registry automatically handles deep copying of configurations to prevent mutation of registered instances, ensuring that multiple experiments can safely modify configurations without affecting the registry.

**Sources:** [[src/mjlab/tasks/registry.py:1-72]()]

---

## Registry Structure

### Task Configuration Dataclass

The `_TaskCfg` dataclass encapsulates all components needed to define a task:

```python
@dataclass
class _TaskCfg:
  env_cfg: ManagerBasedRlEnvCfg
  play_env_cfg: ManagerBasedRlEnvCfg
  rl_cfg: RslRlOnPolicyRunnerCfg
  runner_cls: type | None
```
[[src/mjlab/tasks/registry.py:11-16]()]

| Field | Type | Purpose |
|-------|------|---------|
| `env_cfg` | `ManagerBasedRlEnvCfg` | Training environment configuration with full observations, randomization, and events |
| `play_env_cfg` | `ManagerBasedRlEnvCfg` | Evaluation environment configuration, typically with simplified observations and no randomization |
| `rl_cfg` | `RslRlOnPolicyRunnerCfg` | RL algorithm hyperparameters (learning rates, epochs, batch sizes, etc.) |
| `runner_cls` | `type \| None` | Optional custom runner class; defaults to `OnPolicyRunner` if `None` |

### Registry Dictionary

The registry is implemented as a module-level private dictionary:

```python
_REGISTRY: dict[str, _TaskCfg] = {}
```
[[src/mjlab/tasks/registry.py:19]()]

This dictionary maps task ID strings to `_TaskCfg` instances. It is populated when task definition modules are imported.

**Sources:** [[src/mjlab/tasks/registry.py:10-19]()]

---

## Registering Tasks

### Registration Function

Tasks are registered using the `register_mjlab_task()` function:

Title: Task Registration Data Flow
```mermaid
graph LR
    TaskDef["Task Definition Module"] --> RegFunc["register_mjlab_task()"]
    RegFunc --> Validate["Validate task_id uniqueness"]
    Validate --> Store["Store in _REGISTRY"]
    
    subgraph "Input Parameters"
        TaskID["task_id: str"]
        EnvCfg["env_cfg: ManagerBasedRlEnvCfg"]
        PlayCfg["play_env_cfg: ManagerBasedRlEnvCfg"]
        RlCfg["rl_cfg: RslRlOnPolicyRunnerCfg"]
        RunnerCls["runner_cls: type | None"]
    end
    
    TaskID --> RegFunc
    EnvCfg --> RegFunc
    PlayCfg --> RegFunc
    RlCfg --> RegFunc
    RunnerCls --> RegFunc
```

**Registration Process**

The registration function performs the following steps:

1. **Validation**: Checks if the task ID is already registered; raises `ValueError` if duplicate [[src/mjlab/tasks/registry.py:33-34]()]
2. **Storage**: Creates a `_TaskCfg` instance and stores it in `_REGISTRY` with the task ID as key [[src/mjlab/tasks/registry.py:35-40]()]

**Error Handling**

If a task ID is already registered, the function raises:
```python
ValueError(f"Task '{task_id}' is already registered")
```
[[src/mjlab/tasks/registry.py:34]()]

**Sources:** [[src/mjlab/tasks/registry.py:22-40]()]

---

## Loading Configurations

The registry provides three loader functions that return deep copies of registered configurations:

### Environment Configuration Loader

```python
def load_env_cfg(task_name: str, play: bool = False) -> ManagerBasedRlEnvCfg
```

Returns the environment configuration for training (`play=False`) or evaluation (`play=True`). The function performs a deep copy to prevent mutation of the registry. [[src/mjlab/tasks/registry.py:43-56]()]

**Parameters:**
- `task_name`: Task ID string
- `play`: If `True`, returns `play_env_cfg`; otherwise returns `env_cfg`

### RL Configuration Loader

```python
def load_rl_cfg(task_name: str) -> RslRlOnPolicyRunnerCfg
```

Returns a deep copy of the RL configuration containing training hyperparameters. [[src/mjlab/tasks/registry.py:59-65]()]

### Runner Class Loader

```python
def load_runner_cls(task_name: str) -> type | None
```

Returns the custom runner class if registered, or `None` if the default `OnPolicyRunner` should be used. This is the only loader that does not return a copy, as classes are immutable. [[src/mjlab/tasks/registry.py:68-71]()]

Title: Config Loading Pattern
```mermaid
graph TB
    Registry["_REGISTRY[task_id]"]
    TaskCfg["_TaskCfg instance"]
    
    Registry --> TaskCfg
    
    LoadEnv["load_env_cfg(task_id, play=False)"] --> CopyEnv["deepcopy(env_cfg)"]
    LoadPlay["load_env_cfg(task_id, play=True)"] --> CopyPlay["deepcopy(play_env_cfg)"]
    LoadRL["load_rl_cfg(task_id)"] --> CopyRL["deepcopy(rl_cfg)"]
    LoadRunner["load_runner_cls(task_id)"] --> ReturnRunner["Return runner_cls (no copy)"]
    
    TaskCfg --> LoadEnv
    TaskCfg --> LoadPlay
    TaskCfg --> LoadRL
    TaskCfg --> LoadRunner
```

**Sources:** [[src/mjlab/tasks/registry.py:43-71]()]

---

## Robot-Specific Configurations

The registry is typically populated by importing robot-specific configuration modules. These modules define the physical constants, actuator parameters, and initial states for specific platforms.

### Unitree G1 (Humanoid)
The G1 configuration utilizes a complex set of actuators (5020, 7520, 4010) with calculated reflected inertia and stiffness values [[src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py:35-178]()]. It defines multiple keyframes like `HOME_KEYFRAME` and `KNEES_BENT_KEYFRAME` [[src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py:184-211]()]. The `get_g1_robot_cfg()` function returns a fresh `EntityCfg` including the `G1_ARTICULATION` and `FULL_COLLISION` specs [[src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py:264-272]()].

### Unitree Go1 (Quadruped)
The Go1 configuration defines `HIP_ACTUATOR` and `KNEE_ACTUATOR` with specific gear ratios (6 and 9 respectively) [[src/mjlab/asset_zoo/robots/unitree_go1/go1_constants.py:37-49]()]. It uses a `FULL_COLLISION` configuration that hardens geoms and configures specific foot friction with `condim=6` [[src/mjlab/asset_zoo/robots/unitree_go1/go1_constants.py:111-119]()].

**Sources:** [[src/mjlab/asset_zoo/robots/unitree_g1/g1_constants.py:1-272]()], [[src/mjlab/asset_zoo/robots/unitree_go1/go1_constants.py:1-145]()]

---

## Task Naming Conventions

Task IDs follow a hierarchical naming convention to indicate task type, terrain, and robot:

```
Mjlab-{TaskType}-{Terrain}-{Robot}
```

**Components:**

| Component | Description | Examples |
|-----------|-------------|----------|
| Prefix | Always `"Mjlab-"` | `Mjlab-` |
| Task Type | Type of control task | `Velocity`, `Tracking` |
| Terrain | Terrain configuration | `Flat`, `Rough` |
| Robot | Robot model | `Unitree-Go1`, `Unitree-G1` |

**Example Task IDs:**
- `"Mjlab-Velocity-Rough-Unitree-G1"` [[src/mjlab/tasks/velocity/config/g1/__init__.py:11]()]
- `"Mjlab-Tracking-Flat-Unitree-G1"` [[src/mjlab/tasks/tracking/config/g1/__init__.py:8]()]
- `"Mjlab-Tracking-Flat-Unitree-G1-No-State-Estimation"` [[src/mjlab/tasks/tracking/config/g1/__init__.py:16]()]

**Sources:** [[src/mjlab/tasks/velocity/config/g1/__init__.py:10-25]()], [[src/mjlab/tasks/tracking/config/g1/__init__.py:7-21]()]

---

## Custom Runner Classes

Tasks can specify custom runner classes that extend `OnPolicyRunner` to implement specialized training logic.

### Runner Class Examples

**Velocity Task Runner**
The `VelocityOnPolicyRunner` is used for velocity tracking tasks [[src/mjlab/tasks/velocity/config/g1/__init__.py:2]()].

**Tracking Task Runner**
The `MotionTrackingOnPolicyRunner` is used for motion mimicry tasks [[src/mjlab/tasks/tracking/config/g1/__init__.py:2]()].

Title: Natural Language to Code Entity Space (Runners)
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        TrainingLogic["Training & Checkpointing Logic"]
        MotionMimic["Motion Mimicry Specialized Training"]
        VelControl["Velocity Control Specialized Training"]
    end

    subgraph "Code Entity Space (mjlab)"
        BaseRunner["rsl_rl.runners.OnPolicyRunner"]
        TrackingRunner["mjlab.tasks.tracking.rl.MotionTrackingOnPolicyRunner"]
        VelocityRunner["mjlab.tasks.velocity.rl.VelocityOnPolicyRunner"]
    end

    TrainingLogic -.-> BaseRunner
    MotionMimic -.-> TrackingRunner
    VelControl -.-> VelocityRunner
    
    BaseRunner -- "Inherited by" --> TrackingRunner
    BaseRunner -- "Inherited by" --> VelocityRunner
```

**Sources:** [[src/mjlab/tasks/velocity/config/g1/__init__.py:2]()], [[src/mjlab/tasks/tracking/config/g1/__init__.py:2]()]

---

## Integration with CLI Commands

The registry is the central point of integration for all CLI commands that work with tasks.

Title: Natural Language to Code Entity Space (CLI & Registry)
```mermaid
graph TB
    subgraph "Natural Language Tasks"
        ListCmd["'List all available environments'"]
        TrainCmd["'Train a policy for G1'"]
        PlayCmd["'Evaluate a G1 checkpoint'"]
    end

    subgraph "Code Entity Space (mjlab)"
        ListScript["mjlab.scripts.list_envs.list_environments"]
        TrainScript["mjlab.scripts.train.run_train"]
        PlayScript["mjlab.scripts.play.run_play"]
        RegistryAPI["mjlab.tasks.registry.list_tasks"]
        LoadAPI["mjlab.tasks.registry.load_env_cfg"]
    end

    ListCmd --> ListScript
    TrainCmd --> TrainScript
    PlayCmd --> PlayScript

    ListScript -- "calls" --> RegistryAPI
    TrainScript -- "calls" --> LoadAPI
    PlayScript -- "calls" --> LoadAPI
```

### CLI Command Patterns

**List Environments Command**
The `list_envs` command calls `list_tasks()` and prints a formatted table of available environments using `PrettyTable` [[src/mjlab/scripts/list_envs.py:17-34]()].

**Play and Train Commands**
The `play` and `train` scripts use the registry to load configurations via `load_env_cfg(task_id, play=...)` and `load_rl_cfg(task_id)`.

**Sources:** [[src/mjlab/scripts/list_envs.py:1-49]()]

---

## Usage Examples

### Registering a Task

```python
from mjlab.tasks.registry import register_mjlab_task
from mjlab.tasks.velocity.rl import VelocityOnPolicyRunner
from .env_cfgs import unitree_g1_flat_env_cfg
from .rl_cfg import unitree_g1_ppo_runner_cfg

register_mjlab_task(
  task_id="Mjlab-Velocity-Flat-Unitree-G1",
  env_cfg=unitree_g1_flat_env_cfg(),
  play_env_cfg=unitree_g1_flat_env_cfg(play=True),
  rl_cfg=unitree_g1_ppo_runner_cfg(),
  runner_cls=VelocityOnPolicyRunner,
)
```
[[src/mjlab/tasks/velocity/config/g1/__init__.py:19-24]()]

### Loading Configurations

```python
from mjlab.tasks.registry import load_env_cfg

# Load training environment config
env_cfg = load_env_cfg("Mjlab-Tracking-Flat-Unitree-G1", play=False)

# Load play environment config
play_cfg = load_env_cfg("Mjlab-Tracking-Flat-Unitree-G1", play=True)
```
[[src/mjlab/tasks/registry.py:43-56]()]

**Sources:** [[src/mjlab/tasks/registry.py:22-71]()], [[src/mjlab/scripts/list_envs.py:21-34]()]

---

