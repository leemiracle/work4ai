<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 1 Overview · fetched 2026-12-07 -->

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

