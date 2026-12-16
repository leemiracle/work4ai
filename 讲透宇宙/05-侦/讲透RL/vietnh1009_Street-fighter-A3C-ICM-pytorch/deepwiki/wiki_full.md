# Page: Overview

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

# Page: Quick Start

# Quick Start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This page provides immediate setup instructions and basic usage examples for training and testing the Street Fighter A3C-ICM reinforcement learning agent. The guide covers the minimal steps needed to get the system running, from installation to model evaluation.

For detailed system architecture information, see [System Architecture](#3). For comprehensive parameter configuration, see [Usage Guide](#5).

## Prerequisites

The system requires the following dependencies to be installed:

| Dependency | Version | Purpose |
|------------|---------|---------|
| Python | 3.6 | Runtime environment |
| PyTorch | Latest | Deep learning framework |
| OpenCV (cv2) | Latest | Image processing |
| NumPy | Latest | Numerical computations |
| MAMEToolkit | Latest | Street Fighter emulation |

**Important Legal Notice**: As stated in MAMEToolkit documentation, the game ROM is not provided. Users must legally acquire the Street Fighter ROM for emulation.

Sources: [README.md:42-50]()

## Basic Workflow

The system follows a straightforward train-test workflow:

```mermaid
graph LR
    A["Setup Environment"] --> B["python train.py"]
    B --> C["Model Training"]
    C --> D["Save Checkpoints"]
    D --> E["python test.py"]
    E --> F["Model Evaluation"]
    F --> G["Video Output"]
    
    H["Street Fighter ROM"] --> A
    I["MAMEToolkit"] --> A
    
    C --> J["tensorboard/"]
    D --> K["trained_models/"]
    G --> L["output/video.mp4"]
```

Sources: [README.md:32-40](), [train.py:39-70](), [test.py:24-63]()

## Training Your Model

### Basic Training Command

To start training with default parameters:

```bash
python train.py
```

This command initializes the A3C-ICM training process with the following default configuration:

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `--lr` | 1e-4 | Learning rate |
| `--num_processes` | 3 | Number of parallel A3C workers |
| `--num_global_steps` | 1e8 | Total training steps |
| `--save_interval` | 500 | Steps between model saves |

Sources: [train.py:17-36]()

### Training Process Flow

```mermaid
graph TD
    A["train.py"] --> B["get_args()"]
    B --> C["train(opt)"]
    C --> D["ActorCritic(num_inputs=3, num_actions=90)"]
    C --> E["IntrinsicCuriosityModule(num_inputs=3, num_actions=90)"]
    C --> F["GlobalAdam optimizer"]
    C --> G["Spawn num_processes workers"]
    G --> H["local_train process 0"]
    G --> I["local_train process 1"]
    G --> J["local_train process N"]
    
    H --> K["tensorboard logging"]
    I --> L["shared memory updates"]
    J --> L
    L --> M["trained_models/a3c_street_fighter"]
```

Sources: [train.py:39-70]()

### Key Training Parameters

Advanced users can customize training with additional parameters:

```bash
python train.py --lr 2e-4 --num_processes 6 --eta 0.3 --beta 0.15
```

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `--eta` | Intrinsic reward coefficient | 0.1-0.5 |
| `--beta` | Curiosity loss coefficient | 0.1-0.3 |
| `--gamma` | Discount factor | 0.9-0.99 |
| `--lambda_` | A3C loss coefficient | 0.1-1.0 |

Sources: [train.py:20-31]()

## Testing Your Trained Model

### Basic Testing Command

To evaluate a trained model:

```bash
python test.py
```

This loads the trained model and runs evaluation with video recording enabled.

### Testing Process Flow

```mermaid
graph TD
    A["test.py"] --> B["get_args()"]
    B --> C["test(opt)"]
    C --> D["create_train_env(1, video_path)"]
    C --> E["ActorCritic(num_states, num_actions)"]
    E --> F["load_state_dict()"]
    F --> G["model.eval()"]
    G --> H["Episode Loop"]
    H --> I["model(state, h_0, c_0)"]
    I --> J["F.softmax(logits, dim=1)"]
    J --> K["torch.argmax(policy).item()"]
    K --> L["env.step(action)"]
    L --> M["Video Recording"]
    M --> N["output/video.mp4"]
    
    O["trained_models/a3c_street_fighter"] --> F
```

Sources: [test.py:24-63]()

### Testing Parameters

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `--saved_path` | "trained_models" | Directory containing trained models |
| `--output_path` | "output" | Directory for video output |

Sources: [test.py:15-21]()

## Expected Outputs

### Training Outputs

During training, the system generates several artifacts:

```mermaid
graph LR
    A["Training Process"] --> B["tensorboard/a3c_icm_street_fighter/"]
    A --> C["trained_models/a3c_street_fighter"]
    
    B --> D["Training Metrics"]
    B --> E["Loss Curves"]
    B --> F["Reward Plots"]
    
    C --> G["Model Checkpoints"]
    C --> H["Network Weights"]
```

- **TensorBoard logs**: Located in `tensorboard/a3c_icm_street_fighter/` for monitoring training progress
- **Model checkpoints**: Saved in `trained_models/a3c_street_fighter` at regular intervals

Sources: [train.py:32-33](), [train.py:41-45]()

### Testing Outputs

Testing produces a video demonstration of the trained agent:

- **Video file**: `output/video.mp4` showing the agent playing Street Fighter
- **Console output**: Game status and episode completion messages

Sources: [test.py:19](), [test.py:26](), [test.py:58]()

## Common Issues and Solutions

### CUDA Configuration

The system automatically detects CUDA availability:

```python
# From test.py lines 28-33
if torch.cuda.is_available():
    model.load_state_dict(torch.load("{}/a3c_street_fighter".format(opt.saved_path)))
    model.cuda()
else:
    model.load_state_dict(torch.load("{}/a3c_street_fighter".format(opt.saved_path),
                                     map_location=lambda storage, loc: storage))
```

### Thread Configuration

Both training and testing scripts set `OMP_NUM_THREADS=1` to optimize multiprocessing performance:

```python
# From train.py and test.py line 7
os.environ['OMP_NUM_THREADS'] = '1'
```

Sources: [test.py:28-33](), [train.py:7](), [test.py:7]()

---

# Page: System Architecture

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/env.py](src/env.py)
- [src/model.py](src/model.py)
- [src/optimizer.py](src/optimizer.py)
- [src/process.py](src/process.py)

</details>



This page provides an overview of the major system components that implement the A3C-ICM reinforcement learning agent for Street Fighter. The core components include neural network models, environment interfaces, training processes, and shared memory optimization systems that work together to enable asynchronous multi-process learning.

