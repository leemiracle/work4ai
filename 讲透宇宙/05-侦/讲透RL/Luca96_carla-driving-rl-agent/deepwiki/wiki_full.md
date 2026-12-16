# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [main.py](main.py)
- [src/agent_town01_day.gif](src/agent_town01_day.gif)
- [src/agent_town02_day.gif](src/agent_town02_day.gif)
- [src/agent_town07_eve.gif](src/agent_town07_eve.gif)
- [src/agent_town07_night.gif](src/agent_town07_night.gif)

</details>



This document provides a comprehensive overview of the CARLA Driving RL Agent system, a deep reinforcement learning framework for autonomous driving. The system implements Proximal Policy Optimization (PPO) within the CARLA 0.9.9 simulator using a progressive curriculum learning approach across five increasingly complex training stages.

The material covered includes the system architecture, curriculum learning pipeline, neural network design, and training methodology. For detailed implementation specifics of individual components, see [System Architecture](#2). For training execution details, see [Training System](#3).

## System Purpose and Capabilities

The CARLA Driving RL Agent is designed to train autonomous driving policies through reinforcement learning in simulated environments. The system employs a curriculum learning strategy that progressively increases environmental complexity across five stages (S1-S5), enabling robust policy development from simple scenarios to dense traffic conditions.

**Core Capabilities:**
- Multi-modal observation processing (RGB images, road features, vehicle state, navigation)
- Progressive curriculum learning across 5 training stages
- PPO-based policy optimization with shared feature extraction
- Evaluation across multiple CARLA towns and traffic configurations
- Model persistence and stage-to-stage weight transfer

```mermaid
graph TB
    subgraph "Training Pipeline"
        MAIN["main.py<br/>Training Orchestrator"]
        LEARNING["core.learning<br/>Stage Management"]
        STAGES["Curriculum Stages<br/>S1 → S2 → S3 → S4 → S5"]
    end
    
    subgraph "Core Components"
        AGENT["CARLAgent<br/>PPO Agent"]
        ENV["CARLAEnv<br/>Gym Interface"]
        NETWORK["CARLANetwork<br/>Neural Architecture"]
        MEMORY["CARLAMemory<br/>Experience Buffer"]
    end
    
    subgraph "CARLA Simulation"
        CARLA["CARLA 0.9.9<br/>Simulator"]
        TOWNS["Towns 01-10<br/>Test Environments"]
        WEATHER["Weather Conditions<br/>Train/Test Sets"]
        TRAFFIC["Traffic Scenarios<br/>No/Regular/Dense"]
    end
    
    MAIN --> LEARNING
    LEARNING --> STAGES
    STAGES --> AGENT
    AGENT --> ENV
    AGENT --> NETWORK
    AGENT --> MEMORY
    ENV --> CARLA
    CARLA --> TOWNS
    CARLA --> WEATHER
    CARLA --> TRAFFIC
```

**Sources:** [main.py:1-104](), [README.md:1-163]()

## Curriculum Learning Architecture

The system implements a five-stage curriculum learning approach where each stage builds upon the previous one by increasing environmental complexity and adjusting hyperparameters for stable learning.

**Stage Progression:**

| Stage | Environment | Traffic | Learning Rate | Clip Ratio | Data Aug |
|-------|-------------|---------|---------------|------------|----------|
| S1 | Fixed origins, no dynamic objects | None | 3e-4 | 0.2 | 0.0 |
| S2 | Random origins | 50 pedestrians | 3e-5 | 0.15 | 0.0 |
| S3 | Random origins, weather variation | 50 vehicles + 50 pedestrians | 3e-5 | 0.125 | 0.0 |
| S4 | Multiple towns | Regular traffic | 1e-5 | 0.1 | 1.0 |
| S5 | Dense environment | 100 vehicles + 200 pedestrians | 1e-5 | 0.1 | 0.8 |

```mermaid
flowchart LR
    START["System Start"] --> S1["stage_s1()<br/>Simple Environment"]
    S1 --> |"Load Weights"| S2["stage_s2()<br/>Add Pedestrians"]
    S2 --> |"Load Weights"| S3["stage_s3()<br/>Add Vehicles"]
    S3 --> |"Load Weights"| S4["stage_s4()<br/>Multiple Towns"]
    S4 --> |"Load Weights"| S5["stage_s5()<br/>Dense Traffic"]
    S5 --> EVAL["Evaluation<br/>8 Towns × 3 Traffic × 2 Weather"]
    
    subgraph "Hyperparameter Evolution"
        LR["Learning Rate: 3e-4 → 1e-5"]
        CLIP["Clip Ratio: 0.2 → 0.1"]
        AUG["Data Aug: 0.0 → 1.0"]
    end
```

**Sources:** [main.py:47-91](), [main.py:94-102]()

## Agent Architecture

The `CARLAgent` implements PPO with a sophisticated multi-modal neural network architecture. The system processes four types of observations through specialized networks before combining them into a shared representation.

**Neural Network Pipeline:**
- **Image Processing**: ShuffleNet v2 for RGB camera inputs (90×120×3)
- **Feature Extraction**: Separate MLPs for road, vehicle, and navigation features
- **Temporal Processing**: GRUs for each observation modality
- **Shared Representation**: 512-unit linear combination layer
- **Output Heads**: Policy (Beta distribution) and Value networks

```mermaid
graph TB
    subgraph "Multi-Modal Inputs"
        IMG["RGB Images<br/>90×120×3"]
        ROAD["Road Features<br/>intersection, traffic_light, speed_limit"]
        VEH["Vehicle State<br/>speed, throttle, brake, similarity"]
        NAV["Navigation<br/>waypoint distances"]
    end
    
    subgraph "Feature Processing"
        SHUFFLE["ShuffleNet v2<br/>Image CNN"]
        ROAD_MLP["Road MLP"]
        VEH_MLP["Vehicle MLP"] 
        NAV_MLP["Navigation MLP"]
    end
    
    subgraph "Temporal Processing"
        IMG_GRU["Image GRU"]
        ROAD_GRU["Road GRU"]
        VEH_GRU["Vehicle GRU"]
        NAV_GRU["Navigation GRU"]
    end
    
    subgraph "Shared Architecture"
        CONCAT["Feature Concatenation"]
        LINEAR["Linear Layer<br/>512 units"]
    end
    
    subgraph "Output Networks"
        POLICY["Policy Network<br/>Beta Distribution"]
        VALUE["Value Network<br/>State Value"]
        DYNAMICS["Dynamics Model<br/>Auxiliary Predictions"]
    end
    
    IMG --> SHUFFLE --> IMG_GRU
    ROAD --> ROAD_MLP --> ROAD_GRU
    VEH --> VEH_MLP --> VEH_GRU
    NAV --> NAV_MLP --> NAV_GRU
    
    IMG_GRU --> CONCAT
    ROAD_GRU --> CONCAT
    VEH_GRU --> CONCAT
    NAV_GRU --> CONCAT
    
    CONCAT --> LINEAR
    LINEAR --> POLICY
    LINEAR --> VALUE
    LINEAR --> DYNAMICS
```

**Sources:** [README.md:92-102]()

## Training Configuration

Each curriculum stage uses specific hyperparameters optimized for stable learning progression. The system employs consistent training parameters across stages while adjusting environment complexity and learning rates.

**Common Training Parameters:**
- Episodes per stage: 5
- Timesteps per episode: 512
- Batch size: 64
- Gamma (discount factor): 0.9999
- Lambda (GAE parameter): 0.999
- Update frequency: 1
- Entropy regularization: 1.0-2.0
- Seed regularization: True

```mermaid
graph LR
    subgraph "Training Loop"
        COLLECT["Experience Collection<br/>Episodes & Timesteps"]
        UPDATE["PPO Updates<br/>Policy & Value"]
        SAVE["Model Persistence<br/>stage-sX directories"]
    end
    
    subgraph "Stage Configuration"
        PARAMS["Hyperparameters<br/>learning_rate, clip_ratio"]
        ENV_CONFIG["Environment<br/>traffic, weather, towns"]
        AUG_CONFIG["Data Augmentation<br/>aug_intensity"]
    end
    
    PARAMS --> COLLECT
    ENV_CONFIG --> COLLECT
    AUG_CONFIG --> COLLECT
    COLLECT --> UPDATE
    UPDATE --> SAVE
    SAVE --> |"Next Stage"| COLLECT
```

**Sources:** [main.py:49-89]()

## Evaluation Framework

The system evaluates trained agents across comprehensive scenarios including 8 CARLA towns, 3 traffic density levels, and 2 weather conditions. Evaluation metrics include collision rate, similarity, speed, waypoint distance, total reward, and timesteps.

**Evaluation Configuration:**
- **Towns**: Town01, Town02, Town03, Town04, Town05, Town06, Town07, Town10
- **Traffic Levels**: no, regular, dense
- **Weather Modes**: train, test
- **Metrics**: collision rate, similarity, speed, waypoint distance, total reward, timesteps

The evaluation systematically tests generalization across environments the agent was not specifically trained on, providing comprehensive performance assessment.

**Sources:** [main.py:94-102](), [README.md:112-135]()

---

# Page: System Architecture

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

# Page: Neural Network Architecture

# Neural Network Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_agent.py](core/carla_agent.py)
- [core/networks.py](core/networks.py)

</details>



This document provides a detailed overview of the neural network architecture used by the CARLA driving agent. It covers the multi-modal observation processing, shared dynamics network, policy and value network structures, and auxiliary prediction components implemented in the `CARLANetwork` class.

For information about how this network is used within the PPO training algorithm, see [PPO Agent Implementation](#2.3). For details on the CARLA environment interface that provides the multi-modal observations, see [CARLA Environment Interface](#2.2).

## Overview

The CARLA agent uses a sophisticated multi-modal neural network architecture that processes four distinct types of observations: RGB camera images, road features, vehicle state, and navigation waypoints. The architecture employs a shared dynamics network that feeds into separate policy and value networks, following the actor-critic paradigm used in PPO.

### Core Network Architecture

```mermaid
graph TB
    subgraph "Multi-Modal Inputs"
        IMAGE["state_image<br/>RGB Camera<br/>(90×360×3)"]
        ROAD["state_road<br/>Road Features<br/>(intersection, traffic_light, etc.)"]
        VEHICLE["state_vehicle<br/>Vehicle State<br/>(speed, throttle, brake)"]
        NAV["state_navigation<br/>Navigation<br/>(waypoint distances)"]
        ACTION["action<br/>Previous Action<br/>(2D continuous)"]
    end
    
    subgraph "Feature Extraction"
        SHUFFLE["shufflenet_v2<br/>Image CNN"]
        ROAD_NET["feature_net<br/>Road MLP"]
        VEH_NET["feature_net<br/>Vehicle MLP"]
        NAV_NET["feature_net<br/>Navigation MLP"]
    end
    
    subgraph "Temporal Aggregation"
        IMG_GRU["GRU<br/>(256 units)"]
        ROAD_GRU["GRU<br/>(32 units)"]
        VEH_GRU["GRU<br/>(32 units)"]
        NAV_GRU["GRU<br/>(32 units)"]
    end
    
    subgraph "Shared Dynamics Network"
        CONCAT["concatenate"]
        LINEAR["linear_combination<br/>(512 units)"]
    end
    
    subgraph "Output Networks"
        POLICY["PolicyNetwork<br/>Beta Distribution"]
        VALUE["ValueNetwork<br/>Base + Exponent"]
    end
    
    subgraph "Auxiliary Outputs"
        SPEED["Speed Prediction"]
        SIMILARITY["Similarity Prediction"]
    end
    
    IMAGE --> SHUFFLE --> IMG_GRU
    ROAD --> ROAD_NET --> ROAD_GRU  
    VEHICLE --> VEH_NET --> VEH_GRU
    NAV --> NAV_NET --> NAV_GRU
    
    IMG_GRU --> CONCAT
    ROAD_GRU --> CONCAT
    VEH_GRU --> CONCAT
    NAV_GRU --> CONCAT
    
    CONCAT --> LINEAR
    LINEAR --> POLICY
    LINEAR --> VALUE
    
    POLICY --> SPEED
    POLICY --> SIMILARITY
    VALUE --> SPEED
    VALUE --> SIMILARITY
```

**Sources:** [core/networks.py:37-56](), [core/networks.py:147-176](), [core/carla_agent.py:63-68]()

## Multi-Modal Observation Processing

The network processes four distinct types of observations, each through specialized feature extraction networks designed for their specific data characteristics.

### Input Specifications

| Modality | Shape | Description | Processing Network |
|----------|-------|-------------|-------------------|
| `state_image` | `(time_horizon, 90, 360, 3)` | RGB camera images | `shufflenet_v2` |
| `state_road` | `(time_horizon, road_features)` | Traffic lights, intersections, speed limits | `feature_net` |
| `state_vehicle` | `(time_horizon, vehicle_features)` | Speed, throttle, brake, similarity | `feature_net` |
| `state_navigation` | `(time_horizon, 10)` | Waypoint distances | `feature_net` |
| `action` | `(2,)` | Previous action (throttle/brake, steer) | Direct input |

The `time_horizon` parameter allows the network to process sequences of observations, enabling temporal reasoning about the environment state.

**Sources:** [core/networks.py:241-244](), [core/networks.py:40-43]()

### Feature Extraction Networks

```mermaid
graph LR
    subgraph "Image Processing"
        IMG_IN["state_image<br/>(time_horizon, 90, 360, 3)"]
        SHUFFLE_NET["shufflenet_v2<br/>Lightweight CNN<br/>g=1.0, last_channels=768"]
        IMG_FEATURES["Image Features<br/>(time_horizon, feature_dim)"]
    end
    
    subgraph "Tabular Feature Processing"
        ROAD_IN["state_road"]
        VEH_IN["state_vehicle"]  
        NAV_IN["state_navigation"]
        
        ROAD_MLP["Road MLP<br/>units=16, layers=2<br/>activation=relu6"]
        VEH_MLP["Vehicle MLP<br/>units=16, layers=2<br/>activation=relu6"]
        NAV_MLP["Navigation MLP<br/>units=16, layers=2<br/>activation=relu6"]
        
        ROAD_FEATURES["Road Features"]
        VEH_FEATURES["Vehicle Features"]
        NAV_FEATURES["Navigation Features"]
    end
    
    IMG_IN --> SHUFFLE_NET --> IMG_FEATURES
    ROAD_IN --> ROAD_MLP --> ROAD_FEATURES
    VEH_IN --> VEH_MLP --> VEH_FEATURES
    NAV_IN --> NAV_MLP --> NAV_FEATURES
```

**Sources:** [core/networks.py:40-43](), [core/carla_agent.py:63-68]()

## Shared Dynamics Network

The shared dynamics network combines all feature modalities and provides a unified representation that feeds into both policy and value networks. This design promotes feature sharing and computational efficiency.

### Temporal Aggregation with GRUs

Each feature modality uses a dedicated GRU to aggregate information across the time horizon:

```mermaid
graph TB
    subgraph "GRU Processing"
        IMG_STACK["tf.stack(image_features)<br/>axis=1"]
        ROAD_STACK["tf.stack(road_features)<br/>axis=1"]
        VEH_STACK["tf.stack(vehicle_features)<br/>axis=1"]
        NAV_STACK["tf.stack(navigation_features)<br/>axis=1"]
        
        IMG_GRU["GRU(256)<br/>unroll=True"]
        ROAD_GRU["GRU(32)<br/>unroll=True"]
        VEH_GRU["GRU(32)<br/>unroll=True"]
        NAV_GRU["GRU(32)<br/>unroll=True"]
        
        IMG_OUT["Image Aggregated<br/>(256,)"]
        ROAD_OUT["Road Aggregated<br/>(32,)"]
        VEH_OUT["Vehicle Aggregated<br/>(32,)"]
        NAV_OUT["Navigation Aggregated<br/>(32,)"]
    end
    
    subgraph "Feature Fusion"
        CONCAT["concatenate<br/>Total: 256+32+32+32=352"]
        BATCH_NORM["BatchNormalization"]
        LINEAR_COMBO["Dense(512)<br/>activation=linear<br/>name='dynamics-linear'"]
        DYNAMICS_OUT["Dynamics Representation<br/>(512,)"]
    end
    
    IMG_STACK --> IMG_GRU --> IMG_OUT
    ROAD_STACK --> ROAD_GRU --> ROAD_OUT
    VEH_STACK --> VEH_GRU --> VEH_OUT
    NAV_STACK --> NAV_GRU --> NAV_OUT
    
    IMG_OUT --> CONCAT
    ROAD_OUT --> CONCAT
    VEH_OUT --> CONCAT
    NAV_OUT --> CONCAT
    
    CONCAT --> BATCH_NORM --> LINEAR_COMBO --> DYNAMICS_OUT
```

**Sources:** [core/networks.py:47-55](), [core/networks.py:24-30]()

### Dynamics Model Structure

The dynamics model is implemented as a Keras Model that takes the full multi-modal input and produces the shared 512-dimensional representation:

```python
# Input structure from dynamics_model method
self.inputs = self._get_input_layers()
self.inputs['action'] = Input(shape=(self.agent.num_actions,), name='action')
dynamics_out = dynamics_layers(self.inputs, time_horizon=self.agent.env.time_horizon, **kwargs)
```

**Sources:** [core/networks.py:227-235]()

## Policy Network

The policy network implements continuous action control using Beta distributions, which naturally bound actions to the [0,1] range suitable for vehicle control.

### Policy Network Architecture

```mermaid
graph TB
    subgraph "Policy Input"
        DYN_IN["dynamics<br/>(512,)"]
        ACTION_IN["action<br/>(2,) - Previous Action"]
    end
    
    subgraph "Control Branch"
        BATCH_NORM1["BatchNormalization"]
        DENSE1["Dense(320)<br/>activation=swish6"]
        BATCH_NORM2["BatchNormalization"] 
        DENSE2["Dense(320)<br/>activation=swish6"]
        CONTROL_OUT["Control Features<br/>(320,)"]
    end
    
    subgraph "Distribution Parameters"
        ALPHA["Dense(2)<br/>activation=softplus(1.01)<br/>name='alpha'"]
        BETA["Dense(2)<br/>activation=softplus(1.01)<br/>name='beta'"]
        BETA_DIST["Beta Distribution<br/>tfp.distributions.Beta"]
    end
    
    subgraph "Auxiliary Outputs"
        SPEED_PI["Dense(1)<br/>activation=2*sigmoid<br/>name='pi-speed'"]
        SIM_PI["Dense(1)<br/>activation=tanh<br/>name='pi-similarity'"]
    end
    
    DYN_IN --> BATCH_NORM1
    BATCH_NORM1 --> DENSE1 --> BATCH_NORM2 --> DENSE2 --> CONTROL_OUT
    
    CONTROL_OUT --> ALPHA
    CONTROL_OUT --> BETA
    CONTROL_OUT --> SPEED_PI
    CONTROL_OUT --> SIM_PI
    
    ALPHA --> BETA_DIST
    BETA --> BETA_DIST
```

**Sources:** [core/networks.py:59-66](), [core/networks.py:115-126](), [core/networks.py:129-137]()

### Beta Distribution Implementation

The policy uses Beta distributions for bounded continuous control, with careful parameter initialization to ensure proper distribution shape:

```python
# Alpha and beta parameters are constrained to be > 1.0 for unimodal distributions
alpha = Dense(units=num_actions, activation=utils.softplus(1.0 + 1e-2), name='alpha')(layer)
beta = Dense(units=num_actions, activation=utils.softplus(1.0 + 1e-2), name='beta')(layer)
```

Actions are clipped to prevent numerical instability: `tf.clip_by_value(actions, EPSILON, 1.0 - EPSILON)`

**Sources:** [core/networks.py:133-134](), [core/networks.py:140-144]()

## Value Network

The value network uses a novel base-exponent decomposition to handle the wide range of return values encountered in autonomous driving scenarios.

### Value Network Structure

```mermaid
graph TB
    subgraph "Value Input"
        DYN_IN_V["dynamics<br/>(512,)"]
        ACTION_IN_V["action<br/>(2,) - Previous Action"]
    end
    
    subgraph "Value Control Branch"
        BATCH_NORM1_V["BatchNormalization"]
        DENSE1_V["Dense(320)<br/>activation=swish6"]
        BATCH_NORM2_V["BatchNormalization"]
        DENSE2_V["Dense(320)<br/>activation=swish6"]
        CONTROL_OUT_V["Control Features<br/>(320,)"]
    end
    
    subgraph "Value Head"
        BASE["Dense(1)<br/>activation=tanh<br/>name='v-base-0'"]
        EXP["Dense(1)<br/>activation=6*sigmoid<br/>name='v-exp-0'"]
        VALUE_CONCAT["concatenate<br/>axis=1"]
        VALUE_OUT["Value Output<br/>(2,) - [base, exponent]"]
    end
    
    subgraph "Auxiliary Outputs"
        SPEED_V["Dense(1)<br/>activation=2*sigmoid<br/>name='v-speed-0'"]
        SIM_V["Dense(1)<br/>activation=tanh<br/>name='v-similarity-0'"]
    end
    
    DYN_IN_V --> BATCH_NORM1_V
    BATCH_NORM1_V --> DENSE1_V --> BATCH_NORM2_V --> DENSE2_V --> CONTROL_OUT_V
    
    CONTROL_OUT_V --> BASE
    CONTROL_OUT_V --> EXP
    CONTROL_OUT_V --> SPEED_V
    CONTROL_OUT_V --> SIM_V
    
    BASE --> VALUE_CONCAT
    EXP --> VALUE_CONCAT
    VALUE_CONCAT --> VALUE_OUT
```

**Sources:** [core/networks.py:255-265](), [core/networks.py:267-275]()

### Base-Exponent Value Decomposition

The value function uses a base-exponent representation where:
- **Base**: `tanh` activation providing values in [-1, 1]
- **Exponent**: `6 * sigmoid` activation providing scaling factor in [0, 6]

This allows representing both positive and negative values across a wide dynamic range. The final value is computed as `base * 10^exponent` during loss calculation.

**Sources:** [core/networks.py:170-171](), [core/carla_agent.py:475-477]()

## Auxiliary Predictions

Both policy and value networks include auxiliary prediction heads for speed and similarity, which serve as additional learning signals and regularization.

### Auxiliary Loss Integration

| Output | Activation | Range | Purpose |
|--------|------------|-------|---------|
| Speed | `2 * sigmoid` | [0, 2] | Vehicle speed prediction (m/s) |
| Similarity | `tanh` | [-1, 1] | Lane-following similarity metric |

These auxiliary predictions are integrated into the loss functions:

```python
# Policy loss includes auxiliary terms
speed_loss = 0.5 * tf.reduce_mean(losses.MSE(y_true=true_speed, y_pred=speed))
similarity_loss = 0.5 * tf.reduce_mean(losses.MSE(y_true=true_similarity, y_pred=similarity))
total_loss = policy_loss - entropy_penalty + speed_loss + similarity_loss
```

**Sources:** [core/carla_agent.py:415-420](), [core/carla_agent.py:480-481](), [core/networks.py:120-124](), [core/networks.py:260-263]()

---

# Page: CARLA Environment Interface

# CARLA Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_env.py](core/carla_env.py)
- [rl/agents/ppo.py](rl/agents/ppo.py)
- [rl/environments/__init__.py](rl/environments/__init__.py)
- [rl/environments/carla/__init__.py](rl/environments/carla/__init__.py)
- [rl/networks/networks.py](rl/networks/networks.py)
- [weights/stage-s4/checkpoint](weights/stage-s4/checkpoint)
- [weights/stage-s4/config.json](weights/stage-s4/config.json)
- [weights/stage-s4/dynamics_model.index](weights/stage-s4/dynamics_model.index)
- [weights/stage-s4/policy_net.index](weights/stage-s4/policy_net.index)
- [weights/stage-s4/value_net.index](weights/stage-s4/value_net.index)

</details>



This document covers the CARLA environment interface implementation that bridges the reinforcement learning agent with the CARLA driving simulator. It details the observation spaces, action interfaces, reward calculation, sensor configuration, and environment lifecycle management. For information about the neural network processing of these observations, see [Neural Network Architecture](#2.1). For details about the PPO agent that interacts with this environment, see [PPO Agent Implementation](#2.3).

## Environment Architecture Overview

The `CARLAEnv` class serves as the primary interface between the RL agent and CARLA simulator, extending the `ThreeCameraCARLAEnvironment` base class to provide specialized functionality for autonomous driving tasks.

### CARLAEnv Class Structure

```mermaid
graph TB
    subgraph "Environment Hierarchy"
        CARLAEnv["CARLAEnv"]
        ThreeCameraCARLAEnvironment["ThreeCameraCARLAEnvironment"]
        CARLABaseEnvironment["CARLABaseEnvironment"]
        
        CARLAEnv --> ThreeCameraCARLAEnvironment
        ThreeCameraCARLAEnvironment --> CARLABaseEnvironment
    end
    
    subgraph "Key Methods"
        reset["reset()"]
        step["step(actions)"]
        reward_fn["reward()"]
        obs_space["observation_space"]
        action_control["actions_to_control()"]
        get_obs["get_observation()"]
    end
    
    subgraph "Configuration"
        random_weather["random_weathers"]
        random_towns["random_towns"]
        collision_penalty["collision_penalty"]
        time_horizon["time_horizon"]
    end
    
    CARLAEnv --> reset
    CARLAEnv --> step
    CARLAEnv --> reward_fn
    CARLAEnv --> obs_space
    CARLAEnv --> action_control
    CARLAEnv --> get_obs
    
    CARLAEnv --> random_weather
    CARLAEnv --> random_towns
    CARLAEnv --> collision_penalty
    CARLAEnv --> time_horizon
```

Sources: [core/carla_env.py:17-55]()

## Observation Space Design

The environment provides a multi-modal observation space consisting of four distinct components, each capturing different aspects of the driving environment.

### Multi-Modal Observation Components

| Component | Shape | Range | Description |
|-----------|-------|-------|-------------|
| `image` | (90, 120, 3) | [0.0, 1.0] | RGB camera images from multiple viewpoints |
| `road` | (9,) | [0.0, 1.0] | Road features including intersections, traffic lights, speed limits |
| `vehicle` | (4,) | [0.0, 1.0] | Vehicle state including speed, throttle, brake, route similarity |
| `navigation` | (N,) | [0.0, 25.0] | Distances to next N waypoints along route |

The observation space is defined as a `gym.spaces.Dict` containing these four components:

```mermaid
graph LR
    subgraph "Observation Processing Pipeline"
        sensors_data["sensors_data"] --> get_observation["_get_observation()"]
        
        get_observation --> image_proc["Image Processing<br/>Resize & Normalize"]
        get_observation --> vehicle_feat["_get_vehicle_features()"]
        get_observation --> road_feat["_get_road_features()"]
        get_observation --> nav_feat["_get_navigation_features()"]
        
        image_proc --> obs_dict["Multi-Modal Observation Dict"]
        vehicle_feat --> obs_dict
        road_feat --> obs_dict
        nav_feat --> obs_dict
        
        obs_dict --> past_obs["Time Horizon Buffer"]
        past_obs --> final_obs["Final Observation"]
    end
```

Sources: [core/carla_env.py:128-131](), [core/carla_env.py:301-321]()

### Road Features Specification

The road features vector contains 9 elements providing contextual information about the current road segment:

- **Intersection indicators** (3 features): `is_intersection`, `is_junction`, `is_at_traffic_light`
- **Speed limit** (1 feature): Normalized speed limit (0.0-1.0)
- **Traffic light state** (5 features): One-hot encoded traffic light state

Sources: [core/carla_env.py:335-351]()

### Vehicle Features Specification

The vehicle features vector contains 4 elements describing the current vehicle state:

- **Route similarity** (1 feature): Cosine similarity between vehicle heading and route direction
- **Speed** (1 feature): Normalized vehicle speed (0.0-1.0) 
- **Throttle** (1 feature): Current throttle input
- **Brake** (1 feature): Current brake input

Sources: [core/carla_env.py:353-364]()

### Navigation Features Specification

The navigation features provide distances from the current vehicle location to the next N waypoints along the planned route, where N is configurable via `num_waypoints_for_feature` parameter.

Sources: [core/carla_env.py:366-382]()

## Action Space and Control Interface

The environment uses a continuous 2D action space for vehicle control, mapping RL agent outputs to CARLA vehicle control commands.

### Action Space Definition

```python
ACTION = {
    'space': spaces.Box(low=-1.0, high=1.0, shape=(2,)),
    'default': np.zeros(shape=2, dtype=np.float32)
}
```

The action vector contains:
- **Action[0]**: Combined throttle/brake control (-1.0 to 1.0)
- **Action[1]**: Steering control (-1.0 to 1.0)

### Action-to-Control Conversion

```mermaid
graph TD
    action_input["Action Input<br/>[-1.0, 1.0] x 2"] --> throttle_brake["Throttle/Brake Processing"]
    action_input --> steering["Steering Processing"]
    
    throttle_brake --> throttle_check{{"actions[0] > 0?"}}
    throttle_check -->|Yes| set_throttle["control.throttle = actions[0]<br/>control.brake = 0.0"]
    throttle_check -->|No| set_brake["control.throttle = 0.0<br/>control.brake = -actions[0]"]
    
    steering --> set_steering["control.steer = actions[1]"]
    
    set_throttle --> speed_control{"interpret_throttle_as_desired_speed?"}
    set_brake --> speed_control
    speed_control -->|Yes| pid_control["PID-like Speed Control"]
    speed_control -->|No| direct_control["Direct Control"]
    
    pid_control --> range_clipping["Range Clipping"]
    direct_control --> range_clipping
    set_steering --> range_clipping
    
    range_clipping --> carla_control["CARLA VehicleControl"]
```

The `actions_to_control()` method supports two control modes:

1. **Direct control mode**: Actions directly map to throttle/brake values
2. **Desired speed mode**: Actions specify target speed, with PID-like control to achieve it

Sources: [core/carla_env.py:141-180]()

## Reward Function Implementation

The reward function balances multiple objectives including speed, route following, and collision avoidance.

### Reward Calculation Formula

The base reward combines speed and route similarity:

```
reward = speed × similarity
```

With distance-based scaling:
```
if reward ≠ 0:
    reward = reward / max(1.0, (distance_to_waypoint / 2.0)²)
```

### Collision Penalty System

The environment implements a graduated collision penalty system:

| Collision Type | Penalty Multiplier | Behavior |
|----------------|-------------------|----------|
| Pedestrian | 1.0 × `collision_penalty` | Immediate termination |
| Vehicle | 0.5 × `collision_penalty` | Immediate termination |
| Static object | 0.01 × `collision_penalty` | Immediate termination |

Sources: [core/carla_env.py:182-202](), [core/carla_env.py:254-269]()

## Sensor Configuration

The environment configures multiple sensors to provide comprehensive environmental perception for the RL agent.

### Sensor Suite Definition

```mermaid
graph TB
    vehicle["CARLA Vehicle"] --> collision_sensor["Collision Detector"]
    vehicle --> imu_sensor["IMU Sensor"]
    vehicle --> front_camera["Front RGB Camera<br/>on-top2 position"]
    vehicle --> left_camera["Left RGB Camera<br/>lateral-left position"]
    vehicle --> right_camera["Right RGB Camera<br/>lateral-right position"]
    
    collision_sensor --> on_collision["on_collision() callback"]
    imu_sensor --> vehicle_state["Vehicle State Data"]
    front_camera --> image_processing["Image Processing Pipeline"]
    left_camera --> image_processing
    right_camera --> image_processing
    
    on_collision --> collision_penalty["Collision Penalty Application"]
    vehicle_state --> vehicle_features["Vehicle Features Extraction"]
    image_processing --> observation_dict["Multi-Modal Observation"]
```

The sensor configuration is defined in the `define_sensors()` method, which returns a dictionary of sensor specifications including RGB cameras, collision detector, and IMU.

Sources: [core/carla_env.py:111-126]()

## Environment Lifecycle Management

The environment manages episode lifecycle, world state, and temporal observation processing through several key mechanisms.

### Episode Management Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CARLAEnv"
    participant World as "CARLA World"
    participant Sensors as "Sensor Suite"
    
    Agent->>Env: reset()
    Env->>Env: reset_world()
    alt Random Town Sampling
        Env->>World: set_town(random_town)
    end
    alt Random Weather Sampling  
        Env->>World: set_weather(random_weather)
    end
    Env->>World: spawn_vehicle()
    Env->>Sensors: initialize_sensors()
    Env->>Agent: initial_observation
    
    loop Episode Steps
        Agent->>Env: step(action)
        Env->>Env: actions_to_control(action)
        Env->>World: apply_control()
        World->>Sensors: sensor_data
        Sensors->>Env: on_sensors_data()
        Env->>Env: get_observation()
        Env->>Env: reward()
        Env->>Agent: obs, reward, done, info
    end
```

### Temporal Observation Processing

The environment maintains a temporal buffer of observations using the `time_horizon` and `past_obs_freq` parameters:

- **`time_horizon`**: Number of past observations to maintain
- **`past_obs_freq`**: Frequency (in steps) at which observations are added to the buffer

This enables the neural network to process temporal sequences of observations for better decision making.

Sources: [core/carla_env.py:204-212](), [core/carla_env.py:214-221](), [core/carla_env.py:290-299]()

### Environment Configuration Options

The `CARLAEnv` constructor accepts numerous configuration parameters for curriculum learning and randomization:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `random_weathers` | `List[carla.WeatherParameters]` | Weather condition randomization |
| `random_towns` | `List[str]` | Town randomization for generalization |
| `collision_penalty` | `float` | Collision penalty magnitude |
| `time_horizon` | `int` | Temporal observation buffer size |
| `num_waypoints_for_feature` | `int` | Navigation feature dimensionality |
| `throttle_as_desired_speed` | `bool` | Control mode selection |

Sources: [core/carla_env.py:26-41]()

---

# Page: PPO Agent Implementation

# PPO Agent Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_agent.py](core/carla_agent.py)
- [rl/agents/ppo.py](rl/agents/ppo.py)
- [rl/environments/__init__.py](rl/environments/__init__.py)
- [rl/environments/carla/__init__.py](rl/environments/carla/__init__.py)
- [rl/networks/networks.py](rl/networks/networks.py)

</details>



This document provides a detailed technical overview of the Proximal Policy Optimization (PPO) agent implementation used in the CARLA driving system. It covers the base PPO algorithm implementation, the CARLA-specific extensions, memory management, and the complete training loop.

For information about the neural network architectures used by the PPO agent, see [Neural Network Architecture](#2.1). For details about the CARLA environment interface, see [CARLA Environment Interface](#2.2).

## Agent Class Hierarchy

The PPO implementation follows a hierarchical structure where `CARLAgent` extends the base `PPOAgent` class with CARLA-specific functionality.

```mermaid
classDiagram
    class PPOAgent {
        +PPOMemory memory
        +PPONetwork network
        +float gamma
        +float lambda_
        +DynamicParameter clip_ratio
        +DynamicParameter entropy_strength
        +learn(episodes, timesteps)
        +update()
        +get_policy_gradients(batch)
        +get_value_gradients(batch)
    }
    
    class CARLAgent {
        +CARLANetwork network
        +float aug_intensity
        +float eta
        +float delta
        +float aux
        +boolean should_update_dynamics
        +record(name, timesteps, trials)
        +evaluate(name, timesteps, trials)
        +policy_objective(batch)
        +value_objective(batch)
        +augment()
    }
    
    class PPOMemory {
        +tf.Tensor states
        +tf.Tensor actions
        +tf.Tensor rewards
        +tf.Tensor values
        +tf.Tensor log_probabilities
        +tf.Tensor returns
        +tf.Tensor advantages
        +append(state, action, reward, value, log_prob)
        +end_trajectory(last_value)
        +compute_returns(discount)
        +compute_advantages(gamma, lambda_)
    }
    
    class CARLAMemory {
        +int time_horizon
    }
    
    PPOAgent --|> Agent
    CARLAgent --|> PPOAgent
    CARLAMemory --|> PPOMemory
    PPOAgent --> PPOMemory : uses
    CARLAgent --> CARLAMemory : uses
```

Sources: [core/carla_agent.py:59-97](), [rl/agents/ppo.py:22-113](), [rl/agents/ppo.py:629-656](), [core/carla_agent.py:586-597]()

## PPO Core Algorithm Implementation

The PPO algorithm implementation centers around the classic policy optimization objective with clipping and auxiliary components.

### Policy Objective Function

The policy objective combines the standard PPO clipped objective with auxiliary losses for speed and similarity prediction:

```mermaid
flowchart TD
    A["policy_objective(batch)"] --> B["Compute policy ratio"]
    B --> C["Apply PPO clipping"]
    C --> D["Calculate policy loss"]
    D --> E["Add entropy penalty"]
    E --> F["Add auxiliary losses"]
    F --> G["Return total loss"]
    
    B --> B1["exp(new_log_prob - old_log_prob)"]
    C --> C1["clip(ratio, 1-ε, 1+ε)"]
    D --> D1["-mean(min(ratio*adv, clipped*adv))"]
    E --> E1["entropy_strength * entropy"]
    F --> F1["speed_loss + similarity_loss"]
```

Sources: [core/carla_agent.py:394-428](), [rl/agents/ppo.py:309-358]()

The base PPO implementation in `PPOAgent.policy_objective()` handles the core clipping mechanism:

| Component | Formula | Purpose |
|-----------|---------|---------|
| Ratio | `exp(new_log_prob - old_log_prob)` | Probability ratio between current and old policy |
| Clipped Objective | `min(ratio * advantages, clipped_ratio * advantages)` | Prevents large policy updates |
| Entropy Penalty | `entropy_strength * mean(entropy)` | Encourages exploration |

The `CARLAgent` extends this with auxiliary prediction losses for speed and similarity estimation.

### Value Function Optimization

The value network uses a decomposed representation with base and exponent components:

```mermaid
graph TD
    A["value_objective(batch)"] --> B["Get value predictions"]
    B --> C["value = base * 10^exponent"]
    C --> D["Compute MSE losses"]
    D --> E["Normalize by exponent scale"]
    E --> F["Add auxiliary losses"]
    
    D --> D1["base_loss = MSE(returns[:, 0], values[:, 0])"]
    D --> D2["exp_loss = MSE(returns[:, 1], values[:, 1])"]
    E --> E1["0.25 * base_loss + exp_loss / exp_scale²"]
```

Sources: [core/carla_agent.py:469-486](), [rl/agents/ppo.py:298-307]()

## Experience Collection and Memory Management

### PPOMemory Structure

The `PPOMemory` class manages experience collection and preprocessing for PPO updates:

```mermaid
graph TB
    subgraph "PPOMemory Data Structures"
        A["states: Dict[str, tf.Tensor]"]
        B["actions: tf.Tensor (timesteps, num_actions)"]
        C["rewards: tf.Tensor (timesteps,)"]
        D["values: tf.Tensor (timesteps, 2)"]
        E["log_probabilities: tf.Tensor (timesteps, num_actions)"]
        F["returns: tf.Tensor (computed)"]
        G["advantages: tf.Tensor (computed)"]
    end
    
    subgraph "Processing Methods"
        H["append(state, action, reward, value, log_prob)"]
        I["end_trajectory(last_value)"]
        J["compute_returns(discount)"]
        K["compute_advantages(gamma, lambda_)"]
    end
    
    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    H --> I
    I --> J
    J --> K
    K --> F
    K --> G
```

Sources: [rl/agents/ppo.py:629-734](), [core/carla_agent.py:586-597]()

### Experience Collection Flow

The training loop collects experiences through the following sequence:

```mermaid
sequenceDiagram
    participant Agent as "CARLAgent"
    participant Memory as "CARLAMemory" 
    participant Env as "CARLAEnv"
    participant Network as "CARLANetwork"
    
    Agent->>Memory: "memory = get_memory()"
    loop Episode
        Agent->>Env: "state = env.reset()"
        loop Timestep
            Agent->>Network: "action, mean, std, log_prob, value = predict(state)"
            Agent->>Env: "next_state, reward, done = env.step(action)"
            Agent->>Memory: "memory.append(state, action, reward, value, log_prob)"
        end
        Agent->>Network: "last_value = predict_last_value(state, is_terminal)"
        Agent->>Memory: "memory.end_trajectory(last_value)"
        Agent->>Memory: "memory.compute_returns(gamma)"
        Agent->>Memory: "memory.compute_advantages(gamma, lambda_)"
    end
```

Sources: [rl/agents/ppo.py:483-587](), [core/carla_agent.py:129-146]()

## Training Update Cycle

### Gradient Computation and Application

The PPO update cycle involves separate policy and value network optimization with optional dynamics network updates:

```mermaid
flowchart TD
    A["update()"] --> B["Prepare data batches"]
    B --> C["Policy optimization loop"]
    B --> D["Value optimization loop"]
    
    C --> C1["for opt_step in range(policy_steps)"]
    C1 --> C2["for batch in policy_batches"]
    C2 --> C3["get_policy_gradients(batch)"]
    C3 --> C4["apply_policy_gradients(gradients)"]
    
    D --> D1["for opt_step in range(value_steps)"]
    D1 --> D2["for batch in value_batches"]
    D2 --> D3["get_value_gradients(batch)"]
    D3 --> D4["apply_value_gradients(gradients)"]
    
    C4 --> E["Update old policy"]
    D4 --> F["Log metrics"]
```

Sources: [rl/agents/ppo.py:190-226](), [core/carla_agent.py:129-146]()

### Dynamic Parameter Management

The system uses `DynamicParameter` objects to manage hyperparameters that can change during training:

| Parameter | Type | Purpose |
|-----------|------|---------|
| `clip_ratio` | DynamicParameter | PPO clipping threshold |
| `entropy_strength` | DynamicParameter | Entropy regularization weight |
| `policy_lr` | DynamicParameter | Policy network learning rate |
| `value_lr` | DynamicParameter | Value network learning rate |
| `adv_scale` | DynamicParameter | Advantage scaling factor |

Sources: [rl/agents/ppo.py:42-62](), [rl/agents/ppo.py:100-103]()

## CARLA-Specific Extensions

### Data Augmentation Pipeline

The `CARLAgent` implements comprehensive data augmentation for training robustness:

```mermaid
graph TD
    A["augment()"] --> B["Color jitter (α probability)"]
    B --> C["Gaussian blur (0.25α probability)"]
    C --> D["Salt & pepper noise (0.2α probability)"]
    D --> E["Gaussian noise (0.33α probability)"]
    E --> F["Normalize"]
    F --> G["Cutout (0.15α probability)"]
    G --> H["Coarse dropout (0.15α probability)"]
    
    A1["α = aug_intensity"] --> A
```

Sources: [core/carla_agent.py:527-579]()

### Multi-Modal Batch Processing

The CARLA agent processes multi-modal observations including images, road features, vehicle state, and navigation data:

```mermaid
graph LR
    A["policy_batch_tensors()"] --> B["states"]
    A --> C["advantages"] 
    A --> D["actions"]
    A --> E["log_probabilities"]
    A --> F["speed"]
    A --> G["similarity"]
    
    F --> F1["env.info_buffer['speed'] / 100.0"]
    G --> G1["env.info_buffer['similarity']"]
```

Sources: [core/carla_agent.py:323-331](), [core/carla_agent.py:333-349]()

### Evaluation and Recording

The agent provides specialized methods for systematic evaluation and recording:

```mermaid
graph TD
    A["evaluate(name, timesteps, trials)"] --> B["Disable augmentation"]
    B --> C["Run evaluation episodes"]
    C --> D["Collect metrics"]
    D --> E["Save results to JSON"]
    
    D --> D1["collision_rate"]
    D --> D2["similarity"]
    D --> D3["waypoint_distance"]
    D --> D4["speed"]
    D --> D5["total_reward"]
    D --> D6["timesteps"]
```

Sources: [core/carla_agent.py:205-321]()

The `record()` method captures episode data for offline analysis and model evaluation.

Sources: [core/carla_agent.py:147-203]()

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/learning.py](core/learning.py)
- [main.py](main.py)

</details>



This document covers the curriculum learning-based training pipeline for the CARLA driving reinforcement learning agent. The training system implements a progressive five-stage curriculum that gradually increases environment complexity while adapting hyperparameters. For details about the neural network architecture used during training, see [Neural Network Architecture](#2.1). For information about the PPO implementation that drives the learning process, see [PPO Agent Implementation](#2.3).

## Training Pipeline Overview

The training system is orchestrated through a curriculum learning approach where the agent progresses through five distinct stages of increasing complexity. Each stage builds upon the previous one by loading pre-trained weights and introducing new environmental challenges.

### Training Pipeline Architecture

```mermaid
flowchart TD
    main_py["main.py"] --> stage1_call["stage_s1()"]
    main_py --> stage2_call["stage_s2()"]
    main_py --> stage3_call["stage_s3()"]
    main_py --> stage4_call["stage_s4()"]
    main_py --> stage5_call["stage_s5()"]
    
    stage1_call --> Stage1["Stage(agent_dict, env_dict)"]
    stage2_call --> Stage2["Stage(agent_dict, env_dict)"]
    stage3_call --> Stage3["Stage(agent_dict, env_dict)"]
    stage4_call --> Stage4["Stage(agent_dict, env_dict)"]
    stage5_call --> Stage5["Stage(agent_dict, env_dict)"]
    
    Stage1 --> run2_1["stage1.run2(epochs=100)"]
    Stage2 --> run2_2["stage2.run2(epochs=100)"]
    Stage3 --> run2_3["stage3.run2(epochs=100)"]
    Stage4 --> run2_4["stage4.run2(epochs=100)"]
    Stage5 --> run2_5["stage5.run2(epochs=100)"]
    
    run2_1 --> rl1["reinforcement_learning()"]
    run2_2 --> rl2["reinforcement_learning()"]
    run2_3 --> rl3["reinforcement_learning()"]
    run2_4 --> rl4["reinforcement_learning()"]
    run2_5 --> rl5["reinforcement_learning()"]
    
    rl1 --> agent_learn1["agent.learn()"]
    rl2 --> agent_learn2["agent.learn()"]
    rl3 --> agent_learn3["agent.learn()"]
    rl4 --> agent_learn4["agent.learn()"]
    rl5 --> agent_learn5["agent.learn()"]
    
    agent_learn1 --> save1["save weights to stage-s1/"]
    agent_learn2 --> save2["save weights to stage-s2/"]
    agent_learn3 --> save3["save weights to stage-s3/"]
    agent_learn4 --> save4["save weights to stage-s4/"]
    agent_learn5 --> save5["save weights to stage-s5/"]
    
    save1 --> load2["load=True in stage_s2()"]
    save2 --> load3["load=True in stage_s3()"]
    save3 --> load4["load=True in stage_s4()"]
    save4 --> load5["load=True in stage_s5()"]
```

Sources: [main.py:47-91](), [core/learning.py:144-161](), [core/learning.py:183-184]()

## Curriculum Learning Stages

The curriculum learning system implements five progressive stages, each with specific environmental configurations and hyperparameter schedules. The complexity increases both in terms of traffic density and learning difficulty.

### Stage Progression and Complexity

```mermaid
graph LR
    subgraph "Stage S1"
        S1_env["Fixed origins (n=10)<br/>No dynamic objects<br/>Town03 only"]
        S1_params["policy_lr: 3e-4<br/>clip_ratio: 0.2<br/>load: False"]
    end
    
    subgraph "Stage S2"
        S2_env["Random origins (n=50)<br/>50 pedestrians<br/>Town03 only"]
        S2_params["policy_lr: 3e-5<br/>clip_ratio: 0.15<br/>load: True"]
    end
    
    subgraph "Stage S3"
        S3_env["Random origins<br/>50 vehicles + 50 pedestrians<br/>Light weather variation"]
        S3_params["policy_lr: 3e-5<br/>clip_ratio: 0.125<br/>load: True"]
    end
    
    subgraph "Stage S4"
        S4_env["Multiple towns<br/>50 vehicles + 50 pedestrians<br/>Data augmentation"]
        S4_params["policy_lr: 1e-5<br/>clip_ratio: 0.1<br/>aug_intensity: 1.0"]
    end
    
    subgraph "Stage S5"
        S5_env["Dense traffic<br/>100 vehicles + 200 pedestrians<br/>Full weather variation"]
        S5_params["policy_lr: 1e-5<br/>clip_ratio: 0.1<br/>aug_intensity: 0.8"]
    end
    
    S1_env --> S2_env
    S2_env --> S3_env
    S3_env --> S4_env
    S4_env --> S5_env
    
    S1_params --> S2_params
    S2_params --> S3_params
    S3_params --> S4_params
    S4_params --> S5_params
```

Sources: [core/learning.py:311-339](), [core/learning.py:342-369](), [core/learning.py:372-409](), [core/learning.py:412-450](), [core/learning.py:453-498]()

### Hyperparameter Evolution

The training system adapts key hyperparameters across stages to maintain learning stability as environmental complexity increases.

| Stage | Policy LR | Value LR | Dynamics LR | Clip Ratio | Entropy Reg | Aug Intensity | Load Weights |
|-------|-----------|----------|-------------|-------------|-------------|---------------|--------------|
| S1    | 3e-4      | 3e-4     | 3e-4        | 0.2         | 1.0         | 0.0           | False        |
| S2    | 3e-5      | 3e-5     | 3e-4        | 0.15        | 2.0         | 0.0           | True         |
| S3    | 3e-5      | 3e-5     | 3e-4        | 0.125       | 1.0         | 0.0           | True         |
| S4    | 1e-5      | 1e-5     | 3e-5        | 0.1         | 1.0         | 1.0           | True         |
| S5    | 1e-5      | 1e-5     | 1e-5        | 0.1         | 1.0         | 0.8           | True         |

Sources: [main.py:49-51](), [main.py:58-61](), [main.py:67-70](), [main.py:76-79](), [main.py:85-88]()

## Stage Configuration System

Each curriculum stage is configured through dedicated factory functions that create `Stage` objects with specific agent and environment configurations.

### Stage Factory Functions

The `core.learning` module provides five stage factory functions:

- `stage_s1()` - Creates baseline stage with fixed origins and no dynamic objects
- `stage_s2()` - Adds pedestrians and randomizes origins  
- `stage_s3()` - Introduces vehicles and weather variation
- `stage_s4()` - Enables multiple towns and data augmentation
- `stage_s5()` - Implements dense traffic scenarios

Each function calls `define_agent()` and `define_env()` helper functions to construct configuration dictionaries that are passed to the `Stage` constructor.

```python
# Example structure from stage_s1()
agent_dict = define_agent(
    class_=CARLAgent, 
    batch_size=batch_size, 
    name=stage_name,
    policy_lr=policy_lr,
    value_lr=value_lr,
    # ... additional parameters
)

env_dict = define_env(
    town=None, 
    debug=True,
    image_shape=(90, 120, 3),
    path=dict(origin=sample_origins(amount=10, seed=seed)),
    # ... additional parameters
)
```

Sources: [core/learning.py:311-339](), [core/learning.py:53-55](), [core/learning.py:58-61]()

### Stage Class Implementation

The `Stage` class manages the lifecycle of individual curriculum stages through these key methods:

- `__init__()` - Stores agent and environment configuration dictionaries
- `init()` - Instantiates the `CARLAEnv` and `CARLAgent` objects
- `run2()` - Executes the training loop with epoch management and weight copying
- `reinforcement_learning()` - Calls `agent.learn()` with configured parameters
- `cleanup()` - Properly closes environment and agent resources

Sources: [core/learning.py:68-190]()

## Training Execution Flow

The training execution follows a structured pattern managed by the `Stage.run2()` method, which handles epoch iteration, learning execution, and model persistence.

### Training Loop Architecture

```mermaid
sequenceDiagram
    participant main as "main.py"
    participant stage as "Stage"
    participant agent as "CARLAgent"
    participant env as "CARLAEnv"
    
    main->>stage: "stage1.run2(epochs=100)"
    stage->>stage: "init()"
    stage->>env: "CARLAEnv(**env_args)"
    stage->>agent: "CARLAgent(env, **agent_args)"
    
    loop "epochs (100)"
        stage->>stage: "reinforcement_learning()"
        stage->>agent: "agent.learn(**learn_args)"
        agent->>env: "collect episodes & timesteps"
        agent->>agent: "PPO updates"
        stage->>stage: "copy_folder(weights)"
    end
    
    stage->>stage: "cleanup()"
    main->>main: "exit()"
```

Sources: [core/learning.py:144-161](), [main.py:54-55]()

### Weight Transfer Between Stages

The curriculum learning system enables progressive skill building through weight transfer between stages. Each stage (except S1) loads weights from the previous stage using the `load=True` parameter in `define_agent()`.

The weight loading mechanism:
1. Sets `load=True` in agent configuration 
2. Uses `load_full=True` to load complete model state
3. Specifies `stage_name` to identify weight directory location
4. Copies weights using `utils.copy_folder()` for backup

Sources: [core/learning.py:350-358](), [core/learning.py:157-158]()

## Evaluation System

The training system includes a comprehensive evaluation framework that tests the trained agent across multiple environmental conditions.

### Evaluation Configuration

The evaluation system tests performance across:
- **Towns**: 8 different CARLA towns (Town01-Town07, Town10)
- **Traffic Levels**: No traffic, regular traffic, dense traffic  
- **Weather Modes**: Training weather conditions vs. test weather conditions
- **Steps**: Configurable episode length (default 512 timesteps)

```python
# Evaluation loop structure from main.py
for mode in ['train', 'test']:
    for town in towns:
        for traffic in ['no', 'regular', 'dense']:
            learning.evaluate(mode, town=town, steps=num_steps, 
                            seeds=[42], traffic=traffic)
```

Sources: [main.py:94-102]()

### Evaluation Implementation

The `evaluate()` function creates temporary `stage_s5` instances configured for evaluation rather than training:

- Uses single episode with specified timestep length
- Disables data augmentation (`aug_intensity=0.0`)
- Configures appropriate weather conditions based on train/test mode
- Calls `stage.evaluate()` with trial and seed specifications

Sources: [core/learning.py:505-530]()

---

# Page: Curriculum Learning Stages

# Curriculum Learning Stages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/learning.py](core/learning.py)
- [main.py](main.py)

</details>



This document describes the five progressive curriculum learning stages (S1-S5) used to train the CARLA driving RL agent, including their environmental configurations, hyperparameter evolution, and implementation details. For information about the overall training pipeline and execution, see [Training Pipeline and Execution](#3.2). For details about the underlying PPO agent implementation, see [PPO Agent Implementation](#2.3).

## Overview

The curriculum learning system progressively increases environmental complexity across five stages, allowing the agent to develop driving skills incrementally. Each stage builds upon the previous one by loading pre-trained weights and introducing new challenges such as dynamic traffic, weather variations, and multiple towns.

## Stage Progression and Complexity Evolution

The curriculum learning stages follow a carefully designed progression from simple to complex driving scenarios:

**Stage Progression Flow**
```mermaid
flowchart TD
    S1["stage_s1()"] --> S2["stage_s2()"]
    S2 --> S3["stage_s3()"]
    S3 --> S4["stage_s4()"]
    S4 --> S5["stage_s5()"]
    
    S1 --> S1_Config["Fixed Origins<br/>No Dynamic Objects<br/>Town03 Only"]
    S2 --> S2_Config["Random Origins<br/>50 Pedestrians<br/>No Vehicles"]
    S3 --> S3_Config["50 Vehicles + 50 Pedestrians<br/>Light Weather Variation<br/>Random Origins"]
    S4 --> S4_Config["Multiple Towns<br/>Regular Traffic<br/>Data Augmentation"]
    S5 --> S5_Config["Dense Traffic<br/>100 Vehicles + 200 Pedestrians<br/>Full Weather Variation"]
    
    subgraph "Weight Transfer"
        Transfer["load=True<br/>load_full=True"]
    end
    
    S1 -.-> Transfer
    Transfer -.-> S2
    Transfer -.-> S3
    Transfer -.-> S4
    Transfer -.-> S5
```

Sources: [main.py:47-91](), [core/learning.py:311-498]()

## Stage Implementation Architecture

Each stage is implemented through the `Stage` class and stage-specific factory functions:

**Stage Class and Factory Functions**
```mermaid
classDiagram
    class Stage {
        +agent_class: Type
        +env_class: Type
        +agent_args: dict
        +env_args: dict
        +learn_args: dict
        +name: str
        +init()
        +run2(epochs, copy_weights, epoch_offset)
        +reinforcement_learning()
        +cleanup()
    }
    
    class stage_s1 {
        +episodes: int
        +timesteps: int
        +batch_size: int
        +seed: int
        +stage_name: str
        +returns Stage
    }
    
    class stage_s2 {
        +episodes: int
        +timesteps: int
        +batch_size: int
        +seed: int
        +stage_name: str
        +returns Stage
    }
    
    class stage_s3 {
        +episodes: int
        +timesteps: int
        +batch_size: int
        +seed: int
        +stage_name: str
        +returns Stage
    }
    
    class stage_s4 {
        +episodes: int
        +timesteps: int
        +batch_size: int
        +towns: list
        +seed: int
        +stage_name: str
        +returns Stage
    }
    
    class stage_s5 {
        +episodes: int
        +timesteps: int
        +batch_size: int
        +town: str
        +weather: list
        +traffic: str
        +seed: int
        +stage_name: str
        +returns Stage
    }
    
    stage_s1 --> Stage : creates
    stage_s2 --> Stage : creates
    stage_s3 --> Stage : creates
    stage_s4 --> Stage : creates
    stage_s5 --> Stage : creates
```

Sources: [core/learning.py:68-190](), [core/learning.py:311-498]()

## Detailed Stage Configurations

### Stage 1 (S1): Foundation Learning

Stage 1 establishes basic driving skills in a controlled environment with minimal complexity.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Origins | 10 fixed spawns (seed-based) | Consistent starting positions |
| Dynamic Objects | None | Focus on basic controls |
| Town | Town03 only | Familiar environment |
| Reverse Gear | Disabled | Simplified action space |
| Learning Rate | `policy_lr=3e-4, value_lr=3e-4` | Higher learning rate for initial learning |
| Clip Ratio | `0.2` | Standard PPO clipping |

```python
# Example Stage 1 configuration from main.py
stage1 = learning.stage_s1(
    episodes=5, timesteps=512, batch_size=64,
    policy_lr=3e-4, value_lr=3e-4, clip_ratio=0.2,
    load=False  # No pre-trained weights
)
```

Sources: [main.py:48-54](), [core/learning.py:311-339]()

### Stage 2 (S2): Pedestrian Interaction

Stage 2 introduces dynamic pedestrians while maintaining basic traffic scenarios.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Origins | 50 random spawns | Increased spawn diversity |
| Pedestrians | 50 | Dynamic object interaction |
| Vehicles | 0 | Gradual complexity increase |
| Learning Rate | `policy_lr=3e-5, value_lr=3e-5` | Reduced for fine-tuning |
| Clip Ratio | `0.15` | Tighter clipping for stability |
| Weight Loading | `load=True, load_full=True` | Transfer from Stage 1 |

Sources: [main.py:57-63](), [core/learning.py:342-369]()

### Stage 3 (S3): Mixed Traffic and Weather

Stage 3 adds vehicle traffic and introduces weather variation.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Vehicles | 50 | Vehicle interaction learning |
| Pedestrians | 50 | Maintain pedestrian complexity |
| Weather | Light variations (7 types) | Environmental diversity |
| Learning Rate | `policy_lr=3e-5, value_lr=3e-5` | Stable learning rate |
| Clip Ratio | `0.125` | Further reduced clipping |

**Light Weather Conditions:**
- `ClearNoon`, `ClearSunset`, `CloudyNoon`
- `SoftRainNoon`, `SoftRainSunset`
- `WetNoon`, `WetSunset`

Sources: [main.py:66-73](), [core/learning.py:372-409](), [core/learning.py:390-398]()

### Stage 4 (S4): Multi-Town and Data Augmentation

Stage 4 introduces town diversity and data augmentation for generalization.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Towns | Multiple (configurable) | Spatial generalization |
| Traffic | Regular (50 vehicles + 50 pedestrians) | Consistent traffic density |
| Data Augmentation | `aug_intensity=1.0` | Visual robustness |
| Learning Rate | `policy_lr=1e-5, value_lr=1e-5` | Fine-tuning rate |
| Clip Ratio | `0.1` | Conservative updates |

Sources: [main.py:76-82](), [core/learning.py:412-450]()

### Stage 5 (S5): Dense Traffic and Full Complexity

Stage 5 represents the most challenging scenario with maximum environmental complexity.

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Vehicles | 100 | Dense traffic scenarios |
| Pedestrians | 200 | High pedestrian density |
| Data Augmentation | `aug_intensity=0.8` | Robust visual processing |
| Learning Rate | `policy_lr=1e-5, value_lr=1e-5, dynamics_lr=1e-5` | Minimal learning rate |
| Traffic Modes | `no`, `regular`, `dense` | Configurable density |

**Traffic Specifications:**
```python
traffic_spec = {
    'no': None,
    'regular': {'vehicles': 50, 'pedestrians': 50},
    'dense': {'vehicles': 100, 'pedestrians': 200}
}
```

Sources: [main.py:85-91](), [core/learning.py:453-498](), [core/learning.py:485-487]()

## Hyperparameter Evolution Across Stages

The curriculum learning system systematically adjusts hyperparameters to maintain training stability as environmental complexity increases:

**Hyperparameter Evolution Timeline**
```mermaid
gantt
    title Hyperparameter Changes Across Curriculum Stages
    dateFormat X
    axisFormat %s
    
    section Learning Rates
    policy_lr 3e-4    :s1, 0, 1
    policy_lr 3e-5    :s2, 1, 2
    policy_lr 3e-5    :s3, 2, 3
    policy_lr 1e-5    :s4, 3, 4
    policy_lr 1e-5    :s5, 4, 5
    
    section Clip Ratio
    clip_ratio 0.2    :c1, 0, 1
    clip_ratio 0.15   :c2, 1, 2
    clip_ratio 0.125  :c3, 2, 3
    clip_ratio 0.1    :c4, 3, 4
    clip_ratio 0.1    :c5, 4, 5
    
    section Data Augmentation
    aug_intensity 0.0 :a1, 0, 1
    aug_intensity 0.0 :a2, 1, 2
    aug_intensity 0.0 :a3, 2, 3
    aug_intensity 1.0 :a4, 3, 4
    aug_intensity 0.8 :a5, 4, 5
```

| Parameter | S1 | S2 | S3 | S4 | S5 | Trend |
|-----------|----|----|----|----|----|----|
| `policy_lr` | 3e-4 | 3e-5 | 3e-5 | 1e-5 | 1e-5 | Decreasing |
| `value_lr` | 3e-4 | 3e-5 | 3e-5 | 1e-5 | 1e-5 | Decreasing |
| `clip_ratio` | 0.2 | 0.15 | 0.125 | 0.1 | 0.1 | Decreasing |
| `entropy_regularization` | 1.0 | 2.0 | 1.0 | 1.0 | 1.0 | Variable |
| `aug_intensity` | 0.0 | 0.0 | 0.0 | 1.0 | 0.8 | Late introduction |

Sources: [main.py:48-91](), [core/learning.py:314-470]()

## Stage Execution and Weight Transfer

Each stage implements weight transfer from the previous stage through the `load` and `load_full` parameters:

**Weight Transfer Mechanism**
```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Stage as "Stage"
    participant Agent as "CARLAgent"
    participant Weights as "Model Weights"
    
    Main->>Stage: "stage_s2(load=True, load_full=True)"
    Stage->>Agent: "CARLAgent(load=True)"
    Agent->>Weights: "Load stage-s1 weights"
    Weights-->>Agent: "Policy, Value, Dynamics networks"
    Agent-->>Stage: "Initialized with S1 weights"
    Stage->>Stage: "run2(epochs=100)"
    
    loop "Training Epochs"
        Stage->>Agent: "reinforcement_learning()"
        Agent->>Agent: "PPO updates"
        Stage->>Weights: "Save updated weights"
    end
```

The `run2()` method executes training with optional weight copying after each epoch:

```python
def run2(self, epochs: int, copy_weights=True, epoch_offset=0):
    # Training loop with automatic weight backup
    for epoch in range(epochs):
        self.reinforcement_learning()
        if copy_weights:
            utils.copy_folder(src=self.agent.base_path, 
                            dst=f'{self.agent.base_path}-{epoch + epoch_offset}')
```

Sources: [core/learning.py:144-161](), [main.py:48-91]()

## Environment Complexity Progression

The environmental complexity increases systematically across stages:

**Environmental Complexity Matrix**
```mermaid
graph TB
    subgraph "Stage 1"
        S1_Origins["10 Fixed Origins<br/>(seed-based)"]
        S1_Traffic["No Dynamic Objects"]
        S1_Town["Town03 Only"]
        S1_Weather["Default Weather"]
    end
    
    subgraph "Stage 2"
        S2_Origins["50 Random Origins"]
        S2_Traffic["50 Pedestrians<br/>0 Vehicles"]
        S2_Town["Town03 Only"]
        S2_Weather["Default Weather"]
    end
    
    subgraph "Stage 3"
        S3_Origins["Random Origins"]
        S3_Traffic["50 Pedestrians<br/>50 Vehicles"]
        S3_Town["Town03 Only"]
        S3_Weather["7 Light Weather Types"]
    end
    
    subgraph "Stage 4"
        S4_Origins["Random Origins"]
        S4_Traffic["50 Pedestrians<br/>50 Vehicles"]
        S4_Town["Multiple Towns<br/>(configurable)"]
        S4_Weather["7 Light Weather Types"]
    end
    
    subgraph "Stage 5"
        S5_Origins["Random Origins"]
        S5_Traffic["200 Pedestrians<br/>100 Vehicles"]
        S5_Town["Configurable Town"]
        S5_Weather["14 Full Weather Types"]
    end
    
    S1_Origins --> S2_Origins
    S2_Traffic --> S3_Traffic
    S3_Town --> S4_Town
    S4_Traffic --> S5_Traffic
```

Sources: [core/learning.py:311-498](), [main.py:21-36]()

---

# Page: Training Pipeline and Execution

# Training Pipeline and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/learning.py](core/learning.py)
- [main.py](main.py)

</details>



This document covers the training orchestration system that manages curriculum learning execution through the five-stage progression. It details how `main.py` coordinates stage execution, the `Stage` class framework for managing training runs, model weight persistence between stages, and the evaluation pipeline.

For details about individual curriculum stages and their configurations, see [Curriculum Learning Stages](#3.1). For information about the underlying PPO agent implementation, see [PPO Agent Implementation](#2.3). For model weight storage and serialization details, see [Model Weights and Configuration](#4).

## Training Orchestration Overview

The training pipeline is orchestrated through `main.py`, which defines a sequential curriculum learning approach with five distinct stages. Each stage builds upon the previous one by loading weights and incrementally increasing environmental complexity.

```mermaid
flowchart TD
    START["main.py execution"] --> INIT["Environment setup<br/>CUDA, TensorFlow, Pygame"]
    
    INIT --> S1["stage_s1()<br/>Fixed origins, no traffic<br/>100 epochs"]
    S1 --> S1_RUN["stage1.run2(epochs=100)"]
    S1_RUN --> S1_EXIT["exit()"]
    
    S1_EXIT --> S2["stage_s2()<br/>Random origins, 50 pedestrians<br/>load=True from S1"]
    S2 --> S2_RUN["stage2.run2(epochs=100)"]
    S2_RUN --> S2_EXIT["exit()"]
    
    S2_EXIT --> S3["stage_s3()<br/>50 vehicles + 50 pedestrians<br/>light weather variation"]
    S3 --> S3_RUN["stage3.run2(epochs=100)"]
    S3_RUN --> S3_EXIT["exit()"]
    
    S3_EXIT --> S4["stage_s4()<br/>Multiple towns, data augmentation<br/>aug_intensity=1.0"]
    S4 --> S4_RUN["stage4.run2(epochs=100)"]
    S4_RUN --> S4_EXIT["exit()"]
    
    S4_EXIT --> S5["stage_s5()<br/>Dense traffic, full weather<br/>aug_intensity=0.8"]
    S5 --> S5_RUN["stage5.run2(epochs=100)"]
    S5_RUN --> S5_EXIT["exit()"]
    
    S5_EXIT --> EVAL["Evaluation Loop<br/>8 towns × 3 traffic × 2 weather modes"]
    
    subgraph "Hyperparameter Evolution"
        PARAM_PROG["policy_lr: 3e-4 → 1e-5<br/>clip_ratio: 0.2 → 0.1<br/>entropy_regularization: 1.0 → 1.0<br/>aug_intensity: 0.0 → 0.8"]
    end
    
    S1 -.-> PARAM_PROG
    S5 -.-> PARAM_PROG
```

**Training Execution Pattern**

Each stage follows a consistent execution pattern where the stage function creates a `Stage` object with specific configurations, then calls the `run2()` method for training execution. The `exit()` calls ensure sequential execution by terminating after each stage completes.

Sources: [main.py:47-91](), [main.py:94-102]()

## Stage Execution Framework

The `Stage` class in `core/learning.py` provides the execution framework for curriculum learning stages. It encapsulates agent creation, environment setup, and training coordination.

```mermaid
flowchart TB
    subgraph "Stage Class Structure"
        STAGE_INIT["Stage.__init__()<br/>agent: dict, environment: dict<br/>learning: dict"]
        STAGE_INIT --> AGENT_CONFIG["agent_class: CARLAgent<br/>agent_args: batch_size, lr, etc."]
        STAGE_INIT --> ENV_CONFIG["env_class: CARLAEnv<br/>env_args: town, spawn, weather"]
        STAGE_INIT --> LEARN_CONFIG["learn_args: episodes, timesteps"]
    end
    
    subgraph "Stage Execution Methods"
        INIT_METHOD["init()<br/>Create env and agent instances"]
        RUN2_METHOD["run2(epochs, copy_weights=True)<br/>Main training loop"]
        EVAL_METHOD["evaluate(**kwargs)<br/>Agent evaluation"]
        RECORD_METHOD["record(**kwargs)<br/>Recording episodes"]
        CLEANUP_METHOD["cleanup()<br/>Resource cleanup"]
    end
    
    subgraph "Training Loop Components"
        IMITATION["imitation_learning()<br/>Optional supervised learning"]
        RL_LEARNING["reinforcement_learning()<br/>PPO training"]
        WEIGHT_COPY["utils.copy_folder()<br/>Model weight backup"]
    end
    
    STAGE_INIT --> INIT_METHOD
    INIT_METHOD --> RUN2_METHOD
    RUN2_METHOD --> IMITATION
    RUN2_METHOD --> RL_LEARNING
    RUN2_METHOD --> WEIGHT_COPY
    RUN2_METHOD --> CLEANUP_METHOD
    
    AGENT_CONFIG -.-> INIT_METHOD
    ENV_CONFIG -.-> INIT_METHOD
    LEARN_CONFIG -.-> RL_LEARNING
```

**Stage Configuration Architecture**

The `Stage` class uses dictionary-based configuration to separate concerns between agent parameters, environment settings, and learning hyperparameters. This design enables flexible stage definition while maintaining consistency across the curriculum.

| Configuration Type | Key Components | Purpose |
|-------------------|----------------|---------|
| `agent` | `class_`, `batch_size`, `policy_lr`, `value_lr` | Agent instantiation and learning rates |
| `environment` | `class_`, `town`, `spawn`, `random_weathers` | Environment complexity and variation |
| `learning` | `episodes`, `timesteps`, `save_every` | Training episode configuration |

Sources: [core/learning.py:68-113](), [core/learning.py:144-161]()

## Training Execution Flow

The `run2()` method implements the core training loop with epoch-based progression and optional weight copying for model persistence.

```mermaid
sequenceDiagram
    participant Main as "main.py"
    participant Stage as "Stage"
    participant Agent as "CARLAgent"
    participant Env as "CARLAEnv"
    participant Utils as "utils.copy_folder"
    
    Main->>Stage: "stage_s1(episodes=5, timesteps=512, ...)"
    Stage-->>Main: "Stage object"
    
    Main->>Stage: "run2(epochs=100, epoch_offset=0)"
    Stage->>Stage: "init()"
    Stage->>Env: "Create CARLAEnv(**env_args)"
    Stage->>Agent: "Create CARLAgent(env, **agent_args)"
    
    loop "for epoch in range(epochs)"
        alt "self.should_imitate"
            Stage->>Agent: "imitation_learning()"
        end
        
        Stage->>Agent: "learn(**learn_args['agent'])"
        Agent-->>Stage: "Training complete"
        
        alt "copy_weights=True"
            Stage->>Utils: "copy_folder(src=agent.base_path, dst=...)"
        end
        
        Stage->>Stage: "Print epoch timing"
    end
    
    Stage->>Stage: "cleanup()"
    Stage-->>Main: "return self"
```

**Epoch Management and Weight Persistence**

The `run2()` method includes automatic weight copying after each epoch when `copy_weights=True`. This creates timestamped backups using the pattern `{base_path}-{epoch + epoch_offset}`, enabling recovery and analysis of training progression.

Sources: [core/learning.py:144-161](), [core/learning.py:183-184]()

## Model Weight Management

The training pipeline implements automatic model persistence through the weight copying mechanism integrated into the `Stage.run2()` method.

```mermaid
flowchart LR
    subgraph "Weight Copy Process"
        EPOCH_END["Epoch completion"]
        COPY_CHECK{"copy_weights=True?"}
        COPY_EXEC["utils.copy_folder()"]
        SRC_PATH["src: agent.base_path<br/>(e.g., 'stage-s1')"]
        DST_PATH["dst: base_path-{epoch}<br/>(e.g., 'stage-s1-42')"]
    end
    
    subgraph "Stage Transitions"
        S1_WEIGHTS["stage-s1/<br/>Initial weights"]
        S2_LOAD["stage_s2(load=True)<br/>Load from stage-s1"]
        S3_LOAD["stage_s3(load=True)<br/>Load from stage-s2"]
        S4_LOAD["stage_s4(load=True)<br/>Load from stage-s3"]
        S5_LOAD["stage_s5(load=True)<br/>Load from stage-s4"]
    end
    
    EPOCH_END --> COPY_CHECK
    COPY_CHECK -->|"Yes"| COPY_EXEC
    COPY_EXEC --> SRC_PATH
    COPY_EXEC --> DST_PATH
    
    S1_WEIGHTS --> S2_LOAD
    S2_LOAD --> S3_LOAD
    S3_LOAD --> S4_LOAD
    S4_LOAD --> S5_LOAD
```

**Progressive Weight Loading**

Each stage after S1 uses `load=True` and `load_full=True` parameters to inherit weights from the previous stage. The `CARLAgent` automatically loads weights from the stage directory, enabling curriculum learning progression where each stage builds upon previous learning.

| Stage | Load Settings | Source Weights |
|-------|---------------|----------------|
| S1 | `load=False` | Random initialization |
| S2 | `load=True, load_full=True` | stage-s1 weights |
| S3 | `load=True, load_full=True` | stage-s2 weights |
| S4 | `load=True, load_full=True` | stage-s3 weights |
| S5 | `load=True, load_full=True` | stage-s4 weights |

Sources: [main.py:49-91](), [core/learning.py:157-158]()

## Evaluation Pipeline

The evaluation system tests trained models across comprehensive scenario combinations using the `evaluate()` function and stage-based evaluation methods.

```mermaid
flowchart TD
    subgraph "Evaluation Configuration"
        EVAL_PARAMS["evaluate(mode, town, seeds, traffic, steps=512, trials=50)"]
        MODE_SPLIT{"mode == 'train'?"}
        TRAIN_WEATHER["weather = None<br/>(use default light weather)"]
        TEST_WEATHER["weather = test_weather<br/>(7 challenging conditions)"]
    end
    
    subgraph "Evaluation Matrix"
        TOWNS["towns = ['Town01', 'Town02', ..., 'Town10']<br/>8 towns total"]
        TRAFFIC["traffic ∈ ['no', 'regular', 'dense']"]
        MODES["mode ∈ ['train', 'test']"]
        MATRIX["8 towns × 3 traffic × 2 modes<br/>= 48 evaluation scenarios"]
    end
    
    subgraph "Stage Creation"
        MAKE_STAGE["make_stage(weather)<br/>Returns stage_s5 configured for evaluation"]
        STAGE_EVAL["stage.evaluate(name, timesteps, trials, seeds)"]
    end
    
    EVAL_PARAMS --> MODE_SPLIT
    MODE_SPLIT -->|"Yes"| TRAIN_WEATHER
    MODE_SPLIT -->|"No"| TEST_WEATHER
    
    TOWNS --> MATRIX
    TRAFFIC --> MATRIX
    MODES --> MATRIX
    
    TRAIN_WEATHER --> MAKE_STAGE
    TEST_WEATHER --> MAKE_STAGE
    MAKE_STAGE --> STAGE_EVAL
```

**Evaluation Weather Conditions**

The evaluation pipeline distinguishes between training and testing weather conditions. Training mode uses the standard light weather set, while test mode employs challenging conditions including hard rain, cloudy conditions, and wet surfaces.

**Test Weather Conditions:**
- `CloudySunset`, `HardRainNoon`, `HardRainSunset`
- `MidRainSunset`, `MidRainyNoon`
- `WetCloudyNoon`, `WetCloudySunset`

Sources: [main.py:94-102](), [core/learning.py:505-530]()

## Configuration Parameter Evolution

The curriculum learning progression involves systematic evolution of hyperparameters across stages to maintain training stability while increasing environmental complexity.

| Parameter | S1 | S2 | S3 | S4 | S5 | Purpose |
|-----------|----|----|----|----|----|---------| 
| `policy_lr` | 3e-4 | 3e-5 | 3e-5 | 1e-5 | 1e-5 | Decreasing learning rate for stability |
| `clip_ratio` | 0.2 | 0.15 | 0.125 | 0.1 | 0.1 | Tightening PPO clipping for fine-tuning |
| `entropy_regularization` | 1.0 | 2.0 | 1.0 | 1.0 | 1.0 | Exploration vs exploitation balance |
| `aug_intensity` | 0.0 | 0.0 | 0.0 | 1.0 | 0.8 | Data augmentation for robustness |

**Hyperparameter Rationale**

The parameter evolution follows principled curriculum learning where initial stages use higher learning rates for rapid skill acquisition, then transition to lower rates for fine-tuning. Data augmentation is introduced only in later stages when the agent has developed basic driving capabilities.

Sources: [main.py:49-91](), [core/learning.py:311-498]()

---

# Page: Model Weights and Configuration

# Model Weights and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weights/stage-s2/config.json](weights/stage-s2/config.json)
- [weights/stage-s2/dynamics_model.index](weights/stage-s2/dynamics_model.index)
- [weights/stage-s2/policy_net.index](weights/stage-s2/policy_net.index)

</details>



This document covers the model persistence system in the CARLA driving RL agent, including how trained model weights are organized across curriculum stages and how configuration parameters are managed. This page focuses on the overall structure and organization of saved models and their associated configurations.

For detailed information about the specific neural network components (policy, value, and dynamics networks) within each stage, see [Stage-Specific Model Components](#4.1). For technical details about the serialization format and weight loading mechanisms, see [Model Weight Data and Serialization](#4.2).

## Model Persistence Architecture

The system employs a stage-based model persistence strategy that aligns with the curriculum learning approach. Each curriculum stage maintains its own set of model weights and configuration parameters, enabling progressive skill development and easy rollback to previous stages if needed.

```mermaid
graph TB
    subgraph "Curriculum Learning Pipeline"
        S1["Stage S1<br/>Fixed Origins"]
        S2["Stage S2<br/>Random Origins + Pedestrians"] 
        S3["Stage S3<br/>Vehicles + Weather"]
        S4["Stage S4<br/>Multiple Towns"]
        S5["Stage S5<br/>Dense Traffic"]
    end
    
    subgraph "Model Weight Directories"
        WS1["weights/stage-s1/"]
        WS2["weights/stage-s2/"]
        WS3["weights/stage-s3/"]
        WS4["weights/stage-s4/"]
        WS5["weights/stage-s5/"]
    end
    
    subgraph "Stage Model Components"
        POLICY["policy_net.*<br/>Policy Network Weights"]
        VALUE["value_net.*<br/>Value Network Weights"]
        DYNAMICS["dynamics_model.*<br/>Dynamics Model Weights"]
        CONFIG["config.json<br/>Hyperparameters"]
    end
    
    S1 --> WS1
    S2 --> WS2
    S3 --> WS3
    S4 --> WS4
    S5 --> WS5
    
    WS1 --> POLICY
    WS1 --> VALUE
    WS1 --> DYNAMICS
    WS1 --> CONFIG
    
    WS2 --> POLICY
    WS2 --> VALUE
    WS2 --> DYNAMICS
    WS2 --> CONFIG
    
    style S1 fill:#f9f9f9
    style WS1 fill:#e8f5e8
    style POLICY fill:#fff3e0
```

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index](), [weights/stage-s2/config.json]()

## Directory Structure and Organization

Each curriculum stage maintains a dedicated directory under the `weights/` folder, containing all model components required for that stage. This organization enables independent model management and facilitates transfer learning between stages.

| Directory | Purpose | Contents |
|-----------|---------|----------|
| `weights/stage-s1/` | Stage 1 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s2/` | Stage 2 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s3/` | Stage 3 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s4/` | Stage 4 model artifacts | Policy, value, dynamics networks + config |
| `weights/stage-s5/` | Stage 5 model artifacts | Policy, value, dynamics networks + config |

### Model File Components

Within each stage directory, the following files are maintained:

```mermaid
graph LR
    subgraph "Stage Directory (e.g., stage-s2/)"
        POLICY_DATA["policy_net.data-*<br/>Policy weights binary"]
        POLICY_INDEX["policy_net.index<br/>Weight index metadata"]
        VALUE_DATA["value_net.data-*<br/>Value weights binary"] 
        VALUE_INDEX["value_net.index<br/>Weight index metadata"]
        DYNAMICS_DATA["dynamics_model.data-*<br/>Dynamics weights binary"]
        DYNAMICS_INDEX["dynamics_model.index<br/>Weight index metadata"]
        CONFIG_JSON["config.json<br/>Hyperparameter settings"]
        CHECKPOINT["checkpoint<br/>TensorFlow checkpoint metadata"]
    end
    
    POLICY_INDEX --> POLICY_DATA
    VALUE_INDEX --> VALUE_DATA
    DYNAMICS_INDEX --> DYNAMICS_DATA
```

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index]()

## Configuration Management System

Each stage maintains its own `config.json` file containing stage-specific hyperparameters that evolve throughout the curriculum learning process. The configuration structure accommodates the adaptive hyperparameter scheduling used in the training pipeline.

```mermaid
graph TB
    subgraph "Configuration Structure"
        CONFIG_ROOT["config.json"]
        POLICY_LR["policy_lr: {}<br/>Policy learning rate"]
        VALUE_LR["value_lr: {}<br/>Value learning rate"]
        ADV_SCALE["adv_scale: {}<br/>Advantage scaling"]
        ENTROPY["entropy_strength: {}<br/>Entropy coefficient"]
        CLIP["clip_ratio: {}<br/>PPO clip ratio"]
    end
    
    CONFIG_ROOT --> POLICY_LR
    CONFIG_ROOT --> VALUE_LR
    CONFIG_ROOT --> ADV_SCALE
    CONFIG_ROOT --> ENTROPY
    CONFIG_ROOT --> CLIP
    
    subgraph "Curriculum Evolution"
        STAGE1_CONFIG["Stage S1 Config<br/>policy_lr: 3e-4<br/>clip_ratio: 0.2"]
        STAGE5_CONFIG["Stage S5 Config<br/>policy_lr: 1e-5<br/>clip_ratio: 0.1"]
        ARROW["Progressive<br/>Adaptation"]
    end
    
    STAGE1_CONFIG --> ARROW
    ARROW --> STAGE5_CONFIG
```

Sources: [weights/stage-s2/config.json]()

The configuration files use a nested dictionary structure where each hyperparameter can be either a scalar value or a more complex scheduling specification. This flexibility allows for both fixed values and adaptive scheduling throughout training.

## TensorFlow Checkpoint Format

The system uses TensorFlow's checkpoint format for model persistence, which provides robust serialization and efficient loading capabilities. Each neural network component (`CARLANetwork` policy, value, and dynamics heads) is saved as a separate checkpoint file.

### Checkpoint Index Structure

The `.index` files contain metadata about the saved variables and their locations within the corresponding `.data` files. For example, the policy network checkpoint includes:

- **Layer weights and biases**: All trainable parameters for the policy network
- **Batch normalization parameters**: Moving means, variances, beta, and gamma values  
- **Network state**: Any stateful components like GRU cell states
- **Optimizer state**: Adam optimizer moment estimates (when applicable)

The dynamics model checkpoint follows a similar pattern but includes additional components for the auxiliary prediction heads used in the multi-modal observation processing pipeline.

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index]()

## Integration with Training Pipeline

The model persistence system integrates seamlessly with the curriculum learning pipeline managed by the core training orchestrator. Models are automatically saved at stage transitions and can be loaded for continued training or evaluation.

```mermaid
sequenceDiagram
    participant Train as "Training Pipeline"
    participant Agent as "CARLAgent"
    participant Saver as "Model Saver"
    participant Storage as "weights/stage-sX/"
    
    Train->>Agent: "Complete Stage N"
    Agent->>Saver: "save_model(stage=N)"
    Saver->>Storage: "Save policy_net.*"
    Saver->>Storage: "Save value_net.*" 
    Saver->>Storage: "Save dynamics_model.*"
    Saver->>Storage: "Save config.json"
    
    Train->>Agent: "Initialize Stage N+1"
    Agent->>Saver: "load_model(stage=N)"
    Saver->>Storage: "Load previous weights"
    Storage-->>Agent: "Restored model state"
```

This architecture enables the progressive skill development approach where each stage builds upon the learned representations from previous stages, while maintaining the ability to restart from any checkpoint if needed.

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/dynamics_model.index](), [weights/stage-s2/config.json]()

