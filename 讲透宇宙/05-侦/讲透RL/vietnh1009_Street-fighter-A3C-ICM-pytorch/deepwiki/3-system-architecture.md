<!-- source: DeepWiki mcp.deepwiki.com · repo vietnh1009/Street-fighter-A3C-ICM-pytorch · page 3 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)
- [src/model.py](src/model.py)

</details>



## Purpose and Scope

This document describes the high-level architecture of the Street Fighter A3C-ICM reinforcement learning system. It covers the core algorithmic components, multi-process training paradigm, neural network architectures, and environment integration patterns. For detailed implementation of individual components, see [Core Components](#4). For usage instructions, see [Usage Guide](#5).

## High-Level Architecture Overview

The system implements a distributed reinforcement learning architecture combining Asynchronous Advantage Actor-Critic (A3C) with an Intrinsic Curiosity Module (ICM). The architecture consists of three main layers: the application layer (`train.py`, `test.py`), the algorithm layer (`src/model.py`, `src/process.py`, `src/optimizer.py`), and the environment layer (`src/env.py`, MAMEToolkit integration).

### System Components Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        TrainPy["train.py"]
        TestPy["test.py"]
    end
    
    subgraph "Algorithm Layer"
        ProcessPy["src/process.py<br/>local_train()"]
        ModelPy["src/model.py<br/>ActorCritic<br/>IntrinsicCuriosityModule"]
        OptimizerPy["src/optimizer.py<br/>GlobalAdam"]
    end
    
    subgraph "Environment Layer"
        EnvPy["src/env.py<br/>StreetFighterEnv<br/>process_frame()"]
        MAMEToolkit["MAMEToolkit.sf_environment<br/>Environment"]
    end
    
    subgraph "Shared Memory"
        GlobalModels["Global ActorCritic<br/>Global ICM<br/>Shared Parameters"]
    end
    
    TrainPy --> ProcessPy
    TrainPy --> ModelPy
    TrainPy --> OptimizerPy
    TestPy --> ModelPy
    TestPy --> EnvPy
    
    ProcessPy --> ModelPy
    ProcessPy --> OptimizerPy
    ProcessPy --> EnvPy
    ProcessPy --> GlobalModels
    
    EnvPy --> MAMEToolkit
    
    OptimizerPy --> GlobalModels
    ModelPy --> GlobalModels
```

Sources: [README.md:1-51](), [src/model.py:1-83](), [src/env.py:1-82]()

## Asynchronous Training Architecture

The system employs a multi-process asynchronous training paradigm where multiple worker processes (`local_train` functions) interact with separate environment instances while sharing global neural network parameters through shared memory.

### Multi-Process Training Flow

```mermaid
graph TD
    subgraph "train.py Main Process"
        MainProcess["mp.Process() spawning<br/>Multiple Workers"]
        GlobalActor["Global ActorCritic<br/>share_memory()"]
        GlobalICM["Global ICM<br/>share_memory()"]
        GlobalOptim["GlobalAdam<br/>Shared Parameters"]
    end
    
    subgraph "Worker Process 1"
        LocalTrain1["local_train(index=0)"]
        LocalActor1["Local ActorCritic<br/>load_state_dict()"]
        LocalICM1["Local ICM<br/>load_state_dict()"]
        Env1["StreetFighterEnv(index=0)"]
    end
    
    subgraph "Worker Process N"
        LocalTrainN["local_train(index=N)"]
        LocalActorN["Local ActorCritic<br/>load_state_dict()"]
        LocalICMN["Local ICM<br/>load_state_dict()"]
        EnvN["StreetFighterEnv(index=N)"]
    end
    
    MainProcess --> LocalTrain1
    MainProcess --> LocalTrainN
    
    GlobalActor --> LocalActor1
    GlobalActor --> LocalActorN
    GlobalICM --> LocalICM1
    GlobalICM --> LocalICMN
    
    LocalTrain1 --> Env1
    LocalTrainN --> EnvN
    
    LocalActor1 --> GlobalOptim
    LocalActorN --> GlobalOptim
    LocalICM1 --> GlobalOptim
    LocalICMN --> GlobalOptim
    
    GlobalOptim --> GlobalActor
    GlobalOptim --> GlobalICM
```

Sources: [src/process.py]() (referenced in training context), [src/optimizer.py:1-83]()

## Neural Network Architecture

The system uses two primary neural network architectures: `ActorCritic` for policy and value estimation, and `IntrinsicCuriosityModule` for curiosity-driven exploration. Both networks share a common convolutional feature extractor `BaseConv`.

### Neural Network Component Structure

```mermaid
graph TD
    subgraph "BaseConv Feature Extractor"
        Conv1["Conv2d(num_inputs, 64, 3, stride=2)"]
        Conv2["Conv2d(64, 64, 3, stride=2)"]
        Conv3["Conv2d(64, 64, 3, stride=2)"]
        Conv4["Conv2d(64, 64, 3, stride=2)"]
        Conv5["Conv2d(64, 64, 3, stride=2)"]
        
        Conv1 --> Conv2
        Conv2 --> Conv3
        Conv3 --> Conv4
        Conv4 --> Conv5
    end
    
    subgraph "ActorCritic Architecture"
        ACConv["BaseConv(num_inputs)"]
        LSTM["LSTMCell(64*6*6, 1024)"]
        ActorLinear["Linear(1024, num_actions)"]
        CriticLinear["Linear(1024, 1)"]
        
        ACConv --> LSTM
        LSTM --> ActorLinear
        LSTM --> CriticLinear
    end
    
    subgraph "IntrinsicCuriosityModule Architecture"
        ICMConv["BaseConv(num_inputs)"]
        InverseNet["Sequential(<br/>Linear(feature_size*2, 1024),<br/>LeakyReLU(),<br/>Linear(1024, num_actions))"]
        ForwardNet["Sequential(<br/>Linear(feature_size+num_actions, 1024),<br/>LeakyReLU(),<br/>Linear(1024, feature_size))"]
        
        ICMConv --> InverseNet
        ICMConv --> ForwardNet
    end
```

Sources: [src/model.py:8-25](), [src/model.py:27-50](), [src/model.py:52-83]()

## Environment Integration

The `StreetFighterEnv` class provides a standardized interface to the MAMEToolkit Street Fighter environment, handling frame processing, action mapping, and reward calculation.

### Environment Processing Pipeline

| Component | Function | Input | Output |
|-----------|----------|--------|--------|
| `StreetFighterEnv.step()` | Action execution | action (int 0-89) | frames, reward, done flags |
| `process_frame()` | Frame preprocessing | RGB frame (384x224) | Grayscale frame (1x168x168) |
| `Monitor.record()` | Video recording | RGB frame array | Recorded video file |
| Action mapping | Convert flat action space | action // 10, action % 10 | move_action, attack_action |

The environment processes actions by decomposing the flat action space (0-89) into movement and attack components using integer division and modulo operations [src/env.py:45-47]().

Sources: [src/env.py:34-82](), [src/env.py:25-32](), [src/env.py:11-23]()

## Data Flow and Component Interactions

The system implements a continuous learning loop where each worker process collects experience from its environment, computes gradients using both A3C and ICM losses, and updates the shared global parameters.

### Training Data Flow

```mermaid
sequenceDiagram
    participant Worker as "local_train()"
    participant LocalNet as "Local Networks"
    participant Env as "StreetFighterEnv"
    participant GlobalNet as "Global Networks"
    participant Optimizer as "GlobalAdam"
    
    loop Training Episode
        Worker->>LocalNet: "Load global parameters<br/>load_state_dict()"
        Worker->>Env: "step(action)"
        Env-->>Worker: "frames, reward, done"
        Worker->>Worker: "Collect experience batch"
        Worker->>LocalNet: "Compute A3C loss<br/>actor_loss + critic_loss"
        Worker->>LocalNet: "Compute ICM loss<br/>inverse_loss + forward_loss"
        Worker->>Optimizer: "Update global parameters<br/>optimizer.step()"
        Optimizer->>GlobalNet: "Apply gradients to<br/>shared_memory parameters"
    end
```

### State Processing and Action Flow

The system processes visual input through several transformation stages:

1. **Frame Capture**: MAMEToolkit captures RGB frames (384x224x3)
2. **Preprocessing**: `process_frame()` converts to grayscale and resizes to (168x168)
3. **Feature Extraction**: `BaseConv` processes frames through 5 convolutional layers
4. **Policy Generation**: `ActorCritic.forward()` outputs action probabilities and state values
5. **Action Execution**: Actions are mapped to movement/attack combinations and executed

Sources: [src/env.py:44-62](), [src/env.py:25-32](), [src/model.py:46-49]()

## Memory Management and Optimization

The system uses PyTorch's shared memory capabilities to enable parameter sharing across processes. The `GlobalAdam` optimizer maintains shared state dictionaries that are accessible to all worker processes, enabling asynchronous gradient updates without explicit synchronization.

Key architectural decisions include:
- **Shared Memory Models**: Global networks use `share_memory()` to enable multi-process access
- **Local Model Copies**: Each worker maintains local copies for gradient computation
- **Asynchronous Updates**: No explicit locks or barriers, relying on atomic parameter updates
- **Experience Batching**: Workers collect experience batches before computing gradients

Sources: [src/optimizer.py]() (referenced in context), [src/model.py:36-45](), [src/model.py:69-75]()

---

