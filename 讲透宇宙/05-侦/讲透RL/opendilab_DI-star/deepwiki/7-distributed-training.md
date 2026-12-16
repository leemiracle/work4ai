<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-star · page 7 Distributed Training · fetched 2026-12-07 -->

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [distar/ctools/torch_utils/lr_scheduler_util.py](distar/ctools/torch_utils/lr_scheduler_util.py)
- [distar/ctools/worker/learner/base_learner.py](distar/ctools/worker/learner/base_learner.py)

</details>



## Purpose and Scope

This document details how to set up and utilize distributed training capabilities in DI-star. Distributed training allows you to accelerate model training across multiple GPUs and/or machines, which is essential for training competitive StarCraft II agents. The training pipeline in DI-star supports distribution for both Supervised Learning (SL) and Reinforcement Learning (RL) scenarios.

For information about training on a single machine with limited resources, see [Small-Scale Training Guide](#6).

Sources: [README.md:141-147](), [README.md:181-182]()

## System Architecture

The distributed training architecture in DI-star follows a coordinator-learner-actor pattern, which allows efficient parallelization of different training components.

### Distributed Architecture Diagram

```mermaid
flowchart TD
    subgraph "Distributed Training System"
        A["Coordinator"] --> B["Learner(s)"]
        A --> C["Actor(s)"]
        
        C -- "Trajectories/Replay Data" --> A
        A -- "Trajectories/Replay Data" --> B
        B -- "Model Updates" --> A
        A -- "Model Updates" --> C
    end
    
    subgraph "League System"
        D["League Manager"] -- "Opponent Selection" --> A
    end
    
    subgraph "External"
        E["StarCraft II Environment"] <--> C
    end
```

Sources: [README.md:175-181](), [distar/ctools/worker/learner/base_learner.py:36-57]()

### Component Roles

| Component | Role |
|-----------|------|
| Coordinator | Central manager that orchestrates communication between actors and learners |
| Learner | Updates model parameters based on training data; can be distributed across multiple GPUs |
| Actor | Interacts with StarCraft II environment to collect data (for RL) or processes replay files (for SL) |
| League Manager | (For RL self-play) Manages population of agents and selects opponents |

Sources: [README.md:175-181]()

## Distributed PyTorch Implementation

DI-star's distributed training is built on top of PyTorch's distributed capabilities. The system handles initialization, gradient synchronization, and process coordination.

### Distributed Training Core Components

```mermaid
classDiagram
    class BaseLearner {
        -use_distributed: bool
        -rank: int
        -world_size: int
        +__init__(cfg, method, init_method, rank, world_size)
        +_train(data)
        +run(max_iterations)
        +close()
    }
    
    class DistModule {
        +sync_gradients()
    }
    
    class dist_utils {
        +dist_init(method, init_method, rank, world_size)
        +dist_finalize()
    }
    
    BaseLearner --> DistModule : uses
    BaseLearner --> dist_utils : calls
```

The `BaseLearner` class is the foundation for distributed training, handling initialization, synchronization, and cleanup of the distributed environment.

Sources: [distar/ctools/worker/learner/base_learner.py:36-57](), [distar/ctools/worker/learner/base_learner.py:204-212]()

## Setting Up Distributed Training

### Configuration Parameters

The distributed training configuration is controlled by several key parameters:

| Parameter | Description |
|-----------|-------------|
| `init_method` | URL for initialization of the distributed process group (e.g., `tcp://127.0.0.1`) |
| `rank` | Unique identifier for each process (0 to world_size-1) |
| `world_size` | Total number of processes in the distributed training |
| `remote` | Flag to indicate remote execution of learner/actor |

Sources: [README.md:141-160]()

### Multi-GPU Setup on a Single Machine

To run distributed SL training on a machine with multiple GPUs:

1. Start the coordinator process:
```bash
python -m distar.bin.sl_train --type coordinator
```

2. Start multiple learner processes (one per GPU):
```bash
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 0 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 1 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 2 --world_size 4
python -m distar.bin.sl_train --type learner --remote --init_method tcp://127.0.0.1 --rank 3 --world_size 4
```

3. Start the replay actor process:
```bash
python -m distar.bin.sl_train --type replay_actor --data <path>
```

Sources: [README.md:151-160]()

### Multi-Machine Setup

For distributed training across multiple machines, you need to:

1. Choose a machine to host the coordinator
2. Configure the `init_method` to use the coordinator machine's IP address
3. Set the proper `rank` for each process (must be unique across all machines)
4. Ensure all machines can communicate via the specified network protocol

Sources: [README.md:153-155]()

## Distributed Training Workflow

### Supervised Learning (SL) Distributed Workflow

```mermaid
sequenceDiagram
    participant ReplayActor
    participant Coordinator
    participant Learner1
    participant Learner2
    
    ReplayActor->>ReplayActor: Process replay data
    ReplayActor->>Coordinator: Send processed data
    Coordinator->>Learner1: Distribute batch 1
    Coordinator->>Learner2: Distribute batch 2
    
    Learner1->>Learner1: Forward pass
    Learner2->>Learner2: Forward pass
    
    Learner1->>Learner1: Backward pass
    Learner2->>Learner2: Backward pass
    
    Learner1->>Learner1: Sync gradients
    Learner2->>Learner2: Sync gradients
    
    Learner1->>Learner1: Update model
    Learner2->>Learner2: Update model
    
    Learner1->>Coordinator: Report metrics
    Learner2->>Coordinator: Report metrics
```

Sources: [README.md:135-139](), [distar/ctools/worker/learner/base_learner.py:184-214]()

### Reinforcement Learning (RL) Distributed Workflow

```mermaid
sequenceDiagram
    participant Actor
    participant League
    participant Coordinator
    participant Learner
    
    League->>Actor: Select opponent
    Actor->>Actor: Generate gameplay data
    Actor->>Coordinator: Send trajectories
    Coordinator->>Learner: Distribute trajectories
    
    Learner->>Learner: Update policy
    Learner->>Coordinator: Send model updates
    Coordinator->>Actor: Distribute model updates
    
    Actor->>League: Update player statistics
```

Sources: [README.md:175-180]()

## Implementation Details

### Gradient Synchronization

In distributed mode, after the backward pass, DI-star synchronizes gradients across all learner processes:

```python
# Inside _train method
loss.backward()
if self._use_distributed:
    self._model.sync_gradients()
gradient = self._grad_clip.apply(self._model.parameters())
self._optimizer.step()
```

This ensures consistent updates across all workers.

Sources: [distar/ctools/worker/learner/base_learner.py:204-212]()

### Learning Rate Scheduling

DI-star supports learning rate warm-up for distributed training to help with training stability:

```mermaid
graph TD
    A["Initialize Training"] --> B["Gradual Learning Rate Warm-up"]
    B --> C["Regular LR Scheduling"]
    C --> D["LR Decay at Intervals"]
    
    style A fill:#f9f9f9
    style B fill:#f9f9f9
    style C fill:#f9f9f9
    style D fill:#f9f9f9
```

The `GradualWarmupScheduler` progressively increases the learning rate for a specified number of steps before applying the configured learning rate decay schedule.

Sources: [distar/ctools/worker/learner/base_learner.py:157-181](), [distar/ctools/torch_utils/lr_scheduler_util.py:7-48]()

## Performance Considerations

### Resource Allocation

| Component | Resource Needs |
|-----------|---------------|
| Coordinator | Minimal CPU, moderate memory |
| Learner | High GPU memory, significant CPU |
| Actor | Moderate CPU, minimal GPU (if using) |
| League | Moderate CPU, high memory for many agents |

### Optimization Tips

1. **Batch Size**: Increase the batch size proportionally to the number of GPUs for better efficiency
2. **Data Prefetching**: DI-star's data loading is designed to prefetch data to avoid GPU starvation
3. **Communication Overhead**: Consider network bandwidth when distributing across machines
4. **Memory Management**: Monitor GPU memory usage, especially with large models or batch sizes

Sources: [distar/ctools/worker/learner/base_learner.py:97-182]()

## Conclusion

Distributed training in DI-star enables efficient scaling of the training process across multiple GPUs and machines. By separating the system into coordinator, learner, and actor components, DI-star achieves good parallelization of computation and data collection. This architecture is crucial for training competitive StarCraft II agents, which require processing large amounts of gameplay data and performing compute-intensive neural network training.

For more details on the specific learning algorithms used in training, refer to [Supervised Learning (SL)](#3.1) and [Reinforcement Learning (RL)](#3.2) sections.

Sources: [README.md:1-17](), [README.md:141-160](), [README.md:175-182]()

---

