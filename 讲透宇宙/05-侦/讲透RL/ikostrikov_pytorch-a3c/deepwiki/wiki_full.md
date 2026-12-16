# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides an overview of the pytorch-a3c repository, a PyTorch implementation of the Asynchronous Advantage Actor-Critic (A3C) reinforcement learning algorithm. This page covers the system's purpose, high-level architecture, and key components. For detailed algorithm background and comparisons to other RL methods, see [Algorithm Background](#1.2). For specific usage instructions and command-line arguments, see [Getting Started](#1.1).

## System Overview

The pytorch-a3c repository implements the A3C algorithm from the paper "Asynchronous Methods for Deep Reinforcement Learning" using PyTorch's multiprocessing capabilities. The system trains an ActorCritic neural network to play Atari games by running multiple asynchronous training processes that share a common model and optimizer.

Unlike synchronous methods like A2C, this implementation uses truly asynchronous updates where each training process (`train.py`) independently collects experience and applies gradients to shared parameters without waiting for other processes. The system includes a continuous evaluation process (`test.py`) that monitors training progress and provides performance metrics.

**Key Features:**
- Asynchronous multiprocess training with shared memory
- Custom `SharedAdam` optimizer with shared statistics
- Continuous evaluation and performance monitoring
- Atari environment preprocessing and frame stacking
- LSTM-based temporal memory for partial observability

Sources: [README.md:1-45]()

## System Architecture

The following diagram illustrates the high-level architecture showing how the main components interact:

### Process Orchestration and Shared Resources

```mermaid
graph TB
    subgraph "Main Process"
        main_py["main.py"]
        shared_model["shared_model (ActorCritic)"]
        shared_optimizer["SharedAdam optimizer"]
        counter["mp.Value counter"]
        lock["mp.Lock"]
    end
    
    subgraph "Training Processes"
        train_0["train.py rank=0"]
        train_1["train.py rank=1"] 
        train_n["train.py rank=n"]
    end
    
    subgraph "Evaluation Process"
        test_py["test.py"]
    end
    
    subgraph "Environment Layer"
        envs_py["envs.py"]
        atari_envs["Atari Environments"]
    end
    
    main_py --> shared_model
    main_py --> shared_optimizer
    main_py --> counter
    main_py --> lock
    
    main_py --> train_0
    main_py --> train_1
    main_py --> train_n
    main_py --> test_py
    
    train_0 -.-> shared_model
    train_1 -.-> shared_model
    train_n -.-> shared_model
    test_py -.-> shared_model
    
    train_0 -.-> shared_optimizer
    train_1 -.-> shared_optimizer
    train_n -.-> shared_optimizer
    
    train_0 --> envs_py
    train_1 --> envs_py
    train_n --> envs_py
    test_py --> envs_py
    
    envs_py --> atari_envs
```

This architecture demonstrates the core A3C design where `main.py` orchestrates multiple training processes that asynchronously update shared parameters. Each training process runs independently, collecting experience and applying gradients without synchronization barriers.

Sources: [README.md:32-37]()

## Core Components and Responsibilities

The system consists of several key components, each with distinct responsibilities:

### Component Overview

```mermaid
graph LR
    subgraph "Process Management"
        main_py["main.py<br/>Process orchestration<br/>Shared memory setup"]
    end
    
    subgraph "Training Components"
        train_py["train.py<br/>A3C training loop<br/>Experience collection<br/>GAE computation"]
        model_py["model.py<br/>ActorCritic network<br/>CNN + LSTM + heads"]
    end
    
    subgraph "Evaluation"
        test_py["test.py<br/>Performance monitoring<br/>Anti-sticking mechanism"]
    end
    
    subgraph "Supporting Systems"
        my_optim_py["my_optim.py<br/>SharedAdam optimizer<br/>Shared statistics"]
        envs_py["envs.py<br/>Environment wrappers<br/>Frame preprocessing"]
    end
    
    main_py --> train_py
    main_py --> test_py
    train_py --> model_py
    train_py --> my_optim_py
    train_py --> envs_py
    test_py --> model_py
    test_py --> envs_py
```

### Component Responsibilities

| Component | Primary Responsibility | Key Functions |
|-----------|----------------------|---------------|
| `main.py` | Process orchestration and shared memory setup | Spawning processes, initializing shared resources |
| `train.py` | Core A3C training loop implementation | Experience collection, GAE computation, gradient sharing |
| `model.py` | ActorCritic neural network architecture | CNN feature extraction, LSTM temporal processing, policy/value heads |
| `test.py` | Continuous evaluation and performance monitoring | Episode execution, reward tracking, anti-sticking |
| `my_optim.py` | Shared memory optimizer with distributed statistics | Parameter updates across processes |
| `envs.py` | Environment preprocessing and wrapper utilities | Frame preprocessing, observation normalization |

Sources: [README.md:1-45]()

## Key System Characteristics

### Asynchronous Training Architecture

The system implements true asynchronous training where each process operates independently:

- **No Synchronization Barriers**: Training processes don't wait for each other
- **Shared Parameter Updates**: Gradients are applied directly to shared model parameters
- **Independent Experience Collection**: Each process maintains its own environment instance
- **Continuous Evaluation**: A separate evaluation process runs concurrently with training

### Shared Memory Design

The implementation uses PyTorch's multiprocessing capabilities to enable parameter sharing:

- **Shared Model Parameters**: All processes share the same `ActorCritic` model instance
- **Shared Optimizer State**: The `SharedAdam` optimizer maintains shared statistics across processes
- **Global Step Counter**: A shared counter tracks total training steps across all processes
- **Process Coordination**: Minimal locking is used only for critical sections

### Environment Integration

The system is specifically designed for Atari environments with appropriate preprocessing:

- **Frame Preprocessing**: Environments are wrapped with resizing, grayscale conversion, and frame stacking
- **Deterministic Variants**: Focuses on deterministic Atari games like `PongDeterministic-v4`
- **Performance Optimization**: Includes optimizations for efficient environment interaction

Sources: [README.md:1-45]()

## Algorithm Implementation Notes

This implementation follows the original A3C paper closely but includes several practical improvements:

- **Shared Optimizer Statistics**: Unlike some implementations, this uses shared Adam statistics as described in the original paper
- **Generalized Advantage Estimation (GAE)**: Implements GAE for better variance reduction in advantage computation
- **Gradient Clipping**: Includes gradient clipping for training stability
- **Entropy Regularization**: Adds entropy bonus to encourage exploration

The author recommends considering A2C, PPO, or ACKTR for most use cases, as they often perform better than A3C in practice. This implementation is valuable for research requiring specifically asynchronous methods or for understanding the A3C algorithm in detail.

Sources: [README.md:19-25]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides instructions for running the A3C training system, including command-line usage, configuration options, and expected behavior. It covers the practical aspects of executing the training process and interpreting results.

