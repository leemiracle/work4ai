# Page: Overview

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

# Page: Design Philosophy

# Design Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page explains the core design principles that guide mjlab's architecture. mjlab is a lightweight, open-source framework for robot learning that combines the manager-based API introduced by Isaac Lab with the GPU-accelerated simulation capabilities of MuJoCo Warp [docs/index.rst:8-17](). The framework is designed to provide high-performance, composable building blocks for environment design with minimal dependencies and direct access to native MuJoCo data structures [README.md:13-15]().

---

## Core Design Principles

mjlab is built on five foundational principles that work together to create a high-performance, modular robot learning framework.

### 1. Manager-Based Orchestration

**Principle**: Decompose environment logic into specialized, composable managers rather than monolithic environment classes [src/mjlab/envs/manager_based_rl_env.py:52-164]().

mjlab adopts the manager-based environment design from Isaac Lab, where users define their environment by composing small, self-contained *terms* (reward functions, observation computations, domain randomization events) via a `ManagerBasedRlEnvCfg` [src/mjlab/envs/manager_based_rl_env.py:52-61]().

| Manager | Responsibility | Configuration |
|---------|---------------|---------------|
| `ActionManager` | Routes policy outputs to entity actuators [src/mjlab/envs/manager_based_rl_env.py:13]() | `dict[str, ActionTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:78-80]() |
| `ObservationManager` | Assembles observation groups with processing [src/mjlab/envs/manager_based_rl_env.py:30]() | `dict[str, ObservationGroupCfg]` [src/mjlab/envs/manager_based_rl_env.py:73-76]() |
| `RewardManager` | Computes weighted sum of reward terms [src/mjlab/envs/manager_based_rl_env.py:36]() | `dict[str, RewardTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:114-115]() |
| `TerminationManager` | Evaluates stop conditions and timeouts [src/mjlab/envs/manager_based_rl_env.py:37]() | `dict[str, TerminationTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:117-119]() |
| `EventManager` | Fires terms for resets and domain randomization [src/mjlab/envs/manager_based_rl_env.py:24]() | `dict[str, EventTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:82-92]() |
| `CommandManager` | Generates goal signals (e.g., velocity targets) [src/mjlab/managers/command_manager.py:14]() | `dict[str, CommandTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:121-122]() |
| `CurriculumManager` | Adjusts training difficulty based on performance [src/mjlab/managers/curriculum_manager.py:19]() | `dict[str, CurriculumTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:124-125]() |
| `MetricsManager` | Logs custom per-step values as averages [src/mjlab/managers/metrics_manager.py:39-46]() | `dict[str, MetricsTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:127-128]() |
| `RecorderManager` | Logs observations and actions during rollouts [src/mjlab/managers/recorder_manager.py:31]() | `dict[str, RecorderTermCfg]` [src/mjlab/envs/manager_based_rl_env.py:130-132]() |

**Manager Execution Order During Environment Step**

```mermaid
graph TB
    Start["step(action)"]
    
    Start --> AM["1. ActionManager<br/>process_action()"]
    AM --> Loop["2. Physics Loop<br/>(decimation × timestep)"]
    Loop --> Sim["Simulation.step()"]
    Loop --> Scene["Scene.update(dt)"]
    Scene --> Loop
    
    Loop --> TM["3. TerminationManager<br/>compute()"]
    TM --> RM["4. RewardManager<br/>compute(dt)"]
    RM --> Check{"Any resets?"}
    
    Check -->|Yes| EM["5. EventManager<br/>apply(mode='reset')"]
    Check -->|No| CM2["6. CommandManager<br/>compute(dt)"]
    EM --> CRM["CurriculumManager<br/>compute()"]
    CRM --> CM2
    
    CM2 --> Interval{"Has interval<br/>events?"}
    Interval -->|Yes| EM2["EventManager<br/>apply(mode='interval')"]
    Interval -->|No| OM
    EM2 --> OM["7. ObservationManager<br/>compute()"]
    
    OM --> Return["Return obs, rewards,<br/>terminated, timeouts"]
```
**Sources**: [src/mjlab/envs/manager_based_rl_env.py:52-164](), [src/mjlab/managers/metrics_manager.py:147-166]()

### 2. GPU-First Architecture

**Principle**: Execute all simulation and computation on the GPU to maximize throughput for parallel environments.

mjlab achieves high performance through three GPU-acceleration strategies:

#### Batched Parallel Simulation
MuJoCo Warp adds a leading *world* dimension to MuJoCo's data structures, enabling thousands of independent simulation instances to be stepped simultaneously in parallel [README.md:13-15]().

#### CUDA Graph Capture
mjlab captures the simulation step as a CUDA graph. The kernel execution sequence is recorded once at startup and replayed on subsequent calls, eliminating CPU-side dispatch overhead [docs/source/changelog.rst:17-20]().

#### Direct Tensor Access
Observations, rewards, and actions are PyTorch tensors backed by zero-copy GPU memory sharing [docs/index.rst:27-28](). Users have direct access to native `MjModel` and `MjData` structures with no translation layers [docs/index.rst:25-26]().

**Sources**: [docs/index.rst:20-29](), [pyproject.toml:37-41]()

### 3. Modular Entity System

**Principle**: Separate entity definition (compile-time) from entity data access (runtime) with explicit compilation phases.

The entity system allows users to define robots or objects using MJCF files, which are then augmented with Python configuration for actuators and initial state [notebooks/create_new_task.ipynb:181-188]().

**Compilation Phase**:
1. Entities are defined via `EntityCfg` which includes a `spec_fn` to load MuJoCo models [notebooks/create_new_task.ipynb:181-188]().
2. `Scene` composes multiple entity specifications into a single `MjModel` [src/mjlab/envs/manager_based_rl_env.py:38-39]().
3. The `Simulation` class manages the lifecycle of the compiled model and its GPU-backed data [src/mjlab/sim/sim.py:41]().

**Entity and Simulation Architecture**

```mermaid
graph LR
    subgraph "Natural Language Space"
        Robot["Robot Definition"]
        Env["Environment Scene"]
        Physics["Physics Engine"]
    end

    subgraph "Code Entity Space"
        ECfg["EntityCfg"]
        SCfg["SceneCfg"]
        MjSpec["mujoco.MjSpec"]
        MjModel["mujoco.MjModel"]
        Simulation["mjlab.sim.Simulation"]
        
        Robot --> ECfg
        Env --> SCfg
        ECfg --> MjSpec
        SCfg --> MjSpec
        MjSpec --> MjModel
        MjModel --> Simulation
    end
```
**Sources**: [src/mjlab/envs/manager_based_rl_env.py:69-71](), [notebooks/create_new_task.ipynb:181-188]()

### 4. Configuration-Driven Design

**Principle**: Define all environment aspects through composable dataclass configurations, separating specification from implementation.

Environments are configured through `ManagerBasedRlEnvCfg`, a plain dataclass that holds term configuration dictionaries for each manager [src/mjlab/envs/manager_based_rl_env.py:52-164]().

**Key Configuration Components**:
- `decimation`: Number of physics steps per environment step [src/mjlab/envs/manager_based_rl_env.py:65-67]().
- `scene`: Defines terrain, entities, and sensors [src/mjlab/envs/manager_based_rl_env.py:69-71]().
- `sim`: Physics timestep, solver iterations, and contact parameters [src/mjlab/envs/manager_based_rl_env.py:98-100]().
- `observations`, `actions`, `rewards`, `terminations`: Manager-specific term dictionaries [src/mjlab/envs/manager_based_rl_env.py:73-132]().

**Sources**: [src/mjlab/envs/manager_based_rl_env.py:52-164]()

### 5. Domain Randomization and Metrics

**Principle**: Use specialized managers to handle non-physics logic like domain randomization and performance tracking without cluttering the simulation loop.

mjlab utilizes the `EventManager` for state resets and domain randomization [src/mjlab/envs/manager_based_rl_env.py:82-92](). Additionally, the `MetricsManager` allows for tracking complex values (like peak contact force or power) during training [docs/source/changelog.rst:70-74]().

**MDP Logic to Code Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        Obs["What the robot sees"]
        Act["What the robot does"]
        Rew["What the robot is rewarded for"]
        Rand["How the world changes"]
    end

    subgraph "Code Entity Space"
        OM["ObservationManager"]
        AM["ActionManager"]
        RM["RewardManager"]
        EM["EventManager"]
        
        Obs --> OM
        Act --> AM
        Rew --> RM
        Rand --> EM
        
        OM -->|contains| OT["ObservationGroupCfg"]
        AM -->|contains| AT["ActionTermCfg"]
        RM -->|contains| RT["RewardTermCfg"]
        EM -->|contains| ET["EventTermCfg"]
    end
```
**Sources**: [src/mjlab/envs/manager_based_rl_env.py:73-92](), [src/mjlab/envs/manager_based_rl_env.py:114-117]()

---

## Comparison with Isaac Lab

mjlab adopts the manager-based API introduced by Isaac Lab but utilizes MuJoCo Warp for simulation [docs/index.rst:10-14]().

| Feature | Isaac Lab | mjlab |
|---------|-----------|-------|
| **API Style** | Manager-based | Manager-based (Identical) |
| **Physics** | PhysX (Isaac Sim) | MuJoCo Warp [docs/index.rst:13-14]() |
| **GPU Acceleration** | Omniverse/PhysX | MuJoCo Warp / CUDA Graphs [docs/source/changelog.rst:17-20]() |
| **Dependencies** | Heavy (Omniverse) | Minimal (uv-installable) [pyproject.toml:33-56]() |
| **Data Access** | Tensors | Direct native MuJoCo structures [docs/index.rst:25-26]() |

**Sources**: [docs/index.rst:8-29](), [pyproject.toml:33-56]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page guides you through initial setup and first steps with mjlab. You'll learn how to install the framework, verify your installation, and run your first training and evaluation workflows.

For detailed installation instructions across different platforms and methods, see [Installation](#2.1). For a walkthrough of running the demo script and interactive notebook, see [Quick Demo](#2.2).

**Sources:** [README.md:16-37](), [docs/index.rst:32-37]()

---

## Prerequisites

Before installing mjlab, ensure your system meets the following requirements:

| Requirement | Details |
|------------|---------|
| **Python** | 3.10 or higher [docs/source/installation.rst:19]() |
| **Operating System** | Linux (x86_64) or macOS (arm64) [README.md:19]() |
| **GPU** | NVIDIA GPU required for training [README.md:18]() |
| **CUDA** | CUDA 12.4+ (12.8 recommended in Docker) [docs/source/installation.rst:17](), [Dockerfile:5]() |

**Important platform notes:**
- **Linux with NVIDIA GPU** is required for training [README.md:18]().
- **macOS** is supported for evaluation only [README.md:18]().
- **Headless rendering** uses EGL by default in containerized environments [Dockerfile:33]().

**Sources:** [README.md:18-19](), [docs/source/installation.rst:13-21](), [Dockerfile:5-33]()

---

## Installation Overview

mjlab is designed for minimal setup friction using the `uv` package manager [docs/index.rst:23-24]().

### Quick Start (No Installation)
You can run the demo immediately without cloning the repository using `uvx`:
```bash
uvx --from mjlab --refresh demo
```
[README.md:25](), [docs/index.rst:36]()

### Installation Methods
Select the method that best fits your workflow. For details, see [Installation](#2.1).

**Installation Flow: Use Cases to Commands**

```mermaid
graph TB
    Start["Choose Installation Method"]
    
    subgraph "Natural Language Space"
        Try["I want to try it quickly"]
        Dev["I want to develop/contribute"]
        Dep["I want to use it as a dependency"]
        Cloud["I want to run on a cluster"]
    end

    subgraph "Code Entity Space"
        UVX["uvx demo<br/>[README.md:25]"]
        Sync["uv sync<br/>[docs/source/installation.rst:153]"]
        Add["uv add mjlab<br/>[docs/source/installation.rst:103]"]
        Docker["Dockerfile<br/>[Dockerfile:1-37]"]
    end
    
    Try --> UVX
    Dev --> Sync
    Dep --> Add
    Cloud --> Docker
```

**Sources:** [README.md:20-37](), [docs/source/installation.rst:24-55](), [Dockerfile:1-37]()

---

## Verification and Demos

After installation, verify your setup by running the built-in demo. This confirms that MuJoCo Warp, PyTorch, and the viewer are correctly configured.

### Demo Execution
```bash
uv run demo
```
[README.md:34](), [docs/source/installation.rst:140]()

The `demo` command launches a visualization of a pre-trained agent. It uses the `ViserPlayViewer` to serve a web-based 3D visualization, often on port 8081 [notebooks/demo.ipynb:53-70]().

### Interactive Notebooks
For a guided introduction, explore the interactive notebooks:
- **`demo.ipynb`**: Basic environment interaction [notebooks/demo.ipynb:1-99]().
- **`create_new_task.ipynb`**: Step-by-step tutorial on creating a CartPole task, defining `EntityCfg` and `XmlActuatorCfg` [notebooks/create_new_task.ipynb:19-187]().

For details, see [Quick Demo](#2.2).

**Sources:** [README.md:28-34](), [notebooks/demo.ipynb:53-70](), [notebooks/create_new_task.ipynb:19-187]()

---

## Training and Evaluation

mjlab provides high-level scripts for training RL policies and playing back results.

### Training Your First Policy
Train a Unitree G1 humanoid to follow velocity commands:
```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --env.scene.num-envs 4096
```
[README.md:46]()

For multi-GPU training, use the `--gpu-ids` flag [README.md:49-55]().

### Evaluating Results
Evaluate a trained policy by loading its checkpoint from Weights & Biases (W&B):
```bash
uv run play Mjlab-Velocity-Flat-Unitree-G1 --wandb-run-path <entity>/mjlab/<run-id>
```
[README.md:62]()

### System Flow
The following diagram bridges user-facing CLI operations to the internal script entry points:

```mermaid
graph LR
    subgraph "User CLI"
        T_CMD["uv run train"]
        P_CMD["uv run play"]
        D_CMD["uv run demo"]
        T_ALL["make test-all"]
    end

    subgraph "mjlab Entry Points"
        T_SCRIPT["mjlab.scripts.train:main"]
        P_SCRIPT["mjlab.scripts.play:main"]
        D_SCRIPT["mjlab.scripts.demo:main"]
        M_FILE["Makefile<br/>[Makefile:42]"]
    end

    T_CMD --> T_SCRIPT
    P_CMD --> P_SCRIPT
    D_CMD --> D_SCRIPT
    T_ALL --> M_FILE
```

**Sources:** [README.md:41-85](), [Makefile:26-43](), [docs/source/installation.rst:133-141]()

---

## Next Steps

- **Installation Details**: See [Installation](#2.1) for Docker and classic `pip` instructions.
- **Run the Demo**: See [Quick Demo](#2.2) for a walkthrough of the interactive visualization.
- **Understand the Architecture**: Explore the [Core Architecture](#3) to learn about the Manager-based API and the Entity system.
- **Create a Task**: Follow the tutorial in [Creating Custom Tasks](#4.3) to build your first environment from an MJCF file.

**Sources:** [docs/index.rst:41-102]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [scripts/run_docker.sh](scripts/run_docker.sh)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides comprehensive instructions for installing `mjlab` across different platforms and use cases. `mjlab` uses the `uv` package manager for deterministic dependency resolution and supports installation from source, PyPI, or Docker containers.

---

## System Requirements

`mjlab` has specific platform and hardware requirements based on the use case:

| Component | Training | Evaluation |
|-----------|----------|------------|
| **GPU** | NVIDIA GPU required (CUDA 12.4+ recommended) [docs/source/installation.rst:17-17]() | Optional (significantly faster with GPU) |
| **OS** | Linux (x86_64) [docs/source/installation.rst:17-17]() | Linux, macOS, or Windows (WSL) [docs/source/installation.rst:18-18]() |
| **Python** | 3.10 or higher [docs/source/installation.rst:19-19]() | 3.10 or higher [docs/source/installation.rst:19-19]() |
| **CUDA** | 12.4+ (recommended) [docs/source/installation.rst:17-17]() | Not required for CPU-only eval |

**Platform Notes:**
- **Linux**: Primary platform for GPU-accelerated training using MuJoCo Warp [README.md:13-13]().
- **macOS**: Supported for evaluation and visualization only [README.md:19-19]().
- **Docker**: Recommended for consistent environments and cluster deployments [docs/source/installation.rst:189-190]().

Sources: [docs/source/installation.rst:15-21](), [README.md:19-19]()

---

## Package Manager: uv

`mjlab` leverages [uv](https://github.com/astral-sh/uv) as its primary package manager. `uv` provides high-performance dependency resolution and manages virtual environments automatically.

### Installing uv

```bash
# Install uv via the official installer
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Sources: [docs/source/installation.rst:69-73]()

---

## Installation Methods

### Method 1: Use as a Dependency (Recommended)

If you are building your own project (e.g., a custom robot repository like `anymal_c_velocity`) and want to use `mjlab` as a library [docs/source/installation.rst:59-64]():

```bash
# Initialize your project
uv init --package my_mjlab_project
cd my_mjlab_project

# Option A: Install from PyPI
uv add mjlab

# Option B: Install from GitHub source
uv add "mjlab @ git+https://github.com/mujocolab/mjlab"

# Option C: Local editable install
uv add --editable /path/to/cloned/mjlab
```

Sources: [docs/source/installation.rst:82-125]()

---

### Method 2: Develop / Contribute

If you are modifying `mjlab` itself or exploring the repository [docs/source/installation.rst:145-149]():

```bash
git clone https://github.com/mujocolab/mjlab.git && cd mjlab
uv sync
```

**Synchronization Variants:**
- **GPU (CUDA 12.8)**: `make sync` runs `uv sync --all-packages --extra cu128 --group dev` [Makefile:2-3]().
- **CPU Fallback**: `make sync-cpu` runs `uv sync --all-packages --extra cpu --group dev` [Makefile:6-7]().

Sources: [docs/source/installation.rst:150-153](), [Makefile:1-8]()

---

### Method 3: Docker Usage

For isolated environments, use the provided `Dockerfile` [Dockerfile:1-37]().

**Local Build and Run:**
```bash
./scripts/run_docker.sh uv run demo
```

**Docker Configuration Flow**
```mermaid
graph TD
    subgraph "Host_System"
        SCR["scripts/run_docker.sh"]
        DOCKER_CLI["Docker Engine"]
    end

    subgraph "Container_mjlab"
        DF["Dockerfile"]
        BASE["nvidia/cuda:12.8.0-runtime"]
        UV_BIN["/bin/uv"]
        APP["/app"]
    end

    SCR -->|"1. docker build -t mjlab"| DOCKER_CLI
    DOCKER_CLI -->|"2. process"| DF
    DF -->|"3. install"| UV_BIN
    SCR -->|"4. docker run --runtime=nvidia"| APP
    APP -->|"5. execute"| CMD["uv run demo"]
```

**Key Docker Arguments** ([scripts/run_docker.sh:9-19]()):
- `--runtime=nvidia --gpus all`: Grants the container access to host GPUs.
- `--volume .:/app`: Mounts the local source for live development.
- `--publish 8080:8080`: Maps the Viser viewer port to the host.

Sources: [Dockerfile:1-37](), [scripts/run_docker.sh:1-38]()

---

### Method 4: Classic Pip

For environments where `uv` is not used, `mjlab` is available on PyPI [README.md:10-11]():

```bash
pip install mjlab
```

Sources: [docs/source/installation.rst:172-174]()

---

## Dependency Management

`mjlab` relies on several key GPU-accelerated libraries. The installation process maps these to specific indices.

**Dependency Data Flow**
```mermaid
graph LR
    subgraph "Project_Configuration"
        PYP["pyproject.toml"]
        UVL["uv.lock"]
    end

    subgraph "Code_Entities"
        SIM["mjlab.sim.Simulation"]
        ACT["mjlab.actuator.BuiltinActuatorGroup"]
        ENV["mjlab.envs.ManagerBasedRlEnv"]
    end

    PYP -->|"Requires"| MJW["mujoco-warp"]
    PYP -->|"Requires"| MJ["mujoco >= 3.8.0"]
    PYP -->|"Requires"| TORCH["torch >= 2.7.0"]
    
    MJW -.->|"Provides GPU Kernels"| SIM
    MJ -.->|"Provides Physics Data"| SIM
    TORCH -.->|"Provides Tensors"| ENV
```

**Core Dependencies:**
- `mujoco-warp`: MuJoCo bindings for GPU acceleration [README.md:13-13]().
- `rsl-rl`: RL algorithm implementation used in training workflows [docs/index.rst:80-80]().
- `viser`: Backend for the `ViserPlayViewer` [docs/index.rst:81-81]().

Sources: [README.md:13-15](), [docs/index.rst:8-17]()

---

## Verification

After installation, verify your environment with the following commands:

### 1. Interactive Demo
The demo script [pyproject.toml:61]() verifies the simulation and viewer stack.
```bash
uv run demo
```
Sources: [README.md:35-35]()

### 2. Smoke Test
The smoke test verifies that a `ManagerBasedRlEnv` can be instantiated and closed without errors [tests/smoke_test.py:15-26]().
```bash
uv run python tests/smoke_test.py
```
Sources: [tests/smoke_test.py:1-37]()

### 3. Test Suite
Run the full test suite to ensure all components are functioning correctly [Makefile:27-28]().
```bash
make test
```
Sources: [Makefile:26-28]()

---

# Page: Quick Demo

# Quick Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/tutorials/cartpole_swingup.mp4](docs/source/_static/tutorials/cartpole_swingup.mp4)
- [docs/source/_static/tutorials/cartpole_training_curve.png](docs/source/_static/tutorials/cartpole_training_curve.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/tutorials.rst](docs/source/tutorials.rst)
- [docs/source/tutorials/cartpole.rst](docs/source/tutorials/cartpole.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/cartpole/__init__.py](src/mjlab/tasks/cartpole/__init__.py)
- [src/mjlab/tasks/cartpole/cartpole.xml](src/mjlab/tasks/cartpole/cartpole.xml)
- [src/mjlab/tasks/cartpole/cartpole_env_cfg.py](src/mjlab/tasks/cartpole/cartpole_env_cfg.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page guides you through running mjlab's demo to verify your installation and see the framework in action. The demo showcases a pre-trained Unitree G1 humanoid robot tracking a reference motion using GPU-accelerated MuJoCo Warp physics.

For installation instructions, see [Installation](2.1). For information about training your own policies, see [Training Workflows](4.1).

---

## Purpose and Scope

The demo serves two purposes:
1. **Verification**: Confirm that mjlab is correctly installed and can access GPU resources [README.md:18-19]().
2. **Showcase**: Demonstrate a complete RL task with physics simulation, policy inference, and interactive 3D visualization.

The demo runs a pre-trained policy without requiring manual checkpoint management. It automatically downloads the necessary assets (checkpoint and motion file) from cloud storage [src/mjlab/scripts/demo.py:1-5]().

---

## Running the Demo

### Command-Line Demo

The simplest way to run the demo is using `uvx` (no installation required):

```bash
uvx --from mjlab --refresh demo
```

If you have mjlab installed from source, you can run:

```bash
uv run demo
```

**Expected Behavior:**
The script `mjlab.scripts.demo:main` [src/mjlab/scripts/demo.py:14-41]() performs the following:
1. Downloads the default checkpoint and motion file using `ensure_default_checkpoint` and `ensure_default_motion` [src/mjlab/scripts/demo.py:19-20]().
2. Configures `PlayConfig` with 8 environments and the `viser` viewer [src/mjlab/scripts/demo.py:26-36]().
3. Executes `run_play` for the task `Mjlab-Tracking-Flat-Unitree-G1` [src/mjlab/scripts/demo.py:37]().

**Sources:** [README.md:22-26](), [README.md:33-35](), [src/mjlab/scripts/demo.py:1-41]()

---

## Interactive Notebook Demo

For users who prefer Jupyter notebooks or lack a local GPU, mjlab provides a Google Colab notebook.

### Accessing the Notebook

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mujocolab/mjlab/blob/main/notebooks/demo.ipynb)

The primary demo notebook is located at `notebooks/demo.ipynb` [notebooks/demo.ipynb:1-99](). A detailed tutorial for creating new tasks (CartPole) is also available as a notebook [notebooks/create_new_task.ipynb:1-30]().

### Notebook Contents

| Step | Purpose | Code Symbol / Action |
|------|---------|----------------------|
| 1 | W&B Configuration | `!wandb offline` or `!wandb login` [notebooks/demo.ipynb:16-32]() |
| 2 | Launch Demo | `subprocess.Popen(["uvx", ..., "demo"])` [notebooks/demo.ipynb:53]() |
| 3 | Display Viewer | `output.serve_kernel_port_as_iframe(8081)` [notebooks/demo.ipynb:70]() |

**Sources:** [notebooks/demo.ipynb:1-72](), [README.md:28-29](), [notebooks/create_new_task.ipynb:1-30]()

---

## Demo Execution Flow

### System Architecture During Demo

```mermaid
graph TB
    User["User runs 'demo' command"]
    DemoScript["mjlab.scripts.demo:main"]
    
    subgraph "Asset_Management"
        GCS["Cloud_Storage_(GCS)"]
        ensure_ckpt["ensure_default_checkpoint()"]
        ensure_motion["ensure_default_motion()"]
    end

    subgraph "Registry_and_Config"
        Registry["mjlab.tasks.registry:load_env_cfg()"]
        G1_Cfg["unitree_g1_flat_tracking_env_cfg()"]
    end
    
    subgraph "Core_Runtime"
        RunPlay["mjlab.scripts.play:run_play()"]
        Env["ManagerBasedRlEnv"]
        Runner["MjlabOnPolicyRunner"]
        Sim["Simulation_(MuJoCo_Warp)"]
    end
    
    Viewer["ViserPlayViewer_(Port_8081)"]
    
    User --> DemoScript
    DemoScript --> ensure_ckpt & ensure_motion
    GCS -.-> ensure_ckpt & ensure_motion
    
    DemoScript --> RunPlay
    RunPlay --> Registry
    Registry --> G1_Cfg
    
    RunPlay --> Env
    RunPlay --> Runner
    Env --> Sim
    
    RunPlay --> Viewer
    Viewer --> Sim
```

**Diagram: Demo execution pipeline from command to visualization**

**Sources:** [src/mjlab/scripts/demo.py:10-37](), [src/mjlab/scripts/play.py:59-170](), [src/mjlab/tasks/registry.py:17]()

---

## Demo Components Mapping

### Code Entity Relationships

```mermaid
graph TB
    subgraph "Entry_Point"
        demo_main["mjlab.scripts.demo:main"]
    end
    
    subgraph "Task_Definition"
        task_id["'Mjlab-Tracking-Flat-Unitree-G1'"]
        load_env["load_env_cfg()"]
        load_rl["load_rl_cfg()"]
    end
    
    subgraph "MDP_Structure"
        MBRLEnvCfg["ManagerBasedRlEnvCfg"]
        MotionCmd["MotionCommandCfg"]
        PlayCfg["PlayConfig"]
    end
    
    subgraph "Simulation_and_Assets"
        G1_Robot["EntityCfg"]
        Scene["SceneCfg"]
    end
    
    demo_main -- "Configures" --> PlayCfg
    demo_main --> task_id
    task_id -- "Resolved via" --> load_env
    task_id -- "Resolved via" --> load_rl
    
    load_env -- "Returns" --> MBRLEnvCfg
    MBRLEnvCfg -- "Contains" --> MotionCmd
    MBRLEnvCfg -- "Contains" --> Scene
    Scene -- "Includes" --> G1_Robot
```

**Diagram: Mapping of demo task configuration to code entities**

### Key Code References

| Component | File/Symbol | Purpose |
|-----------|-------------|---------|
| Demo Entry | `mjlab.scripts.demo:main` [src/mjlab/scripts/demo.py:14]() | Orchestrates asset download and play script |
| Play Configuration | `PlayConfig` [src/mjlab/scripts/play.py:34]() | Dataclass for agent type, checkpoints, and viewer settings |
| Task Loading | `load_env_cfg` [src/mjlab/tasks/registry.py:17]() | Utility to retrieve environment configurations by ID |
| Robot Asset | `EntityCfg` [src/mjlab/asset_zoo/robots/cartpole/cartpole_constants.py:21]() | Configuration class for MuJoCo entities (XML, articulation) |
| Motion Cmd | `MotionCommandCfg` [src/mjlab/tasks/tracking/mdp.py:18]() | Configures reference motion tracking parameters |

**Sources:** [src/mjlab/scripts/demo.py:14-37](), [src/mjlab/scripts/play.py:34-58](), [src/mjlab/tasks/registry.py:17]()

---

## What You Should See

### Browser Viewer
The interactive viewer (Viser) will launch at `http://localhost:8081`. You will see:
- **Unitree G1 Humanoid**: Performing complex tracking motions (e.g., a cartwheel as noted in [src/mjlab/scripts/demo.py:4]()).
- **Reference Visualization**: Debug markers showing the target motion anchors.
- **Interactive Controls**: Ability to change playback speed and camera perspective through the `ViserPlayViewer` [src/mjlab/scripts/play.py:22]().

### Task Details
The demo environment tracks high-dimensional motion data:
- **Motion File**: A `.npz` file containing root and joint reference trajectories [src/mjlab/scripts/csv_to_npz.py:206-214]().
- **Tracking Logic**: Uses `MotionCommandCfg` to feed target states to the reward and observation managers [src/mjlab/scripts/play.py:75-85]().
- **Environment**: `ManagerBasedRlEnv` manages the batched simulation and manager updates [src/mjlab/scripts/play.py:170]().

**Sources:** [src/mjlab/scripts/demo.py:1-5](), [src/mjlab/scripts/play.py:59-183](), [src/mjlab/scripts/csv_to_npz.py:195-214]()

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `Failed to download demo assets` | Network or GCS connectivity | Check internet connection [src/mjlab/scripts/demo.py:21-24](). |
| `No NVIDIA GPU found` | Hardware/Driver mismatch | Ensure Linux + NVIDIA GPU (CUDA 12.4+) [docs/source/installation.rst:17](). |
| Port `8081` in use | Previous demo or other app | Close other Viser instances or use CLI to override port. |

**Sources:** [src/mjlab/scripts/demo.py:21-24](), [docs/source/installation.rst:13-21]()

---

## Next Steps

1. **Create Your Own Task**: Follow the [CartPole Tutorial](notebooks/create_new_task.ipynb) to learn how to define custom robots and MDPs [notebooks/create_new_task.ipynb:19-28]().
2. **Train from Scratch**: Run `uv run train Mjlab-Velocity-Flat-Unitree-G1` to start a new training run [README.md:45-46]().
3. **Preprocess Motions**: Use `csv_to_npz.py` to convert custom CSV motion data into the format required for tracking tasks [src/mjlab/scripts/csv_to_npz.py:1-22]().

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_sim.py](tests/test_sim.py)
- [uv.lock](uv.lock)

</details>



This document provides an overview of mjlab's core architectural components and their interactions. It covers the fundamental systems that power GPU-accelerated RL simulation, including the simulation stack, entity system, scene management, actuators, manager-based environments, and task configuration.

For detailed implementation information about specific subsystems, see:
- Simulation and GPU acceleration: [Simulation Stack](#3.1)
- Entity abstractions and lifecycle: [Entity System](#3.2)
- Scene orchestration: [Scene System](#3.3)
- Actuator control: [Actuator System](#3.4)
- Manager-based environments: [Manager System](#3.5)
- Task configuration: [Task System](#3.6)
- Task registration: [Task Registry](#3.7)
- Visualization: [Viewer System](#3.8)
- Terrain generation: [Terrain System](#3.9)
- Sensor system: [Sensor System](#3.10)

## Architectural Overview

The mjlab architecture is organized into four primary layers that work together to enable efficient GPU-accelerated reinforcement learning simulation.

Title: mjlab System Layers
```mermaid
graph TB
    subgraph "Configuration Layer [Code: ManagerBasedRlEnvCfg]"
        ManagerBasedRlEnvCfg["ManagerBasedRlEnvCfg"]
        SceneCfg["SceneCfg"]
        SimulationCfg["SimulationCfg"]
        MujocoCfg["MujocoCfg"]
        EntityCfg["EntityCfg"]
        ActuatorCfg["ActuatorCfg"]
    end
    
    subgraph "Environment Layer [Code: ManagerBasedRlEnv]"
        ManagerBasedRlEnv["ManagerBasedRlEnv"]
        ActionManager["ActionManager"]
        ObservationManager["ObservationManager"]
        RewardManager["RewardManager"]
        CommandManager["CommandManager"]
        EventManager["EventManager"]
        TerminationManager["TerminationManager"]
        CurriculumManager["CurriculumManager"]
        MetricsManager["MetricsManager"]
    end
    
    subgraph "Scene Layer [Code: Scene]"
        Scene["Scene"]
        Entity["Entity"]
        EntityData["EntityData"]
        Actuators["Actuator List"]
        Sensors["Sensor System"]
    end
    
    subgraph "Simulation Layer [Code: Simulation]"
        Simulation["Simulation"]
        MjModel["mujoco.MjModel"]
        MjData["mujoco.MjData"]
        WpModel["mjwarp.Model"]
        WpData["mjwarp.Data"]
        CudaGraphs["CUDA Graphs"]
    end
    
    ManagerBasedRlEnvCfg --> ManagerBasedRlEnv
    SceneCfg --> Scene
    SimulationCfg --> Simulation
    EntityCfg --> Entity
    ActuatorCfg --> Actuators
    
    ManagerBasedRlEnv --> ActionManager
    ManagerBasedRlEnv --> ObservationManager
    ManagerBasedRlEnv --> RewardManager
    ManagerBasedRlEnv --> CommandManager
    ManagerBasedRlEnv --> EventManager
    ManagerBasedRlEnv --> TerminationManager
    ManagerBasedRlEnv --> CurriculumManager
    ManagerBasedRlEnv --> MetricsManager
    ManagerBasedRlEnv --> Scene
    ManagerBasedRlEnv --> Simulation
    
    Scene --> Entity
    Scene --> Sensors
    Entity --> Actuators
    Entity --> EntityData
    
    Simulation --> MjModel
    Simulation --> MjData
    Simulation --> WpModel
    Simulation --> WpData
    Simulation --> CudaGraphs
    Scene --> Simulation
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-163](), [src/mjlab/sim/sim.py:155-178](), [src/mjlab/scene/scene.py:25-50]()

## Component Responsibilities

### Configuration Dataclasses

The system uses dataclasses to define hierarchical configurations that are validated at instantiation time.

| Component | Purpose | Key Fields |
|-----------|---------|------------|
| `ManagerBasedRlEnvCfg` | Top-level environment configuration | `scene`, `observations`, `actions`, `rewards`, `decimation`, `episode_length_s` |
| `SceneCfg` | Scene composition configuration | `num_envs`, `entities`, `terrain`, `sensors` |
| `SimulationCfg` | Simulation parameters | `nconmax`, `njmax`, `ls_parallel`, `mujoco`, `nan_guard` |
| `MujocoCfg` | MuJoCo-specific physics settings | `timestep`, `integrator`, `solver`, `iterations`, `gravity` |
| `EntityCfg` | Entity definition | `spec_fn`, `init_state`, `actuators` |
| `MetricsTermCfg` | Logging metric configuration | `per_substep`, `reduce` ("mean", "last", "max") |

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-132](), [src/mjlab/sim/sim.py:98-152](), [src/mjlab/sim/sim.py:155-178](), [src/mjlab/managers/metrics_manager.py:18-36]()

### ManagerBasedRlEnv

The `ManagerBasedRlEnv` class is the central orchestrator. It implements the standard RL environment interface while managing multiple specialized components.

Title: ManagerBasedRlEnv Lifecycle
```mermaid
graph LR
    subgraph "ManagerBasedRlEnv Responsibilities"
        Init["Initialization<br/>_load_managers()"]
        Reset["Reset Logic<br/>_reset_idx()"]
        Step["Step Logic<br/>step()"]
        Spaces["Gym Spaces<br/>_configure_gym_env_spaces()"]
    end
    
    Init --> EventManager["EventManager"]
    Init --> CommandManager["CommandManager"]
    Init --> ActionManager["ActionManager"]
    Init --> ObservationManager["ObservationManager"]
    Init --> RewardManager["RewardManager"]
    Init --> TerminationManager["TerminationManager"]
    Init --> CurriculumManager["CurriculumManager"]
    Init --> MetricsManager["MetricsManager"]
    
    Reset --> SimReset["sim.reset()"]
    Reset --> SceneReset["scene.reset()"]
    Reset --> EventApply["event_manager.apply(mode='reset')"]
    Reset --> MetricsReset["metrics_manager.reset()"]
    
    Step --> ActionProcess["action_manager.process_action()"]
    Step --> SimStep["sim.step() × decimation"]
    Step --> RewardCompute["reward_manager.compute()"]
    Step --> TermCheck["termination_manager.compute()"]
    Step --> ObsCompute["observation_manager.compute()"]
    Step --> MetricsCompute["metrics_manager.compute()"]
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:166-189](), [src/mjlab/envs/manager_based_rl_env.py:273-314]()

### Scene

The `Scene` class manages the composition of entities, sensors, and terrain. It compiles entity definitions into a single MuJoCo `MjModel` and provides interfaces for state initialization and updates.

**Key responsibilities:**
- Build MuJoCo specification (`MjSpec`) from `EntityCfg` objects.
- Handle per-world mesh variants through `VariantMetadata` collection.
- Orchestrate selective resets and simulation data synchronization.

**Sources:** [src/mjlab/scene/scene.py:53-72](), [src/mjlab/envs/manager_based_rl_env.py:69-71]()

### Simulation

The `Simulation` class wraps `mujoco_warp` to provide GPU-accelerated physics simulation. It manages the transition between CPU-side MuJoCo models and GPU-side Warp arrays.

Title: Simulation Bridge and Acceleration
```mermaid
graph TB
    subgraph "Simulation Bridges [Code: WarpBridge]"
        MjModel["mujoco.MjModel<br/>(CPU)"]
        MjData["mujoco.MjData<br/>(CPU)"]
        WpModel["mjwarp.Model<br/>(GPU)"]
        WpData["mjwarp.Data<br/>(GPU batched)"]
    end
    
    subgraph "Simulation Methods [Code: Simulation]"
        Forward["forward()<br/>kinematics only"]
        Step["step()<br/>physics timestep"]
        Reset["reset(env_ids)<br/>selective reset"]
    end
    
    subgraph "Optimization [Code: CUDA Graph Capture]"
        CudaCheck["use_cuda_graph check"]
        StepGraph["step_graph"]
        ForwardGraph["forward_graph"]
        ResetGraph["reset_graph"]
    end
    
    MjModel -->|"mjwarp.put_model()"| WpModel
    MjData -->|"mjwarp.put_data(nworld)"| WpData
    
    Forward --> CudaCheck
    Step --> CudaCheck
    Reset --> CudaCheck
    
    CudaCheck -->|"enabled"| StepGraph
    CudaCheck -->|"enabled"| ForwardGraph
    CudaCheck -->|"enabled"| ResetGraph
```

**Sources:** [src/mjlab/sim/sim.py:199-210](), [src/mjlab/sim/sim.py:17-31](), [src/mjlab/sim/sim.py:127-152]()

### Manager System

The manager system decomposes RL functionality into specialized components. 

| Manager | Purpose | Key Methods |
|---------|---------|-------------|
| `ActionManager` | Process and apply policy actions | `process_action()`, `apply_action()` |
| `ObservationManager` | Compute observation vectors | `compute()`, manages history |
| `RewardManager` | Calculate weighted reward sum | `compute()` |
| `CommandManager` | Generate task commands (e.g. velocity) | `compute()`, `reset()` |
| `EventManager` | Handle resets and randomization | `apply(mode)` |
| `TerminationManager` | Detect episode terminations | `compute()` |
| `MetricsManager` | Accumulate per-step metrics | `compute()`, `compute_substep()`, `reset()` |

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:11-37](), [src/mjlab/managers/metrics_manager.py:39-46]()

## Runtime Execution Flow

The environment step involves processing actions, stepping the physics simulation multiple times (decimation), and computing MDP components.

Title: Environment Execution Flow
```mermaid
sequenceDiagram
    participant Policy
    participant Env as ManagerBasedRlEnv
    participant ActionMgr as ActionManager
    participant Scene
    participant Sim as Simulation
    participant Metrics as MetricsManager
    
    Policy->>Env: step(action)
    Env->>ActionMgr: process_action(action)
    
    loop decimation times
        Env->>ActionMgr: apply_action()
        Env->>Scene: write_data_to_sim()
        Env->>Sim: step()
        Note over Sim: CUDA Graph Replay
        Env->>Metrics: compute_substep()
        Env->>Scene: update(dt)
    end
    
    Env->>Metrics: compute()
    Env->>Env: Compute Rewards & Terminations
    Env->>Env: Check Resets
    Env->>Env: Compute Observations
    Env-->>Policy: obs, reward, terminated, truncated, info
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:273-314](), [src/mjlab/managers/metrics_manager.py:135-166]()

## Key Design Patterns

### Metrics Accumulation
The `MetricsManager` allows tracking of non-reward values (e.g., peak power, success rates) using various reduction modes: `mean`, `last`, and `max`. It supports `per_substep` evaluation to capture high-frequency transients within the decimation loop.
**Sources:** [src/mjlab/managers/metrics_manager.py:18-36](), [src/mjlab/managers/metrics_manager.py:39-46]()

### CUDA Graph Capture
The `Simulation` class captures CUDA graphs for `step()`, `forward()`, and `reset()` operations. This eliminates CPU overhead from repeated kernel dispatches. Garbage collection is suspended during capture to prevent destructor calls from being recorded into the graph.
**Sources:** [src/mjlab/sim/sim.py:37-51](), [src/mjlab/sim/sim.py:199-210]()

### Manager-Based Configuration
Tasks are defined by composing "terms" within managers. For example, a reward is a dictionary of `RewardTermCfg` objects. This allows for highly modular environment design without subclassing the main environment class.
**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-88]()

### Built-in Sensor Abstraction
Sensors like `accelerometer`, `gyro`, and `jointpos` are abstracted into a unified `Sensor` system that handles data access from the GPU `WpData` buffers.
**Sources:** [tests/test_builtin_sensor.py:72-103](), [tests/test_builtin_sensor.py:105-147]()

---

# Page: Simulation Stack

# Simulation Stack

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/sim/randomization.py](src/mjlab/sim/randomization.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/sim/sim_data.py](src/mjlab/sim/sim_data.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_sim.py](tests/test_sim.py)
- [tests/test_sim_data.py](tests/test_sim_data.py)

</details>



The Simulation Stack provides GPU-accelerated physics simulation through MuJoCo-Warp integration. The `Simulation` class orchestrates parallel execution of multiple environments, manages CUDA graph optimization, and exposes simulation state through PyTorch tensors.

Related pages:
- [3.2 Entity System]() — High-level abstractions over simulation data
- [3.3 Scene System]() — Builds MuJoCo models from entities
- [4.8 Domain Randomization]() — Uses `expand_model_fields` for per-environment parameters

---

## Overview

The Simulation Stack bridges Python RL code and GPU-accelerated physics:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| **Simulation** | Orchestrator managing GPU execution and CUDA graphs | `Simulation` [src/mjlab/sim/sim.py:199-216]() |
| **Configuration** | Physics parameters and optimization settings | `SimulationCfg`, `MujocoCfg` [src/mjlab/sim/sim.py:98-178]() |
| **Data Bridge** | Zero-copy PyTorch tensor interface to MuJoCo data | `WarpBridge`, `TorchArray` [src/mjlab/sim/sim_data.py:15-194]() |

The stack enables thousands of parallel environments executing physics steps simultaneously on GPU, with CUDA graph capture for maximum throughput.

**Sources:** [src/mjlab/sim/sim.py:199-216](), [src/mjlab/sim/sim_data.py:1-194]()

---

## Architecture

### System Components

**Simulation Stack Layers**

```mermaid
graph TB
    subgraph "Python API Layer"
        Sim["Simulation"]
        SimCfg["SimulationCfg"]
        MjCfg["MujocoCfg"]
        NanGuard["NanGuard"]
    end
    
    subgraph "Bridge Layer (sim_data.py)"
        WarpBridge["WarpBridge"]
        TorchArray["TorchArray"]
        ModelBridge["sim.model<br/>(ModelBridge)"]
        DataBridge["sim.data<br/>(DataBridge)"]
    end
    
    subgraph "MuJoCo-Warp Layer"
        WpModel["sim.wp_model<br/>(mjwarp.Model)"]
        WpData["sim.wp_data<br/>(mjwarp.Data)"]
        MjStep["mjwarp.step()"]
        MjForward["mjwarp.forward()"]
        MjReset["mjwarp.reset_data()"]
    end
    
    subgraph "CUDA Optimization Layer"
        StepGraph["sim.step_graph"]
        ForwardGraph["sim.forward_graph"]
        ResetGraph["sim.reset_graph"]
        WpDevice["sim.wp_device<br/>(warp.Device)"]
    end
    
    Sim --> SimCfg
    Sim --> MjCfg
    Sim --> NanGuard
    Sim --> ModelBridge
    Sim --> DataBridge
    
    ModelBridge --> WarpBridge
    DataBridge --> WarpBridge
    WarpBridge --> TorchArray
    
    ModelBridge --> WpModel
    DataBridge --> WpData
    
    Sim --> StepGraph
    Sim --> ForwardGraph
    Sim --> ResetGraph
    
    StepGraph -.captures.-> MjStep
    ForwardGraph -.captures.-> MjForward
    ResetGraph -.captures.-> MjReset
    
    MjStep --> WpModel
    MjStep --> WpData
    MjForward --> WpModel
    MjForward --> WpData
    MjReset --> WpModel
    MjReset --> WpData
    
    StepGraph --> WpDevice
    ForwardGraph --> WpDevice
    ResetGraph --> WpDevice
```

**Sources:** [src/mjlab/sim/sim.py:199-316](), [src/mjlab/sim/sim_data.py:183-228]()

---

## Simulation Class

The `Simulation` class is the main entry point for GPU-accelerated physics. It wraps MuJoCo-Warp objects and provides methods for stepping, resetting, and querying simulation state.

### Core Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `cfg` | `SimulationCfg` | Configuration parameters [src/mjlab/sim/sim.py:231-231]() |
| `num_envs` | `int` | Number of parallel environments [src/mjlab/sim/sim.py:234-234]() |
| `device` | `str` | Device identifier (e.g. "cuda:0") [src/mjlab/sim/sim.py:232-232]() |
| `wp_device` | `wp.Device` | Warp device handle [src/mjlab/sim/sim.py:233-233]() |
| `mj_model` | `mujoco.MjModel` | Compiled MuJoCo model [src/mjlab/sim/sim.py:266-266]() |
| `mj_data` | `mujoco.MjData` | Single-environment MuJoCo data [src/mjlab/sim/sim.py:267-267]() |
| `wp_model` | `mjwarp.Model` | GPU model (batched) [src/mjlab/sim/sim.py:269-269]() |
| `wp_data` | `mjwarp.Data` | GPU data (batched) [src/mjlab/sim/sim.py:274-274]() |
| `model` | `ModelBridge` | PyTorch interface to model [src/mjlab/sim/sim.py:284-284]() |
| `data` | `DataBridge` | PyTorch interface to data [src/mjlab/sim/sim.py:285-285]() |

**Sources:** [src/mjlab/sim/sim.py:231-285]()

### Initialization Flow

**Simulation.__init__() Sequence**

```mermaid
sequenceDiagram
    participant User
    participant Sim as "Simulation"
    participant MjAPI as "mujoco"
    participant MjWarp as "mjwarp"
    participant Warp as "warp"
    
    User->>Sim: "Simulation(num_envs, cfg, model, device)"
    Note over Sim: "self.cfg = cfg<br/>self.device = device<br/>self.num_envs = num_envs"
    
    Sim->>MjAPI: "cfg.mujoco.apply(model)"
    Note over MjAPI: "model.opt.timestep = cfg.mujoco.timestep<br/>model.opt.solver = cfg.mujoco.solver<br/>model.opt.gravity = cfg.mujoco.gravity"
    
    Sim->>MjAPI: "self._mj_data = MjData(model)"
    Sim->>MjAPI: "mj_forward(model, data)"
    Note over MjAPI: "Initialize single-env reference data"
    
    Sim->>Warp: "wp.ScopedDevice(device)"
    Sim->>MjWarp: "self._wp_model = mjwarp.put_model(model)"
    Note over MjWarp: "Transfer model to GPU<br/>Set broadphase and filters"
    
    Sim->>MjWarp: "self._wp_data = mjwarp.put_data(model, data,<br/>nworld=num_envs, nconmax, njmax)"
    Note over MjWarp: "Allocate batched GPU arrays:<br/>qpos[num_envs, nq]<br/>qvel[num_envs, nv]<br/>ctrl[num_envs, nu]"
    
    Sim->>Sim: "self._model_bridge = WarpBridge(wp_model, nworld=num_envs)"
    Sim->>Sim: "self._data_bridge = WarpBridge(wp_data)"
    Note over Sim: "Create PyTorch tensor interface<br/>sim.model, sim.data"
    
    Sim->>Sim: "self.create_graph()"
    Note over Sim: "Capture CUDA graphs for<br/>step(), forward(), reset()"
    
    Sim->>Sim: "self.nan_guard = NanGuard(cfg.nan_guard, num_envs, model)"
```

**Sources:** [src/mjlab/sim/sim.py:221-298]()

---

## Configuration

### SimulationCfg

The `SimulationCfg` dataclass configures simulation-level parameters:

| Field | Type | Default | Purpose |
|-------|------|---------|---------|
| `nconmax` | `int \| None` | `None` | Max contacts per world [src/mjlab/sim/sim.py:157-161]() |
| `njmax` | `int \| None` | `None` | Max constraints per world [src/mjlab/sim/sim.py:162-166]() |
| `broadphase` | `Literal` | `None` | Collision algorithm [src/mjlab/sim/sim.py:168-169]() |
| `broadphase_filter` | `tuple` | `None` | Bounding-volume filters [src/mjlab/sim/sim.py:170-173]() |
| `mujoco` | `MujocoCfg` | `MujocoCfg()` | Physics parameters [src/mjlab/sim/sim.py:176-176]() |
| `nan_guard` | `NanGuardCfg` | `NanGuardCfg()` | NaN detection settings [src/mjlab/sim/sim.py:177-177]() |

**Sources:** [src/mjlab/sim/sim.py:156-177]()

### MujocoCfg

The `MujocoCfg` dataclass specifies MuJoCo physics parameters and applies them to `MjModel` via `apply()` [src/mjlab/sim/sim.py:127-153]().

| Category | Fields | Purpose |
|----------|--------|---------|
| **Integrator** | `timestep`, `integrator` | Time step and method [src/mjlab/sim/sim.py:102-103]() |
| **Friction** | `impratio`, `cone` | Friction model [src/mjlab/sim/sim.py:106-107]() |
| **Solver** | `jacobian`, `solver`, `iterations`, `tolerance` | Solver config [src/mjlab/sim/sim.py:110-113]() |
| **Line Search** | `ls_iterations`, `ls_tolerance` | Line search parameters [src/mjlab/sim/sim.py:114-115]() |
| **Other** | `gravity`, `disableflags`, `enableflags` | Global settings [src/mjlab/sim/sim.py:119-125]() |

**Sources:** [src/mjlab/sim/sim.py:98-153](), [tests/test_sim.py:49-63]()

---

## MuJoCo-Warp Integration

### Model and Data Transfer

The Simulation class uses `mjwarp.put_model()` [src/mjlab/sim/sim.py:269-269]() and `mjwarp.put_data()` [src/mjlab/sim/sim.py:274-274]() to transfer MuJoCo structures to GPU.

**Sources:** [src/mjlab/sim/sim.py:269-278]()

### WarpBridge and TorchArray

The `WarpBridge` class [src/mjlab/sim/sim_data.py:183-194]() wraps `mjwarp.Model` and `mjwarp.Data` to provide a PyTorch tensor interface. It uses `TorchArray` [src/mjlab/sim/sim_data.py:15-40]() to wrap individual `wp.array` objects as `torch.Tensor` proxies with zero-copy memory sharing [src/mjlab/sim/sim_data.py:27-27]().

```mermaid
graph TB
    subgraph "WarpBridge Interface"
        Bridge["WarpBridge"]
        Cache["_wrapped_cache"]
    end
    
    subgraph "Warp Arrays"
        WarpArray["wp.array<br/>(GPU memory)"]
    end
    
    subgraph "PyTorch Tensors"
        Tensor["TorchArray (torch.Tensor proxy)<br/>(zero-copy view)"]
    end
    
    Bridge --> Cache
    Bridge --> WarpArray
    Cache --> Tensor
    WarpArray -.->|"wp.to_torch()"| Tensor
```

**Sources:** [src/mjlab/sim/sim_data.py:15-194]()

---

## CUDA Graphs

CUDA graphs capture kernel sequences and replay them with a single launch.

### Graph Capture and Replay

The `Simulation` class captures graphs for `step()`, `forward()`, and `reset()` [src/mjlab/sim/sim.py:312-330](). Capture is performed within `_suspend_gc()` [src/mjlab/sim/sim.py:37-51]() to prevent the garbage collector from finalizing stale Warp Graph objects during capture, which could corrupt the graph [src/mjlab/sim/sim.py:41-43]().

**Critical Warning: Graph Invalidation**
A captured graph holds pointers to GPU memory addresses. If arrays are replaced (e.g., via `expand_model_fields()`), the graph **must** be re-captured via `create_graph()` [src/mjlab/sim/sim.py:202-216]().

**Sources:** [src/mjlab/sim/sim.py:37-51](), [src/mjlab/sim/sim.py:199-216](), [src/mjlab/sim/sim.py:312-330]()

---

## Core Operations

### Step Execution

The `step()` method [src/mjlab/sim/sim.py:364-374]() advances simulation by one physics timestep. It uses `wp.capture_launch()` if graphs are available [src/mjlab/sim/sim.py:371-371]().

### Forward Kinematics

The `forward()` method [src/mjlab/sim/sim.py:356-362]() recomputes derived quantities (like `xpos` or sensors) from the current `qpos` without advancing time.

### Reset

The `reset()` method [src/mjlab/sim/sim.py:376-394]() restores environments to their initial state, supporting selective resets via an environment ID mask [src/mjlab/sim/sim.py:381-384]().

**Sources:** [src/mjlab/sim/sim.py:356-394](), [tests/test_sim.py:114-162]()

---

## Domain Randomization Support

The `expand_model_fields` utility [src/mjlab/sim/randomization.py:20-57]() enables per-environment model parameters by tiling existing 1D model arrays into 2D (per-world) arrays.

### Field Expansion Process

**expand_model_fields() Flow**

```mermaid
graph TD
    Call["sim.expand_model_fields(fields)"]
    Expand["expand_model_fields(wp_model, num_envs, fields)"]
    Note1["Arrays tiled via repeat_array_kernel"]
    
    ClearCache["self._model_bridge._wrapped_cache.clear()"]
    RecreateGraph["self.create_graph()"]
    
    Call --> Expand
    Expand --> Note1
    Note1 --> ClearCache
    ClearCache --> RecreateGraph
```

**Sources:** [src/mjlab/sim/sim.py:410-424](), [src/mjlab/sim/randomization.py:20-57]()

### Default Value Caching

The `get_default_field()` method [src/mjlab/sim/sim.py:426-444]() retrieves original model values from the C MuJoCo model to prevent accumulation during randomization. It caches these values in `_default_model_fields` [src/mjlab/sim/sim.py:435-435]().

**Sources:** [src/mjlab/sim/sim.py:426-444]()

---

# Page: Entity System

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/entity/index.rst](docs/source/entity/index.rst)
- [docs/source/entity/per_world_mesh.rst](docs/source/entity/per_world_mesh.rst)
- [src/mjlab/entity/__init__.py](src/mjlab/entity/__init__.py)
- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/entity/variants.py](src/mjlab/entity/variants.py)
- [src/mjlab/scene/scene.py](src/mjlab/scene/scene.py)
- [src/mjlab/utils/spec.py](src/mjlab/utils/spec.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_scene.py](tests/test_scene.py)
- [tests/test_variants.py](tests/test_variants.py)

</details>



## Purpose and Scope

The Entity System provides abstractions for representing physical objects in the simulation. An `Entity` is a configurable object that can be compiled into MuJoCo's simulation model and queried/modified at runtime through a structured data interface.

This page covers entity types, the entity lifecycle (compilation vs runtime phases), configuration options, indexing mechanisms, and the write-forward-read pattern for state access.

**Sources:** [src/mjlab/entity/entity.py:117-145]()

---

## Entity Type Matrix

Entities in mjlab are categorized along two dimensions:

1. **Base Type**: Fixed (welded to world) or Floating (6-DOF freejoint) [src/mjlab/entity/entity.py:124-127]()
2. **Articulation**: Non-articulated (no joints) or Articulated (has joints) [src/mjlab/entity/entity.py:128-130]()

Fixed non-articulated entities can optionally be **mocap bodies**, allowing their pose to be set directly each timestep rather than being determined by physics. This is achieved via `auto_wrap_fixed_base_mocap` which wraps fixed bases in a mocap body to allow per-environment placement [src/mjlab/utils/spec.py:151-165]().

### Entity Type Matrix

| Type | Example | `is_fixed_base` | `is_articulated` | `is_actuated` |
|------|---------|-----------------|------------------|---------------|
| Fixed Non-articulated | Table, wall | `True` | `False` | `False` |
| Fixed Articulated | Robot arm, door | `True` | `True` | `True`/`False` |
| Floating Non-articulated | Box, ball, mug | `False` | `False` | `False` |
| Floating Articulated | Humanoid, quadruped | `False` | `True` | `True`/`False` |

**Sources:** [src/mjlab/entity/entity.py:137-145](), [docs/source/entity/index.rst:23-52]()

---

## Entity Lifecycle

Entities progress through two distinct phases:

### Compilation Phase

```mermaid
graph LR
    EntityCfg["EntityCfg"] --> Build["Entity.__init__()"]
    Build --> SpecFn["spec_fn()"]
    SpecFn --> MjSpec["MjSpec"]
    MjSpec --> Editors["Apply Spec Editors<br/>(lights, cameras, etc)"]
    Editors --> AddAct["Add Actuators"]
    AddAct --> AddKey["Add Initial State Keyframe"]
    AddKey --> Compile["Entity.compile()"]
    Compile --> MjModel["MjModel"]
```

**Compilation Phase Diagram**

During compilation, the entity configuration is transformed into a MuJoCo specification (`MjSpec`) and then compiled into an `MjModel`. This phase:

1. Calls `spec_fn()` to obtain the base `MjSpec`. If it is a `VariantEntityCfg`, it calls `build_merged_variant_spec` instead [src/mjlab/entity/entity.py:157-163]().
2. Applies spec editors (lights, cameras, textures, materials, collisions) [src/mjlab/entity/entity.py:189-198]().
3. Adds actuators to the spec based on `EntityArticulationInfoCfg` [src/mjlab/entity/entity.py:199-225]().
4. Creates an initial state keyframe [src/mjlab/entity/entity.py:227-231]().
5. Compiles to `MjModel` via `self._spec.compile()` [src/mjlab/entity/entity.py:421-422]().

**Sources:** [src/mjlab/entity/entity.py:147-231](), [src/mjlab/entity/variants.py:12-18]()

### Runtime Phase

```mermaid
graph TB
    MjModel["MjModel"] --> SimInit["Simulation.__init__()"]
    SimInit --> WarpModel["mjwarp.Model"]
    SimInit --> WarpData["mjwarp.Data"]
    
    MjModel --> EntInit["Entity.initialize()"]
    WarpModel --> EntInit
    WarpData --> EntInit
    
    EntInit --> Indexing["EntityIndexing<br/>body_ids, joint_ids<br/>q_adr, v_adr, ctrl_ids"]
    EntInit --> EntData["EntityData<br/>Read/Write Interface"]
    
    Indexing --> EntData
    WarpModel --> EntData
    WarpData --> EntData
    
    EntData --> ReadProps["Read Properties<br/>root_link_pose_w<br/>joint_pos, joint_vel<br/>body_link_pose_w"]
    
    EntData --> WriteMethods["Write Methods<br/>write_root_state<br/>write_root_pose<br/>write_root_velocity"]
```

**Runtime Phase Diagram**

The runtime phase initializes the entity with the simulation via `Entity.initialize()`, creating:

1. **`EntityIndexing`**: Maps entity-local names/indices to global simulation arrays (e.g., `body_ids`, `joint_q_adr`) [src/mjlab/entity/entity.py:29-67]().
2. **`EntityData`**: Provides structured read/write access to simulation state [src/mjlab/entity/data.py:34-75]().

**Sources:** [src/mjlab/entity/entity.py:424-583](), [src/mjlab/entity/data.py:34-75]()

---

## Entity Configuration

### EntityCfg

The `EntityCfg` dataclass defines how to construct an entity:

```python
@dataclass
class EntityCfg:
    @dataclass
    class InitialStateCfg:
        pos: tuple[float, float, float] = (0.0, 0.0, 0.0)
        rot: tuple[float, float, float, float] = (1.0, 0.0, 0.0, 0.0)
        lin_vel: tuple[float, float, float] = (0.0, 0.0, 0.0)
        ang_vel: tuple[float, float, float] = (0.0, 0.0, 0.0)
        joint_pos: dict[str, float] | None = field(default_factory=lambda: {".*": 0.0})
        joint_vel: dict[str, float] = field(default_factory=lambda: {".*": 0.0})
    
    init_state: InitialStateCfg = field(default_factory=InitialStateCfg)
    spec_fn: Callable[[], mujoco.MjSpec] = field(...)
    articulation: EntityArticulationInfoCfg | None = None
    sort_actuators: bool = False
    
    # Spec editors
    lights: tuple[spec_cfg.LightCfg, ...] = field(default_factory=tuple)
    cameras: tuple[spec_cfg.CameraCfg, ...] = field(default_factory=tuple)
    textures: tuple[spec_cfg.TextureCfg, ...] = field(default_factory=tuple)
    materials: tuple[spec_cfg.MaterialCfg, ...] = field(default_factory=tuple)
    collisions: tuple[spec_cfg.CollisionCfg, ...] = field(default_factory=tuple)
```

**Key Configuration Fields:**

| Field | Purpose |
|-------|---------|
| `spec_fn` | Function returning `MjSpec` (loads XML, creates procedural spec) [src/mjlab/entity/entity.py:85-87]() |
| `init_state` | Initial pose, velocity, and joint configuration [src/mjlab/entity/entity.py:72-83]() |
| `articulation` | Actuator definitions and joint limit factors [src/mjlab/entity/entity.py:112-115]() |
| `sort_actuators` | If True, reorders `model.ctrl` to follow joint definition order [src/mjlab/entity/entity.py:89-93]() |

**Sources:** [src/mjlab/entity/entity.py:70-101]()

---

## Entity Indexing

`EntityIndexing` maps entity elements to global simulation indices and addresses:

### EntityIndexing Structure

```mermaid
graph TB
    subgraph "MjSpec Elements"
        Bodies["bodies: tuple[MjsBody, ...]"]
        Joints["joints: tuple[MjsJoint, ...]"]
        Geoms["geoms: tuple[MjsGeom, ...]"]
        Sites["sites: tuple[MjsSite, ...]"]
        Tendons["tendons: tuple[MjsTendon, ...]"]
        Actuators["actuators: tuple[MjsActuator, ...] | None"]
    end
    
    subgraph "Global Indices"
        BodyIDs["body_ids: torch.Tensor"]
        GeomIDs["geom_ids: torch.Tensor"]
        SiteIDs["site_ids: torch.Tensor"]
        TendonIDs["tendon_ids: torch.Tensor"]
        JointIDs["joint_ids: torch.Tensor"]
        CtrlIDs["ctrl_ids: torch.Tensor"]
        MocapID["mocap_id: int | None"]
    end
    
    subgraph "Array Addresses"
        JointQAdr["joint_q_adr: torch.Tensor<br/>(qpos addresses)"]
        JointVAdr["joint_v_adr: torch.Tensor<br/>(qvel addresses)"]
        FreeQAdr["free_joint_q_adr: torch.Tensor<br/>(root qpos)"]
        FreeVAdr["free_joint_v_adr: torch.Tensor<br/>(root qvel)"]
    end
    
    Bodies --> BodyIDs
    Joints --> JointIDs
    Joints --> JointQAdr
    Joints --> JointVAdr
    Geoms --> GeomIDs
    Sites --> SiteIDs
    Tendons --> TendonIDs
    Actuators --> CtrlIDs
```

**EntityIndexing Structure Diagram**

The indexing is computed during `Entity.initialize()` and enables efficient batch operations. It specifically handles `free_joint_q_adr` and `free_joint_v_adr` for floating base entities [src/mjlab/entity/entity.py:59-62]().

**Sources:** [src/mjlab/entity/entity.py:29-67](), [src/mjlab/entity/entity.py:911-974]()

---

## EntityData and State Access

`EntityData` provides the runtime interface for reading and writing entity state. It wraps `mjwarp.Data` and `mjwarp.Model` with entity-specific indexing.

### EntityData Structure

```mermaid
graph TB
    subgraph "Core References"
        Indexing["indexing: EntityIndexing"]
        Data["data: mjwarp.Data"]
        Model["model: mjwarp.Model"]
    end
    
    subgraph "Default States"
        DefRoot["default_root_state"]
        DefJointPos["default_joint_pos"]
        DefJointVel["default_joint_vel"]
        DefLimits["default_joint_pos_limits"]
    end
    
    subgraph "Target Buffers (num_envs × dim)"
        JPosTarget["joint_pos_target"]
        JVelTarget["joint_vel_target"]
        JEffortTarget["joint_effort_target"]
        TendonTarget["tendon_len/vel/effort_target"]
        SiteTarget["site_effort_target"]
    end
    
    subgraph "Read Properties (from mjwarp.Data)"
        RootProps["root_link_pose_w<br/>root_link_vel_w<br/>root_com_pose_w"]
        BodyProps["body_link_pose_w<br/>body_link_vel_w<br/>body_com_pose_w"]
        JointProps["joint_pos<br/>joint_vel<br/>joint_acc"]
        GeomSite["geom_pose_w<br/>site_pose_w"]
    end
    
    subgraph "Write Methods (to mjwarp.Data)"
        WriteRoot["write_root_state<br/>write_root_pose<br/>write_root_velocity"]
        WriteJoint["write_joint_state<br/>write_joint_position<br/>write_joint_velocity"]
        WriteCtrl["write_ctrl"]
        WriteWrench["write_external_wrench"]
        WriteMocap["write_mocap_pose"]
    end
    
    Indexing --> RootProps
    Indexing --> BodyProps
    Indexing --> JointProps
    Indexing --> WriteRoot
    Indexing --> WriteJoint
    Indexing --> WriteCtrl
    
    Data --> RootProps
    Data --> WriteRoot
    Model --> RootProps
```

**EntityData Architecture Diagram**

**Sources:** [src/mjlab/entity/data.py:35-74]()

### Read Properties vs Write Methods

| Category | Read Properties | Write Methods |
|----------|----------------|---------------|
| **Root** | `root_link_pose_w`, `root_link_vel_w`, `root_com_pose_w`, `root_com_vel_w` | `write_root_state()`, `write_root_pose()`, `write_root_velocity()`, `write_root_com_velocity()` |
| **Body** | `body_link_pose_w`, `body_link_vel_w`, `body_com_pose_w`, `body_com_vel_w` | `write_external_wrench()` |
| **Joint** | `joint_pos`, `joint_vel`, `joint_acc`, `joint_pos_biased` | `write_joint_state()`, `write_joint_position()`, `write_joint_velocity()` |
| **Geom** | `geom_pose_w`, `geom_vel_w` | N/A |
| **Site** | `site_pose_w`, `site_vel_w` | N/A |
| **Tendon** | `tendon_len`, `tendon_vel` | N/A |
| **Control** | `actuator_force`, `generalized_force` | `write_ctrl()` |
| **Mocap** | N/A | `write_mocap_pose()` |

**Sources:** [src/mjlab/entity/data.py:85-235](), [src/mjlab/entity/data.py:237-540]()

---

## Write-Forward-Read Pattern

`EntityData` follows a **write-forward-read** pattern: write methods modify `qpos`/`qvel` directly, but read properties come from derived quantities (`xpos`, `xquat`, etc.) that require `sim.forward()` to update.

### Write-Forward-Read Flow

```mermaid
sequenceDiagram
    participant Code
    participant EntityData
    participant WarpData as mjwarp.Data
    participant Simulation
    
    Code->>EntityData: write_root_pose(pose)
    EntityData->>WarpData: data.qpos[env_ids, q_adr] = pose
    Note over WarpData: qpos updated<br/>xpos STALE
    
    Code->>EntityData: root_link_pose_w (read)
    EntityData->>WarpData: data.xpos, data.xquat
    EntityData-->>Code: Returns STALE values
    Note over Code: Incorrect!
    
    Code->>Simulation: sim.forward()
    Simulation->>WarpData: Update xpos, xquat from qpos
    Note over WarpData: xpos CURRENT
    
    Code->>EntityData: root_link_pose_w (read)
    EntityData->>WarpData: data.xpos, data.xquat
    EntityData-->>Code: Returns CURRENT values
    Note over Code: Correct!
```

**Write-Forward-Read Sequence Diagram**

**Sources:** [src/mjlab/entity/data.py:38-42](), [tests/test_entity_data.py:205-220]()

---

## Heterogeneous Worlds

For scenes that need different mesh assets in different parallel worlds, mjlab uses `VariantEntityCfg`. This allows different worlds to use different meshes while sharing the same compiled scene and body/joint topology [docs/source/entity/per_world_mesh.rst:6-16]().

### Variant Assembly

mjlab merges every variant's mesh assets into a single `MjSpec` and provides enough mesh-geom slots to cover the maximum mesh count used by any variant for a given `(body, role)` bucket [docs/source/entity/per_world_mesh.rst:103-113]().

**Sources:** [src/mjlab/entity/variants.py:1-35](), [docs/source/entity/per_world_mesh.rst:1-113]()

---

## Target Buffers and Actuator Integration

For actuated entities, `EntityData` maintains **target buffers** that store desired actuator setpoints.

### Target Buffer Allocation

Target buffers are allocated during `Entity.initialize()` based on the transmission types present in the entity's actuators [src/mjlab/entity/entity.py:509-548]().

| Buffer | Transmission Type |
|--------|-------------------|
| `joint_pos_target` | `TransmissionType.JOINT` |
| `tendon_len_target` | `TransmissionType.TENDON` |
| `site_effort_target` | `TransmissionType.SITE` |

**Sources:** [src/mjlab/entity/entity.py:509-548](), [src/mjlab/actuator/actuator.py:14-16]()

### Actuator Control Flow

```mermaid
graph LR
    ActionMgr["ActionManager<br/>process_action()"] --> SetTargets["entity.set_joint_*_target()"]
    SetTargets --> TargetBuf["Target Buffers<br/>(joint_pos_target, etc)"]
    
    EnvStep["Environment.step()"] --> WriteData["entity.write_data_to_sim()"]
    WriteData --> ApplyCtrl["_apply_actuator_controls()"]
    
    ApplyCtrl --> Builtin["BuiltinActuatorGroup.apply_controls()"]
    ApplyCtrl --> Custom["Custom Actuators (loop)"]
    
    TargetBuf --> Builtin
    TargetBuf --> Custom
    
    Builtin --> WriteCtrl["write_ctrl()"]
    Custom --> WriteCtrl
    WriteCtrl --> MjData["mjwarp.Data.ctrl"]
```

**Actuator Control Flow Diagram**

**Sources:** [src/mjlab/entity/entity.py:595-596](), [src/mjlab/entity/entity.py:976-980]()

---

## Key Takeaways

1. **Two-phase lifecycle**: Compilation (config → spec → model) and runtime (model → indexing + data).
2. **Write-Forward-Read**: Derived quantities in `EntityData` require `sim.forward()` after writing `qpos`/`qvel`.
3. **EntityIndexing**: Centralizes global indices for bodies, joints, and actuators to enable batched GPU operations.
4. **Heterogeneous Worlds**: `VariantEntityCfg` allows per-world mesh variation within a single batched simulation.
5. **Target Buffers**: Actuators operate by reading from `EntityData` target buffers and writing to `mjwarp.Data.ctrl`.

**Sources:** All sections above.

---

# Page: Scene System

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/scene/scene.py](src/mjlab/scene/scene.py)
- [src/mjlab/terrains/terrain_entity.py](src/mjlab/terrains/terrain_entity.py)
- [src/mjlab/utils/spec.py](src/mjlab/utils/spec.py)
- [src/mjlab/utils/spec_config.py](src/mjlab/utils/spec_config.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_scene.py](tests/test_scene.py)
- [tests/test_spec_config.py](tests/test_spec_config.py)
- [tests/test_terrain_proportion_spawning.py](tests/test_terrain_proportion_spawning.py)

</details>



The Scene System orchestrates the construction and management of simulation environments in mjlab. It combines entities (robots and objects), sensors, and terrain into a unified MuJoCo model specification, handles parallel environment placement through environment origins, and provides lifecycle management for all components during simulation.

## System Context

The Scene sits between entity definitions and GPU-accelerated simulation:

Title: Scene Architecture Context
```mermaid
graph TB
    EnvCfg["ManagerBasedRlEnvCfg<br/>scene: SceneCfg"]
    SceneCfg["SceneCfg<br/>entities, sensors, terrain"]
    EntityCfgs["EntityCfg objects<br/>Robot, objects"]
    
    Scene["Scene<br/>compile(), initialize()<br/>reset(), update()"]
    MjModel["mujoco.MjModel<br/>Compiled specification"]
    Sim["Simulation<br/>GPU-accelerated physics"]
    EntityObjs["Entity objects<br/>with EntityData"]
    
    EnvCfg --> SceneCfg
    SceneCfg --> EntityCfgs
    SceneCfg --> Scene
    EntityCfgs --> Scene
    Scene -->|"compile()"| MjModel
    MjModel --> Sim
    Scene -->|"initialize(model, data)"| EntityObjs
    Sim --> EntityObjs
    
    style Scene fill:none
    style MjModel fill:none
    style Sim fill:none
```

**Key Relationships:**

- **Configuration**: `Scene` receives `SceneCfg` containing entity and terrain definitions [src/mjlab/scene/scene.py:25-50]().
- **Compilation**: `Scene` builds and compiles `mujoco.MjSpec` into `mujoco.MjModel` [src/mjlab/scene/scene.py:71-72]().
- **Simulation Setup**: The compiled model is used to create a `Simulation` instance which manages the GPU-accelerated `mjwarp.Model` and `mjwarp.Data` [tests/test_scene.py:107-114]().
- **Entity Initialization**: `Scene` initializes entities with the compiled model and simulation data [src/mjlab/scene/scene.py:162-172]().
- **Lifecycle Management**: The environment calls `scene.reset()`, `scene.update()`, and `scene.write_data_to_sim()` during execution [src/mjlab/scene/scene.py:190-205]().

Sources: [src/mjlab/scene/scene.py:25-205](), [tests/test_scene.py:104-118]()

## Purpose and Responsibilities

The `Scene` class serves as the central orchestrator with the following responsibilities:

- **Model Construction**: Assembles entities, sensors, and terrain into a single `mujoco.MjSpec` [src/mjlab/scene/scene.py:62-67]().
- **Name Prefixing**: Attaches entities with unique prefixes (e.g., `"robot/"`) to avoid naming conflicts [src/mjlab/scene/scene.py:221-224]().
- **Keyframe Merging**: Combines initial state keyframes from multiple entities into a single scene keyframe named `init_state` [src/mjlab/scene/scene.py:208-231]().
- **Environment Origins**: Computes positions for parallel environments, either from terrain grids or default spacing [src/mjlab/scene/scene.py:104-109]().
- **Lifecycle Coordination**: Synchronizes initialization, reset, and physics updates across all components [src/mjlab/scene/scene.py:162-205]().
- **Sensor Integration**: Manages the `SensorContext` for rendering-based or raycast sensors [src/mjlab/scene/scene.py:177-188]().

Sources: [src/mjlab/scene/scene.py:52-231]()

## Scene Configuration

The `SceneCfg` dataclass defines the scene structure:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `num_envs` | `int` | `1` | Number of parallel environments [src/mjlab/scene/scene.py:28-29]() |
| `env_spacing` | `float` | `2.0` | Spacing between environment origins [src/mjlab/scene/scene.py:31-32]() |
| `terrain` | `TerrainEntityCfg \| None` | `None` | Optional terrain configuration [src/mjlab/scene/scene.py:34-35]() |
| `entities` | `dict[str, EntityCfg]` | `{}` | Mapping of names to entity configs [src/mjlab/scene/scene.py:37-38]() |
| `sensors` | `tuple[SensorCfg, ...]` | `()` | Sensors to attach to the scene [src/mjlab/scene/scene.py:40-41]() |
| `extent` | `float \| None` | `None` | Override for `mjModel.stat.extent` [src/mjlab/scene/scene.py:43-45]() |
| `spec_fn` | `Callable[[MjSpec], None] \| None` | `None` | Final modification callback [src/mjlab/scene/scene.py:47-49]() |

Sources: [src/mjlab/scene/scene.py:25-50]()

## Scene Construction and Initialization Flow

Title: Construction to Runtime Data Flow
```mermaid
graph TD
    subgraph "Phase 1: Construction (Scene.__init__)"
        Config["SceneCfg"] --> Constructor["Scene.__init__"]
        Constructor --> LoadTemplate["Load scene.xml<br/>MjSpec.from_file()"]
        LoadTemplate --> SetExtent["Set spec.stat.extent<br/>(if configured)"]
        SetExtent --> AddTerrain["_add_terrain()<br/>Attach TerrainEntity"]
        AddTerrain --> AddEntities["_add_entities()<br/>Attach entities with prefixes"]
        AddEntities --> MergeKeyframes["Merge entity keyframes<br/>into init_state"]
        MergeKeyframes --> AddSensors["_add_sensors()<br/>Edit spec with sensors"]
        AddSensors --> SpecFn["spec_fn(spec)<br/>(if configured)"]
    end
    
    subgraph "Phase 2: Compilation"
        SpecFn --> Compile["scene.compile()<br/>→ mujoco.MjModel"]
    end
    
    subgraph "Phase 3: Simulation Setup"
        Compile --> SimInit["Simulation(model=compiled_model)<br/>Create mjwarp.Model, mjwarp.Data"]
    end
    
    subgraph "Phase 4: Entity Initialization"
        SimInit --> SceneInit["scene.initialize(mj_model, model, data)"]
        SceneInit --> EntityInit["entity.initialize()<br/>Create EntityData, EntityIndexing"]
        SceneInit --> SensorInit["sensor.initialize()<br/>Setup sensor buffers"]
        SensorInit --> SensorCtx["Create SensorContext<br/>(if needed)"]
    end
```

**Construction Phases:**

1. **Template Loading**: Loads a base `scene.xml` using `mujoco.MjSpec.from_file()` [src/mjlab/scene/scene.py:62]().
2. **Terrain Addition**: Attaches the `TerrainEntity` which provides environment origins [src/mjlab/scene/scene.py:65]().
3. **Entity Attachment**: Entities are built from config and attached to the worldbody frame with a name prefix [src/mjlab/scene/scene.py:208-224]().
4. **Keyframe Merging**: Extracts keyframes from entities and concatenates them into a single scene-level `init_state` keyframe [src/mjlab/scene/scene.py:211-231]().
5. **Sensor Configuration**: Sensors use `edit_spec` to add required MuJoCo elements to the `MjSpec` [src/mjlab/scene/scene.py:236]().

**Initialization:**

6. **Runtime Setup**: `initialize()` sets up the `SensorContext` if any sensors (like `CameraSensor` or `RayCastSensor`) require it [src/mjlab/scene/scene.py:177-188]().
7. **Entity & Sensor Binding**: Binds entities and sensors to the compiled `mj_model` and `mjwarp` data structures (`mjwarp.Model` and `mjwarp.Data`) [src/mjlab/scene/scene.py:171-175]().

Sources: [src/mjlab/scene/scene.py:53-72](), [src/mjlab/scene/scene.py:162-238]()

## Environment Origins

The `Scene` manages where each parallel environment is located in the world coordinate system.

Title: Environment Origin Resolution
```mermaid
graph LR
    Scene["Scene"]
    Terrain["TerrainEntity"]
    Default["DefaultOrigins<br/>(Zeros)"]
    
    Scene -->|"If Terrain"| Terrain
    Scene -->|"If No Terrain"| Default
    
    Terrain -->|"env_origins"| Output["env_origins [num_envs, 3]"]
    Default -->|"env_origins"| Output
```

- **Terrain-Based**: If a terrain is provided, `env_origins` are sourced from the `TerrainEntity.env_origins` property [src/mjlab/scene/scene.py:105-107](). For procedural terrain, environment origins are sampled from sub-terrain origins based on proportions defined in the `TerrainGeneratorCfg` [src/mjlab/terrains/terrain_entity.py:117-123]().
- **Default**: If no terrain exists, origins default to zeros [src/mjlab/scene/scene.py:108-109](), initialized as a `torch.Tensor` during the `initialize()` call [src/mjlab/scene/scene.py:168-170]().

Sources: [src/mjlab/scene/scene.py:104-110](), [src/mjlab/scene/scene.py:168-170](), [src/mjlab/terrains/terrain_entity.py:109-158]()

## Entity Compilation into MjModel

Entities are compiled from their respective `EntityCfg` into the global `MjModel`. A key mechanism for fixed-base entities is the **Mocap Wrapping** pattern.

- **Mocap Wrapping**: Fixed-base entities are automatically wrapped in a mocap body named `mocap_base` [src/mjlab/utils/spec.py:189-192](). This allows them to be positioned independently per environment using `write_mocap_pose` [src/mjlab/entity/data.py:205-207]().
- **Entity Data**: Upon initialization, each entity creates an `EntityData` instance which holds references to `mjwarp.Data` and `mjwarp.Model`, along with `EntityIndexing` for global-to-local index mapping [src/mjlab/entity/data.py:35-47]().
- **Write-Forward-Read**: `EntityData` provides write methods (e.g., `write_joint_position`) that modify the underlying `mjwarp.Data` tensors [src/mjlab/entity/data.py:148-161]().

Sources: [src/mjlab/utils/spec.py:151-200](), [src/mjlab/entity/data.py:35-207]()

## Sensor Integration

The Scene coordinates various sensor types through a unified interface.

| Sensor Type | Config Class | Description |
|-------------|--------------|-------------|
| **Built-in** | `BuiltinSensorCfg` | Wraps standard MuJoCo sensors (accel, gyro, etc.) [src/mjlab/scene/scene.py:15]() |
| **Raycast** | `RayCastSensorCfg` | BVH-accelerated raycasting for terrain/obstacles [src/mjlab/scene/scene.py:15]() |
| **Camera** | `CameraSensorCfg` | GPU-accelerated image rendering [src/mjlab/sensor/camera_sensor.py:21]() |

### SensorContext

If sensors like `RayCastSensor` or `CameraSensor` are used, the `Scene` creates a `SensorContext` [src/mjlab/scene/scene.py:177-188](). This context holds shared resources for rendering and physics queries across the batch of environments.

Sources: [src/mjlab/scene/scene.py:177-188](), [src/mjlab/sensor/camera_sensor.py:16-25]()

## Scene Compilation and Export

### Compilation
The `compile()` method converts the mutable `mujoco.MjSpec` into an immutable `mujoco.MjModel` [src/mjlab/scene/scene.py:71-72](). This is a critical transition from configuration space to simulation space.

### Exporting
The `Scene` can export its full state, including XML and assets (meshes), to a directory or a zip file [src/mjlab/scene/scene.py:74-86](). This uses `export_spec` which ensures only referenced assets are included and fixes asset paths in the generated XML [src/mjlab/utils/spec.py:66-106]().

Sources: [src/mjlab/scene/scene.py:71-86](), [src/mjlab/utils/spec.py:66-106]()

---

# Page: Actuator System

# Actuator System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actuators.rst](docs/source/actuators.rst)
- [docs/source/api/actuator.rst](docs/source/api/actuator.rst)
- [docs/source/migration_isaac_lab.rst](docs/source/migration_isaac_lab.rst)
- [src/mjlab/actuator/__init__.py](src/mjlab/actuator/__init__.py)
- [src/mjlab/actuator/actuator.py](src/mjlab/actuator/actuator.py)
- [src/mjlab/actuator/builtin_actuator.py](src/mjlab/actuator/builtin_actuator.py)
- [src/mjlab/actuator/builtin_group.py](src/mjlab/actuator/builtin_group.py)
- [src/mjlab/actuator/dc_actuator.py](src/mjlab/actuator/dc_actuator.py)
- [src/mjlab/actuator/fused_group.py](src/mjlab/actuator/fused_group.py)
- [src/mjlab/actuator/learned_actuator.py](src/mjlab/actuator/learned_actuator.py)
- [src/mjlab/actuator/pd_actuator.py](src/mjlab/actuator/pd_actuator.py)
- [src/mjlab/actuator/xml_actuator.py](src/mjlab/actuator/xml_actuator.py)
- [src/mjlab/envs/mdp/dr/actuator.py](src/mjlab/envs/mdp/dr/actuator.py)
- [src/mjlab/rl/exporter_utils.py](src/mjlab/rl/exporter_utils.py)
- [tests/fixtures/biped.xml](tests/fixtures/biped.xml)
- [tests/fixtures/floating_base_articulated.xml](tests/fixtures/floating_base_articulated.xml)
- [tests/test_actuator.py](tests/test_actuator.py)
- [tests/test_actuator_builtin_group.py](tests/test_actuator_builtin_group.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_group.py](tests/test_builtin_group.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_dc_actuator.py](tests/test_dc_actuator.py)
- [tests/test_delayed_actuator.py](tests/test_delayed_actuator.py)
- [tests/test_encoder_bias.py](tests/test_encoder_bias.py)
- [tests/test_fused_group.py](tests/test_fused_group.py)
- [tests/test_learned_actuator.py](tests/test_learned_actuator.py)
- [tests/test_pd_actuator.py](tests/test_pd_actuator.py)
- [tests/test_rl_exporter.py](tests/test_rl_exporter.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)

</details>



## Purpose and Scope

The Actuator System provides the interface between high-level control commands and low-level physics simulation. It defines how targets (position, velocity, effort) are converted into actuator control signals that drive the MuJoCo physics engine. This system supports multiple actuator types ranging from ideal PD controllers to realistic motor models, as well as wrappers for XML-defined actuators and a specialized batch-processing system for performance.

For information about how entities use actuators, see [Entity System](3.2). For how actions are processed through the Manager System before reaching actuators, see [Manager System](3.5).

## Actuator Class Hierarchy

The following diagram shows the inheritance structure of the primary actuator types. All actuators inherit from the base `Actuator` class [src/mjlab/actuator/actuator.py:180-180]().

```mermaid
classDiagram
    class ActuatorCfg {
        <<abstract>>
        +target_names_expr: tuple[str, ...]
        +transmission_type: TransmissionType
        +armature: float
        +frictionloss: float
        +build(entity, target_ids, target_names) Actuator*
    }
    
    class Actuator {
        <<abstract>>
        +entity: Entity
        +target_ids: Tensor
        +ctrl_ids: Tensor
        +command_field: CommandField
        +edit_spec(spec, target_names)*
        +initialize(mj_model, model, data, device)
        +compute(cmd: ActuatorCmd) Tensor*
    }
    
    class IdealPdActuatorCfg {
        +stiffness: float
        +damping: float
        +effort_limit: float
    }
    
    class IdealPdActuator {
        +stiffness: Tensor
        +damping: Tensor
        +force_limit: Tensor
        +set_gains(env_ids, kp, kd)
    }
    
    class BuiltinPositionActuatorCfg {
        +stiffness: float
        +damping: float
    }
    
    class BuiltinMotorActuatorCfg {
        +effort_limit: float
        +gear: float
    }

    class XmlActuatorCfg {
        +command_field: CommandField
    }
    
    class DcMotorActuatorCfg {
        +saturation_effort: float
        +velocity_limit: float
    }

    class LearnedMlpActuatorCfg {
        +model_path: str
        +network_input_order: list[str]
    }
    
    ActuatorCfg <|-- IdealPdActuatorCfg
    ActuatorCfg <|-- BuiltinPositionActuatorCfg
    ActuatorCfg <|-- BuiltinMotorActuatorCfg
    ActuatorCfg <|-- XmlActuatorCfg
    ActuatorCfg <|-- LearnedMlpActuatorCfg
    IdealPdActuatorCfg <|-- DcMotorActuatorCfg
    
    Actuator <|-- IdealPdActuator
    IdealPdActuator <|-- DcMotorActuator
    Actuator <|-- BuiltinPositionActuator
    Actuator <|-- XmlActuator
    Actuator <|-- LearnedMlpActuator
    
    IdealPdActuatorCfg ..> IdealPdActuator : builds
    BuiltinPositionActuatorCfg ..> BuiltinPositionActuator : builds
    LearnedMlpActuatorCfg ..> LearnedMlpActuator : builds
```

**Sources:** [src/mjlab/actuator/actuator.py:35-212](), [src/mjlab/actuator/pd_actuator.py:36-52](), [src/mjlab/actuator/builtin_actuator.py:36-192](), [src/mjlab/actuator/xml_actuator.py:28-46](), [src/mjlab/actuator/dc_actuator.py:54-105](), [src/mjlab/actuator/learned_actuator.py:15-37]()

## Core Data Structures

### ActuatorCmd

The `ActuatorCmd` dataclass [src/mjlab/actuator/actuator.py:132-132]() encapsulates all information needed for actuator computation:

| Field | Type | Description |
|-------|------|-------------|
| `position_target` | `torch.Tensor` | Desired positions (joint, tendon, or site) |
| `velocity_target` | `torch.Tensor` | Desired velocities |
| `effort_target` | `torch.Tensor` | Feedforward effort (torques or forces) |
| `pos` | `torch.Tensor` | Current positions from simulation |
| `vel` | `torch.Tensor` | Current velocities from simulation |

**Sources:** [src/mjlab/actuator/actuator.py:132-149]()

### ActuatorCfg Base Class

All actuator configurations inherit from `ActuatorCfg` [src/mjlab/actuator/actuator.py:35-35]() and provide matching patterns for targets:

| Field | Type | Description |
|-------|------|-------------|
| `target_names_expr` | `tuple[str, ...]` | Names or regex patterns to match targets |
| `transmission_type` | `TransmissionType` | `JOINT`, `TENDON`, or `SITE` [src/mjlab/actuator/actuator.py:26-31]() |
| `delay_min_lag` | `int` | Minimum command delay in physics steps |
| `delay_max_lag` | `int` | Maximum command delay; > 0 enables delay buffer |

**Sources:** [src/mjlab/actuator/actuator.py:36-88]()

## Actuator Types

### Ideal PD Actuator
`IdealPdActuator` [src/mjlab/actuator/pd_actuator.py:52-52]() implements a software-based PD controller. It computes torques using:
`τ = stiffness * (pos_target - pos) + damping * (vel_target - vel) + effort_target` [src/mjlab/actuator/pd_actuator.py:21-32](). It uses `<motor>` actuators in the MuJoCo spec [src/mjlab/actuator/pd_actuator.py:85-97]().

### Builtin Actuators
These use MuJoCo's native actuator types (`<position>`, `<velocity>`, `<motor>`, `<muscle>`, `<dcmotor>`) [src/mjlab/actuator/builtin_actuator.py:1-5]().
- **BuiltinPositionActuator**: Maps `position_target` directly to MuJoCo `ctrl` [src/mjlab/actuator/builtin_actuator.py:93-94]().
- **BuiltinMotorActuator**: Maps `effort_target` directly to MuJoCo `ctrl` [src/mjlab/actuator/builtin_actuator.py:228-229]().
- **BuiltinPdActuator**: Uses paired `<position>` and `<velocity>` elements to leverage MuJoCo's implicit integration for stability [src/mjlab/actuator/builtin_actuator.py:98-110]().

### XML Actuator
`XmlActuator` [src/mjlab/actuator/xml_actuator.py:46-46]() wraps actuators already defined in the MJCF XML. It auto-detects the `command_field` (position, velocity, or effort) by inspecting the `MjSpec` elements [src/mjlab/actuator/xml_actuator.py:107-116]().

### DC Motor Actuator
`DcMotorActuator` [src/mjlab/actuator/dc_actuator.py:105-105]() implements a realistic torque-speed curve. Torque is limited based on current velocity via `dc_motor_clip`, where max torque occurs at zero velocity and reduces linearly to zero at `velocity_limit` [src/mjlab/actuator/dc_actuator.py:25-50]().

### Learned Actuator
`LearnedMlpActuator` [src/mjlab/actuator/learned_actuator.py:37-37]() uses a pre-trained MLP model to predict actuator efforts. This is typically used for modeling complex actuator dynamics. It takes `ActuatorCmd` inputs and passes them through a TorchScript model [src/mjlab/actuator/learned_actuator.py:84-100]().

## Command Delay System

Actuators support command latency modeling via `DelayBuffer` [src/mjlab/utils/buffers.py](). Targets (position, velocity, and effort) are stacked and travel through the same delayed channel [src/mjlab/actuator/actuator.py:151-177]().

```mermaid
sequenceDiagram
    participant ActionManager
    participant EntityData
    participant DelayBuffer
    participant Actuator
    
    ActionManager->>EntityData: set_joint_position_target(target)
    EntityData->>DelayBuffer: append(target)
    Note over DelayBuffer: Samples lag from [min, max]
    DelayBuffer->>Actuator: compute(delayed_target)
    Actuator->>EntityData: write_ctrl(signal)
```

**Sources:** [src/mjlab/actuator/actuator.py:151-177](), [src/mjlab/actuator/builtin_group.py:187-193](), [tests/test_delayed_actuator.py:69-93]()

## BuiltinActuatorGroup Optimization

To maximize GPU throughput, `BuiltinActuatorGroup` [src/mjlab/actuator/builtin_group.py:67-67]() batches control writes for all builtin actuators. Instead of iterating through individual actuators, it performs a single vectorized write per actuator type.

### Batch Processing Flow

1. **Classification**: `BuiltinActuatorGroup.process()` splits actuators into "builtin" (batchable) and "custom" (require `compute()`) [src/mjlab/actuator/builtin_group.py:77-101]().
2. **Fusion**: Delayed builtin actuators with identical delay configurations are fused into a `_FusedDelayGroup` sharing a single `DelayBuffer` [src/mjlab/actuator/builtin_group.py:112-120]().
3. **Application**: `apply_controls()` writes to the simulation's `ctrl` array using pre-computed index mappings [src/mjlab/actuator/builtin_group.py:175-193]().

```mermaid
graph TB
    subgraph "Entity.write_data_to_sim()"
        A["BuiltinActuatorGroup.apply_controls()"]
        B["Custom Actuators"]
    end

    subgraph "BuiltinActuatorGroup"
        A --> C["Non-Delayed Batch"]
        A --> D["Delayed Batch (Fused)"]
        
        C --> E["data.write_ctrl(target_tensor[:, target_ids], ctrl_ids)"]
        D --> F["DelayBuffer.append()"]
        F --> G["data.write_ctrl(buffer.compute(), ctrl_ids)"]
    end

    subgraph "EntityData Tensors"
        H["joint_pos_target"]
        I["joint_vel_target"]
        J["joint_effort_target"]
    end

    E -.-> H
    E -.-> I
    G -.-> H
```

**Sources:** [src/mjlab/actuator/builtin_group.py:37-47](), [src/mjlab/actuator/builtin_group.py:77-156](), [src/mjlab/actuator/builtin_group.py:175-193]()

## Actuator Lifecycle

The following sequence diagram illustrates the initialization and runtime flow:

```mermaid
sequenceDiagram
    participant Entity
    participant Actuator
    participant MjSpec
    participant BuiltinActuatorGroup
    participant Simulation
    
    Entity->>Actuator: edit_spec(spec)
    Actuator->>MjSpec: create_motor_actuator() / create_position_actuator()
    
    Entity->>Actuator: initialize(mj_model, mjw_data)
    Actuator->>Actuator: Create target_ids/ctrl_ids tensors
    
    Entity->>BuiltinActuatorGroup: initialize(num_envs)
    BuiltinActuatorGroup->>BuiltinActuatorGroup: Create fused DelayBuffers
    
    loop Physics Step
        Entity->>BuiltinActuatorGroup: apply_controls(EntityData)
        BuiltinActuatorGroup->>Simulation: write_ctrl (Batched)
        
        Entity->>Actuator: compute(ActuatorCmd) (Custom only)
        Actuator->>Simulation: write_ctrl (Individual)
    end
```

**Sources:** [src/mjlab/actuator/actuator.py:180-212](), [src/mjlab/actuator/builtin_group.py:158-174](), [src/mjlab/entity/entity.py]()

## Deployment Metadata

When exporting models (e.g., to ONNX), the actuator system provides critical metadata for sim-to-real consistency. `get_base_metadata` [src/mjlab/rl/exporter_utils.py:40-40]() extracts parameters like `joint_stiffness` and `joint_damping` from the MuJoCo model, ensuring they are mapped to the correct joint names [src/mjlab/rl/exporter_utils.py:68-83]().

**Sources:** [src/mjlab/rl/exporter_utils.py:40-83](), [tests/test_rl_exporter.py:128-183]()

---

# Page: Manager System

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

# Page: Task System

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actions.rst](docs/source/actions.rst)
- [docs/source/curriculum.rst](docs/source/curriculum.rst)
- [docs/source/entity/entity_data.rst](docs/source/entity/entity_data.rst)
- [src/mjlab/envs/mdp/__init__.py](src/mjlab/envs/mdp/__init__.py)
- [src/mjlab/envs/mdp/actions/__init__.py](src/mjlab/envs/mdp/actions/__init__.py)
- [src/mjlab/envs/mdp/actions/actions.py](src/mjlab/envs/mdp/actions/actions.py)
- [src/mjlab/envs/mdp/curriculums.py](src/mjlab/envs/mdp/curriculums.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/envs/mdp/metrics.py](src/mjlab/envs/mdp/metrics.py)
- [src/mjlab/envs/mdp/rewards.py](src/mjlab/envs/mdp/rewards.py)
- [src/mjlab/managers/action_manager.py](src/mjlab/managers/action_manager.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/tasks/manipulation/mdp/__init__.py](src/mjlab/tasks/manipulation/mdp/__init__.py)
- [src/mjlab/tasks/manipulation/mdp/terminations.py](src/mjlab/tasks/manipulation/mdp/terminations.py)
- [src/mjlab/tasks/tracking/mdp/rewards.py](src/mjlab/tasks/tracking/mdp/rewards.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/curriculums.py](src/mjlab/tasks/velocity/mdp/curriculums.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/mdp/terminations.py](src/mjlab/tasks/velocity/mdp/terminations.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [tests/test_action_manager.py](tests/test_action_manager.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_envs_curriculums.py](tests/test_envs_curriculums.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_terminations.py](tests/test_terminations.py)

</details>



## Purpose and Scope

The Task System defines the structure and components of reinforcement learning tasks in mjlab. A task specifies the complete MDP (Markov Decision Process) configuration including observations, actions, rewards, terminations, and curriculum. This page documents the task configuration architecture, task types, and the individual components that comprise a task.

For information about registering and loading tasks, see [Task Registry](#3.7). For details on how managers execute the task logic at runtime, see [Manager System](#3.5).

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-355](), [src/mjlab/envs/manager_based_rl_env.py:52-165]()

---

## Task Definition

A **task** in mjlab is a complete specification of an RL environment. Tasks are defined using the `ManagerBasedRlEnvCfg` configuration class [src/mjlab/envs/manager_based_rl_env.py:52-165](), which declaratively specifies all components needed to construct and run an RL environment. The configuration is later instantiated into a `ManagerBasedRlEnv` [src/mjlab/envs/manager_based_rl_env.py:166-183]() that manages the simulation and MDP logic.

Tasks are organized by category (velocity, tracking, manipulation) and stored in the `src/mjlab/tasks/` directory. Each task typically consists of:
- A factory function that creates the base configuration (e.g., `make_velocity_env_cfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-41]())
- Robot-specific customizations that override defaults (e.g., `unitree_go1_rough_env_cfg` [src/mjlab/tasks/velocity/config/go1/env_cfgs.py:32-35]())
- MDP component specifications using term configurations.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354](), [src/mjlab/envs/manager_based_rl_env.py:52-165](), [src/mjlab/tasks/velocity/config/go1/env_cfgs.py:32-225]()

---

## Task Configuration Architecture

The following diagram maps the natural language components of an RL task to the specific code entities in the `ManagerBasedRlEnvCfg` class.

Title: Task Configuration Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    TaskDef["RL Task Definition"]
    MDP["MDP Components"]
    Physics["Physics & Timing"]
    end

    subgraph "CodeEntitySpace"
    ManagerBasedRlEnvCfg["ManagerBasedRlEnvCfg [src/mjlab/envs/manager_based_rl_env.py]"]
    
    ManagerBasedRlEnvCfg --> SceneCfg["scene: SceneCfg"]
    ManagerBasedRlEnvCfg --> ObservationsDict["observations: dict[str, ObservationGroupCfg]"]
    ManagerBasedRlEnvCfg --> ActionsDict["actions: dict[str, ActionTermCfg]"]
    ManagerBasedRlEnvCfg --> CommandsDict["commands: dict[str, CommandTermCfg]"]
    ManagerBasedRlEnvCfg --> RewardsDict["rewards: dict[str, RewardTermCfg]"]
    ManagerBasedRlEnvCfg --> TerminationsDict["terminations: dict[str, TerminationTermCfg]"]
    ManagerBasedRlEnvCfg --> EventsDict["events: dict[str, EventTermCfg]"]
    ManagerBasedRlEnvCfg --> SimCfg["sim: SimulationCfg"]
    ManagerBasedRlEnvCfg --> Decimation["decimation: int"]
    end

    TaskDef --- ManagerBasedRlEnvCfg
    MDP --- ObservationsDict
    MDP --- ActionsDict
    MDP --- RewardsDict
    Physics --- SimCfg
    Physics --- Decimation
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-165](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354]()

---

## Task Types

### Velocity Tasks

Velocity tasks train policies to track commanded linear and angular velocities. The robot must follow velocity commands while maintaining balance and stability on various terrain types.

**Key characteristics:**
- **Command space:** 3D twist (linear xy, angular z velocities) via `UniformVelocityCommandCfg` [src/mjlab/tasks/velocity/mdp/commands.py:32]().
- **Terrain:** Flat or rough terrain with curriculum support [src/mjlab/tasks/velocity/velocity_env_cfg.py:33-34]().
- **Rewards:** Velocity tracking, orientation, posture, gait quality [src/mjlab/tasks/velocity/mdp/rewards.py:27-64]().
- **Applications:** Locomotion control, navigation.

**Configuration location:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-355]()

### Motion Tracking Tasks

Motion tracking tasks train policies to imitate reference motions. The robot must follow pre-recorded motion trajectories while handling perturbations and terrain variations.

**Key characteristics:**
- **Command space:** Reference motion frames (joint positions/velocities).
- **Motion data:** Loaded from artifacts (NPZ format).
- **Rewards:** Motion matching, joint tracking, end-effector tracking.

### Manipulation Tasks

Manipulation tasks train policies to interact with objects in the environment, such as grasping, lifting, or placing.

**Key characteristics:**
- **Command space:** Task-specific (e.g., target object pose).
- **Scene:** Robot with manipulable objects.
- **Rewards:** Task completion, contact forces, grasp stability.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-5](), [src/mjlab/tasks/velocity/mdp/rewards.py:27-64]()

---

## Configuration Components

### Observations

Observations define the state information available to the policy and critic. They are organized into `ObservationGroupCfg` [src/mjlab/managers/observation_manager.py:30](), typically `actor` and `critic` [src/mjlab/tasks/velocity/velocity_env_cfg.py:137-148]().

**ObservationTermCfg fields:**
| Field | Type | Description |
|-------|------|-------------|
| `func` | callable | Function to compute the observation [src/mjlab/managers/observation_manager.py:19]() |
| `params` | dict | Parameters passed to the function |
| `noise` | NoiseCfg | Noise model applied to observation |
| `scale` | float | Scaling factor for observation values |

**Example observation term:**
```python
"base_lin_vel": ObservationTermCfg(
    func=mdp.builtin_sensor,
    params={"sensor_name": "robot/imu_lin_vel"},
    noise=Unoise(n_min=-0.5, n_max=0.5),
)
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:77-81]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:73-148](), [src/mjlab/managers/observation_manager.py:19-30]()

### Actions

Actions define how policy outputs are converted to robot control signals. The most common action type is `JointPositionActionCfg` [src/mjlab/envs/mdp/actions/actions.py:176]().

**JointPositionActionCfg fields:**
| Field | Type | Description |
|-------|------|-------------|
| `entity_name` | str | Name of the entity to control [src/mjlab/managers/action_manager.py:26]() |
| `actuator_names` | tuple | Regex patterns matching actuator names [src/mjlab/envs/mdp/actions/actions.py:27]() |
| `scale` | float | Scaling factor for action values |
| `use_default_offset` | bool | Add default joint positions to actions [src/mjlab/envs/mdp/actions/actions.py:179]() |

**Example:**
```python
actions: dict[str, ActionTermCfg] = {
    "joint_pos": JointPositionActionCfg(
        entity_name="robot",
        actuator_names=(".*",),
        scale=0.5,
        use_default_offset=True,
    )
}
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

**Sources:** [src/mjlab/envs/mdp/actions/actions.py:176-186](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

### Commands

Commands specify target behaviors for the robot. The command manager samples new commands at regular intervals.

**UniformVelocityCommandCfg** [src/mjlab/tasks/velocity/mdp/commands.py:32]() for velocity tasks:
| Field | Type | Description |
|-------|------|-------------|
| `entity_name` | str | Entity to command |
| `resampling_time_range` | tuple | Time range (min, max) for resampling [src/mjlab/tasks/velocity/velocity_env_cfg.py:180]() |
| `heading_command` | bool | Enable heading-based control [src/mjlab/tasks/velocity/velocity_env_cfg.py:184]() |

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:177-194](), [src/mjlab/tasks/velocity/mdp/commands.py:32]()

### Rewards

Rewards define objectives. Each reward term has a weight and a function that computes a scalar reward per environment. Reward terms must return a tensor of shape `(num_envs,)` [tests/test_terminations.py:120-130]().

Title: Reward Logic Data Flow
```mermaid
graph LR
    subgraph "Logic"
    RwdFunc["Reward Function (e.g. track_linear_velocity)"]
    RwdCfg["RewardTermCfg"]
    end

    subgraph "DataSource"
    EntityData["EntityData [src/mjlab/entity/entity_data.py]"]
    CmdMgr["CommandManager [src/mjlab/managers/command_manager.py]"]
    end

    RwdFunc --- RwdCfg
    RwdFunc --> EntityData
    RwdFunc --> CmdMgr
```

**Velocity tracking example:**
```python
"track_linear_velocity": RewardTermCfg(
    func=mdp.track_linear_velocity,
    weight=2.0,
    params={"command_name": "twist", "std": math.sqrt(0.25)},
)
```
The reward uses an exponential kernel: `exp(-error^2 / std^2)` [src/mjlab/tasks/velocity/mdp/rewards.py:44]().

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:249-253](), [src/mjlab/tasks/velocity/mdp/rewards.py:27-44](), [src/mjlab/envs/mdp/rewards.py:1-160](), [tests/test_terminations.py:120-130]()

### Terminations

Terminations specify failure or completion conditions. `TerminationManager` validates that every term function returns a tensor of shape `(num_envs,)` [tests/test_terminations.py:120-130]().

**Example terminations:**
```python
terminations = {
    "time_out": TerminationTermCfg(
        func=mdp.time_out, 
        time_out=True
    ),
    "out_of_terrain_bounds": TerminationTermCfg(
        func=mdp.out_of_terrain_bounds,
        params={"margin": 0.3},
    ),
}
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:284-290](), [src/mjlab/tasks/velocity/mdp/terminations.py:32-68]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:284-290](), [src/mjlab/tasks/velocity/mdp/terminations.py:32-68](), [tests/test_terminations.py:120-130]()

### Events

Events apply domain randomization and interventions. Modes include `startup`, `reset`, `interval`, and `step` [src/mjlab/managers/event_manager.py:101-122]().

**Push perturbations:**
```python
"push_robot": EventTermCfg(
    func=mdp.push_by_setting_velocity,
    mode="interval",
    interval_range_s=(1.0, 3.0),
    params={"velocity_range": {"x": (-0.5, 0.5), ...}},
),
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:223-237]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-247](), [src/mjlab/managers/event_manager.py:101-143]()

---

## Task Definition Flow

The following diagram shows how a task configuration is constructed and used by the system.

Title: Task Configuration Flow
```mermaid
graph TB
    BaseFactory["make_velocity_env_cfg() [src/mjlab/tasks/velocity/velocity_env_cfg.py]"]
    RobotConfig["unitree_g1_rough_env_cfg() [src/mjlab/tasks/velocity/config/g1/env_cfgs.py]"]
    EnvInit["ManagerBasedRlEnv.__init__() [src/mjlab/envs/manager_based_rl_env.py]"]
    
    BaseFactory --> BaseCfg["Base ManagerBasedRlEnvCfg"]
    BaseCfg --> RobotConfig
    RobotConfig --> FinalCfg["Final ManagerBasedRlEnvCfg"]
    FinalCfg --> EnvInit
    
    EnvInit --> ActionMgr["ActionManager [src/mjlab/managers/action_manager.py]"]
    EnvInit --> RewardMgr["RewardManager [src/mjlab/managers/reward_manager.py]"]
    EnvInit --> ObsMgr["ObservationManager [src/mjlab/managers/observation_manager.py]"]
```

**Implementation pattern:**
1. **Base factory** creates a generic task configuration [src/mjlab/tasks/velocity/velocity_env_cfg.py:39]().
2. **Robot-specific config** calls the factory and customizes it (e.g., setting `geom_names` for `ContactSensorCfg`) [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:27-185]().
3. **Environment initialization** consumes the config to build runtime managers [src/mjlab/envs/manager_based_rl_env.py:177-250]().

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354](), [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:25-185](), [src/mjlab/envs/manager_based_rl_env.py:166-250]()

---

## Scene and Simulation Configuration

Every task includes scene and simulation parameters.

**Simulation configuration:**
```python
sim=SimulationCfg(
    mujoco=MujocoCfg(
        timestep=0.005,
        iterations=10,
    ),
),
decimation=4,
episode_length_s=20.0,
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:318-354]()

| Field | Description |
|-------|-------------|
| `timestep` | Physics timestep (seconds) [src/mjlab/sim/sim.py:30]() |
| `decimation` | Control steps per physics step [src/mjlab/envs/manager_based_rl_env.py:65]() |
| `episode_length_s` | Episode duration in seconds [src/mjlab/envs/manager_based_rl_env.py:107]() |

With `timestep=0.005` and `decimation=4`, the control frequency is 50 Hz.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:318-354](), [src/mjlab/envs/manager_based_rl_env.py:52-165]()

---

# Page: Task Registry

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

# Page: Viewer System

# Viewer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/changelog/native_reward.png](docs/source/_static/changelog/native_reward.png)
- [src/mjlab/viewer/__init__.py](src/mjlab/viewer/__init__.py)
- [src/mjlab/viewer/base.py](src/mjlab/viewer/base.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
- [src/mjlab/viewer/native/__init__.py](src/mjlab/viewer/native/__init__.py)
- [src/mjlab/viewer/native/keys.py](src/mjlab/viewer/native/keys.py)
- [src/mjlab/viewer/native/viewer.py](src/mjlab/viewer/native/viewer.py)
- [src/mjlab/viewer/native/visualizer.py](src/mjlab/viewer/native/visualizer.py)
- [src/mjlab/viewer/offscreen_renderer.py](src/mjlab/viewer/offscreen_renderer.py)
- [src/mjlab/viewer/viewer_config.py](src/mjlab/viewer/viewer_config.py)
- [src/mjlab/viewer/viser/__init__.py](src/mjlab/viewer/viser/__init__.py)
- [src/mjlab/viewer/viser/overlays.py](src/mjlab/viewer/viser/overlays.py)
- [src/mjlab/viewer/viser/scene.py](src/mjlab/viewer/viser/scene.py)
- [src/mjlab/viewer/viser/term_plotter.py](src/mjlab/viewer/viser/term_plotter.py)
- [src/mjlab/viewer/viser/viewer.py](src/mjlab/viewer/viser/viewer.py)
- [tests/test_native_viewer_actions.py](tests/test_native_viewer_actions.py)
- [tests/test_viewer_tick.py](tests/test_viewer_tick.py)
- [tests/test_viser_conversions.py](tests/test_viser_conversions.py)
- [tests/test_viser_update_policy.py](tests/test_viser_update_policy.py)

</details>



The Viewer System provides interactive 3D visualization of MuJoCo simulations through two primary implementations: a web-based interface built on **Viser** (optimized for remote access and parallel environments) and a **Native** implementation built on MuJoCo's passive viewer (optimized for low-latency local interaction). It handles geometry conversion, manages batched scene updates for multiple parallel environments, and provides debugging tools including arrows, ghost meshes, and contact visualization.

## Architecture Overview

The viewer system consists of three main layers: the geometry conversion pipeline that transforms MuJoCo models to renderable formats, the scene management layer that handles batched visualization state, and the interactive viewer layer that provides playback controls and debugging tools.

Title: Viewer System Component Interaction
```mermaid
graph TB
    subgraph "Interactive Viewer Layer"
        ViserViewer["ViserPlayViewer"]
        NativeViewer["NativeMujocoViewer"]
        BaseViewer["BaseViewer (Abstract)"]
        Server["viser.ViserServer"]
        Controls["Simulation Controls<br/>Play/Pause, Reset, Speed"]
    end

    subgraph "Scene Management Layer"
        MjlabViserScene["MjlabViserScene"]
        DebugVisualizer["DebugVisualizer (Protocol)"]
        NativeVisualizer["MujocoNativeDebugVisualizer"]
        MeshHandles["viser.BatchedGlbHandle"]
        ContactHandles["viser.BatchedMeshHandle"]
    end
    
    subgraph "Geometry Conversion Layer"
        MeshConv["mujoco_mesh_to_trimesh()"]
        PrimConv["create_primitive_mesh()"]
        GroupGeoms["group_geoms_by_visual_compat()"]
        MergeGeoms["merge_geoms()"]
    end
    
    subgraph "Data Sources"
        WpData["mjwarp.Data (GPU)"]
        MjModel["mujoco.MjModel (CPU)"]
        MjData["mujoco.MjData (CPU)"]
    end
    
    ViserViewer -- inherits --> BaseViewer
    NativeViewer -- inherits --> BaseViewer
    
    ViserViewer --> MjlabViserScene
    MjlabViserScene -- implements --> DebugVisualizer
    NativeViewer --> NativeVisualizer
    NativeVisualizer -- implements --> DebugVisualizer

    MjlabViserScene --> GroupGeoms
    GroupGeoms --> MeshConv
    GroupGeoms --> PrimConv
    MergeGeoms --> MjlabViserScene
    
    WpData --> MjlabViserScene
    MjModel --> MjlabViserScene
    MjData --> NativeViewer
```

**Sources:** [src/mjlab/viewer/base.py:148-204](), [src/mjlab/viewer/viser/viewer.py:64-109](), [src/mjlab/viewer/native/viewer.py:121-156](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Interactive Viewer Implementations

### ViserPlayViewer (Web-based)
`ViserPlayViewer` is the primary interactive tool for `mjlab`. It uses a `ThreadPoolExecutor` to handle scene updates asynchronously, preventing the simulation loop from blocking on network I/O [src/mjlab/viewer/viser/viewer.py:97-108](). It supports:
*   **Parallel Environment Visualization**: Can display all environments in a grid or focus on a single index [src/mjlab/viewer/viser/scene.py:481-541]().
*   **Live Plotting**: Integrated `ViserTermPlotter` and `RewardBarPanel` for real-time reward and metric tracking [src/mjlab/viewer/viser/overlays.py:42-84]().
*   **Camera Feeds**: Real-time streaming of `CameraSensor` data into the web UI via `ViserCameraViewer` [src/mjlab/viewer/viser/overlays.py:132-161]().
*   **Checkpoint Management**: A `CheckpointManager` handles discovery and loading of policy checkpoints directly from the GUI [src/mjlab/viewer/viser/viewer.py:38-48]().

### NativeMujocoViewer (Passive)
`NativeMujocoViewer` uses `mujoco.viewer.launch_passive` [src/mjlab/viewer/native/viewer.py:184-190](). It requires copying GPU state from `mjwarp` tensors to CPU `MjData` buffers every frame [src/mjlab/viewer/native/viewer.py:5-21]().
*   **Low Latency**: Direct integration with MuJoCo's C++ rendering.
*   **Interactive Perturbations**: Supports mouse-based forces which are mapped from joint space back to GPU generalized forces `qfrc_applied` [src/mjlab/viewer/native/viewer.py:32-40]().
*   **Reward Plots**: Includes a native plotting system for reward terms using `mujoco.MjvFigure` [src/mjlab/viewer/native/viewer.py:145-154]().

### Playback Logic (BaseViewer)
Both implementations share the `BaseViewer` logic for time-stepping. It uses a **Budget Accumulator** pattern to ensure consistent playback speed across different hardware [src/mjlab/viewer/base.py:20-51]().

| Variable | Role |
| :--- | :--- |
| `_sim_budget` | Tracks accumulated real time that hasn't been simulated yet [src/mjlab/viewer/base.py:177](). |
| `_time_multiplier` | Controls playback speed (e.g., 0.5x, 1x, 2x) [src/mjlab/viewer/base.py:174](). |
| `_was_capped` | Flag set if physics is too slow to keep up with real time [src/mjlab/viewer/base.py:180](). |

**Sources:** [src/mjlab/viewer/base.py:20-68](), [tests/test_viewer_tick.py:49-74](), [src/mjlab/viewer/viser/viewer.py:64-110]()

## Geometry Conversion Pipeline

The conversion pipeline transforms MuJoCo geometry definitions into `trimesh` objects renderable by Viser.

### Mesh Conversion with Texture Support
`mujoco_mesh_to_trimesh()` handles the extraction of vertices, faces, and UV coordinates [src/mjlab/viewer/viser/scene.py:22-23](). 
*   **Vertex Duplication**: For textured meshes, vertices are duplicated per-face to support discontinuous UV mappings [tests/test_viser_conversions.py:212-215]().
*   **Texture Extraction**: Procedural and file-based textures are extracted from `mjModel.tex_data` and converted to images for Viser [tests/test_viser_conversions.py:94-141]().

### Visual Compatibility Grouping
To optimize rendering, `group_geoms_by_visual_compat()` partitions geometries into groups that share the same texture or visual properties [src/mjlab/viewer/viser/scene.py:19-21](). This allows `merge_geoms()` to combine multiple MuJoCo geoms into unified handles [src/mjlab/viewer/viser/scene.py:21-23]().

**Sources:** [src/mjlab/viewer/viser/scene.py:15-26](), [tests/test_viser_conversions.py:37-64](), [src/mjlab/viewer/viser/__init__.py:3-17]()

## Debug Visualization System

The `DebugVisualizer` protocol provides a viewer-agnostic interface for drawing annotations [src/mjlab/viewer/debug_visualizer.py:15-20]().

Title: Debug Visualization Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Arrow["'Draw a force arrow'"]
        Ghost["'Show target pose'"]
        Frame["'Show coordinate axis'"]
    end

    subgraph "Code Entity Space"
        AddArrow["DebugVisualizer.add_arrow()"]
        AddGhost["DebugVisualizer.add_ghost_mesh()"]
        AddFrame["DebugVisualizer.add_frame()"]
        
        MjlabViserScene["MjlabViserScene (Viser)"]
        NativeVis["MujocoNativeDebugVisualizer (Native)"]
        
        BatchedPrim["_BatchedPrimitive"]
        GhostHandle["_ghost_handles_batched"]
    end

    Arrow --> AddArrow
    Ghost --> AddGhost
    Frame --> AddFrame
    
    AddArrow --> MjlabViserScene
    AddArrow --> NativeVis
    
    MjlabViserScene --> BatchedPrim
    MjlabViserScene --> GhostHandle
```

### Implementation Details
*   **Arrows**: Rendered using batched mesh handles. The Viser implementation manages shaft and head geometry separately to allow scaling [src/mjlab/viewer/viser/scene.py:88-139](). The Native implementation uses `mujoco.mjv_connector` [src/mjlab/viewer/native/visualizer.py:75-81]().
*   **Ghost Meshes**: Visualizes a robot at a target `qpos` using transparency. `MjlabViserScene` manages these via `_ghost_handles_batched` to optimize rendering [src/mjlab/viewer/viser/scene.py:255-258]().
*   **Coordinate Frames**: Uses three colored arrows (RGB for XYZ) to represent local coordinate systems [src/mjlab/viewer/debug_visualizer.py:97-123]().

**Sources:** [src/mjlab/viewer/debug_visualizer.py:1-180](), [src/mjlab/viewer/viser/scene.py:218-260](), [src/mjlab/viewer/native/visualizer.py:52-81]()

## Contact Visualization

The viewer can visualize contact points and forces by extracting data from MuJoCo's contact buffer.

| Feature | Implementation | Source |
| :--- | :--- | :--- |
| **Contact Points** | Managed via `ViserContactOverlays` which orchestrates scene refreshes. | [src/mjlab/viewer/viser/overlays.py:199-211]() |
| **Contact Forces** | Logic residing in the scene implementation to render force vectors. | [src/mjlab/viewer/viser/overlays.py:210-211]() |
| **State Management** | `show_contact_points` and `show_contact_forces` toggles in the scene. | [src/mjlab/viewer/viser/overlays.py:27-36]() |

**Sources:** [src/mjlab/viewer/viser/overlays.py:199-216](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Headless Rendering

For generating videos or high-quality offline renders, the `OffscreenRenderer` provides a non-interactive interface [src/mjlab/viewer/offscreen_renderer.py:18-26]().
*   **Headless Context**: Uses `mujoco.Renderer` to capture frames without a window [src/mjlab/viewer/offscreen_renderer.py:73-75]().
*   **Multi-Env Context**: Supports rendering "extra" neighboring environments via `_get_extra_env_ids` to provide spatial context [src/mjlab/viewer/offscreen_renderer.py:132-150]().
*   **Model Sync**: Uses `sync_model_fields` to ensure domain-randomized visual properties (defined in `VIEWER_MODEL_FIELDS`) are correctly reflected in the host `MjModel` [src/mjlab/viewer/offscreen_renderer.py:161-166]().

**Sources:** [src/mjlab/viewer/offscreen_renderer.py:1-162](), [src/mjlab/viewer/model_sync.py:31-32]()

---

# Page: Terrain System

# Terrain System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/asset_zoo/README.md](src/mjlab/asset_zoo/README.md)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/terrains/README.md](src/mjlab/terrains/README.md)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/heightfield_terrains.py](src/mjlab/terrains/heightfield_terrains.py)
- [src/mjlab/terrains/primitive_terrains.py](src/mjlab/terrains/primitive_terrains.py)
- [src/mjlab/terrains/terrain_entity.py](src/mjlab/terrains/terrain_entity.py)
- [src/mjlab/terrains/terrain_generator.py](src/mjlab/terrains/terrain_generator.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [src/mjlab/utils/spec_config.py](src/mjlab/utils/spec_config.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_spec_config.py](tests/test_spec_config.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)
- [tests/test_terrain_proportion_spawning.py](tests/test_terrain_proportion_spawning.py)
- [tests/test_terrains.py](tests/test_terrains.py)

</details>



The Terrain System provides procedural terrain generation for creating diverse training and evaluation environments. It generates grids of terrain patches with configurable difficulty levels, supports curriculum-based training, and enables flat patch sampling for reliable robot spawning on uneven surfaces.

For information about how terrains integrate into the scene compilation process, see [Scene System](3.3). For guidance on configuring terrain generation in tasks, see [Working with Terrains](4.7).

---

## Purpose and Scope

The Terrain System consists of three main components:

1.  **TerrainGenerator**: Generates procedural terrain grids with multiple terrain types and difficulty levels [src/mjlab/terrains/terrain_generator.py:128-147]().
2.  **TerrainEntity**: Bridges terrain generation to the scene system, manages environment placement, and stores spawn metadata [src/mjlab/terrains/terrain_entity.py:109-125]().
3.  **Sub-Terrain Implementations**: Heightfield and primitive geometry terrain types with difficulty-scaled parameters [src/mjlab/terrains/heightfield_terrains.py:1-24](), [src/mjlab/terrains/primitive_terrains.py:1-22]().

The system supports two primary use cases:
*   **Curriculum training**: Difficulty increases along grid rows for progressive learning [src/mjlab/terrains/terrain_generator.py:91-98]().
*   **Random variety**: Random difficulty and type sampling for robustness testing [src/mjlab/terrains/terrain_generator.py:99-101]().

---

## Architecture Overview

The following diagram illustrates the relationship between configuration classes and the core implementation entities.

### Terrain System Class Relationships
```mermaid
graph TB
    subgraph "Configuration Layer"
        TerrainEntityCfg["TerrainEntityCfg"]
        TerrainGeneratorCfg["TerrainGeneratorCfg"]
        SubTerrainCfg["SubTerrainCfg<br/>(abstract base)"]
        FlatPatchCfg["FlatPatchSamplingCfg"]
    end
    
    subgraph "Terrain Generation"
        TerrainGenerator["TerrainGenerator"]
        HfTerrains["Heightfield Terrains<br/>HfPyramidSlopedTerrainCfg<br/>HfRandomUniformTerrainCfg<br/>HfWaveTerrainCfg<br/>HfDiscreteObstaclesTerrainCfg"]
        PrimTerrains["Primitive Terrains<br/>BoxFlatTerrainCfg<br/>BoxPyramidStairsTerrainCfg<br/>BoxRandomGridTerrainCfg<br/>BoxSteppingStonesTerrainCfg"]
    end
    
    subgraph "Entity and Integration"
        TerrainEntity["TerrainEntity"]
        EnvOrigins["env_origins<br/>Tensor[num_envs, 3]"]
        TerrainOrigins["terrain_origins<br/>Tensor[rows, cols, 3]"]
        FlatPatches["flat_patches<br/>dict[str, Tensor]"]
    end
    
    subgraph "MuJoCo Integration"
        MjSpec["mujoco.MjSpec"]
        Hfields["Heightfield Assets<br/>MjsHField"]
        Geoms["Geometry Assets<br/>MjsGeom boxes"]
    end
    
    TerrainEntityCfg --> TerrainEntity
    TerrainEntityCfg --> TerrainGeneratorCfg
    TerrainGeneratorCfg --> TerrainGenerator
    TerrainGeneratorCfg --> SubTerrainCfg
    SubTerrainCfg --> FlatPatchCfg
    
    SubTerrainCfg --> HfTerrains
    SubTerrainCfg --> PrimTerrains
    
    TerrainGenerator --> HfTerrains
    TerrainGenerator --> PrimTerrains
    TerrainGenerator --> TerrainOrigins
    TerrainGenerator --> FlatPatches
    
    TerrainEntity --> TerrainGenerator
    TerrainEntity --> EnvOrigins
    TerrainEntity --> FlatPatches
    
    HfTerrains --> MjSpec
    PrimTerrains --> MjSpec
    TerrainGenerator --> MjSpec
    
    MjSpec --> Hfields
    MjSpec --> Geoms
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:16-126](), [src/mjlab/terrains/terrain_entity.py:65-101](), [src/mjlab/terrains/terrain_entity.py:109-162]()

---

## Terrain Generation Pipeline

The generation process transforms abstract configurations into a physical MuJoCo model and a set of spawn coordinates.

### Generation and Compilation Flow
```mermaid
flowchart TD
    Start["Scene Initialization"]
    CreateEntity["Create TerrainEntity<br/>via TerrainEntityCfg.build"]
    Branch{terrain_type?}
    
    CreateGenerator["Create TerrainGenerator<br/>from TerrainGeneratorCfg"]
    GenerateGrid["Generate Terrain Grid<br/>num_rows × num_cols"]
    
    CreatePlane["Create Ground Plane<br/>with checker texture"]
    
    SelectMode{curriculum<br/>mode?}
    
    Curriculum["Curriculum Mode:<br/>Difficulty = row_idx / (num_rows - 1)<br/>Column = terrain_type"]
    Random["Random Mode:<br/>Random difficulty & type<br/>per sub-terrain"]
    
    PlaceSubTerrain["For each grid cell:<br/>Select SubTerrainCfg<br/>Call SubTerrainCfg.function"]
    
    GenerateGeom["SubTerrain generates:<br/>- TerrainOutput<br/>- TerrainGeometry list<br/>- Flat patch dict"]
    
    ComputeOrigins["Compute environment origins<br/>via _compute_env_origins_curriculum"]
    
    AddBorder["Add border walls<br/>via make_border"]
    AddLights["Add directional lights<br/>(if configured)"]
    
    CompileSpec["Compile mujoco.MjSpec<br/>to mujoco.MjModel"]
    
    Start --> CreateEntity
    CreateEntity --> Branch
    
    Branch -->|"generator"| CreateGenerator
    Branch -->|"plane"| CreatePlane
    
    CreateGenerator --> GenerateGrid
    GenerateGrid --> SelectMode
    
    SelectMode --> Curriculum
    SelectMode --> Random
    
    Curriculum --> PlaceSubTerrain
    Random --> PlaceSubTerrain
    
    PlaceSubTerrain --> GenerateGeom
    GenerateGeom --> PlaceSubTerrain
    
    PlaceSubTerrain --> ComputeOrigins
    ComputeOrigins --> AddBorder
    AddBorder --> AddLights
    AddLights --> CompileSpec
    
    CreatePlane --> ComputeOrigins
```
**Sources**: [src/mjlab/terrains/terrain_entity.py:133-162](), [src/mjlab/terrains/terrain_generator.py:158-174](), [src/mjlab/terrains/terrain_generator.py:211-311]()

---

## TerrainGenerator

### Class Definition
`TerrainGenerator` creates a grid of procedural terrain patches where each patch can be a different terrain type. It manages difficulty levels, terrain type selection, and flat patch computation [src/mjlab/terrains/terrain_generator.py:128-147]().

**Key attributes**:
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `cfg` | `TerrainGeneratorCfg` | Configuration specifying grid size, sub-terrains, and curriculum mode [src/mjlab/terrains/terrain_generator.py:153]() |
| `terrain_origins` | `ndarray[rows, cols, 3]` | Spawn origin for each sub-terrain cell [src/mjlab/terrains/terrain_generator.py:171]() |
| `flat_patches` | `dict[str, ndarray]` | Named sets of flat patch positions per cell [src/mjlab/terrains/terrain_generator.py:174]() |
| `flat_patch_radii` | `dict[str, float]` | Radius for each flat patch type [src/mjlab/terrains/terrain_generator.py:175]() |

### Difficulty and Curriculum
In **curriculum mode** (`curriculum=True`), difficulty is deterministic based on row position:
*   Each column represents a different terrain type [src/mjlab/terrains/terrain_generator.py:158-159]().
*   Row index determines difficulty: `difficulty = row / (self.cfg.num_rows - 1)` [src/mjlab/terrains/terrain_generator.py:228]().
*   The `proportion` field in `SubTerrainCfg` controls robot spawning distribution across columns, not the column count itself [src/mjlab/terrains/terrain_generator.py:96-98]().

In **random mode** (`curriculum=False`), both terrain type and difficulty are sampled randomly for each grid cell [src/mjlab/terrains/terrain_generator.py:236-247]().

---

## TerrainEntity

### Class Definition
`TerrainEntity` inherits from `Entity` and bridges the generated terrain to the `Scene`. It handles environment origin placement and curriculum management [src/mjlab/terrains/terrain_entity.py:109-125]().

**Key attributes**:
| Attribute | Type | Description |
| :--- | :--- | :--- |
| `env_origins` | `Tensor[num_envs, 3]` | Spawn position for each parallel environment [src/mjlab/terrains/terrain_entity.py:204]() |
| `terrain_levels` | `Tensor[num_envs]` | Current difficulty row index for each environment [src/mjlab/terrains/terrain_entity.py:206]() |
| `terrain_types` | `Tensor[num_envs]` | Current terrain type column index for each environment [src/mjlab/terrains/terrain_entity.py:207]() |

### Environment Origin Placement
Environment origins are sampled from the grid of `terrain_origins`. When `num_envs` exceeds the number of patches, the system distributes environments across columns based on the `proportion` specified in each `SubTerrainCfg` [src/mjlab/terrains/terrain_entity.py:117-122]().

The `_proportional_counts` function uses the Largest Remainder Method to ensure every terrain type column gets at least one robot (if `num_envs >= num_cols`) [src/mjlab/terrains/terrain_entity.py:15-36]().

### Curriculum Control
The `update_env_origins()` method adjusts environment difficulty:
*   `move_up`: Boolean tensor indicating environments that should increase difficulty (move to the next row) [src/mjlab/terrains/terrain_entity.py:218]().
*   `move_down`: Boolean tensor indicating environments that should decrease difficulty [src/mjlab/terrains/terrain_entity.py:219]().
*   If an environment moves past the last row, it wraps around to a random low-difficulty row [src/mjlab/terrains/terrain_entity.py:230-234]().

---

## Sub-Terrain Types

### Heightfield Terrains
Heightfield terrains use MuJoCo's `mjGEOM_HFIELD` for efficient collision detection [src/mjlab/terrains/heightfield_terrains.py:1-24]().

*   **HfPyramidSlopedTerrainCfg**: Creates a pyramid with sloped sides and a flat platform. Difficulty scales the slope gradient [src/mjlab/terrains/heightfield_terrains.py:216-235]().
*   **HfRandomUniformTerrainCfg**: Generates random noise terrain. Difficulty scales the noise amplitude [src/mjlab/terrains/heightfield_terrains.py:321-340]().
*   **HfWaveTerrainCfg**: Creates sinusoidal wave patterns [src/mjlab/terrains/heightfield_terrains.py:479-497]().
*   **HfDiscreteObstaclesTerrainCfg**: Places rectangular blocks or pits randomly on a flat surface [src/mjlab/terrains/heightfield_terrains.py:607-630]().
*   **HfPerlinNoiseTerrainCfg**: Generates 2D fractal Perlin noise for realistic natural terrain [src/mjlab/terrains/heightfield_terrains.py:127-188]().

### Primitive Terrains
Primitive terrains use box geometries (`mjGEOM_BOX`) for simpler, more controllable structures [src/mjlab/terrains/primitive_terrains.py:1-22]().

*   **BoxPyramidStairsTerrainCfg**: Creates a staircase leading to a central platform. Difficulty scales the step height [src/mjlab/terrains/primitive_terrains.py:55-92]().
*   **BoxRandomGridTerrainCfg**: Creates a grid of boxes with random heights. Includes a greedy merging algorithm to reduce geometry count for performance [src/mjlab/terrains/primitive_terrains.py:414-442]().
*   **BoxSteppingStonesTerrainCfg**: Randomly distributed blocks with gaps. Difficulty decreases stone size and increases spacing [src/mjlab/terrains/primitive_terrains.py:1068-1097]().
*   **BoxNarrowBeamsTerrainCfg**: Parallel beams with configurable width and spacing [src/mjlab/terrains/primitive_terrains.py:1223-1238]().

---

## Flat Patch Sampling System

Flat patch sampling identifies safe spawn locations on rough terrain where a robot can stand upright without clipping through geometry.

### Algorithm
The sampling process uses morphological filters on the heightfield data:
1.  **Footprint Creation**: Defines a circular mask with `patch_radius` [src/mjlab/terrains/utils.py:48-51]().
2.  **Flatness Testing**: Computes the maximum height difference within the footprint using `ndimage.maximum_filter` and `ndimage.minimum_filter` [src/mjlab/terrains/utils.py:55-58]().
3.  **Validation**: A location is valid if the height variation is below `max_height_diff` and it satisfies coordinate range constraints [src/mjlab/terrains/utils.py:60-75]().
4.  **Coordinate Mapping**: MuJoCo heightfields map columns to the x-axis and rows to the y-axis [src/mjlab/terrains/utils.py:77-84]().

**Sources**: [src/mjlab/terrains/terrain_generator.py:17-38](), [src/mjlab/terrains/utils.py:25-111]()

---

## Configuration Presets

The `mjlab.terrains.config` module provides named presets for common terrain configurations [src/mjlab/terrains/config.py:1-23]().

| Preset Name | Configuration Class | Key Default Parameters |
| :--- | :--- | :--- |
| `flat` | `BoxFlatTerrainCfg` | Flat plane [src/mjlab/terrains/config.py:41]() |
| `pyramid_stairs` | `BoxPyramidStairsTerrainCfg` | `step_height_range=(0.0, 0.2)`, `step_width=0.3` [src/mjlab/terrains/config.py:46-55]() |
| `random_rough` | `HfRandomUniformTerrainCfg` | `noise_range=(0.02, 0.10)`, `noise_step=0.02` [src/mjlab/terrains/config.py:99-108]() |
| `stepping_stones`| `BoxSteppingStonesTerrainCfg`| `stone_height=0.2`, `platform_width=1.0` [src/mjlab/terrains/config.py:212-228]() |
| `perlin_noise` | `HfPerlinNoiseTerrainCfg` | `octaves=4`, `scale=10.0` [src/mjlab/terrains/config.py:137-151]() |

**Sources**: [src/mjlab/terrains/config.py:26-265]()

---

# Page: Sensor System

# Sensor System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/index.rst](docs/source/sensors/index.rst)
- [docs/source/sensors/raycast_sensor.rst](docs/source/sensors/raycast_sensor.rst)
- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml](src/mjlab/asset_zoo/robots/unitree_g1/xmls/g1.xml)
- [src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml](src/mjlab/asset_zoo/robots/unitree_go1/xmls/go1.xml)
- [src/mjlab/envs/mdp/observations.py](src/mjlab/envs/mdp/observations.py)
- [src/mjlab/sensor/__init__.py](src/mjlab/sensor/__init__.py)
- [src/mjlab/sensor/builtin_sensor.py](src/mjlab/sensor/builtin_sensor.py)
- [src/mjlab/sensor/camera_sensor.py](src/mjlab/sensor/camera_sensor.py)
- [src/mjlab/sensor/contact_sensor.py](src/mjlab/sensor/contact_sensor.py)
- [src/mjlab/sensor/raycast_sensor.py](src/mjlab/sensor/raycast_sensor.py)
- [src/mjlab/sensor/sensor.py](src/mjlab/sensor/sensor.py)
- [src/mjlab/sensor/sensor_context.py](src/mjlab/sensor/sensor_context.py)
- [src/mjlab/sensor/terrain_height_sensor.py](src/mjlab/sensor/terrain_height_sensor.py)
- [src/mjlab/tasks/manipulation/mdp/observations.py](src/mjlab/tasks/manipulation/mdp/observations.py)
- [src/mjlab/viewer/viser/camera_viewer.py](src/mjlab/viewer/viser/camera_viewer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_camera_sensor.py](tests/test_camera_sensor.py)
- [tests/test_contact_sensor.py](tests/test_contact_sensor.py)
- [tests/test_foot_height_sensor.py](tests/test_foot_height_sensor.py)
- [tests/test_manipulation_observations.py](tests/test_manipulation_observations.py)
- [tests/test_projected_gravity_sensor.py](tests/test_projected_gravity_sensor.py)
- [tests/test_raycast_sensor.py](tests/test_raycast_sensor.py)
- [tests/test_sensor_caching.py](tests/test_sensor_caching.py)

</details>



The sensor system in `mjlab` provides a unified abstraction layer for gathering data from the physics simulation. It bridges the gap between raw MuJoCo sensor data and the batched, GPU-accelerated requirements of reinforcement learning. The system supports high-performance contact tracking, BVH-accelerated raycasting, and RGB-D camera rendering via `mujoco_warp`.

## Core Abstractions

All sensors in `mjlab` follow a common interface defined in `mjlab.sensor.sensor.py`.

### Sensor and SensorCfg
The system uses a configuration-instance pattern:
*   **`SensorCfg`**: A dataclass containing parameters (e.g., resolution, patterns, attachment points). It implements `build()` to instantiate the sensor and `edit_spec()` to modify the MuJoCo `MjSpec` [src/mjlab/sensor/sensor.py:22-36]().
*   **`Sensor`**: The base class for all sensor instances. It manages per-step data caching to ensure expensive computations (like raycasting or camera rendering) only happen once per simulation step [src/mjlab/sensor/sensor.py:38-55]().

### Data Flow and Caching
Sensors implement a "write-forward-read" pattern integrated with the `Simulation` and `Scene` classes.
1.  **`initialize()`**: Called after model compilation to cache MuJoCo indices and allocate GPU buffers [src/mjlab/sensor/sensor.py:75-93]().
2.  **`update()`**: Called after a simulation step to invalidate the internal cache [src/mjlab/sensor/sensor.py:141-151]().
3.  **`data` property**: When accessed, it calls the internal `_compute_data()` method only if the cache is invalid, returning structured tensors [src/mjlab/sensor/sensor.py:96-111]().

**Sensor Data Flow Diagram**
```mermaid
graph TD
    subgraph "Simulation_Loop"
        SIM_STEP["Simulation.step()"] --> SENSE["Simulation.sense()"]
        SENSE --> SENSOR_UPD["Sensor.update()"]
        SENSOR_UPD --> INV_CACHE["_cache_valid = False"]
    end

    subgraph "Observation_Access"
        MDP["MDP Observation Function"] --> DATA_PROP["Sensor.data"]
        DATA_PROP --> CHECK_CACHE{Cache Valid?}
        CHECK_CACHE -- "No" --> COMPUTE["Sensor._compute_data()"]
        COMPUTE --> VAL_CACHE["_cache_valid = True"]
        CHECK_CACHE -- "Yes" --> RETURN["Return _cached_data"]
        VAL_CACHE --> RETURN
    end
```
Sources: [src/mjlab/sensor/sensor.py:38-151](), [src/mjlab/sensor/sensor.py:96-111]()

## Sensor Types

### BuiltinSensor
Wraps standard MuJoCo sensors (e.g., accelerometers, gyros, joint sensors). It handles the mapping between the high-level `ObjRef` (referencing bodies, sites, or joints within an `Entity`) and the internal MuJoCo sensor array [src/mjlab/sensor/builtin_sensor.py:1-57]().

*   **`ObjRef`**: Specifies the target object and its entity namespace [src/mjlab/sensor/builtin_sensor.py:172-193]().
*   **Supported Types**: Includes `accelerometer`, `gyro`, `jointpos`, `force`, `rangefinder`, and more [src/mjlab/sensor/builtin_sensor.py:59-101]().

Sources: [src/mjlab/sensor/builtin_sensor.py:15-57](), [src/mjlab/sensor/builtin_sensor.py:196-212]()

### ContactSensor
Tracks collisions between a set of `primary` geoms/bodies and an optional `secondary` filter. It provides high-dimensional contact information including forces, normals, and air-time tracking [src/mjlab/sensor/contact_sensor.py:1-19]().

*   **Pattern Matching**: Uses regex to resolve groups of geoms (e.g., ".*_foot_collision") into tracking slots [src/mjlab/sensor/contact_sensor.py:69-89]().
*   **Reduction**: Can collapse multiple contacts on a single primary geom using `mindist`, `maxforce`, or `netforce` (summing all wrenches) [src/mjlab/sensor/contact_sensor.py:117-125]().
*   **Air-time Tracking**: Maintains accumulators for how long a primary has been in the air or in contact, essential for locomotion rewards [src/mjlab/sensor/contact_sensor.py:175-183]().

Sources: [src/mjlab/sensor/contact_sensor.py:91-159](), [src/mjlab/sensor/contact_sensor.py:186-210]()

### RayCastSensor
Provides BVH-accelerated raycasting using `mujoco_warp`. It supports various patterns for terrain scanning and obstacle detection [src/mjlab/sensor/raycast_sensor.py:1-8]().

*   **Patterns**:
    *   `GridPatternCfg`: Parallel rays in a 2D grid [src/mjlab/sensor/raycast_sensor.py:53-63]().
    *   `PinholeCameraPatternCfg`: Rays diverging from a point, matching camera optics [src/mjlab/sensor/raycast_sensor.py:103-118]().
    *   `RingPatternCfg`: Circular or LIDAR-like ray patterns [src/mjlab/sensor/raycast_sensor.py:228-243]().
*   **Alignment**: Rays can be aligned to the "base" (following robot tilt), "yaw" (fixed vertical, following heading), or "world" [src/mjlab/sensor/raycast_sensor.py:31-31]().

Sources: [src/mjlab/sensor/raycast_sensor.py:261-305](), [src/mjlab/sensor/raycast_sensor.py:316-339]()

### TerrainHeightSensor
A specialized `RayCastSensor` that calculates vertical clearance (`frame_z - hit_z`). It is optimized for height-map observations and supports reductions like `min` to find the closest terrain point per frame [src/mjlab/sensor/terrain_height_sensor.py:1-37]().

Sources: [src/mjlab/sensor/terrain_height_sensor.py:43-94]()

### CameraSensor
Handles RGB, Depth, and Segmentation rendering. It requires a `SensorContext` to manage the underlying `mujoco_warp` render context [src/mjlab/sensor/camera_sensor.py:1-13]().

*   **Data Types**: Supports `rgb` (uint8), `depth` (float32), and `segmentation` (int32 object IDs and types) [src/mjlab/sensor/camera_sensor.py:109-132]().
*   **Shared Context**: Multiple cameras share a single GPU render context via `SensorContext` for efficiency [src/mjlab/sensor/sensor_context.py:39-55]().

Sources: [src/mjlab/sensor/camera_sensor.py:25-95](), [src/mjlab/sensor/sensor_context.py:123-202]()

## System Architecture

The following diagram illustrates the relationship between the configuration classes and the runtime sensor entities.

**Entity Mapping: Configuration to Runtime**
```mermaid
graph LR
    subgraph "Configuration_Space"
        BCfg["BuiltinSensorCfg"]
        CCfg["ContactSensorCfg"]
        RCfg["RayCastSensorCfg"]
        CamCfg["CameraSensorCfg"]
    end

    subgraph "Runtime_Entity_Space"
        BS["BuiltinSensor"]
        CS["ContactSensor"]
        RS["RayCastSensor"]
        CamS["CameraSensor"]
        SCTX["SensorContext"]
    end

    BCfg -- "build()" --> BS
    CCfg -- "build()" --> CS
    RCfg -- "build()" --> RS
    CamCfg -- "build()" --> CamS

    RS -- "requires" --> SCTX
    CamS -- "requires" --> SCTX

    BS -- "reads" --> MJ_DATA["mujoco.MjData.sensordata"]
    CS -- "reads" --> MJ_DATA
    RS -- "uses" --> WP_BVH["warp.Bvh"]
    CamS -- "uses" --> MJW_RENDER["mjwarp.RenderContext"]
```
Sources: [src/mjlab/sensor/sensor.py:22-55](), [src/mjlab/sensor/sensor_context.py:39-87]()

## Integration with Scene and Simulation

Sensors are registered during `Scene` construction and initialized by the `Simulation`.

| Phase | Responsibility | Key Function |
| :--- | :--- | :--- |
| **Construction** | Sensors add themselves to the MuJoCo `MjSpec`. | `Sensor.edit_spec()` [src/mjlab/sensor/sensor.py:58-72]() |
| **Initialization** | Sensors find their IDs in the compiled `MjModel`. | `Sensor.initialize()` [src/mjlab/sensor/sensor.py:75-93]() |
| **Preparation** | Raycast sensors transform rays into world frame. | `SensorContext.prepare()` [src/mjlab/sensor/sensor_context.py:113-117]() |
| **Sensing** | Simulation executes MuJoCo/Warp sensing kernels. | `Simulation.sense()` [src/mjlab/sim/sim.py:127-130]() |
| **Post-processing** | Raycast hits are calculated; data is cached. | `SensorContext.finalize()` [src/mjlab/sensor/sensor_context.py:118-122]() |

Sources: [src/mjlab/sensor/sensor.py:57-93](), [src/mjlab/sensor/sensor_context.py:113-122]()

### Sensor Context Management
The `SensorContext` acts as a resource manager for GPU-heavy sensors. It coordinates the `mjwarp.RenderContext` and handles the unpacking of bit-packed RGB data into standard channels via `_unpack_rgb_kernel` [src/mjlab/sensor/sensor_context.py:19-33]().

**Sensor Context Resource Mapping**
```mermaid
graph TD
    SCTX["SensorContext"]
    MJW_RC["mjwarp.RenderContext"]
    WP_DEV["warp.Device"]

    SCTX --> MJW_RC
    SCTX --> WP_DEV

    subgraph "RayCast_Resources"
        RS["RayCastSensor"] --> SCTX
        RS --> PREP["prepare_rays()"]
        RS --> POST["postprocess_rays()"]
    end

    subgraph "Camera_Resources"
        CS["CameraSensor"] --> SCTX
        CS --> RGB["get_rgb()"]
        CS --> DEPTH["get_depth()"]
        CS --> SEG["get_segmentation()"]
    end
```
Sources: [src/mjlab/sensor/sensor_context.py:39-122](), [src/mjlab/sensor/sensor_context.py:123-230]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides practical guidance for common mjlab workflows, from training policies to evaluating and deploying them. It covers command-line interface usage, configuration patterns, and typical development cycles.

For installation instructions, see [Installation](#2.1). For detailed architecture and design patterns, see [Core Architecture](#3). For specific workflow deep-dives, refer to the child pages of this section.

---

## Overview of mjlab Workflows

mjlab supports end-to-end RL workflows for robotics research. The primary workflows are:

| Workflow | Entry Point | Output | Description |
|----------|-------------|--------|-------------|
| **Training** | `uv run train <task-id>` | Checkpoint, W&B logs | Train a policy on a registered task |
| **Evaluation** | `uv run play <task-id>` | Visual playback | Evaluate policy with interactive viewer |
| **Demo** | `uv run demo` | Visual playback | Run pre-trained example (G1 tracking) |
| **Artifact Prep**| `uv run csv_to_npz` | `.npz` motion file | Convert CSV motion data for tracking tasks |

These workflows operate on **tasks**, which are registered configurations that define an RL problem. Tasks map to environment configurations (`ManagerBasedRlEnvCfg`), RL algorithm configurations (`RslRlBaseRunnerCfg`), and optional custom runner classes.

Sources: [src/mjlab/scripts/train.py:25-46](), [src/mjlab/scripts/play.py:59-65](), [src/mjlab/scripts/csv_to_npz.py:183-214]()

---

## Task-Based Execution Model

```mermaid
graph TB
    subgraph "Task Registry System"
        TASK_ID["Task ID<br/>(e.g., Mjlab-Velocity-Flat-Unitree-G1)"]
        REGISTRY["Task Registry Functions<br/>load_env_cfg()<br/>load_rl_cfg()<br/>load_runner_cls()"]
    end
    
    subgraph "Configuration Layer"
        ENV_CFG["ManagerBasedRlEnvCfg<br/>observations, actions,<br/>rewards, events"]
        RL_CFG["RslRlBaseRunnerCfg<br/>algorithm params,<br/>experiment name"]
        RUNNER_CLS["Runner Class<br/>(default: MjlabOnPolicyRunner)"]
    end
    
    subgraph "Execution Layer"
        TRAIN_CMD["uv run train <task-id>"]
        PLAY_CMD["uv run play <task-id>"]
        TRAIN_CONFIG["TrainConfig<br/>env, agent,<br/>gpu_ids, video"]
        PLAY_CONFIG["PlayConfig<br/>checkpoint loading,<br/>viewer selection"]
    end
    
    subgraph "Runtime"
        ENV["ManagerBasedRlEnv<br/>Scene + Managers"]
        RUNNER["MjlabOnPolicyRunner<br/>rollout + update"]
        VIEWER["BaseViewer<br/>NativeMujocoViewer or<br/>ViserPlayViewer"]
    end
    
    TASK_ID --> REGISTRY
    REGISTRY --> ENV_CFG
    REGISTRY --> RL_CFG
    REGISTRY --> RUNNER_CLS
    
    TRAIN_CMD --> TRAIN_CONFIG
    PLAY_CMD --> PLAY_CONFIG
    
    TRAIN_CONFIG --> ENV_CFG
    TRAIN_CONFIG --> RL_CFG
    PLAY_CONFIG --> ENV_CFG
    
    ENV_CFG --> ENV
    RL_CFG --> RUNNER
    RUNNER_CLS --> RUNNER
    ENV --> RUNNER
    ENV --> VIEWER
    
    RUNNER --> CHECKPOINT["Checkpoint<br/>(model_XXXX.pt)"]
    CHECKPOINT --> PLAY_CMD
```

**Task ID Resolution Flow:** Users invoke commands with a task ID. Registry functions [src/mjlab/tasks/registry.py:16-17]() resolve the ID to configuration objects. These configs are instantiated into runtime objects like `ManagerBasedRlEnv` [src/mjlab/envs/manager_based_rl_env.py:13]() and `MjlabOnPolicyRunner` [src/mjlab/rl/runner.py:11](). Training produces checkpoints that can be loaded during evaluation using `get_wandb_checkpoint_path` [src/mjlab/utils/os.py:63-104]().

Sources: [src/mjlab/scripts/train.py:13-22](), [src/mjlab/scripts/play.py:14-24](), [src/mjlab/utils/os.py:63-104](), [src/mjlab/rl/runner.py:11-15]()

---

## Command-Line Interface Patterns

### Training Command Structure

```bash
uv run train <task-id> [task overrides] [training flags]
```

**Task ID:** Required first positional argument. Must match a registered task.

**Task Overrides:** Configuration parameters passed via CLI. mjlab uses `tyro` for configuration, which allows dotted path syntax:

```bash
# Override environment parameters
uv run train Mjlab-Velocity-Flat-Unitree-G1 --env.scene.num-envs 4096

# Override agent/RL parameters
uv run train Mjlab-Velocity-Flat-Unitree-G1 --agent.max_iterations 5000
```

**Training Flags:** Control training execution behavior:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--gpu-ids` | `list[int] \| "all" \| None` | `[0]` | GPU device indices for multi-GPU training [src/mjlab/scripts/train.py:40]() |
| `--video` | `bool` | `False` | Record rollout videos to disk [src/mjlab/scripts/train.py:30]() |
| `--enable-nan-guard` | `bool` | `False` | Enable NaN detection and logging [src/mjlab/scripts/train.py:33]() |
| `--registry-name` | `str \| None` | `None` | W&B motion artifact for tracking tasks [src/mjlab/scripts/train.py:29]() |

Sources: [src/mjlab/scripts/train.py:26-40]()

### Evaluation Command Structure

```bash
uv run play <task-id> [evaluation flags]
```

**Evaluation Flags:**

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `--wandb-run-path` | `str \| None` | `None` | Load checkpoint from W&B run [src/mjlab/scripts/play.py:37]() |
| `--checkpoint-file` | `str \| None` | `None` | Local checkpoint path [src/mjlab/scripts/play.py:40]() |
| `--viewer` | `"native" \| "viser"` | `"auto"` | Viewer backend selection [src/mjlab/scripts/play.py:49]() |
| `--agent` | `"zero" \| "random" \| "trained"` | `"trained"` | Use dummy agent instead of policy [src/mjlab/scripts/play.py:35]() |

Dummy agents (`--agent zero` or `--agent random`) are useful for sanity-checking MDP definitions before training [src/mjlab/scripts/play.py:184-210]().

Sources: [src/mjlab/scripts/play.py:34-52](), [src/mjlab/scripts/play.py:184-210]()

---

## Configuration System Architecture

```mermaid
graph TB
    subgraph "User-Facing CLI"
        CLI["uv run train Mjlab-Task-Id<br/>--env.scene.num-envs 4096<br/>--agent.max_iterations 1000"]
    end
    
    subgraph "Configuration Loading"
        TYRO["tyro.cli()<br/>Parse CLI args"]
        TASK_LOAD["TrainConfig.from_task(task_id)"]
        LOAD_ENV["load_env_cfg(task_id)"]
        LOAD_RL["load_rl_cfg(task_id)"]
    end
    
    subgraph "Configuration Objects"
        TRAIN_CFG["TrainConfig<br/>@dataclass(frozen=True)"]
        ENV_CFG["ManagerBasedRlEnvCfg"]
        RL_CFG["RslRlBaseRunnerCfg"]
    end
    
    subgraph "Runtime Instantiation"
        ENV_INIT["ManagerBasedRlEnv(cfg=env_cfg)"]
        WRAPPER["RslRlVecEnvWrapper(env)"]
        RUNNER_INIT["MjlabOnPolicyRunner(env, agent_cfg)"]
    end
    
    CLI --> TYRO
    TYRO --> TASK_LOAD
    TASK_LOAD --> LOAD_ENV
    TASK_LOAD --> LOAD_RL
    
    LOAD_ENV --> ENV_CFG
    LOAD_RL --> RL_CFG
    
    ENV_CFG --> TRAIN_CFG
    RL_CFG --> TRAIN_CFG
    
    TRAIN_CFG --> ENV_INIT
    ENV_INIT --> WRAPPER
    WRAPPER --> RUNNER_INIT
    RUNNER_INIT --> LEARN["runner.learn()"]
```

**Configuration Flow:** CLI arguments are parsed by `tyro`, which loads default configurations from the task registry and applies user overrides [src/mjlab/scripts/train.py:42-46](). The frozen `TrainConfig` dataclass ensures immutability. Runtime objects are instantiated from these configs, maintaining separation between configuration and execution [src/mjlab/scripts/train.py:110-167]().

Sources: [src/mjlab/scripts/train.py:26-46](), [src/mjlab/scripts/train.py:150-167]()

---

## GPU Selection and Device Management

mjlab's GPU selection system maps user-specified indices to physical devices via the `select_gpus()` utility [src/mjlab/utils/gpu.py:18]():

```mermaid
graph LR
    subgraph "User Input"
        USER_FLAGS["--gpu-ids [0, 1]"]
    end
    
    subgraph "Environment Reading"
        READ_ENV["Read CUDA_VISIBLE_DEVICES"]
    end
    
    subgraph "Selection Logic"
        SELECT["select_gpus(gpu_ids)"]
        MAP["Map indices to physical IDs"]
    end
    
    subgraph "Environment Setting"
        SET_CUDA["Set CUDA_VISIBLE_DEVICES"]
        SET_EGL["Set MUJOCO_EGL_DEVICE_ID<br/>(per worker)"]
    end
    
    USER_FLAGS --> READ_ENV
    READ_ENV --> SELECT
    SELECT --> MAP
    MAP --> SET_CUDA
    SET_CUDA --> SET_EGL
```

**GPU Selection Behavior:**
- **Distributed Training:** Scale to multiple GPUs using `--gpu-ids` [src/mjlab/scripts/train.py:40]().
- **EGL Device ID:** The script automatically sets `MUJOCO_EGL_DEVICE_ID` to match the local rank for efficient rendering [src/mjlab/scripts/train.py:59]().
- **CPU Mode:** If `CUDA_VISIBLE_DEVICES` is empty, the system defaults to CPU [src/mjlab/scripts/train.py:51-54]().

Sources: [src/mjlab/scripts/train.py:50-63](), [src/mjlab/utils/gpu.py:18]()

---

## Workflow Execution Modes

```mermaid
graph TB
    subgraph "Process Spawning"
        GPU_COUNT{GPU Count?}
        DIRECT["Direct Execution<br/>(Single GPU/CPU)"]
        MULTI["torchrunx.Launcher<br/>(Multi-GPU)"]
    end
    
    subgraph "Worker Logic"
        W0["Rank 0 Worker<br/>I/O + Training"]
        WN["Rank N Worker<br/>Training only"]
    end
    
    subgraph "Training Loop"
        ENV["ManagerBasedRlEnv"]
        WRAP["RslRlVecEnvWrapper"]
        RUNNER["MjlabOnPolicyRunner"]
    end
    
    GPU_COUNT -->|1| DIRECT
    GPU_COUNT -->|>1| MULTI
    DIRECT --> W0
    MULTI --> W0 & WN
    W0 & WN --> ENV --> WRAP --> RUNNER
```

**Single vs Multi-GPU Execution:**
- **Multi-GPU:** Uses `torchrunx` to spawn processes [src/mjlab/scripts/train.py:214-219](). Each worker sets its own seed based on `RANK` to ensure exploration diversity [src/mjlab/scripts/train.py:62]().
- **I/O Handling:** Only Rank 0 writes config files [src/mjlab/scripts/train.py:163-165]() and records videos [src/mjlab/scripts/train.py:138-145]() to avoid race conditions.

Sources: [src/mjlab/scripts/train.py:49-170](), [src/mjlab/scripts/train.py:214-219]()

---

## Typical Development Cycle

```mermaid
graph TB
    START["Define Robot XML"]
    CONFIG["Configure Task MDP<br/>(obs, rewards, events)"]
    REGISTER["Register Task"]
    SANITY["Sanity Check<br/>(play --agent random)"]
    TRAIN["Train Policy"]
    PLAY["Visual Playback<br/>(play script)"]
    
    START --> CONFIG --> REGISTER --> SANITY --> TRAIN --> PLAY
```

**Key Development Steps:**
1. **Robot Definition:** Create MuJoCo XML and robot configuration [notebooks/create_new_task.ipynb:151-188]().
2. **Task Configuration:** Define rewards and observations in `ManagerBasedRlEnvCfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-148]().
3. **Sanity Check:** Use `play --agent random` to ensure physics and observations are valid before training [src/mjlab/scripts/play.py:35]().
4. **Motion Preparation:** For tracking tasks, use `csv_to_npz.py` to process reference data [src/mjlab/scripts/csv_to_npz.py:23-43]().

Sources: [notebooks/create_new_task.ipynb:19-28](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-201](), [src/mjlab/scripts/csv_to_npz.py:23-43]()

---

## Next Steps

This page provides an overview of mjlab's practical workflows. For detailed guides on specific topics, see:

- **[Training Workflows](#4.1)** — Detailed training script usage and W&B monitoring.
- **[Distributed Training](#4.2)** — Scaling to multi-GPU clusters.
- **[Creating Custom Tasks](#4.3)** — Tutorial on defining new robots and MDPs using the CartPole example.
- **[Motion Tracking Tasks](#4.4)** — Training humanoid imitation policies and using `csv_to_npz`.
- **[Manipulation Tasks](#4.5)** — Gripper control and camera observations for the YAM robot.
- **[Evaluation and Playback](#4.6)** — Using the interactive viewer and loading checkpoints from W&B.
- **[Working with Terrains](#4.7)** — Procedural terrain generation and curriculum.
- **[Domain Randomization](#4.8)** — Randomizing physics and actuators using `randomize_field`.
- **[Troubleshooting](#4.9)** — Solving common runtime issues like NaNs or CUDA graph errors.

Sources: [src/mjlab/scripts/train.py:1-48](), [src/mjlab/scripts/play.py:1-58](), [notebooks/create_new_task.ipynb:19-28]()

---

# Page: Training Workflows

# Training Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/training/motion_imitation.rst](docs/source/training/motion_imitation.rst)
- [docs/source/training/rsl_rl.rst](docs/source/training/rsl_rl.rst)
- [src/mjlab/rl/config.py](src/mjlab/rl/config.py)
- [src/mjlab/rl/runner.py](src/mjlab/rl/runner.py)
- [src/mjlab/rl/spatial_softmax.py](src/mjlab/rl/spatial_softmax.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/tracking/config/g1/rl_cfg.py](src/mjlab/tasks/tracking/config/g1/rl_cfg.py)
- [src/mjlab/tasks/tracking/rl/runner.py](src/mjlab/tasks/tracking/rl/runner.py)
- [src/mjlab/tasks/velocity/config/g1/rl_cfg.py](src/mjlab/tasks/velocity/config/g1/rl_cfg.py)
- [src/mjlab/tasks/velocity/config/go1/rl_cfg.py](src/mjlab/tasks/velocity/config/go1/rl_cfg.py)
- [src/mjlab/tasks/velocity/rl/runner.py](src/mjlab/tasks/velocity/rl/runner.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_runner.py](tests/test_runner.py)

</details>



This page describes how to train reinforcement learning policies using mjlab's training infrastructure. It covers the training command syntax, configuration options, the training loop architecture, and monitoring capabilities.

For information about defining custom tasks before training, see [Creating Custom Tasks](). For motion-specific training workflows, see [Motion Tracking Tasks](). For evaluation and visualization of trained policies, see [Evaluation and Playback]().

## Overview

Training in mjlab uses the `train` script to execute PPO (Proximal Policy Optimization) via the `rsl-rl` library. The workflow consists of:

1.  **Task Selection**: Choose a registered environment by its `task_id`.
2.  **Configuration**: Override default hyperparameters via CLI flags.
3.  **Execution**: Run massively parallel simulation with GPU acceleration.
4.  **Monitoring**: Track metrics and checkpoints via Weights & Biases (W&B).
5.  **Checkpointing**: Save policy networks and environment states at regular intervals.

### Training System Architecture
The following diagram bridges the high-level concepts to the specific classes and files responsible for the training lifecycle.

```mermaid
graph LR
    CLI["CLI: uv run train"] --> TaskReg["Task Registry<br/>(mjlab.tasks.registry)"]
    TaskReg --> EnvCfg["ManagerBasedRlEnvCfg<br/>(mjlab.envs.ManagerBasedRlEnvCfg)"]
    TaskReg --> AgentCfg["RslRlOnPolicyRunnerCfg<br/>(mjlab.rl.config)"]
    EnvCfg --> Env["ManagerBasedRlEnv<br/>(mjlab.envs.ManagerBasedRlEnv)"]
    AgentCfg --> Runner["MjlabOnPolicyRunner<br/>(mjlab.rl.runner)"]
    Env --> Runner
    Runner --> WandB["Weights & Biases<br/>(Logging & Checkpoints)"]
```

Sources: [src/mjlab/scripts/train.py:1-23](), [src/mjlab/rl/runner.py:11-15](), [docs/source/training/rsl_rl.rst:7-11]()

## Basic Training Commands

### Velocity Tracking Task

Train a robot to follow velocity commands on flat terrain:

```bash
MUJOCO_GL=egl uv run train Mjlab-Velocity-Flat-Unitree-G1 --num-envs 4096
```

| Component | Purpose |
| :--- | :--- |
| `MUJOCO_GL=egl` | Use headless EGL rendering backend (required on servers). |
| `uv run train` | Execute training script via `uv` package manager. |
| `Mjlab-Velocity-Flat-Unitree-G1` | Task ID registered in the system. |
| `--num-envs 4096` | Override default number of parallel environments. |

Sources: [src/mjlab/scripts/train.py:49-60](), [docs/source/training/rsl_rl.rst:61-69]()

### Motion Tracking Task

Train a robot to imitate reference motions from the WandB registry:

```bash
MUJOCO_GL=egl uv run train Mjlab-Tracking-Flat-Unitree-G1 \
  --registry-name your-org/motions/motion-name \
  --num-envs 4096
```

The `--registry-name` flag specifies a WandB artifact containing the reference motion [src/mjlab/scripts/train.py:85-94](). For tracking tasks, the script checks if a `MotionCommandCfg` exists in the environment commands to handle motion file downloading [src/mjlab/scripts/train.py:73-80]().

Sources: [src/mjlab/scripts/train.py:85-100](), [src/mjlab/tasks/tracking/rl/runner.py:56-60]()

## Training Script Implementation

The training script `src/mjlab/scripts/train.py` handles environment instantiation, RL runner setup, and distributed launching.

### Execution Data Flow
This diagram maps the `run_train` and `launch_training` functions to the system execution flow.

```mermaid
graph TB
    Main["launch_training()<br/>src/mjlab/scripts/train.py:182"]
    TaskParse["TrainConfig.from_task()<br/>load_env_cfg/load_rl_cfg"]
    SelectGPU["select_gpus()<br/>mjlab.utils.gpu"]
    
    CheckGPUs{"num_gpus > 1?"}
    
    SingleGPU["run_train()<br/>Direct execution"]
    MultiGPU["torchrunx.Launcher<br/>Distributed training"]
    
    RunTrain["run_train()<br/>src/mjlab/scripts/train.py:49"]
    SetupEnv["Setup device, seed<br/>MUJOCO_EGL_DEVICE_ID"]
    
    CreateEnv["ManagerBasedRlEnv()"]
    WrapEnv["RslRlVecEnvWrapper()"]
    CreateRunner["load_runner_cls()<br/>MjlabOnPolicyRunner"]
    
    Resume{"resume=True?"}
    LoadCheckpoint["get_checkpoint_path()<br/>or get_wandb_checkpoint_path()"]
    
    Learn["runner.learn()<br/>PPO training loop"]
    
    Main --> TaskParse
    TaskParse --> SelectGPU
    SelectGPU --> CheckGPUs
    
    CheckGPUs -->|Single| SingleGPU
    CheckGPUs -->|Multi| MultiGPU
    
    SingleGPU --> RunTrain
    MultiGPU --> RunTrain
    
    RunTrain --> SetupEnv
    SetupEnv --> CreateEnv
    CreateEnv --> WrapEnv
    WrapEnv --> CreateRunner
    
    CreateRunner --> Resume
    Resume -->|Yes| LoadCheckpoint
    Resume -->|No| Learn
    LoadCheckpoint --> Learn
```

Sources: [src/mjlab/scripts/train.py:49-180](), [src/mjlab/scripts/train.py:182-205](), [src/mjlab/utils/gpu.py:18-18]()

## Configuration System

Training behavior is controlled by two primary configuration hierarchies, both exposed via `tyro` for command-line overrides [src/mjlab/scripts/train.py:25-41]().

### Environment Configuration (`ManagerBasedRlEnvCfg`)

Defines the simulation physics, scene composition, and MDP terms.

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `scene.num_envs` | `int` | Number of parallel environments. |
| `sim.mujoco.timestep` | `float` | Physics timestep (MuJoCo `opt.timestep`). |
| `decimation` | `int` | Action repeat factor (policy dt = timestep * decimation). |
| `observations` | `dict` | Observation group definitions (actor/critic). |
| `actions` | `dict` | Action term definitions (e.g., JointPosition). |
| `rewards` | `dict` | Reward term definitions and weights. |

Sources: [src/mjlab/envs/manager_based_rl_env.py:13-13](), [tests/test_runner.py:63-94]()

### RL Algorithm Configuration (`RslRlOnPolicyRunnerCfg`)

Defines PPO hyperparameters and network architecture [src/mjlab/rl/config.py:129-146]().

| Field | Type | Purpose |
| :--- | :--- | :--- |
| `max_iterations` | `int` | Total training iterations. |
| `num_steps_per_env` | `int` | Steps per environment per update. |
| `actor` | `RslRlModelCfg` | Actor network architecture (MLP, CNN, or RNN). |
| `critic` | `RslRlModelCfg` | Critic network architecture. |
| `algorithm` | `RslRlPpoAlgorithmCfg` | PPO parameters (LR, entropy, KL, etc.). |
| `experiment_name` | `str` | Directory name for grouping runs. |
| `resume` | `bool` | Whether to load a checkpoint and continue. |

Sources: [src/mjlab/rl/config.py:129-146](), [src/mjlab/rl/config.py:42-82]()

### CLI Overrides

Every field in the config classes is exposed as a CLI flag. Note that CLI flags use hyphens while code uses underscores [docs/source/training/rsl_rl.rst:83-84]().

```bash
# Override number of environments and learning rate
uv run train Mjlab-Velocity-Flat-Unitree-G1 \
    --num-envs 4096 \
    --agent.algorithm.learning-rate 3e-4 \
    --agent.max-iterations 10000
```

Sources: [docs/source/training/rsl_rl.rst:67-88]()

## Training Loop and Runner Implementation

The `MjlabOnPolicyRunner` extends `rsl_rl.runners.OnPolicyRunner` to support environment state persistence and ONNX export.

### Environment State Persistence
The runner overrides `save()` and `load()` to preserve the `common_step_counter` from the environment [src/mjlab/rl/runner.py:73-141](). This is critical for tasks using curriculum-based difficulty.

```mermaid
sequenceDiagram
    participant Runner as MjlabOnPolicyRunner
    participant Env as ManagerBasedRlEnv
    participant Storage as rsl_rl.RolloutStorage
    participant Policy as ActorCritic
    
    loop Collect Data
        Runner->>Env: step(actions)
        Env-->>Runner: obs, rewards, dones, infos
        Runner->>Policy: forward(obs)
        Runner->>Storage: add_transitions()
    end
    Runner->>Policy: update()
    Runner->>Runner: save(checkpoint.pt)
    Note over Runner, Env: Saves policy + common_step_counter
```

Sources: [src/mjlab/rl/runner.py:67-82](), [src/mjlab/rl/runner.py:139-141](), [tests/test_runner.py:101-122]()

### ONNX Export and Metadata
Task-specific runners automatically export the policy to ONNX format during checkpointing.
- For tracking tasks, `MotionTrackingOnPolicyRunner` bundles reference motion data into the ONNX graph via `_OnnxMotionModel` [src/mjlab/tasks/tracking/rl/runner.py:18-44]().
- `VelocityOnPolicyRunner` attaches metadata such as robot configuration and run names to the ONNX file [src/mjlab/tasks/velocity/rl/runner.py:14-23]().

Sources: [src/mjlab/tasks/velocity/rl/runner.py:14-28](), [src/mjlab/tasks/tracking/rl/runner.py:61-90](), [src/mjlab/rl/runner.py:34-58]()

## Monitoring and Checkpointing

### Weights & Biases Integration
mjlab logs experiment metrics and uploads artifacts to WandB if `upload_model` is enabled [src/mjlab/rl/config.py:123-125]().
- **Metrics**: Rewards, episode lengths, and individual reward terms.
- **Artifacts**: Model checkpoints (`.pt`) and exported policies (`.onnx`).
- **Tags**: Custom tags can be added via `RslRlBaseRunnerCfg.wandb_tags` [src/mjlab/rl/config.py:109-110]().

Sources: [src/mjlab/rl/config.py:105-110](), [src/mjlab/scripts/train.py:169-170](), [src/mjlab/tasks/tracking/rl/runner.py:112-117]()

### Checkpoint Retrieval
The system provides utilities to retrieve checkpoints from local storage or WandB.
- `get_checkpoint_path`: Searches the local `log_path` for matching run and checkpoint patterns [src/mjlab/utils/os.py:23-60]().
- `get_wandb_checkpoint_path`: Downloads a checkpoint from a specified WandB run path (e.g., `entity/project/run_id`) and caches it locally [src/mjlab/utils/os.py:63-104]().

Sources: [src/mjlab/utils/os.py:23-60](), [src/mjlab/utils/os.py:63-104]()

## Distributed Training

mjlab supports multi-GPU training using `torchrunx`.
- **Launcher**: `launch_training` detects multiple GPUs via `select_gpus` and spawns workers using `torchrunx.Launcher` [src/mjlab/scripts/train.py:182-205]().
- **Rank Setup**: Workers are assigned a `LOCAL_RANK` and `RANK` from environment variables [src/mjlab/scripts/train.py:56-57]().
- **GPU Assignment**: Each worker sets `MUJOCO_EGL_DEVICE_ID` to its local rank for GPU-accelerated rendering [src/mjlab/scripts/train.py:59-60]().
- **Seeding**: The global seed is offset by `rank` to ensure environment diversity across processes [src/mjlab/scripts/train.py:62-67]().

Sources: [src/mjlab/scripts/train.py:192-201](), [src/mjlab/scripts/train.py:49-63]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [Dockerfile](Dockerfile)
- [docs/source/training/cloud.rst](docs/source/training/cloud.rst)
- [docs/source/training/distributed_training.rst](docs/source/training/distributed_training.rst)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [scripts/cloud/train-docker.yaml](scripts/cloud/train-docker.yaml)
- [scripts/cloud/train.yaml](scripts/cloud/train.yaml)
- [src/mjlab/scripts/_cli.py](src/mjlab/scripts/_cli.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/utils/gpu.py](src/mjlab/utils/gpu.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_gpu_selection.py](tests/test_gpu_selection.py)

</details>



This page documents mjlab's multi-GPU distributed training system using [torchrunx](https://github.com/apoorvkh/torchrunx). Each GPU runs independent rollouts with its own parallel environments, and gradients are synchronized during policy updates. Throughput scales nearly linearly with GPU count because the simulation workload is isolated on each device.

For general single-GPU training workflows, see [Training Workflows](#4.1). For policy evaluation, see [Evaluation and Playback](#4.6).

---

## Quick Start

**Multi-GPU training** (automatically spawns worker processes):

```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --gpu-ids 0 1 --env.scene.num-envs 4096
```

This spawns 2 worker processes (one per GPU), each running 4,096 parallel environments for a total of **8,192 environments**.

**Use all available GPUs**:

```bash
uv run train Mjlab-Velocity-Flat-Unitree-G1 --gpu-ids all --env.scene.num-envs 4096
```

**GPU selection respects `CUDA_VISIBLE_DEVICES`**:

```bash
export CUDA_VISIBLE_DEVICES=2,3  # Only GPUs 2 and 3 visible
uv run train <task> --gpu-ids 0 1  # Uses physical GPUs 2 and 3
```

**Sources**: [docs/source/training/distributed_training.rst:13-36](), [src/mjlab/scripts/train.py:182-220]()

---

## Architecture Overview

mjlab's distributed training consists of three components:

1. **`select_gpus()`** ([src/mjlab/utils/gpu.py:9-81]()): Resolves `--gpu-ids` to physical GPU indices via `CUDA_VISIBLE_DEVICES`.
2. **`launch_training()`** ([src/mjlab/scripts/train.py:182-220]()): Decides between direct execution (single GPU) or `torchrunx.Launcher` (multi-GPU).
3. **`run_train()`** ([src/mjlab/scripts/train.py:49-180]()): Worker function executed by each process, with rank-based I/O coordination.

**Execution path selection**:
- `num_gpus <= 1`: Call `run_train()` directly (single process) [src/mjlab/scripts/train.py:202-203]().
- `num_gpus > 1`: Use `torchrunx.Launcher` to spawn `workers_per_host=num_gpus` [src/mjlab/scripts/train.py:214-220]().

**Sources**: [src/mjlab/scripts/train.py:49-220](), [src/mjlab/utils/gpu.py:9-81](), [docs/source/training/distributed_training.rst:61-69]()

---

## Usage Patterns

### Basic Commands

| Mode | Command | Behavior |
|------|---------|----------|
| Single GPU (default) | `uv run train <task>` | Uses GPU 0, runs directly without process spawning [src/mjlab/scripts/train.py:40-40](). |
| Single GPU (explicit) | `uv run train <task> --gpu-ids 0` | Same as default. |
| Multi-GPU (specific) | `uv run train <task> --gpu-ids 0 1 2` | Spawns 3 processes, one per GPU. |
| Multi-GPU (all) | `uv run train <task> --gpu-ids all` | Uses all GPUs visible in `CUDA_VISIBLE_DEVICES` [src/mjlab/utils/gpu.py:73-74](). |
| CPU mode | `uv run train <task> --gpu-ids None` | Runs on CPU [src/mjlab/utils/gpu.py:48-49](). |

### Scaling Behavior

Multi-GPU training is **data-parallel, not work-splitting**. Each GPU runs the full `num-envs` count independently [src/mjlab/scripts/train.py:110-112]().

**Total experience per iteration** = `num_envs` × `num_steps_per_env` × `num_gpus`.

Because `max-iterations` is not automatically adjusted, training with more GPUs runs for proportionally longer total experience. If you want the same total training time, scale `max-iterations` down by the number of GPUs [docs/source/training/cloud.rst:120-124]().

**Sources**: [docs/source/training/distributed_training.rst:38-59](), [src/mjlab/scripts/train.py:110-112](), [docs/source/training/cloud.rst:120-124]()

---

## GPU Selection Mechanism

The `select_gpus()` function resolves user-specified GPU indices to physical device IDs.

**GPU Selection: Natural Language to Code Entity Mapping**

```mermaid
graph TB
    subgraph "CLI / Config Space"
        A["TrainConfig.gpu_ids: list[int] | 'all' | None"]
    end

    subgraph "Logic: select_gpus()"
        B{"Is None?"}
        C["Return (None, 0)"]
        D["Get CUDA_VISIBLE_DEVICES"]
        E{"Is Set?"}
        F["Parse indices from CSV"]
        G["Use torch.cuda.device_count()"]
        H{"Is 'all'?"}
        I["Return all available"]
        J["Map relative indices to physical"]
    end

    A --> B
    B -- Yes --> C
    B -- No --> D
    D --> E
    E -- Yes --> F
    E -- No --> G
    F --> H
    G --> H
    H -- Yes --> I
    H -- No --> J
```

**Resolution Order**:
1. **CPU mode**: `gpu_ids=None` → `(None, 0)` [src/mjlab/utils/gpu.py:48-49]().
2. **Map indices**:
   - If `CUDA_VISIBLE_DEVICES` is set: Indices map to the list provided in the env var [src/mjlab/utils/gpu.py:54-61]().
   - If not set: Indices map to the global device list [src/mjlab/utils/gpu.py:65-69]().

**Sources**: [src/mjlab/utils/gpu.py:9-81](), [src/mjlab/scripts/train.py:193-193](), [src/mjlab/scripts/train.py:40-40]()

---

## Process Spawning and Coordination

### Execution Flow: `launch_training()`

The `launch_training()` function orchestrates the execution mode and initializes the log directory.

```mermaid
graph TD
    subgraph "launch_training() Coordination"
        S["Start"] --> LOG["Create log_dir with timestamp"]
        LOG --> SEL["Call select_gpus(TrainConfig.gpu_ids)"]
        SEL --> ENV["Set CUDA_VISIBLE_DEVICES & MUJOCO_GL=egl"]
        ENV --> CHECK{"num_gpus <= 1?"}
        CHECK -- Yes --> DIRECT["Call run_train() directly"]
        CHECK -- No --> TX["Initialize torchrunx.Launcher"]
        TX --> SPAWN["launcher.run(run_train, ...)"]
    end
```

**Key Implementation Points**:
- **Log Isolation**: Worker logs are directed to `torchrunx_log_dir` or `{log_dir}/torchrunx` [src/mjlab/scripts/train.py:205-213]().
- **MuJoCo EGL**: `MUJOCO_GL` is set to `egl` to support headless rendering on multi-GPU nodes [src/mjlab/scripts/train.py:200-200]().
- **Environment Propagation**: The launcher is configured to copy `MUJOCO*` environment variables to all worker processes [src/mjlab/scripts/train.py:220-220]().

**Sources**: [src/mjlab/scripts/train.py:182-220](), [docs/source/training/distributed_training.rst:94-110]()

---

## Worker Initialization: `run_train()`

Each spawned worker executes `run_train()`, which handles process-specific setup.

**Rank-Based Coordination**:
- **Device Selection**: Each process uses `f"cuda:{local_rank}"` and sets `MUJOCO_EGL_DEVICE_ID` to match the local rank [src/mjlab/scripts/train.py:56-60]().
- **Seed Diversification**: `seed = cfg.agent.seed + rank` ensures that parallel workers explore different parts of the environment [src/mjlab/scripts/train.py:61-62]().
- **Single-Writer I/O**: Only `rank == 0` records videos via `VideoRecorder` [src/mjlab/scripts/train.py:138-146]() and writes configuration YAML files using `dump_yaml` [src/mjlab/scripts/train.py:163-165]().

**Sources**: [src/mjlab/scripts/train.py:49-180](), [docs/source/training/distributed_training.rst:90-91](), [src/mjlab/utils/os.py:8-21]()

---

## Distributed Data Flow

The distributed training logic relies on MuJoCo Warp isolation and RSL-RL gradient reduction.

```mermaid
sequenceDiagram
    participant R0 as "run_train() Rank 0 (GPU 0)"
    participant R1 as "run_train() Rank 1 (GPU 1)"
    participant AC as "All-Reduce (RslRlVecEnvWrapper)"

    Note over R0, R1: Independent Rollouts
    R0->>R0: "collect experience (seed+0)"
    R1->>R1: "collect experience (seed+1)"
    
    Note over R0, R1: Policy Update Phase
    R0->>R0: "Compute local gradients"
    R1->>R1: "Compute local gradients"
    
    R0->>AC: "Send local gradients"
    R1->>AC: "Send local gradients"
    AC-->>R0: "Return averaged gradients"
    AC-->>R1: "Return averaged gradients"
    
    R0->>R0: "runner.learn() step"
    R1->>R1: "runner.learn() step"
    Note over R0, R1: Policies Synchronized
```

**Synchronization Process**:
1. **Isolation**: mjlab isolates MuJoCo Warp simulations on each GPU using `wp.ScopedDevice` (internal to `ManagerBasedRlEnv`).
2. **Rollouts**: Workers are completely independent during the rollout phase [docs/source/training/distributed_training.rst:71-79]().
3. **Reduction**: During the update phase, RSL-RL synchronizes gradients via `torch.distributed.all_reduce`, averaging them across all workers before the optimizer step [docs/source/training/distributed_training.rst:81-88](). This is encapsulated within the `MjlabOnPolicyRunner` and `RslRlVecEnvWrapper` [src/mjlab/scripts/train.py:148-167]().

**Sources**: [docs/source/training/distributed_training.rst:61-88](), [src/mjlab/scripts/train.py:167-177](), [src/mjlab/rl/runner.py]()

---

## Environment Variable Reference

| Variable | Set/Read By | Purpose |
|----------|-------------|---------|
| `CUDA_VISIBLE_DEVICES` | `launch_training` | Restricts physical GPUs available to the launcher [src/mjlab/scripts/train.py:199](). |
| `LOCAL_RANK` | `run_train` | Determines the local GPU ID and EGL device [src/mjlab/scripts/train.py:56-60](). |
| `RANK` | `run_train` | Used to identify the master process (Rank 0) and offset seeds [src/mjlab/scripts/train.py:57-62](). |
| `MUJOCO_EGL_DEVICE_ID` | `run_train` | Synchronizes MuJoCo EGL rendering with the assigned CUDA device [src/mjlab/scripts/train.py:59](). |
| `TORCHRUNX_LOG_DIR` | `launch_training` | Redirects worker stdout/stderr logs [src/mjlab/scripts/train.py:205-213](). |

**Sources**: [src/mjlab/scripts/train.py:49-60](), [src/mjlab/scripts/train.py:195-213]()

---

# Page: Creating Custom Tasks

# Creating Custom Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/_static/tutorials/cartpole_swingup.mp4](docs/source/_static/tutorials/cartpole_swingup.mp4)
- [docs/source/_static/tutorials/cartpole_training_curve.png](docs/source/_static/tutorials/cartpole_training_curve.png)
- [docs/source/installation.rst](docs/source/installation.rst)
- [docs/source/tutorials.rst](docs/source/tutorials.rst)
- [docs/source/tutorials/cartpole.rst](docs/source/tutorials/cartpole.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/tasks/cartpole/__init__.py](src/mjlab/tasks/cartpole/__init__.py)
- [src/mjlab/tasks/cartpole/cartpole.xml](src/mjlab/tasks/cartpole/cartpole.xml)
- [src/mjlab/tasks/cartpole/cartpole_env_cfg.py](src/mjlab/tasks/cartpole/cartpole_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)

</details>



This page provides a step-by-step tutorial on defining new reinforcement learning tasks in `mjlab`. It covers the creation of robot XML models, environment configurations, reward design, and task registration, using a CartPole example for clarity.

## Overview

A task in `mjlab` is defined by a `ManagerBasedRlEnvCfg` object [src/mjlab/envs/manager_based_rl_env_cfg.py:10-40](). This configuration object aggregates all MDP (Markov Decision Process) components—observations, actions, rewards, terminations, and events—along with the scene and simulation settings [notebooks/create_new_task.ipynb:19-28]().

The following diagram bridges the natural language requirements of a task to the specific code entities used in `mjlab`.

Title: Task Specification to Code Entity Mapping
```mermaid
graph TB
    subgraph "Natural Language Task Specification"
        Goal["Goal: Balance a pole on a cart"]
        Limits["Constraints: Stay within rail bounds"]
        Rewards_NL["Rewards: Upright position, minimal movement"]
    end

    subgraph "Code Entity Space (ManagerBasedRlEnvCfg)"
        direction TB
        SceneCfg["mjlab.scene.SceneCfg<br/>(robot XML, num_envs)"]
        Obs["mjlab.managers.ObservationManagerCfg<br/>(joint_pos, joint_vel)"]
        Act["mjlab.managers.ActionManagerCfg<br/>(JointPositionActionCfg)"]
        Rew["mjlab.managers.RewardManagerCfg<br/>(track_upright, action_penalty)"]
        Term["mjlab.managers.TerminationManagerCfg<br/>(out_of_bounds, fell_over)"]
    end

    Goal --> Rew
    Limits --> Term
    Rewards_NL --> Rew
    SceneCfg --> [mjlab.scene.Scene]
    Obs --> [mjlab.managers.ObservationManager]
```
**Sources:** [src/mjlab/envs/manager_based_rl_env_cfg.py:10-40](), [notebooks/create_new_task.ipynb:19-28]()

## Step 1: Define the Robot (XML)

Every task begins with a MuJoCo XML file defining the physical system. For a CartPole, this includes a sliding cart and a hinged pole [docs/source/tutorials/cartpole.rst:29-52]().

```xml
<mujoco model="cartpole">
  <worldbody>
    <body name="cart" pos="0 0 1">
      <joint name="slider" type="slide" axis="1 0 0" limited="true" range="-1.8 1.8" damping="5e-4"/>
      <geom name="cart" type="box" size="0.2 0.15 0.1" mass="1"/>
      <body name="pole_1" childclass="pole">
        <joint name="hinge_1"/>
        <geom name="pole_1"/>
      </body>
    </body>
  </worldbody>
  <actuator>
    <motor name="slide" joint="slider" gear="10" ctrllimited="true" ctrlrange="-1 1"/>
  </actuator>
</mujoco>
```

In `mjlab`, you wrap this XML into an `EntityCfg` using a `spec_fn` (returning an `mujoco.MjSpec`) to allow for GPU-accelerated compilation [docs/source/tutorials/cartpole.rst:78-82]().

**Sources:** [src/mjlab/tasks/cartpole/cartpole.xml:1-37](), [docs/source/tutorials/cartpole.rst:29-52](), [notebooks/create_new_task.ipynb:187-187]()

## Step 2: Environment Configuration

The environment configuration defines how the agent interacts with the robot. This is typically implemented as a factory function that returns a `ManagerBasedRlEnvCfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-41]().

### Observations and Actions

Observations are grouped into terms within an `ObservationGroupCfg` [src/mjlab/managers/observation_manager.py:19-19](). For CartPole, the agent needs the cart position and pole angle. Actions are typically defined via `JointPositionActionCfg` or `XmlActuatorCfg` [docs/source/tutorials/cartpole.rst:84-87]().

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| **Observations** | `ObservationTermCfg` | Reads `joint_pos` and `joint_vel` from `EntityData`. |
| **Actions** | `ActionTermCfg` | Maps policy output to actuator `ctrl` values. |
| **Scene** | `SceneCfg` | Instantiates the `Entity` and sets `num_envs`. |

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:76-148](), [docs/source/tutorials/cartpole.rst:131-160](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

### Reward Design

Rewards are defined as functions that take the `ManagerBasedRlEnv` and return a `torch.Tensor` of shape `(num_envs,)` [src/mjlab/tasks/velocity/mdp/rewards.py:27-44]().

Title: Reward Calculation Data Flow
```mermaid
graph LR
    subgraph "Data Flow"
        Env["mjlab.envs.ManagerBasedRlEnv"] --> EntityData["mjlab.entity.EntityData<br/>(joint_pos, root_vel)"]
        EntityData --> RewardFunc["Reward Function<br/>(e.g., track_linear_velocity)"]
        RewardFunc --> Tensor["torch.Tensor<br/>(Batch Size: num_envs)"]
    end

    subgraph "Code Entities"
        EntityDataNode["mjlab.entity.EntityData"]
        RewardNode["mjlab.managers.RewardTermCfg"]
    end

    RewardFunc -.-> RewardNode
    EntityData -.-> EntityDataNode
```

Common reward functions in `mjlab` include `track_linear_velocity` or `upright` penalties [src/mjlab/tasks/velocity/mdp/rewards.py:27-110]().

**Sources:** [src/mjlab/tasks/velocity/mdp/rewards.py:27-110](), [docs/source/tutorials/cartpole.rst:180-184]()

## Step 3: Task Registration

To make a task accessible via the `train` and `play` scripts, it must be registered in the `mjlab` task registry using `register_mjlab_task` [src/mjlab/tasks/registry.py:22-41]().

```python
from mjlab.tasks.registry import register_mjlab_task

register_mjlab_task(
    task_id="Mjlab-CartPole-v0",
    env_cfg=cartpole_train_cfg,
    play_env_cfg=cartpole_play_cfg,
    rl_cfg=cartpole_ppo_cfg,
)
```

The registry stores these configurations and provides utility functions like `load_env_cfg` to retrieve deep copies for training [src/mjlab/tasks/registry.py:48-55]().

**Sources:** [src/mjlab/tasks/registry.py:22-41](), [src/mjlab/tasks/registry.py:48-55]()

## Step 4: Train vs. Play Configurations

It is standard practice to define two versions of the environment configuration:

1.  **Training Config (`env_cfg`)**:
    - High number of environments for parallelized GPU training [README.md:46-47]().
    - Observation noise and domain randomization (e.g., `geom_friction`) enabled [src/mjlab/tasks/velocity/velocity_env_cfg.py:238-247]().
    - Full event pipeline for resets and perturbations [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-237]().

2.  **Play Config (`play_env_cfg`)**:
    - Effectively infinite episode length for continuous visualization [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:164-166]().
    - Noise and randomizations disabled for clean evaluation [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:168-168]().
    - Sampling modes often adjusted for deterministic playback [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:172-176]().

**Sources:** [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:164-185](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-247](), [README.md:46-47]()

## Summary of Key Functions

| Function | File | Description |
|----------|------|-------------|
| `register_mjlab_task` | [src/mjlab/tasks/registry.py:22-41]() | Adds a task to the global registry. |
| `load_env_cfg` | [src/mjlab/tasks/registry.py:48-55]() | Retrieves a task's environment config. |
| `make_velocity_env_cfg` | [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-300]() | Factory for base velocity tracking tasks. |
| `unitree_g1_flat_env_cfg` | [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:188-210]() | Specific implementation for G1 robot on flat ground. |

**Sources:** [src/mjlab/tasks/registry.py:1-72](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-300](), [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:188-210]()

---

# Page: Motion Tracking Tasks

# Motion Tracking Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/asset_zoo/robots/__init__.py](src/mjlab/asset_zoo/robots/__init__.py)
- [src/mjlab/managers/command_manager.py](src/mjlab/managers/command_manager.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/registry.py](src/mjlab/tasks/registry.py)
- [src/mjlab/tasks/tracking/config/g1/__init__.py](src/mjlab/tasks/tracking/config/g1/__init__.py)
- [src/mjlab/tasks/tracking/config/g1/env_cfgs.py](src/mjlab/tasks/tracking/config/g1/env_cfgs.py)
- [src/mjlab/tasks/tracking/mdp/__init__.py](src/mjlab/tasks/tracking/mdp/__init__.py)
- [src/mjlab/tasks/tracking/mdp/commands.py](src/mjlab/tasks/tracking/mdp/commands.py)
- [src/mjlab/tasks/tracking/mdp/metrics.py](src/mjlab/tasks/tracking/mdp/metrics.py)
- [src/mjlab/tasks/tracking/scripts/evaluate.py](src/mjlab/tasks/tracking/scripts/evaluate.py)
- [src/mjlab/tasks/tracking/tracking_env_cfg.py](src/mjlab/tasks/tracking/tracking_env_cfg.py)
- [src/mjlab/tasks/velocity/config/g1/__init__.py](src/mjlab/tasks/velocity/config/g1/__init__.py)
- [src/mjlab/tasks/velocity/config/go1/__init__.py](src/mjlab/tasks/velocity/config/go1/__init__.py)
- [src/mjlab/tasks/velocity/mdp/velocity_command.py](src/mjlab/tasks/velocity/mdp/velocity_command.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [tests/test_tracking_metrics.py](tests/test_tracking_metrics.py)

</details>



Motion tracking tasks train robots to imitate reference motion sequences through reinforcement learning. These tasks use motion capture data as reference targets, with the policy learning to minimize tracking errors across joint positions, velocities, and body poses.

---

## Overview

Motion tracking tasks differ from velocity tracking tasks by providing explicit pose and velocity targets at each timestep rather than abstract velocity commands. The robot learns to match joint positions, velocities, and root body poses from a reference motion trajectory.

### Key Components

| Component | Description |
|-----------|-------------|
| `MotionLoader` | Class that loads `.npz` files and provides tensor-based access to motion data [src/mjlab/tasks/tracking/mdp/commands.py:36-39](). |
| `MotionCommand` | Command term that manages motion sampling, metrics calculation, and reference frame updates [src/mjlab/tasks/tracking/mdp/commands.py:63-68](). |
| `MotionCommandCfg` | Configuration for the motion command, including motion file path and body names [src/mjlab/tasks/tracking/mdp/commands.py:140-159](). |
| `csv_to_npz.py` | Script to process raw CSV motion data into the optimized NPZ format [src/mjlab/scripts/csv_to_npz.py:1-21](). |
| `MotionTrackingOnPolicyRunner` | Specialized runner for tracking tasks that handles motion artifact logging to W&B [src/mjlab/tasks/tracking/rl.py:1-15](). |

**Sources:** [src/mjlab/tasks/tracking/mdp/commands.py:36-83](), [src/mjlab/scripts/csv_to_npz.py:1-21](), [src/mjlab/tasks/tracking/rl.py:1-15]()

---

## Motion Data Preparation

### CSV to NPZ Conversion
Raw motion capture data is typically provided in CSV format and must be converted to the NPZ format expected by `MotionLoader`.

```bash
MUJOCO_GL=egl uv run src/mjlab/scripts/csv_to_npz.py \
  --input-file /path/to/motion.csv \
  --output-name motion_name \
  --input-fps 30 \
  --output-fps 50 \
  --render  # Optional: generates preview video
```

The conversion script `csv_to_npz.py` performs several critical steps:
1. **Interpolation**: Resamples motion from input FPS to target simulation FPS using linear interpolation for positions and SLERP for rotations [src/mjlab/scripts/csv_to_npz.py:69-90]().
2. **Velocity Computation**: Derives linear and angular velocities from the interpolated pose sequences [src/mjlab/scripts/csv_to_npz.py:124-133]().
3. **Validation**: Runs the motion through a simulation to verify physical feasibility and generates a video using `OffscreenRenderer` [src/mjlab/scripts/csv_to_npz.py:183-217]().

**Sources:** [src/mjlab/scripts/csv_to_npz.py:69-133](), [src/mjlab/scripts/csv_to_npz.py:183-217]()

---

## Motion Command Configuration

The `MotionCommand` manages the reference state for the environment. It tracks the current `time_steps` for each environment and provides the corresponding reference data [src/mjlab/tasks/tracking/mdp/commands.py:84-91]().

### Configuration Structure
In the environment configuration (e.g., `unitree_g1_flat_tracking_env_cfg`), the `MotionCommandCfg` defines which bodies are tracked and which body acts as the anchor (usually the torso) [src/mjlab/tasks/tracking/tracking_env_cfg.py:139-159]().

```python
commands: dict[str, CommandTermCfg] = {
    "motion": MotionCommandCfg(
        entity_name="robot",
        anchor_body_name="torso_link",
        body_names=("pelvis", "left_knee_link", "right_knee_link", "torso_link", ...),
        motion_file="path/to/motion.npz",
        resampling_time_range=(1.0e9, 1.0e9), # Effectively infinite
    )
}
```

### Data Flow and Entity Mapping
The `MotionCommand` maps body names from the configuration to indices within the robot `Entity` using `find_bodies` [src/mjlab/tasks/tracking/mdp/commands.py:70-79]().

```mermaid
graph TD
    subgraph "MotionCommand_Initialization"
        Cfg["MotionCommandCfg"]
        Robot["Robot_Entity"]
        ML["MotionLoader"]
        
        Cfg -->|entity_name| Robot
        Cfg -->|body_names| Robot
        Robot -->|"find_bodies()"| BIdx["body_indexes"]
        ML -->|"np.load(motion_file)"| MData["Motion_Data_Tensors"]
        
        BIdx --> MComm["MotionCommand_Instance"]
        MData --> MComm
    end

    subgraph "Runtime_Loop"
        TS["time_steps"]
        MComm -->|"Index with time_steps"| MData
        MData -->|"joint_pos / joint_vel"| Obs["ObservationManager"]
        Robot -->|"robot.data.joint_pos"| Obs
        Obs -->|Error| Rew["RewardManager"]
    end
```
**Diagram: Motion Command Entity Mapping and Data Flow**

**Sources:** [src/mjlab/tasks/tracking/mdp/commands.py:70-83](), [src/mjlab/tasks/tracking/tracking_env_cfg.py:139-159]()

---

## Tracking Rewards and Observations

Tracking tasks rely on minimizing the exponential error between the robot's current state and the reference motion state.

### Reward Terms
Standard tracking rewards include:
*   **Root Position/Orientation**: Errors between the robot anchor and reference anchor in the global frame [src/mjlab/tasks/tracking/tracking_env_cfg.py:210-219]().
*   **Body Position/Orientation**: Errors for all tracked bodies relative to the anchor [src/mjlab/tasks/tracking/tracking_env_cfg.py:220-229]().
*   **Joint State**: Errors in joint positions and velocities [src/mjlab/tasks/tracking/tracking_env_cfg.py:240-249]().

### Observation Groups
Observations typically include:
*   **Reference Commands**: Current joint positions/velocities from the motion file [src/mjlab/tasks/tracking/tracking_env_cfg.py:48-50]().
*   **Relative Anchor State**: Reference anchor position and orientation relative to the robot's current base frame [src/mjlab/tasks/tracking/tracking_env_cfg.py:51-60]().

**Sources:** [src/mjlab/tasks/tracking/tracking_env_cfg.py:48-107](), [src/mjlab/tasks/tracking/tracking_env_cfg.py:210-249]()

---

## Evaluation and Metrics

### Policy Evaluation
The `evaluate.py` script provides a rigorous way to measure tracking performance. It computes several key metrics over a set number of episodes [src/mjlab/tasks/tracking/scripts/evaluate.py:50-108]():

*   **MPKPE**: Mean Per-Joint Position Error [src/mjlab/tasks/tracking/scripts/evaluate.py:25]().
*   **R-MPKPE**: Root-relative MPKPE [src/mjlab/tasks/tracking/scripts/evaluate.py:26]().
*   **EE Error**: End-effector position and orientation error [src/mjlab/tasks/tracking/scripts/evaluate.py:22-23]().
*   **Success Rate**: Percentage of episodes that reach the end of the motion without triggering termination [src/mjlab/tasks/tracking/scripts/evaluate.py:185]().

### Evaluation Data Flow
The evaluation script interfaces with W&B to download the specific motion artifact and checkpoint used during training [src/mjlab/tasks/tracking/scripts/evaluate.py:63-70]().

```mermaid
sequenceDiagram
    participant CLI as "evaluate.py"
    participant WB as "W&B API"
    participant Env as "ManagerBasedRlEnv"
    participant Cmd as "MotionCommand"

    CLI->>WB: "run.used_artifacts()"
    WB-->>CLI: Download "motion.npz"
    CLI->>Env: "ManagerBasedRlEnv(cfg)"
    Env->>Cmd: "MotionLoader(motion_file)"
    loop Every Step
        CLI->>Env: "env.step(actions)"
        Env->>Cmd: "command.body_pos_w"
        CLI->>CLI: "compute_mpkpe(ref, robot)"
    end
    CLI->>CLI: "json.dump(metrics)"
```
**Diagram: Evaluation Script Data Flow**

### Visualization
*   **Viser Playback**: `MotionCommand` visualizes a "ghost" robot representing the reference pose [src/mjlab/tasks/tracking/mdp/commands.py:122-123]().
*   **Demo Mode**: `demo.py` script downloads a pretrained cartwheel policy and launches `viser` [src/mjlab/scripts/demo.py:14-37]().
*   **Play Script**: `play.py` allows disabling terminations (`--no-terminations`) to observe long-term tracking behavior [src/mjlab/scripts/play.py:71-74]().

**Sources:** [src/mjlab/tasks/tracking/scripts/evaluate.py:50-190](), [src/mjlab/scripts/demo.py:14-37](), [src/mjlab/scripts/play.py:71-74](), [src/mjlab/tasks/tracking/mdp/commands.py:122-123]()

---

# Page: Manipulation Tasks

# Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py](src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py)
- [src/mjlab/sensor/camera_sensor.py](src/mjlab/sensor/camera_sensor.py)
- [src/mjlab/sensor/sensor_context.py](src/mjlab/sensor/sensor_context.py)
- [src/mjlab/tasks/manipulation/config/yam/__init__.py](src/mjlab/tasks/manipulation/config/yam/__init__.py)
- [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py](src/mjlab/tasks/manipulation/config/yam/env_cfgs.py)
- [src/mjlab/tasks/manipulation/config/yam/rl_cfg.py](src/mjlab/tasks/manipulation/config/yam/rl_cfg.py)
- [src/mjlab/tasks/manipulation/mdp/commands.py](src/mjlab/tasks/manipulation/mdp/commands.py)
- [src/mjlab/tasks/manipulation/mdp/observations.py](src/mjlab/tasks/manipulation/mdp/observations.py)
- [src/mjlab/tasks/manipulation/mdp/rewards.py](src/mjlab/tasks/manipulation/mdp/rewards.py)
- [src/mjlab/tasks/manipulation/rl/__init__.py](src/mjlab/tasks/manipulation/rl/__init__.py)
- [src/mjlab/tasks/manipulation/rl/runner.py](src/mjlab/tasks/manipulation/rl/runner.py)
- [src/mjlab/utils/actuator.py](src/mjlab/utils/actuator.py)
- [src/mjlab/viewer/viser/camera_viewer.py](src/mjlab/viewer/viser/camera_viewer.py)
- [tests/test_camera_sensor.py](tests/test_camera_sensor.py)
- [tests/test_manipulation_observations.py](tests/test_manipulation_observations.py)

</details>



Manipulation tasks in `mjlab` focus on interaction between robotic end-effectors and objects. The primary reference implementation is the **Lift-Cube** task using the **YAM** (Yet Another Manipulator) robot. These tasks demonstrate complex MDP configurations including multi-modal observations (proprioception + vision), staged rewards, and specialized gripper control.

## Task Configuration

Manipulation tasks are defined using the `ManagerBasedRlEnvCfg` pattern. The `yam_lift_cube_env_cfg` function serves as the entry point for configuring the robot, the object to be manipulated, and the associated managers [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:45-90]().

### Scene Composition
The scene typically consists of the articulated robot and one or more floating objects (cubes).
- **Robot**: Configured via `get_yam_robot_cfg()`, which includes the robot asset, PD actuators, and collision settings [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:51-51]().
- **Object**: Cubes are generated dynamically using `get_cube_spec`, allowing for randomization of size, mass, and appearance [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:27-42]().

### Command System: LiftingCommand
The task uses a `LiftingCommand` (or `MultiCubeLiftingCommand`) to define the goal. The command generates a target 3D position in the world frame that the cube must reach [src/mjlab/tasks/manipulation/mdp/commands.py:21-35]().

- **Target Sampling**: Goals are sampled within a workspace volume above the table.
- **Difficulty Levels**: Supports "fixed" (constant height) or "dynamic" (moving target) modes [src/mjlab/tasks/manipulation/mdp/commands.py:65-76]().
- **Success Metrics**: Success is latched in `episode_success` once the object comes within `success_threshold` of the target [src/mjlab/tasks/manipulation/mdp/commands.py:46-47]().

**Task Entity Mapping**
The following table bridges the high-level task concepts to their specific code implementations.

| Concept | Code Entity | File |
| :--- | :--- | :--- |
| Robot Configuration | `get_yam_robot_cfg` | [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:205]() |
| Cube Generation | `get_cube_spec` | [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:27]() |
| Goal Command | `LiftingCommand` | [src/mjlab/tasks/manipulation/mdp/commands.py:21]() |
| Multi-Cube Logic | `MultiCubeLiftingCommand` | [src/mjlab/tasks/manipulation/mdp/commands.py:118]() |
| Staged Reward | `staged_position_reward` | [src/mjlab/tasks/manipulation/mdp/rewards.py:20]() |

Sources: [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:45-90](), [src/mjlab/tasks/manipulation/mdp/commands.py:21-116](), [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:205-211]()

## Gripper Control and Constraints

The YAM robot utilizes a gripper mechanism where the `left_finger` is the primary actuated joint and the `right_finger` is coupled via MuJoCo equality constraints [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:122-129]().

### Action Space
Actions are joint position targets. For the YAM robot, the action scale is defined by `YAM_ACTION_SCALE` [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:57-57](). This scale is derived from motor effort limits and stiffness to ensure normalized network outputs correspond to valid physical commands [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:214-223]().

### Contact and Friction
To ensure robust grasping, fingertip friction parameters are applied to specific collision geoms [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:151-167]().
- **Collision Sensing**: A `ContactSensor` named `ee_ground_collision` is configured to detect and penalize "illegal" contacts between the end-effector (specifically `link_6`) and the floor [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:72-76]().
- **Fingertip Geoms**: The system targets specific fingertip geoms `[lr]f_down(6|7|8|9|10|11)_collision` for friction randomization and contact logic [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:64-69]().

Sources: [src/mjlab/asset_zoo/robots/i2rt_yam/yam_constants.py:122-223](), [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:55-76]()

## Camera Observations

Manipulation tasks often require vision. `mjlab` provides a high-performance GPU-accelerated rendering pipeline via `mujoco_warp`.

### Configuration
Cameras are defined in the `SceneCfg` using `CameraSensorCfg`. They can be attached to the worldbody or a specific robot link (e.g., `robot/camera_d405`) [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:99-121]().

### Observation Processing
The `ObservationManager` uses specialized functions in `manipulation_mdp` to process raw camera data into tensors:
- **RGB**: Permuted to `(B, C, H, W)` and normalized to `[0, 1]` [src/mjlab/tasks/manipulation/mdp/observations.py:95-101]().
- **Depth**: Clipped to a `cutoff_distance` and normalized [src/mjlab/tasks/manipulation/mdp/observations.py:104-116]().
- **Segmentation**: Provides per-pixel object IDs and types, used for goal-conditioning in multi-object tasks [src/mjlab/tasks/manipulation/mdp/observations.py:119-128]().

**Vision Data Flow**
This diagram shows how camera data flows from MuJoCo to the RL Policy.

```mermaid
graph TD
    subgraph "Simulation_Space"
        ["A: MuJoCo Scene (MjModel)"] --> ["B: mjwarp.RenderContext"]
        ["B: mjwarp.RenderContext"] --> ["C: SensorContext (GPU VRAM)"]
    end

    subgraph "Code_Entity_Space"
        ["C: SensorContext (GPU VRAM)"] -- "get_rgb / get_depth" --> ["D: CameraSensor.data (CameraSensorData)"]
        ["D: CameraSensor.data (CameraSensorData)"] --> ["E: manipulation_mdp.camera_rgb / camera_depth"]
        ["E: manipulation_mdp.camera_rgb / camera_depth"] --> ["F: ObservationManager"]
        ["F: ObservationManager"] --> ["G: RslRlVecEnvWrapper"]
    end

    subgraph "Policy_Space"
        ["G: RslRlVecEnvWrapper"] --> ["H: SpatialSoftmaxCNNModel (Actor/Critic)"]
    end
```

Sources: [src/mjlab/sensor/camera_sensor.py:25-95](), [src/mjlab/sensor/sensor_context.py:123-202](), [src/mjlab/tasks/manipulation/mdp/observations.py:95-128]()

## Multi-Cube and Segmentation

In multi-cube tasks, the agent must identify a specific "target" cube among distractors.

1.  **Target Selection**: The `MultiCubeLiftingCommand` selects one cube as the target for the current episode via `target_selection` [src/mjlab/tasks/manipulation/mdp/commands.py:191-193]().
2.  **Segmentation Mask**: The observation function `camera_target_cube_mask` filters the `segmentation` buffer to produce a binary mask of the target object based on its `target_geom_ids` [src/mjlab/tasks/manipulation/mdp/observations.py:130-154]().
3.  **Goal Conditioning**: This mask is concatenated with the visual input, allowing the CNN to attend to the correct object.

### Training with Vision
Vision-based tasks use the `SpatialSoftmaxCNNModel`. The configuration specifies `obs_groups` to map different observation streams (e.g., "actor" proprioception and "camera" pixels) to the model inputs [src/mjlab/tasks/manipulation/config/yam/rl_cfg.py:59-104]().

**Multi-Cube Logic Mapping**

| Logic Step | Implementation Entity | File |
| :--- | :--- | :--- |
| Random Target Selection | `MultiCubeLiftingCommand._resample_command` | [src/mjlab/tasks/manipulation/mdp/commands.py:187]() |
| Target Identification | `MultiCubeLiftingCommand.target_geom_ids` | [src/mjlab/tasks/manipulation/mdp/commands.py:162]() |
| Visual Masking | `manipulation_mdp.camera_target_cube_mask` | [src/mjlab/tasks/manipulation/mdp/observations.py:130]() |
| Multi-Cube Reward | `multi_cube_staged_position_reward` | [src/mjlab/tasks/manipulation/mdp/rewards.py:59]() |

Sources: [src/mjlab/tasks/manipulation/config/yam/env_cfgs.py:175-230](), [src/mjlab/tasks/manipulation/mdp/commands.py:118-200](), [src/mjlab/tasks/manipulation/mdp/observations.py:130-154]()

---

# Page: Evaluation and Playback

# Evaluation and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/tracking/mdp/__init__.py](src/mjlab/tasks/tracking/mdp/__init__.py)
- [src/mjlab/tasks/tracking/mdp/metrics.py](src/mjlab/tasks/tracking/mdp/metrics.py)
- [src/mjlab/tasks/tracking/scripts/evaluate.py](src/mjlab/tasks/tracking/scripts/evaluate.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
- [src/mjlab/viewer/native/visualizer.py](src/mjlab/viewer/native/visualizer.py)
- [src/mjlab/viewer/viser/__init__.py](src/mjlab/viewer/viser/__init__.py)
- [src/mjlab/viewer/viser/overlays.py](src/mjlab/viewer/viser/overlays.py)
- [src/mjlab/viewer/viser/scene.py](src/mjlab/viewer/viser/scene.py)
- [src/mjlab/viewer/viser/term_plotter.py](src/mjlab/viewer/viser/term_plotter.py)
- [src/mjlab/viewer/viser/viewer.py](src/mjlab/viewer/viser/viewer.py)
- [tests/test_tracking_metrics.py](tests/test_tracking_metrics.py)
- [tests/test_viser_conversions.py](tests/test_viser_conversions.py)
- [tests/test_viser_update_policy.py](tests/test_viser_update_policy.py)

</details>



This page covers how to evaluate trained policies and replay them with visualization. It explains the `play` command, checkpoint loading mechanisms from W&B, dummy agent modes, and interactive controls for observing agent behavior.

## Purpose and Scope

The evaluation and playback system allows you to:
- Load and execute trained policies in simulation using `MjlabOnPolicyRunner` [src/mjlab/scripts/play.py:15]().
- Visualize agent behavior with interactive 3D viewers (Native MuJoCo or Viser) [src/mjlab/scripts/play.py:22](), [src/mjlab/scripts/play.py:49]().
- Record videos of policy execution via `VideoRecorder` [src/mjlab/scripts/play.py:21](), [src/mjlab/scripts/play.py:175-181]().
- Test environments with dummy agents returning zero or random actions [src/mjlab/scripts/play.py:35](), [src/mjlab/scripts/play.py:184-194]().
- Monitor per-term reward and metric values during playback using `ViserTermPlotter` [src/mjlab/viewer/viser/term_plotter.py:43-53]().
- Debug agent behavior with visualization tools like arrows and ghost meshes via the `DebugVisualizer` protocol [src/mjlab/viewer/debug_visualizer.py:15-20]().

**Sources:** [src/mjlab/scripts/play.py:1-214](), [src/mjlab/viewer/viser/viewer.py:64-215]()

## Play Command Overview

The `play` command is the entry point for evaluation. It uses `tyro` to parse `PlayConfig` [src/mjlab/scripts/play.py:34-53]() and coordinates configuration loading, environment creation, and policy loading.

### Playback Data Flow

The following diagram illustrates the relationship between the CLI, configuration loading, and the instantiation of the environment and runner.

**Playback Initialization Flow**
```mermaid
graph TD
    subgraph "CLI Entry"
        A["run_play(task_id, cfg: PlayConfig)"]
    end

    subgraph "Config Loading"
        B["load_env_cfg(task_id, play=True)"]
        C["load_rl_cfg(task_id)"]
    end

    subgraph "Environment Setup"
        D["ManagerBasedRlEnv(env_cfg)"]
        E["RslRlVecEnvWrapper(env)"]
        F["VideoRecorder(env)"]
    end

    subgraph "Policy Setup"
        G{"cfg.agent"}
        H["PolicyZero"]
        I["PolicyRandom"]
        J["MjlabOnPolicyRunner"]
    end

    A --> B
    A --> C
    B --> D
    D --> E
    E --> F
    A --> G
    G -->|"zero"| H
    G -->|"random"| I
    G -->|"trained"| J
    J --> K["runner.load(checkpoint)"]
    K --> L["runner.get_inference_policy()"]
```

**Sources:** [src/mjlab/scripts/play.py:59-170](), [src/mjlab/tasks/registry.py:17]()

## Checkpoint Loading

`mjlab` supports loading checkpoints directly from Weights & Biases (W&B) or local files.

### WandB Integration
If `wandb_run_path` is provided, the script uses `get_wandb_checkpoint_path` to resolve and download the model [src/mjlab/scripts/play.py:146-155](). It automatically selects the latest `model_*.pt` file unless a specific `wandb_checkpoint_name` is requested [src/mjlab/utils/os.py:63-104]().

### Local Files
If `checkpoint_file` is provided, the script loads the specific `.pt` file directly from the filesystem [src/mjlab/scripts/play.py:136-141]().

### Checkpoint Manager
The `ViserPlayViewer` includes a `CheckpointManager` that holds discovery and loading callbacks, allowing the viewer to potentially switch models interactively [src/mjlab/viewer/viser/viewer.py:39-48]().

**Sources:** [src/mjlab/scripts/play.py:134-157](), [src/mjlab/utils/os.py:63-104](), [src/mjlab/viewer/viser/viewer.py:39-48]()

## Dummy Agents

For testing environment logic or visualization without a trained model, the script provides dummy policies:

*   **`PolicyZero`**: Returns a tensor of zeros matching the action space shape [src/mjlab/scripts/play.py:188-190]().
*   **`PolicyRandom`**: Samples actions uniformly from `-1.0` to `1.0` [src/mjlab/scripts/play.py:192-194]().

These are triggered by setting `--agent zero` or `--agent random` in the CLI [src/mjlab/scripts/play.py:35]().

**Sources:** [src/mjlab/scripts/play.py:184-194]()

## Viser Interactive Viewer

The `ViserPlayViewer` provides a web-based interface for interactive playback [src/mjlab/viewer/viser/viewer.py:64](). It leverages `MjlabViserScene` for 3D rendering and several "Overlay" managers for GUI organization.

### Viewer Entity Association
This diagram maps viewer components to their implementation classes and roles.

**Viewer System Architecture**
```mermaid
graph BT
    subgraph "UI & Controls"
        V["ViserPlayViewer"]
        TM["ViserTermOverlays"]
        CO["ViserCameraOverlays"]
        DO["ViserDebugOverlays"]
    end

    subgraph "3D Rendering"
        S["MjlabViserScene"]
        DV["DebugVisualizer (Protocol)"]
        MS["ViserMujocoScene (Base)"]
    end

    subgraph "Data Sources"
        SIM["Simulation"]
        ENV["ManagerBasedRlEnv"]
    end

    V --> TM
    V --> CO
    V --> DO
    V --> S
    S --"implements"--> DV
    S --"extends"--> MS
    S --"reads"--> SIM
    TM --"reads managers from"--> ENV
```

### Key Features
*   **Simulation Controls**: Play/Pause, Single-step, Reset, and Speed adjustment (Slower/1x/Faster) [src/mjlab/viewer/viser/viewer.py:125-167]().
*   **Command GUI**: If the environment has active `CommandManager` terms, they can inject custom sliders or buttons into the "Commands" folder [src/mjlab/viewer/viser/viewer.py:170-178]().
*   **Term Plotting**: `ViserTermPlotter` creates live uPlot charts for rewards and metrics [src/mjlab/viewer/viser/term_plotter.py:43-53](). It supports filtering terms and bulk selection [src/mjlab/viewer/viser/term_plotter.py:92-143]().
*   **Debug Visualizer**: The `MjlabViserScene` implements the `DebugVisualizer` protocol, allowing the environment to draw arrows, spheres, and coordinate frames using batched mesh handles [src/mjlab/viewer/viser/scene.py:218-224](), [src/mjlab/viewer/debug_visualizer.py:15-20]().
*   **Camera Overlays**: Real-time streaming of `CameraSensor` data into the web UI via `ViserCameraOverlays` [src/mjlab/viewer/viser/viewer.py:195-198]().

**Sources:** [src/mjlab/viewer/viser/viewer.py:64-215](), [src/mjlab/viewer/viser/scene.py:218-224](), [src/mjlab/viewer/viser/term_plotter.py:43-143](), [src/mjlab/viewer/viser/overlays.py:132-176]()

## Evaluation Metrics

For tracking tasks, a specialized `evaluate.py` script is provided to compute performance metrics over multiple episodes [src/mjlab/tasks/tracking/scripts/evaluate.py:1-49]().

### Computed Metrics
*   **MPKPE**: Mean Per-Joint Keypoint Position Error [src/mjlab/tasks/tracking/scripts/evaluate.py:186]().
*   **Root-Relative MPKPE**: MPKPE calculated in the robot's local frame [src/mjlab/tasks/tracking/scripts/evaluate.py:187]().
*   **EE Pos/Ori Error**: Position and orientation errors for end-effectors [src/mjlab/tasks/tracking/scripts/evaluate.py:189-190]().
*   **Success Rate**: Percentage of episodes that reached the target duration without termination [src/mjlab/tasks/tracking/scripts/evaluate.py:185]().

**Sources:** [src/mjlab/tasks/tracking/scripts/evaluate.py:107-191](), [src/mjlab/tasks/tracking/mdp/metrics.py:1-100]()

## Visualization Implementation Detail

### Batched Mesh Rendering
`MjlabViserScene` optimizes visualization by grouping geometries. It uses `_BatchedPrimitive` to manage single mesh handles for multiple instances (e.g., arrows or spheres), updating only the `batched_positions`, `batched_wxyzs`, `batched_scales`, and `batched_colors` arrays to maintain high performance [src/mjlab/viewer/viser/scene.py:88-138]().

### Coordinate Frames
The `add_frame` method creates a 3D coordinate axis visualization using three arrows [src/mjlab/viewer/debug_visualizer.py:97-106](). The implementation in `MjlabViserScene` (via `ViserMujocoScene`) calculates necessary quaternions to rotate default primitives to the target orientation [src/mjlab/viewer/viser/scene.py:55-71]().

### Performance Considerations
The `MjlabViserScene` includes logic for "per-world-mesh groups" when `expanded_fields` contains geometry or appearance fields, allowing efficient rendering of large-scale environments where geometry properties might be randomized per-instance [src/mjlab/viewer/viser/scene.py:239-242]().

**Sources:** [src/mjlab/viewer/viser/scene.py:55-138](), [src/mjlab/viewer/debug_visualizer.py:97-123](), [src/mjlab/viewer/viser/scene.py:235-242]()

---

# Page: Working with Terrains

# Working with Terrains

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/curriculum.rst](docs/source/curriculum.rst)
- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/envs/mdp/__init__.py](src/mjlab/envs/mdp/__init__.py)
- [src/mjlab/envs/mdp/curriculums.py](src/mjlab/envs/mdp/curriculums.py)
- [src/mjlab/envs/mdp/metrics.py](src/mjlab/envs/mdp/metrics.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/tasks/manipulation/mdp/__init__.py](src/mjlab/tasks/manipulation/mdp/__init__.py)
- [src/mjlab/tasks/velocity/mdp/curriculums.py](src/mjlab/tasks/velocity/mdp/curriculums.py)
- [src/mjlab/tasks/velocity/mdp/terrain_utils.py](src/mjlab/tasks/velocity/mdp/terrain_utils.py)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/heightfield_terrains.py](src/mjlab/terrains/heightfield_terrains.py)
- [src/mjlab/terrains/primitive_terrains.py](src/mjlab/terrains/primitive_terrains.py)
- [src/mjlab/terrains/terrain_generator.py](src/mjlab/terrains/terrain_generator.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [tests/test_envs_curriculums.py](tests/test_envs_curriculums.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)
- [tests/test_terrain_utils.py](tests/test_terrain_utils.py)
- [tests/test_terrains.py](tests/test_terrains.py)
- [tests/test_velocity_rewards.py](tests/test_velocity_rewards.py)

</details>



This guide covers configuring terrain generation, flat patch sampling for precise spawn locations, and curriculum-based difficulty progression. Terrains provide diverse ground surfaces for robot locomotion tasks and enable advanced training through procedural generation.

For architectural details, see [Terrain System](#3.9). For integrating terrains into tasks, see [Creating Custom Tasks](#4.3).

---

## Overview

The terrain system provides two modes:

1. **Flat Plane**: Simple ground plane for basic locomotion.
2. **Procedural Generator**: Grid of sub-terrains with configurable difficulty and spawn points.

Terrains are managed by the `TerrainEntity` class [src/mjlab/terrains/terrain_entity.py:45-45](). The generator creates a grid of sub-terrain patches (rows × columns), where rows represent difficulty levels and columns represent terrain type variations [src/mjlab/terrains/terrain_generator.py:129-147]().

```mermaid
graph TB
    subgraph "Configuration Space"
        TCfg["TerrainEntityCfg<br/>terrain_type, num_envs"]
        GenCfg["TerrainGeneratorCfg<br/>size, num_rows, num_cols<br/>sub_terrains dict"]
        SubCfg["SubTerrainCfg<br/>HfRandomUniformTerrainCfg<br/>BoxPyramidStairsTerrainCfg<br/>..."]
    end
    
    subgraph "Code Entity Space"
        TGen["TerrainGenerator<br/>compile(spec)"]
        TEnt["TerrainEntity<br/>env_origins<br/>flat_patches"]
        Grid["Sub-terrain Grid<br/>(num_rows, num_cols)<br/>terrain_origins"]
    end
    
    subgraph "Scene Integration"
        Scene["Scene<br/>entities + terrain"]
    end
    
    TCfg --> TEnt
    GenCfg --> TGen
    SubCfg --> GenCfg
    TGen --> TEnt
    TEnt --> Scene
    Grid --> TEnt
```

**Sources:** [src/mjlab/terrains/terrain_entity.py:46-46](), [src/mjlab/terrains/terrain_generator.py:88-126](), [src/mjlab/terrains/terrain_generator.py:129-147]()

---

## Available Terrain Types

### Heightfield Terrains

Heightfield terrains use MuJoCo's `mjGEOM_HFIELD` with procedurally generated elevation data [src/mjlab/terrains/heightfield_terrains.py:1-24](). They support height-based coloring to help visualize elevation consistently across patches [src/mjlab/terrains/heightfield_terrains.py:32-37]().

#### HfPyramidSlopedTerrainCfg
Creates a pyramid-shaped slope with a flat platform at the center. Difficulty interpolates the slope gradient [src/mjlab/terrains/heightfield_terrains.py:216-235]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `slope_range` | `tuple[float, float]` | Min and max slope (rise/run), interpolated by difficulty |
| `platform_width` | `float` | Size of flat center platform (meters) |
| `inverted` | `bool` | If True, the pyramid is inverted (platform at bottom) |
| `horizontal_scale` | `float` | Heightfield grid resolution (meters/cell) |

**Sources:** [src/mjlab/terrains/heightfield_terrains.py:216-232]()

#### HfRandomUniformTerrainCfg
Generates random rough terrain by sampling heights and interpolating to the target resolution [src/mjlab/terrains/heightfield_terrains.py:11-12]().

#### HfPerlinNoiseTerrainCfg
Generates fractal Perlin noise for natural-looking rolling hills or rough ground using a multi-octave implementation [src/mjlab/terrains/heightfield_terrains.py:127-189]().

### Primitive Box Terrains

Box terrains use `mjGEOM_BOX` primitives, resulting in fewer collision geometries than heightfields [src/mjlab/terrains/primitive_terrains.py:1-9]().

#### BoxPyramidStairsTerrainCfg
Staircase ascending toward a center platform. Steps form a pyramid pattern [src/mjlab/terrains/primitive_terrains.py:55-72]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `step_height_range` | `tuple[float, float]` | Min and max step height (meters) |
| `step_width` | `float` | Depth (run) of each step (meters) |
| `platform_width` | `float` | Side length of the flat square top platform (meters) |

**Sources:** [src/mjlab/terrains/primitive_terrains.py:55-68]()

---

## Flat Patch Sampling

Flat patch sampling automatically finds flat regions on heightfield terrains where robots can safely spawn. This prevents robots from starting in unstable configurations on steep slopes [src/mjlab/terrains/terrain_generator.py:17-36]().

### FlatPatchSamplingCfg

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_patches` | `int` | `10` | Number of flat patches to sample per sub-terrain |
| `patch_radius` | `float` | `0.5` | Radius of circular footprint used to test flatness |
| `max_height_diff` | `float` | `0.05` | Maximum allowed height variation within the footprint |
| `grid_resolution` | `float \| None` | `None` | Resolution for detection grid; defaults to terrain scale |

**Sources:** [src/mjlab/terrains/terrain_generator.py:17-36]()

### Algorithm Implementation
The sampling logic identifies valid patches by analyzing the height variation across a local footprint [src/mjlab/terrains/heightfield_terrains.py:191-213]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        Rough["Rough Terrain"]
        Flat["Safe Spawn Area"]
    end
    
    subgraph "Code Entity Space"
        HF["Heightfield Array<br/>physical_heights"]
        Util["find_flat_patches_from_heightfield()<br/>src/mjlab/terrains/utils.py"]
        FPCfg["FlatPatchSamplingCfg"]
        Result["flat_patches dict<br/>(N, 3) arrays"]
    end
    
    Rough --> HF
    HF --> Util
    FPCfg --> Util
    Util --> Result
    Result --> Flat
```

**Sources:** [src/mjlab/terrains/heightfield_terrains.py:191-213](), [src/mjlab/terrains/terrain_generator.py:17-36]()

---

## Curriculum-Based Difficulty

Curriculum learning adjusts environment difficulty during training by moving robots between terrain rows based on performance [docs/source/curriculum.rst:157-173]().

### Terrain Level Management
The `TerrainEntity` manages the mapping of environments to the grid.

- **Success**: If a robot travels far enough (distance > half terrain size), it moves up a level (`move_up`) [src/mjlab/tasks/velocity/mdp/curriculums.py:42-49]().
- **Failure**: If a robot fails to cover distance (distance < 50% of expected velocity distance), it moves down a level (`move_down`) [src/mjlab/tasks/velocity/mdp/curriculums.py:52-55]().

### The `terrain_levels_vel` Function
This function implements the logic to update `env_origins` by promoting or demoting environments in the grid [src/mjlab/tasks/velocity/mdp/curriculums.py:25-58]().

```python
def terrain_levels_vel(env, env_ids, command_name, asset_cfg):
    # Compute the distance the robot walked.
    distance = torch.norm(asset.data.root_link_pos_w[env_ids, :2] - env.scene.env_origins[env_ids, :2], dim=1)

    # Robots that walked far enough progress to harder terrains.
    move_up = distance > terrain_generator.size[0] / 2

    # Robots that walked less than half of their required distance go to simpler terrains.
    move_down = (distance < torch.norm(command[env_ids, :2], dim=1) * env.max_episode_length_s * 0.5)
    move_down *= ~move_up

    # Update terrain levels.
    terrain.update_env_origins(env_ids, move_up, move_down)
```

**Sources:** [src/mjlab/tasks/velocity/mdp/curriculums.py:25-58]()

---

## Proportional Spawning

When `curriculum=True`, the `proportion` field in `SubTerrainCfg` controls the distribution of robots across terrain types (columns), while difficulty increases along rows [src/mjlab/terrains/terrain_generator.py:92-102]().

- **Distribution**: The system ensures robots are distributed across columns based on the relative weights [src/mjlab/terrains/terrain_generator.py:61-69]().
- **Curriculum Mode**: Each terrain type gets exactly one column. Proportions affect spawning density in that column [src/mjlab/terrains/terrain_generator.py:94-98]().
- **Random Mode**: If `curriculum=False`, proportions control the sampling probability for each patch in the grid [src/mjlab/terrains/terrain_generator.py:99-100]().

**Sources:** [src/mjlab/terrains/terrain_generator.py:61-70](), [src/mjlab/terrains/terrain_generator.py:92-102]()

---

## Reward and Termination Curriculums

Beyond terrain, `mjlab` supports scheduling changes to rewards and terminations based on training steps [src/mjlab/envs/mdp/curriculums.py:110-188]().

### `reward_curriculum`
Updates a reward term's `weight` or `params` (e.g., tracking tolerance) as `env.common_step_counter` reaches specified thresholds [src/mjlab/envs/mdp/curriculums.py:110-131](). This allows for ramping penalties or tightening precision requirements over the course of training [docs/source/curriculum.rst:70-92]().

### `termination_curriculum`
Updates termination parameters (e.g., tightening an energy limit) over time [src/mjlab/envs/mdp/curriculums.py:151-170](). This is useful for gradually enforcing stricter behavior constraints [docs/source/curriculum.rst:123-151]().

**Sources:** [src/mjlab/envs/mdp/curriculums.py:41-104](), [docs/source/curriculum.rst:61-151]()

---

## Code Reference Summary

| Component | File | Key Classes/Functions |
|-----------|------|----------------------|
| Terrain Entity | [src/mjlab/terrains/terrain_entity.py:45]() | `TerrainEntity` |
| Terrain Config | [src/mjlab/terrains/terrain_generator.py:88]() | `TerrainGeneratorCfg` |
| Generator | [src/mjlab/terrains/terrain_generator.py:128]() | `TerrainGenerator` |
| Level Logic | [src/mjlab/tasks/velocity/mdp/curriculums.py:25]() | `terrain_levels_vel` |
| Step Curriculum | [src/mjlab/envs/mdp/curriculums.py:110]() | `reward_curriculum` |
| Heightfield Logic | [src/mjlab/terrains/heightfield_terrains.py:233]() | `HfPyramidSlopedTerrainCfg.function` |

**Sources:** [src/mjlab/terrains/terrain_entity.py:45-53](), [src/mjlab/envs/mdp/curriculums.py:1-188](), [src/mjlab/terrains/terrain_generator.py:1-150]()

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actuators.rst](docs/source/actuators.rst)
- [docs/source/api/actuator.rst](docs/source/api/actuator.rst)
- [docs/source/migration_isaac_lab.rst](docs/source/migration_isaac_lab.rst)
- [docs/source/randomization.rst](docs/source/randomization.rst)
- [src/mjlab/envs/mdp/dr/__init__.py](src/mjlab/envs/mdp/dr/__init__.py)
- [src/mjlab/envs/mdp/dr/_core.py](src/mjlab/envs/mdp/dr/_core.py)
- [src/mjlab/envs/mdp/dr/_types.py](src/mjlab/envs/mdp/dr/_types.py)
- [src/mjlab/envs/mdp/dr/actuator.py](src/mjlab/envs/mdp/dr/actuator.py)
- [src/mjlab/envs/mdp/dr/body.py](src/mjlab/envs/mdp/dr/body.py)
- [src/mjlab/envs/mdp/dr/geom.py](src/mjlab/envs/mdp/dr/geom.py)
- [src/mjlab/envs/mdp/dr/material.py](src/mjlab/envs/mdp/dr/material.py)
- [src/mjlab/envs/mdp/dr/pair.py](src/mjlab/envs/mdp/dr/pair.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/viewer/model_sync.py](src/mjlab/viewer/model_sync.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_domain_randomization.py](tests/test_domain_randomization.py)
- [tests/test_events.py](tests/test_events.py)

</details>



## Purpose and Scope

This page documents mjlab's domain randomization (DR) system for improving sim-to-real transfer by varying simulation parameters across parallel environments. The system uses a GPU-accelerated engine to modify MuJoCo model fields, actuator properties, and initial states. By exposing policies to diverse physical conditions (e.g., varying friction, mass, or PD gains), the framework produces agents robust to modeling errors and real-world variation.

For information about event scheduling, see [Manager System](3.5). For terrain-specific randomization, see [Working with Terrains](4.7).

---

## System Architecture

Domain randomization in mjlab operates through the `EventManager`, which schedules typed functions from the `dr` module at `startup`, `reset`, `interval`, or `step` modes [src/mjlab/managers/event_manager.py:124-141](). The system leverages MuJoCo Warp's ability to expand model fields into per-environment arrays, allowing each parallel world to have unique physical properties.

**Architecture: Domain Randomization Flow**

```mermaid
graph TB
    subgraph "Configuration Space"
        EventCfg["EventTermCfg<br/>mode='reset'"]
        DRFunc["dr.geom_friction<br/>@requires_model_fields"]
    end

    subgraph "Manager Space"
        EventMgr["EventManager<br/>tracks domain_randomization_fields"]
        Expand["Simulation.expand_model_fields<br/>allocates per-env GPU memory"]
    end

    subgraph "Physics Space"
        WpModel["sim.model (Warp Model)<br/>expanded fields"]
        Recompute["sim.recompute_constants<br/>updates mass matrix/invweight"]
    end

    EventCfg --> EventMgr
    DRFunc --> EventMgr
    EventMgr -- "on init" --> Expand
    Expand --> WpModel
    EventMgr -- "on event" --> DRFunc
    DRFunc -- "write" --> WpModel
    WpModel --> Recompute

    style Expand stroke-dasharray: 5 5
    style Recompute stroke-dasharray: 5 5
```

Sources: [src/mjlab/managers/event_manager.py:70-97](), [src/mjlab/managers/event_manager.py:159](), [docs/source/randomization.rst:17-36]()

---

## Model Field Expansion and Recomputation

### Per-Environment Parameter Support
By default, MuJoCo Warp shares model parameters across all environments. To support DR, fields must be expanded into shape `(num_envs, ...)` [docs/source/randomization.rst:33-36](). The `EventManager` automatically identifies which fields to expand by inspecting the `model_fields` attribute on functions decorated with `@requires_model_fields` [src/mjlab/managers/event_manager.py:70-87]().

### Recomputation Levels
Modifying certain fields (like `body_mass` or `body_pos`) invalidates derived quantities such as the mass matrix or inverse inertia weights. The system uses `RecomputeLevel` to handle this [src/mjlab/managers/event_manager.py:25-51]():

| Level | MuJoCo Fields Modified | Derived Fields Updated |
|:---|:---|:---|
| `none` | `geom_friction`, `dof_damping` | None |
| `set_const_fixed` | `body_gravcomp` | `body_subtreemass` |
| `set_const_0` | `dof_armature`, `body_pos`, `qpos0` | `dof_invweight0`, `body_invweight0`, `tendon_length0` |
| `set_const` | `body_mass`, `body_ipos` | Full recompute (superset of all above) |

Sources: [src/mjlab/managers/event_manager.py:53-67](), [docs/source/randomization.rst:89-152]()

---

## Unified Field Randomization Engine

The `dr` module provides specialized functions for different MuJoCo components (Geom, Body, Joint, etc.), all powered by a private `_randomize_model_field` engine [src/mjlab/envs/mdp/dr/_core.py:48-63]().

### Operations and Accumulation Prevention
To prevent parameters from drifting or exploding over multiple resets, the engine uses cached default values from the compiled model via `_select_default_values` [src/mjlab/envs/mdp/dr/_core.py:110-113]().

| Operation | Implementation | Use Case |
|:---|:---|:---|
| `abs` | `field = sample` | Set absolute values directly [tests/test_domain_randomization.py:95-112]() |
| `scale` | `field = default * sample` | Percentage variation (e.g., ±20%) [tests/test_domain_randomization.py:114-135]() |
| `add` | `field = default + sample` | Additive offsets [tests/test_domain_randomization.py:137-158]() |

Sources: [tests/test_domain_randomization.py:163-190](), [src/mjlab/envs/mdp/dr/_core.py:136]()

### Distributions
Sampling is controlled via the `Distribution` class [src/mjlab/envs/mdp/dr/_types.py:15-18]():
* **Uniform**: Linear sampling between `[min, max]` [docs/source/randomization.rst:25-31]().
* **Log-Uniform**: Samples uniformly in log-space, useful for multiplicative scales [tests/test_domain_randomization.py:195-214]().
* **Gaussian**: Interprets ranges as `(mean, std)` [tests/test_domain_randomization.py:217-234]().

---

## Specialized Randomization Functions

### Actuator Randomization
The system provides high-level wrappers for complex actuator structures that abstract away the underlying MuJoCo field layout:
* **`dr.pd_gains`**: Randomizes PD stiffness and damping. It supports `BuiltinPositionActuator`, `XmlActuator`, `BuiltinDcMotorActuator`, and `IdealPdActuator` by correctly mapping samples to `actuator_gainprm`, `actuator_biasprm`, or internal class properties [src/mjlab/envs/mdp/dr/actuator.py:30-122]().
* **`dr.effort_limits`**: Randomizes `actuator_forcerange` or `jnt_actfrcrange` depending on the actuator transmission [src/mjlab/envs/mdp/dr/actuator.py:124-205]().

### Material and Visual Randomization
Visual properties can be randomized to improve robustness to lighting and texture changes:
* **`dr.mat_rgba`**: Randomizes material color, which acts as a multiplier if a texture is assigned [src/mjlab/envs/mdp/dr/material.py:20-42]().
* **`dr.mat_emission`**: Randomizes self-illumination for the MuJoCo Warp RGB renderer [src/mjlab/envs/mdp/dr/material.py:72-86]().

### Reset State Initialization (RSI)
RSI functions vary the starting state of the robot to improve coverage:
* **`reset_root_state_uniform`**: Randomizes position and orientation for floating-base or mocap entities [src/mjlab/envs/mdp/events.py:111-191]().
* **`reset_scene_to_default`**: Resets all entities to default poses, applying `env_origins` offset [src/mjlab/envs/mdp/events.py:71-109]().

---

## Configuration and Usage

Domain randomization is defined within the `EventManager` configuration using `EventTermCfg` [src/mjlab/managers/event_manager.py:101-141]().

**Entity Selection with `SceneEntityCfg`:**
Users can target specific components using regex or names. The `resolve` method ensures consistency between names and IDs [src/mjlab/managers/scene_entity_config.py:129-144]().

```python
# Example: Randomize foot friction only
foot_friction = EventTermCfg(
    mode="reset",
    func=dr.geom_friction,
    params={
        "asset_cfg": SceneEntityCfg("robot", geom_names=[".*_foot.*"]),
        "ranges": (0.3, 1.2),
        "operation": "abs",
    },
)
```

**Entity Mapping Diagram**

```mermaid
classDiagram
    class SceneEntityCfg {
        +str name
        +str joint_names
        +list joint_ids
        +resolve(scene)
    }
    class Entity {
        +EntityIndexing indexing
        +list actuators
    }
    class dr_core {
        +_randomize_model_field()
        +_get_entity_indices()
    }
    
    SceneEntityCfg --> Entity : "resolves against"
    dr_core --> SceneEntityCfg : "uses selection"
    dr_core --> Entity : "reads indexing"
```

Sources: [src/mjlab/managers/scene_entity_config.py:55-61](), [src/mjlab/envs/mdp/dr/_core.py:199-230](), [docs/source/randomization.rst:23-31]()

---

## Summary of Key DR Functions

| Function | MuJoCo Field | Entity Type | Source |
|:---|:---|:---|:---|
| `dr.geom_friction` | `geom_friction` | geom | [src/mjlab/envs/mdp/dr/geom.py:118]() |
| `dr.body_mass` | `body_mass` | body | [src/mjlab/envs/mdp/dr/body.py:113]() |
| `dr.joint_damping` | `dof_damping` | dof | [src/mjlab/envs/mdp/dr/joint.py:17]() |
| `dr.pd_gains` | `actuator_gainprm` | actuator | [src/mjlab/envs/mdp/dr/actuator.py:30]() |
| `dr.mat_rgba` | `mat_rgba` | material | [src/mjlab/envs/mdp/dr/material.py:20]() |

Sources: [src/mjlab/envs/mdp/dr/__init__.py:1-89](), [docs/source/randomization.rst:48-248]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_templates/versioning.html](docs/_templates/versioning.html)
- [docs/conf.py](docs/conf.py)
- [docs/source/_static/css/custom.css](docs/source/_static/css/custom.css)
- [docs/source/debugging/nan_guard.rst](docs/source/debugging/nan_guard.rst)
- [docs/source/faq.rst](docs/source/faq.rst)
- [src/mjlab/envs/mdp/terminations.py](src/mjlab/envs/mdp/terminations.py)
- [src/mjlab/scripts/nan_viz.py](src/mjlab/scripts/nan_viz.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/utils/nan_guard.py](src/mjlab/utils/nan_guard.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_nan_guard.py](tests/test_nan_guard.py)
- [tests/test_sim.py](tests/test_sim.py)

</details>



This page documents common issues encountered when using mjlab and their solutions. It covers runtime errors, configuration problems, performance issues, and environment setup challenges.

---

## NaN and Inf Value Handling

Numerical instability is common in high-speed physics simulations. mjlab provides tools to detect, debug, and recover from these events.

### NaN Guard System

The `Simulation` class includes a `NanGuard` that monitors the physics state (qpos, qvel, qacc) and provides detailed diagnostics when numerical issues occur.

**Configuration:**
[src/mjlab/sim/sim.py:177]() configures NaN detection via `NanGuardCfg` within `SimulationCfg`. The guard is initialized in [src/mjlab/sim/sim.py:217]() and monitors physics during the `step()` call [src/mjlab/sim/sim.py:326]().

**NaN Guard Logic:**
The `NanGuard` class [src/mjlab/utils/nan_guard.py:26-32]() maintains a rolling buffer of simulation states. When `detect_nans` [src/mjlab/utils/nan_guard.py:90-114]() returns true, the buffer is dumped to disk as an `.npz` file alongside the model as an `.mjb` file [src/mjlab/utils/nan_guard.py:135-186]().

**Using the NaN Visualization Tool:**
When NaN is detected, use the `viz-nan` script to replay the states leading up to the failure:
```bash
uv run viz-nan /tmp/mjlab/nan_dumps/nan_dump_TIMESTAMP.npz
```
This launches a `NanDumpViewer` [src/mjlab/scripts/nan_viz.py:24]() which uses `ViserMujocoScene` [src/mjlab/scripts/nan_viz.py:61]() with a slider to scrub through the captured history [src/mjlab/scripts/nan_viz.py:68-75]().

### Training Stability: NaN Termination

If NaNs are infrequent but disrupt training, you can add a termination term to reset only the affected environments.

[docs/source/faq.rst:110-124]() suggests adding `nan_detection` to your `TerminationManager`:
```python
from mjlab.envs.mdp import terminations as mdp_term
from mjlab.managers.termination_manager import TerminationTermCfg

# In your ManagerBasedRlEnvCfg subclass:
terminations = {
    "nan_term": TerminationTermCfg(func=mdp_term.nan_detection),
}
```
The implementation in [src/mjlab/envs/mdp/terminations.py:47-49]() calls `NanGuard.detect_nans(env.sim.data)`.

**Sources:** [src/mjlab/sim/sim.py:177-326](), [src/mjlab/utils/nan_guard.py:26-186](), [src/mjlab/scripts/nan_viz.py:24-75](), [docs/source/faq.rst:94-154](), [src/mjlab/envs/mdp/terminations.py:47-49]()

---

## CUDA Graph and Memory Management

CUDA graphs capture GPU kernel sequences for fast replay. If simulation arrays are replaced (e.g., during randomization), graphs must be recreated.

### Garbage Collection and Capture
During CUDA graph capture, mjlab temporarily disables the Python garbage collector [src/mjlab/sim/sim.py:38-51](). This prevents the destruction of stale Warp Graph objects during `wp.ScopedCapture`, which could otherwise record destructors into the new graph and cause corruption [src/mjlab/sim/sim.py:41-43]().

### Graph Invalidation Workflow

```mermaid
graph TB
    subgraph "SimulationSetup"
        A["Simulation.create_graph()"]
        B["CapturedPointersToWpData"]
    end
    
    subgraph "DomainRandomization"
        C["randomize_field()"]
        D["Simulation.expand_model_fields()"]
        E["NewGpuArraysAllocated"]
        F["OldPointersInGraphInvalidated"]
    end
    
    subgraph "Recovery"
        G["Simulation.create_graph()CalledAgain"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
```

**Implementation Details:**
[src/mjlab/sim/sim.py:230-244]() handles graph recreation when model fields are expanded. The system detects if the CUDA driver supports conditional execution (requires 12.4+) [src/mjlab/sim/sim.py:34]().

**Sources:** [src/mjlab/sim/sim.py:34-244]()

---

## Contact Sensor Issues

### Missing Collisions with Decimation
When `decimation > 1`, physics substeps occur between policy steps. A brief contact might start and end within these substeps, making it invisible to the policy at the next observation step [docs/source/faq.rst:173-179]().

**Solution:**
Set `history_length` on the `ContactSensorCfg` to match your `decimation` [docs/source/faq.rst:182-194](). This stores the state of the last $N$ substeps.

```python
ContactSensorCfg(
    name="collision",
    history_length=4, # if decimation=4
    fields=("found", "force"),
)
```
In your reward function, inspect the history: `sensor.data.force_history` [docs/source/faq.rst:197]().

**Sources:** [docs/source/faq.rst:173-200]()

---

## Platform and Dependency Issues

### Platform Support
*   **Linux (Primary):** Full GPU acceleration via MuJoCo Warp and CUDA [docs/source/faq.rst:22]().
*   **macOS:** Supported but limited to **CPU-only** execution. Training is not recommended [docs/source/faq.rst:16-19]().
*   **Windows/WSL:** Preliminary support; workflows may be less stable [docs/source/faq.rst:27-31]().

### CPU-Only Execution on GPU Machines
Passing `device="cpu"` does not prevent Warp from initializing a CUDA context on all visible devices [docs/source/faq.rst:48-52](). To keep the process entirely off the GPU, use:
```bash
CUDA_VISIBLE_DEVICES="" uv run train.py ...
```

**Sources:** [docs/source/faq.rst:10-65]()

---

## Performance Optimization

### Simulation Speed
mjlab performance is generally on par with or faster than Isaac Lab [docs/source/faq.rst:72-73]().

**Optimization Checklist:**
1.  **Use Multi-GPU:** Run training with `torchrunx` and `--gpu-ids all` [docs/source/faq.rst:84-88]().
2.  **Solver Choice:** Newton solver is the default; however, for complex contact, `cg` or `pgs` can be configured via `MujocoCfg` [src/mjlab/sim/sim.py:111]().
3.  **CUDA 12.4+:** Required for conditional execution support in CUDA graphs [src/mjlab/sim/sim.py:34]().

### Code Entity Association

```mermaid
graph LR
    subgraph "SystemPerformance"
        A["mjlab.sim.Simulation"] -- "Capture" --> B["CudaGraph"]
        C["mjlab.sim.SimulationCfg"] -- "Configure" --> A
        D["mjlab.sim.MujocoCfg"] -- "Timestep/Integrator" --> C
    end

    subgraph "CLITools"
        E["uvRunTrain"]
        F["uvRunPlay"]
        G["uvRunExportScene"]
    end

    subgraph "Debugging"
        H["mjlab.utils.nan_guard.NanGuard"]
        I["mjlab.scripts.nan_viz.NanDumpViewer"]
    end

    E -.-> A
    G -.-> A
    A --- H
    H -.-> I
```

**Sources:** [docs/source/faq.rst:72-88](), [src/mjlab/sim/sim.py:111-217](), [src/mjlab/utils/nan_guard.py:26](), [src/mjlab/scripts/nan_viz.py:24]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)

</details>



This page provides an overview of the development workflow, build system, and tooling for contributors to mjlab. It covers environment setup, daily development tasks, code organization, and quality assurance processes.

For detailed information about specific development topics, see:
- Development environment configuration: [Development Setup](#5.1)
- Dependency management and build system: [Build System and Dependencies](#5.2)
- Test suite and testing practices: [Testing](#5.3)
- Performance measurement infrastructure: [Benchmarking System](#5.4)

---

## Development Environment Overview

mjlab uses `uv` as its primary package manager and build tool, providing fast dependency resolution and reproducible environments [.github/workflows/ci.yml:32-36](). The development workflow centers around three key tools: `uv` for package management, `ruff` for linting and formatting, and `pytest` for testing [CLAUDE.md:1-20]().

### Development Tools Architecture

```mermaid
graph TB
    subgraph "Package Management"
        uv["uv<br/>(Package Manager)"]
        pyproject["pyproject.toml<br/>[build-system]"]
        uvlock["uv.lock<br/>(Lock File)"]
    end
    
    subgraph "Code Quality"
        precommit[".pre-commit-config.yaml"]
        ruff["ruff<br/>(Linter + Formatter)"]
        pyright["pyright<br/>(Type Checker)"]
        ty["ty<br/>(Type Verifier)"]
    end
    
    subgraph "Testing & CI"
        pytest["pytest<br/>(Test Runner)"]
        ci["GitHub Actions<br/>.github/workflows/ci.yml"]
        smoke["tests/smoke_test.py"]
    end
    
    subgraph "Build & Release"
        make["Makefile"]
        build["uv build"]
        publish["uv publish"]
    end
    
    uv --> pyproject
    pyproject --> uvlock
    uv --> ruff
    uv --> pyright
    uv --> pytest
    
    precommit --> ruff
    ci --> pytest
    ci --> pyright
    ci --> ty
    
    make --> build
    build --> smoke
    build --> publish
```

**Sources:** [.github/workflows/ci.yml:27-110](), [CLAUDE.md:1-31](), [Makefile:1-75](), [.pre-commit-config.yaml:1-11]()

---

## Build System Configuration

The build system leverages `uv` to manage complex dependencies across different hardware architectures.

### Dependency Management

mjlab manages dependencies using several specialized indices to ensure the correct versions of GPU-accelerated libraries are installed [Makefile:3-7]().

| Index/Extra | Usage |
|------------|-------|
| `cu128` | PyTorch and MuJoCo dependencies for CUDA 12.8 [Makefile:3]() |
| `cpu` | Dependencies for environments without GPUs (e.g., CI, macOS) [Makefile:7]() |
| `dev` | Development tools (ruff, pyright, pytest) [Makefile:3]() |
| `docs` | Documentation tools (sphinx, sphinx-multiversion) [Makefile:54]() |

**Sources:** [Makefile:1-63](), [.github/workflows/ci.yml:72-109]()

---

## Common Development Commands

The project includes a `Makefile` to bundle common development commands for convenience [CLAUDE.md:22-31]().

### Setup and Code Quality

```bash
# Install with dev dependencies (GPU)
make sync

# Install with dev dependencies (CPU)
make sync-cpu

# Format code and lint
make format

# Combined format, lint, and type check
make check
```

**Sources:** [Makefile:1-24](), [CLAUDE.md:9-31]()

### Testing

```bash
# Run all tests
make test

# Run fast tests only (skip slow integration tests)
make test-fast

# Run tests in CPU-only mode
make test-cpu
```

**Sources:** [Makefile:27-40](), [CLAUDE.md:13-29]()

---

## CI/CD and Quality Assurance

The project maintains high code quality through rigorous automated checks in GitHub Actions.

### Continuous Integration Pipeline

```mermaid
graph LR
    subgraph "Static Analysis"
        lint["lint-format<br/>(ruff)"]
        pyright_job["pyright<br/>(Type Checking)"]
        ty_check["ty-check<br/>(Type Verification)"]
    end
    
    subgraph "Functional Testing"
        unit_tests["tests<br/>(pytest)"]
        smoke_test["smoke-test<br/>(Wheel/Sdist Import)"]
    end
    
    subgraph "Maintenance"
        stubs["stubs<br/>(MuJoCo Stubs)"]
        nightly["nightly<br/>(Latest Deps)"]
    end
    
    push["git push"] --> lint
    push --> pyright_job
    push --> ty_check
    push --> unit_tests
    push --> smoke_test
    push --> stubs
```

**Sources:** [.github/workflows/ci.yml:1-157](), [.github/workflows/nightly.yml:1-38]()

### MuJoCo Type Stubs
Because MuJoCo's Python bindings are often difficult for static analyzers to parse, mjlab maintains a custom stub generation script `typings/generate_mujoco_stubs.sh` [.github/workflows/ci.yml:123](). CI ensures these stubs are up to date with the installed MuJoCo version [.github/workflows/ci.yml:124-129]().

---

## Testing Philosophy

mjlab uses `pytest` and follows a functional testing approach [CLAUDE.md:57-61]().

- **No Test Classes**: Tests should use functions and fixtures rather than classes [CLAUDE.md:58]().
- **Smoke Testing**: A dedicated `tests/smoke_test.py` verifies that the package can be built, installed, and a basic environment (like `unitree_go1_flat_env_cfg`) can be instantiated without crashing [tests/smoke_test.py:15-27]().
- **Integration Tests**: The `RslRlVecEnvWrapper` is often tested to ensure compatibility with training libraries like `rsl_rl` [src/mjlab/rl/vecenv_wrapper.py:9-21]().

**Sources:** [CLAUDE.md:57-61](), [tests/smoke_test.py:1-37](), [src/mjlab/rl/vecenv_wrapper.py:1-49]()

---

## Release Process

Releases are automated via GitHub Actions when a version tag (e.g., `v1.2.3`) is pushed [.github/workflows/release.yml:3-6]().

1. **Version Bump**: Update version in `pyproject.toml` [RELEASING.md:5]().
2. **Tagging**: Create an annotated git tag [RELEASING.md:8-13]().
3. **Verification**: `make build` runs `uv build` and executes the smoke test against the resulting wheel and source distribution [Makefile:46-51]().
4. **Publication**: The `Publish` workflow uploads the artifacts to PyPI [.github/workflows/release.yml:37-38]().

**Sources:** [RELEASING.md:1-77](), [.github/workflows/release.yml:1-39](), [Makefile:46-70]()

---

## Next Steps

For more detailed information about specific development topics:

- **Environment setup**: See [Development Setup](#5.1) for detailed installation and configuration.
- **Dependencies**: See [Build System and Dependencies](#5.2) for dependency management details.
- **Testing**: See [Testing](#5.3) for test suite organization and writing new tests.
- **Benchmarking**: See [Benchmarking System](#5.4) for performance measurement infrastructure.

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/settings.json](.claude/settings.json)
- [.dockerignore](.dockerignore)
- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [scripts/cloud/README.md](scripts/cloud/README.md)
- [scripts/cloud/sweep-agent.yaml](scripts/cloud/sweep-agent.yaml)
- [scripts/cloud/sweep-cluster.yaml](scripts/cloud/sweep-cluster.yaml)
- [scripts/cloud/sweep-launch.sh](scripts/cloud/sweep-launch.sh)
- [scripts/cloud/sweep.yaml](scripts/cloud/sweep.yaml)
- [tests/smoke_test.py](tests/smoke_test.py)
- [typings/mujoco/__init__.pyi](typings/mujoco/__init__.pyi)
- [typings/mujoco/_constants.pyi](typings/mujoco/_constants.pyi)
- [typings/mujoco/_enums.pyi](typings/mujoco/_enums.pyi)
- [typings/mujoco/_functions.pyi](typings/mujoco/_functions.pyi)
- [typings/mujoco/_specs.pyi](typings/mujoco/_specs.pyi)
- [typings/mujoco/_structs.pyi](typings/mujoco/_structs.pyi)

</details>



## Purpose and Scope

This page covers setting up a development environment for **contributing to mjlab**. It includes cloning the repository, installing development dependencies, running tests, and utilizing the specialized MuJoCo type stubs provided in the codebase.

For **user installation** instructions, see [Installation](#2.1).  
For comprehensive **testing documentation**, see [Testing](#5.3).

---

## Prerequisites

### Required Tools

| Tool | Purpose | Installation |
|------|---------|--------------|
| **uv** | Fast Python package manager | `curl -LsSf https://astral.sh/uv/install.sh \| sh` |
| **git** | Version control | System package manager |
| **CUDA 12.x** | GPU acceleration | [NVIDIA CUDA Downloads](https://developer.nvidia.com/cuda-downloads) |

**Note**: The development environment is optimized for `uv`. Always use `uv run` rather than calling `python` directly to ensure the correct environment and dependencies are used [CLAUDE.md:3]().

Sources: [CLAUDE.md:3](), [Dockerfile:5-6]()

---

## Cloning and Installing for Development

### Step 1: Clone the Repository

```bash
git clone https://github.com/mujocolab/mjlab.git
cd mjlab
```

### Step 2: Install with Development Dependencies

The project uses a `Makefile` to wrap common `uv` synchronization commands.

```bash
# Install mjlab and dev dependencies for GPU (CUDA 12.8)
make sync

# Or for CPU-only development
make sync-cpu
```

The `make sync` command executes `uv sync --all-packages --extra cu128 --group dev` [Makefile:2-3](). This synchronizes the local environment with the pinned versions in `uv.lock` and installs the project in editable mode.

Sources: [Makefile:1-8](), [CLAUDE.md:10-20](), [Dockerfile:26]()

---

## Docker Development

Docker provides a reproducible environment with pre-configured CUDA 12.8 and system dependencies like `libegl-dev` required for MuJoCo's EGL rendering [Dockerfile:5-13]().

### Building the Docker Image

The `Dockerfile` utilizes a multi-stage build pattern, copying the `uv` binary from its official image to handle high-performance dependency management [Dockerfile:6]().

```bash
# Build using the Makefile shortcut
make docker-build

# Or directly via docker
docker build -t mjlab:latest .
```

### Docker Configuration and Optimization

The container environment is configured for high-performance simulation and development:
- **`MUJOCO_GL=egl`**: Set for hardware-accelerated headless rendering [Dockerfile:33]().
- **`UV_COMPILE_BYTECODE=1`**: Compiles Python files to `.pyc` during build for faster execution [Dockerfile:15]().
- **`UV_LINK_MODE=copy`**: Optimized for container file systems [Dockerfile:16]().
- **`UV_PYTHON_PREFERENCE=only-managed`**: Ensures the container uses the `uv` installed Python 3.13 [Dockerfile:17-19]().

### Docker Architecture and Data Flow

```mermaid
graph TD
    subgraph "Host_Filesystem"
        Source["Source Code"]
        Configs["pyproject.toml / uv.lock"]
    end

    subgraph "Docker_Build_Engine"
        Base["nvidia/cuda:12.8.0-runtime-ubuntu24.04"]
        UV_Install["uv python install 3.13"]
        Sync_Step1["uv sync --no-install-project --no-dev"]
        Sync_Step2["uv sync --no-dev"]
    end

    subgraph "Running_Container"
        Env_Vars["MUJOCO_GL=egl"]
        App_Code["/app/"]
        Entry["tests/smoke_test.py"]
    end

    Configs -->|"COPY"| Sync_Step1
    Base --> UV_Install
    UV_Install --> Sync_Step1
    Source -->|"ADD ."| App_Code
    Sync_Step1 --> Sync_Step2
    Sync_Step2 --> App_Code
    App_Code --> Entry
```

Sources: [Dockerfile:1-36](), [Makefile:72-74]()

---

## MuJoCo Type Stubs

To support robust static analysis and IDE autocompletion, `mjlab` includes a comprehensive set of type stubs for the MuJoCo Python bindings located in `typings/`. These are critical because the MuJoCo Python package is largely compiled C extensions.

### Structure of typings/
The stubs mirror the internal structure of the `mujoco` package:
- **`typings/mujoco/_structs.pyi`**: Type definitions for core MuJoCo structures like `MjModel`, `MjData`, and `MjContact` [typings/mujoco/_structs.pyi:7-134]().
- **`typings/mujoco/_functions.pyi`**: Signatures for the MuJoCo API functions (e.g., `mj_step`, `mj_forward`) [typings/mujoco/_functions.pyi:10-58]().
- **`typings/mujoco/_enums.pyi`**: Type-safe definitions for MuJoCo enumerations like `mjtGeom` or `mjtJoint` [typings/mujoco/_enums.pyi:3-127]().
- **`typings/mujoco/_constants.pyi`**: Definitions for MuJoCo constants and strings [typings/mujoco/_constants.pyi:1-38]().
- **`typings/mujoco/_specs.pyi`**: Definitions for `MjSpec` and related element types [typings/mujoco/_specs.pyi:1-182]().

Developers can regenerate these stubs using the Makefile:
```bash
make stubs
```
This runs the script at `typings/generate_mujoco_stubs.sh` [Makefile:19-21]().

Sources: [typings/mujoco/_structs.pyi:1-134](), [typings/mujoco/_functions.pyi:1-58](), [typings/mujoco/_enums.pyi:1-127](), [Makefile:19-21]()

---

## Development Workflow

Developers should follow the cycle defined in `CLAUDE.md` to maintain code quality.

### Code Quality Tools
- **Linter/Formatter**: `ruff` is used for both linting and formatting [CLAUDE.md:18-19]().
- **Type Checker**: `ty` (fast check) and `pyright` (thorough check) [CLAUDE.md:10-11]().
- **Verification**: Always run `make check` before committing [CLAUDE.md:33]().

### Makefile Shortcuts
The project includes a `Makefile` to simplify common tasks [Makefile:9-43]():

| Command | Action |
|---------|--------|
| `make format` | Runs `ruff format` and `ruff check --fix` [Makefile:9-12](). |
| `make type` | Runs `ty check` and `pyright` [Makefile:14-17](). |
| `make check` | Combines `format` and `type` [Makefile:23-24](). |
| `make test` | Runs the full `pytest` suite [Makefile:26-28](). |
| `make test-fast` | Runs tests excluding those marked as "slow" [Makefile:30-32](). |
| `make test-cpu` | Runs tests with `FORCE_CPU=1` environment variable [Makefile:34-36](). |

### Natural Language to Code Entity Map

```mermaid
graph LR
    subgraph "Natural_Language_Tasks"
        T1["'Format and lint my code'"]
        T2["'Run the test suite'"]
        T3["'Perform type checking'"]
        T4["'Generate MuJoCo stubs'"]
        T5["'Prepare for release'"]
    end

    subgraph "Code_Entity_Space"
        E1["Makefile: format"]
        E2["Makefile: test"]
        E3["Makefile: type"]
        E4["Makefile: stubs"]
        E5["RELEASING.md"]
        E6["uv run ruff format"]
        E7["uv run pytest"]
        E8["uv run pyright"]
    end

    T1 --> E1
    E1 --> E6
    T2 --> E2
    E2 --> E7
    T3 --> E3
    E3 --> E8
    T4 --> E4
    T5 --> E5
```

Sources: [CLAUDE.md:1-31](), [Makefile:1-74](), [RELEASING.md:1-25]()

---

## Testing Implementation

Tests are located in the `tests/` directory. The project follows a functional testing philosophy, favoring fixtures over test classes [CLAUDE.md:57-58]().

### Smoke Testing
The `tests/smoke_test.py` script verifies that `mjlab` can successfully create and close a `ManagerBasedRlEnv` using a standard robot configuration like the `unitree_go1_flat_env_cfg` [tests/smoke_test.py:17-26](). This is used as the default command in the Docker container [Dockerfile:36]().

### Test Execution
```bash
# Run a specific test file
uv run pytest tests/smoke_test.py

# Run only fast tests (excluding simulation-heavy ones)
make test-fast
```

Sources: [CLAUDE.md:14-31](), [Dockerfile:36](), [tests/smoke_test.py:1-37]()

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.cff](CITATION.cff)
- [Makefile](Makefile)
- [RELEASING.md](RELEASING.md)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)
- [uv.lock](uv.lock)

</details>



This page documents mjlab's build system, dependency management, and package configuration. It covers the structure of `pyproject.toml`, the role of the `uv` package manager, dependency sources from multiple indices, and the lock file mechanism.

---

## Overview

mjlab uses **`uv`** as its primary package manager and build tool. The project configuration is defined in `pyproject.toml`, which specifies package metadata, entry points, and dependencies from multiple specialized package indices (PyPI, NVIDIA, PyTorch).

The lock file `uv.lock` pins exact versions and hashes of all dependencies across multiple Python versions and platforms to ensure reproducible builds and consistent environments for researchers.

**Sources:** [pyproject.toml:1-169](), [uv.lock:1-41]()

---

## Package Manager: uv

mjlab is built around `uv`, a high-performance Python package manager. Unlike traditional tools, `uv` provides universal resolution, creating a single lock file that satisfies constraints for all supported Python versions (3.10 through 3.13) and platforms (Linux x86_64 and macOS arm64).

### Build Backend Configuration

The project uses the `uv_build` backend to handle package creation and source distribution.

```toml
[build-system]
requires = ["uv_build>=0.8.19,<0.9.0"]
build-backend = "uv_build"
```

**Sources:** [pyproject.toml:1-3](), [pyproject.toml:32-32]()

---

## Project Metadata and Scripts

### Basic Information

| Field | Value |
|-------|-------|
| Name | `mjlab` |
| Version | `1.5.1` |
| License | Apache-2.0 |
| Python Version | `>=3.10,<3.14` |
| Description | Isaac Lab API, powered by MuJoCo-Warp, for RL and robotics research |

**Sources:** [pyproject.toml:6-32](), [CITATION.cff:37-37](), [docs/source/changelog.rst:21-21]()

### Command-Line Entry Points

mjlab defines several command-line scripts for common workflows:

```toml
[project.scripts]
train = "mjlab.scripts.train:main"
play = "mjlab.scripts.play:main"
demo = "mjlab.scripts.demo:main"
list-envs = "mjlab.scripts.list_envs:main"
viz-nan = "mjlab.scripts.nan_viz:main"
export-scene = "mjlab.scripts.export_scene:main"
```

**Sources:** [pyproject.toml:62-68]()

---

## Dependency Architecture

### Multiple Package Indices

mjlab leverages four different package indices to access specialized builds of core libraries. Indices are marked as `explicit = true`, requiring specific mapping in the `sources` section. Note that as of version 1.5.0, the custom MuJoCo nightly index was dropped in favor of pinned PyPI releases.

```mermaid
graph TD
    mjlab["mjlab project"]
    
    pypi["PyPI Index<br/>(pypi.org/simple)"]
    nvidia["NVIDIA Index<br/>(pypi.nvidia.com)"]
    pytorch_cu["PyTorch CUDA 12.8 Index<br/>(download.pytorch.org/whl/cu128)"]
    pytorch_cpu["PyTorch CPU Index<br/>(download.pytorch.org/whl/cpu)"]
    
    mjlab --> pypi
    mjlab --> nvidia
    mjlab --> pytorch_cu
    mjlab --> pytorch_cpu
    
    pypi --> deps["prettytable, tqdm, tyro<br/>trimesh, viser, mediapy<br/>tensordict, rsl-rl-lib<br/>tensorboard, wandb<br/>mujoco, mujoco-warp"]
    
    nvidia --> warp["warp-lang>=1.14.0<br/>(Linux only)"]
    pytorch_cu --> torch_cu["torch>=2.7.0<br/>(CUDA 12.8 build)"]
    pytorch_cpu --> torch_cpu["torch>=2.7.0<br/>(CPU build)"]
```

**Sources:** [pyproject.toml:113-130](), [pyproject.toml:131-136](), [docs/source/changelog.rst:91-93]()

### Dependency Source Mapping

The `[tool.uv.sources]` section maps specific packages to their respective indices:

| Package | Source | Constraints / Markers |
|---------|--------|-----------------------|
| `warp-lang` | NVIDIA Index | `sys_platform != 'darwin'` |
| `torch` | PyTorch cu128 | `extra == 'cu128'`, `sys_platform != 'darwin'` |
| `torch` | PyTorch CPU | `extra == 'cpu'`, `sys_platform != 'darwin'` |

**Sources:** [pyproject.toml:131-136]()

---

## Dependency Groups

### Core Dependencies
Required for basic simulation and RL workflows.
- **Physics**: `mujoco~=3.10.0`, `mujoco-warp>=3.10.0.2`, `warp-lang>=1.14.0`
- **RL/ML**: `torch>=2.7.0`, `tensordict`, `rsl-rl-lib==5.4.0`, `onnxscript>=0.5.4`
- **Visualization**: `viser>=1.0.27`, `mjviser>=0.0.14`, `mediapy>=1.2.6`, `imageio-ffmpeg`
- **Utilities**: `numpy<2.5` (capped for `mediapy` compatibility), `prettytable`, `tqdm`, `tyro`

**Sources:** [pyproject.toml:33-56](), [docs/source/changelog.rst:38-40, 90-91]()

### Development Group (`dev`)
Tools for code quality and testing.
- `ruff>=v0.14.14`: Linter and formatter
- `pyright>=1.1.408` & `ty>=v0.0.14`: Static type checking
- `pytest>=v9.0.3`: Test suite runner
- `ipdb`: Debugging
- `pre-commit`: Hook management

**Sources:** [pyproject.toml:70-79]()

### Documentation Group (`docs`)
Tools for building the Sphinx-based documentation.
- `sphinx`, `myst-parser`, `sphinx-book-theme`, `sphinx-multiversion`, `autodocsumm`

**Sources:** [pyproject.toml:80-94]()

---

## Lock File and Resolution

The `uv.lock` file ensures reproducible environments by pinning exact revisions and hashes for all dependencies across 32 distinct resolution markers.

```mermaid
flowchart TD
    start["User runs:<br/>uv sync"]
    
    read_cfg["Read pyproject.toml"]
    parse_markers["Evaluate Platform Markers<br/>(Linux x86_64 vs macOS arm64)"]
    
    resolve_idx["Resolve Indices<br/>(nvidia, pytorch-cu128, pytorch-cpu)"]
    
    check_conflicts["Check Conflicts:<br/>extra 'cu128' vs 'cpu'"]
    
    compute_tree["Compute Resolved Tree<br/>(32 resolution-markers)"]
    
    write_lock["Write uv.lock<br/>(with SHA256 hashes)"]
    
    start --> read_cfg
    read_cfg --> parse_markers
    parse_markers --> resolve_idx
    resolve_idx --> check_conflicts
    check_conflicts --> compute_tree
    compute_tree --> write_lock
```

**Sources:** [uv.lock:1-37](), [pyproject.toml:100-111]()

---

## Build and Release Automation

The build process is managed by `uv build`, which generates both wheel and source distribution artifacts.

### Release Process
Releases are triggered by pushing tags matching `v*`. The GitHub Action `.github/workflows/release.yml` performs the following steps:
1. **Setup**: Installs `uv` and Python 3.13. [[.github/workflows/release.yml:19-22]]()
2. **Build**: Executes `uv build`. [[.github/workflows/release.yml:24-24]]()
3. **Smoke Test**: Runs `tests/smoke_test.py` against both the generated `.whl` and `.tar.gz` artifacts in isolated environments. [[.github/workflows/release.yml:25-36]]()
4. **Publish**: Uploads the verified artifacts to PyPI using `uv publish`. [[.github/workflows/release.yml:37-38]]()

**Sources:** [.github/workflows/release.yml:1-39](), [RELEASING.md:1-57]()

---

## CI Integration

The `.github/workflows/ci.yml` workflow automates dependency installation and testing:
1. **Environment Setup**: Uses `astral-sh/setup-uv` with caching enabled and a fixed version `0.9.27`. [[.github/workflows/ci.yml:32-36]]()
2. **Warp Cache**: Persists the Warp kernel cache (`~/.cache/warp`) across runs to speed up JIT compilation during tests. [[.github/workflows/ci.yml:63-69]]()
3. **Execution**: Runs `uv run --extra cpu pytest` to verify functionality on CPU-only runners across Python 3.10-3.13. [[.github/workflows/ci.yml:70-78]]()
4. **Static Analysis**: Executes `ruff` for linting/formatting and `pyright`/`ty` for type checking. [[.github/workflows/ci.yml:37-41, 79-110]]()
5. **Stub Verification**: Regenerates MuJoCo type stubs and fails if they have drifted from the repository version. [[.github/workflows/ci.yml:111-129]]()

**Sources:** [.github/workflows/ci.yml:1-157](), [Makefile:1-75]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/nightly.yml](.github/workflows/nightly.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Makefile](Makefile)
- [README.md](README.md)
- [RELEASING.md](RELEASING.md)
- [docs/index.rst](docs/index.rst)
- [docs/source/installation.rst](docs/source/installation.rst)
- [notebooks/create_new_task.ipynb](notebooks/create_new_task.ipynb)
- [notebooks/demo.ipynb](notebooks/demo.ipynb)
- [src/mjlab/rl/vecenv_wrapper.py](src/mjlab/rl/vecenv_wrapper.py)
- [tests/smoke_test.py](tests/smoke_test.py)
- [tests/test_notebooks.py](tests/test_notebooks.py)
- [tests/test_observation_nan_handling.py](tests/test_observation_nan_handling.py)
- [tests/test_task_configs.py](tests/test_task_configs.py)
- [tests/test_tracking_task.py](tests/test_tracking_task.py)
- [tests/test_velocity_task.py](tests/test_velocity_task.py)

</details>



Testing in `mjlab` is designed to ensure the integrity of the GPU-accelerated simulation, the correctness of the manager-based MDP abstractions, and the stability of the public API. The suite leverages `pytest` and integrates with GitHub Actions for automated validation across multiple Python versions.

## Test Framework and Execution

### Running Tests

The test suite is located in the `tests/` directory at the repository root. It uses `pytest` markers to distinguish between fast unit tests and slow integration tests.

**Standard Test Commands:**

| Command | Purpose |
|---------|---------|
| `uv run pytest` | Run the full test suite [.github/workflows/ci.yml:72-72]() |
| `make test` | Alias for running the full test suite [Makefile:26-28]() |
| `make test-fast` | Run tests excluding those marked as `@pytest.mark.slow` [Makefile:30-32]() |
| `make test-cpu` | Force CPU-only execution for environments without GPUs [Makefile:34-36]() |
| `uv run pytest tests/<file>.py` | Run a specific test file |

### Test Philosophy

The development workflow emphasizes targeted testing and type safety:
- **No Test Classes:** Tests should use functions and fixtures rather than classes to remain lightweight.
- **Efficiency:** Favor targeted tests over exhaustive edge-case coverage to maintain fast iteration.
- **Type Checking:** All code must pass `pyright` and `ty check` before being considered stable [.github/workflows/ci.yml:79-110]().
- **Smoke Testing:** Packaging integrity is verified by installing built wheels in isolated environments and running a minimal simulation loop [RELEASING.md:23-26]().

Sources: [.github/workflows/ci.yml:1-110](), [Makefile:26-44](), [RELEASING.md:1-26]()

---

## Notebook and API Integrity

To prevent "API rot" where public symbols are renamed but documentation or tutorials remain outdated, `mjlab` includes specialized tests that parse Jupyter notebooks.

### Notebook Import Validation

The `test_notebooks.py` suite validates that all code cells in the `notebooks/` directory only import symbols that actually exist in the current `mjlab` package.

**Validation Logic:**
1. **Extraction:** It extracts Python source from `.ipynb` JSON, handling `%%writefile` magics and stripping shell escapes.
2. **Filtering:** It identifies modules the notebook creates itself (e.g., custom CartPole robots in `create_new_task.ipynb`) and skips them to avoid false negatives [notebooks/create_new_task.ipynb:181-187]().
3. **Resolution:** It uses `importlib` to verify that every `from mjlab... import X` statement resolves to a valid attribute in the installed package.

```mermaid
graph TD
    subgraph NotebookValidation["test_notebook_mjlab_imports_resolve"]
        Parse["json.loads(notebook)"]
        Extract["_extract_python_source()"]
        Collect["_collect_mjlab_imports()"]
        Verify["importlib.import_module()"]
    end

    Parse --> Extract
    Extract -->|Strip % and !| Collect
    Collect -->|Filter self-written| Verify
    Verify -->|hasattr(mod, name)| Result{"Pass/Fail"}
```

Sources: [notebooks/create_new_task.ipynb:1-187](), [tests/test_notebooks.py:1-10]()

---

## Task Configuration Integrity

The test suite validates that registered tasks follow specific patterns for training and evaluation (play mode). This is primarily handled via `load_env_cfg` which applies modifications based on the `play` flag.

### Play vs. Training Mode Validation

The suite ensures that `load_env_cfg(task_id, play=True)` correctly modifies the environment for evaluation, such as disabling curriculum learning on rough terrain [tests/test_velocity_task.py:144-163]().

| Feature | Training Mode | Play Mode |
|---------|---------------|-----------|
| **Terrain Curriculum** | Enabled for rough tasks [tests/test_velocity_task.py:138-141]() | Disabled [tests/test_velocity_task.py:160-163]() |
| **Sensors** | Required (e.g. `feet_ground_contact`) [tests/test_velocity_task.py:62-67]() | Same as training |
| **Action Scale** | Specific to robot (e.g. `G1_ACTION_SCALE`) [tests/test_velocity_task.py:178-180]() | Same as training |

```mermaid
graph TD
    Registry["mjlab.tasks.registry.load_env_cfg"]
    
    subgraph ModeSelection["Mode Selection"]
        TrainMode["Training Mode<br/>(play=False)"]
        PlayMode["Play Mode<br/>(play=True)"]
    end
    
    Registry --> TrainMode
    Registry --> PlayMode
    
    TrainMode --> TrainCfg["ManagerBasedRlEnvCfg<br/>- curriculum: True<br/>- sensors: Required"]
    PlayMode --> PlayCfg["ManagerBasedRlEnvCfg<br/>- curriculum: False<br/>- sensors: Required"]
```

Sources: [tests/test_velocity_task.py:41-180](), [tests/test_task_configs.py:1-10]()

---

## Smoke Testing and Packaging

Before a release, `mjlab` performs a "smoke test" to ensure the package can be imported and a basic environment can be instantiated without an NVIDIA GPU (using `device="cpu"`).

### Basic Functionality Test
The `smoke_test.py` script attempts to initialize a `ManagerBasedRlEnv` using a standard configuration like `unitree_go1_flat_env_cfg` [tests/smoke_test.py:17-26]().

**Verification Steps:**
1. Redirect `stdout`/`stderr` to suppress environment initialization logs [tests/smoke_test.py:23-23]().
2. Initialize `ManagerBasedRlEnv` on `cpu` [tests/smoke_test.py:24-24]().
3. Verify simulation time starts at `0.0` [tests/smoke_test.py:25-25]().
4. Close environment to release resources [tests/smoke_test.py:26-26]().

Sources: [tests/smoke_test.py:1-37](), [.github/workflows/release.yml:29-36]()

---

## Continuous Integration (CI)

The project uses GitHub Actions to run the test suite across multiple Python versions (3.10 to 3.13) [.github/workflows/ci.yml:42-47]().

### CI Pipeline Architecture

The CI pipeline is split into several primary jobs to ensure code quality and runtime stability:

1. **Lint-Format:** Uses `ruff` to verify code style and formatting [.github/workflows/ci.yml:27-40]().
2. **Tests:** Runs `pytest` using the `cpu` extra. This ensures core logic (math, configuration, state transforms) works even on runners without an NVIDIA GPU [.github/workflows/ci.yml:42-77]().
3. **Pyright:** Performs thorough static type checking [.github/workflows/ci.yml:79-93]().
4. **Ty-Check:** Runs `ty check`, providing a secondary layer of type validation [.github/workflows/ci.yml:95-109]().
5. **Stubs:** Regenerates MuJoCo type stubs and verifies they match the committed version [.github/workflows/ci.yml:111-130]().

### Performance Optimization

To minimize test latency, the CI pipeline implements kernel caching:
- **Warp Kernel Cache:** Compiled MuJoCo-Warp kernels are cached using `actions/cache`. The cache key is tied to `uv.lock` and the `mjlab` source code, ensuring kernels are only recompiled when dependencies or logic change [.github/workflows/ci.yml:63-69]().

```mermaid
graph LR
    subgraph CI_Pipeline["GitHub Actions (.github/workflows/ci.yml)"]
        Lint["Lint & Format<br/>(ruff)"]
        Type["Type Check<br/>(pyright & ty)"]
        Test["Unit Tests<br/>(pytest --extra cpu)"]
        Stubs["Stub Verification<br/>(generate_mujoco_stubs.sh)"]
    end

    Cache[("Warp Kernel Cache")]
    Test <--> Cache
    
    Lint --> Type
    Type --> Test
    Test --> Stubs
```

Sources: [.github/workflows/ci.yml:1-130](), [Makefile:1-44]()

---

# Page: Benchmarking System

# Benchmarking System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/benchmarks/README.md](scripts/benchmarks/README.md)
- [scripts/benchmarks/generate_report.py](scripts/benchmarks/generate_report.py)
- [scripts/benchmarks/measure_throughput.py](scripts/benchmarks/measure_throughput.py)
- [scripts/benchmarks/nightly_images/lift_cube_yam.png](scripts/benchmarks/nightly_images/lift_cube_yam.png)
- [scripts/benchmarks/nightly_images/tracking_g1.png](scripts/benchmarks/nightly_images/tracking_g1.png)
- [scripts/benchmarks/nightly_images/velocity_go1.png](scripts/benchmarks/nightly_images/velocity_go1.png)
- [scripts/benchmarks/nightly_train.sh](scripts/benchmarks/nightly_train.sh)
- [scripts/benchmarks/systemd/README.md](scripts/benchmarks/systemd/README.md)
- [scripts/benchmarks/systemd/mjlab-nightly.service](scripts/benchmarks/systemd/mjlab-nightly.service)
- [scripts/benchmarks/systemd/mjlab-nightly.timer](scripts/benchmarks/systemd/mjlab-nightly.timer)
- [src/mjlab/utils/wandb.py](src/mjlab/utils/wandb.py)

</details>



The benchmarking system provides automated infrastructure for tracking training performance and simulation throughput over time. It runs nightly training jobs, evaluates trained policies, measures system performance, and generates static HTML dashboards to detect regressions.

For information about running training manually, see [Training Workflows](4.1). For CI testing infrastructure, see [Testing](5.3).

## Purpose and Scope

The benchmarking system serves two primary functions:

1.  **Training Quality Benchmarks**: Evaluate tracking task policies nightly to detect performance regressions in learned behavior [scripts/benchmarks/generate_report.py:1-5]().
2.  **Throughput Benchmarks**: Measure simulation and environment stepping performance to detect computational regressions [scripts/benchmarks/measure_throughput.py:1-5]().

Results are published to GitHub Pages as interactive HTML dashboards with historical trends [scripts/benchmarks/nightly_train.sh:141-150]().

**Sources:** [scripts/benchmarks/generate_report.py:1-5](), [scripts/benchmarks/nightly_train.sh:1-15](), [scripts/benchmarks/measure_throughput.py:1-5]()

## System Architecture

The benchmarking system consists of four main components that work together to produce regression tracking dashboards.

### Architecture Overview
```mermaid
graph TB
    subgraph "Nightly_Pipeline"
        [mjlab-nightly.timer] -- "triggers" --> [mjlab-nightly.service]
        [mjlab-nightly.service] -- "calls" --> [nightly_train.sh]
        [nightly_train.sh] -- "git clone" --> [Clone_Fresh_Repo]
        [Clone_Fresh_Repo] -- "uv run train" --> [Train_Policy]
        [Clone_Fresh_Repo] -- "measure_throughput.py" --> [Throughput_Measurement]
        [Clone_Fresh_Repo] -- "generate_report.py" --> [Generate_Report]
    end
    
    subgraph "Training_Evaluation"
        [wandb.Api.run] -- "tag: nightly" --> [evaluate_run]
        [evaluate_run] -- "EvaluateConfig" --> [run_evaluate]
        [run_evaluate] -- "compute_metrics" --> [METRICS_List]
    end
    
    subgraph "Throughput_Space"
        [ManagerBasedRlEnv] -- "measure_physics_sps" --> [Physics_SPS]
        [ManagerBasedRlEnv] -- "measure_env_sps" --> [Env_SPS]
        [Physics_SPS] & [Env_SPS] -- "calc" --> [overhead_pct]
    end
    
    subgraph "Dashboard_Output"
        [data.json] & [throughput_data.json] -- "generate_dashboard_html" --> [index.html]
        [index.html] -- "git push" --> [gh-pages_branch]
    end
    
    [Train_Policy] --> [wandb.Api.run]
    [Generate_Report] --> [evaluate_run]
    [Throughput_Measurement] --> [ManagerBasedRlEnv]
    [overhead_pct] --> [Generate_Report]
```

**Sources:** [scripts/benchmarks/nightly_train.sh:35-142](), [scripts/benchmarks/generate_report.py:29-77](), [scripts/benchmarks/measure_throughput.py:122-168](), [scripts/benchmarks/systemd/mjlab-nightly.timer:1-29]()

## Nightly Training Pipeline

The nightly training pipeline is orchestrated by a bash script `nightly_train.sh` designed to run via systemd timer or cron job [scripts/benchmarks/nightly_train.sh:1-5]().

### Pipeline Configuration

| Configuration | Default | Purpose |
|--------------|---------|---------|
| `CUDA_DEVICE` | 0 | GPU device for training |
| `WANDB_TAGS` | nightly | Tags to identify benchmark runs |
| `SKIP_TRAINING` | 0 | Skip training, only generate report |
| `SKIP_THROUGHPUT` | 0 | Skip throughput measurement |
| `TASK` | Mjlab-Tracking-Flat-Unitree-G1 | Task to benchmark |
| `NUM_ENVS` | 4096 | Parallel environments |
| `MAX_ITERATIONS` | 6000 | Training iterations |

**Sources:** [scripts/benchmarks/nightly_train.sh:18-28]()

### Pipeline Execution Flow

```mermaid
sequenceDiagram
    participant Timer as mjlab-nightly.timer
    participant Script as nightly_train.sh
    participant Git as git-repo
    participant Train as uv run train
    participant Benchmark as measure_throughput.py
    participant Report as generate_report.py
    participant GH as GitHub Pages
    
    Timer->>Script: Execute nightly via systemd
    Script->>Git: Clone fresh copy to /tmp
    
    alt SKIP_TRAINING != 1
        Script->>Train: Execute training for Mjlab-Tracking-Flat-Unitree-G1
        Train-->>Script: Checkpoint saved to WandB
    end
    
    Script->>Git: Clone gh-pages branch
    
    alt SKIP_THROUGHPUT != 1
        Script->>Script: clear_gpu()
        Script->>Benchmark: Execute measure_throughput.py
        Benchmark-->>Script: throughput_data.json
    end
    
    Script->>Report: Execute generate_report.py
    Report->>Report: evaluate_run() for new runs
    Report-->>Script: index.html + data.json
    
    Script->>GH: git push origin gh-pages
```

**Sources:** [scripts/benchmarks/nightly_train.sh:56-142](), [scripts/benchmarks/generate_report.py:31-51]()

## Throughput Benchmarking

Throughput benchmarks measure simulation performance to detect computational regressions in the physics engine and manager-based API.

### Measurement Methodology

The script `measure_throughput.py` performs measurements in two stages:
1.  **Physics SPS**: Measures `sim.step()` calls exclusively, scaled by decimation to represent environment-equivalent steps per second [scripts/benchmarks/measure_throughput.py:83-103]().
2.  **Env SPS**: Measures the full `env.step()` call, which includes manager processing (observations, rewards, terminations, events) [scripts/benchmarks/measure_throughput.py:105-119]().

### Key Metrics

The `BenchmarkResult` dataclass captures performance data [scripts/benchmarks/measure_throughput.py:27-37]():

| Field | Type | Description |
|-------|------|-------------|
| `task` | str | Task ID being benchmarked |
| `num_envs` | int | Number of parallel environments |
| `num_steps` | int | Steps measured (after warmup) |
| `decimation` | int | Physics substeps per env step |
| `physics_sps` | float | Raw physics throughput (env steps/sec) |
| `env_sps` | float | Full environment throughput (env steps/sec) |
| `overhead_pct` | float | Percentage overhead from managers |

**Sources:** [scripts/benchmarks/measure_throughput.py:27-48]()

### Benchmarked Tasks

Default tasks represent different workload profiles (Locomotion vs Manipulation) [scripts/benchmarks/measure_throughput.py:67-73]():
- `Mjlab-Velocity-Flat-Unitree-Go1`
- `Mjlab-Tracking-Flat-Unitree-G1`
- `Mjlab-Lift-Cube-Yam`

**Sources:** [scripts/benchmarks/measure_throughput.py:67-73]()

## Policy Evaluation and Reporting

The `generate_report.py` script identifies recent runs on WandB with the `nightly` tag and performs a standardized evaluation to track policy quality [scripts/benchmarks/generate_report.py:31-51]().

### Evaluation Metrics
The system tracks the following metrics defined in `METRICS` [scripts/benchmarks/generate_report.py:20-28]():
- **Success Rate**: Percentage of successful episodes.
- **MPKPE**: Mean Per-Keybody Position Error (m).
- **R-MPKPE**: Root-relative MPKPE (m).
- **EE Position/Orientation Error**: Error for end-effectors.
- **Joint Velocity Error**: Error in joint space velocities.

**Sources:** [scripts/benchmarks/generate_report.py:20-28]()

### Dashboard Generation
The report is a single static HTML file `index.html` that uses Chart.js to visualize historical trends [scripts/benchmarks/generate_report.py:63-86](). It includes:
- **Time-series charts** for every metric in `METRICS` [scripts/benchmarks/generate_report.py:91-94]().
- **Throughput comparison** across different commits [scripts/benchmarks/generate_report.py:79-82]().
- **Commit SHA metadata** to link performance to specific code changes [scripts/benchmarks/generate_report.py:41-49]().

### Automated Deployment via Systemd
The repository provides systemd user service and timer files to automate the nightly run:
- `mjlab-nightly.service`: Defines the execution environment, including `CUDA_DEVICE` and `WANDB_API_KEY`, and calls `nightly_train.sh` [scripts/benchmarks/systemd/mjlab-nightly.service:12-39]().
- `mjlab-nightly.timer`: Schedules the run for 2:00 AM daily with a `RandomizedDelaySec` of 1800s to prevent resource contention [scripts/benchmarks/systemd/mjlab-nightly.timer:14-29]().

**Sources:** [scripts/benchmarks/systemd/README.md:1-29](), [scripts/benchmarks/systemd/mjlab-nightly.service:20-27]()

## Usage Examples

### Running Throughput Benchmark Manually
```bash
uv run python scripts/benchmarks/measure_throughput.py \
    --num-envs 4096 \
    --output-dir benchmark_results
```
**Sources:** [scripts/benchmarks/README.md:43-49]()

### Regenerating Report Directly
```bash
uv run python scripts/benchmarks/generate_report.py \
  --entity gcbc_researchers \
  --tag nightly \
  --output-dir benchmark_results
```
**Sources:** [scripts/benchmarks/README.md:34-41]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/entity.rst](docs/source/api/entity.rst)
- [docs/source/api/envs.rst](docs/source/api/envs.rst)
- [docs/source/api/index.rst](docs/source/api/index.rst)
- [docs/source/api/scene.rst](docs/source/api/scene.rst)
- [docs/source/api/sensor.rst](docs/source/api/sensor.rst)
- [docs/source/api/sim.rst](docs/source/api/sim.rst)
- [src/mjlab/__init__.py](src/mjlab/__init__.py)
- [src/mjlab/utils/spaces.py](src/mjlab/utils/spaces.py)
- [src/mjlab/utils/wrappers/__init__.py](src/mjlab/utils/wrappers/__init__.py)
- [src/mjlab/utils/wrappers/video_recorder.py](src/mjlab/utils/wrappers/video_recorder.py)
- [tests/test_video_recorder.py](tests/test_video_recorder.py)

</details>



This page provides a high-level overview of the `mjlab` programming interface. The framework is designed around a modular, manager-based architecture that leverages MuJoCo-Warp for GPU-accelerated physics and Warp for high-performance kernels.

The API is divided into several specialized modules, each handling a distinct part of the simulation and learning pipeline. For detailed technical specifications, parameters, and method signatures, please refer to the child pages linked in each section.

## System Overview

The following diagram illustrates the relationship between natural language concepts used in the documentation and the corresponding code entities within the `mjlab` package.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Robot["Robot/Agent"]
        World["Simulation World"]
        Brain["RL Policy/Task"]
        Sensors["Perception"]
    end

    subgraph "CodeEntitySpace"
        Entity["mjlab.entity.Entity"]
        Scene["mjlab.scene.Scene"]
        Env["mjlab.envs.ManagerBasedRlEnv"]
        Sim["mjlab.sim.Simulation"]
        SensorBase["mjlab.sensor.Sensor"]
    end

    Robot -.-> Entity
    World -.-> Scene
    World -.-> Sim
    Brain -.-> Env
    Sensors -.-> SensorBase

    Env --> Scene
    Scene --> Sim
    Scene --> Entity
    Entity --> SensorBase
```

**System Mapping**: This diagram bridges conceptual system components to the primary Python classes that implement them.

Sources: [src/mjlab/envs/manager_based_rl_env.py:16-40](), [docs/source/api/index.rst:1-20]()

## Core Components

### Entity and Scene API
The Entity system represents physical objects in the simulation. `Entity` objects manage state data through `EntityData` and provide indexing utilities via `EntityIndexing` [docs/source/api/entity.rst:11-15](). The `Scene` class acts as a container that compiles multiple entities into a single MuJoCo model and manages the environment origins [docs/source/api/scene.rst:11-21]().

For details, see [Entity and Scene API](#6.1).

Sources: [docs/source/api/entity.rst:1-46](), [docs/source/api/scene.rst:1-24]()

### Simulation API
The `Simulation` class handles the low-level physics stepping, GPU buffer management, and integration with `mjwarp` [docs/source/api/sim.rst:11-21](). It uses `WarpBridge` to move data between MuJoCo and Warp kernels, and `TorchArray` for interoperability [docs/source/api/sim.rst:34-45]().

For details, see [Simulation API](#6.3).

Sources: [docs/source/api/sim.rst:1-45]()

### Actuator API
`mjlab` supports multiple actuator models, including Ideal PD, DC Motor, and Learned MLP actuators. Built-in MuJoCo actuators are managed via `BuiltinActuatorGroup` for efficient batch processing [docs/source/api/sensor.rst:49-56]().

For details, see [Actuator API](#6.2).

Sources: [docs/source/api/sensor.rst:49-56](), [docs/source/api/index.rst:13]()

### Environment and Task API
The `ManagerBasedRlEnv` is the primary interface for Reinforcement Learning [docs/source/api/envs.rst:11-12](). It uses a suite of managers (Action, Observation, Reward, etc.) to define task logic, returning standard `VecEnvStepReturn` structures [docs/source/api/envs.rst:14-36](). Global configuration is handled via `ManagerBasedRlEnvCfg` [docs/source/api/envs.rst:23-26]().

For details, see [Environment Configuration API](#6.4) and [Task Registry API](#6.5).

Sources: [docs/source/api/envs.rst:1-37](), [src/mjlab/envs/manager_based_rl_env.py:16-40]()

## Data Structures and Utilities

### Space Definitions
To avoid heavy dependencies on `gymnasium` in core simulation code, `mjlab` provides lightweight `Space` classes for defining observation and action shapes [src/mjlab/utils/spaces.py:1-5]().

| Class | Description | Source |
|-------|-------------|--------|
| `Space` | Base class for shape and dtype | [src/mjlab/utils/spaces.py:17-21]() |
| `Box` | Continuous space with bounds | [src/mjlab/utils/spaces.py:25-30]() |
| `Dict` | Container for named subspaces | [src/mjlab/utils/spaces.py:33-37]() |

The `batch_space` function is used to prepend environment dimensions to these spaces for vectorized operation [src/mjlab/utils/spaces.py:51-87]().

Sources: [src/mjlab/utils/spaces.py:1-87]()

### Video Recording
The `VideoRecorder` wrapper provides an integrated way to capture MP4 videos of agent behavior, supporting both `step_trigger` and `episode_trigger` [src/mjlab/utils/wrappers/video_recorder.py:16-41]().

```mermaid
graph LR
    Env["mjlab.envs.ManagerBasedRlEnv"] --> Wrapper["mjlab.utils.wrappers.VideoRecorder"]
    Wrapper --> Trigger{"TriggerFired?"}
    Trigger -- "Yes" --> Record["_record_frame()"]
    Record --> Media["mediapy.write_video()"]
```

**Video Recording Flow**: The `VideoRecorder` intercepts `step()` calls to buffer frames and write videos using `mediapy` [src/mjlab/utils/wrappers/video_recorder.py:85-135](). It points `mediapy` at a bundled `imageio-ffmpeg` binary for consistency [src/mjlab/__init__.py:65-70]().

Sources: [src/mjlab/utils/wrappers/video_recorder.py:1-194](), [src/mjlab/__init__.py:65-70](), [tests/test_video_recorder.py:29-55]()

## Specialized Systems

- **[Sensor API](#6.10)**: Reference for `ContactSensor`, `RayCastSensor`, `CameraSensor`, and `BuiltinSensor` [docs/source/api/sensor.rst:11-28]().
- **[Terrain API](#6.8)**: Documentation for `TerrainGenerator` and procedural terrain configuration [docs/source/api/index.rst:16]().
- **[Events and MDP API](#6.9)**: API for reset functions, randomization, and reward terms [docs/source/api/index.rst:17]().
- **[Viewer API](#6.7)**: Reference for `ViserPlayViewer` and interactive debugging tools [docs/source/api/index.rst:18]().
- **[Training and Execution API](#6.6)**: Documentation for CLI arguments via `TYRO_FLAGS` and runner interfaces [src/mjlab/__init__.py:22-33]().

Sources: [docs/source/api/index.rst:6-20](), [src/mjlab/__init__.py:22-33]()

---

# Page: Entity and Scene API

# Entity and Scene API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/entity/index.rst](docs/source/entity/index.rst)
- [docs/source/entity/per_world_mesh.rst](docs/source/entity/per_world_mesh.rst)
- [src/mjlab/entity/__init__.py](src/mjlab/entity/__init__.py)
- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/entity/variants.py](src/mjlab/entity/variants.py)
- [src/mjlab/scene/scene.py](src/mjlab/scene/scene.py)
- [src/mjlab/utils/spec.py](src/mjlab/utils/spec.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_scene.py](tests/test_scene.py)
- [tests/test_variants.py](tests/test_variants.py)

</details>



This page documents the core Entity and Scene API, which provides the foundational abstractions for representing physical objects and composing simulation environments in mjlab.

**Scope**: This page covers `Entity`, `EntityCfg`, `EntityData`, `EntityIndexing`, `Scene`, and `SceneCfg`. For actuator-related APIs, see [Actuator API](). For manager-based environment configuration, see [Environment Configuration API]().

---

## Overview

The Entity and Scene system implements a two-phase initialization pattern where configuration objects are declarative specifications that get compiled into runtime instances.

### Entity and Scene Lifecycle

The diagram below maps the transition from configuration (Natural Language/User Space) to runtime instances (Code Entity Space).

| User Space Concept | Code Entity | Implementation Detail |
| :--- | :--- | :--- |
| **Asset Config** | `EntityCfg` | Stores `spec_fn` and `init_state`. [src/mjlab/entity/entity.py:70-109]() |
| **Entity Instance** | `Entity` | Manages the `mujoco.MjSpec` lifecycle. [src/mjlab/entity/entity.py:116-144]() |
| **Scene Layout** | `SceneCfg` | Defines `num_envs` and `entities` map. [src/mjlab/scene/scene.py:25-50]() |
| **Physics Engine** | `Simulation` | Holds the compiled `MjModel`. [src/mjlab/sim/sim.py:22-45]() |
| **GPU State** | `EntityData` | Direct access to `mjwarp.Data`. [src/mjlab/entity/data.py:35-48]() |

Title: Configuration to Runtime Lifecycle
```mermaid
graph LR
    EntityCfg["EntityCfg<br/>(Configuration)"]
    Entity["Entity<br/>(Spec Builder)"]
    MjSpec["mujoco.MjSpec<br/>(In-memory Model)"]
    MjModel["mujoco.MjModel<br/>(Compiled Model)"]
    EntityData["EntityData<br/>(Runtime State)"]
    
    SceneCfg["SceneCfg<br/>(Configuration)"]
    Scene["Scene<br/>(Composition)"]
    Simulation["Simulation<br/>(Physics Engine)"]
    
    EntityCfg -->|"build()"| Entity
    Entity -->|"spec property"| MjSpec
    Entity -->|"compile()"| MjModel
    Entity -->|"initialize()"| EntityData
    
    SceneCfg -->|"Scene(cfg)"| Scene
    Scene -->|"entities dict"| Entity
    Scene -->|"compile()"| MjModel
    MjModel --> Simulation
    Simulation -->|"model, data"| EntityData
```

**Sources**: [src/mjlab/entity/entity.py:1-110](), [src/mjlab/scene/scene.py:1-243](), [src/mjlab/entity/data.py:35-48]()

---

## EntityCfg

`EntityCfg` is a dataclass that declaratively specifies how to build an Entity. It contains the factory function for creating the MuJoCo specification, initial state configuration, actuator configuration, and spec editors.

### EntityCfg Structure

| Field | Type | Description |
|-------|------|-------------|
| `spec_fn` | `Callable[[], mujoco.MjSpec]` | Factory function that returns a MuJoCo spec. [src/mjlab/entity/entity.py:85-87]() |
| `init_state` | `InitialStateCfg` | Initial pose, velocity, and joint configuration. [src/mjlab/entity/entity.py:84]() |
| `articulation` | `EntityArticulationInfoCfg \| None` | Actuator configuration and joint limits. [src/mjlab/entity/entity.py:88]() |
| `sort_actuators` | `bool` | If True, reorders `model.ctrl` to match joint order. [src/mjlab/entity/entity.py:89-93]() |
| `lights` | `tuple[LightCfg, ...]` | Light specifications to add to the entity. [src/mjlab/entity/entity.py:96]() |
| `cameras` | `tuple[CameraCfg, ...]` | Camera specifications to add to the entity. [src/mjlab/entity/entity.py:97]() |
| `textures` | `tuple[TextureCfg, ...]` | Texture specifications to apply. [src/mjlab/entity/entity.py:98]() |
| `materials` | `tuple[MaterialCfg, ...]` | Material specifications to apply. [src/mjlab/entity/entity.py:99]() |
| `collisions` | `tuple[CollisionCfg, ...]` | Collision pair specifications. [src/mjlab/entity/entity.py:101]() |

**Sources**: [src/mjlab/entity/entity.py:70-101]()

### EntityCfg.InitialStateCfg

Specifies the initial state of the entity at environment reset.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `pos` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root position (x, y, z) in world frame. [src/mjlab/entity/entity.py:74]() |
| `rot` | `tuple[float, float, float, float]` | `(1.0, 0.0, 0.0, 0.0)` | Root orientation as quaternion (w, x, y, z). [src/mjlab/entity/entity.py:75]() |
| `lin_vel` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root linear velocity (floating base only). [src/mjlab/entity/entity.py:77]() |
| `ang_vel` | `tuple[float, float, float]` | `(0.0, 0.0, 0.0)` | Root angular velocity (floating base only). [src/mjlab/entity/entity.py:78]() |
| `joint_pos` | `dict[str, float] \| None` | `{".*": 0.0}` | Joint positions by name or regex. [src/mjlab/entity/entity.py:81]() |
| `joint_vel` | `dict[str, float]` | `{".*": 0.0}` | Joint velocities by name or regex. [src/mjlab/entity/entity.py:82]() |

**Notes**:
- For fixed-base entities, `pos` and `rot` are applied to an auto-generated `mocap_base` body via `auto_wrap_fixed_base_mocap`. [src/mjlab/utils/spec.py:151-200]()
- When `joint_pos=None`, the entity uses the model's existing keyframe. [src/mjlab/entity/entity.py:80-81]()

**Sources**: [src/mjlab/entity/entity.py:72-84](), [src/mjlab/utils/spec.py:151-200]()

---

## Entity

The `Entity` class represents a physical object in the simulation. It builds a MuJoCo specification from configuration and manages actuators.

### Entity Type Matrix

Entities are categorized along two dimensions based on their base and articulation.

| Type | Example | `is_fixed_base` | `is_articulated` | `is_actuated` |
| :--- | :--- | :--- | :--- | :--- |
| **Fixed Non-articulated** | Table, wall | `True` | `False` | `False` |
| **Fixed Articulated** | Robot arm | `True` | `True` | `True/False` |
| **Floating Non-articulated** | Box, mug | `False` | `False` | `False` |
| **Floating Articulated** | Humanoid | `False` | `True` | `True/False` |

**Sources**: [src/mjlab/entity/entity.py:117-145](), [tests/test_entity.py:173-221]()

### Entity Initialization Flow

**Phase 1: Construction (Spec Building)**
During `__init__`, the entity builds the `mujoco.MjSpec`.

Title: Spec Building Phase
```mermaid
graph TB
    Init["Entity.__init__(cfg)"]
    LoadSpec["_build_spec()<br/>auto_wrap_fixed_base_mocap"]
    DetectJoints["_identify_joints()<br/>Find free_joint"]
    ApplyEditors["_apply_spec_editors()<br/>lights, cameras, materials"]
    AddActuators["_add_actuators()<br/>Create Actuator instances"]
    AddKeyframe["_add_initial_state_keyframe()"]
    
    Init --> LoadSpec
    LoadSpec --> DetectJoints
    DetectJoints --> ApplyEditors
    ApplyEditors --> AddActuators
    AddActuators --> AddKeyframe
```

**Sources**: [src/mjlab/entity/entity.py:147-156](), [src/mjlab/utils/spec.py:151-200]()

**Phase 2: Runtime Initialization**
During `initialize()`, the entity maps spec elements to global indices in the compiled model.

Title: Runtime Initialization Phase
```mermaid
graph TB
    Initialize["Entity.initialize()"]
    ComputeIndexing["_compute_indexing()<br/>Create EntityIndexing"]
    InitActuators["Actuator.initialize()"]
    ProcessBuiltin["BuiltinActuatorGroup.process()"]
    CreateEntityData["self._data = EntityData(...)"]
    
    Initialize --> ComputeIndexing
    ComputeIndexing --> InitActuators
    InitActuators --> ProcessBuiltin
    ProcessBuiltin --> CreateEntityData
```

**Sources**: [src/mjlab/entity/entity.py:424-469]()

---

## Heterogeneous Worlds and Mesh Variants

mjlab supports running a single batched simulation where different environments use different mesh assets for the same logical entity. This is managed via `VariantEntityCfg`.

### Variant Realization Pattern

The system uses a template model with "slots" that are filled with variant-specific data at runtime.

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Variant Config** | `VariantEntityCfg` | Defines the mapping of variants to worlds. [src/mjlab/entity/variants.py:96-110]() |
| **Slot Identity** | `SlotKey` | Uniquely identifies a mesh slot by `(body_path, role, ordinal)`. [src/mjlab/entity/variants.py:150-156]() |
| **Warp Realization** | `build_variant_model` | Produces per-world `geom_dataid` and physics fields. [src/mjlab/entity/variants.py:19-26]() |

Title: Mesh Variant Data Flow
```mermaid
graph TD
    V_Cfg["VariantEntityCfg<br/>(variants, assignment)"]
    Merge["build_merged_variant_spec"]
    Metadata["VariantMetadata<br/>(Slot mapping)"]
    Template["Template MjSpec<br/>(mjlab/pad/ geoms)"]
    
    Build["build_variant_model"]
    WarpModel["mjwarp.Model<br/>(Heterogeneous)"]
    
    V_Cfg --> Merge
    Merge --> Metadata
    Merge --> Template
    Metadata --> Build
    Template -->|"Scene.compile()"| Build
    Build --> WarpModel
```

**Sources**: [src/mjlab/entity/variants.py:1-110](), [docs/source/entity/per_world_mesh.rst:1-115]()

---

## EntityData

`EntityData` provides structured access to an entity's runtime state. It reads from GPU tensors (`mjwarp.Data`).

### Key Properties

| Property | Frame | Description |
| :--- | :--- | :--- |
| `root_link_pose_w` | World | Position (3) + Quaternion (4). [src/mjlab/entity/data.py:369-371]() |
| `root_link_vel_w` | World | Linear (3) + Angular (3) velocity. [src/mjlab/entity/data.py:382-388]() |
| `root_com_pos_w` | World | Center of Mass position. [src/mjlab/entity/data.py:392-394]() |
| `joint_pos` | - | Joint positions (entity-local). [src/mjlab/entity/data.py:333-335]() |
| `joint_vel` | - | Joint velocities (entity-local). [src/mjlab/entity/data.py:337-339]() |
| `projected_gravity_b` | Body | Gravity vector in root body frame. [src/mjlab/entity/data.py:501-506]() |

### Write Methods
- `write_root_pose(pose, env_ids)`: [src/mjlab/entity/data.py:95-104]()
- `write_root_velocity(velocity, env_ids)`: Converts world-frame angular velocity to body-frame for MuJoCo. [src/mjlab/entity/data.py:105-117]()
- `write_root_com_velocity(velocity, env_ids)`: Adjusts for COM offset using `body_ipos`. [src/mjlab/entity/data.py:118-134]()

**Note**: Read properties require `sim.forward()` to be called after any writes to ensure derived quantities (like world-frame velocities) are updated. [src/mjlab/entity/data.py:38-42]()

**Sources**: [src/mjlab/entity/data.py:35-531](), [tests/test_entity_data.py:68-154]()

---

## Scene

The `Scene` class composes multiple entities, terrain, and sensors into a unified simulation environment.

### Scene Configuration

`SceneCfg` defines the layout and content of the parallel environments.

| Field | Description |
| :--- | :--- |
| `num_envs` | Number of parallel worlds. [src/mjlab/scene/scene.py:28]() |
| `env_spacing` | Distance between environment origins. [src/mjlab/scene/scene.py:31]() |
| `entities` | Dict mapping names to `EntityCfg`. [src/mjlab/scene/scene.py:37]() |
| `terrain` | Optional `TerrainEntityCfg`. [src/mjlab/scene/scene.py:34]() |

### Scene Methods

- `initialize(mj_model, model, data)`: Propagates initialization to all entities and sensors. [src/mjlab/scene/scene.py:162-175]()
- `reset(env_ids)`: Resets all entities and sensors. [src/mjlab/scene/scene.py:190-194]()
- `write_data_to_sim()`: Flushes actuator targets and entity state to the simulation data. [src/mjlab/scene/scene.py:202-204]()
- `write(output_dir, zip)`: Exports the scene XML and assets (meshes) to disk. [src/mjlab/scene/scene.py:74-86]()

**Sources**: [src/mjlab/scene/scene.py:25-243](), [tests/test_scene.py:133-184]()

---

# Page: Actuator API

# Actuator API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actuators.rst](docs/source/actuators.rst)
- [docs/source/api/actuator.rst](docs/source/api/actuator.rst)
- [docs/source/migration_isaac_lab.rst](docs/source/migration_isaac_lab.rst)
- [src/mjlab/actuator/__init__.py](src/mjlab/actuator/__init__.py)
- [src/mjlab/actuator/actuator.py](src/mjlab/actuator/actuator.py)
- [src/mjlab/actuator/builtin_actuator.py](src/mjlab/actuator/builtin_actuator.py)
- [src/mjlab/actuator/builtin_group.py](src/mjlab/actuator/builtin_group.py)
- [src/mjlab/actuator/dc_actuator.py](src/mjlab/actuator/dc_actuator.py)
- [src/mjlab/actuator/fused_group.py](src/mjlab/actuator/fused_group.py)
- [src/mjlab/actuator/learned_actuator.py](src/mjlab/actuator/learned_actuator.py)
- [src/mjlab/actuator/pd_actuator.py](src/mjlab/actuator/pd_actuator.py)
- [src/mjlab/actuator/xml_actuator.py](src/mjlab/actuator/xml_actuator.py)
- [src/mjlab/envs/mdp/dr/actuator.py](src/mjlab/envs/mdp/dr/actuator.py)
- [src/mjlab/rl/exporter_utils.py](src/mjlab/rl/exporter_utils.py)
- [tests/test_actuator_builtin_group.py](tests/test_actuator_builtin_group.py)
- [tests/test_builtin_dcmotor_actuator.py](tests/test_builtin_dcmotor_actuator.py)
- [tests/test_builtin_group.py](tests/test_builtin_group.py)
- [tests/test_builtin_pd_actuator.py](tests/test_builtin_pd_actuator.py)
- [tests/test_encoder_bias.py](tests/test_encoder_bias.py)
- [tests/test_fused_group.py](tests/test_fused_group.py)
- [tests/test_learned_actuator.py](tests/test_learned_actuator.py)
- [tests/test_rl_exporter.py](tests/test_rl_exporter.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)

</details>



This page provides complete API reference documentation for the actuator system in mjlab. For conceptual overview and usage patterns, see [Actuator System](#3.4). For practical examples of configuring actuators in tasks, see [Creating Custom Tasks](#4.3).

The actuator API defines interfaces for converting high-level control commands (position, velocity, effort targets) into low-level control signals for MuJoCo simulation. The system supports custom actuator models (PD, DC motor, learned MLP), wrappers around MuJoCo's built-in actuators, and optimized batch processing for native types.

---

## Core Types and Base Classes

### TransmissionType

An enum defining how actuators transmit force to the simulation.

[src/mjlab/actuator/actuator.py:26-31]()

| Value | Description |
|-------|-------------|
| `JOINT` | Actuator acts directly on joints (most common) |
| `TENDON` | Actuator acts through tendons |
| `SITE` | Actuator applies force at sites |

**Sources:** [src/mjlab/actuator/actuator.py:26-31]()

---

### ActuatorCfg

Abstract base configuration class for all actuators.

[src/mjlab/actuator/actuator.py:34-129]()

#### Configuration Fields

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `target_names_expr` | `tuple[str, ...]` | Required | Target names or regex patterns to match joints/tendons/sites |
| `transmission_type` | `TransmissionType` | `JOINT` | How actuator transmits force |
| `armature` | `float \| None` | `None` | Reflected rotor inertia (None preserves XML) |
| `frictionloss` | `float \| None` | `None` | Dry friction force limit (None preserves XML) |
| `viscous_damping` | `float \| None` | `None` | Passive viscous damping coefficient |
| `delay_min_lag` | `int` | `0` | Minimum command delay in physics steps |
| `delay_max_lag` | `int` | `0` | Maximum command delay in physics steps |

#### Abstract Method

| Method | Returns | Description |
|--------|---------|-------------|
| `build(entity, target_ids, target_names)` | `Actuator` | Instantiate actuator for given targets |

**Notes:**
- `armature`, `frictionloss`, and `viscous_damping` are not supported for `SITE` transmission [src/mjlab/actuator/actuator.py:96-105]().
- Delay parameters model communication and bus latency between policy and motor [src/mjlab/actuator/actuator.py:67-74]().

**Sources:** [src/mjlab/actuator/actuator.py:34-129]()

---

### ActuatorCmd

Data structure containing command targets and current state for actuator computation.

[src/mjlab/actuator/actuator.py:132-149]()

#### Fields

All fields are tensors with shape `(num_envs, num_targets)`.

| Field | Type | Description |
|-------|------|-------------|
| `position_target` | `torch.Tensor` | Desired positions (joint angles, tendon lengths, or site positions) |
| `velocity_target` | `torch.Tensor` | Desired velocities |
| `effort_target` | `torch.Tensor` | Feedforward effort (torques or forces) |
| `pos` | `torch.Tensor` | Current positions |
| `vel` | `torch.Tensor` | Current velocities |

**Sources:** [src/mjlab/actuator/actuator.py:132-149]()

---

### Actuator

Abstract base class for all actuator implementations.

[src/mjlab/actuator/actuator.py:180-264]()

#### Properties

| Property | Type | Description |
|----------|------|-------------|
| `target_ids` | `torch.Tensor` | Local indices of controlled targets [src/mjlab/actuator/actuator.py:202-206]() |
| `target_names` | `list[str]` | Names of controlled targets [src/mjlab/actuator/actuator.py:208-211]() |
| `transmission_type` | `TransmissionType` | Transmission type [src/mjlab/actuator/actuator.py:213-216]() |
| `ctrl_ids` | `torch.Tensor` | Local indices of control inputs within the entity [src/mjlab/actuator/actuator.py:218-222]() |
| `global_ctrl_ids` | `torch.Tensor` | Global indices of control inputs in MuJoCo model [src/mjlab/actuator/actuator.py:224-228]() |
| `command_field` | `CommandField` | Primary command field (position, velocity, effort) [src/mjlab/actuator/actuator.py:193-200]() |

#### Standard Methods

| Method | Parameters | Description |
|--------|------------|-------------|
| `edit_spec` | `spec: MjSpec, target_names: list[str]` | Add actuators to MjSpec [src/mjlab/actuator/actuator.py:233-235]() |
| `initialize` | `mj_model, model, data, device` | Initialize after compilation [src/mjlab/actuator/actuator.py:237-251]() |
| `compute` | `cmd: ActuatorCmd` | Compute control signals from command [src/mjlab/actuator/actuator.py:261-264]() |
| `reset` | `env_ids` | Reset actuator state (e.g. delay buffers) [src/mjlab/actuator/actuator.py:253-259]() |

**Sources:** [src/mjlab/actuator/actuator.py:180-264]()

---

## Actuator Type Hierarchy

Actuator Logic to Code Entity Space:
```mermaid
classDiagram
    class ActuatorCfg {
        <<abstract>>
        +target_names_expr: tuple[str]
        +transmission_type: TransmissionType
        +delay_max_lag: int
        +build() Actuator
    }
    
    class Actuator {
        <<abstract>>
        +target_ids: Tensor
        +ctrl_ids: Tensor
        +edit_spec(spec, target_names)
        +compute(cmd) Tensor
    }
    
    class IdealPdActuatorCfg {
        +stiffness: float
        +damping: float
        +effort_limit: float
    }
    
    class IdealPdActuator {
        +stiffness: Tensor
        +damping: Tensor
        +set_gains(env_ids, kp, kd)
    }
    
    class DcMotorActuatorCfg {
        +saturation_effort: float
        +velocity_limit: float
    }
    
    class DcMotorActuator {
        +saturation_effort: Tensor
        +velocity_limit_motor: Tensor
    }

    class LearnedMlpActuatorCfg {
        +network_file: str
        +history_length: int
    }

    class LearnedMlpActuator {
        +network: ScriptModule
        +history_buffers: CircularBuffer
    }
    
    class BuiltinPositionActuatorCfg {
        +stiffness: float
        +damping: float
    }
    
    class XmlActuatorCfg {
        +command_field: CommandField
    }
    
    ActuatorCfg <|-- IdealPdActuatorCfg
    IdealPdActuatorCfg <|-- DcMotorActuatorCfg
    DcMotorActuatorCfg <|-- LearnedMlpActuatorCfg
    
    ActuatorCfg <|-- BuiltinPositionActuatorCfg
    ActuatorCfg <|-- XmlActuatorCfg
    
    Actuator <|-- IdealPdActuator
    IdealPdActuator <|-- DcMotorActuator
    DcMotorActuator <|-- LearnedMlpActuator
```

**Sources:** [src/mjlab/actuator/actuator.py:180-264](), [src/mjlab/actuator/pd_actuator.py:36-151](), [src/mjlab/actuator/dc_actuator.py:54-190](), [src/mjlab/actuator/learned_actuator.py:70-209](), [src/mjlab/actuator/builtin_actuator.py:36-280]()

---

## Custom Actuator Implementations

### IdealPdActuator

Ideal PD control actuator implementation. It uses a shared `pd_torque` function to calculate control signals.

[src/mjlab/actuator/pd_actuator.py:52-164]()

#### Control Law
```python
torque = stiffness * (cmd.position_target - cmd.pos) + damping * (cmd.velocity_target - cmd.vel) + cmd.effort_target
output = torch.clamp(torque, -force_limit, force_limit)
```
[src/mjlab/actuator/pd_actuator.py:21-32](), [src/mjlab/actuator/pd_actuator.py:65-68]()

#### Key Methods
- `set_gains(env_ids, kp, kd)`: Update PD gains per environment [src/mjlab/actuator/pd_actuator.py:124-149]().
- `set_effort_limit(env_ids, effort_limit)`: Update force limits per environment [src/mjlab/actuator/pd_actuator.py:150-164]().

**Sources:** [src/mjlab/actuator/pd_actuator.py:21-164]()

---

### DcMotorActuator

DC motor actuator with velocity-based torque saturation.

[src/mjlab/actuator/dc_actuator.py:105-190]()

#### Torque-Speed Model
Implements a linear torque-speed curve where maximum torque is `saturation_effort` (stall torque) at zero velocity and reduces linearly to zero at `velocity_limit` (no-load speed) [src/mjlab/actuator/dc_actuator.py:25-50]().

#### Control Law
Extends `IdealPdActuator` by incorporating the `dc_motor_clip` logic into the `control_law` [src/mjlab/actuator/dc_actuator.py:127-135]().

**Sources:** [src/mjlab/actuator/dc_actuator.py:25-190]()

---

### LearnedMlpActuator

MLP-based learned actuator that captures complex non-linear dynamics and history effects.

[src/mjlab/actuator/learned_actuator.py:70-209]()

#### Configuration
- `network_file`: Path to a TorchScript file containing the trained MLP [src/mjlab/actuator/learned_actuator.py:34-35]().
- `history_length`: Number of previous timesteps to use as input [src/mjlab/actuator/learned_actuator.py:53-58]().

#### Behavior
Maintains `CircularBuffer` instances for history. During `compute`, it stacks history and runs inference. It can also apply a `DcMotorActuator` torque-speed curve if configured [src/mjlab/actuator/learned_actuator.py:145-209]().

**Sources:** [src/mjlab/actuator/learned_actuator.py:34-209]()

---

## MuJoCo Built-in Actuator Wrappers

These actuators use MuJoCo's native implementations created programmatically via `MjSpec` API.

### Builtin Actuators
- **BuiltinPositionActuator**: Creates `<position>` actuators. Returns `position_target` [src/mjlab/actuator/builtin_actuator.py:65-94]().
- **BuiltinPdActuator**: Creates paired `<position>` and `<velocity>` elements for implicit integration stability [src/mjlab/actuator/builtin_actuator.py:135-191]().
- **BuiltinMotorActuator**: Creates `<motor>` actuators. Returns `effort_target` [src/mjlab/actuator/builtin_actuator.py:211-240]().
- **BuiltinVelocityActuator**: Creates `<velocity>` actuators. Returns `velocity_target` [src/mjlab/actuator/builtin_actuator.py:270-299]().

### XmlActuator
Wraps actuators already defined in MJCF/XML files. It auto-detects the `command_field` from the MuJoCo spec element during `edit_spec` [src/mjlab/actuator/xml_actuator.py:46-123]().

**Sources:** [src/mjlab/actuator/builtin_actuator.py:36-299](), [src/mjlab/actuator/xml_actuator.py:1-132]()

---

## Batch Processing System

### BuiltinActuatorGroup

Optimized batch processing for built-in actuators to avoid per-actuator overhead.

[src/mjlab/actuator/builtin_group.py:67-193]()

#### Purpose
Built-in actuators typically have identity `compute()` methods. `BuiltinActuatorGroup` classifies these actuators and performs a single batched `write_ctrl` operation per actuator type [src/mjlab/actuator/builtin_group.py:1-7]().

#### Shared Delay Buffers
Delayed built-in actuators with matching configurations are fused into a shared `DelayBuffer` group to minimize memory and computation overhead [src/mjlab/actuator/builtin_group.py:111-121]().

Builtin Actuator Grouping Logic:
```mermaid
graph TD
    subgraph "BuiltinActuatorGroup.process()"
        Input["List[Actuator]"] --> CheckType{"Is BuiltinActuatorType?"}
        CheckType -- No --> Custom["Custom Actuators"]
        CheckType -- Yes --> CheckDelay{"Has Delay?"}
        CheckDelay -- No --> IndexGroup["Index Groups<br/>(Direct Write)"]
        CheckDelay -- Yes --> FusedGroup["Fused Delay Groups<br/>(Shared Buffer)"]
    end
    
    subgraph "Runtime: apply_controls()"
        IndexGroup --> Write1["data.write_ctrl(target_tensor[ids], ctrl_ids)"]
        FusedGroup --> Buffer["Shared DelayBuffer.append()"]
        Buffer --> Write2["data.write_ctrl(buffer.compute(), ctrl_ids)"]
    end
```

**Sources:** [src/mjlab/actuator/builtin_group.py:1-193]()

---

## Actuator Processing Flow

Actuator Processing to Code Entity Space:
```mermaid
flowchart TD
    subgraph "Entity Compilation"
        Cfg["ActuatorCfg"] --> Build["actuator.build()"]
        Build --> Edit["actuator.edit_spec(spec)"]
        Edit --> Comp["mujoco.MjSpec.compile()"]
    end
    
    subgraph "Entity Initialization"
        Comp --> Init["actuator.initialize()"]
        Init --> Group["BuiltinActuatorGroup.process()"]
    end
    
    subgraph "Simulation Step (write_data_to_sim)"
        Group --> Batch["builtin_group.apply_controls()"]
        Batch --> Direct["Batch Write Ctrl"]
        
        Group --> CustomLoop["for act in custom_actuators:"]
        CustomLoop --> GetCmd["act.get_command()"]
        GetCmd --> Delay["Apply Delay (if configured)"]
        Delay --> Compute["act.compute(cmd)"]
        Compute --> IndivWrite["data.write_ctrl()"]
    end
```

**Sources:** [src/mjlab/actuator/actuator.py:180-264](), [src/mjlab/actuator/builtin_group.py:67-193]()

---

## Summary Table: Actuator Types

| Actuator | Purpose | Key Parameters | Batch Optimized |
|----------|---------|----------------|-----------------|
| `IdealPdActuator` | Standard PD control | `stiffness`, `damping`, `effort_limit` | No |
| `DcMotorActuator` | Realistic motor model | `saturation_effort`, `velocity_limit` | No |
| `LearnedMlpActuator` | Learned dynamics | `network_file`, `history_length` | No |
| `BuiltinPositionActuator` | Native position control | `stiffness`, `damping` | Yes |
| `BuiltinPdActuator` | Stable implicit PD | `stiffness`, `damping` | No |
| `BuiltinMotorActuator` | Native torque control | `effort_limit`, `gear` | Yes |
| `BuiltinVelocityActuator` | Native velocity control | `damping` | Yes |
| `XmlActuator` | Wrap existing XML actuators | `command_field` (optional) | No |

**Sources:** [src/mjlab/actuator/__init__.py:1-63]()

---

# Page: Simulation API

# Simulation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/sim/randomization.py](src/mjlab/sim/randomization.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/sim/sim_data.py](src/mjlab/sim/sim_data.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_sim.py](tests/test_sim.py)
- [tests/test_sim_data.py](tests/test_sim_data.py)

</details>



This page documents the `Simulation` class and its configuration interfaces, which provide GPU-accelerated physics simulation powered by MuJoCo-Warp. The Simulation API handles the low-level physics engine, batched parallel environments, and CUDA graph optimization.

For conceptual explanation of the simulation stack architecture, see [Simulation Stack](#3.1). For higher-level environment orchestration, see [Entity and Scene API](#6.1).

---

## Overview

The Simulation API consists of three primary classes:

| Class | Purpose | File |
|-------|---------|------|
| `Simulation` | GPU-accelerated physics simulation wrapper | [src/mjlab/sim/sim.py:199-199]() |
| `SimulationCfg` | Configuration for simulation parameters | [src/mjlab/sim/sim.py:156-156]() |
| `MujocoCfg` | MuJoCo-specific physics parameters | [src/mjlab/sim/sim.py:98-98]() |

The `Simulation` class wraps MuJoCo-Warp (`mjwarp`) to enable batched simulation of multiple environments on GPU with CUDA graph optimization.

**Simulation Initialization Flow**

```mermaid
graph TB
    MjModel["mujoco.MjModel<br/>(compiled scene)"]
    SimCfg["SimulationCfg<br/>nconmax, njmax, broadphase"]
    MujoCfg["MujocoCfg<br/>timestep, integrator, solver"]
    
    Simulation["Simulation.__init__()"]
    
    ApplyCfg["Apply MujocoCfg<br/>to mj_model"]
    CreateData["Create mujoco.MjData"]
    Forward["mujoco.mj_forward()"]
    
    PutModel["mjwarp.put_model()<br/>→ wp_model"]
    PutData["mjwarp.put_data()<br/>→ wp_data (batched)"]
    
    ModelBridge["WarpBridge(_wp_model)<br/>→ self.model"]
    DataBridge["WarpBridge(_wp_data)<br/>→ self.data"]
    
    CreateGraph["create_graph()<br/>CUDA graph capture"]
    NanGuard["NanGuard initialization"]
    
    SimCfg --> Simulation
    MjModel --> Simulation
    Simulation --> ApplyCfg
    MujoCfg --> ApplyCfg
    ApplyCfg --> CreateData
    CreateData --> Forward
    Forward --> PutModel
    PutModel --> PutData
    SimCfg --> PutData
    PutData --> ModelBridge
    PutData --> DataBridge
    ModelBridge --> CreateGraph
    CreateGraph --> NanGuard
```

**Sources:** [src/mjlab/sim/sim.py:221-271]()

---

## Configuration Classes

### MujocoCfg

`MujocoCfg` controls MuJoCo physics engine parameters. All settings are applied to the compiled `mujoco.MjModel` via the `apply()` method.

**Key Configuration Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `timestep` | `float` | `0.002` | Physics timestep in seconds |
| `integrator` | `"euler"` \| `"implicitfast"` | `"implicitfast"` | Integration method |
| `solver` | `"newton"` \| `"cg"` \| `"pgs"` | `"newton"` | Constraint solver algorithm |
| `iterations` | `int` | `100` | Maximum solver iterations |
| `tolerance` | `float` | `1e-8` | Solver convergence tolerance |
| `ls_iterations` | `int` | `50` | Line search iterations |
| `ls_tolerance` | `float` | `0.01` | Line search tolerance |
| `ccd_iterations` | `int` | `50` | Continuous collision detection iterations |
| `cone` | `"pyramidal"` \| `"elliptic"` | `"pyramidal"` | Friction cone type |
| `impratio` | `float` | `1.0` | Ratio of friction-to-normal constraint impedance |
| `gravity` | `tuple[float, float, float]` | `(0, 0, -9.81)` | Gravity vector (m/s²) |
| `jacobian` | `"auto"` \| `"dense"` \| `"sparse"` | `"auto"` | Jacobian computation mode |
| `disableflags` | `tuple[str, ...]` | `()` | MuJoCo option disable flags |
| `enableflags` | `tuple[str, ...]` | `()` | MuJoCo option enable flags |

**Configuration Application**

```mermaid
graph LR
    MujocoCfg["MujocoCfg"]
    Apply["apply(model)"]
    MjModel["mujoco.MjModel"]
    MjOpt["model.opt<br/>(mjOption)"]
    
    Maps["_INTEGRATOR_MAP<br/>_SOLVER_MAP<br/>_CONE_MAP<br/>_JACOBIAN_MAP"]
    
    MujocoCfg --> Apply
    Apply --> MjModel
    MjModel --> MjOpt
    Maps --> Apply
```

The `apply()` method converts string literals to MuJoCo enums using predefined mapping dictionaries [src/mjlab/sim/sim.py:53-70]() and sets all parameters on `model.opt` [src/mjlab/sim/sim.py:127-152]().

**Sources:** [src/mjlab/sim/sim.py:98-152](), [tests/test_sim.py:45-87]()

### SimulationCfg

`SimulationCfg` controls MuJoCo-Warp specific settings and allocates memory for batched simulation.

**Key Configuration Parameters**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `nconmax` | `int \| None` | `None` | Max contacts per world (heuristic if None) |
| `njmax` | `int \| None` | `None` | Max constraints per world (heuristic if None) |
| `broadphase` | `"nxn"` \| `"sap_tile"` \| `"sap_segmented"` | `None` | Broadphase collision algorithm |
| `broadphase_filter` | `tuple[str, ...]` | `None` | Filters (plane, sphere, aabb, obb) |
| `contact_sensor_maxmatch` | `int` | `64` | Max sensor matches per contact |
| `mujoco` | `MujocoCfg` | `MujocoCfg()` | Nested MuJoCo configuration |
| `nan_guard` | `NanGuardCfg` | `NanGuardCfg()` | NaN detection configuration |

**Memory Allocation and Collision Settings**

- **`nconmax`**: Contacts exist in large heterogeneous arrays: one world may have more than `nconmax` contacts, but the average must fit within allocation [src/mjlab/sim/sim.py:157-161]().
- **`njmax`**: Constraint arrays are batched by world: no world may have more than `njmax` constraints [src/mjlab/sim/sim.py:162-166]().
- **`broadphase`**: Allows overriding the default MuJoCo Warp collision algorithm [src/mjlab/sim/sim.py:168-169]().
- **`ls_parallel`**: This parameter is **deprecated** and ignored as of MuJoCo Warp 3.10 [src/mjlab/sim/sim.py:180-186]().

**Sources:** [src/mjlab/sim/sim.py:156-197]()

---

## Simulation Class

### Initialization

```python
Simulation(num_envs: int, cfg: SimulationCfg, model: mujoco.MjModel, device: str)
```

**Parameters:**
- `num_envs`: Number of parallel environments to simulate [src/mjlab/sim/sim.py:223-223]()
- `cfg`: Simulation configuration [src/mjlab/sim/sim.py:224-224]()
- `model`: Compiled MuJoCo model [src/mjlab/sim/sim.py:225-225]()
- `device`: Device string (e.g., `"cuda:0"`) [src/mjlab/sim/sim.py:226-226]()

**Initialization Steps:**

1. Apply `MujocoCfg` to `mj_model` [src/mjlab/sim/sim.py:242-242]().
2. Create single `mujoco.MjData` and run initial forward pass [src/mjlab/sim/sim.py:243-244]().
3. Upload model to Warp via `mjwarp.put_model()` [src/mjlab/sim/sim.py:248-248]().
4. Apply Warp-only settings (broadphase, etc.) to `wp_model.opt` [src/mjlab/sim/sim.py:249-249]().
5. Upload data to Warp via `mjwarp.put_data()` with `nworld=num_envs` [src/mjlab/sim/sim.py:252-258]().
6. Create `WarpBridge` wrappers for tensor access [src/mjlab/sim/sim.py:263-264]().
7. Capture CUDA graphs if GPU is available [src/mjlab/sim/sim.py:269-269]().
8. Initialize `NanGuard` for NaN detection [src/mjlab/sim/sim.py:271-271]().

**Sources:** [src/mjlab/sim/sim.py:221-271]()

### Properties

The `Simulation` class exposes both native MuJoCo objects and bridge objects for data access:

| Property | Type | Description |
|----------|------|-------------|
| `mj_model` | `mujoco.MjModel` | CPU MuJoCo model (single instance) |
| `mj_data` | `mujoco.MjData` | CPU MuJoCo data (single instance) |
| `wp_model` | `mjwarp.Model` | Warp model (GPU) |
| `wp_data` | `mjwarp.Data` | Warp data (batched, GPU) |
| `model` | `ModelBridge` | Tensor interface to `wp_model` |
| `data` | `DataBridge` | Tensor interface to `wp_data` |
| `num_envs` | `int` | Number of parallel environments |
| `device` | `str` | Device string |
| `wp_device` | `wp.Device` | Warp device object |
| `use_cuda_graph` | `bool` | Whether CUDA graphs are enabled |
| `nan_guard` | `NanGuard` | NaN detection utility |

**Bridge Objects**

The `model` and `data` properties return `WarpBridge` instances that provide PyTorch tensor views of MuJoCo-Warp data. Type aliases provide IDE support [src/mjlab/sim/sim.py:24-31]():

```python
if TYPE_CHECKING:
  ModelBridge = mjwarp.Model
  DataBridge = mjwarp.Data
else:
  ModelBridge = WarpBridge
  DataBridge = WarpBridge
```

This allows accessing simulation state as PyTorch tensors with zero-copy memory sharing [src/mjlab/sim/sim_data.py:1-5]():

```python
qpos = sim.data.qpos  # torch.Tensor of shape (num_envs, nq)
qvel = sim.data.qvel  # torch.Tensor of shape (num_envs, nv)
ctrl = sim.data.ctrl  # torch.Tensor of shape (num_envs, nu)
```

**Sources:** [src/mjlab/sim/sim.py:291-313](), [src/mjlab/sim/sim_data.py:183-221]()

---

## Simulation Control Methods

### forward()

```python
def forward() -> None
```

Computes forward dynamics for all environments without integrating in time. This evaluates kinematics, inertia, and forces based on the current `qpos` and `qvel`. Uses CUDA graph if available [src/mjlab/sim/sim.py:328-329]().

**When to use:** After modifying `qpos`/`qvel` directly to recompute derived quantities like `xpos` before reading observations [tests/test_sim.py:163-189]().

**Sources:** [src/mjlab/sim/sim.py:326-331]()

### step()

```python
def step() -> None
```

Advances simulation by one physics timestep for all environments. Performs forward dynamics, constraint solving, and time integration. Wrapped with `NanGuard` context manager for automatic NaN detection [src/mjlab/sim/sim.py:335-335]().

Uses CUDA graph if available [src/mjlab/sim/sim.py:336-337]().

**Sources:** [src/mjlab/sim/sim.py:333-339]()

### reset()

```python
def reset(env_ids: torch.Tensor | None = None) -> None
```

Resets simulation data to initial state for specified environments.

**Parameters:**
- `env_ids`: Tensor of environment indices to reset. If `None`, resets all environments [src/mjlab/sim/sim.py:341-341]().

**Behavior:**
- Sets `qpos`, `qvel` to initial values [tests/test_sim.py:114-136]().
- Zeros `qacc_warmstart` (warm-start accelerations).
- Uses `mjwarp.reset_data()` with boolean mask [src/mjlab/sim/sim.py:351-352]().

Uses CUDA graph if available [src/mjlab/sim/sim.py:349-350]().

**Implementation details:**

```mermaid
graph TB
    Reset["reset(env_ids)"]
    CheckIds{"env_ids<br/>is None?"}
    FillTrue["reset_mask.fill_(True)"]
    FillFalse["reset_mask.fill_(False)<br/>reset_mask[env_ids] = True"]
    Graph{"use_cuda_graph?"}
    LaunchGraph["wp.capture_launch(reset_graph)"]
    DirectCall["mjwarp.reset_data(...)"]
    
    Reset --> CheckIds
    CheckIds -->|Yes| FillTrue
    CheckIds -->|No| FillFalse
    FillTrue --> Graph
    FillFalse --> Graph
    Graph -->|Yes| LaunchGraph
    Graph -->|No| DirectCall
```

**Sources:** [src/mjlab/sim/sim.py:341-352](), [tests/test_sim.py:139-161]()

---

## CUDA Graph Optimization

`Simulation` captures CUDA graphs for `step()`, `forward()`, and `reset()` operations to eliminate CPU overhead from repeated kernel dispatches [src/mjlab/sim/sim.py:202-209]().

**Important:** Captured graphs hold pointers to GPU arrays. If arrays are replaced (e.g., via `expand_model_fields()`), `create_graph()` must be called to re-capture graphs with new memory addresses [src/mjlab/sim/sim.py:210-219]().

**Graph Creation**

```mermaid
graph TB
    Init["Simulation.__init__()"]
    CheckCuda{"wp_device.is_cuda<br/>AND<br/>mempool_enabled?"}
    SetFlag["use_cuda_graph = True"]
    CreateGraph["create_graph()"]
    
    CaptureStep["wp.ScopedCapture()<br/>mjwarp.step()"]
    CaptureForward["wp.ScopedCapture()<br/>mjwarp.forward()"]
    CaptureReset["wp.ScopedCapture()<br/>mjwarp.reset_data()"]
    
    StepGraph["self.step_graph"]
    ForwardGraph["self.forward_graph"]
    ResetGraph["self.reset_graph"]
    
    Init --> CheckCuda
    CheckCuda -->|No| End["use_cuda_graph = False"]
    CheckCuda -->|Yes| SetFlag
    SetFlag --> CreateGraph
    CreateGraph --> CaptureStep
    CaptureStep --> StepGraph
    CreateGraph --> CaptureForward
    CaptureForward --> ForwardGraph
    CreateGraph --> CaptureReset
    CaptureReset --> ResetGraph
```

**Sources:** [src/mjlab/sim/sim.py:266-289]()

---

## Domain Randomization Support

### expand_model_fields()

```python
def expand_model_fields(fields: tuple[str, ...]) -> None
```

Expands model fields to support per-environment parameters for domain randomization. This converts 1D model constants into per-world arrays [src/mjlab/sim/randomization.py:20-24]().

**Parameters:**
- `fields`: Tuple of field names to expand (e.g., `("geom_friction", "body_mass")`) [src/mjlab/sim/sim.py:317-317]().

**Behavior:**
1. Validates that fields exist in `mj_model` [src/mjlab/sim/sim.py:319-321]().
2. Calls the module-level `expand_model_fields()` to replace model arrays [src/mjlab/sim/sim.py:323-323]().
3. Clears bridge cache and re-captures CUDA graphs to point to new memory addresses [src/mjlab/sim/sim.py:324-325]().

**Sources:** [src/mjlab/sim/sim.py:317-325](), [src/mjlab/sim/randomization.py:20-57]()

---

## NaN Guard Integration

The `Simulation` class integrates `NanGuard` for automatic NaN detection during physics simulation.

**NaN Detection Flow**

```mermaid
graph LR
    Step["sim.step()"]
    Watch["nan_guard.watch(data)"]
    MjStep["mjwarp.step()"]
    Check["Check for NaNs"]
    Raise["Raise RuntimeError"]
    
    Step --> Watch
    Watch --> MjStep
    MjStep --> Check
    Check -->|NaN detected| Raise
    Check -->|OK| Return["Return"]
```

The `nan_guard.watch()` context manager [src/mjlab/sim/sim.py:335-335]() monitors specified data fields and raises an exception if NaNs are detected.

**Sources:** [src/mjlab/sim/sim.py:271-271](), [src/mjlab/sim/sim.py:335-335]()

---

## Type Aliases and Bridge System

The bridge system provides a clean PyTorch tensor interface to MuJoCo-Warp data structures:

**Bridge Architecture**

```mermaid
graph TB
    WpModel["mjwarp.Model<br/>(Warp C++ struct)"]
    WpData["mjwarp.Data<br/>(Warp C++ struct)"]
    
    ModelBridge["WarpBridge(wp_model)<br/>Tensor view wrapper"]
    DataBridge["WarpBridge(wp_data)<br/>Tensor view wrapper"]
    
    Tensors["PyTorch Tensors<br/>qpos, qvel, ctrl, xpos, ..."]
    
    WpModel --> ModelBridge
    WpData --> DataBridge
    DataBridge --> Tensors
    
    Properties["sim.model<br/>sim.data"]
    
    ModelBridge --> Properties
    DataBridge --> Properties
```

The `WarpBridge` class (defined in `src/mjlab/sim/sim_data.py`) provides `__getattr__` magic to automatically convert Warp arrays to `TorchArray` objects with proper shapes and device placement [src/mjlab/sim/sim_data.py:202-221]().

**Sources:** [src/mjlab/sim/sim.py:24-31](), [src/mjlab/sim/sim_data.py:183-221]()

---

# Page: Environment Configuration API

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

# Page: Task Registry API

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

# Page: Training and Execution API

# Training and Execution API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/mjlab/__init__.py](src/mjlab/__init__.py)
- [src/mjlab/rl/config.py](src/mjlab/rl/config.py)
- [src/mjlab/rl/runner.py](src/mjlab/rl/runner.py)
- [src/mjlab/scripts/csv_to_npz.py](src/mjlab/scripts/csv_to_npz.py)
- [src/mjlab/scripts/demo.py](src/mjlab/scripts/demo.py)
- [src/mjlab/scripts/play.py](src/mjlab/scripts/play.py)
- [src/mjlab/scripts/train.py](src/mjlab/scripts/train.py)
- [src/mjlab/tasks/tracking/config/g1/rl_cfg.py](src/mjlab/tasks/tracking/config/g1/rl_cfg.py)
- [src/mjlab/tasks/tracking/rl/runner.py](src/mjlab/tasks/tracking/rl/runner.py)
- [src/mjlab/tasks/velocity/config/g1/rl_cfg.py](src/mjlab/tasks/velocity/config/g1/rl_cfg.py)
- [src/mjlab/tasks/velocity/config/go1/rl_cfg.py](src/mjlab/tasks/velocity/config/go1/rl_cfg.py)
- [src/mjlab/tasks/velocity/rl/runner.py](src/mjlab/tasks/velocity/rl/runner.py)
- [src/mjlab/utils/os.py](src/mjlab/utils/os.py)
- [src/mjlab/utils/spaces.py](src/mjlab/utils/spaces.py)
- [src/mjlab/utils/wrappers/__init__.py](src/mjlab/utils/wrappers/__init__.py)
- [src/mjlab/utils/wrappers/video_recorder.py](src/mjlab/utils/wrappers/video_recorder.py)
- [tests/test_runner.py](tests/test_runner.py)
- [tests/test_video_recorder.py](tests/test_video_recorder.py)

</details>



This page documents the API for training and evaluating RL policies in mjlab. It covers the primary entry points in `train.py` and `play.py`, their configuration dataclasses, and the execution flow for single-GPU and multi-GPU training scenarios.

For information about the underlying task system that these scripts operate on, see [Task Registry API (6.5)](./6.5). For practical usage guides, see [Training Workflows (4.1)](./4.1) and [Evaluation and Playback (4.6)](./4.6).

---

## Training API

The training API is implemented in [src/mjlab/scripts/train.py]() and provides three main components: the `TrainConfig` dataclass for configuration, `launch_training()` for orchestrating execution, and `run_train()` for the actual training loop.

### TrainConfig

The `TrainConfig` dataclass defines all parameters for a training run:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `env` | `ManagerBasedRlEnvCfg` | (required) | Environment configuration [src/mjlab/scripts/train.py:27]() |
| `agent` | `RslRlBaseRunnerCfg` | (required) | RL runner configuration [src/mjlab/scripts/train.py:28]() |
| `registry_name` | `str \| None` | `None` | W&B motion registry name (for tracking tasks) [src/mjlab/scripts/train.py:29]() |
| `video` | `bool` | `False` | Enable video recording during training [src/mjlab/scripts/train.py:30]() |
| `video_length` | `int` | `200` | Length of recorded videos in steps [src/mjlab/scripts/train.py:31]() |
| `video_interval` | `int` | `2000` | Record video every N steps [src/mjlab/scripts/train.py:32]() |
| `enable_nan_guard` | `bool` | `False` | Enable NaN detection and debugging [src/mjlab/scripts/train.py:33]() |
| `log_root` | `str` | `"logs/rsl_rl"` | Root directory for experiment logs [src/mjlab/scripts/train.py:34]() |
| `wandb_run_path` | `str \| None` | `None` | W&B run path for checkpoint loading [src/mjlab/scripts/train.py:37]() |
| `gpu_ids` | `list[int] \| Literal["all"] \| None` | `[0]` | GPU indices to use for training [src/mjlab/scripts/train.py:40]() |

**Factory Method:**

```python
TrainConfig.from_task(task_id: str) -> TrainConfig
```

Creates a `TrainConfig` by loading the environment and RL configurations from the task registry via `load_env_cfg` and `load_rl_cfg` [src/mjlab/scripts/train.py:42-46]().

**Sources:** [src/mjlab/scripts/train.py:25-46]()

---

### launch_training

```python
def launch_training(task_id: str, args: TrainConfig | None = None) -> None
```

The main entry point for training. This function handles:
1. Creating the log directory structure with timestamp [src/mjlab/scripts/train.py:186-190]().
2. GPU selection via `select_gpus()` [src/mjlab/scripts/train.py:193]().
3. Routing to single-GPU or multi-GPU execution paths.
4. Setting environment variables like `MUJOCO_EGL_DEVICE_ID` for workers [src/mjlab/scripts/train.py:59]().

**Multi-GPU Path:** Uses `torchrunx.Launcher` to spawn multiple worker processes, each calling `run_train()` with a unique `LOCAL_RANK` and `RANK` [src/mjlab/scripts/train.py:214-219]().

**Sources:** [src/mjlab/scripts/train.py:182-220]()

---

### run_train

```python
def run_train(task_id: str, cfg: TrainConfig, log_dir: Path) -> None
```

The core training execution function. This function:
1. Detects the execution context (CPU, single-GPU, or distributed worker) [src/mjlab/scripts/train.py:50-62]().
2. Configures device, seed, and rank.
3. Loads motion data for tracking tasks from W&B or local files [src/mjlab/scripts/train.py:78-100]().
4. Creates the `ManagerBasedRlEnv` with optional `VideoRecorder` [src/mjlab/scripts/train.py:110-145]().
5. Loads checkpoints if resuming, supporting local paths via `get_checkpoint_path` or W&B run paths via `get_wandb_checkpoint_path` [src/mjlab/scripts/train.py:117-135]().
6. Instantiates the `runner_cls` (e.g., `MjlabOnPolicyRunner`) and executes `runner.learn()` [src/mjlab/scripts/train.py:153-177]().

**Sources:** [src/mjlab/scripts/train.py:49-180]()

---

### Training Execution Flow

```mermaid
graph TB
    CLI["run_train() [src/mjlab/scripts/train.py]"]
    REGISTRY["Task Registry [src/mjlab/tasks/registry.py]"]
    LAUNCH["launch_training()"]
    SELECT["select_gpus() [src/mjlab/utils/gpu.py]"]
    
    subgraph "Execution Modes"
        DIRECT["run_train() (Single Process)"]
        TRX["torchrunx.Launcher (Distributed)"]
    end
    
    subgraph "Training Loop Components"
        ENV["ManagerBasedRlEnv [src/mjlab/envs/rl_env.py]"]
        WRAP["RslRlVecEnvWrapper [src/mjlab/rl/vecenv_wrapper.py]"]
        RUNNER["MjlabOnPolicyRunner [src/mjlab/rl/runner.py]"]
        PPO["PPO Algorithm [rsl_rl]"]
    end
    
    CLI --> REGISTRY
    REGISTRY --> LAUNCH
    LAUNCH --> SELECT
    
    SELECT -->|"num_gpus <= 1"| DIRECT
    SELECT -->|"num_gpus > 1"| TRX
    
    DIRECT --> ENV
    TRX -->|"Spawn Workers"| ENV
    
    ENV --> WRAP
    WRAP --> RUNNER
    RUNNER -->|"runner.learn()"| PPO
```

**Diagram: Training Script Execution Flow**

**Sources:** [src/mjlab/scripts/train.py:1-251](), [src/mjlab/rl/runner.py:11-32]()

---

## Evaluation API

The evaluation API is implemented in [src/mjlab/scripts/play.py]() and provides components for loading trained policies and running interactive evaluation.

### PlayConfig

The `PlayConfig` dataclass defines parameters for evaluation:

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `agent` | `Literal["zero", "random", "trained"]` | `"trained"` | Agent type to use [src/mjlab/scripts/play.py:35]() |
| `wandb_run_path` | `str \| None` | `None` | W&B run path for checkpoint/motion [src/mjlab/scripts/play.py:37]() |
| `checkpoint_file` | `str \| None` | `None` | Local checkpoint file path [src/mjlab/scripts/play.py:40]() |
| `motion_file` | `str \| None` | `None` | Motion file path [src/mjlab/scripts/play.py:41]() |
| `viewer` | `Literal["auto", "native", "viser"]` | `"auto"` | Viewer backend [src/mjlab/scripts/play.py:49]() |
| `no_terminations` | `bool` | `False` | Disable termination conditions [src/mjlab/scripts/play.py:50]() |

**Sources:** [src/mjlab/scripts/play.py:34-56]()

---

### run_play

```python
def run_play(task_id: str, cfg: PlayConfig) -> None
```

The main execution function for evaluation. This function:
1. Loads environment and agent configurations from the task registry [src/mjlab/scripts/play.py:64-65]().
2. Handles motion data resolution for tracking tasks, downloading from W&B if needed [src/mjlab/scripts/play.py:86-130]().
3. Creates the environment with optional video recording [src/mjlab/scripts/play.py:170-181]().
4. Defines the policy based on `cfg.agent` (Zero, Random, or Trained) [src/mjlab/scripts/play.py:184-245]().
5. Launches the selected viewer (Native MuJoCo or Viser) [src/mjlab/scripts/play.py:247-261]().

**Sources:** [src/mjlab/scripts/play.py:59-264]()

---

## Runner API

Mjlab extends the `rsl_rl` runners to handle environment state persistence and ONNX export.

### MjlabOnPolicyRunner

Defined in [src/mjlab/rl/runner.py](), this class extends `OnPolicyRunner`.

*   **`save(path, infos)`**: Saves the model and includes the environment's `common_step_counter` in the `env_state` dictionary to preserve curriculum progress [src/mjlab/rl/runner.py:67-81]().
*   **`load(path, ...)`**: Restores the model and the `common_step_counter`. It also handles migrating legacy checkpoint formats (e.g., migrating `actor.*` keys to `mlp.*` and updating distribution parameters like `std` to `distribution.std_param`) [src/mjlab/rl/runner.py:83-141]().
*   **`export_policy_to_onnx(path, filename)`**: Exports the policy using `torch.onnx.export` with `dynamo=False` to ensure compatibility with deployment runtimes [src/mjlab/rl/runner.py:34-58]().

### Specialized Runners

Certain tasks use specialized runners to bundle metadata or reference data during export:
*   **`MotionTrackingOnPolicyRunner`**: Bundles reference motion buffers (joint positions, velocities, etc.) into the ONNX model via a `_OnnxMotionModel` wrapper [src/mjlab/tasks/tracking/rl/runner.py:18-90]().
*   **`VelocityOnPolicyRunner`**: Attaches task-specific metadata to the ONNX file during save and optionally uploads to W&B [src/mjlab/tasks/velocity/rl/runner.py:11-28]().

**Sources:** [src/mjlab/rl/runner.py:11-141](), [src/mjlab/tasks/tracking/rl/runner.py:47-118](), [src/mjlab/tasks/velocity/rl/runner.py:11-28]()

---

## Configuration and Runner Mapping

```mermaid
graph LR
    subgraph "Task Registry [src/mjlab/tasks/registry.py]"
        TASK_ID["task_id"]
        L_ENV["load_env_cfg()"]
        L_RL["load_rl_cfg()"]
        L_RUN["load_runner_cls()"]
    end
    
    subgraph "Execution API"
        TRAIN_SCRIPT["run_train() [src/mjlab/scripts/train.py]"]
        PLAY_SCRIPT["run_play() [src/mjlab/scripts/play.py]"]
    end
    
    subgraph "Runner Entities"
        BASE_RUNNER["MjlabOnPolicyRunner [src/mjlab/rl/runner.py]"]
        TRACK_RUNNER["MotionTrackingOnPolicyRunner [src/mjlab/tasks/tracking/rl/runner.py]"]
        VEL_RUNNER["VelocityOnPolicyRunner [src/mjlab/tasks/velocity/rl/runner.py]"]
    end
    
    TASK_ID --> L_ENV & L_RL & L_RUN
    L_ENV & L_RL & L_RUN --> TRAIN_SCRIPT & PLAY_SCRIPT
    
    TRAIN_SCRIPT -->|"instantiates"| BASE_RUNNER
    TRAIN_SCRIPT -->|"instantiates"| TRACK_RUNNER
    TRAIN_SCRIPT -->|"instantiates"| VEL_RUNNER
```

**Diagram: Configuration to Runner Entity Mapping**

**Sources:** [src/mjlab/tasks/registry.py:43-71](), [src/mjlab/scripts/train.py:153-167]()

---

## Checkpoint Utilities

The framework provides robust utilities for resolving checkpoint paths in [src/mjlab/utils/os.py]().

| Function | Description |
|----------|-------------|
| `get_checkpoint_path()` | Resolves the latest local checkpoint matching a regex in a run directory [src/mjlab/utils/os.py:23-60](). |
| `get_wandb_checkpoint_path()` | Queries the W&B API for a run, finds the latest `model_*.pt` file, and downloads it to a local cache (`wandb_checkpoints/`) if not present [src/mjlab/utils/os.py:63-104](). |

**Sources:** [src/mjlab/utils/os.py:23-104]()

---

# Page: Viewer API

# Viewer API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/changelog/native_reward.png](docs/source/_static/changelog/native_reward.png)
- [src/mjlab/viewer/base.py](src/mjlab/viewer/base.py)
- [src/mjlab/viewer/debug_visualizer.py](src/mjlab/viewer/debug_visualizer.py)
- [src/mjlab/viewer/native/viewer.py](src/mjlab/viewer/native/viewer.py)
- [src/mjlab/viewer/native/visualizer.py](src/mjlab/viewer/native/visualizer.py)
- [src/mjlab/viewer/offscreen_renderer.py](src/mjlab/viewer/offscreen_renderer.py)
- [src/mjlab/viewer/viewer_config.py](src/mjlab/viewer/viewer_config.py)
- [src/mjlab/viewer/viser/__init__.py](src/mjlab/viewer/viser/__init__.py)
- [src/mjlab/viewer/viser/overlays.py](src/mjlab/viewer/viser/overlays.py)
- [src/mjlab/viewer/viser/scene.py](src/mjlab/viewer/viser/scene.py)
- [src/mjlab/viewer/viser/term_plotter.py](src/mjlab/viewer/viser/term_plotter.py)
- [src/mjlab/viewer/viser/viewer.py](src/mjlab/viewer/viser/viewer.py)
- [tests/test_native_viewer_actions.py](tests/test_native_viewer_actions.py)
- [tests/test_viewer_tick.py](tests/test_viewer_tick.py)
- [tests/test_viser_conversions.py](tests/test_viser_conversions.py)
- [tests/test_viser_update_policy.py](tests/test_viser_update_policy.py)

</details>



This page provides API reference documentation for viewer classes and utilities used to visualize mjlab simulations. For higher-level information about the visualization system architecture, see page 3.8.

## Overview

The viewer API is organized around several key components that bridge MuJoCo simulation data to web-based and native visualization backends.

| Component | Module | Purpose |
|-----------|--------|---------|
| `BaseViewer` | `mjlab.viewer.base` | Abstract base class defining viewer lifecycle and budget-based timing |
| `ViserPlayViewer` | `mjlab.viewer.viser.viewer` | Web-based 3D viewer with GUI controls, reward plots, and camera feeds |
| `MjlabViserScene` | `mjlab.viewer.viser.scene` | Bridge between `mjviser` and `mjlab` debug visualization |
| `DebugVisualizer` | `mjlab.viewer.debug_visualizer` | Protocol for drawing arrows, spheres, and ghost meshes |
| `NativeMujocoViewer` | `mjlab.viewer.native.viewer` | Native MuJoCo window viewer using passive viewer |
| `mujoco_mesh_to_trimesh` | `mjlab.viewer.viser` | Mesh conversion utility for rendering |

**Sources:** [src/mjlab/viewer/base.py:1-68](), [src/mjlab/viewer/viser/viewer.py:64-75](), [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/native/viewer.py:1-40]()

## Class Hierarchy

The viewer system uses an abstract `BaseViewer` that handles simulation timing and playback logic, while concrete implementations handle rendering.

### Class Diagram: Viewer Architecture

```mermaid
classDiagram
    class BaseViewer {
        <<abstract>>
        +env: EnvProtocol
        +policy: PolicyProtocol
        +frame_rate: float
        +verbosity: VerbosityLevel
        +setup()*
        +sync_env_to_viewer()*
        +sync_viewer_to_env()*
        +close()*
        +is_running()* bool
        +run()
        +tick() bool
        -_sim_budget: float
        -_process_actions()
        -_step_physics(dt)
    }
    
    class ViserPlayViewer {
        -_server: viser.ViserServer
        -_scene: MjlabViserScene
        -_term_overlays: ViserTermOverlays
        -_camera_overlays: ViserCameraOverlays
        +setup()
        +sync_env_to_viewer()
    }

    class NativeMujocoViewer {
        +mjm: mujoco.MjModel
        +mjd: mujoco.MjData
        +viewer: mujoco.viewer.Handle
        +setup()
        +sync_env_to_viewer()
        -_sync_env_state_to_mjdata()
    }
    
    class MjlabViserScene {
        +env_idx: int
        +debug_visualization_enabled: bool
        +add_arrow(start, end, color)
        +add_ghost_mesh(qpos, model)
        +add_sphere(center, radius, color)
    }
    
    class DebugVisualizer {
        <<interface>>
        +add_arrow()*
        +add_ghost_mesh()*
        +add_sphere()*
        +add_frame()*
        +clear()*
    }
    
    BaseViewer <|-- ViserPlayViewer
    BaseViewer <|-- NativeMujocoViewer
    ViserPlayViewer --> MjlabViserScene
    MjlabViserScene ..|> DebugVisualizer
```

**Sources:** [src/mjlab/viewer/base.py:148-203](), [src/mjlab/viewer/viser/viewer.py:64-114](), [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/debug_visualizer.py:15-186](), [src/mjlab/viewer/native/viewer.py:121-156]()

## BaseViewer

The `BaseViewer` manages the "Budget Accumulator" pattern to ensure simulation playback speed is independent of hardware performance.

**Location:** [src/mjlab/viewer/base.py:148-322]()

### Timing Logic
The viewer tracks a `_sim_budget` variable. Each `tick()`:
1. Measures real time elapsed since the last tick [src/mjlab/viewer/base.py:179]().
2. Multiplies by the speed setting (e.g., 0.5x, 1x, 2x) and adds to the budget [src/mjlab/viewer/base.py:27]().
3. Calls `env.step()` in a loop, subtracting `step_dt` from the budget until less than one step remains [src/mjlab/viewer/base.py:28-30]().

### Abstract Methods
Subclasses must implement these lifecycle hooks:

| Method | Purpose |
|--------|---------|
| `setup()` | Initialize viewer resources (servers, windows) [src/mjlab/viewer/base.py:195]() |
| `sync_env_to_viewer()` | Push simulation state to the display [src/mjlab/viewer/base.py:197]() |
| `sync_viewer_to_env()` | Pull UI state (e.g., interactive markers) into simulation [src/mjlab/viewer/base.py:199]() |
| `close()` | Cleanup resources [src/mjlab/viewer/base.py:201]() |
| `is_running()` | Check if the viewer loop should terminate [src/mjlab/viewer/base.py:203]() |

**Sources:** [src/mjlab/viewer/base.py:20-51](), [src/mjlab/viewer/base.py:192-203]()

## ViserPlayViewer

A high-performance web viewer using the Viser library. It supports multi-environment visualization and complex GUI overlays.

**Location:** [src/mjlab/viewer/viser/viewer.py:64-215]()

### GUI Components
The viewer organizes its interface into tabs:
- **Controls**: Simulation playback, speed, and reset [src/mjlab/viewer/viser/viewer.py:125-167]().
- **Visualization**: Toggles for contact points, forces, inertia, and joint visualization [src/mjlab/viewer/viser/viewer.py:203-205]().
- **Rewards/Metrics**: Live plotting of reward terms and metrics using `ViserTermPlotter` [src/mjlab/viewer/viser/overlays.py:42-84]().
- **Groups**: Visibility controls for geoms, sites, and actuators [src/mjlab/viewer/viser/viewer.py:214-215]().

### Overlay Management
The viewer uses specialized managers to coordinate updates:
- **ViserTermOverlays**: Manages reward/metric tabs and `RewardBarPanel` [src/mjlab/viewer/viser/overlays.py:42-52]().
- **ViserCameraOverlays**: Manages camera feed widgets and frustum rendering [src/mjlab/viewer/viser/overlays.py:132-139]().
- **ViserDebugOverlays**: Orchestrates `DebugVisualizer` queueing during environment switches [src/mjlab/viewer/viser/overlays.py:178-183]().

**Sources:** [src/mjlab/viewer/viser/viewer.py:119-215](), [src/mjlab/viewer/viser/overlays.py:1-216]()

## Debug Visualization

The `DebugVisualizer` interface allows manager terms to draw 3D primitives without dependency on a specific viewer backend.

### Primitive Support
| Method | Parameters | Description |
|--------|------------|-------------|
| `add_arrow` | `start, end, color, width` | Draws a 3D arrow [src/mjlab/viewer/debug_visualizer.py:54-71]() |
| `add_ghost_mesh` | `qpos, model, alpha` | Renders a semi-transparent robot at a target pose [src/mjlab/viewer/debug_visualizer.py:74-94]() |
| `add_sphere` | `center, radius, color` | Draws a sphere [src/mjlab/viewer/debug_visualizer.py:125-140]() |
| `add_cylinder` | `start, end, radius, color` | Draws a cylinder [src/mjlab/viewer/debug_visualizer.py:143-160]() |
| `add_frame` | `pos, rot, scale` | Draws RGB coordinate axes [src/mjlab/viewer/debug_visualizer.py:97-123]() |

### Implementation Details: MjlabViserScene
`MjlabViserScene` implements this protocol by batching primitives into Viser handles. It handles "baked" appearance fields (`rgba`) and "expanded" geometry fields (`pos`, `quat`, `size`) to optimize rendering across many environments [src/mjlab/viewer/viser/scene.py:218-242]().

**Sources:** [src/mjlab/viewer/debug_visualizer.py:15-186](), [src/mjlab/viewer/viser/scene.py:218-242]()

## Data Flow: Code Entity Space

The following diagram maps high-level visualization requests to the specific code entities that handle them.

```mermaid
graph TD
    subgraph "Natural Language Space"
        DrawArrow["'Draw a force arrow'"]
        PlotReward["'Plot the 'upright' reward'"]
        ShowCamera["'Show the head camera feed'"]
    end

    subgraph "Code Entity Space"
        DrawArrow -->|calls| DebugVis["DebugVisualizer.add_arrow()"]
        DebugVis -->|implemented by| ViserScene["MjlabViserScene"]
        ViserScene -->|updates| BatchedMesh["viser.BatchedMeshHandle"]

        PlotReward -->|managed by| TermOverlays["ViserTermOverlays"]
        TermOverlays -->|updates| TermPlotter["ViserTermPlotter"]
        TermPlotter -->|renders| UPlot["viser.GuiUplotHandle"]

        ShowCamera -->|managed by| CamOverlays["ViserCameraOverlays"]
        CamOverlays -->|updates| CamViewer["ViserCameraViewer"]
        CamViewer -->|renders| RawImage["viser.GuiImageHandle"]
    end
```

**Sources:** [src/mjlab/viewer/viser/scene.py:218-223](), [src/mjlab/viewer/viser/overlays.py:42-52](), [src/mjlab/viewer/viser/overlays.py:132-139](), [src/mjlab/viewer/viser/term_plotter.py:43-53]()

## Native MuJoCo Viewer

The `NativeMujocoViewer` provides a local window visualization using MuJoCo's native passive viewer.

**Location:** [src/mjlab/viewer/native/viewer.py:121-206]()

### Synchronization Pattern
Since simulation runs on GPU via `mujoco_warp` but the viewer requires CPU structures, a four-step sync occurs each frame:
1. `_sync_env_state_to_mjdata`: Copy `qpos`, `qvel`, `mocap`, and `xfrc_applied` from GPU to CPU `MjData` [src/mjlab/viewer/native/viewer.py:14-15]().
2. `mj_forward`: Recompute kinematics and collisions on CPU [src/mjlab/viewer/native/viewer.py:16]().
3. `_sync_model_fields`: Sync randomized visual fields (colors, poses) from GPU `sim.model` to CPU `MjModel` [src/mjlab/viewer/native/viewer.py:17-19]().
4. `v.sync()`: Hand buffers to the render thread [src/mjlab/viewer/native/viewer.py:20-21]().

**Sources:** [src/mjlab/viewer/native/viewer.py:5-40](), [src/mjlab/viewer/native/viewer.py:121-156]()

## Mesh Conversion Utilities

The system includes utilities to convert MuJoCo assets into web-compatible formats.

### `mujoco_mesh_to_trimesh`
Converts a MuJoCo mesh (by `geom_idx`) into a `trimesh.Trimesh` object.
- Extracts vertices and faces from `mj_model.mesh_vert` and `mj_model.mesh_face` [src/mjlab/viewer/viser/scene.py:191-199]().
- Handles texture extraction and UV mapping [tests/test_viser_conversions.py:37-64]().
- Supports procedural textures (e.g., checkerboards) [tests/test_viser_conversions.py:94-115]().

### Grouping and Merging
- `group_geoms_by_visual_compat`: Groups geometries that share materials/textures to minimize draw calls [src/mjlab/viewer/viser/scene.py:19]().
- `merge_geoms`: Concatenates multiple geometries into a single mesh handle [src/mjlab/viewer/viser/scene.py:21]().

**Sources:** [src/mjlab/viewer/viser/scene.py:15-24](), [tests/test_viser_conversions.py:7-14](), [src/mjlab/viewer/viser/__init__.py:3-17]()

## Performance and Synchronization

The viewer architecture ensures high throughput while maintaining interactive framerates.

```mermaid
sequenceDiagram
    participant Main as "Viewer Loop (Main Thread)"
    participant Sim as "Simulation (GPU)"
    participant Pool as "ThreadPoolExecutor"
    participant Viser as "Viser Server"

    Main->>Sim: env.step() (Multiple times per budget)
    Main->>Main: sync_env_to_viewer()
    Main->>Pool: submit(scene_update)
    Note over Pool: Runs asynchronously in ViserPlayViewer
    Pool->>Viser: update_batched_meshes()
    Pool->>Viser: update_camera_images()
    Viser-->>Main: UI Actions (Reset, Toggle Pause)
    Main->>Main: _process_actions()
```

**Sources:** [src/mjlab/viewer/base.py:52-68](), [src/mjlab/viewer/viser/viewer.py:97-108](), [tests/test_viewer_tick.py:49-74]()

---

# Page: Terrain API

# Terrain API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/terrain.rst](docs/source/terrain.rst)
- [scripts/demos/flat_patch_terrain.py](scripts/demos/flat_patch_terrain.py)
- [scripts/demos/raycast_sensor.py](scripts/demos/raycast_sensor.py)
- [scripts/tools/terrain_explorer.py](scripts/tools/terrain_explorer.py)
- [src/mjlab/scripts/list_envs.py](src/mjlab/scripts/list_envs.py)
- [src/mjlab/terrains/__init__.py](src/mjlab/terrains/__init__.py)
- [src/mjlab/terrains/config.py](src/mjlab/terrains/config.py)
- [src/mjlab/terrains/heightfield_terrains.py](src/mjlab/terrains/heightfield_terrains.py)
- [src/mjlab/terrains/primitive_terrains.py](src/mjlab/terrains/primitive_terrains.py)
- [src/mjlab/terrains/terrain_entity.py](src/mjlab/terrains/terrain_entity.py)
- [src/mjlab/terrains/terrain_generator.py](src/mjlab/terrains/terrain_generator.py)
- [src/mjlab/terrains/utils.py](src/mjlab/terrains/utils.py)
- [src/mjlab/utils/spec_config.py](src/mjlab/utils/spec_config.py)
- [tests/test_flat_patch_sampling.py](tests/test_flat_patch_sampling.py)
- [tests/test_perlin_terrain.py](tests/test_perlin_terrain.py)
- [tests/test_spec_config.py](tests/test_spec_config.py)
- [tests/test_terrain_config.py](tests/test_terrain_config.py)
- [tests/test_terrain_proportion_spawning.py](tests/test_terrain_proportion_spawning.py)
- [tests/test_terrains.py](tests/test_terrains.py)

</details>



This page provides complete API reference documentation for the terrain generation system in mjlab. The terrain system provides procedural generation of heightfield and primitive-based terrains for robot learning environments, with support for curriculum-based difficulty progression and flat-patch sampling for spawn locations.

For usage guides and practical examples, see [Working with Terrains](#4.7). For the higher-level terrain system architecture, see [Terrain System](#3.9).

---

## Overview

The terrain API consists of three main layers:

1.  **Configuration Layer**: Data classes that define terrain properties (`TerrainGeneratorCfg`, `SubTerrainCfg`, `FlatPatchSamplingCfg`) [[src/mjlab/terrains/terrain_generator.py:17-127]]()
2.  **Generation Layer**: Classes that create terrain geometry (`TerrainGenerator`, terrain type implementations) [[src/mjlab/terrains/terrain_generator.py:129-173]]()
3.  **Entity Layer**: Classes that integrate terrain into the scene (`TerrainEntity`) [[src/mjlab/terrains/terrain_entity.py:109-168]]()

### System Architecture Diagram

"Terrain Generation Architecture"
```mermaid
graph TD
    subgraph "Configuration Classes"
        TGC["TerrainGeneratorCfg<br/>num_rows, num_cols<br/>curriculum, size"]
        STC["SubTerrainCfg<br/>proportion, size<br/>function()"]
        FPC["FlatPatchSamplingCfg<br/>num_patches, patch_radius<br/>max_height_diff"]
    end
    
    subgraph "Sub-Terrain Implementations"
        HfPyramid["HfPyramidSlopedTerrainCfg"]
        HfRandom["HfRandomUniformTerrainCfg"]
        HfWave["HfWaveTerrainCfg"]
        HfObstacles["HfDiscreteObstaclesTerrainCfg"]
        BoxFlat["BoxFlatTerrainCfg"]
        BoxPyramid["BoxPyramidStairsTerrainCfg"]
        BoxInvPyramid["BoxInvertedPyramidStairsTerrainCfg"]
        BoxGrid["BoxRandomGridTerrainCfg"]
    end
    
    subgraph "Core Generation"
        TG["TerrainGenerator<br/>compile()<br/>terrain_origins<br/>flat_patches"]
        TO["TerrainOutput<br/>origin, geometries<br/>flat_patches"]
        TGeom["TerrainGeometry<br/>geom, hfield, color"]
    end
    
    subgraph "Scene Integration"
        TI["TerrainEntity<br/>spec, env_origins<br/>configure_env_origins()"]
        TIC["TerrainEntityCfg<br/>terrain_type<br/>terrain_generator"]
    end
    
    TGC --> TG
    TGC --> STC
    STC --> FPC
    STC --> HfPyramid
    STC --> HfRandom
    STC --> HfWave
    STC --> HfObstacles
    STC --> BoxFlat
    STC --> BoxPyramid
    STC --> BoxInvPyramid
    STC --> BoxGrid
    
    HfPyramid --> TO
    HfRandom --> TO
    HfWave --> TO
    HfObstacles --> TO
    BoxFlat --> TO
    BoxPyramid --> TO
    BoxInvPyramid --> TO
    BoxGrid --> TO
    
    TO --> TGeom
    TG --> TO
    
    TIC --> TG
    TIC --> TI
    TG --> TI
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:1-128](), [src/mjlab/terrains/terrain_entity.py:1-106](), [src/mjlab/terrains/heightfield_terrains.py:1-127](), [src/mjlab/terrains/primitive_terrains.py:1-104]()

---

## Core Data Classes

### TerrainGeometry

A data class representing a single terrain geometry element in a sub-terrain.

**Location**: [src/mjlab/terrains/terrain_generator.py:41-48]()

**Fields**:

| Field | Type | Description |
| :--- | :--- | :--- |
| `geom` | `mujoco.MjsGeom | None` | MuJoCo geometry spec element, or None |
| `hfield` | `mujoco.MjsHField | None` | MuJoCo heightfield spec element, or None |
| `color` | `tuple[float, float, float, float] | None` | RGBA color override for this geometry |

**Sources**: [src/mjlab/terrains/terrain_generator.py:41-48]()

---

### TerrainOutput

A data class returned by sub-terrain generation functions containing the spawn origin and generated geometries.

**Location**: [src/mjlab/terrains/terrain_generator.py:51-58]()

**Fields**:

| Field | Type | Description |
| :--- | :--- | :--- |
| `origin` | `np.ndarray` | Spawn origin position (x, y, z) in the sub-terrain's local frame |
| `geometries` | `list[TerrainGeometry]` | List of geometry elements comprising this terrain |
| `flat_patches` | `dict[str, np.ndarray] | None` | Named sets of flat patch positions, each an (N, 3) array |

**Sources**: [src/mjlab/terrains/terrain_generator.py:51-58]()

---

### FlatPatchSamplingCfg

Configuration for sampling flat patches on heightfield surfaces. This uses morphological filtering to find regions with height variation below a threshold [[src/mjlab/terrains/utils.py:20-67]]().

**Location**: [src/mjlab/terrains/terrain_generator.py:18-38]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `num_patches` | `int` | `10` | Number of flat patches to sample per sub-terrain |
| `patch_radius` | `float` | `0.5` | Radius of the circular footprint used to test flatness |
| `max_height_diff` | `float` | `0.05` | Maximum allowed height variation within the patch footprint |
| `x_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of x coordinates for sampled patches |
| `y_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of y coordinates for sampled patches |
| `z_range` | `tuple[float, float]` | `(-1e6, 1e6)` | Allowed range of z coordinates (world height) |
| `grid_resolution` | `float | None` | `None` | Resolution of the grid used for flat-patch detection |

**Sources**: [src/mjlab/terrains/terrain_generator.py:18-38](), [src/mjlab/terrains/utils.py:20-111]()

---

## TerrainGenerator

### TerrainGeneratorCfg

Configuration for procedural terrain grid generation.

**Location**: [src/mjlab/terrains/terrain_generator.py:89-127]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `seed` | `int | None` | `None` | Random seed for terrain generation |
| `curriculum` | `bool` | `False` | If True, each terrain type gets one column and difficulty increases along rows |
| `size` | `tuple[float, float]` | **required** | Width and length of each sub-terrain patch, in meters |
| `border_width` | `float` | `0.0` | Width of the flat border around the entire terrain grid |
| `border_height` | `float` | `1.0` | Height of the border wall around the terrain grid |
| `num_rows` | `int` | `1` | Number of sub-terrain rows in the grid |
| `num_cols` | `int` | `1` | Number of sub-terrain columns in the grid |
| `color_scheme` | `Literal["height", "random", "none"]` | `"height"` | Coloring strategy for terrain geometry |
| `sub_terrains` | `dict[str, SubTerrainCfg]` | `{}` | Named sub-terrain configurations |
| `difficulty_range` | `tuple[float, float]` | `(0.0, 1.0)` | Min and max difficulty values |
| `add_lights` | `bool` | `False` | If True, adds a directional light above the grid |

**Sources**: [src/mjlab/terrains/terrain_generator.py:89-127]()

---

### TerrainGenerator

Generates procedural terrain grids. It supports two modes: **Random mode** (independent sampling per patch) and **Curriculum mode** (one column per terrain type, difficulty increasing along rows) [[src/mjlab/terrains/terrain_generator.py:132-143]]().

**Location**: [src/mjlab/terrains/terrain_generator.py:129-173]()

**Constructor**:
```python
def __init__(self, cfg: TerrainGeneratorCfg, device: str = "cpu") -> None
```

**Key Attributes**:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `cfg` | `TerrainGeneratorCfg` | Configuration used to generate terrain |
| `terrain_origins` | `np.ndarray` | Spawn origins for each sub-terrain, shape (num_rows, num_cols, 3) |
| `flat_patches` | `dict[str, np.ndarray]` | Named flat patch arrays |
| `flat_patch_radii` | `dict[str, float]` | Radius for each named flat patch set |

**Sources**: [src/mjlab/terrains/terrain_generator.py:129-173]()

---

## TerrainEntity

### TerrainEntityCfg

Configuration for terrain as an entity.

**Location**: [src/mjlab/terrains/terrain_entity.py:66-101]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `terrain_type` | `Literal["generator", "plane"]` | `"plane"` | "generator" for procedural, "plane" for flat ground |
| `terrain_generator` | `TerrainGeneratorCfg | None` | `None` | Config for procedural generation |
| `env_spacing` | `float | None` | `2.0` | Distance between environment origins for plane layout |
| `max_init_terrain_level` | `int | None` | `None` | Maximum initial difficulty level (row index) |
| `num_envs` | `int` | `1` | Number of parallel environments |

**Sources**: [src/mjlab/terrains/terrain_entity.py:66-101]()

---

### TerrainEntity

Integrates terrain into the `Scene`. It manages environment allocation, where columns (terrain types) are distributed across environments by proportion and rows (difficulty levels) are sampled [[src/mjlab/terrains/terrain_entity.py:117-122]]().

**Location**: [src/mjlab/terrains/terrain_entity.py:109-168]()

**Constructor**:
```python
def __init__(self, cfg: TerrainEntityCfg, device: str) -> None
```

**Key Attributes**:

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `env_origins` | `torch.Tensor` | Origins of the environments, shape (num_envs, 3) |
| `terrain_origins` | `torch.Tensor` | Origins of the sub-terrains, shape (num_rows, num_cols, 3) |
| `terrain_levels` | `torch.Tensor` | Current difficulty level (row) for each environment |
| `terrain_types` | `torch.Tensor` | Current terrain type (column) for each environment |
| `flat_patches` | `dict[str, torch.Tensor]` | Named flat patch tensors |

**Sources**: [src/mjlab/terrains/terrain_entity.py:109-168](), [src/mjlab/terrains/terrain_entity.py:183-204]()

---

## Sub-Terrain Configuration

### SubTerrainCfg

Abstract base class for sub-terrain configuration.

**Location**: [src/mjlab/terrains/terrain_generator.py:61-86]()

**Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `proportion` | `float` | `1.0` | Weight for robot spawning distribution |
| `size` | `tuple[float, float]` | `(10.0, 10.0)` | Width and length of the terrain patch |
| `flat_patch_sampling` | `dict[str, FlatPatchSamplingCfg] | None` | Named flat-patch sampling configurations |

**Abstract Method**:
```python
@abc.abstractmethod
def function(self, difficulty: float, spec: mujoco.MjSpec, rng: np.random.Generator) -> TerrainOutput
```

**Sources**: [src/mjlab/terrains/terrain_generator.py:61-86]()

---

## Heightfield Terrain Types

Heightfield terrains use MuJoCo's heightfield geometry type (`mjGEOM_HFIELD`).

"Heightfield Generation Data Flow"
```mermaid
graph LR
    subgraph "Heightfield Types"
        HfPyramid["HfPyramidSlopedTerrainCfg"]
        HfRandom["HfRandomUniformTerrainCfg"]
        HfWave["HfWaveTerrainCfg"]
        HfObstacles["HfDiscreteObstaclesTerrainCfg"]
    end
    
    subgraph "MuJoCo Spec Output"
        HField["mujoco.MjsHField"]
        Texture["Texture (color_by_height)"]
        Material["Material"]
        Geom["Geom (mjGEOM_HFIELD)"]
    end
    
    HfPyramid --> HField
    HfRandom --> HField
    HfWave --> HField
    HfObstacles --> HField
    
    HField --> Texture
    Texture --> Material
    Material --> Geom
```
**Sources**: [src/mjlab/terrains/heightfield_terrains.py:1-750]()

### HfPyramidSlopedTerrainCfg

Pyramid-shaped terrain with slopes increasing by difficulty.

**Location**: [src/mjlab/terrains/heightfield_terrains.py:216-235]()

**Key Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `slope_range` | `tuple[float, float]` | **required** | Rise/run gradients interpolated by difficulty |
| `platform_width` | `float` | `1.0` | Side length of the flat center square |
| `inverted` | `bool` | `False` | If True, pyramid is inverted |

**Sources**: [src/mjlab/terrains/heightfield_terrains.py:216-235]()

---

## Primitive Terrain Types

Primitive terrains use box geometries (`mjGEOM_BOX`).

"Primitive Generation Data Flow"
```mermaid
graph LR
    subgraph "Primitive Types"
        BoxFlat["BoxFlatTerrainCfg"]
        BoxPyramid["BoxPyramidStairsTerrainCfg"]
        BoxInvPyramid["BoxInvertedPyramidStairsTerrainCfg"]
        BoxGrid["BoxRandomGridTerrainCfg"]
    end
    
    subgraph "Geometry Creation"
        MakePlane["make_plane()"]
        MakeBorder["make_border()"]
        BoxGeoms["Individual box geoms"]
    end
    
    BoxFlat --> MakePlane
    BoxPyramid --> MakeBorder
    BoxPyramid --> BoxGeoms
    BoxGrid --> BoxGeoms
```
**Sources**: [src/mjlab/terrains/primitive_terrains.py:1-656]()

### BoxPyramidStairsTerrainCfg

Pyramid-shaped staircase terrain.

**Location**: [src/mjlab/terrains/primitive_terrains.py:55-211]()

**Key Fields**:

| Field | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `step_height_range` | `tuple[float, float]` | **required** | Min/max step height |
| `step_width` | `float` | **required** | Run of each step |
| `platform_width` | `float` | `1.0` | Side length of the top platform |

**Sources**: [src/mjlab/terrains/primitive_terrains.py:55-211]()

---

## Utility Functions

### find_flat_patches_from_heightfield

Find flat patches on a heightfield surface using morphological filtering. It slides a circular footprint over pixels and checks if height variation is within `max_height_diff` [[src/mjlab/terrains/utils.py:25-26]]().

**Location**: [src/mjlab/terrains/utils.py:20-111]()

**Signature**:
```python
def find_flat_patches_from_heightfield(
    heights: np.ndarray,
    horizontal_scale: float,
    z_offset: float,
    cfg: FlatPatchSamplingCfg,
    rng: np.random.Generator,
) -> np.ndarray
```

**Sources**: [src/mjlab/terrains/utils.py:20-111]()

---

## Terrain Generation Pipeline

Complete data flow from configuration to compiled MuJoCo model.

"Terrain Compilation Pipeline"
```mermaid
graph TD
    subgraph "User Configuration"
        EnvCfg["ManagerBasedRlEnvCfg"]
        TICfg["TerrainEntityCfg"]
        TGCfg["TerrainGeneratorCfg"]
    end
    
    subgraph "Build Phase"
        CreateTE["TerrainEntity(cfg, device)"]
        CreateTG["TerrainGenerator(cfg.terrain_generator, device)"]
        TGCompile["terrain_generator.compile(spec)"]
        GenSubTerrains["SubTerrainCfg.function()"]
        ComputeFlatPatches["find_flat_patches_from_heightfield()"]
    end
    
    subgraph "Integration"
        ConfigEnvs["TerrainEntity._configure_env_origins()"]
        ReturnSpec["Entity._spec populated"]
    end
    
    EnvCfg --> CreateTE
    CreateTE --> CreateTG
    CreateTG --> TGCompile
    TGCompile --> GenSubTerrains
    GenSubTerrains --> ComputeFlatPatches
    ComputeFlatPatches --> ConfigEnvs
    ConfigEnvs --> ReturnSpec
```
**Sources**: [src/mjlab/terrains/terrain_generator.py:129-173](), [src/mjlab/terrains/terrain_entity.py:133-168](), [src/mjlab/terrains/heightfield_terrains.py:191-212]()

---

## Example Usage

### Spawning from Flat Patches

The following example demonstrates how to configure an environment to spawn a robot on flat patches detected within a rough terrain.

```python
from mjlab.terrains import (
    TerrainGeneratorCfg,
    TerrainEntityCfg,
    FlatPatchSamplingCfg,
    HfDiscreteObstaclesTerrainCfg,
)

# Define patch sampling requirements
spawn_patch_cfg = FlatPatchSamplingCfg(
    num_patches=100,
    patch_radius=0.3,
    max_height_diff=0.05,
)

# Configure the generator
terrain_gen_cfg = TerrainGeneratorCfg(
    size=(4.0, 4.0),
    num_rows=1,
    num_cols=1,
    sub_terrains={
        "obstacles": HfDiscreteObstaclesTerrainCfg(
            proportion=1.0,
            flat_patch_sampling={"spawn": spawn_patch_cfg},
        ),
    },
)
```

**Sources**: [src/mjlab/terrains/terrain_generator.py:17-38](), [src/mjlab/terrains/terrain_entity.py:149-152]()

---

# Page: Events and MDP API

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

# Page: Sensor API

# Sensor API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/sensors/index.rst](docs/source/sensors/index.rst)
- [docs/source/sensors/raycast_sensor.rst](docs/source/sensors/raycast_sensor.rst)
- [docs/source/sensors/rgbd_camera.rst](docs/source/sensors/rgbd_camera.rst)
- [src/mjlab/sensor/builtin_sensor.py](src/mjlab/sensor/builtin_sensor.py)
- [src/mjlab/sensor/camera_sensor.py](src/mjlab/sensor/camera_sensor.py)
- [src/mjlab/sensor/contact_sensor.py](src/mjlab/sensor/contact_sensor.py)
- [src/mjlab/sensor/raycast_sensor.py](src/mjlab/sensor/raycast_sensor.py)
- [src/mjlab/sensor/sensor.py](src/mjlab/sensor/sensor.py)
- [src/mjlab/sensor/sensor_context.py](src/mjlab/sensor/sensor_context.py)
- [src/mjlab/sensor/terrain_height_sensor.py](src/mjlab/sensor/terrain_height_sensor.py)
- [src/mjlab/tasks/manipulation/mdp/observations.py](src/mjlab/tasks/manipulation/mdp/observations.py)
- [src/mjlab/viewer/viser/camera_viewer.py](src/mjlab/viewer/viser/camera_viewer.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_camera_sensor.py](tests/test_camera_sensor.py)
- [tests/test_contact_sensor.py](tests/test_contact_sensor.py)
- [tests/test_foot_height_sensor.py](tests/test_foot_height_sensor.py)
- [tests/test_manipulation_observations.py](tests/test_manipulation_observations.py)
- [tests/test_raycast_sensor.py](tests/test_raycast_sensor.py)
- [tests/test_sensor_caching.py](tests/test_sensor_caching.py)

</details>



The `mjlab` sensor system provides a unified abstraction for gathering data from the simulation. It bridges MuJoCo's native sensing capabilities with high-performance GPU-accelerated processing via `mujoco_warp`. The system supports a variety of sensors including contact trackers, BVH-accelerated raycasters, RGB-D cameras, and standard MuJoCo builtin sensors.

## Core Abstractions

All sensors in `mjlab` derive from a common base class and follow a configuration-driven instantiation pattern.

### Sensor and SensorCfg
The `Sensor` base class [src/mjlab/sensor/sensor.py:38-48]() defines the lifecycle of a sensor:
1.  **`edit_spec`**: Modifies the MuJoCo `MjSpec` before compilation to add required elements (e.g., sites, cameras) [src/mjlab/sensor/sensor.py:57-72]().
2.  **`initialize`**: Sets up GPU buffers and caches indices after the model is compiled [src/mjlab/sensor/sensor.py:74-93]().
3.  **`data`**: A property that returns the processed sensor data, utilizing per-step caching to avoid redundant GPU computations [src/mjlab/sensor/sensor.py:95-111]().
4.  **`update`**: Invalidates the cache at every simulation step [src/mjlab/sensor/sensor.py:141-151]().

**Sources:** [src/mjlab/sensor/sensor.py:1-163]()

### SensorContext
The `SensorContext` [src/mjlab/sensor/sensor_context.py:39-45]() is a shared resource manager for sensors requiring rendering or spatial queries (Cameras and Raycasters). It manages the `mjwarp.RenderContext` [src/mjlab/sensor/sensor_context.py:97-98]() and provides methods to retrieve raw GPU buffers for RGB, depth, and segmentation [src/mjlab/sensor/sensor_context.py:123-202](). It also handles the conversion of packed ABGR uint32 pixels into R, G, B uint8 channels via the `_unpack_rgb_kernel` [src/mjlab/sensor/sensor_context.py:19-32]().

**Sources:** [src/mjlab/sensor/sensor_context.py:1-231]()

## Sensor Types

### 1. Contact Sensor
The `ContactSensor` [src/mjlab/sensor/contact_sensor.py:1-19]() tracks collisions between specified "primary" elements and an optional "secondary" filter. It is highly optimized for RL, supporting features like air-time tracking and contact force reduction.

*   **Pattern Matching**: Uses regex to resolve groups of geoms, bodies, or subtrees [src/mjlab/sensor/contact_sensor.py:69-89]().
*   **Reduction**: Multiple contacts on a single primary (e.g., a foot) can be reduced using `mindist`, `maxforce`, or `netforce` [src/mjlab/sensor/contact_sensor.py:54-59](), [src/mjlab/sensor/contact_sensor.py:117-131]().
*   **Air Time**: Automatically calculates `current_air_time` and `last_air_time` for gait-based rewards [src/mjlab/sensor/contact_sensor.py:135-137]().

**Sources:** [src/mjlab/sensor/contact_sensor.py:1-164](), [tests/test_contact_sensor.py:127-170]()

### 2. RayCast Sensor
The `RayCastSensor` [src/mjlab/sensor/raycast_sensor.py:1-8]() provides high-performance raycasting using MuJoCo-Warp's BVH acceleration. It supports several patterns:
*   **GridPatternCfg**: Parallel rays in a 2D grid [src/mjlab/sensor/raycast_sensor.py:53-63]().
*   **PinholeCameraPatternCfg**: Rays diverging from a point, mimicking camera optics. It can resolve parameters from a named MuJoCo camera at runtime [src/mjlab/sensor/raycast_sensor.py:103-135]().
*   **RingPatternCfg**: Circular ray patterns often used for lidar simulation [src/mjlab/sensor/raycast_sensor.py:18]().

It can be aligned to the "base" (robot orientation), "yaw" (robot heading), or "world" frames [src/mjlab/sensor/raycast_sensor.py:31]().

**Sources:** [src/mjlab/sensor/raycast_sensor.py:1-206](), [tests/test_raycast_sensor.py:28-58]()

### 3. Camera Sensor
The `CameraSensor` [src/mjlab/sensor/camera_sensor.py:1-11]() enables on-GPU rendering of RGB, Depth, and Segmentation maps.
*   **Data Types**: Supports `rgb` (uint8), `depth` (float32), and `segmentation` (int32) [src/mjlab/sensor/camera_sensor.py:109-132]().
*   **Segmentation**: Returns a 2-channel tensor containing MuJoCo Object IDs (Channel 0) and Object Types (Channel 1) [src/mjlab/sensor/camera_sensor.py:127-131]().

**Sources:** [src/mjlab/sensor/camera_sensor.py:1-231](), [src/mjlab/viewer/viser/camera_viewer.py:16-30]()

### 4. Terrain Height Sensor
A specialized version of the `RayCastSensor`, the `TerrainHeightSensor` [src/mjlab/sensor/terrain_height_sensor.py:43-48]() computes the vertical clearance (`frame_z - hit_z`) between a robot frame and the terrain. It includes logic to handle backface hits (inside terrain) and misses [src/mjlab/sensor/terrain_height_sensor.py:57-81]().

**Sources:** [src/mjlab/sensor/terrain_height_sensor.py:1-95]()

### 5. Builtin Sensor
The `BuiltinSensor` [src/mjlab/sensor/builtin_sensor.py:1-10]() wraps standard MuJoCo sensors such as accelerometers, gyros, joint position sensors, and force/torque sensors. It allows referencing objects via `ObjRef` to handle namespacing in multi-entity scenes [src/mjlab/sensor/builtin_sensor.py:172-193]().

**Sources:** [src/mjlab/sensor/builtin_sensor.py:1-212](), [tests/test_builtin_sensor.py:72-103]()

## Data Flow and Implementation

The following diagram illustrates the flow from sensor configuration to data retrieval within the simulation loop.

### Sensor Lifecycle Diagram
"Code Entity Space" mapping for sensor initialization and execution.

```mermaid
graph TD
    subgraph "Initialization_Phase"
        A["SceneCfg"] -- "contains" --> B["SensorCfg"]
        B -- "build()" --> C["Sensor_Instance"]
        C -- "edit_spec(scene_spec, entities)" --> D["mujoco.MjSpec"]
        D -- "compile" --> E["mujoco.MjModel"]
        C -- "initialize(mj_model, model, data, device)" --> F["GPU_Buffers_Caches"]
    end

    subgraph "Execution_Phase"
        G["Simulation.step()"] --> H["Simulation.sense()"]
        H -- "calls" --> I["SensorContext.prepare()"]
        I -- "prepare_rays()" --> J["RayCastSensor"]
        H -- "GPU_Kernels" --> K["mjwarp.RenderContext"]
        H -- "calls" --> L["SensorContext.finalize()"]
        L -- "postprocess_rays()" --> J
    end

    subgraph "Data_Retrieval"
        M["ObservationManager"] -- "access" --> N["Sensor.data"]
        N -- "if_cache_invalid" --> O["Sensor._compute_data()"]
        O -- "reads" --> P["mjwarp.Data.sensordata"]
    end
```
**Sources:** [src/mjlab/sensor/sensor.py:38-151](), [src/mjlab/sensor/sensor_context.py:113-121](), [src/mjlab/sensor/raycast_sensor.py:330-360]()

### Sensor Data Architecture
Relationship between sensor classes and their output data structures.

```mermaid
classDiagram
    class Sensor {
        <<abstract>>
        +data: T
        +update(dt)
        +reset(env_ids)
    }
    class ContactSensor {
        +primary_names: list[str]
        +_compute_data() ContactData
    }
    class RayCastSensor {
        +num_rays: int
        +_compute_data() RayCastData
    }
    class CameraSensor {
        +camera_idx: int
        +_compute_data() CameraSensorData
    }
    class TerrainHeightSensor {
        +_compute_data() TerrainHeightData
    }

    Sensor <|-- ContactSensor
    Sensor <|-- RayCastSensor
    Sensor <|-- CameraSensor
    RayCastSensor <|-- TerrainHeightSensor

    ContactSensor ..> ContactData : produces
    RayCastSensor ..> RayCastData : produces
    CameraSensor ..> CameraSensorData : produces
    TerrainHeightSensor ..> TerrainHeightData : produces
```
**Sources:** [src/mjlab/sensor/sensor.py:38-48](), [src/mjlab/sensor/contact_sensor.py:134-161](), [src/mjlab/sensor/raycast_sensor.py:270-280](), [src/mjlab/sensor/camera_sensor.py:134-146](), [src/mjlab/sensor/terrain_height_sensor.py:43-51]()

## Configuration Reference

### ContactSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `primary` | `ContactMatch` | Regex pattern for tracked geoms (e.g., feet) [src/mjlab/sensor/contact_sensor.py:149]() |
| `secondary` | `ContactMatch` | Optional filter for what to contact (e.g., floor) [src/mjlab/sensor/contact_sensor.py:150]() |
| `fields` | `tuple[str]` | Data to collect: `found`, `force`, `torque`, `dist`, `pos`, `normal`, `tangent` [src/mjlab/sensor/contact_sensor.py:151]() |
| `reduce` | `str` | How to aggregate multiple contacts: `maxforce`, `netforce`, `mindist`, `none` [src/mjlab/sensor/contact_sensor.py:152]() |
| `track_air_time`| `bool` | Enables gait accumulators [src/mjlab/sensor/contact_sensor.py:155]() |
| `history_length`| `int` | Rolling buffer for catching brief collisions [src/mjlab/sensor/contact_sensor.py:157]() |

**Sources:** [src/mjlab/sensor/contact_sensor.py:91-158]()

### RayCastSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `frame` | `ObjRef` | The MuJoCo object the sensor is attached to [src/mjlab/sensor/raycast_sensor.py:214]() |
| `pattern` | `PatternCfg` | `GridPatternCfg`, `RingPatternCfg`, or `PinholeCameraPatternCfg` [src/mjlab/sensor/raycast_sensor.py:217]() |
| `max_distance` | `float` | Maximum range of rays [src/mjlab/sensor/raycast_sensor.py:220]() |
| `alignment` | `RayAlignment` | `base`, `yaw`, or `world` [src/mjlab/sensor/raycast_sensor.py:223]() |
| `exclude_parent_body`| `bool` | Prevents rays from hitting the body they are attached to [src/mjlab/sensor/raycast_sensor.py:229]() |

**Sources:** [src/mjlab/sensor/raycast_sensor.py:210-265]()

### CameraSensorCfg
| Field | Type | Description |
| :--- | :--- | :--- |
| `width` / `height` | `int` | Resolution in pixels [src/mjlab/sensor/camera_sensor.py:68-72]() |
| `data_types` | `tuple` | `rgb`, `depth`, `segmentation` [src/mjlab/sensor/camera_sensor.py:74]() |
| `fovy` | `float` | Vertical FOV in degrees [src/mjlab/sensor/camera_sensor.py:65]() |
| `parent_body` | `str` | Body to attach a new camera to [src/mjlab/sensor/camera_sensor.py:46]() |
| `orthographic` | `bool` | Use orthographic projection instead of perspective [src/mjlab/sensor/camera_sensor.py:87]() |

**Sources:** [src/mjlab/sensor/camera_sensor.py:25-95]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [docs/source/changelog.rst](docs/source/changelog.rst)
- [docs/source/metrics.rst](docs/source/metrics.rst)
- [docs/source/randomization.rst](docs/source/randomization.rst)
- [pyproject.toml](pyproject.toml)
- [src/mjlab/actuator/__init__.py](src/mjlab/actuator/__init__.py)
- [src/mjlab/actuator/actuator.py](src/mjlab/actuator/actuator.py)
- [src/mjlab/actuator/builtin_actuator.py](src/mjlab/actuator/builtin_actuator.py)
- [src/mjlab/actuator/dc_actuator.py](src/mjlab/actuator/dc_actuator.py)
- [src/mjlab/actuator/pd_actuator.py](src/mjlab/actuator/pd_actuator.py)
- [src/mjlab/actuator/xml_actuator.py](src/mjlab/actuator/xml_actuator.py)
- [src/mjlab/entity/data.py](src/mjlab/entity/data.py)
- [src/mjlab/entity/entity.py](src/mjlab/entity/entity.py)
- [src/mjlab/envs/manager_based_rl_env.py](src/mjlab/envs/manager_based_rl_env.py)
- [src/mjlab/envs/mdp/dr/__init__.py](src/mjlab/envs/mdp/dr/__init__.py)
- [src/mjlab/envs/mdp/dr/_core.py](src/mjlab/envs/mdp/dr/_core.py)
- [src/mjlab/envs/mdp/dr/_types.py](src/mjlab/envs/mdp/dr/_types.py)
- [src/mjlab/envs/mdp/dr/geom.py](src/mjlab/envs/mdp/dr/geom.py)
- [src/mjlab/envs/mdp/dr/material.py](src/mjlab/envs/mdp/dr/material.py)
- [src/mjlab/envs/mdp/dr/pair.py](src/mjlab/envs/mdp/dr/pair.py)
- [src/mjlab/managers/metrics_manager.py](src/mjlab/managers/metrics_manager.py)
- [src/mjlab/sim/sim.py](src/mjlab/sim/sim.py)
- [src/mjlab/utils/random.py](src/mjlab/utils/random.py)
- [src/mjlab/viewer/model_sync.py](src/mjlab/viewer/model_sync.py)
- [tests/fixtures/tendon_finger.xml](tests/fixtures/tendon_finger.xml)
- [tests/test_builtin_sensor.py](tests/test_builtin_sensor.py)
- [tests/test_domain_randomization.py](tests/test_domain_randomization.py)
- [tests/test_entity.py](tests/test_entity.py)
- [tests/test_entity_data.py](tests/test_entity_data.py)
- [tests/test_metrics_manager.py](tests/test_metrics_manager.py)
- [tests/test_sim.py](tests/test_sim.py)
- [tests/test_xml_actuator.py](tests/test_xml_actuator.py)
- [uv.lock](uv.lock)

</details>



This page provides definitions for codebase-specific terminology, jargon, and abstractions used within `mjlab`. It covers the integration between MuJoCo and NVIDIA Warp, Reinforcement Learning (RL) framework concepts, and robot-specific hardware abstractions.

## Core Simulation & Physics

### MJWarp / MuJoCo-Warp
The underlying simulation engine that combines MuJoCo's physics algorithms with NVIDIA Warp's GPU kernel JIT compilation. It allows running thousands of MuJoCo environments in parallel on a single GPU [pyproject.toml:39-41]().

### CUDA Graph Capture
A performance optimization where a sequence of GPU kernels (physics steps, sensor updates, resets) is recorded into a "graph" and replayed as a single operation. This eliminates CPU-side kernel dispatch overhead [src/mjlab/sim/sim.py:202-205]().
*   **Implementation**: Managed by the `Simulation` class. Captured graphs hold pointers to GPU arrays; if arrays are replaced (e.g., via field expansion), the graph must be re-captured [src/mjlab/sim/sim.py:205-215]().

### Decimation
The ratio between the physics simulation frequency and the RL agent's control frequency. If `sim.mujoco.timestep` is 2ms and `decimation` is 10, the environment `step()` covers 20ms of simulated time [src/mjlab/envs/manager_based_rl_env.py:65-67]().

### NaN Guard
A safety mechanism that monitors simulation state for `NaN` (Not a Number) or `Inf` values. If detected, it can trigger automatic environment resets to prevent numerical instability from corrupting the entire batch [src/mjlab/sim/sim.py:17-18]().

### Variant / Heterogeneous Worlds
A feature allowing each world in a batched simulation to use different mesh assets for the same logical entity (e.g., world 0 has a cube, world 1 has a sphere). Mesh-derived constants are compiled per-variant and stored as per-world arrays [src/mjlab/sim/sim.py:14-16]().

**Sources:** [src/mjlab/sim/sim.py:14-18](), [src/mjlab/sim/sim.py:202-215](), [src/mjlab/envs/manager_based_rl_env.py:65-67](), [pyproject.toml:39-41]()

---

## Entity System

### Entity
The fundamental physical object abstraction in `mjlab`. Entities are compiled from MuJoCo XML/MJCF and can be robots, props, or terrains [src/mjlab/entity/entity.py:117-145]().

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Articulated** | An entity with internal joints (e.g., a robot arm) [src/mjlab/entity/entity.py:130-130](). | `Entity.is_articulated` |
| **Floating Base** | An entity not welded to the world, typically starting with a `freejoint` [src/mjlab/entity/entity.py:126-126](). | `Entity.is_fixed_base == False` |
| **Fixed Base** | An entity welded to the world body [src/mjlab/entity/entity.py:125-125](). | `Entity.is_fixed_base == True` |
| **Mocap Body** | A fixed-base entity whose pose is driven directly by script rather than physics [src/mjlab/entity/entity.py:132-135](). | `Entity.is_mocap` |

### Write-Forward-Read Pattern
The standard data flow for interacting with the simulation state:
1.  **Write**: Update simulation state (e.g., `write_joint_state`) [src/mjlab/entity/data.py:135-141]().
2.  **Forward**: Execute physics/kinematics via `sim.forward()` or `sim.step()`.
3.  **Read**: Access updated data via `EntityData` (e.g., `entity.data.root_link_pose_w`) [src/mjlab/entity/data.py:35-42]().

### Entity Indexing
A mapping system that translates entity-local element names (bodies, joints, geoms) into global indices and addresses within the batched MuJoCo model [src/mjlab/entity/entity.py:30-32]().
*   **Class**: `EntityIndexing` [src/mjlab/entity/entity.py:30-63]().

**Sources:** [src/mjlab/entity/entity.py:117-145](), [src/mjlab/entity/entity.py:30-63](), [src/mjlab/entity/data.py:35-42]()

---

## Manager System (MDP Components)

The `ManagerBasedRlEnv` delegates specific RL logic to specialized "Managers" [src/mjlab/envs/manager_based_rl_env.py:166-175]().

### Observation Manager
Handles the computation of features for the policy (Actor) and value function (Critic). Supports concatenation of observation terms into "groups" [src/mjlab/envs/manager_based_rl_env.py:30-30]().

### Event Manager
Manages non-periodic logic such as environment resets and **Domain Randomization (DR)** [src/mjlab/envs/manager_based_rl_env.py:24-24]().
*   **Reset Mode**: Events that run when an environment resets (e.g., `reset_scene_to_default`) [src/mjlab/envs/manager_based_rl_env.py:82-89]().

### Termination Manager
Defines conditions under which an episode ends (e.g., robot falling or timing out) [src/mjlab/envs/manager_based_rl_env.py:37-37]().

### Command Manager
Generates time-varying targets for the agent, such as desired walking velocities or end-effector goals [src/mjlab/envs/manager_based_rl_env.py:14-18]().

### Logic Flow Diagram: Manager Integration

```mermaid
graph TD
    subgraph "ManagerBasedRlEnv.step()"
        A["ActionManager.apply_action()"] --> B["Simulation.step()"]
        B --> C["ObservationManager.compute()"]
        B --> D["RewardManager.compute()"]
        B --> E["TerminationManager.compute()"]
        E -- "if env_done" --> F["EventManager.apply_reset()"]
    end

    subgraph "Code Entities"
        A_CODE["mjlab.managers.action_manager.ActionManager"]
        B_CODE["mjlab.sim.sim.Simulation"]
        C_CODE["mjlab.managers.observation_manager.ObservationManager"]
        F_CODE["mjlab.envs.mdp.events.reset_scene_to_default"]
    end

    A --- A_CODE
    B --- B_CODE
    C --- C_CODE
    F --- F_CODE
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:166-175](), [src/mjlab/envs/mdp/events.py:12-13]()

---

## Domain Randomization (DR) Terms

### Operation
Defines how a randomized value is applied to the default simulation parameter [tests/test_domain_randomization.py:92-93]().
*   **Abs**: Replaces the value with the sample [tests/test_domain_randomization.py:95-107]().
*   **Scale**: Multiplies the default value by the sample [tests/test_domain_randomization.py:114-129]().
*   **Add**: Adds the sample to the default value [tests/test_domain_randomization.py:137-152]().

### Field Expansion
By default, MuJoCo parameters like friction are shared across all environments. "Expanding" a field creates a per-environment copy of that parameter in GPU memory, allowing each parallel environment to have different physical properties [src/mjlab/sim/randomization.py:16-17]().
*   **Function**: `Simulation.expand_model_fields()` [src/mjlab/sim/sim.py:16-17]().

**Sources:** [tests/test_domain_randomization.py:95-160](), [src/mjlab/sim/sim.py:16-17]()

---

## Robot & Task Specifics

### Actuator Types
`mjlab` supports several actuator models ranging from ideal physics to high-fidelity motor models.

| Actuator | Description | Code Pointer |
| :--- | :--- | :--- |
| **BuiltinPosition** | Native MuJoCo `<position>` element with implicit stiffness/damping [src/mjlab/actuator/builtin_actuator.py:36-42](). | `BuiltinPositionActuator` |
| **BuiltinPd** | Paired `<position>` and `<velocity>` elements for stable PD control [src/mjlab/actuator/builtin_actuator.py:98-110](). | `BuiltinPdActuator` |
| **BuiltinMotor** | Native MuJoCo `<motor>` element with gear and effort limits [src/mjlab/actuator/builtin_actuator.py:194-200](). | `BuiltinMotorActuator` |

### Env Origins
A grid of 3D positions where each parallel environment is located. This prevents robots in different environments from colliding with each other [src/mjlab/envs/manager_based_rl_env.py:69-71]().

### System Architecture: Entity to Simulation

```mermaid
graph LR
    subgraph "Natural Language"
        ROBOT["Robot Definition"]
        WORLD["World Scene"]
        PHYSICS["Physics Engine"]
    end

    subgraph "Code Entity Space"
        ROBOT_CFG["mjlab.entity.entity.EntityCfg"]
        SCENE["mjlab.scene.scene.Scene"]
        SIM["mjlab.sim.sim.Simulation"]
        MJ_MODEL["mujoco.MjModel"]
        WP_MODEL["mjwarp.Model"]
    end

    ROBOT --> ROBOT_CFG
    WORLD --> SCENE
    PHYSICS --> SIM

    ROBOT_CFG --> SCENE
    SCENE -- "compile()" --> MJ_MODEL
    MJ_MODEL -- "Simulation(model)" --> WP_MODEL
    SIM -- "manages" --> WP_MODEL
```

**Sources:** [src/mjlab/entity/entity.py:70-109](), [src/mjlab/envs/manager_based_rl_env.py:69-71](), [src/mjlab/actuator/builtin_actuator.py:36-200]()