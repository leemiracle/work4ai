<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 3 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/04-experiments/slurm-details.md](docs/04-experiments/slurm-details.md)
- [docs/06-architecture/message-passing.md](docs/06-architecture/message-passing.md)
- [docs/06-architecture/overview.md](docs/06-architecture/overview.md)
- [docs/07-advanced-topics/batched-non-batched.md](docs/07-advanced-topics/batched-non-batched.md)
- [docs/07-advanced-topics/double-buffered.md](docs/07-advanced-topics/double-buffered.md)
- [docs/07-advanced-topics/sync-async.md](docs/07-advanced-topics/sync-async.md)
- [docs/09-environment-integrations/atari.md](docs/09-environment-integrations/atari.md)
- [docs/09-environment-integrations/mujoco.md](docs/09-environment-integrations/mujoco.md)
- [docs/09-environment-integrations/vizdoom.md](docs/09-environment-integrations/vizdoom.md)
- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)

</details>



This document describes Sample Factory's distributed reinforcement learning architecture, focusing on the core components, their relationships, and the design principles that enable high-throughput training. For information about specific training parameters and configuration options, see [Configuration](#7). For details about environment integration, see [Environment Integration](#5).

## Design Principles

Sample Factory achieves high throughput through a modular, distributed architecture built on three key principles:

1. **Component Separation**: Training is split into independent, specialized components that can be parallelized separately
2. **Asynchronous Communication**: Components interact through signals and shared memory buffers rather than blocking synchronous calls  
3. **Flexible Deployment**: Components can run in separate processes for parallelization or in a single process for debugging

The system operates by decomposing the traditional RL training loop into discrete stages, each handled by dedicated components that communicate asynchronously.

Sources: [docs/06-architecture/overview.md:10-25](), [sample_factory/algo/runners/runner.py:80-87]()

## Core Component Overview

```mermaid
graph TB
    subgraph "Central Orchestration"
        Runner["Runner<br/>(EventLoopObject)"]
        EventLoop["EventLoop<br/>(Message Hub)"]
    end
    
    subgraph "Data Collection"
        Sampler["AbstractSampler<br/>(Interface)"]
        RolloutWorkers["RolloutWorker[]<br/>(Environment Simulation)"]
        InferenceWorkers["InferenceWorker[]<br/>(Policy Forward Pass)"]
    end
    
    subgraph "Learning Pipeline"
        Batcher["Batcher<br/>(Trajectory Aggregation)"]
        LearnerWorker["LearnerWorker<br/>(Policy Optimization)"]
        Learner["Learner<br/>(SGD Implementation)"]
    end
    
    subgraph "Shared Resources"
        BufferMgr["BufferMgr<br/>(Memory Management)"]
        ParameterServer["ParameterServer<br/>(Weight Sharing)"]
        PolicyVersions["policy_versions_tensor<br/>(Version Tracking)"]
    end
    
    Runner --> EventLoop
    Runner --> Sampler
    Runner --> Batcher
    Runner --> LearnerWorker
    
    Sampler --> RolloutWorkers
    Sampler --> InferenceWorkers
    
    LearnerWorker --> Learner
    Learner --> ParameterServer
    
    BufferMgr --> RolloutWorkers
    BufferMgr --> Batcher
    ParameterServer --> InferenceWorkers
    PolicyVersions --> Learner
    PolicyVersions --> InferenceWorkers
```

Sources: [sample_factory/algo/runners/runner.py:98-100](), [sample_factory/algo/learning/learner.py:125-177](), [sample_factory/algo/utils/shared_buffers.py:152-154]()

## Component Responsibilities

### Runner System

The `Runner` class serves as the central orchestrator, managing the lifecycle of all components and coordinating the training process.

| Component | File Location | Primary Responsibilities |
|-----------|---------------|--------------------------|
| `Runner` | [sample_factory/algo/runners/runner.py:80]() | System initialization, component coordination, statistics collection |
| `EventLoop` | signal_slot library | Message routing, event processing |
| `AlgoObserver` | [sample_factory/algo/runners/runner.py:52]() | Training lifecycle hooks, custom metrics |

