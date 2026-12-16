<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Street Fighter A3C-ICM reinforcement learning system. The system trains an autonomous agent to play Street Fighter III Third Strike using Asynchronous Advantage Actor-Critic (A3C) combined with an Intrinsic Curiosity Module (ICM) for exploration.

This page covers the system's fundamental purpose, core algorithms, and high-level architecture. For detailed training procedures, see [Training](#5.1). For evaluation and testing, see [Evaluation](#5.2). For step-by-step setup instructions, see [Quick Start](#2).

## System Description

The Street Fighter A3C-ICM system implements a deep reinforcement learning agent that learns to play Street Fighter through self-supervised exploration and prediction. The system addresses the challenge of sparse rewards in fighting games by combining two complementary approaches:

1. **A3C (Asynchronous Advantage Actor-Critic)**: Multiple worker processes train in parallel, sharing knowledge through a global neural network to accelerate learning
2. **ICM (Intrinsic Curiosity Module)**: Generates intrinsic rewards based on prediction errors to encourage exploration of novel states

The agent interacts with Street Fighter III Third Strike through the MAMEToolkit emulator, processing visual frames and executing fighting moves. The system demonstrates end-to-end learning from raw pixels to strategic gameplay without requiring hand-crafted features or domain-specific knowledge.

*Sources: [README.md:1-51]()*

## Core Algorithms

### Asynchronous Advantage Actor-Critic (A3C)

The A3C algorithm employs multiple worker processes that interact with separate environment instances simultaneously. Each worker maintains local copies of the `ActorCritic` network and periodically synchronizes with global shared parameters. The actor network outputs action probabilities (policy), while the critic network estimates state values for advantage calculation.

The advantage function computes how much better an action is compared to the expected value, enabling more stable learning by reducing variance in policy gradient updates.

### Intrinsic Curiosity Module (ICM)

The ICM generates intrinsic rewards by predicting future states and measuring prediction errors. It consists of two components:

- **Inverse Model**: Predicts the action taken between consecutive states
- **Forward Model**: Predicts the next state given current state and action

High prediction errors indicate novel or interesting states, encouraging exploration beyond extrinsic game rewards.

*Sources: [README.md:15-31]()*

## System Architecture

The following diagram illustrates the high-level system architecture, showing how components interact during training and evaluation:

### Overall System Structure

```mermaid
graph TB
    subgraph "Entry Points"
        train["train.py"]
        test["test.py"]
    end
    
    subgraph "Core Models"
        actor_critic["ActorCritic"]
        icm["IntrinsicCuriosityModule"]
        base_conv["BaseConv"]
    end
    
    subgraph "Training Infrastructure"
        process["local_train()"]
        optimizer["GlobalAdam"]
        shared_memory["Shared Parameters"]
    end
    
    subgraph "Environment"
        env["StreetFighterEnv"]
        mame["MAMEToolkit"]
        rom["Street Fighter ROM"]
    end
    
    subgraph "Storage"
        models["trained_models/"]
        video["output/video.mp4"]
    end
    
    train --> actor_critic
    train --> icm
    train --> process
    train --> optimizer
    
    test --> actor_critic
    test --> env
    test --> video
    
    actor_critic --> base_conv
    icm --> base_conv
    
    process --> env
    process --> shared_memory
    optimizer --> shared_memory
    
    env --> mame
    mame --> rom
    
    shared_memory --> models
    
    train --> models
    test --> models
```

This architecture demonstrates the separation between training and evaluation pipelines, with shared model components and environment interfaces.

*Sources: [README.md:32-51]()*

### Component Relationships

The next diagram shows the detailed relationships between code entities and their interactions:

```mermaid
graph TB
    subgraph "src/model.py"
        BaseConv["BaseConv"]
        ActorCritic["ActorCritic"]
        ICM["IntrinsicCuriosityModule"]
    end
    
    subgraph "src/process.py"
        local_train["local_train()"]
    end
    
    subgraph "src/optimizer.py"
        GlobalAdam["GlobalAdam"]
    end
    
    subgraph "src/env.py"
        StreetFighterEnv["StreetFighterEnv"]
        create_train_env["create_train_env()"]
        create_test_env["create_test_env()"]
    end
    
    subgraph "External Dependencies"
        MAMEToolkit["MAMEToolkit"]
        cv2["cv2"]
        torch["torch.multiprocessing"]
    end
    
    ActorCritic --> BaseConv
    ICM --> BaseConv
    
    local_train --> ActorCritic
    local_train --> ICM
    local_train --> GlobalAdam
    local_train --> StreetFighterEnv
    
    create_train_env --> MAMEToolkit
    create_test_env --> MAMEToolkit
    
    StreetFighterEnv --> cv2
    StreetFighterEnv --> MAMEToolkit
    
    local_train --> torch
```

This diagram bridges the natural language system description to specific code entities, showing how the `local_train` function orchestrates the interaction between models, optimization, and environment components.

*Sources: [README.md:1-51]()*

## Training vs Testing Flow

The system operates in two distinct modes with different execution patterns:

### Training Mode Flow

```mermaid
sequenceDiagram
    participant train_py as "train.py"
    participant workers as "A3C Workers"
    participant global_net as "Global Networks"
    participant env as "StreetFighterEnv"
    participant mame as "MAMEToolkit"
    
    train_py->>global_net: "Initialize ActorCritic + ICM"
    train_py->>workers: "Spawn multiple processes"
    
    loop "Training Episodes"
        workers->>env: "create_train_env()"
        env->>mame: "Initialize emulator"
        workers->>env: "step(action)"
        env-->>workers: "state, reward, done"
        workers->>workers: "Compute A3C + ICM losses"
        workers->>global_net: "Update shared parameters"
        global_net-->>workers: "Sync latest weights"
    end
    
    train_py->>train_py: "Save model checkpoints"
```

### Testing Mode Flow

```mermaid
sequenceDiagram
    participant test_py as "test.py"
    participant model as "ActorCritic"
    participant env as "StreetFighterEnv"
    participant video as "Video Recording"
    
    test_py->>model: "Load trained model"
    test_py->>env: "create_test_env()"
    
    loop "Test Episode"
        test_py->>model: "Get action probabilities"
        test_py->>env: "Execute action"
        env-->>test_py: "Next state"
        test_py->>video: "Record frame"
    end
    
    test_py->>video: "Save output/video.mp4"
```

The training mode uses multiple asynchronous workers sharing global parameters, while testing mode runs a single deterministic evaluation with video recording capabilities.

*Sources: [README.md:34-36]()*

## Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Multi-process Training** | `torch.multiprocessing` with shared memory | Parallel exploration and faster convergence |
| **Curiosity-driven Exploration** | `IntrinsicCuriosityModule` | Overcome sparse reward problem |
| **Visual Processing** | `cv2` frame preprocessing | Convert game frames to model input |
| **Game Emulation** | `MAMEToolkit` integration | Authentic Street Fighter gameplay |
| **Model Persistence** | Checkpoint saving/loading | Resume training and evaluation |
| **Video Recording** | Test mode visualization | Demonstrate agent performance |

The system provides a complete pipeline from raw game emulation to trained agent evaluation, with minimal setup requirements while maintaining algorithmic fidelity to the original A3C-ICM papers.

*Sources: [README.md:42-50]()*

---

