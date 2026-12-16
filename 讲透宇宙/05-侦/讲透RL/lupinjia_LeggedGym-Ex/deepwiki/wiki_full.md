# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [resources/robots/g1_description/g1_lab_cfg.py](resources/robots/g1_description/g1_lab_cfg.py)

</details>



This page covers installation, dependency configuration, basic usage, and the `SIMULATOR` environment variable mechanism used to select a physics backend. For a conceptual overview of what LeggedGym-Ex does and which robots and algorithms are available, see page 1 (Overview) and page 1.2 (Supported Robots and Methods). For details on how the simulator selection feeds into the rest of the runtime, see page 2.1 (Simulator Abstraction Layer).

---

## Prerequisites

### Python Version

The Python version you install determines which simulator backend is available. This is enforced directly in the import guard at [legged_gym/__init__.py:8-17]().

| Python Version | Available Backends | Notes |
|---|---|---|
| 3.6 – 3.8 | IsaacGym only | Automatic selection, no `SIMULATOR` env var needed |
| 3.10+ | Genesis or IsaacLab | Must set `SIMULATOR` environment variable |

> **Important**: There is no single Python version that supports all three backends simultaneously. IsaacGym requires Python ≤ 3.8, while Genesis and IsaacLab require Python ≥ 3.10.

Sources: [legged_gym/__init__.py:8-17](), [pyproject.toml:4]()

---

## Installation

The package is declared in [pyproject.toml]() with a set of core dependencies and three optional extras, one per simulator backend. The project structure defines three top-level packages: `legged_gym`, `rsl_rl`, and `resources` [pyproject.toml:44]().

### Step 1: Clone the repository

```bash
git clone https://github.com/lupinjia/LeggedGym-Ex
cd LeggedGym-Ex
```

### Step 2: Install with the appropriate extra

Choose exactly one of the following commands based on your target simulator.

| Backend | Command | Python Version |
|---|---|---|
| IsaacGym | `pip install -e .[isaacgym]` | 3.6 – 3.8 |
| Genesis | `pip install -e .[genesis]` | 3.10+ |
| IsaacLab | `pip install -e .[isaaclab]` | 3.10+ |

> **Note**: The extras pin specific CUDA-aware PyTorch builds [pyproject.toml:21-41](). Using a different extra or installing from a different source may produce version conflicts.

Sources: [pyproject.toml:1-45]()

### Core Dependencies (All Backends)

These are installed regardless of the chosen extra [pyproject.toml:5-19]():

| Package | Purpose |
|---|---|
| `torch` / `torchvision` | Neural network training (version determined by extra) |
| `tensorboard` | Training log visualization |
| `wandb` | Cloud experiment tracking (optional) |
| `trimesh` | Mesh terrain generation |
| `warp-lang` | GPU ray-tracing for depth cameras |
| `pygame` | Joystick input during inference |
| `scipy`, `numpy`, `pandas` | Numerical utilities |
| `matplotlib`, `xlsxwriter` | Plotting and data export |
| `tqdm` | Progress bars |

### Backend-Specific Versions

Versions are pinned to avoid incompatibilities with the simulator's own CUDA runtime [pyproject.toml:21-41]():

| Extra | PyTorch | CUDA | Simulator Package(s) |
|---|---|---|---|
| `isaacgym` | 2.4.1 | cu121 | `isaacgym==1.0rc4`, `onnx>=1.17.0` |
| `genesis` | 2.8.0 | cu126 | `genesis-world==0.3.14` |
| `isaaclab` | (via isaacsim) | — | `isaaclab==2.3.2.post1`, `isaacsim==5.1.0.0` |

Sources: [pyproject.toml:5-41]()

---

## Basic Usage

### Training a Policy

Training is initiated via `train.py`, which uses the task registry to create environments and start PPO training. The `--task` argument specifies which robot-method combination to use.

```bash
# IsaacGym (Python 3.8)
python train.py --task go2_wtw --num_envs 4096

# Genesis (Python 3.10+)
SIMULATOR=genesis python train.py --task go2_wtw --num_envs 4096

# IsaacLab (Python 3.10+)
SIMULATOR=isaaclab python train.py --task go2_wtw --num_envs 4096
```

**Common training arguments**:

| Argument | Default | Description |
|---|---|---|
| `--task` | *required* | Task name (e.g., `go2`, `go2_wtw`, `tron1_pf_ee`) |
| `--num_envs` | 4096 | Number of parallel environments |
| `--headless` | False | Run without visualization |
| `--max_iterations` | 5000 | Training iterations |

Checkpoints are saved every 500 iterations to `logs/<experiment_name>/<run_name>/model_*.pt`.

Sources: [README.md:35-37]()

### Playing Back a Trained Policy

Use `play.py` to visualize or test a trained policy:

```bash
# IsaacGym
python play.py --task go2_wtw --load_run <run_name>

# Genesis
SIMULATOR=genesis python play.py --task go2_wtw --load_run <run_name>

# IsaacLab
SIMULATOR=isaaclab python play.py --task go2_wtw --load_run <run_name>
```

For more details on inference and deployment, see page 5.2 (Running Inference) and page 5.3 (Policy Export).

Sources: [README.md:35-37]()

---

## Simulator Selection: The `SIMULATOR` Variable

At import time, `legged_gym/__init__.py` reads the `SIMULATOR` environment variable and sets the module-level constant `legged_gym.SIMULATOR` that all other modules depend on.

**Simulator Selection Logic**

```mermaid
flowchart TD
    A["import legged_gym"] --> B{"sys.version_info"}
    B --> |"< (3, 10)"| D["legged_gym.SIMULATOR = 'isaacgym'"]
    B --> |">= (3, 10)"| C{"os.getenv('SIMULATOR')"}
    C --> |"'genesis'"| E["legged_gym.SIMULATOR = 'genesis'"]
    C --> |"'isaaclab'"| F["legged_gym.SIMULATOR = 'isaaclab'"]
    C --> |"other/unset"| G["raise ValueError"]
    D --> H["import isaacgym"]
    E --> I["import genesis as gs"]
    F --> J["import isaaclab"]
```

Sources: [legged_gym/__init__.py:8-36]()

### Setting the `SIMULATOR` Variable

For **IsaacGym**, no variable is needed — the Python version determines it automatically:

```bash
# IsaacGym (Python 3.8)
python train.py --task go2
```

For **Genesis** or **IsaacLab** (Python 3.10+), the variable **must** be set:

```bash
# Genesis
export SIMULATOR=genesis
python train.py --task go2

# IsaacLab
export SIMULATOR=isaaclab
python train.py --task go2
```

Or set inline for a single command:

```bash
SIMULATOR=genesis python train.py --task go2
```

Sources: [legged_gym/__init__.py:8-17]()

---

## How `SIMULATOR` Propagates Through the Runtime

Once the `legged_gym.SIMULATOR` constant is set, it propagates through the runtime in two ways:

1. **`BaseTask.__init__`** reads it to instantiate the correct simulator class
2. **Simulator modules** guard their backend-specific imports with it

**Runtime Simulator Selection Flow**

```mermaid
flowchart TB
    EnvVar["os.getenv('SIMULATOR')"] --> Init["legged_gym/__init__.py:8-17\nSets legged_gym.SIMULATOR"]
    Init --> BaseTask["legged_gym/envs/base/base_task.py:41-48\nBaseTask.__init__()"]
    
    BaseTask --> CondGenesis{"SIMULATOR == 'genesis'"}
    BaseTask --> CondIsaacGym{"SIMULATOR == 'isaacgym'"}
    BaseTask --> CondIsaacLab{"SIMULATOR == 'isaaclab'"}
    
    CondGenesis --> |Yes| CreateGenesis["self.sim = GenesisSimulator()"]
    CondIsaacGym --> |Yes| CreateIsaacGym["self.sim = IsaacGymSimulator()"]
    CondIsaacLab --> |Yes| CreateIsaacLab["self.sim = IsaacLabSimulator()"]
    
    CreateGenesis --> SimInterface["Simulator ABC\nUnified interface"]
    CreateIsaacGym --> SimInterface
    CreateIsaacLab --> SimInterface
```

Sources: [legged_gym/__init__.py:8-36](), [legged_gym/envs/base/base_task.py:41-48]()

### Import Guards in Simulator Modules

Each simulator module guards its backend-specific imports with the same constant to avoid import errors when that backend is not installed:

| File | Import Guard |
|---|---|
| [legged_gym/simulator/genesis_simulator.py:10-11]() | `if SIMULATOR == "genesis": import genesis as gs` |
| [legged_gym/simulator/isaaclab_simulator.py:10-14]() | `if SIMULATOR == "isaaclab": from isaaclab.app import AppLauncher` |
| [legged_gym/simulator/isaacgym_simulator.py]() | `import isaacgym` (no guard; Python version already enforced) |

This design ensures that only the selected backend's dependencies need to be installed.

Sources: [legged_gym/simulator/genesis_simulator.py:10-11](), [legged_gym/simulator/isaaclab_simulator.py:10-14]()

---

## Package Structure

The repository is organized into three top-level Python packages [pyproject.toml:44]():

```
LeggedGym-Ex/
├── legged_gym/              # Core framework and environments
│   ├── __init__.py          # Sets SIMULATOR constant [line 8-36]
│   ├── envs/
│   │   ├── __init__.py      # task_registry.register() for all tasks
│   │   ├── base/
│   │   │   ├── base_task.py         # BaseTask: simulator instantiation
│   │   │   ├── legged_robot.py      # LeggedRobot: step/reward/obs/reset
│   │   │   ├── legged_robot_config.py
│   │   │   ├── legged_robot_ts.py   # Teacher-Student variant
│   │   │   ├── legged_robot_ee.py   # Explicit Estimator variant
│   │   │   └── legged_robot_waq.py  # DreamWaQ variant
│   │   ├── go2/             # GO2 quadruped variants (7+ methods)
│   │   │   ├── go2.py
│   │   │   ├── go2_wtw/     # Walk These Ways
│   │   │   ├── go2_ts/      # Teacher-Student
│   │   │   ├── go2_ee/      # Explicit Estimator
│   │   │   ├── go2_cat/     # Constraints as Terminations
│   │   │   ├── go2_dreamwaq/
│   │   │   └── go2_cts/     # Concurrent Teacher-Student
│   │   ├── tron1_pf/        # TRON1 point-foot biped
│   │   ├── tron1_sf/        # TRON1 sole-foot biped
│   │   ├── g1/              # G1 humanoid (12-DOF, 29-DOF)
│   │   └── bipedal_walker/
│   ├── simulator/
│   │   ├── simulator.py           # Simulator ABC (31 abstract methods)
│   │   ├── genesis_simulator.py   # GenesisSimulator
│   │   ├── isaacgym_simulator.py  # IsaacGymSimulator
│   │   └── isaaclab_simulator.py  # IsaacLabSimulator
│   └── utils/
│       ├── helpers.py       # get_args(), PolicyExporter, load checkpoints
│       ├── task_registry.py # TaskRegistry.make_env(), make_alg_runner()
│       ├── terrain.py       # Terrain generation (heightfield, trimesh)
│       └── logger.py        # Logger, QuadLogger
├── rsl_rl/                  # PPO algorithm and runner
│   ├── algorithms/
│   │   └── ppo.py           # PPO with clipped objective
│   ├── modules/
│   │   ├── actor_critic.py  # ActorCritic network
│   │   └── normalizer.py    # EmpiricalNormalization
│   └── runners/
│       ├── on_policy_runner.py  # Training loop, logging
│       └── on_policy_runner_ee.py  # Explicit Estimator training
├── resources/               # Robot assets
│   └── robots/
│       ├── go2/             # GO2 URDF, meshes
│       ├── tron1/           # TRON1 URDF, meshes
│       └── g1_description/  # G1 URDF, actuator configs
├── train.py                 # Training entry point
├── play.py                  # Inference entry point
└── pyproject.toml           # Package metadata and dependencies
```

**Key Code Entities**:

| Component | Primary Classes/Functions |
|---|---|
| Task Registration | `task_registry.register()`, `TaskRegistry.make_env()` |
| Environment Base | `BaseTask`, `LeggedRobot` |
| Simulator Abstraction | `Simulator` (ABC), `GenesisSimulator`, `IsaacGymSimulator`, `IsaacLabSimulator` |
| RL Algorithm | `PPO`, `OnPolicyRunner` |
| Policy Network | `ActorCritic`, `ActorCriticRecurrent` |
| Configuration | `LeggedRobotCfg`, `LeggedRobotCfgPPO` |

Sources: [pyproject.toml:44](), [README.md:1-71](), [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

---

## Choosing a Simulator Backend

Each backend offers different trade-offs between speed, realism, and features:

| Criterion | IsaacGym | Genesis | IsaacLab |
|---|---|---|---|
| **Training Speed** | Fastest | Fast | Slower |
| **Rendering Quality** | Basic | Good | Realistic (ray-traced) |
| **Physics Features** | Rigid bodies | Rigid + fluid + soft | Rigid bodies |
| **Python Version** | 3.6 – 3.8 | 3.10+ | 3.10+ |
| **Domain Randomization** | Creation-time only | Runtime | Runtime |
| **Depth Cameras** | WarpCam (custom) | Built-in GPU | ContactSensor API |
| **`SIMULATOR` Value** | *(automatic)* | `genesis` | `isaaclab` |
| **Maturity** | Stable | Experimental | Active development |

**Recommendation**:
- Use **IsaacGym** for fastest training when sim-to-real transfer is the goal
- Use **Genesis** for balanced speed and physics features (fluids, soft bodies)
- Use **IsaacLab** for realistic rendering and modern sensor APIs

Sources: [README.md:14-20]()

---

## Verifying the Installation

After installation, a quick check that the import resolves correctly:

```bash
# For Genesis
SIMULATOR=genesis python -c "from legged_gym import SIMULATOR; print(SIMULATOR)"
# Expected output: genesis

# For IsaacGym (Python 3.8)
python -c "from legged_gym import SIMULATOR; print(SIMULATOR)"
# Expected output: isaacgym
```

If the wrong Python version is paired with a `SIMULATOR` value, `legged_gym/__init__.py` raises a `ValueError` at import time [legged_gym/__init__.py:15]().

---

## Next Steps

- To understand the full training pipeline, see [Training and Inference](#6) and [Training Pipeline](#6.1).
- To understand how the simulator backends differ in implementation, see [Simulator Backends](#3).
- To browse the available robot environments, see [Environments](#4).
- For a complete configuration reference, see [Configuration Reference](#7).

---

# Page: Supported Robots and Methods

# Supported Robots and Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides an overview of the robot platforms and reinforcement learning methods currently implemented in LeggedGym-Ex. It serves as a reference for selecting appropriate robot-method combinations and understanding their maturity status. For detailed implementation specifics of individual methods, see their respective pages under [Environments](#4). For configuration and training procedures, see [Training and Deployment](#5).

---

## Robot-Method Compatibility Matrix

LeggedGym-Ex supports multiple robot platforms, each with varying RL method implementations. The following table shows which combinations are currently available:

| Robot Platform | Vanilla | WTW | TS | EE | CAT | DreamWaQ | CTS | SYSID | DeepMimic |
|----------------|---------|-----|----|----|-----|----------|-----|-------|-----------|
| **GO2** (Quadruped) | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | - |
| **TRON1_PF** (Biped Point Foot) | ✓ | ✓ | ✓ | ✓ | - | - | - | - | - |
| **TRON1_SF** (Biped Sole Foot) | ✓ | - | ✓ | - | - | - | - | - | - |
| **G1** (Humanoid) | - | - | ✓ | - | - | - | - | - | ✓ |

**Legend:**
- ✓ = Implemented and tested
- \- = Not yet implemented

**Sources:** [README.md:23-33](), [README.md:40-46]()

---

## Robot Platforms

### Platform Overview

```mermaid
graph TD
    subgraph "GO2_Quadruped"
        GO2["GO2<br/>12 DOF<br/>45 obs dims<br/>Quadruped"]
        GO2_ENV["legged_gym/envs/go2/"]
        
        GO2 --> GO2_ENV
        
        GO2_ENV --> GO2_VANILLA["go2/go2.py<br/>Vanilla RL"]
        GO2_ENV --> GO2_WTW["go2_wtw/go2_wtw.py<br/>Walk These Ways"]
        GO2_ENV --> GO2_TS["go2_ts/go2_ts.py<br/>Teacher-Student"]
        GO2_ENV --> GO2_EE["go2_ee/go2_ee.py<br/>Explicit Estimator"]
        GO2_ENV --> GO2_CAT["go2_cat/go2_cat.py<br/>Constraints as Terminations"]
        GO2_ENV --> GO2_WAQ["go2_dreamwaq/go2_dreamwaq.py<br/>DreamWaQ"]
        GO2_ENV --> GO2_CTS["go2_cts/go2_cts.py<br/>Concurrent TS"]
        GO2_ENV --> GO2_SYSID["go2_sysid/go2_sysid.py<br/>System ID"]
    end
    
    subgraph "TRON1_Biped"
        TRON1_PF["TRON1_PF<br/>6 DOF<br/>27 obs dims<br/>Point Foot"]
        TRON1_SF["TRON1_SF<br/>8 DOF<br/>33 obs dims<br/>Sole Foot"]
        TRON1_ENV["legged_gym/envs/tron1/"]
        
        TRON1_PF --> TRON1_ENV
        TRON1_SF --> TRON1_ENV
        
        TRON1_ENV --> TRON1_PF_ENV["tron1_pf/tron1_pf.py<br/>Point Foot Vanilla"]
        TRON1_ENV --> TRON1_PF_EE["tron1_pf_ee/tron1_pf_ee.py<br/>Point Foot EE"]
        TRON1_ENV --> TRON1_SF_ENV["tron1_sf/tron1_sf.py<br/>Sole Foot Vanilla"]
    end
    
    subgraph "G1_Humanoid"
        G1["G1<br/>12 DOF / 29 DOF<br/>Humanoid"]
        G1_ENV["legged_gym/envs/g1/"]
        
        G1 --> G1_ENV
        G1_ENV --> G1_TS["g1_ts/g1_ts.py<br/>Teacher-Student"]
        G1_ENV --> G1_MIMIC["g1_mimic/g1_mimic.py<br/>DeepMimic"]
    end
```

**Sources:** [README.md:40-46]()

### GO2 (Unitree Quadruped)

The GO2 is a 12-DOF quadruped robot that serves as the primary platform for method development. It provides the most complete coverage of RL methods.

**Specifications:**
- **DOF:** 12 (3 per leg: hip, thigh, calf)
- **Base Observations:** 45 dimensions (proprioceptive state)
- **Action Space:** 12 dimensions (joint position targets)
- **Deployment Status:** Sim and real-world validated

**Key Environment Variants:**

| Variant | Task Name | Environment Class | Primary Method |
|---------|-----------|-------------------|----------------|
| Vanilla | `go2` | `GO2` | Standard PPO |
| Walk These Ways | `go2_wtw` | `GO2WTW` | Periodic gait reward |
| Teacher-Student | `go2_ts` | `GO2TS` | Privileged learning |
| Explicit Estimator | `go2_ee` | `GO2EE` | Concurrent estimator training |
| Constraints as Terminations | `go2_cat` | `GO2CAT` | Safety constraints |
| DreamWaQ | `go2_dreamwaq` | `GO2DreamWaQ` | Terrain imagination |
| Concurrent TS | `go2_cts` | `GO2CTS` | Multi-signal teaching |
| System ID | `go2_sysid` | `GO2SYSID` | Dynamics learning |

**Sources:** [README.md:23-33](), [README.md:43]()

### TRON1 (Bipedal Robot)

TRON1 is available in two foot configurations, each with different DOF and control characteristics.

#### TRON1_PF (Point Foot)

**Specifications:**
- **DOF:** 6 (3 per leg: hip pitch/roll, knee)
- **Base Observations:** 27 dimensions
- **Frame Stacking:** 5 frames
- **Foot Type:** Point contact
- **Deployment Status:** Sim and real-world validated

**Environment Variants:**
- `tron1_pf`: Vanilla RL with periodic gait rewards
- `tron1_pf_ee`: Explicit Estimator variant
- `tron1_pf_wtw`: Walk These Ways variant
- `tron1_pf_ts`: Teacher-Student variant

#### TRON1_SF (Sole Foot)

**Specifications:**
- **DOF:** 8 (4 per leg: hip pitch/roll, knee, ankle)
- **Base Observations:** 33 dimensions
- **Frame Stacking:** 10 frames
- **Foot Type:** Sole contact with ankle joint
- **Initialization:** Sit pose with 70% probability
- **Deployment Status:** Simulation only

**Environment Variants:**
- `tron1_sf`: Vanilla RL
- `tron1_sf_ts`: Teacher-Student variant

**Sources:** [README.md:44-45]()

### G1 (Unitree Humanoid)

The G1 humanoid robot supports both reduced and full DOF configurations.

**Specifications:**
- **DOF Options:** 12 (lower body) or 29 (full body)
- **Motor Types:** 
  - WM-J8010: Hip, waist motors
  - WM-J4310: Knee motors
- **Primary Methods:** Teacher-Student, DeepMimic
- **Deployment Status:** Simulation only

**Environment Variants:**
- `g1_ts`: Teacher-Student locomotion
- `g1_mimic`: DeepMimic motion imitation

**Sources:** [README.md:46]()

---

## RL Methods

### Method Architecture Mapping

```mermaid
graph TB
    subgraph "Base_Classes"
        LR["LeggedRobot<br/>legged_gym/envs/base/legged_robot.py<br/>Core RL environment"]
        LRTS["LeggedRobotTS<br/>legged_gym/envs/base/legged_robot_ts.py<br/>Teacher-Student base"]
        LREE["LeggedRobotEE<br/>legged_gym/envs/base/legged_robot_ee.py<br/>Explicit Estimator base"]
        LRWAQ["LeggedRobotWaQ<br/>legged_gym/envs/base/legged_robot_waq.py<br/>DreamWaQ base"]
    end
    
    subgraph "Method_Specific_Features"
        WTW_FEAT["Periodic Gait Reward<br/>- quad_periodic_gait()<br/>- gait phase tracking<br/>- behavior params curriculum"]
        
        TS_FEAT["Teacher-Student<br/>- obs_history buffer<br/>- privileged_obs_buf<br/>- critic_obs computation"]
        
        EE_FEAT["Explicit Estimator<br/>- estimator_obs_buf<br/>- estimator_labels_buf<br/>- concurrent training"]
        
        WAQ_FEAT["DreamWaQ<br/>- vae_model inference<br/>- terrain_latent<br/>- imagination pipeline"]
        
        CAT_FEAT["Constraints as Terminations<br/>- constraint violations<br/>- early episode termination<br/>- safety penalties"]
    end
    
    LR --> WTW_FEAT
    LRTS --> TS_FEAT
    LREE --> EE_FEAT
    LRWAQ --> WAQ_FEAT
    LR --> CAT_FEAT
    
    subgraph "Robot_Implementations"
        WTW_FEAT --> GO2_WTW_IMPL["GO2WTW<br/>go2/go2_wtw/go2_wtw.py:322"]
        TS_FEAT --> GO2_TS_IMPL["GO2TS<br/>go2/go2_ts/go2_ts.py"]
        EE_FEAT --> GO2_EE_IMPL["GO2EE<br/>go2/go2_ee/go2_ee.py"]
        WAQ_FEAT --> GO2_WAQ_IMPL["GO2DreamWaQ<br/>go2/go2_dreamwaq/"]
        CAT_FEAT --> GO2_CAT_IMPL["GO2CAT<br/>go2/go2_cat/go2_cat.py"]
    end
```

**Sources:** [README.md:23-33]()

### Method Descriptions

#### Walk These Ways (WTW)

**Implementation:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:322]()

**Core Concept:** Periodic gait reward framework with behavior parameter curriculum for learning multiple gait types.

**Key Features:**
- **Gait Types:** Trot, Pronk, Pace, Bound
- **Phase Tracking:** Clock inputs for gait synchronization
- **Curriculum:** Progressive expansion of gait period ranges and foot clearance targets
- **Reward Function:** `quad_periodic_gait()` with phase-based contact expectations

**Applied To:** GO2, TRON1_PF

**Reference:** [Sim-to-Real Learning of All Common Bipedal Gaits via Periodic Reward Composition](https://arxiv.org/abs/2011.01387), [Walk These Ways: Tuning Robot Control for Generalization with Multiplicity of Behavior](https://gmargo11.github.io/walk-these-ways/)

#### Teacher-Student (TS)

**Implementation:** [legged_gym/envs/go2/go2_ts/]()

**Core Concept:** Asymmetric actor-critic training where the critic has access to privileged observations unavailable during deployment.

**Key Features:**
- **Privileged Observations:** 67-495 dimensions (terrain heights, friction, mass, etc.)
- **History Encoder:** 20-frame stacking for the student policy
- **Observation Buffers:** 
  - `obs_history`: Standard observations
  - `privileged_obs_buf`: Teacher-only information
  - `critic_obs`: Combined buffer for value function

**Applied To:** GO2, TRON1_PF, TRON1_SF, G1

**Reference:** [Rapid Locomotion via Reinforcement Learning](https://agility.csail.mit.edu/)

#### Explicit Estimator (EE)

**Implementation:** [legged_gym/envs/go2/go2_ee/]()

**Core Concept:** Concurrent training of a control policy and a state estimator that explicitly predicts privileged information from observation history.

**Key Features:**
- **Estimator Labels:** 17-24 dimensions (linear velocity, contact states, foot positions)
- **Observation History:** 20 frames for temporal context
- **Dual Optimization:** Policy and estimator trained jointly
- **Buffers:**
  - `estimator_obs_buf`: 20-frame stacked observations
  - `estimator_labels_buf`: Ground truth privileged states

**Applied To:** GO2, TRON1_PF

**Reference:** [Concurrent Training of a Control Policy and a State Estimator for Dynamic and Robust Legged Locomotion](https://arxiv.org/abs/2202.05481)

#### Constraints as Terminations (CAT)

**Implementation:** [legged_gym/envs/go2/go2_cat/]()

**Core Concept:** Convert safety constraints into episode termination conditions to guide exploration away from unsafe states.

**Key Features:**
- **Constraint Types:** Joint limits, collision detection, velocity bounds
- **Termination Logic:** Early episode end on constraint violation
- **Penalty Structure:** Negative rewards for approaching constraint boundaries

**Applied To:** GO2

**Reference:** [CaT: Constraints as Terminations for Legged Locomotion Reinforcement Learning](https://constraints-as-terminations.github.io/)

#### DreamWaQ

**Implementation:** [legged_gym/envs/go2/go2_dreamwaq/]()

**Core Concept:** Learn robust locomotion with implicit terrain representation using a VAE for terrain imagination.

**Key Features:**
- **VAE Model:** Encodes terrain into latent representation
- **Terrain Imagination:** Predicts next-state transitions
- **Implicit Encoding:** No explicit height maps needed during deployment
- **Robustness:** Generalizes to unseen terrain types

**Applied To:** GO2

**Reference:** [DreamWaQ: Learning Robust Quadrupedal Locomotion With Implicit Terrain Imagination via Deep Reinforcement Learning](https://arxiv.org/abs/2301.10602)

#### Concurrent Teacher-Student (CTS)

**Implementation:** [legged_gym/envs/go2/go2_cts/]()

**Core Concept:** Extended teacher-student paradigm with multiple teaching signals and progressive curriculum.

**Key Features:**
- **Multiple Teachers:** Different privileged information streams
- **Progressive Curriculum:** Gradual reduction of teacher assistance
- **Enhanced Distillation:** Improved knowledge transfer mechanisms

**Applied To:** GO2

**Reference:** [CTS: Concurrent Teacher-Student Reinforcement Learning for Legged Locomotion](https://clearlab-sustech.github.io/concurrentTS/)

#### System Identification (SYSID)

**Implementation:** [legged_gym/envs/go2/go2_sysid/]()

**Core Concept:** Learn robot dynamics and identify physical parameters for domain adaptation.

**Key Features:**
- **Parameter Estimation:** Mass, inertia, friction coefficients
- **Dynamics Learning:** Forward model prediction
- **Sim-to-Real Transfer:** Adapt to real robot parameters

**Applied To:** GO2

**Reference:** [Learning Agile Bipedal Motions on a Quadrupedal Robot](https://arxiv.org/abs/2311.05818)

#### Simple Policy Optimization (SPO)

**Implementation:** [legged_gym/envs/base/legged_robot_config.py]()

**Core Concept:** Streamlined PPO variant serving as a baseline method.

**Key Features:**
- **Simplified Architecture:** Reduced hyperparameter complexity
- **Efficient Training:** Fast convergence for baseline comparisons
- **Standard Observations:** No privileged information or history

**Applied To:** All robots (via base configuration)

**Reference:** [Simple Policy Optimization](https://github.com/MyRepositories-hub/Simple-Policy-Optimization)

**Sources:** [README.md:23-33]()

---

## Task Naming Convention

Tasks in LeggedGym-Ex follow a consistent naming pattern that combines robot platform and method identifier:

```
<robot>_<method>_<variant>
```

**Examples:**

| Task Name | Robot | Method | Variant |
|-----------|-------|--------|---------|
| `go2` | GO2 | Vanilla | - |
| `go2_wtw` | GO2 | Walk These Ways | - |
| `go2_ts` | GO2 | Teacher-Student | - |
| `go2_ee` | GO2 | Explicit Estimator | - |
| `tron1_pf` | TRON1 | Vanilla | Point Foot |
| `tron1_pf_ee` | TRON1 | Explicit Estimator | Point Foot |
| `tron1_sf` | TRON1 | Vanilla | Sole Foot |
| `g1_ts` | G1 | Teacher-Student | - |
| `g1_mimic` | G1 | DeepMimic | - |

**Task Registration:**

Tasks are registered in the task registry and referenced in training scripts. To use a task:

```bash
python legged_gym/scripts/train.py --task=go2_wtw
```

**Sources:** [README.md:23-33]()

---

## Deployment Status

The following table summarizes real-world deployment validation for each robot-method combination:

| Robot-Method | Simulation | Real-World | Video Documentation |
|--------------|------------|------------|---------------------|
| GO2 (all methods) | ✓ Tested | ✓ Validated | [Bilibili](https://www.bilibili.com/video/BV1FPedzZEdi/) |
| TRON1_PF | ✓ Tested | ✓ Validated | [Bilibili](https://www.bilibili.com/video/BV1MdePzcEvk/) |
| TRON1_SF | ✓ Tested | ⏳ Pending | - |
| G1 | ✓ Tested | ⏳ Pending | - |

**Legend:**
- ✓ = Completed and validated
- ⏳ = In development or testing
- \- = Not yet started

**Sources:** [README.md:40-46]()

---

## Development Roadmap

Current and planned expansions to robot and method support:

**Completed (from TODO list):**
- ✓ GO2 deployment (2025/07/25)
- ✓ Explicit Estimator support (2025/09/29)
- ✓ Teacher-Student implementation (2025/08/02)
- ✓ Constraints as Terminations (2025/10/23)
- ✓ TRON1_PF support (flat and rough terrain)
- ✓ DreamWaQ implementation (2025/11/27)
- ✓ TRON1_SF support (2026/02/13)
- ✓ IsaacSim simulator support (2026/02/15)
- ✓ DeepMimic implementation (2026/02/28)

**Planned:**
- ⏳ TRON1_WF (Wheel Foot) support
- ⏳ Warp-based depth camera implementation

**Sources:** [README.md:59-71]()

---

## Quick Reference: Method Selection Guide

| Use Case | Recommended Method | Robot Platforms |
|----------|-------------------|-----------------|
| Baseline training | Vanilla / SPO | All |
| Multiple gait types | WTW | GO2, TRON1_PF |
| Sim-to-real transfer | TS, EE | GO2, TRON1_PF |
| State estimation needed | EE | GO2, TRON1_PF |
| Safety-critical applications | CAT | GO2 |
| Terrain robustness | DreamWaQ | GO2 |
| Complex humanoid control | TS, DeepMimic | G1 |
| Research benchmarking | All methods | GO2 |

For detailed configuration and training procedures for each method, see [Training Pipeline](#5.1). For method-specific implementation details, see the respective environment pages under [Environments](#4).

**Sources:** [README.md:15-33]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



This page describes the overall layered design of LeggedGym-Ex: how entry-point scripts connect to the task registry, how the environment class hierarchy is structured, how the simulator abstraction decouples environments from physics backends, and how the rsl_rl training library fits in. For a high-level project overview, see the [Overview](#1). For installation and the `SIMULATOR` environment variable, see [Getting Started](#1.1).

---

## Layered Overview

LeggedGym-Ex implements a five-layer architecture with clear separation of concerns. Each layer depends only on the layer directly below it, enabling researchers to mix-and-match robots, RL methods, and simulators without code modification.

**System Layers Diagram**

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        CLI["Command Line Interface<br/>train.py, play.py"]
        Config["Configuration Files<br/>*_config.py"]
    end
    
    subgraph "Layer 2: Core Framework"
        TaskReg["Task Registry<br/>task_registry.register()"]
        Helpers["Utilities<br/>helpers.py"]
    end
    
    subgraph "Layer 3: RL Methods"
        WTW["Walk These Ways<br/>GO2WTW"]
        TS["Teacher-Student<br/>Go2TS, LeggedRobotTS"]
        EE["Explicit Estimator<br/>Go2EE, LeggedRobotEE"]
        CAT["Constraints as Terminations<br/>Go2CaT"]
        DreamWaQ["DreamWaQ<br/>Go2Dreamwaq"]
        CTS["Concurrent TS<br/>Go2CTS"]
        Vanilla["Vanilla RL<br/>GO2, TRON1PF"]
    end
    
    subgraph "Layer 4: Environment"
        BaseEnv["LeggedRobot<br/>Base Environment"]
        GO2["GO2 Environments"]
        TRON1["TRON1 Environments"]
        G1["G1 Environments"]
    end
    
    subgraph "Layer 5: Simulator Abstraction"
        SimBase["Simulator ABC<br/>31 abstract methods<br/>190+ properties"]
        IsaacGym["IsaacGymSimulator"]
        Genesis["GenesisSimulator"]
        IsaacLab["IsaacLabSimulator"]
    end
    
    CLI --> TaskReg
    Config --> TaskReg
    TaskReg --> Helpers
    
    TaskReg --> WTW
    TaskReg --> TS
    TaskReg --> EE
    TaskReg --> CAT
    TaskReg --> DreamWaQ
    TaskReg --> CTS
    TaskReg --> Vanilla
    
    WTW --> GO2
    TS --> GO2
    EE --> GO2
    CAT --> GO2
    DreamWaQ --> GO2
    CTS --> GO2
    Vanilla --> GO2
    
    EE --> TRON1
    TS --> TRON1
    Vanilla --> TRON1
    
    TS --> G1
    
    GO2 --> BaseEnv
    TRON1 --> BaseEnv
    G1 --> BaseEnv
    
    BaseEnv --> SimBase
    SimBase --> IsaacGym
    SimBase --> Genesis
    SimBase --> IsaacLab
```

**Layer Responsibilities:**

| Layer | Components | Responsibilities |
|---|---|---|
| **User Interface** | `train.py`, `play.py`, config files | Entry points, command-line arguments, configuration loading |
| **Core Framework** | `task_registry`, `helpers.py` | Environment factory, checkpoint loading, policy export |
| **RL Methods** | WTW, TS, EE, CAT, DreamWaQ, CTS, Vanilla | Algorithm-specific observation/reward/training logic |
| **Environment** | `LeggedRobot`, robot-specific classes | Observation computation, reward calculation, episode management, curriculum |
| **Simulator Abstraction** | `Simulator` ABC, concrete backends | Physics simulation, state updates, domain randomization |

Sources: [legged_gym/envs/base/base_task.py:1-67](), [legged_gym/envs/base/legged_robot.py:1-36](), [legged_gym/envs/__init__.py:81-96](), [legged_gym/simulator/simulator.py:1-633](), [README.md:1-71]()

---

## Simulator Selection

The active physics backend is chosen once at import time. `legged_gym/__init__.py` reads either Python version or the `SIMULATOR` environment variable to set the module-level constant `SIMULATOR`.

| Python Version | `SIMULATOR` env var | Backend selected |
|---|---|---|
| 3.6 – 3.8 | (not checked) | `"isaacgym"` |
| ≥ 3.10 | `genesis` | `"genesis"` |
| ≥ 3.10 | `isaaclab` | `"isaaclab"` |

Sources: [legged_gym/__init__.py:1-36]()

`BaseTask.__init__` reads the `SIMULATOR` constant and constructs the matching simulator object [legged_gym/envs/base/base_task.py:41-48]():

```python
if SIMULATOR == "genesis":
    self.simulator = GenesisSimulator(cfg, sim_params, sim_device, self.headless)
elif SIMULATOR == "isaacgym":
    self.simulator = IsaacGymSimulator(cfg, sim_params, sim_device, self.headless)
elif SIMULATOR == "isaaclab":
    self.simulator = IsaacLabSimulator(cfg, sim_params, sim_device, self.headless)
```

From that point onward, every layer above interacts only with `self.simulator`, an instance of the abstract `Simulator` base class. No environment or training code imports a backend-specific class directly.

---

## Environment Class Hierarchy

The environment hierarchy uses a three-tier inheritance pattern that separates base functionality, method-specific capabilities, and robot implementations.

**Environment Inheritance Diagram**

```mermaid
graph TB
    subgraph "Tier 1: Base Layer"
        BaseTask["BaseTask<br/>Framework Integration"]
        LeggedRobot["LeggedRobot<br/>Core RL Environment<br/>• 4096 parallel envs<br/>• Observation computation<br/>• Reward aggregation<br/>• Termination checking<br/>• Curriculum learning"]
        BaseTask --> LeggedRobot
    end
    
    subgraph "Tier 2: Specialized Types"
        LeggedRobotTS["LeggedRobotTS<br/>Teacher-Student<br/>• obs_history<br/>• critic_obs<br/>• privileged_obs<br/>• frame stacking"]
        
        LeggedRobotEE["LeggedRobotEE<br/>Explicit Estimator<br/>• estimator_features<br/>• estimator_labels<br/>• state prediction"]
        
        LeggedRobotWaQ["LeggedRobotWaQ<br/>DreamWaQ<br/>• VAE inference<br/>• terrain imagination"]
        
        LeggedRobot --> LeggedRobotTS
        LeggedRobot --> LeggedRobotEE
        LeggedRobot --> LeggedRobotWaQ
    end
    
    subgraph "Tier 3: Robot Implementations"
        GO2["GO2<br/>Vanilla RL<br/>45 obs, 12 actions"]
        GO2WTW["GO2WTW<br/>Walk These Ways<br/>Periodic gait reward"]
        GO2TS["GO2TS<br/>Teacher-Student<br/>20 frame history"]
        GO2EE["GO2EE<br/>Explicit Estimator<br/>24 estimator labels"]
        GO2CAT["GO2CAT<br/>Constraints as Terminations"]
        GO2DreamWaQ["GO2DreamWaQ<br/>DreamWaQ"]
        GO2CTS["GO2CTS<br/>Concurrent TS"]
        
        TRON1PF["TRON1PF<br/>Point Foot Biped<br/>27 obs, 6 DOF"]
        TRON1SF["TRON1SF<br/>Sole Foot Biped<br/>33 obs, 8 DOF"]
        
        G1TS["G1TS<br/>Humanoid TS"]
        
        LeggedRobot --> GO2
        LeggedRobotTS --> GO2WTW
        LeggedRobotTS --> GO2TS
        LeggedRobotEE --> GO2EE
        LeggedRobot --> GO2CAT
        LeggedRobotWaQ --> GO2DreamWaQ
        LeggedRobot --> GO2CTS
        
        LeggedRobot --> TRON1SF
        LeggedRobotEE --> TRON1PF
        
        LeggedRobotTS --> G1TS
    end
```

Sources: [legged_gym/envs/base/base_task.py:9-66](), [legged_gym/envs/base/legged_robot.py:16-36](), [legged_gym/envs/__init__.py:32-96]()

**Inheritance Tiers:**

| Tier | Purpose | Examples |
|---|---|---|
| **Base Layer** | Provides core RL functionality shared by all environments | `BaseTask`, `LeggedRobot` |
| **Specialized Types** | Adds method-specific capabilities (history buffers, estimator labels, VAE) | `LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ` |
| **Robot Implementations** | Combines robot specifics with method choices | `GO2`, `GO2WTW`, `GO2TS`, `TRON1PF`, `G1TS` |

This design allows mixing robot platforms with RL methods through inheritance composition rather than duplication.

### BaseTask

[legged_gym/envs/base/base_task.py]() is the root of the environment hierarchy. Its responsibilities are:

- Allocate shared PyTorch buffers: `obs_buf`, `rew_buf`, `reset_buf`, `episode_length_buf`, `privileged_obs_buf`.
- Instantiate the correct `Simulator` subclass based on `SIMULATOR`.
- Declare abstract `step()` and `reset_idx()` that subclasses must implement.
- Provide `num_envs`, `num_obs`, `num_privileged_obs`, `num_actions` properties for the training library.

### Specialized Environment Types

Intermediate classes extend `LeggedRobot` to add method-specific observation processing:

**LeggedRobotTS** ([legged_gym/envs/base/legged_robot_ts.py]()): Teacher-student asymmetric training
- Maintains `obs_history_deque` for 20-frame history stacking
- Maintains `critic_obs_deque` for privileged observation buffer
- Overrides `compute_observations()` to populate both actor and critic observation streams

**LeggedRobotEE** ([legged_gym/envs/base/legged_robot_ee.py]()): Explicit state estimator
- Adds `estimator_features` (20-frame observation history) 
- Adds `estimator_labels` (24-dim ground truth: linear velocity, contact states, feet positions)
- Provides data for concurrent policy + estimator training

**LeggedRobotWaQ** ([legged_gym/envs/base/legged_robot_waq.py]()): DreamWaQ terrain imagination
- Maintains `next_state_buf` for VAE training
- Computes `explicit_labels_buf` for terrain representation learning
- Supports implicit terrain encoding through variational autoencoder

### LeggedRobot

[legged_gym/envs/base/legged_robot.py]() extends `BaseTask` and provides the full per-step lifecycle. It manages 4096 parallel environments and delegates all physics I/O to `self.simulator` using only the abstract `Simulator` interface.

**Per-step Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Runner as "Runner (rsl_rl)"
    participant Env as "LeggedRobot"
    participant Sim as "Simulator (ABC)"

    Runner->>Env: "step(actions)"
    Env->>Env: "_pre_sim_step(actions)"
    Note over Env: "Clip actions, update history"
    Env->>Sim: "step(actions)"
    Note over Sim: "Physics advances"
    Env->>Sim: "post_physics_step()"
    Note over Sim: "Refresh states"
    Env->>Env: "_post_physics_step_callback()"
    Note over Env: "Resample commands, push robots"
    Env->>Env: "check_termination()"
    Note over Env: "Contact/gravity checks"
    Env->>Env: "compute_reward()"
    Note over Env: "Iterate reward_functions"
    Env->>Env: "reset_idx(env_ids)"
    Env->>Sim: "reset_idx(env_ids)"
    Env->>Sim: "update_depth_images()"
    Env->>Env: "compute_observations()"
    Note over Env: "Concatenate state + noise"
    Env-->>Runner: "obs_buf, privileged_obs_buf,<br/>rew_buf, reset_buf, extras"
```

Sources: [legged_gym/envs/base/legged_robot.py:37-76]()

**Key Methods and Their Roles:**

| Method | Location | Role |
|---|---|---|
| `step(actions)` | [legged_robot.py:37-53]() | Clips actions, calls `_pre_sim_step`, drives `simulator.step`, then `post_physics_step` |
| `post_physics_step()` | [legged_robot.py:55-76]() | Calls termination, reward, reset, and observation in order |
| `check_termination()` | [legged_robot.py:78-93]() | Sets `reset_buf` based on contact forces, projected gravity, and time limits |
| `compute_reward()` | [legged_robot.py:151-169]() | Iterates `reward_functions` list; clips if `only_positive_rewards` is enabled |
| `compute_observations()` | [legged_robot.py:171-223]() | Concatenates `simulator` state properties into `obs_buf` and `privileged_obs_buf` |
| `reset_idx(env_ids)` | [legged_robot.py:95-150]() | Calls `_reset_dofs`, `_reset_root_states`, `simulator.reset_idx`; logs episode sums |
| `_prepare_reward_function()` | [legged_robot.py:419-442]() | Scans `cfg.rewards.scales` for non-zero entries, resolves `_reward_<name>` methods by name |
| `_init_buffers()` | [legged_robot.py:388-417]() | Allocates `commands`, `actions`, `last_actions`, `feet_air_time`, action queue |
| `_update_terrain_curriculum()` | [legged_robot.py:255-273]() | Moves environments to harder/easier terrains based on distance traveled |
| `_update_command_curriculum()` | [legged_robot.py:344-356]() | Increases velocity command ranges when tracking performance exceeds threshold |

---

## Simulator Abstraction Layer

The abstract `Simulator` class in [legged_gym/simulator/simulator.py:6-633]() defines the contract that all physics backends must satisfy. It declares **31 abstract methods** and **190+ properties** that provide a uniform interface to robot state and physics operations. `LeggedRobot` and its subclasses read robot state only through `Simulator` properties and call actions only through `Simulator` methods.

**Simulator ABC Interface Contract**

```mermaid
graph TB
    subgraph "Simulator ABC"
        Abstract["Simulator (ABC)<br/>31 Abstract Methods<br/>190+ Properties"]
        
        PublicAPI["Public API<br/>• step(actions)<br/>• reset_idx(env_ids)<br/>• post_physics_step()<br/>• update_sensors()<br/>• push_robots()"]
        
        ProtectedAPI["Protected API<br/>• _create_sim()<br/>• _create_envs()<br/>• _init_buffers()<br/>• _compute_torques()<br/>• _randomize_friction/mass/com/pd_gain"]
        
        Properties["190+ Properties<br/>State: base_pos/quat/lin_vel/ang_vel<br/>DOF: dof_pos/vel, torques<br/>Contact: link_contact_forces<br/>Terrain: measured_heights<br/>DR: dr_friction_values/added_base_mass"]
        
        Abstract --> PublicAPI
        Abstract --> ProtectedAPI
        Abstract --> Properties
    end
    
    subgraph "Concrete Implementations"
        ILab["IsaacLabSimulator<br/>• SimulationContext<br/>• Articulation<br/>• ContactSensor<br/>• Runtime DR"]
        
        Gen["GenesisSimulator<br/>• gs.Scene<br/>• gs.Entity<br/>• Batch build<br/>• Built-in sensors"]
        
        IGym["IsaacGymSimulator<br/>• gymapi.Gym<br/>• Per-env creation<br/>• WarpCam<br/>• Creation-time DR"]
    end
    
    Abstract --> ILab
    Abstract --> Gen
    Abstract --> IGym
```

Sources: [legged_gym/simulator/simulator.py:6-633](), [legged_gym/simulator/__init__.py:1-4]()

**Key Simulator Methods:**

| Category | Methods | Purpose |
|---|---|---|
| **Simulation** | `step()`, `post_physics_step()` | Advance physics, refresh states |
| **Reset** | `reset_idx()`, `reset_dofs()`, `reset_root_states()` | Reset environments, DOF states, root states |
| **Sensors** | `update_sensors()`, `update_depth_images()` | Update sensor readings |
| **Curriculum** | `update_terrain_curriculum()` | Move environments between terrain difficulties |
| **Perturbations** | `push_robots()`, `push_links()` | Apply domain randomization forces |
| **Visualization** | `draw_debug_vis()`, `set_viewer_camera()` | Debug rendering |

**Key Simulator Properties:**

| Category | Properties | Description |
|---|---|---|
| **Base State** | `base_pos`, `base_quat`, `base_lin_vel`, `base_ang_vel`, `projected_gravity` | Root body kinematics |
| **DOF State** | `dof_pos`, `dof_vel`, `last_dof_vel`, `torques` | Joint positions, velocities, torques |
| **Contact** | `link_contact_forces`, `link_contact_states` | Contact forces on all links |
| **Feet** | `feet_pos`, `feet_vel`, `last_feet_vel` | Foot kinematics |
| **Terrain** | `measured_heights`, `height_around_feet`, `normal_vector_around_feet` | Terrain sampling |
| **Domain Rand** | `dr_friction_values`, `dr_added_base_mass`, `dr_base_com_bias`, `dr_kp_scale`, `dr_kd_scale` | Privileged information |
| **Limits** | `dof_pos_limits`, `dof_vel_limits`, `torque_limits` | Joint limits |
| **Indices** | `feet_indices`, `termination_contact_indices`, `penalized_contact_indices` | Link/contact index mappings |

**Concrete Backend Implementations:**

| Class | File | Physics Engine | Key Characteristics |
|---|---|---|---|
| `IsaacGymSimulator` | `legged_gym/simulator/isaacgym_simulator.py` | PhysX via Isaac Gym | Per-environment creation loop, domain randomization at creation time, WarpCam depth sensors |
| `GenesisSimulator` | `legged_gym/simulator/genesis_simulator.py` | Genesis rigid solver | Batch scene building, GPU-accelerated physics, built-in depth cameras |
| `IsaacLabSimulator` | `legged_gym/simulator/isaaclab_simulator.py` | PhysX via Isaac Lab | Clone-based parallel environments, runtime domain randomization, modern sensor APIs |

The simulator abstraction is the cornerstone of LeggedGym-Ex's flexibility. By ensuring all backends implement the same 31 methods and 190+ properties, environments remain portable across physics engines without any code changes.

For detailed documentation of each backend, see [Simulator Backends](#3).

---

## Task Registry

All environments are registered in [legged_gym/envs/__init__.py:83-96]() using:

```python
task_registry.register("go2", GO2, GO2Cfg(), GO2CfgPPO())
task_registry.register("go2_ts", Go2TS, Go2TSCfg(), Go2TSCfgPPO())
# ... etc.
```

`task_registry` maps a string name to a triple `(EnvClass, env_cfg_instance, ppo_cfg_instance)`. `train.py` and `play.py` pass the task name as a CLI argument; the registry's `make_env` and `make_alg_runner` methods create the environment and training runner from that name.

For the full registry API description, see [Task Registry](#2.3).

---

## Configuration System

Every environment has two associated config classes, both derived from `BaseConfig`:

| Base Config Class | Purpose |
|---|---|
| `LeggedRobotCfg` | Environment parameters: terrain, control, rewards, domain randomization, sensors |
| `LeggedRobotCfgPPO` | Training parameters: policy network dims, PPO hyperparameters, runner class names |

`LeggedRobotCfgPPO.runner` contains three string fields that the runner uses to dynamically look up classes by name at training start:

| Field | Default value | Selects |
|---|---|---|
| `runner_class_name` | `'OnPolicyRunner'` | The runner object managing the training loop |
| `policy_class_name` | `'ActorCritic'` | The actor-critic network architecture |
| `algorithm_class_name` | `'PPO'` | The RL update algorithm |

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

Concrete robot configurations inherit from `LeggedRobotCfg` / `LeggedRobotCfgPPO` and override only the fields they need to change. For example, `Go2TSCfg` inherits from `LeggedRobotTSCfg` which itself inherits from `LeggedRobotCfg` [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-92]().

For the full configuration reference, see [Configuration Reference](#7).

---

## Training Library Integration

The rsl_rl library sits above the environment layer. Each PPO variant pairs a runner, a storage class, and a policy module:

| Variant | Runner | Policy Module | Storage |
|---|---|---|---|
| Base PPO | `OnPolicyRunner` | `ActorCritic` | `RolloutStorage` |
| Teacher-Student | `TSRunner` | `ActorCriticTS` | `RolloutStorageTS` |
| Explicit Estimator | `EERunner` | `ActorCriticEE` | `RolloutStorageEE` |
| DreamWaQ | `DreamWaQRunner` | `ActorCriticDreamWaQ` | — |
| Concurrent TS | `CTSRunner` | `ActorCriticCTS` | `RolloutStorageCTS` |

The runner communicates with the environment exclusively through the `VecEnv`-style interface: `env.step(actions)` → `(obs, privileged_obs, rewards, dones, extras)` and `env.reset()`.

For details on each algorithm, see [Reinforcement Learning Algorithms](#5). For the end-to-end training walkthrough, see [Training Pipeline](#6.1).

---

# Page: Simulator Abstraction Layer

# Simulator Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



## Purpose and Scope

This page documents the `Simulator` abstract base class defined in `legged_gym/simulator/simulator.py`, the mechanism `BaseTask` uses to instantiate a concrete backend, and the full contract any new backend must satisfy. This page covers the interface only. For implementation details of each specific backend, see the pages for [Isaac Gym](#3.1), [Genesis](#3.2), and [Isaac Lab](#3.3). For how `LeggedRobot` consumes the simulator object, see [Environment System](#2.2).

---

## Backend Selection

The active backend is determined at import time in `legged_gym/__init__.py` by inspecting the Python version and the `SIMULATOR` environment variable.

**Backend resolution logic** ([legged_gym/__init__.py:8-17]()):

| Python version | `SIMULATOR` env var | Resolved backend |
|---|---|---|
| >= 3.10 | `genesis` | `"genesis"` |
| >= 3.10 | `isaaclab` | `"isaaclab"` |
| >= 3.10 | anything else | `ValueError` |
| 3.6 – 3.8 | *(ignored)* | `"isaacgym"` (auto) |

The resolved `SIMULATOR` string is then used by `BaseTask.__init__` to instantiate exactly one concrete simulator ([legged_gym/envs/base/base_task.py:41-48]()):

```
if SIMULATOR == "genesis"  →  GenesisSimulator(...)
if SIMULATOR == "isaacgym" →  IsaacGymSimulator(...)
if SIMULATOR == "isaaclab" →  IsaacLabSimulator(...)
```

The resulting object is stored as `self.simulator` on the `BaseTask` instance and is the sole interface through which all environment code touches the physics engine.

Sources: [legged_gym/__init__.py:1-36](), [legged_gym/envs/base/base_task.py:1-49](), [legged_gym/simulator/__init__.py:1-4]()

---

## Class Hierarchy

**Simulator class hierarchy and concrete backends**

```mermaid
classDiagram
    class Simulator {
        <<abstract>>
        +step()
        +post_physics_step()
        +reset_idx(env_ids)
        +reset_dofs(env_ids, dof_pos, dof_vel)
        +reset_root_states(env_ids, ...)
        +update_sensors()
        +update_terrain_curriculum(env_ids, ...)
        +push_robots()
        +draw_debug_vis()
        +set_viewer_camera(eye, target)
        #_parse_cfg()
        #_create_sim()
        #_create_envs()
        #_init_buffers()
        #_init_height_points()
        #_get_env_origins()
        #_update_surrounding_heights()
        #_check_base_pos_out_of_bound()
        #_compute_torques(actions)
        #_init_domain_params()
        #_randomize_friction(env_ids)
        #_randomize_base_mass(env_ids)
        #_randomize_com_displacement(env_ids)
        #_randomize_joint_armature(env_ids)
        #_randomize_joint_friction(env_ids)
        #_randomize_joint_damping(env_ids)
        #_randomize_pd_gain(env_ids)
    }
    class IsaacGymSimulator {
        +step(actions)
        +post_physics_step()
    }
    class GenesisSimulator {
        +step(actions)
        +post_physics_step()
    }
    class IsaacLabSimulator {
        +step(actions)
        +post_physics_step()
    }
    Simulator <|-- IsaacGymSimulator
    Simulator <|-- GenesisSimulator
    Simulator <|-- IsaacLabSimulator
```

Sources: [legged_gym/simulator/simulator.py:1-35](), [legged_gym/simulator/isaacgym_simulator.py:17-29](), [legged_gym/simulator/genesis_simulator.py:14-17](), [legged_gym/simulator/isaaclab_simulator.py:17-26]()

---

## Constructor Protocol

`Simulator.__init__` ([legged_gym/simulator/simulator.py:7-18]()) performs four operations in a fixed order that every subclass must respect when calling `super().__init__()`:

```mermaid
sequenceDiagram
    participant C as "concrete subclass __init__"
    participant S as "Simulator.__init__"
    C->>S: "super().__init__(cfg, sim_params, device, headless)"
    S->>S: "_parse_cfg()"
    S->>S: "_create_sim()"
    S->>S: "_create_envs()"
    S->>S: "_init_buffers()"
    S-->>C: "return"
```

`_parse_cfg` → `_create_sim` → `_create_envs` → `_init_buffers` is the invariant ordering. Subclasses that need pre-initialization (e.g., `IsaacGymSimulator` acquires the gym handle before calling `super()`) do so before the `super().__init__` call.

Sources: [legged_gym/simulator/simulator.py:7-18](), [legged_gym/simulator/isaacgym_simulator.py:18-29](), [legged_gym/simulator/genesis_simulator.py:15-17](), [legged_gym/simulator/isaaclab_simulator.py:24-26]()

---

## Public Method Contract

These are the methods `LeggedRobot` and other environment classes call on `self.simulator`. Every concrete backend must implement all of them.

### Core Simulation Loop

| Method | Signature | Role |
|---|---|---|
| `step` | `step(actions: Tensor)` | Apply torques, step physics (with decimation), refresh tensors. |
| `post_physics_step` | `post_physics_step()` | Recompute derived quantities (velocities in base frame, projected gravity, feet positions, contact forces, terrain heights). Called once per policy step after `step`. |

### Reset

| Method | Signature | Role |
|---|---|---|
| `reset_idx` | `reset_idx(env_ids: Tensor)` | Run all domain randomization for the given environments, then clear history buffers (`_last_dof_vel`, etc.). Does **not** set DOF or root state — the environment layer does that separately. |
| `reset_dofs` | `reset_dofs(env_ids, dof_pos, dof_vel)` | Write specific DOF positions and velocities to the physics engine for the given environments. |
| `reset_root_states` | `reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)` | Write base position, orientation, and velocity to the physics engine. Quaternion convention across all simulators is **xyzw**; each backend converts internally if the simulator uses wxyz. |

### Terrain and Sensors

| Method | Signature | Role |
|---|---|---|
| `update_sensors` | `update_sensors()` | Trigger sensor updates (depth cameras, lidar). No-op if no sensors are configured. |
| `update_terrain_curriculum` | `update_terrain_curriculum(env_ids, move_up, move_down)` | Advance or retreat the terrain difficulty level for specific environments and update `_env_origins` accordingly. |

### Domain Randomization

| Method | Signature | Role |
|---|---|---|
| `push_robots` | `push_robots()` | Apply a random horizontal impulse to all robots. The actual velocity is stored in `dr_rand_push_vels`. |

### Visualization

| Method | Signature | Role |
|---|---|---|
| `draw_debug_vis` | `draw_debug_vis()` | Draw height measurement points or other debug geometry. Slows simulation; intended for inspection only. |
| `set_viewer_camera` | `set_viewer_camera(eye: np.ndarray, target: np.ndarray)` | Move the viewer camera. Used by `play.py` to follow the robot. |

Sources: [legged_gym/simulator/simulator.py:21-103]()

---

## Protected Method Contract

These are the internal building blocks called from `__init__` and from public methods. They are abstract, so each backend must provide its own implementation.

**Initialization group** (called once during construction):

| Method | Role |
|---|---|
| `_parse_cfg` | Read scalar parameters from `cfg` (e.g., control dt, decimation, sensor flags). |
| `_create_sim` | Initialize the physics engine, load terrain mesh or heightfield. |
| `_create_envs` | Load URDF, clone environments, find link/DOF indices for feet, termination, and penalization. |
| `_init_buffers` | Allocate all PyTorch tensors for states, PD gains, height points, depth images. |
| `_init_height_points` | Build the `(num_envs, num_height_points, 3)` grid in the base frame used by `_update_surrounding_heights`. |
| `_get_env_origins` | Assign `_env_origins` from terrain curriculum data (heightfield/trimesh) or compute a grid (plane). |
| `_init_domain_params` | Allocate and initialize DR parameter tensors (`_friction_values`, `_added_base_mass`, etc.). |

**Per-step group** (called inside `step` / `post_physics_step`):

| Method | Role |
|---|---|
| `_compute_torques(actions)` | Convert normalized actions to joint torques using PD control or direct torque mode. Applies action scaling and DOF limits. |
| `_update_surrounding_heights` | Sample the heightfield at points around the robot base and write results to `_measured_heights`. |
| `_check_base_pos_out_of_bound` | Detect robots that have wandered outside the terrain bounds; used to trigger resets. |

**Domain randomization group** (called from `reset_idx` / `_create_envs`):

| Method | Env-level toggle |
|---|---|
| `_randomize_friction(env_ids)` | `cfg.domain_rand.randomize_friction` |
| `_randomize_base_mass(env_ids)` | `cfg.domain_rand.randomize_base_mass` |
| `_randomize_com_displacement(env_ids)` | `cfg.domain_rand.randomize_com_displacement` |
| `_randomize_joint_armature(env_ids)` | `cfg.domain_rand.randomize_joint_armature` |
| `_randomize_joint_friction(env_ids)` | `cfg.domain_rand.randomize_joint_friction` |
| `_randomize_joint_damping(env_ids)` | `cfg.domain_rand.randomize_joint_damping` |
| `_randomize_pd_gain(env_ids)` | `cfg.domain_rand.randomize_pd_gain` |

Each method samples values from the corresponding range in `cfg.domain_rand`, writes them into the per-environment DR buffer, and pushes the values into the physics engine.

Sources: [legged_gym/simulator/simulator.py:105-240]()

---

## Property Contract

All state buffers are exposed as read-only Python `@property` accessors. The environment layer reads these without accessing private `_` attributes directly.

**Data flow from properties to environment**

```mermaid
flowchart LR
    subgraph "Simulator (physics)"
        phys["physics engine"]
        phys --> bp["_base_pos"]
        phys --> bq["_base_quat"]
        phys --> blv["_base_lin_vel"]
        phys --> bav["_base_ang_vel"]
        phys --> pg["_projected_gravity"]
        phys --> dp["_dof_pos"]
        phys --> dv["_dof_vel"]
        phys --> fp["_feet_pos"]
        phys --> fv["_feet_vel"]
        phys --> lcf["_link_contact_forces"]
        phys --> mh["_measured_heights"]
    end
    subgraph "Properties (public)"
        bp --> base_pos["base_pos"]
        bq --> base_quat["base_quat"]
        blv --> base_lin_vel["base_lin_vel"]
        bav --> base_ang_vel["base_ang_vel"]
        pg --> projected_gravity["projected_gravity"]
        dp --> dof_pos["dof_pos"]
        dv --> dof_vel["dof_vel"]
        fp --> feet_pos["feet_pos"]
        fv --> feet_vel["feet_vel"]
        lcf --> link_contact_forces["link_contact_forces"]
        mh --> measured_heights["measured_heights"]
    end
    subgraph "LeggedRobot (consumer)"
        base_pos --> lr["compute_observations / compute_reward"]
        base_lin_vel --> lr
        projected_gravity --> lr
        dof_pos --> lr
        feet_pos --> lr
        link_contact_forces --> lr
        measured_heights --> lr
    end
```

**Complete property reference:**

| Property | Shape | Description |
|---|---|---|
| `base_pos` | `(num_envs, 3)` | Base position in world frame. |
| `base_quat` | `(num_envs, 4)` | Base orientation in world frame, **xyzw** order. |
| `base_euler` | `(num_envs, 3)` | Base euler angles derived from `base_quat`. |
| `base_lin_vel` | `(num_envs, 3)` | Linear velocity in base frame. |
| `base_ang_vel` | `(num_envs, 3)` | Angular velocity in base frame. |
| `projected_gravity` | `(num_envs, 3)` | Gravity vector rotated into base frame. |
| `dof_pos` | `(num_envs, num_dof)` | Joint positions for action DOFs. |
| `dof_vel` | `(num_envs, num_dof)` | Joint velocities for action DOFs. |
| `last_dof_vel` | `(num_envs, num_dof)` | Joint velocities from the previous step. |
| `feet_pos` | `(num_envs, num_feet, 3)` | Foot link positions in world frame. |
| `feet_vel` | `(num_envs, num_feet, 3)` | Foot link velocities in world frame. |
| `last_feet_vel` | `(num_envs, num_feet, 3)` | Foot velocities from the previous step. |
| `torques` | `(num_envs, num_dof)` | Torques applied in the most recent `step`. |
| `torque_limits` | `(num_dof,)` | Per-joint torque limits from the robot URDF. |
| `dof_pos_limits` | `(num_dof, 2)` | Soft DOF position limits (scaled by `soft_dof_pos_limit`). |
| `dof_vel_limits` | `(num_dof,)` | DOF velocity limits. |
| `link_contact_forces` | `(num_envs, num_links, 3)` | Net contact force on each link. |
| `link_contact_states` | `(num_envs, num_tracked_links)` | Binary contact state (force > 1 N threshold). |
| `measured_heights` | `(num_envs, num_height_points)` | Terrain heights at the sampling grid around the base. |
| `normal_vector_around_feet` | `(num_envs, num_feet * 3)` | Terrain normal vectors sampled around each foot. |
| `height_around_feet` | `(num_envs, num_feet, 9)` | Terrain heights at a 3×3 grid around each foot. |
| `feet_indices` | `list[int]` | Foot link indices in the articulation body list. |
| `feet_contact_indices` | `list[int]` | Foot link indices in the contact sensor list (may differ from `feet_indices` in IsaacLab). |
| `termination_contact_indices` | `list[int]` | Indices of links whose contact triggers episode termination. |
| `penalized_contact_indices` | `list[int]` | Indices of links whose contact incurs a reward penalty. |
| `terrain_types` | `(num_envs,)` | Terrain type column assignment per environment. |
| `terrain_levels` | `(num_envs,)` | Terrain difficulty level per environment. |
| `env_origins` | `(num_envs, 3)` | World-frame spawn origin for each environment. |
| `custom_origins` | `bool` | `True` when using heightfield/trimesh curriculum, `False` for flat grid. |
| `base_init_pos` | `(3,)` | Initial base position from config. |
| `base_init_quat` | `(4,)` | Initial base quaternion (xyzw) from config. |
| `default_dof_pos` | `(1, num_dof)` | Default joint angles from config. |
| `dr_friction_values` | `(num_envs, 1)` | Per-env friction coefficient (DR). |
| `dr_added_base_mass` | `(num_envs, 1)` | Per-env added base mass (DR). |
| `dr_rand_push_vels` | `(num_envs, 3)` | Most-recent push velocities (DR). |
| `dr_base_com_bias` | `(num_envs, 3)` | Per-env COM displacement (DR). |
| `dr_joint_armature` | `(num_envs, num_dof)` | Per-env joint armature (DR). |
| `dr_joint_friction` | `(num_envs, num_dof)` | Per-env joint friction (DR). |
| `dr_joint_damping` | `(num_envs, num_dof)` | Per-env joint damping (DR). |
| `dr_kp_scale` | `(num_envs, num_dof)` | Per-env proportional gain scale (DR). |
| `dr_kd_scale` | `(num_envs, num_dof)` | Per-env derivative gain scale (DR). |

Sources: [legged_gym/simulator/simulator.py:242-613]()

---

## Quaternion Convention

All three backends normalize to the **xyzw** quaternion convention in their properties, regardless of what the underlying physics engine uses internally.

| Backend | Native convention | Conversion location |
|---|---|---|
| `IsaacGymSimulator` | xyzw | None (matches directly) |
| `GenesisSimulator` | wxyz | `post_physics_step` / `reset_root_states` |
| `IsaacLabSimulator` | wxyz | `post_physics_step` / `reset_root_states` |

Sources: [legged_gym/simulator/genesis_simulator.py:41-42](), [legged_gym/simulator/isaaclab_simulator.py:47-49](), [legged_gym/simulator/isaaclab_simulator.py:114-125]()

---

## DOF Index Alignment

A core responsibility of each backend is building `_dof_indices` — a list that maps the ordered DOF names defined in `cfg.asset.dof_names` to their positions in the simulator's internal joint ordering. This ensures that the action vector produced by the policy always addresses joints in the same order regardless of which simulator is active.

Each backend populates `_dof_indices` differently during `_create_envs`:

- **IsaacGymSimulator**: looks up names against the asset's DOF list via `self._dof_names.index(name)` ([legged_gym/simulator/isaacgym_simulator.py:268]()), resulting in identity mapping since gym preserves URDF order.
- **GenesisSimulator**: uses `self._robot.get_joint(name).dof_start` ([legged_gym/simulator/genesis_simulator.py:328-329]()).
- **IsaacLabSimulator**: looks up names against `self._robot.joint_names` ([legged_gym/simulator/isaaclab_simulator.py:340]()), then passes `_dof_indices` to all read/write calls like `write_joint_state_to_sim`.

Sources: [legged_gym/simulator/isaacgym_simulator.py:266-269](), [legged_gym/simulator/genesis_simulator.py:324-329](), [legged_gym/simulator/isaaclab_simulator.py:338-341]()

---

## Adding a New Backend

A new physics backend must:

1. Subclass `Simulator` from `legged_gym/simulator/simulator.py`.
2. Implement every `@abstractmethod` listed in the [Public Method Contract](#public-method-contract) and [Protected Method Contract](#protected-method-contract) sections above.
3. Populate all internal `_` buffers that back the properties listed in the [Property Contract](#property-contract) section.
4. Export the new class from `legged_gym/simulator/__init__.py`.
5. Add a branch in `legged_gym/__init__.py` (to set the `SIMULATOR` constant) and in `legged_gym/envs/base/base_task.py` (to instantiate the new class).
6. Use **xyzw** quaternion order in all exposed properties; convert internally if the backend uses a different convention.

Sources: [legged_gym/simulator/__init__.py:1-4](), [legged_gym/envs/base/base_task.py:41-48](), [legged_gym/__init__.py:8-17]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/base/legged_robot_ee.py](legged_gym/envs/base/legged_robot_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee.py](legged_gym/envs/go2/go2_ee/go2_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee_config.py](legged_gym/envs/go2/go2_ee/go2_ee_config.py)
- [legged_gym/envs/tron1_pf/tron1_pf_config.py](legged_gym/envs/tron1_pf/tron1_pf_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf_config.py](legged_gym/envs/tron1_sf/tron1_sf_config.py)

</details>



## Purpose and Scope

The Environment System implements the three-tier inheritance architecture that connects RL algorithms to simulated robots. This document describes the hierarchy from `BaseTask` to `LeggedRobot` to specialized variants (`LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ`) and finally to robot-specific implementations (GO2, TRON1, G1). 

For details on how environments interact with simulator backends, see [Simulator Abstraction Layer](#2.1). For observation construction and reward computation internals, see [Observation and Reward Architecture](#2.3). For robot-specific implementations and RL method variants, see [Environments](#4).

---

## Class Hierarchy Overview

The environment system uses a three-tier inheritance pattern that separates concerns: base functionality, method-specific extensions, and robot-specific implementations.

```mermaid
graph TD
    BaseTask["BaseTask<br/>(External Framework)"]
    
    LeggedRobot["LeggedRobot<br/>legged_robot.py<br/>• Core RL environment<br/>• step() lifecycle<br/>• compute_observations()<br/>• compute_reward()<br/>• check_termination()<br/>• reset_idx()<br/>• 17+ reward functions"]
    
    BaseTask --> LeggedRobot
    
    subgraph "Specialized Types"
        LeggedRobotTS["LeggedRobotTS<br/>• obs_history buffer<br/>• privileged_obs_buf<br/>• critic_obs frame stacking<br/>• Asymmetric actor-critic"]
        
        LeggedRobotEE["LeggedRobotEE<br/>legged_robot_ee.py<br/>• obs_history_deque<br/>• critic_obs_deque<br/>• estimator_features_buf<br/>• estimator_labels_buf<br/>• step() returns 6 values"]
        
        LeggedRobotWaQ["LeggedRobotWaQ<br/>• VAE integration<br/>• terrain_latent_buf<br/>• imagination module<br/>• Robustness features"]
    end
    
    LeggedRobot --> LeggedRobotTS
    LeggedRobot --> LeggedRobotEE
    LeggedRobot --> LeggedRobotWaQ
    
    subgraph "Robot Implementations"
        GO2["Go2<br/>45 obs, 12 actions<br/>Vanilla RL"]
        
        GO2WTW["Go2WTW<br/>+ periodic gait rewards<br/>+ behavior params<br/>+ phase tracking"]
        
        GO2TS["Go2TS<br/>+ 94 privileged obs<br/>+ 20-frame history"]
        
        GO2EE["Go2EE<br/>go2_ee.py<br/>+ 24 estimator labels<br/>+ compute_observations()<br/>override"]
        
        TRON1SF["TRON1SF<br/>33 obs, 8 actions<br/>+ sit pose init<br/>+ biped rewards"]
        
        TRON1PF["TRON1PF<br/>27 obs, 6 actions<br/>+ point feet<br/>+ periodic gait"]
    end
    
    LeggedRobot --> GO2
    LeggedRobotTS --> GO2WTW
    LeggedRobotTS --> GO2TS
    LeggedRobotEE --> GO2EE
    LeggedRobot --> TRON1SF
    LeggedRobotEE --> TRON1PF
    
    subgraph "Configuration Classes"
        LeggedRobotCfg["LeggedRobotCfg<br/>legged_robot_config.py<br/>• env params<br/>• terrain/init_state/control<br/>• asset/rewards/commands<br/>• domain_rand/noise"]
        
        LeggedRobotCfgPPO["LeggedRobotCfgPPO<br/>• policy architecture<br/>• algorithm hyperparams<br/>• runner settings"]
        
        Go2EECfg["Go2EECfg<br/>go2_ee_config.py<br/>Inherits & overrides"]
        
        Go2EECfgPPO["Go2EECfgPPO<br/>Inherits & overrides"]
    end
    
    LeggedRobotCfg -.configures.-> LeggedRobot
    LeggedRobotCfgPPO -.configures.-> LeggedRobot
    Go2EECfg -.configures.-> GO2EE
    Go2EECfgPPO -.configures.-> GO2EE
```

**Sources:** [legged_gym/envs/base/legged_robot.py:1-625](), [legged_gym/envs/base/legged_robot_ee.py:1-122](), [legged_gym/envs/go2/go2_ee/go2_ee.py:1-168](), [legged_gym/envs/base/legged_robot_config.py:1-328]()

---

## Base Environment: LeggedRobot

The `LeggedRobot` class provides the foundational RL environment implementation. It inherits from `BaseTask` (external framework interface) and implements core functionality used by all robot types.

### Core Responsibilities

| Component | Methods | Purpose |
|-----------|---------|---------|
| **Step Lifecycle** | `step()`, `post_physics_step()` | Execute action, simulate, compute obs/rewards/terminations |
| **Observations** | `compute_observations()` | Construct observation tensor from simulator state |
| **Rewards** | `compute_reward()`, `_prepare_reward_function()` | Aggregate 17+ weighted reward components |
| **Terminations** | `check_termination()` | Detect failures and timeouts |
| **Resets** | `reset_idx()` | Reset environments and update curriculum |
| **Initialization** | `__init__()`, `_init_buffers()`, `_parse_cfg()` | Setup tensors and parse configuration |

**Sources:** [legged_gym/envs/base/legged_robot.py:16-36](), [legged_gym/envs/base/legged_robot.py:37-54](), [legged_gym/envs/base/legged_robot.py:171-188]()

### Key Attributes

The base environment maintains critical state buffers:

```mermaid
graph LR
    subgraph "State Buffers"
        obs_buf["obs_buf<br/>[num_envs, num_obs]<br/>Current observations"]
        priv_obs["privileged_obs_buf<br/>[num_envs, num_priv_obs]<br/>Critic observations"]
        rew_buf["rew_buf<br/>[num_envs]<br/>Step rewards"]
        reset_buf["reset_buf<br/>[num_envs]<br/>Reset flags"]
    end
    
    subgraph "Action History"
        actions["actions<br/>Current actions"]
        last_actions["last_actions<br/>Previous actions"]
        llast_actions["llast_actions<br/>2-step history"]
    end
    
    subgraph "Episode Tracking"
        episode_length_buf["episode_length_buf<br/>[num_envs]<br/>Steps in episode"]
        episode_sums["episode_sums<br/>Dict[str, Tensor]<br/>Cumulative rewards"]
        fail_buf["fail_buf<br/>[num_envs]<br/>Failure counters"]
        time_out_buf["time_out_buf<br/>[num_envs]<br/>Timeout flags"]
    end
    
    subgraph "Locomotion State"
        commands["commands<br/>[num_envs, 4]<br/>Velocity commands"]
        feet_air_time["feet_air_time<br/>[num_envs, num_feet]<br/>Time since liftoff"]
        last_contacts["last_contacts<br/>[num_envs, num_feet]<br/>Previous contact states"]
    end
```

**Sources:** [legged_gym/envs/base/legged_robot.py:388-418]()

### Step Lifecycle

The `step()` method implements the standard RL environment loop:

```mermaid
sequenceDiagram
    participant Algo as RL Algorithm
    participant Env as LeggedRobot
    participant Sim as Simulator
    
    Algo->>Env: step(actions)
    
    Note over Env: _pre_sim_step()
    Env->>Env: Clip actions
    Env->>Env: Update action history
    Env->>Env: Apply action delay queue
    Env->>Env: Update camera position
    
    Env->>Sim: step(actions)
    Note over Sim: Physics simulation
    Sim-->>Env: State updated
    
    Note over Env: post_physics_step()
    Env->>Env: episode_length_buf += 1
    Env->>Sim: post_physics_step()
    Env->>Env: _post_physics_step_callback()
    Env->>Env: check_termination()
    Env->>Env: compute_reward()
    Env->>Env: reset_idx(terminated_envs)
    Env->>Sim: update_depth_images()
    Env->>Env: compute_observations()
    
    Env->>Env: Clip observations
    Env-->>Algo: obs, priv_obs, rew, done, info
```

**Sources:** [legged_gym/envs/base/legged_robot.py:37-54](), [legged_gym/envs/base/legged_robot.py:55-77](), [legged_gym/envs/base/legged_robot.py:231-253]()

### Termination Logic

Environments terminate when robots fail or exceed episode length:

```mermaid
graph TD
    Start[check_termination] --> CheckContact{Contact force > 10N<br/>on termination links?}
    CheckContact -->|Yes| SetFail[fail_buf += 1]
    CheckContact -->|No| CheckGravity
    
    CheckGravity{projected_gravity.z ><br/>max_projected_gravity?} -->|Yes| SetFail
    CheckGravity -->|No| CheckTimeout
    
    SetFail --> CheckTimeout{episode_length ><br/>max_episode_length?}
    CheckTimeout -->|Yes| SetTimeout[time_out_buf = True]
    CheckTimeout -->|No| CheckFailDuration
    
    SetTimeout --> SetReset[reset_buf = True]
    
    CheckFailDuration{fail_buf ><br/>fail_to_terminal_time / dt?} -->|Yes| SetReset
    CheckFailDuration -->|No| End[Return]
    
    SetReset --> End
```

**Sources:** [legged_gym/envs/base/legged_robot.py:78-94]()

### Reset Mechanism

The `reset_idx()` method resets selected environments and updates curricula:

**Steps performed in reset_idx():**

1. **Curriculum Updates** (if enabled):
   - `_update_terrain_curriculum()` - Move robots between terrain difficulties based on distance traveled
   - `_update_command_curriculum()` - Expand velocity command ranges based on tracking performance

2. **State Resets**:
   - `_resample_commands()` - Sample new velocity commands
   - `_reset_dofs()` - Randomize joint positions/velocities
   - `_reset_root_states()` - Randomize base position/orientation/velocity
   - `simulator.reset_idx()` - Apply state changes to simulator

3. **Buffer Resets**:
   - Zero action history buffers
   - Reset feet air time and contact tracking
   - Clear episode length and reset flags
   - Zero fail counters

4. **Logging**:
   - Compute mean episode rewards for each reward component
   - Log curriculum levels (terrain, commands)
   - Store timeout information for algorithm

**Sources:** [legged_gym/envs/base/legged_robot.py:95-150](), [legged_gym/envs/base/legged_robot.py:255-274](), [legged_gym/envs/base/legged_robot.py:275-304]()

### Observation Construction

The base `compute_observations()` constructs two observation streams:

| Stream | Components | Dimensions | Usage |
|--------|-----------|------------|-------|
| **Standard Observations** | • `base_lin_vel` (3)<br/>• `projected_gravity` (3)<br/>• `base_ang_vel` (3)<br/>• `commands` (3)<br/>• `dof_pos - default_dof_pos` (num_dofs)<br/>• `dof_vel` (num_dofs)<br/>• `actions` (num_actions)<br/>• [Optional] `measured_heights` (187) | 45-235 | Actor policy input |
| **Privileged Observations** | Standard obs +<br/>• `last_actions` (num_actions)<br/>• `dr_friction_values` (1)<br/>• `dr_added_base_mass` (1)<br/>• `dr_base_com_bias` (3)<br/>• `dr_rand_push_vels` (2)<br/>• [Optional] `measured_heights` (187) | 67-495 | Critic (asymmetric training) |

**Noise injection:** Standard observations are corrupted with uniform noise scaled by `noise_scale_vec` when `add_noise=True`.

**Sources:** [legged_gym/envs/base/legged_robot.py:171-223](), [legged_gym/envs/base/legged_robot.py:358-385]()

### Reward System

The base environment provides 17+ reward components, each implemented as `_reward_<name>()` methods:

```mermaid
graph TD
    subgraph "Tracking Rewards"
        track_lin["_reward_tracking_lin_vel()<br/>exp(-error²/σ)"]
        track_ang["_reward_tracking_ang_vel()<br/>exp(-error²/σ)"]
        track_height["_reward_base_height()<br/>-square(height - target)"]
    end
    
    subgraph "Constraint Penalties"
        dof_limits["_reward_dof_pos_limits()<br/>-out_of_limits"]
        collision["_reward_collision()<br/>-contact on penalized links"]
        torque_limits["_reward_torque_limits()<br/>-excess torque"]
        orientation["_reward_orientation()<br/>-square(projected_gravity.xy)"]
    end
    
    subgraph "Smoothness Penalties"
        dof_vel["_reward_dof_vel()<br/>-square(dof_vel)"]
        dof_acc["_reward_dof_acc()<br/>-square(dof_acc)"]
        action_rate["_reward_action_rate()<br/>-square(action_diff)"]
        torques["_reward_torques()<br/>-square(torques)"]
    end
    
    subgraph "Gait Rewards"
        air_time["_reward_feet_air_time()<br/>(air_time - 0.3) on contact"]
        clearance["_reward_foot_clearance()<br/>exp(-clearance_error/σ)"]
        landing_vel["_reward_foot_landing_vel()<br/>-square(z_vel when landing)"]
    end
    
    subgraph "Aggregation"
        compute_reward["compute_reward()"]
    end
    
    track_lin --> compute_reward
    track_ang --> compute_reward
    track_height --> compute_reward
    dof_limits --> compute_reward
    collision --> compute_reward
    torque_limits --> compute_reward
    orientation --> compute_reward
    dof_vel --> compute_reward
    dof_acc --> compute_reward
    action_rate --> compute_reward
    torques --> compute_reward
    air_time --> compute_reward
    clearance --> compute_reward
    landing_vel --> compute_reward
    
    compute_reward --> Scale[Multiply by cfg.rewards.scales]
    Scale --> Sum[Sum all terms]
    Sum --> Clip{only_positive_rewards?}
    Clip -->|Yes| ClipMin[rew_buf = max(rew_buf, 0)]
    Clip -->|No| Done[rew_buf]
    ClipMin --> Done
```

**Reward preparation:** `_prepare_reward_function()` at initialization:
1. Removes reward components with zero scale
2. Multiplies non-zero scales by `dt`
3. Creates list of reward function references
4. Initializes `episode_sums` dictionary for logging

**Sources:** [legged_gym/envs/base/legged_robot.py:151-170](), [legged_gym/envs/base/legged_robot.py:419-443](), [legged_gym/envs/base/legged_robot.py:467-625]()

---

## Specialized Environment Types

Specialized environment classes extend `LeggedRobot` with method-specific capabilities, particularly for asymmetric actor-critic training and state estimation.

### LeggedRobotEE: Explicit Estimator

The `LeggedRobotEE` class adds concurrent state estimation training alongside policy learning.

**Architecture:**

```mermaid
graph TB
    subgraph "Data Structures"
        obs_history["obs_history_deque<br/>deque[frame_stack]<br/>Stores raw observations<br/>for temporal context"]
        
        critic_obs["critic_obs_deque<br/>deque[c_frame_stack]<br/>Stores privileged obs<br/>for critic training"]
    end
    
    subgraph "Output Buffers"
        estimator_features["estimator_features_buf<br/>[num_envs, num_single_obs × frame_stack]<br/>Stacked observation history<br/>→ Estimator input"]
        
        estimator_labels["estimator_labels_buf<br/>[num_envs, num_estimator_labels]<br/>Ground truth: lin_vel, contacts, feet heights<br/>→ Estimator target"]
        
        privileged_obs["privileged_obs_buf<br/>[num_envs, single_critic_obs × c_frame_stack]<br/>Stacked critic observations<br/>→ Critic input"]
    end
    
    obs_history --> estimator_features
    critic_obs --> privileged_obs
    
    subgraph "Step Output"
        step_output["step() returns 6 values:<br/>estimator_features, estimator_labels,<br/>privileged_obs, rew, done, info"]
    end
    
    estimator_features --> step_output
    estimator_labels --> step_output
    privileged_obs --> step_output
```

**Key modifications from base:**

1. **Frame stacking:** Uses `collections.deque` for efficient circular buffers
   - `obs_history_deque`: Stores `frame_stack` (typically 20) raw observations
   - `critic_obs_deque`: Stores `c_frame_stack` (typically 5) privileged observations

2. **Step signature:** Returns 6 values instead of 5:
   ```python
   return estimator_features, estimator_labels, privileged_obs, rew, done, info
   ```

3. **Reset behavior:** Clears deques for reset environments to prevent temporal information leakage

**Sources:** [legged_gym/envs/base/legged_robot_ee.py:4-122]()

### Example: Go2EE Implementation

The `Go2EE` class demonstrates robot-specific customization of the Explicit Estimator pattern:

**Observation composition override:**

```mermaid
graph TD
    subgraph "Single Observation"
        A["commands (3)<br/>projected_gravity (3)<br/>base_ang_vel (3)<br/>dof_pos - default (12)<br/>dof_vel (12)<br/>actions (12)"]
    end
    
    subgraph "Domain Randomization Info"
        B["friction - offset (1)<br/>added_mass (1)<br/>com_bias (3)<br/>push_vels.xy (2)<br/>kp_scale - offset (12)<br/>kd_scale - offset (12)"]
    end
    
    subgraph "Contact States"
        C["link_contact_states (12)<br/>thighs, calfs, feet"]
    end
    
    subgraph "Terrain Heights"
        D["measured_heights (81)<br/>Around base position"]
    end
    
    A --> single_critic["single_critic_obs<br/>(45 + 31 + 12 + 81)"]
    B --> single_critic
    C --> single_critic
    D --> single_critic
    
    single_critic --> critic_deque["critic_obs_deque<br/>Stack 5 frames"]
    
    A --> obs_deque["obs_history_deque<br/>Stack 20 frames"]
    
    subgraph "Estimator Labels"
        E["base_lin_vel (3)<br/>link_contact_states (17)<br/>feet heights - terrain (4)"]
    end
    
    critic_deque --> priv_obs["privileged_obs_buf<br/>5 × 169 = 845"]
    obs_deque --> est_feat["estimator_features_buf<br/>20 × 45 = 900"]
    E --> est_labels["estimator_labels_buf<br/>24"]
```

**Custom reward functions:**
- Overrides `_reward_feet_air_time()` with target air time of 0.25s (vs 0.3s in base)
- Overrides `_reward_foot_clearance()` to use mean terrain height around feet
- Adds `_reward_hip_pos()` and `_reward_thigh_pos()` for joint regularization

**Sources:** [legged_gym/envs/go2/go2_ee/go2_ee.py:8-168]()

---

## Robot-Specific Implementations

Robot implementations combine a base or specialized class with robot-specific parameters and behavior customizations.

### Configuration Hierarchy

Robot configurations inherit and override settings:

```mermaid
graph TD
    Base["LeggedRobotCfg<br/>legged_robot_config.py"]
    BasePPO["LeggedRobotCfgPPO"]
    
    Specialized["LeggedRobotEECfg<br/>legged_robot_ee_config.py"]
    SpecializedPPO["LeggedRobotEECfgPPO"]
    
    Common["Go2RoughCommonCfg<br/>common_cfgs.py<br/>• terrain settings<br/>• init_state<br/>• control gains<br/>• asset file path"]
    
    Robot["Go2EECfg<br/>go2_ee_config.py"]
    RobotPPO["Go2EECfgPPO"]
    
    Base --> Specialized
    BasePPO --> SpecializedPPO
    
    Specialized --> Robot
    Common -.provides.-> Robot
    SpecializedPPO --> RobotPPO
    
    Robot -.configures.-> Env["Go2EE<br/>Environment Instance"]
    RobotPPO -.configures.-> Env
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:3-328](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:1-84]()

### Configuration Categories

The `LeggedRobotCfg` organizes parameters into nested classes:

| Category | Purpose | Key Parameters |
|----------|---------|----------------|
| `env` | Environment setup | `num_envs=4096`, `num_observations`, `num_actions`, `episode_length_s=20` |
| `terrain` | Terrain generation | `mesh_type`, `curriculum`, `measured_points_x/y`, `terrain_length/width` |
| `init_state` | Initial conditions | `pos`, `rot`, `default_joint_angles`, `roll/pitch/yaw_random_scale` |
| `control` | PD controller | `stiffness`, `damping`, `action_scale=0.5`, `decimation=4` |
| `asset` | Robot model | `file`, `foot_name`, `penalize_contacts_on`, `terminate_after_contacts_on`, `dof_names` |
| `rewards.scales` | Reward weights | 17+ reward components with scales (e.g., `tracking_lin_vel=1.0`) |
| `commands` | Command ranges | `lin_vel_x/y`, `ang_vel_yaw`, `heading`, `curriculum` settings |
| `domain_rand` | Randomization | `friction_range`, `added_mass_range`, `push_robots`, `randomize_pd_gain` |
| `normalization` | Obs/action scaling | `obs_scales` (lin_vel, ang_vel, dof_pos, etc.), `clip_observations=100` |
| `noise` | Noise injection | `add_noise`, `noise_level`, `noise_scales` per observation component |
| `viewer` | Visualization | `pos`, `lookat`, camera tracking settings |
| `sensor` | Sensor config | `add_depth`, depth camera parameters |
| `sim` | Simulator params | `dt=0.005`, `substeps`, gravity, PhysX settings |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:3-278]()

### TRON1 Biped Variants

The TRON1 robot demonstrates how to support multiple morphologies:

**TRON1_SF (Sole Foot - 8 DOF):**
```mermaid
graph LR
    subgraph "Configuration"
        SF_Config["TRON1SFCfg<br/>• 8 DOF with ankles<br/>• 33 single obs<br/>• 10 frame stack<br/>• sit_init_percent=0.5"]
    end
    
    subgraph "Custom Initialization"
        Init["reset_idx()<br/>70% sit pose<br/>30% standing pose"]
    end
    
    subgraph "Specialized Rewards"
        Rewards["• feet_distance<br/>• no_fly (prevent airborne)<br/>• hip_pos_zero_command<br/>• foot_flat"]
    end
    
    SF_Config --> Init
    SF_Config --> Rewards
```

**TRON1_PF (Point Foot - 6 DOF):**
```mermaid
graph LR
    subgraph "Configuration"
        PF_Config["TRON1PFCfg<br/>• 6 DOF without ankles<br/>• 27 single obs<br/>• 5 frame stack<br/>• links_to_keep=['foot_L_Link', 'foot_R_Link']"]
    end
    
    subgraph "Periodic Gait"
        Gait["Biped alternating<br/>gait rewards"]
    end
    
    PF_Config --> Gait
```

**Key differences:**

| Aspect | TRON1_SF | TRON1_PF |
|--------|----------|----------|
| DOF | 8 (includes ankles) | 6 (no ankles) |
| Observations | 33 | 27 |
| Frame stack | 10 | 5 |
| Init height | 0.85m | 0.8m |
| Special init | Sit pose 50% | Standard only |
| Foot type | Sole (flat) | Point |
| Genesis links | Default merge | Keep foot links |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf_config.py:1-173](), [legged_gym/envs/tron1_pf/tron1_pf_config.py:1-123]()

---

## Extending the Environment System

To add new robots or RL methods, follow these patterns:

### Adding a New Robot

1. **Create configuration class:**
   ```python
   # my_robot_config.py
   from legged_gym.envs.base.legged_robot_config import LeggedRobotCfg
   
   class MyRobotCfg(LeggedRobotCfg):
       class env(LeggedRobotCfg.env):
           num_observations = 42
           num_actions = 10
       
       class asset(LeggedRobotCfg.asset):
           file = '{LEGGED_GYM_ROOT_DIR}/resources/robots/my_robot/urdf/robot.urdf'
           foot_name = "foot"
           dof_names = ["joint1", "joint2", ...]
   ```

2. **Create environment class (optional - only if custom behavior needed):**
   ```python
   # my_robot.py
   from legged_gym.envs.base.legged_robot import LeggedRobot
   
   class MyRobot(LeggedRobot):
       def _reset_dofs(self, env_ids):
           # Custom DOF initialization
           pass
       
       def _reward_custom_metric(self):
           # Custom reward function
           pass
   ```

3. **Register with task registry:**
   ```python
   # __init__.py
   from legged_gym.envs import task_registry
   task_registry.register("my_robot", MyRobot, MyRobotCfg, MyRobotCfgPPO)
   ```

### Adding a New RL Method

1. **Create specialized base class:**
   ```python
   # legged_robot_mymethod.py
   from legged_gym.envs.base.legged_robot import LeggedRobot
   
   class LeggedRobotMyMethod(LeggedRobot):
       def _init_buffers(self):
           super()._init_buffers()
           # Add method-specific buffers
           self.method_specific_buf = torch.zeros(...)
       
       def compute_observations(self):
           # Custom observation construction
           pass
       
       def step(self, actions):
           # Modified step signature if needed
           pass
   ```

2. **Create robot-specific implementation:**
   ```python
   # go2_mymethod.py
   from .legged_robot_mymethod import LeggedRobotMyMethod
   
   class Go2MyMethod(LeggedRobotMyMethod):
       def compute_observations(self):
           # GO2-specific observation structure
           pass
   ```

3. **Create corresponding configuration:**
   ```python
   # go2_mymethod_config.py
   from legged_gym.envs.base.legged_robot_mymethod_config import LeggedRobotMyMethodCfg
   
   class Go2MyMethodCfg(LeggedRobotMyMethodCfg):
       class env(LeggedRobotMyMethodCfg.env):
           # Override dimensions and parameters
           pass
   ```

### Common Customization Points

**Most frequently overridden methods:**

| Method | Typical Overrides | Example |
|--------|------------------|---------|
| `compute_observations()` | Change obs structure, add/remove components | GO2EE excludes `base_lin_vel` from actor obs |
| `_reset_dofs()` | Custom joint initialization | GO2EE randomizes hip/thigh/calf separately |
| `_reward_*()` | Add robot-specific rewards | TRON1 adds `feet_distance`, `no_fly` |
| `_get_noise_scale_vec()` | Adjust noise for obs structure changes | Must match new obs dimensions |
| `_post_physics_step_callback()` | Add per-step logic | WTW updates gait phase |

**Configuration override patterns:**

```python
# Inherit common settings
class Go2EECfg(LeggedRobotEECfg):
    # Import shared settings from common config
    class terrain(Go2RoughCommonCfg.terrain):
        pass
    
    # Override specific parameters
    class env(LeggedRobotEECfg.env):
        num_single_obs = 45
        frame_stack = 20
    
    # Add custom reward scales
    class rewards(Go2RoughCommonCfg.rewards):
        class scales(Go2RoughCommonCfg.rewards.scales):
            hip_pos = -0.5  # New reward
```

**Sources:** [legged_gym/envs/go2/go2_ee/go2_ee.py:10-122](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:5-84]()

---

## Summary

The Environment System implements a modular three-tier architecture:

1. **Base Layer (`LeggedRobot`)**: Provides core RL functionality - step lifecycle, observation/reward computation, termination checking, curriculum learning, domain randomization

2. **Specialized Types**: Extend base with method-specific capabilities:
   - `LeggedRobotTS`: History buffers and privileged observations for teacher-student
   - `LeggedRobotEE`: Concurrent estimator training with explicit state prediction
   - `LeggedRobotWaQ`: VAE integration for terrain imagination

3. **Robot Implementations**: Combine specialized types with robot-specific parameters, custom observations, and tailored rewards (GO2, TRON1, G1)

This separation enables researchers to:
- Mix robots with RL methods through inheritance composition
- Share common functionality across all implementations
- Override specific behaviors without affecting others
- Maintain clean configuration hierarchies

**Key design principles:**
- Configuration through nested classes (not runtime dictionaries)
- Reward functions as methods (enables dynamic dispatch)
- Frame stacking via deques (efficient circular buffers)
- Curriculum updates during reset (performance-based adaptation)
- Privileged observations for asymmetric training (sim-to-real transfer)

---

# Page: Observation and Reward Architecture

# Observation and Reward Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose and Scope

This page documents the observation and reward systems that form the core interface between the environment and the reinforcement learning algorithm. The observation architecture implements a three-stream design (standard, privileged, and estimator labels) with configurable frame stacking for temporal context. The reward system provides a modular framework for combining 17+ reward components with configurable scaling and optional positive-only clipping.

For information about how these systems integrate with the environment step cycle, see [Environment System](#2.2). For method-specific extensions (Teacher-Student, Explicit Estimator, etc.), see the respective robot environment pages ([Go2 Environments](#4.2), [TRON1 Environments](#4.3)).

---

## 2.3.1 Observation System Overview

The observation system constructs three parallel data streams that serve different purposes in the training pipeline:

```mermaid
graph TB
    subgraph "Raw State Sources"
        Sim["Simulator State<br/>Properties"]
        
        Sim --> BaseLin["base_lin_vel"]
        Sim --> BaseAng["base_ang_vel"]
        Sim --> ProjGrav["projected_gravity"]
        Sim --> DofPos["dof_pos"]
        Sim --> DofVel["dof_vel"]
        Sim --> Contacts["link_contact_forces"]
        Sim --> Heights["measured_heights"]
    end
    
    subgraph "Observation Construction"
        BaseLin --> Scaling["Observation Scaling<br/>obs_scales.*"]
        BaseAng --> Scaling
        ProjGrav --> Scaling
        DofPos --> Scaling
        DofVel --> Scaling
        
        Scaling --> Noise["Noise Injection<br/>Optional"]
        
        Noise --> Standard["Standard Observations<br/>num_observations<br/>For Actor Policy"]
        
        Scaling --> Priv["Privileged Observations<br/>num_privileged_obs<br/>For Critic"]
        
        Contacts --> DRParams["Domain Rand Params<br/>dr_friction_values<br/>dr_added_base_mass<br/>dr_base_com_bias<br/>dr_rand_push_vels"]
        
        DRParams --> Priv
        Heights --> Priv
        
        Standard --> FrameStack["Frame Stacking<br/>frame_stack frames"]
        Priv --> FrameStack2["Frame Stacking<br/>c_frame_stack frames"]
        
        FrameStack --> ActorInput["obs_buf<br/>To PPO Actor"]
        FrameStack2 --> CriticInput["privileged_obs_buf<br/>To PPO Critic"]
    end
    
    subgraph "Estimator Stream"
        Sim --> EstLabels["Ground Truth Labels<br/>For state estimators"]
        EstLabels --> EstOutput["Estimator Labels<br/>24-dim targets"]
    end
```

**Three-Stream Design**:

| Stream | Size | Purpose | Noise | Frame Stack | Consumer |
|--------|------|---------|-------|-------------|----------|
| Standard Observations | 45-61 dims × frame_stack | Robot's actual sensors | Yes | 5-20 frames | Actor policy |
| Privileged Observations | 67-495 dims × c_frame_stack | Oracle information | No | 5-20 frames | Critic value function |
| Estimator Labels | 17-24 dims | Prediction targets | No | Single frame | State estimator network |

**Sources**: [legged_gym/envs/base/legged_robot.py:171-223](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-111]()

---

## 2.3.2 Standard Observations (Actor Input)

Standard observations represent the information available to a real robot's onboard sensors. These are constructed in `compute_observations()` and form the policy input.

### Observation Components

The base implementation constructs observations from these components:

```mermaid
graph LR
    subgraph "Standard Observation Vector"
        V1["base_lin_vel<br/>3 dims<br/>× lin_vel scale"]
        V2["projected_gravity<br/>3 dims<br/>Raw"]
        V3["base_ang_vel<br/>3 dims<br/>× ang_vel scale"]
        V4["commands<br/>3 dims<br/>× commands_scale"]
        V5["dof_pos - default<br/>num_dofs dims<br/>× dof_pos scale"]
        V6["dof_vel<br/>num_dofs dims<br/>× dof_vel scale"]
        V7["actions<br/>num_actions dims<br/>Raw"]
        V8["measured_heights<br/>Optional<br/>× height scale"]
    end
    
    V1 --> Concat["torch.cat"]
    V2 --> Concat
    V3 --> Concat
    V4 --> Concat
    V5 --> Concat
    V6 --> Concat
    V7 --> Concat
    V8 --> Concat
    
    Concat --> Noise["Add Noise<br/>if add_noise"]
    Noise --> Output["obs_buf<br/>45-235 dims"]
```

**Dimensionality Breakdown** (GO2 example, 12 DOF):

| Component | Dimensions | Scaling | Description |
|-----------|------------|---------|-------------|
| `base_lin_vel` | 3 | `obs_scales.lin_vel` (1.0) | Linear velocity in base frame |
| `projected_gravity` | 3 | None | Gravity vector in base frame |
| `base_ang_vel` | 3 | `obs_scales.ang_vel` (0.25) | Angular velocity in base frame |
| `commands[:, :3]` | 3 | `commands_scale` | Target velocities (x, y, yaw) |
| `dof_pos - default_dof_pos` | 12 | `obs_scales.dof_pos` (1.0) | Joint position error from default |
| `dof_vel` | 12 | `obs_scales.dof_vel` (0.05) | Joint velocities |
| `actions` | 12 | None | Previous action (t-1) |
| `measured_heights` | 187 (optional) | `obs_scales.height_measurements` (5.0) | Terrain height samples |

**Total**: 45 dims (without heights) or 235 dims (with heights)

**Implementation**:

```python
# From legged_robot.py:174-187
self.obs_buf = torch.cat((
    self.simulator.base_lin_vel * self.obs_scales.lin_vel,           # 3
    self.simulator.projected_gravity,                                # 3
    self.simulator.base_ang_vel * self.obs_scales.ang_vel,          # 3
    self.commands[:, :3] * self.commands_scale,                     # 3
    (self.simulator.dof_pos - self.simulator.default_dof_pos) 
        * self.obs_scales.dof_pos,                                  # num_dofs
    self.simulator.dof_vel * self.obs_scales.dof_vel,               # num_dofs
    self.actions                                                    # num_actions
), dim=-1)
```

**Sources**: [legged_gym/envs/base/legged_robot.py:174-187](), [legged_gym/envs/base/legged_robot_config.py:196-201]()

---

## 2.3.3 Privileged Observations (Critic Input)

Privileged observations extend standard observations with information unavailable to real robots, enabling asymmetric actor-critic training. The critic uses this oracle information to provide better value estimates during training.

### Privileged Components

```mermaid
graph TB
    subgraph "Standard Observations"
        StdObs["All standard obs<br/>45-235 dims"]
    end
    
    subgraph "Domain Randomization Parameters"
        DR1["dr_friction_values<br/>1 dim"]
        DR2["dr_added_base_mass<br/>1 dim"]
        DR3["dr_base_com_bias<br/>3 dims"]
        DR4["dr_rand_push_vels<br/>2 dims"]
        DR5["dr_kp_scale<br/>12 dims (optional)"]
        DR6["dr_kd_scale<br/>12 dims (optional)"]
    end
    
    subgraph "Additional State"
        Extra1["last_actions<br/>num_actions"]
        Extra2["measured_heights<br/>187 dims (if enabled)"]
        Extra3["Method-specific<br/>e.g., gait phase"]
    end
    
    StdObs --> Concat["torch.cat"]
    DR1 --> Concat
    DR2 --> Concat
    DR3 --> Concat
    DR4 --> Concat
    DR5 --> Concat
    DR6 --> Concat
    Extra1 --> Concat
    Extra2 --> Concat
    Extra3 --> Concat
    
    Concat --> PrivObs["privileged_obs_buf<br/>67-495 dims"]
```

**Key Differences from Standard Observations**:

| Aspect | Standard Obs | Privileged Obs |
|--------|--------------|----------------|
| Noise injection | Yes (if `add_noise=True`) | No |
| Domain randomization params | No | Yes (7 parameters) |
| Previous actions | Only `actions` (t-1) | Both `actions` and `last_actions` |
| Purpose | Deployment-ready policy | Training-time value estimation |
| Typical size | 45-235 dims | 67-495 dims |

**Implementation**:

```python
# From legged_robot.py:199-222
if self.num_privileged_obs is not None:
    self.privileged_obs_buf = torch.cat((
        self.simulator.base_lin_vel * self.obs_scales.lin_vel,
        self.simulator.base_ang_vel * self.obs_scales.ang_vel,
        self.simulator.projected_gravity,
        self.commands[:, :3] * self.commands_scale,
        (self.simulator.dof_pos - self.simulator.default_dof_pos) * 
            self.obs_scales.dof_pos,
        self.simulator.dof_vel * self.obs_scales.dof_vel,
        self.actions,
        self.last_actions,
        self.simulator.dr_friction_values,        # 1
        self.simulator.dr_added_base_mass,        # 1
        self.simulator.dr_base_com_bias,          # 3
        self.simulator.dr_rand_push_vels[:, :2],  # 2
    ), dim=-1)
```

**Sources**: [legged_gym/envs/base/legged_robot.py:199-222](), [legged_gym/envs/base/legged_robot_config.py:7-8]()

---

## 2.3.4 Frame Stacking and History Buffers

Frame stacking provides temporal context by concatenating multiple consecutive observation frames, enabling the policy to infer velocities and trends without recurrent networks.

### Frame Stacking Architecture

```mermaid
graph TB
    subgraph "History Buffer (Deque)"
        T1["obs_t-4"]
        T2["obs_t-3"]
        T3["obs_t-2"]
        T4["obs_t-1"]
        T5["obs_t"]
    end
    
    subgraph "Current Step"
        Compute["compute_observations<br/>Computes single frame"]
        Compute --> NewObs["obs_now<br/>num_single_obs dims"]
        NewObs --> Noise["Add Noise<br/>Optional"]
    end
    
    Noise --> Append["obs_history.append"]
    
    Append --> T1
    T1 --> T2
    T2 --> T3
    T3 --> T4
    T4 --> T5
    
    T1 --> Concat["torch.cat<br/>Along dim=-1"]
    T2 --> Concat
    T3 --> Concat
    T4 --> Concat
    T5 --> Concat
    
    Concat --> Output["obs_buf<br/>num_single_obs × frame_stack"]
```

**Implementation Pattern**:

| Method | Frame Stack | Single Obs | Total Obs | Implementation |
|--------|-------------|------------|-----------|----------------|
| Vanilla | 1 | 45 | 45 | No history |
| Walk These Ways | 5 | 61 | 305 | `deque(maxlen=5)` |
| Teacher-Student | 20 | 45 | 900 | `deque(maxlen=20)` |
| Explicit Estimator | 20 | 45 | 900 | `deque(maxlen=20)` |

**Code Implementation (WTW Example)**:

```python
# From go2_wtw.py:295-320 - Buffer initialization
self.obs_history = deque(maxlen=self.cfg.env.frame_stack)
self.critic_history = deque(maxlen=self.cfg.env.c_frame_stack)

for _ in range(self.cfg.env.frame_stack):
    self.obs_history.append(
        torch.zeros(self.num_envs, self.cfg.env.num_single_obs,
                   dtype=torch.float, device=self.device)
    )

# From go2_wtw.py:104-111 - Stacking during compute_observations
self.obs_history.append(obs_now)
self.obs_buf = torch.cat(
    [self.obs_history[i] for i in range(self.obs_history.maxlen)], dim=-1
)
```

**Buffer Reset on Episode End**:

When environments reset, their history buffers are cleared to avoid contamination:

```python
# From go2_wtw.py:175-178
for i in range(self.obs_history.maxlen):
    self.obs_history[i][env_ids] *= 0
for i in range(self.critic_history.maxlen):
    self.critic_history[i][env_ids] *= 0
```

**Sources**: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:295-320](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:104-111](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:10-15]()

---

## 2.3.5 Observation Noise and Scaling

To improve sim-to-real transfer, observations undergo scaling and noise injection before being passed to the policy.

### Observation Scaling

Each observation component is multiplied by a scale factor defined in `cfg.normalization.obs_scales`:

| Component | Default Scale | Purpose |
|-----------|---------------|---------|
| `lin_vel` | 1.0 | No scaling needed |
| `ang_vel` | 0.25 | Reduce magnitude (rad/s typical range 0-4) |
| `dof_pos` | 1.0 | Already in reasonable range |
| `dof_vel` | 0.05 | Reduce magnitude (rad/s typical range 0-20) |
| `height_measurements` | 5.0 | Amplify small height differences |

**Configuration**:

```python
# From legged_robot_config.py:196-201
class obs_scales:
    lin_vel = 1.0
    ang_vel = 0.25
    dof_pos = 1.0
    dof_vel = 0.05
    height_measurements = 5.0
```

### Noise Injection

Uniform noise is added to standard observations (not privileged) to simulate sensor noise:

```mermaid
graph LR
    ObsClean["Clean Observation<br/>obs_buf"]
    
    NoiseVec["noise_scale_vec<br/>Per-component scales"]
    
    Random["torch.rand_like<br/>Uniform [-1, 1]"]
    
    Random --> Scale["× noise_scale_vec"]
    NoiseVec --> Scale
    
    Scale --> Noise["Additive Noise"]
    
    ObsClean --> Add["obs_buf + noise"]
    Noise --> Add
    
    Add --> NoisyObs["Noisy Observation"]
```

**Noise Scale Vector Construction**:

```python
# From legged_robot.py:358-385
def _get_noise_scale_vec(self):
    noise_vec = torch.zeros_like(self.obs_buf[0])
    noise_scales = self.cfg.noise.noise_scales
    noise_level = self.cfg.noise.noise_level
    
    noise_vec[:3] = noise_scales.lin_vel * noise_level * self.obs_scales.lin_vel
    noise_vec[3:6] = noise_scales.ang_vel * noise_level * self.obs_scales.ang_vel
    noise_vec[6:9] = noise_scales.gravity * noise_level
    noise_vec[9:12] = 0.  # commands (no noise)
    noise_vec[12:24] = noise_scales.dof_pos * noise_level * self.obs_scales.dof_pos
    noise_vec[24:36] = noise_scales.dof_vel * noise_level * self.obs_scales.dof_vel
    noise_vec[36:48] = 0.  # previous actions (no noise)
    
    return noise_vec
```

**Default Noise Configuration**:

```python
# From legged_robot_config.py:205-214
class noise:
    add_noise = True
    noise_level = 1.0  # Global multiplier
    class noise_scales:
        dof_pos = 0.01
        dof_vel = 0.5
        lin_vel = 0.1
        ang_vel = 0.2
        gravity = 0.05
        height_measurements = 0.1
```

**Application**:

```python
# From legged_robot.py:190-192
if self.add_noise:
    self.obs_buf += (2 * torch.rand_like(self.obs_buf) - 1) * self.noise_scale_vec
```

**Sources**: [legged_gym/envs/base/legged_robot.py:358-385](), [legged_gym/envs/base/legged_robot.py:190-192](), [legged_gym/envs/base/legged_robot_config.py:205-214]()

---

## 2.3.6 Reward System Architecture

The reward system implements a modular framework where rewards are computed by independent functions, scaled by configuration, and summed to produce the final reward signal.

### Reward Computation Pipeline

```mermaid
graph TB
    subgraph "Reward Function Registry"
        Prep["_prepare_reward_function<br/>Called in __init__"]
        Prep --> Scan["Scan cfg.rewards.scales"]
        Scan --> Filter["Filter non-zero scales"]
        Filter --> Lookup["Find _reward_* methods"]
        Lookup --> Register["Build reward_functions list"]
    end
    
    subgraph "Per-Step Computation"
        Step["compute_reward<br/>Called each step"]
        
        Step --> Init["rew_buf[:] = 0"]
        
        Init --> Loop["For each reward function"]
        
        Loop --> Call["reward_functions[i]"]
        Call --> Raw["Raw reward value<br/>shape: (num_envs,)"]
        
        Raw --> Scale["× reward_scales[name]<br/>× dt"]
        
        Scale --> Accum["rew_buf += scaled_rew"]
        Accum --> EpisSum["episode_sums[name] += scaled_rew"]
        
        EpisSum --> Check["only_positive_rewards?"]
        Check -->|Yes| Clip["torch.clip(rew_buf, min=0)"]
        Check -->|No| NoClip["Keep as-is"]
        
        Clip --> Term["Add termination reward"]
        NoClip --> Term
        
        Term --> Final["Final rew_buf"]
    end
    
    Register --> Step
```

**Key Design Choices**:

1. **Automatic Registration**: Reward functions are discovered by naming convention (`_reward_<name>`)
2. **Scale Filtering**: Zero-scaled rewards are excluded from computation for efficiency
3. **Timestep Scaling**: All reward scales are multiplied by `dt` during initialization
4. **Episode Tracking**: Each reward component is accumulated in `episode_sums` for logging
5. **Optional Clipping**: `only_positive_rewards` flag removes negative values to focus on positive reinforcement

**Implementation**:

```python
# From legged_robot.py:419-442
def _prepare_reward_function(self):
    # Remove zero scales + multiply non-zero ones by dt
    for key in list(self.reward_scales.keys()):
        scale = self.reward_scales[key]
        if scale == 0:
            self.reward_scales.pop(key)
        else:
            self.reward_scales[key] *= self.dt
    
    # Prepare list of functions
    self.reward_functions = []
    self.reward_names = []
    for name, scale in self.reward_scales.items():
        if name == "termination":
            continue
        self.reward_names.append(name)
        name = '_reward_' + name
        self.reward_functions.append(getattr(self, name))
    
    # Reward episode sums
    self.episode_sums = {name: torch.zeros(self.num_envs, ...) 
                         for name in self.reward_scales.keys()}
```

```python
# From legged_robot.py:151-169
def compute_reward(self):
    self.rew_buf[:] = 0.
    for i in range(len(self.reward_functions)):
        name = self.reward_names[i]
        rew = self.reward_functions[i]() * self.reward_scales[name]
        self.rew_buf += rew
        self.episode_sums[name] += rew
    
    if self.cfg.rewards.only_positive_rewards:
        self.rew_buf[:] = torch.clip(self.rew_buf[:], min=0.)
    
    # Add termination reward after clipping
    if "termination" in self.reward_scales:
        rew = self._reward_termination() * self.reward_scales["termination"]
        self.rew_buf += rew
        self.episode_sums["termination"] += rew
```

**Sources**: [legged_gym/envs/base/legged_robot.py:419-442](), [legged_gym/envs/base/legged_robot.py:151-169]()

---

## 2.3.7 Reward Categories and Functions

Rewards are organized into four functional categories that balance task performance, gait quality, safety, and energy efficiency.

### Reward Function Overview

| Category | Function Name | Default Scale | Purpose |
|----------|---------------|---------------|---------|
| **Tracking** | | | |
| | `tracking_lin_vel` | 1.0 | Follow linear velocity commands (x, y) |
| | `tracking_ang_vel` | 0.5 | Follow angular velocity command (yaw) |
| | `tracking_base_height` | 0.6 | Maintain target base height |
| | `tracking_orientation` | 0.6 | Keep base level (minimize roll, pitch error) |
| **Gait Quality** | | | |
| | `quad_periodic_gait` | 1.5 | Periodic gait reward (WTW-specific) |
| | `feet_air_time` | 0.25 | Reward long swing phases |
| | `foot_clearance` | 0.9 | Maintain clearance during swing |
| | `foot_landing_vel` | -0.1 | Penalize hard landings |
| **Constraints** | | | |
| | `dof_pos_limits` | -10.0 | Strong penalty near joint limits |
| | `collision` | -1.0 | Penalize collisions on non-foot links |
| | `lin_vel_z` | -0.5 | Penalize vertical velocity |
| | `ang_vel_xy` | -0.05 | Penalize roll/pitch rates |
| **Smoothness** | | | |
| | `dof_vel` | -5e-4 | Penalize joint velocities (energy) |
| | `dof_acc` | -2e-7 | Penalize joint accelerations (jerky motion) |
| | `action_rate` | -0.01 | Penalize action changes |
| | `torques` | -2e-4 | Penalize motor torques (energy) |
| | `action_smoothness` | -0.01 | Penalize action jerk |

### Example Reward Implementations

**Tracking Reward (Exponential)**:

```python
# From legged_robot.py:542-546
def _reward_tracking_lin_vel(self):
    lin_vel_error = torch.sum(torch.square(
        self.commands[:, :2] - self.simulator.base_lin_vel[:, :2]), dim=1)
    return torch.exp(-lin_vel_error / self.cfg.rewards.tracking_sigma)
```

This uses an exponential kernel `exp(-error²/σ)` which:
- Returns ~1.0 when error is small
- Decays smoothly as error increases
- Controlled by `tracking_sigma` (default 0.25)

**Constraint Penalty**:

```python
# From legged_robot.py:527-531
def _reward_dof_pos_limits(self):
    # Penalize dof positions too close to the limit
    out_of_limits = -(self.simulator.dof_pos - self.simulator.dof_pos_limits[:, 0]).clip(max=0.)
    out_of_limits += (self.simulator.dof_pos - self.simulator.dof_pos_limits[:, 1]).clip(min=0.)
    return torch.sum(out_of_limits, dim=1)
```

This computes how far each joint exceeds its limits (if at all) and sums across all joints.

**Smoothness Penalty**:

```python
# From legged_robot.py:499-502
def _reward_dof_acc(self):
    # Penalize dof accelerations
    return torch.sum(torch.square(
        (self.simulator.last_dof_vel - self.simulator.dof_vel) / self.dt), dim=1)
```

Approximates joint acceleration via finite differences and penalizes large accelerations.

**Periodic Gait Reward (WTW-Specific)**:

The Walk These Ways method implements a sophisticated periodic gait reward based on phase tracking:

```python
# From go2_wtw.py:472-484
def _reward_quad_periodic_gait(self):
    quad_reward_fl, self.exp_C_spd_fl, self.exp_C_frc_fl = self._uniped_periodic_gait("FL")
    quad_reward_fr, self.exp_C_spd_fr, self.exp_C_frc_fr = self._uniped_periodic_gait("FR")
    quad_reward_rl, self.exp_C_spd_rl, self.exp_C_frc_rl = self._uniped_periodic_gait("RL")
    quad_reward_rr, self.exp_C_spd_rr, self.exp_C_frc_rr = self._uniped_periodic_gait("RR")
    
    quad_reward = (quad_reward_fl.flatten() + quad_reward_fr.flatten() + 
                   quad_reward_rl.flatten() + quad_reward_rr.flatten())
    return torch.exp(quad_reward)
```

Each leg's reward depends on whether it should be in swing (no contact, high speed) or stance (contact, low speed) based on the current phase `φ` and gait offset `θ`.

**Sources**: [legged_gym/envs/base/legged_robot.py:467-625](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:472-519](), [legged_gym/envs/base/legged_robot_config.py:118-143]()

---

## 2.3.8 Configuration System

Both observations and rewards are highly configurable through the `LeggedRobotCfg` class hierarchy.

### Observation Configuration

```mermaid
graph TB
    subgraph "Environment Config"
        NumObs["env.num_observations<br/>Total observation size"]
        NumPriv["env.num_privileged_obs<br/>Critic observation size"]
        NumActions["env.num_actions<br/>Action space size"]
        FrameStack["env.frame_stack<br/>History length"]
    end
    
    subgraph "Normalization Config"
        ObsScales["normalization.obs_scales<br/>Per-component scaling"]
        ClipObs["normalization.clip_observations<br/>Observation clipping bounds"]
        ClipAct["normalization.clip_actions<br/>Action clipping bounds"]
    end
    
    subgraph "Noise Config"
        AddNoise["noise.add_noise<br/>Enable/disable noise"]
        NoiseLevel["noise.noise_level<br/>Global multiplier"]
        NoiseScales["noise.noise_scales<br/>Per-component noise"]
    end
    
    NumObs --> Usage["Used in<br/>compute_observations"]
    NumPriv --> Usage
    FrameStack --> Usage
    
    ObsScales --> Usage
    ClipObs --> Usage
    
    AddNoise --> Usage
    NoiseLevel --> Usage
    NoiseScales --> Usage
```

**Example Configuration**:

```python
# From legged_robot_config.py:4-9, 195-214
class env:
    num_envs = 4096
    num_observations = 48
    num_privileged_obs = None  # Set to enable asymmetric training
    num_actions = 12
    
class normalization:
    class obs_scales:
        lin_vel = 1.0
        ang_vel = 0.25
        dof_pos = 1.0
        dof_vel = 0.05
        height_measurements = 5.0
    clip_observations = 100.
    clip_actions = 100.

class noise:
    add_noise = True
    noise_level = 1.0
    class noise_scales:
        dof_pos = 0.01
        dof_vel = 0.5
        lin_vel = 0.1
        ang_vel = 0.2
        gravity = 0.05
        height_measurements = 0.1
```

### Reward Configuration

```mermaid
graph TB
    subgraph "Reward Scales"
        Tracking["rewards.scales.tracking_*<br/>Command following"]
        Gait["rewards.scales.*_air_time<br/>rewards.scales.*_clearance<br/>Gait quality"]
        Constraint["rewards.scales.dof_pos_limits<br/>rewards.scales.collision<br/>Safety constraints"]
        Smooth["rewards.scales.dof_vel<br/>rewards.scales.torques<br/>Smoothness/energy"]
    end
    
    subgraph "Reward Parameters"
        OnlyPos["rewards.only_positive_rewards<br/>Clip negative rewards"]
        Sigma["rewards.tracking_sigma<br/>Exponential kernel width"]
        BaseH["rewards.base_height_target<br/>Target base height"]
        FootC["rewards.foot_clearance_target<br/>Target foot clearance"]
    end
    
    Tracking --> Registry["_prepare_reward_function<br/>Auto-register"]
    Gait --> Registry
    Constraint --> Registry
    Smooth --> Registry
    
    OnlyPos --> Compute["compute_reward<br/>Apply clipping"]
    Sigma --> Compute
    BaseH --> Compute
    FootC --> Compute
```

**Example Reward Configuration (WTW)**:

```python
# From go2_wtw_config.py:26-54
class rewards(LeggedRobotCfg.rewards):
    soft_dof_pos_limit = 0.9
    base_height_tracking_sigma = 0.01
    foot_height_offset = 0.022
    foot_clearance_tracking_sigma = 0.01
    only_positive_rewards = True
    
    class scales(LeggedRobotCfg.rewards.scales):
        # Tracking
        tracking_lin_vel = 1.0
        tracking_ang_vel = 0.5
        tracking_base_height = 0.6
        tracking_orientation = 0.6
        tracking_foot_clearance = 0.9
        quad_periodic_gait = 1.5
        
        # Constraints
        dof_pos_limits = -10.0
        collision = -1.0
        lin_vel_z = -0.5
        ang_vel_xy = -0.05
        
        # Smoothness
        dof_vel = -5.e-4
        dof_acc = -2.e-7
        action_rate = -0.01
        action_smoothness = -0.01
        torques = -2.e-4
        foot_landing_vel = -0.1
```

**Configuration Override Pattern**:

Specialized environments override base configuration:

```python
# Inheritance chain: GO2WTWCfg -> LeggedRobotCfg -> BaseConfig
class GO2WTWCfg(LeggedRobotCfg):
    class env(LeggedRobotCfg.env):
        num_observations = int(61 * 5)  # 61 single obs × 5 frames
        num_privileged_obs = int(5 * 99)  # 99 single privileged × 5 frames
        frame_stack = 5
        c_frame_stack = 5
```

**Sources**: [legged_gym/envs/base/legged_robot_config.py:4-9](), [legged_gym/envs/base/legged_robot_config.py:195-214](), [legged_gym/envs/base/legged_robot_config.py:117-143](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-54]()

---

## 2.3.9 Method-Specific Extensions

Different RL methods extend the base observation and reward systems with specialized components.

### Walk These Ways (WTW)

**Additional Observations** (61 dims total):
- `clock_input`: 8 dims (sin/cos of phase for 4 legs)
- `gait_period`: 1 dim (current gait period)
- `base_height_target`: 1 dim (behavior parameter)
- `foot_clearance_target`: 1 dim (behavior parameter)
- `pitch_target`: 1 dim (behavior parameter)
- `theta`: 4 dims (gait offsets for trot/pronk/pace/bound)

**Additional Rewards**:
- `quad_periodic_gait`: Phase-based gait reward using von Mises distribution
- `tracking_base_height`: Track behavior-specific height target
- `tracking_orientation`: Track behavior-specific pitch target
- `tracking_foot_clearance`: Track behavior-specific clearance target

**Implementation**: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-111]()

### Teacher-Student (TS)

**Extended Privileged Observations**:
- History buffer: 20 frames instead of 5
- Additional privileged info for critic training
- No change to standard observations

**Implementation**: See [Go2 Teacher-Student](#4.2.3)

### Explicit Estimator (EE)

**Estimator Labels** (24 dims):
- `base_lin_vel`: 3 dims
- `base_ang_vel`: 3 dims
- `projected_gravity`: 3 dims
- Foot contact states: 4 dims
- Foot positions: 12 dims (3 per foot × 4 feet)

These labels are used as targets for a separate estimator network trained concurrently.

**Implementation**: See [Go2 Explicit Estimator](#4.2.4)

### DreamWaQ

**Additional Observations**:
- VAE latent encoding of terrain
- Next-state prediction targets

**Implementation**: See [Go2 DreamWaQ](#4.2.6)

**Sources**: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-70](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:10-73]()

---

## 2.3.10 Integration with Training Loop

The observation and reward systems integrate with the environment step cycle:

```mermaid
sequenceDiagram
    participant Policy as Actor Policy
    participant Env as LeggedRobot
    participant Sim as Simulator
    participant Rew as Reward System
    
    Policy->>Env: step(actions)
    Env->>Env: _pre_sim_step<br/>Clip actions, update history
    Env->>Sim: simulator.step(actions)
    Sim-->>Env: Physics update complete
    
    Env->>Env: post_physics_step
    Env->>Env: check_termination
    Env->>Rew: compute_reward
    
    loop For each reward function
        Rew->>Rew: reward_functions[i]()
        Rew->>Rew: Scale and accumulate
    end
    
    Rew-->>Env: rew_buf
    
    Env->>Env: reset_idx(done_envs)
    Env->>Env: compute_observations
    
    Env->>Env: Apply noise
    Env->>Env: Stack frames
    Env->>Env: Clip observations
    
    Env-->>Policy: obs_buf, privileged_obs_buf,<br/>rew_buf, reset_buf, extras
```

**Key Points**:

1. **Observation Timing**: Observations are computed after rewards and resets to ensure they reflect the current state
2. **Frame Stacking**: New frames are appended to history after noise injection
3. **Reward Aggregation**: All reward components are summed before the optional positive clipping
4. **Episode Statistics**: `episode_sums` dictionary tracks per-component rewards for logging

**Sources**: [legged_gym/envs/base/legged_robot.py:37-76](), [legged_gym/envs/base/legged_robot.py:151-169](), [legged_gym/envs/base/legged_robot.py:171-223]()

---

# Page: Simulator Backends

# Simulator Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)

</details>



This page is an overview of the three physics backends supported by LeggedGym-Ex: **IsaacGym**, **Genesis**, and **IsaacLab** (Isaac Sim). It covers how the active backend is selected at startup, the common interface all three backends implement, and a high-level comparison of their trade-offs.

For the abstract base class contract that every backend must satisfy, see [Simulator Abstraction Layer](#2.1). For implementation details of each backend, see [Isaac Gym Simulator](#3.1), [Genesis Simulator](#3.2), and [Isaac Lab Simulator](#3.3).

---

## Backend Selection

The active backend is determined at import time in [legged_gym/__init__.py:8-18]() by two factors: the Python interpreter version and the `SIMULATOR` environment variable. The selected backend is stored in the module-level constant `SIMULATOR` which is used throughout the codebase to conditionally import backend-specific code.

| Python Version | Environment Variable | Active Backend | Import Statement |
|---|---|---|---|
| 3.6 ≤ version ≤ 3.8 | *(ignored)* | IsaacGym | `import isaacgym` |
| ≥ 3.10 | `SIMULATOR=genesis` | Genesis | `import genesis as gs` |
| ≥ 3.10 | `SIMULATOR=isaaclab` | IsaacLab | `import isaaclab` |
| ≥ 3.10 | *(other/unset)* | N/A | `ValueError` raised |

**Rationale:** IsaacGym requires Python 3.6–3.8 due to dependencies on older PyTorch/CUDA versions. Genesis and IsaacLab require Python 3.10+ for modern language features and updated dependencies.

**Selection flow diagram:**

```mermaid
flowchart TD
    Start["legged_gym/__init__.py imports"]
    Start --> VersionCheck["sys.version_info check"]
    VersionCheck -->|"version[1] >= 6 and <= 8"| IGym["SIMULATOR = 'isaacgym'"]
    VersionCheck -->|"version[1] >= 10"| EnvCheck["os.getenv('SIMULATOR')"]
    EnvCheck -->|"'genesis'"| Gen["SIMULATOR = 'genesis'"]
    EnvCheck -->|"'isaaclab'"| ILab["SIMULATOR = 'isaaclab'"]
    EnvCheck -->|"other/None"| Error["ValueError: Unsupported SIMULATOR"]
    IGym --> ImportIG["import isaacgym"]
    Gen --> ImportGen["import genesis as gs"]
    ILab --> ImportIL["import isaaclab"]
    ImportIG --> Ready["Backend ready"]
    ImportGen --> Ready
    ImportIL --> Ready
    Error --> Fail["Import fails"]
```

Sources: [legged_gym/__init__.py:8-18](), [legged_gym/__init__.py:19-36]()

---

## Class Hierarchy

All three backends implement the abstract `Simulator` base class defined in [legged_gym/simulator/simulator.py](), and are exported from [legged_gym/simulator/__init__.py]().

`BaseTask` reads the module-level `SIMULATOR` string and instantiates exactly one concrete class [legged_gym/envs/base/base_task.py:41-48]().

**Class relationships diagram:**

```mermaid
classDiagram
    class Simulator {
        <<abstract>>
        +step()
        +post_physics_step()
        +reset_idx(env_ids)
        +reset_dofs(env_ids, dof_pos, dof_vel)
        +reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)
        +update_sensors()
        +update_terrain_curriculum(env_ids, move_up, move_down)
        +push_robots()
        +draw_debug_vis()
        +set_viewer_camera(eye, target)
        #_parse_cfg()
        #_create_sim()
        #_create_envs()
        #_init_buffers()
        #_init_height_points()
        #_get_env_origins()
        #_update_surrounding_heights()
        #_compute_torques(actions)
        #_init_domain_params()
        #_randomize_friction(env_ids)
        #_randomize_base_mass(env_ids)
        #_randomize_com_displacement(env_ids)
        #_randomize_joint_armature(env_ids)
        #_randomize_joint_friction(env_ids)
        #_randomize_joint_damping(env_ids)
        #_randomize_pd_gain(env_ids)
    }
    class IsaacGymSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class GenesisSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class IsaacLabSimulator {
        +step()
        +post_physics_step()
        +reset_idx()
    }
    class BaseTask {
        +simulator : Simulator
    }
    Simulator <|-- IsaacGymSimulator
    Simulator <|-- GenesisSimulator
    Simulator <|-- IsaacLabSimulator
    BaseTask --> Simulator : "instantiates one of"
```

Sources: [legged_gym/simulator/simulator.py:1-36](), [legged_gym/simulator/__init__.py:1-4](), [legged_gym/envs/base/base_task.py:41-48]()

---

## Backend Comparison

The following table summarizes the practical trade-offs between the three backends based on their implementation characteristics and capabilities.

| Feature | IsaacGym | Genesis | IsaacLab (Isaac Sim) |
|---|---|---|---|
| **Primary strength** | Fastest training throughput | Balanced speed + advanced physics | Most realistic rendering |
| **Rendering quality** | Basic | Medium | High (ray tracing) |
| **Training speed** | Fastest | Fast | Slower |
| **Fluid / soft-body support** | No | Yes | Limited |
| **Python version** | 3.6–3.8 | ≥ 3.10 | ≥ 3.10 |
| **Backend selection** | Automatic (by Python version) | `SIMULATOR=genesis` | `SIMULATOR=isaaclab` |
| **Simulator class** | `IsaacGymSimulator` | `GenesisSimulator` | `IsaacLabSimulator` |
| **Implementation file** | `isaacgym_simulator.py` | `genesis_simulator.py` | `isaaclab_simulator.py` |
| **Core API** | `gymapi.Gym` | `gs.Scene` | `SimulationContext` |
| **Robot representation** | Actor handles | `gs.morphs.URDF` entity | `Articulation` object |
| **Environment creation** | Per-env loop | Batch build | Clone-based |
| **Domain randomization timing** | Creation-time | Per-reset | Runtime modifiable |
| **Terrain: plane** | ✓ | ✓ | ✓ |
| **Terrain: heightfield** | ✓ | ✓ | ✗ (not implemented) |
| **Terrain: trimesh** | ✓ | ✗ (not validated) | ✓ |
| **Depth camera** | WarpCam (warp-based) | `gs.sensors.DepthCamera` | `ContactSensor` framework |
| **Contact sensing** | Net force tensor | `get_links_net_contact_force()` | `ContactSensor.data` |
| **State access** | Wrapped GPU tensors | Entity methods | Articulation properties |

Sources: [README.md:15-19](), [legged_gym/simulator/isaacgym_simulator.py:1-50](), [legged_gym/simulator/genesis_simulator.py:242-333](), [legged_gym/simulator/isaaclab_simulator.py:186-248]()

---

## Shared Initialization Sequence

Every backend follows the same construction order, enforced by `Simulator.__init__()`. The abstract base class ensures consistent initialization across all backends.

**Initialization sequence diagram:**

```mermaid
sequenceDiagram
    participant BaseTask
    participant Simulator["Simulator\n(concrete subclass)"]
    participant SimAPI["Backend API\n(gymapi/gs/isaaclab)"]
    
    BaseTask->>Simulator: "__init__(cfg, sim_params, device, headless)"
    Note over Simulator: Store configuration
    Simulator->>Simulator: "_parse_cfg()"
    Note over Simulator: Extract control_dt,<br/>debug flags, etc.
    Simulator->>Simulator: "_create_sim()"
    Simulator->>SimAPI: "Create simulation context"
    Note over SimAPI: gymapi.create_sim() /<br/>gs.Scene() /<br/>SimulationContext()
    SimAPI-->>Simulator: "Simulation handle"
    Simulator->>Simulator: "Add terrain (plane/heightfield/trimesh)"
    Simulator->>Simulator: "_create_envs()"
    Simulator->>SimAPI: "Load robot assets"
    Simulator->>SimAPI: "Create num_envs instances"
    SimAPI-->>Simulator: "Environment handles"
    Simulator->>Simulator: "Find link indices (feet, termination, etc.)"
    Simulator->>Simulator: "_init_buffers()"
    Note over Simulator: Allocate tensors for:<br/>base_pos, dof_pos, forces,<br/>heights, depth_images
    Simulator->>Simulator: "_init_domain_params()"
    Note over Simulator: Initialize DR buffers:<br/>friction, mass, COM, gains
    Simulator-->>BaseTask: "Simulator ready"
```

After construction, `BaseTask` stores the `simulator` object and uses it for all physics interactions. The environment classes (`LeggedRobot` and subclasses) access physics state via properties like `self.simulator.base_lin_vel`, `self.simulator.dof_pos`, and call methods like `step()`, `post_physics_step()`, `reset_idx()`.

Sources: [legged_gym/simulator/simulator.py:7-18](), [legged_gym/envs/base/base_task.py:41-48](), [legged_gym/simulator/isaacgym_simulator.py:221-364](), [legged_gym/simulator/genesis_simulator.py:242-421](), [legged_gym/simulator/isaaclab_simulator.py:186-468]()

---

## Domain Randomisation Support

All three backends implement the same set of domain randomisation methods. These are called from `reset_idx` when the corresponding flag is set in the environment configuration.

| Method | Parameter randomised |
|---|---|
| `_randomize_friction` | Link surface friction coefficients |
| `_randomize_base_mass` | Added mass on the base body |
| `_randomize_com_displacement` | Centre-of-mass offset (x, y, z) |
| `_randomize_joint_armature` | Rotor inertia per joint |
| `_randomize_joint_friction` | Viscous joint friction |
| `_randomize_joint_damping` | Joint damping coefficient |
| `_randomize_pd_gain` | PD controller `kp` and `kd` scale factors |

The randomised values are stored in per-environment tensors and exposed as properties (e.g., `dr_friction_values`, `dr_added_base_mass`, `dr_kp_scale`) so that environments can include them in privileged observations.

Sources: [legged_gym/simulator/simulator.py:172-240](), [legged_gym/simulator/genesis_simulator.py:62-78](), [legged_gym/simulator/isaaclab_simulator.py:66-84]()

---

## Per-Backend Summaries

### IsaacGym — `IsaacGymSimulator`

- Uses the NVIDIA Isaac Gym Preview API, which requires Python 3.6–3.8 and a compatible CUDA-enabled GPU.
- Environments are vectorised natively in GPU memory; all environment instances share a single GPU simulation context.
- Supports `plane`, `heightfield`, and `trimesh` terrain types.
- Optional WarpCam depth-sensor integration for depth-image-based navigation policies.
- Detailed documentation: [Isaac Gym Simulator](#3.1).

### Genesis — `GenesisSimulator`

- Uses the [Genesis](https://github.com/Genesis-Embodied-AI/Genesis) physics engine (`import genesis as gs`).
- Scene is constructed via `gs.Scene` with a Newton constraint solver [legged_gym/simulator/genesis_simulator.py:229-257]().
- All environments are instances inside a single `gs.Scene`; the scene is built once with `self._scene.build(n_envs=self._num_envs)`.
- Supports `plane` and `heightfield` terrain; trimesh is present in code but marked as unvalidated.
- Depth images are obtained through the Genesis camera API (`_update_depth_images`).
- Detailed documentation: [Genesis Simulator](#3.2).

### IsaacLab — `IsaacLabSimulator`

- Uses the Isaac Lab framework on top of Isaac Sim (Omniverse), requiring Python ≥ 3.10 and `SIMULATOR=isaaclab`.
- Simulation context is a `sim_utils.SimulationContext`; the robot is represented as an `Articulation` object cloned across all environments via `Cloner` [legged_gym/simulator/isaaclab_simulator.py:164-184]().
- Contact detection uses `ContactSensor` from `isaaclab.sensors`.
- Stepping includes a decimation loop: the inner physics step runs `cfg.control.decimation` times per control step, with rendering called once outside the loop [legged_gym/simulator/isaaclab_simulator.py:29-41]().
- Supports `plane` and `trimesh` terrain; heightfield is not yet implemented.
- Detailed documentation: [Isaac Lab Simulator](#3.3).

Sources: [legged_gym/simulator/genesis_simulator.py:229-320](), [legged_gym/simulator/isaaclab_simulator.py:164-329](), [README.md:12-19]()

---

# Page: Isaac Gym Simulator

# Isaac Gym Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)

</details>



## Purpose and Scope

This page documents the `IsaacGymSimulator` class ([legged_gym/simulator/isaacgym_simulator.py:17-30]()), which is the concrete backend that drives physics simulation using NVIDIA Isaac Gym. Isaac Gym is the **legacy backend** designed for **Python 3.6-3.8** environments and optimized for **maximum training speed** at the cost of some runtime flexibility.

This page covers the full lifecycle from initialization through per-step execution, terrain loading, and the optional WarpCam depth sensor integration, with emphasis on the unique architectural characteristics that distinguish Isaac Gym from the Genesis and Isaac Lab backends.

This page is specifically about the Isaac Gym *backend implementation*. For the abstract contract that all backends must satisfy, see the Simulator Abstraction Layer [2.1](#2.1). For the Genesis and Isaac Lab backends, see [3.2](#3.2) and [3.3](#3.3) respectively. For how the environment layer calls into this simulator, see the Base Environment [4.1](#4.1).

---

## Overview and Key Characteristics

The Isaac Gym backend has distinct architectural characteristics that affect both performance and usage patterns:

**Python Version Requirement**

| Characteristic | Constraint |
|---|---|
| **Python Version** | 3.6 - 3.8 (PyTorch 1.8.1) |
| **Selection Logic** | Automatic when `sys.version_info[1] <= 8` |
| **Incompatibility** | Cannot run Genesis or Isaac Lab (require Python 3.10+) |

Sources: [legged_gym/__init__.py:16-17]()

**Key Architectural Differences**

| Feature | Isaac Gym | Genesis | Isaac Lab |
|---|---|---|
| **Environment Creation** | Per-environment loop | Batch scene build | Clone-based from template |
| **Domain Randomization** | Creation-time only | Runtime modifiable | Runtime modifiable |
| **Training Speed** | **Fastest** | Fast & balanced | Slower (realistic rendering) |
| **Rendering Quality** | Basic | Good | **Photorealistic** |
| **Depth Camera** | WarpCam (external) | Built-in | ContactSensor API |
| **Physics Flexibility** | Standard rigid bodies | Fluid/soft bodies | Standard rigid bodies |

The **per-environment creation loop** means that each of the 4096 parallel environments is created sequentially with individualized properties. This contrasts with Isaac Lab's clone-based approach (one template, N clones) and Genesis's batch build (all at once).

The **creation-time domain randomization** constraint means that physical properties (friction, mass, COM, joint properties) are sampled during `_create_envs()` and **cannot be modified** until the simulator is rebuilt. Only PD gains can be re-randomized at episode reset. This is a fundamental limitation of the Isaac Gym API.

Sources: [legged_gym/simulator/isaacgym_simulator.py:231-350](), [legged_gym/simulator/isaacgym_simulator.py:920-968]()

---

## Class Hierarchy

The `IsaacGymSimulator` class inherits from the abstract `Simulator` base class and is only imported when the `SIMULATOR` environment variable equals `"isaacgym"`.

**IsaacGymSimulator class hierarchy**

```mermaid
classDiagram
    class Simulator {
        <<abstract>>
        +step()
        +post_physics_step()
        +reset_idx(env_ids)
        +reset_dofs(env_ids, dof_pos, dof_vel)
        +reset_root_states(env_ids, ...)
        +update_sensors()
        +update_terrain_curriculum(env_ids, ...)
        +push_robots()
        +draw_debug_vis()
        +set_viewer_camera(eye, target)
        #_parse_cfg()
        #_create_sim()
        #_create_envs()
        #_init_buffers()
        #_init_height_points()
        #_get_env_origins()
        #_update_surrounding_heights()
        #_check_base_pos_out_of_bound()
        #_compute_torques(actions)
        #_init_domain_params()
        #_randomize_friction(env_ids)
        #_randomize_base_mass(env_ids)
        #_randomize_com_displacement(env_ids)
        #_randomize_joint_armature(env_ids)
        #_randomize_joint_friction(env_ids)
        #_randomize_joint_damping(env_ids)
        #_randomize_pd_gain(env_ids)
    }
    class IsaacGymSimulator {
        -_gym : gymapi.Gym
        -_sim : gymapi.Sim
        -_sim_params : gymapi.SimParams
        -_viewer : gymapi.Viewer
        -_root_states : Tensor
        -_dof_state : Tensor
        -_rigid_body_states : Tensor
        -_link_contact_forces : Tensor
        -_height_samples : Tensor
        -sensor : WarpCam
        +step(actions)
        +post_physics_step()
        +reset_idx(env_ids)
        +reset_dofs(env_ids, dof_pos, dof_vel)
        +reset_root_states(env_ids, ...)
        +push_robots()
        +update_terrain_curriculum(env_ids, ...)
        #_create_sim()
        #_create_envs()
        #_init_buffers()
        #_create_warp_envs()
        #_create_warp_tensors()
        #_update_depth_images()
        #_randomize_pd_gain(env_ids)
    }
    Simulator <|-- IsaacGymSimulator
```

Sources: [legged_gym/simulator/simulator.py:1-613](), [legged_gym/simulator/isaacgym_simulator.py:17-30]()

---

## Initialization Sequence

The `__init__` method runs two distinct phases: Isaac Gym infrastructure setup, then optional WarpCam initialization.

**IsaacGymSimulator initialization sequence**

```mermaid
sequenceDiagram
    participant Caller as "BaseTask"
    participant IGS as "IsaacGymSimulator.__init__"
    participant GymAPI as "gymapi / gymutil"
    participant Base as "Simulator.__init__"
    participant WarpCam as "WarpCam"

    Caller->>IGS: "__init__(cfg, sim_params, sim_device, headless)"
    IGS->>GymAPI: "gymapi.acquire_gym()"
    IGS->>GymAPI: "gymutil.parse_sim_config(sim_params, self._sim_params)"
    IGS->>GymAPI: "gymutil.parse_device_str(sim_device)"
    IGS->>Base: "super().__init__(...)"
    Base->>IGS: "_parse_cfg()"
    Base->>IGS: "_create_sim()"
    Base->>IGS: "_create_envs()"
    Base->>IGS: "_init_buffers()"
    Note over IGS: "If cfg.sensor.use_warp:"
    IGS->>IGS: "wp.init()"
    IGS->>IGS: "_create_warp_envs()"
    IGS->>IGS: "_create_warp_tensors()"
    IGS->>WarpCam: "WarpCam(warp_tensor_dict, ...)"
    IGS->>WarpCam: "sensor.update()"
```

Sources: [legged_gym/simulator/isaacgym_simulator.py:17-38]()

---

## Per-Step Execution

### `step(actions)`

The `step` method is called once per policy decision step. It subdivides the policy timestep into `decimation` physics sub-steps.

[legged_gym/simulator/isaacgym_simulator.py:41-53]()

| Action | IsaacGym API call |
|---|---|
| Render viewer | `_render()` (internal) |
| Save previous velocities | Direct tensor copy |
| Compute PD torques | `_compute_torques(actions)` |
| Write torques to sim | `gym.set_dof_actuation_force_tensor()` |
| Advance physics | `gym.simulate()` + `gym.fetch_results()` |
| Sync DOF state | `gym.refresh_dof_state_tensor()` |

The loop runs exactly `cfg.control.decimation` times. Torques are recomputed each sub-step using the latest `_dof_pos` and `_dof_vel` tensors (which are updated by `refresh_dof_state_tensor` mid-loop).

### `post_physics_step()`

Called after `step()` returns, to refresh all other state tensors and derived quantities.

[legged_gym/simulator/isaacgym_simulator.py:55-88]()

**post_physics_step data flow**

```mermaid
flowchart TD
    A["gym.refresh_actor_root_state_tensor()"] --> B["_base_pos, _base_quat update"]
    B --> C["_check_base_pos_out_of_bound()"]
    C --> D["gym.refresh_net_contact_force_tensor()"]
    D --> E["gym.refresh_rigid_body_state_tensor()"]
    E --> F["_base_lin_vel = quat_rotate_inverse(_base_quat, root_states[7:10])"]
    F --> G["_base_ang_vel = quat_rotate_inverse(_base_quat, root_states[10:13])"]
    G --> H["_projected_gravity = quat_rotate_inverse(_base_quat, _global_gravity)"]
    H --> I["_feet_vel, _feet_pos from _rigid_body_states"]
    I --> J{"cfg.asset.obtain_link_contact_states?"}
    J -- Yes --> K["_link_contact_states updated"]
    J --> L{"cfg.terrain.measure_heights?"}
    L -- Yes --> M["_update_surrounding_heights()"]
    M --> N{"cfg.terrain.obtain_terrain_info_around_feet?"}
    N -- Yes --> O["_calc_terrain_info_around_feet()"]
    L --> P{"cfg.sensor.use_warp?"}
    P -- Yes --> Q["Update sensor_pos_tensor, sensor_quat_tensor"]
```

Sources: [legged_gym/simulator/isaacgym_simulator.py:55-88]()

---

## Reset Flow

### `reset_idx(env_ids)`

Resets bookkeeping buffers (last velocity tensors) and re-samples PD gains if domain randomization is active. Unlike `reset_dofs` and `reset_root_states`, this method does **not** call any Isaac Gym API writes—it only updates local tensors.

[legged_gym/simulator/isaacgym_simulator.py:90-106]()

### `reset_dofs(env_ids, dof_pos, dof_vel)`

Writes DOF positions and velocities for the specified environments to the `_dof_state` tensor, then pushes the update to the simulator via `gym.set_dof_state_tensor_indexed()`.

[legged_gym/simulator/isaacgym_simulator.py:108-116]()

### `reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)`

Writes the 13-element root state (position, quaternion, linear velocity, angular velocity) to `_root_states` and pushes via `gym.set_actor_root_state_tensor_indexed()`.

[legged_gym/simulator/isaacgym_simulator.py:118-130]()

**Reset call relationships**

```mermaid
flowchart LR
    LR["LeggedRobot.reset_idx()"] --> RI["IsaacGymSimulator.reset_idx(env_ids)"]
    LR --> RD["IsaacGymSimulator.reset_dofs(env_ids, dof_pos, dof_vel)"]
    LR --> RR["IsaacGymSimulator.reset_root_states(env_ids, ...)"]
    RD --> GD["gym.set_dof_state_tensor_indexed()"]
    RR --> GR["gym.set_actor_root_state_tensor_indexed()"]
```

Sources: [legged_gym/simulator/isaacgym_simulator.py:90-130]()

---

## Terrain Loading

Terrain creation happens inside `_create_sim()`. The `mesh_type` configuration field selects one of three terrain representations.

[legged_gym/simulator/isaacgym_simulator.py:202-229]()

| `mesh_type` value | Python path | Isaac Gym API |
|---|---|---|
| `"plane"` | `_create_ground_plane()` | Adds a ground plane actor |
| `"heightfield"` | `_create_heightfield()` + `Terrain(cfg.terrain)` | `gym.add_heightfield()` |
| `"trimesh"` | `_create_trimesh()` + `Terrain(cfg.terrain)` | `gym.add_triangle_mesh()` |

The `Terrain` class ([legged_gym/utils/terrain.py:37-243]()) generates the raw heightfield and/or trimesh data. For rough terrain environments, `Go2RoughCommonCfg` selects `"trimesh"` when using Isaac Gym ([legged_gym/envs/base/common_cfgs.py:76-79]()).

After the terrain is created, `_get_env_origins()` assigns each environment an origin position. For heightfield/trimesh terrain, origins are drawn from `_terrain_origins` (a `[num_rows, num_cols, 3]` tensor) and environments are distributed across terrain tiles by initial level and type. For flat planes, a regular grid is used.

[legged_gym/simulator/isaacgym_simulator.py:459-484]()

### Height Sampling

`_init_height_points()` pre-allocates a `[num_envs, num_height_points, 3]` grid in the robot base frame using `cfg.terrain.measured_points_x/y`. Each call to `_update_surrounding_heights()` rotates these points by the current base yaw, translates to world frame, and bilinearly samples `_height_samples` (the raw heightfield array) to produce `_measured_heights`.

[legged_gym/simulator/isaacgym_simulator.py:446-511]()

---

## Environment (Actor) Creation: Per-Environment Loop

`_create_envs()` uses a **per-environment sequential loop** to create all parallel environments. This is the key architectural difference from Genesis (batch build) and Isaac Lab (clone-based).

[legged_gym/simulator/isaacgym_simulator.py:231-350]()

**Per-environment creation loop architecture**

```mermaid
flowchart TD
    A["Load URDF via gym.load_asset()"] --> B["Read DOF and rigid body names"]
    B --> C["Build feet_names, penalized_contact_names, termination_contact_names"]
    C --> D["_get_env_origins()"]
    D --> E["_init_domain_params()"]
    E --> F["for i in range(num_envs):<br/>Sequential loop per environment"]
    F --> G["gym.create_env(env_lower, env_upper, sqrt(num_envs))"]
    G --> H["_process_rigid_shape_props(i)<br/>Sample friction for env i"]
    H --> I["gym.set_asset_rigid_shape_properties()"]
    I --> J["gym.create_actor(env_handle, robot_asset, start_pose, name, i)"]
    J --> K["_process_dof_props(i)<br/>Set torque limits for env i"]
    K --> L["gym.set_actor_dof_properties()"]
    L --> M["_process_rigid_body_props(i)<br/>Sample mass/COM for env i"]
    M --> N["gym.set_actor_rigid_body_properties()"]
    N --> F
    F --> O["Resolve body handle indices:<br/>feet, penalized, termination, contact_state"]
    O --> P["gym.prepare_sim()<br/>Finalize simulation setup"]
    P --> Q{"headless == False?"}
    Q -- No --> R["gym.create_viewer()"]
```

**Critical characteristics of the per-environment loop:**

1. **Sequential execution**: Environments 0 through N-1 are created one at a time
2. **Per-environment randomization**: Each `_process_*` callback receives `env_id` and samples independent random values
3. **Immutable after creation**: Physical properties (friction, mass, COM) **cannot be changed** after `gym.prepare_sim()` is called
4. **Memory efficiency**: Each environment's properties are set individually, avoiding the need for large batch operations

This contrasts with:
- **Isaac Lab**: Creates one template environment, then uses `Cloner.clone()` to duplicate it N times
- **Genesis**: Builds all environments simultaneously using `scene.build(n_envs=N)`

Sources: [legged_gym/simulator/isaacgym_simulator.py:231-350]()

### Asset Configuration

Asset options are populated from `cfg.asset` fields. Key options:

| `AssetOptions` field | Config path |
|---|---|
| `default_dof_drive_mode` | `cfg.asset.default_dof_drive_mode` |
| `collapse_fixed_joints` | `cfg.asset.collapse_fixed_joints` |
| `replace_cylinder_with_capsule` | `cfg.asset.replace_cylinder_with_capsule` |
| `armature` | `cfg.asset.armature` |
| `disable_gravity` | `cfg.asset.disable_gravity` |

[legged_gym/simulator/isaacgym_simulator.py:244-259]()

---

## Buffer Initialization

`_init_buffers()` acquires GPU state tensors from Isaac Gym and creates PyTorch tensor views over them. These are zero-copy wrappers—writes to the PyTorch tensors are directly visible to the simulator.

[legged_gym/simulator/isaacgym_simulator.py:351-444]()

| Tensor name | Shape | Source |
|---|---|---|
| `_root_states` | `[num_envs*num_actors, 13]` | `gym.acquire_actor_root_state_tensor()` |
| `_dof_state` | `[num_envs * num_dof, 2]` | `gym.acquire_dof_state_tensor()` |
| `_dof_pos` | `[num_envs, num_dof]` | View of `_dof_state[...,0]` |
| `_dof_vel` | `[num_envs, num_dof]` | View of `_dof_state[...,1]` |
| `_rigid_body_states` | `[num_envs, num_bodies, 13]` | `gym.acquire_rigid_body_state_tensor()` |
| `_link_contact_forces` | `[num_envs, num_bodies, 3]` | `gym.acquire_net_contact_force_tensor()` |
| `_base_pos` | `[num_envs, 3]` | Slice of `_root_states[:,0:3]` |
| `_base_quat` | `[num_envs, 4]` | Slice of `_root_states[:,3:7]` |
| `_depth_images` | `[num_envs, num_history, H, W]` | Allocated separately if `cfg.sensor.add_depth` |

---

## Domain Randomization: Creation-Time Constraint

Domain randomization parameters are stored per environment as tensors and exposed as properties on the simulator (e.g., `dr_friction_values`, `dr_added_base_mass`, `dr_rand_push_vels`).

**Isaac Gym's fundamental limitation**: Physical properties can **only be set during environment creation**, not modified at runtime. This is a core constraint of the Isaac Gym API.

### Creation-Time Randomization (Immutable)

The following randomizations are applied during `_create_envs()` via rigid shape and rigid body property callbacks, and **cannot be changed until the simulator is rebuilt**:

**Friction Randomization**

[legged_gym/simulator/isaacgym_simulator.py:920-946]()

```python
def _process_rigid_shape_props(props, env_id):
    # Sampled once during _create_envs(), per environment
    if env_id == 0:
        friction_buckets = torch_rand_float(friction_range[0], friction_range[1], (num_buckets,1))
    props[s].friction = friction_coeffs[env_id]
    # ⚠️ IMMUTABLE: Cannot change after gym.prepare_sim()
```

| Parameter | Config Path | Applied Via |
|---|---|---|
| **Friction** | `cfg.domain_rand.friction_range` | `gym.set_asset_rigid_shape_properties()` |
| **Base Mass** | `cfg.domain_rand.added_mass_range` | `gym.set_actor_rigid_body_properties()` |
| **COM Displacement** | `cfg.domain_rand.com_pos_x/y/z_range` | `gym.set_actor_rigid_body_properties()` |
| **Joint Armature** | `cfg.domain_rand.joint_armature_range` | `_process_dof_props()` |
| **Joint Friction** | `cfg.domain_rand.joint_friction_range` | `_process_dof_props()` |
| **Joint Damping** | `cfg.domain_rand.joint_damping_range` | `_process_dof_props()` |

All of these are sampled **once per environment** during the sequential creation loop and stored in `_init_domain_params()` buffers. They are exposed as read-only properties for use in privileged observations, but cannot be modified during training.

Sources: [legged_gym/simulator/isaacgym_simulator.py:597-640](), [legged_gym/simulator/isaacgym_simulator.py:920-999]()

### Runtime Randomization (Episode Reset Only)

Only **PD gains** can be re-randomized at episode reset:

**PD Gain Randomization**

[legged_gym/simulator/isaacgym_simulator.py:635-640]()

```python
def _randomize_pd_gain(env_ids):
    # ✓ Can be re-sampled every episode
    self._kp_scale[env_ids] = torch_rand_float(kp_range[0], kp_range[1], ...)
    self._kd_scale[env_ids] = torch_rand_float(kd_range[0], kd_range[1], ...)
```

| Parameter | Config Path | When Applied |
|---|---|---|
| **PD Gains** | `cfg.domain_rand.kp_range` / `kd_range` | Every `reset_idx()` call |

This is the **only** domain randomization parameter that can change during training in Isaac Gym.

### Comparison with Other Backends

| Randomization Type | Isaac Gym | Genesis | Isaac Lab |
|---|---|---|
| Friction | **Creation only** | Runtime | Runtime |
| Mass | **Creation only** | Runtime | Runtime |
| COM | **Creation only** | Runtime | Runtime |
| Joint Properties | **Creation only** | Runtime | Runtime |
| PD Gains | **Runtime** | Runtime | Runtime |

The creation-time constraint is why Isaac Gym training typically uses:
1. Large batch sizes (4096+ envs) to get diverse randomization within a single episode
2. Shorter episode lengths to cycle through different randomization samples more frequently

Sources: [legged_gym/simulator/isaacgym_simulator.py:597-640](), [legged_gym/simulator/isaacgym_simulator.py:920-999]()

### Push Randomization

`push_robots()` samples random base velocities and writes them directly to `_root_states[:,7:9]`, then calls `gym.set_actor_root_state_tensor()`.

[legged_gym/simulator/isaacgym_simulator.py:145-149]()

### Torque Computation

`_compute_torques(actions)` supports three control modes:

| `control_type` | Torque formula |
|---|---|
| `"P"` (position) | `kp_scale * p_gains * (actions_scaled + default_dof_pos - dof_pos) - kd_scale * d_gains * dof_vel` |
| `"V"` (velocity) | `kp_scale * p_gains * (actions_scaled - dof_vel) - kd_scale * d_gains * (dof_vel - last_dof_vel) / dt` |
| `"T"` (torque)   | `actions_scaled` directly |

All outputs are clipped to `±torque_limits`.

[legged_gym/simulator/isaacgym_simulator.py:569-595]()

---

## Terrain Curriculum

`update_terrain_curriculum(env_ids, move_up, move_down)` adjusts `_terrain_levels` for the specified environments:

- Levels increase/decrease by 1 based on performance signals from `LeggedRobot`.
- Environments that reach the maximum level are re-assigned to a random level (to avoid overfitting to the hardest terrain).
- The new `_env_origins` are read from `_terrain_origins[level, type]`.

[legged_gym/simulator/isaacgym_simulator.py:135-143]()

---

## WarpCam Depth Sensor Integration

When `cfg.sensor.use_warp` is `True`, the simulator performs GPU-accelerated ray-traced depth rendering using NVIDIA Warp.

**WarpCam integration architecture**

```mermaid
flowchart TD
    A["_create_warp_envs()"] --> B["Build trimesh.Trimesh from terrain vertices/faces"]
    B --> C["Translate mesh to align with world origin"]
    C --> D["wp.from_torch(vertex_tensor, dtype=wp.vec3)"]
    D --> E["wp.Mesh(points, indices) → wp_meshes"]
    E --> F["mesh_ids_array = wp.array([wp_meshes.id], dtype=wp.uint64)"]
    F --> G["_create_warp_tensors()"]
    G --> H["Allocate depth_image_tensor_warp: [num_envs, num_sensors, H, W]"]
    H --> I["Compute sensor_offset_pos, sensor_offset_quat from cfg.sensor.depth_camera_config"]
    I --> J["WarpCam(warp_tensor_dict, num_envs, cfg.sensor, mesh_ids, device)"]
    J --> K["per step: post_physics_step() updates _sensor_pos_tensor, _sensor_quat_tensor"]
    K --> L["_update_depth_images(): sensor.update() fills _depth_images"]
```

Sources: [legged_gym/simulator/isaacgym_simulator.py:642-723]()

### Key configuration fields for WarpCam

| Config path | Role |
|---|---|
| `cfg.sensor.use_warp` | Enable WarpCam (requires `add_depth=True`) |
| `cfg.sensor.depth_camera_config.resolution` | `[width, height]` in pixels |
| `cfg.sensor.depth_camera_config.pos` | Camera offset from base frame (XYZ) |
| `cfg.sensor.depth_camera_config.euler` | Camera orientation offset (roll/pitch/yaw) |
| `cfg.sensor.depth_camera_config.near_clip` / `far_clip` | Depth clipping range |
| `cfg.sensor.depth_camera_config.return_pointcloud` | Output `[H, W, 3]` XYZ instead of scalar depth |
| `cfg.sensor.depth_camera_config.num_history` | Number of depth frames stored per environment |

The sensor pose is updated every `post_physics_step()` by computing the world-frame sensor position and quaternion from the base pose and the fixed offset:

```
sensor_quat = quat_mul(base_quat, sensor_offset_quat)
sensor_pos  = base_pos + quat_apply(base_quat, sensor_offset_pos)
```

[legged_gym/simulator/isaacgym_simulator.py:83-88]()

Depth images are normalized after clipping:

```
depth_images = (depth_images - near_clip) / (far_clip - near_clip) - 0.5
```

[legged_gym/simulator/isaacgym_simulator.py:709-722]()

For full documentation of WarpCam internals, see [8.2](#8.2).

---

## Debug Visualization

`draw_debug_vis()` is only active when a viewer is present. It delegates to three optional helpers controlled by config flags:

| Config flag | Helper method |
|---|---|
| `cfg.env.debug_draw_height_points_around_base` | `_draw_height_points_around_base()` |
| `cfg.env.debug_draw_height_points_around_feet` | `_draw_height_points_around_feet()` |
| `cfg.env.debug_draw_terrain_height_points` | `_draw_terrain_height_points()` |

Each helper uses `gymutil.WireframeSphereGeometry` and `gymutil.draw_lines` to render sampling points in the viewer.

[legged_gym/simulator/isaacgym_simulator.py:151-166]()

---

# Page: Genesis Simulator

# Genesis Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)

</details>



## Purpose and Scope

This page documents the Genesis simulator backend implementation in LeggedGym-Ex. Genesis is a modern, GPU-accelerated physics engine that supports advanced features including fluid/soft body simulation, built-in depth cameras, and efficient batch scene building. For information about the abstract simulator interface that all backends implement, see [Simulator Abstraction Layer](#2.1). For comparisons with other simulator backends, see [Isaac Gym Simulator](#3.1) and [Isaac Lab Simulator](#3.3).

---

## Overview

The Genesis simulator backend is implemented in the `GenesisSimulator` class, which provides a high-performance physics simulation environment with native GPU acceleration. Genesis requires Python 3.10+ and is selected via the `SIMULATOR` environment variable.

**Key Characteristics:**

| Feature | Implementation |
|---------|---------------|
| Python Version | 3.10+ |
| Scene Building | Batch creation with `scene.build(n_envs)` |
| Physics Solver | GPU-accelerated Newton constraint solver |
| Domain Randomization | Runtime modification via setter methods |
| Depth Cameras | Native support with `gs.sensors.DepthCamera` |
| Terrain Types | Plane, heightfield, trimesh (experimental) |
| State Access | Direct entity queries (`robot.get_pos()`, `robot.get_vel()`) |

**Sources:** [legged_gym/__init__.py:8-15](), [legged_gym/simulator/genesis_simulator.py:1-17]()

---

## Class Architecture

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        Simulator["Simulator (ABC)<br/>31 abstract methods<br/>190+ properties"]
        GenesisSimulator["GenesisSimulator<br/>legged_gym/simulator/genesis_simulator.py"]
        
        Simulator --> GenesisSimulator
    end
    
    subgraph "Genesis Engine Components"
        Scene["gs.Scene<br/>SimOptions, ViewerOptions<br/>RigidOptions, VisOptions"]
        Entity["gs.Entity (Robot)<br/>URDF morph<br/>scene.add_entity()"]
        Terrain["gs.Entity (Terrain)<br/>Plane / Heightfield<br/>Trimesh morphs"]
        Sensor["gs.sensors.DepthCamera<br/>Optional depth sensor"]
        
        GenesisSimulator --> Scene
        Scene --> Entity
        Scene --> Terrain
        Scene --> Sensor
    end
    
    subgraph "State Buffers"
        BaseState["Base State<br/>_base_pos, _base_quat<br/>_base_lin_vel, _base_ang_vel"]
        DOFState["DOF State<br/>_dof_pos, _dof_vel<br/>_torques"]
        ContactState["Contact State<br/>_link_contact_forces<br/>_feet_pos, _feet_vel"]
        TerrainState["Terrain State<br/>_measured_heights<br/>_height_samples"]
        
        GenesisSimulator --> BaseState
        GenesisSimulator --> DOFState
        GenesisSimulator --> ContactState
        GenesisSimulator --> TerrainState
    end
    
    style GenesisSimulator fill:#e1ffe1
    style Scene fill:#ffe1e1
    style Entity fill:#e1f5ff
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:14-17](), [legged_gym/simulator/genesis_simulator.py:242-270]()

---

## Initialization Flow

```mermaid
sequenceDiagram
    participant User
    participant Init as "__init__"
    participant ParseCfg as "_parse_cfg"
    participant CreateSim as "_create_sim"
    participant CreateEnvs as "_create_envs"
    participant InitBuffers as "_init_buffers"
    participant Scene as "gs.Scene"
    participant Robot as "gs.Entity (Robot)"
    
    User->>Init: GenesisSimulator(cfg, sim_params, device, headless)
    Init->>ParseCfg: Parse configuration
    ParseCfg-->>Init: control_dt, batch_dofs_links_info
    
    Init->>CreateSim: Create simulation
    CreateSim->>Scene: gs.Scene(sim_options, viewer_options, rigid_options, vis_options)
    CreateSim->>Scene: add_entity(terrain_morph)
    CreateSim-->>Init: _scene, _gs_terrain
    
    Init->>CreateEnvs: Create robot and environments
    CreateEnvs->>Scene: add_entity(URDF morph)
    CreateEnvs->>Scene: add_sensor(DepthCamera) [optional]
    CreateEnvs->>Scene: build(n_envs=num_envs)
    Note over Scene: Batch builds all environments
    CreateEnvs->>CreateEnvs: Extract link/DOF indices
    CreateEnvs->>CreateEnvs: _init_domain_params()
    CreateEnvs->>CreateEnvs: Apply initial domain randomization
    CreateEnvs-->>Init: _robot, _dof_indices, _feet_indices
    
    Init->>InitBuffers: Initialize state buffers
    InitBuffers->>InitBuffers: Allocate tensors for base, DOF, contact states
    InitBuffers->>InitBuffers: Set PD gains via robot.set_dofs_kp/kv()
    InitBuffers-->>Init: State tensors ready
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:15-17](), [legged_gym/simulator/genesis_simulator.py:233-241](), [legged_gym/simulator/genesis_simulator.py:242-308](), [legged_gym/simulator/genesis_simulator.py:309-421](), [legged_gym/simulator/genesis_simulator.py:422-512]()

---

## Scene Creation and Configuration

### Scene Options

Genesis uses four main configuration structures passed to `gs.Scene()`:

**SimOptions:**
- `dt`: Simulation timestep (default: 0.002s)
- `substeps`: Number of substeps per simulation step

**ViewerOptions:**
- `camera_pos`: Initial camera position (from config)
- `camera_lookat`: Initial camera target
- `camera_fov`: Field of view (40°)

**RigidOptions:**
- `constraint_solver`: Newton solver for rigid body dynamics
- `enable_collision`: Contact detection enabled
- `enable_joint_limit`: Joint limits enforced
- `enable_self_collision`: Controlled by `cfg.asset.self_collisions`
- `batch_dofs_info`: Enables per-environment DOF properties
- `batch_links_info`: Enables per-environment link properties

**VisOptions:**
- `rendered_envs_idx`: Environments to render (optimization)
- `shadow`: Shadow rendering (disabled by default)

**Sources:** [legged_gym/simulator/genesis_simulator.py:242-270]()

### Terrain Creation

```mermaid
graph LR
    MeshType{"mesh_type from config"}
    
    Plane["Plane<br/>URDF: urdf/plane/plane.urdf<br/>Fixed: True"]
    Heightfield["Heightfield<br/>gs.morphs.Terrain<br/>height_field: from Terrain class<br/>horizontal/vertical scale"]
    Trimesh["Trimesh (experimental)<br/>gs.morphs.Mesh<br/>STL export from Terrain<br/>convexify: False"]
    
    MeshType -->|"plane"| Plane
    MeshType -->|"heightfield"| Heightfield
    MeshType -->|"trimesh"| Trimesh
    
    Plane --> SetFriction["_gs_terrain.set_friction(static_friction)"]
    Heightfield --> SetFriction
    Trimesh --> SetFriction
    
    SetFriction --> BoundarySetup["Set _terrain_x_range, _terrain_y_range"]
```

**Terrain Boundary Configuration:**

| Mesh Type | X Range | Y Range | Notes |
|-----------|---------|---------|-------|
| plane | `[-plane_length/2+1, plane_length/2-1]` | Same as X | Square plane |
| heightfield/trimesh | `[-border_size+1, border_size+num_rows*terrain_length-1]` | `[-border_size+1, border_size+num_cols*terrain_width-1]` | 1.0m safety margin |

**Sources:** [legged_gym/simulator/genesis_simulator.py:273-308](), [legged_gym/simulator/genesis_simulator.py:791-827]()

---

## Robot Loading and Configuration

### URDF Loading

The robot is loaded as a single entity with batch instantiation:

```mermaid
graph TB
    AssetPath["Asset Path<br/>cfg.asset.file.format(LEGGED_GYM_ROOT_DIR)"]
    URDFMorph["gs.morphs.URDF<br/>file: asset path<br/>merge_fixed_links: True<br/>links_to_keep: cfg.asset.links_to_keep<br/>pos: init_state.pos<br/>quat: [1.0, 0.0, 0.0, 0.0] (wxyz)<br/>fixed: cfg.asset.fix_base_link"]
    
    AddEntity["scene.add_entity(URDF)"]
    Build["scene.build(n_envs=num_envs)"]
    
    AssetPath --> URDFMorph
    URDFMorph --> AddEntity
    AddEntity --> Build
    
    Build --> ExtractIndices["Extract indices:<br/>_dof_indices from joint names<br/>_feet_indices from foot_name<br/>_key_body_indices from key_bodies<br/>_base_link_index from robot.base_link_idx"]
```

**DOF Configuration:**
- DOF indices extracted from joint names: `[robot.get_joint(name).dof_start for name in cfg.asset.dof_names]`
- Position limits: `robot.get_dofs_limit(dof_indices)` with soft limit factor applied
- Torque limits: `robot.get_dofs_force_range(dof_indices)[1]`
- Velocity limits: Read from `cfg.asset.dof_vel_limits` (Genesis doesn't expose velocity limits via API)

**Sources:** [legged_gym/simulator/genesis_simulator.py:309-398]()

### PD Control Setup

Genesis allows direct setting of PD gains via the entity interface:

```python
# Gains extracted from config
self._p_gains = [stiffness[key] for key in cfg.control.stiffness]
self._d_gains = [damping[key] for key in cfg.control.damping]

# Set gains on robot (supports per-environment gains if batch_dofs_info=True)
self._robot.set_dofs_kp(self._p_gains, self._dof_indices)
self._robot.set_dofs_kv(self._d_gains, self._dof_indices)
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:494-509]()

---

## Simulation Step Cycle

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Step as "step(actions)"
    participant ComputeTorques as "_compute_torques"
    participant Scene as "scene.step()"
    participant PostPhysics as "post_physics_step()"
    participant Robot as "robot entity"
    
    Env->>Step: Actions from policy
    
    Note over Step: Store last velocities
    Step->>Step: _last_base_lin_vel = _base_lin_vel
    Step->>Step: _last_base_ang_vel = _base_ang_vel
    Step->>Step: _last_feet_vel = _feet_vel
    Step->>Step: _last_dof_vel = _dof_vel
    
    loop decimation times (e.g., 4x)
        Step->>ComputeTorques: Compute PD control
        ComputeTorques-->>Step: torques
        Step->>Robot: control_dofs_force(torques, dof_indices)
        Step->>Scene: step()
        Scene-->>Step: Physics step complete
        Step->>Robot: get_dofs_position(dof_indices)
        Step->>Robot: get_dofs_velocity(dof_indices)
    end
    
    Env->>PostPhysics: Update observations
    PostPhysics->>Robot: get_pos() -> _base_pos
    PostPhysics->>PostPhysics: _check_base_pos_out_of_bound()
    PostPhysics->>Robot: get_quat() -> _base_quat (wxyz to xyzw)
    PostPhysics->>Robot: get_vel() -> base_lin_vel_w
    PostPhysics->>Robot: get_ang() -> base_ang_vel_w
    PostPhysics->>PostPhysics: quat_rotate_inverse() -> body frame velocities
    PostPhysics->>Robot: get_links_net_contact_force() -> _link_contact_forces
    PostPhysics->>Robot: get_links_pos() -> _feet_pos, _key_body_pos
    PostPhysics->>Robot: get_links_vel() -> _feet_vel
    
    alt measure_heights enabled
        PostPhysics->>PostPhysics: _update_surrounding_heights()
        PostPhysics->>PostPhysics: _calc_terrain_info_around_feet()
    end
```

**Quaternion Convention:** Genesis uses `wxyz` format internally, but LeggedGym uses `xyzw`. Conversion happens at state access:
```python
self._base_quat[:,-1] = self._robot.get_quat()[:,0]   # w -> last element
self._base_quat[:,:3] = self._robot.get_quat()[:,1:4] # xyz -> first three
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:20-34](), [legged_gym/simulator/genesis_simulator.py:35-61](), [legged_gym/simulator/genesis_simulator.py:648-660]()

---

## State Management

### Direct Entity Queries

Unlike IsaacGym which uses tensor views of pre-allocated buffers, Genesis accesses state through entity methods:

| State | Genesis Method | Output Format |
|-------|---------------|---------------|
| Base position | `robot.get_pos()` | `(num_envs, 3)` world frame |
| Base quaternion | `robot.get_quat()` | `(num_envs, 4)` wxyz format |
| Base linear velocity | `robot.get_vel()` | `(num_envs, 3)` world frame |
| Base angular velocity | `robot.get_ang()` | `(num_envs, 3)` world frame |
| DOF positions | `robot.get_dofs_position(dof_indices)` | `(num_envs, num_dof)` |
| DOF velocities | `robot.get_dofs_velocity(dof_indices)` | `(num_envs, num_dof)` |
| Link positions | `robot.get_links_pos()` | `(num_envs, num_links, 3)` |
| Link velocities | `robot.get_links_vel()` | `(num_envs, num_links, 3)` |
| Contact forces | `robot.get_links_net_contact_force()` | `(num_envs, num_links, 3)` |

**Buffer Allocation:** State buffers are allocated in `_init_buffers()` and updated each step:

```python
self._base_pos = torch.zeros((num_envs, 3), device=device, dtype=torch.float)
self._base_quat = torch.zeros((num_envs, 4), device=device, dtype=torch.float)  # xyzw
self._base_quat_gs = torch.zeros((num_envs, 4), device=device, dtype=torch.float)  # wxyz
self._dof_pos = torch.zeros(num_envs, num_actions, device=device, dtype=torch.float)
self._dof_vel = torch.zeros(num_envs, num_actions, device=device, dtype=torch.float)
self._link_contact_forces = torch.zeros((num_envs, robot.n_links, 3), device=device, dtype=torch.float)
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:35-61](), [legged_gym/simulator/genesis_simulator.py:422-512]()

### Reset Operations

```mermaid
graph TB
    ResetIdx["reset_idx(env_ids)"]
    
    DomainRand["Domain Randomization<br/>if enabled in config:<br/>_randomize_friction()<br/>_randomize_base_mass()<br/>_randomize_com_displacement()<br/>_randomize_joint_armature()<br/>_randomize_joint_friction()<br/>_randomize_joint_damping()<br/>_randomize_pd_gain()"]
    
    ResetLast["Reset last state buffers<br/>_last_dof_vel[env_ids] = 0<br/>_last_feet_vel[env_ids] = 0<br/>_last_base_lin_vel[env_ids] = 0<br/>_last_base_ang_vel[env_ids] = 0"]
    
    ResetIdx --> DomainRand
    DomainRand --> ResetLast
    
    ResetDofs["reset_dofs(env_ids, dof_pos, dof_vel)<br/>robot.set_dofs_position()<br/>robot.zero_all_dofs_velocity()"]
    
    ResetRoot["reset_root_states(env_ids, base_pos,<br/>base_quat, base_lin_vel_w, base_ang_vel_w)<br/>robot.set_pos()<br/>robot.set_quat() [xyzw->wxyz conversion]<br/>robot.set_dofs_velocity() [for root DOFs]"]
```

**Key Detail:** Genesis resets DOF and root states through setter methods that take environment indices:
- `robot.set_dofs_position(position, dofs_idx_local, zero_velocity, envs_idx)`
- `robot.set_pos(pos, zero_velocity, envs_idx)`
- `robot.set_quat(quat, zero_velocity, envs_idx)`

**Sources:** [legged_gym/simulator/genesis_simulator.py:63-84](), [legged_gym/simulator/genesis_simulator.py:85-103](), [legged_gym/simulator/genesis_simulator.py:105-133]()

---

## Domain Randomization

Genesis supports runtime domain randomization through direct entity manipulation. The `batch_dofs_info` and `batch_links_info` flags enable per-environment parameter storage.

### Randomization Architecture

```mermaid
graph TB
    subgraph "Randomization Parameters (Stored in Buffers)"
        Friction["_friction_values<br/>(num_envs, 1)"]
        Mass["_added_base_mass<br/>(num_envs, 1)"]
        COM["_base_com_bias<br/>(num_envs, 3)"]
        Armature["_joint_armature<br/>(num_envs, 1)"]
        JointFric["_joint_friction<br/>(num_envs, 1)"]
        Damping["_joint_damping<br/>(num_envs, 1)"]
        PDScale["_kp_scale, _kd_scale<br/>(num_envs, num_dof)"]
    end
    
    subgraph "Randomization Methods"
        RandFric["_randomize_friction(env_ids)<br/>robot.set_friction_ratio()"]
        RandMass["_randomize_base_mass(env_ids)<br/>robot.set_mass_shift()"]
        RandCOM["_randomize_com_displacement(env_ids)<br/>robot.set_COM_shift()"]
        RandArm["_randomize_joint_armature(env_ids)<br/>robot.set_dofs_armature()"]
        RandJFric["_randomize_joint_friction(env_ids)<br/>robot.set_dofs_frictionloss()"]
        RandDamp["_randomize_joint_damping(env_ids)<br/>robot.set_dofs_damping()"]
        RandPD["_randomize_pd_gain(env_ids)<br/>Applied in _compute_torques()"]
    end
    
    Friction --> RandFric
    Mass --> RandMass
    COM --> RandCOM
    Armature --> RandArm
    JointFric --> RandJFric
    Damping --> RandDamp
    PDScale --> RandPD
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:662-681](), [legged_gym/simulator/genesis_simulator.py:683-758]()

### Randomization Methods Details

| Method | Range Config | Genesis API | Scope |
|--------|-------------|-------------|-------|
| Friction | `friction_range` | `robot.set_friction_ratio(ratios, link_indices, env_ids)` | All links, per-environment |
| Base Mass | `added_mass_range` | `robot.set_mass_shift(added_mass, link_idx, env_ids)` | Base link only |
| COM Displacement | `com_pos_x/y/z_range` | `robot.set_COM_shift(displacement, link_idx, env_ids)` | Base link only |
| Joint Armature | `joint_armature_range` | `robot.set_dofs_armature(armature, dof_indices, env_ids)` | All actuated DOFs |
| Joint Friction | `joint_friction_range` | `robot.set_dofs_frictionloss(friction, dof_indices, env_ids)` | All actuated DOFs |
| Joint Damping | `joint_damping_range` | `robot.set_dofs_damping(damping, dof_indices, env_ids)` | All actuated DOFs |
| PD Gains | `kp_range`, `kd_range` | Scaled in `_compute_torques()` | All actuated DOFs |

**Important:** Joint armature, friction, and damping require `batch_dofs_info=True` in `RigidOptions`. This is automatically set if any of these randomizations are enabled.

**Sources:** [legged_gym/simulator/genesis_simulator.py:233-241](), [legged_gym/simulator/genesis_simulator.py:683-758]()

---

## External Perturbations

Genesis provides two methods for applying external forces:

### Push Robots (Base Velocity Perturbation)

```python
def push_robots(self):
    max_push_vel_xy = self._cfg.domain_rand.max_push_vel_xy
    dofs_vel = self._robot.get_dofs_velocity()  # Includes 6-DOF base
    push_vel = torch_rand_float(-max_push_vel_xy, max_push_vel_xy, 
                                (self._num_envs, 2), self._device)
    self._rand_push_vels[:, :2] = push_vel
    dofs_vel[:, :2] += push_vel  # Add to base xy velocity
    self._robot.set_dofs_velocity(dofs_vel)
```

**Key Difference:** In Genesis, the base link has 6 DOFs (position + orientation velocities are part of the DOF state). Indices 0:2 correspond to base xy velocity.

**Sources:** [legged_gym/simulator/genesis_simulator.py:150-159]()

### Push Links (External Force Application)

```python
def push_links(self):
    max_force = self._cfg.domain_rand.max_push_force
    push_force = torch.rand((self._num_envs, self._robot.n_links, 3), 
                            device=self._device) * 2 * max_force - max_force
    all_link_idx = [link.idx - self._robot.link_start for link in self._robot.links]
    self._scene.sim.rigid_solver.apply_links_external_force(
        push_force, links_idx=all_link_idx
    )
```

**Note:** Genesis applies forces through the rigid solver's `apply_links_external_force()` method, which requires converting global link indices to relative indices within the robot entity.

**Sources:** [legged_gym/simulator/genesis_simulator.py:160-169]()

---

## Depth Camera Integration

Genesis provides native depth camera support through the sensor system.

### Camera Setup

```mermaid
graph LR
    Config["depth_camera_config<br/>resolution: [W, H]<br/>fov_horizontal: degrees<br/>pos: [x, y, z] offset<br/>euler: [r, p, y] offset<br/>near_plane, far_plane"]
    
    Pattern["gs.sensors.DepthCameraPattern<br/>res=resolution<br/>fov_horizontal=fov"]
    
    Sensor["gs.sensors.DepthCamera<br/>pattern=pattern<br/>entity_idx=robot.idx<br/>pos_offset=pos<br/>euler_offset=euler<br/>return_world_frame=False<br/>min_range=near_plane<br/>max_range=far_plane"]
    
    AddSensor["scene.add_sensor(DepthCamera)"]
    
    Config --> Pattern
    Pattern --> Sensor
    Sensor --> AddSensor
```

**Configuration Example:**
```python
depth_pattern = gs.sensors.DepthCameraPattern(
    res=(width, height),
    fov_horizontal=fov_degrees,
)
sensor_kwargs = dict(
    entity_idx=self._robot.idx,  # Attach to robot
    pos_offset=cfg.sensor.depth_camera_config.pos,  # Relative position
    euler_offset=cfg.sensor.depth_camera_config.euler,  # Relative orientation
    return_world_frame=False,  # Return depths in camera frame
    draw_debug=self._debug,
    min_range=cfg.sensor.depth_camera_config.near_plane,
    max_range=cfg.sensor.depth_camera_config.far_plane,
)
self.depth_camera = self._scene.add_sensor(gs.sensors.DepthCamera(pattern=depth_pattern, **sensor_kwargs))
```

**Sources:** [legged_gym/simulator/genesis_simulator.py:829-845]()

### Depth Image Update

```python
def update_sensors(self):
    if self._cfg.sensor.add_depth:
        return self._update_depth_images()

def _update_depth_images(self):
    self.depth_images[:] = self.depth_camera.read_image()[:]
    near_clip = self._cfg.sensor.depth_camera_config.near_clip
    far_clip = self._cfg.sensor.depth_camera_config.far_clip
    # Clip to range
    self.depth_images = torch.clip(self.depth_images, near_clip, far_clip)
    # Normalize to [-0.5, 0.5]
    self.depth_images = (self.depth_images - near_clip) / (far_clip - near_clip) - 0.5
```

**Output:** Depth images tensor with shape `(num_envs, num_history, H, W)`. Normalized values represent distance from near to far clip planes.

**Sources:** [legged_gym/simulator/genesis_simulator.py:135-139](), [legged_gym/simulator/genesis_simulator.py:759-768]()

---

## Terrain Height Sampling

Genesis uses pre-computed height samples for efficient terrain height queries.

### Height Sample Storage

```python
# For heightfield terrain
self._height_samples = torch.tensor(self._terrain.heightsamples).view(
    self._terrain.tot_rows, self._terrain.tot_cols).to(self._device)
```

The height samples are stored as a 2D tensor indexed by discretized world coordinates.

### Height Query Process

```mermaid
graph TB
    BasePos["Base position in world frame"]
    HeightPoints["Height query points<br/>relative to base<br/>from config: measured_points_x/y"]
    
    Transform["Transform to world frame<br/>quat_apply_yaw(base_quat, height_points)<br/>+ base_pos"]
    
    Discretize["Discretize coordinates<br/>points += border_size<br/>points /= horizontal_scale<br/>Convert to long indices"]
    
    Sample["Sample height_samples[px, py]<br/>Take minimum of 3 neighbors<br/>Scale by vertical_scale"]
    
    BasePos --> Transform
    HeightPoints --> Transform
    Transform --> Discretize
    Discretize --> Sample
```

**Neighbor Sampling:** Heights are sampled at `[px, py]`, `[px+1, py]`, and `[px, py+1]`, then the minimum is taken to be conservative.

**Sources:** [legged_gym/simulator/genesis_simulator.py:570-596](), [legged_gym/simulator/genesis_simulator.py:803-804]()

---

## Key Implementation Differences

### Compared to IsaacGym

| Aspect | IsaacGym | Genesis |
|--------|----------|---------|
| Environment Creation | Per-environment loop with `create_env()` | Batch build with `scene.build(n_envs)` |
| State Access | Tensor views of pre-allocated buffers | Direct entity queries per step |
| Domain Randomization | At creation time (rigid props) | Runtime via setter methods |
| Quaternion Format | xyzw | wxyz (requires conversion) |
| Base DOF | Separate root state tensor | Part of DOF state (first 6 DOFs) |
| Depth Cameras | WarpCam (external) | Native `gs.sensors.DepthCamera` |
| PD Control | Manual torque computation | Settable via `set_dofs_kp/kv()` |

**Sources:** [legged_gym/simulator/genesis_simulator.py:309-333](), [legged_gym/simulator/isaacgym_simulator.py:250-364]()

### Compared to IsaacLab

| Aspect | IsaacLab | Genesis |
|--------|----------|---------|
| Environment Creation | Clone-based with `Cloner` | Batch build |
| State Access | Articulation data properties | Entity query methods |
| Domain Randomization | Runtime via PhysX views | Runtime via entity setters |
| Contact Sensors | `ContactSensor` class | `get_links_net_contact_force()` |
| Actuator Models | `ActuatorCfg` with multiple types | Direct PD gains |

**Sources:** [legged_gym/simulator/genesis_simulator.py:309-421](), [legged_gym/simulator/isaaclab_simulator.py:247-467]()

---

## Batch DOF/Link Information

Genesis provides a performance optimization through `batch_dofs_info` and `batch_links_info` flags:

```python
rigid_options=gs.options.RigidOptions(
    # ... other options ...
    batch_dofs_info=self._batch_dofs_links_info,
    batch_links_info=self._batch_dofs_links_info,
)
```

**When to Enable:**
- Set to `True` if any joint-level or link-level domain randomization is enabled
- Automatically determined: `self._batch_dofs_links_info = cfg.domain_rand.randomize_joint_armature or cfg.domain_rand.randomize_joint_friction or cfg.domain_rand.randomize_joint_damping`

**Effect:**
- Enables per-environment storage of DOF and link properties
- Required for methods like `set_dofs_armature()`, `set_dofs_frictionloss()`, etc.
- Slight memory overhead but necessary for heterogeneous environments

**Sources:** [legged_gym/simulator/genesis_simulator.py:233-241](), [legged_gym/simulator/genesis_simulator.py:258-268]()

---

## Debug Visualization

Genesis provides debug visualization through the scene's drawing methods:

```python
def draw_debug_vis(self, ref_key_body_pos=None):
    self._scene.clear_debug_objects()
    if self._cfg.env.debug_draw_key_body_points:
        self._draw_key_body_points(ref_key_body_pos)

def _draw_key_body_points(self, ref_key_body_pos=None):
    if ref_key_body_pos is not None:
        self._scene.draw_debug_spheres(
            ref_key_body_pos.view(-1, 3), 
            radius=0.03, 
            color=(1, 0, 0, 1)
        )
```

**Supported Primitives:**
- `scene.draw_debug_spheres()`: Point markers
- `scene.clear_debug_objects()`: Clear previous frame's debug objects

**Note:** Debug visualization is only available when running with viewer enabled (`headless=False`).

**Sources:** [legged_gym/simulator/genesis_simulator.py:171-227](), [legged_gym/simulator/genesis_simulator.py:783-789]()

---

## Viewer Camera Control

```python
def set_viewer_camera(self, eye: np.ndarray, target: np.ndarray):
    self._scene.viewer.set_camera_pose(pos=eye, lookat=target)
```

The viewer camera can be dynamically positioned using world coordinates for both camera position and look-at target.

**Sources:** [legged_gym/simulator/genesis_simulator.py:229-230]()

---

## Summary

Genesis provides a modern, GPU-accelerated simulation backend with several advantages:

**Strengths:**
- Batch scene building is efficient for large-scale parallel training
- Native depth camera support without external dependencies
- Runtime domain randomization with clean API
- GPU-accelerated physics with Newton constraint solver
- Built-in sensor system

**Considerations:**
- Requires Python 3.10+
- Trimesh terrain support is experimental
- State access through queries (not pre-allocated tensor views)
- Quaternion format requires conversion (wxyz ↔ xyzw)

The Genesis backend is recommended for users who want modern Python support, built-in depth cameras, and efficient batch environment creation without sacrificing training performance.

**Sources:** [legged_gym/simulator/genesis_simulator.py:1-856]()

---

# Page: Isaac Lab Simulator

# Isaac Lab Simulator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)
- [pyproject.toml](pyproject.toml)
- [resources/robots/g1_description/g1_lab_cfg.py](resources/robots/g1_description/g1_lab_cfg.py)

</details>



This page documents the Isaac Lab simulator backend implementation, which provides a modern, feature-rich physics simulation environment for training legged robot locomotion policies. Isaac Lab offers realistic rendering, runtime domain randomization, and modern sensor APIs built on NVIDIA Isaac Sim 5.1.0.

For information about the abstract simulator interface that all backends implement, see [Simulator Abstraction Layer](#2.1). For comparisons with IsaacGym and Genesis backends, see [Simulator Backends](#3).

---

## Overview

The Isaac Lab backend (`IsaacLabSimulator`) is one of three interchangeable physics simulators in LeggedGym-Ex. It is distinguished by:

- **Clone-based parallelization**: Single robot definition instantiated across environments
- **Runtime domain randomization**: Physical parameters can be modified during training
- **Modern APIs**: `Articulation`, `ContactSensor`, and visualization markers from Isaac Lab
- **Realistic rendering**: Advanced graphics capabilities for visualization and camera sensors
- **Python 3.10+ requirement**: Uses modern Isaac Sim infrastructure

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:1-1531](), [legged_gym/__init__.py:8-36]()

---

## Installation and Requirements

### Dependencies

```toml
isaaclab = [
    "isaaclab==2.3.2.post1",
    "isaacsim==5.1.0.0"
]
```

The Isaac Lab backend requires:
- **Python 3.10 or higher** (enforced by version check)
- Isaac Lab 2.3.2.post1
- Isaac Sim 5.1.0.0
- NVIDIA GPU with appropriate drivers

### Environment Setup

Set the simulator type before importing:

```bash
export SIMULATOR=isaaclab
```

The initialization logic checks Python version and environment variable:

```python
if sys.version_info[1] >= 10:
    simulator_type = os.getenv("SIMULATOR")
    if simulator_type == "isaaclab":
        SIMULATOR = "isaaclab"
```

**Sources:** [pyproject.toml:38-41](), [legged_gym/__init__.py:8-16]()

---

## Architecture Components

The Isaac Lab backend integrates several key components from the Isaac Lab framework:

```mermaid
graph TB
    subgraph "Initialization Layer"
        AppLauncher["AppLauncher<br/>headless: bool<br/>device: str"]
        SimContext["SimulationContext<br/>PhysX config<br/>dt, render_interval"]
    end
    
    subgraph "Environment Creation"
        Cloner["Cloner<br/>Clone environments<br/>from source prim"]
        UrdfCfg["UrdfFileCfg<br/>Asset loading<br/>Joint/rigid props"]
    end
    
    subgraph "Runtime Components"
        Articulation["Articulation<br/>Robot state access<br/>Joint control<br/>Root state management"]
        ContactSensor["ContactSensor<br/>Force measurements<br/>Contact detection<br/>Update period"]
        VisMarkers["VisualizationMarkers<br/>Debug spheres<br/>Key body points"]
    end
    
    subgraph "State Buffers"
        BaseState["_base_pos, _base_quat<br/>_base_lin_vel, _base_ang_vel<br/>From Articulation.data"]
        JointState["_dof_pos, _dof_vel<br/>From robot.data.joint_*"]
        ContactState["_link_contact_forces<br/>From contact_sensors.data"]
    end
    
    AppLauncher --> SimContext
    SimContext --> Cloner
    Cloner --> UrdfCfg
    UrdfCfg --> Articulation
    Articulation --> ContactSensor
    
    Articulation --> BaseState
    Articulation --> JointState
    ContactSensor --> ContactState
    
    Articulation -.uses.-> VisMarkers
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:186-227](), [legged_gym/simulator/isaaclab_simulator.py:247-337]()

---

## Initialization Workflow

The initialization follows a two-stage process:

### Stage 1: Simulation Creation

The `_create_sim()` method sets up the Isaac Lab simulation context:

```mermaid
sequenceDiagram
    participant Init as __init__
    participant CreateSim as _create_sim
    participant AppL as AppLauncher
    participant SimCtx as SimulationContext
    participant Terrain as Terrain System
    
    Init->>CreateSim: Initialize simulator
    CreateSim->>AppL: Create(headless, device)
    AppL->>SimCtx: PhysxCfg setup
    Note over SimCtx: solver_type<br/>num_iterations<br/>bounce_threshold<br/>max_contact_pairs
    CreateSim->>SimCtx: SimulationCfg(dt, physx)
    CreateSim->>Terrain: Create terrain (plane/trimesh)
    CreateSim->>CreateSim: Build lights (if not headless)
    CreateSim->>CreateSim: Set terrain boundaries
```

**Key configuration mappings:**

| Parameter | Isaac Lab API | Source |
|-----------|---------------|--------|
| Solver type | `PhysxCfg.solver_type` | `sim_params["physx"]["solver_type"]` |
| Position iterations | `max_position_iteration_count` | `sim_params["physx"]["num_position_iterations"]` |
| Velocity iterations | `max_velocity_iteration_count` | `sim_params["physx"]["num_velocity_iterations"]` |
| Contact pairs | `gpu_max_rigid_contact_count` | `sim_params["physx"]["max_gpu_contact_pairs"]` |
| Timestep | `SimulationCfg.dt` | `sim_params["dt"]` |

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:186-246]()

### Stage 2: Environment Creation

The `_create_envs()` method uses a clone-based approach:

```mermaid
graph LR
    subgraph "Source Environment"
        Env0["/World/envs/env_0"]
        UrdfSpawn["URDF Spawn Config<br/>ArticulationCfg<br/>InitialStateCfg"]
        Robot0["{robot_name} prim"]
    end
    
    subgraph "Cloning Process"
        Cloner["Cloner.clone()<br/>replicate_physics=True<br/>enable_env_ids=True"]
        Paths["generate_paths()<br/>/World/envs/env_*"]
    end
    
    subgraph "Articulation Setup"
        ArtCfg["ArticulationCfg<br/>prim_path regex<br/>actuators config<br/>soft_joint_limit"]
        ArtObj["Articulation(cfg)<br/>Access state via .data"]
    end
    
    subgraph "Contact Sensors"
        CSCfg["ContactSensorCfg<br/>prim_path regex<br/>update_period<br/>history_length"]
        CSObj["ContactSensor(cfg)<br/>Force measurements"]
    end
    
    Env0 --> Cloner
    Paths --> Cloner
    Cloner --> |num_envs copies| ArtCfg
    ArtCfg --> ArtObj
    CSCfg --> CSObj
```

The clone-based approach creates a single source environment (`env_0`), then replicates it across all parallel environments:

1. **Define source prim** at `/World/envs/env_0`
2. **Generate paths** for all environments: `/World/envs/env_*`
3. **Create first robot** with full URDF configuration
4. **Clone environments** with `replicate_physics=True`
5. **Setup Articulation** with regex prim path `/World/envs/env_.*/{robot_name}`
6. **Add ContactSensor** tracking all robot links

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:247-368]()

---

## State Access Pattern

Unlike IsaacGym which uses wrapped GPU tensors, Isaac Lab accesses robot states through the `Articulation` object's data interface:

### Root State Access

```python
# Articulation.data provides root link states
self._base_pos[:] = self._robot.data.root_link_pos_w[:]
# Quaternion conversion: wxyz (Isaac Lab) -> xyzw (internal)
self._base_quat[:, -1] = self._robot.data.root_link_quat_w[:, 0]
self._base_quat[:, :3] = self._robot.data.root_link_quat_w[:, 1:]
# Body-frame velocities
self._base_lin_vel[:] = quat_rotate_inverse(
    self._base_quat, self._robot.data.root_link_lin_vel_w
)[:]
```

### Joint State Access

```python
# Joint positions and velocities directly from Articulation
self._dof_pos = self._robot.data.joint_pos[:, self._dof_indices]
self._dof_vel = self._robot.data.joint_vel[:, self._dof_indices]
# Joint accelerations (for V-mode control)
self._dof_acc = self._robot.data.joint_acc[:, self._dof_indices]
```

### Link and Contact States

```python
# Link positions and velocities (body_link_* indexed by link)
self._feet_pos[:] = self._robot.data.body_link_pos_w[:, self._feet_indices, :]
self._feet_vel[:] = self._robot.data.body_link_vel_w[:, self._feet_indices, :3]
# Contact forces from separate ContactSensor
self._link_contact_states = 1. * (torch.norm(
    self._contact_sensors.data.net_forces_w[:, self._contact_state_link_indices, :], 
    dim=-1) > 1.
)
```

**Key difference**: Isaac Lab doesn't require explicit tensor wrapping or refresh calls. The `Articulation.data` and `ContactSensor.data` objects are updated automatically after `sim.step()`.

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:43-65](), [legged_gym/simulator/isaaclab_simulator.py:469-511]()

---

## Runtime Domain Randomization

Isaac Lab supports **runtime domain randomization**, where physical properties can be modified during training without recreating environments:

### Supported Randomization Types

| Property | API Method | Range Parameter |
|----------|------------|-----------------|
| Friction | `root_physx_view.set_material_properties()` | `friction_range` |
| Base mass | `root_physx_view.set_masses()` | `added_mass_range` |
| COM displacement | `root_physx_view.set_coms()` | `com_pos_*_range` |
| Joint armature | `root_physx_view.set_dof_armatures()` | `joint_armature_range` |
| Joint friction | `root_physx_view.set_dof_friction_coefficients()` | `joint_friction_range` |
| Joint damping | `root_physx_view.set_dof_dampings()` | `joint_damping_range` |
| PD gains | `_kp_scale`, `_kd_scale` buffers | `kp_range`, `kd_range` |

### Runtime Modification Process

```mermaid
sequenceDiagram
    participant Env as LeggedRobot
    participant Sim as IsaacLabSimulator
    participant PhysX as root_physx_view
    participant Robot as Articulation
    
    Env->>Sim: reset_idx(env_ids)
    
    alt randomize_friction
        Sim->>Sim: Generate random friction ratios
        Sim->>PhysX: set_material_properties(ratios, env_ids)
        Note over PhysX: Updates at runtime
    end
    
    alt randomize_base_mass
        Sim->>Sim: Generate added mass
        Sim->>PhysX: set_masses(mass, link_idx, env_ids)
    end
    
    alt randomize_com_displacement
        Sim->>Sim: Generate COM shift
        Sim->>PhysX: set_coms(com_shift, link_idx, env_ids)
    end
    
    Sim->>Robot: robot.reset(env_ids)
    Note over Robot: Apply new properties
```

**Implementation example** (friction randomization):

```python
def _randomize_friction(self, env_ids):
    min_friction, max_friction = self._cfg.domain_rand.friction_range
    # Generate ratios for each environment and link
    ratios = torch.rand((len(env_ids), self._robot.num_bodies)) \
        * (max_friction - min_friction) + min_friction
    self._friction_values[env_ids] = ratios[:, 0].unsqueeze(1)
    # Apply to all links at runtime
    self._robot.root_physx_view.set_material_properties(
        ratios, 
        torch.arange(0, self._robot.num_bodies), 
        env_ids
    )
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:67-83](), [legged_gym/simulator/isaaclab_simulator.py:751-903]()

---

## Actuator Configuration System

Isaac Lab uses a declarative actuator configuration system with robot-specific parameters:

### Actuator Configuration Structure

```python
# Example: GO2 Actuator Config
from isaaclab.actuators import DCMotorCfg

GO2_ACTUATOR_CFG = {
    "hip": DCMotorCfg(
        joint_names_expr=[".*_hip_.*"],
        effort_limit=23.5,
        saturation_effort=23.5,
        velocity_limit=30.0,
        stiffness=0.0,  # Applied separately in _compute_torques
        damping=0.0,
        armature=0.01,
    ),
    "thigh": DCMotorCfg(...),
    "calf": DCMotorCfg(...),
}
```

### Robot-Specific Configurations

The simulator loads actuator configs based on robot name:

```python
if self._cfg.asset.name == "go2":
    from resources.robots.go2.go2_lab_cfg import GO2_ACTUATOR_CFG
    actuator_cfg = GO2_ACTUATOR_CFG
elif self._cfg.asset.name == "g1":
    from resources.robots.g1_description.g1_lab_cfg import (
        G1_12DOF_ACTUATOR_CFG, G1_29DOF_ACTUATOR_CFG
    )
    if len(self._cfg.asset.dof_names) == 12:
        actuator_cfg = G1_12DOF_ACTUATOR_CFG
    elif len(self._cfg.asset.dof_names) == 29:
        actuator_cfg = G1_29DOF_ACTUATOR_CFG
```

### G1 Humanoid Example

Isaac Lab supports Unitree G1 in both 12-DOF (legs only) and 29-DOF (full-body) configurations:

| Motor Type | Joints | Effort Limit | Velocity Limit |
|------------|--------|--------------|----------------|
| N7520-14.3 | hip_pitch, hip_yaw, waist_yaw | 88.0 Nm | 32.0 rad/s |
| N7520-22.5 | hip_roll, knee | 139.0 Nm | 20.0 rad/s |
| N5020-16 | shoulder, elbow, ankle, wrist_roll | 25.0 Nm | 37.0 rad/s |
| W4010-25 | wrist_pitch, wrist_yaw | 5.0 Nm | 22.0 rad/s |

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:296-318](), [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

---

## Control and Torque Computation

### PD Control Implementation

Isaac Lab applies PD control in `_compute_torques()` rather than through the actuator config:

```python
def _compute_torques(self, actions):
    actions_scaled = actions * self._cfg.control.action_scale
    
    if control_type == "P":
        torques = self._kp_scale * self._p_gains * \
            (actions_scaled + self._robot.data.default_joint_pos[:, self._dof_indices] \
                - self._robot.data.joint_pos[:, self._dof_indices]) \
                - self._kd_scale * self._d_gains * self._robot.data.joint_vel[:, self._dof_indices]
    
    elif control_type == "V":
        torques = self._kp_scale * self._p_gains * \
            (actions_scaled - self._robot.data.joint_vel[:, self._dof_indices]) - \
                self._kd_scale * self._d_gains * self._robot.data.joint_acc[:, self._dof_indices]
    
    elif control_type == "T":
        torques = actions_scaled
    
    self._robot.set_joint_effort_target(
        torch.clip(torques, -self.torque_limits, self.torque_limits),
        self._dof_indices
    )
```

### Simulation Step Loop

```mermaid
graph LR
    Actions["Actions<br/>from policy"] --> Loop["Control Loop<br/>(decimation steps)"]
    Loop --> Compute["_compute_torques()<br/>PD controller"]
    Compute --> Write["robot.write_data_to_sim()"]
    Write --> Step["sim.step(render=False)"]
    Step --> Update["robot.update(dt)<br/>contact_sensors.update(dt)"]
    Update --> |"Repeat decimation times"| Loop
    Loop --> Render["sim.render()<br/>(if not headless)"]
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:29-42](), [legged_gym/simulator/isaaclab_simulator.py:667-699]()

---

## Terrain Support

Isaac Lab supports two terrain types with different creation methods:

### Plane Terrain

```python
# Simple ground plane
self._create_ground_plane()
# Terrain boundaries for plane
self._terrain_x_range[0] = -self._cfg.terrain.plane_length/2 + 1
self._terrain_x_range[1] = self._cfg.terrain.plane_length/2 - 1
```

### Trimesh Terrain

```python
# Generate terrain with Terrain class
self._terrain = Terrain(self._cfg.terrain)
self._create_trimesh()

# Terrain boundaries with border
self._terrain_x_range[0] = -self._cfg.terrain.border_size + 1.0
self._terrain_x_range[1] = self._cfg.terrain.border_size + \
    self._cfg.terrain.num_rows * self._cfg.terrain.terrain_length - 1.0
```

**Note**: Heightfield terrain is not yet implemented for Isaac Lab (raises `NotImplementedError`).

### Environment Origins

For trimesh terrain, robots are placed at curriculum-based terrain levels:

```python
self._terrain_levels = torch.randint(
    0, max_init_level+1, (self._num_envs,), device=self._device
)
self._terrain_types = torch.div(
    torch.arange(self._num_envs, device=self._device), 
    (self._num_envs/self._cfg.terrain.num_cols), 
    rounding_mode='floor'
).to(torch.long)
self._env_origins[:] = self._terrain_origins[
    self._terrain_levels, self._terrain_types
]
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:214-245](), [legged_gym/simulator/isaaclab_simulator.py:543-585]()

---

## External Perturbations

Isaac Lab provides two perturbation mechanisms:

### Push Robots (Velocity Disturbances)

```python
def push_robots(self):
    # Generate random xy velocities
    push_vel = torch_rand_float(
        -max_push_vel_xy, max_push_vel_xy, 
        (self._num_envs, 2), device=self._device
    )
    # Add to current root velocity
    cur_root_vel = self._robot.data.root_link_vel_w[:, :3]
    cur_root_vel[:, :2] += push_vel
    # Apply combined velocity
    root_vel = torch.cat([cur_root_vel, self._robot.data.root_link_vel_w[:, 3:6]], dim=-1)
    self._robot.write_root_link_velocity_to_sim(root_vel)
```

### Push Links (External Forces)

```python
def push_links(self):
    # Random forces on all links
    push_force = torch.rand((self._num_envs, self._num_bodies, 3), 
                            device=self._device) * 2 * max_force - max_force
    # Apply via wrench composer
    self._robot.instantaneous_wrench_composer.set_forces_and_torques(
        push_force, 
        torch.zeros_like(push_force),  # zero torque
        is_global=True
    )
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:147-167]()

---

## Debug Visualization

Isaac Lab provides a modern visualization system for debugging:

### Visualization Markers

```python
from isaaclab.markers import VisualizationMarkers, VisualizationMarkersCfg
import isaaclab.sim as sim_utils

self._key_point_visualizer = VisualizationMarkers(
    VisualizationMarkersCfg(
        prim_path="/Visuals/Markers",
        markers={
            "sphere": sim_utils.SphereCfg(
                radius=0.03,
                visual_material=sim_utils.PreviewSurfaceCfg(
                    diffuse_color=(0.0, 1.0, 0.0)
                ),
            )
        }
    )
)
```

### Camera Control

```python
def set_viewer_camera(self, eye: np.ndarray, target: np.ndarray):
    self._sim.set_camera_view(eye=eye, target=target)
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:433-445](), [legged_gym/simulator/isaaclab_simulator.py:175-177]()

---

## Key Differences from Other Backends

### Comparison Table

| Feature | Isaac Lab | IsaacGym | Genesis |
|---------|-----------|----------|---------|
| **Environment creation** | Clone-based (single source) | Per-environment loop | Batch scene build |
| **State access** | `Articulation.data` properties | Wrapped GPU tensors | Entity getter methods |
| **Domain randomization** | Runtime modification | Creation-time only | Runtime via batch APIs |
| **Contact sensors** | Separate `ContactSensor` object | Net contact force tensor | Built-in link forces |
| **Quaternion format** | wxyz → xyzw conversion | xyzw native | wxyz → xyzw conversion |
| **Python version** | 3.10+ required | 3.6-3.8 | 3.10+ required |
| **Rendering quality** | High (Isaac Sim) | Basic | Good (GPU-accelerated) |
| **Training speed** | Slower | Fastest | Fast |

### State Management Pattern

```mermaid
graph TB
    subgraph "Isaac Lab"
        IL_Art["Articulation object"] --> IL_Data["data properties<br/>(auto-updated)"]
        IL_Data --> IL_Read["Direct read<br/>self._robot.data.joint_pos"]
    end
    
    subgraph "IsaacGym"
        IG_Tensor["Wrapped GPU tensor"] --> IG_Refresh["gym.refresh_*_tensor()"]
        IG_Refresh --> IG_Read["Read from tensor<br/>self._dof_pos"]
    end
    
    subgraph "Genesis"
        Gen_Entity["Entity object"] --> Gen_Get["get_dofs_position()"]
        Gen_Get --> Gen_Read["Returns new tensor<br/>copy to buffer"]
    end
```

### When to Use Isaac Lab

**Advantages:**
- Advanced rendering and visualization needs
- Runtime domain randomization required
- Modern sensor API integration (cameras, depth)
- Production deployment with Isaac Sim ecosystem

**Disadvantages:**
- Slower training compared to IsaacGym
- Higher memory usage
- More complex setup requirements
- Requires newer Python and CUDA versions

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:17-23](), [legged_gym/simulator/isaacgym_simulator.py:17-29](), [legged_gym/simulator/genesis_simulator.py:14-17]()

---

## Complete Initialization Flow

```mermaid
sequenceDiagram
    participant Env as LeggedRobot
    participant Sim as IsaacLabSimulator
    participant App as AppLauncher
    participant SimC as SimulationContext
    participant Clone as Cloner
    participant Art as Articulation
    participant CS as ContactSensor
    
    Env->>Sim: __init__(cfg, sim_params, device, headless)
    Sim->>Sim: _parse_cfg()
    Sim->>Sim: _create_sim()
    Sim->>App: AppLauncher(headless, device)
    App->>SimC: SimulationContext(dt, physx_cfg)
    Sim->>Sim: Create terrain (plane/trimesh)
    Sim->>Sim: Build lights
    
    Sim->>Sim: _create_envs()
    Sim->>Clone: Cloner(stage)
    Sim->>Clone: generate_paths("/World/envs/env", num_envs)
    Sim->>Clone: Define source env_0 prim
    Sim->>Art: ArticulationCfg(urdf, actuators, init_state)
    Sim->>Art: Articulation(cfg)
    Sim->>Clone: clone(source, paths, replicate_physics=True)
    Sim->>CS: ContactSensorCfg(prim_path regex, update_period)
    Sim->>CS: ContactSensor(cfg)
    Sim->>SimC: sim.reset()
    
    Sim->>Sim: _init_buffers()
    Sim->>Sim: _init_domain_params()
    Sim->>Sim: Apply initial randomizations
    
    Sim-->>Env: Simulator ready
```

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:24-27](), [legged_gym/simulator/isaaclab_simulator.py:186-468]()

---

# Page: Environments

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



This page documents the robot-specific environment implementations in the `legged_gym/envs/` directory. Each environment combines a robot platform (GO2, TRON1, G1) with an RL method variant, registered in the task registry for instantiation during training or inference.

**Organization:**
- Base class `LeggedRobot` ([legged_gym/envs/base/legged_robot.py:16]()) provides core RL loop functionality
- Robot-specific environments in `legged_gym/envs/<robot>/` subdirectories override observation dimensions, reward functions, and reset logic
- Intermediate classes (`LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ`) add method-specific buffers and training hooks
- Configuration classes follow `<Robot>Cfg` / `<Robot>CfgPPO` naming convention
- Task registry maps string identifiers (e.g., `"go2_wtw"`) to (EnvClass, Cfg, CfgPPO) tuples

**Key sections on this page:**
- Environment class hierarchy and inheritance relationships
- Task registry entries and their mappings
- Summary tables of all registered environments by robot platform
- Configuration structure overview

For implementation details, see child pages: [Base Environment](#4.1), [Go2 Environments](#4.2), [TRON1 Environments](#4.3), [G1 Humanoid](#4.4).

---

## Environment Class Hierarchy

All environments inherit from `LeggedRobot` ([legged_gym/envs/base/legged_robot.py:16]()), which provides:
- `step()` method orchestrating action execution and observation computation
- `reset_idx()` for per-environment resets with curriculum updates
- `compute_reward()` aggregating weighted reward components
- `compute_observations()` constructing observation tensors with noise injection
- `check_termination()` evaluating fail conditions and timeouts

Intermediate classes extend `LeggedRobot` to add method-specific functionality:
- **LeggedRobotTS**: Adds `obs_history`, `critic_obs_buf` for teacher-student training
- **LeggedRobotEE**: Adds `estimator_obs_history`, `estimator_labels_buf` for concurrent estimator training
- **LeggedRobotWaQ**: Adds `next_state_buf`, `explicit_labels_buf` for DreamWaQ terrain imagination
- **LeggedRobotNav**: Adds depth camera integration via `self.depth_buffer`

**Class Inheritance Structure**

```mermaid
graph TD
    BaseTask["BaseTask"]
    LeggedRobot["LeggedRobot<br/>legged_gym/envs/base/legged_robot.py"]
    
    BaseTask --> LeggedRobot

    LeggedRobot --> GO2["GO2<br/>go2/go2.py<br/>12 DOF quadruped"]
    LeggedRobot --> GO2WTW["GO2WTW<br/>go2/go2_wtw/go2_wtw.py<br/>+ periodic gait rewards"]
    LeggedRobot --> Go2TS["Go2TS<br/>go2/go2_ts/go2_ts.py<br/>+ teacher-student buffers"]
    LeggedRobot --> Go2EE["Go2EE<br/>go2/go2_ee/go2_ee.py<br/>+ estimator network"]
    LeggedRobot --> Go2CTS["Go2CTS<br/>go2/go2_cts/go2_cts.py<br/>+ concurrent T-S roles"]
    LeggedRobot --> Go2Dreamwaq["Go2Dreamwaq<br/>go2/go2_dreamwaq/go2_dreamwaq.py<br/>+ VAE imagination"]
    LeggedRobot --> Go2CaT["Go2CaT<br/>go2/go2_cat/go2_cat.py<br/>+ constraint manager"]
    
    LeggedRobot --> GO2Nav["GO2Nav<br/>go2/go2_nav/go2_nav.py<br/>+ depth buffer"]
    GO2Nav --> Go2TSDepth["Go2TSDepth<br/>go2/go2_ts_depth/go2_ts_depth.py"]
    
    LeggedRobot --> G1Robot["G1Robot<br/>g1/g1.py<br/>humanoid variants"]
    
    LeggedRobot --> TRON1PF["TRON1PF<br/>tron1_pf/tron1_pf.py<br/>6 DOF biped"]
    TRON1PF --> TRON1PF_EE["TRON1PF_EE<br/>tron1_pf/tron1_pf_ee/tron1_pf_ee.py"]
    
    LeggedRobot --> TRON1SF["TRON1SF<br/>tron1_sf/tron1_sf.py<br/>8 DOF biped"]
    
    LeggedRobot --> BipedalWalker["BipedalWalker<br/>bipedal_walker/bipedal_walker.py"]
```

Sources: [legged_gym/envs/base/legged_robot.py:16-625](), [legged_gym/envs/__init__.py:1-97]()

---

## Task Registry Entries

The task registry ([legged_gym/utils/task_registry.py]()) maps string task names to (EnvClass, EnvCfg, PPOCfg) tuples. Registration occurs in [legged_gym/envs/__init__.py:83-96]() via:

```python
task_registry.register(name, EnvClass, EnvCfg(), EnvCfgPPO())
```

**Registration Pattern**

Each registration call associates:
1. **Task name** (string): CLI argument for train/play scripts (e.g., `--task go2_ee`)
2. **Environment class**: Python class inheriting from `LeggedRobot`
3. **Environment config**: Instance of `<Robot>Cfg` with physics/reward parameters
4. **PPO config**: Instance of `<Robot>CfgPPO` with hyperparameters and runner settings

**Active Registrations**

```mermaid
graph TB
    subgraph Registry["task_registry.task_classes"]
        g1_name["g1"]
        go2_name["go2"]
        go2_wtw_name["go2_wtw"]
        go2_ts_name["go2_ts"]
        go2_ee_name["go2_ee"]
        go2_cts_name["go2_cts"]
        go2_dreamwaq_name["go2_dreamwaq"]
        go2_cat_name["go2_cat"]
        tron1_pf_name["tron1_pf"]
        tron1_pf_ee_name["tron1_pf_ee"]
        tron1_sf_name["tron1_sf"]
    end

    g1_name --> g1_tuple["(G1Robot,<br/>G1RoughCfg,<br/>G1RoughCfgPPO)"]
    go2_name --> go2_tuple["(GO2,<br/>GO2Cfg,<br/>GO2CfgPPO)"]
    go2_wtw_name --> go2_wtw_tuple["(GO2WTW,<br/>GO2WTWCfg,<br/>GO2WTWCfgPPO)"]
    go2_ts_name --> go2_ts_tuple["(Go2TS,<br/>Go2TSCfg,<br/>Go2TSCfgPPO)"]
    go2_ee_name --> go2_ee_tuple["(Go2EE,<br/>Go2EECfg,<br/>Go2EECfgPPO)"]
    go2_cts_name --> go2_cts_tuple["(Go2CTS,<br/>Go2CTSCfg,<br/>Go2CTSCfgPPO)"]
    go2_dreamwaq_name --> go2_dreamwaq_tuple["(Go2Dreamwaq,<br/>Go2DreamwaqCfg,<br/>Go2DreamwaqCfgPPO)"]
    go2_cat_name --> go2_cat_tuple["(Go2CaT,<br/>Go2CaTCfg,<br/>Go2CaTCfgPPO)"]
    tron1_pf_name --> tron1_pf_tuple["(TRON1PF,<br/>TRON1PFCfg,<br/>TRON1PFCfgPPO)"]
    tron1_pf_ee_name --> tron1_pf_ee_tuple["(TRON1PF_EE,<br/>TRON1PF_EECfg,<br/>TRON1PF_EECfgPPO)"]
    tron1_sf_name --> tron1_sf_tuple["(TRON1SF,<br/>TRON1SFCfg,<br/>TRON1SFCfgPPO)"]
```

**Commented-Out Registrations** (in codebase but not active):
- `go2_nav`: GO2Nav environment with depth camera base class
- `go2_ts_depth`: Go2TSDepth extending GO2Nav with teacher-student
- `go2_sysid`: System identification variant
- `bipedal_walker`: Custom 10-DOF biped

Sources: [legged_gym/envs/__init__.py:83-96](), [legged_gym/utils/task_registry.py]()

---

## Environment Summary Table

| Task Name | Environment Class | DOF | Obs Dim | Privileged Obs Dim | Action Dim | RL Method | Platform |
|---|---|---|---|---|---|---|---|
| `g1` | `G1Robot` | 12/29 | varies | varies | 12/29 | Base PPO | Unitree G1 |
| `go2` | `GO2` | 12 | 45 | None | 12 | Base PPO | Unitree Go2 |
| `go2_wtw` | `GO2WTW` | 12 | 61 | 94 | 12 | Periodic Gait | Unitree Go2 |
| `go2_ts` | `Go2TS` | 12 | 45 × 20 | 94 | 12 | Teacher-Student | Unitree Go2 |
| `go2_ee` | `Go2EE` | 12 | 45 × 20 | 67 | 12 | Explicit Estimator | Unitree Go2 |
| `go2_cts` | `Go2CTS` | 12 | varies | varies | 12 | Concurrent T-S | Unitree Go2 |
| `go2_dreamwaq` | `Go2Dreamwaq` | 12 | varies | varies | 12 | DreamWaQ | Unitree Go2 |
| `go2_cat` | `Go2CaT` | 12 | 45 | None | 12 | Constraints-as-Terminations | Unitree Go2 |
| `tron1_pf` | `TRON1PF` | 6 | 27 | None | 6 | Base PPO | TRON1 |
| `tron1_pf_ee` | `TRON1PF_EE` | 6 | 27 × 5 | 17 | 6 | Explicit Estimator | TRON1 |
| `tron1_sf` | `TRON1SF` | 8 | 33 | None | 8 | Base PPO | TRON1 |

**Notes:**
- **Obs Dim**: Observation vector size. `× N` denotes frame stacking (history length N).
- **Privileged Obs Dim**: Critic observation size for asymmetric training. `None` = symmetric actor-critic.
- **DOF**: Degrees of freedom (actuated joints).
- **Action Dim**: Size of action vector (typically equals DOF).

**Inactive registrations** (defined but commented out):
- `go2_nav`, `go2_ts_depth`: Depth camera navigation variants
- `go2_sysid`: System identification method
- `bipedal_walker`: Custom 10-DOF biped

Sources: [legged_gym/envs/__init__.py:83-96](), [README.md:22-34]()

---

## Go2 Quadruped Environments

The Unitree Go2 is a 12-DOF quadruped robot with 8 environment variants, each implementing a distinct RL training methodology. All variants share:
- Same URDF asset: `resources/robots/go2/urdf/go2.urdf`
- 12 actuated joints: `[FL/FR/RL/RR]_hip_joint`, `[FL/FR/RL/RR]_thigh_joint`, `[FL/FR/RL/RR]_calf_joint`
- 4 feet bodies for contact detection: `[FL/FR/RL/RR]_foot`
- Common control parameters: 50 Hz policy frequency (dt=0.02s), action scale 0.25

**Registered GO2 Tasks**

| Task Name | Class | Key Features | Paper Reference |
|---|---|---|---|
| `go2` | `GO2` | Vanilla PPO, 45-dim observations, velocity tracking | — |
| `go2_wtw` | `GO2WTW` | Periodic gait rewards, 4 gait types (trot/pronk/pace/bound), behavior parameter curriculum, 61-dim obs with clock inputs | [Walk These Ways](https://arxiv.org/abs/2011.01387) |
| `go2_ts` | `Go2TS` | Teacher-student, 20-frame history stacking (45×20=900 dim), 94-dim privileged critic obs | [Rapid Locomotion via RL](https://agility.csail.mit.edu/) |
| `go2_ee` | `Go2EE` | Explicit estimator network, 20-frame history, 24-dim estimator labels (lin_vel, contacts, feet positions) | [Concurrent Training](https://arxiv.org/abs/2202.05481) |
| `go2_cts` | `Go2CTS` | Concurrent teacher-student roles in same simulation, progressive curriculum | [CTS](https://clearlab-sustech.github.io/concurrentTS/) |
| `go2_dreamwaq` | `Go2Dreamwaq` | VAE terrain imagination, implicit terrain representation, next-state prediction buffers | [DreamWaQ](https://arxiv.org/abs/2301.10602) |
| `go2_cat` | `Go2CaT` | Constraint classification (soft/hard/style), ConstraintManager with Polyak-averaged running maxima, termination probabilities | [CaT](https://constraints-as-terminations.github.io/) |

**Inactive tasks** (commented out):
- `go2_nav`: Base class for depth camera integration, extends `LeggedRobotNav`
- `go2_ts_depth`: Combines teacher-student with depth observations
- `go2_sysid`: System identification for learning robot dynamics

For implementation details of each variant, see [Go2 Environments](#4.2).

Sources: [legged_gym/envs/__init__.py:37-92](), [README.md:22-34]()

---

## TRON1 Biped Environments

TRON1 is a bipedal robot with two hardware configurations differing in foot design and joint count. Both variants use alternating gait patterns with sit-pose initialization and periodic gait rewards.

**Hardware Variants**

| Configuration | DOF | Joints | Foot Type | Contact Bodies |
|---|---|---|---|---|
| **Point Foot (PF)** | 6 | `[L/R]_hip_roll`, `[L/R]_hip_pitch`, `[L/R]_knee` | Point contact | `[L/R]_foot` |
| **Sole Foot (SF)** | 8 | PF joints + `[L/R]_ankle_pitch` | Flat sole | `[L/R]_foot` |

**Registered TRON1 Tasks**

| Task Name | Class | Obs Dim | Init Strategy | RL Method | Real Robot Demo |
|---|---|---|---|---|---|
| `tron1_pf` | `TRON1PF` | 27 | Sit pose (70% prob) | Base PPO | — |
| `tron1_pf_ee` | `TRON1PF_EE` | 27 × 5 | Sit pose (70% prob) | Explicit Estimator | [Video](https://www.bilibili.com/video/BV1MdePzcEvk/) |
| `tron1_sf` | `TRON1SF` | 33 | Sit pose (70% prob) | Base PPO | — |

**Key Features:**
- **Sit pose initialization**: 70% of episodes start from a sitting configuration to encourage robust stand-up transitions
- **Periodic gait rewards**: Phase-based reward modulation for alternating left/right foot contact patterns
- **5-10 frame history stacking**: TRON1PF uses 5 frames, TRON1SF uses 10 frames for temporal context
- **Asymmetric observation in EE variant**: TRON1PF_EE maintains 17-dim privileged observations and 24-dim estimator labels

For detailed configuration parameters and reward structures, see [TRON1 Environments](#4.3).

Sources: [legged_gym/envs/__init__.py:64-75](), [README.md:44-45]()

---

## G1 Humanoid Environment

The Unitree G1 humanoid has two DOF configurations (12-DOF lower body, 29-DOF full body) with rough terrain locomotion capabilities.

| Task Name | Class | DOF Options | Key Features |
|---|---|---|---|
| `g1` | `G1Robot` | 12 or 29 | Multiple motor specifications (100, 120, 150W), DeepMimic integration, rough terrain curriculum |

**Motor Variants:**
- **g1_100w**: 12-DOF lower body, 100W motors
- **g1_120w**: 12-DOF lower body, 120W motors  
- **g1_150w**: 29-DOF full body, 150W motors with arm control

**DeepMimic Integration:** G1 supports motion imitation tasks using reference trajectories. The environment tracks key body points for mimicking human motion data.

For detailed configuration, see [G1 Humanoid](#4.4).

Sources: [legged_gym/envs/__init__.py:74-76](), [README.md:46]()

---

## Inactive Environment Definitions

The following environments are implemented in the codebase but have their registrations commented out:

| Class | File Path | Description |
|---|---|---|
| `BipedalWalker` | `bipedal_walker/bipedal_walker.py` | 10-DOF custom biped with specialized termination logic |
| `GO2Nav` | `go2/go2_nav/go2_nav.py` | Base class adding depth camera buffer management to GO2 |
| `Go2TSDepth` | `go2/go2_ts_depth/go2_ts_depth.py` | Teacher-student with depth camera observations |
| `Go2SysId` | `go2/go2_sysid/` | System identification for learning robot dynamics parameters |

These can be activated by uncommenting their registration calls in [legged_gym/envs/__init__.py:89-96]().

Sources: [legged_gym/envs/__init__.py:89-96]()

---

## Configuration Pattern

Every environment follows the same two-class configuration pattern, inherited from `LeggedRobotCfg` and `LeggedRobotCfgPPO`:

- **`<Robot>Cfg`** — extends `LeggedRobotCfg`: sets physics parameters, reward scales, observation dimensions, terrain type, domain randomization ranges, and asset paths.
- **`<Robot>CfgPPO`** — extends `LeggedRobotCfgPPO`: sets `runner_class_name`, `policy_class_name`, `algorithm_class_name`, and hyperparameters used by the training runner.

The base config classes are defined in [legged_gym/envs/base/legged_robot_config.py:3-322]().

For a full reference of all configuration fields, see [Configuration Reference](#7).

Sources: [legged_gym/envs/base/legged_robot_config.py:1-322](), [legged_gym/envs/__init__.py:83-96]()

---

# Page: Base Environment (LeggedRobot)

# Base Environment (LeggedRobot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



## Purpose and Scope

The `LeggedRobot` class is the foundational environment implementation for legged robot reinforcement learning in LeggedGym-Ex. It inherits from `BaseTask` and provides the core RL loop components: observation computation, reward calculation, episode termination, reset logic, curriculum learning, and domain randomization integration.

This page documents the base environment mechanics. For robot-specific implementations (GO2, TRON1, G1), see [Go2 Environments](#4.2) and [TRON1 Environments](#4.3). For specialized RL method extensions (Teacher-Student, Explicit Estimator), see the respective subsections under [Go2 Environments](#4.2). For configuration details, see [Environment Configuration](#8.1).

**Sources:** [legged_gym/envs/base/legged_robot.py:1-625]()

---

## Class Structure and Initialization

The `LeggedRobot` class serves as the base for all robot-specific environments. It orchestrates simulator interactions, manages episode state, computes observations and rewards, and implements curriculum learning.

### Initialization Flow

```mermaid
graph TD
    Init["LeggedRobot.__init__(cfg, sim_params, sim_device, headless)"]
    Parse["_parse_cfg(cfg)"]
    BaseInit["super().__init__() → BaseTask"]
    Buffers["_init_buffers()"]
    Rewards["_prepare_reward_function()"]
    Done["init_done = True"]
    
    Init --> Parse
    Parse --> BaseInit
    BaseInit --> Buffers
    Buffers --> Rewards
    Rewards --> Done
    
    Parse -.creates.-> ParseOut["• dt<br/>• max_episode_length<br/>• reward_scales<br/>• command_ranges<br/>• push_interval"]
    
    Buffers -.creates.-> BufferOut["• obs_buf<br/>• rew_buf<br/>• reset_buf<br/>• commands<br/>• actions<br/>• feet_air_time"]
    
    Rewards -.creates.-> RewardOut["• reward_functions<br/>• reward_names<br/>• episode_sums"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:17-35](), [legged_gym/envs/base/legged_robot.py:444-465]()

### Key Configuration Parsing

The `_parse_cfg()` method extracts critical parameters from the configuration:

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `dt` | `cfg.sim.dt * cfg.control.decimation` | Control timestep (e.g., 0.02s for 50Hz) |
| `max_episode_length` | `cfg.env.episode_length_s / dt` | Episode length in steps |
| `reward_scales` | `cfg.rewards.scales` (converted to dict) | Weight for each reward component |
| `command_ranges` | `cfg.commands.ranges` (converted to dict) | Min/max for velocity commands |
| `push_interval` | `cfg.domain_rand.push_interval_s / dt` | Steps between external perturbations |

**Sources:** [legged_gym/envs/base/legged_robot.py:444-465]()

### Buffer Initialization

The `_init_buffers()` method creates PyTorch tensors for episode management:

```mermaid
graph LR
    subgraph "Episode State Buffers"
        EpLen["episode_length_buf<br/>[num_envs]"]
        Reset["reset_buf<br/>[num_envs]"]
        Fail["fail_buf<br/>[num_envs]"]
        TimeOut["time_out_buf<br/>[num_envs]"]
    end
    
    subgraph "Action History Buffers"
        Actions["actions<br/>[num_envs, num_actions]"]
        Last["last_actions<br/>[num_envs, num_actions]"]
        LLast["llast_actions<br/>[num_envs, num_actions]"]
        Queue["action_queue<br/>[num_envs, delay+1, num_actions]"]
    end
    
    subgraph "Command and Contact Buffers"
        Cmds["commands<br/>[num_envs, 4]"]
        FeetAir["feet_air_time<br/>[num_envs, num_feet]"]
        LastContact["last_contacts<br/>[num_envs, num_feet]"]
    end
    
    subgraph "Observation Noise"
        NoiseVec["noise_scale_vec<br/>[obs_dim]"]
    end
```

**Sources:** [legged_gym/envs/base/legged_robot.py:388-418]()

---

## Step Lifecycle

The RL step follows a precise execution sequence orchestrated by the `step()` and `post_physics_step()` methods.

### Step Execution Flow

```mermaid
graph TB
    Step["step(actions)"]
    PreSim["_pre_sim_step(actions)"]
    SimStep["simulator.step(actions)"]
    PostPhys["post_physics_step()"]
    Return["return obs, priv_obs, rew, done, extras"]
    
    Step --> PreSim
    PreSim --> SimStep
    SimStep --> PostPhys
    PostPhys --> Return
    
    PreSim --> PreActions["• Clip actions<br/>• Update action history<br/>• Apply action delay<br/>• Update camera"]
    
    PostPhys --> PostSeq["1. episode_length_buf += 1<br/>2. simulator.post_physics_step()<br/>3. _post_physics_step_callback()<br/>4. check_termination()<br/>5. compute_reward()<br/>6. reset_idx(env_ids)<br/>7. update_depth_images()<br/>8. compute_observations()"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:37-53](), [legged_gym/envs/base/legged_robot.py:55-77]()

### Pre-Simulation Step

The `_pre_sim_step()` callback prepares actions before simulator execution:

1. **Action Clipping**: Constrains actions to `[-clip_actions, clip_actions]`
2. **History Update**: Shifts `actions → last_actions → llast_actions`
3. **Delay Application**: If `randomize_ctrl_delay=True`, uses `action_queue` indexed by `action_delay` per environment
4. **Camera Tracking**: Updates viewer camera to follow first environment during training

**Sources:** [legged_gym/envs/base/legged_robot.py:231-253]()

### Post-Physics Step Callback

The `_post_physics_step_callback()` executes before termination checking:

1. **Command Resampling**: Every `resampling_time` seconds (default 10s)
2. **Heading Command**: If `heading_command=True`, computes angular velocity from heading error
3. **Robot Pushing**: If `push_robots=True`, applies velocity perturbations every `push_interval` steps
4. **Link Pushing**: If `push_links=True`, applies force perturbations to links

**Sources:** [legged_gym/envs/base/legged_robot.py:305-323]()

---

## Observation System

The observation system constructs proprioceptive state vectors with optional terrain height measurements, noise injection, and privileged observations for asymmetric actor-critic training.

### Observation Construction Pipeline

```mermaid
graph TB
    Start["compute_observations()"]
    
    BaseObs["Base Observations (concatenated)"]
    Heights["Height Measurements (optional)"]
    Noise["Add Noise (if add_noise=True)"]
    PrivObs["Privileged Observations (if num_privileged_obs != None)"]
    Clip["Clip observations"]
    
    Start --> BaseObs
    BaseObs --> Heights
    Heights --> Noise
    Noise --> PrivObs
    PrivObs --> Clip
    
    BaseObs --> BaseComponents["• base_lin_vel × lin_vel_scale (3)<br/>• projected_gravity (3)<br/>• base_ang_vel × ang_vel_scale (3)<br/>• commands[:, :3] × cmd_scale (3)<br/>• (dof_pos - default) × dof_pos_scale (num_dofs)<br/>• dof_vel × dof_vel_scale (num_dofs)<br/>• actions (num_actions)"]
    
    Heights --> HeightComp["• measured_heights<br/>• Clipped to [-1, 1]<br/>• Scaled by height_scale"]
    
    Noise --> NoiseComp["• Uniform [-1, 1] × noise_scale_vec<br/>• Different scales per component"]
    
    PrivObs --> PrivComp["All base obs + last_actions +<br/>• dr_friction_values (1)<br/>• dr_added_base_mass (1)<br/>• dr_base_com_bias (3)<br/>• dr_rand_push_vels[:, :2] (2)<br/>+ heights (if measure_heights)"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:171-223]()

### Observation Components

| Component | Dimensions | Scaling | Purpose |
|-----------|------------|---------|---------|
| `base_lin_vel` | 3 | `obs_scales.lin_vel` (default 1.0) | Robot linear velocity in base frame |
| `projected_gravity` | 3 | None (unit vector) | Gravity direction in base frame (orientation) |
| `base_ang_vel` | 3 | `obs_scales.ang_vel` (default 0.25) | Robot angular velocity in base frame |
| `commands[:, :3]` | 3 | `commands_scale` (lin_vel, lin_vel, ang_vel) | Velocity commands (vx, vy, vyaw) |
| `dof_pos - default_dof_pos` | num_dofs | `obs_scales.dof_pos` (default 1.0) | Joint position deviations from default |
| `dof_vel` | num_dofs | `obs_scales.dof_vel` (default 0.05) | Joint velocities |
| `actions` | num_actions | None | Previous actions (proprioception feedback) |
| `measured_heights` | 187 (optional) | `obs_scales.height_measurements` (default 5.0) | Terrain height samples around base |

**Sources:** [legged_gym/envs/base/legged_robot.py:174-188]()

### Privileged Observations

When `num_privileged_obs` is set, the environment returns privileged observations containing domain randomization parameters invisible during deployment. This enables asymmetric actor-critic training where the critic has access to privileged information.

**Privileged observation components** (additional to base observations):
- `last_actions`: Previous action vector
- `dr_friction_values`: Ground friction coefficient (1 dim)
- `dr_added_base_mass`: Added mass to base (1 dim)
- `dr_base_com_bias`: Center of mass displacement (3 dims)
- `dr_rand_push_vels[:, :2]`: Current push velocity perturbation (2 dims)
- `measured_heights`: Same terrain heights as base obs (if enabled)

**Sources:** [legged_gym/envs/base/legged_robot.py:199-222]()

### Noise Injection

The `_get_noise_scale_vec()` method creates a noise vector matching observation structure:

```python
# Noise applied as: obs += (2 * torch.rand_like(obs) - 1) * noise_scale_vec
noise_vec[0:3]   = noise_scales.lin_vel * noise_level * obs_scales.lin_vel
noise_vec[3:6]   = noise_scales.ang_vel * noise_level * obs_scales.ang_vel
noise_vec[6:9]   = noise_scales.gravity * noise_level
noise_vec[9:12]  = 0.0  # commands (no noise)
noise_vec[12:24] = noise_scales.dof_pos * noise_level * obs_scales.dof_pos
noise_vec[24:36] = noise_scales.dof_vel * noise_level * obs_scales.dof_vel
noise_vec[36:48] = 0.0  # actions (no noise)
```

**Sources:** [legged_gym/envs/base/legged_robot.py:358-385]()

---

## Reward System

The reward system aggregates multiple reward components with configurable scales. Rewards are computed each step and accumulated in `episode_sums` for logging.

### Reward Computation Flow

```mermaid
graph TB
    Compute["compute_reward()"]
    ZeroBuf["rew_buf[:] = 0.0"]
    Loop["For each reward_function:"]
    CalcRew["rew = function() × scale"]
    AddBuf["rew_buf += rew"]
    AddSum["episode_sums[name] += rew"]
    Clip["if only_positive_rewards:<br/>rew_buf = clip(rew_buf, min=0)"]
    Term["Add termination reward<br/>(after clipping)"]
    
    Compute --> ZeroBuf
    ZeroBuf --> Loop
    Loop --> CalcRew
    CalcRew --> AddBuf
    AddBuf --> AddSum
    AddSum --> Loop
    Loop --> Clip
    Clip --> Term
    
    CalcRew -.example.-> Example["_reward_tracking_lin_vel()<br/>× reward_scales['tracking_lin_vel']"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:151-170]()

### Reward Function Registration

The `_prepare_reward_function()` method dynamically builds a list of reward functions:

1. **Filter Zero Scales**: Removes reward terms with `scale == 0`
2. **Scale by dt**: Multiplies non-zero scales by control timestep
3. **Lookup Functions**: For each reward name, finds method `_reward_<name>()`
4. **Create Episode Sums**: Initializes tracking buffers for logging

**Sources:** [legged_gym/envs/base/legged_robot.py:419-442]()

### Standard Reward Components

The base class implements 20+ reward functions organized into categories:

#### Tracking Rewards

| Function | Formula | Purpose |
|----------|---------|---------|
| `_reward_tracking_lin_vel()` | `exp(-lin_vel_error² / tracking_sigma)` | Track commanded xy velocity |
| `_reward_tracking_ang_vel()` | `exp(-ang_vel_error² / tracking_sigma)` | Track commanded yaw velocity |
| `_reward_base_height()` | `-(base_height - target)²` | Maintain target base height |

**Sources:** [legged_gym/envs/base/legged_robot.py:542-553](), [legged_gym/envs/base/legged_robot.py:479-485]()

#### Constraint Penalties

| Function | Formula | Purpose |
|----------|---------|---------|
| `_reward_lin_vel_z()` | `-base_lin_vel_z²` | Penalize vertical velocity |
| `_reward_ang_vel_xy()` | `-sum(base_ang_vel_xy²)` | Penalize roll/pitch rates |
| `_reward_orientation()` | `-sum(projected_gravity_xy²)` | Penalize non-flat orientation |
| `_reward_dof_pos_limits()` | `-sum(violations)` | Penalize joint limit violations |
| `_reward_collision()` | `-sum(penalized_contacts > 0.1)` | Penalize body collisions |

**Sources:** [legged_gym/envs/base/legged_robot.py:467-478](), [legged_gym/envs/base/legged_robot.py:527-531](), [legged_gym/envs/base/legged_robot.py:514-521]()

#### Gait Quality Rewards

| Function | Formula | Purpose |
|----------|---------|---------|
| `_reward_feet_air_time()` | `(air_time - 0.3) × first_contact` | Encourage longer swing phases |
| `_reward_foot_clearance()` | `exp(-clearance_error / sigma)` | Match desired foot height during swing |
| `_reward_foot_landing_vel()` | `-landing_z_vel²` | Soft foot landings |
| `_reward_feet_slip()` | `-sum(foot_vel_xy × contact)` | Penalize foot sliding when in contact |

**Sources:** [legged_gym/envs/base/legged_robot.py:554-564](), [legged_gym/envs/base/legged_robot.py:584-597](), [legged_gym/envs/base/legged_robot.py:599-608](), [legged_gym/envs/base/legged_robot.py:619-624]()

#### Smoothness Penalties

| Function | Formula | Purpose |
|----------|---------|---------|
| `_reward_torques()` | `-sum(torques²)` | Energy efficiency |
| `_reward_dof_vel()` | `-sum(dof_vel²)` | Smooth joint motion |
| `_reward_dof_acc()` | `-sum(dof_acc²)` | Low joint accelerations |
| `_reward_action_rate()` | `-sum((actions - last_actions)²)` | Smooth action changes |
| `_reward_action_smoothness()` | `-sum((actions - 2×last + llast)²)` | Second-order action smoothness |

**Sources:** [legged_gym/envs/base/legged_robot.py:487-512]()

#### Stand-Still Rewards

These rewards encourage stationary behavior when commands are near zero:

| Function | Condition | Formula |
|----------|-----------|---------|
| `_reward_dof_vel_stand_still()` | `norm(commands) < 0.1` | `-sum(abs(dof_vel))` |
| `_reward_dof_pos_stand_still()` | `norm(commands) < 0.1` | `-sum((dof_pos - default)²)` |
| `_reward_feet_contact_stand_still()` | `norm(commands) < 0.1` | `+1.0 if all feet contact` |

**Sources:** [legged_gym/envs/base/legged_robot.py:566-578]()

### Termination Reward

The termination reward is added **after** `only_positive_rewards` clipping:

```python
_reward_termination() = reset_buf × ~time_out_buf  # -1 for failure, 0 for timeout
```

This ensures early terminations receive a penalty even when positive clipping is enabled.

**Sources:** [legged_gym/envs/base/legged_robot.py:165-169](), [legged_gym/envs/base/legged_robot.py:523-525]()

---

## Termination and Reset

The environment implements a two-stage termination system: fail tracking with grace period, and timeout tracking.

### Termination Checking

```mermaid
graph TB
    Check["check_termination()"]
    
    ContactCheck["Link contact forces > 10.0<br/>on termination_contact_indices"]
    GravCheck["projected_gravity[2] > max_projected_gravity"]
    FailUpdate["fail_buf += (contact_fail | gravity_fail)"]
    TimeoutCheck["episode_length_buf > max_episode_length"]
    ResetLogic["reset_buf = (fail_buf > grace_period) | timeout"]
    
    Check --> ContactCheck
    Check --> GravCheck
    ContactCheck --> FailUpdate
    GravCheck --> FailUpdate
    FailUpdate --> TimeoutCheck
    TimeoutCheck --> ResetLogic
    
    FailUpdate -.note.-> Grace["Grace period = fail_to_terminal_time_s / dt<br/>Default: 0.1s / 0.02s = 5 steps"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:78-93]()

### Termination Conditions

| Condition | Check | Grace Period |
|-----------|-------|--------------|
| **Body Contact** | `link_contact_forces[:, termination_contact_indices, :] > 10.0` | Yes (5 steps default) |
| **Orientation** | `projected_gravity[:, 2] > -0.1` (>99° from upright) | Yes (5 steps default) |
| **Timeout** | `episode_length_buf > max_episode_length` | No (immediate) |

The grace period allows brief contacts or orientation violations without terminating, improving robustness.

**Sources:** [legged_gym/envs/base/legged_robot.py:81-93](), [legged_gym/envs/base/legged_robot_config.py:13]()

### Reset Execution

```mermaid
graph TB
    Reset["reset_idx(env_ids)"]
    
    Curriculum{"Curriculum enabled?"}
    TerrainCurr["_update_terrain_curriculum(env_ids)"]
    CommandCurr["_update_command_curriculum(env_ids)<br/>(every max_episode_length steps)"]
    
    Resample["_resample_commands(env_ids)"]
    ResetDOF["_reset_dofs(env_ids)"]
    ResetRoot["_reset_root_states(env_ids)"]
    SimReset["simulator.reset_idx(env_ids)"]
    
    ClearBuffers["Clear buffers:<br/>• last_actions = 0<br/>• actions = 0<br/>• feet_air_time = 0<br/>• episode_length = 0<br/>• fail_buf = 0"]
    
    LogEpisode["extras['episode'] = {<br/>'rew_tracking_lin_vel': mean,<br/>'rew_orientation': mean,<br/>...<br/>}"]
    
    Reset --> Curriculum
    Curriculum -->|Yes| TerrainCurr
    Curriculum -->|Yes| CommandCurr
    TerrainCurr --> Resample
    CommandCurr --> Resample
    Curriculum -->|No| Resample
    
    Resample --> ResetDOF
    ResetDOF --> ResetRoot
    ResetRoot --> SimReset
    SimReset --> ClearBuffers
    ClearBuffers --> LogEpisode
```

**Sources:** [legged_gym/envs/base/legged_robot.py:95-149]()

### DOF Reset

The `_reset_dofs()` method initializes joint positions with randomization:

```python
dof_pos = default_dof_pos + uniform(-0.2, 0.2)
dof_vel = zeros
```

This provides diverse initial states for exploration.

**Sources:** [legged_gym/envs/base/legged_robot.py:275-282]()

### Root State Reset

The `_reset_root_states()` method randomizes base state:

| Component | Initialization |
|-----------|----------------|
| `base_pos` | `env_origin + base_init_pos + uniform_xy(-0.5, 0.5)` |
| `base_quat` | `base_init_quat` (no randomization in base class) |
| `base_lin_vel` | `uniform(-0.5, 0.5)` per axis |
| `base_ang_vel` | `uniform(-0.5, 0.5)` per axis |

**Sources:** [legged_gym/envs/base/legged_robot.py:284-303]()

### Episode Logging

At reset, the environment computes mean reward components over the episode:

```python
extras["episode"] = {
    "rew_tracking_lin_vel": mean(episode_sums["tracking_lin_vel"]) / max_episode_length_s,
    "rew_orientation": mean(episode_sums["orientation"]) / max_episode_length_s,
    ...
    "terrain_level": mean(terrain_levels),  # if terrain curriculum
    "max_command_x": command_ranges["lin_vel_x"][1],  # if command curriculum
}
```

These metrics are logged to TensorBoard/WandB for monitoring.

**Sources:** [legged_gym/envs/base/legged_robot.py:128-142]()

---

## Curriculum Learning

The environment implements two curriculum systems: terrain difficulty progression and command range expansion.

### Terrain Curriculum

```mermaid
graph TB
    Update["_update_terrain_curriculum(env_ids)"]
    
    CalcDist["distance = norm(base_pos - env_origin)"]
    
    MoveUp{"distance ><br/>env_length / 2?"}
    MoveDown{"distance <<br/>cmd_dist × 50%?"}
    
    UpAction["move_up = True<br/>Progress to harder terrain"]
    DownAction["move_down = True<br/>Regress to easier terrain"]
    NoChange["No terrain change"]
    
    SimUpdate["simulator.update_terrain_curriculum(env_ids, move_up, move_down)"]
    
    Update --> CalcDist
    CalcDist --> MoveUp
    MoveUp -->|Yes| UpAction
    MoveUp -->|No| MoveDown
    MoveDown -->|Yes| DownAction
    MoveDown -->|No| NoChange
    
    UpAction --> SimUpdate
    DownAction --> SimUpdate
    NoChange --> SimUpdate
```

**Progression criteria:**
- **Move up**: Robot walked >3m (env_length/2 = 6m/2)
- **Move down**: Robot walked <50% of expected distance based on commanded velocity

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273]()

### Command Curriculum

The command curriculum expands velocity ranges when tracking performance exceeds a threshold:

```python
if mean(episode_sums["tracking_lin_vel"]) / max_episode_length > 
   curriculum_threshold * reward_scales["tracking_lin_vel"]:
    
    command_ranges["lin_vel_x"][0] = clip(min - 0.5, -max_curriculum, 0)
    command_ranges["lin_vel_x"][1] = clip(max + 0.5, 0, max_curriculum)
```

**Default parameters:**
- `curriculum_threshold = 0.8` (80% of max tracking reward)
- `max_curriculum = 1.0` (maximum velocity limit)
- Increment: ±0.5 m/s per successful episode

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/base/legged_robot_config.py:146-151]()

### Curriculum Update Frequency

| Curriculum Type | Update Frequency |
|-----------------|------------------|
| Terrain | Every reset (per environment) |
| Command | Every `max_episode_length` steps (global for all envs) |

Command curriculum updates less frequently to avoid oscillations from individual environment variance.

**Sources:** [legged_gym/envs/base/legged_robot.py:108-112]()

---

## Command Generation

Commands define target velocities for the robot. The environment supports two modes: direct angular velocity or heading-based control.

### Command Resampling

```mermaid
graph LR
    Resample["_resample_commands(env_ids)"]
    
    LinVelX["commands[:, 0] = uniform(lin_vel_x_range)"]
    LinVelY["commands[:, 1] = uniform(lin_vel_y_range)"]
    
    HeadingMode{"heading_command?"}
    AngVelYaw["commands[:, 2] = uniform(ang_vel_yaw_range)"]
    Heading["commands[:, 3] = uniform(heading_range)"]
    
    ZeroSmall["if norm(commands[:3]) < 0.2:<br/>commands[:3] = 0"]
    
    Resample --> LinVelX
    Resample --> LinVelY
    Resample --> HeadingMode
    
    HeadingMode -->|False| AngVelYaw
    HeadingMode -->|True| Heading
    
    LinVelX --> ZeroSmall
    LinVelY --> ZeroSmall
    AngVelYaw --> ZeroSmall
    Heading --> ZeroSmall
```

**Sources:** [legged_gym/envs/base/legged_robot.py:325-342]()

### Heading Command Conversion

When `heading_command=True`, the angular velocity is computed from heading error in `_post_physics_step_callback()`:

```python
forward = quat_apply(base_quat, [1, 0, 0])
heading = atan2(forward_y, forward_x)
commands[:, 2] = clip(0.5 * wrap_to_pi(commands[:, 3] - heading), 
                      ang_vel_yaw_min, ang_vel_yaw_max)
```

This creates a proportional controller (P=0.5) that turns the robot toward the target heading.

**Sources:** [legged_gym/envs/base/legged_robot.py:311-316]()

---

## Configuration Reference

The environment is configured through `LeggedRobotCfg` nested classes. Key configuration groups:

### Core Environment Settings

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `env.num_envs` | 4096 | Parallel environment count |
| `env.num_observations` | 48 | Actor observation dimension |
| `env.num_privileged_obs` | None | Critic observation dimension (if asymmetric) |
| `env.num_actions` | 12 | Action vector size |
| `env.episode_length_s` | 20.0 | Episode duration in seconds |
| `env.fail_to_terminal_time_s` | 0.1 | Grace period before termination |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:4-19]()

### Control Configuration

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `control.control_type` | 'P' | 'P' (position), 'V' (velocity), 'T' (torque) |
| `control.action_scale` | 0.5 | Multiplier: `target = action_scale × action + default` |
| `control.dt` | 0.02 | Control timestep (50Hz) |
| `control.decimation` | 4 | Simulation steps per control step |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:74-83]()

### Reward Scales

Default reward scales in `rewards.scales`:

| Reward | Scale | Category |
|--------|-------|----------|
| `tracking_lin_vel` | 1.0 | Tracking |
| `tracking_ang_vel` | 0.5 | Tracking |
| `base_height` | 0.6 | Tracking |
| `orientation` | 0.6 | Constraint |
| `lin_vel_z` | -2.0 | Constraint |
| `ang_vel_xy` | -0.05 | Constraint |
| `collision` | -1.0 | Constraint |
| `dof_vel` | -5e-4 | Smoothness |
| `dof_acc` | -2.5e-7 | Smoothness |
| `action_rate` | -0.01 | Smoothness |
| `torques` | -2e-4 | Smoothness |
| `feet_air_time` | 0.25 | Gait |
| `foot_clearance` | 0.9 | Gait |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:118-143]()

### Domain Randomization

| Parameter | Range | Purpose |
|-----------|-------|---------|
| `friction_range` | [0.5, 1.25] | Ground friction coefficient |
| `added_mass_range` | [-1, 1] kg | Base mass randomization |
| `com_pos_x/y/z_range` | [-0.01, 0.01] m | Center of mass bias |
| `kp_range` | [0.8, 1.2] | PD gain scaling |
| `kd_range` | [0.8, 1.2] | PD damping scaling |
| `max_push_vel_xy` | 1.0 m/s | External push magnitude |
| `push_interval_s` | 15.0 s | Time between pushes |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-193]()

### Observation Normalization

| Component | Scale | Purpose |
|-----------|-------|---------|
| `lin_vel` | 1.0 | Linear velocity normalization |
| `ang_vel` | 0.25 | Angular velocity normalization (rad/s → unit scale) |
| `dof_pos` | 1.0 | Joint position normalization |
| `dof_vel` | 0.05 | Joint velocity normalization (reduce magnitude) |
| `height_measurements` | 5.0 | Terrain height normalization |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:196-201]()

### Noise Configuration

| Component | Noise Scale | Applied To |
|-----------|-------------|-----------|
| `dof_pos` | 0.01 | Joint positions |
| `dof_vel` | 0.5 | Joint velocities |
| `lin_vel` | 0.1 | Base linear velocity |
| `ang_vel` | 0.2 | Base angular velocity |
| `gravity` | 0.05 | Projected gravity |
| `height_measurements` | 0.1 | Terrain heights |

Final noise: `component × noise_scale × noise_level × obs_scale`

**Sources:** [legged_gym/envs/base/legged_robot_config.py:205-214]()

---

## Integration with Simulator Backends

The `LeggedRobot` class interacts with simulator backends through the abstract interface. Key integration points:

### Simulator Property Access

The environment reads state through simulator properties:

```python
# Read from simulator
self.simulator.base_pos         # [num_envs, 3]
self.simulator.base_quat        # [num_envs, 4]
self.simulator.base_lin_vel     # [num_envs, 3]
self.simulator.base_ang_vel     # [num_envs, 3]
self.simulator.dof_pos          # [num_envs, num_dofs]
self.simulator.dof_vel          # [num_envs, num_dofs]
self.simulator.projected_gravity # [num_envs, 3]
self.simulator.link_contact_forces # [num_envs, num_links, 3]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:174-222]()

### Simulator Reset Methods

The environment calls simulator reset methods:

```python
self.simulator.reset_idx(env_ids)
self.simulator.reset_dofs(env_ids, dof_pos, dof_vel)
self.simulator.reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)
self.simulator.update_terrain_curriculum(env_ids, move_up, move_down)
```

**Sources:** [legged_gym/envs/base/legged_robot.py:117](), [legged_gym/envs/base/legged_robot.py:282](), [legged_gym/envs/base/legged_robot.py:299-303](), [legged_gym/envs/base/legged_robot.py:273]()

### Simulator Callbacks

The environment invokes simulator callbacks during the step:

```python
self.simulator.step(actions)              # Execute physics step
self.simulator.post_physics_step()        # Update sensors and states
self.simulator.push_robots()              # Apply velocity perturbations
self.simulator.push_links()               # Apply force perturbations
self.simulator.update_depth_images()      # Update depth camera buffers
```

**Sources:** [legged_gym/envs/base/legged_robot.py:44](), [legged_gym/envs/base/legged_robot.py:63](), [legged_gym/envs/base/legged_robot.py:319](), [legged_gym/envs/base/legged_robot.py:322](), [legged_gym/envs/base/legged_robot.py:72]()

This abstraction allows `LeggedRobot` to work identically across IsaacGym, Genesis, and IsaacLab backends. For backend-specific implementation details, see [Simulator Backends](#3).

---

# Page: Go2 Environments

# Go2 Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



This page is an overview of all environment variants built for the Unitree Go2 quadruped robot. It covers the task names registered in the task registry, the class and config each variant uses, and the RL algorithm each pairs with. For detailed documentation of a specific variant, follow the links to the sub-pages. For the base class shared by all variants, see [Base Environment (LeggedRobot)](#4.1). For the RL algorithms referenced here, see [Reinforcement Learning Algorithms](#5).

---

## Registered Task Names

All Go2 environments are registered in `legged_gym/envs/__init__.py` using `task_registry.register(...)`. The table below lists every active registration.

| Task Name | Environment Class | Config Class | PPO Config Class | Source File |
|---|---|---|---|---|
| `go2` | `GO2` | `GO2Cfg` | `GO2CfgPPO` | `go2/go2.py` |
| `go2_wtw` | `GO2WTW` | `GO2WTWCfg` | `GO2WTWCfgPPO` | `go2/go2_wtw/go2_wtw.py` |
| `go2_ts` | `Go2TS` | `Go2TSCfg` | `Go2TSCfgPPO` | `go2/go2_ts/go2_ts.py` |
| `go2_ee` | `Go2EE` | `Go2EECfg` | `Go2EECfgPPO` | `go2/go2_ee/go2_ee.py` |
| `go2_cts` | `Go2CTS` | `Go2CTSCfg` | `Go2CTSCfgPPO` | `go2/go2_cts/go2_cts.py` |
| `go2_dreamwaq` | `Go2Dreamwaq` | `Go2DreamwaqCfg` | `Go2DreamwaqCfgPPO` | `go2/go2_dreamwaq/go2_dreamwaq.py` |
| `go2_cat` | `Go2CaT` | `Go2CaTCfg` | `Go2CaTCfgPPO` | `go2/go2_cat/go2_cat.py` |
| `go2_nav` | `GO2Nav` | `GO2NavCfg` | `GO2NavCfgPPO` | `go2/go2_nav/go2_nav.py` |
| `go2_ts_depth` | `Go2TSDepth` | `Go2TSDepthCfg` | `Go2TSDepthCfgPPO` | `go2/go2_ts_depth/go2_ts_depth.py` |

> `go2_ts_depth` is currently commented out in `__init__.py` [legged_gym/envs/__init__.py:91]() and is not active by default.

Sources: [legged_gym/envs/__init__.py:37-92]()

---

## Class Hierarchy

All Go2 environment classes inherit from `LeggedRobot`, which provides the core step/reset/observation/reward lifecycle. Each subclass overrides specific methods to implement its variant-specific behaviour.

**Diagram: Go2 Environment Class Hierarchy**

```mermaid
graph TD
    LR["LeggedRobot\n(legged_gym/envs/base/legged_robot.py)"]

    LR --> GO2["GO2\n(go2/go2.py)"]
    LR --> GO2WTW["GO2WTW\n(go2/go2_wtw/go2_wtw.py)"]
    LR --> Go2TS["Go2TS\n(go2/go2_ts/go2_ts.py)"]
    LR --> Go2EE["Go2EE\n(go2/go2_ee/go2_ee.py)"]
    LR --> Go2CTS["Go2CTS\n(go2/go2_cts/go2_cts.py)"]
    LR --> Go2Dreamwaq["Go2Dreamwaq\n(go2/go2_dreamwaq/go2_dreamwaq.py)"]
    LR --> Go2CaT["Go2CaT\n(go2/go2_cat/go2_cat.py)"]

    LeggedRobotNav["LeggedRobotNav\n(base/legged_robot_nav.py)"]
    LR --> LeggedRobotNav
    LeggedRobotNav --> GO2Nav["GO2Nav\n(go2/go2_nav/go2_nav.py)"]

    Go2TS --> Go2TSDepth["Go2TSDepth\n(go2/go2_ts_depth/go2_ts_depth.py)"]
```

Sources: [legged_gym/envs/__init__.py:37-92](), [legged_gym/envs/go2/go2.py:16](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:13]()

---

## Environment–Algorithm Mapping

Each environment variant is paired with a specific RL algorithm (and its corresponding runner and actor-critic classes). This pairing is declared in the PPO config class under `runner.runner_class_name`, `runner.policy_class_name`, and `runner.algorithm_class_name`.

**Diagram: Go2 Environments to RL Algorithm Components**

```mermaid
graph LR
    subgraph environments["Environment Classes"]
        GO2["GO2"]
        GO2WTW["GO2WTW"]
        Go2TS["Go2TS"]
        Go2EE["Go2EE"]
        Go2CTS["Go2CTS"]
        Go2Dreamwaq["Go2Dreamwaq"]
        Go2CaT["Go2CaT"]
        GO2Nav["GO2Nav"]
    end

    subgraph algorithms["RL Algorithm Components"]
        BasePPO["OnPolicyRunner\n+ PPO\n+ ActorCritic"]
        PPO_TS["TSRunner\n+ PPO_TS\n+ ActorCriticTS"]
        PPO_EE["EERunner\n+ PPO_EE\n+ ActorCriticEE"]
        PPO_CTS["CTSRunner\n+ PPO_CTS\n+ ActorCriticCTS"]
        PPO_DreamWaQ["OnPolicyRunner\n+ PPO_DreamWaQ\n+ ActorCriticDreamWaQ"]
    end

    GO2 --> BasePPO
    GO2WTW --> BasePPO
    Go2CaT --> BasePPO
    GO2Nav --> BasePPO
    Go2TS --> PPO_TS
    Go2EE --> PPO_EE
    Go2CTS --> PPO_CTS
    Go2Dreamwaq --> PPO_DreamWaQ
```

Sources: [legged_gym/envs/__init__.py:84-92](), [README.md:22-34]()

---

## Variant Summaries

### `go2` — Basic Go2

**Class:** `GO2` | **Config:** `GO2Cfg` | **Algorithm:** Base PPO

The simplest Go2 environment. Uses a 45-dimensional observation vector (commands, projected gravity, angular velocity, DOF positions, DOF velocities, actions). Rewards include velocity tracking, foot air time, foot clearance, and smoothness penalties. DOF reset adds per-joint random offsets relative to the default pose.

See [Basic Go2](#4.2.1) for full documentation.

Sources: [legged_gym/envs/go2/go2.py:16-134](), [legged_gym/envs/go2/go2_config.py:5-87]()

---

### `go2_wtw` — Walk These Ways

**Class:** `GO2WTW` | **Config:** `GO2WTWCfg` | **Algorithm:** Base PPO

Implements the *Walk These Ways* / *Periodic Reward Composition* framework. Key additions over the base environment:

- **Behavior parameters** (`gait_period`, `base_height_target`, `foot_clearance_target`, `pitch_target`, `theta`) are resampled per episode and encoded into the observation.
- **Clock inputs** (`clock_input`, 8-dimensional: 4× sin + 4× cos) encode the current gait phase per foot and are appended to the observation.
- **Gait phase variable** `phi` advances each step and resets per episode via `gait_time`.
- **Per-leg phase offsets** `theta` (FL, FR, RL, RR) select among a configurable set of gaits (trot, pace, bound, pronk, etc.).
- **Periodic gait reward** `_reward_quad_periodic_gait` uses either a smooth (Von Mises CDF) or step gait indicator to reward correct contact/swing behaviour per foot.
- **Behavior parameter curriculum** `_update_behavior_param_curriculum` widens parameter ranges as the agent improves.

Observation history is stacked using a `deque` (`obs_history`, `critic_history`) for both actor and critic inputs.

See [Walk These Ways (go2_wtw)](#4.2.2) for full documentation.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:1-519]()

---

### `go2_ts` — Teacher-Student

**Class:** `Go2TS` | **Config:** `Go2TSCfg` | **Algorithm:** PPO_TS (`TSRunner`, `ActorCriticTS`)

Implements the *Rapid Locomotion* teacher-student framework. The student actor receives time-stacked proprioceptive observations. The critic (teacher) receives a privileged observation buffer. A separate encoder loss (MSE) trains the history encoder to match the privilege encoder's output.

See [Teacher-Student (go2_ts)](#4.2.3) for full documentation.

---

### `go2_ee` — Explicit Estimator

**Class:** `Go2EE` | **Config:** `Go2EECfg` | **Algorithm:** PPO_EE (`EERunner`, `ActorCriticEE`)

Implements the *Concurrent Training* explicit estimator method. The environment maintains `estimator_features` and `estimator_labels` buffers. A separate estimator network is trained concurrently with the policy to estimate state quantities from proprioception.

See [Explicit Estimator (go2_ee)](#4.2.4) for full documentation.

---

### `go2_dreamwaq` — DreamWaQ

**Class:** `Go2Dreamwaq` | **Config:** `Go2DreamwaqCfg` | **Algorithm:** PPO_DreamWaQ (VAE-based)

Implements the *DreamWaQ* framework. The environment provides `obs_buf`, `critic_obs`, `privileged_obs_buf`, `next_state_buf`, and `explicit_labels_buf`. The corresponding algorithm trains a VAE that reconstructs the next observation from a latent state, with a combined RL + reconstruction + KL loss.

See [DreamWaQ (go2_dreamwaq)](#4.2.5) for full documentation.

---

### `go2_cat` — Constraints as Terminations

**Class:** `Go2CaT` | **Config:** `Go2CaTCfg` | **Algorithm:** Base PPO

Implements the *CaT* framework. The environment classifies constraints into soft, hard, and style categories via `compute_constraints_cat`. A `ConstraintManager` tracks per-environment constraint violations using Polyak-averaged running maxima and computes a termination probability (`cstr_prob`) that clips rewards.

See [Constraints as Terminations (go2_cat)](#4.2.6) for full documentation.

---

### `go2_cts` — Concurrent Teacher-Student

**Class:** `Go2CTS` | **Config:** `Go2CTSCfg` | **Algorithm:** PPO_CTS (`CTSRunner`, `ActorCriticCTS`)

Implements the *CTS* framework. The simulation is split into teacher and student subsets (controlled by `num_teacher`). Teacher envs receive privileged observations; student envs receive stacked proprioceptive history. Both subsets share a single physics simulation, and terrain curriculum is updated separately for each.

See [Concurrent Teacher-Student (go2_cts)](#4.2.7) for full documentation.

---

### `go2_ts_depth` — Depth Navigation (inactive)

**Class:** `Go2TSDepth` | **Config:** `Go2TSDepthCfg` | **Algorithm:** PPO_TS

Extends `Go2TS` with depth camera observations. Depth images are updated each step via `simulator.update_depth_images()`. This task is currently commented out in the registry.

See [Depth Navigation (go2_ts_depth)](#4.2.8) for full documentation.

---

### `go2_nav` — Navigation

**Class:** `GO2Nav` | **Config:** `GO2NavCfg` | **Algorithm:** Base PPO

Inherits from `LeggedRobotNav` (a navigation-specific base class) rather than directly from `LeggedRobot`. Includes reward functions from `LeggedRobotNav` targeted at navigation tasks.

---

## Shared Configuration Base

Most Go2 configs inherit terrain, initial state, control, and asset settings from `Go2FlatCommonCfg` (defined in `legged_gym/envs/base/common_cfgs.py`). This avoids duplication of hardware-specific parameters such as joint names, PD gains, and URDF paths across all Go2 variants.

```
GO2Cfg
├── env          (num_envs=4096, num_observations=45, num_actions=12)
├── terrain      ← Go2FlatCommonCfg.terrain
├── init_state   ← Go2FlatCommonCfg.init_state
├── control      ← Go2FlatCommonCfg.control
├── asset        ← Go2FlatCommonCfg.asset
├── rewards      (scales: tracking_lin_vel, feet_air_time, foot_clearance, ...)
├── commands     (curriculum=True, heading_command=True)
└── domain_rand  (friction, base mass, push robots, COM displacement)
```

Sources: [legged_gym/envs/go2/go2_config.py:5-87]()

---

## Key Configuration Parameters (`GO2Cfg`)

The following table covers notable parameters from `GO2Cfg` and `GO2CfgPPO` that are shared or serve as baselines for the variant configs.

| Parameter | Location | Default | Description |
|---|---|---|---|
| `num_envs` | `env` | 4096 | Number of parallel environments |
| `num_observations` | `env` | 45 | Observation vector size |
| `num_actions` | `env` | 12 | Number of actuated joints |
| `soft_dof_pos_limit` | `rewards` | 0.9 | DOF soft limit fraction |
| `base_height_target` | `rewards` | 0.36 m | Target base height |
| `only_positive_rewards` | `rewards` | `True` | Clip negative total reward to zero |
| `lin_vel_x` range | `commands.ranges` | [-0.5, 0.5] m/s | X velocity command range |
| `randomize_friction` | `domain_rand` | `True` | Friction coefficient randomisation |
| `friction_range` | `domain_rand` | [0.5, 1.25] | Friction coefficient range |
| `max_push_vel_xy` | `domain_rand` | 1.0 m/s | Maximum random push velocity |
| `max_iterations` | `runner` | 1500 | Training iterations |
| `save_interval` | `runner` | 200 | Checkpoint save frequency |

Sources: [legged_gym/envs/go2/go2_config.py:5-87]()

---

# Page: Basic Go2

# Basic Go2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



## Purpose and Scope

This page documents the vanilla GO2 environment implementation, which provides a baseline reinforcement learning setup for the Unitree GO2 quadruped robot. This is the simplest GO2 variant without specialized methods like teacher-student learning, explicit estimators, or periodic gait rewards.

For specialized GO2 variants, see:
- Walk These Ways implementation: [4.2.2](#4.2.2)
- Teacher-Student variant: [4.2.3](#4.2.3)
- Explicit Estimator variant: [4.2.4](#4.2.4)
- Other GO2 methods: [4.2](#4.2)

For the base environment mechanics shared across all robots, see [4.1](#4.1).

---

## Overview

The `GO2` environment implements a standard PPO-based RL setup for training locomotion policies on the Unitree GO2 quadruped robot. It features:

- **12 degrees of freedom**: 3 joints per leg (hip, thigh, calf)
- **45-dimensional observation space**: Proprioceptive state without history stacking
- **No privileged observations**: Actor and critic receive identical observations
- **4096 parallel environments**: Standard parallel training setup
- **Curriculum learning**: Progressive command velocity ranges
- **Domain randomization**: Friction, mass, COM, PD gains, push forces

This environment serves as a foundation for more advanced variants and provides a clean baseline for comparison.

**Sources:** [legged_gym/envs/go2/go2_config.py:1-87](), [legged_gym/envs/go2/go2.py:1-134]()

---

## Class Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>(External Framework)"]
    LeggedRobot["LeggedRobot<br/>legged_gym/envs/base/legged_robot.py<br/>• step()<br/>• reset()<br/>• compute_observations()<br/>• compute_reward()"]
    GO2["GO2<br/>legged_gym/envs/go2/go2.py<br/>• _reset_dofs()<br/>• compute_observations()<br/>• _get_noise_scale_vec()<br/>• _reset_root_states()"]
    
    GO2Cfg["GO2Cfg<br/>legged_gym/envs/go2/go2_config.py<br/>• env: 4096 envs, 45 obs, 12 actions<br/>• rewards: 17+ components<br/>• commands: curriculum enabled<br/>• domain_rand: 7 types"]
    
    Go2FlatCommonCfg["Go2FlatCommonCfg<br/>legged_gym/envs/base/common_cfgs.py<br/>• terrain: flat plane<br/>• init_state: default pose<br/>• control: PD gains<br/>• asset: URDF path"]
    
    BaseTask --> LeggedRobot
    LeggedRobot --> GO2
    
    GO2Cfg -.configures.-> GO2
    Go2FlatCommonCfg -.inherited by.-> GO2Cfg
    
    style GO2 fill:#ffe1e1
    style GO2Cfg fill:#e1f5ff
```

**Sources:** [legged_gym/envs/go2/go2.py:16](), [legged_gym/envs/go2/go2_config.py:5-22]()

---

## Configuration Structure

The `GO2Cfg` class defines all environment parameters through nested configuration classes:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `env` | Environment setup | `num_envs=4096`, `num_observations=45`, `num_actions=12`, `num_privileged_obs=None` |
| `terrain` | Terrain generation | Inherited from `Go2FlatCommonCfg.terrain` (flat plane) |
| `init_state` | Initial robot pose | Inherited from `Go2FlatCommonCfg.init_state` |
| `control` | PD controller | Inherited from `Go2FlatCommonCfg.control` |
| `asset` | Robot model | Inherited from `Go2FlatCommonCfg.asset` (GO2 URDF) |
| `rewards` | Reward function | 17+ components with `only_positive_rewards=True` |
| `commands` | Command sampling | Velocity ranges with curriculum |
| `domain_rand` | Randomization | Friction, mass, COM, push forces |

**Sources:** [legged_gym/envs/go2/go2_config.py:5-75]()

### Environment Parameters

```python
# legged_gym/envs/go2/go2_config.py:7-11
class env( LeggedRobotCfg.env ):
    num_envs = 4096           # Parallel environments
    num_observations = 45     # 48 for sim-only, 45 for deployment
    num_privileged_obs = None # No asymmetric training
    num_actions = 12          # 3 joints × 4 legs
```

The observation count of 45 is optimized for deployment to real robots. The comment indicates that simulation-only training could use 48 dimensions (likely including additional proprioceptive state).

**Sources:** [legged_gym/envs/go2/go2_config.py:7-11]()

---

## Observation Space

The observation vector is constructed in `compute_observations()` with the following structure:

```mermaid
graph LR
    subgraph "Observation Construction"
        Commands["commands[:, :3]<br/>scaled by commands_scale<br/>3 dims"]
        Gravity["projected_gravity<br/>3 dims"]
        AngVel["base_ang_vel<br/>scaled by ang_vel<br/>3 dims"]
        DofPos["dof_pos - default_dof_pos<br/>scaled by dof_pos<br/>12 dims"]
        DofVel["dof_vel<br/>scaled by dof_vel<br/>12 dims"]
        Actions["actions<br/>12 dims"]
        
        Commands --> ObsBuf["obs_buf<br/>45 dims total"]
        Gravity --> ObsBuf
        AngVel --> ObsBuf
        DofPos --> ObsBuf
        DofVel --> ObsBuf
        Actions --> ObsBuf
        
        ObsBuf --> Noise["Add noise if enabled<br/>noise_scale_vec"]
        Noise --> FinalObs["Final observations"]
    end
```

**Sources:** [legged_gym/envs/go2/go2.py:40-65]()

### Observation Components

| Component | Dimensions | Scaling | Description |
|-----------|------------|---------|-------------|
| Commands | 3 | `commands_scale` | Linear velocity x,y and angular velocity yaw targets |
| Projected Gravity | 3 | None | Gravity vector in base frame (roll/pitch indicator) |
| Base Angular Velocity | 3 | `obs_scales.ang_vel` | Angular velocity in base frame |
| DOF Positions | 12 | `obs_scales.dof_pos` | Joint positions relative to default pose |
| DOF Velocities | 12 | `obs_scales.dof_vel` | Joint velocities |
| Previous Actions | 12 | None | Action from previous timestep |

**Total: 45 dimensions**

Optional height measurements can be appended if `cfg.terrain.measure_heights=True`, but this is disabled in the default configuration for deployment compatibility.

**Sources:** [legged_gym/envs/go2/go2.py:47-60]()

### Noise Injection

Observation noise is applied using `_get_noise_scale_vec()`:

```mermaid
graph TD
    NoiseVec["noise_vec = zeros_like(obs_buf)"]
    
    NoiseVec --> C["commands: 0.0<br/>(no noise)"]
    NoiseVec --> G["gravity: noise_scales.gravity × noise_level"]
    NoiseVec --> AV["ang_vel: noise_scales.ang_vel × noise_level"]
    NoiseVec --> DP["dof_pos: noise_scales.dof_pos × noise_level"]
    NoiseVec --> DV["dof_vel: noise_scales.dof_vel × noise_level"]
    NoiseVec --> A["actions: 0.0<br/>(no noise)"]
    
    C --> Apply["obs += (2 × rand - 1) × noise_vec"]
    G --> Apply
    AV --> Apply
    DP --> Apply
    DV --> Apply
    A --> Apply
```

Commands and previous actions are not noised, as they are known exactly. Sensor readings (gravity, velocities, positions) receive noise to improve sim-to-real transfer.

**Sources:** [legged_gym/envs/go2/go2.py:92-117]()

---

## Action Space

The GO2 robot uses **12 continuous actions**, one per joint:

| Leg | Hip Joint | Thigh Joint | Calf Joint |
|-----|-----------|-------------|------------|
| Front Right (FR) | Action[0] | Action[1] | Action[2] |
| Front Left (FL) | Action[3] | Action[4] | Action[5] |
| Rear Right (RR) | Action[6] | Action[7] | Action[8] |
| Rear Left (RL) | Action[9] | Action[10] | Action[11] |

Actions represent target joint positions, which are converted to torques using PD control (configured in `Go2FlatCommonCfg.control`). The control loop runs at the simulation frequency, typically 50 Hz.

**Sources:** [legged_gym/envs/go2/go2_config.py:11]()

---

## Reward Components

The reward function uses **17+ components** weighted by configurable scales:

```mermaid
graph TD
    subgraph "Tracking Rewards"
        T1["tracking_lin_vel: 1.0<br/>Follow linear velocity commands"]
        T2["tracking_ang_vel: 0.5<br/>Follow angular velocity commands"]
    end
    
    subgraph "Gait Quality"
        G1["feet_air_time: 1.0<br/>Encourage swing phase duration"]
        G2["foot_clearance: 0.5<br/>Lift feet during swing"]
    end
    
    subgraph "Constraint Penalties"
        C1["dof_pos_limits: -1.0<br/>Joint limit violations"]
        C2["collision: -1.0<br/>Link collisions"]
        C3["lin_vel_z: -0.5<br/>Vertical velocity penalty"]
        C4["orientation: -1.0<br/>Body tilt penalty"]
    end
    
    subgraph "Smoothness Penalties"
        S1["base_height: -2.0<br/>Deviate from target height"]
        S2["ang_vel_xy: -0.05<br/>Roll/pitch rates"]
        S3["dof_vel: -5e-4<br/>Joint velocities"]
        S4["dof_acc: -2e-7<br/>Joint accelerations"]
        S5["action_rate: -0.01<br/>Action changes"]
        S6["action_smoothness: -0.01<br/>Action smoothness"]
        S7["torques: -2e-4<br/>Motor torques"]
    end
    
    T1 --> Sum["Weighted Sum"]
    T2 --> Sum
    G1 --> Sum
    G2 --> Sum
    C1 --> Sum
    C2 --> Sum
    C3 --> Sum
    C4 --> Sum
    S1 --> Sum
    S2 --> Sum
    S3 --> Sum
    S4 --> Sum
    S5 --> Sum
    S6 --> Sum
    S7 --> Sum
    
    Sum --> Clip["only_positive_rewards=True<br/>Clip to [0, ∞)"]
    Clip --> FinalReward["Final Reward"]
```

**Sources:** [legged_gym/envs/go2/go2_config.py:23-49]()

### Key Reward Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `soft_dof_pos_limit` | 0.9 | Trigger joint limit penalty at 90% of range |
| `base_height_target` | 0.36 m | Desired body height above ground |
| `foot_clearance_target` | 0.05 m | Desired foot height during swing phase |
| `foot_height_offset` | 0.022 m | Foot coordinate origin above ground |
| `only_positive_rewards` | `True` | Clip negative total rewards to zero |

The `only_positive_rewards=True` setting means that episodes with poor performance receive zero reward rather than negative values, focusing learning on positive reinforcement.

**Sources:** [legged_gym/envs/go2/go2_config.py:24-29]()

---

## Command Curriculum

The environment progressively expands velocity command ranges based on tracking performance:

```python
# legged_gym/envs/go2/go2_config.py:51-61
class commands( LeggedRobotCfg.commands ):
    curriculum = True          # Enable curriculum
    max_curriculum = 1.0       # Maximum curriculum level
    num_commands = 4           # lin_vel_x, lin_vel_y, ang_vel_yaw, heading
    resampling_time = 10.0     # Command change interval [s]
    heading_command = True     # Compute ang_vel from heading error
    
    class ranges:
        lin_vel_x = [-0.5, 0.5]    # [m/s]
        lin_vel_y = [-1.0, 1.0]    # [m/s]
        ang_vel_yaw = [-1, 1]      # [rad/s]
        heading = [-3.14, 3.14]    # [rad]
```

The curriculum starts with smaller velocity ranges and expands them as the robot learns to track commands more accurately. The `heading_command=True` setting means angular velocity is computed from heading error rather than sampled directly.

**Sources:** [legged_gym/envs/go2/go2_config.py:51-61]()

---

## Domain Randomization

The GO2 environment applies 5 types of domain randomization to improve sim-to-real transfer:

| Randomization Type | Enabled | Range | Interval |
|-------------------|---------|-------|----------|
| Friction | ✓ | [0.5, 1.25] | Per-reset |
| Base Mass | ✓ | [-1.0, 1.0] kg | Per-reset |
| COM Displacement | ✓ | ±0.01 m (x,y,z) | Per-reset |
| Push Forces | ✓ | [0, 1.0] m/s | Every 15s |
| PD Gains | (inherited) | [0.8, 1.2]× | Per-reset |

**Sources:** [legged_gym/envs/go2/go2_config.py:63-74]()

### Push Robot Perturbations

```mermaid
graph LR
    Timer["push_interval_s = 15"]
    Timer --> Check{"Time to push?"}
    Check -->|Yes| Sample["Sample random velocity<br/>max_push_vel_xy = 1.0 m/s"]
    Check -->|No| Skip["No perturbation"]
    Sample --> Apply["Apply impulse to base"]
    Apply --> Reset["Reset timer"]
```

External push forces are applied as velocity impulses to the robot base every 15 seconds, simulating unexpected disturbances.

**Sources:** [legged_gym/envs/go2/go2_config.py:68-70]()

---

## Reset Behavior

The GO2 environment overrides two reset methods to customize initialization:

### DOF Reset

```mermaid
graph TD
    ResetDofs["_reset_dofs(env_ids)"]
    
    ResetDofs --> ZeroVel["dof_vel = zeros(len(env_ids), 12)"]
    ResetDofs --> InitPos["dof_pos = zeros(len(env_ids), 12)"]
    
    InitPos --> Hip["Hip joints [0,3,6,9]<br/>default + rand(-0.2, 0.2)"]
    InitPos --> Thigh["Thigh joints [1,4,7,10]<br/>default + rand(-0.4, 0.4)"]
    InitPos --> Calf["Calf joints [2,5,8,11]<br/>default + rand(-0.4, 0.4)"]
    
    Hip --> Set["simulator.reset_dofs()"]
    Thigh --> Set
    Calf --> Set
    ZeroVel --> Set
```

Joint positions are initialized near the default standing pose with random offsets:
- **Hip joints**: ±0.2 rad randomization
- **Thigh joints**: ±0.4 rad randomization  
- **Calf joints**: ±0.4 rad randomization

All joint velocities are initialized to zero.

**Sources:** [legged_gym/envs/go2/go2.py:17-37]()

### Root State Reset

```mermaid
graph TD
    ResetRoot["_reset_root_states(env_ids)"]
    
    ResetRoot --> Pos["base_pos = base_init_pos + env_origins"]
    Pos --> PosNoise["Add rand(-0.5, 0.5) to xy"]
    
    ResetRoot --> Quat["base_quat = base_init_quat"]
    ResetRoot --> LinVel["base_lin_vel = zeros(3)"]
    ResetRoot --> AngVel["base_ang_vel = zeros(3)"]
    
    PosNoise --> Set["simulator.reset_root_states()"]
    Quat --> Set
    LinVel --> Set
    AngVel --> Set
```

The base position is initialized at the environment origin with ±0.5 m randomization in x,y. The orientation is set to upright (default quaternion), and all velocities are zero.

**Sources:** [legged_gym/envs/go2/go2.py:119-134]()

---

## Training Configuration

The `GO2CfgPPO` class configures the PPO training algorithm:

```python
# legged_gym/envs/go2/go2_config.py:76-87
class GO2CfgPPO( LeggedRobotCfgPPO ):
    class runner:
        run_name = 'simple_rl'          # Base experiment name
        experiment_name = 'go2'          # Parent directory
        save_interval = 200              # Checkpoint every 200 iters
        max_iterations = 1500            # Total training iterations
```

The `run_name` is automatically suffixed with the simulator backend (`_genesis`, `_isaacgym`, or `_isaaclab`) to differentiate experiments.

Training outputs are saved to: `logs/go2/simple_rl_{simulator}/`

**Sources:** [legged_gym/envs/go2/go2_config.py:76-87]()

---

## Comparison with GO2 Variants

| Feature | Basic GO2 | GO2WTW | GO2TS | GO2EE |
|---------|-----------|--------|-------|-------|
| Base Class | `LeggedRobot` | `LeggedRobotTS` | `LeggedRobotTS` | `LeggedRobotEE` |
| Observations | 45 | 45 + 4 clock | 45 × 20 frames | 45 × 20 frames |
| Privileged Obs | None | 94 | 94 | 94 |
| Actions | 12 | 12 | 12 | 12 |
| Special Features | None | Periodic gait rewards | History encoder | State estimator |
| Estimator Labels | - | - | - | 24 dims |
| Gait Types | Free-form | 4 types (curriculum) | Free-form | Free-form |

The basic GO2 provides the simplest setup, suitable for:
- Baseline comparisons
- Initial prototyping
- Deployment with minimal inference overhead
- Testing new reward functions

For more advanced behaviors, see the specialized variants in [4.2](#4.2).

**Sources:** [legged_gym/envs/go2/go2_config.py:1-87](), [legged_gym/envs/go2/go2.py:1-134]()

---

## Usage Example

To train the basic GO2 environment:

```bash
python legged_gym/scripts/train.py --task=go2
```

To run a trained policy:

```bash
python legged_gym/scripts/play.py --task=go2 --load_run=<run_name>
```

For configuration customization and export instructions, see [5.1](#5.1) and [5.3](#5.3).

---

# Page: Walk These Ways (go2_wtw)

# Walk These Ways (go2_wtw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



The `GO2WTW` environment implements the Periodic Reward Framework from [Walk These Ways](https://arxiv.org/abs/2011.01387) for training the Unitree GO2 quadruped with parameterized gaits. It extends `LeggedRobot` by adding per-environment gait phase tracking (`phi`, `theta`), behavior parameter curriculum (gait period, foot clearance, base height, pitch), and periodic contact/swing rewards that enforce quadrupedal gait patterns (trot, pronk, pace, bound).

**Key components:**
- **Phase tracking**: `gait_time`, `phi`, `theta` buffers advance each step
- **Clock inputs**: 8-dim sinusoidal phase encoding in observation space
- **Behavior parameters**: 4 scalars (gait period, clearance, height, pitch) with curriculum
- **Periodic reward**: `_reward_quad_periodic_gait` penalizes foot contact/velocity based on phase

Related pages: Base GO2 ([4.2.1](#4.2.1)), Teacher-Student GO2 ([4.2.3](#4.2.3)), LeggedRobot lifecycle ([4.1](#4.1)).

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:1-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:1-118]()

---

## Class Structure and Registration

Task name: `"go2_wtw"`. Registered in `TASK_REGISTRY` via `@task_registry.register`.

**GO2WTW Class Hierarchy and Key Members**

```mermaid
classDiagram
    class LeggedRobot {
        +post_physics_step()
        +compute_observations()
        +reset_idx(env_ids)
        +_init_buffers()
        +_parse_cfg(cfg)
        +compute_reward()
        +check_termination()
    }
    class GO2WTW {
        <<Periodic Gait Tracking>>
        +theta: Tensor[N,4]
        +phi: Tensor[N,1]
        +gait_time: Tensor[N,1]
        +gait_period: Tensor[N,1]
        +clock_input: Tensor[N,8]
        +b_swing: Tensor[N,1]
        <<Behavior Parameters>>
        +base_height_target: Tensor[N,1]
        +foot_clearance_target: Tensor[N,1]
        +pitch_target: Tensor[N,1]
        +gait_period_range: List[2]
        +foot_clearance_target_range: List[2]
        +num_gaits: int
        <<History Buffers>>
        +obs_history: deque[frame_stack]
        +critic_history: deque[c_frame_stack]
        <<Lifecycle Overrides>>
        +post_physics_step()
        +compute_observations()
        +reset_idx(env_ids)
        <<Periodic Reward Framework>>
        +_calc_periodic_reward_obs()
        +_uniped_periodic_gait(foot_type)
        +_reward_quad_periodic_gait()
        <<Behavior Curriculum>>
        +_resample_behavior_params(env_ids)
        +_update_behavior_param_curriculum(env_ids)
        <<Additional Rewards>>
        +_reward_tracking_base_height()
        +_reward_tracking_orientation()
        +_reward_tracking_foot_clearance()
        +_reward_hip_pos()
    }
    class GO2WTWCfg {
        +env.num_single_obs=61
        +env.frame_stack=5
        +env.c_frame_stack=5
        +rewards.periodic_reward_framework
        +rewards.behavior_params_range
        +rewards.scales
        +domain_rand
        +commands
    }
    class GO2WTWCfgPPO {
        +runner.experiment_name="go2_wtw"
        +runner.run_name="wtw"
        +runner.max_iterations=5000
        +runner.save_interval=500
    }
    LeggedRobot <|-- GO2WTW
    LeggedRobotCfg <|-- GO2WTWCfg
    LeggedRobotCfgPPO <|-- GO2WTWCfgPPO
```

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:13-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-118]()

---

## Periodic Reward Framework

Each environment tracks a gait phase `phi ∈ [0, 1)` that cycles every `gait_period` seconds. Each leg has a phase offset `theta[i]` defining when it transitions between swing and stance.

### Gait Phase State Buffers

| Buffer | Shape | Init Value | Description |
|---|---|---|---|
| `gait_time` | `[N, 1]` | 0.0 | Elapsed time in current cycle (seconds) |
| `phi` | `[N, 1]` | 0.0 | Normalized phase `gait_time / gait_period` |
| `theta` | `[N, 4]` | `[0.0, 0.5, 0.5, 0.0]` | Per-leg offsets (FL, FR, RL, RR) for trot |
| `gait_period` | `[N, 1]` | mid-range | Cycle duration (seconds) |
| `clock_input` | `[N, 8]` | 0.0 | `[sin(φ_FL), sin(φ_FR), ..., cos(φ_FL), ...]` |
| `b_swing` | `[N, 1]` | `π` | Swing phase duration in radians (`0.5 × 2π`) |

Initialized in `_init_buffers()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:295-353]().

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:322-339]()

### Phase Advance and Clock Encoding

`gait_time` increments by `self.dt` each step. When `gait_time >= gait_period - dt/2`, it wraps to 0. This occurs in `post_physics_step()` after reward computation:

```python
self.gait_time += self.dt
is_over_limit = (self.gait_time >= (self.gait_period - self.dt / 2))
over_limit_indices = is_over_limit.nonzero(as_tuple=False).flatten()
self.gait_time[over_limit_indices] = 0.0
self.phi = self.gait_time / self.gait_period
```

Clock inputs are computed in `_calc_periodic_reward_obs()` after phase advance:

```python
for i in range(4):  # FL, FR, RL, RR
    self.clock_input[:, i] = torch.sin(2 * π * (self.phi + self.theta[:, i]))
    self.clock_input[:, i+4] = torch.cos(2 * π * (self.phi + self.theta[:, i]))
```

This creates an 8-dimensional sinusoidal encoding of each leg's effective phase `(phi + theta[i]) mod 1.0`.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:31-36](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:251-256]()

### Gait Patterns via Theta Offsets

Gait patterns are encoded in `theta` vectors. Config defines four patterns:

| Gait | `theta_fl_list[i]` | `theta_fr_list[i]` | `theta_rl_list[i]` | `theta_rr_list[i]` | Leg Pairing |
|------|-------------------|-------------------|-------------------|-------------------|-------------|
| Trot | 0.0 | 0.5 | 0.5 | 0.0 | Diagonal (FL+RR, FR+RL) |
| Pronk | 0.0 | 0.0 | 0.0 | 0.0 | All synchronized |
| Pace | 0.5 | 0.0 | 0.5 | 0.0 | Lateral (FL+RL, FR+RR) |
| Bound | 0.0 | 0.0 | 0.5 | 0.5 | Fore/hind (FL+FR, RL+RR) |

Gait selection happens in `_resample_behavior_params()`:

```python
selected_idx = torch.randint(0, self.num_gaits, (1,), device=self.device)
self.theta[env_ids, 0] = self.cfg.rewards.periodic_reward_framework.theta_fl_list[selected_idx]
# ... (repeat for FR, RL, RR)
```

`num_gaits` starts at 1 (trot only) and increments via curriculum up to 4. Pronk and bound gaits get `foot_clearance_target` clamped to minimum to avoid unrealistic clearance demands.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:62-66](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:204-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:374-375]()

---

## Step Execution Flow

`post_physics_step()` override interleaves phase advancement with the standard RL step cycle. Key detail: rewards use pre-advance phase; observations use post-advance phase (one-step lookahead).

**Function Call Sequence in `post_physics_step()`**

```mermaid
flowchart TD
    A["self.episode_length_buf += 1<br/>self.common_step_counter += 1"]
    B["self.simulator.post_physics_step()"]
    C["self._post_physics_step_callback()<br/>(calls _resample_behavior_params<br/>every resampling_time=5s)"]
    D["self.check_termination()"]
    E["self.compute_reward()<br/>(uses current phi, theta)"]
    F["self.gait_time += self.dt<br/>if gait_time >= gait_period:<br/>  gait_time = 0<br/>self.phi = gait_time / gait_period"]
    G["env_ids = self.reset_buf.nonzero()<br/>self.reset_idx(env_ids)<br/>(zeros gait_time, phi for reset envs)"]
    H["self._calc_periodic_reward_obs()<br/>(computes clock_input from phi)"]
    I["self.compute_observations()<br/>(stacks obs with clock_input)"]
    J["self.llast_actions = self.last_actions<br/>self.last_actions = self.actions"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Phase Timing**:
- Line 28: `compute_reward()` evaluates rewards using phase state from previous step
- Lines 31-36: Phase advances after rewards computed
- Line 40: `_calc_periodic_reward_obs()` computes clock from new phase
- Line 43: Observation includes updated clock

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:15-51]()

---

## Observation Space

Actor observation: `num_observations = 305` (61-dim single frame × 5 frames). Critic observation: `num_privileged_obs = 495` (99-dim × 5 frames).

### Actor Observation Construction (`compute_observations`)

Built in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:56-70]():

| Slice | Source | Dim | Noise |
|---|---|---|---|
| `[0:3]` | `self.commands[:, :3] * self.commands_scale` | 3 | ✗ |
| `[3:6]` | `self.simulator.projected_gravity` | 3 | ✓ |
| `[6:9]` | `self.simulator.base_ang_vel * self.obs_scales.ang_vel` | 3 | ✓ |
| `[9:21]` | `(self.simulator.dof_pos - default_dof_pos) * obs_scales.dof_pos` | 12 | ✓ |
| `[21:33]` | `self.simulator.dof_vel * self.obs_scales.dof_vel` | 12 | ✓ |
| `[33:45]` | `self.actions` (previous actions) | 12 | ✗ |
| `[45:53]` | `self.clock_input` (sin/cos of 4 leg phases) | 8 | ✗ |
| `[53]` | `self.gait_period` | 1 | ✗ |
| `[54]` | `self.base_height_target` | 1 | ✗ |
| `[55]` | `self.foot_clearance_target` | 1 | ✗ |
| `[56]` | `self.pitch_target` | 1 | ✗ |
| `[57:61]` | `self.theta` (FL, FR, RL, RR offsets) | 4 | ✗ |
| **Total** | | **61** | |

Noise vector (`_get_noise_scale_vec()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:265-293]()) zeros out commands, actions, and gait-related elements; applies `noise_level * noise_scales.*` to proprioceptive states.

Frame stacking via `deque`:
```python
self.obs_history.append(obs_now)  # obs_now has noise added
self.obs_buf = torch.cat([self.obs_history[i] for i in range(5)], dim=-1)
```

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-111](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:265-293](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:6-16]()

### Privileged Observation (Critic)

Critic buffer constructed in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:77-94](). Adds 38 privileged elements to the 61-dim base observation, then stacks 5 frames: `495 = 99 × 5`.

**Privileged Elements (38 total)**:

| Element | Source | Dim |
|---|---|---|
| Base linear velocity | `self.simulator.base_lin_vel * obs_scales.lin_vel` | 3 |
| Push velocity (xy) | `self.simulator._rand_push_vels[:, :2]` | 2 |
| Added mass | `self.simulator._added_base_mass` | 1 |
| Friction coefficient | `self.simulator._friction_values` | 1 |
| CoM bias | `self.simulator._base_com_bias` | 3 |
| PD gain scale (P) | `self.simulator._kp_scale` | 12 |
| PD gain scale (D) | `self.simulator._kd_scale` | 12 |
| Expected contact (per leg) | `self.exp_C_frc_fl/fr/rl/rr` | 4 |

`exp_C_frc_*` are computed in `_uniped_periodic_gait()` and stored as class attributes. They encode the expected foot contact state (−1 for swing, 0 for stance) based on current phase.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:77-94]()

---

## Behavior Parameters and Curriculum

Four scalar parameters randomize gait style and body posture. Included in observation space (indices 53-60) for policy conditioning.

### Parameter Ranges and Initialization

Parsed in `_parse_cfg()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]():

| Parameter | Config Range | Initial Sampling Range | Buffer |
|---|---|---|---|
| `gait_period` | [0.3, 0.6] s | [0.45, 0.45] s (midpoint) | `self.gait_period` |
| `foot_clearance_target` | [0.04, 0.12] m | [0.04, 0.04] m (min) | `self.foot_clearance_target` |
| `base_height_target` | [0.2, 0.34] m | [0.27, 0.27] m (midpoint) | `self.base_height_target` |
| `pitch_target` | [−0.3, 0.3] rad | [0.0, 0.0] (midpoint) | `self.pitch_target` |

**Resampling Schedule**:
1. **Episode reset**: `reset_idx() → _resample_behavior_params(env_ids)` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:125-126]()
2. **Mid-episode**: Every `resampling_time = 5.0` s via `_post_physics_step_callback()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:258-263]()

**Gait-specific constraints** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:212-218]():
- Pronk (theta = `[0, 0, 0, 0]`): `foot_clearance_target` clamped to minimum
- Bound (theta = `[0, 0, 0.5, 0.5]`): `foot_clearance_target` clamped to minimum

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]()

---

### Curriculum Progression

`_update_behavior_param_curriculum(env_ids)` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]() called when command curriculum triggers (every `max_episode_length` steps). Widens sampling ranges based on reward thresholds.

**Curriculum Update Logic**

```mermaid
flowchart TB
    A["mean_reward = episode_sums[env_ids] / max_episode_length"]
    
    A --> B{"mean_reward > 0.8 × scales.quad_periodic_gait?<br/>(threshold: 1.2)"}
    B -->|Yes| C["gait_period_range[0] -= 0.05 (≥ 0.3)<br/>gait_period_range[1] += 0.05 (≤ 0.6)<br/>num_gaits = min(num_gaits+1, 4)"]
    
    A --> D{"mean_reward > 0.9 × scales.tracking_base_height?<br/>(threshold: 0.54)"}
    D -->|Yes| E["base_height_target_range[0] -= 0.02 (≥ 0.2)<br/>base_height_target_range[1] += 0.02 (≤ 0.34)"]
    
    A --> F{"mean_reward > 0.8 × scales.tracking_foot_clearance?<br/>(threshold: 0.72)"}
    F -->|Yes| G["foot_clearance_target_range[0] -= 0.01 (≥ 0.04)<br/>foot_clearance_target_range[1] += 0.01 (≤ 0.12)"]
    
    A --> H{"mean_reward > 0.9 × scales.tracking_orientation?<br/>(threshold: 0.54)"}
    H -->|Yes| I["pitch_target_range[0] -= 0.05 (≥ -0.3)<br/>pitch_target_range[1] += 0.05 (≤ 0.3)"]
```

**Gait Unlock Sequence**: `num_gaits` starts at 1. As `quad_periodic_gait` reward threshold is met:
1. `num_gaits = 1`: Trot only
2. `num_gaits = 2`: Trot, Pronk
3. `num_gaits = 3`: Trot, Pronk, Pace
4. `num_gaits = 4`: All gaits (Trot, Pronk, Pace, Bound)

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:374-375]()

---

## Reward Functions

### `_reward_quad_periodic_gait` — Periodic Gait Enforcement

Sums per-leg penalties via `_uniped_periodic_gait(foot_type)`, then exponentiates. Scale: `1.5`.

**Per-Leg Computation in `_uniped_periodic_gait()`**

```mermaid
flowchart TD
    A["foot_type ∈ {FL, FR, RL, RR}"]
    A --> B["q_frc = ||contact_forces[foot]||<br/>q_spd = ||feet_vel[foot]||"]
    A --> C["phi_eff = (phi + theta[foot]) mod 1.0<br/>phi_eff *= 2π (radians)"]
    
    C --> D{"gait_function_type?"}
    
    D -->|step| E["if phi_eff ∈ [0, π):<br/>  exp_C_frc = -1, exp_C_spd = 0<br/>elif phi_eff ∈ [π, 2π):<br/>  exp_C_frc = 0, exp_C_spd = -1"]
    
    D -->|smooth| F["Use vonmises.cdf with kappa=20<br/>to compute soft indicators<br/>(complex logic in lines 415-448)"]
    
    E --> G["return exp_C_spd × q_spd + exp_C_frc × q_frc"]
    F --> G
    
    B --> G
    
    G --> H["_reward_quad_periodic_gait:<br/>sum all 4 legs, return exp(sum)"]
```

**Step Mode Logic** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:455-467]():
- Swing phase (`phi_eff ∈ [0, π)`): Penalize contact (`exp_C_frc = -1`), ignore velocity
- Stance phase (`phi_eff ∈ [π, 2π)`): Penalize velocity (`exp_C_spd = -1`), ignore contact

**Smooth Mode** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:415-454](): Uses von Mises CDF for soft phase boundaries, with implementation trick to match paper reward curve.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:377-484](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:56-59]()

### Additional Reward Functions

WTW-specific rewards defined in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:486-519]():

| Function | Formula | Scale | Config Param |
|---|---|---|---|
| `_reward_tracking_base_height` | `exp(-(base_height - target)² / σ²)` | 0.6 | `base_height_tracking_sigma = 0.01` |
| `_reward_tracking_orientation` | `exp(-(roll² + (pitch - target)²) / σ²)` | 0.6 | `euler_tracking_sigma = 0.1` |
| `_reward_tracking_foot_clearance` | `exp(-∑(∥v_xy∥ × (z - target)²) / σ²)` | 0.9 | `foot_clearance_tracking_sigma = 0.01` |
| `_reward_hip_pos` | `∑(hip_pos - default_hip_pos)²` | −1.0 | — |

**Foot clearance weighting**: Height error multiplied by `||feet_vel[:, :, :2]||` (horizontal speed norm) so penalty applies primarily during swing phase when foot is moving.

**Inherited rewards** from `LeggedRobot` [legged_gym/envs/base/legged_robot.py]():
- `_reward_tracking_lin_vel` (1.0)
- `_reward_tracking_ang_vel` (0.5)
- `_reward_dof_pos_limits` (−10.0)
- `_reward_collision` (−1.0)
- `_reward_action_rate` (−0.01)
- `_reward_lin_vel_z` (−0.5)
- `_reward_ang_vel_xy` (−0.05)
- `_reward_dof_vel` (−5e-4)
- `_reward_dof_acc` (−2e-7)
- `_reward_torques` (−2e-4)

Total of 17 reward components. Configured with `only_positive_rewards = True`, so negative totals are clipped to 0.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:486-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:26-54]()

---

## Configuration Reference

### `GO2WTWCfg.env`

| Parameter | Value | Description |
|---|---|---|
| `num_envs` | 4096 | Parallel environment count |
| `num_single_obs` | 61 | Single-frame observation size |
| `frame_stack` | 5 | Policy observation history frames |
| `num_observations` | 305 | Total actor input (`61 × 5`) |
| `single_num_privileged_obs` | 99 | Single-frame critic observation size |
| `c_frame_stack` | 5 | Critic observation history frames |
| `num_privileged_obs` | 495 | Total critic input (`99 × 5`) |
| `num_actions` | 12 | DOF targets |

### `GO2WTWCfg.rewards.periodic_reward_framework`

| Parameter | Value | Description |
|---|---|---|
| `gait_function_type` | `"step"` | Swing/stance indicator type |
| `kappa` | 20 | Von Mises concentration (smooth mode only) |
| `b_swing` | 0.5 | Fraction of cycle that is swing phase |
| `theta_fl_list` | `[0.0, 0.0, 0.5, 0.0]` | FL phase offsets for trot/pronk/pace/bound |
| `theta_fr_list` | `[0.5, 0.0, 0.0, 0.0]` | FR phase offsets |
| `theta_rl_list` | `[0.5, 0.0, 0.5, 0.5]` | RL phase offsets |
| `theta_rr_list` | `[0.0, 0.0, 0.0, 0.5]` | RR phase offsets |

### `GO2WTWCfg.rewards.behavior_params_range`

| Parameter | Value | Description |
|---|---|---|
| `resampling_time` | 5.0 s | Interval between mid-episode behavior param resampling |
| `gait_period_range` | [0.3, 0.6] s | Final range after full curriculum |
| `foot_clearance_target_range` | [0.04, 0.12] m | Final range after full curriculum |
| `base_height_target_range` | [0.2, 0.34] m | Final range after full curriculum |
| `pitch_target_range` | [−0.3, 0.3] rad | Final range after full curriculum |

### `GO2WTWCfg.domain_rand`

| Parameter | Value |
|---|---|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [−1.0, 1.0] kg |
| `max_push_vel_xy` | 1.0 m/s |
| `com_pos_*_range` | ±0.03 m |
| `kp_range` / `kd_range` | [0.8, 1.2] scale factors |

### `GO2WTWCfgPPO.runner`

| Parameter | Value |
|---|---|
| `experiment_name` | `"go2_wtw"` |
| `run_name` | `"wtw"` (+ simulator suffix) |
| `max_iterations` | 5000 |
| `save_interval` | 500 |

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-117]()

---

# Page: Teacher-Student (go2_ts)

# Teacher-Student (go2_ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_ts/go2_ts.py](legged_gym/envs/go2/go2_ts/go2_ts.py)
- [legged_gym/envs/go2/go2_ts/go2_ts_config.py](legged_gym/envs/go2/go2_ts/go2_ts_config.py)

</details>



This page documents the `Go2TS` environment and its associated `Go2TSCfg` / `Go2TSCfgPPO` configuration classes. The environment implements the Teacher-Student training paradigm for the Unitree Go2 quadruped, in which a privileged **teacher** encoder (trained with full state information) distills into a **student** history encoder (trained on stacked observations only). This page covers the observation construction, privileged information buffers, DOF reset logic, noise scaling, and reward functions specific to this environment.

For the PPO-TS training algorithm that consumes these buffers, see [Teacher-Student PPO (PPO_TS)](#5.2). For the base `LeggedRobot` lifecycle that `Go2TS` inherits, see [Base Environment (LeggedRobot)](#4.1). For the other Go2 variants, see [Go2 Environments](#4.2).

---

## Class Hierarchy

**Class hierarchy diagram: Go2TS**

```mermaid
graph TD
    BaseTask["BaseTask\n(legged_gym/envs/base/base_task.py)"]
    LeggedRobot["LeggedRobotTS\n(legged_gym/envs/base/legged_robot_ts.py)"]
    Go2TS["Go2TS\n(legged_gym/envs/go2/go2_ts/go2_ts.py)"]

    BaseTask --> LeggedRobot
    LeggedRobot --> Go2TS

    Go2TSCfg["Go2TSCfg\n(go2_ts_config.py)"]
    Go2TSCfgPPO["Go2TSCfgPPO\n(go2_ts_config.py)"]

    Go2TS -. "configured by" .-> Go2TSCfg
    Go2TS -. "trained by" .-> Go2TSCfgPPO
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:1-4](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-93]()

`Go2TS` overrides only the methods that differ from `LeggedRobotTS`: `compute_observations`, `_reset_dofs`, `_get_noise_scale_vec`, and four reward functions. All environment lifecycle logic (`step`, `reset_idx`, `post_physics_step`) is inherited.

---

## Observation Architecture

The teacher-student scheme requires three distinct buffers, assembled every step in `compute_observations`.

**Data flow diagram: compute_observations**

```mermaid
graph TD
    subgraph "Raw Simulator State"
        S1["commands[:, :3]"]
        S2["projected_gravity"]
        S3["base_ang_vel"]
        S4["dof_pos - default_dof_pos"]
        S5["dof_vel"]
        S6["actions"]
        S7["_friction_values, _added_base_mass\n_base_com_bias, _rand_push_vels\n_kp_scale, _kd_scale"]
        S8["base_lin_vel"]
        S9["link_contact_states"]
        S10["measured_heights"]
        S11["feet_pos[:,:,2]\nheight_around_feet\nnormal_vector_around_feet"]
    end

    obs_buf["obs_buf\n(45 dims)\nnoise added here"]
    dr_info["domain_randomization_info\n(31 dims)"]
    critic_obs["critic_obs per frame\n(172 dims)"]
    critic_obs_deque["critic_obs_deque\nmaxlen=c_frame_stack=5"]
    critic_obs_buf["critic_obs_buf\n(860 dims)"]
    obs_history_deque["obs_history_deque\nmaxlen=frame_stack=20"]
    obs_history["obs_history\n(900 dims)"]
    privileged_obs_buf["privileged_obs_buf\n(94 dims)"]

    S1 --> obs_buf
    S2 --> obs_buf
    S3 --> obs_buf
    S4 --> obs_buf
    S5 --> obs_buf
    S6 --> obs_buf

    S7 --> dr_info

    obs_buf --> critic_obs
    dr_info --> critic_obs
    S8 --> critic_obs
    S9 --> critic_obs
    S10 --> critic_obs

    critic_obs --> critic_obs_deque
    critic_obs_deque --> critic_obs_buf

    obs_buf --> obs_history_deque
    obs_history_deque --> obs_history

    dr_info --> privileged_obs_buf
    S11 --> privileged_obs_buf
    S8 --> privileged_obs_buf
    S9 --> privileged_obs_buf
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:5-84](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:6-21]()

---

### obs_buf (45 dims)

The base proprioceptive observation, assembled and then noise-augmented before being pushed to the history deque.

| Slice | Content | Dims |
|-------|---------|------|
| `[0:3]` | `commands[:, :3] * commands_scale` | 3 |
| `[3:6]` | `projected_gravity` | 3 |
| `[6:9]` | `base_ang_vel * obs_scales.ang_vel` | 3 |
| `[9:21]` | `(dof_pos - default_dof_pos) * obs_scales.dof_pos` | 12 |
| `[21:33]` | `dof_vel * obs_scales.dof_vel` | 12 |
| `[33:45]` | `actions` | 12 |

Gaussian noise (scaled by `noise_scale_vec`) is added only to `obs_buf`, **not** to `domain_randomization_info` or the critic-side buffers.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:6-56]()

---

### domain_randomization_info (31 dims)

A tensor of centered domain randomization parameters, used both in `critic_obs` and `privileged_obs_buf`.

| Field | Source property | Centering | Dims |
|-------|----------------|-----------|------|
| Friction | `_friction_values` | `friction_value_offset` | 1 |
| Added base mass | `_added_base_mass` | — | 1 |
| COM bias | `_base_com_bias` | — | 3 |
| Push velocities | `_rand_push_vels[:, :2]` | — | 2 |
| KP scale | `_kp_scale` | `kp_scale_offset` | 12 |
| KD scale | `_kd_scale` | `kd_scale_offset` | 12 |
| **Total** | | | **31** |

The offsets (`friction_value_offset`, `kp_scale_offset`) center the values around zero to reduce input magnitude.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:16-26]()

---

### critic_obs_buf (860 dims)

A stacked frame buffer fed to the critic network. Each frame is `single_critic_obs_len = 172` dims; `c_frame_stack = 5` frames are concatenated.

**Single critic frame (172 dims):**

| Slice | Content | Dims |
|-------|---------|------|
| obs_buf | Noisy proprioception | 45 |
| domain_randomization_info | DR parameters | 31 |
| base_lin_vel | `base_lin_vel * obs_scales.lin_vel` | 3 |
| link_contact_states | Thigh/calf/feet contacts (conditional) | 12 |
| measured_heights | Height map, clipped (conditional) | 81 |
| **Total** | | **172** |

The `critic_obs_deque` has `maxlen = c_frame_stack = 5`; appending and concatenating all frames produces the 860-dim `critic_obs_buf`.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:28-51](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:13-15]()

---

### obs_history (900 dims)

The student encoder input. After noise is applied to `obs_buf`, it is appended to `obs_history_deque` (`maxlen = frame_stack = 20`). All 20 frames are concatenated: `20 × 45 = 900` dims.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:58-64](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:10-11]()

---

### privileged_obs_buf (94 dims)

The teacher encoder input. Contains full state information not available to the deployed student.

| Content | Source | Dims |
|---------|--------|------|
| domain_randomization_info | DR parameters (centered) | 31 |
| Feet height above terrain | `feet_pos[:,:,2] - height_around_feet`, per foot × 9 pts, clipped ±1 | 36 |
| Terrain normal vectors | `normal_vector_around_feet`, 3 per foot | 12 |
| Base linear velocity | `base_lin_vel * obs_scales.lin_vel` | 3 |
| Link contact states | Thigh/calf/feet contacts (conditional) | 12 |
| **Total** | | **94** |

`num_latent_dims = num_privileged_obs = 94`: the privilege encoder output dimension is set to match the privileged observation size.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:66-84](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:8-12]()

---

## DOF Reset Logic

`_reset_dofs` applies joint-group-specific perturbations on episode reset, replacing the base class uniform perturbation.

| Joint group | Indices | Perturbation range |
|-------------|---------|-------------------|
| Hip (abduction) | `[0, 3, 6, 9]` | `default ± 0.2 rad` |
| Thigh | `[1, 4, 7, 10]` | `default ± 0.4 rad` |
| Calf | `[2, 5, 8, 11]` | `default ± 0.4 rad` |
| Velocities | all | `0` |

All values are drawn from a uniform distribution via `torch_rand_float`. After construction, `simulator.reset_dofs(env_ids, dof_pos, dof_vel)` applies the state.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:86-106]()

---

## Noise Scaling

`_get_noise_scale_vec` returns a vector of per-element noise magnitudes matching `obs_buf`. Applied as `obs_buf += (2 * rand - 1) * noise_scale_vec`.

| Slice | Noise | Formula |
|-------|-------|---------|
| `[0:3]` commands | 0 | — |
| `[3:6]` gravity | scaled | `noise_scales.gravity * noise_level` |
| `[6:9]` ang vel | scaled | `noise_scales.ang_vel * noise_level * obs_scales.ang_vel` |
| `[9:21]` DOF pos | scaled | `noise_scales.dof_pos * noise_level * obs_scales.dof_pos` |
| `[21:33]` DOF vel | scaled | `noise_scales.dof_vel * noise_level * obs_scales.dof_vel` |
| `[33:45]` actions | 0 | — |

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:108-131]()

---

## Reward Functions

`Go2TS` registers four reward functions beyond those inherited from `LeggedRobotTS`.

**Reward function diagram**

```mermaid
graph LR
    subgraph "Go2TS reward functions"
        R1["_reward_feet_air_time()"]
        R2["_reward_foot_clearance()"]
        R3["_reward_hip_pos()"]
        R4["_reward_thigh_pos()"]
    end
    subgraph "Inputs"
        C1["link_contact_forces\nfeet_indices"]
        C2["feet_vel, feet_pos\nheight_around_feet\nfoot_clearance_target\nfoot_height_offset"]
        C3["dof_pos, default_dof_pos\nhip_joint_indices=[0,3,6,9]"]
        C4["dof_pos, default_dof_pos\nthigh_joint_indices=[1,4,7,10]"]
    end
    C1 --> R1
    C2 --> R2
    C3 --> R3
    C4 --> R4
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:133-176]()

### `_reward_feet_air_time`

Rewards steps where feet stay in the air for more than 0.25 s before ground contact, scaled by whether the XY command is non-trivial (norm > 0.1).

- `contact`: `link_contact_forces[:, feet_indices, 2] > 1.0`
- `first_contact`: foot transitions from air to ground this step
- Reward per foot: `(feet_air_time - 0.25) * first_contact`
- `feet_air_time` resets to zero on contact

### `_reward_foot_clearance`

Penalizes deviation from a target foot height during swing, weighted by horizontal foot speed.

```
clearance_error = Σ_feet  vel_xy_norm * (feet_pos_z - terrain_mean_height - target - offset)²
reward = exp(-clearance_error / foot_clearance_tracking_sigma)
```

Uses `torch.mean(height_around_feet)` (not `max`) to avoid discontinuous reward jumps.

Parameters from config:
- `cfg.rewards.foot_clearance_target`
- `cfg.rewards.foot_height_offset`
- `cfg.rewards.foot_clearance_tracking_sigma`

### `_reward_hip_pos`

Returns the sum of squared errors of hip joints from their default positions. This is typically used as a **penalty** (negative scale in config).

```
error = Σ (dof_pos[:, [0,3,6,9]] - default_dof_pos[:, [0,3,6,9]])²
```

### `_reward_thigh_pos`

Same formulation as `_reward_hip_pos` but for thigh joints `[1, 4, 7, 10]`.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:133-176]()

---

## Configuration Reference

### `Go2TSCfg`

| Nested class | Source | Key overrides |
|---|---|---|
| `env` | `LeggedRobotTSCfg.env` | See buffer dimensions table below |
| `terrain` | `Go2RoughCommonCfg.terrain` | None (inherited) |
| `init_state` | `Go2RoughCommonCfg.init_state` | None (inherited) |
| `control` | `Go2RoughCommonCfg.control` | None (inherited) |
| `asset` | `Go2RoughCommonCfg.asset` | None (inherited) |
| `rewards` | `Go2RoughCommonCfg.rewards` | None (inherited scales) |
| `commands` | `LeggedRobotTSCfg.commands` | Curriculum, heading mode |
| `domain_rand` | `LeggedRobotTSCfg.domain_rand` | Enabled: friction, mass, push, COM, PD gain |

**Buffer dimension parameters (`env` class):**

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `num_observations` | 45 | Single-frame proprioception |
| `num_privileged_obs` | 94 | Teacher encoder input |
| `frame_stack` | 20 | History depth for student |
| `num_history_obs` | 900 | `45 × 20` – student encoder input |
| `num_latent_dims` | 94 | Encoder output size |
| `c_frame_stack` | 5 | Critic history depth |
| `single_critic_obs_len` | 172 | One critic frame: `45+31+81+12+3` |
| `num_critic_obs` | 860 | `5 × 172` – critic input |
| `num_actions` | 12 | 12 DOFs |

**Domain randomization (`domain_rand` class):**

| Parameter | Value |
|-----------|-------|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [-1.0, 1.0] kg |
| `push_robots` | True, every 10 s, max 1.0 m/s |
| `com_pos_*_range` | ±0.03 m |
| `kp_range / kd_range` | [0.8, 1.2] |
| `randomize_joint_armature/friction/damping` | False |

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:6-67]()

---

### `Go2TSCfgPPO`

| Nested class | Key parameter | Value |
|---|---|---|
| `policy` | `critic_hidden_dims` | [1024, 256, 128] |
| `policy` | `privilege_encoder_hidden_dims` | [256, 128] |
| `policy` | `history_encoder_type` | `"MLP"` (or `"TCN"`) |
| `policy` | `history_encoder_hidden_dims` | [256, 128] (MLP) |
| `policy` | `history_encoder_channel_dims` | [1, 1, 1, 1] (TCN) |
| `policy` | `history_encoder_dilation` | [1, 1, 2, 1] (TCN) |
| `policy` | `history_encoder_stride` | [1, 2, 1, 2] (TCN) |
| `policy` | `history_encoder_final_layer_dim` | 128 (TCN) |
| `policy` | `kernel_size` | 5 (TCN) |
| `algorithm` | `encoder_lr` | 2e-4 |
| `algorithm` | `num_encoder_epochs` | 2 |
| `runner` | `experiment_name` | `'go2_rough'` |
| `runner` | `max_iterations` | 3000 |
| `runner` | `save_interval` | 500 |

The `run_name` is appended with `'_genesis'`, `'_isaacgym'`, or `'_isaaclab'` depending on the active simulator backend.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:69-93]()

---

# Page: Explicit Estimator (go2_ee)

# Explicit Estimator (go2_ee)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_ee.py](legged_gym/envs/base/legged_robot_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee.py](legged_gym/envs/go2/go2_ee/go2_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee_config.py](legged_gym/envs/go2/go2_ee/go2_ee_config.py)
- [legged_gym/envs/tron1_pf/tron1_pf_config.py](legged_gym/envs/tron1_pf/tron1_pf_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf_config.py](legged_gym/envs/tron1_sf/tron1_sf_config.py)

</details>



## Purpose and Scope

This page documents the `go2_ee` environment and its associated training components. The Explicit Estimator (EE) approach trains an additional neural network — the **estimator** — alongside the standard actor-critic. The estimator takes a stack of recent proprioceptive observations as input and learns to predict a fixed set of privileged state quantities (e.g., base linear velocity, friction coefficient). At inference time, the actor relies solely on this estimated output and the observation history; no privileged information is accessed.

This page covers:
- The `Go2EECfg` and `Go2EECfgPPO` configuration classes
- The `estimator_features` and `estimator_labels` buffer design
- The `ActorCriticEE` module and how actor input is constructed
- The `PPO_EE` algorithm and `EERunner` training loop

For the base PPO algorithm and standard actor-critic, see [5.1](#5.1). For the Teacher-Student approach that uses an encoder-to-encoder distillation loss instead, see [4.2.3](#4.2.3) and [5.2](#5.2). For PPO_EE algorithm internals, see [5.3](#5.3).

---

## High-Level Architecture

**Diagram: go2_ee System Components**

```mermaid
graph TD
    subgraph "Environment (go2_ee)"
        obs["obs_buf\n(num_single_obs=45)"]
        hist["estimator_features\n(45 × 20 = 900)"]
        labels["estimator_labels\n(24 values)"]
        cobs["privileged_obs_buf\n(5 × 174 = 870)"]
    end

    subgraph "ActorCriticEE"
        EST["estimator\nMLP(900 → 256 → 128 → 24)"]
        ACT["actor\nMLP(924 → 256 → 256 → 12)"]
        CRI["critic\nMLP(870 → 1024 → 256 → 128 → 1)"]
    end

    subgraph "PPO_EE"
        RLOSS["RL Loss\n(surrogate + value)"]
        ELOSS["Estimator Loss\nMSE(estimated, labels)"]
    end

    hist -->|"input"| EST
    EST -->|"estimated labels"| ACT
    hist -->|"concatenated"| ACT
    cobs -->|"input"| CRI

    EST --> ELOSS
    labels -->|"target"| ELOSS
    ACT --> RLOSS
    CRI --> RLOSS
```

Sources: [legged_gym/envs/go2/go2_ee/go2_ee_config.py:1-84](), [rsl_rl/modules/actor_critic_ee.py:1-143](), [rsl_rl/runners/ee_runner.py:55-128]()

---

## Environment Class

The environment is implemented in `legged_gym/envs/go2/go2_ee/`, extending `LeggedRobotEE` (defined in `legged_gym/envs/base/`). The base `LeggedRobotEE` class extends `LeggedRobot` with the additional buffer management needed for the estimator.

### Key Observation Buffers

| Buffer | Tensor Shape | Description |
|---|---|---|
| `obs_buf` | `(N, 45)` | Current single-step proprioceptive observation |
| `estimator_features` | `(N, 900)` | Flattened observation history (20 frames × 45) |
| `estimator_labels` | `(N, 24)` | Ground-truth privileged quantities used as estimator supervision signal |
| `privileged_obs_buf` | `(N, 870)` | Stacked critic observations (5 frames × 174), contains privileged info |

`estimator_features` is the actor/estimator's only input at inference. `estimator_labels` provides training-time supervision. `privileged_obs_buf` is used by the critic only during training.

### `get_observations()` Return Convention

The EE environment's `get_observations()` returns a three-tuple:

```
(estimator_features, estimator_labels, privileged_obs)
```

This differs from the base `LeggedRobot`, which returns `(obs, privileged_obs)`. The `EERunner` unpacks this three-tuple in its `learn` loop [rsl_rl/runners/ee_runner.py:77-83]().

---

## Configuration: `Go2EECfg`

Defined in [legged_gym/envs/go2/go2_ee/go2_ee_config.py:5-65]().

### `env` Subclass

```
num_single_obs          = 45
frame_stack             = 20        # history length for estimator input
num_estimator_features  = 45 × 20 = 900
num_estimator_labels    = 24
c_frame_stack           = 5         # history length for critic input
single_critic_obs_len   = 45 + 31 + 81 + 17 = 174
num_privileged_obs      = 5 × 174 = 870
num_actions             = 12
```

`num_estimator_features` and `num_estimator_labels` are exposed as properties on the environment object and are read by `EERunner._init_agent_and_algo()` [rsl_rl/runners/ee_runner.py:56-68]() to construct `ActorCriticEE`.

### Terrain and Robot Settings

`Go2EECfg` inherits terrain, init_state, control, and asset settings from `Go2RoughCommonCfg` [legged_gym/envs/go2/go2_ee/go2_ee_config.py:20-27](). This means it trains on rough terrain with the standard Go2 robot parameters.

### Domain Randomization

[legged_gym/envs/go2/go2_ee/go2_ee_config.py:45-65]()

| Parameter | Value |
|---|---|
| `friction_range` | `[0.2, 1.7]` |
| `added_mass_range` | `[-1.0, 1.0]` kg |
| `push_interval_s` | 10 s |
| `max_push_vel_xy` | 1.0 m/s |
| `com_pos_*_range` | `[-0.03, 0.03]` m |
| `kp_range` | `[0.8, 1.2]` |
| `kd_range` | `[0.8, 1.2]` |
| Joint armature/friction/damping randomization | disabled |

---

## Configuration: `Go2EECfgPPO`

Defined in [legged_gym/envs/go2/go2_ee/go2_ee_config.py:67-83]().

### `policy` Subclass

| Parameter | Value | Notes |
|---|---|---|
| `critic_hidden_dims` | `[1024, 256, 128]` | Wider first layer due to large `num_privileged_obs` |
| `estimator_hidden_dims` | `[256, 128]` | Estimator MLP architecture |

Actor hidden dims are inherited from `LeggedRobotEECfgPPO` (default `[256, 256, 256]`).

### `algorithm` Subclass

| Parameter | Value | Notes |
|---|---|---|
| `estimator_lr` | `2e-4` | Separate learning rate for the estimator optimizer |
| `num_estimator_epochs` | `1` | Number of estimator update epochs per PPO update cycle |

### `runner` Subclass

| Parameter | Value |
|---|---|
| `run_name` | `"ee"` (suffix `_genesis`/`_isaacgym`/`_isaaclab` added based on `SIMULATOR`) |
| `experiment_name` | `"go2_rough"` |
| `save_interval` | 500 |
| `max_iterations` | 5000 |

---

## Training Components

### `ActorCriticEE`

Defined in [rsl_rl/modules/actor_critic_ee.py:13-142]().

**Diagram: ActorCriticEE Internal Data Flow**

```mermaid
flowchart LR
    EF["estimator_features\n(N, 900)"]
    CO["critic_observations\n(N, 870)"]

    subgraph "ActorCriticEE"
        EST["self.estimator\nLinear(900,256) → Linear(256,128) → Linear(128,24)"]
        CAT["torch.cat\n(features, estimated_labels)\n→ (N, 924)"]
        ACT["self.actor\nLinear(924,256) → ... → Linear(256,12)"]
        CRI["self.critic\nLinear(870,1024) → Linear(1024,256) → Linear(256,128) → Linear(128,1)"]
    end

    EF --> EST
    EST --> CAT
    EF --> CAT
    CAT --> ACT
    CO --> CRI

    ACT -->|"action distribution mean"| OUT1["actions"]
    CRI -->|"value"| OUT2["V(s)"]
```

Sources: [rsl_rl/modules/actor_critic_ee.py:13-83](), [rsl_rl/modules/actor_critic_ee.py:115-142]()

Key methods:

| Method | Inputs | Description |
|---|---|---|
| `update_distribution(estimator_features)` | `(N, 900)` | Runs estimator, concatenates output with features, feeds to actor, sets `self.distribution` |
| `act(estimator_features)` | `(N, 900)` | Samples from distribution |
| `act_inference(estimator_features)` | `(N, 900)` | Returns deterministic action mean (no sampling) |
| `evaluate(critic_observations)` | `(N, 870)` | Returns `V(s)` from critic MLP |

The actor's input dimension is `num_estimator_features + num_estimator_labels` = 900 + 24 = 924 [rsl_rl/modules/actor_critic_ee.py:35]().

---

### `EERunner`

Defined in [rsl_rl/runners/ee_runner.py:45-210](), extends `OnPolicyRunner`.

**Diagram: EERunner Training Loop**

```mermaid
sequenceDiagram
    participant ENV as "env (Go2EE)"
    participant ALG as "alg (PPO_EE)"
    participant AC as "actor_critic (ActorCriticEE)"

    Note over ENV,AC: Rollout collection (num_steps_per_env steps)
    ENV->>ENV: "get_observations()"
    ENV-->>ALG: "estimator_features, estimator_labels, privileged_obs"
    loop "for i in range(num_steps_per_env)"
        ALG->>AC: "act(estimator_features)"
        AC-->>ALG: "actions"
        ALG->>ENV: "step(actions)"
        ENV-->>ALG: "estimator_features, estimator_labels, privileged_obs, rewards, dones"
        ALG->>ALG: "process_env_step(rewards, dones, infos)"
    end

    Note over ENV,AC: Update
    ALG->>ALG: "compute_returns(critic_obs)"
    ALG->>ALG: "update()"
    ALG-->>ALG: "mean_value_loss, mean_surrogate_loss, mean_estimator_loss"
```

Sources: [rsl_rl/runners/ee_runner.py:75-138]()

The storage is initialized with shapes `[num_privileged_obs]`, `[num_estimator_features]`, `[num_estimator_labels]`, `[num_actions]` [rsl_rl/runners/ee_runner.py:71-73]().

Three scalar losses are logged to TensorBoard each iteration:

| TensorBoard Key | Source |
|---|---|
| `Loss/value_function` | Critic value loss |
| `Loss/surrogate` | PPO surrogate (clip) loss |
| `Loss/explicit estimation` | MSE between `estimator(features)` and `labels` |

---

## Comparison with Related Environments

| Aspect | go2_ee | go2_ts | go2_dreamwaq |
|---|---|---|---|
| Privileged info access at inference | None | None | None |
| History encoding strategy | Direct MLP estimator | History encoder + distillation | VAE encoder |
| Actor input | `[features ‖ estimated_labels]` | `[obs ‖ history_encoding]` | `[obs ‖ latent_z]` |
| Supervision signal for encoder/estimator | MSE vs ground-truth labels | MSE vs privileged encoder output | Reconstruction + KL + explicit estimation |
| Estimator output dimension | 24 (explicit quantities) | Latent space | Latent space + explicit dims |
| `num_estimator_features` config | 900 | — | — |

For the Teacher-Student architecture, see [4.2.3](#4.2.3) and [5.2](#5.2). For DreamWaQ, see [4.2.5](#4.2.5) and [5.4](#5.4).

---

## Inference Behavior

At deployment, only `act_inference(estimator_features)` is called [rsl_rl/modules/actor_critic_ee.py:135-142](). The flow is:

1. Maintain a rolling buffer of the last 20 single-step observations (the `estimator_features` tensor).
2. Pass the buffer through `self.estimator` to produce 24 estimated labels.
3. Concatenate features and estimated labels, pass through `self.actor` for actions.

The critic and `estimator_labels` ground-truth are not used at inference. The `PolicyExporterEE` wraps these two steps into an exportable TorchScript module; see [6.3](#6.3).

Sources: [rsl_rl/modules/actor_critic_ee.py:115-142](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:6-17]()

---

# Page: Constraints as Terminations (go2_cat)

# Constraints as Terminations (go2_cat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



## Purpose and Scope

This page documents the `Go2CaT` environment and its supporting `ConstraintManager` utility, which together implement the *Constraints as Terminations* (CaT) training method for the Unitree Go2 quadruped. CaT replaces explicit penalty reward terms for constraint violations with stochastic episode terminations whose probability scales with the magnitude of the violation.

This environment builds directly on the Teacher-Student architecture described in [4.2.3](#4.2.3). For details on the base observation structure, privileged observation buffers, and the PPO_TS training algorithm used alongside this environment, see [5.2](#5.2). For a description of the shared `LeggedRobotTS` base class, see [4.1](#4.1).

---

## Class and File Overview

| Symbol | File | Role |
|---|---|---|
| `Go2CaT` | `legged_gym/envs/go2/go2_cat/go2_cat.py` | Environment class; overrides `post_physics_step`, `compute_reward`, adds `compute_constraints_cat` |
| `Go2CaTCfg` | `legged_gym/envs/go2/go2_cat/go2_cat_config.py` | Configuration; extends `Go2TSCfg`; adds `constraints` nested class |
| `Go2CaTCfgPPO` | `legged_gym/envs/go2/go2_cat/go2_cat_config.py` | PPO configuration; mirrors `Go2TSCfgPPO` with CaT-specific run name |
| `ConstraintManager` | `legged_gym/utils/constraint_manager.py` | Stateful utility; converts per-step boolean/float violations into per-environment termination probabilities |

**Inheritance:**

```mermaid
graph TD
    LeggedRobot["LeggedRobot"]
    LeggedRobotTS["LeggedRobotTS"]
    Go2CaT["Go2CaT"]
    LeggedRobot --> LeggedRobotTS
    LeggedRobotTS --> Go2CaT
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:1-17]()

---

## Per-Step Control Flow

**Title: Go2CaT post_physics_step execution order**

```mermaid
flowchart TD
    A["post_physics_step()"]
    B["simulator.post_physics_step()"]
    C["_post_physics_step_callback()"]
    D["check_termination()"]
    E["compute_constraints_cat()"]
    F["compute_reward()"]
    G["reset_idx(env_ids)"]
    H["compute_observations()"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:106-133]()

The key insertion relative to the base class is that `compute_constraints_cat()` runs **between** `check_termination()` and `compute_reward()`, so that `self.cstr_prob` is populated before rewards are clipped.

---

## Constraint Classification

`compute_constraints_cat()` [legged_gym/envs/go2/go2_cat/go2_cat.py:135-215]() evaluates nine constraints, split into three categories that differ in their `max_p` ceiling passed to `ConstraintManager.add()`.

### Soft Constraints (`max_p = soft_p`, default 0.25)

| Name | Condition |
|---|---|
| `torque` | Any joint torque exceeds `torque_limits` |
| `dof_vel` | Any joint velocity exceeds `dof_vel_limits` |
| `action_rate` | Any `(action - last_action) / dt` exceeds `constraints.limits.action_rate` |
| `base_height` | Mean base height relative to terrain below `constraints.limits.min_base_height` |

### Hard Constraints (`max_p = 1.0`)

| Name | Condition |
|---|---|
| `collision` | Contact force on penalized links exceeds 10 N |
| `feet_stumble` | Horizontal contact force on any foot exceeds 4× its vertical component |
| `dof_pos` | Any DOF position is simultaneously below lower **and** above upper limit |
| `base_orientation` | `projected_gravity[:, 2]` exceeds `constraints.limits.max_projected_gravity` |

### Style Constraints (`max_p = soft_p`, default 0.25)

| Name | Condition |
|---|---|
| `stand_still` | Any DOF velocity exceeds 4.0 rad/s when command norm < 0.1 |

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:140-210]()

---

## ConstraintManager: Termination Probability Computation

**Title: ConstraintManager.add() data flow**

```mermaid
flowchart LR
    V["constraint tensor\n(num_envs, 1)"]
    CM["constraint_max = constraint.max(dim=0)"]
    RM["running_maxes[name]\n= tau * running_max + (1-tau) * constraint_max"]
    MASK["mask = constraint > 0.0"]
    PROB["probs[mask] = min_p + clamp(constraint / running_max) * (max_p - min_p)"]
    STORE["self.probs[name]"]

    V --> CM --> RM
    V --> MASK
    RM --> PROB
    MASK --> PROB
    PROB --> STORE
```

Sources: [legged_gym/utils/constraint_manager.py:23-65]()

### Key Methods

| Method | Signature | Description |
|---|---|---|
| `add` | `add(name, constraint, max_p)` | Registers a violation tensor; updates Polyak-averaged running maximum; writes per-env probability to `self.probs[name]` |
| `get_probs` | `get_probs() -> Tensor` | Concatenates all constraint probability tensors and returns element-wise maximum across constraints, shape `(num_envs,)` |
| `log_all` | `log_all(episode_sums)` | Writes binary violation indicators to `episode_sums` under keys `cstr_<name>` |
| `reset` | `reset()` | Clears `self.probs`; running maxima are **not** cleared (they are persistent across episodes) |

### Polyak-Averaged Running Maximum

```
running_max[name]_t = τ · running_max[name]_{t-1} + (1 − τ) · batch_max_t
```

Where `τ = cfg.constraints.tau_constraint` (default `0.95`). This acts as an exponential moving average of the worst-observed violation magnitude, used to normalise per-environment violations into `[0, 1]` before scaling to `[min_p, max_p]`.

Sources: [legged_gym/utils/constraint_manager.py:44-51]()

---

## Reward Clipping via `cstr_prob`

After all reward terms are summed in `compute_reward()`, the total reward is scaled by `(1 - cstr_prob)` and clipped to be non-negative:

```
rew_buf = clip(rew_buf * (1.0 - cstr_prob), min=0)
```

This means:
- An environment with no active constraint violations (`cstr_prob = 0`) receives its full reward.
- An environment violating a hard constraint (`cstr_prob = 1.0`) receives zero reward.
- Soft violations partially suppress the reward, proportional to their relative violation magnitude.

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:217-238]()

---

## Initialisation and Buffer Setup

`__init__` [legged_gym/envs/go2/go2_cat/go2_cat.py:12-17]() calls `_prepare_constraints()` only when `cfg.constraints.enable == "cat"`. The `init_done` flag guards `compute_constraints_cat()` so that it is a no-op during parent class initialisation.

`_prepare_constraints()` [legged_gym/envs/go2/go2_cat/go2_cat.py:242-245]() initialises:
- `self.constraint["soft_p"]` from `cfg.constraints.soft_p`
- `self.constraint_manager = ConstraintManager(tau=cfg.constraints.tau_constraint, min_p=0.0)`

`_init_buffers()` [legged_gym/envs/go2/go2_cat/go2_cat.py:247-250]() adds:
- `self.cstr_prob` — float tensor of shape `(num_envs,)`, initialised to zero

The mean `cstr_prob` is exported to `extras["episode"]["cstr_probs"]` inside `reset_idx()` [legged_gym/envs/go2/go2_cat/go2_cat.py:101-104]().

---

## Configuration Reference

### `Go2CaTCfg.constraints`

[legged_gym/envs/go2/go2_cat/go2_cat_config.py:28-36]()

| Parameter | Default | Description |
|---|---|---|
| `enable` | `"cat"` | Activates CaT path in `post_physics_step` and `compute_reward` |
| `tau_constraint` | `0.95` | Polyak decay rate for `running_maxes` in `ConstraintManager` |
| `soft_p` | `0.25` | Maximum termination probability for soft and style constraints |
| `limits.action_rate` | `100.0` | Threshold for `(Δaction / dt)` to trigger `action_rate` soft constraint |
| `limits.max_projected_gravity` | `-0.1` | `projected_gravity[:, 2]` above this value triggers `base_orientation` hard constraint |
| `limits.min_base_height` | `0.25` | Mean base height below this (in metres) triggers `base_height` soft constraint |

### `Go2CaTCfg.rewards.scales` (notable changes from `Go2TSCfg`)

[legged_gym/envs/go2/go2_cat/go2_cat_config.py:14-26]()

| Scale | Value | Notes |
|---|---|---|
| `dof_pos_limits` | `0.0` | Disabled; replaced by CaT `dof_pos` hard constraint |
| `collision` | `0.0` | Disabled; replaced by CaT `collision` hard constraint |
| `dof_pos_stand_still` | `0.0` | Disabled; replaced by CaT `stand_still` style constraint |
| `lin_vel_z` | `-1.0` | Retained as reward penalty |
| `orientation` | `-0.5` | Retained as reward penalty |
| `hip_pos` | `-0.2` | Retained |
| `foot_clearance` | `0.2` | Retained |

The pattern is clear: constraints that the CaT mechanism covers are zeroed out as reward terms to avoid double-penalisation.

---

## Observation Structure

`compute_observations()` [legged_gym/envs/go2/go2_cat/go2_cat.py:19-99]() builds the same actor observation buffer as `Go2TS` (45 elements: 3 commands + 3 gravity + 3 angular velocity + 12 DOF position + 12 DOF velocity + 12 actions). The critic and privileged observation buffers differ slightly:

**Title: Go2CaT observation buffer composition**

```mermaid
block-beta
    columns 1
    block:obs_buf["obs_buf (45)"]
        commands["commands[:, :3] (3)"]
        gravity["projected_gravity (3)"]
        ang_vel["base_ang_vel (3)"]
        dof_pos["dof_pos - default (12)"]
        dof_vel["dof_vel (12)"]
        actions["actions (12)"]
    end
    block:critic_obs["critic_obs_buf"]
        obs_ref["obs_buf (45)"]
        dr_info["domain_randomization_info (37 with armature/friction/damping)"]
        contact["link_contact_states (12, optional)"]
        heights["measured_heights (optional)"]
    end
    block:priv_obs["privileged_obs_buf"]
        dr_ref["domain_randomization_info"]
        height_feet["height_around_feet (flattened)"]
        normals["normal_vector_around_feet"]
        contact2["link_contact_states (optional)"]
    end
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:19-99]()

Note: `Go2CaT`'s `domain_randomization_info` extends the `Go2TS` version with three additional terms: `_joint_armature`, `_joint_friction`, and `_joint_damping` [legged_gym/envs/go2/go2_cat/go2_cat.py:30-43]().

---

## Debug Logging

When `cfg.env.debug_cstr_violation` is `True`, `compute_constraints_cat()` accumulates per-constraint violation counts in `self.cstr_violation` [legged_gym/envs/go2/go2_cat/go2_cat.py:181-193]().

Per-constraint episode-level violation rates are always written to `episode_sums` via `constraint_manager.log_all(self.episode_sums)` [legged_gym/envs/go2/go2_cat/go2_cat.py:212](), producing keys `cstr_torque`, `cstr_dof_vel`, `cstr_action_rate`, etc., which are visible in the training logger.

---

## Summary: CaT vs. Standard Reward Penalties

| Aspect | Standard penalty | CaT |
|---|---|---|
| Mechanism | Negative reward term with fixed scale | Stochastic termination probability |
| Constraint coverage | Baked into reward function | Explicit constraint classification |
| Hard constraint effect | Bounded by reward scale | Can fully suppress reward (`max_p=1.0`) |
| Soft constraint effect | Fixed penalty | Scales with violation magnitude relative to recent worst case |
| Running statistics | None | Polyak-averaged `running_maxes` in `ConstraintManager` |
| Reward modification | Additive | Multiplicative: `rew *= (1 - cstr_prob)` |

---

# Page: DreamWaQ (go2_dreamwaq)

# DreamWaQ (go2_dreamwaq)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



This page documents the `Go2Dreamwaq` environment and its configuration. It covers the observation buffer assembly, the latent-space design, reward functions, and DOF reset logic specific to this environment. For the matching RL algorithm and VAE training procedure (loss components, optimizers, update loop), see [PPO_DreamWaQ](#5.4). For the base environment class that `Go2Dreamwaq` extends, see [Base Environment (LeggedRobot)](#4.1). For a comparison of all Go2 variants, see [Go2 Environments](#4.2).

---

## Overview

DreamWaQ implements a hybrid implicit-explicit latent representation approach. The policy does not receive raw privileged information at inference time. Instead, a VAE encodes a rolling history of proprioceptive observations into:

- A **stochastic implicit latent** `z` (implicit, non-interpretable dynamics context)
- An **explicit estimate** `v` (e.g. base linear velocity, contact states, foot clearance)

The actor receives the current proprioceptive observation concatenated with `z` and `v`. The critic receives a stacked history of full privileged observations during training. This separation prevents the critic from seeing noisy actor observations mixed with privileged data.

**Key design distinction from Go2TS/Go2EE:** `privileged_obs_buf` and `obs_history` are explicitly kept separate — `privileged_obs_buf` feeds only the critic, while `obs_history` feeds only the VAE encoder.

---

## Class and File Map

**Environment class diagram**

```mermaid
classDiagram
    class "LeggedRobot" {
      +step()
      +reset_idx()
      +compute_reward()
    }
    class "LeggedRobotDreamwaq" {
      +obs_history_deque
      +critic_obs_deque
      +obs_history
      +privileged_obs_buf
      +next_state_buf
      +explicit_labels_buf
    }
    class "Go2Dreamwaq" {
      +compute_observations()
      +_reset_dofs()
      +_get_noise_scale_vec()
      +_reward_feet_air_time()
      +_reward_foot_clearance()
      +_reward_hip_pos()
    }
    "LeggedRobot" <|-- "LeggedRobotDreamwaq"
    "LeggedRobotDreamwaq" <|-- "Go2Dreamwaq"
```

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:1-10]()

---

**Training component relationships**

```mermaid
graph TD
    Go2Dreamwaq["Go2Dreamwaq\n(environment)"] -->|"obs_buf, obs_history\nprivileged_obs_buf\nnext_state_buf\nexplicit_labels_buf"| PPO_DreamWaQ["PPO_DreamWaQ\n(algorithm)"]
    PPO_DreamWaQ --> ActorCriticDreamWaQ["ActorCriticDreamWaQ\n(module)"]
    ActorCriticDreamWaQ --> VAE["VAE\n(encoder + decoder)"]
    ActorCriticDreamWaQ --> Actor["actor MLP"]
    ActorCriticDreamWaQ --> Critic["critic MLP"]
    PPO_DreamWaQ --> vae_optimizer["vae_optimizer\n(Adam, encoder_lr=2e-4)"]
    PPO_DreamWaQ --> rl_optimizer["optimizer\n(Adam, actor+critic)"]
    vae_optimizer --> VAE
    rl_optimizer --> Actor
    rl_optimizer --> Critic
```

Sources: [rsl_rl/algorithms/ppo_dreamwaq.py:43-100](), [rsl_rl/modules/actor_critic_dreamwaq.py:45-80]()

---

## Configuration

Configuration is split across two classes in [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py]():

### `Go2DreamwaqCfg` (environment config)

| Parameter | Value | Meaning |
|---|---|---|
| `num_envs` | 3000 | Parallel simulation environments |
| `num_actions` | 12 | DOF count |
| `num_observations` | 45 | Single proprioceptive observation length |
| `frame_stack` | 20 | Frames stacked for VAE input history |
| `num_history_obs` | 900 | `num_observations × frame_stack` |
| `num_latent_dims` | 16 | Size of implicit latent `z` |
| `num_explicit_dims` | 24 | Size of explicit estimate `v` (lin vel + contacts + foot height) |
| `num_decoder_output` | 45 | VAE reconstruction target length (= `num_observations`) |
| `c_frame_stack` | 5 | Frames stacked for critic privileged observations |
| `single_critic_obs_len` | 177 | Length of one critic obs frame (see breakdown below) |
| `num_privileged_obs` | 885 | `c_frame_stack × single_critic_obs_len` |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:6-22]()

### `Go2DreamwaqCfgPPO` (training config)

| Parameter | Value | Meaning |
|---|---|---|
| `critic_hidden_dims` | [1024, 256, 128] | Critic MLP layer sizes |
| `encoder_hidden_dims` | [256, 128] | VAE encoder hidden sizes |
| `decoder_hidden_dims` | [256, 128] | VAE decoder hidden sizes |
| `encoder_lr` | 2e-4 | Learning rate for `vae_optimizer` |
| `num_encoder_epochs` | 1 | VAE update passes per PPO iteration |
| `vae_kld_weight` | 2.0 | Weight of KL divergence term in VAE loss |
| `max_iterations` | 3000 | Total training iterations |
| `experiment_name` | `go2_rough` | Log directory group name |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:69-88]()

---

## Observation Buffers

`compute_observations()` in `Go2Dreamwaq` populates five distinct tensors each step. The diagram below maps each buffer to its consumer.

**Data flow through observation buffers**

```mermaid
graph LR
    sim["simulator state"] --> obs_buf["obs_buf\n45 dims"]
    obs_buf --> obs_history_deque["obs_history_deque\n(deque, maxlen=20)"]
    obs_history_deque --> obs_history["obs_history\n900 dims → VAE encoder"]
    sim --> critic_obs["critic_obs\n177 dims (single frame)"]
    critic_obs --> critic_obs_deque["critic_obs_deque\n(deque, maxlen=5)"]
    critic_obs_deque --> privileged_obs_buf["privileged_obs_buf\n885 dims → critic MLP"]
    sim --> next_state_buf["next_state_buf\n45 dims → VAE decoder target"]
    sim --> explicit_labels_buf["explicit_labels_buf\n24 dims → explicit estimation loss"]
```

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:7-88]()

### `obs_buf` — Proprioceptive Observation (45 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:8-16]().

| Slice | Content | Dims |
|---|---|---|
| `[0:3]` | velocity commands × `commands_scale` | 3 |
| `[3:6]` | `projected_gravity` | 3 |
| `[6:9]` | `base_ang_vel` × `ang_vel` scale | 3 |
| `[9:21]` | `dof_pos - default_dof_pos` × `dof_pos` scale | 12 |
| `[21:33]` | `dof_vel` × `dof_vel` scale | 12 |
| `[33:45]` | `actions` (previous) | 12 |

Gaussian noise is added to this buffer if `cfg.noise.add_noise` is set. The noise scale vector is constructed by `_get_noise_scale_vec()` at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:112-135]() — commands and previous actions are zero-noise slots.

### `critic_obs` — Privileged Single-Frame Observation (177 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:30-55]().

| Content | Dims |
|---|---|
| `base_lin_vel` × `lin_vel` scale | 3 |
| `obs_buf` | 45 |
| `domain_randomization_info` | 31 |
| `link_contact_states` (if `obtain_link_contact_states`) | 17 |
| measured terrain heights (if `measure_heights`) | 81 |

`domain_randomization_info` is a 31-dim concatenation of:

| Field | Dims |
|---|---|
| `_friction_values - friction_value_offset` | 1 |
| `_added_base_mass` | 1 |
| `_base_com_bias` | 3 |
| `_rand_push_vels[:, :2]` | 2 |
| `_kp_scale - kp_scale_offset` | 12 |
| `_kd_scale - kd_scale_offset` | 12 |

The stacked `privileged_obs_buf` = concatenation of `critic_obs_deque` over 5 frames (= 885 dims). This is passed to the critic MLP only; the actor never sees it directly.

### `obs_history` — VAE Input (900 dims)

Built from `obs_history_deque` (a `deque` of max length 20) by concatenating all frames at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:62-68](). The deque is populated **after** noise is added to `obs_buf`, so the history the VAE sees is realistic (noisy) history.

### `next_state_buf` — VAE Reconstruction Target (45 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:71-79](). Structure mirrors `obs_buf` except actions are scaled by `cfg.control.action_scale` rather than raw. This represents the state the robot is transitioning into, used as the reconstruction target for the VAE decoder.

### `explicit_labels_buf` — Explicit Estimation Labels (24 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:82-88]().

| Content | Dims |
|---|---|
| `base_lin_vel` × `lin_vel` scale × 0.5 | 3 |
| `link_contact_states` (hips, thighs, calves, feet, base) | 17 |
| foot height above terrain (clipped ±1) | 4 |

This 24-dim vector matches `num_explicit_dims = 24`. The VAE's explicit head `v` is trained to reproduce these labels via MSE loss.

---

## VAE Latent-Space Architecture

The `VAE` class at [rsl_rl/modules/vae.py:7-101]() takes `obs_history` (900 dims) as input and produces two distinct latent outputs.

**VAE internal data flow**

```mermaid
graph TD
    obs_history["obs_history\n900 dims"] --> encoder["encoder MLP\n900 → 256 → 128 → 80"]
    encoder --> latent_mu["latent_mu Linear\n80 → 16"]
    encoder --> latent_var["latent_var Linear+Hardtanh\n80 → 16"]
    encoder --> vel_mu["vel_mu Linear\n80 → 24"]
    encoder --> vel_var["vel_var Linear+Hardtanh\n80 → 24"]
    latent_mu --> reparamz["reparameterize → z\n16 dims"]
    latent_var --> reparamz
    vel_mu --> reparamv["reparameterize → v\n24 dims"]
    vel_var --> reparamv
    reparamz --> decoder_in["cat z+v\n40 dims"]
    reparamv --> decoder_in
    decoder_in --> decoder["decoder MLP\n40 → 256 → 128 → 45"]
    decoder --> next_state_pred["next_state prediction\n45 dims"]
```

The encoder's final hidden layer outputs 80 dims: `num_latent_dims*2 + num_explicit_dims*2 = 32 + 48`. These feed four separate linear heads (mu/var for each distribution).

At inference, `VAE.inference()` returns `cat(latent_mu, vel_mu)` (16 + 24 = 40 dims) — the mean of both distributions without sampling. At training, `VAE.sample()` uses the reparameterization trick.

The actor receives `cat(obs_buf, z, v)` = 45 + 16 + 24 = 85 dims.

Sources: [rsl_rl/modules/vae.py:7-101](), [rsl_rl/modules/actor_critic_dreamwaq.py:68-79]()

---

## DOF Reset

`_reset_dofs()` at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:90-110]() applies joint-group-specific randomization ranges:

| Joint group | Indices | Randomization range |
|---|---|---|
| Hip (abduction/adduction) | 0, 3, 6, 9 | default ± 0.2 rad |
| Thigh (hip flexion) | 1, 4, 7, 10 | default ± 0.4 rad |
| Calf (knee) | 2, 5, 8, 11 | default ± 0.4 rad |

All DOF velocities are initialized to zero.

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:90-110]()

---

## Reward Functions

`Go2Dreamwaq` defines three reward functions in addition to any inherited from `LeggedRobot`. All reward function names prefixed with `_reward_` are automatically registered.

### `_reward_feet_air_time`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:137-147]()

Rewards long swing phases. Contact is determined from `link_contact_forces` z-component > 1 N on foot links. A reward of `(air_time - 0.25)` is granted on first ground contact. Zero-velocity commands suppress the reward via a norm threshold of 0.1 m/s.

### `_reward_foot_clearance`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:149-163]()

Encourages each foot to reach a target clearance height during swing. The penalty is:

```
clearance_error = Σ( |feet_vel_xy| × (feet_z - terrain_mean_z - target - foot_height_offset)² )
reward = exp(-clearance_error / foot_clearance_tracking_sigma)
```

Using `mean(height_around_feet)` (instead of `max`) avoids reward spikes at terrain transitions.

### `_reward_hip_pos`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:165-172]()

Returns the sum-of-squares deviation of hip joints (indices 0, 3, 6, 9) from their default positions. Used as a **penalty** (negative scale) to discourage splayed hip postures.

```
error = Σ( (dof_pos[hip_indices] - default_dof_pos[hip_indices])² )
```

---

## Domain Randomization

The `domain_rand` class in `Go2DreamwaqCfg` matches the standard Go2 rough terrain configuration:

| Parameter | Value |
|---|---|
| `randomize_friction` | True, range [0.2, 1.7] |
| `randomize_base_mass` | True, range [-1, 1] kg |
| `push_robots` | True, every 10 s, max 1.0 m/s |
| `randomize_com_displacement` | True, ±0.03 m per axis |
| `randomize_pd_gain` | True, kp/kd scale [0.8, 1.2] |
| `randomize_joint_armature` | False |
| `randomize_joint_friction` | False |
| `randomize_joint_damping` | False |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:47-67]()

---

## Summary: Buffer Roles at Training vs. Inference

| Buffer | Size | Training role | Inference role |
|---|---|---|---|
| `obs_buf` | 45 | Actor input + added to deque | Actor input |
| `obs_history` | 900 | VAE encoder input | VAE encoder input |
| `privileged_obs_buf` | 885 | Critic input | Not used |
| `next_state_buf` | 45 | VAE decoder reconstruction target | Not used |
| `explicit_labels_buf` | 24 | Explicit estimation MSE target | Not used |

The VAE loss comprises three terms controlled by `PPO_DreamWaQ._compute_vae_loss()` at [rsl_rl/algorithms/ppo_dreamwaq.py:221-234]():
1. `explicit_estimation_loss` — MSE between `v` and `explicit_labels_buf`
2. `reconstruction_loss` — MSE between decoded output and `next_state_buf`
3. `kld_loss` — KL divergence of the implicit latent, weighted by `vae_kld_weight = 2.0`

---

# Page: Concurrent Teacher-Student (go2_cts)

# Concurrent Teacher-Student (go2_cts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



This page documents the `Go2CTS` environment and its associated training components. CTS (Concurrent Teacher-Student) is a training paradigm where teacher and student environments run **within the same simulation simultaneously**: teacher environments use privileged observations to drive a `privilege_encoder`, while student environments use time-stacked observation history to drive a `history_encoder` that is trained to imitate the teacher's encoder output.

For the underlying PPO_CTS algorithm and neural network architecture, see [PPO_CTS](#5.5). For the standard Teacher-Student setup (which does not run teachers and students concurrently in the same simulation), see [go2_ts](#4.2.3).

---

## Environment–Algorithm Overview

**Diagram: CTS System Components**

```mermaid
graph TD
    subgraph sim["Single Simulation (4096 envs)"]
        T["Teacher Envs\n[0 : num_teacher)"]
        S["Student Envs\n[num_teacher : num_envs)"]
    end

    subgraph obs["Observations"]
        T --> privobs["privileged_obs_buf\n(94-dim)"]
        T --> obsT["obs_buf\n(45-dim)"]
        S --> obsS["obs_buf\n(45-dim)"]
        S --> hist["obs_history\n(frame_stack * 45 = 900-dim)"]
    end

    subgraph nets["ActorCriticCTS"]
        privobs --> pe["privilege_encoder"]
        hist --> he["history_encoder"]
        pe --> actorT["actor (teacher path)"]
        he --> actorS["actor (student path)"]
        pe --> |"MSE target"| he
    end

    subgraph critic["Shared Critic"]
        critobs["critic_obs_buf\n(c_frame_stack * single_critic_obs_len)"]
        critobs --> critic_net["critic network"]
    end

    T --> critobs
    S --> critobs
```

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:1-92](), [rsl_rl/algorithms/ppo_cts.py:110-135]()

---

## Configuration (`Go2CTSCfg` / `Go2CTSCfgPPO`)

### Environment Split

The most important configuration choice in CTS is the `num_teacher` parameter, which divides the environment pool into two contiguous segments.

| Parameter | Value | Meaning |
|---|---|---|
| `num_envs` | 4096 | Total number of parallel environments |
| `num_teacher` | `num_envs // 4 * 3` = 3072 | Teacher environments (indices 0–3071) |
| Student count | `num_envs - num_teacher` = 1024 | Student environments (indices 3072–4095) |

The 75/25 teacher/student split is defined in [legged_gym/envs/go2/go2_cts/go2_cts_config.py:7-8]().

### Observation Dimensions

| Buffer | Dimension | Formula |
|---|---|---|
| `num_observations` | 45 | Actor input per step |
| `num_privileged_obs` | 94 | Privileged encoder input |
| `frame_stack` | 20 | Steps of observation history for student |
| `num_history_obs` | 900 | `num_observations * frame_stack` |
| `num_latent_dims` | 94 | Matches `num_privileged_obs` |
| `single_critic_obs_len` | 172 | `45 + 31 + 81 + 12 + 3` |
| `c_frame_stack` | 5 | Steps of critic observation history |
| `num_critic_obs` | 860 | `c_frame_stack * single_critic_obs_len` |
| `num_actions` | 12 | DOF count |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:6-17]()

### Domain Randomization

Enabled randomizations in `Go2CTSCfg.domain_rand`:

| Parameter | Range |
|---|---|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [−1.0, 1.0] kg |
| `com_pos_{x,y,z}_range` | [−0.03, 0.03] m |
| `kp_range` | [0.8, 1.2] |
| `kd_range` | [0.8, 1.2] |
| `max_push_vel_xy` | 1.0 m/s, every 10 s |

Joint armature, stiffness, and damping randomization are disabled by default.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:43-63]()

### PPO Configuration

| Parameter | Value |
|---|---|
| `critic_hidden_dims` | [1024, 256, 128] |
| `privilege_encoder_hidden_dims` | [256, 128] |
| `history_encoder_hidden_dims` | [256, 128] |
| `encoder_lr` | 5e-4 |
| `num_encoder_epochs` | 1 |
| `max_iterations` | 5000 |
| `save_interval` | 500 |
| `experiment_name` | `go2_rough` |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:65-83]()

---

## Observation Construction (`compute_observations`)

**Diagram: Buffer Assembly in `Go2CTS.compute_observations`**

```mermaid
flowchart LR
    subgraph actor["obs_buf (45-dim)"]
        cmd["commands[:,:3] * scale (3)"]
        grav["projected_gravity (3)"]
        angv["base_ang_vel * scale (3)"]
        dofp["dof_pos - default (12)"]
        dofv["dof_vel * scale (12)"]
        act["actions (12)"]
    end

    subgraph dr["domain_randomization_info (31)"]
        fric["_friction_values - offset (1)"]
        mass["_added_base_mass (1)"]
        com["_base_com_bias (3)"]
        push["_rand_push_vels[:,:2] (2)"]
        kp["_kp_scale - offset (12)"]
        kd["_kd_scale - offset (12)"]
    end

    subgraph critic_obs["critic_obs (172/step)"]
        obs_buf_c["obs_buf (45)"]
        dr_c["domain_randomization_info (31)"]
        linv["base_lin_vel * scale (3)"]
        contacts["link_contact_states (12)"]
        heights["measured_heights (81)"]
    end

    subgraph priv["privileged_obs_buf (94)"]
        dr_p["domain_randomization_info (34+)"]
        haf["height_around_feet.flatten (36)"]
        nav["normal_vector_around_feet (12)"]
        linvp["base_lin_vel * scale (3)"]
        cs["link_contact_states (12)"]
    end

    actor --> |"noise added"| obs_history_deque["obs_history_deque (maxlen=20)"]
    obs_history_deque --> obs_history["obs_history (900-dim)"]
    critic_obs --> critic_obs_deque["critic_obs_deque (maxlen=5)"]
    critic_obs_deque --> critic_obs_buf["critic_obs_buf (860-dim)"]
```

The method in [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91]() constructs four distinct buffers:

1. **`obs_buf`** (45-dim): Noisy proprioceptive actor observation, pushed into `obs_history_deque`.
2. **`obs_history`** (900-dim): Concatenation of the last 20 `obs_buf` entries, used by the student's `history_encoder`.
3. **`critic_obs_buf`** (860-dim): Concatenation of the last 5 critic observations, used by the shared critic.
4. **`privileged_obs_buf`** (94-dim): Used by the teacher's `privilege_encoder` and as the supervision target for `history_encoder`.

The `domain_randomization_info` tensor (31-dim) appears both in `obs_buf` (as privileged signal in critic path) and inside `privileged_obs_buf`.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91]()

---

## DOF Reset Logic (`_reset_dofs`)

Unlike the base environment which uses a uniform random perturbation, `Go2CTS._reset_dofs` applies **per-joint-group** perturbation ranges:

| Joint Group | Indices | Perturbation |
|---|---|---|
| Hip (abduction) | 0, 3, 6, 9 | ±0.2 rad around default |
| Thigh | 1, 4, 7, 10 | ±0.4 rad around default |
| Calf | 2, 5, 8, 11 | ±0.4 rad around default |

DOF velocities are reset to zero.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:101-121]()

---

## Noise Scale Vector (`_get_noise_scale_vec`)

Noise is applied to `obs_buf` only (not `privileged_obs_buf`), reflecting the realistic sensor degradation a deployed student would experience.

| Slice | Indices | Noise Scale |
|---|---|---|
| Commands | 0–2 | 0.0 (no noise) |
| Projected gravity | 3–5 | `gravity * noise_level` |
| Angular velocity | 6–8 | `ang_vel * noise_level * obs_scale` |
| DOF position | 9–20 | `dof_pos * noise_level * obs_scale` |
| DOF velocity | 21–32 | `dof_vel * noise_level * obs_scale` |
| Previous actions | 33–44 | 0.0 (no noise) |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:123-146]()

---

## Terrain Curriculum Tracking (`reset_idx`)

`Go2CTS.reset_idx` calls `super().reset_idx(env_ids)` and then logs separate terrain level statistics for each subset:

```
extras["episode"]["teacher_terrain_level"] = mean(terrain_levels[0 : num_teacher])
extras["episode"]["student_terrain_level"]  = mean(terrain_levels[num_teacher :])
```

This allows TensorBoard or the runner to monitor whether teacher and student environments are progressing through the terrain curriculum at comparable rates.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:93-99]()

---

## Reward Functions

`Go2CTS` defines three reward functions beyond those inherited from `LeggedRobotCTS`.

### `_reward_feet_air_time`

Encourages long stepping. Rewards each foot on its **first ground contact** after being airborne, scaled by `(air_time − 0.25)`. No reward is given when the command norm is below 0.1 m/s.

[legged_gym/envs/go2/go2_cts/go2_cts.py:148-158]()

### `_reward_foot_clearance`

Penalizes deviation of foot height from a target clearance during swing phase, weighted by the foot's horizontal velocity:

```
clearance_error = Σ_feet( |v_xy| · (foot_z − terrain_height − target − offset)² )
reward = exp(−clearance_error / sigma)
```

Uses `height_around_feet` (per-foot terrain height map) rather than a global height estimate. Configuration parameters `foot_clearance_target`, `foot_height_offset`, and `foot_clearance_tracking_sigma` are read from `cfg.rewards`.

[legged_gym/envs/go2/go2_cts/go2_cts.py:160-174]()

### `_reward_hip_pos`

Returns the **sum of squared errors** between current and default hip joint positions (indices 0, 3, 6, 9). This is a penalty term (used with a negative reward scale in `cfg.rewards.scales`).

[legged_gym/envs/go2/go2_cts/go2_cts.py:176-183]()

---

## Training Algorithm (`PPO_CTS`)

### Action Selection (`act`)

During rollout collection, teacher and student environments use different actor paths:

```
teacher_actions = actor_critic.act(obs[:num_teacher],  None,                         privileged_obs[:num_teacher],  act_type='teacher')
student_actions = actor_critic.act(obs[num_teacher:],  obs_history[num_teacher:],    None,                          act_type='student')
```

The shared critic evaluates the full `critic_obs` for value estimation across all environments.

Sources: [rsl_rl/algorithms/ppo_cts.py:110-135]()

### Update Loop

The update in `PPO_CTS.update` runs in two phases:

**Diagram: PPO_CTS Update Phases**

```mermaid
sequenceDiagram
    participant G as "mini_batch_generator"
    participant RL as "_compute_rl_loss"
    participant OPT as "optimizer (rl_params)"
    participant ENC as "_compute_encoder_loss"
    participant EOPT as "history_encoder_optimizer"

    loop "Phase 1: RL Update"
        G->>RL: "teacher + student batches"
        RL->>RL: "teacher surrogate loss"
        RL->>RL: "student surrogate loss"
        RL->>RL: "value loss (shared critic)"
        RL->>OPT: "backward + clip + step"
    end

    loop "Phase 2: Encoder Update (num_encoder_epochs times)"
        G->>ENC: "student_obs_histories, student_privileged_obs"
        ENC->>ENC: "MSE(history_encoder(hist), privilege_encoder(priv).detach())"
        ENC->>EOPT: "backward + clip + step"
    end
```

Sources: [rsl_rl/algorithms/ppo_cts.py:137-191]()

### Optimizer Separation

| Optimizer | Parameters | Loss |
|---|---|---|
| `optimizer` | `actor`, `critic`, `privilege_encoder`, `std` | RL (surrogate + value + entropy) |
| `history_encoder_optimizer` | `history_encoder` | MSE encoder reconstruction |

The `history_encoder` is explicitly excluded from the RL optimizer, so gradient flow from the RL loss cannot corrupt the student encoder.

Sources: [rsl_rl/algorithms/ppo_cts.py:95-101]()

### Advantage Computation (`RolloutStorageCTS.compute_returns`)

`RolloutStorageCTS` computes **two separate GAE advantage sequences**: one for teacher environments and one for student environments. Each is independently normalized (zero mean, unit variance).

```
teacher_advantages = returns[:, 0:num_teacher] - values[:, 0:num_teacher]
student_advantages = returns[:, num_teacher:]  - values[:, num_teacher:]
```

Sources: [rsl_rl/storage/rollout_storage_cts.py:81-114]()

### Mini-Batch Generator

The `mini_batch_generator` in `RolloutStorageCTS` maintains **three separate index shuffles**:

| Index Set | Used For |
|---|---|
| `teacher_indices` | Teacher obs, privileged obs, actions, advantages |
| `student_indices` | Student obs, obs histories, actions, advantages |
| `total_indices` | Shared critic observations + value targets |

This ensures teacher and student samples are drawn proportionally and independently in each mini-batch while the value network sees transitions from all environments.

Sources: [rsl_rl/storage/rollout_storage_cts.py:116-184]()

---

## Data Flow Summary

**Diagram: End-to-End CTS Data Flow per Training Step**

```mermaid
flowchart TD
    subgraph env["Go2CTS.compute_observations"]
        A["obs_buf (45)"]
        B["obs_history (900)"]
        C["privileged_obs_buf (94)"]
        D["critic_obs_buf (860)"]
    end

    subgraph ppo_act["PPO_CTS.act"]
        E["actor_critic.act(..., act_type='teacher')\nobs[:num_teacher] + privileged_obs[:num_teacher]"]
        F["actor_critic.act(..., act_type='student')\nobs[num_teacher:] + obs_history[num_teacher:]"]
        G["actor_critic.evaluate(critic_obs_buf)"]
    end

    subgraph storage["RolloutStorageCTS"]
        H["teacher transitions [0:num_teacher]"]
        I["student transitions [num_teacher:]"]
        J["critic_observations (all envs)"]
    end

    subgraph update["PPO_CTS.update"]
        K["_compute_rl_loss\n(teacher_surrogate + student_surrogate + value_loss)"]
        L["_compute_encoder_loss\nMSE(history_encoder(hist), privilege_encoder(priv).detach())"]
    end

    A --> E
    A --> F
    B --> F
    C --> E
    D --> G
    E --> H
    F --> I
    G --> H
    G --> I
    H --> K
    I --> K
    I --> L
    J --> K
    K --> |"optimizer.step()"| M["actor, critic, privilege_encoder updated"]
    L --> |"history_encoder_optimizer.step()"| N["history_encoder updated"]
```

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91](), [rsl_rl/algorithms/ppo_cts.py:110-191](), [rsl_rl/storage/rollout_storage_cts.py:42-184]()

---

# Page: TRON1 Environments

# TRON1 Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py)
- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



This page provides an overview of the TRON1 bipedal robot environments, covering the platform's characteristics, available variants, and common implementation patterns. TRON1 is a two-legged (bipedal) humanoid robot platform supporting locomotion research with explicit state estimation and teacher-student training methods.

For detailed implementation of individual variants, see:
- TRON1_PF (Point Foot, 6 DOF): [4.3.1](#4.3.1)
- TRON1_SF (Sole Foot, 8 DOF): [4.3.2](#4.3.2)

For the base environment class that TRON1 inherits from, see [Base Environment (LeggedRobot)](#4.1).

---

## Robot Platform Overview

TRON1 is a bipedal robot platform designed for legged locomotion research. Unlike quadrupedal platforms like GO2, TRON1 focuses on two-legged walking and running gaits, presenting unique control challenges due to the inherent instability of bipedal locomotion.

### Key Characteristics

| Characteristic | Value |
|---|---|
| Robot Type | Biped (2 legs) |
| Available Variants | Point Foot (6 DOF), Sole Foot (8 DOF) |
| Supported RL Methods | Explicit Estimator (EE), Teacher-Student (TS), Vanilla |
| Primary Use Case | Bipedal locomotion research |
| Asset Location | `resources/robots/PF_TRON1A/urdf/robot.urdf` |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:75-78](), [legged_gym/envs/tron1_sf/tron1_sf.py:1-15]()

---

## Variant Comparison

TRON1 is implemented in two main variants, differing primarily in foot design and degrees of freedom:

### TRON1_PF vs TRON1_SF

```mermaid
graph TB
    subgraph "TRON1 Platform"
        Base["TRON1 Biped Platform<br/>Sit Pose Initialization<br/>Periodic Gait Rewards"]
    end
    
    subgraph "Point Foot Variant"
        PF["TRON1_PF<br/>6 DOF per leg"]
        PF_DOF["DOF Structure:<br/>abad_L/R_Joint<br/>hip_L/R_Joint<br/>knee_L/R_Joint"]
        PF_OBS["27 dims single obs<br/>5-10 frame stack<br/>135-270 total dims"]
        
        PF --> PF_DOF
        PF --> PF_OBS
    end
    
    subgraph "Sole Foot Variant"
        SF["TRON1_SF<br/>8 DOF per leg"]
        SF_DOF["DOF Structure:<br/>abad_L/R_Joint<br/>hip_L/R_Joint<br/>knee_L/R_Joint<br/>ankle_L/R_Joint"]
        SF_OBS["33 dims single obs<br/>10 frame stack<br/>330 total dims"]
        
        SF --> SF_DOF
        SF --> SF_OBS
    end
    
    Base --> PF
    Base --> SF
```

**Comparison Table:**

| Feature | TRON1_PF | TRON1_SF |
|---|---|---|
| **DOF per leg** | 3 (abad, hip, knee) | 4 (abad, hip, knee, ankle) |
| **Total DOF** | 6 | 8 |
| **Foot Type** | Point contact | Sole (flat foot) with ankle control |
| **Single Obs Dims** | 27 (PF) / 31 (PF_EE) | 33 |
| **Frame Stack** | 5-10 frames | 10 frames |
| **Total Obs Dims** | 135-310 | 330 |
| **Default Height** | 0.83m (stand) / 0.55m (sit) | Similar |
| **Sit Init Probability** | 70% | 70% |
| **Primary Method** | Explicit Estimator (EE) | Vanilla, Teacher-Student |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:4-17](), [legged_gym/envs/tron1_sf/tron1_sf.py:90-113]()

---

## Class Hierarchy

TRON1 environments inherit from the base `LeggedRobot` class and specialized method classes:

```mermaid
graph TB
    LeggedRobot["LeggedRobot<br/>Base Environment"]
    LeggedRobotEE["LeggedRobotEE<br/>Explicit Estimator Base"]
    
    TRON1SF["TRON1SF<br/>Sole Foot, 8 DOF<br/>File: tron1_sf.py"]
    TRON1PF_EE["TRON1PF_EE<br/>Point Foot, 6 DOF<br/>Explicit Estimator<br/>File: tron1_pf_ee.py"]
    
    LeggedRobot --> LeggedRobotEE
    LeggedRobot --> TRON1SF
    LeggedRobotEE --> TRON1PF_EE
    
    TRON1SF_Cfg["TRON1SFCfg<br/>Configuration Class"]
    TRON1PF_EE_Cfg["TRON1PF_EECfg<br/>Configuration Class<br/>File: tron1_pf_ee_config.py"]
    
    TRON1SF -.configured by.-> TRON1SF_Cfg
    TRON1PF_EE -.configured by.-> TRON1PF_EE_Cfg
```

**Key Methods:**

| Method | TRON1_PF | TRON1_SF | Purpose |
|---|---|---|---|
| `compute_observations()` | ✓ | ✓ | Constructs observation buffer with frame stacking |
| `reset_idx()` | ✓ | ✓ | Resets environments with sit pose logic |
| `_reset_dofs()` | ✓ | ✓ | Randomizes joint positions on reset |
| `_reset_dofs_sit_pose()` | ✓ | ✓ | Sets joints to sit configuration |
| `_reset_root_states_sit_pose()` | ✓ | ✓ | Sets base to sit position/orientation |
| `_calc_periodic_reward_obs()` | ✓ (PF_EE) | ✗ | Computes clock inputs for periodic gait |
| `_uniped_periodic_gait()` | ✓ (PF_EE) | ✗ | Calculates per-leg periodic gait reward |
| `_reward_biped_periodic_gait()` | ✓ (PF_EE) | ✗ | Aggregates biped gait reward |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:11-12](), [legged_gym/envs/tron1_sf/tron1_sf.py:15-16]()

---

## Observation Structure

TRON1 environments use frame-stacked observations with different structures for actor and critic networks:

### Observation Flow Diagram

```mermaid
graph TD
    subgraph "Raw Sensor Data"
        Commands["commands<br/>lin_vel_x, lin_vel_y, ang_vel_yaw<br/>3 dims"]
        Proprioceptive["Proprioceptive State<br/>projected_gravity (3)<br/>base_ang_vel (3)<br/>dof_pos (6-8)<br/>dof_vel (6-8)"]
        Actions["Previous Actions<br/>6-8 dims"]
        Clock["Clock Inputs<br/>(PF_EE only)<br/>4 dims"]
    end
    
    subgraph "Single Step Observation"
        SingleObs["obs_buf<br/>27-33 dims"]
        Commands --> SingleObs
        Proprioceptive --> SingleObs
        Actions --> SingleObs
        Clock --> SingleObs
    end
    
    subgraph "Frame Stacking"
        Deque["obs_history_deque<br/>maxlen=5-10"]
        SingleObs --> Deque
    end
    
    subgraph "Noise and Scaling"
        Noise["Observation Noise<br/>noise_scale_vec"]
        Scale["Observation Scaling<br/>obs_scales"]
        SingleObs --> Noise
        Noise --> Scale
    end
    
    subgraph "Final Observations"
        ActorObs["Actor Observation<br/>estimator_features_buf<br/>135-330 dims"]
        CriticObs["Critic Observation<br/>privileged_obs_buf<br/>+ Domain Rand Params<br/>+ Terrain Heights<br/>+ Contact States"]
        EstimatorLabels["Estimator Labels<br/>(EE only)<br/>base_lin_vel (3)<br/>contact_states (6-8)<br/>foot_height (2)<br/>normal_vectors (6)<br/>17-24 dims"]
        
        Deque --> ActorObs
        Scale --> CriticObs
        SingleObs --> EstimatorLabels
    end
```

### TRON1_PF_EE Observation Construction

The point foot variant with explicit estimator constructs three parallel observation streams:

**Actor Observation (Estimator Features):**
```
obs_buf (31 dims) = [
    commands * commands_scale (3),
    projected_gravity (3),
    base_ang_vel * obs_scales.ang_vel (3),
    (dof_pos - default_dof_pos) * obs_scales.dof_pos (6),
    dof_vel * obs_scales.dof_vel (6),
    actions (6),
    clock_input (4)
]

estimator_features_buf = stack(obs_buf, frame_stack=10) = 310 dims
```

**Critic Observation (Privileged):**
```
single_critic_obs = [
    obs_buf (31),
    domain_rand_params (22),  // friction, mass, COM, push, PD gains, joint properties
    gait_info (2),            // expected contact forces for left/right legs
    link_contact_states (8),  // abad, hip, knee, foot contacts
    terrain_heights (49),     // 7x7 grid
    terrain_info_around_feet (24)  // normal vectors + height differences
]

privileged_obs_buf = stack(single_critic_obs, c_frame_stack=10)
```

**Estimator Labels (Ground Truth):**
```
estimator_labels_buf (17 dims) = [
    base_lin_vel * obs_scales.lin_vel (3),
    link_contact_states (6),  // hip, knee, foot contacts
    clipped_feet_height (2),  // feet above ground
    normal_vector_around_feet (6)  // 3 per foot
]
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:53-141]()

### TRON1_SF Observation Construction

The sole foot variant uses a simpler observation structure without estimator labels:

**Actor Observation:**
```
obs_buf (33 dims) = [
    commands * commands_scale (3),
    projected_gravity (3),
    base_ang_vel * obs_scales.ang_vel (3),
    (dof_pos - default_dof_pos) * obs_scales.dof_pos (8),
    dof_vel * obs_scales.dof_vel (8),
    actions (8)
]

self.obs_buf = stack(obs_buf, frame_stack=10) = 330 dims
```

**Critic Observation:**
```
privileged_obs_buf = [
    base_lin_vel * obs_scales.lin_vel (3),
    obs_buf (33),
    last_actions (8),
    domain_rand_params (22),
    feet_air_time (2),
    terrain_heights (if enabled)
]
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:17-80]()

---

## Sit Pose Initialization

A distinctive feature of TRON1 environments is the sit pose initialization strategy. Environments are reset to a sitting configuration 70% of the time, which helps with training stability for bipedal locomotion.

### Sit Pose Configuration

```mermaid
graph LR
    subgraph "Reset Logic"
        ResetCall["reset_idx(env_ids)"]
        RandomCheck{"random() < 0.7?"}
        
        ResetCall --> RandomCheck
    end
    
    subgraph "Sit Pose Path"
        SitDOF["_reset_dofs_sit_pose()<br/>Set joints to sit angles"]
        SitRoot["_reset_root_states_sit_pose()<br/>Base at sit_pos=[0,0,0.55]<br/>Pitch=-0.2 rad"]
        
        RandomCheck -->|Yes 70%| SitDOF
        SitDOF --> SitRoot
    end
    
    subgraph "Standing Pose Path"
        StandDOF["_reset_dofs()<br/>Randomize around defaults"]
        StandRoot["_reset_root_states()<br/>Base at pos=[0,0,0.83]"]
        
        RandomCheck -->|No 30%| StandDOF
        StandDOF --> StandRoot
    end
```

### Sit Pose Parameters (TRON1_PF_EE)

**Position:**
- Standing: `[0.0, 0.0, 0.83]` meters
- Sitting: `[0.0, 0.0, 0.55]` meters

**Joint Angles (Sitting):**
```python
sit_joint_angles = {
    "abad_L_Joint": 0.0,
    "hip_L_Joint": 0.6,      # Hip flexed forward
    "knee_L_Joint": 1.36,    # Knee bent
    "foot_L_Joint": 0.0,
    "abad_R_Joint": 0.0,
    "hip_R_Joint": -0.6,     # Opposite direction
    "knee_R_Joint": -1.36,   # Opposite direction
    "foot_R_Joint": 0.0,
}
```

**Orientation:**
- Sit pitch angle: `-0.2` radians (slight backward tilt)
- Sit init probability: `70%` (configurable via `sit_init_percent`)

**Implementation Details:**

The sit pose initialization is implemented in three key methods:

1. **`_init_buffers()`** - Creates buffers for sit pose parameters:
   - `self.sit_pos`: Tensor of sit position `[x, y, z]`
   - `self.sit_joint_angles`: Tensor of joint angles in sit configuration

2. **`_reset_dofs_sit_pose(env_ids)`** - Sets DOF positions to sit angles:
   ```python
   dof_pos = self.sit_joint_angles.unsqueeze(0).repeat(len(env_ids), 1)
   dof_vel = zeros(...)
   self.simulator.reset_dofs(env_ids, dof_pos, dof_vel)
   ```

3. **`_reset_root_states_sit_pose(env_ids)`** - Sets base to sit position/orientation:
   ```python
   base_pos = self.sit_pos + env_origins[env_ids]
   base_quat = quat_from_euler_xyz(0, sit_pitch_angle, 0)
   self.simulator.reset_root_states(env_ids, base_pos, base_quat, ...)
   ```

**Rationale:**

Sit pose initialization provides several benefits for bipedal training:
- **Reduces initial instability**: Starting from a stable sitting position
- **Curriculum learning**: Robot learns to stand up before walking
- **Diverse initialization**: Mixes sitting and standing starts for robustness
- **Sim-to-real transfer**: Matches real robot startup procedure

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:39-64](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:168-175](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:193-227](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:286-310]()

---

## Periodic Gait Reward Framework

TRON1_PF_EE implements a periodic reward framework for bipedal locomotion based on the paper ["Learning to Walk in Minutes Using Massively Parallel Deep Reinforcement Learning"](https://arxiv.org/abs/2011.01387) by Oregon State University.

### Framework Overview

The periodic gait framework guides the robot to execute alternating leg contact patterns by rewarding expected contact forces at specific gait phases.

```mermaid
graph TB
    subgraph "Gait Phase Tracking"
        Time["Gait Time<br/>self.gait_time"]
        Period["Gait Period<br/>self.gait_period = 0.5s"]
        Phi["Phase φ = time / period<br/>self.phi ∈ [0, 1]"]
        
        Time --> Phi
        Period --> Phi
    end
    
    subgraph "Phase Offsets"
        ThetaL["Left Leg θ_L = 0.0"]
        ThetaR["Right Leg θ_R = 0.5<br/>(180° out of phase)"]
    end
    
    subgraph "Expected Contact States"
        LeftPhase["Left Leg Phase<br/>(φ + θ_L) % 1.0"]
        RightPhase["Right Leg Phase<br/>(φ + θ_R) % 1.0"]
        
        SwingStance["Swing/Stance Calculation<br/>a_swing=0, b_swing=π<br/>stance=π to 2π"]
        
        LeftPhase --> SwingStance
        RightPhase --> SwingStance
        
        ExpC["Expected Coefficients<br/>exp_C_frc (contact force)<br/>exp_C_spd (foot speed)"]
        SwingStance --> ExpC
    end
    
    subgraph "Reward Calculation"
        QFrc["Actual Contact Force<br/>q_frc = ||F_contact||"]
        QSpd["Actual Foot Speed<br/>q_spd = ||v_foot||"]
        
        Reward["Reward = exp(Σ legs)<br/>Σ = exp_C_spd*q_spd + exp_C_frc*q_frc"]
        
        QFrc --> Reward
        QSpd --> Reward
        ExpC --> Reward
    end
    
    Phi --> LeftPhase
    Phi --> RightPhase
    ThetaL --> LeftPhase
    ThetaR --> RightPhase
```

### Gait Function Types

The framework supports two gait indicator functions:

**Step Function (`gait_function_type = "step"`):**
- Hard transitions between swing and stance
- Swing phase `[0, π)`: `exp_C_frc = -1`, `exp_C_spd = 0`
- Stance phase `[π, 2π)`: `exp_C_frc = 0`, `exp_C_spd = -1`

**Smooth Function (`gait_function_type = "smooth"`):**
- Von Mises CDF-based smooth transitions
- Parameter `kappa = 20` controls sharpness
- More continuous reward landscape

### Clock Inputs

Four clock signals are added to observations to encode gait phase information:

```python
clock_input[i] = sin(2π * (φ + θ_i))      # i = 0 (left), 1 (right)
clock_input[i+2] = cos(2π * (φ + θ_i))    # Phase encoding
```

These signals allow the policy to condition its actions on the current gait phase.

### Configuration Parameters

```python
class periodic_reward_framework:
    gait_function_type = "step"    # "step" or "smooth"
    kappa = 20                     # Sharpness for smooth function
    b_swing = 0.5                  # Swing duration (fraction of period)
    theta_left = 0.0               # Left leg phase offset
    theta_right = 0.5              # Right leg phase offset (alternating)
    gait_period = 0.5              # [s] Total gait cycle duration
```

### Reward Implementation

The biped periodic gait reward is calculated per leg and summed:

1. **Per-leg calculation** (`_uniped_periodic_gait(foot_type)`):
   - Computes phase-adjusted φ with leg-specific offset
   - Calculates expected contact states based on phase
   - Multiplies expected states by actual force/speed measurements
   - Returns reward and expected coefficients

2. **Aggregation** (`_reward_biped_periodic_gait()`):
   ```python
   biped_reward_left = _uniped_periodic_gait("left")
   biped_reward_right = _uniped_periodic_gait("right")
   biped_reward = exp(left + right)
   ```

3. **Phase stepping** (in `post_physics_step()`):
   ```python
   self.gait_time += self.dt
   if gait_time >= gait_period:
       gait_time = 0.0
   self.phi = gait_time / gait_period
   ```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:29-36](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:127-136](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:258-264](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:347-433]()

---

## Reward Components

TRON1 environments use the standard reward framework with biped-specific components:

### Reward Scale Comparison

| Reward Component | TRON1_PF_EE | Purpose |
|---|---|---|
| **Tracking** | | |
| `tracking_lin_vel` | 1.0 | Follow linear velocity commands |
| `tracking_ang_vel` | 0.5 | Follow angular velocity commands |
| `tracking_base_height` | 0.3 | Maintain target base height (0.75m) |
| **Gait Quality** | | |
| `biped_periodic_gait` | 1.0 | Periodic alternating leg contacts |
| `foot_clearance` | 0.5 | Lift feet to target height during swing |
| **Constraints** | | |
| `dof_pos_limits` | -2.0 | Penalize joint limit violations |
| `collision` | -1.0 | Penalize unwanted body contacts |
| `feet_distance` | -100.0 | Keep feet minimum distance apart |
| `keep_balance` | 1.0 | Reward balanced posture |
| **Smoothness** | | |
| `lin_vel_z` | -0.5 | Penalize vertical velocity |
| `ang_vel_xy` | -0.05 | Penalize roll/pitch rates |
| `orientation` | -4.0 | Penalize base tilt |
| `dof_power` | -2e-4 | Energy efficiency |
| `dof_acc` | -2e-7 | Smooth joint accelerations |
| `foot_acc` | -1e-5 | Smooth foot motions |
| `action_rate` | -0.01 | Smooth action changes |
| `action_smoothness` | -0.01 | Second-order action smoothness |

### Biped-Specific Rewards

**`_reward_tracking_base_height()`**:
- Maintains base height at `base_height_target = 0.75m`
- Uses exponential reward: `exp(-error² / σ)`
- Tracks height relative to measured terrain

**`_reward_foot_clearance()`**:
- Encourages feet to reach `foot_clearance_target = 0.06m` during swing
- Weighted by foot velocity to only apply during movement
- Accounts for `foot_height_offset = 0.032m` (foot origin above ground)

**`_reward_feet_distance()`**:
- Penalizes feet getting too close together
- Threshold: `foot_distance_threshold = 0.115m`
- Returns penalty only when distance below threshold

**`_reward_biped_periodic_gait()`**:
- Implements periodic reward framework (see previous section)
- Primary gait shaping reward with scale `1.0`

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:95-136](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:435-463]()

---

## Domain Randomization

TRON1 environments apply comprehensive domain randomization for sim-to-real transfer:

### Randomization Parameters (TRON1_PF_EE)

| Parameter | Range | Purpose |
|---|---|---|
| **Physics** | | |
| `friction` | [0.0, 1.7] | Surface friction coefficient |
| `added_mass` | [-1.0, 2.0] kg | Base mass perturbation |
| `com_displacement` | ±0.03m per axis | Center of mass offset |
| **Control** | | |
| `kp_scale` | [0.8, 1.2] | PD gain proportional scale |
| `kd_scale` | [0.8, 1.2] | PD gain derivative scale |
| **Joint Properties** | | |
| `joint_armature` | [0.11, 0.13] | Joint inertia |
| `joint_friction` | [0.00, 0.01] | Joint friction coefficient |
| `joint_damping` | [1.4, 1.45] | Joint damping |
| **Perturbations** | | |
| `max_push_vel_xy` | 1.0 m/s | Random push velocity |
| `push_interval_s` | 10s | Time between pushes |

### Observation of Randomized Parameters

Domain randomization parameters are included in critic observations to enable privileged learning:

```python
domain_randomization_info = [
    friction_values - offset (1),
    added_base_mass (1),
    base_com_bias (3),
    rand_push_vels[:, :2] (2),
    kp_scale - offset (num_actions),
    kd_scale - offset (num_actions),
    joint_armature (num_actions),
    joint_friction (num_actions),
    joint_damping (num_actions),
]  # Total: 22 dims for TRON1_PF (6 DOF)
```

This information is available to the critic during training but not to the actor at deployment, encouraging the estimator to learn robust state estimation.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:65-78]()

---

## Configuration Reference

### Environment Configuration (TRON1_PF_EE)

```python
class TRON1PF_EECfg(LeggedRobotEECfg):
    class env:
        num_envs = 4096
        num_single_obs = 31           # Actor observation dims (single step)
        frame_stack = 10              # History length for actor
        num_estimator_features = 310  # num_single_obs × frame_stack
        num_estimator_labels = 17     # Ground truth for estimator
        c_frame_stack = 10            # History length for critic
        num_actions = 6               # 6 DOF for point foot
        env_spacing = 3.0
    
    class control:
        stiffness = {'Joint': 42.}    # [N*m/rad]
        damping = {'Joint': 2.5}      # [N*m*s/rad]
        action_scale = 0.25
        decimation = 4                # 50Hz control (0.02s)
        dt = 0.02
    
    class rewards:
        base_height_target = 0.75
        foot_clearance_target = 0.06
        foot_height_offset = 0.032
        foot_distance_threshold = 0.115
        
        class scales:
            # See reward table above
            biped_periodic_gait = 1.0
            tracking_lin_vel = 1.0
            # ...
    
    class commands:
        curriculum = True
        max_curriculum = 0.8
        resampling_time = 10.
        heading_command = True
        
        class ranges:
            lin_vel_x = [-0.5, 0.5]   # [m/s]
            lin_vel_y = [-0.6, 0.6]   # [m/s]
            ang_vel_yaw = [-1, 1]     # [rad/s]
```

### PPO Configuration (TRON1_PF_EE)

```python
class TRON1PF_EECfgPPO(LeggedRobotEECfgPPO):
    class policy:
        init_noise_std = 0.5
        critic_hidden_dims = [1024, 256, 128]
        estimator_hidden_dims = [256, 128]
        clip_actions = 20.
    
    class algorithm:
        estimator_lr = 2e-4
        num_estimator_epochs = 2
    
    class runner:
        run_name = 'gym_ee'  # or 'gs_ee' for Genesis
        experiment_name = 'tron1_pf_rough'
        save_interval = 500
        max_iterations = 7000
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:4-193]()

---

## Policy Export

TRON1 policies can be exported for deployment using method-specific exporters:

### Explicit Estimator Export (TRON1_PF_EE)

For environments using explicit estimator, use `PolicyExporterEE`:

```python
class PolicyExporterEE(torch.nn.Module):
    def __init__(self, actor_critic):
        self.actor = copy.deepcopy(actor_critic.actor)
        self.estimator = copy.deepcopy(actor_critic.estimator)
    
    def forward(self, obs_history):
        estimated_state = self.estimator(obs_history)
        x = torch.cat([obs_history, estimated_state], dim=-1)
        return self.actor(x)
```

**Export Process:**
1. Estimator predicts state from observation history (310 dims)
2. Predicted state (17 dims) concatenated with observation history
3. Combined input fed to actor network
4. Exported as TorchScript (`.pt`) and optionally ONNX (`.onnx`)

**Deployment Input:**
- `obs_history`: Flattened observation buffer (num_single_obs × frame_stack)
- For TRON1_PF_EE: 31 × 10 = 310 dimensions

**Sources:** [legged_gym/utils/helpers.py:249-285]()

### Teacher-Student Export (Alternative)

For TRON1 variants using teacher-student, use `PolicyExporterTS`:

```python
class PolicyExporterTS(torch.nn.Module):
    def forward(self, obs, history):
        latent = self.encoder(history)
        x = torch.cat([obs, latent], dim=-1)
        return self.actor(x)
```

**Sources:** [legged_gym/utils/helpers.py:210-247]()

---

## Summary

TRON1 environments provide a bipedal robot platform with two main variants:

- **TRON1_PF**: 6 DOF point foot design, optimized for explicit estimator training
- **TRON1_SF**: 8 DOF sole foot design with ankle control, supports teacher-student and vanilla methods

**Key Features:**
- Sit pose initialization (70% probability) for stable training
- Periodic gait reward framework for alternating leg contacts
- Frame-stacked observations (5-10 frames) with separate actor/critic streams
- Comprehensive domain randomization (friction, mass, gains, joints)
- Biped-specific rewards (base height, foot clearance, feet distance)

**Typical Use Cases:**
- Bipedal locomotion research
- State estimation learning (explicit estimator)
- Sim-to-real transfer for two-legged robots
- Curriculum learning from sit-to-walk

For detailed implementation of specific variants, see the child pages [TRON1_PF](#4.3.1) and [TRON1_SF](#4.3.2).

---

# Page: TRON1_PF (Point Foot)

# TRON1_PF (Point Foot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py)
- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py)

</details>



## Purpose and Scope

This page documents the TRON1_PF environment, a 6-DOF bipedal robot with point feet designed for learning dynamic walking gaits. TRON1_PF implements a periodic gait reward framework that encourages alternating foot contact patterns characteristic of bipedal locomotion. The environment supports both vanilla RL training and integration with the Explicit Estimator (EE) method for concurrent state estimation.

For the sole foot variant with ankle joints (8 DOF), see [TRON1_SF (Sole Foot)](#4.3.2). For general bipedal robot configuration overview, see [TRON1 Environments](#4.3). For the explicit estimator method details, see [Explicit Estimator (go2_ee)](#4.2.4).

---

## Robot Configuration

### Mechanical Structure

TRON1_PF is a simplified bipedal robot with **6 degrees of freedom** (3 per leg) using point feet that provide minimal ground contact area. This design emphasizes dynamic balance and agile locomotion over static stability.

**Joint Configuration:**
- **Abad joints** (left/right): Hip abduction/adduction
- **Hip joints** (left/right): Hip flexion/extension  
- **Knee joints** (left/right): Knee flexion/extension

The point foot design eliminates ankle joints, reducing complexity compared to TRON1_SF but requiring more precise balance control.

```mermaid
graph TD
    subgraph "TRON1_PF Robot Structure"
        Base["base<br/>(torso)"]
        
        AbadL["abad_L_Joint<br/>Action[0]"]
        HipL["hip_L_Joint<br/>Action[1]"]
        KneeL["knee_L_Joint<br/>Action[2]"]
        FootL["foot_L_Link<br/>(point contact)"]
        
        AbadR["abad_R_Joint<br/>Action[3]"]
        HipR["hip_R_Joint<br/>Action[4]"]
        KneeR["knee_R_Joint<br/>Action[5]"]
        FootR["foot_R_Link<br/>(point contact)"]
    end
    
    Base --> AbadL
    Base --> AbadR
    AbadL --> HipL
    HipL --> KneeL
    KneeL --> FootL
    AbadR --> HipR
    HipR --> KneeR
    KneeR --> FootR
    
    style Base fill:#f9f9f9
    style FootL fill:#e1f5ff
    style FootR fill:#e1f5ff
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:85-92]()

### Control Parameters

The robot uses PD control with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Stiffness (Kp)** | 42.0 N·m/rad | Joint position gain |
| **Damping (Kd)** | 2.5 N·m·s/rad | Joint velocity gain |
| **Action Scale** | 0.25 | Multiplier for policy outputs |
| **Control Frequency** | 50 Hz (dt=0.02s) | Policy decision rate |
| **Decimation** | 4 | Sim steps per policy step |

The action scale of 0.25 means policy outputs are constrained to ±0.25 radians around default joint positions, promoting smooth and safe movements.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:66-73]()

### Asset Configuration

```mermaid
graph LR
    subgraph "Asset Properties"
        URDF["robot.urdf<br/>PF_TRON1A/urdf/"]
        
        ContactLinks["Contact Monitored Links<br/>• hip<br/>• knee<br/>• foot"]
        
        PenalizeLinks["Penalize Contacts<br/>• knee<br/>• hip"]
        
        TerminateLinks["Terminate on Contact<br/>• base<br/>• abad"]
        
        KeepLinks["Links to Keep (Genesis)<br/>• foot_L_Link<br/>• foot_R_Link"]
    end
    
    URDF --> ContactLinks
    ContactLinks --> PenalizeLinks
    ContactLinks --> TerminateLinks
    URDF --> KeepLinks
```

Contact penalties discourage knee/hip ground strikes while termination on base/abad contacts prevents catastrophic failures and unsafe postures.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:75-93]()

---

## Observation Space

### Standard Observation (Actor Input)

The TRON1_PF_EE variant uses **31-dimensional single-step observations** with **10-frame stacking**, resulting in a 310-dimensional actor input. The observation vector construction:

```mermaid
graph TD
    subgraph "Observation Construction Pipeline"
        Commands["Commands (3)<br/>• lin_vel_x<br/>• lin_vel_y<br/>• ang_vel_yaw"]
        
        Proprioceptive["Proprioceptive (21)<br/>• projected_gravity (3)<br/>• base_ang_vel (3)<br/>• dof_pos - default (6)<br/>• dof_vel (6)<br/>• actions (3 prev, 3 current?)"]
        
        Clock["Clock Input (4)<br/>• sin(2π(φ+θ_left))<br/>• cos(2π(φ+θ_left))<br/>• sin(2π(φ+θ_right))<br/>• cos(2π(φ+θ_right))"]
        
        SingleObs["Single Observation<br/>31 dims"]
        
        FrameStack["Frame Stacking<br/>10 frames × 31 dims"]
        
        ActorInput["Actor Input<br/>310 dims"]
        
        Noise["+ Observation Noise<br/>(if enabled)"]
    end
    
    Commands --> SingleObs
    Proprioceptive --> SingleObs
    Clock --> SingleObs
    SingleObs --> FrameStack
    FrameStack --> ActorInput
    Noise --> ActorInput
```

**Clock inputs** encode the gait phase φ and leg-specific phase offsets θ, enabling the policy to learn phase-dependent behaviors for alternating leg contact.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:54-63](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:258-263]()

### Privileged Observation (Critic Input)

For asymmetric actor-critic training, the critic receives privileged information unavailable during deployment:

```mermaid
graph TD
    subgraph "Privileged Observation Components"
        BaseObs["Standard Obs (31)"]
        
        DR["Domain Randomization (22)<br/>• friction_value (1)<br/>• added_mass (1)<br/>• com_bias (3)<br/>• push_velocities (2)<br/>• kp_scale (6)<br/>• kd_scale (6)<br/>• joint_armature (1)<br/>• joint_friction (1)<br/>• joint_damping (1)"]
        
        Gait["Gait Info (2)<br/>• exp_C_frc_left<br/>• exp_C_frc_right"]
        
        Contact["Link Contact States (8)<br/>4 links × 2 legs"]
        
        Heights["Terrain Heights (49)<br/>7×7 grid around base"]
        
        TerrainFeet["Terrain Around Feet (24)<br/>• normal_vectors (6)<br/>• height_differences (18)"]
        
        SingleCritic["Single Critic Obs<br/>134 dims"]
        
        CriticStack["10-frame Stack<br/>1340 dims total"]
    end
    
    BaseObs --> SingleCritic
    DR --> SingleCritic
    Gait --> SingleCritic
    Contact --> SingleCritic
    Heights --> SingleCritic
    TerrainFeet --> SingleCritic
    SingleCritic --> CriticStack
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:65-118](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:7-13]()

### Estimator Labels (Explicit Estimator Only)

When using the Explicit Estimator variant, the environment provides **17-dimensional ground truth labels** for state estimation:

| Label Group | Dimensions | Description |
|-------------|------------|-------------|
| **Linear Velocity** | 3 | Base velocity in world frame |
| **Contact States** | 6 | Binary contact for hip/knee/foot × 2 legs |
| **Foot Heights** | 2 | Foot clearance above terrain |
| **Terrain Normals** | 6 | Surface normal vectors at feet (3 × 2) |

These labels train a concurrent estimator network to predict privileged state information from observation history alone.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:133-141](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:10]()

---

## Periodic Gait Framework

### Gait Phase Tracking

TRON1_PF implements the periodic reward framework from [OSU's 2020 paper](https://arxiv.org/abs/2011.01387) to encourage consistent bipedal gait patterns. The framework tracks a **normalized gait phase** φ ∈ [0, 1] that cycles with period T:

```
φ(t) = (t mod T) / T
```

Each leg has a **phase offset** θ to create alternating contact:
- **Left leg:** θ_left = 0.0
- **Right leg:** θ_right = 0.5 (180° out of phase)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:176-182](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:127-136]()

### Phase-Based Reward Calculation

The gait reward penalizes foot contact force during swing and foot velocity during stance:

```mermaid
graph LR
    subgraph "Periodic Gait Reward Logic"
        Phase["Gait Phase<br/>φ + θ_leg"]
        
        SwingCheck{"In Swing?<br/>[0, b_swing)"}
        StanceCheck{"In Stance?<br/>[b_swing, 2π)"}
        
        SwingReward["Swing Phase<br/>exp_C_frc = -1<br/>exp_C_spd = 0"]
        StanceReward["Stance Phase<br/>exp_C_frc = 0<br/>exp_C_spd = -1"]
        
        FootForce["q_frc = ||contact_force||"]
        FootSpeed["q_spd = ||foot_velocity||"]
        
        LegReward["Reward = exp(C_frc·q_frc + C_spd·q_spd)"]
        
        BipedReward["Total = Reward_left + Reward_right"]
    end
    
    Phase --> SwingCheck
    Phase --> StanceCheck
    SwingCheck -->|Yes| SwingReward
    StanceCheck -->|Yes| StanceReward
    
    SwingReward --> LegReward
    StanceReward --> LegReward
    FootForce --> LegReward
    FootSpeed --> LegReward
    
    LegReward --> BipedReward
```

**Key parameters:**
- **b_swing = 0.5 × 2π** = π radians (50% of gait cycle is swing)
- **gait_period = 0.5** seconds (default)
- **gait_function_type = "step"** (discrete swing/stance vs smooth transitions)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:347-433](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:127-136]()

### Gait Phase Update

The phase advances each timestep and resets upon completing a full cycle:

```python
# Each timestep:
gait_time += dt  # Accumulate time
phi = gait_time / gait_period  # Normalize to [0,1]

# Reset at cycle completion:
if gait_time >= (gait_period - dt/2):
    gait_time = 0.0
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:30-35]()

---

## Initialization and Reset

### Dual Initialization Modes

TRON1_PF supports two initialization strategies selected probabilistically at each reset:

**1. Sit Pose (70% probability):**
- Base position: `[0, 0, 0.55]` m (lower height)
- Base pitch: -0.2 rad (leaning backward)
- Joint configuration: knees bent inward

| Joint | Angle (rad) |
|-------|-------------|
| abad_L/R | 0.0 |
| hip_L | 0.6 |
| hip_R | -0.6 |
| knee_L | 1.36 |
| knee_R | -1.36 |

**2. Standing Pose (30% probability):**
- Base position: `[0, 0, 0.83]` m (higher, ready to walk)
- Joint positions: randomized around defaults

```mermaid
graph TD
    subgraph "Reset Logic Flow"
        ResetTrigger["reset_idx(env_ids)"]
        
        Probability{"Random()<br/>< 0.7?"}
        
        SitReset["_reset_root_states_sit_pose()<br/>_reset_dofs_sit_pose()<br/>• pos = [0,0,0.55]<br/>• pitch = -0.2<br/>• preset joint angles"]
        
        StandReset["_reset_root_states()<br/>_reset_dofs()<br/>• pos = [0,0,0.83]<br/>• pitch = 0.0<br/>• randomized joints"]
        
        BufferReset["Reset Buffers<br/>• actions = 0<br/>• gait_time = random<br/>• obs_history = 0<br/>• critic_obs = 0"]
        
        PhaseInit["Initialize Gait Phase<br/>• θ_left = 0.0 + noise<br/>• θ_right = 0.5 + noise<br/>• φ = gait_time/period"]
    end
    
    ResetTrigger --> Probability
    Probability -->|Yes| SitReset
    Probability -->|No| StandReset
    SitReset --> BufferReset
    StandReset --> BufferReset
    BufferReset --> PhaseInit
```

The sit pose initialization encourages the policy to learn standing-up behaviors, increasing robustness and expanding the behavioral repertoire.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:39-64](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:193-256]()

### Joint Randomization at Reset

For standing pose initialization, joint positions are randomized to improve exploration:

```python
# Abad joints (indices 0,3): ±0.2 rad
dof_pos[:, [0, 3]] = default_dof_pos[:, [0, 3]] + 
                     rand_float(-0.2, 0.2, ...)

# Hip joints (indices 1,4): ±0.4 rad  
dof_pos[:, [1, 4]] = default_dof_pos[:, [1, 4]] + 
                     rand_float(-0.4, 0.4, ...)

# Knee joints (indices 2,5): ±0.4 rad
dof_pos[:, [2, 5]] = default_dof_pos[:, [2, 5]] + 
                     rand_float(-0.4, 0.4, ...)
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:265-284]()

---

## Reward Components

### Reward Scale Configuration

The TRON1_PF environment uses a multi-objective reward function with 15+ components organized into four categories:

| Category | Components | Scale Range |
|----------|------------|-------------|
| **Limitation** | keep_balance, dof_pos_limits, collision, feet_distance | -100.0 to 1.0 |
| **Command Tracking** | tracking_lin_vel, tracking_ang_vel, tracking_base_height | 0.3 to 1.0 |
| **Smoothness** | lin_vel_z, ang_vel_xy, orientation, dof_power, dof_acc, foot_acc, action_rate, action_smoothness | -4.0 to -1e-7 |
| **Gait Quality** | biped_periodic_gait, foot_clearance | 0.5 to 1.0 |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:95-125]()

### Biped-Specific Rewards

**1. Biped Periodic Gait (scale: 1.0)**

Implements the phase-based reward described in the Periodic Gait Framework section. Encourages alternating foot contact synchronized with gait phase.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:426-433]()

**2. Tracking Base Height (scale: 0.3)**

Penalizes deviation from target standing height:

```python
base_height = mean(base_pos_z - measured_heights)
reward = exp(-square(base_height - 0.75) / 0.01)
```

Target height of 0.75m maintains upright posture.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:435-440](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:97-101]()

**3. Foot Clearance (scale: 0.5)**

Encourages feet to reach target clearance height during swing phase:

```python
clearance_error = sum(
    foot_vel_xy_norm * square(
        foot_z - terrain_height - 0.06 - 0.032
    )
)
reward = exp(-clearance_error / 0.01)
```

- Target clearance: 0.06m above ground
- Foot origin offset: 0.032m (height of foot frame above ground contact)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:442-456](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:98-100]()

**4. Feet Distance (scale: -100.0)**

Strongly penalizes feet getting too close together, preventing scissoring:

```python
xy_distance = ||feet_pos[0, xy] - feet_pos[1, xy]||
penalty = max(0, 0.115 - xy_distance)
```

Threshold of 0.115m ensures minimum lateral separation.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:458-463](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:102-109]()

---

## Domain Randomization

TRON1_PF employs comprehensive domain randomization for sim-to-real transfer:

```mermaid
graph TD
    subgraph "Domain Randomization Parameters"
        Physical["Physical Properties<br/>• Friction: [0.0, 1.7]<br/>• Added Mass: [-1, 2] kg<br/>• COM Displacement: ±0.03m"]
        
        Control["Control Parameters<br/>• Kp Scale: [0.8, 1.2]<br/>• Kd Scale: [0.8, 1.2]"]
        
        Joint["Joint Properties<br/>• Armature: [0.11, 0.13]<br/>• Friction: [0.0, 0.01]<br/>• Damping: [1.4, 1.45]"]
        
        External["External Perturbations<br/>• Push Interval: 10s<br/>• Max Push Velocity: 1.0 m/s"]
        
        AllDR["Randomized Each Episode"]
    end
    
    Physical --> AllDR
    Control --> AllDR
    Joint --> AllDR
    External --> AllDR
```

**Key differences from quadruped settings:**
- **Tighter joint ranges:** Bipeds are more sensitive to parameter variations
- **Higher push forces:** Tests balance recovery capabilities
- **COM randomization crucial:** Small COM shifts significantly affect stability

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170]()

---

## Explicit Estimator Integration

### Architecture Overview

The TRON1_PF_EE variant adds a concurrent estimator network trained alongside the policy:

```mermaid
graph TD
    subgraph "TRON1_PF_EE Training Architecture"
        ObsHistory["Observation History<br/>10 frames × 31 dims<br/>= 310 dims"]
        
        CriticObs["Critic Observation<br/>10 frames × 134 dims<br/>= 1340 dims"]
        
        EstLabels["Estimator Labels<br/>17 dims ground truth"]
        
        Actor["Actor Network<br/>(standard policy)"]
        
        Critic["Critic Network<br/>hidden: [1024,256,128]"]
        
        Estimator["Estimator Network<br/>hidden: [256,128]<br/>input: 310<br/>output: 17"]
        
        ActorLoss["Policy Loss<br/>(PPO)"]
        CriticLoss["Value Loss<br/>(MSE)"]
        EstLoss["Estimator Loss<br/>(MSE)"]
    end
    
    ObsHistory --> Actor
    ObsHistory --> Estimator
    CriticObs --> Critic
    EstLabels --> EstLoss
    
    Actor --> ActorLoss
    Critic --> CriticLoss
    Estimator --> EstLoss
```

**Network specifications:**
- **Critic hidden dims:** [1024, 256, 128] (larger than actor to process privileged info)
- **Estimator hidden dims:** [256, 128] (compact for efficient inference)
- **Estimator learning rate:** 2e-4
- **Estimator epochs:** 2 per PPO update

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:175-183]()

### Estimator Training

The estimator is trained with supervised learning to predict privileged observations from history:

```python
# Estimator features (input)
estimator_features = concat(
    obs_history[0:10]  # Last 10 frames
) → 310 dims

# Estimator labels (target)
estimator_labels = concat(
    base_lin_vel,           # 3
    link_contact_states,    # 6
    foot_heights,           # 2
    terrain_normals         # 6
) → 17 dims
```

The compact 17-dimensional output focuses on the most critical state information for locomotion: velocity, contact, and terrain geometry.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:127-141]()

---

## Curriculum Learning

### Terrain Curriculum

TRON1_PF uses a 10×10 terrain grid with progressive difficulty:

- **Terrain types:** smooth slope, rough slope, stairs up, stairs down, discrete obstacles
- **Terrain proportions:** [0.2, 0.2, 0.2, 0.2, 0.2] (equal distribution)
- **Curriculum enabled:** Environments move to harder terrain based on distance traveled
- **Terrain size:** 8m × 8m per tile, 4m flat platform spawn area

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:19-37]()

### Command Curriculum

Velocity command ranges expand as tracking performance improves:

| Command | Initial Range | Maximum Range |
|---------|---------------|---------------|
| **lin_vel_x** | [-0.5, 0.5] m/s | [-0.5, 0.5] m/s |
| **lin_vel_y** | [-0.6, 0.6] m/s | [-0.6, 0.6] m/s |
| **ang_vel_yaw** | [-1, 1] rad/s | [-1, 1] rad/s |

The curriculum progresses to `max_curriculum = 0.8` (80% of maximum ranges).

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:138-148]()

---

## Configuration Reference

### Key Configuration Classes

**TRON1PF_EECfg** inherits from `LeggedRobotEECfg` and customizes:

```python
class TRON1PF_EECfg(LeggedRobotEECfg):
    class env:
        num_envs = 4096
        num_single_obs = 31
        frame_stack = 10
        num_estimator_features = 310  # 31 × 10
        num_estimator_labels = 17
        num_actions = 6
    
    class terrain:
        curriculum = True
        measure_heights = True
        measured_points_x/y = [-0.3, ..., 0.3]  # 7×7 grid
    
    class init_state:
        sit_init_percent = 0.7  # 70% sit pose resets
    
    class control:
        stiffness = 42.0
        damping = 2.5
        action_scale = 0.25
    
    class rewards:
        base_height_target = 0.75
        foot_clearance_target = 0.06
        
        class periodic_reward_framework:
            gait_period = 0.5
            theta_left = 0.0
            theta_right = 0.5
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:4-137]()

### PPO Configuration

**TRON1PF_EECfgPPO** training hyperparameters:

```python
class TRON1PF_EECfgPPO(LeggedRobotEECfgPPO):
    class policy:
        init_noise_std = 0.5  # Exploration noise
        critic_hidden_dims = [1024, 256, 128]
        estimator_hidden_dims = [256, 128]
    
    class algorithm:
        estimator_lr = 2e-4
        num_estimator_epochs = 2
    
    class runner:
        experiment_name = 'tron1_pf_rough'
        save_interval = 500
        max_iterations = 7000
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:175-193]()

---

## Comparison: TRON1_PF vs TRON1_SF

| Feature | TRON1_PF (Point Foot) | TRON1_SF (Sole Foot) |
|---------|----------------------|---------------------|
| **DOF** | 6 (no ankle) | 8 (with ankle) |
| **Observations** | 31 (basic), varies with method | 33 (basic) |
| **Frame Stack** | 10 (EE variant) | 10 |
| **Base Height** | 0.75m target | Different target |
| **Contact Area** | Point (minimal) | Sole (larger) |
| **Complexity** | Lower (simpler) | Higher (more joints) |
| **Stability** | Dynamic balance required | More stable base |

The point foot design trades static stability for mechanical simplicity, making it ideal for studying dynamic walking algorithms and gait optimization.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:15]() (comparison with page [4.3.2](#4.3.2))

---

# Page: TRON1_SF (Sole Foot)

# TRON1_SF (Sole Foot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



## Purpose and Scope

This page documents the TRON1_SF environment implementation, which provides a bipedal locomotion setup for the TRON1 robot equipped with sole feet (feet with ankle joints). TRON1_SF implements an 8 DOF biped configuration with specialized reward functions for stable bipedal gait, sit pose initialization, and frame-stacked observations for temporal context.

**Related Pages:**
- For the point-foot variant (6 DOF), see [TRON1_PF (Point Foot)](#4.3.1)
- For the base environment system, see [Base Environment (LeggedRobot)](#4.1)
- For observation and reward architecture details, see [Observation and Reward Architecture](#2.3)

---

## System Overview

The `TRON1SF` class inherits from `LeggedRobot` and implements a bipedal robot with sole feet that include ankle pitch joints. The environment supports both standard initialization and sit pose initialization, enabling the robot to learn to stand up from a sitting position.

### Key Characteristics

| Property | Value | Description |
|----------|-------|-------------|
| **DOF Count** | 8 | 4 joints per leg (abad, hip, knee, ankle) |
| **Single Observation Dims** | 33 | Proprioceptive state without frame stacking |
| **Frame Stack** | 10 | Number of historical frames for actor |
| **Critic Frame Stack** | 5 (typical) | Number of historical frames for critic |
| **Total Actor Observation** | 330 | 33 × 10 frames |
| **Sit Pose Probability** | 70% | Fraction of resets using sit pose |
| **Feet Count** | 2 | Left and right feet |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

## Class Architecture

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        BaseTask["BaseTask<br/>(External Framework)"]
        LeggedRobot["LeggedRobot<br/>Base Environment<br/>- step()<br/>- reset_idx()<br/>- compute_observations()<br/>- compute_reward()"]
        TRON1SF["TRON1SF<br/>8 DOF Biped<br/>Sole Foot Variant"]
        
        BaseTask --> LeggedRobot
        LeggedRobot --> TRON1SF
    end
    
    subgraph "Core Components"
        ObsSys["Observation System<br/>- compute_observations()<br/>- obs_history_deque<br/>- critic_obs_deque"]
        
        ResetSys["Reset System<br/>- reset_idx()<br/>- _reset_dofs()<br/>- _reset_dofs_sit_pose()<br/>- _reset_root_states_sit_pose()"]
        
        RewardSys["Reward System<br/>- _reward_feet_air_time()<br/>- _reward_feet_distance()<br/>- _reward_no_fly()<br/>- _reward_hip_pos_zero_command()<br/>- _reward_keep_ankle_pitch_zero_in_air()<br/>- _reward_foot_flat()"]
        
        BufferSys["Buffer System<br/>- _init_buffers()<br/>- sit_pos<br/>- sit_joint_angles"]
    end
    
    TRON1SF --> ObsSys
    TRON1SF --> ResetSys
    TRON1SF --> RewardSys
    TRON1SF --> BufferSys
    
    style TRON1SF fill:#f9f9f9
    style LeggedRobot fill:#f0f0f0
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:15-16](), [legged_gym/envs/base/legged_robot.py]()

---

## DOF Configuration

The TRON1_SF robot has 8 degrees of freedom arranged as follows:

```mermaid
graph LR
    subgraph "Left Leg (Indices 0-3)"
        L0["DOF 0<br/>Left Abad"]
        L1["DOF 1<br/>Left Hip"]
        L2["DOF 2<br/>Left Knee"]
        L3["DOF 3<br/>Left Ankle Pitch"]
    end
    
    subgraph "Right Leg (Indices 4-7)"
        R4["DOF 4<br/>Right Abad"]
        R5["DOF 5<br/>Right Hip"]
        R6["DOF 6<br/>Right Knee"]
        R7["DOF 7<br/>Right Ankle Pitch"]
    end
    
    L0 --> L1 --> L2 --> L3
    R4 --> R5 --> R6 --> R7
```

The ankle pitch joints (indices 3 and 7) enable foot orientation control, allowing the robot to maintain flat foot contact with the ground and adjust to terrain variations.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:203-210](), [legged_gym/envs/tron1_sf/tron1_sf.py:289-298]()

---

## Observation System

### Single Frame Observation Construction

The `compute_observations()` method constructs a 33-dimensional observation vector from proprioceptive sensors:

```mermaid
graph TB
    subgraph "Sensor Inputs"
        Commands["commands[:, :3]<br/>3 dims"]
        Gravity["projected_gravity<br/>3 dims"]
        AngVel["base_ang_vel<br/>3 dims"]
        DofPos["dof_pos - default_dof_pos<br/>8 dims"]
        DofVel["dof_vel<br/>8 dims"]
        Actions["actions<br/>8 dims"]
    end
    
    subgraph "Scaling & Noise"
        Scale["Observation Scaling<br/>- commands_scale<br/>- obs_scales.ang_vel<br/>- obs_scales.dof_pos<br/>- obs_scales.dof_vel"]
        
        Noise["Noise Injection<br/>uniform[-1, 1] × noise_scale_vec<br/>(if add_noise=True)"]
    end
    
    Commands --> Scale
    Gravity --> Scale
    AngVel --> Scale
    DofPos --> Scale
    DofVel --> Scale
    Actions --> Scale
    
    Scale --> Noise
    
    Noise --> ObsBuf["obs_buf<br/>33 dims"]
    
    ObsBuf --> Deque["obs_history_deque<br/>10 frames"]
    
    Deque --> Final["Final obs_buf<br/>330 dims (33 × 10)"]
```

**Observation Components (33 dims):**

| Component | Dimensions | Indices | Scaling | Description |
|-----------|-----------|---------|---------|-------------|
| Commands | 3 | 0-2 | `commands_scale` | Linear velocity (x, y) and angular velocity (yaw) commands |
| Projected Gravity | 3 | 3-5 | None | Gravity vector in robot frame |
| Angular Velocity | 3 | 6-8 | `obs_scales.ang_vel` | Base angular velocity in robot frame |
| Joint Positions | 8 | 9-16 | `obs_scales.dof_pos` | DOF positions relative to default |
| Joint Velocities | 8 | 17-24 | `obs_scales.dof_vel` | DOF velocities |
| Previous Actions | 8 | 25-32 | None | Actions from previous timestep |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:17-31](), [legged_gym/envs/tron1_sf/tron1_sf.py:69-79]()

### Frame Stacking

The environment maintains a deque of observation history to provide temporal context without using recurrent networks:

```python
# Actor observation: 10 frames × 33 dims = 330 dims
self.obs_buf = torch.cat(
    [self.obs_history_deque[i] for i in range(self.obs_history_deque.maxlen)],
    dim=-1
)
```

The frame stack is cleared for reset environments to avoid temporal contamination.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:73-79](), [legged_gym/envs/tron1_sf/tron1_sf.py:185-186]()

### Privileged Observations (Critic)

For asymmetric actor-critic training, the critic receives privileged information unavailable to the actor:

```mermaid
graph TB
    subgraph "Privileged Information Sources"
        BaseVel["base_lin_vel<br/>3 dims"]
        PropObs["obs_buf<br/>33 dims"]
        LastAct["last_actions<br/>8 dims"]
        
        DR1["Domain Randomization<br/>- friction_values: 1<br/>- added_base_mass: 1<br/>- base_com_bias: 3<br/>- rand_push_vels: 2"]
        
        DR2["Control Randomization<br/>- kp_scale: 8<br/>- kd_scale: 8<br/>- joint_armature: 8<br/>- joint_friction: 8<br/>- joint_damping: 8"]
        
        State["State Information<br/>- feet_air_time: 2"]
    end
    
    BaseVel --> PrivBuf["privileged_obs_buf<br/>~91 dims"]
    PropObs --> PrivBuf
    LastAct --> PrivBuf
    DR1 --> PrivBuf
    DR2 --> PrivBuf
    State --> PrivBuf
    
    PrivBuf --> CriticDeque["critic_obs_deque<br/>c_frame_stack frames"]
    
    CriticDeque --> FinalPriv["Final privileged_obs_buf<br/>~91 × c_frame_stack dims"]
```

**Privileged Observation Components:**

| Category | Components | Dimensions | Purpose |
|----------|-----------|------------|---------|
| **Ground Truth State** | `base_lin_vel` | 3 | True base velocity (not observable in real world) |
| **Proprioceptive** | `obs_buf` | 33 | Same as actor observation |
| **History** | `last_actions` | 8 | Actions from t-2 |
| **Physics Properties** | Friction, mass, COM | 5 | Domain randomization parameters |
| **External Forces** | `rand_push_vels` | 2 | Applied perturbations |
| **Contact State** | `feet_air_time` | 2 | Time since last contact |
| **Control Parameters** | PD gains, joint properties | 32 | Control randomization |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:33-66]()

### Noise Injection

Noise is added to observations to improve sim-to-real transfer:

```python
if self.add_noise:
    obs_buf += (2 * torch.rand_like(obs_buf) - 1) * self.noise_scale_vec
```

The `_get_noise_scale_vec()` method defines per-component noise scales:

| Component | Noise Scale Formula |
|-----------|-------------------|
| Commands | 0 (no noise) |
| Gravity | `noise_scales.gravity × noise_level` |
| Angular velocity | `noise_scales.ang_vel × noise_level × obs_scales.ang_vel` |
| DOF positions | `noise_scales.dof_pos × noise_level × obs_scales.dof_pos` |
| DOF velocities | `noise_scales.dof_vel × noise_level × obs_scales.dof_vel` |
| Actions | 0 (no noise) |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:69-71](), [legged_gym/envs/tron1_sf/tron1_sf.py:235-260]()

---

## Initialization System

TRON1_SF implements dual initialization modes: standard random initialization and sit pose initialization. This enables learning both locomotion from standing and the stand-up maneuver from sitting.

### Reset Logic Flow

```mermaid
graph TD
    Reset["reset_idx(env_ids)"]
    
    Reset --> Curriculum{"Curriculum<br/>Updates"}
    
    Curriculum --> TerrainCurr["_update_terrain_curriculum()<br/>(if enabled)"]
    Curriculum --> CmdCurr["_update_command_curriculum()<br/>(if enabled & epoch boundary)"]
    
    TerrainCurr --> ResampleCmd["_resample_commands(env_ids)"]
    CmdCurr --> ResampleCmd
    
    ResampleCmd --> Rand{"Random()<br/>< sit_init_percent<br/>(0.7)"}
    
    Rand -->|Yes| SitDof["_reset_dofs_sit_pose(env_ids)"]
    Rand -->|Yes| SitRoot["_reset_root_states_sit_pose(env_ids)"]
    
    Rand -->|No| StdDof["_reset_dofs(env_ids)"]
    Rand -->|No| StdRoot["_reset_root_states(env_ids)"]
    
    SitDof --> SimReset["simulator.reset_idx(env_ids)"]
    SitRoot --> SimReset
    StdDof --> SimReset
    StdRoot --> SimReset
    
    SimReset --> ClearBuf["Clear Buffers:<br/>- actions<br/>- feet_air_time<br/>- obs_history_deque<br/>- critic_obs_deque"]
    
    ClearBuf --> LogEpisode["Log Episode Stats"]
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:123-188]()

### Sit Pose Initialization

When initialized in sit pose (70% of resets), the robot starts in a low, stable sitting configuration:

**Sit Pose Parameters:**
- **Position:** `sit_pos` (3D vector, typically [0, 0, low_height])
- **Joint Angles:** `sit_joint_angles` (8 DOF angles from config)
- **Velocity:** Zero linear and angular velocities
- **Orientation:** Default base orientation (upright)

```python
# Sit pose initialization
def _reset_dofs_sit_pose(self, env_ids):
    dof_pos = self.sit_joint_angles.unsqueeze(0).repeat(len(env_ids), 1)
    dof_vel = torch.zeros((len(env_ids), self.num_actions), ...)
    self.simulator.reset_dofs(env_ids, dof_pos, dof_vel)

def _reset_root_states_sit_pose(self, env_ids):
    base_pos = self.sit_pos.reshape(1, -1).repeat(len(env_ids), 1)
    base_pos += self.simulator.env_origins[env_ids]
    base_pos[:, :2] += torch_rand_float(-0.5, 0.5, (len(env_ids), 2), ...)  # ±0.5m XY noise
    # ... (orientation and velocities)
    self.simulator.reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:213-233](), [legged_gym/envs/tron1_sf/tron1_sf.py:143-149]()

### Standard Initialization

When using standard initialization (30% of resets), joint positions are randomized around default values:

| Joint Type | DOF Indices | Randomization Range |
|-----------|-------------|---------------------|
| **Abad** | [0, 3] (left, right) | default ± 0.05 rad |
| **Hip** | [1, 4] (left, right) | default ± 0.2 rad |
| **Knee** | [2, 5] (left, right) | default ± 0.2 rad |
| **Ankle** | [3, 6] (left, right) | default ± 0.2 rad |

**Note:** There appears to be an indexing inconsistency at [legged_gym/envs/tron1_sf/tron1_sf.py:209]() where ankle indices are listed as `[3, 6]` instead of `[3, 7]`, which may be a bug or URDF-specific indexing.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:190-211]()

### Buffer Initialization

The `_init_buffers()` method creates the necessary data structures:

```python
def _init_buffers(self):
    super()._init_buffers()
    
    # Actor observation history (10 frames × 33 dims)
    self.obs_history_deque = deque(maxlen=self.cfg.env.frame_stack)
    for _ in range(self.cfg.env.frame_stack):
        self.obs_history_deque.append(torch.zeros(self.num_envs, self.cfg.env.num_single_obs, ...))
    
    # Critic observation history (c_frame_stack frames × ~91 dims)
    self.critic_obs_deque = deque(maxlen=self.cfg.env.c_frame_stack)
    for _ in range(self.cfg.env.c_frame_stack):
        self.critic_obs_deque.append(torch.zeros(self.num_envs, self.cfg.env.num_single_privileged_obs, ...))
    
    # Sit pose parameters
    self.sit_pos = torch.tensor(self.cfg.init_state.sit_pos, ...)
    self.sit_joint_angles = torch.tensor([self.cfg.init_state.sit_joint_angles[name] for name in self.simulator.dof_names], ...)
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:90-121]()

---

## Bipedal Reward Functions

TRON1_SF implements six specialized reward functions tailored for stable bipedal locomotion:

### 1. Feet Air Time Reward

Encourages long step duration (minimum 0.25 seconds):

```python
def _reward_feet_air_time(self):
    # Track contact state
    contact = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.
    contact_filt = torch.logical_or(contact, self.last_contacts)
    
    # Detect first contact after flight phase
    first_contact = (self.feet_air_time > 0.) * contact_filt
    self.feet_air_time += self.dt
    
    # Reward = (air_time - 0.25) on first contact
    rew_airTime = torch.sum((self.feet_air_time - 0.25) * first_contact, dim=1)
    
    # Only apply reward when robot is moving
    rew_airTime *= torch.norm(self.commands[:, :3], dim=1) > 0.1
    
    # Reset air time counter on contact
    self.feet_air_time *= ~contact_filt
    return rew_airTime
```

**Purpose:** Promotes natural gait with flight phases rather than shuffling.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:262-272]()

### 2. Feet Distance Penalty

Penalizes feet that are too close together:

```python
def _reward_feet_distance(self):
    feet_xy_distance = torch.norm(
        self.simulator.feet_pos[:, 0, [0, 1]] - self.simulator.feet_pos[:, 1, [0, 1]], 
        dim=-1)
    return torch.max(
        torch.zeros_like(feet_xy_distance),
        self.cfg.rewards.foot_distance_threshold - feet_xy_distance
    )
```

**Purpose:** Maintains stable base of support by preventing scissoring gait.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:274-279]()

### 3. No Fly Reward

Rewards having exactly one foot in contact (alternating stance):

```python
def _reward_no_fly(self):
    contacts = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.0
    single_contact = torch.sum(1.*contacts, dim=1) == 1
    return 1. * single_contact
```

**Purpose:** Encourages alternating single-leg support, characteristic of walking gaits.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:281-284]()

### 4. Hip Position Zero Command Penalty

Keeps hips near default position when stationary:

```python
def _reward_hip_pos_zero_command(self):
    hip_deviation = torch.sum(
        torch.square(self.simulator.dof_pos[:, [1, 5]] - self.simulator.default_dof_pos[:, [1, 5]]), 
        dim=1
    )
    # Only penalize when command is near zero
    return hip_deviation * (torch.norm(self.commands[:, :3], dim=1) < 0.1)
```

**Purpose:** Prevents drift and energy waste when the robot should be standing still.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:286-290]()

### 5. Keep Ankle Pitch Zero in Air

Encourages level foot orientation during swing phase:

```python
def _reward_keep_ankle_pitch_zero_in_air(self):
    contacts = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.0
    
    # Check ankle pitch only when foot is in air
    ankle_pitch = (
        torch.abs(self.simulator.dof_pos[:, 3]) * ~(contacts[:, 0]) +  # Left ankle
        torch.abs(self.simulator.dof_pos[:, 7]) * ~contacts[:, 1]      # Right ankle
    )
    
    return torch.exp(-torch.abs(ankle_pitch) / 0.2)
```

**Purpose:** Prepares foot for landing by keeping it level during swing.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:292-298]()

### 6. Foot Flat Reward

Encourages flat foot contact with ground:

```python
def _reward_foot_flat(self):
    foot_quat = self.simulator.rigid_body_states[:, self.simulator.feet_indices, 3:7]
    
    # Calculate world z-axis in foot frame
    z_axis_world = torch.tensor([0., 0., 1.], device=self.device).repeat(...)
    foot_z_axis = quat_rotate_inverse(foot_quat, z_axis_world)
    
    # Sum of x and y components indicates tilt
    foot_tilt = torch.abs(foot_z_axis[:, :, 0]) + torch.abs(foot_z_axis[:, :, 1])
    
    rew_foot_flat = torch.exp(-foot_tilt / 0.1)
    return torch.sum(rew_foot_flat, dim=1)
```

**Purpose:** Maximizes contact area for stability and prevents toe/heel walking.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:300-309]()

---

## Reward Function Summary

| Reward Function | Purpose | Scale | Type |
|----------------|---------|-------|------|
| `_reward_feet_air_time` | Encourage minimum 0.25s flight time | Positive | Gait quality |
| `_reward_feet_distance` | Prevent feet too close (threshold-based) | Negative | Stability |
| `_reward_no_fly` | Reward single-foot contact | Positive | Gait pattern |
| `_reward_hip_pos_zero_command` | Keep hips centered when stationary | Negative | Energy efficiency |
| `_reward_keep_ankle_pitch_zero_in_air` | Level foot during swing | Positive | Landing preparation |
| `_reward_foot_flat` | Maximize foot contact area | Positive | Stability |

These rewards are configured in the environment config's `rewards.scales` dictionary and combined with base `LeggedRobot` rewards (velocity tracking, joint limits, smoothness, etc.).

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:262-309]()

---

## Code Entity Reference

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `compute_observations()` | [tron1_sf.py:17-79]() | Constructs 33-dim obs, applies stacking |
| `reset_idx()` | [tron1_sf.py:123-188]() | Resets environments with curriculum updates |
| `_init_buffers()` | [tron1_sf.py:90-121]() | Initializes deques and sit pose parameters |
| `_reset_dofs()` | [tron1_sf.py:190-211]() | Standard DOF initialization with noise |
| `_reset_dofs_sit_pose()` | [tron1_sf.py:213-217]() | Sit pose DOF initialization |
| `_reset_root_states_sit_pose()` | [tron1_sf.py:219-233]() | Sit pose base state initialization |
| `_get_noise_scale_vec()` | [tron1_sf.py:235-260]() | Defines per-component noise scales |

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `obs_history_deque` | `deque[Tensor]` | 10-frame observation history for actor |
| `critic_obs_deque` | `deque[Tensor]` | Multi-frame privileged obs for critic |
| `sit_pos` | `Tensor[3]` | 3D position for sit pose initialization |
| `sit_joint_angles` | `Tensor[8]` | Joint angles for sit pose |
| `num_actions` | `int` | 8 DOF |
| `cfg.env.frame_stack` | `int` | Typically 10 |
| `cfg.env.c_frame_stack` | `int` | Critic frame stack count |
| `cfg.init_state.sit_init_percent` | `float` | Probability of sit pose (0.7) |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

## Integration with Training Pipeline

TRON1_SF is registered in the task registry and can be used with standard training scripts:

```bash
# Train TRON1_SF with vanilla RL
python scripts/train.py --task=tron1_sf

# Train with teacher-student (if configured)
python scripts/train.py --task=tron1_sf_ts

# Play trained policy
python scripts/play.py --task=tron1_sf --load_run=<run_name>
```

The environment exports policies using the standard `PolicyExporter` for deployment:

```python
from legged_gym.utils.helpers import PolicyExporter

# Export for deployment
exporter = PolicyExporter(actor_critic)
exporter.export(path, env_cfg, export_onnx=True, train_cfg=train_cfg)
```

**Sources:** [legged_gym/utils/helpers.py:180-208]()

---

## Configuration Requirements

The TRON1_SF environment expects the following configuration structure:

```python
class TRON1SFCfg:
    class env:
        num_envs = 4096
        num_observations = 330  # 33 × 10 frames
        num_single_obs = 33
        num_privileged_obs = ~455  # 91 × 5 frames (depends on c_frame_stack)
        num_single_privileged_obs = ~91
        num_actions = 8
        frame_stack = 10
        c_frame_stack = 5
        
    class init_state:
        sit_init_percent = 0.7
        sit_pos = [0.0, 0.0, 0.3]  # Example values
        sit_joint_angles = {
            "left_abad_joint": 0.0,
            "left_hip_joint": 1.0,
            "left_knee_joint": -2.0,
            "left_ankle_joint": 1.0,
            # ... (right leg joints)
        }
    
    class rewards:
        scales = {
            "feet_air_time": 0.25,
            "feet_distance": -0.1,
            "no_fly": 1.0,
            "hip_pos_zero_command": -0.5,
            "keep_ankle_pitch_zero_in_air": 0.3,
            "foot_flat": 0.5,
            # ... (other rewards from LeggedRobot)
        }
        foot_distance_threshold = 0.2  # meters
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

# Page: G1 Humanoid

# G1 Humanoid

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)
- [resources/robots/g1_description/g1_lab_cfg.py](resources/robots/g1_description/g1_lab_cfg.py)

</details>



This page documents the Unitree G1 humanoid robot environment configurations in LeggedGym-Ex. The G1 is a full-size humanoid robot with two available configurations: a 12-DOF lower-body variant focused on bipedal locomotion and a 29-DOF full-body variant supporting whole-body control. This page covers the motor specifications, actuator configurations, and DeepMimic integration for imitation learning.

For information about bipedal locomotion with smaller robots, see [TRON1 Environments](#4.3). For quadrupedal locomotion, see [Go2 Environments](#4.2).

---

## System Overview

The G1 humanoid represents the most complex robot platform in LeggedGym-Ex, with support for both leg-only control (12 DOF) and full-body control (29 DOF including arms, waist, and hands). The primary implementation focuses on DeepMimic-based imitation learning for natural humanoid motion.

**Key Characteristics:**

| Attribute | 12-DOF Variant | 29-DOF Variant |
|-----------|----------------|----------------|
| **Controlled Joints** | Legs only (6 per leg) | Full body (legs, waist, arms, hands) |
| **Total DOF** | 12 | 29 |
| **Primary Methods** | DeepMimic imitation | DeepMimic full-body |
| **Motor Types** | 3 types (hip, knee, ankle) | 4 types (N7520, N5020, W4010) |
| **Max Torque** | 139 Nm (knee/hip_roll) | 139 Nm (N7520-22.5) |
| **Control Mode** | Position + PD gains | Position + PD gains |

**Sources:** [README.md:46](), [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

---

## G1 Robot Configurations

### Configuration Architecture

```mermaid
graph TB
    subgraph "Robot Platform"
        G1["Unitree G1 Humanoid<br/>Full-size humanoid platform"]
    end
    
    subgraph "12-DOF Configuration"
        Config12["g1_12dof.urdf<br/>Legs Only"]
        
        Config12 --> Hip12["6 Hip Joints<br/>pitch/roll/yaw per leg"]
        Config12 --> Knee12["2 Knee Joints<br/>pitch"]
        Config12 --> Ankle12["4 Ankle Joints<br/>pitch/roll per leg"]
        
        Hip12 --> Motors12A["hip_pitch: 88 Nm, 32 rad/s"]
        Hip12 --> Motors12B["hip_roll: 139 Nm, 20 rad/s"]
        Hip12 --> Motors12C["hip_yaw: 88 Nm, 32 rad/s"]
        Knee12 --> Motors12D["knee: 139 Nm, 20 rad/s"]
        Ankle12 --> Motors12E["ankle: 50 Nm, 37 rad/s"]
    end
    
    subgraph "29-DOF Configuration"
        Config29["g1_29dof.urdf<br/>Full Body"]
        
        Config29 --> Legs29["12 Leg Joints<br/>Same as 12-DOF"]
        Config29 --> Waist29["3 Waist Joints<br/>yaw/roll/pitch"]
        Config29 --> Arms29["10 Arm Joints<br/>shoulder/elbow/wrist"]
        Config29 --> Hands29["4 Hand Joints<br/>wrist pitch/yaw"]
        
        Legs29 --> Motors29A["N7520-14.3: 88 Nm, 32 rad/s<br/>hip_pitch, hip_yaw, waist_yaw"]
        Legs29 --> Motors29B["N7520-22.5: 139 Nm, 20 rad/s<br/>hip_roll, knee"]
        Waist29 --> Motors29C["N5020-16: 25 Nm, 37 rad/s<br/>shoulder, elbow, ankle, waist_roll/pitch"]
        Hands29 --> Motors29D["W4010-25: 5 Nm, 22 rad/s<br/>wrist_pitch, wrist_yaw"]
    end
    
    G1 --> Config12
    G1 --> Config29
    
    subgraph "Actuator Configuration"
        ActCfg["G1_12DOF_ACTUATOR_CFG<br/>G1_29DOF_ACTUATOR_CFG"]
        
        ActCfg --> DCMotor["DCMotorCfg<br/>IsaacLab actuator model"]
        
        DCMotor --> Limits["effort_limit<br/>saturation_effort<br/>velocity_limit"]
        DCMotor --> Params["stiffness: 0.0<br/>damping: 0.0<br/>armature: 0.01"]
    end
    
    Config12 -.uses.-> ActCfg
    Config29 -.uses.-> ActCfg
```

**Analysis:** The G1 platform supports two distinct control configurations. The 12-DOF variant focuses exclusively on bipedal locomotion with 6 DOF per leg (3 hip, 1 knee, 2 ankle). The 29-DOF variant adds full upper-body control including a 3-DOF waist, 5-DOF arms, and wrist articulation. Both configurations use position control with PD gains applied in `_compute_torques` rather than at the actuator level (stiffness/damping set to 0.0).

**Sources:** [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

---

## Motor Specifications

### 12-DOF Actuator Configuration

The 12-DOF configuration uses three motor types optimized for bipedal locomotion:

| Joint Pattern | Motor Type | Effort Limit | Velocity Limit | Armature |
|---------------|------------|--------------|----------------|----------|
| `.*_hip_pitch_joint` | hip_pitch | 88.0 Nm | 32.0 rad/s | 0.01 |
| `.*_hip_roll_joint` | hip_roll | 139.0 Nm | 20.0 rad/s | 0.01 |
| `.*_hip_yaw_joint` | hip_yaw | 88.0 Nm | 32.0 rad/s | 0.01 |
| `.*_knee_joint` | knee | 139.0 Nm | 20.0 rad/s | 0.01 |
| `.*_ankle_pitch_joint`, `.*_ankle_roll_joint` | ankle | 50.0 Nm | 37.0 rad/s | 0.01 |

**Key Design Choices:**
- **Hip roll** and **knee** joints have the highest torque capacity (139 Nm) to support body weight during stance
- **Ankle** joints are fastest (37 rad/s) to enable quick foot placement adjustments
- **Hip pitch/yaw** balanced at 88 Nm for forward motion and steering
- All actuators set `stiffness=0.0` and `damping=0.0` because PD control is applied in the environment's `_compute_torques` method

**Sources:** [resources/robots/g1_description/g1_lab_cfg.py:5-51]()

### 29-DOF Actuator Configuration

The 29-DOF configuration uses four motor types matching physical motor models:

```mermaid
graph LR
    subgraph "Motor Types"
        N7520_14["N7520-14.3<br/>88 Nm, 32 rad/s"]
        N7520_22["N7520-22.5<br/>139 Nm, 20 rad/s"]
        N5020["N5020-16<br/>25 Nm, 37 rad/s"]
        W4010["W4010-25<br/>5 Nm, 22 rad/s"]
    end
    
    subgraph "Joint Assignments"
        N7520_14 --> Joints14["hip_pitch<br/>hip_yaw<br/>waist_yaw"]
        N7520_22 --> Joints22["hip_roll<br/>knee"]
        N5020 --> Joints5020["shoulder<br/>elbow<br/>ankle<br/>waist_roll/pitch<br/>wrist_roll"]
        W4010 --> JointsW["wrist_pitch<br/>wrist_yaw"]
    end
    
    subgraph "Regex Patterns"
        Joints14 -.matches.-> R14[".*_hip_pitch_.*<br/>.*_hip_yaw_.*<br/>waist_yaw_joint"]
        Joints22 -.matches.-> R22[".*_hip_roll_.*<br/>.*_knee_.*"]
        Joints5020 -.matches.-> R5020[".*_shoulder_.*<br/>.*_elbow_.*<br/>.*_ankle_.*<br/>waist_roll/pitch_joint<br/>.*_wrist_roll.*"]
        JointsW -.matches.-> RW[".*_wrist_pitch.*<br/>.*_wrist_yaw.*"]
    end
```

**Motor Selection Strategy:**
- **N7520-22.5** (strongest): Hip roll and knee for weight support during single-leg stance
- **N7520-14.3** (high torque, fast): Hip pitch/yaw and waist yaw for body orientation
- **N5020-16** (medium): Shoulders, elbows, ankles, waist roll/pitch for manipulation and balance
- **W4010-25** (weakest, precise): Wrist pitch/yaw for end-effector orientation

**Sources:** [resources/robots/g1_description/g1_lab_cfg.py:54-98]()

---

## DeepMimic Integration

The G1 environment integrates DeepMimic for reference motion imitation:

```mermaid
graph TB
    subgraph "Training Pipeline"
        RefMotion["Reference Motion Data<br/>Human motion capture<br/>Keyframe trajectories"]
        
        DeepMimic["DeepMimic Environment<br/>Imitation learning"]
        
        RefMotion --> DeepMimic
    end
    
    subgraph "Observation Space"
        DeepMimic --> PropObs["Proprioceptive<br/>Joint positions/velocities<br/>Base orientation<br/>Linear/angular velocity"]
        
        DeepMimic --> RefObs["Reference State<br/>Target joint positions<br/>Target velocities<br/>Target base pose"]
        
        DeepMimic --> PhaseObs["Phase Information<br/>Motion cycle time<br/>Keyframe index"]
    end
    
    subgraph "Reward Components"
        PropObs --> PoseReward["Pose Imitation Reward<br/>Joint position tracking"]
        PropObs --> VelReward["Velocity Imitation Reward<br/>Joint velocity tracking"]
        RefObs --> PoseReward
        RefObs --> VelReward
        
        PoseReward --> TotalReward["Total Reward<br/>Weighted sum"]
        VelReward --> TotalReward
        
        PhaseReward["Phase Reward<br/>Motion timing alignment"] --> TotalReward
        EndEffReward["End Effector Reward<br/>Hand/foot position tracking"] --> TotalReward
    end
    
    subgraph "Action Space"
        TotalReward --> Policy["Actor Network<br/>Position targets"]
        
        Policy --> PDControl["PD Controller<br/>_compute_torques"]
        
        PDControl --> Torques["Joint Torques<br/>Applied to simulator"]
    end
```

**DeepMimic Characteristics:**
- **Reference motion tracking**: Policy learns to follow pre-recorded motion sequences
- **Phase-based rewards**: Reward components weighted by motion phase (stance vs. swing)
- **Multi-objective optimization**: Balance pose accuracy, velocity smoothness, and timing
- **Curriculum learning**: Progressive motion difficulty (simple walk → complex behaviors)

**Sources:** [README.md:46](), [README.md:69]()

---

## Environment Class Structure

### G1 Environment Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>External framework base"]
    
    LeggedRobot["LeggedRobot<br/>Core RL environment<br/>Observation/reward/reset"]
    
    LeggedRobotTS["LeggedRobotTS<br/>Teacher-Student variant<br/>Privileged observations"]
    
    G1Env["G1 Environment<br/>(inferred structure)<br/>G1-specific configs"]
    
    G1DeepMimic["G1 DeepMimic<br/>Reference motion tracking<br/>Imitation rewards"]
    
    BaseTask --> LeggedRobot
    LeggedRobot --> LeggedRobotTS
    LeggedRobotTS --> G1Env
    G1Env --> G1DeepMimic
    
    subgraph "Configuration"
        G1Cfg["G1Cfg<br/>Environment parameters"]
        G1CfgPPO["G1CfgPPO<br/>PPO hyperparameters"]
        
        G1Cfg -.configures.-> G1Env
        G1CfgPPO -.configures.-> G1Env
    end
    
    subgraph "Actuator Models"
        ActCfg12["G1_12DOF_ACTUATOR_CFG"]
        ActCfg29["G1_29DOF_ACTUATOR_CFG"]
        
        ActCfg12 -.used by.-> G1Env
        ActCfg29 -.used by.-> G1Env
    end
```

**Architecture Notes:**
- G1 likely inherits from `LeggedRobotTS` to leverage teacher-student framework for complex humanoid control
- Actuator configurations defined separately in [resources/robots/g1_description/g1_lab_cfg.py]() for IsaacLab backend
- DeepMimic variant extends base G1 environment with reference motion tracking and imitation rewards
- Both 12-DOF and 29-DOF configurations share the same environment class structure with different URDF/actuator configs

**Sources:** [resources/robots/g1_description/g1_lab_cfg.py:1-98](), [README.md:46]()

---

## Control and Actuation

### PD Control Implementation

The G1 uses position control with separate PD gains:

```mermaid
graph LR
    Policy["Actor Network<br/>Outputs position targets"] --> ActionBuffer["Action Buffer<br/>Target positions"]
    
    ActionBuffer --> Compute["_compute_torques()<br/>PD control law"]
    
    State["Simulator State<br/>dof_pos, dof_vel"] --> Compute
    
    PDGains["PD Gains<br/>env.cfg.control.stiffness<br/>env.cfg.control.damping"] --> Compute
    
    Compute --> Formula["τ = Kp(q_target - q) + Kd(0 - q̇)"]
    
    Formula --> Clipped["Torque Clipping<br/>±effort_limit"]
    
    Clipped --> Simulator["Physics Simulator<br/>Isaac Gym/Genesis/Lab"]
```

**Control Flow:**
1. **Policy output**: Actor network produces target joint positions (12 or 29 dimensions)
2. **PD computation**: `_compute_torques()` calculates torques using: `torque = stiffness * (target - current_pos) + damping * (0 - current_vel)`
3. **Torque clipping**: Output clamped to `effort_limit` (88-139 Nm for legs, 5-25 Nm for arms)
4. **Simulator application**: Clipped torques applied to actuators in physics engine

**Why stiffness/damping are 0.0 in actuator configs:** The `DCMotorCfg` sets these to 0.0 because PD control happens in the environment's `_compute_torques` method, not in the actuator model. This gives explicit control over gains and allows them to be randomized for domain randomization.

**Sources:** [resources/robots/g1_description/g1_lab_cfg.py:10-12](), [resources/robots/g1_description/g1_lab_cfg.py:60-62]()

---

## Training and Deployment

### Training Configuration

**Typical training setup for G1 DeepMimic:**

```bash
# Set simulator backend (requires Python 3.10+ for Genesis/IsaacLab)
export SIMULATOR=genesis  # or isaaclab

# Train G1 DeepMimic environment
python scripts/train.py --task=g1_mimic --num_envs=4096
```

**Configuration Structure:**

| Parameter | 12-DOF Value | 29-DOF Value | Purpose |
|-----------|--------------|--------------|---------|
| `num_actions` | 12 | 29 | Position targets per timestep |
| `num_observations` | ~45-60 | ~85-100 | Proprioceptive state dims |
| `frame_stack` | 5-10 | 5-10 | Observation history |
| `control.stiffness` | 80-150 | 80-150 | PD proportional gain |
| `control.damping` | 3-10 | 3-10 | PD derivative gain |
| `control.decimation` | 4 | 4 | Control freq = sim_freq / decimation |

**Observation Composition:**
- **Base state**: Linear velocity (3), angular velocity (3), projected gravity (3), base orientation (4)
- **Joint state**: DOF positions (12/29), DOF velocities (12/29), previous actions (12/29)
- **Reference state** (DeepMimic): Target joint positions (12/29), target base pose (7)
- **Phase info** (DeepMimic): Motion phase (1), cycle time (1)

**Sources:** [README.md:46](), [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

### Deployment Workflow

```mermaid
graph LR
    subgraph "Training"
        Train["Train G1 DeepMimic<br/>4096 parallel envs"]
        Checkpoint["Save Checkpoint<br/>logs/g1_mimic/model_*.pt"]
        Train --> Checkpoint
    end
    
    subgraph "Export"
        Export["PolicyExporter<br/>Select TS variant"]
        TorchScript["Export TorchScript<br/>g1_policy.pt"]
        ONNX["Export ONNX<br/>g1_policy.onnx"]
        
        Checkpoint --> Export
        Export --> TorchScript
        Export --> ONNX
    end
    
    subgraph "Deployment"
        Play["play.py<br/>Evaluation script"]
        Real["Real G1 Robot<br/>(future work)"]
        
        TorchScript --> Play
        ONNX --> Real
    end
```

**Current Status:**
- **Simulation**: G1 DeepMimic demo available (see [README.md:46]() gallery)
- **Real robot**: Not yet deployed (unlike GO2 and TRON1_PF which have real-world videos)
- **Export format**: Teacher-Student variant exporter recommended for G1 due to observation history

**Sources:** [README.md:43-46]()

---

## Comparison with Other Robots

| Aspect | GO2 (Quadruped) | TRON1 (Biped) | G1 (Humanoid) |
|--------|----------------|---------------|---------------|
| **DOF** | 12 | 6-8 | 12-29 |
| **Legs** | 4 | 2 | 2 |
| **Arms** | ✗ | ✗ | ✓ (29-DOF only) |
| **Max Torque** | ~40 Nm | ~80 Nm | 139 Nm |
| **Primary Methods** | WTW, TS, EE, CAT, DreamWaQ | TS, EE | DeepMimic, TS |
| **Real Deployment** | ✓ Video available | ✓ Video available | ✗ In progress |
| **Complexity** | Medium | Low | High |
| **Stability** | High (4 legs) | Medium (2 legs) | Low (2 legs, heavy) |

**G1 Unique Challenges:**
- **High-dimensional action space**: 29 DOF requires more training samples
- **Balance complexity**: Humanoid balance more difficult than quadruped or simple biped
- **Full-body coordination**: Arms, waist, and legs must coordinate for natural motion
- **Imitation learning**: DeepMimic requires high-quality reference motions and careful reward tuning

**Sources:** [README.md:43-46](), [resources/robots/g1_description/g1_lab_cfg.py:1-98]()

---

## Future Developments

Based on the codebase TODO list and current implementation status:

**Current Status:**
- ✓ DeepMimic integration completed (2026/02/28)
- ✓ IsaacSim simulator support added (2026/02/15)
- ✓ Basic G1 12-DOF and 29-DOF configurations

**Future Work:**
- Real robot deployment and testing
- Additional RL methods beyond DeepMimic (WTW, EE variants)
- Multi-skill policies (locomotion + manipulation)
- Sim-to-real transfer validation
- Performance benchmarks against other humanoid platforms

**Sources:** [README.md:59-71]()

---

# Page: Training and Deployment

# Training and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



This page documents the complete training-to-deployment pipeline in LeggedGym-Ex, covering the workflow from initial policy training through model export to real robot deployment. The pipeline consists of five distinct phases: configuration, training, checkpointing, export, and deployment. Each phase uses specific utilities and follows well-defined patterns to ensure consistency across different robot platforms and RL methods.

**Scope**: This page focuses on the practical workflow of training policies and deploying them. For detailed information about specific RL algorithms, see [Page 4](#4). For configuration parameters, see [Page 8](#8). For the underlying simulator abstractions, see [Page 3](#3).

---

## Training Workflow Overview

The training workflow follows a standardized pipeline regardless of which robot or RL method is being used. The task registry acts as the central factory for creating environments and algorithm runners.

```mermaid
flowchart TB
    subgraph Configuration["Configuration Phase"]
        A1["task_registry.get_cfgs()"]
        A2["Returns: env_cfg, train_cfg"]
        A3["update_cfg_from_args()"]
        A1 --> A2
        A2 --> A3
    end
    
    subgraph Training["Training Phase"]
        B1["task_registry.make_env()"]
        B2["Environment Instance<br/>LeggedRobot subclass"]
        B3["task_registry.make_alg_runner()"]
        B4["OnPolicyRunner<br/>PPO algorithm"]
        B5["runner.learn()"]
        
        B1 --> B2
        B2 --> B3
        B3 --> B4
        B4 --> B5
    end
    
    subgraph Checkpointing["Checkpointing Phase"]
        C1["runner.save()"]
        C2["logs/experiment_name/run_name/"]
        C3["model_*.pt files"]
        C4["Saved every 500 iterations"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
    end
    
    subgraph Export["Export Phase"]
        D1["PolicyExporter variants"]
        D2["torch.jit.script()"]
        D3["exported/*.pt files"]
        D4["Optional: torch.onnx.export()"]
        
        D1 --> D2
        D2 --> D3
        D1 --> D4
    end
    
    subgraph Deployment["Deployment Phase"]
        E1["play.py script"]
        E2["Load exported policy"]
        E3["interaction_loop()"]
        E4["Real robot or evaluation"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    Configuration --> Training
    Training --> Checkpointing
    Checkpointing --> Export
    Export --> Deployment
    
    B5 -.iteration loop.-> C1
```

**Sources**: [legged_gym/scripts/play.py:219-250](), [legged_gym/utils/helpers.py:102-139]()

---

## Configuration Phase

Before training begins, the system loads two configuration objects: `env_cfg` (environment parameters) and `train_cfg` (training hyperparameters). These configurations define every aspect of the training run.

### Configuration Loading

The task registry retrieves configurations based on the task name:

| Step | Function | Returns | Purpose |
|------|----------|---------|---------|
| 1 | `task_registry.get_cfgs(name=args.task)` | `env_cfg, train_cfg` | Load base configurations |
| 2 | `update_cfg_from_args(env_cfg, cfg_train, args)` | Updated configs | Override with CLI arguments |
| 3 | `task_registry.make_env(name, args, env_cfg)` | `env, env_cfg` | Instantiate environment |

### Command Line Arguments

```mermaid
graph LR
    subgraph CLI["Command Line Arguments"]
        task["--task<br/>Task name"]
        num_envs["--num_envs<br/>Parallel environments"]
        max_iters["--max_iterations<br/>Training duration"]
        resume["--resume<br/>Continue training"]
        ckpt["--ckpt<br/>Checkpoint iteration"]
        load_run["--load_run<br/>Run directory"]
        wandb["--sync_wandb<br/>Enable W&B logging"]
    end
    
    subgraph Update["update_cfg_from_args()"]
        env_update["env_cfg.env.num_envs = args.num_envs"]
        train_update["cfg_train.runner.max_iterations"]
        resume_update["cfg_train.runner.resume"]
        ckpt_update["cfg_train.runner.checkpoint"]
    end
    
    task --> Update
    num_envs --> env_update
    max_iters --> train_update
    resume --> resume_update
    ckpt --> ckpt_update
```

**Key configuration parameters**:
- `args.task`: Specifies robot + method (e.g., `"go2_wtw"`, `"tron1_sf_ee"`)
- `args.num_envs`: Overrides default parallel environment count (default: 4096)
- `args.max_iterations`: Training duration in policy update iterations
- `args.resume`: Load checkpoint and continue training
- `args.ckpt`: Specific checkpoint iteration to load (-1 for latest)

**Sources**: [legged_gym/utils/helpers.py:102-139](), [legged_gym/utils/helpers.py:141-167]()

---

## Training Loop Execution

Once configuration is complete, the training loop executes through the PPO runner. The system collects experience in parallel environments, updates the policy, and periodically saves checkpoints.

### PPO Training Loop Structure

```mermaid
flowchart TB
    subgraph Initialization["Initialization"]
        I1["OnPolicyRunner.__init__()"]
        I2["Create actor-critic network"]
        I3["Create optimizer"]
        I4["Initialize storage buffers"]
        
        I1 --> I2
        I2 --> I3
        I3 --> I4
    end
    
    subgraph Collection["Experience Collection"]
        C1["for step in num_steps_per_env"]
        C2["obs = env.get_observations()"]
        C3["actions = actor_critic.act()"]
        C4["obs, rewards, dones = env.step()"]
        C5["storage.add_transitions()"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
        C5 -.next step.-> C1
    end
    
    subgraph Update["Policy Update"]
        U1["storage.compute_returns()"]
        U2["for mini_batch in dataset"]
        U3["Compute PPO loss"]
        U4["optimizer.step()"]
        U5["Update learning rate"]
        
        U1 --> U2
        U2 --> U3
        U3 --> U4
        U4 --> U5
        U5 -.next batch.-> U2
    end
    
    subgraph Checkpoint["Checkpointing"]
        K1["if it % save_interval == 0"]
        K2["runner.save()"]
        K3["torch.save actor_critic.state_dict"]
        K4["torch.save optimizer.state_dict"]
        
        K1 --> K2
        K2 --> K3
        K3 --> K4
    end
    
    Initialization --> Collection
    Collection --> Update
    Update --> Checkpoint
    Checkpoint -.iteration loop.-> Collection
```

### Checkpoint File Structure

Checkpoints are saved to `logs/{experiment_name}/{run_name}/` with the following structure:

| File Pattern | Contents | Frequency |
|--------------|----------|-----------|
| `model_{iteration}.pt` | Actor-critic network state | Every 500 iterations |
| `optimizer_{iteration}.pt` | Optimizer state (Adam) | Every 500 iterations |
| `estimator_{iteration}.pt` | Estimator network state (EE methods only) | Every 500 iterations |

**Sources**: Based on RSL-RL runner pattern (external dependency)

---

## Running Inference with play.py

The `play.py` script provides an interactive environment for testing trained policies. It loads a trained checkpoint, creates an evaluation environment, and runs an interaction loop with optional joystick control and visualization.

### play.py Execution Flow

```mermaid
flowchart TB
    subgraph Initialization["Initialization - play() function"]
        P1["parse args with get_args()"]
        P2["task_registry.get_cfgs()"]
        P3["override_configs()"]
        P4["task_registry.make_env()"]
        P5["task_registry.make_alg_runner()"]
        P6["runner.get_inference_policy()"]
        
        P1 --> P2
        P2 --> P3
        P3 --> P4
        P4 --> P5
        P5 --> P6
    end
    
    subgraph Export["Policy Export"]
        E1["export_policy()"]
        E2["Select PolicyExporter variant"]
        E3["torch.jit.script()"]
        E4["Optional: torch.onnx.export()"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
    
    subgraph Loop["Interaction Loop - interaction_loop()"]
        L1["Initialize Logger"]
        L2["Setup Joystick if needed"]
        L3["for i in range(10*max_episode_length)"]
        L4["Update commands from joystick"]
        L5["Set camera to follow robot"]
        L6["Get observations by task type"]
        L7["actions = policy(obs)"]
        L8["obs, rewards, dones = env.step()"]
        L9["logger.log_states()"]
        L10["logger.log_rewards()"]
        L11["time.sleep() for real-time"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
        L4 --> L5
        L5 --> L6
        L6 --> L7
        L7 --> L8
        L8 --> L9
        L9 --> L10
        L10 --> L11
        L11 -.next iteration.-> L3
    end
    
    Initialization --> Export
    Export --> Loop
```

### Configuration Overrides for Testing

The `override_configs()` function modifies environment parameters for evaluation:

| Parameter | Training Value | Testing Value | Reason |
|-----------|---------------|---------------|---------|
| `env.num_envs` | 4096 | min(4096, 16) | Reduce compute for visualization |
| `terrain.num_rows` | 10 | 2 | Smaller terrain grid |
| `terrain.num_cols` | 20 | 2 | Smaller terrain grid |
| `terrain.curriculum` | True | False | Fixed terrain difficulty |
| `terrain.selected` | False | True | Manual terrain selection |
| `env.debug` | False | True | Enable debug visualizations |

**Sources**: [legged_gym/scripts/play.py:13-73]()

### Task-Specific Observation Handling

Different RL methods require different observation structures. The interaction loop branches based on task name:

```mermaid
graph TD
    subgraph TaskDetection["Task Type Detection"]
        T1["Check task name string"]
        T2["'ts' in task_name or 'cat' in task_name"]
        T3["'ee' in task_name"]
        T4["'dreamwaq' in task_name"]
        T5["else: vanilla"]
        
        T1 --> T2
        T1 --> T3
        T1 --> T4
        T1 --> T5
    end
    
    subgraph Observations["get_observations() return values"]
        O1["Teacher-Student:<br/>obs_buf, privileged_obs_buf,<br/>obs_history, critic_obs"]
        O2["Explicit Estimator:<br/>estimator_features,<br/>estimator_labels, _"]
        O3["DreamWaQ:<br/>obs_buf, privileged_obs_buf,<br/>obs_history, explicit_labels,<br/>next_states"]
        O4["Vanilla:<br/>obs"]
        
        T2 --> O1
        T3 --> O2
        T4 --> O3
        T5 --> O4
    end
    
    subgraph PolicyCall["Policy Invocation"]
        A1["actions = policy(obs_buf, obs_history)"]
        A2["actions = policy(estimator_features)"]
        A3["actions = policy(obs_buf, obs_history)"]
        A4["actions = policy(obs)"]
        
        O1 --> A1
        O2 --> A2
        O3 --> A3
        O4 --> A4
    end
```

**Sources**: [legged_gym/scripts/play.py:105-150]()

### Logging and Visualization

The `Logger` class tracks joint states, velocities, commands, and rewards:

| Logged Quantity | Access Path | Usage |
|-----------------|-------------|-------|
| DOF position target | `actions[robot_index, joint_index] * action_scale` | Track command following |
| DOF position actual | `env.simulator.dof_pos[robot_index, joint_index]` | Compare with target |
| DOF velocity | `env.simulator.dof_vel[robot_index, joint_index]` | Monitor dynamics |
| DOF torque | `env.simulator.torques[robot_index, joint_index]` | Check control effort |
| Base velocities | `env.simulator.base_lin_vel`, `base_ang_vel` | Verify locomotion |
| Contact forces | `env.simulator.link_contact_forces[..., feet_indices, 2]` | Gait analysis |

After `stop_state_log` steps (default: 300), the logger generates matplotlib plots showing state trajectories.

**Sources**: [legged_gym/scripts/play.py:99-188]()

---

## Policy Export System

Before deployment, trained PyTorch models must be converted to formats suitable for C++ inference or embedded systems. LeggedGym-Ex provides specialized exporter classes for each network architecture type.

### PolicyExporter Architecture

```mermaid
graph TB
    subgraph Selection["Exporter Selection - export_policy()"]
        S1["Check task name"]
        S2["'ts' in task_name or 'cat'"]
        S3["'ee' in task_name"]
        S4["'dreamwaq' in task_name"]
        S5["else: vanilla"]
        
        S1 --> S2
        S1 --> S3
        S1 --> S4
        S1 --> S5
    end
    
    subgraph Exporters["Exporter Classes"]
        E1["PolicyExporterTS"]
        E2["PolicyExporterEE"]
        E3["PolicyExporterWaQ"]
        E4["PolicyExporter"]
        E5["PolicyExporterLSTM"]
        
        S2 --> E1
        S3 --> E2
        S4 --> E3
        S5 --> E4
    end
    
    subgraph Components["Copied Components"]
        C1["TS: actor + encoder"]
        C2["EE: actor + estimator"]
        C3["WaQ: actor + vae"]
        C4["Standard: actor only"]
        C5["LSTM: actor + memory"]
        
        E1 -.copies.-> C1
        E2 -.copies.-> C2
        E3 -.copies.-> C3
        E4 -.copies.-> C4
        E5 -.copies.-> C5
    end
    
    subgraph Formats["Export Formats"]
        F1["TorchScript .pt"]
        F2["Optional ONNX .onnx"]
        
        C1 --> F1
        C2 --> F1
        C3 --> F1
        C4 --> F1
        C5 --> F1
        
        C1 -.if export_onnx.-> F2
        C2 -.if export_onnx.-> F2
        C3 -.if export_onnx.-> F2
        C4 -.if export_onnx.-> F2
    end
```

### Exporter Class Comparison

| Exporter Class | Forward Pass | Components | ONNX Inputs | Use Case |
|----------------|--------------|------------|-------------|----------|
| `PolicyExporter` | `actor(obs)` | `actor` | `nn_input` (1D) | Vanilla RL methods |
| `PolicyExporterTS` | `encoder(history)`<br/>`actor(obs + latent)` | `actor`<br/>`history_encoder` | `obs_input`<br/>`obs_history_input` | Teacher-student, CAT |
| `PolicyExporterEE` | `estimator(obs_history)`<br/>`actor(obs_history + estimated)` | `actor`<br/>`estimator` | `nn_input` (1D) | Explicit estimator |
| `PolicyExporterWaQ` | `vae.inference(history)`<br/>`actor(obs + vae_out)` | `actor`<br/>`vae` | `obs_input`<br/>`obs_history_input` | DreamWaQ |
| `PolicyExporterLSTM` | `memory(x, (h, c))`<br/>`actor(out)` | `actor`<br/>`memory (LSTM)` | N/A (stateful) | Recurrent policies |

**Sources**: [legged_gym/utils/helpers.py:180-353]()

### TorchScript Export Process

All exporters follow the same TorchScript conversion pattern:

1. **Deep copy networks to CPU**: `copy.deepcopy(actor_critic.actor).to('cpu')`
2. **Trace with torch.jit.script**: `traced_script_module = torch.jit.script(self)`
3. **Save to file**: `traced_script_module.save(path_pt)`

The filename format encodes run metadata: `{run_name}_ite{checkpoint_iteration}.pt`

**Sources**: [legged_gym/utils/helpers.py:188-208]()

### ONNX Export Process

When `--export_onnx` flag is set, exporters additionally produce ONNX format:

```python
# Example from PolicyExporterTS
dummy_obs = torch.randn(1, env_cfg.env.num_observations)
dummy_history = torch.randn(1, env_cfg.env.num_history_obs)
torch.onnx.export(
    self, 
    (dummy_obs, dummy_history),  # Example inputs
    path_onnx,
    verbose=True,
    export_params=True,
    input_names=["obs_input", "obs_history_input"],
    output_names=["nn_output"],
    opset_version=11
)
```

ONNX models enable deployment to:
- TensorRT for NVIDIA platforms
- OpenVINO for Intel platforms
- CoreML for Apple devices
- ONNX Runtime for cross-platform inference

**Sources**: [legged_gym/utils/helpers.py:234-247](), [legged_gym/utils/helpers.py:273-285](), [legged_gym/utils/helpers.py:311-324]()

---

## Exported Policy File Organization

After export, policies are organized in the logs directory:

```
logs/
└── {experiment_name}/
    └── {run_name}/
        ├── model_500.pt
        ├── model_1000.pt
        ├── ...
        ├── model_5000.pt
        └── exported/
            ├── {run_name}_ite5000.pt        # TorchScript
            └── {run_name}_ite5000.onnx      # ONNX (if enabled)
```

### Loading Exported Policies

The `get_load_path()` and `get_load_path_ee()` helper functions locate checkpoints:

```mermaid
flowchart TB
    subgraph LoadPath["get_load_path() logic"]
        L1["List runs in root directory"]
        L2["Sort runs alphabetically"]
        L3["Remove 'exported' directory"]
        L4["Select last_run or specified run"]
        L5["List model_*.pt files in run"]
        L6["Sort by iteration number"]
        L7["Select latest or specified checkpoint"]
        
        L1 --> L2
        L2 --> L3
        L3 --> L4
        L4 --> L5
        L5 --> L6
        L6 --> L7
    end
    
    subgraph LoadPathEE["get_load_path_ee() for EE methods"]
        E1["Same run/checkpoint selection"]
        E2["Find model_*.pt files"]
        E3["Find estimator_*.pt files"]
        E4["Return both paths"]
        
        E1 --> E2
        E2 --> E3
        E3 --> E4
    end
```

**Default behavior**:
- `load_run=-1`: Use most recent run directory
- `checkpoint=-1`: Use highest iteration number
- Returns full path: `{root}/{run}/model_{iteration}.pt`

**Sources**: [legged_gym/utils/helpers.py:48-100]()

---

## Deployment to Real Robots

Deployed policies run on real robot hardware using the exported TorchScript or ONNX models. The deployment environment differs significantly from simulation and requires careful consideration of latency, sensor noise, and safety constraints.

### Sim-to-Real Considerations

| Challenge | Mitigation Strategy | Implementation |
|-----------|---------------------|----------------|
| Sensor noise | Add noise during training | `cfg.noise.noise_scales`, `cfg.noise.noise_level` |
| Actuator dynamics | Domain randomization of PD gains | `cfg.domain_rand.randomize_gains` |
| Timing variability | Control delay randomization | `cfg.domain_rand.randomize_ctrl_delay` |
| Physical parameters | Mass, friction, COM randomization | `cfg.domain_rand.added_mass_range`, etc. |
| State estimation | Train explicit estimators | Estimator network predicts privileged info |

**Sources**: Based on environment configuration patterns from [legged_gym/envs/tron1_sf/tron1_sf.py:235-260]()

### Real Robot Interface Requirements

Deployed policies expect inputs in the same format as training:

**For vanilla policies**:
- Input: Single observation vector (45-61 dims depending on robot)
- Output: Joint position targets (relative to default pose)

**For teacher-student policies**:
- Input 1: Current observation (45-61 dims)
- Input 2: Observation history buffer (20 frames × obs_dims)
- Output: Joint position targets

**For explicit estimator policies**:
- Input: Observation history buffer (20 frames × obs_dims)
- Internal: Estimator predicts privileged state (24 dims)
- Output: Joint position targets

**For DreamWaQ policies**:
- Input 1: Current observation (45-61 dims)
- Input 2: Observation history buffer (20 frames × obs_dims)
- Internal: VAE inference on history
- Output: Joint position targets

### Action Scaling and Execution

Actions output by the policy must be scaled and offset before execution:

```python
# Pseudo-code for real robot deployment
raw_actions = policy(observations)  # Range: approximately [-1, 1]
dof_targets = raw_actions * action_scale + default_dof_pos

# Send to motors
for i, motor in enumerate(motors):
    motor.set_position_target(dof_targets[i])
```

Key parameters from training configuration:
- `cfg.control.action_scale`: Typically 0.25-0.5 for quadrupeds
- `cfg.init_state.default_joint_angles`: Default pose to offset from
- `cfg.control.decimation`: Simulation steps per policy step (e.g., 4)
- Control frequency: `sim_dt * decimation` (e.g., 0.02s * 4 = 50Hz)

**Sources**: Based on control patterns in base environment (referenced in architecture diagrams)

---

## Monitoring and Debugging Tools

### Joystick Control

The `--use_joystick` flag enables manual command input during evaluation:

```mermaid
graph LR
    subgraph Joystick["Joystick Input Mapping"]
        J1["Left Stick Y → -ly"]
        J2["Left Stick X → -lx"]
        J3["Right Stick X → -rx"]
    end
    
    subgraph Commands["Command Update"]
        C1["env.commands[:, 0] = -joystick.ly"]
        C2["env.commands[:, 1] = -joystick.lx"]
        C3["env.commands[:, 2] = -joystick.rx"]
    end
    
    subgraph Velocities["Velocity Commands"]
        V1["commands[0] → lin_vel_x"]
        V2["commands[1] → lin_vel_y"]
        V3["commands[2] → ang_vel_yaw"]
    end
    
    J1 --> C1
    J2 --> C2
    J3 --> C3
    
    C1 --> V1
    C2 --> V2
    C3 --> V3
```

Supported joystick types (set with `--joystick_type`):
- `xbox`: Xbox controller (default)
- `switch`: Nintendo Switch controller

**Sources**: [legged_gym/scripts/play.py:116-130]()

### Camera Following Mode

The `--follow_robot` flag makes the viewer camera track the robot during play:

```python
# From play.py interaction loop
if args.follow_robot:
    pos = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.pos, dtype=np.float32)
    lookat = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.lookat, dtype=np.float32)
    env.set_viewer_camera(pos, lookat)
```

Camera offset is configured in `env_cfg.viewer`:
- `pos`: Camera position relative to robot base (e.g., `[3.0, 3.0, 2.0]`)
- `lookat`: Look-at point relative to robot base (e.g., `[0.0, 0.0, 0.0]`)

**Sources**: [legged_gym/scripts/play.py:132-136]()

### Debug Visualization

Setting `env_cfg.env.debug = True` enables additional visualizations:
- Terrain height sampling points
- Contact force vectors
- Base velocity arrows
- Joint torque indicators

**Sources**: [legged_gym/scripts/play.py:69]()

---

## Common Deployment Workflows

### Training a New Policy

```bash
# Train GO2 with Walk These Ways method
python legged_gym/scripts/train.py --task=go2_wtw --num_envs=4096 --max_iterations=5000

# Train TRON1 with explicit estimator
python legged_gym/scripts/train.py --task=tron1_pf_ee --num_envs=4096 --max_iterations=3000

# Resume training from checkpoint
python legged_gym/scripts/train.py --task=go2_wtw --resume --load_run=Dec01_12-30-45 --ckpt=2500
```

### Evaluating a Trained Policy

```bash
# Basic evaluation
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000

# With joystick control
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --use_joystick --joystick_type=xbox

# Following camera for better visualization
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --follow_robot

# Export to ONNX for deployment
python legged_gym/scripts/play.py --task=go2_wtw --ckpt=5000 --export_onnx
```

### Testing Different Terrains

Modify terrain configuration in `play.py` to test specific terrain types:

```python
# Uncomment desired terrain in override_configs()
# Stairs
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.pyramid_stairs_terrain",
    "step_width": 0.31, 
    "step_height": -0.1, 
    "platform_size": 3.0
}

# Slopes
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.pyramid_sloped_terrain",
    "slope": -0.4, 
    "platform_size": 3.0
}

# Random obstacles
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.discrete_obstacles_terrain",
    "max_height": 0.1,
    "min_size": 1.0,
    "max_size": 2.0,
    "num_rects": 20,
    "platform_size": 3.0
}
```

**Sources**: [legged_gym/scripts/play.py:37-66]()

---

## Summary

The LeggedGym-Ex training and deployment pipeline provides a complete workflow from initial policy training through real robot deployment. Key features include:

1. **Standardized training pipeline**: Task registry factory pattern ensures consistency across methods
2. **Flexible checkpointing**: Save every 500 iterations with metadata-rich filenames
3. **Multi-format export**: TorchScript for C++ deployment, ONNX for embedded systems
4. **Method-specific exporters**: Automatic selection based on network architecture
5. **Interactive evaluation**: Joystick control, camera following, debug visualization
6. **Real robot support**: Domain randomization and state estimation for sim-to-real transfer

The modular design allows researchers to train policies with complex architectures (teacher-student, explicit estimators, VAE-based) and deploy them with minimal code changes.

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



## Purpose and Scope

This document describes the training pipeline from configuration loading through model checkpointing. It covers the configuration system, environment initialization via the task registry, the PPO training loop, reward computation, and checkpoint management. For information about running trained policies in evaluation mode, see [Running Inference](#5.2). For exporting trained models to deployment formats, see [Policy Export](#5.3).

---

## Configuration System

The training pipeline begins with two configuration classes that define all environment and training parameters:

- **`LeggedRobotCfg`** - Environment configuration (observations, rewards, domain randomization, terrain, etc.)
- **`LeggedRobotCfgPPO`** - Training algorithm configuration (PPO hyperparameters, network architecture, runner settings)

### Configuration Structure

```mermaid
graph TB
    subgraph "Configuration Classes"
        EnvCfg["LeggedRobotCfg"]
        PPOCfg["LeggedRobotCfgPPO"]
        
        EnvCfg --> EnvParams["env<br/>- num_envs: 4096<br/>- num_observations<br/>- num_actions<br/>- episode_length_s"]
        EnvCfg --> TerrainParams["terrain<br/>- mesh_type<br/>- curriculum<br/>- measure_heights"]
        EnvCfg --> RewardParams["rewards.scales<br/>- tracking_lin_vel<br/>- dof_vel<br/>- collision<br/>- only_positive_rewards"]
        EnvCfg --> DRParams["domain_rand<br/>- friction_range<br/>- added_mass_range<br/>- push_robots"]
        EnvCfg --> ControlParams["control<br/>- dt: 0.02<br/>- decimation: 4<br/>- stiffness/damping"]
        
        PPOCfg --> PolicyParams["policy<br/>- actor_hidden_dims<br/>- critic_hidden_dims<br/>- init_noise_std"]
        PPOCfg --> AlgParams["algorithm<br/>- learning_rate: 1e-3<br/>- num_learning_epochs: 5<br/>- clip_param: 0.2<br/>- gamma: 0.99"]
        PPOCfg --> RunnerParams["runner<br/>- num_steps_per_env: 24<br/>- max_iterations: 1500<br/>- save_interval: 50"]
    end
    
    subgraph "Configuration Loading"
        TaskRegistry["task_registry.make_env()"]
        UpdateFromArgs["helpers.update_cfg_from_args()"]
        ClassToDict["helpers.class_to_dict()"]
        
        EnvCfg --> TaskRegistry
        PPOCfg --> TaskRegistry
        TaskRegistry --> UpdateFromArgs
        UpdateFromArgs --> ClassToDict
    end
    
    subgraph "Parsed Configuration"
        ParsedCfg["Parsed in _parse_cfg()"]
        ParsedCfg --> DT["self.dt = sim.dt * control.decimation"]
        ParsedCfg --> RewardScales["self.reward_scales = dict"]
        ParsedCfg --> CommandRanges["self.command_ranges = dict"]
        ParsedCfg --> MaxEpisodeLength["self.max_episode_length"]
    end
    
    ClassToDict --> ParsedCfg
```

**Sources:** 
- [legged_gym/envs/base/legged_robot_config.py:1-328]()
- [legged_gym/utils/helpers.py:10-34]()
- [legged_gym/utils/helpers.py:102-139]()
- [legged_gym/envs/base/legged_robot.py:444-465]()

### Configuration Parameters

| Category | Key Parameters | Default Values | Purpose |
|----------|---------------|----------------|---------|
| **Environment** | `num_envs`<br/>`num_observations`<br/>`num_actions`<br/>`episode_length_s` | 4096<br/>48<br/>12<br/>20 | Parallel simulation count<br/>Observation vector size<br/>Action vector size<br/>Episode duration |
| **Control** | `dt`<br/>`decimation`<br/>`control_type` | 0.02<br/>4<br/>'P' | Control frequency (50Hz)<br/>Actions per policy step<br/>Position/Velocity/Torque |
| **Rewards** | `tracking_lin_vel`<br/>`dof_vel`<br/>`collision`<br/>`only_positive_rewards` | 1.0<br/>-5e-4<br/>-1.0<br/>True | Track velocity commands<br/>Penalize joint velocities<br/>Penalize collisions<br/>Clip negative rewards |
| **PPO Algorithm** | `learning_rate`<br/>`num_learning_epochs`<br/>`num_mini_batches`<br/>`clip_param` | 1e-3<br/>5<br/>4<br/>0.2 | Optimizer learning rate<br/>Epochs per iteration<br/>Minibatch count<br/>PPO clipping parameter |
| **Runner** | `num_steps_per_env`<br/>`max_iterations`<br/>`save_interval` | 24<br/>1500<br/>50 | Rollout steps per iteration<br/>Total training iterations<br/>Checkpoint frequency |

**Sources:**
- [legged_gym/envs/base/legged_robot_config.py:4-20]()
- [legged_gym/envs/base/legged_robot_config.py:74-83]()
- [legged_gym/envs/base/legged_robot_config.py:117-133]()
- [legged_gym/envs/base/legged_robot_config.py:279-328]()

---

## Environment Initialization

### Task Registry and Environment Creation

The task registry serves as a factory for creating configured environments. It handles:
1. Loading configuration classes
2. Creating the simulator backend
3. Instantiating the environment class
4. Updating configuration from command-line arguments

```mermaid
graph LR
    subgraph "Task Registration"
        TaskName["task='go2_wtw'"]
        Registry["task_registry.task_class_dict"]
        Registry --> EnvClass["GO2WTW"]
        Registry --> EnvCfg["GO2WTWCfg"]
        Registry --> PPOCfg["GO2WTWCfgPPO"]
    end
    
    subgraph "make_env() Function"
        MakeEnv["task_registry.make_env()"]
        TaskName --> MakeEnv
        MakeEnv --> LoadCfg["Load EnvCfg, CfgPPO"]
        LoadCfg --> UpdateCfg["update_cfg_from_args()"]
        UpdateCfg --> CreateSim["Create Simulator Backend"]
        CreateSim --> InitEnv["EnvClass.__init__()"]
    end
    
    subgraph "Environment __init__"
        InitEnv --> ParseCfg["_parse_cfg()"]
        ParseCfg --> CreateSimCall["super().__init__()<br/>calls Simulator"]
        CreateSimCall --> InitBuffers["_init_buffers()"]
        InitBuffers --> PrepareRewards["_prepare_reward_function()"]
        PrepareRewards --> InitDone["self.init_done = True"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:17-35]()
- [legged_gym/utils/helpers.py:102-139]()
- [legged_gym/envs/base/legged_robot.py:444-465]()

### Buffer Initialization

During environment initialization, `_init_buffers()` creates all tensors needed for training:

| Buffer | Shape | Purpose |
|--------|-------|---------|
| `self.obs_buf` | `(num_envs, num_observations)` | Current observations for actor |
| `self.privileged_obs_buf` | `(num_envs, num_privileged_obs)` | Privileged observations for critic |
| `self.rew_buf` | `(num_envs,)` | Reward for current step |
| `self.reset_buf` | `(num_envs,)` | Environment reset flags |
| `self.actions` | `(num_envs, num_actions)` | Current action commands |
| `self.last_actions` | `(num_envs, num_actions)` | Previous step actions |
| `self.commands` | `(num_envs, num_commands)` | Velocity commands for tracking |
| `self.feet_air_time` | `(num_envs, num_feet)` | Time feet are in air |
| `self.episode_length_buf` | `(num_envs,)` | Current episode step count |
| `self.episode_sums` | `dict[str, (num_envs,)]` | Cumulative rewards per component |

**Sources:**
- [legged_gym/envs/base/legged_robot.py:388-418]()

---

## Training Loop Architecture

### PPO Training Iteration

Each training iteration consists of collecting rollout data from all parallel environments and updating the policy:

```mermaid
graph TB
    subgraph "Training Iteration"
        Start["Iteration Start"]
        
        Start --> CollectRollouts["Collect Rollouts<br/>(num_steps_per_env steps)"]
        
        subgraph "Rollout Collection"
            CollectRollouts --> EnvStep["env.step(actions)<br/>for each environment"]
            EnvStep --> StoreTransition["Store transition:<br/>(obs, action, reward, done)"]
            StoreTransition --> CheckDone{"Episode done?"}
            CheckDone -->|Yes| ResetEnv["env.reset_idx(env_ids)"]
            CheckDone -->|No| NextStep["Next step"]
            ResetEnv --> NextStep
            NextStep --> CheckRollout{"Rollout<br/>complete?"}
            CheckRollout -->|No| EnvStep
            CheckRollout -->|Yes| ComputeReturns["Compute returns & advantages"]
        end
        
        ComputeReturns --> PolicyUpdate["Update Policy<br/>(num_learning_epochs epochs)"]
        
        subgraph "Policy Update"
            PolicyUpdate --> CreateMinibatches["Create minibatches"]
            CreateMinibatches --> ForwardPass["Forward pass:<br/>actor, critic"]
            ForwardPass --> ComputeLoss["Compute losses:<br/>policy, value, entropy"]
            ComputeLoss --> Backprop["Backpropagation"]
            Backprop --> UpdateWeights["Update weights"]
            UpdateWeights --> CheckEpochs{"All epochs<br/>done?"}
            CheckEpochs -->|No| CreateMinibatches
            CheckEpochs -->|Yes| LogMetrics["Log metrics"]
        end
        
        LogMetrics --> Checkpoint{"save_interval<br/>reached?"}
        Checkpoint -->|Yes| SaveModel["Save model_*.pt"]
        Checkpoint -->|No| NextIteration
        SaveModel --> NextIteration["Next iteration"]
        NextIteration --> CheckMaxIter{"max_iterations<br/>reached?"}
        CheckMaxIter -->|No| Start
        CheckMaxIter -->|Yes| TrainingComplete["Training Complete"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot_config.py:313-328]()
- [legged_gym/envs/base/legged_robot_config.py:293-311]()

### Environment Step Cycle

The `step()` method is called once per control timestep (typically 50Hz, with 4 simulator substeps at 200Hz):

```mermaid
graph TB
    subgraph "env.step(actions)"
        StepInput["actions: (num_envs, num_actions)"]
        
        StepInput --> PreSimStep["_pre_sim_step(actions)"]
        
        subgraph "_pre_sim_step"
            PreSimStep --> ClipActions["Clip actions to limits"]
            ClipActions --> UpdateHistory["Update action history:<br/>llast_actions ← last_actions<br/>last_actions ← actions"]
            UpdateHistory --> ApplyDelay["Apply control delay<br/>(if randomize_ctrl_delay)"]
            ApplyDelay --> UpdateCamera["Update camera position<br/>(if not headless)"]
        end
        
        UpdateCamera --> SimulatorStep["simulator.step(actions)"]
        
        subgraph "simulator.step"
            SimulatorStep --> ComputeTorques["Compute PD torques"]
            ComputeTorques --> PhysicsStep["Physics simulation<br/>(decimation steps)"]
            PhysicsStep --> UpdateStates["Update state buffers:<br/>dof_pos, dof_vel, base_pos, etc."]
        end
        
        UpdateStates --> PostPhysics["post_physics_step()"]
        
        subgraph "post_physics_step"
            PostPhysics --> IncrementCounters["episode_length_buf += 1<br/>common_step_counter += 1"]
            IncrementCounters --> SimPostPhysics["simulator.post_physics_step()"]
            SimPostPhysics --> Callback["_post_physics_step_callback()"]
            
            subgraph "_post_physics_step_callback"
                Callback --> ResampleCommands["Resample commands<br/>(if resampling_time elapsed)"]
                ResampleCommands --> PushRobots["Push robots<br/>(if push_interval elapsed)"]
            end
            
            PushRobots --> CheckTerm["check_termination()"]
            CheckTerm --> ComputeReward["compute_reward()"]
            ComputeReward --> ResetEnvs["reset_idx(env_ids)"]
            ResetEnvs --> UpdateDepth["Update depth images<br/>(if add_depth)"]
            UpdateDepth --> ComputeObs["compute_observations()"]
        end
        
        ComputeObs --> ClipObs["Clip observations"]
        ClipObs --> ReturnData["Return:<br/>obs, privileged_obs,<br/>rewards, dones, extras"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:37-53]()
- [legged_gym/envs/base/legged_robot.py:55-76]()
- [legged_gym/envs/base/legged_robot.py:231-253]()
- [legged_gym/envs/base/legged_robot.py:305-323]()

---

## Reward Computation

### Reward Function System

Rewards are computed by calling individual reward functions registered during initialization:

```mermaid
graph TB
    subgraph "Reward Preparation (_prepare_reward_function)"
        LoadScales["Load reward_scales from config"]
        LoadScales --> FilterZero["Remove zero-scale rewards"]
        FilterZero --> MultiplyDT["Multiply scales by dt"]
        MultiplyDT --> FindFunctions["Find _reward_* methods"]
        FindFunctions --> CreateLists["self.reward_functions = []<br/>self.reward_names = []<br/>self.episode_sums = {}"]
    end
    
    subgraph "Reward Computation (compute_reward)"
        InitReward["self.rew_buf[:] = 0."]
        
        InitReward --> LoopFunctions["For each reward function:"]
        LoopFunctions --> CallFunction["rew = function() * scale"]
        CallFunction --> AddToBuffer["self.rew_buf += rew"]
        AddToBuffer --> AddToSum["self.episode_sums[name] += rew"]
        AddToSum --> CheckNext{"More<br/>functions?"}
        CheckNext -->|Yes| LoopFunctions
        CheckNext -->|No| CheckClip{"only_positive_rewards?"}
        
        CheckClip -->|Yes| ClipRewards["self.rew_buf = clip(rew_buf, min=0)"]
        CheckClip -->|No| AddTermination["Add termination reward"]
        ClipRewards --> AddTermination
        AddTermination --> ReturnRewards["Return rew_buf"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:419-442]()
- [legged_gym/envs/base/legged_robot.py:151-169]()

### Example Reward Functions

The base `LeggedRobot` class implements 20+ reward functions:

| Function | Purpose | Typical Scale |
|----------|---------|---------------|
| `_reward_tracking_lin_vel()` | Track linear velocity commands | 1.0 |
| `_reward_tracking_ang_vel()` | Track angular velocity commands | 0.5 |
| `_reward_lin_vel_z()` | Penalize vertical velocity | -2.0 |
| `_reward_ang_vel_xy()` | Penalize roll/pitch rates | -0.05 |
| `_reward_orientation()` | Penalize non-flat orientation | -0.0 to -0.6 |
| `_reward_base_height()` | Track target base height | -0.6 |
| `_reward_dof_vel()` | Penalize joint velocities | -5e-4 |
| `_reward_dof_acc()` | Penalize joint accelerations | -2.5e-7 |
| `_reward_torques()` | Penalize motor torques | -1e-5 |
| `_reward_action_rate()` | Penalize action changes | -0.01 |
| `_reward_collision()` | Penalize body collisions | -1.0 |
| `_reward_feet_air_time()` | Reward long steps | 1.0 |
| `_reward_foot_clearance()` | Target swing foot height | 0.9 |
| `_reward_dof_pos_limits()` | Penalize joint limit violations | -10.0 |

**Sources:**
- [legged_gym/envs/base/legged_robot.py:467-625]()

---

## Observation Computation

### Standard Observations

The `compute_observations()` method constructs the observation vector for the actor policy:

```mermaid
graph LR
    subgraph "Observation Components"
        BaseLinVel["base_lin_vel * scale<br/>(3 dims)"]
        Gravity["projected_gravity<br/>(3 dims)"]
        BaseAngVel["base_ang_vel * scale<br/>(3 dims)"]
        Commands["commands[:, :3] * scale<br/>(3 dims)"]
        DofPos["(dof_pos - default_dof_pos) * scale<br/>(num_dofs dims)"]
        DofVel["dof_vel * scale<br/>(num_dofs dims)"]
        Actions["actions<br/>(num_actions dims)"]
        Heights["measured_heights<br/>(optional, 49-187 dims)"]
    end
    
    subgraph "Observation Construction"
        Concat["torch.cat([...], dim=-1)"]
        BaseLinVel --> Concat
        Gravity --> Concat
        BaseAngVel --> Concat
        Commands --> Concat
        DofPos --> Concat
        DofVel --> Concat
        Actions --> Concat
        Heights --> Concat
        
        Concat --> AddNoise["Add noise<br/>(if add_noise)"]
        AddNoise --> ObsBuf["self.obs_buf<br/>(num_envs, num_observations)"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:171-193]()

### Privileged Observations

For asymmetric actor-critic training, privileged observations include domain randomization parameters and ground truth states:

| Component | Dimensions | Description |
|-----------|-----------|-------------|
| Base linear velocity | 3 | Ground truth velocity (not noised) |
| Base angular velocity | 3 | Ground truth angular velocity |
| Projected gravity | 3 | Gravity vector in base frame |
| Commands | 3 | Velocity commands |
| DOF positions | num_dofs | Joint positions |
| DOF velocities | num_dofs | Joint velocities |
| Actions | num_actions | Current action commands |
| Last actions | num_actions | Previous action commands |
| Friction coefficient | 1 | Current terrain friction |
| Added base mass | 1 | Random mass offset |
| COM bias | 3 | Center of mass displacement |
| Push velocities | 2 | Random push disturbances |
| Measured heights | 49-187 | Terrain height samples (optional) |

**Sources:**
- [legged_gym/envs/base/legged_robot.py:199-223]()

---

## Episode Reset and Curriculum

### Reset Logic

When `reset_buf[env_id] == True`, the environment is reset:

```mermaid
graph TB
    subgraph "reset_idx(env_ids)"
        CheckEmpty{"len(env_ids) == 0?"}
        CheckEmpty -->|Yes| Return["Return"]
        CheckEmpty -->|No| UpdateTerrain["_update_terrain_curriculum(env_ids)"]
        
        UpdateTerrain --> UpdateCommands["_update_command_curriculum(env_ids)<br/>(if curriculum enabled)"]
        UpdateCommands --> ResampleCmds["_resample_commands(env_ids)"]
        ResampleCmds --> ResetDofs["_reset_dofs(env_ids)"]
        ResetDofs --> ResetRoot["_reset_root_states(env_ids)"]
        ResetRoot --> SimReset["simulator.reset_idx(env_ids)"]
        
        SimReset --> ResetBuffers["Reset buffers:<br/>last_actions = 0<br/>actions = 0<br/>feet_air_time = 0<br/>episode_length_buf = 0<br/>fail_buf = 0"]
        
        ResetBuffers --> LogEpisode["Log episode rewards to extras"]
        LogEpisode --> ResetActionQueue["Reset action queue<br/>(if randomize_ctrl_delay)"]
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:95-150]()

### Termination Conditions

The `check_termination()` method determines when episodes should end:

```mermaid
graph LR
    subgraph "Termination Checks"
        Contact["Link contact forces > 10.0<br/>on termination_contact_indices"]
        Gravity["projected_gravity[:, 2] > max_projected_gravity"]
        Timeout["episode_length_buf > max_episode_length"]
        
        Contact --> FailBuf["fail_buf |= True"]
        Gravity --> FailBuf
        FailBuf --> CheckFailTime{"fail_buf ><br/>fail_to_terminal_time?"}
        
        Timeout --> TimeoutBuf["time_out_buf = True"]
        
        CheckFailTime --> ResetBuf["reset_buf =<br/>(fail condition | timeout)"]
        TimeoutBuf --> ResetBuf
    end
```

**Sources:**
- [legged_gym/envs/base/legged_robot.py:78-93]()

### Curriculum Learning

Two types of curriculum are supported:

**Terrain Curriculum** (`_update_terrain_curriculum`):
- Robots that walk far enough (> env_length/2) progress to harder terrains
- Robots that walk less than expected (< command * time * 0.5) regress to easier terrains
- Curriculum level tracked per environment in `simulator.terrain_levels`

**Command Curriculum** (`_update_command_curriculum`):
- If tracking reward > 80% of maximum, expand command velocity ranges
- Increases `command_ranges["lin_vel_x"]` by ±0.5 m/s
- Capped at `cfg.commands.max_curriculum`

**Sources:**
- [legged_gym/envs/base/legged_robot.py:255-273]()
- [legged_gym/envs/base/legged_robot.py:344-356]()

---

## Checkpointing System

### Model Saving

Models are saved every `save_interval` iterations (default: 50):

**Checkpoint Directory Structure:**
```
logs/
└── {experiment_name}/
    └── {run_name}/
        ├── model_50.pt
        ├── model_100.pt
        ├── model_150.pt
        ...
        └── model_{iteration}.pt
```

**Checkpoint Contents:**
- `model_state_dict` - Actor-critic network weights
- `optimizer_state_dict` - Optimizer state
- `iter` - Current iteration number
- `infos` - Training metrics and hyperparameters

**Sources:**
- [legged_gym/envs/base/legged_robot_config.py:319-328]()

### Loading Checkpoints

The `get_load_path()` helper function locates checkpoints:

```mermaid
graph TB
    subgraph "Checkpoint Loading"
        GetPath["get_load_path(root, load_run, checkpoint)"]
        
        GetPath --> FindRuns["List all runs in root directory"]
        FindRuns --> SortRuns["Sort runs (excludes 'exported')"]
        SortRuns --> SelectRun{"load_run<br/>specified?"}
        
        SelectRun -->|No| LastRun["Use last run"]
        SelectRun -->|Yes| NamedRun["Use specified run"]
        
        LastRun --> FindModels["List model_*.pt files"]
        NamedRun --> FindModels
        
        FindModels --> SortModels["Sort models"]
        SortModels --> SelectModel{"checkpoint<br/>specified?"}
        
        SelectModel -->|No| LastModel["Use last model"]
        SelectModel -->|Yes| NamedModel["Use model_{checkpoint}.pt"]
        
        LastModel --> ReturnPath["Return full path"]
        NamedModel --> ReturnPath
    end
```

**Sources:**
- [legged_gym/utils/helpers.py:48-70]()

### Explicit Estimator Checkpoints

For environments with explicit estimators (e.g., GO2EE), two models are saved:
- `model_{iter}.pt` - Actor policy network
- `estimator_{iter}.pt` - State estimator network

The `get_load_path_ee()` function loads both:

**Sources:**
- [legged_gym/utils/helpers.py:72-100]()

---

## Monitoring and Logging

### Episode Metrics

At each environment reset, episode metrics are logged to `extras["episode"]`:

| Metric | Description | Computed From |
|--------|-------------|---------------|
| `rew_{reward_name}` | Average reward per component | `episode_sums[reward_name] / max_episode_length_s` |
| `terrain_level` | Average terrain difficulty | `terrain_levels.mean()` (if curriculum enabled) |
| `max_command_x` | Current max forward velocity | `command_ranges["lin_vel_x"][1]` (if curriculum enabled) |

**Sources:**
- [legged_gym/envs/base/legged_robot.py:128-142]()

### TensorBoard Logging

The PPO runner logs metrics to TensorBoard:
- Episode rewards (total and per-component)
- Policy loss, value loss, entropy
- Learning rate
- Terrain and command curriculum progress

### Weights & Biases Integration

Enable W&B logging with `sync_wandb=True` in runner config:
```python
cfg_train.runner.sync_wandb = True
```

**Sources:**
- [legged_gym/envs/base/legged_robot_config.py:320]()
- [legged_gym/utils/helpers.py:132-133]()

---

## Training Script Example

A typical training script structure:

```python
# 1. Parse command line arguments
args = get_args()

# 2. Set random seed
set_seed(cfg_train.seed)

# 3. Create environment via task registry
env, env_cfg = task_registry.make_env(
    name=args.task,
    args=args
)

# 4. Create PPO runner
ppo_runner = OnPolicyRunner(
    env=env,
    train_cfg=cfg_train,
    log_dir=log_dir,
    device=device
)

# 5. Run training loop
ppo_runner.learn(
    num_learning_iterations=cfg_train.runner.max_iterations,
    init_at_random_ep_len=True
)
```

**Sources:**
- [legged_gym/utils/helpers.py:36-46]()
- [legged_gym/utils/helpers.py:141-166]()

---

## Frame Stacking for History

Some environments (e.g., TRON1SF) use frame stacking to provide temporal context:

```mermaid
graph LR
    subgraph "Frame Stacking"
        Deque["deque(maxlen=frame_stack)"]
        
        Step1["Step 1:<br/>obs_t"]
        Step2["Step 2:<br/>obs_t+1"]
        Step3["Step 3:<br/>obs_t+2"]
        
        Step1 --> Deque
        Step2 --> Deque
        Step3 --> Deque
        
        Deque --> Concat["torch.cat([deque[i]<br/>for i in range(maxlen)],<br/>dim=-1)"]
        Concat --> StackedObs["obs_buf<br/>(num_envs,<br/>num_single_obs * frame_stack)"]
    end
```

**Example:** TRON1SF with `frame_stack=10`:
- Single observation: 33 dims
- Stacked observation: 330 dims (33 × 10)

**Sources:**
- [legged_gym/envs/tron1_sf/tron1_sf.py:90-113]()
- [legged_gym/envs/tron1_sf/tron1_sf.py:17-80]()

---

## Summary

The training pipeline implements a standard RL workflow:

1. **Configuration** - Load `LeggedRobotCfg` and `LeggedRobotCfgPPO` classes
2. **Initialization** - Create environment via task registry, initialize buffers
3. **Training Loop** - Collect rollouts (24 steps × 4096 envs), update policy (5 epochs)
4. **Reward Computation** - Call registered reward functions, aggregate weighted sum
5. **Observation** - Construct obs vector from simulator state, add noise
6. **Reset** - Check terminations, reset environments, update curriculum
7. **Checkpointing** - Save models every 50 iterations to `logs/{experiment}/{run}/model_{iter}.pt`

The modular design allows easy customization of rewards, observations, and training parameters without modifying the core training loop.

---

# Page: Running Inference

# Running Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)

</details>



## Purpose and Scope

This page documents the inference system for running trained policies in LeggedGym-Ex. The `play.py` script provides an interactive evaluation environment where trained policies can be loaded and tested in the simulator. This includes configuration overrides for testing scenarios, joystick control for manual command input, camera following, and state/reward logging for analysis.

For training policies from scratch, see [Training Pipeline](#5.1). For exporting policies to deployment formats (TorchScript/ONNX), see [Policy Export](#5.3). For deploying to real robots, see [Deployment to Real Robots](#5.4).

---

## System Overview

The inference system consists of four main stages: initialization, policy loading, interaction loop execution, and optional policy export. The `play.py` script orchestrates these stages and handles task-specific observation formats.

### Inference Pipeline Architecture

```mermaid
flowchart TB
    Start["play.py main()"]
    Args["get_args()<br/>Parse command line"]
    
    Init["Backend Initialization<br/>gs.init() for Genesis"]
    GetCfg["task_registry.get_cfgs()<br/>Load env_cfg, train_cfg"]
    Override["override_configs()<br/>Reduce envs, set terrain"]
    
    MakeEnv["task_registry.make_env()<br/>Create environment"]
    LoadPolicy["task_registry.make_alg_runner()<br/>Load checkpoint"]
    GetInference["ppo_runner.get_inference_policy()<br/>Inference wrapper"]
    
    Export["export_policy()<br/>TorchScript/ONNX"]
    
    Loop["interaction_loop()<br/>Main evaluation loop"]
    
    Joystick["Joystick Input<br/>Optional manual control"]
    Camera["Camera Follow<br/>set_viewer_camera()"]
    Step["env.step(actions)<br/>Task-specific"]
    Logger["Logger System<br/>States & rewards"]
    
    Start --> Args
    Args --> Init
    Init --> GetCfg
    GetCfg --> Override
    Override --> MakeEnv
    MakeEnv --> LoadPolicy
    LoadPolicy --> GetInference
    GetInference --> Export
    Export --> Loop
    
    Loop --> Joystick
    Joystick --> Camera
    Camera --> Step
    Step --> Logger
    Logger --> Loop
    
    style Start fill:#f9f9f9
    style Loop fill:#f9f9f9
    style Step fill:#f9f9f9
```

**Diagram: Play Script Execution Flow** - Shows the initialization sequence from command line arguments through policy loading to the main interaction loop.

Sources: [legged_gym/scripts/play.py:219-250]()

---

## Command Line Interface

The `play.py` script accepts several command-line arguments to configure the inference session. These arguments are parsed by the `get_args()` function from the helpers module.

### Common Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--task` | str | Required | Task name (e.g., `go2_wtw`, `tron1_pf_ee`) |
| `--load_run` | str | None | Specific run directory to load checkpoint from |
| `--checkpoint` | int | -1 | Checkpoint iteration to load (-1 = latest) |
| `--use_joystick` | flag | False | Enable joystick control for commands |
| `--joystick_type` | str | "xbox" | Joystick type ("xbox" or "ps4") |
| `--follow_robot` | flag | False | Camera tracks first robot during playback |
| `--export_onnx` | flag | False | Export policy to ONNX format |
| `--cpu` | flag | False | Run on CPU (Genesis only) |

### Example Usage

```bash
# Basic inference with latest checkpoint
python legged_gym/scripts/play.py --task=go2_wtw

# Load specific checkpoint with joystick control
python legged_gym/scripts/play.py --task=go2_ee --checkpoint=5000 --use_joystick --follow_robot

# Export to ONNX format
python legged_gym/scripts/play.py --task=tron1_pf --export_onnx
```

Sources: [legged_gym/scripts/play.py:248-250]()

---

## Configuration Overrides

The `override_configs()` function modifies environment configuration parameters for testing scenarios. This reduces computational load and sets up appropriate visualization settings.

### Environment Adjustments

```mermaid
flowchart LR
    EnvCfg["env_cfg"]
    
    NumEnvs["num_envs<br/>Limited to 16"]
    Teacher["num_teacher<br/>1 for CTS tasks"]
    Viewer["rendered_envs_idx<br/>All environments visible"]
    
    Terrain["Terrain Configuration"]
    TerrainType{"mesh_type?"}
    Heightfield["heightfield/trimesh"]
    Plane["plane"]
    
    TerrainOverrides["• num_rows = 2<br/>• num_cols = 2<br/>• border_size = 5.0<br/>• curriculum = False<br/>• selected = True"]
    
    TerrainTypes["terrain_kwargs<br/>• stairs (default)<br/>• random_uniform<br/>• slope<br/>• discrete_obstacles<br/>• wave<br/>• stepping_stones<br/>• gap<br/>• pit"]
    
    EnvCfg --> NumEnvs
    EnvCfg --> Teacher
    EnvCfg --> Viewer
    EnvCfg --> Terrain
    
    Terrain --> TerrainType
    TerrainType -->|Complex| Heightfield
    TerrainType -->|Simple| Plane
    
    Heightfield --> TerrainOverrides
    TerrainOverrides --> TerrainTypes
```

**Diagram: Configuration Override System** - Shows how `override_configs()` modifies environment parameters for inference testing.

### Key Overrides

| Parameter | Original | Override | Reason |
|-----------|----------|----------|--------|
| `env.num_envs` | 4096 | min(4096, 16) | Reduce computational load for visualization |
| `env.num_teacher` | Variable | 1 | CTS tasks only need one teacher environment |
| `viewer.rendered_envs_idx` | [0] | range(num_envs) | Render all environments for comparison |
| `terrain.curriculum` | True | False | Disable adaptive difficulty during testing |
| `terrain.selected` | False | True | Use specific terrain type |
| `env.debug` | False | True | Enable debug visualizations |
| `commands.heading_command` | True | False | Disable when using joystick |

### Terrain Selection

The default terrain configuration uses stairs with configurable parameters [legged_gym/scripts/play.py:45-46]():

```python
env_cfg.terrain.terrain_kwargs = {
    "type": "terrain_utils.pyramid_stairs_terrain",
    "step_width": 0.31, 
    "step_height": -0.1, 
    "platform_size": 3.0
}
```

Other terrain types can be uncommented in [legged_gym/scripts/play.py:37-66]() for testing on slopes, discrete obstacles, waves, stepping stones, gaps, or pits.

Sources: [legged_gym/scripts/play.py:13-73]()

---

## Policy Loading Workflow

The policy loading process involves three steps: creating the environment, initializing the algorithm runner with checkpoint loading enabled, and extracting an inference-ready policy wrapper.

```mermaid
sequenceDiagram
    participant play.py
    participant TaskRegistry
    participant AlgRunner
    participant ActorCritic
    participant Policy
    
    play.py->>TaskRegistry: get_cfgs(task_name)
    TaskRegistry-->>play.py: env_cfg, train_cfg
    
    play.py->>play.py: override_configs()
    
    play.py->>TaskRegistry: make_env(task_name, env_cfg)
    TaskRegistry-->>play.py: env
    
    play.py->>TaskRegistry: make_alg_runner(env, task_name, train_cfg)
    Note over play.py,TaskRegistry: train_cfg.runner.resume = True
    
    TaskRegistry->>AlgRunner: OnPolicyRunner(env, train_cfg)
    AlgRunner->>AlgRunner: load(checkpoint_path)
    AlgRunner->>ActorCritic: load_state_dict()
    TaskRegistry-->>play.py: ppo_runner, train_cfg
    
    play.py->>AlgRunner: get_inference_policy(device)
    AlgRunner->>Policy: Create inference wrapper
    AlgRunner-->>play.py: policy callable
```

**Diagram: Policy Loading Sequence** - Shows the interaction between components during checkpoint loading and inference policy extraction.

### Checkpoint Loading

The system automatically locates and loads the appropriate checkpoint based on the task name and command-line arguments:

1. **Run Directory Resolution**: If `--load_run` is not specified, the most recent run in `logs/{experiment_name}/` is selected
2. **Checkpoint Selection**: If `--checkpoint` is not specified or set to -1, the latest checkpoint (highest iteration) is loaded
3. **State Dictionary Loading**: The checkpoint's `model_state_dict` is loaded into the `ActorCritic` network

The checkpoint file contains [legged_gym/scripts/play.py:236-237]():
- `model_state_dict`: Network weights for actor and critic
- `optimizer_state_dict`: Optimizer state (not used during inference)
- `iter`: Training iteration number

Sources: [legged_gym/scripts/play.py:230-238]()

---

## Task-Specific Observation Handling

Different RL methods require different observation formats. The interaction loop handles four task categories based on naming conventions in the task string.

### Observation Format Branching

```mermaid
flowchart TD
    TaskName["args.task string"]
    
    CheckTS{"Contains 'ts'<br/>or 'cat'?"}
    CheckEE{"Contains 'ee'?"}
    CheckWaq{"Contains 'dreamwaq'<br/>or 'waq'?"}
    
    TSPath["Teacher-Student Path<br/>LeggedRobotTS"]
    EEPath["Explicit Estimator Path<br/>LeggedRobotEE"]
    WaqPath["DreamWaQ Path<br/>LeggedRobotWaQ"]
    VanillaPath["Vanilla Path<br/>LeggedRobot"]
    
    TSGet["get_observations()<br/>Returns 4 values"]
    EEGet["get_observations()<br/>Returns 3 values"]
    WaqGet["get_observations()<br/>Returns 5 values"]
    VanillaGet["get_observations()<br/>Returns 1 value"]
    
    TSVars["obs_buf, privileged_obs_buf,<br/>obs_history, critic_obs"]
    EEVars["estimator_features,<br/>_, _"]
    WaqVars["obs_buf, privileged_obs_buf,<br/>obs_history, explicit_labels,<br/>next_states"]
    VanillaVars["obs"]
    
    TaskName --> CheckTS
    CheckTS -->|Yes| TSPath
    CheckTS -->|No| CheckEE
    CheckEE -->|Yes| EEPath
    CheckEE -->|No| CheckWaq
    CheckWaq -->|Yes| WaqPath
    CheckWaq -->|No| VanillaPath
    
    TSPath --> TSGet
    EEPath --> EEGet
    WaqPath --> WaqGet
    VanillaPath --> VanillaGet
    
    TSGet --> TSVars
    EEGet --> EEVars
    WaqGet --> WaqVars
    VanillaGet --> VanillaVars
```

**Diagram: Task-Specific Observation Handling** - Shows how different task types route to different observation formats.

### Observation Format Details

| Task Type | Detection | Observations Returned | Policy Input |
|-----------|-----------|----------------------|--------------|
| **Teacher-Student** | `"ts" in task_name` or `"cat" in task_name` | `obs_buf`, `privileged_obs_buf`, `obs_history`, `critic_obs` | `obs_buf`, `obs_history` |
| **Explicit Estimator** | `"ee" in task_name` | `estimator_features`, `_`, `_` | `estimator_features` |
| **DreamWaQ** | `"dreamwaq" in task_name` or `"waq" in task_name` | `obs_buf`, `privileged_obs_buf`, `obs_history`, `explicit_labels`, `next_states` | `obs_buf`, `obs_history` |
| **Vanilla** | Default | `obs` | `obs` |

### Step Function Variants

The environment step function also varies by task type [legged_gym/scripts/play.py:138-150]():

**Teacher-Student/CAT**:
```python
actions = policy(obs_buf, obs_history)
obs_buf, privileged_obs_buf, obs_history, critic_obs, rews, dones, infos = env.step(actions.detach())
```

**Explicit Estimator**:
```python
actions = policy(estimator_features.detach())
estimator_features, estimator_labels, _, rews, dones, infos = env.step(actions.detach())
```

**DreamWaQ**:
```python
actions = policy(obs_buf, obs_history)
obs_buf, privileged_obs_buf, obs_history, explicit_labels, next_states, rews, dones, infos = env.step(actions.detach())
```

**Vanilla**:
```python
actions = policy(obs.detach())
obs, _, rews, dones, infos = env.step(actions.detach())
```

Sources: [legged_gym/scripts/play.py:105-150]()

---

## Interaction Loop

The `interaction_loop()` function runs the main evaluation loop, executing policies for up to `10 × max_episode_length` steps. This allows multiple episode completions for statistical analysis.

### Loop Structure

```mermaid
flowchart TB
    Init["Initialize Logger<br/>robot_index = 0<br/>stop_state_log = 300<br/>stop_rew_log = max_episode_length + 1"]
    
    GetObs["Get Initial Observations<br/>Task-specific format"]
    
    SetupJoystick{"use_joystick?"}
    JoystickInit["joystick = Joystick(type)"]
    NoJoystick["Continue"]
    
    LoopStart["for i in range(10 * max_episode_length)"]
    
    Timer["t_start = time.perf_counter()"]
    
    UpdateJoystick{"use_joystick?"}
    UpdateCommands["joystick.update()<br/>env.commands[:, 0] = -joystick.ly<br/>env.commands[:, 1] = -joystick.lx<br/>env.commands[:, 2] = -joystick.rx"]
    
    FollowRobot{"follow_robot?"}
    UpdateCamera["set_viewer_camera()<br/>pos = base_pos + offset<br/>lookat = base_pos + lookat_offset"]
    
    PolicyStep["actions = policy(observations)"]
    EnvStep["obs, rews, dones, infos = env.step(actions)"]
    
    PrintDebug["print_debug_info()<br/>Optional debugging"]
    
    LogStates{"i < stop_state_log?"}
    LogState["logger.log_states(state_dict)"]
    PlotCheck{"i == stop_state_log?"}
    PlotStates["logger.plot_states()"]
    
    LogRewards{"0 < i < stop_rew_log?"}
    CheckEpisode{"infos['episode']?"}
    LogReward["logger.log_rewards()"]
    PrintCheck{"i == stop_rew_log?"}
    PrintRewards["logger.print_rewards()"]
    
    Sleep["Sleep to match 60Hz frame rate<br/>remaining = frame_dt - elapsed"]
    
    Init --> GetObs
    GetObs --> SetupJoystick
    SetupJoystick -->|Yes| JoystickInit
    SetupJoystick -->|No| NoJoystick
    JoystickInit --> LoopStart
    NoJoystick --> LoopStart
    
    LoopStart --> Timer
    Timer --> UpdateJoystick
    UpdateJoystick -->|Yes| UpdateCommands
    UpdateJoystick -->|No| FollowRobot
    UpdateCommands --> FollowRobot
    
    FollowRobot -->|Yes| UpdateCamera
    FollowRobot -->|No| PolicyStep
    UpdateCamera --> PolicyStep
    
    PolicyStep --> EnvStep
    EnvStep --> PrintDebug
    PrintDebug --> LogStates
    
    LogStates -->|Yes| LogState
    LogStates -->|No| PlotCheck
    LogState --> LogRewards
    
    PlotCheck -->|Yes| PlotStates
    PlotCheck -->|No| LogRewards
    PlotStates --> LogRewards
    
    LogRewards -->|Yes| CheckEpisode
    LogRewards -->|No| PrintCheck
    CheckEpisode -->|Yes| LogReward
    CheckEpisode -->|No| PrintCheck
    LogReward --> PrintCheck
    
    PrintCheck -->|Yes| PrintRewards
    PrintCheck -->|No| Sleep
    PrintRewards --> Sleep
    
    Sleep --> LoopStart
```

**Diagram: Interaction Loop Flow** - Detailed flow of the main evaluation loop including joystick input, camera control, policy execution, and logging.

### Frame Rate Control

The interaction loop maintains a consistent 60Hz frame rate for real-time playback [legged_gym/scripts/play.py:120]():

```python
frame_dt = 1 / 60.0  # 30Hz [Note: Comment says 30Hz but value is 60Hz]
```

After each step, the loop calculates elapsed time and sleeps for the remaining time budget [legged_gym/scripts/play.py:184-188]():

```python
elapsed = time.perf_counter() - t_start
remaining = frame_dt - elapsed
if remaining > 0:
    time.sleep(remaining)
```

Sources: [legged_gym/scripts/play.py:90-188]()

---

## Joystick Control

When `--use_joystick` is enabled, the system uses a gamepad for manual command input. This is useful for testing policy responsiveness and exploring the environment interactively.

### Joystick Integration

The `Joystick` class from `legged_gym.scripts.joystick` provides a unified interface for Xbox and PS4 controllers [legged_gym/scripts/play.py:117-118]():

```python
if args.use_joystick:
    joystick = Joystick(joystick_type=args.joystick_type)
```

### Command Mapping

Joystick axes are mapped to velocity commands with negative signs for intuitive control [legged_gym/scripts/play.py:126-130]():

| Controller Input | Environment Command | Description |
|------------------|---------------------|-------------|
| `-joystick.ly` | `commands[:, 0]` | Linear velocity X (forward/backward) |
| `-joystick.lx` | `commands[:, 1]` | Linear velocity Y (left/right strafe) |
| `-joystick.rx` | `commands[:, 2]` | Angular velocity Z (yaw rotation) |

### Configuration Changes

When joystick control is enabled, heading commands are automatically disabled to prevent conflicts [legged_gym/scripts/play.py:71-72]():

```python
if args.use_joystick:
    env_cfg.commands.heading_command = False
```

Sources: [legged_gym/scripts/play.py:71-72](), [legged_gym/scripts/play.py:116-130]()

---

## Camera Following

The `--follow_robot` flag enables dynamic camera tracking of the first environment's robot during playback. This provides a third-person view that follows the robot's movement.

### Camera Update Mechanism

The camera position is recalculated every frame based on the robot's base position and configured offsets [legged_gym/scripts/play.py:132-136]():

```python
if args.follow_robot:
    pos = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.pos, dtype=np.float32)
    lookat = env.simulator.base_pos[robot_index].cpu().numpy() + np.array(env.cfg.viewer.lookat, dtype=np.float32)
    env.set_viewer_camera(pos, lookat)
```

### Camera Configuration

The viewer configuration in environment configs specifies the relative camera position:

```python
# Example from configuration class
class viewer:
    pos = [0, 0, 2]      # Camera position offset from robot (x, y, z)
    lookat = [1, 0, 0]   # Look-at point offset from robot
```

The camera is positioned at `base_pos + pos` and looks at `base_pos + lookat`, creating a trailing camera effect.

Sources: [legged_gym/scripts/play.py:132-136]()

---

## Logging and Visualization

The `Logger` class tracks robot states and rewards for analysis. It provides two main capabilities: state plotting for control analysis and reward statistics for performance evaluation.

### Logger Initialization

The logger is configured with the environment's timestep and tracking parameters [legged_gym/scripts/play.py:99-103]():

```python
logger = Logger(env.dt)
robot_index = 0        # Which robot to log (first environment)
joint_index = 2        # Which joint to log for detailed analysis
stop_state_log = 300   # Steps before plotting states
stop_rew_log = env.max_episode_length + 1  # Steps before printing rewards
```

### State Logging

State data is collected for the first 300 steps [legged_gym/scripts/play.py:156-173]():

**Logged States**:
- **Control signals**: `dof_pos_target`, `dof_pos`, `dof_vel`, `dof_torque`
- **Commands**: `command_x`, `command_y`, `command_yaw`
- **Base velocity**: `base_vel_x`, `base_vel_y`, `base_vel_z`, `base_vel_yaw`
- **Contact forces**: `contact_forces_z` for all feet

```python
if i < stop_state_log:
    logger.log_states({
        'dof_pos_target': actions[robot_index, joint_index].item() * env.cfg.control.action_scale,
        'dof_pos': env.simulator.dof_pos[robot_index, joint_index].item(),
        'dof_vel': env.simulator.dof_vel[robot_index, joint_index].item(),
        'dof_torque': env.simulator.torques[robot_index, joint_index].item(),
        'command_x': env.commands[robot_index, 0].item(),
        'command_y': env.commands[robot_index, 1].item(),
        'command_yaw': env.commands[robot_index, 2].item(),
        'base_vel_x': env.simulator.base_lin_vel[robot_index, 0].item(),
        'base_vel_y': env.simulator.base_lin_vel[robot_index, 1].item(),
        'base_vel_z': env.simulator.base_lin_vel[robot_index, 2].item(),
        'base_vel_yaw': env.simulator.base_ang_vel[robot_index, 2].item(),
        'contact_forces_z': env.simulator.link_contact_forces[robot_index, 
                                                              env.simulator.feet_indices, 2].cpu().numpy()
    })
elif i == stop_state_log:
    logger.plot_states()
```

### Reward Logging

Episode rewards are accumulated until `stop_rew_log` is reached [legged_gym/scripts/play.py:176-182]():

```python
if 0 < i < stop_rew_log:
    if infos["episode"]:
        num_episodes = torch.sum(env.reset_buf).item()
        if num_episodes > 0:
            logger.log_rewards(infos["episode"], num_episodes)
elif i == stop_rew_log:
    logger.print_rewards()
```

The `infos["episode"]` dictionary contains reward components for completed episodes, allowing calculation of mean rewards across multiple episode completions.

### Debug Information

The `print_debug_info()` function provides a hook for custom debugging output [legged_gym/scripts/play.py:74-88]():

```python
def print_debug_info(env, robot_index):
    # Commented examples show available data:
    # print("base lin vel: ", env.simulator.base_lin_vel[robot_index, :].cpu().numpy())
    # print("base yaw angle: ", env.simulator.base_euler[robot_index, 2].item())
    # print("base height: ", env.simulator.base_pos[robot_index, 2].cpu().numpy())
    # print("foot_height: ", env.simulator.feet_pos[robot_index, :, 2].cpu().numpy())
    pass
```

Users can uncomment or add custom print statements for live debugging during playback.

Sources: [legged_gym/scripts/play.py:74-88](), [legged_gym/scripts/play.py:99-182]()

---

## Policy Export

The `export_policy()` function converts the trained policy to deployment formats (TorchScript and optionally ONNX) at the end of the inference session. This prepares the policy for use in C++ applications or real robot deployments.

### Export Process Flow

```mermaid
flowchart LR
    AlgRunner["alg_runner.alg.actor_critic"]
    
    TaskCheck{"Task type?"}
    
    ExporterTS["PolicyExporterTS"]
    ExporterEE["PolicyExporterEE"]
    ExporterWaQ["PolicyExporterWaQ"]
    ExporterStd["PolicyExporter"]
    
    Export["exporter.export()<br/>path, env_cfg, export_onnx, train_cfg"]
    
    TorchScript["TorchScript .pt file<br/>logs/.../exported/policy_1.pt"]
    ONNX["ONNX .onnx file<br/>logs/.../exported/policy_1.onnx"]
    
    AlgRunner --> TaskCheck
    
    TaskCheck -->|"'ts' or 'cat' in task"| ExporterTS
    TaskCheck -->|"'ee' in task"| ExporterEE
    TaskCheck -->|"'dreamwaq' in task"| ExporterWaQ
    TaskCheck -->|Default| ExporterStd
    
    ExporterTS --> Export
    ExporterEE --> Export
    ExporterWaQ --> Export
    ExporterStd --> Export
    
    Export --> TorchScript
    Export -->|"if export_onnx"| ONNX
```

**Diagram: Policy Export Branching** - Shows how different task types route to specialized policy exporters.

### Exporter Selection

The appropriate exporter is chosen based on task name pattern matching [legged_gym/scripts/play.py:200-212]():

| Task Pattern | Exporter Class | Special Handling |
|--------------|---------------|------------------|
| `"ts" in task_name` or `"cat" in task_name` | `PolicyExporterTS` | History encoder, frame stacking |
| `"ee" in task_name` | `PolicyExporterEE` | Estimator features, 20-frame history |
| `"dreamwaq" in task_name` | `PolicyExporterWaQ` | VAE decoder, terrain imagination |
| Default | `PolicyExporter` | Standard actor network only |

### Export Path

Exported policies are saved to a standardized directory structure [legged_gym/scripts/play.py:241-243]():

```
logs/
└── {experiment_name}/
    └── {run_name}/
        └── exported/
            ├── policy_1.pt         # TorchScript format
            └── policy_1.onnx       # ONNX format (if --export_onnx)
```

The export includes both actor network and any preprocessing/history components needed for inference. For details on export implementation, see [Policy Export](#5.3).

Sources: [legged_gym/scripts/play.py:190-217](), [legged_gym/scripts/play.py:240-243]()

---

## Complete Execution Example

### Standard Evaluation

```bash
# Run trained GO2 WTW policy with camera following
python legged_gym/scripts/play.py --task=go2_wtw --follow_robot

# The system will:
# 1. Load environment config and override for 16 parallel environments
# 2. Create GO2 WTW environment with stairs terrain
# 3. Load latest checkpoint from logs/go2_wtw/{latest_run}/
# 4. Create inference policy wrapper
# 5. Export to TorchScript format
# 6. Run interaction loop for 10 episodes
# 7. Plot state tracking after 300 steps
# 8. Print average rewards after first episode completes
```

### Interactive Joystick Control

```bash
# Control robot with Xbox controller
python legged_gym/scripts/play.py --task=tron1_pf_ee --use_joystick --joystick_type=xbox --follow_robot

# Joystick controls:
# - Left stick Y: Forward/backward velocity
# - Left stick X: Left/right strafe velocity  
# - Right stick X: Yaw rotation velocity
```

### ONNX Export

```bash
# Export policy to ONNX for deployment
python legged_gym/scripts/play.py --task=go2_ts --checkpoint=10000 --export_onnx

# Outputs:
# - logs/go2_ts/{run_name}/exported/policy_1.pt
# - logs/go2_ts/{run_name}/exported/policy_1.onnx
```

Sources: [legged_gym/scripts/play.py:1-250]()

---

# Page: Policy Export

# Policy Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/scripts/play.py](legged_gym/scripts/play.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



## Purpose and Scope

This page documents the `PolicyExporter` family of classes in `legged_gym/utils/helpers.py` and the `export_policy` function in `legged_gym/scripts/play.py`. These components handle serialization of trained actor-critic networks into TorchScript (`.pt`) and optionally ONNX (`.onnx`) formats for deployment or further evaluation outside the training loop.

The correct exporter must be matched to the RL algorithm that was used for training. For background on the RL algorithms themselves, see [Reinforcement Learning Algorithms](#5). For how `play.py` uses these exporters at inference time, see [Running Inference](#6.2).

---

## Overview

After training, a policy is a Python object backed by multiple neural network sub-modules (e.g., an actor MLP, a history encoder, or a VAE). The exporter classes encapsulate the inference-time computation graph of these sub-modules into a single `torch.nn.Module`, then serialize the result via `torch.jit.script`.

**Output location:** `logs/{experiment_name}/{load_run}/exported/`

**Output filename pattern:** `{load_run}_ite{checkpoint}.pt` (and `.onnx` if `--export_onnx` is passed). The LSTM exporter is the exception — it always writes to `policy_lstm_1.pt`.

---

## Exporter Selection Logic

The `export_policy` function in `play.py` selects the exporter by matching substrings in the task name:

**Exporter selection in `play.py`:**

```
task name contains "ts" or "cat"  →  PolicyExporterTS
task name contains "ee"           →  PolicyExporterEE
task name contains "dreamwaq"     →  PolicyExporterWaQ
otherwise                         →  PolicyExporter
```

`PolicyExporterLSTM` is defined in the module but is not currently called from `export_policy`; it was previously used for recurrent actor-critic variants.

Sources: [legged_gym/scripts/play.py:189-215]()

---

## Exporter Class Map

**Diagram: Exporter classes and their wrapped sub-modules**

```mermaid
graph TD
    subgraph "legged_gym/utils/helpers.py"
        PE["PolicyExporter"]
        PETS["PolicyExporterTS"]
        PEEE["PolicyExporterEE"]
        PEWaQ["PolicyExporterWaQ"]
        PELSTM["PolicyExporterLSTM"]
    end

    subgraph "actor_critic components"
        A["actor"]
        HE["history_encoder"]
        EST["estimator"]
        VAE["vae"]
        MEM["memory_a.rnn"]
    end

    PE -->|"deepcopy"| A
    PETS -->|"deepcopy"| A
    PETS -->|"deepcopy"| HE
    PEEE -->|"deepcopy"| A
    PEEE -->|"deepcopy"| EST
    PEWaQ -->|"deepcopy"| A
    PEWaQ -->|"deepcopy"| VAE
    PELSTM -->|"deepcopy"| A
    PELSTM -->|"deepcopy"| MEM
```

Sources: [legged_gym/utils/helpers.py:174-346]()

---

## Exporter Reference Table

| Class | Training Method | Inputs to `forward()` | Wrapped sub-modules | ONNX supported |
|---|---|---|---|---|
| `PolicyExporter` | Base PPO | `obs` | `actor` | Yes |
| `PolicyExporterTS` | PPO_TS, PPO_CTS (cat) | `obs`, `history` | `actor`, `history_encoder` | Yes |
| `PolicyExporterEE` | PPO_EE | `obs_history` | `actor`, `estimator` | Yes |
| `PolicyExporterWaQ` | PPO_DreamWaQ | `obs`, `obs_history` | `actor`, `vae` | Yes |
| `PolicyExporterLSTM` | Recurrent PPO | `x` | `actor`, `memory_a.rnn` | No |

Sources: [legged_gym/utils/helpers.py:174-346]()

---

## Inference Graphs by Exporter

**Diagram: Forward-pass computation graphs**

```mermaid
flowchart LR
    subgraph "PolicyExporter"
        obs1["obs"] --> actor1["actor"]
        actor1 --> actions1["actions"]
    end

    subgraph "PolicyExporterTS"
        history2["history"] --> encoder2["history_encoder"]
        obs2["obs"] --> cat2["cat"]
        encoder2 --> cat2
        cat2 --> actor2["actor"]
        actor2 --> actions2["actions"]
    end

    subgraph "PolicyExporterEE"
        obs_history3["obs_history"] --> estimator3["estimator"]
        obs_history3 --> cat3["cat"]
        estimator3 --> cat3
        cat3 --> actor3["actor"]
        actor3 --> actions3["actions"]
    end

    subgraph "PolicyExporterWaQ"
        obs_history4["obs_history"] --> vae4["vae.inference"]
        obs4["obs"] --> cat4["cat"]
        vae4 --> cat4
        cat4 --> actor4["actor"]
        actor4 --> actions4["actions"]
    end
```

Sources: [legged_gym/utils/helpers.py:179-180]() [legged_gym/utils/helpers.py:215-218]() [legged_gym/utils/helpers.py:254-257]() [legged_gym/utils/helpers.py:292-295]()

---

## Class Details

### `PolicyExporter`

[legged_gym/utils/helpers.py:174-202]()

The simplest exporter, used for vanilla PPO-trained policies. It wraps only the `actor` network.

- **`__init__`**: `copy.deepcopy(actor_critic.actor)` is stored as `self.actor`.
- **`forward(obs)`**: returns `self.actor(obs)`.
- **`export(path, env_cfg, export_onnx, train_cfg)`**:
  - Calls `torch.jit.script(self)` and saves to `{path}/{load_run}_ite{checkpoint}.pt`.
  - If `export_onnx=True`, uses a dummy input of shape `(1, env_cfg.env.num_observations)` to export via `torch.onnx.export` with `opset_version=11`.

---

### `PolicyExporterTS`

[legged_gym/utils/helpers.py:204-241]()

Used with teacher-student and CaT variants (`"ts"` or `"cat"` in task name). Mirrors the inference path of `ActorCriticTS`.

- **`__init__`**: deep-copies `actor_critic.actor` and `actor_critic.history_encoder`.
- **`forward(obs, history)`**:
  1. `latent = self.encoder(history)`
  2. `x = torch.cat([obs, latent], dim=-1)`
  3. returns `self.actor(x)`
- **ONNX dummy inputs**: `obs` shape `(1, num_observations)`, `history` shape `(1, num_history_obs)`.

> **Note:** The class docstring states it must stay consistent with `ActorCriticTS` in `rsl_rl/modules/actor_critic_ts.py`. If `ActorCriticTS` changes, this exporter must be updated accordingly.

---

### `PolicyExporterEE`

[legged_gym/utils/helpers.py:243-279]()

Used with the Explicit Estimator training method (`"ee"` in task name). Mirrors the inference path of `ActorCriticEE`.

- **`__init__`**: deep-copies `actor_critic.actor` and `actor_critic.estimator`.
- **`forward(obs_history)`**:
  1. `estimated_state = self.estimator(obs_history)`
  2. `x = torch.cat([obs_history, estimated_state], dim=-1)`
  3. returns `self.actor(x)`
- **ONNX dummy input**: `obs_history` shape `(1, env_cfg.env.num_estimator_features)`. Note the input is `num_estimator_features`, not `num_observations`.

> **Note:** Must stay consistent with `ActorCriticEE` in `rsl_rl/modules/actor_critic_ee.py`.

---

### `PolicyExporterWaQ`

[legged_gym/utils/helpers.py:281-318]()

Used with DreamWaQ (`"dreamwaq"` in task name). Mirrors the inference path of `ActorCriticDreamWaQ`.

- **`__init__`**: deep-copies `actor_critic.actor` and `actor_critic.vae`.
- **`forward(obs, obs_history)`**:
  1. `vae_out = self.vae.inference(obs_history)`
  2. `x = torch.cat([obs, vae_out], dim=-1)`
  3. returns `self.actor(x)`
- **ONNX dummy inputs**: `obs` shape `(1, num_observations)`, `obs_history` shape `(1, num_history_obs)`.

> **Note:** Must stay consistent with `ActorCriticDreamWaQ` in `rsl_rl/modules/actor_critic_dreamwaq.py`. The VAE's `inference` method (not `forward`) is called, which runs the encoder and returns the latent vector without the decoder or reparameterization.

---

### `PolicyExporterLSTM`

[legged_gym/utils/helpers.py:320-346]()

Used with recurrent actor-critic policies. Unlike the other exporters, this class manages persistent LSTM state as registered buffers.

- **`__init__`**:
  - Deep-copies `actor_critic.actor` and `actor_critic.memory_a.rnn`.
  - Registers `hidden_state` and `cell_state` as zero-initialized buffers with shape `(num_layers, 1, hidden_size)`.
- **`forward(x)`**: Runs the LSTM step with persistent `hidden_state`/`cell_state`, updates them in-place, passes output to `self.actor`.
- **`reset_memory()`**: Decorated with `@torch.jit.export`, zeros both state buffers. This method is preserved in the TorchScript module so that callers can reset state between episodes.
- **`export(path)`**: Saves to the fixed filename `policy_lstm_1.pt`. Does not accept `env_cfg`, `export_onnx`, or `train_cfg` — its signature differs from the other exporters and ONNX export is not supported.

---

## Export Flow

**Diagram: End-to-end export flow from play.py**

```mermaid
flowchart TD
    A["play.py:play()"] --> B["task_registry.make_alg_runner()"]
    B --> C["ppo_runner.get_inference_policy()"]
    A --> D["export_policy(ppo_runner, path, args, env_cfg, train_cfg)"]
    D --> E{"task_name substring check"}
    E -->|"ts or cat"| F["PolicyExporterTS(alg_runner.alg.actor_critic)"]
    E -->|"ee"| G["PolicyExporterEE(alg_runner.alg.actor_critic)"]
    E -->|"dreamwaq"| H["PolicyExporterWaQ(alg_runner.alg.actor_critic)"]
    E -->|"other"| I["PolicyExporter(alg_runner.alg.actor_critic)"]
    F --> J["exporter.export(path, env_cfg, args.export_onnx, train_cfg)"]
    G --> J
    H --> J
    I --> J
    J --> K["torch.jit.script(self).save(path_pt)"]
    J --> L{"export_onnx?"}
    L -->|"Yes"| M["torch.onnx.export(..., opset_version=11)"]
    L -->|"No"| N["done"]
    K --> N
    M --> N
```

Sources: [legged_gym/scripts/play.py:189-215]() [legged_gym/scripts/play.py:239-242]() [legged_gym/utils/helpers.py:182-202]()

---

## Output Files

| Format | Filename | Condition |
|---|---|---|
| TorchScript | `{load_run}_ite{checkpoint}.pt` | Always (all exporters except LSTM) |
| ONNX | `{load_run}_ite{checkpoint}.onnx` | Only if `--export_onnx` flag is passed |
| LSTM TorchScript | `policy_lstm_1.pt` | When using `PolicyExporterLSTM` |

All files are written to: `logs/{experiment_name}/{load_run}/exported/`

---

## ONNX Export Notes

- Requires the `onnx` package (`onnx>=1.17.0` in the `isaacgym` extras, see `pyproject.toml`).
- All ONNX exports use `opset_version=11`.
- `PolicyExporterLSTM` does not implement ONNX export; its `export` method only takes a `path` argument.
- The `--export_onnx` flag is passed via `argparse` in `get_args()`.

Sources: [legged_gym/utils/helpers.py:191-202]() [pyproject.toml:31]() [legged_gym/utils/helpers.py:152-153]()

---

# Page: Deployment to Real Robots

# Deployment to Real Robots

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/scripts/plot.png](legged_gym/scripts/plot.png)

</details>



## Purpose and Scope

This page documents the deployment workflow for trained policies to physical robot hardware. It covers the transition from simulation to real-world execution, including sim-to-real transfer considerations, policy loading mechanisms, and real-time inference loops. For information about exporting trained policies to deployment formats, see [Policy Export](#5.3). For running policies in simulation evaluation, see [Running Inference](#5.2).

---

## Deployment Workflow Overview

The deployment pipeline bridges simulation training to real robot execution through exported policy files and runtime inference systems.

```mermaid
flowchart TB
    subgraph Training["Simulation Training Phase"]
        Train["PPO Training<br/>4096 parallel envs<br/>Domain randomization<br/>Observation noise"]
        Checkpoint["Model Checkpoint<br/>model_*.pt<br/>actor_critic.pth"]
    end
    
    subgraph Export["Policy Export Phase"]
        Exporter["PolicyExporter<br/>Select variant:<br/>- Standard<br/>- TS<br/>- EE<br/>- WaQ"]
        TorchScript["TorchScript Export<br/>.pt file<br/>Traced computation graph"]
        ONNX["ONNX Export<br/>.onnx file<br/>Cross-platform format"]
    end
    
    subgraph Deployment["Real Robot Deployment"]
        Load["Load Policy<br/>torch.jit.load()<br/>or onnxruntime"]
        
        RealTime["Real-Time Control Loop<br/>- Read sensors<br/>- Compute observations<br/>- Policy inference<br/>- Execute actions"]
        
        Hardware["Robot Hardware<br/>- Motor controllers<br/>- IMU sensors<br/>- Joint encoders"]
        
        Safety["Safety Layer<br/>- Joint limit checking<br/>- Torque limiting<br/>- Emergency stop"]
    end
    
    Train --> Checkpoint
    Checkpoint --> Exporter
    Exporter --> TorchScript
    Exporter --> ONNX
    
    TorchScript --> Load
    ONNX --> Load
    
    Load --> RealTime
    RealTime --> Hardware
    RealTime --> Safety
    Hardware --> RealTime
    
    style Train fill:#f9f9f9
    style Exporter fill:#f9f9f9
    style RealTime fill:#f9f9f9
```

**Sources:** [README.md:1-71]()

---

## Sim-to-Real Transfer Mechanisms

LeggedGym-Ex employs multiple techniques during training to facilitate successful transfer from simulation to real robots. These mechanisms bridge the reality gap by exposing the policy to variation during training.

### Domain Randomization

The framework randomizes physical and control parameters during training to improve real-world robustness:

| Randomization Type | Parameter Range | Purpose |
|-------------------|----------------|---------|
| **Friction** | 0.2x - 1.7x nominal | Handle varying ground surfaces |
| **Base Mass** | ±1-2 kg | Compensate for payload variation |
| **Center of Mass** | ±0.03 m offset | Account for mass distribution changes |
| **PD Gains** | 0.8x - 1.2x nominal | Robust to actuator dynamics |
| **Joint Properties** | Armature, friction, damping | Model actuator uncertainties |
| **External Forces** | Periodic push (1.0 m/s) | Recover from disturbances |
| **Control Delays** | Variable latency | Handle real-time delays |

For detailed configuration of domain randomization parameters, see [Domain Randomization](#6).

**Sources:** [README.md:1-71]()

### Observation Noise and Scaling

The training pipeline injects observation noise and applies scaling to prepare policies for real sensor data:

```mermaid
graph LR
    subgraph Simulation["Simulation Training"]
        RawObs["Raw Observations<br/>Perfect sensor data"]
        Noise["Add Gaussian Noise<br/>noise_level × noise_scales<br/>Uniform(-1, 1)"]
        Scale["Apply Scaling<br/>lin_vel_scale<br/>ang_vel_scale<br/>dof_pos_scale"]
        Clip["Clip to Range<br/>obs_clip"]
        
        RawObs --> Noise
        Noise --> Scale
        Scale --> Clip
    end
    
    subgraph RealRobot["Real Robot"]
        RealSensors["Real Sensors<br/>Noisy sensor data"]
        SameScale["Same Scaling<br/>Identical transforms"]
        SameClip["Same Clipping<br/>Identical ranges"]
        
        RealSensors --> SameScale
        SameScale --> SameClip
    end
    
    Clip -.matched.-> SameClip
    
    style Clip fill:#f9f9f9
    style SameClip fill:#f9f9f9
```

The real robot must apply **identical observation transformations** used during training to ensure distribution matching.

**Sources:** [README.md:1-71]()

---

## Real Robot Deployment Examples

LeggedGym-Ex has been successfully deployed on multiple physical platforms with documented real-world performance.

### GO2 Quadruped Robot

The Unitree GO2 quadruped has been deployed with the Explicit Estimator method, demonstrating robust locomotion on real hardware.

**Deployment Configuration:**
- **Method:** Explicit Estimator (go2_ee)
- **Observations:** 45 proprioceptive dims × 20 frame history
- **Estimator Labels:** 24 dims (linear velocity, contact states, foot positions)
- **Control Frequency:** Real-time inference on onboard compute
- **Deployment Format:** TorchScript (.pt file)

**Video Documentation:**
- Simulation demonstration: [README.md:43]() (ee_demo.gif)
- Real robot deployment: [Bilibili video](https://www.bilibili.com/video/BV1FPedzZEdi/)

```mermaid
flowchart LR
    subgraph GO2System["GO2 Real Robot System"]
        Sensors["Sensor Suite<br/>- IMU (base orientation)<br/>- Joint encoders (12 DOF)<br/>- Motor current feedback"]
        
        ObsBuilder["Observation Builder<br/>- Compute projected gravity<br/>- Stack 20 frames history<br/>- Apply noise/scaling"]
        
        Policy["Exported Policy<br/>go2_ee.pt<br/>Actor + Estimator"]
        
        Estimator["State Estimator<br/>Predicts:<br/>- Linear velocity<br/>- Foot contacts<br/>- Foot positions"]
        
        Controller["Motor Controller<br/>- PD control<br/>- Torque limits<br/>- Position commands"]
    end
    
    Sensors --> ObsBuilder
    ObsBuilder --> Policy
    Policy --> Estimator
    Policy --> Controller
    Estimator -.provides state.-> ObsBuilder
    Controller --> Sensors
    
    style Policy fill:#f9f9f9
```

**Sources:** [README.md:43]()

### TRON1_PF Bipedal Robot

The TRON1 point-foot biped has been deployed with the Explicit Estimator method, achieving stable bipedal walking.

**Deployment Configuration:**
- **Method:** Explicit Estimator (tron1_pf_ee)
- **DOF:** 6 (hip pitch/yaw, knee, ankle pitch per leg)
- **Observations:** 27 proprioceptive dims × 5 frame history
- **Estimator Labels:** 17 dims (privileged information)
- **Gait Type:** Periodic alternating bipedal gait
- **Deployment Format:** TorchScript (.pt file)

**Video Documentation:**
- Simulation demonstration: [README.md:44]() (tron1_pf_ee_demo.gif)
- Real robot deployment: [Bilibili video](https://www.bilibili.com/video/BV1MdePzcEvk/)

**Key Deployment Challenges:**
- **Balance Control:** Biped requires precise torque control for stability
- **Phase Coordination:** Periodic gait reward ensures alternating leg swing
- **Sit Pose Recovery:** Default pose initialization helps with failure recovery

**Sources:** [README.md:44]()

---

## Policy Loading and Inference

### TorchScript Policy Loading

TorchScript policies exported via [PolicyExporter](#5.3) can be loaded directly with PyTorch:

```python
# Conceptual pseudocode for loading TorchScript policy
import torch

# Load the exported policy
policy = torch.jit.load("path/to/exported_policy.pt")
policy.eval()  # Set to evaluation mode

# Inference loop (runs on real robot control thread)
while robot_running:
    # Read sensors
    sensor_data = robot.read_sensors()
    
    # Build observations (apply same transforms as training)
    obs = build_observations(sensor_data, history_buffer)
    obs_tensor = torch.tensor(obs).unsqueeze(0)
    
    # Run policy inference
    with torch.no_grad():
        actions = policy(obs_tensor)
    
    # Execute actions on robot
    robot.execute_actions(actions.squeeze().cpu().numpy())
    
    # Update history buffer for frame stacking
    history_buffer.append(sensor_data)
```

### Observation Construction

The real robot must construct observations matching the training distribution:

| Observation Component | Source | Transform |
|--------------------|--------|-----------|
| **Base Linear Velocity** | Estimator output or IMU integration | Scale by `lin_vel_scale` |
| **Base Angular Velocity** | IMU gyroscope | Scale by `ang_vel_scale` |
| **Projected Gravity** | IMU accelerometer + quaternion | Normalize to unit vector |
| **Commands** | User input (joystick/trajectory) | Scale by `commands_scale` |
| **DOF Positions** | Joint encoders - default positions | Scale by `dof_pos_scale` |
| **DOF Velocities** | Joint encoder derivatives | Scale by `dof_vel_scale` |
| **Previous Actions** | Action buffer | No scaling |

**Frame Stacking:** The observation builder maintains a circular buffer of the last N frames (5-20 depending on method) and concatenates them before feeding to the policy.

**Sources:** [README.md:1-71]()

---

## Control Loop Architecture

The real-time control loop on the robot follows this structure:

```mermaid
graph TD
    subgraph ControlLoop["Control Loop (50-100 Hz)"]
        ReadSensors["Read Sensors<br/>IMU, encoders, contacts"]
        
        BuildObs["Build Observation<br/>- Compute gravity projection<br/>- Stack frame history<br/>- Apply scaling/clipping"]
        
        Inference["Policy Inference<br/>Forward pass through network<br/>~1-5 ms"]
        
        Estimator["State Estimator<br/>(if using EE/TS method)<br/>Predict privileged info"]
        
        ClipActions["Clip Actions<br/>clip_actions range"]
        
        ScaleActions["Scale Actions<br/>action_scale<br/>+ default DOF positions"]
        
        PDControl["PD Controller<br/>Kp, Kd gains<br/>Compute torques"]
        
        ClipTorques["Clip Torques<br/>torque_limits"]
        
        SendCommands["Send Motor Commands<br/>CAN bus / Ethernet"]
        
        UpdateHistory["Update History Buffer<br/>Shift frames"]
        
        SafetyCheck{"Safety Check<br/>Joint limits?<br/>Excessive torque?<br/>Loss of contact?"}
    end
    
    ReadSensors --> BuildObs
    BuildObs --> Inference
    Inference --> Estimator
    Inference --> ClipActions
    Estimator -.velocity estimate.-> BuildObs
    ClipActions --> ScaleActions
    ScaleActions --> PDControl
    PDControl --> ClipTorques
    ClipTorques --> SafetyCheck
    SafetyCheck -->|Safe| SendCommands
    SafetyCheck -->|Unsafe| EmergencyStop["Emergency Stop<br/>Zero torques"]
    SendCommands --> UpdateHistory
    UpdateHistory --> ReadSensors
    
    style Inference fill:#f9f9f9
    style SafetyCheck fill:#f9f9f9
```

**Sources:** [README.md:1-71]()

---

## Safety Mechanisms

Real robot deployment requires multiple safety layers to prevent damage and ensure stable operation:

### Joint Limit Enforcement

```mermaid
graph LR
    subgraph JointSafety["Joint Limit Safety"]
        TargetPos["Target Position<br/>from policy output"]
        
        SoftLimits["Soft Limits Check<br/>dof_pos_limits<br/>margin before hard limit"]
        
        HardLimits["Hard Limits Check<br/>Physical joint constraints"]
        
        ClampPos["Clamp Position<br/>Enforce limits"]
        
        Penalty["Training Penalty<br/>-10.0 reward<br/>for violating soft limits"]
    end
    
    TargetPos --> SoftLimits
    SoftLimits --> HardLimits
    HardLimits --> ClampPos
    SoftLimits -.during training.-> Penalty
    
    style ClampPos fill:#f9f9f9
```

During training, soft limit violations trigger large negative rewards (`dof_pos_limits: -10.0`), teaching the policy to avoid dangerous joint configurations.

### Torque Limiting

Motor torques are clamped to safe ranges before execution:

```python
# Conceptual torque limiting
torques = compute_pd_control(target_pos, current_pos, target_vel, current_vel)
torques_clipped = torch.clamp(torques, -torque_limits, torque_limits)
robot.set_torques(torques_clipped)
```

### Emergency Stop Conditions

The control loop monitors for unsafe states and triggers emergency stops:

- **Joint Limit Violation:** Hard limits exceeded
- **Excessive Torque:** Sustained high torques (potential collision)
- **Loss of Contact:** Both feet lose contact (fall detection)
- **Communication Timeout:** Sensor/actuator communication failure
- **Orientation Threshold:** Base pitch/roll exceeds safe angles

**Sources:** [README.md:1-71]()

---

## Deployment Maturity Status

The framework has demonstrated successful real robot deployment for multiple platforms:

| Robot Platform | Method | Status | Documentation |
|---------------|--------|--------|---------------|
| **Unitree GO2** | Explicit Estimator (go2_ee) | ✅ Deployed | [Video](https://www.bilibili.com/video/BV1FPedzZEdi/) |
| **TRON1_PF** | Explicit Estimator (tron1_pf_ee) | ✅ Deployed | [Video](https://www.bilibili.com/video/BV1MdePzcEvk/) |
| **TRON1_SF** | Base method | 🔬 Simulation only | - |
| **Unitree G1** | DeepMimic | 🔬 Simulation only | - |

**Legend:**
- ✅ Successfully deployed to physical hardware
- 🔬 Simulation-tested, not yet deployed

**Sources:** [README.md:40-46]()

---

## Performance Considerations

### Inference Latency

Real-time control requires low-latency inference:

| Component | Typical Latency | Notes |
|-----------|----------------|-------|
| **Sensor Reading** | < 1 ms | Hardware-dependent |
| **Observation Construction** | < 1 ms | Frame stacking overhead |
| **Policy Forward Pass** | 1-5 ms | GPU/CPU, network size |
| **Estimator Forward Pass** | 1-3 ms | For EE/TS methods |
| **PD Control Computation** | < 1 ms | Simple calculation |
| **Total Loop Time** | 5-15 ms | Target: 50-100 Hz control |

Policies should run at **50 Hz minimum** (20 ms loop) to maintain stable control. Larger networks (e.g., Teacher-Student with history) may require GPU acceleration on embedded platforms.

### Deployment Hardware

Typical embedded compute platforms for real robot deployment:

- **NVIDIA Jetson Series:** Xavier NX, Orin Nano (GPU acceleration)
- **Intel NUC:** i7/i9 processors (CPU inference)
- **Custom Compute Boards:** Robot-specific onboard computers

**Sources:** [README.md:1-71]()

---

## Summary

Successful deployment to real robots requires:

1. **Policy Export:** Convert trained checkpoints to TorchScript/ONNX via [PolicyExporter](#5.3)
2. **Observation Matching:** Apply identical transforms (scaling, noise, clipping) as training
3. **Control Loop:** Implement real-time inference at 50-100 Hz with safety checks
4. **Sim-to-Real Transfer:** Leverage domain randomization and observation noise from training
5. **Safety Layers:** Enforce joint limits, torque limits, and emergency stop conditions
6. **Hardware Integration:** Interface with robot sensors and motor controllers

The framework has demonstrated successful deployment on GO2 quadruped and TRON1_PF biped platforms with the Explicit Estimator method, validating the sim-to-real pipeline effectiveness.

**Sources:** [README.md:1-71]()

---

# Page: Domain Randomization

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the domain randomization system in LeggedGym-Ex. Domain randomization is a critical technique for achieving robust sim-to-real transfer by training policies across a wide distribution of physical parameters. The system implements 7 categories of randomization covering physical properties, control parameters, and external perturbations.

For information about how domain randomization parameters are used in specific RL methods, see [RL Method Implementations](#5). For details on the privileged observation system that exposes these parameters to critic networks, see [Observation and Reward Architecture](#2.3).

---

## Overview

Domain randomization improves policy robustness by exposing the agent to diverse physical conditions during training. Instead of learning a policy for a single set of parameters, the agent learns to perform well across a distribution of environments with varying friction, mass, PD gains, and other physical properties. This diversity helps bridge the reality gap when deploying policies on physical robots.

**Key Benefits:**
- **Sim-to-Real Transfer**: Policies trained with domain randomization generalize better to real-world conditions where physical parameters are uncertain
- **Robustness**: Agents learn control strategies that are less sensitive to modeling errors and parameter variations
- **Privileged Learning**: Randomized parameters can be provided as privileged observations to the critic, enabling asymmetric actor-critic training

---

## Architecture

Domain randomization is implemented through a three-layer architecture: abstract interface definition, simulator-specific implementation, and environment-level orchestration.

### Domain Randomization System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["LeggedRobotCfg.domain_rand<br/>Lines 158-194"]
        
        Config --> ConfigPhysical["Physical Properties<br/>• randomize_friction<br/>• randomize_base_mass<br/>• randomize_com_displacement"]
        
        Config --> ConfigControl["Control Parameters<br/>• randomize_pd_gain<br/>• randomize_joint_armature<br/>• randomize_joint_friction<br/>• randomize_joint_damping"]
        
        Config --> ConfigPerturbation["External Perturbations<br/>• push_robots<br/>• push_links<br/>• randomize_ctrl_delay"]
    end
    
    subgraph "Abstract Interface"
        SimABC["Simulator ABC<br/>simulator.py:184-250"]
        
        SimABC --> InitDR["_init_domain_params()"]
        SimABC --> RandFriction["_randomize_friction(env_ids)"]
        SimABC --> RandMass["_randomize_base_mass(env_ids)"]
        SimABC --> RandCOM["_randomize_com_displacement(env_ids)"]
        SimABC --> RandPD["_randomize_pd_gain(env_ids)"]
        SimABC --> RandJoint["_randomize_joint_*()"]
        SimABC --> PushRobots["push_robots()"]
        SimABC --> PushLinks["push_links()"]
    end
    
    subgraph "Simulator Implementations"
        IsaacGym["IsaacGymSimulator<br/>Randomize at creation time"]
        Genesis["GenesisSimulator<br/>Runtime randomization"]
        IsaacLab["IsaacLabSimulator<br/>Runtime randomization"]
    end
    
    subgraph "Environment Layer"
        LeggedRobot["LeggedRobot<br/>legged_robot.py"]
        
        LeggedRobot --> ResetIdx["reset_idx(env_ids)<br/>Calls simulator.reset_idx()"]
        LeggedRobot --> PostPhysics["_post_physics_step_callback()<br/>Calls push_robots/push_links"]
        LeggedRobot --> PrivObs["compute_observations()<br/>Exposes DR params as privileged obs"]
    end
    
    subgraph "Domain Randomization Properties"
        DRProps["Simulator Properties<br/>Lines 546-624"]
        
        DRProps --> PropFriction["dr_friction_values"]
        DRProps --> PropMass["dr_added_base_mass"]
        DRProps --> PropCOM["dr_base_com_bias"]
        DRProps --> PropPush["dr_rand_push_vels"]
        DRProps --> PropPD["dr_kp_scale, dr_kd_scale"]
        DRProps --> PropJoint["dr_joint_armature<br/>dr_joint_friction<br/>dr_joint_damping"]
    end
    
    Config --> SimABC
    SimABC --> IsaacGym
    SimABC --> Genesis
    SimABC --> IsaacLab
    
    IsaacGym --> LeggedRobot
    Genesis --> LeggedRobot
    IsaacLab --> LeggedRobot
    
    LeggedRobot --> DRProps
    DRProps --> PrivObs
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194](), [legged_gym/simulator/simulator.py:184-250](), [legged_gym/simulator/simulator.py:546-624](), [legged_gym/envs/base/legged_robot.py:95-150]()

---

## Domain Randomization Types

The system implements 7 distinct categories of domain randomization, organized into three functional groups:

### Summary Table

| Category | Parameters | Randomization Timing | Privileged Obs | Configuration |
|----------|-----------|---------------------|----------------|---------------|
| **Friction** | Material friction coefficient | Per-reset | ✓ | `friction_range: [0.5, 1.25]` |
| **Base Mass** | Added mass to base link | Per-reset | ✓ | `added_mass_range: [-1., 1.]` kg |
| **COM Displacement** | Center of mass offset | Per-reset | ✓ | `com_pos_x/y/z_range: [-0.01, 0.01]` m |
| **PD Gains** | Proportional/derivative gain scaling | Per-reset | ✓ | `kp_range: [0.8, 1.2]`, `kd_range: [0.8, 1.2]` |
| **Joint Properties** | Armature, friction, damping | Per-reset | ✓ | See [6.2](#6.2) |
| **Push Robots** | Velocity perturbations to base | Periodic (every 15s) | ✓ | `max_push_vel_xy: 1.0` m/s |
| **Push Links** | Force perturbations to links | Periodic (every 15s) | ✗ | `max_push_force: 10.0` N |

**Note:** Control delay randomization is an additional parameter that affects action timing rather than physical properties.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

### Randomization Timing and Lifecycle

```mermaid
graph LR
    subgraph "Environment Creation"
        Create["_create_envs()"]
        Create --> InitDR["_init_domain_params()<br/>Initialize DR buffers"]
    end
    
    subgraph "Episode Reset"
        ResetIdx["reset_idx(env_ids)"]
        ResetIdx --> RandPhysical["Randomize Physical Properties<br/>• friction<br/>• mass<br/>• COM"]
        ResetIdx --> RandControl["Randomize Control Params<br/>• PD gains<br/>• joint properties"]
        ResetIdx --> RandDelay["Randomize Control Delay<br/>action_delay buffer"]
    end
    
    subgraph "During Episode"
        Step["step(actions)"]
        Step --> PostPhysics["_post_physics_step_callback()"]
        PostPhysics --> CheckPush{{"Every push_interval steps?"}}
        CheckPush -->|Yes| PushRobots["push_robots()<br/>Apply velocity perturbation"]
        CheckPush -->|Yes| PushLinks["push_links()<br/>Apply force perturbation"]
        CheckPush -->|No| Continue["Continue simulation"]
    end
    
    Create --> ResetIdx
    ResetIdx --> Step
    PushRobots --> Step
    PushLinks --> Step
    Continue --> Step
```

**Sources:** [legged_gym/envs/base/legged_robot.py:95-150](), [legged_gym/envs/base/legged_robot.py:305-323]()

---

## Configuration System

Domain randomization parameters are configured through the `LeggedRobotCfg.domain_rand` class. Each randomization type has a boolean flag to enable/disable it and associated range parameters.

### Configuration Structure

```mermaid
graph TB
    subgraph "LeggedRobotCfg.domain_rand"
        DR["domain_rand class<br/>Lines 158-194"]
        
        DR --> Friction["randomize_friction: bool<br/>friction_range: [0.5, 1.25]"]
        DR --> Mass["randomize_base_mass: bool<br/>added_mass_range: [-1., 1.] kg"]
        DR --> COM["randomize_com_displacement: bool<br/>com_pos_x_range: [-0.01, 0.01]<br/>com_pos_y_range: [-0.01, 0.01]<br/>com_pos_z_range: [-0.01, 0.01]"]
        DR --> PD["randomize_pd_gain: bool<br/>kp_range: [0.8, 1.2]<br/>kd_range: [0.8, 1.2]"]
        DR --> Armature["randomize_joint_armature: bool<br/>joint_armature_range: [0.0, 0.05]"]
        DR --> JFriction["randomize_joint_friction: bool<br/>joint_friction_range: [0.0, 0.1]"]
        DR --> Damping["randomize_joint_damping: bool<br/>joint_damping_range: [0.0, 1.0]"]
        DR --> PRobots["push_robots: bool<br/>push_interval_s: 15<br/>max_push_vel_xy: 1.0"]
        DR --> PLinks["push_links: bool<br/>push_links_interval_s: 15<br/>max_push_force: 10.0"]
        DR --> Delay["randomize_ctrl_delay: bool<br/>ctrl_delay_step_range: [0, 1]"]
    end
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

### Example Configuration

```python
class domain_rand:
    # Physical properties
    randomize_friction = True
    friction_range = [0.5, 1.25]  # 0.5x to 1.25x of base friction
    
    randomize_base_mass = True
    added_mass_range = [-1., 1.]  # ±1 kg variation
    
    randomize_com_displacement = True
    com_pos_x_range = [-0.01, 0.01]  # ±1 cm in x
    com_pos_y_range = [-0.01, 0.01]  # ±1 cm in y
    com_pos_z_range = [-0.01, 0.01]  # ±1 cm in z
    
    # Control parameters
    randomize_pd_gain = False  # Often disabled for stability
    kp_range = [0.8, 1.2]      # ±20% PD gain variation
    kd_range = [0.8, 1.2]
    
    # Joint properties (use with caution in Genesis)
    randomize_joint_armature = False
    randomize_joint_friction = False
    randomize_joint_damping = False
    
    # External perturbations
    push_robots = True
    push_interval_s = 15       # Every 15 seconds
    max_push_vel_xy = 1.       # Up to 1 m/s velocity impulse
    
    push_links = False
    push_links_interval_s = 15.0
    max_push_force = 10.0      # Up to 10 N force on links
    
    # Control delay
    randomize_ctrl_delay = False
    ctrl_delay_step_range = [0, 1]  # 0-1 step delay
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

---

## Privileged Observations

Domain randomization parameters are exposed as privileged observations to the critic network, enabling asymmetric actor-critic training. The actor observes only proprioceptive state, while the critic has access to ground-truth randomization parameters.

### Privileged Observation Computation

The privileged observation buffer includes domain randomization parameters alongside standard observations:

```mermaid
graph LR
    subgraph "Standard Observations"
        StdObs["• base_lin_vel<br/>• base_ang_vel<br/>• projected_gravity<br/>• commands<br/>• dof_pos<br/>• dof_vel<br/>• actions"]
    end
    
    subgraph "Domain Randomization Parameters"
        DRParams["• dr_friction_values<br/>• dr_added_base_mass<br/>• dr_base_com_bias<br/>• dr_rand_push_vels"]
    end
    
    subgraph "Optional Components"
        Optional["• measured_heights<br/>(if terrain.measure_heights)"]
    end
    
    StdObs --> Concat["torch.cat()"]
    DRParams --> Concat
    Optional --> Concat
    
    Concat --> PrivObsBuf["privileged_obs_buf<br/>Lines 199-222"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:199-222]()

### Code Implementation

The privileged observation computation is performed in `compute_observations()`:

```python
# Standard observations (actor)
self.obs_buf = torch.cat((
    self.simulator.base_lin_vel * self.obs_scales.lin_vel,
    self.simulator.projected_gravity,
    self.simulator.base_ang_vel * self.obs_scales.ang_vel,
    self.commands[:, :3] * self.commands_scale,
    (self.simulator.dof_pos - self.simulator.default_dof_pos) * self.obs_scales.dof_pos,
    self.simulator.dof_vel * self.obs_scales.dof_vel,
    self.actions
), dim=-1)

# Privileged observations (critic)
if self.num_privileged_obs is not None:
    self.privileged_obs_buf = torch.cat((
        self.simulator.base_lin_vel * self.obs_scales.lin_vel,
        self.simulator.base_ang_vel * self.obs_scales.ang_vel,
        self.simulator.projected_gravity,
        self.commands[:, :3] * self.commands_scale,
        (self.simulator.dof_pos - self.simulator.default_dof_pos) * self.obs_scales.dof_pos,
        self.simulator.dof_vel * self.obs_scales.dof_vel,
        self.actions,
        self.last_actions,
        self.simulator.dr_friction_values,        # 1 dim
        self.simulator.dr_added_base_mass,        # 1 dim
        self.simulator.dr_base_com_bias,          # 3 dims
        self.simulator.dr_rand_push_vels[:, :2],  # 2 dims
    ), dim=-1)
```

**Privileged observation dimensions:** Standard obs + 7 additional dimensions for domain randomization parameters.

**Sources:** [legged_gym/envs/base/legged_robot.py:174-222]()

---

## Simulator Backend Differences

Different simulator backends implement domain randomization differently due to their architectural constraints:

### Backend Comparison

| Feature | IsaacGym | Genesis | IsaacLab |
|---------|----------|---------|----------|
| **Friction randomization** | Creation-time | Runtime | Runtime |
| **Mass randomization** | Creation-time | Runtime | Runtime |
| **COM randomization** | Creation-time | Runtime | Runtime |
| **PD gain randomization** | Runtime | Runtime | Runtime |
| **Joint property randomization** | Supported | Limited* | Supported |
| **Push robots/links** | Supported | Supported | Supported |

**Note:** Genesis can randomize joint properties (armature, friction, damping), but it requires batching DOF/link info which significantly slows simulation. The configuration warns against enabling these flags in Genesis (see [legged_robot_config.py:181-183]()).

**Sources:** [legged_gym/envs/base/legged_robot_config.py:181-183]()

---

## Usage in RL Methods

Domain randomization is used across all RL methods in LeggedGym-Ex. Different methods may leverage privileged observations differently:

### Method-Specific Usage

| Method | Uses Privileged Obs | DR Parameter Usage |
|--------|---------------------|-------------------|
| **Vanilla** | Optional | Standard asymmetric training if enabled |
| **Walk These Ways** | Yes | Critic observes DR params + behavior params |
| **Teacher-Student** | Yes | Teacher has full DR params, student learns from history |
| **Explicit Estimator** | Yes | DR params used as estimator labels |
| **DreamWaQ** | Yes | DR params + VAE latent representation |
| **Constraints as Terminations** | Optional | Same as vanilla |

For detailed information on how each method uses domain randomization, see:
- [Walk These Ways](#4.2.2)
- [Teacher-Student](#4.2.3)
- [Explicit Estimator](#4.2.4)

---

## Sub-Pages

This page provides an overview of the domain randomization system. For detailed information on specific randomization categories, see:

- **[6.1 Physical Property Randomization](#6.1)**: Friction, base mass, and center of mass displacement
- **[6.2 Control and Joint Randomization](#6.2)**: PD gain scaling and joint properties (armature, friction, damping)
- **[6.3 External Perturbations](#6.3)**: Push robots, push links, and control delay randomization

---

## Best Practices

**Recommended Configuration:**
1. **Always enable:** Friction, base mass, COM displacement, push robots
2. **Use with caution:** PD gain randomization (can destabilize training)
3. **Avoid in Genesis:** Joint armature/friction/damping (performance penalty)
4. **Moderate ranges:** Start conservative and increase if sim-to-real gap persists

**Tuning Guidelines:**
- **Friction range:** `[0.5, 1.25]` covers most real-world surfaces
- **Added mass:** `[-1, 1]` kg for small robots, `[-2, 2]` kg for larger robots
- **COM displacement:** `[-0.01, 0.01]` m is usually sufficient
- **Push interval:** 15 seconds balances robustness and stability
- **PD gain variation:** `[0.9, 1.1]` if enabled (narrower than default)

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

---

# Page: Physical Property Randomization

# Physical Property Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



## Purpose and Scope

This page documents the physical property randomization system in LeggedGym-Ex, which randomizes fundamental physical characteristics of the robot and environment to improve sim-to-real transfer. Specifically, this covers:

- **Friction randomization**: Surface friction coefficients (0.5-1.25x nominal)
- **Base mass randomization**: Added mass to the robot base (±1-2kg)
- **Center of Mass (COM) displacement**: COM position offsets (±0.01-0.03m per axis)

For other types of domain randomization, see [Control and Joint Randomization](#6.2) for PD gains and joint properties, and [External Perturbations](#6.3) for push forces and control delays. For the overall domain randomization system, see [Domain Randomization](#6).

---

## Overview

Physical property randomization addresses the reality gap by training policies that are robust to variations in physical parameters that are difficult to precisely measure or model. By exposing the policy to a wide range of friction coefficients, mass distributions, and COM positions during training, the learned controller becomes less sensitive to parameter uncertainties when deployed on real hardware.

The system operates through a **privileged learning paradigm**: the randomized physical properties are included in the critic's privileged observations during training, allowing the value function to account for environment variations, while the actor learns to perform well across all randomized configurations without direct access to these parameters.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-173]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["LeggedRobotCfg.domain_rand"]
        Config --> FricConfig["randomize_friction: bool<br/>friction_range: [0.5, 1.25]"]
        Config --> MassConfig["randomize_base_mass: bool<br/>added_mass_range: [-1.0, 1.0]"]
        Config --> COMConfig["randomize_com_displacement: bool<br/>com_pos_x/y/z_range: [-0.01, 0.01]"]
    end
    
    subgraph "Simulator Abstraction"
        SimProps["Simulator Properties"]
        SimProps --> FricProp["dr_friction_values<br/>Tensor[num_envs, 1]"]
        SimProps --> MassProp["dr_added_base_mass<br/>Tensor[num_envs, 1]"]
        SimProps --> COMProp["dr_base_com_bias<br/>Tensor[num_envs, 3]"]
    end
    
    subgraph "Environment Integration"
        PrivObs["compute_observations()"]
        PrivObs --> PrivBuf["privileged_obs_buf<br/>Includes DR params"]
    end
    
    subgraph "Backend Implementations"
        IGym["IsaacGymSimulator<br/>_randomize_rigid_body_props()"]
        Gen["GenesisSimulator<br/>_randomize_rigid_body_props()"]
        ILab["IsaacLabSimulator<br/>_randomize_rigid_body_props()"]
    end
    
    FricConfig -.configures.-> SimProps
    MassConfig -.configures.-> SimProps
    COMConfig -.configures.-> SimProps
    
    SimProps --> IGym
    SimProps --> Gen
    SimProps --> ILab
    
    FricProp --> PrivObs
    MassProp --> PrivObs
    COMProp --> PrivObs
    
    PrivBuf --> Critic["Critic Network<br/>Uses privileged info"]
```

**Diagram: Physical Property Randomization Data Flow**

This diagram shows how configuration parameters flow through the simulator abstraction to become privileged observations used by the critic during training.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-173](), [legged_gym/envs/base/legged_robot.py:199-217]()

---

## Friction Randomization

### Configuration

Friction randomization scales the static and dynamic friction coefficients of the terrain and robot contact surfaces. This simulates variations in ground conditions (wet, dry, dusty) and foot pad wear.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `randomize_friction` | `bool` | `True` | Enable/disable friction randomization |
| `friction_range` | `List[float, float]` | `[0.5, 1.25]` | Min/max friction coefficient multipliers |

The friction values are sampled uniformly within the specified range at environment creation or reset. A friction multiplier of `0.5` represents slippery conditions (ice, wet surfaces), while `1.25` represents high-friction conditions (rubber on dry concrete).

### Implementation

The randomized friction value is stored as a scalar per environment in the simulator's `dr_friction_values` property (shape: `[num_envs, 1]`). Each simulator backend applies this multiplier to the terrain's base friction coefficients defined in `terrain.static_friction` and `terrain.dynamic_friction`.

```mermaid
graph LR
    BaseFriction["terrain.static_friction<br/>terrain.dynamic_friction"]
    Multiplier["friction_range<br/>[0.5, 1.25]"]
    Sample["Uniform Sample<br/>per environment"]
    Applied["Applied Friction<br/>base_friction × multiplier"]
    Storage["dr_friction_values<br/>Tensor[num_envs, 1]"]
    
    BaseFriction --> Applied
    Multiplier --> Sample
    Sample --> Applied
    Sample --> Storage
```

**Diagram: Friction Randomization Flow**

**Sources:** [legged_gym/envs/base/legged_robot_config.py:159-161](), [legged_gym/envs/go2/go2_config.py:64-65]()

### Privileged Observation Integration

The friction multiplier is included in the privileged observation buffer at index position after the base proprioceptive observations. In the base implementation:

```python
self.privileged_obs_buf = torch.cat((
    # ... base observations ...
    self.simulator.dr_friction_values,        # 1 dim
    # ... other privileged obs ...
), dim=-1)
```

The value is normalized by subtracting the mean of the friction range (computed in `_parse_cfg()` as `friction_value_offset`).

**Sources:** [legged_gym/envs/base/legged_robot.py:211](), [legged_gym/envs/base/legged_robot.py:456-457]()

---

## Base Mass Randomization

### Configuration

Base mass randomization adds a random mass offset to the robot's base link, simulating payload variations, modeling errors, and battery charge levels. This is critical for robots that carry equipment or have significant mass variations during operation.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `randomize_base_mass` | `bool` | `True` | Enable/disable mass randomization |
| `added_mass_range` | `List[float, float]` | `[-1.0, 1.0]` | Min/max added mass in kilograms |

For the GO2 quadruped (nominal mass ~15kg), the default range of `±1kg` represents approximately `±6.7%` mass variation.

### Implementation

The added mass is sampled uniformly within the specified range and stored in `dr_added_base_mass` (shape: `[num_envs, 1]`). The simulator backend modifies the inertia tensor and mass properties of the base link at environment creation or reset.

```mermaid
graph TB
    NominalMass["Base Link Nominal Mass<br/>from URDF"]
    AddedMass["added_mass_range<br/>[-1.0, 1.0] kg"]
    Sample["Uniform Sample<br/>per environment"]
    FinalMass["Final Mass = <br/>nominal + added"]
    Storage["dr_added_base_mass<br/>Tensor[num_envs, 1]"]
    Inertia["Updated Inertia Tensor<br/>scaled proportionally"]
    
    NominalMass --> FinalMass
    AddedMass --> Sample
    Sample --> FinalMass
    Sample --> Storage
    FinalMass --> Inertia
```

**Diagram: Base Mass Randomization Flow**

**Sources:** [legged_gym/envs/base/legged_robot_config.py:162-164](), [legged_gym/envs/go2/go2_config.py:66-67]()

### Privileged Observation Integration

The added mass value (in kg) is included in the privileged observation buffer:

```python
self.privileged_obs_buf = torch.cat((
    # ... base observations ...
    self.simulator.dr_added_base_mass,        # 1 dim
    # ... other privileged obs ...
), dim=-1)
```

No normalization offset is applied since the range is symmetric around zero.

**Sources:** [legged_gym/envs/base/legged_robot.py:212]()

---

## Center of Mass Displacement Randomization

### Configuration

COM displacement randomization offsets the center of mass position from its nominal location, simulating modeling errors, payload distribution asymmetries, and manufacturing tolerances. This is particularly important for maintaining balance under COM uncertainty.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `randomize_com_displacement` | `bool` | `True` | Enable/disable COM randomization |
| `com_pos_x_range` | `List[float, float]` | `[-0.01, 0.01]` | X-axis displacement in meters |
| `com_pos_y_range` | `List[float, float]` | `[-0.01, 0.01]` | Y-axis displacement in meters |
| `com_pos_z_range` | `List[float, float]` | `[-0.01, 0.01]` | Z-axis displacement in meters |

The default ranges of `±0.01m` (±1cm) per axis represent typical modeling uncertainties. Some tasks may use larger ranges (e.g., `±0.03m`) for more aggressive randomization.

### Implementation

The COM displacement is sampled uniformly for each axis and stored in `dr_base_com_bias` (shape: `[num_envs, 3]`). The simulator backend modifies the center of mass offset property of the base link.

```mermaid
graph TB
    NominalCOM["Nominal COM Position<br/>from URDF"]
    XRange["com_pos_x_range<br/>[-0.01, 0.01] m"]
    YRange["com_pos_y_range<br/>[-0.01, 0.01] m"]
    ZRange["com_pos_z_range<br/>[-0.01, 0.01] m"]
    
    SampleX["Sample X offset"]
    SampleY["Sample Y offset"]
    SampleZ["Sample Z offset"]
    
    FinalCOM["Final COM = <br/>nominal + offset"]
    Storage["dr_base_com_bias<br/>Tensor[num_envs, 3]"]
    
    XRange --> SampleX
    YRange --> SampleY
    ZRange --> SampleZ
    
    NominalCOM --> FinalCOM
    SampleX --> FinalCOM
    SampleY --> FinalCOM
    SampleZ --> FinalCOM
    
    SampleX --> Storage
    SampleY --> Storage
    SampleZ --> Storage
```

**Diagram: COM Displacement Randomization Flow**

**Sources:** [legged_gym/envs/base/legged_robot_config.py:169-173](), [legged_gym/envs/go2/go2_config.py:71-74]()

### Privileged Observation Integration

The 3D COM displacement vector is included in the privileged observation buffer:

```python
self.privileged_obs_buf = torch.cat((
    # ... base observations ...
    self.simulator.dr_base_com_bias,          # 3 dims (x, y, z)
    # ... other privileged obs ...
), dim=-1)
```

**Sources:** [legged_gym/envs/base/legged_robot.py:213]()

---

## Configuration Reference

### Complete Parameter Table

The following table shows all physical property randomization parameters with their configuration paths and typical values across different robot platforms:

| Parameter | Config Path | GO2 Default | TRON1 Default | Type |
|-----------|-------------|-------------|---------------|------|
| Friction Enable | `domain_rand.randomize_friction` | `True` | `True` | `bool` |
| Friction Range | `domain_rand.friction_range` | `[0.5, 1.25]` | `[0.5, 1.25]` | `List[float]` |
| Mass Enable | `domain_rand.randomize_base_mass` | `True` | `True` | `bool` |
| Mass Range | `domain_rand.added_mass_range` | `[-1.0, 1.0]` | `[-2.0, 2.0]` | `List[float]` |
| COM Enable | `domain_rand.randomize_com_displacement` | `True` | `True` | `bool` |
| COM X Range | `domain_rand.com_pos_x_range` | `[-0.01, 0.01]` | `[-0.03, 0.03]` | `List[float]` |
| COM Y Range | `domain_rand.com_pos_y_range` | `[-0.01, 0.01]` | `[-0.03, 0.03]` | `List[float]` |
| COM Z Range | `domain_rand.com_pos_z_range` | `[-0.01, 0.01]` | `[-0.03, 0.03]` | `List[float]` |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-173](), [legged_gym/envs/go2/go2_config.py:63-74]()

---

## Configuration to Code Mapping

```mermaid
graph TB
    subgraph "Configuration Classes"
        BaseConfig["LeggedRobotCfg.domain_rand<br/>legged_robot_config.py:158-173"]
        GO2Config["GO2Cfg.domain_rand<br/>go2_config.py:63-74"]
        
        BaseConfig --> GO2Config
    end
    
    subgraph "Environment Initialization"
        ParseCfg["LeggedRobot._parse_cfg()<br/>legged_robot.py:444-465"]
        ParseCfg --> OffsetCalc["friction_value_offset<br/>kp_scale_offset<br/>kd_scale_offset"]
    end
    
    subgraph "Simulator Properties"
        Props["Simulator Abstract Properties<br/>31 abstract methods"]
        Props --> Fric["dr_friction_values<br/>@property, @abstractmethod"]
        Props --> Mass["dr_added_base_mass<br/>@property, @abstractmethod"]
        Props --> COM["dr_base_com_bias<br/>@property, @abstractmethod"]
    end
    
    subgraph "Backend Implementations"
        IGymImpl["IsaacGymSimulator<br/>_randomize_rigid_body_props()"]
        GenImpl["GenesisSimulator<br/>_randomize_rigid_body_props()"]
        ILabImpl["IsaacLabSimulator<br/>_randomize_rigid_body_props()"]
    end
    
    subgraph "Observation Construction"
        CompObs["LeggedRobot.compute_observations()<br/>legged_robot.py:171-223"]
        CompObs --> PrivBuf["privileged_obs_buf assembly<br/>lines 200-217"]
    end
    
    GO2Config -.parsed by.-> ParseCfg
    Props --> IGymImpl
    Props --> GenImpl
    Props --> ILabImpl
    
    Fric --> PrivBuf
    Mass --> PrivBuf
    COM --> PrivBuf
```

**Diagram: Configuration to Implementation Code Mapping**

This diagram maps configuration parameters to their corresponding code entities across the configuration, environment, simulator, and observation layers.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-173](), [legged_gym/envs/base/legged_robot.py:171-223](), [legged_gym/envs/base/legged_robot.py:444-465]()

---

## Privileged Observation Buffer Structure

The physical property randomization values are concatenated into the privileged observation buffer in a specific order. Understanding this structure is important for teacher-student methods and explicit estimators.

```mermaid
graph LR
    subgraph "Privileged Observation Buffer Assembly"
        Base["Base Observations<br/>lin_vel, ang_vel, gravity<br/>commands, dof_pos/vel<br/>actions, last_actions"]
        
        DR["Domain Rand Params"]
        DR --> Fric["dr_friction_values<br/>1 dim"]
        DR --> Mass["dr_added_base_mass<br/>1 dim"]
        DR --> COM["dr_base_com_bias<br/>3 dims (x,y,z)"]
        DR --> Push["dr_rand_push_vels<br/>2 dims (x,y)"]
        
        Heights["Terrain Heights<br/>(if measure_heights=True)<br/>187 or 49 dims"]
        
        Base --> Concat["torch.cat()"]
        DR --> Concat
        Heights --> Concat
        
        Concat --> PrivObsBuf["privileged_obs_buf<br/>Total: 67-495 dims"]
    end
```

**Diagram: Privileged Observation Buffer Structure**

The privileged observation buffer includes base proprioceptive observations, all domain randomization parameters (including the three physical properties), and optionally terrain height measurements.

**Sources:** [legged_gym/envs/base/legged_robot.py:199-223]()

---

## Simulator Backend Implementation Details

Each simulator backend implements the abstract properties `dr_friction_values`, `dr_added_base_mass`, and `dr_base_com_bias` through its `_randomize_rigid_body_props()` method. The randomization occurs at different times depending on the backend:

| Backend | Randomization Timing | Method | Notes |
|---------|---------------------|---------|-------|
| **IsaacGym** | Environment creation | `_randomize_rigid_body_props()` | Applied once when environment is created; requires recreation to change |
| **Genesis** | Environment creation | `_randomize_rigid_body_props()` | Applied during batch scene building |
| **IsaacLab** | Environment reset | `_randomize_rigid_body_props()` | Can be re-applied at runtime when environments reset |

### IsaacGym Implementation Pattern

In IsaacGym, physical properties are set during environment creation and cannot be changed at runtime:

```
1. _create_envs() called
2. For each environment:
   - Load actor from URDF
   - Call _randomize_rigid_body_props(env_id)
   - Sample friction, mass, COM offsets
   - Apply to rigid body properties
   - Store in dr_* buffers
3. Properties remain fixed until environment recreation
```

### Genesis Implementation Pattern

Genesis uses batch scene building, so randomization happens once for all environments:

```
1. _build_scene() called
2. Sample all randomization values at once
   - Shape: [num_envs, ...] for vectorization
3. Apply to entity properties in batch
4. Store in dr_* tensors
5. Build scene with randomized properties
```

### IsaacLab Implementation Pattern

IsaacLab supports runtime domain randomization through its event manager:

```
1. reset_idx(env_ids) called
2. Event manager triggers randomization
3. For resetting environments:
   - Re-sample friction, mass, COM
   - Apply through Articulation API
   - Update dr_* buffers for env_ids
4. Properties updated without full recreation
```

The key advantage of runtime randomization (IsaacLab) is that it allows for more diverse training data, as physical properties change every episode rather than being fixed for the entire training run.

**Sources:** Implementation details are backend-specific and located in respective simulator classes under `legged_gym/simulator/`

---

## Example: GO2 Configuration

The following shows the complete physical property randomization configuration for the GO2 quadruped:

```python
# legged_gym/envs/go2/go2_config.py
class domain_rand(LeggedRobotCfg.domain_rand):
    randomize_friction = True
    friction_range = [0.5, 1.25]           # 0.5x to 1.25x nominal friction
    
    randomize_base_mass = True
    added_mass_range = [-1., 1.]           # ±1 kg (~6.7% for 15kg robot)
    
    randomize_com_displacement = True
    com_pos_x_range = [-0.01, 0.01]        # ±1 cm in X
    com_pos_y_range = [-0.01, 0.01]        # ±1 cm in Y  
    com_pos_z_range = [-0.01, 0.01]        # ±1 cm in Z
```

These conservative ranges balance sim-to-real transfer robustness with training stability. More aggressive ranges can be used for tasks requiring higher robustness at the cost of potentially slower learning.

**Sources:** [legged_gym/envs/go2/go2_config.py:63-74]()

---

## Impact on Training

Physical property randomization affects training dynamics in several ways:

### Sample Efficiency
Randomized physical properties increase the diversity of training experiences, potentially reducing sample efficiency in early training but improving generalization. Policies typically require 10-20% more iterations to converge compared to non-randomized training.

### Policy Robustness  
The primary benefit is significantly improved robustness to modeling errors and parameter uncertainties. Policies trained with physical property randomization show:
- **Reduced slip failures** on varied terrain (friction randomization)
- **Better balance under payload variations** (mass randomization)  
- **Stable locomotion despite COM errors** (COM displacement randomization)

### Critic Learning
The inclusion of physical properties in privileged observations helps the critic accurately estimate value functions across different physical configurations, leading to more stable policy updates and better credit assignment.

### Sim-to-Real Transfer
Empirically, physical property randomization is one of the most important factors for successful sim-to-real transfer. Real-world experiments show that policies trained without these randomizations often fail on first deployment, while randomized policies typically work out-of-the-box with minimal tuning.

**Sources:** [legged_gym/envs/base/legged_robot.py:199-223]()

---

## Related Systems

- For control-related randomization (PD gains, joint properties), see [Control and Joint Randomization](#6.2)
- For external disturbances (push forces, delays), see [External Perturbations](#6.3)
- For the overall domain randomization framework, see [Domain Randomization](#6)
- For how privileged observations are used in training, see [Teacher-Student](#4.2.3) and [Observation and Reward Architecture](#2.3)

---

# Page: Control and Joint Randomization

# Control and Joint Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py)
- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



## Purpose and Scope

This page documents the control and joint randomization subsystem of the domain randomization framework. It covers PD gain scaling and joint property randomization (armature, friction, damping) that help create robust policies for sim-to-real transfer by exposing the agent to varied control dynamics during training.

For physical property randomization (friction, mass, COM), see [Physical Property Randomization](#6.1). For external perturbations (push forces, control delays), see [External Perturbations](#6.3).

---

## Overview

Control and joint randomization introduces variability in the robot's control system and joint dynamics across parallel environments. This prevents the policy from overfitting to specific actuator characteristics and enables robust deployment on real hardware where exact motor parameters are unknown or variable.

The system randomizes four key aspects:

| Randomization Type | Purpose | Typical Range |
|-------------------|---------|---------------|
| **PD Gain Scaling** | Varies controller responsiveness | 0.8-1.2× nominal gains |
| **Joint Armature** | Varies joint inertia | Hardware-specific ranges |
| **Joint Friction** | Varies resistive forces | Hardware-specific ranges |
| **Joint Damping** | Varies energy dissipation | Hardware-specific ranges |

All four randomization types are applied per-environment during reset and remain constant for the episode duration. The randomized values are exposed as privileged observations to the critic network during asymmetric actor-critic training.

**Sources:** [legged_gym/simulator/simulator.py:217-250](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170]()

---

## System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        DRCfg["domain_rand config<br/>- randomize_pd_gain<br/>- kp_range, kd_range<br/>- randomize_joint_*<br/>- joint_*_range"]
        CtrlCfg["control config<br/>- stiffness (kp)<br/>- damping (kd)"]
    end
    
    subgraph "Simulator ABC Interface"
        RandPD["_randomize_pd_gain(env_ids)<br/>Abstract method"]
        RandArm["_randomize_joint_armature(env_ids)<br/>Abstract method"]
        RandFric["_randomize_joint_friction(env_ids)<br/>Abstract method"]
        RandDamp["_randomize_joint_damping(env_ids)<br/>Abstract method"]
        
        PropKP["dr_kp_scale property<br/>Tensor (num_envs, num_dof)"]
        PropKD["dr_kd_scale property<br/>Tensor (num_envs, num_dof)"]
        PropArm["dr_joint_armature property<br/>Tensor (num_envs, num_dof)"]
        PropFric["dr_joint_friction property<br/>Tensor (num_envs, num_dof)"]
        PropDamp["dr_joint_damping property<br/>Tensor (num_envs, num_dof)"]
    end
    
    subgraph "Application Points"
        ResetIdx["reset_idx(env_ids)<br/>Triggers randomization"]
        CompTorques["_compute_torques(actions)<br/>Uses scaled PD gains"]
        CompObs["compute_observations()<br/>Includes DR params"]
    end
    
    subgraph "Torque Computation"
        PD["PD Controller<br/>torque = kp_scale × kp × (target - pos)<br/>+ kd_scale × kd × (0 - vel)"]
    end
    
    subgraph "Privileged Observation Buffer"
        PrivObs["domain_randomization_info<br/>- kp_scale (offset)<br/>- kd_scale (offset)<br/>- joint_armature<br/>- joint_friction<br/>- joint_damping"]
    end
    
    DRCfg --> RandPD
    DRCfg --> RandArm
    DRCfg --> RandFric
    DRCfg --> RandDamp
    CtrlCfg --> PD
    
    RandPD --> PropKP
    RandArm --> PropArm
    RandFric --> PropFric
    RandDamp --> PropDamp
    
    ResetIdx --> RandPD
    ResetIdx --> RandArm
    ResetIdx --> RandFric
    ResetIdx --> RandDamp
    
    PropKP --> PD
    PropKD --> PD
    PropKP --> PrivObs
    PropKD --> PrivObs
    PropArm --> PrivObs
    PropFric --> PrivObs
    PropDamp --> PrivObs
    
    PD --> CompTorques
    PrivObs --> CompObs
    
    style DRCfg fill:#f9f9f9
    style ResetIdx fill:#f9f9f9
    style PrivObs fill:#f9f9f9
```

**Diagram: Control Randomization System Architecture**

This diagram shows how configuration flows through the simulator abstraction to randomization methods, how randomized values are stored in properties, and how they're used in torque computation and observation construction.

**Sources:** [legged_gym/simulator/simulator.py:217-250](), [legged_gym/simulator/simulator.py:609-624]()

---

## PD Gain Randomization

### Purpose

PD (Proportional-Derivative) gain randomization scales the robot's joint controllers by multiplying the nominal `kp` (stiffness) and `kd` (damping) values by random scale factors. This simulates variations in actuator performance, motor wear, temperature effects, and manufacturing tolerances that occur in real hardware.

### Configuration

PD gain randomization is configured in the `domain_rand` section of the environment configuration:

```python
class domain_rand(LeggedRobotCfg.domain_rand):
    randomize_pd_gain = True
    kp_range = [0.8, 1.2]  # Scale factors for proportional gain
    kd_range = [0.8, 1.2]  # Scale factors for derivative gain
```

The nominal PD gains are defined in the `control` section:

```python
class control(LeggedRobotCfg.control):
    stiffness = {'Joint': 42.}   # Nominal kp [N*m/rad]
    damping = {'Joint': 2.5}     # Nominal kd [N*m*s/rad]
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:66-73](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:162-164]()

### Randomization Method

The abstract method `_randomize_pd_gain(env_ids)` is called during environment reset to sample new scale factors:

```python
@abstractmethod
def _randomize_pd_gain(self, env_ids: Tensor):
    """Randomizes the PD gain of the robot for the given environment IDs.

    Args:
        env_ids (Tensor): Environment IDs to randomize PD gain for.
    """
    return
```

Concrete implementations sample uniform random values within the configured ranges and store them in `_kp_scale` and `_kd_scale` tensors with shape `(num_envs, num_dof)`.

**Sources:** [legged_gym/simulator/simulator.py:244-250]()

### Torque Computation

The scaled gains are applied during torque computation via the `_compute_torques(actions)` method:

```
effective_kp = kp_scale * nominal_kp
effective_kd = kd_scale * nominal_kd
torque = effective_kp * (target_pos - current_pos) + effective_kd * (0 - current_vel)
```

This ensures that different environments experience different control responsiveness, training the policy to be robust to actuator variations.

**Sources:** [legged_gym/simulator/simulator.py:171-180]()

### Privileged Observation Usage

The PD gain scales are included in privileged observations for the critic network. An offset is typically subtracted to center the values around zero:

```python
domain_randomization_info = torch.cat((
    # ... other DR params ...
    (self.simulator._kp_scale - self.kp_scale_offset),  # num_actions
    (self.simulator._kd_scale - self.kd_scale_offset),  # num_actions
    # ... more DR params ...
), dim=-1)
```

The offsets are usually set to the midpoint of the randomization range (e.g., `kp_scale_offset = 1.0` for a `[0.8, 1.2]` range).

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:71-74]()

---

## Joint Property Randomization

Joint property randomization varies the physical characteristics of the robot's joints, simulating manufacturing variations, wear, and environmental conditions (temperature, lubrication, etc.).

### Joint Armature

**Definition:** Joint armature represents the rotor inertia of the actuator, affecting the joint's resistance to angular acceleration.

**Configuration:**
```python
randomize_joint_armature = True
joint_armature_range = [0.11, 0.13]  # [kg*m^2]
```

**Method:** `_randomize_joint_armature(env_ids)` samples values within the range and stores them in `_joint_armature` tensor `(num_envs, num_dof)`.

**Effect:** Higher armature values make joints harder to accelerate, requiring more torque for the same acceleration. This affects dynamic behaviors like quick direction changes.

**Sources:** [legged_gym/simulator/simulator.py:217-223](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:165-166]()

### Joint Friction

**Definition:** Joint friction represents resistive forces opposing joint motion, including bearing friction and seal drag.

**Configuration:**
```python
randomize_joint_friction = True
joint_friction_range = [0.00, 0.01]  # [N*m]
```

**Method:** `_randomize_joint_friction(env_ids)` samples values within the range and stores them in `_joint_friction` tensor `(num_envs, num_dof)`.

**Effect:** Friction introduces velocity-dependent torque losses, affecting the robot's ability to maintain smooth motion and requiring compensation by the controller.

**Sources:** [legged_gym/simulator/simulator.py:226-232](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:167-168]()

### Joint Damping

**Definition:** Joint damping represents energy dissipation proportional to joint velocity, modeling viscous effects in the actuator.

**Configuration:**
```python
randomize_joint_damping = True
joint_damping_range = [1.4, 1.45]  # [N*m*s/rad]
```

**Method:** `_randomize_joint_damping(env_ids)` samples values within the range and stores them in `_joint_damping` tensor `(num_envs, num_dof)`.

**Effect:** Damping creates velocity-proportional resistance, affecting high-speed motions and oscillation characteristics. Higher damping stabilizes joints but reduces responsiveness.

**Sources:** [legged_gym/simulator/simulator.py:235-241](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:169-170]()

---

## Randomization Lifecycle

```mermaid
sequenceDiagram
    participant Env as "LeggedRobot Environment"
    participant Sim as "Simulator"
    participant Physics as "Physics Engine"
    
    Note over Env,Physics: Episode Initialization
    
    Env->>Env: reset_idx(env_ids)
    activate Env
    
    Env->>Sim: _randomize_pd_gain(env_ids)
    activate Sim
    Sim->>Sim: Sample kp_scale, kd_scale<br/>from uniform distribution
    Sim->>Sim: Store in _kp_scale[env_ids]<br/>_kd_scale[env_ids]
    deactivate Sim
    
    Env->>Sim: _randomize_joint_armature(env_ids)
    activate Sim
    Sim->>Sim: Sample armature values
    Sim->>Physics: Set joint armature
    Sim->>Sim: Store in _joint_armature[env_ids]
    deactivate Sim
    
    Env->>Sim: _randomize_joint_friction(env_ids)
    activate Sim
    Sim->>Sim: Sample friction values
    Sim->>Physics: Set joint friction
    Sim->>Sim: Store in _joint_friction[env_ids]
    deactivate Sim
    
    Env->>Sim: _randomize_joint_damping(env_ids)
    activate Sim
    Sim->>Sim: Sample damping values
    Sim->>Physics: Set joint damping
    Sim->>Sim: Store in _joint_damping[env_ids]
    deactivate Sim
    
    deactivate Env
    
    Note over Env,Physics: Episode Execution (values constant)
    
    loop Every Control Step
        Env->>Env: compute_observations()
        activate Env
        Env->>Sim: Access dr_kp_scale property
        Sim-->>Env: _kp_scale tensor
        Env->>Sim: Access dr_kd_scale property
        Sim-->>Env: _kd_scale tensor
        Env->>Sim: Access dr_joint_* properties
        Sim-->>Env: _joint_armature/friction/damping
        Env->>Env: Construct privileged_obs_buf
        deactivate Env
        
        Env->>Sim: _compute_torques(actions)
        activate Sim
        Sim->>Sim: effective_kp = _kp_scale × nominal_kp
        Sim->>Sim: effective_kd = _kd_scale × nominal_kd
        Sim->>Sim: torque = effective_kp × error<br/>+ effective_kd × vel_error
        Sim->>Physics: Apply torques
        deactivate Sim
    end
    
    Note over Env,Physics: Episode Termination → Re-randomize
```

**Diagram: Control Randomization Lifecycle**

This sequence diagram shows when randomization occurs (at reset) and how randomized values persist throughout the episode, being used in both torque computation and observation construction.

**Sources:** [legged_gym/simulator/simulator.py:34-40](), [legged_gym/simulator/simulator.py:171-180]()

---

## Configuration Reference

### Domain Randomization Configuration

The `domain_rand` class in environment configuration files controls control and joint randomization:

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `randomize_pd_gain` | `bool` | Enable PD gain randomization | `True` |
| `kp_range` | `[float, float]` | Min/max scale factors for proportional gain | `[0.8, 1.2]` |
| `kd_range` | `[float, float]` | Min/max scale factors for derivative gain | `[0.8, 1.2]` |
| `randomize_joint_armature` | `bool` | Enable joint armature randomization | `True` |
| `joint_armature_range` | `[float, float]` | Min/max armature values [kg·m²] | `[0.11, 0.13]` |
| `randomize_joint_friction` | `bool` | Enable joint friction randomization | `True` |
| `joint_friction_range` | `[float, float]` | Min/max friction values [N·m] | `[0.00, 0.01]` |
| `randomize_joint_damping` | `bool` | Enable joint damping randomization | `True` |
| `joint_damping_range` | `[float, float]` | Min/max damping values [N·m·s/rad] | `[1.4, 1.45]` |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170]()

### Control Configuration

The `control` class defines nominal PD gains that are scaled by randomization:

| Parameter | Type | Description | Example Value |
|-----------|------|-------------|---------------|
| `stiffness` | `dict[str, float]` | Nominal proportional gains by joint pattern | `{'Joint': 42.}` |
| `damping` | `dict[str, float]` | Nominal derivative gains by joint pattern | `{'Joint': 2.5}` |
| `action_scale` | `float` | Maps actions to target joint positions | `0.25` |
| `decimation` | `int` | Control updates per policy action | `4` |

The dictionary keys match joint name patterns in the URDF. For example, `'Joint'` matches any joint containing "Joint" in its name.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:66-73]()

---

## Integration with Observation System

```mermaid
graph LR
    subgraph "Simulator Properties"
        KP["_kp_scale<br/>(num_envs, num_dof)"]
        KD["_kd_scale<br/>(num_envs, num_dof)"]
        ARM["_joint_armature<br/>(num_envs, num_dof)"]
        FRIC["_joint_friction<br/>(num_envs, num_dof)"]
        DAMP["_joint_damping<br/>(num_envs, num_dof)"]
    end
    
    subgraph "Offset Adjustment"
        KPAdj["kp_scale - offset"]
        KDAdj["kd_scale - offset"]
    end
    
    subgraph "Observation Construction"
        DRInfo["domain_randomization_info<br/>concatenate:"]
    end
    
    subgraph "Final Buffers"
        PrivObs["privileged_obs_buf<br/>(for critic)"]
        CriticObs["critic_obs_deque<br/>(frame stack)"]
    end
    
    KP --> KPAdj
    KD --> KDAdj
    KPAdj --> DRInfo
    KDAdj --> DRInfo
    ARM --> DRInfo
    FRIC --> DRInfo
    DAMP --> DRInfo
    
    DRInfo --> PrivObs
    DRInfo --> CriticObs
    
    style DRInfo fill:#f9f9f9
    style PrivObs fill:#f9f9f9
```

**Diagram: Control Randomization in Observation Pipeline**

Control and joint randomization parameters are concatenated into the `domain_randomization_info` tensor, which is part of the privileged observations available only to the critic during training. This enables asymmetric actor-critic training where the actor learns to perform well without knowing exact control parameters.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:65-78]()

### Observation Dimensions

For the TRON1_PF_EE environment example:

```python
domain_randomization_info = torch.cat((
    (self.simulator._friction_values - self.friction_value_offset),  # 1
    self.simulator._added_base_mass,                                 # 1
    self.simulator._base_com_bias,                                   # 3
    self.simulator._rand_push_vels[:, :2],                           # 2
    (self.simulator._kp_scale - self.kp_scale_offset),               # 6 (num_actions)
    (self.simulator._kd_scale - self.kd_scale_offset),               # 6 (num_actions)
    self.simulator._joint_armature,                                  # 6
    self.simulator._joint_friction,                                  # 6
    self.simulator._joint_damping,                                   # 6
), dim=-1)
# Total: 37 dimensions for TRON1 (6 DOF robot)
```

The control and joint parameters contribute 24 dimensions (4 × 6 DOF) to the 37-dimensional domain randomization observation.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:65-78]()

---

## Sim-to-Real Transfer Benefits

Control and joint randomization provides several key benefits for deployment on real hardware:

### Actuator Tolerance

Real actuators have manufacturing variations and temperature-dependent performance. By training with PD gain ranges like `[0.8, 1.2]`, the policy learns to compensate for ±20% variations in motor responsiveness.

### Wear and Aging

Joint friction and damping increase over time due to wear. Randomizing these parameters during training ensures the policy remains effective as hardware ages.

### Environmental Effects

Temperature affects motor constants, lubricant viscosity, and bearing friction. Joint property randomization captures these effects without requiring thermal simulation.

### Cross-Platform Transfer

Policies trained with wide randomization ranges can transfer across different hardware revisions or even different robot models with similar kinematics but different actuators.

### Reduced Calibration

Instead of requiring precise system identification for each robot, domain randomization enables zero-shot or few-shot transfer with minimal real-world fine-tuning.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170]()

---

## Implementation Considerations

### Per-DOF vs. Global Randomization

The current implementation applies **per-DOF randomization**, meaning each joint receives an independent random value. This is more realistic than global scaling, as real robots often have asymmetric wear and manufacturing variations.

### Randomization Timing

Randomization occurs only during `reset_idx()`, not during episode execution. This matches real-world deployment where hardware parameters are constant (or slowly varying) during a task, but may differ between tasks.

### Storage and Access

Randomized values are stored as internal tensors (`_kp_scale`, `_joint_armature`, etc.) and exposed through read-only properties (`dr_kp_scale`, `dr_joint_armature`, etc.). This encapsulation prevents accidental modification during episode execution.

### Simulator Backend Differences

Different simulators may apply joint properties differently:
- **IsaacGym:** Joint properties are set at creation time and cannot be changed at runtime for most properties
- **Genesis:** Supports runtime modification of all joint properties
- **IsaacLab:** Supports runtime modification through the Articulation API

The simulator abstraction handles these differences transparently.

**Sources:** [legged_gym/simulator/simulator.py:217-250](), [legged_gym/simulator/simulator.py:582-624]()

---

# Page: External Perturbations

# External Perturbations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



## Purpose and Scope

This page documents the external perturbation system in LeggedGym-Ex, which applies controlled disturbances to improve policy robustness. External perturbations simulate real-world uncertainties that are not captured by physical property randomization alone, such as unexpected impacts, communication delays, and environmental interactions.

The system implements three types of external perturbations:
1. **Push Robots**: Periodic velocity disturbances applied to the robot's base link
2. **Push Links**: Random forces applied to individual robot links
3. **Control Delay**: Action delay randomization to simulate latency in the control loop

For physical property randomization (friction, mass, COM), see [Physical Property Randomization](#6.1). For control and joint parameter randomization (PD gains, joint properties), see [Control and Joint Randomization](#6.2).

---

## System Overview

The external perturbation system is managed by the simulator abstraction layer and triggered by the base environment at specified intervals. Unlike physical property randomization which is applied at episode initialization, external perturbations occur during episode execution to simulate transient disturbances.

```mermaid
graph TB
    subgraph "Environment Step Cycle"
        PreStep["_pre_sim_step()<br/>LeggedRobot"]
        SimStep["simulator.step()<br/>Simulator ABC"]
        PostPhysics["_post_physics_step_callback()<br/>LeggedRobot"]
    end
    
    subgraph "Control Delay System"
        ActionQueue["action_queue<br/>[num_envs, max_delay+1, num_actions]"]
        ActionDelay["action_delay<br/>[num_envs]<br/>Random per env"]
        DelayedAction["Select action from queue<br/>based on delay index"]
        
        PreStep --> ActionQueue
        ActionQueue --> DelayedAction
        ActionDelay --> DelayedAction
        DelayedAction --> SimStep
    end
    
    subgraph "Push Perturbations"
        CheckInterval{"Step counter %<br/>push_interval == 0"}
        PushRobots["simulator.push_robots()<br/>Apply base velocity"]
        PushLinks["simulator.push_links()<br/>Apply link forces"]
        
        PostPhysics --> CheckInterval
        CheckInterval -->|"push_robots enabled"| PushRobots
        CheckInterval -->|"push_links enabled"| PushLinks
    end
    
    subgraph "Simulator Backend"
        ApplyVel["Apply random base velocity<br/>dr_rand_push_vels"]
        ApplyForce["Apply random link forces<br/>dr_rand_link_forces"]
        
        PushRobots --> ApplyVel
        PushLinks --> ApplyForce
    end
    
    subgraph "Privileged Observations"
        PrivObs["privileged_obs_buf includes:<br/>dr_rand_push_vels[:, :2]"]
        
        ApplyVel -.stored in.-> PrivObs
    end
    
    style PreStep fill:#f9f9f9
    style PostPhysics fill:#f9f9f9
    style CheckInterval fill:#fff4e1
```

**Sources:** [legged_gym/envs/base/legged_robot.py:231-253](), [legged_gym/envs/base/legged_robot.py:305-323]()

---

## Push Robots (Base Velocity Disturbances)

Push robots applies periodic random velocity disturbances to the robot's base link, simulating unexpected external forces such as impacts, wind, or contacts with the environment. This perturbation helps policies learn to maintain balance and recover from disturbances.

### Implementation

The push robots system operates as follows:

1. **Interval-based triggering**: Every `push_interval` timesteps, the system generates new random velocities
2. **Random velocity generation**: XY velocities sampled uniformly from `[-max_push_vel_xy, max_push_vel_xy]`
3. **Application**: Velocities are applied directly to the base link by the simulator backend
4. **Privileged information**: The current push velocities are included in privileged observations for asymmetric training

```mermaid
graph LR
    subgraph "Triggering Logic"
        StepCounter["common_step_counter"]
        CheckInterval{"counter %<br/>push_interval == 0"}
        
        StepCounter --> CheckInterval
    end
    
    subgraph "Push Robot Execution"
        PushCall["simulator.push_robots()"]
        SampleVel["Sample random XY velocities<br/>Uniform[-max_push_vel_xy, max_push_vel_xy]"]
        StoreVel["Store in dr_rand_push_vels<br/>[num_envs, 3]"]
        ApplyVel["Apply velocity to base link"]
        
        CheckInterval -->|Yes| PushCall
        PushCall --> SampleVel
        SampleVel --> StoreVel
        StoreVel --> ApplyVel
    end
    
    subgraph "Privileged Observation Integration"
        PrivObs["privileged_obs_buf includes:<br/>dr_rand_push_vels[:, :2]"]
        
        StoreVel --> PrivObs
    end
    
    style CheckInterval fill:#fff4e1
    style StoreVel fill:#e1f5ff
```

**Sources:** [legged_gym/envs/base/legged_robot.py:318-320](), [legged_gym/envs/base/legged_robot.py:214]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `push_robots` | bool | `True` | Enable/disable base velocity perturbations |
| `push_interval_s` | float | `15.0` | Time interval between pushes (seconds) |
| `max_push_vel_xy` | float | `1.0` | Maximum XY velocity magnitude (m/s) |

**Note**: The interval in seconds is converted to simulation timesteps in `_parse_cfg()`:
```python
self.cfg.domain_rand.push_interval = np.ceil(self.cfg.domain_rand.push_interval_s / self.dt)
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:166-168](), [legged_gym/envs/base/legged_robot.py:463]()

---

## Push Links (Random Link Forces)

Push links applies random forces to individual robot links, simulating localized impacts or interactions with objects. This perturbation is more realistic than base-only pushes for scenarios involving manipulation or contact-rich environments.

### Implementation

The push links system operates independently from push robots:

1. **Interval-based triggering**: Every `push_links_interval` timesteps, forces are applied
2. **Random force generation**: Forces sampled with magnitude up to `max_push_force` for each link
3. **Link-wise application**: Each link receives an independent random force vector
4. **Simulator-specific**: Implementation details vary by backend (IsaacGym, Genesis, IsaacLab)

```mermaid
graph TB
    subgraph "Triggering Logic"
        StepCounter["common_step_counter"]
        CheckInterval{"counter %<br/>push_links_interval == 0"}
        
        StepCounter --> CheckInterval
    end
    
    subgraph "Push Links Execution"
        PushCall["simulator.push_links()"]
        SelectLinks["Select target links<br/>All or subset"]
        SampleForce["Sample random forces<br/>Per link, up to max_push_force"]
        ApplyForce["Apply forces to links<br/>Simulator-specific API"]
        
        CheckInterval -->|Yes| PushCall
        PushCall --> SelectLinks
        SelectLinks --> SampleForce
        SampleForce --> ApplyForce
    end
    
    subgraph "Backend-Specific Implementation"
        IGym["IsaacGym:<br/>apply_rigid_body_force_tensors()"]
        Gen["Genesis:<br/>apply_external_force()"]
        ILab["IsaacLab:<br/>apply_external_force_and_torque()"]
        
        ApplyForce --> IGym
        ApplyForce --> Gen
        ApplyForce --> ILab
    end
    
    style CheckInterval fill:#fff4e1
    style ApplyForce fill:#e1f5ff
```

**Sources:** [legged_gym/envs/base/legged_robot.py:321-323]()

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `push_links` | bool | `False` | Enable/disable link force perturbations |
| `push_links_interval_s` | float | `15.0` | Time interval between pushes (seconds) |
| `max_push_force` | float | `10.0` | Maximum force magnitude per link (N) |

**Note**: Similar to push robots, the interval is converted to timesteps:
```python
self.cfg.domain_rand.push_links_interval = np.ceil(self.cfg.domain_rand.push_links_interval_s / self.dt)
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:191-193](), [legged_gym/envs/base/legged_robot.py:464]()

---

## Control Delay Randomization

Control delay randomization simulates latency and communication delays in real robotic systems by introducing variable delays between action computation and execution. Each environment receives a different random delay, creating diverse training scenarios.

### Implementation

The control delay system uses an action queue mechanism:

1. **Action queue**: Circular buffer of shape `[num_envs, max_delay+1, num_actions]` stores recent actions
2. **Per-environment delay**: Each environment has a random delay value from `ctrl_delay_step_range`
3. **Queue update**: Each step, new action is inserted at position 0, older actions shift right
4. **Delayed execution**: Action at index `action_delay[env_i]` is executed for environment `i`
5. **Reset behavior**: Queue and delays are reset when environments are reset

```mermaid
graph TB
    subgraph "Initialization"
        InitQueue["action_queue<br/>[num_envs, max_delay+1, num_actions]<br/>Initialized to zeros"]
        InitDelay["action_delay<br/>[num_envs]<br/>Random int in ctrl_delay_step_range"]
    end
    
    subgraph "Step Cycle"
        NewAction["New action from policy<br/>[num_envs, num_actions]"]
        ShiftQueue["Shift queue right:<br/>queue[:, 1:] = queue[:, :-1]"]
        InsertAction["Insert new action:<br/>queue[:, 0] = new_action"]
        SelectDelayed["Select delayed action:<br/>queue[range(num_envs), action_delay]"]
        ExecuteAction["Execute selected action"]
        
        NewAction --> ShiftQueue
        ShiftQueue --> InsertAction
        InsertAction --> SelectDelayed
        InitDelay --> SelectDelayed
        SelectDelayed --> ExecuteAction
    end
    
    subgraph "Reset Behavior"
        ResetTrigger["env_ids to reset"]
        ClearQueue["action_queue[env_ids] = 0"]
        ResampleDelay["action_delay[env_ids] =<br/>randint(ctrl_delay_step_range)"]
        
        ResetTrigger --> ClearQueue
        ResetTrigger --> ResampleDelay
    end
    
    InitQueue -.initial state.-> ShiftQueue
    InitDelay -.initial state.-> SelectDelayed
    
    style SelectDelayed fill:#e1f5ff
    style ResampleDelay fill:#fff4e1
```

**Sources:** [legged_gym/envs/base/legged_robot.py:242-246](), [legged_gym/envs/base/legged_robot.py:412-417](), [legged_gym/envs/base/legged_robot.py:145-149]()

### Queue Indexing Example

For `max_delay = 2` (delay range `[0, 2]`):

| Time Step | New Action | Queue State (after shift & insert) | Delay | Executed Action |
|-----------|------------|-------------------------------------|-------|-----------------|
| t=0 | a₀ | `[a₀, 0, 0]` | 2 | 0 |
| t=1 | a₁ | `[a₁, a₀, 0]` | 2 | 0 |
| t=2 | a₂ | `[a₂, a₁, a₀]` | 2 | a₀ |
| t=3 | a₃ | `[a₃, a₂, a₁]` | 1 | a₂ |
| t=4 | a₄ | `[a₄, a₃, a₂]` | 0 | a₄ |

This shows how different delay values select actions from different positions in the queue history.

### Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `randomize_ctrl_delay` | bool | `False` | Enable/disable action delay randomization |
| `ctrl_delay_step_range` | list[int] | `[0, 1]` | Min and max delay in simulation steps |

**Note**: The delay is in simulation steps, not control steps. With `decimation=4` and `dt=0.005`, one control step = 4 simulation steps = 0.02s. A delay range of `[0, 1]` means 0-5ms additional latency.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:175-176]()

---

## Configuration Reference

### Complete Domain Randomization Configuration

The following shows all external perturbation parameters within the `domain_rand` configuration class:

```python
class domain_rand:
    # Base velocity perturbations
    push_robots = True
    push_interval_s = 15
    max_push_vel_xy = 1.0
    
    # Link force perturbations
    push_links = False
    max_push_force = 10.0
    push_links_interval_s = 15.0
    
    # Control delay
    randomize_ctrl_delay = False
    ctrl_delay_step_range = [0, 1]
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

### Runtime Conversion

Interval parameters are converted from seconds to timesteps during initialization:

```python
# In LeggedRobot._parse_cfg()
self.cfg.domain_rand.push_interval = np.ceil(self.cfg.domain_rand.push_interval_s / self.dt)
self.cfg.domain_rand.push_links_interval = np.ceil(self.cfg.domain_rand.push_links_interval_s / self.dt)
```

Where `dt = cfg.sim.dt * cfg.control.decimation` is the control timestep.

**Sources:** [legged_gym/envs/base/legged_robot.py:463-464]()

---

## Integration with Privileged Observations

External perturbations are integrated into the privileged observation stream for asymmetric actor-critic training. This allows the critic to condition on perturbation information while the actor learns to be robust without access to this information.

### Privileged Observation Buffer

The `dr_rand_push_vels` tensor (only XY components) is concatenated into `privileged_obs_buf`:

```python
# In LeggedRobot.compute_observations()
if self.num_privileged_obs is not None:
    self.privileged_obs_buf = torch.cat(
        (
            self.simulator.base_lin_vel * self.obs_scales.lin_vel,
            self.simulator.base_ang_vel * self.obs_scales.ang_vel,
            self.simulator.projected_gravity,
            self.commands[:, :3] * self.commands_scale,
            (self.simulator.dof_pos - self.simulator.default_dof_pos) * self.obs_scales.dof_pos,
            self.simulator.dof_vel * self.obs_scales.dof_vel,
            self.actions,
            self.last_actions,
            self.simulator.dr_friction_values,        # 1 dim
            self.simulator.dr_added_base_mass,        # 1 dim
            self.simulator.dr_base_com_bias,          # 3 dims
            self.simulator.dr_rand_push_vels[:, :2],  # 2 dims (XY only)
        ),
        dim=-1,
    )
```

**Sources:** [legged_gym/envs/base/legged_robot.py:199-217]()

### Information Flow

```mermaid
graph LR
    subgraph "External Perturbation State"
        PushVel["dr_rand_push_vels<br/>[num_envs, 3]<br/>XYZ velocities"]
        LinkForce["dr_rand_link_forces<br/>[num_envs, num_links, 3]"]
        CtrlDelay["action_delay<br/>[num_envs]"]
    end
    
    subgraph "Observation Streams"
        ActorObs["obs_buf<br/>Standard observations<br/>No perturbation info"]
        CriticObs["privileged_obs_buf<br/>Includes dr_rand_push_vels[:, :2]"]
    end
    
    subgraph "Policy Components"
        Actor["Actor Network<br/>Must be robust<br/>without perturbation info"]
        Critic["Critic Network<br/>Uses privileged info<br/>for value estimation"]
    end
    
    PushVel -->|XY only| CriticObs
    LinkForce -.not currently included.-> CriticObs
    CtrlDelay -.not currently included.-> CriticObs
    
    ActorObs --> Actor
    CriticObs --> Critic
    
    style ActorObs fill:#ffe1e1
    style CriticObs fill:#e1f5ff
    style Actor fill:#ffe1e1
    style Critic fill:#e1f5ff
```

**Note**: Currently, only push robot velocities (XY components) are included in privileged observations. Link forces and control delays are not exposed to the critic.

**Sources:** [legged_gym/envs/base/legged_robot.py:214]()

---

## Usage Guidelines

### Recommended Settings by Robot Type

| Robot Type | push_robots | push_interval_s | max_push_vel_xy | push_links | randomize_ctrl_delay |
|------------|-------------|-----------------|-----------------|------------|----------------------|
| Quadruped (GO2) | `True` | `15.0` | `1.0` | `False` | `False` |
| Biped (TRON1) | `True` | `10.0` | `0.5-1.0` | `False` | `False` |
| Humanoid (G1) | `True` | `8.0` | `0.3-0.8` | `True` | `False` |

**Rationale**:
- Quadrupeds are generally more stable and can handle larger perturbations
- Bipeds require more frequent but smaller pushes to avoid catastrophic falls
- Humanoids benefit from link-level forces to simulate object manipulation
- Control delay is typically disabled unless specifically targeting deployment scenarios with known latency

### Tuning Recommendations

1. **Start conservative**: Begin with smaller `max_push_vel_xy` values and shorter intervals
2. **Monitor termination rate**: If > 30% of episodes terminate early, reduce perturbation magnitude
3. **Balance with curriculum**: Use weaker perturbations on difficult terrains, stronger on flat ground
4. **Combine with other DR**: External perturbations work best when combined with physical property randomization
5. **Control delay**: Only enable if deployment system has measurable latency (typically 1-3 control steps)

**Sources:** Based on configuration patterns across [legged_gym/envs/go2/](), [legged_gym/envs/tron1/]()

---

# Page: Curriculum Learning

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose and Scope

This document describes the three-level curriculum learning system implemented in LeggedGym-Ex. Curriculum learning progressively increases task difficulty as the agent demonstrates competence, enabling more efficient learning of complex locomotion behaviors.

The system implements three independent but complementary curriculum mechanisms:
1. **Terrain Curriculum**: Progressively increases terrain difficulty based on locomotion distance
2. **Command Curriculum**: Expands velocity command ranges based on tracking performance
3. **Behavior Parameter Curriculum**: Widens gait parameter ranges (Walk These Ways specific)

For general environment architecture, see [Environment System](#2.2). For domain randomization (a complementary robustness technique), see [Domain Randomization](#6).

---

## Curriculum System Architecture

The curriculum learning system is integrated into the environment reset cycle and operates at two different timescales:

```mermaid
graph TB
    subgraph "Environment Step Cycle"
        Step["step(actions)"]
        Physics["simulator.step()"]
        PostPhysics["post_physics_step()"]
        CheckTerm["check_termination()"]
        ComputeRew["compute_reward()"]
        ResetCheck{"reset_buf.nonzero()"}
        ResetIdx["reset_idx(env_ids)"]
        
        Step --> Physics
        Physics --> PostPhysics
        PostPhysics --> CheckTerm
        CheckTerm --> ComputeRew
        ComputeRew --> ResetCheck
        ResetCheck -->|"env_ids"| ResetIdx
        ResetCheck -->|"continue"| Return["return obs, rew, done"]
    end
    
    subgraph "Curriculum Updates in reset_idx()"
        TerrainCheck{"cfg.terrain.curriculum?"}
        TerrainUpdate["_update_terrain_curriculum(env_ids)"]
        
        CmdCheck{"cfg.commands.curriculum?<br/>AND<br/>common_step_counter % max_episode_length == 0"}
        CmdUpdate["_update_command_curriculum(env_ids)"]
        
        BehaviorUpdate["_update_behavior_param_curriculum(env_ids)<br/>(WTW only)"]
        
        Resample["_resample_commands(env_ids)<br/>_reset_dofs(env_ids)<br/>_reset_root_states(env_ids)"]
        
        ResetIdx --> TerrainCheck
        TerrainCheck -->|"True"| TerrainUpdate
        TerrainCheck -->|"False"| CmdCheck
        TerrainUpdate --> CmdCheck
        CmdCheck -->|"True"| CmdUpdate
        CmdCheck -->|"False"| Resample
        CmdUpdate --> BehaviorUpdate
        BehaviorUpdate --> Resample
    end
    
    subgraph "Curriculum State"
        TerrainLevels["simulator.terrain_levels<br/>(per-env)"]
        CommandRanges["command_ranges<br/>{'lin_vel_x': [min, max], ...}<br/>(global)"]
        BehaviorRanges["gait_period_range<br/>base_height_target_range<br/>foot_clearance_target_range<br/>pitch_target_range<br/>(global)"]
    end
    
    TerrainUpdate -.updates.-> TerrainLevels
    CmdUpdate -.updates.-> CommandRanges
    BehaviorUpdate -.updates.-> BehaviorRanges
```

**Key Observations:**

- **Terrain curriculum** updates per-environment on every reset
- **Command curriculum** updates globally, but only every `max_episode_length` steps to avoid excessive updates
- **Behavior parameter curriculum** (WTW-specific) updates globally with command curriculum
- All curricula use reward-based progression metrics to determine when to advance

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143]()

---

## Curriculum Decision Logic

The three curriculum types use different metrics and update mechanisms:

```mermaid
graph TD
    subgraph "Terrain Curriculum (Per-Environment)"
        TerrainReset["Environment Reset<br/>env_id"]
        CalcDist["distance = ||base_pos - env_origin||"]
        MoveUpCheck{"distance ><br/>env_length/2?"}
        MoveDownCheck{"distance <<br/>commanded_dist * 0.5?"}
        
        MoveUp["terrain_levels[env_id] += 1<br/>move to harder terrain"]
        MoveDown["terrain_levels[env_id] -= 1<br/>move to easier terrain"]
        StaySame["terrain_levels[env_id]<br/>unchanged"]
        
        UpdateOrigin["Update env_origins[env_id]<br/>to new terrain position"]
        
        TerrainReset --> CalcDist
        CalcDist --> MoveUpCheck
        MoveUpCheck -->|"Yes"| MoveUp
        MoveUpCheck -->|"No"| MoveDownCheck
        MoveDownCheck -->|"Yes"| MoveDown
        MoveDownCheck -->|"No"| StaySame
        
        MoveUp --> UpdateOrigin
        MoveDown --> UpdateOrigin
        StaySame --> UpdateOrigin
    end
    
    subgraph "Command Curriculum (Global)"
        CmdReset["Periodic Check<br/>(every max_episode_length steps)"]
        CalcTracking["avg_tracking_reward =<br/>mean(episode_sums['tracking_lin_vel'])"]
        ThreshCheck{"avg_tracking_reward ><br/>threshold * reward_scale?"}
        
        ExpandRange["command_ranges['lin_vel_x'][0] -= 0.5<br/>command_ranges['lin_vel_x'][1] += 0.5<br/>clip to [-max_curriculum, max_curriculum]"]
        NoExpand["command_ranges unchanged"]
        
        CmdReset --> CalcTracking
        CalcTracking --> ThreshCheck
        ThreshCheck -->|"Yes (>80%)"| ExpandRange
        ThreshCheck -->|"No"| NoExpand
    end
    
    subgraph "Behavior Param Curriculum (Global, WTW Only)"
        BehaviorReset["Periodic Check<br/>(with command curriculum)"]
        
        GaitCheck{"quad_periodic_gait<br/>reward > 80%?"}
        HeightCheck{"tracking_base_height<br/>reward > 90%?"}
        ClearanceCheck{"tracking_foot_clearance<br/>reward > 80%?"}
        OrientCheck{"tracking_orientation<br/>reward > 90%?"}
        
        ExpandGait["gait_period_range ±0.05<br/>num_gaits += 1 (max 4)"]
        ExpandHeight["base_height_target_range ±0.02"]
        ExpandClearance["foot_clearance_target_range ±0.01"]
        ExpandOrient["pitch_target_range ±0.05"]
        
        BehaviorReset --> GaitCheck
        BehaviorReset --> HeightCheck
        BehaviorReset --> ClearanceCheck
        BehaviorReset --> OrientCheck
        
        GaitCheck -->|"Yes"| ExpandGait
        HeightCheck -->|"Yes"| ExpandHeight
        ClearanceCheck -->|"Yes"| ExpandClearance
        OrientCheck -->|"Yes"| ExpandOrient
    end
```

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]()

---

## 7.1 Terrain Curriculum

The terrain curriculum implements a game-inspired progression system where individual environments are moved between terrain difficulty levels based on their locomotion performance.

### Implementation

The terrain curriculum operates on a per-environment basis during `reset_idx()`:

| Component | Description |
|-----------|-------------|
| **Trigger** | Every environment reset |
| **Metric** | Distance traveled from spawn origin |
| **Progression** | Move up if `distance > env_length/2`, move down if `distance < 0.5 * commanded_distance` |
| **State** | `simulator.terrain_levels[env_id]` (integer per environment) |
| **Configuration** | `cfg.terrain.curriculum = True/False` |

**Terrain Level Assignment Logic** (from `_update_terrain_curriculum()`):

```mermaid
flowchart LR
    Start["init_done check"]
    CalcDist["distance = norm(base_pos - env_origin)"]
    
    MoveUpCond["distance > terrain.env_length / 2"]
    MoveDownCond["distance < norm(commands) * max_episode_length_s * 0.5"]
    
    MoveUp["move_up = True<br/>Promote to harder terrain"]
    MoveDown["move_down = True<br/>Demote to easier terrain"]
    NoChange["move_up = False<br/>move_down = False"]
    
    SimUpdate["simulator.update_terrain_curriculum(<br/>env_ids, move_up, move_down)"]
    
    Start --> CalcDist
    CalcDist --> MoveUpCond
    MoveUpCond -->|"True"| MoveUp
    MoveUpCond -->|"False"| MoveDownCond
    MoveDownCond -->|"True & !move_up"| MoveDown
    MoveDownCond -->|"False"| NoChange
    
    MoveUp --> SimUpdate
    MoveDown --> SimUpdate
    NoChange --> SimUpdate
```

### Terrain Organization

Terrains are organized in a grid with increasing difficulty:

- **Rows (X-direction)**: Difficulty levels (default: 4 levels)
- **Columns (Y-direction)**: Terrain types (default: 4 types)
- **Proportions**: `[smooth_slope: 0.1, rough_slope: 0.1, stairs_up: 0.35, stairs_down: 0.25, discrete: 0.2]`

When an environment is promoted or demoted, it is repositioned to a new sub-terrain at the appropriate difficulty level. The `env_origins` buffer is updated accordingly.

### Configuration Parameters

From [legged_gym/envs/base/legged_robot_config.py:21-57]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `terrain.curriculum` | `False` | Enable/disable terrain curriculum |
| `terrain.max_init_terrain_level` | `1` | Starting difficulty level (0-indexed) |
| `terrain.num_rows` | `4` | Number of difficulty levels |
| `terrain.num_cols` | `4` | Number of terrain type variations |
| `terrain.terrain_length` | `6.0` | Length of each sub-terrain [m] |
| `terrain.terrain_proportions` | `[0.1, 0.1, 0.35, 0.25, 0.2]` | Distribution of terrain types |

### Logging

The current terrain level is logged to episode metrics:
```python
self.extras["episode"]["terrain_level"] = torch.mean(self.simulator.terrain_levels.float())
```

This allows monitoring curriculum progression in TensorBoard/Wandb.

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot_config.py:21-57]()

---

## 7.2 Command Curriculum

The command curriculum progressively expands the range of velocity commands as the agent demonstrates proficient tracking performance. Unlike terrain curriculum, this operates **globally** across all environments.

### Implementation

| Component | Description |
|-----------|-------------|
| **Trigger** | Every `max_episode_length` steps (to avoid frequent global updates) |
| **Metric** | Average `tracking_lin_vel` reward across resetting environments |
| **Progression** | Expand `lin_vel_x` range by ±0.5 m/s if reward > 80% of maximum |
| **State** | `self.command_ranges` dictionary (global) |
| **Configuration** | `cfg.commands.curriculum = True/False` |

**Update Logic** (from `_update_command_curriculum()`):

```python
if torch.mean(self.episode_sums["tracking_lin_vel"][env_ids]) / self.max_episode_length > \
        self.cfg.commands.curriculum_threshold * self.reward_scales["tracking_lin_vel"]:
    self.command_ranges["lin_vel_x"][0] = np.clip(
        self.command_ranges["lin_vel_x"][0] - 0.5, -self.cfg.commands.max_curriculum, 0.)
    self.command_ranges["lin_vel_x"][1] = np.clip(
        self.command_ranges["lin_vel_x"][1] + 0.5, 0., self.cfg.commands.max_curriculum)
```

### Progression Example

Typical progression starting from `lin_vel_x = [-0.5, 0.5]`:

| Iteration | Reward Performance | lin_vel_x Range | Expansion |
|-----------|-------------------|-----------------|-----------|
| 0-500 | Learning | `[-0.5, 0.5]` | Initial |
| 500-1000 | > 80% threshold | `[-1.0, 1.0]` | +0.5 m/s |
| 1000-1500 | > 80% threshold | `[-1.5, 1.5]` | +0.5 m/s |
| 1500-2000 | > 80% threshold | `[-2.0, 2.0]` | +0.5 m/s (capped at max_curriculum) |

### Configuration Parameters

From [legged_gym/envs/base/legged_robot_config.py:145-156]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `commands.curriculum` | `False` | Enable/disable command curriculum |
| `commands.max_curriculum` | `1.0` | Maximum absolute velocity command [m/s] |
| `commands.curriculum_threshold` | `0.8` | Reward threshold for progression (80%) |
| `commands.ranges.lin_vel_x` | `[-1.0, 1.0]` | Initial velocity range [m/s] |
| `commands.ranges.lin_vel_y` | `[-1.0, 1.0]` | Lateral velocity range (not curricularized) |
| `commands.ranges.ang_vel_yaw` | `[-1, 1]` | Angular velocity range [rad/s] (not curricularized) |

### Why Only `lin_vel_x`?

The curriculum only expands the forward/backward velocity range (`lin_vel_x`). This is because:
1. Forward velocity is the primary locomotion skill to learn
2. Lateral and angular velocities are typically learned in conjunction with forward motion
3. Simplifies curriculum logic and monitoring

### Logging

```python
self.extras["episode"]["max_command_x"] = self.command_ranges["lin_vel_x"][1]
```

This logs the current maximum forward velocity command, allowing visualization of curriculum progression.

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/base/legged_robot_config.py:145-156]()

---

## 7.3 Behavior Parameter Curriculum

The behavior parameter curriculum is specific to the **Walk These Ways (WTW)** method. It progressively expands the ranges of gait-related parameters and increases the number of available gait types as the agent masters periodic gaits.

### Walk These Ways Context

Walk These Ways uses a periodic reward framework that requires the agent to learn:
- Different gait patterns (trot, pronk, pace, bound)
- Variable gait periods (cycle duration)
- Variable foot clearance heights
- Variable base height targets
- Variable pitch angles

The curriculum starts with narrow ranges and a single gait type, then expands as competence is demonstrated.

### Implementation

The behavior parameter curriculum updates **globally** and checks multiple reward thresholds simultaneously:

```mermaid
graph TD
    subgraph "Behavior Parameter Ranges (Global State)"
        GaitPeriod["gait_period_range: [min, max]<br/>Start: [0.4, 0.4] (medium)<br/>Target: [0.3, 0.6]"]
        BaseHeight["base_height_target_range: [min, max]<br/>Start: [0.27, 0.27] (medium)<br/>Target: [0.2, 0.34]"]
        FootClearance["foot_clearance_target_range: [min, max]<br/>Start: [0.04, 0.04] (min)<br/>Target: [0.04, 0.12]"]
        PitchTarget["pitch_target_range: [min, max]<br/>Start: [0.0, 0.0] (medium)<br/>Target: [-0.3, 0.3]"]
        NumGaits["num_gaits: int<br/>Start: 1 (trot only)<br/>Target: 4 (trot/pronk/pace/bound)"]
    end
    
    subgraph "Curriculum Triggers"
        GaitReward{"quad_periodic_gait<br/>reward > 80%?"}
        HeightReward{"tracking_base_height<br/>reward > 90%?"}
        ClearanceReward{"tracking_foot_clearance<br/>reward > 80%?"}
        OrientReward{"tracking_orientation<br/>reward > 90%?"}
    end
    
    GaitReward -->|"Yes"| ExpandGait["gait_period_range[0] -= 0.05<br/>gait_period_range[1] += 0.05<br/>num_gaits += 1 (max 4)"]
    HeightReward -->|"Yes"| ExpandHeight["base_height_target_range[0] -= 0.02<br/>base_height_target_range[1] += 0.02"]
    ClearanceReward -->|"Yes"| ExpandClearance["foot_clearance_target_range[0] -= 0.01<br/>foot_clearance_target_range[1] += 0.01"]
    OrientReward -->|"Yes"| ExpandPitch["pitch_target_range[0] -= 0.05<br/>pitch_target_range[1] += 0.05"]
    
    ExpandGait -.updates.-> GaitPeriod
    ExpandGait -.updates.-> NumGaits
    ExpandHeight -.updates.-> BaseHeight
    ExpandClearance -.updates.-> FootClearance
    ExpandPitch -.updates.-> PitchTarget
```

### Parameter Details

**Gait Period Curriculum:**
- **Initial**: `[0.4, 0.4]` (fixed medium period)
- **Target**: `[0.3, 0.6]` (variable from fast to slow gaits)
- **Increment**: ±0.05 seconds
- **Coupled with**: `num_gaits` increases from 1 to 4

**Base Height Curriculum:**
- **Initial**: `[(min+max)/2, (min+max)/2]` = `[0.27, 0.27]`
- **Target**: `[0.2, 0.34]` (20cm to 34cm)
- **Increment**: ±0.02 meters
- **Purpose**: Learn to vary standing height

**Foot Clearance Curriculum:**
- **Initial**: `[0.04, 0.04]` (minimum safe clearance)
- **Target**: `[0.04, 0.12]` (4cm to 12cm)
- **Increment**: ±0.01 meters
- **Special case**: Pronk and bound gaits get fixed minimum clearance (safer)

**Pitch Target Curriculum:**
- **Initial**: `[0.0, 0.0]` (level orientation)
- **Target**: `[-0.3, 0.3]` (±17 degrees)
- **Increment**: ±0.05 radians
- **Purpose**: Learn to maintain pitch while moving

### Gait Type Progression

The number of available gait types increases from 1 to 4:

| `num_gaits` | Available Gaits | Theta Patterns |
|-------------|----------------|----------------|
| 1 | Trot only | FL:0.0, FR:0.5, RL:0.5, RR:0.0 |
| 2 | Trot, Pronk | + FL:0.0, FR:0.0, RL:0.0, RR:0.0 |
| 3 | Trot, Pronk, Pace | + FL:0.5, FR:0.0, RL:0.5, RR:0.0 |
| 4 | All gaits | + FL:0.0, FR:0.0, RL:0.5, RR:0.5 (Bound) |

Environments randomly sample from the available gaits during behavior parameter resampling.

### Update Frequency

From [legged_gym/envs/go2/go2_wtw/go2_wtw.py:120-122]():

```python
if self.cfg.commands.curriculum and (self.common_step_counter % self.max_episode_length == 0):
    self._update_command_curriculum(env_ids)
    self._update_behavior_param_curriculum(env_ids)
```

Both command and behavior curricula update together at the same frequency (every `max_episode_length` steps).

### Configuration

From [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]():

```python
class behavior_params_range:
    resampling_time = 5.0  # Resample behavior params every 5 seconds
    gait_period_range = [0.3, 0.6]
    foot_clearance_target_range = [0.04, 0.12]
    base_height_target_range = [0.2, 0.34]
    pitch_target_range = [-0.3, 0.3]
```

These define the **target** ranges. The actual curriculum starts from narrow/medium values and expands toward these limits.

### Logging

The current curriculum state is logged to episode metrics:

```python
self.extras["episode"]["gait_period_max"] = self.gait_period_range[1]
self.extras["episode"]["base_height_target_max"] = self.base_height_target_range[1]
self.extras["episode"]["foot_clearance_target_max"] = self.foot_clearance_target_range[1]
self.extras["episode"]["pitch_target_max"] = self.pitch_target_range[1]
self.extras["episode"]["num_gaits"] = self.num_gaits
```

This allows monitoring all five curriculum dimensions in TensorBoard/Wandb.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]()

---

## Code Entity Reference

The following table maps curriculum functionality to specific code entities:

| Curriculum Type | Configuration Class | Implementation Method | State Variables | Update Trigger |
|-----------------|--------------------|-----------------------|-----------------|----------------|
| **Terrain** | `LeggedRobotCfg.terrain.curriculum` | `LeggedRobot._update_terrain_curriculum()` | `simulator.terrain_levels` (per-env) | Every `reset_idx()` |
| **Command** | `LeggedRobotCfg.commands.curriculum` | `LeggedRobot._update_command_curriculum()` | `self.command_ranges` (global dict) | Every `max_episode_length` steps |
| **Behavior Params** | `GO2WTWCfg.rewards.behavior_params_range` | `GO2WTW._update_behavior_param_curriculum()` | `self.gait_period_range`, `self.base_height_target_range`, etc. (global) | Every `max_episode_length` steps |

### Key Methods

```mermaid
classDiagram
    class LeggedRobot {
        +terrain_levels: Tensor
        +command_ranges: Dict
        +episode_sums: Dict
        +_update_terrain_curriculum(env_ids)
        +_update_command_curriculum(env_ids)
        +reset_idx(env_ids)
    }
    
    class GO2WTW {
        +gait_period_range: List
        +base_height_target_range: List
        +foot_clearance_target_range: List
        +pitch_target_range: List
        +num_gaits: int
        +_update_behavior_param_curriculum(env_ids)
        +_resample_behavior_params(env_ids)
        +reset_idx(env_ids)
    }
    
    class Simulator {
        +terrain_levels: Tensor
        +env_origins: Tensor
        +update_terrain_curriculum(env_ids, move_up, move_down)
    }
    
    LeggedRobot --> Simulator : uses
    GO2WTW --|> LeggedRobot : inherits
```

### File Locations

| Component | File Path |
|-----------|-----------|
| Base terrain/command curriculum | [legged_gym/envs/base/legged_robot.py:255-356]() |
| Terrain configuration | [legged_gym/envs/base/legged_robot_config.py:21-57]() |
| Command configuration | [legged_gym/envs/base/legged_robot_config.py:145-156]() |
| Behavior param curriculum (WTW) | [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]() |
| Behavior param configuration (WTW) | [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]() |
| Behavior param initialization | [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]() |

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:113-178]()

---

## Curriculum Interaction with Training

The three curriculum types operate independently but share the reward signal as a common progression metric:

```mermaid
graph LR
    subgraph "Reward Computation"
        Rewards["episode_sums<br/>{'tracking_lin_vel': Tensor,<br/>'quad_periodic_gait': Tensor,<br/>'tracking_base_height': Tensor,<br/>...}"]
    end
    
    subgraph "Curriculum Decisions"
        TerrainCurr["Terrain Curriculum<br/>distance-based"]
        CmdCurr["Command Curriculum<br/>tracking_lin_vel reward"]
        BehaviorCurr["Behavior Param Curriculum<br/>multiple reward components"]
    end
    
    subgraph "Environment Difficulty"
        TerrainDiff["Terrain Difficulty<br/>(per-env, immediate)"]
        CmdDiff["Command Difficulty<br/>(global, delayed)"]
        BehaviorDiff["Behavior Param Difficulty<br/>(global, delayed)"]
    end
    
    Rewards --> CmdCurr
    Rewards --> BehaviorCurr
    
    TerrainCurr --> TerrainDiff
    CmdCurr --> CmdDiff
    BehaviorCurr --> BehaviorDiff
    
    TerrainDiff -.affects.-> Rewards
    CmdDiff -.affects.-> Rewards
    BehaviorDiff -.affects.-> Rewards
```

**Important Characteristics:**

1. **Terrain curriculum** is the only per-environment curriculum, allowing fine-grained difficulty matching
2. **Command and behavior curricula** are global, so all environments share the same difficulty (but get random samples within the range)
3. Curricula create a **feedback loop** where increased difficulty drives learning, which enables further difficulty increases
4. The system is **monotonically increasing** (no curriculum regression) - once expanded, ranges don't shrink

**Sources:** [legged_gym/envs/base/legged_robot.py:128-142](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:145-165]()

---

# Page: Terrain Curriculum

# Terrain Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



## Purpose and Scope

This page documents the terrain curriculum system that progressively increases terrain difficulty during training based on robot performance. The curriculum automatically moves environments between easier and harder terrains, enabling robots to learn robust locomotion skills through gradual progression.

For the broader curriculum learning framework, see [Curriculum Learning](#7). For command range expansion, see [Command Curriculum](#7.2). For behavior parameter progression in Walk These Ways, see [Behavior Parameter Curriculum](#7.3).

---

## Overview

The terrain curriculum implements a game-inspired difficulty progression system where each parallel environment can independently advance or regress through terrain difficulty levels based on its walking distance. This approach is inspired by procedurally generated game levels where player performance determines level difficulty.

**Key Characteristics:**

- **Performance-based progression**: Environments that travel far advance to harder terrains; those that struggle return to easier ones
- **Per-environment tracking**: Each of the 4096 parallel environments progresses independently
- **Grid-based organization**: Terrains organized as a 2D grid with rows representing difficulty levels and columns representing terrain types
- **Automatic balancing**: The system automatically distributes training time across difficulty levels based on agent capability

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot_config.py:21-58]()

---

## Terrain Grid Structure

Terrains are organized in a 2D grid structure where each cell represents a different subterrain configuration:

```mermaid
graph TB
    subgraph "Terrain Grid Organization"
        Grid["Terrain Grid<br/>num_rows × num_cols"]
        
        Grid --> Rows["Rows (X-axis)<br/>Difficulty Levels<br/>cfg.terrain.num_rows"]
        Grid --> Cols["Columns (Y-axis)<br/>Terrain Types<br/>cfg.terrain.num_cols"]
        
        Rows --> R0["Level 0: Easiest<br/>Flat or gentle slopes"]
        Rows --> R1["Level 1: Easy"]
        Rows --> R2["Level 2: Medium"]
        Rows --> R3["Level 3: Hard<br/>Steep slopes, tall stairs"]
        
        Cols --> Types["terrain_proportions<br/>[smooth_slope, rough_slope,<br/>stairs_up, stairs_down,<br/>discrete_obstacles]"]
    end
    
    subgraph "Subterrain Parameters"
        Cell["Each Subterrain Cell"]
        
        Cell --> Length["terrain_length<br/>6.0m (X dimension)"]
        Cell --> Width["terrain_width<br/>6.0m (Y dimension)"]
        Cell --> Platform["platform_size<br/>3.0m flat center"]
    end
    
    subgraph "Environment Placement"
        EnvOrigin["env_origins[env_id]<br/>XY position in grid"]
        
        EnvOrigin --> RowCalc["row = terrain_levels[env_id]<br/>Difficulty level (0 to num_rows-1)"]
        EnvOrigin --> ColCalc["col = terrain_types[env_id]<br/>Terrain type (0 to num_cols-1)"]
    end
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_rows` | 4 | Number of difficulty levels (X-axis) |
| `num_cols` | 4 | Number of terrain type variants (Y-axis) |
| `terrain_length` | 6.0 m | Length of each subterrain cell |
| `terrain_width` | 6.0 m | Width of each subterrain cell |
| `platform_size` | 3.0 m | Flat platform at cell center for spawning |
| `max_init_terrain_level` | 1 | Starting difficulty level (0-indexed) |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:47-56]()

---

## Curriculum Update Logic

The terrain curriculum evaluates each environment upon reset and decides whether to move it to a harder or easier terrain based on distance traveled during the episode.

### Decision Flow

```mermaid
flowchart TD
    Start["reset_idx(env_ids)<br/>Episode Reset Triggered"]
    
    Start --> CheckCurr{"cfg.terrain.curriculum<br/>enabled?"}
    CheckCurr -->|No| Skip["Skip curriculum update"]
    CheckCurr -->|Yes| CheckInit{"init_done?"}
    
    CheckInit -->|No| Skip2["Skip (initial reset)"]
    CheckInit -->|Yes| CalcDist["Calculate Distance Traveled<br/>distance = ||base_pos - env_origins||₂"]
    
    CalcDist --> MoveUpCheck{"distance ><br/>env_length / 2?"}
    MoveUpCheck -->|Yes| MoveUp["move_up = True<br/>Progress to harder terrain"]
    MoveUpCheck -->|No| MoveDownCheck{"distance <<br/>commanded_distance × 0.5?"}
    
    MoveDownCheck -->|Yes| MoveDown["move_down = True<br/>Regress to easier terrain"]
    MoveDownCheck -->|No| NoChange["move_up = move_down = False<br/>Stay at current level"]
    
    MoveUp --> Update["simulator.update_terrain_curriculum()<br/>Update terrain_levels[env_ids]<br/>Move env_origins[env_ids]"]
    MoveDown --> Update
    NoChange --> Update
    
    Update --> Log["Log terrain_level to extras"]
```

### Distance Calculation

The system computes horizontal distance traveled in the XY plane:

**Distance Metric:**
```
distance = ||base_pos[env_ids, :2] - env_origins[env_ids, :2]||₂
```

**Move Up Condition:**
```
distance > terrain.env_length / 2  (i.e., > 3.0m for default 6.0m length)
```

**Move Down Condition:**
```
distance < ||commands[env_ids, :2]||₂ × max_episode_length_s × 0.5
AND NOT move_up
```

The move-down threshold is command-aware: if the robot was commanded to walk at 1.0 m/s for a 20-second episode (max_episode_length_s), it should travel at least 10m (1.0 × 20 × 0.5). Failure to achieve half the expected distance triggers a level-down.

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273]()

---

## Integration with Training Loop

### Curriculum Update Timing

The terrain curriculum integrates with the environment reset mechanism:

```mermaid
sequenceDiagram
    participant Env as "LeggedRobot"
    participant Reset as "_reset_idx()"
    participant Curriculum as "_update_terrain_curriculum()"
    participant Sim as "Simulator"
    
    Note over Env: Episode terminates<br/>(fail_buf or time_out)
    
    Env->>Reset: reset_idx(env_ids)
    
    alt cfg.terrain.curriculum enabled
        Reset->>Curriculum: _update_terrain_curriculum(env_ids)
        Curriculum->>Curriculum: Calculate distance traveled
        Curriculum->>Curriculum: Determine move_up / move_down
        Curriculum->>Sim: update_terrain_curriculum(env_ids, move_up, move_down)
        Sim->>Sim: Update terrain_levels[env_ids]
        Sim->>Sim: Move env_origins[env_ids] to new grid cell
    end
    
    Reset->>Reset: _resample_commands(env_ids)
    Reset->>Reset: _reset_dofs(env_ids)
    Reset->>Reset: _reset_root_states(env_ids)
    Reset->>Sim: reset_idx(env_ids)
    
    Note over Reset: Log terrain_level to extras<br/>for monitoring
```

**Call Site in Reset Function:**

[legged_gym/envs/base/legged_robot.py:108-109]()
```python
# update curriculum
if self.cfg.terrain.curriculum:
    self._update_terrain_curriculum(env_ids)
```

This occurs **before** resampling commands and resetting robot states, ensuring the robot spawns in the appropriate terrain difficulty level for the next episode.

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143]()

---

## Configuration Reference

### Enabling Terrain Curriculum

**Configuration Class:** `LeggedRobotCfg.terrain`

**Required Settings:**

1. **Enable curriculum flag:**
   ```python
   class terrain:
       curriculum = True
   ```

2. **Use heightfield or trimesh terrain:**
   ```python
   class terrain:
       mesh_type = 'heightfield'  # or 'trimesh'
   ```
   
   The curriculum is automatically disabled for `mesh_type = 'plane'` [legged_gym/envs/base/legged_robot.py:451-452]()

3. **Configure grid structure:**
   ```python
   class terrain:
       num_rows = 4          # Difficulty levels
       num_cols = 4          # Terrain type variants
       terrain_length = 6.0  # Meters
       terrain_width = 6.0   # Meters
       platform_size = 3.0   # Flat spawn area
   ```

4. **Set starting difficulty:**
   ```python
   class terrain:
       max_init_terrain_level = 1  # Start at level 1 (0-indexed)
   ```

### Terrain Type Distribution

The `terrain_proportions` parameter controls the distribution of terrain types across columns:

```python
class terrain:
    # [smooth_slope, rough_slope, stairs_up, stairs_down, discrete_obstacles]
    terrain_proportions = [0.1, 0.1, 0.35, 0.25, 0.2]
```

- **smooth_slope**: 10% - Gentle continuous slopes
- **rough_slope**: 10% - Bumpy uneven slopes  
- **stairs_up**: 35% - Ascending staircases
- **stairs_down**: 25% - Descending staircases
- **discrete_obstacles**: 20% - Random stepping stones

These proportions determine how many columns are allocated to each terrain type in the grid.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:21-58]()

---

## Monitoring and Logging

### Logged Metrics

The curriculum system logs the average terrain level across all environments to track training progress:

**Logging Code:** [legged_gym/envs/base/legged_robot.py:135-137]()
```python
if self.cfg.terrain.curriculum:
    self.extras["episode"]["terrain_level"] = torch.mean(
        self.simulator.terrain_levels.float())
```

This metric appears in:
- **TensorBoard**: `episode/terrain_level`
- **Weights & Biases**: `episode/terrain_level` 
- **Console logs**: Printed during training iterations

### Interpretation

| Metric Value | Interpretation |
|--------------|----------------|
| 0.0 - 1.0 | Most environments on easiest levels (early training) |
| 1.0 - 2.0 | Intermediate difficulty (mid training) |
| 2.0 - 3.0 | Most environments on harder levels (late training) |
| Increasing trend | Policy improving, handling harder terrains |
| Decreasing trend | Policy degrading or curriculum too aggressive |
| Oscillating | Policy at capability limit for current difficulty |

**Sources:** [legged_gym/envs/base/legged_robot.py:135-137]()

---

## Simulator-Specific Implementation

The actual terrain level updates are delegated to the simulator backend through the abstract interface:

```mermaid
graph LR
    Base["LeggedRobot<br/>_update_terrain_curriculum()"]
    
    Base --> Abstract["Simulator ABC<br/>update_terrain_curriculum(env_ids, move_up, move_down)"]
    
    Abstract --> IG["IsaacGymSimulator<br/>Update terrain_levels<br/>Recompute env_origins<br/>from grid indices"]
    
    Abstract --> Gen["GenesisSimulator<br/>Update terrain_levels<br/>Recompute env_origins<br/>from grid indices"]
    
    Abstract --> IL["IsaacLabSimulator<br/>Update terrain_levels<br/>Recompute env_origins<br/>from grid indices"]
```

Each simulator backend implements:

1. **`terrain_levels`**: `torch.Tensor` of shape `(num_envs,)` storing current difficulty level for each environment
2. **`update_terrain_curriculum(env_ids, move_up, move_down)`**: Method that:
   - Increments `terrain_levels[env_ids]` where `move_up == True` (clamped to `num_rows - 1`)
   - Decrements `terrain_levels[env_ids]` where `move_down == True` (clamped to `0`)
   - Recomputes `env_origins[env_ids]` based on new grid positions
   - Updates any terrain-related internal state

**Sources:** [legged_gym/envs/base/legged_robot.py:273]()

---

## Practical Considerations

### Curriculum Pacing

The default thresholds (`env_length / 2` for move-up, `commanded_distance × 0.5` for move-down) create a moderate curriculum pace:

- **Conservative progression**: Robots must traverse half the terrain length (3m) to advance
- **Forgiving regression**: Only robots that fail to achieve 50% of commanded distance regress
- **Stability**: The `~move_up` condition in move-down prevents oscillation between levels

### Early vs. Late Training

**Early Training (iterations 0-500):**
- Most environments on levels 0-1
- Fast progression as basic locomotion improves
- High variance in terrain_level metric

**Mid Training (iterations 500-1500):**
- Environments distributed across levels 1-2
- Slower progression, more selective advancement
- Metric stabilizes with slight upward trend

**Late Training (iterations 1500+):**
- Concentration on levels 2-3
- Asymptotic behavior, curriculum saturates
- Metric plateaus near maximum level

### Disabling Curriculum

To disable terrain curriculum while keeping terrain diversity:

```python
class terrain:
    mesh_type = 'heightfield'  # Keep terrain variety
    curriculum = False          # Disable progression
    max_init_terrain_level = 3  # Spawn directly on hardest level
```

This is useful for evaluation or testing policy robustness.

**Sources:** [legged_gym/envs/base/legged_robot.py:108-109](), [legged_gym/envs/base/legged_robot_config.py:31]()

---

## Related Systems

- **Terrain Generation**: See [Terrain Generation](#9.2) for details on how heightfield and trimesh terrains are created
- **Command Curriculum**: See [Command Curriculum](#7.2) for velocity range expansion
- **Domain Randomization**: See [Domain Randomization](#6) for complementary robustness techniques
- **Base Environment**: See [Base Environment (LeggedRobot)](#4.1) for complete reset mechanism

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143](), [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot_config.py:21-58]()

---

# Page: Command Curriculum

# Command Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose and Scope

Command Curriculum implements progressive expansion of velocity command ranges during training. The system starts with conservative command ranges and gradually widens them as the policy demonstrates proficient tracking performance. This curriculum learning approach helps the policy learn stable locomotion at low speeds before tackling more challenging high-speed commands.

For information about terrain-based curriculum, see [Terrain Curriculum](#7.1). For behavior parameter curriculum specific to Walk These Ways, see [Behavior Parameter Curriculum](#7.3).

---

## Overview

The command curriculum monitors the policy's linear velocity tracking reward during training. When tracking performance exceeds a configurable threshold (default 80% of maximum possible reward), the system expands both the minimum and maximum ranges of commanded velocities. This creates a natural progression from simple standing/walking behaviors to more complex high-speed locomotion.

The curriculum applies to linear velocity commands in x and y directions, as well as angular velocity around the yaw axis. Command ranges are shared across all parallel environments and updated periodically based on aggregate performance metrics.

**Key Characteristics:**
- **Performance-driven**: Expansion triggered by tracking reward threshold
- **Global update**: Command ranges apply to all environments simultaneously
- **Conservative expansion**: Incremental increases of ±0.5 m/s per update
- **Bounded**: Capped at configurable maximum curriculum value

---

## Command Curriculum State Machine

```mermaid
stateDiagram-v2
    [*] --> Initial_Range
    
    Initial_Range: Initial Command Range<br/>lin_vel_x: [-0.5, 0.5] m/s<br/>lin_vel_y: [-1.0, 1.0] m/s<br/>ang_vel_yaw: [-1, 1] rad/s
    
    Initial_Range --> Evaluate: Episode resets<br/>(every max_episode_length steps)
    
    Evaluate: Evaluate Tracking Performance<br/>Check: tracking_lin_vel_reward ><br/>curriculum_threshold * reward_scale
    
    Evaluate --> Expand_Range: Performance exceeds threshold
    Evaluate --> Initial_Range: Performance below threshold
    
    Expand_Range: Expand Command Ranges<br/>min -= 0.5<br/>max += 0.5<br/>Clip to [-max_curriculum, max_curriculum]
    
    Expand_Range --> Resample: Update ranges
    
    Resample: Resample Commands<br/>For resetting environments<br/>Sample from expanded range
    
    Resample --> Evaluate: Continue training
    
    Evaluate --> Max_Range: Reached max_curriculum
    Max_Range: Maximum Range<br/>lin_vel_x: [-max_curriculum, max_curriculum]
    
    Max_Range --> Evaluate: Continue at max
```

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/base/legged_robot_config.py:145-156]()

---

## Configuration Parameters

The command curriculum is configured through the `commands` class in environment configuration files:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `curriculum` | bool | False | Enable/disable command curriculum |
| `curriculum_threshold` | float | 0.8 | Fraction of maximum reward required to trigger expansion (0.0-1.0) |
| `max_curriculum` | float | 1.0 | Maximum absolute value for command ranges [m/s or rad/s] |
| `num_commands` | int | 4 | Number of command dimensions (lin_vel_x, lin_vel_y, ang_vel_yaw, heading) |
| `resampling_time` | float | 10.0 | Time interval between command resampling [seconds] |

**Command Range Configuration:**

```python
class ranges:
    lin_vel_x = [-1.0, 1.0]    # [min, max] in m/s
    lin_vel_y = [-1.0, 1.0]    # [min, max] in m/s
    ang_vel_yaw = [-1, 1]      # [min, max] in rad/s
    heading = [-3.14, 3.14]    # [min, max] in radians
```

These initial ranges define the starting point for curriculum learning. The `max_curriculum` parameter caps how far these ranges can expand during training.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:145-156](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:75-87]()

---

## Implementation Details

### Command Range Expansion Algorithm

The curriculum expansion logic is implemented in `_update_command_curriculum`:

```mermaid
graph TD
    Start["_update_command_curriculum(env_ids)"] --> CheckReward{"Mean tracking_lin_vel reward ><br/>curriculum_threshold *<br/>reward_scale?"}
    
    CheckReward -->|Yes| ExpandMin["Decrease minimum range<br/>command_ranges['lin_vel_x'][0]<br/>-= 0.5"]
    CheckReward -->|No| End[Return]
    
    ExpandMin --> ClipMin["Clip to [-max_curriculum, 0.0]"]
    ClipMin --> ExpandMax["Increase maximum range<br/>command_ranges['lin_vel_x'][1]<br/>+= 0.5"]
    ExpandMax --> ClipMax["Clip to [0.0, max_curriculum]"]
    ClipMax --> End
```

**Implementation Code:**
```python
# [legged_gym/envs/base/legged_robot.py:344-356]
def _update_command_curriculum(self, env_ids):
    """ Implements a curriculum of increasing commands """
    # If the tracking reward is above 80% of the maximum, increase the range
    if torch.mean(self.episode_sums["tracking_lin_vel"][env_ids]) / self.max_episode_length > \
            self.cfg.commands.curriculum_threshold * self.reward_scales["tracking_lin_vel"]:
        self.command_ranges["lin_vel_x"][0] = np.clip(
            self.command_ranges["lin_vel_x"][0] - 0.5, -self.cfg.commands.max_curriculum, 0.)
        self.command_ranges["lin_vel_x"][1] = np.clip(
            self.command_ranges["lin_vel_x"][1] + 0.5, 0., self.cfg.commands.max_curriculum)
```

**Key Details:**
- **Performance metric**: Uses cumulative `tracking_lin_vel` reward divided by episode length
- **Threshold calculation**: Compares normalized reward to `curriculum_threshold * reward_scale`
- **Expansion rate**: ±0.5 m/s per successful evaluation
- **Only x-axis**: Currently only expands `lin_vel_x` range (not y or yaw)
- **Symmetric expansion**: Both minimum and maximum bounds expand equally

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356]()

---

### Update Timing and Conditions

Command curriculum updates occur conditionally during environment resets:

```mermaid
sequenceDiagram
    participant Step as step()
    participant Post as post_physics_step()
    participant Reset as reset_idx(env_ids)
    participant Update as _update_command_curriculum()
    participant Resample as _resample_commands()
    
    Step->>Post: After simulator.step()
    Post->>Post: check_termination()
    Post->>Post: compute_reward()
    
    Note over Post: reset_buf indicates which<br/>environments need reset
    
    Post->>Reset: env_ids = reset_buf.nonzero()
    
    Note over Reset: Update only at specific intervals
    
    Reset->>Reset: Check curriculum enabled
    Reset->>Reset: Check common_step_counter %<br/>max_episode_length == 0
    
    alt Curriculum update condition met
        Reset->>Update: _update_command_curriculum(env_ids)
        Update->>Update: Evaluate tracking reward
        Update->>Update: Expand ranges if threshold exceeded
    end
    
    Reset->>Resample: _resample_commands(env_ids)
    Note over Resample: Sample new commands<br/>from current ranges
```

**Update Conditions:**
1. **Curriculum enabled**: `cfg.commands.curriculum == True`
2. **Periodic check**: `common_step_counter % max_episode_length == 0`
3. **Has resetting environments**: `len(env_ids) > 0`

This periodic update strategy prevents excessive range modifications and allows sufficient data collection at each curriculum level.

**Sources:** [legged_gym/envs/base/legged_robot.py:111-112](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:120-122]()

---

### Command Resampling from Updated Ranges

After curriculum updates, commands are resampled for resetting environments:

```mermaid
graph LR
    A["_resample_commands(env_ids)"] --> B["Sample lin_vel_x<br/>from current range"]
    B --> C["Sample lin_vel_y<br/>from current range"]
    C --> D{"heading_command<br/>mode?"}
    D -->|True| E["Sample heading angle<br/>from [-π, π]"]
    D -->|False| F["Sample ang_vel_yaw<br/>from current range"]
    E --> G["Apply magnitude filter:<br/>Set to zero if norm < 0.2"]
    F --> G
    G --> H["Update commands buffer"]
```

**Resampling Implementation:**
- **Random uniform sampling**: Commands drawn uniformly from `[min, max]` ranges
- **Heading mode**: If enabled, angular velocity computed from heading error rather than directly sampled
- **Zero-velocity filter**: Commands with magnitude < 0.2 set to zero to encourage standing
- **Periodic resampling**: Also occurs during episodes every `resampling_time` seconds

**Command Buffer Structure:**
```
commands[:, 0] = lin_vel_x   # Forward velocity [m/s]
commands[:, 1] = lin_vel_y   # Lateral velocity [m/s]
commands[:, 2] = ang_vel_yaw # Yaw angular velocity [rad/s]
commands[:, 3] = heading     # Target heading angle [rad] (if heading_command=True)
```

**Sources:** [legged_gym/envs/base/legged_robot.py:325-342]()

---

## Integration with Training Loop

The command curriculum integrates seamlessly with the episode reset and logging system:

```mermaid
graph TD
    subgraph "Training Iteration"
        A[Collect Rollouts] --> B[Episode Ends]
        B --> C[reset_idx called]
    end
    
    subgraph "reset_idx Flow"
        C --> D{Terrain curriculum<br/>enabled?}
        D -->|Yes| E[_update_terrain_curriculum]
        D -->|No| F{Command curriculum<br/>enabled?}
        E --> F
        
        F -->|Yes| G{"step_counter %<br/>max_episode_length<br/>== 0?"}
        F -->|No| H[_resample_commands]
        
        G -->|Yes| I[_update_command_curriculum]
        G -->|No| H
        
        I --> H
        H --> J[_reset_dofs]
        J --> K[_reset_root_states]
    end
    
    subgraph "Logging"
        K --> L[Log episode rewards]
        L --> M{"Command curriculum<br/>enabled?"}
        M -->|Yes| N["extras['episode']['max_command_x']<br/>= current range max"]
        M -->|No| O[Continue]
        N --> O
    end
    
    O --> P[Continue Training]
```

**Logged Metrics:**
- `extras["episode"]["max_command_x"]`: Current maximum x-velocity command range
- `extras["episode"]["rew_tracking_lin_vel"]`: Average tracking reward (triggers expansion)

These metrics can be monitored in TensorBoard or Weights & Biases to visualize curriculum progression.

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:113-178]()

---

## Curriculum Progression Example

**Typical Training Progression for GO2 Quadruped:**

| Training Iteration | Tracking Performance | `lin_vel_x` Range | Status |
|-------------------|---------------------|-------------------|--------|
| 0-500 | Learning basic stability | [-0.5, 0.5] m/s | Initial |
| 500-1000 | 75% of max reward | [-0.5, 0.5] m/s | No change |
| 1000-1500 | 82% of max reward | [-1.0, 1.0] m/s | ✓ Expanded |
| 1500-2000 | 78% of max reward | [-1.0, 1.0] m/s | No change |
| 2000-2500 | 85% of max reward | [-1.5, 1.5] m/s | ✓ Expanded |
| ... | ... | ... | ... |
| 4500-5000 | 90% of max reward | [-3.0, 3.0] m/s | Max reached |

**Configuration for this example:**
```python
class commands:
    curriculum = True
    curriculum_threshold = 0.8
    max_curriculum = 3.0
    
    class ranges:
        lin_vel_x = [-0.5, 0.5]  # Starting range
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:75-87]()

---

## Configuration Examples

### Example 1: Aggressive Curriculum
```python
class commands(LeggedRobotCfg.commands):
    curriculum = True
    curriculum_threshold = 0.7  # Lower threshold = faster expansion
    max_curriculum = 2.5        # Cap at ±2.5 m/s
    
    class ranges:
        lin_vel_x = [-0.3, 0.3]  # Start very conservative
        lin_vel_y = [-0.5, 0.5]
        ang_vel_yaw = [-0.5, 0.5]
```

### Example 2: No Curriculum (Fixed Ranges)
```python
class commands(LeggedRobotCfg.commands):
    curriculum = False          # Disable curriculum
    max_curriculum = 1.0
    
    class ranges:
        lin_vel_x = [-1.0, 1.0]  # Fixed range throughout training
        lin_vel_y = [-1.0, 1.0]
        ang_vel_yaw = [-1, 1]
```

### Example 3: Conservative Expansion
```python
class commands(LeggedRobotCfg.commands):
    curriculum = True
    curriculum_threshold = 0.85  # Higher threshold = slower expansion
    max_curriculum = 1.5         # Lower cap
    
    class ranges:
        lin_vel_x = [-0.5, 0.5]
        lin_vel_y = [-1.0, 1.0]
        ang_vel_yaw = [-1, 1]
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:75-87](), [legged_gym/envs/base/legged_robot_config.py:145-156]()

---

## Implementation Limitations

**Current Limitations:**
1. **X-axis only**: Curriculum only expands `lin_vel_x` range, not `lin_vel_y` or `ang_vel_yaw`
2. **Fixed expansion rate**: Hardcoded ±0.5 increment, not configurable
3. **Global ranges**: All environments share the same command ranges (cannot have per-environment curricula)
4. **Single metric**: Only uses `tracking_lin_vel` reward, ignoring angular tracking performance
5. **No regression**: Ranges never shrink if performance degrades

**Potential Extensions:**
- Multi-dimensional expansion (y-axis, yaw)
- Adaptive expansion rates based on performance margin
- Per-environment curriculum for more diverse training
- Regression mechanism for unstable training
- Multiple performance metrics for expansion criteria

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356]()

---

## Relationship to Other Curriculum Systems

Command curriculum operates independently but synergistically with other curriculum mechanisms:

| Curriculum Type | What it Controls | Update Frequency | Scope |
|----------------|------------------|------------------|-------|
| **Command Curriculum** (#7.2) | Velocity command ranges | Every `max_episode_length` steps | Global (all envs) |
| **Terrain Curriculum** (#7.1) | Environment terrain difficulty | Every reset | Per-environment |
| **Behavior Param Curriculum** (#7.3) | Gait period, clearance, height targets (WTW only) | Every `max_episode_length` steps | Global (all envs) |

All three curricula can be enabled simultaneously, creating a multi-faceted learning progression that scaffolds both task difficulty (commands) and environmental complexity (terrain).

**Sources:** [legged_gym/envs/base/legged_robot.py:108-112](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:117-122]()

---

# Page: Behavior Parameter Curriculum

# Behavior Parameter Curriculum

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose

This page documents the **Behavior Parameter Curriculum** system used in the Walk These Ways (WTW) implementation for the GO2 quadruped robot. This curriculum progressively expands the ranges of four locomotion behavior parameters based on training performance, allowing the policy to learn increasingly diverse gaits and locomotion styles.

For information about other curriculum systems, see [Terrain Curriculum](#7.1) and [Command Curriculum](#7.2). For the complete WTW implementation including periodic gait rewards, see [Walk These Ways (go2_wtw)](#4.2.2).

---

## Overview

The Behavior Parameter Curriculum is a performance-based learning progression system that widens the sampling ranges of four key locomotion parameters:

1. **Gait Period** - Duration of one gait cycle
2. **Foot Clearance Target** - Desired foot height during swing phase
3. **Base Height Target** - Desired robot body height above ground
4. **Pitch Target** - Desired body pitch orientation

Unlike terrain and command curricula which are common to all environments, the behavior parameter curriculum is **specific to the WTW method** and implements the progressive gait diversity strategy from the "Walk These Ways" paper.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:1-519]()

---

## Behavior Parameters

### Parameter Definitions

Each behavior parameter has:
- A **minimum bound** - the most conservative value
- A **maximum bound** - the most aggressive value  
- A **current range** - the active sampling range used during training

```mermaid
graph LR
    subgraph "Initial Training"
        I1["gait_period<br/>[0.45, 0.45]"]
        I2["foot_clearance<br/>[0.04, 0.04]"]
        I3["base_height<br/>[0.27, 0.27]"]
        I4["pitch_target<br/>[-0.125, 0.125]"]
    end
    
    subgraph "Progressive Expansion"
        P1["Performance<br/>Evaluation"]
        P2["Widen Ranges<br/>±0.05, ±0.01, ±0.02"]
    end
    
    subgraph "Final Ranges"
        F1["gait_period<br/>[0.3, 0.6]"]
        F2["foot_clearance<br/>[0.04, 0.12]"]
        F3["base_height<br/>[0.2, 0.34]"]
        F4["pitch_target<br/>[-0.3, 0.3]"]
    end
    
    I1 --> P1
    I2 --> P1
    I3 --> P1
    I4 --> P1
    
    P1 --> P2
    
    P2 --> F1
    P2 --> F2
    P2 --> F3
    P2 --> F4
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:362-374]()

### Configuration Structure

The behavior parameter ranges are defined in the `behavior_params_range` configuration class:

| Parameter | Config Field | Min | Max | Initial Range | Unit |
|-----------|-------------|-----|-----|---------------|------|
| Gait Period | `gait_period_range` | 0.3 | 0.6 | [0.45, 0.45] | seconds |
| Foot Clearance | `foot_clearance_target_range` | 0.04 | 0.12 | [0.04, 0.04] | meters |
| Base Height | `base_height_target_range` | 0.2 | 0.34 | [0.27, 0.27] | meters |
| Pitch Target | `pitch_target_range` | -0.3 | 0.3 | [-0.125, 0.125] | radians |

Additionally, a `resampling_time` parameter (default: 5.0 seconds) controls how frequently behavior parameters are resampled during an episode.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]()

---

## Curriculum Update Mechanism

### Update Trigger

The curriculum is updated when environments are reset, but only checks occur every `max_episode_length` steps to avoid excessive updates:

```mermaid
graph TD
    A["Episode Reset<br/>reset_idx()"] --> B{"common_step_counter %<br/>max_episode_length == 0?"}
    B -->|Yes| C["_update_behavior_param_curriculum()"]
    B -->|No| D["Skip curriculum update"]
    
    C --> E["Check quad_periodic_gait<br/>reward performance"]
    C --> F["Check tracking_base_height<br/>reward performance"]
    C --> G["Check tracking_foot_clearance<br/>reward performance"]
    C --> H["Check tracking_orientation<br/>reward performance"]
    
    E --> E1{"Mean reward ><br/>0.8 × scale?"}
    E1 -->|Yes| E2["Expand gait_period_range<br/>±0.05"]
    E1 -->|Yes| E3["Increment num_gaits<br/>max: 4"]
    
    F --> F1{"Mean reward ><br/>0.9 × scale?"}
    F1 -->|Yes| F2["Expand base_height_target_range<br/>±0.02"]
    
    G --> G1{"Mean reward ><br/>0.8 × scale?"}
    G1 -->|Yes| G2["Expand foot_clearance_target_range<br/>±0.01"]
    
    H --> H1{"Mean reward ><br/>0.9 × scale?"}
    H1 -->|Yes| H2["Expand pitch_target_range<br/>±0.05"]
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:113-122](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-248]()

### Performance Thresholds

Each parameter has a specific reward threshold that must be exceeded for expansion:

| Parameter | Reward Component | Threshold Calculation | Expansion Step |
|-----------|-----------------|----------------------|----------------|
| Gait Period | `quad_periodic_gait` | `mean > 0.8 × reward_scale` | ±0.05 seconds |
| Base Height | `tracking_base_height` | `mean > 0.9 × reward_scale` | ±0.02 meters |
| Foot Clearance | `tracking_foot_clearance` | `mean > 0.8 × reward_scale` | ±0.01 meters |
| Pitch | `tracking_orientation` | `mean > 0.9 × reward_scale` | ±0.05 radians |

The reward scales are: `quad_periodic_gait: 1.5`, `tracking_base_height: 0.6`, `tracking_foot_clearance: 0.9`, `tracking_orientation: 0.6`.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:224-247](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:34-54]()

### Gait Type Progression

A unique feature of the behavior curriculum is the progressive introduction of gait types. The system starts with only 1 gait type (trot) and expands to support all 4 types:

1. **Trot** - Diagonal legs move together (θ: FL=0.0, FR=0.5, RL=0.5, RR=0.0)
2. **Pronk** - All legs move together (θ: 0.0, 0.0, 0.0, 0.0)
3. **Pace** - Lateral legs move together (θ: 0.0, 0.5, 0.0, 0.5)
4. **Bound** - Front/rear pairs move together (θ: 0.0, 0.0, 0.5, 0.5)

The `num_gaits` variable tracks the current number of available gait types and increments when the periodic gait reward threshold is met.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:225-230](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:56-66]()

---

## Parameter Resampling

### Resampling Schedule

Behavior parameters are resampled at two distinct times:

```mermaid
graph TD
    subgraph "Full Resample"
        A1["Episode Reset"] --> A2["reset_idx()"]
        A2 --> A3["_resample_behavior_params()"]
        A3 --> A4["Sample all 4 parameters<br/>+ select gait type"]
    end
    
    subgraph "Periodic Resample"
        B1["Every 5 seconds<br/>during episode"] --> B2["_post_physics_step_callback()"]
        B2 --> B3{"episode_length_buf %<br/>resampling_time == 0?"}
        B3 -->|Yes| B4["_resample_behavior_params()"]
        B4 --> B5["Sample new values<br/>within current ranges"]
    end
```

This dual resampling strategy ensures:
- **Episode reset**: Fresh start with new behavior parameters
- **Mid-episode**: Policy learns to adapt to changing behavior targets during execution

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:258-263](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218]()

### Sampling Implementation

The `_resample_behavior_params()` method performs uniform random sampling within current ranges:

```mermaid
graph LR
    subgraph "Sampling Process"
        S1["env_ids to<br/>resample"] --> S2["torch_rand_float()<br/>gait_period_range"]
        S1 --> S3["torch_rand_float()<br/>base_height_target_range"]
        S1 --> S4["torch_rand_float()<br/>foot_clearance_target_range"]
        S1 --> S5["torch_rand_float()<br/>pitch_target_range"]
        S1 --> S6["torch.randint()<br/>select gait type<br/>0 to num_gaits-1"]
    end
    
    subgraph "Special Handling"
        S6 --> H1{"Pronk or<br/>Bound gait?"}
        H1 -->|Yes| H2["foot_clearance_target =<br/>min value only"]
        H1 -->|No| H3["Use sampled<br/>clearance"]
    end
```

**Special Case**: Pronk and bound gaits cannot support high foot clearance targets, so environments assigned these gaits have their `foot_clearance_target` forced to the minimum value.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218]()

---

## Implementation Details

### Code Entry Points

The behavior parameter curriculum integrates with the environment at three key locations:

| Function | File Location | Purpose |
|----------|---------------|---------|
| `_parse_cfg()` | [go2_wtw.py:354-376]() | Initialize curriculum state from config |
| `reset_idx()` | [go2_wtw.py:113-178]() | Trigger curriculum updates on reset |
| `_update_behavior_param_curriculum()` | [go2_wtw.py:220-248]() | Perform range expansion based on performance |
| `_resample_behavior_params()` | [go2_wtw.py:180-218]() | Sample new parameter values |
| `_post_physics_step_callback()` | [go2_wtw.py:258-263]() | Trigger mid-episode resampling |

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:1-519]()

### Initialization Logic

The curriculum initializes conservatively, starting from the midpoint between min and max for most parameters:

```mermaid
graph TD
    A["_parse_cfg()"] --> B["Read config ranges"]
    
    B --> C["gait_period_range =<br/>[(min+max)/2, (min+max)/2]<br/>= [0.45, 0.45]"]
    
    B --> D["base_height_target_range =<br/>[(min+max)/2, (min+max)/2]<br/>= [0.27, 0.27]"]
    
    B --> E["pitch_target_range =<br/>[(min+max)/2, (min+max)/2]<br/>= [0.0, 0.0]"]
    
    B --> F["foot_clearance_target_range =<br/>[min, min]<br/>= [0.04, 0.04]"]
    
    B --> G["num_gaits = 1<br/>num_gait_max = 4"]
```

Note that `foot_clearance_target_range` starts at the minimum rather than the midpoint, making the initial policy more conservative.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:362-376]()

### Buffer Storage

The behavior parameters are stored in per-environment tensors:

```python
# Shape: (num_envs, 1)
self.gait_period = torch.zeros(self.num_envs, 1, dtype=torch.float, device=self.device)
self.base_height_target = torch.zeros(self.num_envs, 1, dtype=torch.float, device=self.device)
self.foot_clearance_target = torch.zeros(self.num_envs, 1, dtype=torch.float, device=self.device)
self.pitch_target = torch.zeros(self.num_envs, 1, dtype=torch.float, device=self.device)

# Shape: (num_envs, 4) - one theta offset per leg
self.theta = torch.zeros(self.num_envs, 4, dtype=torch.float, device=self.device)
```

These tensors are included in the observation for the policy network, allowing it to condition its actions on the current behavior parameters.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:322-352]()

---

## Observation Integration

### Policy Input

The current behavior parameters are directly observable by the policy:

```mermaid
graph LR
    subgraph "Observation Components"
        O1["commands (3)"] --> OBS["obs_buf<br/>(61 dims)"]
        O2["projected_gravity (3)"] --> OBS
        O3["base_ang_vel (3)"] --> OBS
        O4["dof_pos (12)"] --> OBS
        O5["dof_vel (12)"] --> OBS
        O6["actions (12)"] --> OBS
        O7["clock_input (8)"] --> OBS
        O8["gait_period (1)"] --> OBS
        O9["base_height_target (1)"] --> OBS
        O10["foot_clearance_target (1)"] --> OBS
        O11["pitch_target (1)"] --> OBS
        O12["theta (4)"] --> OBS
    end
```

This allows the policy to learn a **conditional locomotion controller** that adapts its behavior based on the desired gait period, base height, foot clearance, and pitch.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-70]()

### Logging and Monitoring

The current curriculum state is logged to TensorBoard/Wandb for monitoring:

```python
self.extras["episode"]["gait_period_max"] = self.gait_period_range[1]
self.extras["episode"]["base_height_target_max"] = self.base_height_target_range[1]
self.extras["episode"]["foot_clearance_target_max"] = self.foot_clearance_target_range[1]
self.extras["episode"]["pitch_target_max"] = self.pitch_target_range[1]
self.extras["episode"]["num_gaits"] = self.num_gaits
```

These metrics allow tracking the curriculum progression over training iterations.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:161-165]()

---

## Configuration Reference

### Complete Configuration Example

```python
class rewards(LeggedRobotCfg.rewards):
    class behavior_params_range:
        resampling_time = 5.0  # Resample every 5 seconds
        gait_period_range = [0.3, 0.6]
        foot_clearance_target_range = [0.04, 0.12]
        base_height_target_range = [0.2, 0.34]
        pitch_target_range = [-0.3, 0.3]
    
    class periodic_reward_framework:
        gait_function_type = "step"  # or "smooth"
        kappa = 20
        b_swing = 0.5
        # Gait type definitions (theta offsets)
        theta_fl_list = [0.0, 0.0, 0.5, 0.0]  # trot, pronk, pace, bound
        theta_fr_list = [0.5, 0.0, 0.0, 0.0]
        theta_rl_list = [0.5, 0.0, 0.5, 0.5]
        theta_rr_list = [0.0, 0.0, 0.0, 0.5]
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:56-73]()

### Reward Scale Configuration

The curriculum progression depends on achieving sufficient performance in these reward components:

```python
class scales(LeggedRobotCfg.rewards.scales):
    quad_periodic_gait = 1.5        # Gait timing reward
    tracking_base_height = 0.6      # Base height tracking
    tracking_foot_clearance = 0.9   # Foot clearance tracking
    tracking_orientation = 0.6      # Pitch/roll tracking
```

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:34-54]()

---

## Curriculum Progression Timeline

The typical progression of the behavior parameter curriculum follows this pattern:

```mermaid
graph TB
    subgraph "Early Training (0-1000 iters)"
        E1["num_gaits: 1 (trot only)"]
        E2["gait_period: [0.45, 0.45]"]
        E3["foot_clearance: [0.04, 0.04]"]
        E4["base_height: [0.27, 0.27]"]
    end
    
    subgraph "Mid Training (1000-2500 iters)"
        M1["num_gaits: 2-3"]
        M2["gait_period: [0.35, 0.55]"]
        M3["foot_clearance: [0.04, 0.08]"]
        M4["base_height: [0.23, 0.31]"]
    end
    
    subgraph "Late Training (2500-5000 iters)"
        L1["num_gaits: 4 (all gaits)"]
        L2["gait_period: [0.30, 0.60]"]
        L3["foot_clearance: [0.04, 0.12]"]
        L4["base_height: [0.20, 0.34]"]
    end
    
    E1 --> M1
    E2 --> M2
    E3 --> M3
    E4 --> M4
    
    M1 --> L1
    M2 --> L2
    M3 --> L3
    M4 --> L4
```

This progressive expansion allows the policy to master simpler behaviors before being challenged with more diverse locomotion patterns.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-248]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/base/legged_robot_ee.py](legged_gym/envs/base/legged_robot_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee.py](legged_gym/envs/go2/go2_ee/go2_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee_config.py](legged_gym/envs/go2/go2_ee/go2_ee_config.py)
- [legged_gym/envs/tron1_pf/tron1_pf_config.py](legged_gym/envs/tron1_pf/tron1_pf_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf_config.py](legged_gym/envs/tron1_sf/tron1_sf_config.py)

</details>



This page is the top-level reference for `LeggedRobotCfg` and `LeggedRobotCfgPPO` — the two base configuration classes that all environments and training setups in LeggedGym-Ex inherit from. It describes every parameter group, its default values, what it controls at runtime, and typical usage ranges.

For how these configs are passed through the system at startup, see [Architecture (2)](#2) and [Training and Inference (6)](#6). Per-environment overrides are documented in [Environments (4)](#4). The sub-pages [Environment Configuration (7.1)](#7.1) and [PPO Configuration (7.2)](#7.2) provide additional context on each class.

---

## Config Class Hierarchy

Both base classes extend `BaseConfig`. Concrete environment configs subclass them and override only the nested groups they need.

**Config Inheritance Chain**

```mermaid
graph TD
    BaseConfig["BaseConfig"]
    LeggedRobotCfg["LeggedRobotCfg\n(legged_robot_config.py)"]
    LeggedRobotCfgPPO["LeggedRobotCfgPPO\n(legged_robot_config.py)"]
    GO2Cfg["GO2Cfg\n(go2_config.py)"]
    GO2CfgPPO["GO2CfgPPO\n(go2_config.py)"]
    LeggedRobotTSCfg["LeggedRobotTSCfg\n(legged_robot_ts_config.py)"]
    LeggedRobotTSCfgPPO["LeggedRobotTSCfgPPO\n(legged_robot_ts_config.py)"]
    Go2TSCfg["Go2TSCfg\n(go2_ts_config.py)"]
    Go2TSCfgPPO["Go2TSCfgPPO\n(go2_ts_config.py)"]

    BaseConfig --> LeggedRobotCfg
    BaseConfig --> LeggedRobotCfgPPO
    LeggedRobotCfg --> GO2Cfg
    LeggedRobotCfgPPO --> GO2CfgPPO
    LeggedRobotCfg --> LeggedRobotTSCfg
    LeggedRobotCfgPPO --> LeggedRobotTSCfgPPO
    LeggedRobotTSCfg --> Go2TSCfg
    LeggedRobotTSCfgPPO --> Go2TSCfgPPO
```

Sources: [legged_gym/envs/base/legged_robot_config.py:1-3](), [legged_gym/envs/go2/go2_config.py:1-5](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-5]()

---

## LeggedRobotCfg

Defined in [legged_gym/envs/base/legged_robot_config.py:3-272]().

**Nested Class Map of LeggedRobotCfg**

```mermaid
graph TD
    LRC["LeggedRobotCfg"]

    env_node["env"]
    terrain_node["terrain"]
    init_state_node["init_state"]
    control_node["control"]
    asset_node["asset"]
    rewards_node["rewards"]
    scales_node["rewards.scales"]
    commands_node["commands"]
    ranges_node["commands.ranges"]
    dr_node["domain_rand"]
    norm_node["normalization"]
    obs_scales_node["normalization.obs_scales"]
    noise_node["noise"]
    noise_scales_node["noise.noise_scales"]
    constraints_node["constraints"]
    limits_node["constraints.limits"]
    viewer_node["viewer"]
    sensor_node["sensor"]
    depth_cam_node["sensor.depth_camera_config"]
    sim_node["sim"]
    physx_node["sim.physx"]

    LRC --> env_node
    LRC --> terrain_node
    LRC --> init_state_node
    LRC --> control_node
    LRC --> asset_node
    LRC --> rewards_node
    rewards_node --> scales_node
    LRC --> commands_node
    commands_node --> ranges_node
    LRC --> dr_node
    LRC --> norm_node
    norm_node --> obs_scales_node
    LRC --> noise_node
    noise_node --> noise_scales_node
    LRC --> constraints_node
    constraints_node --> limits_node
    LRC --> viewer_node
    LRC --> sensor_node
    sensor_node --> depth_cam_node
    LRC --> sim_node
    sim_node --> physx_node
```

Sources: [legged_gym/envs/base/legged_robot_config.py:3-272]()

---

### env

[legged_gym/envs/base/legged_robot_config.py:4-17]()

Controls the parallel simulation setup and per-episode behavior.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `num_envs` | int | `4096` | Number of parallel environments |
| `num_observations` | int | `48` | Size of the actor observation vector |
| `num_privileged_obs` | int\|None | `None` | Size of the privileged (critic) observation vector. `None` disables asymmetric training |
| `num_actions` | int | `12` | Size of the action vector |
| `send_timeouts` | bool | `True` | Include `extras["time_outs"]` timeout mask in the step output |
| `episode_length_s` | float | `20` | Maximum episode duration [s] |
| `env_spacing` | float | `1.0` | XY spacing between environments on a flat plane [m] |
| `fail_to_terminal_time_s` | float | `0.1` | Seconds a robot may stay in a failure state before the episode resets |
| `debug` | bool | `False` | Enable debug drawings in the simulator |
| `debug_draw_height_points_around_base` | bool | `False` | Draw height sampling grid around the base |
| `debug_draw_height_points_around_feet` | bool | `False` | Draw 9-point height sampling grid around each foot |
| `debug_draw_terrain_height_points` | bool | `False` | Draw all terrain height measurement points |

`fail_to_terminal_time_s` is divided by `self.dt` in `_parse_cfg` and stored as a step count. A robot must accumulate that many consecutive failure steps before the episode ends. See [legged_gym/envs/base/legged_robot.py:87-92]().

Sources: [legged_gym/envs/base/legged_robot_config.py:4-17](), [legged_gym/envs/base/legged_robot.py:87-92]()

---

### terrain

[legged_gym/envs/base/legged_robot_config.py:19-56]()

Selects and configures the terrain backend and height-sampling grid. For terrain generation internals see [Terrain Generation (8.1)](#8.1).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `mesh_type` | str | `'plane'` | `'plane'`, `'heightfield'`, or `'trimesh'` |
| `plane_length` | float | `200.0` | Side length of the flat plane [m] |
| `horizontal_scale` | float | `0.1` | Grid resolution of the heightfield [m/sample] |
| `vertical_scale` | float | `0.005` | Height resolution of the heightfield [m/quantization unit] |
| `border_size` | float | `5` | Width of the border surrounding the terrain [m] |
| `border_height` | float | `1.0` | Height of the terrain border [m] |
| `curriculum` | bool | `False` | Enable game-inspired difficulty curriculum. Requires `heightfield` or `trimesh` |
| `static_friction` | float | `1.0` | Static friction coefficient of the ground surface |
| `dynamic_friction` | float | `1.0` | Dynamic friction coefficient of the ground surface |
| `restitution` | float | `0.0` | Coefficient of restitution (bounciness) |
| `obtain_terrain_info_around_feet` | bool | `False` | Sample terrain heights around each foot |
| `measure_heights` | bool | `False` | Append terrain height measurements to the observation |
| `measured_points_x` | list | 17 values, −0.8 to 0.8 | X offsets of height-sampling grid relative to base [m] |
| `measured_points_y` | list | 11 values, −0.5 to 0.5 | Y offsets of height-sampling grid relative to base [m] |
| `selected` | bool | `False` | Force a single terrain type instead of proportional mix |
| `terrain_kwargs` | dict\|None | `None` | Arguments forwarded to the selected terrain generator |
| `max_init_terrain_level` | int | `1` | Maximum starting difficulty level for curriculum |
| `terrain_length` | float | `6.0` | Sub-terrain length [m] (X direction) |
| `terrain_width` | float | `6.0` | Sub-terrain width [m] (Y direction) |
| `platform_size` | float | `3.0` | Flat platform at the center of each sub-terrain [m] |
| `num_rows` | int | `4` | Number of terrain difficulty rows |
| `num_cols` | int | `4` | Number of terrain type columns |
| `num_subterrains` | int | `num_rows × num_cols` | Total sub-terrain tile count |
| `terrain_proportions` | list | `[0.1, 0.1, 0.35, 0.25, 0.2]` | Fraction of smooth slope, rough slope, stairs up, stairs down, discrete obstacles |
| `slope_treshold` | float | `0.75` | Slopes steeper than this are replaced by vertical walls (trimesh only) |

When `curriculum=True`, environments that travel far enough advance to harder rows; those that fail to reach half the commanded distance regress. This is implemented in `_update_terrain_curriculum` [legged_gym/envs/base/legged_robot.py:254-272]().

Sources: [legged_gym/envs/base/legged_robot_config.py:19-56](), [legged_gym/envs/base/legged_robot.py:106-111](), [legged_gym/envs/base/legged_robot.py:254-272]()

---

### init_state

[legged_gym/envs/base/legged_robot_config.py:57-70]()

Defines the robot's initial pose, velocity, and per-joint resting angles.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pos` | list\[3\] | `[0.0, 0.0, 1.0]` | Initial position [x, y, z] in world frame [m] |
| `rot` | list\[4\] | `[0.0, 0.0, 0.0, 1.0]` | Initial orientation quaternion [x, y, z, w] |
| `lin_vel` | list\[3\] | `[0.0, 0.0, 0.0]` | Initial linear velocity [m/s] |
| `ang_vel` | list\[3\] | `[0.0, 0.0, 0.0]` | Initial angular velocity [rad/s] |
| `roll_random_scale` | float | `0.0` | Random roll perturbation scale at reset [rad] |
| `pitch_random_scale` | float | `0.0` | Random pitch perturbation scale at reset [rad] |
| `yaw_random_scale` | float | `0.0` | Random yaw perturbation scale at reset [rad] |
| `default_joint_angles` | dict | `{"joint_a": 0., "joint_b": 0.}` | Per-joint resting angle targets [rad]; used when `action == 0` |

The quaternion convention is `[x, y, z, w]` (Isaac Gym format). Backends that require a different convention (e.g., Genesis uses `wxyz`) convert internally.

Sources: [legged_gym/envs/base/legged_robot_config.py:57-70]()

---

### control

[legged_gym/envs/base/legged_robot_config.py:72-81]()

Defines how raw policy action values are converted to joint torques.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `control_type` | str | `'P'` | `'P'` = position PD, `'V'` = velocity, `'T'` = direct torque |
| `stiffness` | dict | `{'joint_a': 10.0, 'joint_b': 15.0}` | Per-joint proportional gain Kp [N·m/rad] |
| `damping` | dict | `{'joint_a': 1.0, 'joint_b': 1.5}` | Per-joint derivative gain Kd [N·m·s/rad] |
| `action_scale` | float | `0.5` | Multiplier on policy output before adding to default joint angle |
| `decimation` | int | `4` | Physics steps per policy step |

**Target angle formula**: `target = action_scale × action + default_joint_angle`

The effective control timestep used throughout the environment is `self.dt = cfg.sim.dt × cfg.control.decimation` [legged_gym/envs/base/legged_robot.py:437](). The `control.dt = 0.02` field in the config class is informational only and is not read by any runtime code.

Sources: [legged_gym/envs/base/legged_robot_config.py:72-81](), [legged_gym/envs/base/legged_robot.py:437]()

---

### asset

[legged_gym/envs/base/legged_robot_config.py:83-113]()

Configures the URDF asset path, joint ordering, contact filtering, and simulator-specific physics properties.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `name` | str\|None | `None` | Human-readable robot name |
| `file` | str | `""` | URDF file path relative to `LEGGED_GYM_ROOT_DIR` |
| `foot_name` | str | `""` | Substring identifying foot links in the URDF |
| `penalize_contacts_on` | list | `[]` | Link name substrings whose contacts trigger `_reward_collision` |
| `terminate_after_contacts_on` | list | `[]` | Link name substrings whose contacts terminate the episode |
| `fix_base_link` | bool | `False` | Fix root link to the world (useful for arm robots) |
| `obtain_link_contact_states` | bool | `False` | Track per-link binary contact states (used by privilege observations) |
| `contact_state_link_names` | list | `["thigh", "calf", "foot"]` | Substrings of links to monitor for contact states |
| `base_link_name` | str | `""` | Full name of the base/root link |
| `self_collisions` | int | `0` | `0` = enable self-collision, `1` = disable (bitwise filter) |
| `dof_names` | list | `["joint_a", "joint_b"]` | Ordered joint names; defines the action/observation DOF sequence |
| `links_to_keep` | list | `[]` | Links exempted from fixed-joint merging (Genesis only) |
| `dof_vel_limits` | list | `[]` | Per-joint velocity limits [rad/s] (Genesis only) |
| `disable_gravity` | bool | `False` | Disable gravity on the robot (IsaacGym/IsaacLab only) |
| `collapse_fixed_joints` | bool | `True` | Merge bodies connected by fixed joints (IsaacGym/IsaacLab) |
| `default_dof_drive_mode` | int | `3` | Isaac Gym drive mode: `0`=none, `1`=pos, `2`=vel, `3`=effort |
| `replace_cylinder_with_capsule` | bool | `False` | Replace cylinder collision shapes with capsules |
| `flip_visual_attachments` | bool | `False` | Flip OBJ meshes from y-up to z-up |
| `density` | float | `0.001` | Default link density |
| `angular_damping` | float | `0.0` | Joint angular damping |
| `linear_damping` | float | `0.0` | Joint linear damping |
| `max_angular_velocity` | float | `1000.0` | Maximum angular velocity [rad/s] |
| `max_linear_velocity` | float | `1000.0` | Maximum linear velocity [m/s] |
| `armature` | float | `0.0` | Joint armature inertia |
| `thickness` | float | `0.01` | Contact shape thickness [m] |

`dof_names` determines the index ordering used throughout the environment buffers (`dof_pos`, `dof_vel`, `actions`). It must match the order you want to expose to the policy.

Sources: [legged_gym/envs/base/legged_robot_config.py:83-113]()

---

### rewards

[legged_gym/envs/base/legged_robot_config.py:114-143]()

Controls reward shaping behavior and numerical parameters used by individual reward functions.

#### rewards.scales

[legged_gym/envs/base/legged_robot_config.py:115-131]()

Each key in `rewards.scales` maps to a method `_reward_<key>` in `LeggedRobot`. A value of `0` disables that function entirely. Non-zero scales are **multiplied by `dt`** during `_prepare_reward_function`, making them effectively "per second" quantities.

The base class only includes a subset of available reward functions. Any `_reward_<name>` method can be activated in a subclass by setting its key to a non-zero value.

| Key | Base Default | Function | Typical Sign |
|---|---|---|---|
| `termination` | `0.0` | `_reward_termination` | negative |
| `tracking_lin_vel` | `0` | `_reward_tracking_lin_vel` | positive |
| `tracking_ang_vel` | `0` | `_reward_tracking_ang_vel` | positive |
| `lin_vel_z` | `0` | `_reward_lin_vel_z` | negative |
| `ang_vel_xy` | `0` | `_reward_ang_vel_xy` | negative |
| `orientation` | `0.0` | `_reward_orientation` | negative |
| `torques` | `0` | `_reward_torques` | negative |
| `dof_vel` | `0.0` | `_reward_dof_vel` | negative |
| `dof_acc` | `0` | `_reward_dof_acc` | negative |
| `base_height` | `0.0` | `_reward_base_height` | negative |
| `feet_air_time` | `0` | `_reward_feet_air_time` | positive |
| `collision` | `0` | `_reward_collision` | negative |
| `action_rate` | `0` | `_reward_action_rate` | negative |
| `dof_pos_stand_still` | `0.0` | `_reward_dof_pos_stand_still` | negative |

Additional reward functions defined in `LeggedRobot` that are not in the base `scales` but can be enabled in subclasses:

| Key | Function | Description |
|---|---|---|
| `dof_power` | `_reward_dof_power` | Penalize total power consumption |
| `action_smoothness` | `_reward_action_smoothness` | Second-order action smoothness |
| `dof_pos_limits` | `_reward_dof_pos_limits` | Penalize DOF positions near limits |
| `torque_limits` | `_reward_torque_limits` | Penalize torques near limits |
| `dof_vel_stand_still` | `_reward_dof_vel_stand_still` | Penalize motion at zero command |
| `feet_contact_stand_still` | `_reward_feet_contact_stand_still` | Reward all feet contact at zero command |
| `dof_close_to_default` | `_reward_dof_close_to_default` | Penalize deviation from default pose |
| `foot_clearance` | `_reward_foot_clearance` | Reward foot swing height tracking |
| `foot_landing_vel` | `_reward_foot_landing_vel` | Penalize high downward velocity before landing |
| `keep_balance` | `_reward_keep_balance` | Constant positive reward for staying upright |
| `foot_acc` | `_reward_foot_acc` | Penalize foot acceleration |

#### rewards — other parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `only_positive_rewards` | bool | `True` | Clip total reward to `≥ 0` each step |
| `tracking_sigma` | float | `0.25` | Bandwidth of tracking rewards: `exp(−error² / sigma)` |
| `soft_dof_pos_limit` | float | `1.0` | Fraction of URDF position limits above which positions are penalized |
| `soft_dof_vel_limit` | float | `1.0` | Fraction of URDF velocity limits above which velocities are penalized |
| `soft_torque_limit` | float | `1.0` | Fraction of torque limits above which torques are penalized |
| `base_height_target` | float | `1.0` | Target base height above terrain for `_reward_base_height` [m] |
| `foot_clearance_target` | float | `0.04` | Desired foot clearance above ground during swing [m] |
| `foot_height_offset` | float | `0.0` | Height of foot coordinate origin above the ground contact point [m] |
| `foot_clearance_tracking_sigma` | float | `0.01` | Bandwidth for foot clearance reward |
| `max_projected_gravity` | float | `−0.1` | Maximum projected gravity in Z before termination trigger |

Sources: [legged_gym/envs/base/legged_robot_config.py:114-143](), [legged_gym/envs/base/legged_robot.py:150-168](), [legged_gym/envs/base/legged_robot.py:411-434](), [legged_gym/envs/base/legged_robot.py:458-608]()

---

### commands

[legged_gym/envs/base/legged_robot_config.py:144-155]()

Controls velocity command sampling, resampling timing, and the optional command curriculum.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `curriculum` | bool | `False` | Enable command range curriculum |
| `max_curriculum` | float | `1.0` | Maximum command magnitude when curriculum is active [m/s or rad/s] |
| `num_commands` | int | `4` | Number of command dimensions: `lin_vel_x`, `lin_vel_y`, `ang_vel_yaw`, `heading` |
| `resampling_time` | float | `10.0` | Time between random command resamples [s] |
| `heading_command` | bool | `True` | Derive yaw rate command from heading error instead of sampling it directly |
| `curriculum_threshold` | float | `0.8` | Minimum tracking reward fraction to widen the command range |

#### commands.ranges

| Parameter | Type | Default | Description |
|---|---|---|---|
| `lin_vel_x` | list\[2\] | `[-1.0, 1.0]` | Forward/backward velocity sampling range [m/s] |
| `lin_vel_y` | list\[2\] | `[-1.0, 1.0]` | Lateral velocity sampling range [m/s] |
| `ang_vel_yaw` | list\[2\] | `[-1, 1]` | Yaw rate sampling range [rad/s] (active when `heading_command=False`) |
| `heading` | list\[2\] | `[-3.14, 3.14]` | Target heading sampling range [rad] (active when `heading_command=True`) |

Commands with a combined XY + yaw norm below `0.2` are zeroed out (dead-zone filter in `_resample_commands` [legged_gym/envs/base/legged_robot.py:332-334]()). The curriculum widens `lin_vel_x` by ±0.5 per step up to `max_curriculum`.

Sources: [legged_gym/envs/base/legged_robot_config.py:144-155](), [legged_gym/envs/base/legged_robot.py:317-348]()

---

### domain_rand

[legged_gym/envs/base/legged_robot_config.py:157-188]()

Enables and configures domain randomization to improve sim-to-real transfer.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `randomize_friction` | bool | `True` | Randomize surface friction coefficient per env |
| `friction_range` | list\[2\] | `[0.5, 1.25]` | Uniform sampling range for friction |
| `randomize_base_mass` | bool | `True` | Randomize added mass on the base link |
| `added_mass_range` | list\[2\] | `[-1., 1.]` | Added mass range [kg] |
| `push_robots` | bool | `True` | Periodically apply velocity perturbations to the base |
| `push_interval_s` | float | `15` | Time between push events [s] |
| `max_push_vel_xy` | float | `1.0` | Maximum XY push velocity [m/s] |
| `randomize_com_displacement` | bool | `True` | Randomize center-of-mass position offset |
| `com_pos_x_range` | list\[2\] | `[-0.01, 0.01]` | COM X displacement range [m] |
| `com_pos_y_range` | list\[2\] | `[-0.01, 0.01]` | COM Y displacement range [m] |
| `com_pos_z_range` | list\[2\] | `[-0.01, 0.01]` | COM Z displacement range [m] |
| `randomize_ctrl_delay` | bool | `False` | Apply random action delay to simulate control latency |
| `ctrl_delay_step_range` | list\[2\] | `[0, 1]` | Delay range in simulation steps |
| `randomize_pd_gain` | bool | `False` | Randomize PD gains by a multiplicative scale factor |
| `kp_range` | list\[2\] | `[0.8, 1.2]` | Proportional gain scale range |
| `kd_range` | list\[2\] | `[0.8, 1.2]` | Derivative gain scale range |
| `randomize_joint_armature` | bool | `False` | Randomize joint armature inertia |
| `joint_armature_range` | list\[2\] | `[0.0, 0.05]` | Armature range [N·m·s²/rad] |
| `randomize_joint_friction` | bool | `False` | Randomize joint friction |
| `joint_friction_range` | list\[2\] | `[0.0, 0.1]` | Joint friction range |
| `randomize_joint_damping` | bool | `False` | Randomize joint damping |
| `joint_damping_range` | list\[2\] | `[0.0, 1.0]` | Joint damping range |

> **Genesis note**: `randomize_joint_armature`, `randomize_joint_friction`, and `randomize_joint_damping` require batching per-DOF data in Genesis, which significantly slows simulation. These are best used only with IsaacGym or IsaacLab backends.

`push_interval_s` is converted to steps via `push_interval = ceil(push_interval_s / dt)` in `_parse_cfg` [legged_gym/envs/base/legged_robot.py:455]().

Sources: [legged_gym/envs/base/legged_robot_config.py:157-188](), [legged_gym/envs/base/legged_robot.py:448-455]()

---

### normalization

[legged_gym/envs/base/legged_robot_config.py:190-198]()

Controls how observations and actions are scaled before being fed to the network.

#### normalization.obs_scales

Multipliers applied to each observation group when assembling `obs_buf`. They are read into `self.obs_scales` in `_parse_cfg` [legged_gym/envs/base/legged_robot.py:440]().

| Scale | Default | Applied to |
|---|---|---|
| `lin_vel` | `1.0` | Base linear velocity [m/s] |
| `ang_vel` | `0.25` | Base angular velocity [rad/s] |
| `dof_pos` | `1.0` | DOF position error from default [rad] |
| `dof_vel` | `0.05` | DOF velocity [rad/s] |
| `height_measurements` | `5.0` | Terrain height samples [m] |

#### Other normalization parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `clip_observations` | float | `100.0` | Clip `obs_buf` to `[−clip, +clip]` after assembly |
| `clip_actions` | float | `100.0` | Clip incoming policy actions to `[−clip, +clip]` before application |

Sources: [legged_gym/envs/base/legged_robot_config.py:190-198](), [legged_gym/envs/base/legged_robot.py:48-49](), [legged_gym/envs/base/legged_robot.py:233-235]()

---

### noise

[legged_gym/envs/base/legged_robot_config.py:200-209]()

Controls additive noise injected into the observation vector during training, simulating sensor imperfection.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `add_noise` | bool | `True` | Enable noise injection |
| `noise_level` | float | `1.0` | Global multiplier applied to all noise magnitudes |

#### noise.noise_scales

Per-observation-group noise magnitudes. The final noise on each element is:

`noise = uniform(−1, 1) × noise_scale × noise_level × obs_scale`

| Scale | Default | Observation group |
|---|---|---|
| `dof_pos` | `0.01` | DOF positions |
| `dof_vel` | `0.5` | DOF velocities |
| `lin_vel` | `0.1` | Base linear velocity |
| `ang_vel` | `0.2` | Base angular velocity |
| `gravity` | `0.05` | Projected gravity vector |
| `height_measurements` | `0.1` | Terrain height samples |

The per-observation noise vector is built once in `_get_noise_scale_vec` [legged_gym/envs/base/legged_robot.py:350-377]() and stored in `self.noise_scale_vec`.

Sources: [legged_gym/envs/base/legged_robot_config.py:200-209](), [legged_gym/envs/base/legged_robot.py:350-377]()

---

### constraints

[legged_gym/envs/base/legged_robot_config.py:211-214]()

Used by the CaT (Constraints as Terminations) algorithm family. The base class provides an empty nested `constraints.limits` class. Concrete CaT configs populate it with named threshold values. See [Go2CaT (4.2.6)](#4.2.6) for a concrete usage example.

---

### viewer

[legged_gym/envs/base/legged_robot_config.py:216-222]()

Camera position when running with a graphical viewer.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ref_env` | int | `0` | Index of the environment the camera tracks |
| `pos` | list\[3\] | `[4.0, 4.0, 2.0]` | Camera offset from tracked robot [m] |
| `lookat` | list\[3\] | `[0., 0., 0.]` | Camera look-at offset from tracked robot [m] |
| `rendered_envs_idx` | list | `[0, 1, 2, 3, 4]` | Environment indices to render (Genesis only) |

`pos` and `lookat` are added to `simulator.base_pos[0]` each step inside `_pre_sim_step` [legged_gym/envs/base/legged_robot.py:248-250]().

Sources: [legged_gym/envs/base/legged_robot_config.py:216-222](), [legged_gym/envs/base/legged_robot.py:246-250]()

---

### sensor

[legged_gym/envs/base/legged_robot_config.py:223-244]()

Configures the optional depth camera system. For implementation details see [Depth Camera System (8.2)](#8.2).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `add_depth` | bool | `False` | Enable depth image capture each step |
| `use_warp` | bool | `False` | Use Warp ray-tracing backend instead of native simulator rendering |

#### sensor.depth_camera_config

| Parameter | Type | Default | Description |
|---|---|---|---|
| `num_sensors` | int | `1` | Number of depth cameras per robot |
| `num_history` | int | `1` | Number of consecutive frames stacked in the observation |
| `near_clip` | float | `0.1` | Minimum render distance [m] |
| `far_clip` | float | `10.0` | Maximum render distance [m] |
| `near_plane` | float | `0.1` | Near plane distance [m] |
| `far_plane` | float | `10.0` | Far plane distance [m] |
| `resolution` | tuple | `(80, 60)` | Image resolution `(width, height)` [px] |
| `horizontal_fov_deg` | float | `75` | Horizontal field of view [degrees] |
| `pos` | tuple | `(0.3, 0.0, 0.1)` | Camera mount position relative to base link [m] |
| `euler` | tuple | `(0.0, 0.0, 0.0)` | Camera mount orientation [roll, pitch, yaw] [rad] |
| `decimation` | int | `5` | Policy steps between depth image updates |
| `calculate_depth` | bool | `True` | Output depth values (Warp only) |
| `segmentation_camera` | bool | `False` | Enable segmentation mask output (Warp only) |
| `return_pointcloud` | bool | `False` | Return 3D point cloud (Warp only) |
| `pointcloud_in_world_frame` | bool | `False` | Express point cloud in world frame (Warp only) |

Sources: [legged_gym/envs/base/legged_robot_config.py:223-244]()

---

### sim

[legged_gym/envs/base/legged_robot_config.py:246-272]()

Low-level physics engine parameters.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dt` | float | `0.005` | Physics timestep [s] (200 Hz) |
| `substeps` | int | `1` | Sub-steps per simulation step |
| `max_collision_pairs` | int | `100` | Maximum collision pairs tracked (Genesis only) |
| `IK_max_targets` | int | `2` | Maximum IK targets (Genesis only) |
| `gravity` | list\[3\] | `[0., 0., −9.81]` | Gravity vector [m/s²] (IsaacGym only) |
| `up_axis` | int | `1` | `0`=Y-up, `1`=Z-up (IsaacGym only) |
| `use_gpu_pipeline` | bool | `True` | Enable GPU tensor pipeline (IsaacGym only) |

#### sim.physx

PhysX engine parameters (IsaacGym only).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `use_gpu` | bool | `True` | Use GPU-accelerated PhysX |
| `num_subscenes` | int | `0` | Number of worker thread subscenes |
| `num_threads` | int | `10` | Number of CPU threads |
| `solver_type` | int | `1` | `0`=PGS, `1`=TGS |
| `num_position_iterations` | int | `4` | Position solver iterations per step |
| `num_velocity_iterations` | int | `0` | Velocity solver iterations per step |
| `contact_offset` | float | `0.01` | Contact detection offset [m] |
| `rest_offset` | float | `0.0` | Rest offset [m] |
| `bounce_threshold_velocity` | float | `0.5` | Minimum velocity to generate a bounce response [m/s] |
| `max_depenetration_velocity` | float | `1.0` | Maximum depenetration velocity [m/s] |
| `max_gpu_contact_pairs` | int | `2**23` | GPU contact pair buffer capacity |
| `default_buffer_size_multiplier` | int | `5` | PhysX buffer size multiplier |
| `contact_collection` | int | `2` | `0`=never, `1`=last sub-step only, `2`=all sub-steps |

Sources: [legged_gym/envs/base/legged_robot_config.py:246-272]()

---

## How LeggedRobotCfg Drives LeggedRobot at Runtime

The diagram below maps config groups to the `LeggedRobot` code paths that consume them.

**LeggedRobotCfg → LeggedRobot Runtime Flow**

```mermaid
graph TD
    parse_cfg["LeggedRobot._parse_cfg()"]

    sim_dt["cfg.sim.dt"]
    decimation["cfg.control.decimation"]
    self_dt["self.dt = sim.dt x decimation"]

    ep_len["cfg.env.episode_length_s / self.dt"]
    max_ep["self.max_episode_length"]

    reward_scales["cfg.rewards.scales.*"]
    prep_reward["_prepare_reward_function()"]
    reward_fns["self.reward_functions list"]

    push_s["cfg.domain_rand.push_interval_s / self.dt"]
    push_interval["domain_rand.push_interval (steps)"]
    push_robots["simulator.push_robots()"]

    obs_scales["cfg.normalization.obs_scales"]
    compute_obs["compute_observations()"]
    obs_buf["self.obs_buf"]

    noise_scales["cfg.noise.noise_scales x noise_level"]
    noise_vec_fn["_get_noise_scale_vec()"]
    noise_vec["self.noise_scale_vec"]

    cmd_ranges["cfg.commands.ranges.*"]
    resample["_resample_commands()"]

    parse_cfg --> sim_dt
    parse_cfg --> decimation
    sim_dt --> self_dt
    decimation --> self_dt

    parse_cfg --> ep_len --> max_ep
    parse_cfg --> reward_scales --> prep_reward --> reward_fns
    parse_cfg --> push_s --> push_interval --> push_robots
    parse_cfg --> obs_scales --> compute_obs --> obs_buf
    parse_cfg --> noise_scales --> noise_vec_fn --> noise_vec
    parse_cfg --> cmd_ranges --> resample
```

Sources: [legged_gym/envs/base/legged_robot.py:436-455](), [legged_gym/envs/base/legged_robot.py:411-434](), [legged_gym/envs/base/legged_robot.py:350-377]()

---

## LeggedRobotCfgPPO

Defined in [legged_gym/envs/base/legged_robot_config.py:274-322]().

Top-level fields:

| Field | Default | Description |
|---|---|---|
| `seed` | `1` | Global random seed for reproducibility |
| `runner_class_name` | `'OnPolicyRunner'` | Runner class to instantiate from `rsl_rl` or its extensions |

**How String Class Names Resolve to Code**

```mermaid
graph LR
    runner_name["runner.runner_class_name"]
    policy_name["runner.policy_class_name"]
    algo_name["runner.algorithm_class_name"]

    base_runner["OnPolicyRunner"]
    base_policy["ActorCritic"]
    base_algo["PPO"]

    ts_runner["TSRunner"]
    ts_policy["ActorCriticTS"]
    ts_algo["PPO_TS"]

    ee_runner["EERunner"]
    ee_policy["ActorCriticEE"]
    ee_algo["PPO_EE"]

    runner_name -->|"base"| base_runner
    policy_name -->|"base"| base_policy
    algo_name -->|"base"| base_algo

    runner_name -->|"teacher-student"| ts_runner
    policy_name -->|"teacher-student"| ts_policy
    algo_name -->|"teacher-student"| ts_algo

    runner_name -->|"explicit estimator"| ee_runner
    policy_name -->|"explicit estimator"| ee_policy
    algo_name -->|"explicit estimator"| ee_algo
```

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

---

### policy

[legged_gym/envs/base/legged_robot_config.py:277-285]()

Network architecture for the actor and critic.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `init_noise_std` | float | `1.0` | Initial standard deviation of the stochastic policy |
| `actor_hidden_dims` | list | `[512, 256, 128]` | Actor MLP hidden layer sizes |
| `critic_hidden_dims` | list | `[512, 256, 128]` | Critic MLP hidden layer sizes |
| `activation` | str | `'elu'` | Activation function: `'elu'`, `'relu'`, `'selu'`, `'crelu'`, `'lrelu'`, `'tanh'`, `'sigmoid'` |

Specialized configs (e.g., `LeggedRobotTSCfgPPO`) add fields such as `privilege_encoder_hidden_dims`, `history_encoder_type`, and `history_encoder_hidden_dims`. See [Teacher-Student PPO (5.2)](#5.2) for those.

Sources: [legged_gym/envs/base/legged_robot_config.py:277-285]()

---

### algorithm

[legged_gym/envs/base/legged_robot_config.py:287-305]()

PPO update hyperparameters.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `value_loss_coef` | float | `1.0` | Value function loss coefficient |
| `use_clipped_value_loss` | bool | `True` | Apply PPO clipping to the value loss |
| `clip_param` | float | `0.2` | PPO surrogate objective clipping epsilon |
| `entropy_coef` | float | `0.01` | Entropy bonus coefficient |
| `num_learning_epochs` | int | `5` | Gradient update passes over each collected rollout |
| `num_mini_batches` | int | `4` | Mini-batches per learning epoch |
| `learning_rate` | float | `1e-3` | Initial learning rate |
| `schedule` | str | `'adaptive'` | `'adaptive'` (KL-based LR scaling) or `

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



This page documents every nested configuration class inside `LeggedRobotCfg`, the base configuration object consumed by all environments in the framework. It is a reference for understanding what each parameter controls and what values are typical.

For the PPO-side configuration (`LeggedRobotCfgPPO`), see [PPO Configuration](#7.2). For how these configurations are consumed at runtime by the environment classes, see [Base Environment (LeggedRobot)](#4.1). For how robot-specific configs subclass `LeggedRobotCfg`, see [Go2 Environments](#4.2).

---

## Overview

`LeggedRobotCfg` is defined in [legged_gym/envs/base/legged_robot_config.py:3-273]() and inherits from `BaseConfig`. All environment-specific configs (e.g. `GO2Cfg`, `Go2EECfg`) subclass it and override individual nested classes or fields.

**Class hierarchy diagram:**

```mermaid
classDiagram
    class BaseConfig
    class LeggedRobotCfg {
        +env
        +terrain
        +init_state
        +control
        +asset
        +rewards
        +commands
        +domain_rand
        +normalization
        +noise
        +constraints
        +viewer
        +sensor
        +sim
    }
    class GO2Cfg
    class Go2EECfg
    class Go2DreamwaqCfg
    class GO2WTWCfg

    BaseConfig <|-- LeggedRobotCfg
    LeggedRobotCfg <|-- GO2Cfg
    LeggedRobotCfg <|-- GO2WTWCfg
    LeggedRobotCfg <|-- Go2EECfg
    LeggedRobotCfg <|-- Go2DreamwaqCfg
```

Sources: [legged_gym/envs/base/legged_robot_config.py:1-10](), [legged_gym/envs/go2/go2_config.py:5-10](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:5-6](), [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:5-6]()

---

## Nested Class Map

The diagram below links each configuration section to the runtime code that reads it.

```mermaid
graph LR
    subgraph "LeggedRobotCfg nested classes"
        env["env"]
        terrain["terrain"]
        init_state["init_state"]
        control["control"]
        asset["asset"]
        rewards["rewards / rewards.scales"]
        commands["commands / commands.ranges"]
        domain_rand["domain_rand"]
        normalization["normalization / normalization.obs_scales"]
        noise["noise / noise.noise_scales"]
        constraints["constraints / constraints.limits"]
        viewer["viewer"]
        sensor["sensor / sensor.depth_camera_config"]
        sim["sim / sim.physx"]
    end

    env --> "_parse_cfg"
    env --> "check_termination"
    terrain --> "_update_terrain_curriculum"
    terrain --> "compute_observations"
    init_state --> "reset_root_states"
    control --> "_parse_cfg"
    rewards --> "_prepare_reward_function"
    rewards --> "compute_reward"
    commands --> "_resample_commands"
    commands --> "_update_command_curriculum"
    domain_rand --> "_post_physics_step_callback"
    domain_rand --> "_init_buffers"
    normalization --> "step"
    normalization --> "_pre_sim_step"
    noise --> "_get_noise_scale_vec"
    viewer --> "_pre_sim_step"
    sensor --> "post_physics_step"
    sim --> "_parse_cfg"
```

Sources: [legged_gym/envs/base/legged_robot.py:37-53](), [legged_gym/envs/base/legged_robot.py:436-455](), [legged_gym/envs/base/legged_robot.py:411-434]()

---

## `env`

Defined at [legged_gym/envs/base/legged_robot_config.py:4-18]().

Controls the core environment dimensions and episode behaviour.

| Parameter | Default | Description |
|---|---|---|
| `num_envs` | `4096` | Number of parallel simulation environments |
| `num_observations` | `48` | Size of the observation vector fed to the actor |
| `num_privileged_obs` | `None` | Size of the privileged (critic) observation vector; `None` disables asymmetric training |
| `num_actions` | `12` | Size of the action vector |
| `send_timeouts` | `True` | If `True`, sends timeout flags in `extras["time_outs"]` to the algorithm |
| `episode_length_s` | `20` | Maximum episode length in seconds |
| `env_spacing` | `1.0` | Grid spacing between environments (plane terrain only) |
| `fail_to_terminal_time_s` | `0.1` | Duration a failure state must persist before triggering a reset |
| `debug` | `False` | Enables debug visualisation overlays |
| `debug_draw_height_points_around_base` | `False` | Draws sampled terrain height points around the base |
| `debug_draw_height_points_around_feet` | `False` | Draws sampled terrain height points around each foot |
| `debug_draw_terrain_height_points` | `False` | Draws all terrain height sample points |

**How `fail_to_terminal_time_s` is used:**

`check_termination` increments a `fail_buf` counter each step a failure is detected. A reset is triggered when `fail_buf > fail_to_terminal_time_s / dt`. This prevents single-step noise from causing premature episode termination.

[legged_gym/envs/base/legged_robot.py:78-92]()

Sources: [legged_gym/envs/base/legged_robot_config.py:4-18](), [legged_gym/envs/base/legged_robot.py:78-92]()

---

## `terrain`

Defined at [legged_gym/envs/base/legged_robot_config.py:19-55]().

Controls the type, dimensions, friction, and curriculum of the terrain. Terrain generation is detailed in [Terrain Generation](#8.1).

| Parameter | Default | Description |
|---|---|---|
| `mesh_type` | `'plane'` | `'plane'`, `'heightfield'`, or `'trimesh'` |
| `plane_length` | `200.0` | Side length of the flat plane in metres |
| `horizontal_scale` | `0.1` | Metres per height sample in x and y |
| `vertical_scale` | `0.005` | Metres per height unit in z |
| `border_size` | `5` | Border width in metres surrounding the terrain grid |
| `border_height` | `1.0` | Height of the border walls in metres |
| `curriculum` | `False` | Enable terrain difficulty curriculum |
| `static_friction` | `1.0` | Static friction coefficient |
| `dynamic_friction` | `1.0` | Dynamic friction coefficient |
| `restitution` | `0.0` | Restitution (bounciness) coefficient |
| `obtain_terrain_info_around_feet` | `False` | Sample height at 9 points around each foot |
| `measure_heights` | `False` | Include terrain heights in the observation vector |
| `measured_points_x` | 17 values, ±0.8 m | X offsets relative to base for height sampling |
| `measured_points_y` | 11 values, ±0.5 m | Y offsets relative to base for height sampling |
| `selected` | `False` | Force a single terrain type (uses `terrain_kwargs`) |
| `terrain_kwargs` | `None` | Arguments for the selected terrain generator |
| `max_init_terrain_level` | `1` | Starting curriculum difficulty level |
| `terrain_length` | `6.0` | Length of each sub-terrain cell in x (metres) |
| `terrain_width` | `6.0` | Width of each sub-terrain cell in y (metres) |
| `platform_size` | `3.0` | Flat platform radius at each sub-terrain center |
| `num_rows` | `4` | Number of curriculum difficulty rows |
| `num_cols` | `4` | Number of terrain-type columns |
| `terrain_proportions` | `[0.1, 0.1, 0.35, 0.25, 0.2]` | Relative frequency of each terrain type |
| `slope_treshold` | `0.75` | Trimesh only: slopes above this are converted to vertical faces |

> **Note:** `curriculum` is automatically forced to `False` if `mesh_type` is not `'heightfield'` or `'trimesh'`. See `_parse_cfg` at [legged_gym/envs/base/legged_robot.py:443-444]().

Sources: [legged_gym/envs/base/legged_robot_config.py:19-55](), [legged_gym/envs/base/legged_robot.py:436-455]()

---

## `init_state`

Defined at [legged_gym/envs/base/legged_robot_config.py:57-70]().

Specifies the nominal initial pose and the random perturbation applied at each reset.

| Parameter | Default | Description |
|---|---|---|
| `pos` | `[0.0, 0.0, 1.0]` | Initial XYZ position in metres |
| `rot` | `[0.0, 0.0, 0.0, 1.0]` | Initial quaternion in `[x, y, z, w]` (gym convention) |
| `lin_vel` | `[0.0, 0.0, 0.0]` | Initial linear velocity in m/s |
| `ang_vel` | `[0.0, 0.0, 0.0]` | Initial angular velocity in rad/s |
| `roll_random_scale` | `0.0` | Random roll perturbation scale at reset |
| `pitch_random_scale` | `0.0` | Random pitch perturbation scale at reset |
| `yaw_random_scale` | `0.0` | Random yaw perturbation scale at reset |
| `default_joint_angles` | `{"joint_a": 0.0, ...}` | Target joint angles when action output is zero; keys must match URDF joint names |

> **Convention note:** The input quaternion format is always `[x, y, z, w]` (IsaacGym convention). Individual simulator backends convert this to their native format internally.

Sources: [legged_gym/envs/base/legged_robot_config.py:57-70]()

---

## `control`

Defined at [legged_gym/envs/base/legged_robot_config.py:72-81]().

Configures the joint-level controller that converts policy actions into torques.

| Parameter | Default | Description |
|---|---|---|
| `control_type` | `'P'` | `'P'` (position), `'V'` (velocity), or `'T'` (torque) |
| `stiffness` | `{'joint_a': 10.0, ...}` | PD proportional gain per joint group in N·m/rad |
| `damping` | `{'joint_a': 1.0, ...}` | PD derivative gain per joint group in N·m·s/rad |
| `action_scale` | `0.5` | Multiplier applied to network outputs before adding to `default_joint_angles` |
| `dt` | `0.02` | Control period in seconds (50 Hz) |
| `decimation` | `4` | Number of physics substeps per control step |

The effective policy timestep is `sim.dt × decimation`. This value is derived in `_parse_cfg`:

```
self.dt = self.cfg.sim.dt * self.cfg.control.decimation
```

[legged_gym/envs/base/legged_robot.py:437]()

Sources: [legged_gym/envs/base/legged_robot_config.py:72-81](), [legged_gym/envs/base/legged_robot.py:437]()

---

## `asset`

Defined at [legged_gym/envs/base/legged_robot_config.py:83-112]().

Describes the robot URDF asset and how it is loaded into the simulator.

| Parameter | Default | Description |
|---|---|---|
| `name` | `None` | Asset identifier string |
| `file` | `""` | Path to the URDF file |
| `foot_name` | `""` | Substring used to identify foot bodies by name |
| `penalize_contacts_on` | `[]` | Body name substrings that incur a contact penalty reward |
| `terminate_after_contacts_on` | `[]` | Body name substrings that trigger episode termination on contact |
| `fix_base_link` | `False` | Fix the base link to the world frame |
| `obtain_link_contact_states` | `False` | Track contact state for specific links (privileged info) |
| `contact_state_link_names` | `["thigh", "calf", "foot"]` | Link name substrings to monitor for contact |
| `base_link_name` | `""` | Full name of the root body link |
| `self_collisions` | `0` | Bitwise collision filter; `1` disables self-collision |
| `dof_names` | `["joint_a", "joint_b"]` | Ordered DOF names defining the action/observation indexing |
| `links_to_keep` | `[]` | Genesis only: fixed-joint links that should not be merged |
| `dof_vel_limits` | `[]` | Genesis only: DOF velocity limits in rad/s |
| `disable_gravity` | `False` | IsaacGym/IsaacLab only: disable gravity on the robot |
| `collapse_fixed_joints` | `True` | IsaacGym/IsaacLab only: merge fixed-joint bodies for speed |
| `default_dof_drive_mode` | `3` | IsaacGym drive mode flag (3 = effort/torque) |
| `replace_cylinder_with_capsule` | `False` | Replace cylinder colliders with capsules |
| `flip_visual_attachments` | `False` | Flip meshes from y-up to z-up |
| `density` | `0.001` | Default link density |
| `angular_damping` | `0.0` | Angular damping coefficient |
| `linear_damping` | `0.0` | Linear damping coefficient |
| `max_angular_velocity` | `1000.0` | Clamp on angular velocity |
| `max_linear_velocity` | `1000.0` | Clamp on linear velocity |
| `armature` | `0.0` | Rotor inertia added to each DOF |
| `thickness` | `0.01` | Contact thickness for collision shapes |

Sources: [legged_gym/envs/base/legged_robot_config.py:83-112]()

---

## `rewards`

Defined at [legged_gym/envs/base/legged_robot_config.py:114-143]().

Controls which reward terms are active, their magnitudes, and shaping parameters.

### `rewards` top-level parameters

| Parameter | Default | Description |
|---|---|---|
| `only_positive_rewards` | `True` | Clip total reward to zero before adding termination reward |
| `tracking_sigma` | `0.25` | Exponential shaping width: `exp(-error² / sigma)` |
| `soft_dof_pos_limit` | `1.0` | Fraction of URDF DOF limits at which position penalty begins |
| `soft_dof_vel_limit` | `1.0` | Fraction of URDF velocity limits at which penalty begins |
| `soft_torque_limit` | `1.0` | Fraction of torque limits at which penalty begins |
| `base_height_target` | `1.0` | Desired base height in metres for `_reward_base_height` |
| `foot_clearance_target` | `0.04` | Desired foot height above ground during swing (metres) |
| `foot_height_offset` | `0.0` | Offset from foot coordinate origin to ground (metres) |
| `foot_clearance_tracking_sigma` | `0.01` | Shaping width for foot clearance tracking reward |
| `max_projected_gravity` | `-0.1` | Maximum allowed z-component of projected gravity before termination |

### `rewards.scales`

Each scale is multiplied by `dt` at init time (see `_prepare_reward_function`) and then by the reward function's raw output. A scale of `0` completely disables that reward term.

| Reward Name | Default Scale | Sign | Description |
|---|---|---|---|
| `termination` | `0.0` | − | Penalty on non-timeout episode termination |
| `tracking_lin_vel` | `0.0` | + | Tracks commanded XY velocity |
| `tracking_ang_vel` | `0.0` | + | Tracks commanded yaw rate |
| `lin_vel_z` | `0.0` | − | Penalises vertical base velocity |
| `ang_vel_xy` | `0.0` | − | Penalises roll/pitch angular rates |
| `orientation` | `0.0` | − | Penalises non-flat base orientation |
| `torques` | `0.0` | − | Penalises joint torque magnitudes |
| `dof_vel` | `0.0` | − | Penalises joint velocity |
| `dof_acc` | `0.0` | − | Penalises joint acceleration |
| `base_height` | `0.0` | − | Penalises deviation from `base_height_target` |
| `feet_air_time` | `0.0` | + | Rewards foot air time exceeding 0.3 s |
| `collision` | `0.0` | − | Penalises contacts on `penalize_contacts_on` links |
| `action_rate` | `0.0` | − | Penalises step-to-step action changes |
| `dof_pos_stand_still` | `0.0` | − | Penalises joint movement at zero command |

Additional reward functions available in `LeggedRobot`:

| Function | Description |
|---|---|
| `_reward_dof_power` | Penalises power = `\|torque × vel\|` |
| `_reward_action_smoothness` | Second-order finite difference smoothness |
| `_reward_dof_pos_limits` | Penalises proximity to URDF DOF limits |
| `_reward_torque_limits` | Penalises proximity to torque limits |
| `_reward_foot_clearance` | Encourages target foot height during swing |
| `_reward_foot_landing_vel` | Penalises high downward velocity just before landing |
| `_reward_keep_balance` | Constant reward for remaining upright |
| `_reward_foot_acc` | Penalises foot acceleration |
| `_reward_dof_close_to_default` | Penalises deviation from default joint angles |
| `_reward_feet_contact_stand_still` | Encourages full contact at zero command |

Sources: [legged_gym/envs/base/legged_robot_config.py:114-143](), [legged_gym/envs/base/legged_robot.py:411-434](), [legged_gym/envs/base/legged_robot.py:457-609]()

---

## `commands`

Defined at [legged_gym/envs/base/legged_robot_config.py:144-155]().

Configures the velocity command interface and optional curriculum.

| Parameter | Default | Description |
|---|---|---|
| `curriculum` | `False` | Expand command ranges when tracking performance is high |
| `max_curriculum` | `1.0` | Maximum absolute value of `lin_vel_x` in curriculum mode |
| `num_commands` | `4` | Total command dimensions (`lin_vel_x`, `lin_vel_y`, `ang_vel_yaw`, `heading`) |
| `resampling_time` | `10.0` | Seconds between command resampling |
| `heading_command` | `True` | Convert heading error to angular velocity command |
| `curriculum_threshold` | `0.8` | Fraction of max tracking reward needed to widen command range |

### `commands.ranges`

| Parameter | Default | Description |
|---|---|---|
| `lin_vel_x` | `[-1.0, 1.0]` | Forward/backward velocity range in m/s |
| `lin_vel_y` | `[-1.0, 1.0]` | Lateral velocity range in m/s |
| `ang_vel_yaw` | `[-1.0, 1.0]` | Yaw rate range in rad/s |
| `heading` | `[-3.14, 3.14]` | Target heading range in radians (used when `heading_command=True`) |

**Curriculum mechanism:**

`_update_command_curriculum` widens `lin_vel_x` by ±0.5 m/s per update if the mean episode tracking reward exceeds `curriculum_threshold × reward_scale["tracking_lin_vel"]`.

[legged_gym/envs/base/legged_robot.py:336-348]()

Sources: [legged_gym/envs/base/legged_robot_config.py:144-155](), [legged_gym/envs/base/legged_robot.py:336-348]()

---

## `domain_rand`

Defined at [legged_gym/envs/base/legged_robot_config.py:157-188]().

All randomisation applied at reset or periodically during training to improve sim-to-real transfer.

```mermaid
graph TD
    subgraph "domain_rand parameters"
        friction["randomize_friction\nfriction_range"]
        mass["randomize_base_mass\nadded_mass_range"]
        push["push_robots\npush_interval_s\nmax_push_vel_xy"]
        com["randomize_com_displacement\ncom_pos_x/y/z_range"]
        delay["randomize_ctrl_delay\nctrl_delay_step_range"]
        pd["randomize_pd_gain\nkp_range / kd_range"]
        armature["randomize_joint_armature\njoint_armature_range"]
        friction2["randomize_joint_friction\njoint_friction_range"]
        damping["randomize_joint_damping\njoint_damping_range"]
    end

    friction --> "simulator.reset_idx"
    mass --> "simulator.reset_idx"
    com --> "simulator.reset_idx"
    pd --> "simulator.reset_idx"
    armature --> "simulator.reset_idx"
    friction2 --> "simulator.reset_idx"
    damping --> "simulator.reset_idx"
    push --> "_post_physics_step_callback"
    delay --> "_init_buffers\n_pre_sim_step\nreset_idx"
```

| Parameter | Default | Description |
|---|---|---|
| `randomize_friction` | `True` | Randomise terrain–foot friction at reset |
| `friction_range` | `[0.5, 1.25]` | Uniform sampling range for friction coefficient |
| `randomize_base_mass` | `True` | Add random mass to base link |
| `added_mass_range` | `[-1.0, 1.0]` | Range in kg for added mass |
| `push_robots` | `True` | Apply random velocity impulses periodically |
| `push_interval_s` | `15` | Seconds between pushes |
| `max_push_vel_xy` | `1.0` | Maximum push velocity magnitude in m/s |
| `randomize_com_displacement` | `True` | Shift centre of mass randomly at reset |
| `com_pos_x_range` | `[-0.01, 0.01]` | CoM x displacement range in metres |
| `com_pos_y_range` | `[-0.01, 0.01]` | CoM y displacement range in metres |
| `com_pos_z_range` | `[-0.01, 0.01]` | CoM z displacement range in metres |
| `randomize_ctrl_delay` | `False` | Simulate action latency using a FIFO action queue |
| `ctrl_delay_step_range` | `[0, 1]` | Range of control delay in simulation steps |
| `randomize_pd_gain` | `False` | Multiply PD gains by a random scale factor |
| `kp_range` | `[0.8, 1.2]` | Scale factor range for stiffness |
| `kd_range` | `[0.8, 1.2]` | Scale factor range for damping |
| `randomize_joint_armature` | `False` | Randomise rotor inertia per joint |
| `joint_armature_range` | `[0.0, 0.05]` | Armature range in N·m·s/rad |
| `randomize_joint_friction` | `False` | Randomise joint friction |
| `joint_friction_range` | `[0.0, 0.1]` | Joint friction range |
| `randomize_joint_damping` | `False` | Randomise joint damping |
| `joint_damping_range` | `[0.0, 1.0]` | Joint damping range |

> **Warning:** `randomize_joint_armature`, `randomize_joint_friction`, and `randomize_joint_damping` are noted in the config as causing significant simulation slowdowns in Genesis due to batched DOF/link info requirements. They are recommended only with IsaacGym or IsaacLab backends.

Sources: [legged_gym/envs/base/legged_robot_config.py:157-188](), [legged_gym/envs/base/legged_robot.py:300-315](), [legged_gym/envs/base/legged_robot.py:404-409]()

---

## `normalization`

Defined at [legged_gym/envs/base/legged_robot_config.py:190-198]().

Controls observation and action scaling.

### `normalization.obs_scales`

Each scale is applied element-wise to the corresponding observation segment before concatenation in `compute_observations`.

| Parameter | Default | Applied to |
|---|---|---|
| `lin_vel` | `1.0` | Base linear velocity (3 dims) |
| `ang_vel` | `0.25` | Base angular velocity (3 dims) |
| `dof_pos` | `1.0` | Joint position error (num_dofs dims) |
| `dof_vel` | `0.05` | Joint velocity (num_dofs dims) |
| `height_measurements` | `5.0` | Terrain height samples |

### Clipping parameters

| Parameter | Default | Description |
|---|---|---|
| `clip_observations` | `100.0` | Absolute bound applied to `obs_buf` and `privileged_obs_buf` after computation |
| `clip_actions` | `100.0` | Absolute bound applied to raw policy actions before passing to the simulator |

Sources: [legged_gym/envs/base/legged_robot_config.py:190-198](), [legged_gym/envs/base/legged_robot.py:47-52](), [legged_gym/envs/base/legged_robot.py:233-235]()

---

## `noise`

Defined at [legged_gym/envs/base/legged_robot_config.py:200-209]().

Configures observation noise injection for robustness training.

| Parameter | Default | Description |
|---|---|---|
| `add_noise` | `True` | Enable noise injection into observations |
| `noise_level` | `1.0` | Global multiplier for all noise scales |

### `noise.noise_scales`

Each value is multiplied by `noise_level` and by the corresponding `obs_scales` entry to form the final noise vector `noise_scale_vec`. A uniform sample from `[-1, 1]` is drawn and scaled by this vector each step.

| Parameter | Default | Observation segment |
|---|---|---|
| `dof_pos` | `0.01` | Joint position error |
| `dof_vel` | `0.5` | Joint velocity |
| `lin_vel` | `0.1` | Base linear velocity |
| `ang_vel` | `0.2` | Base angular velocity |
| `gravity` | `0.05` | Projected gravity vector |
| `height_measurements` | `0.1` | Terrain height samples |

The `_get_noise_scale_vec` function assembles these into a single vector indexed by observation position:

[legged_gym/envs/base/legged_robot.py:350-377]()

Sources: [legged_gym/envs/base/legged_robot_config.py:200-209](), [legged_gym/envs/base/legged_robot.py:350-377]()

---

## `constraints`

Defined at [legged_gym/envs/base/legged_robot_config.py:212-214]().

Used by the CaT (Constraints as Terminations) environments. The base class provides an empty `limits` sub-class. CaT-specific environments populate this with named constraint thresholds.

```python
class constraints:
    class limits:
        pass  # populated by subclasses, e.g. Go2CaT
```

For full details see [Constraints as Terminations (go2_cat)](#4.2.6).

Sources: [legged_gym/envs/base/legged_robot_config.py:212-214]()

---

## `viewer`

Defined at [legged_gym/envs/base/legged_robot_config.py:217-221]().

Controls the camera that follows the robot during rendering.

| Parameter | Default | Description |
|---|---|---|
| `ref_env` | `0` | Index of the environment the camera tracks |
| `pos` | `[4.0, 4.0, 2.0]` | Camera position offset relative to the tracked robot base in metres |
| `lookat` | `[0.0, 0.0, 0.0]` | Camera look-at point offset relative to the tracked robot base |
| `rendered_envs_idx` | `[0, 1, 2, 3, 4]` | Genesis only: indices of environments to render when not headless |

During training the camera follows `base_pos[0]` updated each step via `set_viewer_camera`. During debug/play mode the camera is not updated automatically.

[legged_gym/envs/base/legged_robot.py:247-250]()

Sources: [legged_gym/envs/base/legged_robot_config.py:217-221](), [legged_gym/envs/base/legged_robot.py:247-250]()

---

## `sensor`

Defined at [legged_gym/envs/base/legged_robot_config.py:224-244]().

Configures the optional depth camera sensor, used by depth-navigation environments such as `go2_ts_depth`. For the full depth camera implementation see [Depth Camera System](#8.2).

| Parameter | Default | Description |
|---|---|---|
| `add_depth` | `False` | Enable depth image collection each step |
| `use_warp` | `False` | Use the GPU-accelerated Warp ray-tracer instead of simulator's native depth |

### `sensor.depth_camera_config`

| Parameter | Default | Description |
|---|---|---|
| `num_sensors` | `1` | Number of depth cameras per robot |
| `num_history` | `1` | Number of historical frames stored |
| `near_clip` | `0.1` | Near clip plane in metres |
| `far_clip` | `10.0` | Far clip plane in metres |
| `near_plane` | `0.1` | Near render plane |
| `far_plane` | `10.0` | Far render plane |
| `resolution` | `(80, 60)` | Image resolution in pixels `(width, height)` |
| `horizontal_fov_deg` | `75` | Horizontal field of view in degrees |
| `pos` | `(0.3, 0.0, 0.1)` | Camera mount position relative to base link (metres) |
| `euler` | `(0.0, 0.0, 0.0)` | Camera mount orientation in Euler angles (radians) |
| `decimation` | `5` | Update depth images every N policy steps |
| `calculate_depth` | `True` | Warp only: output depth values (vs range) |
| `segmentation_camera` | `False` | Warp only: add segmentation output |
| `return_pointcloud` | `False` | Warp only: return a point cloud tensor |
| `pointcloud_in_world_frame` | `False` | Warp only: express point cloud in world frame |

Sources: [legged_gym/envs/base/legged_robot_config.py:224-244](), [legged_gym/envs/base/legged_robot.py:71-72]()

---

## `sim`

Defined at [legged_gym/envs/base/legged_robot_config.py:246-272]().

Low-level physics simulation parameters.

| Parameter | Default | Description |
|---|---|---|
| `dt` | `0.005` | Physics simulation timestep in seconds (200 Hz) |
| `substeps` | `1` | Number of physics sub-steps per simulation step |
| `max_collision_pairs` | `100` | Genesis only: maximum tracked collision pairs |
| `IK_max_targets` | `2` | Genesis only: maximum IK targets |
| `gravity` | `[0., 0., -9.81]` | Gravity vector in m/s² (IsaacGym/IsaacLab) |
| `up_axis` | `1` | Up axis: `0` = y, `1` = z (IsaacGym) |
| `use_gpu_pipeline` | `True` | Run GPU-side tensor operations (IsaacGym) |

### `sim.physx`

PhysX engine parameters, IsaacGym only.

| Parameter | Default | Description |
|---|---|---|
| `use_gpu` | `True` | Use GPU PhysX |
| `num_subscenes` | `0` | Number of parallel PhysX subscenes |
| `num_threads` | `10` | CPU threads for PhysX |
| `solver_type` | `1` | `0` = PGS, `1` = TGS |
| `num_position_iterations` | `4` | Constraint solver position iterations |
| `num_velocity_iterations` | `0` | Constraint solver velocity iterations |
| `contact_offset` | `0.01` | Contact generation offset in metres |
| `rest_offset` | `0.0` | Rest offset in metres |
| `bounce_threshold_velocity` | `0.5` | Minimum velocity for restitution in m/s |
| `max_depenetration_velocity` | `1.0` | Maximum velocity for depenetration |
| `max_gpu_contact_pairs` | `2²³` | GPU contact pair buffer size |
| `default_buffer_size_multiplier` | `5` | PhysX buffer size multiplier |
| `contact_collection` | `2` | `0` = never, `1` = last substep, `2` = all substeps |

Sources: [legged_gym/envs/base/legged_robot_config.py:246-272]()

---

## Configuration Inheritance Pattern

Robot-specific configs override only the sections that differ from the base. The pattern used throughout the codebase:

```mermaid
graph TD
    LeggedRobotCfg["LeggedRobotCfg\n(base defaults)"]
    Go2FlatCommonCfg["Go2FlatCommonCfg\n(shared Go2 flat terrain settings)"]
    GO2Cfg["GO2Cfg\n(basic Go2 env)"]
    GO2WTWCfg["GO2WTWCfg\n(Walk These Ways)"]

    LeggedRobotCfg --> Go2FlatCommonCfg
    Go2FlatCommonCfg --> |"terrain, init_state,\ncontrol, asset"| GO2Cfg
    Go2FlatCommonCfg --> |"terrain, init_state,\ncontrol, asset"| GO2WTWCfg
    LeggedRobotCfg --> |"rewards, commands,\ndomain_rand overridden"| GO2Cfg
    LeggedRobotCfg --> |"env, rewards, commands,\ndomain_rand overridden"| GO2WTWCfg
```

A subclass overrides a nested class simply by re-declaring it with `class terrain(ParentCfg.terrain): pass` and adding or changing fields. Unchanged fields inherit their parent values automatically through Python class inheritance.

Sources: [legged_gym/envs/go2/go2_config.py:5-87](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-118](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:5-83]()

---

# Page: PPO Configuration

# PPO Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_ts/go2_ts.py](legged_gym/envs/go2/go2_ts/go2_ts.py)
- [legged_gym/envs/go2/go2_ts/go2_ts_config.py](legged_gym/envs/go2/go2_ts/go2_ts_config.py)

</details>



This page documents `LeggedRobotCfgPPO` and its nested classes — the configuration layer that controls neural network architecture, PPO hyperparameters, and training execution. This configuration is separate from the environment configuration (see [7.1](#7.1) for `LeggedRobotCfg`). For a description of how these configs are consumed at runtime, see [6.1](#6.1) (Training Pipeline) and [5](#5) (Reinforcement Learning Algorithms).

---

## Overview

Every registered task pairs an environment config (`LeggedRobotCfg`) with a PPO config (`LeggedRobotCfgPPO`). The PPO config is resolved by `task_registry` (see [2.3](#2.3)) and passed to the runner, which uses the string-valued class name fields to instantiate the correct policy, algorithm, and runner classes at training time.

**Config resolution flow:**

```mermaid
flowchart LR
    A["train.py"] --> B["task_registry.make_alg_runner()"]
    B --> C["LeggedRobotCfgPPO"]
    C --> D["runner.runner_class_name\n(e.g. 'OnPolicyRunner')"]
    C --> E["runner.policy_class_name\n(e.g. 'ActorCritic')"]
    C --> F["runner.algorithm_class_name\n(e.g. 'PPO')"]
    D --> G["OnPolicyRunner / TSRunner / EERunner / ..."]
    E --> H["ActorCritic / ActorCriticTS / ActorCriticEE / ..."]
    F --> I["PPO / PPO_TS / PPO_EE / ..."]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

---

## Base Class: `LeggedRobotCfgPPO`

Defined in [legged_gym/envs/base/legged_robot_config.py:274-322]().

```
LeggedRobotCfgPPO
├── seed                   (int)
├── runner_class_name      (str)
├── class policy
├── class algorithm
└── class runner
```

Top-level fields:

| Field | Default | Description |
|---|---|---|
| `seed` | `1` | Random seed for reproducibility |
| `runner_class_name` | `'OnPolicyRunner'` | Selects the runner class via `eval()` in `task_registry` |

---

## `policy` Nested Class

Controls the neural network architecture passed to the policy class constructor.

[legged_gym/envs/base/legged_robot_config.py:277-284]()

| Parameter | Default | Description |
|---|---|---|
| `init_noise_std` | `1.0` | Initial standard deviation for the action distribution |
| `actor_hidden_dims` | `[512, 256, 128]` | Hidden layer sizes for the actor MLP |
| `critic_hidden_dims` | `[512, 256, 128]` | Hidden layer sizes for the critic MLP |
| `activation` | `'elu'` | Activation function: `elu`, `relu`, `selu`, `crelu`, `lrelu`, `tanh`, `sigmoid` |

These fields are passed as `**kwargs` to the `policy_class_name` constructor. For the base `ActorCritic` class, only the above fields apply. Variant policy classes (e.g. `ActorCriticTS`) accept additional fields as described in the variant configs section below.

---

## `algorithm` Nested Class

Controls PPO hyperparameters used during the update step.

[legged_gym/envs/base/legged_robot_config.py:287-305]()

| Parameter | Default | Description |
|---|---|---|
| `value_loss_coef` | `1.0` | Coefficient on the value function loss term |
| `use_clipped_value_loss` | `True` | Whether to clip the value function loss |
| `clip_param` | `0.2` | PPO surrogate loss clipping ratio (ε) |
| `entropy_coef` | `0.01` | Entropy bonus coefficient |
| `num_learning_epochs` | `5` | Gradient update passes over each rollout buffer |
| `num_mini_batches` | `4` | Number of mini-batches to split each epoch into |
| `learning_rate` | `1e-3` | Adam optimizer learning rate |
| `schedule` | `'adaptive'` | LR schedule: `'adaptive'` (KL-based) or `'fixed'` |
| `gamma` | `0.99` | Discount factor |
| `lam` | `0.95` | GAE lambda for advantage estimation |
| `desired_kl` | `0.01` | Target KL divergence for adaptive LR schedule |
| `max_grad_norm` | `1.0` | Gradient norm clipping threshold |
| `use_spo` | `False` | Enable Simple Policy Optimization (SPO); see [arxiv:2401.16025](). Recommended with `learning_rate=2.5e-4` and `schedule='fixed'` |

> **Note on `schedule`:** When `'adaptive'`, the learning rate is scaled up or down each iteration based on the measured KL divergence relative to `desired_kl`. When `'fixed'`, the learning rate does not change.

---

## `runner` Nested Class

Controls training execution: component class selection, iteration count, checkpointing, and logging.

[legged_gym/envs/base/legged_robot_config.py:307-322]()

| Parameter | Default | Description |
|---|---|---|
| `policy_class_name` | `'ActorCritic'` | Name of the policy class to instantiate |
| `algorithm_class_name` | `'PPO'` | Name of the algorithm class to instantiate |
| `num_steps_per_env` | `24` | Rollout steps collected per environment per iteration |
| `max_iterations` | `1500` | Total number of policy update iterations |
| `sync_wandb` | `False` | Enable Weights & Biases logging |
| `save_interval` | `50` | Save a checkpoint every N iterations |
| `experiment_name` | `'test'` | Top-level log directory name |
| `run_name` | `''` | Sub-directory name within the experiment |
| `resume` | `False` | Whether to resume training from a checkpoint |
| `load_run` | `-1` | Run to load from; `-1` selects the most recent |
| `checkpoint` | `-1` | Checkpoint to load; `-1` selects the most recent |
| `resume_path` | `None` | Resolved path to checkpoint (set automatically) |

The effective rollout buffer size is `num_steps_per_env × num_envs`. The mini-batch size is `(num_steps_per_env × num_envs) / num_mini_batches`.

---

## Class Name → Implementation Mapping

The three string fields in `runner` directly select training components via `eval()`. The table below lists all known combinations:

**Config class name fields and their corresponding implementations:**

```mermaid
flowchart TD
    subgraph "Base PPO"
        A1["runner_class_name = 'OnPolicyRunner'"] --> B1["OnPolicyRunner"]
        A2["policy_class_name = 'ActorCritic'"] --> B2["ActorCritic"]
        A3["algorithm_class_name = 'PPO'"] --> B3["PPO"]
    end
    subgraph "Teacher-Student PPO"
        C1["runner_class_name = 'TSRunner'"] --> D1["TSRunner"]
        C2["policy_class_name = 'ActorCriticTS'"] --> D2["ActorCriticTS"]
        C3["algorithm_class_name = 'PPO_TS'"] --> D3["PPO_TS"]
    end
    subgraph "Explicit Estimator PPO"
        E1["runner_class_name = 'EERunner'"] --> F1["EERunner"]
        E2["policy_class_name = 'ActorCriticEE'"] --> F2["ActorCriticEE"]
        E3["algorithm_class_name = 'PPO_EE'"] --> F3["PPO_EE"]
    end
    subgraph "DreamWaQ PPO"
        G1["runner_class_name = 'OnPolicyRunner'"] --> H1["OnPolicyRunner"]
        G2["policy_class_name = 'ActorCriticDreamWaQ'"] --> H2["ActorCriticDreamWaQ"]
        G3["algorithm_class_name = 'PPO_DreamWaQ'"] --> H3["PPO_DreamWaQ"]
    end
    subgraph "Concurrent Teacher-Student PPO"
        I1["runner_class_name = 'CTSRunner'"] --> J1["CTSRunner"]
        I2["policy_class_name = 'ActorCriticCTS'"] --> J2["ActorCriticCTS"]
        I3["algorithm_class_name = 'PPO_CTS'"] --> J3["PPO_CTS"]
    end
```

Sources: [legged_gym/envs/base/legged_robot_config.py:307-310](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:83-92](), [rsl_rl/algorithms/ppo_ts.py:14-69](), [rsl_rl/runners/ts_runner.py:46-66]()

---

## Variant PPO Configs

Each environment variant subclasses `LeggedRobotCfgPPO` (or an intermediate class like `LeggedRobotTSCfgPPO`) and overrides specific fields.

**Config class inheritance:**

```mermaid
classDiagram
    class LeggedRobotCfgPPO {
        +seed = 1
        +runner_class_name = 'OnPolicyRunner'
        +policy
        +algorithm
        +runner
    }
    class LeggedRobotTSCfgPPO {
        +policy.privilege_encoder_hidden_dims
        +policy.history_encoder_type
        +policy.history_encoder_hidden_dims
        +algorithm.encoder_lr
        +algorithm.num_encoder_epochs
        +runner.runner_class_name = 'TSRunner'
        +runner.policy_class_name = 'ActorCriticTS'
        +runner.algorithm_class_name = 'PPO_TS'
    }
    class Go2TSCfgPPO {
        +policy.critic_hidden_dims = [1024, 256, 128]
        +algorithm.encoder_lr = 2e-4
        +algorithm.num_encoder_epochs = 2
        +runner.experiment_name = 'go2_rough'
        +runner.save_interval = 500
        +runner.max_iterations = 3000
    }
    LeggedRobotCfgPPO <|-- LeggedRobotTSCfgPPO
    LeggedRobotTSCfgPPO <|-- Go2TSCfgPPO
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:69-92](), [rsl_rl/modules/actor_critic_ts.py:15-34]()

---

## Teacher-Student Policy Extensions (`LeggedRobotTSCfgPPO`)

When using the `ActorCriticTS` policy (see [5.2](#5.2)), the `policy` class requires additional fields describing the encoder architectures.

### Extra `policy` fields for `ActorCriticTS`

| Parameter | Example (Go2TS) | Description |
|---|---|---|
| `privilege_encoder_hidden_dims` | `[256, 128]` | Hidden layer sizes for the privilege encoder MLP |
| `history_encoder_type` | `'MLP'` | `'MLP'` or `'TCN'` |
| `history_encoder_hidden_dims` | `[256, 128]` | Hidden dims for MLP history encoder |
| `history_encoder_channel_dims` | `[1, 1, 1, 1]` | Channel dims per TCN layer |
| `history_encoder_dilation` | `[1, 1, 2, 1]` | Dilation per TCN layer |
| `history_encoder_stride` | `[1, 2, 1, 2]` | Stride per TCN layer |
| `history_encoder_final_layer_dim` | `128` | Output dim of the TCN flatten+linear layer |
| `kernel_size` | `5` | Kernel size for TCN convolutions |

Both encoder types output a latent vector of size `num_latent_dims` (set in the environment config's `env` class). The privilege encoder is trained via the RL objective; the history encoder is trained separately with MSE loss against the privilege encoder's output.

### Extra `algorithm` fields for `PPO_TS`

| Parameter | Example (Go2TS) | Description |
|---|---|---|
| `encoder_lr` | `2e-4` | Learning rate for the `history_encoder_optimizer` |
| `num_encoder_epochs` | `2` | Number of gradient steps on the encoder loss per mini-batch |

These are passed to `PPO_TS.__init__()` and used in the separate encoder update loop that runs after the main RL update.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:69-92](), [rsl_rl/algorithms/ppo_ts.py:33-68](), [rsl_rl/algorithms/ppo_ts.py:120-142](), [rsl_rl/modules/actor_critic_ts.py:15-99]()

---

## Summary: All Parameters at a Glance

| Section | Parameter | Type | Base Default |
|---|---|---|---|
| top-level | `seed` | int | `1` |
| top-level | `runner_class_name` | str | `'OnPolicyRunner'` |
| `policy` | `init_noise_std` | float | `1.0` |
| `policy` | `actor_hidden_dims` | list[int] | `[512, 256, 128]` |
| `policy` | `critic_hidden_dims` | list[int] | `[512, 256, 128]` |
| `policy` | `activation` | str | `'elu'` |
| `algorithm` | `value_loss_coef` | float | `1.0` |
| `algorithm` | `use_clipped_value_loss` | bool | `True` |
| `algorithm` | `clip_param` | float | `0.2` |
| `algorithm` | `entropy_coef` | float | `0.01` |
| `algorithm` | `num_learning_epochs` | int | `5` |
| `algorithm` | `num_mini_batches` | int | `4` |
| `algorithm` | `learning_rate` | float | `1e-3` |
| `algorithm` | `schedule` | str | `'adaptive'` |
| `algorithm` | `gamma` | float | `0.99` |
| `algorithm` | `lam` | float | `0.95` |
| `algorithm` | `desired_kl` | float | `0.01` |
| `algorithm` | `max_grad_norm` | float | `1.0` |
| `algorithm` | `use_spo` | bool | `False` |
| `runner` | `policy_class_name` | str | `'ActorCritic'` |
| `runner` | `algorithm_class_name` | str | `'PPO'` |
| `runner` | `num_steps_per_env` | int | `24` |
| `runner` | `max_iterations` | int | `1500` |
| `runner` | `sync_wandb` | bool | `False` |
| `runner` | `save_interval` | int | `50` |
| `runner` | `experiment_name` | str | `'test'` |
| `runner` | `run_name` | str | `''` |
| `runner` | `resume` | bool | `False` |
| `runner` | `load_run` | int | `-1` |
| `runner` | `checkpoint` | int | `-1` |
| `runner` | `resume_path` | str/None | `None` |

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

---

# Page: Reward Configuration

# Reward Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose and Scope

This document describes the reward configuration system in LeggedGym-Ex. The reward system allows fine-grained control over 17+ individual reward components that shape learned behaviors during training. Each reward component has a configurable scale factor, and the system supports both positive-only and mixed positive/negative reward schemes.

For the broader configuration system including environment and PPO parameters, see [Environment Configuration](#8.1) and [PPO Configuration](#8.2). For details on how rewards fit into the observation and training pipeline, see [Observation and Reward Architecture](#2.3).

---

## Configuration Class Structure

The reward configuration is organized hierarchically within the `LeggedRobotCfg` configuration class:

```mermaid
graph TB
    LeggedRobotCfg["LeggedRobotCfg"]
    RewardsClass["rewards (class)"]
    ScalesClass["scales (class)"]
    Parameters["Reward Parameters<br/>• tracking_sigma<br/>• soft_dof_pos_limit<br/>• base_height_target<br/>• foot_clearance_target<br/>• only_positive_rewards"]
    
    LeggedRobotCfg --> RewardsClass
    RewardsClass --> ScalesClass
    RewardsClass --> Parameters
    
    ScalesClass --> Tracking["Tracking Rewards<br/>• tracking_lin_vel<br/>• tracking_ang_vel"]
    ScalesClass --> Gait["Gait Rewards<br/>• feet_air_time<br/>• quad_periodic_gait"]
    ScalesClass --> Constraints["Constraint Penalties<br/>• dof_pos_limits<br/>• collision<br/>• lin_vel_z<br/>• ang_vel_xy"]
    ScalesClass --> Smoothness["Smoothness Penalties<br/>• dof_vel<br/>• dof_acc<br/>• action_rate<br/>• torques"]
    ScalesClass --> Special["Special<br/>• termination"]
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:117-143]()

---

## Reward Scales Configuration

The `scales` class within the `rewards` configuration defines the weight for each reward component. Zero-weighted rewards are automatically excluded from computation to improve performance.

### Default Reward Scales

| Reward Name | Default Scale | Category | Description |
|-------------|---------------|----------|-------------|
| `termination` | -0.0 | Special | Penalty for episode termination (non-timeout) |
| `tracking_lin_vel` | 0 | Tracking | Exponential tracking of linear velocity commands |
| `tracking_ang_vel` | 0 | Tracking | Exponential tracking of angular velocity commands |
| `lin_vel_z` | 0 | Constraint | Penalty for vertical base velocity |
| `ang_vel_xy` | 0 | Constraint | Penalty for roll/pitch angular velocities |
| `orientation` | -0.0 | Constraint | Penalty for non-flat base orientation |
| `torques` | 0 | Smoothness | Penalty for high motor torques |
| `dof_vel` | -0.0 | Smoothness | Penalty for high joint velocities |
| `dof_acc` | 0 | Smoothness | Penalty for high joint accelerations |
| `base_height` | -0.0 | Tracking | Penalty for deviation from target height |
| `feet_air_time` | 0 | Gait | Reward for longer swing phases |
| `collision` | 0 | Constraint | Penalty for collisions on protected links |
| `feet_stumble` | -0.0 | Gait | Penalty for foot stumbling |
| `action_rate` | 0 | Smoothness | Penalty for rapid action changes |
| `dof_pos_stand_still` | -0.0 | Standing | Penalty for joint deviation when stationary |

**Note:** The base configuration has most rewards disabled (scale = 0). Environment-specific configurations override these with non-zero values.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:117-134]()

---

## Reward Parameters

Beyond scales, the `rewards` class contains parameters that tune reward behavior:

### Tracking Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `tracking_sigma` | 0.25 | Gaussian width for exponential tracking rewards: `exp(-error²/sigma)` |

### Constraint Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `soft_dof_pos_limit` | 1.0 | Percentage of URDF joint limits before penalties apply |
| `soft_dof_vel_limit` | 1.0 | Percentage of URDF velocity limits before penalties apply |
| `soft_torque_limit` | 1.0 | Percentage of torque limits before penalties apply |

### Gait Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `base_height_target` | 1.0 | Target base height above terrain [m] |
| `foot_clearance_target` | 0.04 | Target foot clearance during swing [m] |
| `foot_height_offset` | 0.0 | Height of foot coordinate origin above ground [m] |
| `foot_clearance_tracking_sigma` | 0.01 | Gaussian width for foot clearance tracking |

### Clipping Control

| Parameter | Default | Description |
|-----------|---------|-------------|
| `only_positive_rewards` | True | If True, clip total reward to `>= 0` before termination reward |

**Sources:** [legged_gym/envs/base/legged_robot_config.py:135-143]()

---

## Reward Function Discovery and Registration

The reward system uses reflection to automatically discover and register reward functions at initialization:

```mermaid
graph LR
    Init["__init__()"]
    ParseCfg["_parse_cfg()"]
    PrepareRewards["_prepare_reward_function()"]
    
    Init --> ParseCfg
    ParseCfg --> PrepareRewards
    
    PrepareRewards --> ExtractScales["Extract reward_scales<br/>from cfg.rewards.scales"]
    ExtractScales --> FilterZeros["Remove zero-scale<br/>rewards"]
    FilterZeros --> ScaleByDt["Multiply scales<br/>by dt"]
    ScaleByDt --> DiscoverFunctions["For each reward name,<br/>find _reward_{name}()<br/>method via getattr()"]
    DiscoverFunctions --> BuildLists["Build reward_functions[]<br/>and reward_names[] lists"]
    BuildLists --> InitSums["Initialize episode_sums{}<br/>dict for tracking"]
```

The discovery process in code:

```python
# From legged_robot.py:419-442
def _prepare_reward_function(self):
    # Remove zero scales + multiply non-zero ones by dt
    for key in list(self.reward_scales.keys()):
        scale = self.reward_scales[key]
        if scale == 0:
            self.reward_scales.pop(key)
        else:
            self.reward_scales[key] *= self.dt
    
    # Prepare list of functions
    self.reward_functions = []
    self.reward_names = []
    for name, scale in self.reward_scales.items():
        if name == "termination":
            continue  # Handled separately
        self.reward_names.append(name)
        name = '_reward_' + name
        self.reward_functions.append(getattr(self, name))
    
    # Initialize episode sums for logging
    self.episode_sums = {
        name: torch.zeros(self.num_envs, dtype=torch.float, 
                         device=self.device, requires_grad=False)
        for name in self.reward_scales.keys()
    }
```

**Sources:** [legged_gym/envs/base/legged_robot.py:419-442]()

---

## Reward Computation Pipeline

Each timestep, rewards are computed by aggregating all active reward components:

```mermaid
graph TD
    PostPhysics["post_physics_step()"]
    CheckTerm["check_termination()"]
    ComputeReward["compute_reward()"]
    
    PostPhysics --> CheckTerm
    CheckTerm --> ComputeReward
    
    ComputeReward --> InitBuffer["Initialize rew_buf[:] = 0"]
    InitBuffer --> LoopStart["For each reward in<br/>reward_functions[]"]
    LoopStart --> CallFunction["reward_value = reward_function()"]
    CallFunction --> ApplyScale["scaled_reward = reward_value * scale"]
    ApplyScale --> Accumulate["rew_buf += scaled_reward<br/>episode_sums[name] += scaled_reward"]
    Accumulate --> LoopEnd{More rewards?}
    LoopEnd -->|Yes| LoopStart
    LoopEnd -->|No| ClipPositive{only_positive_rewards?}
    ClipPositive -->|Yes| Clip["rew_buf = clip(rew_buf, min=0)"]
    ClipPositive -->|No| AddTerm
    Clip --> AddTerm["Add termination reward<br/>(after clipping)"]
    AddTerm --> Return["Return rew_buf"]
```

The computation implementation:

```python
# From legged_robot.py:151-169
def compute_reward(self):
    """Compute rewards by calling each active reward function"""
    self.rew_buf[:] = 0.
    for i in range(len(self.reward_functions)):
        name = self.reward_names[i]
        rew = self.reward_functions[i]() * self.reward_scales[name]
        self.rew_buf += rew
        self.episode_sums[name] += rew
    
    if self.cfg.rewards.only_positive_rewards:
        self.rew_buf[:] = torch.clip(self.rew_buf[:], min=0.)
    
    # Add termination reward after clipping
    if "termination" in self.reward_scales:
        rew = self._reward_termination() * self.reward_scales["termination"]
        self.rew_buf += rew
        self.episode_sums["termination"] += rew
```

**Sources:** [legged_gym/envs/base/legged_robot.py:151-169]()

---

## Standard Reward Functions

The `LeggedRobot` base class implements 20+ reward functions covering common locomotion objectives:

### Tracking Rewards

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_tracking_lin_vel()` | `exp(-error²/σ)` | Exponential reward for tracking xy velocity commands |
| `_reward_tracking_ang_vel()` | `exp(-error²/σ)` | Exponential reward for tracking yaw velocity command |
| `_reward_base_height()` | `(h - h_target)²` | Squared error from target base height |

### Constraint Penalties

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_lin_vel_z()` | `v_z²` | Squared vertical velocity penalty |
| `_reward_ang_vel_xy()` | `ω_x² + ω_y²` | Squared roll/pitch angular velocity |
| `_reward_orientation()` | `g_x² + g_y²` | Squared projected gravity (tilt penalty) |
| `_reward_collision()` | `Σ contacts` | Count of collisions on penalized links |
| `_reward_dof_pos_limits()` | `Σ violations` | Sum of joint limit violations |
| `_reward_torque_limits()` | `Σ excess` | Sum of torques exceeding soft limits |

### Smoothness Penalties

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_torques()` | `Σ τ²` | Squared torques (energy efficiency) |
| `_reward_dof_vel()` | `Σ q̇²` | Squared joint velocities |
| `_reward_dof_acc()` | `Σ q̈²` | Squared joint accelerations |
| `_reward_dof_power()` | `Σ \|τ·q̇\|` | Absolute mechanical power |
| `_reward_action_rate()` | `Σ (a_t - a_{t-1})²` | Squared action changes |
| `_reward_action_smoothness()` | `Σ (a_t - 2a_{t-1} + a_{t-2})²` | Squared action second derivative |

### Gait Quality Rewards

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_feet_air_time()` | `Σ (t_air - 0.3)·contact` | Reward longer swing phases |
| `_reward_foot_clearance()` | `exp(-error/σ)` | Exponential reward for target clearance height |
| `_reward_foot_landing_vel()` | `Σ v_z²` (near landing) | Penalty for high landing velocities |
| `_reward_feet_slip()` | `Σ \|v_xy\|·contact` | Penalty for foot slip during stance |
| `_reward_foot_acc()` | `Σ a²` | Penalty for foot accelerations |

### Standing Rewards

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_dof_vel_stand_still()` | `Σ \|q̇\|` (when cmd=0) | Penalty for movement when stationary |
| `_reward_dof_pos_stand_still()` | `Σ (q - q_default)²` (when cmd=0) | Penalty for pose deviation when stationary |
| `_reward_feet_contact_stand_still()` | `1.0` if all feet contact (when cmd=0) | Reward for stable standing |
| `_reward_dof_close_to_default()` | `Σ (q - q_default)²` | General penalty for pose deviation |

### Special Rewards

| Function | Returns | Description |
|----------|---------|-------------|
| `_reward_termination()` | `reset_buf & ~timeout_buf` | Binary penalty for non-timeout terminations |
| `_reward_keep_balance()` | `1.0` | Constant survival bonus |

**Sources:** [legged_gym/envs/base/legged_robot.py:466-625]()

---

## Reward Function Implementation Details

### Exponential Tracking Rewards

Tracking rewards use exponential kernels to provide smooth gradients near the target:

```python
# From legged_robot.py:542-552
def _reward_tracking_lin_vel(self):
    lin_vel_error = torch.sum(
        torch.square(self.commands[:, :2] - self.simulator.base_lin_vel[:, :2]),
        dim=1
    )
    return torch.exp(-lin_vel_error / self.cfg.rewards.tracking_sigma)

def _reward_tracking_ang_vel(self):
    ang_vel_error = torch.square(
        self.commands[:, 2] - self.simulator.base_ang_vel[:, 2]
    )
    return torch.exp(-ang_vel_error / self.cfg.rewards.tracking_sigma)
```

The `tracking_sigma` parameter controls the reward sharpness—smaller values create steeper gradients.

### Soft Limit Penalties

Joint and torque limit penalties use configurable soft thresholds:

```python
# From legged_robot.py:527-540
def _reward_dof_pos_limits(self):
    out_of_limits = -(self.simulator.dof_pos - 
                      self.simulator.dof_pos_limits[:, 0]).clip(max=0.)
    out_of_limits += (self.simulator.dof_pos - 
                      self.simulator.dof_pos_limits[:, 1]).clip(min=0.)
    return torch.sum(out_of_limits, dim=1)

def _reward_torque_limits(self):
    return torch.sum(
        (torch.abs(self.simulator.torques) - 
         self.torque_limits * self.cfg.rewards.soft_torque_limit).clip(min=0.),
        dim=1
    )
```

### Conditional Rewards

Some rewards apply only under specific conditions (e.g., when velocity commands are zero):

```python
# From legged_robot.py:566-578
def _reward_dof_vel_stand_still(self):
    return (
        torch.sum(torch.abs(self.simulator.dof_vel), dim=1) *
        (torch.norm(self.commands[:, :3], dim=1) < 0.1)
    )

def _reward_feet_contact_stand_still(self):
    contacts = self.simulator.link_contact_forces[:, 
                   self.simulator.feet_contact_indices, 2] > 0.1
    full_contact = torch.sum(1. * contacts, dim=1) == len(
        self.simulator.feet_contact_indices
    )
    return 1.0 * full_contact * (torch.norm(self.commands[:, :3], dim=1) < 0.1)
```

**Sources:** [legged_gym/envs/base/legged_robot.py:542-578]()

---

## Adding Custom Reward Functions

To add a new reward component:

### Step 1: Add Scale to Configuration

Add the reward scale to the `scales` class in your environment config:

```python
class YourEnvCfg(LeggedRobotCfg):
    class rewards(LeggedRobotCfg.rewards):
        class scales(LeggedRobotCfg.rewards.scales):
            # Existing rewards...
            my_custom_reward = 0.5  # Your new reward
```

### Step 2: Implement Reward Function

Add a method prefixed with `_reward_` to your environment class:

```python
class YourEnv(LeggedRobot):
    def _reward_my_custom_reward(self):
        """
        Custom reward implementation.
        
        Returns:
            torch.Tensor: Reward values for all environments (shape: num_envs)
        """
        # Example: penalize large base accelerations
        base_acc = (self.simulator.base_lin_vel - 
                    self.simulator.last_base_lin_vel) / self.dt
        return torch.sum(torch.square(base_acc), dim=1)
```

### Step 3: (Optional) Add Reward Parameters

If your reward needs tuning parameters, add them to the `rewards` class:

```python
class YourEnvCfg(LeggedRobotCfg):
    class rewards(LeggedRobotCfg.rewards):
        my_reward_threshold = 0.5  # Custom parameter
        
        class scales(LeggedRobotCfg.rewards.scales):
            my_custom_reward = 0.5
```

Access in your reward function:

```python
def _reward_my_custom_reward(self):
    threshold = self.cfg.rewards.my_reward_threshold
    # ... use threshold in reward computation
```

The reward system will automatically discover and call your function at each timestep.

**Sources:** [legged_gym/envs/base/legged_robot.py:419-442]()

---

## Environment-Specific Configurations

Different robot platforms and RL methods override the base reward configuration:

### GO2 Walk These Ways Example

The GO2WTW configuration demonstrates a comprehensive reward scheme with 15 active components:

```mermaid
graph LR
    BaseScales["LeggedRobotCfg.rewards.scales<br/>(mostly zeros)"]
    WTWScales["GO2WTWCfg.rewards.scales"]
    
    BaseScales -->|inherits| WTWScales
    
    WTWScales --> Limits["Limitation Rewards<br/>dof_pos_limits: -10.0<br/>collision: -1.0"]
    WTWScales --> Track["Command Tracking<br/>tracking_lin_vel: 1.0<br/>tracking_ang_vel: 0.5<br/>tracking_base_height: 0.6<br/>tracking_orientation: 0.6<br/>tracking_foot_clearance: 0.9<br/>quad_periodic_gait: 1.5"]
    WTWScales --> Smooth["Smoothness<br/>lin_vel_z: -0.5<br/>ang_vel_xy: -0.05<br/>dof_vel: -5e-4<br/>dof_acc: -2e-7<br/>action_rate: -0.01<br/>action_smoothness: -0.01<br/>torques: -2e-4<br/>foot_landing_vel: -0.1<br/>hip_pos: -1.0"]
```

Configuration excerpt:

```python
# From go2_wtw_config.py:26-55
class rewards(LeggedRobotCfg.rewards):
    only_positive_rewards = True
    
    class scales(LeggedRobotCfg.rewards.scales):
        # Limitation
        dof_pos_limits = -10.0
        collision = -1.0
        
        # Command tracking
        tracking_lin_vel = 1.0
        tracking_ang_vel = 0.5
        tracking_base_height = 0.6
        tracking_orientation = 0.6
        tracking_foot_clearance = 0.9
        quad_periodic_gait = 1.5
        
        # Smooth
        lin_vel_z = -0.5
        ang_vel_xy = -0.05
        dof_vel = -5.e-4
        dof_acc = -2.e-7
        action_rate = -0.01
        action_smoothness = -0.01
        torques = -2.e-4
        foot_landing_vel = -0.1
        hip_pos = -1.0
```

**Note:** GO2WTW implements custom reward functions like `_reward_quad_periodic_gait()`, `_reward_hip_pos()`, and `_reward_tracking_base_height()` that override or extend the base implementations.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:26-55](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:472-519]()

---

## Periodic Gait Reward Framework

The GO2WTW environment demonstrates advanced reward configuration with the periodic gait framework:

### Periodic Framework Configuration

```python
# From go2_wtw_config.py:56-73
class periodic_reward_framework:
    gait_function_type = "step"  # or "smooth"
    kappa = 20
    b_swing = 0.5
    
    # Gait phase offsets for each foot (FL, FR, RL, RR)
    theta_fl_list = [0.0, 0.0, 0.5, 0.0]  # trot, pronk, pace, bound
    theta_fr_list = [0.5, 0.0, 0.0, 0.0]
    theta_rl_list = [0.5, 0.0, 0.5, 0.5]
    theta_rr_list = [0.0, 0.0, 0.0, 0.5]

class behavior_params_range:
    resampling_time = 5.0
    gait_period_range = [0.3, 0.6]
    foot_clearance_target_range = [0.04, 0.12]
    base_height_target_range = [0.2, 0.34]
    pitch_target_range = [-0.3, 0.3]
```

This framework enables:
- Phase-based contact/swing expectations for each foot
- Curriculum learning over gait types (trot → pronk/pace/bound)
- Behavior parameter randomization and curriculum

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:56-73]()

---

## Reward Logging and Monitoring

During training, individual reward components are tracked and logged:

```python
# From legged_robot.py:128-142
def reset_idx(self, env_ids):
    # ... reset logic ...
    
    # Fill extras with per-component reward averages
    self.extras["episode"] = {}
    for key in self.episode_sums.keys():
        self.extras["episode"]['rew_' + key] = torch.mean(
            self.episode_sums[key][env_ids]
        ) / self.max_episode_length_s
        self.episode_sums[key][env_ids] = 0.
```

These logged values appear in TensorBoard/Wandb as:
- `rew_tracking_lin_vel`
- `rew_tracking_ang_vel`
- `rew_collision`
- `rew_dof_vel`
- etc.

This per-component tracking enables fine-tuning reward scales based on which behaviors are under/over-emphasized during training.

**Sources:** [legged_gym/envs/base/legged_robot.py:128-142]()

---

## Summary

The reward configuration system provides:

1. **Modular Design**: 17+ independent reward components that can be individually enabled/disabled
2. **Automatic Discovery**: Reflection-based function discovery using `_reward_*` naming convention
3. **Hierarchical Configuration**: Environment-specific configs override base defaults
4. **Per-Component Logging**: Automatic tracking of individual reward contributions
5. **Flexible Clipping**: Optional positive-only reward mode via `only_positive_rewards`
6. **Extensibility**: Simple three-step process to add custom rewards

The system balances ease of use (automatic discovery, sensible defaults) with flexibility (custom implementations, extensive parameters) to support diverse locomotion behaviors across different robot platforms and RL methods.

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



This page is an index for the utility modules under `legged_gym/utils/` and the Warp-based sensor subsystem under `legged_gym/warp/`. It describes the purpose of each module, what it exports, and how it fits into the overall training and inference pipeline.

- For detailed coverage of terrain generation, see [Terrain Generation](#8.1).
- For detailed coverage of the depth camera system, see [Depth Camera System](#8.2).
- For the Task Registry's role in environment creation, see [Task Registry](#2.3).
- For Policy Exporters, see [Policy Export](#6.3).

---

## Module Overview

All public utility symbols are re-exported through [legged_gym/utils/\_\_init\_\_.py]() so that consumers import from a single location:

```python
from legged_gym.utils import task_registry, get_args, Logger, QuadLogger
```

**Module map:**

```mermaid
graph TD
    subgraph "legged_gym/utils/"
        init["__init__.py\n(re-exports all)"]
        helpers["helpers.py\nget_args, class_to_dict,\nPolicyExporter variants"]
        registry["task_registry.py\nTaskRegistry / task_registry"]
        logger["logger.py\nLogger / QuadLogger"]
        mathutils["math_utils.py\nquaternion & random ops"]
        terrain["terrain.py\nTerrain"]
        terrain_utils["terrain_utils.py\nSubTerrain + terrain fns"]
    end
    subgraph "legged_gym/warp/"
        warpcam["warp_cam.py\nWarpCam"]
        kernels["warp_kernels/warp_camera_kernels.py\nDepthCameraWarpKernels"]
    end

    init --> helpers
    init --> registry
    init --> logger
    init --> mathutils
    terrain --> terrain_utils
    warpcam --> kernels
```

Sources: [legged_gym/utils/\_\_init\_\_.py]()

---

## terrain.py — Terrain Generator

`Terrain` is the top-level class that builds the complete height field or triangle mesh used by simulators. It is instantiated by each simulator backend when the terrain mesh type is `heightfield` or `trimesh`.

**Key attributes set during `__init__`:**

| Attribute | Type | Description |
|---|---|---|
| `height_field_raw` | `np.ndarray[int16]` | 2-D array of raw height samples |
| `env_origins` | `np.ndarray[float, (rows,cols,3)]` | World-space spawn origin for each sub-terrain cell |
| `terrain_meshes` | `list[trimesh.Trimesh]` | Per-cell meshes (trimesh mode only) |
| `terrain_mesh` | `trimesh.Trimesh` | Concatenated final mesh |
| `heightsamples` | alias for `height_field_raw` | Used by simulator backends |

**Generation mode selection:**

```mermaid
flowchart TD
    A["Terrain.__init__()"] --> B{"cfg.curriculum?"}
    B -->|"True"| C["curiculum()"]
    B -->|"False"| D{"cfg.selected?"}
    D -->|"True"| E["selected_terrain()"]
    D -->|"False"| F["randomized_terrain()"]
    C --> G["make_terrain(choice, difficulty)"]
    E --> H["eval(terrain_type)(terrain, **kwargs)"]
    F --> G
    G --> I["add_terrain_to_map(terrain, i, j)"]
```

In `curiculum()` mode, row index encodes difficulty (0 → 1) and column index encodes terrain type. In `randomized_terrain()` mode, both are sampled randomly per cell.

`make_terrain()` selects a primitive terrain function based on a `choice` value compared against cumulative `terrain_proportions`. The supported types are listed in [Terrain Generation](#8.1).

After building all sub-terrain cells, `_add_terrain_border()` appends a solid border mesh around the perimeter to prevent robots from falling out of bounds.

Sources: [legged_gym/utils/terrain.py:37-243]()

---

## terrain_utils.py — Terrain Primitives

Provides `SubTerrain` and the procedural functions called by `Terrain.make_terrain()`.

### SubTerrain

`SubTerrain` is a container for a single grid cell. Every terrain function receives one and writes into it.

| Field | Type | Description |
|---|---|---|
| `height_field_raw` | `np.ndarray[int16, (width, length)]` | Integer height samples |
| `terrain_mesh` | `trimesh.Trimesh` | Mesh for this cell (trimesh mode) |
| `horizontal_scale` | `float` | Meters per pixel |
| `vertical_scale` | `float` | Meters per height unit |

### Heightfield / Trimesh Terrain Functions

Each function accepts a `SubTerrain`, writes `height_field_raw`, and — when `terrain_type == "trimesh"` — also writes `terrain_mesh`.

| Function | Description |
|---|---|
| `random_uniform_terrain` | Random noise, bilinear-interpolated from downsampled grid |
| `pyramid_sloped_terrain` | Inward or outward slope with flat center platform |
| `pyramid_stairs_terrain` | Pyramid stair pattern, calls mesh builders for trimesh mode |
| `discrete_obstacles_terrain` | Random rectangular blocks at discrete heights |
| `stepping_stones_terrain` | Grid of stones with deep pits between |
| `gap_terrain` | Flat ground with a gap ring around center platform |
| `pit_terrain` | Sunken pit at center |
| `wave_terrain` | Sinusoidal wave pattern |

### Trimesh Mesh Builders

Used when `terrain_type == "trimesh"`. They produce watertight meshes without going through the heightfield:

| Function | Produces |
|---|---|
| `mesh_pyramid_stairs_terrain` | Rising stair boxes around a center platform |
| `mesh_inverted_pyramid_stairs_terrain` | Descending (inverted) stair boxes |
| `mesh_gap_terrain` | Flat ground with rectangular gap around platform |
| `mesh_pit_terrain` | Flat ground with sunken pit at center |
| `make_border` | Four box meshes forming a rectangular border ring |
| `convert_heightfield_to_trimesh` | Converts raw `int16` height array to vertex/triangle arrays |

Sources: [legged_gym/utils/terrain_utils.py:1-578]()

---

## math_utils.py — Math Helpers

All functions in `legged_gym/utils/math_utils.py` are decorated with `@torch.jit.script` for use inside compiled RL loops. They are star-imported into `legged_gym/utils/__init__.py`.

| Function | Inputs | Output | Description |
|---|---|---|---|
| `normalize` | `x: Tensor` | `Tensor` | L2-normalize along last dim |
| `quat_mul` | `a, b: Tensor[...,4]` | `Tensor[...,4]` | Hamilton quaternion product |
| `quat_apply` | `a: Tensor[...,4], b: Tensor[...,3]` | `Tensor[...,3]` | Rotate vector by quaternion |
| `quat_apply_yaw` | `quat, vec` | `Tensor` | Rotate by yaw component only |
| `quat_rotate_inverse` | `q: Tensor[...,4], v: Tensor[...,3]` | `Tensor[...,3]` | Inverse quaternion rotation |
| `get_euler_xyz` | `q: Tensor[N,4]` | `Tensor[N,3]` | Roll/pitch/yaw from quaternion |
| `quat_from_euler_xyz` | `roll, pitch, yaw` | `Tensor[...,4]` | Quaternion from Euler angles |
| `wrap_to_pi` | `angles: Tensor` | `Tensor` | Wrap to `[-π, π]` |
| `torch_rand_float` | `lower, upper, shape, device` | `Tensor` | Uniform random float tensor |
| `torch_rand_sqrt_float` | `lower, upper, shape, device` | `Tensor` | Square-root-distributed random tensor |
| `copysign` | `a: float, b: Tensor` | `Tensor` | Apply sign of `b` to `abs(a)` |

These functions are called extensively by both simulator backends and environment classes. For example, `quat_rotate_inverse` is used in `IsaacGymSimulator.post_physics_step()` to express base velocity in the body frame.

Sources: [legged_gym/utils/math_utils.py:1-125]()

---

## logger.py — Logging

Two classes support data collection during inference (`play.py`) and reward analysis.

### Logger

`Logger` tracks time-series state data and per-episode reward sums.

| Method | Description |
|---|---|
| `log_state(key, value)` | Append a scalar to `state_log[key]` |
| `log_states(dict)` | Batch-call `log_state` |
| `log_rewards(dict, num_episodes)` | Accumulate reward entries whose key contains `"rew"` |
| `plot_states()` | Spawn a subprocess that renders a 3×3 matplotlib figure to `./plot.png` |
| `print_rewards()` | Print mean reward per episode to stdout |
| `reset()` | Clear both logs |

The `_plot()` method renders nine subplots: base velocity (x, y, yaw, z), DOF position and velocity, contact forces, torque, and torque–velocity curves.

### QuadLogger

`QuadLogger` extends `Logger` with:

- `save_data_to_xlsx()` — writes all state log columns to an Excel file using `xlsxwriter`. The output path is hard-coded to `EXCEL_FILENAME` [legged_gym/utils/logger.py:19]().
- `_plot()` override — renders a 3×4 grid with quadruped-specific panels: base velocity (x, y, yaw), four per-leg expected contact force traces (`exp_C_frc_fl/fr/rl/rr`), and four per-leg vertical contact force traces.

Sources: [legged_gym/utils/logger.py:1-301]()

---

## task_registry.py — Task Registry

`TaskRegistry` is a singleton that maps string task names to environment class + config pairs. It is described in detail in [Task Registry](#2.3); the summary here focuses on the class structure.

```mermaid
classDiagram
    class TaskRegistry {
        +task_classes: dict
        +env_cfgs: dict
        +train_cfgs: dict
        +register(name, task_class, env_cfg, train_cfg)
        +get_task_class(name) VecEnv
        +get_cfgs(name) Tuple
        +make_env(name, args, env_cfg) Tuple
        +make_alg_runner(env, name, args, train_cfg, log_root) Tuple
    }
```

The module-level `task_registry = TaskRegistry()` singleton is imported by `legged_gym/envs/__init__.py` to register every environment, and by `train.py` and `play.py` as the single entry point for environment construction.

`make_alg_runner` uses `runner_registry.get_runner_class(train_cfg.runner_class_name)` to instantiate the correct PPO runner variant (base, TS, EE, DreamWaQ, CTS).

Sources: [legged_gym/utils/task_registry.py:1-135]()

---

## WarpCam — GPU Depth Camera

`WarpCam` lives in `legged_gym/warp/warp_cam.py` and is instantiated by `IsaacGymSimulator` when `cfg.sensor.use_warp` is `True`. It manages camera intrinsic parameters and launches Warp ray-tracing kernels via CUDA graph capture.

**Relationship between classes:**

```mermaid
classDiagram
    class WarpCam {
        +cfg
        +K_inv: wp.mat44
        +far_plane: float
        +calculate_depth: bool
        +graph: wp.Graph
        +initialize_camera_matrices()
        +init_tensors()
        +create_render_graph_depth_range()
        +create_render_graph_pointcloud()
        +update() Tensor
        +reset(env_ids, value)
    }
    class DepthCameraWarpKernels {
        <<static>>
        +draw_optimized_kernel_depth_range()
        +draw_optimized_kernel_depth_range_segmentation()
        +draw_optimized_kernel_pointcloud()
        +draw_optimized_kernel_pointcloud_segmentation()
        +draw_optimized_kernel_normal_faceID()
    }
    WarpCam --> DepthCameraWarpKernels : "launches kernels"
```

### Camera Intrinsics

`WarpCam.initialize_camera_matrices()` builds a 4×4 matrix `K` from the configured `horizontal_fov_deg` and image `resolution`, then computes `K_inv = wp.inverse(K)`. The matrix accounts for the axis convention difference between Warp (Z-forward) and IsaacGym (X-forward) by swapping rows. `K_inv` is passed directly to every kernel call.

### Render Graph Capture

On the first call to `update()`, the system captures all kernel launches into a Warp CUDA graph (via `wp.capture_begin` / `wp.capture_end`). Subsequent calls replay the graph with `wp.capture_launch`, avoiding CPU-side Python overhead per step.

### Kernel Selection

| Mode | Kernel |
|---|---|
| Depth / range, no segmentation | `draw_optimized_kernel_depth_range` |
| Depth / range + segmentation | `draw_optimized_kernel_depth_range_segmentation` |
| Point cloud, no segmentation | `draw_optimized_kernel_pointcloud` |
| Point cloud + segmentation | `draw_optimized_kernel_pointcloud_segmentation` |
| Surface normals | `draw_optimized_kernel_normal_faceID` |

The `calculate_depth` flag inside `draw_optimized_kernel_depth_range` determines whether the output is the true depth (projection onto principal axis) or the raw ray travel distance (range).

Sources: [legged_gym/warp/warp_cam.py:1-227](), [legged_gym/warp/warp_kernels/warp_camera_kernels.py:1-290]()

---

## helpers.py — CLI and Export Utilities

`legged_gym/utils/helpers.py` provides general-purpose functions used by `train.py` and `play.py`. Its exports (from [legged_gym/utils/\_\_init\_\_.py:1-5]()) are:

| Symbol | Description |
|---|---|
| `get_args()` | Parses CLI arguments (`--task`, `--headless`, `--num_envs`, `--resume`, etc.) |
| `class_to_dict(cls)` | Recursively converts a config class to a plain `dict` |
| `update_class_from_dict(cls, d)` | Applies a `dict` of overrides to a config class |
| `get_load_path(root, load_run, checkpoint)` | Resolves a model checkpoint path from a log directory |
| `get_load_path_ee(...)` | Resolves separate model + estimator paths for EE runner |
| `set_seed(seed)` | Sets PyTorch and NumPy random seeds |
| `PolicyExporter` | Exports base actor-critic to TorchScript |
| `PolicyExporterTS` | Exports teacher-student policy (history encoder + actor) |
| `PolicyExporterEE` | Exports explicit-estimator policy |
| `PolicyExporterWaQ` | Exports DreamWaQ / Walk-these-Ways policy |

For full `PolicyExporter` documentation, see [Policy Export](#6.3).

---

## Dependency Flow

The diagram below shows how the utility modules are consumed by the rest of the framework:

```mermaid
graph LR
    subgraph "entry points"
        train["train.py"]
        play["play.py"]
    end

    subgraph "legged_gym/utils/"
        helpers["helpers.py"]
        registry["task_registry.py"]
        logger["logger.py"]
        mathutils["math_utils.py"]
        terrain["terrain.py"]
    end

    subgraph "legged_gym/warp/"
        warpcam["warp_cam.py"]
    end

    subgraph "simulator backends"
        igym["isaacgym_simulator.py"]
        genesis["genesis_simulator.py"]
        isaaclab["isaaclab_simulator.py"]
    end

    train --> helpers
    train --> registry
    play --> helpers
    play --> registry
    play --> logger

    registry --> helpers

    igym --> terrain
    igym --> mathutils
    igym --> warpcam
    genesis --> terrain
    genesis --> mathutils
    isaaclab --> terrain
    isaaclab --> mathutils
```

Sources: [legged_gym/utils/\_\_init\_\_.py](), [legged_gym/simulator/isaacgym_simulator.py:1-14](), [legged_gym/scripts/train.py:1-7]()

---

# Page: Helper Functions

# Helper Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



## Purpose and Scope

This page documents the utility functions and helper classes provided in [legged_gym/utils/helpers.py](), which support configuration management, checkpoint loading, random seeding, argument parsing, and policy export across the LeggedGym-Ex framework. These utilities are used throughout the training pipeline, from initialization to deployment.

For information about the overall training pipeline, see [Training Pipeline](#5.1). For policy deployment workflows, see [Policy Export](#5.3).

---

## Overview

The helpers module provides five categories of utilities:

| Category | Functions/Classes | Primary Use Cases |
|----------|------------------|-------------------|
| **Configuration Management** | `class_to_dict`, `update_class_from_dict`, `update_cfg_from_args` | Converting config classes to dictionaries, applying command-line overrides |
| **Checkpoint Loading** | `get_load_path`, `get_load_path_ee` | Loading trained models for evaluation or resuming training |
| **Random Seeding** | `set_seed` | Ensuring reproducible experiments |
| **Argument Parsing** | `get_args` | Parsing command-line arguments for train/play scripts |
| **Policy Export** | `PolicyExporter`, `PolicyExporterTS`, `PolicyExporterEE`, `PolicyExporterWaQ`, `PolicyExporterLSTM` | Converting trained models to TorchScript/ONNX for deployment |

**Sources:** [legged_gym/utils/helpers.py:1-355]()

---

## Configuration Management

### Class-Dictionary Conversion

The framework uses configuration classes (e.g., `LeggedRobotCfg`, `LeggedRobotCfgPPO`) to define parameters. Helper functions convert between class objects and dictionaries for serialization and dynamic updates.

#### Function: `class_to_dict`

```mermaid
graph LR
    ConfigClass["Config Class Object<br/>(e.g., LeggedRobotCfg)"]
    ClassToDict["class_to_dict()"]
    Dictionary["Python Dictionary<br/>{key: value}"]
    
    ConfigClass -->|"Recursively extract<br/>non-private attributes"| ClassToDict
    ClassToDict --> Dictionary
    
    Note["Skips attributes<br/>starting with '_'"]
    ClassToDict -.-> Note
```

**Behavior:**
- Recursively traverses object attributes using `dir(obj)` and `getattr()`
- Skips private attributes (those starting with `_`)
- Handles nested objects and lists by recursive conversion
- Returns a plain dictionary representation

**Sources:** [legged_gym/utils/helpers.py:10-25]()

#### Function: `update_class_from_dict`

```mermaid
graph LR
    Dictionary["Dictionary<br/>(updated params)"]
    UpdateFunc["update_class_from_dict()"]
    ConfigClass["Config Class Object<br/>(modified in-place)"]
    
    Dictionary --> UpdateFunc
    UpdateFunc -->|"setattr() for<br/>each key-value"| ConfigClass
    
    Nested["Nested class<br/>attributes"]
    UpdateFunc -->|"Recursive update<br/>for type objects"| Nested
```

**Behavior:**
- Iterates through dictionary items and uses `setattr()` to update object attributes
- Detects nested class types using `isinstance(attr, type)` and recursively updates them
- Modifies the object in-place (no return value)

**Usage Example:**
```python
# Typical usage in task_registry.py
env_cfg_dict = class_to_dict(env_cfg)
# ... modify dict from YAML config ...
update_class_from_dict(env_cfg, env_cfg_dict)
```

**Sources:** [legged_gym/utils/helpers.py:27-34]()

### Command-Line Argument Override

#### Function: `update_cfg_from_args`

This function applies command-line arguments to configuration objects, allowing users to override settings without modifying config files.

**Supported Overrides:**

| Argument | Target Config | Attribute Path |
|----------|---------------|----------------|
| `--num_envs` | `env_cfg` | `env.num_envs` |
| `--debug` | `env_cfg` | `env.debug` |
| `--motion_file` | `env_cfg` | `env.motion_file` |
| `--max_iterations` | `cfg_train` | `runner.max_iterations` |
| `--resume` | `cfg_train` | `runner.resume` |
| `--sync_wandb` | `cfg_train` | `runner.sync_wandb` |
| `--ckpt` | `cfg_train` | `runner.checkpoint` |
| `--load_run` | `cfg_train` | `runner.load_run` |

**Sources:** [legged_gym/utils/helpers.py:102-139]()

---

## Checkpoint Loading

### Standard Checkpoint Loading: `get_load_path`

Locates and returns the path to a saved model checkpoint in the logs directory.

```mermaid
graph TD
    Root["logs/task_name/"]
    Runs["List all run directories"]
    Sort["Sort runs alphabetically"]
    Filter["Remove 'exported' folder"]
    
    Root --> Runs
    Runs --> Sort
    Sort --> Filter
    
    LoadRun{load_run parameter}
    LoadRun -->|"-1 (default)"| LastRun["Use last run"]
    LoadRun -->|"run_name"| SpecificRun["Use specified run"]
    
    Filter --> LoadRun
    
    Checkpoint{checkpoint parameter}
    Checkpoint -->|"-1 (default)"| Latest["Find latest model_*.pt<br/>by lexicographic sort"]
    Checkpoint -->|"N"| Specific["Use model_N.pt"]
    
    LastRun --> Checkpoint
    SpecificRun --> Checkpoint
    
    Latest --> Path["Return full path"]
    Specific --> Path
```

**Parameters:**
- `root` (str): Base directory (e.g., `logs/go2_wtw/`)
- `load_run` (int/str): `-1` for latest run, or specific run name
- `checkpoint` (int): `-1` for latest checkpoint, or iteration number

**Return Value:**
- Full path to checkpoint file (e.g., `logs/go2_wtw/May01_12-34-56/model_5000.pt`)

**Sources:** [legged_gym/utils/helpers.py:48-70]()

### Explicit Estimator Checkpoint Loading: `get_load_path_ee`

Specialized version for environments using explicit estimators, which save both actor and estimator networks.

```mermaid
graph TD
    Root["logs/task_name/"]
    
    FindRun["Find run directory<br/>(same logic as get_load_path)"]
    Root --> FindRun
    
    FindModels["Find model_*.pt files"]
    FindEstimators["Find estimator_*.pt files"]
    
    FindRun --> FindModels
    FindRun --> FindEstimators
    
    SortModels["Sort and select"]
    SortEstimators["Sort and select"]
    
    FindModels --> SortModels
    FindEstimators --> SortEstimators
    
    ActorPath["Actor checkpoint path"]
    EstimatorPath["Estimator checkpoint path"]
    
    SortModels --> ActorPath
    SortEstimators --> EstimatorPath
    
    Return["Return tuple:<br/>(actor_path, estimator_path)"]
    ActorPath --> Return
    EstimatorPath --> Return
```

**Differences from `get_load_path`:**
- Returns a tuple of two paths: `(actor_load_path, estimator_load_path)`
- Looks for both `model_*.pt` and `estimator_*.pt` files
- Both files share the same iteration number

**Return Value:**
```python
(
    "logs/go2_ee/May01_12-34-56/model_5000.pt",
    "logs/go2_ee/May01_12-34-56/estimator_5000.pt"
)
```

**Sources:** [legged_gym/utils/helpers.py:72-100]()

---

## Random Seeding

### Function: `set_seed`

Ensures reproducible experiments by setting random seeds across multiple libraries.

```mermaid
graph TD
    Input{seed parameter}
    Input -->|"-1"| Random["Generate random seed<br/>from np.random.randint(0, 10000)"]
    Input -->|"N >= 0"| UseSeed["Use provided seed"]
    
    Random --> SetSeeds["Set seeds across libraries"]
    UseSeed --> SetSeeds
    
    SetSeeds --> Python["random.seed(seed)"]
    SetSeeds --> Numpy["np.random.seed(seed)"]
    SetSeeds --> Torch["torch.manual_seed(seed)"]
    SetSeeds --> CudaSingle["torch.cuda.manual_seed(seed)"]
    SetSeeds --> CudaAll["torch.cuda.manual_seed_all(seed)"]
    SetSeeds --> HashSeed["os.environ['PYTHONHASHSEED'] = str(seed)"]
```

**Libraries Affected:**
1. **Python `random`**: Standard library RNG
2. **NumPy**: Array operations
3. **PyTorch CPU**: CPU tensor operations
4. **PyTorch CUDA**: GPU tensor operations (single device)
5. **PyTorch CUDA All**: All GPU devices
6. **Python Hash Seed**: Dictionary/set iteration order

**Usage:**
```python
# Typical usage in train scripts
set_seed(args.seed)  # or set_seed(-1) for random seed
```

**Sources:** [legged_gym/utils/helpers.py:36-46]()

---

## Argument Parsing

### Function: `get_args`

Parses command-line arguments for training and evaluation scripts using `argparse`.

**Argument Categories:**

| Category | Arguments | Description |
|----------|-----------|-------------|
| **Task Selection** | `--task` | Task name (e.g., `go2`, `go2_wtw`, `tron1_pf_ee`) |
| **Execution Mode** | `--headless`, `--cpu` | Disable visualization, use CPU instead of GPU |
| **Training Control** | `--num_envs`, `--max_iterations`, `--resume` | Environment count, iteration limit, resume training |
| **Checkpoint** | `--load_run`, `--ckpt` | Specify run and checkpoint to load |
| **Monitoring** | `--sync_wandb` | Enable Weights & Biases logging |
| **Export** | `--export_onnx` | Export policy to ONNX format |
| **Debugging** | `--debug` | Enable debug mode |
| **Joystick Control** | `--use_joystick`, `--joystick_type` | Enable joystick, specify type (xbox/switch) |
| **Visualization** | `--follow_robot` | Camera follows robot during play |
| **Motion File** | `--motion_file` | Path to reference motion file |

**Default Values:**
- `task`: `'go2'`
- `headless`: `False` (visualization enabled)
- `cpu`: `False` (use CUDA)
- `num_envs`: `None` (use config default, typically 4096)
- `ckpt`: `-1` (latest checkpoint)
- `joystick_type`: `'xbox'`

**Sources:** [legged_gym/utils/helpers.py:141-166]()

---

## Policy Export Classes

Policy exporters convert trained `ActorCritic` models into deployment-ready formats (TorchScript and ONNX) for use on real robots or in evaluation environments.

### Exporter Architecture

```mermaid
graph TB
    subgraph "Actor-Critic Variants"
        AC["ActorCritic<br/>(Standard)"]
        ACTS["ActorCriticTS<br/>(Teacher-Student)"]
        ACEE["ActorCriticEE<br/>(Explicit Estimator)"]
        ACWaQ["ActorCriticDreamWaQ"]
        ACLSTM["ActorCritic with LSTM"]
    end
    
    subgraph "Policy Exporters"
        PE["PolicyExporter"]
        PETS["PolicyExporterTS"]
        PEEE["PolicyExporterEE"]
        PEWaQ["PolicyExporterWaQ"]
        PELSTM["PolicyExporterLSTM"]
    end
    
    subgraph "Export Formats"
        TS["TorchScript .pt"]
        ONNX["ONNX .onnx"]
    end
    
    AC --> PE
    ACTS --> PETS
    ACEE --> PEEE
    ACWaQ --> PEWaQ
    ACLSTM --> PELSTM
    
    PE --> TS
    PETS --> TS
    PEEE --> TS
    PEWaQ --> TS
    PELSTM --> TS
    
    PE -.optional.-> ONNX
    PETS -.optional.-> ONNX
    PEEE -.optional.-> ONNX
    PEWaQ -.optional.-> ONNX
```

**Sources:** [legged_gym/utils/helpers.py:180-353]()

### Standard Policy Exporter: `PolicyExporter`

Exports basic actor networks without history encoding or state estimation.

**Architecture:**
```python
class PolicyExporter(torch.nn.Module):
    def __init__(self, actor_critic):
        self.actor = copy.deepcopy(actor_critic.actor)
    
    def forward(self, obs):
        return self.actor(obs)
```

**Input/Output:**
- Input: Observation vector (`num_observations` dims)
- Output: Action vector (`num_actions` dims)

**File Naming:**
- TorchScript: `{load_run}_ite{checkpoint}.pt`
- ONNX: `{load_run}_ite{checkpoint}.onnx`

**Sources:** [legged_gym/utils/helpers.py:180-209]()

### Teacher-Student Exporter: `PolicyExporterTS`

Exports policies that use history encoders to infer privileged information from observation history.

```mermaid
graph LR
    ObsHistory["obs_history<br/>(num_history_obs dims)"]
    Obs["obs<br/>(num_observations dims)"]
    
    Encoder["History Encoder<br/>(self.encoder)"]
    
    ObsHistory --> Encoder
    Encoder -->|"latent"| Concat["Concatenate"]
    Obs --> Concat
    
    Concat -->|"[obs, latent]"| Actor["Actor Network<br/>(self.actor)"]
    Actor --> Actions["actions"]
```

**Components:**
- `self.actor`: Policy network (copied from `actor_critic.actor`)
- `self.encoder`: History encoder (copied from `actor_critic.history_encoder`)

**Forward Pass:**
1. Encode observation history: `latent = encoder(history)`
2. Concatenate with current obs: `x = [obs, latent]`
3. Compute actions: `actions = actor(x)`

**Input/Output:**
- Inputs: `obs` (current), `history` (stacked frames)
- Output: Action vector

**ONNX Export Notes:**
- Two input tensors: `obs_input`, `obs_history_input`
- Requires dummy inputs matching `num_observations` and `num_history_obs`

**Sources:** [legged_gym/utils/helpers.py:210-247]()

### Explicit Estimator Exporter: `PolicyExporterEE`

Exports policies with concurrent state estimators that predict privileged information.

```mermaid
graph LR
    ObsHistory["obs_history<br/>(num_estimator_features dims)"]
    
    Estimator["State Estimator<br/>(self.estimator)"]
    
    ObsHistory --> Estimator
    Estimator -->|"estimated_state"| Concat["Concatenate"]
    ObsHistory --> Concat
    
    Concat -->|"[obs_history, estimated_state]"| Actor["Actor Network<br/>(self.actor)"]
    Actor --> Actions["actions"]
```

**Components:**
- `self.actor`: Policy network
- `self.estimator`: State estimation network (predicts 24-dim labels: lin_vel, contacts, foot positions)

**Forward Pass:**
1. Estimate privileged state: `estimated_state = estimator(obs_history)`
2. Concatenate with observation history: `x = [obs_history, estimated_state]`
3. Compute actions: `actions = actor(x)`

**Input/Output:**
- Input: `obs_history` (stacked proprioceptive observations)
- Output: Action vector

**Key Difference from TS:**
- EE uses explicit state prediction (supervised learning on 24 labels)
- TS uses latent encoding (unsupervised representation learning)

**Sources:** [legged_gym/utils/helpers.py:249-285]()

### DreamWaQ Exporter: `PolicyExporterWaQ`

Exports policies using VAE-based terrain imagination for robustness.

```mermaid
graph LR
    ObsHistory["obs_history"]
    Obs["obs"]
    
    VAE["VAE<br/>(self.vae)"]
    
    ObsHistory --> VAE
    VAE -->|"vae_out<br/>(terrain imagination)"| Concat["Concatenate"]
    Obs --> Concat
    
    Concat -->|"[obs, vae_out]"| Actor["Actor Network<br/>(self.actor)"]
    Actor --> Actions["actions"]
```

**Components:**
- `self.actor`: Policy network
- `self.vae`: Variational autoencoder for terrain representation

**Forward Pass:**
1. Infer terrain representation: `vae_out = vae.inference(obs_history)`
2. Concatenate with current obs: `x = [obs, vae_out]`
3. Compute actions: `actions = actor(x)`

**Input/Output:**
- Inputs: `obs` (current), `obs_history` (stacked frames)
- Output: Action vector

**Sources:** [legged_gym/utils/helpers.py:287-324]()

### LSTM Exporter: `PolicyExporterLSTM`

Exports recurrent policies with stateful LSTM memory.

```mermaid
graph LR
    Input["obs<br/>(single frame)"]
    
    LSTM["LSTM Memory<br/>(self.memory)"]
    HiddenState["hidden_state<br/>(buffer)"]
    CellState["cell_state<br/>(buffer)"]
    
    Input --> LSTM
    HiddenState --> LSTM
    CellState --> LSTM
    
    LSTM -->|"out"| Actor["Actor Network<br/>(self.actor)"]
    LSTM -->|"h, c"| Update["Update buffers"]
    
    Update --> HiddenState
    Update --> CellState
    
    Actor --> Actions["actions"]
```

**Unique Features:**
- **Stateful Buffers**: `hidden_state` and `cell_state` persist between forward passes
- **Reset Method**: `reset_memory()` clears LSTM state (exported via `@torch.jit.export`)
- **No Frame Stacking**: LSTM handles temporal dependencies internally

**Forward Pass:**
1. Unsqueeze input: `x.unsqueeze(0)` (add sequence dimension)
2. Pass through LSTM with current state: `out, (h, c) = lstm(x, (hidden, cell))`
3. Update state buffers: `hidden_state[:] = h`, `cell_state[:] = c`
4. Compute actions: `actions = actor(out.squeeze(0))`

**File Naming:**
- Fixed filename: `policy_lstm_1.pt`
- No ONNX export support

**Sources:** [legged_gym/utils/helpers.py:326-353]()

---

## Export Workflow

```mermaid
graph TD
    Train["Training Complete<br/>(model_*.pt saved)"]
    
    Load["Load checkpoint<br/>get_load_path()"]
    
    Train --> Load
    
    SelectExporter{Detect<br/>Actor-Critic Type}
    
    Load --> SelectExporter
    
    SelectExporter -->|"has history_encoder"| TS["PolicyExporterTS"]
    SelectExporter -->|"has estimator"| EE["PolicyExporterEE"]
    SelectExporter -->|"has vae"| WaQ["PolicyExporterWaQ"]
    SelectExporter -->|"has memory_a"| LSTM["PolicyExporterLSTM"]
    SelectExporter -->|"standard"| Standard["PolicyExporter"]
    
    TS --> Export["exporter.export()"]
    EE --> Export
    WaQ --> Export
    LSTM --> Export
    Standard --> Export
    
    Export --> TorchScript["TorchScript .pt<br/>(always generated)"]
    
    ExportONNX{export_onnx flag?}
    Export --> ExportONNX
    
    ExportONNX -->|"True"| ONNX["ONNX .onnx<br/>(optional)"]
    ExportONNX -->|"False"| Skip["Skip ONNX"]
    
    TorchScript --> Deploy["Deploy to robot<br/>or evaluation"]
    ONNX --> Deploy
```

**Usage Example:**
```python
# In play.py or export script
from legged_gym.utils.helpers import PolicyExporterEE, get_load_path_ee

# Load checkpoint
actor_path, estimator_path = get_load_path_ee(log_root)
actor_critic.load_state_dict(torch.load(actor_path))
actor_critic.estimator.load_state_dict(torch.load(estimator_path))

# Export
exporter = PolicyExporterEE(actor_critic)
exporter.export(
    path="logs/exported/",
    env_cfg=env_cfg,
    export_onnx=args.export_onnx,
    train_cfg=train_cfg
)
```

**Sources:** [legged_gym/utils/helpers.py:180-353]()

---

## Integration with Task Registry

The helpers module is called throughout the task registry and training pipeline:

```mermaid
graph TD
    GetArgs["get_args()<br/>Parse CLI arguments"]
    
    SetSeed["set_seed(seed)<br/>Reproducibility"]
    
    GetArgs --> SetSeed
    
    MakeEnv["task_registry.make_env()<br/>Create environment"]
    
    SetSeed --> MakeEnv
    
    UpdateCfg["update_cfg_from_args()<br/>Apply CLI overrides"]
    
    MakeEnv --> UpdateCfg
    
    Train["OnPolicyRunner.learn()<br/>Training loop"]
    
    UpdateCfg --> Train
    
    CheckpointSave["Save model_*.pt<br/>Every 500 iterations"]
    
    Train --> CheckpointSave
    
    Resume{Resume training?}
    
    CheckpointSave --> Resume
    
    Resume -->|"Yes"| GetLoadPath["get_load_path()<br/>Find checkpoint"]
    
    GetLoadPath --> LoadState["Load state_dict"]
    
    LoadState --> Train
    
    Resume -->|"No"| ExportPolicy["Export policy<br/>PolicyExporter variants"]
    
    ExportPolicy --> Deployment["play.py or real robot"]
```

**Sources:** [legged_gym/utils/helpers.py:1-355]()

---

## Summary Table

| Helper | Primary Function | Return Type | Key Use Case |
|--------|-----------------|-------------|--------------|
| `class_to_dict` | Convert config class to dict | `dict` | Serialization, inspection |
| `update_class_from_dict` | Update class from dict | `None` | Config modification |
| `update_cfg_from_args` | Apply CLI args to config | `(env_cfg, cfg_train)` | Command-line overrides |
| `set_seed` | Set random seeds | `None` | Reproducible experiments |
| `get_load_path` | Find model checkpoint | `str` | Load trained policy |
| `get_load_path_ee` | Find EE checkpoints | `(str, str)` | Load policy + estimator |
| `get_args` | Parse CLI arguments | `argparse.Namespace` | Script configuration |
| `PolicyExporter` | Export standard policy | N/A (class) | Vanilla RL deployment |
| `PolicyExporterTS` | Export TS policy | N/A (class) | Teacher-student deployment |
| `PolicyExporterEE` | Export EE policy | N/A (class) | Estimator-based deployment |
| `PolicyExporterWaQ` | Export DreamWaQ policy | N/A (class) | VAE-based deployment |
| `PolicyExporterLSTM` | Export LSTM policy | N/A (class) | Recurrent policy deployment |

---

# Page: Terrain Generation

# Terrain Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



This page covers the terrain generation system: the `Terrain` class, the `SubTerrain` helper, and all terrain-type functions in `terrain_utils`. It explains how a 2D heightfield and/or a triangle mesh are produced from configuration, and how the result is consumed by simulator backends.

For details on how each simulator backend loads the generated terrain into its physics engine, see the simulator pages ([3.1](#3.1), [3.2](#3.2), [3.3](#3.3)). For the configuration parameters that control terrain generation, see the [Environment Configuration](#7.1) reference.

---

## System Overview

The terrain generation system sits between the environment configuration and the simulator abstraction layer. When a simulator backend initializes, it checks `cfg.terrain.mesh_type` and, if non-trivial, instantiates a `Terrain` object. The `Terrain` object computes the full terrain in CPU memory; the simulator backend then uploads the result to its physics engine.

**Diagram: Terrain Generation Data Flow**

```mermaid
flowchart TD
    cfg["LeggedRobotCfg.terrain"]
    T["Terrain.__init__\n(legged_gym/utils/terrain.py)"]
    mode{"Generation mode"}
    curr["Terrain.curiculum()"]
    rand["Terrain.randomized_terrain()"]
    sel["Terrain.selected_terrain()"]
    make["Terrain.make_terrain(choice, difficulty)"]
    sub["SubTerrain\n(terrain_utils.SubTerrain)"]
    hf["height_field_raw\n(np.ndarray, int16)"]
    mesh["terrain_mesh\n(trimesh.Trimesh)"]
    add["Terrain.add_terrain_to_map()"]
    origins["env_origins\n(num_rows x num_cols x 3)"]
    sim["Simulator Backend\n(_create_heightfield / _create_trimesh)"]

    cfg --> T
    T --> mode
    mode -->|"curriculum=True"| curr
    mode -->|"default"| rand
    mode -->|"selected=True"| sel
    curr --> make
    rand --> make
    sel --> sub
    make --> sub
    sub --> hf
    sub --> mesh
    hf --> add
    mesh --> add
    add --> origins
    add --> T
    T --> sim
```

Sources: [legged_gym/utils/terrain.py:37-84](), [legged_gym/simulator/isaacgym_simulator.py:202-215]()

---

## Key Classes

### `Terrain`

Defined in [legged_gym/utils/terrain.py:37-243]().

`Terrain` is the top-level orchestrator. It allocates the full `height_field_raw` array and, for `trimesh` mode, collects all per-tile `trimesh.Trimesh` objects into a single concatenated `terrain_mesh`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `height_field_raw` | `np.ndarray` (int16) | Full heightfield; shape `(tot_rows, tot_cols)`. Integer values scaled by `vertical_scale`. |
| `heightsamples` | alias | Same array, exposed for simulator lookup. |
| `env_origins` | `np.ndarray` | Shape `(num_rows, num_cols, 3)`. World-space XYZ origin of each sub-terrain tile. |
| `terrain_mesh` | `trimesh.Trimesh` | Concatenated mesh of all tiles + border (trimesh mode only). |
| `terrain_meshes` | `list[trimesh.Trimesh]` | Per-tile meshes before concatenation. |

**Constructor logic:**

1. Returns early (`mesh_type in ["none", "plane"]`).
2. Computes pixel dimensions from `horizontal_scale`.
3. Allocates `height_field_raw` with shape `(tot_rows, tot_cols)` where `tot_rows = num_rows * length_per_env_pixels + 2 * border`, etc.
4. Calls one of `curiculum()`, `selected_terrain()`, or `randomized_terrain()`.
5. For `trimesh`: calls `_add_terrain_border()` then concatenates all meshes.

Sources: [legged_gym/utils/terrain.py:37-84]()

---

### `SubTerrain`

Defined in [legged_gym/utils/terrain_utils.py:6-31]().

A single tile of terrain. Every terrain-generation function in `terrain_utils` writes to a `SubTerrain`.

| Attribute | Type | Description |
|-----------|------|-------------|
| `height_field_raw` | `np.ndarray` (int16) | Per-tile heightfield; shape `(width, length)` in pixels. |
| `terrain_mesh` | `trimesh.Trimesh` | Per-tile mesh (populated by trimesh-mode terrain functions). |
| `horizontal_scale` | float | Meters per pixel in X/Y. |
| `vertical_scale` | float | Meters per integer unit in Z. |
| `width`, `length` | int | Tile dimensions in pixels. |

Sources: [legged_gym/utils/terrain_utils.py:6-31]()

---

## Grid Layout

All sub-terrains are arranged on a `num_rows × num_cols` grid. Rows index the **difficulty level** (X axis in the world); columns index the **terrain type** (Y axis in the world).

```mermaid
block-beta
  columns 4
  block:row0["Row 0 (easy)"]:4
    r0c0["Col 0\nType A"]
    r0c1["Col 1\nType B"]
    r0c2["Col 2\nType C"]
    r0c3["Col 3\nType D"]
  end
  block:row1["Row 1"]:4
    r1c0["Col 0\nType A"]
    r1c1["Col 1\nType B"]
    r1c2["Col 2\nType C"]
    r1c3["Col 3\nType D"]
  end
  block:rowN["Row N-1 (hard)"]:4
    rNc0["Col 0\nType A"]
    rNc1["Col 1\nType B"]
    rNc2["Col 2\nType C"]
    rNc3["Col 3\nType D"]
  end
```

**Key geometric parameters** (all in meters):

| Config field | Meaning |
|---|---|
| `terrain_length` | Size of one tile in X (one row) |
| `terrain_width` | Size of one tile in Y (one column) |
| `horizontal_scale` | Meters per heightfield pixel |
| `vertical_scale` | Meters per integer height unit |
| `border_size` | Flat padding surrounding the full grid |
| `num_rows` | Number of difficulty levels |
| `num_cols` | Number of terrain-type columns |

The full heightfield array has shape:

```
tot_rows = num_rows * (terrain_length / horizontal_scale) + 2 * (border_size / horizontal_scale)
tot_cols = num_cols * (terrain_width  / horizontal_scale) + 2 * (border_size / horizontal_scale)
```

Each tile's `env_origin_z` is set to the **maximum height of the central 2 m × 2 m region** of that tile, so robots spawn on top of the terrain [legged_gym/utils/terrain.py:196-203]().

Sources: [legged_gym/utils/terrain.py:43-62](), [legged_gym/utils/terrain.py:185-213]()

---

## Generation Modes

**Diagram: Generation Mode Selection**

```mermaid
flowchart TD
    init["Terrain.__init__"]
    check1{"cfg.curriculum\nand cfg.selected\nboth True?"}
    err["raise ValueError"]
    check2{"cfg.curriculum?"}
    check3{"cfg.selected?"}
    A["Terrain.curiculum()\ndifficulty=i/num_rows\nchoice=j/num_cols+0.001"]
    B["Terrain.selected_terrain()\nall tiles use terrain_kwargs type"]
    C["Terrain.randomized_terrain()\nrandom difficulty in {0.5,0.75,0.9}\nrandom choice in [0,1)"]

    init --> check1
    check1 -->|"Yes"| err
    check1 -->|"No"| check2
    check2 -->|"Yes"| A
    check2 -->|"No"| check3
    check3 -->|"Yes"| B
    check3 -->|"No"| C
```

Sources: [legged_gym/utils/terrain.py:63-73]()

### Curriculum Mode (`curiculum`)

[legged_gym/utils/terrain.py:95-102]()

Iterates `(i, j)` over all tiles. `difficulty = i / num_rows` (0.0 → 1.0 along rows). `choice = j / num_cols + 0.001` (0.001 → 1.001 along cols, wrapping terrain types). Both `difficulty` and `choice` increase monotonically, which means robots in different row bands face consistent difficulty levels. This is the mode used by the terrain curriculum during training.

### Randomized Mode (`randomized_terrain`)

[legged_gym/utils/terrain.py:85-93]()

Each tile independently draws `difficulty` from `{0.5, 0.75, 0.9}` and `choice` uniformly from `[0, 1)`. Used when neither `curriculum` nor `selected` is set.

### Selected Mode (`selected_terrain`)

[legged_gym/utils/terrain.py:104-117]()

All tiles use the same terrain type specified by `cfg.terrain_kwargs['type']`. Useful for evaluation or targeted training on a single terrain type.

---

## Terrain Types

The `make_terrain(choice, difficulty)` method [legged_gym/utils/terrain.py:119-183]() selects the terrain type using cumulative `terrain_proportions`. The `proportions` list is computed as prefix sums of `cfg.terrain_proportions`.

**Diagram: Terrain Type Selection by `choice` and `difficulty`**

```mermaid
flowchart TD
    choice["choice in [0, 1)"]
    P0{"choice < proportions[0]"}
    slope_neg["pyramid_sloped_terrain\nslope = -(difficulty*0.4)\nnegative slope"]
    slope_pos["pyramid_sloped_terrain\nslope = difficulty*0.4\npositive slope"]
    P1{"choice < proportions[1]"}
    uniform["random_uniform_terrain\nmin=-0.05m, max=0.05m"]
    P3{"choice < proportions[3]"}
    P2{"choice < proportions[2]"}
    stairs_down["pyramid_stairs_terrain\nstep_height = -(0.05+0.15*diff)"]
    stairs_up["pyramid_stairs_terrain\nstep_height = 0.05+0.15*diff"]
    P4{"choice < proportions[4]"}
    discrete["discrete_obstacles_terrain\nheight = 0.05+0.15*diff\n20 rects, 1-2m size"]
    P5{"choice < proportions[5]"}
    stones["stepping_stones_terrain\nstone_size = 1.5*(1.05-diff)"]
    P6{"choice < proportions[6]"}
    gap["gap_terrain\ngap_size = 1.0*diff"]
    pit["pit_terrain\ndepth = 0.3*diff"]

    choice --> P0
    P0 -->|"Yes, choice < P0/2"| slope_neg
    P0 -->|"Yes, choice >= P0/2"| slope_pos
    P0 -->|"No"| P1
    P1 -->|"Yes"| uniform
    P1 -->|"No"| P3
    P3 -->|"Yes"| P2
    P2 -->|"Yes"| stairs_down
    P2 -->|"No"| stairs_up
    P3 -->|"No"| P4
    P4 -->|"Yes"| discrete
    P4 -->|"No"| P5
    P5 -->|"Yes"| stones
    P5 -->|"No"| P6
    P6 -->|"Yes"| gap
    P6 -->|"No"| pit
```

Sources: [legged_gym/utils/terrain.py:119-183]()

### Difficulty Scaling Summary

| Terrain type | Parameter scaled by `difficulty` |
|---|---|
| Pyramid slope | `slope = difficulty * 0.4` |
| Pyramid stairs | `step_height = 0.05 + 0.15 * difficulty` |
| Discrete obstacles | `max_height = 0.05 + 0.15 * difficulty` |
| Stepping stones | `stone_size = 1.5 * (1.05 - difficulty)` (harder = smaller stones) |
| Gap | `gap_size = 1.0 * difficulty` |
| Pit | `depth = 0.3 * difficulty` |
| Random uniform | Fixed (min=-0.05 m, max=0.05 m, step=0.005 m) |

Sources: [legged_gym/utils/terrain.py:125-181]()

---

## Terrain Function Reference

All terrain functions in `terrain_utils.py` share the same signature pattern:

```
function(terrain: SubTerrain, ..., terrain_type: str) -> SubTerrain
```

They always fill `terrain.height_field_raw` and, when `terrain_type == "trimesh"`, also populate `terrain.terrain_mesh`.

| Function | File location | Output: heightfield | Output: trimesh |
|---|---|---|---|
| `random_uniform_terrain` | [legged_gym/utils/terrain_utils.py:34-118]() | Bilinear-interpolated noise with 20 cm flat edge | `convert_heightfield_to_trimesh` + border |
| `pyramid_sloped_terrain` | [legged_gym/utils/terrain_utils.py:120-191]() | Pyramid-shaped slope, clipped to flat center | `convert_heightfield_to_trimesh` + border |
| `pyramid_stairs_terrain` | [legged_gym/utils/terrain_utils.py:335-388]() | Concentric rings of step height | `mesh_pyramid_stairs_terrain` or `mesh_inverted_pyramid_stairs_terrain` |
| `discrete_obstacles_terrain` | [legged_gym/utils/terrain_utils.py:194-270]() | Random rectangles at ±height | `convert_heightfield_to_trimesh` + border |
| `stepping_stones_terrain` | [legged_gym/utils/terrain_utils.py:391-469]() | Stone grid at depth=-10 m background | `convert_heightfield_to_trimesh` |
| `gap_terrain` | [legged_gym/utils/terrain_utils.py:471-497]() | Center pit at height=-1000 units | `mesh_gap_terrain` |
| `pit_terrain` | [legged_gym/utils/terrain_utils.py:499-519]() | Center pit at `-depth` | `mesh_pit_terrain` |
| `wave_terrain` | [legged_gym/utils/terrain_utils.py:273-333]() | Sinusoidal heights | `convert_heightfield_to_trimesh` + border |

### Direct Mesh Functions (trimesh mode)

For certain terrain types, the trimesh output is generated directly from geometry rather than from the heightfield, to avoid the staircase artifacts that `convert_heightfield_to_trimesh` produces on sharp edges:

| Function | Description |
|---|---|
| `mesh_pyramid_stairs_terrain` | Stacks concentric box rings; ascending stairs |
| `mesh_inverted_pyramid_stairs_terrain` | Stacks concentric box rings; descending stairs |
| `mesh_gap_terrain` | Platform box + outer ring via `make_border` |
| `mesh_pit_terrain` | Outer ring via `make_border` + ground box |
| `make_border` | Four box segments forming a rectangular frame with a hole |

Sources: [legged_gym/utils/terrain_utils.py:522-831]()

---

## Heightfield to Trimesh Conversion

`convert_heightfield_to_trimesh` [legged_gym/utils/terrain_utils.py:835-901]() converts a 2D `int16` heightfield to a vertex/triangle mesh by:

1. Creating a regular grid of XY positions scaled by `horizontal_scale`.
2. Setting Z = `height_field_raw * vertical_scale`.
3. Tessellating each cell into two triangles.
4. Optionally applying a **slope threshold correction**: if adjacent height difference exceeds `slope_threshold * horizontal_scale / vertical_scale`, the lower vertex is shifted to match the higher vertex's horizontal position, producing a true vertical wall instead of a steep diagonal.

The result is a `(num_vertices, 3)` float32 vertex array and a `(num_triangles, 3)` uint32 face array, which are then wrapped in a `trimesh.Trimesh`.

Sources: [legged_gym/utils/terrain_utils.py:835-901]()

---

## Border Generation

`_add_terrain_border` [legged_gym/utils/terrain.py:217-243]() adds a solid rectangular wall around the entire terrain grid (trimesh mode only). The border height is set by `cfg.border_height`. The border is made from four box meshes constructed by `make_border` [legged_gym/utils/terrain_utils.py:526-578](), which creates top, bottom, left, and right wall segments. Downward-facing triangles are then culled from the border mesh to reduce polygon count.

---

## Mesh Type Modes

| `mesh_type` | Heightfield generated | Trimesh generated | Simulator upload method |
|---|---|---|---|
| `"plane"` | No | No | Flat plane URDF/primitive |
| `"none"` | No | No | Nothing |
| `"heightfield"` | Yes | No | `_create_heightfield` |
| `"trimesh"` | Yes | Yes | `_create_trimesh` |

`"heightfield"` is used for Genesis (which does not support trimesh terrain natively). `"trimesh"` is used for IsaacGym and IsaacLab. The heightfield is **always** kept alongside the trimesh for runtime height queries (e.g., `_update_surrounding_heights`, `get_height_at`).

Sources: [legged_gym/simulator/isaacgym_simulator.py:202-215](), [legged_gym/envs/base/common_cfgs.py:75-80]()

---

## Simulator Integration

**Diagram: Terrain Object Lifecycle in IsaacGym**

```mermaid
sequenceDiagram
    participant cfg as "LeggedRobotCfg.terrain"
    participant igs as "IsaacGymSimulator._create_sim"
    participant T as "Terrain"
    participant tu as "terrain_utils"
    participant gym as "gymapi (IsaacGym)"
    participant sim as "Simulator._get_env_origins"

    igs->>T: "Terrain(cfg.terrain)"
    T->>tu: "SubTerrain + terrain functions"
    tu-->>T: "height_field_raw, terrain_mesh"
    T-->>igs: "terrain object"
    igs->>gym: "_create_heightfield() or _create_trimesh()"
    igs->>sim: "_get_env_origins()"
    sim->>T: "terrain.env_origins"
    T-->>sim: "numpy array (num_rows, num_cols, 3)"
    sim-->>igs: "_terrain_origins tensor"
```

Sources: [legged_gym/simulator/isaacgym_simulator.py:202-215](), [legged_gym/simulator/isaacgym_simulator.py:459-484]()

After construction, the simulator keeps a reference to `terrain.heightsamples` (the raw int16 array) as `self._height_samples`, used for runtime height queries at arbitrary `(x, y)` positions by `_update_surrounding_heights` [legged_gym/simulator/isaacgym_simulator.py:486-511]() and `_calc_terrain_info_around_feet` [legged_gym/simulator/isaacgym_simulator.py:513-543]().

Robot spawn positions are derived from `env_origins`:
- In **curriculum mode**: robots are assigned to a row based on `terrain_levels` (initialized randomly up to `max_init_terrain_level`).
- The column (`terrain_types`) is fixed per environment, computed as `env_id / (num_envs / num_cols)`.

Sources: [legged_gym/simulator/isaacgym_simulator.py:459-484]()

---

## Example Configuration

The `Go2RoughCommonCfg` in [legged_gym/envs/base/common_cfgs.py:74-103]() shows a typical rough terrain setup:

```
mesh_type    = "trimesh"   (IsaacGym/IsaacLab) or "heightfield" (Genesis)
curriculum   = True
num_rows     = 10          # 10 difficulty levels
num_cols     = 10          # 10 terrain-type columns
terrain_length = 8.0 m
terrain_width  = 8.0 m
platform_size  = 4.0 m    # flat center platform per tile
border_size    = 20.0 m
terrain_proportions = [0.2, 0.1, 0.25, 0.25, 0.2]
```

Sources: [legged_gym/envs/base/common_cfgs.py:74-103]()

---

# Page: Depth Camera System

# Depth Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/__init__.py](legged_gym/__init__.py)
- [legged_gym/simulator/genesis_simulator.py](legged_gym/simulator/genesis_simulator.py)
- [legged_gym/simulator/isaacgym_simulator.py](legged_gym/simulator/isaacgym_simulator.py)
- [legged_gym/simulator/isaaclab_simulator.py](legged_gym/simulator/isaaclab_simulator.py)

</details>



## Purpose and Scope

This document describes the depth camera implementation across the three simulator backends in LeggedGym-Ex. The depth camera system provides visual perception capabilities for training vision-based locomotion policies by rendering depth images from a camera mounted on the robot.

For information about terrain height sampling around the robot base, see [Terrain Generation](#9.2). For sensor data integration in observation streams, see [Observation and Reward Architecture](#2.3).

---

## System Overview

The depth camera system renders depth images from the robot's perspective during simulation. Each simulator backend implements depth cameras differently:

- **IsaacGym**: Uses `WarpCam`, a custom warp-based ray-casting implementation
- **Genesis**: Uses built-in GPU-accelerated depth sensors (`gs.sensors.DepthCamera`)
- **IsaacLab**: Depth camera infrastructure present but not fully implemented

The depth images are stored in a history buffer to provide temporal context, normalized to a standard range, and made available as observations for the policy network.

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:31-38](), [legged_gym/simulator/genesis_simulator.py:329-330](), [legged_gym/simulator/isaaclab_simulator.py:491-499]()

---

## Depth Camera Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        SensorCfg["cfg.sensor.add_depth<br/>Enable depth camera"]
        DepthCfg["cfg.sensor.depth_camera_config<br/>- resolution [W, H]<br/>- near_clip/far_clip<br/>- pos [x, y, z]<br/>- euler [r, p, y]<br/>- num_history<br/>- fov_horizontal"]
    end
    
    subgraph "IsaacGym Backend"
        WarpInit["_create_warp_envs()<br/>Create mesh from terrain"]
        WarpTensor["_create_warp_tensors()<br/>depth_image_tensor_warp<br/>sensor_pos_tensor<br/>sensor_quat_tensor"]
        WarpCamClass["WarpCam(warp_tensor_dict)<br/>Ray-casting sensor"]
        WarpUpdate["_update_depth_images()<br/>sensor.update()"]
    end
    
    subgraph "Genesis Backend"
        GenesisSetup["_setup_depth_camera()<br/>DepthCameraPattern<br/>entity_idx, pos_offset<br/>euler_offset"]
        GenesisCamera["gs.sensors.DepthCamera<br/>Built-in GPU sensor"]
        GenesisUpdate["_update_depth_images()<br/>depth_camera.read_image()"]
    end
    
    subgraph "IsaacLab Backend"
        LabBuffer["_depth_images buffer<br/>Allocated but not used"]
        LabNote["Not fully implemented"]
    end
    
    subgraph "Common Processing"
        DepthBuffer["_depth_images<br/>[num_envs, num_history,<br/>height, width]"]
        Normalize["Normalization<br/>clip(depth, near, far)<br/>(depth - near)/(far - near) - 0.5"]
        HistoryStack["History stacking<br/>Shift and update"]
    end
    
    SensorCfg --> WarpInit
    SensorCfg --> GenesisSetup
    SensorCfg --> LabBuffer
    DepthCfg --> WarpInit
    DepthCfg --> GenesisSetup
    
    WarpInit --> WarpTensor
    WarpTensor --> WarpCamClass
    WarpCamClass --> WarpUpdate
    
    GenesisSetup --> GenesisCamera
    GenesisCamera --> GenesisUpdate
    
    WarpUpdate --> DepthBuffer
    GenesisUpdate --> DepthBuffer
    
    DepthBuffer --> Normalize
    Normalize --> HistoryStack
    
    style WarpCamClass fill:#e1f5ff
    style GenesisCamera fill:#e1ffe1
    style DepthBuffer fill:#ffe1e1
```

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:670-751](), [legged_gym/simulator/genesis_simulator.py:759-845]()

---

## IsaacGym Implementation: WarpCam

IsaacGym uses a custom warp-based ray-casting implementation called `WarpCam` for depth sensing. This approach uses the `warp` library to perform GPU-accelerated ray-casting against the terrain mesh.

### Initialization Process

The depth camera setup in IsaacGym involves three steps:

1. **Terrain Mesh Creation** ([isaacgym_simulator.py:670-696]())
   - Converts terrain heightfield to trimesh
   - Transforms mesh coordinates to align with simulation
   - Creates warp mesh structure from vertices and triangles

2. **Tensor Allocation** ([isaacgym_simulator.py:698-735]())
   - Allocates `depth_image_tensor_warp` for raw depth data
   - Creates sensor pose tensors (`_sensor_pos_tensor`, `_sensor_quat_tensor`)
   - Computes sensor offset from base link using configured position and orientation

3. **WarpCam Instantiation** ([isaacgym_simulator.py:36]())
   - Passes tensor dictionary and mesh IDs to `WarpCam`
   - `WarpCam` handles ray-casting logic internally

### Camera Pose Update

The sensor pose is updated each physics step in `post_physics_step()`:

```
sensor_quat = quat_mul(base_quat, sensor_offset_quat)
sensor_pos = base_pos + quat_apply(base_quat, sensor_offset_pos)
```

This keeps the camera rigidly attached to the robot base with the configured offset.

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:82-87](), [legged_gym/simulator/isaacgym_simulator.py:670-735]()

### Depth Image Update

The `_update_depth_images()` method retrieves depth from WarpCam:

```python
pixels = self.sensor.update()
self._depth_images[:, 0] = pixels[:, 0]  # pixels: [num_envs, num_sensors, H, W]
```

Normalization is applied if `calculate_depth` is enabled:
- Clip to `[near_clip, far_clip]` range
- Normalize to `[-0.5, 0.5]`: `(depth - near_clip) / (far_clip - near_clip) - 0.5`

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:737-751]()

---

## Genesis Implementation: Built-in Sensors

Genesis provides native GPU-accelerated depth sensors through its sensor API, which is simpler to configure than the WarpCam approach.

### Sensor Setup

The `_setup_depth_camera()` method ([genesis_simulator.py:829-845]()) creates a depth sensor:

```python
depth_pattern = gs.sensors.DepthCameraPattern(
    res=cfg.sensor.depth_camera_config.resolution,
    fov_horizontal=cfg.sensor.depth_camera_config.fov_horizontal
)

self.depth_camera = self._scene.add_sensor(
    gs.sensors.DepthCamera(
        pattern=depth_pattern,
        entity_idx=self._robot.idx,
        pos_offset=cfg.sensor.depth_camera_config.pos,
        euler_offset=cfg.sensor.depth_camera_config.euler,
        return_world_frame=False,
        min_range=cfg.sensor.depth_camera_config.near_plane,
        max_range=cfg.sensor.depth_camera_config.far_plane
    )
)
```

Key differences from IsaacGym:
- Uses `fov_horizontal` instead of explicit intrinsic parameters
- Sensor automatically tracks robot entity (`entity_idx=self._robot.idx`)
- Built-in min/max range filtering

**Sources:** [legged_gym/simulator/genesis_simulator.py:829-845]()

### Depth Image Retrieval

The `_update_depth_images()` method ([genesis_simulator.py:759-768]()) reads from the sensor:

```python
self.depth_images[:] = self.depth_camera.read_image()[:]
# Clip and normalize
self.depth_images = torch.clip(self.depth_images, near_clip, far_clip)
self.depth_images = (self.depth_images - near_clip) / (far_clip - near_clip) - 0.5
```

Genesis automatically handles the camera pose update based on robot motion, simplifying the implementation.

**Sources:** [legged_gym/simulator/genesis_simulator.py:759-768]()

---

## IsaacLab Implementation

IsaacLab allocates the `_depth_images` buffer ([isaaclab_simulator.py:491-499]()) but does not have a complete depth camera implementation in the provided code. The buffer structure is identical to other backends:

```python
self._depth_images = torch.zeros(
    (self._num_envs, 
     self._cfg.sensor.depth_camera_config.num_history,
     self._cfg.sensor.depth_camera_config.resolution[1], 
     self._cfg.sensor.depth_camera_config.resolution[0]), 
    device=self._device, 
    dtype=torch.float
)
```

The depth camera functionality for IsaacLab is likely in development or requires additional sensor configuration not shown in the extracted code.

**Sources:** [legged_gym/simulator/isaaclab_simulator.py:491-499]()

---

## Depth Image Buffer and Normalization

### Buffer Structure

All simulators use a consistent buffer format:

| Dimension | Size | Description |
|-----------|------|-------------|
| 0 | `num_envs` | Parallel environments |
| 1 | `num_history` | Historical frames stacked |
| 2 | `resolution[1]` | Image height (pixels) |
| 3 | `resolution[0]` | Image width (pixels) |
| 4 (optional) | 3 | XYZ coordinates if `return_pointcloud=True` |

Typical configuration: `[4096, 3, 64, 64]` for 4096 environments with 3 historical 64×64 depth images.

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:462-469](), [legged_gym/simulator/genesis_simulator.py:466-473]()

### Normalization Pipeline

```mermaid
graph LR
    Raw["Raw Depth Values<br/>[0, ∞] meters"]
    Clip["Clipped Values<br/>[near_clip, far_clip]"]
    Norm["Normalized Values<br/>[-0.5, 0.5]"]
    
    Raw -->|"torch.clip(depth, near, far)"| Clip
    Clip -->|"(depth - near)/(far - near) - 0.5"| Norm
    
    style Norm fill:#e1ffe1
```

This normalization:
- Clips outliers beyond the sensor range
- Centers the distribution at 0
- Provides consistent input range for neural networks

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:744-749](), [legged_gym/simulator/genesis_simulator.py:763-768]()

---

## Configuration Reference

### Depth Camera Configuration Parameters

The depth camera is configured through `cfg.sensor.depth_camera_config`:

| Parameter | Type | IsaacGym | Genesis | IsaacLab | Description |
|-----------|------|----------|---------|----------|-------------|
| `resolution` | `[int, int]` | ✓ | ✓ | ✓ | Image dimensions `[width, height]` |
| `pos` | `[float, float, float]` | ✓ | ✓ | ✓ | Camera position offset from base link |
| `euler` | `[float, float, float]` | ✓ | ✓ | ✓ | Camera orientation (roll, pitch, yaw) |
| `near_clip` / `near_plane` | `float` | ✓ | ✓ | ✓ | Minimum depth range (meters) |
| `far_clip` / `far_plane` | `float` | ✓ | ✓ | ✓ | Maximum depth range (meters) |
| `num_history` | `int` | ✓ | ✓ | ✓ | Number of frames in history buffer |
| `calculate_depth` | `bool` | ✓ | - | - | Enable depth normalization |
| `return_pointcloud` | `bool` | ✓ | - | - | Return 3D pointcloud instead of depth |
| `fov_horizontal` | `float` | - | ✓ | - | Horizontal field of view (degrees) |

### Sensor Enable Flags

| Flag | Description |
|------|-------------|
| `cfg.sensor.add_depth` | Global depth camera enable flag |
| `cfg.sensor.use_warp` | Use WarpCam implementation (IsaacGym only) |
| `cfg.sensor.num_sensors` | Number of depth sensors per robot |

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:718-727](), [legged_gym/simulator/genesis_simulator.py:832-843]()

---

## Debugging and Visualization

### IsaacGym Debug Visualization

IsaacGym provides multiple debug visualization modes for depth cameras:

**Depth Image Display** ([isaacgym_simulator.py:892-906]()):
- Displays normalized depth as grayscale image using OpenCV
- Saves frames to `debug_depth_images/` directory
- Shows depth values of first environment

**Pointcloud Visualization** ([isaacgym_simulator.py:907-920]()):
- Draws 3D points as wireframe spheres in viewer
- Only available when `return_pointcloud=True`
- Visualizes camera's 3D perception

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:892-921]()

### Genesis Debug Visualization

Genesis provides simpler debug output ([genesis_simulator.py:770-781]()):
- Saves depth frames as JPEG images
- Uses PIL Image library for export
- Stored in `debug_depth_images/` directory

The `draw_debug` flag in sensor configuration enables visual debugging markers.

**Sources:** [legged_gym/simulator/genesis_simulator.py:770-781]()

---

## Integration with Simulator Abstraction

The depth camera system follows the simulator abstraction pattern defined in the `Simulator` ABC:

```mermaid
graph TB
    subgraph "Simulator ABC"
        UpdateSensors["update_sensors()<br/>Public API method"]
    end
    
    subgraph "Concrete Implementations"
        IGymUpdate["IsaacGymSimulator<br/>_update_depth_images()<br/>Uses WarpCam"]
        GenUpdate["GenesisSimulator<br/>_update_depth_images()<br/>Uses gs.sensors"]
        ILabUpdate["IsaacLabSimulator<br/>update_sensors()<br/>Not implemented"]
    end
    
    subgraph "Protected Methods"
        ParseCfg["_parse_cfg()<br/>Initialize frame_count"]
        InitBuffers["_init_buffers()<br/>Allocate _depth_images"]
        CreateSim["_create_sim() or<br/>_create_envs()<br/>Setup cameras"]
    end
    
    UpdateSensors --> IGymUpdate
    UpdateSensors --> GenUpdate
    UpdateSensors --> ILabUpdate
    
    ParseCfg --> CreateSim
    CreateSim --> InitBuffers
    
    style UpdateSensors fill:#ffe1e1
```

Each simulator implements depth cameras differently but exposes them through the same buffer (`self._depth_images`) for consistency across the codebase.

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:138-139](), [legged_gym/simulator/genesis_simulator.py:135-138](), [legged_gym/simulator/simulator.py]()

---

## Summary

The depth camera system provides visual perception for legged robots across three simulator backends:

- **IsaacGym**: Custom WarpCam implementation using warp ray-casting against terrain mesh
- **Genesis**: Native GPU-accelerated depth sensors with built-in entity tracking
- **IsaacLab**: Buffer infrastructure present but implementation incomplete

All backends normalize depth images to `[-0.5, 0.5]` range and maintain history buffers for temporal context. The system integrates with the simulator abstraction layer through the `update_sensors()` method and `_depth_images` property.

**Sources:** [legged_gym/simulator/isaacgym_simulator.py:31-38](), [legged_gym/simulator/genesis_simulator.py:329-330](), [legged_gym/simulator/isaaclab_simulator.py:491-499]()