---

# Page: Stage-Specific Model Components

# Stage-Specific Model Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weights/stage-s2/dynamics_model.index](weights/stage-s2/dynamics_model.index)
- [weights/stage-s2/policy_net.index](weights/stage-s2/policy_net.index)
- [weights/stage-s2/value_net.index](weights/stage-s2/value_net.index)

</details>



This document explains the neural network components that make up the CARLA RL agent across different curriculum learning stages. It covers the structure and evolution of policy networks, value networks, and dynamics models as they progress from Stage S1 through Stage S5. For information about the overall training pipeline and stage execution, see [Training Pipeline and Execution](#3.2). For details about model weight storage and serialization, see [Model Weight Data and Serialization](#4.2).

## Component Overview

The CARLA RL agent consists of three primary neural network components that are saved and loaded independently for each curriculum stage:

| Component | Purpose | Output |
|-----------|---------|---------|
| **Policy Network** | Action selection and exploration | Beta distribution parameters for continuous control |
| **Value Network** | State value estimation for PPO | Scalar value estimate (base × 10^exponent) |
| **Dynamics Model** | Environment prediction and auxiliary tasks | Speed and similarity predictions |

Each component is implemented as part of the `CARLANetwork` class and saved separately in stage-specific directories following the pattern `weights/stage-s{N}/`.

```mermaid
graph TB
    subgraph "Stage Directory Structure"
        S1["stage-s1/"]
        S2["stage-s2/"]
        S3["stage-s3/"]
        S4["stage-s4/"]
        S5["stage-s5/"]
    end
    
    subgraph "Model Components per Stage"
        POLICY["policy_net.index<br/>policy_net.data-*"]
        VALUE["value_net.index<br/>value_net.data-*"]
        DYNAMICS["dynamics_model.index<br/>dynamics_model.data-*"]
    end
    
    subgraph "CARLANetwork Class"
        NETWORK["CARLANetwork"]
        BUILD_POLICY["build_policy_network()"]
        BUILD_VALUE["build_value_network()"]
        BUILD_DYNAMICS["build_dynamics_model()"]
    end
    
    S1 --> POLICY
    S1 --> VALUE
    S1 --> DYNAMICS
    
    S2 --> POLICY
    S2 --> VALUE
    S2 --> DYNAMICS
    
    NETWORK --> BUILD_POLICY
    NETWORK --> BUILD_VALUE
    NETWORK --> BUILD_DYNAMICS
    
    BUILD_POLICY --> POLICY
    BUILD_VALUE --> VALUE
    BUILD_DYNAMICS --> DYNAMICS
```

**Diagram: Stage-Specific Model Component Organization**

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/value_net.index](), [weights/stage-s2/dynamics_model.index]()

