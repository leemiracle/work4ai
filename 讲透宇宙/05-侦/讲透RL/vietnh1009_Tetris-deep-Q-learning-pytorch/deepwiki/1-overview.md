<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Tetris-deep-Q-learning-pytorch · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [demo/tetris.gif](demo/tetris.gif)

</details>



## Purpose and Scope

This document provides a high-level introduction to the Tetris Deep Q-Learning repository, a reinforcement learning system that trains an AI agent to play Tetris using Deep Q-Network (DQN) algorithms. The overview covers the system's architecture, core components, and their relationships.

For detailed information about individual components, see [Core Components](#2). For usage instructions, see [Usage Guide](#3). For demonstration results, see [Demo and Results](#4).

## System Description

The Tetris Deep Q-Learning system is a reinforcement learning implementation that uses neural networks to learn optimal Tetris gameplay strategies. The system employs a Deep Q-Network to approximate Q-values for different game states and actions, enabling the AI agent to make strategic decisions about piece placement.

The system consists of two main operational modes:
- **Training Mode**: Learns Tetris gameplay through trial-and-error interaction with the game environment
- **Testing Mode**: Demonstrates learned gameplay using a pre-trained model

## High-Level Architecture

**System Architecture Overview**

```mermaid
graph TB
    subgraph "Entry Points"
        TrainScript["train.py"]
        TestScript["test.py"]
    end
    
    subgraph "AI Components"
        DQN["DeepQNetwork"]
        TrainedModel["trained_models/tetris"]
    end
    
    subgraph "Game Environment"
        TetrisEnv["Tetris"]
        GameState["Game State Properties"]
    end
    
    subgraph "Output"
        TensorBoard["TensorBoard Logs"]
        DemoVideo["demo/tetris.gif"]
    end
    
    TrainScript --> DQN
    TrainScript --> TetrisEnv
    TrainScript --> TrainedModel
    TrainScript --> TensorBoard
    
    TestScript --> TrainedModel
    TestScript --> TetrisEnv
    TestScript --> DemoVideo
    
    DQN --> GameState
    TetrisEnv --> GameState
```

Sources: [README.md:1-31]()

## Core Components

**Component-to-File Mapping**

```mermaid
graph LR
    subgraph "Python Scripts"
        TrainPy["train.py<br/>Training orchestration"]
        TestPy["test.py<br/>Model evaluation"]
    end
    
    subgraph "Source Code"
        DQNPy["src/deep_q_network.py<br/>DeepQNetwork class"]
        TetrisPy["src/tetris.py<br/>Tetris class"]
    end
    
    subgraph "Model Assets"
        ModelFile["trained_models/tetris<br/>Serialized PyTorch model"]
        DemoFile["demo/tetris.gif<br/>Gameplay demonstration"]
    end
    
    TrainPy --> DQNPy
    TrainPy --> TetrisPy
    TrainPy --> ModelFile
    
    TestPy --> ModelFile
    TestPy --> TetrisPy
    TestPy --> DemoFile
```

Sources: [README.md:16-21]()

### Neural Network Architecture

The `DeepQNetwork` class implements a three-layer fully connected neural network that processes game state features and outputs Q-values for action selection. The network architecture processes 4-dimensional state vectors representing game properties like lines cleared, holes, bumpiness, and height.

### Game Environment

The `Tetris` class provides a complete Tetris game implementation with methods for piece placement, line clearing, and state property calculation. It serves as the environment for the reinforcement learning agent.

### Model Persistence

The trained model is serialized as a PyTorch checkpoint in the `trained_models/tetris` file, containing the learned network weights and optimization state.

## File Organization

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Training Script | `train.py` | Orchestrates the training process |
| Testing Script | `test.py` | Evaluates trained models |
| Neural Network | `src/deep_q_network.py` | DQN implementation |
| Game Environment | `src/tetris.py` | Tetris game mechanics |
| Trained Model | `trained_models/tetris` | Serialized model weights |
| Demo Output | `demo/tetris.gif` | Visual demonstration |

Sources: [README.md:16-21]()

## Usage Workflow

**Training and Testing Workflow**

```mermaid
sequenceDiagram
    participant User
    participant TrainScript as "train.py"
    participant TestScript as "test.py"
    participant DQN as "DeepQNetwork"
    participant Tetris as "Tetris Environment"
    participant Model as "trained_models/tetris"
    
    Note over User,Model: Training Phase
    User->>TrainScript: "python train.py"
    TrainScript->>DQN: "Initialize network"
    TrainScript->>Tetris: "Initialize game"
    
    loop Training Episodes
        TrainScript->>Tetris: "Get game state"
        TrainScript->>DQN: "Predict Q-values"
        TrainScript->>Tetris: "Execute action"
        TrainScript->>DQN: "Update weights"
    end
    
    TrainScript->>Model: "Save trained model"
    
    Note over User,Model: Testing Phase
    User->>TestScript: "python test.py"
    TestScript->>Model: "Load trained model"
    TestScript->>Tetris: "Initialize game"
    
    loop Gameplay Demo
        TestScript->>Tetris: "Get game state"
        TestScript->>Model: "Predict best action"
        TestScript->>Tetris: "Execute action"
    end
```

Sources: [README.md:15-17]()

## System Requirements

The system requires Python 3.6 and the following dependencies:
- `pytorch` - Deep learning framework
- `numpy` - Numerical computations
- `PIL` - Image processing
- `cv2` - Computer vision operations
- `matplotlib` - Visualization

Sources: [README.md:23-31]()

## Next Steps

This overview provides the foundational understanding of the Tetris Deep Q-Learning system. For detailed implementation information, refer to:
- [Core Components](#2) for in-depth component documentation
- [Usage Guide](#3) for training and testing procedures
- [Demo and Results](#4) for performance analysis

---

