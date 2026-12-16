<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 3 System Architecture · fetched 2026-11-13 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)
- [douzero/dmc/utils.py](douzero/dmc/utils.py)
- [douzero/env/env.py](douzero/env/env.py)

</details>



## Purpose and Scope
This document provides a comprehensive overview of the DouZero system architecture, illustrating how various components interact to enable efficient training and evaluation of DouDizhu playing agents through self-play deep reinforcement learning. For detailed information about training configuration, see [Training Guide](#4). For evaluation methodologies, see [Evaluation Guide](#5).

## High-Level Architecture Overview

The DouZero framework consists of four primary components: the training system, game environment, neural network models, and evaluation system.

### System Component Diagram

```mermaid
graph TD
    subgraph "Core Components"
        Training["Training System (DMC)"]
        Game["Game Environment"]
        Models["Neural Network Models"]
        Evaluation["Evaluation System"]
    end
    
    Training -->|trains| Models
    Models -->|used by| Evaluation
    Game -->|provides data for| Training
    Game -->|simulates games for| Evaluation
    
    subgraph "User Interface"
        TrainScript["train.py"]
        EvalScript["evaluate.py"]
    end
    
    TrainScript -->|configures & runs| Training
    EvalScript -->|configures & runs| Evaluation
    
    subgraph "Supporting Components"
        Utils["Utility Functions"]
        Args["Argument Parsing"]
        Baselines["Baseline Agents"]
    end
    
    Utils -->|supports| Training
    Utils -->|supports| Evaluation
    Args -->|configures| Training
    Baselines -->|compared against in| Evaluation
```

Sources: README.md, douzero/dmc/dmc.py, douzero/dmc/utils.py

## Distributed Monte Carlo Training System

The core of DouZero is the Distributed Monte Carlo (DMC) training system, which implements a parallel actor-learner architecture for efficient reinforcement learning.

### DMC Architecture

```mermaid
graph TD
    subgraph "DMC System Components"
        dmc["DMC.train()\ndmc.py"]
        utils["Utils\nact(), get_batch(), create_buffers()"]
        models["Model class"]
        fileWriter["FileWriter\nlogs training progress"]
    end
    
    subgraph "Distributed Processing"
        actors["Actor Processes\nmultiple parallel instances"]
        learner["Learner Process\nsingle central instance"]
        buffers["Shared Memory Buffers\nexperience storage"]
        queues["Free/Full Queues\nsynchronization mechanism"]
    end
    
    subgraph "Environment Integration"
        env["Env class\ngame environment"]
    end
    
    dmc -->|manages| actors
    dmc -->|manages| learner
    dmc -->|initializes| buffers
    dmc -->|initializes| queues
    
    actors -->|interact with| env
    actors -->|fill| buffers
    actors -->|use| queues
    
    learner -->|reads from| buffers
    learner -->|updates| models
    learner -->|uses| queues
    
    models -->|used by| actors
    models -->|updated by| learner
    
    fileWriter -->|logs metrics from| dmc
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

The DMC training system operates through:

1. **Parallel Actor Processes**: Multiple actors (`act()` function in [douzero/dmc/utils.py:110-186]()) run in parallel, each playing games against itself to generate experience.

2. **Shared Memory Communication**: Experiences are stored in shared memory buffers created by `create_buffers()` function ([douzero/dmc/utils.py:78-108]()) and synchronized using queue mechanisms.

3. **Centralized Learning**: A learner process (`learn()` function in [douzero/dmc/dmc.py:23-59]()) collects batches of experience through `get_batch()` ([douzero/dmc/utils.py:42-60]()) and updates model parameters.

4. **Periodic Synchronization**: Updated model parameters are regularly synchronized from the learner back to the actors.

## Game Environment

The game environment implements the rules and mechanics of DouDizhu, providing a standardized interface for agents to interact with.

### Environment Component Structure

```mermaid
graph TD
    subgraph "Environment Architecture"
        env["Env class\nMain environment interface"]
        gameEnv["GameEnv class\nCore game implementation"]
        infoset["InfoSet\nGame state representation"]
        moves["MovesGener\nLegal move generation"]
    end
    
    subgraph "Observation Processing"
        getObs["get_obs()\nGenerate observations"]
        obsLandlord["_get_obs_landlord()\nLandlord observations"]
        obsUp["_get_obs_landlord_up()\nLandlord up observations"]
        obsDown["_get_obs_landlord_down()\nLandlord down observations"]
    end
    
    subgraph "External Interfaces"
        agents["AI Agents\nNeural network models"]
        training["Training System\nDMC"]
    end
    
    env -->|wraps| gameEnv
    gameEnv -->|creates| infoset
    gameEnv -->|uses| moves
    
    env -->|calls| getObs
    getObs -->|calls position-specific| obsLandlord
    getObs -->|calls position-specific| obsUp
    getObs -->|calls position-specific| obsDown
    
    training -->|interacts with| env
    agents -->|receives observations from| getObs
    agents -->|selects actions from| moves
```

Sources: douzero/env/env.py

The environment handles:

1. **Game State Management**: The `Env` class ([douzero/env/env.py:21-159]()) provides methods to reset the game, step through actions, and determine game outcomes.

2. **Observation Generation**: Different observation functions ([douzero/env/env.py:290-574]()) transform the game state into structured observations based on player position.

3. **Position-Specific Features**: Each player position (landlord, landlord_up, landlord_down) receives different observation features appropriate to their role and information availability.

4. **Reward Calculation**: The `_get_reward()` method ([douzero/env/env.py:97-118]()) calculates rewards based on game outcomes, supporting different reward schemes (win/loss or adjusted for bombs).

## Data Flow During Training

The following diagram illustrates how data flows through the system during training:

### Training Data Flow

```mermaid
flowchart TD
    subgraph "Actor Process"
        act["act() function"]
        env["Environment instance"]
        localBuffer["Local experience buffers"]
    end
    
    subgraph "Shared Memory"
        sharedBuffers["Shared memory buffers"]
        freeQueue["Free Queue\nAvailable buffer indices"]
        fullQueue["Full Queue\nFilled buffer indices"]
    end
    
    subgraph "Learner Process"
        getBatch["get_batch() function"]
        learn["learn() function"]
        optimizer["RMSprop Optimizer"]
        model["Neural Network Model"]
    end
    
    act -->|"1. Interacts with"| env
    env -->|"2. Returns observations"| act
    act -->|"3. Stores experiences"| localBuffer
    act -->|"4. Gets free buffer index"| freeQueue
    localBuffer -->|"5. Transfers to shared buffer"| sharedBuffers
    act -->|"6. Signals buffer filled"| fullQueue
    
    fullQueue -->|"7. Indicates data ready"| getBatch
    getBatch -->|"8. Retrieves batch"| sharedBuffers
    getBatch -->|"9. Returns buffer index"| freeQueue
    getBatch -->|"10. Provides batch"| learn
    
    learn -->|"11. Computes loss"| model
    learn -->|"12. Updates via"| optimizer
    optimizer -->|"13. Modifies parameters"| model
    model -->|"14. Parameters synchronized to"| act
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

The data flow process follows these steps:

1. Actor processes play games against themselves, generating experience data.
2. This experience is temporarily stored in local buffers within each actor.
3. When sufficient experience is accumulated, it's transferred to shared memory buffers.
4. The learner process samples batches from these buffers.
5. The neural network model is updated based on the sampled experiences.
6. Updated model parameters are synchronized back to the actors.

## Component Interactions Timeline

This sequence diagram shows the interactions between components during a training session:

### Training Session Sequence

```mermaid
sequenceDiagram
    participant TrainScript as "train.py"
    participant DMC as "DMC.train()"
    participant Actor as "Actor Process"
    participant Environment as "Env class"
    participant Buffer as "Shared Buffer"
    participant Learner as "Learner Process"
    participant Model as "Neural Network"
    
    TrainScript->>DMC: Initialize training
    
    DMC->>Model: Create models
    DMC->>Buffer: Create shared buffers
    DMC->>Actor: Spawn multiple processes
    
    loop Until training complete
        Actor->>Environment: Step(action)
        Environment->>Actor: Return observations, rewards
        Actor->>Buffer: Store experiences
        
        Learner->>Buffer: Request batch
        Buffer->>Learner: Provide batch
        Learner->>Model: Compute gradients
        Learner->>Model: Update parameters
        
        DMC->>Model: Save checkpoint (periodic)
    end
    
    DMC->>TrainScript: Return trained models
```

Sources: douzero/dmc/dmc.py, douzero/dmc/utils.py

## System Configuration

DouZero supports various configuration options for the training process:

### Key Configuration Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_actor_devices` | Number of devices for simulation | Varies |
| `num_actors` | Number of actor processes per device | 5 |
| `training_device` | Device used for training | '0' (first GPU) |
| `save_interval` | Time between model checkpoints (minutes) | 30 |
| `batch_size` | Learner batch size | 32 |
| `unroll_length` | Experience sequence length | 100 |
| `num_buffers` | Number of shared memory buffers | 50 |
| `learning_rate` | Learning rate for optimization | 0.0001 |
| `objective` | Reward objective (ADP or WP) | 'adp' |

Sources: README.md, douzero/dmc/dmc.py

## Observation Structure

The system generates structured observations for each player position:

### Observation Features

| Feature Type | Landlord | Farmers (Up/Down) | Description |
|--------------|----------|-------------------|-------------|
| Hand cards | ✓ | ✓ | Current player's cards |
| Other cards | ✓ | ✓ | Remaining cards not in player's hand |
| Last move | ✓ | ✓ | Most recent play |
| Last moves by position | ✓ | ✓ | Recent plays by each position |
| Cards played by position | ✓ | ✓ | History of cards played by each position |
| Cards remaining by position | ✓ | ✓ | Count of cards remaining for each player |
| Bomb count | ✓ | ✓ | Number of bombs played so far |
| Action history | ✓ | ✓ | Sequence of previous 15 actions |

Sources: douzero/env/env.py

## System Architecture Challenges

The DouZero architecture addresses several challenges inherent to the DouDizhu domain:

1. **Large Action Space**: The action space in DouDizhu is on the order of 10^4, which is handled through efficient action encoding and neural network design.

2. **Imperfect Information**: Players cannot see each other's cards, requiring position-specific observation generation.

3. **Asymmetric Roles**: The landlord plays against two farmers who form a team, necessitating different models for different roles.

4. **Computation Efficiency**: The distributed architecture with shared memory buffers enables efficient parallel experience collection and learning.

For more detailed information on specific components, refer to [Training System (DMC)](#3.1), [Game Environment](#3.2), and [Neural Network Models](#3.3).

---