## Progressive Model Architecture

### Stage Evolution Pattern

The neural network components maintain consistent architecture across stages but with evolved weights that reflect increasing task complexity:

```mermaid
flowchart LR
    subgraph "Stage S1"
        S1_P["policy_net<br/>Simple Environment"]
        S1_V["value_net<br/>Fixed Origins"]
        S1_D["dynamics_model<br/>No Dynamic Objects"]
    end
    
    subgraph "Stage S2"
        S2_P["policy_net<br/>Random Origins"]
        S2_V["value_net<br/>50 Pedestrians"]
        S2_D["dynamics_model<br/>Basic Dynamics"]
    end
    
    subgraph "Stage S3"
        S3_P["policy_net<br/>Mixed Traffic"]
        S3_V["value_net<br/>Weather Variation"]
        S3_D["dynamics_model<br/>Complex Scenes"]
    end
    
    subgraph "Stage S4"
        S4_P["policy_net<br/>Multiple Towns"]
        S4_V["value_net<br/>Data Augmentation"]
        S4_D["dynamics_model<br/>Augmented Features"]
    end
    
    subgraph "Stage S5"
        S5_P["policy_net<br/>Dense Traffic"]
        S5_V["value_net<br/>Full Complexity"]
        S5_D["dynamics_model<br/>Complete Environment"]
    end
    
    S1_P --> S2_P
    S1_V --> S2_V
    S1_D --> S2_D
    
    S2_P --> S3_P
    S2_V --> S3_V
    S2_D --> S3_D
    
    S3_P --> S4_P
    S3_V --> S4_V
    S3_D --> S4_D
    
    S4_P --> S5_P
    S4_V --> S5_V
    S4_D --> S5_D
```

