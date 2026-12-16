<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an introduction to DouZero, a reinforcement learning framework designed to master the Chinese card game DouDizhu (Fighting the Landlord) through self-play deep reinforcement learning. DouZero represents a significant advancement in applying reinforcement learning to complex imperfect-information card games with large state and action spaces.

For detailed information about installation and setup, see [Getting Started](#2). For in-depth technical descriptions of system components, see [System Architecture](#3).

## What is DouZero?

DouZero is an AI system that employs deep reinforcement learning to play DouDizhu, one of the most popular card games in China. The system is distinguished by its use of a conceptually simple yet effective approach called Deep Monte Carlo (DMC) with action encoding and parallel actors, which allows it to handle the game's enormous action space (approximately 10^4 possible actions).

```mermaid
graph TD
    subgraph "DouZero Framework"
        Training["Training System (DMC)"]
        Game["Game Environment (DouDizhu)"]
        Models["Neural Network Models"]
        Evaluation["Evaluation System"]
    end
    
    Training -->|"trains"| Models
    Game -->|"provides state/action space"| Training
    Game -->|"simulates gameplay"| Evaluation
    Models -->|"used by"| Evaluation
    
    subgraph "Key Challenges Addressed"
        C1["Imperfect Information"]
        C2["Large State Space"]
        C3["Complex Action Space"]
        C4["Competition & Cooperation"]
    end
    
    C1 -.-> Game
    C2 -.-> Game
    C3 -.-> Game
    C4 -.-> Game
```

Sources: [README.md:13-13](), [README.md:67-70]()

## Game Overview: DouDizhu

DouDizhu ("Fighting the Landlord") is a three-player card game where one player (the "Landlord") competes against the other two players (the "Peasants") who form a team. The objective is to be the first to play all cards from your hand.

Key characteristics that make DouDizhu challenging for AI:

- **Imperfect information**: Players cannot see others' cards
- **Asymmetric roles**: The Landlord plays against two cooperating Peasants
- **Massive action space**: ~10^4 possible actions that vary significantly from turn to turn
- **Both competition and cooperation**: Peasants must coordinate without explicit communication

```mermaid
graph TD
    subgraph "DouDizhu Game Structure"
        Landlord["Landlord Player"]
        LandlordUp["Landlord Up Player"]
        LandlordDown["Landlord Down Player"]
        Cards["54 Playing Cards<br>(Standard deck + 2 jokers)"]
    end
    
    Cards -->|"17+3 cards"| Landlord
    Cards -->|"17 cards"| LandlordUp
    Cards -->|"17 cards"| LandlordDown
    
    LandlordUp -->|"cooperates"| LandlordDown
    LandlordDown -->|"cooperates"| LandlordUp
    
    LandlordUp -->|"competes"| Landlord
    LandlordDown -->|"competes"| Landlord
```

Sources: [README.md:13-13](), [README.md:67-70]()

## System Architecture

DouZero employs a distributed architecture with several key components:

```mermaid
classDiagram
    class DMC {
        +train()
        +learn()
        +getReward()
    }
    
    class GameEnvironment {
        +reset()
        +step()
        +getLegalActions()
        +getObservation()
    }
    
    class NeuralNetworkModels {
        +landlordModel
        +farmerModel
        +forward()
        +act()
    }
    
    class EvaluationSystem {
        +selfPlay()
        +compareAgents()
        +calculateMetrics()
    }
    
    class Actor {
        +act()
        +storeExperience()
    }
    
    class Learner {
        +getBatch()
        +learnFromBatch()
        +updateModel()
    }
    
    DMC --> Actor: "manages"
    DMC --> Learner: "manages"
    Actor --> GameEnvironment: "interacts with"
    Actor --> NeuralNetworkModels: "uses for action selection"
    Learner --> NeuralNetworkModels: "updates parameters"
    EvaluationSystem --> GameEnvironment: "runs games in"
    EvaluationSystem --> NeuralNetworkModels: "evaluates"
```

Sources: [README.md:99-125]()

### Training System (Deep Monte Carlo)

The training system utilizes a Deep Monte Carlo (DMC) approach with distributed architecture:

1. **Multiple Actor Processes**: Generate experience by playing games in parallel
2. **Centralized Learner Process**: Updates neural network parameters based on collected experience
3. **Shared Memory Buffers**: Enable efficient data transfer between actors and learner

The system supports both GPU and CPU training, with options for multiple GPUs where available. The training progress is periodically saved as checkpoints for later use or evaluation.

```mermaid
flowchart TD
    subgraph "DMC Training System"
        subgraph "Actor Processes"
            AP1["Actor 1"]
            AP2["Actor 2"]
            APN["Actor N"]
        end
        
        subgraph "Shared Memory"
            SM["Experience Buffers"]
            FQ["Free Queue"]
            FUQ["Full Queue"]
        end
        
        subgraph "Learner Process"
            LP["Neural Network Optimization"]
        end
        
        AP1 -->|"store experience"| SM
        AP2 -->|"store experience"| SM
        APN -->|"store experience"| SM
        
        AP1 <-->|"synchronize"| FQ
        AP2 <-->|"synchronize"| FQ
        APN <-->|"synchronize"| FQ
        
        AP1 <-->|"synchronize"| FUQ
        AP2 <-->|"synchronize"| FUQ
        APN <-->|"synchronize"| FUQ
        
        SM -->|"provide batches"| LP
        LP -->|"update models"| AP1
        LP -->|"update models"| AP2
        LP -->|"update models"| APN
    end
```

Sources: [README.md:99-125](), [README.md:126-163]()

### Game Environment

The Game Environment implements the rules of DouDizhu, providing:

1. **Game State Tracking**: Maintains current player positions, card distributions, and play history
2. **Legal Action Generation**: Determines valid card combinations that can be played each turn
3. **Observation Construction**: Creates game state representations for the learning agents
4. **Reward Calculation**: Computes rewards based on game outcomes (using ADP or WP metrics)

### Neural Network Models

DouZero uses separate neural network models for different player positions:

1. **Landlord Model**: Optimized for the Landlord role
2. **Farmer Models**: Specialized for the two Peasant positions (LandlordUp and LandlordDown)

These models take observations from the game environment and output action probabilities. They are continuously improved through the reinforcement learning process.

### Evaluation System

The evaluation system allows for:

1. **Self-Play**: Pitting trained models against each other or baseline agents
2. **Performance Metrics**: Measuring winning rates and other performance indicators
3. **Multiple Baselines**: Comparing against random agents, rule-based agents, and supervised learning models

## Training and Evaluation Workflow

```mermaid
flowchart TD
    subgraph "DouZero Workflow"
        T["train.py<br>Training Script"]
        E["evaluate.py<br>Evaluation Script"]
        GE["generate_eval_data.py<br>Generate Evaluation Data"]
        
        DZ["DouZero Core System"]
        
        Models["Neural Network Models"]
        Data["Evaluation Data"]
        Results["Performance Metrics"]
        
        T -->|"trains"| DZ
        DZ -->|"updates"| Models
        
        GE -->|"creates"| Data
        E -->|"uses"| Data
        E -->|"loads"| Models
        E -->|"produces"| Results
    end
```

Sources: [README.md:99-125](), [README.md:165-196]()

## Configuration Options

The DouZero system offers extensive configuration options for both training and evaluation:

### Training Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--xpid` | Experiment identifier | douzero |
| `--objective` | Reward type (ADP or WP) | ADP |
| `--actor_device_cpu` | Use CPU for actor processes | False |
| `--gpu_devices` | GPU devices to use | None |
| `--num_actor_devices` | Number of devices for simulation | None |
| `--num_actors` | Number of actors per device | None |
| `--training_device` | Device for training | None |
| `--load_model` | Load existing model | False |
| `--save_interval` | Minutes between model saves | None |
| `--total_frames` | Total environment frames to train | None |

Sources: [README.md:126-163]()

### Evaluation Configuration

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--landlord` | Agent for Landlord position | None |
| `--landlord_up` | Agent for LandlordUp position | None |
| `--landlord_down` | Agent for LandlordDown position | None |
| `--eval_data` | Path to evaluation data | None |
| `--num_workers` | Number of subprocesses | None |
| `--gpu_device` | GPU device to use | None |

Sources: [README.md:185-191]()

## Available Baselines

DouZero includes several pre-trained models and baseline agents for comparison:

| Agent Type | Description |
|------------|-------------|
| Random | Agents that play randomly (uniform distribution) |
| RLCard | Rule-based agents from the RLCard project |
| SL | Deep agents pre-trained on human data |
| DouZero-ADP | DouZero agents trained with Average Difference Points objective |
| DouZero-WP | DouZero agents trained with Winning Percentage objective |

Sources: [README.md:166-171]()

## Main Technologies and Dependencies

DouZero is built using:

- **PyTorch**: For neural network implementation and GPU acceleration
- **CUDA**: For GPU training acceleration (optional, CPU training also supported)
- **Python Multiprocessing**: For parallel actor processes during training
- **Shared Memory**: For efficient experience transfer between processes

The system design addresses the challenges of training reinforcement learning agents in a complex card game environment with both competitive and cooperative elements.

Sources: [README.md:72-95]()

---

