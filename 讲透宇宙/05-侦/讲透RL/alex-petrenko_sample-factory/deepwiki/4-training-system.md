<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 4 Training System · fetched 2026-11-13 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sample_factory/algo/learning/learner.py](sample_factory/algo/learning/learner.py)
- [sample_factory/algo/runners/runner.py](sample_factory/algo/runners/runner.py)
- [sample_factory/algo/utils/shared_buffers.py](sample_factory/algo/utils/shared_buffers.py)
- [sample_factory/algo/utils/torch_utils.py](sample_factory/algo/utils/torch_utils.py)
- [sample_factory/benchmarking/benchmarking_isaacgym_ant.txt](sample_factory/benchmarking/benchmarking_isaacgym_ant.txt)
- [sample_factory/train.py](sample_factory/train.py)

</details>



The Training System encompasses the core orchestration and execution of reinforcement learning experiments in Sample Factory. It coordinates the entire training pipeline from environment sampling to policy optimization, managing the flow of data between distributed components and ensuring efficient resource utilization.

For information about specific components within the training system, see [Runner and Orchestration](#4.1), [Sampling and Data Collection](#4.2), and [Learning and Optimization](#4.3). For environment setup and integration, see [Environment System](#5.1). For configuration management, see [Configuration System](#7.1).

## Training Architecture Overview

The training system is built around a distributed, message-passing architecture that separates concerns between data collection, learning, and orchestration:

```mermaid
graph TB
    subgraph "Training System Core"
        RUNNER["Runner<br/>(EventLoopObject)"]
        EVENTLOOP["EventLoop<br/>(Message Hub)"]
        BUFFERS["BufferMgr<br/>(Shared Memory)"]
    end
    
    subgraph "Learning Components"
        LEARNER["LearnerWorker<br/>(Policy Training)"]
        BATCHER["Batcher<br/>(Data Preparation)"]
        PARAM_SERVER["ParameterServer<br/>(Weight Sharing)"]
    end
    
    subgraph "Sampling Components"
        SAMPLER["AbstractSampler<br/>(Coordinator)"]
        ROLLOUT["RolloutWorker<br/>(Environment Steps)"]
        INFERENCE["InferenceWorker<br/>(Policy Forward)"]
    end
    
    subgraph "Configuration & Monitoring"
        CFG["Config<br/>(Parameters)"]
        SUMMARIES["SummaryWriter<br/>(TensorBoard)"]
        CHECKPOINTS["Checkpoint System<br/>(Model Persistence)"]
    end
    
    RUNNER --> EVENTLOOP
    RUNNER --> BUFFERS
    RUNNER --> CFG
    
    EVENTLOOP -.->|"signals/slots"| LEARNER
    EVENTLOOP -.->|"signals/slots"| BATCHER
    EVENTLOOP -.->|"signals/slots"| SAMPLER
    
    LEARNER --> PARAM_SERVER
    LEARNER --> CHECKPOINTS
    BATCHER --> BUFFERS
    
    SAMPLER --> ROLLOUT
    SAMPLER --> INFERENCE
    ROLLOUT --> BUFFERS
    INFERENCE --> PARAM_SERVER
    
    RUNNER --> SUMMARIES
    LEARNER --> SUMMARIES
```

Sources: [sample_factory/algo/runners/runner.py:80-184](), [sample_factory/train.py:12-29](), [sample_factory/algo/utils/shared_buffers.py:152-240]()

## Training Pipeline Flow

The training system operates through a coordinated pipeline that continuously cycles between data collection and learning:

```mermaid
flowchart TD
    START["run_rl()"] --> MAKE_RUNNER["make_runner()<br/>SerialRunner | ParallelRunner"]
    MAKE_RUNNER --> INIT["runner.init()<br/>Environment Info & Buffer Setup"]
    
    INIT --> CONNECT["connect_components()<br/>Signal-Slot Connections"]
    CONNECT --> RUN_START["runner.run()<br/>Start Event Loop"]
    
    RUN_START --> INIT_WORKERS["Initialize Components<br/>Learner → Batcher → Sampler"]
    
    INIT_WORKERS --> SAMPLING_LOOP["Sampling Loop"]
    SAMPLING_LOOP --> COLLECT["collect_trajectories()<br/>RolloutWorker.env_step()"]
    COLLECT --> INFERENCE["generate_actions()<br/>InferenceWorker.forward()"]
    INFERENCE --> BUFFER_WRITE["Write to Trajectory Buffers<br/>BufferMgr.traj_tensors_torch"]
    
    BUFFER_WRITE --> BATCH_CHECK{"Enough Data<br/>for Training?"}
    BATCH_CHECK -->|"No"| SAMPLING_LOOP
    BATCH_CHECK -->|"Yes"| PREPARE_BATCH["Batcher.on_new_trajectories()<br/>Prepare Training Data"]
    
    PREPARE_BATCH --> LEARN["LearnerWorker.on_new_training_batch()<br/>Policy Optimization"]
    LEARN --> UPDATE_PARAMS["ParameterServer.update()<br/>Share New Weights"]
    UPDATE_PARAMS --> CHECK_DONE{"Training<br/>Complete?"}
    
    CHECK_DONE -->|"No"| SAMPLING_LOOP
    CHECK_DONE -->|"Yes"| SAVE_FINAL["Save Final Checkpoint"]
    SAVE_FINAL --> END["Experiment Complete"]
    
    LEARN --> SUMMARIES["Write Summaries<br/>TensorBoard/WandB"]
    LEARN --> CHECKPOINTS["Save Checkpoints<br/>Periodic & Best"]
```

Sources: [sample_factory/train.py:31-41](), [sample_factory/algo/runners/runner.py:626-679](), [sample_factory/algo/learning/learner.py:671-841]()

## Core Training Components

### Runner System

The `Runner` class serves as the central orchestrator, managing the lifecycle of all training components:

| Component | Class | Responsibility |
|-----------|-------|----------------|
| **Serial Runner** | `SerialRunner` | Single-process training execution |
| **Parallel Runner** | `ParallelRunner` | Multi-process distributed training |
| **Event Loop** | `EventLoop` | Message passing and component coordination |
| **Timer System** | `Timer` | Periodic tasks (checkpointing, summaries) |

The Runner manages several critical responsibilities:
- **Component Lifecycle**: Initializing and connecting learners, batchers, and samplers
- **Message Routing**: Processing messages from workers via signal-slot system
- **Performance Monitoring**: Tracking FPS, throughput, and training statistics
- **Resource Management**: Memory monitoring and component heartbeat checking

Sources: [sample_factory/algo/runners/runner.py:80-184](), [sample_factory/train.py:12-29]()

### Buffer Management

The `BufferMgr` handles shared memory allocation and trajectory data management:

```mermaid
graph LR
    subgraph "Buffer Allocation"
        TRAJ_BUFFERS["Trajectory Buffers<br/>alloc_trajectory_tensors()"]
        POLICY_OUTPUTS["Policy Output Buffers<br/>alloc_policy_output_tensors()"]
        DEVICE_MAPPING["Per-Device Allocation<br/>buffers_per_device"]
    end
    
    subgraph "Data Flow"
        SAMPLING["Sampling Workers"] --> WRITE["Write Trajectories"]
        WRITE --> TRAJ_BUFFERS
        POLICY_OUTPUTS --> READ["Read Policy Outputs"] 
        READ --> SAMPLING
    end
    
    subgraph "Memory Management"
        QUEUES["Buffer Queues<br/>traj_buffer_queues"]
        SHARING["Shared Memory<br/>share_memory_()"]
        VERSIONS["Policy Versions<br/>policy_versions"]
    end
    
    TRAJ_BUFFERS --> QUEUES
    POLICY_OUTPUTS --> SHARING
    DEVICE_MAPPING --> VERSIONS
```

Key buffer characteristics:
- **Device-aware**: Separate buffers for CPU/GPU devices based on worker allocation
- **Shared Memory**: Zero-copy data sharing between processes using `share_memory_()`
- **Queue Management**: FIFO queues for available buffer slots
- **Trajectory Storage**: Observations, actions, rewards, and policy outputs

Sources: [sample_factory/algo/utils/shared_buffers.py:79-240]()

### Learning Orchestration

The learning process is managed through a coordinated flow between `Batcher` and `LearnerWorker`:

```mermaid
sequenceDiagram
    participant S as Sampler
    participant B as Batcher
    participant L as LearnerWorker
    participant P as ParameterServer
    
    S->>B: new_trajectories signal
    B->>B: Accumulate trajectories
    B->>B: Check batch size threshold
    B->>L: training_batches_available signal
    L->>L: _train() - SGD optimization
    L->>P: Update policy weights
    L->>B: training_batch_released signal
    B->>S: resume_experience_collection signal
    L->>Runner: finished_training_iteration signal
```

The `Learner` class implements the core optimization loop:
- **Loss Calculation**: Policy loss, value loss, exploration loss via `_calculate_losses()`
- **Optimizer Step**: Gradient computation and parameter updates
- **Learning Rate Scheduling**: Multiple scheduling strategies (`LearningRateScheduler`)
- **Checkpointing**: Periodic and best-model saving

Sources: [sample_factory/algo/learning/learner.py:125-255](), [sample_factory/algo/runners/runner.py:626-679]()

## Configuration and Lifecycle Management

The training system supports flexible configuration and experiment management:

### Training Modes

| Mode | Implementation | Use Case |
|------|---------------|----------|
| **Serial** | `SerialRunner` | Debugging, small experiments |
| **Parallel** | `ParallelRunner` | High-throughput training |
| **Async RL** | `cfg.async_rl=True` | Continuous learning during sampling |
| **Sync RL** | `cfg.async_rl=False` | Synchronized batch learning |

### Experiment Lifecycle

The training system manages experiment state through several mechanisms:
- **Restart Behavior**: Resume, restart, or overwrite existing experiments
- **Checkpoint Loading**: Automatic recovery from latest or best checkpoints
- **Configuration Persistence**: Saving and loading experiment parameters
- **Git Integration**: Tracking code changes for reproducibility

Sources: [sample_factory/algo/runners/runner.py:207-231](), [sample_factory/algo/learning/learner.py:300-311]()

## Performance Monitoring and Statistics

The training system provides comprehensive monitoring through multiple channels:

### Statistics Collection

```mermaid
graph TB
    subgraph "Stats Sources"
        LEARNER_STATS["Learner Stats<br/>loss, lr, grad_norm"]
        SAMPLING_STATS["Sampling Stats<br/>fps, episodes, rewards"]
        SYSTEM_STATS["System Stats<br/>memory, heartbeats"]
    end
    
    subgraph "Aggregation"
        MSG_HANDLERS["Message Handlers<br/>_process_msg()"]
        AVG_STATS["Averaged Stats<br/>policy_avg_stats"]
        TIMING_STATS["Timing Stats<br/>Timing.timeit()"]
    end
    
    subgraph "Output"
        CONSOLE["Console Logging<br/>print_stats()"]
        TENSORBOARD["TensorBoard<br/>SummaryWriter"]
        WANDB["Weights & Biases<br/>wandb integration"]
    end
    
    LEARNER_STATS --> MSG_HANDLERS
    SAMPLING_STATS --> MSG_HANDLERS
    SYSTEM_STATS --> MSG_HANDLERS
    
    MSG_HANDLERS --> AVG_STATS
    MSG_HANDLERS --> TIMING_STATS
    
    AVG_STATS --> CONSOLE
    AVG_STATS --> TENSORBOARD
    TIMING_STATS --> WANDB
```

Key metrics tracked include:
- **Performance**: FPS, sample throughput, policy lag
- **Training Progress**: Loss values, learning rate, gradient norms
- **Episode Statistics**: Rewards, episode length, success rates
- **System Health**: Memory usage, component heartbeats, queue sizes

Sources: [sample_factory/algo/runners/runner.py:291-424](), [sample_factory/algo/learning/learner.py:843-925]()

---