**Diagram: Progressive Model Weight Evolution Across Stages**

Sources: [weights/stage-s2/]()

## Policy Network Architecture

The policy network is the most compact component, responsible for generating continuous action distributions for vehicle control.

### Layer Structure

From the TensorFlow checkpoint analysis, the policy network contains 8 primary layers (0-7):

| Layer Type | Parameters | Purpose |
|------------|------------|---------|
| **Batch Normalization** | `beta`, `gamma`, `moving_mean`, `variance` | Input normalization |
| **Dense Layers** | `bias`, `kernel` | Feature transformation |
| **Output Layer** | Action distribution parameters | Beta distribution for steering/throttle |

```mermaid
graph TB
    subgraph "Policy Network (policy_net)"
        INPUT["Shared Features<br/>(512-unit representation)"]
        
        subgraph "Core Layers"
            LAYER0["layer_with_weights-0<br/>BatchNorm + Dense"]
            LAYER1["layer_with_weights-1<br/>Dense"]
            LAYER2["layer_with_weights-2<br/>Dense"]
            LAYER3["layer_with_weights-3<br/>Dense"]
        end
        
        subgraph "Output Layers"
            LAYER4["layer_with_weights-4<br/>Steering Alpha"]
            LAYER5["layer_with_weights-5<br/>Steering Beta"]
            LAYER6["layer_with_weights-6<br/>Throttle Alpha"]
            LAYER7["layer_with_weights-7<br/>Throttle Beta"]
        end
        
        OUTPUT["Beta Distributions<br/>Continuous Actions"]
    end
    
    INPUT --> LAYER0
    LAYER0 --> LAYER1
    LAYER1 --> LAYER2
    LAYER2 --> LAYER3
    LAYER3 --> LAYER4
    LAYER3 --> LAYER5
    LAYER3 --> LAYER6
    LAYER3 --> LAYER7
    
    LAYER4 --> OUTPUT
    LAYER5 --> OUTPUT
    LAYER6 --> OUTPUT
    LAYER7 --> OUTPUT
```

