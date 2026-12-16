<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 4 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distar/bin/user_config.yaml](distar/bin/user_config.yaml)

</details>



This page provides an overview of the primary components that make up the DI-star system architecture. It explains how these components interact and function together to create a complete StarCraft II AI training platform. For detailed information about specific components, see the dedicated pages for the [Learner System](#4.1), [Actor System](#4.2), [League System](#4.3), and [Agent Architecture](#4.4).

## System Architecture Overview

DI-star is designed with a modular architecture that separates core concerns into distinct components. This separation enables distributed training capabilities and allows for flexible development and testing.

```mermaid
graph TD
    subgraph "Core Components"
        C["Coordinator"] --> L["Learner"]
        C --> A["Actor"]
        C --> LS["League System"]
        
        A --> AG["Agent"]
        AG --> F["Feature Processor"]
        AG --> M["Model"]
        AG --> AS["Action Selector"]
        
        subgraph "Environment Management"
            A --> ENV["SC2 Environment"]
        end
    end
    
    ENV <--> SC2["StarCraft II Game"]
    
    C <--> DB["Experience Database"]
    L <--> DB
    
    style C fill:white,stroke:black
    style L fill:white,stroke:black
    style A fill:white,stroke:black
    style LS fill:white,stroke:black
    style AG fill:white,stroke:black
    style F fill:white,stroke:black
    style M fill:white,stroke:black
    style AS fill:white,stroke:black
    style ENV fill:white,stroke:black
    style SC2 fill:white,stroke:black
    style DB fill:white,stroke:black
```

Sources: [README.md:119-124](), [distar/bin/user_config.yaml:13-33]()

## Coordinator

The Coordinator is the central orchestrator of the DI-star system. It manages communication between other components and facilitates data flow throughout the system.

### Key Responsibilities:
- Manages communication between Actors and Learners
- Distributes model updates from Learners to Actors
- Collects trajectories from Actors and sends them to Learners
- Interfaces with the League System for opponent selection in self-play

```mermaid
flowchart TD
    subgraph "Coordinator Flow"
        C["Coordinator"]
        
        C -->|"Distributes updated models"| A["Actors"]
        A -->|"Send gameplay trajectories"| C
        C -->|"Sends trajectories"| L["Learners"]
        L -->|"Provide model updates"| C
        
        C <-->|"Opponent selection"| LS["League System"]
    end
    
    style C fill:white,stroke:black
    style A fill:white,stroke:black
    style L fill:white,stroke:black
    style LS fill:white,stroke:black
```

Sources: [README.md:134-139](), [README.md:176-179]()

## Actor System

The Actor system is responsible for interacting with the StarCraft II environment and collecting gameplay data.

### Key Responsibilities:
- Manages StarCraft II environment instances
- Executes agent actions in the environment
- Collects observations and rewards
- Generates gameplay trajectories for training
- Supports both training and evaluation modes

### Actor Configuration:
The Actor can be configured for different job types:
- `train`: Used for RL training data collection
- `eval`: Used for agent evaluation
- `train_test`: Training in single-process mode
- `eval_test`: Evaluation in single-process mode

Sources: [README.md:119-124](), [distar/bin/user_config.yaml:13-33]()

## Learner System

The Learner is responsible for updating model parameters based on gameplay trajectories provided by Actors through the Coordinator.

### Key Responsibilities:
- Processes gameplay trajectories 
- Updates neural network model weights
- Implements learning algorithms (for both SL and RL)
- Distributes updated models back to the Coordinator
- Supports distributed training across multiple GPUs

```mermaid
flowchart LR
    subgraph "Training Data Flow"
        A["Actors"] -->|"Gameplay Trajectories"| C["Coordinator"]
        C -->|"Batched Trajectories"| L["Learner"]
        L -->|"Model Updates"| C
        C -->|"Updated Models"| A
    end
    
    style A fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [README.md:154-159](), [README.md:176-179]()

## League System

The League System manages opponent selection for training in self-play reinforcement learning scenarios.

### Key Responsibilities:
- Maintains a population of agent models at different skill levels
- Selects appropriate opponents for training matches
- Manages historical models for continuity in training
- Supports different training schemes (self-play, fixed opponents, etc.)

```mermaid
graph TD
    subgraph "League System"
        LS["League Manager"]
        LS --> AP["Active Players"]
        LS --> HP["Historical Players"]
        LS --> BO["Bot Opponents"]
        
        LS <--> MM["Matchmaking System"]
    end
    
    C["Coordinator"] <--> LS
    
    style LS fill:white,stroke:black
    style AP fill:white,stroke:black
    style HP fill:white,stroke:black
    style BO fill:white,stroke:black
    style MM fill:white,stroke:black
    style C fill:white,stroke:black
```

Sources: [README.md:176-179](), [README.md:169-173]()

## Agent Architecture

The Agent is the decision-making entity that processes observations from the StarCraft II environment and selects actions.

### Key Components:
- **Feature Processor**: Transforms raw game observations into features for the neural network
- **Neural Network Model**: Processes features to generate policy and value predictions
- **Action Selector**: Converts neural network outputs into valid game actions
- **Statistics Z**: A mechanism for tracking build orders and game statistics

```mermaid
graph TD
    subgraph "Agent Architecture"
        AG["Agent"]
        
        AG --> FP["Feature Processor"]
        AG --> NNM["Neural Network Model"]
        AG --> AS["Action Selector"]
        
        Z["Statistics Z"] --> AG
        BOT["Build Order Tracker"] --> AG
        
        FP -->|"Processed Features"| NNM
        NNM -->|"Policy & Value"| AS
    end
    
    ENV["Environment"] -->|"Observations"| FP
    AS -->|"Actions"| ENV
    
    style AG fill:white,stroke:black
    style FP fill:white,stroke:black
    style NNM fill:white,stroke:black
    style AS fill:white,stroke:black
    style Z fill:white,stroke:black
    style BOT fill:white,stroke:black
    style ENV fill:white,stroke:black
```

Sources: [distar/bin/user_config.yaml:4-12](), [README.md:119-124]()

## Component Interaction in Different Training Modes

DI-star supports two primary training paradigms: Supervised Learning (SL) and Reinforcement Learning (RL). The core components interact differently depending on the training mode.

### Supervised Learning Mode

In SL mode, the system learns from human replay data:

```mermaid
flowchart TD
    subgraph "Supervised Learning Pipeline"
        RA["Replay Actor"] -->|"Decoded Replay Data"| C["Coordinator"]
        C -->|"Training Data"| L["Learner"]
        L -->|"Model Updates"| C
    end
    
    R["Human Replays"] --> RA
    
    style R fill:white,stroke:black
    style RA fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
```

Sources: [README.md:127-139](), [README.md:154-159]()

### Reinforcement Learning Mode

In RL mode, the system learns through self-play or against built-in bots:

```mermaid
flowchart TD
    subgraph "Reinforcement Learning Pipeline"
        A["Actors"] -->|"Gameplay Trajectories"| C["Coordinator"]
        C -->|"Training Data"| L["Learner"]
        L -->|"Model Updates"| C
        C -->|"Updated Models"| A
        
        LS["League System"] <-->|"Opponent Selection"| C
        A <-->|"Game Interaction"| ENV["SC2 Environment"]
    end
    
    style A fill:white,stroke:black
    style C fill:white,stroke:black
    style L fill:white,stroke:black
    style LS fill:white,stroke:black
    style ENV fill:white,stroke:black
```

Sources: [README.md:162-180]()

## Distributed Training Support

DI-star's architecture supports distributed training across multiple machines and GPUs:

### Distribution Patterns:

| Component | Distribution Method | Configuration |
|-----------|---------------------|--------------|
| Coordinator | Single instance per training run | N/A |
| Learner | Multiple instances, data-parallel training | `--init_method`, `--rank`, `--world_size` |
| Actor | Multiple instances, environment parallelization | `env_num` |
| League | Single instance per training run | N/A |

```mermaid
graph TD
    subgraph "Distributed System"
        C["Coordinator"] 
        
        subgraph "Learners"
            L1["Learner 0"] 
            L2["Learner 1"]
            L3["..."]
            L4["Learner N"]
        end
        
        subgraph "Actors"
            A1["Actor 0"]
            A2["Actor 1"] 
            A3["..."]
            A4["Actor M"]
        end
        
        LS["League System"]
    end
    
    C <--> L1
    C <--> L2
    C <--> L3
    C <--> L4
    
    C <--> A1
    C <--> A2
    C <--> A3
    C <--> A4
    
    C <--> LS
    
    style C fill:white,stroke:black
    style L1 fill:white,stroke:black
    style L2 fill:white,stroke:black
    style L3 fill:white,stroke:black
    style L4 fill:white,stroke:black
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
    style A3 fill:white,stroke:black
    style A4 fill:white,stroke:black
    style LS fill:white,stroke:black
```

Sources: [README.md:141-160](), [README.md:181-182]()

## Component Configuration

Components in DI-star are configured through YAML files. The configuration system allows tuning various aspects of each component.

### Key Configuration Categories:

| Component | Configuration Keys | Description |
|-----------|-------------------|-------------|
| Agent | `z_path`, `show_Z`, `zero_z_exceed_loop` | Controls agent behavior and statistics tracking |
| Actor | `job_type`, `gpu_batch_inference`, `env_num` | Controls actor behavior and environment management |
| Environment | `map_name`, `player_ids`, `races` | Controls StarCraft II environment settings |
| Feature | `zero_z_value`, `zergling_num` | Controls feature processing parameters |

Sources: [distar/bin/user_config.yaml:1-44]()

## Summary

The core components of DI-star work together to create a flexible and scalable platform for training StarCraft II AI agents. The modular design allows for both single-machine and distributed training setups, supporting both supervised learning from replays and reinforcement learning through self-play or against built-in bots.

For more detailed information on specific components, see the dedicated pages on:
- [Learner System](#4.1)
- [Actor System](#4.2)
- [League System](#4.3)
- [Agent Architecture](#4.4)

The [Configuration System](#5) page provides more details on how to configure these components for different training scenarios.

---

