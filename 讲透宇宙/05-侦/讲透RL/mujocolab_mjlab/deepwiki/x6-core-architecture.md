<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Core Architecture · fetched 2026-12-07 -->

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

