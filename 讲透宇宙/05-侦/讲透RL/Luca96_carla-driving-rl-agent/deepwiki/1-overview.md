<!-- source: DeepWiki mcp.deepwiki.com · repo Luca96/carla-driving-rl-agent · page 1 Overview · fetched 2026-12-07 -->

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