**Diagram: Policy Network Internal Structure**

Sources: [weights/stage-s2/policy_net.index:1-14]()

## Value Network Architecture

The value network shares a similar structure to the policy network but outputs scalar state value estimates used in PPO advantage calculation.

### Value Decomposition

The value network uses a base-exponent decomposition for numerical stability:

```mermaid
graph TB
    subgraph "Value Network (value_net)"
        INPUT_V["Shared Features<br/>(512-unit representation)"]
        
        subgraph "Core Processing"
            V_LAYER0["layer_with_weights-0<br/>BatchNorm + Dense"]
            V_LAYER1["layer_with_weights-1<br/>Dense"]
            V_LAYER2["layer_with_weights-2<br/>Dense"]
            V_LAYER3["layer_with_weights-3<br/>Dense"]
        end
        
        subgraph "Value Output"
            V_LAYER4["layer_with_weights-4<br/>Value Base"]
            V_LAYER5["layer_with_weights-5<br/>Value Exponent"]
            V_LAYER6["layer_with_weights-6<br/>Auxiliary Output 1"]
            V_LAYER7["layer_with_weights-7<br/>Auxiliary Output 2"]
        end
        
        DECOMP["Value = Base × 10^Exponent"]
    end
    
    INPUT_V --> V_LAYER0
    V_LAYER0 --> V_LAYER1
    V_LAYER1 --> V_LAYER2
    V_LAYER2 --> V_LAYER3
    V_LAYER3 --> V_LAYER4
    V_LAYER3 --> V_LAYER5
    V_LAYER3 --> V_LAYER6
    V_LAYER3 --> V_LAYER7
    
    V_LAYER4 --> DECOMP
    V_LAYER5 --> DECOMP
```

