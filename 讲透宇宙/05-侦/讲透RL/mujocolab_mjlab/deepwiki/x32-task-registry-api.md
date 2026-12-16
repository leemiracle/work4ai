<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Task Registry API · fetched 2026-12-07 -->

# Task Registry API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [src/mjlab/asset_zoo/robots/__init__.py](src/mjlab/asset_zoo/robots/__init__.py)
- [src/mjlab/rl/config.py](src/mjlab/rl/config.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/tasks/registry.py](src/mjlab/tasks/registry.py)
- [src/mjlab/tasks/tracking/config/g1/__init__.py](src/mjlab/tasks/tracking/config/g1/__init__.py)
- [src/mjlab/tasks/tracking/config/g1/env_cfgs.py](src/mjlab/tasks/tracking/config/g1/env_cfgs.py)
- [src/mjlab/tasks/tracking/config/g1/rl_cfg.py](src/mjlab/tasks/tracking/config/g1/rl_cfg.py)
- [src/mjlab/tasks/tracking/tracking_env_cfg.py](src/mjlab/tasks/tracking/tracking_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/__init__.py](src/mjlab/tasks/velocity/config/g1/__init__.py)
- [src/mjlab/tasks/velocity/config/g1/rl_cfg.py](src/mjlab/tasks/velocity/config/g1/rl_cfg.py)
- [src/mjlab/tasks/velocity/config/go1/__init__.py](src/mjlab/tasks/velocity/config/go1/__init__.py)
- [src/mjlab/tasks/velocity/config/go1/rl_cfg.py](src/mjlab/tasks/velocity/config/go1/rl_cfg.py)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)

</details>



