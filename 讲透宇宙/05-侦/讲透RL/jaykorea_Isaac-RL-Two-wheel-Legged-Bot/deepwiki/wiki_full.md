# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

The Isaac-RL-Two-wheel-Legged-Bot repository (registered as `lab.flamingo` extension) provides a reinforcement learning framework for training locomotion policies on two-wheel legged robots and humanoid platforms using NVIDIA Isaac Lab 2.0.0 and Isaac Sim 4.5. The framework implements sim-to-real zero-shot transfer capabilities and supports cross-simulator deployment via ONNX export.

The repository supports four robot platforms: Flamingo rev.0.1.4, Flamingo Light v1, Flamingo Edu v1, and Humanoid rev.2.1.0. Training algorithms include PPO, SRMPPO (with GRU-based state representation), SAC, and TQC through the `rsl_rl` library integration. Tasks include velocity tracking (flat/rough terrain), position reaching, jumping behaviors, and orientation control.

| Reference | Topic |
|-----------|-------|
| [Robot Assets](#2) | Robot configurations: `FLAMINGO_CFG`, `FLAMINGO_LIGHT_CFG`, `HUMANOID_CFG` |
| [Environment System](#3) | `ManagerBasedRLEnv` configuration, MDP components, task registration |
| [Locomotion Tasks](#4) | Velocity tracking, position reaching, jumping, humanoid gaits |
| [Training and Execution](#5) | `train.py`, `play.py`, `CoRlVecEnvWrapper`, model export |
| [Advanced Features](#6) | Observation stacking, CaT constraints, ONNX deployment |

Sources: [README.md:1-99]()

## System Architecture

The framework operates as an Isaac Lab extension named `lab.flamingo`, registered through `extension.toml` and integrating with Isaac Sim 4.5 physics engine and the `rsl_rl` library for policy optimization.

### Framework Layer Architecture

```mermaid
graph TB
    subgraph "Foundation Layer"
        IsaacSim["Isaac Sim 4.5<br/>PhysX Physics Engine<br/>GPU Tensor API"]
        IsaacLab["Isaac Lab 2.0.0<br/>omni.isaac.lab package<br/>ManagerBasedRLEnv"]
    end
    
    subgraph "lab.flamingo Extension Layer"
        ExtConfig["extension.toml<br/>Package Registration"]
        
        subgraph "Assets"
            RobotUSD["USD Assets<br/>flamingo_rev01_4_1/<br/>flamingo_light_v1/<br/>humanoid_rev2_1_0/"]
            AssetConfigs["flamingo.py<br/>FLAMINGO_CFG<br/>FLAMINGO_LIGHT_CFG<br/>HUMANOID_CFG"]
        end
        
        subgraph "Task Definitions"
            TaskBase["LocomotionVelocityFlatEnvCfg<br/>LocomotionVelocityRoughEnvCfg<br/>LocomotionPositionRoughEnvCfg"]
            TaskFlat["FlamingoFlatEnvCfg<br/>FlamingoFlatEnvCfg_PLAY"]
            TaskRough["FlamingoRoughEnvCfg<br/>HumanoidRoughEnvCfg"]
        end
        
        subgraph "MDP Components"
            MDPMods["observations.py<br/>rewards.py<br/>commands.py<br/>events.py<br/>terminations.py"]
        end
    end
    
    subgraph "Training Pipeline Layer"
        Wrapper["CoRlVecEnvWrapper<br/>Isaac Lab → rsl_rl adapter"]
        Runners["OnPolicyRunner PPO<br/>OffPolicyRunner SAC/TQC<br/>SRMOnPolicyRunner SRMPPO"]
        TrainScript["scripts/co_rl/train.py<br/>--task --algo --num_envs"]
        PlayScript["scripts/co_rl/play.py<br/>--load_run --video --analyze"]
    end
    
    subgraph "Output Layer"
        Models["model.pt checkpoints<br/>policy.onnx export<br/>policy.jit TorchScript"]
        Analysis["CSV data export<br/>matplotlib plots<br/>video recordings"]
    end
    
    IsaacSim --> IsaacLab
    IsaacLab --> ExtConfig
    
    ExtConfig --> RobotUSD
    RobotUSD --> AssetConfigs
    ExtConfig --> TaskBase
    ExtConfig --> MDPMods
    
    TaskBase --> TaskFlat
    TaskBase --> TaskRough
    AssetConfigs --> TaskFlat
    MDPMods --> TaskFlat
    
    TaskFlat --> Wrapper
    TaskRough --> Wrapper
    Wrapper --> Runners
    
    TrainScript --> Runners
    PlayScript --> Wrapper
    
    Runners --> Models
    PlayScript --> Analysis
    
    Models -.-> RealRobot["Sim2Real Transfer<br/>Real Flamingo Hardware"]
    Models -.-> CrossSim["Sim2Sim Transfer<br/>MuJoCo/Other Simulators"]
```

**Key Integration Points:**

| Component | Class/File | Purpose |
|-----------|------------|---------|
| Environment Base | `omni.isaac.lab.envs.ManagerBasedRLEnv` | Provides MDP structure with managers for observations, rewards, commands, events |
| Environment Adapter | `CoRlVecEnvWrapper` | Converts Isaac Lab vectorized environments to `rsl_rl` interface |
| Task Registration | `lab/flamingo/envs/__init__.py` | Registers tasks with `gymnasium.register()` for `gym.make()` access |
| Asset Configurations | `lab/flamingo/assets/flamingo.py` | Defines `FLAMINGO_CFG`, `FLAMINGO_LIGHT_CFG`, `HUMANOID_CFG` articulation configs |
| MDP Components | `lab/flamingo/mdp/*.py` | Observation functions, reward terms, command generators, event callbacks |

Sources: [README.md:1-99](), [lab/flamingo/extension.toml](), [lab/flamingo/envs/__init__.py](), [lab/flamingo/assets/flamingo.py](), [lab/flamingo/tasks/locomotion/](), [lab/flamingo/mdp/]()

### Code Organization and Data Flow

```mermaid
graph TB
    subgraph "Asset Layer"
        USD["assets/data/Robots/<br/>flamingo_rev01_4_1/<br/>flamingo_light_v1/<br/>flamingo_edu_v1/<br/>humanoid_rev2_1_0/<br/>.usd files + config.yaml"]
        
        AssetCfg["assets/flamingo.py<br/>FLAMINGO_CFG: ArticulationCfg<br/>FLAMINGO_LIGHT_CFG<br/>FLAMINGO_EDU_CFG<br/>HUMANOID_CFG"]
    end
    
    subgraph "MDP Component Layer"
        ObsFuncs["mdp/observations.py<br/>base_lin_vel_link<br/>joint_pos_leg_gear<br/>height_scan<br/>lift_mask_by_height_scan"]
        
        RewFuncs["mdp/rewards.py<br/>track_lin_vel_xy_exp<br/>track_ang_vel_z_exp<br/>Trajectory_reward<br/>GaitReward"]
        
        CmdGens["mdp/commands.py<br/>UniformVelocityCommand<br/>TerrainBasedPose2dCommand<br/>EventCommandCfg"]
        
        EventFuncs["mdp/events.py<br/>reset_base<br/>reset_joints<br/>push_robot<br/>randomize_physics_material"]
    end
    
    subgraph "Task Configuration Layer"
        BaseEnv["tasks/locomotion/velocity/<br/>LocomotionVelocityFlatEnvCfg<br/>LocomotionVelocityRoughEnvCfg"]
        
        FlatTask["tasks/locomotion/velocity/flat/<br/>FlamingoFlatEnvCfg<br/>FlamingoLightFlatEnvCfg<br/>FlamingoFlatEnvCfg_PLAY"]
        
        RoughTask["tasks/locomotion/velocity/rough/<br/>FlamingoRoughEnvCfg<br/>HumanoidRoughEnvCfg"]
        
        PosTask["tasks/locomotion/position/<br/>FlamingoPositionStairEnvCfg"]
    end
    
    subgraph "Registration and Execution Layer"
        Registration["envs/__init__.py<br/>gymnasium.register()<br/>task_name → entry_point"]
        
        TrainPy["scripts/co_rl/train.py<br/>gym.make(task)<br/>CoRlVecEnvWrapper<br/>OnPolicyRunner.learn()"]
        
        PlayPy["scripts/co_rl/play.py<br/>gym.make(task_play)<br/>load_checkpoint()<br/>Analyzer.export()"]
    end
    
    subgraph "Agent Configuration Layer"
        AgentCfgs["agents/rsl_rl/<br/>ppo_cfg.yaml<br/>srm_ppo_cfg.yaml<br/>sac_cfg.yaml"]
    end
    
    USD --> AssetCfg
    
    AssetCfg --> BaseEnv
    ObsFuncs --> BaseEnv
    RewFuncs --> BaseEnv
    CmdGens --> BaseEnv
    EventFuncs --> BaseEnv
    
    BaseEnv --> FlatTask
    BaseEnv --> RoughTask
    BaseEnv --> PosTask
    
    FlatTask --> Registration
    RoughTask --> Registration
    PosTask --> Registration
    
    Registration --> TrainPy
    Registration --> PlayPy
    AgentCfgs --> TrainPy
    AgentCfgs --> PlayPy
```

**Directory Structure:**

| Path | Contents | Key Classes/Functions |
|------|----------|----------------------|
| `lab/flamingo/assets/` | USD robot models, asset configurations | `FLAMINGO_CFG`, `FLAMINGO_LIGHT_CFG`, `HUMANOID_CFG` |
| `lab/flamingo/mdp/observations.py` | Observation extraction functions | `base_lin_vel_link()`, `joint_pos_leg_gear()`, `height_scan()` |
| `lab/flamingo/mdp/rewards.py` | Reward computation functions | `track_lin_vel_xy_exp()`, `Trajectory_reward`, `GaitReward` |
| `lab/flamingo/mdp/commands.py` | Command generation classes | `UniformVelocityCommand`, `TerrainBasedPose2dCommand` |
| `lab/flamingo/mdp/events.py` | Environment event callbacks | `reset_base()`, `randomize_physics_material()` |
| `lab/flamingo/tasks/locomotion/` | Task environment configurations | `FlamingoFlatEnvCfg`, `FlamingoRoughEnvCfg`, `HumanoidRoughEnvCfg` |
| `lab/flamingo/envs/__init__.py` | Task registration with gymnasium | `gymnasium.register()` calls mapping task names to configs |
| `lab/flamingo/scripts/co_rl/` | Training and evaluation scripts | `train.py`, `play.py`, `Analyzer` |

Sources: [lab/flamingo/assets/flamingo.py](), [lab/flamingo/mdp/observations.py](), [lab/flamingo/mdp/rewards.py](), [lab/flamingo/mdp/commands.py](), [lab/flamingo/mdp/events.py](), [lab/flamingo/tasks/locomotion/](), [lab/flamingo/envs/__init__.py](), [lab/flamingo/scripts/co_rl/]()

## Core Framework Components

The framework integrates four primary subsystems to enable RL training:

| Component | Purpose | Key Classes/Files | Description |
|-----------|---------|-------------------|-------------|
| **Robot Assets** | Robot morphology and physics | `FLAMINGO_CFG`, `FLAMINGO_LIGHT_CFG`, `HUMANOID_CFG` in `assets/flamingo.py` | `ArticulationCfg` instances defining joints, actuators, collision properties |
| **MDP Components** | Observations, rewards, commands, events | `mdp/observations.py`, `mdp/rewards.py`, `mdp/commands.py`, `mdp/events.py` | Functions and classes composing the MDP structure |
| **Task Configurations** | Environment definitions | `FlamingoFlatEnvCfg`, `FlamingoRoughEnvCfg`, `HumanoidRoughEnvCfg` | `ManagerBasedRLEnvCfg` subclasses combining robot, MDP, terrain |
| **Training Pipeline** | Training and evaluation execution | `train.py`, `play.py`, `CoRlVecEnvWrapper`, `OnPolicyRunner` | Scripts orchestrating training loop and model export |

### Supported Robot Platforms

The framework supports four robot configurations with distinct morphologies:

**Flamingo Series** (Two-Wheel Legged Robots):
| Variant | DOF | Asset Directory | Configuration | Description |
|---------|-----|----------------|---------------|-------------|
| rev.0.1.4 | 8 | `assets/data/Robots/Flamingo/flamingo_rev01_4_1/` | `FLAMINGO_CFG` | Full robot: hip, shoulder, leg, wheel joints per side |
| Light v1 | 8 | `assets/data/Robots/Flamingo/flamingo_light_v1/` | `FLAMINGO_LIGHT_CFG` | Lightweight variant with modified inertial properties |
| Edu v1 | 4 | `assets/data/Robots/Flamingo/flamingo_edu_v1/` | `FLAMINGO_EDU_CFG` | Educational platform with simplified kinematics |

**Humanoid Platform**:
| Variant | DOF | Asset Directory | Configuration | Description |
|---------|-----|----------------|---------------|-------------|
| rev.2.1.0 | 19 | `assets/data/Robots/H1/humanoid_rev2_1_0/` | `HUMANOID_CFG` | Bipedal walker with arms, legs, torso joints |

Each robot configuration includes:
- USD asset files (`.usd` format, requires manual unzip from `assets/data/Robots/`)
- `config.yaml` with physics properties (mass, inertia, collision geometry)
- Actuator gain specifications (PD control gains, effort limits)

Sources: [README.md:11-12,74-78](), [lab/flamingo/assets/flamingo.py](), [lab/flamingo/assets/data/Robots/]()

## Framework Capabilities

### Multi-Algorithm Support

The framework supports four RL algorithms through `rsl_rl` library integration:

| Algorithm | Type | Runner Class | Configuration File | Features |
|-----------|------|--------------|-------------------|----------|
| **PPO** | On-Policy | `OnPolicyRunner` | `agents/rsl_rl/ppo_cfg.yaml` | Standard policy gradient with clipping |
| **SRMPPO** | On-Policy | `SRMOnPolicyRunner` | `agents/rsl_rl/srm_ppo_cfg.yaml` | PPO with GRU-based state representation model |
| **SAC** | Off-Policy | `OffPolicyRunner` | `agents/rsl_rl/sac_cfg.yaml` | Soft Actor-Critic with entropy regularization |
| **TQC** | Off-Policy | `OffPolicyRunner` | `agents/rsl_rl/tqc_cfg.yaml` | Truncated Quantile Critics for continuous control |

Algorithm selection via `--algo` flag in `train.py`. Off-policy algorithms use custom `off_policy_runner` extending `rsl_rl` functionality.

Sources: [README.md:15](), [lab/flamingo/agents/rsl_rl/]()

### Advanced Features

**Observation Stacking** (temporal buffering):
- Controlled by `--num_policy_stacks` and `--num_critic_stacks` flags in `train.py`
- Buffers proprioceptive observations (joint states, angular velocity) for temporal context
- Example: `--num_policy_stacks 2` stacks 2 timesteps of joint positions/velocities

**Constraints as Termination (CaT)**:
- Implementation of [Constraints as Termination methodology](https://arxiv.org/abs/2403.18765)
- Integrates with `ManagerBasedConstraintRLEnv` base class
- Triggers episode termination when constraints violated

**Sim2Real Zero-Shot Transfer**:
- Direct deployment to physical Flamingo hardware without fine-tuning
- Achieved through domain randomization in `mdp/events.py`: physics material, actuator gains, base mass, COM position
- Demonstrated in videos and images in [README.md:17-30]()

**Sim2Sim Cross-Simulator Deployment**:
- Export trained policies to ONNX (`.onnx`) and TorchScript (`.jit`) formats
- Supports deployment to MuJoCo and other simulators
- Export functions: `export_policy_as_onnx()`, `export_policy_as_jit()`, `export_srm_as_onnx()` for SRMPPO

Sources: [README.md:13-15,17-50,84](), [lab/flamingo/mdp/events.py]()

### Training and Deployment Pipeline

The framework provides a complete pipeline from training to deployment:

```mermaid
flowchart TD
    subgraph "Training Phase"
        TaskSelect["Task Selection<br/>Isaac-Velocity-Flat-Flamingo-v1-ppo"]
        AlgoConfig["Algorithm Configuration<br/>--algo ppo --num_envs 4096"]
        TrainExec["scripts/co_rl/train.py<br/>Training Execution"]
    end
    
    subgraph "Evaluation Phase"
        PolicyLoad["Policy Loading<br/>--load_run folder_name"]
        PlayExec["scripts/co_rl/play.py<br/>Evaluation Execution"]
        Visualization["Environment Visualization<br/>--plot False"]
    end
    
    subgraph "Deployment Options"
        RealDeploy["Real Robot Deployment<br/>Zero-Shot Transfer"]
        CrossSim["Cross-Simulator Export<br/>ONNX/JIT Format"]
        ModelExport["Model Export System<br/>Policy Conversion"]
    end
    
    TaskSelect --> AlgoConfig
    AlgoConfig --> TrainExec
    TrainExec --> PolicyLoad
    PolicyLoad --> PlayExec
    PlayExec --> Visualization
    
    PlayExec --> ModelExport
    ModelExport --> RealDeploy
    ModelExport --> CrossSim
```

Sources: [README.md:80-98](), [scripts/co_rl/train.py](), [scripts/co_rl/play.py]()

The framework provides a robust foundation for developing and deploying locomotion behaviors for two-wheel legged robots, with proven sim-to-real transfer capabilities and support for multiple training paradigms.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This document describes the high-level system architecture of the Isaac-RL-Two-wheel-Legged-Bot framework. The system is organized into four distinct layers: the **Foundation Layer** (Isaac Sim and Isaac Lab), the **Extension Layer** (lab.flamingo), the **Pipeline Layer** (training and inference systems), and the **Output Layer** (trained models and analysis data).

The architecture leverages Isaac Sim 4.5 for physics simulation, Isaac Lab 2.0.0 for RL environment abstractions, and implements the lab.flamingo extension for Flamingo robot locomotion tasks. The system supports multiple robot variants, terrain types, and RL algorithms (PPO, SAC, TQC, SRM-PPO).

For robot asset details, see [Robot Assets](#2). For environment configurations and MDP components, see [Environment System](#3). For task implementations, see [Locomotion Tasks](#4). For training/evaluation procedures, see [Training and Execution](#5).

## Four-Layer System Architecture

The system architecture consists of four layers that build upon each other, from low-level simulation to high-level outputs.

**Overall System Architecture**

```mermaid
graph TB
    subgraph "User_Interfaces" ["User Interfaces"]
        TrainCLI["train.py<br/>--task --algo --num_envs<br/>--num_policy_stacks"]
        PlayCLI["play.py<br/>--task --load_run<br/>--video --analyze"]
    end
    
    subgraph "Foundation_Layer" ["Foundation Layer"]
        IsaacSim["Isaac Sim 4.5<br/>Physics Engine"]
        IsaacLab["Isaac Lab 2.0.0<br/>RL Framework"]
        MBRL["ManagerBasedRLEnv<br/>Base Environment"]
    end
    
    subgraph "Extension_Layer" ["Extension Layer: lab.flamingo"]
        TaskConfigs["Task Configurations<br/>FlamingoFlatEnvCfg<br/>FlamingoRoughEnvCfg"]
        RobotAssets["Robot Assets<br/>FLAMINGO_CFG<br/>HUMANOID_CFG"]
        MDPComponents["MDP Components<br/>observations.py<br/>rewards.py<br/>commands.py<br/>events.py"]
        Terrain["Terrain Generators<br/>ROUGH_TERRAINS_CFG<br/>STAIR_TERRAINS_CFG"]
    end
    
    subgraph "Pipeline_Layer" ["Pipeline Layer"]
        CoRLWrapper["CoRlVecEnvWrapper<br/>Environment Adapter"]
        Runners["Policy Runners<br/>OnPolicyRunner<br/>OffPolicyRunner<br/>SRMOnPolicyRunner"]
        Analyzer["Analyzer<br/>Data Collection"]
    end
    
    subgraph "Output_Layer" ["Output Layer"]
        Models["Trained Models<br/>.pt .onnx .jit"]
        Data["Analysis Data<br/>Videos CSVs Plots"]
    end
    
    TrainCLI --> CoRLWrapper
    PlayCLI --> CoRLWrapper
    
    IsaacSim --> IsaacLab
    IsaacLab --> MBRL
    MBRL --> TaskConfigs
    
    TaskConfigs --> RobotAssets
    TaskConfigs --> MDPComponents
    TaskConfigs --> Terrain
    
    TaskConfigs --> CoRLWrapper
    CoRLWrapper --> Runners
    
    PlayCLI --> Analyzer
    
    Runners --> Models
    Analyzer --> Data
```

**Sources:** [README.md:3-8](), [README.md:80-98](), [scripts/co_rl/train.py:1-182](), [scripts/co_rl/play.py:1-228]()

## Foundation Layer

The Foundation Layer provides the core simulation and RL abstractions that the lab.flamingo extension builds upon.

### Isaac Sim and Isaac Lab Integration

Isaac Sim 4.5 provides GPU-accelerated physics simulation with support for 4096+ parallel environments. Isaac Lab 2.0.0 wraps Isaac Sim with RL-specific abstractions, most notably the `ManagerBasedRLEnv` class which structures environments using manager components for observations, rewards, commands, events, and terminations.

```mermaid
graph TB
    subgraph "Isaac_Sim_45" ["Isaac Sim 4.5"]
        PhysX["PhysX Engine<br/>GPU Acceleration"]
        USD["USD Scene Graph<br/>Robot Assets"]
        Rendering["Rendering Pipeline<br/>RGB Cameras"]
    end
    
    subgraph "Isaac_Lab_200" ["Isaac Lab 2.0.0"]
        EnvBase["ManagerBasedRLEnv<br/>Base Environment Class"]
        ObsManager["ObservationManager<br/>Observation Groups"]
        RewardManager["RewardManager<br/>Reward Terms"]
        CommandManager["CommandManager<br/>Command Generation"]
        EventManager["EventManager<br/>Randomization Events"]
        TerminationManager["TerminationManager<br/>Episode Termination"]
    end
    
    subgraph "Gymnasium_Interface" ["Gymnasium Interface"]
        GymRegister["gym.register()<br/>Environment Registration"]
        GymMake["gym.make()<br/>Environment Creation"]
    end
    
    PhysX --> EnvBase
    USD --> EnvBase
    Rendering --> EnvBase
    
    EnvBase --> ObsManager
    EnvBase --> RewardManager
    EnvBase --> CommandManager
    EnvBase --> EventManager
    EnvBase --> TerminationManager
    
    EnvBase --> GymRegister
    GymRegister --> GymMake
```

The `ManagerBasedRLEnv` class provides methods `step()`, `reset()`, and `get_observations()` that interact with the simulation while delegating specific MDP component handling to specialized managers.

**Sources:** [README.md:3-4](), [scripts/co_rl/train.py:57-63](), [scripts/co_rl/play.py:81-90]()

## Extension Layer: lab.flamingo

The Extension Layer implements task-specific configurations by extending Isaac Lab's base classes. The lab.flamingo extension defines robot assets, MDP components, terrain configurations, and task-specific reward/observation structures.

### Extension Components

```mermaid
graph TB
    subgraph "Robot_Assets" ["Robot Assets"]
        FlamingoAsset["FLAMINGO_CFG<br/>flamingo_rev01_5_2.py"]
        FlamingoLight["FLAMINGO_LIGHT_CFG<br/>flamingo_light_v1.py"]
        HumanoidAsset["HUMANOID_CFG<br/>humanoid_rev21_0.py"]
    end
    
    subgraph "MDP_Components" ["MDP Components"]
        Observations["observations.py<br/>base_lin_vel_link<br/>joint_pos/joint_vel<br/>height_scan"]
        Rewards["rewards.py<br/>track_lin_vel_xy_exp<br/>flat_orientation_l2<br/>joint_torques_l2"]
        Commands["commands.py<br/>UniformVelocityCommand<br/>TerrainBasedPose2d<br/>EventCommandCfg"]
        Events["events.py<br/>reset_base<br/>reset_robot_joints<br/>physics_material"]
    end
    
    subgraph "Task_Configs" ["Task Configurations"]
        VelFlat["FlamingoFlatEnvCfg<br/>Flat Velocity Tasks"]
        VelRough["FlamingoRoughEnvCfg<br/>Rough Velocity Tasks"]
        PosRough["FlamingoRoughEnvCfg_Pos<br/>Position Tasks"]
    end
    
    subgraph "Terrain_Configs" ["Terrain Configurations"]
        FlatTerrain["FLAT_TERRAINS_CFG<br/>terrain_type: plane"]
        RoughTerrain["ROUGH_TERRAINS_CFG<br/>HfRandomUniform<br/>MeshRandomGrid"]
        StairTerrain["STAIR_TERRAINS_CFG<br/>HfPyramidStairs"]
    end
    
    FlamingoAsset --> VelFlat
    FlamingoLight --> VelFlat
    HumanoidAsset --> VelRough
    
    Observations --> VelFlat
    Rewards --> VelFlat
    Commands --> VelFlat
    Events --> VelFlat
    
    Observations --> VelRough
    Rewards --> VelRough
    Commands --> VelRough
    Events --> VelRough
    
    FlatTerrain --> VelFlat
    RoughTerrain --> VelRough
    StairTerrain --> PosRough
```

### Task Registration Pattern

Tasks are registered with Gymnasium using a naming convention that encodes the task type, terrain, robot, version, and algorithm:

```
Isaac-{TaskType}-{Terrain}-{Robot}-{Version}-{Algorithm}
```

Examples:
- `Isaac-Velocity-Flat-Flamingo-v1-ppo`: Velocity tracking on flat terrain with PPO
- `Isaac-Position-Rough-Flamingo-stair-ppo`: Position reaching on stairs with PPO
- `Isaac-Velocity-Rough-Humanoid-v0-ppo`: Humanoid velocity tracking on rough terrain

Each registration specifies:
- `entry_point`: Always `"isaaclab.envs:ManagerBasedRLEnv"`
- `env_cfg_entry_point`: Points to environment config (e.g., `FlamingoFlatEnvCfg`)
- `co_rl_cfg_entry_point`: Points to agent config (e.g., `FlamingoFlatPPORunnerCfg`)

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-181](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py:160-244]()

## Environment Registration System

The system uses Gymnasium's registration mechanism to create named environments that combine environment configurations with algorithm configurations. Each registration pairs a `ManagerBasedRLEnvCfg` with a `CoRlPolicyRunnerCfg`.

```mermaid
graph LR
    subgraph "Registration_Pattern" ["Environment Registration Pattern"]
        TaskName["Task Name<br/>Isaac-{Task}-{Terrain}-Flamingo-{Version}-{Algorithm}"]
        EntryPoint["Entry Point<br/>isaaclab.envs:ManagerBasedRLEnv"]
        EnvCfg["env_cfg_entry_point<br/>Environment Configuration"]
        RunnerCfg["co_rl_cfg_entry_point<br/>Algorithm Configuration"]
    end
    
    subgraph "Task_Categories" ["Task Categories"]
        Velocity["Velocity<br/>Stand & Drive"]
        TrackZ["TrackZ<br/>Z Position Tracking"]
        TrackRP["TrackRP<br/>Roll & Pitch Tracking"]
        TrackYK["TrackYK<br/>Y & Kappa Tracking"]
        TrackJUMP["TrackJUMP<br/>Jump Task"]
    end
    
    subgraph "Terrain_Types" ["Terrain Types"]
        Flat["Flat<br/>Flat Environment"]
        Rough["Rough<br/>Rough Terrain"]
    end
    
    subgraph "Algorithm_Support" ["Algorithm Support"]
        PPO["ppo<br/>Proximal Policy Optimization"]
        SAC["sac<br/>Soft Actor-Critic"]
        TQC["tqc<br/>Truncated Quantile Critics"]
        SRMPPO["srmppo<br/>SRM-enhanced PPO"]
    end
    
    TaskName --> EntryPoint
    EntryPoint --> EnvCfg
    EntryPoint --> RunnerCfg
    
    Velocity --> TaskName
    TrackZ --> TaskName
    TrackRP --> TaskName
    TrackYK --> TaskName
    TrackJUMP --> TaskName
    
    Flat --> TaskName
    Rough --> TaskName
    
    PPO --> TaskName
    SAC --> TaskName
    TQC --> TaskName
    SRMPPO --> TaskName
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-181]()

## Task and Algorithm Configuration Architecture

The system implements a hierarchical configuration structure where base configurations are specialized for specific tasks and algorithms. Each algorithm family has distinct configuration patterns and hyperparameters.

```mermaid
graph TD
    subgraph "Base_Configurations" ["Base Configurations"]
        BaseEnv["ManagerBasedRLEnvCfg<br/>Base Environment Config"]
        BaseRunner["CoRlPolicyRunnerCfg<br/>Base Runner Config"]
    end
    
    subgraph "PPO_Family" ["PPO Algorithm Family"]
        FlamingoPPO["FlamingoPPORunnerCfg<br/>Base PPO Config"]
        FlatPPO["FlamingoFlatPPORunnerCfg_*<br/>Task-specific PPO"]
        RoughPPO["FlamingoRoughPPORunnerCfg_*<br/>Rough terrain PPO"]
        SRMPPO["FlamingoSRMPPORunnerCfg<br/>SRM-enhanced PPO"]
    end
    
    subgraph "Off_Policy_Family" ["Off-Policy Algorithm Family"]
        SACRunner["FlamingoSACRunnerCfg<br/>SAC Base Config"]
        TQCRunner["FlamingoTQCRunnerCfg<br/>TQC Base Config"]
        SACTasks["Flamingo*SACRunnerCfg_*<br/>Task-specific SAC"]
        TQCTasks["Flamingo*TQCRunnerCfg_*<br/>Task-specific TQC"]
    end
    
    subgraph "Key_Differences" ["Key Configuration Differences"]
        OnPolicy["On-Policy<br/>24 steps/env<br/>5000 iterations"]
        OffPolicy["Off-Policy<br/>50 steps/env<br/>200000 iterations"]
        SRMSpecial["SRM-PPO<br/>GRU networks<br/>Adaptive capability"]
    end
    
    BaseRunner --> FlamingoPPO
    BaseRunner --> SACRunner
    BaseRunner --> TQCRunner
    
    FlamingoPPO --> FlatPPO
    FlamingoPPO --> RoughPPO
    FlamingoPPO --> SRMPPO
    
    SACRunner --> SACTasks
    TQCRunner --> TQCTasks
    
    FlamingoPPO --> OnPolicy
    SACRunner --> OffPolicy
    TQCRunner --> OffPolicy
    SRMPPO --> SRMSpecial
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/agents/co_rl_cfg.py:18-293]()

## MDP Component Organization

The system organizes Markov Decision Process components into specialized modules that can be composed into different task configurations. This modular approach allows for flexible task design and component reuse.

```mermaid
graph TB
    subgraph "MDP_Base_Import" ["MDP Base Import"]
        IsaacLabMDP["isaaclab.envs.mdp<br/>Base MDP Components"]
    end
    
    subgraph "Flamingo_MDP_Extensions" ["Flamingo MDP Extensions"]
        Observations["observations.py<br/>Robot state observations"]
        Rewards["rewards.py<br/>Task-specific rewards"]
        Events["events.py<br/>Environment events"]
        Commands["Multiple command modules"]
        Terminations["terminations.py<br/>Episode termination"]
        Curriculums["curriculums.py<br/>Learning progression"]
    end
    
    subgraph "Command_Specializations" ["Command Specializations"]
        VelocityCmd["velocity_command.py<br/>Velocity targets"]
        PositionCmd["position_command.py<br/>Position targets"]
        EventCmd["event_command.py<br/>Event-driven commands"]
        YKCmd["yk_command.py<br/>Y-Kappa commands"]
    end
    
    subgraph "Task_Integration" ["Task Integration"]
        FlatEnvs["flat_env/<br/>Flat terrain tasks"]
        RoughEnvs["rough_env/<br/>Rough terrain tasks"]
        JumpRewards["jump_rewards.py<br/>Jump-specific rewards"]
        YKRewards["yk_rewards.py<br/>Y-Kappa rewards"]
    end
    
    IsaacLabMDP --> Observations
    IsaacLabMDP --> Rewards
    IsaacLabMDP --> Events
    IsaacLabMDP --> Terminations
    IsaacLabMDP --> Curriculums
    
    Commands --> VelocityCmd
    Commands --> PositionCmd
    Commands --> EventCmd
    Commands --> YKCmd
    
    Observations --> FlatEnvs
    Rewards --> FlatEnvs
    Events --> FlatEnvs
    VelocityCmd --> FlatEnvs
    
    Observations --> RoughEnvs
    Rewards --> RoughEnvs
    Events --> RoughEnvs
    
    Rewards --> JumpRewards
    Rewards --> YKRewards
    EventCmd --> JumpRewards
    YKCmd --> YKRewards
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/__init__.py:8-18](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/__init__.py:1-6]()

## Configuration Flow and Runtime Architecture

The system follows a specific flow from configuration definition to runtime execution, with clear separation between training and evaluation phases.

| Phase | Entry Point | Configuration Source | Runtime Environment |
|-------|-------------|---------------------|-------------------|
| Training | `scripts/co_rl/train.py` | `env_cfg_entry_point` + `co_rl_cfg_entry_point` | `ManagerBasedRLEnv` |
| Evaluation | `scripts/co_rl/play.py` | Same configs + `*_PLAY` variants | `ManagerBasedRLEnv` |
| Export | `scripts/co_rl/play.py` | ONNX/JIT export flags | Policy conversion |

```mermaid
graph LR
    subgraph "Configuration_Definitions" ["Configuration Definitions"]
        TaskCfgs["Task Environment Configs<br/>FlamingoFlatEnvCfg"]
        AgentCfgs["Agent Runner Configs<br/>FlamingoFlatPPORunnerCfg"]
    end
    
    subgraph "Registration_Layer" ["Registration Layer"]
        GymRegister["gym.register()<br/>Environment registration"]
        TaskID["Task ID<br/>Isaac-Velocity-Flat-Flamingo-v1-ppo"]
    end
    
    subgraph "Runtime_Execution" ["Runtime Execution"]
        TrainScript["train.py<br/>Training execution"]
        PlayScript["play.py<br/>Evaluation execution"]
        EnvCreation["gym.make()<br/>Environment instantiation"]
        PolicyExport["Policy Export<br/>ONNX/JIT formats"]
    end
    
    TaskCfgs --> GymRegister
    AgentCfgs --> GymRegister
    GymRegister --> TaskID
    
    TaskID --> TrainScript
    TaskID --> PlayScript
    TrainScript --> EnvCreation
    PlayScript --> EnvCreation
    PlayScript --> PolicyExport
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-39](), [README.md:80-98]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides step-by-step installation instructions for setting up the Isaac-RL-Two-wheel-Legged-Bot framework. The installation process consists of three main components: Isaac Sim (physics simulation backend), Isaac Lab (RL environment framework), and the lab.flamingo extension (robot-specific configurations and assets).

The framework has been tested on Ubuntu 20.04 and requires NVIDIA GPU hardware with CUDA support. Local installation is recommended for development and customization.

For system architecture details, see [System Architecture](#1.1). For training workflows, see [Training and Execution](#5).

## System Requirements

### Software Dependencies

The framework requires specific versions of core dependencies for compatibility:

| Component | Version | Purpose |
|-----------|---------|---------|
| **Operating System** | Ubuntu 20.04 LTS | Tested platform |
| **Python** | 3.10 | Runtime environment |
| **Isaac Sim** | 4.5 | Physics engine and rendering |
| **Isaac Lab** | 2.0.0 | RL environment abstractions |
| **CUDA** | 11.8+ | GPU-accelerated simulation |
| **Conda** | Latest | Python environment management |

### Hardware Requirements

| Resource | Minimum | Recommended |
|----------|---------|-------------|
| **GPU** | NVIDIA RTX 2060 (6GB VRAM) | NVIDIA RTX 3090 or A6000 (24GB VRAM) |
| **RAM** | 16GB | 32GB or higher |
| **Disk Space** | 50GB free | 100GB+ for logs and checkpoints |
| **CPU** | 4 cores | 8+ cores for parallel simulation |

**Note:** Training with 4096 parallel environments (`--num_envs 4096`) benefits significantly from higher VRAM capacity.

Sources: [README.md:3-6](), [README.md:53]()

## Installation Overview

The installation follows a sequential three-stage process. Each stage must complete successfully before proceeding to the next.

```mermaid
flowchart TB
    Start["Start Installation"] --> CheckReq["Verify System<br/>Requirements"]
    
    CheckReq --> Stage1["Stage 1:<br/>Isaac Sim 4.5"]
    Stage1 --> Stage2["Stage 2:<br/>Isaac Lab 2.0.0"]
    Stage2 --> Stage3["Stage 3:<br/>lab.flamingo Extension"]
    Stage3 --> Assets["Asset Extraction"]
    
    Stage1 -.-> S1Detail["Binary installation<br/>~/.local/share/ov/pkg/isaac-sim-4.5.0/"]
    Stage2 -.-> S2Detail["Git clone + setup script<br/>Creates conda env: isaaclab"]
    Stage3 -.-> S3Detail["Git clone repository<br/>pip install -e ."]
    Assets -.-> AssetDetail["Unzip .usd files<br/>lab/flamingo/assets/data/"]
    
    Assets --> Verify["Verification"]
    Verify --> Complete["Ready for Training"]
    
    style Stage1 fill:#e1f5ff
    style Stage2 fill:#fff4e1
    style Stage3 fill:#ffe1e1
```

**Installation Stages and Directory Structure**

Sources: [README.md:52-78]()

## Installation Steps

### Step 1: Install Isaac Sim 4.5

Isaac Sim provides the physics simulation engine and rendering backend. Install using the binary distribution method.

**Installation Command:**
```bash
# Download and run the Isaac Sim installer
# Follow the official installation guide:
# https://isaac-sim.github.io/IsaacLab/main/source/setup/installation/binaries_installation.html
```

**Default Installation Location:**
```
~/.local/share/ov/pkg/isaac-sim-4.5.0/
```

**Verification:**
After installation, verify Isaac Sim launches correctly:
```bash
~/.local/share/ov/pkg/isaac-sim-4.5.0/isaac-sim.sh
```

The Isaac Sim GUI should open without errors. Close it after verification.

Sources: [README.md:54-56]()

### Step 2: Install Isaac Lab 2.0.0

Isaac Lab wraps Isaac Sim with reinforcement learning abstractions including `ManagerBasedRLEnv` and task registration systems.

**Clone the Repository:**
```bash
# Clone Isaac Lab from official repository
git clone https://github.com/isaac-sim/IsaacLab.git
cd IsaacLab
```

**Run Setup Script:**
```bash
# Execute the installation script (creates conda environment)
./isaaclab.sh --install
```

This script:
- Creates a conda environment named `isaaclab` (or `env_isaaclab`)
- Installs Python 3.10 and required dependencies
- Links Isaac Sim binaries to the environment
- Installs the `isaaclab` package in development mode

**Activate Environment:**
```bash
conda activate isaaclab
```

**Verification:**
Test Isaac Lab installation:
```bash
# Run a simple test environment
python source/standalone/tutorials/00_sim/create_empty.py
```

A window should display an empty simulation scene.

Sources: [README.md:58-60](), [README.md:71]()

### Step 3: Install lab.flamingo Extension

The `lab.flamingo` extension contains robot assets, task configurations, MDP components, and training scripts specific to Flamingo and Humanoid robots.

**Clone Repository:**
```bash
# Clone the lab.flamingo repository
git clone https://github.com/jaykorea/Isaac-RL-Two-wheel-Legged-Bot.git
cd Isaac-RL-Two-wheel-Legged-Bot
```

**Activate Isaac Lab Environment:**
```bash
# Ensure you're using the Isaac Lab conda environment
conda activate isaaclab  # or env_isaaclab depending on your setup
```

**Install Extension in Development Mode:**
```bash
# Install from extension root directory
pip install -e .
```

This command installs the `lab_flamingo` package as specified in [config/extension.toml:5-11]() and registers it as an Isaac Lab extension. The `-e` flag enables editable mode for development.

**Verify Installation:**
```bash
# Verify the extension is registered
python -c "import lab.flamingo; print(lab.flamingo.__file__)"
```

Expected output shows the installation path:
```
/path/to/Isaac-RL-Two-wheel-Legged-Bot/lab/flamingo/__init__.py
```

Sources: [README.md:64-72](), [config/extension.toml:5-11]()

### Step 4: Extract Robot Assets

USD robot assets are compressed in the repository because Git does not correctly handle binary `.usd` files. Manual extraction is required.

**Asset Directory Structure:**
```mermaid
graph TB
    Root["lab/flamingo/assets/data/"] --> Robots["Robots/"]
    Robots --> Flamingo["Flamingo/"]
    
    Flamingo --> Rev014["flamingo_rev01_4_1/"]
    Flamingo --> Rev015["flamingo_rev01_5_1/"]
    Flamingo --> Light["flamingo_light_v1/"]
    Flamingo --> Edu["flamingo_edu_v1/"]
    
    Rev014 --> USD1["flamingo_rev01_4_1.usd<br/>(compressed)"]
    Rev015 --> USD2["flamingo_rev01_5_1.usd<br/>(compressed)"]
    Light --> USD3["flamingo_light_v1.usd<br/>(compressed)"]
    Edu --> USD4["flamingo_edu_v1.usd<br/>(compressed)"]
    
    Robots --> Humanoid["Humanoid/"]
    Humanoid --> HumRev["humanoid_rev2_1_0/"]
    HumRev --> USD5["humanoid_rev2_1_0.usd<br/>(compressed)"]
```

**Robot Asset Directory Locations**

**Extraction Steps:**
```bash
# Navigate to the assets directory
cd lab/flamingo/assets/data/Robots/

# Extract Flamingo assets
cd Flamingo/flamingo_rev01_4_1/
unzip "*.zip"  # If assets are zipped

cd ../flamingo_rev01_5_1/
unzip "*.zip"

cd ../flamingo_light_v1/
unzip "*.zip"

cd ../flamingo_edu_v1/
unzip "*.zip"

# Extract Humanoid assets
cd ../../Humanoid/humanoid_rev2_1_0/
unzip "*.zip"
```

**Verification:**
After extraction, each robot directory should contain:
- `<robot_name>.usd` - Main robot USD file
- `config.yaml` - Robot configuration with actuator gains
- Additional mesh/texture files

**Example Directory After Extraction:**
```
flamingo_rev01_4_1/
├── flamingo_rev01_4_1.usd
├── config.yaml
└── (other asset files)
```

Sources: [README.md:74-78]()

## Verification

After completing all installation steps, verify the setup is functional.

### Test Extension Import

```bash
# Test that lab.flamingo imports correctly
python -c "import lab.flamingo; print('Extension loaded successfully')"
```

### List Available Tasks

```bash
# List all registered gym environments
python scripts/co_rl/train.py --help
```

This should display available command-line arguments without errors.

### Verify Assets

```bash
# Check that USD files are accessible
python -c "
from lab.flamingo.assets import FLAMINGO_CFG
print(f'Flamingo asset path: {FLAMINGO_CFG.prim_path}')
"
```

### Test Simple Environment Creation

Create a minimal test script to verify environment instantiation:

```bash
# Create test script: test_setup.py
cat > test_setup.py << 'EOF'
import gymnasium as gym
import lab.flamingo.tasks  # Register tasks

# Create a simple environment
env = gym.make("Isaac-Velocity-Flat-Flamingo-v1-ppo", num_envs=1, render_mode="human")
print("Environment created successfully!")

# Reset and take one step
obs, _ = env.reset()
print(f"Observation shape: {obs['policy'].shape}")

action = env.action_space.sample()
obs, reward, terminated, truncated, info = env.step(action)
print(f"Step executed successfully! Reward: {reward}")

env.close()
EOF

# Run test
python test_setup.py
```

If the Isaac Sim window opens and displays the Flamingo robot, the installation is complete.

Sources: [README.md:80-98]()

## Troubleshooting

### Common Issues and Solutions

**Issue: `ModuleNotFoundError: No module named 'lab.flamingo'`**

**Solution:**
- Verify you activated the correct conda environment: `conda activate isaaclab`
- Reinstall the extension: `pip install -e .` from the repository root
- Check `pip list | grep lab-flamingo` shows the package

---

**Issue: `FileNotFoundError` when loading robot USD**

**Solution:**
- Ensure USD assets are extracted in [Step 4](#step-4-extract-robot-assets)
- Verify files exist: `ls lab/flamingo/assets/data/Robots/Flamingo/flamingo_rev01_4_1/`
- Check for `flamingo_rev01_4_1.usd` file

---

**Issue: Isaac Sim crashes on launch**

**Solution:**
- Verify GPU drivers are up to date
- Check CUDA installation: `nvidia-smi`
- Ensure sufficient VRAM (minimum 6GB)
- Try reducing `--num_envs` if running out of memory

---

**Issue: `ImportError: cannot import name 'ManagerBasedRLEnv'`**

**Solution:**
- Isaac Lab version mismatch. Ensure Isaac Lab 2.0.0 is installed
- Reinstall Isaac Lab from the correct repository version
- Verify: `python -c "from isaaclab.envs import ManagerBasedRLEnv"`

---

**Issue: Training script fails with `gym.error.NamespaceNotFound`**

**Solution:**
- Tasks not registered. Import tasks module:
  ```python
  import lab.flamingo.tasks
  ```
- Verify tasks are registered:
  ```python
  import gymnasium as gym
  print(gym.envs.registry.keys())
  ```

Sources: [README.md:52-78]()

## Directory Structure After Installation

After successful installation, your workspace should have the following structure:

```
~/
├── .local/share/ov/pkg/
│   └── isaac-sim-4.5.0/          # Isaac Sim installation
│       └── isaac-sim.sh
│
├── IsaacLab/                      # Isaac Lab repository
│   ├── source/
│   ├── isaaclab.sh
│   └── setup.py
│
└── Isaac-RL-Two-wheel-Legged-Bot/ # lab.flamingo extension
    ├── lab/flamingo/
    │   ├── __init__.py
    │   ├── assets/
    │   │   └── data/
    │   │       └── Robots/
    │   │           ├── Flamingo/
    │   │           │   ├── flamingo_rev01_4_1/
    │   │           │   │   └── flamingo_rev01_4_1.usd
    │   │           │   ├── flamingo_rev01_5_1/
    │   │           │   ├── flamingo_light_v1/
    │   │           │   └── flamingo_edu_v1/
    │   │           └── Humanoid/
    │   │               └── humanoid_rev2_1_0/
    │   ├── tasks/
    │   └── utils/
    ├── scripts/co_rl/
    │   ├── train.py
    │   └── play.py
    └── config/
        └── extension.toml
```

Sources: [README.md:64-78]()

## Next Steps

After completing the basic setup and running initial examples:

1. **Explore Task Variants** - See [Locomotion Tasks](#4) for available training scenarios
2. **Configure Robot Assets** - See [Robot Assets](#2) for different Flamingo variants  
3. **Advanced Training** - See [Training and Execution](#5) for detailed algorithm configurations
4. **Environment Customization** - See [Environment System](#3) for MDP component modifications
5. **Model Export** - See [Model Export and Deployment](#6.1) for production deployment options

The framework provides extensive configuration options and supports multiple robot variants, terrains, and RL algorithms for comprehensive locomotion training experiments.

---

# Page: Robot Assets

# Robot Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py)

</details>



This page documents the Flamingo robot asset configurations, including the different robot variants, their physical properties, joint structures, and actuator setups. The robot assets define the physical characteristics and control interfaces for the Flamingo two-wheel legged robots used in reinforcement learning tasks.

For information about how these assets are used in specific locomotion tasks, see [Locomotion Tasks](#4). For details on environment configuration that utilizes these assets, see [Environment System](#3).

## Overview

The Flamingo robot assets are organized as articulated robot configurations that define the complete physical and control characteristics of different Flamingo robot variants. Each robot asset includes USD 3D models, physics properties, joint configurations, actuator specifications, and initial states.

```mermaid
graph TB
    subgraph "flamingo_assets_package" ["lab.flamingo.assets.flamingo"]
        init["__init__.py"]
        rev015["flamingo_rev01_5_1.py"]
        edu["flamingo_edu_v1.py"]
        rev014["flamingo_rev01_4_3.py (deprecated)"]
    end
    
    subgraph "data_directory" ["FLAMINGO_ASSETS_DATA_DIR"]
        robots["Robots/Flamingo/"]
        usd_rev015["flamingo_rev01_5_1/flamingo_rev01_5_1_merge_joints.usd"]
        usd_edu["flamingo_edu_v1/flamingo_edu_v1.usd"]
    end
    
    subgraph "configurations" ["Robot Configurations"]
        cfg_rev015["FLAMINGO_CFG (rev.0.1.5)"]
        cfg_edu["FLAMINGO_LIGHT_CFG (Edu v1)"]
    end
    
    init --> rev015
    init --> edu
    rev015 --> cfg_rev015
    edu --> cfg_edu
    
    cfg_rev015 --> usd_rev015
    cfg_edu -.-> robots
    
    robots --> usd_rev015
```

Sources: [lab/flamingo/assets/flamingo/__init__.py:1-37](), [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:1-98]()

## Robot Variants

The system supports multiple Flamingo robot variants with different capabilities and configurations:

| Variant | Configuration Name | DOF | Status | Primary Use |
|---------|-------------------|-----|---------|-------------|
| rev.0.1.5 | `FLAMINGO_CFG` | 8 | Active | Full locomotion tasks |
| Edu v1 | `FLAMINGO_LIGHT_CFG` | 4 | Active | Educational/simplified tasks |
| rev.0.1.4 | N/A | 8 | Deprecated | Legacy support |

### Flamingo rev.0.1.5

The primary robot configuration with full 8-DOF capability, including bilateral hip, shoulder, leg, and wheel joints. This variant supports complex locomotion behaviors including jumping, tracking, and rough terrain navigation.

```mermaid
graph LR
    subgraph "flamingo_rev01_5_1" ["Flamingo rev.0.1.5 (8-DOF)"]
        left_side["Left Side"]
        right_side["Right Side"]
        
        subgraph "left_joints" ["Left Joints"]
            left_hip["left_hip_joint"]
            left_shoulder["left_shoulder_joint"] 
            left_leg["left_leg_joint"]
            left_wheel["left_wheel_joint"]
        end
        
        subgraph "right_joints" ["Right Joints"]
            right_hip["right_hip_joint"]
            right_shoulder["right_shoulder_joint"]
            right_leg["right_leg_joint"] 
            right_wheel["right_wheel_joint"]
        end
        
        left_side --> left_joints
        right_side --> right_joints
    end
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:38-48]()

### Flamingo Edu v1

A simplified 4-DOF educational variant designed for introductory reinforcement learning tasks. This configuration reduces complexity while maintaining essential locomotion capabilities.

Sources: [lab/flamingo/assets/flamingo/__init__.py:36]()

## Asset Configuration Structure

Robot assets are defined using Isaac Lab's `ArticulationCfg` class, which provides a comprehensive configuration framework for articulated robots.

```mermaid
graph TD
    subgraph "ArticulationCfg" ["ArticulationCfg Structure"]
        spawn["spawn: UsdFileCfg"]
        init_state["init_state: InitialStateCfg"] 
        actuators["actuators: Dict[str, ActuatorCfg]"]
        limits["soft_joint_pos_limit_factor"]
    end
    
    subgraph "spawn_config" ["UsdFileCfg Components"]
        usd_path["usd_path: USD file location"]
        contact_sensors["activate_contact_sensors: True"]
        rigid_props["rigid_props: RigidBodyPropertiesCfg"]
        articulation_props["articulation_props: ArticulationRootPropertiesCfg"]
    end
    
    subgraph "initial_state" ["InitialStateCfg Components"]
        pos["pos: (0.0, 0.0, 0.36288)"]
        joint_pos["joint_pos: Dict[str, float]"]
        joint_vel["joint_vel: Dict[str, float]"]
    end
    
    subgraph "actuator_groups" ["Actuator Groups"]
        joints_actuator["joints: DelayedPDActuatorCfg"]
        wheels_actuator["wheels: DelayedPDActuatorCfg"]
    end
    
    spawn --> spawn_config
    init_state --> initial_state
    actuators --> actuator_groups
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:18-97]()

## Physical Properties

### Rigid Body Properties

The robot's physical behavior is controlled through `RigidBodyPropertiesCfg`:

| Property | Value | Purpose |
|----------|--------|---------|
| `disable_gravity` | `False` | Enable gravitational effects |
| `linear_damping` | `0.0` | No linear velocity damping |
| `angular_damping` | `0.0` | No angular velocity damping |
| `max_linear_velocity` | `1000.0` | Maximum linear velocity limit |
| `max_angular_velocity` | `1000.0` | Maximum angular velocity limit |
| `max_depenetration_velocity` | `1.0` | Collision resolution velocity |

### Articulation Properties

The articulation root properties configure solver behavior:

- `enabled_self_collisions`: `False` - Disables self-collision detection
- `solver_position_iteration_count`: `4` - Position solver iterations
- `solver_velocity_iteration_count`: `0` - Velocity solver iterations

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:22-33]()

## Actuator Configuration

The robot uses `DelayedPDActuatorCfg` to simulate realistic actuator behavior with communication delays and PD control characteristics.

### Joint Actuators

Controls hip, shoulder, and leg joints with position-based PD control:

```mermaid
graph LR
    subgraph "joints_actuator" ["joints: DelayedPDActuatorCfg"]
        joint_names["joint_names_expr: ['.*_hip_joint', '.*_shoulder_joint', '.*_leg_joint']"]
        effort_limit["effort_limit: 60.0 Nm"]
        velocity_limit["velocity_limit: 20.0 rad/s"] 
        delay_range["delay: 0-4 steps (0-20ms)"]
    end
    
    subgraph "pd_parameters" ["PD Parameters"]
        stiffness["stiffness: hip=100.0, shoulder=100.0, leg=150.0"]
        damping["damping: hip=1.5, shoulder=1.5, leg=2.0"]
        friction["friction: 0.0 (all joints)"]
        armature["armature: 0.01 (all joints)"]
    end
    
    joint_names --> pd_parameters
```

### Wheel Actuators

Controls wheel joints with velocity-based control and minimal stiffness:

```mermaid
graph LR
    subgraph "wheels_actuator" ["wheels: DelayedPDActuatorCfg"]
        wheel_names["joint_names_expr: ['.*_wheel_joint']"]
        wheel_effort["effort_limit: 60.0 Nm"]
        wheel_velocity["velocity_limit: 20.0 rad/s"]
        wheel_delay["delay: 0-4 steps (0-20ms)"]
    end
    
    subgraph "wheel_pd" ["Wheel PD Parameters"]
        wheel_stiffness["stiffness: 0.0 (velocity control)"]
        wheel_damping["damping: 0.7"]
        wheel_friction["friction: 0.0"]
        wheel_armature["armature: 0.01"]
    end
    
    wheel_names --> wheel_pd
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:51-96]()

## Initial State Configuration

The robot's initial state is defined to ensure stable spawning and consistent starting conditions:

- **Position**: `(0.0, 0.0, 0.36288)` - Spawns 36.3cm above ground
- **Joint Positions**: All joints initialized to `0.0` radians
- **Joint Velocities**: All joints initialized to `0.0` rad/s

The initial height of 0.36288 meters represents the robot's natural standing height when all joints are at zero position.

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:36-49]()

## Asset Data Organization

Robot assets are organized in a structured directory hierarchy within the extension's data directory:

```mermaid
graph TD
    subgraph "directory_structure" ["Asset Directory Structure"]
        ext_dir["FLAMINGO_ASSETS_EXT_DIR"]
        data_dir["FLAMINGO_ASSETS_DATA_DIR"]
        robots_dir["Robots/Flamingo/"]
        variant_dirs["flamingo_rev01_5_1/, flamingo_edu_v1/"]
        usd_files["USD mesh and physics files"]
    end
    
    ext_dir --> data_dir
    data_dir --> robots_dir
    robots_dir --> variant_dirs
    variant_dirs --> usd_files
```

The asset path resolution uses the `FLAMINGO_ASSETS_DATA_DIR` constant to locate USD files consistently across different deployment environments.

Sources: [lab/flamingo/assets/flamingo/__init__.py:17-21](), [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:20]()

---

# Page: Flamingo Robot Variants

# Flamingo Robot Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)

</details>



## Purpose and Scope

This page documents the Flamingo robot platform variants supported in the `lab.flamingo` extension. Flamingo is a two-wheel legged robot featuring a hybrid locomotion design with wheeled mobility and leg-based balancing capabilities. This document covers the physical morphology, joint structure, actuator configurations, and asset files for each variant.

For information about how these robot assets are used in specific locomotion tasks, see [Locomotion Tasks](#4). For details on asset configuration file structure and parameters, see [Asset Configuration Files](#2.3).

---

## Variant Overview

The lab.flamingo extension supports three Flamingo robot variants, each designed for different use cases:

| Variant | Version | Purpose | Asset Path |
|---------|---------|---------|------------|
| **Flamingo** | rev.0.1.4 | Latest research platform with full feature set | `flamingo_rev01_4_1/` |
| **Flamingo Light** | v1.2.1 | Lightweight variant with simplified kinematics | `flamingo_light_v01_2_1/` |
| **Flamingo Edu** | v1 | Educational platform for teaching and experimentation | Uses Light v1 configuration |

All variants share the fundamental two-wheel legged design but differ in mechanical complexity, mass distribution, and actuator specifications.

**Sources:** [README.md:11-12](), [lab/flamingo/assets/flamingo/flamingo_light_v1.py:20]()

---

## Morphology and Joint Structure

### Kinematic Architecture

```mermaid
graph TB
    subgraph "Flamingo Robot Structure"
        base_link["base_link<br/>(Main Body)"]
        
        left_shoulder["left_shoulder_joint<br/>(Position Control)"]
        right_shoulder["right_shoulder_joint<br/>(Position Control)"]
        
        left_shoulder_link["left_shoulder_link"]
        right_shoulder_link["right_shoulder_link"]
        
        left_leg["left_leg_joint<br/>(Fixed/Passive)"]
        right_leg["right_leg_joint<br/>(Fixed/Passive)"]
        
        left_leg_link["left_leg_link"]
        right_leg_link["right_leg_link"]
        
        left_wheel_static["left_wheel_static_link"]
        right_wheel_static["right_wheel_static_link"]
        
        left_wheel["left_wheel_joint<br/>(Velocity Control)"]
        right_wheel["right_wheel_joint<br/>(Velocity Control)"]
        
        left_wheel_link["left_wheel_link<br/>(Contact Surface)"]
        right_wheel_link["right_wheel_link<br/>(Contact Surface)"]
    end
    
    base_link --> left_shoulder
    base_link --> right_shoulder
    
    left_shoulder --> left_shoulder_link
    right_shoulder --> right_shoulder_link
    
    left_shoulder_link --> left_leg
    right_shoulder_link --> right_leg
    
    left_leg --> left_leg_link
    right_leg --> right_leg_link
    
    left_leg_link --> left_wheel_static
    right_leg_link --> right_wheel_static
    
    left_wheel_static --> left_wheel
    right_wheel_static --> right_wheel
    
    left_wheel --> left_wheel_link
    right_wheel --> right_wheel_link
```

**Diagram: Flamingo Robot Kinematic Tree**

The Flamingo robot features a bilateral symmetric structure with the following key components:

- **Base Link**: Central body containing the main mass and IMU reference frame
- **Shoulder Joints**: Actuated revolute joints providing pitch control for leg positioning
- **Leg Joints**: Passive or fixed joints in the linkage structure (may be actuated in rev.0.1.4)
- **Wheel Joints**: Actuated revolute joints providing continuous rotation for wheeled locomotion
- **Wheel Links**: Contact surfaces interacting with terrain

**Sources:** [lab/flamingo/assets/flamingo/flamingo_light_v1.py:38-44](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:25-38]()

---

## Action Space Configuration

### Joint Control Modes

```mermaid
graph LR
    subgraph "Policy Network Output"
        actions["Policy Actions<br/>(4-dimensional)"]
    end
    
    subgraph "Joint Position Actions"
        shoulder_action["Shoulder Actions<br/>scale=1.0"]
        left_shoulder_pos["left_shoulder_joint<br/>(position setpoint)"]
        right_shoulder_pos["right_shoulder_joint<br/>(position setpoint)"]
    end
    
    subgraph "Joint Velocity Actions"
        wheel_action["Wheel Actions<br/>scale=20.0"]
        left_wheel_vel["left_wheel_joint<br/>(velocity setpoint)"]
        right_wheel_vel["right_wheel_joint<br/>(velocity setpoint)"]
    end
    
    actions --> shoulder_action
    actions --> wheel_action
    
    shoulder_action --> left_shoulder_pos
    shoulder_action --> right_shoulder_pos
    
    wheel_action --> left_wheel_vel
    wheel_action --> right_wheel_vel
```

**Diagram: Action Space Mapping**

The Flamingo variants use a hybrid action space:

1. **Joint Position Control** (`JointPositionActionCfg`):
   - Controls: `left_shoulder_joint`, `right_shoulder_joint`
   - Scale: 1.0 (direct position commands)
   - No offset from default position
   - Order preserved for left-right symmetry

2. **Joint Velocity Control** (`JointVelocityActionCfg`):
   - Controls: `left_wheel_joint`, `right_wheel_joint`
   - Scale: 20.0 (amplifies policy output to achieve desired angular velocities)
   - No offset from default velocity
   - Order preserved for left-right symmetry

This hybrid approach enables the robot to balance using shoulder positioning while simultaneously controlling wheel velocities for forward/rotational motion.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:22-38](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py:165-178]()

---

## Actuator Specifications

### Flamingo Light v1 Configuration

The Flamingo Light v1 uses `DelayedPDActuatorCfg` for both joint groups, simulating realistic actuator delays and PD control characteristics.

#### Shoulder Joint Actuators

| Parameter | Value | Description |
|-----------|-------|-------------|
| Joint Names | `left_shoulder_joint`, `right_shoulder_joint` | Bilateral shoulder actuators |
| Control Type | Position (PD Controller) | Tracks position setpoints |
| Stiffness (Kp) | 65.0 N⋅m/rad | Proportional gain |
| Damping (Kd) | 1.0 N⋅m⋅s/rad | Derivative gain |
| Effort Limit | 17.0 N⋅m | Maximum torque output |
| Velocity Limit | 40.0 rad/s | Maximum angular velocity |
| Min Delay | 0 steps (0.0 ms) | Minimum actuation delay |
| Max Delay | 4 steps (20.0 ms) | Maximum actuation delay |
| Friction | 0.0 N⋅m | Joint friction coefficient |
| Armature | 0.01 kg⋅m² | Rotor inertia |

#### Wheel Joint Actuators

| Parameter | Value | Description |
|-----------|-------|-------------|
| Joint Names | `left_wheel_joint`, `right_wheel_joint` | Bilateral wheel actuators |
| Control Type | Velocity (PD Controller) | Tracks velocity setpoints |
| Stiffness (Kp) | 0.0 N⋅m/rad | No position feedback |
| Damping (Kd) | 0.5 N⋅m⋅s/rad | Velocity damping only |
| Effort Limit | 17.0 N⋅m | Maximum torque output |
| Velocity Limit | 40.0 rad/s | Maximum angular velocity |
| Min Delay | 0 steps (0.0 ms) | Minimum actuation delay |
| Max Delay | 4 steps (20.0 ms) | Maximum actuation delay |
| Friction | 0.0 N⋅m | Joint friction coefficient |
| Armature | 0.01 kg⋅m² | Rotor inertia |

**Key Design Choices:**

- **Shoulder Joints**: High stiffness (65.0) enables precise position control for balancing
- **Wheel Joints**: Zero stiffness with damping-only control implements pure velocity tracking
- **Delay Randomization**: Random delays between 0-4 physics steps (0-20 ms) simulate actuator latency for robust policy training

**Sources:** [lab/flamingo/assets/flamingo/flamingo_light_v1.py:47-84]()

---

## Asset Configuration and Initial State

### USD Asset Files

The robot assets are stored as Universal Scene Description (USD) files, which must be manually extracted after repository cloning:

```
lab/flamingo/assets/data/Robots/Flamingo/
├── flamingo_rev01_4_1/
│   └── [USD files for rev.0.1.4]
├── flamingo_light_v01_2_1/
│   └── flamingo_light_v01_2_1_merge_joints.usd
└── flamingo_edu_v1/
    └── [USD files for Edu v1]
```

**Note:** Due to Git limitations with USD file formats, these assets must be manually unzipped in their respective directories after installation.

**Sources:** [README.md:74-78](), [lab/flamingo/assets/flamingo/flamingo_light_v1.py:20]()

### Initial State Configuration

The `ArticulationCfg.InitialStateCfg` defines the spawn state for Flamingo Light v1:

```mermaid
graph TB
    subgraph "Spawn Configuration"
        pos["Position<br/>(0.0, 0.0, 0.135)"]
        
        joint_pos["Joint Positions"]
        left_sh["left_shoulder_joint: 0.0 rad"]
        right_sh["right_shoulder_joint: 0.0 rad"]
        left_wh["left_wheel_joint: 0.0 rad"]
        right_wh["right_wheel_joint: 0.0 rad"]
        
        joint_vel["Joint Velocities<br/>All joints: 0.0 rad/s"]
    end
    
    pos --> joint_pos
    joint_pos --> left_sh
    joint_pos --> right_sh
    joint_pos --> left_wh
    joint_pos --> right_wh
    joint_pos --> joint_vel
```

**Diagram: Flamingo Light v1 Initial State**

- **Base Position**: 0.135 m above ground level (standing height)
- **Joint Positions**: All joints initialized to zero (neutral configuration)
- **Joint Velocities**: All joints start at rest

This neutral initial state is then randomized by reset events during training (see [Actions, Commands, and Events](#3.4)).

**Sources:** [lab/flamingo/assets/flamingo/flamingo_light_v1.py:36-45]()

---

## Rigid Body and Articulation Properties

### Physical Simulation Parameters

The `spawn` configuration defines physical properties for simulation:

| Property | Value | Purpose |
|----------|-------|---------|
| `disable_gravity` | `False` | Robot subject to gravity |
| `linear_damping` | 0.0 | No artificial linear velocity damping |
| `angular_damping` | 0.0 | No artificial angular velocity damping |
| `max_linear_velocity` | 1000.0 m/s | Numerical stability limit |
| `max_angular_velocity` | 1000.0 rad/s | Numerical stability limit |
| `max_depenetration_velocity` | 1.0 m/s | Contact resolution velocity |

### Articulation Root Properties

| Property | Value | Purpose |
|----------|-------|---------|
| `enabled_self_collisions` | `False` | Disable collisions between robot links |
| `solver_position_iteration_count` | 4 | Position constraint solver iterations |
| `solver_velocity_iteration_count` | 1 | Velocity constraint solver iterations |

### Soft Joint Limits

- **Factor**: 0.8
- **Effect**: Joint position limits enforced with 80% of maximum range to prevent hard constraint violations

**Sources:** [lab/flamingo/assets/flamingo/flamingo_light_v1.py:19-46]()

---

## Variant-Specific Observations

### Observation Filtering by Variant

Different Flamingo variants expose different joint sets in observations. For the Flamingo Edu/Light configuration:

**Stack Policy Observations:**
```python
joint_pos: [".*_shoulder_joint"]  # Only shoulder joints
joint_vel: [".*_shoulder_joint", ".*_wheel_joint"]  # Shoulders + wheels
```

**Stack Critic Observations:**
```python
joint_pos: [".*_shoulder_joint"]  # Only shoulder joints  
joint_vel: [".*_shoulder_joint", ".*_wheel_joint"]  # Shoulders + wheels
```

This filtered observation space simplifies the learning problem by excluding passive leg joints from proprioceptive observations, focusing the policy on actuated degrees of freedom.

**Note:** The full Flamingo rev.0.1.4 may include additional leg joint observations if those joints are actuated.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:142-145]()

---

## Comparison with Humanoid Platform

While Flamingo variants use a two-wheel legged design, the `lab.flamingo` extension also supports a bipedal humanoid robot (see [Humanoid Robot](#2.2)). Key architectural differences:

| Feature | Flamingo Variants | Humanoid Robot |
|---------|-------------------|----------------|
| **Locomotion Mode** | Hybrid wheeled-legged | Bipedal walking |
| **Contact Points** | 2 (wheels) | 2 (feet) |
| **Primary Actuation** | Shoulder position + wheel velocity | Joint position control |
| **Morphology** | Bilateral symmetric, compact | Arms + legs + torso |
| **Use Cases** | Fast planar locomotion, balancing | Rough terrain walking, complex gaits |

The Flamingo's wheeled design enables higher speeds and energy efficiency on flat terrain, while sacrificing the terrain adaptability of bipedal walking.

**Sources:** High-level system diagrams (Diagram 2)

---

# Page: Humanoid Robot

# Humanoid Robot

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml](lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml)
- [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/humanoid_rev_2_1_0.zip](lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/humanoid_rev_2_1_0.zip)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py)

</details>



This document describes the humanoid robot platform (revision 2.1.0) used in the lab.flamingo extension for bipedal locomotion tasks. The humanoid features a full-body articulated structure with arms, legs, and torso, designed for velocity tracking on rough terrain. For information about the two-wheel legged Flamingo robot variants, see [Flamingo Robot Variants](#2.1). For asset configuration file structure applicable to all robots, see [Asset Configuration Files](#2.3).

## Physical Structure and Morphology

The humanoid robot consists of a bipedal articulated structure with distinct upper body (arms, torso) and lower body (legs) subsystems. The design emphasizes walking locomotion on complex terrain without wheeled components.

### Joint Hierarchy

```mermaid
graph TD
    Base["pelvis_link<br/>(root)"]
    
    Base --> Torso["torso_link<br/>torso_joint"]
    
    Base --> LeftHipYaw["left_hip_yaw_link<br/>left_hip_yaw_joint"]
    Base --> RightHipYaw["right_hip_yaw_link<br/>right_hip_yaw_joint"]
    
    LeftHipYaw --> LeftHipRoll["left_hip_roll_link<br/>left_hip_roll_joint"]
    RightHipYaw --> RightHipRoll["right_hip_roll_link<br/>right_hip_roll_joint"]
    
    LeftHipRoll --> LeftHipPitch["left_hip_pitch_link<br/>left_hip_pitch_joint"]
    RightHipRoll --> RightHipPitch["right_hip_pitch_link<br/>right_hip_pitch_joint"]
    
    LeftHipPitch --> LeftKnee["left_knee_link<br/>left_knee_joint"]
    RightHipPitch --> RightKnee["right_knee_link<br/>right_knee_joint"]
    
    LeftKnee --> LeftAnklePitch["left_ankle_pitch_link<br/>left_ankle_pitch_joint"]
    RightKnee --> RightAnklePitch["right_ankle_pitch_link<br/>right_ankle_pitch_joint"]
    
    LeftAnklePitch --> LeftAnkleRoll["left_ankle_roll_link<br/>left_ankle_roll_joint"]
    RightAnklePitch --> RightAnkleRoll["right_ankle_roll_link<br/>right_ankle_roll_joint"]
    
    Torso --> LeftShoulderPitch["left_shoulder_pitch_link<br/>left_shoulder_pitch_joint"]
    Torso --> RightShoulderPitch["right_shoulder_pitch_link<br/>right_shoulder_pitch_joint"]
    
    LeftShoulderPitch --> LeftShoulderRoll["left_shoulder_roll_link<br/>left_shoulder_roll_joint"]
    RightShoulderPitch --> RightShoulderRoll["right_shoulder_roll_link<br/>right_shoulder_roll_joint"]
    
    LeftShoulderRoll --> LeftShoulderYaw["left_shoulder_yaw_link<br/>left_shoulder_yaw_joint"]
    RightShoulderRoll --> RightShoulderYaw["right_shoulder_yaw_link<br/>right_shoulder_yaw_joint"]
    
    LeftShoulderYaw --> LeftElbowPitch["left_elbow_pitch_link<br/>left_elbow_pitch_joint"]
    RightShoulderYaw --> RightElbowPitch["right_elbow_pitch_link<br/>right_elbow_pitch_joint"]
    
    LeftElbowPitch --> LeftElbowYaw["left_elbow_yaw_link<br/>left_elbow_yaw_joint"]
    RightElbowPitch --> RightElbowYaw["right_elbow_yaw_link<br/>right_elbow_yaw_joint"]
```

**Joint Groups:**
- **Lower Body (Per Leg):** 6 DoF - hip yaw, hip roll, hip pitch, knee, ankle pitch, ankle roll
- **Upper Body (Per Arm):** 5 DoF - shoulder pitch, shoulder roll, shoulder yaw, elbow pitch, elbow yaw
- **Torso:** 1 DoF - torso joint connecting pelvis to upper body
- **Total:** 23 actuated joints

The end-effectors for ground contact are the `*_ankle_roll_link` bodies, which act as the feet in the bipedal gait.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:36-38](), [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:58](), [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:73-81]()

## Asset Configuration

### URDF and USD Conversion

The humanoid robot asset is defined through URDF-to-USD conversion pipeline configured in `config.yaml`:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Asset Version | `humanoid_rev_2_1_0` | Revision 2.1.0 of humanoid design |
| Asset Path | `humanoid_rev_2_1_0.urdf` | Source URDF file |
| USD Output | `humanoid_rev_2_1_0.usd` | Converted USD asset |
| Merge Fixed Joints | `true` | Simplifies kinematic structure |
| Fix Base | `false` | Floating base for locomotion |
| Convert Mimic Joints | `false` | No mimic joint conversions |
| Self Collision | `false` | Inter-link collision disabled |
| Collider Type | `convex_hull` | Collision mesh approximation |

**Sources:** [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml:1-23]()

### Actuator Configuration

```mermaid
graph LR
    subgraph "Joint Drive Configuration"
        DriveType["drive_type: force"]
        TargetType["target_type: position"]
        Stiffness["stiffness: 100.0"]
        Damping["damping: 1.0"]
    end
    
    subgraph "Control Action"
        ActionCfg["ActionsCfg.joint_pos<br/>JointPositionActionCfg"]
        Scale["scale: 0.5"]
        UseOffset["use_default_offset: True"]
    end
    
    subgraph "Applied Joints"
        AllJoints["joint_names: ['.*']<br/>All 23 actuated joints"]
    end
    
    DriveType --> ActionCfg
    TargetType --> ActionCfg
    Stiffness --> ActionCfg
    Damping --> ActionCfg
    
    ActionCfg --> Scale
    ActionCfg --> UseOffset
    ActionCfg --> AllJoints
```

All humanoid joints use **force-driven position control** with uniform PD gains. The action space applies a 0.5 scaling factor to policy outputs and uses default joint positions as offsets, allowing the policy to output small deviations from nominal posture.

**Sources:** [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml:11-16](), [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py:115-119]()

## Humanoid-Specific Task Configuration

### Environment Setup: HumanoidRoughEnvCfg

The `HumanoidRoughEnvCfg` class specializes `LocomotionVelocityRoughEnvCfg` for humanoid locomotion on procedurally generated rough terrain.

```mermaid
graph TB
    Base["LocomotionVelocityRoughEnvCfg<br/>Base velocity tracking environment"]
    
    Humanoid["HumanoidRoughEnvCfg<br/>Humanoid specialization"]
    
    Base --> Humanoid
    
    subgraph "Robot Configuration"
        RobotAsset["scene.robot = HUMANOID_CFG<br/>prim_path: '{ENV_REGEX_NS}/Robot'"]
    end
    
    subgraph "Event Modifications"
        PushRobot["push_robot = None<br/>Disable external disturbances"]
        BaseMass["add_base_mass<br/>body_names: ['torso_link']<br/>mass_range: (-0.75, 2.0) kg"]
        ResetJoints["reset_robot_joints<br/>position_range: (-0.1, 0.1)"]
        PhysicsMaterial["physics_material<br/>body_names: ['.*_link']<br/>static_friction: (0.3, 1.0)<br/>dynamic_friction: (0.3, 0.8)"]
    end
    
    subgraph "Command Configuration"
        VelCmd["base_velocity<br/>lin_vel_x: (0.0, 1.0)<br/>lin_vel_y: (-0.0, 0.0)<br/>ang_vel_z: (-1.0, 1.0)<br/>resampling: (3.0, 5.0) s"]
    end
    
    subgraph "Termination Conditions"
        BaseContact["base_contact<br/>body_names: ['torso_link', 'pelvis_link']<br/>threshold: 1.0 N"]
    end
    
    Humanoid --> RobotAsset
    Humanoid --> PushRobot
    Humanoid --> BaseMass
    Humanoid --> ResetJoints
    Humanoid --> PhysicsMaterial
    Humanoid --> VelCmd
    Humanoid --> BaseContact
```

**Key Differences from Flamingo Configuration:**
- **No Push Disturbances:** `push_robot` event disabled (line 116) since bipedal balance is more sensitive to external forces
- **Torso-Based Mass Randomization:** Base mass added to `torso_link` instead of hip links (line 122)
- **Body Contact Termination:** Episodes terminate if `torso_link` or `pelvis_link` contacts ground (lines 149-152)
- **Forward-Only Commands:** `lin_vel_y` constrained to 0.0 for sagittal plane walking (line 144)

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:104-153]()

### Humanoid Reward Structure

The `HumanoidRewardsCfg` defines specialized reward terms for bipedal locomotion, emphasizing proper gait patterns and body coordination.

#### Velocity Tracking Rewards

```python
track_lin_vel_xy_exp = RewTerm(
    func=mdp_walk.track_lin_vel_xy_yaw_frame_exp,
    weight=2.0,
    params={"command_name": "base_velocity", "std": 0.5}
)

track_ang_vel_z_exp = RewTerm(
    func=mdp_walk.track_ang_vel_z_world_exp, 
    weight=1.0, 
    params={"command_name": "base_velocity", "std": 0.5}
)
```

Uses **yaw frame** for linear velocity tracking (`track_lin_vel_xy_yaw_frame_exp`) instead of body frame, allowing independent control of body orientation and translation direction.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:24-31]()

#### Bipedal Gait Rewards

| Reward Term | Weight | Function | Purpose |
|-------------|--------|----------|---------|
| `feet_air_time` | 1.0 | `feet_air_time_positive_biped` | Encourages proper swing phase with minimum 0.4s air time |
| `feet_slide` | -0.4 | `feet_slide` | Penalizes foot slippage during stance phase |

The `feet_air_time_positive_biped` function specifically targets bipedal gait with alternating foot contact, using `*_ankle_roll_link` bodies as contact sensors.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:32-48]()

#### Posture and Stability Rewards

```mermaid
graph LR
    subgraph "Joint Deviation Penalties"
        HipDeviation["joint_deviation_hip<br/>weight: -0.15<br/>joint: *_hip_roll_joint"]
        ArmDeviation["joint_deviation_arms<br/>weight: -0.15<br/>joints: shoulder/elbow joints"]
        TorsoDeviation["joint_deviation_torso<br/>weight: -0.1<br/>joint: torso_joint"]
    end
    
    subgraph "Orientation Penalties"
        FlatOrientation["flat_orientation_l2<br/>weight: -5.0<br/>Penalize pitch/roll tilt"]
        AngVelXY["ang_vel_xy_l2<br/>weight: -0.05<br/>Penalize unwanted rotation"]
    end
    
    subgraph "Joint Limit Penalties"
        DofLimits["dof_pos_limits<br/>weight: -1.0<br/>joints: hip_yaw, hip_roll,<br/>ankle_pitch, ankle_roll"]
    end
```

The humanoid configuration penalizes deviation of **non-essential joints** from default positions:
- **Hip Roll Joints:** Maintain neutral lateral hip angle (line 62-66)
- **Arm Joints:** Keep arms in default configuration (lines 67-82)
- **Torso Joint:** Minimize torso bending (lines 83-87)

This encourages the policy to use primarily hip pitch, knee, and ankle pitch for forward locomotion while keeping other joints near their nominal poses.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:55-96]()

#### Efficiency Rewards

| Reward Term | Weight | Target Joints | Description |
|-------------|--------|---------------|-------------|
| `joint_torques_l2` | 0.0 | Hip, knee, ankle | Torque penalty (disabled by default) |
| `dof_acc_l2` | -1.5e-7 | Hip, knee | Penalize joint acceleration |
| `action_rate_l2` | -0.01 | All joints | Penalize rapid action changes |

The acceleration penalty targets only hip and knee joints (line 99), allowing faster ankle movements for balance recovery.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:98-100]()

## Sensor Configuration

The humanoid uses the same sensor suite as Flamingo robots but with different attachment points and termination conditions:

```mermaid
graph TB
    subgraph "Sensors"
        HeightScanner["height_scanner<br/>RayCasterCfg<br/>attach: torso_link<br/>pattern: 0.8x0.8m grid<br/>resolution: 0.07m"]
        
        ContactForces["contact_forces<br/>ContactSensorCfg<br/>track: .*_ankle_roll_link<br/>history_length: 3<br/>track_air_time: True"]
    end
    
    subgraph "Observations"
        HeightScan["height_scan<br/>NoneStackPolicy/Critic<br/>clip: (-1.0, 1.0)"]
        
        Contacts["Contact state<br/>NoneStackCritic<br/>for gait analysis"]
    end
    
    HeightScanner --> HeightScan
    ContactForces --> Contacts
    
    subgraph "Terminations"
        IllegalContact["illegal_contact<br/>sensor_cfg: contact_forces<br/>body_names: torso_link, pelvis_link<br/>threshold: 1.0 N"]
    end
    
    ContactForces --> IllegalContact
```

**Height Scanner:** Attached to `torso_link` at the humanoid's center of mass, providing terrain height information for stepping (line 67 in velocity_env_cfg.py).

**Contact Sensors:** Track all links (`.*`) but gait rewards specifically use `.*_ankle_roll_link` contacts to identify stance/swing phases (line 74 in velocity_env_cfg.py).

**Termination:** Detects illegal contact on `torso_link` and `pelvis_link` to terminate episodes where the humanoid falls (lines 149-152 in rough_env_stand_walk_cfg.py).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py:66-74](), [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:149-152]()

## Play Configuration: HumanoidRoughEnvCfg_PLAY

The `HumanoidRoughEnvCfg_PLAY` variant adapts the training environment for evaluation and visualization:

| Parameter | Training Value | Play Value | Rationale |
|-----------|----------------|------------|-----------|
| `episode_length_s` | 20.0 | 20.0 | Same duration |
| `num_envs` | 4096 | 100 | Fewer parallel environments |
| `env_spacing` | 2.5 | 2.5 | Same spacing |
| `terrain_generator.num_rows` | Variable | 5 | Smaller terrain grid |
| `terrain_generator.num_cols` | Variable | 5 | Smaller terrain grid |
| `max_init_terrain_level` | 5 | `None` | Random spawn across all levels |
| `enable_corruption` (observations) | `True` | `False` | No sensor noise |
| `randomize_joint_actuator_gains` | Enabled | `None` | No actuator randomization |
| `add_base_mass` range | (-0.75, 2.0) | (-0.75, 1.0) | Reduced mass range |
| `reset_robot_joints` range | (-0.1, 0.1) | (-0.15, 0.15) | Increased initial perturbation |

The play configuration disables domain randomization techniques (observation noise, actuator gain variation) while maintaining or increasing initial state randomization to test policy robustness.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:156-222]()

## Integration with Velocity Tracking Tasks

The humanoid robot integrates with the velocity tracking task system through the `HumanoidRoughEnvCfg` configuration. For details on:
- **Velocity command generation:** See [Velocity Tracking Tasks](#4.1)
- **Observation stacking:** See [Observation Stacking](#6.2)
- **Terrain curriculum:** See [Terrain and Scene Setup](#3.5)
- **Training pipeline:** See [Training Pipeline](#5.1)

The humanoid's bipedal morphology requires specialized reward tuning compared to Flamingo's wheeled-leg hybrid design, but both robots share the same underlying `ManagerBasedRLEnv` architecture and observation/action space structure.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py:104-153]()

---

# Page: Asset Configuration Files

# Asset Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml](lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml)
- [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/humanoid_rev_2_1_0.zip](lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/humanoid_rev_2_1_0.zip)
- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)

</details>



This document explains the USD/URDF asset file structure, config.yaml conversion parameters, actuator gain specifications, and collision properties used to define robot assets in the lab.flamingo extension. These configuration files determine how robots are loaded into Isaac Sim and how their physics, actuation, and collision behaviors are simulated.

For information about specific robot variants and their joint configurations, see page 2.1 (Flamingo Robot Variants) and page 2.2 (Humanoid Robot). For how these assets are integrated into environment configurations, see page 3.1 (Environment Configuration Classes).

## Asset File Structure and Organization

Robot assets in lab.flamingo follow a standardized directory hierarchy that separates source files (URDF), intermediate conversion files (config.yaml), and final simulation assets (USD).

**Asset Directory Structure**

```mermaid
graph TB
    subgraph "Asset Organization"
        DataDir["FLAMINGO_ASSETS_DATA_DIR<br/>lab/flamingo/assets/data/Robots/Flamingo"]
        
        subgraph "Flamingo Light v1"
            FLV1Dir["flamingo_light_v01_2_1/"]
            FLV1USD["flamingo_light_v01_2_1_merge_joints.usd"]
            FLV1URDF["urdf/flamingo_light_v01_2_1.urdf"]
            FLV1Config["config.yaml"]
        end
        
        subgraph "Humanoid rev 2.1.0"
            HumDir["humanoid_rev_2_1_0/"]
            HumZip["humanoid_rev_2_1_0.zip"]
            HumUSD["humanoid_rev_2_1_0.usd"]
            HumURDF["urdf/humanoid_rev_2_1_0.urdf"]
            HumConfig["config.yaml"]
        end
        
        subgraph "Python Configuration"
            PyModule["lab/flamingo/assets/flamingo/"]
            FlamingoLightPy["flamingo_light_v1.py"]
            HumanoidPy["humanoid.py"]
        end
    end
    
    DataDir --> FLV1Dir
    DataDir --> HumDir
    
    FLV1Dir --> FLV1USD
    FLV1Dir --> FLV1URDF
    FLV1Dir --> FLV1Config
    
    HumDir --> HumZip
    HumZip --> HumUSD
    HumZip --> HumURDF
    HumZip --> HumConfig
    
    PyModule --> FlamingoLightPy
    PyModule --> HumanoidPy
    
    FlamingoLightPy --> FLV1USD
    HumanoidPy --> HumUSD
```

The asset directory `FLAMINGO_ASSETS_DATA_DIR` is defined at [lab/flamingo/assets/flamingo/__init__.py:19-21]() and points to `lab/flamingo/assets/data`. Within this directory, robot-specific subdirectories contain:

- **URDF files**: Original robot descriptions in URDF format
- **config.yaml**: Conversion parameters for URDF to USD conversion
- **USD files**: Final simulation-ready Universal Scene Description files
- **Python modules**: Isaac Lab `ArticulationCfg` wrappers that reference the USD files

Sources: [lab/flamingo/assets/flamingo/__init__.py:16-21](), [lab/flamingo/assets/flamingo/flamingo_light_v1.py:15]()

## config.yaml: URDF to USD Conversion Parameters

The `config.yaml` file controls how URDF files are converted to USD format using Isaac Lab's asset conversion utilities. This file specifies paths, physics properties, joint drive parameters, and collision generation settings.

**config.yaml Structure for Humanoid Robot**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `asset_path` | Path to URDF file | Source robot description |
| `usd_dir` | Output directory path | Where to save converted USD |
| `usd_file_name` | `humanoid_rev_2_1_0.usd` | Output filename |
| `force_usd_conversion` | `true` | Regenerate USD even if exists |
| `make_instanceable` | `true` | Enable USD instancing for performance |
| `fix_base` | `false` | Whether to fix base link (floating base) |
| `merge_fixed_joints` | `true` | Combine fixed joints into parent link |
| `convert_mimic_joints_to_normal_joints` | `false` | Handle mimic joint conversion |
| `joint_drive.drive_type` | `force` | Force-based actuation |
| `joint_drive.target_type` | `position` | Position control target |
| `joint_drive.gains.stiffness` | `100.0` | Default joint stiffness (N⋅m/rad) |
| `joint_drive.gains.damping` | `1.0` | Default joint damping (N⋅m⋅s/rad) |
| `collider_type` | `convex_hull` | Collision mesh approximation |
| `self_collision` | `false` | Enable self-collision detection |
| `replace_cylinders_with_capsules` | `false` | Collision geometry optimization |
| `collision_from_visuals` | `false` | Generate collision from visual meshes |

The conversion process is typically executed once during asset preparation. The resulting USD file is then referenced by Python `ArticulationCfg` classes. The `merge_fixed_joints` option is particularly important for Flamingo robots, which use intermediate static links between actuated joints and wheels.

Sources: [lab/flamingo/assets/data/Robots/Flamingo/humanoid_rev_2_1_0/config.yaml:1-24]()

## ArticulationCfg: Isaac Lab Robot Configuration

The `ArticulationCfg` class wraps USD files and defines runtime physics properties, initial states, and actuator configurations. This Python-based configuration layer sits above the USD file and is used directly by environment configurations.

**ArticulationCfg Structure for Flamingo Light v1**

```mermaid
graph TB
    subgraph "ArticulationCfg Components"
        FLAMINGO_CFG["FLAMINGO_CFG<br/>ArticulationCfg"]
        
        subgraph "spawn: UsdFileCfg"
            USDPath["usd_path<br/>flamingo_light_v01_2_1_merge_joints.usd"]
            ContactSensors["activate_contact_sensors: True"]
            RigidProps["rigid_props<br/>RigidBodyPropertiesCfg"]
            ArticProps["articulation_props<br/>ArticulationRootPropertiesCfg"]
        end
        
        subgraph "init_state: InitialStateCfg"
            InitPos["pos: 0.0, 0.0, 0.135"]
            InitJointPos["joint_pos<br/>left_shoulder_joint: 0.0<br/>right_shoulder_joint: 0.0<br/>wheel_joints: 0.0"]
            InitJointVel["joint_vel: 0.0"]
        end
        
        subgraph "actuators"
            JointsAct["joints<br/>DelayedPDActuatorCfg<br/>shoulder joints"]
            WheelsAct["wheels<br/>DelayedPDActuatorCfg<br/>wheel joints"]
        end
    end
    
    FLAMINGO_CFG --> USDPath
    FLAMINGO_CFG --> ContactSensors
    FLAMINGO_CFG --> RigidProps
    FLAMINGO_CFG --> ArticProps
    FLAMINGO_CFG --> InitPos
    FLAMINGO_CFG --> InitJointPos
    FLAMINGO_CFG --> InitJointVel
    FLAMINGO_CFG --> JointsAct
    FLAMINGO_CFG --> WheelsAct
```

Key configuration sections defined at [lab/flamingo/assets/flamingo/flamingo_light_v1.py:18-85]():

1. **spawn**: `UsdFileCfg` loads the USD file and sets contact sensors, rigid body properties, and articulation solver properties
2. **init_state**: `InitialStateCfg` defines spawn position (z=0.135m) and default joint angles
3. **actuators**: Dictionary of `DelayedPDActuatorCfg` entries for different joint groups
4. **soft_joint_pos_limit_factor**: Scales joint position limits (0.8 = 80% of URDF limits)

Sources: [lab/flamingo/assets/flamingo/flamingo_light_v1.py:18-85]()

## Actuator Configuration: DelayedPDActuatorCfg

The `DelayedPDActuatorCfg` class defines actuator models that simulate real motor characteristics including PD control gains, effort/velocity limits, communication delays, and mechanical properties like friction and armature.

**Actuator Parameters for Flamingo Light v1**

| Actuator Group | Joint Pattern | Stiffness (K) | Damping (D) | Friction | Armature | Effort Limit | Velocity Limit | Delay Range |
|----------------|---------------|---------------|-------------|----------|----------|--------------|----------------|-------------|
| `joints` | `.*_shoulder_joint` | 65.0 N⋅m/rad | 1.0 N⋅m⋅s/rad | 0.0 N⋅m | 0.01 kg⋅m² | 17.0 N⋅m | 40.0 rad/s | 0-4 steps |
| `wheels` | `.*_wheel_joint` | 0.0 N⋅m/rad | 0.5 N⋅m⋅s/rad | 0.0 N⋅m | 0.01 kg⋅m² | 17.0 N⋅m | 40.0 rad/s | 0-4 steps |

**Actuator Gain Specifications**

```mermaid
graph LR
    subgraph "PD Controller Model"
        TargetPos["Target Position<br/>θ_des"]
        CurrentPos["Current Position<br/>θ_actual"]
        CurrentVel["Current Velocity<br/>ω_actual"]
        
        PosError["Position Error<br/>e = θ_des - θ_actual"]
        
        PGain["Proportional Gain<br/>K × e"]
        DGain["Derivative Gain<br/>D × ω_actual"]
        
        Torque["Output Torque<br/>τ = K×e - D×ω - f"]
        
        Friction["Friction<br/>f"]
        Armature["Armature Inertia<br/>J"]
    end
    
    TargetPos --> PosError
    CurrentPos --> PosError
    PosError --> PGain
    CurrentVel --> DGain
    
    PGain --> Torque
    DGain --> Torque
    Friction --> Torque
    
    Torque --> Armature
```

Key actuator properties defined at [lab/flamingo/assets/flamingo/flamingo_light_v1.py:47-84]():

- **stiffness**: Proportional gain for position control (K in PD controller)
- **damping**: Derivative gain that opposes velocity (D in PD controller)
- **friction**: Constant friction torque (currently 0.0 for both groups)
- **armature**: Rotor inertia added to joint inertia (0.01 kg⋅m²)
- **min_delay / max_delay**: Simulates communication latency (0-20ms range at 5ms sim dt)

The shoulder joints use high stiffness (65.0) for position control, while wheel joints use zero stiffness with only damping (0.5) for velocity control. This configuration reflects that wheels are velocity-controlled while shoulder joints maintain specific angles.

Sources: [lab/flamingo/assets/flamingo/flamingo_light_v1.py:47-84]()

## Configuration Validation and Metadata Tracking

The asset system implements comprehensive validation and tracking mechanisms to ensure configuration consistency across different deployment scenarios. The validation system checks extension metadata, verifies dependency compatibility, and maintains version consistency.

| Validation Component | Implementation | Purpose |
|---------------------|----------------|---------|
| Version Tracking | `__version__ = FLAMINGO_ASSETS_METADATA["package"]["version"]` | Semantic version management |
| Dependency Check | Extension TOML parsing | Isaac Lab compatibility |
| Asset Discovery | Directory path validation | Resource availability |
| Import Validation | Conditional robot imports | Variant availability |

The metadata tracking system ensures that all asset configurations maintain compatibility with the underlying Isaac Lab framework while supporting extensibility for new robot variants and deployment scenarios.

Sources: [lab/flamingo/assets/flamingo/__init__.py:27](), [config/extension.toml:21-27]()

---

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



## Purpose and Scope

The Environment System defines the complete Markov Decision Process (MDP) configuration for locomotion tasks in the lab.flamingo extension. It builds on Isaac Lab's `ManagerBasedRLEnv` base class by providing modular, composable configuration classes that specify robot assets, observation groups, reward functions, command generators, event handlers, and terrain setups.

This page provides a comprehensive overview of the environment configuration architecture and how MDP components are structured. For detailed information about specific subsystems, see:
- [Observation System](#3.2) - Four-group observation architecture details
- [Reward System](#3.3) - Reward term implementation and weights
- [Actions, Commands, and Events](#3.4) - Control interfaces and event handling
- [Terrain and Scene Setup](#3.5) - Terrain generation and sensor placement
- [Task Registration](#3.6) - How environments are registered with gym.make

**Sources:** High-level system architecture diagrams, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:1-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:1-353]()

---

## Configuration Hierarchy

Environment configurations are organized in a hierarchical class structure using `@configclass` decorators. Each task inherits from a base environment configuration and customizes specific components.

```mermaid
graph TD
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>(Isaac Lab base class)"]
    
    LocomotionVelocityFlatEnvCfg["LocomotionVelocityFlatEnvCfg<br/>Base flat terrain velocity tasks"]
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>Base rough terrain velocity tasks"]
    
    FlamingoFlatStandDrive["FlamingoFlatEnvCfg<br/>flat_env_stand_drive_cfg.py<br/>Basic locomotion on flat plane"]
    FlamingoFlatTrackJump["FlamingoFlatEnvCfg<br/>flat_env_track_jump_cfg.py<br/>Jumping with event-based rewards"]
    FlamingoFlatTrackZ["FlamingoFlatEnvCfg<br/>flat_env_track_z_cfg.py<br/>Height tracking commands"]
    
    FlamingoRoughStandDrive["FlamingoRoughEnvCfg<br/>rough_env_stand_drive_cfg.py<br/>Locomotion on procedural terrain"]
    
    FlamingoFlatStandDrive_PLAY["FlamingoFlatEnvCfg_PLAY<br/>Reduced randomization<br/>Visualization enabled"]
    FlamingoRoughStandDrive_PLAY["FlamingoRoughEnvCfg_PLAY<br/>Smaller scene<br/>Disabled noise"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityFlatEnvCfg
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatStandDrive
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatTrackJump
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatTrackZ
    
    LocomotionVelocityRoughEnvCfg --> FlamingoRoughStandDrive
    
    FlamingoFlatStandDrive --> FlamingoFlatStandDrive_PLAY
    FlamingoRoughStandDrive --> FlamingoRoughStandDrive_PLAY
```

Each environment configuration typically includes:
- `SceneCfg` - Robot asset, sensors, terrain definition
- `ObservationsCfg` - Four observation groups (see [Observation System](#3.2))
- `RewardsCfg` - Weighted reward terms
- `CommandsCfg` - Command generators (velocity, position, events)
- `EventsCfg` - Reset, randomization, interval events
- `TerminationsCfg` - Episode termination conditions
- `CurriculumCfg` - Adaptive difficulty progression

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:12-16](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:13-17]()

---

## Scene Definition

The scene defines the physical simulation environment including the robot articulation, sensors, and terrain. Scene components are configured in the `__post_init__` method after parent class initialization.

```mermaid
graph LR
    subgraph "SceneCfg Components"
        Robot["robot<br/>ArticulationCfg<br/>FLAMINGO_CFG / HUMANOID_CFG"]
        Terrain["terrain<br/>TerrainImporterCfg<br/>plane / ROUGH_TERRAINS_CFG"]
        
        subgraph "Sensors"
            HeightScanner["height_scanner<br/>RayCasterCfg<br/>0.8×0.8m grid"]
            BaseHeight["base_height_scanner<br/>RayCasterCfg<br/>0.025×0.025m fine"]
            WheelHeight["left/right_wheel_height_scanner<br/>RayCasterCfg<br/>0.025×0.025m fine"]
            ContactForces["contact_forces<br/>ContactSensorCfg<br/>history_length: 3"]
            MaskSensors["left/right_mask_sensor<br/>LiftMaskCfg<br/>gradient_threshold: 0.03"]
        end
    end
    
    Robot --> PhysicsEngine["Isaac Sim Physics Engine"]
    Terrain --> PhysicsEngine
    
    HeightScanner --> ObservationSystem["Observation Functions"]
    BaseHeight --> ObservationSystem
    WheelHeight --> ObservationSystem
    ContactForces --> ObservationSystem
    MaskSensors --> ObservationSystem
```

### Robot Configuration

The robot asset is specified using the `replace()` method to set the prim path:

```python
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Available robot configurations:
- `FLAMINGO_CFG` - Full Flamingo robot (rev.0.1.4, rev.03_1_1)
- `FLAMINGO_LIGHT_CFG` - Lightweight educational variant
- `HUMANOID_CFG` - Bipedal humanoid robot

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:138-156](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:213-226]()

### Sensor Configuration

Sensors can be selectively disabled by setting them to `None` in `__post_init__`. This is common for flat terrain tasks that don't require height scanning:

```python
# Disable height scanners for flat terrain
self.scene.height_scanner = None
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:148-161](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:158-169]()

### Terrain Configuration

Terrain type is specified in the scene configuration:

| Terrain Type | Configuration | Use Case |
|--------------|--------------|----------|
| `"plane"` | `terrain_generator = None` | Flat ground tasks (stand_drive, track_jump, track_z) |
| `ROUGH_TERRAINS_CFG` | `HfRandomUniformTerrainCfg`, `MeshRandomGridTerrainCfg` | Rough terrain locomotion with curriculum |
| `STAIR_TERRAINS_CFG` | `HfPyramidStairsTerrainCfg`, `MeshPyramidStairsTerrainCfg` | Stair climbing and position tasks |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-146]()

---

## MDP Component Architecture

The environment configuration assembles MDP components that define the reinforcement learning problem structure.

```mermaid
graph TB
    subgraph "Environment Configuration Class"
        SceneCfg["SceneCfg<br/>robot, sensors, terrain"]
        ObservationsCfg["ObservationsCfg<br/>stack_policy, none_stack_policy<br/>stack_critic, none_stack_critic"]
        ActionsCfg["ActionsCfg<br/>joint_pos (hip, shoulder, leg)<br/>joint_vel (wheels)"]
        CommandsCfg["CommandsCfg<br/>base_velocity, position<br/>roll_pitch, event"]
        RewardsCfg["RewardsCfg<br/>RewTerm definitions<br/>weights and params"]
        EventsCfg["EventsCfg<br/>reset_base, reset_robot_joints<br/>push_robot, add_base_mass<br/>physics_material"]
        TerminationsCfg["TerminationsCfg<br/>time_out, base_contact<br/>terrain_out_of_bounds"]
        CurriculumCfg["CurriculumCfg<br/>terrain_levels<br/>modify_base_velocity_range"]
    end
    
    subgraph "Runtime MDP Loop"
        State["State: Observations<br/>From observation functions"]
        Action["Action: Joint commands<br/>From policy network"]
        Reward["Reward: Weighted sum<br/>From reward functions"]
        Done["Done: Boolean<br/>From termination conditions"]
    end
    
    ObservationsCfg --> State
    ActionsCfg --> Action
    RewardsCfg --> Reward
    TerminationsCfg --> Done
    
    State --> PolicyNetwork["Policy Network"]
    PolicyNetwork --> Action
    Action --> PhysicsStep["Physics Simulation Step"]
    PhysicsStep --> State
    PhysicsStep --> Reward
    PhysicsStep --> Done
    
    CommandsCfg -.-> State
    EventsCfg -.-> PhysicsStep
    CurriculumCfg -.-> CommandsCfg
    CurriculumCfg -.-> EventsCfg
```

**Sources:** High-level system architecture Diagram 3, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:44-143]()

---

## Configuration File Structure

Environment configuration files follow a consistent structure with nested configuration classes and a main environment class that inherits from a base configuration.

### Typical File Organization

```mermaid
graph TD
    ConfigFile["environment_cfg.py"]
    
    subgraph "Configuration Classes"
        RewardsCfg["@configclass<br/>FlamingoRewardsCfg<br/>RewTerm definitions with weights"]
        CommandsCfg["@configclass<br/>FlamingocommandsCfg<br/>Command generator configs (optional)"]
        CurriculumCfg["@configclass<br/>FlamingoCurriculumCfg<br/>CurrTerm definitions (optional)"]
        EnvCfg["@configclass<br/>FlamingoFlatEnvCfg / FlamingoRoughEnvCfg<br/>Main environment configuration"]
        PlayCfg["@configclass<br/>FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    end
    
    ConfigFile --> RewardsCfg
    ConfigFile --> CommandsCfg
    ConfigFile --> CurriculumCfg
    ConfigFile --> EnvCfg
    ConfigFile --> PlayCfg
    
    EnvCfg -.->|"uses"| RewardsCfg
    EnvCfg -.->|"uses"| CommandsCfg
    EnvCfg -.->|"uses"| CurriculumCfg
    PlayCfg -.->|"inherits"| EnvCfg
```

### Rewards Configuration Example

Reward terms are defined as `RewTerm` objects with function references, weights, and parameters:

```python
@configclass
class FlamingoRewardsCfg():
    # Tracking tasks
    track_lin_vel_xy_exp = RewTerm(
        func=mdp.track_lin_vel_xy_link_exp, 
        weight=2.0, 
        params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
    )
    track_ang_vel_z_exp = RewTerm(
        func=mdp.track_ang_vel_z_link_exp, 
        weight=1.0, 
        params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
    )
    
    # Penalties
    termination_penalty = RewTerm(func=mdp.is_terminated, weight=-200.0)
    flat_orientation_l2 = RewTerm(func=mdp.flat_orientation_l2, weight=-5.0)
    dof_torques_l2 = RewTerm(func=mdp.joint_torques_l2, weight=-5.0e-5)
    action_rate_l2 = RewTerm(func=mdp.action_rate_l2, weight=-0.01)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:33-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:44-143]()

### Main Environment Configuration

The main configuration class customizes the inherited base class in `__post_init__`:

```python
@configclass
class FlamingoFlatEnvCfg(LocomotionVelocityFlatEnvCfg):
    
    rewards: FlamingoRewardsCfg = FlamingoRewardsCfg()
    curriculum: FlamingoCurriculumCfg = FlamingoCurriculumCfg()  # Optional
    
    def __post_init__(self):
        super().__post_init__()  # Initialize parent first
        
        # Scene configuration
        self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
        self.scene.terrain.terrain_type = "plane"
        
        # Disable sensors not needed for flat terrain
        self.scene.height_scanner = None
        
        # Disable observation terms
        self.observations.none_stack_policy.height_scan = None
        
        # Event configuration
        self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)
        self.events.push_robot.params = {
            "velocity_range": {"x": (-1.0, 1.0), "y": (-1.0, 1.0), "z": (-1.0, 1.0)}
        }
        
        # Command ranges
        self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
        self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:128-221]()

### Play Configuration Variant

Play configurations inherit from training configurations and reduce randomization:

```python
@configclass
class FlamingoFlatEnvCfg_PLAY(FlamingoFlatEnvCfg):
    
    def __post_init__(self):
        super().__post_init__()
        
        # Longer episodes for evaluation
        self.episode_length_s = 20.0
        
        # Enable visualization
        self.debug_vis = True
        self.sim.render_interval = self.decimation
        
        # Disable observation noise
        self.observations.stack_policy.enable_corruption = False
        self.observations.none_stack_policy.enable_corruption = False
        
        # Reduce domain randomization
        self.events.reset_robot_joints.params["position_range"] = (-0.0, 0.0)
        self.events.push_robot.params = {
            "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
        }
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:224-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:232-294]()

---

## Event System Configuration

Events control three phases of environment randomization and resetting:

```mermaid
graph TD
    subgraph "Startup Events - Episode 0"
        StartupRandom["Domain Randomization<br/>Executed once at initialization"]
        PhysicsMaterial["physics_material<br/>Friction ranges"]
        ActuatorGains["Actuator gains randomization"]
        BaseMass["add_base_mass<br/>Mass distribution"]
    end
    
    subgraph "Reset Events - Every Episode"
        EpisodeReset["Episode Reset Events<br/>Executed at episode start"]
        ResetBase["reset_base<br/>Pose and velocity ranges"]
        ResetJoints["reset_robot_joints<br/>Joint position ranges"]
    end
    
    subgraph "Interval Events - During Episode"
        IntervalEvents["Interval Events<br/>Triggered periodically"]
        PushRobot["push_robot<br/>External disturbances"]
        ResampleCommands["Command resampling<br/>base_velocity, position, etc."]
    end
    
    StartupRandom --> PhysicsMaterial
    StartupRandom --> ActuatorGains
    StartupRandom --> BaseMass
    
    EpisodeReset --> ResetBase
    EpisodeReset --> ResetJoints
    
    IntervalEvents --> PushRobot
    IntervalEvents --> ResampleCommands
```

### Physics Material Randomization

Friction properties are randomized at startup for sim-to-real robustness:

```python
self.events.physics_material.params["asset_cfg"].body_names = [".*_link"]
self.events.physics_material.params["static_friction_range"] = (0.3, 1.2)
self.events.physics_material.params["dynamic_friction_range"] = (0.3, 0.8)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:191-194]()

### Base Mass Randomization

Robot mass is randomized to simulate payload variations:

```python
self.events.add_base_mass.params["asset_cfg"].body_names = ["base_link"]
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 3.0)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:187-189]()

### Reset Events

Episode resets randomize initial pose and velocity:

```python
self.events.reset_base.params = {
    "pose_range": {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)},
    "velocity_range": {
        "x": (0.0, 0.0),
        "y": (0.0, 0.0),
        "z": (0.0, 0.0),
        "roll": (-0.25, 0.25),
        "pitch": (-0.25, 0.25),
        "yaw": (0.0, 0.0),
    },
}

self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:195-205](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-181]()

### Interval Events

External disturbances are applied periodically during episodes:

```python
self.events.push_robot.interval_range_s = (13.0, 15.0)
self.events.push_robot.params = {
    "velocity_range": {"x": (-1.0, 1.0), "y": (-1.0, 1.0), "z": (-1.0, 1.0)},
}
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:183-186]()

---

## Command Configuration

Commands provide target values for the policy to track. Different tasks use different command types:

| Command Type | Class | Parameters | Tasks |
|--------------|-------|------------|-------|
| `base_velocity` | `UniformVelocityCommandCfg` | `lin_vel_x`, `lin_vel_y`, `ang_vel_z`, `pos_z` | Most velocity tasks |
| `position` | `TerrainBasedPose2dCommandCfg` | Target pose on terrain | Position reaching tasks |
| `event` | `EventCommandCfg` | `event_during_time`, `rel_standing_envs` | Jump task |
| `roll_pitch` | `UniformPositionCommandCfg` | Target roll/pitch angles | Orientation tracking tasks |

### Base Velocity Command Configuration

```python
self.commands.base_velocity.resampling_time_range = (9.0, 13.0)
self.commands.base_velocity.rel_standing_envs = 0.2  # 20% standing
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212]()

### Event Command Configuration (Jump Task)

Event commands trigger time-limited behaviors:

```python
@configclass
class FlamingocommandsCfg(CommandsCfg):
    event = mdp.EventCommandCfg(
        asset_name="robot",
        resampling_time_range=(3.0, 5.0),
        rel_standing_envs=0.1,  # 10% standing (not jumping)
        event_during_time=1.2,  # Event duration in seconds
        debug_vis=True,
    )
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

---

## Curriculum Configuration

Curriculum learning progressively increases task difficulty. Two main curriculum types are used:

### Terrain Curriculum

Rough terrain environments use terrain-based curriculum (configured in base class):
- Tracks success rate per terrain level
- Promotes robots to harder terrain when performance threshold is met
- Automatically managed by `ManagerBasedRLEnv`

### Command Range Curriculum

Command ranges are gradually expanded during training:

```python
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    
    modify_base_velocity_range = CurrTerm(
        func=mdp.modify_base_velocity_range,
        params={
            "term_name": "base_velocity",
            "mod_range": {"lin_vel_x": (-2.0, 2.0), "ang_vel_z": (-3.14, 3.14)},
            "num_steps": 25000,
        },
    )
```

This curriculum linearly interpolates command ranges from initial values to `mod_range` over `num_steps` training iterations.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:20-30](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:21-34]()

---

## Termination Configuration

Terminations define when episodes should end prematurely:

```mermaid
graph LR
    subgraph "Termination Conditions"
        TimeOut["time_out<br/>Episode length exceeded"]
        BaseContact["base_contact<br/>Illegal body contacts"]
        TerrainBounds["terrain_out_of_bounds<br/>Robot left terrain (rough only)"]
    end
    
    TimeOut --> EpisodeEnd["Episode Termination"]
    BaseContact --> EpisodeEnd
    TerrainBounds --> EpisodeEnd
    
    EpisodeEnd --> TerminationPenalty["termination_penalty reward<br/>weight: -200.0 to -500.0"]
```

### Base Contact Termination

Episodes terminate if specified bodies contact the ground:

```python
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    ".*_leg_link",
]
```

Different tasks may exclude certain bodies. For example, rough terrain tasks may allow leg contact:

```python
# Rough terrain: allow leg contact for obstacle clearance
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    # ".*_leg_link" removed
]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:214-220](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:279-283]()

---

## Observation Management

Observations are organized into four groups (detailed in [Observation System](#3.2)). The environment configuration controls which observation terms are active:

### Disabling Observation Terms

```python
# Disable height scanning observations for flat terrain
self.observations.none_stack_policy.height_scan = None
self.observations.none_stack_critic.height_scan = None

# Disable base linear velocity observation
self.observations.none_stack_policy.base_lin_vel = None

# Disable specific command observations
self.observations.none_stack_policy.roll_pitch_commands = None
self.observations.none_stack_policy.event_commands = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:167-178]()

### Sensor Parameter Configuration

Observation functions that use sensors can have their sensor references modified:

```python
# Remove sensor reference for base height observation (compute from world frame instead)
self.observations.none_stack_policy.base_pos_z.params["sensor_cfg"] = None
self.observations.none_stack_critic.base_pos_z.params["sensor_cfg"] = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:164-165]()

### Observation Noise Control

Noise corruption can be enabled/disabled per observation group:

```python
# Training: enable noise for robustness
self.observations.stack_policy.enable_corruption = True
self.observations.none_stack_policy.enable_corruption = True

# Evaluation: disable noise for clean observations
self.observations.stack_policy.enable_corruption = False  # In _PLAY config
self.observations.none_stack_policy.enable_corruption = False
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:237-240]()

---

## Comparison: Flat vs Rough Environment Configurations

The following table summarizes key differences between flat and rough terrain configurations:

| Aspect | Flat Environment | Rough Environment |
|--------|------------------|-------------------|
| **Terrain** | `terrain_type = "plane"` | `ROUGH_TERRAINS_CFG` with curriculum |
| **Height Scanners** | Disabled (`None`) | Enabled (`height_scanner`) |
| **Terrain Observations** | Removed from policy/critic | Included in observations |
| **Command Ranges** | Larger velocities (±1.5 m/s) | Smaller velocities (±0.75 m/s) |
| **Gait Rewards** | Minimal or none | `feet_air_time_positive_biped` |
| **Base Height Target** | Fixed (0.4535m for stand_drive) | Adaptive with height scanner (0.40288m) |
| **Terminations** | Strict (base, hip, shoulder, leg) | More lenient (excludes leg contact) |
| **Curriculum** | Command range expansion | Terrain levels + command ranges |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-146](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:209-284]()

---

## Task-Specific Reward Configurations

Different tasks emphasize different reward components by adjusting weights:

### Stand Drive Task (Flat)

Basic locomotion with emphasis on stability:

```
track_lin_vel_xy_exp: 2.0
track_ang_vel_z_exp: 1.0
flat_orientation_l2: -5.0
base_height: -25.0
joint_deviation_hip: -1.0
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:36-120]()

### Track Jump Task (Flat)

Jumping behavior with event-based rewards:

```
track_lin_vel_xy_exp: 2.0
lin_vel_z_event: 2.5  (upward velocity during jump event)
push_ground_event: 0.05  (contact force during jump)
wheel_action_zero_event: -0.01  (penalize wheel motion during jump)
flat_orientation_l2: -30.0  (stronger orientation penalty)
base_height: -40.0  (adaptive target during event)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:47-138]()

### Stand Drive Task (Rough)

Rough terrain locomotion with gait rewards:

```
track_lin_vel_xy_exp: 4.0  (higher weight)
track_ang_vel_z_exp: 2.0
feet_air_time_positive_biped: 2.5  (encourage stepping)
penalize_ang_vel_z_when_lin_vel_y: -5.5  (discourage rotation during lateral motion)
same_foot_x_position: -50.0  (maintain feet alignment)
base_range_height: -50.0  (adaptive with terrain)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:40-200]()

### Track Z Task (Flat)

Height tracking with specialized rewards:

```
track_lin_vel_xy_exp: 1.0  (reduced priority)
track_ang_vel_z_exp: 0.75
track_base_height: 2.5  (coarse tracking, temperature=8.0)
track_base_height_fine_grained: 1.25  (fine tracking, temperature=32.0)
flat_orientation_l2: -10.0
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:36-113]()

---

## Integration with ManagerBasedRLEnv

The configuration classes are instantiated and passed to `ManagerBasedRLEnv` (or `ManagerBasedConstraintRLEnv` for constraint-based learning). The environment base class:

1. **Parses configuration** - Extracts scene, observation, reward, action, command, event, and termination managers
2. **Instantiates managers** - Creates manager objects that handle specific MDP components
3. **Sets up callbacks** - Registers observation functions, reward functions, event handlers
4. **Manages simulation** - Steps physics, applies actions, computes rewards, checks terminations
5. **Provides RL interface** - Exposes `reset()`, `step(actions)` methods following gym API

The `CoRlVecEnvWrapper` adapts this `ManagerBasedRLEnv` to the RSL-RL library interface for training (see [Training Pipeline](#5.1)).

**Sources:** High-level system architecture Diagram 1

---

# Page: Environment Configuration Classes

# Environment Configuration Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)

</details>



This page documents the hierarchical configuration system used to define reinforcement learning environments for the Flamingo robot and related platforms. Environment configurations inherit from Isaac Lab's `ManagerBasedRLEnvCfg` and specify all MDP components (observations, rewards, actions, commands, events, terminations) along with scene setup (robot assets, sensors, terrain).

For information about the MDP component implementations referenced by these configurations, see [Observation System](#3.2), [Reward System](#3.3), [Actions, Commands, and Events](#3.4), and [Terrain and Scene Setup](#3.5). For the task registration system that consumes these configurations, see [Task Registration](#3.6).

---

## Configuration Class Hierarchy

Environment configurations follow a three-level inheritance pattern: base environment → robot-specific → task-specific. Each level adds or overrides configuration attributes through the `__post_init__()` method.

```mermaid
graph TD
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>(Isaac Lab Base)"]
    
    LocomotionVelocityFlatEnvCfg["LocomotionVelocityFlatEnvCfg<br/>scene: MySceneCfg<br/>observations: ObservationsCfg<br/>actions: ActionsCfg<br/>commands: CommandsCfg<br/>events: EventCfg<br/>terminations: TerminationsCfg<br/>curriculum: CurriculumCfg"]
    
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>(same structure as Flat)"]
    
    FlamingoFlatEnvCfg_StandDrive["FlamingoFlatEnvCfg<br/>(stand_drive)<br/>rewards: FlamingoRewardsCfg<br/>robot: FLAMINGO_CFG"]
    
    FlamingoFlatEnvCfg_TrackJump["FlamingoFlatEnvCfg<br/>(track_jump)<br/>rewards: FlamingoRewardsCfg<br/>commands: FlamingocommandsCfg"]
    
    FlamingoFlatEnvCfg_TrackZ["FlamingoFlatEnvCfg<br/>(track_z)<br/>rewards: FlamingoRewardsCfg"]
    
    FlamingoRoughEnvCfg["FlamingoRoughEnvCfg<br/>(stand_drive)<br/>rewards: FlamingoRewardsCfg<br/>robot: FLAMINGO_CFG"]
    
    FlamingoLightFlatEnvCfg["FlamingoFlatEnvCfg<br/>(Light variant)<br/>actions: FlamingoEduActionsCfg<br/>rewards: FlamingoRewardsCfg<br/>robot: FLAMINGO_LIGHT_CFG"]
    
    FlamingoFlatEnvCfg_StandDrive_PLAY["FlamingoFlatEnvCfg_PLAY<br/>enable_corruption: False<br/>reduced randomization"]
    
    FlamingoRoughEnvCfg_PLAY["FlamingoRoughEnvCfg_PLAY<br/>num_envs: 100<br/>reduced terrain complexity"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityFlatEnvCfg
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_StandDrive
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_TrackJump
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_TrackZ
    LocomotionVelocityFlatEnvCfg --> FlamingoLightFlatEnvCfg
    
    LocomotionVelocityRoughEnvCfg --> FlamingoRoughEnvCfg
    
    FlamingoFlatEnvCfg_StandDrive --> FlamingoFlatEnvCfg_StandDrive_PLAY
    FlamingoRoughEnvCfg --> FlamingoRoughEnvCfg_PLAY
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:470-587](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:128-221](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:145-230]()

---

## Base Environment Configuration Classes

### LocomotionVelocityFlatEnvCfg and LocomotionVelocityRoughEnvCfg

These base classes define the common structure for all velocity-tracking locomotion tasks. Both inherit from `ManagerBasedRLEnvCfg` and establish default configurations for all MDP components.

| Component | Configuration Class | Purpose |
|-----------|-------------------|---------|
| **Scene** | `MySceneCfg` | Defines terrain, robot placeholder, sensors (height_scanner, contact_forces, left/right_mask_sensor) |
| **Observations** | `ObservationsCfg` | Four-group structure: stack_policy, none_stack_policy, stack_critic, none_stack_critic |
| **Actions** | `ActionsCfg` | Joint position control for shoulder/hip/leg, velocity control for wheels |
| **Commands** | `CommandsCfg` | base_velocity command (UniformVelocityWithZCommandCfg) |
| **Events** | `EventCfg` | Startup (physics_material, actuator gains, COM, mass), reset (base, joints), interval (push_robot) |
| **Terminations** | `TerminationsCfg` | time_out, base_contact, terrain_out_of_bounds |
| **Curriculum** | `CurriculumCfg` | terrain_levels for rough environments |

The key difference between Flat and Rough variants:

```python
# LocomotionVelocityFlatEnvCfg.__post_init__
self.scene.terrain.terrain_type = "plane"
self.scene.terrain.terrain_generator = None
self.curriculum.terrain_levels = None

# LocomotionVelocityRoughEnvCfg.__post_init__
# Uses terrain_generator (ROUGH_TERRAINS_CFG by default)
# Keeps terrain_levels curriculum enabled
```

Both classes configure sensor update periods based on `decimation` and `sim.dt`:

```python
self.scene.height_scanner.update_period = self.decimation * self.sim.dt  # 4 * 0.005 = 0.02s
self.scene.contact_forces.update_period = self.sim.dt  # 0.005s (every physics step)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:470-527](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:530-587](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py:470-527]()

---

## Task-Specific Configuration Pattern

Task-specific configurations inherit from a base environment class and customize it through three mechanisms:

### 1. Dataclass Attribute Override

Custom configuration classes are assigned as dataclass attributes:

```python
@configclass
class FlamingoFlatEnvCfg(LocomotionVelocityFlatEnvCfg):
    rewards: FlamingoRewardsCfg = FlamingoRewardsCfg()  # Custom reward specification
    commands: FlamingocommandsCfg = FlamingocommandsCfg()  # Task-specific commands (optional)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:128-132](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:145-150]()

### 2. Post-Initialization Customization

The `__post_init__()` method modifies inherited configuration after parent initialization:

```mermaid
graph LR
    ParentInit["super().__post_init__()"]
    SwapRobot["self.scene.robot = FLAMINGO_CFG"]
    DisableSensors["Remove height scanners<br/>for flat terrain"]
    RemoveObs["Set unused observations<br/>to None"]
    ConfigEvents["Configure event ranges<br/>(push_robot, add_base_mass)"]
    ConfigCommands["Set command ranges<br/>(lin_vel_x, ang_vel_z)"]
    ConfigTerms["Set termination bodies<br/>(base_contact)"]
    
    ParentInit --> SwapRobot
    SwapRobot --> DisableSensors
    DisableSensors --> RemoveObs
    RemoveObs --> ConfigEvents
    ConfigEvents --> ConfigCommands
    ConfigCommands --> ConfigTerms
```

**Example:** Disabling sensors and observations for flat terrain tasks:

```python
def __post_init__(self):
    super().__post_init__()
    
    # Remove height scanning sensors (not needed on flat terrain)
    self.scene.height_scanner = None
    self.scene.left_mask_sensor = None
    self.scene.right_mask_sensor = None
    
    # Remove corresponding observations
    self.observations.none_stack_policy.height_scan = None
    self.observations.none_stack_policy.lift_mask = None
    self.observations.none_stack_critic.height_scan = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:134-178](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:152-185]()

### 3. Robot Asset Swapping

Each task configuration specifies which robot asset to instantiate:

```python
from lab.flamingo.assets.flamingo.flamingo_rev03_1_1 import FLAMINGO_CFG
# or
from lab.flamingo.assets.flamingo.flamingo_light_v1 import FLAMINGO_CFG

def __post_init__(self):
    super().__post_init__()
    self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

The `.replace()` method preserves all asset properties while updating the spawn path for multi-environment parallelization.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:138](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:132]()

---

## Configuration Composition by Component

### Scene Configuration

Scene configuration composes the physical simulation environment:

```python
@configclass
class MySceneCfg(InteractiveSceneCfg):
    terrain = TerrainImporterCfg(
        prim_path="/World/ground",
        terrain_type="generator",
        terrain_generator=ROUGH_TERRAINS_CFG,
        physics_material=sim_utils.RigidBodyMaterialCfg(...)
    )
    robot: ArticulationCfg = MISSING  # Filled by task config
    height_scanner = RayCasterCfg(
        pattern_cfg=patterns.GridPatternCfg(resolution=0.07, size=[0.8, 0.8])
    )
    contact_forces = ContactSensorCfg(
        prim_path="{ENV_REGEX_NS}/Robot/.*",
        history_length=3,
        track_air_time=True
    )
```

Tasks remove unused sensors by setting them to `None`, reducing computational overhead.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py:42-136]()

### Observation Configuration

The four-group observation structure allows different information availability for policy vs critic, and stacked vs non-stacked observations:

| Group | Corruption | Stacking | Typical Contents |
|-------|-----------|----------|------------------|
| `stack_policy` | Enabled (Unoise) | Yes | joint_pos, joint_vel, base_ang_vel, projected_gravity, actions |
| `none_stack_policy` | Enabled (Unoise) | No | velocity_commands, height_scan, is_contact |
| `stack_critic` | Disabled | Yes | Same as stack_policy but clean |
| `none_stack_critic` | Disabled | No | Extended with joint_torques, detailed contact info |

Tasks customize observation groups by setting unused terms to `None`:

```python
# Flat terrain: no height scanning needed
self.observations.none_stack_policy.height_scan = None
self.observations.none_stack_policy.lift_mask = None

# Specific task: no roll-pitch tracking
self.observations.none_stack_policy.roll_pitch_commands = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py:182-322](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:163-178]()

### Reward Configuration

Each task defines a custom `RewardsCfg` class specifying reward terms with weights and parameters:

```python
@configclass
class FlamingoRewardsCfg():
    # Task tracking
    track_lin_vel_xy_exp = RewTerm(
        func=mdp.track_lin_vel_xy_link_exp,
        weight=2.0,
        params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
    )
    
    # Posture penalties
    flat_orientation_l2 = RewTerm(func=mdp.flat_orientation_l2, weight=-5.0)
    base_height = RewTerm(
        func=mdp.base_height_adaptive_l2,
        weight=-25.0,
        params={"target_height": 0.4535, "asset_cfg": SceneEntityCfg("robot", body_names="base_link")}
    )
    
    # Efficiency penalties
    dof_torques_l2 = RewTerm(func=mdp.joint_torques_l2, weight=-5.0e-5)
    action_rate_l2 = RewTerm(func=mdp.action_rate_l2, weight=-0.01)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:33-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:37-201]()

### Event Configuration

Events are customized in `__post_init__()` by modifying parameters:

```python
# Startup events (domain randomization)
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 3.0)
self.events.physics_material.params["static_friction_range"] = (0.3, 1.0)

# Reset events
self.events.reset_base.params = {
    "pose_range": {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)},
    "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
}
self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)

# Interval events
self.events.push_robot.interval_range_s = (13.0, 15.0)
self.events.push_robot.params["velocity_range"] = {"x": (-1.0, 1.0), "y": (-1.0, 1.0)}
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-205](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:244-269]()

### Command Configuration

Command ranges define the task objective:

```python
# Standard velocity tracking
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)

# Height tracking variant
self.commands.base_velocity.ranges.pos_z = (0.19972, 0.36288)

# Resampling frequency
self.commands.base_velocity.resampling_time_range = (6.0, 8.0)
self.commands.base_velocity.rel_standing_envs = 0.2  # 20% envs get zero velocity
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:186-192]()

---

## Play Configuration Variants

Each training configuration has a corresponding `_PLAY` variant for evaluation and visualization. Play configs inherit from the training config and reduce randomization for deterministic evaluation.

### Key Differences: Training vs Play

| Aspect | Training Config | Play Config (_PLAY) |
|--------|----------------|---------------------|
| **Observation Noise** | `enable_corruption = True` | `enable_corruption = False` |
| **Domain Randomization** | Wide ranges | Narrow/zero ranges |
| **Episode Length** | 20.0s (default) | 20.0s (same) |
| **Num Environments** | 4096 | 64-100 (reduced) |
| **Rendering** | Disabled | `sim.render_interval = decimation` |
| **Debug Visualization** | False | `debug_vis = True` |
| **Reset Ranges** | Wide initial poses | Near-zero initial poses |

### Example: Play Configuration Pattern

```python
@configclass
class FlamingoFlatEnvCfg_PLAY(FlamingoFlatEnvCfg):
    def __post_init__(self):
        super().__post_init__()  # Inherits all training config
        
        # Disable observation corruption
        self.observations.stack_policy.enable_corruption = False
        self.observations.none_stack_policy.enable_corruption = False
        
        # Enable rendering and debug visualization
        self.sim.render_interval = self.decimation
        self.debug_vis = True
        
        # Reduce randomization
        self.events.reset_robot_joints.params["position_range"] = (-0.0, 0.0)
        self.events.push_robot.params["velocity_range"] = {
            "x": (-0.0, 0.0), "y": (-0.0, 0.0), "z": (-0.0, 0.0)
        }
        self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 1.0)
        
        # Deterministic initial state
        self.events.reset_base.params = {
            "pose_range": {"x": (-0.0, 0.0), "y": (-0.0, 0.0), "yaw": (0.0, 0.0)},
            "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
        }
```

For rough terrain environments, play configs also reduce terrain complexity:

```python
# Reduce environments and terrain for faster loading
self.scene.num_envs = 100
self.scene.env_spacing = 2.5
self.scene.terrain.max_init_terrain_level = None  # Random spawn, not curriculum

if self.scene.terrain.terrain_generator is not None:
    self.scene.terrain.terrain_generator.num_rows = 5
    self.scene.terrain.terrain_generator.num_cols = 5
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:224-283](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:287-352]()

---

## Common Configuration Patterns

### Pattern 1: Sensor-Observation Pairing

When a sensor is disabled, its corresponding observations must also be removed:

```python
# Disable sensor
self.scene.height_scanner = None

# Remove observations that depend on it
self.observations.none_stack_policy.height_scan = None
self.observations.none_stack_critic.height_scan = None
```

Forgetting this causes runtime errors when observation functions attempt to access non-existent sensors.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:148-161]()

### Pattern 2: Conditional Sensor Configuration

Some observations use sensors conditionally via the `sensor_cfg` parameter:

```python
# Configuration with sensor
base_pos_z = ObsTerm(
    func=mdp.base_pos_z_rel_link,
    params={"sensor_cfg": SceneEntityCfg("base_height_scanner")}
)

# Configuration without sensor (uses world coordinates)
self.observations.none_stack_policy.base_pos_z.params["sensor_cfg"] = None
```

Setting `sensor_cfg` to `None` changes the observation function's behavior rather than removing it entirely.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:164-165](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py:236]()

### Pattern 3: Task-Specific Commands

Some tasks extend the base `CommandsCfg` with additional command types:

```python
@configclass
class FlamingocommandsCfg(CommandsCfg):
    event = mdp.EventCommandCfg(
        asset_name="robot",
        resampling_time_range=(3.0, 5.0),
        event_during_time=1.2,
        debug_vis=True,
    )
```

The parent `base_velocity` command remains active, and the new `event` command adds event-triggered behaviors.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

### Pattern 4: SceneEntityCfg for Component Selection

Many MDP components use `SceneEntityCfg` to select specific robot joints or bodies:

```python
# Select specific joints by regex
joint_deviation_hip = RewTerm(
    func=mdp.joint_deviation_zero_l1,
    weight=-1.0,
    params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_joint"])}
)

# Select body parts for contact sensing
undesired_contacts = RewTerm(
    func=mdp.undesired_contacts,
    weight=-1.0,
    params={"sensor_cfg": SceneEntityCfg("contact_forces", body_names=[".*_shoulder_link", ".*_leg_link"])}
)
```

This pattern enables fine-grained control over which robot components are affected by each MDP term.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:62-66](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:88-95]()

### Pattern 5: Termination Body Selection

Termination conditions are customized by specifying which body contacts trigger episode termination:

```python
# Full Flamingo robot
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    ".*_leg_link",
]

# Flamingo Light (simplified robot)
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "left_leg_link",
    "right_leg_link",
]
```

This allows different robots with different morphologies to share the same base configuration while having appropriate termination conditions.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:214-220](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:211-215]()

---

## Configuration to Code Entity Mapping

This diagram maps configuration classes to the concrete Python files that define them:

```mermaid
graph TB
    subgraph BaseConfigs["Base Configuration Files"]
        VelEnvCfg["velocity_env_cfg.py<br/>LocomotionVelocityFlatEnvCfg<br/>LocomotionVelocityRoughEnvCfg<br/>MySceneCfg<br/>ObservationsCfg<br/>ActionsCfg<br/>CommandsCfg<br/>EventCfg<br/>TerminationsCfg"]
        
        LightVelEnvCfg["flamingo_light_env/<br/>velocity_env_cfg.py<br/>(Light variant base configs)"]
    end
    
    subgraph TaskConfigs["Task-Specific Configuration Files"]
        StandDriveFlat["flat_env/stand_drive/<br/>flat_env_stand_drive_cfg.py<br/>FlamingoFlatEnvCfg<br/>FlamingoFlatEnvCfg_PLAY<br/>FlamingoRewardsCfg"]
        
        TrackJumpFlat["flat_env/track_jump/<br/>flat_env_track_jump_cfg.py<br/>FlamingoFlatEnvCfg<br/>FlamingoFlatEnvCfg_PLAY<br/>FlamingocommandsCfg"]
        
        TrackZFlat["flat_env/track_z/<br/>flat_env_track_z_cfg.py<br/>FlamingoFlatEnvCfg<br/>FlamingoFlatEnvCfg_PLAY<br/>FlamingoRewardsCfg"]
        
        StandDriveRough["rough_env/stand_drive/<br/>rough_env_stand_drive_cfg.py<br/>FlamingoRoughEnvCfg<br/>FlamingoRoughEnvCfg_PLAY<br/>FlamingoRewardsCfg"]
        
        StandDriveLightFlat["flamingo_light_env/<br/>flat_env/stand_drive/<br/>FlamingoFlatEnvCfg<br/>FlamingoEduActionsCfg"]
    end
    
    subgraph Assets["Robot Asset Definitions"]
        FlamingoAsset["flamingo_rev03_1_1.py<br/>FLAMINGO_CFG<br/>ArticulationCfg"]
        
        FlamingoLightAsset["flamingo_light_v1.py<br/>FLAMINGO_CFG<br/>ArticulationCfg"]
    end
    
    VelEnvCfg -->|"inherits"| StandDriveFlat
    VelEnvCfg -->|"inherits"| TrackJumpFlat
    VelEnvCfg -->|"inherits"| TrackZFlat
    VelEnvCfg -->|"inherits"| StandDriveRough
    
    LightVelEnvCfg -->|"inherits"| StandDriveLightFlat
    
    FlamingoAsset -->|"imports"| StandDriveFlat
    FlamingoAsset -->|"imports"| TrackJumpFlat
    FlamingoAsset -->|"imports"| TrackZFlat
    FlamingoAsset -->|"imports"| StandDriveRough
    
    FlamingoLightAsset -->|"imports"| StandDriveLightFlat
    
    StandDriveFlat -->|"creates play variant"| StandDriveFlat
    TrackJumpFlat -->|"creates play variant"| TrackJumpFlat
    StandDriveRough -->|"creates play variant"| StandDriveRough
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](), [lab/flamingo/assets/flamingo/flamingo_light_v1.py]()

---

# Page: Observation System

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py)

</details>



## Purpose and Scope

The Observation System defines how the robot perceives its state and environment in the Markov Decision Process (MDP). This system extracts sensor readings and robot state information, processes them through observation functions, and organizes them into structured observation groups that feed into the policy and critic networks.

This page covers the four-group observation architecture, sensor integration, observation functions, and configuration mechanisms. For information about how observations integrate with the overall environment configuration, see [Environment Configuration Classes](#3.1). For details on how observations influence reward computation, see [Reward System](#3.3).

---

## Architecture Overview

The observation system implements a four-group architecture that separates observations based on two dimensions: **temporal buffering** (stack vs. none-stack) and **information asymmetry** (policy vs. critic).

### Four-Group Structure

```mermaid
graph TB
    subgraph Sensors["Physical Sensors"]
        Robot["Articulation State<br/>root_link_pos_w<br/>root_link_vel_b<br/>joint_pos/vel"]
        RayCaster["RayCaster Sensors<br/>height_scanner<br/>base_height_scanner<br/>wheel_height_scanners"]
        Contact["ContactSensor<br/>net_forces_w_history<br/>air_time tracking"]
        LiftMask["LiftMask Sensors<br/>left_mask_sensor<br/>right_mask_sensor<br/>gradient detection"]
    end
    
    subgraph Functions["Observation Functions"]
        BaseVel["base_lin_vel_link<br/>base_ang_vel_link"]
        JointState["joint_pos<br/>joint_vel<br/>joint_pos_leg_gear<br/>joint_vel_leg_gear"]
        Orientation["base_euler_angle<br/>projected_gravity"]
        Heights["height_scan<br/>base_pos_z_rel"]
        ContactFn["is_contact"]
        LiftMaskFn["lift_mask_by_height_scan"]
    end
    
    subgraph Groups["Observation Groups"]
        StackPolicy["StackPolicy<br/>proprioception + actions<br/>temporal buffer<br/>Unoise corruption"]
        NoneStackPolicy["NoneStackPolicy<br/>commands + exteroception<br/>current frame<br/>Unoise corruption"]
        StackCritic["StackCritic<br/>same as StackPolicy<br/>no noise"]
        NoneStackCritic["NoneStackCritic<br/>extended info<br/>torques + contacts<br/>no noise"]
    end
    
    subgraph Networks["Neural Networks"]
        Policy["Policy Network<br/>Actor"]
        Critic["Critic Network<br/>Value Function"]
    end
    
    Robot --> BaseVel
    Robot --> JointState
    Robot --> Orientation
    RayCaster --> Heights
    Contact --> ContactFn
    LiftMask --> LiftMaskFn
    
    BaseVel --> StackPolicy
    JointState --> StackPolicy
    Orientation --> StackPolicy
    
    Heights --> NoneStackPolicy
    ContactFn --> NoneStackPolicy
    LiftMaskFn --> NoneStackPolicy
    
    BaseVel --> StackCritic
    JointState --> StackCritic
    Orientation --> StackCritic
    
    Heights --> NoneStackCritic
    ContactFn --> NoneStackCritic
    
    StackPolicy --> Policy
    NoneStackPolicy --> Policy
    StackCritic --> Critic
    NoneStackCritic --> Critic
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:192-377](), [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:1-250]()

| Group | Temporal | Network | Noise | Purpose |
|-------|----------|---------|-------|---------|
| `StackPolicy` | Buffered | Policy | Yes (Unoise) | Proprioceptive history for robust policy |
| `NoneStackPolicy` | Current | Policy | Yes (Unoise) | Exteroceptive/command data for policy |
| `StackCritic` | Buffered | Critic | No | Clean proprioception for value estimation |
| `NoneStackCritic` | Current | Critic | No | Privileged information for critic training |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:195-377]()

---

## Sensor Suite

The observation system integrates multiple sensor types, each configured with specific parameters for terrain scanning and contact detection.

### RayCaster Height Sensors

RayCaster sensors cast rays downward from specified robot links to measure terrain height profiles. The system uses multiple instances with different resolutions:

```mermaid
graph LR
    subgraph HeightScanners["RayCaster Configurations"]
        HS["height_scanner<br/>base_link attachment<br/>0.8×0.8m area<br/>resolution: 0.07m<br/>GridPattern"]
        BHS["base_height_scanner<br/>base_link attachment<br/>0.025×0.025m area<br/>resolution: 0.05m<br/>fine detail"]
        LWS["left_wheel_height_scanner<br/>left_wheel_static_link<br/>0.025×0.025m area<br/>wheel-specific"]
        RWS["right_wheel_height_scanner<br/>right_wheel_static_link<br/>0.025×0.025m area<br/>wheel-specific"]
    end
    
    subgraph Usage["Usage in Observations"]
        HeightScan["height_scan<br/>NoneStackPolicy/Critic<br/>clip: (-1.0, 1.0)"]
        BaseHeight["base_pos_z<br/>terrain-relative height"]
        WheelHeights["wheel height scans<br/>NoneStackCritic only"]
    end
    
    HS --> HeightScan
    BHS --> BaseHeight
    LWS --> WheelHeights
    RWS --> WheelHeights
```

**Configuration:**

| Sensor | Attachment Point | Area | Resolution | Update Period |
|--------|-----------------|------|------------|---------------|
| `height_scanner` | `base_link` | 0.8×0.8 m | 0.07 m | decimation × dt |
| `base_height_scanner` | `base_link` | 0.025×0.025 m | 0.05 m | decimation × dt |
| `left_wheel_height_scanner` | `left_wheel_static_link` | 0.025×0.025 m | 0.05 m | decimation × dt |
| `right_wheel_height_scanner` | `right_wheel_static_link` | 0.025×0.025 m | 0.05 m | decimation × dt |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:68-99](), [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:560-567]()

### ContactSensor

The `ContactSensor` tracks contact forces and air time for all robot bodies, maintaining a 3-step history:

```mermaid
graph TD
    ContactSensor["ContactSensor<br/>prim_path: Robot/.*<br/>history_length: 3<br/>track_air_time: True<br/>update_period: sim.dt"]
    
    ContactSensor --> NetForces["net_forces_w_history<br/>shape: [num_envs, 3, num_bodies, 3]"]
    ContactSensor --> AirTime["current_air_time<br/>current_contact_time<br/>last_air_time"]
    
    NetForces --> IsContact["is_contact observation<br/>threshold: 1.0 N"]
    AirTime --> GaitRewards["Gait reward terms"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:121](), [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:98-104]()

### LiftMask Sensors

`LiftMask` sensors extend RayCaster functionality with gradient analysis to detect obstacles requiring leg lifting:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gradient_threshold` | 0.03 | Height gradient detection threshold |
| `history_length` | 10 | Temporal smoothing window |
| `pattern_cfg` | GridPattern(0.07, [0.35, 0.29]) | Ray casting pattern |
| `attach_yaw_only` | True | Ignore roll/pitch in attachment |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:100-120]()

---

## Observation Functions

Observation functions are pure functions that extract specific data from the environment. They are defined in the `mdp/observations.py` module and referenced in observation group configurations.

### Base Velocity Functions

```mermaid
graph LR
    Asset["Articulation.data"]
    
    Asset --> RootLinkVelB["root_link_lin_vel_b<br/>root_link_ang_vel_b"]
    
    RootLinkVelB --> BaseLinVel["base_lin_vel_link<br/>returns: [num_envs, 3]"]
    RootLinkVelB --> BaseAngVel["base_ang_vel_link<br/>returns: [num_envs, 3]"]
    RootLinkVelB --> BaseLinVelX["base_lin_vel_x_link<br/>returns: [num_envs, 1]"]
    RootLinkVelB --> BaseLinVelY["base_lin_vel_y_link<br/>returns: [num_envs, 1]"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:26-56]()

### Joint State Functions

Joint state functions extract position and velocity data, with optional gear ratio scaling for mechanically linked joints:

| Function | Purpose | Special Parameters |
|----------|---------|-------------------|
| `joint_pos` | Raw joint positions | `asset_cfg.joint_ids` |
| `joint_vel` | Raw joint velocities | `asset_cfg.joint_ids` |
| `joint_pos_leg_gear` | Leg joint positions × gear_ratio | `gear_ratio: -1.5` |
| `joint_vel_leg_gear` | Leg joint velocities × gear_ratio | `gear_ratio: -1.5` |
| `joint_torques` | Applied joint torques | Privileged (critic only) |
| `joint_acc` | Joint accelerations | Privileged (critic only) |

**Gear Ratio Application:**

The Flamingo robot uses a mechanical linkage for leg joints with a gear ratio of -1.5. The observation functions apply this scaling:

```python
# From observations.py:232-250
def joint_pos_leg_gear(env, gear_ratio: float, asset_cfg) -> torch.Tensor:
    asset: Articulation = env.scene[asset_cfg.name]
    pos = asset.data.joint_pos[:, asset_cfg.joint_ids]
    return pos * gear_ratio  # -1.5 for leg joints
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:92-149](), [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:232-250]()

### Orientation Functions

```mermaid
graph TD
    RootQuatW["asset.data.root_link_quat_w"]
    
    RootQuatW --> EulerConversion["euler_xyz_from_quat<br/>wrap to [-π, π]"]
    RootQuatW --> GravityProj["projected_gravity<br/>gravity vector in body frame"]
    
    EulerConversion --> BaseEuler["base_euler_angle_link<br/>returns: [num_envs, 3]<br/>roll, pitch, yaw"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:151-177]()

### Height Scan Functions

```mermaid
graph LR
    RayCaster["RayCaster.data.ray_hits_w"]
    
    RayCaster --> HeightScanRaw["height_scan_raw<br/>returns: Z coordinates"]
    RayCaster --> HeightScan["height_scan<br/>subtracts offset<br/>relative to sensor"]
    
    HeightScan --> PosZRel["base_pos_z_rel_link<br/>base Z - sensor Z<br/>terrain-relative height"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:58-77](), [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:204-212]()

### LiftMask Function

The `lift_mask_by_height_scan` function combines left and right LiftMask sensors with movement intention:

```python
# From observations.py:107-139
def lift_mask_by_height_scan(
    env, sensor_cfg_left, sensor_cfg_right, command_name="base_velocity"
) -> torch.Tensor:
    left_mask = env.scene.sensors[sensor_cfg_left.name].data.mask
    right_mask = env.scene.sensors[sensor_cfg_right.name].data.mask
    lift_mask = torch.stack([left_mask, right_mask], dim=1)
    
    # Only activate when robot is commanded to move
    command_norm = torch.norm(env.command_manager.get_command(command_name)[:, :3], dim=1)
    lift_mask *= (command_norm > 0.1).unsqueeze(-1).float()
    
    return lift_mask  # Shape: [num_envs, 2]
```

The mask is conditioned on commanded velocity magnitude > 0.1 to avoid unnecessary leg lifting during standing.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:107-139]()

---

## Observation Groups

Observation groups aggregate observation terms into structured tensors that feed into neural networks. Each group is configured via an `ObsGroup` class.

### StackPolicy Group

The `StackPolicy` group contains proprioceptive observations with temporal buffering and noise corruption for robust policy learning:

```mermaid
graph TB
    subgraph StackPolicyTerms["StackPolicy Observation Terms"]
        HipShoulderPos["hip_shoulder_joint_pos<br/>ObsTerm: joint_pos<br/>joints: .*_hip_joint, .*_shoulder_joint"]
        LegPos["leg_joint_pos<br/>ObsTerm: joint_pos_leg_gear<br/>joints: .*_leg_joint<br/>gear_ratio: -1.5"]
        HipShoulderVel["hip_shoulder_joint_vel<br/>ObsTerm: joint_vel<br/>scale: 0.15"]
        LegVel["joint_vel<br/>ObsTerm: joint_vel_leg_gear<br/>scale: 0.15<br/>gear_ratio: -1.5"]
        WheelVel["wheel_joint_vel<br/>ObsTerm: joint_vel<br/>scale: 0.15"]
        BaseAngVel["base_ang_vel<br/>ObsTerm: base_ang_vel_link<br/>scale: 0.25<br/>noise: Unoise(-0.15, 0.15)"]
        ProjGrav["base_projected_gravity<br/>ObsTerm: projected_gravity<br/>noise: Unoise(-0.05, 0.05)"]
        Actions["actions<br/>ObsTerm: last_action"]
    end
    
    subgraph Config["Configuration"]
        EnableCorruption["enable_corruption: True"]
        Concatenate["concatenate_terms: True"]
        Stacking["Temporal stacking<br/>controlled by num_policy_stacks"]
    end
    
    HipShoulderPos --> Config
    LegPos --> Config
    HipShoulderVel --> Config
    LegVel --> Config
    WheelVel --> Config
    BaseAngVel --> Config
    ProjGrav --> Config
    Actions --> Config
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:295-337]()

### NoneStackPolicy Group

The `NoneStackPolicy` group contains exteroceptive observations and commands without temporal buffering:

```mermaid
graph TB
    subgraph NoneStackPolicyTerms["NoneStackPolicy Observation Terms"]
        VelCmd["velocity_commands<br/>ObsTerm: generated_scaled_commands<br/>command_name: base_velocity<br/>scale: (2.0, 0.0, 0.25)"]
        RPCmd["roll_pitch_commands<br/>ObsTerm: generated_commands<br/>optional, task-specific"]
        EventCmd["event_commands<br/>ObsTerm: generated_commands<br/>optional, for jumping tasks"]
        HeightScan["height_scan<br/>ObsTerm: height_scan<br/>sensor: height_scanner<br/>clip: (-1.0, 1.0)<br/>noise: Unoise(-0.1, 0.1)"]
        BaseLinVel["base_lin_vel<br/>ObsTerm: base_lin_vel_x_link<br/>scale: 2.0"]
        BasePosZ["base_pos_z<br/>ObsTerm: base_pos_z_rel_link<br/>sensor: base_height_scanner"]
        CurrentReward["current_reward<br/>ObsTerm: current_reward"]
        IsContact["is_contact<br/>ObsTerm: is_contact<br/>threshold: 1.0"]
        LiftMask["lift_mask<br/>ObsTerm: lift_mask_by_height_scan<br/>sensors: left/right_mask_sensor"]
    end
    
    subgraph ConfigNone["Configuration"]
        EnableCorruptionNone["enable_corruption: True"]
        ConcatenateNone["concatenate_terms: True"]
        NoStacking["No temporal stacking"]
    end
    
    VelCmd --> ConfigNone
    RPCmd --> ConfigNone
    EventCmd --> ConfigNone
    HeightScan --> ConfigNone
    BaseLinVel --> ConfigNone
    BasePosZ --> ConfigNone
    CurrentReward --> ConfigNone
    IsContact --> ConfigNone
    LiftMask --> ConfigNone
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:340-372]()

### StackCritic and NoneStackCritic Groups

The critic groups mirror their policy counterparts but with key differences:

| Aspect | Policy Groups | Critic Groups |
|--------|--------------|---------------|
| Noise corruption | Enabled (`enable_corruption: True`) | Disabled (`enable_corruption: False`) |
| Privileged info | No | Yes (torques, detailed contacts) |
| Purpose | Robust policy learning | Accurate value estimation |

**Additional NoneStackCritic Terms:**

```mermaid
graph LR
    NoneStackCritic["NoneStackCritic"]
    
    NoneStackCritic --> BaseHeightScan["base_height_scan<br/>fine-resolution height<br/>0.025×0.025m"]
    NoneStackCritic --> WheelHeights["left_wheel_height_scan<br/>right_wheel_height_scan<br/>wheel-specific terrain"]
    NoneStackCritic --> BaseLinVelZ["base_lin_vel_z<br/>vertical velocity"]
    NoneStackCritic --> BaseLinVelY["base_lin_vel_y<br/>lateral velocity"]
    NoneStackCritic --> JointTorques["joint_torques<br/>privileged information"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:196-241](), [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:243-293]()

---

## Temporal Stacking and Noise

### Observation Stacking

The `stack_policy` and `stack_critic` groups implement temporal buffering controlled by the `num_policy_stacks` and `num_critic_stacks` parameters (see [Observation Stacking](#6.2) for details). Stacking creates a history buffer:

```
stacked_obs[t] = [obs[t], obs[t-1], ..., obs[t-n+1]]
```

where `n` is the stack size. This provides the policy with temporal context for dynamic behaviors.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:195-241]()

### Noise Corruption

Policy observations include additive uniform noise (`Unoise`) to improve robustness during deployment:

| Observation Term | Noise Range | Purpose |
|------------------|-------------|---------|
| `base_ang_vel` | [-0.15, 0.15] | Angular velocity robustness |
| `base_projected_gravity` | [-0.05, 0.05] | Orientation estimation noise |
| `height_scan` | [-0.1, 0.1] | Terrain perception noise |

Critic observations have `enable_corruption: False` to provide clean signals for value function training.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:329-331](), [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:349]()

---

## Task-Specific Observation Customization

Tasks can customize observations by overriding specific terms or setting them to `None`. For example, the track_jump task disables terrain scanning on flat ground:

```python
# From flat_env_track_jump_cfg.py:158-185
def __post_init__(self):
    super().__post_init__()
    
    # Disable terrain scanners for flat environment
    self.scene.height_scanner = None
    self.scene.base_height_scanner = None
    self.scene.left_wheel_height_scanner = None
    self.scene.right_wheel_height_scanner = None
    self.scene.left_mask_sensor = None
    self.scene.right_mask_sensor = None
    
    # Remove corresponding observations
    self.observations.none_stack_policy.height_scan = None
    self.observations.none_stack_policy.base_pos_z.params["sensor_cfg"] = None
    self.observations.none_stack_policy.lift_mask = None
```

This pattern allows tasks to minimize observation dimensionality and computational cost when certain sensors are unnecessary.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:158-185]()

---

## Observation Data Flow Summary

```mermaid
graph TD
    subgraph PhysicalScene["Physical Scene"]
        RobotPhys["Robot Articulation<br/>URDF/USD asset"]
        TerrainPhys["Terrain Mesh<br/>collision geometry"]
    end
    
    subgraph SensorLayer["Sensor Layer"]
        RayCastSensors["RayCaster × 4<br/>height_scanner<br/>base/wheel scanners"]
        ContactSens["ContactSensor<br/>history_length: 3"]
        LiftSens["LiftMask × 2<br/>left/right sensors"]
    end
    
    subgraph FunctionLayer["Observation Functions"]
        VelFuncs["base_lin_vel_link<br/>base_ang_vel_link"]
        JointFuncs["joint_pos<br/>joint_vel<br/>joint_pos_leg_gear"]
        HeightFuncs["height_scan<br/>base_pos_z_rel_link"]
        ContactFuncs["is_contact"]
        MaskFuncs["lift_mask_by_height_scan"]
    end
    
    subgraph GroupLayer["Observation Groups"]
        SP["StackPolicy<br/>8 terms<br/>temporal buffer<br/>Unoise"]
        NSP["NoneStackPolicy<br/>9 terms<br/>current frame<br/>Unoise"]
        SC["StackCritic<br/>8 terms<br/>temporal buffer<br/>no noise"]
        NSC["NoneStackCritic<br/>13 terms<br/>privileged info<br/>no noise"]
    end
    
    subgraph NetworkLayer["Neural Networks"]
        Actor["Policy Network<br/>Actor<br/>input: SP + NSP"]
        ValueFunc["Critic Network<br/>Value Function<br/>input: SC + NSC"]
    end
    
    RobotPhys --> RayCastSensors
    RobotPhys --> ContactSens
    RobotPhys --> LiftSens
    TerrainPhys --> RayCastSensors
    TerrainPhys --> LiftSens
    
    RobotPhys --> VelFuncs
    RobotPhys --> JointFuncs
    RayCastSensors --> HeightFuncs
    ContactSens --> ContactFuncs
    LiftSens --> MaskFuncs
    
    VelFuncs --> SP
    JointFuncs --> SP
    VelFuncs --> NSP
    HeightFuncs --> NSP
    ContactFuncs --> NSP
    MaskFuncs --> NSP
    
    VelFuncs --> SC
    JointFuncs --> SC
    HeightFuncs --> NSC
    ContactFuncs --> NSC
    
    SP --> Actor
    NSP --> Actor
    SC --> ValueFunc
    NSC --> ValueFunc
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/velocity_env_cfg.py:42-377](), [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py:1-250]()

---

# Page: Reward System

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/extension.toml](config/extension.toml)
- [lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip](lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py)
- [pyproject.toml](pyproject.toml)
- [scripts/co_rl/core/wrapper/__init__.py](scripts/co_rl/core/wrapper/__init__.py)

</details>



## Purpose and Scope

This page describes the reward system architecture used in the lab.flamingo extension for training locomotion policies. The reward system defines how agents are incentivized to perform desired behaviors through scalar reward signals. This covers reward function categories, implementation patterns, and configuration mechanisms. For information about how rewards integrate with the broader MDP structure, see [Environment System](#3). For task-specific reward configurations, see [Locomotion Tasks](#4).

---

## Reward Architecture Overview

The reward system in lab.flamingo is built on Isaac Lab's `RewardManager`, which computes a weighted sum of individual reward terms at each timestep. The architecture supports both **functional rewards** (stateless pure functions) and **stateful rewards** (class-based with persistent state).

```mermaid
graph TB
    subgraph "Reward Configuration"
        RewardsCfg["RewardsCfg<br/>(e.g., FlamingoRewardsCfg)"]
        RewTerm1["RewTerm<br/>func=track_lin_vel_xy_exp<br/>weight=1.0<br/>params={...}"]
        RewTerm2["RewTerm<br/>func=flat_orientation_l2<br/>weight=-5.0"]
        RewTerm3["RewTerm<br/>func=Trajectory_reward<br/>weight=2.0<br/>params={...}"]
    end
    
    subgraph "Reward Manager"
        RewardManager["RewardManager"]
        FuncRewards["Functional Rewards<br/>stateless functions"]
        StatefulRewards["Stateful Rewards<br/>ManagerTermBase classes"]
    end
    
    subgraph "Environment State"
        RobotState["Robot State<br/>joint_pos, velocities"]
        SensorData["Sensor Data<br/>ContactSensor, RayCaster"]
        Commands["Commands<br/>velocity, position targets"]
    end
    
    subgraph "Output"
        WeightedSum["Weighted Sum<br/>total_reward = Σ(weight_i * reward_i)"]
    end
    
    RewardsCfg --> RewTerm1
    RewardsCfg --> RewTerm2
    RewardsCfg --> RewTerm3
    
    RewTerm1 --> FuncRewards
    RewTerm2 --> FuncRewards
    RewTerm3 --> StatefulRewards
    
    FuncRewards --> RewardManager
    StatefulRewards --> RewardManager
    
    RobotState --> RewardManager
    SensorData --> RewardManager
    Commands --> RewardManager
    
    RewardManager --> WeightedSum
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:47-132]()

### RewardTermCfg Structure

Each reward term is configured using `RewardTermCfg` from Isaac Lab's manager system:

| Field | Type | Description |
|-------|------|-------------|
| `func` | callable or class | Reward function (stateless) or `ManagerTermBase` subclass (stateful) |
| `weight` | float | Multiplier applied to reward value; negative weights create penalties |
| `params` | dict | Additional parameters passed to the reward function |

Example configuration:
```python
track_lin_vel_xy_exp = RewTerm(
    func=mdp.track_lin_vel_xy_link_exp, 
    weight=1.0, 
    params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:44-53]()

---

## Reward Categories

### Velocity Tracking Rewards

Velocity tracking rewards incentivize the robot to follow commanded linear and angular velocities using exponential kernels for smooth gradients.

```mermaid
graph LR
    subgraph "Inputs"
        VelCmd["base_velocity command<br/>lin_vel_x, lin_vel_y, ang_vel_z"]
        RobotVel["robot velocities<br/>root_link_lin_vel_b<br/>root_link_ang_vel_b"]
    end
    
    subgraph "Reward Functions"
        TrackLinVel["track_lin_vel_xy_link_exp<br/>exp(-error²/std²)"]
        TrackAngVel["track_ang_vel_z_link_exp<br/>exp(-error²/std²)"]
    end
    
    VelCmd --> TrackLinVel
    VelCmd --> TrackAngVel
    RobotVel --> TrackLinVel
    RobotVel --> TrackAngVel
    
    TrackLinVel --> Reward["Velocity Tracking Reward"]
    TrackAngVel --> Reward
```

**Core Functions:**

| Function | Location | Description |
|----------|----------|-------------|
| `track_lin_vel_xy_link_exp` | [velocity/mdp/rewards.py:27-38]() | Tracks XY linear velocity commands with exponential kernel |
| `track_ang_vel_z_link_exp` | [velocity/mdp/rewards.py:40-50]() | Tracks yaw angular velocity commands with exponential kernel |
| `track_pos_z_exp` | [velocity/mdp/rewards.py:64-92]() | Tracks base height commands, optionally terrain-adaptive |
| `track_base_roll_pitch_exp` | [velocity/mdp/rewards.py:126-147]() | Tracks commanded roll/pitch orientation |

The exponential kernel `exp(-error²/std²)` provides:
- Smooth gradients near the target (reward ≈ 1.0)
- Graceful degradation for larger errors
- Tunable sensitivity via `std` parameter

**Position Tracking Variant:**

For position-reaching tasks, analogous functions compute distance-based rewards:

| Function | Location | Description |
|----------|----------|-------------|
| `track_pos_xy_exp` | [position/mdp/rewards.py:28-36]() | Tracks XY position goals with exponential kernel |
| `track_pos_xyz_exp` | [position/mdp/rewards.py:38-46]() | Tracks 3D position goals |
| `reward_smoothing_ang_vel_z_exp` | [position/mdp/rewards.py:48-72]() | Encourages smooth yaw rotation toward goal heading |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:27-147](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-84]()

---

### Posture and Stability Rewards

Posture rewards maintain upright orientation and target base height, critical for stability on uneven terrain.

```mermaid
graph TB
    subgraph "Orientation Rewards"
        FlatOrient["flat_orientation_l2<br/>penalty on projected_gravity_b[:2]"]
        FlatEuler["flat_euler_angle_l2<br/>penalty on roll/pitch angles"]
        FlatEulerExp["flat_euler_angle_exp<br/>exp(-temp * |roll+pitch|)"]
    end
    
    subgraph "Height Rewards"
        BaseHeight["base_height_adaptive_l2<br/>(current_z - target_height)²"]
        TerrainAdaptive["Optional: adjust target<br/>using RayCaster sensor"]
    end
    
    ProjectedGrav["asset.data.projected_gravity_b"] --> FlatOrient
    EulerAngles["euler_xyz_from_quat<br/>asset.data.root_link_quat_w"] --> FlatEuler
    EulerAngles --> FlatEulerExp
    
    BaseZ["asset.data.root_link_pos_w[:, 2]"] --> BaseHeight
    RayCaster["height_scanner.data.ray_hits_w"] --> TerrainAdaptive
    TerrainAdaptive --> BaseHeight
```

**Key Functions:**

| Function | Location | Description |
|----------|----------|-------------|
| `flat_orientation_l2` | [position/mdp/rewards.py:287-297]() | Penalizes XY components of projected gravity (L2 squared) |
| `flat_euler_angle_l2` | [velocity/mdp/rewards.py:149-160]() | Penalizes roll and pitch angles (L2 squared) |
| `flat_euler_angle_exp` | [velocity/mdp/rewards.py:162-176]() | Exponential reward for flat orientation |
| `base_height_adaptive_l2` | Defined in mdp | L2 penalty on height error, optionally terrain-relative |

**Terrain-Adaptive Height:**
When a `sensor_cfg` (RayCaster) is provided, the target height is adjusted by `mean(sensor.data.ray_hits_w[..., 2])`, enabling the robot to maintain consistent clearance over rough terrain.

**Event-Based Height Tracking:**
For jumping tasks, `base_height_adaptive_l2_event` [jump_rewards.py:238-263]() and `base_target_height_adaptive_l2_event` [jump_rewards.py:265-302]() switch between normal and event-specific target heights based on event command state.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:149-176](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:287-297](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:238-302]()

---

### Efficiency Rewards

Efficiency rewards minimize control effort and jerkiness, encouraging smooth, energy-efficient motions.

| Function | Location | Description | Typical Weight |
|----------|----------|-------------|----------------|
| `joint_torques_l2` | mdp | `Σ(torque²)` over specified joints | -5e-5 to -5e-8 |
| `dof_acc_l2` | mdp | `Σ(joint_acceleration²)` | -2.5e-7 |
| `action_rate_l2` | mdp | `Σ(action_t - action_{t-1})²` | -0.01 |

**Hierarchical Torque Penalties:**
Some configurations apply different weights to different joint groups:

```python
joint_torques_l2 = RewTerm(
    func=mdp.joint_torques_l2, 
    weight=-5.0e-8, 
    params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_joint", ".*_shoulder_joint", ".*_leg_joint"])}
)
wheel_torques_l2 = RewTerm(
    func=mdp.joint_torques_l2, 
    weight=-5.0e-7, 
    params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_wheel_joint"])}
)
```

This allows tuning separate penalties for leg joints (which require precise control) vs. wheel joints (which may tolerate higher torques).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:154-157]()

---

### Gait Rewards

Gait rewards shape foot contact patterns to encourage alternating foot lifts, proper clearance, and smooth stepping.

```mermaid
graph TB
    subgraph "Contact Sensing"
        ContactSensor["ContactSensor<br/>current_air_time<br/>last_air_time<br/>current_contact_time"]
        LiftMask["LiftMask Sensors<br/>left_mask, right_mask<br/>obstacle detection"]
    end
    
    subgraph "Basic Gait Rewards"
        FeetAirTime["feet_air_time<br/>reward if last_air_time > threshold"]
        FeetAirTimeBiped["feet_air_time_positive_biped<br/>reward single-stance phases"]
    end
    
    subgraph "Lift-Mask Enhanced"
        FeetAirTimeMask["feet_air_time_lift_mask<br/>amplify reward when masks active"]
        FootClearanceMask["foot_clearance_lift_mask<br/>penalize incorrect foot height"]
    end
    
    subgraph "Trajectory Tracking"
        TrajectoryReward["Trajectory_reward class<br/>IK-based trajectory following"]
    end
    
    ContactSensor --> FeetAirTime
    ContactSensor --> FeetAirTimeBiped
    ContactSensor --> FeetAirTimeMask
    ContactSensor --> FootClearanceMask
    LiftMask --> FeetAirTimeMask
    LiftMask --> FootClearanceMask
    LiftMask --> TrajectoryReward
```

**Core Functions:**

| Function | Location | Description |
|----------|----------|-------------|
| `feet_air_time` | [velocity/mdp/rewards.py:178-197]() | Rewards steps longer than threshold; zero if command is small |
| `feet_air_time_positive_biped` | [velocity/mdp/rewards.py:216-235]() | Rewards single-stance phases (one foot in air, one in contact) |
| `feet_air_time_lift_mask` | [velocity/mdp/rewards.py:237-275]() | Amplifies air time reward when LiftMask sensors detect obstacles |
| `foot_clearance_lift_mask` | [velocity/mdp/rewards.py:277-332]() | Penalizes foot height deviations when lift masks are active |

**Gait Sequencing with LiftMask:**
The LiftMask sensor [sensors.py]() detects terrain height gradients (threshold 0.03) to determine when each foot should lift over obstacles. When `left_lift_mask` or `right_lift_mask` is active, the corresponding gait reward is amplified, teaching the robot to step over obstacles adaptively.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:178-332](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:234-269]()

---

### Event-Based Rewards

Event-based rewards are active only during specific temporal phases, commonly used for jumping or other discrete maneuvers.

```mermaid
graph TB
    subgraph "Event Command"
        EventCmd["event_command<br/>flag: 0 or 1<br/>time_elapsed: seconds"]
        Phases["event_time ranges:<br/>pre-jump: [0, 0.3]<br/>jump: [0.3, 0.8]<br/>landing: [0.8, 1.2]"]
    end
    
    subgraph "Jump Rewards"
        LinVelZ["lin_vel_z_event<br/>reward upward velocity<br/>during jump phase"]
        PushGround["reward_push_ground_event<br/>reward ground contact force<br/>during jump phase"]
        FeetAirTimeEvent["feet_air_time_event<br/>reward air time<br/>when event active"]
    end
    
    subgraph "Completion Tracking"
        CompleteEvent["RewardCompleteEvent class<br/>jump_flag, jump_land_flag<br/>tracks success across phases"]
    end
    
    EventCmd --> LinVelZ
    EventCmd --> PushGround
    EventCmd --> FeetAirTimeEvent
    EventCmd --> CompleteEvent
    Phases --> LinVelZ
    Phases --> PushGround
```

**Key Event Rewards:**

| Function | Location | Description |
|----------|----------|-------------|
| `lin_vel_z_event` | [jump_rewards.py:19-66]() | Rewards upward velocity during jump phase [0.3, 0.8], downward velocity during landing |
| `reward_push_ground_event` | [jump_rewards.py:86-113]() | Rewards balanced foot forces aligned with Z-axis during jump phase |
| `feet_air_time_event` | [jump_rewards.py:115-138]() | Rewards air time when event command is active |
| `wheel_action_zero_event` | [jump_rewards.py:68-84]() | Penalizes wheel actions when no velocity command is given (during events) |

**Phase-Dependent Rewards:**
The `lin_vel_z_event` function uses temporal masking:
```python
pre_jump = (event_time < event_time_range[0]).float()  # [0, 0.3]
jump_phase = torch.logical_and(event_time >= event_time_range[0], event_time <= event_time_range[1]).float()  # [0.3, 0.8]
after_jump = torch.logical_and(event_time > event_time_range[1], event_time <= event_time_range[1] + 0.4).float()  # [0.8, 1.2]
```

Rewards are multiplied by these masks and the event flag `event_command[:, 0]`, activating only during the event.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:19-162]()

---

### Safety and Constraint Rewards

Safety rewards penalize undesired states such as undesired body contacts, joint limit violations, and excessive torques.

| Function | Description | Typical Weight |
|----------|-------------|----------------|
| `undesired_contacts` | Penalty for contact on specified bodies (e.g., shoulder, hip) above threshold | -1.0 |
| `joint_pos_limits` | Penalty for joints approaching position limits | -1.0 |
| `applied_torque_limits` | Penalty for torques approaching actuator limits | -0.025 to -0.1 |
| `joint_deviation_zero_l1` | L1 penalty on joint positions deviating from zero (e.g., hip joints) | -1.0 to -5.0 |
| `joint_align_l1` | L1 penalty encouraging joints to align (e.g., left/right symmetry) | -0.1 to -0.5 |
| `is_terminated` | Large penalty when episode terminates early (failure) | -50.0 to -200.0 |

**Example Configuration:**
```python
undesired_contacts = RewTerm(
    func=mdp.undesired_contacts,
    weight=-1.0,
    params={
        "sensor_cfg": SceneEntityCfg("contact_forces", body_names=[".*_shoulder_link", ".*_leg_link"]),
        "threshold": 1.0,
    },
)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:104-157]()

---

## Stateful Reward Classes

Some rewards require internal state to track temporal evolution across timesteps. These are implemented as classes inheriting from `ManagerTermBase`.

### Trajectory_reward Class

The `Trajectory_reward` class [velocity/mdp/rewards.py:335-584]() computes joint target positions using inverse kinematics (IK) to follow predefined foot trajectories, then rewards tracking those targets.

```mermaid
graph TB
    subgraph "Initialization"
        InitParams["Robot geometry:<br/>l_1, l_2, l_3, l_4<br/>joint offsets<br/>trajectory waypoints"]
    end
    
    subgraph "Trajectory Generation"
        TimeCalc["t = episode_length_buf * physics_dt"]
        CubicSpline["cubic_hermite_spline<br/>start_point, end_point<br/>start_vel, end_vel"]
        FootPos["left_P(t), right_P(t)<br/>desired foot positions"]
    end
    
    subgraph "Inverse Kinematics"
        IK3DOF["IK_3dof_leg<br/>x, y, z → θ₁, θ₂, θ₃"]
        Compensate["Compensate init joint pos:<br/>θ₂ -= π/4, θ₃ += π/2"]
    end
    
    subgraph "Reward Computation"
        CurrentPos["current_joint_pos<br/>from asset.data.joint_pos"]
        Error["error = (current - target)²"]
        Mask["Modulate by lift_mask:<br/>left reward * right_mask<br/>right reward * left_mask"]
        ExpReward["exp(-error / 0.25²)"]
    end
    
    InitParams --> TimeCalc
    TimeCalc --> CubicSpline
    CubicSpline --> FootPos
    FootPos --> IK3DOF
    IK3DOF --> Compensate
    Compensate --> Error
    CurrentPos --> Error
    Error --> ExpReward
    ExpReward --> Mask
```

**Key Methods:**
- `__init__`: Initializes robot geometry parameters and trajectory waypoints [rewards.py:337-403]()
- `__call__`: Computes current trajectory targets, runs IK, and returns tracking reward [rewards.py:405-480]()
- `cubic_hermite_spline`: Generates smooth trajectories using Hermite splines [rewards.py:482-511]()
- `IK_3dof_leg`: Solves 3-DOF leg inverse kinematics [rewards.py:533-584]()

**Usage:**
```python
trajectory_reward = RewTerm(
    func=Trajectory_reward,
    weight=2.0,
    params={
        "asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_joint", ".*_shoulder_joint", ".*_leg_joint"]),
        "height_sensor_cfg_left": SceneEntityCfg("left_wheel_height_scanner"),
        "height_sensor_cfg_right": SceneEntityCfg("right_wheel_height_scanner"),
        "mask_sensor_cfg_left": SceneEntityCfg("left_mask_sensor"),
        "mask_sensor_cfg_right": SceneEntityCfg("right_mask_sensor"),
    },
)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:335-584](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:566-815]()

---

### RewardCompleteEvent Class

The `RewardCompleteEvent` class [jump_rewards.py:163-236]() tracks the success of multi-phase events (e.g., jumping and landing) using persistent flags.

```mermaid
graph TB
    subgraph "State Variables"
        JumpFlag["jump_flag: bool[num_envs]<br/>cleared on reset"]
        JumpLandFlag["jump_land_flag: bool[num_envs]<br/>cleared on reset"]
    end
    
    subgraph "Phase Detection"
        JumpWindow["jump_window:<br/>0.5 < event_time < 1.0"]
        JumpedHighEnough["base_z > 0.55<br/>feet_z > 0.25"]
        WheelsContact["wheels_contact:<br/>both feet contact_time > 0"]
    end
    
    subgraph "Flag Updates"
        SetJump["jump_flag |= jump_success"]
        SetLand["jump_land_flag |= jump_flag & landing_success"]
    end
    
    subgraph "Reward"
        JumpReward["reward = 1.0 if jump_flag"]
        LandReward["reward = 1.0 if jump_land_flag"]
    end
    
    JumpWindow --> SetJump
    JumpedHighEnough --> SetJump
    SetJump --> JumpFlag
    
    WheelsContact --> SetLand
    JumpFlag --> SetLand
    SetLand --> JumpLandFlag
    
    JumpFlag --> JumpReward
    JumpLandFlag --> LandReward
```

**Key Logic:**
- `jump_success`: Triggered when base and feet exceed height thresholds during jump window [jump_rewards.py:206-210]()
- `landing_success`: Triggered when both wheels make contact after jump [jump_rewards.py:212]()
- Flags persist across timesteps until episode reset [jump_rewards.py:232-234]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:163-236]()

---

## Reward Configuration in Environment Configs

Rewards are configured in environment configuration classes by defining a `RewardsCfg` inner class containing `RewardTermCfg` attributes.

### Configuration Example

```mermaid
graph LR
    subgraph "Environment Config"
        EnvCfg["FlamingoRoughEnvCfg"]
        RewardsCfg["FlamingoRewardsCfg"]
    end
    
    subgraph "Reward Terms"
        Track["position_tracking<br/>weight=3.0"]
        Orient["flat_orientation_l2<br/>weight=-5.0"]
        Height["base_height<br/>weight=-25.0"]
        Torque["joint_torques_l2<br/>weight=-5e-8"]
        Term["termination_penalty<br/>weight=-50.0"]
    end
    
    EnvCfg --> RewardsCfg
    RewardsCfg --> Track
    RewardsCfg --> Orient
    RewardsCfg --> Height
    RewardsCfg --> Torque
    RewardsCfg --> Term
```

**Reward Configuration Structure:**
```python
@configclass
class FlamingoRewardsCfg():
    # Tracking rewards
    position_tracking = RewTerm(
        func=mdp.track_pos_xy_exp,
        weight=3.0,
        params={"temperature": 4.0, "command_name": "pose_command", "scaler": 2.5},
    )
    
    # Posture rewards
    flat_orientation_l2 = RewTerm(func=mdp.flat_euler_angle_l2, weight=-5.0)
    
    base_height = RewTerm(
        func=mdp.base_height_adaptive_l2,
        weight=-25.0,
        params={
            "target_height": 0.36288,
            "asset_cfg": SceneEntityCfg("robot", body_names="base_link"),
            "sensor_cfg": SceneEntityCfg("height_scanner"),
        },
    )
    
    # Efficiency rewards
    joint_torques_l2 = RewTerm(
        func=mdp.joint_torques_l2, 
        weight=-5.0e-8, 
        params={"asset_cfg": SceneEntityCfg("robot", joint_names=[".*_hip_joint", ".*_shoulder_joint", ".*_leg_joint"])}
    )
    
    # Safety rewards
    termination_penalty = RewTerm(func=mdp.is_terminated, weight=-50.0)

@configclass
class FlamingoRoughEnvCfg(LocomotionPositionRoughEnvCfg):
    rewards: FlamingoRewardsCfg = FlamingoRewardsCfg()
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-164]()

---

### Weight Tuning Guidelines

Reward weights determine the relative importance of each objective. General principles:

| Reward Type | Weight Range | Rationale |
|-------------|--------------|-----------|
| Primary task (tracking) | 1.0 to 5.0 | Main training objective; positive, high magnitude |
| Posture stability | -5.0 to -25.0 | Critical for viability; negative (penalty) |
| Efficiency (torques, acc) | -1e-4 to -1e-8 | Regularization; small negative to avoid overpowering task |
| Gait shaping | 0.5 to 2.5 | Positive reward for desired stepping patterns |
| Safety (contacts, limits) | -1.0 to -5.0 | Negative to discourage violations |
| Termination penalty | -50.0 to -200.0 | Large negative to strongly discourage failure |

**Balancing Multiple Objectives:**
- Start with task-tracking rewards at weight 1.0
- Add stability/posture penalties at 5-10x smaller magnitude
- Add efficiency penalties at 100-1000x smaller magnitude
- Tune iteratively based on training behavior

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:48-132]()

---

### Curriculum Learning with Rewards

Reward weights can be modified during training using curriculum terms. This allows gradually increasing task difficulty or shifting emphasis between objectives.

**Example:**
```python
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    curriculum_dof_torques = CurrTerm(
        func=mdp.modify_reward_weight, 
        params={"term_name": "dof_torques_l2", "weight": -2.5e-3, "num_steps": 50000}
    )
```

This gradually increases the magnitude of the `dof_torques_l2` penalty over 50,000 steps, encouraging more efficient control as the policy matures.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:22-34]()

---

## Reward Computation Summary

The `RewardManager` computes the total reward each timestep as:

```
total_reward[i] = Σ_j (weight_j * reward_func_j(env, **params_j))
```

Where:
- `i` indexes parallel environments (batch dimension)
- `j` indexes reward terms
- `reward_func_j` returns a tensor of shape `[num_envs]`
- `weight_j` scales the contribution of each term

The total reward is used by the RL algorithm (PPO, SAC, etc.) to update the policy via backpropagation through the value function and policy gradient.

**Sources:** High-level system diagram 3, Isaac Lab documentation on `RewardManager`

---

# Page: Actions, Commands, and Events

# Actions, Commands, and Events

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



This page describes the action space, command generation system, and event management architecture that together define how agents interact with the environment and how environment dynamics are randomized. Actions specify the control outputs from policies, commands define task objectives that vary over time, and events handle initialization, randomization, and runtime disturbances.

For information about how observations are structured and fed to policies, see [Observation System](#3.2). For details on reward functions that evaluate agent performance, see [Reward System](#3.3).

## Action Space

The action space defines the control interface between the trained policy and the robot actuators. In the lab.flamingo framework, actions are configured through the articulation asset's actuator models rather than explicit action space configuration objects.

### Actuator Control Modes

The Flamingo robot uses a hybrid control scheme combining position-controlled joints and velocity-controlled wheels:

| Joint Type | Control Mode | Joints | Action Dimension |
|------------|--------------|--------|------------------|
| Hip | Position | `left_hip_joint`, `right_hip_joint` | 2 |
| Shoulder | Position | `left_shoulder_joint`, `right_shoulder_joint` | 2 |
| Leg | Position | `left_leg_joint`, `right_leg_joint` | 2 |
| Wheel | Velocity | `left_wheel_joint`, `right_wheel_joint` | 2 |

**Total action dimension: 8** (6 position commands + 2 velocity commands)

The actuator models in the robot asset configuration [lab/flamingo/assets/flamingo/]() define the control modes, PD gains, effort limits, and velocity limits for each joint. Position-controlled joints use implicit PD control with configurable stiffness and damping, while velocity-controlled wheels accept direct angular velocity targets.

### Action Scaling and Clipping

Actions output by the policy network are scaled and clipped according to the actuator configuration:

```mermaid
graph LR
    PolicyNet["Policy Network<br/>outputs raw actions"] --> ActionBuffer["Action Buffer<br/>stores previous action"]
    ActionBuffer --> ScaleClip["Scale & Clip<br/>per actuator limits"]
    ScaleClip --> PDControl["PD Controller<br/>position joints"]
    ScaleClip --> VelControl["Velocity Controller<br/>wheel joints"]
    PDControl --> Torques["Joint Torques<br/>applied to simulation"]
    VelControl --> Torques
```

**Sources:** High-level architecture diagrams (Diagram 3), [lab/flamingo/assets/flamingo/]()

---

## Command System

Commands represent time-varying task objectives that the policy must track. The command system generates and periodically resamples target values for velocity, position, orientation, or event triggers. Commands are observable to the policy and used by reward functions to evaluate tracking performance.

### Command Architecture

```mermaid
graph TB
    subgraph "Command Manager"
        BaseVel["base_velocity<br/>UniformVelocityCommand"]
        PosGoal["position<br/>TerrainBasedPose2dCommand"]
        RollPitch["roll_pitch<br/>UniformPositionCommand"]
        EventCmd["event<br/>EventCommandCfg"]
    end
    
    subgraph "Command Parameters"
        Ranges["ranges<br/>lin_vel_x/y/z<br/>ang_vel_z<br/>pos_z<br/>heading"]
        Resample["resampling_time_range<br/>periodic regeneration"]
        Standing["rel_standing_envs<br/>zero command fraction"]
    end
    
    subgraph "Usage"
        Observations["Observation Groups<br/>velocity_commands<br/>roll_pitch_commands<br/>event_commands"]
        Rewards["Reward Functions<br/>track_lin_vel_xy_exp<br/>track_ang_vel_z_exp<br/>lin_vel_z_event"]
    end
    
    BaseVel --> Ranges
    BaseVel --> Resample
    BaseVel --> Standing
    
    BaseVel --> Observations
    RollPitch --> Observations
    EventCmd --> Observations
    
    BaseVel --> Rewards
    EventCmd --> Rewards
```

### Base Velocity Command

The `base_velocity` command generates random target velocities for the robot base. This is the primary command type used in velocity tracking tasks.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212]():

```python
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `ranges.lin_vel_x` | (float, float) | Linear velocity range in body x-axis [m/s] |
| `ranges.lin_vel_y` | (float, float) | Linear velocity range in body y-axis [m/s] |
| `ranges.ang_vel_z` | (float, float) | Angular velocity range around z-axis [rad/s] |
| `ranges.pos_z` | (float, float) | Target height range [m], used in track_z task |
| `ranges.heading` | (float, float) | Target heading angle range [rad] |
| `resampling_time_range` | (float, float) | Time interval for command regeneration [s] |
| `rel_standing_envs` | float | Fraction of environments with zero velocity |

The `resampling_time_range` determines how long each command persists before regeneration. For example, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:215]() sets `(9.0, 13.0)` for long-duration commands in training, while [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:279]() uses `(3.0, 8.0)` for more dynamic evaluation.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:271-276](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:186-192]()

### Event Command

The `EventCommandCfg` generates temporal event triggers used for discrete behaviors like jumping. Events have three phases: pre-event (standing), event (execution), and post-event (recovery).

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:23-29]():

```python
event = mdp.EventCommandCfg(
    asset_name="robot",
    resampling_time_range=(3.0, 5.0),
    rel_standing_envs=0.1,
    event_during_time=1.2,
    debug_vis=True,
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `resampling_time_range` | (float, float) | Total cycle time including all phases [s] |
| `rel_standing_envs` | float | Fraction of environments without events |
| `event_during_time` | float | Duration of the event execution phase [s] |
| `debug_vis` | bool | Enable visualization markers for debugging |

Event commands expose three observable values:
- `flag`: Boolean indicating if currently in event phase
- `duration`: Total time remaining in event cycle
- `time_elapsed`: Time since event cycle started

Event-based rewards can key off these values to apply rewards only during specific phases. For example, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:54-64]() rewards upward velocity only during the jump window:

```python
lin_vel_z_event = RewTerm(
    func=mdp_jump.lin_vel_z_event,
    weight=2.5,
    params={"event_command_name": "event",
            "event_time_range": (0.3, 0.8),
            "max_up_vel": 4.0,
            ...
    }
)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:54-75]()

### Roll-Pitch Command

The `UniformPositionCommand` for roll-pitch tracking generates target orientations for the robot base. This command type is disabled in most standard tasks but can be enabled for orientation tracking variants.

**Typical configuration** (disabled by default):
```python
self.observations.none_stack_policy.roll_pitch_commands = None
self.observations.none_stack_critic.roll_pitch_commands = None
```

When enabled, this command works with reward functions like `track_roll_exp` and `track_pitch_exp` to train orientation control behaviors.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:174-177]()

---

## Event System

The event system manages three categories of runtime operations: initialization at episode start, periodic disturbances during episodes, and domain randomization for sim-to-real transfer. Events are defined in the environment configuration's `events` attribute using Isaac Lab's event manager.

### Event Categories and Timing

```mermaid
graph LR
    subgraph "Episode Lifecycle"
        Start["Episode Start<br/>t=0"] --> Startup["Startup Events<br/>reset_base<br/>reset_robot_joints"]
        Startup --> Training["Training Loop<br/>Interval Events<br/>push_robot"]
        Training --> End["Episode End<br/>max_episode_length"]
    end
    
    subgraph "Domain Randomization"
        RandomOnce["Applied Once per Episode<br/>add_base_mass<br/>physics_material<br/>actuator_gains"]
    end
    
    Start --> RandomOnce
    RandomOnce --> Training
```

### Reset Events (Startup)

Reset events initialize robot state at the beginning of each episode. These execute once per episode before any simulation steps.

#### reset_base

Randomizes the robot's root link pose and velocity in the world frame.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:202-212]():

```python
self.events.reset_base.params = {
    "pose_range": {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)},
    "velocity_range": {
        "x": (0.0, 0.0),
        "y": (0.0, 0.0),
        "z": (0.0, 0.0),
        "roll": (-0.25, 0.25),
        "pitch": (-0.25, 0.25),
        "yaw": (0.0, 0.0),
    },
}
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `pose_range.x/y` | (float, float) | Position offset range [m] |
| `pose_range.yaw` | (float, float) | Yaw angle range [rad] |
| `velocity_range.x/y/z` | (float, float) | Linear velocity range [m/s] |
| `velocity_range.roll/pitch/yaw` | (float, float) | Angular velocity range [rad/s] |

Training configurations use wide ranges to encourage robust policies, while play configurations [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:266-276]() narrow ranges to `(0.0, 0.0)` for deterministic evaluation.

#### reset_robot_joints

Randomizes joint positions at episode initialization.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:181]():

```python
self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)
```

The position range specifies a uniform distribution around the default joint positions defined in the robot asset. Training uses small perturbations like `(-0.1, 0.1)` radians, while play mode may use zero range for consistent starts.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:181-205](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:188-212]()

### Domain Randomization Events (Startup)

Domain randomization events modify physical properties once per episode to improve sim-to-real transfer. These also execute at episode start but randomize physics rather than state.

#### add_base_mass

Randomizes the robot's total mass by adding a random offset to the base link.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:188-189]():

```python
self.events.add_base_mass.params["asset_cfg"].body_names = ["base_link"]
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 3.0)
```

The `mass_distribution_params` tuple specifies `(min_offset, max_offset)` in kg. Training configurations use wide ranges like `(-0.75, 3.0)` kg to simulate payload variations, while play mode [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:250-251]() narrows to `(-0.75, 1.0)` kg.

#### physics_material

Randomizes friction coefficients between the robot and terrain.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:192-194]():

```python
self.events.physics_material.params["asset_cfg"].body_names = [".*_link"]
self.events.physics_material.params["static_friction_range"] = (0.3, 1.0)
self.events.physics_material.params["dynamic_friction_range"] = (0.3, 0.8)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `asset_cfg.body_names` | List[str] | Regex patterns for bodies to randomize |
| `static_friction_range` | (float, float) | Static friction coefficient range |
| `dynamic_friction_range` | (float, float) | Dynamic friction coefficient range |

The regex pattern `".*_link"` applies randomization to all robot links. Different tasks may adjust ranges; for example, track_jump [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:199-201]() uses slightly higher static friction `(0.3, 1.2)` to support jumping.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:188-194](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:252-258]()

### Interval Events (Runtime)

Interval events trigger periodically during episode execution to apply external disturbances. These test policy robustness to unexpected forces.

#### push_robot

Applies random velocity impulses to the robot base at regular intervals.

**Configuration example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:183-186]():

```python
self.events.push_robot.interval_range_s = (13.0, 15.0)
self.events.push_robot.params = {
    "velocity_range": {"x": (-1.0, 1.0), "y": (-1.0, 1.0), "z": (-1.0, 1.0)},
}
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `interval_range_s` | (float, float) | Time between pushes [s] |
| `velocity_range.x/y/z` | (float, float) | Impulse velocity magnitude [m/s] |

The interval range controls push frequency, while velocity range determines disturbance magnitude. Training uses aggressive pushes with intervals like `(10.0, 15.0)` seconds, while evaluation [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:244-247]() may disable pushes entirely with zero velocity ranges.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:183-186](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:247-250]()

---

## Configuration Patterns

### Training vs Play Configurations

Task configurations follow a pattern where base training configs define aggressive randomization, while `_PLAY` variants reduce randomization for deterministic evaluation:

```mermaid
graph TB
    subgraph "Training Configuration"
        TrainBase["FlamingoFlatEnvCfg"]
        TrainEvents["Wide event ranges<br/>position_range: (-0.1, 0.1)<br/>mass_range: (-0.75, 3.0)<br/>push velocity: (-1.0, 1.0)"]
        TrainCmd["Variable commands<br/>resampling: (9.0, 13.0)<br/>standing: 0.2"]
    end
    
    subgraph "Play Configuration"
        PlayBase["FlamingoFlatEnvCfg_PLAY<br/>inherits from base"]
        PlayEvents["Narrow event ranges<br/>position_range: (-0.2, 0.2)<br/>mass_range: (-0.75, 1.0)<br/>push velocity: (0.0, 0.0)"]
        PlayCmd["Faster commands<br/>resampling: (3.0, 8.0)<br/>standing: 0.5"]
        PlayObs["Disable corruption<br/>enable_corruption = False"]
    end
    
    TrainBase --> TrainEvents
    TrainBase --> TrainCmd
    
    TrainBase --> PlayBase
    PlayBase --> PlayEvents
    PlayBase --> PlayCmd
    PlayBase --> PlayObs
```

**Example pattern** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:224-283]():

Training config defines broad randomization, then play config calls `super().__post_init__()` and overrides specific parameters to reduce randomization while maintaining the same reward structure and observation groups.

### Command and Event Coordination

Commands and events can be coordinated to create complex behaviors. For example, the track_jump task [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-76]() combines:

1. **base_velocity command** for continuous locomotion
2. **event command** for jump triggers  
3. **Event-conditioned rewards** that activate during jump windows

This coordination enables the policy to learn context-dependent behaviors: drive normally during non-event phases, execute jumps during event phases.

### Disabling Commands and Observations

Tasks can disable specific command types and their corresponding observations by setting them to `None`:

**Example** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:174-177]():

```python
self.observations.none_stack_policy.roll_pitch_commands = None
self.observations.none_stack_policy.event_commands = None
self.observations.none_stack_critic.roll_pitch_commands = None
self.observations.none_stack_critic.event_commands = None
```

This pattern allows tasks to inherit from rich base configurations but selectively disable unused features without affecting other components.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:224-283](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:233-293]()

---

## Action-Command-Event Integration

The following diagram shows how actions, commands, and events integrate into the MDP loop:

```mermaid
graph TB
    subgraph "Episode Initialization"
        ResetEvents["Reset Events<br/>reset_base<br/>reset_robot_joints"]
        DomainRand["Domain Randomization<br/>add_base_mass<br/>physics_material"]
    end
    
    subgraph "Timestep Loop"
        Commands["Command Manager<br/>resample if timer expired"]
        Observations["Build Observations<br/>includes command values"]
        Policy["Policy Network<br/>obs → actions"]
        Actions["Apply Actions<br/>joint targets"]
        Physics["Physics Step<br/>simulate dynamics"]
        IntervalEvents["Interval Events<br/>push_robot if timer expired"]
        Rewards["Compute Rewards<br/>track commands<br/>penalize violations"]
    end
    
    ResetEvents --> DomainRand
    DomainRand --> Commands
    Commands --> Observations
    Observations --> Policy
    Policy --> Actions
    Actions --> Physics
    Physics --> IntervalEvents
    IntervalEvents --> Rewards
    Rewards --> Commands
```

Each timestep follows this sequence:

1. **Command resampling**: Check if resampling timer has expired; if so, generate new commands
2. **Observation construction**: Assemble observation groups including current command values
3. **Policy inference**: Policy network processes observations and outputs actions
4. **Action application**: Actions are scaled/clipped and sent to actuators as position or velocity targets
5. **Physics simulation**: Simulator steps forward with applied torques
6. **Interval events**: Check if any interval events (like push_robot) should trigger
7. **Reward computation**: Evaluate reward terms based on state, actions, and commands

This cycle repeats until episode termination or timeout.

**Sources:** High-level architecture diagrams (Diagrams 3 and 4), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-220]()

---

# Page: Terrain and Scene Setup

# Terrain and Scene Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



This page details the terrain generation system, sensor placement, and scene configuration for locomotion tasks in the lab.flamingo extension. It covers how different terrain types are generated, how sensors are positioned on the robot for exteroceptive perception, and how scene entities (lighting, physics materials) are configured.

For information about how observations are computed from these sensors, see [Observation System](#3.2). For task-specific scene configurations, see [Locomotion Tasks](#4).

---

## Overview

The scene setup in lab.flamingo consists of three primary components:

1. **Terrain Generation**: Procedural or flat terrain surfaces for robot locomotion
2. **Sensor Placement**: RayCaster height scanners, ContactSensors, and LiftMask sensors attached to the robot
3. **Scene Entities**: Lighting, physics materials, and collision properties

All scene configurations inherit from `InteractiveSceneCfg` and define entities that persist across environment resets. The scene is instantiated once at environment creation and provides the physical context for MDP interactions.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:40-93]()

---

## Terrain System Architecture

The terrain system uses Isaac Lab's `TerrainImporterCfg` to define terrain properties and generation strategies. There are two primary terrain modes:

### Terrain Configuration Hierarchy

```mermaid
graph TB
    TerrainImporterCfg["TerrainImporterCfg<br/>prim_path: /World/ground"]
    
    subgraph "Terrain Types"
        PlaneType["terrain_type: 'plane'<br/>Flat infinite ground"]
        GeneratorType["terrain_type: 'generator'<br/>Procedural terrain"]
    end
    
    subgraph "Generator Configurations"
        RoughCfg["ROUGH_TERRAINS_CFG<br/>velocity tasks<br/>HfRandomUniform<br/>MeshRandomGrid<br/>PyramidSloped"]
        StairCfg["ROUGH_TERRAINS_CFG<br/>position tasks<br/>HfPyramidStairsTerrainCfg<br/>inverted: True"]
    end
    
    subgraph "Terrain Properties"
        PhysicsMat["RigidBodyMaterialCfg<br/>static_friction<br/>dynamic_friction<br/>restitution"]
        VisualMat["MdlFileCfg<br/>Shingles_01.mdl<br/>project_uvw"]
        Curriculum["Curriculum Settings<br/>difficulty_range<br/>max_init_terrain_level"]
    end
    
    TerrainImporterCfg --> PlaneType
    TerrainImporterCfg --> GeneratorType
    
    GeneratorType --> RoughCfg
    GeneratorType --> StairCfg
    
    TerrainImporterCfg --> PhysicsMat
    TerrainImporterCfg --> VisualMat
    TerrainImporterCfg --> Curriculum
    
    PlaneType -.->|FlatEnvCfg| FlatTask["Flat Tasks<br/>stand_drive<br/>track_z<br/>track_rp"]
    RoughCfg -.->|RoughEnvCfg| RoughTask["Rough Tasks<br/>stand_drive<br/>velocity tracking"]
    StairCfg -.->|PositionRoughEnvCfg| StairTask["Stair Tasks<br/>position reaching"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-146](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:48-65]()

---

## Flat Terrain Configuration

Flat terrain tasks use an infinite plane with no height variation. This is the simplest terrain type used for initial policy training.

### Configuration Pattern

```python
# From flat_env_stand_drive_cfg.py
self.scene.terrain.terrain_type = "plane"
self.scene.terrain.terrain_generator = None
```

When `terrain_type = "plane"`, the following simplifications apply:

| Scene Component | Flat Configuration | Purpose |
|----------------|-------------------|---------|
| `height_scanner` | Set to `None` | No terrain height variation to measure |
| `base_height_scanner` | Set to `None` | Base height relative to flat plane is constant |
| `left_wheel_height_scanner` | Set to `None` | Wheel height scanners not needed |
| `right_wheel_height_scanner` | Set to `None` | Wheel height scanners not needed |
| `left_mask_sensor` | Set to `None` | No obstacles to detect |
| `right_mask_sensor` | Set to `None` | No obstacles to detect |

Corresponding observations are also removed from observation groups when sensors are disabled.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-161]()

---

## Rough Terrain Generation

Rough terrains are procedurally generated using `TerrainGeneratorCfg` with various sub-terrain types. The system supports curriculum learning by generating terrains with increasing difficulty levels.

### Velocity Task Rough Terrain

For velocity tracking tasks, rough terrains include multiple sub-terrain types with varied geometries:

| Sub-Terrain Type | Class | Proportion | Key Parameters |
|------------------|-------|------------|----------------|
| `pyramid_stairs` | `MeshPyramidStairsTerrainCfg` | 0.3 | `step_height_range=(0.005, 0.18)`<br/>`step_width=0.3`<br/>`holes=True` |
| `pyramid_stairs_inv` | `MeshInvertedPyramidStairsTerrainCfg` | 0.3 | `step_height_range=(0.005, 0.18)`<br/>`inverted=True` |
| `boxes` | `MeshRandomGridTerrainCfg` | 0.05 | `grid_width=0.45`<br/>`grid_height_range=(0.01, 0.025)` |
| `random_rough` | `HfRandomUniformTerrainCfg` | 0.1 | `noise_range=(0.02, 0.05)`<br/>`noise_step=0.02` |
| `hf_pyramid_slope` | `HfPyramidSlopedTerrainCfg` | 0.2 | `slope_range=(0.0, 0.4)` |
| `hf_pyramid_slope_inv` | `HfInvertedPyramidSlopedTerrainCfg` | 0.2 | `slope_range=(0.0, 0.4)` |

The `proportion` field determines the frequency of each sub-terrain in the generated grid.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py:12-53]()

### Position Task Stair Terrain

For position-reaching tasks, a specialized stair configuration is used:

```python
# ROUGH_TERRAINS_CFG from stair_config.py
TerrainGeneratorCfg(
    size=(10.0, 10.0),
    border_width=7.5,
    num_rows=20,
    num_cols=10,
    difficulty_range=(0.01, 0.7),
    sub_terrains={
        "hf_pyramid_stair_inv": HfPyramidStairsTerrainCfg(
            inverted=True,
            proportion=0.9,
            step_height_range=(0.01, 0.18),
            step_width=0.4,
            platform_width=2.5,
            flat_patch_sampling={
                "root_spawn": FlatPatchSamplingCfg(...),
                "target": FlatPatchSamplingCfg(...),
            },
        ),
    },
)
```

Key features:
- **Inverted stairs**: Stairs descend toward center, creating bowl-like topology
- **Flat patch sampling**: Defines spawn regions for robot (`root_spawn`) and goal positions (`target`)
- **High proportion (0.9)**: 90% of terrain is stairs for focused stair-climbing training
- **Larger size (10×10m)**: Accommodates longer position-reaching trajectories

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:13-54]()

### Terrain Curriculum Parameters

| Parameter | Purpose | Typical Values |
|-----------|---------|----------------|
| `max_init_terrain_level` | Initial difficulty level for spawning robots | `5` for rough, `None` for flat |
| `difficulty_range` | Minimum and maximum terrain difficulty | `(0.01, 0.7)` |
| `num_rows`, `num_cols` | Grid dimensions for terrain tiles | `20×10` for stairs, `2×2` for rough |
| `curriculum` | Enable/disable curriculum progression | `True` during training, `False` during play |
| `horizontal_scale` | Horizontal resolution of heightfields | `0.1` (10cm) |
| `vertical_scale` | Vertical resolution of heightfields | `0.005` (5mm) |

The curriculum system (detailed in [Environment Configuration](#3.1)) automatically increases `max_init_terrain_level` based on robot performance, progressively exposing robots to more difficult terrain tiles.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:13-24](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:429-436]()

---

## Sensor Configuration System

Sensors provide exteroceptive observations for terrain-aware locomotion. The sensor suite varies by terrain type and task requirements.

### Sensor Architecture Diagram

```mermaid
graph TB
    subgraph "Robot Articulation"
        BaseLink["base_link<br/>Robot base frame"]
        LeftWheel["left_wheel_link"]
        RightWheel["right_wheel_link"]
        BodyLinks["body_links<br/>shoulders, hips, legs"]
    end
    
    subgraph "RayCaster Sensors"
        HeightScanner["height_scanner<br/>GridPattern 1.0×0.6<br/>resolution: 0.07<br/>attach_yaw_only: True"]
        BaseHeight["base_height_scanner<br/>GridPattern 0.025×0.025<br/>resolution: 0.0125<br/>fine-grained"]
        LeftWheelHeight["left_wheel_height_scanner<br/>GridPattern 0.025×0.025"]
        RightWheelHeight["right_wheel_height_scanner<br/>GridPattern 0.025×0.025"]
    end
    
    subgraph "Contact Sensors"
        ContactForces["ContactSensorCfg<br/>body_names: .*<br/>history_length: 3<br/>track_air_time: True"]
    end
    
    subgraph "LiftMask Sensors"
        LeftMask["left_mask_sensor<br/>LiftMaskCfg<br/>gradient_threshold: 0.03"]
        RightMask["right_mask_sensor<br/>LiftMaskCfg<br/>gradient_threshold: 0.03"]
    end
    
    BaseLink --> HeightScanner
    BaseLink --> BaseHeight
    LeftWheel --> LeftWheelHeight
    RightWheel --> RightWheelHeight
    
    BodyLinks --> ContactForces
    LeftWheel --> ContactForces
    RightWheel --> ContactForces
    
    HeightScanner -.->|extends| LeftMask
    HeightScanner -.->|extends| RightMask
    
    HeightScanner -->|ray_hits_w| HeightObs["height_scan<br/>observation"]
    BaseHeight -->|ray_hits_w| BaseHeightObs["base_height_scan<br/>observation"]
    ContactForces -->|net_forces_w| ContactObs["contact forces<br/>is_contact<br/>feet_air_time"]
    LeftMask -->|mask| MaskObs["lift_mask<br/>observation"]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:68-78]()

### RayCaster Height Scanners

RayCaster sensors cast rays downward to measure terrain height around the robot. Multiple scanners provide different spatial resolutions:

#### Primary Height Scanner

```python
height_scanner = RayCasterCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base_link",
    offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 20.0)),
    attach_yaw_only=True,
    pattern_cfg=patterns.GridPatternCfg(
        resolution=0.07,  # 7cm spacing
        size=[1.0, 0.6]   # 1m forward/back, 0.6m left/right
    ),
    debug_vis=True,
    mesh_prim_paths=["/World/ground"],
)
```

Key parameters:
- **`attach_yaw_only=True`**: Scanner rotates with robot yaw but maintains world-frame pitch/roll, ensuring rays always point downward regardless of robot orientation
- **`offset.pos=(0.0, 0.0, 20.0)`**: Ray origin 20m above base link, allowing measurement of terrain up to 20m below
- **Grid pattern**: 15×9 grid (1.0/0.07 × 0.6/0.07) = 135 height measurements
- **Update period**: Set to `5 * decimation * sim.dt` (typically 10 Hz) in `__post_init__`

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:69-76](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:423-425]()

#### Fine-Grained Height Scanners

For precise height measurements at specific points (base, wheels), smaller scanners are used:

```python
# Example from velocity_env_cfg.py
base_height_scanner = RayCasterCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base_link",
    offset=RayCasterCfg.OffsetCfg(pos=(0.0, 0.0, 20.0)),
    attach_yaw_only=True,
    pattern_cfg=patterns.GridPatternCfg(
        resolution=0.0125,
        size=[0.025, 0.025]  # 2.5cm × 2.5cm patch
    ),
    debug_vis=False,
    mesh_prim_paths=["/World/ground"],
)
```

These provide 3×3 grids (9 measurements) within a 2.5cm square, useful for rewards that track base height relative to local terrain.

**Sources:** Configuration files show these sensors being defined in parent classes but set to `None` in many task-specific configs

### ContactSensor Configuration

`ContactSensor` tracks contact forces and timing across all robot bodies:

```python
contact_forces = ContactSensorCfg(
    prim_path="{ENV_REGEX_NS}/Robot/.*",
    history_length=3,
    track_air_time=True
)
```

Provides per-body measurements:
- **`net_forces_w`**: Contact force vector in world frame (history of 3 steps)
- **`current_contact_time`**: Duration of current contact phase
- **`current_air_time`**: Duration of current flight phase
- **`last_air_time`**: Duration of previous flight phase

These measurements enable gait-related rewards (e.g., `feet_air_time_positive_biped`) and safety checks (e.g., `undesired_contacts` on shoulders/legs).

**Update period**: `sim.dt` (every physics step) for accurate contact detection.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:78](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:426-427]()

### LiftMask Sensors

`LiftMask` sensors extend `RayCaster` with gradient-based obstacle detection. They analyze terrain height variation to determine when the robot should lift its feet:

```python
# Example from velocity_env_cfg.py
left_mask_sensor = LiftMaskCfg(
    prim_path="{ENV_REGEX_NS}/Robot/base_link",
    offset=LiftMaskCfg.OffsetCfg(pos=(0.0, 0.0, 20.0)),
    attach_yaw_only=True,
    pattern_cfg=patterns.GridPatternCfg(
        resolution=0.07,
        size=[0.8, 0.8]
    ),
    gradient_threshold=0.03,  # 3cm height change triggers mask
    debug_vis=True,
    mesh_prim_paths=["/World/ground"],
)
```

The `gradient_threshold` parameter defines the height variation (in meters) that activates the mask. When adjacent ray hits differ by more than 3cm, the mask signals an obstacle requiring leg lifting. The mask value is computed in `lift_mask_by_height_scan` observation function, conditioned on commanded velocity norm > 0.1.

**Sources:** Referenced in environment configurations but implemented in sensor modules (see [Observation System](#3.2) for usage)

---

## Scene Entity Configuration

Beyond terrain and sensors, the scene includes lighting, materials, and physics properties.

### Lighting Configuration

```mermaid
graph LR
    subgraph "Lighting Entities"
        DistantLight["AssetBaseCfg<br/>prim_path: /World/light<br/>DistantLightCfg"]
        DomeLight["AssetBaseCfg<br/>prim_path: /World/skyLight<br/>DomeLightCfg"]
    end
    
    subgraph "Distant Light Properties"
        DLColor["color: 0.75, 0.75, 0.75<br/>warm white"]
        DLIntensity["intensity: 4000.0"]
    end
    
    subgraph "Dome Light Properties"
        SLColor["color: 0.53, 0.81, 0.98<br/>sky blue"]
        SLIntensity["intensity: 1500.0"]
    end
    
    DistantLight --> DLColor
    DistantLight --> DLIntensity
    DomeLight --> SLColor
    DomeLight --> SLIntensity
```

The lighting setup provides:
- **Distant light**: Directional illumination simulating sunlight (warm white, high intensity)
- **Dome light**: Ambient sky illumination (sky blue, moderate intensity)

This combination ensures consistent visibility across all terrain types and reduces shadows that could interfere with height scanner measurements.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:80-92]()

### Physics Material Properties

Physics materials are configured at the terrain level and modified through domain randomization events:

```python
# Base terrain physics material
physics_material=sim_utils.RigidBodyMaterialCfg(
    friction_combine_mode="multiply",
    restitution_combine_mode="multiply",
    static_friction=1.0,
    dynamic_friction=1.0,
)

# Domain randomization event (mode="startup")
physics_material = EventTerm(
    func=mdp.randomize_rigid_body_material,
    params={
        "asset_cfg": SceneEntityCfg("robot", body_names=".*_link"),
        "static_friction_range": (0.3, 1.0),
        "dynamic_friction_range": (0.3, 0.8),
        "restitution_range": (0.0, 0.0),
        "num_buckets": 64,
    },
)
```

The base material provides nominal friction, while the startup event randomizes robot body materials across a range for sim-to-real robustness. The `multiply` combine mode ensures terrain and robot materials interact multiplicatively.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:54-59](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:192-194]()

---

## Task-Specific Scene Configurations

Different tasks enable/disable scene components based on requirements:

### Component Availability Matrix

| Scene Component | Flat Tasks | Rough Velocity Tasks | Position Stair Tasks |
|----------------|-----------|---------------------|---------------------|
| `terrain.terrain_type` | `"plane"` | `"generator"` | `"generator"` |
| `terrain.terrain_generator` | `None` | `ROUGH_TERRAINS_CFG` | `ROUGH_TERRAINS_CFG` (stairs) |
| `height_scanner` | `None` | Enabled (1.0×0.6) | Enabled (1.0×0.6) |
| `base_height_scanner` | `None` | `None` | `None` |
| `left_wheel_height_scanner` | `None` | `None` | `None` |
| `right_wheel_height_scanner` | `None` | `None` | `None` |
| `left_mask_sensor` | `None` | `None` | Enabled |
| `right_mask_sensor` | `None` | `None` | Enabled |
| `contact_forces` | Enabled | Enabled | Enabled |

The pattern: flat tasks disable all exteroceptive sensors, rough velocity tasks enable height scanning, position tasks enable height scanning and lift masks for complex navigation.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:148-160](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:215-226]()

### Play Mode Scene Modifications

When running inference (`_PLAY` config variants), scene parameters are adjusted:

```python
# From FlamingoRoughEnvCfg_PLAY
self.scene.num_envs = 100  # Reduced from 4096
self.scene.env_spacing = 2.5  # Increased from 0.0

# Terrain curriculum disabled
self.scene.terrain.max_init_terrain_level = None

# Smaller terrain grid
if self.scene.terrain.terrain_generator is not None:
    self.scene.terrain.terrain_generator.num_rows = 5
    self.scene.terrain.terrain_generator.num_cols = 5
    self.scene.terrain.terrain_generator.curriculum = True
```

Play mode creates fewer, more spaced environments with simplified terrain for visualization and analysis purposes. The terrain curriculum remains active but robots spawn randomly across difficulty levels (`max_init_terrain_level = None`).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:292-301]()

---

## Scene Initialization and Update Periods

Scene entities are created during environment initialization and persist across episodes. Update periods control how frequently sensors refresh:

```python
def __post_init__(self):
    # Simulation settings
    self.sim.dt = 0.005  # 200 Hz physics
    self.decimation = 4  # 50 Hz policy
    
    # Sensor update periods
    if self.scene.height_scanner is not None:
        # 10 Hz height scanner
        self.scene.height_scanner.update_period = self.decimation * self.sim.dt * 5.0
    
    if self.scene.contact_forces is not None:
        # Every physics step
        self.scene.contact_forces.update_period = self.sim.dt
```

Update frequencies:
- **Physics simulation**: 200 Hz (`sim.dt = 0.005`)
- **Policy control**: 50 Hz (`decimation = 4`)
- **Height scanners**: 10 Hz (every 5 policy steps)
- **Contact sensors**: 200 Hz (every physics step)

The slower height scanner update reduces computational cost while providing sufficiently recent terrain information for locomotion.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:412-427]()

---

## Scene Configuration Code Entities

Key classes and functions for scene configuration:

| Entity | Type | Location | Purpose |
|--------|------|----------|---------|
| `InteractiveSceneCfg` | Base class | isaaclab.scene | Parent class for all scene configs |
| `MySceneCfg` | Config class | position_rough_env_cfg.py:44-92 | Position task scene definition |
| `TerrainImporterCfg` | Config class | isaaclab.terrains | Terrain import and physics material |
| `TerrainGeneratorCfg` | Config class | stair_config.py, rough_config.py | Procedural terrain generation |
| `RayCasterCfg` | Config class | isaaclab.sensors | Height scanner configuration |
| `ContactSensorCfg` | Config class | isaaclab.sensors | Contact force tracking |
| `LiftMaskCfg` | Config class | sensors.py | Obstacle detection sensor |
| `patterns.GridPatternCfg` | Config class | isaaclab.sensors | Ray casting pattern definition |

Scene configs are instantiated in `__post_init__` methods of environment configs, where task-specific modifications (disabling sensors, changing terrain types) are applied.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:43-93]()

---

# Page: Task Registration

# Task Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)

</details>



This document explains how locomotion tasks are registered with the Gymnasium framework using `gym.register()`. Task registration creates named environment instances that link environment configurations with algorithm-specific settings, enabling users to specify tasks via command-line arguments like `--task Isaac-Velocity-Flat-Flamingo-v1-ppo`.

For information about the underlying environment configurations, see [Environment Configuration Classes](#3.1). For details about observation, reward, and command systems, see pages [3.2](#3.2), [3.3](#3.3), and [3.4](#3.4).

## Registration Mechanism

Tasks are registered using Gymnasium's `gym.register()` function, which creates a mapping from task ID strings to environment instances. The registration occurs in package `__init__.py` files and executes when the package is imported.

**Diagram: Task Registration Flow**
```mermaid
graph TB
    InitPy["__init__.py<br/>Package Import"]
    GymReg["gym.register()<br/>id, entry_point, kwargs"]
    
    subgraph "Registration Parameters"
        TaskID["id: Task Name String"]
        EntryPoint["entry_point:<br/>isaaclab.envs:ManagerBasedRLEnv"]
        Kwargs["kwargs:<br/>env_cfg_entry_point<br/>co_rl_cfg_entry_point"]
    end
    
    subgraph "Configuration Entry Points"
        EnvCfg["env_cfg_entry_point<br/>e.g. flat_env.flat_env_stand_drive_cfg:FlamingoFlatEnvCfg"]
        AlgoCfg["co_rl_cfg_entry_point<br/>e.g. agents.co_rl_cfg:FlamingoFlatPPORunnerCfg_Stand_Drive"]
    end
    
    subgraph "Runtime Usage"
        TrainScript["train.py --task Isaac-Velocity-Flat-Flamingo-v1-ppo"]
        GymMake["gym.make(task_name)"]
        EnvInstance["ManagerBasedRLEnv Instance"]
    end
    
    InitPy --> GymReg
    GymReg --> TaskID
    GymReg --> EntryPoint
    GymReg --> Kwargs
    
    Kwargs --> EnvCfg
    Kwargs --> AlgoCfg
    
    TrainScript --> GymMake
    GymMake --> EnvInstance
    EnvInstance --> EnvCfg
    EnvInstance --> AlgoCfg
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:1-182]()

The `gym.register()` call accepts three key parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique task identifier (e.g., `"Isaac-Velocity-Flat-Flamingo-v1-ppo"`) |
| `entry_point` | `str` | Isaac Lab environment class path: `"isaaclab.envs:ManagerBasedRLEnv"` |
| `kwargs` | `dict` | Configuration entry points and settings |
| `disable_env_checker` | `bool` | Set to `True` to bypass Gymnasium's default validation |

The `kwargs` dictionary contains two entry point strings:
- `env_cfg_entry_point`: Points to environment configuration class (e.g., `FlamingoFlatEnvCfg`)
- `co_rl_cfg_entry_point`: Points to algorithm runner configuration class (e.g., `FlamingoFlatPPORunnerCfg_Stand_Drive`)

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-39]()

## Task Naming Convention

Task IDs follow a structured naming convention that encodes the task type, terrain, robot, version, and algorithm. This convention enables users to quickly identify task characteristics from the command-line argument.

**Diagram: Task ID Structure**
```mermaid
graph LR
    TaskID["Isaac-Velocity-Flat-Flamingo-v1-ppo"]
    
    subgraph "ID Components"
        Prefix["Isaac-<br/>(Framework Prefix)"]
        TaskType["Velocity<br/>(Task Category)"]
        Terrain["Flat<br/>(Terrain Type)"]
        Robot["Flamingo<br/>(Robot Model)"]
        Version["v1<br/>(Config Version)"]
        Algorithm["ppo<br/>(RL Algorithm)"]
        PlaySuffix["[Play]<br/>(Optional Mode)"]
    end
    
    TaskID --> Prefix
    TaskID --> TaskType
    TaskID --> Terrain
    TaskID --> Robot
    TaskID --> Version
    TaskID --> Algorithm
    TaskID --> PlaySuffix
```

**Sources:** [README.md:81-98]()

### ID Component Definitions

| Component | Valid Values | Description |
|-----------|--------------|-------------|
| Prefix | `Isaac-` | Fixed prefix identifying Isaac Lab framework |
| Task Type | `Velocity`, `TrackZ`, `TrackRP`, `TrackYK`, `TrackJUMP`, `Position` | Specifies locomotion objective |
| Terrain | `Flat`, `Rough` | Terrain complexity level |
| Robot | `Flamingo`, `FlamingoLight`, `FlamingoEdu`, `Humanoid` | Robot asset variant |
| Version | `v1`, `v3` | Configuration version number |
| Algorithm | `ppo`, `sac`, `tqc`, `srmppo` | RL algorithm identifier |
| Mode | (empty) or `Play` | Training mode (empty) vs evaluation mode (`Play`) |

### Example Task IDs

```
Training Tasks:
Isaac-Velocity-Flat-Flamingo-v1-ppo
Isaac-TrackZ-Flat-Flamingo-v1-ppo
Isaac-TrackJUMP-Flat-Flamingo-v1-ppo
Isaac-Velocity-Rough-Flamingo-v1-ppo

Play (Evaluation) Tasks:
Isaac-Velocity-Flat-Flamingo-Play-v1-ppo
Isaac-TrackZ-Flat-Flamingo-Play-v1-ppo
Isaac-Velocity-Rough-Flamingo-Play-v1-ppo
```

**Sources:** [README.md:86-97](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-181]()

## Training vs Play Task Variants

Each locomotion task has two registered variants: a training variant and a play (evaluation) variant. These variants use different environment configurations to optimize for training efficiency vs visualization quality.

**Diagram: Training and Play Configuration Relationship**
```mermaid
graph TB
    subgraph "Training Task Registration"
        TrainID["Isaac-Velocity-Flat-Flamingo-v1-ppo"]
        TrainEnvCfg["env_cfg_entry_point:<br/>FlamingoFlatEnvCfg"]
        TrainAlgoCfg["co_rl_cfg_entry_point:<br/>FlamingoFlatPPORunnerCfg_Stand_Drive"]
    end
    
    subgraph "Play Task Registration"
        PlayID["Isaac-Velocity-Flat-Flamingo-Play-v1-ppo"]
        PlayEnvCfg["env_cfg_entry_point:<br/>FlamingoFlatEnvCfg_PLAY"]
        PlayAlgoCfg["co_rl_cfg_entry_point:<br/>FlamingoFlatPPORunnerCfg_Stand_Drive"]
    end
    
    subgraph "Configuration Classes"
        BaseCfg["FlamingoFlatEnvCfg<br/>(Base Configuration)"]
        PlayCfg["FlamingoFlatEnvCfg_PLAY<br/>(Inherits from Base)"]
    end
    
    TrainID --> TrainEnvCfg
    TrainID --> TrainAlgoCfg
    PlayID --> PlayEnvCfg
    PlayID --> PlayAlgoCfg
    
    TrainEnvCfg --> BaseCfg
    PlayEnvCfg --> PlayCfg
    PlayCfg --> BaseCfg
    
    TrainAlgoCfg -.Same Config.-> PlayAlgoCfg
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:31-39](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:232-294]()

### Configuration Differences

The `_PLAY` configuration classes inherit from the base training configuration and override specific parameters:

| Parameter Category | Training Configuration | Play Configuration |
|-------------------|------------------------|-------------------|
| Episode Length | Shorter (e.g., 20s) | Longer (e.g., 20s) |
| Visualization | `debug_vis=False` | `debug_vis=True` |
| Rendering | Decimated | `sim.render_interval=decimation` |
| Domain Randomization | Full ranges | Reduced/disabled ranges |
| Observation Noise | `enable_corruption=True` | `enable_corruption=False` |
| Initial Pose | Wide random range | Near-zero range |
| Push Events | Strong disturbances | Disabled/weak disturbances |
| Mass Randomization | Wide range | Reduced range |

**Example from FlamingoFlatEnvCfg_PLAY:**

```python
# Disable observation noise for evaluation
self.observations.stack_policy.enable_corruption = False
self.observations.none_stack_policy.enable_corruption = False

# Reduce domain randomization
self.events.reset_robot_joints.params["position_range"] = (-0.0, 0.0)
self.events.push_robot.params = {
    "velocity_range": {"x": (-0.0, 0.0), "y": (-0.0, 0.0), "z": (-0.0, 0.0)},
}
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 1.0)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:233-294]()

### Usage in Scripts

Training script uses training tasks:
```bash
python scripts/co_rl/train.py --task Isaac-Velocity-Flat-Flamingo-v1-ppo --num_envs 4096 --headless
```

Play script uses play tasks:
```bash
python scripts/co_rl/play.py --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo --num_envs 64 --load_run 2025-03-16_17-09-35
```

**Sources:** [README.md:81-98]()

## Task Categories

The registration system supports multiple task categories, each with specific environment configurations and reward structures.

**Diagram: Task Category Mapping to Configurations**
```mermaid
graph TB
    subgraph "Velocity Tracking Tasks"
        VelFlat["Isaac-Velocity-Flat-Flamingo-v1-ppo"]
        VelRough["Isaac-Velocity-Rough-Flamingo-v1-ppo"]
    end
    
    subgraph "Height Tracking Tasks"
        TrackZ["Isaac-TrackZ-Flat-Flamingo-v1-ppo"]
    end
    
    subgraph "Orientation Tracking Tasks"
        TrackRP["Isaac-TrackRP-Flat-Flamingo-v1-ppo"]
        TrackYK["Isaac-TrackYK-Flat-Flamingo-v1-ppo"]
    end
    
    subgraph "Event-Based Tasks"
        TrackJump["Isaac-TrackJUMP-Flat-Flamingo-v1-ppo"]
    end
    
    subgraph "Position Reaching Tasks"
        PosRough["Isaac-Position-Rough-Flamingo-stair"]
    end
    
    subgraph "Environment Config Files"
        StandDriveCfg["flat_env.flat_env_stand_drive_cfg<br/>:FlamingoFlatEnvCfg"]
        RoughDriveCfg["rough_env.rough_env_stand_drive_cfg<br/>:FlamingoRoughEnvCfg"]
        TrackZCfg["flat_env.flat_env_track_z_cfg<br/>:FlamingoFlatEnvCfg"]
        TrackRPCfg["flat_env.flat_env_track_rp_cfg<br/>:FlamingoFlatEnvCfg"]
        TrackYKCfg["flat_env.flat_env_track_yk_cfg<br/>:FlamingoFlatEnvCfg"]
        TrackJumpCfg["flat_env.flat_env_track_jump_cfg<br/>:FlamingoFlatEnvCfg"]
        PosStairCfg["rough_env.rough_env_stair_cfg<br/>:FlamingoRoughEnvCfg"]
    end
    
    VelFlat --> StandDriveCfg
    VelRough --> RoughDriveCfg
    TrackZ --> TrackZCfg
    TrackRP --> TrackRPCfg
    TrackYK --> TrackYKCfg
    TrackJump --> TrackJumpCfg
    PosRough --> PosStairCfg
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:21-181]()

### Task-Specific Objectives

| Task Type | Configuration File | Primary Objective |
|-----------|-------------------|-------------------|
| `Velocity` | `flat_env_stand_drive_cfg.py` | Track commanded linear x/y and angular z velocities |
| `TrackZ` | `flat_env_track_z_cfg.py` | Track commanded z-height while maintaining velocity |
| `TrackRP` | `flat_env_track_rp_cfg.py` | Track commanded roll-pitch orientation |
| `TrackYK` | `flat_env_track_yk_cfg.py` | Track yaw orientation with velocity commands |
| `TrackJUMP` | `flat_env_track_jump_cfg.py` | Execute jumping maneuvers on event triggers |
| `Position` | `rough_env_stair_cfg.py` | Navigate to goal positions on rough terrain/stairs |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:1-294]()

## CO-RL Integration

The environment registration system integrates with the CO-RL (Constrained Optimization Reinforcement Learning) framework through the `co_rl_cfg_entry_point` parameter. This integration enables:

### SRMPPO Algorithm Support

SRMPPO (Structured Risk Minimization PPO) configurations include additional parameters for risk-aware learning:

```mermaid
graph TB
    subgraph "SRMPPO Configuration"
        BaseSRM["FlamingoSRMPPORunnerCfg"]
        SRMAlg["CoRlSrmPpoAlgorithmCfg"]
        SRMNet["srm_net: gru"]
        SRMParams["srm_input_dim: 34<br/>srm_hidden_dim: 256<br/>srm_output_dim: 5"]
        ACaPS["use_acaps: True<br/>acaps_lambda_t_coef: 1.0e-1<br/>acaps_lambda_s_coef: 1.0e-2"]
    end
    
    subgraph "YK Task Integration"
        TrackYKSRM["Isaac-TrackYK-Flat-Flamingo-v1-srmppo"]
        YKCfg["FlamingoFlatSRMPPORunnerCfg_Track_YK"]
    end
    
    BaseSRM --> SRMAlg
    SRMAlg --> SRMNet
    SRMAlg --> SRMParams
    SRMAlg --> ACaPS
    
    TrackYKSRM --> YKCfg
    YKCfg --> BaseSRM
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/agents/co_rl_cfg.py:112-160]()

### ManagerBasedRLEnv Entry Point

All environments use the `isaaclab.envs:ManagerBasedRLEnv` entry point, which provides:

- Integration with Isaac Lab's manager-based environment system
- Support for MDP component managers (observations, rewards, commands, etc.)
- Compatibility with multiple RL algorithms through the CO-RL wrapper

The registration system uses `disable_env_checker=True` to bypass Gymnasium's default environment validation, as Isaac Lab environments handle validation internally.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/__init__.py:23-24]()

---

# Page: Locomotion Tasks

# Locomotion Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



This page provides an overview of the locomotion tasks available in the lab.flamingo extension. Tasks are organized into three main categories: velocity tracking, position reaching, and specialized behaviors. Each task defines a specific learning objective with corresponding reward structures, observation spaces, and terrain configurations. For information about the robot assets used in these tasks, see [Robot Assets](#2). For details about training and execution workflows, see [Training and Execution](#5).

## Task Categories Overview

The locomotion tasks are organized by their primary objective and terrain type.

**Task Hierarchy**
```mermaid
graph TD
    Root["Locomotion Tasks"]
    
    Root --> VelTasks["Velocity Tracking Tasks"]
    Root --> PosTasks["Position Reaching Tasks"]
    
    VelTasks --> VelFlat["Flat Terrain"]
    VelTasks --> VelRough["Rough Terrain"]
    
    VelFlat --> StandDriveFlat["stand_drive<br/>FlamingoFlatEnvCfg"]
    VelFlat --> TrackJump["track_jump<br/>Event-based rewards"]
    VelFlat --> TrackZ["track_z<br/>Height tracking"]
    VelFlat --> TrackRP["track_rp<br/>Roll-pitch tracking"]
    VelFlat --> TrackYK["track_yk<br/>Yaw tracking"]
    
    VelRough --> StandDriveRough["stand_drive<br/>FlamingoRoughEnvCfg"]
    
    PosTasks --> PosRough["Rough Terrain"]
    PosRough --> StairClimb["stair<br/>FlamingoRoughEnvCfg"]
    
    VelFlat --> BaseVelFlat["LocomotionVelocityFlatEnvCfg"]
    VelRough --> BaseVelRough["LocomotionVelocityRoughEnvCfg"]
    PosRough --> BasePosRough["LocomotionPositionRoughEnvCfg"]
```

**Task Categories:**

| Category | Primary Objective | Terrain Types | Command Type |
|----------|------------------|---------------|--------------|
| Velocity Tracking | Track commanded velocities (linear xy, angular z) | Flat, Rough | `UniformVelocityCommand` |
| Position Reaching | Navigate to goal positions | Rough, Stairs | `TerrainBasedPose2dCommand` |
| Specialized Behaviors | Event-based skills (jumping, orientation control) | Flat | `EventCommand`, `UniformPositionCommand` |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:129](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:204](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:146](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:161]()

## Environment Configuration System

Each locomotion task is built using a hierarchical configuration system that defines the robot, scene, observations, actions, rewards, and termination conditions.

**Configuration Hierarchy**
```mermaid
graph TD
    subgraph "Task Configuration Classes"
        FlatCfg["FlamingoFlatEnvCfg"]
        RoughCfg["FlamingoRoughEnvCfg"]
    end
    
    subgraph "Component Configurations"
        RewardsCfg["FlamingoRewardsCfg"]
        CurrCfg["FlamingoCurriculumCfg"]
        RobotCfg["FLAMINGO_CFG"]
    end
    
    subgraph "MDP Components"
        ObsCfg["observations"]
        ActCfg["actions"]
        CmdCfg["commands.base_velocity"]
        TermCfg["terminations"]
        EventsCfg["events"]
    end
    
    subgraph "Scene Setup"
        SceneCfg["scene.robot"]
        PhysCfg["sim.physx"]
        TerrainCfg["scene.terrain"]
    end
    
    FlatCfg --> RewardsCfg
    FlatCfg --> CurrCfg
    RoughCfg --> RewardsCfg
    RoughCfg --> CurrCfg
    
    FlatCfg --> ObsCfg
    FlatCfg --> ActCfg
    FlatCfg --> CmdCfg
    FlatCfg --> TermCfg
    FlatCfg --> EventsCfg
    
    FlatCfg --> SceneCfg
    RoughCfg --> SceneCfg
    SceneCfg --> RobotCfg
    
    style RewardsCfg fill:#fff3e0
    style EventsCfg fill:#e8f5e8
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:129-141](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:114-124]()

## Velocity Tracking Tasks

### Stand and Drive

The fundamental locomotion tasks that teach the robot to maintain upright posture and track velocity commands.

**Configuration Comparison**

| Aspect | Flat Environment | Rough Environment |
|--------|------------------|-------------------|
| Class | `FlamingoFlatEnvCfg` | `FlamingoRoughEnvCfg` |
| Base Class | `LocomotionVelocityFlatEnvCfg` | `LocomotionVelocityRoughEnvCfg` |
| Target Height | 0.4535m (fixed) | 0.40288m (adaptive) |
| Height Sensor | None | `height_scanner` (GridPattern) |
| Command Range (lin_vel_x) | (-1.5, 1.5) m/s | (-0.75, 0.75) m/s |
| Command Range (lin_vel_y) | (0.0, 0.0) m/s | (-0.75, 0.75) m/s |
| Command Range (ang_vel_z) | (-2.5, 2.5) rad/s | (-2.0, 2.0) rad/s |
| Terrain Type | `plane` | `generator` (procedural) |
| Termination Bodies | base, hip, shoulder, leg | base, hip, shoulder |

**Key Reward Terms:**

```mermaid
graph LR
    Tracking["Tracking Rewards"]
    Stability["Stability Rewards"]
    Efficiency["Efficiency Rewards"]
    
    Tracking --> TrackLinVel["track_lin_vel_xy_exp<br/>weight: 2.0 / 4.0"]
    Tracking --> TrackAngVel["track_ang_vel_z_exp<br/>weight: 1.0 / 2.0"]
    
    Stability --> BaseHeight["base_height_adaptive_l2<br/>weight: -25.0 / -50.0"]
    Stability --> FlatOrient["flat_orientation_l2<br/>weight: -5.0"]
    Stability --> JointDev["joint_deviation_hip<br/>weight: -1.0 / -0.1"]
    
    Efficiency --> DofTorques["dof_torques_l2<br/>weight: -5.0e-5 / -5.0e-6"]
    Efficiency --> ActionRate["action_rate_l2<br/>weight: -0.01"]
    Efficiency --> DofAcc["dof_acc_l2<br/>weight: -2.5e-7"]
```

**Flat-Specific Features:**
- No height scanning sensors required
- Simplified observation space (no terrain information)
- Higher velocity command ranges for faster locomotion
- Stricter termination conditions (more body parts checked)

**Rough-Specific Features:**
- `feet_air_time_positive_biped` reward (weight: 2.5) for bipedal gait [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:53-61]()
- `same_foot_x_position` penalty (weight: -50.0) to discourage asymmetric stance [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:130-134]()
- Separate torque penalties for joints vs. wheels [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:195-198]()
- Adaptive base height with terrain sensing [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:186-194]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:112-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:38-201]()

### Track Jump

Event-based task where the robot learns to jump in response to temporal commands.

**Event Command Structure:**
- Command class: `EventCommandCfg` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:23-29]()
- Resampling time: (3.0, 5.0) seconds
- Standing ratio: 10% of environments
- Event duration: 1.2 seconds
- Debug visualization enabled

**Jump-Specific Rewards:**

```mermaid
graph TD
    EventRewards["Event-Based Rewards"]
    
    EventRewards --> LinVelZ["lin_vel_z_event<br/>weight: 2.5<br/>mdp_jump.lin_vel_z_event"]
    EventRewards --> PushGround["push_ground_event<br/>weight: 0.05<br/>mdp_jump.reward_push_ground_event"]
    EventRewards --> WheelZero["wheel_action_zero_event<br/>weight: -0.01<br/>mdp_jump.wheel_action_zero_event"]
    
    LinVelZ --> EventTime["Monitors event_time_range<br/>(0.3, 0.8)"]
    LinVelZ --> UpVel["max_up_vel: 4.0<br/>up_vel_coef: 20.0"]
    
    PushGround --> ContactCheck["Checks wheel_link contact<br/>during event window"]
```

The `lin_vel_z_event` reward encourages upward velocity during the event window using a temperature-scaled reward:
- Event time range: (0.3, 0.8) seconds into the event [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:54-64]()
- Maximum upward velocity target: 4.0 m/s
- Temperature parameter: 2.0 for reward shaping

The `push_ground_event` reward encourages ground contact force during takeoff:
- Monitors `.*_wheel_link` contact forces [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:66-75]()
- Applied during event time range (0.3, 0.8)

**Adapted Base Rewards:**
- `base_height_adaptive_l2_event`: Adaptive height target that considers event state [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:130-138]()
- Higher penalties for orientation deviation (weight: -30.0 vs -5.0) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:128]()
- Increased torque penalties (weight: -5.0e-6 vs -5.0e-5) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:140]()

**Curriculum Learning:**
The task includes velocity range curriculum to progressively increase difficulty:
- Initial range: defined by base config
- Target range: `lin_vel_x: (-1.5, 1.5)`, `ang_vel_z: (-5.0, 5.0)` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:34-41]()
- Steps: 50,000 iterations

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-143]()

### Height and Orientation Tracking

**Track Z Position (track_z):**

Task where the robot tracks commanded height while maintaining velocity tracking.

- Base class: `LocomotionVelocityFlatEnvCfg` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:117]()
- Height command range: `pos_z: (0.19972, 0.36288)` meters [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:192]()

**Height Tracking Rewards:**
- `track_base_height`: Coarse tracking with `temperature: 8.0`, weight: 2.5 [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:94-101]()
- `track_base_height_fine_grained`: Fine tracking with `temperature: 32.0`, weight: 1.25 [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:102-109]()
- Uses exponential kernel: `torch.exp(-temperature * pos_z_error)` via `mdp.track_pos_z_exp`

The dual reward structure enables both coarse and fine-grained height control, with the coarse reward providing broader attraction and fine-grained reward for precision.

**Reduced Tracking Weights:**
Compared to stand_drive, velocity tracking rewards are reduced to balance with height tracking:
- `track_lin_vel_xy_exp`: weight 1.0 (vs 2.0 in stand_drive) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:36-38]()
- `track_ang_vel_z_exp`: weight 0.75 (vs 1.0 in stand_drive) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:39-41]()

**Track Roll-Pitch (track_rp):**

While not present in the provided files, this task variant is referenced in the task hierarchy. It would extend velocity tracking with roll and pitch orientation commands using `UniformPositionCommand` for the `roll_pitch` command group, with rewards based on `mdp.track_base_roll_pitch_exp`.

**Track Yaw-Kappa (track_yk):**

Similarly referenced but not detailed in provided files. This would focus on yaw orientation control in addition to velocity tracking.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-113]()

## Position Reaching Tasks

### Stair Climbing

Goal-oriented navigation task on stair terrains where the robot must reach target positions.

**Task Configuration:**

```mermaid
graph TD
    PosTask["FlamingoRoughEnvCfg<br/>Position Stair Task"]
    
    PosTask --> BaseConfig["LocomotionPositionRoughEnvCfg"]
    PosTask --> Terrain["ROUGH_TERRAINS_CFG<br/>Pyramid Stairs"]
    PosTask --> Command["TerrainBasedPose2dCommand"]
    PosTask --> Rewards["Position Tracking Rewards"]
    
    Terrain --> StairParams["HfPyramidStairsTerrainCfg<br/>inverted: True<br/>step_height: 0.01-0.18<br/>step_width: 0.4"]
    
    Command --> GoalGen["Goal generation on terrain<br/>resampling: 10-20s"]
    Command --> FlatPatch["FlatPatchSampling<br/>root_spawn + target"]
    
    Rewards --> TrackPos["track_pos_xy_exp<br/>weight: 3.0 + 1.5"]
    Rewards --> FaceTarget["face_target_alignment<br/>weight: 0.5"]
    Rewards --> SmoothAng["reward_smoothing_ang_vel_z_exp<br/>weight: 1.5"]
```

**Terrain Configuration:**
The stair terrain uses inverted pyramid stairs for difficulty progression:
- Terrain size: (10.0, 10.0) meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:16]()
- Step height range: (0.01, 0.18) meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:30]()
- Step width: 0.4 meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:31]()
- Platform width: 2.5 meters between stairs [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:32]()
- Flat patches for spawn and target locations [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:34-51]()

**Position Tracking Rewards:**

| Reward Term | Function | Weight | Purpose |
|-------------|----------|--------|---------|
| `position_tracking` | `mdp.track_pos_xy_exp` | 3.0 | Coarse position tracking (temp: 4.0) |
| `position_tracking_fine_grained` | `mdp.track_pos_xy_exp` | 1.5 | Fine position tracking (temp: 2.0) |
| `reward_align_target` | `mdp.face_target_alignment` | 0.5 | Face towards goal |
| `reward_smoothing_ang_vel_z_exp` | `mdp.reward_smoothing_ang_vel_z_exp` | 1.5 | Smooth yaw rotation |

The position tracking uses exponential kernel with distance-based reward: `torch.exp(-temperature * distance)` where distance is computed in the body frame [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-36]().

**Navigation Strategy:**
The task encourages efficient navigation through:
- `face_target_alignment`: Uses `torch.atan2` to compute desired heading and rewards alignment with `torch.cos(heading_error)` [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:124-140]()
- `reward_smoothing_ang_vel_z_exp`: Penalizes excessive rotation by comparing actual vs. desired angular velocity based on heading error [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:48-72]()

**Observation Space for Position Tasks:**

Position tasks use a different observation structure than velocity tasks:
- **StackPolicy**: `joint_pos`, `joint_vel`, `base_ang_vel`, `projected_gravity`, `actions`, `base_lin_vel_xyz` (6+8+3+3+2+3=25 dims) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:199-224]()
- **NoneStackPolicy**: `pose_commands` (4D: xy position + heading), `height_scan` [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:227-241]()
- **Critic groups**: Add privileged information like `contact_forces`, `feet_air_time` [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:173-196]()

**Command Generation:**
The `TerrainBasedPose2dCommand` generates goals on flat patches of the terrain:
- Command type: `pose_command` with 4D output (x, y, z, heading) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:105-111]()
- Resampling time: (10.0, 20.0) seconds [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:208]()
- Simple heading mode enabled [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:107]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158](), [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:13-54](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-46]()

## Common Reward Components

All locomotion tasks share a set of common reward components with task-specific variations.

**Reward Architecture**

```mermaid
graph TD
    RewardSystem["Task Reward System"]
    
    RewardSystem --> TaskSpecific["Task-Specific Rewards"]
    RewardSystem --> Stability["Stability Rewards"]
    RewardSystem --> Efficiency["Efficiency Rewards"]
    RewardSystem --> Safety["Safety Penalties"]
    
    TaskSpecific --> VelTrack["Velocity Tracking<br/>track_lin_vel_xy_exp<br/>track_ang_vel_z_exp"]
    TaskSpecific --> PosTrack["Position Tracking<br/>track_pos_xy_exp"]
    TaskSpecific --> EventBased["Event-Based<br/>lin_vel_z_event<br/>push_ground_event"]
    
    Stability --> Orient["flat_orientation_l2<br/>flat_euler_angle_l2"]
    Stability --> Height["base_height_adaptive_l2<br/>track_pos_z_exp"]
    Stability --> VelPenalties["lin_vel_z_l2<br/>ang_vel_xy_l2"]
    
    Efficiency --> Torques["joint_torques_l2<br/>wheel_torques_l2"]
    Efficiency --> Actions["action_rate_l2<br/>dof_acc_l2"]
    
    Safety --> Contacts["undesired_contacts<br/>base_contact termination"]
    Safety --> Limits["joint_pos_limits<br/>applied_torque_limits"]
```

**Core Reward Functions:**

| Function Name | Purpose | Typical Weight | Parameters |
|---------------|---------|----------------|------------|
| `track_lin_vel_xy_link_exp` | Exponential velocity tracking | 1.0 - 4.0 | `std` (0.5), `command_name` |
| `track_ang_vel_z_link_exp` | Exponential angular tracking | 0.5 - 2.0 | `std` (0.5), `command_name` |
| `track_pos_xy_exp` | Exponential position tracking | 3.0 | `temperature`, `scaler` |
| `base_height_adaptive_l2` | Height maintenance | -25.0 to -50.0 | `target_height`, `sensor_cfg` |
| `flat_orientation_l2` | Upright orientation penalty | -5.0 | Projects gravity vector |
| `joint_torques_l2` | Torque regularization | -5.0e-5 to -5.0e-8 | `asset_cfg` for joint selection |
| `action_rate_l2` | Action smoothness | -0.01 | Penalizes action changes |
| `undesired_contacts` | Body contact penalty | -0.5 to -1.0 | `sensor_cfg`, `threshold` |

**Reward Scaling by Task Type:**

The same reward function may use different weights depending on task requirements:
- Stand-drive (flat): Higher velocity tracking weights (2.0/1.0) for aggressive tracking
- Stand-drive (rough): Balanced weights (4.0/2.0) with additional gait rewards
- Track-jump: Moderate velocity weights (2.0/1.0) with event-based rewards dominant
- Track-z: Reduced velocity weights (1.0/0.75) to prioritize height tracking
- Position-reaching: Position tracking dominant (3.0+1.5) with navigation rewards

**Adaptive Reward Functions:**

Some rewards adapt based on context:
- `base_height_adaptive_l2`: Can use terrain height sensors to adjust target [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:186-194]()
- `base_height_adaptive_l2_event`: Modifies target height during event phases [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:130-138]()
- `feet_air_time_positive_biped`: Rewards alternating single stance for bipedal gait [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:53-61]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:34-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:38-201](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158]()

## Task-Specific Observation Configurations

Different tasks configure their observation spaces by selectively enabling/disabling observation terms.

**Velocity Task Observations:**

For flat stand-drive, many observations are disabled to simplify the policy:
```
none_stack_policy disabled:
  - height_scan (no terrain)
  - base_lin_vel (estimate from actions)
  - base_pos_z (constant terrain)
  - current_reward
  - is_contact
  - lift_mask (no obstacles)
  - roll_pitch_commands
  - event_commands
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:163-178]()

For rough stand-drive, height scanning is enabled:
```
none_stack_policy disabled:
  - base_lin_vel (estimate)
  - base_pos_z (use height_scan instead)
  - current_reward
  - is_contact
  - lift_mask
  - roll_pitch_commands
  - event_commands
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:228-242]()

For track-jump, event commands are enabled:
```
none_stack_policy enabled:
  - velocity_commands
  - event_commands (FlamingocommandsCfg)
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

**Position Task Observations:**

Position tasks have a different structure focused on goal reaching:
```
StackPolicy: joint_pos, joint_vel, base_ang_vel, 
             projected_gravity, actions, base_lin_vel_xyz

NoneStackPolicy: pose_commands, height_scan

StackCritic: Same as StackPolicy

NoneStackCritic: pose_commands, height_scan, 
                 contact_forces, feet_air_time
```
[lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:144-248]()

**Command Range Comparison:**

| Task Type | lin_vel_x | lin_vel_y | ang_vel_z | pos_z / goal |
|-----------|-----------|-----------|-----------|--------------|
| Stand-drive (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) |
| Stand-drive (rough) | (-0.75, 0.75) | (-0.75, 0.75) | (-2.0, 2.0) | (0.0, 0.0) |
| Track-jump (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) |
| Track-z (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.20, 0.36) |
| Stair (position) | N/A | N/A | N/A | (pose-based) |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:163-178](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:228-242](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:144-248]()

## Domain Randomization Across Tasks

All tasks share a common event system for domain randomization with task-specific parameter variations.

**Startup Events (Applied Once Per Environment):**

```mermaid
graph LR
    Startup["Startup Events"]
    
    Startup --> PhysMat["physics_material<br/>mdp.randomize_rigid_body_material"]
    Startup --> ActGains["randomize_actuator_gains<br/>mdp.randomize_actuator_gains"]
    Startup --> COM["randomize_com_positions<br/>mdp.randomize_com_positions"]
    Startup --> Mass["add_base_mass<br/>mdp.randomize_rigid_body_mass"]
    
    PhysMat --> Friction["static: (0.3-1.0)<br/>dynamic: (0.3-0.8)"]
    ActGains --> StiffDamp["stiffness: (0.7-1.3)<br/>damping: (0.7-1.3)"]
    COM --> COMOffset["base_link COM<br/>(-0.05, -0.02)"]
    Mass --> MassRange["(-0.75, 3.0) kg"]
```

**Reset Events (Applied Per Episode):**

| Event | Function | Purpose | Parameter Range |
|-------|----------|---------|-----------------|
| `reset_base` | `mdp.reset_root_state_uniform` | Initial pose/velocity | pose: ±0.5m, yaw: ±π; vel: varies by task |
| `reset_robot_joints` | `mdp.reset_joints_by_offset` | Joint initialization | position: (-0.1, 0.1) rad |

**Interval Events (Applied Periodically During Episode):**

| Task Type | Push Interval | Push Velocity Range | Purpose |
|-----------|---------------|---------------------|---------|
| Flat stand-drive | (13.0, 15.0) s | x,y,z: (-1.0, 1.0) m/s | Disturbance robustness |
| Rough stand-drive | (10.0, 15.0) s | x,y,z: (-1.0, 1.0) m/s | Terrain disturbances |
| Track-jump | (13.0, 15.0) s | x,y: (-1.5, 1.5), z: (-1.0, 0.5) m/s | Jump robustness |
| Position-stair | (10.0, 15.0) s | x,y,z: (1.0, 2.0) m/s | Navigation robustness |

**Task-Specific Variations:**

Stand-drive (flat):
- Mass range: (-0.75, 3.0) kg [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:189]()
- Base reset velocity: roll/pitch: (-0.25, 0.25) rad/s [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:202-203]()

Track-jump:
- Mass range: (-0.75, 1.5) kg (reduced for jumping) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:196]()
- Asymmetric push: stronger downward (z: -1.0 to 0.5) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:192]()

Position-stair:
- Higher push forces: x,y,z: (1.0, 2.0) m/s [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:186]()
- COM offset for navigation: (-0.05, -0.02) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:308]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-205](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:251-365]()

## Play Configuration Variants

Each task includes a `_PLAY` variant optimized for evaluation and visualization:

**Play Configuration Differences:**
- Extended episode length: `20.0` seconds [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:208]()
- Disabled observation corruption: `enable_corruption = False` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:216-217]()
- Reduced randomization: Smaller position ranges and disabled push events
- Visualization enabled: `debug_vis = True` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:210]()

For rough terrain play configurations, additional optimizations include:
- Reduced scene size: `num_envs = 100`, `env_spacing = 2.5` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:189-190]()
- Simplified terrain: `num_rows = 5`, `num_cols = 5` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:195-196]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:203-262](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:183-248]()

---

# Page: Velocity Tracking Tasks

# Velocity Tracking Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



This page documents the velocity tracking task family in the lab.flamingo extension. Velocity tracking tasks train the robot to follow commanded linear (x, y) and angular (z) velocities while maintaining stability and efficient locomotion. These tasks form the foundation for basic locomotion behaviors on both flat and rough terrain.

For position-based goal reaching tasks, see [Position Reaching Tasks](#4.2). For humanoid-specific locomotion, see [Humanoid Locomotion Tasks](#4.3). For details on the reward system architecture, see [Reward System](#3.3).

## Overview

Velocity tracking tasks are defined by the `LocomotionVelocityFlatEnvCfg` and `LocomotionVelocityRoughEnvCfg` base classes, which configure environments where the robot receives velocity commands through the `base_velocity` command term and is rewarded for tracking them accurately. The task family includes several specialized variants that extend basic velocity tracking with additional objectives.

```mermaid
graph TB
    subgraph "Base Configuration Classes"
        LocVelFlat["LocomotionVelocityFlatEnvCfg<br/>velocity_env_cfg.py<br/>Flat terrain base"]
        LocVelRough["LocomotionVelocityRoughEnvCfg<br/>velocity_env_cfg.py<br/>Rough terrain base"]
    end
    
    subgraph "Flamingo Flat Tasks"
        StandDriveFlat["FlamingoFlatEnvCfg<br/>stand_drive/flat_env_stand_drive_cfg.py<br/>Basic velocity tracking"]
        TrackJump["FlamingoFlatEnvCfg<br/>track_jump/flat_env_track_jump_cfg.py<br/>+ Event-based jumping"]
        TrackZ["FlamingoFlatEnvCfg<br/>track_z/flat_env_track_z_cfg.py<br/>+ Height tracking"]
        TrackRP["FlamingoFlatEnvCfg<br/>track_rp/flat_env_track_rp_cfg.py<br/>+ Roll-pitch tracking"]
        TrackYK["FlamingoFlatEnvCfg<br/>track_yk/flat_env_track_yk_cfg.py<br/>+ Yaw tracking"]
    end
    
    subgraph "Flamingo Rough Tasks"
        StandDriveRough["FlamingoRoughEnvCfg<br/>stand_drive/rough_env_stand_drive_cfg.py<br/>Velocity tracking + terrain"]
    end
    
    LocVelFlat --> StandDriveFlat
    LocVelFlat --> TrackJump
    LocVelFlat --> TrackZ
    LocVelFlat --> TrackRP
    LocVelFlat --> TrackYK
    
    LocVelRough --> StandDriveRough
    
    style LocVelFlat fill:#f9f9f9
    style LocVelRough fill:#f9f9f9
```

**Task Registration**: Velocity tasks are registered with gym using names like `Isaac-Velocity-Flat-Flamingo-v1` and `Isaac-Velocity-Rough-Flamingo-v1`, where the middle segment (`Flat`/`Rough`) indicates terrain type.

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:1-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:1-353](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:1-294](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:1-264]()

## Command Structure

All velocity tracking tasks use the `base_velocity` command term, which generates random target velocities that the robot must track. The command system periodically resamples new targets, creating a continuous stream of locomotion objectives.

```mermaid
graph LR
    subgraph "UniformVelocityCommand"
        CmdGen["Command Generator<br/>base_velocity term"]
        Ranges["Command Ranges<br/>lin_vel_x lin_vel_y<br/>ang_vel_z pos_z"]
        Resample["Resampling<br/>resampling_time_range<br/>rel_standing_envs"]
    end
    
    subgraph "Extended Commands"
        EventCmd["EventCommandCfg<br/>event term<br/>Jump trigger"]
        RPCmd["UniformPositionCommand<br/>roll_pitch term<br/>Orientation targets"]
    end
    
    subgraph "Observation Groups"
        PolicyObs["none_stack_policy<br/>velocity_commands<br/>Noisy current commands"]
        CriticObs["none_stack_critic<br/>velocity_commands<br/>Clean current commands"]
    end
    
    CmdGen --> Ranges
    CmdGen --> Resample
    Ranges --> PolicyObs
    Ranges --> CriticObs
    
    EventCmd -.-> PolicyObs
    RPCmd -.-> PolicyObs
    
    style CmdGen fill:#f9f9f9
    style EventCmd fill:#f9f9f9
    style RPCmd fill:#f9f9f9
```

### Base Velocity Command Configuration

The `base_velocity` command parameters vary by task variant:

| Task Variant | lin_vel_x (m/s) | lin_vel_y (m/s) | ang_vel_z (rad/s) | pos_z (m) | Resampling (s) |
|--------------|-----------------|-----------------|-------------------|-----------|----------------|
| Stand-Drive Flat | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) | Default |
| Stand-Drive Rough | (-0.75, 0.75) | (-0.75, 0.75) | (-2.0, 2.0) | (0.0, 0.0) | Default |
| Track Jump | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) | (9.0, 13.0) |
| Track Z | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.19972, 0.36288) | (3.0, 8.0) |

**Standing Environments**: The `rel_standing_envs` parameter determines what fraction of environments receive zero velocity commands, encouraging the robot to learn both standing and moving behaviors. Typical values range from 0.1 to 0.5.

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:271-276](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:214-221](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:186-192]()

## Task Variants

### Stand and Drive

The fundamental velocity tracking task where the robot learns to track commanded linear and angular velocities while maintaining balance. Available on both flat and rough terrain.

**Flat Terrain Configuration** ([flat_env_stand_drive_cfg.py:129-221]()):
- Terrain: Plane (`terrain_type: "plane"`)
- No height scanners or mask sensors
- Simplified observation space without exteroceptive sensors
- Focus on proprioceptive control and command following

**Rough Terrain Configuration** ([rough_env_stand_drive_cfg.py:204-284]()):
- Terrain: Procedural rough terrain with curriculum
- Height scanner enabled (0.8×0.8m coverage)
- Y-axis velocity commands enabled for lateral movement
- Additional terrain-specific rewards

```mermaid
graph TB
    subgraph "Stand-Drive Flat"
        FlatObs["Observations<br/>- joint_pos joint_vel<br/>- base_ang_vel<br/>- projected_gravity<br/>- velocity_commands<br/>NO height_scan"]
        FlatRew["Key Rewards<br/>track_lin_vel_xy_exp: 2.0<br/>track_ang_vel_z_exp: 1.0<br/>flat_orientation_l2: -5.0<br/>base_height: -25.0"]
    end
    
    subgraph "Stand-Drive Rough"
        RoughObs["Observations<br/>+ height_scan<br/>+ base_lin_vel<br/>+ is_contact<br/>All from Flat"]
        RoughRew["Key Rewards<br/>track_lin_vel_xy_exp: 4.0<br/>track_ang_vel_z_exp: 2.0<br/>feet_air_time_positive: 2.5<br/>same_foot_x_position: -50.0<br/>base_range_height: -50.0"]
    end
    
    FlatObs --> FlatRew
    RoughObs --> RoughRew
```

**Reward Weights Comparison**:
- Velocity tracking rewards are doubled on rough terrain (4.0 vs 2.0, 2.0 vs 1.0) to emphasize command following despite terrain disturbances
- Rough terrain adds gait-specific rewards (`feet_air_time_positive_biped`, `same_foot_x_position`) to encourage proper stepping behavior
- Height tracking is more heavily weighted on rough terrain (-50.0 vs -25.0) due to terrain elevation changes

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:34-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:38-201]()

### Track Jump

An event-based task that extends stand-drive with jumping behavior triggered by the `event` command term. The robot learns to execute jumps at specific times while maintaining velocity tracking during non-jump phases.

```mermaid
graph TB
    subgraph "Event Command System"
        EventCmd["EventCommandCfg<br/>resampling_time_range: 3.0-5.0s<br/>rel_standing_envs: 0.1<br/>event_during_time: 1.2s"]
        
        Flag["Event State<br/>flag: Boolean<br/>duration: float<br/>time_elapsed: float"]
    end
    
    subgraph "Jump Phases"
        PreJump["Pre-Jump<br/>time_elapsed < 0.3s<br/>Preparation phase"]
        Jump["Jump Execution<br/>0.3s < time_elapsed < 0.8s<br/>Active jumping"]
        PostJump["Post-Jump<br/>time_elapsed > 0.8s<br/>Landing/recovery"]
    end
    
    subgraph "Event-Based Rewards"
        LinVelZ["lin_vel_z_event<br/>weight: 2.5<br/>Upward velocity during jump"]
        PushGround["push_ground_event<br/>weight: 0.05<br/>Wheel contact force during jump"]
        WheelZero["wheel_action_zero_event<br/>weight: -0.01<br/>Penalize wheel actions during jump"]
        BaseHeight["base_height_adaptive_l2_event<br/>weight: -40.0<br/>Adaptive height target"]
    end
    
    EventCmd --> Flag
    Flag --> PreJump
    Flag --> Jump
    Flag --> PostJump
    
    Jump --> LinVelZ
    Jump --> PushGround
    Jump --> WheelZero
    EventCmd --> BaseHeight
```

**Event-Based Reward Functions**:

1. **`lin_vel_z_event`** ([flat_env_track_jump_cfg.py:54-64]()):
   - Rewards upward base velocity during the jump window (0.3-0.8s)
   - Uses exponential kernel with temperature parameter
   - `max_up_vel`: 4.0 m/s, `up_vel_coef`: 20.0

2. **`push_ground_event`** ([flat_env_track_jump_cfg.py:66-75]()):
   - Rewards wheel contact forces during jump execution
   - Encourages the robot to push off the ground
   - Applied to `.*_wheel_link` bodies

3. **`wheel_action_zero_event`** ([flat_env_track_jump_cfg.py:77]()):
   - Small penalty to discourage wheel rotation during jump
   - Forces jumping through leg extension rather than wheel spin

4. **`base_height_adaptive_l2_event`** ([flat_env_track_jump_cfg.py:130-138]()):
   - Adapts target height based on event state
   - Higher target during jump, lower during standing

**Command Configuration**: The jump task uses longer resampling intervals (9.0-13.0s) for the base velocity command to provide stability between jump events ([flat_env_track_jump_cfg.py:215]()).

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:45-143]()

### Track Z (Height Tracking)

Extends velocity tracking with continuous height (z-position) tracking. The `pos_z` field in the velocity command is sampled from a range, and the robot receives rewards for matching both velocity and height targets.

**Height Command Range**: The `pos_z` range (0.19972, 0.36288) meters represents approximately 55-100% of the robot's nominal standing height ([flat_env_track_z_cfg.py:192]()).

**Dual-Temperature Height Rewards**:
```python
# Coarse-grained tracking (wider acceptance)
track_base_height = RewTerm(
    func=mdp.track_pos_z_exp,
    weight=2.5,
    params={"temperature": 8.0, ...}
)

# Fine-grained tracking (tighter tolerance)
track_base_height_fine_grained = RewTerm(
    func=mdp.track_pos_z_exp,
    weight=1.25,
    params={"temperature": 32.0, ...}
)
```

The dual-temperature approach provides both a broad reward signal for initial learning and a sharp signal for precise tracking ([flat_env_track_z_cfg.py:94-109]()).

**Reduced Velocity Reward Weights**: The velocity tracking rewards are scaled down (1.0 and 0.75 vs. 2.0 and 1.0) to balance with height tracking objectives ([flat_env_track_z_cfg.py:36-41]()).

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-113]()

### Track RP and Track YK (Orientation Tracking)

These variants add orientation tracking objectives through additional command terms:

- **Track RP**: Adds `roll_pitch` command (UniformPositionCommand) for tracking commanded roll and pitch angles
- **Track YK**: Adds orientation tracking around the yaw axis

These tasks are not included in the provided file samples but follow similar patterns to track_z, extending the base velocity task with additional command terms and corresponding tracking rewards.

## Velocity Tracking Reward Structure

All velocity tracking tasks share a common core reward structure with task-specific additions. The rewards are organized into functional categories.

```mermaid
graph TB
    subgraph "Tracking Rewards positive"
        TrackLinXY["track_lin_vel_xy_exp<br/>mdp.track_lin_vel_xy_link_exp<br/>Exponential kernel<br/>std=sqrt(0.25)"]
        TrackAngZ["track_ang_vel_z_exp<br/>mdp.track_ang_vel_z_link_exp<br/>Exponential kernel<br/>std=sqrt(0.25)"]
    end
    
    subgraph "Posture Penalties negative"
        FlatOrient["flat_orientation_l2<br/>mdp.flat_orientation_l2<br/>Maintain upright posture"]
        BaseHeight["base_height_adaptive_l2<br/>mdp.base_height_adaptive_l2<br/>Target height maintenance"]
        JointDev["joint_deviation_hip<br/>mdp.joint_deviation_zero_l1<br/>Hip joint centering"]
    end
    
    subgraph "Efficiency Penalties negative"
        DofTorques["dof_torques_l2<br/>mdp.joint_torques_l2<br/>Minimize control effort"]
        DofAcc["dof_acc_l2<br/>mdp.joint_acc_l2<br/>Smooth joint motion"]
        ActionRate["action_rate_l2<br/>mdp.action_rate_l2<br/>Smooth action changes"]
    end
    
    subgraph "Safety Constraints negative"
        JointLimits["dof_pos_limits_*<br/>mdp.joint_pos_limits<br/>Joint range constraints"]
        UndesiredContact["undesired_contacts<br/>mdp.undesired_contacts<br/>Penalize body contact"]
        TorqueLimits["joint_applied_torque_limits<br/>mdp.applied_torque_limits<br/>Actuator limits"]
        Termination["termination_penalty<br/>mdp.is_terminated<br/>Large penalty on failure"]
    end
```

### Core Tracking Rewards

**Exponential Kernel Tracking**: Both linear and angular velocity tracking use exponential kernels of the form:

```
reward = exp(-||v_actual - v_commanded||^2 / (2 * std^2))
```

The standard deviation (`std = sqrt(0.25) = 0.5`) determines the tolerance band. This creates a smooth, differentiable reward that is:
- 1.0 when perfectly tracking the command
- 0.606 when error equals 0.5 m/s or rad/s
- Near 0 when error exceeds 1.0 m/s or rad/s

**Weight Scaling**: Weights vary by task and terrain:
- Flat stand-drive: `track_lin_vel_xy_exp: 2.0`, `track_ang_vel_z_exp: 1.0`
- Rough stand-drive: `track_lin_vel_xy_exp: 4.0`, `track_ang_vel_z_exp: 2.0`
- Track jump: `track_lin_vel_xy_exp: 2.0`, `track_ang_vel_z_exp: 1.0`
- Track z: `track_lin_vel_xy_exp: 1.0`, `track_ang_vel_z_exp: 0.75`

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:36-41](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:40-45]()

### Posture and Stability Rewards

**Orientation Maintenance**:
- `flat_orientation_l2`: Penalizes deviation from upright orientation using L2 norm on Euler angles
- Weight: -5.0 (flat), -5.0 (rough)
- Function: `mdp.flat_orientation_l2` or `mdp.flat_euler_angle_l2`

**Height Regulation**:
- `base_height_adaptive_l2`: Maintains target base height, adaptive to terrain when using height scanner
- Target height: 0.4535m (stand-drive), 0.36288m (track jump), 0.40288m (rough)
- Weight: -25.0 (flat), -40.0 (jump), -50.0 (rough)
- The adaptive version uses terrain height information to compute height relative to ground

**Joint Centering**:
- `joint_deviation_hip`: Penalizes hip joint deviation from zero position
- Weight varies: -1.0 (stand-drive) to -10.0 (track jump, track z)
- Uses L1 norm for sparse gradient signal

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:111-120](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:184-194]()

### Efficiency Penalties

All velocity tasks include efficiency terms to minimize energy consumption:

| Reward Term | Function | Weight | Purpose |
|-------------|----------|--------|---------|
| `dof_torques_l2` | `mdp.joint_torques_l2` | -5.0e-5 to -5.0e-6 | Minimize actuator torques |
| `dof_acc_l2` | `mdp.joint_acc_l2` | -2.5e-7 | Smooth joint accelerations |
| `action_rate_l2` | `mdp.action_rate_l2` | -0.01 | Penalize action changes |

Additional efficiency terms on rough terrain:
- `joint_vel_l2`: -5.0e-5 for non-wheel joints
- `wheel_vel_l2`: -5.0e-4 for wheel joints (higher weight)
- `wheel_torques_l2`: -5.0e-4 for wheel torques specifically

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:122-124](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:195-200]()

### Safety and Constraint Penalties

**Joint Limit Penalties**:
```python
dof_pos_limits_hip = RewTerm(
    func=mdp.joint_pos_limits,
    weight=-1.0,
    params={"asset_cfg": SceneEntityCfg("robot", joint_names=".*_hip_joint")},
)
```

Applied separately to hip, shoulder, and leg joints. Creates smooth penalty as joint approaches its limits.

**Undesired Contact Detection**:
```python
undesired_contacts = RewTerm(
    func=mdp.undesired_contacts,
    weight=-0.5 to -1.0,
    params={
        "sensor_cfg": SceneEntityCfg("contact_forces", body_names=[".*_shoulder_link", ".*_leg_link"]),
        "threshold": 1.0,
    },
)
```

Penalizes contact on non-foot links. Flat terrain includes hip contact; rough terrain excludes it to allow more dynamic motion.

**Termination Penalty**: Large penalty (-200.0 to -500.0) applied when episode terminates due to failure conditions (base contact, out of bounds, etc.).

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:73-100](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:149-182]()

## Observation Configuration for Velocity Tasks

Velocity tasks use a four-group observation structure (see [Observation System](#3.2) for details). The configuration differs significantly between flat and rough terrain tasks.

### Flat Terrain Observations

Flat tasks disable most exteroceptive sensors and observations:

```python
# Disabled sensors
self.scene.height_scanner = None
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None

# Disabled observations
self.observations.none_stack_policy.height_scan = None
self.observations.none_stack_policy.base_lin_vel = None
self.observations.none_stack_policy.base_pos_z = None
self.observations.none_stack_policy.is_contact = None
self.observations.none_stack_policy.lift_mask = None
```

**Rationale**: On flat terrain, terrain sensing is unnecessary. Removing these observations:
- Reduces policy input dimension
- Speeds up training
- Forces reliance on proprioceptive feedback
- Simplifies sim-to-real transfer

**Remaining Observations**:
- `stack_policy`: joint positions/velocities, angular velocity, projected gravity, actions
- `none_stack_policy`: velocity commands only
- Critic observations mirror policy observations but remain clean (no noise)

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:148-178]()

### Rough Terrain Observations

Rough tasks enable terrain-aware sensing:

```python
# Enabled sensors
self.scene.height_scanner  # 0.8×0.8m RayCaster
self.scene.contact_forces  # Contact force history

# Enabled observations (none_stack_policy)
- height_scan: Terrain elevation around robot
- base_lin_vel: Linear velocity in body frame
- is_contact: Binary contact state for wheels
- velocity_commands: Same as flat

# Additional critic observations (none_stack_critic)
+ base_pos_z: Absolute height (terrain-relative if scanner enabled)
+ contact information: Detailed contact forces and timing
```

**Height Scanner Configuration**: The `height_scanner` uses a `GridPattern` with 0.8×0.8m coverage, providing local terrain information for foothold planning and balance adjustment ([rough_env_stand_drive_cfg.py:229-230]()).

**Privileged Information**: The critic receives additional observations not available to the policy:
- `base_height_scan`: Fine-grained height at base location
- Detailed contact forces and timing
- Joint torques

This asymmetric information allows the critic to provide better value estimates while the policy learns from deployable observations only.

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:228-242]()

## Domain Randomization Parameters

Velocity tasks employ extensive domain randomization for sim-to-real transfer. The randomization strategy differs between training and play configurations.

### Training Configuration

```mermaid
graph TB
    subgraph "Startup Randomization per-episode"
        ResetJoints["reset_robot_joints<br/>position_range: -0.1, 0.1<br/>Random joint initialization"]
        ResetBase["reset_base<br/>pose_range: x,y,yaw random<br/>velocity_range: roll,pitch noise"]
        AddMass["add_base_mass<br/>mass_distribution: -0.75, 3.0 kg<br/>COM randomization"]
        PhysicsMat["physics_material<br/>static_friction: 0.3-1.0<br/>dynamic_friction: 0.3-0.8"]
    end
    
    subgraph "Interval Events during-episode"
        PushRobot["push_robot<br/>interval: 10-15s<br/>velocity impulse: ±1.0 m/s<br/>External disturbance"]
    end
    
    ResetJoints --> Episode["Episode Start"]
    ResetBase --> Episode
    AddMass --> Episode
    PhysicsMat --> Episode
    
    Episode --> PushRobot
```

**Parameter Ranges (Stand-Drive Training)**:

| Parameter | Flat | Rough | Purpose |
|-----------|------|-------|---------|
| Joint position range | (-0.1, 0.1) | (-0.1, 0.1) | Initial pose variation |
| Base pose x,y | (-0.5, 0.5) | (-0.5, 0.5) | Spawn position randomization |
| Base pose yaw | (-3.14, 3.14) | (-3.14, 3.14) | Random heading |
| Base velocity roll/pitch | (-0.25, 0.25) | (-0.25, 0.25) | Initial angular velocity |
| Base mass distribution | (-0.75, 3.0) | (-0.75, 3.0) | Payload simulation |
| Static friction | (0.3, 1.0) | (0.3, 1.0) | Surface variation |
| Dynamic friction | (0.3, 0.8) | (0.3, 0.8) | Sliding coefficient |
| Push interval | 13-15s | 10-15s | Disturbance frequency |
| Push velocity | ±1.0 m/s | ±1.0 m/s | Disturbance magnitude |

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-213](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:244-277]()

### Play Configuration (_PLAY variants)

Play configurations reduce randomization for evaluation and visualization:

```python
# Reduced joint randomization
self.events.reset_robot_joints.params["position_range"] = (-0.0, 0.0)  # or (-0.2, 0.2)

# Centered spawn position
self.events.reset_base.params = {
    "pose_range": {"x": (-0.0, 0.0), "y": (-0.0, 0.0), "yaw": (0.0, 0.0)},
    "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0),
                       "roll": (0.0, 0.0), "pitch": (0.0, 0.0), "yaw": (0.0, 0.0)},
}

# Reduced mass range
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 1.0)

# Disabled or reduced disturbances
self.events.push_robot.params = {
    "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
}

# Disabled observation noise
self.observations.stack_policy.enable_corruption = False
self.observations.none_stack_policy.enable_corruption = False
```

**Additional Play Configuration Changes**:
- `episode_length_s = 20.0`: Longer episodes for better visualization
- `debug_vis = True`: Enable visual markers for commands
- `sim.render_interval = self.decimation`: Render every physics step

Play configurations are defined in `*_PLAY` classes that inherit from training configurations and override specific parameters ([flat_env_stand_drive_cfg.py:225-284](), [rough_env_stand_drive_cfg.py:287-353]()).

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:225-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:287-353]()

## Curriculum Learning

Velocity tasks support optional curriculum learning through the `CurriculumCfg` class. The most common curriculum gradually expands the commanded velocity range during training.

```python
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    modify_base_velocity_range = CurrTerm(
        func=mdp.modify_base_velocity_range,
        params={
            "term_name": "base_velocity",
            "mod_range": {"lin_vel_x": (-2.0, 2.0), "ang_vel_z": (-3.14, 3.14)},
            "num_steps": 25000,
        },
    )
```

**Functionality**: The curriculum starts with the initial ranges specified in the environment config (e.g., `lin_vel_x: (-1.5, 1.5)`) and linearly interpolates to the final ranges in `mod_range` over `num_steps` training iterations.

**Usage**: Curriculum terms are typically commented out in the final configurations (`# curriculum: FlamingoCurriculumCfg = FlamingoCurriculumCfg()`), allowing manual activation when desired. This gives users flexibility to train with or without curriculum based on their needs.

For terrain-based curriculum on rough environments, see [Terrain and Scene Setup](#3.5).

**Sources**: [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:21-30](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:22-34]()

---

# Page: Stand and Drive

# Stand and Drive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)

</details>



This page documents the **stand and drive** task, which is the fundamental velocity tracking task for training locomotion policies on Flamingo robots. The robot learns to maintain an upright posture while tracking commanded linear (x, y) and angular (z) velocities on flat or rough terrain.

For tasks involving jumping behaviors with event-based rewards, see [Track Jump](#4.1.2). For tasks involving additional height or orientation tracking, see [Height and Orientation Tracking](#4.1.3).

---

## Task Overview

The stand and drive task implements basic omnidirectional locomotion where the robot tracks velocity commands while maintaining balance. The task exists in three primary variants:

| Variant | Robot | Terrain | Configuration File |
|---------|-------|---------|-------------------|
| **Flat - Standard** | Flamingo rev.0.1.4 | Flat plane | [flat_env_stand_drive_cfg.py:129-221]() |
| **Flat - Light** | Flamingo Light v1 | Flat plane | [flat_env_stand_drive_cfg.py:121-216]() (flamingo_light_env) |
| **Rough** | Flamingo rev.0.1.4 | Procedural terrain | [rough_env_stand_drive_cfg.py:204-284]() |

All variants inherit from base environment configurations (`LocomotionVelocityFlatEnvCfg` or `LocomotionVelocityRoughEnvCfg`) and customize reward functions, command ranges, and domain randomization parameters for the specific task.

**Sources:** [flat_env_stand_drive_cfg.py:1-284]() (flamingo_env), [flat_env_stand_drive_cfg.py:1-283]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:1-353]()

---

## Configuration Class Hierarchy

```mermaid
graph TB
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>Isaac Lab Base"]
    
    LocomotionVelocityFlatEnvCfg["LocomotionVelocityFlatEnvCfg<br/>velocity_env_cfg.py:531"]
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>velocity_env_cfg.py:471"]
    
    FlamingoFlatEnvCfg_Standard["FlamingoFlatEnvCfg<br/>flamingo_env/flat_env/stand_drive"]
    FlamingoFlatEnvCfg_Light["FlamingoFlatEnvCfg<br/>flamingo_light_env/flat_env/stand_drive"]
    FlamingoRoughEnvCfg["FlamingoRoughEnvCfg<br/>flamingo_env/rough_env/stand_drive"]
    
    FlamingoFlatEnvCfg_PLAY_Standard["FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    FlamingoFlatEnvCfg_PLAY_Light["FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    FlamingoRoughEnvCfg_PLAY["FlamingoRoughEnvCfg_PLAY<br/>Evaluation variant"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityFlatEnvCfg
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_Standard
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_Light
    LocomotionVelocityRoughEnvCfg --> FlamingoRoughEnvCfg
    
    FlamingoFlatEnvCfg_Standard --> FlamingoFlatEnvCfg_PLAY_Standard
    FlamingoFlatEnvCfg_Light --> FlamingoFlatEnvCfg_PLAY_Light
    FlamingoRoughEnvCfg --> FlamingoRoughEnvCfg_PLAY
    
    style ManagerBasedRLEnvCfg fill:#f9f9f9
    style LocomotionVelocityFlatEnvCfg fill:#e8f4f8
    style LocomotionVelocityRoughEnvCfg fill:#e8f4f8
    style FlamingoFlatEnvCfg_Standard fill:#fff4e6
    style FlamingoFlatEnvCfg_Light fill:#fff4e6
    style FlamingoRoughEnvCfg fill:#fff4e6
```

**Diagram: Configuration Inheritance Structure**

The stand and drive configurations extend base locomotion environment classes, inheriting scene setup, observation groups, and event configurations. Each task-specific configuration class overrides the `rewards` attribute with task-specific reward terms and customizes command ranges, sensor setups, and randomization parameters in `__post_init__`.

**Sources:** [flat_env_stand_drive_cfg.py:129]() (flamingo_env), [flat_env_stand_drive_cfg.py:121]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:204](), [velocity_env_cfg.py:471-587]()

---

## Command Specifications

The task uses `UniformVelocityWithZCommandCfg` to generate random velocity commands that the robot must track. Commands are resampled at regular intervals to provide curriculum variation.

### Flamingo Standard - Flat Terrain

```python
# Command ranges defined in flat_env_stand_drive_cfg.py:208-212
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)  # m/s
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)   # m/s (no lateral)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)  # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)       # m (no height cmd)
```

### Flamingo Light - Flat Terrain

```python
# Command ranges defined in flat_env_stand_drive_cfg.py:205-209
self.commands.base_velocity.ranges.lin_vel_x = (-1.0, 1.0)  # m/s (reduced)
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)   # m/s
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)  # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)       # m
```

### Flamingo - Rough Terrain

```python
# Command ranges defined in rough_env_stand_drive_cfg.py:272-276
self.commands.base_velocity.ranges.lin_vel_x = (-0.75, 0.75)  # m/s (reduced)
self.commands.base_velocity.ranges.lin_vel_y = (-0.75, 0.75)  # m/s (enabled)
self.commands.base_velocity.ranges.ang_vel_z = (-2.0, 2.0)    # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)         # m
```

**Key Differences:**
- Rough terrain enables **lateral velocity** (`lin_vel_y`) for omnidirectional motion
- Rough terrain reduces maximum speeds for stability on uneven ground
- Flamingo Light uses conservative speeds suitable for educational platform

**Sources:** [flat_env_stand_drive_cfg.py:208-212]() (flamingo_env), [flat_env_stand_drive_cfg.py:205-209]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:272-276]()

---

## Reward Function Structure

```mermaid
graph TB
    subgraph "Velocity Tracking"
        track_lin_vel_xy_exp["track_lin_vel_xy_exp<br/>mdp.track_lin_vel_xy_link_exp<br/>weight: 2.0-4.0"]
        track_ang_vel_z_exp["track_ang_vel_z_exp<br/>mdp.track_ang_vel_z_link_exp<br/>weight: 1.0-2.0"]
    end
    
    subgraph "Posture Maintenance"
        flat_orientation_l2["flat_orientation_l2<br/>mdp.flat_orientation_l2<br/>weight: -5.0 to -10.0"]
        base_height["base_height<br/>mdp.base_height_adaptive_l2<br/>weight: -25.0 to -500.0"]
    end
    
    subgraph "Joint Regularization"
        joint_deviation_hip["joint_deviation_hip<br/>mdp.joint_deviation_l1<br/>weight: -0.1 to -1.0"]
        dof_pos_limits["dof_pos_limits_*<br/>mdp.joint_pos_limits<br/>weight: -1.0"]
        shoulder_align_l1["shoulder_align_l1<br/>mdp.joint_align_l1<br/>weight: -0.2 to -0.5"]
    end
    
    subgraph "Efficiency & Smoothness"
        dof_torques_l2["dof_torques_l2<br/>mdp.joint_torques_l2<br/>weight: -5.0e-5 to -5.0e-4"]
        dof_acc_l2["dof_acc_l2<br/>mdp.joint_acc_l2<br/>weight: -2.5e-7"]
        action_rate_l2["action_rate_l2<br/>mdp.action_rate_l2<br/>weight: -0.01"]
    end
    
    subgraph "Safety & Constraints"
        termination_penalty["termination_penalty<br/>mdp.is_terminated<br/>weight: -200.0"]
        undesired_contacts["undesired_contacts<br/>mdp.undesired_contacts<br/>weight: -0.5 to -1.0"]
    end
    
    TotalReward["Weighted Sum<br/>Total Reward Signal"]
    
    track_lin_vel_xy_exp --> TotalReward
    track_ang_vel_z_exp --> TotalReward
    flat_orientation_l2 --> TotalReward
    base_height --> TotalReward
    joint_deviation_hip --> TotalReward
    dof_pos_limits --> TotalReward
    shoulder_align_l1 --> TotalReward
    dof_torques_l2 --> TotalReward
    dof_acc_l2 --> TotalReward
    action_rate_l2 --> TotalReward
    termination_penalty --> TotalReward
    undesired_contacts --> TotalReward
```

**Diagram: Reward Component Architecture**

The reward function combines multiple weighted terms to shape the desired behavior. All stand and drive variants follow this general structure with variant-specific weight tuning.

**Sources:** [flat_env_stand_drive_cfg.py:34-125]() (flamingo_env), [flat_env_stand_drive_cfg.py:41-119]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:38-201]()

---

## Reward Term Details

### Flamingo Standard - Flat Terrain

| Category | Term | Function | Weight | Notes |
|----------|------|----------|--------|-------|
| **Tracking** | `track_lin_vel_xy_exp` | [mdp.track_lin_vel_xy_link_exp]() | 2.0 | Exponential kernel, std=0.5 |
| | `track_ang_vel_z_exp` | [mdp.track_ang_vel_z_link_exp]() | 1.0 | Exponential kernel, std=0.5 |
| **Posture** | `flat_orientation_l2` | [mdp.flat_orientation_l2]() | -5.0 | Penalize roll/pitch deviation |
| | `base_height` | [mdp.base_height_adaptive_l2]() | -25.0 | Target: 0.4535m |
| **Joints** | `joint_deviation_hip` | [mdp.joint_deviation_zero_l1]() | -1.0 | Keep hips near zero |
| | `joint_deviation_shoulder` | [mdp.joint_deviation_zero_l1]() | -0.5 | Keep shoulders near zero |
| | `dof_pos_limits_{hip,shoulder,leg}` | [mdp.joint_pos_limits]() | -1.0 each | Avoid joint limits |
| | `shoulder_align_l1` | [mdp.joint_align_l1]() | -0.2 | Symmetric shoulders |
| | `leg_align_l1` | [mdp.joint_align_l1]() | -0.1 | Symmetric legs |
| **Safety** | `undesired_contacts` | [mdp.undesired_contacts]() | -0.5 | Shoulder/hip contact |
| | `joint_applied_torque_limits` | [mdp.applied_torque_limits]() | -0.1 | Avoid torque saturation |
| **Efficiency** | `lin_vel_z_l2` | [mdp.lin_vel_z_link_l2]() | -1.0 | Minimize vertical velocity |
| | `ang_vel_xy_l2` | [mdp.ang_vel_xy_link_l2]() | -0.05 | Minimize roll/pitch rates |
| | `dof_torques_l2` | [mdp.joint_torques_l2]() | -5.0e-5 | Minimize torques |
| | `dof_acc_l2` | [mdp.joint_acc_l2]() | -2.5e-7 | Smooth accelerations |
| | `action_rate_l2` | [mdp.action_rate_l2]() | -0.01 | Smooth actions |
| **Terminal** | `termination_penalty` | [mdp.is_terminated]() | -200.0 | Strong failure penalty |

**Sources:** [flat_env_stand_drive_cfg.py:34-125]()

### Flamingo Light - Flat Terrain

Key differences from standard Flamingo:

| Term | Weight | Notes |
|------|--------|-------|
| `track_lin_vel_xy_exp` | 3.0 | Higher tracking reward |
| `track_ang_vel_z_exp` | 2.0 | Higher tracking reward |
| `flat_orientation` | -10.0 | Uses `flat_euler_angle_l2` instead |
| `base_height` | -500.0 | Much stronger height penalty, target: 0.310m |
| `dof_torques_{joints,wheels}_l2` | -5.0e-4 | Separate for joints/wheels |
| `dof_acc_{joints,wheels}_l2` | -2.5e-7 | Separate for joints/wheels |
| `same_foot_x_position` | -5.0 | Penalize foot misalignment in x |

The Flamingo Light variant emphasizes maintaining precise height and orientation due to its educational platform requirements with simplified 2-DOF action space (shoulder joints only for stance, wheel velocities for motion).

**Sources:** [flat_env_stand_drive_cfg.py:41-119]() (flamingo_light_env), [flat_env_stand_drive_cfg.py:22-38]()

### Flamingo - Rough Terrain

Additional/modified terms for rough terrain locomotion:

| Term | Weight | Notes |
|------|--------|-------|
| `track_lin_vel_xy_exp` | 4.0 | Higher weight for tracking |
| `penalize_ang_vel_z_when_lin_vel_y` | -5.5 | Reduce spinning during lateral motion |
| `feet_air_time_positive_biped` | 2.5 | Encourage gait with air time |
| `same_foot_x_position` | -50.0 | Strong penalty for foot misalignment |
| `base_range_height` | -50.0 | Adaptive height, target: 0.40288m, uses height scanner |
| `joint_vel_l2` | -5.0e-5 | Non-wheel joint velocity penalty |
| `wheel_vel_l2` | -5.0e-4 | Wheel velocity penalty |
| `joint_torques_l2` | -5.0e-6 | Lighter torque penalty |
| `wheel_torques_l2` | -5.0e-4 | Separate wheel torque penalty |

The rough terrain variant includes gait rewards (`feet_air_time_positive_biped`) to encourage dynamic stepping and uses terrain-adaptive height tracking with the `height_scanner` sensor.

**Sources:** [rough_env_stand_drive_cfg.py:38-201](), [rough_env_stand_drive_cfg.py:12]()

---

## Action Space Configuration

### Flamingo Standard

The standard Flamingo uses a 6-DOF action space inherited from the base configuration:

- **Joint Position Control**: Hip, shoulder, and leg joints
- **Wheel Velocity Control**: Left and right wheel joints

All joint actions are defined in [velocity_env_cfg.py:162-178]() via `ActionsCfg`.

### Flamingo Light

The Flamingo Light uses a reduced 2-DOF action space for simplified control:

```python
# Defined in flat_env_stand_drive_cfg.py:22-38 (flamingo_light_env)
@configclass
class FlamingoEduActionsCfg:
    joint_pos = mdp.JointPositionActionCfg(
        asset_name="robot",
        joint_names=["left_shoulder_joint", "right_shoulder_joint"],
        scale=1.0,
        use_default_offset=False,
        preserve_order=True,
    )
    wheel_vel = mdp.JointVelocityActionCfg(
        asset_name="robot",
        joint_names=["left_wheel_joint", "right_wheel_joint"],
        scale=20.0,
        use_default_offset=False,
        preserve_order=True
    )
```

This configuration eliminates hip and leg joint control, relying only on shoulder joints for stance adjustment and wheel velocities for locomotion.

**Sources:** [flat_env_stand_drive_cfg.py:22-38]() (flamingo_light_env), [velocity_env_cfg.py:162-178]()

---

## Observation Configuration

The stand and drive tasks use a four-group observation architecture (see [Observation System](#3.2)). For flat terrain variants, many exteroceptive sensors are disabled to simplify the observation space.

### Disabled Sensors for Flat Terrain

```python
# Defined in flat_env_stand_drive_cfg.py:148-161 (flamingo_env)
self.scene.height_scanner = None
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None

# Corresponding observations removed
self.observations.none_stack_critic.height_scan = None
self.observations.none_stack_critic.base_height_scan = None
# ... etc
```

### Disabled Observation Terms for Flat Terrain

For flat terrain, the following observations are removed from the policy:

- `height_scan`: Terrain height map (no terrain variation)
- `base_lin_vel`: Linear velocity feedback (relies on proprioception)
- `base_pos_z`: Absolute height (uses fixed height reward instead)
- `current_reward`: Current reward signal
- `is_contact`: Foot contact states
- `lift_mask`: Obstacle detection mask
- `roll_pitch_commands`: Orientation commands (not used in stand_drive)
- `event_commands`: Event trigger commands (not used in stand_drive)

**Sources:** [flat_env_stand_drive_cfg.py:148-178]() (flamingo_env), [flat_env_stand_drive_cfg.py:133-167]() (flamingo_light_env)

### Rough Terrain Observations

The rough terrain variant retains the `height_scanner` for terrain perception:

```python
# Defined in rough_env_stand_drive_cfg.py:215-242
# Only disable fine-grained height scanners
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None

# Keep height_scan in observations for terrain awareness
# Policy receives height_scan in none_stack_policy group
```

The coarse `height_scanner` (0.8×0.8m grid) provides terrain elevation data used by the `base_range_height` reward term for adaptive height tracking.

**Sources:** [rough_env_stand_drive_cfg.py:215-242](), [velocity_env_cfg.py:68-75]()

---

## Domain Randomization

```mermaid
graph LR
    subgraph "Startup Randomization"
        physics_material["physics_material<br/>friction: 0.3-1.0<br/>startup mode"]
        add_base_mass["add_base_mass<br/>mass: -0.75 to +3.0 kg<br/>startup mode"]
        actuator_gains["randomize_*_actuator_gains<br/>stiffness/damping: 0.7-1.3x<br/>startup mode"]
        com_positions["randomize_com_positions<br/>COM: -0.05 to -0.02 m<br/>startup mode"]
    end
    
    subgraph "Reset Randomization"
        reset_base["reset_base<br/>pose: ±0.5m, yaw: ±π<br/>vel: ±0.25 rad/s<br/>reset mode"]
        reset_robot_joints["reset_robot_joints<br/>position: ±0.1 rad<br/>reset mode"]
    end
    
    subgraph "Interval Randomization"
        push_robot["push_robot<br/>velocity: ±1.0 m/s<br/>interval: 13-15s<br/>interval mode"]
    end
    
    Robot["Robot Instance"]
    
    physics_material --> Robot
    add_base_mass --> Robot
    actuator_gains --> Robot
    com_positions --> Robot
    reset_base --> Robot
    reset_robot_joints --> Robot
    push_robot --> Robot
```

**Diagram: Domain Randomization Event Pipeline**

The stand and drive tasks apply domain randomization across three phases to improve sim-to-real transfer.

**Sources:** [flat_env_stand_drive_cfg.py:181-205]() (flamingo_env), [rough_env_stand_drive_cfg.py:244-269]()

---

## Domain Randomization Parameters

### Flamingo Standard - Flat Terrain

| Event | Mode | Parameters | Location |
|-------|------|------------|----------|
| **Physics Material** | startup | static_friction: 0.3-1.0<br/>dynamic_friction: 0.3-0.8<br/>bodies: `.*_link` | [lines 192-194]() |
| **Base Mass** | startup | mass_range: -0.75 to +3.0 kg<br/>body: `base_link` | [lines 188-189]() |
| **Actuator Gains** | startup | Inherited from base config | [velocity_env_cfg.py:341-375]() |
| **COM Position** | startup | Inherited from base config | [velocity_env_cfg.py:377-385]() |
| **Reset Base** | reset | pose_range: x,y: ±0.5m, yaw: ±π<br/>vel_range: roll,pitch: ±0.25 rad/s | [lines 195-205]() |
| **Reset Joints** | reset | position_range: ±0.1 rad<br/>velocity_range: 0.0 | [line 181]() |
| **Push Robot** | interval (13-15s) | velocity_range: x,y,z: ±1.0 m/s | [lines 183-186]() |

### Flamingo Light - Flat Terrain

Key differences:

| Event | Parameters | Notes |
|-------|------------|-------|
| **Base Mass** | -1.0 to +2.0 kg | Lighter range for educational platform |
| **Push Robot** | velocity: ±0.5 m/s | Gentler disturbances |

**Sources:** [flat_env_stand_drive_cfg.py:169-195]() (flamingo_light_env)

### Flamingo - Rough Terrain

Similar to flat terrain standard with minor adjustments:

| Event | Parameters | Notes |
|-------|------------|-------|
| **Push Robot** | interval: 10-15s<br/>velocity: ±1.0 m/s | More frequent disturbances |

**Sources:** [rough_env_stand_drive_cfg.py:244-269]()

---

## Termination Conditions

All stand and drive variants use consistent termination criteria inherited from the base configuration with task-specific body specifications:

| Termination | Function | Parameters |
|-------------|----------|------------|
| `time_out` | [mdp.time_out]() | `episode_length_s`: 20.0s |
| `base_contact` | [mdp.illegal_contact]() | Trigger on contact with protected bodies, threshold: 1.0N |
| `terrain_out_of_bounds` | [mdp.terrain_out_of_bounds]() | Distance buffer: 3.0m (rough terrain only) |

### Protected Bodies

**Flamingo Standard:**
```python
# Defined in flat_env_stand_drive_cfg.py:215-220
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    ".*_leg_link",
]
```

**Flamingo Light:**
```python
# Defined in flat_env_stand_drive_cfg.py:212-215 (flamingo_light_env)
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "left_leg_link",
    "right_leg_link",
]
```

The Flamingo Light variant only terminates on leg contact, allowing more tolerance for the simplified morphology.

**Sources:** [flat_env_stand_drive_cfg.py:215-220]() (flamingo_env), [flat_env_stand_drive_cfg.py:212-215]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:279-283]()

---

## Play Configuration

Each task provides a `*_PLAY` configuration variant that modifies parameters for evaluation and visualization.

### Key Modifications in Play Mode

| Parameter | Training | Play | Purpose |
|-----------|----------|------|---------|
| `episode_length_s` | 20.0 | 20.0 | Same duration |
| `sim.render_interval` | (not set) | `self.decimation` | Enable visualization |
| `debug_vis` | False | True | Show debug overlays |
| `enable_corruption` | True | False | Disable observation noise |
| `reset_robot_joints.position_range` | ±0.1 | ±0.2 (or 0.0) | More/less initial variation |
| `push_robot.interval_range_s` | 13-15s | 5.5-6.5s | More frequent (or disabled) |
| `add_base_mass.mass_range` | -0.75 to +3.0 | -0.75 to +1.0 | Reduced mass variation |
| `reset_base.pose_range` | ±0.5m, ±π yaw | 0.0 (centered) | Consistent starting position |
| `reset_base.velocity_range` | ±0.25 rad/s | 0.0 | Zero initial velocity |

### Rough Terrain Play Modifications

```python
# Defined in rough_env_stand_drive_cfg.py:287-353
self.scene.num_envs = 100  # Reduced from 4096
self.scene.env_spacing = 2.5
self.scene.terrain.max_init_terrain_level = None  # Random placement
self.scene.terrain.terrain_generator.num_rows = 5  # Reduced from default
self.scene.terrain.terrain_generator.num_cols = 5
self.scene.terrain.terrain_generator.curriculum = True  # Enable visual variety
```

The rough terrain play configuration creates a smaller scene (100 environments instead of 4096) with reduced terrain complexity for efficient evaluation.

**Sources:** [flat_env_stand_drive_cfg.py:225-283]() (flamingo_env), [flat_env_stand_drive_cfg.py:218-283]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:287-353]()

---

## Task Registration

The stand and drive tasks are registered with Isaac Lab's gym interface using the following naming conventions:

```python
# Flamingo Standard - Flat
Isaac-Velocity-Flat-Flamingo-stand_drive-v1
Isaac-Velocity-Flat-Flamingo-stand_drive-Play-v1

# Flamingo Light - Flat  
Isaac-Velocity-Flat-Flamingo-Light-stand_drive-v1
Isaac-Velocity-Flat-Flamingo-Light-stand_drive-Play-v1

# Flamingo - Rough
Isaac-Velocity-Rough-Flamingo-stand_drive-v1
Isaac-Velocity-Rough-Flamingo-stand_drive-Play-v1
```

Tasks are registered using the `@configclass` decorator on configuration classes and imported by the task registry system. See [Task Registration](#3.6) for details on the registration mechanism.

**Training Example:**
```bash
python scripts/train.py --task Isaac-Velocity-Flat-Flamingo-stand_drive-v1 --num_envs 4096
```

**Evaluation Example:**
```bash
python scripts/play.py --task Isaac-Velocity-Flat-Flamingo-stand_drive-Play-v1 --num_envs 64 --load_run 2024-01-15_12-34-56
```

**Sources:** Task naming conventions follow patterns in [velocity_env_cfg.py:471-587]()

---

## Curriculum Learning

Some stand and drive configurations include optional curriculum learning to progressively increase task difficulty.

### Velocity Range Curriculum

```python
# Defined in flat_env_stand_drive_cfg.py:21-30 (flamingo_env)
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    modify_base_velocity_range = CurrTerm(
        func=mdp.modify_base_velocity_range,
        params={
            "term_name": "base_velocity",
            "mod_range": {"lin_vel_x": (-2.0, 2.0), "ang_vel_z": (-3.14, 3.14)},
            "num_steps": 25000,
        },
    )
```

This curriculum term gradually expands the velocity command ranges from the initial configuration values to the specified maximum values over 25,000 training iterations. The curriculum is **commented out by default** in the task configurations:

```python
# Line 132 (flamingo_env):
# curriculum: FlamingoCurriculumCfg = FlamingoCurriculumCfg()
```

To enable curriculum learning, uncomment this line in the configuration.

**Sources:** [flat_env_stand_drive_cfg.py:21-30]() (flamingo_env), [rough_env_stand_drive_cfg.py:22-34]()

---

## Robot Asset Configuration

### Flamingo Standard

```python
# Defined in flat_env_stand_drive_cfg.py:138
from lab.flamingo.assets.flamingo.flamingo_rev03_1_1 import FLAMINGO_CFG
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Uses Flamingo revision 0.3.1.1 with full 6-DOF control (hip, shoulder, leg joints + wheels).

### Flamingo Light

```python  
# Defined in flat_env_stand_drive_cfg.py:18 (flamingo_light_env)
from lab.flamingo.assets.flamingo.flamingo_light_v1 import FLAMINGO_CFG
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Uses Flamingo Light v1 with simplified 2-DOF control (shoulder joints + wheels only). The asset configuration is defined in [flamingo_light_v1.py:18-85]() with specific actuator limits:

| Joint Type | Effort Limit | Velocity Limit | Stiffness | Damping |
|------------|--------------|----------------|-----------|---------|
| Shoulder | 17.0 Nm | 40.0 rad/s | 65.0 | 1.0 |
| Wheel | 17.0 Nm | 40.0 rad/s | 0.0 | 0.5 |

**Sources:** [flat_env_stand_drive_cfg.py:17,138]() (flamingo_env), [flat_env_stand_drive_cfg.py:18,132]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:18,213](), [flamingo_light_v1.py:18-85]()

---

# Page: Track Jump

# Track Jump

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/extension.toml](config/extension.toml)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py)
- [pyproject.toml](pyproject.toml)
- [scripts/co_rl/core/wrapper/__init__.py](scripts/co_rl/core/wrapper/__init__.py)

</details>



## Purpose and Scope

The Track Jump task trains the Flamingo robot to perform jumping behaviors on command while maintaining velocity tracking capabilities on flat terrain. This task extends the basic Stand and Drive task (see [Stand and Drive](#4.1.1)) with an event-based command system that triggers jumping phases with specialized reward functions. The robot must learn to coordinate upward vertical velocity, ground force generation, and landing stabilization while continuing to track commanded linear and angular velocities.

For position-based navigation with jumping capabilities, see [Position Reaching Tasks](#4.2). For height tracking without event-based jumps, see [Height and Orientation Tracking](#4.1.3).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:1-294]()

---

## Event Command Architecture

The Track Jump task introduces an **event command** system that orchestrates jumping behavior through temporal triggering and phase management. This system operates alongside the standard `base_velocity` command to enable coordinated jumping and locomotion.

### Event Command Configuration

```mermaid
graph TB
    subgraph "Command Manager"
        BaseVelCmd["base_velocity<br/>UniformVelocityCommand<br/>lin_vel_x, ang_vel_z"]
        EventCmd["event<br/>EventCommandCfg<br/>flag, time_elapsed"]
    end
    
    subgraph "EventCommandCfg Parameters"
        Resampling["resampling_time_range<br/>(3.0, 5.0) seconds"]
        RelStanding["rel_standing_envs<br/>0.1 = 10% idle"]
        EventDuration["event_during_time<br/>1.2 seconds"]
        DebugVis["debug_vis<br/>True"]
    end
    
    subgraph "Event State Vector"
        Flag["command[0]<br/>0.0 or 1.0<br/>event active flag"]
        TimeElapsed["command[1]<br/>time since event start<br/>0.0 to event_during_time"]
    end
    
    EventCmd --> Resampling
    EventCmd --> RelStanding
    EventCmd --> EventDuration
    EventCmd --> DebugVis
    
    EventCmd --> Flag
    EventCmd --> TimeElapsed
    
    BaseVelCmd -.->|"simultaneous tracking"| Robot[Robot Execution]
    EventCmd -.->|"triggers jump phases"| Robot
    
    style EventCmd fill:#ffe1e1
    style Flag fill:#fff9c4
    style TimeElapsed fill:#fff9c4
```

**Diagram: Event Command System and State Representation**

The `EventCommandCfg` is instantiated in `FlamingocommandsCfg` and generates a two-dimensional command vector for each environment:
- `command[:, 0]`: Binary flag (0.0 or 1.0) indicating whether a jump event is active
- `command[:, 1]`: Continuous time elapsed since event start, ranging from 0.0 to `event_during_time`

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

### Event Resampling and Distribution

| Parameter | Value | Description |
|-----------|-------|-------------|
| `resampling_time_range` | (3.0, 5.0) | Random interval between jump events in seconds |
| `rel_standing_envs` | 0.1 | Fraction of environments with zero commands (standing still) |
| `event_during_time` | 1.2 | Duration of active event phase in seconds |
| `debug_vis` | True | Enables visualization of event triggers in simulation |

The event command is resampled at random intervals between 3.0 and 5.0 seconds, with 10% of environments receiving zero commands to maintain standing capability. Once triggered, the event remains active for 1.2 seconds while `time_elapsed` increments from 0.0 to 1.2.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

---

## Temporal Phase Architecture

The jumping task decomposes into three distinct temporal phases, each with specialized reward structures. The phase transitions are determined by the `event_time` (equivalent to `command[:, 1]`) and configured time ranges.

```mermaid
graph LR
    subgraph "Phase Timeline"
        T0["t = 0.0<br/>Event Start"]
        T1["t = 0.3<br/>Jump Window Start"]
        T2["t = 0.8<br/>Jump Window End<br/>Landing Start"]
        T3["t = 1.2<br/>Event End<br/>Landing End"]
    end
    
    subgraph "Phase 1: Pre-Jump"
        PreJump["Pre-Jump Phase<br/>event_time < 0.3<br/><br/>Goals:<br/>- Maintain stance<br/>- Prevent descent<br/>- Prepare for jump"]
    end
    
    subgraph "Phase 2: Jump"
        Jump["Jump Phase<br/>0.3 ≤ event_time ≤ 0.8<br/><br/>Goals:<br/>- Maximize upward velocity<br/>- Push ground symmetrically<br/>- Align with z-axis"]
    end
    
    subgraph "Phase 3: Landing"
        Landing["Landing Phase<br/>0.8 < event_time ≤ 1.2<br/><br/>Goals:<br/>- Control descent velocity<br/>- Establish wheel contact<br/>- Stabilize orientation"]
    end
    
    T0 --> T1
    T1 --> T2
    T2 --> T3
    
    T0 -.->|"event_time < 0.3"| PreJump
    T1 -.->|"0.3 ≤ event_time ≤ 0.8"| Jump
    T2 -.->|"0.8 < event_time ≤ 1.2"| Landing
    
    style PreJump fill:#e3f2fd
    style Jump fill:#fff9c4
    style Landing fill:#f8bbd0
```

**Diagram: Temporal Phase Decomposition with Time Boundaries**

### Phase-Specific Reward Activation

The reward functions use boolean masks to activate different components based on `event_time`:

| Phase | Time Range | Activation Mask | Active Rewards |
|-------|------------|-----------------|----------------|
| Pre-Jump | `event_time < 0.3` | `pre_jump = (event_time < 0.3).float()` | Descent penalty in `lin_vel_z_event` |
| Jump | `0.3 ≤ event_time ≤ 0.8` | `jump_phase = torch.logical_and(...)` | Upward velocity, ground push, alignment |
| Landing | `0.8 < event_time ≤ 1.2` | `after_jump = torch.logical_and(...)` | Downward velocity control, contact rewards |
| Non-Event | `event_command[:, 0] == 0` | `(1 - event_cmd[:, 0])` | Standard height penalty, velocity tracking |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:47-64](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:86-113]()

---

## Specialized Reward Functions

The Track Jump task employs five specialized reward functions in addition to standard velocity tracking and regularization terms. These functions are defined in `jump_rewards.py` and configured in `FlamingoRewardsCfg`.

### lin_vel_z_event: Vertical Velocity Tracking

```mermaid
graph TB
    subgraph "Function: lin_vel_z_event"
        Input["Inputs:<br/>event_command_name='event'<br/>event_time_range=(0.3, 0.8)<br/>max_up_vel=4.0<br/>up_vel_coef=20.0<br/>down_vel_coef=0.0<br/>temperature=2.0"]
        
        Data["Data Extraction:<br/>lin_vel_z = root_lin_vel_w[:, 2]<br/>event_time = command[:, 1]<br/>event_flag = command[:, 0]"]
        
        Alignment["Alignment Computation:<br/>alignment = cos(angle with z-axis)<br/>= dot(lin_vel, [0,0,1]) / |lin_vel|<br/>alignment_reward = |alignment|"]
        
        UpReward["Up Velocity Reward:<br/>up_vel_reward = exp(-|target - lin_vel_z| / max * T)<br/>active during jump_phase<br/>multiplied by alignment_reward"]
        
        DownReward["Down Velocity Reward:<br/>down_vel_reward = exp(-|-target - lin_vel_z| / max * T)<br/>active during after_jump<br/>multiplied by alignment_reward"]
        
        PreJumpPen["Pre-Jump Penalty:<br/>descent_vel = clamp(-lin_vel_z, min=0)<br/>penalty = clamp(descent_vel - 1.0, min=0)<br/>active during pre_jump"]
        
        Final["Final Reward:<br/>up_vel_reward * 20.0 * jump_phase * alignment<br/>+ down_vel_reward * 0.0 * after_jump * alignment<br/>- penalty * pre_jump<br/>All multiplied by event_flag"]
    end
    
    Input --> Data
    Data --> Alignment
    Alignment --> UpReward
    Alignment --> DownReward
    Data --> PreJumpPen
    
    UpReward --> Final
    DownReward --> Final
    PreJumpPen --> Final
    
    style Final fill:#ffe1e1
```

**Diagram: lin_vel_z_event Reward Computation Pipeline**

This reward function implements phase-dependent vertical velocity tracking:

- **Jump Phase (0.3-0.8s)**: Exponential kernel rewards upward velocity approaching `max_up_vel = 4.0 m/s`, scaled by `up_vel_coef = 20.0` and weighted at 2.5 in the reward configuration
- **Landing Phase (0.8-1.2s)**: Configured with `down_vel_coef = 0.0`, effectively disabled in this implementation
- **Pre-Jump Phase (<0.3s)**: Penalizes excessive descent velocity beyond 1.0 m/s
- **Alignment Bonus**: Multiplies reward by `|cos(θ)|` where θ is the angle between velocity vector and z-axis, encouraging vertical motion

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:19-66](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:54-64]()

### push_ground_event: Symmetric Ground Force

```mermaid
graph TB
    subgraph "Function: reward_push_ground_event"
        ContactData["ContactSensor Data:<br/>net_forces_w[:, wheel_body_ids]<br/>shape: [B, 2, 3]"]
        
        ForceMag["Force Magnitude:<br/>force_mag = norm(foot_force, dim=2)<br/>shape: [B, 2]"]
        
        ZAlign["Z-Axis Alignment:<br/>alignment = |dot(force, [0,0,1]) / |force||<br/>aligned_force = force_mag * alignment"]
        
        ForceDiff["Force Symmetry:<br/>force_diff = |aligned_force[:, 0] - aligned_force[:, 1]|<br/>symmetry_reward = exp(-force_diff / 20)"]
        
        TotalForce["Total Force (clamped):<br/>total_force = aligned_force.sum(dim=1).clamp(max=300)<br/>reward = total_force * symmetry_reward"]
        
        Gating["Phase Gating:<br/>reward * event_flag<br/>* (0.3 ≤ event_time ≤ 0.8)"]
    end
    
    ContactData --> ForceMag
    ForceMag --> ZAlign
    ZAlign --> ForceDiff
    ForceDiff --> TotalForce
    TotalForce --> Gating
    
    style TotalForce fill:#fff9c4
```

**Diagram: Ground Force Reward Computation with Symmetry Constraint**

This reward function encourages powerful, symmetric ground force during the jump phase:

- **Force Magnitude**: Sums vertically-aligned forces from both wheel contact sensors, clamped at 300N maximum
- **Symmetry Penalty**: Applies exponential penalty `exp(-force_diff / 20)` when left/right wheel forces differ
- **Phase Restriction**: Only active during jump window (0.3-0.8s) when `event_command[:, 0] == 1.0`
- **Weight**: Configured at 0.05 in `FlamingoRewardsCfg`

The symmetry constraint prevents the robot from pushing harder with one wheel, which could induce rotation during takeoff.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:86-113](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:66-75]()

### wheel_action_zero_event: Action Regularization

This penalty discourages wheel velocity commands during standing phases:

```python
# Conceptual implementation
wheel_action_l2 = sum(square(wheel_action), dim=1)  # [B]
no_cmd_mask = norm(base_velocity_cmd) < 1e-3
penalty = wheel_action_l2 * no_cmd_mask * event_flag
```

- **Purpose**: Prevents the policy from commanding wheel motion when both velocity and event commands are near zero
- **Activation**: Only when `||base_velocity_cmd|| < 0.001` and `event_command[:, 0] == 1.0`
- **Weight**: -0.01 (negative weight applies penalty)

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:68-84](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:77]()

### base_height_adaptive_l2_event: Height Maintenance

This reward penalizes deviation from target height when not jumping:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `target_height` | 0.36288 | Nominal standing height in meters |
| `weight` | -40.0 | Penalty weight |
| `event_gating` | `(1 - event_cmd[:, 0])` | Only active when event is inactive |
| `sensor_cfg` | None | No terrain adjustment (flat terrain) |

The penalty is computed as:
```
penalty = square(base_z - target_height) * (1 - event_flag)
```

This allows the robot to deviate from standing height during jump events without penalty, while maintaining consistent height during normal locomotion.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:238-263](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:130-138]()

### RewardCompleteEvent: Jump Success Tracking

`RewardCompleteEvent` is a stateful reward class that tracks jump completion across phases:

```mermaid
graph TB
    subgraph "RewardCompleteEvent State Machine"
        Init["Initialization:<br/>jump_flag = False<br/>jump_land_flag = False<br/><br/>Thresholds:<br/>BASE_THRESH = 0.55m<br/>FOOT_THRESH = 0.25m<br/>LANDING_TIME = 0.8s"]
        
        JumpCheck["Jump Detection:<br/>jump_window: 0.5 < event_time < 1.0<br/>jumped_high_enough:<br/>&nbsp;&nbsp;base_z > 0.55 AND<br/>&nbsp;&nbsp;left_foot_z > 0.25 AND<br/>&nbsp;&nbsp;right_foot_z > 0.25"]
        
        JumpSuccess["Jump Success:<br/>jump_flag |= jump_window & jumped_high_enough<br/>reward += 1.0 if jump_flag"]
        
        LandCheck["Landing Detection:<br/>event_time >= 0.8 AND<br/>both wheels in contact"]
        
        LandSuccess["Landing Success:<br/>jump_land_flag |= jump_flag & landing<br/>reward += 1.0 if jump_land_flag"]
        
        Reset["Reset Logic:<br/>if is_dead OR event_time < 0.02:<br/>&nbsp;&nbsp;jump_flag = False<br/>&nbsp;&nbsp;jump_land_flag = False"]
    end
    
    Init --> JumpCheck
    JumpCheck --> JumpSuccess
    JumpSuccess --> LandCheck
    LandCheck --> LandSuccess
    LandSuccess --> Reset
    Reset -.->|"next episode"| Init
    
    style JumpSuccess fill:#c8e6c9
    style LandSuccess fill:#a5d6a7
```

**Diagram: RewardCompleteEvent State Machine for Jump Tracking**

This class maintains per-environment boolean flags to award sparse bonuses:
- **+1.0** when the robot achieves sufficient height during the jump window (0.5-1.0s)
- **+1.0** when the robot successfully lands with both wheels in contact after the jump

The flags persist across timesteps until episode reset or event restart, ensuring the bonus is awarded only once per successful jump sequence.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py:163-236]()

---

## Reward Configuration Summary

The complete reward structure combines jump-specific rewards with standard locomotion penalties:

```mermaid
graph TB
    subgraph "Task Rewards weight > 1.0"
        TrackLinVel["track_lin_vel_xy_exp<br/>weight: 2.0<br/>func: track_lin_vel_xy_link_exp"]
        TrackAngVel["track_ang_vel_z_exp<br/>weight: 1.0<br/>func: track_ang_vel_z_link_exp"]
        LinVelZEvent["lin_vel_z_event<br/>weight: 2.5<br/>func: lin_vel_z_event"]
    end
    
    subgraph "Jump-Specific Rewards weight < 1.0"
        PushGround["push_ground_event<br/>weight: 0.05<br/>func: reward_push_ground_event"]
    end
    
    subgraph "Posture Penalties weight < -10.0"
        FlatOrient["flat_orientation_l2<br/>weight: -30.0<br/>func: flat_euler_angle_l2"]
        BaseHeight["base_height<br/>weight: -40.0<br/>func: base_height_adaptive_l2_event"]
        JointDevHip["joint_deviation_hip<br/>weight: -10.0<br/>func: joint_deviation_zero_l1"]
    end
    
    subgraph "Efficiency Penalties weight < -0.01"
        WheelActionZero["wheel_action_zero_event<br/>weight: -0.01<br/>func: wheel_action_zero_event"]
        DofTorques["dof_torques_l2<br/>weight: -5.0e-6<br/>func: joint_torques_l2"]
        DofAcc["dof_acc_l2<br/>weight: -2.5e-7<br/>func: joint_acc_l2"]
        ActionRate["action_rate_l2<br/>weight: -0.01<br/>func: action_rate_l2"]
    end
    
    subgraph "Safety Penalties"
        Termination["termination_penalty<br/>weight: -500.0<br/>func: is_terminated"]
        UndesiredContact["undesired_contacts<br/>weight: -1.0<br/>threshold: 1.0N"]
        JointLimits["dof_pos_limits_*<br/>weight: -1.0 each<br/>hip, shoulder, leg"]
    end
    
    style LinVelZEvent fill:#fff9c4
    style PushGround fill:#fff9c4
```

**Diagram: Reward Term Hierarchy with Weights and Functions**

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:45-143]()

---

## Configuration and Scene Setup

### Observation Modifications

The Track Jump task disables several observation groups used in rough terrain tasks, as the flat terrain environment does not require height scanning or lift mask sensors:

| Observation Group | Disabled Elements | Reason |
|-------------------|-------------------|--------|
| Scene Sensors | `height_scanner`, `base_height_scanner`, `left/right_wheel_height_scanner`, `left/right_mask_sensor` | Flat terrain requires no terrain sensing |
| NoneStackPolicy | `height_scan`, `base_lin_vel`, `base_pos_z`, `current_reward`, `is_contact`, `lift_mask`, `roll_pitch_commands` | Simplified observation space for flat terrain |
| NoneStackCritic | `base_height_scan`, `left/right_wheel_height_scan`, `roll_pitch_commands` | No privileged terrain information needed |

The `base_pos_z` observation is retained with `sensor_cfg = None`, using absolute world-frame height instead of terrain-relative measurements.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:158-185]()

### Command Ranges

| Command | Training Range | Play Range | Unit |
|---------|----------------|------------|------|
| `lin_vel_x` | (-1.5, 1.5) | (-1.0, 1.0) | m/s |
| `lin_vel_y` | (0.0, 0.0) | (0.0, 0.0) | m/s |
| `ang_vel_z` | (-2.5, 2.5) | (-2.5, 2.5) | rad/s |
| `pos_z` | (0.0, 0.0) | (0.0, 0.0) | m |
| `rel_standing_envs` | 0.2 | 0.5 | fraction |
| `resampling_time` | (9.0, 13.0) | (3.0, 8.0) | seconds |

The training configuration uses wider velocity ranges and longer resampling intervals to encourage diverse behaviors, while the play configuration uses narrower ranges and more frequent resampling for demonstration and analysis.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:214-221](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:278-285]()

### Domain Randomization Parameters

The Track Jump task applies aggressive domain randomization to improve sim-to-real transfer:

| Event | Parameter | Training Range | Play Range |
|-------|-----------|----------------|------------|
| `reset_robot_joints` | `position_range` | (-0.1, 0.1) rad | (-0.0, 0.0) rad |
| `push_robot` | `interval_range_s` | (13.0, 15.0) s | (7.5, 8.5) s |
| `push_robot` | `velocity_range.x` | (-1.5, 1.5) m/s | (-0.0, 0.0) m/s |
| `push_robot` | `velocity_range.z` | (-1.0, 0.5) m/s | (-0.0, 0.0) m/s |
| `add_base_mass` | `mass_distribution_params` | (-0.75, 1.5) kg | (-0.75, 1.0) kg |
| `physics_material` | `static_friction_range` | (0.3, 1.2) | (0.3, 1.0) |
| `physics_material` | `dynamic_friction_range` | (0.3, 0.8) | (0.3, 0.8) |
| `reset_base` | `pose_range.yaw` | (-π, π) rad | (0.0, 0.0) rad |
| `reset_base` | `velocity_range.roll/pitch` | (-0.25, 0.25) rad/s | (-0.0, 0.0) rad/s |

Training randomization is disabled in play mode to enable consistent evaluation and video recording.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:188-212](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:252-276]()

### Termination Conditions

The task terminates episodes when:
- **Base Contact**: Any of `base_link`, `.*_hip_link`, `.*_shoulder_link`, or `.*_leg_link` makes contact with the ground
- **Time Out**: Episode length exceeds configured limit (default from parent class)

The termination penalty of -500.0 strongly discourages these failure modes.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:223-229](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:80]()

---

## Task Registration and Usage

The Track Jump task is registered with two variants:

```python
# Training variant
gym.make("Isaac-Velocity-Flat-Flamingo-v1-track-jump")

# Play variant (reduced randomization, visualization enabled)
gym.make("Isaac-Velocity-Flat-Flamingo-Play-v1-track-jump")
```

The configuration classes are:
- **Training**: `FlamingoFlatEnvCfg` extends `LocomotionVelocityFlatEnvCfg`
- **Play**: `FlamingoFlatEnvCfg_PLAY` extends `FlamingoFlatEnvCfg` with modified parameters

For training invocation, see [Training Pipeline](#5.1). For evaluation and analysis, see [Evaluation and Inference](#5.2).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:146-294]()

---

# Page: Height and Orientation Tracking

# Height and Orientation Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip](lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py)

</details>



## Purpose and Scope

This document describes locomotion tasks that extend basic velocity tracking with additional height and orientation control objectives. These tasks enable the robot to simultaneously track linear/angular velocity commands while maintaining specified z-positions or body orientations.

- For basic velocity tracking without height/orientation control, see [Stand and Drive](#4.1.1)
- For event-based jumping behaviors, see [Track Jump](#4.1.2)
- For position-reaching tasks on complex terrain, see [Position Reaching Tasks](#4.2)

Three specialized task variants are covered:
- **track_z**: Tracks commanded base height (z-position) while following velocity commands
- **track_rp**: Tracks commanded roll and pitch orientations while following velocity commands
- **track_yk**: Tracks commanded yaw orientation while following velocity commands

All variants operate on flat terrain and extend the base velocity command structure with additional control dimensions.

---

## Command System Architecture

Height and orientation tracking tasks extend the standard `base_velocity` command with additional command channels. The command system determines both the target velocities and the target height/orientation states.

```mermaid
graph TB
    subgraph "Command Generation"
        BaseVelCmd["UniformVelocityCommand<br/>base_velocity"]
        RollPitchCmd["UniformPositionCommand<br/>roll_pitch"]
        
        BaseVelCmd -->|"lin_vel_x, lin_vel_y"| LinVel["Linear Velocity<br/>Command [m/s]"]
        BaseVelCmd -->|"ang_vel_z"| AngVel["Angular Velocity<br/>Command [rad/s]"]
        BaseVelCmd -->|"pos_z"| PosZ["Height Command<br/>[m]"]
        
        RollPitchCmd -->|"roll, pitch"| RollPitch["Orientation Command<br/>[rad]"]
    end
    
    subgraph "Observation Injection"
        VelObs["velocity_commands<br/>NoneStackPolicy"]
        RPObs["roll_pitch_commands<br/>NoneStackPolicy"]
        
        LinVel --> VelObs
        AngVel --> VelObs
        PosZ --> VelObs
        RollPitch --> RPObs
    end
    
    subgraph "Reward Computation"
        TrackVel["track_lin_vel_xy_exp<br/>track_ang_vel_z_exp"]
        TrackHeight["track_base_height<br/>track_pos_z_exp"]
        TrackRP["track_roll_pitch<br/>track_base_roll_pitch_exp"]
        
        VelObs --> TrackVel
        VelObs --> TrackHeight
        RPObs --> TrackRP
    end
```

**Sources:** 
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:186-192]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:36-46]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

---

## Track Z: Height Tracking Task

The `track_z` task trains the robot to maintain a commanded height above the ground while tracking velocity commands. The height command extends the 4th dimension of `base_velocity` with a target z-position.

### Task Configuration

| Configuration Class | `FlamingoFlatEnvCfg` |
|---------------------|----------------------|
| Base Class | `LocomotionVelocityFlatEnvCfg` |
| Robot Asset | `FLAMINGO_CFG` (rev01_5_2) |
| Terrain Type | Flat plane |
| Primary Objective | Track commanded height while following velocity commands |
| Episode Length | 20 seconds |

**Command Ranges:**

| Command Dimension | Range | Unit | Description |
|-------------------|-------|------|-------------|
| `lin_vel_x` | (-1.5, 1.5) | m/s | Forward/backward velocity |
| `lin_vel_y` | (0.0, 0.0) | m/s | Lateral velocity (disabled) |
| `ang_vel_z` | (-2.5, 2.5) | rad/s | Yaw angular velocity |
| `pos_z` | (0.19972, 0.36288) | m | Target base height above ground |

The height range spans from a crouched position (0.20m) to an extended stance (0.36m), enabling exploration of different locomotion gaits.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:117-201]()

### Reward Structure for Height Tracking

```mermaid
graph LR
    subgraph "Height Rewards"
        TrackHeight["track_base_height<br/>weight: 2.5"]
        TrackHeightFine["track_base_height_fine_grained<br/>weight: 1.25"]
        FlatOrient["flat_orientation_l2<br/>weight: -10.0"]
        
        TrackHeight -->|"track_pos_z_exp<br/>temperature: 8.0"| HeightError["exp(-error² * temp)"]
        TrackHeightFine -->|"track_pos_z_exp<br/>temperature: 32.0"| HeightErrorFine["exp(-error² * temp)"]
        FlatOrient -->|"flat_euler_angle_l2"| OrientError["||roll, pitch||²"]
    end
    
    subgraph "Velocity Rewards"
        TrackLinVel["track_lin_vel_xy_exp<br/>weight: 1.0"]
        TrackAngVel["track_ang_vel_z_exp<br/>weight: 0.75"]
    end
    
    subgraph "Regularization"
        JointDev["joint_deviation<br/>weight: -10.0"]
        TorquesL2["dof_torques_l2<br/>weight: -5.0e-5"]
        ActionRate["action_rate_l2<br/>weight: -0.01"]
    end
```

The height tracking reward uses an **exponential kernel** with two temperature scales:
- **Coarse tracking** (temp=8.0): Provides broad reward basin for initial learning
- **Fine-grained tracking** (temp=32.0): Sharpens precision near target height

**Key Reward Functions:**

| Reward Term | Function | Weight | Purpose |
|-------------|----------|--------|---------|
| `track_base_height` | `track_pos_z_exp` | 2.5 | Primary height tracking with coarse tolerance |
| `track_base_height_fine_grained` | `track_pos_z_exp` | 1.25 | Precision height tracking |
| `flat_orientation_l2` | `flat_euler_angle_l2` | -10.0 | Keep body level (penalize roll/pitch) |
| `joint_deviation` | `joint_deviation_zero_l1` | -10.0 | Prefer neutral hip joint positions |

The `flat_orientation_l2` reward is **stronger** (-10.0 vs -5.0 in stand_drive) because maintaining level orientation is critical when operating at varying heights.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-114]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:149-160]()

### Height Reward Function Implementation

The `track_pos_z_exp` function computes height tracking reward using exponential decay:

```mermaid
graph TD
    GetHeight["Get current base height<br/>asset.data.root_link_pos_w[:, 2]"]
    GetCmd["Get commanded height<br/>command[:, 3]"]
    
    GetHeight --> ComputeError["Compute error<br/>error = (current - commanded)²"]
    GetCmd --> ComputeError
    
    ComputeError --> ExpKernel["Exponential kernel<br/>reward = exp(-error * temperature)"]
    
    Temp8["temperature: 8.0<br/>(coarse)"] -.->|"controls reward sharpness"| ExpKernel
    Temp32["temperature: 32.0<br/>(fine-grained)"] -.->|"controls reward sharpness"| ExpKernel
```

The exponential kernel provides several advantages:
- **Smooth gradient**: No discontinuities for policy gradient estimation
- **Non-zero rewards**: Even distant states receive small positive signal
- **Temperature tuning**: Higher temperature = sharper peak around target

**Mathematical Form:**

$$\text{reward} = \exp(-\text{temperature} \cdot (\text{current\_height} - \text{commanded\_height})^2)$$

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()

### Observation Configuration

Height tracking disables terrain-related observations since the task operates on flat terrain:

| Observation Group | Disabled Observations |
|-------------------|----------------------|
| `none_stack_policy` | `height_scan`, `base_lin_vel`, `base_pos_z`, `is_contact`, `lift_mask`, `event_commands` |
| `none_stack_critic` | `base_height_scan`, `left_wheel_height_scan`, `right_wheel_height_scan`, `event_commands` |

The commanded height (`pos_z`) is included in `velocity_commands` observation, providing the policy with the target height at each timestep.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:141-157]()

---

## Track Roll-Pitch: Orientation Tracking Task

The `track_rp` task trains the robot to maintain commanded roll and pitch orientations while tracking velocity commands. This enables balancing behaviors and dynamic body orientation control.

### Task Configuration

| Configuration Class | `FlamingoFlatEnvCfg` |
|---------------------|----------------------|
| Base Class | `LocomotionVelocityFlatEnvCfg` |
| Robot Asset | `FLAMINGO_CFG` (rev01_5_2) |
| Terrain Type | Flat plane |
| Primary Objective | Track commanded roll/pitch while following velocity commands |
| Episode Length | 20 seconds |

**Command System:**

The task introduces a separate `roll_pitch` command generator:

```python
roll_pitch = mdp.UniformPositionCommandCfg(
    asset_name="robot",
    resampling_time_range=(5.0, 10.0),
    rel_standing_envs=0.2,
    ranges=mdp.UniformPositionCommandCfg.Ranges(
        roll=(-0.45, 0.45), 
        pitch=(-0.5, 0.5)
    ),
)
```

| Command Parameter | Value | Description |
|-------------------|-------|-------------|
| Resampling Time | 5.0 - 10.0 s | How often new orientation commands are generated |
| Roll Range | ±0.45 rad (±25.8°) | Maximum roll angle deviation |
| Pitch Range | ±0.5 rad (±28.6°) | Maximum pitch angle deviation |
| Standing Environments | 20% | Fraction of envs receiving zero orientation command |

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:36-46]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:135-217]()

### Reward Structure for Orientation Tracking

```mermaid
graph TB
    subgraph "Orientation Rewards"
        TrackRP["track_roll_pitch<br/>weight: 2.5<br/>temperature: 6.0"]
        TrackRPFine["track_roll_pitch_fine_grained<br/>weight: 1.25<br/>temperature: 28.0"]
        BaseHeight["base_range_height<br/>weight: -15.0"]
    end
    
    subgraph "Computation Flow"
        GetQuat["Get base quaternion<br/>root_link_quat_w"]
        EulerConvert["euler_xyz_from_quat"]
        MapAngles["Map to [-π, π]"]
        GetCmd["Get roll_pitch command"]
        
        GetQuat --> EulerConvert
        EulerConvert --> MapAngles
        MapAngles --> CompError["Compute norm error"]
        GetCmd --> CompError
        CompError --> ExpReward["exp(-error * temp)"]
    end
    
    subgraph "Velocity Rewards"
        TrackLinVel["track_lin_vel_xy_exp<br/>weight: 1.0"]
        TrackAngVel["track_ang_vel_z_exp<br/>weight: 0.75"]
    end
```

**Key Differences from Height Tracking:**

| Aspect | track_z | track_rp |
|--------|---------|----------|
| Primary Reward | Height tracking | Roll-pitch tracking |
| Orientation Penalty | Flat orientation (-10.0) | None (orientation is the objective) |
| Height Reward | None | Fixed height maintenance (-15.0) |
| Command Resampling | 3-8 seconds | Separate roll-pitch: 5-10 seconds |

The orientation tracking uses similar dual-temperature exponential rewards but targets roll/pitch angles rather than height.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:48-133]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

### Orientation Reward Function Implementation

The `track_base_roll_pitch_exp` function computes orientation tracking reward:

```mermaid
graph TD
    ExtractQuat["Extract quaternion<br/>asset.data.root_link_quat_w"]
    ConvertEuler["Convert to Euler angles<br/>euler_xyz_from_quat(quat)"]
    
    ExtractQuat --> ConvertEuler
    ConvertEuler --> MapRoll["Map roll to [-π, π]<br/>(r + π) % 2π - π"]
    ConvertEuler --> MapPitch["Map pitch to [-π, π]<br/>(p + π) % 2π - π"]
    
    GetCommand["Get roll_pitch command<br/>env.command_manager.get_command"]
    
    MapRoll --> Stack["Stack [roll, pitch]"]
    MapPitch --> Stack
    
    Stack --> ComputeError["Compute error norm<br/>||command - current||²"]
    GetCommand --> ComputeError
    
    ComputeError --> ExpKernel["Exponential kernel<br/>exp(-error * temperature)"]
```

**Angle Mapping:**

Euler angles are mapped from [0, 2π] to [-π, π] to ensure shortest-path error computation. This prevents the policy from learning to rotate the "long way around" when tracking orientation changes.

**Temperature Scaling:**

| Reward Term | Temperature | Behavior |
|-------------|-------------|----------|
| Coarse tracking | 6.0 | Broad reward basin for exploration |
| Fine-grained tracking | 28.0 | Sharp reward peak for precision |

Higher temperature (28.0 vs 32.0 in height tracking) reflects that orientation errors have different physical implications than height errors.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

### Roll-Pitch Command Observation

The `roll_pitch_commands` observation provides the policy with current orientation targets:

```mermaid
graph LR
    RPGenerator["UniformPositionCommand<br/>roll_pitch generator"]
    RPGenerator -->|"resamples every 5-10s"| Commands["roll_pitch_commands<br/>observation [2D]"]
    
    Commands --> Policy["Policy Network<br/>NoneStackPolicy group"]
    Commands --> Critic["Critic Network<br/>NoneStackCritic group"]
    
    Policy --> Actions["Joint actions<br/>hip/shoulder/leg"]
```

The observation is placed in the **NoneStackPolicy** group (not stacked over time) since orientation commands change infrequently compared to proprioceptive state.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:161-174]()

---

## Configuration Comparison

The following table summarizes key configuration differences between height and orientation tracking tasks:

| Configuration | track_z | track_rp | stand_drive (baseline) |
|---------------|---------|----------|------------------------|
| **Command Dimensions** | | | |
| `pos_z` range | (0.19972, 0.36288) m | (0.0, 0.0) m | (0.0, 0.0) m |
| `roll_pitch` command | None | (-0.45, 0.45) / (-0.5, 0.5) rad | None |
| **Primary Tracking Rewards** | | | |
| Height tracking | 2.5 + 1.25 | None | None |
| Orientation tracking | None | 2.5 + 1.25 | None |
| **Posture Rewards** | | | |
| Flat orientation | -10.0 | None (conflicting) | -5.0 |
| Base height | None | -15.0 (fixed target) | -25.0 (adaptive) |
| **Regularization** | | | |
| Joint deviation | -10.0 | -5.0 | -1.0 (hip), -0.5 (shoulder) |
| Shoulder align | -0.5 | -0.1 | -0.2 |
| Leg align | -0.5 | -0.1 | -0.1 |
| **Command Resampling** | | | |
| Velocity commands | 3-8 s | 3-8 s | 6-8 s |
| Special commands | N/A | 5-10 s (roll_pitch) | N/A |

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-114]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:48-133]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:34-126]()

---

## Task Registration and Usage

Both height and orientation tracking tasks are registered with Isaac Lab's gym interface:

| Task Name Pattern | Example | Command |
|-------------------|---------|---------|
| Height tracking | `Isaac-Velocity-Flat-Flamingo-track-z-v0` | Track commanded base height |
| Orientation tracking | `Isaac-Velocity-Flat-Flamingo-track-rp-v0` | Track commanded roll/pitch angles |

**Training Example:**

```bash
# Train height tracking task
python scripts/rsl_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-track-z-v0 \
    --num_envs 4096 \
    --max_iterations 25000

# Train orientation tracking task  
python scripts/rsl_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-track-rp-v0 \
    --num_envs 4096 \
    --max_iterations 25000
```

**Play Mode (Evaluation):**

Both tasks provide `_PLAY` configuration variants that:
- Disable observation corruption (`enable_corruption = False`)
- Reduce domain randomization ranges
- Enable debug visualization
- Use smaller environment counts for rendering

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:204-264]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:220-281]()

---

## Implementation Notes

### Exponential Reward Kernel Behavior

The exponential kernel `exp(-error² * temperature)` provides several desirable properties for continuous control:

```mermaid
graph LR
    ZeroError["error = 0<br/>reward = 1.0"]
    SmallError["small error<br/>reward ≈ 0.8-0.95"]
    LargeError["large error<br/>reward ≈ 0.01-0.1"]
    
    ZeroError -->|"perfect tracking"| MaxReward["Maximum reward"]
    SmallError -->|"acceptable tracking"| ModerateReward["Moderate reward"]
    LargeError -->|"poor tracking"| MinReward["Minimal reward"]
    
    Temperature["Temperature parameter"] -.->|"controls steepness"| SmallError
```

**Advantages over L2 penalties:**
- Always positive (useful for PPO value estimation)
- Smooth gradients everywhere
- Non-zero reward at all states (exploration incentive)
- Tunable via temperature parameter

### Observation Group Assignment

Height and orientation commands are placed in different observation groups based on their update frequency:

| Observation Type | Update Frequency | Group | Reason |
|------------------|------------------|-------|--------|
| `velocity_commands` (including `pos_z`) | 3-8 seconds | NoneStackPolicy | Commands change slowly |
| `roll_pitch_commands` | 5-10 seconds | NoneStackPolicy | Separate resampling rate |
| Joint states | Every timestep | StackPolicy | High-frequency proprioception |

This design prevents stacking slowly-changing commands, which would waste observation space without providing temporal information.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:141-157]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:161-174]()

---

# Page: Position Reaching Tasks

# Position Reaching Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py)

</details>



## Purpose and Scope

Position Reaching Tasks train the Flamingo robot to navigate to goal positions on challenging terrains, particularly stairs. Unlike velocity tracking tasks (see [4.1](#4.1)) where the robot tracks commanded velocities, position tasks require the robot to reach specific 2D target poses (x, y, heading) while adapting to terrain elevation changes. The primary application is stair climbing, where the robot must lift its feet to appropriate heights while maintaining balance and making forward progress toward goal positions.

This document covers:
- The `TerrainBasedPose2dCommand` command generation system
- Position-specific reward functions for tracking, orientation alignment, and gait adaptation
- Trajectory-based rewards using inverse kinematics and spline interpolation
- Stair terrain configuration and flat patch sampling
- Environment setup for position tasks on rough terrain

For humanoid locomotion tasks, see [4.3](#4.3). For general environment system architecture, see [3](#3).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:1-438]()

---

## Position Command System

### TerrainBasedPose2dCommand

Position tasks use the `TerrainBasedPose2dCommand` to generate target poses on the terrain surface. Unlike velocity commands that provide continuous velocity setpoints, pose commands specify discrete goal positions that the robot must navigate toward.

```mermaid
graph TB
    subgraph "Command Generation"
        TerrainBasedPose2d["TerrainBasedPose2dCommandCfg<br/>asset_name: robot<br/>simple_heading: True<br/>resampling_time_range: (10, 20)"]
        
        FlatPatch["FlatPatchSamplingCfg<br/>target patches<br/>num_patches: 5<br/>patch_radius: 0.2<br/>max_height_diff: 0.15"]
        
        Terrain["TerrainImporter<br/>ROUGH_TERRAINS_CFG<br/>HfPyramidStairsTerrainCfg"]
    end
    
    subgraph "Command Data Structure"
        PoseCmd["pose_command buffer<br/>[B, 4]<br/>[:, 0:2] → goal_vec_b (x,y in base frame)<br/>[:, 3] → heading_b (yaw error)"]
    end
    
    subgraph "Observation Integration"
        NoneStackPolicy["NoneStackPolicyCfg.pose_commands<br/>ObsTerm(func=generated_commands)"]
        
        NoneStackCritic["NoneStackCriticCfg.pose_commands<br/>privileged observation"]
    end
    
    TerrainBasedPose2d --> FlatPatch
    Terrain --> FlatPatch
    FlatPatch --> PoseCmd
    
    PoseCmd --> NoneStackPolicy
    PoseCmd --> NoneStackCritic
    
    NoneStackPolicy --> PolicyNet["Policy Network<br/>Actor"]
    NoneStackCritic --> ValueNet["Value Network<br/>Critic"]
```

**Command Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `asset_name` | `"robot"` | Asset to track commands |
| `simple_heading` | `True` | Use simplified heading computation |
| `resampling_time_range` | `(10.0, 20.0)` | Time between new goal generation |
| `heading` range | `(-π, π)` | Random heading offset range |
| `debug_vis` | `True` | Visualize target poses |

The command manager samples goal positions from flat patches on the terrain surface, ensuring the robot can physically reach the target without being placed on steep slopes or obstacles.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:100-112](), [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:43-51]()

---

## Position Tracking Rewards

### Core Tracking Functions

Position tracking rewards measure the distance between the robot's current position and the commanded goal position, using exponential kernels to provide smooth gradients.

```mermaid
graph LR
    subgraph "Position Error Computation"
        Command["pose_command buffer<br/>goal_vec_b [B, 2]"]
        Robot["robot.root_pos_w<br/>current position"]
        
        Distance["distance = norm(goal_vec_b / scaler)"]
    end
    
    subgraph "Reward Functions"
        TrackXY["track_pos_xy_exp<br/>temperature: 4.0<br/>scaler: 2.5<br/>weight: 3.0"]
        
        TrackXYFine["track_pos_xy_exp<br/>temperature: 2.0<br/>scaler: 2.5<br/>weight: 1.5"]
        
        TrackXYZ["track_pos_xyz_exp<br/>includes z-axis"]
        
        TanhVariant["position_command_error_tanh<br/>1 - tanh(distance / std)"]
    end
    
    Command --> Distance
    Robot --> Distance
    
    Distance --> TrackXY
    Distance --> TrackXYFine
    Distance --> TrackXYZ
    Distance --> TanhVariant
    
    TrackXY --> TotalReward["Weighted Sum<br/>Total Reward"]
    TrackXYFine --> TotalReward
```

**Key Reward Terms:**

| Function | Formula | Weight | Purpose |
|----------|---------|--------|---------|
| `track_pos_xy_exp` | `exp(-temperature * norm(goal_vec_b / scaler))` | 3.0 | Coarse position tracking |
| `track_pos_xy_exp` (fine) | `exp(-temperature * norm(goal_vec_b / scaler))` | 1.5 | Fine-grained position tracking |
| `position_command_error_tanh` | `1 - tanh(distance / std)` | Variable | Tanh kernel variant |

The dual reward structure uses two different temperature parameters (4.0 and 2.0) to balance coarse convergence toward the goal with fine-grained precision near the target.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-46](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:44-53]()

### Orientation Alignment

The robot must align its heading with the direction to the target position, encouraging efficient navigation paths.

```mermaid
graph TB
    subgraph "Heading Computation"
        GoalVec["goal_vec_b [B, 2]<br/>target in base frame"]
        
        DesiredHeading["desired_heading<br/>atan2(goal_y, goal_x)"]
        
        CurrentHeading["base frame heading = 0<br/>heading_error = desired_heading"]
    end
    
    subgraph "Alignment Rewards"
        FaceTarget["face_target_alignment<br/>tanh(cos(heading_error))<br/>weight: 0.5"]
        
        SmoothAngVel["reward_smoothing_ang_vel_z_exp<br/>desired_ang_vel = stiffness * target_heading<br/>exp(-temperature * (ang_vel_z - desired)**2)<br/>weight: 1.5"]
    end
    
    GoalVec --> DesiredHeading
    DesiredHeading --> CurrentHeading
    
    CurrentHeading --> FaceTarget
    CurrentHeading --> SmoothAngVel
    
    FaceTarget --> AlignReward["Orientation<br/>Reward"]
    SmoothAngVel --> AlignReward
```

**Orientation Reward Functions:**

- **`face_target_alignment`** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:124-140](): Computes heading error in base frame and rewards cosine similarity, encouraging the robot to point toward the goal. Uses `tanh` to sharpen the reward signal.

- **`reward_smoothing_ang_vel_z_exp`** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:48-72](): Computes desired angular velocity proportional to heading error (stiffness × target_heading) and rewards matching this desired velocity, penalizing over-rotation while allowing necessary turns.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:59-73]()

### Velocity Smoothing

Position tasks include velocity smoothing rewards that adapt the desired speed based on distance to the goal, preventing the robot from overshooting or moving too aggressively when near the target.

```mermaid
graph TB
    subgraph "Distance-Based Speed Scaling"
        GoalDist["dist = norm(goal_vec_b)"]
        
        DesiredSpeed["desired_speed = max_vel * tanh(dist / tau)<br/>max_vel: 0.75 m/s<br/>tau: 0.5"]
        
        ActualSpeed["actual_speed = norm(root_lin_vel_b)"]
    end
    
    subgraph "Velocity Reward"
        SpeedError["diff = (actual_speed - desired_speed)²"]
        
        Reward["reward = exp(-temperature * diff)<br/>temperature: 4.0"]
    end
    
    GoalDist --> DesiredSpeed
    ActualSpeed --> SpeedError
    DesiredSpeed --> SpeedError
    SpeedError --> Reward
```

The `tanh(dist / tau)` scaling function creates smooth speed profiles:
- Far from goal (dist >> tau): desired_speed ≈ max_vel (0.75 m/s)
- Near goal (dist << tau): desired_speed ≈ (max_vel / tau) × dist (linear)
- At goal (dist = 0): desired_speed = 0

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:74-84]()

---

## Gait and Foot Placement Rewards

### Lift Mask Integration

Position tasks use lift mask sensors to detect obstacles and trigger appropriate stepping behavior. The lift masks activate when the robot approaches stairs or obstacles, signaling the need to lift feet.

```mermaid
graph TB
    subgraph "Sensor System"
        LeftMask["left_mask_sensor<br/>LiftMask<br/>gradient_threshold: 0.03"]
        
        RightMask["right_mask_sensor<br/>LiftMask<br/>gradient_threshold: 0.03"]
        
        ContactSensor["contact_forces<br/>ContactSensor<br/>track_air_time: True<br/>history_length: 3"]
        
        HeightSensor["height_scanner<br/>RayCaster<br/>GridPattern 1.0×0.6"]
    end
    
    subgraph "Gait Rewards"
        AirTime["feet_air_time_lift_mask<br/>reward = min(in_mode_time) * lift_mask_bonus<br/>threshold: 0.2s"]
        
        FootClearance["foot_clearance_lift_mask<br/>dynamic_target_height = 0.3 + sensor_height<br/>reward *= lift_mask"]
        
        LiftFoot["lift_foot_reward_exp<br/>target_foot_height = max(ray_hits) + wheel_height<br/>exp(-temperature * error)"]
    end
    
    LeftMask --> AirTime
    RightMask --> AirTime
    ContactSensor --> AirTime
    
    HeightSensor --> FootClearance
    LeftMask --> FootClearance
    RightMask --> FootClearance
    
    HeightSensor --> LiftFoot
    
    AirTime --> GaitReward["Total Gait<br/>Reward"]
    FootClearance --> GaitReward
    LiftFoot --> GaitReward
```

**Gait Reward Functions:**

| Function | Key Parameters | Purpose |
|----------|----------------|---------|
| `feet_air_time_lift_mask` | threshold: 0.2 | Reward alternating stance with lift mask amplification |
| `foot_clearance_lift_mask` | target_height: 0.3 | Match foot height to dynamic terrain height |
| `lift_foot_reward_exp` | wheel_height: 0.118 | Lift feet to appropriate height for obstacles |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:234-270](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:508-564](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:155-191]()

---

## Trajectory-Based Rewards

### Trajectory_reward Class

The `Trajectory_reward` class implements a stateful reward term that computes desired joint angles using inverse kinematics and cubic Hermite spline interpolation. This provides a reference trajectory for the robot's legs during stepping motions.

```mermaid
graph TB
    subgraph "Trajectory Generation"
        StartPoint["start_point<br/>left: [-0.1, l_1, -0.35]<br/>right: [0.01, -l_1, -0.35]"]
        
        EndPoint["end_point<br/>left: [0.01, l_1, -0.35]<br/>right: [-0.1, -l_1, -0.35]"]
        
        Velocities["start_vel1, end_vel1<br/>start_vel2, end_vel2<br/>define trajectory shape"]
        
        TimeParam["t = episode_length * dt<br/>t_normalized = t / T mod 2T<br/>T = 1.0s period"]
    end
    
    subgraph "Spline Interpolation"
        Hermite["cubic_hermite_spline<br/>P(t) = h00*A + h10*U + h01*D + h11*V<br/>h00 = 2t³ - 3t² + 1<br/>h10 = t³ - 2t² + t<br/>h01 = -2t³ + 3t²<br/>h11 = t³ - t²"]
        
        LeftP["left_P [B, 3]<br/>left foot position"]
        
        RightP["right_P [B, 3]<br/>right foot position"]
    end
    
    subgraph "Inverse Kinematics"
        IK["IK_3dof_leg(x, y, z, is_left)<br/>1. z-y plane: solve theta_1<br/>2. x-z' plane: solve theta_2, theta_3<br/>3. compensate init: theta_2 -= π/4, theta_3 += π/2"]
        
        TargetJoints["left_target_joint_pos [B, 3]<br/>right_target_joint_pos [B, 3]<br/>[theta_1, theta_2, theta_3]"]
    end
    
    subgraph "Reward Computation"
        JointError["error = (current_joint_pos - target)²<br/>left_reward = right_lift_mask * exp(-sum(error) / 0.25²)<br/>right_reward = left_lift_mask * exp(-sum(error) / 0.25²)"]
    end
    
    StartPoint --> Hermite
    EndPoint --> Hermite
    Velocities --> Hermite
    TimeParam --> Hermite
    
    Hermite --> LeftP
    Hermite --> RightP
    
    LeftP --> IK
    RightP --> IK
    
    IK --> TargetJoints
    TargetJoints --> JointError
```

**Class Structure:**

The `Trajectory_reward` class extends `ManagerTermBase` and maintains state across timesteps:

- **Geometric Parameters** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:589-600]():
  - Joint offsets from base coordinate frame
  - Link lengths: `l_1`, `l_2`, `l_3`, `l_4`
  - Derived from Flamingo URDF kinematics

- **Trajectory Endpoints** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:602-622]():
  - Absolute foot positions in base frame
  - Velocity vectors for smooth transitions
  - Alternating left/right swing patterns

- **IK Solver** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:764-815]():
  - Two-stage solution: z-y plane (hip joint), then x-z' plane (shoulder/leg joints)
  - Uses `arcsin`, `arctan2`, and `arccos` for geometric solution
  - Handles left/right leg symmetry with `is_left` flag

**Cubic Hermite Spline:**

The spline interpolation [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:713-742]() ensures smooth foot trajectories:

```
P(t) = h₀₀(t)A + h₁₀(t)U + h₀₁(t)D + h₁₁(t)V

where:
  A, D = start/end points
  U, V = start/end velocities (tangent vectors)
  h₀₀, h₁₀, h₀₁, h₁₁ = Hermite basis functions
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:566-815]()

---

## Stair Climbing Configuration

### Terrain Setup

The stair climbing task uses `HfPyramidStairsTerrainCfg` with inverted pyramids, creating descending and ascending stair patterns.

```mermaid
graph TB
    subgraph "Terrain Generator"
        TerrainGen["TerrainGeneratorCfg<br/>size: (10.0, 10.0)<br/>border_width: 7.5<br/>num_rows: 20<br/>num_cols: 10"]
        
        StairConfig["HfPyramidStairsTerrainCfg<br/>inverted: True<br/>proportion: 0.9<br/>step_height_range: (0.01, 0.18)<br/>step_width: 0.4<br/>platform_width: 2.5<br/>border_width: 1.0"]
        
        Difficulty["difficulty_range: (0.01, 0.7)<br/>vertical_scale: 0.005<br/>horizontal_scale: 0.1"]
    end
    
    subgraph "Flat Patch Sampling"
        RootSpawn["root_spawn patches<br/>num_patches: 5<br/>patch_radius: 0.2<br/>range: (-1, 1) xyz<br/>max_height_diff: 0.15"]
        
        TargetSpawn["target patches<br/>num_patches: 5<br/>patch_radius: 0.2<br/>range: (-5, 5) xy, (0, 1) z<br/>max_height_diff: 0.15"]
    end
    
    subgraph "Curriculum Learning"
        TerrainLevels["terrain_levels_vel<br/>max_init_terrain_level: 5<br/>curriculum: True"]
    end
    
    TerrainGen --> StairConfig
    StairConfig --> RootSpawn
    StairConfig --> TargetSpawn
    
    RootSpawn --> InitPose["Robot Initial<br/>Pose"]
    TargetSpawn --> GoalPose["Command<br/>Goal Pose"]
    
    TerrainLevels --> StairConfig
```

**Terrain Parameters:**

| Parameter | Value | Description |
|-----------|-------|-------------|
| `inverted` | `True` | Creates pyramid stairs (ascending/descending) |
| `step_height_range` | `(0.01, 0.18)` | Minimum to maximum stair height (meters) |
| `step_width` | `0.4` | Depth of each step (meters) |
| `platform_width` | `2.5` | Width of flat platforms between stairs (meters) |
| `difficulty_range` | `(0.01, 0.7)` | Curriculum from easy to hard terrain |

**Flat Patch Sampling:**

The terrain generator ensures both the robot spawn location and target goal positions are on flat, navigable patches:

- **Root Spawn Patches** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:35-42](): 5 patches within 1m of origin, max 0.15m height variation
- **Target Patches** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:43-51](): 5 patches distributed across terrain, elevated up to 1m

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:13-54]()

### Reward Composition

The stair climbing task combines position tracking, orientation, gait, and base posture rewards.

| Reward Term | Weight | Function | Purpose |
|-------------|--------|----------|---------|
| **Position Tracking** | | | |
| `position_tracking` | 3.0 | `track_pos_xy_exp` (T=4.0) | Coarse goal convergence |
| `position_tracking_fine_grained` | 1.5 | `track_pos_xy_exp` (T=2.0) | Fine-grained precision |
| `reward_align_target` | 0.5 | `face_target_alignment` | Orient toward goal |
| `reward_smoothing_ang_vel_z_exp` | 1.5 | Angular velocity smoothing | Smooth turning |
| **Base Penalties** | | | |
| `termination_penalty` | -50.0 | `is_terminated` | Discourage failures |
| `lin_vel_z_l2` | -0.25 | Vertical velocity penalty | Reduce bouncing |
| `ang_vel_xy_l2` | -0.05 | Roll/pitch velocity penalty | Stable orientation |
| `flat_orientation_l2` | -5.0 | `flat_euler_angle_l2` | Maintain upright posture |
| `base_height` | -25.0 | `base_height_adaptive_l2` | Track target height (0.36288m) |
| **Joint Penalties** | | | |
| `joint_deviation` | -1.0 | Hip joint deviation from zero | Centered hip joints |
| `dof_pos_limits_hip/shoulder/leg` | -1.0 × 3 | Joint limit penalties | Stay within safe ranges |
| `undesired_contacts` | -1.0 | Shoulder/leg contact penalty | Avoid collisions |
| `joint_applied_torque_limits` | -0.025 | Torque limit penalty | Prevent actuator saturation |
| `shoulder_align_l1` | -0.1 | Left/right shoulder alignment | Symmetric posture |
| **Efficiency** | | | |
| `joint_torques_l2` | -5.0e-8 | Hip/shoulder/leg torques | Minimize effort |
| `wheel_torques_l2` | -5.0e-7 | Wheel torques | Efficient locomotion |
| `dof_acc_l2` | -2.5e-7 | Joint acceleration penalty | Smooth motion |
| `action_rate_l2` | -0.01 | Action change rate | Stable control |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158]()

---

## Environment Configuration

### Scene and Sensors

The position rough environment configures the scene with terrain, robot, and sensor suite.

```mermaid
graph TB
    subgraph "Scene Configuration - MySceneCfg"
        Terrain["terrain<br/>TerrainImporterCfg<br/>terrain_type: generator<br/>ROUGH_TERRAINS_CFG<br/>max_init_terrain_level: 5"]
        
        Robot["robot<br/>ArticulationCfg<br/>FLAMINGO_CFG<br/>prim_path: {ENV_REGEX_NS}/Robot"]
        
        HeightScanner["height_scanner<br/>RayCasterCfg<br/>GridPattern: 1.0×0.6<br/>resolution: 0.07<br/>offset: (0, 0, 20)<br/>attach_yaw_only: True<br/>update_period: 0.1s (10 Hz)"]
        
        ContactForces["contact_forces<br/>ContactSensorCfg<br/>history_length: 3<br/>track_air_time: True<br/>update_period: 0.005s"]
        
        Lighting["light + sky_light<br/>DistantLightCfg + DomeLightCfg<br/>color, intensity"]
    end
    
    subgraph "Physics Configuration"
        SimDt["sim.dt: 0.005s (200 Hz)<br/>decimation: 4<br/>control_dt: 0.02s (50 Hz)"]
        
        PhysMat["physics_material<br/>static_friction: 1.0<br/>dynamic_friction: 1.0<br/>friction_combine_mode: multiply"]
    end
    
    subgraph "Environment Settings"
        NumEnvs["num_envs: 4096<br/>env_spacing: 0.0<br/>episode_length_s: 20.0"]
    end
    
    Terrain --> Robot
    Terrain --> PhysMat
    
    Robot --> HeightScanner
    Robot --> ContactForces
    
    SimDt --> HeightScanner
    SimDt --> ContactForces
```

**Key Configuration Values:**

- **Terrain:** `ROUGH_TERRAINS_CFG` with pyramid stairs, curriculum-enabled
- **Sensors:** Height scanner at 10 Hz, contact sensor at 200 Hz
- **Control:** 50 Hz policy execution (4× decimation)
- **Episodes:** 20 seconds = 1000 control steps

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:43-93](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:412-437]()

### Actions and Observations

The action and observation spaces match the velocity task structure (see [3.2](#3.2) for details).

**Actions** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:114-141]():
- `hip_joint_pos`: Hip joints, scale 0.6
- `shoudler_leg_joint_pos`: Shoulder/leg joints, scale 1.0
- `wheel_vel`: Wheel velocity, scale 20.0

**Observations** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:144-248]():
- **StackPolicy (30-dim):** joint_pos (6), joint_vel (8), base_ang_vel (3), projected_gravity (3), actions (8), base_lin_vel (3)
- **NoneStackPolicy:** pose_commands (4), height_scan (variable)
- **StackCritic:** Same as StackPolicy but clean (no noise)
- **NoneStackCritic:** pose_commands, height_scan, contact_forces, feet_air_time

### Domain Randomization

Position tasks use extensive domain randomization to enable sim-to-real transfer.

| Event | Mode | Parameters |
|-------|------|------------|
| `physics_material` | startup | Static friction: (0.8, 1.0), dynamic friction: (0.6, 0.8) |
| `randomize_joint_actuator_gains` | startup | Hip/shoulder stiffness/damping: (0.7, 1.3), log_uniform |
| `randomize_leg_joint_actuator_gains` | startup | Leg stiffness/damping: (0.8, 1.3), log_uniform |
| `randomize_wheel_actuator_gains` | startup | Wheel stiffness/damping: (0.7, 1.3), log_uniform |
| `randomize_com_positions` | startup | COM offset: (-0.05, -0.02) meters |
| `add_base_mass` | startup | Mass variation: (-2.5, 2.5) kg |
| `reset_base` | reset | Pose: ±0.5m xy, ±π yaw; velocity: ±0.5 m/s, ±0.5 rad/s |
| `reset_robot_joints` | reset | Joint position: (-0.0, 0.0) rad, velocity: 0.0 |
| `push_robot` | interval | Velocity impulse: ±0.5 m/s xyz every 10-15 seconds |

**Play Configuration:**

The `FlamingoRoughEnvCfg_PLAY` variant [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:220-277]() reduces randomization for evaluation:
- Fewer environments: 100
- No push disturbances
- Reduced mass variation: (-0.75, 1.0) kg
- Higher friction: (0.6, 1.0) static
- Disabled observation noise

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:251-365](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:182-216]()

---

# Page: Humanoid Locomotion Tasks

# Humanoid Locomotion Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py)

</details>



## Purpose and Scope

This page documents the humanoid bipedal locomotion tasks implemented in the lab.flamingo extension. These tasks train humanoid robots (rev.2.1.0) to perform rough terrain velocity tracking using bipedal gaits. Unlike the Flamingo robot's hybrid wheeled-legged locomotion (see [Velocity Tracking Tasks](#4.1)), humanoid tasks focus on walking gaits with explicit foot contact patterns, feet slide penalties, and arm stabilization.

For information about the humanoid robot asset and morphology, see [Humanoid Robot](#2.2). For the base environment system architecture, see [Environment Configuration Classes](#3.1).

## Environment Configuration Architecture

The humanoid locomotion task is implemented through a configuration hierarchy that inherits from the base velocity tracking environment and specializes it for bipedal locomotion on rough terrain.

```mermaid
graph TB
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>Isaac Lab Base"]
    
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>Base velocity tracking<br/>rough terrain"]
    
    HumanoidRoughEnvCfg["HumanoidRoughEnvCfg<br/>Humanoid-specific config<br/>bipedal gait"]
    
    HumanoidRoughEnvCfg_PLAY["HumanoidRoughEnvCfg_PLAY<br/>Evaluation config<br/>reduced randomization"]
    
    HumanoidRewardsCfg["HumanoidRewardsCfg<br/>Bipedal reward terms"]
    
    HUMANOID_CFG["HUMANOID_CFG<br/>Robot asset rev.2.1.0<br/>torso + arms + legs"]
    
    ROUGH_TERRAINS_CFG["ROUGH_TERRAINS_CFG<br/>Procedural terrain<br/>with curriculum"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    LocomotionVelocityRoughEnvCfg --> HumanoidRoughEnvCfg
    HumanoidRoughEnvCfg --> HumanoidRoughEnvCfg_PLAY
    
    HumanoidRewardsCfg --> HumanoidRoughEnvCfg
    HUMANOID_CFG --> HumanoidRoughEnvCfg
    ROUGH_TERRAINS_CFG --> LocomotionVelocityRoughEnvCfg
    
    style HumanoidRoughEnvCfg fill:#e3f2fd
    style HumanoidRewardsCfg fill:#ffccbc
```

**Configuration Hierarchy**

The `HumanoidRoughEnvCfg` class [rough_env_stand_walk_cfg.py:104-153]() extends `LocomotionVelocityRoughEnvCfg` [velocity_env_cfg.py:365-412]() with humanoid-specific modifications:

| Configuration Aspect | Base Environment | Humanoid Environment |
|---------------------|------------------|---------------------|
| **Robot Asset** | `MISSING` (defined in task) | `HUMANOID_CFG` torso_link base |
| **Contact Bodies** | Task-specific | `torso_link`, `pelvis_link` for termination |
| **Actuated Joints** | Task-specific | Hip yaw/roll/pitch, knee, ankle pitch/roll, shoulder pitch/roll/yaw, elbow pitch/yaw, torso |
| **Terrain** | ROUGH_TERRAINS_CFG | Same, with curriculum enabled |
| **Base Mass Range** | Task-specific | -0.75 to 2.0 kg on `torso_link` |
| **Command Ranges** | Generic | lin_vel_x: (0.0, 1.0), ang_vel_z: (-1.0, 1.0) |

**Sources:** [rough_env_stand_walk_cfg.py:104-153](), [velocity_env_cfg.py:365-412]()

## Scene Configuration

The humanoid task uses specialized scene setup for bipedal locomotion:

```mermaid
graph LR
    subgraph "Scene Assets"
        Robot["HUMANOID_CFG<br/>prim_path: {ENV_REGEX_NS}/Robot<br/>torso_link base<br/>arms + legs + torso joints"]
        
        Terrain["ROUGH_TERRAINS_CFG<br/>procedural terrain<br/>curriculum enabled<br/>5 difficulty levels"]
    end
    
    subgraph "Sensors"
        HeightScanner["height_scanner<br/>RayCasterCfg<br/>torso_link offset<br/>0.8x0.8m scan area"]
        
        ContactForces["contact_forces<br/>ContactSensorCfg<br/>.*_ankle_roll_link<br/>history_length: 3<br/>track_air_time: True"]
    end
    
    subgraph "Observations"
        StackPolicy["StackPolicy<br/>joint_pos/vel<br/>base_ang_vel<br/>projected_gravity<br/>actions"]
        
        NoneStackPolicy["NoneStackPolicy<br/>velocity_commands<br/>height_scan<br/>base_lin_vel x/y/z"]
    end
    
    Robot --> StackPolicy
    ContactForces --> NoneStackPolicy
    HeightScanner --> NoneStackPolicy
```

**Robot Configuration**

The `HUMANOID_CFG` asset [rough_env_stand_walk_cfg.py:112]() is instantiated with path `{ENV_REGEX_NS}/Robot` and defines:
- **Base Link**: `torso_link` serves as the root articulation
- **Leg Joints**: `left/right_hip_yaw_joint`, `hip_roll_joint`, `hip_pitch_joint`, `knee_joint`, `ankle_pitch_joint`, `ankle_roll_joint`
- **Arm Joints**: `left/right_shoulder_pitch_joint`, `shoulder_roll_joint`, `shoulder_yaw_joint`, `elbow_pitch_joint`, `elbow_yaw_joint`
- **Torso Joint**: `torso_joint` for upper body rotation

**Contact Sensing**

The `contact_forces` sensor [velocity_env_cfg.py:74]() tracks contact on all robot links with 3-frame history. For humanoid tasks, critical contact points are `.*_ankle_roll_link` bodies used for feet contact detection [rough_env_stand_walk_cfg.py:36-38]().

**Sources:** [rough_env_stand_walk_cfg.py:112](), [velocity_env_cfg.py:66-74](), [velocity_env_cfg.py:41-89]()

## Bipedal Reward System

The `HumanoidRewardsCfg` class [rough_env_stand_walk_cfg.py:22-101]() defines a specialized reward structure for bipedal locomotion that differs significantly from wheeled-legged robots.

```mermaid
graph TB
    subgraph "Velocity Tracking Rewards"
        track_lin["track_lin_vel_xy_exp<br/>func: track_lin_vel_xy_yaw_frame_exp<br/>weight: 2.0<br/>std: 0.5"]
        
        track_ang["track_ang_vel_z_exp<br/>func: track_ang_vel_z_world_exp<br/>weight: 1.0<br/>std: 0.5"]
    end
    
    subgraph "Gait Rewards"
        feet_air["feet_air_time<br/>func: feet_air_time_positive_biped<br/>weight: 1.0<br/>threshold: 0.4s<br/>sensor: .*_ankle_roll_link"]
        
        feet_slide["feet_slide<br/>func: feet_slide<br/>weight: -0.4<br/>penalize sliding contact"]
    end
    
    subgraph "Posture Rewards"
        flat_orient["flat_orientation_l2<br/>weight: -5.0<br/>maintain upright"]
        
        ang_vel["ang_vel_xy_l2<br/>weight: -0.05<br/>stabilize roll/pitch"]
        
        joint_dev_hip["joint_deviation_hip<br/>weight: -0.15<br/>hip_roll_joint"]
        
        joint_dev_arms["joint_deviation_arms<br/>weight: -0.15<br/>shoulder/elbow joints"]
        
        joint_dev_torso["joint_deviation_torso<br/>weight: -0.1<br/>torso_joint"]
    end
    
    subgraph "Safety and Efficiency"
        termination["termination_penalty<br/>weight: -200.0<br/>episode failure"]
        
        dof_limits["dof_pos_limits<br/>weight: -1.0<br/>hip/ankle joints"]
        
        dof_acc["dof_acc_l2<br/>weight: -1.5e-7<br/>hip/knee joints"]
        
        action_rate["action_rate_l2<br/>weight: -0.01<br/>smooth actions"]
    end
```

### Velocity Tracking

| Reward Term | Function | Weight | Description |
|------------|----------|--------|-------------|
| `track_lin_vel_xy_exp` | `track_lin_vel_xy_yaw_frame_exp` | 2.0 | Exponential kernel for tracking linear velocity in yaw frame [rough_env_stand_walk_cfg.py:24-28]() |
| `track_ang_vel_z_exp` | `track_ang_vel_z_world_exp` | 1.0 | Exponential kernel for angular velocity tracking [rough_env_stand_walk_cfg.py:29-31]() |

These reward functions differ from standard Flamingo rewards by using custom tracking functions (`track_lin_vel_xy_yaw_frame_exp`, `track_ang_vel_z_world_exp`) from `mdp_walk` module [rough_env_stand_walk_cfg.py:12]().

### Bipedal Gait Rewards

**Feet Air Time** [rough_env_stand_walk_cfg.py:40-48](): Uses `feet_air_time_positive_biped` function to encourage proper stepping behavior with minimum air time threshold of 0.4 seconds. This rewards alternating foot contact patterns essential for bipedal walking.

**Feet Slide Penalty** [rough_env_stand_walk_cfg.py:32-39](): Penalizes sliding contact forces on `.*_ankle_roll_link` bodies. Weight of -0.4 strongly discourages foot slippage during contact phase, which is critical for stable bipedal locomotion on rough terrain.

### Posture and Joint Deviation

The humanoid task applies joint deviation penalties to non-locomotion joints to maintain natural posture:

| Joint Group | Joints | Weight | Purpose |
|------------|--------|--------|---------|
| Hip Roll | `.*_hip_roll_joint` | -0.15 | Prevent excessive lateral hip motion [rough_env_stand_walk_cfg.py:62-66]() |
| Arms | shoulder pitch/roll/yaw, elbow pitch/yaw | -0.15 | Keep arms near default position [rough_env_stand_walk_cfg.py:67-82]() |
| Torso | `torso_joint` | -0.1 | Minimize upper body rotation [rough_env_stand_walk_cfg.py:83-87]() |

The `flat_orientation_l2` reward [rough_env_stand_walk_cfg.py:96]() with weight -5.0 maintains upright posture, critical for bipedal stability.

### Safety and Efficiency

- **Termination Penalty** [rough_env_stand_walk_cfg.py:49](): -200.0 weight discourages early termination from illegal contacts or falls
- **Joint Position Limits** [rough_env_stand_walk_cfg.py:55-59](): Penalizes approaching joint limits on hip yaw/roll and ankle pitch/roll joints
- **Acceleration Smoothness** [rough_env_stand_walk_cfg.py:99](): Weight -1.5e-7 on hip and knee joint accelerations for smooth motion
- **Action Rate** [rough_env_stand_walk_cfg.py:100](): Weight -0.01 penalizes rapid action changes

**Sources:** [rough_env_stand_walk_cfg.py:22-101]()

## Observation and Action Spaces

The humanoid task inherits the four-group observation architecture from the base environment (see [Observation System](#3.2)) but uses humanoid-specific joint names and contact sensors.

### Observation Groups

| Group | Terms | Noise | Stacking | Purpose |
|-------|-------|-------|----------|---------|
| `stack_policy` | joint_pos, joint_vel, base_ang_vel, projected_gravity, actions | Unoise enabled | Yes | Proprioception for policy with temporal context |
| `none_stack_policy` | velocity_commands, height_scan, base_lin_vel (x/y/z) | Unoise enabled | No | Exteroception and commands |
| `stack_critic` | Same as stack_policy | None | Yes | Clean proprioception for value estimation |
| `none_stack_critic` | Same as none_stack_policy | None | No | Clean exteroception with privileged info |

**Observation Functions**

The base observation configuration [velocity_env_cfg.py:122-249]() applies to humanoid with all joint terms (`.*_joint` regex pattern) matching the humanoid's 19 DOF:
- 12 leg joints (6 per leg)
- 6 arm joints (3 per arm, excluding wrist/hand if present)
- 1 torso joint

### Action Space

The `ActionsCfg` [velocity_env_cfg.py:115-118]() defines joint position control:
- **Action Type**: `JointPositionActionCfg`
- **Joint Names**: `[".*"]` matches all humanoid joints
- **Scale**: 0.5 (actions are scaled before application)
- **Use Default Offset**: `True` (actions are relative to default joint positions)

For the humanoid, this results in a 19-dimensional continuous action space corresponding to target joint positions.

**Sources:** [velocity_env_cfg.py:115-118](), [velocity_env_cfg.py:122-249]()

## Domain Randomization and Events

The humanoid task modifies the base environment's event system [velocity_env_cfg.py:252-334]() with humanoid-specific parameters.

### Startup Randomization

**Physics Material** [rough_env_stand_walk_cfg.py:126-128](): Applied to `.*_link` bodies (all humanoid links) with:
- Static friction: (0.3, 1.0)
- Dynamic friction: (0.3, 0.8)

**Base Mass** [rough_env_stand_walk_cfg.py:122-123](): Added to `torso_link` with distribution (-0.75, 2.0) kg for training robustness to payload variations.

**Actuator Gains**: Inherited from base config [velocity_env_cfg.py:268-278]() with stiffness/damping randomization (0.8, 1.2) scale range using log-uniform distribution.

### Reset Events

**Base Pose Reset** [rough_env_stand_walk_cfg.py:129-139]():
```
pose_range: x: (-0.5, 0.5), y: (-0.5, 0.5), yaw: (-3.14, 3.14)
velocity_range: x/y/z: (0.0, 0.0), roll/pitch: (-0.25, 0.25), yaw: (0.0, 0.0)
```

**Joint Position Reset** [rough_env_stand_walk_cfg.py:115](): Small offset range (-0.1, 0.1) from default positions to initialize varied starting poses.

### Interval Events

**Push Disturbance** [rough_env_stand_walk_cfg.py:116](): Disabled (`None`) for humanoid training, unlike Flamingo tasks where external pushes test robustness.

### Terminations

The humanoid task specifies illegal contact terminations [rough_env_stand_walk_cfg.py:149-152]() on:
- `torso_link`: Upper body contact indicates fall
- `pelvis_link`: Lower torso contact indicates squat/fall

Any contact on these bodies with force > 1.0 N triggers episode termination.

**Sources:** [rough_env_stand_walk_cfg.py:115-152](), [velocity_env_cfg.py:252-349]()

## Play Configuration for Evaluation

The `HumanoidRoughEnvCfg_PLAY` class [rough_env_stand_walk_cfg.py:156-223]() provides modified configuration for policy evaluation and visualization.

```mermaid
graph TB
    subgraph "Training Config"
        TrainEnvs["num_envs: 4096<br/>env_spacing: 2.5m<br/>episode_length: 20s"]
        
        TrainObs["Observations<br/>enable_corruption: True<br/>Unoise on all terms"]
        
        TrainRandom["Full Randomization<br/>actuator gains<br/>physics material<br/>base mass/COM"]
        
        TrainTerrain["Terrain Curriculum<br/>5 rows x 5 cols<br/>max_init_level: 5<br/>curriculum: True"]
    end
    
    subgraph "Play Config"
        PlayEnvs["num_envs: 100<br/>env_spacing: 2.5m<br/>episode_length: 20s"]
        
        PlayObs["Observations<br/>enable_corruption: False<br/>no noise"]
        
        PlayRandom["Reduced Randomization<br/>no actuator gains<br/>physics material only<br/>reduced mass range"]
        
        PlayTerrain["Terrain Display<br/>5 rows x 5 cols<br/>max_init_level: None<br/>curriculum: True"]
    end
    
    TrainEnvs -.-> PlayEnvs
    TrainObs -.-> PlayObs
    TrainRandom -.-> PlayRandom
    TrainTerrain -.-> PlayTerrain
```

### Key Differences from Training

| Parameter | Training | Play | Purpose |
|-----------|----------|------|---------|
| `num_envs` | 4096 | 100 | Smaller scene for visualization [rough_env_stand_walk_cfg.py:162]() |
| `enable_corruption` | True | False | Disable observation noise [rough_env_stand_walk_cfg.py:177-178]() |
| `randomize_joint_actuator_gains` | Active | `None` | Disable actuator randomization [rough_env_stand_walk_cfg.py:191]() |
| `add_base_mass` range | (-0.75, 2.0) | (-0.75, 1.0) | Reduced mass variation [rough_env_stand_walk_cfg.py:182-183]() |
| `reset_robot_joints` range | (-0.1, 0.1) | (-0.15, 0.15) | Slightly larger initialization variation [rough_env_stand_walk_cfg.py:193]() |
| `max_init_terrain_level` | 5 | `None` | Random spawn across all terrain levels [rough_env_stand_walk_cfg.py:165]() |

### Command Ranges for Evaluation

The play configuration maintains similar command ranges [rough_env_stand_walk_cfg.py:217-222]():
- `lin_vel_x`: (0.0, 1.0) m/s
- `lin_vel_y`: (0.0, 0.0) m/s (forward walking only)
- `ang_vel_z`: (-1.0, 1.0) rad/s
- `resampling_time_range`: (2.0, 3.0) seconds (faster resampling than training's 3-5s)

**Sources:** [rough_env_stand_walk_cfg.py:156-223]()

## Task Registration

The humanoid rough terrain task is registered with the Isaac Lab task registry for training and evaluation:

**Training Task**: `Isaac-Velocity-Rough-Humanoid-v1`
- Environment: `HumanoidRoughEnvCfg`
- Agent: PPO or other configured algorithm
- Usage: `python train.py --task Isaac-Velocity-Rough-Humanoid-v1`

**Play Task**: `Isaac-Velocity-Rough-Humanoid-v1-play`
- Environment: `HumanoidRoughEnvCfg_PLAY`
- Usage: `python play.py --task Isaac-Velocity-Rough-Humanoid-v1`

The task configuration resides at [rough_env_stand_walk_cfg.py]() and is imported by the task registry system. For details on task registration and execution, see [Task Registration](#3.6) and [Training Pipeline](#5.1).

**Sources:** [rough_env_stand_walk_cfg.py:1-223]()

---

# Page: Training and Execution

# Training and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This page covers the training of reinforcement learning agents for Flamingo robots and the execution of trained policies. It provides detailed information about the training and evaluation scripts, their configuration options, and the model export capabilities.

For information about specific task configurations and environments, see [Locomotion Tasks](#4). For details about the robot assets and their specifications, see [Robot Assets](#2).

## Training Pipeline

The training system uses the CO-RL framework with support for multiple RL algorithms and comprehensive logging capabilities. The main training entry point is `scripts/co_rl/train.py`, which orchestrates the entire training process.

```mermaid
flowchart TD
    CLI["scripts/co_rl/train.py<br/>Command Line Interface"]
    Config["Hydra Configuration<br/>@hydra_task_config"]
    Env["gym.make()<br/>Environment Creation"]
    Wrapper["CoRlVecEnvWrapper<br/>Environment Wrapper"]
    
    subgraph "Algorithm Selection"
        OnPolicy["OnPolicyRunner<br/>(PPO)"]
        SRMPolicy["SRMOnPolicyRunner<br/>(SRMPPO)"]
        OffPolicy["OffPolicyRunner<br/>(SAC/TQC)"]
    end
    
    subgraph "Training Process"
        Learn["runner.learn()<br/>Training Loop"]
        Checkpoint["Model Checkpoints<br/>logs/co_rl/{experiment}"]
        Video["Video Recording<br/>(Optional)"]
    end
    
    CLI --> Config
    Config --> Env
    Env --> Wrapper
    Wrapper --> OnPolicy
    Wrapper --> SRMPolicy
    Wrapper --> OffPolicy
    OnPolicy --> Learn
    SRMPolicy --> Learn
    OffPolicy --> Learn
    Learn --> Checkpoint
    Learn --> Video
```

**Training Script Usage**

The training script accepts multiple command-line arguments for customization:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--task` | Environment task name | Required |
| `--algo` | Algorithm selection (ppo, srmppo, sac, tqc) | "ppo" |
| `--num_envs` | Number of parallel environments | 4096 |
| `--max_iterations` | Training iterations | From config |
| `--seed` | Random seed | From config |
| `--video` | Enable video recording | False |
| `--video_interval` | Steps between recordings | 2000 |

Example training commands:
```bash
# Train PPO on Flamingo stand and drive task
python scripts/co_rl/train.py --task Isaac-Flamingo-Flat-v0 --algo ppo --num_envs 4096

# Train SRMPPO with video recording
python scripts/co_rl/train.py --task Isaac-Flamingo-Light-Flat-v0 --algo srmppo --video --num_envs 2048
```

**Sources:** [scripts/co_rl/train.py:17-29](), [scripts/co_rl/train.py:86-103]()

## Execution and Evaluation Pipeline

The evaluation system loads trained policies and provides inference capabilities, model export, and visualization tools through `scripts/co_rl/play.py`.

```mermaid
flowchart TD
    PlayScript["scripts/co_rl/play.py<br/>Evaluation Script"]
    ModelLoad["get_checkpoint_path()<br/>Load Trained Model"]
    EnvCreate["gym.make()<br/>Environment Creation"]
    
    subgraph "Inference Process"
        Policy["runner.get_inference_policy()<br/>Policy Extraction"]
        Inference["policy(obs)<br/>Action Generation"]
        StepEnv["env.step(actions)<br/>Environment Step"]
    end
    
    subgraph "Export Options"
        JIT["export_policy_as_jit()<br/>PyTorch JIT Export"]
        ONNX["export_policy_as_onnx()<br/>ONNX Export"]
        SRM["export_srm_as_onnx()<br/>SRM Model Export"]
        PDF["export_env_as_pdf()<br/>Environment Config"]
    end
    
    subgraph "Visualization"
        VideoRec["gym.wrappers.RecordVideo<br/>Video Recording"]
        Plotting["matplotlib.pyplot<br/>Joint Analysis"]
    end
    
    PlayScript --> ModelLoad
    PlayScript --> EnvCreate
    ModelLoad --> Policy
    EnvCreate --> Inference
    Policy --> Inference
    Inference --> StepEnv
    StepEnv --> Inference
    Policy --> JIT
    Policy --> ONNX
    Policy --> SRM
    EnvCreate --> PDF
    Inference --> VideoRec
    Inference --> Plotting
```

**Play Script Configuration**

Key parameters for the evaluation script:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `--task` | Task environment to evaluate | Required |
| `--algo` | Algorithm type for model loading | "ppo" |
| `--video` | Record evaluation videos | False |
| `--video_length` | Video duration in steps | 200 |
| `--plot` | Generate joint tracking plots | False |
| `--real-time` | Run at real-time speed | True |

**Sources:** [scripts/co_rl/play.py:19-38](), [scripts/co_rl/play.py:86-112]()

## Algorithm Support and Runners

The system supports multiple RL algorithms through specialized runner classes that handle the training and inference processes.

```mermaid
graph TB
    subgraph "Algorithm Categories"
        OnPolicyAlgs["On-Policy Algorithms<br/>PPO, SRMPPO"]
        OffPolicyAlgs["Off-Policy Algorithms<br/>SAC, TQC"]
    end
    
    subgraph "Runner Implementation"
        OnPolicyRunner["OnPolicyRunner<br/>Standard PPO Training"]
        SRMOnPolicyRunner["SRMOnPolicyRunner<br/>SRMPPO with SRM"]
        OffPolicyRunner["OffPolicyRunner<br/>SAC/TQC Training"]
    end
    
    subgraph "Core Components"
        CoRlWrapper["CoRlVecEnvWrapper<br/>Environment Interface"]
        CoRlConfig["CoRlPolicyRunnerCfg<br/>Configuration Management"]
    end
    
    OnPolicyAlgs --> OnPolicyRunner
    OnPolicyAlgs --> SRMOnPolicyRunner
    OffPolicyAlgs --> OffPolicyRunner
    
    OnPolicyRunner --> CoRlWrapper
    SRMOnPolicyRunner --> CoRlWrapper
    OffPolicyRunner --> CoRlWrapper
    
    CoRlConfig --> OnPolicyRunner
    CoRlConfig --> SRMOnPolicyRunner
    CoRlConfig --> OffPolicyRunner
```

**Algorithm Selection Logic**

The training script automatically selects the appropriate runner based on the algorithm configuration:

```python
# Algorithm detection from train.py
is_off_policy = False if agent_cfg.to_dict()["algorithm"]["class_name"] in ["PPO", "SRMPPO"] else True

# Runner instantiation
if is_off_policy:
    runner = OffPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
else:
    if args_cli.algo == "srmppo":
        runner = SRMOnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
    elif args_cli.algo == "ppo":
        runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
```

**Sources:** [scripts/co_rl/train.py:103-150](), [scripts/co_rl/play.py:96-146]()

## Model Export and Deployment

The evaluation script provides comprehensive model export capabilities for deployment in different environments and platforms.

| Export Format | Function | Purpose | Output File |
|---------------|----------|---------|-------------|
| PyTorch JIT | `export_policy_as_jit()` | Sim2Real deployment | `policy.pt` |
| ONNX | `export_policy_as_onnx()` | Cross-platform inference | `policy.onnx` |
| SRM ONNX | `export_srm_as_onnx()` | SRMPPO SRM component | `srm.onnx` |
| Environment PDF | `export_env_as_pdf()` | Configuration documentation | `env.pdf` |

**Export Process Flow**

```mermaid
sequenceDiagram
    participant Play as "play.py"
    participant Runner as "Runner Instance"
    participant Export as "Export Functions"
    participant Disk as "File System"
    
    Play->>Runner: Load checkpoint
    Play->>Runner: Get inference policy
    Runner-->>Play: Policy object
    
    Play->>Export: export_policy_as_jit()
    Export->>Disk: Save policy.pt
    
    Play->>Export: export_policy_as_onnx()
    Export->>Disk: Save policy.onnx
    
    alt SRMPPO Algorithm
        Play->>Export: export_srm_as_onnx()
        Export->>Disk: Save srm.onnx
    end
    
    Play->>Export: export_env_as_pdf()
    Export->>Disk: Save env.pdf
```

**Export Directory Structure**

Models are exported to a standardized directory structure:
```
logs/co_rl/{experiment_name}/{algo}/{run_timestamp}/exported/
├── policy.pt          # JIT compiled policy
├── policy.onnx        # ONNX policy model
├── srm.onnx          # SRM model (SRMPPO only)
└── env.pdf           # Environment configuration
```

**Sources:** [scripts/co_rl/play.py:159-180](), [scripts/co_rl/core/wrapper.py]()

## Visualization and Analysis

The play script includes advanced visualization capabilities for analyzing robot behavior and joint tracking performance.

**Joint Tracking Analysis**

When the `--plot` flag is enabled, the system generates detailed plots comparing actual vs target joint positions and velocities:

```mermaid
graph LR
    subgraph "Data Collection"
        ObsExtract["Extract Observations<br/>joint_pos, joint_vel"]
        ActionExtract["Extract Actions<br/>target_pos, target_vel"]
    end
    
    subgraph "Robot Variants"
        FlamingoLight["Flamingo Light<br/>2 shoulder joints"]
        FlamingoFull["Flamingo Full<br/>6 joints total"]
    end
    
    subgraph "Plot Generation"
        JointPlots["Joint Position Plots<br/>Actual vs Target"]
        VelPlots["Velocity Plots<br/>Observed vs Target"]
        Display["matplotlib.pyplot.show()"]
    end
    
    ObsExtract --> FlamingoLight
    ObsExtract --> FlamingoFull
    ActionExtract --> FlamingoLight
    ActionExtract --> FlamingoFull
    FlamingoLight --> JointPlots
    FlamingoFull --> JointPlots
    FlamingoLight --> VelPlots
    FlamingoFull --> VelPlots
    JointPlots --> Display
    VelPlots --> Display
```

**Flamingo Light vs Full Robot Analysis**

The plotting system automatically detects the robot variant and adjusts the visualization accordingly:

- **Flamingo Light**: 2 shoulder joints, simplified 4-DOF system
- **Flamingo Full**: 6 joints (hip, shoulder, leg joints), complete 8-DOF system

**Video Recording Configuration**

Video recording during evaluation uses `gym.wrappers.RecordVideo` with configurable parameters:

```python
video_kwargs = {
    "video_folder": os.path.join(log_dir, "videos", "play"),
    "step_trigger": lambda step: step == 0,
    "video_length": args_cli.video_length,
    "disable_logger": True,
}
```

**Sources:** [scripts/co_rl/play.py:183-271](), [scripts/co_rl/play.py:125-134]()

---

# Page: Training Pipeline

# Training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This page describes the training pipeline architecture and execution flow for training reinforcement learning policies in the lab.flamingo extension. The pipeline orchestrates environment creation, algorithm selection, training execution, and checkpoint management through the `train.py` script and supporting infrastructure.

For information about evaluating trained policies, see page 5.2. For details about specific locomotion tasks, see page 4.

## Pipeline Architecture

The training pipeline is implemented in `train.py` and coordinates multiple components to execute RL training. The pipeline follows a layered architecture that separates environment management, algorithm execution, and output persistence.

### Training Pipeline Components

```mermaid
flowchart TD
    train["train.py<br/>Entry Point"] --> parse["Parse CLI Arguments<br/>--task --algo --num_envs"]
    parse --> launch["AppLauncher<br/>Initialize Isaac Sim"]
    
    launch --> hydra["@hydra_task_config<br/>Load env_cfg + agent_cfg"]
    hydra --> gym["gym.make(task_id)<br/>Create ManagerBasedRLEnv"]
    
    gym --> check_marl["Check DirectMARLEnv?"]
    check_marl --> convert["multi_agent_to_single_agent"]
    check_marl --> check_constraint["Check ManagerBasedConstraintRLEnv?"]
    convert --> check_constraint
    
    check_constraint --> wrapper["CoRlVecEnvWrapper<br/>Isaac Lab → RSL-RL Adapter"]
    
    wrapper --> select_runner["Select Runner by Algorithm"]
    select_runner --> onpolicy["OnPolicyRunner<br/>PPO algorithm"]
    select_runner --> srmonpolicy["SRMOnPolicyRunner<br/>SRMPPO algorithm"]
    select_runner --> offpolicy["OffPolicyRunner<br/>SAC/TQC algorithms"]
    
    onpolicy --> learn["runner.learn()<br/>num_learning_iterations"]
    srmonpolicy --> learn
    offpolicy --> learn
    
    learn --> checkpoint["Save Checkpoint<br/>model.pt"]
    learn --> tensorboard["TensorBoard Logs"]
    learn --> videos["Training Videos"]
```

**CoRlVecEnvWrapper**: Adapts Isaac Lab's `ManagerBasedRLEnv` to the RSL-RL library interface, handling observation normalization, reward scaling, and episode management.

**Runner Selection**: Determined by `agent_cfg.to_dict()["algorithm"]["class_name"]` - if "PPO" or "SRMPPO", uses on-policy runners; otherwise uses off-policy runner.

Sources: [scripts/co_rl/train.py:1-182](), [scripts/co_rl/core/wrapper.py]()

## Command-Line Interface

The `train.py` script provides command-line arguments for configuring the training pipeline:

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--task` | str | None | Task ID registered with gymnasium (required) |
| `--algo` | str | "ppo" | Algorithm selector: ppo, srmppo, sac, tqc |
| `--num_envs` | int | 4096 | Number of parallel simulation environments |
| `--num_policy_stacks` | int | 2 | Observation history buffer size for policy |
| `--num_critic_stacks` | int | 2 | Observation history buffer size for critic |
| `--max_iterations` | int | None | Training iterations (overrides agent_cfg) |
| `--seed` | int | 42 | Random seed for reproducibility |
| `--experiment_description` | str | None | Custom description for experiment logging |
| `--video` | bool | False | Enable video recording during training |
| `--video_length` | int | 200 | Length of recorded video in steps |
| `--video_interval` | int | 2000 | Steps between video recordings |

**Key Arguments**:
- `--num_envs`: Controls GPU parallelization. Default 4096 provides efficient training on modern GPUs.
- `--num_policy_stacks` and `--num_critic_stacks`: Control observation stacking depth (see page 6.2 for details).
- `--algo`: Determines which runner type is instantiated (OnPolicyRunner vs OffPolicyRunner vs SRMOnPolicyRunner).

Sources: [scripts/co_rl/train.py:18-30](), [README.md:84-88]()

## CoRlVecEnvWrapper

The `CoRlVecEnvWrapper` class adapts Isaac Lab's `ManagerBasedRLEnv` to the RSL-RL library interface. This wrapper is essential for compatibility with the CO-RL runners.

### Wrapper Responsibilities

```mermaid
flowchart LR
    env["ManagerBasedRLEnv<br/>Isaac Lab Environment"] --> wrapper["CoRlVecEnvWrapper"]
    
    wrapper --> obs_norm["Observation Normalization<br/>Running mean/std"]
    wrapper --> reward_scale["Reward Scaling<br/>Configurable multiplier"]
    wrapper --> episode_mgmt["Episode Management<br/>Reset handling"]
    wrapper --> interface["RSL-RL Interface<br/>step(), reset(), get_observations()"]
    
    interface --> runner["OnPolicyRunner /<br/>OffPolicyRunner /<br/>SRMOnPolicyRunner"]
```

**Key Features**:
- **Observation Buffering**: Implements `num_policy_stacks` and `num_critic_stacks` for temporal observation history
- **Normalization**: Maintains running statistics for observation normalization during training
- **Configuration Bridge**: Passes `agent_cfg` parameters to the environment wrapper

Sources: [scripts/co_rl/train.py:142](), [scripts/co_rl/core/wrapper.py]()

## Runner Types

The training pipeline supports three runner types, each implementing different RL algorithms. Runner selection occurs at [scripts/co_rl/train.py:103-150]() based on the algorithm class name.

### Runner Selection Logic

```mermaid
flowchart TD
    agent_cfg["agent_cfg.to_dict()"] --> check["algorithm.class_name"]
    
    check --> ppo_check{{"class_name == 'PPO'?"}}
    check --> srmppo_check{{"class_name == 'SRMPPO'?"}}
    check --> other["Other algorithms"]
    
    ppo_check --> onpolicy["OnPolicyRunner(env, agent_cfg)"]
    srmppo_check --> srmonpolicy["SRMOnPolicyRunner(env, agent_cfg)"]
    other --> offpolicy["OffPolicyRunner(env, agent_cfg)"]
    
    onpolicy --> init["Initialize runner<br/>log_dir, device"]
    srmonpolicy --> init
    offpolicy --> init
```

### OnPolicyRunner

**Purpose**: Implements PPO (Proximal Policy Optimization) algorithm for on-policy learning.

**Key Components**:
- `actor_critic`: Neural network policy and value function
- `storage`: Rollout buffer for collecting trajectories
- `optimizer`: Adam optimizer for policy and value updates

**Training Loop**:
1. Collect `num_steps_per_env` steps across all environments
2. Compute advantages using GAE (Generalized Advantage Estimation)
3. Update policy and value networks for `num_learning_epochs` epochs
4. Log metrics to TensorBoard and save checkpoints

Sources: [scripts/co_rl/train.py:149-150](), [scripts/co_rl/core/runners/on_policy_runner.py]()

### SRMOnPolicyRunner

**Purpose**: Extends OnPolicyRunner with State Representation Model (SRM) using GRU networks.

**Additional Components**:
- `srm`: GRU-based state representation network
- `srm_fc`: Fully connected layer for SRM output
- `encode_obs()`: Encodes observations through SRM before policy input

**Key Difference**: Processes observations through a recurrent state representation model before feeding to the policy network, enabling better temporal reasoning.

Sources: [scripts/co_rl/train.py:147-148](), [scripts/co_rl/core/runners/srm_on_policy_runner.py]()

### OffPolicyRunner

**Purpose**: Implements off-policy algorithms (SAC, TQC) with experience replay.

**Key Components**:
- `replay_buffer`: Stores and samples past experiences
- `actor`: Policy network for action selection
- `critic`: Q-value network(s) for value estimation

**Training Loop**:
1. Collect experiences and store in replay buffer
2. Sample random batches from replay buffer
3. Update actor and critic networks using sampled experiences
4. Update target networks with soft updates

Sources: [scripts/co_rl/train.py:144-145](), [scripts/co_rl/core/runners/off_policy_runner.py]()

## Training Execution Flow

The training pipeline executes a structured workflow from initialization to checkpoint generation.

### Detailed Training Flow

```mermaid
flowchart TD
    start["train.py entry"] --> hydra["@hydra_task_config decorator<br/>Load env_cfg, agent_cfg"]
    
    hydra --> override["CLI Override<br/>Update agent_cfg params"]
    override --> create_env["gym.make(args_cli.task, cfg=env_cfg)"]
    
    create_env --> check_marl{{"isinstance(DirectMARLEnv)?"}}
    check_marl -->|Yes| convert["multi_agent_to_single_agent(env)"]
    check_marl -->|No| check_constraint
    convert --> check_constraint{{"isinstance(ManagerBasedConstraintRLEnv)?"}}
    
    check_constraint -->|Yes| set_constraint["agent_cfg.use_constraint_rl = True"]
    check_constraint -->|No| setup_video
    set_constraint --> setup_video
    
    setup_video{{"args_cli.video?"}} -->|Yes| wrap_video["gym.wrappers.RecordVideo"]
    setup_video -->|No| wrap_corl
    wrap_video --> wrap_corl["CoRlVecEnvWrapper(env, agent_cfg)"]
    
    wrap_corl --> create_runner["Create Runner<br/>(OnPolicy/SRMOnPolicy/OffPolicy)"]
    create_runner --> git["runner.add_git_repo_to_log(__file__)"]
    
    git --> resume{{"agent_cfg.resume?"}}
    resume -->|Yes| load["runner.load(resume_path)"]
    resume -->|No| seed
    load --> seed["env.seed(agent_cfg.seed)"]
    
    seed --> dump_config["dump_yaml/dump_pickle<br/>env.yaml, agent.yaml, env.pkl, agent.pkl"]
    dump_config --> learn["runner.learn(<br/>num_learning_iterations=agent_cfg.max_iterations,<br/>init_at_random_ep_len=True)"]
    
    learn --> close["env.close()"]
```

**Key Steps**:

1. **Hydra Configuration Loading**: `@hydra_task_config(args_cli.task, "co_rl_cfg_entry_point")` decorator loads task-specific configurations
2. **Environment Creation**: `gym.make()` instantiates the registered task environment
3. **Environment Wrapping**: `CoRlVecEnvWrapper` adapts the environment for RSL-RL compatibility
4. **Runner Initialization**: Creates appropriate runner with `log_dir`, `device`, and configuration
5. **Configuration Persistence**: Saves YAML and pickle formats for reproducibility
6. **Training Execution**: `runner.learn()` executes the main training loop with specified iterations

Sources: [scripts/co_rl/train.py:86-175]()

## Checkpoint Management

The training pipeline saves checkpoints periodically during training and at completion.

### Checkpoint Directory Structure

```
logs/co_rl/{experiment_name}/{algo}/
└── {timestamp}_{run_name}/
    ├── params/
    │   ├── env.yaml          # Human-readable environment config
    │   ├── agent.yaml        # Human-readable agent config
    │   ├── env.pkl           # Serialized environment config
    │   └── agent.pkl         # Serialized agent config
    ├── checkpoints/
    │   ├── model_1000.pt     # Checkpoint at iteration 1000
    │   ├── model_5000.pt     # Checkpoint at iteration 5000
    │   └── model.pt          # Latest checkpoint
    ├── summaries/            # TensorBoard event files
    └── videos/               # Training videos (if --video enabled)
        └── train/
```

**Timestamp Format**: `YYYY-MM-DD_HH-MM-SS` generated at [scripts/co_rl/train.py:110]()

**Log Directory**: Constructed as `logs/co_rl/{agent_cfg.experiment_name}/{args_cli.algo}/{timestamp}_{run_name}`

### Checkpoint Loading for Resumption

Resume training by specifying `load_run` and `load_checkpoint` in agent configuration:

```python
resume_path = get_checkpoint_path(log_root_path, agent_cfg.load_run, agent_cfg.load_checkpoint)
runner.load(resume_path)
```

The `get_checkpoint_path()` function resolves:
- `load_run`: Timestamp directory (e.g., "2025-03-16_17-09-35")
- `load_checkpoint`: Specific iteration number or "model" for latest

Sources: [scripts/co_rl/train.py:106-168]()

## Configuration System

The training pipeline uses Hydra for hierarchical configuration management with CLI overrides.

### Configuration Hierarchy

```mermaid
flowchart LR
    task["Task ID<br/>--task Isaac-Velocity-Flat-Flamingo-v1-ppo"] --> hydra["@hydra_task_config decorator"]
    
    hydra --> load_env["Load env_cfg<br/>FlamingoFlatEnvCfg"]
    hydra --> load_agent["Load agent_cfg<br/>CoRlPolicyRunnerCfg"]
    
    load_env --> env_params["Environment Parameters<br/>rewards, observations,<br/>commands, events"]
    load_agent --> agent_params["Agent Parameters<br/>algorithm, network,<br/>hyperparameters"]
    
    env_params --> override["CLI Override"]
    agent_params --> override
    
    override --> final["Final Configuration<br/>env_cfg + agent_cfg"]
```

**CLI Override Priority**: Command-line arguments override configuration file values:
- `args_cli.num_envs` overrides `env_cfg.scene.num_envs` at [scripts/co_rl/train.py:91]()
- `args_cli.max_iterations` overrides `agent_cfg.max_iterations` at [scripts/co_rl/train.py:92-94]()
- `args_cli.num_policy_stacks` overrides `agent_cfg.num_policy_stacks` at [scripts/co_rl/train.py:100]()
- `args_cli.num_critic_stacks` overrides `agent_cfg.num_critic_stacks` at [scripts/co_rl/train.py:101]()

**Configuration Persistence**: Final configurations are saved in multiple formats:
- **YAML**: Human-readable format for inspection
- **Pickle**: Complete Python object serialization for exact reproduction

Sources: [scripts/co_rl/train.py:86-101](), [scripts/co_rl/train.py:164-168]()

## Training Output Structure

Training generates organized outputs in a timestamped directory structure:

```
logs/co_rl/{experiment_name}/{algorithm}/
└── {timestamp}_{run_name}/
    ├── params/
    │   ├── env.yaml          # Environment configuration
    │   ├── agent.yaml        # Agent configuration
    │   ├── env.pkl           # Serialized environment config
    │   └── agent.pkl         # Serialized agent config
    ├── checkpoints/          # Model checkpoints
    ├── tensorboard/          # Training metrics
    └── videos/               # Training videos (if enabled)
        └── train/
```

Sources: [scripts/co_rl/train.py:106-140]()

## Usage Examples

### Basic PPO Training

```bash
python scripts/co_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --algo ppo \
    --num_envs 4096 \
    --max_iterations 5000
```

### SAC Training with Video Recording

```bash
python scripts/co_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-v3-sac \
    --algo sac \
    --num_envs 2048 \
    --video \
    --video_interval 1000
```

### SRMPPO Training for Track YK Task

```bash
python scripts/co_rl/train.py \
    --task Isaac-TrackYK-Flat-Flamingo-v1-srmppo \
    --algo srmppo \
    --num_envs 4096 \
    --max_iterations 5000
```

Sources: [scripts/co_rl/train.py:18-30]()

---

# Page: Evaluation and Inference

# Evaluation and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This page documents the evaluation and inference system for trained policies using the `play.py` script. After training a locomotion policy with `train.py` (see [Training Pipeline](#5.1)), the play script loads checkpoints, runs inference in simulation, records videos, and exports models to deployment-ready formats. For data collection and visualization during inference, see [Data Collection and Analysis](#5.3).

---

## Command-Line Interface

The `play.py` script accepts multiple command-line arguments to control inference behavior, checkpoint loading, and output generation.

### Core Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--task` | str | None | Task name (must be a `_PLAY` variant, e.g., `Isaac-Velocity-Flat-Flamingo-Play-v1-ppo`) |
| `--algo` | str | `ppo` | Algorithm type (`ppo`, `srmppo`, or off-policy algorithms) |
| `--num_envs` | int | 64 | Number of parallel environments (typically fewer than training) |
| `--load_run` | str | None | Timestamp folder containing checkpoint (e.g., `2025-03-16_17-09-35`) |
| `--num_policy_stacks` | int | 2 | Number of temporal observation stacks for policy network |
| `--num_critic_stacks` | int | 2 | Number of temporal observation stacks for critic network |
| `--video` | bool | False | Enable video recording |
| `--video_length` | int | 200 | Number of simulation steps per video |
| `--analyze` | list | None | Observation terms to collect for analysis (e.g., `cmd_vel joint_vel torque`) |
| `--plot` | bool | False | Enable live plotting during inference |

**Sources:** [scripts/co_rl/play.py:20-48]()

### Example Usage

```bash
# Basic inference with 64 environments
python scripts/co_rl/play.py \
  --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo \
  --algo ppo \
  --num_envs 64 \
  --num_policy_stacks 2 \
  --num_critic_stacks 2 \
  --load_run 2025-03-16_17-09-35

# Inference with video recording
python scripts/co_rl/play.py \
  --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo \
  --algo ppo \
  --num_envs 64 \
  --load_run 2025-03-16_17-09-35 \
  --video \
  --video_length 400

# Inference with data collection
python scripts/co_rl/play.py \
  --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo \
  --algo ppo \
  --num_envs 64 \
  --load_run 2025-03-16_17-09-35 \
  --analyze "cmd_vel joint_vel joint_torque"
```

**Sources:** [README.md:90-98](), [scripts/co_rl/play.py:20-54]()

---

## Play-Mode Environment Configurations

Play-mode tasks use specialized `_PLAY` configuration variants that reduce domain randomization for cleaner evaluation and enable visualization. These configurations inherit from training configurations but override specific parameters.

### Configuration Workflow

```mermaid
graph TB
    TrainCfg["FlamingoFlatEnvCfg<br/>(Training Config)"]
    PlayCfg["FlamingoFlatEnvCfg_PLAY<br/>(Play Config)"]
    
    TrainCfg -->|"inherits"| PlayCfg
    
    subgraph "Modified Parameters in _PLAY"
        EpisodeLen["episode_length_s: 20.0<br/>(longer episodes)"]
        DebugVis["debug_vis: True<br/>(enable visualization)"]
        RenderInterval["render_interval: decimation<br/>(real-time rendering)"]
        NoiseOff["enable_corruption: False<br/>(no observation noise)"]
        ResetRange["position_range: (0.0, 0.0)<br/>(deterministic resets)"]
        PushOff["push_robot velocity: (0.0, 0.0)<br/>(no disturbances)"]
        MassRange["mass_distribution: (-0.75, 1.0)<br/>(reduced randomization)"]
        FrictionRange["friction_range: (0.3, 1.0)<br/>(narrower range)"]
    end
    
    PlayCfg --> EpisodeLen
    PlayCfg --> DebugVis
    PlayCfg --> RenderInterval
    PlayCfg --> NoiseOff
    PlayCfg --> ResetRange
    PlayCfg --> PushOff
    PlayCfg --> MassRange
    PlayCfg --> FrictionRange
```

### Key Differences from Training Configurations

| Parameter | Training Config | Play Config | Purpose |
|-----------|----------------|-------------|---------|
| **Episode Length** | Variable (e.g., 10s) | 20.0s | Longer evaluation episodes |
| **Debug Visualization** | `False` | `True` | Show command markers, contact forces |
| **Render Interval** | Skip frames | Every `decimation` steps | Smooth real-time rendering |
| **Observation Noise** | `enable_corruption: True` | `enable_corruption: False` | Clean observations for evaluation |
| **Joint Reset Range** | `(-0.1, 0.1)` | `(0.0, 0.0)` | Deterministic initial pose |
| **Push Robot** | `velocity: (-1.5, 1.5)` | `velocity: (0.0, 0.0)` | No external disturbances |
| **Base Mass Range** | `(-0.75, 3.0)` | `(-0.75, 1.0)` | Reduced mass randomization |
| **Static Friction** | `(0.3, 1.2)` | `(0.3, 1.0)` | Narrower friction range |
| **Base Reset Pose** | Random `(-0.5, 0.5)` | Fixed `(0.0, 0.0)` | Consistent starting position |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py:247-308]()

### Implementation Pattern

All play configurations follow this pattern in their `__post_init__` method:

```python
@configclass
class FlamingoFlatEnvCfg_PLAY(FlamingoFlatEnvCfg):
    def __post_init__(self):
        super().__post_init__()
        # Visualization
        self.episode_length_s = 20.0
        self.debug_vis = True
        self.sim.render_interval = self.decimation
        
        # Disable observation noise
        self.observations.stack_policy.enable_corruption = False
        self.observations.none_stack_policy.enable_corruption = False
        
        # Deterministic resets
        self.events.reset_robot_joints.params["position_range"] = (0.0, 0.0)
        self.events.reset_base.params["pose_range"] = {"x": (0.0, 0.0), "y": (0.0, 0.0), "yaw": (0.0, 0.0)}
        
        # Disable disturbances
        self.events.push_robot.params["velocity_range"] = {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py:247-308]()

---

## Checkpoint Loading and Directory Structure

The play script automatically locates and loads checkpoints from the training log directory structure.

### Directory Structure

```mermaid
graph TB
    LogRoot["logs/co_rl/{experiment_name}/{algo}/"]
    RunDir["2025-03-16_17-09-35/<br/>(timestamp folder)"]
    ParamsDir["params/"]
    ExportedDir["exported/"]
    VideosDir["videos/play/"]
    
    ModelPt["model.pt<br/>(checkpoint)"]
    EnvYaml["env.yaml<br/>(environment config)"]
    AgentYaml["agent.yaml<br/>(agent config)"]
    
    PolicyJit["policy.pt<br/>(TorchScript)"]
    PolicyOnnx["policy.onnx<br/>(ONNX)"]
    SrmOnnx["srm.onnx<br/>(SRM-only)"]
    EnvPdf["env.pdf<br/>(config PDF)"]
    
    LogRoot --> RunDir
    RunDir --> ModelPt
    RunDir --> ParamsDir
    RunDir --> ExportedDir
    RunDir --> VideosDir
    
    ParamsDir --> EnvYaml
    ParamsDir --> AgentYaml
    
    ExportedDir --> PolicyJit
    ExportedDir --> PolicyOnnx
    ExportedDir --> SrmOnnx
    ExportedDir --> EnvPdf
```

### Checkpoint Loading Process

```mermaid
sequenceDiagram
    participant User
    participant play.py
    participant get_checkpoint_path
    participant Runner
    participant Policy
    
    User->>play.py: --load_run 2025-03-16_17-09-35
    play.py->>get_checkpoint_path: log_root_path, load_run, load_checkpoint
    get_checkpoint_path-->>play.py: resume_path (model.pt)
    
    play.py->>play.py: Create env with _PLAY config
    play.py->>play.py: Wrap with CoRlVecEnvWrapper
    
    alt Off-Policy Algorithm
        play.py->>Runner: OffPolicyRunner(env, cfg, device)
    else PPO
        play.py->>Runner: OnPolicyRunner(env, cfg, device)
    else SRMPPO
        play.py->>Runner: SRMOnPolicyRunner(env, cfg, device)
    end
    
    play.py->>Runner: load(resume_path)
    Runner->>Runner: Load actor_critic weights
    Runner->>Runner: Load obs_normalizer state
    
    play.py->>Runner: get_inference_policy(device)
    Runner-->>play.py: policy (inference mode)
    
    play.py->>Policy: policy(observations)
    Policy-->>play.py: actions
```

**Sources:** [scripts/co_rl/play.py:106-169]()

### Runner Type Selection

The script automatically selects the appropriate runner based on the algorithm type:

```python
# Algorithm type detection
is_off_policy = False if agent_cfg.to_dict()["algorithm"]["class_name"] in ["PPO", "SRMPPO"] else True

# Runner instantiation
if is_off_policy:
    runner = OffPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
else:
    if args_cli.algo == "srmppo":
        runner = SRMOnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
    elif args_cli.algo == "ppo":
        runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
```

**Sources:** [scripts/co_rl/play.py:104, 152-158]()

---

## Inference Loop

The main inference loop runs until the simulation application closes or the video length is reached.

### Inference Workflow

```mermaid
graph TB
    Start["env.get_observations()"]
    
    subgraph "Inference Loop (while simulation_app.is_running())"
        CheckSRM{"Has SRM<br/>(SRMPPO)?"}
        EncodeSRM["runner.alg.encode_obs(obs)<br/>(GRU encoding)"]
        DirectPolicy["policy(obs)<br/>(direct inference)"]
        
        Clamp["torch.clamp(actions, -1.0, 1.0)"]
        Step["env.step(clipped_actions)"]
        CollectAnalyzer{"--analyze<br/>enabled?"}
        AppendData["analyzer.append(extras['observations']['obs_info'])"]
        
        CheckVideo{"--video<br/>enabled?"}
        IncrementTimestep["timestep += 1"]
        CheckLength{"timestep ==<br/>video_length?"}
        Break["break"]
    end
    
    Close["env.close()"]
    ExportAnalyzer{"--analyze<br/>enabled?"}
    ExportData["analyzer.export()"]
    
    Start --> CheckSRM
    CheckSRM -->|Yes| EncodeSRM
    CheckSRM -->|No| DirectPolicy
    EncodeSRM --> Clamp
    DirectPolicy --> Clamp
    Clamp --> Step
    Step --> CollectAnalyzer
    CollectAnalyzer -->|Yes| AppendData
    CollectAnalyzer -->|No| CheckVideo
    AppendData --> CheckVideo
    CheckVideo -->|Yes| IncrementTimestep
    CheckVideo -->|No| Start
    IncrementTimestep --> CheckLength
    CheckLength -->|Yes| Break
    CheckLength -->|No| Start
    Break --> Close
    Close --> ExportAnalyzer
    ExportAnalyzer -->|Yes| ExportData
    ExportAnalyzer -->|No| End["End"]
    ExportData --> End
```

### Code Implementation

The inference loop implementation handles both standard PPO and SRMPPO (State Representation Model) policies:

```python
# Reset environment
obs, _ = env.get_observations()
timestep = 0

# Main inference loop
while simulation_app.is_running():
    with torch.inference_mode():
        # Handle SRMPPO with GRU encoding
        if srm is not None:
            encoded_obs = runner.alg.encode_obs(obs)
            actions = policy(encoded_obs)
        else:
            actions = policy(obs)
        
        # Clip actions to valid range
        clipped_actions = torch.clamp(actions, -1.0, 1.0)
        
        # Step environment
        obs, _, _, extras = env.step(clipped_actions)
    
    # Video recording control
    if args_cli.video:
        timestep += 1
        if timestep == args_cli.video_length:
            break
    
    # Data collection for analysis
    if args_cli.analyze is not None:
        analyzer.append(extras['observations']['obs_info'])
```

**Sources:** [scripts/co_rl/play.py:195-218]()

### SRMPPO Special Handling

For SRMPPO algorithms, the script handles the State Representation Model (SRM) separately:

```python
# Initialize GRU model and FC layer
srm = None
if hasattr(runner.alg, "srm") and hasattr(runner.alg, "srm_fc"):
    srm = runner.alg.srm
```

**Sources:** [scripts/co_rl/play.py:162-166]()

---

## Model Export Formats

After loading the checkpoint, the play script automatically exports the policy to multiple deployment-ready formats in the `exported/` subdirectory.

### Export Directory Contents

| File | Format | Purpose | Algorithm Support |
|------|--------|---------|-------------------|
| `policy.pt` | TorchScript | Python deployment with full torch features | All |
| `policy.onnx` | ONNX | Cross-platform deployment (MuJoCo, real robots) | All |
| `srm.onnx` | ONNX | Separate SRM export for state encoding | SRMPPO only |
| `env.pdf` | PDF | Environment configuration documentation | All |

### Export Workflow

```mermaid
graph TB
    LoadCheckpoint["Load Checkpoint<br/>model.pt"]
    CreateExportDir["Create export directory<br/>exported/"]
    
    subgraph "Export Process"
        CheckOffPolicy{"Off-Policy<br/>Algorithm?"}
        
        ExportOffPolicyJIT["export_policy_as_jit<br/>(runner.alg, normalizer)"]
        ExportOffPolicyONNX["export_policy_as_onnx<br/>(runner.alg, normalizer)"]
        
        ExportOnPolicyJIT["export_policy_as_jit<br/>(runner.alg.actor_critic, normalizer)"]
        ExportOnPolicyONNX["export_policy_as_onnx<br/>(runner.alg.actor_critic, normalizer)"]
        
        CheckSRMPPO{"SRMPPO<br/>Algorithm?"}
        ExportSRM["export_srm_as_onnx<br/>(runner.alg.srm, runner.alg.srm_fc)"]
    end
    
    ExportEnvPDF["export_env_as_pdf<br/>(env.yaml → env.pdf)"]
    
    Complete["Exported Models Ready<br/>for Deployment"]
    
    LoadCheckpoint --> CreateExportDir
    CreateExportDir --> CheckOffPolicy
    
    CheckOffPolicy -->|Yes| ExportOffPolicyJIT
    CheckOffPolicy -->|No| ExportOnPolicyJIT
    
    ExportOffPolicyJIT --> ExportOffPolicyONNX
    ExportOnPolicyJIT --> ExportOnPolicyONNX
    
    ExportOnPolicyONNX --> CheckSRMPPO
    ExportOffPolicyONNX --> ExportEnvPDF
    
    CheckSRMPPO -->|Yes| ExportSRM
    CheckSRMPPO -->|No| ExportEnvPDF
    
    ExportSRM --> ExportEnvPDF
    ExportEnvPDF --> Complete
```

### TorchScript Export

TorchScript export creates a serialized model that can be loaded in C++ or Python environments with PyTorch:

```python
export_policy_as_jit(
    runner.alg.actor_critic,  # For on-policy
    runner.obs_normalizer,
    path=export_model_dir,
    filename="policy.pt"
)
```

**Sources:** [scripts/co_rl/play.py:175-185]()

### ONNX Export

ONNX export enables cross-platform deployment to simulators like MuJoCo or real robot controllers:

```python
export_policy_as_onnx(
    runner.alg.actor_critic,  # For on-policy
    normalizer=runner.obs_normalizer,
    path=export_model_dir,
    filename="policy.onnx"
)
```

**Sources:** [scripts/co_rl/play.py:176-185]()

### SRMPPO-Specific Export

For SRMPPO algorithms, the State Representation Model (GRU + FC layer) exports separately:

```python
if args_cli.algo == "srmppo":
    export_srm_as_onnx(
        runner.alg.srm,
        runner.alg.srm_fc,
        device=agent_cfg.device,
        path=export_model_dir,
        filename="srm.onnx"
    )
```

**Sources:** [scripts/co_rl/play.py:186-189]()

### Environment Configuration PDF

The environment configuration exports to a PDF document for reference:

```python
export_env_as_pdf(
    yaml_path=os.path.join(log_dir, "params", "env.yaml"),
    pdf_path=os.path.join(export_model_dir, "env.pdf")
)
```

**Sources:** [scripts/co_rl/play.py:192]()

---

## Video Recording

Video recording captures simulation rollouts for visualization and debugging.

### Video Configuration

Video recording uses the `gym.wrappers.RecordVideo` wrapper with the following parameters:

```python
if args_cli.video:
    video_kwargs = {
        "video_folder": os.path.join(log_dir, "videos", "play"),
        "step_trigger": lambda step: step == 0,
        "video_length": args_cli.video_length,
        "disable_logger": True,
    }
    env = gym.wrappers.RecordVideo(env, **video_kwargs)
```

**Sources:** [scripts/co_rl/play.py:133-142]()

### Video Recording Flow

```mermaid
graph TB
    ArgVideo["--video flag<br/>--video_length 200"]
    EnableCameras["args_cli.enable_cameras = True<br/>(required for recording)"]
    CreateEnv["gym.make(task, render_mode='rgb_array')"]
    WrapRecordVideo["gym.wrappers.RecordVideo<br/>(video_folder, step_trigger, video_length)"]
    
    InferenceLoop["Inference Loop<br/>(policy forward pass)"]
    CountTimesteps["timestep += 1"]
    CheckLength{"timestep ==<br/>video_length?"}
    Break["break<br/>(exit loop)"]
    SaveVideo["Video saved to<br/>logs/.../videos/play/"]
    
    ArgVideo --> EnableCameras
    EnableCameras --> CreateEnv
    CreateEnv --> WrapRecordVideo
    WrapRecordVideo --> InferenceLoop
    InferenceLoop --> CountTimesteps
    CountTimesteps --> CheckLength
    CheckLength -->|Yes| Break
    CheckLength -->|No| InferenceLoop
    Break --> SaveVideo
```

### Video Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `video_folder` | `{log_dir}/videos/play` | Output directory for videos |
| `step_trigger` | `lambda step: step == 0` | Record one video starting at step 0 |
| `video_length` | 200 | Number of simulation steps per video |
| `disable_logger` | `True` | Suppress RecordVideo logging |

**Sources:** [scripts/co_rl/play.py:22-23, 56-57, 133-142, 209-213]()

---

## Integration with Analyzer

The play script integrates with the `Analyzer` utility for collecting and exporting observation data during inference. Detailed documentation of the Analyzer is provided in [Data Collection and Analysis](#5.3).

### Analyzer Initialization

```python
if args_cli.analyze is not None:
    analyze_items = args_cli.analyze[0].split()
    analyzer = Analyzer(env=env, analyze_items=analyze_items, log_dir=log_dir)
```

**Sources:** [scripts/co_rl/play.py:144-146]()

### Data Collection in Inference Loop

```python
# Extract the relevant slices and convert to numpy
if args_cli.analyze is not None:
    analyzer.append(extras['observations']['obs_info'])
```

**Sources:** [scripts/co_rl/play.py:216-217]()

### Export After Inference

```python
if args_cli.analyze is not None:
    analyzer.export()
```

**Sources:** [scripts/co_rl/play.py:221-222]()

---

## Differences from Training Mode

The play script differs from the training script in several key aspects to optimize for evaluation rather than learning.

### Comparison Table

| Aspect | Training (`train.py`) | Inference (`play.py`) |
|--------|----------------------|----------------------|
| **Number of Environments** | 4096 (default) | 64 (default) |
| **Configuration Variant** | Base config (e.g., `FlamingoFlatEnvCfg`) | `_PLAY` config (e.g., `FlamingoFlatEnvCfg_PLAY`) |
| **Observation Noise** | Enabled (`enable_corruption: True`) | Disabled (`enable_corruption: False`) |
| **Domain Randomization** | Full ranges | Reduced ranges |
| **Episode Length** | Shorter (e.g., 10s) | Longer (e.g., 20s) |
| **Debug Visualization** | Disabled | Enabled |
| **Render Interval** | Skip frames | Every decimation step |
| **Runner Log Directory** | New timestamped directory | `None` (no new logs) |
| **Model Loading** | Optional resume from checkpoint | Always loads checkpoint |
| **Model Export** | Not performed | Automatic (TorchScript, ONNX) |
| **Video Recording** | Optional during training | Optional for evaluation |
| **Data Analysis** | Not supported | Optional via `--analyze` |
| **Inference Mode** | Training mode (gradients enabled) | `torch.inference_mode()` |

### Environment Creation Differences

```mermaid
graph LR
    subgraph "train.py"
        TrainTask["--task<br/>Isaac-Velocity-Flat-Flamingo-v1-ppo"]
        TrainConfig["FlamingoFlatEnvCfg<br/>(full randomization)"]
        TrainEnvs["gym.make<br/>num_envs: 4096"]
        TrainWrapper["CoRlVecEnvWrapper"]
        TrainRunner["OnPolicyRunner<br/>(log_dir: new_timestamp)"]
        TrainLoop["Learn Loop<br/>(gradient updates)"]
    end
    
    subgraph "play.py"
        PlayTask["--task<br/>Isaac-Velocity-Flat-Flamingo-Play-v1-ppo"]
        PlayConfig["FlamingoFlatEnvCfg_PLAY<br/>(reduced randomization)"]
        PlayEnvs["gym.make<br/>num_envs: 64"]
        PlayWrapper["CoRlVecEnvWrapper"]
        PlayRunner["OnPolicyRunner<br/>(log_dir: None)"]
        PlayLoad["runner.load(checkpoint)"]
        PlayLoop["Inference Loop<br/>(torch.inference_mode)"]
    end
    
    TrainTask --> TrainConfig --> TrainEnvs --> TrainWrapper --> TrainRunner --> TrainLoop
    PlayTask --> PlayConfig --> PlayEnvs --> PlayWrapper --> PlayRunner --> PlayLoad --> PlayLoop
```

**Sources:** [scripts/co_rl/train.py:86-171](), [scripts/co_rl/play.py:94-169]()

### Runner Initialization Differences

In `train.py`, the runner creates a new log directory and prepares for training:

```python
runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
runner.learn(num_learning_iterations=agent_cfg.max_iterations, init_at_random_ep_len=True)
```

In `play.py`, the runner has no log directory and immediately loads a checkpoint:

```python
runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=None, device=agent_cfg.device)
runner.load(resume_path)
policy = runner.get_inference_policy(device=env.unwrapped.device)
```

**Sources:** [scripts/co_rl/train.py:148-171](), [scripts/co_rl/play.py:152-169]()

---

## Summary

The `play.py` script provides a comprehensive evaluation and inference pipeline with the following capabilities:

1. **Checkpoint Loading**: Automatically locates and loads trained models from timestamped directories
2. **Play-Mode Configs**: Uses `_PLAY` configuration variants with reduced randomization and enabled visualization
3. **Multiple Algorithms**: Supports PPO, SRMPPO, and off-policy algorithms with appropriate runner selection
4. **Model Export**: Automatically exports to TorchScript (.pt), ONNX (.onnx), and SRM-ONNX formats
5. **Video Recording**: Captures simulation rollouts for visualization
6. **Data Collection**: Integrates with Analyzer for observation data export and visualization
7. **Inference Optimization**: Uses `torch.inference_mode()` and fewer environments for efficient evaluation

The play script serves as the bridge between training and deployment, enabling policy evaluation, visualization, and export to formats suitable for both Sim2Sim transfer (e.g., MuJoCo) and Sim2Real deployment on physical robots.

**Sources:** [scripts/co_rl/play.py:1-228](), [README.md:17-50, 90-98]()

---

# Page: Data Collection and Analysis

# Data Collection and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



## Purpose and Scope

This page documents the **Analyzer** utility for collecting observation data during simulation, exporting it to CSV files, and generating visualization plots. The Analyzer enables detailed analysis of robot behavior by tracking specified observations across episodes and environments.

For information about running simulations with trained policies, see [Evaluation and Inference](#5.2). For details on the observation system being analyzed, see [Observation System](#3.2).

**Sources:** [scripts/co_rl/play.py:1-228](), [scripts/co_rl/core/utils/analyzer.py:1-177]()

---

## Analyzer Utility Overview

The `Analyzer` class provides a framework for collecting, storing, and visualizing observation data during policy evaluation. It integrates with the play.py script to extract specific observations from the environment's observation manager and track them over time.

### Core Functionality

| Feature | Description | Code Reference |
|---------|-------------|----------------|
| **Data Collection** | Collects specified observations per timestep per environment | [scripts/co_rl/core/utils/analyzer.py:66-95]() |
| **Episode Management** | Automatically segments data by episode boundaries | [scripts/co_rl/core/utils/analyzer.py:88-95]() |
| **CSV Export** | Saves collected data to CSV files with joint names as headers | [scripts/co_rl/core/utils/analyzer.py:113-120]() |
| **Visualization** | Generates matplotlib plots for time-series and scatter analysis | [scripts/co_rl/core/utils/analyzer.py:122-177]() |
| **Scale Normalization** | Applies observation scales to convert data to physical units | [scripts/co_rl/core/utils/analyzer.py:49-56]() |

**Sources:** [scripts/co_rl/core/utils/analyzer.py:5-177]()

---

## Command-Line Usage

The Analyzer is activated via the `--analyze` argument in the play.py script:

```bash
# Analyze joint velocities and torques
python scripts/co_rl/play.py --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --load_run 2024-01-15_10-30-00 \
    --analyze "joint_vel joint_torque"

# Analyze commanded velocities
python scripts/co_rl/play.py --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --load_run 2024-01-15_10-30-00 \
    --analyze "cmd_vel"

# Analyze multiple observation terms
python scripts/co_rl/play.py --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --load_run 2024-01-15_10-30-00 \
    --analyze "joint_pos joint_vel joint_torque base_lin_vel base_ang_vel"
```

### Command-Line Arguments

| Argument | Type | Description |
|----------|------|-------------|
| `--analyze` | `str` (nargs="+") | Space-separated list of observation terms to analyze |
| `--video_length` | `int` | Number of timesteps to simulate (default: 200) |
| `--num_envs` | `int` | Number of parallel environments (default: 64) |

**Sources:** [scripts/co_rl/play.py:31-37](), [scripts/co_rl/play.py:144-146]()

---

## Data Collection Architecture

### Initialization and Configuration

```mermaid
graph TB
    subgraph "play.py Initialization"
        CLI["play.py --analyze<br/>cmd_vel joint_vel torque"]
        ParseArgs["args_cli.analyze<br/>['cmd_vel', 'joint_vel', 'torque']"]
        CreateAnalyzer["Analyzer.__init__()<br/>env, analyze_items, log_dir"]
    end
    
    subgraph "Analyzer Configuration"
        ObsManager["env.observation_manager<br/>active_terms['obs_info']"]
        ObsTerms["obs_info keys:<br/>cmd_vel, joint_vel, joint_torque, etc."]
        ObsDims["_group_obs_term_dim['obs_info']<br/>dimension per term"]
        ObsScales["obs_info_cfgs[i].scale<br/>normalization factors"]
        JointNames["scene['robot'].joint_names<br/>['left_hip_joint', ...]"]
    end
    
    subgraph "Internal State"
        DataStore["data_store = {<br/>  'joint_vel': [],<br/>  'joint_torque': []<br/>}"]
        RunningTraj["_running_trajectories = {<br/>  'joint_vel': [[], [], ..., []],<br/>  'joint_torque': [[], [], ..., []]<br/>} # per env"]
        ObsIndices["obs_indices = {<br/>  'cmd_vel': (0, 3),<br/>  'joint_vel': (3, 9),<br/>  ...}"]
    end
    
    CLI --> ParseArgs
    ParseArgs --> CreateAnalyzer
    CreateAnalyzer --> ObsManager
    ObsManager --> ObsTerms
    ObsManager --> ObsDims
    ObsManager --> ObsScales
    CreateAnalyzer --> JointNames
    
    ObsTerms --> DataStore
    ObsDims --> ObsIndices
    ObsScales --> DataStore
    JointNames --> DataStore
    
    DataStore --> RunningTraj
    
    style CLI fill:#f9f9f9
    style CreateAnalyzer fill:#f9f9f9
    style DataStore fill:#f9f9f9
```

**Diagram: Analyzer Initialization Process**

The Analyzer initialization extracts metadata from the environment's observation manager to configure data collection:

1. **Observation Metadata Extraction** [scripts/co_rl/core/utils/analyzer.py:16-23]()
   - `active_terms['obs_info']`: Dictionary of active observation functions
   - `_group_obs_term_cfgs['obs_info']`: Configuration objects containing scale parameters
   - `_group_obs_term_dim['obs_info']`: Dimension tuples for each observation term
   - `scene["robot"].joint_names`: Joint identifiers for CSV headers

2. **Index Mapping** [scripts/co_rl/core/utils/analyzer.py:42-47]()
   - Computes start/end indices for slicing the flat observation tensor
   - Stored in `obs_indices` dictionary: `{"joint_vel": (3, 9), ...}`

3. **Storage Initialization** [scripts/co_rl/core/utils/analyzer.py:39-64]()
   - `data_store`: Accumulates completed episode trajectories
   - `_running_trajectories`: Buffers ongoing episode data per environment

**Sources:** [scripts/co_rl/core/utils/analyzer.py:6-64](), [scripts/co_rl/play.py:144-146]()

---

## Data Collection Process

### Per-Timestep Data Flow

```mermaid
graph TB
    subgraph "Simulation Loop"
        Step["env.step(actions)<br/>returns obs, reward, done, extras"]
        ExtrasDict["extras['observations']['obs_info']<br/>tensor shape: [num_envs, obs_dim]"]
    end
    
    subgraph "Analyzer.append()"
        Convert["obs_info.cpu().numpy()<br/>convert to numpy array"]
        GetEpisodeLen["episode_length_buf.cpu().numpy()<br/>track episode progress"]
        
        subgraph "Per Observation Term"
            Slice["raw = obs[:, start:end]<br/>extract term slice"]
            Scale["scaled = raw * obs_scales[key]<br/>apply normalization"]
            Append["_running_trajectories[key][env_id]<br/>.append(scaled[env_id])"]
        end
        
        CheckDone["done_mask = <br/>(episode_lengths == max_episode_length - 1)"]
        SaveTraj["for env_id in done_mask:<br/>  traj = np.stack(running_traj)<br/>  data_store[key].append(traj)<br/>  clear running_traj[env_id]"]
    end
    
    Step --> ExtrasDict
    ExtrasDict --> Convert
    Convert --> GetEpisodeLen
    GetEpisodeLen --> Slice
    Slice --> Scale
    Scale --> Append
    Append --> CheckDone
    CheckDone --> SaveTraj
    
    style Step fill:#f9f9f9
    style Append fill:#f9f9f9
    style SaveTraj fill:#f9f9f9
```

**Diagram: Per-Timestep Data Collection Flow**

### Observation Extraction and Processing

The `append()` method is called at each simulation timestep to collect observation data:

**Step 1: Extract Observation Tensor** [scripts/co_rl/play.py:216-217]()
```python
# In play.py simulation loop
analyzer.append(extras['observations']['obs_info'])
```

The `obs_info` tensor contains all observation terms concatenated along the last dimension, with shape `[num_envs, total_obs_dim]`.

**Step 2: Slice and Scale Data** [scripts/co_rl/core/utils/analyzer.py:78-85]()
- For each analyzed term, extract the corresponding slice using precomputed indices
- Apply observation scales to convert from normalized values to physical units
- Example: joint velocities stored with scale `0.15` are multiplied by `0.15` to get rad/s

**Step 3: Buffer Per-Environment Trajectories** [scripts/co_rl/core/utils/analyzer.py:84-85]()
- Append each environment's observation to its running trajectory buffer
- Maintains separate lists for each of the `num_envs` parallel environments

**Step 4: Episode Boundary Detection** [scripts/co_rl/core/utils/analyzer.py:88-95]()
- When `episode_length_buf == max_episode_length - 1`, the episode is complete
- Stack the running trajectory into a numpy array: `[timesteps, obs_dim]`
- Move completed trajectory to `data_store` for export
- Clear the running trajectory buffer for that environment

**Sources:** [scripts/co_rl/core/utils/analyzer.py:66-95](), [scripts/co_rl/play.py:216-217]()

---

## Export and Visualization

### Export Process Overview

```mermaid
graph TB
    subgraph "Analyzer.export()"
        CheckData["Check data_store<br/>for each analyze_item"]
        Concatenate["data = np.concatenate(<br/>data_store[item], axis=0)<br/>combine all episodes"]
        CheckHeader["if data.shape[1] == len(joint_names):<br/>  header = joint_names<br/>else:<br/>  header = None"]
        SaveCSV["_save_csv(filename, data, header)<br/>np.savetxt with delimiter=','"]
        PlotAll["_plot_all()<br/>generate matplotlib plots"]
    end
    
    subgraph "CSV Output"
        CSVFile["logs/.../exported/joint_vel.csv<br/>shape: [total_timesteps, num_joints]"]
        CSVHeader["left_hip_joint,right_hip_joint,<br/>left_shoulder_joint,...]"]
    end
    
    subgraph "Plot Generation"
        DetectScatter["if analyze_items == <br/>{'joint_vel', 'joint_torque'}:<br/>  scatter plot"]
        TimeSeriesPlot["else:<br/>  line plots over time"]
        
        CreateSubplots["fig, axes = plt.subplots(<br/>rows, cols=4)<br/>one subplot per joint"]
        
        ScatterPlot["ax.scatter(torque, velocity)<br/>for each joint"]
        LinePlot["ax.plot(timesteps, values)<br/>for each observation term"]
    end
    
    CheckData --> Concatenate
    Concatenate --> CheckHeader
    CheckHeader --> SaveCSV
    SaveCSV --> CSVFile
    CSVFile --> CSVHeader
    
    CheckData --> PlotAll
    PlotAll --> DetectScatter
    DetectScatter --> TimeSeriesPlot
    DetectScatter --> CreateSubplots
    CreateSubplots --> ScatterPlot
    CreateSubplots --> LinePlot
    
    style SaveCSV fill:#f9f9f9
    style PlotAll fill:#f9f9f9
    style CSVFile fill:#f9f9f9
```

**Diagram: Export and Visualization Pipeline**

### CSV Export Format

The `_save_csv()` method generates CSV files with observation data:

**File Structure:**
```
logs/co_rl/Isaac-Velocity-Flat-Flamingo-v1/ppo/2024-01-15_10-30-00/exported/
├── joint_vel.csv
├── joint_torque.csv
└── cmd_vel.csv
```

**CSV Format with Joint Headers:**
```csv
left_hip_joint,right_hip_joint,left_shoulder_joint,right_shoulder_joint,left_leg_joint,right_leg_joint
0.12,-0.15,0.34,-0.32,0.78,-0.76
0.14,-0.16,0.36,-0.34,0.82,-0.80
...
```

Each row represents one timestep from one environment. All episodes from all environments are concatenated vertically, resulting in `[num_episodes * episode_length, num_joints]` shaped data.

**Sources:** [scripts/co_rl/core/utils/analyzer.py:97-120]()

---

## Visualization Types

### Time-Series Plots

When analyzing multiple observation terms (or a single non-velocity/torque pair), the Analyzer generates time-series line plots:

**Plot Layout** [scripts/co_rl/core/utils/analyzer.py:142-169]()
- Grid of subplots: 4 columns, rows = ceil(num_joints / 4)
- Each subplot shows one joint's trajectory over time
- Multiple observation terms plotted as separate lines
- X-axis: timesteps, Y-axis: observation values
- Title: joint name (e.g., "left_hip_joint")

**Plot Generation Logic:**
```python
# From analyzer.py:161-166
for key, data in data_dict.items():
    ax.plot(np.arange(data.shape[0]), data[:, i], label=key, linewidth=1)
ax.set_xlabel("Time step")
ax.set_ylabel("Value")
ax.legend(fontsize=7)
```

**Sources:** [scripts/co_rl/core/utils/analyzer.py:142-169]()

### Torque-Velocity Scatter Plots

When analyzing exactly `{'joint_vel', 'joint_torque'}`, the Analyzer creates scatter plots showing the torque-velocity relationship:

**Plot Purpose:**
- Visualize motor characteristics and control efficiency
- Identify torque-speed trade-offs
- Detect anomalies or inefficient operating points

**Plot Layout** [scripts/co_rl/core/utils/analyzer.py:150-161]()
- Same grid structure (4 columns)
- Each subplot shows one joint's torque-velocity pairs
- X-axis: torque (Nm), Y-axis: velocity (rad/s)
- Points represent individual timesteps across all episodes

**Plot Generation Logic:**
```python
# From analyzer.py:156-160
if is_scatter:
    x = data_dict['joint_torque'][:, i]
    y = data_dict['joint_vel'][:, i]
    ax.scatter(x, y, s=1, alpha=0.6)
    ax.set_xlabel("Torque")
    ax.set_ylabel("Velocity")
```

**Sources:** [scripts/co_rl/core/utils/analyzer.py:150-161]()

---

## Integration with Play Script

### Complete Usage Flow

```mermaid
graph TB
    subgraph "play.py Main Flow"
        ParseArgs["parse_args()<br/>--analyze joint_vel joint_torque"]
        LoadEnv["gym.make(task)<br/>create environment"]
        LoadModel["runner.load(resume_path)<br/>restore policy checkpoint"]
        
        CreateAnalyzer["if args_cli.analyze:<br/>  analyzer = Analyzer(<br/>    env, analyze_items, log_dir)"]
        
        WrapEnv["env = CoRlVecEnvWrapper(env)"]
        GetPolicy["policy = runner.get_inference_policy()"]
        
        SimLoop["while simulation_app.is_running():<br/>  actions = policy(obs)<br/>  obs, _, _, extras = env.step(actions)"]
        
        AppendData["if args_cli.analyze:<br/>  analyzer.append(<br/>    extras['observations']['obs_info'])"]
        
        CheckVideoLen["if timestep == video_length:<br/>  break"]
        
        ExportData["if args_cli.analyze:<br/>  analyzer.export()"]
        
        CloseEnv["env.close()"]
    end
    
    ParseArgs --> LoadEnv
    LoadEnv --> LoadModel
    LoadModel --> CreateAnalyzer
    CreateAnalyzer --> WrapEnv
    WrapEnv --> GetPolicy
    GetPolicy --> SimLoop
    SimLoop --> AppendData
    AppendData --> CheckVideoLen
    CheckVideoLen --> SimLoop
    CheckVideoLen --> ExportData
    ExportData --> CloseEnv
    
    style CreateAnalyzer fill:#f9f9f9
    style AppendData fill:#f9f9f9
    style ExportData fill:#f9f9f9
```

**Diagram: Analyzer Integration in play.py**

### Code Integration Points

**1. Initialization** [scripts/co_rl/play.py:144-146]()
```python
if args_cli.analyze is not None:
    analyze_items = args_cli.analyze[0].split()
    analyzer = Analyzer(env=env, analyze_items=analyze_items, log_dir=log_dir)
```

**2. Data Collection** [scripts/co_rl/play.py:216-217]()
```python
if args_cli.analyze is not None:
    analyzer.append(extras['observations']['obs_info'])
```

**3. Export** [scripts/co_rl/play.py:221-222]()
```python
if args_cli.analyze is not None:
    analyzer.export()
```

**Sources:** [scripts/co_rl/play.py:144-146](), [scripts/co_rl/play.py:216-217](), [scripts/co_rl/play.py:221-222]()

---

## Valid Observation Terms

The observation terms available for analysis depend on the environment's observation manager configuration. Terms must exist in the `obs_info` observation group.

### Common Observation Terms

| Term | Description | Typical Dimension | Scale |
|------|-------------|-------------------|-------|
| `joint_pos` | Joint positions | [num_joints] | 1.0 |
| `joint_vel` | Joint velocities | [num_joints] | 0.15 |
| `joint_torque` | Applied joint torques | [num_joints] | varies |
| `base_lin_vel` | Base linear velocity (body frame) | [3] | 1.0 |
| `base_ang_vel` | Base angular velocity (body frame) | [3] | 0.25 |
| `cmd_vel` | Commanded velocities | [3-4] | 1.0 |
| `projected_gravity` | Gravity vector in body frame | [3] | 1.0 |
| `height_scan` | Height scanner readings | [varies] | 1.0 |

### Validation

The Analyzer validates analyze_items during initialization [scripts/co_rl/core/utils/analyzer.py:29-33]():
```python
for item in self.analyze_items:
    if item not in self.obs_info:
        raise ValueError(
            f"[Analyzer] Invalid analyze item: '{item}' is not found in obs_info keys: {self.obs_info}"
        )
```

**Sources:** [scripts/co_rl/core/utils/analyzer.py:16-23](), [scripts/co_rl/core/utils/analyzer.py:29-33]()

---

## Output Files and Locations

### Directory Structure

When using the Analyzer with a loaded checkpoint, outputs are saved in the exported directory:

```
logs/co_rl/Isaac-Velocity-Flat-Flamingo-v1/ppo/2024-01-15_10-30-00/
├── exported/
│   ├── joint_vel.csv          # Collected joint velocity data
│   ├── joint_torque.csv       # Collected joint torque data
│   ├── cmd_vel.csv            # Commanded velocity data
│   ├── policy.pt              # Exported TorchScript model
│   ├── policy.onnx            # Exported ONNX model
│   └── env.pdf                # Environment configuration PDF
├── params/
│   ├── env.yaml
│   └── agent.yaml
└── videos/
    └── play/
        └── rl-video-episode-0.mp4
```

The `log_dir` is determined from the checkpoint path [scripts/co_rl/play.py:120]():
```python
log_dir = os.path.dirname(resume_path)
```

The Analyzer creates its export directory [scripts/co_rl/core/utils/analyzer.py:36-37]():
```python
self.log_dir = os.path.join(log_dir, "exported")
os.makedirs(self.log_dir, exist_ok=True)
```

**Sources:** [scripts/co_rl/play.py:120](), [scripts/co_rl/core/utils/analyzer.py:36-37]()

---

## Technical Implementation Details

### Episode Segmentation Logic

The Analyzer tracks episode boundaries using `episode_length_buf` from the environment:

**Episode Detection** [scripts/co_rl/core/utils/analyzer.py:88-95]()
```python
# Check if episode has ended for any environment
done_mask = (episode_lengths == self.max_episode_length - 1)
for env_id in np.where(done_mask)[0]:
    for key in self.analyze_items:
        traj = np.stack(self._running_trajectories[key][env_id], axis=0)
        self.data_store[key].append(traj)
        self._running_trajectories[key][env_id].clear()
```

This approach:
- Detects episode termination one timestep before reset
- Stacks buffered data into a numpy array of shape `[episode_length, obs_dim]`
- Stores complete episode in `data_store`
- Clears the running buffer for the next episode

**Sources:** [scripts/co_rl/core/utils/analyzer.py:88-95]()

### Scale Application

Observation scales are extracted from the observation manager configuration and applied during data collection:

**Scale Extraction** [scripts/co_rl/core/utils/analyzer.py:52-56]()
```python
self.obs_scales = {}
for i, key in enumerate(self.obs_info):
    cfg = self.obs_info_cfgs[i]
    scale = cfg.scale.cpu().numpy() if cfg.scale != None else np.ones(self.obs_info_dims[i][0])
    self.obs_scales[key] = scale
```

**Scale Application** [scripts/co_rl/core/utils/analyzer.py:80-82]()
```python
start, end = self.obs_indices[key]
raw = obs[:, start:end]
scaled = raw * self.obs_scales[key]
```

This ensures that exported data is in physical units (e.g., rad/s for velocities) rather than normalized training values.

**Sources:** [scripts/co_rl/core/utils/analyzer.py:52-56](), [scripts/co_rl/core/utils/analyzer.py:80-82]()

---

## Usage Examples

### Example 1: Analyze Joint Torques and Velocities

```bash
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --load_run 2024-01-15_10-30-00 \
    --analyze "joint_vel joint_torque" \
    --video_length 1000 \
    --num_envs 64
```

**Output:**
- `joint_vel.csv`: Joint velocities over 1000 timesteps × 64 environments
- `joint_torque.csv`: Joint torques over 1000 timesteps × 64 environments
- Scatter plot showing torque-velocity relationship for each joint

### Example 2: Track Velocity Commands

```bash
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Rough-Flamingo-v1-ppo \
    --load_run 2024-01-15_14-20-00 \
    --analyze "cmd_vel base_lin_vel base_ang_vel" \
    --video_length 2000
```

**Output:**
- `cmd_vel.csv`: Commanded velocities (lin_vel_x, lin_vel_y, ang_vel_z)
- `base_lin_vel.csv`: Actual base linear velocities
- `base_ang_vel.csv`: Actual base angular velocities
- Time-series plots comparing commanded vs. actual velocities

### Example 3: Monitor Joint Positions

```bash
python scripts/co_rl/play.py \
    --task Isaac-Position-Rough-Flamingo-stair-ppo \
    --load_run 2024-01-16_09-15-00 \
    --analyze "joint_pos" \
    --video_length 3000 \
    --num_envs 32
```

**Output:**
- `joint_pos.csv`: Joint position trajectories
- Time-series plots showing joint position evolution during stair climbing

**Sources:** [scripts/co_rl/play.py:31-37](), [scripts/co_rl/core/utils/analyzer.py:97-177]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py)

</details>



This document covers the advanced functionality available in the Isaac-RL-Two-wheel-Legged-Bot framework, including model export capabilities, constraint-based learning approaches, and extension configuration. For basic training and evaluation workflows, see [Training and Execution](#5). For information about standard locomotion tasks, see [Locomotion Tasks](#4).

## Model Export and Deployment

The framework provides comprehensive export capabilities for deploying trained policies to different platforms and formats. The export system supports both Sim2Real deployment to physical robots and Sim2Sim transfer to other simulation environments.

### Export System Architecture

```mermaid
graph TB
    subgraph "Export Pipeline"
        TrainedPolicy["Trained Policy<br/>(actor_critic)"]
        Normalizer["Empirical Normalizer<br/>(optional)"]
        
        TrainedPolicy --> JITExporter["_TorchPolicyExporter"]
        TrainedPolicy --> ONNXExporter["_OnnxPolicyExporter"]
        Normalizer --> JITExporter
        Normalizer --> ONNXExporter
        
        JITExporter --> JITFile["policy.pt<br/>(Torch JIT)"]
        ONNXExporter --> ONNXFile["policy.onnx<br/>(ONNX Format)"]
        
        TrainedPolicy --> SRMExporter["_OnnxSRMExporter"]
        SRMExporter --> SRMFile["srm.onnx<br/>(SRM Module)"]
        
        EnvConfig["Environment Config"] --> PDFExporter["export_env_as_pdf"]
        PDFExporter --> PDFFile["env.pdf<br/>(Documentation)"]
    end
    
    subgraph "Deployment Targets"
        JITFile --> Sim2Real["Real Robot<br/>Deployment"]
        ONNXFile --> Sim2Sim["Other Simulators<br/>(MuJoCo, etc.)"]
        SRMFile --> RecurrentDeployment["Recurrent Policy<br/>Deployment"]
        PDFFile --> Documentation["Parameter<br/>Documentation"]
    end
    
    subgraph "Policy Types"
        FFPolicy["Feed-Forward<br/>Policy"]
        RecurrentPolicy["Recurrent Policy<br/>(LSTM/GRU)"]
        SRMPolicy["SRM Policy<br/>(SRMPPO)"]
    end
    
    FFPolicy --> JITExporter
    RecurrentPolicy --> JITExporter
    SRMPolicy --> SRMExporter
```

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:1-575](), [scripts/co_rl/core/wrapper/__init__.py:8]()

### Policy Export Functions

The export system provides several key functions for different deployment scenarios:

| Export Function | Purpose | Output Format | Use Case |
|----------------|---------|---------------|----------|
| `export_policy_as_jit` | Torch JIT export | `.pt` | Real robot deployment |
| `export_policy_as_onnx` | ONNX export | `.onnx` | Cross-platform deployment |
| `export_srm_as_onnx` | SRM module export | `.onnx` | Recurrent policy deployment |
| `export_env_as_pdf` | Environment documentation | `.pdf` | Parameter documentation |

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:294-323](), [scripts/co_rl/core/wrapper/exporter.py:325-343](), [scripts/co_rl/core/wrapper/exporter.py:45-292]()

### Recurrent Policy Export

The framework supports exporting recurrent policies that use LSTM or GRU networks, with specialized handling for hidden states:

```mermaid
graph LR
    subgraph "Recurrent Policy Structure"
        Input["Observation Input"] --> Normalizer["Empirical Normalizer"]
        Normalizer --> RNN["RNN Layer<br/>(LSTM/GRU)"]
        HiddenState["Hidden State<br/>(h_in, c_in)"] --> RNN
        RNN --> HiddenOut["Hidden Output<br/>(h_out, c_out)"]
        RNN --> Actor["Actor Network"]
        Actor --> Actions["Action Output"]
    end
    
    subgraph "Export Process"
        RNN --> TorchExport["_TorchPolicyExporter<br/>forward_lstm()"]
        RNN --> ONNXExport["_OnnxPolicyExporter<br/>forward_lstm()"]
        TorchExport --> JITOutput["JIT with Memory<br/>reset() method"]
        ONNXExport --> ONNXOutput["ONNX with State I/O"]
    end
```

The `_TorchPolicyExporter` class handles LSTM/GRU state management with automatic memory reset functionality [scripts/co_rl/core/wrapper/exporter.py:350-395](), while the `_OnnxPolicyExporter` exposes hidden states as explicit inputs and outputs [scripts/co_rl/core/wrapper/exporter.py:397-460]().

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:350-395](), [scripts/co_rl/core/wrapper/exporter.py:397-460](), [scripts/co_rl/core/wrapper/exporter.py:370-376]()

### SRM (Spatial Representation Module) Export

For SRMPPO policies, the framework provides specialized export functionality for the SRM component:

```mermaid
graph TB
    subgraph "SRM Export Architecture"
        SRMModule["SRM Module<br/>(GRU/LSTM/Sequential)"] --> SRMExporter["_OnnxSRMExporter"]
        SRMFCLayer["SRM FC Layer"] --> SRMExporter
        
        SRMExporter --> TypeCheck{"SRM Type?"}
        TypeCheck -->|"GRU"| GRUExport["GRU Export<br/>with hidden state"]
        TypeCheck -->|"LSTM"| LSTMExport["LSTM Export<br/>with cell state"]
        TypeCheck -->|"Sequential"| MLPExport["MLP Export<br/>no hidden state"]
        
        GRUExport --> ONNXOut["srm.onnx"]
        LSTMExport --> ONNXOut
        MLPExport --> ONNXOut
    end
    
    subgraph "SRM Dimensions"
        InputDim["input_dim"]
        HiddenDim["hidden_dim"]
        OutputDim["output_dim"]
        NumLayers["num_layers"]
    end
    
    InputDim --> SRMExporter
    HiddenDim --> SRMExporter
    OutputDim --> SRMExporter
    NumLayers --> SRMExporter
```

The `_OnnxSRMExporter` automatically detects the SRM architecture type and handles dimension extraction from state dictionaries [scripts/co_rl/core/wrapper/exporter.py:462-575]().

**Sources:** [scripts/co_rl/core/wrapper/exporter.py:462-575](), [scripts/co_rl/core/wrapper/exporter.py:474-487](), [scripts/co_rl/core/wrapper/exporter.py:520-541]()

## Constraint-Based Learning

The framework implements a Constraints as Termination (CaT) approach for training complex behaviors like backflips while maintaining safety constraints.

### Constraint System Architecture

```mermaid
graph TB
    subgraph "Constraint Framework"
        ConstraintTermCfg["ConstraintTermCfg"] --> ConstraintManager["Constraint Manager"]
        ConstraintManager --> ConstraintEval["Constraint Evaluation"]
        ConstraintEval --> TerminationDecision{"Constraint<br/>Violated?"}
        
        TerminationDecision -->|"Yes"| ConstraintTerm["Constraint Termination<br/>(time_out='constraint')"]
        TerminationDecision -->|"No"| ContinueEpisode["Continue Episode"]
        
        ConstraintTerm --> PenaltyReward["Penalty Reward<br/>(termination_penalty)"]
    end
    
    subgraph "Backflip Task Constraints"
        BaseContact["base_contact<br/>illegal_contact_hard()"]
        TerrainBounds["terrain_out_of_bounds<br/>terrain_out_of_bounds_cons()"]
        TimeOut["time_out<br/>time_out_cons()"]
        
        BaseContact --> ConstraintManager
        TerrainBounds --> ConstraintManager
        TimeOut --> ConstraintManager
    end
    
    subgraph "Constraint Parameters"
        PMax["p_max: 1.0<br/>(constraint probability)"]
        Threshold["threshold: 1.0<br/>(contact force limit)"]
        DistanceBuffer["distance_buffer: 3.0<br/>(terrain boundary)"]
        
        PMax --> BaseContact
        Threshold --> BaseContact
        DistanceBuffer --> TerrainBounds
    end
```

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:71-89](), [lab/flamingo/isaaclab/isaaclab.managers:11]()

### Backflip Task Configuration

The backflip task demonstrates advanced constraint-based learning with specialized reward functions and safety constraints:

```mermaid
graph LR
    subgraph "Backflip Reward Structure"
        SafetyRewards["Safety Rewards"] --> JointLimits["dof_pos_limits_*<br/>weight: -1.0"]
        SafetyRewards --> UndesiredContacts["undesired_contacts<br/>weight: -0.5"]
        SafetyRewards --> TorqueLimits["applied_torque_limits<br/>weight: -0.1"]
        
        BackflipRewards["Backflip Rewards"] --> AngVelY["reward_ang_vel_y<br/>weight: 7.0"]
        BackflipRewards --> LinVelZ["reward_linear_vel_z<br/>weight: 7.0"]
        BackflipRewards --> CompleteFlip["reward_complete_backflip<br/>weight: 200.0"]
        
        PenaltyRewards["Penalty Rewards"] --> FlatOrient["flat_orientation_l2_backflip<br/>weight: -10.0"]
        PenaltyRewards --> OverHeight["penalty_over_height<br/>weight: -50.0"]
        PenaltyRewards --> ActionSymmetry["penalty_action_symmetry<br/>weight: -5.0"]
    end
    
    subgraph "Constraint Configuration"
        BaseContactConstraint["base_contact<br/>sensor: base_link, shoulder_link, leg_link<br/>p_max: 1.0"]
        TerrainConstraint["terrain_out_of_bounds<br/>distance_buffer: 3.0"]
        TimeoutConstraint["time_out<br/>truncate termination"]
    end
```

The backflip configuration uses specialized reward functions defined in the `backflip_mdp` module [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:19]() and implements constraints that terminate episodes when safety violations occur [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:83-88]().

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:92-217](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:71-89]()

### Event-Driven Commands

The constraint-based framework includes event-driven command systems for complex behaviors:

```mermaid
graph TB
    subgraph "Command System"
        BackflipCommandCfg["BackflipCommandCfg"] --> AssetName["asset_name: 'robot'"]
        BackflipCommandCfg --> ResamplingTime["resampling_time_range: (2.0, 2.0)"]
        BackflipCommandCfg --> DebugVis["debug_vis: True"]
        
        BackflipCommandCfg --> CommandResampling["Command Resampling<br/>Every 2.0 seconds"]
        CommandResampling --> BackflipTrigger["Backflip Trigger<br/>Event"]
    end
    
    subgraph "Episode Configuration"
        EpisodeLength["episode_length_s: 3.5"] --> ShortEpisodes["Short Episodes<br/>for Quick Learning"]
        BaseVelocityCmd["base_velocity commands<br/>all set to (0.0, 0.0)"] --> StationaryBase["Stationary Base<br/>for Backflip Focus"]
    end
```

The backflip task uses a specialized command configuration that triggers backflip behaviors at regular intervals [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:25-30]() and constrains base velocity commands to focus on vertical rotation [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:285-291]().

**Sources:** [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:25-30](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:285-291](), [lab/flamingo/tasks/constraint_based/locomotion/velocity/flamingo_env/flat_env/back_flip/flat_env_back_flip_cfg.py:231]()

## Extension Configuration

The lab.flamingo extension is configured through TOML files that define dependencies, module structure, and project metadata.

### Extension Structure

```mermaid
graph TB
    subgraph "Extension Configuration"
        ExtensionTOML["config/extension.toml"] --> PackageInfo["Package Information<br/>version: 1.2.0<br/>category: lab"]
        ExtensionTOML --> Dependencies["Dependencies<br/>isaaclab, isaaclab_assets<br/>isaaclab_mimic, isaaclab_rl<br/>isaaclab_tasks"]
        ExtensionTOML --> PythonModule["Python Module<br/>name: lab.flamingo"]
        ExtensionTOML --> LabSettings["Lab Settings<br/>(apt_deps, ros_ws)"]
    end
    
    subgraph "Project Configuration"
        PyprojectTOML["pyproject.toml"] --> BuildSystem["Build System<br/>setuptools, toml"]
        PyprojectTOML --> IsortConfig["Import Sorting<br/>black profile, 120 chars"]
        PyprojectTOML --> PyrightConfig["Type Checking<br/>Python 3.10, Linux"]
    end
    
    subgraph "Import Organization"
        Sections["Import Sections"] --> Future["FUTURE"]
        Sections --> Stdlib["STDLIB"]
        Sections --> ThirdParty["THIRDPARTY"]
        Sections --> IsaacLabParty["ISAACLABPARTY"]
        Sections --> FirstParty["FIRSTPARTY"]
        Sections --> LocalFolder["LOCALFOLDER"]
    end
```

**Sources:** [config/extension.toml:1-43](), [pyproject.toml:1-86]()

### Dependency Management

The extension configuration defines explicit dependencies on Isaac Lab components:

| Dependency | Purpose |
|------------|---------|
| `isaaclab` | Core Isaac Lab framework |
| `isaaclab_assets` | Asset management system |
| `isaaclab_mimic` | Mimicry capabilities |
| `isaaclab_rl` | Reinforcement learning algorithms |
| `isaaclab_tasks` | Task definition framework |

The extension is registered as `lab.flamingo` [config/extension.toml:32]() and includes metadata for repository management [config/extension.toml:17]().

**Sources:** [config/extension.toml:21-28](), [config/extension.toml:32](), [config/extension.toml:14-17]()

### Code Quality Configuration

The project includes comprehensive code quality tools configuration:

```mermaid
graph LR
    subgraph "Code Quality Tools"
        Isort["isort Configuration"] --> AtomicSorting["atomic: true<br/>profile: black<br/>line_length: 120"]
        Isort --> PackageGrouping["group_by_package: true<br/>py_version: 310"]
        
        Pyright["pyright Configuration"] --> TypeChecking["typeCheckingMode: basic<br/>pythonVersion: 3.10<br/>pythonPlatform: Linux"]
        Pyright --> ErrorReporting["reportMissingImports: none<br/>reportOptionalMemberAccess: warning"]
    end
    
    subgraph "Known Packages"
        ThirdPartyPkgs["isaacsim.core.api<br/>omni.replicator.core<br/>pxr, warp, carb"]
        IsaacLabPkgs["isaaclab<br/>isaaclab_tasks<br/>isaaclab_assets"]
        FirstPartyPkgs["lab.flaingo"]
    end
```

The configuration enables consistent code formatting and type checking while accommodating Isaac Lab's specific import patterns [pyproject.toml:51-57]() and handling missing module stubs common in robotics frameworks [pyproject.toml:80-82]().

**Sources:** [pyproject.toml:5-61](), [pyproject.toml:63-86](), [pyproject.toml:51-57]()

---

# Page: Model Export and Deployment

# Model Export and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This document covers the model export and deployment system for trained reinforcement learning policies in the Isaac-RL-Two-wheel-Legged-Bot framework. The export system enables deployment of trained Flamingo robot policies to various targets including real hardware (Sim2Real), other simulators (Sim2Sim), and different inference frameworks.

For information about training policies, see [Training Scripts](#5.1). For evaluation and testing of exported models, see [Evaluation and Play](#5.2).

## Export Formats

The framework supports multiple export formats to accommodate different deployment scenarios and inference requirements.

### Supported Export Formats

| Format | Use Case | Features | Target Platforms |
|--------|----------|----------|------------------|
| **Torch JIT** | High-performance inference | Script compilation, mobile deployment | PyTorch environments, mobile devices |
| **ONNX** | Cross-platform deployment | Framework interoperability | ONNX Runtime, TensorRT, various ML frameworks |
| **PDF Reports** | Documentation and analysis | Environment configuration export | Human review, documentation |

### Export Format Capabilities

```mermaid
graph TB
    subgraph "Policy Types"
        RecurrentPolicy["Recurrent Policies<br/>(LSTM/GRU)"]
        FeedforwardPolicy["Feedforward Policies<br/>(MLP)"]
        SRMPolicy["SRM Policies<br/>(Sequential Recurrent Memory)"]
    end
    
    subgraph "Export Formats"
        JIT["Torch JIT<br/>(.pt files)"]
        ONNX["ONNX<br/>(.onnx files)"]
        PDF["PDF Reports<br/>(.pdf files)"]
    end
    
    subgraph "Algorithm Support"
        OnPolicy["On-Policy<br/>(PPO, SRMPPO)"]
        OffPolicy["Off-Policy<br/>(SAC, TQC)"]
    end
    
    RecurrentPolicy --> JIT
    RecurrentPolicy --> ONNX
    FeedforwardPolicy --> JIT
    FeedforwardPolicy --> ONNX
    SRMPolicy --> ONNX
    
    OnPolicy --> RecurrentPolicy
    OnPolicy --> FeedforwardPolicy
    OffPolicy --> FeedforwardPolicy
    OffPolicy --> SRMPolicy
    
    JIT -.->|"Memory state management"| RecurrentPolicy
    ONNX -.->|"Cross-platform deployment"| FeedforwardPolicy
```

Sources: [scripts/co_rl/core/wrapper/exporter.py:1-575]()

## Export Workflow

The export process transforms trained actor-critic models into deployment-ready formats while preserving normalization and memory states for recurrent policies.

### Export Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Trained Model Components"
        ActorCritic["actor_critic<br/>(Trained Model)"]
        Normalizer["normalizer<br/>(Observation Normalizer)"]
        Memory["memory_a<br/>(Recurrent Memory)"]
    end
    
    subgraph "Export Functions"
        JitExport["export_policy_as_jit()"]
        OnnxExport["export_policy_as_onnx()"]
        SrmExport["export_srm_as_onnx()"]
        PdfExport["export_env_as_pdf()"]
    end
    
    subgraph "Exporter Classes"
        TorchExporter["_TorchPolicyExporter"]
        OnnxExporter["_OnnxPolicyExporter"]
        SrmExporter["_OnnxSRMExporter"]
    end
    
    subgraph "Output Files"
        JitFile["policy.pt"]
        OnnxFile["policy.onnx"]
        SrmFile["srm.onnx"]
        PdfFile["environment_.pdf"]
    end
    
    ActorCritic --> JitExport
    ActorCritic --> OnnxExport
    Normalizer --> JitExport
    Normalizer --> OnnxExport
    Memory --> SrmExport
    
    JitExport --> TorchExporter
    OnnxExport --> OnnxExporter
    SrmExport --> SrmExporter
    
    TorchExporter --> JitFile
    OnnxExporter --> OnnxFile
    SrmExporter --> SrmFile
    PdfExport --> PdfFile
```

Sources: [scripts/co_rl/core/wrapper/exporter.py:294-343](), [scripts/co_rl/core/wrapper/__init__.py:8]()

### Memory State Handling

The export system handles different memory architectures for recurrent policies:

```mermaid
graph LR
    subgraph "Memory Types"
        LSTM["LSTM Memory<br/>(hidden_state, cell_state)"]
        GRU["GRU Memory<br/>(hidden_state)"]
        MLP["MLP<br/>(stateless)"]
    end
    
    subgraph "Export Behavior"
        LstmExport["LSTM Export<br/>Dual state tracking"]
        GruExport["GRU Export<br/>Single state tracking"]
        MlpExport["MLP Export<br/>Direct forward pass"]
    end
    
    subgraph "Runtime State Management"
        StateReset["reset() method"]
        StateUpdate["State persistence"]
        StatelessOp["Stateless operation"]
    end
    
    LSTM --> LstmExport
    GRU --> GruExport
    MLP --> MlpExport
    
    LstmExport --> StateReset
    LstmExport --> StateUpdate
    GruExport --> StateReset
    GruExport --> StateUpdate
    MlpExport --> StatelessOp
```

Sources: [scripts/co_rl/core/wrapper/exporter.py:356-388](), [scripts/co_rl/core/wrapper/exporter.py:520-541]()

## Deployment Targets

The exported models can be deployed to various target platforms and execution environments.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Export Outputs"
        JitModel["policy.pt<br/>(Torch JIT)"]
        OnnxModel["policy.onnx<br/>(ONNX)"]
        SrmModel["srm.onnx<br/>(SRM ONNX)"]
    end
    
    subgraph "Sim2Real Deployment"
        RealRobot["Real Flamingo Robot"]
        EdgeDevice["Edge Computing Device"]
        RTInference["Real-time Inference"]
    end
    
    subgraph "Sim2Sim Deployment"
        MuJoCo["MuJoCo Simulator"]
        OtherSims["Other Physics Simulators"]
        CloudInference["Cloud Inference"]
    end
    
    subgraph "Inference Frameworks"
        PyTorch["PyTorch Runtime"]
        OnnxRuntime["ONNX Runtime"]
        TensorRT["TensorRT"]
        Mobile["Mobile Deployment"]
    end
    
    JitModel --> PyTorch
    JitModel --> Mobile
    OnnxModel --> OnnxRuntime
    OnnxModel --> TensorRT
    SrmModel --> OnnxRuntime
    
    PyTorch --> RealRobot
    OnnxRuntime --> EdgeDevice
    TensorRT --> RTInference
    
    PyTorch --> MuJoCo
    OnnxRuntime --> OtherSims
    TensorRT --> CloudInference
```

Sources: [scripts/co_rl/core/wrapper/exporter.py:294-575]()

## Implementation Details

### Core Exporter Classes

The export system is implemented through specialized exporter classes that handle different model architectures and output formats.

#### Torch JIT Exporter

The `_TorchPolicyExporter` class handles conversion to Torch JIT format:

```mermaid
classDiagram
    class _TorchPolicyExporter {
        +actor: nn.Module
        +normalizer: nn.Module
        +is_recurrent: bool
        +rnn: nn.Module
        +hidden_state: torch.Tensor
        +cell_state: torch.Tensor
        +forward(x)
        +forward_lstm(x)
        +reset()
        +reset_memory()
        +export(path, filename)
    }
    
    class TorchJITScript {
        +traced_script_module
        +save()
    }
    
    _TorchPolicyExporter --> TorchJITScript : "torch.jit.script()"
```

Key features:
- Deep copies actor and normalizer components
- Manages LSTM/GRU hidden states for recurrent policies
- Provides `reset()` method for state initialization
- Supports both feedforward and recurrent architectures

Sources: [scripts/co_rl/core/wrapper/exporter.py:350-395]()

#### ONNX Policy Exporter

The `_OnnxPolicyExporter` class handles ONNX conversion:

```mermaid
classDiagram
    class _OnnxPolicyExporter {
        +actor: nn.Module
        +normalizer: nn.Module
        +is_recurrent: bool
        +rnn: nn.Module
        +verbose: bool
        +forward(x)
        +forward_lstm(x_in, h_in, c_in)
        +export(path, filename)
    }
    
    class ONNXExport {
        +input_names: List[str]
        +output_names: List[str]
        +dynamic_axes: Dict
        +opset_version: int
    }
    
    _OnnxPolicyExporter --> ONNXExport : "torch.onnx.export()"
```

Algorithm-specific handling:
- On-policy algorithms: `self.actor[0].in_features`
- Off-policy algorithms: `self.actor.input_layer.in_features`

Sources: [scripts/co_rl/core/wrapper/exporter.py:397-460]()

#### SRM ONNX Exporter

The `_OnnxSRMExporter` specializes in Sequential Recurrent Memory models:

```mermaid
classDiagram
    class _OnnxSRMExporter {
        +srm_net: str
        +num_layers: int
        +hidden_dim: int
        +input_dim: int
        +output_dim: int
        +srm: nn.Module
        +srm_fc: nn.Linear
        +forward(obs, h_in)
        +export(path, filename)
    }
    
    class SRMTypes {
        <<enumeration>>
        GRU
        LSTM
        SEQUENTIAL
    }
    
    _OnnxSRMExporter --> SRMTypes : "supports"
```

Supported architectures:
- **GRU**: Gated Recurrent Units with hidden state
- **LSTM**: Long Short-Term Memory with hidden and cell states  
- **Sequential**: Multi-layer perceptron with ReLU activations

Sources: [scripts/co_rl/core/wrapper/exporter.py:462-575]()

### Export Function Interface

The public API provides simple functions for different export operations:

| Function | Parameters | Output | Use Case |
|----------|------------|--------|----------|
| `export_policy_as_jit` | `actor_critic`, `normalizer`, `path`, `filename` | `.pt` file | PyTorch deployment |
| `export_policy_as_onnx` | `actor_critic`, `path`, `normalizer`, `filename`, `verbose` | `.onnx` file | Cross-platform deployment |
| `export_srm_as_onnx` | `srm`, `srm_fc`, `device`, `path`, `filename`, `verbose` | `.onnx` file | SRM model deployment |
| `export_env_as_pdf` | `yaml_path`, `pdf_path` | `.pdf` file | Environment documentation |

Sources: [scripts/co_rl/core/wrapper/exporter.py:294-323](), [scripts/co_rl/core/wrapper/exporter.py:325-343]()

### Model Architecture Detection

The export system automatically detects model architecture and applies appropriate export strategies:

```mermaid
flowchart TD
    ModelInput["Input Model<br/>(actor_critic)"]
    
    ArchCheck{{"is_recurrent?"}}
    AlgoCheck{{"Algorithm Type?"}}
    
    RecurrentPath["Recurrent Export<br/>(LSTM/GRU handling)"]
    FeedforwardPath["Feedforward Export<br/>(Direct MLP)"]
    
    OnPolicyCheck["On-Policy<br/>(actor[0].in_features)"]
    OffPolicyCheck["Off-Policy<br/>(actor.input_layer.in_features)"]
    
    ModelInput --> ArchCheck
    ArchCheck -->|"True"| RecurrentPath
    ArchCheck -->|"False"| AlgoCheck
    
    AlgoCheck --> OnPolicyCheck
    AlgoCheck --> OffPolicyCheck
    
    RecurrentPath --> |"LSTM"| "hidden_state + cell_state"
    RecurrentPath --> |"GRU"| "hidden_state only"
    
    OnPolicyCheck --> FeedforwardPath
    OffPolicyCheck --> FeedforwardPath
```

Sources: [scripts/co_rl/core/wrapper/exporter.py:443-459]()

## Environment Documentation Export

The system also supports exporting environment configurations to PDF format for documentation and analysis purposes.

### PDF Export Features

The `export_env_as_pdf` function generates comprehensive environment documentation:

- **Scene Robot Actuators**: Actuator configurations and parameters
- **Actions**: Action space definitions and scaling
- **Rewards**: Reward function weights and parameters  
- **Events**: Event configurations and triggers

The PDF export uses ReportLab to create structured tables with:
- Hierarchical organization with cell spanning
- Professional styling with headers and formatting
- Page numbering and structured layout
- Comprehensive parameter coverage

Sources: [scripts/co_rl/core/wrapper/exporter.py:45-293]()

---

# Page: Observation Stacking

# Observation Stacking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/observations.py)

</details>



## Purpose and Scope

This document explains the observation stacking feature in the lab.flamingo extension, which enables temporal buffering of proprioceptive observations to provide policy and value networks with historical state information. Observation stacking is controlled by the `--num_policy_stacks` and `--num_critic_stacks` command-line arguments and divides observations into four distinct groups with different stacking and noise characteristics.

For information about the observation functions themselves and sensor data processing, see [Observation System](#3.2). For training execution and command-line arguments, see [Training Pipeline](#5.1).

## Four-Group Observation Architecture

The lab.flamingo extension implements a sophisticated observation architecture that separates observations into four distinct groups, each serving a specific purpose in the actor-critic learning framework.

### Observation Group Structure

```mermaid
graph TB
    subgraph "Sensor Data Sources"
        Robot["Robot State<br/>joint_pos, joint_vel<br/>root_link data"]
        Sensors["Height Scanners<br/>height_scan<br/>base_height_scan<br/>wheel_height_scan"]
        Contact["Contact Sensors<br/>is_contact<br/>feet_air_time"]
        Commands["Command Manager<br/>velocity_commands<br/>roll_pitch_commands<br/>event_commands"]
    end
    
    subgraph "Stack Groups (Temporal Buffer)"
        StackPolicy["stack_policy<br/>(StackPolicyCfg)<br/>• Proprioceptive data<br/>• Temporal buffering<br/>• Noise corruption<br/>• For actor network"]
        StackCritic["stack_critic<br/>(StackCriticCfg)<br/>• Same as stack_policy<br/>• Temporal buffering<br/>• NO noise (clean)<br/>• For critic network"]
    end
    
    subgraph "None-Stack Groups (Current Frame)"
        NoneStackPolicy["none_stack_policy<br/>(NoneStackPolicyCfg)<br/>• Exteroceptive data<br/>• Commands<br/>• Current frame only<br/>• Noise corruption"]
        NoneStackCritic["none_stack_critic<br/>(NoneStackCriticCfg)<br/>• Same as none_stack_policy<br/>• Privileged information<br/>• Current frame only<br/>• NO noise (clean)"]
    end
    
    subgraph "Neural Networks"
        Actor["Policy Network<br/>(Actor)"]
        Critic["Value Network<br/>(Critic)"]
    end
    
    Robot --> StackPolicy
    Robot --> StackCritic
    
    Sensors --> NoneStackPolicy
    Sensors --> NoneStackCritic
    Contact --> NoneStackPolicy
    Contact --> NoneStackCritic
    Commands --> NoneStackPolicy
    Commands --> NoneStackCritic
    Robot --> NoneStackCritic
    
    StackPolicy --> Actor
    NoneStackPolicy --> Actor
    StackCritic --> Critic
    NoneStackCritic --> Critic
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:192-378]()

### Group Characteristics Table

| Group Name | Stacking | Noise | Network | Content Type | Purpose |
|------------|----------|-------|---------|--------------|---------|
| `stack_policy` | Yes | Yes | Actor | Proprioceptive | Robust policy learning with temporal context |
| `none_stack_policy` | No | Yes | Actor | Exteroceptive + Commands | Current environmental perception |
| `stack_critic` | Yes | No | Critic | Proprioceptive | Accurate value estimation with history |
| `none_stack_critic` | No | No | Critic | Exteroceptive + Privileged | Enhanced critic with full information |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:196-377]()

## Temporal Buffering Mechanism

Observation stacking creates a temporal buffer that stores observations across multiple timesteps. The buffer depth is controlled by the `num_policy_stacks` and `num_critic_stacks` parameters, allowing the networks to learn from historical state trajectories.

### Buffer Management Flow

```mermaid
graph LR
    subgraph "Time t-2"
        Obs_t2["Observations<br/>joint_pos: [0.1, 0.2]<br/>joint_vel: [0.3, 0.4]<br/>ang_vel: [0.05, 0.1, 0.15]"]
    end
    
    subgraph "Time t-1"
        Obs_t1["Observations<br/>joint_pos: [0.15, 0.22]<br/>joint_vel: [0.35, 0.42]<br/>ang_vel: [0.06, 0.11, 0.16]"]
    end
    
    subgraph "Time t (current)"
        Obs_t["Observations<br/>joint_pos: [0.18, 0.25]<br/>joint_vel: [0.38, 0.45]<br/>ang_vel: [0.07, 0.12, 0.17]"]
    end
    
    subgraph "Stacked Buffer (num_stacks=3)"
        Buffer["Concatenated Vector<br/>[0.1, 0.2, 0.3, 0.4, 0.05, 0.1, 0.15,<br/>0.15, 0.22, 0.35, 0.42, 0.06, 0.11, 0.16,<br/>0.18, 0.25, 0.38, 0.45, 0.07, 0.12, 0.17]<br/>Shape: [num_envs, obs_dim × num_stacks]"]
    end
    
    Obs_t2 --> Buffer
    Obs_t1 --> Buffer
    Obs_t --> Buffer
    
    Buffer --> Network["Neural Network<br/>(Policy or Critic)"]
```

### Stacking Configuration

The number of stacked frames is specified via command-line arguments:

```bash
# Training with 2 stacked frames for both policy and critic
python scripts/co_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --algo ppo \
    --num_policy_stacks 2 \
    --num_critic_stacks 2 \
    --num_envs 4096 \
    --headless

# Playing with matching stack configuration
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo \
    --algo ppo \
    --num_policy_stacks 2 \
    --num_critic_stacks 2 \
    --num_envs 64 \
    --load_run 2025-03-16_17-09-35
```

**Sources:** [README.md:84-98]()

## Stack Group Observations

The `stack_policy` and `stack_critic` groups contain proprioceptive observations that are temporally stacked. These observations represent the internal state of the robot and benefit from historical context.

### Stack Policy Configuration

```mermaid
graph TB
    subgraph "StackPolicyCfg Observations"
        HipShoulder["hip_shoulder_joint_pos<br/>joint_pos()<br/>joint_names: [.*_hip_joint, .*_shoulder_joint]"]
        
        Leg["leg_joint_pos<br/>joint_pos_leg_gear()<br/>joint_names: [.*_leg_joint]<br/>gear_ratio: -1.5"]
        
        HipShoulderVel["hip_shoulder_joint_vel<br/>joint_vel()<br/>scale: 0.15"]
        
        LegVel["joint_vel<br/>joint_vel_leg_gear()<br/>gear_ratio: -1.5<br/>scale: 0.15"]
        
        WheelVel["wheel_joint_vel<br/>joint_vel()<br/>joint_names: [.*_wheel_joint]<br/>scale: 0.15"]
        
        AngVel["base_ang_vel<br/>base_ang_vel_link()<br/>noise: Unoise(-0.15, 0.15)<br/>scale: 0.25"]
        
        Gravity["base_projected_gravity<br/>projected_gravity()<br/>noise: Unoise(-0.05, 0.05)"]
        
        Actions["actions<br/>last_action()"]
    end
    
    subgraph "Temporal Buffer"
        Stack["Stacked across<br/>num_policy_stacks frames"]
    end
    
    subgraph "Properties"
        EnableCorruption["enable_corruption: True"]
        Concatenate["concatenate_terms: True"]
    end
    
    HipShoulder --> Stack
    Leg --> Stack
    HipShoulderVel --> Stack
    LegVel --> Stack
    WheelVel --> Stack
    AngVel --> Stack
    Gravity --> Stack
    Actions --> Stack
    
    Stack --> PolicyNet["Policy Network Input"]
```

**Key Observations in Stack Groups:**

| Observation Term | Function | Parameters | Noise | Description |
|------------------|----------|------------|-------|-------------|
| `hip_shoulder_joint_pos` | `joint_pos()` | hip and shoulder joints | None | Joint positions for hip and shoulder |
| `leg_joint_pos` | `joint_pos_leg_gear()` | leg joints, gear_ratio=-1.5 | None | Leg joint positions with gear scaling |
| `hip_shoulder_joint_vel` | `joint_vel()` | hip and shoulder joints | None | Joint velocities, scaled by 0.15 |
| `joint_vel` | `joint_vel_leg_gear()` | leg joints, gear_ratio=-1.5 | None | Leg joint velocities with gear scaling |
| `wheel_joint_vel` | `joint_vel()` | wheel joints | None | Wheel velocities, scaled by 0.15 |
| `base_ang_vel` | `base_ang_vel_link()` | - | Unoise±0.15 (policy only) | Angular velocity in body frame |
| `base_projected_gravity` | `projected_gravity()` | - | Unoise±0.05 (policy only) | Gravity vector in body frame |
| `actions` | `last_action()` | - | None | Previous action taken |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:295-337](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:196-241]()

## None-Stack Group Observations

The `none_stack_policy` and `none_stack_critic` groups contain exteroceptive observations and commands that represent the current environmental state without temporal buffering. These observations are typically updated at lower frequencies (e.g., height scans at 10 Hz) and do not benefit from stacking.

### None-Stack Policy Configuration

```mermaid
graph TB
    subgraph "NoneStackPolicyCfg Observations"
        VelCmd["velocity_commands<br/>generated_scaled_commands()<br/>scale: (2.0, 0.0, 0.25)"]
        
        RPCmd["roll_pitch_commands<br/>generated_commands()"]
        
        EventCmd["event_commands<br/>generated_commands()"]
        
        HeightScan["height_scan<br/>height_scan()<br/>sensor: height_scanner<br/>clip: (-1.0, 1.0)<br/>noise: Unoise(-0.1, 0.1)"]
        
        BaseLinVel["base_lin_vel<br/>base_lin_vel_x_link()<br/>scale: 2.0"]
        
        BasePosZ["base_pos_z<br/>base_pos_z_rel_link()<br/>sensor: base_height_scanner"]
        
        CurrentReward["current_reward<br/>current_reward()"]
        
        IsContact["is_contact<br/>is_contact()<br/>body_names: [.*_wheel_link]<br/>threshold: 1.0"]
        
        LiftMask["lift_mask<br/>lift_mask_by_height_scan()<br/>left_mask_sensor, right_mask_sensor"]
    end
    
    subgraph "Current Frame Only"
        NoStack["No temporal stacking<br/>Updated at sensor frequency"]
    end
    
    VelCmd --> NoStack
    RPCmd --> NoStack
    EventCmd --> NoStack
    HeightScan --> NoStack
    BaseLinVel --> NoStack
    BasePosZ --> NoStack
    CurrentReward --> NoStack
    IsContact --> NoStack
    LiftMask --> NoStack
    
    NoStack --> PolicyNet["Policy Network Input"]
```

**Key Observations in None-Stack Groups:**

| Observation Term | Function | Update Frequency | Noise | Description |
|------------------|----------|------------------|-------|-------------|
| `velocity_commands` | `generated_scaled_commands()` | Command resample (6-8s) | None | Target velocities for tracking |
| `roll_pitch_commands` | `generated_commands()` | Command resample | None | Target roll/pitch orientation |
| `event_commands` | `generated_commands()` | Command resample | None | Event flags (e.g., jump trigger) |
| `height_scan` | `height_scan()` | 10 Hz (decimation × dt) | Unoise±0.1 (policy only) | Terrain height map (0.8×0.8m) |
| `base_lin_vel` | `base_lin_vel_x_link()` | Physics dt (200 Hz) | None | Forward linear velocity |
| `base_pos_z` | `base_pos_z_rel_link()` | 10 Hz | None | Height above terrain |
| `current_reward` | `current_reward()` | Physics dt | None | Current timestep reward |
| `is_contact` | `is_contact()` | Physics dt | None | Wheel contact detection |
| `lift_mask` | `lift_mask_by_height_scan()` | 10 Hz | None | Leg lift intention flags |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:339-372](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:243-293](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:560-573]()

## Noise Corruption Strategy

The policy and critic observation groups use different noise corruption strategies to implement asymmetric actor-critic training. This approach improves robustness and value estimation accuracy.

### Noise Application Pattern

```mermaid
graph TB
    subgraph "Policy Groups (Actor)"
        SPol["stack_policy<br/>enable_corruption: True"]
        NSPol["none_stack_policy<br/>enable_corruption: True"]
        
        SPolNoise["Applied Noise:<br/>• base_ang_vel: Unoise(±0.15)<br/>• projected_gravity: Unoise(±0.05)<br/>• height_scan: Unoise(±0.1)"]
        
        SPol --> SPolNoise
        NSPol --> SPolNoise
    end
    
    subgraph "Critic Groups (Value Function)"
        SCrit["stack_critic<br/>enable_corruption: False"]
        NSCrit["none_stack_critic<br/>enable_corruption: False"]
        
        SCritClean["No Noise:<br/>• Clean observations<br/>• Accurate value estimates<br/>• Better learning signal"]
        
        SCrit --> SCritClean
        NSCrit --> SCritClean
    end
    
    subgraph "Training Benefits"
        Robust["Policy Robustness:<br/>• Learns from noisy inputs<br/>• Better sim-to-real transfer<br/>• Handles sensor uncertainty"]
        
        Accurate["Value Accuracy:<br/>• Clean value estimates<br/>• Reduced gradient variance<br/>• Faster convergence"]
    end
    
    SPolNoise --> Robust
    SCritClean --> Accurate
```

**Noise Configuration Examples:**

```python
# Stack Policy: Noisy proprioceptive observations
base_ang_vel = ObsTerm(
    func=mdp.base_ang_vel_link, 
    noise=Unoise(n_min=-0.15, n_max=0.15), 
    scale=0.25
)

base_projected_gravity = ObsTerm(
    func=mdp.projected_gravity, 
    noise=Unoise(n_min=-0.05, n_max=0.05)
)

# None-Stack Policy: Noisy exteroceptive observations
height_scan = ObsTerm(
    func=mdp.height_scan,
    params={"sensor_cfg": SceneEntityCfg("height_scanner"), 'offset': 0.0},
    clip=(-1.0, 1.0),
    noise=Unoise(n_min=-0.1, n_max=0.1),
)

# Critic Groups: Clean observations (no noise parameter)
base_ang_vel = ObsTerm(func=mdp.base_ang_vel_link, scale=0.25)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:329-336](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:345-350](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:238-240]()

## Privileged Information in Critic

The `none_stack_critic` group includes additional privileged observations that are not available to the policy. This asymmetric information structure enables the critic to provide better value estimates during training, even though these observations cannot be used during deployment.

### Privileged Observations

```mermaid
graph TB
    subgraph "Policy Available"
        PolicyObs["Policy Observations:<br/>• velocity_commands<br/>• height_scan<br/>• base_lin_vel_x<br/>• base_pos_z<br/>• is_contact<br/>• lift_mask"]
    end
    
    subgraph "Critic Additional (Privileged)"
        Privileged["Privileged Observations:<br/>• base_lin_vel_y<br/>• base_lin_vel_z<br/>• base_height_scan (fine)<br/>• left_wheel_height_scan<br/>• right_wheel_height_scan<br/>• current_reward"]
    end
    
    subgraph "Deployment"
        Deploy["Real Robot:<br/>Only policy observations<br/>available for inference"]
    end
    
    subgraph "Training"
        Train["Simulation:<br/>Critic uses all observations<br/>for better value estimates"]
    end
    
    PolicyObs --> Deploy
    PolicyObs --> Train
    Privileged --> Train
```

**Privileged Observation Details:**

| Observation | Available to Policy | Available to Critic | Reason for Asymmetry |
|-------------|---------------------|---------------------|----------------------|
| `base_lin_vel_y` | ❌ | ✅ | Not critical for control, helps critic understand drift |
| `base_lin_vel_z` | ❌ | ✅ | Privileged height velocity information |
| `base_height_scan` | ❌ | ✅ | Fine-grained (0.025×0.025m) height under base |
| `left_wheel_height_scan` | ❌ | ✅ | Fine-grained height under left wheel |
| `right_wheel_height_scan` | ❌ | ✅ | Fine-grained height under right wheel |
| `current_reward` | ✅ | ✅ | Used by both for curriculum learning |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:243-293](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:339-372]()

## Observation Buffer Dimensions

When observations are stacked, the dimensionality of the observation space increases proportionally to the number of stacked frames. Understanding these dimensions is critical for configuring neural network architectures.

### Dimension Calculation

For a given observation term with base dimension `d` and stacking parameter `n`:

- **Stacked dimension:** `d × n`
- **Total policy input:** `(sum of stack_policy dims × num_policy_stacks) + (sum of none_stack_policy dims)`
- **Total critic input:** `(sum of stack_critic dims × num_critic_stacks) + (sum of none_stack_critic dims)`

### Example Dimension Calculation

```mermaid
graph TB
    subgraph "Stack Policy Terms"
        HP["hip_shoulder_joint_pos<br/>dim: 4<br/>(2 joints × 2 sides)"]
        LP["leg_joint_pos<br/>dim: 2<br/>(1 joint × 2 sides)"]
        HPV["hip_shoulder_joint_vel<br/>dim: 4"]
        LV["joint_vel<br/>dim: 2"]
        WV["wheel_joint_vel<br/>dim: 2"]
        AV["base_ang_vel<br/>dim: 3"]
        PG["base_projected_gravity<br/>dim: 3"]
        Act["actions<br/>dim: 8<br/>(hip:2 + shoulder_leg:4 + wheel:2)"]
        
        SPSum["Stack Policy Total:<br/>Base dim: 28"]
    end
    
    subgraph "None-Stack Policy Terms"
        VC["velocity_commands<br/>dim: 4"]
        RPC["roll_pitch_commands<br/>dim: 2"]
        EC["event_commands<br/>dim: 3"]
        HS["height_scan<br/>dim: 169<br/>(13×13 grid)"]
        BLV["base_lin_vel<br/>dim: 1"]
        BPZ["base_pos_z<br/>dim: 1"]
        CR["current_reward<br/>dim: 1"]
        IC["is_contact<br/>dim: 1"]
        LM["lift_mask<br/>dim: 2"]
        
        NSPSum["None-Stack Policy Total:<br/>dim: 184"]
    end
    
    subgraph "Final Dimensions"
        WithStack2["With num_policy_stacks=2:<br/>(28 × 2) + 184 = 240 dims"]
        WithStack3["With num_policy_stacks=3:<br/>(28 × 3) + 184 = 268 dims"]
    end
    
    HP --> SPSum
    LP --> SPSum
    HPV --> SPSum
    LV --> SPSum
    WV --> SPSum
    AV --> SPSum
    PG --> SPSum
    Act --> SPSum
    
    VC --> NSPSum
    RPC --> NSPSum
    EC --> NSPSum
    HS --> NSPSum
    BLV --> NSPSum
    BPZ --> NSPSum
    CR --> NSPSum
    IC --> NSPSum
    LM --> NSPSum
    
    SPSum --> WithStack2
    NSPSum --> WithStack2
    SPSum --> WithStack3
    NSPSum --> WithStack3
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:295-372]()

## Usage Patterns and Best Practices

### Typical Stacking Configurations

| Configuration | Use Case | num_policy_stacks | num_critic_stacks |
|---------------|----------|-------------------|-------------------|
| No stacking | Debugging, baseline | 1 | 1 |
| Light stacking | Fast training, simple tasks | 2 | 2 |
| Standard stacking | General locomotion | 3 | 3 |
| Heavy stacking | Complex dynamics | 4-5 | 3-4 |

### Configuration Consistency

The stacking parameters must match between training and inference:

```bash
# Training
python scripts/co_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-v1-ppo \
    --num_policy_stacks 3 \
    --num_critic_stacks 3

# Inference (must match!)
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Flat-Flamingo-Play-v1-ppo \
    --num_policy_stacks 3 \
    --num_critic_stacks 3 \
    --load_run {checkpoint_folder}
```

**Warning:** Mismatched stacking parameters between training and inference will cause dimension mismatches and runtime errors.

### Memory and Performance Considerations

| Aspect | Impact | Recommendation |
|--------|--------|----------------|
| Memory usage | Increases linearly with `num_policy_stacks` × `num_envs` | Use 2-3 stacks for 4096 envs |
| Computation | Minimal (just concatenation) | Not a bottleneck |
| Network capacity | Requires larger networks for high stacks | Scale MLP width with input dims |
| Training stability | Higher stacks may need lower learning rates | Tune hyperparameters per config |

**Sources:** [README.md:13](), [README.md:84-98]()

## Implementation Notes

### Observation Group Registration

The four observation groups are defined in the `ObservationsCfg` class and automatically registered by the Isaac Lab framework:

```python
@configclass
class ObservationsCfg:
    """Observation specifications for the MDP."""
    
    # observation groups
    stack_policy: StackPolicyCfg = StackPolicyCfg()
    none_stack_policy: NoneStackPolicyCfg = NoneStackPolicyCfg()
    stack_critic: StackCriticCfg = StackCriticCfg()
    none_stack_critic: NoneStackCriticCfg = NoneStackCriticCfg()
```

The framework automatically:
1. Initializes temporal buffers for stack groups based on `num_policy_stacks` and `num_critic_stacks`
2. Applies noise corruption based on `enable_corruption` flag
3. Concatenates observation terms within each group based on `concatenate_terms` flag
4. Updates buffers at each environment step

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:373-377]()

### Sensor Update Frequencies

Sensor update periods are configured to match the environment decimation rate:

```python
# update sensor update periods
if self.scene.height_scanner is not None:
    self.scene.height_scanner.update_period = self.decimation * self.sim.dt  # 4 × 0.005 = 0.02s (50 Hz)
if self.scene.contact_forces is not None:
    self.scene.contact_forces.update_period = self.sim.dt  # 0.005s (200 Hz)
```

This ensures that exteroceptive observations (height scans) are updated at the control frequency (10 Hz default), while contact forces are updated at the physics rate (200 Hz).

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/velocity_env_cfg.py:560-573]()

---

# Page: Constraint Manager (CaT)

# Constraint Manager (CaT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



## Purpose and Scope

This document describes the **Constraint Manager** system, which implements the **Constraints as Termination (CaT)** methodology [arxiv:2403.18765](https://arxiv.org/abs/2403.18765) in the Isaac Lab framework. The CaT approach treats constraint violations as episode termination events rather than penalty terms in the reward function, enabling cleaner separation of task objectives from safety requirements.

This page covers the integration of constraint-based reinforcement learning into the environment system. For general environment configuration, see [Environment System](#3). For standard reward functions, see [Reward System](#3.3). For episode termination configuration, see [Actions, Commands, and Events](#3.4).

**Sources:** [README.md:14]()

---

## Constraints as Termination Methodology

The Constraints as Termination (CaT) approach reformulates constrained reinforcement learning by converting constraint satisfaction requirements into binary termination conditions. Instead of penalizing constraint violations through negative rewards, the environment immediately terminates episodes when constraints are violated.

### Core Principles

| Aspect | Traditional Approach | CaT Approach |
|--------|---------------------|--------------|
| **Constraint Handling** | Penalty in reward function | Episode termination event |
| **Learning Signal** | Continuous negative reward | Binary success/failure |
| **Reward Shaping** | Complex balancing of penalties | Focused on task objectives |
| **Safety Guarantees** | Soft constraint satisfaction | Hard constraint enforcement |

The key advantage of CaT is that it decouples task performance optimization from constraint satisfaction. The reward function focuses exclusively on achieving task objectives, while constraints define the feasible region of the state-action space through termination boundaries.

**Termination Condition:**

```
If constraint_violated(state, action):
    episode.terminate()
    return done=True
```

This binary signal provides clearer learning gradients compared to weighted penalty terms, especially in environments with multiple competing objectives.

**Sources:** [README.md:14]()

---

## Architecture and Components

The constraint management system extends the base `ManagerBasedRLEnv` with constraint-aware components:

```mermaid
graph TB
    subgraph "Base Environment"
        MBRL["ManagerBasedRLEnv<br/>Standard RL Environment"]
        RM["RewardManager<br/>Task rewards"]
        TM["TerminationManager<br/>Standard terminations"]
    end
    
    subgraph "Constraint Extension"
        MBCRL["ManagerBasedConstraintRLEnv<br/>Constraint-aware Environment"]
        CM["ConstraintManager<br/>Constraint evaluation"]
        CTM["ConstraintTerminationManager<br/>CaT terminations"]
    end
    
    subgraph "Configuration"
        EnvCfg["ManagerBasedRLEnvCfg<br/>Standard config"]
        ConstraintCfg["ManagerBasedConstraintRLEnvCfg<br/>Constraint config"]
    end
    
    MBRL --> MBCRL
    RM --> MBCRL
    TM --> CTM
    EnvCfg --> ConstraintCfg
    
    ConstraintCfg --> MBCRL
    MBCRL --> CM
    MBCRL --> CTM
    
    CM --> CTM
    
    Policy["Policy Network"] --> MBCRL
    MBCRL --> Reward["Reward Signal"]
    CTM --> Done["Done Flag<br/>constraint_violated"]
```

### Key Classes

The constraint system introduces specialized classes that extend the standard environment hierarchy:

- **`ManagerBasedConstraintRLEnv`**: Core environment class that adds constraint evaluation to the standard RL loop. Inherits from `ManagerBasedRLEnv` and integrates constraint checking at each environment step.

- **`ManagerBasedConstraintRLEnvCfg`**: Configuration dataclass specifying constraint definitions, constraint weights, and termination thresholds. Extends `ManagerBasedRLEnvCfg` with constraint-specific parameters.

- **`ConstraintManager`**: Evaluates constraint functions at each timestep, analogous to `RewardManager` but for constraint terms. Returns boolean violation flags or continuous constraint values.

- **`ConstraintTerminationManager`**: Specialized termination manager that triggers episode resets when constraint violations exceed thresholds. Interfaces with the standard `TerminationManager` to unify all termination sources.

**Sources:** [play.py:89](), [train.py:64]()

---

## Environment Integration

The constraint-based environment is detected and configured automatically during training and evaluation:

### Training Integration

```mermaid
graph LR
    subgraph "Environment Creation"
        Task["gym.make<br/>args_cli.task"]
        EnvCheck{"isinstance<br/>ManagerBasedConstraintRLEnv"}
        FlagSet["agent_cfg.use_constraint_rl = True"]
    end
    
    subgraph "Runner Configuration"
        AgentCfg["CoRlPolicyRunnerCfg<br/>use_constraint_rl flag"]
        Runner["OnPolicyRunner /<br/>OffPolicyRunner /<br/>SRMOnPolicyRunner"]
    end
    
    Task --> EnvCheck
    EnvCheck -->|"Yes"| FlagSet
    EnvCheck -->|"No"| AgentCfg
    FlagSet --> AgentCfg
    AgentCfg --> Runner
```

**Training Detection:** [train.py:123-124]()
```python
if isinstance(env.unwrapped, ManagerBasedConstraintRLEnv):
    agent_cfg.use_constraint_rl = True
```

The training script automatically detects constraint-based environments by checking the environment type. When detected, it sets the `use_constraint_rl` flag in the agent configuration, which may enable specialized handling in the policy runner (e.g., constraint violation logging, constraint-aware replay buffer management).

### Inference Integration

**Play/Evaluation Detection:** [play.py:129-130]()
```python
if isinstance(env.unwrapped, ManagerBasedConstraintRLEnv):
    agent_cfg.use_constraint_rl = True
```

The same detection mechanism applies during inference. This ensures that constraint evaluation remains active during policy evaluation, allowing measurement of constraint violation rates on trained policies.

**Sources:** [train.py:123-124](), [play.py:129-130]()

---

## Configuration and Usage

### Task Registration

To use constraint-based learning, tasks must be registered with a configuration that extends `ManagerBasedConstraintRLEnvCfg`:

```python
@configclass
class MyConstraintTaskCfg(ManagerBasedConstraintRLEnvCfg):
    # Environment scene configuration
    scene: MySceneCfg = MySceneCfg()
    
    # Observations, actions, rewards (standard)
    observations: ObservationsCfg = ObservationsCfg()
    actions: ActionsCfg = ActionsCfg()
    rewards: RewardsCfg = RewardsCfg()
    
    # Constraint definitions (CaT-specific)
    constraints: ConstraintsCfg = ConstraintsCfg()
```

### Constraint Term Definition

Constraint terms are defined similarly to reward terms, using a manager-based pattern:

| Configuration Field | Purpose | Example Value |
|---------------------|---------|---------------|
| `func` | Constraint evaluation function | `mdp.joint_position_limit_constraint` |
| `weight` | Threshold multiplier (if applicable) | `1.0` |
| `params` | Function-specific parameters | `{"asset_cfg": SceneEntityCfg(...)}` |

**Example constraint definition pattern:**
```python
@configclass
class ConstraintsCfg:
    # Joint position constraint
    joint_limit_violation = ConstraintTermCfg(
        func=mdp.joint_position_limit_constraint,
        params={"asset_cfg": SceneEntityCfg("robot")},
    )
    
    # Base orientation constraint  
    orientation_violation = ConstraintTermCfg(
        func=mdp.base_orientation_constraint,
        params={"threshold_rad": 0.785},  # 45 degrees
    )
    
    # Collision constraint
    undesired_contact_violation = ConstraintTermCfg(
        func=mdp.body_contact_constraint,
        params={
            "sensor_cfg": SceneEntityCfg("contact_forces", 
                                         body_names=["base_link"]),
            "threshold": 1.0,
        }
    )
```

### Command-Line Usage

The constraint manager is transparent to the user at runtime. Standard training and evaluation commands work unchanged:

**Training:**
```bash
python scripts/co_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-Constraint-v1-ppo \
    --algo ppo \
    --num_envs 4096 \
    --headless
```

**Evaluation:**
```bash
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Flat-Flamingo-Constraint-Play-v1-ppo \
    --algo ppo \
    --num_envs 64 \
    --load_run 2025-03-16_17-09-35
```

The constraint management system is activated automatically based on the environment type registered for the specified task.

**Sources:** [train.py:117-124](), [play.py:123-130](), [README.md:84-98]()

---

## Constraint Evaluation Flow

The constraint evaluation integrates seamlessly into the standard RL environment step:

```mermaid
graph TD
    subgraph "Environment Step"
        Start["env.step<br/>actions"]
        
        ApplyActions["Apply Actions<br/>Update Physics"]
        
        UpdateState["Update State<br/>Sensor readings"]
        
        EvalRewards["Evaluate Rewards<br/>RewardManager"]
        
        EvalConstraints["Evaluate Constraints<br/>ConstraintManager"]
        
        CheckViolation{"Constraint<br/>Violated?"}
        
        StandardTerm["Check Standard<br/>Terminations<br/>TerminationManager"]
        
        SetConstraintDone["Set done=True<br/>constraint_violated"]
        
        CheckStandardDone{"Standard<br/>Termination?"}
        
        SetStandardDone["Set done=True<br/>standard reason"]
        
        Return["Return<br/>obs, reward, done, info"]
    end
    
    Start --> ApplyActions
    ApplyActions --> UpdateState
    UpdateState --> EvalRewards
    EvalRewards --> EvalConstraints
    EvalConstraints --> CheckViolation
    
    CheckViolation -->|"Yes"| SetConstraintDone
    CheckViolation -->|"No"| StandardTerm
    
    SetConstraintDone --> Return
    
    StandardTerm --> CheckStandardDone
    CheckStandardDone -->|"Yes"| SetStandardDone
    CheckStandardDone -->|"No"| Return
    SetStandardDone --> Return
```

### Step-by-Step Execution

1. **Action Application**: Policy outputs are applied to the articulated robot through actuator commands.

2. **Physics Update**: Isaac Sim advances the simulation by the configured decimation steps, updating rigid body states, joint positions, and contact forces.

3. **State Update**: Sensor readings are collected (RayCaster height scans, ContactSensor forces, proprioceptive data).

4. **Reward Evaluation**: The `RewardManager` computes all active reward terms based on the updated state.

5. **Constraint Evaluation**: The `ConstraintManager` evaluates all constraint terms, checking for violations:
   - **Binary constraints**: Return `True` if violated, `False` otherwise
   - **Continuous constraints**: Return violation magnitude; violation occurs if magnitude exceeds threshold

6. **Constraint Termination Check**: If any constraint is violated, the environment immediately sets `done=True` and records the constraint violation in the `info` dictionary. The episode terminates without evaluating standard termination conditions.

7. **Standard Termination Check**: If no constraints were violated, the standard `TerminationManager` checks for other termination events (time limit, illegal contacts, terrain boundaries).

8. **Return Step Data**: The environment returns the tuple `(observations, reward, done, info)`, where `info` may contain `constraint_violated=True` if applicable.

### Termination Priority

The constraint termination has higher priority than standard terminations:

```
Priority Order:
1. Constraint Violations (CaT) → Episode terminates immediately
2. Standard Terminations (time_out, illegal_contact, etc.)
3. Continue episode
```

This ensures that constraint violations are always captured and logged separately from other termination causes, enabling precise measurement of constraint satisfaction rates during training.

**Sources:** [train.py:123-124](), [play.py:129-130]()

---

## Integration with Existing Systems

### Compatibility with Observation Stacking

The constraint manager is fully compatible with observation stacking (see [Observation Stacking](#6.2)). Constraint evaluation operates on the current state, while the policy receives stacked observations:

```mermaid
graph LR
    subgraph "Observation Pipeline"
        CurrentState["Current State<br/>t"]
        History["History Buffer<br/>t-1, t-2, ..."]
        Stack["Stack Observations<br/>Policy input"]
    end
    
    subgraph "Parallel Evaluation"
        ConstraintEval["Constraint Evaluation<br/>Uses current state only"]
        PolicyEval["Policy Evaluation<br/>Uses stacked obs"]
    end
    
    CurrentState --> ConstraintEval
    CurrentState --> History
    History --> Stack
    Stack --> PolicyEval
```

Constraints evaluate on single-timestep state to provide immediate violation detection, while the policy benefits from temporal information through stacking.

### Logging and Analysis

When using the `Analyzer` utility (see [Data Collection and Analysis](#5.3)), constraint violation information can be tracked:

```bash
python scripts/co_rl/play.py \
    --task Isaac-Velocity-Flat-Flamingo-Constraint-Play-v1-ppo \
    --analyze "constraint_values constraint_violations" \
    --load_run 2025-03-16_17-09-35
```

The analyzer will export CSV files containing:
- Continuous constraint values over time
- Binary violation flags per timestep
- Episode success/failure statistics

### Model Export

Exported models (TorchScript, ONNX) contain only the policy network and do not include constraint evaluation logic. This is intentional: constraints are enforced during training to learn safe policies, but the trained policy should have internalized safe behavior. For deployment with explicit constraint monitoring, the constraint evaluation functions must be re-implemented in the target environment.

See [Model Export and Deployment](#6.1) for details on policy export formats.

**Sources:** [play.py:32-37](), [play.py:144-146](), [play.py:171-192]()

---

## Implementation Notes

### Constraint Function Signatures

Constraint functions follow a similar pattern to reward functions but return boolean or continuous violation values:

```python
def constraint_function(
    env: ManagerBasedRLEnv,
    asset_cfg: SceneEntityCfg,
    **kwargs
) -> torch.Tensor:
    """
    Returns:
        torch.Tensor: Shape (num_envs,), dtype bool or float.
                     True/positive values indicate constraint violation.
    """
    pass
```

### Performance Considerations

Constraint evaluation adds minimal computational overhead compared to reward computation since:
1. Constraints typically evaluate fewer terms than rewards
2. Early termination on violation prevents unnecessary computation
3. Vectorized operations across all environments maintain GPU efficiency

### Design Philosophy

The CaT methodology aligns with the broader Isaac Lab design philosophy of **clear separation of concerns**:

- **Rewards**: Define what the robot should achieve (task objectives)
- **Constraints**: Define what the robot must not do (safety boundaries)
- **Terminations**: Define when episodes naturally end (time limits, success conditions)

This separation produces more interpretable policies and simplifies the reward engineering process by eliminating the need to manually balance task rewards against safety penalties.

**Sources:** [README.md:14](), [train.py:64](), [train.py:123-124]()

---

# Page: Extension Configuration

# Extension Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/extension.toml](config/extension.toml)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/jump_rewards.py)
- [pyproject.toml](pyproject.toml)
- [scripts/co_rl/core/wrapper/__init__.py](scripts/co_rl/core/wrapper/__init__.py)

</details>



## Purpose and Scope

This page explains the extension configuration system used by `lab.flamingo` to integrate with Isaac Lab. It covers the structure and purpose of `extension.toml` and `pyproject.toml` configuration files, how the extension declares dependencies on Isaac Lab components, and how the Python module is registered for use with the framework.

For information about environment task configuration and MDP components, see [Environment System](#3). For training pipeline setup, see [Training Pipeline](#5.1).

---

## Extension Configuration Files

The `lab.flamingo` extension uses two primary configuration files to define its integration with Isaac Lab and configure development tooling:

| File | Purpose | Format |
|------|---------|--------|
| `config/extension.toml` | Extension manifest for Isaac Lab | TOML |
| `pyproject.toml` | Python build system and tool configuration | TOML |

### Configuration File Hierarchy

```mermaid
graph TB
    subgraph "Extension Root Directory"
        ExtToml["config/extension.toml<br/>Extension Manifest"]
        PyProject["pyproject.toml<br/>Python Build Config"]
    end
    
    subgraph "Isaac Lab Extension System"
        ExtLoader["Extension Loader"]
        Registry["Extension Registry"]
    end
    
    subgraph "Python Environment"
        Setuptools["setuptools"]
        IsortTool["isort (Import Sorter)"]
        PyrightTool["pyright (Type Checker)"]
    end
    
    subgraph "lab.flamingo Module"
        PythonModule["lab/flamingo/__init__.py"]
        Tasks["tasks/"]
        Assets["assets/"]
        Scripts["scripts/"]
    end
    
    ExtToml --> ExtLoader
    ExtLoader --> Registry
    Registry --> PythonModule
    
    PyProject --> Setuptools
    PyProject --> IsortTool
    PyProject --> PyrightTool
    
    Setuptools --> PythonModule
    
    ExtToml -.-> Tasks
    ExtToml -.-> Assets
    ExtToml -.-> Scripts
```

**Sources:** [config/extension.toml:1-43](), [pyproject.toml:1-86]()

---

## Extension Manifest (extension.toml)

The `extension.toml` file serves as the manifest that Isaac Lab uses to discover, load, and configure the `lab.flamingo` extension. It is located at `config/extension.toml` and follows Isaac Lab's extension specification format.

### Package Metadata

The `[package]` section defines core metadata about the extension:

```toml
[package]
version = "1.2.0"
category = "lab"
readme = "README.md"

title = "Extension Template"
author = "Isaac Lab Project Developers"
maintainer = "jaehyungcho"
maintainer_email = "jaehyungcho@postech.ac.kr"
description = "Extension Template for Isaaclab"
repository = "https://github.com/jaykorea/lab.flamingo.git"
keywords = ["extension", "template", "isaaclab"]
```

| Field | Value | Purpose |
|-------|-------|---------|
| `version` | `"1.2.0"` | Semantic versioning for the extension |
| `category` | `"lab"` | Extension category for organization |
| `readme` | `"README.md"` | Path to documentation |
| `title` | `"Extension Template"` | Human-readable extension name |
| `repository` | GitHub URL | Source code repository location |
| `keywords` | Array of strings | Searchable tags for discovery |

**Sources:** [config/extension.toml:1-19]()

### Dependency Declaration

The `[dependencies]` section declares Isaac Lab packages required by the extension:

```toml
[dependencies]
"isaaclab" = {}
"isaaclab_assets" = {}
"isaaclab_mimic" = {}
"isaaclab_rl" = {}
"isaaclab_tasks" = {}
```

Each dependency uses an empty dictionary `{}` to indicate that the latest compatible version should be used. This creates a dependency graph:

```mermaid
graph LR
    LabFlamingo["lab.flamingo<br/>Extension"]
    
    IsaacLab["isaaclab<br/>Core Framework"]
    IsaacLabAssets["isaaclab_assets<br/>Robot Assets"]
    IsaacLabMimic["isaaclab_mimic<br/>Mimic Integration"]
    IsaacLabRL["isaaclab_rl<br/>RL Utilities"]
    IsaacLabTasks["isaaclab_tasks<br/>Task Templates"]
    
    IsaacSim["Isaac Sim 4.5<br/>Physics Engine"]
    
    LabFlamingo --> IsaacLab
    LabFlamingo --> IsaacLabAssets
    LabFlamingo --> IsaacLabMimic
    LabFlamingo --> IsaacLabRL
    LabFlamingo --> IsaacLabTasks
    
    IsaacLab --> IsaacSim
    IsaacLabAssets --> IsaacLab
    IsaacLabMimic --> IsaacLab
    IsaacLabRL --> IsaacLab
    IsaacLabTasks --> IsaacLab
```

| Dependency | Purpose |
|------------|---------|
| `isaaclab` | Provides `ManagerBasedRLEnv`, simulation manager, sensor APIs |
| `isaaclab_assets` | Contains base robot URDF/USD assets and configurations |
| `isaaclab_mimic` | Enables motion imitation and reference trajectory following |
| `isaaclab_rl` | Provides RL algorithm interfaces and utilities |
| `isaaclab_tasks` | Supplies base task configurations and locomotion templates |

**Sources:** [config/extension.toml:21-26]()

### Python Module Registration

The `[[python.module]]` section registers the Python package namespace:

```toml
[[python.module]]
name = "lab.flamingo"
```

This tells Isaac Lab that:
1. The extension provides a Python module accessible as `lab.flamingo`
2. The module root is located at `lab/flamingo/` in the extension directory
3. Task registrations in this namespace should be discoverable via `gym.make()`

The double bracket `[[python.module]]` syntax allows multiple modules to be registered by a single extension if needed.

**Sources:** [config/extension.toml:29-33]()

### Lab Settings

The `[lab_settings]` section provides optional system-level configuration:

```toml
[lab_settings]
# apt_deps = ["example_package"]
# ros_ws = "path/from/extension_root/to/ros_ws"
```

| Setting | Purpose | Status |
|---------|---------|--------|
| `apt_deps` | List of Ubuntu APT packages to install | Not used (commented) |
| `ros_ws` | Path to ROS workspace for rosdep installation | Not used (commented) |

These settings are commented out in `lab.flamingo` as the extension does not require additional system packages or ROS dependencies.

**Sources:** [config/extension.toml:35-42]()

---

## Python Project Configuration (pyproject.toml)

The `pyproject.toml` file configures Python build tools and development utilities. While not directly used by Isaac Lab's extension system, it ensures consistent code quality and proper module building.

### Build System Configuration

The `[build-system]` section specifies how the Python package should be built:

```toml
[build-system]
requires = ["setuptools", "toml"]
build-backend = "setuptools.build_meta"
```

This configuration:
- Uses `setuptools` as the build backend
- Requires `toml` parser for reading configuration files
- Follows PEP 517/518 standards for Python packaging

**Sources:** [pyproject.toml:1-3]()

### Import Sorting Configuration (isort)

The `[tool.isort]` section configures the `isort` tool for organizing import statements:

```toml
[tool.isort]
atomic = true
profile = "black"
line_length = 120
py_version = 310
skip_glob = ["docs/*", "logs/*"]
group_by_package = true

sections = [
    "FUTURE",
    "STDLIB",
    "THIRDPARTY",
    "ISAACLABPARTY",
    "FIRSTPARTY",
    "LOCALFOLDER",
]
```

Key import grouping configuration:

| Setting | Value | Purpose |
|---------|-------|---------|
| `profile` | `"black"` | Compatible with Black code formatter |
| `line_length` | `120` | Maximum line length for imports |
| `py_version` | `310` | Target Python 3.10 syntax |
| `group_by_package` | `true` | Group imports by package hierarchy |

The `sections` array defines import ordering:

1. **FUTURE** - `from __future__ import` statements
2. **STDLIB** - Python standard library (extended with common packages)
3. **THIRDPARTY** - External packages (Isaac Sim, Omniverse)
4. **ISAACLABPARTY** - Isaac Lab framework packages
5. **FIRSTPARTY** - `lab.flamingo` code
6. **LOCALFOLDER** - Relative imports

**Sources:** [pyproject.toml:5-41]()

### Isaac Lab Package Recognition

The `known_isaaclabparty` setting identifies Isaac Lab packages for correct import grouping:

```toml
known_isaaclabparty = [
    "isaaclab",
    "isaaclab_tasks",
    "isaaclab_assets",
    "isaaclab_mimic",
    "isaaclab_rl"
]
```

This matches the dependencies declared in `extension.toml`, ensuring imports from these packages are grouped separately from third-party libraries.

**Sources:** [pyproject.toml:51-57]()

### First-Party Package Configuration

```toml
known_firstparty = "lab.flaingo"
known_local_folder = "config"
```

**Note:** There is a typo in the configuration: `"lab.flaingo"` should be `"lab.flamingo"` (missing 'm'). This typo causes imports from `lab.flamingo` to potentially be misclassified by `isort`.

**Sources:** [pyproject.toml:60-61]()

### Type Checking Configuration (Pyright)

The `[tool.pyright]` section configures the Pyright static type checker:

```toml
[tool.pyright]
exclude = [
    "**/__pycache__",
    "**/docs",
    "**/logs",
    ".git",
    ".vscode",
]

typeCheckingMode = "basic"
pythonVersion = "3.10"
pythonPlatform = "Linux"
enableTypeIgnoreComments = true

reportMissingImports = "none"
reportMissingModuleSource = "none"
reportGeneralTypeIssues = "none"
reportOptionalMemberAccess = "warning"
reportPrivateUsage = "warning"
```

| Setting | Value | Purpose |
|---------|-------|---------|
| `typeCheckingMode` | `"basic"` | Enable basic type checking |
| `pythonVersion` | `"3.10"` | Target Python 3.10 |
| `pythonPlatform` | `"Linux"` | Development platform |
| `reportMissingImports` | `"none"` | Suppress missing import errors (for CI) |
| `reportMissingModuleSource` | `"none"` | Suppress missing stub warnings |
| `reportGeneralTypeIssues` | `"none"` | Allow flexible typing patterns |

The relaxed error reporting accommodates:
- CI environments without all dependencies installed
- Isaac Sim/Omniverse modules lacking type stubs
- Dynamic code patterns in RL environments

**Sources:** [pyproject.toml:63-86]()

---

## Extension Loading Mechanism

Isaac Lab loads extensions through a discovery and registration process:

```mermaid
graph TB
    subgraph "Isaac Lab Startup"
        ScanExtensions["Scan Extension Directories<br/>Search for extension.toml"]
        ParseToml["Parse extension.toml<br/>Read package metadata"]
        CheckDeps["Check Dependencies<br/>Verify isaaclab_* packages"]
        RegisterModule["Register Python Module<br/>Add to sys.path"]
    end
    
    subgraph "lab.flamingo Loading"
        InitModule["Import lab.flamingo<br/>Load __init__.py"]
        RegisterTasks["Register Tasks<br/>Call gym.register()"]
        LoadAssets["Load Asset Configs<br/>Import FLAMINGO_CFG"]
        LoadMDP["Load MDP Components<br/>Import observations/rewards"]
    end
    
    subgraph "Runtime"
        CreateEnv["gym.make('Isaac-Velocity-Flat-Flamingo-v1')<br/>Instantiate environment"]
        UseExtension["Use Extension<br/>Access configs and components"]
    end
    
    ScanExtensions --> ParseToml
    ParseToml --> CheckDeps
    CheckDeps --> RegisterModule
    RegisterModule --> InitModule
    
    InitModule --> RegisterTasks
    InitModule --> LoadAssets
    InitModule --> LoadMDP
    
    RegisterTasks --> CreateEnv
    LoadAssets --> CreateEnv
    LoadMDP --> CreateEnv
    CreateEnv --> UseExtension
```

### Extension Discovery Process

1. **Scanning Phase**: Isaac Lab searches predefined directories for `config/extension.toml` files
2. **Parsing Phase**: Reads `[package]`, `[dependencies]`, and `[[python.module]]` sections
3. **Validation Phase**: Verifies all declared dependencies are available
4. **Registration Phase**: Adds module path to Python's import system
5. **Loading Phase**: Imports module, triggering task registration and asset loading

**Sources:** [config/extension.toml:1-43]()

---

## Wrapper Module Organization

The extension provides wrapper utilities in `scripts/co_rl/core/wrapper/` for integrating Isaac Lab environments with the RSL-RL library:

```mermaid
graph LR
    subgraph "scripts/co_rl/core/wrapper/"
        Init["__init__.py<br/>Public API"]
        Exporter["exporter.py<br/>Model Export Functions"]
        RlCfg["rl_cfg.py<br/>Algorithm Configs"]
        VecEnv["vecenv_wrapper.py<br/>Environment Adapter"]
    end
    
    subgraph "Exported Functions"
        ExportPDF["export_env_as_pdf()"]
        ExportJIT["export_policy_as_jit()"]
        ExportONNX["export_policy_as_onnx()"]
        ExportSRM["export_srm_as_onnx()"]
    end
    
    subgraph "Configuration Classes"
        PolicyRunner["CoRlPolicyRunnerCfg"]
        ActorCritic["CoRlPpoActorCriticCfg"]
        PpoAlgo["CoRlPpoAlgorithmCfg"]
        SrmPpo["CoRlSrmPpoAlgorithmCfg"]
        OffPolicy["CoRlOffPolicyCfg"]
    end
    
    subgraph "Wrapper Classes"
        CoRlVecEnv["CoRlVecEnvWrapper"]
    end
    
    Init --> ExportPDF
    Init --> ExportJIT
    Init --> ExportONNX
    Init --> ExportSRM
    
    Init --> PolicyRunner
    Init --> ActorCritic
    Init --> PpoAlgo
    Init --> SrmPpo
    Init --> OffPolicy
    
    Init --> CoRlVecEnv
    
    Exporter -.-> ExportJIT
    Exporter -.-> ExportONNX
    Exporter -.-> ExportSRM
    
    RlCfg -.-> PolicyRunner
    RlCfg -.-> ActorCritic
    RlCfg -.-> PpoAlgo
    
    VecEnv -.-> CoRlVecEnv
```

The `__init__.py` file exposes:

| Export Category | Components |
|----------------|------------|
| **Model Export** | `export_env_as_pdf`, `export_policy_as_jit`, `export_policy_as_onnx`, `export_srm_as_onnx` |
| **RL Configurations** | `CoRlPolicyRunnerCfg`, `CoRlPpoActorCriticCfg`, `CoRlPpoAlgorithmCfg`, `CoRlSrmPpoAlgorithmCfg`, `CoRlOffPolicyCfg` |
| **Environment Wrapper** | `CoRlVecEnvWrapper` |

These components bridge Isaac Lab's `ManagerBasedRLEnv` with the RSL-RL training library and enable model export to multiple formats for deployment.

**Sources:** [scripts/co_rl/core/wrapper/__init__.py:1-16]()

---

## Configuration Best Practices

### Extension Metadata Management

When adapting `lab.flamingo` for custom extensions:

1. **Update Package Title**: Change `title` from `"Extension Template"` to descriptive name
2. **Set Correct Version**: Use semantic versioning (MAJOR.MINOR.PATCH)
3. **Update Author Info**: Replace placeholder author/maintainer fields
4. **Add Relevant Keywords**: Include searchable terms for task types and robot platforms

### Dependency Management

- Keep `[dependencies]` synchronized with actual imports in code
- Use empty dictionary `{}` for Isaac Lab packages (version managed by framework)
- Do not add dependencies not actually used by the extension

### Python Configuration

- Fix the typo in `known_firstparty`: use `"lab.flamingo"` not `"lab.flaingo"`
- Adjust `line_length` if project uses different style guidelines
- Enable stricter type checking once codebase matures:
  ```toml
  reportGeneralTypeIssues = "warning"
  reportOptionalMemberAccess = "error"
  ```

### Lab Settings

Only uncomment `apt_deps` or `ros_ws` if actually needed:
- `apt_deps`: System packages required at runtime (e.g., specialized sensors)
- `ros_ws`: ROS packages for hardware interface or communication

**Sources:** [config/extension.toml:1-43](), [pyproject.toml:1-86]()

---

## Summary

The `lab.flamingo` extension integrates with Isaac Lab through two configuration files:

1. **extension.toml**: Declares the extension to Isaac Lab, specifies dependencies on Isaac Lab packages (`isaaclab`, `isaaclab_assets`, `isaaclab_rl`, etc.), and registers the `lab.flamingo` Python module
2. **pyproject.toml**: Configures build tools (setuptools), import sorting (isort), and type checking (pyright) for development

The extension loading process parses `extension.toml`, validates dependencies, registers the module namespace, and triggers task registration when imported. The wrapper module organization in `scripts/co_rl/core/wrapper/` provides utilities for environment adaptation and model export.

For information on how registered tasks are configured, see [Environment Configuration Classes](#3.1) and [Task Registration](#3.6).