**Diagram: Value Network Architecture with Base-Exponent Decomposition**

Sources: [weights/stage-s2/value_net.index:1-19]()

## Dynamics Model Architecture

The dynamics model is the most complex component, containing the complete multi-modal observation processing pipeline including the ShuffleNet-based vision system.

### Multi-Modal Processing Pipeline

```mermaid
graph TB
    subgraph "Dynamics Model (dynamics_model)"
        subgraph "Input Processing"
            IMG_INPUT["RGB Images<br/>90×120×3"]
            ROAD_INPUT["Road Features"]
            VEH_INPUT["Vehicle State"]
            NAV_INPUT["Navigation Data"]
        end
        
        subgraph "Feature Extraction (Layers 0-82)"
            SHUFFLE["ShuffleNet v2<br/>Depthwise Convolutions"]
            ROAD_MLP["Road Feature MLP"]
            VEH_MLP["Vehicle MLP"]
            NAV_MLP["Navigation MLP"]
        end
        
        subgraph "Temporal Processing (Layers 124-127)"
            IMG_GRU["layer_with_weights-124<br/>Image GRU Cell"]
            ROAD_GRU["layer_with_weights-125<br/>Road GRU Cell"]
            VEH_GRU["layer_with_weights-126<br/>Vehicle GRU Cell"]
            NAV_GRU["layer_with_weights-127<br/>Navigation GRU Cell"]
        end
        
        subgraph "Output Processing (Layers 128-130)"
            LAYER128["layer_with_weights-128<br/>Batch Normalization"]
            LAYER129["layer_with_weights-129<br/>Feature Fusion"]
            LAYER130["layer_with_weights-130<br/>Auxiliary Predictions"]
        end
        
        SHARED_REP["512-Unit Shared<br/>Representation"]
    end
    
    IMG_INPUT --> SHUFFLE
    ROAD_INPUT --> ROAD_MLP
    VEH_INPUT --> VEH_MLP
    NAV_INPUT --> NAV_MLP
    
    SHUFFLE --> IMG_GRU
    ROAD_MLP --> ROAD_GRU
    VEH_MLP --> VEH_GRU
    NAV_MLP --> NAV_GRU
    
    IMG_GRU --> LAYER128
    ROAD_GRU --> LAYER128
    VEH_GRU --> LAYER128
    NAV_GRU --> LAYER128
    
    LAYER128 --> LAYER129
    LAYER129 --> LAYER130
    LAYER129 --> SHARED_REP
```

