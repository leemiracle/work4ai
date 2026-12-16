<!-- source: DeepWiki mcp.deepwiki.com · repo kaymen99/Robot-arm-control-with-RL · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a comprehensive overview of the robot arm control system that uses reinforcement learning to control a 7 DOF robot arm in the PandaReach-v3 environment. The system implements two continuous control algorithms (DDPG and TD3) enhanced with Hindsight Experience Replay (HER) for improved learning in sparse reward environments.

For detailed implementation information about specific algorithms, see [TD3 Agent](#4.1) and [DDPG Agent](#4.2). For training procedures, see [Training](#6). For evaluation and demonstration, see [Evaluation and Demo](#7).

## System Architecture

The system follows a modular architecture with distinct components for agent implementations, neural networks, memory management, and training orchestration:

```mermaid
graph TB
    subgraph "Entry Points"
        ddpg_her["training/ddpg_her.py"]
        td3_her["training/td3_her_training.py"] 
        main_demo["main.py"]
    end
    
    subgraph "Agent Implementations"
        DDPGAgent["agents/ddpg.py::DDPGAgent"]
        TD3Agent["agents/td3.py::TD3Agent"]
    end
    
    subgraph "Neural Networks"
        ActorNetwork["utils/networks.py::ActorNetwork"]
        CriticNetwork["utils/networks.py::CriticNetwork"]
    end
    
    subgraph "Memory & Learning Enhancement"
        ReplayBuffer["replay_memory/ReplayBuffer.py::ReplayBuffer"]
        HER["utils/HER.py::HER"]
    end
    
    subgraph "Environment"
        PandaReach["panda_gym::PandaReach-v3"]
    end
    
    ddpg_her --> DDPGAgent
    td3_her --> TD3Agent
    main_demo --> DDPGAgent
    main_demo --> TD3Agent
    
    DDPGAgent --> ActorNetwork
    DDPGAgent --> CriticNetwork
    TD3Agent --> ActorNetwork
    TD3Agent --> CriticNetwork
    
    DDPGAgent --> ReplayBuffer
    TD3Agent --> ReplayBuffer
    
    ddpg_her --> HER
    td3_her --> HER
    HER --> ReplayBuffer
    
    ddpg_her --> PandaReach
    td3_her --> PandaReach
    main_demo --> PandaReach
```

Sources: [README.md:1-71](), [training/ddpg_her.py](), [training/td3_her_training.py](), [main.py](), [agents/ddpg.py](), [agents/td3.py](), [utils/networks.py](), [replay_memory/ReplayBuffer.py](), [utils/HER.py]()

## Key Algorithms and Components

The system implements two state-of-the-art continuous control algorithms, each with distinct characteristics:

| Algorithm | Implementation | Key Features | Network Architecture |
|-----------|---------------|--------------|---------------------|
| DDPG | `agents/ddpg.py::DDPGAgent` | Actor-critic with single critic | Actor + Critic + Target networks |
| TD3 | `agents/td3.py::TD3Agent` | Twin critics, delayed updates, target policy smoothing | Actor + Twin Critics + Target networks |

Both algorithms are enhanced with:
- **Hindsight Experience Replay (HER)**: Implemented in `utils/HER.py::HER` to address sparse reward challenges
- **Experience Replay**: Managed by `replay_memory/ReplayBuffer.py::ReplayBuffer` for off-policy learning
- **Neural Networks**: Shared `ActorNetwork` and `CriticNetwork` implementations in `utils/networks.py`

Sources: [README.md:13-23](), [README.md:25-35]()

## Training Pipeline

The training process follows a structured pipeline that integrates environment interaction, experience collection, HER augmentation, and agent learning:

```mermaid
flowchart TD
    EnvInit["PandaReach-v3 Environment\nInitialization"]
    AgentInit["Agent Initialization\n(DDPGAgent or TD3Agent)"]
    NetworkSetup["ActorNetwork & CriticNetwork\nSetup"]
    
    TrainingLoop["Training Loop\n(n_games episodes)"]
    
    EpisodeStart["Episode Start"]
    StateObs["State Observation\n(observation + achieved_goal + desired_goal)"]
    ActionSelect["Agent Action Selection\nwith Exploration Noise"]
    EnvStep["Environment Step\nenv.step(action)"]
    
    ExperienceStore["Store Experience\nReplayBuffer.push()"]
    TrajectoryStore["Store Trajectory\nfor HER Processing"]
    
    EpisodeCheck{"Episode\nComplete?"}
    
    HERProcessing["HER.sample_transitions()\nGoal Relabeling"]
    AgentLearn["Agent Learning\nlearn() method"]
    
    EpisodeStart --> StateObs
    StateObs --> ActionSelect
    ActionSelect --> EnvStep
    EnvStep --> ExperienceStore
    ExperienceStore --> TrajectoryStore
    TrajectoryStore --> EpisodeCheck
    
    EpisodeCheck -->|"No"| StateObs
    EpisodeCheck -->|"Yes"| HERProcessing
    HERProcessing --> AgentLearn
    AgentLearn --> TrainingLoop
    
    EnvInit --> AgentInit
    AgentInit --> NetworkSetup
    NetworkSetup --> TrainingLoop
    TrainingLoop --> EpisodeStart
```

Sources: [README.md:37-44](), [training/ddpg_her.py](), [training/td3_her_training.py]()

## Environment and Problem Domain

The system operates in the PandaReach-v3 environment, which simulates a 7 DOF (Degrees of Freedom) robot arm performing reaching tasks. The environment provides:

- **Observation Space**: Dictionary containing `observation`, `achieved_goal`, and `desired_goal`
- **Action Space**: Continuous actions for joint control
- **Reward Structure**: Sparse binary rewards (successful reach vs. failure)
- **Goal-Conditioned Setup**: Suitable for HER enhancement

The sparse reward nature of the environment makes it particularly challenging for traditional RL algorithms, which is why HER is essential for effective learning.

Sources: [README.md:5-6](), [README.md:27-33]()

## System Entry Points

The system provides three main entry points for different use cases:

1. **DDPG Training**: `training/ddpg_her.py` - Trains the DDPG agent with HER enhancement
2. **TD3 Training**: `training/td3_her_training.py` - Trains the TD3 agent with HER enhancement  
3. **Demo/Evaluation**: `main.py` - Loads and evaluates pre-trained models

Each entry point handles environment setup, agent initialization, and the complete training or evaluation pipeline.

Sources: [README.md:39-42]()

---

