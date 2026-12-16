<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



LeggedGym-Ex is a modular reinforcement learning framework for training legged robots in simulation. It extends [legged_gym](https://github.com/leggedrobotics/legged_gym) with support for multiple physics backends (IsaacGym, Genesis, IsaacLab) and implementations of 8+ published RL methods for locomotion. The framework maintains API compatibility with legged_gym while enabling simulator-agnostic training and deployment.

**Scope**: This page describes the overall system architecture, core design principles, and entry points into the codebase. For installation and basic usage, see [Getting Started](#1.1). For details on specific robots and methods, see [Supported Robots and Methods](#1.2). For simulator-specific implementation details, see [Simulator Backends](#3).

Sources: [README.md:1-71]()

---

## System Purpose and Design Philosophy

LeggedGym-Ex follows three core design principles:

**1. Simulator Abstraction**: All physics backends (IsaacGym, Genesis, IsaacLab) implement a common `Simulator` abstract base class with 31 methods and 190+ properties. This allows environments and RL methods to be simulator-agnostic.

**2. Inheritance-Based Composition**: Environments use a three-tier hierarchy:
- Base layer: `LeggedRobot` provides core RL functionality
- Specialized types: `LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ` add method-specific features
- Robot implementations: `GO2`, `TRON1`, `G1` combine robot specifics with method choices

**3. Configuration-Driven Behavior**: All environment parameters, reward scales, domain randomization settings, and PPO hyperparameters are specified in configuration classes (`LeggedRobotCfg`, `LeggedRobotCfgPPO`), enabling rapid experimentation without code changes.

Sources: [legged_gym/envs/base/legged_robot.py:1-625](), [legged_gym/envs/base/legged_robot_config.py:1-328]()

---

## High-Level Architecture

```mermaid
graph TB
    subgraph CLI["Command Line Interface"]
        PlayScript["play.py<br/>Inference & Evaluation"]
        TrainScript["train scripts<br/>PPO Training"]
    end
    
    subgraph Core["Core Framework"]
        TaskRegistry["task_registry.task_registry<br/>Environment Factory"]
        Helpers["utils/helpers.py<br/>- class_to_dict<br/>- get_load_path<br/>- update_class_from_dict"]
    end
    
    subgraph Methods["RL Method Variants"]
        WTW["go2_wtw<br/>Periodic Gait Reward"]
        TS["go2_ts<br/>Teacher-Student"]
        EE["go2_ee<br/>Explicit Estimator"]
        CAT["go2_cat<br/>Constraints as Terminations"]
        DreamWaQ["go2_dreamwaq<br/>Terrain Imagination"]
    end
    
    subgraph Envs["Environment Layer"]
        LeggedRobot["envs/base/legged_robot.py<br/>LeggedRobot class<br/>- compute_observations<br/>- compute_reward<br/>- check_termination<br/>- reset_idx"]
        
        LeggedRobotTS["LeggedRobotTS<br/>+ obs_history_buf<br/>+ privileged_obs_buf"]
        LeggedRobotEE["LeggedRobotEE<br/>+ estimator_obs_buf<br/>+ estimator_labels_buf"]
        LeggedRobotWaQ["LeggedRobotWaQ<br/>+ vae_encoder<br/>+ terrain_latent"]
    end
    
    subgraph Sim["Simulator Abstraction"]
        SimABC["envs/base/simulator.py<br/>Simulator ABC<br/>31 abstract methods<br/>190+ properties"]
        
        IsaacGymSim["simulators/isaacgym_sim.py<br/>IsaacGymSimulator"]
        GenesisSim["simulators/genesis_sim.py<br/>GenesisSimulator"]
        IsaacLabSim["simulators/isaaclab_sim.py<br/>IsaacLabSimulator"]
    end
    
    CLI --> TaskRegistry
    TaskRegistry --> Methods
    Methods --> LeggedRobotTS
    Methods --> LeggedRobotEE
    Methods --> LeggedRobotWaQ
    Methods --> LeggedRobot
    
    LeggedRobotTS --> LeggedRobot
    LeggedRobotEE --> LeggedRobot
    LeggedRobotWaQ --> LeggedRobot
    
    LeggedRobot --> SimABC
    
    SimABC --> IsaacGymSim
    SimABC --> GenesisSim
    SimABC --> IsaacLabSim
    
    style LeggedRobot fill:#f9f9f9
    style SimABC fill:#f9f9f9
    style TaskRegistry fill:#f9f9f9
```

**Architecture Overview**: The system uses a 5-layer design with clear separation of concerns. User scripts interact with the task registry, which instantiates environments and RL algorithms. Environments extend `LeggedRobot` and use a `Simulator` instance for all physics interactions. The simulator abstraction ensures environments work with any backend.

Sources: [README.md:5-33](), [legged_gym/envs/base/legged_robot.py:16-35]()

---

## Core Components

### Task Registry and Environment Factory

The task registry pattern is the primary entry point for creating environments:

```python
# In training scripts
from legged_gym.envs import task_registry

# Creates environment and PPO runner
env, env_cfg = task_registry.make_env(name="go2_wtw", args=args)
ppo_runner, train_cfg = task_registry.make_alg_runner(env=env, name="go2_wtw", args=args)
```

The registry maps task names (e.g., `"go2_wtw"`, `"tron1_pf_ee"`) to environment classes and configuration objects. Each task is registered using decorators in environment implementation files.

Sources: [README.md:35-37]()

### Base Environment: LeggedRobot

The `LeggedRobot` class ([legged_gym/envs/base/legged_robot.py:16-625]()) implements the core RL loop:

| Method | Purpose | Called By |
|--------|---------|-----------|
| `step(actions)` | Main RL step function | PPO runner |
| `post_physics_step()` | Compute observations, rewards, terminations | `step()` |
| `compute_observations()` | Build observation tensor from simulator state | `post_physics_step()` |
| `compute_reward()` | Calculate weighted sum of reward components | `post_physics_step()` |
| `check_termination()` | Determine environment resets | `post_physics_step()` |
| `reset_idx(env_ids)` | Reset specified environments | `post_physics_step()` |

**Step Lifecycle**:
1. `step()` clips actions, calls `simulator.step(actions)`
2. `post_physics_step()` increments counters, calls simulator's post-step
3. `check_termination()` checks contact forces and projected gravity
4. `compute_reward()` sums weighted reward components
5. `reset_idx()` resets terminated environments, updates curriculum
6. `compute_observations()` builds observation tensor

Sources: [legged_gym/envs/base/legged_robot.py:37-77](), [legged_gym/envs/base/legged_robot.py:151-223]()

### Simulator Abstraction Layer

All simulator backends implement the `Simulator` ABC, which defines:

**Public Interface** (called by environments):
- `step(actions)`: Apply actions and step physics
- `reset_idx(env_ids)`: Reset specified environments
- `post_physics_step()`: Post-step computations
- `update_sensors()`: Refresh sensor data
- `push_robots()`: Apply external perturbations

**Protected Interface** (backend-specific):
- `_create_sim()`: Initialize physics engine
- `_create_envs()`: Instantiate parallel environments
- `_init_buffers()`: Allocate GPU tensors
- `_compute_torques(actions)`: Convert actions to motor commands
- `_randomize_*()`: Domain randomization methods

**Properties** (state access):
- `dof_pos`, `dof_vel`: Joint positions and velocities
- `base_pos`, `base_quat`: Base link position and orientation
- `base_lin_vel`, `base_ang_vel`: Base link velocities
- `contact_forces`: Contact force tensors
- `projected_gravity`: Gravity vector in body frame

This contract ensures environments never directly interact with physics APIs, enabling backend portability.

Sources: Inferred from system diagrams and architecture description

---

## Observation and Reward System

```mermaid
graph LR
    subgraph SimState["Simulator State"]
        DOFPos["dof_pos"]
        DOFVel["dof_vel"]
        BaseLinVel["base_lin_vel"]
        BaseAngVel["base_ang_vel"]
        ProjGrav["projected_gravity"]
        Contacts["link_contact_forces"]
    end
    
    subgraph ObsConstruction["compute_observations()"]
        PropObs["Proprioceptive Obs<br/>45-61 dims"]
        PrivObs["Privileged Obs<br/>67-495 dims"]
        
        PropObs --> FrameStack["Frame Stacking<br/>5-20 frames"]
        PrivObs --> NoStack["No Stacking"]
        
        FrameStack --> Noise["Add Noise<br/>noise_scales * noise_level"]
        NoStack --> ClipPriv["Clip Privileged"]
        
        Noise --> ObsBuf["self.obs_buf"]
        ClipPriv --> PrivBuf["self.privileged_obs_buf"]
    end
    
    subgraph RewardComp["compute_reward()"]
        Tracking["Tracking Rewards<br/>tracking_lin_vel<br/>tracking_ang_vel"]
        Gait["Gait Rewards<br/>feet_air_time<br/>foot_clearance"]
        Constraints["Constraint Penalties<br/>dof_pos_limits<br/>collision"]
        Smoothness["Smoothness Penalties<br/>action_rate<br/>torques"]
        
        Tracking --> WeightedSum["Weighted Sum<br/>reward_scales"]
        Gait --> WeightedSum
        Constraints --> WeightedSum
        Smoothness --> WeightedSum
        
        WeightedSum --> OnlyPositive{"only_positive_rewards?"}
        OnlyPositive -->|Yes| ClipReward["torch.clip(rew, min=0)"]
        OnlyPositive -->|No| RewBuf["self.rew_buf"]
        ClipReward --> RewBuf
    end
    
    DOFPos --> PropObs
    DOFVel --> PropObs
    BaseLinVel --> PropObs
    BaseAngVel --> PropObs
    ProjGrav --> PropObs
    Contacts --> Tracking
    Contacts --> Gait
    
    style ObsBuf fill:#f9f9f9
    style PrivBuf fill:#f9f9f9
    style RewBuf fill:#f9f9f9
```

**Observation Construction**: The `compute_observations()` method ([legged_gym/envs/base/legged_robot.py:171-223]()) creates three observation streams:

1. **Standard Observations** (`obs_buf`): Proprioceptive state (45-61 dims) with noise injection and frame stacking for temporal context
2. **Privileged Observations** (`privileged_obs_buf`): Additional domain randomization parameters (friction, mass, COM) for asymmetric actor-critic training
3. **Estimator Labels** (in `LeggedRobotEE`): Ground truth values for concurrent state estimation training

**Reward Computation**: The `compute_reward()` method ([legged_gym/envs/base/legged_robot.py:151-169]()) iterates through `self.reward_functions`, calling each reward method (e.g., `_reward_tracking_lin_vel()`, `_reward_feet_air_time()`) and multiplying by its scale from `cfg.rewards.scales`. The `only_positive_rewards` flag optionally clips negative values.

Sources: [legged_gym/envs/base/legged_robot.py:171-223](), [legged_gym/envs/base/legged_robot.py:151-169](), [legged_gym/envs/base/legged_robot.py:466-625]()

---

## Configuration System

All environment behavior is specified through configuration classes:

```mermaid
graph TD
    subgraph ConfigClasses["Configuration Classes"]
        LeggedRobotCfg["LeggedRobotCfg<br/>legged_robot_config.py"]
        
        EnvCfg["class env<br/>num_envs: 4096<br/>episode_length_s: 20"]
        TerrainCfg["class terrain<br/>mesh_type<br/>curriculum"]
        ControlCfg["class control<br/>stiffness, damping<br/>action_scale"]
        RewardsCfg["class rewards.scales<br/>tracking_lin_vel: 1.0<br/>feet_air_time: 0.25"]
        DomainRandCfg["class domain_rand<br/>friction_range<br/>added_mass_range"]
        
        LeggedRobotCfg --> EnvCfg
        LeggedRobotCfg --> TerrainCfg
        LeggedRobotCfg --> ControlCfg
        LeggedRobotCfg --> RewardsCfg
        LeggedRobotCfg --> DomainRandCfg
    end
    
    subgraph PPOCfg["PPO Configuration"]
        LeggedRobotCfgPPO["LeggedRobotCfgPPO"]
        
        PolicyCfg["class policy<br/>actor_hidden_dims<br/>critic_hidden_dims"]
        AlgCfg["class algorithm<br/>learning_rate: 1e-3<br/>num_learning_epochs: 5"]
        RunnerCfg["class runner<br/>num_steps_per_env: 24<br/>max_iterations: 1500"]
        
        LeggedRobotCfgPPO --> PolicyCfg
        LeggedRobotCfgPPO --> AlgCfg
        LeggedRobotCfgPPO --> RunnerCfg
    end
    
    subgraph Usage["Usage in Code"]
        ParseCfg["_parse_cfg(cfg)<br/>Extract dt, reward_scales,<br/>command_ranges"]
        PrepareReward["_prepare_reward_function()<br/>Build reward_functions list<br/>from non-zero scales"]
        InitBuffers["_init_buffers()<br/>Allocate tensors based<br/>on cfg dimensions"]
    end
    
    LeggedRobotCfg --> ParseCfg
    RewardsCfg --> PrepareReward
    EnvCfg --> InitBuffers
    
    style LeggedRobotCfg fill:#f9f9f9
    style LeggedRobotCfgPPO fill:#f9f9f9
```

**Configuration Structure**: Each robot-method combination defines two configuration classes:

- **`LeggedRobotCfg`** ([legged_gym/envs/base/legged_robot_config.py:3-278]()): Environment parameters including:
  - `env`: Parallel environment count, observation/action dimensions
  - `terrain`: Mesh type, curriculum settings, height sampling
  - `control`: PD gains, action scaling, control frequency
  - `rewards.scales`: Weight for each reward component
  - `domain_rand`: Randomization ranges for sim-to-real transfer
  - `noise`: Observation noise levels and scales

- **`LeggedRobotCfgPPO`** ([legged_gym/envs/base/legged_robot_config.py:279-328]()): Training parameters including:
  - `policy`: Network architecture (hidden dims, activation)
  - `algorithm`: PPO hyperparameters (learning rate, clip param, entropy coef)
  - `runner`: Training duration (max iterations, steps per env)

Robot-specific configurations inherit and override base values. For example, `GO2WTWCfg` extends `LeggedRobotCfg` to add periodic gait reward scales.

Sources: [legged_gym/envs/base/legged_robot_config.py:1-328](), [legged_gym/envs/base/legged_robot.py:444-465]()

---

## Supported Platforms and Methods

### Robot Platforms

| Robot | Type | DOF | Implementation Status | Methods Supported |
|-------|------|-----|----------------------|-------------------|
| **Unitree GO2** | Quadruped | 12 | Production | Vanilla, WTW, TS, EE, CAT, DreamWaQ, CTS, SYSID |
| **TRON1_PF** | Biped (Point Foot) | 6 | Production | Vanilla, EE, TS |
| **TRON1_SF** | Biped (Sole Foot) | 8 | Production | Vanilla, TS |
| **Unitree G1** | Humanoid | 12/29 | Experimental | DeepMimic |

### RL Methods

| Method | Paper | Key Features | Implementation |
|--------|-------|--------------|----------------|
| **Walk These Ways (WTW)** | [Sim-to-Real Learning of All Common Bipedal Gaits](https://arxiv.org/abs/2011.01387) | Periodic gait reward framework, behavior parameter curriculum | [go2_wtw](https://github.com/lupinjia/LeggedGym-Ex/blob/main/legged_gym/envs/go2/go2_wtw) |
| **Teacher-Student (TS)** | [Rapid Locomotion via RL](https://agility.csail.mit.edu/) | Privileged observations (94 dims), 20-frame history encoder | [go2_ts](https://github.com/lupinjia/LeggedGym-Ex/tree/main/legged_gym/envs/go2/go2_ts) |
| **Explicit Estimator (EE)** | [Concurrent Training](https://arxiv.org/abs/2202.05481) | Concurrent policy + estimator, 24 prediction labels | [go2_ee](https://github.com/lupinjia/LeggedGym-Ex/tree/main/legged_gym/envs/go2/go2_ee) |
| **Constraints as Terminations (CAT)** | [CaT Paper](https://constraints-as-terminations.github.io/) | Safety constraints as episode terminations | [go2_cat](https://github.com/lupinjia/LeggedGym-Ex/tree/main/legged_gym/envs/go2/go2_cat) |
| **DreamWaQ** | [DreamWaQ Paper](https://arxiv.org/abs/2301.10602) | VAE-based terrain imagination | [go2_dreamwaq](https://github.com/lupinjia/LeggedGym-Ex/tree/main/legged_gym/envs/go2/go2_dreamwaq) |

Sources: [README.md:21-34](), [README.md:40-46]()

---

## Training to Deployment Pipeline

```mermaid
flowchart LR
    subgraph Config["1. Configuration"]
        SelectTask["Select Task<br/>go2_wtw, tron1_pf_ee"]
        SelectSim["Set SIMULATOR env var<br/>isaacgym/genesis/isaaclab"]
        LoadCfg["task_registry.get_cfgs()"]
    end
    
    subgraph Train["2. Training"]
        MakeEnv["task_registry.make_env()"]
        MakeRunner["task_registry.make_alg_runner()"]
        TrainLoop["runner.learn()<br/>PPO training loop"]
    end
    
    subgraph Checkpoint["3. Checkpointing"]
        SaveModel["Save every 500 iters<br/>logs/experiment/run_name/"]
        ModelPT["model_*.pt files"]
    end
    
    subgraph Export["4. Export"]
        PolicyExporter["PolicyExporter variants<br/>- Standard<br/>- TS<br/>- EE<br/>- WaQ"]
        TorchScript[".pt TorchScript"]
        ONNX[".onnx format"]
    end
    
    subgraph Deploy["5. Deployment"]
        PlayScript["play.py<br/>Load exported policy"]
        RealRobot["Real Robot<br/>or Sim Evaluation"]
    end
    
    SelectTask --> LoadCfg
    SelectSim --> LoadCfg
    LoadCfg --> MakeEnv
    MakeEnv --> MakeRunner
    MakeRunner --> TrainLoop
    TrainLoop --> SaveModel
    SaveModel --> ModelPT
    ModelPT --> PolicyExporter
    PolicyExporter --> TorchScript
    PolicyExporter --> ONNX
    TorchScript --> PlayScript
    ONNX --> PlayScript
    PlayScript --> RealRobot
    
    style MakeEnv fill:#f9f9f9
    style PolicyExporter fill:#f9f9f9
    style PlayScript fill:#f9f9f9
```

**Pipeline Stages**:

1. **Configuration**: Select task name and simulator backend via environment variable
2. **Training**: Task registry creates environment and PPO runner, executes training loop
3. **Checkpointing**: Models saved every 500 iterations to `logs/` directory
4. **Export**: `PolicyExporter` converts checkpoints to TorchScript/ONNX based on architecture variant
5. **Deployment**: `play.py` loads exported policies for real robot or evaluation

For detailed usage instructions, see [Training Pipeline](#5.1), [Running Inference](#5.2), and [Policy Export](#5.3).

Sources: [README.md:35-37]()

---

## Domain Randomization and Curriculum

**Domain Randomization** ([legged_robot_config.py:158-193]()) implements 7 parameter types for sim-to-real transfer:

| Parameter | Range | Purpose |
|-----------|-------|---------|
| Friction | 0.5 - 1.25x | Surface interaction |
| Base Mass | ±1-2 kg | Payload variation |
| COM Displacement | ±0.01-0.03 m | Modeling errors |
| PD Gains | 0.8 - 1.2x | Control variation |
| Joint Properties | Configurable | Actuator dynamics |
| Push Forces | Periodic | External disturbances |
| Control Delay | 0-1+ steps | Latency simulation |

**Curriculum Learning** progressively increases difficulty:

- **Terrain Curriculum**: Environments move between easy/hard terrains based on distance traveled ([legged_robot.py:255-273]())
- **Command Curriculum**: Velocity command ranges expand when tracking reward exceeds threshold ([legged_robot.py:344-356]())
- **Behavior Curriculum** (WTW): Gait period ranges and number of gait types increase with performance

For implementation details, see [Domain Randomization](#6) and [Curriculum Learning](#7).

Sources: [legged_gym/envs/base/legged_robot_config.py:158-193](), [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot.py:344-356]()

---

## Entry Points for Further Exploration

**For new users**:
- [Getting Started](#1.1): Installation and first training run
- [Basic Go2](#4.2.1): Simplest environment implementation
- [Training Pipeline](#5.1): Understanding the training workflow

**For researchers**:
- [Base Environment (LeggedRobot)](#4.1): Core RL loop and extension points
- [Simulator Abstraction Layer](#2.1): Adding new backends
- [Observation and Reward Architecture](#2.3): Designing new reward functions

**For method developers**:
- [Walk These Ways](#4.2.2): Periodic gait reward implementation
- [Teacher-Student](#4.2.3): Asymmetric training with privileged info
- [Explicit Estimator](#4.2.4): Concurrent policy and estimator training

**For deployment**:
- [Policy Export](#5.3): Converting models for real robots
- [Deployment to Real Robots](#5.4): Sim-to-real transfer considerations

Sources: Table of contents structure

---

