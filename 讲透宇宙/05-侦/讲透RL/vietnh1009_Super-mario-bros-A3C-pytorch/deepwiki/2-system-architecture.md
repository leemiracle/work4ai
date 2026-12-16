<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Super-mario-bros-A3C-pytorch · page 2 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the overall architecture of the Super Mario Bros A3C reinforcement learning system and explains how the main components interact to implement asynchronous advantage actor-critic training. The architecture consists of core A3C training components, neural network models, environment wrappers, and output systems that work together to train an agent to play Super Mario Bros.

For detailed information about the neural network implementation, see [Neural Network Model](#2.1). For environment setup and custom wrappers, see [Environment System](#2.2). For training and testing workflows, see [Training and Testing](#3).

## High-Level System Components

The system implements the A3C algorithm through several key architectural components that enable asynchronous training with multiple workers sharing a global model.

### Core A3C Training Architecture

```mermaid
graph TB
    subgraph "Entry Points"
        train.py["train.py<br/>Main Training Script"]
        test.py["test.py<br/>Model Testing Script"]
    end
    
    subgraph "Core Implementation"
        model.py["src/model.py<br/>ActorCritic Class"]
        env.py["src/env.py<br/>Environment Setup"]
    end
    
    subgraph "Runtime Components"
        GlobalModel["Global Shared Model<br/>torch.multiprocessing"]
        Workers["Multiple Worker Processes<br/>Parallel Training"]
        Environment["Super Mario Environment<br/>gym_super_mario_bros"]
    end
    
    subgraph "Outputs"
        ModelWeights["Trained Model Weights<br/>.pth files"]
        Videos["Training Videos<br/>.mp4 files"]
        Demos["Demo Videos<br/>.gif files"]
    end
    
    train.py --> model.py
    train.py --> env.py
    train.py --> GlobalModel
    train.py --> Workers
    
    test.py --> model.py
    test.py --> env.py
    test.py --> ModelWeights
    
    model.py --> GlobalModel
    env.py --> Environment
    Workers --> GlobalModel
    Workers --> Environment
    
    train.py --> Videos
    test.py --> Demos
    GlobalModel --> ModelWeights
```

**Sources:** [README.md:1-67]()

### A3C Component Interaction

The A3C architecture implements asynchronous training through multiple worker processes that share a global model, each exploring the environment independently while contributing to shared learning.

```mermaid
graph LR
    subgraph "Worker Process Flow"
        WorkerInit["Worker Initialization<br/>process_frame, CustomReward"]
        LocalModel["Local ActorCritic<br/>Copy of Global Model"]
        EnvStep["Environment Step<br/>gym_super_mario_bros"]
        GradientCalc["Gradient Calculation<br/>Actor-Critic Loss"]
        GlobalUpdate["Global Model Update<br/>Shared Parameters"]
    end
    
    subgraph "Shared Resources"
        GlobalActorCritic["Global ActorCritic Model<br/>Shared Across Workers"]
        SharedOptimizer["Global Optimizer<br/>Parameter Updates"]
    end
    
    WorkerInit --> LocalModel
    LocalModel --> EnvStep
    EnvStep --> GradientCalc
    GradientCalc --> GlobalUpdate
    GlobalUpdate --> GlobalActorCritic
    GlobalActorCritic --> SharedOptimizer
    SharedOptimizer --> LocalModel
```

**Sources:** [README.md:44-45]()

## Neural Network Architecture Integration

The system integrates convolutional neural networks for visual processing with LSTM networks for temporal sequence modeling, implementing both actor and critic components within a unified architecture.

### ActorCritic Model Data Flow

```mermaid
graph TD
    subgraph "Input Processing Pipeline"
        GameFrame["Game Frame Input<br/>84x84 Grayscale"]
        Conv2D["4x Conv2D Layers<br/>Feature Extraction"]
        Flatten["Flattened Features<br/>Tensor Reshape"]
    end
    
    subgraph "Temporal Processing"
        LSTMCell["LSTM Cell<br/>Sequential Memory"]
        HiddenState["Hidden State (hx)<br/>Previous Memory"]
        CellState["Cell State (cx)<br/>Long-term Memory"]
    end
    
    subgraph "Output Heads"
        ActorLinear["Actor Linear Layer<br/>Action Probabilities"]
        CriticLinear["Critic Linear Layer<br/>State Value Estimation"]
    end
    
    GameFrame --> Conv2D
    Conv2D --> Flatten
    Flatten --> LSTMCell
    HiddenState --> LSTMCell
    CellState --> LSTMCell
    
    LSTMCell --> ActorLinear
    LSTMCell --> CriticLinear
    LSTMCell --> HiddenState
    LSTMCell --> CellState
```

**Sources:** [README.md:38-42]()

## Environment Processing Pipeline

The environment system wraps the base Super Mario Bros environment with custom components for reward shaping, frame processing, and video recording.

### Environment Wrapper Chain

```mermaid
graph TB
    subgraph "Base Environment"
        MarioEnv["gym_super_mario_bros<br/>Base Game Environment"]
        JoypadSpace["JoypadSpace<br/>Action Space Mapping"]
    end
    
    subgraph "Custom Wrappers"
        CustomReward["CustomReward<br/>Reward Shaping Logic"]
        CustomSkipFrame["CustomSkipFrame<br/>Frame Skip Implementation"]
        Monitor["Monitor<br/>Video Recording"]
    end
    
    subgraph "Frame Processing"
        ProcessFrame["process_frame Function<br/>Grayscale + Resize"]
        FrameStack["Frame Stacking<br/>Temporal Context"]
    end
    
    MarioEnv --> JoypadSpace
    JoypadSpace --> CustomReward
    CustomReward --> CustomSkipFrame
    CustomSkipFrame --> Monitor
    Monitor --> ProcessFrame
    ProcessFrame --> FrameStack
```

**Sources:** [README.md:31]()

## Training and Testing Workflows

The system provides separate entry points for training new models and testing existing ones, with different data flows and output generation.

| Component | Training Mode | Testing Mode |
|-----------|---------------|--------------|
| **Entry Script** | `train.py` | `test.py` |
| **Model Usage** | Creates and updates global model | Loads pre-trained weights |
| **Worker Processes** | Multiple asynchronous workers | Single process evaluation |
| **Environment** | Full training environment with wrappers | Same environment setup |
| **Output Generation** | Training videos (`.mp4`) | Demo videos (`.gif`) |
| **Model Persistence** | Saves final model weights | Loads existing weights |

### Asynchronous Training Flow

```mermaid
sequenceDiagram
    participant Main as "train.py"
    participant Global as "Global ActorCritic"
    participant Worker1 as "Worker Process 1"
    participant Worker2 as "Worker Process N"
    participant Env as "Mario Environment"
    
    Main->>Global: "Initialize Shared Model"
    Main->>Worker1: "Spawn Worker Process"
    Main->>Worker2: "Spawn Worker Process"
    
    par Asynchronous Training
        Worker1->>Env: "Reset Environment"
        Worker1->>Env: "Take Action"
        Env->>Worker1: "Return State, Reward"
        Worker1->>Worker1: "Calculate A3C Loss"
        Worker1->>Global: "Update Shared Parameters"
    and
        Worker2->>Env: "Reset Environment" 
        Worker2->>Env: "Take Action"
        Env->>Worker2: "Return State, Reward"
        Worker2->>Worker2: "Calculate A3C Loss"
        Worker2->>Global: "Update Shared Parameters"
    end
    
    Main->>Main: "Save Training Videos"
    Main->>Global: "Save Final Model Weights"
```

**Sources:** [README.md:50-51]()

## File Structure and Component Mapping

The codebase organizes components into a clear structure that separates core algorithm implementation from environment setup and entry points.

| File Path | Component Type | Primary Classes/Functions |
|-----------|----------------|---------------------------|
| `train.py` | Training Entry Point | Main training loop, worker spawning |
| `test.py` | Testing Entry Point | Model evaluation, demo generation |
| `src/model.py` | Neural Network | `ActorCritic` class implementation |
| `src/env.py` | Environment Setup | `create_train_env`, `CustomReward`, `CustomSkipFrame` |
| `demo/` | Demonstration Outputs | Generated `.gif` demo videos |
| Various `.mp4` files | Training Outputs | Generated training session videos |

**Sources:** [README.md:1-67]()

---