For detailed implementation of individual components, see [Neural Network Models](#4.1), [Environment Interface](#4.2), [Training Process](#4.3), and [Shared Memory Optimization](#4.4). For usage instructions, see [Usage Guide](#5).

## Component Architecture Overview

The system consists of four primary component categories that interact through well-defined interfaces:

### Component Relationship Diagram
```mermaid
graph TB
    subgraph "Neural Network Models"
        BaseConv["BaseConv<br/>Feature Extractor"]
        ActorCritic["ActorCritic<br/>A3C Network"]
        ICM["IntrinsicCuriosityModule<br/>ICM Network"]
    end
    
    subgraph "Environment Interface"
        StreetFighterEnv["StreetFighterEnv<br/>Game Interface"]
        Monitor["Monitor<br/>Video Recording"]
        process_frame["process_frame()<br/>Frame Processing"]
        create_train_env["create_train_env()<br/>Environment Factory"]
    end
    
    subgraph "Training Process"
        local_train["local_train()<br/>A3C Worker Loop"]
        loss_computation["Loss Computation<br/>A3C + ICM"]
        gradient_update["Gradient Updates<br/>Parameter Sync"]
    end
    
    subgraph "Shared Memory System"
        GlobalAdam["GlobalAdam<br/>Shared Optimizer"]
        shared_parameters["Shared Parameters<br/>Model Weights"]
        memory_management["Memory Management<br/>Multi-process Sync"]
    end
    
    BaseConv --> ActorCritic
    BaseConv --> ICM
    create_train_env --> StreetFighterEnv
    StreetFighterEnv --> Monitor
    process_frame --> StreetFighterEnv
    
    local_train --> ActorCritic
    local_train --> ICM
    local_train --> StreetFighterEnv
    loss_computation --> local_train
    gradient_update --> local_train
    
    GlobalAdam --> shared_parameters
    shared_parameters --> memory_management
    gradient_update --> GlobalAdam
    
    ActorCritic --> shared_parameters
    ICM --> shared_parameters
```

Sources: [src/model.py:8-83](), [src/env.py:11-82](), [src/process.py:15-158](), [src/optimizer.py:9-56]()

## Neural Network Architecture

The neural network components implement the core A3C-ICM algorithms through three primary classes:

### Neural Network Component Structure
```mermaid
graph TB
    subgraph "BaseConv Feature Extractor"
        conv_input["Input: (batch, 3, 168, 168)"]
        conv_layers["5 Conv2d Layers<br/>64 filters each<br/>stride=2, padding=1"]
        conv_output["Output: (batch, 64, 6, 6)"]
    end
    
    subgraph "ActorCritic Network"
        ac_conv["BaseConv Instance"]
        lstm_cell["LSTMCell<br/>input: 64*6*6=2304<br/>hidden: 1024"]
        actor_linear["Linear Layer<br/>1024 → num_actions"]
        critic_linear["Linear Layer<br/>1024 → 1"]
    end
    
    subgraph "IntrinsicCuriosityModule"
        icm_conv["BaseConv Instance"]
        inverse_net["Inverse Network<br/>feature_size*2 → 1024 → num_actions"]
        forward_net["Forward Network<br/>feature_size+num_actions → 1024 → feature_size"]
    end
    
    conv_input --> conv_layers
    conv_layers --> conv_output
    
    ac_conv --> lstm_cell
    lstm_cell --> actor_linear
    lstm_cell --> critic_linear
    
    icm_conv --> inverse_net
    icm_conv --> forward_net
    
    conv_output -.-> ac_conv
    conv_output -.-> icm_conv
```

**Key Components:**
- `BaseConv`: Shared convolutional feature extractor with 5 layers reducing 168×168 frames to 64×6×6 features
- `ActorCritic`: A3C network with LSTM for temporal modeling, separate actor and critic heads
- `IntrinsicCuriosityModule`: ICM implementation with inverse and forward models for curiosity-driven exploration

Sources: [src/model.py:8-25](), [src/model.py:27-50](), [src/model.py:52-83]()

## Environment Interface System

The environment interface manages game interaction, frame processing, and video recording:

### Environment Interface Data Flow
```mermaid
graph LR
    subgraph "Environment Creation"
        create_train_env --> StreetFighterEnv
        create_train_env --> Monitor
    end
    
    subgraph "Game Interaction"
        step_method["step(action)"]
        reset_method["reset(round_done, stage_done, game_done)"]
        MAMEToolkit["MAMEToolkit.Environment"]
    end
    
    subgraph "Frame Processing"
        raw_frames["Raw RGB Frames<br/>384x224"]
        process_frame_func["process_frame()<br/>RGB→Gray→Resize→Normalize"]
        processed_frames["Processed Frames<br/>1x168x168"]
    end
    
    subgraph "Video Recording"
        Monitor_record["Monitor.record()"]
        ffmpeg_pipe["FFmpeg Pipeline<br/>rawvideo → mpeg4"]
        output_video["Output Video File"]
    end
    
    StreetFighterEnv --> step_method
    StreetFighterEnv --> reset_method
    step_method --> MAMEToolkit
    reset_method --> MAMEToolkit
    
    MAMEToolkit --> raw_frames
    raw_frames --> process_frame_func
    process_frame_func --> processed_frames
    
    raw_frames --> Monitor_record
    Monitor_record --> ffmpeg_pipe
    ffmpeg_pipe --> output_video
```

**Key Functions:**
- `create_train_env()`: Factory function returning environment, input dimensions (3), and action space (90)
- `StreetFighterEnv.step()`: Executes action, returns processed frames, rewards, and game state flags
- `process_frame()`: Converts RGB to grayscale, resizes to 168×168, normalizes to [0,1]
- `Monitor`: Records gameplay videos using FFmpeg pipeline

Sources: [src/env.py:34-82](), [src/env.py:25-32](), [src/env.py:11-23](), [src/env.py:73-82]()

## Training Process Components

The training process implements the A3C-ICM algorithm through the `local_train` function:

### Training Process Flow
```mermaid
graph TB
    subgraph "Initialization"
        local_train_start["local_train(index, opt, global_model, global_icm, optimizer)"]
        create_local_models["Create Local Models<br/>ActorCritic + ICM"]
        sync_weights["Sync from Global Models"]
    end
    
    subgraph "Episode Loop"
        reset_lstm["Reset LSTM States<br/>h_0, c_0 = zeros(1024)"]
        collect_experience["Collect Experience<br/>num_local_steps"]
        compute_losses["Compute Losses<br/>A3C + ICM"]
        update_global["Update Global Parameters"]
    end
    
    subgraph "Experience Collection"
        forward_pass["Forward Pass<br/>ActorCritic + ICM"]
        action_sampling["Sample Action<br/>Categorical(policy)"]
        env_step["Environment Step"]
        intrinsic_reward["Compute Intrinsic Reward<br/>η * forward_loss"]
    end
    
    subgraph "Loss Computation"
        actor_loss["Actor Loss<br/>-log_policy * GAE"]
        critic_loss["Critic Loss<br/>(R - value)² / 2"]
        entropy_loss["Entropy Loss<br/>-(policy * log_policy)"]
        curiosity_loss["Curiosity Loss<br/>(1-β)*inv_loss + β*fwd_loss"]
        total_loss["Total Loss<br/>λ*(actor + critic - σ*entropy) + curiosity"]
    end
    
    local_train_start --> create_local_models
    create_local_models --> sync_weights
    sync_weights --> reset_lstm
    reset_lstm --> collect_experience
    collect_experience --> compute_losses
    compute_losses --> update_global
    update_global --> sync_weights
    
    collect_experience --> forward_pass
    forward_pass --> action_sampling
    action_sampling --> env_step
    env_step --> intrinsic_reward
    
    compute_losses --> actor_loss
    compute_losses --> critic_loss
    compute_losses --> entropy_loss
    compute_losses --> curiosity_loss
    actor_loss --> total_loss
    critic_loss --> total_loss
    entropy_loss --> total_loss
    curiosity_loss --> total_loss
```

**Key Parameters:**
- `num_local_steps`: Number of steps per episode (default: configurable)
- `eta`: Intrinsic reward scaling factor for ICM
- `beta`: ICM loss weighting between inverse and forward models
- `lambda_`: A3C loss scaling factor
- `sigma`: Entropy loss coefficient

Sources: [src/process.py:15-158](), [src/process.py:62-107](), [src/process.py:123-134]()

## Shared Memory Optimization

The `GlobalAdam` optimizer enables parameter sharing across multiple processes:

### Shared Memory Architecture
```mermaid
graph TB
    subgraph "Global Models"
        global_model["Global ActorCritic"]
        global_icm["Global ICM"]
        shared_params["Shared Parameters<br/>share_memory_()"]
    end
    
    subgraph "GlobalAdam State"
        step_counter["step: shared zeros(1)"]
        exp_avg["exp_avg: shared zeros_like(params)"]
        exp_avg_sq["exp_avg_sq: shared zeros_like(params)"]
    end
    
    subgraph "Worker Processes"
        worker1["Worker 1<br/>Local Models"]
        worker2["Worker 2<br/>Local Models"]
        workerN["Worker N<br/>Local Models"]
    end
    
    subgraph "Gradient Update Process"
        local_gradients["Local Gradients<br/>loss.backward()"]
        copy_gradients["Copy to Global<br/>global_param._grad = local_param.grad"]
        adam_step["Adam Step<br/>optimizer.step()"]
        sync_back["Sync Back to Local<br/>local_model.load_state_dict()"]
    end
    
    global_model --> shared_params
    global_icm --> shared_params
    shared_params --> step_counter
    shared_params --> exp_avg
    shared_params --> exp_avg_sq
    
    worker1 --> local_gradients
    worker2 --> local_gradients
    workerN --> local_gradients
    
    local_gradients --> copy_gradients
    copy_gradients --> adam_step
    adam_step --> sync_back
    sync_back --> worker1
    sync_back --> worker2
    sync_back --> workerN
    
    step_counter --> adam_step
    exp_avg --> adam_step
    exp_avg_sq --> adam_step
```

**Key Features:**
- Shared memory tensors for optimizer state across processes
- Atomic parameter updates preventing race conditions
- Efficient gradient aggregation without explicit communication
- Standard Adam optimization with bias correction

Sources: [src/optimizer.py:9-56](), [src/process.py:141-150]()

## Component Integration Summary

| Component | Primary Classes | Key Functions | Data Flow |
|-----------|----------------|---------------|-----------|
| **Neural Networks** | `BaseConv`, `ActorCritic`, `IntrinsicCuriosityModule` | Feature extraction, policy/value prediction, curiosity computation | State → Features → Actions/Values/Intrinsic Rewards |
| **Environment** | `StreetFighterEnv`, `Monitor` | `step()`, `reset()`, `process_frame()` | Actions → Game State → Processed Frames/Rewards |
| **Training** | `local_train` function | Experience collection, loss computation, gradient updates | Models + Environment → Gradients → Global Updates |
| **Optimization** | `GlobalAdam` | `step()`, shared memory management | Local Gradients → Global Parameters → Synchronized Models |

The components form a cohesive system where neural networks process game states, the environment interface manages game interaction, the training process coordinates learning, and the shared memory system enables multi-process optimization.

Sources: [src/model.py:8-83](), [src/env.py:11-82](), [src/process.py:15-158](), [src/optimizer.py:9-56]()

---

# Page: Neural Network Models

# Neural Network Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/model.py](src/model.py)

</details>



This document describes the neural network architectures implemented in the Street Fighter A3C-ICM system. The models provide the core deep learning components for both the Asynchronous Advantage Actor-Critic (A3C) algorithm and the Intrinsic Curiosity Module (ICM).

For information about how these models interact with the environment, see [Environment Interface](#4.2). For details on how these models are used during training, see [Training Process](#4.3). For optimization and shared memory management, see [Shared Memory Optimization](#4.4).

## Architecture Overview

The system implements three main neural network classes that work together to enable curiosity-driven reinforcement learning:

```mermaid
graph TB
    subgraph "Neural Network Models"
        BaseConv["BaseConv<br/>Feature Extractor"]
        ActorCritic["ActorCritic<br/>A3C Network"]
        ICM["IntrinsicCuriosityModule<br/>ICM Network"]
    end
    
    subgraph "Input Data"
        StateFrames["State Frames<br/>(num_inputs channels)"]
        NextStateFrames["Next State Frames"]
        Actions["Actions<br/>(num_actions)"]
    end
    
    subgraph "Output Data"
        PolicyOutput["Policy Distribution<br/>(actor_linear)"]
        ValueOutput["State Value<br/>(critic_linear)"]
        InverseOutput["Predicted Action<br/>(inverse_net)"]
        ForwardOutput["Predicted Next State Features<br/>(forward_net)"]
        IntrinsicReward["Intrinsic Reward"]
    end
    
    StateFrames --> BaseConv
    BaseConv --> ActorCritic
    ActorCritic --> PolicyOutput
    ActorCritic --> ValueOutput
    
    StateFrames --> ICM
    NextStateFrames --> ICM
    Actions --> ICM
    ICM --> InverseOutput
    ICM --> ForwardOutput
    ForwardOutput --> IntrinsicReward
```

Sources: [src/model.py:1-83]()

## BaseConv Feature Extractor

The `BaseConv` class serves as a shared convolutional feature extractor used by both the ActorCritic and IntrinsicCuriosityModule networks.

### Architecture

| Layer | Type | Input Channels | Output Channels | Kernel Size | Stride | Padding | Activation |
|-------|------|----------------|-----------------|-------------|---------|---------|------------|
| conv1 | Conv2d | num_inputs | 64 | 3x3 | 2 | 1 | ReLU |
| conv2 | Conv2d | 64 | 64 | 3x3 | 2 | 1 | ReLU |
| conv3 | Conv2d | 64 | 64 | 3x3 | 2 | 1 | ReLU |
| conv4 | Conv2d | 64 | 64 | 3x3 | 2 | 1 | ReLU |
| conv5 | Conv2d | 64 | 64 | 3x3 | 2 | 1 | ReLU |

The network progressively reduces spatial dimensions while maintaining 64 feature channels throughout. With stride=2 in each layer, the spatial dimensions are reduced by a factor of 2^5 = 32.

```mermaid
graph LR
    Input["Input<br/>(num_inputs, H, W)"] --> Conv1["Conv2d<br/>64 filters, 3x3, s=2"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2d<br/>64 filters, 3x3, s=2"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> Conv3["Conv2d<br/>64 filters, 3x3, s=2"]
    Conv3 --> ReLU3["ReLU"]
    ReLU3 --> Conv4["Conv2d<br/>64 filters, 3x3, s=2"]
    Conv4 --> ReLU4["ReLU"]
    ReLU4 --> Conv5["Conv2d<br/>64 filters, 3x3, s=2"]
    Conv5 --> ReLU5["ReLU"]
    ReLU5 --> Output["Output<br/>(64, 6, 6)"]
```

Sources: [src/model.py:8-24]()

## ActorCritic Network

The `ActorCritic` class implements the core A3C architecture with both policy (actor) and value (critic) outputs, enhanced with LSTM for temporal modeling.

### Network Structure

```mermaid
graph TB
    subgraph "ActorCritic Architecture"
        Input["Input State<br/>(num_inputs, H, W)"]
        BaseConvAC["BaseConv<br/>Feature Extractor"]
        Flatten["Flatten<br/>(64*6*6 = 2304)"]
        LSTM["LSTMCell<br/>input_size=2304<br/>hidden_size=1024"]
        ActorLinear["actor_linear<br/>Linear(1024, num_actions)"]
        CriticLinear["critic_linear<br/>Linear(1024, 1)"]
        
        HiddenState["Hidden State (hx)<br/>(1024,)"]
        CellState["Cell State (cx)<br/>(1024,)"]
        
        PolicyOutput["Policy Distribution<br/>(num_actions,)"]
        ValueOutput["State Value<br/>(1,)"]
        NewHiddenState["New Hidden State<br/>(1024,)"]
        NewCellState["New Cell State<br/>(1024,)"]
    end
    
    Input --> BaseConvAC
    BaseConvAC --> Flatten
    Flatten --> LSTM
    HiddenState --> LSTM
    CellState --> LSTM
    
    LSTM --> ActorLinear
    LSTM --> CriticLinear
    LSTM --> NewHiddenState
    LSTM --> NewCellState
    
    ActorLinear --> PolicyOutput
    CriticLinear --> ValueOutput
```

The forward method signature is `forward(x, hx, cx)` where:
- `x`: Input state tensor
- `hx`: Previous hidden state
- `cx`: Previous cell state

Returns: `(actor_output, critic_output, new_hx, new_cx)`

Sources: [src/model.py:27-49]()

## IntrinsicCuriosityModule Network

The `IntrinsicCuriosityModule` implements the ICM architecture with inverse and forward models for curiosity-driven exploration.

### Dual Network Architecture

```mermaid
graph TB
    subgraph "ICM Architecture"
        State["Current State<br/>(num_inputs, H, W)"]
        NextState["Next State<br/>(num_inputs, H, W)"]
        Action["Action<br/>(num_actions,)"]
        
        BaseConvState["BaseConv<br/>Feature Extractor"]
        BaseConvNext["BaseConv<br/>Feature Extractor"]
        
        StateFeat["State Features<br/>(64*6*6,)"]
        NextStateFeat["Next State Features<br/>(64*6*6,)"]
        
        ConcatStates["Concatenate<br/>State Features"]
        ConcatStateAction["Concatenate<br/>State + Action"]
        
        InverseNet["inverse_net<br/>Linear(4608, 1024)<br/>LeakyReLU<br/>Linear(1024, num_actions)"]
        ForwardNet["forward_net<br/>Linear(2304+num_actions, 1024)<br/>LeakyReLU<br/>Linear(1024, 2304)"]
        
        PredictedAction["Predicted Action<br/>(num_actions,)"]
        PredictedNextState["Predicted Next State Features<br/>(2304,)"]
    end
    
    State --> BaseConvState
    NextState --> BaseConvNext
    BaseConvState --> StateFeat
    BaseConvNext --> NextStateFeat
    
    StateFeat --> ConcatStates
    NextStateFeat --> ConcatStates
    ConcatStates --> InverseNet
    InverseNet --> PredictedAction
    
    StateFeat --> ConcatStateAction
    Action --> ConcatStateAction
    ConcatStateAction --> ForwardNet
    ForwardNet --> PredictedNextState
```

### Network Components

**Inverse Network**: Predicts the action taken between two consecutive states
- Input: Concatenated state features (2304 + 2304 = 4608 dimensions)
- Architecture: Linear(4608, 1024) → LeakyReLU → Linear(1024, num_actions)
- Output: Predicted action probabilities

**Forward Network**: Predicts next state features given current state and action
- Input: Concatenated state features and action (2304 + num_actions dimensions)
- Architecture: Linear(2304+num_actions, 1024) → LeakyReLU → Linear(1024, 2304)
- Output: Predicted next state features

Sources: [src/model.py:52-82]()

## Weight Initialization

Both `ActorCritic` and `IntrinsicCuriosityModule` use Xavier uniform initialization for optimal training convergence.

### Initialization Strategy

| Layer Type | Weight Initialization | Bias Initialization |
|------------|----------------------|-------------------|
| Conv2d | Xavier Uniform | Constant (0) |
| Linear | Xavier Uniform | Constant (0) |
| LSTMCell | Default | Constant (0) for both bias_ih and bias_hh |

The initialization is performed in the `_initialize_weights` method for each network:

```python
# ActorCritic initialization
for module in self.modules():
    if isinstance(module, nn.Conv2d) or isinstance(module, nn.Linear):
        nn.init.xavier_uniform_(module.weight)
        nn.init.constant_(module.bias, 0)
    elif isinstance(module, nn.LSTMCell):
        nn.init.constant_(module.bias_ih, 0)
        nn.init.constant_(module.bias_hh, 0)
```

Sources: [src/model.py:36-44](), [src/model.py:69-74]()

## Data Flow and Integration

The neural networks integrate with the training system through well-defined interfaces:

```mermaid
graph TB
    subgraph "Training Integration"
        Environment["Street Fighter Environment"]
        StatePreprocessing["State Preprocessing"]
        
        ActorCriticModel["ActorCritic Model"]
        ICMModel["ICM Model"]
        
        PolicySampling["Policy Sampling"]
        ValueEstimation["Value Estimation"]
        IntrinsicRewardCalc["Intrinsic Reward Calculation"]
        
        LossCalculation["Loss Calculation"]
        GradientUpdate["Gradient Update"]
    end
    
    Environment --> StatePreprocessing
    StatePreprocessing --> ActorCriticModel
    StatePreprocessing --> ICMModel
    
    ActorCriticModel --> PolicySampling
    ActorCriticModel --> ValueEstimation
    
    ICMModel --> IntrinsicRewardCalc
    
    PolicySampling --> LossCalculation
    ValueEstimation --> LossCalculation
    IntrinsicRewardCalc --> LossCalculation
    
    LossCalculation --> GradientUpdate
    GradientUpdate --> ActorCriticModel
    GradientUpdate --> ICMModel
```

The models are designed to be used in both single-process testing and multi-process training environments, with shared memory optimization handled by the GlobalAdam optimizer.

Sources: [src/model.py:1-83]()

---

# Page: Environment Interface

# Environment Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/env.py](src/env.py)

</details>



## Purpose and Scope

The Environment Interface serves as the abstraction layer between the A3C-ICM neural network models and the Street Fighter game environment. It provides standardized interfaces for state observation, action execution, reward processing, and video recording while handling the complexities of game emulation through MAMEToolkit.

For information about the neural network models that consume the processed states, see [Neural Network Models](#4.1). For details on how the training process utilizes this interface, see [Training Process](#4.3).

## Architecture Overview

The environment interface consists of several key components that work together to provide a clean interface for reinforcement learning training and evaluation.

### Environment Interface Component Architecture

```mermaid
graph TB
    subgraph "Environment Interface Layer"
        A[create_train_env] --> B[StreetFighterEnv]
        B --> C[MAMEToolkit.Environment]
        B --> D[Monitor]
        B --> E[process_frame]
    end
    
    subgraph "External Dependencies"
        F[MAMEToolkit] --> C
        G[Street Fighter ROM] --> C
        H[ffmpeg] --> D
        I[cv2] --> E
    end
    
    subgraph "Neural Network Interface"
        J[A3C Workers] --> A
        K[Test Process] --> A
        L[Processed States] --> J
        L --> K
        M[Actions] --> B
        N[Rewards] --> J
        N --> K
    end
    
    subgraph "Output Artifacts"
        O[Video Recording] --> D
        P[Tensorboard Logs] --> J
    end
    
    B --> L
    B --> N
    D --> O
    J --> P
```

Sources: [src/env.py:1-82]()

### Data Flow Through Environment Interface

```mermaid
sequenceDiagram
    participant Agent as "A3C Agent"
    participant Env as "StreetFighterEnv"
    participant MAME as "MAMEToolkit.Environment"
    participant Monitor as "Monitor"
    participant Processor as "process_frame"
    
    Agent->>Env: "step(action)"
    Env->>Env: "Convert action to move/attack"
    Env->>MAME: "step(move_action, attack_action)"
    MAME-->>Env: "frames, reward, game_states"
    
    alt Video Recording Enabled
        Env->>Monitor: "record(frame)"
        Monitor->>Monitor: "Write to ffmpeg pipe"
    end
    
    Env->>Processor: "process_frame(frame)"
    Processor-->>Env: "processed_frame"
    Env->>Env: "Calculate reward scaling"
    Env-->>Agent: "processed_frames, scaled_reward, done_flags"
    
    alt Game State Transition
        Agent->>Env: "reset(round_done, stage_done, game_done)"
        Env->>MAME: "new_game() / next_stage() / next_round()"
        Env-->>Agent: "reset_state"
    end
```

Sources: [src/env.py:44-71]()

## Core Components

### StreetFighterEnv Class

The `StreetFighterEnv` class serves as the main environment wrapper, providing a standardized interface for the reinforcement learning agents.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(index, monitor)` | Initialize environment with optional video recording | None |
| `step(action)` | Execute action and return next state | (frames, reward, done_flags) |
| `reset(round_done, stage_done, game_done)` | Reset environment based on game state | frames |

#### Action Space Mapping

The environment uses a composite action space where a single integer action is decomposed into movement and attack components:

```python
move_action = action // 10
attack_action = action % 10
```

This creates a total action space of 90 possible actions (9 movement × 10 attack combinations).

Sources: [src/env.py:34-71]()

### Frame Processing Pipeline

The `process_frame` function handles the conversion of raw game frames into a format suitable for neural network processing.

### Frame Processing Flow

```mermaid
flowchart TD
    A[Raw RGB Frame] --> B{"frame is not None?"}
    B -->|Yes| C[cv2.cvtColor RGB to GRAY]
    B -->|No| D[Return zeros array]
    C --> E[cv2.resize to 168x168]
    E --> F[Normalize to 0-1 range]
    F --> G[Add batch dimension]
    G --> H[Return processed frame]
    D --> I[Return np.zeros 1x168x168]
```

**Processing Steps:**
1. **Color Conversion**: RGB to grayscale using `cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)`
2. **Resize**: Scale to 168×168 pixels using `cv2.resize(frame, (168, 168))`
3. **Normalization**: Divide by 255 to normalize pixel values to [0,1] range
4. **Dimension**: Add channel dimension `[None, :, :]`

Sources: [src/env.py:25-31]()

### Video Recording System

The `Monitor` class handles video recording during evaluation using ffmpeg for creating demonstration videos.

#### Monitor Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Video Codec | mpeg4 | Output format |
| Pixel Format | rgb24 | Input format |
| Frame Rate | 60 fps | Smooth playback |
| Resolution | 384×224 | Native game resolution |

#### Video Recording Architecture

```mermaid
graph LR
    A[Game Frames] --> B[Monitor.record]
    B --> C[ffmpeg subprocess]
    C --> D[Raw Video Pipe]
    D --> E[MP4 Output File]
    
    subgraph "ffmpeg Command"
        F["-f rawvideo"]
        G["-vcodec rawvideo"]
        H["-s 384X224"]
        I["-pix_fmt rgb24"]
        J["-r 60"]
        K["-vcodec mpeg4"]
    end
```

Sources: [src/env.py:11-23]()

## Reward System

The environment implements a sophisticated reward shaping system that combines intrinsic game rewards with additional incentives for progression.

### Reward Calculation Flow

```mermaid
flowchart TD
    A[Raw Game Reward] --> B[Extract P1 Reward]
    B --> C{"Game State?"}
    C -->|stage_done| D[Set reward = 25]
    C -->|game_done| E[Set reward = -50]
    C -->|normal| F[Keep original reward]
    D --> G[Apply Stage Scaling]
    E --> G
    F --> G
    G --> H[Apply Normalization /10]
    H --> I[Final Reward]
```

**Reward Components:**
- **Base Reward**: Player 1 reward from game engine
- **Stage Completion**: +25 bonus for completing a stage
- **Game Over**: -50 penalty for losing
- **Stage Scaling**: Multiply by `(1 + (stage-1)/10)` for progressive difficulty
- **Normalization**: Divide by 10 for stable training

Sources: [src/env.py:55-61]()

## Environment Factory

The `create_train_env` function provides a standardized way to create environment instances for training and evaluation.

### Environment Creation Parameters

| Parameter | Type | Purpose |
|-----------|------|---------|
| `index` | int | Environment instance identifier |
| `output_path` | str (optional) | Path for video recording output |

**Returns:**
- `env`: StreetFighterEnv instance
- `num_inputs`: 3 (stacked frames)
- `num_actions`: 90 (composite action space)

Sources: [src/env.py:73-81]()

## Integration Points

The environment interface integrates with several other system components:

### Training Integration
- **A3C Workers**: Use `create_train_env` to spawn multiple parallel environments
- **Experience Collection**: Receive processed frames and rewards for neural network training
- **Asynchronous Updates**: Each worker maintains its own environment instance

### Evaluation Integration
- **Model Testing**: Single environment instance with video recording enabled
- **Performance Measurement**: Standardized reward and completion metrics
- **Demonstration Generation**: Automatic video recording for showcasing results

Sources: [src/env.py:1-82](), [README.md:35-36]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/process.py](src/process.py)

</details>



## Purpose and Scope

This document describes the core training process implementation for the A3C-ICM Street Fighter agent. The training process manages individual worker processes that asynchronously collect experiences, compute losses, and update shared global models. 

For information about the global model architectures being trained, see [Neural Network Models](#4.1). For details about the shared memory optimization used across workers, see [Shared Memory Optimization](#4.4). For usage instructions and parameter configuration, see [Training](#5.1).

## Training Loop Architecture

The training process is implemented as the `local_train` function in [src/process.py:15-157](). Each worker process runs this function independently, creating a complete training loop that alternates between experience collection and model updates.

### Worker Process Flow

```mermaid
graph TB
    A[local_train] --> B["Create local environment"]
    B --> C["Initialize local models"]
    C --> D["Load global model weights"]
    D --> E["Reset LSTM hidden states"]
    E --> F["Experience collection loop"]
    F --> G["Compute advantages and losses"]
    G --> H["Update global models"]
    H --> I["Save models periodically"]
    I --> J{"Training complete?"}
    J -->|No| D
    J -->|Yes| K["Terminate worker"]
    
    subgraph "Experience Collection"
        F --> F1["Get action from local model"]
        F1 --> F2["Execute action in environment"]
        F2 --> F3["Compute ICM intrinsic reward"]
        F3 --> F4["Store experience"]
        F4 --> F5{"Episode done or max steps?"}
        F5 -->|No| F1
        F5 -->|Yes| F
    end
```

Sources: [src/process.py:15-157]()

## Experience Collection Process

Each worker collects experiences through interaction with its local Street Fighter environment. The process integrates both extrinsic rewards from the game and intrinsic rewards from the ICM module.

### Experience Collection Implementation

```mermaid
graph TB
    A["local_model(state, h_0, c_0)"] --> B["logits, value, h_0, c_0"]
    B --> C["F.softmax(logits)"]
    C --> D["Categorical(policy).sample()"]
    D --> E["env.step(action)"]
    E --> F["next_state, reward, done_flags"]
    F --> G["local_icm(state, next_state, action_oh)"]
    G --> H["pred_logits, pred_phi, phi"]
    H --> I["Compute ICM losses"]
    I --> J["intrinsic_reward = eta * fwd_loss"]
    J --> K["total_reward = reward + intrinsic_reward"]
    K --> L["Store in experience buffers"]
    
    subgraph "ICM Components"
        G --> G1["Inverse model prediction"]
        G --> G2["Forward model prediction"]
        G1 --> I1["CrossEntropyLoss"]
        G2 --> I2["MSELoss"]
        I1 --> I
        I2 --> I
    end
```

Sources: [src/process.py:62-106]()

### Experience Buffer Management

During the collection phase, experiences are stored in multiple lists that accumulate over `num_local_steps` iterations:

| Buffer | Content | Purpose |
|--------|---------|---------|
| `log_policies` | Log probabilities of selected actions | Actor loss computation |
| `values` | State value estimates | Critic loss computation |
| `rewards` | Combined extrinsic + intrinsic rewards | Advantage calculation |
| `entropies` | Policy entropy values | Exploration encouragement |
| `inv_losses` | Inverse model losses | ICM training |
| `fwd_losses` | Forward model losses | ICM training |

Sources: [src/process.py:55-61](), [src/process.py:98-104]()

## Loss Computation and Optimization

After collecting experiences, the worker computes multiple loss components and combines them into a single optimization objective.

### Advantage Computation

The system uses Generalized Advantage Estimation (GAE) to compute advantages:

```mermaid
graph TB
    A["Initialize R and gae tensors"] --> B["Get bootstrap value"]
    B --> C["Reverse experience sequence"]
    C --> D["For each timestep"]
    D --> E["gae = gae * gamma * tau"]
    E --> F["gae += reward + gamma * next_value - value"]
    F --> G["R = R * gamma + reward"]
    G --> H["Accumulate losses"]
    H --> I{"More timesteps?"}
    I -->|Yes| D
    I -->|No| J["Compute total loss"]
    
    subgraph "Loss Accumulation"
        H --> H1["actor_loss += log_policy * gae"]
        H --> H2["critic_loss += (R - value)^2 / 2"]
        H --> H3["entropy_loss += entropy"]
        H --> H4["curiosity_loss += ICM losses"]
    end
```

Sources: [src/process.py:108-133]()

### Loss Component Integration

The final loss combines multiple objectives with hyperparameter weighting:

```python
total_loss = lambda_ * (-actor_loss + critic_loss - sigma * entropy_loss) + curiosity_loss
```

Where:
- `lambda_` controls the relative importance of A3C vs ICM losses
- `sigma` controls entropy regularization strength
- `beta` balances inverse vs forward model losses in ICM
- `eta` scales intrinsic reward magnitude

Sources: [src/process.py:134]()

## Global Model Synchronization

Workers synchronize with global models through shared memory updates implemented via custom gradient copying.

### Gradient Update Process

```mermaid
graph TB
    A["local_model.backward()"] --> B["Copy gradients to global models"]
    B --> C["For ActorCritic parameters"]
    C --> D["global_param._grad = local_param.grad"]
    D --> E["For ICM parameters"]
    E --> F["global_param._grad = local_param.grad"]
    F --> G["optimizer.step()"]
    G --> H["Update global shared memory"]
    H --> I["local_model.load_state_dict(global_model)"]
    
    subgraph "Shared Memory Update"
        G --> G1["GlobalAdam.step()"]
        G1 --> G2["Update momentum buffers"]
        G2 --> G3["Apply parameter updates"]
    end
```

Sources: [src/process.py:138-150]()

### Model Checkpointing

The primary worker (index 0) periodically saves model checkpoints:

```mermaid
graph TB
    A["curr_episode % save_interval == 0"] --> B["Save ActorCritic model"]
    B --> C["torch.save(global_model.state_dict())"]
    C --> D["Save ICM model"]
    D --> E["torch.save(global_icm.state_dict())"]
    E --> F["Continue training"]
    
    subgraph "File Paths"
        C --> C1["{saved_path}/a3c_street_fighter"]
        E --> E1["{saved_path}/icm_street_fighter"]
    end
```

Sources: [src/process.py:37-42]()

## Training Termination and Monitoring

### Episode and Step Management

The training process tracks progress through multiple counters:

| Counter | Purpose | Reset Condition |
|---------|---------|----------------|
| `curr_step` | Global step tracking | Episode completion |
| `curr_episode` | Episode counting | Never (monotonic) |
| `num_local_steps` | Experience batch size | Each loss computation |
| `num_global_steps` | Total training limit | Training termination |

### Training Termination Logic

```mermaid
graph TB
    A["curr_episode == num_global_steps / num_local_steps"] --> B["Print termination message"]
    B --> C["Save final timing statistics"]
    C --> D["Return from local_train"]
    D --> E["Worker process exits"]
    
    subgraph "Monitoring"
        A --> A1["TensorBoard logging"]
        A1 --> A2["Loss tracking per episode"]
        A2 --> A3["Process-specific metrics"]
    end
```

Sources: [src/process.py:152-157]()

## Key Training Parameters

The training process is controlled by several hyperparameters passed through the `opt` configuration object:

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `num_local_steps` | Experience batch size | 50-200 |
| `gamma` | Discount factor | 0.99 |
| `tau` | GAE lambda parameter | 0.95 |
| `beta` | ICM loss balance | 0.2 |
| `eta` | Intrinsic reward scaling | 0.01 |
| `lambda_` | A3C vs ICM loss balance | 0.1 |
| `sigma` | Entropy regularization | 0.01 |

Sources: [src/process.py:125](), [src/process.py:132](), [src/process.py:134]()

---

# Page: Shared Memory Optimization

# Shared Memory Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/optimizer.py](src/optimizer.py)

</details>



## Purpose and Scope

This document covers the shared memory optimization mechanisms used in the A3C-ICM training system to enable efficient asynchronous updates across multiple worker processes. The focus is on the `GlobalAdam` optimizer implementation and how it manages shared parameter state between processes.

For information about the overall training process, see [Training Process](#4.3). For details about the neural network models being optimized, see [Neural Network Models](#4.1).

## Overview

The A3C (Asynchronous Advantage Actor-Critic) algorithm requires multiple worker processes to share global neural network parameters while maintaining separate optimizer states. The shared memory optimization ensures that gradient updates from different workers can be efficiently applied to the same global model without requiring expensive inter-process communication.

## GlobalAdam Optimizer Architecture

The system implements a custom `GlobalAdam` optimizer that extends PyTorch's standard Adam optimizer with shared memory capabilities. This optimizer manages the exponential moving averages and step counts across multiple processes.

**GlobalAdam Optimizer State Sharing**
```mermaid
graph TD
    subgraph "Process 1"
        P1["Worker Process 1"]
        L1["Local Gradients"]
        P1 --> L1
    end
    
    subgraph "Process 2"
        P2["Worker Process 2"]
        L2["Local Gradients"]
        P2 --> L2
    end
    
    subgraph "Process N"
        PN["Worker Process N"]
        LN["Local Gradients"]
        PN --> LN
    end
    
    subgraph "Shared Memory"
        GA["GlobalAdam Optimizer"]
        SS["step - Step Counter"]
        EA["exp_avg - First Moment"]
        EAS["exp_avg_sq - Second Moment"]
        GP["Global Parameters"]
        
        GA --> SS
        GA --> EA
        GA --> EAS
        GA --> GP
    end
    
    L1 --> GA
    L2 --> GA
    LN --> GA
    
    GA --> P1
    GA --> P2
    GA --> PN
```

Sources: [src/optimizer.py:9-21]()

## Shared Memory Setup

The `GlobalAdam` optimizer initializes shared memory tensors for each parameter in the model during construction. Three key state tensors are created and shared across processes:

| State Tensor | Purpose | Shared Memory Method |
|--------------|---------|---------------------|
| `step` | Tracks optimization steps | `torch.zeros(1).share_memory_()` |
| `exp_avg` | First moment estimate | `torch.zeros_like(p.data).share_memory_()` |
| `exp_avg_sq` | Second moment estimate | `torch.zeros_like(p.data).share_memory_()` |

The initialization process creates these tensors with the same shape as the model parameters and explicitly marks them for shared memory access using PyTorch's `share_memory_()` method.

**Shared Memory Initialization Flow**
```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant GA as "GlobalAdam.__init__"
    participant SM as "Shared Memory"
    participant WP as "Worker Processes"
    
    Main->>GA: "Initialize optimizer"
    GA->>SM: "Create step tensor"
    GA->>SM: "Create exp_avg tensor"
    GA->>SM: "Create exp_avg_sq tensor"
    SM->>GA: "Mark tensors as shared"
    GA->>Main: "Return optimizer instance"
    Main->>WP: "Fork worker processes"
    WP->>SM: "Access shared tensors"
```

Sources: [src/optimizer.py:10-20]()

## Optimization Step Implementation

The `GlobalAdam.step()` method implements the Adam optimization algorithm while maintaining thread-safe access to shared memory state. The implementation follows the standard Adam update rule with bias correction:

1. **Gradient Processing**: Applies weight decay if specified
2. **Moment Updates**: Updates first and second moment estimates using shared memory tensors
3. **Bias Correction**: Applies bias correction for the current step
4. **Parameter Update**: Updates the global parameters using the corrected moments

**Adam Update Algorithm with Shared Memory**
```mermaid
graph TD
    GC["Gradient Computation"] --> WD["Weight Decay Application"]
    WD --> MU["Moment Updates"]
    MU --> BC["Bias Correction"]
    BC --> PU["Parameter Update"]
    
    subgraph "Shared Memory Access"
        SM1["exp_avg.mul_(β1).add_(grad)"]
        SM2["exp_avg_sq.mul_(β2).addcmul_(grad, grad)"]
        SM3["step += 1"]
    end
    
    MU --> SM1
    MU --> SM2
    MU --> SM3
    
    SM1 --> BC
    SM2 --> BC
    SM3 --> BC
```

Sources: [src/optimizer.py:22-55]()

## Multi-Process Coordination

The shared memory optimization enables multiple A3C worker processes to update the same global model parameters concurrently. Each worker process:

1. Computes gradients locally using its own experience
2. Calls `GlobalAdam.step()` to update shared parameters
3. Accesses the updated parameters for the next training iteration

The coordination mechanism ensures that:
- **Atomicity**: Individual tensor operations are atomic at the PyTorch level
- **Consistency**: All processes see the same parameter updates
- **Efficiency**: No explicit locks or synchronization primitives are required

| Coordination Aspect | Implementation |
|---------------------|----------------|
| Parameter Access | Direct shared memory tensors |
| Gradient Application | Atomic tensor operations |
| Step Counter | Shared scalar tensor |
| Moment Estimates | Shared tensor arrays |

**Process Coordination Flow**
```mermaid
graph LR
    subgraph "Worker Process Flow"
        E1["Experience Collection"] --> G1["Gradient Computation"]
        G1 --> U1["GlobalAdam.step()"]
        U1 --> S1["Sync Parameters"]
        S1 --> E1
    end
    
    subgraph "Shared Resources"
        GP["Global Parameters"]
        GS["Global Optimizer State"]
    end
    
    U1 --> GP
    U1 --> GS
    S1 --> GP
```

Sources: [src/optimizer.py:22-55]()

## Technical Implementation Details

The `GlobalAdam` class inherits from `torch.optim.Adam` and overrides the initialization to set up shared memory state. The key technical considerations include:

- **Memory Layout**: Shared tensors maintain the same memory layout as regular tensors
- **Numerical Stability**: Uses the same epsilon values and bias correction as standard Adam
- **Gradient Scaling**: Supports weight decay and custom learning rates per parameter group
- **Error Handling**: Maintains the same error handling behavior as the base Adam optimizer

The implementation leverages PyTorch's built-in shared memory capabilities, which use system shared memory mechanisms (typically POSIX shared memory on Unix systems) to enable efficient inter-process communication.

Sources: [src/optimizer.py:1-56]()

---

# Page: Usage Guide

# Usage Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides comprehensive instructions for using the Street Fighter A3C-ICM system's training and evaluation scripts. It covers command-line usage, parameter configuration, and practical examples for both training new models and evaluating existing ones.

For detailed information about the underlying algorithms and architecture, see [System Architecture](#3). For specifics about individual components like neural networks and environment setup, see [Core Components](#4).

## Training Usage

The training process is initiated through the `train.py` script, which implements multi-process A3C training with intrinsic curiosity modules. The script spawns multiple worker processes that train in parallel while sharing global model parameters.

### Basic Training Command

```bash
python train.py
```

This runs training with default parameters. For production training, you'll typically want to customize the parameters:

```bash
python train.py --lr 1e-4 --num_processes 8 --num_global_steps 1e8 --save_interval 1000
```

### Training Process Flow

The following diagram illustrates the complete training workflow from script execution to model saving:

```mermaid
graph TB
    subgraph "Training Script Execution"
        A["`python train.py`"] --> B["`get_args()`"]
        B --> C["`train(opt)`"]
    end
    
    subgraph "Model Initialization"
        C --> D["`ActorCritic(num_inputs=3, num_actions=90)`"]
        C --> E["`IntrinsicCuriosityModule(num_inputs=3, num_actions=90)`"]
        C --> F["`GlobalAdam(parameters, lr=opt.lr)`"]
    end
    
    subgraph "Multi-Process Training"
        C --> G["`mp.Process(target=local_train)`"]
        G --> H["Process 0 (with logging)"]
        G --> I["Process 1"]
        G --> J["Process N"]
    end
    
    subgraph "Output Artifacts"
        H --> K["`tensorboard/a3c_icm_street_fighter`"]
        H --> L["`trained_models/a3c_street_fighter`"]
    end
    
    H --> M["Shared Memory Updates"]
    I --> M
    J --> M
    M --> D
    M --> E
```

Sources: [train.py:39-70](), [train.py:17-36]()

## Evaluation Usage

The evaluation process uses the `test.py` script to load trained models and generate gameplay videos. This script runs a single agent episode while recording the gameplay for visual assessment.

### Basic Evaluation Command

```bash
python test.py
```

With custom paths:

```bash
python test.py --saved_path ./my_models --output_path ./results
```

### Evaluation Process Flow

```mermaid
graph TB
    subgraph "Test Script Execution"
        A["`python test.py`"] --> B["`get_args()`"]
        B --> C["`test(opt)`"]
    end
    
    subgraph "Model Loading"
        C --> D["`create_train_env(1, video_path)`"]
        C --> E["`ActorCritic(num_states, num_actions)`"]
        C --> F["`model.load_state_dict()`"]
        F --> G["`model.eval()`"]
    end
    
    subgraph "Game Loop"
        G --> H["`env.reset()`"]
        H --> I["`model(state, h_0, c_0)`"]
        I --> J["`F.softmax(logits)`"]
        J --> K["`torch.argmax(policy)`"]
        K --> L["`env.step(action)`"]
        L --> M{"Game Over?"}
        M -->|No| I
        M -->|Yes| N["`output/video.mp4`"]
    end
```

Sources: [test.py:24-63](), [test.py:15-22]()

## Parameter Reference

### Training Parameters

The training script accepts the following command-line arguments:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr` | float | 1e-4 | Learning rate for the GlobalAdam optimizer |
| `--gamma` | float | 0.9 | Discount factor for future rewards |
| `--tau` | float | 1.0 | Parameter for Generalized Advantage Estimation |
| `--sigma` | float | 0.01 | Entropy coefficient for policy regularization |
| `--lambda_` | float | 0.1 | A3C loss coefficient weighting |
| `--eta` | float | 0.2 | Intrinsic reward coefficient |
| `--beta` | float | 0.2 | Curiosity loss coefficient |
| `--num_local_steps` | int | 50 | Steps per worker before gradient update |
| `--num_global_steps` | int | 1e8 | Total training steps across all processes |
| `--num_processes` | int | 3 | Number of parallel training processes |
| `--save_interval` | int | 500 | Steps between model checkpoints |
| `--max_actions` | int | 500 | Maximum actions per episode |
| `--log_path` | str | "tensorboard/a3c_icm_street_fighter" | TensorBoard logging directory |
| `--saved_path` | str | "trained_models" | Model checkpoint directory |
| `--use_gpu` | bool | True | Enable GPU acceleration |

### Evaluation Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--saved_path` | str | "trained_models" | Directory containing trained models |
| `--output_path` | str | "output" | Directory for video output |

Sources: [train.py:17-36](), [test.py:15-22]()

## Parameter Usage Examples

### Hyperparameter Tuning

For exploring different learning rates:

```bash
python train.py --lr 5e-5 --num_processes 4 --save_interval 1000
```

For curiosity-driven exploration tuning:

```bash
python train.py --eta 0.5 --beta 0.3 --lambda_ 0.05
```

### Resource Management

For limited computational resources:

```bash
python train.py --num_processes 2 --use_gpu False
```

For high-performance training:

```bash
python train.py --num_processes 16 --num_global_steps 2e8 --save_interval 2000
```

### Parameter Interaction Flow

The following diagram shows how parameters flow through the system during training:

```mermaid
graph TB
    subgraph "Command Line Arguments"
        A["--lr, --gamma, --tau"] --> B["`get_args()`"]
        C["--sigma, --lambda_, --eta"] --> B
        D["--beta, --num_processes"] --> B
        E["--save_interval, --log_path"] --> B
    end
    
    subgraph "Training Configuration"
        B --> F["`GlobalAdam(lr=opt.lr)`"]
        B --> G["`local_train(eta=opt.eta, beta=opt.beta)`"]
        B --> H["`mp.Process(num_processes=opt.num_processes)`"]
    end
    
    subgraph "Model Training"
        F --> I["Parameter Updates"]
        G --> J["Loss Calculation"]
        H --> K["Parallel Execution"]
        I --> L["Model Convergence"]
        J --> L
        K --> L
    end
    
    subgraph "Output Management"
        B --> M["`tensorboard logging`"]
        B --> N["`model checkpoints`"]
        L --> M
        L --> N
    end
```

Sources: [train.py:17-36](), [train.py:55-65]()

## File Structure and Data Flow

### Training Data Flow

```mermaid
graph LR
    subgraph "Input"
        A["CLI Arguments"] --> B["`train.py`"]
        C["Street Fighter ROM"] --> D["`MAMEToolkit`"]
    end
    
    subgraph "Processing"
        B --> E["`ActorCritic`"]
        B --> F["`IntrinsicCuriosityModule`"]
        B --> G["`GlobalAdam`"]
        D --> H["`create_train_env`"]
        E --> I["`local_train`"]
        F --> I
        G --> I
        H --> I
    end
    
    subgraph "Output"
        I --> J["`trained_models/a3c_street_fighter`"]
        I --> K["`tensorboard/a3c_icm_street_fighter`"]
    end
```

Sources: [train.py:39-70](), [train.py:46-55]()

### Evaluation Data Flow

```mermaid
graph LR
    subgraph "Input"
        A["CLI Arguments"] --> B["`test.py`"]
        C["`trained_models/a3c_street_fighter`"] --> D["`model.load_state_dict`"]
        E["Street Fighter ROM"] --> F["`create_train_env`"]
    end
    
    subgraph "Processing"
        B --> G["`ActorCritic`"]
        D --> G
        F --> H["Environment Loop"]
        G --> I["`model(state, h_0, c_0)`"]
        I --> J["`F.softmax(logits)`"]
        J --> K["`torch.argmax(policy)`"]
        K --> H
    end
    
    subgraph "Output"
        H --> L["`output/video.mp4`"]
    end
```

Sources: [test.py:24-63](), [test.py:26-34]()

## Common Usage Patterns

### Development Workflow

1. **Initial Training**: Start with default parameters to verify setup
2. **Parameter Tuning**: Adjust learning rate and curiosity coefficients
3. **Scaling**: Increase processes and training steps for production
4. **Evaluation**: Test trained models and generate demonstration videos

### Monitoring Training Progress

The system generates TensorBoard logs for monitoring:

```bash
tensorboard --logdir tensorboard/a3c_icm_street_fighter
```

Model checkpoints are saved at regular intervals in the `trained_models` directory.

### Resuming Training

To resume from a checkpoint, ensure the model files exist in the `--saved_path` directory. The system will automatically detect and load existing models.

Sources: [train.py:41-45](), [train.py:30-33]()

---

# Page: Training

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [train.py](train.py)

</details>



This document explains how to train the Street Fighter A3C-ICM reinforcement learning agent using the provided training system. It covers the command-line interface, parameter configuration, multi-process setup, and monitoring capabilities of the training pipeline.

For information about evaluating trained models, see [Evaluation](#5.2). For details about the core training algorithms and neural network architectures, see [Training Process](#4.3) and [Neural Network Models](#4.1).

## Training Overview

The training system implements asynchronous advantage actor-critic (A3C) with intrinsic curiosity module (ICM) using multiple worker processes. The main entry point is `train.py`, which spawns multiple worker processes that interact with separate game environments while sharing global neural network models through shared memory.

**Training Process Flow**

```mermaid
graph TD
    A["train.py"] --> B["get_args()"]
    B --> C["train(opt)"]
    C --> D["ActorCritic global_model"]
    C --> E["IntrinsicCuriosityModule global_icm"]
    C --> F["GlobalAdam optimizer"]
    C --> G["spawn num_processes workers"]
    G --> H["local_train worker 0 (with logging)"]
    G --> I["local_train worker 1..n"]
    H --> J["StreetFighterEnv"]
    I --> K["StreetFighterEnv"]
    J --> L["MAMEToolkit"]
    K --> L
    H --> M["TensorBoard logging"]
    H --> N["Model checkpoints"]
    I --> O["Parameter updates"]
    H --> O
    O --> D
    O --> E
    
    style A fill:#e3f2fd
    style D fill:#f3e5f5
    style E fill:#e8f5e8
    style F fill:#fff8e1
```

Sources: [train.py:1-71]()

## Command Line Parameters

The training system accepts numerous command-line arguments to configure the training process. These parameters control learning rates, discount factors, process counts, and file paths.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--lr` | float | 1e-4 | Learning rate for the optimizer |
| `--gamma` | float | 0.9 | Discount factor for future rewards |
| `--tau` | float | 1.0 | Parameter for Generalized Advantage Estimation (GAE) |
| `--sigma` | float | 0.01 | Entropy coefficient for exploration |
| `--lambda_` | float | 0.1 | A3C loss coefficient |
| `--eta` | float | 0.2 | Intrinsic reward coefficient |
| `--beta` | float | 0.2 | Curiosity loss coefficient |
| `--num_local_steps` | int | 50 | Steps per worker before parameter update |
| `--num_global_steps` | int | 1e8 | Total training steps across all workers |
| `--num_processes` | int | 3 | Number of parallel worker processes |
| `--save_interval` | int | 500 | Steps between model checkpoint saves |
| `--max_actions` | int | 500 | Maximum repetition steps in test phase |
| `--log_path` | str | "tensorboard/a3c_icm_street_fighter" | TensorBoard logging directory |
| `--saved_path` | str | "trained_models" | Model checkpoint save directory |
| `--use_gpu` | bool | True | Whether to use GPU acceleration |

Sources: [train.py:17-36]()

## Training Execution

To start training, execute the following command:

```bash
python train.py [optional_arguments]
```

**Basic Training Command Examples**

```bash
# Default training with 3 processes
python train.py

# Training with custom learning rate and more processes
python train.py --lr 5e-5 --num_processes 8

# CPU-only training with different save interval
python train.py --use_gpu False --save_interval 1000
```

## Multi-Process Architecture

The training system uses PyTorch's multiprocessing to create multiple worker processes that train asynchronously. Each worker maintains its own local copy of the neural networks and environment instance.

**Multi-Process Setup Flow**

```mermaid
graph TB
    A["train(opt)"] --> B["torch.manual_seed(123)"]
    B --> C["setup directories"]
    C --> D["mp.get_context('spawn')"]
    D --> E["ActorCritic global_model"]
    D --> F["IntrinsicCuriosityModule global_icm"]
    E --> G["global_model.share_memory()"]
    F --> H["global_icm.share_memory()"]
    G --> I["GlobalAdam optimizer"]
    H --> I
    I --> J["spawn num_processes workers"]
    J --> K["process 0: local_train(save_logs=True)"]
    J --> L["process 1: local_train()"]
    J --> M["process n: local_train()"]
    K --> N["StreetFighterEnv instance"]
    L --> O["StreetFighterEnv instance"]
    M --> P["StreetFighterEnv instance"]
    
    style A fill:#e3f2fd
    style E fill:#f3e5f5
    style F fill:#e8f5e8
    style I fill:#fff8e1
```

Sources: [train.py:39-66]()

The key components of the multi-process setup include:

1. **Global Model Initialization**: Creates shared `ActorCritic` and `IntrinsicCuriosityModule` instances with 3 input channels and 90 possible actions
2. **Shared Memory**: Enables parameter sharing between processes using `share_memory()`
3. **Global Optimizer**: Single `GlobalAdam` optimizer manages parameters from both networks
4. **Worker Processes**: Each process runs `local_train` with unique index and shared model references

## Directory Structure and Logging

The training system automatically manages directory creation and logging infrastructure:

**Directory Management**
- **Log Directory**: Creates or clears the TensorBoard log directory specified by `--log_path`
- **Model Directory**: Creates the model checkpoint directory specified by `--saved_path`
- **Automatic Cleanup**: Removes existing log directory to start fresh training runs

**Logging Configuration**
- Only worker process 0 performs logging to avoid conflicts
- TensorBoard logs are written to the specified log path
- Model checkpoints are saved at intervals defined by `--save_interval`

Sources: [train.py:41-45]()

## GPU Configuration

The training system supports both GPU and CPU execution:

**GPU Setup**
- When `--use_gpu` is True, both global models are moved to CUDA using `.cuda()`
- All worker processes will use GPU acceleration for neural network computations
- Requires CUDA-compatible PyTorch installation

**CPU Fallback**
- When `--use_gpu` is False, models remain on CPU
- Useful for systems without CUDA support or debugging

Sources: [train.py:49-51]()

## Training Process Lifecycle

The complete training lifecycle follows this sequence:

1. **Initialization**: Parse arguments, set random seed, create directories
2. **Model Setup**: Initialize global networks and enable shared memory
3. **Process Spawning**: Create worker processes with shared model references
4. **Parallel Training**: Workers train asynchronously, updating shared parameters
5. **Monitoring**: Process 0 logs metrics and saves checkpoints
6. **Completion**: All processes join when training completes

The training continues until the total number of global steps (`--num_global_steps`) is reached across all worker processes.

Sources: [train.py:39-66]()

---

# Page: Evaluation

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [test.py](test.py)

</details>



## Purpose and Scope

This document describes the evaluation system for trained Street Fighter A3C-ICM models. The evaluation process loads a previously trained model and runs it in a test environment to assess performance through gameplay recording and visual demonstration. For information about training models, see [Training](#5.1).

The evaluation system is implemented as a standalone inference pipeline that operates independently from the training process, focusing on model performance assessment rather than learning updates.

## Evaluation System Architecture

The evaluation system follows a linear pipeline architecture that loads trained models, sets up a test environment, and executes gameplay with video recording capabilities.

### Evaluation Flow Diagram

```mermaid
graph TD
    A[test.py] --> B["get_args()"]
    B --> C["create_train_env()"]
    C --> D["ActorCritic model"]
    D --> E["torch.load()"]
    E --> F["model.eval()"]
    F --> G["Game Loop"]
    G --> H["model() forward pass"]
    H --> I["torch.argmax()"]
    I --> J["env.step()"]
    J --> K["Video Recording"]
    K --> L["output/video.mp4"]
    
    G --> M{"Game Over?"}
    M -->|No| G
    M -->|Yes| N["Exit"]
```

Sources: [test.py:24-63]()

### Core Components Interaction

```mermaid
graph LR
    subgraph "Evaluation Pipeline"
        A["test.py"] --> B["ActorCritic"]
        A --> C["create_train_env"]
        B --> D["Greedy Policy"]
        C --> E["Video Recording"]
        D --> F["Action Selection"]
        F --> G["Environment Step"]
        G --> H["State Transition"]
        H --> I["MP4 Output"]
    end
    
    subgraph "External Dependencies"
        J["trained_models/a3c_street_fighter"]
        K["MAMEToolkit"]
        L["Street Fighter ROM"]
    end
    
    J --> B
    K --> C
    L --> K
    E --> I
```

Sources: [test.py:10-11](), [test.py:26-33]()

## Model Loading Process

The evaluation system loads trained models using PyTorch's checkpoint loading mechanism with proper device handling for both CPU and GPU inference.

### Model Loading Configuration

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `saved_path` | `"trained_models"` | Directory containing saved model checkpoints |
| `output_path` | `"output"` | Directory for evaluation outputs |
| Model filename | `"a3c_street_fighter"` | Fixed checkpoint filename |

The model loading process includes:

1. **Device Detection**: Automatic CUDA availability checking [test.py:28-33]()
2. **State Dictionary Loading**: Loading model parameters with proper device mapping
3. **Evaluation Mode**: Setting model to evaluation mode to disable training-specific behaviors [test.py:34]()

### Model Loading Implementation

```mermaid
graph TD
    A["torch.cuda.is_available()"] --> B{"CUDA Available?"}
    B -->|Yes| C["model.load_state_dict() GPU"]
    B -->|No| D["model.load_state_dict() CPU"]
    C --> E["model.cuda()"]
    D --> F["model.eval()"]
    E --> F
    F --> G["Ready for Inference"]
```

Sources: [test.py:28-34]()

## Environment Setup for Evaluation

The evaluation environment is configured specifically for testing with video recording capabilities enabled. Unlike training environments, the evaluation setup uses a single environment instance with recording functionality.

### Environment Configuration

The `create_train_env` function is called with specific parameters for evaluation:
- **Worker ID**: Set to `1` for single-threaded evaluation
- **Video Path**: Specified as `"{}/video.mp4".format(opt.output_path)` for output recording
- **Return Values**: `env, num_states, num_actions` tuple for model initialization

Sources: [test.py:26]()

## Inference Loop Architecture

The evaluation inference loop implements a stateful game execution system that maintains LSTM hidden states and handles game state transitions properly.

### State Management Flow

```mermaid
graph TD
    A["Initialize State"] --> B["env.reset()"]
    B --> C["Game Loop Start"]
    C --> D{"Round/Stage/Game Done?"}
    D -->|Yes| E["Reset LSTM States"]
    D -->|No| F["Detach LSTM States"]
    E --> G["Zero Hidden States"]
    F --> H["Model Forward Pass"]
    G --> H
    H --> I["Softmax Policy"]
    I --> J["Argmax Action"]
    J --> K["env.step()"]
    K --> L["Update State"]
    L --> M{"Game Over?"}
    M -->|No| C
    M -->|Yes| N["Exit"]
```

Sources: [test.py:35-59]()

### LSTM State Handling

The inference loop properly manages LSTM hidden states to maintain temporal consistency:

| Condition | Action | Implementation |
|-----------|--------|----------------|
| Episode Start | Initialize zero states | `h_0 = torch.zeros((1, 1024))` |
| Episode Continue | Detach from graph | `h_0 = h_0.detach()` |
| GPU Available | Move to CUDA | `h_0 = h_0.cuda()` |

Sources: [test.py:39-46]()

## Action Selection Strategy

The evaluation system uses a greedy action selection strategy, which differs from the exploration-based approach used during training.

### Greedy Policy Implementation

```mermaid
graph LR
    A["Model Output"] --> B["logits"]
    B --> C["F.softmax()"]
    C --> D["policy"]
    D --> E["torch.argmax()"]
    E --> F["action"]
    F --> G["int(action)"]
    G --> H["env.step()"]
```

The greedy strategy ensures deterministic behavior during evaluation by always selecting the action with the highest probability, providing consistent performance assessment.

Sources: [test.py:49-52]()

## Video Recording System

The evaluation system automatically records gameplay sessions to MP4 format for visual performance assessment and demonstration purposes.

### Recording Configuration

| Setting | Value | Purpose |
|---------|-------|---------|
| Output Format | MP4 | Video format specification |
| Output Path | `{output_path}/video.mp4` | Configurable output location |
| Recording Trigger | Automatic | Enabled during environment creation |

The video recording is integrated into the environment wrapper and captures all gameplay interactions without requiring additional implementation in the evaluation loop.

Sources: [test.py:26]()

## Usage Instructions

### Basic Evaluation Command

```bash
python test.py
```

### Advanced Configuration

```bash
python test.py --saved_path custom_models --output_path results
```

### Command Line Arguments

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--saved_path` | `str` | `"trained_models"` | Directory containing model checkpoints |
| `--output_path` | `str` | `"output"` | Directory for evaluation outputs |

### Prerequisites

1. **Trained Model**: A saved model checkpoint must exist at `{saved_path}/a3c_street_fighter`
2. **Environment Setup**: MAMEToolkit and Street Fighter ROM must be properly configured
3. **Output Directory**: The specified output path must be accessible for video writing

### Expected Outputs

- **Video File**: `{output_path}/video.mp4` containing recorded gameplay
- **Console Output**: "Game over" message upon completion
- **Performance Metrics**: Visual assessment through recorded gameplay

Sources: [test.py:15-21](), [test.py:58]()

---

# Page: Demonstration

# Demonstration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/video.gif](demo/video.gif)
- [output/video.mp4](output/video.mp4)

</details>



This document covers the visual demonstration capabilities of the Street Fighter A3C-ICM system, including pre-recorded gameplay examples and instructions for generating new demonstration videos. The demonstration system showcases the trained agent's performance in playing Street Fighter through recorded gameplay sessions.

For information about training the models that are demonstrated here, see [Training](#5.1). For details about the evaluation process that generates these demonstrations, see [Evaluation](#5.2).

## Purpose and Scope

The demonstration system serves two primary purposes:

1. **Showcasing System Capabilities**: Provides visual evidence of the trained A3C-ICM agent's performance in Street Fighter gameplay
2. **Validation and Analysis**: Enables visual inspection of learned behaviors, combat strategies, and agent decision-making patterns

The demonstrations capture the complete gameplay experience, including character movements, combat actions, and strategic behaviors learned through the curiosity-driven reinforcement learning approach.

## Demonstration Artifacts

### Pre-recorded Demonstration

The system includes a pre-built visual demonstration that showcases the agent's capabilities:

| Artifact | Purpose | Format |
|----------|---------|---------|
| `demo/video.gif` | Primary visual showcase of system capabilities | Animated GIF |
| `output/video.mp4` | Full-resolution gameplay recording | MP4 Video |

The demonstration captures typical gameplay scenarios where the agent exhibits learned combat strategies, character control, and adaptive behavior against Street Fighter opponents.

### Demonstration Generation Flow

```mermaid
graph TD
    A["test.py"] --> B["Load Trained Model"]
    B --> C["ActorCritic.load_state_dict()"]
    C --> D["StreetFighterEnv"]
    D --> E["MAMEToolkit Interface"]
    E --> F["Street Fighter ROM"]
    
    D --> G["cv2.VideoWriter"]
    G --> H["Frame Recording"]
    
    I["Gameplay Loop"] --> J["ActorCritic.forward()"]
    J --> K["Action Selection"]
    K --> L["Environment Step"]
    L --> M["Frame Capture"]
    M --> G
    
    L --> N["Episode Termination Check"]
    N --> O["output/video.mp4"]
    
    P["demo/video.gif"] --> Q["System Showcase"]
```

Sources: Referenced from system architecture diagrams and inferred from test.py functionality

## Demonstration Content Analysis

### Gameplay Behaviors Demonstrated

The demonstration videos typically showcase several key aspects of the trained agent:

**Combat Strategies**:
- Basic attack combinations and defensive maneuvers
- Character-specific move execution
- Opponent pattern recognition and counter-attacks

**Exploration Behaviors**:
- Curiosity-driven movement patterns learned through ICM
- Novel action sequences discovered during training
- Adaptive responses to different game situations

**Technical Performance**:
- Real-time decision making at game speed
- Consistent action execution without human intervention
- Integration between visual perception and motor control

### Video Recording Implementation

```mermaid
graph LR
    A["test.py:main()"] --> B["StreetFighterEnv.__init__()"]
    B --> C["cv2.VideoWriter()"]
    C --> D["codec='mp4v'"]
    
    E["Game Loop"] --> F["env.step(action)"]
    F --> G["obs, reward, done, info"]
    G --> H["video_writer.write(frame)"]
    
    I["Episode Complete"] --> J["video_writer.release()"]
    J --> K["output/video.mp4"]
    
    L["Optional Conversion"] --> M["demo/video.gif"]
```

Sources: Inferred from test.py implementation and environment interface

## Generating New Demonstrations

### Basic Demonstration Recording

To generate a new demonstration video using a trained model:

1. **Model Loading**: The system loads trained ActorCritic parameters from saved checkpoints
2. **Environment Setup**: Initializes StreetFighterEnv with video recording enabled
3. **Gameplay Execution**: Runs the trained agent for a specified number of episodes
4. **Video Output**: Saves recorded gameplay as `output/video.mp4`

### Demonstration Parameters

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| Episode Length | Maximum frames per demonstration | Variable (until game end) |
| Frame Rate | Video recording frame rate | 30 FPS |
| Resolution | Output video resolution | Game native resolution |
| Codec | Video compression format | MP4V |

### Quality Considerations

**Visual Clarity**:
- Frame-by-frame capture ensures smooth playback
- Native game resolution preserves visual details
- Consistent frame timing matches game speed

**Behavioral Representation**:
- Full episode recordings show complete gameplay sessions
- Multiple episode demonstrations reveal consistency
- Different opponent matchups demonstrate adaptability

## Demonstration Workflow Integration

```mermaid
sequenceDiagram
    participant User
    participant testpy["test.py"]
    participant model["ActorCritic Model"]
    participant env["StreetFighterEnv"]
    participant recorder["cv2.VideoWriter"]
    participant output["output/video.mp4"]
    
    User->>testpy: "Execute demonstration"
    testpy->>model: "Load trained parameters"
    testpy->>env: "Initialize with recording=True"
    env->>recorder: "Setup video writer"
    
    loop "Gameplay Episode"
        testpy->>model: "Get action for current state"
        model-->>testpy: "Return optimal action"
        testpy->>env: "Execute action"
        env-->>testpy: "New state, reward, done"
        env->>recorder: "Write current frame"
    end
    
    testpy->>recorder: "Finalize recording"
    recorder->>output: "Save demonstration video"
    output-->>User: "Completed demonstration"
```

Sources: Based on test.py evaluation workflow and video recording pipeline

## Technical Implementation Details

### Frame Processing Pipeline

The demonstration system processes game frames through several stages:

1. **Raw Frame Capture**: Direct capture from MAMEToolkit emulator output
2. **Format Conversion**: Convert from emulator format to OpenCV-compatible arrays
3. **Video Encoding**: Compress frames using MP4V codec for storage efficiency
4. **File Output**: Write encoded video stream to filesystem

### Performance Optimization

**Real-time Processing**:
- Frame capture operates at game native frame rate
- Minimal processing overhead to avoid gameplay lag
- Efficient memory management for continuous recording

**Storage Efficiency**:
- Compressed video format reduces file size
- Configurable quality settings balance size vs. clarity
- Automatic cleanup of temporary recording buffers

Sources: Inferred from environment interface and video recording implementation patterns

---

# Page: Legal

# Legal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



This document provides comprehensive legal information for the Street Fighter A3C-ICM reinforcement learning system, including software licensing terms, third-party dependency obligations, and legal considerations for ROM usage and distribution.

## Software License

The Street Fighter A3C-ICM system is distributed under the MIT License, which grants broad permissions for use, modification, and distribution while maintaining minimal restrictions.

### License Terms

The software is licensed under the MIT License as specified in [LICENSE:1-22](). The license grants the following permissions:

| Permission | Description |
|------------|-------------|
| **Use** | Use the software for any purpose, including commercial applications |
| **Modify** | Modify the source code and create derivative works |
| **Distribute** | Distribute original or modified versions |
| **Sublicense** | Include the software in projects with different licenses |
| **Sell** | Sell copies of the software or incorporate it into commercial products |

### Copyright Information

- **Copyright Holder**: Viet Nguyen
- **Copyright Year**: 2019
- **License File**: [LICENSE:1-22]()

### MIT License Coverage

The following diagram illustrates which components of the system are covered by the MIT License:

```mermaid
graph TB
    subgraph "MIT Licensed Components"
        A["train.py"]
        B["test.py"]
        C["src/model.py"]
        D["src/process.py"]
        E["src/optimizer.py"]
        F["src/env.py"]
        G["README.md"]
        H["requirements.txt"]
    end
    
    subgraph "License Requirements"
        I["Copyright Notice Required"]
        J["License Text Required"]
        K["No Warranty Provided"]
    end
    
    subgraph "Permitted Actions"
        L["Commercial Use"]
        M["Modification"]
        N["Distribution"]
        O["Private Use"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> I
    E --> I
    F --> I
    G --> I
    H --> I
    
    I --> J
    J --> K
    
    I --> L
    I --> M
    I --> N
    I --> O
```

**Sources**: [LICENSE:1-22]()

## Third-Party Dependencies and Legal Obligations

The system relies on several external libraries and components, each with their own licensing terms that must be respected.

### Python Package Dependencies

The system's dependencies include various Python packages with different license terms:

```mermaid
graph LR
    subgraph "Core Dependencies"
        A["torch"]
        B["torchvision"]
        C["numpy"]
        D["cv2"]
        E["tensorboard"]
    end
    
    subgraph "Game Integration"
        F["MAMEToolkit"]
        G["gym"]
    end
    
    subgraph "Licensing Considerations"
        H["BSD License - torch/torchvision"]
        I["BSD License - numpy"]
        J["Apache License - cv2"]
        K["Various - MAMEToolkit"]
        L["MIT License - gym"]
    end
    
    A --> H
    B --> H
    C --> I
    D --> J
    F --> K
    G --> L
```

**Sources**: [requirements.txt]() (implied from system dependencies)

### License Compatibility Matrix

| Dependency | License Type | Compatibility with MIT | Commercial Use |
|------------|--------------|------------------------|----------------|
| PyTorch | BSD-3-Clause | ✅ Compatible | ✅ Permitted |
| NumPy | BSD-3-Clause | ✅ Compatible | ✅ Permitted |
| OpenCV | Apache 2.0 | ✅ Compatible | ✅ Permitted |
| MAMEToolkit | Various | ⚠️ Review Required | ⚠️ Review Required |
| Gym | MIT | ✅ Compatible | ✅ Permitted |

## ROM and Emulation Legal Requirements

The system requires Street Fighter ROM files to function, which introduces additional legal considerations beyond the software license.

### ROM File Legal Status

Street Fighter ROM files are copyrighted material owned by Capcom. Users must comply with the following legal requirements:

1. **Legal ROM Acquisition**: Users must obtain ROM files through legal means
2. **Copyright Compliance**: ROM files remain under Capcom's copyright
3. **Fair Use Considerations**: Research and educational use may qualify for fair use protections
4. **Commercial Restrictions**: Commercial use may require additional licensing from Capcom

### Emulation Legal Framework

The system uses MAMEToolkit for game emulation, which operates under the following legal principles:

```mermaid
graph TD
    subgraph "Legal Emulation Components"
        A["MAMEToolkit - Emulator Interface"]
        B["MAME - Core Emulator"]
        C["Street Fighter ROM - Game Data"]
    end
    
    subgraph "Legal Requirements"
        D["Legally Obtained ROM Required"]
        E["MAME License Compliance"]
        F["Educational/Research Use"]
        G["No Commercial Distribution of ROM"]
    end
    
    subgraph "User Responsibilities"
        H["Verify ROM Legality"]
        I["Respect Capcom Copyright"]
        J["Comply with Local Laws"]
    end
    
    A --> D
    B --> E
    C --> F
    C --> G
    
    D --> H
    E --> H
    F --> I
    G --> I
    
    H --> J
    I --> J
```

**Sources**: [src/env.py]() (MAMEToolkit integration)

## Distribution and Usage Terms

### Permitted Distribution

Under the MIT License, the following distribution activities are permitted:

- **Source Code Distribution**: Complete source code with license notice
- **Binary Distribution**: Compiled versions with license notice
- **Modified Versions**: Derivative works with appropriate attribution
- **Commercial Distribution**: Sale or commercial use with license compliance

### Required Attribution

All distributions must include:

1. **Copyright Notice**: As specified in [LICENSE:3]()
2. **License Text**: Complete MIT license text from [LICENSE:1-22]()
3. **Disclaimer**: Warranty and liability disclaimers

### Usage Restrictions

While the MIT License is permissive, users must consider:

- **ROM File Legality**: Ensure legal acquisition of game ROM files
- **Emulator Compliance**: Comply with MAME and MAMEToolkit licensing terms
- **Academic/Research Use**: Document research purposes if applicable
- **Commercial Considerations**: Seek legal counsel for commercial applications involving copyrighted game content

### Legal Compliance Checklist

| Requirement | Status | Action Required |
|-------------|--------|-----------------|
| Include MIT license text | ✅ | Copy [LICENSE:1-22]() |
| Maintain copyright notice | ✅ | Include © 2019 Viet Nguyen |
| Verify ROM legality | ⚠️ | User responsibility |
| Review dependency licenses | ⚠️ | Check third-party terms |
| Document research use | ⚠️ | If applicable |

**Sources**: [LICENSE:1-22]()

## Disclaimer and Liability

As specified in the MIT License, the software is provided "AS IS" without warranty of any kind. The license explicitly states that the authors shall not be liable for any claims, damages, or other liability arising from the use of the software.

This disclaimer applies to all components of the Street Fighter A3C-ICM system covered by the MIT License, but does not extend to third-party dependencies or copyrighted ROM files, which remain subject to their respective terms and conditions.

**Sources**: [LICENSE:14-21]()