<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



DI-star is a large-scale game AI distributed training platform specifically developed for StarCraft II. This page provides a high-level introduction to the platform's architecture, components, and capabilities. DI-star has successfully trained grand-master level AI agents capable of competing with top human players.

For detailed installation instructions, see [Installation and Setup](#2). For training-specific information, see [Training Pipeline](#3).

## Purpose and Scope

DI-star enables researchers and developers to:

1. Train AI agents for StarCraft II using both supervised learning (from human replays) and reinforcement learning (through self-play)
2. Deploy and test trained agents against human players, built-in bots, or other agents
3. Scale training from a single machine to distributed computing environments
4. Develop and experiment with new AI algorithms for real-time strategy games

The platform is designed to be modular, efficient, and accessible for both research and practical applications.

Sources: [README.md:1-16]()

## System Architecture

DI-star consists of several integrated components forming a complete AI training and deployment ecosystem:

```mermaid
graph TD
    subgraph "Core Components"
        training["Training Systems"] --> sl["Supervised Learning (SL)"]
        training --> rl["Reinforcement Learning (RL)"]
        
        environment["SC2 Environment"]
        
        agents["Agent System"] --> network["Neural Network Model"]
        agents --> features["Features Processing"]
        agents --> action["Action Selection"]
        
        league["League System"] --> opponents["Opponent Selection"]
        league --> history["Historical Models"]
    end
    
    subgraph "Training Infrastructure"
        coordinator["Coordinator"]
        learner["Learner"]
        actor["Actor"]
        
        coordinator --> learner
        coordinator --> actor
        coordinator --> league
    end
    
    subgraph "Data Pipeline"
        replays["Human Replays"]
        zdata["Z Data Generation"]
        
        replays --> zdata
        zdata --> sl
    end
    
    environment <--> actor
    learner --> network
```

The architecture follows a distributed design pattern that separates:
- **Environment interaction** (Actors that interface with StarCraft II)
- **Model training** (Learners that update neural network parameters)
- **Coordination** (Components that manage data flow and training process)

This separation enables efficient scaling of the training process across multiple machines.

Sources: [README.md:118-124]()

## Training Pipeline

DI-star employs a two-phase training approach:

```mermaid
flowchart LR
    subgraph "Phase 1: Supervised Learning"
        replays["Human Replays"] --> decoder["Replay Decoder"]
        decoder --> zdata["Z Data Generator"]
        zdata --> sltraining["SL Training"]
        sltraining --> slmodel["SL Model"]
    end
    
    subgraph "Phase 2: Reinforcement Learning"
        slmodel --> rltraining["RL Training"]
        rltraining --> selfplay["Self-Play"]
        selfplay --> league["League System"]
        league --> selection["Opponent Selection"]
        selection --> selfplay
        selfplay --> trajectories["Experience Trajectories"]
        trajectories --> rltraining
        rltraining --> rlmodel["RL Model"]
    end
    
    slmodel -- "Initial Policy" --> rlmodel
    rlmodel -- "Deployment" --> agent["Deployable Agent"]
```

### Supervised Learning (SL)
The first phase trains models using human replay data:
- Replay decoding extracts game states and actions from human replays
- Z data generation creates strategic information (build orders, unit compositions)
- Neural networks learn to mimic human decision-making

### Reinforcement Learning (RL)
The second phase refines models through experience:
- Self-play against various opponents from a league system
- Training against built-in StarCraft II bots
- Continuous policy improvement through environment interaction

The final result is a robust agent that combines human strategic knowledge with optimized decision-making developed through reinforcement learning.

Sources: [README.md:127-182]()

## Agent System

The agent is the core AI entity that makes decisions within the StarCraft II environment:

```mermaid
graph TD
    subgraph "Agent Architecture"
        agent["Agent"] --> features["Features Extractor"]
        features --> network["Neural Network"]
        network --> action["Action Selection"]
        
        zstate["Z State Tracker"]
        buildorder["Build Order Tracker"]
        stats["Statistics Tracker"]
        
        zstate --> agent
        buildorder --> agent
        stats --> agent
    end
    
    subgraph "Environment Interface"
        env["SC2 Environment"] --> observations["Game Observations"]
        observations --> actor["Actor"]
        actor --> agent
        action --> actor
        actor --> commands["Game Commands"]
        commands --> env
    end
```

The agent processes observations from the StarCraft II environment through:
1. **Features extraction** - Converting raw game state into neural network inputs
2. **Neural network inference** - Processing feature vectors to determine action probabilities
3. **Action selection** - Choosing optimal actions based on network outputs and game state

Additional components track strategic information (Z state), build orders, and cumulative statistics to inform decision-making processes.

Sources: [README.md:94-114]()

## Distributed Training System

DI-star can scale from single-machine training to distributed clusters:

```mermaid
graph TD
    subgraph "Distributed Architecture"
        coordinator["Coordinator"] --> learner1["Learner 1"]
        coordinator --> learner2["Learner 2"]
        coordinator --> actor1["Actor 1"]
        coordinator --> actor2["Actor 2"]
        coordinator --> actorN["Actor N"]
        
        league["League Manager"] --> coordinator
        
        actor1 -- "Trajectories" --> coordinator
        actor2 -- "Trajectories" --> coordinator
        actorN -- "Trajectories" --> coordinator
        
        coordinator -- "Trajectories" --> learner1
        coordinator -- "Trajectories" --> learner2
        
        learner1 -- "Model Updates" --> coordinator
        learner2 -- "Model Updates" --> coordinator
        
        coordinator -- "Model Updates" --> actor1
        coordinator -- "Model Updates" --> actor2
        coordinator -- "Model Updates" --> actorN
    end
```

### Components of the Distributed System:

| Component | Purpose | Scaling |
|-----------|---------|---------|
| **Coordinator** | Central node that manages data flow between actors and learners | Single instance per training run |
| **Learner** | Updates model parameters based on collected trajectories | Can be scaled across multiple GPUs/machines |
| **Actor** | Interacts with StarCraft II, collects experience data | Can be scaled to many instances |
| **League Manager** | Maintains opponent pool, manages matchmaking | Single instance per training run |

The distributed architecture allows DI-star to efficiently utilize multiple GPUs and machines, significantly accelerating the training process.

Sources: [README.md:141-182]()

## Pre-trained Models

DI-star provides several pre-trained models for immediate use:

| Model | Training Method | Skill Level | Play Style |
|-------|----------------|-------------|------------|
| `sl_model` | Supervised Learning | Diamond | Balanced |
| `rl_model` | Reinforcement Learning | Master/Grandmaster | Balanced |
| `Abathur` | Reinforcement Learning | Master/Grandmaster | Mutalisk preference |
| `Brakk` | Reinforcement Learning | Master/Grandmaster | Lingbane rush |
| `Dehaka` | Reinforcement Learning | Master/Grandmaster | Roach/Ravager |
| `Zagara` | Reinforcement Learning | Master/Grandmaster | Roach rush |

These models can be used for playing against the AI, agent vs agent matches, or as starting points for further training and development.

Sources: [README.md:77-89]()

## System Requirements

DI-star has the following base requirements:

- Python 3.6-3.8
- StarCraft II client (retail version)
- PyTorch 1.7.1 (with CUDA recommended for real-time performance)
- GPU with CUDA support (for optimal performance)

For distributed training, multiple machines with GPU capabilities are recommended.

Sources: [README.md:26-68]()

---