**Diagram: Dynamics Model Multi-Modal Architecture**

Sources: [weights/stage-s2/dynamics_model.index:1-28]()

### Layer Distribution Analysis

The dynamics model contains over 130 layers distributed across different functional blocks:

| Layer Range | Function | Key Components |
|-------------|----------|----------------|
| **0-82** | ShuffleNet Feature Extraction | Depthwise convolutions, batch normalization |
| **83-110** | Additional Feature Processing | Dense layers, batch normalization |
| **111-123** | Auxiliary Processing | Road/vehicle/navigation MLPs |
| **124-127** | Temporal Aggregation | GRU cells for each modality |
| **128-130** | Output Generation | Batch norm, fusion, predictions |

## Weight Transfer Mechanism

The curriculum learning system loads weights from previous stages when initializing new stages, enabling progressive skill building:

```mermaid
sequenceDiagram
    participant Learning as "core.learning"
    participant Agent as "CARLAgent"
    participant Network as "CARLANetwork"
    participant TF as "TensorFlow"
    
    Learning->>Agent: "load_model(stage_path)"
    Agent->>Network: "load_weights(policy_path)"
    Network->>TF: "restore(policy_net.index)"
    TF-->>Network: "Policy weights loaded"
    
    Agent->>Network: "load_weights(value_path)"
    Network->>TF: "restore(value_net.index)"
    TF-->>Network: "Value weights loaded"
    
    Agent->>Network: "load_weights(dynamics_path)"
    Network->>TF: "restore(dynamics_model.index)"
    TF-->>Network: "Dynamics weights loaded"
    
    Network-->>Agent: "All components loaded"
    Agent-->>Learning: "Model ready for training"
```

**Diagram: Stage Weight Loading Sequence**

This mechanism ensures that each stage begins with the learned representations from previous stages, allowing the agent to build upon previously acquired skills rather than starting from scratch.

Sources: [weights/stage-s2/policy_net.index](), [weights/stage-s2/value_net.index](), [weights/stage-s2/dynamics_model.index]()

---

# Page: Model Weight Data and Serialization

# Model Weight Data and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [weights/stage-s2/dynamics_model.data-00001-of-00002](weights/stage-s2/dynamics_model.data-00001-of-00002)
- [weights/stage-s2/policy_net.data-00001-of-00002](weights/stage-s2/policy_net.data-00001-of-00002)
- [weights/stage-s2/value_net.data-00001-of-00002](weights/stage-s2/value_net.data-00001-of-00002)

</details>



This document covers the technical aspects of how neural network model weights are serialized, stored, and loaded across different curriculum learning stages in the CARLA driving RL agent system. It focuses on the file formats, organization structure, and data management processes for persisting trained model parameters.

