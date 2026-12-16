<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_agent.py](core/carla_agent.py)
- [core/carla_env.py](core/carla_env.py)
- [core/learning.py](core/learning.py)
- [weights/stage-s4/checkpoint](weights/stage-s4/checkpoint)
- [weights/stage-s4/config.json](weights/stage-s4/config.json)
- [weights/stage-s4/dynamics_model.index](weights/stage-s4/dynamics_model.index)
- [weights/stage-s4/policy_net.index](weights/stage-s4/policy_net.index)
- [weights/stage-s4/value_net.index](weights/stage-s4/value_net.index)

</details>



## Purpose and Scope

This document provides an overview of the major system components and their interactions in the CARLA driving reinforcement learning agent system. It covers the core architectural patterns, component relationships, and data flow between the PPO agent, CARLA environment interface, neural networks, and curriculum learning orchestration.

For detailed information about the neural network architecture, see [Neural Network Architecture](#2.1). For specifics about the CARLA environment interface, see [CARLA Environment Interface](#2.2). For PPO agent implementation details, see [PPO Agent Implementation](#2.3).

## High-Level System Overview

The system implements a sophisticated autonomous driving agent using Proximal Policy Optimization (PPO) trained through a five-stage curriculum in the CARLA simulator. The architecture follows a modular design with clear separation between the RL agent, environment interface, neural networks, and training orchestration.

### High-Level System Architecture

```mermaid
graph TB
    subgraph "Training Orchestration"
        main["main.py<br/>Training Entry Point"]
        learning["core.learning<br/>Stage Management"]
        stages["Curriculum Stages<br/>S1 → S2 → S3 → S4 → S5"]
    end
    
    subgraph "Core RL Framework"
        agent["CARLAgent<br/>PPO Implementation"]
        memory["CARLAMemory<br/>Experience Buffer"]
        network["CARLANetwork<br/>Policy/Value/Dynamics"]
    end
    
    subgraph "Environment Interface"
        env["CARLAEnv<br/>Gym Wrapper"]
        carla["CARLA Simulator<br/>Physics & Rendering"]
    end
    
    subgraph "Model Persistence"
        weights["Model Weights<br/>stage-s1 to stage-s5"]
        config["Configuration Files<br/>Hyperparameters"]
    end
    
    main --> learning
    learning --> stages
    stages --> agent
    agent --> memory
    agent --> network
    agent --> env
    env --> carla
    agent -.-> weights
    agent -.-> config
```

Sources: [core/carla_agent.py:59-98](), [core/learning.py:68-113](), [core/carla_env.py:17-55]()

## Core Component Architecture

The system is built around four primary components that handle different aspects of the autonomous driving pipeline:

### Component Interaction Model

```mermaid
graph TD
    subgraph "CARLAgent Components"
        agent_main["CARLAgent<br/>PPO Controller"]
        policy_net["Policy Network<br/>Action Selection"]
        value_net["Value Network<br/>State Evaluation"]
        dynamics_net["Dynamics Network<br/>Environment Modeling"]
        agent_memory["CARLAMemory<br/>Experience Storage"]
    end
    
    subgraph "CARLAEnv Components"
        env_main["CARLAEnv<br/>Environment Controller"]
        obs_proc["Observation Processing<br/>Multi-modal Features"]
        reward_calc["Reward Calculation<br/>Speed × Similarity"]
        action_conv["Action Conversion<br/>Vehicle Controls"]
    end
    
    subgraph "Stage Components"
        stage_ctrl["Stage<br/>Training Controller"]
        stage_config["Environment Config<br/>Towns, Weather, Traffic"]
        stage_hyper["Hyperparameters<br/>LR, Clip, Entropy"]
    end
    
    agent_main --> policy_net
    agent_main --> value_net
    agent_main --> dynamics_net
    agent_main --> agent_memory
    agent_main <--> env_main
    env_main --> obs_proc
    env_main --> reward_calc
    env_main --> action_conv
    stage_ctrl --> agent_main
    stage_ctrl --> env_main
    stage_ctrl --> stage_config
    stage_ctrl --> stage_hyper
```

Sources: [core/carla_agent.py:59-98](), [core/carla_env.py:17-55](), [core/learning.py:68-113]()

### Key Component Responsibilities

| Component | Primary Responsibility | Key Classes/Functions |
|-----------|----------------------|---------------------|
| **Agent** | PPO algorithm implementation, neural network management | `CARLAgent`, `CARLAMemory` |
| **Environment** | CARLA simulator interface, observation/reward processing | `CARLAEnv`, multi-modal feature extraction |
| **Networks** | Policy, value, and dynamics neural networks | `CARLANetwork`, ShuffleNet backbone |
| **Orchestration** | Curriculum stage management, training pipeline | `Stage`, stage functions (S1-S5) |

## Agent-Environment Interaction Flow

The training loop follows a standard RL pattern with PPO-specific enhancements for continuous control and multi-modal observations:

### Training Episode Flow

```mermaid
sequenceDiagram
    participant Stage as "Stage Controller"
    participant Agent as "CARLAgent"
    participant Env as "CARLAEnv"
    participant CARLA as "CARLA Simulator"
    participant Network as "CARLANetwork"
    participant Memory as "CARLAMemory"
    
    Stage->>Agent: "Initialize episode"
    Agent->>Env: "reset()"
    Env->>CARLA: "Reset world, spawn vehicle"
    CARLA-->>Env: "Initial multi-modal observation"
    
    loop "Timesteps (up to episode limit)"
        Env-->>Agent: "Multi-modal state<br/>[image, road, vehicle, navigation]"
        Agent->>Network: "Process observation"
        Network-->>Agent: "Action distribution, value estimate"
        Agent->>Env: "Execute action [throttle/brake, steer]"
        Env->>CARLA: "Apply vehicle control"
        CARLA-->>Env: "Next state, collision status"
        Env-->>Agent: "Reward = speed × similarity / distance²"
        Agent->>Memory: "Store transition"
        
        alt "Episode termination"
            Note over Env: "Collision or timeout"
            break
        end
    end
    
    Agent->>Agent: "Compute GAE advantages"
    Agent->>Network: "PPO policy/value updates"
```

Sources: [core/carla_agent.py:129-146](), [core/carla_env.py:241-252](), [core/carla_agent.py:323-331]()

## Multi-Modal Observation Processing

The system processes four distinct types of observations that provide comprehensive environmental awareness:

### Observation Space Architecture

```mermaid
graph TB
    subgraph "Raw Sensor Data"
        cameras["RGB Cameras<br/>front, left, right"]
        imu_sensor["IMU Sensor<br/>acceleration, angular velocity"]
        collision_sensor["Collision Detector<br/>collision events"]
    end
    
    subgraph "Processed Observations"
        image_obs["Image Observation<br/>90×120×3 normalized RGB"]
        road_obs["Road Features (9D)<br/>intersection, traffic_light, speed_limit"]
        vehicle_obs["Vehicle Features (4D)<br/>similarity, speed, throttle, brake"]
        nav_obs["Navigation Features (5D)<br/>waypoint distances"]
    end
    
    subgraph "Feature Processing"
        image_proc["Image Processing<br/>resize, normalize, augment"]
        road_proc["Road Feature Extraction<br/>waypoint analysis, traffic lights"]
        vehicle_proc["Vehicle State Extraction<br/>control state, kinematics"]
        nav_proc["Navigation Processing<br/>route waypoint distances"]
    end
    
    cameras --> image_proc
    imu_sensor --> vehicle_proc
    collision_sensor --> road_proc
    
    image_proc --> image_obs
    road_proc --> road_obs
    vehicle_proc --> vehicle_obs
    nav_proc --> nav_obs
```

Sources: [core/carla_env.py:128-131](), [core/carla_env.py:301-321](), [core/carla_env.py:335-382]()

## Curriculum Learning Pipeline

The training progresses through five curriculum stages with increasing environmental complexity and evolving hyperparameters:

### Curriculum Stage Progression

```mermaid
flowchart TD
    start["Training Initialization"] --> s1["Stage S1<br/>Fixed Origins (10)<br/>No Dynamic Objects<br/>Town03 Only"]
    
    s1 --> load1["Load S1 Weights"] --> s2["Stage S2<br/>Random Origins (50)<br/>50 Pedestrians<br/>Town03 Only"]
    
    s2 --> load2["Load S2 Weights"] --> s3["Stage S3<br/>Random Origins<br/>50 Vehicles + 50 Pedestrians<br/>Light Weather Variation"]
    
    s3 --> load3["Load S3 Weights"] --> s4["Stage S4<br/>Multiple Towns<br/>Regular Traffic<br/>Data Augmentation (0.0→1.0)"]
    
    s4 --> load4["Load S4 Weights"] --> s5["Stage S5<br/>Dense Traffic<br/>100 Vehicles + 200 Pedestrians<br/>Full Weather Variation"]
    
    subgraph "Hyperparameter Evolution"
        lr_decay["Learning Rate: 3e-4 → 1e-5"]
        clip_tighten["Clip Ratio: 0.2 → 0.1"]
        aug_increase["Augmentation: 0.0 → 1.0"]
    end
    
    s1 -.-> lr_decay
    s2 -.-> lr_decay
    s3 -.-> clip_tighten
    s4 -.-> aug_increase
    s5 -.-> aug_increase
```

Sources: [core/learning.py:311-339](), [core/learning.py:342-369](), [core/learning.py:372-409](), [core/learning.py:412-450](), [core/learning.py:453-498]()

### Stage Configuration Parameters

| Stage | Origins | Dynamic Objects | Towns | Weather | Data Aug | Learning Rate |
|-------|---------|----------------|-------|---------|----------|---------------|
| **S1** | 10 fixed | None | Town03 | Clear | 0.0 | 3e-4 |
| **S2** | 50 random | 50 pedestrians | Town03 | Clear | 0.0 | 3e-4 |  
| **S3** | Random | 50 vehicles + 50 pedestrians | Town03 | Light variation | 0.0 | 3e-4 |
| **S4** | Random | 50 vehicles + 50 pedestrians | Multiple | Light variation | 1.0 | 3e-4 |
| **S5** | Random | 100 vehicles + 200 pedestrians | Specified | Full variation | 1.0 | 1e-5 |

## Model Persistence and Weight Management

The system maintains separate model components across curriculum stages with hierarchical weight organization:

### Weight Organization Structure

```mermaid
graph TB
    subgraph "Stage Directories"
        s1_dir["weights/stage-s1/"]
        s2_dir["weights/stage-s2/"]
        s3_dir["weights/stage-s3/"]
        s4_dir["weights/stage-s4/"]
        s5_dir["weights/stage-s5/"]
    end
    
    subgraph "Model Components (per stage)"
        dynamics["dynamics_model.*<br/>Shared feature extractor"]
        policy["policy_net.*<br/>Action selection network"]
        value["value_net.*<br/>State value network"]
        config["config.json<br/>Hyperparameter state"]
        checkpoint["checkpoint<br/>TensorFlow checkpoint info"]
    end
    
    s1_dir --> dynamics
    s1_dir --> policy
    s1_dir --> value
    s1_dir --> config
    s1_dir --> checkpoint
    
    s4_dir --> dynamics
    s4_dir --> policy
    s4_dir --> value
    s4_dir --> config
    s4_dir --> checkpoint
```

Sources: [weights/stage-s4/dynamics_model.index:1-27](), [weights/stage-s4/policy_net.index:1-14](), [weights/stage-s4/value_net.index:1-17](), [weights/stage-s4/config.json:1-1]()

Each stage directory contains:
- **`dynamics_model.*`**: Shared neural network weights for feature extraction and environment modeling
- **`policy_net.*`**: Policy network weights for action selection using Beta distributions  
- **`value_net.*`**: Value network weights for state value estimation with base×10^exponent encoding
- **`config.json`**: Serialized hyperparameter states for learning rates, entropy coefficients, clip ratios
- **`checkpoint`**: TensorFlow checkpoint metadata for model loading/saving

The weight loading mechanism in `CARLAgent.load_weights()` supports both full model loading (policy + value + dynamics) and selective loading for transfer learning between curriculum stages.

Sources: [core/carla_agent.py:581-584](), [core/carla_agent.py:94-96]()

---

