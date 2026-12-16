<!-- source: DeepWiki mcp.deepwiki.com · repo alex-petrenko/sample-factory · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [docs/04-experiments/slurm-details.md](docs/04-experiments/slurm-details.md)
- [docs/06-architecture/message-passing.md](docs/06-architecture/message-passing.md)
- [docs/06-architecture/overview.md](docs/06-architecture/overview.md)
- [docs/07-advanced-topics/batched-non-batched.md](docs/07-advanced-topics/batched-non-batched.md)
- [docs/07-advanced-topics/double-buffered.md](docs/07-advanced-topics/double-buffered.md)
- [docs/07-advanced-topics/sync-async.md](docs/07-advanced-topics/sync-async.md)
- [docs/09-environment-integrations/atari.md](docs/09-environment-integrations/atari.md)
- [docs/09-environment-integrations/mujoco.md](docs/09-environment-integrations/mujoco.md)
- [docs/09-environment-integrations/vizdoom.md](docs/09-environment-integrations/vizdoom.md)
- [docs/index.md](docs/index.md)
- [mkdocs.yml](mkdocs.yml)
- [setup.py](setup.py)

</details>



This document provides a comprehensive introduction to Sample Factory, covering its purpose as a high-throughput reinforcement learning framework, core architectural principles, and key components. For detailed information about installation and setup, see [Installation and Setup](#2.1). For specific environment integrations, see [Built-in Environments](#5.2).

## What is Sample Factory

Sample Factory is a high-throughput reinforcement learning codebase focused on very efficient synchronous and asynchronous implementations of policy gradients, specifically Proximal Policy Optimization (PPO) and its asynchronous variant APPO. The framework is designed to maximize learning throughput while minimizing training time and hardware requirements across a wide range of domains.

The system is built around a distributed, modular architecture that separates RL training into independent components that can be accelerated and parallelized independently. This enables optimal performance across different environment types, from CPU-based simulations to GPU-accelerated physics engines.

**Sources:** [README.md:32-37](), [docs/index.md:26-31](), [setup.py:44-51]()

## Key Features

Sample Factory provides several distinguishing capabilities:

| Feature Category | Capabilities |
|-----------------|-------------|
| **Architecture** | Highly optimized distributed algorithm architecture, synchronous and asynchronous training modes |
| **Environments** | CPU-based and GPU-accelerated environment support, vectorized and non-vectorized environments |
| **Training Modes** | Single-agent, multi-agent, self-play, population-based training (PBT) |
| **Action/Observation Spaces** | Discrete, continuous, hybrid action spaces; vector-based, image-based, dictionary observations |
| **Development** | Serial single-process mode for debugging, automatic model architecture creation |
| **Integration** | HuggingFace Hub integration, WandB and Tensorboard monitoring, custom environment support |

The framework automatically creates model architectures by parsing action and observation space specifications, while supporting custom model architectures for specialized use cases.

**Sources:** [README.md:51-66](), [docs/index.md:45-59](), [setup.py:56-73]()

## High-Level System Architecture

The following diagram shows the main system components and their relationships, using the actual code entity names:

```mermaid
graph TB
    subgraph "Main Process"
        Runner["Runner<br/>(run_rl.py)"]
        EventLoop["EventLoop<br/>(signal-slot-mp)"]
    end
    
    subgraph "Sampling Subsystem"
        Sampler["Sampler<br/>(sampler.py)"]
        RolloutWorkers["RolloutWorker[]<br/>(rollout_worker.py)"]
        InferenceWorkers["InferenceWorker[]<br/>(inference_worker.py)"]
        VectorEnvRunner["VectorEnvRunner<br/>(vector_env_runner.py)"]
    end
    
    subgraph "Learning Subsystem"
        Batcher["Batcher<br/>(batcher.py)"]
        Learner["Learner<br/>(learner.py)"]
        PolicyWorker["PolicyWorker<br/>(policy_worker.py)"]
    end
    
    subgraph "Shared Resources"
        BufferMgr["BufferMgr<br/>(shared_buffers.py)"]
        ParamServer["ParameterServer<br/>(param_server.py)"]
        InferenceQueues["inference_queues<br/>(multiprocessing.Queue)"]
    end
    
    Runner --> EventLoop
    Runner --> Sampler
    Runner --> Batcher
    Runner --> Learner
    
    EventLoop -.->|"signals/slots"| Sampler
    EventLoop -.->|"signals/slots"| Batcher
    EventLoop -.->|"signals/slots"| Learner
    
    Sampler --> RolloutWorkers
    Sampler --> InferenceWorkers
    RolloutWorkers --> VectorEnvRunner
    
    RolloutWorkers --> InferenceQueues
    InferenceWorkers --> InferenceQueues
    
    RolloutWorkers --> BufferMgr
    InferenceWorkers --> BufferMgr
    Batcher --> BufferMgr
    
    InferenceWorkers --> ParamServer
    Learner --> ParamServer
    PolicyWorker --> ParamServer
    
    Batcher --> Learner
```

The architecture implements asynchronous message passing between components using a signal-slot mechanism, while data flows through shared memory buffers to minimize overhead. The `Runner` class serves as the central orchestrator that bootstraps and coordinates all system components.

**Sources:** [docs/06-architecture/overview.md:6-45](), [docs/06-architecture/message-passing.md:7-16]()

## Core Component Responsibilities

### Training Pipeline Components

```mermaid
graph LR
    subgraph "Data Collection"
        RolloutWorker["RolloutWorker<br/>env.step()"]
        VectorEnvRunner["VectorEnvRunner<br/>trajectory collection"]
    end
    
    subgraph "Policy Inference"
        InferenceWorker["InferenceWorker<br/>policy.forward()"]
        PolicyWorker["PolicyWorker<br/>neural network"]
    end
    
    subgraph "Learning Pipeline"
        Batcher["Batcher<br/>trajectory batching"]
        Learner["Learner<br/>SGD optimization"]
    end
    
    subgraph "Coordination"
        Runner["Runner<br/>system orchestration"]
        Sampler["Sampler<br/>worker coordination"]
    end
    
    RolloutWorker --> VectorEnvRunner
    VectorEnvRunner -.->|"observations"| InferenceWorker
    InferenceWorker --> PolicyWorker
    PolicyWorker -.->|"actions"| VectorEnvRunner
    VectorEnvRunner -.->|"trajectories"| Batcher
    Batcher --> Learner
    Learner -.->|"updated weights"| PolicyWorker
    
    Runner --> Sampler
    Sampler --> RolloutWorker
    Sampler --> InferenceWorker
```

Each component has specific responsibilities in the training pipeline:

- **RolloutWorker**: Manages environment simulation by calling `env.step()` and collecting observations, actions, and rewards
- **InferenceWorker**: Performs policy inference by running neural network forward passes to generate actions
- **Batcher**: Aggregates trajectories from multiple rollout workers into training datasets
- **Learner**: Executes SGD optimization on batched trajectory data to update policy parameters
- **Runner**: Orchestrates the entire system lifecycle, handles configuration, and manages component communication

The number of each component type is configurable via command-line parameters such as `--num_workers`, `--policy_workers_per_policy`, and `--num_batches_per_epoch`.

**Sources:** [docs/06-architecture/overview.md:32-76]()

## Communication and Data Flow

Sample Factory uses two primary mechanisms for inter-component communication:

### Signal-Slot Message Passing

The system implements an asynchronous message passing protocol inspired by Qt's signals and slots, enabling components to communicate across process boundaries:

```mermaid
graph TD
    subgraph "Signal Examples"
        TrajectorySignal["'p{policy_id}_trajectories'<br/>(rollout → batcher)"]
        AdvanceSignal["'advance{worker_idx}'<br/>(inference → rollout)"]
        WeightSignal["'updated_weights'<br/>(learner → inference)"]
    end
    
    subgraph "EventLoop Processing"
        EventLoop["EventLoop.process_signals()"]
        SignalQueue["signal_queue<br/>(faster-fifo)"]
        SlotDispatch["slot_dispatch()"]
    end
    
    TrajectorySignal --> SignalQueue
    AdvanceSignal --> SignalQueue  
    WeightSignal --> SignalQueue
    SignalQueue --> EventLoop
    EventLoop --> SlotDispatch
```

### Shared Memory Buffers

Data-intensive communication uses shared memory buffers managed by `BufferMgr` to avoid serialization overhead:

- Trajectory data flows from `RolloutWorker` to `Batcher` via shared tensors
- Neural network weights are distributed from `Learner` to `InferenceWorker` instances via `ParameterServer`
- Observations and actions are passed through shared memory between rollout and inference components

**Sources:** [docs/06-architecture/message-passing.md:17-39](), [docs/06-architecture/overview.md:20-24]()

## Environment Integration

Sample Factory provides a unified interface for diverse environment types through the `make_env` system and environment wrappers. The framework supports both synchronous and asynchronous execution modes, with automatic adaptation for CPU-based and GPU-accelerated environments.

For detailed information about specific environment integrations, see [Environment System](#5.1) and [Built-in Environments](#5.2). For creating custom environments, see [Custom Environments](#5.3).

For comprehensive architectural details, see [Core Architecture](#3). For training system specifics, see [Training System](#4). For configuration options, see [Configuration System](#7.1).

**Sources:** [README.md:110-111](), [docs/index.md:61-66]()

---