This document provides the API reference for the task registry system, which manages environment registration and configuration loading in `mjlab`. The registry provides a central location for registering task definitions and retrieving their associated configurations at runtime. For information about defining tasks and creating configurations, see [Task System](#3.6). For information about how tasks are used in training workflows, see [Training Workflows](#4.1).

## Overview

The task registry is implemented as a module-level dictionary that maps task IDs (strings) to configuration bundles. Each registered task includes:

- **Training environment configuration**: Used during policy training [src/mjlab/tasks/registry.py:12]().
- **Play environment configuration**: Used for evaluation and visualization [src/mjlab/tasks/registry.py:13]().
- **RL configuration**: Algorithm hyperparameters and training settings [src/mjlab/tasks/registry.py:14]().
- **Optional custom runner class**: Allows tasks to use specialized training runners [src/mjlab/tasks/registry.py:15]().

The registry ensures that task configurations are immutable by returning deep copies, preventing accidental modifications that could affect other parts of the system [src/mjlab/tasks/registry.py:48-63]().

Sources: [src/mjlab/tasks/registry.py:1-72]()

## Registry Data Structure

### _TaskCfg

The internal data structure that stores all configurations for a registered task.

```python
@dataclass
class _TaskCfg:
  env_cfg: ManagerBasedRlEnvCfg
  play_env_cfg: ManagerBasedRlEnvCfg
  rl_cfg: RslRlBaseRunnerCfg
  runner_cls: type | None
```

**Fields:**

| Field | Type | Description |
|-------|------|-------------|
| `env_cfg` | `ManagerBasedRlEnvCfg` | Environment configuration for training mode. Includes all manager configurations (observations, actions, rewards, etc.) |
| `play_env_cfg` | `ManagerBasedRlEnvCfg` | Environment configuration for play/evaluation mode. Typically has modified settings for visualization |
| `rl_cfg` | `RslRlBaseRunnerCfg` | RL algorithm configuration including network architecture and training hyperparameters |
| `runner_cls` | `type \| None` | Optional custom runner class. If `None`, the default `OnPolicyRunner` is typically used |

This dataclass is internal to the registry module and not directly exposed to users [src/mjlab/tasks/registry.py:10-16](). Tasks are registered and queried through the public API functions.

Sources: [src/mjlab/tasks/registry.py:10-16]()

### Module-Level Registry

The registry is stored as a private module-level dictionary:

```python
_REGISTRY: dict[str, _TaskCfg] = {}
```

This dictionary maps task ID strings to `_TaskCfg` instances [src/mjlab/tasks/registry.py:19](). The underscore prefix indicates it is private and should not be accessed directly. All interactions with the registry should occur through the public API functions.

Sources: [src/mjlab/tasks/registry.py:19]()

## Registration Function

### register_mjlab_task

Register a task with the registry system.

```python
def register_mjlab_task(
  task_id: str,
  env_cfg: ManagerBasedRlEnvCfg,
  play_env_cfg: ManagerBasedRlEnvCfg,
  rl_cfg: RslRlBaseRunnerCfg,
  runner_cls: type | None = None,
) -> None
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_id` | `str` | Unique identifier for the task (e.g., `"Mjlab-Velocity-Rough-Unitree-Go1"`). Must not already exist in the registry |
| `env_cfg` | `ManagerBasedRlEnvCfg` | Environment configuration used during training |
| `play_env_cfg` | `ManagerBasedRlEnvCfg` | Environment configuration used for play/evaluation mode |
| `rl_cfg` | `RslRlBaseRunnerCfg` | RL runner configuration including algorithm hyperparameters |
| `runner_cls` | `type \| None` | Optional custom runner class |

**Returns:** `None`

**Raises:**
- `ValueError`: If the `task_id` is already registered in the system [src/mjlab/tasks/registry.py:38-39]().

**Behavior:**
- Creates a `_TaskCfg` instance with the provided configurations [src/mjlab/tasks/registry.py:40]().
- Stores it in the module-level `_REGISTRY` dictionary [src/mjlab/tasks/registry.py:40]().

Sources: [src/mjlab/tasks/registry.py:22-40]()

## Query Functions

### list_tasks

List all registered task IDs in alphabetical order.

```python
def list_tasks() -> list[str]
```

**Returns:** `list[str]` - Sorted list of all registered task IDs [src/mjlab/tasks/registry.py:45]().

**Usage:** This function is used by scripts like `list_envs.py` to provide task selection interfaces [src/mjlab/scripts/list_envs.py:8-21]().

Sources: [src/mjlab/tasks/registry.py:43-45](), [src/mjlab/scripts/list_envs.py:8-21]()

### load_env_cfg

Load the environment configuration for a registered task.

```python
def load_env_cfg(task_name: str, play: bool = False) -> ManagerBasedRlEnvCfg
```

**Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `task_name` | `str` | - | Task ID to load configuration for |
| `play` | `bool` | `False` | If `True`, returns `play_env_cfg`; if `False`, returns `env_cfg` |

**Returns:** `ManagerBasedRlEnvCfg` - Deep copy of the requested environment configuration [src/mjlab/tasks/registry.py:53-55]().

Sources: [src/mjlab/tasks/registry.py:48-55]()

### load_rl_cfg

Load the RL configuration for a registered task.

```python
def load_rl_cfg(task_name: str) -> RslRlBaseRunnerCfg
```

**Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `task_name` | `str` | Task ID to load configuration for |

**Returns:** `RslRlBaseRunnerCfg` - Deep copy of the RL configuration [src/mjlab/tasks/registry.py:63]().

Sources: [src/mjlab/tasks/registry.py:58-63]()

### load_runner_cls

Load the custom runner class for a registered task.

```python
def load_runner_cls(task_name: str) -> type | None
```

**Returns:** `type | None` - The custom runner class if specified, otherwise `None` [src/mjlab/tasks/registry.py:71]().

Sources: [src/mjlab/tasks/registry.py:66-71]()

## Registry Data Flow

**Diagram: Registry Data Flow**

```mermaid
graph TB
    subgraph "Task Definition Space"
        TaskFactory["Task Factory Function<br/>unitree_g1_flat_tracking_env_cfg()"]
        EnvCfg["ManagerBasedRlEnvCfg<br/>(Training)"]
        PlayEnvCfg["ManagerBasedRlEnvCfg<br/>(Play)"]
        RlCfg["RslRlBaseRunnerCfg"]
        RunnerCls["MotionTrackingOnPolicyRunner"]
    end
    
    subgraph "Registry System (Code Entities)"
        Register["register_mjlab_task()"]
        TaskId["task_id string"]
        TaskCfgInternal["_TaskCfg (Dataclass)"]
        RegistryDict["_REGISTRY (dict)"]
    end
    
    subgraph "Query & Execution"
        LoadEnv["load_env_cfg()"]
        LoadRl["load_rl_cfg()"]
        TrainScript["train.py"]
        PlayScript["play.py"]
    end
    
    TaskFactory --> EnvCfg
    TaskFactory --> PlayEnvCfg
    
    EnvCfg --> Register
    PlayEnvCfg --> Register
    RlCfg --> Register
    RunnerCls --> Register
    TaskId --> Register
    
    Register --> TaskCfgInternal
    TaskCfgInternal --> RegistryDict
    
    RegistryDict --> LoadEnv
    RegistryDict --> LoadRl
    
    LoadEnv --> TrainScript
    LoadEnv --> PlayScript
    
    LoadRl --> TrainScript
```

Sources: [src/mjlab/tasks/registry.py:1-72](), [src/mjlab/tasks/tracking/config/g1/__init__.py:7-13]()

## Usage Patterns

### Pattern 1: Task Registration

Tasks are registered at module import time, typically within an `__init__.py` file of a task configuration directory. This pattern allows robots like Unitree G1 or Go1 to define multiple variants (flat, rough, with/without state estimation) [src/mjlab/tasks/tracking/config/g1/__init__.py:7-21]().

```python
# Example from G1 tracking task
# src/mjlab/tasks/tracking/config/g1/__init__.py

register_mjlab_task(
  task_id="Mjlab-Tracking-Flat-Unitree-G1",
  env_cfg=unitree_g1_flat_tracking_env_cfg(),
  play_env_cfg=unitree_g1_flat_tracking_env_cfg(play=True),
  rl_cfg=unitree_g1_tracking_ppo_runner_cfg(),
  runner_cls=MotionTrackingOnPolicyRunner,
)
```

Sources: [src/mjlab/tasks/tracking/config/g1/__init__.py:7-13](), [src/mjlab/tasks/velocity/config/go1/__init__.py:10-24]()

### Pattern 2: Listing Registered Environments

The `list_envs.py` script utilizes the `list_tasks` function to provide a tabular overview of all available environments [src/mjlab/scripts/list_envs.py:17-34]().

```python
# src/mjlab/scripts/list_envs.py
import mjlab.tasks
from mjlab.tasks.registry import list_tasks

all_tasks = list_tasks()
for task_id in all_tasks:
    # Filter and display...
    print(task_id)
```

Sources: [src/mjlab/scripts/list_envs.py:7-23]()

## CLI Integration

**Diagram: Registry Integration with CLI Commands**

```mermaid
graph LR
    subgraph "Initialization"
        ImportTasks["import mjlab.tasks"]
        SubTaskInitG1["tracking/config/g1/__init__.py"]
        SubTaskInitGo1["velocity/config/go1/__init__.py"]
        RegisterCall["register_mjlab_task()"]
    end
    
    subgraph "Registry Storage"
        Registry["_REGISTRY"]
    end
    
    subgraph "User Scripts"
        ListEnvs["list_envs.py"]
        Play["play.py"]
        Train["train.py"]
    end
    
    ImportTasks --> SubTaskInitG1
    ImportTasks --> SubTaskInitGo1
    SubTaskInitG1 --> RegisterCall
    SubTaskInitGo1 --> RegisterCall
    RegisterCall --> Registry
    
    ListEnvs -- "calls" --> list_tasks["list_tasks()"]
    list_tasks --> Registry
    
    Play -- "calls" --> load_env["load_env_cfg()"]
    load_env --> Registry
    
    Train -- "calls" --> load_rl["load_rl_cfg()"]
    load_rl --> Registry
```

Sources: [src/mjlab/scripts/list_envs.py:8-21](), [src/mjlab/tasks/tracking/config/g1/__init__.py:7-13](), [src/mjlab/tasks/velocity/config/go1/__init__.py:10-24]()

## Configuration Immutability

All query functions return deep copies of the registered configurations. This design prevents accidental mutations that could affect other parts of the system:

```python
# Each call returns a new independent copy
cfg1 = load_env_cfg("Mjlab-Velocity-Flat-Unitree-G1")
cfg2 = load_env_cfg("Mjlab-Velocity-Flat-Unitree-G1")

# Modifying cfg1 does not affect cfg2 or the registry
cfg1.scene.num_envs = 1024

# The registry remains unchanged
cfg3 = load_env_cfg("Mjlab-Velocity-Flat-Unitree-G1")
assert cfg3.scene.num_envs != 1024
```

The deep copy operation is implemented using Python's `copy.deepcopy()` function [src/mjlab/tasks/registry.py:53-54](), [src/mjlab/tasks/registry.py:63]().

Sources: [src/mjlab/tasks/registry.py:48-63]()

## API Summary Table

| Function | Purpose | Returns Copy | Raises on Missing Task |
|----------|---------|--------------|----------------------|
| `register_mjlab_task()` | Register a new task | N/A | `ValueError` if duplicate [src/mjlab/tasks/registry.py:38-39]() |
| `list_tasks()` | List all registered task IDs | N/A | No |
| `load_env_cfg()` | Load environment configuration | Yes (deep copy) | `KeyError` |
| `load_rl_cfg()` | Load RL configuration | Yes (deep copy) | `KeyError` |
| `load_runner_cls()` | Load custom runner class | No (returns type) | `KeyError` |

Sources: [src/mjlab/tasks/registry.py:1-72]()

---

