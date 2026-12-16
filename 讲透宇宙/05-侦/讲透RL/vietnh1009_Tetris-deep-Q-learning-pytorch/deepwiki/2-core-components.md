<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Tetris-deep-Q-learning-pytorch · page 2 Core Components · fetched 2026-12-07 -->

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the three main system components that comprise the Tetris Deep Q-Learning system: the Deep Q-Network architecture, the Tetris game environment, and the trained model. These components work together to enable reinforcement learning-based Tetris gameplay.

For detailed implementation guides, see [Training Process](#3.1) and [Testing and Evaluation](#3.2). For performance demonstrations, see [Demo and Results](#4).

## Component Overview

The system consists of three core components that enable deep reinforcement learning for Tetris:

| Component | File Location | Purpose |
|-----------|---------------|---------|
| **Deep Q-Network** | `src/deep_q_network.py` | Neural network that approximates Q-values for state-action pairs |
| **Tetris Environment** | `src/tetris.py` | Game implementation providing state management and action execution |
| **Trained Model** | `trained_models/tetris` | Serialized neural network weights representing learned gameplay policy |

## System Architecture

The following diagram illustrates how the core components interact within the overall system:

**Core Component Architecture**
```mermaid
graph TB
    subgraph "Training Phase"
        trainpy["train.py"]
        trainpy --> dqn["DeepQNetwork"]
        trainpy --> tetris["Tetris"]
        trainpy --> model["trained_models/tetris"]
    end
    
    subgraph "Testing Phase"
        testpy["test.py"]
        testpy --> model
        testpy --> tetris
        testpy --> demo["demo/tetris.gif"]
    end
    
    subgraph "Core Components"
        dqn["DeepQNetwork<br/>src/deep_q_network.py"]
        tetris["Tetris<br/>src/tetris.py"]
        model["Trained Model<br/>trained_models/tetris"]
    end
    
    dqn -.-> model
    model -.-> dqn
    
    tetris --> states["Game States"]
    states --> dqn
    dqn --> actions["Actions"]
    actions --> tetris
```

Sources: [README.md:16-17](), [README.md:21]()

## Component Interaction Flow

The following diagram shows how the components interact during training and testing phases:

**Training and Testing Workflow**
```mermaid
sequenceDiagram
    participant train as "train.py"
    participant test as "test.py"
    participant dqn as "DeepQNetwork"
    participant tetris as "Tetris"
    participant model as "trained_models/tetris"
    
    Note over train,model: Training Phase
    train->>dqn: "Initialize network"
    train->>tetris: "Initialize game environment"
    
    loop "Training Episodes"
        train->>tetris: "get_next_states()"
        tetris->>train: "possible_states[]"
        train->>dqn: "forward(state_features)"
        dqn->>train: "q_values"
        train->>tetris: "step(action)"
        tetris->>train: "reward, done, score"
        train->>dqn: "update_weights()"
    end
    
    train->>model: "torch.save(model.state_dict())"
    
    Note over test,model: Testing Phase
    test->>model: "torch.load()"
    test->>dqn: "load_state_dict()"
    test->>tetris: "Initialize game"
    
    loop "Game Demonstration"
        test->>tetris: "get_next_states()"
        tetris->>test: "possible_states[]"
        test->>dqn: "forward(state_features)"
        dqn->>test: "q_values"
        test->>tetris: "step(best_action)"
        tetris->>test: "new_state, score"
    end
```

Sources: [README.md:16-17]()

## DeepQNetwork Component

The `DeepQNetwork` class in [src/deep_q_network.py]() implements the neural network architecture for Q-value approximation. This component:

- Processes 4-dimensional state feature vectors (lines cleared, holes, bumpiness, height)
- Uses a 3-layer fully connected architecture with ReLU activations
- Outputs Q-values for action selection during both training and inference

The network architecture and training algorithms are detailed in [Deep Q-Network Architecture](#2.1).

## Tetris Environment Component

The `Tetris` class in [src/tetris.py]() provides the game environment interface required for reinforcement learning. This component:

- Maintains game state including the 20x10 game board and current piece
- Generates all possible next states for a given game configuration
- Calculates state properties (lines cleared, holes, bumpiness, height) used as neural network input
- Executes actions and returns rewards for the learning algorithm

Complete game mechanics and state management are documented in [Tetris Game Environment](#2.2).

## Trained Model Component

The serialized model at [trained_models/tetris]() contains the learned parameters from the training process. This component:

- Stores the neural network weights as a PyTorch state dictionary
- Represents the learned Tetris-playing policy
- Can be loaded for evaluation, testing, or further training

Model structure and usage patterns are covered in [Trained Model](#2.3).

## Component Dependencies

The components have the following dependency relationships:

**Component Dependency Graph**
```mermaid
graph TB
    pytorch["PyTorch Framework"]
    numpy["NumPy"]
    
    dqn["DeepQNetwork"] --> pytorch
    dqn --> numpy
    
    tetris["Tetris"] --> numpy
    
    model["trained_models/tetris"] --> pytorch
    model --> dqn
    
    trainpy["train.py"] --> dqn
    trainpy --> tetris
    trainpy --> model
    
    testpy["test.py"] --> dqn
    testpy --> tetris
    testpy --> model
    
    subgraph "External Dependencies"
        pytorch
        numpy
    end
    
    subgraph "Core Components"
        dqn
        tetris
        model
    end
    
    subgraph "Scripts"
        trainpy
        testpy
    end
```

Sources: [README.md:25-30]()

---