The `Runner` creates and connects all system components, manages periodic tasks like checkpointing, and aggregates statistics from distributed workers.

```mermaid
graph LR
    subgraph "Runner Lifecycle"
        Init["init()<br/>Component Creation"]
        Connect["connect_components()<br/>Signal-Slot Wiring"]
        Start["_on_start()<br/>Process Spawning"]
        Monitor["Periodic Tasks<br/>Stats, Checkpoints"]
        Stop["_stop_training()<br/>Graceful Shutdown"]
    end
    
    Init --> Connect
    Connect --> Start
    Start --> Monitor
    Monitor --> Stop
```

Sources: [sample_factory/algo/runners/runner.py:521-542](), [sample_factory/algo/runners/runner.py:626-678]()

### Data Collection Pipeline

```mermaid
graph TB
    subgraph "Sampling Architecture"
        AbstractSampler["AbstractSampler<br/>(sampler.py)"]
        VectorEnvRunner["VectorEnvRunner<br/>(Environment Interface)"]
        RolloutWorker["RolloutWorker<br/>(worker_process.py)"]
        InferenceWorker["InferenceWorker<br/>(policy_worker.py)"]
    end
    
    subgraph "Data Flow"
        Observations["observations<br/>(TensorDict)"]
        Actions["actions<br/>(policy_output_tensors)"]
        Trajectories["trajectories<br/>(traj_buffer_queues)"]
    end
    
    RolloutWorker --> Observations
    Observations --> InferenceWorker
    InferenceWorker --> Actions
    Actions --> RolloutWorker
    RolloutWorker --> Trajectories
```

The sampling system handles environment interaction through specialized workers:

- **Rollout Workers**: Execute environment steps, collect observations and rewards
- **Inference Workers**: Generate actions using the current policy
- **Sampler**: Coordinates workers and manages data flow between them

Sources: [sample_factory/algo/utils/shared_buffers.py:120-149](), [docs/06-architecture/overview.md:47-61]()

### Learning Pipeline

The learning pipeline transforms collected trajectories into policy updates:

```mermaid
graph LR
    subgraph "Learning Components"
        BufferMgr["BufferMgr<br/>(shared_buffers.py)"]
        Batcher["Batcher<br/>(batcher.py)"]
        LearnerWorker["LearnerWorker<br/>(learner_worker.py)"]
        Learner["Learner<br/>(learner.py)"]
    end
    
    subgraph "Data Transformation"
        TrajBuffers["traj_buffer_queues<br/>(Individual Trajectories)"]
        TrainingBatch["training_batch<br/>(Aggregated Dataset)"]
        Minibatches["minibatches<br/>(SGD-ready)"]
        Updates["parameter_updates<br/>(Weight Deltas)"]
    end
    
    BufferMgr --> TrajBuffers
    TrajBuffers --> Batcher
    Batcher --> TrainingBatch
    TrainingBatch --> LearnerWorker
    LearnerWorker --> Learner
    Learner --> Minibatches
    Minibatches --> Updates
```

Sources: [sample_factory/algo/learning/learner.py:671-841](), [sample_factory/algo/learning/batcher.py]()

## Communication Architecture

Sample Factory uses a signal-slot mechanism for asynchronous communication between components:

```mermaid
graph TB
    subgraph "Message Passing System"
        Signal["@signal<br/>(Decorator)"]
        Slot["slot_function<br/>(Handler)"]
        EventLoop["EventLoop<br/>(Message Router)"]
        Queue["faster_fifo.Queue<br/>(IPC Transport)"]
    end
    
    subgraph "Example Signal Flow"
        RolloutWorker["RolloutWorker"]
        BatcherSlot["Batcher.on_new_trajectories()"]
        LearnerSignal["Learner.finished_training_iteration"]
        RunnerSlot["Runner._after_training_iteration()"]
    end
    
    Signal --> EventLoop
    EventLoop --> Queue
    Queue --> Slot
    
    RolloutWorker --> |"p{policy_id}_trajectories"| BatcherSlot
    LearnerSignal --> |"finished_training_iteration"| RunnerSlot
```

Key signal-slot pairs include:

