<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/hud.png](docs/images/hud.png)
- [docs/images/vae_comparation.png](docs/images/vae_comparation.png)
- [vae/train_vae.py](vae/train_vae.py)

</details>



This document provides a comprehensive overview of the CARLA-SB3-RL-Training-Environment, a complete reinforcement learning training framework for autonomous driving research. The system integrates the CARLA simulator with Stable Baselines3 algorithms and includes visual processing via Variational Autoencoders (VAEs) to enable end-to-end deep reinforcement learning for vehicle control tasks.

The framework provides an out-of-the-box solution for conducting multiple DRL experiments with configurable reward functions, state representations, and learning algorithms. For specific implementation details of individual components, see [Core Training System](#2), [CARLA Environment](#3), and [VAE Visual Processing](#4).

## System Architecture

The CARLA-SB3-RL-Training-Environment consists of several interconnected subsystems that work together to provide a complete autonomous driving training pipeline.

```mermaid
graph TB
    subgraph "Experiment Management Layer"
        RunExp["run_experiments.py"]
        Config["config.py"]
    end
    
    subgraph "Core Training Pipeline"
        Train["train.py"]
        Eval["eval.py"]
        EvalPlots["eval_plots.py"]
    end
    
    subgraph "CARLA Integration Layer"
        CarlaEnv["CarlaRouteEnv"]
        BirdView["CarlaBirdView"]
        RewardFns["reward_functions.py"]
        StateCommons["state_commons.py"]
    end
    
    subgraph "Visual Processing Pipeline"
        VAETrain["vae/train_vae.py"]
        VAEModels["vae_64/vae_64_augmentation"]
        CollectManual["collect_data_manual_env.py"]
        CollectRL["collect_data_rl_env.py"]
    end
    
    subgraph "Environment Wrappers"
        HistoryWrapper["HistoryWrapperObsDict"]
        FrameSkip["FrameSkip"]
        Wrappers["wrappers.py"]
    end
    
    subgraph "External Systems"
        CARLA["CARLA Simulator 0.9.13"]
        SB3["Stable Baselines3"]
        TensorBoard["TensorBoard Logging"]
    end
    
    RunExp --> Train
    RunExp --> Eval
    Config --> Train
    Config --> Eval
    
    Train --> CarlaEnv
    Eval --> CarlaEnv
    
    CarlaEnv --> CARLA
    CarlaEnv --> RewardFns
    CarlaEnv --> StateCommons
    
    StateCommons --> VAEModels
    CollectManual --> VAETrain
    CollectRL --> VAETrain
    VAETrain --> VAEModels
    
    CarlaEnv --> HistoryWrapper
    HistoryWrapper --> FrameSkip
    
    Train --> SB3
    Train --> TensorBoard
    Eval --> EvalPlots
```

**System Architecture Overview**
*Core components and their relationships in the CARLA-SB3 training environment*

Sources: [README.md:1-109](), [run_experiments.py](), [train.py](), [eval.py](), [config.py](), [carla_env/]()

## Core Components

### Training and Experiment Management

The system uses a hierarchical approach to manage training experiments and evaluations:

| Component | File | Purpose |
|-----------|------|---------|
| Experiment Orchestrator | `run_experiments.py` | Manages batch execution of multiple training runs |
| Training Script | `train.py` | Individual model training with SB3 algorithms |
| Evaluation Script | `eval.py` | Model performance assessment and metrics generation |
| Configuration Manager | `config.py` | Centralized parameter and hyperparameter management |

The `config.py` system provides centralized control over:
- RL algorithms (PPO, SAC, DDPG) and their parameters
- State representation components (`steer`, `throttle`, `speed`, `rgb_camera`, etc.)
- Reward function selection and parameters
- VAE model selection (`vae_64`, `vae_64_augmentation`)
- Environment wrappers and observation resolution

Sources: [README.md:34-47](), [train.py](), [eval.py](), [run_experiments.py](), [config.py]()

### CARLA Environment Integration

The system provides a Gym-compatible interface to the CARLA simulator through specialized environment classes:

```mermaid
graph TB
    subgraph "CARLA Environment Layer"
        CarlaRouteEnv["CarlaRouteEnv<br/>(Main Gym Interface)"]
        BirdView["CarlaBirdView<br/>(Visualization Environment)"]
    end
    
    subgraph "State Processing"
        StateCommons["state_commons.py<br/>(Observation Processing)"]
        VAEEncode["create_encode_state_fn<br/>(VAE Integration)"]
        RewardFns["reward_functions.py<br/>(Reward Calculation)"]
    end
    
    subgraph "CARLA Wrappers"
        WorldWrapper["World Wrapper"]
        VehicleWrapper["Vehicle Wrapper"]
        SensorWrappers["Sensor Wrappers"]
    end
    
    subgraph "Gym Environment Wrappers"
        HistoryWrapper["HistoryWrapperObsDict<br/>(Temporal Context)"]
        FrameSkip["FrameSkip<br/>(Action Repetition)"]
    end
    
    CarlaRouteEnv --> StateCommons
    CarlaRouteEnv --> RewardFns
    StateCommons --> VAEEncode
    
    CarlaRouteEnv --> WorldWrapper
    CarlaRouteEnv --> VehicleWrapper
    CarlaRouteEnv --> SensorWrappers
    
    CarlaRouteEnv --> HistoryWrapper
    HistoryWrapper --> FrameSkip
```

**CARLA Environment Architecture**
*Environment wrappers and processing pipeline for CARLA integration*

The `CarlaRouteEnv` class serves as the primary interface, providing:
- Route-based navigation tasks with configurable spawn and destination points
- Multi-modal observations including RGB cameras, segmentation, and vehicle telemetry
- Configurable action spaces for throttle, steering, and braking
- Integration with evaluation routes for consistent performance assessment

Sources: [carla_env/envs/carla_env.py](), [carla_env/state_commons.py](), [carla_env/reward_functions.py](), [carla_env/wrappers.py]()

### VAE Visual Processing Pipeline

The system includes a complete pipeline for training and using Variational Autoencoders to compress visual observations:

```mermaid
graph LR
    subgraph "Data Collection Phase"
        ManualCollect["collect_data_manual_env.py<br/>(Human Control)"]
        RLCollect["collect_data_rl_env.py<br/>(RL Agent Control)"]
        CarlaImages["RGB & Segmentation<br/>Images from CARLA"]
    end
    
    subgraph "VAE Training Phase"
        ImageDataset["ImagePairDataset<br/>(Data Loading)"]
        VAETraining["vae/train_vae.py<br/>(Model Training)"]
        Augmentation["Data Augmentation<br/>(ColorJitter, Blur, etc.)"]
    end
    
    subgraph "Model Integration"
        VAEModels["vae_64/<br/>vae_64_augmentation<br/>(Trained Models)"]
        EncodeFunction["create_encode_state_fn<br/>(State Integration)"]
        RLTraining["RL Training with<br/>Compressed Observations"]
    end
    
    ManualCollect --> CarlaImages
    RLCollect --> CarlaImages
    CarlaImages --> ImageDataset
    ImageDataset --> Augmentation
    Augmentation --> VAETraining
    VAETraining --> VAEModels
    VAEModels --> EncodeFunction
    EncodeFunction --> RLTraining
```

**VAE Processing Pipeline**
*Visual observation compression workflow from data collection to RL integration*

The VAE system supports two data collection modes:
- Manual collection via `collect_data_manual_env.py` for human-controlled data gathering
- RL-based collection via `collect_data_rl_env.py` for automated data collection using early-stage agents

Sources: [vae/train_vae.py:1-245](), [carla_env/envs/collect_data_manual_env.py](), [carla_env/envs/collect_data_rl_env.py](), [carla_env/state_commons.py]()

## Data Flow and Processing

The system processes information through several distinct stages:

```mermaid
graph TD
    subgraph "Observation Processing Flow"
        RawSensors["Raw CARLA Sensors<br/>(RGB, Segmentation, LiDAR)"]
        VAEProcessing["VAE Encoding<br/>(Optional)"]
        StateAggregation["State Commons<br/>Aggregation"]
        GymObservation["Gym Observation<br/>Space"]
    end
    
    subgraph "Action Processing Flow"
        AgentAction["RL Agent Action<br/>(Throttle, Steer)"]
        ActionSmoothing["Action Smoothing<br/>(Optional)"]
        CarlaControl["CARLA Vehicle<br/>Control"]
    end
    
    subgraph "Reward Processing Flow"
        VehicleState["Vehicle Telemetry<br/>(Speed, Position, etc.)"]
        RewardFunction["Reward Function<br/>Computation"]
        RewardSignal["Reward Signal<br/>to Agent"]
    end
    
    subgraph "Training Loop"
        SB3Algorithm["SB3 Algorithm<br/>(PPO/SAC/DDPG)"]
        PolicyUpdate["Policy Network<br/>Update"]
        TensorBoardLog["TensorBoard<br/>Logging"]
    end
    
    RawSensors --> VAEProcessing
    VAEProcessing --> StateAggregation
    StateAggregation --> GymObservation
    GymObservation --> SB3Algorithm
    
    SB3Algorithm --> AgentAction
    AgentAction --> ActionSmoothing
    ActionSmoothing --> CarlaControl
    
    CarlaControl --> VehicleState
    VehicleState --> RewardFunction
    RewardFunction --> RewardSignal
    RewardSignal --> SB3Algorithm
    
    SB3Algorithm --> PolicyUpdate
    PolicyUpdate --> TensorBoardLog
```

**Training Data Flow**
*End-to-end information processing from CARLA sensors to policy updates*

Sources: [carla_env/state_commons.py](), [carla_env/reward_functions.py](), [train.py](), [carla_env/envs/carla_env.py]()

## Configuration and Extensibility

The system's modular design enables extensive customization through the configuration system:

### State Configuration
The `state` parameter in `config.py` accepts a list of observation components:
- Vehicle dynamics: `steer`, `throttle`, `brake`, `speed`
- Navigation: `angle_next_waypoint`, `maneuver`, `waypoints`
- Visual: `rgb_camera`, `seg_camera` (with optional VAE encoding)
- Goal-oriented: `end_wp_vector`, `end_wp_fixed`, `distance_goal`

### Reward Function Selection
Multiple reward functions are available in `reward_functions.py`:
- Distance-based rewards for route completion
- Speed maintenance rewards
- Lane centering penalties
- Collision avoidance mechanisms

### Algorithm Integration
The system supports all Stable Baselines3 algorithms with configurable hyperparameters:
- PPO (Proximal Policy Optimization)
- SAC (Soft Actor-Critic)  
- DDPG (Deep Deterministic Policy Gradient)

Sources: [README.md:34-47](), [config.py](), [carla_env/reward_functions.py](), [carla_env/state_commons.py]()

## Evaluation and Analysis

The evaluation system provides comprehensive performance analysis:

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        LoadModel["Model Loading<br/>from Checkpoints"]
        EvalRoutes["Evaluation Routes<br/>(Configurable)"]
        StepData["Step-by-Step<br/>Data Collection"]
        Metrics["Performance Metrics<br/>Generation"]
    end
    
    subgraph "Output Generation"
        EvalCSV["eval.csv<br/>(Detailed Logs)"]
        EvalPlots["eval.png<br/>(Visualizations)"]
        SummaryStats["Summary Statistics<br/>(Success Rate, etc.)"]
    end
    
    LoadModel --> EvalRoutes
    EvalRoutes --> StepData
    StepData --> Metrics
    Metrics --> EvalCSV
    Metrics --> EvalPlots
    Metrics --> SummaryStats
```

**Evaluation System Architecture**
*Model assessment and performance analysis workflow*

The evaluation system runs 4 episodes by default and generates:
- Detailed CSV logs with step-by-step data
- Performance visualizations via `eval_plots.py`
- Summary statistics for route completion and safety metrics

Sources: [eval.py](), [eval_plots.py](), [README.md:62-71]()

---