For information about the specific neural network components and their roles across stages, see [Stage-Specific Model Components](#4.1). For details about the training pipeline that produces these weights, see [Training Pipeline and Execution](#3.2).

## Weight File Organization Structure

The model weights are organized in a hierarchical directory structure that reflects the curriculum learning progression. Each stage maintains separate serialized weights for different neural network components.

### Directory Structure

```mermaid
graph TD
    weights["weights/"]
    
    weights --> s1["stage-s1/"]
    weights --> s2["stage-s2/"]
    weights --> s3["stage-s3/"]
    weights --> s4["stage-s4/"]
    weights --> s5["stage-s5/"]
    
    s2 --> dm["dynamics_model.data-00001-of-00002"]
    s2 --> dmi["dynamics_model.index"]
    s2 --> pn["policy_network.data-00001-of-00002"]
    s2 --> pni["policy_network.index"]
    s2 --> vn["value_network.data-00001-of-00002"]
    s2 --> vni["value_network.index"]
    s2 --> meta["checkpoint_metadata.json"]
    
    s3 --> s3_files["Similar structure..."]
    s4 --> s4_files["Similar structure..."]
    s5 --> s5_files["Similar structure..."]
```

Each stage directory contains serialized weights for the three main neural network components:
- **dynamics_model**: Environment prediction network weights
- **policy_network**: Action selection network weights  
- **value_network**: State value estimation network weights

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

### File Naming Conventions

| Component | File Pattern | Purpose |
|-----------|-------------|---------|
| `dynamics_model.data-*` | Binary weight data | Serialized parameters for dynamics network |
| `dynamics_model.index` | Index metadata | TensorFlow checkpoint index |
| `policy_network.data-*` | Binary weight data | Serialized parameters for policy network |
| `policy_network.index` | Index metadata | TensorFlow checkpoint index |
| `value_network.data-*` | Binary weight data | Serialized parameters for value network |
| `value_network.index` | Index metadata | TensorFlow checkpoint index |
| `checkpoint_metadata.json` | JSON metadata | Stage configuration and training metrics |

## TensorFlow Checkpoint Serialization Format

The model weights are serialized using TensorFlow's native checkpoint format, which provides efficient binary encoding and cross-platform compatibility.

### Binary Data Structure

```mermaid
graph LR
    subgraph "TensorFlow Checkpoint Format"
        data["*.data-00001-of-00002"]
        index["*.index"]
        
        data --> binary["Binary Weight Tensors"]
        index --> metadata["Variable Names & Shapes"]
        
        binary --> float32["32-bit Float Values"]
        binary --> shapes["Tensor Dimensions"]
        
        metadata --> names["Parameter Names"]
        metadata --> offsets["Data Offsets"]
    end
    
    subgraph "Weight Organization"
        conv["Convolutional Layers"]
        linear["Linear Layers"] 
        gru["GRU Cell States"]
        bias["Bias Vectors"]
        
        float32 --> conv
        float32 --> linear
        float32 --> gru
        float32 --> bias
    end
```

The binary data files contain IEEE 754 single-precision floating point values representing:
- Convolutional kernel weights for the ShuffleNet image encoder
- Linear transformation matrices for MLP layers
- GRU cell parameters for temporal processing
- Bias vectors for all network layers

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

## Stage-Based Weight Management

The curriculum learning system requires careful management of weights as the agent progresses through increasing complexity stages.

### Weight Transfer Between Stages

```mermaid
flowchart TD
    subgraph "Stage Progression"
        S1["Stage S1<br/>Fixed Origins"]
        S2["Stage S2<br/>Random Origins"] 
        S3["Stage S3<br/>Traffic + Weather"]
        S4["Stage S4<br/>Multiple Towns"]
        S5["Stage S5<br/>Dense Traffic"]
    end
    
    subgraph "Weight Operations"
        save1["save_weights()"]
        load1["load_weights()"]
        save2["save_weights()"]
        load2["load_weights()"]
        save3["save_weights()"]
        load3["load_weights()"]
        save4["save_weights()"]
    end
    
    S1 --> save1
    save1 --> load1
    load1 --> S2
    S2 --> save2
    save2 --> load2
    load2 --> S3
    S3 --> save3
    save3 --> load3
    load3 --> S4
    S4 --> save4
    save4 --> S5
    
    save1 -.-> stage_s1["weights/stage-s1/"]
    save2 -.-> stage_s2["weights/stage-s2/"]
    save3 -.-> stage_s3["weights/stage-s3/"]
    save4 -.-> stage_s4["weights/stage-s4/"]
```

Each stage completion triggers:
1. **Weight Serialization**: Current model parameters saved to stage-specific directory
2. **Checkpoint Creation**: TensorFlow checkpoint files generated for all network components
3. **Metadata Storage**: Training metrics and hyperparameters stored in JSON format
4. **Progressive Loading**: Next stage initializes from previous stage weights

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

## Serialization Process Architecture

The weight serialization process integrates with the CARLAgent training loop to ensure consistent model persistence across curriculum stages.

### Component-Level Serialization

```mermaid
graph TB
    subgraph "CARLANetwork Components"
        policy["Policy Network<br/>(Beta Distribution)"]
        value["Value Network<br/>(State Evaluation)"]
        dynamics["Dynamics Network<br/>(Environment Model)"]
        shared["Shared Feature Layers<br/>(ShuffleNet + GRU)"]
    end
    
    subgraph "Serialization Process"
        extract["extract_weights()"]
        serialize["tf.train.Saver"]
        write["write_checkpoint()"]
    end
    
    subgraph "File System"
        pfile["policy_network.data"]
        vfile["value_network.data"] 
        dfile["dynamics_model.data"]
        meta["checkpoint_metadata.json"]
    end
    
    policy --> extract
    value --> extract
    dynamics --> extract
    shared --> extract
    
    extract --> serialize
    serialize --> write
    
    write --> pfile
    write --> vfile
    write --> dfile
    write --> meta
```

The serialization process extracts parameters from each network component and writes them to separate checkpoint files, enabling selective loading and component-specific analysis.

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

## Data Integrity and Versioning

### Checkpoint Validation

Each saved checkpoint includes integrity verification through:

| Validation Type | Implementation | Purpose |
|----------------|----------------|---------|
| **Checksum Verification** | TensorFlow built-in | Detect file corruption |
| **Shape Consistency** | Parameter tensor dimensions | Ensure architecture compatibility |
| **Version Tagging** | Stage metadata | Track curriculum progression |
| **Hyperparameter Snapshot** | JSON configuration | Reproduce training conditions |

### Multi-File Sharding

Large weight tensors are automatically sharded across multiple files (e.g., `*.data-00001-of-00002`) to:
- Prevent file system limitations on large files
- Enable parallel I/O operations during loading
- Reduce memory pressure during serialization
- Support distributed training scenarios

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

## Loading and Restoration Process

The weight loading process must handle the multi-modal neural network architecture and ensure proper parameter mapping across different training stages.

### Selective Component Loading

```mermaid
graph LR
    subgraph "Loading Process"
        detect["detect_stage()"]
        validate["validate_checkpoint()"]
        load["load_component_weights()"]
        restore["restore_network_state()"]
    end
    
    subgraph "Target Networks"
        policy_net["PolicyNetwork"]
        value_net["ValueNetwork"] 
        dynamics_net["DynamicsNetwork"]
        feature_net["FeatureExtractor"]
    end
    
    detect --> validate
    validate --> load
    load --> restore
    
    restore --> policy_net
    restore --> value_net
    restore --> dynamics_net
    restore --> feature_net
    
    load -.-> pweights["policy_network.data"]
    load -.-> vweights["value_network.data"]
    load -.-> dweights["dynamics_model.data"]
```

The loading process supports:
- **Partial Loading**: Load only specific network components
- **Stage Detection**: Automatically identify the latest completed stage
- **Architecture Validation**: Ensure weight compatibility with current network structure
- **Graceful Degradation**: Handle missing or corrupted weight files

**Sources:** [weights/stage-s2/dynamics_model.data-00001-of-00002:1-450]()

---

# Page: Development Setup and Dependencies

# Development Setup and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [requirements.txt](requirements.txt)

</details>



This page covers the development environment setup, dependency requirements, and project structure for the CARLA driving RL agent system. This includes Python package dependencies, system requirements, and the development workflow setup needed to train and evaluate the PPO-based autonomous driving agent.

For information about the neural network architecture and model components, see [Neural Network Architecture](#2.1). For details about training execution and curriculum stages, see [Training Pipeline and Execution](#3.2).

## System Requirements

The CARLA driving RL agent requires specific software versions and system capabilities to function correctly:

| Component | Requirement | Purpose |
|-----------|-------------|---------|
| Python | 3.6 - 3.8 | Compatible with TensorFlow 2.3.1 |
| CARLA Simulator | 0.9.9 | Autonomous driving simulation environment |
| GPU | CUDA-compatible | Neural network training acceleration |
| Memory | 8GB+ RAM | Experience buffer and model training |
| Storage | 5GB+ free space | Model weights and training logs |

The system is specifically designed to work with CARLA 0.9.9, as referenced throughout the codebase in the environment interface and training pipeline.

**Sources:** [requirements.txt:3](), [.gitignore:1-5]()

## Core Dependencies

The project dependencies are organized into several functional categories based on their role in the system:

### Machine Learning Framework
```
tensorflow==2.3.1
tensorflow-probability==0.11.1
numpy
scipy
```

These packages provide the foundation for the `CARLANetwork` implementation, policy optimization in `CARLAgent`, and mathematical operations throughout the system.

### Reinforcement Learning Environment
```
gym
```

Provides the base environment interface that `CARLAEnv` extends to create a standardized RL environment wrapper around the CARLA simulator.

### Computer Vision and Rendering
```
opencv-python
pygame
```

OpenCV handles image processing for the multi-modal observation space, while PyGame manages visualization and rendering during training and evaluation.

### Navigation and Analysis
```
networkx
matplotlib
```

NetworkX supports navigation algorithms and graph-based route planning, while Matplotlib enables training progress visualization and performance analysis.

**Sources:** [requirements.txt:1-9]()

## Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Stack"
        TF["tensorflow==2.3.1"]
        TFP["tensorflow-probability==0.11.1"]
        NUMPY["numpy"]
        SCIPY["scipy"]
    end
    
    subgraph "RL Environment"
        GYM["gym"]
        PYGAME["pygame"]
    end
    
    subgraph "Computer Vision"
        CV["opencv-python"]
    end
    
    subgraph "Navigation & Analysis"
        NX["networkx"]
        PLT["matplotlib"]
    end
    
    subgraph "Code Components"
        AGENT["CARLAgent"]
        NETWORK["CARLANetwork"]
        ENV["CARLAEnv"]
        MEMORY["CARLAMemory"]
    end
    
    TF --> NETWORK
    TFP --> NETWORK
    TF --> AGENT
    NUMPY --> MEMORY
    SCIPY --> NETWORK
    
    GYM --> ENV
    PYGAME --> ENV
    CV --> ENV
    
    NX --> ENV
    PLT --> AGENT
    
    NETWORK --> AGENT
    ENV --> AGENT
    MEMORY --> AGENT
```

This diagram shows how Python dependencies map directly to the core system components. The `CARLANetwork` relies heavily on TensorFlow for neural network operations, while `CARLAEnv` integrates multiple dependencies for environment simulation and observation processing.

**Sources:** [requirements.txt:1-9]()

## Development Environment Setup

### Virtual Environment Creation

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate     # Windows
```

### Dependency Installation

```bash
pip install -r requirements.txt
```

The requirements installation will set up all necessary packages with their pinned versions to ensure compatibility with the existing model weights and training configuration.

### CARLA Simulator Installation

The system requires CARLA 0.9.9 to be installed and running separately. The `CARLAEnv` class connects to the CARLA server during training and evaluation.

**Sources:** [requirements.txt:1-9](), [.gitignore:130-135]()

## Project Structure and Generated Directories

During development and training, the system creates several directories that are excluded from version control:

```mermaid
graph TB
    subgraph "Version Controlled"
        SRC["Source Code"]
        REQ["requirements.txt"]
        GIT[".gitignore"]
    end
    
    subgraph "Generated During Training"
        LOGS["logs/"]
        WEIGHTS["weights/"]
        WEIGHTS_IMIT["weights_imitation/"]
        TRACES["traces/"]
    end
    
    subgraph "Development Environment"
        VENV["venv/"]
        PYCACHE["__pycache__/"]
        BUILD["build/"]
    end
    
    SRC --> LOGS
    SRC --> WEIGHTS
    SRC --> WEIGHTS_IMIT
    SRC --> TRACES
    
    REQ --> VENV
```

| Directory | Purpose | Generated By |
|-----------|---------|--------------|
| `logs/` | Training logs and metrics | Training pipeline |
| `weights/` | Saved model weights for curriculum stages | `CARLAgent.save()` method |
| `weights_imitation/` | Imitation learning model weights | Imitation learning pipeline |
| `traces/` | Episode trajectory data | Environment logging |
| `venv/` | Python virtual environment | Developer setup |

**Sources:** [.gitignore:1-5](), [.gitignore:8-10](), [.gitignore:130-135]()

## Development Workflow Dependencies

```mermaid
flowchart LR
    subgraph "Setup Phase"
        INSTALL["pip install -r requirements.txt"]
        CARLA_START["Start CARLA 0.9.9 Server"]
    end
    
    subgraph "Training Dependencies"
        TF_GPU["TensorFlow GPU Detection"]
        GYM_ENV["Gym Environment Registration"]
        PYGAME_INIT["PyGame Display Initialization"]
    end
    
    subgraph "Runtime Components"
        MAIN["main.py"]
        LEARNING["core.learning"]
        AGENT_TRAIN["CARLAgent Training"]
    end
    
    INSTALL --> TF_GPU
    CARLA_START --> GYM_ENV
    INSTALL --> PYGAME_INIT
    
    TF_GPU --> MAIN
    GYM_ENV --> LEARNING
    PYGAME_INIT --> AGENT_TRAIN
    
    MAIN --> LEARNING
    LEARNING --> AGENT_TRAIN
```

The development workflow requires careful dependency initialization order. TensorFlow must detect GPU availability before neural network creation, CARLA server must be running before environment initialization, and PyGame display systems must be available for rendering during training.

**Sources:** [requirements.txt:3-6]()

## Version Compatibility

The system uses specific pinned versions for critical dependencies:

- **TensorFlow 2.3.1**: Required for compatibility with saved model weights across curriculum stages
- **TensorFlow Probability 0.11.1**: Provides Beta distribution implementations used in the policy network
- **Python 3.6-3.8**: Maximum version supported by TensorFlow 2.3.1

These version constraints ensure that pre-trained models in the `stage-s1` through `stage-s5` directories can be loaded correctly and that the training pipeline remains reproducible across different development environments.

**Sources:** [requirements.txt:3-4]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [core/carla_agent.py](core/carla_agent.py)
- [core/carla_env.py](core/carla_env.py)
- [core/networks.py](core/networks.py)
- [weights/stage-s4/checkpoint](weights/stage-s4/checkpoint)
- [weights/stage-s4/config.json](weights/stage-s4/config.json)
- [weights/stage-s4/dynamics_model.index](weights/stage-s4/dynamics_model.index)
- [weights/stage-s4/policy_net.index](weights/stage-s4/policy_net.index)
- [weights/stage-s4/value_net.index](weights/stage-s4/value_net.index)

</details>



This document provides a comprehensive reference for the key classes, methods, and interfaces in the CARLA driving RL agent system. It covers the main agent implementation, neural network architectures, environment interface, and memory management components.

For information about the overall system architecture, see [System Architecture](#2). For details about the training pipeline, see [Training System](#3). For model weights and configuration, see [Model Weights and Configuration](#4).

## Core Agent Classes

### CARLAgent

The main reinforcement learning agent implementing Proximal Policy Optimization (PPO) for autonomous driving in CARLA.

```mermaid
classDiagram
    class CARLAgent {
        +__init__(aug_intensity, clip_norm, name, load_full, eta, dynamics_lr, update_dynamics, delta, aux)
        +update() void
        +record(name, timesteps, trials, seed, sample_seed, close) void
        +evaluate(name, timesteps, trials, seeds, town, initial_seed, close) dict
        +policy_batch_tensors() tuple
        +value_batch_tensors() tuple
        +get_policy_gradients(batch) tuple
        +apply_policy_gradients(gradients) void
        +policy_objective(batch) tf.Tensor
        +get_value_gradients(batch) tuple
        +apply_value_gradients(gradients) void
        +value_objective(batch) tf.Tensor
        +load_weights() void
        +preprocess() callable
        +augment() callable
        +get_memory() CARLAMemory
    }
    
    class PPOAgent {
        <<inherited>>
    }
    
    class CARLANetwork {
        +policy: PolicyNetwork
        +value: Model
        +dynamics: Model
        +old_policy: PolicyNetwork
    }
    
    class CARLAMemory {
        +time_horizon: int
        +states: dict
        +actions: tf.Tensor
        +rewards: tf.Tensor
    }
    
    PPOAgent <|-- CARLAgent
    CARLAgent --> CARLANetwork
    CARLAgent --> CARLAMemory
```

**Constructor Parameters:**
- `aug_intensity` (float): Intensity of data augmentation (0.0-1.0)
- `clip_norm` (tuple): Gradient clipping norms for policy, value, and dynamics
- `name` (str): Agent name for saving/loading weights
- `load_full` (bool): Whether to load full network or just dynamics
- `eta` (float): Experimental acceleration encouragement scalar
- `dynamics_lr` (float|LearningRateSchedule): Learning rate for dynamics network
- `update_dynamics` (bool): Whether to update dynamics during RL updates
- `delta` (float): Experimental steering magnitude penalty
- `aux` (float): Auxiliary loss balancing factor

**Key Methods:**

#### update()
Performs one PPO update cycle including policy and value network updates.

#### record(name, timesteps, trials, seed, sample_seed, close)
Records agent behavior for evaluation purposes.
- **name** (str): Recording session name
- **timesteps** (int): Maximum timesteps per trial
- **trials** (int): Number of trials to record
- **seed** (int, optional): Random seed
- **sample_seed** (bool): Whether to sample new seed each trial
- **close** (bool): Whether to close environment after recording

#### evaluate(name, timesteps, trials, seeds, town, initial_seed, close)
Comprehensive evaluation of agent performance.
- **Returns**: dict with collision_rate, similarity, waypoint_distance, speed, total_reward, timesteps

Sources: [core/carla_agent.py:59-585]()

### CARLANetwork

Neural network architecture combining policy, value, and dynamics models with shared feature extraction.

```mermaid
graph TB
    subgraph "CARLANetwork Components"
        dynamics["dynamics: Model"]
        policy["policy: PolicyNetwork"] 
        value["value: Model"]
        old_policy["old_policy: PolicyNetwork"]
    end
    
    subgraph "Input Processing"
        inputs["Multi-modal Inputs"]
        state_image["state_image"]
        state_road["state_road"]
        state_vehicle["state_vehicle"]
        state_navigation["state_navigation"]
        action["action"]
    end
    
    subgraph "Shared Architecture"
        shufflenet["ShuffleNet v2"]
        feature_nets["Feature Networks"]
        gru_layers["GRU Layers"]
        linear_combination["Linear Combination (512 units)"]
    end
    
    inputs --> state_image
    inputs --> state_road
    inputs --> state_vehicle
    inputs --> state_navigation
    inputs --> action
    
    state_image --> shufflenet
    state_road --> feature_nets
    state_vehicle --> feature_nets
    state_navigation --> feature_nets
    
    shufflenet --> gru_layers
    feature_nets --> gru_layers
    gru_layers --> linear_combination
    
    linear_combination --> dynamics
    dynamics --> policy
    dynamics --> value
    dynamics --> old_policy
```

**Key Methods:**

#### predict(inputs)
Main prediction method that processes inputs through dynamics model then policy/value networks.
- **inputs** (dict): Multi-modal observation dictionary
- **Returns**: actions, mean, std, log_prob, value

#### dynamics_predict(inputs) / dynamics_predict_train(inputs)
Forward pass through dynamics model for inference/training.

#### value_predict(inputs)
Forward pass through value network.

#### load_weights(full=True)
Loads saved model weights.
- **full** (bool): Load all networks or just dynamics

#### save_weights()
Saves all network weights to configured paths.

Sources: [core/networks.py:147-311]()

### PolicyNetwork

Implements the policy network using Beta distributions for continuous action control.

**Key Methods:**

#### call(inputs, training=False)
Forward pass returning action distribution and auxiliary outputs.
- **Returns**: dict with actions, log_prob, entropy, mean, std, speed, similarity

#### get_distribution_layer(layer, num_actions)
Creates Beta distribution layer for bounded continuous actions.

Sources: [core/networks.py:89-145]()

## Environment Interface

### CARLAEnv

CARLA environment wrapper providing Gym-compatible interface with multi-modal observations.

```mermaid
graph LR
    subgraph "Observation Space"
        image["image: (90,120,3)"]
        road["road: (9,) - intersection, traffic_light, speed_limit"]
        vehicle["vehicle: (4,) - similarity, speed, throttle, brake"]  
        navigation["navigation: (N,) - waypoint distances"]
    end
    
    subgraph "Action Space"
        actions["actions: (2,) - throttle/brake, steer"]
    end
    
    subgraph "Environment State"
        carla_world["CARLA World"]
        vehicle_actor["Vehicle Actor"]
        sensors["Sensors (RGB, IMU, Collision)"]
        route["Route Waypoints"]
    end
    
    actions --> vehicle_actor
    sensors --> image
    carla_world --> road
    vehicle_actor --> vehicle
    route --> navigation
```

**Action Space:**
- `Box(low=-1.0, high=1.0, shape=(2,))`: [throttle_or_brake, steer]

**Observation Space:**
- `image`: RGB camera image (90×120×3)
- `road`: Road features (9 dimensions)
- `vehicle`: Vehicle state (4 dimensions) 
- `navigation`: Waypoint distances (N dimensions)

**Key Methods:**

#### step(actions)
Execute one environment step.
- **actions**: 2D action vector
- **Returns**: next_state, reward, done, info

#### reset()
Reset environment to initial state.
- **Returns**: initial observation dict

#### reward()
Compute reward based on speed, similarity, and waypoint distance.
- **Returns**: float reward value

#### actions_to_control(actions)
Convert agent actions to CARLA vehicle control.

#### get_observation(sensors_data)
Process sensor data into structured observation dict.

Sources: [core/carla_env.py:17-495]()

## Memory Management

### CARLAMemory

Specialized memory buffer for PPO with temporal horizon support.

**Key Attributes:**
- `time_horizon` (int): Number of timesteps to consider as single observation
- `states` (dict): Multi-modal state tensors with temporal dimension
- `actions` (tf.Tensor): Action history
- `rewards` (tf.Tensor): Reward history

Sources: [core/carla_agent.py:586-597]()

## Data Flow and Training Interface

```mermaid
sequenceDiagram
    participant Agent as "CARLAgent"
    participant Network as "CARLANetwork" 
    participant Env as "CARLAEnv"
    participant Memory as "CARLAMemory"
    
    Agent->>Env: "reset()"
    Env-->>Agent: "multi_modal_obs"
    
    loop "Training Episode"
        Agent->>Network: "predict(obs)"
        Network-->>Agent: "action, value, log_prob"
        Agent->>Env: "step(action)"
        Env-->>Agent: "next_obs, reward, done"
        Agent->>Memory: "append(obs, action, reward, value, log_prob)"
    end
    
    Agent->>Agent: "update()"
    Agent->>Memory: "compute_returns_and_advantages()"
    Agent->>Network: "policy_gradient_update()"
    Agent->>Network: "value_gradient_update()"
```

## Configuration and Weight Management

Model weights are organized by training stage with separate files for each network component:

```mermaid
graph TB
    subgraph "Weight Structure"
        stage_dir["stage-sX/"]
        dynamics_model["dynamics_model.data-*"]
        dynamics_index["dynamics_model.index"]
        policy_net["policy_net.data-*"]
        policy_index["policy_net.index"]
        value_net["value_net.data-*"]
        value_index["value_net.index"]
        config["config.json"]
        checkpoint["checkpoint"]
    end
    
    stage_dir --> dynamics_model
    stage_dir --> dynamics_index
    stage_dir --> policy_net
    stage_dir --> policy_index
    stage_dir --> value_net
    stage_dir --> value_index
    stage_dir --> config
    stage_dir --> checkpoint
```

**Configuration Parameters** (stored in `config.json`):
- `policy_lr`: Policy learning rate parameters
- `value_lr`: Value learning rate parameters  
- `adv_scale`: Advantage scaling parameters
- `entropy_strength`: Entropy regularization parameters
- `clip_ratio`: PPO clipping ratio parameters

Sources: [weights/stage-s4/config.json:1-1](), [weights/stage-s4/checkpoint:1-3]()

## Auxiliary Functions

### Data Augmentation
The system includes comprehensive data augmentation through the `augment()` method:
- Color jitter with configurable strength
- Gaussian blur (3×3 or 5×5 kernels)
- Salt and pepper noise
- Gaussian noise
- Cutout and coarse dropout

### Feature Extraction
Multi-modal feature extraction includes:
- **Image**: ShuffleNet v2 for RGB camera processing
- **Road**: MLP for intersection, traffic light, speed limit features
- **Vehicle**: MLP for similarity, speed, control features  
- **Navigation**: MLP for waypoint distance features

Sources: [core/carla_agent.py:523-579](), [core/networks.py:37-57]()