| Signal | Emitter | Slot | Receiver | Purpose |
|--------|---------|------|----------|---------|
| `p{policy_id}_trajectories` | RolloutWorker | `on_new_trajectories` | Batcher | Trajectory delivery |
| `training_batches_available` | Batcher | `on_new_training_batch` | LearnerWorker | Batch delivery |
| `finished_training_iteration` | LearnerWorker | `_after_training_iteration` | Runner | Progress tracking |

Sources: [docs/06-architecture/message-passing.md:17-23](), [sample_factory/algo/runners/runner.py:638-658]()

## Memory Management

The `BufferMgr` handles shared memory allocation for high-throughput data transfer:

```mermaid
graph TB
    subgraph "Buffer Management"
        BufferMgr["BufferMgr<br/>(Configurable)"]
        TrajTensors["traj_tensors_torch<br/>(Dict[Device, TensorDict])"]
        PolicyOutputs["policy_output_tensors_torch<br/>(Dict[Device, Tensor])"]
        Queues["traj_buffer_queues<br/>(Dict[Device, MpQueue])"]
    end
    
    subgraph "Buffer Allocation"
        ObsBuffers["obs: [num_traj, rollout+1, ...]"]
        ActionBuffers["actions: [num_traj, rollout, ...]"]
        RewardBuffers["rewards: [num_traj, rollout]"]
        ValueBuffers["values: [num_traj, rollout+1]"]
    end
    
    BufferMgr --> TrajTensors
    BufferMgr --> PolicyOutputs
    BufferMgr --> Queues
    
    TrajTensors --> ObsBuffers
    TrajTensors --> ActionBuffers
    TrajTensors --> RewardBuffers
    TrajTensors --> ValueBuffers
```

Buffer allocation strategy:
- **Device-specific**: Separate buffer pools for CPU and GPU devices
- **Pre-allocated**: All tensors allocated during initialization with `share_memory_()`
- **Queue-managed**: Buffer indices distributed through queues to coordinate access

Sources: [sample_factory/algo/utils/shared_buffers.py:79-117](), [sample_factory/algo/utils/shared_buffers.py:201-236]()

## Execution Modes

Sample Factory supports multiple execution configurations:

### Serial vs Parallel Mode

```mermaid
graph LR
    subgraph "Serial Mode (--serial_mode=True)"
        SingleProcess["Single Process<br/>All Components"]
        SharedMemory["Direct Memory<br/>Access"]
    end
    
    subgraph "Parallel Mode (--serial_mode=False)"
        MultiProcess["Multiple Processes<br/>Component Distribution"]
        IPCQueues["IPC Queues<br/>faster_fifo"]
    end
    
    SingleProcess --> SharedMemory
    MultiProcess --> IPCQueues
```

### Batched vs Non-Batched Sampling

| Mode | Configuration | Use Case | Tensor Shape |
|------|---------------|----------|--------------|
| Non-batched | `--batched_sampling=False` | Flexible agent control, multi-policy | Individual observations |
| Batched | `--batched_sampling=True` | Vectorized environments, maximum throughput | Batched tensor observations |

Sources: [docs/07-advanced-topics/batched-non-batched.md:6-35](), [sample_factory/algo/utils/shared_buffers.py:173-180]()

### Synchronous vs Asynchronous Training

```mermaid
graph TB
    subgraph "Async Mode (--async_rl=True)"
        AsyncCollect["Continuous Collection"]
        AsyncTrain["Background Training"]
        AsyncBuffer["Buffer Accumulation<br/>(num_batches_to_accumulate)"]
    end
    
    subgraph "Sync Mode (--async_rl=False)"
        SyncCollect["Collect Exact Batch"]
        SyncTrain["Train on Batch"]
        SyncWait["Wait for Completion"]
    end
    
    AsyncCollect --> AsyncBuffer
    AsyncBuffer --> AsyncTrain
    AsyncTrain --> AsyncCollect
    
    SyncCollect --> SyncTrain
    SyncTrain --> SyncWait
    SyncWait --> SyncCollect
```

Sources: [docs/07-advanced-topics/sync-async.md:6-35](), [sample_factory/algo/utils/shared_buffers.py:184-199]()

---

