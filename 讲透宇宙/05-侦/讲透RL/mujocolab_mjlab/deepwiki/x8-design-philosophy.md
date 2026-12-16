<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Design Philosophy · fetched 2026-12-07 -->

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

