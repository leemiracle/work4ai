<!-- source: DeepWiki mcp.deepwiki.com · repo kwai/DouZero · page 6 API Reference: DMC · fetched 2026-11-13 -->

# API Reference: DMC

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [douzero/dmc/__init__.py](douzero/dmc/__init__.py)
- [douzero/dmc/dmc.py](douzero/dmc/dmc.py)
- [douzero/dmc/utils.py](douzero/dmc/utils.py)

</details>



This document provides a detailed API reference for the Distributed Monte Carlo (DMC) training system in the DouZero framework. DMC is the core training architecture used for self-play reinforcement learning of DouDizhu agents.

For information about the game environment itself, see [API Reference: Environment](#6.2). For neural network model details, see [API Reference: Models](#6.3).

## 1. DMC System Overview

The DMC (Distributed Monte Carlo) system is a distributed actor-learner architecture that enables efficient training of DouDizhu agents through self-play. It consists of multiple actor processes that interact with the game environment to generate experience data, and learner threads that update model parameters based on this collected experience.

```mermaid
flowchart TD
    subgraph "DMC Training System"
        train["train()"]
        learn["learn()"]
        compute_loss["compute_loss()"]
        checkpoint["checkpoint()"]
        batch_and_learn["batch_and_learn()"]
    end

    subgraph "Utility Functions"
        act["act()"]
        get_batch["get_batch()"]
        create_buffers["create_buffers()"]
        create_optimizers["create_optimizers()"]
        create_env["create_env()"]
    end

    subgraph "Data Flow"
        free_queue["free_queue"]
        full_queue["full_queue"]
        buffers["buffers"]
    end

    subgraph "Model Components"
        model["Model"]
        optimizers["optimizers"]
    end

    train --> create_buffers
    train --> create_optimizers
    train --> batch_and_learn
    train --> checkpoint
    
    batch_and_learn --> get_batch
    batch_and_learn --> learn
    learn --> compute_loss
    
    act --> create_env
    act --> free_queue
    act --> full_queue
    act --> buffers
    
    get_batch --> free_queue
    get_batch --> full_queue
    get_batch --> buffers
    
    learn --> model
    learn --> optimizers
```

Sources: [douzero/dmc/dmc.py:61-254](), [douzero/dmc/utils.py:39-185]()

## 2. Core Components

### 2.1 Training Function

The `train()` function is the main entry point for the DMC training system. It initializes all components, starts actor processes, and manages the learning process.

```mermaid
flowchart TB
    subgraph "train() Function Flow"
        init["Initialize models,\nbuffers & optimizers"]
        start_actors["Start actor processes"]
        start_threads["Start learning threads"]
        checkpoint["Save checkpoints"]
        monitor["Monitor & log progress"]
    end
    
    init --> start_actors
    start_actors --> start_threads
    start_threads --> monitor
    monitor --> checkpoint
    checkpoint --> monitor
```

Sources: [douzero/dmc/dmc.py:61-254]()

Key parameters for the `train()` function:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments containing training configuration |

### 2.2 Learning Functions

The DMC system includes several functions for the learning (optimization) process:

#### 2.2.1 `learn()`

Performs a learning (optimization) step on a batch of data for a specific position.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `position` | Player position ('landlord', 'landlord_up', 'landlord_down') |
| `actor_models` | Dictionary of actor models |
| `model` | Learner model for the specified position |
| `batch` | Batch of experience data |
| `optimizer` | Optimizer for the specified position |
| `flags` | Command-line arguments |
| `lock` | Thread lock for synchronization |

Returns a dictionary of statistics including mean episode return and loss.

Sources: [douzero/dmc/dmc.py:23-59]()

#### 2.2.2 `compute_loss()`

Computes the loss between the model's output and target values.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `logits` | Model predictions |
| `targets` | Target values |

Returns the mean squared error loss.

Sources: [douzero/dmc/dmc.py:19-21]()

#### 2.2.3 `batch_and_learn()`

Thread target for the learning process that gets batches and calls the `learn()` function.

Sources: [douzero/dmc/dmc.py:154-169]()

### 2.3 Checkpoint Function

The `checkpoint()` function saves model checkpoints and weights during training.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `frames` | Current frame count |

Sources: [douzero/dmc/dmc.py:191-210]()

## 3. Utility Functions

The DMC system relies on several utility functions defined in `utils.py`:

### 3.1 Environment Utilities

#### 3.1.1 `create_env()`

Creates a DouDizhu game environment.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments containing the objective |

Returns an `Env` instance.

Sources: [douzero/dmc/utils.py:39-40]()

### 3.2 Buffer Utilities

#### 3.2.1 `create_buffers()`

Creates shared memory buffers for different positions and devices.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments |
| `device_iterator` | Iterator over devices (GPU IDs or 'cpu') |

Returns a dictionary of buffers.

Sources: [douzero/dmc/utils.py:78-108]()

#### 3.2.2 `get_batch()`

Samples a batch from buffers based on indices received from the full queue.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `free_queue` | Queue for free buffer indices |
| `full_queue` | Queue for full buffer indices |
| `buffers` | Shared memory buffers |
| `flags` | Command-line arguments |
| `lock` | Thread lock for synchronization |

Returns a batch of experience data.

Sources: [douzero/dmc/utils.py:42-60]()

### 3.3 Optimizer Utilities

#### 3.3.1 `create_optimizers()`

Creates optimizers for the three positions (landlord, landlord_up, landlord_down).

Parameters:

| Parameter | Description |
|-----------|-------------|
| `flags` | Command-line arguments |
| `learner_model` | Learner model |

Returns a dictionary of optimizers.

Sources: [douzero/dmc/utils.py:62-76]()

### 3.4 Actor Function

#### 3.4.1 `act()`

Actor function that runs in a separate process, generating data from the environment and sending it to the buffer.

Parameters:

| Parameter | Description |
|-----------|-------------|
| `i` | Actor index |
| `device` | Device ID ('cpu' or GPU ID) |
| `free_queue` | Queue for free buffer indices |
| `full_queue` | Queue for full buffer indices |
| `model` | Actor model |
| `buffers` | Shared memory buffers |
| `flags` | Command-line arguments |

Sources: [douzero/dmc/utils.py:110-185]()

## 4. Data Flow and Process Communication

The DMC system uses a distributed architecture with interprocess communication via shared memory buffers and queues.

```mermaid
flowchart TB
    subgraph "Actor Processes"
        direction TB
        actor1["Actor 1"]
        actor2["Actor 2"]
        actorN["Actor N"]
    end

    subgraph "Shared Memory"
        free_queue["Free Queue"]
        full_queue["Full Queue"]
        buffers["Buffers"]
    end

    subgraph "Learner Process"
        direction TB
        thread1["Learning Thread 1"]
        thread2["Learning Thread 2"]
        threadM["Learning Thread M"]
    end

    actor1 -->|"Fill buffers"| buffers
    actor2 -->|"Fill buffers"| buffers
    actorN -->|"Fill buffers"| buffers
    
    actor1 -->|"Get indices"| free_queue
    actor2 -->|"Get indices"| free_queue
    actorN -->|"Get indices"| free_queue
    
    actor1 -->|"Put indices"| full_queue
    actor2 -->|"Put indices"| full_queue
    actorN -->|"Put indices"| full_queue
    
    full_queue -->|"Get indices"| thread1
    full_queue -->|"Get indices"| thread2
    full_queue -->|"Get indices"| threadM
    
    thread1 -->|"Get batches"| buffers
    thread2 -->|"Get batches"| buffers
    threadM -->|"Get batches"| buffers
    
    thread1 -->|"Return indices"| free_queue
    thread2 -->|"Return indices"| free_queue
    threadM -->|"Return indices"| free_queue
```

Sources: [douzero/dmc/dmc.py:98-111](), [douzero/dmc/utils.py:42-60](), [douzero/dmc/utils.py:110-185]()

### 4.1 Communication Process

1. Actor processes obtain free buffer indices from the `free_queue`
2. Actors generate experience by interacting with the game environment
3. Actors store experience in shared memory buffers and put buffer indices in the `full_queue`
4. Learner threads get buffer indices from the `full_queue`
5. Learner threads read experience data from buffers and perform learning steps
6. Learner threads return buffer indices to the `free_queue`

## 5. Key Data Structures

### 5.1 Buffers

The DMC system uses shared memory buffers to efficiently transfer data between actor and learner processes.

```python
Buffers = typing.Dict[str, typing.List[torch.Tensor]]
```

Buffer specifications:

| Key | Size | Dtype | Description |
|-----|------|-------|-------------|
| `done` | (T,) | torch.bool | Done flags |
| `episode_return` | (T,) | torch.float32 | Episode returns |
| `target` | (T,) | torch.float32 | Target values |
| `obs_x_no_action` | (T, x_dim) | torch.int8 | Observations without actions |
| `obs_action` | (T, 54) | torch.int8 | Action observations |
| `obs_z` | (T, 5, 162) | torch.int8 | Additional observations |

Sources: [douzero/dmc/utils.py:37](), [douzero/dmc/utils.py:78-108]()

### 5.2 Constants

#### 5.2.1 Card Mappings

```python
Card2Column = {3: 0, 4: 1, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6, 10: 7,
               11: 8, 12: 9, 13: 10, 14: 11, 17: 12}

NumOnes2Array = {0: np.array([0, 0, 0, 0]),
                 1: np.array([1, 0, 0, 0]),
                 2: np.array([1, 1, 0, 0]),
                 3: np.array([1, 1, 1, 0]),
                 4: np.array([1, 1, 1, 1])}
```

Sources: [douzero/dmc/utils.py:16-23]()

## 6. Training Workflow

The complete training workflow in the DMC system follows these steps:

1. Initialize FileWriter for logging
2. Create actor models, buffers, queues, and optimizers
3. Load checkpoints if available
4. Start actor processes to generate experience
5. Start learning threads for each position
6. Periodically save checkpoints and log statistics
7. Continue until reaching the specified total frames

```mermaid
sequenceDiagram
    participant Main as "Main Process"
    participant Actor as "Actor Processes"
    participant Learner as "Learner Threads"
    participant Env as "Game Environment"
    
    Main->>Main: Initialize components
    Main->>Actor: Start actor processes
    Main->>Learner: Start learner threads
    
    loop Until total frames reached
        Actor->>Env: Interact with environment
        Env->>Actor: Return observations & rewards
        Actor->>Main: Store experience in shared buffers
        Learner->>Main: Get batches from buffers
        Learner->>Learner: Update model parameters
        Learner->>Actor: Synchronize actor models
        Main->>Main: Log statistics & save checkpoints
    end
```

Sources: [douzero/dmc/dmc.py:61-254]()

## 7. Usage Examples

### 7.1 Training with DMC

To train DouZero agents using the DMC system, import the `train` function and `parser` from the `douzero.dmc` module and provide appropriate command-line arguments:

```python
from douzero.dmc import train, parser

# Configure training arguments
args = parser.parse_args()
args.xpid = "doudzero_training"
args.save_interval = 30  # Save checkpoint every 30 minutes

# Start training
train(args)
```

Sources: [douzero/dmc/__init__.py:1-3](), [douzero/dmc/dmc.py:61-254]()

---