For information about the A3C algorithm theory and background, see [Algorithm Background](#1.2). For detailed system architecture information, see [System Architecture](#2).

## Prerequisites

The system requires Python 3 and is designed to work with Atari environments through OpenAI Gym. The implementation uses PyTorch for neural network operations and multiprocessing for parallel training.

**Python Version**: Python 3 is required as specified in the usage documentation.

**Dependencies**: The system depends on PyTorch, OpenAI Gym, and Atari environment packages for proper operation.

Sources: [README.md:33]()

## Basic Usage

The primary entry point for training is through `main.py`, which orchestrates the multiprocess A3C training system:

```bash
python3 main.py --env-name "PongDeterministic-v4" --num-processes 16
```

This command launches 16 parallel training processes plus one evaluation process running in a separate thread, for a total of 17 concurrent processes.

### Command Structure Mapping

```mermaid
graph LR
    CMD["python3 main.py --env-name PongDeterministic-v4 --num-processes 16"]
    MAIN["main.py"]
    ARGS["ArgumentParser"]
    PROCS["Process Spawning"]
    TRAIN["train.py processes"]
    EVAL["test.py process"]
    
    CMD --> MAIN
    MAIN --> ARGS
    ARGS --> PROCS
    PROCS --> TRAIN
    PROCS --> EVAL
    
    TRAIN --> |"rank 0-15"| TRAIN
    EVAL --> |"evaluation thread"| EVAL
```

Sources: [README.md:32-37]()

## Process Architecture Overview

When executed, the system creates a multiprocess architecture where training and evaluation run concurrently:

```mermaid
graph TB
    MAIN["main.py<br/>Process Orchestrator"]
    
    subgraph TRAINING["Training Processes"]
        T0["train.py rank=0"]
        T1["train.py rank=1"] 
        TN["train.py rank=N-1"]
    end
    
    subgraph EVALUATION["Evaluation Process"]
        TEST["test.py<br/>separate thread"]
    end
    
    subgraph SHARED["Shared Resources"]
        MODEL["shared_model<br/>ActorCritic"]
        OPTIM["shared_optimizer<br/>SharedAdam"] 
        COUNTER["global_step<br/>mp.Value"]
    end
    
    MAIN --> TRAINING
    MAIN --> EVALUATION
    MAIN --> SHARED
    
    TRAINING -.-> MODEL
    TRAINING -.-> OPTIM
    TRAINING -.-> COUNTER
    
    EVALUATION -.-> MODEL
```

Sources: [README.md:37]()

## Configuration Options

The system accepts several command-line arguments for customization:

| Argument | Purpose | Example Value |
|----------|---------|---------------|
| `--env-name` | Specifies the Atari environment | `"PongDeterministic-v4"` |
| `--num-processes` | Number of parallel training processes | `16` |

Additional configuration options are available through `main.py` argument parsing, though specific details would require examination of the argument parser implementation.

Sources: [README.md:34]()

## Training Examples

### Pong Training
```bash
python3 main.py --env-name "PongDeterministic-v4" --num-processes 16
```

**Expected Behavior**: Converges in approximately 15 minutes with 16 processes. The training progress can be monitored through console output and evaluation metrics.

### Breakout Training  
```bash
python3 main.py --env-name "BreakoutDeterministic-v4" --num-processes 16
```

**Expected Behavior**: Requires several hours for convergence, significantly longer than Pong due to the game's complexity.

Sources: [README.md:41-44]()

## System Startup Sequence

The execution flow follows this pattern:

```mermaid
graph TD
    START["python3 main.py"]
    PARSE["Parse Arguments"]
    SETUP["Setup Shared Resources"]
    SPAWN["Spawn Training Processes"]
    LAUNCH["Launch Evaluation Thread"]
    RUN["Concurrent Training/Evaluation"]
    
    START --> PARSE
    PARSE --> SETUP
    SETUP --> SPAWN
    SPAWN --> LAUNCH
    LAUNCH --> RUN
    
    subgraph SETUP_DETAIL["Shared Resource Setup"]
        SM["shared_model = ActorCritic()"]
        SO["shared_optimizer = SharedAdam()"]
        SC["shared_counter = mp.Value()"]
    end
    
    SETUP --> SETUP_DETAIL
```

Sources: [README.md:32-37]()

## Performance Monitoring

During training, the system provides several indicators of progress:

- **Episode Rewards**: Tracked by the evaluation process running in `test.py`
- **Training Steps**: Maintained by the global step counter shared across processes
- **Process Coordination**: Managed through shared memory and synchronization primitives

The evaluation process runs continuously alongside training, providing real-time performance feedback without interrupting the training processes.

Sources: [README.md:37](), [README.md:41-44]()

## Troubleshooting Common Issues

**Python Version**: Ensure Python 3 is being used, as Python 2 is not supported.

**Memory Usage**: With 16+ processes running concurrently, monitor system memory usage to prevent resource exhaustion.

**Environment Installation**: Verify that Atari environments are properly installed and accessible through OpenAI Gym.

Sources: [README.md:33]()

---

# Page: Algorithm Background

# Algorithm Background

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the Asynchronous Advantage Actor Critic (A3C) algorithm implemented in this codebase, its core algorithmic principles, and how it compares to alternative reinforcement learning methods. This covers the theoretical foundation that drives the system architecture and implementation choices.

For information about the specific neural network architecture, see [ActorCritic Model](#3.2). For details about the multiprocess implementation, see [Process Management](#2.1).

## A3C Algorithm Overview

A3C is an asynchronous variant of the Actor-Critic method that runs multiple training agents in parallel, each interacting with separate environment instances. The key innovation is that agents perform gradient updates asynchronously to a shared global model without explicit synchronization barriers.

### Core Algorithmic Principles

The algorithm combines three main concepts:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| **Actor-Critic** | Policy optimization with value function baseline | `ActorCritic` class in [model.py]() |
| **Advantage Estimation** | Reduces variance in policy gradient estimates | GAE computation in [train.py]() |
| **Asynchronous Updates** | Parallelizes learning across multiple agents | `SharedAdam` optimizer in [my_optim.py]() |

### A3C vs Synchronous Methods

```mermaid
graph TD
    subgraph "A3C_Architecture" ["A3C (This Implementation)"]
        A3C_Agent1["train.py rank=0"]
        A3C_Agent2["train.py rank=1"] 
        A3C_AgentN["train.py rank=N"]
        A3C_Shared["shared_model + SharedAdam"]
        
        A3C_Agent1 -.->|"async gradients"| A3C_Shared
        A3C_Agent2 -.->|"async gradients"| A3C_Shared
        A3C_AgentN -.->|"async gradients"| A3C_Shared
    end
    
    subgraph "A2C_Architecture" ["A2C (Synchronous Alternative)"]
        A2C_Collector["Experience Collector"]
        A2C_Batch["Batched Updates"]
        A2C_Model["Single Model"]
        
        A2C_Collector --> A2C_Batch
        A2C_Batch --> A2C_Model
    end
    
    A3C_Architecture -.->|"compared to"| A2C_Architecture
```

**A3C Algorithm Flow in Code**
```mermaid
graph TB
    subgraph "Individual_Worker" ["train.py Worker Process"]
        Init["load_state_dict from shared_model"]
        Collect["collect num_steps experiences"]
        GAE["compute GAE advantages"]
        Loss["actor_loss + value_loss + entropy_loss"]
        Backward["loss.backward()"]
        Share["ensure_shared_grads()"]
        Update["optimizer.step()"]
        
        Init --> Collect
        Collect --> GAE
        GAE --> Loss
        Loss --> Backward
        Backward --> Share
        Share --> Update
        Update --> Init
    end
    
    subgraph "Shared_Resources" ["Shared Memory"]
        SharedModel["shared_model parameters"]
        SharedOpt["SharedAdam state"]
    end
    
    Share -.->|"gradient sharing"| SharedModel
    Update -.->|"parameter updates"| SharedOpt
    Init -.->|"parameter sync"| SharedModel
```

Sources: [README.md:3-6](), [README.md:19-25]()

## Key Algorithmic Components

### Generalized Advantage Estimation (GAE)

The implementation uses GAE-λ to compute advantage estimates, which balances bias and variance in policy gradient estimates:

```
A_t^GAE = Σ(γλ)^l δ_{t+l}
where δ_t = r_t + γV(s_{t+1}) - V(s_t)
```

This is implemented in the training loop within [train.py]() where experiences are collected over `num_steps` and advantages are computed using the value function predictions.

### Actor-Critic Loss Function

The total loss combines three components:

| Loss Component | Formula | Purpose |
|----------------|---------|---------|
| **Policy Loss** | `-log π(a_t|s_t) * A_t` | Gradient ascent on policy |
| **Value Loss** | `(V(s_t) - R_t)²` | Value function regression |
| **Entropy Loss** | `-H(π(·|s_t))` | Exploration encouragement |

### Asynchronous Parameter Sharing

```mermaid
graph LR
    subgraph "Worker_Process" ["train.py Process"]
        LocalModel["local ActorCritic model"]
        Gradients["computed gradients"]
        EnsureShared["ensure_shared_grads()"]
    end
    
    subgraph "Shared_Memory" ["Process-Shared Resources"]  
        SharedParams["shared_model.parameters()"]
        SharedOptim["SharedAdam optimizer"]
    end
    
    LocalModel -->|"forward/backward"| Gradients
    Gradients -->|"copy to shared"| EnsureShared
    EnsureShared -.->|"gradient update"| SharedParams
    SharedOptim -.->|"parameter sync"| LocalModel
```

The `ensure_shared_grads` function copies gradients from local model parameters to the shared model, enabling the `SharedAdam` optimizer to perform updates that are immediately visible to all worker processes.

Sources: [train.py](), [my_optim.py](), [model.py]()

## Advantages and Disadvantages

### A3C Advantages

1. **Data Efficiency**: Multiple agents collect diverse experiences simultaneously
2. **Decorrelated Updates**: Asynchronous updates reduce correlation between gradient updates
3. **Scalability**: Can utilize multiple CPU cores effectively
4. **Stability**: No need for experience replay buffer management

### A3C Disadvantages

Based on the implementation author's recommendations in the README:

| Issue | Description | Alternative |
|-------|-------------|-------------|
| **Sample Efficiency** | A2C often learns faster | Use A2C from pytorch-a2c-ppo-acktr |
| **Implementation Complexity** | Multiprocess coordination overhead | Synchronous methods are simpler |
| **Debugging Difficulty** | Parallel execution makes debugging harder | Single-process methods easier to debug |

Sources: [README.md:21-25]()

## Implementation Comparison

### This A3C vs Universe Starter Agent

```mermaid
graph TB
    subgraph "This_Implementation" ["pytorch-a3c Implementation"]
        PyTorch["PyTorch Framework"]
        SharedStats["SharedAdam with shared statistics"]
        GAE_Impl["GAE advantage computation"]
    end
    
    subgraph "Universe_Starter" ["Universe Starter Agent"]
        TensorFlow["TensorFlow Framework"] 
        BasicOpt["Basic optimizer without shared stats"]
        SimpleAdv["Simple advantage estimation"]
    end
    
    PyTorch -.->|"vs"| TensorFlow
    SharedStats -.->|"key difference"| BasicOpt
    GAE_Impl -.->|"vs"| SimpleAdv
```

The key distinction is the use of an optimizer with shared statistics (`SharedAdam`) as specified in the original A3C paper, rather than basic parameter sharing used in some other implementations.

### Recommended Alternatives

The README explicitly recommends considering these alternatives before using A3C:

1. **A2C** (Advantage Actor Critic): Synchronous version that often performs better
2. **PPO** (Proximal Policy Optimization): Better for continuous control tasks  
3. **ACKTR** (Actor Critic using Kronecker-Factored Trust Region): Often outperforms both A3C and A2C

Sources: [README.md:5-6](), [README.md:21-25]()

## Algorithm Flow in This Codebase

### Training Process Flow

```mermaid
graph TD
    MainStart["main.py starts processes"]
    
    subgraph "Training_Worker" ["train.py Worker Loop"]
        SyncParams["model.load_state_dict(shared_model.state_dict())"]
        ResetEnv["env.reset()"]
        CollectExp["collect num_steps transitions"]
        ComputeGAE["compute GAE advantages"]
        ComputeLoss["policy_loss + value_loss + entropy_bonus"]
        BackwardPass["loss.backward()"]
        ShareGrads["ensure_shared_grads(model, shared_model)"]
        OptimStep["optimizer.step()"]
        
        SyncParams --> ResetEnv
        ResetEnv --> CollectExp
        CollectExp --> ComputeGAE
        ComputeGAE --> ComputeLoss
        ComputeLoss --> BackwardPass
        BackwardPass --> ShareGrads
        ShareGrads --> OptimStep
        OptimStep --> SyncParams
    end
    
    subgraph "Evaluation_Worker" ["test.py Evaluation Loop"]
        EvalSync["sync with shared_model"]
        RunEpisode["run complete episode"]
        LogRewards["log episode rewards"]
        
        EvalSync --> RunEpisode
        RunEpisode --> LogRewards
        LogRewards --> EvalSync
    end
    
    MainStart --> Training_Worker
    MainStart --> Evaluation_Worker
```

### Key Implementation Details

The algorithm implementation in this codebase follows these specific patterns:

1. **Process Initialization**: [main.py]() spawns worker processes using `torch.multiprocessing`
2. **Parameter Synchronization**: Workers periodically sync with `shared_model` using `load_state_dict`
3. **Gradient Sharing**: Custom `ensure_shared_grads` function copies gradients to shared memory
4. **Continuous Evaluation**: Separate [test.py]() process runs concurrent evaluation

Sources: [main.py](), [train.py](), [test.py]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [train.py](train.py)

</details>



This document describes the overall system design and multiprocess architecture of the pytorch-a3c implementation. It covers how the main components interact through shared memory, process coordination mechanisms, and the data flow between training and evaluation workers. For details on the A3C algorithm implementation, see [Algorithm Background](#1.2). For specific component functionality, see [Core Components](#3).

## Architecture Overview

The pytorch-a3c system implements a distributed reinforcement learning architecture where multiple training processes asynchronously update a shared neural network model. The system is designed around PyTorch's multiprocessing capabilities to achieve parallelism without requiring explicit synchronization between workers.

### High-Level System Design

```mermaid
graph TB
    subgraph "Process Orchestrator"
        main_py["main.py"]
    end
    
    subgraph "Shared Memory Resources"
        shared_model["shared_model: ActorCritic"]
        shared_optimizer["optimizer: SharedAdam"]
        counter["counter: mp.Value('i', 0)"]
        lock["lock: mp.Lock()"]
    end
    
    subgraph "Worker Processes"
        train_0["train(rank=0)"]
        train_1["train(rank=1)"]
        train_n["train(rank=n)"]
        test_process["test()"]
    end
    
    subgraph "Environment Layer"
        env_0["create_atari_env()"]
        env_1["create_atari_env()"]
        env_n["create_atari_env()"]
        env_test["create_atari_env()"]
    end
    
    main_py --> shared_model
    main_py --> shared_optimizer
    main_py --> counter
    main_py --> lock
    
    main_py --> train_0
    main_py --> train_1
    main_py --> train_n
    main_py --> test_process
    
    train_0 --> env_0
    train_1 --> env_1
    train_n --> env_n
    test_process --> env_test
    
    train_0 -.-> shared_model
    train_1 -.-> shared_model
    train_n -.-> shared_model
    test_process -.-> shared_model
    
    train_0 -.-> shared_optimizer
    train_1 -.-> shared_optimizer
    train_n -.-> shared_optimizer
```

The system follows a master-worker pattern where `main.py` acts as the orchestrator, creating shared resources and spawning worker processes. Each worker operates independently while accessing shared model parameters.

**Sources:** [main.py:45-78](), [train.py:17-110]()

## Multiprocess Architecture

### Process Creation and Management

The system creates `args.num_processes` training workers plus one evaluation worker. Each process runs independently with its own environment instance and local model copy.

```mermaid
graph LR
    subgraph "main.py Process Creation"
        parse_args["args = parser.parse_args()"]
        create_shared["shared_model = ActorCritic()"]
        share_memory["shared_model.share_memory()"]
        create_optimizer["optimizer = SharedAdam()"]
        spawn_test["mp.Process(target=test)"]
        spawn_train["mp.Process(target=train)"]
    end
    
    parse_args --> create_shared
    create_shared --> share_memory
    share_memory --> create_optimizer
    create_optimizer --> spawn_test
    create_optimizer --> spawn_train
```

The process spawning occurs in [main.py:68-77](), where the test process is created first, followed by training processes in a loop. Each training process receives a unique `rank` parameter for seeding and identification.

**Sources:** [main.py:68-77](), [main.py:53-61]()

### Process Synchronization Mechanisms

The system uses several synchronization primitives to coordinate between processes:

| Mechanism | Type | Purpose | Location |
|-----------|------|---------|----------|
| `counter` | `mp.Value('i', 0)` | Global step counting | [main.py:65]() |
| `lock` | `mp.Lock()` | Protect counter updates | [main.py:66]() |
| `shared_model.share_memory()` | PyTorch tensor sharing | Parameter synchronization | [main.py:55]() |
| `optimizer.share_memory()` | Custom SharedAdam | Gradient sharing | [main.py:61]() |

The `counter` tracks global training steps across all processes, protected by the `lock` during increments in [train.py:66-67](). This enables monitoring training progress and early termination conditions.

**Sources:** [main.py:65-66](), [train.py:66-67]()

## Shared Memory Design

### Model Parameter Sharing

The core innovation is the shared `ActorCritic` model that allows asynchronous parameter updates. Each training worker maintains a local copy but periodically synchronizes with the shared version.

```mermaid
graph TD
    subgraph "Shared Memory Space"
        shared_params["shared_model.parameters()"]
        shared_state["shared_model.state_dict()"]
    end
    
    subgraph "Training Process 1"
        local_model_1["model = ActorCritic()"]
        load_state_1["model.load_state_dict()"]
        compute_grads_1["loss.backward()"]
        share_grads_1["ensure_shared_grads()"]
    end
    
    subgraph "Training Process 2"
        local_model_2["model = ActorCritic()"]
        load_state_2["model.load_state_dict()"]
        compute_grads_2["loss.backward()"]
        share_grads_2["ensure_shared_grads()"]
    end
    
    shared_state --> load_state_1
    shared_state --> load_state_2
    
    share_grads_1 --> shared_params
    share_grads_2 --> shared_params
    
    compute_grads_1 --> share_grads_1
    compute_grads_2 --> share_grads_2
```

The synchronization pattern follows these steps:
1. Load shared parameters: `model.load_state_dict(shared_model.state_dict())` [train.py:37]()
2. Compute local gradients through backpropagation [train.py:105]()
3. Copy gradients to shared model: `ensure_shared_grads(model, shared_model)` [train.py:108]()
4. Apply updates via shared optimizer [train.py:109]()

**Sources:** [train.py:37](), [train.py:105](), [train.py:108-109](), [train.py:9-14]()

### SharedAdam Optimizer

The custom `SharedAdam` optimizer from `my_optim.py` enables distributed parameter updates. Unlike standard optimizers, it maintains shared momentum buffers across processes.

```mermaid
graph LR
    subgraph "SharedAdam Architecture"
        shared_params["shared_model.parameters()"]
        shared_state["optimizer.state (shared)"]
        step_method["optimizer.step()"]
    end
    
    subgraph "Process 1 Gradients"
        grad_1["param.grad from process 1"]
    end
    
    subgraph "Process 2 Gradients"
        grad_2["param.grad from process 2"]
    end
    
    grad_1 --> step_method
    grad_2 --> step_method
    step_method --> shared_params
    step_method --> shared_state
```

The `ensure_shared_grads` function [train.py:9-14]() copies computed gradients from local models to the shared model, enabling the `SharedAdam` optimizer to apply updates to shared parameters.

**Sources:** [main.py:60-61](), [train.py:9-14](), [train.py:108-109]()

## Process Coordination Flow

### Training Worker Lifecycle

Each training worker follows a continuous loop with periodic synchronization points:

```mermaid
graph TD
    start["Process Start"]
    seed["torch.manual_seed(args.seed + rank)"]
    create_env["env = create_atari_env()"]
    create_model["model = ActorCritic()"]
    
    sync_point["model.load_state_dict(shared_model.state_dict())"]
    collect_exp["Collect num_steps experience"]
    compute_loss["Compute policy + value loss"]
    backprop["loss.backward()"]
    share_grads["ensure_shared_grads()"]
    update["optimizer.step()"]
    increment["counter.value += 1"]
    
    start --> seed
    seed --> create_env
    create_env --> create_model
    create_model --> sync_point
    sync_point --> collect_exp
    collect_exp --> compute_loss
    compute_loss --> backprop
    backprop --> share_grads
    share_grads --> update
    update --> increment
    increment --> sync_point
```

The critical synchronization occurs at [train.py:37]() where workers load the latest shared parameters before each training iteration. This ensures workers benefit from updates made by other processes.

**Sources:** [train.py:17-110](), [train.py:37](), [train.py:66-67]()

### Evaluation Process Integration

The evaluation process runs independently, periodically loading shared model parameters to assess performance:

```mermaid
graph LR
    subgraph "test.py Process"
        load_shared["model.load_state_dict(shared_model.state_dict())"]
        run_episode["Run evaluation episode"]
        log_results["Print reward, FPS metrics"]
        check_stuck["Anti-sticking mechanism"]
    end
    
    subgraph "Shared Resources"
        shared_model_test["shared_model"]
        counter_test["counter.value"]
    end
    
    shared_model_test --> load_shared
    counter_test --> check_stuck
    load_shared --> run_episode
    run_episode --> log_results
    log_results --> check_stuck
    check_stuck --> load_shared
```

The evaluation worker accesses `counter.value` to monitor global training progress and implements an anti-sticking mechanism to detect when training has stalled.

**Sources:** [main.py:68-70](), [test.py]() (referenced but not provided in full)

This architecture enables scalable asynchronous learning where adding more training processes increases parallelism without requiring complex coordination protocols. The shared memory design minimizes communication overhead while maintaining consistency through the synchronized parameter updates.

---

# Page: Process Management

# Process Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)

</details>



## Purpose and Scope

This document describes how the A3C system orchestrates multiple concurrent processes for asynchronous training and evaluation. The process management is centralized in `main.py`, which creates shared memory resources, spawns worker processes, and coordinates their execution.

For details about the shared memory architecture that enables cross-process communication, see [Shared Memory Design](#2.2). For information about the training algorithm executed within worker processes, see [Training System](#3.1).

## Process Orchestration Overview

The A3C implementation uses PyTorch's multiprocessing capabilities to create a distributed training system where multiple worker processes train asynchronously on the same shared model. The `main.py` module serves as the process orchestrator, managing the lifecycle of all worker processes.

### Process Orchestration Flow

```mermaid
flowchart TD
    START["main.py execution"] --> PARSE["argparse configuration"]
    PARSE --> ENV_SETUP["create_atari_env()"]
    ENV_SETUP --> MODEL_CREATE["ActorCritic() instantiation"]
    MODEL_CREATE --> MODEL_SHARE["shared_model.share_memory()"]
    MODEL_SHARE --> OPT_CREATE["SharedAdam() instantiation"]
    OPT_CREATE --> OPT_SHARE["optimizer.share_memory()"]
    OPT_SHARE --> SYNC_PRIMITIVES["mp.Value('i', 0) counter<br/>mp.Lock() creation"]
    SYNC_PRIMITIVES --> TEST_PROC["mp.Process(target=test)"]
    TEST_PROC --> TRAIN_PROCS["mp.Process(target=train)<br/>for each rank"]
    TRAIN_PROCS --> START_ALL["p.start() for all processes"]
    START_ALL --> JOIN_ALL["p.join() for completion"]
```

Sources: [main.py:45-77]()

## Shared Resource Initialization

Before spawning worker processes, `main.py` establishes shared resources that all processes will access concurrently. This setup is critical for the asynchronous nature of the A3C algorithm.

### Shared Memory Architecture Setup

```mermaid
graph TB
    subgraph MAIN_PROCESS["Main Process (main.py)"]
        SHARED_MODEL["shared_model = ActorCritic()<br/>shared_model.share_memory()"]
        SHARED_OPT["optimizer = SharedAdam()<br/>optimizer.share_memory()"]
        COUNTER["counter = mp.Value('i', 0)"]
        LOCK["lock = mp.Lock()"]
    end
    
    subgraph PROCESS_ARGS["Process Arguments"]
        TRAIN_ARGS["args=(rank, args, shared_model,<br/>counter, lock, optimizer)"]
        TEST_ARGS["args=(args.num_processes, args,<br/>shared_model, counter)"]
    end
    
    SHARED_MODEL --> TRAIN_ARGS
    SHARED_MODEL --> TEST_ARGS
    SHARED_OPT --> TRAIN_ARGS
    COUNTER --> TRAIN_ARGS
    COUNTER --> TEST_ARGS
    LOCK --> TRAIN_ARGS
```

Sources: [main.py:53-66]()

| Resource | Type | Purpose | Shared Method |
|----------|------|---------|---------------|
| `shared_model` | `ActorCritic` | Neural network parameters | `share_memory()` |
| `optimizer` | `SharedAdam` | Gradient accumulation state | `share_memory()` |
| `counter` | `mp.Value('i', 0)` | Global step tracking | Inherently shared |
| `lock` | `mp.Lock()` | Thread-safe counter access | Inherently shared |

## Process Creation and Management

The system creates `args.num_processes + 1` total processes: one evaluation process and `args.num_processes` training processes. Each process receives specific arguments tailored to its role.

### Process Spawning Pattern

```mermaid
sequenceDiagram
    participant MAIN as "main.py"
    participant MP as "mp.Process"
    participant TEST_FUNC as "test() function"
    participant TRAIN_FUNC as "train() function"
    
    MAIN->>MP: Process(target=test, args=test_args)
    MP->>TEST_FUNC: Spawn evaluation process
    
    loop for rank in range(args.num_processes)
        MAIN->>MP: Process(target=train, args=train_args)
        MP->>TRAIN_FUNC: Spawn training process with rank
    end
    
    Note over MAIN: All processes added to processes[] list
    
    loop for each process
        MAIN->>MP: p.start()
    end
    
    loop for each process
        MAIN->>MP: p.join()
    end
```

Sources: [main.py:68-77]()

## Process Coordination Mechanisms

The system uses two primary mechanisms for coordinating between processes: a shared counter for tracking global training steps and a lock for ensuring thread-safe access to the counter.

### Synchronization Primitives

The `counter` is implemented as `mp.Value('i', 0)`, which creates a shared integer that all processes can access and modify. The `lock` ensures that counter increments are atomic operations, preventing race conditions.

```mermaid
graph LR
    subgraph SYNC_SETUP["Synchronization Setup"]
        COUNTER_INIT["counter = mp.Value('i', 0)"]
        LOCK_INIT["lock = mp.Lock()"]
    end
    
    subgraph WORKER_USAGE["Worker Process Usage"]
        LOCK_ACQUIRE["with lock:"]
        COUNTER_INCREMENT["counter.value += 1"]
        STEP_CHECK["if counter.value > max_steps"]
    end
    
    COUNTER_INIT --> WORKER_USAGE
    LOCK_INIT --> LOCK_ACQUIRE
    LOCK_ACQUIRE --> COUNTER_INCREMENT
    COUNTER_INCREMENT --> STEP_CHECK
```

Sources: [main.py:65-66]()

## Configuration and Environment Setup

Process management is configured through command-line arguments parsed by `argparse`. Key parameters affecting process behavior include:

| Parameter | Default | Effect on Process Management |
|-----------|---------|------------------------------|
| `--num-processes` | 4 | Number of training worker processes |
| `--seed` | 1 | Random seed for reproducibility across processes |
| `--no-shared` | False | Disables shared optimizer (optimizer=None) |

The system also sets environment variables that affect multiprocessing behavior:
- `OMP_NUM_THREADS = '1'`: Prevents OpenMP from creating additional threads
- `CUDA_VISIBLE_DEVICES = ""`: Forces CPU-only execution for compatibility

Sources: [main.py:18-47]()

## Process Lifecycle Management

Each process follows a specific lifecycle managed by the main orchestrator. The system uses a join pattern to ensure all processes complete before the main process terminates.

### Process State Management

```mermaid
stateDiagram-v2
    [*] --> CREATED: mp.Process(target, args)
    CREATED --> RUNNING: p.start()
    RUNNING --> ACTIVE: Function execution
    ACTIVE --> COMPLETED: Function return
    COMPLETED --> JOINED: p.join()
    JOINED --> [*]
    
    note right of ACTIVE: train() or test() execution
    note right of JOINED: Main process waits here
```

The join operation at [main.py:76-77]() ensures that the main process blocks until all worker processes have completed their execution, providing clean process termination.

Sources: [main.py:63-77]()

---

# Page: Shared Memory Design

# Shared Memory Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [main.py](main.py)
- [my_optim.py](my_optim.py)

</details>



This document explains the shared memory architecture that enables asynchronous parameter updates across multiple training processes in the A3C implementation. This covers the design patterns and mechanisms for sharing model parameters and optimizer state between processes.

For information about process orchestration and spawning, see [Process Management](#2.1). For implementation details of the shared optimizer, see [SharedAdam Optimizer](#4.2).

## Overview

The A3C algorithm requires multiple worker processes to share model parameters and optimizer state while training asynchronously. This implementation uses PyTorch's multiprocessing capabilities to create shared memory regions that allow efficient parameter synchronization without explicit message passing.

```mermaid
graph TB
    subgraph "Main Process Memory Space"
        SM["shared_model: ActorCritic"]
        SO["SharedAdam optimizer"]
        SC["mp.Value counter"]
        SL["mp.Lock"]
    end
    
    subgraph "Worker Process 1"
        M1["local_model: ActorCritic"]
        G1["gradients"]
    end
    
    subgraph "Worker Process 2" 
        M2["local_model: ActorCritic"]
        G2["gradients"]
    end
    
    subgraph "Evaluation Process"
        ME["local_model: ActorCritic"]
    end
    
    M1 -.->|"load_state_dict()"| SM
    M2 -.->|"load_state_dict()"| SM
    ME -.->|"load_state_dict()"| SM
    
    G1 -.->|"shared_grads"| SO
    G2 -.->|"shared_grads"| SO
    
    SO -.->|"parameter updates"| SM
    
    SC -.->|"global step tracking"| M1
    SC -.->|"global step tracking"| M2
    
    SL -.->|"thread-safe access"| SC
```

**Shared Memory Architecture Overview**

Sources: [main.py:53-66](), [my_optim.py:26-32]()

## Shared Model Parameters

The `shared_model` is an `ActorCritic` instance that lives in the main process and provides a centralized parameter store. Worker processes create local model copies and periodically synchronize with the shared model.

| Component | Purpose | Memory Sharing Method |
|-----------|---------|----------------------|
| `shared_model.parameters()` | Central parameter storage | `share_memory()` on tensors |
| Local model parameters | Process-specific computation | `load_state_dict()` from shared |
| Parameter gradients | Gradient accumulation | `ensure_shared_grads()` utility |

The shared model is created in the main process and made shareable:

```mermaid
sequenceDiagram
    participant MP as "Main Process"
    participant SM as "shared_model"
    participant W1 as "Worker 1"
    participant W2 as "Worker 2"
    
    MP->>SM: "ActorCritic(...)"
    MP->>SM: "share_memory()"
    
    par Worker 1 Training
        W1->>SM: "load_state_dict()"
        W1->>W1: "forward/backward pass"
        W1->>SM: "ensure_shared_grads()"
    and Worker 2 Training  
        W2->>SM: "load_state_dict()"
        W2->>W2: "forward/backward pass"
        W2->>SM: "ensure_shared_grads()"
    end
```

**Model Parameter Sharing Sequence**

Sources: [main.py:53-55]()

## Shared Optimizer State

The `SharedAdam` optimizer maintains shared state tensors that accumulate momentum and variance estimates across all worker processes. This enables consistent parameter updates despite asynchronous training.

```mermaid
graph LR
    subgraph "SharedAdam State"
        STEP["state['step']: torch.Tensor"]
        AVG["state['exp_avg']: torch.Tensor"] 
        AVGSQ["state['exp_avg_sq']: torch.Tensor"]
    end
    
    subgraph "Worker Processes"
        W1["Worker 1<br/>Gradients"]
        W2["Worker 2<br/>Gradients"]
        WN["Worker N<br/>Gradients"]
    end
    
    W1 -.->|"optimizer.step()"| STEP
    W2 -.->|"optimizer.step()"| STEP
    WN -.->|"optimizer.step()"| STEP
    
    W1 -.->|"momentum update"| AVG
    W2 -.->|"momentum update"| AVG
    WN -.->|"momentum update"| AVG
    
    W1 -.->|"variance update"| AVGSQ
    W2 -.->|"variance update"| AVGSQ
    WN -.->|"variance update"| AVGSQ
```

**SharedAdam State Tensors**

The optimizer state is initialized with shared memory tensors during construction:

| State Tensor | Purpose | Initialization |
|--------------|---------|----------------|
| `state['step']` | Step counter per parameter | `torch.zeros(1)` |
| `state['exp_avg']` | Exponential moving average of gradients | `p.data.new().resize_as_(p.data).zero_()` |
| `state['exp_avg_sq']` | Exponential moving average of squared gradients | `p.data.new().resize_as_(p.data).zero_()` |

Sources: [my_optim.py:19-32]()

## Synchronization Primitives

The implementation uses minimal synchronization primitives to coordinate between processes while maintaining the asynchronous nature of A3C:

```mermaid
graph TB
    subgraph "Synchronization Objects"
        COUNTER["mp.Value('i', 0)<br/>Global step counter"]
        LOCK["mp.Lock()<br/>Counter protection"]
    end
    
    subgraph "Training Processes"
        T1["train.py rank=0"]
        T2["train.py rank=1"] 
        TN["train.py rank=N"]
    end
    
    subgraph "Evaluation Process"
        EVAL["test.py"]
    end
    
    T1 -.->|"with lock: counter.value += 1"| LOCK
    T2 -.->|"with lock: counter.value += 1"| LOCK
    TN -.->|"with lock: counter.value += 1"| LOCK
    
    LOCK -.->|"protects"| COUNTER
    
    EVAL -.->|"reads counter.value"| COUNTER
```

**Synchronization Primitive Usage**

| Primitive | Type | Purpose | Access Pattern |
|-----------|------|---------|----------------|
| `counter` | `mp.Value('i', 0)` | Global training step counter | Atomic increment with lock |
| `lock` | `mp.Lock()` | Protects counter updates | Acquired during increment only |

Sources: [main.py:65-66]()

## Memory Sharing Mechanisms

PyTorch provides the underlying mechanism for tensor sharing through the `share_memory_()` method, which maps tensor storage to shared memory regions accessible by child processes.

```mermaid
flowchart TD
    subgraph "Memory Sharing Process"
        CREATE["Create tensor in main process"]
        SHARE["Call tensor.share_memory_()"]
        FORK["Spawn child processes"]
        ACCESS["Child processes access shared tensors"]
    end
    
    subgraph "Tensor Types"
        PARAMS["Model parameters"]
        OPTIM["Optimizer state tensors"]
        SYNC["Synchronization values"]
    end
    
    CREATE --> SHARE
    SHARE --> FORK
    FORK --> ACCESS
    
    PARAMS -.-> CREATE
    OPTIM -.-> CREATE
    SYNC -.-> CREATE
```

**Memory Sharing Flow**

The sharing mechanism works through these key operations:

1. **Model Sharing**: `shared_model.share_memory()` - Makes all model parameters shareable
2. **Optimizer Sharing**: `optimizer.share_memory()` - Makes optimizer state tensors shareable  
3. **Value Sharing**: `mp.Value()` objects are inherently shareable when passed to child processes

Sources: [main.py:55,61](), [my_optim.py:26-32]()

## Local vs Shared State Interaction

Each worker process maintains a local model copy for computation efficiency while periodically synchronizing with shared state:

| Operation | Local State | Shared State | Synchronization Point |
|-----------|-------------|--------------|----------------------|
| Forward pass | Uses local parameters | N/A | Before training step |
| Backward pass | Computes local gradients | N/A | After rollout collection |
| Parameter sync | `load_state_dict()` from shared | Updates from optimizer | Start of training step |
| Gradient sharing | `ensure_shared_grads()` | Accumulates in shared model | Before optimizer step |
| Parameter update | N/A | `optimizer.step()` updates shared | After gradient sharing |

This design minimizes shared memory access while ensuring parameter consistency across all workers.

Sources: [main.py:53-61](), [my_optim.py:26-32]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)
- [test.py](test.py)
- [train.py](train.py)

</details>



This document provides an overview of the three main functional components that implement the A3C (Asynchronous Advantage Actor-Critic) algorithm in this codebase. These components work together to provide distributed reinforcement learning across multiple parallel processes.

For information about the overall system architecture and process management, see [System Architecture](#2). For details about supporting systems like environment processing and shared optimizers, see [Supporting Systems](#4).

## Component Overview

The A3C implementation consists of three core functional components that handle the primary algorithmic responsibilities:

| Component | File | Primary Responsibility | Key Features |
|-----------|------|----------------------|--------------|
| Training System | `train.py` | Execute A3C training algorithm | GAE computation, gradient sharing, experience collection |
| ActorCritic Model | `model.py` | Neural network architecture | CNN feature extraction, LSTM memory, actor/critic heads |
| Evaluation System | `test.py` | Continuous performance monitoring | Episode evaluation, anti-sticking mechanisms, FPS tracking |

## Core Component Architecture

```mermaid
graph TB
    subgraph "Core Components"
        TRAIN["train()"]
        MODEL["ActorCritic"]
        TEST["test()"]
    end
    
    subgraph "Training System - train.py"
        COLLECT["Experience Collection"]
        GAE["GAE Computation"]
        GRADSHARE["ensure_shared_grads()"]
        OPTIM["Optimizer Step"]
    end
    
    subgraph "ActorCritic Model - model.py"
        CONV["Convolutional Layers"]
        LSTM["LSTMCell"]
        ACTOR["Actor Head"]
        CRITIC["Critic Head"]
    end
    
    subgraph "Evaluation System - test.py"
        SYNC["Model Synchronization"]
        EPISODE["Episode Execution"]
        METRICS["Performance Tracking"]
        ANTISTICK["Anti-Sticking Logic"]
    end
    
    TRAIN --> MODEL
    TEST --> MODEL
    
    TRAIN --> COLLECT
    TRAIN --> GAE
    TRAIN --> GRADSHARE
    TRAIN --> OPTIM
    
    MODEL --> CONV
    MODEL --> LSTM
    MODEL --> ACTOR
    MODEL --> CRITIC
    
    TEST --> SYNC
    TEST --> EPISODE
    TEST --> METRICS
    TEST --> ANTISTICK
    
    COLLECT --> GAE
    GAE --> GRADSHARE
    GRADSHARE --> OPTIM
    
    CONV --> LSTM
    LSTM --> ACTOR
    LSTM --> CRITIC
    
    SYNC --> EPISODE
    EPISODE --> METRICS
    EPISODE --> ANTISTICK
```

**Sources:** [train.py:1-110](), [model.py:1-70](), [test.py:1-69]()

## Training System

The `train()` function in `train.py` implements the core A3C training algorithm. It operates as an asynchronous worker that collects experience trajectories and computes gradients for the shared model.

### Key Responsibilities

**Experience Collection**: The training system collects trajectories of `args.num_steps` transitions, storing values, log probabilities, rewards, and entropy terms [train.py:45-80]().

**Generalized Advantage Estimation (GAE)**: Implements GAE with lambda parameter for bias-variance tradeoff in advantage computation [train.py:89-101]():
- Computes temporal difference errors: `delta_t = rewards[i] + args.gamma * values[i + 1] - values[i]`
- Updates GAE estimates: `gae = gae * args.gamma * args.gae_lambda + delta_t`

**Gradient Sharing**: The `ensure_shared_grads()` function copies local gradients to the shared model parameters [train.py:9-14](), enabling asynchronous parameter updates across processes.

**Loss Computation**: Combines policy loss and value loss with entropy regularization:
- Policy loss: `-log_probs[i] * gae.detach() - args.entropy_coef * entropies[i]`
- Value loss: `0.5 * advantage.pow(2)`

## ActorCritic Model

The `ActorCritic` class in `model.py` defines the neural network architecture that serves as both the policy (actor) and value function (critic) approximator.

### Architecture Components

**Convolutional Feature Extractor**: Four convolutional layers with ELU activation extract spatial features from Atari frames [model.py:34-37]():
- Layer progression: `num_inputs → 32 → 32 → 32 → 32`
- Kernel size: 3x3, stride: 2, padding: 1
- Output shape: `32 * 3 * 3 = 288` features

**LSTM Memory**: An `LSTMCell` with 256 hidden units maintains temporal context across game frames [model.py:39](), enabling the agent to remember past observations.

**Dual Output Heads**: Separate linear layers produce actor and critic outputs [model.py:42-43]():
- `critic_linear`: Maps 256 LSTM features to single value estimate  
- `actor_linear`: Maps 256 LSTM features to action logits (`action_space.n` outputs)

### Forward Pass

The `forward()` method processes input through the complete pipeline [model.py:58-69]():
1. Convolutional feature extraction with ELU activations
2. Flatten to vector: `x.view(-1, 32 * 3 * 3)`  
3. LSTM processing: `hx, cx = self.lstm(x, (hx, cx))`
4. Dual head outputs: `(critic_value, actor_logits, (hx, cx))`

## Evaluation System

The `test()` function in `test.py` provides continuous evaluation of the shared model's performance during training, running episodes with the current best parameters.

### Evaluation Features

**Model Synchronization**: Periodically syncs with the shared model to evaluate current performance [test.py:34-35]():
```python
if done:
    model.load_state_dict(shared_model.state_dict())
```

**Greedy Action Selection**: Uses deterministic policy for evaluation by selecting the action with maximum probability [test.py:44-45]():
```python
prob = F.softmax(logit, dim=-1)
action = prob.max(1, keepdim=True)[1].numpy()
```

**Anti-Sticking Mechanism**: Detects when the agent gets stuck performing the same action repeatedly [test.py:28-29, 51-54]():
- Maintains action history: `actions = deque(maxlen=100)`
- Forces episode termination if all recent actions are identical: `actions.count(actions[0]) == actions.maxlen`

**Performance Monitoring**: Tracks and reports key metrics [test.py:57-61]():
- Episode rewards and lengths
- Frames per second (FPS): `counter.value / (time.time() - start_time)`
- Training steps completed: `counter.value`

## Component Data Flow

```mermaid
graph LR
    subgraph "Training Flow"
        ENV["Environment State"]
        AC_TRAIN["ActorCritic.forward()"]
        EXP["Experience Buffer"]
        GAE_COMP["GAE Computation"]
        LOSS["Loss Calculation"]
        GRAD["Gradient Computation"]
        SHARE["ensure_shared_grads()"]
    end
    
    subgraph "Evaluation Flow"
        AC_EVAL["ActorCritic.forward()"]
        ACTION["Greedy Action"]
        REWARD["Episode Reward"]
        METRICS["Performance Metrics"]
    end
    
    subgraph "Model Components"
        CONV_LAYERS["conv1-4 + ELU"]
        LSTM_CELL["LSTMCell(288, 256)"]
        ACTOR_HEAD["actor_linear(256, n_actions)"]
        CRITIC_HEAD["critic_linear(256, 1)"]
    end
    
    ENV --> AC_TRAIN
    AC_TRAIN --> EXP
    EXP --> GAE_COMP
    GAE_COMP --> LOSS
    LOSS --> GRAD
    GRAD --> SHARE
    
    AC_EVAL --> ACTION
    ACTION --> REWARD
    REWARD --> METRICS
    
    AC_TRAIN --> CONV_LAYERS
    AC_EVAL --> CONV_LAYERS
    CONV_LAYERS --> LSTM_CELL
    LSTM_CELL --> ACTOR_HEAD
    LSTM_CELL --> CRITIC_HEAD
```

**Sources:** [train.py:17-110](), [model.py:31-69](), [test.py:11-69]()

This data flow illustrates how the three core components interact: the training system collects experience using the ActorCritic model, computes gradients via GAE, and shares them with the global model, while the evaluation system provides continuous performance feedback using the same model architecture with greedy action selection.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train.py](train.py)

</details>



## Purpose and Scope

This document describes the core training system that implements the A3C (Asynchronous Advantage Actor-Critic) algorithm. The training system manages the experience collection, advantage estimation, loss computation, and gradient sharing mechanisms that enable multiple worker processes to train asynchronously on a shared model.

For information about the overall process orchestration, see [Process Management](#2.1). For details about the neural network architecture being trained, see [ActorCritic Model](#3.2). For environment preprocessing, see [Environment Processing](#4.1).

## Core Training Architecture

The training system is built around the `train()` function which implements the complete A3C training loop for a single worker process. Each worker operates independently while sharing gradients with a global model.

### Training Function Overview

```mermaid
graph TB
    subgraph "train() Function Flow"
        INIT["train(rank, args, shared_model, counter, lock, optimizer)"]
        ENV_SETUP["create_atari_env(args.env_name)"]
        MODEL_INIT["ActorCritic(env.observation_space.shape[0], env.action_space)"]
        TRAIN_LOOP["Infinite Training Loop"]
        
        INIT --> ENV_SETUP
        ENV_SETUP --> MODEL_INIT  
        MODEL_INIT --> TRAIN_LOOP
        
        subgraph "Training Loop Components"
            SYNC["model.load_state_dict(shared_model.state_dict())"]
            COLLECT["Experience Collection (num_steps)"]
            GAE["Generalized Advantage Estimation"]
            LOSS["Policy + Value Loss Computation"]
            BACKPROP["Gradient Computation + Clipping"]
            SHARE["ensure_shared_grads(model, shared_model)"]
            UPDATE["optimizer.step()"]
        end
        
        TRAIN_LOOP --> SYNC
        SYNC --> COLLECT
        COLLECT --> GAE
        GAE --> LOSS
        LOSS --> BACKPROP
        BACKPROP --> SHARE
        SHARE --> UPDATE
        UPDATE --> SYNC
    end
```

**Sources:** [train.py:17-110]()

### Worker Process Initialization

Each training worker initializes with unique random seeds and creates its own environment and model instances:

| Component | Purpose | Code Reference |
|-----------|---------|----------------|
| `torch.manual_seed(args.seed + rank)` | Ensures reproducible but different behavior per worker | [train.py:18]() |
| `create_atari_env(args.env_name)` | Creates worker-specific Atari environment | [train.py:20]() |
| `ActorCritic(env.observation_space.shape[0], env.action_space)` | Local model copy for forward passes | [train.py:23]() |

**Sources:** [train.py:17-28]()

## Experience Collection Phase

The training system collects experiences over trajectories of `args.num_steps` length. This implements the n-step temporal difference learning approach core to A3C.

### Experience Collection Loop

```mermaid
graph LR
    subgraph "Experience Collection (num_steps iterations)"
        STATE["state"]
        FORWARD["model((state.unsqueeze(0), (hx, cx)))"]
        POLICY["F.softmax(logit, dim=-1)"]
        ACTION["prob.multinomial(num_samples=1)"]
        STEP["env.step(action.numpy())"]
        STORE["Store: values, log_probs, rewards, entropies"]
        
        STATE --> FORWARD
        FORWARD --> POLICY
        POLICY --> ACTION
        ACTION --> STEP
        STEP --> STORE
        STORE --> STATE
    end
```

**Sources:** [train.py:50-79]()

### LSTM State Management

The training system maintains LSTM hidden states (`hx`, `cx`) across experience collection:

- **Episode Reset**: `cx = torch.zeros(1, 256)` and `hx = torch.zeros(1, 256)` when `done = True`
- **Continuation**: `cx = cx.detach()` and `hx = hx.detach()` to prevent gradient flow through time
- **Forward Pass**: `value, logit, (hx, cx) = model((state.unsqueeze(0), (hx, cx)))`

**Sources:** [train.py:38-43](), [train.py:52-53]()

### Experience Storage

During collection, the system accumulates four key arrays:

| Array | Content | Usage |
|-------|---------|-------|
| `values` | Value function estimates `V(s_t)` | Advantage computation |
| `log_probs` | Log probabilities of selected actions | Policy gradient |
| `rewards` | Environment rewards (clipped to [-1, 1]) | Return computation |
| `entropies` | Policy entropy for regularization | Entropy bonus |

**Sources:** [train.py:45-48](), [train.py:74-76]()

## Generalized Advantage Estimation (GAE)

The training system implements GAE to compute advantages for policy gradient updates. GAE provides a bias-variance tradeoff controlled by the `gae_lambda` parameter.

### GAE Implementation

```mermaid
graph TB
    subgraph "GAE Computation (Reverse Time Order)"
        BOOTSTRAP["R = 0 (if done) or V(s_final) (if not done)"]
        LOOP["For i in reversed(range(len(rewards)))"]
        RETURN["R = args.gamma * R + rewards[i]"]
        ADVANTAGE["advantage = R - values[i]"]
        DELTA["delta_t = rewards[i] + args.gamma * values[i+1] - values[i]"]
        GAE_UPDATE["gae = gae * args.gamma * args.gae_lambda + delta_t"]
        LOSS_UPDATE["policy_loss -= log_probs[i] * gae.detach()"]
        
        BOOTSTRAP --> LOOP
        LOOP --> RETURN
        RETURN --> ADVANTAGE
        ADVANTAGE --> DELTA
        DELTA --> GAE_UPDATE
        GAE_UPDATE --> LOSS_UPDATE
        LOSS_UPDATE --> LOOP
    end
```

**Sources:** [train.py:81-102]()

### Advantage Computation Details

The GAE computation involves several mathematical operations:

1. **Return Computation**: `R = args.gamma * R + rewards[i]` - computes discounted returns
2. **TD Error**: `delta_t = rewards[i] + args.gamma * values[i + 1] - values[i]` - temporal difference error
3. **GAE Update**: `gae = gae * args.gamma * args.gae_lambda + delta_t` - exponentially weighted advantage
4. **Bootstrap Value**: If episode is not done, `R = value.detach()` from final state prediction

**Sources:** [train.py:91-98]()

## Loss Computation

The training system computes a combined loss function with policy loss, value loss, and entropy regularization.

### Loss Components

| Loss Component | Formula | Purpose |
|----------------|---------|---------|
| **Policy Loss** | `-log_probs[i] * gae.detach()` | REINFORCE with baseline |
| **Value Loss** | `0.5 * advantage.pow(2)` | Mean squared error for value function |
| **Entropy Loss** | `-args.entropy_coef * entropies[i]` | Exploration regularization |

**Sources:** [train.py:87-101]()

### Combined Loss Function

The final loss combines all components:

```python
total_loss = policy_loss + args.value_loss_coef * value_loss
```

This combined loss is then backpropagated with gradient clipping applied via `torch.nn.utils.clip_grad_norm_(model.parameters(), args.max_grad_norm)`.

**Sources:** [train.py:105-106]()

## Gradient Sharing Mechanism

The training system implements asynchronous gradient sharing through the `ensure_shared_grads()` function, which copies local gradients to the shared model.

### Gradient Sharing Flow

```mermaid
graph LR
    subgraph "Gradient Sharing Process"
        LOCAL["Local model.parameters()"]
        BACKWARD["(policy_loss + value_loss).backward()"]
        CLIP["torch.nn.utils.clip_grad_norm_()"]
        ENSURE["ensure_shared_grads(model, shared_model)"]
        STEP["optimizer.step()"]
        
        LOCAL --> BACKWARD
        BACKWARD --> CLIP
        CLIP --> ENSURE
        ENSURE --> STEP
    end
    
    subgraph "ensure_shared_grads() Function"
        ITERATE["for param, shared_param in zip()"]
        CHECK["if shared_param.grad is not None: return"]
        COPY["shared_param._grad = param.grad"]
        
        ITERATE --> CHECK
        CHECK --> COPY
    end
```

**Sources:** [train.py:9-14](), [train.py:103-109]()

### Gradient Sharing Implementation

The `ensure_shared_grads()` function implements a simple gradient copying mechanism:

- **Parameter Iteration**: Iterates through corresponding parameters in local and shared models
- **Gradient Check**: Returns early if shared parameter already has gradients
- **Gradient Copy**: Assigns local gradients to shared parameters via `shared_param._grad = param.grad`

This approach ensures that gradients from multiple workers accumulate in the shared model's parameter gradients.

**Sources:** [train.py:9-14]()

## Process Synchronization

The training system maintains synchronization across worker processes through several mechanisms.

### Synchronization Points

| Synchronization | Mechanism | Purpose |
|----------------|-----------|---------|
| **Model Sync** | `model.load_state_dict(shared_model.state_dict())` | Copy updated parameters from shared model |
| **Counter Update** | `with lock: counter.value += 1` | Thread-safe step counting |
| **Gradient Sharing** | `ensure_shared_grads(model, shared_model)` | Copy gradients to shared model |

### Counter Management

The global step counter is updated atomically:

```python
with lock:
    counter.value += 1
```

This ensures accurate step counting across all worker processes for training monitoring and learning rate scheduling.

**Sources:** [train.py:36-37](), [train.py:66-67]()

## Training Loop Control

The training system runs indefinitely with episode and step management:

- **Episode Termination**: Episodes end when `done = True` or `episode_length >= args.max_episode_length`
- **Reward Clipping**: Rewards are clipped to [-1, 1] range via `reward = max(min(reward, 1), -1)`
- **State Reset**: Environment and LSTM states are reset at episode boundaries

**Sources:** [train.py:35](), [train.py:63-64](), [train.py:69-71]()

---

# Page: ActorCritic Model

# ActorCritic Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [model.py](model.py)

</details>



This document covers the neural network architecture that implements the actor-critic paradigm in the A3C system. The `ActorCritic` class defined in `model.py` serves as the core neural network that learns both policy (actor) and value function (critic) simultaneously from Atari game observations.

For information about how this model is used during training, see [Training System](#3.1). For details on input preprocessing, see [Environment Processing](#4.1). For the shared memory mechanisms that enable multiple processes to access this model, see [Shared Memory Design](#2.2).

## Architecture Overview

The `ActorCritic` class implements a convolutional neural network with LSTM memory that outputs both action probabilities and state value estimates. The architecture follows a common pattern for processing high-dimensional visual observations in reinforcement learning.

**Neural Network Data Flow**
```mermaid
graph TB
    INPUT["Atari Frame<br/>(42x42xnum_inputs)"]
    CONV1["conv1<br/>Conv2d(num_inputs, 32, 3, stride=2)"]
    CONV2["conv2<br/>Conv2d(32, 32, 3, stride=2)"]
    CONV3["conv3<br/>Conv2d(32, 32, 3, stride=2)"]
    CONV4["conv4<br/>Conv2d(32, 32, 3, stride=2)"]
    FLATTEN["x.view(-1, 32*3*3)"]
    LSTM["lstm<br/>LSTMCell(288, 256)"]
    CRITIC["critic_linear<br/>Linear(256, 1)"]
    ACTOR["actor_linear<br/>Linear(256, num_outputs)"]
    
    INPUT --> CONV1
    CONV1 --> CONV2
    CONV2 --> CONV3
    CONV3 --> CONV4
    CONV4 --> FLATTEN
    FLATTEN --> LSTM
    LSTM --> CRITIC
    LSTM --> ACTOR
    
    CRITIC --> VALUE["State Value<br/>V(s)"]
    ACTOR --> POLICY["Action Logits<br/>π(a|s)"]
```

Sources: [model.py:31-69]()

## Convolutional Feature Extractor

The convolutional layers extract spatial features from the preprocessed Atari frames. The network uses four consecutive convolutional layers with consistent architecture.

| Layer | Input Channels | Output Channels | Kernel Size | Stride | Padding |
|-------|---------------|-----------------|-------------|--------|---------|
| conv1 | num_inputs | 32 | 3x3 | 2 | 1 |
| conv2 | 32 | 32 | 3x3 | 2 | 1 |
| conv3 | 32 | 32 | 3x3 | 2 | 1 |
| conv4 | 32 | 32 | 3x3 | 2 | 1 |

Each convolutional layer uses ELU activation (`F.elu`) and progressively reduces spatial dimensions while maintaining 32 feature channels. The final convolutional output has dimensions `32 × 3 × 3 = 288`, which is flattened before passing to the LSTM.

**Convolutional Processing Pipeline**
```mermaid
graph LR
    FRAME["42x42 Frame"]
    AFTER1["21x21x32"]
    AFTER2["11x11x32"] 
    AFTER3["6x6x32"]
    AFTER4["3x3x32"]
    FLAT["288 features"]
    
    FRAME --> AFTER1
    AFTER1 --> AFTER2
    AFTER2 --> AFTER3
    AFTER3 --> AFTER4
    AFTER4 --> FLAT
```

Sources: [model.py:34-37](), [model.py:60-65]()

## LSTM Temporal Processing

The `LSTMCell` provides temporal memory to handle partial observability in Atari games. It maintains hidden state `hx` and cell state `cx` across time steps, allowing the model to remember relevant information from previous observations.

The LSTM takes the 288-dimensional flattened convolutional features as input and outputs a 256-dimensional hidden state. This hidden state serves as the shared representation for both the actor and critic heads.

```python
# LSTM forward pass structure from model.py
hx, cx = self.lstm(x, (hx, cx))  # x: [batch, 288], hx/cx: [batch, 256]
```

The LSTM state is passed through the network's forward method and must be maintained by the calling code between time steps during episode execution.

Sources: [model.py:39](), [model.py:66-67]()

## Actor-Critic Output Heads

The model implements the actor-critic architecture with two separate linear layers that process the LSTM's hidden state:

**Actor Head (`actor_linear`)**
- Input: 256-dimensional LSTM hidden state
- Output: `num_outputs` logits (equal to `action_space.n`)
- Purpose: Generates action probability distribution π(a|s)

**Critic Head (`critic_linear`)**
- Input: 256-dimensional LSTM hidden state  
- Output: Single scalar value
- Purpose: Estimates state value function V(s)

**Actor-Critic Output Structure**
```mermaid
graph TB
    HIDDEN["LSTM Hidden State<br/>(256 dimensions)"]
    ACTOR_HEAD["actor_linear<br/>Linear(256, num_outputs)"]
    CRITIC_HEAD["critic_linear<br/>Linear(256, 1)"]
    
    HIDDEN --> ACTOR_HEAD
    HIDDEN --> CRITIC_HEAD
    
    ACTOR_HEAD --> ACTION_LOGITS["Action Logits<br/>Shape: (num_outputs,)"]
    CRITIC_HEAD --> STATE_VALUE["State Value<br/>Shape: (1,)"]
```

Sources: [model.py:41-43](), [model.py:69]()

## Weight Initialization Strategy

The model uses specialized weight initialization to ensure stable training. Different components use different initialization schemes:

**Convolutional and Linear Layers (`weights_init`)**
- Uses Xavier/Glorot uniform initialization
- Weight bounds calculated as `sqrt(6 / (fan_in + fan_out))`
- Biases initialized to zero

**Actor Head Special Initialization**
- Uses `normalized_columns_initializer` with std=0.01
- Small standard deviation prevents initial policy from being too deterministic
- Helps with exploration early in training

**Critic Head Special Initialization**  
- Uses `normalized_columns_initializer` with std=1.0
- Standard initialization for value function approximation

**LSTM Bias Initialization**
- Both `bias_ih` and `bias_hh` set to zero
- Prevents initial bias in gate activations

**Weight Initialization Components**
```mermaid
graph TB
    INIT_FUNC["weights_init(m)"]
    NORM_INIT["normalized_columns_initializer"]
    
    CONV_LINEAR["Conv2d & Linear Layers"]
    ACTOR_WEIGHTS["actor_linear.weight"]
    CRITIC_WEIGHTS["critic_linear.weight"]
    LSTM_BIAS["lstm bias_ih & bias_hh"]
    
    INIT_FUNC --> CONV_LINEAR
    NORM_INIT --> ACTOR_WEIGHTS
    NORM_INIT --> CRITIC_WEIGHTS
    
    CONV_LINEAR --> XAVIER["Xavier Uniform<br/>w_bound = sqrt(6/(fan_in+fan_out))"]
    ACTOR_WEIGHTS --> SMALL_STD["Normalized Columns<br/>std=0.01"]
    CRITIC_WEIGHTS --> NORMAL_STD["Normalized Columns<br/>std=1.0"]
    LSTM_BIAS --> ZERO["Fill with 0"]
```

Sources: [model.py:7-28](), [model.py:45-55]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test.py](test.py)

</details>



## Purpose and Scope

The Evaluation System provides continuous performance monitoring for the A3C training process. It runs as a separate process that periodically evaluates the shared model's performance on the environment without interfering with training workers. This system tracks key metrics including episode rewards, frames per second (FPS), and episode lengths, while implementing anti-sticking mechanisms to prevent agent lockup scenarios.

For information about the training processes that generate the model being evaluated, see [Training System](#3.1). For details about the shared model architecture being evaluated, see [ActorCritic Model](#3.2).

## System Architecture

The evaluation system operates as an independent process within the A3C multiprocess architecture, continuously testing the shared model's performance while training workers update it asynchronously.

### Evaluation Process Architecture

```mermaid
graph TB
    subgraph "Main Process"
        main_py["main.py"]
        shared_model["shared_model (ActorCritic)"]
        counter["mp.Value counter"]
    end
    
    subgraph "Evaluation Process"
        test_fn["test() function"]
        local_model["local ActorCritic model"]
        env["Atari environment"]
        actions_deque["actions deque(maxlen=100)"]
    end
    
    subgraph "Performance Tracking"
        metrics["Performance Metrics"]
        fps_calc["FPS Calculation"]
        episode_stats["Episode Statistics"]
    end
    
    main_py --> test_fn
    shared_model -.->|"load_state_dict()"| local_model
    counter -.->|"read counter.value"| test_fn
    
    test_fn --> local_model
    test_fn --> env
    test_fn --> actions_deque
    
    local_model --> env
    env --> metrics
    metrics --> fps_calc
    metrics --> episode_stats
    
    actions_deque --> test_fn
```

**Sources:** [test.py:11-69]()

The evaluation system consists of a dedicated process that maintains its own environment instance and local model copy, synchronizing with the shared model at episode boundaries.

## Evaluation Loop Process

The core evaluation loop implements a continuous testing cycle with model synchronization, action selection, and performance monitoring.

### Evaluation Loop Flow

```mermaid
flowchart TD
    start["Process Start"] --> init["Initialize environment and model"]
    init --> reset_env["env.reset()"]
    reset_env --> sync_check{"Episode done?"}
    
    sync_check -->|Yes| sync_model["model.load_state_dict(shared_model.state_dict())"]
    sync_check -->|No| detach_lstm["cx.detach(), hx.detach()"]
    
    sync_model --> reset_lstm["Reset LSTM: cx=zeros(1,256), hx=zeros(1,256)"]
    reset_lstm --> forward_pass
    detach_lstm --> forward_pass
    
    forward_pass["model((state, (hx, cx)))"] --> softmax["F.softmax(logit, dim=-1)"]
    softmax --> action_select["prob.max(1)[1] (greedy action)"]
    action_select --> env_step["env.step(action)"]
    
    env_step --> update_stats["reward_sum += reward, episode_length++"]
    update_stats --> anti_stick["actions.append(action)"]
    anti_stick --> stick_check{"All 100 actions same?"}
    stick_check -->|Yes| force_done["done = True"]
    stick_check -->|No| length_check
    force_done --> length_check
    
    length_check{"episode_length >= max_episode_length?"} -->|Yes| episode_done
    length_check -->|No| done_check{"done from env?"}
    done_check -->|Yes| episode_done
    done_check -->|No| sync_check
    
    episode_done["Print metrics, sleep(60)"] --> reset_env
```

**Sources:** [test.py:31-68]()

The evaluation loop uses greedy action selection with `prob.max(1, keepdim=True)[1]` rather than sampling, ensuring deterministic evaluation for consistent performance measurement.

## Anti-Sticking Mechanism

The evaluation system implements a safety mechanism to prevent the agent from getting stuck in repetitive action loops that could skew performance metrics.

### Anti-Sticking Implementation

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| Action Buffer | `deque(maxlen=100)` | Tracks last 100 actions |
| Sticking Detection | `actions.count(actions[0]) == actions.maxlen` | Detects when all 100 actions are identical |
| Recovery Action | `done = True` | Forces episode termination |

**Sources:** [test.py:29](), [test.py:52-54]()

The mechanism operates by:
1. Maintaining a rolling buffer of the last 100 actions using `deque(maxlen=100)`
2. Checking if all actions in the buffer are identical: `actions.count(actions[0]) == actions.maxlen`
3. Forcing episode termination when sticking is detected to reset the agent state

## Performance Monitoring

The evaluation system tracks comprehensive performance metrics and outputs them in a structured format for monitoring training progress.

### Metrics Collection

```mermaid
graph LR
    subgraph "Metric Sources"
        time_module["time module"]
        counter_shared["counter.value"]
        episode_vars["reward_sum, episode_length"]
    end
    
    subgraph "Calculated Metrics"
        elapsed_time["Elapsed Time"]
        fps["FPS = counter.value / elapsed_time"]
        episode_reward["Episode Reward"]
        episode_len["Episode Length"]
    end
    
    subgraph "Output Format"
        print_stmt["Formatted print statement"]
    end
    
    time_module --> elapsed_time
    counter_shared --> fps
    episode_vars --> episode_reward
    episode_vars --> episode_len
    
    elapsed_time --> print_stmt
    fps --> print_stmt
    episode_reward --> print_stmt
    episode_len --> print_stmt
```

**Sources:** [test.py:26](), [test.py:57-61]()

The system outputs metrics in the format:
```
Time {HHh MMm SSs}, num steps {steps}, FPS {fps:.0f}, episode reward {reward}, episode length {length}
```

### Timing and Synchronization

| Aspect | Implementation | Purpose |
|--------|---------------|---------|
| Start Time | `start_time = time.time()` | Reference point for elapsed time calculation |
| Episode Sleep | `time.sleep(60)` | 60-second pause between episodes |
| FPS Calculation | `counter.value / (time.time() - start_time)` | Overall training throughput measurement |

**Sources:** [test.py:26](), [test.py:66](), [test.py:60]()

The 60-second sleep between episodes prevents the evaluation process from consuming excessive computational resources while still providing regular performance updates.

## Model Synchronization

The evaluation system maintains synchronization with the shared model through periodic parameter loading at episode boundaries.

### Synchronization Strategy

The synchronization occurs only when `done = True`, ensuring:
- Minimal interference with training processes
- Consistent model state throughout each episode
- LSTM hidden state reset for proper sequential processing

**Sources:** [test.py:34-40]()

The LSTM hidden states (`hx`, `cx`) are reset to `torch.zeros(1, 256)` during synchronization and detached between steps to prevent gradient computation during evaluation, maintaining the separation between training and evaluation processes.

**Sources:** [test.py:36-40]()

---

# Page: Supporting Systems

# Supporting Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs.py](envs.py)
- [my_optim.py](my_optim.py)

</details>



This document covers the auxiliary components that enable the core A3C functionality in the pytorch-a3c implementation. These supporting systems handle environment preprocessing, shared memory optimization, and other infrastructure concerns that are essential for the distributed training process.

The supporting systems are designed to work seamlessly with the core training and evaluation components. For information about the main training logic, see [Core Components](#3). For details about the multiprocess architecture that these systems support, see [System Architecture](#2).

## Overview

The pytorch-a3c implementation relies on two critical supporting systems that handle specialized concerns outside the main reinforcement learning algorithm:

| System | Purpose | Key Components |
|--------|---------|----------------|
| Environment Processing | Standardizes Atari game inputs for neural network consumption | `create_atari_env`, `AtariRescale42x42`, `NormalizedEnv` |
| SharedAdam Optimizer | Enables distributed parameter updates across multiple processes | `SharedAdam` class with shared memory state |

These systems work together to create a robust foundation for asynchronous training, handling the complex details of frame preprocessing and distributed optimization that allow the A3C algorithm to focus on learning optimal policies.

## Environment Processing Pipeline

The environment processing system transforms raw Atari game frames into standardized observations suitable for neural network training. This preprocessing is critical for consistent performance across different Atari games.

### Processing Architecture

```mermaid
graph TB
    subgraph "Environment Creation"
        gym_make["gym.make(env_id)"]
        create_atari_env["create_atari_env()"]
    end
    
    subgraph "Processing Pipeline"
        raw_frame["Raw Atari Frame<br/>210x160x3 RGB"]
        rescale_wrapper["AtariRescale42x42"]
        process_frame["_process_frame42()"]
        normalized_wrapper["NormalizedEnv"]
        final_obs["Final Observation<br/>1x42x42 Normalized"]
    end
    
    subgraph "Frame Processing Steps"
        crop["Crop to 160x160"]
        resize1["Resize to 80x80"]
        resize2["Resize to 42x42"]
        grayscale["Convert to Grayscale"]
        normalize_pixels["Normalize to [0,1]"]
        move_axis["Move axis for PyTorch"]
    end
    
    subgraph "Observation Normalization"
        running_mean["Running Mean (α=0.9999)"]
        running_std["Running Std (α=0.9999)"]
        bias_correction["Bias Correction"]
        standardize["Standardize Output"]
    end
    
    gym_make --> create_atari_env
    create_atari_env --> rescale_wrapper
    create_atari_env --> normalized_wrapper
    
    raw_frame --> rescale_wrapper
    rescale_wrapper --> process_frame
    process_frame --> crop
    crop --> resize1
    resize1 --> resize2
    resize2 --> grayscale
    grayscale --> normalize_pixels
    normalize_pixels --> move_axis
    move_axis --> normalized_wrapper
    
    normalized_wrapper --> running_mean
    normalized_wrapper --> running_std
    running_mean --> bias_correction
    running_std --> bias_correction
    bias_correction --> standardize
    standardize --> final_obs
```

The environment processing pipeline implements a two-stage transformation that prepares Atari frames for neural network consumption. The `create_atari_env` function [envs.py:8-12]() orchestrates this pipeline by applying both rescaling and normalization wrappers to the base Gym environment.

Sources: [envs.py:8-12](), [envs.py:29-36](), [envs.py:38-56]()

### Frame Rescaling Implementation

The `AtariRescale42x42` wrapper implements a sophisticated frame preprocessing strategy that preserves important visual information while reducing computational requirements:

```mermaid
graph LR
    subgraph "Frame Transformation"
        input["210x160x3<br/>RGB Frame"]
        crop["160x160<br/>Cropped"]
        mipmap1["80x80<br/>First Resize"]
        mipmap2["42x42<br/>Final Resize"]
        grayscale["42x42x1<br/>Grayscale"]
        normalized["42x42x1<br/>Float32 [0,1]"]
        pytorch_format["1x42x42<br/>PyTorch Format"]
    end
    
    input --> crop
    crop --> mipmap1
    mipmap1 --> mipmap2
    mipmap2 --> grayscale
    grayscale --> normalized
    normalized --> pytorch_format
```

The `_process_frame42` function [envs.py:15-26]() implements a mipmapping approach where frames are resized in stages (210x160 → 80x80 → 42x42) rather than directly to 42x42. This preserves pixel information that would otherwise be lost in direct resizing.

Key processing steps:
- **Cropping**: Removes score area by cropping to `frame[34:34 + 160, :160]` [envs.py:16]()
- **Mipmapping**: Two-stage resize prevents pixel loss [envs.py:20-21]()
- **Grayscale conversion**: `frame.mean(2, keepdims=True)` averages RGB channels [envs.py:22]()
- **Normalization**: Converts to float32 and scales by `1.0/255.0` [envs.py:23-24]()
- **Axis transformation**: `np.moveaxis(frame, -1, 0)` for PyTorch channel-first format [envs.py:25]()

Sources: [envs.py:15-26](), [envs.py:29-35]()

### Observation Normalization

The `NormalizedEnv` wrapper implements running normalization that adapts to the distribution of observations over time:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `alpha` | 0.9999 | Exponential moving average decay factor |
| `state_mean` | Running mean | Tracks observation center |
| `state_std` | Running std | Tracks observation spread |
| `num_steps` | Step counter | Enables bias correction |

The normalization process [envs.py:46-56]() uses exponential moving averages with bias correction:

```python
# Exponential moving average update
self.state_mean = self.state_mean * self.alpha + observation.mean() * (1 - self.alpha)
self.state_std = self.state_std * self.alpha + observation.std() * (1 - self.alpha)

# Bias correction for initial steps
unbiased_mean = self.state_mean / (1 - pow(self.alpha, self.num_steps))
unbiased_std = self.state_std / (1 - pow(self.alpha, self.num_steps))

# Final normalization
return (observation - unbiased_mean) / (unbiased_std + 1e-8)
```

Sources: [envs.py:38-56]()

## SharedAdam Optimizer

The `SharedAdam` optimizer enables distributed parameter updates across multiple training processes by maintaining optimizer state in shared memory. This is essential for the asynchronous nature of A3C training.

### Shared Memory Architecture

```mermaid
graph TB
    subgraph "Process 1"
        model1["Local ActorCritic"]
        gradients1["Computed Gradients"]
        shared_adam1["SharedAdam Instance"]
    end
    
    subgraph "Process 2"
        model2["Local ActorCritic"]
        gradients2["Computed Gradients"]
        shared_adam2["SharedAdam Instance"]
    end
    
    subgraph "Process N"
        modelN["Local ActorCritic"]
        gradientsN["Computed Gradients"]
        shared_adamN["SharedAdam Instance"]
    end
    
    subgraph "Shared Memory Space"
        shared_params["Shared Model Parameters"]
        shared_state["Shared Optimizer State"]
        
        subgraph "State Components"
            step_counters["state['step']<br/>Step Counters"]
            exp_avg["state['exp_avg']<br/>First Moment"]
            exp_avg_sq["state['exp_avg_sq']<br/>Second Moment"]
        end
    end
    
    shared_adam1 -.->|"share_memory()"| shared_state
    shared_adam2 -.->|"share_memory()"| shared_state
    shared_adamN -.->|"share_memory()"| shared_state
    
    shared_state --> step_counters
    shared_state --> exp_avg
    shared_state --> exp_avg_sq
    
    gradients1 --> shared_adam1
    gradients2 --> shared_adam2
    gradientsN --> shared_adamN
    
    shared_adam1 -.->|"step()"| shared_params
    shared_adam2 -.->|"step()"| shared_params
    shared_adamN -.->|"step()"| shared_params
```

The `SharedAdam` class [my_optim.py:7-72]() extends PyTorch's standard Adam optimizer to work with shared memory tensors. Each process maintains its own optimizer instance, but all instances share the same underlying state tensors.

Sources: [my_optim.py:7-33]()

### Shared Memory Initialization

The optimizer initialization process [my_optim.py:11-25]() creates shared memory tensors for all optimizer state components:

```mermaid
graph LR
    subgraph "Initialization Process"
        constructor["SharedAdam.__init__()"]
        param_groups["Parameter Groups"]
        state_creation["State Creation"]
        memory_sharing["share_memory()"]
    end
    
    subgraph "State Tensors"
        step_tensor["state['step']<br/>torch.zeros(1)"]
        exp_avg_tensor["state['exp_avg']<br/>zeros_like(param)"]
        exp_avg_sq_tensor["state['exp_avg_sq']<br/>zeros_like(param)"]
    end
    
    constructor --> param_groups
    param_groups --> state_creation
    state_creation --> step_tensor
    state_creation --> exp_avg_tensor
    state_creation --> exp_avg_sq_tensor
    state_creation --> memory_sharing
    
    memory_sharing -.->|"share_memory_()"| step_tensor
    memory_sharing -.->|"share_memory_()"| exp_avg_tensor
    memory_sharing -.->|"share_memory_()"| exp_avg_sq_tensor
```

The `share_memory` method [my_optim.py:26-32]() is called after initialization to move all state tensors to shared memory:

| State Component | Purpose | Shared Memory Call |
|-----------------|---------|-------------------|
| `state['step']` | Step counter for bias correction | `state['step'].share_memory_()` |
| `state['exp_avg']` | First moment estimate (momentum) | `state['exp_avg'].share_memory_()` |
| `state['exp_avg_sq']` | Second moment estimate (RMSprop) | `state['exp_avg_sq'].share_memory_()` |

Sources: [my_optim.py:19-32]()

### Distributed Optimization Step

The `step` method [my_optim.py:34-72]() implements the Adam optimization algorithm while working with shared memory state:

```mermaid
graph TB
    subgraph "Optimization Step Process"
        start["step() called"]
        grad_check["Check gradients exist"]
        state_access["Access shared state"]
        adam_update["Adam algorithm update"]
        param_update["Update shared parameters"]
    end
    
    subgraph "Adam Algorithm Implementation"
        moment_decay["Exponential moment decay"]
        bias_correction["Bias correction"]
        step_size_calc["Step size calculation"]
        parameter_update["Parameter update"]
    end
    
    subgraph "Shared State Updates"
        step_increment["state['step'] += 1"]
        exp_avg_update["exp_avg momentum update"]
        exp_avg_sq_update["exp_avg_sq RMSprop update"]
        param_final_update["p.data.addcdiv_(-step_size, exp_avg, denom)"]
    end
    
    start --> grad_check
    grad_check --> state_access
    state_access --> adam_update
    
    adam_update --> moment_decay
    moment_decay --> bias_correction
    bias_correction --> step_size_calc
    step_size_calc --> parameter_update
    
    parameter_update --> step_increment
    step_increment --> exp_avg_update
    exp_avg_update --> exp_avg_sq_update
    exp_avg_sq_update --> param_final_update
    param_final_update --> param_update
```

The implementation maintains the standard Adam algorithm while ensuring all state updates occur in shared memory. Key components include:

- **Gradient checking**: Skips parameters without gradients [my_optim.py:46-47]()
- **Moment updates**: Updates exponential moving averages [my_optim.py:60-61]()
- **Bias correction**: Corrects for initialization bias [my_optim.py:65-68]()
- **Parameter updates**: Applies computed step to shared parameters [my_optim.py:70]()

Sources: [my_optim.py:34-72]()

## Integration with Core Systems

The supporting systems integrate seamlessly with the core A3C components through well-defined interfaces:

| Integration Point | Supporting System | Core System | Interface |
|-------------------|-------------------|-------------|-----------|
| Environment Creation | `create_atari_env` | Training/Evaluation | Returns wrapped Gym environment |
| Observation Processing | `AtariRescale42x42`, `NormalizedEnv` | ActorCritic model | Standardized 1x42x42 tensors |
| Parameter Updates | `SharedAdam` | Training processes | Standard PyTorch optimizer interface |
| Memory Sharing | `share_memory()` | Process orchestration | Called during multiprocess setup |

The design ensures that core systems can focus on the A3C algorithm while supporting systems handle the specialized concerns of environment preprocessing and distributed optimization.

Sources: [envs.py:8-12](), [my_optim.py:26-32]()

---

# Page: Environment Processing

# Environment Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs.py](envs.py)

</details>



This document covers the environment preprocessing system that transforms raw Atari game frames into standardized observations suitable for the A3C neural network. The environment processing pipeline handles frame resizing, grayscale conversion, and normalization to ensure consistent input format across all training and evaluation processes.

For information about the core training loop that consumes these processed observations, see [Core Training System](#3.1). For details about the ActorCritic model that processes these observations, see [ActorCritic Model](#3.2).

## System Overview

The environment processing system serves as the interface between raw Atari game environments and the A3C algorithm. It implements a two-stage wrapper architecture that transforms 160x210 RGB Atari frames into normalized 42x42 grayscale observations.

### Environment Processing Pipeline

```mermaid
graph LR
    subgraph "Raw Environment"
        ATARI["gym.make(env_id)"]
        RAW["160x210x3 RGB Frame"]
    end
    
    subgraph "Processing Pipeline"
        RESCALE["AtariRescale42x42"]
        NORMALIZE["NormalizedEnv"]
        PROCESSED["1x42x42 Normalized"]
    end
    
    subgraph "Consuming Systems"
        TRAIN["train.py processes"]
        TEST["test.py process"]
    end
    
    ATARI --> RAW
    RAW --> RESCALE
    RESCALE --> NORMALIZE  
    NORMALIZE --> PROCESSED
    PROCESSED --> TRAIN
    PROCESSED --> TEST
    
    style RESCALE fill:#e3f2fd
    style NORMALIZE fill:#f3e5f5
```

**Atari Environment Processing Pipeline**

The pipeline transforms raw Atari frames through two wrapper stages before feeding observations to the A3C training and evaluation processes.

Sources: [envs.py:8-12]()

## Environment Factory

The `create_atari_env()` function serves as the main entry point for creating processed Atari environments. It applies the complete preprocessing pipeline to any Atari environment specified by `env_id`.

```mermaid
graph TD
    subgraph "create_atari_env Function"
        START["create_atari_env(env_id)"]
        MAKE["gym.make(env_id)"]
        WRAP1["AtariRescale42x42(env)"]
        WRAP2["NormalizedEnv(env)"]
        RETURN["return processed_env"]
    end
    
    START --> MAKE
    MAKE --> WRAP1
    WRAP1 --> WRAP2
    WRAP2 --> RETURN
    
    style START fill:#fff3e0
    style RETURN fill:#e8f5e8
```

**Environment Factory Function Flow**

The factory function applies wrappers in sequence to create the final processed environment.

Sources: [envs.py:8-12]()

## Frame Processing

### AtariRescale42x42 Wrapper

The `AtariRescale42x42` class handles the core frame transformation from raw Atari observations to 42x42 grayscale frames. It implements the `gym.ObservationWrapper` interface to modify observations transparently.

| Property | Value | Purpose |
|----------|--------|---------|
| Input Space | 160x210x3 RGB | Raw Atari frame |
| Output Space | 1x42x42 Float32 | Processed observation |
| Observation Range | [0.0, 1.0] | Normalized pixel values |

The wrapper modifies the observation space specification to reflect the transformed dimensions:

```python
self.observation_space = Box(0.0, 1.0, [1, 42, 42])
```

Sources: [envs.py:29-35]()

### Frame Processing Algorithm

The `_process_frame42()` function implements the core frame transformation algorithm with the following steps:

```mermaid
graph TD
    subgraph "Frame Processing Steps"
        INPUT["160x210x3 RGB Frame"]
        CROP["Crop to 160x160<br/>frame[34:194, :160]"]
        RESIZE1["Resize to 80x80<br/>cv2.resize(frame, (80, 80))"]
        RESIZE2["Resize to 42x42<br/>cv2.resize(frame, (42, 42))"]
        GRAY["Convert to Grayscale<br/>frame.mean(2, keepdims=True)"]
        NORMALIZE["Normalize to [0,1]<br/>frame *= (1.0 / 255.0)"]
        TRANSPOSE["Move channel axis<br/>np.moveaxis(frame, -1, 0)"]
        OUTPUT["1x42x42 Float32"]
    end
    
    INPUT --> CROP
    CROP --> RESIZE1
    RESIZE1 --> RESIZE2
    RESIZE2 --> GRAY
    GRAY --> NORMALIZE
    NORMALIZE --> TRANSPOSE
    TRANSPOSE --> OUTPUT
    
    style INPUT fill:#ffebee
    style OUTPUT fill:#e8f5e8
```

**Frame Processing Algorithm Steps**

The transformation applies cropping, multi-stage resizing, grayscale conversion, normalization, and axis reordering to prepare frames for neural network input.

The algorithm uses a two-stage resize strategy to preserve visual details:
1. First resize to 80x80 (half resolution)
2. Then resize to 42x42 (final resolution)

This approach, described as "essentially mipmapping", prevents pixel loss that would occur with direct resizing to 42x42.

Sources: [envs.py:15-26]()

## Observation Normalization

### NormalizedEnv Wrapper

The `NormalizedEnv` class implements running normalization of observations using exponential moving averages. This wrapper ensures that observations maintain zero mean and unit variance across training episodes.

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `alpha` | 0.9999 | EMA decay factor |
| `state_mean` | Running mean | Observation mean tracking |
| `state_std` | Running std | Observation std tracking |
| `num_steps` | Step counter | Bias correction |

### Normalization Algorithm

The normalization process maintains running statistics and applies bias correction:

```mermaid
graph TD
    subgraph "Normalization Process"
        OBS["Input Observation"]
        UPDATE_MEAN["Update state_mean<br/>state_mean = α * state_mean + (1-α) * obs.mean()"]
        UPDATE_STD["Update state_std<br/>state_std = α * state_std + (1-α) * obs.std()"]
        BIAS_CORRECT["Bias Correction<br/>unbiased_mean = state_mean / (1 - α^num_steps)"]
        STANDARDIZE["Standardize<br/>(obs - unbiased_mean) / (unbiased_std + 1e-8)"]
        NORMALIZED["Normalized Observation"]
    end
    
    OBS --> UPDATE_MEAN
    OBS --> UPDATE_STD
    UPDATE_MEAN --> BIAS_CORRECT
    UPDATE_STD --> BIAS_CORRECT
    BIAS_CORRECT --> STANDARDIZE
    STANDARDIZE --> NORMALIZED
    
    style OBS fill:#fff3e0
    style NORMALIZED fill:#e8f5e8
```

**Observation Normalization Algorithm**

The normalization uses exponential moving averages with bias correction to ensure stable training dynamics.

The bias correction formula addresses the initialization bias in exponential moving averages:
- `unbiased_mean = state_mean / (1 - alpha^num_steps)`
- `unbiased_std = state_std / (1 - alpha^num_steps)`

Sources: [envs.py:38-56]()

## Integration with A3C System

### Wrapper Chain Architecture

The environment processing system implements a composable wrapper architecture that allows easy extension and modification:

```mermaid
graph TB
    subgraph "Wrapper Composition"
        BASE["gym.Environment<br/>Base Atari Environment"]
        RESCALE_WRAPPER["AtariRescale42x42<br/>gym.ObservationWrapper"]
        NORM_WRAPPER["NormalizedEnv<br/>gym.ObservationWrapper"]
        FINAL["Processed Environment"]
    end
    
    subgraph "Method Delegation"
        STEP["step()"]
        RESET["reset()"]
        RENDER["render()"]
        OBSERVATION["_observation()"]
    end
    
    BASE --> RESCALE_WRAPPER
    RESCALE_WRAPPER --> NORM_WRAPPER
    NORM_WRAPPER --> FINAL
    
    FINAL --> STEP
    FINAL --> RESET
    FINAL --> RENDER
    RESCALE_WRAPPER --> OBSERVATION
    NORM_WRAPPER --> OBSERVATION
    
    style BASE fill:#ffebee
    style FINAL fill:#e8f5e8
    style OBSERVATION fill:#e3f2fd
```

**Environment Wrapper Chain**

The wrapper architecture delegates method calls through the chain while allowing each wrapper to transform observations via the `_observation()` method.

### Usage in Training and Evaluation

Both training and evaluation processes use the same environment factory to ensure consistent preprocessing:

- **Training processes** ([train.py]()) create environments via `create_atari_env(args.env_name)`
- **Evaluation process** ([test.py]()) uses identical preprocessing for fair performance measurement
- **Shared processing** ensures training and evaluation observations have identical characteristics

Sources: [envs.py:8-12]()

## Technical Considerations

### Memory and Performance

The frame processing pipeline is designed for efficiency:
- **Single-pass processing**: Each frame transformation occurs once per observation
- **In-place operations**: Memory-efficient array operations where possible
- **Optimized resizing**: Two-stage resize preserves quality while maintaining performance

### Numerical Stability

The implementation includes several numerical stability features:
- **Epsilon addition**: `1e-8` added to standard deviation prevents division by zero
- **Float32 precision**: Consistent precision throughout the pipeline
- **Bounded normalization**: Pixel values normalized to [0,1] range before further processing

Sources: [envs.py:15-56]()

---

# Page: SharedAdam Optimizer

# SharedAdam Optimizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [my_optim.py](my_optim.py)

</details>



This document covers the `SharedAdam` optimizer implementation that enables distributed parameter updates across multiple A3C training processes. The `SharedAdam` class extends PyTorch's standard Adam optimizer with shared memory capabilities, allowing asynchronous gradient updates from multiple worker processes without explicit synchronization barriers.

For information about the overall training system that uses this optimizer, see [Training System](#3.1). For details about the multiprocess architecture, see [Process Management](#2.1).

## Purpose and Design

The `SharedAdam` optimizer solves a critical challenge in asynchronous reinforcement learning: how to share optimizer state (momentum terms, step counts) across multiple processes while maintaining the benefits of the Adam optimization algorithm. Unlike standard optimizers that maintain separate state for each process, `SharedAdam` uses PyTorch's shared memory primitives to enable all training processes to contribute gradients to a single, coherent optimization state.

### Key Differences from Standard Adam

| Feature | Standard Adam | SharedAdam |
|---------|---------------|------------|
| State Storage | Process-local memory | Shared memory tensors |
| Initialization | Lazy state creation | Eager state allocation |
| Multi-process Support | None | Native shared memory |
| Synchronization | N/A | Lock-free tensor operations |

## Shared Memory Architecture

The `SharedAdam` implementation creates shared memory tensors for all optimizer state variables during initialization, rather than creating them lazily like the standard Adam optimizer.

### State Initialization Diagram

```mermaid
graph TB
    subgraph "SharedAdam.__init__"
        PARAMS["params groups"]
        INIT_LOOP["for each parameter"]
        STATE_CREATE["create state dict"]
        STEP_TENSOR["state['step'] = torch.zeros(1)"]
        EXP_AVG["state['exp_avg'] = zeros_like(param)"]
        EXP_AVG_SQ["state['exp_avg_sq'] = zeros_like(param)"]
    end
    
    subgraph "share_memory() call"
        SHARE_STEP["state['step'].share_memory_()"]
        SHARE_AVG["state['exp_avg'].share_memory_()"]
        SHARE_AVG_SQ["state['exp_avg_sq'].share_memory_()"]
    end
    
    PARAMS --> INIT_LOOP
    INIT_LOOP --> STATE_CREATE
    STATE_CREATE --> STEP_TENSOR
    STATE_CREATE --> EXP_AVG
    STATE_CREATE --> EXP_AVG_SQ
    
    STEP_TENSOR --> SHARE_STEP
    EXP_AVG --> SHARE_AVG
    EXP_AVG_SQ --> SHARE_AVG_SQ
```

**Sources:** [my_optim.py:11-32]()

### Memory Sharing Process

The `share_memory()` method converts all optimizer state tensors to shared memory, enabling multiple processes to read and write the same memory locations atomically.

```mermaid
graph LR
    subgraph "Process Memory"
        LOCAL_STATE["Local Tensors"]
    end
    
    subgraph "Shared Memory"
        SHARED_STEP["shared step counter"]
        SHARED_EXP_AVG["shared exp_avg momentum"]
        SHARED_EXP_AVG_SQ["shared exp_avg_sq momentum"]
    end
    
    subgraph "Multiple Processes"
        PROC1["train.py rank=0"]
        PROC2["train.py rank=1"]
        PROCN["train.py rank=N"]
    end
    
    LOCAL_STATE -->|".share_memory_()"| SHARED_STEP
    LOCAL_STATE -->|".share_memory_()"| SHARED_EXP_AVG
    LOCAL_STATE -->|".share_memory_()"| SHARED_EXP_AVG_SQ
    
    PROC1 -.->|"atomic updates"| SHARED_STEP
    PROC2 -.->|"atomic updates"| SHARED_EXP_AVG
    PROCN -.->|"atomic updates"| SHARED_EXP_AVG_SQ
```

**Sources:** [my_optim.py:26-32]()

## Optimization Step Implementation

The `step()` method implements the Adam optimization algorithm while operating on shared memory tensors. This allows multiple processes to contribute gradients asynchronously.

### Adam Algorithm Flow

```mermaid
graph TB
    subgraph "SharedAdam.step()"
        START["receive gradients"]
        WEIGHT_DECAY["apply weight_decay if configured"]
        
        subgraph "Momentum Updates"
            UPDATE_M["exp_avg = β₁ * exp_avg + (1-β₁) * grad"]
            UPDATE_V["exp_avg_sq = β₂ * exp_avg_sq + (1-β₂) * grad²"]
            INCREMENT["step += 1"]
        end
        
        subgraph "Bias Correction"
            BIAS_CORR1["bias_correction1 = 1 - β₁^step"]
            BIAS_CORR2["bias_correction2 = 1 - β₂^step"]
            STEP_SIZE["step_size = lr * √(bias_correction2) / bias_correction1"]
        end
        
        subgraph "Parameter Update"
            DENOM["denom = √(exp_avg_sq) + ε"]
            PARAM_UPDATE["param -= step_size * exp_avg / denom"]
        end
    end
    
    START --> WEIGHT_DECAY
    WEIGHT_DECAY --> UPDATE_M
    UPDATE_M --> UPDATE_V
    UPDATE_V --> INCREMENT
    INCREMENT --> BIAS_CORR1
    BIAS_CORR1 --> BIAS_CORR2
    BIAS_CORR2 --> STEP_SIZE
    STEP_SIZE --> DENOM
    DENOM --> PARAM_UPDATE
```

**Sources:** [my_optim.py:34-72]()

### Key Implementation Details

The optimizer maintains three shared state tensors per parameter:

- **`state['step']`**: Global step counter shared across all processes [my_optim.py:22]()
- **`state['exp_avg']`**: First moment estimate (momentum) [my_optim.py:23]()  
- **`state['exp_avg_sq']`**: Second moment estimate (squared gradients) [my_optim.py:24]()

The bias correction calculations use `state['step'].item()` to extract the scalar step count from the shared tensor for mathematical operations [my_optim.py:65-66]().

## Integration with A3C Training

The `SharedAdam` optimizer integrates with the A3C training system through the gradient sharing mechanism implemented in the training processes.

### Multi-Process Gradient Flow

```mermaid
graph TB
    subgraph "main.py setup"
        SHARED_MODEL["shared_model = ActorCritic()"]
        SHARED_OPTIM["shared_optimizer = SharedAdam()"]
        SHARE_CALL["shared_optimizer.share_memory()"]
    end
    
    subgraph "Training Process Flow"
        LOCAL_MODEL["local_model = ActorCritic()"]
        FORWARD_PASS["forward pass + loss computation"]
        LOCAL_GRAD["local gradients computed"]
        ENSURE_SHARED["ensure_shared_grads(local_model, shared_model)"]
        OPTIM_STEP["shared_optimizer.step()"]
        SYNC_PARAMS["local_model.load_state_dict(shared_model.state_dict())"]
    end
    
    SHARED_MODEL --> LOCAL_MODEL
    SHARED_OPTIM --> OPTIM_STEP
    SHARE_CALL --> OPTIM_STEP
    
    FORWARD_PASS --> LOCAL_GRAD
    LOCAL_GRAD --> ENSURE_SHARED
    ENSURE_SHARED --> OPTIM_STEP
    OPTIM_STEP --> SYNC_PARAMS
    SYNC_PARAMS --> LOCAL_MODEL
```

**Sources:** [my_optim.py:26-32](), [my_optim.py:34-72]()

### Thread Safety and Atomicity

PyTorch tensors provide atomic operations for basic mathematical operations on shared memory. The `SharedAdam` implementation relies on these atomic tensor operations rather than explicit locks:

- Tensor addition (`add_`, `addcmul_`, `addcdiv_`) operations are atomic
- Multiple processes can safely update momentum terms simultaneously
- The step counter increment is atomic via `+=` operator on shared tensors

This lock-free design enables true asynchronous optimization without synchronization barriers, which is essential for the A3C algorithm's performance characteristics.

**Sources:** [my_optim.py:54](), [my_optim.py:60-61](), [my_optim.py:70]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.md](LICENSE.md)
- [images/PongReward.png](images/PongReward.png)

</details>



This guide provides essential information for developers working with or contributing to the pytorch-a3c codebase. It covers project structure, configuration management, development workflows, and code organization patterns specific to this asynchronous reinforcement learning implementation.

For information about the overall system architecture, see [System Architecture](#2). For details about running the system, see [Getting Started](#1.1).

## Project Structure and Organization

The pytorch-a3c codebase follows a modular architecture designed around the A3C algorithm's multiprocess requirements. Understanding the file organization and key code entities is essential for effective development.

### Core File Structure

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main.py"]
        TRAIN["train.py"] 
        TEST["test.py"]
    end
    
    subgraph "Core Components"
        MODEL["model.py<br/>ActorCritic class"]
        ENVS["envs.py<br/>create_atari_env()"]
        OPTIM["my_optim.py<br/>SharedAdam class"]
    end
    
    subgraph "Project Configuration"
        LICENSE["LICENSE.md"]
        GITIGNORE[".gitignore"]
    end
    
    MAIN --> TRAIN
    MAIN --> TEST
    TRAIN --> MODEL
    TRAIN --> ENVS
    TRAIN --> OPTIM
    TEST --> MODEL
    TEST --> ENVS
    
    MODEL --> ENVS
```

**Key Code Entities by File:**

| File | Primary Classes/Functions | Purpose |
|------|---------------------------|---------|
| `main.py` | Process orchestration logic | Spawns training and evaluation processes |
| `train.py` | `ensure_shared_grads()` function | Core A3C training loop with gradient sharing |
| `test.py` | Evaluation loop | Continuous model performance monitoring |
| `model.py` | `ActorCritic` class | Neural network architecture |
| `envs.py` | `create_atari_env()`, `wrap_deepmind()` | Environment preprocessing pipeline |
| `my_optim.py` | `SharedAdam` class | Multiprocess-safe optimizer |

Sources: [LICENSE.md:1-22](), [.gitignore:1-3]()

## Configuration Management

The A3C implementation uses command-line arguments for configuration, with parameters flowing through the multiprocess architecture via shared memory and process arguments.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "main.py Processing"
        PARSER["argparse.ArgumentParser"]
        ARGS["args object"]
    end
    
    subgraph "Process Distribution"
        TRAIN_ARGS["train.py arguments"]
        TEST_ARGS["test.py arguments"]
        SHARED_PARAMS["Shared Model Parameters"]
    end
    
    subgraph "Runtime Configuration"
        ENV_CONFIG["Environment Setup"]
        MODEL_CONFIG["ActorCritic Configuration"]
        OPTIM_CONFIG["SharedAdam Configuration"]
    end
    
    CLI --> PARSER
    DEFAULTS --> PARSER
    PARSER --> ARGS
    ARGS --> TRAIN_ARGS
    ARGS --> TEST_ARGS
    ARGS --> SHARED_PARAMS
    
    TRAIN_ARGS --> ENV_CONFIG
    TRAIN_ARGS --> MODEL_CONFIG
    TRAIN_ARGS --> OPTIM_CONFIG
    TEST_ARGS --> ENV_CONFIG
```

**Key Configuration Parameters:**

- **Environment**: `--env-name`, `--num-stack` for frame stacking
- **Training**: `--lr` (learning rate), `--num-processes`, `--num-steps`
- **Algorithm**: `--gamma` (discount factor), `--tau` (GAE parameter)
- **Architecture**: LSTM hidden size, convolutional layer configuration

Sources: System architecture diagrams, inferred from A3C implementation patterns

## Development Workflow

### Local Development Setup

The multiprocess nature of A3C requires careful consideration of shared memory and process synchronization during development.

```mermaid
graph TB
    subgraph "Development Environment"
        SETUP["Development Setup"]
        DEPS["Install Dependencies<br/>torch, gym, etc."]
        VERIFY["Verify GPU/CPU Config"]
    end
    
    subgraph "Code Modification Workflow"
        EDIT["Edit Source Files"]
        SHARED_MEM["Consider Shared Memory Impact"]
        SYNC["Check Process Synchronization"]
    end
    
    subgraph "Testing and Debugging"
        SINGLE["Single Process Testing"]
        MULTI["Multiprocess Testing"]
        DEBUG["Debug Shared State Issues"]
    end
    
    SETUP --> DEPS
    DEPS --> VERIFY
    VERIFY --> EDIT
    
    EDIT --> SHARED_MEM
    SHARED_MEM --> SYNC
    SYNC --> SINGLE
    SINGLE --> MULTI
    MULTI --> DEBUG
    
    DEBUG --> EDIT
```

**Critical Development Considerations:**

1. **Shared Memory Safety**: Changes to `model.py` `ActorCritic` class affect all processes
2. **Gradient Sharing**: Modifications to `train.py` must preserve `ensure_shared_grads()` functionality
3. **Process Coordination**: `main.py` orchestration logic requires careful testing with multiple processes

### Code Modification Patterns

**For Model Changes:**
- Modify `ActorCritic.__init__()` for architecture changes
- Update forward pass while maintaining actor/critic head outputs
- Test with single process before multiprocess validation

**For Training Logic:**
- Preserve `ensure_shared_grads()` calls in `train.py`
- Maintain compatibility with `SharedAdam.step()` in `my_optim.py`
- Verify GAE computation remains mathematically correct

**For Environment Integration:**
- Extend `create_atari_env()` in `envs.py` for new environments
- Maintain frame preprocessing pipeline compatibility
- Ensure observation space consistency across processes

Sources: Inferred from multiprocess A3C architecture patterns

## Debugging and Performance Considerations

### Common Development Issues

| Issue Category | Symptoms | Key Files to Check |
|----------------|----------|-------------------|
| Shared Memory Corruption | Inconsistent training, crashes | `main.py`, `my_optim.py` |
| Gradient Synchronization | Poor convergence, silent failures | `train.py` `ensure_shared_grads()` |
| Environment Preprocessing | Unexpected observations, performance drops | `envs.py` preprocessing pipeline |
| Process Deadlocks | Training hangs, resource locks | `main.py` process spawning logic |

### Performance Optimization Guidelines

**Memory Management:**
- Monitor shared memory usage in `SharedAdam.state`
- Optimize frame preprocessing in `envs.py`
- Consider LSTM hidden state management in `model.py`

**Multiprocess Efficiency:**
- Balance `--num-processes` with available CPU cores
- Optimize `--num-steps` for gradient update frequency
- Monitor process communication overhead

**Model Architecture:**
- Tune convolutional layer configurations in `ActorCritic`
- Adjust LSTM hidden dimensions for memory requirements
- Balance actor/critic head complexity

Sources: [.gitignore:1-3](), multiprocess architecture considerations

## Code Style and Conventions

### Naming Conventions

The codebase follows specific patterns for multiprocess coordination:

- **Shared Resources**: Prefixed with `shared_` (e.g., `shared_model`)
- **Process Functions**: Named by role (e.g., `train()`, `test()`)
- **Configuration**: Lowercase with underscores (e.g., `num_processes`)

### Import Organization

Standard import structure observed:
```
torch imports
gym/atari imports  
local module imports (model, envs, my_optim)
```

### Process Safety Patterns

Critical patterns for multiprocess development:
- Always use `model.load_state_dict(shared_model.state_dict())` for parameter synchronization
- Call `ensure_shared_grads(model, shared_model)` before optimizer steps
- Protect shared counters with `mp.Lock()` when necessary

Sources: [LICENSE.md:1-22](), inferred from A3C implementation patterns