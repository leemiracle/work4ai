<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RLMatrix.sln](RLMatrix.sln)
- [src/RLMatrix.Common/RLMatrix.Common.csproj](src/RLMatrix.Common/RLMatrix.Common.csproj)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/RLMatrix.csproj](src/RLMatrix/RLMatrix.csproj)

</details>



## Purpose and Scope

This document provides a comprehensive overview of RLMatrix, a type-safe reinforcement learning framework for C# built on TorchSharp. RLMatrix provides implementations of state-of-the-art RL algorithms (PPO, DQN with variants, GAIL), a source generator toolkit for rapid environment development, distributed training infrastructure, and real-time monitoring capabilities.

This overview covers the fundamental architecture, package organization, supported algorithms, and training modes. For specific implementation details:
- Environment development workflows, see [Environment Development](#3)
- Algorithm-specific configurations, see [PPO](#5) and [DQN](#6)
- Distributed training setup, see [Distributed Training](#4.2)
- Real-time monitoring, see [Dashboard and Monitoring](#8)

**Sources**: [README.md:1-86](), [src/RLMatrix/RLMatrix.csproj:1-90]()

---

## System Architecture

RLMatrix is organized into multiple NuGet packages that provide distinct functionality while maintaining clean dependency boundaries. The framework enables both local and distributed reinforcement learning workflows with optional real-time monitoring.

### Package Structure and Dependencies

```mermaid
graph TB
    RLMatrix["RLMatrix<br/>(Core Algorithms)"]
    RLCommon["RLMatrix.Common<br/>(Shared Types)"]
    Toolkit["RLMatrix.Toolkit<br/>(Source Generator)"]
    Server["RLMatrix.Server<br/>(Training Hub)"]
    Remote["RLMatrix.Remote<br/>(Agent Implementations)"]
    CommonRemote["RLMatrix.Common.Remote<br/>(SignalR Client)"]
    Dashboard["RLMatrix.Dashboard<br/>(Blazor UI)"]
    Godot["RLMatrix.Godot<br/>(Godot Integration)"]
    
    TorchSharp["TorchSharp<br/>(Neural Networks)"]
    SignalR["SignalR<br/>(Real-time Comms)"]
    Roslyn["Roslyn<br/>(Code Analysis)"]
    
    RLMatrix --> RLCommon
    RLMatrix --> TorchSharp
    RLMatrix --> SignalR
    
    Toolkit --> RLCommon
    Toolkit --> Roslyn
    
    Server --> RLMatrix
    Server --> Remote
    Server --> SignalR
    
    Remote --> CommonRemote
    CommonRemote --> RLCommon
    CommonRemote --> SignalR
    
    Dashboard --> RLCommon
    Dashboard --> SignalR
    
    Godot --> RLMatrix
    Godot --> RLCommon
```

**Sources**: [src/RLMatrix/RLMatrix.csproj:1-90](), [src/RLMatrix.Common/RLMatrix.Common.csproj:1-44](), [RLMatrix.sln:1-174]()

### Core Package Responsibilities

| Package | Purpose | Key Dependencies |
|---------|---------|------------------|
| `RLMatrix` | Core RL algorithms (PPO, DQN, GAIL), agent implementations, neural network architectures | TorchSharp, RLMatrix.Common, SignalR |
| `RLMatrix.Common` | Shared types, options classes, interfaces (`IEnvironmentAsync`, `IContinuousEnvironmentAsync`) | None (base library) |
| `RLMatrix.Toolkit` | Roslyn-based source generator for environment creation | Roslyn, RLMatrix.Common |
| `RLMatrix.Server` | ASP.NET Core server with SignalR hub for distributed training | RLMatrix, RLMatrix.Remote, SignalR |
| `RLMatrix.Remote` | Remote agent implementations for distributed workflows | RLMatrix.Common.Remote |
| `RLMatrix.Common.Remote` | SignalR client infrastructure for remote agents | RLMatrix.Common, SignalR |
| `RLMatrix.Dashboard` | Blazor-based real-time monitoring dashboard | RLMatrix.Common, SignalR |
| `RLMatrix.Godot` | Godot Engine integration with base environment classes | RLMatrix, RLMatrix.Common |

**Sources**: [src/RLMatrix/RLMatrix.csproj:57-67](), [src/RLMatrix.Common/RLMatrix.Common.csproj:40-43]()

---

## Agent and Algorithm Architecture

RLMatrix provides a hierarchical agent architecture with distinct roles for rollout management, policy execution, and optimization. The framework supports both discrete and continuous action spaces across multiple algorithms.

### Agent Class Hierarchy

```mermaid
graph TB
    subgraph "Rollout Agents (Multi-Environment Management)"
        LocalDiscreteRollout["LocalDiscreteRolloutAgent"]
        LocalContinuousRollout["LocalContinuousRolloutAgent"]
        RemoteDiscreteRollout["RemoteDiscreteRolloutAgent"]
        RemoteContinuousRollout["RemoteContinuousRolloutAgent"]
    end
    
    subgraph "Proxy Agents (RNN Memory & Batch Processing)"
        LocalDiscretePPO["LocalDiscretePPOAgent<br/>IDiscreteProxy"]
        LocalContinuousPPO["LocalContinuousPPOAgent<br/>IContinuousProxy"]
        LocalDiscreteDQN["LocalDiscreteDQNAgent<br/>IDiscreteProxy"]
    end
    
    subgraph "Core Agents (Policy & Optimization)"
        DiscretePPO["IDiscretePPOAgent<br/>DiscreteRecurrentPPOAgent"]
        ContinuousPPO["IContinuousPPOAgent<br/>ContinuousRecurrentPPOAgent"]
        DiscreteDQN["IDiscreteDQNAgent<br/>DiscreteRecurrentDQNAgent"]
    end
    
    subgraph "Optimizers"
        PPOOptimize["PPOOptimize<br/>(Actor-Critic Updates)"]
        QOptimize["QOptimize<br/>(Q-Value Updates)"]
    end
    
    subgraph "Neural Networks"
        Networks["TorchSharp Networks<br/>(IPPONetProvider, IDQNNetProvider)"]
    end
    
    LocalDiscreteRollout --> LocalDiscretePPO
    LocalDiscreteRollout --> LocalDiscreteDQN
    LocalContinuousRollout --> LocalContinuousPPO
    
    LocalDiscretePPO --> DiscretePPO
    LocalContinuousPPO --> ContinuousPPO
    LocalDiscreteDQN --> DiscreteDQN
    
    DiscretePPO --> PPOOptimize
    ContinuousPPO --> PPOOptimize
    DiscreteDQN --> QOptimize
    
    PPOOptimize --> Networks
    QOptimize --> Networks
    
    RemoteDiscreteRollout -.->|"SignalR"| LocalDiscretePPO
    RemoteContinuousRollout -.->|"SignalR"| LocalContinuousPPO
```

**Sources**: [README.md:25-31](), [src/RLMatrix/RLMatrix.csproj:1-90]()

### Algorithm Support Matrix

| Algorithm | Discrete Actions | Continuous Actions | Multi-Head Actions | RNN Support | Experience Replay |
|-----------|------------------|--------------------|--------------------|-------------|-------------------|
| **PPO** (Proximal Policy Optimization) | ✓ | ✓ | ✓ (mixed) | ✓ | Episode-based |
| **DQN** (Deep Q-Network) | ✓ | ✗ | ✓ (discrete multi-head) | ✓ | Transition-based |
| **Double DQN** | ✓ | ✗ | ✓ | ✓ | Transition-based |
| **Dueling DQN** | ✓ | ✗ | ✓ | ✓ | Transition-based |
| **Categorical DQN (C51)** | ✓ | ✗ | ✓ | ✓ | Transition-based |
| **Rainbow DQN** | ✓ | ✗ | ✓ | ✓ | Prioritized replay |
| **GAIL** (Imitation Learning) | ✓ | ✓ | ✓ | ✓ | Discriminator-based |

**Sources**: [README.md:25](), [src/RLMatrix.Server/README.md:13-22]()

---

## Environment Development Approaches

RLMatrix supports two approaches for creating reinforcement learning environments: attribute-based source generation (recommended) and manual interface implementation.

### Environment Creation Workflow

```mermaid
graph LR
    subgraph "Source Generation Approach"
        UserPartial["User Partial Class<br/>@RLMatrixEnvironment<br/>@RLMatrixObservation<br/>@RLMatrixAction<br/>@RLMatrixReward"]
        Generator["RLMatrixSourceGenerator<br/>(IIncrementalGenerator)"]
        GenPartial["Generated Partial Class<br/>RLInit()<br/>GetCurrentState()<br/>Step()<br/>Reset()"]
        
        UserPartial -->|"Compile-time"| Generator
        Generator --> GenPartial
        GenPartial -.->|"Implements"| IEnvironmentAsync
    end
    
    subgraph "Manual Approach"
        ManualClass["User Environment Class"]
        ManualClass -.->|"Implements"| IEnvironmentAsync
    end
    
    subgraph "Core Interfaces"
        IEnvironmentAsync["IEnvironmentAsync<br/>(Discrete Actions)"]
        IContinuousEnv["IContinuousEnvironmentAsync<br/>(Continuous Actions)"]
    end
    
    IEnvironmentAsync -.->|"Extends"| IContinuousEnv
```

**Sources**: [README.md:26](), [src/RLMatrix/RLMatrix.csproj:1-90]()

### Environment Interface Requirements

Both `IEnvironmentAsync` and `IContinuousEnvironmentAsync` define the contract that all environments must fulfill:

| Method/Property | Type | Purpose |
|----------------|------|---------|
| `GetCurrentState()` | `Task<TState>` | Returns current observation state |
| `Step(actions)` | `Task<(float reward, bool isDone)>` | Executes action(s), returns reward and termination flag |
| `Reset()` | `Task` | Resets environment to initial state |
| `StateSize` | `OneOf<int, (int, int)>` | Observation space shape (1D size or 2D dimensions) |
| `ActionSize` | `OneOf<int, int[]>` | Action space shape (single or multi-head) |
| `ContinuousActionSize` | `int` | Number of continuous action dimensions (continuous environments only) |

**Sources**: [src/RLMatrix.Server/README.md:37-88]()

---

## Training Architectures

RLMatrix supports multiple training architectures to accommodate different deployment scenarios, from single-machine local training to distributed multi-node systems.

### Local vs Remote Training Flow

```mermaid
graph TB
    subgraph "Local Training (Single Process)"
        LocalApp["Training Application"]
        LocalRollout["LocalDiscreteRolloutAgent<br/>LocalContinuousRolloutAgent"]
        LocalAgent["LocalPPOAgent / LocalDQNAgent<br/>(Proxy with RNN Memory)"]
        CoreAgent["Core Agent<br/>(DiscreteRecurrentPPOAgent, etc.)"]
        Optimizer["PPOOptimize / QOptimize"]
        NeuralNet["TorchSharp Neural Networks"]
        Memory["Experience Replay<br/>(TransitionInMemory)"]
        
        LocalApp --> LocalRollout
        LocalRollout --> LocalAgent
        LocalAgent --> CoreAgent
        CoreAgent --> Optimizer
        Optimizer --> NeuralNet
        CoreAgent --> Memory
    end
    
    subgraph "Remote Training (Distributed)"
        ClientApp["Client Application"]
        RemoteRollout["RemoteDiscreteRolloutAgent<br/>RemoteContinuousRolloutAgent"]
        SignalRConn["SignalR Connection"]
        
        ServerApp["RLMatrix.Server<br/>(ASP.NET Core)"]
        ExperimentHub["ExperimentDataHub<br/>(SignalR Hub)"]
        ServerAgent["Server-side Agent<br/>(LocalPPOAgent / LocalDQNAgent)"]
        ServerCore["Core Agent + Optimizer"]
        ServerNet["TorchSharp Networks<br/>(GPU)"]
        
        ClientApp --> RemoteRollout
        RemoteRollout --> SignalRConn
        SignalRConn --> ExperimentHub
        ExperimentHub --> ServerAgent
        ServerAgent --> ServerCore
        ServerCore --> ServerNet
    end
    
    subgraph "Shared Components"
        Environments["IEnvironmentAsync<br/>IContinuousEnvironmentAsync<br/>(User-implemented or Generated)"]
    end
    
    LocalRollout --> Environments
    RemoteRollout --> Environments
```

**Sources**: [README.md:32-34](), [src/RLMatrix.Server/README.md:1-117]()

### Multi-Environment Parallelization

RLMatrix supports training across multiple parallel environments within a single rollout agent. Each environment maintains independent state, observation pooling, and episode tracking:

- **LocalDiscreteRolloutAgent / LocalContinuousRolloutAgent**: Manages N parallel environments
- **Episode Trackers**: Per-environment `Episode<TState>` objects track transitions
- **Observation Pooling**: Each environment has its own `RLMatrixPoolingHelper` (when using source-generated environments)
- **RNN Memory**: Proxy agents maintain per-environment hidden states in `memoriesStore` (Guid → RNN Memory)
- **Batch Processing**: States from all environments are batched for efficient neural network inference

**Sources**: [README.md:32]()

---

## Key Framework Capabilities

### Type Safety and Source Generation

RLMatrix leverages C#'s type system and Roslyn source generation to provide compile-time safety and reduce boilerplate:

- **Compile-time Environment Validation**: Source generator validates observation/action/reward methods
- **Automatic Interface Implementation**: Generated code implements `IEnvironmentAsync` or `IContinuousEnvironmentAsync`
- **Type-safe State Representations**: Generic `TState` parameter ensures consistency across agent-environment interactions
- **Multi-head Action Support**: Type-safe handling of mixed discrete/continuous action spaces

**Sources**: [README.md:26-29]()

### Neural Network Backend

RLMatrix uses TorchSharp as its neural network backend, providing:

- **GPU Acceleration**: CUDA support for training and inference (TorchSharp-cuda-windows)
- **Custom Architecture Support**: `IPPONetProvider` and `IDQNNetProvider` interfaces for custom networks
- **Efficient Batching**: Parallel environment states processed in single forward passes
- **Recurrent Network Support**: LSTM/GRU integration for partially observable environments

**Sources**: [src/RLMatrix/RLMatrix.csproj:64-65](), [README.md:29]()

### Real-time Monitoring

The `SignalRDashboardClient` and `RLMatrix.Dashboard` provide production-ready monitoring:

| Feature | Implementation |
|---------|---------------|
| Metric Collection | Rx.NET `BehaviorSubject` per metric type |
| Data Batching | `ConcurrentQueue` with 1-second timer, 100-item batches |
| Protocol | SignalR with MessagePack serialization |
| Visualization | Plotly.js real-time charts in Blazor UI |
| Remote Control | Bidirectional commands (save/load model, save buffer) |
| Data Export | CSV export via `IExportService` |

**Sources**: [README.md:33]()

### Experience Replay and Transitions

RLMatrix maintains two transition representations:

- **`TransitionInMemory<TState>`**: In-memory representation with linked-list structure for episode boundaries
  - Fields: `state`, `discreteActions`, `continuousActions`, `reward`, `nextState`
  - Links: `nextTransition`, `previousTransition` for temporal coherence
  - Used by: PPO (episode-based), DQN (transition-based)
  
- **`TransitionPortable<TState>`**: Serializable representation with GUID-based linking
  - Fields: Same as `TransitionInMemory` plus `guid`, `nextTransitionGuid`
  - Used for: Remote training, persistence

**Sources**: [src/RLMatrix/Agents/Common/Transition.cs:1-144]()

---

## Technology Stack

### Framework Targets

RLMatrix supports multiple .NET target frameworks for broad compatibility:

| Target Framework | Usage |
|------------------|-------|
| `net9.0` | Latest .NET features, best performance |
| `net8.0` | Current LTS version |
| `netstandard2.0` | Unity compatibility, wider ecosystem support |

**Sources**: [src/RLMatrix/RLMatrix.csproj:4](), [src/RLMatrix.Common/RLMatrix.Common.csproj:3]()

### External Dependencies

```mermaid
graph LR
    RLMatrix["RLMatrix Core"]
    
    TorchSharp["TorchSharp 0.102.2<br/>(Neural Networks)"]
    TorchVision["TorchVision 0.102.2<br/>(Vision Models)"]
    SignalR["SignalR 8.0.6<br/>(Real-time Comms)"]
    Reactive["System.Reactive 6.0.1<br/>(Rx.NET)"]
    Unpacker["IEnumerableUnpacker 1.0.3<br/>(Attribute-based Unpacking)"]
    Json["System.Text.Json 8.0.5<br/>(Serialization)"]
    RLCommonPkg["RLMatrix.Common 0.5.2"]
    
    RLMatrix --> TorchSharp
    RLMatrix --> TorchVision
    RLMatrix --> SignalR
    RLMatrix --> Reactive
    RLMatrix --> Unpacker
    RLMatrix --> Json
    RLMatrix --> RLCommonPkg
```

**Sources**: [src/RLMatrix/RLMatrix.csproj:58-66]()

---

## Licensing

RLMatrix uses a dual-license model:

- **MIT License**: For individuals, academic institutions, and organizations with annual revenue or capital under $100,000 USD
- **Commercial License**: Required for entities exceeding the revenue/capital threshold or their subsidiaries/affiliates

The MIT License permits commercial use (including selling games/products built with RLMatrix) as long as the eligibility criteria are met. The license applies to RLMatrix and all derivative works or partial code usage.

**Sources**: [README.md:48-50](), [src/RLMatrix.Server/LICENSE.txt:1-147]()

---

## Getting Started

For practical implementation guidance:
- New users should start with [Quick Start Guide](#1.1)
- Environment creation details in [Using the Source Generator](#3.1)
- Algorithm selection guidance in [PPO](#5) and [DQN](#6)
- Example implementations in [Examples and Tutorials](#10)

The framework is distributed via NuGet:
- Primary package: `RLMatrix` (version 0.5.2)
- Game engine integration: `RLMatrix.Godot`
- Development tools: `RLMatrix.Toolkit`
- Shared types: `RLMatrix.Common`

**Sources**: [README.md:7-8](), [src/RLMatrix/RLMatrix.csproj:26]()

---

