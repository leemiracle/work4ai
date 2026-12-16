<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/architecture_overview.rst](docs/source/architecture_overview.rst)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [pyproject.toml](pyproject.toml)
- [tests/test_notebooks.py](tests/test_notebooks.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This document introduces **mjlab**, a GPU-accelerated robot learning framework that combines Isaac Lab's proven API patterns with MuJoCo's physics simulation. It provides a high-level architectural overview and explains how the major systems interact.

For detailed design principles, see [Design Philosophy](#1.1). For installation and setup instructions, see [Getting Started](#2).

---

## What is mjlab?

**mjlab** is a lightweight framework for GPU-accelerated reinforcement learning in robotics. It provides modular abstractions for defining robot learning tasks through a manager-based environment architecture [src/mjlab/envs/manager_based_rl_env.py:166-168](). It specifically targets high-throughput simulation by leveraging zero-copy GPU memory sharing between physics and deep learning frameworks [docs/index.rst:27-29]().

### Core Design

| Aspect | Technology |
|--------|-----------|
| **Physics Engine** | MuJoCo 3.10.0+ [pyproject.toml:41]() |
| **GPU Acceleration** | MuJoCo Warp 3.10.0.2+ with CUDA graph capture [pyproject.toml:40]() |
| **RL Framework** | RSL-RL (PPO) v5.4.0 [pyproject.toml:52]() |
| **Environment API** | Isaac Lab-inspired manager pattern [README.md:13-15]() |
| **Experiment Tracking** | Weights & Biases [pyproject.toml:55]() |
| **Visualization** | Viser (web-based 3D viewer) [pyproject.toml:44]() |

**Sources:** [pyproject.toml:33-56](), [README.md:1-15](), [src/mjlab/envs/manager_based_rl_env.py:166-183](), [docs/source/changelog.rst:38-40]()

### Key Features

- **Vectorized GPU Simulation**: Run thousands of parallel environments on a single GPU using MuJoCo Warp [README.md:41-47]().
- **Manager-Based Tasks**: Compose RL tasks from modular managers including actions, observations, rewards, terminations, and events [src/mjlab/envs/manager_based_rl_env.py:52-164]().
- **Entity System**: Define robots and objects with automatic batching and GPU-efficient data access [docs/index.rst:19-29]().
- **Task Registry**: Centralized registration system for environment and RL configurations [pyproject.toml:63-66]().
- **Multi-GPU Training**: Distributed training via `torchrunx` [README.md:50-58]().
- **Heterogeneous Worlds**: Support for per-world mesh variants, materials, and textures within a single batched simulation [docs/source/changelog.rst:27-32]().

**Sources:** [pyproject.toml:31-56](), [README.md:11-14](), [src/mjlab/envs/manager_based_rl_env.py:52-164](), [docs/source/changelog.rst:27-32](), [docs/source/architecture_overview.rst:39-49]()

---

## System Architecture

mjlab is organized into six primary layers, each building upon the layer below it:

```mermaid
graph TB
    subgraph ["1. User Interface Layer"]
        CLI["CLI Scripts<br/>'train', 'play', 'demo', 'list-envs'<br/>(src/mjlab/scripts/)"]
        Notebooks["Jupyter Notebooks<br/>'create_new_task.ipynb'<br/>'demo.ipynb'"]
    end
    
    subgraph ["2. Task Configuration Layer"]
        Registry["Task Registry<br/>'register_mjlab_task()'<br/>'load_env_cfg()'<br/>(src/mjlab/tasks/registry.py)"]
        EnvCfg["'ManagerBasedRlEnvCfg'<br/>(src/mjlab/envs/manager_based_rl_env.py)"]
    end
    
    subgraph ["3. Environment Management Layer"]
        MBRLEnv["'ManagerBasedRlEnv'<br/>(src/mjlab/envs/manager_based_rl_env.py)"]
        Managers["Managers Package<br/>'ActionManager', 'ObservationManager'<br/>'RewardManager', 'TerminationManager'<br/>(src/mjlab/managers/)"]
        Scene["'Scene'<br/>(src/mjlab/scene/scene.py)"]
    end
    
    subgraph ["4. Physics Simulation Layer"]
        Sim["'Simulation'<br/>(src/mjlab/sim/sim.py)"]
        Entity["'Entity' & 'EntityData'<br/>(src/mjlab/entity/)"]
        Actuators["Actuator System<br/>(src/mjlab/actuator/)"]
    end
    
    subgraph ["5. Training & Evaluation"]
        Runner["'OnPolicyRunner'<br/>(rsl-rl-lib)"]
        RslRlWrapper["'RslRlVecEnvWrapper'<br/>(src/mjlab/envs/rsl_rl_vec_env_wrapper.py)"]
    end
    
    subgraph ["6. Visualization & Monitoring"]
        Viser["'ViserPlayViewer'<br/>(src/mjlab/viewer/viser_play_viewer.py)"]
        WandB["Weights & Biases Integration<br/>(src/mjlab/scripts/train.py)"]
    end
    
    subgraph ["Core Dependencies"]
        MuJoco["MuJoCo 3.10.0"]
        Warp["'mujoco-warp' 3.10.0.2+<br/>(mjwarp.Model, mjwarp.Data)"]
        PyTorch["PyTorch 2.7.0+"]
    end
    
    CLI --> Registry
    Notebooks --> Registry
    Registry --> EnvCfg
    EnvCfg --> MBRLEnv
    MBRLEnv --> Managers
    MBRLEnv --> Scene
    MBRLEnv --> Sim
    Scene --> Entity
    Sim --> Entity
    Sim --> Warp
    Sim --> MuJoco
    Entity --> Actuators
    MBRLEnv --> RslRlWrapper
    RslRlWrapper --> Runner
    CLI --> Runner
    CLI --> Viser
    CLI --> WandB
    Runner --> PyTorch
```

**Architecture Overview: Layered System Design**

The architecture follows a clear dependency hierarchy where each layer provides abstractions to the layer above. Entry points are provided via CLI scripts [pyproject.toml:63-68](). The environment is orchestrated by `ManagerBasedRlEnv` which delegates logic to specialized managers [src/mjlab/envs/manager_based_rl_env.py:166-183]().

**Sources:** [pyproject.toml:63-68](), [src/mjlab/envs/manager_based_rl_env.py:11-49](), [README.md:12-14](), [docs/source/architecture_overview.rst:6-20]()

---

## Core Components

### 1. Task Registry

The task registry bundles environment configuration and RL configuration for specific tasks like `Mjlab-Velocity-Flat-Unitree-G1` [README.md:41-47]().

```mermaid
graph LR
    TaskID["Task ID<br/>'Mjlab-Velocity-Flat-Unitree-G1'"]
    Registry["'TASK_REGISTRY'<br/>(src/mjlab/tasks/registry.py)"]
    Entry["'TaskEntry'<br/>env_cfg<br/>rl_cfg"]
    LoadEnv["'load_env_cfg(task_id)'"]
    LoadRL["'load_rl_cfg(task_id)'"]
    
    TaskID --> Registry
    Registry --> Entry
    Entry --> LoadEnv
    Entry --> LoadRL
```

**Task Registry Pattern**

The registry maps task IDs to their configurations, enabling dynamic task loading and separation of training and evaluation parameters.

**Sources:** [README.md:41-47](), [pyproject.toml:63-66]()

### 2. ManagerBasedRlEnv

The `ManagerBasedRlEnv` class [src/mjlab/envs/manager_based_rl_env.py:166]() orchestrates the RL loop by delegating to specialized managers:

| Manager | Responsibility |
|---------|----------------|
| **Action** | Process network outputs → simulation commands [src/mjlab/envs/manager_based_rl_env.py:13]() |
| **Observation** | Extract and transform simulation state → network inputs [src/mjlab/envs/manager_based_rl_env.py:30]() |
| **Reward** | Compute reward terms from environment state [src/mjlab/envs/manager_based_rl_env.py:36]() |
| **Termination** | Check episode termination conditions [src/mjlab/envs/manager_based_rl_env.py:37]() |
| **Event** | Apply reset logic and randomization [src/mjlab/envs/manager_based_rl_env.py:24]() |
| **Command** | Generate task targets (e.g., velocity commands) [src/mjlab/envs/manager_based_rl_env.py:14]() |
| **Curriculum** | Adjust task difficulty over training [src/mjlab/envs/manager_based_rl_env.py:19]() |
| **Metrics** | Log per-step values as episode averages [src/mjlab/envs/manager_based_rl_env.py:25]() |

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:11-40](), [src/mjlab/envs/manager_based_rl_env.py:52-164](), [docs/source/architecture_overview.rst:110-132]()

### 3. Training Pipeline

The training pipeline integrates `rsl-rl-lib` with mjlab's vectorized environments:

```mermaid
sequenceDiagram
    participant Script as "train script"
    participant Env as "'ManagerBasedRlEnv'"
    participant Wrapper as "'RslRlVecEnvWrapper'"
    participant Runner as "'OnPolicyRunner'"
    
    Script->>Env: __init__(env_cfg)
    Env->>Env: _setup_scene()
    Env->>Env: _setup_managers()
    Script->>Wrapper: wrap(env)
    Script->>Runner: __init__(env, rl_cfg)
    loop Training Loop
        Runner->>Env: step(actions)
        Env->>Env: Simulation.step()
        Env-->>Runner: obs, rewards, dones
        Runner->>Runner: update_policy()
    end
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:166-183](), [README.md:41-47](), [docs/source/architecture_overview.rst:135-152]()

---

## Environment Step Execution Order

During each call to `ManagerBasedRlEnv.step()`, the following sequence executes [src/mjlab/envs/manager_based_rl_env.py:166-183]():

1. **Process actions**: `ActionManager` processes network outputs.
2. **Apply actions**: Actions are applied to the `Simulation` via actuators.
3. **Step physics**: `Simulation.step()` advances physics by `decimation` steps.
4. **Compute terminations**: `TerminationManager` checks for reset conditions.
5. **Compute rewards**: `RewardManager` calculates step rewards.
6. **Handle resets**: `EventManager` resets environments if needed.
7. **Update commands**: `CommandManager` updates goals for the next step.
8. **Compute observations**: `ObservationManager` prepares the next state for the agent.

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-164](), [src/mjlab/envs/manager_based_rl_env.py:166-183](), [docs/source/architecture_overview.rst:135-152]()

---

## Key Directories

| Directory | Purpose |
|-----------|---------|
| `src/mjlab/entity/` | Robot and object abstractions |
| `src/mjlab/sim/` | GPU simulation wrapper (`Simulation`) |
| `src/mjlab/scene/` | Scene composition and environment origins |
| `src/mjlab/managers/` | RL component managers (Reward, Action, etc.) |
| `src/mjlab/envs/` | Environment implementations and RSL-RL wrapper |
| `src/mjlab/actuator/` | Actuator models (PD, DC Motor, Builtin, Learned) |
| `src/mjlab/viewer/` | Viser-based visualization tools |
| `src/mjlab/scripts/` | CLI entry points for train/play/demo |

**Sources:** [pyproject.toml:63-68](), [src/mjlab/envs/manager_based_rl_env.py:11-49](), [docs/source/architecture_overview.rst:58-70]()

---

## Entry Points

Users interact with mjlab through CLI commands defined in `pyproject.toml`:

| Command | Script | Purpose |
|---------|--------|---------|
| `train` | `mjlab.scripts.train:main` | Train RL policies [pyproject.toml:63]() |
| `play` | `mjlab.scripts.play:main` | Evaluate trained policies [pyproject.toml:64]() |
| `demo` | `mjlab.scripts.demo:main` | Run interactive demo [pyproject.toml:65]() |
| `list-envs` | `mjlab.scripts.list_envs:main` | List registered tasks [pyproject.toml:66]() |
| `viz-nan` | `mjlab.scripts.nan_viz:main` | Debug NaN values in simulation [pyproject.toml:67]() |
| `export-scene` | `mjlab.scripts.export_scene:main` | Export compiled scenes for debugging [pyproject.toml:68]() |

**Sources:** [pyproject.toml:63-68](), [README.md:24-85]()

---

## Next Steps

- **Design Philosophy**: Learn about the [Design Philosophy](#1.1) behind mjlab.
- **Installation**: Follow the [Installation](#2.1) to set up your environment.
- **Creating Tasks**: Walk through the [Creating Custom Tasks](#4.3) to build your first environment.

---

