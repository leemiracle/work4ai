# Page: Overview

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

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix.Toolkit/EnvironmentInfo.cs](src/RLMatrix.Toolkit/EnvironmentInfo.cs)
- [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj](src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj)
- [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs](src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)

</details>



## Purpose and Scope

This guide provides a minimal working example for getting started with RLMatrix. It covers:
- Package installation
- Environment creation using the source generator approach
- Agent initialization with PPO or DQN
- Basic training loop execution

For manual environment implementation without source generation, see [Manual Environment Implementation](#3.2). For distributed training setup, see [Distributed Training](#4.2). For detailed algorithm configuration, see [PPO Configuration](#5.2) and [DQN Configuration](#6.2).

---

## Prerequisites and Package Installation

### Required Packages

RLMatrix requires two NuGet packages for a basic setup:

| Package | Purpose | Version |
|---------|---------|---------|
| `RLMatrix` | Core RL algorithms (PPO, DQN, GAIL) and agents | Latest |
| `RLMatrix.Toolkit` | Source generator for environment creation | Latest |

```bash
dotnet add package RLMatrix
dotnet add package RLMatrix.Toolkit
```

### Target Framework

RLMatrix supports .NET Standard 2.0 and later. The toolkit requires the Roslyn compiler infrastructure for source generation.

**Sources:** [README.md:7-8](), [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj:3-6]()

---

## System Overview: Quick Start Workflow

```mermaid
graph TB
    Dev["Developer"]
    Attr["Partial Class with<br/>RLMatrix Attributes"]
    Toolkit["RLMatrix.Toolkit<br/>IIncrementalGenerator"]
    Gen["Generated Partial Class<br/>IEnvironmentAsync implementation"]
    Agent["Agent Instance<br/>LocalDiscretePPOAgent or<br/>LocalDQNAgent"]
    Train["Training Loop<br/>agent.Step()"]
    
    Dev -->|"1. Write"| Attr
    Attr -->|"2. Build triggers"| Toolkit
    Toolkit -->|"3. Generates"| Gen
    Gen -->|"4. Compile together"| Env["Complete Environment"]
    Env -->|"5. Instantiate"| EnvList["List&lt;IEnvironmentAsync&gt;"]
    EnvList -->|"6. Initialize"| Agent
    Agent -->|"7. Execute"| Train
    
    style Toolkit fill:#f9f9f9
    style Gen fill:#f9f9f9
    style Agent fill:#f9f9f9
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:13-33]()

---

## Creating an Environment with Source Generation

### Step 1: Define a Partial Class with Attributes

The source generator approach uses C# attributes to define environment behavior. Create a partial class and annotate methods with `RLMatrixEnvironmentAttribute`, `RLMatrixObservationAttribute`, `RLMatrixActionDiscreteAttribute`, `RLMatrixRewardAttribute`, `RLMatrixDoneAttribute`, and `RLMatrixResetAttribute`.

```mermaid
graph LR
    subgraph "User Code (Partial Class)"
        Class["[RLMatrixEnvironment]<br/>partial class MyEnv"]
        Obs["[RLMatrixObservation]<br/>GetPosition()"]
        Act["[RLMatrixActionDiscrete(4)]<br/>Move(int direction)"]
        Rew["[RLMatrixReward]<br/>GetReward()"]
        Done["[RLMatrixDone]<br/>IsTerminated()"]
        Reset["[RLMatrixReset]<br/>ResetEnvironment()"]
    end
    
    subgraph "Generated Code"
        IEnv["IEnvironmentAsync&lt;float[]&gt;"]
        Methods["GetCurrentState()<br/>Step(int[] actions)<br/>Reset()<br/>GhostStep()"]
    end
    
    Class --> Obs
    Class --> Act
    Class --> Rew
    Class --> Done
    Class --> Reset
    
    Obs -.->|"Source generator<br/>processes attributes"| Methods
    Act -.-> Methods
    Rew -.-> Methods
    Done -.-> Methods
    Reset -.-> Methods
    
    Methods --> IEnv
```

### Required Method Attributes

| Attribute | Purpose | Method Signature | Cardinality |
|-----------|---------|------------------|-------------|
| `[RLMatrixObservation]` | Defines state observations | `float Method()` or `float[] Method()` | 1+ |
| `[RLMatrixActionDiscrete(size)]` | Defines discrete action | `void Method(int actionId)` | 1+ |
| `[RLMatrixReward]` | Calculates reward | `float Method()` | 1+ |
| `[RLMatrixDone]` | Checks episode termination | `bool Method()` | Exactly 1 |
| `[RLMatrixReset]` | Resets environment | `void Method()` | Exactly 1 |

### Example Structure Reference

The CartPole example in the legacy documentation shows the manual IEnvironment implementation pattern [src/RLMatrix.Server/README.md:39-88](). The source generator automates this by scanning for attributed methods [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:35-82]().

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:43-48](), [src/RLMatrix.Toolkit/EnvironmentInfo.cs:6-41]()

---

## Generated Environment Structure

### What the Source Generator Creates

The `RLMatrixSourceGenerator` class generates a complementary partial class that implements `IEnvironmentAsync<float[]>` [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:107-287]().

```mermaid
graph TB
    subgraph "Generated Partial Class Implementation"
        RLInit["RLInit(poolingRate, maxStepsHard, maxStepsSoft)"]
        GetState["GetCurrentState()"]
        StepMethod["Step(int[] actionsIds)"]
        ResetMethod["Reset()"]
        GhostStep["GhostStep()"]
        
        Helper["RLMatrixPoolingHelper<br/>_poolingHelper"]
        Private["_GetBaseObservations()<br/>_GetAllObservations()<br/>_IsHardDone()<br/>_IsSoftDone()"]
    end
    
    RLInit --> Helper
    GetState --> Helper
    GetState --> Private
    StepMethod --> Helper
    StepMethod --> Private
    ResetMethod --> Helper
    GhostStep --> Helper
    
    Helper -.->|"Manages observation buffer"| Queue["Queue&lt;float[]&gt;"]
    Helper -.->|"Accumulates rewards"| Reward["AccumulatedReward"]
```

### Key Generated Components

| Component | Purpose | Implementation Location |
|-----------|---------|-------------------------|
| `stateSize` / `StateSize` | Computed observation space size | [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:168]() |
| `actionSize` / `DiscreteActionSize` | Action space dimensions | [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:295-296]() |
| `_poolingHelper` | Temporal observation buffering | [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:139]() |
| `_actionMethodsWithCaps` | Action method dispatching | [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:147-176]() |

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:113-287](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:289-312]()

---

## Initializing an Agent

### Agent Selection

RLMatrix provides two primary algorithm families for discrete action spaces:

| Agent Type | Class Name | Use Case |
|------------|------------|----------|
| PPO (On-Policy) | `LocalDiscretePPOAgent` | Continuous learning, policy-based |
| DQN (Off-Policy) | `LocalDQNAgent` | Sample-efficient, value-based |

### Agent Initialization Flow

```mermaid
sequenceDiagram
    participant Code as "Training Code"
    participant Opts as "PPOAgentOptions or<br/>DQNAgentOptions"
    participant Envs as "List&lt;IEnvironmentAsync&gt;"
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent or<br/>LocalDQNAgent (IDiscreteProxy)"
    participant Core as "DiscreteRecurrentPPOAgent or<br/>DQN Core"
    
    Code->>Opts: Configure hyperparameters
    Code->>Envs: Initialize environments<br/>env.RLInit(poolingRate, maxSteps...)
    Code->>Rollout: new LocalDiscreteRolloutAgent(opts, envs)
    Rollout->>Proxy: Create proxy agent
    Proxy->>Core: Initialize core algorithm
    Core->>Core: Build neural networks
    Code->>Rollout: Ready for training
```

### Configuration Options

Both PPO and DQN agents require an options object:

- **PPOAgentOptions**: Configures batch size, learning rates, GAE lambda, clip epsilon, entropy coefficient, etc. See [PPO Configuration](#5.2) for details.
- **DQNAgentOptions**: Configures memory size, epsilon schedule, target network update (TAU), Double DQN, Dueling DQN, etc. See [DQN Configuration](#6.2) for details.

**Sources:** [README.md:93-96](), [src/RLMatrix.Server/README.md:92-100]()

---

## Training Loop Execution

### Basic Training Pattern

The training loop in RLMatrix centers around the `Step()` method, which executes one training iteration across all environments:

```mermaid
graph TB
    Start["Training Loop Start"]
    Step["rolloutAgent.Step()"]
    
    subgraph "Step() Internals"
        GetStates["GetCurrentState() from all envs"]
        Forward["Neural network forward pass"]
        SelectActions["Select actions"]
        EnvStep["Call env.Step(actions)"]
        Collect["Collect transitions"]
        Store["Store in replay buffer"]
        Optimize["Optimize if conditions met"]
    end
    
    Check{"i < maxIterations"}
    End["Training Complete"]
    
    Start --> Check
    Check -->|Yes| Step
    Step --> GetStates
    GetStates --> Forward
    Forward --> SelectActions
    SelectActions --> EnvStep
    EnvStep --> Collect
    Collect --> Store
    Store --> Optimize
    Optimize --> Check
    Check -->|No| End
```

### Multi-Environment Parallelization

The `LocalDiscreteRolloutAgent` and `LocalContinuousRolloutAgent` manage multiple environment instances simultaneously, batching state queries and action selection for efficiency:

```mermaid
graph LR
    subgraph "Rollout Agent"
        Manager["LocalDiscreteRolloutAgent"]
        Episodes["Episode&lt;float[]&gt; trackers<br/>per environment"]
    end
    
    subgraph "N Parallel Environments"
        E1["Env 1<br/>Guid: xxx-1"]
        E2["Env 2<br/>Guid: xxx-2"]
        EN["Env N<br/>Guid: xxx-N"]
    end
    
    subgraph "Proxy Agent"
        Proxy["LocalDiscretePPOAgent<br/>IDiscreteProxy"]
        Memory["memoriesStore<br/>Guid → RNN state"]
    end
    
    Manager --> Episodes
    Manager -->|manages| E1
    Manager -->|manages| E2
    Manager -->|manages| EN
    
    E1 -.->|state| Proxy
    E2 -.->|state| Proxy
    EN -.->|state| Proxy
    
    Proxy --> Memory
    Proxy -.->|batched actions| E1
    Proxy -.->|batched actions| E2
    Proxy -.->|batched actions| EN
    
    Episodes -.->|completed episodes| Buffer["Experience Replay<br/>IMemory&lt;T&gt;"]
```

### Episode Management

Each environment instance tracked by the rollout agent maintains:
- **Episode tracker**: Accumulates transitions until episode completion
- **Pooling helper**: Manages temporal observation windows [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:139]()
- **Unique GUID**: Identifies environment for RNN memory state retrieval
- **Step counters**: Tracks soft (truncation) and hard (termination) limits [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:141-146]()

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:352-376](), [src/RLMatrix.Agents/Common/Transition.cs:11-81]()

---

## Complete Workflow Example

### Package Dependencies

```mermaid
graph TB
    App["Your Training Application"]
    
    subgraph "Required Packages"
        Core["RLMatrix<br/>(Core algorithms)"]
        Toolkit["RLMatrix.Toolkit<br/>(Source generator)"]
        Common["RLMatrix.Common<br/>(Shared types)"]
    end
    
    subgraph "External Dependencies"
        Torch["TorchSharp<br/>(Neural networks)"]
        OneOf["OneOf<br/>(Union types)"]
    end
    
    App --> Core
    App --> Toolkit
    Core --> Common
    Core --> Torch
    Core --> OneOf
    
    Toolkit -.->|"Compile-time only"| App
```

### Runtime Execution Phases

| Phase | Component | Action |
|-------|-----------|--------|
| **1. Compilation** | `RLMatrixSourceGenerator` | Generates partial class implementing `IEnvironmentAsync` |
| **2. Initialization** | `env.RLInit()` | Configures pooling, step limits, observation sources |
| **3. Agent Creation** | `LocalDiscreteRolloutAgent` constructor | Initializes proxy agent, neural networks, replay buffer |
| **4. Training Loop** | `rolloutAgent.Step()` | Executes environment steps, collects transitions, optimizes |
| **5. Episode Completion** | Episode tracker | Uploads complete episodes to replay buffer |
| **6. Optimization** | `PPOOptimize` or `QOptimize` | Updates neural network weights |

**Sources:** [README.md:23-35](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:15-33]()

---

## Next Steps

After completing this quick start:

- **Customize Observations**: Learn about observation pooling and temporal windows in [Observation Pooling](#2.4)
- **Multi-Head Actions**: Implement continuous, discrete, or mixed action spaces in [Action Spaces](#3.3)
- **Algorithm Tuning**: Optimize hyperparameters using [PPO Configuration](#5.2) or [DQN Configuration](#6.2)
- **Scale Training**: Deploy multiple environments with [Multi-Environment Parallelization](#4.3)
- **Monitor Progress**: Set up real-time visualization with [Dashboard and Monitoring](#8)
- **Distributed Setup**: Move to networked training with [Distributed Training](#4.2)
- **Game Engine Integration**: Use RLMatrix with Godot in [Godot Integration](#9)

**Sources:** [README.md:17-19](), [README.md:39-46]()

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj](src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj)
- [src/RLMatrix.Common/RLMatrix.Common.csproj](src/RLMatrix.Common/RLMatrix.Common.csproj)
- [src/RLMatrix.Godot/RLMatrix.Godot.csproj](src/RLMatrix.Godot/RLMatrix.Godot.csproj)
- [src/RLMatrix.Remote/RLMatrix.Remote.csproj](src/RLMatrix.Remote/RLMatrix.Remote.csproj)
- [src/RLMatrix.Server/RLMatrix.Server.csproj](src/RLMatrix.Server/RLMatrix.Server.csproj)
- [src/RLMatrix/RLMatrix.csproj](src/RLMatrix/RLMatrix.csproj)

</details>



This document describes the organization of RLMatrix packages, their responsibilities, dependencies, and how they work together to provide reinforcement learning capabilities. It covers the core libraries, development tools, distributed training infrastructure, and integration packages.

For information about algorithms and training modes, see [Core Concepts](#2), [PPO](#5), [DQN](#6), and [Training Modes](#4). For integration-specific details, see [Godot Integration](#9).

---

## Package Organization Overview

RLMatrix is organized into multiple NuGet packages, each serving a distinct purpose in the framework's architecture. The packages support both local and distributed training scenarios, with optional integrations for game engines and real-time monitoring.

```mermaid
graph TB
    subgraph CorePackages["Core Packages"]
        RLMatrix["RLMatrix<br/>Core RL Algorithms"]
        RLMatrixCommon["RLMatrix.Common<br/>Shared Types & Options"]
    end
    
    subgraph DevTools["Development Tools"]
        RLMatrixToolkit["RLMatrix.Toolkit<br/>Source Generator"]
    end
    
    subgraph DistributedSystem["Distributed Training"]
        RLMatrixServer["RLMatrix.Server<br/>ASP.NET Core Hub"]
        RLMatrixRemote["RLMatrix.Remote<br/>Remote Agent Wrappers"]
        RLMatrixCommonRemote["RLMatrix.Common.Remote<br/>SignalR Client"]
    end
    
    subgraph IntegrationLibs["Integration Packages"]
        RLMatrixGodot["RLMatrix.Godot<br/>Godot Engine Bridge"]
        RLMatrixDashboard["RLMatrix.Dashboard<br/>Blazor Monitoring UI"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        TorchSharp["TorchSharp"]
        SignalR["SignalR"]
        Roslyn["Roslyn"]
        Godot["GodotSharp"]
    end
    
    RLMatrix --> RLMatrixCommon
    RLMatrix --> TorchSharp
    RLMatrix --> SignalR
    
    RLMatrixToolkit --> Roslyn
    
    RLMatrixServer --> RLMatrix
    RLMatrixServer --> RLMatrixRemote
    RLMatrixServer --> SignalR
    
    RLMatrixRemote --> RLMatrixCommonRemote
    RLMatrixCommonRemote --> RLMatrixCommon
    RLMatrixCommonRemote --> SignalR
    
    RLMatrixGodot --> RLMatrix
    RLMatrixGodot --> RLMatrixCommon
    RLMatrixGodot --> Godot
    
    RLMatrixDashboard --> RLMatrixCommon
    RLMatrixDashboard --> SignalR
```

**Sources:** [src/RLMatrix/RLMatrix.csproj](), [src/RLMatrix.Common/RLMatrix.Common.csproj](), [src/RLMatrix.Server/RLMatrix.Server.csproj](), [src/RLMatrix.Remote/RLMatrix.Remote.csproj](), [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj](), [src/RLMatrix.Godot/RLMatrix.Godot.csproj]()

---

## Core Libraries

### RLMatrix

The primary package containing all reinforcement learning algorithm implementations, agent interfaces, and neural network management.

**Package ID:** `RLMatrix`  
**Current Version:** `0.5.2`  
**Target Frameworks:** `net9.0`, `net8.0`, `netstandard2.0`

**Key Components:**

| Component Type | Examples |
|---|---|
| PPO Agents | `LocalDiscretePPOAgent`, `LocalContinuousPPOAgent`, `DiscreteRecurrentPPOAgent` |
| DQN Agents | `LocalDiscreteDQNAgent`, `DiscreteRainbowDQNAgent` |
| Optimization | `PPOOptimize`, `QOptimize` |
| Rollout Managers | `LocalDiscreteRolloutAgent`, `LocalContinuousRolloutAgent` |
| Memory Management | `IMemory<T>`, `TransitionInMemory` |
| Dashboard Client | `SignalRDashboardClient` |
| Network Providers | `IPPONetProvider`, `IDQNNetProvider` |

**Dependencies:**

```mermaid
graph LR
    RLMatrix["RLMatrix Package"]
    
    RLMatrixCommon["RLMatrix.Common<br/>PackageReference 0.5.2"]
    TorchSharpCuda["TorchSharp-cuda-windows<br/>PackageReference 0.102.2"]
    TorchVision["TorchVision<br/>PackageReference 0.102.2"]
    SignalRClient["Microsoft.AspNetCore.SignalR.Client<br/>PackageReference 8.0.6"]
    SystemReactive["System.Reactive<br/>PackageReference 6.0.1"]
    IEnumerableUnpacker["IEnumerableUnpacker<br/>PackageReference 1.0.3"]
    
    RLMatrix --> RLMatrixCommon
    RLMatrix --> TorchSharpCuda
    RLMatrix --> TorchVision
    RLMatrix --> SignalRClient
    RLMatrix --> SystemReactive
    RLMatrix --> IEnumerableUnpacker
```

**Sources:** [src/RLMatrix/RLMatrix.csproj:1-89]()

---

### RLMatrix.Common

Shared types, interfaces, and configuration options used across all RLMatrix packages. This package contains no algorithm implementations, only contracts and data structures.

**Package ID:** `RLMatrix.Common`  
**Current Version:** `0.5.2`  
**Target Frameworks:** `net8.0`, `netstandard2.0`

**Key Components:**

| Component Type | Examples |
|---|---|
| Environment Interfaces | `IEnvironmentAsync`, `IContinuousEnvironmentAsync` |
| Option Types | `PPOAgentOptions`, `DQNAgentOptions`, `GAILOptions` |
| Data Transfer Objects | `TransitionPortable`, `ExperimentData` |
| Discriminated Unions | `OneOf<T1, T2, ...>` types for action spaces |

**Dependencies:**

```mermaid
graph LR
    RLMatrixCommon["RLMatrix.Common"]
    
    NewtonsoftJson["Newtonsoft.Json<br/>PackageReference 13.0.3"]
    OneOf["OneOf<br/>PackageReference 3.0.271"]
    
    RLMatrixCommon --> NewtonsoftJson
    RLMatrixCommon --> OneOf
```

**Sources:** [src/RLMatrix.Common/RLMatrix.Common.csproj:1-44]()

---

## Development Tools

### RLMatrix.Toolkit

Source generator package that implements `IIncrementalGenerator` to automatically generate environment boilerplate code at compile-time. Developers annotate partial classes with attributes, and the generator produces the complementary partial class implementation.

**Package ID:** `RLMatrix.Toolkit`  
**Target Framework:** Analyzer (no runtime dependency)

**Generated Code Entities:**

| Generated Member | Purpose |
|---|---|
| `RLInit()` | Environment initialization method |
| `GetCurrentState()` | Observation aggregation with pooling |
| `Step(actions)` | Action execution and reward collection |
| `Reset()` | Episode reset logic |
| `_GetBaseObservations()` | Internal observation buffer management |

**Attributes Processed:**

- `[RLMatrixEnvironment]` - Marks environment class
- `[RLMatrixObservation]` - Marks observation methods
- `[RLMatrixAction]` - Marks action execution methods
- `[RLMatrixReward]` - Marks reward calculation methods
- `[RLMatrixDone]` - Marks episode termination conditions
- `[RLMatrixReset]` - Marks reset logic methods

For detailed usage, see [Using the Source Generator](#3.1).

**Sources:** Based on high-level architecture diagrams

---

## Distributed Training Infrastructure

### RLMatrix.Server

ASP.NET Core application package providing SignalR hubs for distributed training. The server hosts the actual agent logic and neural networks, while clients run environments remotely.

**Package ID:** `RLMatrix.Server`  
**Current Version:** `0.4.3.8`  
**Target Framework:** `net8.0`

**Key Components:**

| Component | Type | Purpose |
|---|---|---|
| `ExperimentDataHub` | SignalR Hub | Receives environment data from clients |
| Server-side agents | Agent instances | Hosts PPO/DQN agents on server |
| Model hosting | Neural networks | Centralized GPU-based training |

**Dependencies:**

```mermaid
graph LR
    RLMatrixServer["RLMatrix.Server"]
    
    AspNetCoreApp["Microsoft.AspNetCore.App<br/>FrameworkReference"]
    SignalRCore["Microsoft.AspNetCore.SignalR.Client.Core<br/>8.0.6"]
    SignalRCommon["Microsoft.AspNetCore.SignalR.Common<br/>8.0.6"]
    MessagePack["Microsoft.AspNetCore.SignalR.Protocols.MessagePack<br/>8.0.6"]
    RLMatrix["RLMatrix<br/>0.4.3.8"]
    RLMatrixRemote["RLMatrix.Remote<br/>0.4.3.8"]
    
    RLMatrixServer --> AspNetCoreApp
    RLMatrixServer --> SignalRCore
    RLMatrixServer --> SignalRCommon
    RLMatrixServer --> MessagePack
    RLMatrixServer --> RLMatrix
    RLMatrixServer --> RLMatrixRemote
```

**Sources:** [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68]()

---

### RLMatrix.Remote

Client-side remote agent wrappers that manage local environments but communicate with the server for action selection and training.

**Package ID:** `RLMatrix.Remote`  
**Current Version:** `0.4.3.8`  
**Target Frameworks:** `net8.0`, `netstandard2.0`

**Key Components:**

| Component | Purpose |
|---|---|
| `RemoteDiscreteRolloutAgent` | Manages discrete action environments remotely |
| `RemoteContinuousRolloutAgent` | Manages continuous action environments remotely |

**Dependencies:**

```mermaid
graph LR
    RLMatrixRemote["RLMatrix.Remote"]
    
    RLMatrixCommonRemote["RLMatrix.Common.Remote<br/>PackageReference 0.4.3.8"]
    
    RLMatrixRemote --> RLMatrixCommonRemote
```

**Sources:** [src/RLMatrix.Remote/RLMatrix.Remote.csproj:1-46]()

---

### RLMatrix.Common.Remote

Shared SignalR client infrastructure used by both remote agents and the dashboard system for real-time communication.

**Package ID:** `RLMatrix.Common.Remote`  
**Current Version:** `0.4.3.8`  
**Target Frameworks:** `net8.0`, `netstandard2.0`

**Key Components:**

| Component | Purpose |
|---|---|
| SignalR client configuration | Connection management to server hubs |
| MessagePack protocol | Binary serialization for efficient data transfer |
| Connection abstractions | Reusable SignalR connection patterns |

**Dependencies:**

```mermaid
graph LR
    RLMatrixCommonRemote["RLMatrix.Common.Remote"]
    
    SignalRClient["Microsoft.AspNetCore.SignalR.Client<br/>8.0.6"]
    MessagePack["Microsoft.AspNetCore.SignalR.Protocols.MessagePack<br/>8.0.6"]
    RLMatrixCommon["RLMatrix.Common<br/>0.4.3.8"]
    
    RLMatrixCommonRemote --> SignalRClient
    RLMatrixCommonRemote --> MessagePack
    RLMatrixCommonRemote --> RLMatrixCommon
```

**Sources:** [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:1-57]()

---

## Integration Packages

### RLMatrix.Godot

Integration library bridging RLMatrix with Godot Engine. Provides base classes that integrate with Godot's node system and scene tree.

**Package ID:** `RLMatrix.Godot`  
**Current Version:** `0.2.421.3`  
**Target Framework:** `net8.0`

**Key Components:**

| Component | Type | Purpose |
|---|---|---|
| `GodotEnvironmentDiscrete` | Abstract class | Base for discrete action Godot environments |
| `TrainingManagerBaseDiscrete` | Node class | Manages training loop in Godot scene |
| Godot node integration | Node extensions | Seamless integration with Godot scene tree |

**Dependencies:**

```mermaid
graph LR
    RLMatrixGodot["RLMatrix.Godot"]
    
    GodotSharp["GodotSharp<br/>4.2.1"]
    GodotSourceGenerators["Godot.SourceGenerators<br/>4.2.1"]
    GodotSharpEditor["GodotSharpEditor<br/>4.2.1"]
    OneOf["OneOf<br/>3.0.271"]
    RLMatrix["RLMatrix<br/>0.2.1"]
    RLMatrixCommon["RLMatrix.Common<br/>ProjectReference"]
    
    RLMatrixGodot --> GodotSharp
    RLMatrixGodot --> GodotSourceGenerators
    RLMatrixGodot --> GodotSharpEditor
    RLMatrixGodot --> OneOf
    RLMatrixGodot --> RLMatrix
    RLMatrixGodot --> RLMatrixCommon
```

For detailed integration patterns, see [Godot Integration](#9).

**Sources:** [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-54]()

---

### RLMatrix.Dashboard

Blazor Server application providing real-time visualization of training metrics, experiment monitoring, and remote control capabilities.

**Package ID:** `RLMatrix.Dashboard`  
**Target Framework:** `net8.0`

**Key Components:**

| Component | Type | Purpose |
|---|---|---|
| `SingleExperimentComponent` | Blazor component | Real-time metric visualization with Plotly.js |
| `IDashboardService` | Service interface | Metric aggregation and streaming |
| `IExportService` | Service interface | CSV export functionality |
| SignalR Hub connection | Real-time connection | Receives `ExperimentData` batches |

For setup instructions, see [Dashboard and Monitoring](#8).

**Sources:** Based on high-level architecture diagrams

---

## External Dependencies

RLMatrix relies on several key external packages that provide core functionality:

| Package | Version | Purpose | Used By |
|---|---|---|---|
| **TorchSharp** | 0.102.2 | Neural network backend, GPU computation | RLMatrix |
| **TorchVision** | 0.102.2 | Computer vision utilities | RLMatrix |
| **SignalR** | 8.0.6 | Real-time bidirectional communication | RLMatrix, RLMatrix.Server, RLMatrix.Common.Remote, RLMatrix.Dashboard |
| **MessagePack** | 8.0.6 | Efficient binary serialization | RLMatrix.Server, RLMatrix.Common.Remote |
| **System.Reactive** | 6.0.1 | Reactive programming (Rx.NET) | RLMatrix |
| **Roslyn** | (Analyzer) | Compile-time code generation | RLMatrix.Toolkit |
| **GodotSharp** | 4.2.1 | Godot Engine C# bindings | RLMatrix.Godot |
| **OneOf** | 3.0.271 | Discriminated union types | RLMatrix.Common, RLMatrix.Godot |
| **Newtonsoft.Json** | 13.0.3 | JSON serialization | RLMatrix.Common |

**Sources:** [src/RLMatrix/RLMatrix.csproj:58-67](), [src/RLMatrix.Common/RLMatrix.Common.csproj:40-43](), [src/RLMatrix.Server/RLMatrix.Server.csproj:35-41](), [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:37-41](), [src/RLMatrix.Godot/RLMatrix.Godot.csproj:40-46]()

---

## Package Dependency Flow

The following diagram shows the complete dependency graph between RLMatrix packages:

```mermaid
graph TB
    subgraph UserCode["User Application Code"]
        LocalApp["Local Training App"]
        RemoteClient["Remote Client App"]
        GodotProject["Godot Game Project"]
        Dashboard["Dashboard App"]
    end
    
    subgraph PackageLayer1["Package Layer 1: Core"]
        RLMatrixCommon["RLMatrix.Common<br/>Shared types, interfaces"]
    end
    
    subgraph PackageLayer2["Package Layer 2: Communication"]
        RLMatrixCommonRemote["RLMatrix.Common.Remote<br/>SignalR client abstractions"]
    end
    
    subgraph PackageLayer3["Package Layer 3: Core Algorithms"]
        RLMatrix["RLMatrix<br/>PPO, DQN, GAIL, agents"]
    end
    
    subgraph PackageLayer4["Package Layer 4: Remote & Integration"]
        RLMatrixRemote["RLMatrix.Remote<br/>Remote agent wrappers"]
        RLMatrixGodot["RLMatrix.Godot<br/>Godot integration"]
    end
    
    subgraph PackageLayer5["Package Layer 5: Server"]
        RLMatrixServer["RLMatrix.Server<br/>ASP.NET Core hub"]
    end
    
    subgraph DevTools["Development Tools"]
        RLMatrixToolkit["RLMatrix.Toolkit<br/>Source generator"]
    end
    
    LocalApp --> RLMatrix
    LocalApp -.-> RLMatrixToolkit
    
    RemoteClient --> RLMatrixRemote
    RemoteClient -.-> RLMatrixToolkit
    
    GodotProject --> RLMatrixGodot
    GodotProject -.-> RLMatrixToolkit
    
    Dashboard --> RLMatrixCommonRemote
    
    RLMatrixCommonRemote --> RLMatrixCommon
    
    RLMatrix --> RLMatrixCommon
    
    RLMatrixRemote --> RLMatrixCommonRemote
    
    RLMatrixGodot --> RLMatrix
    RLMatrixGodot --> RLMatrixCommon
    
    RLMatrixServer --> RLMatrix
    RLMatrixServer --> RLMatrixRemote
```

**Sources:** All `.csproj` files

---

## Target Framework Support

Different packages target different frameworks based on their requirements:

| Package | net9.0 | net8.0 | netstandard2.0 | Notes |
|---|---|---|---|---|
| **RLMatrix** | ✓ | ✓ | ✓ | Conditional compilation for framework-specific features |
| **RLMatrix.Common** | ✗ | ✓ | ✓ | Maximizes compatibility |
| **RLMatrix.Server** | ✗ | ✓ | ✗ | Requires ASP.NET Core 8.0 |
| **RLMatrix.Remote** | ✗ | ✓ | ✓ | Client compatibility |
| **RLMatrix.Common.Remote** | ✗ | ✓ | ✓ | Client compatibility |
| **RLMatrix.Godot** | ✗ | ✓ | ✗ | Matches Godot 4.2.1 requirement |
| **RLMatrix.Toolkit** | N/A | N/A | N/A | Analyzer (no runtime) |

**Conditional Compilation Symbols:**

```csharp
// From RLMatrix.csproj
#if NET9_0
    // .NET 9.0 specific code
#elif NET8_0
    // .NET 8.0 specific code
#elif NETSTANDARD2_0
    // .NET Standard 2.0 fallback
#endif
```

**Sources:** [src/RLMatrix/RLMatrix.csproj:4-22](), [src/RLMatrix.Common/RLMatrix.Common.csproj:3-32](), [src/RLMatrix.Server/RLMatrix.Server.csproj:4](), [src/RLMatrix.Remote/RLMatrix.Remote.csproj:3-27](), [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:3-27](), [src/RLMatrix.Godot/RLMatrix.Godot.csproj:4]()

---

## Installation and Usage Patterns

### Local Training Setup

For single-machine training with direct environment interaction:

```
Install-Package RLMatrix
Install-Package RLMatrix.Toolkit  # Optional, for source generation
```

**Code entities used:** `LocalDiscreteRolloutAgent`, `LocalContinuousRolloutAgent`, `LocalDiscretePPOAgent`, `IEnvironmentAsync`

---

### Distributed Training Setup

For client-server architecture with remote environments:

**Server application:**
```
Install-Package RLMatrix.Server
```

**Client application:**
```
Install-Package RLMatrix.Remote
Install-Package RLMatrix.Toolkit  # Optional
```

**Code entities used:** `RemoteDiscreteRolloutAgent`, `RemoteContinuousRolloutAgent`, `ExperimentDataHub`

---

### Godot Integration Setup

For Godot Engine projects:

```
Install-Package RLMatrix.Godot
Install-Package RLMatrix.Toolkit  # Optional
```

**Code entities used:** `GodotEnvironmentDiscrete`, `TrainingManagerBaseDiscrete`, Godot `Node` classes

---

### Dashboard Monitoring Setup

For real-time training visualization:

**Training application:**
```csharp
// RLMatrix package already includes SignalRDashboardClient
var dashboardClient = new SignalRDashboardClient("http://localhost:5000");
```

**Dashboard server:**
```
Install-Package RLMatrix.Dashboard
```

**Code entities used:** `SignalRDashboardClient`, `ExperimentData`, `IDashboardService`

**Sources:** Based on package dependencies and high-level architecture diagrams

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



This page introduces the fundamental reinforcement learning concepts as implemented in RLMatrix. It covers the basic building blocks that all training workflows use: agents, environments, states, actions, rewards, episodes, and transitions. For specific details about agents and policy networks, see [Agents and Policies](#2.1). For environment implementation, see [Environments and Interfaces](#2.2). For memory management and experience replay, see [Transitions and Experience Replay](#2.3).

## The Reinforcement Learning Loop

RLMatrix implements the standard reinforcement learning cycle where an agent interacts with an environment to maximize cumulative reward. The framework structures this interaction through a type-safe, asynchronous API that supports both single-environment and multi-environment parallel training.

### Basic Interaction Cycle

```mermaid
sequenceDiagram
    participant Rollout as "LocalDiscreteRolloutAgent<br/>or LocalContinuousRolloutAgent"
    participant Env as "IEnvironmentAsync<TState><br/>or IContinuousEnvironmentAsync<TState>"
    participant Agent as "IDiscreteProxy<TState><br/>or IContinuousProxy<TState>"
    participant Memory as "IMemory<TState>"
    participant Optimizer as "IOptimize<TState><br/>(PPOOptimize or QOptimize)"

    Rollout->>Env: GetCurrentState()
    Env-->>Rollout: TState (observation)
    
    Rollout->>Agent: SelectActionsBatchAsync(states, isTraining)
    Agent-->>Rollout: Dictionary<Guid, actions>
    
    Rollout->>Env: Step(actions)
    Env-->>Rollout: (float reward, bool isDone)
    
    Rollout->>Rollout: Episode.AddTransition(state, isDone, actions, reward)
    
    alt Episode Complete
        Rollout->>Agent: UploadTransitionsAsync(transitions)
        Agent->>Memory: Store(TransitionInMemory<TState>)
        Rollout->>Agent: ResetStates(completedEpisodes)
    end
    
    alt Batch Size Reached
        Rollout->>Agent: OptimizeModelAsync()
        Agent->>Memory: SampleEntireMemory()
        Memory-->>Agent: IList<TransitionInMemory<TState>>
        Agent->>Optimizer: Optimize(replayBuffer)
    end
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

The rollout agent orchestrates this cycle across multiple parallel environments. Each environment is identified by a unique `Guid`, enabling the agent to maintain separate episode state for each parallel instance.

### Implementation in Code

The `Step` method in rollout agents implements this cycle:

| Phase | Method/Class | Description |
|-------|--------------|-------------|
| State Collection | `GetCurrentState()` | Retrieves observations from all environments |
| Action Selection | `SelectActionsBatchAsync()` | Agent decides actions based on current policy |
| Environment Update | `Step(actions)` | Executes actions, returns rewards and done flags |
| Transition Recording | `Episode.AddTransition()` | Records state-action-reward tuples |
| Memory Upload | `UploadTransitionsAsync()` | Sends completed episodes to replay buffer |
| Model Optimization | `OptimizeModelAsync()` | Updates neural network parameters |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

## States and Observations

States (also called observations) represent the agent's view of the environment at a specific timestep. In RLMatrix, states are generic type parameters `TState`, providing flexibility in representation while maintaining type safety.

### State Types

RLMatrix supports two primary state representations:

| State Type | Code Type | Use Case | Example |
|-----------|-----------|----------|---------|
| 1D Vector | `float[]` | Simple observations, feature vectors | CartPole position/velocity [4 floats] |
| 2D Grid | `float[,]` | Image observations, spatial data | Grayscale game screen [84x84 grid] |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:237-255]()

The framework enforces consistency through the `stateSize` property in environment interfaces. For 1D states, this is a single integer; for 2D states, it's a tuple `(rows, columns)`.

### State Batching

```mermaid
graph LR
    subgraph "Environment Layer"
        Env1["Environment 1<br/>Guid: xxx-1"]
        Env2["Environment 2<br/>Guid: xxx-2"]
        EnvN["Environment N<br/>Guid: xxx-N"]
    end
    
    subgraph "State Collection"
        GetState["GetStateAsync()<br/>returns (Guid, TState)"]
    end
    
    subgraph "Batch Processing"
        StateBatch["List<(Guid, TState)><br/>payload"]
        Agent["SelectActionsBatchAsync()"]
    end
    
    Env1 --> GetState
    Env2 --> GetState
    EnvN --> GetState
    GetState --> StateBatch
    StateBatch --> Agent
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:41-50]()

The rollout agent collects states from all environments simultaneously, creating a batch of `(Guid environmentId, TState state)` tuples. This batch is passed to the agent for efficient parallel inference using TorchSharp's batched tensor operations.

## Actions

Actions are decisions the agent makes to influence the environment. RLMatrix supports discrete actions (selecting from a finite set of options) and continuous actions (selecting real-valued parameters), as well as mixed multi-head action spaces.

### Action Space Types

```mermaid
graph TB
    subgraph "Discrete Actions"
        DiscreteSpace["int[] discreteActions"]
        DiscreteExample["Example: [2, 1, 0]<br/>Head 0: Action 2<br/>Head 1: Action 1<br/>Head 2: Action 0"]
    end
    
    subgraph "Continuous Actions"
        ContinuousSpace["float[] continuousActions"]
        ContinuousBounds["(float min, float max)[]<br/>continuousActionBounds"]
        ContinuousExample["Example: [0.5, -0.3]<br/>Action 0: 0.5<br/>Action 1: -0.3"]
    end
    
    subgraph "Mixed Actions"
        MixedSpace["(int[] discrete,<br/>float[] continuous)"]
        MixedExample["Discrete: [1, 2]<br/>Continuous: [0.8]"]
    end
    
    DiscreteSpace --> DiscreteExample
    ContinuousSpace --> ContinuousBounds
    ContinuousBounds --> ContinuousExample
    MixedSpace --> MixedExample
```

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:22-24](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:23]()

### Discrete Actions

Discrete actions are represented as `int[]` arrays, where each element selects from a finite action space for that head. Multi-head discrete action spaces enable agents to make multiple independent categorical decisions simultaneously.

**Example:** A game agent with 3 action heads:
- Head 0 (movement): 4 options [up, down, left, right] → action value 0-3
- Head 1 (attack): 2 options [shoot, don't shoot] → action value 0-1  
- Head 2 (ability): 3 options [jump, crouch, none] → action value 0-2

Action array: `[2, 1, 0]` means "move left, shoot, jump"

**Sources:** [README.md:27]()

### Continuous Actions

Continuous actions are represented as `float[]` arrays, where each element is a real number typically bounded within a range. The bounds are specified via `continuousActionBounds` tuples.

**Example:** A robot arm controller:
- Action 0: shoulder joint angle [-1.0, 1.0]
- Action 1: elbow joint angle [-1.0, 1.0]
- Action 2: gripper force [0.0, 1.0]

Action array: `[0.5f, -0.3f, 0.8f]`

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:23](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:30]()

### Action Selection Flow

```mermaid
graph LR
    subgraph "Agent Layer"
        Proxy["IDiscreteProxy<TState><br/>or IContinuousProxy<TState>"]
        Policy["PPOAgent or DQNAgent"]
        Network["Actor Network<br/>(TorchSharp)"]
    end
    
    Input["List<(Guid, TState)><br/>state batch"]
    Output["Dictionary<Guid, actions>"]
    
    Input --> Proxy
    Proxy --> Policy
    Policy --> Network
    Network -.->|forward pass| Policy
    Policy --> Proxy
    Proxy --> Output
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:61](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:51]()

## Rewards

Rewards are scalar feedback signals (`float` values) that the environment provides after each action. The agent's objective is to maximize the cumulative sum of rewards over an episode.

### Reward Properties

| Property | Description |
|----------|-------------|
| Immediate | Returned directly from `Step()` method |
| Scalar | Single `float` value per timestep |
| Signed | Can be positive (reward) or negative (penalty) |
| Cumulative | Summed over episode to compute return |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:94](), [src/RLMatrix/Agents/Common/Transition.cs:25]()

### Reward Usage in Training

Rewards are used in two contexts:

1. **Immediate episode tracking:** The `Episode<TState>` class accumulates rewards via `cumulativeReward` to track episode performance.

2. **Discounted returns for optimization:** The optimizer (e.g., `PPOOptimize`) computes discounted rewards using the gamma parameter:
   ```
   discountedReward = currentReward + gamma * discountedReward
   ```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:104](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:88]()

## Transitions

A transition captures a single step of experience: the state, the action taken, the reward received, and the next state. Transitions are the atomic units of experience that agents learn from.

### Transition Data Structures

RLMatrix uses two representations of transitions:

```mermaid
classDiagram
    class TransitionPortable~TState~ {
        +Guid guid
        +TState state
        +int[] discreteActions
        +float[] continuousActions
        +float reward
        +Guid? nextTransitionGuid
    }
    
    class TransitionInMemory~TState~ {
        +TState state
        +int[] discreteActions
        +float[] continuousActions
        +float reward
        +TState? nextState
        +TransitionInMemory? nextTransition
        +TransitionInMemory? previousTransition
    }
    
    class Episode~TState~ {
        +List~TransitionPortable~ CompletedEpisodes
        +double cumulativeReward
        +AddTransition(state, isDone, actions, reward)
    }
    
    Episode --> TransitionPortable : "creates"
    TransitionPortable --> TransitionInMemory : "ToTransitionInMemory()"
```

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:17-81]()

### TransitionPortable

`TransitionPortable<TState>` is designed for serialization and network transmission. It uses `Guid` references to link transitions in an episode chain.

**Fields:**
- `state`: Current observation
- `discreteActions`: Discrete action array
- `continuousActions`: Continuous action array  
- `reward`: Immediate reward
- `guid`: Unique identifier for this transition
- `nextTransitionGuid`: Links to next transition in episode

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:17-40]()

### TransitionInMemory

`TransitionInMemory<TState>` is optimized for in-memory processing with direct object references forming a doubly-linked list. This structure enables efficient episode-based algorithms like PPO that need to traverse transitions.

**Fields:**
- `state`: Current observation
- `nextState`: Next observation (derived from next transition's state)
- `discreteActions`, `continuousActions`, `reward`: Action and reward data
- `nextTransition`: Direct reference to next transition
- `previousTransition`: Direct reference to previous transition

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:17-81]()

### Conversion Process

```mermaid
graph LR
    subgraph "Episode Collection"
        Env["Environment"]
        Episode["Episode<TState>"]
        Portable["List<TransitionPortable<TState>>"]
    end
    
    subgraph "Memory Storage"
        Convert["ToTransitionInMemory()"]
        InMem["List<TransitionInMemory<TState>>"]
        Buffer["IMemory<TState><br/>Replay Buffer"]
    end
    
    subgraph "Training"
        Sample["SampleEntireMemory()"]
        Optimize["Optimize()<br/>(PPOOptimize/QOptimize)"]
    end
    
    Env --> Episode
    Episode --> Portable
    Portable --> Convert
    Convert --> InMem
    InMem --> Buffer
    Buffer --> Sample
    Sample --> Optimize
```

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:84-144](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:100-115]()

The `ToTransitionInMemory()` extension method reconstructs the linked list structure:
1. Creates `TransitionInMemory` objects for each portable transition
2. Links transitions using their `nextTransitionGuid` references
3. Sets `nextState` from the following transition's state
4. Establishes bidirectional `previousTransition` links

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:94-143]()

## Episodes

An episode is a complete sequence of interactions from an initial state to a terminal state (when `isDone` flag becomes true). Episodes are the natural unit of experience in episodic reinforcement learning tasks.

### Episode Management

```mermaid
graph TB
    subgraph "Per-Environment Episode Tracking"
        RolloutAgent["LocalDiscreteRolloutAgent<br/>or LocalContinuousRolloutAgent"]
        EnvDict["Dictionary<Guid, IEnvironmentAsync>"]
        EpisodeDict["Dictionary<Guid, Episode<TState>>"]
    end
    
    subgraph "Episode Lifecycle"
        AddTrans["AddTransition(state, isDone, actions, reward)"]
        CheckDone{isDone?}
        Complete["CompletedEpisodes<br/>List<TransitionPortable>"]
        Clear["Clear episode<br/>Reset state"]
    end
    
    RolloutAgent --> EnvDict
    RolloutAgent --> EpisodeDict
    EpisodeDict --> AddTrans
    AddTrans --> CheckDone
    CheckDone -->|true| Complete
    Complete --> Clear
    CheckDone -->|false| AddTrans
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:17-18](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:86-107]()

### Episode Class Responsibilities

The `Episode<TState>` class manages a single episode's trajectory:

| Responsibility | Implementation |
|----------------|----------------|
| Accumulate rewards | `cumulativeReward += reward` |
| Build transition chain | Link `TransitionPortable` objects via `nextTransitionGuid` |
| Store complete episodes | `CompletedEpisodes` list |
| Signal completion | Set by caller when `isDone` flag is true |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:97](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:100-105]()

### Episode Completion Flow

When an environment signals episode termination (`isDone = true`):

1. The rollout agent retrieves completed transitions from `Episode.CompletedEpisodes`
2. Transitions are added to a batch for upload to the agent's replay buffer
3. The episode's cumulative reward is recorded for metrics
4. `CompletedEpisodes` list is cleared
5. The episode tracker is marked as complete and added to `completedEpisodes` list
6. Agent's `ResetStates()` is called to clear any recurrent state for that environment

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:98-107](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:126]()

### Multi-Episode Batching

For algorithms like PPO, training begins when a batch of episodes is collected:

```mermaid
graph LR
    subgraph "Collection Phase"
        Env1["Environment 1<br/>Episode complete"]
        Env2["Environment 2<br/>Episode complete"]
        EnvN["Environment N<br/>Episode complete"]
    end
    
    subgraph "Batching"
        Upload["UploadTransitionsAsync()"]
        Buffer["IMemory<TState>"]
        CheckBatch{"NumEpisodes >= BatchSize?"}
    end
    
    subgraph "Training"
        Sample["SampleEntireMemory()"]
        Optimize["Optimize()"]
        Clear["ClearMemory()"]
    end
    
    Env1 --> Upload
    Env2 --> Upload
    EnvN --> Upload
    Upload --> Buffer
    Buffer --> CheckBatch
    CheckBatch -->|Yes| Sample
    Sample --> Optimize
    Optimize --> Clear
    CheckBatch -->|No| Buffer
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-433](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:605]()

The PPO optimizer checks `replayBuffer.NumEpisodes < myOptions.BatchSize` before training. Once the batch size threshold is reached, all episodes are sampled, used for optimization, and then cleared from memory.

## Type Safety and Generics

RLMatrix leverages C#'s generic type system to provide compile-time safety while maintaining flexibility in state representations.

### Generic Type Parameter TState

All core interfaces and classes are parameterized by `TState`:

| Component | Generic Signature | Purpose |
|-----------|-------------------|---------|
| Environment | `IEnvironmentAsync<TState>` | Environment produces states of type `TState` |
| Rollout Agent | `LocalDiscreteRolloutAgent<TState>` | Orchestrates environments with `TState` observations |
| Agent | `IDiscreteProxy<TState>` | Processes states of type `TState` |
| Transition | `TransitionInMemory<TState>` | Stores states of type `TState` |
| Memory | `IMemory<TState>` | Replay buffer for transitions with `TState` |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15](), [src/RLMatrix/Agents/Common/Transition.cs:17]()

### Supported State Types

While `TState` is generic, the framework primarily supports:

- `float[]` - 1D vector observations
- `float[,]` - 2D grid/image observations

These types are efficiently converted to TorchSharp tensors via utility methods:

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:53]()

### Benefits of Generic Design

1. **Type Safety:** Compiler enforces matching types between environment, agent, and transitions
2. **Flexibility:** Easy to extend with custom state types if needed
3. **Clarity:** Method signatures explicitly show what types are expected
4. **Reusability:** Same agent code works with `float[]` or `float[,]` states

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:237-255]()

## Summary

The core concepts in RLMatrix form a coherent system:

```mermaid
graph TB
    State["State (TState)<br/>Observation from environment"]
    Action["Action<br/>int[] discrete or float[] continuous"]
    Reward["Reward (float)<br/>Scalar feedback signal"]
    
    Transition["Transition<br/>TransitionInMemory<TState>"]
    Episode["Episode<TState><br/>Sequence of transitions"]
    Memory["IMemory<TState><br/>Experience replay buffer"]
    
    Agent["Agent<br/>IDiscreteProxy or IContinuousProxy"]
    Env["Environment<br/>IEnvironmentAsync"]
    
    Env -->|GetCurrentState| State
    State --> Agent
    Agent -->|SelectActions| Action
    Action --> Env
    Env -->|Step| Reward
    
    State --> Transition
    Action --> Transition
    Reward --> Transition
    Transition --> Episode
    Episode --> Memory
    Memory --> Agent
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/Transition.cs:17-81](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

These primitives combine to implement the reinforcement learning training loop. The rollout agent coordinates environment interactions, the episode tracker builds experience sequences, transitions capture individual steps, and the memory buffer stores experiences for the agent to learn from. The generic type system ensures type safety across all components while maintaining flexibility in state representation.

---

# Page: Agents and Policies

# Agents and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



This page describes the agent abstraction in RLMatrix, the role of policy networks in action selection, and how agents behave differently during training versus inference. For information about how agents interact with environments, see [Environments and Interfaces](#2.2). For details on specific algorithms, see [PPO](#5) and [DQN](#6).

## Agent Architecture Layers

RLMatrix organizes agents into three distinct layers, each with specific responsibilities:

```mermaid
graph TB
    subgraph "Layer 1: Rollout Agents"
        RolloutDiscrete["LocalDiscreteRolloutAgent&lt;T&gt;"]
        RolloutContinuous["LocalContinuousRolloutAgent&lt;T&gt;"]
    end
    
    subgraph "Layer 2: Proxy Agents"
        ProxyDiscrete["LocalDiscretePPOAgent&lt;T&gt;<br/>implements IDiscreteProxy&lt;T&gt;"]
        ProxyQ["LocalDiscreteQAgent&lt;T&gt;<br/>implements IDiscreteProxy&lt;T&gt;"]
        ProxyContinuous["LocalContinuousPPOAgent&lt;T&gt;<br/>implements IContinuousProxy&lt;T&gt;"]
    end
    
    subgraph "Layer 3: Core Agents"
        PPODiscrete["DiscretePPOAgent&lt;T&gt;<br/>DiscreteRecurrentPPOAgent&lt;T&gt;"]
        PPOContinuous["ContinuousPPOAgent&lt;T&gt;<br/>ContinuousRecurrentPPOAgent&lt;T&gt;"]
        DQNAgent["ComposableQDiscreteAgent&lt;T&gt;"]
    end
    
    RolloutDiscrete -->|"manages multiple<br/>environments"| ProxyDiscrete
    RolloutDiscrete -->|"manages multiple<br/>environments"| ProxyQ
    RolloutContinuous -->|"manages multiple<br/>environments"| ProxyContinuous
    
    ProxyDiscrete -->|"delegates to"| PPODiscrete
    ProxyQ -->|"delegates to"| DQNAgent
    ProxyContinuous -->|"delegates to"| PPOContinuous
    
    PPODiscrete -->|"owns"| ActorCritic["PPOActorNet<br/>PPOCriticNet"]
    PPOContinuous -->|"owns"| ActorCritic
    DQNAgent -->|"owns"| QNets["PolicyNet<br/>TargetNet"]
```

**Layer 1: Rollout Agents** manage multiple parallel environments and orchestrate the training loop. They collect states from all environments, batch them for the proxy agent, distribute actions back to environments, and accumulate transitions into episodes.

**Layer 2: Proxy Agents** handle per-environment state (such as RNN memory) and provide batched action selection. They implement `IDiscreteProxy<T>` or `IContinuousProxy<T>` interfaces and serve as an intermediary between rollout agents and core agents.

**Layer 3: Core Agents** contain the actual policy and value networks, perform neural network inference for action selection, and execute optimization steps using experience replay.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:1-299](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:1-283](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565]()

---

## Policy Networks

A **policy** in RLMatrix is implemented as a neural network that maps states to actions. The architecture differs between algorithms:

### PPO: Actor-Critic Architecture

```mermaid
graph LR
    State["State Tensor<br/>(batch_size x state_size)"]
    
    subgraph ActorNet["PPOActorNet"]
        ActorBase["Base Network<br/>(shared layers)"]
        ActorHeads["Action Heads<br/>(per action dimension)"]
    end
    
    subgraph CriticNet["PPOCriticNet"]
        CriticBase["Base Network<br/>(shared layers)"]
        ValueHead["Value Head<br/>(scalar output)"]
    end
    
    State --> ActorBase
    State --> CriticBase
    
    ActorBase --> ActorHeads
    ActorHeads --> ActionDist["Action Distribution<br/>(logits or mean/std)"]
    
    CriticBase --> ValueHead
    ValueHead --> ValueEst["Value Estimate<br/>V(s)"]
    
    ActionDist --> Sample["Sample Action"]
    ActionDist --> LogProb["Compute log_prob"]
```

The **Actor Network** (`PPOActorNet`) outputs action distributions:
- For discrete actions: logits for categorical distributions
- For continuous actions: mean and log standard deviation for Gaussian distributions

The **Critic Network** (`PPOCriticNet`) outputs a scalar value estimate `V(s)` representing the expected return from state `s`.

Both networks are trained jointly during optimization in `PPOOptimize<T>`:
- Actor loss uses policy gradients with advantage estimation
- Critic loss minimizes the difference between predicted and actual returns

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14-42](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:8-65]()

### DQN: Q-Value Networks

```mermaid
graph LR
    State["State Tensor<br/>(batch_size x state_size)"]
    
    subgraph PolicyNet["Policy Network"]
        PolicyBase["Base Network<br/>(shared layers)"]
        PolicyHeads["Q-Value Heads<br/>(per action dimension)"]
    end
    
    subgraph TargetNet["Target Network<br/>(slowly updated copy)"]
        TargetBase["Base Network"]
        TargetHeads["Q-Value Heads"]
    end
    
    State --> PolicyBase
    PolicyBase --> PolicyHeads
    PolicyHeads --> QValues["Q-Values<br/>Q(s, a) for all actions"]
    
    QValues --> Argmax["Select action<br/>argmax(Q)"]
    
    State -.->|"used during<br/>optimization"| TargetBase
    TargetBase -.-> TargetHeads
    TargetHeads -.-> TargetQ["Target Q-Values<br/>(for computing loss)"]
```

The **Policy Network** outputs Q-values `Q(s, a)` for each possible action in each action dimension. Action selection uses `argmax(Q)` to choose the action with highest estimated value.

The **Target Network** is a slowly-updated copy of the policy network (controlled by `TAU` parameter). It provides stable targets during optimization, preventing the "moving target" problem in Q-learning.

Target network updates occur via soft update every `SoftUpdateInterval` steps in `QOptimize<T>.SoftUpdateTargetNetwork()`.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:12-167](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:14-98]()

---

## Action Selection Strategies

Action selection behavior differs dramatically between training and inference modes:

| Mode | PPO Strategy | DQN Strategy | Purpose |
|------|-------------|--------------|---------|
| **Training** (`isTraining=true`) | Sample from policy distribution with entropy bonus | Epsilon-greedy or Boltzmann exploration | Explore environment to gather diverse experiences |
| **Inference** (`isTraining=false`) | Select mode or mean of distribution | Always select `argmax(Q)` | Exploit learned policy for maximum reward |

### PPO Action Selection

```mermaid
graph TB
    Input["SelectActionsBatchAsync<br/>(states, isTraining)"]
    
    Forward["Forward pass through<br/>PPOActorNet"]
    
    Training{isTraining?}
    
    Sample["Sample from distribution<br/>action ~ π(a|s)"]
    Entropy["Add entropy bonus<br/>to encourage exploration"]
    
    Deterministic["Select mode/mean<br/>deterministically"]
    
    LogProb["Compute log_prob<br/>for transitions"]
    
    Output["Return actions"]
    
    Input --> Forward
    Forward --> Training
    Training -->|"true"| Sample
    Sample --> Entropy
    Entropy --> LogProb
    Training -->|"false"| Deterministic
    Deterministic --> Output
    LogProb --> Output
```

During training, PPO samples actions from the learned distribution `π(a|s)`, which naturally explores due to the stochastic policy. The entropy coefficient in `PPOAgentOptions.EntropyCoefficient` encourages wider exploration by penalizing overly deterministic policies.

During inference, the policy can either take the mode (for discrete actions) or mean (for continuous actions) for deterministic behavior.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:243-269](), [src/RLMatrix.Common/PPOAgentOptions.cs:84-89]()

### DQN Action Selection

The `DiscreteQAgentFactory<T>` provides multiple action selection strategies through composition:

#### Epsilon-Greedy Exploration

```csharp
// From DiscreteQAgentFactory.cs
double epsThreshold = agent.Options.EPS_END + (agent.Options.EPS_START - agent.Options.EPS_END) *
    Math.Exp(-1.0 * agent.episodeCount / agent.Options.EPS_DECAY);

if (agent.Random.NextDouble() > epsThreshold || !isTraining)
{
    actions[i] = ActionsFromState(states[i], agent.policyNet, agent.ActionSizes, agent.Device);
}
else
{
    actions[i] = RandomActions(agent.ActionSizes, agent.Random);
}
```

Epsilon decays exponentially from `EPS_START` (default 1.0) to `EPS_END` (default 0.005) over `EPS_DECAY` episodes. During inference, epsilon is ignored and actions are always greedy.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:155-174](), [src/RLMatrix.Common/DQNAgentOptions.cs:42-62]()

#### Noisy Networks

When `NoisyLayers=true`, the network itself adds learned noise for exploration:

```csharp
// From DiscreteQAgentFactory.cs
if (isTraining)
{
    agent.policyNet.train();
    agent.ResetNoisyLayers();  // Resamples noise
}
else
{
    agent.policyNet.eval();  // Disables noise
}
result[i] = ActionsFromState(states[i], agent.policyNet, agent.ActionSizes, agent.Device);
```

Noisy layers eliminate the need for epsilon-greedy exploration by injecting parametric noise directly into network weights.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:176-199](), [src/RLMatrix.Common/DQNAgentOptions.cs:147-151]()

#### Boltzmann Exploration

When `BoltzmannExploration=true`, actions are sampled proportionally to their Q-values:

```csharp
// From DiscreteQAgentFactory.cs
Tensor scaledQValues = qValuesAllHeads[i, j] / temperature;
Tensor maxQValue = scaledQValues.max();
Tensor actionProbs = torch.softmax(scaledQValues - maxQValue, dim: -1);
actionProbs = torch.clamp(actionProbs, 1e-10f, 1.0f);
actionProbs /= actionProbs.sum();
Tensor sampledAction = torch.multinomial(actionProbs, num_samples: 1, replacement: true);
```

This provides more intelligent exploration than pure randomness, as better actions have higher selection probability.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:383-398](), [src/RLMatrix.Common/DQNAgentOptions.cs:172-175]()

---

## Discrete vs Continuous Action Spaces

RLMatrix supports both discrete and continuous action spaces through specialized interfaces:

### Discrete Actions

**Interface:** `IDiscreteProxy<T>`

**Action Representation:** `int[]` where each element is an index into that action dimension's discrete space.

**Example:** A game controller with:
- Action dimension 0: Movement {Left=0, Right=1, Up=2, Down=3}
- Action dimension 1: Button {Press=0, Release=1}
- Possible action: `[2, 0]` means "Move Up, Press Button"

**Agents:**
- `LocalDiscretePPOAgent<T>` (via `PPOAgentFactory<T>.ComposeDiscretePPOAgent`)
- `LocalDiscreteQAgent<T>` (via `DiscreteQAgentFactory<T>.ComposeQAgent`)

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-42](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-65]()

### Continuous Actions

**Interface:** `IContinuousProxy<T>`

**Action Representation:** `(int[] discreteActions, float[] continuousActions)` tuple supporting hybrid action spaces.

**Example:** A robot arm with:
- Discrete: Gripper {Open=0, Close=1}
- Continuous: Joint angles [-π, π] for each of 3 joints
- Possible action: `([1], [0.5, -1.2, 0.0])` means "Close gripper, move joints to specified angles"

**Action Bounds:** Continuous actions are bounded by `ContinuousActionBounds` specified as `(float min, float max)[]` per dimension. The policy network outputs are clamped to these bounds.

**Agents:**
- `LocalContinuousPPOAgent<T>` (via `PPOAgentFactory<T>.ComposeContinuousPPOAgent`)

Note: DQN does not support continuous actions as it requires discretizing the action space.

**Sources:** [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:15-31](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-124](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:23-41]()

---

## Agent Composition and Factory Pattern

RLMatrix uses factory methods to compose agents with algorithm-specific variants:

### DQN Agent Variants

```mermaid
graph TB
    Factory["DiscreteQAgentFactory&lt;T&gt;.ComposeQAgent()"]
    Options["DQNAgentOptions"]
    
    Options -->|"DoubleDQN"| TargetCalc["Target calculation<br/>uses policy net<br/>for action selection"]
    Options -->|"DuelingDQN"| Architecture["Network splits into<br/>Value and Advantage<br/>streams"]
    Options -->|"NoisyLayers"| Exploration["Parametric noise<br/>replaces epsilon-greedy"]
    Options -->|"CategoricalDQN"| Distribution["Q-values as<br/>distributions over<br/>support [VMin, VMax]"]
    Options -->|"PrioritizedExperienceReplay"| Memory["PrioritizedReplayMemory&lt;T&gt;<br/>instead of<br/>ReplayMemory&lt;T&gt;"]
    
    Factory --> Options
    TargetCalc --> Agent["ComposableQDiscreteAgent&lt;T&gt;"]
    Architecture --> Agent
    Exploration --> Agent
    Distribution --> Agent
    Memory --> Agent
```

The factory composes strategy objects based on options:
- `IComputeQValues` (base vs categorical)
- `IExtractStateActionValues` (base vs categorical)
- `IComputeNextStateValues` (base vs C51)
- `IComputeExpectedStateActionValues` (base vs categorical)
- `IComputeLoss` (base vs categorical)

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:14-98](), [src/RLMatrix.Common/DQNAgentOptions.cs:134-162]()

### PPO Agent Variants

```mermaid
graph TB
    Factory["PPOAgentFactory&lt;T&gt;.ComposeDiscretePPOAgent()<br/>or ComposeContinuousPPOAgent()"]
    Options["PPOAgentOptions"]
    
    Options -->|"UseRNN=true"| RNNAgent["DiscreteRecurrentPPOAgent&lt;T&gt;<br/>or<br/>ContinuousRecurrentPPOAgent&lt;T&gt;"]
    Options -->|"UseRNN=false"| FeedForward["DiscretePPOAgent&lt;T&gt;<br/>or<br/>ContinuousPPOAgent&lt;T&gt;"]
    
    Factory --> Options
    
    RNNAgent --> Memory["Per-environment<br/>RNN hidden states<br/>managed by proxy"]
    FeedForward --> Stateless["Stateless policy<br/>evaluation"]
    
    RNNAgent --> Optimization["OptimizeModelRNN()<br/>with sequence padding<br/>and masking"]
    FeedForward --> OptimizationBase["Optimize()<br/>standard minibatching"]
```

When `UseRNN=true`, the agent uses recurrent networks and the optimization process includes:
- Sequence padding to handle variable-length episodes
- Mask generation to ignore padded timesteps
- Per-batch masking in loss computation

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-124](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:205-298](), [src/RLMatrix.Common/PPOAgentOptions.cs:91-93]()

---

## Training Loop Integration

The rollout agent orchestrates the full training cycle:

```mermaid
sequenceDiagram
    participant Loop as "Training Loop"
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent<br/>(IDiscreteProxy)"
    participant Core as "DiscretePPOAgent<br/>(IDiscretePPOAgent)"
    participant Env as "Environments"
    
    Loop->>Rollout: Step(isTraining=true)
    
    Rollout->>Env: GetCurrentState() for all envs
    Env-->>Rollout: states[]
    
    Rollout->>Proxy: SelectActionsBatchAsync(states, true)
    Proxy->>Core: Forward pass through actorNet
    Core-->>Proxy: action distributions
    Proxy->>Proxy: Sample actions (training mode)
    Proxy-->>Rollout: actions[]
    
    Rollout->>Env: Step(actions)
    Env-->>Rollout: (reward, isDone)
    
    Rollout->>Rollout: Build transitions, accumulate episodes
    
    alt Episode complete
        Rollout->>Proxy: UploadTransitionsAsync(transitions)
        Proxy->>Core: Add to replay buffer
        
        Rollout->>Proxy: OptimizeModelAsync()
        Proxy->>Core: Optimize()
        Core->>Core: PPOOptimize.Optimize()<br/>(actor-critic updates)
    end
    
    Rollout-->>Loop: Step complete
```

Key methods:
- `LocalDiscreteRolloutAgent<T>.Step()` [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()
- `IDiscreteProxy<T>.SelectActionsBatchAsync()` for batched action selection
- `IDiscreteProxy<T>.UploadTransitionsAsync()` to add experiences to replay buffer
- `IDiscreteProxy<T>.OptimizeModelAsync()` to trigger learning updates

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

---

# Page: Environments and Interfaces

# Environments and Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)

</details>



This document describes the core environment abstraction in RLMatrix, including the interface contracts that define how environments interact with agents. Environments encapsulate the problem domain—the states, actions, rewards, and episode dynamics—that reinforcement learning agents learn to optimize.

For information about creating environments using the source generator, see [Using the Source Generator](#3.1). For manual implementation details, see [Manual Environment Implementation](#3.2). For the training loop architecture that orchestrates environments and agents, see [Training Modes](#4).

---

## Core Environment Interface

RLMatrix defines environments through the `IEnvironmentAsync<TState>` interface. This interface establishes the contract between the problem domain (your environment) and the learning algorithm (the agent). The generic type parameter `TState` allows type-safe state representations.

### Interface Contract

```
IEnvironmentAsync<TState>
├── Properties
│   ├── stateSize: OneOf<int, (int, int)>
│   └── actionSize: int[]
└── Methods
    ├── Task<TState> GetCurrentState()
    ├── Task Reset()
    ├── Task<(float reward, bool isDone)> Step(int[] actionsIds)
    └── Task Initialise()
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-100](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:16-17]()

### Required Properties

| Property | Type | Description |
|----------|------|-------------|
| `stateSize` | `OneOf<int, (int, int)>` | State space dimensions. Use `int` for 1D state vectors (e.g., `4` for CartPole), or `(int, int)` for 2D grids/images (e.g., `(84, 84)` for Atari frames). |
| `actionSize` | `int[]` | Action space configuration. Array length defines the number of action heads. Each element specifies the discrete action count for that head. |

The `OneOf` type enables flexible state representations without sacrificing type safety. The framework automatically detects whether states are `float[]` or `float[,]` and configures neural network input layers accordingly.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:98-99](), [src/RLMatrix.Server/README.md:45-46]()

### Required Methods

#### GetCurrentState()

```csharp
Task<TState> GetCurrentState()
```

Returns the current observation from the environment. The state must match the type and dimensions declared in `stateSize`. If the episode has terminated (`isDone` is true), implementations typically call `Reset()` before returning the initial state of a new episode.

**Implementation Pattern:**
```csharp
public async Task<TState> GetCurrentState()
{
    if (await isDoneProvider())
    {
        await Reset();
    }
    return await observationProvider();
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-71]()

#### Step(int[] actionsIds)

```csharp
Task<(float reward, bool isDone)> Step(int[] actionsIds)
```

Executes the specified actions and advances the environment by one timestep. The `actionsIds` array corresponds to the `actionSize` array—each element selects which discrete action to execute for that action head.

Returns a tuple containing:
- `reward`: Scalar reward signal for the current transition
- `isDone`: Whether the episode has terminated (success, failure, or timeout)

If `isDone` is true, implementations should automatically call `Reset()` to prepare for the next episode.

**Implementation Pattern:**
```csharp
public async Task<(float, bool)> Step(int[] actionsIds)
{
    // Execute actions for each head
    for (int i = 0; i < actionsIds.Length; i++)
    {
        await myHeads[i][actionsIds[i]]();
    }
    
    var reward = rewardRepository;
    rewardRepository = 0f;
    var done = await isDoneProvider();
    
    if (done)
    {
        await Reset();
    }
    
    return (reward, done);
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:79-97]()

#### Reset()

```csharp
Task Reset()
```

Resets the environment to an initial state, starting a new episode. This method is called automatically when an episode terminates, and can be called manually to restart training.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:73-77](), [src/RLMatrix.Server/README.md:75-81]()

#### Initialise()

```csharp
Task Initialise()
```

Performs one-time initialization of the environment, including determining `stateSize` and `actionSize` from the environment's structure. This method is typically called once at startup and again after each reset.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61]()

---

## State Type System

RLMatrix supports two state representations through generic type parameters:

| State Type | Use Case | Example |
|------------|----------|---------|
| `float[]` | 1D feature vectors | CartPole observations: [position, velocity, angle, angular_velocity] |
| `float[,]` | 2D grids or images | Atari frames, grid worlds, visual observations |

The framework determines the state type at runtime through reflection and configures neural network input layers accordingly. For 1D states, fully-connected layers process the input. For 2D states, convolutional layers extract spatial features.

**Detection Pattern:**
```csharp
if (typeof(TState) == typeof(float[]))
{
    var probeObs = await observationProvider() as float[];
    stateSize = (probeObs).Length;
}
else if (typeof(TState) == typeof(float[,]))
{
    var probeObs = await observationProvider() as float[,];
    stateSize = (probeObs.GetLength(0), probeObs.GetLength(1));
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:51-60]()

---

## Action Space Configuration

Environments specify action spaces through the `actionSize` property. RLMatrix supports **multi-head discrete action spaces**, enabling complex action selection:

### Single-Head Actions

For environments with a single discrete action space:

```csharp
actionSize = new int[] { 4 };  // 4 possible actions (e.g., left, right, up, down)
```

### Multi-Head Actions

For environments requiring simultaneous discrete decisions across multiple categories:

```csharp
actionSize = new int[] { 3, 5, 2 };  
// Head 0: 3 actions (e.g., move direction)
// Head 1: 5 actions (e.g., tool selection)
// Head 2: 2 actions (e.g., jump yes/no)
```

The agent selects one action per head, and the `Step()` method receives an array of indices corresponding to each head's selection.

For continuous action spaces, see the `IContinuousEnvironmentAsync` variant, which returns `(int[] discreteActions, float[] continuousActions)` to support hybrid action spaces.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:44-48](), [README.md:27]()

---

## Episode Lifecycle

The following diagram illustrates the standard episode flow within RLMatrix:

```mermaid
stateDiagram-v2
    [*] --> Initialise: "Environment Created"
    Initialise --> Reset: "Initialization Complete"
    Reset --> GetCurrentState: "Episode Start"
    GetCurrentState --> Agent: "State Returned"
    Agent --> Step: "Action Selected"
    Step --> CheckDone: "Execute Action"
    CheckDone --> GetCurrentState: "isDone = false"
    CheckDone --> Reset: "isDone = true"
    Reset --> GetCurrentState: "New Episode"
    
    note right of Initialise
        - Probe state dimensions
        - Configure actionSize
        - One-time setup
    end note
    
    note right of Step
        - Execute actions
        - Accumulate reward
        - Check termination
        - Auto-reset if done
    end note
```

### Initialization Phase

When an environment is created, it goes through an initialization sequence:

1. **Construction**: Environment object is instantiated
2. **Initialise()**: State and action dimensions are determined by probing the environment
3. **Reset()**: Environment transitions to initial state for first episode

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:36-40](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61]()

### Active Episode

During an episode, the environment cycles between:

1. **GetCurrentState()**: Agent queries current observation
2. **Agent Decision**: Agent selects action(s) based on policy
3. **Step()**: Environment executes action, returns reward and done flag
4. **Termination Check**: If `isDone` is true, automatic reset occurs

### Automatic Reset Behavior

RLMatrix environments implement **automatic reset on termination**. When `Step()` detects `isDone = true`, it immediately calls `Reset()` before returning. Similarly, `GetCurrentState()` checks the done condition and resets if necessary. This ensures the environment is always in a valid state for the next interaction.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-97]()

---

## Reward Accumulation Pattern

The Godot integration demonstrates a common **reward repository pattern** for accumulating rewards within a single timestep:

```csharp
public float rewardRepository = 0f;

public void AddReward(float reward)
{
    rewardRepository += reward;
}
```

During a timestep, environment logic calls `AddReward()` multiple times to contribute to the total reward. When `Step()` is called, it reads and clears the repository:

```csharp
var reward = rewardRepository;
rewardRepository = 0f;
```

This pattern is useful when multiple events within a single timestep contribute to the reward signal (e.g., proximity bonus + goal reward + penalty for collisions).

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:29-34](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:86-87]()

---

## Environment Identification and Tracking

When working with multiple parallel environments, RLMatrix assigns each environment a unique `Guid` identifier. This enables the framework to track which observations, actions, and transitions belong to which environment instance.

### Environment-Agent Communication Flow

```mermaid
sequenceDiagram
    participant Env1 as "Environment 1<br/>(Guid: xxx-1)"
    participant Env2 as "Environment 2<br/>(Guid: xxx-2)"
    participant EnvN as "Environment N<br/>(Guid: xxx-N)"
    participant Rollout as "RolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent<br/>(IDiscreteProxy)"
    participant Agent as "PPO Agent"

    Note over Env1,EnvN: "Parallel GetCurrentState() calls"
    Rollout->>Env1: "GetCurrentState()"
    Rollout->>Env2: "GetCurrentState()"
    Rollout->>EnvN: "GetCurrentState()"
    Env1-->>Rollout: "state1"
    Env2-->>Rollout: "state2"
    EnvN-->>Rollout: "stateN"
    
    Rollout->>Proxy: "SelectActionsBatchAsync(<br/>[(xxx-1, state1), (xxx-2, state2), ..., (xxx-N, stateN)]<br/>)"
    Proxy->>Agent: "SelectActions([state1, state2, ..., stateN])"
    Agent-->>Proxy: "[[action1], [action2], ..., [actionN]]"
    Proxy-->>Rollout: "Dictionary<Guid, int[]><br/>{xxx-1: [action1], xxx-2: [action2], ...}"
    
    Note over Env1,EnvN: "Parallel Step() calls"
    Rollout->>Env1: "Step([action1])"
    Rollout->>Env2: "Step([action2])"
    Rollout->>EnvN: "Step([actionN])"
    Env1-->>Rollout: "(reward1, done1)"
    Env2-->>Rollout: "(reward2, done2)"
    EnvN-->>Rollout: "(rewardN, doneN)"
```

### Batch Processing

The proxy agents (e.g., `LocalDiscretePPOAgent`) operate on batches of environments simultaneously:

1. **State Collection**: Rollout agent gathers states from all environments with their GUIDs
2. **Batch Inference**: Proxy sends all states to the underlying agent for efficient GPU processing
3. **Action Distribution**: Proxy maps returned actions back to environment GUIDs
4. **Parallel Execution**: Rollout agent dispatches actions to respective environments

This architecture enables **efficient parallelization** of environment simulation while maintaining environment identity for transition tracking.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:91-138](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:59-146]()

---

## Memory State Management (RNN Support)

When using recurrent policies (`UseRNN = true` in agent options), the proxy agents maintain per-environment memory states:

```csharp
private Dictionary<Guid, (Tensor?, Tensor?)?> memoriesStore = new();
```

The memory store maps environment GUIDs to RNN hidden state tensors. On each forward pass:

1. Proxy retrieves memory state for the environment (or initializes to null)
2. Agent performs recurrent forward pass, returning new memory state
3. Proxy updates the memory store with new state

When an episode terminates, the proxy resets that environment's memory:

```csharp
public ValueTask ResetStates(List<(Guid environmentId, bool dones)> environmentIds)
{
    foreach (var (envId, done) in environmentIds)
    {
        if (done && memoriesStore.ContainsKey(envId))
        {
            memoriesStore[envId] = (null, null);
        }
    }
    return ValueTask.CompletedTask;
}
```

This ensures temporal coherence within episodes while properly resetting recurrent state at episode boundaries.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:19-74](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:19-51](), [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:9-34]()

---

## Integration with Training Managers

Training managers orchestrate the interaction between environments and agents. The Godot integration demonstrates this pattern:

```csharp
public abstract partial class TrainingManagerBaseDiscrete<T, TState> : Node 
    where T : GodotEnvironmentDiscrete<TState>
{
    internal List<IEnvironmentAsync<TState>> myEnvironments = new();
    public LocalDiscreteRolloutAgent<TState> myAgent { get; set; }
    
    public override void _Ready()
    {
        // Collect all environment instances
        myEnvironments = GetAllChildrenOfType<IEnvironmentAsync<TState>>(this);
        
        // Create agent with environments
        myAgent = CreateAgent(myEnvironments);
    }
    
    public override void _Process(double delta)
    {
        myAgent.Step(true);  // Training step
    }
}
```

The manager:
1. Discovers environment instances (e.g., by scanning the scene hierarchy)
2. Passes the environment list to the agent factory
3. Drives the training loop by calling `myAgent.Step()`

This separation of concerns allows the environment implementation to focus solely on domain logic while the training manager handles the learning orchestration.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-88]()

---

## Environment Interface Hierarchy

```mermaid
graph TB
    IEnvAsync["IEnvironmentAsync&lt;TState&gt;<br/>Core discrete environment interface"]
    IContinuousEnvAsync["IContinuousEnvironmentAsync&lt;TState&gt;<br/>(Inferred: hybrid discrete + continuous actions)"]
    GodotEnvDiscrete["GodotEnvironmentDiscrete&lt;TState&gt;<br/>Godot-specific base class"]
    UserEnv["User Environment Implementation<br/>(e.g., BallBalanceEnv)"]
    GeneratedEnv["Generated Environment<br/>(via RLMatrix.Toolkit source generator)"]
    
    IEnvAsync -->|"extends"| IContinuousEnvAsync
    IEnvAsync -->|"implemented by"| GodotEnvDiscrete
    IEnvAsync -->|"implemented by"| GeneratedEnv
    GodotEnvDiscrete -->|"extended by"| UserEnv
    
    IEnvAsync -.->|"Properties"| Props["- stateSize: OneOf&lt;int, (int,int)&gt;<br/>- actionSize: int[]"]
    IEnvAsync -.->|"Methods"| Methods["- GetCurrentState(): Task&lt;TState&gt;<br/>- Step(int[]): Task&lt;(float, bool)&gt;<br/>- Reset(): Task<br/>- Initialise(): Task"]
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101](), [README.md:25-27]()

---

## Transition Tracking

As environments generate experiences, they produce transitions that are tracked with unique identifiers:

```csharp
public sealed class TransitionInMemory<TState>
{
    public TState state;
    public int[] discreteActions;
    public float[] continuousActions;
    public float reward;
    public TState? nextState;
    public TransitionInMemory<TState>? nextTransition;
    public TransitionInMemory<TState>? previousTransition;
}
```

The linked list structure (`nextTransition` / `previousTransition`) preserves episode boundaries, enabling:
- **Temporal credit assignment**: Rewards can propagate back through episode sequences
- **Trajectory sampling**: Algorithms like PPO can sample complete or partial trajectories
- **Recurrent training**: RNN-based policies require ordered sequences

When transitions are uploaded to agents via `UploadTransitionsAsync()`, they maintain their episode structure through the conversion from `TransitionPortable` (with GUIDs) to `TransitionInMemory` (with object references).

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:12-144]()

---

## Summary

The environment interface establishes a clean contract between problem domains and learning algorithms:

| Aspect | Specification |
|--------|---------------|
| **Core Interface** | `IEnvironmentAsync<TState>` with async methods |
| **State Types** | `float[]` for vectors, `float[,]` for grids/images |
| **Action Spaces** | Multi-head discrete via `int[] actionSize` |
| **Episode Flow** | Automatic reset on termination |
| **Parallelization** | GUID-based tracking for batch processing |
| **Recurrent Policies** | Per-environment memory state management |
| **Reward Design** | Flexible accumulation patterns (e.g., reward repository) |

For implementing environments, see [Using the Source Generator](#3.1) for the recommended attribute-based approach, or [Manual Environment Implementation](#3.2) for direct interface implementation.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109](), [README.md:23-36]()

---

# Page: Transitions and Experience Replay

# Transitions and Experience Replay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This document explains the core data structures and mechanisms RLMatrix uses to store and manage agent experiences during reinforcement learning training. It covers the `TransitionInMemory` and `TransitionPortable` classes, the episode linking system that preserves temporal relationships between transitions, and the replay buffer mechanics that enable batch optimization. For information about how agents collect these transitions during rollout, see [Training Modes](#4). For details on how transitions are used in optimization algorithms, see [PPO](#5) and [DQN](#6).

## Transition Data Structures

### TransitionInMemory

`TransitionInMemory<TState>` is the primary in-memory representation of a single experience tuple in reinforcement learning. It captures all information needed to learn from a single environment interaction.

```mermaid
classDiagram
    class TransitionInMemory~TState~ {
        +TState state
        +int[] discreteActions
        +float[] continuousActions
        +float reward
        +TState? nextState
        +TransitionInMemory~TState~? nextTransition
        +TransitionInMemory~TState~? previousTransition
        +Equals(object) bool
        +GetHashCode() int
    }
```

**Structure of TransitionInMemory**

| Field | Type | Purpose |
|-------|------|---------|
| `state` | `TState` | The observation/state at time t |
| `discreteActions` | `int[]` | Discrete action indices taken (multi-head support) |
| `continuousActions` | `float[]` | Continuous action values taken (multi-head support) |
| `reward` | `float` | Reward received after taking the action |
| `nextState` | `TState?` | The observation/state at time t+1 (null for terminal states) |
| `nextTransition` | `TransitionInMemory<TState>?` | Reference to the next transition in the episode |
| `previousTransition` | `TransitionInMemory<TState>?` | Reference to the previous transition in the episode |

The class is defined at [src/RLMatrix/Agents/Common/Transition.cs:17-81]() and includes proper equality implementations for use in collections. The `[Unpackable]` attribute at [src/RLMatrix/Agents/Common/Transition.cs:16]() enables code generation for efficient batch unpacking of transition collections into separate arrays for tensor creation.

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:17-81]()

### TransitionPortable

While `TransitionInMemory` uses direct object references for episode linking, `TransitionPortable<TState>` uses `Guid` identifiers for serialization and network transmission. This design enables distributed training scenarios where transitions must be sent from remote clients to a central server.

```mermaid
graph LR
    subgraph "Local Client"
        Episode["Episode&lt;TState&gt;"]
        Portable["TransitionPortable&lt;TState&gt;<br/>guid: Guid<br/>nextTransitionGuid: Guid?"]
    end
    
    subgraph "Network Layer"
        SignalR["SignalR<br/>MessagePack<br/>Serialization"]
    end
    
    subgraph "Server"
        InMemory["TransitionInMemory&lt;TState&gt;<br/>nextTransition: reference<br/>previousTransition: reference"]
        ReplayBuffer["IMemory&lt;T&gt;<br/>Replay Buffer"]
    end
    
    Episode -->|"CompletedEpisodes"| Portable
    Portable -->|"Serialized"| SignalR
    SignalR -->|"ToTransitionInMemory()"| InMemory
    InMemory --> ReplayBuffer
```

**Conversion Between Formats**

The `ToTransitionInMemory()` extension method at [src/RLMatrix/Agents/Common/Transition.cs:94-143]() converts portable transitions to in-memory format while reconstructing the episode structure:

1. Creates a dictionary mapping each transition's `Guid` to its `TransitionInMemory` instance [src/RLMatrix/Agents/Common/Transition.cs:96-111]()
2. Links transitions by resolving `nextTransitionGuid` to actual object references [src/RLMatrix/Agents/Common/Transition.cs:113-124]()
3. Sets `nextState` fields by referencing the next transition's `state` [src/RLMatrix/Agents/Common/Transition.cs:120]()
4. Identifies episode boundaries by finding transitions with no `previousTransition` [src/RLMatrix/Agents/Common/Transition.cs:127]()
5. Returns transitions in episode-order [src/RLMatrix/Agents/Common/Transition.cs:129-142]()

**Sources:** [src/RLMatrix/Agents/Common/Transition.cs:84-143]()

## Episode Linking Mechanism

Transitions are organized into episodes using a doubly-linked list structure. This design enables efficient backward traversal for computing discounted returns and advantages without requiring separate episode metadata.

```mermaid
graph LR
    T0["TransitionInMemory<br/>state: s0<br/>reward: r0<br/>previousTransition: null"]
    T1["TransitionInMemory<br/>state: s1<br/>reward: r1"]
    T2["TransitionInMemory<br/>state: s2<br/>reward: r2"]
    T3["TransitionInMemory<br/>state: s3<br/>reward: r3<br/>nextTransition: null"]
    
    T0 -->|"nextTransition"| T1
    T1 -->|"previousTransition"| T0
    T1 -->|"nextTransition"| T2
    T2 -->|"previousTransition"| T1
    T2 -->|"nextTransition"| T3
    T3 -->|"previousTransition"| T2
```

**Episode Boundaries**

Episodes are identified by boundary conditions:
- **Episode start**: Transitions where `previousTransition == null`
- **Episode end**: Transitions where `nextTransition == null`

This is used throughout the codebase to identify complete episodes:

```
// From PPOOptimize.cs
var lastTransitions = transitions.ToArray()
    .Where(t => t.nextTransition == null)
    .Select(t => t)
    .ToList();
```

Referenced at [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:74-77]()

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:74-107](), [src/RLMatrix/Agents/Common/Transition.cs:27-28]()

### Computing Discounted Returns

The linked list structure enables backward traversal for computing discounted returns using the Bellman equation:

```mermaid
graph BT
    T3["Transition t=3<br/>reward: 1.0<br/>discountedReward: 1.0"]
    T2["Transition t=2<br/>reward: 0.5<br/>discountedReward: 1.495"]
    T1["Transition t=1<br/>reward: 0.2<br/>discountedReward: 1.68"]
    T0["Transition t=0<br/>reward: 0.1<br/>discountedReward: 1.772"]
    
    T3 -->|"previousTransition<br/>R = 0.5 + γ(1.0)"| T2
    T2 -->|"previousTransition<br/>R = 0.2 + γ(1.495)"| T1
    T1 -->|"previousTransition<br/>R = 0.1 + γ(1.68)"| T0
    
    style T3 fill:#fff
    style T2 fill:#fff
    style T1 fill:#fff
    style T0 fill:#fff
```

The algorithm starts at episode-ending transitions and traverses backward:

```csharp
// From PPOOptimize.cs lines 86-99
while (currentTransition != null)
{
    discountedReward = currentTransition.reward + myOptions.Gamma * discountedReward;
    discountedRewards[transitionIndex] = (float)discountedReward;
    
    float nextValue = currentTransition.nextTransition != null ? valueArray[transitionIndex + 1] : 0f;
    float tdError = currentTransition.reward + myOptions.Gamma * nextValue - valueArray[transitionIndex];
    runningAdd = tdError + myOptions.Gamma * myOptions.GaeLambda * runningAdd;
    advantages[transitionIndex] = runningAdd;
    
    currentTransition = currentTransition.previousTransition;
    if (currentTransition != null)
        transitionIndex = transitions.IndexOf(currentTransition);
}
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107]()

## Replay Buffer Mechanics

Experience replay buffers store transitions for batch optimization. RLMatrix uses the `IMemory<T>` interface to abstract replay buffer implementations, though the primary implementation is `TransitionInMemory<T>` based.

```mermaid
graph TB
    subgraph "Rollout Collection"
        Env1["Environment 1"]
        Env2["Environment 2"]
        EnvN["Environment N"]
        Episode1["Episode&lt;TState&gt;"]
        Episode2["Episode&lt;TState&gt;"]
        EpisodeN["Episode&lt;TState&gt;"]
    end
    
    subgraph "Transition Upload"
        Upload["UploadTransitionsAsync()<br/>List&lt;TransitionPortable&lt;T&gt;&gt;"]
    end
    
    subgraph "Replay Buffer"
        Buffer["IMemory&lt;T&gt;<br/>Memory Store"]
        Convert["ToTransitionInMemory()<br/>Episode Reconstruction"]
        Store["List&lt;TransitionInMemory&lt;T&gt;&gt;"]
    end
    
    subgraph "Optimization"
        Sample["SampleEntireMemory()"]
        Tensors["CreateTensorsFromTransitions()"]
        Optimize["PPOOptimize / QOptimize"]
        Clear["ClearMemory()"]
    end
    
    Env1 --> Episode1
    Env2 --> Episode2
    EnvN --> EpisodeN
    
    Episode1 -->|"CompletedEpisodes"| Upload
    Episode2 -->|"CompletedEpisodes"| Upload
    EpisodeN -->|"CompletedEpisodes"| Upload
    
    Upload --> Buffer
    Buffer --> Convert
    Convert --> Store
    
    Store --> Sample
    Sample --> Tensors
    Tensors --> Optimize
    Optimize --> Clear
    Clear --> Store
```

**Replay Buffer Operations**

The `IMemory<T>` interface provides the following operations:

| Method | Purpose |
|--------|---------|
| `UploadTransitionsAsync()` | Adds new transitions to the buffer |
| `SampleEntireMemory()` | Retrieves all stored transitions for batch optimization |
| `ClearMemory()` | Empties the buffer after optimization |
| `Length` | Number of individual transitions stored |
| `NumEpisodes` | Number of complete episodes stored |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:82-139]()

### Transition Collection Flow

During rollout, transitions are collected per environment and uploaded when episodes complete:

```mermaid
sequenceDiagram
    participant Env as "IEnvironmentAsync"
    participant Episode as "Episode&lt;TState&gt;"
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Agent as "IDiscreteProxy"
    participant Buffer as "IMemory&lt;T&gt;"
    
    Rollout->>Env: "GetCurrentState()"
    Env-->>Rollout: "state"
    
    Rollout->>Agent: "SelectActionsBatchAsync(states)"
    Agent-->>Rollout: "actions"
    
    Rollout->>Env: "Step(action)"
    Env-->>Rollout: "(reward, isDone)"
    
    Rollout->>Episode: "AddTransition(state, isDone, action, reward)"
    Episode->>Episode: "Link previousTransition ← transition"
    
    alt Episode Complete
        Episode-->>Rollout: "CompletedEpisodes list"
        Rollout->>Agent: "UploadTransitionsAsync(transitions)"
        Agent->>Buffer: "Store transitions"
        Rollout->>Episode: "Clear CompletedEpisodes"
    end
    
    Rollout->>Agent: "OptimizeModelAsync()"
    Agent->>Buffer: "SampleEntireMemory()"
    Buffer-->>Agent: "All transitions"
    Agent->>Agent: "Train neural networks"
    Agent->>Buffer: "ClearMemory()"
```

The collection logic is implemented at [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:86-108]() and [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:76-98]().

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

### Batch Size and Episode Management

PPO and DQN agents wait until a minimum number of complete episodes are available before optimization:

```csharp
// From PPOOptimize.cs line 432-433
if (replayBuffer.NumEpisodes < myOptions.BatchSize)
    return;
```

This ensures stable gradient estimates by training on complete trajectories. After optimization, the buffer is cleared at [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:605]() to prevent reuse of outdated experiences.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

## Tensor Conversion

Transitions must be converted to tensors for neural network optimization. The `CreateTensorsFromTransitions()` method performs this conversion efficiently.

```mermaid
graph LR
    subgraph "Input"
        Trans["List&lt;TransitionInMemory&lt;T&gt;&gt;"]
    end
    
    subgraph "Unpacking"
        Unpack["UnpackTransitionInMemory()<br/>Code-generated method"]
        StateArray["T[] batchStates"]
        DiscreteArray["int[,] batchDiscreteActions"]
        ContinuousArray["float[,] batchContinuousActions"]
    end
    
    subgraph "Tensor Creation"
        StateTensor["Utilities&lt;T&gt;.StateBatchToTensor()"]
        ActionTensor["torch.tensor() + torch.cat()"]
    end
    
    subgraph "Output"
        State["Tensor stateBatch<br/>[batchSize, stateSize]"]
        Action["Tensor actionBatch<br/>[batchSize, totalActions]"]
    end
    
    Trans --> Unpack
    Unpack --> StateArray
    Unpack --> DiscreteArray
    Unpack --> ContinuousArray
    
    StateArray --> StateTensor
    DiscreteArray --> ActionTensor
    ContinuousArray --> ActionTensor
    
    StateTensor --> State
    ActionTensor --> Action
```

The conversion process at [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:45-59]():

1. **Unpack transitions**: Uses code-generated `UnpackTransitionInMemory()` extension to extract parallel arrays [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:52]()
2. **Convert states**: Transforms state arrays to tensors with proper device placement [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:53]()
3. **Convert actions**: Creates discrete and continuous action tensors, then concatenates [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:54-57]()

This batched approach is critical for GPU efficiency, as it minimizes tensor creation overhead and enables vectorized operations.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:45-59]()

## RNN Support and Sequence Padding

When using recurrent neural networks (`UseRNN = true`), transitions must be organized into sequences with proper padding to handle variable-length episodes.

```mermaid
graph TB
    subgraph "Variable Length Episodes"
        E1["Episode 1<br/>Length: 10"]
        E2["Episode 2<br/>Length: 15"]
        E3["Episode 3<br/>Length: 8"]
    end
    
    subgraph "Padding Operation"
        Pad["PadTransitions()<br/>Pad to longest sequence"]
    end
    
    subgraph "Padded Sequences"
        P1["Episode 1<br/>10 real + 5 padding"]
        P2["Episode 2<br/>15 real + 0 padding"]
        P3["Episode 3<br/>8 real + 7 padding"]
    end
    
    subgraph "Masking"
        M1["Mask 1: [T,T,T,T,T,T,T,T,T,T,F,F,F,F,F]"]
        M2["Mask 2: [T,T,T,T,T,T,T,T,T,T,T,T,T,T,T]"]
        M3["Mask 3: [T,T,T,T,T,T,T,T,F,F,F,F,F,F,F]"]
    end
    
    E1 --> Pad
    E2 --> Pad
    E3 --> Pad
    
    Pad --> P1
    Pad --> P2
    Pad --> P3
    
    P1 --> M1
    P2 --> M2
    P3 --> M3
```

**Padding Algorithm**

The `PadTransitions()` method at [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-202]() implements sequence padding:

1. **Calculate lengths**: Determines each episode's sequence length [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:122-125]()
2. **Find longest**: Identifies maximum sequence length for padding target [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:127]()
3. **Pad sequences**: Adds zero-reward padding transitions to shorter episodes [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:181-201]()
4. **Create mask**: Generates boolean tensor marking real vs. padded transitions [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:139-157]()

The mask tensor is used during optimization to exclude padded transitions from loss computation:

```csharp
// From PPOOptimize.cs lines 228-229
Tensor maskedPolicyOld = MaskedSelectBatch(policyOld, mask.to_type(ScalarType.Bool));
Tensor maskedValueOld = torch.masked_select(valueOld, mask.to_type(ScalarType.Bool));
```

This ensures that padding transitions do not contribute to gradient updates.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-202](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:205-298]()

---

# Page: Observation Pooling

# Observation Pooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)
- [src/RLMatrix.Toolkit/EnvironmentInfo.cs](src/RLMatrix.Toolkit/EnvironmentInfo.cs)
- [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj](src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj)
- [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs](src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs)

</details>



This document describes the observation pooling mechanism in RLMatrix, which enables temporal observation windows by buffering multiple consecutive observations into a single state vector. Observation pooling allows agents to perceive historical context without requiring recurrent neural networks.

For information about environments and state representation, see [Environments and Interfaces](#2.2). For details on episode management and transitions, see [Transitions and Experience Replay](#2.3).

---

## Purpose and Motivation

Observation pooling addresses scenarios where an agent benefits from temporal context. Instead of providing only the current observation, the environment concatenates the last N observations into a single state vector, where N is the **pooling rate**. This technique:

- Provides velocity and acceleration information implicitly (by comparing consecutive observations)
- Enables frame stacking for tasks requiring motion perception
- Allows environment simulation to run at higher frequencies than agent decision-making
- Accumulates rewards over multiple simulation steps between agent actions

The pooling system is implemented primarily through the `RLMatrixPoolingHelper` class and is automatically integrated when using the source generator (see [Using the Source Generator](#3.1)).

---

## RLMatrixPoolingHelper Class

The `RLMatrixPoolingHelper` class manages observation buffering, reward accumulation, and action replay for a single environment instance.

### Core Structure

```mermaid
classDiagram
    class RLMatrixPoolingHelper {
        -int poolingRate
        -Queue~float[]~ observationBuffer
        -float[] lastAction
        -Func~float[]~ getObservationFunc
        -int singleObservationSize
        -float accumulatedReward
        +bool HasAction
        +SetAction(float[] action)
        +GetLastAction() float[]
        +CollectObservation(float reward)
        +GetPooledObservations() float[]
        +GetAndResetAccumulatedReward() float
        +Reset()
        +HardReset(Func~float[]~ getInitialObservation)
    }
```

**Sources:** [src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()

### Key Properties and Methods

| Member | Purpose |
|--------|---------|
| `poolingRate` | Number of observations to buffer (N) |
| `observationBuffer` | Queue maintaining the last N observations |
| `lastAction` | Cached action for ghost step replay |
| `accumulatedReward` | Sum of rewards since last agent decision |
| `HasAction` | Flag indicating if an action has been set |

**Observation Collection Flow:**

The `CollectObservation` method is called after each environment step:

1. Retrieves current observation via `getObservationFunc()`
2. Dequeues oldest observation if buffer is full
3. Enqueues new observation
4. Accumulates the provided reward

**Sources:** [src/RLMatrix.Toolkit/AdditionalFiles.cs:48-57]()

### Pooled State Construction

The `GetPooledObservations` method concatenates buffered observations into a single array:

```mermaid
graph LR
    subgraph "Observation Buffer (Rate=3)"
        Obs1["Observation t-2<br/>[x1, y1, z1]"]
        Obs2["Observation t-1<br/>[x2, y2, z2]"]
        Obs3["Observation t<br/>[x3, y3, z3]"]
    end
    
    Obs1 --> Concat["Concatenation"]
    Obs2 --> Concat
    Obs3 --> Concat
    Concat --> Pooled["Pooled State<br/>[x1,y1,z1, x2,y2,z2, x3,y3,z3]"]
```

**Sources:** [src/RLMatrix.Toolkit/AdditionalFiles.cs:58-68]()

---

## Integration with Environment Lifecycle

### Generated Environment Integration

When using the source generator, `RLMatrixPoolingHelper` is automatically instantiated and integrated into the environment's lifecycle.

#### Initialization

The generated `RLInit` method creates the pooling helper:

```mermaid
sequenceDiagram
    participant User as User Code
    participant Env as Generated Environment
    participant Helper as RLMatrixPoolingHelper
    
    User->>Env: RLInit(poolingRate=5)
    Env->>Helper: new RLMatrixPoolingHelper(rate, actionSize, GetObservations)
    Helper->>Helper: InitializeObservations()
    loop poolingRate times
        Helper->>Env: getObservationFunc()
        Env-->>Helper: observations
        Helper->>Helper: CollectObservation(0f)
    end
    Env->>Env: Calculate StateSize = poolingRate * (1 + baseSize + extraSize)
    Env-->>User: this
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177](), [src/RLMatrix.Toolkit/AdditionalFiles.cs:21-38]()

The state size calculation accounts for:
- **Pooling rate multiplier**: Each observation is repeated N times
- **Truncation flags**: One flag per pooled observation (1 float)
- **Base observations**: User-defined observation methods
- **Extra observations**: Optional additional sources via `IRLMatrixExtraObservationSource`

#### Step Method Integration

The generated `Step` method integrates reward accumulation:

```mermaid
graph TB
    Start["Step(actions)"] --> Increment["Increment step counters"]
    Increment --> Execute["Execute action methods"]
    Execute --> SetAction["poolingHelper.SetAction(actions)"]
    SetAction --> Reward["Calculate reward from user methods"]
    Reward --> Collect["poolingHelper.CollectObservation(stepReward)"]
    Collect --> GetReward["totalReward = poolingHelper.GetAndResetAccumulatedReward()"]
    GetReward --> CheckDone["Check done conditions"]
    CheckDone --> Return["Return (totalReward, isDone)"]
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:348-377](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:380-415]()

### Manual Environment Integration

For manually implemented environments, the pooling helper must be instantiated and managed explicitly. The BallBalance example demonstrates this pattern:

**Initialization:**
[examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-42]()

**Step Integration:**
[examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:86-102]()

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184]()

---

## Ghost Steps

Ghost steps are intermediate simulation steps that occur between agent decisions. During ghost steps, the last action is replayed to advance the simulation while collecting observations.

### Ghost Step Mechanics

```mermaid
sequenceDiagram
    participant TM as Training Manager
    participant Env as Environment
    participant Helper as RLMatrixPoolingHelper
    participant Agent as Agent
    
    Note over TM: Pooling Rate = 5
    
    TM->>Env: GhostStep() [step 0]
    Env->>Helper: HasAction?
    Helper-->>Env: false (no action yet)
    Env->>Helper: CollectObservation(reward)
    
    TM->>Env: GhostStep() [step 1]
    TM->>Env: GhostStep() [step 2]
    TM->>Env: GhostStep() [step 3]
    
    TM->>Agent: StepSync() [step 4]
    Agent->>Env: GetCurrentState()
    Env->>Helper: GetPooledObservations()
    Helper-->>Agent: pooled state
    Agent->>Env: Step(actions)
    Env->>Helper: SetAction(actions)
    Env->>Helper: CollectObservation(reward)
    Env-->>Agent: (accumulated_reward, done)
    
    TM->>Env: GhostStep() [step 5]
    Env->>Helper: HasAction?
    Helper-->>Env: true
    Env->>Helper: GetLastAction()
    Helper-->>Env: cached actions
    Env->>Env: Execute cached actions
    Env->>Helper: CollectObservation(reward)
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:236-249](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:108-119]()

### Generated GhostStep Implementation

The source generator creates a `GhostStep` method that:

1. Checks if the episode has ended (returns early if done)
2. Replays the last action if available via `poolingHelper.GetLastAction()`
3. Executes the cached action through action methods
4. Collects a new observation with current reward

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:418-442]()

### Practical Usage Pattern (BallBalance)

The BallBalance training manager demonstrates the typical pattern:

```mermaid
graph TB
    Start["_Process(delta)"] --> Check["stepCounter % poolingRate"]
    Check -->|== poolingRate-1| Pause["Pause physics"]
    Pause --> AgentStep["myAgent.StepSync(true)"]
    AgentStep --> Resume["Resume physics"]
    Check -->|!= poolingRate-1| GhostLoop["foreach env in myEnvs"]
    GhostLoop --> CallGhost["env.GhostStep()"]
    CallGhost --> NextEnv["next env"]
    NextEnv --> Increment["stepCounter = (stepCounter + 1) % poolingRate"]
```

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156]()

Key characteristics:
- Physics simulation runs every frame
- Agent decision occurs only every `poolingRate` frames
- Ghost steps maintain simulation continuity between decisions
- Time is paused during agent computation to prevent desync

---

## State Size Calculation

The final state size depends on pooling configuration and observation sources.

### Formula

```
StateSize = poolingRate × (truncationFlag + baseObservationSize + extraObservationSize)
```

Where:
- **truncationFlag**: 1 float per observation window (indicates soft termination)
- **baseObservationSize**: Total floats from all `[RLMatrixObservation]` methods
- **extraObservationSize**: Total floats from `IRLMatrixExtraObservationSource` instances

### Truncation Flag Integration

The generated `_GetPooledObservationsWithTruncationFlag` method prepends a truncation flag to each observation in the pooled window:

```mermaid
graph LR
    subgraph "Pooled Observations (Rate=3, BaseSize=4)"
        P1["[obs1_0, obs1_1, obs1_2, obs1_3]"]
        P2["[obs2_0, obs2_1, obs2_2, obs2_3]"]
        P3["[obs3_0, obs3_1, obs3_2, obs3_3]"]
    end
    
    subgraph "With Truncation Flags"
        T1["[0.0, obs1_0, obs1_1, obs1_2, obs1_3]"]
        T2["[0.0, obs2_0, obs2_1, obs2_2, obs2_3]"]
        T3["[1.0, obs3_0, obs3_1, obs3_2, obs3_3]"]
    end
    
    P1 --> T1
    P2 --> T2
    P3 --> T3
```

The truncation flag signals whether the episode was terminated due to time limits (soft done) rather than task completion (hard done). This distinction helps value estimation during training.

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:258-271]()

### Example Calculation (BallBalance)

For the BallBalance environment with pooling rate 5:

- **Base observations**: 8 floats (head rotation, ball offset, velocities)
- **Extra observations**: 0
- **Truncation flags**: 1 per window
- **State size**: 5 × (1 + 8 + 0) = **45 floats**

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-42](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:121-134]()

---

## Reset Behavior

The pooling helper supports two types of resets with different semantics.

### Soft Reset

`Reset()` clears the buffer and reward accumulator, then reinitializes with zero-reward observations:

```mermaid
sequenceDiagram
    participant Helper as RLMatrixPoolingHelper
    participant Env as Environment
    
    Note over Helper: Soft Reset (between episodes)
    Helper->>Helper: observationBuffer.Clear()
    Helper->>Helper: HasAction = false
    Helper->>Helper: accumulatedReward = 0
    loop poolingRate times
        Helper->>Helper: CollectObservation(0f)
    end
```

**Sources:** [src/RLMatrix.Toolkit/AdditionalFiles.cs:75-81]()

### Hard Reset

`HardReset()` completely reinitializes the buffer with fresh observations from the reset environment:

```mermaid
sequenceDiagram
    participant Env as Generated Environment
    participant Helper as RLMatrixPoolingHelper
    participant User as User Reset Method
    
    Note over Env: Hard Reset (after terminal state)
    Env->>Env: Reset()
    Env->>User: Call user reset method
    User->>User: Reset environment state
    Env->>Helper: HardReset(GetAllObservations)
    Helper->>Helper: Clear buffer and reset action
    loop poolingRate times
        Helper->>Env: getInitialObservation()
        Env->>Env: _GetAllObservations()
        Env-->>Helper: fresh observations
        Helper->>Helper: Enqueue observation
    end
```

**Sources:** [src/RLMatrix.Toolkit/AdditionalFiles.cs:82-94](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:207-222]()

Hard resets are triggered when:
- The environment reaches a terminal state (hard done)
- `GetCurrentState()` is called after episode termination

Soft resets occur when the soft step limit is reached without terminal conditions.

---

## Current Limitations

As noted in the generated code, there is a known issue with observation pooling:

```
if (poolingRate != 1)
{
    throw new NotImplementedException("Pooling is currently broken due to observation size inconsistencies. Use poolingRate = 1 for now.");
}
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:154-157]()

This limitation is only enforced in generated environments. Manual implementations like BallBalance successfully use pooling rates greater than 1, suggesting the issue is specific to the source generator's state size calculation or observation collection logic.

For production use, verify pooling behavior with your specific environment configuration or use manual implementation as demonstrated in the BallBalance example.

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-42](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:13]()

---

# Page: Environment Development

# Environment Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix.Toolkit/EnvironmentInfo.cs](src/RLMatrix.Toolkit/EnvironmentInfo.cs)
- [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj](src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj)
- [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs](src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)

</details>



This document provides an overview of the two approaches available for creating reinforcement learning environments in RLMatrix: **attribute-based source generation** and **manual interface implementation**. 

The source generation approach (RLMatrix.Toolkit) uses C# attributes and compile-time code generation to minimize boilerplate code, allowing you to focus on domain logic. The manual implementation approach provides full control by directly implementing the environment interfaces.

For detailed information about the environment interfaces themselves, see [Environments and Interfaces](#2.2). For training with these environments, see [Training Modes](#4).

---

## Overview of the Two Approaches

RLMatrix supports two distinct pathways for environment development:

| Approach | Best For | Key Benefit | Tradeoff |
|----------|----------|-------------|----------|
| **Source Generation** | Most use cases, especially game engine integration | Minimal boilerplate, focus on domain logic | Requires RLMatrix.Toolkit package, less control over generated code |
| **Manual Implementation** | Custom requirements, non-standard environments | Full control over implementation details | More boilerplate, must handle pooling and episode lifecycle manually |

Both approaches ultimately produce classes that implement either `IEnvironmentAsync<float[]>` (discrete actions) or `IContinuousEnvironmentAsync<float[]>` (continuous or mixed actions). The key difference is how the implementation code is authored.

**Sources:** [README.md:23-35](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:1-523]()

---

## Source Generation Approach

### How It Works

The source generation approach uses the **RLMatrix.Toolkit** package, which contains an `IIncrementalGenerator` implementation called `RLMatrixSourceGenerator`. At compile time, this generator:

1. Scans your project for classes marked with `[RLMatrixEnvironment]`
2. Extracts methods marked with specific attributes (observations, actions, rewards, done, reset)
3. Generates a partial class that implements the environment interface
4. Handles observation pooling, episode lifecycle, and state management automatically

```mermaid
graph TB
    UserClass["User Partial Class<br/>(with attributes)"]
    Generator["RLMatrixSourceGenerator<br/>(IIncrementalGenerator)"]
    GenClass["Generated Partial Class<br/>(implements interface)"]
    Roslyn["Roslyn Compiler"]
    FinalClass["Complete Environment Class<br/>(IEnvironmentAsync or IContinuousEnvironmentAsync)"]
    
    UserClass --> Roslyn
    Roslyn --> Generator
    Generator --> GenClass
    GenClass --> Roslyn
    UserClass --> FinalClass
    GenClass --> FinalClass
    
    linkStyle default stroke-width:2px
```

**Diagram: Source Generation Compilation Flow**

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:15-33]()

### Key Attributes

The source generator recognizes these attributes (automatically generated and available after adding RLMatrix.Toolkit):

| Attribute | Purpose | Method Signature |
|-----------|---------|------------------|
| `[RLMatrixEnvironment]` | Marks the class as an environment | Applied to class declaration |
| `[RLMatrixObservation]` | Marks methods that return observations | `float MethodName()` or `float[] MethodName()` |
| `[RLMatrixActionDiscrete(int size)]` | Marks discrete action handler | `void MethodName(int actionId)` |
| `[RLMatrixActionContinuous(float min, float max)]` | Marks continuous action handler | `void MethodName(float actionValue)` |
| `[RLMatrixReward]` | Marks methods that compute rewards | `float MethodName()` |
| `[RLMatrixDone]` | Marks the episode termination check | `bool MethodName()` |
| `[RLMatrixReset]` | Marks the environment reset logic | `void MethodName()` |

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:43-48](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:84-105]()

### Generated Code Structure

The generator produces a partial class implementing the appropriate interface. Here's what gets generated:

```mermaid
classDiagram
    class IEnvironmentAsync~float[]~ {
        <<interface>>
        +OneOf~int, (int, int)~ stateSize
        +int[] actionSize
        +GetCurrentState() Task~float[]~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class GeneratedPartialClass {
        -int _poolingRate
        -RLMatrixPoolingHelper _poolingHelper
        -List~IRLMatrixExtraObservationSource~ _extraObservationSources
        -int _stepsSoft
        -int _stepsHard
        -int _maxStepsHard
        -int _maxStepsSoft
        -bool _rlMatrixEpisodeTerminated
        +RLInit(poolingRate, maxStepsHard, maxStepsSoft) ClassName
        +GetCurrentState() Task~float[]~
        +Step(actions) Task~(float, bool)~
        +Reset() Task
        +GhostStep() void
        -_GetAllObservations() float[]
        -_GetBaseObservations() float[]
    }
    
    class UserPartialClass {
        +GetObservation1() float
        +GetObservation2() float[]
        +HandleAction1(int) void
        +ComputeReward1() float
        +IsEpisodeDone() bool
        +ResetEnvironment() void
    }
    
    IEnvironmentAsync~float[]~ <|.. GeneratedPartialClass
    GeneratedPartialClass .. UserPartialClass : combined into
```

**Diagram: Generated Class Structure**

The generated class includes:
- **State management**: Automatic calculation of state size based on observations
- **Action dispatching**: Methods that route actions to user-defined handlers
- **Observation pooling**: Integration with `RLMatrixPoolingHelper` for temporal windows
- **Episode lifecycle**: Hard and soft episode termination logic
- **Ghost steps**: For environments that need multiple simulation steps per RL step

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:113-287](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:136-150]()

### Example: Minimal Source-Generated Environment

```csharp
// User writes only this:
[RLMatrixEnvironment]
public partial class MyEnvironment
{
    private float position = 0f;
    
    [RLMatrixObservation]
    public float GetPosition() => position;
    
    [RLMatrixActionDiscrete(2)]
    public void Move(int direction) => position += direction == 0 ? -1f : 1f;
    
    [RLMatrixReward]
    public float GetReward() => -Math.Abs(position);
    
    [RLMatrixDone]
    public bool IsDone() => Math.Abs(position) > 10f;
    
    [RLMatrixReset]
    public void ResetPosition() => position = 0f;
}

// Generator produces the rest automatically
```

**Sources:** [README.md:26](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:35-82]()

---

## Manual Implementation Approach

### When to Use Manual Implementation

Consider manual implementation when:
- You need precise control over state representation
- Your environment has non-standard requirements
- You're integrating with existing code that doesn't fit the attribute model
- You need to optimize specific performance bottlenecks
- You're implementing a research environment with custom episode mechanics

### Core Interfaces

Manual implementation requires implementing one of two interfaces:

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +OneOf~int, (int, int)~ stateSize
        +int[] actionSize
        +GetCurrentState() Task~TState~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class IContinuousEnvironmentAsync~TState~ {
        <<interface>>
        +OneOf~int, (int, int)~ StateSize
        +int[] DiscreteActionSize
        +(float min, float max)[] ContinuousActionBounds
        +GetCurrentState() Task~TState~
        +Step(int[] discrete, float[] continuous) Task~(float, bool)~
        +Reset() Task
    }
    
    class MyDiscreteEnvironment {
        +stateSize OneOf~int, (int, int)~
        +actionSize int[]
        +GetCurrentState() Task~float[]~
        +Step(int[] actions) Task~(float, bool)~
        +Reset() Task
    }
    
    class MyContinuousEnvironment {
        +StateSize OneOf~int, (int, int)~
        +DiscreteActionSize int[]
        +ContinuousActionBounds (float, float)[]
        +GetCurrentState() Task~float[]~
        +Step(int[], float[]) Task~(float, bool)~
        +Reset() Task
    }
    
    IEnvironmentAsync~TState~ <|.. MyDiscreteEnvironment
    IContinuousEnvironmentAsync~TState~ <|.. MyContinuousEnvironment
```

**Diagram: Manual Implementation Interface Hierarchy**

**Sources:** [src/RLMatrix.Server/README.md:40-88](), [src/RLMatrix/Agents/Common/Transition.cs:11-28]()

### Required Responsibilities

When implementing manually, you must handle:

1. **State Management**: 
   - Define `stateSize` (discrete) or `StateSize` (continuous)
   - Return correctly-sized state arrays from `GetCurrentState()`

2. **Action Management**:
   - Define `actionSize` array (discrete) or `DiscreteActionSize` + `ContinuousActionBounds` (continuous)
   - Process actions in `Step()` method

3. **Episode Lifecycle**:
   - Track episode termination
   - Return appropriate done flag from `Step()`
   - Implement `Reset()` to restart episodes

4. **Reward Computation**:
   - Calculate and return reward from `Step()`

5. **Optional: Observation Pooling**:
   - Manually integrate `RLMatrixPoolingHelper` if needed
   - Handle temporal observation windows

**Sources:** [src/RLMatrix.Server/README.md:40-88]()

---

## Comparison: Source Generation vs Manual Implementation

### Code Comparison

Here's the same environment implemented both ways:

**Source Generation Approach:**
```csharp
[RLMatrixEnvironment]
public partial class CartPoleGen
{
    private float position, velocity, angle, angularVelocity;
    
    [RLMatrixObservation]
    public float[] GetState() => new[] { position, velocity, angle, angularVelocity };
    
    [RLMatrixActionDiscrete(2)]
    public void ApplyForce(int direction) { /* physics update */ }
    
    [RLMatrixReward]
    public float GetReward() => angle < 0.2f ? 1f : 0f;
    
    [RLMatrixDone]
    public bool IsDone() => Math.Abs(angle) > 0.5f;
    
    [RLMatrixReset]
    public void ResetState() { position = velocity = angle = angularVelocity = 0f; }
}
```

**Manual Implementation:**
```csharp
public class CartPoleManual : IEnvironmentAsync<float[]>
{
    private float position, velocity, angle, angularVelocity;
    
    public OneOf<int, (int, int)> stateSize { get; set; } = 4;
    public int[] actionSize { get; set; } = new[] { 2 };
    
    public Task<float[]> GetCurrentState()
    {
        return Task.FromResult(new[] { position, velocity, angle, angularVelocity });
    }
    
    public Task<(float, bool)> Step(int[] actions)
    {
        // Apply force based on actions[0]
        // Update physics
        float reward = Math.Abs(angle) < 0.2f ? 1f : 0f;
        bool done = Math.Abs(angle) > 0.5f;
        return Task.FromResult((reward, done));
    }
    
    public Task Reset()
    {
        position = velocity = angle = angularVelocity = 0f;
        return Task.CompletedTask;
    }
}
```

### Feature Matrix

| Feature | Source Generation | Manual Implementation |
|---------|-------------------|----------------------|
| Lines of Code | ~20-30 typical | ~50-100 typical |
| Observation Pooling | Automatic via `RLInit()` | Manual `RLMatrixPoolingHelper` integration |
| Episode Management | Automatic (hard/soft termination) | Manual tracking required |
| Multi-head Actions | Automatic dispatch | Manual routing required |
| Custom State Types | Limited (float[] only) | Full flexibility |
| Debugging | Generated code in IDE | Direct source |
| Performance Overhead | Minimal (method calls) | None |

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:188-223]()

---

## Integration with RLMatrix Components

Both approaches produce environments that integrate seamlessly with the training system:

```mermaid
graph LR
    UserEnv["User Environment<br/>(Source Gen or Manual)"]
    Interface["IEnvironmentAsync or<br/>IContinuousEnvironmentAsync"]
    RolloutAgent["LocalDiscreteRolloutAgent or<br/>LocalContinuousRolloutAgent"]
    PPOAgent["LocalDiscretePPOAgent or<br/>LocalContinuousPPOAgent"]
    NeuralNet["TorchSharp Neural Networks"]
    
    UserEnv --> Interface
    Interface --> RolloutAgent
    RolloutAgent --> PPOAgent
    PPOAgent --> NeuralNet
    
    linkStyle default stroke-width:2px
```

**Diagram: Environment Integration Flow**

The environment interface serves as the contract between user code and the RL agent system. Regardless of implementation approach, the environment must:

1. Provide state observations when requested via `GetCurrentState()`
2. Execute actions and return rewards via `Step()`
3. Reset to initial conditions via `Reset()`
4. Declare state and action dimensions via properties

**Sources:** [README.md:91-101](), [src/RLMatrix/Agents/Common/Transition.cs:11-40]()

---

## Observation Pooling Support

Both approaches support **observation pooling**, which creates temporal observation windows by concatenating multiple consecutive observations. This is useful for:
- Partially observable environments
- Problems requiring velocity/acceleration information
- Environments where single observations don't capture full state

### Source Generation Pooling

In source-generated environments, pooling is configured in the `RLInit()` method:

```csharp
var env = new MyEnvironment().RLInit(
    poolingRate: 5,           // Pool 5 observations
    maxStepsHard: 1000,       // Hard episode limit
    maxStepsSoft: 200         // Soft episode limit
);
```

The generated code automatically:
- Instantiates `RLMatrixPoolingHelper`
- Buffers observations over multiple steps
- Prepends truncation flags to each observation
- Manages `GhostStep()` for intermediate simulation steps

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:236-249]()

### Manual Pooling Integration

Manual implementations must integrate `RLMatrixPoolingHelper` directly:

```csharp
private RLMatrixPoolingHelper _poolingHelper;

public void Initialize(int poolingRate)
{
    _poolingHelper = new RLMatrixPoolingHelper(
        poolingRate, 
        actionSize.Length, 
        GetRawObservations
    );
}

public Task<float[]> GetCurrentState()
{
    return Task.FromResult(_poolingHelper.GetPooledObservations());
}
```

For details on observation pooling mechanics, see [Observation Pooling](#2.4).

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:138-139](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:163-168]()

---

## Extra Observation Sources

Both approaches support **extra observation sources** via the `IRLMatrixExtraObservationSource` interface, which allows modular observation injection:

```mermaid
classDiagram
    class IRLMatrixExtraObservationSource {
        <<interface>>
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class TimeObservationSource {
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class PositionalObservationSource {
        +GetObservationSize() int
        +GetObservations() float[]
    }
    
    class Environment {
        -List~IRLMatrixExtraObservationSource~ _extraObservationSources
        -_GetAllObservations() float[]
    }
    
    IRLMatrixExtraObservationSource <|.. TimeObservationSource
    IRLMatrixExtraObservationSource <|.. PositionalObservationSource
    Environment o-- IRLMatrixExtraObservationSource
```

**Diagram: Extra Observation Source Pattern**

Extra observation sources enable:
- Modular observation composition
- Reusable observation components across environments
- Easy addition/removal of observation features without modifying core environment logic

Example usage:
```csharp
var timeSource = new TimeObservationSource();
var extraSources = new List<IRLMatrixExtraObservationSource> { timeSource };

var env = new MyEnvironment().RLInit(
    poolingRate: 1,
    maxStepsHard: 1000,
    maxStepsSoft: 100,
    extraObservationSources: extraSources
);
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:140-141](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:162](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:251-256]()

---

## Choosing Your Approach

Use this decision tree to select the appropriate approach:

```mermaid
graph TD
    Start["Need to create<br/>RL environment?"]
    GameEngine{"Integrating with<br/>game engine?"}
    SourceGenOK{"Standard discrete/continuous<br/>actions sufficient?"}
    CustomState{"Need custom<br/>state types?"}
    UseSourceGen["Use Source Generation<br/>(RLMatrix.Toolkit)"]
    UseManual["Use Manual<br/>Implementation"]
    
    Start --> GameEngine
    GameEngine -->|Yes| SourceGenOK
    GameEngine -->|No| CustomState
    SourceGenOK -->|Yes| UseSourceGen
    SourceGenOK -->|No| UseManual
    CustomState -->|Yes| UseManual
    CustomState -->|No| UseSourceGen
    
    linkStyle default stroke-width:2px
```

**Diagram: Environment Approach Decision Tree**

**General recommendation:** Start with source generation unless you have specific requirements that necessitate manual implementation. The source generator handles most common patterns and significantly reduces development time.

**Sources:** [README.md:26](), [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj:1-36]()

---

## Next Steps

- For detailed source generator usage including all attributes and advanced features, see [Using the Source Generator](#3.1)
- For manual implementation examples and best practices, see [Manual Environment Implementation](#3.2)
- For action space configuration (discrete, continuous, multi-head), see [Action Spaces](#3.3)
- For training your environment, see [Training Modes](#4)

**Sources:** [README.md:17-46](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:1-523]()

---

# Page: Using the Source Generator

# Using the Source Generator

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Toolkit/EnvironmentInfo.cs](src/RLMatrix.Toolkit/EnvironmentInfo.cs)
- [src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj](src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj)
- [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs](src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs)

</details>



## Purpose and Scope

This page explains how to use the RLMatrix.Toolkit source generator to create reinforcement learning environments through compile-time code generation. The source generator allows you to define environments by annotating methods with attributes, eliminating the need to manually implement the `IEnvironmentAsync` or `IContinuousEnvironmentAsync` interfaces. 

For information about manually implementing these interfaces without the source generator, see [Manual Environment Implementation](#3.2). For details on action space configuration, see [Action Spaces](#3.3). For information on observation pooling functionality that the generator automatically integrates, see [Observation Pooling](#2.4).

---

## Source Generation Overview

The RLMatrix.Toolkit package provides `RLMatrixSourceGenerator`, an incremental source generator that implements `IIncrementalGenerator` from Roslyn. During compilation, it scans for partial classes marked with the `[RLMatrixEnvironment]` attribute and generates the complementary partial class that implements the required RL environment interface.

```mermaid
graph TB
    UserClass["User Partial Class<br/>(with attributes)"]
    Compiler["Roslyn Compiler"]
    Generator["RLMatrixSourceGenerator<br/>IIncrementalGenerator"]
    GenClass["Generated Partial Class<br/>(environment implementation)"]
    CompiledClass["Compiled Complete Class<br/>(implements IEnvironmentAsync)"]
    
    UserClass -->|"Build Project"| Compiler
    Compiler -->|"Invoke"| Generator
    Generator -->|"Scan for<br/>RLMatrixEnvironmentAttribute"| Generator
    Generator -->|"Extract metadata:<br/>observations, actions,<br/>rewards, done, reset"| Generator
    Generator -->|"Generate"| GenClass
    UserClass -->|"Merged"| CompiledClass
    GenClass -->|"Merged"| CompiledClass
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:13-33]()

---

## Required Attributes

The source generator recognizes six core attributes that define your environment's behavior. All user-defined methods must match specific signatures for the generator to function correctly.

### Core Attribute Set

| Attribute | Required | Applied To | Purpose |
|-----------|----------|------------|---------|
| `[RLMatrixEnvironment]` | Yes | Class | Marks the partial class for code generation |
| `[RLMatrixObservation]` | Yes (≥1) | Methods | Defines state observation sources |
| `[RLMatrixActionDiscrete]` | Conditional* | Methods | Defines discrete action handlers |
| `[RLMatrixActionContinuous]` | Conditional* | Methods | Defines continuous action handlers |
| `[RLMatrixReward]` | No | Methods | Defines reward calculation sources |
| `[RLMatrixDone]` | Yes | Method | Defines episode termination condition |
| `[RLMatrixReset]` | Yes | Method | Defines environment reset logic |

*At least one action attribute (`RLMatrixActionDiscrete` or `RLMatrixActionContinuous`) must be present.

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:43-48]()

---

## Environment Class Structure

Your environment must be declared as a `partial` class and marked with `[RLMatrixEnvironment]`. The generator will create the other half of the partial class containing the RL interface implementation.

```mermaid
graph LR
    subgraph "Your Code"
        UserPartial["partial class MyEnv<br/>[RLMatrixEnvironment]<br/>observation methods<br/>action methods<br/>reward methods<br/>done method<br/>reset method"]
    end
    
    subgraph "Generated Code"
        GenPartial["partial class MyEnv<br/>: IEnvironmentAsync<br/>RLInit()<br/>GetCurrentState()<br/>Step()<br/>Reset()<br/>GhostStep()<br/>private helpers"]
    end
    
    subgraph "Runtime"
        CompleteClass["Complete MyEnv Class<br/>(both partials merged)<br/>Ready for agent training"]
    end
    
    UserPartial -.->|"Compilation"| CompleteClass
    GenPartial -.->|"Compilation"| CompleteClass
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:136-286]()

---

## Observation Methods

Methods marked with `[RLMatrixObservation]` provide the agent's state observations. The generator supports two return types:

### Single Value Observations

Return a single `float` for scalar observations:

```csharp
[RLMatrixObservation]
private float GetVelocity()
{
    return currentVelocity;
}
```

The generator detects scalar returns by checking `m.ReturnType.SpecialType == SpecialType.System_Single` at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:69]().

### Array Observations

Return `float[]` for multi-dimensional observations:

```csharp
[RLMatrixObservation]
private float[] GetPosition()
{
    return new float[] { x, y, z };
}
```

### Generated Observation Collection

The generator creates a `_GetBaseObservations()` method that aggregates all observation methods:

```mermaid
graph TB
    GetBaseObs["_GetBaseObservations()"]
    ObsList["List&lt;float&gt; observations"]
    Obs1["GetVelocity()"]
    Obs2["GetPosition()"]
    Obs3["GetRotation()"]
    Result["return observations.ToArray()"]
    
    GetBaseObs --> ObsList
    ObsList -->|"Add(single)"| Obs1
    ObsList -->|"AddRange(array)"| Obs2
    ObsList -->|"AddRange(array)"| Obs3
    ObsList --> Result
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:66-70](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:444-455]()

---

## Discrete Action Methods

Methods marked with `[RLMatrixActionDiscrete(size)]` handle discrete action space dimensions. Each method receives an integer action ID from the agent.

### Attribute Syntax

```csharp
[RLMatrixActionDiscrete(4)]  // Action space size: 0, 1, 2, 3
private void MoveDirection(int actionId)
{
    switch (actionId)
    {
        case 0: MoveForward(); break;
        case 1: MoveBackward(); break;
        case 2: MoveLeft(); break;
        case 3: MoveRight(); break;
    }
}
```

The size parameter defines the action space cardinality. The generator extracts this value at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:54-57]().

### Action Capping

The generated `Step` method automatically caps action values to prevent out-of-range errors:

```csharp
int cappedAction = Math.Min(actionsIds[i], _actionMethodsWithCaps[i].maxValue - 1);
```

This occurs at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:360]() for discrete environments.

### Multi-Head Discrete Actions

Multiple `[RLMatrixActionDiscrete]` methods create a multi-head discrete action space:

```csharp
[RLMatrixActionDiscrete(4)]
private void MoveAction(int actionId) { /* ... */ }

[RLMatrixActionDiscrete(3)]
private void JumpAction(int actionId) { /* ... */ }

[RLMatrixActionDiscrete(2)]
private void AttackAction(int actionId) { /* ... */ }
```

The generator creates an `actionSize` property: `new int[] { 4, 3, 2 }`.

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:43-57](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:289-296](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:349-377]()

---

## Continuous Action Methods

Methods marked with `[RLMatrixActionContinuous(min, max)]` handle continuous action space dimensions. Each method receives a float value bounded by the specified range.

### Attribute Syntax

```csharp
[RLMatrixActionContinuous(-1f, 1f)]
private void ApplyForce(float force)
{
    rigidbody.AddForce(force * forceMultiplier);
}

[RLMatrixActionContinuous(0f, 10f)]
private void SetSpeed(float speed)
{
    targetSpeed = speed;
}
```

The generator extracts min/max bounds at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:59-64]().

### Mixed Discrete and Continuous Actions

A continuous environment can include both discrete and continuous action methods:

```csharp
[RLMatrixActionDiscrete(4)]
private void SelectGear(int gearId) { /* ... */ }

[RLMatrixActionContinuous(-1f, 1f)]
private void Steering(float angle) { /* ... */ }

[RLMatrixActionContinuous(0f, 1f)]
private void Throttle(float power) { /* ... */ }
```

The generator creates properties for both action types at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:299-312]().

### Generated Step Method for Continuous Environments

The generator produces a `Step(int[] discreteActions, float[] continuousActions)` method that invokes all action handlers sequentially:

```mermaid
graph TB
    StepCall["Step(discreteActions, continuousActions)"]
    DiscreteLoop["for each discrete action method"]
    ContinuousLoop["for each continuous action method"]
    Reward["Calculate reward sum"]
    Pooling["Update pooling helper"]
    Return["Return (reward, isDone)"]
    
    StepCall --> DiscreteLoop
    DiscreteLoop --> ContinuousLoop
    ContinuousLoop --> Reward
    Reward --> Pooling
    Pooling --> Return
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:45](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:59-64](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:380-415]()

---

## Reward Methods

Methods marked with `[RLMatrixReward]` contribute to the reward calculation. The generator automatically sums all reward method return values.

### Multiple Reward Sources

```csharp
[RLMatrixReward]
private float DistanceReward()
{
    return -Vector3.Distance(transform.position, target.position) * 0.01f;
}

[RLMatrixReward]
private float SurvivalReward()
{
    return 0.1f;
}

[RLMatrixReward]
private float VelocityPenalty()
{
    return -currentVelocity * 0.001f;
}
```

### Generated Reward Calculation

The generator creates a reward summation expression:

```csharp
float stepReward = DistanceReward() + SurvivalReward() + VelocityPenalty();
```

This occurs at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:120](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:350](), and [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:382]().

### No Reward Methods

If no `[RLMatrixReward]` methods are defined, the generator uses `0f` as the default reward.

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:46](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:78](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:120]()

---

## Done Method

The method marked with `[RLMatrixDone]` determines when an episode terminates. This attribute is **required** and must be applied to exactly one method.

### Signature

```csharp
[RLMatrixDone]
private bool IsEpisodeComplete()
{
    return health <= 0 || reachedGoal || fallOffPlatform;
}
```

The method must:
- Return `bool`
- Take no parameters
- Be accessible from the generated partial class

### Hard vs Soft Termination

The generated code distinguishes between "hard done" (user-defined termination) and "soft done" (step limit reached):

```mermaid
graph TB
    HardDone["_IsHardDone()"]
    SoftDone["_IsSoftDone()"]
    UserDone["User's [RLMatrixDone] method"]
    HardSteps["_stepsHard >= _maxStepsHard"]
    SoftSteps["_stepsSoft >= _maxStepsSoft"]
    
    HardDone -->|"OR"| UserDone
    HardDone -->|"OR"| HardSteps
    SoftDone --> SoftSteps
```

Hard termination triggers a full `Reset()`, while soft termination only resets the soft step counter. This is implemented at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:226-234]().

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:47](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:79](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:226-234]()

---

## Reset Method

The method marked with `[RLMatrixReset]` resets the environment to an initial state. This attribute is **required** and must be applied to exactly one method.

### Signature

```csharp
[RLMatrixReset]
private void ResetEnvironment()
{
    health = maxHealth;
    position = startPosition;
    velocity = Vector3.zero;
    reachedGoal = false;
}
```

The method must:
- Return `void`
- Take no parameters
- Fully reset the environment state

### Generated Reset Flow

The generator creates a `Reset()` method that orchestrates the reset process:

```mermaid
graph TB
    Reset["public Task Reset()"]
    ZeroSteps["Reset _stepsSoft and _stepsHard to 0"]
    UserReset["Call user's reset method"]
    ZeroFlags["Set _rlMatrixEpisodeTerminated<br/>and _rlMatrixEpisodeTruncated to false"]
    PoolReset["_poolingHelper.HardReset()"]
    Validate["Check if done flag still raised"]
    Exception["Throw exception if still done"]
    
    Reset --> ZeroSteps
    ZeroSteps --> UserReset
    UserReset --> ZeroFlags
    ZeroFlags --> PoolReset
    PoolReset --> Validate
    Validate -->|"Still done"| Exception
    Validate -->|"Properly reset"| Return["return Task.CompletedTask"]
```

The validation check at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:216-219]() ensures your reset method properly clears the done condition.

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:48](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:80](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:207-222]()

---

## Generated Code Structure

The source generator produces a partial class implementing either `IEnvironmentAsync<float[]>` or `IContinuousEnvironmentAsync<float[]>`.

### Key Generated Members

| Member | Type | Purpose |
|--------|------|---------|
| `RLInit(...)` | Method | Initializes the environment with pooling and step limits |
| `GetCurrentState()` | Method | Returns the current observation state |
| `Step(...)` | Method | Executes actions and returns reward/done |
| `Reset()` | Method | Resets the environment |
| `GhostStep()` | Method | Replays last action without agent interaction |
| `_poolingHelper` | Field | Manages observation pooling |
| `_actionMethodsWithCaps` | Field | Array of discrete action handlers with size caps |
| `_continuousActionMethods` | Field | Array of continuous action handlers |
| `stateSize` or `StateSize` | Property | Total observation space size |
| `actionSize` or `DiscreteActionSize` | Property | Discrete action space dimensions |
| `ContinuousActionBounds` | Property | Continuous action min/max bounds |

### RLInit Method

The `RLInit` method must be called before using the environment. It configures pooling rate, step limits, and calculates state size:

```csharp
public virtual TEnvironment RLInit(
    int poolingRate = 1, 
    int maxStepsHard = 1000, 
    int maxStepsSoft = 100, 
    List<IRLMatrixExtraObservationSource> extraObservationSources = null)
```

Parameters:
- `poolingRate`: Number of observations to pool (default: 1). **Note:** Currently only 1 is supported due to a known issue at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:154-157]()
- `maxStepsHard`: Maximum steps before forced reset
- `maxStepsSoft`: Maximum steps for truncation
- `extraObservationSources`: Additional observation providers (see [Observation Pooling](#2.4))

The method calculates state size as:
```
StateSize = poolingRate × (1 + baseObservationSize + extraObservationSize)
```

The `+1` accounts for the truncation flag prepended to each pooled observation at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:168]().

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:152-177]()

---

## Compilation Process

The source generator executes as part of the normal build process through Roslyn's incremental generator pipeline.

### Incremental Generation Pipeline

```mermaid
graph TB
    Init["Initialize(context)"]
    PostInit["RegisterPostInitializationOutput<br/>Add RLMatrixAttributes.g.cs<br/>Add RLMatrixPoolingHelper.g.cs<br/>Add IRLMatrixExtraObservationSource.g.cs"]
    Pipeline["SyntaxProvider.ForAttributeWithMetadataName"]
    Predicate["Predicate: is ClassDeclarationSyntax?"]
    Transform["Transform: GetEnvironmentModel()"]
    Filter["Where: model is not null"]
    Output["RegisterSourceOutput<br/>GenerateEnvironmentClass()"]
    
    Init --> PostInit
    PostInit --> Pipeline
    Pipeline --> Predicate
    Predicate -->|"Yes"| Transform
    Predicate -->|"No"| Skip["Skip"]
    Transform --> Filter
    Filter --> Output
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:15-33]()

### GetEnvironmentModel Process

The `GetEnvironmentModel` method extracts metadata from the user's partial class:

```mermaid
graph TB
    Start["GetEnvironmentModel(context)"]
    CheckSymbol["Is INamedTypeSymbol?"]
    Extract["Extract:<br/>- className<br/>- namespaceName"]
    ScanObs["Scan for [RLMatrixObservation] methods"]
    ScanDiscrete["Scan for [RLMatrixActionDiscrete] methods"]
    ScanContinuous["Scan for [RLMatrixActionContinuous] methods"]
    ScanReward["Scan for [RLMatrixReward] methods"]
    ScanDone["Scan for [RLMatrixDone] method"]
    ScanReset["Scan for [RLMatrixReset] method"]
    Validate["Validate: done & reset exist?"]
    BuildModel["Build EnvironmentModel"]
    
    Start --> CheckSymbol
    CheckSymbol -->|"No"| ReturnNull["return null"]
    CheckSymbol -->|"Yes"| Extract
    Extract --> ScanObs
    ScanObs --> ScanDiscrete
    ScanDiscrete --> ScanContinuous
    ScanContinuous --> ScanReward
    ScanReward --> ScanDone
    ScanDone --> ScanReset
    ScanReset --> Validate
    Validate -->|"Missing required"| ReturnNull
    Validate -->|"Valid"| BuildModel
```

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:35-82]()

---

## Example: Complete Environment

Here is a complete example showing all attributes in use:

```csharp
using RLMatrix;
using RLMatrix.Toolkit;

namespace MyGame
{
    [RLMatrixEnvironment]
    public partial class RobotEnv
    {
        private float positionX;
        private float positionY;
        private float velocity;
        private bool crashed;
        private bool reachedGoal;
        private int steps;

        [RLMatrixObservation]
        private float[] GetPosition() => new[] { positionX, positionY };

        [RLMatrixObservation]
        private float GetVelocity() => velocity;

        [RLMatrixActionDiscrete(5)]
        private void Move(int actionId)
        {
            // 0: up, 1: down, 2: left, 3: right, 4: stay
            switch (actionId)
            {
                case 0: positionY += 0.1f; break;
                case 1: positionY -= 0.1f; break;
                case 2: positionX -= 0.1f; break;
                case 3: positionX += 0.1f; break;
            }
        }

        [RLMatrixActionContinuous(-1f, 1f)]
        private void SetVelocity(float v)
        {
            velocity = v;
        }

        [RLMatrixReward]
        private float DistanceReward()
        {
            float distance = Math.Abs(positionX - 10f) + Math.Abs(positionY - 10f);
            return -distance * 0.01f;
        }

        [RLMatrixReward]
        private float StepPenalty() => -0.001f;

        [RLMatrixDone]
        private bool IsTerminated()
        {
            return crashed || reachedGoal;
        }

        [RLMatrixReset]
        private void ResetState()
        {
            positionX = 0f;
            positionY = 0f;
            velocity = 0f;
            crashed = false;
            reachedGoal = false;
            steps = 0;
        }
    }
}
```

### Usage with Agent

```csharp
// Create and initialize environment
var env = new RobotEnv().RLInit(
    poolingRate: 1,
    maxStepsHard: 1000,
    maxStepsSoft: 100
);

// Use with a rollout agent (see Local Training section)
var agent = new LocalContinuousRolloutAgent<float[]>(
    ppoAgent,
    new[] { env },
    myActionAdapter
);
```

**Sources:** Example synthesized from [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:113-287]()

---

## Troubleshooting

### Generator Not Running

**Symptom:** No generated code appears, compile errors about missing interface implementation.

**Solutions:**
1. Ensure `RLMatrix.Toolkit` package is referenced in your project
2. Clean and rebuild the solution
3. Check that your class is marked `partial`
4. Verify the `[RLMatrixEnvironment]` attribute is present
5. Check Visual Studio's Error List for generator diagnostics

### Missing Attributes Error

**Symptom:** Compiler cannot find `RLMatrixEnvironmentAttribute` or related attributes.

**Solution:** The generator automatically creates these attributes during post-initialization at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:17-22](). If they're missing, ensure the toolkit package is properly referenced and the build is clean.

### Invalid Method Signatures

**Symptom:** Generated code doesn't compile, or methods aren't being detected.

**Solutions:**
- Observation methods must return `float` or `float[]`
- Discrete action methods must accept `int` parameter
- Continuous action methods must accept `float` parameter
- Done method must return `bool` and take no parameters
- Reset method must return `void` and take no parameters
- All methods must be accessible from the generated partial class (typically `private` or `public`)

### Pooling Rate Error

**Symptom:** Exception thrown about pooling inconsistencies.

**Solution:** Currently, only `poolingRate = 1` is supported due to a known issue at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:154-157](). Use the default value.

### Done Flag Still Raised After Reset

**Symptom:** Exception "Done flag still raised after reset - did you intend to reset?"

**Solution:** Your `[RLMatrixReset]` method is not properly clearing the condition checked by your `[RLMatrixDone]` method. Review both methods to ensure reset fully initializes state. This validation occurs at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:216-219]().

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:154-157](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:216-219]()

---

## Advanced: Generated Code Inspection

To view the generated source code:

1. In Visual Studio, navigate to the project in Solution Explorer
2. Expand the project node, then expand "Dependencies" → "Analyzers" → "RLMatrix.Toolkit"
3. Locate files like `YourClassName.g.cs`

Alternatively, generated files are placed in `obj/Debug/netX.X/generated/RLMatrix.Toolkit/RLMatrix.Toolkit.RLMatrixSourceGenerator/` during build.

The generated class name matches your partial class name and resides in the same namespace, implementing either `IEnvironmentAsync<float[]>` (discrete-only) or `IContinuousEnvironmentAsync<float[]>` (continuous or mixed action spaces). This determination is made at [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:81]() and [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:115]().

**Sources:** [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:107-111](), [src/RLMatrix.Toolkit/RLMatrixSourceGenerator.cs:113-287]()

---

# Page: Manual Environment Implementation

# Manual Environment Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)

</details>



## Purpose and Scope

This document describes how to manually implement RL environments by directly implementing the `IEnvironmentAsync<TState>` or `IContinuousEnvironmentAsync` interfaces without using the RLMatrix.Toolkit source generator. This approach provides maximum flexibility and control over environment behavior at the cost of additional boilerplate code.

For information about the attribute-based approach using automatic code generation, see [Using the Source Generator](#3.1). For general environment concepts and the episode lifecycle, see [Environments and Interfaces](#2.2).

## When to Use Manual Implementation

Manual implementation is appropriate when:

| Scenario | Rationale |
|----------|-----------|
| Complex initialization logic | Source generator cannot handle intricate setup sequences |
| Dynamic action spaces | Action counts that change during runtime |
| Custom observation pooling | Need control beyond `RLMatrixPoolingHelper` |
| Integration with external systems | Game engines, physics simulators, or legacy systems |
| Debugging and learning | Understanding the full environment contract |

## Core Environment Interfaces

### IEnvironmentAsync<TState> (Discrete Actions)

The `IEnvironmentAsync<TState>` interface is used for environments with discrete action spaces. The type parameter `TState` can be `float[]` for vector observations or `float[,]` for 2D grid observations.

**Interface Contract Diagram**

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +List~List~Func~ValueTask~~~ myHeads
        +Func~ValueTask~ resetProvider
        +Func~ValueTask~TState~~ observationProvider
        +Func~ValueTask~bool~~ isDoneProvider
        +OneOf~int, (int,int)~ stateSize
        +int[] actionSize
        +Task~TState~ GetCurrentState()
        +Task Reset()
        +Task~(float,bool)~ Step(int[] actionsIds)
    }
    
    class UserEnvironment {
        +List~List~Func~ValueTask~~~ myHeads
        +Func~ValueTask~ resetProvider
        +Func~ValueTask~TState~~ observationProvider
        +Func~ValueTask~bool~~ isDoneProvider
        +float rewardRepository
        +AddReward(float reward)
        +Task Initialise()
    }
    
    IEnvironmentAsync~TState~ <|.. UserEnvironment : implements
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-100]()

### IContinuousEnvironmentAsync (Mixed Action Spaces)

The `IContinuousEnvironmentAsync` interface extends `IEnvironmentAsync<TState>` to support continuous actions alongside discrete actions, enabling hybrid action spaces.

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +Task~TState~ GetCurrentState()
        +Task Reset()
        +Task~(float,bool)~ Step(int[] actionsIds)
    }
    
    class IContinuousEnvironmentAsync~TState~ {
        <<interface>>
        +Task~(float,bool)~ Step(int[] discreteActions, float[] continuousActions)
        +(float min, float max)[] ContinuousActionBounds
    }
    
    IEnvironmentAsync~TState~ <|-- IContinuousEnvironmentAsync~TState~ : extends
```

**Sources:** [README.md:25-31](), [src/RLMatrix.Server/README.md:18]()

## Required Properties and Methods

### Property Requirements

| Property | Type | Purpose |
|----------|------|---------|
| `myHeads` | `List<List<Func<ValueTask>>>` | Multi-head action structure; each outer list is a head, each inner list contains action functions |
| `resetProvider` | `Func<ValueTask>` | Function that resets environment to initial state |
| `observationProvider` | `Func<ValueTask<TState>>` | Function that returns current observation |
| `isDoneProvider` | `Func<ValueTask<bool>>` | Function that checks if episode is terminated |
| `stateSize` | `OneOf<int, (int, int)>` | Shape of observations: `int` for vectors, `(int, int)` for 2D grids |
| `actionSize` | `int[]` | Array where each element is the number of actions for that head |
| `ContinuousActionBounds` | `(float min, float max)[]` | *(Continuous only)* Min/max bounds for each continuous action dimension |

### Method Requirements

| Method | Signature | Responsibility |
|--------|-----------|----------------|
| `GetCurrentState()` | `Task<TState>` | Return current observation; auto-reset if episode done |
| `Reset()` | `Task` | Reset environment to initial state and call `Initialise()` |
| `Step(int[] actionsIds)` | `Task<(float, bool)>` | Execute discrete actions, return (reward, isDone) |
| `Step(int[], float[])` | `Task<(float, bool)>` | *(Continuous only)* Execute mixed actions, return (reward, isDone) |

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:23-97]()

## Implementation Pattern: Godot Example

The `GodotEnvironmentDiscrete<TState>` class demonstrates a complete manual implementation. The following diagram shows the environment lifecycle and interaction flow:

```mermaid
sequenceDiagram
    participant Agent as "RolloutAgent"
    participant Env as "GodotEnvironmentDiscrete"
    participant User as "User Logic"
    participant Engine as "Godot Engine"
    
    Note over Env: _Ready() called by Godot
    Env->>User: resetProvider()
    User->>Engine: Reset physics/scene
    Env->>Env: Initialise()
    Env->>User: observationProvider()
    User-->>Env: Sample observation
    Env->>Env: Set stateSize from observation shape
    Env->>Env: Set actionSize from myHeads.Count
    
    Note over Agent,Env: Training Loop Begins
    
    Agent->>Env: GetCurrentState()
    Env->>User: isDoneProvider()
    User-->>Env: false
    Env->>User: observationProvider()
    User-->>Env: Current state
    Env-->>Agent: State vector
    
    Agent->>Env: Step(actionsIds)
    loop For each head
        Env->>User: myHeads[i][actionsIds[i]]()
        User->>Engine: Apply action to scene
    end
    
    Env->>User: Read rewardRepository
    Env->>Env: Clear rewardRepository
    Env->>User: isDoneProvider()
    User-->>Env: true (episode done)
    Env->>User: resetProvider()
    Env-->>Agent: (reward, isDone=true)
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:36-97]()

### Key Implementation Details

#### 1. Reward Accumulation Pattern

```mermaid
graph TB
    A["User Logic Calls<br/>AddReward(0.1f)"] --> B["rewardRepository += 0.1f"]
    C["User Logic Calls<br/>AddReward(-0.5f)"] --> B
    D["User Logic Calls<br/>AddReward(1.0f)"] --> B
    B --> E["Step() Method Called"]
    E --> F["Read rewardRepository<br/>Total = 0.6f"]
    F --> G["Clear rewardRepository = 0f"]
    G --> H["Return (0.6f, isDone)"]
```

The `rewardRepository` field accumulates rewards throughout a step. User code calls `AddReward(float reward)` whenever reward-generating events occur. The `Step()` method reads the accumulated value, clears it, and returns it to the agent.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:29-34](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:86-88]()

#### 2. State Size Initialization

The `Initialise()` method probes the observation provider to determine state dimensions:

```mermaid
flowchart TD
    A["Initialise() Called"] --> B{"TState == float[]?"}
    B -->|Yes| C["Call observationProvider()"]
    C --> D["probeObs = result as float[]"]
    D --> E["stateSize = probeObs.Length"]
    
    B -->|No| F{"TState == float[,]?"}
    F -->|Yes| G["Call observationProvider()"]
    G --> H["probeObs = result as float[,]"]
    H --> I["stateSize = (GetLength(0), GetLength(1))"]
    
    F -->|No| J["Unsupported state type"]
    
    E --> K["Set actionSize from myHeads"]
    I --> K
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61]()

#### 3. Auto-Reset in GetCurrentState

The `GetCurrentState()` method automatically triggers a reset if the episode is done:

```mermaid
flowchart LR
    A["GetCurrentState() Called"] --> B["Check isDoneProvider()"]
    B -->|true| C["Call Reset()"]
    C --> D["Call Initialise()"]
    D --> E["Call observationProvider()"]
    B -->|false| E
    E --> F["Return TState"]
```

This pattern ensures the environment is always in a valid state when observations are requested.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-71]()

## Step-by-Step Implementation Guide

### Step 1: Define the Class Structure

Implement the interface and declare required properties. For discrete actions only:

```
public class MyEnvironment : IEnvironmentAsync<float[]>
{
    // Interface properties
    public List<List<Func<ValueTask>>> myHeads { get; set; }
    public Func<ValueTask> resetProvider { get; }
    public Func<ValueTask<float[]>> observationProvider { get; }
    public Func<ValueTask<bool>> isDoneProvider { get; }
    public OneOf<int, (int, int)> stateSize { get; set; }
    public int[] actionSize { get; set; }
    
    // Helper property
    public float rewardRepository = 0f;
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-29]()

### Step 2: Implement Provider Properties

Define the provider functions that encapsulate environment-specific logic:

```mermaid
graph TB
    subgraph "Provider Properties"
        A["resetProvider"] --> A1["Lambda or method<br/>that resets state"]
        B["observationProvider"] --> B1["Lambda or method<br/>that returns TState"]
        C["isDoneProvider"] --> C1["Lambda or method<br/>that checks termination"]
    end
    
    subgraph "Implementation Options"
        D["Direct Lambda<br/>() => ResetLogic()"]
        E["Method Reference<br/>() => MyResetMethod()"]
        F["Property Initializer<br/>get => () => ..."]
    end
    
    A1 --> D
    A1 --> E
    A1 --> F
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:25-27]()

### Step 3: Construct the Action Space (myHeads)

Build the multi-head action structure. Each head represents a separate action dimension:

| Head Index | Actions | Example |
|------------|---------|---------|
| 0 | `[MoveLeft, MoveRight, Stay]` | Horizontal movement (3 actions) |
| 1 | `[Jump, Crouch, Stand]` | Vertical state (3 actions) |
| 2 | `[Attack, Defend, Idle]` | Combat action (3 actions) |

**Implementation Pattern:**

```
myHeads = new List<List<Func<ValueTask>>>
{
    // Head 0: Movement actions
    new List<Func<ValueTask>>
    {
        async () => { /* MoveLeft logic */ },
        async () => { /* MoveRight logic */ },
        async () => { /* Stay logic */ }
    },
    // Head 1: Vertical actions
    new List<Func<ValueTask>>
    {
        async () => { /* Jump logic */ },
        async () => { /* Crouch logic */ },
        async () => { /* Stand logic */ }
    }
};
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:24]()

### Step 4: Implement Required Methods

#### GetCurrentState() Implementation

```mermaid
flowchart TD
    A["GetCurrentState()"] --> B["await isDoneProvider()"]
    B --> C{Done?}
    C -->|Yes| D["await Reset()"]
    D --> E["await observationProvider()"]
    C -->|No| E
    E --> F["return TState"]
```

#### Reset() Implementation

```mermaid
flowchart TD
    A["Reset()"] --> B["await resetProvider()"]
    B --> C["await Initialise()"]
    C --> D["Probe observation shape"]
    D --> E["Set stateSize"]
    E --> F["Set actionSize"]
```

#### Step() Implementation

```mermaid
flowchart TD
    A["Step(int[] actionsIds)"] --> B["For i in actionsIds"]
    B --> C["await myHeads[i][actionsIds[i]]()"]
    C --> D["Read rewardRepository"]
    D --> E["Clear rewardRepository"]
    E --> F["await isDoneProvider()"]
    F --> G{Done?}
    G -->|Yes| H["await Reset()"]
    G -->|No| I["Skip reset"]
    H --> J["return (reward, true)"]
    I --> J
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-97]()

### Step 5: Implement Initialise() Method

The `Initialise()` method probes observation dimensions and configures the environment:

```
public async Task Initialise()
{
    // Set action sizes from myHeads structure
    this.actionSize = new int[myHeads.Count];
    for (int i = 0; i < myHeads.Count; i++)
    {
        this.actionSize[i] = myHeads[i].Count;
    }

    // Probe observation to determine state size
    if (typeof(TState) == typeof(float[]))
    {
        var probeObs = await observationProvider() as float[];
        stateSize = probeObs.Length;
    }
    else if (typeof(TState) == typeof(float[,]))
    {
        var probeObs = await observationProvider() as float[,];
        stateSize = (probeObs.GetLength(0), probeObs.GetLength(1));
    }
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61]()

## Complete Implementation Example

The following diagram shows how all components interact in the Godot implementation:

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +GetCurrentState() Task~TState~
        +Reset() Task
        +Step(int[]) Task~float,bool~
    }
    
    class GodotEnvironmentDiscrete~TState~ {
        +List~List~Func~ValueTask~~~ myHeads
        +Func~ValueTask~ resetProvider
        +Func~ValueTask~TState~~ observationProvider
        +Func~ValueTask~bool~~ isDoneProvider
        +float rewardRepository
        +AddReward(float)
        +Initialise() Task
        +_Ready() override
    }
    
    class BallBalanceEnv {
        +RigidBody3D ball
        +RigidBody3D head
        +RLMatrixPoolingHelper poolingHelper
        +OnBallFell()
        +ResetEnvironment()
        +GetObservations()
        +CheckIfDone()
        +ActionRotateLeft()
        +ActionRotateRight()
        +ActionRotateForward()
        +ActionRotateBackward()
    }
    
    class Node3D {
        <<Godot>>
        +_Ready()
        +_Process(double)
        +_PhysicsProcess(double)
    }
    
    IEnvironmentAsync~TState~ <|.. GodotEnvironmentDiscrete~TState~
    GodotEnvironmentDiscrete~TState~ <|-- BallBalanceEnv
    Node3D <|-- GodotEnvironmentDiscrete~TState~
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

## Continuous Action Implementation

For environments requiring continuous actions, implement `IContinuousEnvironmentAsync` and provide the `ContinuousActionBounds` property:

```mermaid
graph TB
    A["IContinuousEnvironmentAsync"] --> B["Additional Property:<br/>ContinuousActionBounds"]
    A --> C["Modified Step Method:<br/>Step(int[], float[])"]
    
    B --> D["Array of (min, max) tuples"]
    D --> E["Example: [(−1.0, 1.0), (0.0, 10.0)]"]
    
    C --> F["discreteActions: int[]<br/>Handled by myHeads"]
    C --> G["continuousActions: float[]<br/>Applied directly to environment"]
    
    F --> H["Execute myHeads[i][discreteActions[i]]()"]
    G --> I["Apply continuous values<br/>to physics/simulation"]
```

**Example continuous bounds configuration:**

| Action Dimension | Min | Max | Purpose |
|------------------|-----|-----|---------|
| 0 | -1.0 | 1.0 | Steering angle (normalized) |
| 1 | 0.0 | 1.0 | Throttle (0-100%) |
| 2 | -10.0 | 10.0 | Torque application |

**Sources:** [README.md:27]()

## Integration with Training Managers

Once implemented, the environment is used by a rollout agent. The training manager collects all environment instances:

```mermaid
graph TB
    A["TrainingManagerBaseDiscrete<br/>(Godot Node)"] --> B["GetAllChildrenOfType<IEnvironmentAsync>()"]
    B --> C["Environment 1"]
    B --> D["Environment 2"]
    B --> E["Environment N"]
    
    A --> F["CreateAgent(environments)"]
    F --> G["LocalDiscreteRolloutAgent"]
    
    G --> H["Manages parallel training"]
    H --> C
    H --> D
    H --> E
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:29-47]()

## Comparison: Manual vs Source Generator

| Aspect | Manual Implementation | Source Generator |
|--------|----------------------|------------------|
| **Boilerplate** | ~100-150 lines of interface code | ~20-30 lines with attributes |
| **Flexibility** | Full control over all logic | Limited to attribute capabilities |
| **Debugging** | Can step through all generated code | Generated code in separate file |
| **Dynamic Actions** | Easy to implement runtime changes | Requires compile-time structure |
| **Learning Curve** | Requires understanding full interface | Simpler attribute-based approach |
| **Integration** | Works with any C# environment | Requires Roslyn compiler support |
| **Observation Pooling** | Manual implementation required | Automatic via `RLMatrixPoolingHelper` |

**Sources:** [README.md:26](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:1-101]()

## Common Implementation Patterns

### Pattern 1: Reward Accumulation

User code calls `AddReward()` multiple times during a simulation step:

```
// In collision handler
if (CollidesWith(goal))
    AddReward(1.0f);

// In physics update
if (IsBalanced())
    AddReward(0.01f);
else
    AddReward(-0.01f);

// Agent calls Step(), which returns accumulated reward
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:31-34]()

### Pattern 2: Provider Lambda Initialization

Providers are typically initialized in the constructor or as property initializers:

```
public Func<ValueTask> resetProvider => async () =>
{
    // Reset simulation state
    await ResetSimulation();
};

public Func<ValueTask<float[]>> observationProvider => async () =>
{
    return await GetObservations();
};
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:25-27]()

### Pattern 3: Multi-Head Action Construction

Build action heads during initialization based on available actions:

```
private void BuildActionSpace()
{
    myHeads = new List<List<Func<ValueTask>>>
    {
        BuildMovementActions(),
        BuildCombatActions(),
        BuildInteractionActions()
    };
}

private List<Func<ValueTask>> BuildMovementActions()
{
    return new List<Func<ValueTask>>
    {
        async () => await MoveForward(),
        async () => await MoveBackward(),
        async () => await TurnLeft(),
        async () => await TurnRight()
    };
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:24]()

## Best Practices

1. **Always clear `rewardRepository` after reading** - Prevents reward accumulation across steps
2. **Probe observations in `Initialise()`** - Ensures `stateSize` matches actual data
3. **Implement auto-reset in `GetCurrentState()`** - Maintains valid state between episodes
4. **Use async/await consistently** - All interface methods return `Task` or `ValueTask`
5. **Validate action indices** - Check `actionsIds` are within bounds before accessing `myHeads`
6. **Handle episode termination in `Step()`** - Call `Reset()` when `isDone` is true

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-97]()

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Agent throws `IndexOutOfRangeException` | `actionSize` doesn't match `myHeads.Count` | Verify `Initialise()` sets `actionSize` correctly |
| Incorrect state shape errors | `stateSize` doesn't match observation dimensions | Probe observation in `Initialise()` |
| Rewards not accumulating | `rewardRepository` cleared too early | Only clear in `Step()` after reading |
| Episode never resets | `isDoneProvider` always returns false | Verify termination conditions |
| Memory leaks with tensors | State objects not disposed | Ensure `TState` uses value types or proper disposal |

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-97]()

---

# Page: Action Spaces

# Action Spaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose and Scope

This document describes the action space configurations supported by RLMatrix, including discrete, continuous, and multi-head action spaces. An action space defines the set of all possible actions that an agent can take in an environment.

For information about defining environments that use these action spaces, see [Manual Environment Implementation](#3.2) and [Using the Source Generator](#3.1). For details on PPO-specific configurations, see [PPO Configuration](#5.2). For DQN-specific configurations, see [DQN Configuration](#6.2).

## Action Space Types

RLMatrix supports three fundamental action space types, which can be combined to create complex multi-head and mixed action configurations:

| Action Space Type | Representation | Algorithm Support | Use Case |
|------------------|----------------|-------------------|----------|
| **Discrete** | `int[]` | DQN, PPO | Categorical choices (e.g., movement directions, button presses) |
| **Continuous** | `float[]` with bounds | PPO only | Real-valued controls (e.g., steering angle, throttle) |
| **Multi-Head Discrete** | `int[]` with multiple elements | DQN, PPO | Multiple independent discrete choices |
| **Mixed** | Both discrete and continuous | PPO only | Hybrid control schemes |

Sources: [README.md:27](), [src/RLMatrix/Agents/Common/Transition.cs:22-24]()

### Action Space Type Hierarchy

```mermaid
graph TB
    ActionSpace["Action Space"]
    
    Discrete["Discrete Action Space<br/>int[] discreteActions"]
    Continuous["Continuous Action Space<br/>float[] continuousActions"]
    
    SingleDiscrete["Single-Head Discrete<br/>int[1]"]
    MultiDiscrete["Multi-Head Discrete<br/>int[N]"]
    
    SingleContinuous["Single Continuous Dimension<br/>(min, max)[1]"]
    MultiContinuous["Multiple Continuous Dimensions<br/>(min, max)[N]"]
    
    Mixed["Mixed Action Space<br/>int[] + float[]"]
    
    ActionSpace --> Discrete
    ActionSpace --> Continuous
    ActionSpace --> Mixed
    
    Discrete --> SingleDiscrete
    Discrete --> MultiDiscrete
    
    Continuous --> SingleContinuous
    Continuous --> MultiContinuous
    
    Mixed --> MultiDiscrete
    Mixed --> MultiContinuous
```

Sources: [src/RLMatrix/Agents/Common/Transition.cs:17-39](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-124]()

## Discrete Action Spaces

Discrete action spaces represent categorical choices where the agent selects from a finite set of options. In RLMatrix, discrete actions are configured using an `int[]` array called `ActionSizes`.

### Single-Head Discrete Actions

A single-head discrete action space has one categorical choice. For example, in CartPole, the agent chooses between moving left (0) or right (1).

**Configuration:**
```csharp
int[] ActionSizes = new int[] { 2 }; // One head with 2 choices
```

**Network Output Shape:** The neural network outputs Q-values or logits with shape `[batch, 1, 2]` where:
- `batch` is the batch size
- `1` is the number of action heads
- `2` is the number of discrete choices per head

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:531]()

### Multi-Head Discrete Actions

Multi-head discrete actions allow the agent to make multiple independent categorical choices simultaneously. Each head can have a different number of choices.

**Configuration Example:**
```csharp
// Three action heads: direction (4 choices), attack (3 choices), special (2 choices)
int[] ActionSizes = new int[] { 4, 3, 2 };
```

**Network Output Shape:** The neural network outputs shape `[batch, 3, 4]` for the example above. Note that RLMatrix assumes all heads have the same size (the first element's size), as shown in the code reshaping logic.

**Action Selection:** The agent selects one action per head, resulting in an action array like `[2, 1, 0]` meaning: direction=2, attack=1, special=0.

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:250](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:531-532]()

### Discrete Action Configuration Flow

```mermaid
graph LR
    User["User Code"]
    Factory["DiscreteQAgentFactory<br/>or PPOAgentFactory"]
    ActionSizes["int[] ActionSizes"]
    Network["Neural Network"]
    QValues["Q-Values Tensor<br/>[batch, numHeads, actionSize]"]
    Selection["Action Selection"]
    Actions["int[][] actions"]
    
    User -->|"Provides"| ActionSizes
    ActionSizes -->|"Passed to"| Factory
    Factory -->|"Configures"| Network
    Network -->|"Outputs"| QValues
    QValues -->|"argmax per head"| Selection
    Selection -->|"Returns"| Actions
```

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-268]()

## Continuous Action Spaces

Continuous action spaces represent real-valued control signals bounded by minimum and maximum values. Each continuous action dimension is specified by a tuple `(float min, float max)`.

### Configuration

Continuous actions are configured using a `(float min, float max)[]` array called `ContinuousActionBounds`:

```csharp
// Two continuous actions: steering [-1, 1] and throttle [0, 1]
(float min, float max)[] ContinuousActionBounds = new[]
{
    (-1.0f, 1.0f),  // Steering
    (0.0f, 1.0f)    // Throttle
};
```

**Network Output:** The actor network outputs:
- **Mean values** for each continuous dimension
- **Standard deviation** (or log standard deviation) for exploration

During training, actions are sampled from a Gaussian distribution with the predicted mean and standard deviation. During inference, the mean values are used directly.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:72]()

### Continuous Action PPO Agent Factory

```mermaid
graph TB
    Options["PPOAgentOptions"]
    StateSizes["OneOf<int, (int,int)>"]
    DiscreteDims["int[] DiscreteDimensions"]
    Bounds["(float, float)[] ContinuousActionBounds"]
    
    Factory["PPOAgentFactory.ComposeContinuousPPOAgent"]
    
    EnvDTO["ContinuousEnvSizeDTO"]
    ActorNet["Actor Network"]
    CriticNet["Critic Network"]
    
    Agent["ContinuousPPOAgent<br/>or ContinuousRecurrentPPOAgent"]
    
    Options -->|"Training params"| Factory
    StateSizes -->|"Observation shape"| Factory
    DiscreteDims -->|"Optional discrete heads"| Factory
    Bounds -->|"Action bounds"| Factory
    
    Factory -->|"Creates"| EnvDTO
    EnvDTO -->|"Configures"| ActorNet
    EnvDTO -->|"Configures"| CriticNet
    
    ActorNet -->|"Assigned to"| Agent
    CriticNet -->|"Assigned to"| Agent
    Bounds -->|"Stored in"| Agent
```

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-124]()

## Multi-Head Action Spaces

Multi-head action spaces enable agents to output multiple independent actions simultaneously. This is useful for complex control tasks where the agent needs to make several decisions at once.

### Multi-Head Discrete Configuration

The `ActionSizes` array defines multiple discrete action heads:

```csharp
// Game character with 3 action heads
int[] ActionSizes = new int[] 
{ 
    8,  // Movement: 8 directions
    5,  // Attack type: 5 different attacks
    3   // Inventory action: use/drop/equip
};
```

**Important Implementation Detail:** The current implementation assumes all heads have the same size (the first element in `ActionSizes`). The network output is reshaped as `[batch, ActionSizes.Length, ActionSizes[0]]`.

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:250](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:288]()

### Multi-Head Action Selection in DQN

```mermaid
graph TB
    States["T[] states"]
    StateTensor["Tensor stateTensor<br/>StateBatchToTensor"]
    
    Forward["policyNet.forward"]
    RawOutput["Raw network output"]
    Reshape["view(states.Length,<br/>ActionSizes.Length,<br/>ActionSizes[0])"]
    QValuesHeads["Tensor qValuesAllHeads<br/>[batch, numHeads, actionSize]"]
    
    LoopHeads["For each batch index i"]
    ArgMax["argmax(dim: -1)"]
    BestActions["Tensor bestActions"]
    ActionArray["int[][] actions"]
    
    States -->|"Convert"| StateTensor
    StateTensor -->|"Forward pass"| Forward
    Forward --> RawOutput
    RawOutput -->|"Reshape"| Reshape
    Reshape --> QValuesHeads
    
    QValuesHeads --> LoopHeads
    LoopHeads -->|"Per environment"| ArgMax
    ArgMax --> BestActions
    BestActions -->|"ToArray"| ActionArray
```

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-268](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:526-536]()

## Mixed Action Spaces (PPO Only)

Mixed action spaces combine both discrete and continuous actions in a single agent. This is only supported by PPO algorithms through the `ContinuousPPOAgent` variants.

### Configuration

To create a mixed action space in PPO:

```csharp
// Define discrete action heads
int[] DiscreteDimensions = new int[] { 4, 2 };  // 4-way movement + 2 special actions

// Define continuous action dimensions with bounds
(float min, float max)[] ContinuousActionBounds = new[]
{
    (-1.0f, 1.0f),   // Camera yaw
    (-0.5f, 0.5f),   // Camera pitch
    (0.0f, 1.0f)     // Zoom level
};

// Create PPO agent with mixed actions
var agent = PPOAgentFactory<float[]>.ComposeContinuousPPOAgent(
    options: ppoOptions,
    DiscreteDimensions: DiscreteDimensions,
    StateSizes: 64,  // Observation space
    ContinuousActionBounds: ContinuousActionBounds
);
```

**Network Architecture:** The actor network outputs:
- Logits for each discrete head
- Mean and standard deviation for each continuous dimension

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-92]()

### Mixed Action Flow in PPO

```mermaid
graph TB
    Env["Environment"]
    State["State observation"]
    
    ActorNet["Actor Network"]
    DiscreteLogits["Discrete Action Logits<br/>[batch, sum(DiscreteDimensions)]"]
    ContinuousMean["Continuous Action Means<br/>[batch, continuousDims]"]
    ContinuousStd["Continuous Action Stds<br/>[batch, continuousDims]"]
    
    DiscreteSample["Sample discrete actions<br/>from categorical distribution"]
    ContinuousSample["Sample continuous actions<br/>from Gaussian distribution"]
    
    DiscreteActions["int[] discreteActions"]
    ContinuousActions["float[] continuousActions"]
    
    Transition["TransitionInMemory<br/>(state, discreteActions,<br/>continuousActions, reward)"]
    
    Env -->|"GetCurrentState"| State
    State -->|"Forward pass"| ActorNet
    
    ActorNet --> DiscreteLogits
    ActorNet --> ContinuousMean
    ActorNet --> ContinuousStd
    
    DiscreteLogits --> DiscreteSample
    ContinuousMean --> ContinuousSample
    ContinuousStd --> ContinuousSample
    
    DiscreteSample --> DiscreteActions
    ContinuousSample --> ContinuousActions
    
    DiscreteActions --> Transition
    ContinuousActions --> Transition
    Transition -->|"Step"| Env
```

Sources: [src/RLMatrix/Agents/Common/Transition.cs:17-39](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-92]()

## Action Representation in Transitions

Actions are stored in `TransitionInMemory<TState>` objects during training:

```csharp
public sealed class TransitionInMemory<TState>
{
    public int[] discreteActions;      // Discrete action selections
    public float[] continuousActions;   // Continuous action values
    // ... other fields
}
```

**Key Points:**
- `discreteActions` is an array where each element is the selected action index for that head
- `continuousActions` is an array of real values, one per continuous dimension
- Both can be `null` if that action type is not used
- For mixed action spaces, both arrays are populated

Sources: [src/RLMatrix/Agents/Common/Transition.cs:17-39]()

## Algorithm-Specific Action Space Support

| Algorithm | Discrete Single-Head | Discrete Multi-Head | Continuous | Mixed |
|-----------|---------------------|---------------------|------------|-------|
| **DQN** | ✓ | ✓ | ✗ | ✗ |
| **PPO Discrete** | ✓ | ✓ | ✗ | ✗ |
| **PPO Continuous** | ✗ | ✗ | ✓ | ✓ |

**Important Notes:**
- DQN only supports discrete action spaces
- PPO has separate agent types for discrete and continuous actions
- Mixed action spaces require using `ComposeContinuousPPOAgent` with both `DiscreteDimensions` and `ContinuousActionBounds`
- The continuous PPO agent can handle discrete-only actions by passing an empty continuous bounds array

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67]()

## GAIL Integration with Action Spaces

The GAIL (Generative Adversarial Imitation Learning) system also supports mixed action spaces:

```csharp
public void Initialise(
    OneOf<int, (int, int)> obSize, 
    int[] actionSize,                    // Discrete action dimensions
    (float, float)[] continousActions,   // Continuous action bounds
    Device myDevice)
```

The discriminator network is configured based on the observation size and both discrete and continuous action specifications.

Sources: [src/RLMatrix/GAIL/GAIL.cs:50]()

## Action Space Configuration Summary

### For DQN Agents

```csharp
// Define discrete action space
int[] ActionSizes = new int[] { 4 };  // or { 4, 3, 2 } for multi-head

// Create agent
var agent = DiscreteQAgentFactory<float[]>.ComposeQAgent(
    options: dqnOptions,
    ActionSizes: ActionSizes,
    StateSizes: 64
);
```

### For PPO Discrete Agents

```csharp
// Define discrete action space
int[] ActionSizes = new int[] { 8, 5 };  // Multi-head discrete

// Create agent
var agent = PPOAgentFactory<float[]>.ComposeDiscretePPOAgent(
    options: ppoOptions,
    ActionSizes: ActionSizes,
    StateSizes: 64
);
```

### For PPO Continuous/Mixed Agents

```csharp
// Optional discrete heads (can be empty for continuous-only)
int[] DiscreteDimensions = new int[] { 4 };

// Continuous action bounds
(float min, float max)[] ContinuousActionBounds = new[]
{
    (-1.0f, 1.0f),
    (-1.0f, 1.0f)
};

// Create agent
var agent = PPOAgentFactory<float[]>.ComposeContinuousPPOAgent(
    options: ppoOptions,
    DiscreteDimensions: DiscreteDimensions,
    StateSizes: 64,
    ContinuousActionBounds: ContinuousActionBounds
);
```

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-124]()

---

# Page: Training Modes

# Training Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj](src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj)
- [src/RLMatrix.Remote/RLMatrix.Remote.csproj](src/RLMatrix.Remote/RLMatrix.Remote.csproj)
- [src/RLMatrix.Server/RLMatrix.Server.csproj](src/RLMatrix.Server/RLMatrix.Server.csproj)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This document describes the training architectures available in RLMatrix, focusing on how training can be organized in either **local** or **distributed** modes. It covers the role of rollout agents in orchestrating multiple parallel environments and explains the fundamental differences between training modes.

For detailed implementation of local training, see [Local Training](#4.1). For distributed training setup and SignalR communication, see [Distributed Training](#4.2). For performance considerations when scaling environments, see [Multi-Environment Parallelization](#4.3).

## Training Architecture Overview

RLMatrix supports two primary training modes that differ in where the neural network optimization occurs:

| Training Mode | Environment Location | Neural Network Location | Optimization Location | Communication |
|--------------|---------------------|------------------------|---------------------|---------------|
| **Local** | Same machine | Same machine | Same machine | In-process |
| **Remote** | Client machine(s) | Server | Server | SignalR over network |

Both modes use **rollout agents** to coordinate multiple environments in parallel. The choice of training mode affects scalability, resource utilization, and deployment complexity.

```mermaid
graph TB
    subgraph LocalMode["Local Training Mode"]
        LocalApp["Application Process"]
        LocalRollout["LocalDiscreteRolloutAgent<br/>LocalContinuousRolloutAgent"]
        LocalEnvs["Multiple IEnvironmentAsync<br/>instances (Dictionary<Guid, IEnvironmentAsync>)"]
        LocalProxy["LocalDiscretePPOAgent<br/>LocalContinuousPPOAgent<br/>(IDiscreteProxy / IContinuousProxy)"]
        LocalNN["TorchSharp Networks<br/>(Actor-Critic / Q-Network)"]
        LocalMemory["IMemory<T><br/>(Experience Replay)"]
    end
    
    subgraph RemoteMode["Remote Training Mode"]
        ClientApp["Client Process"]
        RemoteRollout["RemoteDiscreteRolloutAgent<br/>RemoteContinuousRolloutAgent"]
        RemoteEnvs["Multiple IEnvironmentAsync<br/>instances (Dictionary<Guid, IEnvironmentAsync>)"]
        SignalR["SignalR Connection<br/>(MessagePack serialization)"]
        ServerHub["ExperimentDataHub<br/>(ASP.NET Core)"]
        ServerAgent["Server-side PPO/DQN Agent"]
        ServerNN["TorchSharp Networks"]
        ServerMemory["IMemory<T>"]
    end
    
    LocalApp --> LocalRollout
    LocalRollout --> LocalEnvs
    LocalRollout --> LocalProxy
    LocalProxy --> LocalNN
    LocalProxy --> LocalMemory
    
    ClientApp --> RemoteRollout
    RemoteRollout --> RemoteEnvs
    RemoteRollout --> SignalR
    SignalR --> ServerHub
    ServerHub --> ServerAgent
    ServerAgent --> ServerNN
    ServerAgent --> ServerMemory
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:1-299](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:1-283](), Diagram 2

## Rollout Agents

Rollout agents are the orchestration layer that manages multiple parallel environments during training. They coordinate the training loop across all environments simultaneously.

### Core Responsibilities

Rollout agents implement the following pattern on each training step:

1. **State Collection**: Query current state from all environments in parallel
2. **Batch Action Selection**: Request actions for all states in a single batch operation
3. **Environment Stepping**: Apply actions to environments and collect rewards
4. **Transition Management**: Package state-action-reward-nextState tuples into transitions
5. **Memory Upload**: Send completed episodes to the replay buffer
6. **Model Optimization**: Trigger neural network updates when sufficient data is available

```mermaid
sequenceDiagram
    participant App as "Training Application"
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Envs as "Dictionary<Guid, IEnvironmentAsync>"
    participant Proxy as "IDiscreteProxy (LocalDiscretePPOAgent)"
    participant Memory as "IMemory<T>"
    participant Optimizer as "PPOOptimize"
    
    App->>Rollout: "Step(isTraining=true)"
    
    Note over Rollout,Envs: State Collection Phase
    loop "For each environment"
        Rollout->>Envs: "GetCurrentState()"
        Envs-->>Rollout: "TState"
    end
    
    Note over Rollout,Proxy: Action Selection Phase
    Rollout->>Proxy: "SelectActionsBatchAsync(states)"
    Proxy-->>Rollout: "Dictionary<Guid, int[]>"
    
    Note over Rollout,Envs: Environment Step Phase
    loop "For each environment"
        Rollout->>Envs: "Step(actions)"
        Envs-->>Rollout: "(reward, isDone)"
    end
    
    Note over Rollout,Memory: Transition Upload Phase
    Rollout->>Rollout: "Build TransitionPortable<T>"
    Rollout->>Proxy: "UploadTransitionsAsync(transitions)"
    Proxy->>Memory: "Add completed episodes"
    
    Note over Rollout,Optimizer: Optimization Phase
    Rollout->>Proxy: "OptimizeModelAsync()"
    Proxy->>Memory: "SampleEntireMemory()"
    Proxy->>Optimizer: "Optimize(replayBuffer)"
    Optimizer->>Optimizer: "PPO update (actor + critic)"
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

### Available Rollout Agent Types

RLMatrix provides four rollout agent implementations:

| Class | State Type | Action Space | Training Mode |
|-------|-----------|--------------|---------------|
| `LocalDiscreteRolloutAgent<TState>` | Generic | Discrete only | Local |
| `LocalContinuousRolloutAgent<TState>` | Generic | Discrete + Continuous | Local |
| `RemoteDiscreteRolloutAgent<TState>` | Generic | Discrete only | Distributed |
| `RemoteContinuousRolloutAgent<TState>` | Generic | Discrete + Continuous | Distributed |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-16](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:15-16]()

## Local Training Architecture

In local training mode, all components run within a single process:

```mermaid
graph TB
    RolloutAgent["LocalDiscreteRolloutAgent<TState>"]
    EnvDict["_environments:<br/>Dictionary<Guid, IEnvironmentAsync<TState>>"]
    EpisodeDict["_ennvPairs:<br/>Dictionary<Guid, Episode<TState>>"]
    ProxyField["_agent:<br/>IDiscreteProxy<TState>"]
    
    LocalProxy["LocalDiscretePPOAgent<TState><br/>implements IDiscreteProxy"]
    PPOAgent["DiscreteRecurrentPPOAgent<br/>implements IDiscretePPOAgent"]
    MemoryStore["memoriesStore:<br/>Dictionary<Guid, RNNMemory>"]
    ReplayBuffer["IMemory<T><br/>TransitionInMemory storage"]
    
    Optimizer["PPOOptimize<T>"]
    ActorNet["PPOActorNet"]
    CriticNet["PPOCriticNet"]
    
    RolloutAgent --> EnvDict
    RolloutAgent --> EpisodeDict
    RolloutAgent --> ProxyField
    ProxyField --> LocalProxy
    LocalProxy --> PPOAgent
    LocalProxy --> MemoryStore
    LocalProxy --> ReplayBuffer
    PPOAgent --> Optimizer
    Optimizer --> ActorNet
    Optimizer --> CriticNet
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-42](), Diagram 2, Diagram 5

### Constructor Parameters

Local rollout agents are initialized with:

```
LocalDiscreteRolloutAgent(
    PPOAgentOptions options,
    IEnumerable<IEnvironmentAsync<TState>> environments
)
```

The constructor performs:
1. Assigns unique `Guid` to each environment: `_environments = environments.ToDictionary(env => Guid.NewGuid(), env => env)`
2. Creates episode trackers: `_ennvPairs = _environments.ToDictionary(pair => pair.Key, pair => new Episode<TState>())`
3. Instantiates proxy agent: `_agent = new LocalDiscretePPOAgent<TState>(...)`

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:37-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:26-31]()

## Remote Training Architecture

In remote training mode, environments run on client machines while neural networks and optimization run on a centralized server:

```mermaid
graph TB
    subgraph Client["Client Machine"]
        ClientApp["Application"]
        RemoteRollout["RemoteDiscreteRolloutAgent"]
        ClientEnvs["Local Environments<br/>Dictionary<Guid, IEnvironmentAsync>"]
        ClientEpisodes["Episode Trackers<br/>Dictionary<Guid, Episode<TState>>"]
        SignalRClient["SignalR Client<br/>(RLMatrix.Common.Remote)"]
    end
    
    subgraph Network["Network Layer"]
        MessagePack["MessagePack<br/>Serialization"]
        WebSocket["WebSocket<br/>Connection"]
    end
    
    subgraph Server["Server Machine (RLMatrix.Server)"]
        Hub["ExperimentDataHub<br/>(ASP.NET Core Hub)"]
        ServerProxy["Server-side Agent Proxy"]
        PPOAgent["PPO/DQN Agent"]
        NeuralNets["TorchSharp Networks"]
        ServerMemory["Experience Replay"]
    end
    
    ClientApp --> RemoteRollout
    RemoteRollout --> ClientEnvs
    RemoteRollout --> ClientEpisodes
    RemoteRollout --> SignalRClient
    SignalRClient --> MessagePack
    MessagePack --> WebSocket
    WebSocket --> Hub
    Hub --> ServerProxy
    ServerProxy --> PPOAgent
    PPOAgent --> NeuralNets
    PPOAgent --> ServerMemory
```

**Sources:** Diagram 2, [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68](), [src/RLMatrix.Remote/RLMatrix.Remote.csproj:1-46](), [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:1-57]()

### Communication Protocol

Remote training uses SignalR for bidirectional communication:

- **Client → Server**: State-action-reward transitions (serialized via MessagePack)
- **Server → Client**: Action selections, model updates
- **Serialization**: MessagePack binary protocol for efficient network transfer
- **Transport**: WebSocket with automatic reconnection

**Sources:** [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:38-41](), Diagram 4

## Multi-Environment Management

Both local and remote rollout agents manage multiple environments using the same coordination pattern:

### Environment Identification

Each environment is assigned a unique `Guid` identifier used throughout the training loop:

```
Dictionary<Guid, IEnvironmentAsync<TState>> _environments
Dictionary<Guid, Episode<TState>> _ennvPairs
```

This enables:
- **State batching**: Collect states from all environments and pass to agent as `List<(Guid environmentId, TState state)>`
- **Action routing**: Agent returns `Dictionary<Guid, int[]>` mapping each environment to its actions
- **Episode tracking**: Separate `Episode<TState>` object tracks transitions for each environment
- **RNN memory**: Recurrent policies maintain separate hidden states per environment GUID

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:17-19](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:17-19](), Diagram 5

### Parallel State Collection

The rollout agent collects states from all environments in parallel:

```
List<Task<(Guid environmentId, TState state)>> stateTaskList
foreach (var env in _environments)
{
    var stateTask = GetStateAsync(env.Key, env.Value);
    stateTaskList.Add(stateTask);
}
var stateResults = await Task.WhenAll(stateTaskList);
```

States are deep-copied to prevent race conditions when environments modify internal state.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:41-47]()

### Batch Action Selection

All states are sent to the agent proxy in a single batch:

```
List<(Guid environmentId, TState state)> payload = stateResults.ToList();
var actions = await _agent.SelectActionsBatchAsync(payload, isTraining);
```

This enables efficient GPU utilization by processing all states in a single forward pass through the neural network.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:49-51]()

### Parallel Environment Stepping

Actions are applied to all environments concurrently:

```
List<Task<(Guid environmentId, (float, bool) reward)>> rewardTaskList
foreach (var action in actions)
{
    var env = _environments[action.Key];
    var rewardTask = env.Step(action.Value)
        .ContinueWith(t => (action.Key, t.Result));
    rewardTaskList.Add(rewardTask);
}
await Task.WhenAll(rewardTaskList);
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:63-72](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:53-62]()

### Episode Completion and Transition Upload

When an environment signals episode completion (`isDone = true`), the rollout agent:

1. Extracts all transitions from the episode tracker
2. Adds them to a batch for upload
3. Clears the episode tracker
4. Marks the environment for RNN state reset

```
if (isDone)
{
    foreach (var transition in episode.CompletedEpisodes)
    {
        transitionsToShip.Add(transition);
    }
    rewards.Add(episode.cumulativeReward);
    episode.CompletedEpisodes.Clear();
    completedEpisodes.Add((key, true));
}
```

Transitions are uploaded only when training (`if (isTraining)`), but episode tracking continues in evaluation mode.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:98-108](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:88-98]()

## Training Loop Execution

The complete training loop sequence:

```mermaid
flowchart TD
    Start["Step(isTraining)"]
    CollectStates["Collect states from all environments<br/>(parallel Task.WhenAll)"]
    BatchActions["SelectActionsBatchAsync<br/>(single GPU forward pass)"]
    ApplyActions["Apply actions to environments<br/>(parallel Task.WhenAll)"]
    CollectNext["Collect next states<br/>(parallel Task.WhenAll)"]
    BuildTransitions["Build TransitionPortable for each step<br/>(state, action, reward, nextState, isDone)"]
    CheckDone{"Any episodes<br/>completed?"}
    UploadTransitions["UploadTransitionsAsync<br/>(completed episodes)"]
    ResetStates["ResetStates(completedEpisodes)<br/>(clear RNN memories)"]
    CheckTraining{"isTraining<br/>mode?"}
    Optimize["OptimizeModelAsync<br/>(PPO/DQN update)"]
    End["Return"]
    
    Start --> CollectStates
    CollectStates --> BatchActions
    BatchActions --> ApplyActions
    ApplyActions --> CollectNext
    CollectNext --> BuildTransitions
    BuildTransitions --> CheckDone
    CheckDone -->|"Yes"| UploadTransitions
    CheckDone -->|"No"| ResetStates
    UploadTransitions --> ResetStates
    ResetStates --> CheckTraining
    CheckTraining -->|"Yes"| Optimize
    CheckTraining -->|"No"| End
    Optimize --> End
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

### Synchronous Training Alternative

For game engines that require synchronous execution (e.g., Unity, Godot), rollout agents provide `StepSync()` methods that use `.GetAwaiter().GetResult()` instead of `await`:

```
public void StepSync(bool isTraining = true)
{
    // Sequential state collection without async
    List<(Guid environmentId, TState state)> stateResults = new List<...>();
    foreach (var env in _environments)
    {
        var state = GetStateSync(env.Key, env.Value);
        stateResults.Add(state);
    }
    
    var actions = GetActionsBatchSync(stateResults, isTraining);
    // ... rest of training loop synchronously
}
```

**Note**: This method is provided for compatibility but may have performance implications.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:142-205](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:141-203]()

## Optimization Triggering

After transitions are uploaded, `OptimizeModelAsync()` is called, which checks if sufficient data is available:

```
if (replayBuffer.NumEpisodes < myOptions.BatchSize)
    return;
```

When the batch size threshold is reached, optimization proceeds based on algorithm and configuration:

- **PPO with RNN**: Calls `OptimizeModelRNN()` with sequence padding and masking
- **PPO standard**: Optionally uses minibatching if `myOptions.MinibatchSize > 1`
- **DQN**: Uses experience replay with random sampling

After optimization, the replay buffer is cleared: `replayBuffer.ClearMemory()`

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

## Model Persistence

Both local and remote rollout agents support saving and loading trained models:

```
await rolloutAgent.Save("path/to/model");
await rolloutAgent.Load("path/to/model");
```

These operations delegate to the underlying proxy agent, which serializes neural network weights and optimizer states.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:264-297](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:248-281]()

---

# Page: Local Training

# Local Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This page documents the local training architecture in RLMatrix, where all training components (environments, neural networks, and optimization) run on a single machine. Local training is the default mode for single-machine setups and is suitable for development, testing, and training scenarios that don't require distributed computation.

For distributed training across multiple machines, see [Distributed Training](#4.2). For details on managing multiple parallel environments within local or distributed training, see [Multi-Environment Parallelization](#4.3).

---

## Architecture Overview

Local training consists of three primary layers: **Rollout Agents** that orchestrate multiple environments, **Local Proxy Agents** that manage per-environment state and delegate to underlying agents, and **Core Agents** that handle neural network inference and optimization.

```mermaid
graph TB
    subgraph "Rollout Layer"
        RolloutDiscrete["LocalDiscreteRolloutAgent&lt;TState&gt;"]
        RolloutContinuous["LocalContinuousRolloutAgent&lt;TState&gt;"]
    end
    
    subgraph "Proxy Layer"
        ProxyDiscrete["LocalDiscretePPOAgent&lt;T&gt;<br/>IDiscreteProxy"]
        ProxyContinuous["LocalContinuousPPOAgent&lt;T&gt;<br/>IContinuousProxy"]
        ProxyDQN["LocalDiscreteQAgent&lt;T&gt;<br/>IDiscreteProxy"]
    end
    
    subgraph "Core Layer"
        CorePPODiscrete["DiscretePPOAgent<br/>DiscreteRecurrentPPOAgent"]
        CorePPOContinuous["ContinuousPPOAgent<br/>ContinuousRecurrentPPOAgent"]
        CoreDQN["DQNAgent"]
        PPOOptimize["PPOOptimize&lt;T&gt;"]
        QOptimize["QOptimize&lt;T&gt;"]
    end
    
    subgraph "Environment Layer"
        Env1["Environment 1<br/>Guid: xxx-1"]
        Env2["Environment 2<br/>Guid: xxx-2"]
        EnvN["Environment N<br/>Guid: xxx-N"]
    end
    
    subgraph "Per-Environment State"
        Episodes["Episode&lt;TState&gt; Trackers"]
        RNNMemory["RNN Memory States<br/>Dictionary&lt;Guid, (Tensor, Tensor)&gt;"]
    end
    
    RolloutDiscrete --> ProxyDiscrete
    RolloutDiscrete --> ProxyDQN
    RolloutContinuous --> ProxyContinuous
    
    ProxyDiscrete --> CorePPODiscrete
    ProxyContinuous --> CorePPOContinuous
    ProxyDQN --> CoreDQN
    
    CorePPODiscrete --> PPOOptimize
    CorePPOContinuous --> PPOOptimize
    CoreDQN --> QOptimize
    
    RolloutDiscrete -.manages.-> Env1
    RolloutDiscrete -.manages.-> Env2
    RolloutDiscrete -.manages.-> EnvN
    
    RolloutDiscrete -.tracks.-> Episodes
    ProxyDiscrete -.stores.-> RNNMemory
    ProxyContinuous -.stores.-> RNNMemory
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:1-299](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:1-283](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:1-154](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:1-162]()

---

## Rollout Agents

Rollout agents (`LocalDiscreteRolloutAgent` and `LocalContinuousRolloutAgent`) are the top-level orchestrators that manage multiple parallel environments and coordinate the training loop.

### Initialization

Rollout agents are initialized with a collection of environments and agent options. Each environment is assigned a unique `Guid` identifier, and an `Episode<TState>` tracker is created for each environment to accumulate transitions.

**Discrete Environments:**
```csharp
// PPO-based initialization
public LocalDiscreteRolloutAgent(PPOAgentOptions options, IEnumerable<IEnvironmentAsync<TState>> environments)
{
    _environments = environments.ToDictionary(env => Guid.NewGuid(), env => env);
    _ennvPairs = _environments.ToDictionary(pair => pair.Key, pair => new Episode<TState>());
    _agent = new LocalDiscretePPOAgent<TState>(options, environments.First().actionSize, environments.First().stateSize);
}

// DQN-based initialization
public LocalDiscreteRolloutAgent(DQNAgentOptions options, IEnumerable<IEnvironmentAsync<TState>> environments)
{
    _environments = environments.ToDictionary(env => Guid.NewGuid(), env => env);
    _ennvPairs = _environments.ToDictionary(pair => pair.Key, pair => new Episode<TState>());
    _agent = new LocalDiscreteQAgent<TState>(options, environments.First().actionSize, environments.First().stateSize);
}
```

**Continuous Environments:**
```csharp
public LocalContinuousRolloutAgent(PPOAgentOptions options, IEnumerable<IContinuousEnvironmentAsync<TState>> environments)
{
    _environments = environments.ToDictionary(env => Guid.NewGuid(), env => env);
    _ennvPairs = _environments.ToDictionary(pair => pair.Key, pair => new Episode<TState>());
    _agent = new LocalContinuousPPOAgent<TState>(options, environments.First().DiscreteActionSize, 
        environments.First().StateSize, environments.First().ContinuousActionBounds);
}
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:22-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:22-31]()

### Key Data Structures

| Field | Type | Purpose |
|-------|------|---------|
| `_environments` | `Dictionary<Guid, IEnvironmentAsync<TState>>` | Maps environment IDs to environment instances |
| `_ennvPairs` | `Dictionary<Guid, Episode<TState>>` | Maps environment IDs to episode trackers |
| `_agent` | `IDiscreteProxy<TState>` or `IContinuousProxy<TState>` | The underlying proxy agent |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:17-19](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:17-19]()

---

## Local Proxy Agents

Local proxy agents (`LocalDiscretePPOAgent` and `LocalContinuousPPOAgent`) serve as intermediaries between rollout agents and core PPO agents. Their primary responsibility is **managing per-environment RNN memory states** for recurrent policies.

### Memory State Management

When using recurrent neural networks (`UseRNN = true`), the proxy agent maintains a dictionary of memory states indexed by environment `Guid`:

```csharp
private Dictionary<Guid, (Tensor?, Tensor?)?> memoriesStore = new();
```

This enables each environment to maintain its own hidden state sequence, which is crucial for temporal coherence in recurrent policies.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:19](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:19]()

### Action Selection with RNN

When RNN is enabled, the proxy augments each state with its corresponding memory state before forwarding to the core agent:

```csharp
if (useRnn)
{
    (T state, Tensor? memoryState, Tensor? memoryState2)[] statesWithMemory = stateInfos.Select(info =>
    {
        if (!memoriesStore.TryGetValue(info.environmentId, out var memoryTuple))
        {
            memoryTuple = null;
            memoriesStore[info.environmentId] = memoryTuple;
        }
        return (info.state, memoryTuple?.Item1, memoryTuple?.Item2);
    }).ToArray();

    (int[] actions, Tensor? memoryState, Tensor? memoryState2)[] actionsWithMemory = 
        _agent.SelectActionsRecurrent(statesWithMemory, isTraining);

    for (int i = 0; i < stateInfos.Count; i++)
    {
        Guid environmentId = stateInfos[i].environmentId;
        memoriesStore[environmentId] = (actionsWithMemory[i].memoryState, actionsWithMemory[i].memoryState2);
        actionDict[environmentId] = actionsWithMemory[i].actions;
    }
}
```

The proxy retrieves the previous memory state for each environment, passes it to the agent, and stores the updated memory state returned by the agent.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:98-119](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:95-126]()

### Memory Reset on Episode Completion

When an episode terminates, the proxy resets the memory state for that environment:

```csharp
public ValueTask ResetStates(List<(Guid environmentId, bool dones)> environmentIds)
{
    foreach (var (envId, done) in environmentIds)
    {
        if (done && memoriesStore.ContainsKey(envId))
        {
            memoriesStore[envId] = (null, null);
        }
    }
    return ValueTask.CompletedTask;
}
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:57-74](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:41-51]()

---

## Training Loop

The training loop is orchestrated by the rollout agent's `Step()` method (or `StepSync()` for synchronous execution). This method performs one complete training step across all managed environments.

### Step-by-Step Execution Flow

```mermaid
sequenceDiagram
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Envs as "Environments"
    participant Proxy as "LocalDiscretePPOAgent"
    participant Core as "DiscretePPOAgent"
    participant Opt as "PPOOptimize"
    participant Memory as "Experience Replay"
    
    Note over Rollout: 1. Collect States
    Rollout->>Envs: GetCurrentState() for all envs
    Envs-->>Rollout: states with environment IDs
    
    Note over Rollout: 2. Action Selection
    Rollout->>Proxy: SelectActionsBatchAsync(stateInfos)
    Proxy->>Proxy: Augment with RNN memory
    Proxy->>Core: SelectActionsRecurrent(statesWithMemory)
    Core-->>Proxy: actions + updated memory
    Proxy->>Proxy: Store updated memory per env
    Proxy-->>Rollout: actions by environment ID
    
    Note over Rollout: 3. Execute Actions
    Rollout->>Envs: Step(actions) for each env
    Envs-->>Rollout: (reward, isDone) tuples
    
    Note over Rollout: 4. Collect Next States
    Rollout->>Envs: GetCurrentState() for all envs
    Envs-->>Rollout: next states
    
    Note over Rollout: 5. Record Transitions
    Rollout->>Rollout: episode.AddTransition() per env
    Rollout->>Rollout: Accumulate completed episodes
    
    Note over Rollout: 6. Upload Transitions
    Rollout->>Proxy: UploadTransitionsAsync(transitions)
    Proxy->>Core: AddTransition(transitions)
    Core->>Memory: Store in replay buffer
    
    Note over Rollout: 7. Reset Completed Episodes
    Rollout->>Proxy: ResetStates(completedEpisodes)
    Proxy->>Proxy: Clear RNN memory for done envs
    
    Note over Rollout: 8. Optimize Model
    Rollout->>Proxy: OptimizeModelAsync()
    Proxy->>Core: OptimizeModel()
    Core->>Opt: Optimize(replayBuffer)
    Opt->>Opt: Compute advantages, update networks
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129]()

### Detailed Step Implementation

#### 1. State Collection

States are collected asynchronously from all environments using `Task.WhenAll`:

```csharp
List<Task<(Guid environmentId, TState state)>> stateTaskList = new List<Task<(Guid environmentId, TState state)>>();
foreach (var env in _environments)
{
    var stateTask = GetStateAsync(env.Key, env.Value);
    stateTaskList.Add(stateTask);
}
var stateResults = await Task.WhenAll(stateTaskList);
```

The `GetStateAsync` method performs a deep copy to prevent state mutations:

```csharp
private async Task<(Guid environmentId, TState state)> GetStateAsync(Guid environmentId, IEnvironmentAsync<TState> env)
{
    var state = DeepCopy(await env.GetCurrentState());
    return (environmentId, state);
}
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:257-261]()

#### 2. Batch Action Selection

States are packaged with their environment IDs and sent to the proxy agent for batch action selection:

```csharp
List<(Guid environmentId, TState state)> payload = stateResults.ToList();
var actions = await _agent.SelectActionsBatchAsync(payload, isTraining);
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61]()

#### 3. Action Execution

Actions are executed in parallel across all environments:

```csharp
List<Task<(Guid environmentId, (float, bool) reward)>> rewardTaskList = new List<Task<(Guid environmentId, (float, bool) reward)>>();
foreach (var action in actions)
{
    var env = _environments[action.Key];
    var rewardTask = env.Step(action.Value)
        .ContinueWith(t => (action.Key, t.Result));
    rewardTaskList.Add(rewardTask);
}
await Task.WhenAll(rewardTaskList);
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:63-72]()

#### 4. Transition Recording and Episode Tracking

For each environment, a transition is recorded in its episode tracker. When an episode completes (`isDone = true`), all transitions are extracted:

```csharp
foreach (var env in _environments)
{
    var key = env.Key;
    var episode = _ennvPairs[key];
    var state = stateResults.First(x => x.environmentId == key).state;
    var action = actions[key];
    var reward = stepResult.reward.Item1;
    var isDone = stepResult.reward.Item2;
    
    episode.AddTransition(state, isDone, action, null, reward);
    
    if (isDone)
    {
        foreach (var transition in episode.CompletedEpisodes)
        {
            transitionsToShip.Add(transition);
        }
        rewards.Add(episode.cumulativeReward);
        episode.CompletedEpisodes.Clear();
        completedEpisodes.Add((key, true));
    }
}
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:86-108]()

#### 5. Transition Upload and Optimization

Completed transitions are uploaded to the agent, and if enough episodes have been collected (as determined by `BatchSize`), optimization is triggered:

```csharp
if (transitionsToShip.Count > 0)
{
    if (isTraining)
    {
        await _agent.UploadTransitionsAsync(transitionsToShip.ToList());
    }
}

await _agent.ResetStates(completedEpisodes);

if (!isTraining)
{
    // Periodic cleanup to prevent memory leaks in evaluation mode
    if (_agent is IHasMemory<TState> memoryAgent &&
        memoryAgent.Memory.Length > 10000)
    {
        memoryAgent.Memory.ClearMemory();
    }
    return;
}

await _agent.OptimizeModelAsync();
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-140]()

### Synchronous Training Loop

For game engines or frameworks that don't support async/await (e.g., Unity, Godot), a synchronous variant `StepSync()` is provided:

```csharp
public void StepSync(bool isTraining = true)
{
    // Synchronously collect states
    List<(Guid environmentId, TState state)> stateResults = new List<(Guid environmentId, TState state)>();
    foreach (var env in _environments)
    {
        var state = GetStateSync(env.Key, env.Value);
        stateResults.Add(state);
    }
    
    // Synchronously get actions
    var actions = GetActionsBatchSync(stateResults, isTraining);
    
    // ... rest of the step logic
}
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:142-205](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:141-203]()

---

## Training vs Evaluation Mode

The `isTraining` parameter controls whether the agent should optimize the model and how actions are selected:

| Aspect | Training Mode (`isTraining = true`) | Evaluation Mode (`isTraining = false`) |
|--------|-------------------------------------|----------------------------------------|
| Action Selection | Stochastic (sample from policy distribution) | Greedy (select highest probability action) |
| Transition Upload | Transitions uploaded to replay buffer | Transitions collected but not uploaded |
| Model Optimization | `OptimizeModelAsync()` called after each step | Optimization skipped |
| Memory Cleanup | Handled by optimization cycle | Periodic cleanup when memory exceeds 10,000 transitions |

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-140]()

---

## Optimization Process

The optimization process is delegated to `PPOOptimize<T>` (for PPO agents) or `QOptimize<T>` (for DQN agents). The optimization is triggered when the replay buffer contains at least `BatchSize` complete episodes.

### PPO Optimization Workflow

```mermaid
graph TB
    Trigger["OptimizeModelAsync() called"]
    Check{"NumEpisodes >= BatchSize?"}
    Sample["Sample entire memory buffer"]
    
    subgraph "RNN Branch"
        Pad["Pad sequences to longest length"]
        Mask["Create mask tensor"]
        BatchRNN["Create batched tensors"]
    end
    
    subgraph "Non-RNN Branch"
        Batch["Create batched tensors"]
        Minibatch{"Use minibatching?"}
        Shuffle["Shuffle indices"]
    end
    
    Advantages["Compute advantages using GAE"]
    
    subgraph "PPO Epochs Loop"
        ActorUpdate["Actor network update<br/>- Compute ratio<br/>- Clip surrogate loss<br/>- Add entropy bonus"]
        CriticUpdate["Critic network update<br/>- Compute value loss<br/>- Apply value clipping"]
    end
    
    Scheduler["Step LR schedulers"]
    Clear["Clear replay buffer"]
    
    Trigger --> Check
    Check -->|No| Return["Return without optimization"]
    Check -->|Yes| Sample
    
    Sample --> IsRNN{"UseRNN?"}
    IsRNN -->|Yes| Pad
    Pad --> Mask
    Mask --> BatchRNN
    BatchRNN --> Advantages
    
    IsRNN -->|No| Batch
    Batch --> Minibatch
    Minibatch -->|Yes| Shuffle
    Minibatch -->|No| Advantages
    Shuffle --> Advantages
    
    Advantages --> ActorUpdate
    ActorUpdate --> CriticUpdate
    CriticUpdate --> MoreEpochs{"More PPO epochs?"}
    MoreEpochs -->|Yes| ActorUpdate
    MoreEpochs -->|No| Scheduler
    
    Scheduler --> Clear
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

### Key Optimization Features

1. **Generalized Advantage Estimation (GAE)**: Computed using the `DiscountedRewardsAndAdvantages` method [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107]()

2. **Sequence Padding for RNN**: When using recurrent networks, sequences are padded to the longest sequence length and a mask tensor is created to ignore padded timesteps [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-202]()

3. **Minibatching**: Large batches can be split into minibatches for more stable gradient updates [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544]()

4. **Gradient Clipping**: Gradients are clipped to prevent exploding gradients [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:261]()

5. **Learning Rate Scheduling**: Cyclic learning rate scheduling is applied by default [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:637-638]()

---

## Example: Setting Up Local Training

### Discrete Action Space with PPO

```csharp
// Create multiple environments
var environments = Enumerable.Range(0, 100)
    .Select(_ => new CartPoleEnvironment())
    .Cast<IEnvironmentAsync<float[]>>()
    .ToList();

// Configure PPO options
var options = new PPOAgentOptions
{
    BatchSize = 10,
    Gamma = 0.99f,
    GaeLambda = 0.95f,
    ClipEpsilon = 0.2f,
    PPOEpochs = 4,
    EntropyCoefficient = 0.01f,
    LR = 0.0003f
};

// Create rollout agent
var agent = new LocalDiscreteRolloutAgent<float[]>(options, environments);

// Training loop
for (int i = 0; i < 10000; i++)
{
    await agent.Step(isTraining: true);
}

// Save trained model
await agent.Save("cartpole_model.pt");
```

### Continuous Action Space with PPO

```csharp
var environments = Enumerable.Range(0, 50)
    .Select(_ => new BallBalanceEnvironment())
    .Cast<IContinuousEnvironmentAsync<float[]>>()
    .ToList();

var options = new PPOAgentOptions
{
    BatchSize = 5,
    Gamma = 0.99f,
    UseRNN = true,  // Enable recurrent policy
    HiddenSize = 256
};

var agent = new LocalContinuousRolloutAgent<float[]>(options, environments);

for (int i = 0; i < 50000; i++)
{
    await agent.Step(isTraining: true);
}
```

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:29-88]()

---

## Integration with Godot

The `TrainingManagerBaseDiscrete<T, TState>` class in RLMatrix.Godot provides a convenient base class for local training in Godot projects:

```csharp
public abstract partial class TrainingManagerBaseDiscrete<T, TState> : Node 
    where T : GodotEnvironmentDiscrete<TState>
{
    internal List<IEnvironmentAsync<TState>> myEnvironments = new();
    public LocalDiscreteRolloutAgent<TState> myAgent { get; set; }
    
    protected abstract LocalDiscreteRolloutAgent<TState> CreateAgent(List<IEnvironmentAsync<TState>> environments);
    
    public override void _Ready()
    {
        myEnvironments = GetAllChildrenOfType<IEnvironmentAsync<TState>>(this);
        myAgent = CreateAgent(myEnvironments);
    }
    
    public override void _Process(double delta)
    {
        myAgent.Step(isTraining: true);
    }
}
```

This automatically discovers all child environment nodes and manages the training loop within Godot's process cycle.

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109]()

---

## Model Persistence

Local training supports saving and loading model weights:

```csharp
// Save model
await agent.Save("path/to/model.pt");

// Load model
await agent.Load("path/to/model.pt");
```

Loading a model clears all RNN memory states to ensure a clean slate:

```csharp
public ValueTask LoadAsync(string path)
{
    _agent.Load(path);
    memoriesStore?.Clear();  // Clear RNN memory
    return ValueTask.CompletedTask;
}
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:264-297](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-40]()

---

## Performance Considerations

### Memory Management

- **Deep Copy Overhead**: States are deep-copied to prevent concurrent modifications [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:237-255]()
- **RNN Memory Growth**: Each environment stores two tensors for RNN memory. With 100 environments, this can add up.
- **Evaluation Mode Cleanup**: In evaluation mode, the replay buffer is cleared periodically to prevent memory leaks [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]()

### Parallelization

- **Async State Collection**: All environments query states in parallel using `Task.WhenAll`
- **Batch Action Selection**: Neural network inference processes all environments in a single batch
- **Async Action Execution**: All environment step operations execute concurrently

### GPU Utilization

Local training benefits from GPU acceleration for:
- Neural network forward passes (batched across all environments)
- Backpropagation during optimization
- Advantage computation and value function evaluation

For maximum GPU utilization, use a larger number of parallel environments (50-200) to create larger batch sizes.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Networked/CartPole-v1-Client/Program.cs](examples/Networked/CartPole-v1-Client/Program.cs)
- [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj](src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj)
- [src/RLMatrix.Remote/RLMatrix.Remote.csproj](src/RLMatrix.Remote/RLMatrix.Remote.csproj)
- [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs](src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs)
- [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs](src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs)
- [src/RLMatrix.Server/RLMatrix.Server.csproj](src/RLMatrix.Server/RLMatrix.Server.csproj)

</details>



This document describes the distributed training architecture in RLMatrix, which separates environment execution from model optimization across a network boundary. In distributed training, environments run on client machines while the reinforcement learning agent, neural networks, and optimization occur on a centralized server. This architecture enables training scenarios where computational resources (particularly GPUs) are centralized, or where environments need to run on specific hardware (e.g., game engines, simulators, or edge devices).

For information about local single-machine training, see [Local Training](#4.1). For details on managing multiple parallel environments (which applies to both local and distributed modes), see [Multi-Environment Parallelization](#4.3).

## Architecture Overview

The distributed training architecture splits the RL training loop into two components:

| Component | Location | Responsibilities |
|-----------|----------|------------------|
| **Client** | Remote machine(s) | Environment execution, state observation, action execution |
| **Server** | Central machine | Agent logic, neural networks, experience replay, model optimization |

This separation allows multiple client machines to run environments in parallel, all contributing experience data to a single server that performs centralized learning. The server maintains the neural network parameters and distributes action selections back to clients.

**Architecture Diagram: Client-Server Split**

```mermaid
graph TB
    subgraph ClientMachine["Client Machine(s)"]
        RemoteAgent["RemoteDiscreteRolloutAgent<br/>RemoteContinuousRolloutAgent"]
        LocalEnvs["Local Environments<br/>IEnvironmentAsync<br/>IContinuousEnvironmentAsync"]
        SignalRClient["SignalR Client<br/>HubConnection"]
    end
    
    subgraph NetworkLayer["Network Layer"]
        SignalRHub["SignalR Hub<br/>/rlmatrixhub<br/>MessagePack Protocol"]
    end
    
    subgraph ServerMachine["Server Machine"]
        ServerAgent["Server-Side Agent<br/>PPO / DQN"]
        NeuralNets["Neural Networks<br/>TorchSharp / CUDA"]
        ExperienceReplay["Experience Replay Buffer<br/>TransitionInMemory"]
        Optimizer["PPOOptimize / QOptimize"]
    end
    
    RemoteAgent --> LocalEnvs
    RemoteAgent --> SignalRClient
    SignalRClient --> SignalRHub
    SignalRHub --> ServerAgent
    ServerAgent --> NeuralNets
    ServerAgent --> ExperienceReplay
    ServerAgent --> Optimizer
    Optimizer --> NeuralNets
```

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:1-309](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:1-306]()

## Package Structure

Distributed training requires three RLMatrix packages:

| Package | Purpose | Dependencies |
|---------|---------|--------------|
| `RLMatrix.Common.Remote` | Shared DTOs and SignalR client infrastructure | `RLMatrix.Common`, `Microsoft.AspNetCore.SignalR.Client`, `Microsoft.AspNetCore.SignalR.Protocols.MessagePack` |
| `RLMatrix.Remote` | Remote rollout agent implementations | `RLMatrix.Common.Remote` |
| `RLMatrix.Server` | SignalR hub and server-side agent hosting | `RLMatrix`, `RLMatrix.Remote`, `Microsoft.AspNetCore.SignalR` |

The `RLMatrix.Common.Remote` package provides the foundational types for network communication, including data transfer objects (DTOs) that serialize states, actions, and transitions. The `RLMatrix.Remote` package contains the client-side `RemoteDiscreteRolloutAgent` and `RemoteContinuousRolloutAgent` classes. The `RLMatrix.Server` package hosts the SignalR hub and integrates with the core RLMatrix agents.

Sources: [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:1-57](), [src/RLMatrix.Remote/RLMatrix.Remote.csproj:1-46](), [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68]()

## Remote Rollout Agents

The client-side remote agents manage local environments and communicate with the server for action selection and model updates.

### RemoteDiscreteRolloutAgent

`RemoteDiscreteRolloutAgent<TState>` handles environments with discrete action spaces. It implements `IDiscreteRolloutAgent<TState>`.

**Key Components:**

- **`HubConnection _connection`**: SignalR connection to the server hub
- **`Dictionary<Guid, IEnvironmentAsync<TState>> _environments`**: Maps environment GUIDs to environment instances
- **`Dictionary<Guid, Episode<TState>> _envPairs`**: Episode tracking per environment

**Constructor:**

```csharp
public RemoteDiscreteRolloutAgent(string hubUrl, IAgentOptions options, 
    IEnumerable<IEnvironmentAsync<TState>> environments)
```

The constructor creates a `HubConnection` using `HubConnectionBuilder`, configures MessagePack serialization, assigns unique GUIDs to each environment, and initializes the connection with the server.

[src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:20-42]()

**Initialization Flow:**

```mermaid
sequenceDiagram
    participant Client as RemoteDiscreteRolloutAgent
    participant Builder as HubConnectionBuilder
    participant Hub as SignalR Hub Server
    participant Server as Server-Side Agent
    
    Client->>Builder: new HubConnectionBuilder()<br/>.WithUrl(hubUrl)<br/>.AddMessagePackProtocol()
    Builder-->>Client: HubConnection
    Client->>Hub: StartAsync()
    Hub-->>Client: Connection established
    Client->>Client: Extract actionSizes and stateSizes<br/>from first environment
    Client->>Client: Convert options to AgentOptionsDTO<br/>Convert stateSizes to StateSizesDTO
    Client->>Hub: InvokeAsync("Initialize", optsDTO,<br/>actionSizes, continuousActionBounds,<br/>stateSizesDTO)
    Hub->>Server: Initialize agent with parameters
    Server-->>Hub: Agent initialized
    Hub-->>Client: Initialization complete
```

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:44-55]()

### RemoteContinuousRolloutAgent

`RemoteContinuousRolloutAgent<TState>` handles environments with continuous action spaces (or mixed discrete/continuous). It implements `IContinuousRolloutAgent<TState>`.

The structure is similar to `RemoteDiscreteRolloutAgent`, but it extracts both `DiscreteActionSize` and `ContinuousActionBounds` from the first environment and passes them to the server during initialization.

[src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:21-48]()

## Training Step Protocol

Both remote agents implement the same training protocol through their `Step()` method (async) and `StepSync()` method (synchronous). The protocol coordinates environment interaction with server-side learning.

**Training Step Workflow:**

```mermaid
sequenceDiagram
    participant Env as Local Environments
    participant Agent as RemoteRolloutAgent
    participant Hub as SignalR Hub
    participant Server as Server-Side Agent
    
    Note over Agent: 1. State Collection
    Agent->>Env: GetCurrentState() for all envs
    Env-->>Agent: States (TState)
    Agent->>Agent: DeepCopy states<br/>Create list of (Guid, TState)
    
    Note over Agent,Server: 2. Action Selection
    Agent->>Agent: PackList() states to DTOs
    Agent->>Hub: InvokeAsync("SelectActions",<br/>stateInfoDTOs, isTraining)
    Hub->>Server: Request actions
    Server->>Server: Batch inference on neural network
    Server-->>Hub: ActionResponseDTO
    Hub-->>Agent: Dictionary<Guid, actions>
    
    Note over Agent: 3. Environment Step
    Agent->>Env: Step(actions) for all envs
    Env-->>Agent: (reward, isDone)
    Agent->>Env: GetCurrentState() for next states
    Env-->>Agent: Next states
    
    Note over Agent: 4. Episode Management
    Agent->>Agent: AddTransition to Episode<TState><br/>Check for completed episodes
    
    Note over Agent,Server: 5. Transition Upload
    alt Episode completed
        Agent->>Agent: Extract completed transitions<br/>Convert to TransitionPortable<TState>
        Agent->>Hub: InvokeAsync("UploadTransitions",<br/>transitionList.ToDTOList())
        Hub->>Server: Store in experience replay buffer
    end
    
    Note over Agent,Server: 6. State Reset
    Agent->>Hub: InvokeAsync("ResetStates",<br/>completedEpisodes)
    Hub->>Server: Clear RNN memory for completed envs
    
    Note over Server: 7. Optimization
    alt isTraining
        Agent->>Hub: InvokeAsync("OptimizeModel")
        Hub->>Server: Trigger optimization step
        Server->>Server: Sample from replay buffer<br/>Compute losses<br/>Update neural networks
    end
```

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-131](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:50-124]()

### Key Protocol Methods

The remote agents invoke the following SignalR hub methods:

| Method | Parameters | Purpose |
|--------|------------|---------|
| `Initialize` | `AgentOptionsDTO`, `actionSizes`, `continuousActionBounds`, `StateSizesDTO` | Initialize the server-side agent with configuration and environment specifications |
| `SelectActions` | `List<StateInfoDTO>`, `isTraining` | Request action selections for a batch of environment states |
| `UploadTransitions` | `List<TransitionDTO>` | Upload completed episode transitions to the server's experience replay buffer |
| `ResetStates` | `List<(Guid, bool)>` | Notify server to reset RNN memory states for environments that completed episodes |
| `OptimizeModel` | None | Trigger one optimization step on the server (sample from replay buffer and update networks) |

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:44-131]()

### State Deep Copying

The remote agents perform deep copies of states before sending them to the server to prevent race conditions when environments update their internal state during async operations:

[src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:235-253]()

This `DeepCopy` method handles both 1D (`float[]`) and 2D (`float[,]`) state arrays.

## Data Transfer Objects (DTOs)

The `RLMatrix.Common.Remote` package defines DTOs for serializing data across the network using MessagePack:

| DTO | Purpose |
|-----|---------|
| `AgentOptionsDTO` | Serialized `PPOAgentOptions` or `DQNAgentOptions` |
| `StateSizesDTO` | Serialized `OneOf<int, (int, int)>` state dimensions |
| `StateInfoDTO` | Pair of environment GUID and serialized state |
| `TransitionDTO` | Serialized `TransitionPortable<TState>` |
| `ActionResponseDTO` | Dictionary mapping environment GUIDs to actions |

The conversion methods (e.g., `ToAgentOptionsDTO()`, `PackList()`, `ToDTOList()`) are extension methods in the `RLMatrix.Common.Remote` namespace that handle the serialization logic.

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:44-55](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:202-210]()

## Server-Side Setup

The `RLMatrix.Server` package provides the SignalR hub infrastructure. The server must:

1. Host an ASP.NET Core application with SignalR configured
2. Map the SignalR hub to the endpoint `/rlmatrixhub`
3. Configure MessagePack protocol for efficient serialization
4. Instantiate the server-side RL agent (PPO or DQN) when clients initialize

The server maintains:
- A mapping of client connections to agent instances
- Experience replay buffers for each agent
- Neural network models (typically on GPU)
- RNN memory states keyed by environment GUID

Sources: [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68]()

## Example Usage

The CartPole networked example demonstrates distributed training setup:

**Client-Side Code:**

```csharp
var optsppo = new PPOAgentOptions(
    batchSize: 4,
    memorySize: 10000,
    gamma: 0.99f,
    // ... other options
);

var env = new List<IContinuousEnvironmentAsync<float[]>> { 
    new TrivialContinuousEnvironmentAsync() 
};

var agent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    env
);

for (int i = 0; i < 20000; i++)
{
    await agent.Step();
}
```

This creates a remote agent that connects to a server at `http://127.0.0.1:5006/rlmatrixhub`, initializes a PPO agent on the server, and runs 20,000 training steps with the local environment.

Sources: [examples/Networked/CartPole-v1-Client/Program.cs:1-63]()

## Model Persistence

Remote agents support model save/load operations, which are proxied to the server:

```csharp
await agent.Save();  // Save model on server
await agent.Load();  // Load model on server
```

Note that path-based save/load methods (`Save(string path)` / `Load(string path)`) are not supported in remote mode. The console output will indicate this limitation, and the operations will fall back to default save/load behavior on the server.

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:262-307](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:259-304]()

## Performance Considerations

**Network Overhead:**
- Each `Step()` call involves 4 network round-trips: SelectActions, UploadTransitions, ResetStates, OptimizeModel
- MessagePack protocol minimizes serialization overhead
- State deep copying adds CPU cost but prevents concurrency issues

**Batching:**
- The `SelectActions` method processes all environments in a single batch for efficient GPU inference
- Multiple clients can connect to the same server, enabling horizontal scaling of environment execution

**Synchronous vs Asynchronous:**
- `Step()` uses async/await for I/O-bound operations
- `StepSync()` blocks on network calls, useful for environments that require synchronous execution (e.g., game engines)

Sources: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-201](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:50-194]()

## Multi-Client Scenarios

Multiple client machines can connect to the same server simultaneously:

```csharp
// Client 1
var agent1 = new RemoteDiscreteRolloutAgent<float[]>(
    "http://server:5006/rlmatrixhub", options, env1
);

// Client 2 (different machine)
var agent2 = new RemoteDiscreteRolloutAgent<float[]>(
    "http://server:5006/rlmatrixhub", options, env2
);
```

Each client contributes experience to the shared server-side replay buffer, enabling massively parallel environment interaction. The server aggregates transitions from all clients and performs centralized learning.

Sources: [examples/Networked/CartPole-v1-Client/Program.cs:47-63]()

---

# Page: Multi-Environment Parallelization

# Multi-Environment Parallelization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



This page explains how to train reinforcement learning agents using multiple parallel environments in RLMatrix. Multi-environment parallelization significantly improves sample efficiency and training speed by collecting experiences from many environment instances simultaneously while using a single shared agent.

For information about local vs remote training architectures, see [Local Training](#4.1) and [Distributed Training](#4.2). For details on observation pooling mechanics within individual environments, see [Observation Pooling](#2.4).

---

## Purpose and Benefits

Multi-environment parallelization allows a single agent to interact with multiple independent environment instances in parallel. Each environment maintains its own state and produces transitions independently, but all environments share the same policy network and training process.

**Key Benefits:**
- **Sample Efficiency**: Collect N times more experiences per training step (where N = number of environments)
- **Training Speed**: Amortize neural network inference costs across batched environment queries
- **Exploration Diversity**: Different environments explore different trajectories simultaneously
- **Stability**: Reduces correlation between consecutive experiences in the replay buffer

**Performance Scaling:**
| Environments | Samples/Second | Training Time | GPU Utilization |
|--------------|----------------|---------------|-----------------|
| 1 | Baseline | Baseline | Low (~10-20%) |
| 10 | ~8-9x | ~11% of baseline | Medium (~40-60%) |
| 100 | ~70-80x | ~1.3% of baseline | High (~80-95%) |

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Rollout Agent Layer"
        RolloutAgent["LocalDiscreteRolloutAgent&lt;TState&gt;<br/>or LocalContinuousRolloutAgent&lt;TState&gt;"]
        EnvDict["_environments:<br/>Dictionary&lt;Guid, IEnvironmentAsync&gt;"]
        EpisodeDict["_ennvPairs:<br/>Dictionary&lt;Guid, Episode&lt;TState&gt;&gt;"]
    end
    
    subgraph "Environment Instances"
        Env1["Environment 1<br/>Guid: xxx-1<br/>Independent State"]
        Env2["Environment 2<br/>Guid: xxx-2<br/>Independent State"]
        EnvN["Environment N<br/>Guid: xxx-N<br/>Independent State"]
    end
    
    subgraph "Shared Agent"
        ProxyAgent["LocalDiscretePPOAgent<br/>or LocalDiscreteQAgent<br/>(Single Shared Instance)"]
        Networks["Actor-Critic Networks<br/>(Shared Parameters)"]
        MemoryStore["memoriesStore:<br/>Dictionary&lt;Guid, Memory&gt;<br/>(RNN States)"]
    end
    
    subgraph "Episode Management"
        Episode1["Episode&lt;TState&gt; #1<br/>Transition Chain<br/>cumulativeReward"]
        Episode2["Episode&lt;TState&gt; #2<br/>Transition Chain<br/>cumulativeReward"]
        EpisodeN["Episode&lt;TState&gt; #N<br/>Transition Chain<br/>cumulativeReward"]
    end
    
    RolloutAgent --> EnvDict
    RolloutAgent --> EpisodeDict
    RolloutAgent --> ProxyAgent
    
    EnvDict --> Env1
    EnvDict --> Env2
    EnvDict --> EnvN
    
    EpisodeDict --> Episode1
    EpisodeDict --> Episode2
    EpisodeDict --> EpisodeN
    
    ProxyAgent --> Networks
    ProxyAgent --> MemoryStore
    
    Env1 -.->|"GetCurrentState()"| Episode1
    Env2 -.->|"GetCurrentState()"| Episode2
    EnvN -.->|"GetCurrentState()"| EpisodeN
```

**Diagram: Multi-Environment Architecture with Shared Agent**

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-43](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:15-31]()

---

## Environment Management

### Environment Initialization

Rollout agents accept an enumerable collection of environment instances during construction. Each environment receives a unique GUID identifier for tracking:

```csharp
// Discrete environments
public LocalDiscreteRolloutAgent(PPOAgentOptions options, IEnumerable<IEnvironmentAsync<TState>> environments)
{
    _environments = environments.ToDictionary(env => Guid.NewGuid(), env => env);
    _ennvPairs = _environments.ToDictionary(pair => pair.Key, pair => new Episode<TState>());
    _agent = new LocalDiscretePPOAgent<TState>(options, environments.First().actionSize, environments.First().stateSize);
}
```

**Key Data Structures:**
- `_environments`: Maps GUID → Environment instance
- `_ennvPairs`: Maps GUID → Episode tracker
- `_agent`: Single shared agent instance

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:37-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:26-31]()

### Environment Dictionary Structure

```mermaid
graph LR
    subgraph "Dictionary&lt;Guid, IEnvironmentAsync&lt;TState&gt;&gt;"
        GUID1["Guid: 3f2a5b7c-..."]
        GUID2["Guid: 8d1e4f9a-..."]
        GUIDN["Guid: 7c9b2e1f-..."]
    end
    
    subgraph "Environment Instances"
        ENV1["BallBalanceEnv #1<br/>Ball, Head RigidBody3D<br/>poolingHelper"]
        ENV2["BallBalanceEnv #2<br/>Ball, Head RigidBody3D<br/>poolingHelper"]
        ENVN["BallBalanceEnv #N<br/>Ball, Head RigidBody3D<br/>poolingHelper"]
    end
    
    subgraph "Episode Trackers"
        EP1["Episode&lt;float[]&gt; #1<br/>CompletedEpisodes<br/>cumulativeReward"]
        EP2["Episode&lt;float[]&gt; #2<br/>CompletedEpisodes<br/>cumulativeReward"]
        EPN["Episode&lt;float[]&gt; #N<br/>CompletedEpisodes<br/>cumulativeReward"]
    end
    
    GUID1 --> ENV1
    GUID2 --> ENV2
    GUIDN --> ENVN
    
    GUID1 -.-> EP1
    GUID2 -.-> EP2
    GUIDN -.-> EPN
```

**Diagram: GUID-Based Environment and Episode Tracking**

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:17-19]()

---

## Batch Processing Flow

### Step Execution Pipeline

The `Step()` method orchestrates parallel interaction with all environments through a batched pipeline:

```mermaid
sequenceDiagram
    participant Rollout as LocalDiscreteRolloutAgent
    participant Envs as N Environments
    participant Agent as LocalDiscretePPOAgent
    participant Network as Neural Network
    participant Memory as Replay Buffer
    
    Note over Rollout: 1. State Collection Phase
    Rollout->>Envs: GetStateAsync() × N (parallel)
    Envs-->>Rollout: List<(Guid, TState)>
    
    Note over Rollout: 2. Batch Action Selection
    Rollout->>Agent: SelectActionsBatchAsync(stateList)
    Agent->>Network: forward(stateBatch) [Single GPU Call]
    Network-->>Agent: actionBatch
    Agent-->>Rollout: Dictionary<Guid, int[]>
    
    Note over Rollout: 3. Environment Step Phase
    Rollout->>Envs: Step(action) × N (parallel)
    Envs-->>Rollout: (reward, isDone) × N
    
    Note over Rollout: 4. Next State Collection
    Rollout->>Envs: GetStateAsync() × N (parallel)
    Envs-->>Rollout: List<(Guid, TState)>
    
    Note over Rollout: 5. Transition Processing
    Rollout->>Rollout: Build TransitionPortable × N
    alt Episode Complete
        Rollout->>Memory: UploadTransitionsAsync(completed)
    end
    
    Note over Rollout: 6. State Reset
    Rollout->>Agent: ResetStates(completedEpisodes)
    
    Note over Rollout: 7. Model Optimization
    alt isTraining == true
        Rollout->>Agent: OptimizeModelAsync()
        Agent->>Network: backward() + update()
    end
```

**Diagram: Batched Multi-Environment Step Pipeline**

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()

### State Collection Phase

All environments are queried for their current state in parallel using async tasks:

```csharp
List<Task<(Guid environmentId, TState state)>> stateTaskList = new List<Task<(Guid environmentId, TState state)>>();
foreach (var env in _environments)
{
    var stateTask = GetStateAsync(env.Key, env.Value);
    stateTaskList.Add(stateTask);
}
var stateResults = await Task.WhenAll(stateTaskList);
```

**Key Implementation Details:**
- Deep copy of states to prevent mutation: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:237-255]()
- Supports both `float[]` and `float[,]` state representations
- Uses `Task.WhenAll()` for concurrent execution

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58]()

### Batch Action Selection

States from all environments are bundled into a single batch for efficient neural network inference:

```csharp
List<(Guid environmentId, TState state)> payload = stateResults.ToList();
var actions = await _agent.SelectActionsBatchAsync(payload, isTraining);
// Returns: Dictionary<Guid, int[]> mapping each environment to its actions
```

**Batch Processing Benefits:**
- Single GPU kernel launch for all environments
- Efficient CUDA memory transfers
- Maximizes GPU utilization
- Reduces per-environment inference overhead

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61]()

### Environment Step Phase

Actions are dispatched to environments in parallel:

```csharp
List<Task<(Guid environmentId, (float, bool) reward)>> rewardTaskList = new List<Task<(Guid environmentId, (float, bool) reward)>>();
foreach (var action in actions)
{
    var env = _environments[action.Key];
    var rewardTask = env.Step(action.Value)
        .ContinueWith(t => (action.Key, t.Result));
    rewardTaskList.Add(rewardTask);
}
await Task.WhenAll(rewardTaskList);
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:63-72]()

---

## Episode Lifecycle Management

### Episode Tracking Structure

Each environment has an associated `Episode<TState>` object that accumulates transitions and tracks cumulative rewards:

```mermaid
graph TB
    subgraph "Episode&lt;TState&gt; Object"
        CompletedEps["CompletedEpisodes:<br/>List&lt;TransitionPortable&lt;TState&gt;&gt;"]
        CumulativeRwd["cumulativeReward: double"]
        LastTrans["lastTransition:<br/>TransitionInMemory&lt;TState&gt;"]
    end
    
    subgraph "Transition Chain"
        T1["Transition t=1<br/>state, action, reward<br/>previousTransition: null"]
        T2["Transition t=2<br/>state, action, reward<br/>previousTransition: T1"]
        T3["Transition t=3<br/>state, action, reward<br/>previousTransition: T2"]
        TN["Transition t=N<br/>state, action, reward<br/>previousTransition: T(N-1)<br/>nextTransition: null"]
    end
    
    CompletedEps --> T1
    CompletedEps --> T2
    CompletedEps --> T3
    CompletedEps --> TN
    
    T1 --> T2
    T2 --> T3
    T3 --> TN
    
    LastTrans --> TN
    
    CumulativeRwd -.->|"Sum of all rewards"| T1
    CumulativeRwd -.->|"in episode"| TN
```

**Diagram: Episode and Transition Chain Structure**

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:86-108]()

### Transition Accumulation

After each step, transitions are added to the episode tracker:

```csharp
foreach (var env in _environments)
{
    var key = env.Key;
    var episode = _ennvPairs[key];
    var state = stateResults.First(x => x.environmentId == key).state;
    var action = actions[key];
    var reward = stepResult.reward.Item1;
    var isDone = stepResult.reward.Item2;
    
    episode.AddTransition(state, isDone, action, null, reward);
    
    if (isDone)
    {
        foreach (var transition in episode.CompletedEpisodes)
        {
            transitionsToShip.Add(transition);
        }
        rewards.Add(episode.cumulativeReward);
        episode.CompletedEpisodes.Clear();
        completedEpisodes.Add((key, true));
    }
}
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:86-108]()

### Episode Completion Handling

When an episode completes (`isDone == true`):

1. **Transition Upload**: All transitions in the completed episode are uploaded to the replay buffer
2. **Reward Tracking**: Cumulative reward is recorded
3. **State Reset**: Environment-specific states are reset (e.g., RNN hidden states)
4. **Memory Cleanup**: Episode's completed transitions list is cleared

```csharp
if (transitionsToShip.Count > 0)
{
    if (isTraining)
    {
        await _agent.UploadTransitionsAsync(transitionsToShip.ToList());
    }
}
await _agent.ResetStates(completedEpisodes);
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-127]()

---

## Performance Considerations

### Batch Size Configuration

The batch size for model optimization should match the number of parallel environments for optimal performance:

```csharp
var optsppo = new PPOAgentOptions(
    batchSize: 64,  // Should match or be divisible by environment count
    memorySize: 10000,
    // ... other options
);
```

**Batch Size Guidelines:**
- **Too Small**: Under-utilizes GPU, frequent optimization overhead
- **Too Large**: Memory constraints, delayed policy updates
- **Optimal**: Equal to number of parallel environments or a multiple thereof

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:17-32]()

### Memory Management

Multi-environment training can accumulate significant memory if not managed properly:

**Memory Cleanup in Evaluation Mode:**
```csharp
if (!isTraining)
{
    // Periodic cleanup to prevent memory leaks in evaluation mode
    if (_agent is IHasMemory<TState> memoryAgent &&
        memoryAgent.Memory.Length > 10000)
    {
        memoryAgent.Memory.ClearMemory();
    }
    return;
}
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]()

### Optimization Frequency

Model optimization occurs once per step, processing accumulated experiences from all environments:

```mermaid
graph LR
    subgraph "Single Training Step"
        S1["100 Envs<br/>Collect States"]
        S2["Batch Action<br/>Selection<br/>(1 GPU call)"]
        S3["100 Envs<br/>Execute Actions"]
        S4["Collect<br/>Transitions"]
        S5["Upload to<br/>Replay Buffer"]
        S6["OptimizeModelAsync()<br/>(if batch full)"]
    end
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 -.->|"Next Step"| S1
```

**Diagram: Single Training Step with 100 Environments**

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()

### Minibatching for Large Environment Counts

For very large numbers of environments, PPO supports minibatching to fit within GPU memory:

```csharp
var options = new PPOAgentOptions(
    batchSize: 256,           // Total batch size (completed episodes)
    minibatchSize: 64,        // Minibatch size for gradient updates
    ppoEpochs: 10             // Epochs per optimization
);
```

The optimization loop processes minibatches:
- Shuffles indices at the start of each epoch
- Iterates through minibatches of size `minibatchSize`
- Performs gradient updates on each minibatch

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544]()

---

## Observation Pooling Integration

When using observation pooling (see [Observation Pooling](#2.4)), each environment maintains its own `RLMatrixPoolingHelper` instance:

```csharp
// From BallBalanceEnv.cs
private int poolingRate = 1;
private RLMatrixPoolingHelper poolingHelper;

public void Initialize(int poolingRate = 1)
{
    this.poolingRate = poolingRate;
    poolingHelper = new RLMatrixPoolingHelper(poolingRate, ContinuousActionBounds.Length, GetObservations);
    StateSize = poolingRate * 8;  // 8 base observations × pooling rate
}
```

**Per-Environment Pooling:**
- Each environment independently pools observations
- Pooling rate can differ between environments (though typically uniform)
- Ghost steps maintain pooling buffer between RL steps

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:13-42]()

### Ghost Steps for Pooling Synchronization

In game engine integrations, "ghost steps" maintain observation pools between RL steps:

```csharp
private void PerformStep()
{
    if (stepCounter % poolingRate == poolingRate - 1)
    {
        // Actual RL step
        myAgent.StepSync(true);
    }
    else
    {
        // Ghost step: update pooling buffers without RL decision
        foreach (var env in myEnvs)
        {
            env.GhostStep();
        }
    }
    stepCounter = (stepCounter + 1) % poolingRate;
}
```

**Ghost Step Flow:**
1. Physics simulation continues
2. Observations are collected into pooling buffer
3. Last action is repeated
4. No new RL decision is made

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156]()

---

## Practical Example: BallBalance

The BallBalance Godot example demonstrates multi-environment parallelization with 100 concurrent environments:

### Environment Setup

```csharp
private List<BallBalanceEnv> myEnvs;

public override void _Ready()
{
    myEnvs = GetAllChildrenOfType<BallBalanceEnv>(this).ToList();
    InitializeEnvironments();
    _ = InitializeAgent();
}

private void InitializeEnvironments()
{
    foreach (var env in myEnvs)
    {
        env.Initialize(poolingRate);
    }
}
```

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:38-88]()

### Agent Initialization

```csharp
private async Task InitializeAgent()
{
    await Task.Run(() =>
    {
        // Local mode: all environments on same machine
        myAgent = new LocalContinuousRolloutAgent<float[]>(optsppo, myEnvs);
        
        // Remote mode alternative (commented out):
        // myAgent = new RemoteContinuousRolloutAgent<float[]>("http://127.0.0.1:5006/rlmatrixhub", optsppo, myEnvs);
    });
}
```

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:90-102]()

### Performance Configuration

```mermaid
graph TB
    subgraph "BallBalance Configuration"
        Envs["100 Environments<br/>(scene.tscn)"]
        PoolRate["poolingRate: 10<br/>(temporal window)"]
        TimeScale["timeScale: 2.0<br/>(physics speedup)"]
        StepInt["stepInterval: 0.02<br/>(50 Hz base rate)"]
    end
    
    subgraph "PPO Options"
        BatchSize["batchSize: 64<br/>(episodes)"]
        MemSize["memorySize: 10000"]
        LR["lr: 1e-3"]
        Width["width: 128"]
        Depth["depth: 2"]
        Epochs["ppoEpochs: 10"]
    end
    
    subgraph "Performance Metrics"
        SamplesPerSec["~7000-8000<br/>samples/second"]
        TrainTime["~3-4 hours<br/>to convergence"]
        GPUUtil["~85-95%<br/>GPU utilization"]
    end
    
    Envs --> SamplesPerSec
    PoolRate --> SamplesPerSec
    TimeScale --> TrainTime
    
    BatchSize --> TrainTime
    Epochs --> GPUUtil
```

**Diagram: BallBalance Performance Configuration**

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:13-32](), [examples/Godot/BallBalance/scene.tscn:8-9]()

### Scene Structure

The Godot scene file defines 100 `BallBalanceEnv` instances:

```
[node name="Scene" type="Node3D"]
script = ExtResource("1_ybubf")
poolingRate = 10
timeScale = 2.0

[node name="BallBalanceEnv" parent="." ...]
[node name="BallBalanceEnv2" parent="." ...]
[node name="BallBalanceEnv3" parent="." ...]
...
[node name="BallBalanceEnv100" parent="." ...]
```

Each environment instance has:
- Independent `Ball` and `Head` RigidBody3D physics objects
- Unique spatial position in the scene
- Own `RLMatrixPoolingHelper` instance

Sources: [examples/Godot/BallBalance/scene.tscn:1-22]()

---

## Synchronous vs Asynchronous Execution

### Asynchronous Step (Recommended)

```csharp
public async Task Step(bool isTraining = true)
{
    // Parallel state collection
    var stateResults = await Task.WhenAll(stateTaskList);
    
    // Batch action selection
    var actions = await _agent.SelectActionsBatchAsync(payload, isTraining);
    
    // Parallel environment steps
    await Task.WhenAll(rewardTaskList);
    
    // Model optimization
    await _agent.OptimizeModelAsync();
}
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()

### Synchronous Step (Game Engine Compatibility)

For game engines that don't support async/await (e.g., Unity, older Godot versions):

```csharp
public void StepSync(bool isTraining = true)
{
    // Synchronous state collection
    List<(Guid environmentId, TState state)> stateResults = new List<(Guid environmentId, TState state)>();
    foreach (var env in _environments)
    {
        var state = GetStateSync(env.Key, env.Value);
        stateResults.Add(state);
    }
    
    // Synchronous action selection
    var actions = GetActionsBatchSync(stateResults, isTraining);
    
    // ... rest of synchronous pipeline
}
```

**Trade-offs:**
- **Async**: Better CPU utilization, non-blocking
- **Sync**: Simpler integration, deterministic frame timing

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:142-205]()

---

## Best Practices

### Environment Count Selection

| Use Case | Recommended Count | Rationale |
|----------|------------------|-----------|
| Development/Debugging | 1-4 | Easy to visualize and debug |
| Local Training (CPU) | 10-20 | Balance CPU overhead |
| Local Training (GPU) | 50-200 | Maximize GPU utilization |
| Distributed Training | 100-1000+ | Leverage multiple machines |

### State Representation

Ensure state consistency across environments:
- Use fixed-size arrays (`float[]` or `float[,]`)
- Normalize observations consistently
- Avoid environment-specific state artifacts

### Episode Length Management

Different environments complete episodes at different times:
- Shorter episodes provide faster feedback
- Longer episodes reduce policy update frequency
- Mix of episode lengths is natural and acceptable

### RNN State Management

For recurrent policies, the proxy agent maintains separate hidden states per environment:

```csharp
// From LocalDiscretePPOAgent
protected Dictionary<Guid, Memory> memoriesStore = new Dictionary<Guid, Memory>();

public async Task ResetStates(List<(Guid environmentId, bool done)> doneEnvironments)
{
    foreach (var (envId, done) in doneEnvironments)
    {
        if (done && memoriesStore.ContainsKey(envId))
        {
            memoriesStore.Remove(envId);  // Clear RNN state for completed episode
        }
    }
}
```

This ensures temporal coherence within each environment's episode while maintaining independence across environments.

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:126]()

---

## Common Pitfalls

### 1. Insufficient Batch Size

**Problem**: `batchSize < numEnvironments` causes optimization delays
**Solution**: Set `batchSize >= numEnvironments` or use minibatching

### 2. Memory Leaks in Evaluation Mode

**Problem**: Transitions accumulate without optimization
**Solution**: Implement periodic cleanup (see [Memory Management](#memory-management))

### 3. State Mutation

**Problem**: Environments share state references, causing interference
**Solution**: Deep copy states in `GetStateAsync()` (already implemented)

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:237-255]()

### 4. Unbalanced Episode Lengths

**Problem**: Some environments complete episodes much faster than others
**Solution**: This is normal and acceptable; the system handles it automatically through GUID-based tracking

---

## Summary

Multi-environment parallelization in RLMatrix:
- Uses `LocalDiscreteRolloutAgent` / `LocalContinuousRolloutAgent` to manage N environments
- Each environment has unique GUID for tracking
- Batch processing maximizes GPU utilization
- Episode lifecycle managed independently per environment
- Supports both async and sync execution modes
- Scales efficiently from 1 to 1000+ environments

For remote training with distributed environments across multiple machines, see [Distributed Training](#4.2).

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-298](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:15-283](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

# Page: PPO (Proximal Policy Optimization)

# PPO (Proximal Policy Optimization)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



This page documents the Proximal Policy Optimization (PPO) algorithm implementation in RLMatrix, including the actor-critic architecture, optimization process, configuration options, and integration with the training system. PPO is an on-policy reinforcement learning algorithm that uses clipped surrogate objectives to enable stable policy updates.

For detailed information about PPO hyperparameters and configuration, see [PPO Configuration (PPOAgentOptions)](#5.2). For information about recurrent policy networks and memory state management, see [RNN Support in PPO](#5.3). For the underlying mathematical details of the optimization loop, see [PPO Algorithm Details](#5.1).

## Overview

PPO in RLMatrix is implemented as a modular, composable system that supports both discrete and continuous action spaces. The implementation centers around the `PPOOptimize<T>` class, which handles the core optimization loop including advantage estimation, policy clipping, and value function updates.

**Key Features:**
- Actor-critic architecture with separate policy and value networks
- Generalized Advantage Estimation (GAE) for variance reduction
- Clipped surrogate objective for stable policy updates
- Value function clipping to prevent excessive updates
- Support for discrete and continuous action spaces
- Optional recurrent neural networks (RNN) for partial observability
- Minibatch optimization for memory efficiency
- GAIL integration for imitation learning

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:1-641](), [src/RLMatrix.Common/PPOAgentOptions.cs:1-147]()

## Actor-Critic Architecture

```mermaid
graph TB
    subgraph "PPOOptimize<T>"
        ActorNet["actorNet<br/>(PPOActorNet)"]
        CriticNet["criticNet<br/>(PPOCriticNet)"]
        ActorOpt["actorOptimizer<br/>(OptimizerHelper)"]
        CriticOpt["criticOptimizer<br/>(OptimizerHelper)"]
        ActorSched["actorLrScheduler<br/>(LRScheduler)"]
        CriticSched["criticLrScheduler<br/>(LRScheduler)"]
    end
    
    subgraph "Actor Network Operations"
        GetLogProb["actorNet.get_log_prob()<br/>Returns log probability"]
        GetLogProbEntropy["actorNet.get_log_prob_entropy()<br/>Returns (log_prob, entropy)"]
    end
    
    subgraph "Critic Network Operations"
        CriticForward["criticNet.forward()<br/>Returns state value"]
    end
    
    subgraph "Training Process"
        StateBatch["stateBatch<br/>(Tensor)"]
        ActionBatch["actionBatch<br/>(Tensor)"]
        Advantages["advantages<br/>(Tensor)"]
        DiscountedRewards["discountedRewards<br/>(Tensor)"]
    end
    
    StateBatch --> GetLogProb
    ActionBatch --> GetLogProb
    StateBatch --> GetLogProbEntropy
    ActionBatch --> GetLogProbEntropy
    StateBatch --> CriticForward
    
    GetLogProb --> ActorNet
    GetLogProbEntropy --> ActorNet
    CriticForward --> CriticNet
    
    ActorNet --> ActorOpt
    CriticNet --> CriticOpt
    ActorOpt --> ActorSched
    CriticOpt --> CriticSched
    
    Advantages -.-> GetLogProbEntropy
    DiscountedRewards -.-> CriticForward
```

PPO uses separate neural networks for the actor (policy) and critic (value function). The actor network outputs action probabilities (discrete) or action distributions (continuous), while the critic estimates the state value function V(s).

**Network Interfaces:**
- `PPOActorNet`: Provides `get_log_prob(states, actions)` and `get_log_prob_entropy(states, actions)` methods
- `PPOCriticNet`: Provides `forward(states)` method returning state values

**Network Creation:**
Networks are created through the `IPPONetProvider<T>` interface, with the default implementation `PPONetProviderBase<T>` providing configurable width, depth, and RNN support.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:16-26](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-65]()

## PPO Agent Types and Factory

```mermaid
graph TB
    subgraph "Factory Method"
        ComposeDiscrete["PPOAgentFactory<T>.ComposeDiscretePPOAgent()"]
        ComposeContinuous["PPOAgentFactory<T>.ComposeContinuousPPOAgent()"]
    end
    
    subgraph "Discrete Agents"
        DiscretePPO["DiscretePPOAgent<T><br/>Non-recurrent"]
        DiscreteRecurrent["DiscreteRecurrentPPOAgent<T><br/>RNN support"]
    end
    
    subgraph "Continuous Agents"
        ContinuousPPO["ContinuousPPOAgent<T><br/>Non-recurrent"]
        ContinuousRecurrent["ContinuousRecurrentPPOAgent<T><br/>RNN support"]
    end
    
    subgraph "Shared Components"
        Options["PPOAgentOptions"]
        NetProvider["IPPONetProvider<T>"]
        OptimizeComponent["PPOOptimize<T>"]
        Memory["ReplayMemory<T>"]
    end
    
    ComposeDiscrete --> Options
    ComposeDiscrete --> NetProvider
    ComposeDiscrete --> OptimizeComponent
    ComposeDiscrete --> Memory
    
    ComposeContinuous --> Options
    ComposeContinuous --> NetProvider
    ComposeContinuous --> OptimizeComponent
    ComposeContinuous --> Memory
    
    Options -- "UseRNN == false" --> DiscretePPO
    Options -- "UseRNN == true" --> DiscreteRecurrent
    Options -- "UseRNN == false" --> ContinuousPPO
    Options -- "UseRNN == true" --> ContinuousRecurrent
    
    DiscretePPO --> OptimizeComponent
    DiscreteRecurrent --> OptimizeComponent
    ContinuousPPO --> OptimizeComponent
    ContinuousRecurrent --> OptimizeComponent
```

PPO agents are created using static factory methods in `PPOAgentFactory<T>`. The factory selects the appropriate agent type based on the `UseRNN` flag in `PPOAgentOptions`:

- **`ComposeDiscretePPOAgent()`**: Creates agents for discrete action spaces, returning either `DiscretePPOAgent<T>` or `DiscreteRecurrentPPOAgent<T>`
- **`ComposeContinuousPPOAgent()`**: Creates agents for continuous action spaces, returning either `ContinuousPPOAgent<T>` or `ContinuousRecurrentPPOAgent<T>`

All agent types share the same `PPOOptimize<T>` optimization component, which handles the core PPO algorithm regardless of action space type or RNN usage.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126]()

## Core Optimization Loop

The PPO optimization process is implemented in the `Optimize()` method of `PPOOptimize<T>`. The high-level flow:

```mermaid
graph TB
    Start["Optimize(IMemory<T> replayBuffer)"]
    CheckGAIL{"myGAIL != null"}
    CheckSize{"replayBuffer.NumEpisodes >= BatchSize"}
    CheckRNN{"UseRNN"}
    CheckMinibatch{"MinibatchSize > 1"}
    
    OptimizeRNN["OptimizeModelRNN()"]
    OptimizeMinibatch["Minibatch Optimization Loop"]
    OptimizeFullBatch["Full-Batch Optimization Loop"]
    
    GAILOpt["myGAIL.OptimiseDiscriminator()"]
    Sample["SampleEntireMemory()"]
    CreateTensors["CreateTensorsFromTransitions()"]
    ComputeAdvantages["DiscountedRewardsAndAdvantages()"]
    
    PPOEpochs["For epoch in PPOEpochs"]
    ActorUpdate["Update Actor Network"]
    CriticUpdate["Update Critic Network"]
    
    LRStep["actorLrScheduler.step()<br/>criticLrScheduler.step()"]
    ClearMemory["replayBuffer.ClearMemory()"]
    
    Start --> CheckGAIL
    CheckGAIL -- "Yes" --> GAILOpt
    CheckGAIL -- "No" --> CheckSize
    GAILOpt --> CheckSize
    
    CheckSize -- "< BatchSize" --> End["Return"]
    CheckSize -- ">= BatchSize" --> CheckRNN
    
    CheckRNN -- "true" --> OptimizeRNN
    CheckRNN -- "false" --> Sample
    
    Sample --> CreateTensors
    CreateTensors --> ComputeAdvantages
    ComputeAdvantages --> CheckMinibatch
    
    CheckMinibatch -- "true" --> OptimizeMinibatch
    CheckMinibatch -- "false" --> OptimizeFullBatch
    
    OptimizeMinibatch --> PPOEpochs
    OptimizeFullBatch --> PPOEpochs
    
    PPOEpochs --> ActorUpdate
    ActorUpdate --> CriticUpdate
    CriticUpdate --> PPOEpochs
    
    OptimizeRNN --> LRStep
    PPOEpochs --> LRStep
    LRStep --> ClearMemory
    ClearMemory --> End
```

**Key Steps:**

1. **GAIL Discriminator Update** (if enabled): Updates the GAIL discriminator before policy optimization
2. **Batch Size Check**: Only optimizes when sufficient episodes are collected (`NumEpisodes >= BatchSize`)
3. **Sampling**: Retrieves entire memory contents via `SampleEntireMemory()`
4. **Tensor Creation**: Converts transitions to GPU tensors via `CreateTensorsFromTransitions()`
5. **Advantage Estimation**: Computes discounted rewards and advantages using GAE
6. **Multi-Epoch Updates**: Performs `PPOEpochs` iterations of actor and critic updates
7. **Learning Rate Scheduling**: Steps both actor and critic LR schedulers
8. **Memory Cleanup**: Clears replay buffer after optimization

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

## Advantage Estimation (GAE)

```mermaid
graph LR
    subgraph "DiscountedRewardsAndAdvantages()"
        Transitions["transitions<br/>(IList<TransitionInMemory<T>>)"]
        Values["values<br/>(Tensor from critic)"]
        
        FindLast["Find last transitions<br/>(nextTransition == null)"]
        
        subgraph "Backward Pass"
            DiscountReward["discountedReward = r + γ * discountedReward"]
            TDError["tdError = r + γ * V(s') - V(s)"]
            GAEUpdate["advantage = tdError + γλ * advantage"]
        end
        
        Normalize["Normalize advantages:<br/>(adv - mean) / (std + 1e-10)"]
        
        Output["Returns:<br/>(discountedRewards, advantages)"]
    end
    
    Transitions --> FindLast
    Values --> FindLast
    FindLast --> DiscountReward
    FindLast --> TDError
    DiscountReward --> GAEUpdate
    TDError --> GAEUpdate
    GAEUpdate --> Normalize
    Normalize --> Output
```

The `DiscountedRewardsAndAdvantages()` method implements Generalized Advantage Estimation (GAE), which provides a bias-variance tradeoff for advantage estimation:

**Algorithm:**
1. Iterate backwards through each episode (from last transition to first)
2. Compute discounted return: `R_t = r_t + γ * R_{t+1}`
3. Compute TD error: `δ_t = r_t + γ * V(s_{t+1}) - V(s_t)`
4. Compute GAE advantage: `A_t = δ_t + γλ * A_{t+1}`
5. Normalize advantages across the batch

**Parameters:**
- `Gamma` (γ): Discount factor for future rewards
- `GaeLambda` (λ): GAE lambda parameter controlling bias-variance tradeoff

Higher λ values (closer to 1) reduce bias but increase variance. Lower λ values (closer to 0) reduce variance but increase bias.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107](), [src/RLMatrix.Common/PPOAgentOptions.cs:34-41]()

## Actor Update (Policy Clipping)

The actor network update implements the clipped surrogate objective, which is the core innovation of PPO:

```mermaid
graph TB
    subgraph "Actor Loss Computation"
        OldPolicy["policyOld = actorNet.get_log_prob().detach()"]
        NewPolicy["(policy, entropy) = actorNet.get_log_prob_entropy()"]
        
        Ratio["ratios = exp(policy - policyOld)"]
        Surr1["surr1 = ratios * advantages"]
        Surr2["surr2 = clamp(ratios, 1-ε, 1+ε) * advantages"]
        
        MinSurr["surr = min(surr1, surr2)"]
        EntropyBonus["entropyBonus = EntropyCoefficient * entropy"]
        
        Loss["actorLoss = -surr.mean() - entropyBonus.mean()"]
    end
    
    subgraph "Optimization"
        ZeroGrad["actorOptimizer.zero_grad()"]
        Backward["actorLoss.backward()"]
        ClipGrad["clip_grad_norm_(actorNet.parameters(), ClipGradNorm)"]
        Step["actorOptimizer.step()"]
    end
    
    OldPolicy --> Ratio
    NewPolicy --> Ratio
    Ratio --> Surr1
    Ratio --> Surr2
    Surr1 --> MinSurr
    Surr2 --> MinSurr
    MinSurr --> Loss
    NewPolicy --> EntropyBonus
    EntropyBonus --> Loss
    
    Loss --> ZeroGrad
    ZeroGrad --> Backward
    Backward --> ClipGrad
    ClipGrad --> Step
```

**Clipping Mechanism:**

The probability ratio `r(θ) = π_θ(a|s) / π_θ_old(a|s)` measures how much the policy has changed. PPO clips this ratio to `[1-ε, 1+ε]` (typically ε=0.2) to prevent excessively large policy updates:

- `surr1 = r(θ) * A(s,a)`: Unclipped objective
- `surr2 = clip(r(θ), 1-ε, 1+ε) * A(s,a)`: Clipped objective
- Final objective: `L = -min(surr1, surr2)` (negative for gradient ascent)

**Entropy Bonus:**

The entropy term `H[π(·|s)]` encourages exploration by penalizing overly deterministic policies. The coefficient `EntropyCoefficient` (default 0.1) controls the strength of this regularization.

**Gradient Clipping:**

Gradients are clipped to a maximum norm (`ClipGradNorm`, default 0.5) to prevent explosive gradients during training.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:551-573](), [src/RLMatrix.Common/PPOAgentOptions.cs:60-88]()

## Critic Update (Value Function Clipping)

The critic network is updated to minimize the value prediction error, with optional value clipping to stabilize training:

```mermaid
graph TB
    subgraph "Critic Loss Computation"
        OldValue["valueOld = criticNet.forward().detach()"]
        NewValue["values = criticNet.forward()"]
        
        ClippedValue["valueClipped = valueOld + clamp(<br/>values - valueOld,<br/>-VClipRange, VClipRange)"]
        
        Loss1["valueLoss1 = (values - discountedRewards)^2"]
        Loss2["valueLoss2 = (valueClipped - discountedRewards)^2"]
        
        MaxLoss["valueLoss = max(valueLoss1, valueLoss2)"]
        WeightedLoss["criticLoss = CValue * valueLoss.mean()"]
    end
    
    subgraph "Optimization"
        ZeroGrad["criticOptimizer.zero_grad()"]
        Backward["criticLoss.backward()"]
        ClipGrad["clip_grad_norm_(criticNet.parameters(), ClipGradNorm)"]
        Step["criticOptimizer.step()"]
    end
    
    OldValue --> ClippedValue
    NewValue --> ClippedValue
    NewValue --> Loss1
    ClippedValue --> Loss2
    Loss1 --> MaxLoss
    Loss2 --> MaxLoss
    MaxLoss --> WeightedLoss
    
    WeightedLoss --> ZeroGrad
    ZeroGrad --> Backward
    Backward --> ClipGrad
    ClipGrad --> Step
```

**Value Clipping:**

Similar to policy clipping, the value function update is clipped to prevent large changes:

- `valueLoss1 = (V(s) - R)²`: Unclipped MSE loss
- `valueLoss2 = (V_clipped(s) - R)²`: Clipped MSE loss where `V_clipped = V_old + clip(V - V_old, -δ, δ)`
- Final loss: `L = CValue * max(valueLoss1, valueLoss2).mean()`

**Parameters:**
- `VClipRange` (δ): Value clipping range (default 0.2)
- `CValue`: Coefficient for value loss (default 0.5)

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:576-595](), [src/RLMatrix.Common/PPOAgentOptions.cs:64-72]()

## Minibatch Optimization

For environments with long episodes, PPO supports minibatch optimization to reduce memory usage:

```mermaid
graph TB
    subgraph "Minibatch Loop"
        CheckMinibatch{"MinibatchSize > 1 &&<br/>MinibatchSize < totalSize"}
        
        subgraph "Epoch Loop"
            ShuffleIndices["indices = torch.randperm(totalSize)"]
            
            subgraph "Minibatch Processing"
                SliceData["mbIndices = indices.slice(start, end, 1)"]
                ExtractBatch["Extract minibatch:<br/>- mbStates = stateBatch.index_select()<br/>- mbActions = actionBatch.index_select()<br/>- mbAdvantages = advantages.index_select()"]
                ActorUpdate["Update actor with minibatch"]
                CriticUpdate["Update critic with minibatch"]
            end
            
            NextMinibatch{"More minibatches?"}
        end
        
        NextEpoch{"More epochs?"}
    end
    
    CheckMinibatch -- "true" --> ShuffleIndices
    ShuffleIndices --> SliceData
    SliceData --> ExtractBatch
    ExtractBatch --> ActorUpdate
    ActorUpdate --> CriticUpdate
    CriticUpdate --> NextMinibatch
    NextMinibatch -- "yes" --> SliceData
    NextMinibatch -- "no" --> NextEpoch
    NextEpoch -- "yes" --> ShuffleIndices
    NextEpoch -- "no" --> End["Continue"]
```

**Minibatch Process:**

1. **Shuffle Indices**: At the start of each PPO epoch, create a random permutation of indices
2. **Iterate Through Minibatches**: Process data in chunks of size `MinibatchSize`
3. **Extract Minibatch Data**: Use `index_select()` to extract minibatch tensors
4. **Update Networks**: Perform actor and critic updates on minibatch
5. **Repeat for PPO Epochs**: Complete process `PPOEpochs` times (default 2)

**Configuration:**
- `MinibatchSize`: Number of transitions per minibatch (default 1, meaning no minibatching)
- `PPOEpochs`: Number of times to iterate through the full batch (default 2)

Minibatching allows training on arbitrarily long episodes without running out of GPU memory, at the cost of potentially degraded sample efficiency due to breaking temporal correlations.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:447-545](), [src/RLMatrix.Common/PPOAgentOptions.cs:95-100]()

## Integration with Training System

```mermaid
graph TB
    subgraph "LocalDiscreteRolloutAgent<T>"
        Environments["_environments<br/>Dictionary<Guid, IEnvironmentAsync<T>>"]
        Episodes["_ennvPairs<br/>Dictionary<Guid, Episode<T>>"]
        ProxyAgent["_agent<br/>IDiscreteProxy<T>"]
    end
    
    subgraph "LocalDiscretePPOAgent<T> (Proxy)"
        PPOAgentImpl["IDiscretePPOAgent<T><br/>(DiscretePPOAgent or DiscreteRecurrentPPOAgent)"]
        MemoriesStore["memoriesStore<br/>Dictionary<Guid, memory_state>"]
    end
    
    subgraph "Actual PPO Agent"
        ActorNet["actorNet"]
        CriticNet["criticNet"]
        Memory["Memory<br/>(ReplayMemory<T>)"]
        Optimizer["Optimizer<br/>(PPOOptimize<T>)"]
    end
    
    subgraph "Step Method"
        GetStates["GetStateAsync() for all envs"]
        SelectActions["_agent.SelectActionsBatchAsync()"]
        ExecuteActions["env.Step(actions)"]
        AddTransitions["episode.AddTransition()"]
        UploadTransitions["_agent.UploadTransitionsAsync()"]
        OptimizeModel["_agent.OptimizeModelAsync()"]
    end
    
    Environments --> GetStates
    GetStates --> SelectActions
    ProxyAgent --> SelectActions
    SelectActions --> ExecuteActions
    ExecuteActions --> AddTransitions
    Episodes --> AddTransitions
    AddTransitions --> UploadTransitions
    UploadTransitions --> Memory
    Memory --> OptimizeModel
    OptimizeModel --> Optimizer
    Optimizer --> ActorNet
    Optimizer --> CriticNet
    
    ProxyAgent --> MemoriesStore
    ProxyAgent --> PPOAgentImpl
    PPOAgentImpl --> ActorNet
    PPOAgentImpl --> CriticNet
    PPOAgentImpl --> Memory
    PPOAgentImpl --> Optimizer
```

PPO integrates into the training system through a proxy pattern:

**Rollout Agent Layer:**
- `LocalDiscreteRolloutAgent<T>` or `LocalContinuousRolloutAgent<T>` manages multiple parallel environments
- Each environment has its own `Episode<T>` tracker for accumulating transitions
- Delegates to `_agent` (a proxy) for action selection and optimization

**Proxy Agent Layer:**
- `LocalDiscretePPOAgent<T>` or `LocalContinuousPPOAgent<T>` acts as a proxy
- Maintains `memoriesStore` for per-environment RNN memory states
- Batches state queries across all environments for efficient inference
- Delegates to underlying PPO agent for actual neural network operations

**Actual PPO Agent:**
- `DiscretePPOAgent<T>` or `DiscreteRecurrentPPOAgent<T>` (or continuous variants)
- Contains the actor and critic networks
- Manages replay memory (`ReplayMemory<T>`)
- Contains `PPOOptimize<T>` for optimization

**Training Flow:**
1. **State Collection**: Gather current states from all environments
2. **Action Selection**: Batch inference through actor network
3. **Environment Stepping**: Execute actions and collect rewards
4. **Transition Storage**: Store transitions in episode trackers
5. **Upload to Memory**: When episodes complete, upload transitions to replay buffer
6. **Optimization**: When batch size is reached, call `PPOOptimize.Optimize()`

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:1-298](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:1-283]()

## RNN Support and Sequence Handling

When `UseRNN = true` in `PPOAgentOptions`, PPO uses recurrent neural networks to handle partial observability. This requires special handling of sequential data:

```mermaid
graph TB
    subgraph "PadTransitions()"
        Transitions["transitions<br/>(IList<TransitionInMemory<T>>)"]
        FindFirst["Find first transitions<br/>(previousTransition == null)"]
        CalcLength["Calculate sequence length<br/>for each episode"]
        FindLongest["longestSequence = max(lengths)"]
        
        subgraph "Padding Process"
            BuildSequence["Build sequence from<br/>first to last transition"]
            PadToLength["Pad sequence to longestSequence<br/>with dummy transitions"]
            CreateMask["Create boolean mask:<br/>- true for real transitions<br/>- false for padded transitions"]
        end
        
        Output["Returns:<br/>(paddedSequences, mask)"]
    end
    
    Transitions --> FindFirst
    FindFirst --> CalcLength
    CalcLength --> FindLongest
    FindLongest --> BuildSequence
    BuildSequence --> PadToLength
    PadToLength --> CreateMask
    CreateMask --> Output
```

**Sequence Padding:**

1. **Identify Episodes**: Find all first transitions (those with `previousTransition == null`)
2. **Compute Lengths**: Follow `nextTransition` links to count transitions in each episode
3. **Pad to Maximum**: Add dummy transitions with zero reward to shorter episodes
4. **Create Mask**: Generate boolean tensor marking real vs. padded transitions

**Masked Operations:**

During optimization with RNN, masks are applied to exclude padded transitions from gradient computation:

- `maskedPolicyOld = torch.masked_select(policyOld, mask)`: Select only real transitions
- `maskedValueOld = torch.masked_select(valueOld, mask)`: Select only real values
- `maskedAdvantages = torch.masked_select(advantages, mask)`: Select only real advantages

The `MaskedSelectBatch()` helper function handles multi-dimensional tensors by preserving the batch structure while masking.

**RNN Network Requirements:**

When `UseRNN = true`, the `IPPONetProvider<T>` must create networks that accept sequences:
- Input shape: `[batch_size, sequence_length, state_size]`
- RNN layers (LSTM/GRU) process temporal dependencies
- Memory states are maintained per environment via `memoriesStore`

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-336](), [src/RLMatrix.Common/PPOAgentOptions.cs:91-93]()

## GAIL Integration

PPO can be combined with Generative Adversarial Imitation Learning (GAIL) for learning from expert demonstrations:

```mermaid
graph LR
    subgraph "PPOOptimize<T>"
        CheckGAIL{"myGAIL != null"}
        OptimizeDisc["myGAIL.OptimiseDiscriminator(replayBuffer)"]
        AugmentRewards["myGAIL.AugmentRewardBatch(states, actions, rewards)"]
        PPOUpdate["Standard PPO Update"]
    end
    
    subgraph "GAIL<T>"
        Discriminator["GAILNET<br/>(Discriminator Network)"]
        ExpertBuffer["expertDemonstrations<br/>(IMemory<T>)"]
        GAILOpt["myOptimizer<br/>(Adam)"]
    end
    
    CheckGAIL -- "Yes" --> OptimizeDisc
    OptimizeDisc --> Discriminator
    Discriminator --> ExpertBuffer
    ExpertBuffer --> GAILOpt
    OptimizeDisc --> AugmentRewards
    AugmentRewards --> PPOUpdate
    CheckGAIL -- "No" --> PPOUpdate
```

**GAIL Workflow:**

1. **Discriminator Training**: Before each PPO update, the GAIL discriminator is trained to distinguish agent trajectories from expert demonstrations
2. **Reward Augmentation**: The discriminator's output is used to augment the environment rewards, encouraging the agent to mimic expert behavior
3. **PPO Training**: Standard PPO optimization proceeds with the augmented rewards

**Configuration:**

GAIL is initialized with:
- `expertDemonstrations`: An `IMemory<T>` buffer containing expert trajectories
- `GAILOptions`: Configuration including network architecture and learning rate

The GAIL instance is passed to the PPO agent factory and stored in `PPOOptimize<T>` for use during training.

**Note:** The GAIL implementation is marked with a TODO indicating it needs re-implementation and may not currently be functional.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:427-430](), [src/RLMatrix/GAIL/GAIL.cs:1-197]()

## Dashboard Metrics

PPO training progress is monitored through the `DashboardProvider` singleton, which collects metrics during optimization:

| Metric | Update Location | Description |
|--------|-----------------|-------------|
| Actor Loss | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:514]() | Negative clipped surrogate objective |
| Critic Loss | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:537]() | Value function MSE loss |
| Entropy | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:513]() | Policy entropy for exploration monitoring |
| KL Divergence | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:512]() | KL divergence between old and new policies |
| Actor Learning Rate | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:515]() | Current actor optimizer learning rate |
| Critic Learning Rate | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:538]() | Current critic optimizer learning rate |

Metrics are updated only on the first PPO epoch and first minibatch to avoid redundant logging. For minibatch training, metrics are logged at `epoch == 0 && start == 0`.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:508-540]()

## Configuration Summary

The following table summarizes key `PPOAgentOptions` parameters:

| Parameter | Default | Description | Range/Type |
|-----------|---------|-------------|------------|
| `BatchSize` | 16 | Episodes per training batch | int |
| `MinibatchSize` | 1 | Transitions per minibatch (1 = no minibatching) | int |
| `MemorySize` | 10000 | Maximum replay buffer size | int |
| `Gamma` | 0.99 | Discount factor for future rewards | [0, 1] |
| `GaeLambda` | 0.95 | GAE lambda for advantage estimation | [0, 1] |
| `LR` | 1e-5 | Learning rate for Adam optimizer | float |
| `Depth` | 2 | Number of hidden layers in networks | int |
| `Width` | 1024 | Neurons per hidden layer | int |
| `ClipEpsilon` | 0.2 | PPO clipping parameter (ε) | [0, 1] |
| `VClipRange` | 0.2 | Value function clipping range | [0, 1] |
| `CValue` | 0.5 | Coefficient for value loss | float |
| `PPOEpochs` | 2 | Optimization epochs per batch | int |
| `ClipGradNorm` | 0.5 | Maximum gradient norm | float |
| `EntropyCoefficient` | 0.1 | Entropy bonus coefficient | float |
| `UseRNN` | false | Enable recurrent neural networks | bool |
| `AdamBeta1` | 0.99 | Adam optimizer beta1 | float |
| `AdamBeta2` | 0.99 | Adam optimizer beta2 | float |
| `AdamEpsilon` | 1e-8 | Adam optimizer epsilon | float |
| `L2RegularizationWeight` | 0.001 | Weight decay for L2 regularization | float |
| `UseAdamAmsgrad` | true | Enable AMSGrad variant of Adam | bool |

**Constructor:**
```csharp
new PPOAgentOptions(
    batchSize: 16,
    minibatchSize: 1,
    gamma: 0.99f,
    gaeLambda: 0.95f,
    lr: 1e-5f,
    clipEpsilon: 0.2f,
    // ... other parameters
)
```

Sources: [src/RLMatrix.Common/PPOAgentOptions.cs:1-147]()

## Learning Rate Scheduling

PPO uses separate learning rate schedulers for the actor and critic networks:

```csharp
// Default: CyclicLR with range [LR * 0.5, LR * 2.0]
actorLrScheduler = new optim.lr_scheduler.impl.CyclicLR(
    actorOptimizer, 
    myOptions.LR * 0.5f, 
    myOptions.LR * 2f, 
    step_size_up: 10, 
    step_size_down: 10, 
    cycle_momentum: false
);
```

The schedulers are stepped after each optimization call ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()). Custom schedulers can be provided through the factory method, though the current implementation notes that proper support for custom schedulers requires discriminated unions ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:628-634]()).

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639]()

## Usage Example

Creating and using a PPO agent:

```csharp
// Create options
var options = new PPOAgentOptions(
    batchSize: 32,
    gamma: 0.99f,
    gaeLambda: 0.95f,
    lr: 3e-4f,
    clipEpsilon: 0.2f,
    ppoEpochs: 4
);

// Create environments
var environments = Enumerable.Range(0, 16)
    .Select(_ => new MyEnvironment())
    .ToList();

// Create rollout agent (automatically creates PPO agent internally)
var agent = new LocalDiscreteRolloutAgent<float[]>(options, environments);

// Training loop
for (int episode = 0; episode < 10000; episode++)
{
    await agent.Step(isTraining: true);
}

// Save trained model
await agent.Save("models/my_ppo_agent.dat");
```

For continuous action spaces, use `LocalContinuousRolloutAgent<T>` instead. For remote training, use `RemoteDiscreteRolloutAgent<T>` or `RemoteContinuousRolloutAgent<T>`.

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:37-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:26-31]()

---

# Page: PPO Algorithm Details

# PPO Algorithm Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the Proximal Policy Optimization (PPO) algorithm implementation in RLMatrix. It covers the optimization loop, advantage estimation using Generalized Advantage Estimation (GAE), policy and value clipping mechanisms, entropy regularization, and specialized features including RNN support and minibatching.

For configuration options and hyperparameters, see [PPO Configuration (PPOAgentOptions)](#5.2). For recurrent network architecture details, see [RNN Support in PPO](#5.3). For general training concepts, see [Training Modes](#4).

---

## Algorithm Overview

PPO is an on-policy actor-critic algorithm that optimizes a surrogate objective function with a clipping mechanism to prevent excessively large policy updates. The implementation in `PPOOptimize<T>` uses separate actor and critic networks, where the actor outputs action probabilities and the critic estimates state values.

The core innovation of PPO is the clipped surrogate objective, which constrains policy updates to stay within a trust region without requiring complex second-order optimization like TRPO (Trust Region Policy Optimization).

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14-641]()

---

## Actor-Critic Architecture

```mermaid
graph TB
    subgraph ActorCriticComponents["Actor-Critic Components"]
        ActorNet["PPOActorNet<br/>(actorNet)<br/>Outputs action probabilities"]
        CriticNet["PPOCriticNet<br/>(criticNet)<br/>Outputs state values"]
        ActorOpt["OptimizerHelper<br/>(actorOptimizer)<br/>Adam optimizer"]
        CriticOpt["OptimizerHelper<br/>(criticOptimizer)<br/>Adam optimizer"]
        ActorSched["LRScheduler<br/>(actorLrScheduler)<br/>CyclicLR"]
        CriticSched["LRScheduler<br/>(criticLrScheduler)<br/>CyclicLR"]
    end
    
    subgraph TrainingData["Training Data"]
        States["State Batch<br/>(stateBatch)<br/>Tensor"]
        Actions["Action Batch<br/>(actionBatch)<br/>Tensor"]
        Rewards["Rewards<br/>(discountedRewards)<br/>Tensor"]
        Advantages["Advantages<br/>(advantages)<br/>Tensor via GAE"]
    end
    
    States --> ActorNet
    States --> CriticNet
    ActorNet --> |"Log probabilities"| ActorLoss["Actor Loss<br/>PPO clipped objective"]
    CriticNet --> |"Value predictions"| CriticLoss["Critic Loss<br/>Clipped MSE"]
    
    Actions --> ActorNet
    Advantages --> ActorLoss
    Rewards --> CriticLoss
    
    ActorLoss --> ActorOpt
    CriticLoss --> CriticOpt
    
    ActorOpt --> ActorSched
    CriticOpt --> CriticSched
```

The `PPOOptimize<T>` class maintains separate networks and optimizers for the actor and critic. Each has its own learning rate scheduler, typically using `CyclicLR` to cycle between 0.5x and 2x the base learning rate.

**Network Responsibilities:**
- `actorNet`: Produces log probabilities for actions via `get_log_prob()` and `get_log_prob_entropy()`
- `criticNet`: Estimates state values via `forward()`

**Optimizer Configuration:**
Both optimizers use Adam with configurable hyperparameters (`AdamBeta1`, `AdamBeta2`, `AdamEpsilon`, `L2RegularizationWeight`, `UseAdamAmsgrad`).

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:16-27](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639]()

---

## Generalized Advantage Estimation (GAE)

GAE balances bias and variance in advantage estimates using an exponentially-weighted average of temporal difference (TD) errors. The implementation uses a backward pass through episode trajectories to compute advantages.

### GAE Computation Flow

```mermaid
graph TB
    Transitions["IList&lt;TransitionInMemory&lt;T&gt;&gt;<br/>Episode transitions<br/>linked via previousTransition/nextTransition"]
    
    CriticNet["criticNet.forward(states)"]
    Values["Value predictions<br/>(values)<br/>Float array"]
    
    LastTrans["Find last transitions<br/>(nextTransition == null)"]
    BackwardPass["Backward pass<br/>through transition chain"]
    
    TDError["TD Error Calculation<br/>δ = r + γV(s') - V(s)"]
    GaeAccum["GAE Accumulation<br/>A = δ + γλA"]
    DiscountedR["Discounted Rewards<br/>R = r + γR"]
    
    Normalize["Advantage Normalization<br/>(A - mean(A)) / (std(A) + 1e-10)"]
    
    Transitions --> CriticNet
    CriticNet --> Values
    Transitions --> LastTrans
    LastTrans --> BackwardPass
    
    BackwardPass --> TDError
    BackwardPass --> DiscountedR
    TDError --> GaeAccum
    
    GaeAccum --> Normalize
    DiscountedR --> Output["Output:<br/>(discountedRewards, advantages)"]
    Normalize --> Output
```

The `DiscountedRewardsAndAdvantages` method implements this calculation:

**Key Implementation Details:**

1. **Find Terminal States:** Locate all transitions where `nextTransition == null` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:74-77]()

2. **Backward Pass:** For each terminal state, traverse backwards through `previousTransition` links [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:86-99]()

3. **TD Error:** `tdError = reward + gamma * V(s') - V(s)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:92]()

4. **GAE Accumulation:** `advantage = tdError + gamma * lambda * advantage` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:93]()

5. **Normalization:** Advantages are standardized to zero mean and unit variance [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:104]()

**Formula:**
```
δₜ = rₜ + γV(sₜ₊₁) - V(sₜ)
Aₜ = δₜ + (γλ)δₜ₊₁ + (γλ)²δₜ₊₂ + ...
```

Where:
- `γ` (gamma) is the discount factor (`myOptions.Gamma`)
- `λ` (lambda) is the GAE parameter (`myOptions.GaeLambda`)
- Higher λ = lower bias, higher variance
- Lower λ = higher bias, lower variance

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107]()

---

## Policy Optimization with Clipping

PPO's core mechanism is the clipped surrogate objective, which prevents destructively large policy updates.

### Actor Update Process

```mermaid
graph TB
    OldPolicy["Old Policy Log Probs<br/>(policyOld)<br/>Detached from graph"]
    CurrentPolicy["Current Policy Log Probs<br/>(policy)<br/>From actorNet.get_log_prob_entropy()"]
    
    Ratio["Probability Ratio<br/>ratio = exp(policy - policyOld)"]
    
    Surr1["Unclipped Objective<br/>surr1 = ratio * advantages"]
    Surr2["Clipped Objective<br/>surr2 = clip(ratio, 1-ε, 1+ε) * advantages"]
    
    MinSurr["Pessimistic Bound<br/>surr = min(surr1, surr2)"]
    
    Entropy["Entropy Bonus<br/>(entropy)<br/>From actorNet.get_log_prob_entropy()"]
    
    ActorLoss["Actor Loss<br/>-mean(surr) - c_ent * mean(entropy)"]
    
    Backward["Backpropagation<br/>actorLoss.backward()"]
    GradClip["Gradient Clipping<br/>clip_grad_norm_(actorNet.parameters())"]
    OptStep["Optimizer Step<br/>actorOptimizer.step()"]
    
    OldPolicy --> Ratio
    CurrentPolicy --> Ratio
    Ratio --> Surr1
    Ratio --> Surr2
    Surr1 --> MinSurr
    Surr2 --> MinSurr
    
    MinSurr --> ActorLoss
    Entropy --> ActorLoss
    ActorLoss --> Backward
    Backward --> GradClip
    GradClip --> OptStep
```

**Implementation Steps:**

1. **Compute Old Policy:** Before optimization loop, compute log probabilities with gradients detached [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:455]()

2. **Policy Ratio:** `ratio = exp(current_log_prob - old_log_prob)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:554]() or [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:248]() for RNN

3. **Clipping:** `clipped_ratio = clamp(ratio, 1.0 - epsilon, 1.0 + epsilon)` where epsilon is `myOptions.ClipEpsilon` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:556]()

4. **Surrogate Objectives:**
   - `surr1 = ratio * advantages` (unclipped)
   - `surr2 = clipped_ratio * advantages` (clipped)

5. **Pessimistic Bound:** `surr = min(surr1, surr2)` - takes the lower of the two objectives [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:558]()

6. **Final Loss:** `actorLoss = -mean(surr) - c_entropy * mean(entropy)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:558]()

7. **Gradient Clipping:** Gradients are clipped to prevent exploding gradients using `myOptions.ClipGradNorm` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:562]()

**Clipping Behavior:**
- If policy improvement is too large (ratio > 1 + ε), the objective is clipped
- If policy degradation is too large (ratio < 1 - ε), the objective is clipped
- Only allows policy updates within the trust region [1-ε, 1+ε]

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:551-573](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:242-268]()

---

## Value Function Optimization

The critic network is trained using a clipped value loss to prevent large value updates, similar to policy clipping.

### Critic Update Process

```mermaid
graph TB
    OldValues["Old Value Predictions<br/>(valueOld)<br/>Detached from graph"]
    CurrentValues["Current Value Predictions<br/>(values)<br/>From criticNet.forward()"]
    
    ClippedValues["Clipped Values<br/>valueClipped = valueOld + clip(values - valueOld, -vClip, vClip)"]
    
    Loss1["Unclipped Loss<br/>valueLoss1 = (values - discountedRewards)²"]
    Loss2["Clipped Loss<br/>valueLoss2 = (valueClipped - discountedRewards)²"]
    
    MaxLoss["Pessimistic Bound<br/>valueLoss = max(valueLoss1, valueLoss2)"]
    
    CriticLoss["Critic Loss<br/>c_value * mean(valueLoss)"]
    
    Backward["Backpropagation<br/>criticLoss.backward()"]
    GradClip["Gradient Clipping<br/>clip_grad_norm_(criticNet.parameters())"]
    OptStep["Optimizer Step<br/>criticOptimizer.step()"]
    
    OldValues --> ClippedValues
    CurrentValues --> ClippedValues
    CurrentValues --> Loss1
    ClippedValues --> Loss2
    
    Loss1 --> MaxLoss
    Loss2 --> MaxLoss
    MaxLoss --> CriticLoss
    CriticLoss --> Backward
    Backward --> GradClip
    GradClip --> OptStep
```

**Implementation Steps:**

1. **Compute Old Values:** Value predictions computed before optimization loop with gradients detached [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:456]()

2. **Value Clipping:** `valueClipped = valueOld + clamp(values - valueOld, -vClipRange, vClipRange)` where vClipRange is `myOptions.VClipRange` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:579]()

3. **Loss Computation:**
   - `valueLoss1 = (values - discountedRewards)²` (unclipped MSE)
   - `valueLoss2 = (valueClipped - discountedRewards)²` (clipped MSE)

4. **Pessimistic Bound:** `valueLoss = max(valueLoss1, valueLoss2)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:583]()

5. **Scaled Loss:** `criticLoss = c_value * mean(valueLoss)` where c_value is `myOptions.CValue` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:583]()

6. **Gradient Clipping:** Gradients are clipped using `myOptions.ClipGradNorm` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:586]()

The `max` operation ensures that large value changes are penalized, preventing value function collapse.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:576-595](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:271-294]()

---

## Entropy Regularization

Entropy regularization encourages exploration by penalizing overly deterministic policies. The entropy bonus is added to the actor loss.

**Computation:**
- The `actorNet.get_log_prob_entropy()` method returns both log probabilities and entropy values [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:553]()
- Entropy is averaged across the batch: `mean(entropy)`
- Added to loss with negative coefficient: `-myOptions.EntropyCoefficient * mean(entropy)`

**Effect:**
- Higher entropy = more uniform action distribution = more exploration
- The negative sign means higher entropy reduces the loss
- Coefficient typically starts around 0.01 and may decay during training

The implementation logs entropy values to the dashboard for monitoring [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:569]().

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:558](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:569]()

---

## Main Optimization Loop

The `Optimize` method orchestrates the complete PPO training process, supporting multiple modes: standard batch processing, minibatching, and RNN sequences.

### Standard Batch Processing Flow

```mermaid
graph TB
    CheckBatch["Check batch size<br/>if NumEpisodes < BatchSize: return"]
    CheckRNN["Use RNN?<br/>(myOptions.UseRNN)"]
    
    SampleMemory["Sample entire replay buffer<br/>replayBuffer.SampleEntireMemory()"]
    CreateTensors["CreateTensorsFromTransitions()<br/>Convert to stateBatch, actionBatch"]
    
    ComputeOld["Compute old policy & values<br/>policyOld = actorNet.get_log_prob().detach()<br/>valueOld = criticNet.forward().detach()"]
    
    ComputeAdvantages["DiscountedRewardsAndAdvantages()<br/>Compute discountedRewards, advantages"]
    
    CheckMinibatch{"Use minibatching?<br/>MinibatchSize > 1 AND<br/>MinibatchSize < totalSize"}
    
    FullBatch["Full Batch Mode:<br/>Process entire batch<br/>for PPOEpochs iterations"]
    
    MinibatchMode["Minibatch Mode:<br/>Shuffle indices<br/>Process in minibatches<br/>for PPOEpochs iterations"]
    
    ActorUpdate["Actor Update:<br/>Compute policy ratio<br/>Apply clipping<br/>Add entropy bonus<br/>Backpropagate"]
    
    CriticUpdate["Critic Update:<br/>Compute value loss<br/>Apply clipping<br/>Backpropagate"]
    
    LRStep["Learning rate scheduler step<br/>actorLrScheduler.step()<br/>criticLrScheduler.step()"]
    
    ClearMemory["Clear replay buffer<br/>replayBuffer.ClearMemory()"]
    
    CheckBatch --> CheckRNN
    CheckRNN -->|Yes| RNNPath["OptimizeModelRNN()<br/>See RNN section"]
    CheckRNN -->|No| SampleMemory
    
    SampleMemory --> CreateTensors
    CreateTensors --> ComputeOld
    ComputeOld --> ComputeAdvantages
    ComputeAdvantages --> CheckMinibatch
    
    CheckMinibatch -->|Yes| MinibatchMode
    CheckMinibatch -->|No| FullBatch
    
    FullBatch --> ActorUpdate
    MinibatchMode --> ActorUpdate
    
    ActorUpdate --> CriticUpdate
    CriticUpdate --> MoreEpochs{"More PPO epochs?"}
    MoreEpochs -->|Yes| ActorUpdate
    MoreEpochs -->|No| LRStep
    
    LRStep --> ClearMemory
    RNNPath --> ClearMemory
```

**Key Steps:**

1. **Batch Check:** Training only occurs when `NumEpisodes >= BatchSize` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-433]()

2. **GAIL Integration:** If GAIL discriminator is configured, it's optimized first [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:427-430]()

3. **Data Preparation:**
   - Sample all transitions from replay buffer [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:452]()
   - Convert to tensors using `CreateTensorsFromTransitions` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:453]()

4. **Baseline Computation:**
   - Compute old policy log probabilities (detached) [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:455]()
   - Compute old value predictions (detached) [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:456]()

5. **Advantage Estimation:** Call `DiscountedRewardsAndAdvantages` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:458]()

6. **Multi-Epoch Updates:** Perform `PPOEpochs` iterations over the same data [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:549]()

7. **Learning Rate Updates:** Step both schedulers after all epochs [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()

8. **Memory Cleanup:** Clear replay buffer after optimization [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:605]()

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

---

## Minibatching

Minibatching improves training stability and GPU utilization by processing data in smaller chunks, allowing for gradient updates more frequently within each epoch.

### Minibatch Processing

| Configuration | Behavior |
|--------------|----------|
| `MinibatchSize <= 1` | Full batch processing (default) |
| `1 < MinibatchSize < totalSize` | Minibatch processing with shuffling |
| `MinibatchSize >= totalSize` | Falls back to full batch |

**Implementation:**

1. **Index Shuffling:** At the start of each epoch, indices are shuffled using `torch.randperm` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:476]()

2. **Minibatch Iteration:** Data is processed in chunks of `MinibatchSize` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:479-482]()

3. **Index Selection:** Use `index_select` to extract minibatch data [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:485-490]()

4. **Metrics Logging:** Only the first minibatch of the first epoch logs metrics to the dashboard [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:509-516]()

**Benefits:**
- More frequent gradient updates
- Better GPU memory utilization
- Improved training stability
- Decorrelation of samples within epochs

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544]()

---

## RNN Support with Padding and Masking

For recurrent policies, PPO must handle variable-length episode sequences. The implementation uses padding and masking to batch sequences of different lengths.

### RNN Sequence Processing

```mermaid
graph TB
    Transitions["Variable-length episodes<br/>IList&lt;TransitionInMemory&lt;T&gt;&gt;"]
    
    FindFirst["Find first transitions<br/>(previousTransition == null)"]
    CalcLengths["Calculate sequence lengths<br/>for each episode"]
    FindLongest["Find longest sequence<br/>maxLength = max(lengths)"]
    
    PadSeq["Pad sequences to maxLength<br/>Add padding transitions with reward=0"]
    
    CreateMask["Create boolean mask<br/>mask[i,j] = True if j < length[i]<br/>mask[i,j] = False if j >= length[i]"]
    
    StackSeq["Stack sequences<br/>stateBatch = stack(sequences, dim=0)<br/>Shape: [num_episodes, maxLength, state_dim]"]
    
    ComputeValues["Compute old policy & values<br/>for full padded sequences"]
    
    MaskValues["Apply mask<br/>MaskedSelectBatch(policy, mask)<br/>torch.masked_select(values, mask)"]
    
    GAECalc["Compute GAE on padded sequences<br/>then mask results"]
    
    UpdateLoop["For each PPO epoch:<br/>1. Compute new policy & values<br/>2. Apply mask<br/>3. Compute clipped losses<br/>4. Backpropagate"]
    
    Transitions --> FindFirst
    FindFirst --> CalcLengths
    CalcLengths --> FindLongest
    FindLongest --> PadSeq
    
    PadSeq --> CreateMask
    PadSeq --> StackSeq
    StackSeq --> ComputeValues
    
    ComputeValues --> MaskValues
    MaskValues --> GAECalc
    GAECalc --> UpdateLoop
```

**Padding Process:**

1. **Identify Episodes:** Find all first transitions (where `previousTransition == null`) [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:115-118]()

2. **Calculate Lengths:** Count transitions in each episode using `CalculateSequenceLength` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:160-170]()

3. **Find Maximum:** Determine the longest sequence [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:127]()

4. **Pad Sequences:** Add padding transitions with `reward=0` to shorter sequences [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:181-201]()

5. **Create Mask:** Boolean tensor where `True` indicates real data, `False` indicates padding [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:142-157]()

**Masking During Training:**

The `MaskedSelectBatch` helper function applies masks to batched tensors while preserving batch structure [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:301-322]():

```
Input: tensor [batch_size, seq_len, feature_dim]
       mask [batch_size, seq_len]
Output: tensor [num_valid_elements, feature_dim]
```

**Actor Update with Masking:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:242-268]()
- Policy log probabilities are masked using `MaskedSelectBatch`
- Entropy is masked using `torch.masked_select`
- Advantages are reshaped to match policy dimensions

**Critic Update with Masking:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:271-294]()
- Value predictions are masked using `torch.masked_select`
- Losses computed only on real (non-padded) transitions

**Advantage Reshaping:** For multi-head action spaces, advantages need to be expanded to match policy tensor dimensions [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:324-335]()

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-298](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:301-335]()

---

## Dashboard Metrics

The optimization loop reports various metrics to the dashboard for real-time monitoring:

| Metric | Calculation | Location |
|--------|-------------|----------|
| **Actor Loss** | `-mean(min(surr1, surr2)) - c_ent * mean(entropy)` | [PPOOptimize.cs:514]() |
| **Critic Loss** | `c_value * mean(max(valueLoss1, valueLoss2))` | [PPOOptimize.cs:537]() |
| **Entropy** | `mean(entropy)` from actor network | [PPOOptimize.cs:513]() |
| **KL Divergence** | `mean(exp(old_policy) * (old_policy - new_policy))` | [PPOOptimize.cs:512]() |
| **Actor Learning Rate** | `actorLrScheduler.get_last_lr()[0]` | [PPOOptimize.cs:515]() |
| **Critic Learning Rate** | `criticLrScheduler.get_last_lr()[0]` | [PPOOptimize.cs:538]() |

Metrics are only logged on the first minibatch of the first epoch to avoid redundant updates. The `DashboardProvider.Instance` singleton handles metric distribution to connected dashboard clients.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:509-516](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:535-538]()

---

## Tensor Conversion Utilities

The `CreateTensorsFromTransitions` method converts experience replay data into PyTorch tensors for batch processing [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:45-59]().

**Process:**

1. **Unpack Transitions:** Extract states, discrete actions, and continuous actions into separate arrays using `UnpackTransitionInMemory` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:52]()

2. **State Conversion:** Convert state array to tensor using `Utilities<T>.StateBatchToTensor` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:53]()

3. **Action Conversion:**
   - Convert discrete actions to `int64` tensor
   - Convert continuous actions to `float32` tensor
   - Concatenate both along dimension 1 [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:54-57]()

The resulting tensors are used throughout the optimization loop for efficient GPU computation.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:45-59]()

---

## Integration with Rollout Agents

PPO optimization is triggered by rollout agents after collecting sufficient experience. The `LocalDiscreteRolloutAgent` and `LocalContinuousRolloutAgent` coordinate environment interaction and model optimization.

### Rollout-to-Optimization Flow

```mermaid
graph TB
    Environments["Multiple environments<br/>(LocalDiscreteRolloutAgent)"]
    
    GetStates["GetCurrentState()<br/>from all environments"]
    
    SelectActions["_agent.SelectActionsBatchAsync()<br/>(LocalDiscretePPOAgent)"]
    
    ExecuteActions["env.Step(actions)<br/>for all environments"]
    
    StoreTransitions["episode.AddTransition()<br/>Store in Episode&lt;TState&gt;"]
    
    CheckDone{"Episode<br/>complete?"}
    
    UploadTrans["_agent.UploadTransitionsAsync()<br/>Add to replay buffer"]
    
    ResetStates["_agent.ResetStates()<br/>Clear RNN memory for done episodes"]
    
    OptimizeModel["_agent.OptimizeModelAsync()<br/>Calls PPOOptimize.Optimize()"]
    
    Environments --> GetStates
    GetStates --> SelectActions
    SelectActions --> ExecuteActions
    ExecuteActions --> StoreTransitions
    StoreTransitions --> CheckDone
    
    CheckDone -->|Yes| UploadTrans
    CheckDone -->|No| GetStates
    
    UploadTrans --> ResetStates
    ResetStates --> OptimizeModel
    OptimizeModel --> GetStates
```

**Discrete Action Flow:**
1. Rollout agent queries states from all environments [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58]()
2. Agent selects actions in batch [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:61]()
3. Environments execute actions [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:64-72]()
4. Transitions stored in per-environment episodes [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:97]()
5. Completed episodes uploaded to replay buffer [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:115]()
6. RNN states reset for completed episodes [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:126]()
7. Optimization triggered [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:139]()

**Continuous Action Flow:**
Similar to discrete but handles both discrete and continuous action components [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-128]()

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-128]()

---

# Page: PPO Configuration (PPOAgentOptions)

# PPO Configuration (PPOAgentOptions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



This page documents the `PPOAgentOptions` class, which contains all hyperparameters and configuration settings for Proximal Policy Optimization agents in RLMatrix. For information about the PPO algorithm itself and how these parameters affect the optimization process, see [PPO Algorithm Details](#5.1). For configuration specific to recurrent neural networks, see [RNN Support in PPO](#5.3).

## Overview

The `PPOAgentOptions` class provides a strongly-typed configuration interface for PPO agents. It includes parameters controlling discount factors, advantage estimation, policy clipping, neural network architecture, optimization settings, and minibatching. All parameters have sensible defaults derived from standard PPO implementations, but can be tuned for specific environments and training requirements.

The options are passed to agent constructors and flow through the factory methods to configure the actor-critic networks, optimizers, learning rate schedulers, and the optimization loop.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:1-147]()

## PPOAgentOptions Class Structure

The following diagram shows the `PPOAgentOptions` class and its properties organized by functional category:

```mermaid
classDiagram
    class PPOAgentOptions {
        <<Configuration>>
        +int BatchSize
        +int MinibatchSize
        +int MemorySize
        +float Gamma
        +float GaeLambda
        +float LR
        +int Depth
        +int Width
        +float ClipEpsilon
        +float VClipRange
        +float CValue
        +int PPOEpochs
        +float ClipGradNorm
        +float EntropyCoefficient
        +bool UseRNN
        +float AdamBeta1
        +float AdamBeta2
        +float AdamEpsilon
        +float L2RegularizationWeight
        +bool UseAdamAmsgrad
    }
    
    class IAgentOptions {
        <<interface>>
    }
    
    class PPOAgentFactory {
        +ComposeDiscretePPOAgent()
        +ComposeContinuousPPOAgent()
    }
    
    class PPOOptimize {
        +PPOAgentOptions myOptions
        +Optimize()
        +UpdateOptimizers()
    }
    
    class LocalDiscreteRolloutAgent {
        +LocalDiscreteRolloutAgent(PPOAgentOptions)
    }
    
    class LocalContinuousRolloutAgent {
        +LocalContinuousRolloutAgent(PPOAgentOptions)
    }
    
    PPOAgentOptions ..|> IAgentOptions
    PPOAgentFactory ..> PPOAgentOptions : uses
    PPOOptimize --> PPOAgentOptions : references
    LocalDiscreteRolloutAgent ..> PPOAgentOptions : constructor
    LocalContinuousRolloutAgent ..> PPOAgentOptions : constructor
```

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:10-144](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14-41]()

## Configuration Parameters

### Training Batch Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `BatchSize` | `int` | 16 | Number of episodes in each training batch. The agent accumulates experiences until this threshold is reached before performing optimization. Larger batches provide more stable gradients but require more memory. |
| `MinibatchSize` | `int` | 1 | Number of transitions in each optimization sub-step. Values > 1 split long episodes into minibatches, enabling training on arbitrarily long episodes without VRAM exhaustion. A value of 1 disables minibatching. |
| `MemorySize` | `int` | 10000 | Maximum number of transitions stored in the replay buffer. Older experiences are discarded when capacity is exceeded. |

The replay buffer is cleared after each optimization step in PPO, unlike DQN which maintains a persistent buffer. The `BatchSize` parameter determines when optimization occurs, not how many samples are drawn.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:23-31](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-434](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544]()

### Discount and Advantage Estimation

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Gamma` | `float` | 0.99 | Discount factor for future rewards. Higher values (closer to 1.0) give more weight to long-term rewards. Used in both return calculation and GAE. |
| `GaeLambda` | `float` | 0.95 | Lambda factor for Generalized Advantage Estimation. Controls bias-variance trade-off: higher values reduce bias but increase variance. |

These parameters directly affect how advantages are computed in the `DiscountedRewardsAndAdvantages` method. The discount factor is applied recursively to future rewards, while GAE lambda controls temporal difference error accumulation.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:33-41](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:88-94]()

### Neural Network Architecture

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Depth` | `int` | 2 | Number of hidden layers in actor and critic networks. |
| `Width` | `int` | 1024 | Number of neurons in each hidden layer. |
| `UseRNN` | `bool` | false | Enables recurrent neural networks (LSTM) for temporal dependencies. When enabled, uses `DiscreteRecurrentPPOAgent` or `ContinuousRecurrentPPOAgent`. |

These parameters are passed to `IPPONetProvider` implementations during agent construction. The default `PPONetProviderBase` uses these values to construct fully-connected or recurrent actor-critic architectures.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:49-58](), [src/RLMatrix.Common/PPOAgentOptions.cs:91-93](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:11-16](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:37-49]()

### PPO-Specific Clipping Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ClipEpsilon` | `float` | 0.2 | Policy clipping factor in PPO objective. Limits ratio of new to old policy to `[1-ε, 1+ε]`. Prevents excessively large policy updates. |
| `VClipRange` | `float` | 0.2 | Value function clipping range. Limits changes in the value function to `±VClipRange` around old values. |
| `CValue` | `float` | 0.5 | Coefficient for value loss in total loss calculation. Total loss = policy_loss + `CValue` * value_loss + entropy_bonus. |
| `PPOEpochs` | `int` | 2 | Number of complete passes through the batch during optimization. More epochs can improve sample efficiency but risk overfitting. |
| `EntropyCoefficient` | `float` | 0.1 | Weight for entropy bonus in actor loss. Encourages exploration by penalizing deterministic policies. Higher values increase exploration. |

These parameters implement the core PPO algorithm as described in the original paper. The clipping operations are visible in the surrogate objective calculation and value loss computation.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:60-88](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:248-258](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:275-283](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:554-573]()

### Gradient and Optimization Control

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `LR` | `float` | 1e-5 | Base learning rate for Adam optimizer. Applied to both actor and critic networks. |
| `ClipGradNorm` | `float` | 0.5 | Maximum gradient norm. Gradients exceeding this value are clipped to prevent exploding gradients. |

The learning rate is used to initialize both actor and critic optimizers. A `CyclicLR` scheduler is automatically created that oscillates between `LR * 0.5` and `LR * 2.0` with step sizes of 10.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:43-47](), [src/RLMatrix.Common/PPOAgentOptions.cs:79-82](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:17-35](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:261](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:287]()

### Adam Optimizer Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `AdamBeta1` | `float` | 0.99 | Exponential decay rate for first moment estimates in Adam optimizer. |
| `AdamBeta2` | `float` | 0.99 | Exponential decay rate for second moment estimates in Adam optimizer. |
| `AdamEpsilon` | `float` | 1e-8 | Small constant added to denominator for numerical stability in Adam. |
| `L2RegularizationWeight` | `float` | 0.001 | Weight decay coefficient (L2 regularization) applied to network parameters. |
| `UseAdamAmsgrad` | `bool` | true | Enables AMSGrad variant of Adam optimizer, which maintains maximum of past squared gradients. |

These parameters directly configure the Adam optimizer instances created for actor and critic networks. The default values are optimized for PPO training based on empirical research, with both beta values set to 0.99 as recommended in recent literature.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:13-21](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:17-30](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:75-88](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:611-625]()

## Options Flow Through System

The following diagram illustrates how `PPOAgentOptions` flows from instantiation through agent creation to the optimization loop:

```mermaid
graph TB
    UserCode["User Code"]
    Options["PPOAgentOptions Instance"]
    RolloutAgentCtor["LocalDiscreteRolloutAgent<br/>or LocalContinuousRolloutAgent<br/>Constructor"]
    AgentFactory["PPOAgentFactory.ComposeDiscretePPOAgent()<br/>or PPOAgentFactory.ComposeContinuousPPOAgent()"]
    ProxyAgent["LocalDiscretePPOAgent<br/>or LocalContinuousPPOAgent"]
    Networks["Actor Network (PPOActorNet)<br/>Critic Network (PPOCriticNet)"]
    Optimizers["Actor Optimizer (Adam)<br/>Critic Optimizer (Adam)"]
    Schedulers["Actor LRScheduler (CyclicLR)<br/>Critic LRScheduler (CyclicLR)"]
    PPOOptimize["PPOOptimize&lt;T&gt; Instance"]
    OptimizeLoop["Optimize() Method"]
    
    UserCode -->|"new PPOAgentOptions()"| Options
    UserCode -->|"new(..., options)"| RolloutAgentCtor
    RolloutAgentCtor -->|passes options| AgentFactory
    AgentFactory -->|"options.Width, Depth, UseRNN"| Networks
    AgentFactory -->|"options.LR, AdamBeta1/2, etc."| Optimizers
    AgentFactory -->|"options.LR * 0.5-2.0"| Schedulers
    AgentFactory -->|constructs| PPOOptimize
    Networks --> PPOOptimize
    Optimizers --> PPOOptimize
    Schedulers --> PPOOptimize
    Options --> PPOOptimize
    AgentFactory -->|returns| ProxyAgent
    ProxyAgent -->|"OptimizeModelAsync()"| OptimizeLoop
    PPOOptimize -->|"myOptions.Gamma, ClipEpsilon, etc."| OptimizeLoop
    
    style Options fill:#f9f9f9
    style PPOOptimize fill:#f9f9f9
    style OptimizeLoop fill:#f9f9f9
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:37-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:26-31](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-64](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:28-42]()

## Creating and Using PPOAgentOptions

### Basic Instantiation with Defaults

```csharp
var options = new PPOAgentOptions();
```

This creates an options instance with all default values suitable for most environments.

### Custom Configuration

```csharp
var options = new PPOAgentOptions(
    batchSize: 32,              // Larger batch for more stable gradients
    minibatchSize: 128,         // Enable minibatching for long episodes
    gamma: 0.995f,              // Slightly higher discount for long-term planning
    gaeLambda: 0.98f,           // Higher GAE lambda for lower variance
    lr: 5e-5f,                  // Higher learning rate
    depth: 3,                   // Deeper network
    width: 512,                 // Narrower layers
    clipEpsilon: 0.15f,         // Tighter clipping
    ppoEpochs: 4,               // More optimization passes
    entropyCoefficient: 0.05f,  // Lower entropy for more exploitation
    useRNN: true                // Enable recurrent policy
);
```

All parameters are optional with named arguments, allowing selective override of defaults.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:102-144]()

### Passing to Agent Constructors

```csharp
// Discrete action space
var rolloutAgent = new LocalDiscreteRolloutAgent<float[]>(
    options, 
    environments
);

// Continuous action space
var continuousRolloutAgent = new LocalContinuousRolloutAgent<float[]>(
    options,
    continuousEnvironments
);
```

The rollout agent forwards options to the internal factory, which constructs the appropriate PPO agent variant based on `UseRNN` setting.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:37-42](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:26-31]()

## Optimization Configuration Details

The following diagram shows how specific options parameters are used during the `Optimize()` method execution:

```mermaid
graph TB
    OptimizeEntry["PPOOptimize.Optimize()"]
    CheckBatch{"replayBuffer.NumEpisodes<br/>>= myOptions.BatchSize?"}
    CheckRNN{"myOptions.UseRNN?"}
    CheckMinibatch{"myOptions.MinibatchSize > 1<br/>&& < totalSize?"}
    
    PadTransitions["PadTransitions()<br/>Pad sequences for RNN"]
    CreateTensors["CreateTensorsFromTransitions()"]
    ComputeAdvantages["DiscountedRewardsAndAdvantages()<br/>Uses myOptions.Gamma, GaeLambda"]
    
    MinibatchLoop["For epoch in myOptions.PPOEpochs:<br/>For minibatch in data:"]
    FullBatchLoop["For i in myOptions.PPOEpochs:"]
    
    ActorUpdate["Actor Loss:<br/>-min(surr1, surr2).mean()<br/>- myOptions.EntropyCoefficient * entropy"]
    PolicyClip["torch.clamp(ratios,<br/>1.0 - myOptions.ClipEpsilon,<br/>1.0 + myOptions.ClipEpsilon)"]
    GradClipActor["clip_grad_norm_(<br/>myOptions.ClipGradNorm)"]
    
    CriticUpdate["Critic Loss:<br/>myOptions.CValue *<br/>max(valueLoss1, valueLoss2)"]
    ValueClip["torch.clamp(values - oldValues,<br/>-myOptions.VClipRange,<br/>myOptions.VClipRange)"]
    GradClipCritic["clip_grad_norm_(<br/>myOptions.ClipGradNorm)"]
    
    SchedulerStep["actorLrScheduler.step()<br/>criticLrScheduler.step()"]
    ClearBuffer["replayBuffer.ClearMemory()"]
    
    OptimizeEntry --> CheckBatch
    CheckBatch -->|No| ClearBuffer
    CheckBatch -->|Yes| CheckRNN
    CheckRNN -->|Yes| PadTransitions
    CheckRNN -->|No| CreateTensors
    PadTransitions --> ComputeAdvantages
    CreateTensors --> ComputeAdvantages
    ComputeAdvantages --> CheckMinibatch
    CheckMinibatch -->|Yes| MinibatchLoop
    CheckMinibatch -->|No| FullBatchLoop
    MinibatchLoop --> ActorUpdate
    FullBatchLoop --> ActorUpdate
    ActorUpdate --> PolicyClip
    PolicyClip --> GradClipActor
    GradClipActor --> CriticUpdate
    CriticUpdate --> ValueClip
    ValueClip --> GradClipCritic
    GradClipCritic --> SchedulerStep
    SchedulerStep --> ClearBuffer
    
    style CheckBatch fill:#f9f9f9
    style CheckRNN fill:#f9f9f9
    style CheckMinibatch fill:#f9f9f9
    style ComputeAdvantages fill:#f9f9f9
    style PolicyClip fill:#f9f9f9
    style ValueClip fill:#f9f9f9
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-444](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:248-258](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:275-283]()

## Performance Considerations

### Batch Size vs. Memory

| Configuration | Memory Usage | Gradient Stability | Training Speed |
|---------------|--------------|-------------------|----------------|
| Small batch (4-8) | Low | Low variance | Fast per-iteration |
| Medium batch (16-32) | Moderate | Balanced | Recommended |
| Large batch (64+) | High | High stability | Slow per-iteration |

The replay buffer is cleared after each optimization, so `MemorySize` only needs to accommodate the maximum batch size multiplied by the longest expected episode length.

### Minibatching Trade-offs

Setting `MinibatchSize` > 1 enables processing episodes in chunks, which is essential when:
- Episodes are very long (e.g., continuous control with thousands of steps)
- VRAM is limited
- Batch contains episodes of varying length

However, minibatching can slightly degrade learning quality because it breaks the temporal structure within episodes. Use it only when necessary to fit episodes in memory.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:447-544](), [src/RLMatrix.Common/PPOAgentOptions.cs:95-100]()

### PPO Epochs and Sample Efficiency

The `PPOEpochs` parameter controls how many times the same batch is used for optimization. Higher values improve sample efficiency (more learning per environment interaction) but increase computation time and risk overfitting to the batch.

| PPOEpochs | Sample Efficiency | Computation | Overfitting Risk |
|-----------|------------------|-------------|-----------------|
| 1 | Low | Fast | Minimal |
| 2-4 | Good | Moderate | Low |
| 5-10 | High | Slow | Moderate |
| 10+ | Diminishing returns | Very slow | High |

The default of 2 provides a good balance for most environments.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:240](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:473](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:549]()

### Learning Rate and Scheduler

The base `LR` parameter is used to construct a `CyclicLR` scheduler that oscillates between `LR * 0.5` and `LR * 2.0`. This automatic scheduling helps escape local optima and maintain exploration throughout training. The scheduler steps after each optimization call.

For custom learning rate schedules, implement `UpdateOptimizers()` method, though this currently throws `NotImplementedException` and requires separate actor/critic schedulers.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()

## Options Validation

Currently, `PPOAgentOptions` performs minimal validation. The following constraints are enforced implicitly during execution:

- `BatchSize` must be > 0 (checked in optimization)
- `UseRNN` with `BatchSize` > 1 has limited support (warning in comments)
- `MinibatchSize` must be ≥ 1
- All float parameters should be positive

Future versions may add explicit validation in the constructor or through a validation method.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:422-425](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-434]()

## Comparison with DQN Options

The following table highlights key differences between `PPOAgentOptions` and `DQNAgentOptions`:

| Feature | PPOAgentOptions | DQNAgentOptions |
|---------|----------------|-----------------|
| Batch Semantics | Episodes (cleared after optimization) | Transitions (persistent buffer) |
| Exploration | Entropy coefficient | Epsilon-greedy or Noisy layers |
| Policy Updates | Clipped surrogate objective | TD error minimization |
| Network Architecture | Separate actor-critic | Single Q-network + target |
| RNN Support | Built-in (`UseRNN` flag) | Not supported |
| Advantage Estimation | GAE with lambda | N-step returns |

PPO is generally preferred for continuous control and environments requiring exploration, while DQN excels at discrete action spaces with large state spaces.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:1-147](), [src/RLMatrix.Common/DQNAgentOptions.cs:1-250]()

---

# Page: RNN Support in PPO

# RNN Support in PPO

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This page documents the Recurrent Neural Network (RNN) support in RLMatrix's PPO implementation, including memory state management across episodes, sequence padding and masking during training, and the specialized agent classes for recurrent policies. For general PPO algorithm details, see [PPO Algorithm Details](#5.1). For configuration options, see [PPO Configuration](#5.2).

## Overview

RNN support enables PPO agents to maintain temporal memory across timesteps within an episode, which is useful for partially observable environments where the current observation alone does not provide complete state information. RLMatrix implements RNN-based policies using LSTM (Long Short-Term Memory) networks, with per-environment memory state tracking and specialized training procedures that handle variable-length episode sequences.

### When to Use RNN

RNN-based policies are beneficial when:
- The environment is **partially observable** (POMDP)
- Temporal dependencies exist between observations
- Historical context improves decision-making
- The observation window doesn't capture sufficient information

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-445]()

## Enabling RNN Support

RNN support is enabled through the `PPOAgentOptions` configuration:

| Option | Type | Description |
|--------|------|-------------|
| `UseRNN` | `bool` | Enables recurrent policy networks (default: `false`) |
| `BatchSize` | `int` | Must be set appropriately for RNN training |

When `UseRNN` is enabled:
1. Actor and critic networks are constructed with LSTM layers
2. The `DiscreteRecurrentPPOAgent<T>` or `ContinuousRecurrentPPOAgent<T>` class is instantiated
3. Memory states are tracked per environment
4. Training uses sequence padding and masking

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:422-425](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:18-24]()

## Memory State Management

### Architecture Overview

The proxy agent classes (`LocalDiscretePPOAgent<T>`, `LocalContinuousPPOAgent<T>`) maintain a dictionary mapping environment GUIDs to their LSTM memory states:

```mermaid
graph TB
    RolloutAgent["LocalDiscreteRolloutAgent&lt;T&gt;"]
    ProxyAgent["LocalDiscretePPOAgent&lt;T&gt;"]
    MemoryStore["memoriesStore<br/>Dictionary&lt;Guid, (Tensor?, Tensor?)?&gt;"]
    RecurrentAgent["DiscreteRecurrentPPOAgent&lt;T&gt;"]
    
    Env1["Environment 1<br/>Guid: xxx-1"]
    Env2["Environment 2<br/>Guid: xxx-2"]
    EnvN["Environment N<br/>Guid: xxx-N"]
    
    Memory1["(h1, c1)"]
    Memory2["(h2, c2)"]
    MemoryN["(hN, cN)"]
    
    RolloutAgent --> |"manages"| Env1
    RolloutAgent --> |"manages"| Env2
    RolloutAgent --> |"manages"| EnvN
    
    RolloutAgent --> |"delegates to"| ProxyAgent
    ProxyAgent --> |"stores"| MemoryStore
    ProxyAgent --> |"uses"| RecurrentAgent
    
    Env1 -.-> |"tracked by"| Memory1
    Env2 -.-> |"tracked by"| Memory2
    EnvN -.-> |"tracked by"| MemoryN
    
    MemoryStore --> Memory1
    MemoryStore --> Memory2
    MemoryStore --> MemoryN
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-25](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-42]()

### Memory State Structure

Each environment's memory state is stored as a tuple of two `Tensor` objects:

| Component | Description |
|-----------|-------------|
| `Tensor?` (first) | **Hidden state (h)** - The LSTM's hidden activation |
| `Tensor?` (second) | **Cell state (c)** - The LSTM's internal memory cell |

When an environment has not yet been queried or has been reset, its memory state is `null`.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:19](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinuousPPOAgent.cs:19]()

### State Reset on Episode Completion

When an episode completes, the rollout agent calls `ResetStates()` on the proxy agent, which nullifies the memory for completed episodes:

```mermaid
sequenceDiagram
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent"
    participant Store as "memoriesStore"
    
    Rollout->>Rollout: "Detect episode done"
    Rollout->>Proxy: "ResetStates([(envId, true)])"
    Proxy->>Store: "Check if envId exists"
    Store-->>Proxy: "Found"
    Proxy->>Store: "Set to (null, null)"
    Note over Proxy,Store: "Next action selection<br/>will initialize new state"
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:57-74](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:126]()

## Action Selection with RNN

### Recurrent Action Selection Flow

The `SelectActionsRecurrent()` method processes batches of states with their associated memory states:

```mermaid
graph LR
    Input["Input:<br/>(state, h, c)[]"]
    Retrieve["Retrieve or<br/>Initialize Memory"]
    Forward["Actor Network<br/>Forward Pass"]
    Sample["Sample Actions<br/>from Policy"]
    Update["Update Memory<br/>States"]
    Output["Output:<br/>(actions, h', c')[]"]
    
    Input --> Retrieve
    Retrieve --> Forward
    Forward --> Sample
    Sample --> Update
    Update --> Output
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:9-34](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:95-138]()

### Implementation Details

The proxy agent orchestrates memory state management during action selection:

1. **State Preparation**: For each environment, retrieve current memory state from `memoriesStore` or initialize as `null`
2. **Batch Construction**: Create array of `(T state, Tensor? h, Tensor? c)` tuples
3. **Forward Pass**: Call `SelectActionsRecurrent()` on the recurrent agent
4. **Memory Update**: Store returned memory states back to `memoriesStore` for each environment
5. **Action Return**: Return dictionary mapping environment GUIDs to selected actions

**Discrete Actions:**
[src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:98-118]()

**Continuous Actions:**
[src/RLMatrix/Agents/PPO/Implementations/LocalContinuousPPOAgent.cs:95-119]()

### Per-Environment Forward Pass

In `DiscreteRecurrentPPOAgent<T>`, action selection processes each environment individually to maintain independent memory states:

```mermaid
graph TB
    Loop["For each environment i"]
    NoGrad["torch.no_grad() scope"]
    ToTensor["Convert state to tensor"]
    Forward["actorNet.forward(state, h_i, c_i)"]
    Sample["Sample or greedy action"]
    Store["result[i] = (actions, h'_i, c'_i)"]
    
    Loop --> NoGrad
    NoGrad --> ToTensor
    ToTensor --> Forward
    Forward --> Sample
    Sample --> Store
    Store -.-> Loop
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:9-34]()

## Training with RNN

### Challenge: Variable-Length Episodes

When training with multiple parallel environments, episodes complete at different timesteps, creating sequences of varying lengths. The optimization procedure must handle this by:
1. Padding shorter sequences to match the longest
2. Masking padded timesteps during loss calculation

### Sequence Padding Process

The `PadTransitions()` method handles sequence preparation:

```mermaid
graph TB
    Input["Transitions from<br/>replay buffer"]
    FindFirst["Find first transitions<br/>(where previousTransition == null)"]
    CalcLengths["Calculate sequence<br/>length for each episode"]
    FindMax["Find longest<br/>sequence length"]
    BuildSeqs["Build padded sequences"]
    CreateMask["Create boolean mask<br/>(true = real, false = padding)"]
    Output["Output: paddedSequences<br/>+ mask tensor"]
    
    Input --> FindFirst
    FindFirst --> CalcLengths
    CalcLengths --> FindMax
    FindMax --> BuildSeqs
    BuildSeqs --> CreateMask
    CreateMask --> Output
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-202]()

### Padding Implementation

Key aspects of the padding process:

| Step | Method | Lines |
|------|--------|-------|
| Find episode starts | Filter `previousTransition == null` | [PPOOptimize.cs:115-118]() |
| Calculate lengths | `CalculateSequenceLength()` | [PPOOptimize.cs:160-170]() |
| Add original sequence | `AddInitialSequence()` | [PPOOptimize.cs:172-179]() |
| Pad to max length | `PadSequence()` (recursive) | [PPOOptimize.cs:181-201]() |
| Create mask | `CreateMask()` | [PPOOptimize.cs:142-157]() |

Padded transitions use:
- **State**: Copy of last real state
- **Actions**: Copy of last real actions
- **Reward**: `0f` (zero)
- **Previous/Next links**: Maintained for structure

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:110-202]()

### Masking During Optimization

The `OptimizeModelRNN()` method applies masks throughout the training process:

```mermaid
graph TB
    Pad["PadTransitions()"]
    Stack["Stack sequences<br/>into batches"]
    Forward1["Forward pass (old policy)"]
    Mask1["Apply mask:<br/>torch.masked_select()"]
    CalcAdvantages["Calculate advantages<br/>and returns"]
    Epochs["For each PPO epoch"]
    Forward2["Forward pass (new policy)"]
    Mask2["Apply mask to policy,<br/>entropy, values"]
    CalcLoss["Calculate actor<br/>and critic losses"]
    Backward["Backward pass"]
    
    Pad --> Stack
    Stack --> Forward1
    Forward1 --> Mask1
    Mask1 --> CalcAdvantages
    CalcAdvantages --> Epochs
    Epochs --> Forward2
    Forward2 --> Mask2
    Mask2 --> CalcLoss
    CalcLoss --> Backward
    Backward -.-> Epochs
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:205-298]()

### Masked Operations

The mask is applied at multiple points during optimization:

| Operation | Purpose | Lines |
|-----------|---------|-------|
| `MaskedSelectBatch(policyOld, mask)` | Select valid log probabilities | [PPOOptimize.cs:228]() |
| `torch.masked_select(valueOld, mask)` | Select valid value estimates | [PPOOptimize.cs:229]() |
| `torch.masked_select(rewards, mask)` | Select valid rewards | [PPOOptimize.cs:236]() |
| `torch.masked_select(advantages, mask)` | Select valid advantages | [PPOOptimize.cs:237]() |
| `MaskedSelectBatch(policy, mask)` | Select new policy log probs | [PPOOptimize.cs:246]() |
| `torch.masked_select(entropy, mask)` | Select entropy values | [PPOOptimize.cs:247]() |
| `torch.masked_select(values, mask)` | Select new value estimates | [PPOOptimize.cs:274]() |

The `MaskedSelectBatch()` utility handles masking for multi-dimensional tensors while preserving batch structure:

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:301-322]()

### RNN vs Standard Optimization

The `Optimize()` method routes to the appropriate implementation:

```mermaid
graph TB
    Start["Optimize() called"]
    CheckRNN{"options.UseRNN?"}
    CheckBatch{"batchSize > 1?"}
    OptRNN["OptimizeModelRNN()"]
    OptStandard["Standard optimize<br/>(full batch or minibatch)"]
    
    Start --> CheckRNN
    CheckRNN --> |"true"| CheckBatch
    CheckRNN --> |"false"| OptStandard
    CheckBatch --> |"any"| OptRNN
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-445]()

## Implementation Classes

### DiscreteRecurrentPPOAgent<T>

The recurrent agent for discrete action spaces:

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `SelectActionsRecurrent()` | `(int[], Tensor?, Tensor?)[]` | Select actions with memory states |
| `SelectActions()` | Throws exception | Prevents non-recurrent usage |

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:1-48]()

### ContinuousRecurrentPPOAgent<T>

The recurrent agent for continuous/hybrid action spaces follows the same pattern as discrete but handles continuous action components.

**Sources:** Inferred from [src/RLMatrix/Agents/PPO/Implementations/LocalContinuousPPOAgent.cs:15-161]()

### IDiscretePPOAgent<T> Interface

The agent interface extends `ISelectActionsRecurrent<T>` to support recurrent action selection:

```
IDiscreteAgentCore<T>
IHasMemory<T>
IHasOptimizer<T>
ISavable
ISelectActionsRecurrent<T>  <-- Provides SelectActionsRecurrent() signature
```

**Sources:** [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs:1-14]()

## Configuration Considerations

### Batch Size with RNN

While the code includes a check suggesting batch size > 1 may not be supported, the current implementation does support it through sequence padding:

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:422-425]()

### Memory Management on Load

When loading a saved model, memory states are cleared to ensure fresh initialization:

```
LoadAsync(path):
    _agent.Load(path)
    memoriesStore?.Clear()  // Reset all environment memories
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-40](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinuousPPOAgent.cs:28-33]()

## Usage Example

Integrating RNN support in a training setup:

```csharp
// 1. Enable RNN in options
var options = new PPOAgentOptions
{
    UseRNN = true,
    BatchSize = 32,
    // ... other options
};

// 2. Create rollout agent (automatically uses recurrent variant)
var rolloutAgent = new LocalDiscreteRolloutAgent<float[]>(
    options, 
    environments
);

// 3. Training loop automatically handles memory states
await rolloutAgent.Step(isTraining: true);

// 4. Memory states persist across steps within episodes
// 5. Memory states reset automatically when episodes complete
```

The proxy agent manages memory state tracking transparently, so no additional code is required beyond enabling the `UseRNN` option.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:32-42](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:21-25]()

## Limitations and Notes

1. **No Packed Sequence Implementation**: An alternative `OptimizeRNNPacked()` method exists but is marked as broken and unused
2. **Per-Environment Processing**: Action selection processes environments individually rather than in true batches
3. **Masking Overhead**: The masking approach adds computational overhead compared to packed sequences
4. **Memory Persistence**: Memory states are stored on the client side (in proxy agents), not in the underlying PPO agent

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:367-418](), [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:9-34]()

---

# Page: DQN (Deep Q-Network)

# DQN (Deep Q-Network)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)
- [src/RLMatrix/Utils/NoisyLinear.cs](src/RLMatrix/Utils/NoisyLinear.cs)

</details>



## Purpose and Scope

This page documents the DQN (Deep Q-Network) algorithm implementation in RLMatrix. DQN is a value-based reinforcement learning algorithm that learns to estimate Q-values (action-quality estimates) using neural networks. The implementation supports multiple DQN variants including Double DQN, Dueling DQN, Prioritized Experience Replay, Noisy Networks, and Categorical DQN (C51/Rainbow).

For information about:
- PPO algorithm implementation, see [PPO (Proximal Policy Optimization)](#5)
- DQN algorithm theory and optimization details, see [DQN Algorithm Details](#6.1)
- DQN configuration options, see [DQN Configuration](#6.2)
- Specific DQN variants, see [DQN Variants](#6.3)

## DQN Architecture Overview

```mermaid
graph TB
    subgraph "Agent Composition"
        Factory["DiscreteQAgentFactory&lt;T&gt;"]
        Agent["ComposableQDiscreteAgent&lt;T&gt;"]
        Options["DQNAgentOptions"]
    end
    
    subgraph "Neural Networks"
        PolicyNet["Policy Network<br/>Module&lt;Tensor, Tensor&gt;"]
        TargetNet["Target Network<br/>Module&lt;Tensor, Tensor&gt;"]
        NetProvider["IDQNNetProvider&lt;T&gt;<br/>DQNNetProvider&lt;T&gt;"]
    end
    
    subgraph "Optimization"
        QOptimize["QOptimize&lt;T&gt;"]
        Optimizer["OptimizerHelper<br/>Adam"]
        LRScheduler["LRScheduler<br/>CyclicLR"]
    end
    
    subgraph "Action Selection"
        SelectFunc["SelectActionsFunc"]
        Epsilon["Epsilon-Greedy<br/>or Boltzmann"]
        NoisyReset["ResetNoisyLayers<br/>for Noisy DQN"]
    end
    
    subgraph "Memory"
        ReplayMem["IMemory&lt;T&gt;"]
        Standard["ReplayMemory&lt;T&gt;"]
        Prioritized["PrioritizedReplayMemory&lt;T&gt;"]
    end
    
    subgraph "Tensor Operations"
        QValueCalc["IComputeQValues"]
        StateActionExtract["IExtractStateActionValues"]
        NextStateCalc["IComputeNextStateValues"]
        ExpectedCalc["IComputeExpectedStateActionValues&lt;T&gt;"]
        LossCalc["IComputeLoss"]
    end
    
    Factory -->|creates| Agent
    Factory -->|uses| Options
    Factory -->|creates| PolicyNet
    Factory -->|creates| TargetNet
    Factory -->|uses| NetProvider
    
    Agent -->|contains| PolicyNet
    Agent -->|contains| TargetNet
    Agent -->|contains| QOptimize
    Agent -->|contains| ReplayMem
    Agent -->|contains| SelectFunc
    
    QOptimize -->|updates| PolicyNet
    QOptimize -->|references| TargetNet
    QOptimize -->|uses| Optimizer
    QOptimize -->|uses| LRScheduler
    QOptimize -->|uses| QValueCalc
    QOptimize -->|uses| StateActionExtract
    QOptimize -->|uses| NextStateCalc
    QOptimize -->|uses| ExpectedCalc
    QOptimize -->|uses| LossCalc
    
    QOptimize -->|samples from| ReplayMem
    ReplayMem -.->|variant| Standard
    ReplayMem -.->|variant| Prioritized
    
    SelectFunc -.->|uses| Epsilon
    SelectFunc -.->|may use| NoisyReset
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:1-169]()

## Core Components

### Agent Composition with DiscreteQAgentFactory

The `DiscreteQAgentFactory<T>` class composes DQN agents with various algorithmic variants. The factory pattern enables flexible configuration of DQN components based on `DQNAgentOptions`.

| Component | Interface/Base Class | Purpose |
|-----------|---------------------|---------|
| Policy Network | `Module<Tensor, Tensor>` | Estimates Q-values for state-action pairs |
| Target Network | `Module<Tensor, Tensor>` | Provides stable targets for Q-value updates |
| Optimizer | `OptimizerHelper` | Adam optimizer for network parameters |
| Q-Value Calculator | `IComputeQValues` | Computes Q-values from network output |
| State-Action Extractor | `IExtractStateActionValues` | Extracts Q-values for taken actions |
| Next State Calculator | `IComputeNextStateValues` | Computes Q-values for next states |
| Expected Q Calculator | `IComputeExpectedStateActionValues<T>` | Computes target Q-values |
| Loss Calculator | `IComputeLoss` | Computes optimization loss |

The factory method `ComposeQAgent` at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99]() instantiates these components based on configuration flags:

```mermaid
graph LR
    Options["DQNAgentOptions"]
    
    Options -->|"CategoricalDQN=true"| CategoricalImpl["Categorical Implementations<br/>CategoricalComputeQValues<br/>CategoricalExtractStateActionValues<br/>C51ComputeNextStateValues"]
    Options -->|"CategoricalDQN=false"| BaseImpl["Base Implementations<br/>BaseComputeQValues<br/>BaseExtractStateActionValues<br/>BaseComputeNextStateValues"]
    
    Options -->|"NoisyLayers=true"| NoisyCache["Cache NoisyLinear modules<br/>for noise reset"]
    
    Options -->|"PrioritizedExperienceReplay=true"| PER["PrioritizedReplayMemory&lt;T&gt;"]
    Options -->|"PrioritizedExperienceReplay=false"| Standard["ReplayMemory&lt;T&gt;"]
    
    CategoricalImpl --> Agent["ComposableQDiscreteAgent&lt;T&gt;"]
    BaseImpl --> Agent
    NoisyCache --> Agent
    PER --> Agent
    Standard --> Agent
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-118]()

### QOptimize: The Optimization Core

The `QOptimize<T>` class at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:12-169]() orchestrates the Q-learning update process:

```mermaid
sequenceDiagram
    participant Agent as "DQN Agent"
    participant QOpt as "QOptimize&lt;T&gt;"
    participant Memory as "IMemory&lt;T&gt;"
    participant Policy as "Policy Network"
    participant Target as "Target Network"
    participant Dashboard as "DashboardProvider"
    
    Agent->>QOpt: Optimize(ReplayBuffer)
    
    alt "GAIL enabled"
        QOpt->>Memory: Get samples
        QOpt->>QOpt: OptimiseDiscriminator
    end
    
    alt "Insufficient samples"
        QOpt-->>Agent: Return (no optimization)
    end
    
    QOpt->>Memory: Sample(BatchSize)
    Memory-->>QOpt: transitions
    
    QOpt->>QOpt: CreateTensorsFromTransitions
    Note over QOpt: Creates state, action,<br/>reward batches
    
    alt "GAIL reward augmentation"
        QOpt->>QOpt: AugmentRewardBatch
    end
    
    QOpt->>Policy: forward(stateBatch)
    Policy-->>QOpt: qValuesAllHeads
    
    QOpt->>QOpt: ExtractStateActionValues
    Note over QOpt: Get Q-values for<br/>actions taken
    
    QOpt->>Target: forward(nonFinalNextStates)
    QOpt->>QOpt: ComputeNextStateValues
    Note over QOpt: May use Double DQN
    
    QOpt->>QOpt: ComputeExpectedStateActionValues
    Note over QOpt: Target = reward + gamma * nextQ
    
    QOpt->>QOpt: ComputeLoss
    QOpt->>QOpt: UpdateModel
    
    Note over QOpt: Backward pass,<br/>gradient clipping,<br/>optimizer step
    
    QOpt->>QOpt: Check updateCounter
    alt "updateCounter >= SoftUpdateInterval"
        QOpt->>QOpt: SoftUpdateTargetNetwork
        Note over QOpt: TargetNet = (1-TAU)*TargetNet<br/>+ TAU*PolicyNet
    end
    
    QOpt->>Dashboard: UpdateLoss
    QOpt->>Dashboard: UpdateLearningRate
    
    alt "Prioritized Replay"
        QOpt->>Memory: UpdatePriority(indices, TD-errors)
    end
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:126-138](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:143-166]()

### Target Network Soft Updates

The soft update mechanism at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:143-166]() stabilizes learning by gradually updating target network parameters:

```
targetParams = (1 - TAU) * targetParams + TAU * policyParams
```

The implementation uses vectorized operations for efficiency:
1. Flatten all target and policy parameters into single tensors
2. Perform soft update in one operation: `targetTensor.mul_(1 - TAU).add_(policyTensor, alpha: TAU)`
3. Copy updated values back to target network parameters

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:143-166]()

## Action Selection Strategies

The factory configures action selection functions based on option flags. The method `GetActionSelectFuncFromOptions` at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-151]() returns different implementations:

| Options | Implementation | Description |
|---------|----------------|-------------|
| Vanilla + Unbatched | `VanillaActionSelection` | Epsilon-greedy per environment |
| Vanilla + Batched | `VanillaActionSelectionBatched` | Epsilon-greedy with batched inference |
| Vanilla + Batched + Boltzmann | `VanillaActionSelectionBatchedBoltzmann` | Softmax sampling with temperature |
| Noisy + Unbatched | `NoisyActionSelection` | Uses NoisyLinear layers for exploration |
| Noisy + Batched | `NoisyActionSelectionBatched` | Batched noisy exploration |
| Categorical + Unbatched | `CategoricalActionSelection` | Distribution-based Q-values |
| Categorical + Noisy + Batched | `CategoricalNoisyActionSelectionBatched` | Combined categorical + noisy |

### Epsilon-Greedy Exploration

Standard epsilon-greedy implementation at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:155-174]():

```
epsThreshold = EPS_END + (EPS_START - EPS_END) * exp(-episodeCount / EPS_DECAY)

if random() > epsThreshold (or not training):
    action = argmax(Q-values)
else:
    action = random action
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:155-174](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-269]()

### Noisy Networks for Exploration

When `NoisyLayers=true`, the network uses `NoisyLinear` layers at [src/RLMatrix/Utils/NoisyLinear.cs:1-53]() instead of standard linear layers. These layers add learnable Gaussian noise to weights during training:

```
noisy_weight = weight + weight_epsilon
noisy_bias = bias + bias_epsilon
```

The factory caches `NoisyLinear` modules and provides a `ResetNoisyLayers` function that re-samples noise before each forward pass at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65]().

**Sources:** [src/RLMatrix/Utils/NoisyLinear.cs:1-53](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65]()

### Boltzmann (Softmax) Exploration

Boltzmann exploration at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:360-401]() samples actions according to softmax probabilities:

```
actionProbs = softmax(Q-values / temperature)
action = sample from actionProbs distribution
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:360-401]()

## Network Architecture

### Network Provider Interface

The `IDQNNetProvider<T>` interface allows custom network architectures. The default `DQNNetProvider<T>` creates networks based on state/action dimensions and options:

```mermaid
graph TB
    EnvSize["EnvSizeDTO&lt;T&gt;<br/>stateSize: OneOf&lt;int, (int,int)&gt;<br/>actionSize: int[]"]
    
    Provider["DQNNetProvider&lt;T&gt;"]
    
    Options["Options:<br/>- DuelingDQN<br/>- CategoricalDQN<br/>- NoisyLayers<br/>- Width/Depth"]
    
    EnvSize --> Provider
    Options --> Provider
    
    Provider -->|"1D states"| Net1D["DQN1D or DuelingDQN1D<br/>or CategoricalDQN1D"]
    Provider -->|"2D states (images)"| Net2D["DQN2D or DuelingDQN2D<br/>or CategoricalDQN2D"]
    
    Net1D -->|"NoisyLayers=true"| Noisy1["Uses NoisyLinear<br/>instead of Linear"]
    Net2D -->|"NoisyLayers=true"| Noisy2["Uses NoisyLinear<br/>instead of Linear"]
    
    Net1D -->|"output"| OutShape["Shape: [batch, heads * actions]<br/>or [batch, heads * actions * atoms]"]
    Net2D -->|"output"| OutShape
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-104](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:22-23]()

### Dueling Architecture

When `DuelingDQN=true`, the network splits into:
- **Value stream**: Estimates state value V(s)
- **Advantage stream**: Estimates action advantages A(s,a)
- **Output**: Q(s,a) = V(s) + (A(s,a) - mean(A(s,:)))

**Sources:** [src/RLMatrix/Common/DQNAgentOptions.cs:140-144]()

### Categorical DQN (C51) Architecture

When `CategoricalDQN=true`, the network outputs a distribution over possible Q-values instead of point estimates. The distribution is represented by `NumAtoms` discrete values spanning `[VMin, VMax]`:

```mermaid
graph LR
    State["State s"] --> Network["DQN Network"]
    Network -->|"output shape"| Dist["[batch, heads, actions, NumAtoms]"]
    Dist --> Softmax["Softmax over atoms"]
    Softmax --> Distribution["Probability distribution<br/>over value range"]
    
    Support["Support tensor:<br/>linspace(VMin, VMax, NumAtoms)"] --> ExpectedQ["Expected Q-value"]
    Distribution --> ExpectedQ
    ExpectedQ -->|"Q(s,a) = Σ prob_i * support_i"| Action["Action selection"]
```

The support tensor is cached at agent creation at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:68-72](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:556-560]().

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:556-560]()

## Experience Replay

### Memory Interface and Implementations

DQN uses the `IMemory<T>` interface for experience storage. Two implementations are available:

| Implementation | Selection Criteria | Description |
|----------------|-------------------|-------------|
| `ReplayMemory<T>` | `PrioritizedExperienceReplay=false` | Uniform random sampling |
| `PrioritizedReplayMemory<T>` | `PrioritizedExperienceReplay=true` | Samples based on TD-error priorities |

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118]()

### Prioritized Experience Replay (PER)

When using PER, the optimization loop updates priorities after computing TD-errors at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:104-108](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:113-123]():

```
TD-error = |Q(s,a) - target_Q|
priority = TD-error + epsilon  (epsilon prevents zero probability)
```

The implementation:
1. Computes TD-errors: `(stateActionValues - expectedStateActionValues).abs()`
2. Extracts errors to CPU: `Utilities<T>.ExtractTensorData(tdErrors)`
3. Updates priorities: `prioritizedReplayBuffer.UpdatePriority(index, error + 0.001f)`

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:104-123]()

## DQN Training Loop Integration

```mermaid
sequenceDiagram
    participant Env as "Environment(s)"
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent<br/>(IDiscreteProxy)"
    participant DQN as "ComposableQDiscreteAgent&lt;T&gt;"
    participant Memory as "IMemory&lt;T&gt;"
    participant QOpt as "QOptimize&lt;T&gt;"
    
    loop "Training Episodes"
        Rollout->>Env: Reset()
        Env-->>Rollout: initial states
        
        loop "Episode Steps"
            Rollout->>Proxy: Step(states)
            Proxy->>DQN: SelectActions(states, isTraining=true)
            
            alt "Epsilon > random() or Noisy/Boltzmann"
                DQN->>DQN: Explore (random/noisy/softmax)
            else
                DQN->>DQN: Exploit (argmax Q-values)
            end
            
            DQN-->>Proxy: actions
            Proxy-->>Rollout: actions
            
            Rollout->>Env: Step(actions)
            Env-->>Rollout: (states', rewards, dones)
            
            Rollout->>Rollout: Store transitions in episodes
        end
        
        Rollout->>Memory: Add completed episodes
        Rollout->>QOpt: Optimize(Memory)
        
        alt "Memory.Length >= BatchSize"
            QOpt->>Memory: Sample(BatchSize)
            QOpt->>QOpt: Compute loss, update network
            QOpt->>QOpt: Soft update target network
        end
    end
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112]()

## Configuration via DQNAgentOptions

The `DQNAgentOptions` class at [src/RLMatrix.Common/DQNAgentOptions.cs:1-249]() provides comprehensive configuration for DQN agents:

### Memory and Batch Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `BatchSize` | 64 | Number of experiences sampled per optimization step |
| `MemorySize` | 10000 | Maximum replay buffer capacity |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:20-32]()

### Learning Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `GAMMA` | 0.99 | Discount factor for future rewards |
| `LR` | 0.001 | Learning rate for Adam optimizer |
| `TAU` | 0.5 | Soft update rate for target network (0.0-1.0) |
| `SoftUpdateInterval` | 1 | Steps between target network updates |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:34-76]()

### Exploration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `EPS_START` | 1.0 | Initial epsilon for ε-greedy exploration |
| `EPS_END` | 0.005 | Minimum epsilon value |
| `EPS_DECAY` | 80.0 | Decay rate (episodes) |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:42-62]()

### Network Architecture

| Parameter | Default | Description |
|-----------|---------|-------------|
| `Depth` | 2 | Number of hidden layers |
| `Width` | 1024 | Neurons per hidden layer |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:79-88]()

### Optimizer Settings

| Parameter | Default | Description |
|-----------|---------|-------------|
| `AdamBeta1` | 0.99 | Adam momentum parameter |
| `AdamBeta2` | 0.99 | Adam second moment parameter |
| `AdamEpsilon` | 1e-8 | Adam numerical stability constant |
| `L2RegularizationWeight` | 0.001 | Weight decay for regularization |
| `UseAdamAmsgrad` | true | Use AMSGrad variant of Adam |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:10-20]()

### Algorithm Variant Flags

| Parameter | Default | Description |
|-----------|---------|-------------|
| `DoubleDQN` | false | Use Double DQN for action selection |
| `DuelingDQN` | false | Use dueling network architecture |
| `NoisyLayers` | false | Use noisy layers for exploration |
| `CategoricalDQN` | false | Use distributional RL (C51) |
| `PrioritizedExperienceReplay` | false | Use prioritized sampling |
| `BoltzmannExploration` | false | Use softmax action selection |
| `BatchedInputProcessing` | false | Batch inference for multiple environments |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:135-175]()

### Categorical DQN Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `NumAtoms` | 51 | Number of discrete values in distribution |
| `VMin` | 1.0 | Minimum Q-value in support |
| `VMax` | 400.0 | Maximum Q-value in support |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:91-112]()

### Noisy Networks Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `NoisyLayersScale` | 0.00015 | Standard deviation of noise |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:178-181]()

## GAIL Integration

DQN can optionally integrate with GAIL (Generative Adversarial Imitation Learning) for reward augmentation. When a `GAIL<T>` instance is provided at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:78-92](), the optimization loop:

1. Trains the GAIL discriminator on agent and expert experiences
2. Augments reward batches with discriminator predictions before computing target Q-values

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:78-92](), [src/RLMatrix/GAIL/GAIL.cs:1-198]()

## Usage Example

```csharp
// Configure DQN with Rainbow components
var options = new DQNAgentOptions(
    batchSize: 128,
    memorySize: 50000,
    gamma: 0.99f,
    doubleDQN: true,           // Use Double DQN
    duelingDQN: true,          // Use Dueling architecture
    noisyLayers: true,         // Use Noisy Networks
    categoricalDQN: true,      // Use distributional RL
    prioritizedExperienceReplay: true,  // Use PER
    numAtoms: 51,
    vMin: -10f,
    vMax: 10f
);

// Create agent
var agent = DiscreteQAgentFactory<float[]>.ComposeQAgent(
    options,
    ActionSizes: new int[] { 4 },  // Single head, 4 actions
    StateSizes: OneOf<int, (int, int)>.FromT0(84),  // State dimension
    netProvider: null  // Use default network
);

// Agent is now ready for training with rollout agent
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99](), [src/RLMatrix.Common/DQNAgentOptions.cs:184-247]()

---

# Page: DQN Algorithm Details

# DQN Algorithm Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose and Scope

This page provides a detailed technical explanation of the Deep Q-Network (DQN) algorithm as implemented in RLMatrix. It covers the core Q-learning principles, the policy/target network architecture, the optimization loop, target network updates, and action selection strategies.

For DQN configuration options and hyperparameters, see [DQN Configuration](#6.2). For information about DQN variants (Double DQN, Dueling DQN, Prioritized Experience Replay, Categorical DQN, Rainbow), see [DQN Variants](#6.3). For general agent concepts, see [Agents and Policies](#2.1).

---

## Q-Learning Fundamentals

DQN is a value-based reinforcement learning algorithm that learns a Q-function, which estimates the expected cumulative reward for taking action `a` in state `s`:

**Q-value Definition:**
```
Q(s, a) = Expected cumulative discounted reward from taking action a in state s
```

The Q-function is updated using the **Bellman equation**:

```
Q(s, a) = r + γ * max_a' Q(s', a')
```

Where:
- `r` is the immediate reward
- `γ` (gamma) is the discount factor
- `s'` is the next state
- `max_a' Q(s', a')` is the maximum Q-value over all actions in the next state

In DQN, a neural network approximates this Q-function, outputting Q-values for all possible actions given an input state.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:1-169](), [src/RLMatrix.Common/DQNAgentOptions.cs:34-39]()

---

## DQN Network Architecture

DQN uses two separate neural networks with identical architectures:

| Network | Role | Updates |
|---------|------|---------|
| **Policy Network** | Actively learns and selects actions during training | Updated every optimization step via gradient descent |
| **Target Network** | Provides stable target Q-values for loss calculation | Updated periodically via soft update from policy network |

The separation of policy and target networks stabilizes training by preventing the "moving target" problem where both the predicted Q-values and the target Q-values change simultaneously.

```mermaid
graph TB
    State["State Tensor<br/>(batch_size, state_dim)"]
    
    subgraph "Policy Network"
        PolicyNet["PolicyNet<br/>Module&lt;Tensor, Tensor&gt;"]
        PolicyForward["Forward Pass"]
        QValues["Q-Values<br/>(batch_size, num_heads, num_actions)"]
    end
    
    subgraph "Target Network"
        TargetNet["TargetNet<br/>Module&lt;Tensor, Tensor&gt;"]
        TargetForward["Forward Pass"]
        TargetQValues["Target Q-Values<br/>(batch_size, num_heads, num_actions)"]
    end
    
    subgraph "Update Process"
        GradientDescent["Gradient Descent<br/>Optimizer.step()"]
        SoftUpdate["Soft Update<br/>θ_target = (1-τ)θ_target + τθ_policy"]
    end
    
    State --> PolicyForward
    PolicyForward --> PolicyNet
    PolicyNet --> QValues
    
    State --> TargetForward
    TargetForward --> TargetNet
    TargetNet --> TargetQValues
    
    QValues --> GradientDescent
    GradientDescent --> PolicyNet
    
    PolicyNet -.->|"Every SoftUpdateInterval steps"| SoftUpdate
    SoftUpdate --> TargetNet
    
    style PolicyNet fill:#f9f9f9,stroke:#333
    style TargetNet fill:#f9f9f9,stroke:#333
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:14-15,29-30,143-166](), [src/RLMatrix.Common/DQNAgentOptions.cs:65-69,122-125]()

---

## The Optimization Loop

The core DQN training logic resides in `QOptimize<T>.Optimize()`. This method performs one optimization step using a batch of transitions sampled from the replay buffer.

```mermaid
sequenceDiagram
    participant RB as "ReplayBuffer<br/>IMemory&lt;T&gt;"
    participant QO as "QOptimize.Optimize()"
    participant PN as "PolicyNet"
    participant TN as "TargetNet"
    participant Opt as "Optimizer"
    
    QO->>RB: Sample(BatchSize)
    RB-->>QO: transitions[]
    
    QO->>QO: CreateTensorsFromTransitions()<br/>(states, actions, rewards, next_states, masks)
    
    QO->>PN: forward(stateBatch)
    PN-->>QO: qValuesAllHeads
    
    QO->>QO: ExtractStateActionValues()<br/>(select Q-values for taken actions)
    
    QO->>TN: forward(nonFinalNextStates)
    TN-->>QO: nextStateQValues
    
    QO->>QO: ComputeNextStateValues()<br/>(max Q-values or Double DQN)
    
    QO->>QO: ComputeExpectedStateActionValues()<br/>(r + γ * max_a' Q(s', a'))
    
    QO->>QO: ComputeLoss()<br/>(MSE or Huber loss)
    
    QO->>Opt: zero_grad()
    QO->>QO: loss.backward()
    QO->>QO: clip_grad_value_()
    QO->>Opt: step()
    
    alt Every SoftUpdateInterval steps
        QO->>QO: SoftUpdateTargetNetwork()
    end
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112,126-138]()

---

### Step-by-Step Breakdown

#### 1. Sample Transitions

```csharp
var transitions = ReplayBuffer.Sample(myOptions.BatchSize);
Utilities<T>.CreateTensorsFromTransitions(ref myDevice, transitions, 
    out Tensor nonFinalMask, 
    out Tensor stateBatch, 
    out Tensor nonFinalNextStates, 
    out Tensor actionBatch, 
    out Tensor rewardBatch);
```

Samples a batch of transitions from the replay buffer and converts them into tensors. The `nonFinalMask` identifies which transitions are not terminal states.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:86-87]()

#### 2. Compute Q-Values from Policy Network

```csharp
Tensor qValuesAllHeads = QValuesCalculator.ComputeQValues(stateBatch, PolicyNet);
```

The policy network performs a forward pass on the state batch, producing Q-values for all action heads. For a discrete action space with multiple heads, this produces a tensor of shape `(batch_size, num_heads, num_actions)`.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:93]()

#### 3. Extract State-Action Values

```csharp
Tensor stateActionValues = StateActionValueExtractor.ExtractStateActionValues(qValuesAllHeads, actionBatch);
```

Extracts the Q-values corresponding to the actions that were actually taken. This is `Q(s, a)` from the Bellman equation.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:94]()

#### 4. Compute Next State Values

```csharp
Tensor nextStateValues = NextStateValuesCalculator.ComputeNextStateValues(
    nonFinalNextStates, TargetNet, PolicyNet, myOptions, ActionSizes, myDevice);
```

Computes the maximum Q-value in the next state using the target network: `max_a' Q(s', a')`. The implementation varies based on whether Double DQN is enabled:

- **Standard DQN**: `max_a' TargetNet(s')`
- **Double DQN**: Uses policy network to select action, target network to evaluate: `TargetNet(s', argmax_a' PolicyNet(s'))`

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:95]()

#### 5. Compute Expected State-Action Values

```csharp
Tensor expectedStateActionValues = ExpectedStateActionValuesCalculator.ComputeExpectedStateActionValues(
    nextStateValues, rewardBatch, nonFinalMask, myOptions, transitions, ActionSizes, myDevice);
```

Computes the target Q-value using the Bellman equation:

```
target = r + γ * max_a' Q(s', a')  [for non-terminal states]
target = r                          [for terminal states]
```

The `nonFinalMask` ensures terminal states only use the immediate reward.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:96]()

#### 6. Compute Loss

```csharp
Tensor loss = LossCalculator.ComputeLoss(stateActionValues, expectedStateActionValues);
```

Calculates the loss between predicted and target Q-values. Typically uses Mean Squared Error (MSE) or Huber loss:

```
Loss = MSE(Q(s, a), r + γ * max_a' Q(s', a'))
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:98]()

#### 7. Update Model

```csharp
Optimizer.zero_grad();
loss.backward();
torch.nn.utils.clip_grad_value_(PolicyNet.parameters(), 100);
Optimizer.step();
```

Performs gradient descent on the policy network:
1. Zero out previous gradients
2. Compute gradients via backpropagation
3. Clip gradients to prevent exploding gradients
4. Update network parameters

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:128-131]()

---

## Target Network Soft Updates

After every `SoftUpdateInterval` optimization steps, the target network is updated using a **soft update** (also called Polyak averaging):

```
θ_target = (1 - τ) * θ_target + τ * θ_policy
```

Where `τ` (TAU) is a small value (default 0.5 in RLMatrix) that controls how quickly the target network tracks the policy network.

### Vectorized Implementation

```mermaid
graph LR
    subgraph "SoftUpdateTargetNetwork()"
        PolicyParams["PolicyNet.parameters()"]
        TargetParams["TargetNet.parameters()"]
        
        Flatten1["Flatten & Concatenate<br/>torch.cat(flatten())"]
        Flatten2["Flatten & Concatenate<br/>torch.cat(flatten())"]
        
        SoftUpdateOp["targetTensor.mul_(1-τ).add_(policyTensor, α=τ)"]
        
        Reshape["Reshape & Copy Back<br/>narrow().view_as()"]
        
        PolicyParams --> Flatten1
        TargetParams --> Flatten2
        Flatten1 --> SoftUpdateOp
        Flatten2 --> SoftUpdateOp
        SoftUpdateOp --> Reshape
        Reshape --> TargetParams
    end
    
    style SoftUpdateOp fill:#f9f9f9,stroke:#333
```

The implementation uses an optimized vectorized approach:

1. **Flatten all parameters** into single tensors
2. **Perform the soft update** in one vectorized operation
3. **Reshape and copy back** to individual parameter tensors

This approach is significantly faster than updating parameters individually in a loop.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:133-138,143-166]()

**Key Implementation Details:**

```csharp
private void SoftUpdateTargetNetwork()
{
    using (torch.no_grad())
    {
        var targetParams = TargetNet.parameters().ToList();
        var policyParams = PolicyNet.parameters().ToList();

        // Combine all parameters into single tensors
        var targetTensor = torch.cat(targetParams.Select(p => p.flatten()).ToList());
        var policyTensor = torch.cat(policyParams.Select(p => p.flatten()).ToList());

        // Perform the soft update in a single operation
        targetTensor.mul_(1 - myOptions.TAU).add_(policyTensor, alpha: myOptions.TAU);

        // Update the target network parameters
        int index = 0;
        foreach (var param in targetParams)
        {
            var flatSize = (int)param.numel();
            param.copy_(targetTensor.narrow(0, index, flatSize).view_as(param));
            index += flatSize;
        }
    }
}
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:143-166]()

---

## Exploration Strategy: Epsilon-Greedy

DQN uses an **epsilon-greedy** exploration strategy that balances exploration (random actions) and exploitation (selecting best known actions).

### Epsilon Decay Schedule

The probability of taking a random action (`epsilon`) decays exponentially over time:

```
ε(t) = ε_end + (ε_start - ε_end) * exp(-t / ε_decay)
```

| Parameter | Default | Description |
|-----------|---------|-------------|
| `EPS_START` | 1.0 | Initial epsilon (100% exploration) |
| `EPS_END` | 0.005 | Minimum epsilon (0.5% exploration) |
| `EPS_DECAY` | 80 | Rate of decay |

```mermaid
graph LR
    subgraph "Action Selection Decision"
        Random["Random.NextDouble()"]
        EpsThreshold["ε_threshold = ε_end + (ε_start - ε_end) * exp(-episode / ε_decay)"]
        Compare{{"random > ε_threshold<br/>OR<br/>!isTraining"}}
        
        Exploit["Greedy Action<br/>argmax Q(s, a)"]
        Explore["Random Action<br/>Random.Next(actionSize)"]
        
        Random --> Compare
        EpsThreshold --> Compare
        Compare -->|Yes| Exploit
        Compare -->|No| Explore
    end
    
    style Compare fill:#f9f9f9,stroke:#333
```

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:42-62](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:155-174]()

### Action Selection Implementation

The action selection logic varies based on agent configuration:

| Configuration | Function |
|--------------|----------|
| Standard | `VanillaActionSelection` |
| Noisy Layers | `NoisyActionSelection` |
| Categorical DQN | `CategoricalActionSelection` |
| Categorical + Noisy | `CategoricalNoisyActionSelection` |
| Batched Processing | `*ActionSelectionBatched` variants |
| Boltzmann Exploration | `*ActionSelectionBatchedBoltzmann` variants |

**Standard epsilon-greedy action selection:**

```csharp
private static int[][] VanillaActionSelection(T[] states, ComposableQDiscreteAgent<T> agent, bool isTraining)
{
    int[][] actions = new int[states.Length][];
    double epsThreshold = agent.Options.EPS_END + (agent.Options.EPS_START - agent.Options.EPS_END) *
        Math.Exp(-1.0 * agent.episodeCount / agent.Options.EPS_DECAY);

    for (int i = 0; i < states.Length; i++)
    {
        if (agent.Random.NextDouble() > epsThreshold || !isTraining)
        {
            actions[i] = ActionsFromState(states[i], agent.policyNet, agent.ActionSizes, agent.Device);
        }
        else
        {
            actions[i] = RandomActions(agent.ActionSizes, agent.Random);
        }
    }

    return actions;
}
```

**During inference** (`isTraining = false`), epsilon is ignored and the agent always selects the greedy action.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-174,240-269]()

---

## Action Selection: Training vs Inference

```mermaid
graph TB
    SelectActions["SelectActionsFunc(states, agent, isTraining)"]
    
    TrainingMode{{"isTraining?"}}
    
    subgraph "Training Mode"
        UseEpsilon["Apply ε-greedy"]
        CheckEpsilon{{"random > ε?"}}
        Exploit1["Greedy: argmax Q(s,a)"]
        Explore["Random Action"]
    end
    
    subgraph "Inference Mode"
        AlwaysGreedy["Always Greedy<br/>argmax Q(s,a)"]
    end
    
    subgraph "Greedy Action Selection"
        Forward["PolicyNet.forward(state)"]
        ArgMax["argmax over action dimension"]
        Action["Selected Action"]
    end
    
    SelectActions --> TrainingMode
    
    TrainingMode -->|Yes| UseEpsilon
    TrainingMode -->|No| AlwaysGreedy
    
    UseEpsilon --> CheckEpsilon
    CheckEpsilon -->|Yes| Exploit1
    CheckEpsilon -->|No| Explore
    
    Exploit1 --> Forward
    AlwaysGreedy --> Forward
    Forward --> ArgMax
    ArgMax --> Action
    
    style TrainingMode fill:#f9f9f9,stroke:#333
    style CheckEpsilon fill:#f9f9f9,stroke:#333
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:86-92,155-199]()

---

## Integration with GAIL

When GAIL (Generative Adversarial Imitation Learning) is enabled, the optimization loop includes reward augmentation:

```csharp
if (myGAIL != null)
{
    myGAIL.OptimiseDiscriminator(ReplayBuffer);
    rewardBatch = myGAIL.AugmentRewardBatch(stateBatch, actionBatch, rewardBatch);
}
```

GAIL modifies the reward signal based on how closely the agent's behavior matches expert demonstrations. This allows DQN to learn from demonstrations rather than solely from environment rewards. For more details on GAIL, see [GAIL (Generative Adversarial Imitation Learning)](#7).

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:78-92](), [src/GAIL/GAIL.cs:1-197]()

---

## Batch Optimization Flow Summary

The complete optimization flow for a single training step:

| Step | Operation | Tensor Shape | Code Reference |
|------|-----------|--------------|----------------|
| 1 | Sample transitions | `(batch_size,)` | [QOptimize.cs:86]() |
| 2 | Create state tensor | `(batch_size, state_dim)` | [QOptimize.cs:87]() |
| 3 | Forward pass (policy) | `(batch_size, num_heads, num_actions)` | [QOptimize.cs:93]() |
| 4 | Extract Q(s,a) | `(batch_size, num_heads)` | [QOptimize.cs:94]() |
| 5 | Forward pass (target) | `(batch_size, num_heads, num_actions)` | [QOptimize.cs:95]() |
| 6 | Compute max Q(s',a') | `(batch_size, num_heads)` | [QOptimize.cs:95]() |
| 7 | Compute target | `(batch_size, num_heads)` | [QOptimize.cs:96]() |
| 8 | Compute loss | scalar | [QOptimize.cs:98]() |
| 9 | Backpropagation | - | [QOptimize.cs:129]() |
| 10 | Gradient clipping | - | [QOptimize.cs:130]() |
| 11 | Parameter update | - | [QOptimize.cs:131]() |
| 12 | Soft update (periodic) | - | [QOptimize.cs:133-137]() |

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-138]()

---

## Composable Architecture

DQN's optimization logic is decomposed into strategy interfaces, allowing variants to inject different implementations:

```mermaid
graph TB
    QOptimize["QOptimize&lt;T&gt;<br/>Main orchestrator"]
    
    subgraph "Strategy Interfaces"
        IComputeQValues["IComputeQValues<br/>ComputeQValues()"]
        IExtractStateActionValues["IExtractStateActionValues<br/>ExtractStateActionValues()"]
        IComputeNextStateValues["IComputeNextStateValues<br/>ComputeNextStateValues()"]
        IComputeExpectedStateActionValues["IComputeExpectedStateActionValues&lt;T&gt;<br/>ComputeExpectedStateActionValues()"]
        IComputeLoss["IComputeLoss<br/>ComputeLoss()"]
    end
    
    subgraph "Base Implementations"
        BaseComputeQValues["BaseComputeQValues"]
        BaseExtractStateActionValues["BaseExtractStateActionValues"]
        BaseComputeNextStateValues["BaseComputeNextStateValues"]
        BaseComputeExpectedStateActionValues["BaseComputeExpectedStateActionValues&lt;T&gt;"]
        BaseComputeLoss["BaseComputeLoss"]
    end
    
    subgraph "Categorical DQN Implementations"
        CategoricalComputeQValues["CategoricalComputeQValues"]
        CategoricalExtractStateActionValues["CategoricalExtractStateActionValues"]
        C51ComputeNextStateValues["C51ComputeNextStateValues"]
        CategoricalComputeExpectedStateActionValues["CategoricalComputeExpectedStateActionValues&lt;T&gt;"]
        CategoricalComputeLoss["CategoricalComputeLoss"]
    end
    
    QOptimize --> IComputeQValues
    QOptimize --> IExtractStateActionValues
    QOptimize --> IComputeNextStateValues
    QOptimize --> IComputeExpectedStateActionValues
    QOptimize --> IComputeLoss
    
    IComputeQValues -.->|Standard DQN| BaseComputeQValues
    IComputeQValues -.->|Categorical DQN| CategoricalComputeQValues
    
    IExtractStateActionValues -.->|Standard DQN| BaseExtractStateActionValues
    IExtractStateActionValues -.->|Categorical DQN| CategoricalExtractStateActionValues
    
    IComputeNextStateValues -.->|Standard DQN| BaseComputeNextStateValues
    IComputeNextStateValues -.->|Categorical DQN| C51ComputeNextStateValues
    
    IComputeExpectedStateActionValues -.->|Standard DQN| BaseComputeExpectedStateActionValues
    IComputeExpectedStateActionValues -.->|Categorical DQN| CategoricalComputeExpectedStateActionValues
    
    IComputeLoss -.->|Standard DQN| BaseComputeLoss
    IComputeLoss -.->|Categorical DQN| CategoricalComputeLoss
    
    style QOptimize fill:#f9f9f9,stroke:#333
```

This pattern allows the same `QOptimize<T>` class to handle both standard DQN and Categorical DQN (C51) by injecting the appropriate strategy implementations. The factory pattern in `DiscreteQAgentFactory<T>` selects the correct implementations based on `DQNAgentOptions`.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:19-23,28-56](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54]()

---

# Page: DQN Configuration (DQNAgentOptions)

# DQN Configuration (DQNAgentOptions)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose and Scope

This page documents the configuration system for DQN agents in RLMatrix, specifically the `DQNAgentOptions` class and its parameters. This page focuses on the available configuration options, their default values, and how they interact with the DQN implementation. For details about the DQN algorithm itself, see [DQN Algorithm Details](#6.1). For information about specific DQN variants (Double DQN, Dueling DQN, Categorical DQN, etc.), see [DQN Variants](#6.3).

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:1-249]()

## Overview

The `DQNAgentOptions` class serves as the central configuration mechanism for all DQN agents in RLMatrix. It implements the `IAgentOptions` interface and contains approximately 40 configurable parameters that control:

- Core RL hyperparameters (discount factor, batch size, memory size)
- Exploration strategy (epsilon-greedy or Boltzmann)
- Neural network architecture (depth, width)
- Optimizer settings (learning rate, Adam parameters)
- Algorithm variant flags (Double DQN, Dueling DQN, etc.)
- Variant-specific parameters (categorical atoms, noisy layer scale, etc.)

The options object is passed to the agent factory, which uses it to compose the appropriate agent implementation with the correct neural networks, optimizers, and algorithmic components.

```mermaid
graph TB
    UserCode["User Code"]
    DQNOptions["DQNAgentOptions<br/>(Configuration)"]
    Factory["DiscreteQAgentFactory.ComposeQAgent()"]
    
    subgraph "Agent Composition"
        NetProvider["IDQNNetProvider<br/>(Network creation)"]
        PolicyNet["policyNet<br/>(TorchSharp Module)"]
        TargetNet["targetNet<br/>(TorchSharp Module)"]
        Optimizer["Adam Optimizer"]
        Memory["IMemory<T><br/>(ReplayMemory or PrioritizedReplayMemory)"]
    end
    
    QOptimize["QOptimize<T><br/>(Training loop)"]
    ComposableAgent["ComposableQDiscreteAgent<T><br/>(Final agent)"]
    
    UserCode -->|"Creates"| DQNOptions
    UserCode -->|"Calls"| Factory
    DQNOptions -->|"Passed to"| Factory
    
    Factory -->|"Uses options.Width, options.Depth"| NetProvider
    Factory -->|"Uses options.DuelingDQN, options.CategoricalDQN"| NetProvider
    Factory -->|"Creates based on options"| PolicyNet
    Factory -->|"Creates based on options"| TargetNet
    Factory -->|"Uses options.LR, options.AdamBeta1/2"| Optimizer
    Factory -->|"Uses options.PrioritizedExperienceReplay"| Memory
    
    PolicyNet -->|"Passed to"| QOptimize
    TargetNet -->|"Passed to"| QOptimize
    Optimizer -->|"Passed to"| QOptimize
    DQNOptions -->|"Stored in"| QOptimize
    
    QOptimize -->|"Assigned to"| ComposableAgent
    Memory -->|"Assigned to"| ComposableAgent
    DQNOptions -->|"Stored in"| ComposableAgent
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:28-57]()

## Configuration Parameters

### Core Hyperparameters

These parameters control the fundamental learning dynamics of the DQN agent:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `BatchSize` | `int` | 64 | Number of experiences sampled from replay memory per training step |
| `MemorySize` | `int` | 10000 | Maximum capacity of experience replay buffer |
| `GAMMA` | `float` | 0.99 | Discount factor for future rewards (γ in Bellman equation) |
| `LR` | `float` | 0.001 | Learning rate for Adam optimizer |

The `BatchSize` determines how many transitions are sampled during each call to `QOptimize.Optimize()`. Training only occurs when the replay buffer contains at least `BatchSize` experiences. The `GAMMA` parameter controls the importance of future rewards in Q-value calculations and is used throughout the expected state-action value computation.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:25-39](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:83-96]()

### Exploration Parameters

These parameters control the epsilon-greedy exploration strategy:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `EPS_START` | `float` | 1.0 | Initial epsilon value (100% random actions) |
| `EPS_END` | `float` | 0.005 | Final epsilon value (0.5% random actions) |
| `EPS_DECAY` | `float` | 80.0 | Rate of exponential epsilon decay |

The epsilon value decays exponentially according to:
```
ε = EPS_END + (EPS_START - EPS_END) * exp(-episodeCount / EPS_DECAY)
```

This decay schedule is implemented in the action selection functions, such as `VanillaActionSelection()` and `VanillaActionSelectionBatched()`.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:42-62](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:158-159](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:242-243]()

### Target Network Update Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `TAU` | `float` | 0.5 | Soft update coefficient for target network synchronization |
| `SoftUpdateInterval` | `int` | 1 | Number of optimization steps between target network updates |

The target network is updated using a soft update mechanism every `SoftUpdateInterval` steps:
```
θ_target = (1 - TAU) * θ_target + TAU * θ_policy
```

This is implemented in `QOptimize.SoftUpdateTargetNetwork()` using vectorized operations for efficiency.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:65-69](), [src/RLMatrix.Common/DQNAgentOptions.cs:122-125](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:125-166]()

### Neural Network Architecture

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `Depth` | `int` | 2 | Number of hidden layers in Q-network |
| `Width` | `int` | 1024 | Number of neurons per hidden layer |

These parameters are passed to the `IDQNNetProvider` during agent composition. The default network provider creates fully connected networks with the specified depth and width.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:79-88](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-104]()

### Adam Optimizer Configuration

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `AdamBeta1` | `float` | 0.99 | Exponential decay rate for first moment estimates |
| `AdamBeta2` | `float` | 0.99 | Exponential decay rate for second moment estimates |
| `AdamEpsilon` | `float` | 1e-8 | Small constant for numerical stability |
| `L2RegularizationWeight` | `float` | 0.001 | Weight decay coefficient (L2 penalty) |
| `UseAdamAmsgrad` | `bool` | true | Whether to use AMSGrad variant of Adam |

The optimizer is initialized in `DiscreteQAgentFactory.ComposeQAgent()` using these parameters. Note that `AdamBeta1` and `AdamBeta2` are kept equal by default following research recommendations.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:10-17](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:24-30](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:61-67]()

### Algorithm Variant Flags

These boolean flags enable specific DQN variants:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `DoubleDQN` | `bool` | false | Use Double DQN to reduce overestimation bias |
| `DuelingDQN` | `bool` | false | Use dueling architecture (separate value and advantage streams) |
| `NoisyLayers` | `bool` | false | Replace epsilon-greedy with learned noisy exploration |
| `CategoricalDQN` | `bool` | false | Use distributional RL (C51 algorithm) |
| `PrioritizedExperienceReplay` | `bool` | false | Sample transitions based on TD error magnitude |

The factory uses pattern matching on these flags to compose the appropriate agent components. For example, when `PrioritizedExperienceReplay` is true, a `PrioritizedReplayMemory<T>` is created instead of a standard `ReplayMemory<T>`.

```mermaid
graph LR
    Options["DQNAgentOptions"]
    Factory["DiscreteQAgentFactory"]
    
    subgraph "Conditional Component Selection"
        MemoryChoice{"options.PrioritizedExperienceReplay?"}
        StandardMemory["ReplayMemory<T>"]
        PrioritizedMemory["PrioritizedReplayMemory<T>"]
        
        QValuesChoice{"options.CategoricalDQN?"}
        BaseQValues["BaseComputeQValues"]
        CategoricalQValues["CategoricalComputeQValues"]
        
        NextStateChoice{"options.CategoricalDQN?"}
        BaseNextState["BaseComputeNextStateValues"]
        C51NextState["C51ComputeNextStateValues"]
        
        LossChoice{"options.CategoricalDQN?"}
        BaseLoss["BaseComputeLoss"]
        CategoricalLoss["CategoricalComputeLoss"]
    end
    
    Agent["ComposableQDiscreteAgent<T>"]
    
    Options -->|"Inspected by"| Factory
    
    Factory --> MemoryChoice
    MemoryChoice -->|"true"| PrioritizedMemory
    MemoryChoice -->|"false"| StandardMemory
    
    Factory --> QValuesChoice
    QValuesChoice -->|"true"| CategoricalQValues
    QValuesChoice -->|"false"| BaseQValues
    
    Factory --> NextStateChoice
    NextStateChoice -->|"true"| C51NextState
    NextStateChoice -->|"false"| BaseNextState
    
    Factory --> LossChoice
    LossChoice -->|"true"| CategoricalLoss
    LossChoice -->|"false"| BaseLoss
    
    PrioritizedMemory --> Agent
    StandardMemory --> Agent
    CategoricalQValues --> Agent
    BaseQValues --> Agent
```

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:135-162](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54]()

### Categorical DQN (C51) Parameters

When `CategoricalDQN` is enabled, these parameters configure the distributional aspect:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `NumAtoms` | `int` | 51 | Number of atoms in the value distribution |
| `VMin` | `float` | 1.0 | Minimum value of the support |
| `VMax` | `float` | 400.0 | Maximum value of the support |

The support is a linearly spaced tensor created as:
```csharp
torch.linspace(vMin, vMax, steps: numAtoms, device: device)
```

This support tensor is cached in the agent and reused for action selection and expected value computation.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:91-112](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:68-72](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:556-560]()

### Noisy Networks Parameters

When `NoisyLayers` is enabled:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `NoisyLayersScale` | `float` | 0.00015 | Scale factor for noise initialization in noisy linear layers |
| `GaussianNoiseStd` | `float` | 0.2 | Standard deviation of Gaussian noise (legacy parameter) |

The `NoisyLayersScale` is passed to the network provider when creating the policy and target networks. The factory also caches references to all `NoisyLinear` modules for noise resetting during training.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:97-100](), [src/RLMatrix.Common/DQNAgentOptions.cs:178-181](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65]()

### Prioritized Experience Replay Parameters

When `PrioritizedExperienceReplay` is enabled:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `PriorityEpsilon` | `float` | 0.01 | Small constant added to priorities to ensure non-zero sampling probability |

The priorities in PER are updated after each optimization step based on TD error magnitudes, with `PriorityEpsilon` added to prevent zero probabilities.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:114-119](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:104-122]()

### Advanced Features

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `NStepReturn` | `int` | 0 | Number of steps for n-step returns (0 = single-step TD) |
| `BatchedInputProcessing` | `bool` | false | Process multiple states in a single forward pass during action selection |
| `BoltzmannExploration` | `bool` | false | Use Boltzmann (softmax) exploration instead of epsilon-greedy |

The `BatchedInputProcessing` flag changes the action selection function to process all states in a batch simultaneously, which is more efficient when dealing with many parallel environments. The `BoltzmannExploration` flag uses softmax over Q-values for action selection rather than epsilon-greedy randomization.

The factory selects the appropriate action selection function using pattern matching on these flags and the variant flags.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:128-175](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-151]()

## Configuration in Practice

### Creating a DQNAgentOptions Instance

The `DQNAgentOptions` class provides a constructor with named parameters and default values:

```csharp
var options = new DQNAgentOptions(
    batchSize: 64,
    memorySize: 10000,
    gamma: 0.99f,
    lr: 0.001f,
    doubleDQN: true,
    duelingDQN: true
);
```

All parameters are optional and fall back to documented defaults if not specified.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:184-247]()

### Using Options with Agent Factory

The options object is passed to the factory method to create an agent:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Options as "DQNAgentOptions"
    participant Factory as "DiscreteQAgentFactory"
    participant NetProvider as "IDQNNetProvider"
    participant QOptimize as "QOptimize<T>"
    participant Agent as "ComposableQDiscreteAgent<T>"
    
    User->>Options: "Create with parameters"
    User->>Factory: "ComposeQAgent(options, actionSizes, stateSizes)"
    
    Factory->>Factory: "Determine device (CPU/CUDA)"
    Factory->>NetProvider: "CreateCriticNet(envSizeDTO, options)"
    NetProvider-->>Factory: "policyNet, targetNet"
    
    Factory->>Factory: "Create Adam optimizer<br/>(options.LR, options.AdamBeta1/2)"
    Factory->>Factory: "Create LRScheduler<br/>(CyclicLR)"
    
    Factory->>Factory: "Select components based on flags:<br/>- QValuesCalculator<br/>- StateActionValueExtractor<br/>- NextStateValuesCalculator<br/>- ExpectedStateActionValuesCalculator<br/>- LossCalculator"
    
    Factory->>QOptimize: "new QOptimize(nets, optimizer, components, options)"
    Factory->>Factory: "GetMemoryFromOptions(options)"
    
    Factory->>Agent: "new ComposableQDiscreteAgent<T>"
    Agent-->>User: "Configured agent"
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98]()

### Options Usage During Training

The `QOptimize` class stores the options and uses them throughout the training loop:

```mermaid
graph TB
    Optimize["QOptimize.Optimize(ReplayBuffer)"]
    CheckSize{"ReplayBuffer.Length >= options.BatchSize?"}
    Sample["Sample options.BatchSize transitions"]
    Forward["Forward pass through networks"]
    CalcLoss["Calculate loss"]
    Backward["Backward pass and optimizer.step()"]
    CheckUpdate{"updateCounter >= options.SoftUpdateInterval?"}
    SoftUpdate["SoftUpdateTargetNetwork()<br/>(using options.TAU)"]
    
    Optimize --> CheckSize
    CheckSize -->|"Yes"| Sample
    CheckSize -->|"No"| Return["Return without training"]
    Sample --> Forward
    Forward --> CalcLoss
    CalcLoss --> Backward
    Backward --> CheckUpdate
    CheckUpdate -->|"Yes"| SoftUpdate
    CheckUpdate -->|"No"| Continue["Continue"]
    SoftUpdate --> Continue
    
    Note1["Uses options.GAMMA<br/>in expected value calculation"]
    Note2["Uses options.DoubleDQN flag<br/>in next state value calculation"]
    
    Forward -.->|"References"| Note1
    Forward -.->|"References"| Note2
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:125-166]()

## Parameter Interactions and Recommendations

### Variant Combinations

Certain parameter combinations enable the Rainbow DQN algorithm. To configure a full Rainbow agent:

```csharp
var rainbowOptions = new DQNAgentOptions(
    doubleDQN: true,              // Double Q-learning
    duelingDQN: true,             // Dueling architecture
    noisyLayers: true,            // Noisy networks (disables epsilon-greedy)
    categoricalDQN: true,         // Distributional RL
    prioritizedExperienceReplay: true,  // PER
    nStepReturn: 3                // Multi-step returns
);
```

### Mutually Exclusive Options

- `NoisyLayers` and epsilon-greedy exploration are mutually exclusive. When `NoisyLayers` is true, the epsilon parameters (`EPS_START`, `EPS_END`, `EPS_DECAY`) are ignored.
- `BoltzmannExploration` replaces epsilon-greedy but is still separate from noisy layers.

### Architecture Constraints

When `DuelingDQN` is true, the network provider must create a dueling architecture with separate value and advantage streams. The default `DQNNetProvider` handles this automatically based on the flag.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-104](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:176-199]()

### Performance Considerations

| Configuration | Performance Impact |
|---------------|-------------------|
| `BatchedInputProcessing: true` | Significantly faster action selection with many parallel environments |
| `PrioritizedExperienceReplay: true` | Slower sampling (O(log n) vs O(1)) but better sample efficiency |
| `CategoricalDQN: true` | Higher memory usage (NumAtoms × action space) and computation cost |
| Large `BatchSize` | More stable gradients but higher memory usage and slower iteration |
| Small `SoftUpdateInterval` | More stable learning but slower convergence |

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-269](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118]()

## Comparison with PPO Configuration

Unlike `PPOAgentOptions`, which focuses on policy gradient parameters (GAE, clip epsilon, entropy coefficient), `DQNAgentOptions` emphasizes value-based learning parameters (epsilon decay, target networks, replay memory). DQN also provides more architectural variants through boolean flags, whereas PPO primarily varies through hyperparameter tuning.

Both options classes share common parameters:
- Learning rate (`LR`)
- Network architecture (`Depth`, `Width`)
- Adam optimizer settings (`AdamBeta1`, `AdamBeta2`, `AdamEpsilon`, `L2RegularizationWeight`, `UseAdamAmsgrad`)
- Batch size and memory size

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:10-145](), [src/RLMatrix.Common/DQNAgentOptions.cs:10-247]()

---

# Page: DQN Variants

# DQN Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)
- [src/RLMatrix/Utils/NoisyLinear.cs](src/RLMatrix/Utils/NoisyLinear.cs)

</details>



This page documents the DQN algorithm variants implemented in RLMatrix. These extensions enhance the base DQN algorithm with improved exploration strategies, better value estimation, and more efficient experience replay mechanisms. For the core DQN algorithm details, see [DQN Algorithm Details](#6.1). For comprehensive configuration options, see [DQN Configuration](#6.2).

## Overview

RLMatrix implements several major DQN variants that can be enabled individually or combined together. Each variant addresses specific limitations of vanilla DQN:

| Variant | Purpose | Configuration Flag | Key Benefit |
|---------|---------|-------------------|-------------|
| Double DQN | Reduce overestimation bias | `DoubleDQN` | More accurate Q-value estimation |
| Dueling DQN | Separate state value from action advantages | `DuelingDQN` | Better value function learning |
| Noisy Networks | Learned exploration | `NoisyLayers` | Parameter space exploration |
| Categorical DQN (C51) | Model value distribution | `CategoricalDQN` | Distributional RL |
| Prioritized Experience Replay | Prioritize important transitions | `PrioritizedExperienceReplay` | Sample efficiency |
| Rainbow DQN | Combination of all variants | Multiple flags enabled | State-of-the-art performance |

The variants are implemented using a compositional architecture in [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99](), where strategy pattern interfaces enable swapping implementations based on configuration flags.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:1-249](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565]()

## Variant Composition Architecture

The following diagram shows how DQN variants are composed through strategy interfaces. The `DiscreteQAgentFactory` uses pattern matching on `DQNAgentOptions` to select appropriate implementations:

```mermaid
graph TB
    subgraph "Factory Composition"
        Factory["DiscreteQAgentFactory&lt;T&gt;::ComposeQAgent"]
        Options["DQNAgentOptions"]
        Factory --> Options
    end
    
    subgraph "Strategy Interfaces"
        IComputeQValues["IComputeQValues"]
        IExtractStateActionValues["IExtractStateActionValues"]
        IComputeNextStateValues["IComputeNextStateValues"]
        IComputeExpectedStateActionValues["IComputeExpectedStateActionValues&lt;T&gt;"]
        IComputeLoss["IComputeLoss"]
    end
    
    subgraph "Base Implementations"
        BaseComputeQValues["BaseComputeQValues"]
        BaseExtractStateActionValues["BaseExtractStateActionValues"]
        BaseComputeNextStateValues["BaseComputeNextStateValues"]
        BaseComputeExpectedStateActionValues["BaseComputeExpectedStateActionValues&lt;T&gt;"]
        BaseComputeLoss["BaseComputeLoss"]
    end
    
    subgraph "C51 Implementations"
        CategoricalComputeQValues["CategoricalComputeQValues"]
        CategoricalExtractStateActionValues["CategoricalExtractStateActionValues"]
        C51ComputeNextStateValues["C51ComputeNextStateValues"]
        CategoricalComputeExpectedStateActionValues["CategoricalComputeExpectedStateActionValues&lt;T&gt;"]
        CategoricalComputeLoss["CategoricalComputeLoss"]
    end
    
    subgraph "Optimization"
        QOptimize["QOptimize&lt;T&gt;"]
    end
    
    Factory -->|"options.CategoricalDQN == false"| BaseComputeQValues
    Factory -->|"options.CategoricalDQN == true"| CategoricalComputeQValues
    
    BaseComputeQValues --> IComputeQValues
    CategoricalComputeQValues --> IComputeQValues
    
    BaseExtractStateActionValues --> IExtractStateActionValues
    CategoricalExtractStateActionValues --> IExtractStateActionValues
    
    BaseComputeNextStateValues --> IComputeNextStateValues
    C51ComputeNextStateValues --> IComputeNextStateValues
    
    BaseComputeExpectedStateActionValues --> IComputeExpectedStateActionValues
    CategoricalComputeExpectedStateActionValues --> IComputeExpectedStateActionValues
    
    BaseComputeLoss --> IComputeLoss
    CategoricalComputeLoss --> IComputeLoss
    
    IComputeQValues --> QOptimize
    IExtractStateActionValues --> QOptimize
    IComputeNextStateValues --> QOptimize
    IComputeExpectedStateActionValues --> QOptimize
    IComputeLoss --> QOptimize
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54]()

## Double DQN

Double DQN addresses the overestimation bias in vanilla DQN by decoupling action selection from action evaluation. In standard DQN, the same network is used to both select and evaluate actions, leading to positive bias in Q-value estimates.

### Implementation

Double DQN modifies the target calculation:
- **Vanilla DQN**: `target = r + γ * max_a' Q_target(s', a')`
- **Double DQN**: `target = r + γ * Q_target(s', argmax_a' Q_policy(s', a'))`

The policy network selects the best action, while the target network evaluates it. This is implemented in the `IComputeNextStateValues` and `IComputeExpectedStateActionValues` interfaces, which check the `DoubleDQN` flag at runtime.

### Configuration

Enable Double DQN in `DQNAgentOptions`:

```csharp
var options = new DQNAgentOptions(
    doubleDQN: true,
    // other parameters...
);
```

The flag is defined at [src/RLMatrix.Common/DQNAgentOptions.cs:138]() and used during target value computation.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:135-138]()

## Dueling DQN

Dueling DQN uses a specialized network architecture that separates the estimation of state value `V(s)` from action advantages `A(s,a)`. The Q-value is then computed as `Q(s,a) = V(s) + A(s,a) - mean(A(s,:))`.

### Architecture

The dueling architecture splits into two streams after shared feature extraction:
1. **Value Stream**: Outputs a single scalar representing state value
2. **Advantage Stream**: Outputs one value per action representing advantage

This separation allows the network to learn which states are valuable without needing to learn the effect of each action independently.

### Network Provider

The dueling architecture is implemented in the custom network provider. When `DuelingDQN` is enabled, the `IDQNNetProvider` creates networks with the dueling structure. The flag is passed to the network provider at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:103]():

```csharp
return new DQNNetProvider<T>(options.Width, options.Depth, options.DuelingDQN, options.CategoricalDQN);
```

### Configuration

Enable Dueling DQN:

```csharp
var options = new DQNAgentOptions(
    duelingDQN: true,
    // other parameters...
);
```

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:140-144](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-104]()

## Noisy Networks

Noisy Networks replace epsilon-greedy exploration with learned parametric noise in the network's weights. This enables exploration in parameter space rather than action space.

### NoisyLinear Layer

The core implementation is `NoisyLinear`, a custom layer that adds learnable Gaussian noise to both weights and biases during training:

```mermaid
graph LR
    subgraph "NoisyLinear Forward Pass"
        Input["input tensor"]
        WeightBase["_linear.weight"]
        WeightEpsilon["_weight_epsilon"]
        BiasBase["_linear.bias"]
        BiasEpsilon["_bias_epsilon"]
        
        NoisyWeight["noisy_weight = weight + epsilon"]
        NoisyBias["noisy_bias = bias + epsilon"]
        
        Output["nn.functional.linear output"]
        
        Input --> Output
        WeightBase --> NoisyWeight
        WeightEpsilon --> NoisyWeight
        BiasBase --> NoisyBias
        BiasEpsilon --> NoisyBias
        NoisyWeight --> Output
        NoisyBias --> Output
    end
    
    subgraph "Training Mode"
        Train["training == true"]
        Train --> NoisyWeight
    end
    
    subgraph "Eval Mode"
        Eval["training == false"]
        Eval --> WeightBase
    end
```

The implementation at [src/RLMatrix/Utils/NoisyLinear.cs:30-42]() shows that noise is only applied during training (`this.training == true`). During evaluation, the base linear layer is used without noise.

### Noise Resetting

The noise is reset before each forward pass during training to maintain exploration diversity. The factory caches all `NoisyLinear` modules at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65]():

```csharp
List<NoisyLinear> noisyLayers = new();
if (options.NoisyLayers)
{
    noisyLayers.AddRange(from module in policyNet.modules()
                  where module is NoisyLinear
                  select (NoisyLinear)module);
}
```

The agent's `ResetNoisyLayers` action is set to call `ResetNoise()` on each cached layer at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:85]().

### Action Selection with Noisy Networks

When `NoisyLayers` is enabled, action selection doesn't use epsilon-greedy. Instead, the network's inherent noise provides exploration. The action selection functions at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:176-199]() show that:
- Training mode: `policyNet.train()` enables noise, `ResetNoisyLayers()` is called before each forward pass
- Evaluation mode: `policyNet.eval()` disables noise, actions are deterministic

### Configuration

```csharp
var options = new DQNAgentOptions(
    noisyLayers: true,
    noisyLayersScale: 0.00015f,  // Controls noise magnitude
    // other parameters...
);
```

**Sources:** [src/RLMatrix/Utils/NoisyLinear.cs:1-53](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:176-199](), [src/RLMatrix.Common/DQNAgentOptions.cs:146-150](), [src/RLMatrix.Common/DQNAgentOptions.cs:177-181]()

## Categorical DQN (C51)

Categorical DQN (C51) models the distribution of returns rather than just their expected value. Instead of outputting a single Q-value per action, it outputs a probability distribution over possible returns.

### Distributional Bellman Operator

C51 represents the value distribution using a fixed number of atoms (`NumAtoms`, default 51) spanning a support range `[VMin, VMax]`:

```mermaid
graph TB
    subgraph "Vanilla DQN"
        VanillaState["state s"]
        VanillaQ["Q-value: scalar"]
        VanillaState --> VanillaQ
    end
    
    subgraph "Categorical DQN"
        C51State["state s"]
        C51Probs["probability distribution"]
        Support["support: linspace VMin to VMax NumAtoms"]
        ExpectedQ["expected Q = sum probs * support"]
        
        C51State --> C51Probs
        C51Probs --> ExpectedQ
        Support --> ExpectedQ
    end
    
    subgraph "Network Output Shape"
        VanillaShape["batch × actions"]
        C51Shape["batch × actions × NumAtoms"]
    end
    
    VanillaQ --> VanillaShape
    C51Probs --> C51Shape
```

The support tensor is created at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:556-560]():

```csharp
private static Tensor GetSupport(int numAtoms, float vMin, float vMax, Device device)
{
    float deltaZ = (vMax - vMin) / (numAtoms - 1);
    return torch.linspace(vMin, vMax, steps: numAtoms, device: device);
}
```

### C51-Specific Strategy Implementations

When `CategoricalDQN` is enabled, the factory selects categorical implementations at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54]():

1. **CategoricalComputeQValues**: Reshapes network output to `[batch, heads, actions, atoms]`
2. **CategoricalExtractStateActionValues**: Extracts atom probabilities for selected actions
3. **C51ComputeNextStateValues**: Computes expected Q-values from distributions
4. **CategoricalComputeExpectedStateActionValues**: Projects distributions using the distributional Bellman operator
5. **CategoricalComputeLoss**: Uses KL divergence or cross-entropy loss

### Action Selection

For C51, actions are selected by computing expected Q-values from the distributions. At [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:312]():

```csharp
Tensor expectedQValues = (qValuesAllHeads * agent.support).sum(dim: -1);
```

This computes `E[Z(s,a)] = Σ_i p_i * z_i` where `p_i` are the learned probabilities and `z_i` are the support atoms.

### Configuration

```csharp
var options = new DQNAgentOptions(
    categoricalDQN: true,
    numAtoms: 51,           // Number of distribution atoms
    vMin: 1f,               // Minimum value of support
    vMax: 400f,             // Maximum value of support
    // other parameters...
);
```

The support range `[VMin, VMax]` should be set based on expected return magnitudes for your environment.

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:68-72](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:302-323](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:556-560](), [src/RLMatrix.Common/DQNAgentOptions.cs:90-112](), [src/RLMatrix.Common/DQNAgentOptions.cs:153-156]()

## Prioritized Experience Replay (PER)

Prioritized Experience Replay samples important transitions more frequently by assigning priorities based on TD error magnitude. Transitions with higher TD error contain more learning signal.

### Priority Updates

The optimization loop checks if the replay buffer is a `PrioritizedReplayMemory` and updates priorities after each optimization step at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:104-108]():

```csharp
if (ReplayBuffer is PrioritizedReplayMemory<T> prioritizedReplayBuffer)
{
    var sampledIncides = prioritizedReplayBuffer.GetSampledIndices();
    UpdatePrioritizedReplayMemory(prioritizedReplayBuffer, stateActionValues, 
                                  expectedStateActionValues.detach(), sampledIncides);
}
```

The priority update method at [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:113-123]() computes TD errors and updates priorities:

```csharp
protected virtual void UpdatePrioritizedReplayMemory(PrioritizedReplayMemory<T> prioritizedReplayBuffer, 
                                                     Tensor stateActionValues, 
                                                     Tensor detachedExpectedStateActionValues, 
                                                     Span<int> sampledIndices)
{
    Tensor tdErrors = (stateActionValues - detachedExpectedStateActionValues).abs();
    float[] errors = Utilities<T>.ExtractTensorData(tdErrors);
    
    for (int i = 0; i < sampledIndices.Length; i++)
    {
        prioritizedReplayBuffer.UpdatePriority(sampledIndices[i], errors[i] + 0.001f);
    }
}
```

A small epsilon (0.001) is added to ensure all transitions maintain non-zero probability of being sampled.

### Memory Selection

The factory selects memory type based on the `PrioritizedExperienceReplay` flag at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118]():

```csharp
private static IMemory<T> GetMemoryFromOptions(DQNAgentOptions options)
{
    IMemory<T> memory;
    switch(options.PrioritizedExperienceReplay)
    {
        case true:
            memory = new PrioritizedReplayMemory<T>(options.MemorySize);
            break;
        case false:
            memory = new ReplayMemory<T>(options.MemorySize);
            break;
    }
    return memory;
}
```

### Configuration

```csharp
var options = new DQNAgentOptions(
    prioritizedExperienceReplay: true,
    priorityEpsilon: 0.01f,     // Small constant added to priorities
    // other parameters...
);
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:104-123](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118](), [src/RLMatrix.Common/DQNAgentOptions.cs:114-119](), [src/RLMatrix.Common/DQNAgentOptions.cs:158-162]()

## Rainbow DQN

Rainbow DQN combines all the above variants into a single agent. The compositional architecture enables any combination of variants to be used together.

### Variant Interactions

The following diagram shows how Rainbow combines multiple DQN variants:

```mermaid
graph TB
    subgraph "Rainbow Configuration"
        RainbowOpts["DQNAgentOptions with all flags enabled"]
    end
    
    subgraph "Network Architecture"
        NoisyDuelingNet["DuelingDQN + NoisyLayers"]
        C51Output["Categorical output: NumAtoms per action"]
    end
    
    subgraph "Learning Algorithm"
        DoubleTargetCalc["Double DQN target calculation"]
        DistributionalBellman["C51 distributional Bellman"]
    end
    
    subgraph "Experience Replay"
        PER["PrioritizedReplayMemory"]
        TDErrorUpdate["TD error priority updates"]
    end
    
    subgraph "Exploration"
        NoisyExploration["Noisy Networks parameter space exploration"]
    end
    
    RainbowOpts --> NoisyDuelingNet
    RainbowOpts --> DoubleTargetCalc
    RainbowOpts --> DistributionalBellman
    RainbowOpts --> PER
    
    NoisyDuelingNet --> C51Output
    C51Output --> DistributionalBellman
    DoubleTargetCalc --> DistributionalBellman
    DistributionalBellman --> TDErrorUpdate
    TDErrorUpdate --> PER
    NoisyDuelingNet --> NoisyExploration
```

### Rainbow Configuration

Enable all variants:

```csharp
var rainbowOptions = new DQNAgentOptions(
    // Core hyperparameters
    batchSize: 64,
    memorySize: 100000,
    gamma: 0.99f,
    lr: 0.001f,
    
    // Variant flags
    doubleDQN: true,
    duelingDQN: true,
    noisyLayers: true,
    categoricalDQN: true,
    prioritizedExperienceReplay: true,
    
    // C51 parameters
    numAtoms: 51,
    vMin: 1f,
    vMax: 400f,
    
    // Noisy layer parameters
    noisyLayersScale: 0.00015f,
    
    // Network architecture
    depth: 3,
    width: 512
);
```

The factory automatically composes the correct implementations based on these flags at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99]().

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99](), [src/RLMatrix.Common/DQNAgentOptions.cs:184-247]()

## Variant Selection Decision Tree

The following diagram shows how the factory selects implementations based on configuration flags:

```mermaid
graph TD
    Start["DiscreteQAgentFactory.ComposeQAgent"]
    
    CheckCategorical{"options.CategoricalDQN?"}
    
    BaseQValues["BaseComputeQValues"]
    CatQValues["CategoricalComputeQValues"]
    
    BaseExtract["BaseExtractStateActionValues"]
    CatExtract["CategoricalExtractStateActionValues"]
    
    BaseNextState["BaseComputeNextStateValues"]
    C51NextState["C51ComputeNextStateValues"]
    
    BaseExpected["BaseComputeExpectedStateActionValues"]
    CatExpected["CategoricalComputeExpectedStateActionValues"]
    
    BaseLoss["BaseComputeLoss"]
    CatLoss["CategoricalComputeLoss"]
    
    CheckPER{"options.PrioritizedExperienceReplay?"}
    
    ReplayMem["ReplayMemory<T>"]
    PriorityMem["PrioritizedReplayMemory<T>"]
    
    CheckNoisy{"options.NoisyLayers?"}
    
    CacheNoisy["Cache NoisyLinear modules"]
    NoCache["No caching needed"]
    
    CheckDouble["DoubleDQN flag checked at runtime in NextStateValues"]
    
    ComposeAgent["Compose ComposableQDiscreteAgent<T>"]
    
    Start --> CheckCategorical
    
    CheckCategorical -->|false| BaseQValues
    CheckCategorical -->|true| CatQValues
    
    CheckCategorical -->|false| BaseExtract
    CheckCategorical -->|true| CatExtract
    
    CheckCategorical -->|false| BaseNextState
    CheckCategorical -->|true| C51NextState
    
    CheckCategorical -->|false| BaseExpected
    CheckCategorical -->|true| CatExpected
    
    CheckCategorical -->|false| BaseLoss
    CheckCategorical -->|true| CatLoss
    
    Start --> CheckPER
    CheckPER -->|false| ReplayMem
    CheckPER -->|true| PriorityMem
    
    Start --> CheckNoisy
    CheckNoisy -->|true| CacheNoisy
    CheckNoisy -->|false| NoCache
    
    BaseNextState --> CheckDouble
    C51NextState --> CheckDouble
    
    BaseQValues --> ComposeAgent
    CatQValues --> ComposeAgent
    BaseExtract --> ComposeAgent
    CatExtract --> ComposeAgent
    BaseNextState --> ComposeAgent
    C51NextState --> ComposeAgent
    BaseExpected --> ComposeAgent
    CatExpected --> ComposeAgent
    BaseLoss --> ComposeAgent
    CatLoss --> ComposeAgent
    ReplayMem --> ComposeAgent
    PriorityMem --> ComposeAgent
    CacheNoisy --> ComposeAgent
    NoCache --> ComposeAgent
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99]()

## Additional Exploration Strategies

### Boltzmann Exploration

In addition to epsilon-greedy and noisy networks, RLMatrix supports Boltzmann (softmax) exploration where actions are sampled from a softmax distribution over Q-values:

```csharp
var options = new DQNAgentOptions(
    boltzmannExploration: true,
    batchedInputProcessing: true,  // Required for Boltzmann
    // other parameters...
);
```

Boltzmann action selection is implemented at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:360-522]() with temperature-scaled Q-values.

### Batched Input Processing

When `BatchedInputProcessing` is enabled, the agent processes multiple environment states in a single forward pass for efficiency. This is particularly useful with Boltzmann exploration or when training with many parallel environments. The batched action selection functions are at [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-356]().

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-151](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:240-522](), [src/RLMatrix.Common/DQNAgentOptions.cs:164-175]()

## Usage Example

Creating a Rainbow DQN agent:

```csharp
var rainbowOptions = new DQNAgentOptions(
    doubleDQN: true,
    duelingDQN: true,
    noisyLayers: true,
    categoricalDQN: true,
    prioritizedExperienceReplay: true,
    numAtoms: 51,
    vMin: 0f,
    vMax: 200f
);

var agent = new LocalDiscreteRolloutAgent<float[]>(
    env,
    options: rainbowOptions
);
```

For single-variant usage, enable only the desired flag. All variants are compatible with local and distributed training modes.

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:184-247]()

---

# Page: GAIL (Generative Adversarial Imitation Learning)

# GAIL (Generative Adversarial Imitation Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose & Scope

This document covers the GAIL (Generative Adversarial Imitation Learning) implementation in RLMatrix, which provides a mechanism for learning policies from expert demonstrations through adversarial training. GAIL augments standard reinforcement learning by using a discriminator network to distinguish between agent-generated and expert trajectories, providing shaped rewards that guide the agent to imitate expert behavior.

**Important**: The current GAIL implementation is incomplete and non-functional. See [Current Implementation Status](#current-implementation-status) below.

For information about the core RL algorithms that GAIL integrates with, see [PPO](#5) and [DQN](#6). For general agent concepts, see [Agents and Policies](#2.1).

---

## Overview of GAIL

GAIL (Generative Adversarial Imitation Learning) is an imitation learning algorithm that learns policies from expert demonstrations without requiring explicit reward signals. Instead of hand-crafting reward functions, GAIL uses a discriminator network trained adversarially to distinguish expert behavior from agent behavior.

### Key Concepts

**Discriminator Network**: A neural network that takes state-action pairs as input and outputs a probability indicating whether the pair came from an expert or the learning agent.

**Reward Augmentation**: The discriminator's output is used to augment (or replace) environment rewards, encouraging the agent to produce trajectories that fool the discriminator into classifying them as expert-like.

**Expert Demonstrations**: A replay buffer containing state-action-reward transitions from expert behavior, used to train the discriminator.

The GAIL approach enables learning from demonstrations in environments where specifying reward functions is difficult or where imitating expert behavior is the primary objective.

Sources: [src/RLMatrix/GAIL/GAIL.cs:1-197]()

---

## Current Implementation Status

⚠️ **WARNING**: The GAIL implementation in RLMatrix is currently incomplete and non-functional. The codebase contains a TODO comment at [src/RLMatrix/GAIL/GAIL.cs:18]() stating:

```
//TODO: All GAIL needs to be re-implemented. No longer works
```

### What Is Implemented

- `GAIL<T>` class structure with discriminator network initialization
- `GAILDiscriminator1D` and `GAILDiscriminator2D` network architectures for 1D and 2D state spaces
- `AugmentRewards` method for modifying reward tensors based on discriminator output
- Integration hooks in `QOptimize` and `PPOOptimize` classes
- `GAILOptions` configuration class
- `IGAIL<T>` interface for agent integration

### What Is Not Implemented

- `OptimiseDiscriminator` method throws `NotImplementedException` at [src/RLMatrix/GAIL/GAIL.cs:130]()
- The discriminator training loop is not functional
- Expert demonstration sampling and discriminator loss computation are commented out

### Migration Requirements

The commented code at [src/RLMatrix/GAIL/GAIL.cs:131-193]() shows the previous implementation that needs to be updated to work with the current `TransitionInMemory` and replay buffer architecture. The main issue is adapting the transition format from the legacy `TransitionReplayMemory<T>` to the current memory system.

Sources: [src/RLMatrix/GAIL/GAIL.cs:18](), [src/RLMatrix/GAIL/GAIL.cs:128-193]()

---

## Architecture

The GAIL system is designed to integrate with existing RL agents by augmenting their reward signals. The architecture consists of three main components: the discriminator network, the expert demonstration buffer, and the integration layer with RL optimizers.

```mermaid
graph TB
    subgraph "GAIL Components"
        GAIL["GAIL&lt;T&gt;<br/>Main GAIL class"]
        GAILOpts["GAILOptions<br/>Configuration"]
        IGAIL["IGAIL&lt;T&gt;<br/>Interface"]
        ExpertBuffer["IMemory&lt;T&gt;<br/>expertDemonstrations"]
    end
    
    subgraph "Discriminator Networks"
        GAILNet["GAILNET<br/>Abstract base"]
        Disc1D["GAILDiscriminator1D<br/>1D state space"]
        Disc2D["GAILDiscriminator2D<br/>2D state space"]
    end
    
    subgraph "Agent Integration"
        QOpt["QOptimize&lt;T&gt;<br/>DQN optimizer"]
        PPOOpt["PPOOptimize&lt;T&gt;<br/>PPO optimizer"]
    end
    
    subgraph "Agent Factories"
        DQNFactory["DiscreteQAgentFactory<br/>ComposeQAgent()"]
        PPOFactory["PPOAgentFactory<br/>ComposeDiscretePPOAgent()<br/>ComposeContinuousPPOAgent()"]
    end
    
    GAIL --> GAILOpts
    GAIL --> ExpertBuffer
    GAIL --> GAILNet
    GAILNet --> Disc1D
    GAILNet --> Disc2D
    GAIL -.implements.-> IGAIL
    
    DQNFactory -->|"gail parameter"| QOpt
    PPOFactory -->|"gail parameter"| PPOOpt
    
    QOpt -->|"myGAIL field"| IGAIL
    PPOOpt -->|"myGAIL field"| IGAIL
    
    QOpt -->|"OptimiseDiscriminator()"<br/>"AugmentRewardBatch()"| GAIL
    PPOOpt -->|"OptimiseDiscriminator()"<br/>"AugmentRewardBatch()"| GAIL
```

**Diagram: GAIL System Architecture and Integration Points**

The `GAIL<T>` class serves as the central implementation, holding references to expert demonstrations and the discriminator network. Agent factories can optionally pass a GAIL instance to optimizers, which then use it during training to augment rewards and train the discriminator.

Sources: [src/RLMatrix/GAIL/GAIL.cs:19-48](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:12-57](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-36]()

---

## Integration with RL Agents

GAIL integrates with both PPO and DQN agents through their optimizer classes. The integration is optional and passed via factory methods.

### Integration Points

```mermaid
graph LR
    subgraph "Agent Creation"
        UserCode["User Code<br/>Training Setup"]
        ExpertData["Expert Demonstrations<br/>IMemory&lt;T&gt;"]
        GAILInst["GAIL&lt;T&gt; Instance<br/>with GAILOptions"]
    end
    
    subgraph "Factory Layer"
        DQNFact["DiscreteQAgentFactory.ComposeQAgent()<br/>gail parameter"]
        PPODiscFact["PPOAgentFactory.ComposeDiscretePPOAgent()<br/>gail parameter"]
        PPOContFact["PPOAgentFactory.ComposeContinuousPPOAgent()<br/>gail parameter"]
    end
    
    subgraph "Optimizer Layer"
        QOptimize["QOptimize&lt;T&gt;<br/>myGAIL field"]
        PPOOptimize["PPOOptimize&lt;T&gt;<br/>myGAIL field"]
    end
    
    subgraph "Training Loop"
        OptMethod["Optimize() method"]
        DiscTrain["OptimiseDiscriminator()"]
        RewardAug["AugmentRewardBatch()"]
    end
    
    UserCode --> ExpertData
    UserCode --> GAILInst
    ExpertData --> GAILInst
    
    GAILInst --> DQNFact
    GAILInst --> PPODiscFact
    GAILInst --> PPOContFact
    
    DQNFact --> QOptimize
    PPODiscFact --> PPOOptimize
    PPOContFact --> PPOOptimize
    
    QOptimize --> OptMethod
    PPOOptimize --> OptMethod
    
    OptMethod --> DiscTrain
    OptMethod --> RewardAug
```

**Diagram: GAIL Integration Flow Through Agent Creation and Training**

Sources: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-56](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-36](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-92]()

### DQN Integration

In `QOptimize<T>`, GAIL is stored as an optional field and invoked during the optimization step:

| Integration Point | Location | Description |
|-------------------|----------|-------------|
| Constructor Parameter | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:41]() | `IGAIL<T> GAIL = null` parameter |
| Field Storage | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:18]() | `IGAIL<T>? myGAIL` field |
| Discriminator Training | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:78-81]() | Called before batch sampling if GAIL exists |
| Reward Augmentation | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:88-92]() | Called after sampling to modify reward batch |

The integration in `QOptimize.Optimize()` method:

```csharp
// Line 78-81: Discriminator training (if GAIL exists and buffer has data)
if (myGAIL != null && ReplayBuffer.Length > 0)
{
    myGAIL.OptimiseDiscriminator(ReplayBuffer);
}

// Line 88-92: Reward augmentation
if (myGAIL != null)
{
    myGAIL.OptimiseDiscriminator(ReplayBuffer);
    rewardBatch = myGAIL.AugmentRewardBatch(stateBatch, actionBatch, rewardBatch);
}
```

Sources: [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:28-57](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112]()

### PPO Integration

PPO agents integrate GAIL through the `PPOOptimize<T>` class. The factory methods accept an optional `IGAIL<T>` parameter:

**Discrete PPO**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9]()
```csharp
public static IDiscretePPOAgent<T> ComposeDiscretePPOAgent(
    PPOAgentOptions options, 
    int[] ActionSizes, 
    OneOf<int, (int, int)> StateSizes, 
    IPPONetProvider<T> netProvider = null, 
    IGAIL<T> gail = null)
```

**Continuous PPO**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67]()
```csharp
public static IContinuousPPOAgent<T> ComposeContinuousPPOAgent(
    PPOAgentOptions options, 
    int[] DiscreteDimensions, 
    OneOf<int, (int, int)> StateSizes, 
    (float min, float max)[] ContinuousActionBounds, 
    IPPONetProvider<T> netProvider = null, 
    IGAIL<T> gail = null)
```

The GAIL instance is passed to `PPOOptimize` constructor at [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:36]() for discrete PPO and [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:92]() for continuous PPO.

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126]()

---

## Discriminator Networks

The GAIL implementation provides two discriminator network architectures for different state space dimensionalities.

### Network Types

| Network Class | State Space | Input Format | Location |
|--------------|-------------|--------------|----------|
| `GAILDiscriminator1D` | 1D vectors | `float[]` | [src/RLMatrix/GAIL/GAIL.cs:61]() |
| `GAILDiscriminator2D` | 2D images/grids | `float[,]` | [src/RLMatrix/GAIL/GAIL.cs:68]() |

### Network Initialization

The discriminator network is initialized in the `Initialise` method at [src/RLMatrix/GAIL/GAIL.cs:50-83]():

```mermaid
graph TB
    Init["Initialise()<br/>method call"]
    TypeCheck["typeof(T) check<br/>float[] vs float[,]"]
    
    subgraph "For float[] states"
        Extract1D["Extract 1D obs size<br/>int"]
        Create1D["new GAILDiscriminator1D()<br/>obsSize, actionSize,<br/>continousActions,<br/>NNWidth, NNDepth"]
    end
    
    subgraph "For float[,] states"
        Extract2D["Extract 2D obs size<br/>(int, int)"]
        Create2D["new GAILDiscriminator2D()<br/>width, height,<br/>actionSize,<br/>continousActions,<br/>NNWidth, NNDepth"]
    end
    
    InitOpt["Initialize Adam Optimizer<br/>LR from GAILOptions"]
    ToDevice["Move network to device<br/>.to(myDevice)"]
    
    Init --> TypeCheck
    TypeCheck -->|"float[]"| Extract1D
    TypeCheck -->|"float[,]"| Extract2D
    Extract1D --> Create1D
    Extract2D --> Create2D
    Create1D --> ToDevice
    Create2D --> ToDevice
    ToDevice --> InitOpt
```

**Diagram: Discriminator Network Initialization Flow**

### Network Architecture Parameters

The discriminator networks are configured with:

- **State dimensions**: Either 1D size (`int`) or 2D size (`(int, int)`)
- **Action dimensions**: Array of discrete action sizes (`int[]`)
- **Continuous action bounds**: Array of `(float, float)` tuples defining min/max for continuous actions
- **Network width**: Number of neurons per layer from `GAILOptions.NNWidth`
- **Network depth**: Number of hidden layers from `GAILOptions.NNDepth`

The networks output a single scalar value representing the probability that the input state-action pair came from expert demonstrations (1.0) versus the agent (0.0).

Sources: [src/RLMatrix/GAIL/GAIL.cs:50-83]()

### Optimizer Configuration

The discriminator uses Adam optimizer with the following configuration at [src/RLMatrix/GAIL/GAIL.cs:74-81]():

```csharp
this.myOptimizer = optim.Adam(
    myNet.parameters(),
    myOptions.LR,
    beta1: 0.99f, 
    beta2: 0.99f,  
    eps: 1e-8f,
    weight_decay: 0.001f,   
    amsgrad: true
);
```

Sources: [src/RLMatrix/GAIL/GAIL.cs:74-81]()

---

## Reward Augmentation

The reward augmentation mechanism is implemented in the `AugmentRewards` method at [src/RLMatrix/GAIL/GAIL.cs:85-125](). This method modifies environment rewards based on the discriminator's assessment of how "expert-like" the agent's behavior is.

### Augmentation Process

```mermaid
flowchart TD
    Input["Input:<br/>states (Tensor)<br/>actions (Tensor)<br/>rewards (Tensor)"]
    
    Combine["Concatenate states and actions<br/>torch.cat([states, actions], dim=1)"]
    
    Forward["Forward pass through discriminator<br/>myNet.forward(combinedInput)"]
    
    Squeeze["Squeeze output to 1D<br/>expertnessScore.squeeze()"]
    
    Calculate["Calculate reward modification<br/>expertnessScore * rewardFactor"]
    
    Augment["Add modification to rewards<br/>rewards + rewardModification"]
    
    Return["Return augmented rewards"]
    
    Input --> Combine
    Combine --> Forward
    Forward --> Squeeze
    Squeeze --> Calculate
    Calculate --> Augment
    Augment --> Return
```

**Diagram: Reward Augmentation Pipeline**

### Key Implementation Details

**Expertness Score**: The discriminator outputs a value between 0 and 1, where higher values indicate the state-action pair is more expert-like. This is implemented at [src/RLMatrix/GAIL/GAIL.cs:86-97]():

```csharp
// Combine states and actions for a forward pass through the network
Tensor combinedInput = torch.cat(new Tensor[] { states, actions }, dim: 1);

// Perform a forward pass to get the expertness score
Tensor expertnessScore = myNet.forward(combinedInput);

// Ensure expertnessScore is a single-dimensional tensor matching the rewards batch size
expertnessScore = expertnessScore.squeeze();
```

**Reward Modification**: The expertness score is scaled by a `rewardFactor` from `GAILOptions` at [src/RLMatrix/GAIL/GAIL.cs:106]():

```csharp
Tensor rewardModification = expertnessScore * myOptions.rewardFactor;
```

**Final Augmentation**: Modified rewards are added to original environment rewards at [src/RLMatrix/GAIL/GAIL.cs:120]():

```csharp
Tensor augmentedRewards = rewards + rewardModification;
```

### Alternative Augmentation Strategies

The code contains commented alternative reward augmentation logic at [src/RLMatrix/GAIL/GAIL.cs:102-118]() that could be used for single-episode batches:

```csharp
// This only works with single-episode long batches but does not bias 
// agent towards longer episodes since the reward is always divided by 
// n steps in the batch-episode
Tensor rewardModification = torch.where(expertnessScore > 0.5f,
                                        (expertnessScore - 0.5f) * myOptions.rewardFactor / numSteps,
                                        (0.5f - expertnessScore) * -myOptions.rewardFactor / numSteps);
```

This approach normalizes reward modifications by episode length to avoid bias toward longer episodes, but requires batches to contain only single complete episodes.

Sources: [src/RLMatrix/GAIL/GAIL.cs:85-125]()

---

## Configuration (GAILOptions)

GAIL is configured through the `GAILOptions` class. While the class definition is not directly visible in the provided files, its usage can be inferred from the GAIL implementation.

### Inferred Configuration Parameters

| Parameter | Type | Usage | Location |
|-----------|------|-------|----------|
| `LR` | `float` | Learning rate for discriminator optimizer | [src/RLMatrix/GAIL/GAIL.cs:76]() |
| `rewardFactor` | `float` | Scaling factor for reward augmentation | [src/RLMatrix/GAIL/GAIL.cs:106]() |
| `NNWidth` | `int` | Number of neurons per hidden layer | [src/RLMatrix/GAIL/GAIL.cs:61]() |
| `NNDepth` | `int` | Number of hidden layers in discriminator | [src/RLMatrix/GAIL.cs:61]() |
| `BatchSize` | `int` | Batch size for discriminator training | [src/RLMatrix/GAIL/GAIL.cs:139]() (commented) |

### Constructor Pattern

The GAIL class is instantiated with expert demonstrations and optional configuration at [src/RLMatrix/GAIL/GAIL.cs:35-48]():

```csharp
public GAIL(IMemory<T> expertDemonstrations, GAILOptions gailOptions = null)
{
    if (gailOptions == null)
    {
        gailOptions = new GAILOptions();
    }
    if (expertDemonstrations == null)
    {
        throw new ArgumentNullException("Expert Demonstrations cannot be null");
    }   
    this.expertDemonstrations = expertDemonstrations;
    this.myOptions = gailOptions;
}
```

The expert demonstrations buffer is mandatory and validated, while GAILOptions defaults to a new instance if not provided.

Sources: [src/RLMatrix/GAIL/GAIL.cs:35-48](), [src/RLMatrix/GAIL/GAIL.cs:61](), [src/RLMatrix/GAIL/GAIL.cs:76](), [src/RLMatrix/GAIL/GAIL.cs:106]()

---

## Usage Pattern (Theoretical)

Given the current non-functional state, this section describes the intended usage pattern once GAIL is fully implemented.

### Theoretical Setup Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant ExpertMem as Expert Memory Buffer<br/>IMemory&lt;T&gt;
    participant GAILInst as GAIL&lt;T&gt; Instance
    participant Factory as Agent Factory
    participant Agent as RL Agent
    participant Optimizer as Optimizer<br/>(QOptimize/PPOOptimize)
    
    User->>ExpertMem: Load expert demonstrations<br/>Add() transitions
    User->>GAILInst: new GAIL(expertMem, options)
    GAILInst->>GAILInst: Store expert buffer
    
    User->>Factory: ComposeAgent(..., gail=GAILInst)
    Factory->>GAILInst: Initialise(obSize, actionSize, ...)
    GAILInst->>GAILInst: Create discriminator network
    Factory->>Optimizer: Create with myGAIL=GAILInst
    Factory->>Agent: Create with Optimizer
    Factory-->>User: Return agent
    
    loop Training Loop
        User->>Agent: Step environment
        Agent->>Optimizer: Optimize()
        Optimizer->>GAILInst: OptimiseDiscriminator(replayBuffer)
        GAILInst->>GAILInst: Train discriminator<br/>(Not Implemented)
        Optimizer->>GAILInst: AugmentRewardBatch(states, actions, rewards)
        GAILInst-->>Optimizer: Modified rewards
        Optimizer->>Optimizer: Compute loss with augmented rewards
    end
```

**Diagram: Theoretical GAIL Usage Flow (Once Implemented)**

### Theoretical Code Example

```csharp
// Step 1: Load expert demonstrations
var expertBuffer = new ReplayMemory<float[]>(10000);
// ... load expert transitions into expertBuffer ...

// Step 2: Configure GAIL
var gailOptions = new GAILOptions
{
    LR = 0.0001f,
    rewardFactor = 0.1f,
    NNWidth = 256,
    NNDepth = 3,
    BatchSize = 64
};

// Step 3: Create GAIL instance
var gail = new GAIL<float[]>(expertBuffer, gailOptions);

// Step 4: Create agent with GAIL
var agent = DiscreteQAgentFactory<float[]>.ComposeQAgent(
    options: dqnOptions,
    ActionSizes: actionSizes,
    StateSizes: stateSize,
    netProvider: null,
    lrScheduler: null,
    gail: gail  // Pass GAIL instance
);

// Step 5: Training loop with GAIL augmentation
for (int episode = 0; episode < numEpisodes; episode++)
{
    // Environment interactions and agent training
    // GAIL automatically augments rewards during optimization
}
```

### Implementation Requirements

For GAIL to become functional, the following must be implemented:

1. **Discriminator Training Loop**: Complete the `OptimiseDiscriminator` method at [src/RLMatrix/GAIL/GAIL.cs:128-193]()
2. **Transition Format Update**: Adapt the commented code to work with current `TransitionInMemory` structure
3. **Label Generation**: Create proper labels for agent vs expert trajectories
4. **Loss Computation**: Implement Binary Cross-Entropy loss between discriminator predictions and labels
5. **Batch Sampling**: Sample matching batches from both agent replay buffer and expert demonstrations
6. **Gradient Updates**: Execute backward pass and optimizer step for discriminator

Sources: [src/RLMatrix/GAIL/GAIL.cs:1-197](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-56](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126]()

---

## Related Algorithms and Extensions

While GAIL itself is not functional, the architecture provides foundation for related imitation learning approaches:

### Integration Points with Other Features

| Feature | Integration | Status |
|---------|-------------|--------|
| **PPO** | Via `PPOOptimize<T>` | Integration hooks present |
| **DQN** | Via `QOptimize<T>` | Integration hooks present |
| **Prioritized Replay** | Could prioritize discriminator loss | Not implemented |
| **Multi-Environment** | Each environment's transitions evaluated | Compatible once implemented |
| **RNN Support** | State-action sequences could be used | Compatible architecture |

### Potential Extensions

The discriminator-based reward shaping approach in GAIL could be extended to:

- **Behavioral Cloning**: Pre-train policies directly on expert demonstrations before GAIL
- **Inverse Reinforcement Learning**: Use discriminator features for reward function extraction
- **Curiosity-Driven Exploration**: Combine discriminator-based rewards with intrinsic motivation
- **Multi-Task GAIL**: Train discriminators for multiple expert behaviors simultaneously

Sources: [src/RLMatrix/GAIL/GAIL.cs:1-197]()

---

## Summary

GAIL in RLMatrix provides an architectural foundation for imitation learning through adversarial training. The implementation includes:

✅ **Implemented Components**:
- GAIL class structure with generic type support
- Discriminator network architectures (1D and 2D)
- Reward augmentation mechanism
- Integration hooks in PPO and DQN optimizers
- Configuration through GAILOptions

❌ **Not Functional**:
- Discriminator training loop (throws NotImplementedException)
- Expert vs agent transition discrimination
- Discriminator loss computation and optimization

The system is designed to be activated by passing a GAIL instance to agent factories, which then automatically augment rewards during training. Once the discriminator training is implemented and the transition format is updated, GAIL will provide a powerful alternative to manual reward engineering for imitation learning tasks.

For working RL algorithms, see [PPO](#5) and [DQN](#6). For environment development, see [Environment Development](#3).

Sources: [src/RLMatrix/GAIL/GAIL.cs:1-197](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:1-169](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126]()

---

# Page: Dashboard and Monitoring

# Dashboard and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor](src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor)
- [src/RLMatrix.Dashboard/Files/ExportService.cs](src/RLMatrix.Dashboard/Files/ExportService.cs)
- [src/RLMatrix.Dashboard/Pages/Index.razor](src/RLMatrix.Dashboard/Pages/Index.razor)
- [src/RLMatrix.Dashboard/Pages/_Host.cshtml](src/RLMatrix.Dashboard/Pages/_Host.cshtml)
- [src/RLMatrix.Dashboard/Program.cs](src/RLMatrix.Dashboard/Program.cs)
- [src/RLMatrix/DashboardClient/ExperimentData.cs](src/RLMatrix/DashboardClient/ExperimentData.cs)
- [src/RLMatrix/DashboardClient/IDashboardClient.cs](src/RLMatrix/DashboardClient/IDashboardClient.cs)
- [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs](src/RLMatrix/DashboardClient/SignalRDashboardClient.cs)

</details>



This document describes the real-time monitoring and visualization system in RLMatrix. The dashboard provides web-based visualization of training metrics, experiment management, data export capabilities, and remote control of training processes. For information about the training algorithms themselves, see [PPO (Proximal Policy Optimization)](#5) and [DQN (Deep Q-Network)](#6). For details on setting up and using the dashboard, see [Setting Up the Dashboard](#8.1) and [Dashboard Features](#8.2).

## System Overview

The RLMatrix dashboard consists of a client-server architecture using SignalR for real-time bidirectional communication. Training processes instantiate `SignalRDashboardClient` to stream metrics to a Blazor Server application that renders interactive charts using Plotly.js. The system supports multiple concurrent experiments, data batching, automatic reconnection, and CSV export.

```mermaid
graph TB
    subgraph Training["Training Process"]
        Agent["RL Agent<br/>(PPO/DQN)"]
        DashClient["SignalRDashboardClient"]
        RxSubjects["BehaviorSubject&lt;T&gt;<br/>Per-metric streams"]
        Queue["ConcurrentQueue<br/>ExperimentData"]
        Timer["Timer<br/>1 second interval"]
    end
    
    subgraph Network["Network Layer"]
        HubConn["HubConnection<br/>SignalR Client"]
        Hub["ExperimentDataHub<br/>/experimentdatahub"]
    end
    
    subgraph Server["Dashboard Server"]
        Program["Program.cs<br/>ASP.NET Core"]
        Subject["Subject&lt;ExperimentData&gt;<br/>Data distribution"]
        DashService["IDashboardService<br/>Experiment management"]
        IndexRazor["Index.razor<br/>Experiment selector"]
        SingleExp["SingleExperimentComponent<br/>Chart rendering"]
        ExportSvc["IExportService<br/>CSV generation"]
    end
    
    subgraph Browser["Browser"]
        Plotly["Plotly.js<br/>Chart library"]
        JSInterop["JavaScript Interop<br/>initChart, updateChart"]
    end
    
    Agent -->|"UpdateEpisodeData()<br/>UpdateActorLoss()<br/>etc."| DashClient
    DashClient --> RxSubjects
    RxSubjects -->|"CombineLatest"| Queue
    Queue --> Timer
    Timer -->|"SendQueuedData()"| HubConn
    HubConn -->|"AddDataBatch()"| Hub
    
    Hub --> Subject
    Subject --> DashService
    DashService --> IndexRazor
    IndexRazor --> SingleExp
    SingleExp --> JSInterop
    JSInterop --> Plotly
    
    DashService --> ExportSvc
    
    Hub -.->|"SaveModel()<br/>LoadModel()<br/>SaveBuffer()"| DashClient
    
    style DashClient fill:#f9f9f9
    style Hub fill:#f9f9f9
    style SingleExp fill:#f9f9f9
    style Plotly fill:#f9f9f9
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:1-268](), [src/RLMatrix.Dashboard/Program.cs:1-89](), [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:1-310]()

## Client-Side Architecture

### SignalRDashboardClient Implementation

The `SignalRDashboardClient` class implements `IDashboardClient` and manages metric collection, data aggregation, and transmission to the dashboard server. It is instantiated in training code with a hub URL parameter.

```mermaid
graph TB
    subgraph Initialization["Client Initialization"]
        Constructor["SignalRDashboardClient()<br/>hubUrl parameter"]
        HubBuilder["HubConnectionBuilder<br/>WithUrl, WithAutomaticReconnect"]
        ExpId["_experimentId<br/>Guid.NewGuid()"]
        Callbacks["SetupCallbacks()<br/>SaveModel, LoadModel, SaveBuffer"]
    end
    
    subgraph Observables["Rx.NET Subjects"]
        EpisodeSubj["_episodeDataSubject<br/>BehaviorSubject"]
        ActorLossSubj["_actorLossSubject<br/>BehaviorSubject"]
        ActorLRSubj["_actorLearningRateSubject<br/>BehaviorSubject"]
        CriticLossSubj["_criticLossSubject<br/>BehaviorSubject"]
        CriticLRSubj["_criticLearningRateSubject<br/>BehaviorSubject"]
        KLSubj["_klDivergenceSubject<br/>BehaviorSubject"]
        EntropySubj["_entropySubject<br/>BehaviorSubject"]
        EpsilonSubj["_epsilonSubject<br/>BehaviorSubject"]
        LossSubj["_lossSubject<br/>BehaviorSubject"]
        LRSubj["_learningRateSubject<br/>BehaviorSubject"]
    end
    
    subgraph Aggregation["Data Aggregation"]
        CombineLatest["Observable.CombineLatest<br/>All optimization metrics"]
        WithLatestFrom["WithLatestFrom<br/>Episode + Optimization"]
        DataQueue["_dataQueue<br/>ConcurrentQueue&lt;ExperimentData&gt;"]
    end
    
    subgraph Transmission["Data Transmission"]
        SendTimer["_sendTimer<br/>1 second interval"]
        SendQueued["SendQueuedData()<br/>Batch up to 100 items"]
        HubSend["_hubConnection.SendAsync<br/>'AddDataBatch'"]
    end
    
    Constructor --> HubBuilder
    Constructor --> ExpId
    Constructor --> Callbacks
    Constructor --> EpisodeSubj
    Constructor --> ActorLossSubj
    Constructor --> ActorLRSubj
    Constructor --> CriticLossSubj
    Constructor --> CriticLRSubj
    Constructor --> KLSubj
    Constructor --> EntropySubj
    Constructor --> EpsilonSubj
    Constructor --> LossSubj
    Constructor --> LRSubj
    
    EpisodeSubj --> WithLatestFrom
    ActorLossSubj --> CombineLatest
    ActorLRSubj --> CombineLatest
    CriticLossSubj --> CombineLatest
    CriticLRSubj --> CombineLatest
    KLSubj --> CombineLatest
    EntropySubj --> CombineLatest
    EpsilonSubj --> CombineLatest
    LossSubj --> CombineLatest
    LRSubj --> CombineLatest
    
    CombineLatest --> WithLatestFrom
    WithLatestFrom --> DataQueue
    DataQueue --> SendTimer
    SendTimer --> SendQueued
    SendQueued --> HubSend
    
    style Constructor fill:#f9f9f9
    style CombineLatest fill:#f9f9f9
    style SendQueued fill:#f9f9f9
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:17-121]()

### Metric Update Methods

The client provides update methods that training agents call to publish metrics. These methods push values into `BehaviorSubject<T>` instances:

| Method | Parameter Type | Metric Description |
|--------|----------------|-------------------|
| `UpdateEpisodeData()` | `(double?, double?, int?)` | Reward, cumulative reward, episode length |
| `UpdateActorLoss()` | `double?` | Actor network loss (PPO) |
| `UpdateActorLearningRate()` | `double?` | Actor optimizer learning rate |
| `UpdateCriticLoss()` | `double?` | Critic network loss (PPO) |
| `UpdateCriticLearningRate()` | `double?` | Critic optimizer learning rate |
| `UpdateKLDivergence()` | `double?` | KL divergence between old/new policies |
| `UpdateEntropy()` | `double?` | Policy entropy (exploration measure) |
| `UpdateEpsilon()` | `double?` | Exploration epsilon (DQN) |
| `UpdateLoss()` | `double?` | General loss (DQN) |
| `UpdateLearningRate()` | `double?` | General learning rate (DQN) |

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:223-234](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:40-49]()

### Data Aggregation with Rx.NET

The client uses Rx.NET reactive operators to combine metrics from multiple streams. The `Observable.CombineLatest()` operator aggregates optimization metrics, and `WithLatestFrom()` combines them with episode data. Each episode data update triggers the creation of an `ExperimentData` record containing all current metric values.

```mermaid
sequenceDiagram
    participant Agent as "PPO/DQN Agent"
    participant Client as "SignalRDashboardClient"
    participant EpSubj as "_episodeDataSubject"
    participant OptSubjs as "Optimization Subjects<br/>(Actor/Critic/etc.)"
    participant Combine as "CombineLatest"
    participant WithLatest as "WithLatestFrom"
    participant Queue as "_dataQueue"
    
    Agent->>Client: UpdateActorLoss(0.05)
    Client->>OptSubjs: OnNext(0.05)
    Note over OptSubjs,Combine: Latest values cached
    
    Agent->>Client: UpdateCriticLoss(0.12)
    Client->>OptSubjs: OnNext(0.12)
    
    Agent->>Client: UpdateEntropy(1.5)
    Client->>OptSubjs: OnNext(1.5)
    
    Agent->>Client: UpdateEpisodeData(150.0, 1500.0, 200)
    Client->>EpSubj: OnNext((150.0, 1500.0, 200))
    EpSubj->>WithLatest: Trigger
    WithLatest->>Combine: Get latest optimization values
    Combine-->>WithLatest: {ActorLoss: 0.05, CriticLoss: 0.12, ...}
    WithLatest->>Queue: Enqueue(ExperimentData)
    Note over Queue: {ExperimentId, Timestamp,<br/>Reward: 150.0, ActorLoss: 0.05,<br/>CriticLoss: 0.12, Entropy: 1.5, ...}
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:73-110]()

### Batching and Transmission

The `SendQueuedData()` method runs on a timer every second. It dequeues up to 100 `ExperimentData` items from `_dataQueue` and sends them as a batch via `_hubConnection.SendAsync("AddDataBatch", batch)`. This batching reduces network overhead while maintaining near-real-time updates.

The client implements automatic reconnection using `WithAutomaticReconnect()` with exponential backoff intervals (0ms, 5ms, 10ms, 30ms). On connection failure during send, data is re-enqueued and `AttemptReconnect()` retries up to 10 times.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:152-215]()

## Server-Side Components

### Dashboard Server Configuration

The dashboard server is an ASP.NET Core Blazor Server application configured in `Program.cs`. Key configuration includes:

| Configuration | Setting | Purpose |
|--------------|---------|---------|
| URLs | `https://localhost:7126`, `http://localhost:5069` | HTTPS and HTTP endpoints |
| SignalR Timeout | `ClientTimeoutInterval: 5 minutes` | Client inactivity timeout |
| Keep-Alive | `KeepAliveInterval: 3.5 minutes` | Ping frequency |
| Message Size | `MaximumReceiveMessageSize: 1 GB` | Large batch support |
| JSON Handling | `AllowNamedFloatingPointLiterals` | Handle NaN/Infinity in metrics |

The server registers:
- `IDashboardService` (singleton): Manages experiments and data streams
- `IExportService` (scoped): Generates CSV exports
- `Subject<ExperimentData>` (singleton): Data distribution hub

**Sources:** [src/RLMatrix.Dashboard/Program.cs:14-48]()

### SignalR Hub Endpoint

The `ExperimentDataHub` is mapped at `/experimentdatahub`. The hub receives batches from clients via the `AddDataBatch()` method and distributes them through the injected `Subject<ExperimentData>`.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:64]()

### Dashboard Service

The `IDashboardService` interface manages experiment lifecycle and data retrieval:

```mermaid
graph LR
    subgraph Service["IDashboardService"]
        GetAll["GetAllExperiments()<br/>List&lt;(Guid, DateTime)&gt;"]
        GetStart["GetExperimentStartTime(Guid)<br/>DateTime"]
        GetData["GetExperimentDataAsync(Guid)<br/>Task&lt;List&lt;ExperimentData&gt;&gt;"]
        GetStream["GetExperimentDataStream(Guid)<br/>IObservable&lt;IList&lt;ExperimentData&gt;&gt;"]
    end
    
    subgraph Storage["Data Storage"]
        ExperimentDict["Dictionary&lt;Guid, List&lt;ExperimentData&gt;&gt;"]
        StartTimes["Dictionary&lt;Guid, DateTime&gt;"]
    end
    
    subgraph Distribution["Rx.NET Distribution"]
        MainSubj["Subject&lt;ExperimentData&gt;<br/>Injected from DI"]
        Filtered["Where(d => d.ExperimentId == id)"]
        Buffered["Buffer(TimeSpan.FromMilliseconds(100))"]
    end
    
    MainSubj --> Filtered
    Filtered --> Buffered
    Buffered --> GetStream
    
    GetAll --> ExperimentDict
    GetStart --> StartTimes
    GetData --> ExperimentDict
    
    MainSubj -.->|"Also persists"| ExperimentDict
    
    style GetStream fill:#f9f9f9
    style MainSubj fill:#f9f9f9
```

The service uses Rx.NET to filter and buffer data by experiment ID. The `GetExperimentDataStream()` method returns an `IObservable<IList<ExperimentData>>` that emits 100ms batches of new data for a specific experiment.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:1-310]()

## User Interface

### Experiment Selection

The `Index.razor` page displays a dropdown populated with all experiments via `DashboardService.GetAllExperiments()`. Experiments are labeled with their start time. Selecting an experiment instantiates a `SingleExperimentComponent` with the experiment's GUID.

```mermaid
graph TB
    IndexPage["Index.razor<br/>Main dashboard page"]
    DropDown["&lt;select&gt; element<br/>OnExperimentSelected()"]
    ExpList["_experiments<br/>List&lt;(Guid, DateTime)&gt;"]
    SingleComp["SingleExperimentComponent<br/>@ref='_currentExperimentComponent'"]
    Subscribe["SubscribeToExperiment()<br/>GetExperimentDataStream()"]
    RxSubscription["IDisposable subscription<br/>_subscriptions[experimentId]"]
    UpdateCharts["UpdateCharts(batch)<br/>Invoked on data"]
    
    IndexPage --> DropDown
    IndexPage --> ExpList
    IndexPage --> SingleComp
    DropDown -->|"Guid parsed"| Subscribe
    Subscribe --> RxSubscription
    RxSubscription -->|"batch emitted"| UpdateCharts
    UpdateCharts --> SingleComp
    
    style IndexPage fill:#f9f9f9
    style SingleComp fill:#f9f9f9
```

When an experiment is selected, `Index.razor` subscribes to the experiment's data stream via `DashboardService.GetExperimentDataStream()`. The subscription observes on the UI synchronization context and invokes `_currentExperimentComponent.UpdateCharts(batch)` for each batch.

**Sources:** [src/RLMatrix.Dashboard/Pages/Index.razor:117-189]()

### Chart Rendering with SingleExperimentComponent

The `SingleExperimentComponent` manages chart initialization and updates for a single experiment. It renders 12 potential charts in a 3-column grid:

**Chart Types:**
- `Reward`, `CumulativeReward`, `EpisodeLength`
- `KLDivergence`, `Entropy`
- `Epsilon`, `Loss`, `LearningRate`
- `ActorLoss`, `CriticLoss`, `ActorLearningRate`, `CriticLearningRate`

Charts are conditionally rendered based on whether data contains non-null values for each metric. The component maintains `_activeCharts` (a `HashSet<string>`) to track which charts have data.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:99-114]()

### Plotly.js Integration

The component uses JavaScript interop to invoke Plotly.js functions defined in `_Host.cshtml`:

| JavaScript Function | Purpose | Parameters |
|---------------------|---------|------------|
| `initChart()` | Initialize new chart | `elementId`, `title`, `xAxisTitle`, `yAxisTitle`, `initialData`, `layout` |
| `updateChart()` | Append new data points | `elementId`, `newData: {x: [], y: []}` |
| `disposeChart()` | Clean up chart | `elementId` |
| `resizeAll()` | Resize all charts | None |

Charts are created with `Plotly.newPlot()` and updated with `Plotly.react()`. The JavaScript maintains `window.chartData[elementId]` and `window.chartLayouts[elementId]` for state management. When data exceeds 1000 points, automatic thinning reduces the array by skipping points to maintain performance.

**Sources:** [src/RLMatrix.Dashboard/Pages/_Host.cshtml:7-74]()

### Real-time Chart Update Flow

```mermaid
sequenceDiagram
    participant Hub as "ExperimentDataHub"
    participant Subject as "Subject&lt;ExperimentData&gt;"
    participant Service as "IDashboardService"
    participant Index as "Index.razor"
    participant Single as "SingleExperimentComponent"
    participant JS as "JavaScript Interop"
    participant Plotly as "Plotly.js"
    
    Hub->>Subject: OnNext(dataPoint)
    Subject->>Service: Filtered & buffered
    Service->>Index: Observable emits batch
    Index->>Single: UpdateCharts(batch)
    
    loop For each data point in batch
        Single->>Single: Increment _currentEpisode
        Single->>Single: GetValueForChart(data, chartKey)
        Single->>Single: Add to batchedData[chartId]
    end
    
    loop For each chart with new data
        Single->>JS: InvokeVoidAsync("updateChart", chartId, newData)
        JS->>Plotly: Plotly.react(elementId, trace, layout)
        Plotly-->>JS: Chart updated
    end
```

The `UpdateCharts()` method processes batches efficiently by accumulating updates per chart before calling JavaScript. It batches JavaScript interop calls and uses `Task.WhenAll()` to update all charts concurrently.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:193-243]()

## Supported Metrics

### ExperimentData Record

The `ExperimentData` record defines all trackable metrics:

```mermaid
classDiagram
    class ExperimentData {
        +Guid ExperimentId
        +DateTime Timestamp
        +double? Reward
        +double? CumulativeReward
        +int? EpisodeLength
        +double? ActorLoss
        +double? ActorLearningRate
        +double? CriticLoss
        +double? CriticLearningRate
        +double? KLDivergence
        +double? Entropy
        +double? Epsilon
        +double? Loss
        +double? LearningRate
        +ToString() string
    }
```

All metrics are nullable to accommodate different algorithm types. PPO agents populate actor/critic fields, while DQN agents populate epsilon/loss/learningRate fields. The `ToString()` method provides console-friendly output with configurable static fields like `PrintReward`, `PrintEntropy`, etc.

**Sources:** [src/RLMatrix/DashboardClient/ExperimentData.cs:6-55]()

### Metric Categories

| Category | Metrics | Algorithm |
|----------|---------|-----------|
| Episode | `Reward`, `CumulativeReward`, `EpisodeLength` | All |
| Actor-Critic | `ActorLoss`, `ActorLearningRate`, `CriticLoss`, `CriticLearningRate` | PPO |
| Policy | `KLDivergence`, `Entropy` | PPO |
| Q-Learning | `Epsilon`, `Loss`, `LearningRate` | DQN |

## Data Export

### CSV Export Service

The `IExportService` interface provides `ExportExperimentDataAsCsv()` which generates CSV files from experiment data. The service:

1. Sorts data by timestamp
2. Creates CSV header with all metric columns
3. Enumerates data with episode numbers
4. Returns UTF-8 encoded byte array

CSV format includes columns: `Timestamp`, `Episode`, `Reward`, `CumulativeReward`, `EpisodeLength`, `ActorLoss`, `ActorLearningRate`, `CriticLoss`, `CriticLearningRate`, `KLDivergence`, `Entropy`, `Epsilon`, `Loss`, `LearningRate`.

**Sources:** [src/RLMatrix.Dashboard/Files/ExportService.cs:10-29]()

### Export UI Integration

The `SingleExperimentComponent` includes an "Export as CSV" button that:
1. Calls `ExportService.ExportExperimentDataAsCsv(_experimentData)`
2. Generates filename: `experiment_{ExperimentId}_{timestamp}.csv`
3. Invokes JavaScript: `saveAsFile(fileName, "text/csv", base64Content)`
4. JavaScript creates a blob and triggers browser download

The button disables during export to prevent duplicate requests, showing "Exporting..." text.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:265-294](), [src/RLMatrix.Dashboard/Pages/_Host.cshtml:76-84]()

## Remote Control Commands

### Callback Mechanism

The dashboard supports bidirectional communication through callback delegates registered in `SignalRDashboardClient`:

| Callback Property | Signature | Purpose |
|-------------------|-----------|---------|
| `SaveModel` | `Func<string, Task>` | Serialize model to specified path |
| `LoadModel` | `Func<string, Task>` | Deserialize model from path |
| `SaveBuffer` | `Func<string, Task>` | Serialize replay buffer to path |

Training code assigns these callbacks:
```csharp
dashboardClient.SaveModel = async (path) => await agent.SaveModel(path);
dashboardClient.LoadModel = async (path) => await agent.LoadModel(path);
dashboardClient.SaveBuffer = async (path) => await agent.SaveMemory(path);
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:236-244](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:23-39]()

### SignalR Invocation

The hub connection registers handlers using `_hubConnection.On<string>()`:
- `On("SaveModel", path => _ = SaveModel?.Invoke(path))`
- `On("LoadModel", path => _ = LoadModel?.Invoke(path))`
- `On("SaveBuffer", path => _ = SaveBuffer?.Invoke(path))`

The dashboard UI can invoke these by calling hub methods that broadcast to specific clients, enabling remote experiment control during training.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:240-244]()

## Connection Management

### Automatic Reconnection

The `HubConnectionBuilder` configures automatic reconnection with custom retry intervals: 0s, 5ms, 10ms, 30ms. The client tracks connection state with `_isConnected` and `_hasEverConnected` flags.

On connection close, the `Closed` event handler triggers `AttemptReconnect()`, which retries up to 10 times with 1ms delays between attempts. Failed sends during disconnection re-enqueue data to prevent loss.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:55-68](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:112-215]()

### Certificate Validation

For development, the client bypasses SSL certificate validation:
```csharp
options.HttpMessageHandlerFactory = (message) =>
{
    if (message is HttpClientHandler clientHandler)
    {
        clientHandler.ServerCertificateCustomValidationCallback = 
            (sender, certificate, chain, sslPolicyErrors) => true;
    }
    return message;
};
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:58-65](), [src/RLMatrix.Dashboard/Program.cs:20-26]()

### Browser Auto-Launch

The server automatically opens the dashboard in the default browser on startup using platform-specific commands (`Process.Start()` on Windows, `xdg-open` on Linux).

**Sources:** [src/RLMatrix.Dashboard/Program.cs:67-88]()

---

# Page: Setting Up the Dashboard

# Setting Up the Dashboard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Dashboard/Program.cs](src/RLMatrix.Dashboard/Program.cs)
- [src/RLMatrix/DashboardClient/ExperimentData.cs](src/RLMatrix/DashboardClient/ExperimentData.cs)
- [src/RLMatrix/DashboardClient/IDashboardClient.cs](src/RLMatrix/DashboardClient/IDashboardClient.cs)
- [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs](src/RLMatrix/DashboardClient/SignalRDashboardClient.cs)

</details>



## Purpose and Scope

This document describes how to configure the `SignalRDashboardClient` in your training code and run the `RLMatrix.Dashboard` server for real-time monitoring. It covers client initialization, metric streaming, connection management, and server startup. For information about using the dashboard UI features (charts, data export, remote commands), see [Dashboard Features](#8.2).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:1-269](), [src/RLMatrix.Dashboard/Program.cs:1-89]()

---

## Dashboard Architecture

The dashboard system uses a client-server architecture with SignalR for real-time bidirectional communication.

### System Components

```mermaid
graph TB
    subgraph "Training Application"
        Agent["PPO/DQN Agent"]
        DashClient["SignalRDashboardClient"]
        RxSubjects["BehaviorSubject per Metric"]
        Queue["ConcurrentQueue&lt;ExperimentData&gt;"]
        Timer["Timer (1 second interval)"]
    end
    
    subgraph "Network"
        SignalRHub["SignalR Hub<br/>/experimentdatahub<br/>Port 5069/7126"]
    end
    
    subgraph "Dashboard Server"
        BlazorApp["Blazor Server Application<br/>Program.cs"]
        DashService["IDashboardService"]
        Subject["Subject&lt;ExperimentData&gt;"]
        UI["Web UI Components"]
    end
    
    Agent -->|"UpdateEpisodeData()<br/>UpdateActorLoss()<br/>etc."| DashClient
    DashClient --> RxSubjects
    RxSubjects -->|"CombineLatest"| Queue
    Queue --> Timer
    Timer -->|"SendAsync('AddDataBatch')"| SignalRHub
    SignalRHub --> Subject
    Subject --> DashService
    DashService --> UI
    
    SignalRHub -.->|"Remote Commands<br/>SaveModel/LoadModel"| DashClient
```

**Diagram:** Dashboard client-server communication flow showing Rx.NET metric aggregation and SignalR transmission.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:19-121](), [src/RLMatrix.Dashboard/Program.cs:14-71]()

---

## Client Setup

### Creating the Dashboard Client

The `SignalRDashboardClient` is created with a hub URL pointing to the dashboard server:

```csharp
var dashboardClient = new SignalRDashboardClient("http://localhost:5069/experimentdatahub");
await dashboardClient.StartAsync();
```

**Configuration Parameters:**

| Parameter | Default | Description |
|-----------|---------|-------------|
| `hubUrl` | `"http://localhost:5069/experimentdatahub"` | SignalR hub endpoint URL |

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:53-68]()

### Connection Management

The client implements automatic reconnection with exponential backoff:

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    Disconnected --> Connecting: StartAsync()
    Connecting --> Connected: Success
    Connecting --> Disconnected: Failure
    Connected --> Disconnected: Connection Lost
    Disconnected --> Reconnecting: Closed Event
    Reconnecting --> Connected: Success (0,5,10,30ms backoff)
    Reconnecting --> Failed: 10 Attempts Failed
```

**Diagram:** Connection state machine with automatic reconnection logic.

The client uses `WithAutomaticReconnect` with retry intervals: 0s, 5ms, 10ms, 30ms (see [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:67]()).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:112-215]()

### Metric Streaming with Rx.NET

The client uses Rx.NET `BehaviorSubject` instances for each metric type:

| Metric Subject | Purpose | Update Method |
|----------------|---------|---------------|
| `_episodeDataSubject` | Reward, cumulative reward, episode length | `UpdateEpisodeData()` |
| `_actorLossSubject` | Actor network loss | `UpdateActorLoss()` |
| `_actorLearningRateSubject` | Actor learning rate | `UpdateActorLearningRate()` |
| `_criticLossSubject` | Critic network loss | `UpdateCriticLoss()` |
| `_criticLearningRateSubject` | Critic learning rate | `UpdateCriticLearningRate()` |
| `_klDivergenceSubject` | KL divergence | `UpdateKLDivergence()` |
| `_entropySubject` | Policy entropy | `UpdateEntropy()` |
| `_epsilonSubject` | Exploration epsilon (DQN) | `UpdateEpsilon()` |
| `_lossSubject` | Q-network loss (DQN) | `UpdateLoss()` |
| `_learningRateSubject` | Q-network learning rate | `UpdateLearningRate()` |

These subjects are combined using `Observable.CombineLatest` to aggregate all metrics into `ExperimentData` records (see [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:73-110]()).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:20-43](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:223-234]()

### Batching and Transmission

The client batches data to reduce network overhead:

1. `ExperimentData` records are enqueued to `_dataQueue` (concurrent queue)
2. A timer fires every 1 second ([src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:120]())
3. Up to 100 items are dequeued and sent as a batch ([src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:160-167]())
4. Failed batches are re-queued ([src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:174-178]())

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:49-121](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:152-187]()

---

## Connecting to Training Agents

### PPO Agent Integration

PPO agents report actor-critic metrics:

```csharp
// During PPO optimization loop
dashboardClient.UpdateActorLoss(actorLoss);
dashboardClient.UpdateActorLearningRate(actorLR);
dashboardClient.UpdateCriticLoss(criticLoss);
dashboardClient.UpdateCriticLearningRate(criticLR);
dashboardClient.UpdateEntropy(entropy);
dashboardClient.UpdateKLDivergence(klDivergence);

// After episode completion
dashboardClient.UpdateEpisodeData(reward, cumulativeReward, episodeLength);
```

The dashboard client is typically passed as an optional parameter to PPO agents:

```csharp
var agent = new LocalDiscretePPOAgent<MyState>(
    stateSize: 4,
    actionSize: 2,
    options: ppoOptions,
    dashboardClient: dashboardClient  // Optional
);
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:223-234]()

### DQN Agent Integration

DQN agents report Q-network metrics and epsilon:

```csharp
// During Q-network optimization
dashboardClient.UpdateLoss(loss);
dashboardClient.UpdateLearningRate(learningRate);
dashboardClient.UpdateEpsilon(epsilon);

// After episode completion
dashboardClient.UpdateEpisodeData(reward, cumulativeReward, episodeLength);
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:232-234]()

### Remote Training Integration

For remote training, the dashboard client is configured on the server side (`RLMatrix.Server`), not on the remote rollout agents. The server hosts the actual agent that performs optimization and sends metrics to the dashboard.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:1-269]()

---

## Server Setup

### Running the Dashboard Server

The dashboard server is a standalone ASP.NET Core application located in the `RLMatrix.Dashboard` project.

**Startup Procedure:**

1. Navigate to the dashboard project directory
2. Run the application:
   ```bash
   dotnet run --project src/RLMatrix.Dashboard/RLMatrix.Dashboard.csproj
   ```
3. The server automatically opens a browser to `http://localhost:5069/`

**Sources:** [src/RLMatrix.Dashboard/Program.cs:67-88]()

### Server Configuration

The server configures the following components:

| Component | Configuration | Location |
|-----------|---------------|----------|
| **URLs** | `https://localhost:7126` (HTTPS)<br/>`http://localhost:5069` (HTTP) | [Program.cs:19-30]() |
| **SignalR Hub** | `/experimentdatahub` endpoint | [Program.cs:64]() |
| **Timeouts** | Client: 5 min<br/>Handshake: 5 min<br/>KeepAlive: 3.5 min | [Program.cs:37-39]() |
| **Max Message Size** | 1 GB | [Program.cs:40]() |
| **Serialization** | JSON with `AllowNamedFloatingPointLiterals` | [Program.cs:42]() |

**Sources:** [src/RLMatrix.Dashboard/Program.cs:14-43]()

### Service Registration

The dashboard server registers the following services:

```mermaid
graph LR
    subgraph "Registered Services"
        IDashService["IDashboardService<br/>(Singleton)"]
        ExportService["IExportService<br/>(Scoped)"]
        Subject["Subject&lt;ExperimentData&gt;<br/>(Singleton)"]
    end
    
    subgraph "Infrastructure"
        Blazor["Blazor Server"]
        SignalR["SignalR with JSON"]
        Razor["Razor Pages"]
    end
    
    IDashService --> Subject
    ExportService --> IDashService
    Blazor --> IDashService
    SignalR --> Subject
```

**Diagram:** Dashboard server service dependency graph.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:33-47]()

### Security Configuration

The server includes certificate validation bypass for development:

```csharp
// Development environment only
builder.Services.AddHttpClient("UnsafeHttpClient")
    .ConfigurePrimaryHttpMessageHandler(() =>
    {
        return new HttpClientHandler
        {
            ServerCertificateCustomValidationCallback = 
                (sender, cert, chain, sslPolicyErrors) => true
        };
    });
```

This allows SignalR clients to connect without certificate validation warnings during local development.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:17-27]()

---

## Optional Remote Command Callbacks

The dashboard supports bidirectional communication, allowing the UI to trigger actions in the training process.

### Callback Registration

```csharp
dashboardClient.SaveModel = async (path) => 
{
    await agent.SaveAsync(path);
    Console.WriteLine($"Model saved to {path}");
};

dashboardClient.LoadModel = async (path) => 
{
    await agent.LoadAsync(path);
    Console.WriteLine($"Model loaded from {path}");
};

dashboardClient.SaveBuffer = async (path) => 
{
    await agent.SaveReplayBufferAsync(path);
    Console.WriteLine($"Replay buffer saved to {path}");
};
```

**Available Callbacks:**

| Callback | Purpose | Trigger |
|----------|---------|---------|
| `SaveModel` | Save agent neural network weights | Dashboard "Save Model" button |
| `LoadModel` | Load agent neural network weights | Dashboard "Load Model" button |
| `SaveBuffer` | Save experience replay buffer | Dashboard "Save Buffer" button |

The callbacks are registered as `Func<string, Task>` delegates (see [src/RLMatrix/DashboardClient/IDashboardClient.cs:24-39]()).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:236-245](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:24-39]()

### Command Flow

```mermaid
sequenceDiagram
    participant UI as "Dashboard UI"
    participant Hub as "SignalR Hub<br/>/experimentdatahub"
    participant Client as "SignalRDashboardClient"
    participant Callback as "User Callback"
    participant Agent as "Training Agent"
    
    UI->>Hub: Click "Save Model" button
    Hub->>Client: Invoke "SaveModel" with path
    Client->>Callback: Execute SaveModel delegate
    Callback->>Agent: agent.SaveAsync(path)
    Agent-->>Callback: Model saved
    Callback-->>Client: Task completed
```

**Diagram:** Remote command invocation flow from dashboard UI to training agent.

The hub invokes methods on the client using SignalR's `On<T>` registration pattern (see [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:240-245]()).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:240-245]()

---

## ExperimentData Structure

The `ExperimentData` record encapsulates all metrics transmitted to the dashboard:

| Field | Type | Description |
|-------|------|-------------|
| `ExperimentId` | `Guid` | Unique identifier per training run |
| `Timestamp` | `DateTime` | UTC timestamp of data point |
| `Reward` | `double?` | Episode reward |
| `CumulativeReward` | `double?` | Running sum of rewards |
| `EpisodeLength` | `int?` | Steps in episode |
| `ActorLoss` | `double?` | PPO actor loss |
| `ActorLearningRate` | `double?` | PPO actor learning rate |
| `CriticLoss` | `double?` | PPO critic loss |
| `CriticLearningRate` | `double?` | PPO critic learning rate |
| `KLDivergence` | `double?` | KL divergence from old policy |
| `Entropy` | `double?` | Policy entropy |
| `Epsilon` | `double?` | DQN exploration rate |
| `Loss` | `double?` | DQN Q-network loss |
| `LearningRate` | `double?` | DQN learning rate |

All numeric fields are nullable to support partial updates (e.g., DQN doesn't have actor/critic losses).

**Sources:** [src/RLMatrix/DashboardClient/ExperimentData.cs:1-56]()

---

## Complete Setup Example

```csharp
// 1. Create dashboard client
var dashboardClient = new SignalRDashboardClient("http://localhost:5069/experimentdatahub");

// 2. Register callbacks (optional)
dashboardClient.SaveModel = async (path) => await agent.SaveAsync(path);
dashboardClient.LoadModel = async (path) => await agent.LoadAsync(path);
dashboardClient.SaveBuffer = async (path) => await agent.SaveReplayBufferAsync(path);

// 3. Start connection
await dashboardClient.StartAsync();

// 4. Pass to agent (example with PPO)
var agent = new LocalDiscretePPOAgent<MyState>(
    stateSize: 4,
    actionSize: 2,
    options: ppoOptions,
    dashboardClient: dashboardClient
);

// 5. Training loop automatically updates dashboard
await rolloutAgent.TrainAsync(environments, agent, maxEpisodes: 1000);

// 6. Cleanup
await dashboardClient.DisposeAsync();
```

The dashboard client implements `IAsyncDisposable` and should be disposed to release SignalR connections and Rx.NET subscriptions (see [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:247-267]()).

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:53-121](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:247-267]()

---

# Page: Dashboard Features

# Dashboard Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor](src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor)
- [src/RLMatrix.Dashboard/Files/ExportService.cs](src/RLMatrix.Dashboard/Files/ExportService.cs)
- [src/RLMatrix.Dashboard/Pages/Index.razor](src/RLMatrix.Dashboard/Pages/Index.razor)
- [src/RLMatrix.Dashboard/Pages/_Host.cshtml](src/RLMatrix.Dashboard/Pages/_Host.cshtml)
- [src/RLMatrix.Dashboard/Program.cs](src/RLMatrix.Dashboard/Program.cs)
- [src/RLMatrix/DashboardClient/ExperimentData.cs](src/RLMatrix/DashboardClient/ExperimentData.cs)
- [src/RLMatrix/DashboardClient/IDashboardClient.cs](src/RLMatrix/DashboardClient/IDashboardClient.cs)
- [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs](src/RLMatrix/DashboardClient/SignalRDashboardClient.cs)

</details>



This document describes the real-time monitoring and visualization capabilities provided by the RLMatrix Dashboard. It covers the metrics displayed, chart interactions, data export functionality, and remote control commands for managing training experiments. For information about setting up the dashboard connection in your training code, see [Setting Up the Dashboard](#8.1).

## Purpose and Scope

The RLMatrix Dashboard (`RLMatrix.Dashboard`) is a Blazor Server application that provides real-time visualization of training metrics via SignalR. It supports monitoring multiple concurrent experiments, exporting data to CSV, and issuing remote commands to training processes. The dashboard automatically handles connection management, data batching, and chart rendering using Plotly.js.

---

## Available Metrics

The dashboard displays up to 12 different metrics organized in a 3-column grid layout. Each metric is rendered as a separate time-series chart that updates in real-time as training progresses.

### Metric Categories

| Category | Metrics | Applicable Algorithms |
|----------|---------|----------------------|
| **Episode Metrics** | Reward, CumulativeReward, EpisodeLength | All |
| **Actor-Critic Metrics** | ActorLoss, ActorLearningRate, CriticLoss, CriticLearningRate | PPO |
| **Policy Metrics** | KLDivergence, Entropy | PPO |
| **Q-Learning Metrics** | Epsilon, Loss, LearningRate | DQN and variants |

The `ExperimentData` record [src/RLMatrix/DashboardClient/ExperimentData.cs:6-56]() defines all trackable metrics. Each field is nullable, allowing algorithms to report only relevant metrics. For example, DQN agents report `Epsilon`, `Loss`, and `LearningRate`, while PPO agents report `ActorLoss`, `CriticLoss`, `KLDivergence`, and `Entropy`.

**Sources:** [src/RLMatrix/DashboardClient/ExperimentData.cs:6-56]()

---

## Chart Visualization System

### Chart Initialization and Layout

```mermaid
graph TB
    subgraph "Blazor Component"
        SingleExpComp["SingleExperimentComponent.razor"]
        ChartKeys["_chartKeys[]<br/>12 metric names"]
        ActiveCharts["_activeCharts<br/>HashSet&lt;string&gt;"]
        ExpData["_experimentData<br/>List&lt;ExperimentData&gt;"]
    end
    
    subgraph "JavaScript Interop"
        JSRuntime["IJSRuntime"]
        InitChart["initChart(elementId, title, data, layout)"]
        UpdateChart["updateChart(elementId, newData)"]
        DisposeChart["disposeChart(elementId)"]
    end
    
    subgraph "Plotly.js"
        PlotlyNew["Plotly.newPlot()"]
        PlotlyReact["Plotly.react()"]
        PlotlyPurge["Plotly.purge()"]
        ChartDataStore["window.chartData{}"]
        LayoutStore["window.chartLayouts{}"]
    end
    
    SingleExpComp -->|OnAfterRenderAsync| ChartKeys
    ChartKeys -->|foreach metric| JSRuntime
    JSRuntime -->|invoke| InitChart
    InitChart -->|create chart| PlotlyNew
    PlotlyNew -->|store state| ChartDataStore
    PlotlyNew -->|store config| LayoutStore
    
    ExpData -->|new data batch| JSRuntime
    JSRuntime -->|invoke| UpdateChart
    UpdateChart -->|read state| ChartDataStore
    UpdateChart -->|concat new points| ChartDataStore
    UpdateChart -->|re-render| PlotlyReact
    
    SingleExpComp -->|DisposeAsync| DisposeChart
    DisposeChart -->|cleanup| PlotlyPurge
```

**Chart Initialization Flow**

The `SingleExperimentComponent` [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:100-310]() manages all chart rendering. During `OnAfterRenderAsync`, it calls `InitializeChartsAsync()` [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:132-159]() which iterates through `_chartKeys` and creates a chart for each metric that has data.

Each chart is initialized via JavaScript interop [src/RLMatrix.Dashboard/Pages/_Host.cshtml:11-31]():
- Creates a Plotly scatter trace with `mode: 'lines'` and `connectgaps: true`
- Applies dark theme layout: transparent backgrounds, white fonts
- Stores initial data in `window.chartData[elementId]` for efficient updates
- Stores layout configuration in `window.chartLayouts[elementId]`

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:100-310](), [src/RLMatrix.Dashboard/Pages/_Host.cshtml:11-31]()

### Real-Time Chart Updates

```mermaid
sequenceDiagram
    participant DashSvc as "IDashboardService"
    participant Index as "Index.razor"
    participant SingleExp as "SingleExperimentComponent"
    participant JSRuntime as "IJSRuntime"
    participant Plotly as "Plotly.js"
    
    DashSvc->>Index: IObservable&lt;ExperimentData[]&gt; batch
    Index->>Index: ObserveOn(SynchronizationContext)
    Index->>SingleExp: UpdateCharts(batch)
    
    loop For each data point in batch
        SingleExp->>SingleExp: _currentEpisode++
        loop For each metric in _chartKeys
            SingleExp->>SingleExp: GetValueForChart(data, chartKey)
            alt Has value
                SingleExp->>SingleExp: Add to batchedData[chartId]
            end
        end
    end
    
    loop For each chart with data
        SingleExp->>JSRuntime: InvokeVoidAsync("updateChart", chartId, {x, y})
        JSRuntime->>Plotly: window.updateChart(elementId, newData)
        Plotly->>Plotly: Concat to window.chartData[elementId]
        alt Data length > 1000
            Plotly->>Plotly: Thin data (skip every Nth point)
        end
        Plotly->>Plotly: Plotly.react(elementId, updatedTrace, layout)
    end
```

The `UpdateCharts` method [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:193-243]() processes incoming data batches. It:
1. Increments episode counter for each data point
2. Extracts values using `GetValueForChart` switch expression [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:245-263]()
3. Batches updates per chart to minimize JavaScript interop calls
4. Invokes `window.updateChart` [src/RLMatrix.Dashboard/Pages/_Host.cshtml:33-57]() which:
   - Concatenates new data to existing arrays
   - Thins data if exceeding 1000 points (using skip-sampling)
   - Calls `Plotly.react()` for efficient re-rendering without recreating the chart

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:193-243](), [src/RLMatrix.Dashboard/Pages/_Host.cshtml:33-57]()

### Dynamic Chart Activation

Charts are created lazily when the first non-null value for a metric arrives. The `_activeCharts` HashSet [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:110]() tracks which charts are currently displayed. If `UpdateCharts` receives a value for a metric not in `_activeCharts`, it calls `InitializeChart` to create the chart on-the-fly [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:219-227]().

This lazy initialization is important for algorithm-specific metrics. For example, DQN experiments will never activate `ActorLoss` or `CriticLoss` charts since these fields remain null.

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:110](), [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:219-227]()

---

## Experiment Selection and Management

### Experiment List UI

The main dashboard page [src/RLMatrix.Dashboard/Pages/Index.razor:1-190]() displays a dropdown selector populated with all experiments. Each experiment is identified by its `Guid` and labeled with its start timestamp (formatted to local time).

```mermaid
graph LR
    subgraph "Index.razor"
        ExpSelect["&lt;select&gt; element"]
        ExpList["_experiments<br/>List&lt;(Guid, DateTime)&gt;"]
        SelectedExp["_selectedExperiment<br/>Guid"]
        CurrentComp["_currentExperimentComponent<br/>SingleExperimentComponent"]
    end
    
    subgraph "DashboardService"
        GetAllExp["GetAllExperiments()"]
        GetExpData["GetExperimentDataAsync(Guid)"]
        GetExpStream["GetExperimentDataStream(Guid)"]
    end
    
    GetAllExp -->|populate| ExpList
    ExpList -->|render options| ExpSelect
    ExpSelect -->|OnExperimentSelected| SelectedExp
    SelectedExp -->|subscribe| GetExpStream
    GetExpStream -->|data batches| CurrentComp
    SelectedExp -->|load history| GetExpData
    GetExpData -->|initial data| CurrentComp
```

When a user selects an experiment via `OnExperimentSelected` [src/RLMatrix.Dashboard/Pages/Index.razor:128-138]():
1. Previous experiment component is disposed [src/RLMatrix.Dashboard/Pages/Index.razor:140-147]()
2. `_selectedExperiment` is updated, triggering re-render
3. `SubscribeToExperiment` [src/RLMatrix.Dashboard/Pages/Index.razor:149-181]() creates an Rx.NET subscription to the experiment's data stream
4. The subscription uses `ObserveOn(SynchronizationContext.Current)` to marshal updates to the Blazor UI thread

**Sources:** [src/RLMatrix.Dashboard/Pages/Index.razor:1-190]()

### Multiple Experiment Tracking

The dashboard can monitor multiple experiments simultaneously. The `DashboardService` maintains separate data streams per experiment ID, implemented as Rx.NET `Subject<ExperimentData>` instances. The `Index` component maintains a dictionary of subscriptions [src/RLMatrix.Dashboard/Pages/Index.razor:119]() and disposes of old subscriptions when switching experiments or on component disposal [src/RLMatrix.Dashboard/Pages/Index.razor:183-189]().

Each `SignalRDashboardClient` generates a unique `Guid` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:71]() when instantiated, allowing the dashboard to distinguish between different training processes connecting to the same server.

**Sources:** [src/RLMatrix.Dashboard/Pages/Index.razor:119](), [src/RLMatrix.Dashboard/Pages/Index.razor:183-189](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:71]()

---

## Data Export

### CSV Export Format

The dashboard provides one-click CSV export for experiment data. The export button is located in the experiment title tile [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:11-23]().

**CSV Columns:**

| Column | Description | Source |
|--------|-------------|--------|
| Timestamp | UTC timestamp, converted to local time | `ExperimentData.Timestamp` |
| Episode | Sequential episode number (1-indexed) | Row index + 1 |
| Reward | Episode reward | `ExperimentData.Reward` |
| CumulativeReward | Cumulative reward across episodes | `ExperimentData.CumulativeReward` |
| EpisodeLength | Number of steps in episode | `ExperimentData.EpisodeLength` |
| ActorLoss | Actor network loss | `ExperimentData.ActorLoss` |
| ActorLearningRate | Actor learning rate | `ExperimentData.ActorLearningRate` |
| CriticLoss | Critic network loss | `ExperimentData.CriticLoss` |
| CriticLearningRate | Critic learning rate | `ExperimentData.CriticLearningRate` |
| KLDivergence | KL divergence between policies | `ExperimentData.KLDivergence` |
| Entropy | Policy entropy | `ExperimentData.Entropy` |
| Epsilon | Exploration rate (DQN) | `ExperimentData.Epsilon` |
| Loss | Q-network loss (DQN) | `ExperimentData.Loss` |
| LearningRate | Learning rate (DQN) | `ExperimentData.LearningRate` |

### Export Implementation

```mermaid
graph TB
    subgraph "SingleExperimentComponent"
        ExportBtn["Export Button<br/>@onclick=ExportCsv"]
        ExpData["_experimentData<br/>List&lt;ExperimentData&gt;"]
    end
    
    subgraph "ExportService"
        ExportCsv["ExportExperimentDataAsCsv(data)"]
        SortData["OrderBy(d =&gt; d.Timestamp)"]
        BuildCSV["StringBuilder<br/>append rows"]
        ToBytes["Encoding.UTF8.GetBytes()"]
    end
    
    subgraph "JavaScript Interop"
        SaveFile["saveAsFile(fileName, contentType, base64Content)"]
        CreateBlob["new Blob()"]
        CreateLink["document.createElement('a')"]
        Download["link.click()"]
    end
    
    ExportBtn -->|Click| ExpData
    ExpData -->|Pass to| ExportCsv
    ExportCsv --> SortData
    SortData --> BuildCSV
    BuildCSV --> ToBytes
    ToBytes -->|byte[]| SaveFile
    SaveFile --> CreateBlob
    CreateBlob --> CreateLink
    CreateLink --> Download
```

The export process [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:265-294]():
1. Sets `isExporting` flag to disable button during export
2. Calls `ExportService.ExportExperimentDataAsCsv()` [src/RLMatrix.Dashboard/Files/ExportService.cs:17-28]()
3. Service sorts data by timestamp and builds CSV using `StringBuilder`
4. Returns UTF-8 encoded byte array
5. Invokes `saveAsFile` JavaScript function [src/RLMatrix.Dashboard/Pages/_Host.cshtml:76-84]()
6. JS creates a Blob, creates a temporary download link, triggers click, and removes link

The generated filename follows the pattern: `experiment_{ExperimentId}_{yyyyMMddHHmmss}.csv` [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:277]().

**Sources:** [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:265-294](), [src/RLMatrix.Dashboard/Files/ExportService.cs:17-28](), [src/RLMatrix.Dashboard/Pages/_Host.cshtml:76-84]()

---

## Remote Control Commands

The dashboard supports bidirectional communication, allowing users to trigger actions in the training process remotely. Three commands are available:

### Command Callbacks

```mermaid
graph TB
    subgraph "Dashboard UI (future)"
        SaveBtn["Save Model Button"]
        LoadBtn["Load Model Button"]
        BufferBtn["Save Buffer Button"]
    end
    
    subgraph "SignalR Hub"
        Hub["ExperimentDataHub"]
        SaveModelInvoke["Clients.Caller.SendAsync('SaveModel', path)"]
        LoadModelInvoke["Clients.Caller.SendAsync('LoadModel', path)"]
        SaveBufferInvoke["Clients.Caller.SendAsync('SaveBuffer', path)"]
    end
    
    subgraph "SignalRDashboardClient"
        HubConn["HubConnection"]
        SetupCallbacks["SetupCallbacks()"]
        OnSaveModel["On&lt;string&gt;('SaveModel', callback)"]
        OnLoadModel["On&lt;string&gt;('LoadModel', callback)"]
        OnSaveBuffer["On&lt;string&gt;('SaveBuffer', callback)"]
    end
    
    subgraph "Training Code"
        SaveModelFunc["Func&lt;string, Task&gt; SaveModel"]
        LoadModelFunc["Func&lt;string, Task&gt; LoadModel"]
        SaveBufferFunc["Func&lt;string, Task&gt; SaveBuffer"]
    end
    
    SaveBtn -.->|invoke| SaveModelInvoke
    LoadBtn -.->|invoke| LoadModelInvoke
    BufferBtn -.->|invoke| SaveBufferInvoke
    
    SaveModelInvoke -->|SignalR message| OnSaveModel
    LoadModelInvoke -->|SignalR message| OnLoadModel
    SaveBufferInvoke -->|SignalR message| OnSaveBuffer
    
    OnSaveModel -->|path parameter| SaveModelFunc
    OnLoadModel -->|path parameter| LoadModelFunc
    OnSaveBuffer -->|path parameter| SaveBufferFunc
```

### Callback Registration

The `SignalRDashboardClient` exposes three `Func<string, Task>` properties [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:236-238]():
- `SaveModel`: Called when dashboard requests model checkpoint save
- `LoadModel`: Called when dashboard requests model loading
- `SaveBuffer`: Called when dashboard requests experience buffer save

These callbacks are registered during `SetupCallbacks()` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:240-245](), which uses `HubConnection.On<string>()` to listen for SignalR messages. When a message arrives, the client invokes the registered delegate asynchronously.

**Usage Example:**

```csharp
var dashboardClient = new SignalRDashboardClient();
dashboardClient.SaveModel = async (path) => {
    await myAgent.SaveAsync(path);
    Console.WriteLine($"Model saved to {path}");
};
dashboardClient.LoadModel = async (path) => {
    await myAgent.LoadAsync(path);
    Console.WriteLine($"Model loaded from {path}");
};
await dashboardClient.StartAsync();
```

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:236-245](), [src/RLMatrix/DashboardClient/IDashboardClient.cs:23-39]()

---

## Data Flow Architecture

### Client-Side Metric Collection

```mermaid
graph TB
    subgraph "Training Loop"
        Agent["PPO/DQN Agent<br/>(optimization step)"]
        EpComplete["Episode Complete<br/>(rollout)"]
    end
    
    subgraph "SignalRDashboardClient"
        UpdateMethods["UpdateEpisodeData()<br/>UpdateActorLoss()<br/>UpdateCriticLoss()<br/>UpdateEntropy()<br/>etc."]
        
        BehaviorSubjects["BehaviorSubject&lt;T&gt; per metric<br/>_episodeDataSubject<br/>_actorLossSubject<br/>_criticLossSubject<br/>_klDivergenceSubject<br/>_entropySubject<br/>etc."]
        
        CombineLatest["Observable.CombineLatest()<br/>9 optimization metrics"]
        
        WithLatestFrom["EpisodeData.WithLatestFrom(<br/>latestOptimizationData)"]
        
        DataQueue["ConcurrentQueue&lt;ExperimentData&gt;<br/>_dataQueue"]
    end
    
    Agent -->|metrics| UpdateMethods
    EpComplete -->|episode stats| UpdateMethods
    UpdateMethods -->|OnNext()| BehaviorSubjects
    
    BehaviorSubjects -->|combine| CombineLatest
    BehaviorSubjects -->|episode trigger| WithLatestFrom
    
    CombineLatest -->|latest optimization data| WithLatestFrom
    WithLatestFrom -->|Create ExperimentData| DataQueue
```

The `SignalRDashboardClient` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:17-268]() uses Rx.NET `BehaviorSubject<T>` for each metric [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:20-30](). Training code calls `UpdateXxx()` methods [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:223-234]() which invoke `OnNext()` on the corresponding subject.

The client combines all metrics using Rx operators [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:73-110]():
1. `Observable.CombineLatest` creates a stream of the latest value from each optimization metric subject
2. `EpisodeData.WithLatestFrom(latestOptimizationData)` triggers when episode data arrives, capturing the latest optimization values
3. Result is an `ExperimentData` record with `ExperimentId` and `Timestamp` populated
4. Record is enqueued to `_dataQueue` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:49]()

This reactive pipeline ensures that each data point contains the most recent values for all metrics, even if they update at different frequencies.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:17-268](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:20-30](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:73-110]()

### Data Batching and Transmission

```mermaid
sequenceDiagram
    participant Timer as "System.Timer<br/>(1 second interval)"
    participant SendQueue as "SendQueuedData()"
    participant Semaphore as "SemaphoreSlim<br/>_sendSemaphore"
    participant Queue as "ConcurrentQueue<br/>_dataQueue"
    participant HubConn as "HubConnection"
    participant Server as "ExperimentDataHub"
    
    Timer->>SendQueue: Tick
    SendQueue->>Semaphore: WaitAsync()
    SendQueue->>Queue: TryDequeue() up to 100 items
    Queue-->>SendQueue: List&lt;ExperimentData&gt; batch
    
    alt batch.Count > 0
        SendQueue->>HubConn: SendAsync("AddDataBatch", batch)
        HubConn->>Server: SignalR message
        Server-->>HubConn: Acknowledge
        HubConn-->>SendQueue: Task complete
    end
    
    SendQueue->>Semaphore: Release()
    
    alt Exception during send
        SendQueue->>SendQueue: Set _isConnected = false
        SendQueue->>Queue: Re-enqueue all items in batch
        SendQueue->>SendQueue: AttemptReconnect()
    end
```

The client uses a `Timer` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:120]() that fires every 1 second to invoke `SendQueuedData` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:152-187]():

1. **Check connectivity**: Only sends if `_isConnected` is true and queue is not empty
2. **Acquire semaphore**: Ensures only one send operation at a time [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:156]()
3. **Dequeue batch**: Collects up to 100 items from `_dataQueue` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:160-163]()
4. **Send batch**: Calls `HubConnection.SendAsync("AddDataBatch", batch)` [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:167]()
5. **Error handling**: If send fails, re-enqueues data [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:174-180]() and attempts reconnection [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:189-215]()

Batching reduces SignalR message overhead. With typical training producing 10-100 episodes per second across multiple environments, batching prevents overwhelming the network and server.

**Sources:** [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:120](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:152-187]()

### Server-Side Data Distribution

```mermaid
graph TB
    subgraph "ASP.NET Core Server"
        SignalRHub["ExperimentDataHub<br/>/experimentdatahub"]
        AddDataBatch["AddDataBatch(List&lt;ExperimentData&gt;)"]
    end
    
    subgraph "DashboardService"
        DataSubject["Subject&lt;ExperimentData&gt;<br/>(singleton)"]
        OnNext["OnNext(data) for each item"]
    end
    
    subgraph "IDashboardService"
        ExpStreams["Dictionary&lt;Guid, IObservable&lt;ExperimentData[]&gt;&gt;"]
        Buffer["Buffer(TimeSpan.FromMilliseconds(500))"]
        Where["Where(batch.Count &gt; 0)"]
    end
    
    subgraph "Index.razor Subscriptions"
        Subscribe["GetExperimentDataStream(experimentId)<br/>.Subscribe(UpdateCharts)"]
    end
    
    SignalRHub -->|receive| AddDataBatch
    AddDataBatch -->|foreach data in batch| OnNext
    OnNext -->|emit| DataSubject
    DataSubject -->|filter by ExperimentId| ExpStreams
    ExpStreams -->|batch every 500ms| Buffer
    Buffer -->|skip empty batches| Where
    Where -->|IObservable&lt;ExperimentData[]&gt;| Subscribe
```

The dashboard server registers a singleton `Subject<ExperimentData>` [src/RLMatrix.Dashboard/Program.cs:47](). The `ExperimentDataHub` receives batches via `AddDataBatch` and calls `OnNext()` for each data point, emitting it into the subject stream.

`IDashboardService.GetExperimentDataStream(Guid experimentId)` creates experiment-specific streams by:
1. Filtering the global subject by `ExperimentId`
2. Buffering emissions for 500ms using `Buffer(TimeSpan.FromMilliseconds(500))`
3. Filtering out empty buffers with `Where(batch => batch.Count > 0)`

This creates an `IObservable<ExperimentData[]>` that emits batches every 500ms, which the `Index` component subscribes to for chart updates.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:47]()

### SignalR Configuration

The dashboard server configures SignalR with generous timeouts [src/RLMatrix.Dashboard/Program.cs:35-43]():

| Setting | Value | Purpose |
|---------|-------|---------|
| `ClientTimeoutInterval` | 5 minutes | Allows long periods without heartbeat |
| `HandshakeTimeout` | 5 minutes | Accommodates slow connection establishment |
| `KeepAliveInterval` | 3.5 minutes | Frequency of ping messages |
| `MaximumReceiveMessageSize` | 1 GB | Supports large batches of experiment data |

The JSON protocol is configured with `JsonNumberHandling.AllowNamedFloatingPointLiterals` [src/RLMatrix.Dashboard/Program.cs:42]() to handle special float values (NaN, Infinity) that may occur in loss calculations.

The client configures automatic reconnection [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:67]() with exponential backoff: `[0, 5ms, 10ms, 30ms]`. The `Closed` event handler [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:112-118]() automatically attempts to restart the connection after a random delay.

**Sources:** [src/RLMatrix.Dashboard/Program.cs:35-43](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:67](), [src/RLMatrix/DashboardClient/SignalRDashboardClient.cs:112-118]()

---

## Performance Considerations

### Data Thinning

When a chart exceeds 1000 data points, the JavaScript `updateChart` function [src/RLMatrix.Dashboard/Pages/_Host.cshtml:38-45]() applies skip-sampling to reduce rendering overhead. It calculates `skip = floor(length / 1000)` and keeps every Nth point. This prevents performance degradation during long training runs while maintaining visual fidelity of the overall trend.

### Batched Updates

The UI batches all chart updates for a given data batch [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:204-242](), creating a single `Task.WhenAll()` invocation instead of awaiting each chart update sequentially. This reduces the total time spent in JavaScript interop.

### Reactive Backpressure

The combination of 1-second client-side batching and 500ms server-side buffering creates natural backpressure handling. If the UI cannot process updates fast enough, the reactive streams will buffer data without blocking the training process.

**Sources:** [src/RLMatrix.Dashboard/Pages/_Host.cshtml:38-45](), [src/RLMatrix.Dashboard/Files/Components/SingleExperimentComponent.razor:204-242]()

---

# Page: Godot Integration

# Godot Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/filesystem_cache8](examples/Godot/BallBalance/.godot/editor/filesystem_cache8)
- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt](examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll](examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Godot/RLMatrix.Godot.csproj](src/RLMatrix.Godot/RLMatrix.Godot.csproj)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)

</details>



This document describes how to integrate RLMatrix with the Godot game engine for reinforcement learning applications. It covers the RLMatrix.Godot package architecture, environment implementation patterns, training manager setup, and the relationship between Godot's frame-based execution model and RL agent stepping.

For detailed information about specific components, see:
- **[RLMatrix.Godot Package](#9.1)** - Package structure, base classes, and dependencies
- **[BallBalance Example Walkthrough](#9.2)** - Step-by-step guide through the example project
- **[Observation Pooling](#2.4)** - Temporal observation windows and `RLMatrixPoolingHelper`
- **[Local Training](#4.1)** and **[Distributed Training](#4.2)** - Training mode options

---

## Integration Architecture

The Godot integration bridges RLMatrix's RL algorithms with Godot's node-based scene system. The architecture allows Godot physics simulations and game logic to serve as RL environments while maintaining compatibility with all RLMatrix training modes.

```mermaid
graph TB
    subgraph "Godot Engine"
        GodotRuntime["Godot 4.3+ Runtime<br/>C++ Core"]
        SceneTree["SceneTree<br/>Node hierarchy"]
        PhysicsServer["PhysicsServer3D<br/>JoltPhysics3D"]
    end
    
    subgraph "RLMatrix.Godot Package"
        GodotIntegration["RLMatrix.Godot.csproj<br/>NuGet Package"]
        BaseClasses["Base Classes<br/>(if provided)"]
    end
    
    subgraph "User Implementation"
        EnvNode["BallBalanceEnv : Node3D<br/>IContinuousEnvironmentAsync"]
        TrainingMgr["BallBalanceTrainingManager : Node<br/>Manages training loop"]
        PhysicsObjects["RigidBody3D nodes<br/>Ball, Head"]
        PoolingHelper["RLMatrixPoolingHelper<br/>Observation buffering"]
    end
    
    subgraph "RLMatrix Core"
        LocalAgent["LocalContinuousRolloutAgent"]
        RemoteAgent["RemoteContinuousRolloutAgent"]
        PPOAgent["PPO/DQN Agent"]
    end
    
    GodotRuntime --> SceneTree
    SceneTree --> TrainingMgr
    SceneTree --> EnvNode
    EnvNode --> PhysicsObjects
    PhysicsObjects --> PhysicsServer
    
    GodotIntegration --> BaseClasses
    EnvNode --> GodotIntegration
    EnvNode --> PoolingHelper
    
    TrainingMgr --> LocalAgent
    TrainingMgr -.->|optional| RemoteAgent
    LocalAgent --> PPOAgent
    
    TrainingMgr -->|"StepSync()"| EnvNode
    EnvNode -->|"GetCurrentState()"| PoolingHelper
```

**Key Integration Points:**

| Component | Godot Side | RLMatrix Side |
|-----------|------------|---------------|
| **Environment** | `Node3D` or `Node` subclass | `IContinuousEnvironmentAsync<float[]>` interface |
| **Training Manager** | `Node` with `_Process(double delta)` | `LocalContinuousRolloutAgent<float[]>` |
| **Physics Simulation** | `RigidBody3D`, `CollisionShape3D` | Observations from physics state |
| **Frame Loop** | `Engine.TimeScale`, `_Process()` | `StepSync()` calls with pooling |

**Sources:** [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-53](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

## Environment Implementation Pattern

Godot environments implement standard RLMatrix environment interfaces while inheriting from Godot's `Node` hierarchy. This dual inheritance pattern allows environments to participate in Godot's scene tree while exposing the RL contract.

```mermaid
graph LR
    subgraph "Godot Hierarchy"
        Node3D["Node3D<br/>Godot base class"]
    end
    
    subgraph "RLMatrix Contract"
        IEnvironment["IContinuousEnvironmentAsync&lt;float[]&gt;<br/>RL interface"]
    end
    
    subgraph "User Implementation"
        BallBalanceEnv["BallBalanceEnv"]
        Properties["[Export] RigidBody3D Ball<br/>[Export] RigidBody3D Head<br/>[Export] float HeadRadius"]
        Methods["GetCurrentState()<br/>Step()<br/>Reset()<br/>GhostStep()"]
        Helpers["RLMatrixPoolingHelper<br/>Observation buffering"]
    end
    
    Node3D --> BallBalanceEnv
    IEnvironment --> BallBalanceEnv
    BallBalanceEnv --> Properties
    BallBalanceEnv --> Methods
    BallBalanceEnv --> Helpers
```

**Core Environment Pattern:**

```csharp
// Dual inheritance: Godot Node + RLMatrix Interface
public partial class BallBalanceEnv : Node3D, IContinuousEnvironmentAsync<float[]>
{
    // Godot exported properties (assignable in editor)
    [Export] public RigidBody3D Ball { get; set; }
    [Export] public RigidBody3D Head { get; set; }
    
    // RLMatrix interface properties
    public OneOf<int, (int, int)> StateSize { get; set; }
    public (float min, float max)[] ContinuousActionBounds { get; set; }
    
    // Pooling helper for temporal observations
    private RLMatrixPoolingHelper poolingHelper;
}
```

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:7-42]()

---

## Environment Lifecycle with Pooling

The integration uses observation pooling to create temporal observation windows. The environment must handle both agent steps (actual RL steps) and ghost steps (physics updates between agent decisions).

```mermaid
sequenceDiagram
    participant TM as TrainingManager
    participant Env as BallBalanceEnv
    participant PH as PoolingHelper
    participant Physics as Godot Physics
    participant Agent as RolloutAgent

    Note over TM: _Process(delta) called
    
    alt Step Counter % PoolingRate == PoolingRate - 1
        TM->>TM: Pause time (TimeScale = 0)
        TM->>Agent: StepSync(true)
        Agent->>Env: GetCurrentState()
        Env->>PH: GetPooledObservations()
        PH-->>Env: float[] pooled state
        Env-->>Agent: float[] state
        
        Agent->>Agent: Policy forward pass
        Agent->>Env: Step(actions)
        Env->>Physics: ApplyActions(actions)
        Env->>Env: CalculateReward()
        Env->>PH: CollectObservation(reward)
        Env->>PH: SetAction(actions)
        Env-->>Agent: (reward, isDone)
        
        TM->>TM: Resume time
    else Ghost Step
        TM->>Env: GhostStep()
        Env->>PH: HasAction?
        alt HasAction == true
            Env->>Physics: ApplyActions(lastAction)
        end
        Env->>Env: CalculateReward()
        Env->>PH: CollectObservation(reward)
    end
```

**Ghost Steps:** Between agent decisions, the environment continues to simulate using the last action. This maintains temporal consistency when pooling multiple observations.

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:86-119](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156]()

---

## Training Manager Pattern

The training manager is a Godot `Node` that orchestrates the training loop. It discovers environment instances in the scene tree, initializes the agent, and synchronizes Godot's frame updates with RL steps.

```mermaid
graph TB
    subgraph "Training Manager Node"
        ExportParams["[Export] int poolingRate<br/>[Export] float timeScale<br/>[Export] float stepInterval"]
        Ready["_Ready()<br/>Initialize environments and agent"]
        Process["_Process(double delta)<br/>Accumulate time and step"]
    end
    
    subgraph "Environment Discovery"
        GetChildren["GetAllChildrenOfType&lt;BallBalanceEnv&gt;()"]
        InitEnvs["foreach env: env.Initialize(poolingRate)"]
    end
    
    subgraph "Agent Initialization"
        Options["PPOAgentOptions<br/>Configure hyperparameters"]
        AgentChoice["LocalContinuousRolloutAgent<br/>OR<br/>RemoteContinuousRolloutAgent"]
    end
    
    subgraph "Step Management"
        TimeAccumulation["accumulatedTime += delta"]
        StepLoop["while accumulated >= stepInterval"]
        StepType["stepCounter % poolingRate<br/>?= poolingRate - 1"]
        AgentStep["myAgent.StepSync(true)"]
        GhostSteps["foreach env: env.GhostStep()"]
    end
    
    Ready --> GetChildren
    GetChildren --> InitEnvs
    Ready --> Options
    Options --> AgentChoice
    
    Process --> TimeAccumulation
    TimeAccumulation --> StepLoop
    StepLoop --> StepType
    StepType -->|Yes| AgentStep
    StepType -->|No| GhostSteps
```

**Key Implementation Details:**

| Aspect | Implementation |
|--------|----------------|
| **Environment Discovery** | `GetAllChildrenOfType<T>()` recursively finds all environment nodes |
| **Agent Mode Selection** | Comment/uncomment lines to switch between local and remote |
| **Time Management** | `Engine.TimeScale` controls simulation speed; paused during agent computation |
| **Step Synchronization** | `accumulatedTime` ensures fixed timestep regardless of frame rate |
| **Pooling Coordination** | `stepCounter % poolingRate` determines agent vs ghost steps |

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:11-156]()

---

## BallBalance Example Structure

The BallBalance example demonstrates a continuous control task where multiple agents learn to balance a ball on a moving platform. The scene contains 100 environment instances for parallel training.

```mermaid
graph TB
    subgraph "Scene Hierarchy scene.tscn"
        Scene["Scene : Node3D<br/>Root node"]
        TrainingMgr["BallBalanceTrainingManager<br/>poolingRate=10, timeScale=2.0"]
        Camera["Camera3D"]
        Light["DirectionalLight3D"]
        
        Env1["BallBalanceEnv<br/>instance 1"]
        Env2["BallBalanceEnv<br/>instance 2"]
        EnvN["BallBalanceEnv<br/>instance 100"]
    end
    
    subgraph "BallBalanceEnv Prefab"
        Head["head : RigidBody3D<br/>Platform (mass=2000)"]
        Ball["ball : RigidBody3D<br/>Ball (can_sleep=false)"]
        HeadMesh["MeshInstance3D"]
        HeadCollision["CollisionShape3D"]
        BallMesh["MeshInstance3D"]
        BallCollision["CollisionShape3D"]
    end
    
    Scene --> TrainingMgr
    Scene --> Camera
    Scene --> Light
    Scene --> Env1
    Scene --> Env2
    Scene --> EnvN
    
    Env1 -.->|node_paths| Head
    Env1 -.->|node_paths| Ball
    
    Head --> HeadMesh
    Head --> HeadCollision
    Ball --> BallMesh
    Ball --> BallCollision
```

**Environment Configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| `poolingRate` | 10 | 10 observations concatenated into state vector |
| `StateSize` | 80 | 10 timesteps × 8 observations per step |
| `ContinuousActionBounds` | [(-1,1), (-1,1)] | Angular velocity control for X and Z axes |
| `MaxAngularVelocity` | 3.0f | Physics constraint on platform rotation speed |
| `HeadRadius` | 5.0f | Platform size; ball must stay within bounds |

**Observations (8 per timestep):**
1. Head rotation X
2. Head rotation Z
3. Ball X offset (normalized by `HeadRadius`)
4. Ball Y offset (normalized by `HeadRadius`)
5. Ball Z offset (normalized by `HeadRadius`)
6. Ball linear velocity X (normalized by 10)
7. Ball linear velocity Y (normalized by 10)
8. Ball linear velocity Z (normalized by 10)

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:17-42,121-134](), [examples/Godot/BallBalance/scene.tscn:1-22]()

---

## Reward and Done Conditions

The BallBalance environment implements a simple binary reward structure with episode termination conditions.

```mermaid
graph TD
    Start["Calculate Ball Offset<br/>from Platform Center"]
    
    CheckY["ballOffset.Y < -2.0f?"]
    CheckX["Abs(ballOffset.X) > HeadRadius?"]
    CheckZ["Abs(ballOffset.Z) > HeadRadius?"]
    
    Fail["Reward: -1.0<br/>Done: true"]
    Success["Reward: +1.0<br/>Done: false"]
    
    Start --> CheckY
    CheckY -->|Yes| Fail
    CheckY -->|No| CheckX
    CheckX -->|Yes| Fail
    CheckX -->|No| CheckZ
    CheckZ -->|Yes| Fail
    CheckZ -->|No| Success
```

**Episode Management:**

| Condition | Behavior |
|-----------|----------|
| **Hard Done** | `stepsHard >= maxStepsHard` (5000 steps) OR ball falls/leaves platform |
| **Soft Done** | `stepsSoft >= maxStepsSoft` (1000 steps) |
| **Hard Done Effect** | Full environment reset with `ResetEnvironment()` and `poolingHelper.HardReset()` |
| **Soft Done Effect** | Reset step counter only; continue from current physics state |

**Reset Behavior:**
- Platform rotation set to random ±10° on X and Z axes
- Ball spawned at random offset within 15% of `HeadRadius`
- All velocities zeroed
- Observation buffer refilled with current state

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:70-84,104-107,149-183]()

---

## Observation Pooling in Godot

The Godot integration relies heavily on `RLMatrixPoolingHelper` to create temporal observation windows. This is essential because Godot's physics updates occur at a different rate than agent decisions.

```mermaid
graph LR
    subgraph "Single Timestep"
        Obs1["Observation t=0<br/>8 floats"]
        Obs2["Observation t=1<br/>8 floats"]
        Obs3["Observation t=2<br/>8 floats"]
        ObsN["Observation t=9<br/>8 floats"]
    end
    
    subgraph "RLMatrixPoolingHelper"
        Queue["Queue&lt;float[]&gt;<br/>observationBuffer"]
        Accumulator["accumulatedReward<br/>Sum over timesteps"]
        LastAction["lastAction<br/>Replay for ghost steps"]
    end
    
    subgraph "Agent Input"
        Pooled["Pooled State<br/>80 floats<br/>(10 × 8)"]
        TotalReward["Total Reward<br/>Sum of 10 steps"]
    end
    
    Obs1 --> Queue
    Obs2 --> Queue
    Obs3 --> Queue
    ObsN --> Queue
    
    Queue --> Pooled
    Accumulator --> TotalReward
    
    LastAction -.->|"GhostStep()"| Obs1
    LastAction -.->|"GhostStep()"| Obs2
```

**Pooling Lifecycle:**

1. **Initialization:** `Initialize(poolingRate)` creates helper and pre-fills buffer
2. **Ghost Steps:** `CollectObservation(reward)` adds new observation, accumulates reward
3. **Agent Step:** `GetPooledObservations()` returns concatenated buffer
4. **Reward Retrieval:** `GetAndResetAccumulatedReward()` returns sum and resets accumulator
5. **Action Storage:** `SetAction(continuousActions)` saves for ghost step replay
6. **Hard Reset:** `HardReset(GetObservations)` clears buffer and refills with fresh observations

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-51,86-119](), [src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()

---

## Local vs Remote Training

The training manager can operate in two modes, controlled by commenting/uncommenting lines in the agent initialization.

**Local Mode:**
```csharp
// examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:95
myAgent = new LocalContinuousRolloutAgent<float[]>(optsppo, myEnvs);
```

**Remote Mode:**
```csharp
// examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:98
myAgent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    myEnvs
);
```

**Comparison:**

| Aspect | Local Mode | Remote Mode |
|--------|------------|-------------|
| **Agent Location** | Same process as Godot | RLMatrix.Server process |
| **Neural Network** | In-process TorchSharp | Server-side TorchSharp |
| **Observation Transfer** | Direct method calls | SignalR (MessagePack) |
| **GPU Usage** | Godot machine GPU | Server machine GPU |
| **Use Case** | Single-machine training | Distributed training across machines |
| **Scalability** | Limited by local resources | Multiple clients → one server |

For distributed training setup details, see **[Distributed Training](#4.2)**.

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:34-99]()

---

## Time Management and Step Coordination

The training manager carefully manages time to ensure consistent training regardless of frame rate variations.

```mermaid
graph TD
    ProcessCall["_Process(double delta)<br/>Called every frame"]
    
    Accumulate["accumulatedTime += delta"]
    
    WhileLoop["while accumulatedTime >= stepInterval"]
    
    CheckPooling["stepCounter % poolingRate<br/>== poolingRate - 1?"]
    
    PauseTime["Cache current TimeScale<br/>Set TimeScale = 0"]
    AgentStep["myAgent.StepSync(true)"]
    ResumeTime["Restore TimeScale"]
    
    GhostSteps["foreach env:<br/>env.GhostStep()"]
    
    IncrementCounter["stepCounter = (stepCounter + 1) % poolingRate"]
    DecrementTime["accumulatedTime -= stepInterval / TimeScale"]
    
    ProcessCall --> Accumulate
    Accumulate --> WhileLoop
    WhileLoop -->|Yes| CheckPooling
    CheckPooling -->|Yes| PauseTime
    PauseTime --> AgentStep
    AgentStep --> ResumeTime
    CheckPooling -->|No| GhostSteps
    ResumeTime --> IncrementCounter
    GhostSteps --> IncrementCounter
    IncrementCounter --> DecrementTime
    DecrementTime --> WhileLoop
    WhileLoop -->|No| ProcessCall
```

**Key Parameters:**

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `timeScale` | 2.0 | Simulation speed multiplier (`Engine.TimeScale`) |
| `stepInterval` | 0.02 | Target time between steps (50 Hz) |
| `poolingRate` | 10 | Observations per agent decision |

**Why Pause During Agent Step?**
- Neural network inference can be slow
- Prevents physics from advancing during computation
- Ensures deterministic behavior
- Agent decision based on current state, not future state

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:104-156]()

---

## Package Dependencies

The RLMatrix.Godot package requires specific versions of dependencies:

| Package | Version | Purpose |
|---------|---------|---------|
| `GodotSharp` | 4.2.1 | Godot C# API bindings |
| `GodotSharpEditor` | 4.2.1 | Godot editor integration |
| `Godot.SourceGenerators` | 4.2.1 | Code generation for Godot attributes |
| `RLMatrix` | 0.2.1+ | Core RL algorithms |
| `RLMatrix.Common` | - | Shared types and interfaces |
| `OneOf` | 3.0.271 | Discriminated union for `StateSize` |

**Project Configuration:**
```xml
<PropertyGroup>
  <TargetFramework>net8.0</TargetFramework>
  <ImplicitUsings>enable</ImplicitUsings>
  <Nullable>enable</Nullable>
</PropertyGroup>
```

**Sources:** [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-53]()

---

## Best Practices

**Environment Design:**
- Use `[Export]` attributes for physics objects to assign in Godot editor
- Normalize observations to reasonable ranges (e.g., velocities / 10)
- Implement `GhostStep()` to maintain physics simulation between agent decisions
- Use observation pooling for tasks requiring temporal context

**Training Manager:**
- Place at root of scene hierarchy
- Set `timeScale` based on machine performance (lower if agent can't keep up)
- Use `stepInterval` matching physics tick rate (typically 0.02 for 50 Hz)
- Test with small number of environments before scaling up

**Performance:**
- Pause time during `StepSync()` to prevent frame rate impact on training
- Consider remote mode if many environments or complex physics
- Monitor `accumulatedTime` - if consistently > 2× `stepInterval`, reduce `timeScale`
- Use Godot's physics thread for complex collision scenarios

**Debugging:**
- Use Godot's debug menu to visualize environment states
- Log reward values to verify reward shaping
- Check `IsDone()` logic - premature termination prevents learning
- Verify observation normalization - extreme values cause training instability

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

# Page: RLMatrix.Godot Package

# RLMatrix.Godot Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Godot/RLMatrix.Godot.csproj](src/RLMatrix.Godot/RLMatrix.Godot.csproj)
- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)

</details>



## Purpose and Scope

The **RLMatrix.Godot** package provides integration between the RLMatrix reinforcement learning framework and the Godot game engine. It enables developers to train RL agents directly within Godot scenes using familiar Godot node hierarchies and lifecycle methods. This package supplies abstract base classes that bridge Godot's `Node` system with RLMatrix's environment and agent interfaces, allowing game objects to serve as trainable RL environments.

For information about the training algorithms themselves (PPO, DQN), see [PPO (Proximal Policy Optimization)](#5) and [DQN (Deep Q-Network)](#6). For details on the BallBalance example implementation, see [BallBalance Example Walkthrough](#9.2). For general environment development approaches, see [Environment Development](#3).

---

## Package Overview

The RLMatrix.Godot package is distributed as a NuGet package targeting .NET 8.0. It acts as a thin integration layer between Godot Engine 4.2+ and the core RLMatrix library.

### Dependencies

The package depends on the following components:

| Dependency | Version | Purpose |
|------------|---------|---------|
| **GodotSharp** | 4.2.1 | Godot C# bindings |
| **GodotSharpEditor** | 4.2.1 | Godot editor integration |
| **Godot.SourceGenerators** | 4.2.1 | Godot code generation |
| **RLMatrix** | 0.2.1 | Core RL algorithms |
| **RLMatrix.Common** | (via project reference) | Shared types and interfaces |
| **OneOf** | 3.0.271 | Discriminated union types |

Sources: [src/RLMatrix.Godot/RLMatrix.Godot.csproj:1-54]()

### Package Structure

```mermaid
graph TB
    subgraph "RLMatrix.Godot Package"
        GodotEnv["GodotEnvironmentDiscrete&lt;TState&gt;<br/>Abstract base class<br/>Extends Godot.Node"]
        TrainingMgr["TrainingManagerBaseDiscrete&lt;T, TState&gt;<br/>Abstract base class<br/>Extends Godot.Node"]
    end
    
    subgraph "Godot Engine"
        GodotNode["Godot.Node<br/>Base node class"]
        GodotScene["Scene Tree"]
    end
    
    subgraph "RLMatrix Core"
        IEnvAsync["IEnvironmentAsync&lt;TState&gt;<br/>Environment interface"]
        LocalRollout["LocalDiscreteRolloutAgent&lt;TState&gt;<br/>Multi-environment orchestrator"]
        LocalPPO["LocalDiscretePPOAgent&lt;TState&gt;<br/>Agent proxy"]
    end
    
    GodotEnv --> GodotNode
    GodotEnv -.->|implements| IEnvAsync
    
    TrainingMgr --> GodotNode
    TrainingMgr -->|manages| LocalRollout
    TrainingMgr -->|discovers| GodotEnv
    
    GodotScene -->|contains| GodotEnv
    GodotScene -->|contains| TrainingMgr
    
    LocalRollout -->|uses| LocalPPO
    LocalRollout -->|steps| IEnvAsync
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:1-102](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:1-113]()

---

## Core Classes

### GodotEnvironmentDiscrete&lt;TState&gt;

`GodotEnvironmentDiscrete<TState>` is an abstract base class that adapts Godot nodes to implement the `IEnvironmentAsync<TState>` interface required by RLMatrix agents. It extends `Godot.Node`, allowing it to be added to Godot scene trees and participate in the standard Godot lifecycle.

**Class Hierarchy Diagram:**

```mermaid
classDiagram
    class Node {
        <<Godot>>
        +_Ready()
        +_Process(delta)
    }
    
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +GetCurrentState() Task~TState~
        +Step(actions) Task~float, bool~
        +Reset() Task
        +stateSize OneOf~int, (int,int)~
        +actionSize int[]
    }
    
    class GodotEnvironmentDiscrete~TState~ {
        <<abstract>>
        +myHeads List~List~Func~ValueTask~~~*
        +resetProvider Func~ValueTask~*
        +observationProvider Func~ValueTask~TState~~*
        +isDoneProvider Func~ValueTask~bool~~*
        +rewardRepository float
        +AddReward(reward) void
        +Initialise() Task
        +GetCurrentState() Task~TState~
        +Step(actionsIds) Task~float, bool~
        +Reset() Task
        +_Ready() void
    }
    
    Node <|-- GodotEnvironmentDiscrete
    IEnvironmentAsync <|.. GodotEnvironmentDiscrete
    
    note for GodotEnvironmentDiscrete "* = Abstract members<br/>User must implement these"
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

#### Key Properties and Methods

| Member | Type | Description |
|--------|------|-------------|
| `myHeads` | `List<List<Func<ValueTask>>>` | Abstract property defining action heads. Each inner list represents actions for one discrete head. |
| `resetProvider` | `Func<ValueTask>` | Abstract function delegate for resetting the environment state. |
| `observationProvider` | `Func<ValueTask<TState>>` | Abstract function delegate for collecting current observations. |
| `isDoneProvider` | `Func<ValueTask<bool>>` | Abstract function delegate for checking episode termination. |
| `rewardRepository` | `float` | Accumulates rewards during simulation steps. |
| `AddReward(float)` | Method | Adds a reward value to the accumulator. |
| `stateSize` | `OneOf<int, (int, int)>` | Automatically inferred from observation shape (1D or 2D). |
| `actionSize` | `int[]` | Automatically computed from `myHeads` structure. |

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:24-99]()

#### Lifecycle Integration

The class integrates with Godot's lifecycle as follows:

```mermaid
sequenceDiagram
    participant Godot as "Godot Engine"
    participant Env as "GodotEnvironmentDiscrete"
    participant User as "User Implementation"
    participant Agent as "RL Agent"
    
    Godot->>Env: _Ready()
    Env->>Env: Reset()
    Env->>User: resetProvider()
    Env->>Env: Initialise()
    Env->>User: observationProvider()
    Note over Env: Infer stateSize
    
    loop Training Loop
        Agent->>Env: GetCurrentState()
        Env->>User: isDoneProvider()
        alt Episode Done
            Env->>User: resetProvider()
        end
        Env->>User: observationProvider()
        Env-->>Agent: state
        
        Agent->>Env: Step(actions[])
        loop For each action head
            Env->>User: myHeads[i][actionId]()
        end
        Env->>User: isDoneProvider()
        Env-->>Agent: (reward, done)
        
        alt Episode Done
            Env->>User: resetProvider()
        end
    end
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:36-97]()

**Reward Accumulation Pattern:**

The `rewardRepository` field allows Godot physics callbacks and signal handlers to accumulate rewards during a simulation step. When `Step()` is called, the accumulated reward is returned and the repository is cleared:

```csharp
// During physics updates or collisions:
AddReward(0.1f);  // Accumulate rewards

// When agent calls Step():
var reward = rewardRepository;  // line 86
rewardRepository = 0f;          // line 87
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:29-34](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:86-87]()

---

### TrainingManagerBaseDiscrete&lt;T, TState&gt;

`TrainingManagerBaseDiscrete<T, TState>` is an abstract base class that orchestrates multi-environment training within a Godot scene. It extends `Godot.Node` and automatically discovers all child nodes implementing `IEnvironmentAsync<TState>`, then creates and manages a `LocalDiscreteRolloutAgent<TState>` to train across them in parallel.

**Type Parameters:**
- `T`: The concrete environment type (must extend `GodotEnvironmentDiscrete<TState>`)
- `TState`: The state representation type (`float[]` or `float[,]`)

#### Class Architecture

```mermaid
classDiagram
    class Node {
        <<Godot>>
        +_Ready() void
        +_Process(delta) void
    }
    
    class TrainingManagerBaseDiscrete~T,TState~ {
        <<abstract>>
        -myEnvironments List~IEnvironmentAsync~TState~~
        +myAgent LocalDiscreteRolloutAgent~TState~
        +CreateAgent(environments)* LocalDiscreteRolloutAgent~TState~
        +SaveModel(path) void
        +LoadModel(path) void
        +_Ready() void
        +_Process(delta) void
        -GetAllChildrenOfType~T~(parent) List~T~
        -AddChildrenOfType~T~(node, list) void
        -CurrentDomain_AssemblyResolve(sender, args) Assembly
    }
    
    class LocalDiscreteRolloutAgent~TState~ {
        +Step(isTraining) void
        +Save(path) void
        +Load(path) void
    }
    
    class IEnvironmentAsync~TState~ {
        <<interface>>
    }
    
    Node <|-- TrainingManagerBaseDiscrete
    TrainingManagerBaseDiscrete --> LocalDiscreteRolloutAgent : manages
    TrainingManagerBaseDiscrete --> IEnvironmentAsync : discovers
    
    note for TrainingManagerBaseDiscrete "* = Abstract method<br/>User must implement"
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109]()

#### Initialization and Environment Discovery

During `_Ready()`, the training manager performs automatic environment discovery:

1. Registers an assembly resolver for reflection compatibility [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:31]()
2. Recursively searches the scene tree for all child nodes implementing `IEnvironmentAsync<TState>` [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:33]()
3. Calls the abstract `CreateAgent()` method, which the user must implement to construct the appropriate agent [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:47]()

**Environment Discovery Flow:**

```mermaid
graph TB
    Ready["_Ready() Called"]
    Search["GetAllChildrenOfType&lt;IEnvironmentAsync&lt;TState&gt;&gt;()"]
    Recursive["Recursive Tree Traversal<br/>AddChildrenOfType()"]
    Check{"Child is<br/>IEnvironmentAsync?"}
    Add["Add to myEnvironments"]
    Create["CreateAgent(myEnvironments)"]
    Store["Store in myAgent"]
    
    Ready --> Search
    Search --> Recursive
    Recursive --> Check
    Check -->|Yes| Add
    Check -->|No| Recursive
    Add --> Recursive
    Recursive -->|Complete| Create
    Create --> Store
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:29-48](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:49-66]()

#### Training Loop in _Process()

The default `_Process()` implementation provides a simple phased training workflow:

```csharp
int trainingStepCounter = 100000;  // line 67
int testingStepCounter = 20000;    // line 68

public override void _Process(double delta)
{
    if (trainingStepCounter > 0)
    {
        myAgent.Step(true);  // Training mode
        trainingStepCounter -= 10;
        // ... logging
    }
    else if (testingStepCounter > 0)
    {
        myAgent.Step(false);  // Evaluation mode
        testingStepCounter -= 10;
    }
    else
    {
        Console.WriteLine("Training and testing complete");
        GetTree().Quit();  // Exit Godot
    }
}
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:67-88]()

**Training Phases:**
1. **Training Phase**: Calls `myAgent.Step(true)` for 100,000 steps (exploration enabled)
2. **Testing Phase**: Calls `myAgent.Step(false)` for 20,000 steps (greedy policy)
3. **Completion**: Exits the application

This pattern can be overridden in derived classes for custom training schedules.

#### Model Persistence

The training manager provides convenience methods for model saving and loading:

| Method | Signature | Description |
|--------|-----------|-------------|
| `SaveModel()` | `void SaveModel(string path)` | Saves the agent's neural network weights to disk |
| `LoadModel()` | `void LoadModel(string path)` | Loads pre-trained weights from disk |

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:20-27]()

---

## Integration Architecture

### Multi-Environment Training Flow

The following diagram illustrates how a Godot scene with multiple environment instances integrates with RLMatrix's training infrastructure:

```mermaid
graph TB
    subgraph "Godot Scene Tree"
        Scene["Scene Root"]
        TrainingMgr["TrainingManagerBaseDiscrete<br/>(User Implementation)<br/>Node"]
        Env1["Environment Instance 1<br/>GodotEnvironmentDiscrete<br/>Guid: xxx-1"]
        Env2["Environment Instance 2<br/>GodotEnvironmentDiscrete<br/>Guid: xxx-2"]
        EnvN["Environment Instance N<br/>GodotEnvironmentDiscrete<br/>Guid: xxx-N"]
    end
    
    subgraph "RLMatrix Training Infrastructure"
        RolloutAgent["LocalDiscreteRolloutAgent<br/>myAgent property"]
        ProxyAgent["LocalDiscretePPOAgent<br/>IDiscreteProxy<br/>Memory management"]
        PPOAgent["IDiscretePPOAgent<br/>DiscreteRecurrentPPOAgent<br/>Neural networks"]
    end
    
    subgraph "Per-Environment State"
        Memory1["RNN Memory State<br/>Guid: xxx-1"]
        Memory2["RNN Memory State<br/>Guid: xxx-2"]
        MemoryN["RNN Memory State<br/>Guid: xxx-N"]
    end
    
    Scene --> TrainingMgr
    Scene --> Env1
    Scene --> Env2
    Scene --> EnvN
    
    TrainingMgr -->|_Ready: discovers| Env1
    TrainingMgr -->|_Ready: discovers| Env2
    TrainingMgr -->|_Ready: discovers| EnvN
    TrainingMgr -->|_Ready: creates| RolloutAgent
    TrainingMgr -->|_Process: Step()| RolloutAgent
    
    RolloutAgent -->|manages| Env1
    RolloutAgent -->|manages| Env2
    RolloutAgent -->|manages| EnvN
    RolloutAgent -->|uses| ProxyAgent
    
    ProxyAgent -->|per-env memory| Memory1
    ProxyAgent -->|per-env memory| Memory2
    ProxyAgent -->|per-env memory| MemoryN
    ProxyAgent -->|delegates| PPOAgent
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153]()

### Proxy Agent and Memory Management

The `LocalDiscretePPOAgent<T>` (and its continuous counterpart) acts as a proxy layer between the rollout agent and the underlying PPO implementation. Its primary responsibilities include:

1. **Per-Environment RNN Memory Management**: Maintains a `Dictionary<Guid, (Tensor?, Tensor?)?>` to store recurrent state for each environment instance [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:19]()
2. **Batch Action Selection**: Coordinates batched neural network inference across multiple environments [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:96-131]()
3. **Memory Reset on Episode Completion**: Clears RNN memory when episodes terminate [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:62-68]()

**Memory Management for Recurrent Policies:**

```mermaid
sequenceDiagram
    participant Rollout as "LocalDiscreteRolloutAgent"
    participant Proxy as "LocalDiscretePPOAgent<br/>(memoriesStore)"
    participant PPO as "DiscreteRecurrentPPOAgent"
    
    Note over Proxy: memoriesStore: Dict<Guid, (Tensor?, Tensor?)?>
    
    Rollout->>Proxy: SelectActionsBatchAsync([<br/>  (guid1, state1),<br/>  (guid2, state2)<br/>])
    
    loop For each environment
        Proxy->>Proxy: Lookup memory for guid1
        alt Memory exists
            Note over Proxy: Use stored (h, c)
        else No memory
            Note over Proxy: Initialize as (null, null)
        end
    end
    
    Proxy->>PPO: SelectActionsRecurrent([<br/>  (state1, h1, c1),<br/>  (state2, h2, c2)<br/>])
    PPO-->>Proxy: [<br/>  (actions1, h1_new, c1_new),<br/>  (actions2, h2_new, c2_new)<br/>]
    
    loop For each environment
        Proxy->>Proxy: Store updated memory<br/>memoriesStore[guid] = (h_new, c_new)
    end
    
    Proxy-->>Rollout: Dict<Guid, actions>
    
    Note over Rollout: Episode completes for guid1
    Rollout->>Proxy: ResetStates([(guid1, done=true)])
    Proxy->>Proxy: memoriesStore[guid1] = (null, null)
```

Sources: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:98-131](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:57-74]()

When `useRnn` is false (standard feedforward policies), the proxy bypasses memory management and directly batches states for inference [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:120-131]().

---

## Usage Workflow

### Typical Implementation Steps

To implement RL training in Godot using RLMatrix.Godot:

**Step 1: Create Environment Class**

Extend `GodotEnvironmentDiscrete<TState>` and implement the abstract members:

```csharp
public partial class MyEnvironment : GodotEnvironmentDiscrete<float[]>
{
    public override List<List<Func<ValueTask>>> myHeads { get; set; }
    public override Func<ValueTask> resetProvider => Reset;
    public override Func<ValueTask<float[]>> observationProvider => GetObservations;
    public override Func<ValueTask<bool>> isDoneProvider => CheckDone;
    
    // Implement actual logic...
}
```

**Step 2: Create Training Manager Class**

Extend `TrainingManagerBaseDiscrete<T, TState>` and implement `CreateAgent()`:

```csharp
public partial class MyTrainingManager : TrainingManagerBaseDiscrete<MyEnvironment, float[]>
{
    protected override LocalDiscreteRolloutAgent<float[]> CreateAgent(
        List<IEnvironmentAsync<float[]>> environments)
    {
        var options = new PPOAgentOptions
        {
            BatchSize = 128,
            Gamma = 0.99f,
            // ... configure hyperparameters
        };
        
        return new LocalDiscreteRolloutAgent<float[]>(
            options,
            environments,
            myActionSizes,
            myStateSizes
        );
    }
}
```

**Step 3: Build Godot Scene**

Construct a scene hierarchy where the training manager is a sibling or parent to multiple environment instances:

```
Scene Root
├── MyTrainingManager (Node)
├── MyEnvironment1 (Node3D)
├── MyEnvironment2 (Node3D)
└── MyEnvironment3 (Node3D)
```

At runtime, the training manager will automatically discover all `MyEnvironment` instances and train across them in parallel.

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

---

## Advanced Features

### GAIL Integration Example

The training manager includes commented example code for integrating Generative Adversarial Imitation Learning (GAIL):

```csharp
// From lines 37-45 (commented out):
var recorder = new Recorder<TState>();
recorder.Load(pathToGAILDemo);
var mem = recorder.myMemory;
var gailOptions = new GAILOptions();
gailOptions.rewardFactor = 0.01f;
gailOptions.BatchSize = 128;
var myGAIL = new GAIL<TState>(mem, gailOptions);
```

This demonstrates loading expert demonstrations and creating a GAIL instance for reward augmentation during training. For complete GAIL documentation, see [GAIL (Generative Adversarial Imitation Learning)](#7).

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:37-45]()

### Assembly Resolution Handling

The training manager registers a custom assembly resolver to handle potential reflection and serialization issues when RLMatrix types are loaded in the Godot context:

```csharp
// Registered in _Ready(): line 31
AppDomain.CurrentDomain.AssemblyResolve += CurrentDomain_AssemblyResolve;

// Implementation: lines 95-106
System.Reflection.Assembly CurrentDomain_AssemblyResolve(object sender, ResolveEventArgs args)
{
    string assemblyName = new System.Reflection.AssemblyName(args.Name).Name;
    foreach (var assembly in AppDomain.CurrentDomain.GetAssemblies())
    {
        if (assembly.GetName().Name == assemblyName)
        {
            return assembly;
        }
    }
    return null;
}
```

This workaround may be necessary due to Godot's custom assembly loading behavior.

Sources: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:31](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:95-106]()

---

## State Type Support

The `GodotEnvironmentDiscrete<TState>` supports two state representations:

| State Type | Description | Initialization |
|------------|-------------|----------------|
| `float[]` | 1D observation vector | Probes observation length, stores as `int` [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:52-55]() |
| `float[,]` | 2D observation grid (e.g., for vision-based tasks) | Probes dimensions, stores as `(int, int)` [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:56-60]() |

The `stateSize` property uses `OneOf<int, (int, int)>` to represent either shape. This is automatically inferred during `Initialise()` by calling the user's `observationProvider` and inspecting the result type.

**State Size Inference:**

```mermaid
flowchart TD
    Init["Initialise() called"]
    Probe["Call observationProvider()"]
    Check{"typeof(TState)?"}
    Float1D["typeof(TState) == typeof(float[])"]
    Float2D["typeof(TState) == typeof(float[,])"]
    GetLen["stateSize = probeObs.Length"]
    GetDims["stateSize = (probeObs.GetLength(0),<br/>probeObs.GetLength(1))"]
    
    Init --> Probe
    Probe --> Check
    Check -->|float[]| Float1D
    Check -->|float[,]| Float2D
    Float1D --> GetLen
    Float2D --> GetDims
```

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:98]()

---

## Continuous Action Support

While the provided files focus on `GodotEnvironmentDiscrete<TState>` and `TrainingManagerBaseDiscrete<T, TState>`, the continuous action variants follow the same pattern:

- `GodotEnvironmentContinuous<TState>` would implement `IContinuousEnvironmentAsync<TState>`
- `TrainingManagerBaseContinuous<T, TState>` would manage `LocalContinuousRolloutAgent<TState>`

The continuous proxy agent (`LocalContinuousPPOAgent<T>`) provides identical memory management and batching capabilities for continuous action spaces [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:15-162]().

Sources: [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:15-162]()

---

## Summary

The **RLMatrix.Godot** package provides two key abstract base classes:

1. **`GodotEnvironmentDiscrete<TState>`**: Bridges Godot nodes to RLMatrix's `IEnvironmentAsync<TState>` interface, handling reward accumulation, state inference, and episode lifecycle.

2. **`TrainingManagerBaseDiscrete<T, TState>`**: Orchestrates multi-environment training by automatically discovering environment instances in the scene tree and managing a `LocalDiscreteRolloutAgent<TState>`.

These classes enable seamless integration between Godot's scene-based architecture and RLMatrix's parallel training infrastructure. The package handles the complexity of per-environment memory management for recurrent policies, batched action selection, and Godot lifecycle integration, allowing developers to focus on implementing domain-specific environment logic.

For a complete example implementation, see [BallBalance Example Walkthrough](#9.2).

Sources: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:1-102](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:1-113](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:1-154](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:1-162]()

---

# Page: BallBalance Example Walkthrough

# BallBalance Example Walkthrough

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/filesystem_cache8](examples/Godot/BallBalance/.godot/editor/filesystem_cache8)
- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt](examples/Godot/BallBalance/.godot/mono/metadata/ide_messaging_meta.txt)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll](examples/Godot/BallBalance/addons/godot-jolt/windows/~godot-jolt_windows-x64_editor.dll)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)

</details>



This document provides a comprehensive walkthrough of the BallBalance example project, which demonstrates RLMatrix integration with Godot Engine for continuous control tasks using PPO. The example showcases multi-environment parallel training, observation pooling, and physics integration.

For general information about Godot integration, see [RLMatrix.Godot Package](#9.1). For PPO algorithm details, see [PPO (Proximal Policy Optimization)](#5). For observation pooling concepts, see [Observation Pooling](#2.4).

---

## Example Overview

The BallBalance example trains an agent to balance a ball on a tilting platform using continuous control. The platform is a physics-based `RigidBody3D` that can rotate around two axes (X and Z), and the agent must learn to apply angular velocities to keep the ball from falling off.

**Key Features Demonstrated:**
- Continuous action space control with PPO
- Multi-environment parallel training (100 environments by default)
- Observation pooling with temporal windows (pooling rate = 10)
- Physics integration with Godot's RigidBody3D
- Ghost step pattern for efficient simulation
- Local and remote training support

**State Space:** 8 observations per timestep × pooling rate (default: 80 total observations)

**Action Space:** 2 continuous actions (angular velocity on X and Z axes), bounded [-1, 1]

**Reward Function:** +1 for keeping ball on platform, -1 if ball falls off

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:1-184](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

## Scene Structure

```mermaid
graph TB
    Scene["scene.tscn<br/>Main Scene Node"]
    TrainingMgr["BallBalanceTrainingManager<br/>Node<br/>poolingRate=10, timeScale=2.0"]
    Camera["Camera3D"]
    Light["DirectionalLight3D"]
    
    Env1["BallBalanceEnv (Instance 1)"]
    Env2["BallBalanceEnv (Instance 2)"]
    EnvN["BallBalanceEnv (Instance 100)"]
    
    Ball1["ball<br/>RigidBody3D"]
    Head1["head<br/>RigidBody3D<br/>mass=2000"]
    
    Ball2["ball<br/>RigidBody3D"]
    Head2["head<br/>RigidBody3D<br/>mass=2000"]
    
    Scene --> TrainingMgr
    Scene --> Camera
    Scene --> Light
    Scene --> Env1
    Scene --> Env2
    Scene -.-> EnvN
    
    Env1 --> Ball1
    Env1 --> Head1
    
    Env2 --> Ball2
    Env2 --> Head2
    
    style TrainingMgr fill:#f9f9f9
    style Env1 fill:#f0f0f0
    style Env2 fill:#f0f0f0
    style EnvN fill:#f0f0f0
```

The scene contains 100 instances of `BallBalanceEnv`, each positioned in a grid layout with 6.6 unit spacing. The `BallBalanceTrainingManager` node collects all environment instances and coordinates training.

Sources: [examples/Godot/BallBalance/scene.tscn:1-1908]()

---

## BallBalanceEnv Implementation

### Class Structure and Interface

```mermaid
classDiagram
    class IContinuousEnvironmentAsync {
        <<interface>>
        +StateSize OneOf~int, (int, int)~
        +DiscreteActionSize int[]
        +ContinuousActionBounds (float min, float max)[]
        +GetCurrentState() Task~float[]~
        +Reset() Task
        +Step(int[], float[]) Task~(float, bool)~
    }
    
    class BallBalanceEnv {
        +Ball RigidBody3D
        +Head RigidBody3D
        +HeadRadius float
        -poolingRate int
        -poolingHelper RLMatrixPoolingHelper
        -stepsSoft int
        -stepsHard int
        -isDone bool
        +Initialize(int poolingRate)
        +GhostStep()
        -GetObservations() float[]
        -ApplyActions(float[])
        -CalculateReward() float
        -IsDone() bool
        -ResetEnvironment()
    }
    
    class RLMatrixPoolingHelper {
        -poolingRate int
        -observationBuffer Queue~float[]~
        -lastAction float[]
        -accumulatedReward float
        +HasAction bool
        +SetAction(float[])
        +GetLastAction() float[]
        +CollectObservation(float)
        +GetPooledObservations() float[]
        +GetAndResetAccumulatedReward() float
        +HardReset(Func~float[]~)
    }
    
    IContinuousEnvironmentAsync <|.. BallBalanceEnv
    BallBalanceEnv --> RLMatrixPoolingHelper
```

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:7-183](), [src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()

### Physics Components

The environment uses two Godot `RigidBody3D` components:

| Component | Type | Properties | Role |
|-----------|------|------------|------|
| `Head` | RigidBody3D | mass=2000, axis_lock_angular_x=false, freeze_mode=1 | The tilting platform controlled by agent |
| `Ball` | RigidBody3D | can_sleep=false, continuous_cd=true | The object to balance on platform |

The `Head` is a heavy rigid body with angular locking disabled on X/Z axes, allowing rotation in response to applied torques. The `Ball` is prevented from sleeping to ensure continuous physics simulation.

Sources: [examples/Godot/BallBalance/scene.tscn:18-31](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:9-11]()

### Observation Space

**8 observations per timestep (pooled over 10 timesteps = 80 total):**

```mermaid
graph LR
    subgraph "Single Timestep Observations (8)"
        HeadRotX["Head.Rotation.X<br/>Platform tilt X"]
        HeadRotZ["Head.Rotation.Z<br/>Platform tilt Z"]
        BallOffX["Ball offset X / HeadRadius<br/>Normalized position X"]
        BallOffY["Ball offset Y / HeadRadius<br/>Normalized height"]
        BallOffZ["Ball offset Z / HeadRadius<br/>Normalized position Z"]
        BallVelX["Ball.LinearVelocity.X / 10<br/>Normalized velocity X"]
        BallVelY["Ball.LinearVelocity.Y / 10<br/>Normalized velocity Y"]
        BallVelZ["Ball.LinearVelocity.Z / 10<br/>Normalized velocity Z"]
    end
    
    subgraph "Pooled Observations (80)"
        Pool["Concatenated over<br/>pooling window<br/>(t-9, t-8, ..., t)"]
    end
    
    HeadRotX -.-> Pool
    HeadRotZ -.-> Pool
    BallOffX -.-> Pool
    BallOffY -.-> Pool
    BallOffZ -.-> Pool
    BallVelX -.-> Pool
    BallVelY -.-> Pool
    BallVelZ -.-> Pool
```

The `GetObservations()` method [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:121-134]() returns an 8-element float array. These observations are collected by `RLMatrixPoolingHelper` and concatenated into an 80-element vector representing the past 10 timesteps.

Ball offset is computed relative to the platform center: `Ball.GlobalPosition - Head.GlobalPosition`, then normalized by `HeadRadius` (5.0 units).

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:38-39](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:121-134](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:147]()

### Action Space

**2 continuous actions, each bounded [-1, 1]:**

```mermaid
graph LR
    Action0["actions[0]<br/>X-axis angular velocity"]
    Action1["actions[1]<br/>Z-axis angular velocity"]
    
    AngVel["angularVelocity = Vector3(<br/>actions[0] * modifier * MaxAngularVelocity,<br/>0,<br/>actions[1] * modifier * MaxAngularVelocity<br/>)"]
    
    HeadAngVel["Head.AngularVelocity = angularVelocity"]
    
    Action0 --> AngVel
    Action1 --> AngVel
    AngVel --> HeadAngVel
```

Actions are scaled by `modifier` (0.2) and `MaxAngularVelocity` (3.0), giving a final range of [-0.6, 0.6] radians/second on each axis.

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:26-30](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:136-145]()

### Reward Function and Episode Termination

**Reward Calculation:**

```mermaid
graph TD
    CheckBall["Check ball position<br/>relative to platform"]
    
    FallCheck{"Ball fell?<br/>Y < -2 OR<br/>|X| > HeadRadius OR<br/>|Z| > HeadRadius"}
    
    RewardNeg["Return -1.0<br/>(penalty)"]
    RewardPos["Return +1.0<br/>(reward)"]
    
    CheckBall --> FallCheck
    FallCheck -->|Yes| RewardNeg
    FallCheck -->|No| RewardPos
```

The agent receives +1 reward for each timestep the ball remains on the platform, and -1 if the ball falls off (Y position below -2, or X/Z position exceeds `HeadRadius`).

**Episode Termination:**

Two types of episode boundaries:
- **Hard Done:** Episode reaches `maxStepsHard` (5000 / poolingRate = 500 agent steps) OR ball falls off
- **Soft Done:** Episode reaches `maxStepsSoft` (1000 / poolingRate = 100 agent steps)

Hard resets trigger full environment reset with `ResetEnvironment()` and pooling helper hard reset. Soft resets only reset the step counter, allowing continued training with current state.

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:149-163](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:18-22](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:104-106]()

### Environment Reset

The `ResetEnvironment()` method [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:165-183]() performs:

1. Randomize platform tilt: `[-10°, +10°]` on X and Z axes
2. Zero out platform angular velocity
3. Zero out ball velocities (linear and angular)
4. Spawn ball at random position within 15% of platform radius, at 30% height above platform

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:165-183]()

---

## Observation Pooling with RLMatrixPoolingHelper

### Architecture

```mermaid
sequenceDiagram
    participant Env as BallBalanceEnv
    participant Helper as RLMatrixPoolingHelper
    participant Buffer as Queue~float[]~
    participant Agent as Training Agent
    
    Note over Env,Agent: Initialization
    Env->>Helper: Initialize(poolingRate=10, actionSize=2, getObservationFunc)
    Helper->>Buffer: Create Queue with capacity 10
    Helper->>Helper: InitializeObservations()
    loop poolingRate times
        Helper->>Env: getObservationFunc()
        Env-->>Helper: float[8] observations
        Helper->>Buffer: Enqueue(observations)
    end
    
    Note over Env,Agent: Training Loop (Ghost Steps)
    loop poolingRate-1 times
        Env->>Env: GhostStep()
        Env->>Helper: GetLastAction()
        Helper-->>Env: float[2] cached actions
        Env->>Env: ApplyActions(actions)
        Env->>Env: CalculateReward()
        Env->>Helper: CollectObservation(reward)
        Helper->>Buffer: Dequeue oldest
        Helper->>Buffer: Enqueue new observation
        Helper->>Helper: accumulatedReward += reward
    end
    
    Note over Env,Agent: Training Loop (Real Step)
    Agent->>Env: GetCurrentState()
    Env->>Helper: GetPooledObservations()
    Helper->>Buffer: Concatenate all 10 observations
    Helper-->>Env: float[80] pooled state
    Env-->>Agent: float[80]
    Agent->>Agent: Neural network forward pass
    Agent->>Env: Step([], continuousActions)
    Env->>Helper: SetAction(continuousActions)
    Env->>Env: ApplyActions(continuousActions)
    Env->>Env: CalculateReward()
    Env->>Helper: CollectObservation(reward)
    Helper->>Buffer: Dequeue oldest
    Helper->>Buffer: Enqueue new observation
    Helper->>Helper: accumulatedReward += reward
    Env->>Helper: GetAndResetAccumulatedReward()
    Helper-->>Env: Sum of 10 timesteps
    Helper->>Helper: accumulatedReward = 0
    Env-->>Agent: (totalReward, isDone)
```

### Implementation Details

The `RLMatrixPoolingHelper` class [src/RLMatrix.Toolkit/AdditionalFiles.cs:12-95]() manages:

| Field | Type | Purpose |
|-------|------|---------|
| `poolingRate` | int | Number of observations to pool (10) |
| `observationBuffer` | Queue\<float[]\> | FIFO buffer of observations |
| `lastAction` | float[] | Cached action for ghost steps |
| `accumulatedReward` | float | Sum of rewards across pooling window |
| `HasAction` | bool | Whether an action has been set |

**Key Methods:**

- `CollectObservation(float reward)` [src/RLMatrix.Toolkit/AdditionalFiles.cs:48-57](): Calls `getObservationFunc()`, dequeues oldest observation if buffer full, enqueues new observation, accumulates reward
- `GetPooledObservations()` [src/RLMatrix.Toolkit/AdditionalFiles.cs:58-68](): Concatenates all observations in buffer into flat array
- `GetAndResetAccumulatedReward()` [src/RLMatrix.Toolkit/AdditionalFiles.cs:69-74](): Returns accumulated reward sum and resets to 0
- `SetAction(float[])` [src/RLMatrix.Toolkit/AdditionalFiles.cs:39-43](): Caches action for ghost steps
- `HardReset(Func<float[]>)` [src/RLMatrix.Toolkit/AdditionalFiles.cs:82-94](): Clears buffer, refills with fresh observations after environment reset

Sources: [src/RLMatrix.Toolkit/AdditionalFiles.cs:12-95](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-51]()

---

## BallBalanceTrainingManager

### Multi-Environment Setup

```mermaid
graph TB
    subgraph "BallBalanceTrainingManager"
        Ready["_Ready()<br/>Initialization"]
        FindEnvs["GetAllChildrenOfType~BallBalanceEnv~"]
        InitEnvs["InitializeEnvironments()<br/>Call env.Initialize(poolingRate) on each"]
        InitAgent["InitializeAgent()<br/>Create LocalContinuousRolloutAgent"]
        Process["_Process(delta)<br/>Called every frame"]
    end
    
    subgraph "100 BallBalanceEnv Instances"
        Env1["BallBalanceEnv 1"]
        Env2["BallBalanceEnv 2"]
        EnvN["BallBalanceEnv 100"]
    end
    
    subgraph "Training Agent"
        Agent["LocalContinuousRolloutAgent<br/>or<br/>RemoteContinuousRolloutAgent"]
        PPOOpts["PPOAgentOptions<br/>batchSize=64<br/>memorySize=10000<br/>gamma=0.99<br/>lr=1e-3"]
    end
    
    Ready --> FindEnvs
    FindEnvs --> Env1
    FindEnvs --> Env2
    FindEnvs --> EnvN
    FindEnvs --> InitEnvs
    InitEnvs --> InitAgent
    InitAgent --> PPOOpts
    InitAgent --> Agent
    Agent --> Env1
    Agent --> Env2
    Agent --> EnvN
    Process --> Agent
```

The training manager [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:11-157]() coordinates all environments:

1. **`_Ready()`** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:43-61](): Called by Godot on scene load
   - Sets `Engine.TimeScale` to accelerate simulation
   - Finds all `BallBalanceEnv` child nodes recursively
   - Calls `InitializeEnvironments()` to prepare each environment
   - Calls `InitializeAgent()` asynchronously

2. **`InitializeEnvironments()`** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:82-88](): Calls `env.Initialize(poolingRate)` on each environment instance

3. **`InitializeAgent()`** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:90-102](): Creates the rollout agent (local or remote) with PPO configuration

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:43-102]()

### Local vs Remote Training

The training manager supports both modes by commenting/uncommenting lines:

**Local Mode (Default):**
```
private LocalContinuousRolloutAgent<float[]> myAgent;
...
myAgent = new LocalContinuousRolloutAgent<float[]>(optsppo, myEnvs);
```

**Remote Mode:**
```
private RemoteContinuousRolloutAgent<float[]> myAgent;
...
myAgent = new RemoteContinuousRolloutAgent<float[]>("http://127.0.0.1:5006/rlmatrixhub", optsppo, myEnvs);
```

In remote mode, the environments run locally but the neural network, experience replay, and optimization occur on a remote server. See [Distributed Training](#4.2) for details on remote setup.

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:34-38](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:90-102]()

### PPO Configuration

The training manager instantiates `PPOAgentOptions` [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:17-32]():

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `batchSize` | 64 | Minibatch size for optimization |
| `memorySize` | 10000 | Experience replay buffer capacity |
| `gamma` | 0.99 | Discount factor for future rewards |
| `gaeLambda` | 0.95 | GAE λ for advantage estimation |
| `lr` | 1e-3 | Learning rate |
| `width` | 128 | Hidden layer width |
| `depth` | 2 | Number of hidden layers |
| `clipEpsilon` | 0.2 | PPO clipping parameter |
| `vClipRange` | 0.2 | Value function clipping range |
| `cValue` | 0.5 | Value loss coefficient |
| `ppoEpochs` | 10 | Optimization epochs per batch |
| `clipGradNorm` | 0.5 | Gradient clipping threshold |
| `entropyCoefficient` | 0.0005 | Entropy bonus coefficient |
| `useRNN` | false | Disable recurrent networks |

For detailed parameter descriptions, see [PPO Configuration (PPOAgentOptions)](#5.2).

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:17-32]()

### Step Scheduling with Ghost Steps

```mermaid
sequenceDiagram
    participant Godot as Godot _Process
    participant Manager as BallBalanceTrainingManager
    participant Envs as 100 BallBalanceEnv
    participant Agent as LocalContinuousRolloutAgent
    
    Note over Godot,Agent: Frame 0 (stepCounter % poolingRate == 0)
    Godot->>Manager: _Process(delta)
    Manager->>Manager: accumulatedTime += delta
    Manager->>Manager: Check if accumulatedTime >= stepInterval
    Manager->>Manager: stepCounter % poolingRate == 0
    Manager->>Manager: Pause: Engine.TimeScale = 0
    Manager->>Agent: StepSync(blocking=true)
    Agent->>Envs: GetCurrentState() on all envs
    Envs-->>Agent: Pooled observations
    Agent->>Agent: Batch forward pass
    Agent->>Envs: Step(actions) on all envs
    Envs->>Envs: ApplyActions(), CalculateReward()
    Envs->>Envs: poolingHelper.SetAction(actions)
    Envs-->>Agent: (rewards, dones)
    Manager->>Manager: Resume: Engine.TimeScale = cacheScale
    Manager->>Manager: stepCounter++
    
    Note over Godot,Agent: Frames 1-8 (Ghost Steps)
    loop poolingRate-1 times
        Godot->>Manager: _Process(delta)
        Manager->>Manager: accumulatedTime += delta
        Manager->>Manager: Check if accumulatedTime >= stepInterval
        Manager->>Manager: stepCounter % poolingRate != 0
        Manager->>Envs: GhostStep() on all envs
        Envs->>Envs: Get cached actions
        Envs->>Envs: ApplyActions(), CalculateReward()
        Envs->>Envs: poolingHelper.CollectObservation()
        Manager->>Manager: stepCounter++
    end
    
    Note over Godot,Agent: Frame 9 (Real Step Again)
    Manager->>Manager: stepCounter % poolingRate == 0
    Manager->>Manager: Cycle repeats...
```

The `_Process(double delta)` method [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:104-134]() implements time accumulation and step scheduling:

1. Accumulates delta time until `stepInterval / Engine.TimeScale` is reached (0.02 / 2.0 = 0.01 seconds)
2. Checks `stepCounter % poolingRate`:
   - If `poolingRate - 1` (9th step): Pause physics, call `myAgent.StepSync(true)` for agent decision, resume physics
   - Otherwise: Call `GhostStep()` on all environments to replay cached actions

This pattern allows the agent to make decisions every 10 simulation steps while physics runs continuously at the target rate.

Sources: [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:104-156](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:108-119]()

---

## Running the Example

### Prerequisites

1. Godot Engine 4.3 (Mono/.NET build)
2. RLMatrix and RLMatrix.Godot packages referenced in project
3. Godot-Jolt physics addon (included in `addons/godot-jolt/`)

### Setup

1. Open project in Godot: `examples/Godot/BallBalance/project.godot`
2. Configure training parameters in `scene.tscn` node properties:
   - `poolingRate`: Temporal window size (default: 10)
   - `timeScale`: Physics simulation speed multiplier (default: 2.0)
   - `stepInterval`: Time between agent decisions in seconds (default: 0.02)

### Local Training

With local mode configured [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:34-35]():

1. Press F5 or click Run in Godot
2. Training begins automatically in `_Ready()`
3. Monitor console output for training progress
4. Physics simulation runs at `timeScale * Engine.PhysicsFPS`

### Remote Training

1. Start RLMatrix.Server (see [Distributed Training](#4.2))
2. Uncomment remote agent lines [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:37-38]()
3. Comment out local agent lines [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:34-35]()
4. Update server URL if needed [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:98]()
5. Press F5 to run

### Expected Behavior

- **Initial Episodes:** Ball falls off quickly, negative rewards dominate
- **After ~1000 Episodes:** Agent learns basic balancing, episodes last longer
- **Convergence:** Agent consistently keeps ball balanced for maximum episode length

The 100 parallel environments enable sample-efficient learning, with the agent observing diverse scenarios simultaneously.

Sources: [examples/Godot/BallBalance/project.godot:1-38](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:1-157]()

---

# Page: Examples and Tutorials

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RLMatrix.sln](RLMatrix.sln)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)

</details>



This document provides an overview of the example projects included in the RLMatrix repository. These examples demonstrate various features and use cases of the framework, from basic single-environment training to distributed multi-environment systems and game engine integration. Each example is designed to illustrate specific capabilities and serve as a starting point for implementing your own reinforcement learning solutions.

**Note**: The examples in the main repository are periodically updated. For the most current and comprehensive examples, refer to the [CartPoleForTesting repository](https://github.com/asieradzk/CartPoleForTesting) referenced in [README.md:21]().

For detailed walkthroughs of specific examples, see:
- **CartPole Example**: [Page 10.1](#10.1)
- **Networked Training Example**: [Page 10.2](#10.2)
- **BallBalance Godot Example**: [Page 9.2](#9.2)

For information about setting up your own environments, see [Environment Development](#3). For training configuration details, see [Training Modes](#4).

## Example Projects Overview

The repository contains several example projects organized by complexity and feature demonstration. All examples are located in the `examples/` directory, as defined in [RLMatrix.sln:10]().

### Available Examples

| Example | Algorithm(s) | Features Demonstrated | Project Path |
|---------|-------------|----------------------|--------------|
| **CartPole-v1** | PPO, DQN | Basic discrete action space, single environment training, source generator usage | `examples/CartPole-v1/` |
| **LunarLander** | PPO, DQN | Continuous action spaces, multi-dimensional observations | `examples/LunarLander/` |
| **BallBalance** (Godot) | PPO | Game engine integration, multi-environment parallelization, observation pooling, continuous actions | `examples/Godot/BallBalance/` |
| **CartPole-v1-Server** | PPO, DQN | Server-side distributed training, remote agent management | `examples/Networked/CartPole-v1-Server/` |
| **CartPole-v1-Client** | N/A | Remote environment hosting, SignalR communication | `examples/Networked/CartPole-v1-Client/` |

**Sources**: [RLMatrix.sln:12-38](), [README.md:21]()

## Example Project Architecture

The following diagram illustrates how example projects are structured within the solution and their dependencies on core RLMatrix packages:

```mermaid
graph TB
    subgraph "Core Packages"
        RLMatrix["RLMatrix"]
        Toolkit["RLMatrix.Toolkit"]
        Common["RLMatrix.Common"]
        Server["RLMatrix.Server"]
        Remote["RLMatrix.Remote"]
        CommonRemote["RLMatrix.Common.Remote"]
        Godot["RLMatrix.Godot"]
    end
    
    subgraph "Example Projects"
        subgraph "Basic Examples"
            CartPole["CartPole-v1<br/>examples/CartPole-v1/"]
            LunarLander["LunarLander<br/>examples/LunarLander/"]
        end
        
        subgraph "Godot Examples"
            BallBalance["BallBalance<br/>examples/Godot/BallBalance/"]
        end
        
        subgraph "Networked Examples"
            CPServer["CartPole-v1-Server<br/>examples/Networked/CartPole-v1-Server/"]
            CPClient["CartPole-v1-Client<br/>examples/Networked/CartPole-v1-Client/"]
        end
    end
    
    CartPole --> RLMatrix
    CartPole --> Toolkit
    CartPole --> Common
    
    LunarLander --> RLMatrix
    LunarLander --> Toolkit
    LunarLander --> Common
    
    BallBalance --> Godot
    BallBalance --> RLMatrix
    BallBalance --> Toolkit
    
    CPServer --> Server
    CPServer --> RLMatrix
    
    CPClient --> CommonRemote
    CPClient --> Common
    
    Godot --> RLMatrix
    Server --> RLMatrix
    CommonRemote --> Common
```

**Sources**: [RLMatrix.sln:6-42]()

## Feature Coverage Matrix

Each example demonstrates a subset of RLMatrix capabilities. Use this matrix to select examples based on the features you need to learn:

| Feature | CartPole-v1 | LunarLander | BallBalance | Networked |
|---------|------------|-------------|-------------|-----------|
| **Discrete Actions** | ✓ | ✓ | - | ✓ |
| **Continuous Actions** | - | ✓ | ✓ | - |
| **PPO Algorithm** | ✓ | ✓ | ✓ | ✓ |
| **DQN Algorithm** | ✓ | ✓ | - | ✓ |
| **Source Generator** | ✓ | ✓ | ✓ | ✓ |
| **Multi-Environment** | - | - | ✓ | ✓ |
| **Observation Pooling** | - | - | ✓ | - |
| **Game Engine Integration** | - | - | ✓ | - |
| **Distributed Training** | - | - | - | ✓ |
| **SignalR Communication** | - | - | - | ✓ |
| **Dashboard Monitoring** | ✓ | ✓ | ✓ | ✓ |

## Learning Path Recommendations

The following diagram suggests a learning progression through the examples based on complexity and prerequisite knowledge:

```mermaid
graph LR
    Start["Start Here"]
    
    CP["CartPole-v1<br/>Discrete Actions<br/>Basic Training"]
    LL["LunarLander<br/>Continuous Actions<br/>Complex State"]
    BB["BallBalance<br/>Game Engine<br/>Multi-Environment"]
    Net["Networked Examples<br/>Distributed Training<br/>Remote Agents"]
    
    Start --> CP
    CP --> LL
    CP --> Net
    LL --> BB
    BB --> Net
    
    style Start fill:#f9f9f9
```

### Beginner: CartPole-v1

Start with the CartPole-v1 example to understand:
- Basic environment interface implementation
- RLMatrix.Toolkit source generator attributes
- Agent initialization and training loops
- Discrete action spaces
- Episode management

Detailed walkthrough: [Page 10.1](#10.1)

### Intermediate: LunarLander

Progress to LunarLander to explore:
- Continuous action spaces
- Multi-dimensional observation vectors
- More complex reward engineering
- Algorithm selection (PPO vs DQN)

### Intermediate: Networked Training

Learn distributed training with the CartPole-v1-Server and CartPole-v1-Client examples:
- Server setup and configuration
- Remote agent initialization
- SignalR communication patterns
- Scaling across multiple machines

Detailed walkthrough: [Page 10.2](#10.2)

### Advanced: BallBalance (Godot)

Explore game engine integration with the BallBalance example:
- Godot 4.3 integration via RLMatrix.Godot
- Multi-environment parallelization (100 environments)
- Observation pooling for temporal awareness
- Physics-based continuous control
- 3D scene management

Detailed walkthrough: [Page 9.2](#9.2)

**Sources**: [RLMatrix.sln:12-38]()

## Example Project Dependencies

The following diagram maps each example to the RLMatrix packages it requires, helping you understand what packages to reference when building similar projects:

```mermaid
graph TB
    subgraph "Basic Local Training"
        CP["CartPole-v1"]
        LL["LunarLander"]
    end
    
    subgraph "Godot Integration"
        BB["BallBalance"]
    end
    
    subgraph "Distributed Training"
        CPS["CartPole-v1-Server"]
        CPC["CartPole-v1-Client"]
    end
    
    subgraph "Core Dependencies"
        RLM["RLMatrix<br/>PPO, DQN algorithms"]
        Toolkit["RLMatrix.Toolkit<br/>Source generation"]
        Common["RLMatrix.Common<br/>Shared types"]
    end
    
    subgraph "Specialized Dependencies"
        GodotLib["RLMatrix.Godot<br/>Godot integration"]
        Server["RLMatrix.Server<br/>SignalR hub"]
        Remote["RLMatrix.Common.Remote<br/>Remote client"]
    end
    
    CP --> RLM
    CP --> Toolkit
    CP --> Common
    
    LL --> RLM
    LL --> Toolkit
    LL --> Common
    
    BB --> GodotLib
    BB --> RLM
    BB --> Toolkit
    
    CPS --> Server
    CPS --> RLM
    
    CPC --> Remote
    CPC --> Common
    
    GodotLib --> RLM
    Server --> RLM
```

**Sources**: [RLMatrix.sln:6-42]()

## Common Example Patterns

### Environment Creation Pattern

Most examples follow a consistent pattern for environment creation using the RLMatrix.Toolkit source generator. The typical structure involves:

1. **Partial class declaration** with `RLMatrixEnvironment` attribute
2. **Observation methods** with `RLMatrixObservation` attribute
3. **Action methods** with `RLMatrixAction` attribute
4. **Reward methods** with `RLMatrixReward` attribute
5. **Done condition methods** with `RLMatrixDone` attribute
6. **Reset methods** with `RLMatrixReset` attribute

The source generator automatically implements the `IEnvironmentAsync` or `IContinuousEnvironmentAsync` interface based on the action method signatures.

For detailed information on using the source generator, see [Using the Source Generator](#3.1).

### Agent Initialization Pattern

Examples demonstrate two primary agent types:

**Local Training**:
- `LocalDiscreteRolloutAgent` for discrete action spaces
- `LocalContinuousRolloutAgent` for continuous action spaces
- Agents wrap `LocalDiscretePPOAgent` or `LocalContinuousPPOAgent`

**Remote Training**:
- `RemoteDiscreteRolloutAgent` for remote discrete environments
- `RemoteContinuousRolloutAgent` for remote continuous environments
- Communication via SignalR to server-hosted agents

For training mode details, see [Training Modes](#4).

### Training Loop Pattern

All examples follow a consistent training loop structure:

```
1. Initialize environment(s)
2. Create agent with configuration options
3. Loop until convergence:
   a. Call agent.Step()
   b. Optionally monitor metrics
   c. Optionally save checkpoints
4. Evaluate trained agent
```

**Sources**: [RLMatrix.sln:10-38](), [README.md:17-21]()

## Transition Data Flow

The following diagram illustrates how training data flows from environments through the RL pipeline in the example projects, bridging the conceptual model to actual code entities:

```mermaid
sequenceDiagram
    participant Env as "IEnvironmentAsync<br/>or IContinuousEnvironmentAsync"
    participant Rollout as "LocalDiscreteRolloutAgent<br/>or LocalContinuousRolloutAgent"
    participant Agent as "LocalDiscretePPOAgent<br/>or IDiscretePPOAgent"
    participant Memory as "IMemory<T><br/>TransitionInMemory"
    participant Optimizer as "PPOOptimize<br/>or QOptimize"
    
    Note over Env,Rollout: Episode Collection
    Rollout->>Env: GetCurrentState()
    Env-->>Rollout: state
    Rollout->>Agent: GetActions(states)
    Agent-->>Rollout: actions
    Rollout->>Env: Step(actions)
    Env-->>Rollout: rewards, isDone
    
    Note over Rollout,Memory: Transition Storage
    Rollout->>Rollout: Create TransitionInMemory
    Rollout->>Memory: Add(transitions)
    
    Note over Memory,Optimizer: Training Phase
    Agent->>Memory: GetBatch()
    Memory-->>Agent: batch of transitions
    Agent->>Optimizer: Optimize(batch)
    Optimizer->>Optimizer: Compute loss
    Optimizer->>Optimizer: Backpropagate
    Optimizer-->>Agent: Updated networks
```

This data flow appears in all examples with variations based on whether training is local or remote. The `TransitionInMemory<TState>` class defined in [src/RLMatrix/Agents/Common/Transition.cs:17-81]() is the core data structure representing state transitions.

**Sources**: [src/RLMatrix/Agents/Common/Transition.cs:11-144]()

## Running the Examples

Each example project is a standalone executable. To run an example:

1. **Install prerequisites**:
   - .NET SDK 6.0 or later
   - For BallBalance: Godot 4.3
   - For GPU acceleration: CUDA-compatible GPU and drivers

2. **Build the solution**:
   ```
   dotnet build RLMatrix.sln
   ```

3. **Run the example**:
   ```
   cd examples/[ExampleName]
   dotnet run
   ```

4. **For networked examples**:
   - Start server first: `cd examples/Networked/CartPole-v1-Server && dotnet run`
   - Start client(s): `cd examples/Networked/CartPole-v1-Client && dotnet run`

5. **For Godot examples**:
   - Open the project in Godot 4.3
   - Build the C# solution from Godot's Build menu
   - Run the scene

**Sources**: [RLMatrix.sln:1-173](), [README.md:17-21]()

## Configuration and Customization

Each example includes configuration options that can be modified:

### Algorithm Options

Examples use `PPOAgentOptions` or `DQNAgentOptions` to configure training:
- Batch size, memory size
- Learning rates and schedules
- Discount factors (gamma)
- Exploration parameters (epsilon for DQN)
- Network architecture parameters

See [PPO Configuration](#5.2) and [DQN Configuration](#6.2) for detailed parameter documentation.

### Environment Parameters

Examples typically expose environment-specific parameters:
- Episode length limits
- Observation pooling rates
- Reward scaling factors
- Reset conditions

### Multi-Environment Settings

Examples using multiple environments (BallBalance, Networked) configure:
- Number of parallel environments
- Environment distribution strategy
- Synchronization settings

**Sources**: [RLMatrix.sln:10-38]()

## Additional Resources

For more examples and community-contributed projects:
- **Official Testing Repository**: https://github.com/asieradzk/CartPoleForTesting (referenced in [README.md:21]())
- **Discord Community**: https://discord.gg/ppgr44rBHn (referenced in [README.md:13]())
- **Official Documentation**: https://www.rlmatrix.net/beginner/gettingstarted/ (referenced in [README.md:19]())

For implementation guides on specific features demonstrated in these examples:
- **Source Generation**: [Page 3.1](#3.1)
- **Manual Environment Implementation**: [Page 3.2](#3.2)
- **Local Training**: [Page 4.1](#4.1)
- **Distributed Training**: [Page 4.2](#4.2)
- **Godot Integration**: [Page 9](#9)
- **Dashboard Monitoring**: [Page 8](#8)

**Sources**: [README.md:11-22]()

---

# Page: CartPole Example

# CartPole Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This document provides a comprehensive guide to implementing and training the classic CartPole reinforcement learning environment using RLMatrix. It covers environment implementation, agent configuration for both PPO and DQN algorithms, training procedures, and evaluation techniques. The CartPole example serves as an introductory demonstration of RLMatrix's core functionality for discrete action spaces.

For continuous action spaces or mixed action configurations, see [Action Spaces](#3.3). For distributed training with CartPole, see [Networked Training Example](#10.2). For advanced multi-environment parallelization concepts, see [Multi-Environment Parallelization](#4.3).

---

## CartPole Problem Overview

CartPole is a classic control problem where an agent must balance a pole attached to a cart by applying left or right forces. The environment terminates when the pole falls beyond a certain angle or the cart moves outside the track boundaries.

**State Space**: 4-dimensional continuous vector
- Cart position
- Cart velocity  
- Pole angle
- Pole angular velocity

**Action Space**: 2 discrete actions
- 0: Push left
- 1: Push right

**Reward Structure**: +1 for each timestep the pole remains balanced

**Episode Termination**:
- Pole angle exceeds ±12 degrees
- Cart position exceeds ±2.4 units
- Episode length reaches maximum steps (typically 200-500)

Sources: [README.md:17-21]()

---

## CartPole Environment State Flow

```mermaid
stateDiagram-v2
    [*] --> Initialized: "RLInit() called"
    Initialized --> GetState: "GetCurrentState()"
    GetState --> Action: "Return float[4] state"
    Action --> Step: "Step(action) called"
    Step --> UpdatePhysics: "Apply force, integrate"
    UpdatePhysics --> CheckDone: "Check termination conditions"
    CheckDone --> GetState: "isDone = false"
    CheckDone --> Reset: "isDone = true"
    Reset --> Initialized: "Reset environment"
```

Sources: [README.md:38-89]()

---

## Environment Implementation

### Manual Implementation Approach

For CartPole, you implement the `IEnvironmentAsync<TState>` interface where `TState` is `float[]` (4 elements).

**Required Interface Methods**:

| Method | Description | Returns |
|--------|-------------|---------|
| `RLInit()` | Initialize environment, set `stateSize` and `actionSize` | `Task` |
| `GetCurrentState()` | Return current 4D observation vector | `Task<float[]>` |
| `Step(int[] actions)` | Execute action, update physics, return (reward, isDone) | `Task<(float, bool)>` |
| `Reset()` | Reset environment to initial state | `Task` |

**Key Properties**:
```
stateSize: OneOf<int, (int, int)> = 4  // 1D state vector
actionSize: int = 2                     // Discrete action count
```

**Implementation Pattern**:

```csharp
public class CartPoleEnv : IEnvironmentAsync<float[]>
{
    public OneOf<int, (int, int)> stateSize { get; set; }
    public int actionSize { get; set; }
    
    private float[] currentState;
    private float cartPosition, cartVelocity;
    private float poleAngle, poleAngularVelocity;
    
    public async Task RLInit()
    {
        stateSize = 4;
        actionSize = 2;
        currentState = new float[4];
        Reset();
    }
    
    public async Task<float[]> GetCurrentState()
    {
        currentState[0] = cartPosition;
        currentState[1] = cartVelocity;
        currentState[2] = poleAngle;
        currentState[3] = poleAngularVelocity;
        return currentState;
    }
    
    public async Task<(float reward, bool isDone)> Step(int[] actions)
    {
        int action = actions[0]; // 0=left, 1=right
        float force = (action == 1) ? 1.0f : -1.0f;
        
        // Physics integration (simplified)
        // ... update cartPosition, cartVelocity, poleAngle, poleAngularVelocity
        
        bool terminated = 
            Math.Abs(poleAngle) > 0.2095 ||  // ~12 degrees
            Math.Abs(cartPosition) > 2.4;
        
        float reward = terminated ? 0f : 1f;
        
        if (terminated) await Reset();
        
        return (reward, terminated);
    }
    
    public async Task Reset()
    {
        cartPosition = Random.Shared.NextSingle() * 0.1f - 0.05f;
        cartVelocity = Random.Shared.NextSingle() * 0.1f - 0.05f;
        poleAngle = Random.Shared.NextSingle() * 0.1f - 0.05f;
        poleAngularVelocity = Random.Shared.NextSingle() * 0.1f - 0.05f;
    }
}
```

**Note**: The actual physics calculations should implement the standard CartPole dynamics using Euler integration with appropriate timestep and constants (gravity, cart mass, pole mass, pole length).

Sources: [README.md:38-89](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:10-43]()

### Source Generator Approach

Alternatively, use the `RLMatrix.Toolkit` source generator with attributes. This approach is covered in detail in [Using the Source Generator](#3.1).

Sources: [README.md:26-26]()

---

## Training Architecture for CartPole

```mermaid
graph TB
    subgraph "User Code"
        CartPoleEnv["CartPoleEnv<br/>IEnvironmentAsync&lt;float[]&gt;"]
        EnvList["List&lt;IEnvironmentAsync&lt;float[]&gt;&gt;"]
        TrainingLoop["Training Loop<br/>(for loop calling Step)"]
    end
    
    subgraph "RLMatrix Core"
        RolloutAgent["LocalDiscreteRolloutAgent&lt;float[]&gt;"]
        ProxyAgent["LocalDiscreteQAgent or<br/>LocalDiscretePPOAgent"]
        Episode["Episode&lt;float[]&gt;<br/>Per-environment tracker"]
    end
    
    subgraph "Algorithm Implementation"
        PPOOpt["PPOOptimize&lt;float[]&gt;"]
        QOpt["QOptimize&lt;float[]&gt;"]
        ReplayBuffer["IMemory&lt;float[]&gt;<br/>TransitionInMemory"]
    end
    
    subgraph "Neural Networks"
        ActorCritic["PPOActorNet<br/>PPOCriticNet"]
        QNet["DQNNet"]
        TorchSharp["TorchSharp Backend"]
    end
    
    CartPoleEnv --> EnvList
    EnvList --> RolloutAgent
    TrainingLoop --> RolloutAgent
    RolloutAgent --> ProxyAgent
    RolloutAgent --> Episode
    Episode --> ReplayBuffer
    
    ProxyAgent --> PPOOpt
    ProxyAgent --> QOpt
    
    PPOOpt --> ActorCritic
    QOpt --> QNet
    ActorCritic --> TorchSharp
    QNet --> TorchSharp
    
    ReplayBuffer --> PPOOpt
    ReplayBuffer --> QOpt
```

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:10-43](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14-42]()

---

## Training with PPO

### PPO Agent Configuration

```csharp
var ppoOptions = new PPOAgentOptions
{
    BatchSize = 32,              // Episodes per optimization
    LR = 3e-4f,                  // Learning rate
    Gamma = 0.99f,               // Discount factor
    GaeLambda = 0.95f,           // GAE lambda for advantage estimation
    ClipEpsilon = 0.2f,          // PPO clipping parameter
    PPOEpochs = 10,              // Optimization epochs per batch
    EntropyCoefficient = 0.01f,  // Entropy bonus weight
    MinibatchSize = 1,           // Minibatch size (1 = full batch)
    UseRNN = false               // Disable RNN for CartPole
};
```

**Key Configuration Parameters**:

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `BatchSize` | 32-64 | Number of complete episodes before optimization |
| `LR` | 3e-4 to 1e-3 | Actor and critic learning rate |
| `Gamma` | 0.99 | Discount factor for future rewards |
| `GaeLambda` | 0.95 | Generalized Advantage Estimation lambda |
| `ClipEpsilon` | 0.2 | PPO surrogate objective clipping range |
| `PPOEpochs` | 4-10 | Training epochs per batch |
| `EntropyCoefficient` | 0.01 | Exploration bonus |

For detailed explanations of all PPO hyperparameters, see [PPO Configuration (PPOAgentOptions)](#5.2).

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14-42]()

### PPO Training Loop

```csharp
// Create multiple environments for parallel training
var environments = new List<IEnvironmentAsync<float[]>>
{
    new CartPoleEnv(),
    new CartPoleEnv(),
    new CartPoleEnv(),
    new CartPoleEnv()
};

// Initialize all environments
foreach (var env in environments)
{
    await env.RLInit();
}

// Create rollout agent with PPO
var rolloutAgent = new LocalDiscreteRolloutAgent<float[]>(
    ppoOptions, 
    environments
);

// Training loop
int totalSteps = 0;
int maxSteps = 100000;

while (totalSteps < maxSteps)
{
    await rolloutAgent.Step(isTraining: true);
    totalSteps += environments.Count; // Each step advances all environments
}

// Save trained model
await rolloutAgent.Save("cartpole_ppo_model.dat");
```

**Training Process**:

1. **Rollout Phase**: `LocalDiscreteRolloutAgent` queries current states from all environments using `GetCurrentState()` [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-59]()

2. **Action Selection**: Proxy agent selects actions for all environments in batch [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61]()

3. **Environment Steps**: Actions are executed in parallel across all environments [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:63-72]()

4. **Transition Collection**: Completed episodes are collected into `TransitionPortable<float[]>` objects [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:82-108]()

5. **Optimization**: When batch size is reached, `PPOOptimize.Optimize()` performs actor-critic updates [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:139]()

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:10-140](), [README.md:92-101]()

### PPO Optimization Details

The `PPOOptimize<float[]>` class handles the training updates:

**Advantage Computation**:
- Computes discounted rewards using backwards iteration through episodes [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:61-107]()
- Calculates Generalized Advantage Estimation (GAE) with configurable lambda [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:92-94]()
- Normalizes advantages: `(advantages - mean) / (std + 1e-10)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:104]()

**Policy Update**:
- Computes probability ratios: `exp(log_prob_new - log_prob_old)` [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:554]()
- Applies clipped surrogate objective [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:555-558]()
- Adds entropy bonus for exploration [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:558]()

**Value Function Update**:
- Computes value loss with clipping [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:578-583]()
- Uses MSE between predicted and discounted rewards [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:580-581]()

For complete algorithm details, see [PPO Algorithm Details](#5.1).

Sources: [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

---

## Training with DQN

### DQN Agent Configuration

```csharp
var dqnOptions = new DQNAgentOptions
{
    BatchSize = 64,              // Replay buffer sampling batch size
    MemorySize = 10000,          // Replay buffer capacity
    Gamma = 0.99f,               // Discount factor
    EpsStart = 1.0f,             // Initial epsilon for ε-greedy
    EpsEnd = 0.05f,              // Final epsilon
    EpsDecay = 5000f,            // Epsilon decay steps
    TAU = 0.005f,                // Soft update coefficient for target network
    LR = 1e-4f,                  // Learning rate
    UseDoubleDQN = true,         // Enable Double DQN
    UseDuelingDQN = false,       // Disable Dueling DQN for simplicity
    UseNoisyLayers = false       // Disable Noisy Networks
};
```

**Key Configuration Parameters**:

| Parameter | Typical Value | Purpose |
|-----------|--------------|---------|
| `BatchSize` | 32-128 | Minibatch size for SGD |
| `MemorySize` | 10000-50000 | Replay buffer capacity |
| `Gamma` | 0.99 | Discount factor |
| `EpsStart` / `EpsEnd` | 1.0 / 0.05 | Epsilon-greedy exploration range |
| `EpsDecay` | 1000-10000 | Epsilon decay timescale |
| `TAU` | 0.005 | Target network soft update rate |

For all DQN variants and advanced configurations, see [DQN Configuration (DQNAgentOptions)](#6.2) and [DQN Variants](#6.3).

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:21-30]()

### DQN Training Loop

```csharp
// Create environments
var environments = new List<IEnvironmentAsync<float[]>>
{
    new CartPoleEnv(),
    new CartPoleEnv()
};

// Initialize environments
foreach (var env in environments)
{
    await env.RLInit();
}

// Create rollout agent with DQN
var rolloutAgent = new LocalDiscreteRolloutAgent<float[]>(
    dqnOptions,
    environments
);

// Training loop
int episodeCount = 0;
int maxEpisodes = 1000;

while (episodeCount < maxEpisodes)
{
    await rolloutAgent.Step(isTraining: true);
    episodeCount++; // Approximation: depends on episode completion rate
}

// Save trained model
await rolloutAgent.Save("cartpole_dqn_model.dat");
```

**DQN Training Differences from PPO**:

1. **Experience Replay**: DQN stores transitions in replay buffer and samples random minibatches [src/RLMatrix/Agents/Common/Transition.cs:16-82]()

2. **Epsilon-Greedy Exploration**: Action selection uses decaying epsilon-greedy policy instead of stochastic policy

3. **Target Network**: Separate target network for stable Q-value targets, updated via soft updates with `TAU`

4. **Per-Step Updates**: Unlike PPO's episodic batching, DQN can optimize after each step once replay buffer has sufficient samples

For DQN algorithm details, see [DQN Algorithm Details](#6.1).

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:21-30](), [README.md:92-101]()

---

## Multi-Environment Parallelization

The `LocalDiscreteRolloutAgent` manages multiple CartPole environments simultaneously for data-efficient training:

```mermaid
graph TB
    subgraph "LocalDiscreteRolloutAgent"
        RolloutLogic["Step() Orchestration"]
    end
    
    subgraph "Environment Management"
        EnvDict["_environments<br/>Dictionary&lt;Guid, IEnvironmentAsync&gt;"]
        EpisodeDict["_ennvPairs<br/>Dictionary&lt;Guid, Episode&gt;"]
    end
    
    subgraph "Parallel Environments"
        Env1["CartPole #1<br/>Guid: xxx-1"]
        Env2["CartPole #2<br/>Guid: xxx-2"]
        Env3["CartPole #3<br/>Guid: xxx-3"]
        Env4["CartPole #4<br/>Guid: xxx-4"]
    end
    
    subgraph "Episode Tracking"
        Episode1["Episode&lt;float[]&gt; #1<br/>cumulativeReward<br/>CompletedEpisodes"]
        Episode2["Episode&lt;float[]&gt; #2"]
        Episode3["Episode&lt;float[]&gt; #3"]
        Episode4["Episode&lt;float[]&gt; #4"]
    end
    
    subgraph "Agent"
        ProxyAgent["LocalDiscreteQAgent or<br/>LocalDiscretePPOAgent"]
    end
    
    RolloutLogic --> EnvDict
    RolloutLogic --> EpisodeDict
    
    EnvDict --> Env1
    EnvDict --> Env2
    EnvDict --> Env3
    EnvDict --> Env4
    
    EpisodeDict --> Episode1
    EpisodeDict --> Episode2
    EpisodeDict --> Episode3
    EpisodeDict --> Episode4
    
    Episode1 -.-> Env1
    Episode2 -.-> Env2
    Episode3 -.-> Env3
    Episode4 -.-> Env4
    
    RolloutLogic --> ProxyAgent
```

**Implementation Details**:

1. **Environment Dictionary**: Each environment is assigned a unique `Guid` identifier [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:17-18]()

2. **Episode Tracking**: Separate `Episode<TState>` objects track cumulative rewards and transitions per environment [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:18]()

3. **Batch State Collection**: States from all environments are collected asynchronously using `Task.WhenAll` [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58]()

4. **Batch Action Selection**: The proxy agent receives all states and returns actions for all environments [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61]()

5. **Transition Upload**: Completed episodes are batched and uploaded to replay buffer [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-118]()

**Benefits**:
- Increased sample diversity
- Faster wall-clock training time
- More stable gradient estimates
- Better GPU utilization through batched inference

For advanced parallelization strategies, see [Multi-Environment Parallelization](#4.3).

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-140]()

---

## Evaluation and Inference

### Evaluation Mode

Disable training to evaluate agent performance:

```csharp
// Load trained model
await rolloutAgent.Load("cartpole_ppo_model.dat");

// Run evaluation episodes
int evalEpisodes = 100;
var episodeRewards = new List<float>();

for (int i = 0; i < evalEpisodes; i++)
{
    // Run with isTraining=false to disable exploration and optimization
    await rolloutAgent.Step(isTraining: false);
    
    // Collect episode rewards from environment callbacks
    // (Implementation depends on environment instrumentation)
}

// Calculate statistics
float meanReward = episodeRewards.Average();
float stdReward = CalculateStdDev(episodeRewards);
Console.WriteLine($"Mean Episode Reward: {meanReward:F2} ± {stdReward:F2}");
```

**Evaluation Mode Behavior**:

1. **No Exploration**: PPO uses deterministic policy (argmax), DQN uses greedy policy (epsilon=0)
2. **No Optimization**: `OptimizeModelAsync()` is not called [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-140]()
3. **Memory Cleanup**: Periodic cleanup prevents memory leaks during long evaluation [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]()

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-140]()

### Single Environment Inference

For deployment or real-time inference with a single environment:

```csharp
// Create and initialize single environment
var env = new CartPoleEnv();
await env.RLInit();

// Create agent with single environment
var agent = new LocalDiscreteRolloutAgent<float[]>(
    ppoOptions,
    new[] { env }
);

// Load trained weights
await agent.Load("cartpole_ppo_model.dat");

// Inference loop
while (!terminated)
{
    await agent.Step(isTraining: false);
    
    // Render or log environment state
    var state = await env.GetCurrentState();
    RenderCartPole(state);
}
```

**Performance Notes**:
- Single environment inference has lower throughput than batch inference
- For production deployment, consider batching requests if latency allows
- Model inference is handled by the proxy agent's `SelectActionsBatchAsync` method

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140]()

---

## Common Configurations and Troubleshooting

### Recommended Hyperparameters

**PPO for CartPole**:
```csharp
new PPOAgentOptions
{
    BatchSize = 32,
    LR = 3e-4f,
    Gamma = 0.99f,
    GaeLambda = 0.95f,
    ClipEpsilon = 0.2f,
    PPOEpochs = 10,
    EntropyCoefficient = 0.01f,
    MinibatchSize = 1
}
```

**DQN for CartPole**:
```csharp
new DQNAgentOptions
{
    BatchSize = 64,
    MemorySize = 10000,
    Gamma = 0.99f,
    EpsStart = 1.0f,
    EpsEnd = 0.05f,
    EpsDecay = 5000f,
    TAU = 0.005f,
    LR = 1e-4f,
    UseDoubleDQN = true
}
```

Sources: [README.md:92-101]()

### Convergence Criteria

CartPole is typically considered solved when:
- Average reward over 100 episodes ≥ 195 (for max 200 steps)
- Average reward over 100 episodes ≥ 475 (for max 500 steps)

**Training Duration**:
- PPO: ~50,000-100,000 environment steps
- DQN: ~100,000-200,000 environment steps

### Common Issues

| Issue | Cause | Solution |
|-------|-------|----------|
| No learning | Learning rate too high | Reduce `LR` to 1e-4 or lower |
| Unstable training | Batch size too small | Increase `BatchSize` to 32-64 |
| Slow convergence | Insufficient exploration | Increase `EntropyCoefficient` (PPO) or `EpsDecay` (DQN) |
| Memory overflow | Replay buffer too large | Reduce `MemorySize` or increase garbage collection frequency |

### Dashboard Integration

Monitor training progress in real-time using the dashboard:

```csharp
// Configure dashboard client
var dashboardClient = new SignalRDashboardClient(
    "http://localhost:5000/experimentdatahub"
);

// Pass to agent options (example property name)
var options = new PPOAgentOptions
{
    // ... other options
    // Note: Dashboard integration may require additional setup
};
```

For complete dashboard setup, see [Setting Up the Dashboard](#8.1).

Sources: [README.md:33-33]()

---

## Code Entity Reference

**Key Classes for CartPole**:

| Class | Purpose | File |
|-------|---------|------|
| `LocalDiscreteRolloutAgent<float[]>` | Orchestrates multi-environment training | [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15]() |
| `LocalDiscreteQAgent<float[]>` | DQN agent proxy | [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:29]() |
| `LocalDiscretePPOAgent<float[]>` | PPO agent proxy | [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:41]() |
| `PPOOptimize<float[]>` | PPO optimization implementation | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14]() |
| `TransitionInMemory<float[]>` | In-memory transition storage | [src/RLMatrix/Agents/Common/Transition.cs:17]() |
| `TransitionPortable<float[]>` | Serializable transition format | Referenced in [src/RLMatrix/Agents/Common/Transition.cs:94]() |
| `Episode<float[]>` | Per-environment episode tracker | [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:18]() |

**Key Interfaces**:

| Interface | Purpose |
|-----------|---------|
| `IEnvironmentAsync<float[]>` | Environment contract for discrete actions |
| `IDiscreteRolloutAgent<float[]>` | Rollout agent interface |
| `IDiscreteProxy<float[]>` | Agent proxy interface |

Sources: [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-42](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:14](), [src/RLMatrix/Agents/Common/Transition.cs:17]()

---

# Page: Networked Training Example

# Networked Training Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Networked/CartPole-v1-Client/Program.cs](examples/Networked/CartPole-v1-Client/Program.cs)
- [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj](src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj)
- [src/RLMatrix.Remote/RLMatrix.Remote.csproj](src/RLMatrix.Remote/RLMatrix.Remote.csproj)
- [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs](src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs)
- [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs](src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs)
- [src/RLMatrix.Server/RLMatrix.Server.csproj](src/RLMatrix.Server/RLMatrix.Server.csproj)

</details>



This page provides a practical walkthrough of setting up distributed reinforcement learning training using RLMatrix's networked training capabilities. It demonstrates the CartPole-v1-Server/Client example where environments run on client machines and model training occurs on a centralized server.

For general information about distributed training architecture, see [Distributed Training](#4.2). For local training patterns, see [Local Training](#4.1). For multi-environment parallelization concepts, see [Multi-Environment Parallelization](#4.3).

## Overview

In networked training, client applications execute environment interactions locally while delegating action selection and model optimization to a remote server. This architecture enables:

- **GPU resource centralization**: Model training occurs on servers with GPU acceleration
- **Distributed data collection**: Multiple clients collect experience in parallel
- **Scalable training**: Add more clients to increase sample collection rate
- **Heterogeneous environments**: Different clients can run different environment types

The key components are:

| Component | Location | Responsibility |
|-----------|----------|----------------|
| `RLMatrix.Server` | Server machine | Hosts SignalR hub, RL agents, neural networks, experience replay |
| `RemoteDiscreteRolloutAgent` | Client application | Manages discrete action environments, communicates with server |
| `RemoteContinuousRolloutAgent` | Client application | Manages continuous action environments, communicates with server |
| `HubConnection` | Client application | SignalR connection for real-time bidirectional communication |

**Sources**: [examples/Networked/CartPole-v1-Client/Program.cs:1-63](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:1-309](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:1-306]()

## Architecture Diagram

```mermaid
graph TB
    subgraph ClientApp["Client Application"]
        Program["Program.cs<br/>Main entry point"]
        RemoteAgent["RemoteDiscreteRolloutAgent<br/>or RemoteContinuousRolloutAgent"]
        HubConn["HubConnection<br/>SignalR client"]
        Envs["IEnvironmentAsync instances<br/>Local environment execution"]
        Episodes["Episode<TState> trackers<br/>Per-environment episode data"]
    end
    
    subgraph Network["Network Layer"]
        SignalR["SignalR Hub<br/>MessagePack protocol<br/>/rlmatrixhub endpoint"]
    end
    
    subgraph ServerApp["RLMatrix.Server"]
        Hub["ExperimentDataHub<br/>SignalR hub implementation"]
        ServerAgent["IDiscretePPOAgent<br/>IContinuousPPOAgent<br/>IDQNAgent"]
        Memory["IMemory<T><br/>Experience replay buffer"]
        Networks["TorchSharp Networks<br/>Actor, Critic, Q-Network"]
    end
    
    Program --> RemoteAgent
    RemoteAgent --> HubConn
    RemoteAgent --> Envs
    RemoteAgent --> Episodes
    
    HubConn --> SignalR
    SignalR --> Hub
    
    Hub --> ServerAgent
    ServerAgent --> Memory
    ServerAgent --> Networks
    
    RemoteAgent -.->|"Initialize(options, actionSizes, stateSizes)"| Hub
    RemoteAgent -.->|"SelectActions(stateInfoDTOs, isTraining)"| Hub
    RemoteAgent -.->|"UploadTransitions(transitionDTOs)"| Hub
    RemoteAgent -.->|"ResetStates(completedEpisodes)"| Hub
    RemoteAgent -.->|"OptimizeModel()"| Hub
    RemoteAgent -.->|"Save() / Load()"| Hub
```

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:16-42](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:16-33]()

## Server Setup

The server requires the `RLMatrix.Server` package, which includes:

- ASP.NET Core application hosting
- SignalR hub for client communication
- RL agent instances (PPO, DQN, etc.)
- Neural network management
- Experience replay buffers

The server project structure is defined in [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68](). Key dependencies include:

| Package | Version | Purpose |
|---------|---------|---------|
| `Microsoft.AspNetCore.SignalR.Client.Core` | 8.0.6 | SignalR client support |
| `Microsoft.AspNetCore.SignalR.Protocols.MessagePack` | 8.0.6 | MessagePack serialization |
| `RLMatrix` | 0.4.3.8 | Core RL algorithms |
| `RLMatrix.Remote` | 0.4.3.8 | Remote agent types |

The server exposes a SignalR hub at the `/rlmatrixhub` endpoint. Clients connect to this hub to initialize agents, send states, receive actions, upload transitions, and trigger model optimization.

**Sources**: [src/RLMatrix.Server/RLMatrix.Server.csproj:1-68]()

## Client Setup

### Package Installation

The client application requires the `RLMatrix.Remote` package, which targets both `net8.0` and `netstandard2.0` for broad compatibility [src/RLMatrix.Remote/RLMatrix.Remote.csproj:3](). This package depends on `RLMatrix.Common.Remote`, which provides SignalR client infrastructure and data transfer objects.

**Dependencies**: [src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj:38-40]()

### Agent Configuration

Agent options are identical to local training. Define `PPOAgentOptions` or `DQNAgentOptions` with standard hyperparameters:

```csharp
var optsppo = new PPOAgentOptions(
    batchSize: 4,
    memorySize: 10000,
    gamma: 0.99f,
    gaeLambda: 0.95f,
    lr: 1e-4f,
    width: 512,
    depth: 2,
    clipEpsilon: 0.2f,
    vClipRange: 0.2f,
    cValue: 0.5f,
    ppoEpochs: 7,
    clipGradNorm: 0.5f,
    entropyCoefficient: 0.005f,
    useRNN: false
);
```

**Reference**: [examples/Networked/CartPole-v1-Client/Program.cs:10-25]()

### Environment Instantiation

Create environment instances locally. These environments execute on the client machine:

```csharp
// Discrete action space
var env = new List<IEnvironmentAsync<float[]>> { 
    new CartPoleAsync(), 
    new CartPoleAsync(), 
    new CartPoleAsync() 
};

// Continuous action space
var env = new List<IContinuousEnvironmentAsync<float[]>> { 
    new TrivialContinuousEnvironmentAsync() 
};
```

**Reference**: [examples/Networked/CartPole-v1-Client/Program.cs:48-55]()

### Remote Agent Creation

Instantiate a remote rollout agent with the hub URL, options, and environments:

```csharp
// For discrete action spaces
var agent = new RemoteDiscreteRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    env
);

// For continuous action spaces
var agent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    env
);
```

The constructor performs initialization synchronously [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:20-42]():
1. Creates `HubConnection` with MessagePack protocol [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:22-25]()
2. Generates unique `Guid` for each environment [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:27]()
3. Connects to server and invokes `Initialize` method [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:44-55]()

**Sources**: [examples/Networked/CartPole-v1-Client/Program.cs:51-58](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:20-55]()

## Communication Protocol

The client-server communication uses SignalR with the following hub methods:

| Method | Direction | Parameters | Returns | Purpose |
|--------|-----------|------------|---------|---------|
| `Initialize` | Client → Server | `AgentOptionsDTO`, `actionSizes`, `continuousActionBounds`, `StateSizesDTO` | void | Configure server-side agent |
| `SelectActions` | Client → Server | `StateInfoDTO[]`, `isTraining` | `ActionResponseDTO` | Get actions for batch of states |
| `UploadTransitions` | Client → Server | `TransitionDTO[]` | void | Send completed episode data |
| `ResetStates` | Client → Server | `(Guid, bool)[]` | void | Clear RNN memory for completed episodes |
| `OptimizeModel` | Client → Server | none | void | Trigger model training step |
| `Save` / `Load` | Client → Server | none | void | Persist/restore model weights |

### Data Transfer Objects

States and transitions are serialized using MessagePack protocol:

- **StateInfoDTO**: Packs `(Guid environmentId, TState state)` tuples [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:226]()
- **ActionResponseDTO**: Contains `Dictionary<Guid, ActionDTO>` mapping environment IDs to actions [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:227]()
- **TransitionDTO**: Serialized episode transitions with state, action, reward, done flag

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:44-55](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:209-233]()

## Step Loop Execution

The remote step loop coordinates local environment execution with remote action selection and model optimization.

```mermaid
sequenceDiagram
    participant Client as RemoteDiscreteRolloutAgent
    participant Envs as Local Environments
    participant Hub as SignalR HubConnection
    participant Server as RLMatrix.Server
    participant Agent as Server-side Agent
    participant Net as TorchSharp Networks
    
    Note over Client: Step() method invoked
    
    Client->>Envs: GetCurrentState() for all envs
    Envs-->>Client: TState[] states
    
    Client->>Client: DeepCopy(states)
    Client->>Client: PackList() to StateInfoDTOs
    
    Client->>Hub: InvokeAsync("SelectActions", stateInfoDTOs, isTraining)
    Hub->>Server: SelectActions RPC
    Server->>Agent: GetActionsBatchAsync(states)
    Agent->>Net: Forward pass
    Net-->>Agent: Action logits/values
    Agent-->>Server: Actions + RNN memory
    Server-->>Hub: ActionResponseDTO
    Hub-->>Client: Dictionary<Guid, int[]>
    
    Client->>Envs: Step(actions) for all envs
    Envs-->>Client: (reward, isDone) tuples
    
    Client->>Envs: GetCurrentState() for next states
    Envs-->>Client: TState[] nextStates
    
    Client->>Client: AddTransition() to Episode<TState>
    
    alt Episode completed
        Client->>Client: CompletedEpisodes.ToList()
        Client->>Client: ToDTOList() transitions
        Client->>Hub: InvokeAsync("UploadTransitions", transitionDTOs)
        Hub->>Server: UploadTransitions RPC
        Server->>Agent: Add to replay buffer
    end
    
    Client->>Hub: InvokeAsync("ResetStates", completedEpisodes)
    Hub->>Server: ResetStates RPC
    Server->>Agent: Clear RNN memory for completed envs
    
    Client->>Hub: InvokeAsync("OptimizeModel")
    Hub->>Server: OptimizeModel RPC
    Server->>Agent: OptimizeModel()
    Agent->>Net: Gradient descent step
```

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-131]()

### Detailed Step Method Flow

The `Step` method in `RemoteDiscreteRolloutAgent` [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-131]() executes the following sequence:

1. **State Collection** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:59-65]()
   - Asynchronously retrieve current state from each environment
   - Deep copy states to prevent modification during network transfer [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:235-253]()

2. **Action Selection** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:67-68]()
   - Pack states into `StateInfoDTO` format
   - Invoke `SelectActions` on server hub
   - Receive action dictionary keyed by environment GUID

3. **Environment Stepping** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:70-79]()
   - Execute actions in local environments
   - Collect reward and done flags

4. **Next State Collection** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:81-87]()
   - Retrieve next state from each environment

5. **Episode Management** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:89-112]()
   - Add transitions to `Episode<TState>` trackers
   - Accumulate cumulative rewards
   - Collect completed episodes

6. **Transition Upload** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:114-123]()
   - Convert completed episodes to `TransitionDTO` format
   - Upload to server replay buffer

7. **State Reset** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:125]()
   - Notify server to clear RNN memory for completed episodes

8. **Model Optimization** [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:127-130]()
   - Trigger server-side model training step

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-131]()

## Complete Example Walkthrough

The CartPole-v1-Client example demonstrates a minimal networked training setup.

### Client Code Structure

[examples/Networked/CartPole-v1-Client/Program.cs:1-63]()

```csharp
// 1. Define agent options (PPO or DQN)
var optsppo = new PPOAgentOptions(
    batchSize: 4,
    memorySize: 10000,
    gamma: 0.99f,
    // ... additional hyperparameters
);

// 2. Create environment instances
var env = new List<IContinuousEnvironmentAsync<float[]>> { 
    new TrivialContinuousEnvironmentAsync() 
};

// 3. Instantiate remote agent
var agent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", 
    optsppo, 
    env
);

// 4. Run training loop
for (int i = 0; i < 20000; i++)
{
    await agent.Step();
}
```

### Multiple Client Instances

The example demonstrates running multiple clients simultaneously [examples/Networked/CartPole-v1-Client/Program.cs:54-62]():

```csharp
var env = new List<IContinuousEnvironmentAsync<float[]>> { 
    new TrivialContinuousEnvironmentAsync() 
};
var env2 = new List<IContinuousEnvironmentAsync<float[]>> { 
    new TrivialContinuousEnvironmentAsync() 
};

var agent = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", optsppo, env);
var agent2 = new RemoteContinuousRolloutAgent<float[]>(
    "http://127.0.0.1:5006/rlmatrixhub", optsppo, env2);

for (int i = 0; i < 20000; i++)
{
    await agent.Step();
    await agent2.Step();
}
```

Both agents connect to the same server hub and contribute experience to the shared replay buffer. The server aggregates data from all clients for model training.

**Sources**: [examples/Networked/CartPole-v1-Client/Program.cs:1-63]()

## Synchronous vs Asynchronous Step Methods

Both `RemoteDiscreteRolloutAgent` and `RemoteContinuousRolloutAgent` provide synchronous and asynchronous step methods:

| Method | Signature | Use Case |
|--------|-----------|----------|
| `Step` | `async Task Step(bool isTraining = true)` | Standard async/await pattern |
| `StepSync` | `void StepSync(bool isTraining = true)` | Synchronous blocking execution |

The `StepSync` method internally calls `.GetAwaiter().GetResult()` on asynchronous operations [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:133-201]().

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:57-131](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:133-201]()

## Model Persistence

Remote agents support save/load operations that delegate to the server:

```csharp
// Save model on server
await agent.Save();

// Load model from server
await agent.Load();
```

**Note**: Path-based save/load methods are not supported in remote agents [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:279-307](). Calling `Save(string path)` or `Load(string path)` prints a console warning and invokes the parameterless version.

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:261-307]()

## Key Differences from Local Training

| Aspect | Local Training | Networked Training |
|--------|----------------|-------------------|
| Agent Class | `LocalDiscreteRolloutAgent`<br/>`LocalContinuousRolloutAgent` | `RemoteDiscreteRolloutAgent`<br/>`RemoteContinuousRolloutAgent` |
| Model Location | Client process | Server process |
| Neural Network | TorchSharp in client | TorchSharp on server |
| Experience Replay | Client memory | Server memory |
| Initialization | Synchronous | Requires server connection |
| Action Selection | Direct method call | SignalR RPC |
| Model Optimization | Direct method call | SignalR RPC |
| File I/O | Supports path parameter | Path parameter ignored |
| Latency | Microseconds | Milliseconds (network RTT) |
| GPU Utilization | Client GPU | Server GPU |
| Scalability | Single machine | Multiple clients → single server |

### Performance Considerations

- **Network Latency**: Each `Step()` call involves 4-5 SignalR round trips (SelectActions, UploadTransitions, ResetStates, OptimizeModel)
- **Batch Processing**: Server-side action selection benefits from batching across multiple environments
- **MessagePack Serialization**: Binary protocol reduces network overhead compared to JSON
- **Connection Pooling**: SignalR maintains persistent WebSocket connections

### When to Use Networked Training

**Use networked training when:**
- Server has GPU resources, clients do not
- Environments require diverse hardware/operating systems
- Want to scale data collection independently from model training
- Multiple researchers need to share a single model

**Use local training when:**
- Single-machine setup with adequate GPU resources
- Minimizing latency is critical
- Debugging or rapid prototyping
- Environments are computationally lightweight

**Sources**: General comparison based on architecture from [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:1-309](), [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:1-306]()

## Debugging and Troubleshooting

### Connection Failures

If the remote agent cannot connect to the server:
- Verify the hub URL matches the server configuration
- Ensure the server is running and listening on the specified port
- Check firewall rules allow SignalR WebSocket connections
- Confirm MessagePack protocol is configured on both client and server

### Desynchronization Issues

If episode tracking becomes inconsistent:
- Each environment is assigned a unique `Guid` on initialization [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:27]()
- The `ResetStates` method must be called for completed episodes [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:125]()
- RNN memory states are tracked server-side by environment GUID

### Performance Optimization

To minimize network overhead:
- Increase the number of environments per client to amortize RPC costs
- Reduce the frequency of `OptimizeModel` calls
- Use `.ConfigureAwait(false)` for fire-and-forget operations
- Consider batching multiple transitions before upload

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:22-55](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:125]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose and Scope

This section documents advanced features and specialized configurations in RLMatrix that extend beyond basic training workflows. These topics are intended for users who need fine-grained control over neural network architecture, training dynamics, model management, or computational efficiency.

For basic training setup and agent configuration, see [Training Modes](#4) and algorithm-specific options at [PPO](#5) and [DQN](#6). For custom environment development, see [Environment Development](#3).

---

## Overview

Advanced topics covered in this section include:

| Topic | Description | Key Use Cases |
|-------|-------------|---------------|
| **Custom Network Architectures** ([11.1](#11.1)) | Implementing custom neural network architectures by providing `IPPONetProvider<T>` or `IDQNNetProvider<T>` implementations | Domain-specific architectures, transfer learning, architectural research |
| **Learning Rate Scheduling** ([11.2](#11.2)) | Configuring and using learning rate schedulers to dynamically adjust learning rates during training | Improving convergence, avoiding local minima, fine-tuning |
| **Model Saving and Loading** ([11.3](#11.3)) | Persisting and restoring trained models for inference, continued training, or checkpointing | Deployment, transfer learning, training resumption |
| **Performance Optimization** ([11.4](#11.4)) | Techniques for improving training throughput and GPU utilization | Large-scale training, resource-constrained environments |

---

## Custom Network Architecture Integration

The framework supports custom neural network architectures through provider interfaces that decouple network creation from agent logic.

```mermaid
graph TB
    subgraph "Agent Factory Pattern"
        Factory["PPOAgentFactory.ComposeDiscretePPOAgent<br/>or DiscreteQAgentFactory.ComposeQAgent"]
        NetProviderArg["IPPONetProvider&lt;T&gt; netProvider = null<br/>or IDQNNetProvider&lt;T&gt; netProvider = null"]
    end
    
    subgraph "Default Network Providers"
        PPODefault["PPONetProviderBase&lt;T&gt;<br/>(Width, Depth, UseRNN)"]
        DQNDefault["DQNNetProvider&lt;T&gt;<br/>(Width, Depth, DuelingDQN, CategoricalDQN)"]
    end
    
    subgraph "Custom Network Providers"
        CustomPPO["User-defined IPPONetProvider&lt;T&gt;<br/>CreateActorNet()<br/>CreateCriticNet()"]
        CustomDQN["User-defined IDQNNetProvider&lt;T&gt;<br/>CreateCriticNet()"]
    end
    
    subgraph "Network Creation"
        ActorNet["PPOActorNet<br/>TorchSharp Module"]
        CriticNet["PPOCriticNet or DQN CriticNet<br/>TorchSharp Module"]
    end
    
    Factory --> NetProviderArg
    NetProviderArg -->|"null (default)"| PPODefault
    NetProviderArg -->|"null (default)"| DQNDefault
    NetProviderArg -->|"user-provided"| CustomPPO
    NetProviderArg -->|"user-provided"| CustomDQN
    
    PPODefault --> ActorNet
    PPODefault --> CriticNet
    DQNDefault --> CriticNet
    CustomPPO --> ActorNet
    CustomPPO --> CriticNet
    CustomDQN --> CriticNet
```

**Network Provider Integration Flow**

The factory pattern allows users to inject custom network architectures while maintaining compatibility with the optimization and training loops. When `netProvider` is `null`, default implementations are used based on configuration options.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-64](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98]()

---

## Learning Rate Scheduler Lifecycle

Learning rate schedulers dynamically adjust optimizer learning rates throughout training to improve convergence and stability.

```mermaid
sequenceDiagram
    participant Factory as "Agent Factory"
    participant Optimizer as "OptimizerHelper<br/>(Adam)"
    participant Scheduler as "LRScheduler<br/>(CyclicLR or custom)"
    participant OptimizeLoop as "PPOOptimize.Optimize()<br/>or QOptimize.Optimize()"
    participant Dashboard as "DashboardProvider"
    
    Factory->>Optimizer: "Create Adam optimizer<br/>(lr, beta1, beta2, eps, weight_decay)"
    Factory->>Scheduler: "Create CyclicLR<br/>(base_lr * 0.5, base_lr * 2.0)"
    Note over Scheduler: "Default: CyclicLR with 10-step cycles (PPO)<br/>or 500/2000-step cycles (DQN)"
    
    loop "Training Loop"
        OptimizeLoop->>OptimizeLoop: "Compute gradients and losses"
        OptimizeLoop->>Optimizer: "optimizer.step()"
        OptimizeLoop->>Scheduler: "scheduler.step()"
        Scheduler->>Optimizer: "Update learning rate"
        OptimizeLoop->>Scheduler: "get_last_lr()"
        Scheduler-->>OptimizeLoop: "Current learning rate"
        OptimizeLoop->>Dashboard: "UpdateActorLearningRate()<br/>UpdateCriticLearningRate()<br/>or UpdateLearningRate()"
    end
```

**Default Scheduler Configuration**

Schedulers are configured differently for PPO and DQN:

| Algorithm | Default Scheduler | Configuration | Location |
|-----------|------------------|---------------|----------|
| PPO | `CyclicLR` (separate for actor and critic) | Base LR × 0.5 to Base LR × 2.0, 10-step up/down | [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35]() |
| DQN | `CyclicLR` | Base LR × 0.5 to Base LR × 2.0, 500-step up, 2000-step down | [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32]() |

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:24-25,439-440,602-603](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:17,100-102]()

---

## Model Persistence and Checkpoint Management

Models can be saved and loaded for inference, continued training, or checkpoint management through the rollout agent interface.

```mermaid
graph LR
    subgraph "Rollout Agent Interface"
        LocalDiscrete["LocalDiscreteRolloutAgent&lt;TState&gt;"]
        LocalContinuous["LocalContinuousRolloutAgent&lt;TState&gt;"]
    end
    
    subgraph "Proxy Agent"
        DiscreteProxy["IDiscreteProxy&lt;TState&gt;<br/>(LocalDiscretePPOAgent or LocalDiscreteQAgent)"]
        ContinuousProxy["IContinuousProxy&lt;TState&gt;<br/>(LocalContinuousPPOAgent)"]
    end
    
    subgraph "Core Agent Methods"
        SaveAsync["SaveAsync(path)<br/>Serializes network parameters"]
        LoadAsync["LoadAsync(path)<br/>Deserializes network parameters"]
    end
    
    subgraph "Persistence Target"
        PolicyNet["policyNet.save(path)<br/>or actorNet.save(path)"]
        TargetNet["targetNet.save(path + '_target')<br/>(DQN only)"]
        CriticNet["criticNet.save(path + '_critic')<br/>(PPO only)"]
    end
    
    LocalDiscrete --> DiscreteProxy
    LocalContinuous --> ContinuousProxy
    DiscreteProxy --> SaveAsync
    DiscreteProxy --> LoadAsync
    ContinuousProxy --> SaveAsync
    ContinuousProxy --> LoadAsync
    SaveAsync --> PolicyNet
    SaveAsync --> TargetNet
    SaveAsync --> CriticNet
    LoadAsync --> PolicyNet
    LoadAsync --> TargetNet
    LoadAsync --> CriticNet
```

**API Surface**

The save/load interface is exposed through rollout agents:

```csharp
// Save model
await rolloutAgent.Save("path/to/model");

// Load model
await rolloutAgent.Load("path/to/model");
```

Models are persisted as TorchSharp serialized state dictionaries. For PPO agents, both actor and critic networks are saved. For DQN agents, both policy and target networks are saved.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:264-297](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:248-281]()

---

## Performance Optimization Touchpoints

Multiple optimization techniques are available throughout the training pipeline to improve throughput and resource utilization.

```mermaid
graph TB
    subgraph "Data Collection Phase"
        Envs["Multiple Parallel Environments<br/>(LocalDiscreteRolloutAgent)"]
        Batching["Batched State Processing<br/>Task.WhenAll()"]
    end
    
    subgraph "Action Selection"
        BatchedAction["BatchedInputProcessing = true<br/>Single forward pass for all envs"]
        UnbatchedAction["BatchedInputProcessing = false<br/>Individual forward passes"]
    end
    
    subgraph "Memory Management"
        MemoryEval["Evaluation Mode Memory Cleanup<br/>Clear if length > 10000"]
        MemoryTrain["Training Mode Replay Buffer<br/>ClearMemory() after optimize"]
    end
    
    subgraph "Optimization Phase"
        Minibatch["MinibatchSize > 1<br/>Split episodes into sub-batches"]
        FullBatch["MinibatchSize = 1<br/>Optimize entire batch at once"]
        GradClip["Gradient Clipping<br/>clip_grad_norm_(ClipGradNorm)"]
    end
    
    subgraph "GPU Utilization"
        DisposeScope["torch.NewDisposeScope()<br/>Automatic tensor cleanup"]
        Device["Device = cuda or cpu<br/>torch.cuda.is_available()"]
    end
    
    Envs --> Batching
    Batching --> BatchedAction
    Batching --> UnbatchedAction
    BatchedAction --> MemoryEval
    UnbatchedAction --> MemoryEval
    MemoryEval --> Minibatch
    MemoryEval --> FullBatch
    MemoryTrain --> Minibatch
    MemoryTrain --> FullBatch
    Minibatch --> GradClip
    FullBatch --> GradClip
    GradClip --> DisposeScope
    DisposeScope --> Device
```

**Key Performance Features**

| Feature | Configuration | Impact | Location |
|---------|--------------|--------|----------|
| **Minibatching** | `PPOAgentOptions.MinibatchSize` | Enables training on episodes longer than GPU memory by splitting into sub-batches | [src/RLMatrix.Common/PPOAgentOptions.cs:96-100](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:447-545]() |
| **Batched Action Selection** | `DQNAgentOptions.BatchedInputProcessing` | Single neural network forward pass for all environments instead of per-environment | [src/RLMatrix.Common/DQNAgentOptions.cs:165-169](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:135-142]() |
| **Gradient Clipping** | `PPOAgentOptions.ClipGradNorm` | Prevents gradient explosion by capping gradient magnitude | [src/RLMatrix.Common/PPOAgentOptions.cs:79-82](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:261,287,505,532]() |
| **Memory Cleanup** | Automatic in evaluation mode | Prevents unbounded memory growth during inference | [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]() |
| **Dispose Scopes** | `torch.NewDisposeScope()` | Automatic tensor cleanup to prevent memory leaks | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:207,242,270,450]() |

**Minibatching for Long Episodes**

When `MinibatchSize > 1` and less than the total transition count, PPO performs epoch-wise optimization with shuffled minibatches:

1. All transitions from completed episodes are collected
2. Indices are shuffled at the start of each PPO epoch
3. Minibatches are processed sequentially within each epoch
4. Gradient updates occur after each minibatch

This enables training on arbitrarily long episodes without exceeding GPU memory, at the cost of some temporal correlation within minibatches.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:447-545](), [src/RLMatrix.Common/PPOAgentOptions.cs:96-100](), [src/RLMatrix.Common/DQNAgentOptions.cs:165-169](), [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]()

---

## Adam Optimizer Configuration

Both PPO and DQN agents use the Adam optimizer with configurable hyperparameters that can significantly impact training stability and convergence.

```mermaid
graph TB
    subgraph "Optimizer Parameters in Options"
        LR["LR: Learning Rate<br/>Default: 1e-5 (PPO), 0.001 (DQN)"]
        Beta1["AdamBeta1: First moment decay<br/>Default: 0.99"]
        Beta2["AdamBeta2: Second moment decay<br/>Default: 0.99"]
        Epsilon["AdamEpsilon: Numerical stability<br/>Default: 1e-8"]
        L2["L2RegularizationWeight<br/>Default: 0.001"]
        Amsgrad["UseAdamAmsgrad<br/>Default: true"]
    end
    
    subgraph "Optimizer Creation"
        AdamInit["torch.optim.Adam(<br/>parameters,<br/>lr, beta1, beta2,<br/>eps, weight_decay, amsgrad)"]
    end
    
    subgraph "Optimization Loop"
        ZeroGrad["optimizer.zero_grad()"]
        Backward["loss.backward()"]
        Step["optimizer.step()"]
    end
    
    LR --> AdamInit
    Beta1 --> AdamInit
    Beta2 --> AdamInit
    Epsilon --> AdamInit
    L2 --> AdamInit
    Amsgrad --> AdamInit
    
    AdamInit --> ZeroGrad
    ZeroGrad --> Backward
    Backward --> Step
```

**Optimizer Hyperparameter Impact**

| Parameter | Purpose | Typical Range | Notes |
|-----------|---------|---------------|-------|
| `AdamBeta1` | First moment (mean) decay rate | 0.9 - 0.999 | PPO/DQN default: 0.99 (matches recommendations from [OpenReview](https://openreview.net/pdf?id=m9Jfdz4ymO)) |
| `AdamBeta2` | Second moment (variance) decay rate | 0.999 - 0.9999 | Should match `AdamBeta1` unless you know what you're doing |
| `AdamEpsilon` | Numerical stability constant | 1e-8 - 1e-7 | Prevents division by zero |
| `L2RegularizationWeight` | Weight decay for regularization | 0.0 - 0.01 | Prevents overfitting |
| `UseAdamAmsgrad` | Use AMSGrad variant | true/false | Improves convergence in some cases |

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:13-22,118-122](), [src/RLMatrix.Common/DQNAgentOptions.cs:10-18,211-215](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:611-626](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:61-67]()

---

## Runtime Optimizer Updates

The optimizer can be reconfigured during training through the `UpdateOptimizers()` method, allowing for dynamic adjustment of training hyperparameters.

```mermaid
sequenceDiagram
    participant User as "Training Code"
    participant Optimize as "PPOOptimize<br/>or QOptimize"
    participant OldOpt as "Old Optimizer"
    participant NewOpt as "New Adam Optimizer"
    participant Scheduler as "New LRScheduler"
    
    User->>Optimize: "UpdateOptimizers(scheduler)"
    Note over Optimize: "Creates new optimizer from current options"
    Optimize->>NewOpt: "torch.optim.Adam(net.parameters(), options.LR, ...)"
    Optimize->>OldOpt: "Dispose / garbage collect"
    
    alt "Custom Scheduler (PPO only)"
        Note over Optimize: "Currently throws NotImplementedException"
        Optimize-->>User: "Error: Custom schedulers not yet supported"
    else "Default Scheduler"
        Optimize->>Scheduler: "new CyclicLR(optimizer, ...)"
        Optimize->>Optimize: "Replace actorLrScheduler and criticLrScheduler"
    end
    
    Note over Optimize: "Training continues with new optimizer"
```

**Optimizer Update Behavior**

When `UpdateOptimizers(null)` is called:
- New Adam optimizer(s) are created from current option values
- For PPO: separate optimizers for actor and critic
- For DQN: single optimizer for policy network
- Default CyclicLR schedulers are created
- Previous optimizer state is lost (momentum, variance estimates)

**Use Cases:**
- Switching optimization strategy mid-training
- Resetting optimizer state after loading a model
- Implementing manual learning rate decay

**Limitations:**
- PPO's `UpdateOptimizers()` does not support custom schedulers (requires discriminated union support)
- Optimizer state is not preserved across updates

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:59-72]()

---

## Related Pages

For detailed information on each advanced topic:
- Custom network architectures: See [Custom Network Architectures](#11.1)
- Learning rate scheduling strategies: See [Learning Rate Scheduling](#11.2)
- Model persistence and checkpointing: See [Model Saving and Loading](#11.3)
- Performance tuning techniques: See [Performance Optimization](#11.4)

For algorithm-specific configuration:
- PPO hyperparameters: See [PPO Configuration (PPOAgentOptions)](#5.2)
- DQN hyperparameters: See [DQN Configuration (DQNAgentOptions)](#6.2)

---

# Page: Custom Network Architectures

# Custom Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)
- [src/RLMatrix/Utils/NoisyLinear.cs](src/RLMatrix/Utils/NoisyLinear.cs)

</details>



This page documents how to implement custom neural network architectures for RLMatrix agents. RLMatrix provides network provider interfaces that allow you to define your own network architectures while maintaining compatibility with the training infrastructure.

For information about configuring the default network architectures using hyperparameters, see [PPO Configuration](#5.2) and [DQN Configuration](#6.2). For information about recurrent networks in PPO, see [RNN Support in PPO](#5.3).

---

## Purpose and Scope

RLMatrix uses an abstraction layer for neural network creation that separates network architecture from the training algorithm. This allows users to:

- Define custom network topologies for specific problem domains
- Experiment with architectural variations (CNN, RNN, attention mechanisms)
- Use domain-specific architectures (e.g., vision networks, graph networks)
- Maintain compatibility with RLMatrix's training, optimization, and distributed execution features

The framework provides two primary network provider interfaces: `IPPONetProvider<T>` for PPO agents and `IDQNNetProvider<T>` for DQN agents. Each interface requires methods to construct the appropriate network modules based on environment specifications.

---

## Network Provider Interfaces

### Interface Architecture

```mermaid
graph TB
    subgraph "User Implementation"
        CustomPPOProvider["CustomPPONetProvider&lt;T&gt;<br/>implements IPPONetProvider&lt;T&gt;"]
        CustomDQNProvider["CustomDQNNetProvider&lt;T&gt;<br/>implements IDQNNetProvider&lt;T&gt;"]
    end
    
    subgraph "Framework Interfaces"
        IPPONetProvider["IPPONetProvider&lt;T&gt;<br/>CreateActorNet()<br/>CreateCriticNet()"]
        IDQNNetProvider["IDQNNetProvider&lt;T&gt;<br/>CreateCriticNet()"]
    end
    
    subgraph "Default Implementations"
        PPONetProviderBase["PPONetProviderBase&lt;T&gt;<br/>Width, Depth, UseRNN"]
        DQNNetProvider["DQNNetProvider&lt;T&gt;<br/>Width, Depth, DuelingDQN, CategoricalDQN"]
    end
    
    subgraph "Environment Specifications"
        DiscreteEnvSizeDTO["DiscreteEnvSizeDTO<br/>actionSize: int[]<br/>stateSize: OneOf&lt;int, (int, int)&gt;"]
        ContinuousEnvSizeDTO["ContinuousEnvSizeDTO<br/>actionSize: int[]<br/>continuousActionBounds: (float, float)[]<br/>stateSize: OneOf&lt;int, (int, int)&gt;"]
        EnvSizeDTO["EnvSizeDTO&lt;T&gt;<br/>actionSize: int[]<br/>stateSize: OneOf&lt;int, (int, int)&gt;"]
    end
    
    subgraph "TorchSharp Modules"
        ActorNet["Module&lt;Tensor, Tensor&gt;<br/>Actor Network"]
        CriticNet["Module&lt;Tensor, Tensor&gt;<br/>Critic Network"]
        PolicyNet["Module&lt;Tensor, Tensor&gt;<br/>Q-Network"]
    end
    
    CustomPPOProvider -.->|implements| IPPONetProvider
    CustomDQNProvider -.->|implements| IDQNNetProvider
    
    PPONetProviderBase -.->|implements| IPPONetProvider
    DQNNetProvider -.->|implements| IDQNNetProvider
    
    IPPONetProvider -->|receives| DiscreteEnvSizeDTO
    IPPONetProvider -->|receives| ContinuousEnvSizeDTO
    IDQNNetProvider -->|receives| EnvSizeDTO
    
    IPPONetProvider -->|returns| ActorNet
    IPPONetProvider -->|returns| CriticNet
    IDQNNetProvider -->|returns| PolicyNet
    
    ActorNet -.->|is a| TorchSharpModule["TorchSharp.Modules.Module"]
    CriticNet -.->|is a| TorchSharpModule
    PolicyNet -.->|is a| TorchSharpModule
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-11](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-69](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-20](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-103]()

---

### IPPONetProvider Interface

The `IPPONetProvider<T>` interface defines methods for creating actor and critic networks for PPO agents. The interface must handle both discrete and continuous action spaces.

**Required Methods:**
- `CreateActorNet(DiscreteEnvSizeDTO envSize)`: Creates the policy network for discrete action spaces
- `CreateActorNet(ContinuousEnvSizeDTO envSize)`: Creates the policy network for continuous action spaces  
- `CreateCriticNet(DiscreteEnvSizeDTO envSize)`: Creates the value network for discrete action spaces
- `CreateCriticNet(ContinuousEnvSizeDTO envSize)`: Creates the value network for continuous action spaces

**Environment Size Specifications:**

| Field | Type | Purpose |
|-------|------|---------|
| `actionSize` | `int[]` | Dimensions of action space (discrete action heads or continuous dimensions) |
| `stateSize` | `OneOf<int, (int, int)>` | State dimensions (1D vector length or 2D image dimensions) |
| `continuousActionBounds` | `(float, float)[]` | Min/max bounds for each continuous action dimension |

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-16](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-74]()

---

### IDQNNetProvider Interface

The `IDQNNetProvider<T>` interface defines methods for creating Q-networks for DQN agents. Unlike PPO, DQN uses a single network (with an optional target network) rather than separate actor-critic networks.

**Required Methods:**
- `CreateCriticNet(EnvSizeDTO<T> envSize, bool noisyLayers, float noisyLayersScale, int numAtoms)`: Creates the Q-network with support for architectural variants

**Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `envSize` | `EnvSizeDTO<T>` | State and action space dimensions |
| `noisyLayers` | `bool` | Whether to use noisy linear layers for exploration |
| `noisyLayersScale` | `float` | Standard deviation for noisy layer initialization |
| `numAtoms` | `int` | Number of atoms for categorical DQN (C51) |

**Sources**: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-23](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-103]()

---

## Default Network Implementations

### PPONetProviderBase

The default PPO network provider creates fully-connected networks with configurable width, depth, and optional RNN support.

**Constructor Parameters:**

| Parameter | Type | Default | Purpose |
|-----------|------|---------|---------|
| `width` | `int` | From options | Number of neurons in each hidden layer |
| `depth` | `int` | From options | Number of hidden layers |
| `useRNN` | `bool` | From options | Whether to use LSTM cells for recurrent policies |

**Architecture:**
- Input layer: State dimensions
- Hidden layers: `depth` layers with `width` neurons each
- Activation: ReLU between layers
- Output layer (Actor): Action logits or Gaussian mean/std for continuous actions
- Output layer (Critic): Single value estimate

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:11](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:69]()

---

### DQNNetProvider

The default DQN network provider supports multiple architectural variants including dueling networks and categorical Q-learning.

**Constructor Parameters:**

| Parameter | Type | Purpose |
|-----------|------|---------|
| `width` | `int` | Number of neurons in each hidden layer |
| `depth` | `int` | Number of hidden layers |
| `duelingDQN` | `bool` | Whether to use dueling architecture (separate value/advantage streams) |
| `categoricalDQN` | `bool` | Whether to output distributional Q-values (C51) |

**Architecture Variants:**

| Variant | Output Shape | Purpose |
|---------|--------------|---------|
| Standard DQN | `[batch, num_action_heads, actions_per_head]` | Q-values for each action |
| Dueling DQN | Separate value and advantage streams combined | Improved value estimation |
| Categorical DQN | `[batch, num_action_heads, actions_per_head, num_atoms]` | Distributional Q-values |
| Noisy DQN | Uses `NoisyLinear` instead of `Linear` | Parameter-space exploration |

**Sources**: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-103](), [src/RLMatrix.Common/DQNAgentOptions.cs:138-156]()

---

## Creating Custom Network Architectures

### Custom Network Provider Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Provider as "Custom Network Provider<br/>IPPONetProvider&lt;T&gt;"
    participant Factory as "PPOAgentFactory&lt;T&gt;"
    participant Networks as "TorchSharp Networks"
    participant Optimizer as "PPOOptimize&lt;T&gt;"
    participant Agent as "DiscretePPOAgent&lt;T&gt;"
    
    User->>Provider: Implement CreateActorNet()<br/>Implement CreateCriticNet()
    User->>Factory: ComposeDiscretePPOAgent(<br/>options, actionSizes, stateSizes,<br/>netProvider: customProvider)
    
    Factory->>Provider: CreateActorNet(envSizeDTO)
    Provider->>Networks: Create custom actor architecture
    Networks-->>Provider: Module&lt;Tensor, Tensor&gt;
    Provider-->>Factory: actorNet
    
    Factory->>Provider: CreateCriticNet(envSizeDTO)
    Provider->>Networks: Create custom critic architecture
    Networks-->>Provider: Module&lt;Tensor, Tensor&gt;
    Provider-->>Factory: criticNet
    
    Factory->>Factory: Create Adam optimizers<br/>for actor and critic
    Factory->>Factory: Create LR schedulers
    Factory->>Optimizer: new PPOOptimize&lt;T&gt;(<br/>actorNet, criticNet, optimizers, ...)
    Factory->>Agent: new DiscretePPOAgent&lt;T&gt;{<br/>actorNet, criticNet, Optimizer, ...}
    Factory-->>User: IDiscretePPOAgent&lt;T&gt;
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-64]()

---

### Example: Custom Convolutional Network for PPO

The following example demonstrates implementing a custom network provider for image-based observations:

**Implementation Steps:**

1. **Create the provider class** implementing `IPPONetProvider<T>`:
```csharp
public class CustomCNNProvider : IPPONetProvider<float[,]>
{
    private int _width;
    private int _depth;
    
    public CustomCNNProvider(int width, int depth)
    {
        _width = width;
        _depth = depth;
    }
    
    public Module<Tensor, Tensor> CreateActorNet(DiscreteEnvSizeDTO envSize)
    {
        // Create CNN architecture
        // envSize.stateSize contains (height, width) for 2D images
        // envSize.actionSize contains discrete action dimensions
    }
    
    public Module<Tensor, Tensor> CreateCriticNet(DiscreteEnvSizeDTO envSize)
    {
        // Create CNN architecture for value estimation
    }
}
```

2. **Pass the custom provider to the agent factory**:
```csharp
var customProvider = new CustomCNNProvider(width: 512, depth: 3);
var agent = PPOAgentFactory<float[,]>.ComposeDiscretePPOAgent(
    options: myOptions,
    ActionSizes: new int[] { 4 },
    StateSizes: (84, 84),  // Image dimensions
    netProvider: customProvider
);
```

**Key Considerations:**

- Networks must be TorchSharp `Module<Tensor, Tensor>` instances
- Input tensor shape must match state dimensions from environment
- Output tensor shape must match action space specification
- Networks should call `.to(device)` in the factory (handled automatically)
- The factory creates optimizers and LR schedulers for the networks

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-16]()

---

### Example: Custom Dueling Network for DQN

The following example demonstrates implementing a custom dueling architecture for DQN:

**Implementation Steps:**

1. **Create the provider class** implementing `IDQNNetProvider<T>`:
```csharp
public class CustomDuelingProvider : IDQNNetProvider<float[]>
{
    public Module<Tensor, Tensor> CreateCriticNet(
        EnvSizeDTO<float[]> envSize,
        bool noisyLayers,
        float noisyLayersScale,
        int numAtoms)
    {
        // Create shared feature extractor
        // Split into value stream and advantage stream
        // Combine: Q(s,a) = V(s) + (A(s,a) - mean(A(s,a)))
    }
}
```

2. **Pass the custom provider to the agent factory**:
```csharp
var customProvider = new CustomDuelingProvider();
var agent = DiscreteQAgentFactory<float[]>.ComposeQAgent(
    options: myOptions,
    ActionSizes: new int[] { 6 },
    StateSizes: 128,
    netProvider: customProvider
);
```

**DQN-Specific Considerations:**

- The factory creates both policy network and target network using the same provider
- Target network weights are copied from policy network initially
- Target network is updated via soft updates during training ([src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:143-166]())
- For categorical DQN, the output dimension must be `[num_action_heads * actions_per_head * numAtoms]`
- Noisy layers should use `NoisyLinear` instead of standard `Linear` modules

**Sources**: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-23](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:58-65]()

---

## Architectural Features and Special Layers

### Noisy Linear Layers

RLMatrix provides `NoisyLinear` layers for parameter-space exploration as an alternative to epsilon-greedy exploration.

**NoisyLinear Architecture:**

```mermaid
graph LR
    subgraph "Training Mode"
        Input1["Input Tensor"] --> Weight1["weight + weight_epsilon"]
        Weight1 --> Output1["Output = Linear(input, noisy_weight, noisy_bias)"]
        Bias1["bias + bias_epsilon"] --> Output1
    end
    
    subgraph "Evaluation Mode"
        Input2["Input Tensor"] --> Weight2["weight (no noise)"]
        Weight2 --> Output2["Output = Linear(input, weight, bias)"]
        Bias2["bias (no noise)"] --> Output2
    end
    
    subgraph "Noise Reset"
        ResetNoise["ResetNoise() called"] --> Epsilon["weight_epsilon ~ N(0, std_init)<br/>bias_epsilon ~ N(0, std_init)"]
    end
```

**Key Properties:**

| Property | Value | Purpose |
|----------|-------|---------|
| `std_init` | Default: 0.0001f | Standard deviation for noise initialization |
| `training` mode | Adds noise | Exploration through parameter perturbation |
| `eval` mode | No noise | Deterministic evaluation |
| `ResetNoise()` | Resamples epsilon | Called before each action selection during training |

**Usage in Agent Factory:**

The agent factory automatically:
- Caches all `NoisyLinear` modules from the policy network ([src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:59-65]())
- Calls `ResetNoise()` before action selection during training
- Switches network to `train()` or `eval()` mode appropriately

**Sources**: [src/RLMatrix/Utils/NoisyLinear.cs:1-53](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:58-65](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:176-199]()

---

### State Input Handling

RLMatrix supports both 1D vector states and 2D image states through the `OneOf<int, (int, int)>` type for state dimensions.

**State Type Mapping:**

| C# Type | `OneOf` Value | Network Input Shape | Use Case |
|---------|---------------|---------------------|----------|
| `float[]` | `int` (vector length) | `[batch_size, state_dim]` | Feature vectors, sensor data |
| `float[,]` | `(int, int)` (height, width) | `[batch_size, 1, height, width]` | Grayscale images, heatmaps |

The default network providers use pattern matching to handle both cases:

```csharp
var obsSize = obSize.Match<int>(
    intSize => intSize,                    // 1D case
    tupleSize => throw new Exception("...")  // 2D case requires different architecture
);
```

**Custom providers must handle both state types** or restrict `T` to a specific type.

**Sources**: [src/RLMatrix/GAIL/GAIL.cs:50-72]()

---

### Multi-Head Action Spaces

RLMatrix supports multi-head discrete action spaces where each head represents an independent discrete choice.

**Action Space Structure:**

```mermaid
graph TB
    subgraph "Multi-Head Q-Network Output"
        QNet["Q-Network<br/>Module&lt;Tensor, Tensor&gt;"] --> Reshape["reshape(batch, num_heads, actions_per_head)"]
        Reshape --> Head1["Head 1<br/>Q-values for actions [0..N1]"]
        Reshape --> Head2["Head 2<br/>Q-values for actions [0..N2]"]
        Reshape --> HeadK["Head K<br/>Q-values for actions [0..NK]"]
    end
    
    subgraph "Action Selection"
        Head1 --> Argmax1["argmax(dim=-1)"]
        Head2 --> Argmax2["argmax(dim=-1)"]
        HeadK --> ArgmaxK["argmax(dim=-1)"]
        
        Argmax1 --> Actions["actions[i] = [a1, a2, ..., aK]"]
        Argmax2 --> Actions
        ArgmaxK --> Actions
    end
```

**Example Configuration:**

```csharp
// 3 action heads with 4, 6, and 3 actions respectively
int[] ActionSizes = new int[] { 4, 6, 3 };

// Network output shape: [batch_size, 3, 6] 
// (assuming actions_per_head = max(ActionSizes))
// Each head selects one action independently
```

The action selection logic handles multi-head spaces by taking the argmax independently for each head ([src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:250-260]()).

**Sources**: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:26](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:250-268]()

---

## Network Integration with Training Infrastructure

### Network Lifecycle in Agent Factory

```mermaid
graph TB
    subgraph "Agent Factory Initialization"
        Options["PPOAgentOptions /<br/>DQNAgentOptions"]
        NetProvider["Network Provider<br/>(default or custom)"]
        Device["Device Selection<br/>CUDA if available, else CPU"]
        
        Options --> CreateNets["Create Networks<br/>actorNet, criticNet / policyNet, targetNet"]
        NetProvider --> CreateNets
        
        CreateNets --> ToDevice[".to(device)"]
        Device --> ToDevice
        
        ToDevice --> CreateOptim["Create Optimizers<br/>Adam(net.parameters(), lr, ...)"]
        Options --> CreateOptim
        
        CreateOptim --> CreateScheduler["Create LR Schedulers<br/>CyclicLR / StepLR"]
        Options --> CreateScheduler
    end
    
    subgraph "PPOOptimize / QOptimize"
        CreateNets --> Optimize["Optimization Module<br/>PPOOptimize&lt;T&gt; / QOptimize&lt;T&gt;"]
        CreateOptim --> Optimize
        CreateScheduler --> Optimize
        
        Optimize --> BackwardPass["loss.backward()<br/>optimizer.step()<br/>scheduler.step()"]
    end
    
    subgraph "Agent Instance"
        Optimize --> Agent["Agent Instance<br/>IDiscretePPOAgent&lt;T&gt; /<br/>ComposableQDiscreteAgent&lt;T&gt;"]
        ToDevice --> Agent
        CreateNets --> Agent
    end
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-64](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-98]()

---

### Optimizer Configuration

The agent factories automatically create Adam optimizers for the networks with hyperparameters from the options object.

**PPO Optimizer Configuration:**

| Network | Parameters | Hyperparameters |
|---------|------------|-----------------|
| Actor | `actorNet.parameters()` | `LR`, `AdamBeta1`, `AdamBeta2`, `AdamEpsilon`, `L2RegularizationWeight`, `UseAdamAmsgrad` |
| Critic | `criticNet.parameters()` | Same as actor (independent optimizers) |

**DQN Optimizer Configuration:**

| Network | Parameters | Hyperparameters |
|---------|------------|-----------------|
| Policy | `policyNet.parameters()` | `LR`, `AdamBeta1`, `AdamBeta2`, `AdamEpsilon`, `L2RegularizationWeight`, `UseAdamAmsgrad` |
| Target | Not optimized | Updated via soft updates from policy network |

**Optimizer Updates:**

The `QOptimize` class provides an `UpdateOptimizers` method that recreates the optimizer with a new learning rate scheduler ([src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:59-72]()):

```csharp
public void UpdateOptimizers(LRScheduler scheduler)
{
    Optimizer = torch.optim.Adam(
        PolicyNet.parameters(),
        lr: myOptions.LR,
        beta1: myOptions.AdamBeta1, beta2: myOptions.AdamBeta2,
        eps: myOptions.AdamEpsilon,
        weight_decay: myOptions.L2RegularizationWeight,
        amsgrad: myOptions.UseAdamAmsgrad);
    
    scheduler ??= new optim.lr_scheduler.impl.CyclicLR(...);
    LRScheduler = scheduler;
}
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:17-30](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:24-32](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:59-72]()

---

### Learning Rate Schedulers

By default, both PPO and DQN use `CyclicLR` schedulers for dynamic learning rate adjustment during training.

**Default Scheduler Configuration:**

```csharp
// PPO
var actorLrScheduler = new optim.lr_scheduler.impl.CyclicLR(
    actorOptimizer, 
    options.LR * 0.5f,    // base_lr
    options.LR * 2f,       // max_lr
    step_size_up: 10, 
    step_size_down: 10, 
    cycle_momentum: false
);

// DQN
var lrScheduler = new optim.lr_scheduler.impl.CyclicLR(
    optimizer, 
    options.LR * 0.5f,    // base_lr
    options.LR * 2f,       // max_lr
    step_size_up: 500, 
    step_size_down: 2000, 
    cycle_momentum: false
);
```

**Custom Schedulers:**

You can pass custom LR schedulers to the agent factories:
- For PPO: Not currently exposed in the factory API
- For DQN: `lrScheduler` parameter in `ComposeQAgent` ([src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16]())

For more details on learning rate scheduling, see [Learning Rate Scheduling](#11.2).

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:17](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:69]()

---

## GAIL Integration with Custom Networks

When using GAIL (Generative Adversarial Imitation Learning), custom network providers must be compatible with the discriminator network that augments rewards.

**GAIL Initialization Flow:**

```mermaid
graph TB
    subgraph "Agent Creation with GAIL"
        GAIL["GAIL&lt;T&gt; Instance<br/>(expertDemonstrations, options)"]
        Factory["PPOAgentFactory.ComposeDiscretePPOAgent()<br/>DiscreteQAgentFactory.ComposeQAgent()"]
        
        Factory --> Optimizer["PPOOptimize&lt;T&gt; /<br/>QOptimize&lt;T&gt;"]
        GAIL --> Optimizer
        
        Optimizer --> Initialize["GAIL.Initialise(<br/>stateSize, actionSize, bounds, device)"]
        Initialize --> DiscNet["GAIL Discriminator Network<br/>GAILDiscriminator1D / GAILDiscriminator2D"]
    end
    
    subgraph "Training Loop"
        ReplayBuffer["Replay Buffer<br/>(agent experiences)"]
        ExpertBuffer["Expert Demonstrations<br/>(expert experiences)"]
        
        ReplayBuffer --> OptimizeDisc["GAIL.OptimiseDiscriminator()"]
        ExpertBuffer --> OptimizeDisc
        
        OptimizeDisc --> Loss["BCE Loss<br/>(agent=0, expert=1)"]
        
        ReplayBuffer --> AugmentRewards["GAIL.AugmentRewards(<br/>states, actions, rewards)"]
        AugmentRewards --> ModifiedRewards["rewards + expertnessScore * rewardFactor"]
    end
```

**GAIL Compatibility Requirements:**

- Custom networks must produce compatible state/action representations
- GAIL discriminator expects states and actions as tensors concatenated on dim=1
- State dimensions must match between agent network and GAIL discriminator
- Action dimensions must match (discrete action indices or continuous action values)

The GAIL discriminator is initialized separately from the agent networks and creates its own architecture based on state/action dimensions ([src/RLMatrix/GAIL/GAIL.cs:50-83]()).

**Sources**: [src/RLMatrix/GAIL/GAIL.cs:35-83](), [src/RLMatrix/GAIL/GAIL.cs:85-125](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16]()

---

## Best Practices and Guidelines

### Network Architecture Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Use `Module<Tensor, Tensor>` as return type | Required by RLMatrix training infrastructure |
| Call `register_module()` for sub-modules | Ensures parameters are tracked by optimizers |
| Initialize weights appropriately | Poor initialization can prevent learning |
| Match output dimensions to action space | Mismatched dimensions cause runtime errors |
| Consider gradient flow | Deep networks may need residual connections or normalization |
| Test on small problems first | Verify architecture before scaling up |

### Performance Considerations

| Consideration | Impact | Recommendation |
|---------------|--------|----------------|
| Network depth | Increased forward/backward pass time | Start shallow (2-3 layers), add depth if needed |
| Network width | Memory usage scales quadratically | Balance capacity with memory constraints |
| Activation functions | ReLU is fast, others may be slower | Use ReLU unless specific need for alternatives |
| Noisy layers | Additional computation per forward pass | Only use when exploration via epsilon-greedy is insufficient |
| Recurrent layers | Sequential computation, slower | Use only when temporal dependencies are critical |
| Batch normalization | Faster convergence but overhead | Test with/without, may not always improve RL training |

### Common Pitfalls

1. **Incorrect output dimensions**: Network output shape must match `[batch, num_action_heads, actions_per_head]` for DQN or appropriate shape for PPO
2. **Forgetting device transfer**: Networks must be moved to the correct device (CPU/CUDA)
3. **Not handling both 1D and 2D states**: Custom providers should check `stateSize` type and handle appropriately
4. **Gradient explosion**: Use gradient clipping (handled by `PPOOptimize` and `QOptimize` automatically)
5. **Memory leaks**: Use `torch.NewDisposeScope()` in action selection functions to dispose tensors

**Sources**: [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:86-92](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:17-30]()

---

## Summary

Custom network architectures in RLMatrix are implemented through network provider interfaces:

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `IPPONetProvider<T>` | Creates actor-critic networks for PPO | `CreateActorNet()`, `CreateCriticNet()` |
| `IDQNNetProvider<T>` | Creates Q-networks for DQN | `CreateCriticNet()` |
| `PPONetProviderBase<T>` | Default fully-connected PPO networks | Supports RNN, configurable width/depth |
| `DQNNetProvider<T>` | Default DQN networks | Supports dueling, categorical, noisy variants |
| `NoisyLinear` | Parameter-space exploration | Alternative to epsilon-greedy |

The network provider abstracts architecture from training, allowing experimentation while maintaining compatibility with RLMatrix's optimization infrastructure, distributed training, and monitoring systems.

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565](), [src/RLMatrix/Utils/NoisyLinear.cs:1-53](), [src/RLMatrix/GAIL/GAIL.cs:1-198]()

---

# Page: Learning Rate Scheduling

# Learning Rate Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



## Purpose and Scope

This page documents the learning rate scheduling system in RLMatrix, which automatically adjusts the learning rate during training to improve convergence and final performance. Learning rate scheduling is a technique that modifies the learning rate of optimizers throughout the training process, typically starting with higher learning rates for faster initial learning and reducing them over time for fine-tuning.

This page covers the built-in scheduling mechanisms for both PPO and DQN agents. For information about configuring base learning rates and optimizer settings, see [PPO Configuration](#5.2) and [DQN Configuration](#6.2).

## Overview

RLMatrix implements learning rate scheduling through TorchSharp's `LRScheduler` interface. All agents use learning rate schedulers that automatically adjust the learning rate after each optimization step. The framework provides sensible defaults but allows customization when needed.

**Key characteristics:**

- **Automatic scheduling**: Learning rates adjust automatically during training without manual intervention
- **Per-network schedulers**: PPO agents maintain separate schedulers for actor and critic networks
- **Dashboard integration**: Current learning rates are tracked and visualized in real-time
- **TorchSharp integration**: Uses TorchSharp's native scheduler implementations

```mermaid
graph TB
    subgraph "PPO Agent"
        PPOOpt["PPOOptimize&lt;T&gt;"]
        ActorLR["actorLrScheduler<br/>(LRScheduler)"]
        CriticLR["criticLrScheduler<br/>(LRScheduler)"]
        ActorOpt["actorOptimizer<br/>(OptimizerHelper)"]
        CriticOpt["criticOptimizer<br/>(OptimizerHelper)"]
    end
    
    subgraph "DQN Agent"
        QOpt["QOptimize&lt;T&gt;"]
        DQNLR["LRScheduler"]
        DQNOpt["Optimizer<br/>(OptimizerHelper)"]
    end
    
    subgraph "Training Loop"
        OptStep["Optimize() called"]
        Step["scheduler.step()"]
    end
    
    subgraph "Dashboard"
        UpdateLR["DashboardProvider<br/>UpdateActorLearningRate()<br/>UpdateCriticLearningRate()<br/>UpdateLearningRate()"]
    end
    
    PPOOpt --> ActorLR
    PPOOpt --> CriticLR
    ActorLR --> ActorOpt
    CriticLR --> CriticOpt
    
    QOpt --> DQNLR
    DQNLR --> DQNOpt
    
    OptStep --> PPOOpt
    OptStep --> QOpt
    
    PPOOpt --> Step
    QOpt --> Step
    
    Step --> ActorLR
    Step --> CriticLR
    Step --> DQNLR
    
    ActorLR --> UpdateLR
    CriticLR --> UpdateLR
    DQNLR --> UpdateLR
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:24-25](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:17]()

## Default Scheduler: CyclicLR

RLMatrix uses **Cyclic Learning Rate (CyclicLR)** as the default scheduler for both PPO and DQN agents. CyclicLR varies the learning rate between a minimum and maximum value in a cyclical pattern, which has been shown to improve training stability and help escape local minima.

### Default Configuration

The default CyclicLR configuration differs between PPO and DQN:

| Agent Type | Base LR Range | Step Size Up | Step Size Down | Cycle Momentum |
|------------|---------------|--------------|----------------|----------------|
| **PPO** | `LR * 0.5` to `LR * 2.0` | 10 steps | 10 steps | False |
| **DQN** | `LR * 0.5` to `LR * 2.0` | 500 steps | 2000 steps | False |

**PPO Example** (shorter cycles for faster adaptation):
```csharp
// From PPOAgentFactory.cs
var actorLrScheduler = new optim.lr_scheduler.impl.CyclicLR(
    actorOptimizer, 
    options.LR * 0.5f,      // base_lr
    options.LR * 2f,        // max_lr
    step_size_up: 10,       // steps to increase LR
    step_size_down: 10,     // steps to decrease LR
    cycle_momentum: false);
```

**DQN Example** (longer cycles for more stability):
```csharp
// From DiscreteQAgentFactory.cs
var scheduler = new optim.lr_scheduler.impl.CyclicLR(
    optimizer, 
    options.LR * 0.5f,      // base_lr
    options.LR * 2f,        // max_lr
    step_size_up: 500,      // steps to increase LR
    step_size_down: 2000,   // steps to decrease LR
    cycle_momentum: false);
```

### Learning Rate Cycle Pattern

```mermaid
graph LR
    subgraph "Single Cycle (PPO: 20 steps, DQN: 2500 steps)"
        Start["LR * 0.5<br/>(base_lr)"]
        Increase["Increasing phase<br/>PPO: 10 steps<br/>DQN: 500 steps"]
        Peak["LR * 2.0<br/>(max_lr)"]
        Decrease["Decreasing phase<br/>PPO: 10 steps<br/>DQN: 2000 steps"]
        End["LR * 0.5<br/>(base_lr)"]
    end
    
    Start --> Increase
    Increase --> Peak
    Peak --> Decrease
    Decrease --> End
    End -.->|"Next cycle"| Start
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32]()

## PPO Learning Rate Scheduling

PPO agents use **dual schedulers**—one for the actor network and one for the critic network. This allows each network to adapt its learning rate independently, which is important because they may learn at different rates.

### Scheduler Lifecycle in PPO

```mermaid
sequenceDiagram
    participant Factory as PPOAgentFactory
    participant PPOOpt as PPOOptimize&lt;T&gt;
    participant ActorSched as actorLrScheduler
    participant CriticSched as criticLrScheduler
    participant Dashboard as DashboardProvider

    Factory->>PPOOpt: Create with schedulers
    Note over PPOOpt: actorLrScheduler<br/>criticLrScheduler
    
    loop Every Optimize() call
        PPOOpt->>PPOOpt: Perform actor updates
        PPOOpt->>ActorSched: get_last_lr()
        ActorSched-->>Dashboard: UpdateActorLearningRate()
        
        PPOOpt->>PPOOpt: Perform critic updates
        PPOOpt->>CriticSched: get_last_lr()
        CriticSched-->>Dashboard: UpdateCriticLearningRate()
        
        PPOOpt->>ActorSched: step()
        PPOOpt->>CriticSched: step()
        Note over ActorSched,CriticSched: Learning rates adjusted
    end
```

### Implementation Details

The schedulers are initialized in the factory and passed to `PPOOptimize`:

[src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-36]()

```csharp
var actorLrScheduler = new optim.lr_scheduler.impl.CyclicLR(...);
var criticlLrScheduler = new optim.lr_scheduler.impl.CyclicLR(...);
var PPOOptimize = new PPOOptimize<T>(..., actorLrScheduler, criticlLrScheduler, ...);
```

During optimization, schedulers are stepped after all training epochs:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()

```csharp
actorLrScheduler.step();
criticLrScheduler.step();
```

Learning rates are reported to the dashboard during the first epoch of optimization:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:515](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:538]()

### RNN and Minibatch Modes

The scheduler stepping behavior is consistent across all PPO modes:
- **RNN mode**: Schedulers stepped after masked sequence optimization [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:439-440]()
- **Minibatch mode**: Schedulers stepped after all minibatches processed [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()
- **Full-batch mode**: Schedulers stepped after full batch optimization [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:24-25](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:439-440](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()

## DQN Learning Rate Scheduling

DQN agents use a **single scheduler** for the policy network optimizer. The target network does not have its own optimizer and is updated through soft updates from the policy network.

### Scheduler Lifecycle in DQN

```mermaid
sequenceDiagram
    participant Factory as DiscreteQAgentFactory
    participant QOpt as QOptimize&lt;T&gt;
    participant Sched as LRScheduler
    participant Dashboard as DashboardProvider
    participant PolicyNet as policyNet

    Factory->>QOpt: Create with scheduler
    Note over QOpt: LRScheduler
    
    loop Every Optimize() call
        QOpt->>PolicyNet: Compute loss
        QOpt->>PolicyNet: optimizer.step()
        
        QOpt->>Sched: step()
        Note over Sched: Learning rate adjusted
        
        QOpt->>Sched: get_last_lr()
        Sched-->>Dashboard: UpdateLearningRate()
    end
```

### Implementation Details

The scheduler is created in the factory with longer cycles than PPO:

[src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32]()

```csharp
lrScheduler ??= new optim.lr_scheduler.impl.CyclicLR(
    optimizer, 
    options.LR * 0.5f, 
    options.LR * 2f, 
    step_size_up: 500,      // Longer cycle than PPO
    step_size_down: 2000,
    cycle_momentum: false);
```

During optimization, the scheduler is stepped after each batch update:

[src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:100]()

```csharp
LRScheduler.step();
```

Learning rate is reported to dashboard:

[src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:102]()

```csharp
DashboardProvider.Instance.UpdateLearningRate(LRScheduler.get_last_lr().FirstOrDefault());
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:17](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:100-102](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32]()

## Custom Schedulers

### Current Limitations

As of the current implementation, **custom scheduler support is limited**. The `UpdateOptimizers` method in `PPOOptimize` includes a note about this limitation:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:627-634]()

```csharp
// TODO: This should accept OneOf<LRScheduler, (LRScheduler actor, LRScheduler critic)> 
// when C# gets proper discriminated unions. For now, only null is supported.
if (scheduler != null)
{
    throw new NotImplementedException(
        "Custom schedulers not yet supported. This method should accept separate actor/critic schedulers " +
        "but C# lacks proper discriminated unions. Pass null to use default schedulers.");
}
```

### Providing Custom Schedulers (DQN)

For DQN agents, you can provide a custom scheduler through the factory:

[src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16]()

```csharp
public static ComposableQDiscreteAgent<T> ComposeQAgent(
    DQNAgentOptions options, 
    int[] ActionSizes, 
    OneOf<int, (int, int)> StateSizes, 
    IDQNNetProvider<T> netProvider = null, 
    LRScheduler lrScheduler = null,  // Custom scheduler here
    IGAIL<T> gail = null)
```

### Available TorchSharp Schedulers

While not extensively documented in the current codebase, TorchSharp provides several scheduler implementations you can use:

| Scheduler Type | Description | Use Case |
|----------------|-------------|----------|
| `CyclicLR` | Cycles learning rate between bounds | Default; helps escape local minima |
| `StepLR` | Reduces LR by factor at intervals | Simple scheduled reduction |
| `ExponentialLR` | Exponentially decays LR | Smooth continuous decay |
| `ReduceLROnPlateau` | Reduces when metric plateaus | Adaptive to training progress |
| `CosineAnnealingLR` | Cosine decay to minimum | Smooth annealing schedule |

These are available through the `torch.optim.lr_scheduler` namespace imported in the optimization classes.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16]()

## Scheduler Stepping Timing

Understanding when schedulers are stepped is important for predicting learning rate behavior:

```mermaid
graph TD
    subgraph "PPO Optimization Cycle"
        PPOStart["Optimize() called"]
        CheckBatch["Check batch size<br/>requirements met"]
        PPOEpochs["Loop: PPOEpochs times"]
        ActorUpdate["Actor network update"]
        CriticUpdate["Critic network update"]
        StepSched["actorLrScheduler.step()<br/>criticLrScheduler.step()"]
        ClearMem["replayBuffer.ClearMemory()"]
    end
    
    subgraph "DQN Optimization Cycle"
        DQNStart["Optimize() called"]
        CheckMem["Check memory size<br/>requirements met"]
        Sample["Sample batch from memory"]
        QUpdate["Q-network update"]
        StepDQN["LRScheduler.step()"]
    end
    
    PPOStart --> CheckBatch
    CheckBatch -->|"batch ready"| PPOEpochs
    PPOEpochs --> ActorUpdate
    ActorUpdate --> CriticUpdate
    CriticUpdate --> PPOEpochs
    PPOEpochs -->|"all epochs done"| StepSched
    StepSched --> ClearMem
    
    DQNStart --> CheckMem
    CheckMem -->|"memory ready"| Sample
    Sample --> QUpdate
    QUpdate --> StepDQN
```

**Key timing points:**

1. **PPO**: Scheduler stepped **once per `Optimize()` call**, after all PPO epochs complete [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602-603]()
2. **DQN**: Scheduler stepped **once per batch optimization** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:100]()
3. **Both**: Stepping occurs **regardless** of whether optimization actually occurred (e.g., if batch size requirements aren't met)

This means the scheduler progression is tied to optimization frequency, not raw environment steps.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:74-112]()

## Monitoring Learning Rates

Learning rates are automatically tracked and sent to the dashboard system for real-time visualization.

### Dashboard Integration

```mermaid
graph LR
    subgraph "Optimization Classes"
        PPOOpt["PPOOptimize&lt;T&gt;"]
        QOpt["QOptimize&lt;T&gt;"]
    end
    
    subgraph "Dashboard System"
        Provider["DashboardProvider.Instance"]
        Methods["UpdateActorLearningRate()<br/>UpdateCriticLearningRate()<br/>UpdateLearningRate()"]
    end
    
    subgraph "Dashboard UI"
        Blazor["Blazor Dashboard<br/>Real-time Charts"]
    end
    
    PPOOpt -->|"actor LR"| Methods
    PPOOpt -->|"critic LR"| Methods
    QOpt -->|"policy LR"| Methods
    
    Methods --> Provider
    Provider -->|"SignalR"| Blazor
```

### Implementation

Learning rates are retrieved and sent to dashboard during optimization:

**PPO:**
[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:515]()
```csharp
DashboardProvider.Instance.UpdateActorLearningRate(
    actorLrScheduler.get_last_lr().FirstOrDefault());
```

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:538]()
```csharp
DashboardProvider.Instance.UpdateCriticLearningRate(
    criticLrScheduler.get_last_lr().FirstOrDefault());
```

**DQN:**
[src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:102]()
```csharp
DashboardProvider.Instance.UpdateLearningRate(
    LRScheduler.get_last_lr().FirstOrDefault());
```

### Accessing Learning Rate Values

The `get_last_lr()` method returns an array of learning rates (one per parameter group). Most configurations use a single parameter group, so `.FirstOrDefault()` extracts the relevant value.

For more information on dashboard visualization and monitoring, see [Dashboard and Monitoring](#8).

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:515](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:538](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:102]()

## Learning Rate and Training Performance

### Why Cyclic Scheduling?

The default CyclicLR scheduler offers several advantages:

1. **Escape Local Minima**: Periodic increases in learning rate help the optimizer escape suboptimal solutions
2. **Fast Initial Learning**: Higher learning rates early in cycles enable rapid initial progress
3. **Fine-tuning**: Lower learning rates later in cycles allow precise optimization
4. **Regularization Effect**: Learning rate variation acts as a form of regularization

### Tuning Considerations

When adjusting learning rate schedules, consider:

| Adjustment | Effect | When to Use |
|------------|--------|-------------|
| Wider range (e.g., `0.3*LR` to `3*LR`) | More aggressive exploration | Difficult optimization landscapes |
| Narrower range (e.g., `0.8*LR` to `1.2*LR`) | More stable training | Near convergence |
| Longer cycles | Slower adaptation | Unstable training |
| Shorter cycles | Faster adaptation | Stable, fast-converging problems |

### Algorithm-Specific Differences

The different default cycle lengths reflect algorithmic requirements:

- **PPO (10/10 steps)**: Shorter cycles because PPO optimizes in batches of episodes, leading to fewer but larger updates
- **DQN (500/2000 steps)**: Longer cycles because DQN optimizes more frequently (every batch), requiring more stability

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:34-35](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:32]()

## Code Reference Summary

### Key Classes

| Class | File | Purpose |
|-------|------|---------|
| `PPOOptimize<T>` | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs]() | Manages PPO optimization with dual schedulers |
| `QOptimize<T>` | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs]() | Manages DQN optimization with single scheduler |
| `PPOAgentFactory<T>` | [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs]() | Creates PPO agents with default schedulers |
| `DiscreteQAgentFactory<T>` | [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs]() | Creates DQN agents with default scheduler |

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `actorLrScheduler.step()` | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:602]() | Advances actor learning rate schedule |
| `criticLrScheduler.step()` | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:603]() | Advances critic learning rate schedule |
| `LRScheduler.step()` | [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:100]() | Advances DQN learning rate schedule |
| `UpdateOptimizers()` | [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:608-639]() | Recreates optimizers with new schedulers |
| `get_last_lr()` | Multiple locations | Retrieves current learning rate value |

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:1-641](), [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:1-169](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565]()

---

# Page: Model Saving and Loading

# Model Saving and Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Networked/CartPole-v1-Client/Program.cs](examples/Networked/CartPole-v1-Client/Program.cs)
- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs](src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs)
- [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs](src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)

</details>



This document explains the model persistence system in RLMatrix, which enables saving and loading trained neural network weights for agents. Model persistence is essential for checkpointing during training, transferring learned policies, and deploying trained agents for inference.

For information about configuring agent hyperparameters and network architectures, see [PPO Configuration](#5.2) and [DQN Configuration](#6.2). For details on custom network architectures that can be saved/loaded, see [Custom Network Architectures](#11.1).

## Overview

RLMatrix provides model persistence through the `ISavable` interface, which is implemented by all agent types. The system supports:

- **File-based persistence** for local agents (PPO, DQN)
- **Server-side persistence** for remote agents via SignalR
- **Automatic RNN memory state clearing** on load for recurrent policies
- **TorchSharp serialization** of neural network weights and optimizer states

Model files store the complete state of the agent's neural networks, including:
- Actor network weights (for PPO)
- Critic network weights (for PPO)
- Q-network weights (for DQN)
- Target network weights (for DQN)
- Optimizer states (Adam optimizer parameters)

**Sources**: [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs:1-9]()

## Save and Load Interface

All agent types in RLMatrix implement save/load functionality through the `ISavable` interface. The specific API varies between local and remote agents.

### Local Agent API

Local agents (`LocalDiscretePPOAgent`, `LocalContinuousPPOAgent`, and their DQN counterparts) provide path-based persistence:

```
ValueTask SaveAsync(string path)
ValueTask LoadAsync(string path)
```

These methods directly serialize neural network state to disk at the specified file path.

### Remote Agent API

Remote agents (`RemoteDiscreteRolloutAgent`, `RemoteContinuousRolloutAgent`) provide parameterless methods that delegate to the server:

```
ValueTask Save()
ValueTask Load()
```

Additionally, remote agents expose path-based signatures for API compatibility, but these are not supported and fall back to server-side default paths.

### Rollout Agent API

Rollout agents (both local and remote) expose simplified save/load methods:

```
void Save(string path)  // or ValueTask Save() for remote
void Load(string path)  // or ValueTask Load() for remote
```

**Sources**: [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:259-304](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-88]()

## Save/Load Architecture

The following diagram shows the class hierarchy and how save/load operations flow through different agent types:

```mermaid
graph TB
    ISavable["ISavable Interface<br/>Save(path)<br/>Load(path)"]
    
    subgraph "Local Agents"
        LocalDiscretePPO["LocalDiscretePPOAgent<T><br/>IDiscreteProxy"]
        LocalContinuousPPO["LocalContinuousPPOAgent<T><br/>IContinuousProxy"]
        UnderlyingPPO["IDiscretePPOAgent<T><br/>IContinuousPPOAgent<T><br/>(underlying agent)"]
        TorchNet["TorchSharp Networks<br/>Actor/Critic/Q-Net"]
    end
    
    subgraph "Remote Agents"
        RemoteDiscrete["RemoteDiscreteRolloutAgent<T>"]
        RemoteContinuous["RemoteContinuousRolloutAgent<T>"]
        SignalRHub["SignalR Hub Connection<br/>InvokeAsync('Save')<br/>InvokeAsync('Load')"]
        ServerAgent["Server-side Agent<br/>(RLMatrix.Server)"]
    end
    
    subgraph "Godot Integration"
        TrainingManager["TrainingManagerBaseDiscrete<br/>SaveModel(path)<br/>LoadModel(path)"]
        RolloutAgent["LocalDiscreteRolloutAgent<br/>Save(path)<br/>Load(path)"]
    end
    
    ISavable --> LocalDiscretePPO
    ISavable --> LocalContinuousPPO
    ISavable --> UnderlyingPPO
    
    LocalDiscretePPO -->|"delegates to"| UnderlyingPPO
    LocalContinuousPPO -->|"delegates to"| UnderlyingPPO
    UnderlyingPPO -->|"serializes"| TorchNet
    
    RemoteDiscrete -->|"SignalR invoke"| SignalRHub
    RemoteContinuous -->|"SignalR invoke"| SignalRHub
    SignalRHub -->|"remote call"| ServerAgent
    ServerAgent -->|"delegates to"| UnderlyingPPO
    
    TrainingManager --> RolloutAgent
    RolloutAgent --> LocalDiscretePPO
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:14-309](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109]()

## Local Model Persistence

Local agents save models directly to the file system. The proxy agent pattern ensures that RNN memory states are properly managed during save/load operations.

### Save Operation

When saving a local agent:

1. The `LocalDiscretePPOAgent` or `LocalContinuousPPOAgent` proxy receives the save request
2. The proxy delegates to the underlying `IDiscretePPOAgent` or `IContinuousPPOAgent`
3. The underlying agent serializes TorchSharp neural network state to the specified path
4. The optimizer state is included in the saved checkpoint

Example usage:

```csharp
var agent = new LocalDiscreteRolloutAgent<float[]>(options, environments);

// Save after training
await agent.Save("checkpoints/model_episode_1000.pt");
```

### Load Operation

When loading a local agent:

1. The proxy receives the load request with a file path
2. The proxy delegates to the underlying agent's `Load(path)` method
3. TorchSharp deserializes the neural network weights from disk
4. **The proxy clears the `memoriesStore` dictionary** to reset RNN hidden states

The memory clearing step is critical for recurrent policies, as loaded networks should start with fresh hidden states rather than stale memory from previous training sessions.

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-40](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:28-90]()

## Remote Model Persistence

Remote agents handle model persistence differently because the neural networks reside on the server rather than the client machine.

### Remote Save Flow

```mermaid
sequenceDiagram
    participant Client as "RemoteRolloutAgent"
    participant SignalR as "HubConnection"
    participant Server as "RLMatrix.Server Hub"
    participant Agent as "Server-side Agent"
    participant Disk as "File System"
    
    Client->>Client: "Save() called"
    Client->>SignalR: "InvokeAsync('Save')"
    SignalR->>Server: "SignalR message"
    Server->>Agent: "Delegate to agent"
    Agent->>Disk: "Serialize TorchSharp model"
    Disk-->>Agent: "Success"
    Agent-->>Server: "Complete"
    Server-->>SignalR: "Response"
    SignalR-->>Client: "Task complete"
```

**Sources**: [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:262-277]()

### Remote Load Flow

```mermaid
sequenceDiagram
    participant Client as "RemoteRolloutAgent"
    participant SignalR as "HubConnection"
    participant Server as "RLMatrix.Server Hub"
    participant Agent as "Server-side Agent"
    participant Disk as "File System"
    
    Client->>Client: "Load() called"
    Client->>SignalR: "InvokeAsync('Load')"
    SignalR->>Server: "SignalR message"
    Server->>Agent: "Delegate to agent"
    Agent->>Disk: "Deserialize TorchSharp model"
    Disk-->>Agent: "Model weights"
    Agent->>Agent: "Clear RNN memories"
    Agent-->>Server: "Complete"
    Server-->>SignalR: "Response"
    SignalR-->>Client: "Task complete"
```

**Sources**: [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:268-274]()

### Path Parameter Limitation

Remote agents expose path-based save/load methods for API compatibility with local agents, but these are not supported:

[src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:277-304]()

When called with a path parameter:
1. The method prints `"Path not supported in remote agent."`
2. The parameterless version is invoked instead
3. The server uses its default save/load location

This design ensures that the server controls where models are stored, preventing client-side path injection attacks and centralizing model management.

**Sources**: [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:277-304](), [src/RLMatrix.Remote/RemoteDiscreteRolloutAgent.cs:279-307]()

## RNN Memory State Management

For agents using recurrent neural networks (`useRNN: true` in `PPOAgentOptions`), the proxy agents maintain a `memoriesStore` dictionary that maps environment GUIDs to RNN hidden states:

```csharp
private Dictionary<Guid, (Tensor?, Tensor?)?> memoriesStore = new();
```

### Memory Clearing on Load

When a model is loaded, the `memoriesStore` is explicitly cleared:

[src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-40]()

This ensures that:
- Loaded models start with fresh RNN hidden states
- No stale memory from previous training sessions interferes with the new session
- Episode boundaries are properly respected

### Memory Reset on Episode Completion

The `ResetStates` method is called when environments complete episodes:

[src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:57-74]()

For each completed episode:
1. The environment's GUID is identified
2. The corresponding memory entry is set to `(null, null)`
3. The RNN will initialize fresh hidden states on the next step

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:19-74](), [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:19-84]()

## Godot Integration

The Godot integration package provides high-level save/load methods through the `TrainingManagerBaseDiscrete` class:

[src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:20-27]()

These methods wrap the underlying rollout agent's save/load functionality, providing a simple API for game developers:

```csharp
public class MyTrainingManager : TrainingManagerBaseDiscrete<MyEnv, float[]>
{
    public override void _Process(double delta)
    {
        if (Input.IsActionJustPressed("save_model"))
        {
            SaveModel("models/my_agent.pt");
        }
        
        if (Input.IsActionJustPressed("load_model"))
        {
            LoadModel("models/my_agent.pt");
        }
    }
}
```

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109]()

## Model File Format

RLMatrix uses TorchSharp's native serialization format for model files. The files typically have a `.pt` extension and contain:

| Component | Description |
|-----------|-------------|
| **Actor Network** | Policy network weights and biases (PPO) |
| **Critic Network** | Value function network weights and biases (PPO) |
| **Q-Network** | Q-value network weights and biases (DQN) |
| **Target Network** | Target Q-network weights and biases (DQN, if applicable) |
| **Optimizer State** | Adam optimizer momentum and variance parameters |
| **Network Architecture** | Implicit in the loaded agent's configuration |

**Note**: The network architecture (width, depth, layer types) is **not** stored in the model file. The agent must be initialized with the same `PPOAgentOptions` or `DQNAgentOptions` used during training before loading the model.

## Best Practices

### Checkpoint Naming

Use descriptive filenames that include training progress:

```csharp
await agent.Save($"checkpoints/ppo_episode_{episodeCount}.pt");
await agent.Save($"checkpoints/dqn_step_{totalSteps}_reward_{avgReward:F2}.pt");
```

### Save Frequency

Balance between checkpoint frequency and disk I/O overhead:

| Training Phase | Recommended Frequency |
|----------------|----------------------|
| **Early Training** | Every 100-500 episodes |
| **Stable Training** | Every 1000-5000 episodes |
| **Near Convergence** | Every 10000 episodes |
| **Best Model** | Save when new reward milestone achieved |

### Configuration Consistency

Always use the same `PPOAgentOptions` or `DQNAgentOptions` when loading a model:

```csharp
// Training
var options = new PPOAgentOptions(
    width: 512,
    depth: 2,
    useRNN: true,
    // ... other parameters
);
var agent = new LocalDiscreteRolloutAgent<float[]>(options, environments);
await agent.Save("model.pt");

// Inference - MUST use identical options
var inferenceOptions = new PPOAgentOptions(
    width: 512,  // Same width
    depth: 2,    // Same depth
    useRNN: true // Same RNN setting
    // ... other parameters
);
var inferenceAgent = new LocalDiscreteRolloutAgent<float[]>(inferenceOptions, environments);
await inferenceAgent.Load("model.pt");
```

### Error Handling

Wrap save/load operations in try-catch blocks for robust error handling:

```csharp
try
{
    await agent.Save("checkpoints/model.pt");
    Console.WriteLine("Model saved successfully");
}
catch (Exception ex)
{
    Console.WriteLine($"Failed to save model: {ex.Message}");
}
```

### Remote Training Considerations

For remote training:
- The server controls model storage location
- Use the parameterless `Save()` and `Load()` methods
- Coordinate with server administrators for model file access
- Consider using the dashboard's remote control commands for save/load operations (see [Dashboard Features](#8.2))

**Sources**: [src/RLMatrix.Remote/RemoteContinuousRolloutAgent.cs:259-304](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:28-88]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg](examples/Godot/BallBalance/.godot/editor/scene.tscn-editstate-78c237d4bfdb4e1d02e0b5f38ddfd8bd.cfg)
- [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs](examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs)
- [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs](examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs)
- [examples/Godot/BallBalance/project.godot](examples/Godot/BallBalance/project.godot)
- [examples/Godot/BallBalance/scene.tscn](examples/Godot/BallBalance/scene.tscn)
- [src/RLMatrix.Toolkit/AdditionalFiles.cs](src/RLMatrix.Toolkit/AdditionalFiles.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



This page documents performance optimization strategies and configurations for RLMatrix training pipelines. It covers batch sizing, GPU utilization, memory management, multi-environment parallelization, observation pooling, and algorithm-specific optimizations. For algorithm-specific hyperparameters, see [PPO Configuration](#5.2) and [DQN Configuration](#6.2). For network architecture customization, see [Custom Network Architectures](#11.1).

---

## Batch Size and Minibatching

### Batch Size Configuration

The `batchSize` parameter in `PPOAgentOptions` and `DQNAgentOptions` controls how many episodes must be completed before model optimization occurs. This is the primary lever for balancing sample efficiency and training stability.

| Parameter | Type | Impact |
|-----------|------|--------|
| `batchSize` | `int` | Number of episodes to collect before optimization |
| Memory Usage | Higher | Larger batches require more GPU memory |
| Training Stability | Higher | Larger batches provide more stable gradient estimates |
| Training Speed | Lower | Larger batches mean less frequent updates |
| Wall-clock Time | Variable | Depends on environment complexity and parallelization |

**Example Configuration:**
```csharp
var options = new PPOAgentOptions(
    batchSize: 64,        // Collect 64 episodes before optimizing
    memorySize: 10000,
    // ... other parameters
);
```

The optimization loop only executes when `replayBuffer.NumEpisodes >= myOptions.BatchSize` as seen in [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:432-433]().

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-445]()

### Minibatching

Minibatching splits large batches into smaller chunks during the optimization phase, enabling better GPU utilization and more frequent parameter updates within each epoch. This is particularly beneficial when using large batch sizes.

```mermaid
graph TB
    subgraph "Without Minibatching"
        FullBatch["Full Batch<br/>(e.g., 64 episodes)"]
        FullOptim["Single Optimization<br/>Pass per Epoch"]
        FullBatch --> FullOptim
    end
    
    subgraph "With Minibatching"
        LargeBatch["Full Batch<br/>(e.g., 64 episodes)"]
        MB1["Minibatch 1<br/>(16 episodes)"]
        MB2["Minibatch 2<br/>(16 episodes)"]
        MB3["Minibatch 3<br/>(16 episodes)"]
        MB4["Minibatch 4<br/>(16 episodes)"]
        
        LargeBatch --> MB1
        LargeBatch --> MB2
        LargeBatch --> MB3
        LargeBatch --> MB4
        
        MB1 --> Optim1["Optimize"]
        MB2 --> Optim2["Optimize"]
        MB3 --> Optim3["Optimize"]
        MB4 --> Optim4["Optimize"]
    end
```

**Configuration:**

Set `MinibatchSize` in `PPOAgentOptions`:

```csharp
var options = new PPOAgentOptions(
    batchSize: 64,
    MinibatchSize: 16  // Split into 4 minibatches of 16 episodes each
);
```

The minibatching logic is implemented in [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:468-544]() and includes:
- Index shuffling at the start of each epoch ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:476]())
- Sequential minibatch extraction ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:479-482]())
- Per-minibatch gradient updates ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:503-506]())

**When to Use Minibatching:**

| Scenario | Recommendation |
|----------|---------------|
| Small batch size (< 32) | Disable (set `MinibatchSize = 1`) |
| Large batch size (≥ 64) | Enable with `MinibatchSize = 16-32` |
| GPU memory limited | Enable to reduce memory spikes |
| Training instability | Enable for more frequent updates |

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:447-597]()

---

## Multi-Environment Parallelization

Running multiple environments in parallel is the most effective way to accelerate training. RLMatrix's rollout agents manage multiple environment instances and batch their interactions for efficient GPU inference.

```mermaid
graph TB
    subgraph "LocalDiscreteRolloutAgent"
        RolloutAgent["LocalDiscreteRolloutAgent&lt;TState&gt;"]
        EnvDict["_environments<br/>Dictionary&lt;Guid, IEnvironmentAsync&gt;"]
        EpisodeDict["_ennvPairs<br/>Dictionary&lt;Guid, Episode&lt;TState&gt;&gt;"]
        ProxyAgent["_agent<br/>IDiscreteProxy"]
    end
    
    subgraph "Parallel State Collection"
        Env1["Environment 1<br/>Guid: xxx-1"]
        Env2["Environment 2<br/>Guid: xxx-2"]
        EnvN["Environment N<br/>Guid: xxx-N"]
        
        StateTask1["GetStateAsync()"]
        StateTask2["GetStateAsync()"]
        StateTaskN["GetStateAsync()"]
        
        Env1 --> StateTask1
        Env2 --> StateTask2
        EnvN --> StateTaskN
        
        StateTask1 --> WhenAll["Task.WhenAll()"]
        StateTask2 --> WhenAll
        StateTaskN --> WhenAll
    end
    
    subgraph "Batched Action Selection"
        WhenAll --> StateList["List&lt;(Guid, TState)&gt;"]
        StateList --> BatchSelect["SelectActionsBatchAsync()"]
        BatchSelect --> ActionDict["Dictionary&lt;Guid, int[]&gt;"]
    end
    
    RolloutAgent --> EnvDict
    EnvDict --> Env1
    EnvDict --> Env2
    EnvDict --> EnvN
    
    ActionDict --> Env1
    ActionDict --> Env2
    ActionDict --> EnvN
```

### Implementation Details

The `Step` method in rollout agents orchestrates parallel environment execution:

1. **State Collection** ([src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:52-58]()):
   - Launches async tasks for all environments
   - Collects states concurrently using `Task.WhenAll`

2. **Batch Action Selection** ([src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:60-61]()):
   - Sends all states to the agent in a single batch
   - Agent processes all states in one GPU forward pass

3. **Parallel Environment Steps** ([src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:63-72]()):
   - Executes actions across all environments concurrently
   - Collects rewards and done flags

4. **Transition Collection** ([src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:82-108]()):
   - Builds episode histories per environment
   - Ships completed episodes to replay buffer

### Performance Considerations

| Factor | Impact | Recommendation |
|--------|--------|----------------|
| **Number of Environments** | Linear speedup (up to GPU/CPU saturation) | Start with 16-100 environments |
| **Environment Complexity** | CPU-bound if physics-heavy | Increase environments to saturate CPU |
| **State Size** | GPU memory consumption | Monitor VRAM usage with large state spaces |
| **Action Selection Overhead** | Amortized across batch | Batching is critical for efficiency |

**Example from BallBalance:**

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:35-41]() instantiates 100 parallel environments:
- Each environment runs independently
- States are collected in parallel
- Agent performs batched inference for all 100 environments simultaneously

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:50-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:39-129](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:44-88]()

---

## Observation Pooling

Observation pooling creates temporal windows of observations, reducing the frequency of agent inference while maintaining environmental fidelity. This is particularly effective when the environment simulation is cheaper than neural network inference.

```mermaid
graph LR
    subgraph "Without Pooling (Rate = 1)"
        EnvStep1["Env Step 1"]
        Agent1["Agent Inference"]
        EnvStep2["Env Step 2"]
        Agent2["Agent Inference"]
        EnvStep3["Env Step 3"]
        Agent3["Agent Inference"]
        
        EnvStep1 --> Agent1
        Agent1 --> EnvStep2
        EnvStep2 --> Agent2
        Agent2 --> EnvStep3
        EnvStep3 --> Agent3
    end
    
    subgraph "With Pooling (Rate = 10)"
        GhostStep1["Ghost Step 1-9<br/>(repeat last action)"]
        BufferObs["Observation Buffer<br/>[obs1, obs2, ..., obs10]"]
        AgentInfer["Agent Inference<br/>(10x less frequent)"]
        RealStep["Real Step 10"]
        
        GhostStep1 --> BufferObs
        BufferObs --> RealStep
        RealStep --> AgentInfer
    end
```

### RLMatrixPoolingHelper

The pooling helper ([src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()) manages:
- Observation buffer queue (FIFO with fixed capacity)
- Reward accumulation across ghost steps
- Last action caching for ghost step execution

**Key Methods:**

| Method | Purpose | When Called |
|--------|---------|-------------|
| `CollectObservation(reward)` | Add observation to buffer, accumulate reward | Every environment step |
| `GetPooledObservations()` | Return flattened concatenated observations | When agent needs state |
| `GetAndResetAccumulatedReward()` | Return summed reward, reset accumulator | After real step |
| `SetAction(action)` | Cache action for ghost steps | After agent inference |
| `GetLastAction()` | Retrieve cached action | During ghost steps |

### Ghost Steps

Ghost steps are intermediate simulation steps where the environment repeats the last action without consulting the agent:

[examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:108-119]() demonstrates ghost step execution:
```csharp
public void GhostStep()
{
    if (IsHardDone() || IsSoftDone())
        return;

    if (poolingHelper.HasAction)
    {
        ApplyActions(poolingHelper.GetLastAction());
    }
    float reward = CalculateReward();
    poolingHelper.CollectObservation(reward);
}
```

### Configuration

In BallBalanceEnv, pooling is configured during initialization:

[examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-42]():
```csharp
public void Initialize(int poolingRate = 1)
{
    this.poolingRate = poolingRate;
    poolingHelper = new RLMatrixPoolingHelper(
        poolingRate, 
        ContinuousActionBounds.Length, 
        GetObservations
    );
    StateSize = poolingRate * 8;  // State size multiplies by pooling rate
    // ...
}
```

The training manager coordinates ghost vs real steps:

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156]():
```csharp
private void PerformStep()
{
    if (stepCounter % poolingRate == poolingRate - 1)
    {
        // Real step: pause simulation, consult agent
        var cacheScale = Engine.TimeScale;
        Engine.TimeScale = 0f;
        myAgent.StepSync(true);
        Engine.TimeScale = cacheScale;
    }
    else
    {
        // Ghost step: repeat last action
        foreach (var env in myEnvs)
        {
            env.GhostStep();
        }
    }
    stepCounter = (stepCounter + 1) % poolingRate;
}
```

### Performance Impact

| Pooling Rate | Agent Inference Frequency | State Size | Training Speed |
|--------------|---------------------------|------------|----------------|
| 1 (disabled) | Every step | Base | Baseline |
| 5 | Every 5 steps | 5x base | ~3-4x faster |
| 10 | Every 10 steps | 10x base | ~6-8x faster |
| 20 | Every 20 steps | 20x base | ~10-15x faster |

**Trade-offs:**
- **Pros:** Dramatically reduces agent overhead; maintains environmental fidelity
- **Cons:** Increases state size (more GPU memory); action changes are delayed
- **Best For:** Environments where simulation is fast and agent inference is the bottleneck

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:13-119](), [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:136-156](), [src/RLMatrix.Toolkit/AdditionalFiles.cs:7-96]()

---

## GPU Utilization

RLMatrix uses TorchSharp for GPU-accelerated neural network operations. Efficient GPU utilization requires proper device management, tensor batching, and memory handling.

```mermaid
graph TB
    subgraph "CPU Domain"
        States["States<br/>(C# arrays)"]
        Actions["Actions<br/>(C# arrays)"]
        Rewards["Rewards<br/>(C# floats)"]
    end
    
    subgraph "GPU Transfer"
        StateTensor["StateBatchToTensor()"]
        ActionTensor["torch.tensor()"]
        States --> StateTensor
        Actions --> ActionTensor
    end
    
    subgraph "GPU Compute"
        Device["myDevice<br/>(torch.CUDA/CPU)"]
        StateTensor --> Device
        ActionTensor --> Device
        
        ActorForward["actorNet.forward()"]
        CriticForward["criticNet.forward()"]
        
        Device --> ActorForward
        Device --> CriticForward
        
        ActorForward --> Loss["Loss Computation"]
        CriticForward --> Loss
        
        Loss --> Backward["backward()"]
        Backward --> Optimize["optimizer.step()"]
    end
    
    subgraph "Memory Management"
        DisposeScope["torch.NewDisposeScope()"]
        Optimize --> DisposeScope
    end
```

### Device Selection

Device is configured during agent initialization and passed to all TorchSharp operations. The device determines whether computations run on CPU or GPU:

```csharp
var options = new PPOAgentOptions(
    // ... other parameters
);
var agent = new LocalDiscretePPOAgent<float[]>(
    options, 
    actionSize, 
    stateSize
);
// Device is determined automatically by TorchSharp (CUDA if available)
```

All tensor operations explicitly specify the device, e.g., [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:53-54]():
```csharp
stateBatch = Utilities<T>.StateBatchToTensor(batchStates, device);
// ... 
using (var discreteActionBatch = torch.tensor(batchDiscreteActions, torch.int64, device: device))
```

### Tensor Batching

Efficient GPU utilization requires minimizing transfers and maximizing batch sizes:

1. **State Batching** ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:45-59]()):
   - Unpacks all transitions at once
   - Creates single large state tensor for entire batch
   - Single GPU transfer for all states

2. **Forward Pass Batching**:
   - Actor network processes all states in one forward pass
   - Critic network processes all states in one forward pass
   - GPU parallelizes across batch dimension

3. **Gradient Accumulation**:
   - Loss computed across entire batch
   - Single backward pass
   - Gradient averaging automatic in batch operations

### Memory Management with Dispose Scopes

TorchSharp tensors must be explicitly disposed to prevent GPU memory leaks. RLMatrix uses dispose scopes extensively:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:450-599]() shows nested scope pattern:
```csharp
using (var scope = torch.NewDisposeScope())
{
    // Outer scope for entire optimization
    
    for (int epoch = 0; epoch < myOptions.PPOEpochs; epoch++)
    {
        using (var actorScope = torch.NewDisposeScope())
        {
            // Actor update tensors disposed here
        }
        
        using (var criticScope = torch.NewDisposeScope())
        {
            // Critic update tensors disposed here
        }
    }
}
```

**Dispose Scope Strategy:**
- Outer scope for batch-level tensors (kept across epochs)
- Inner scopes for per-epoch tensors (disposed immediately)
- Explicit `.detach()` for tensors that must persist ([src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:224-225]())

### GPU Memory Optimization Tips

| Strategy | Implementation | Impact |
|----------|----------------|--------|
| Use dispose scopes | Wrap tensor operations in `using (torch.NewDisposeScope())` | Prevents memory leaks |
| Detach old policy | `.detach()` on old policy before training loop | Reduces gradient graph |
| Minibatching | Split large batches into smaller chunks | Reduces peak memory |
| Clear replay buffer | `replayBuffer.ClearMemory()` after optimization | Frees CPU memory |
| Gradient clipping | `torch.nn.utils.clip_grad_norm_()` | Prevents gradient explosion |

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:207-606]()

---

## Memory Management Strategies

Beyond GPU memory, CPU memory management is critical for long-running training sessions, especially in evaluation mode.

### Replay Buffer Management

The replay buffer is cleared after each optimization cycle:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:605]():
```csharp
replayBuffer.ClearMemory();
```

This prevents unbounded memory growth as episodes accumulate.

### Evaluation Mode Memory Cleanup

When running in evaluation mode (`isTraining=false`), transitions accumulate without optimization. RLMatrix implements periodic cleanup:

[src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:128-137]():
```csharp
if (!isTraining)
{
    // Periodic cleanup to prevent memory leaks in evaluation mode
    if (_agent is IHasMemory<TState> memoryAgent &&
        memoryAgent.Memory.Length > 10000)
    {
        memoryAgent.Memory.ClearMemory();
    }
    return;
}
```

This clears the replay buffer when it exceeds 10,000 transitions in evaluation mode, preventing unbounded growth.

### Transition Collection Cleanup

After shipping completed episodes, transition containers are cleared:

[src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:119-124]():
```csharp
// Always clear transitions regardless of training mode
#if NET8_0_OR_GREATER
transitionsToShip.Clear();
#else
transitionsToShip = new ConcurrentBag<TransitionPortable<TState>>();
#endif
```

### Memory Profiling Checklist

For long-running training sessions, monitor:
- **GPU Memory:** Use `nvidia-smi` to track VRAM usage
- **CPU Memory:** Monitor process memory in task manager
- **Replay Buffer Size:** `Memory.Length` property
- **Episode Count:** Number of completed episodes in buffer
- **Tensor Count:** Number of active TorchSharp tensors (if debugging leaks)

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:110-140](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:100-129](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

---

## Network Architecture Considerations

Neural network architecture significantly impacts training performance and quality. RLMatrix provides configuration options for width and depth.

### Width and Depth Configuration

| Parameter | Description | Performance Impact | Quality Impact |
|-----------|-------------|-------------------|----------------|
| `width` | Number of neurons per hidden layer | Higher width = more computation per layer | Larger capacity for complex functions |
| `depth` | Number of hidden layers | More layers = deeper computation graph | Better feature abstraction |

**Example:**
```csharp
var options = new PPOAgentOptions(
    width: 128,   // 128 neurons per layer
    depth: 2,     // 2 hidden layers
    // ...
);
```

### Architectural Trade-offs

```mermaid
graph TB
    subgraph "Shallow Wide Network"
        Input1["Input<br/>(State)"]
        Hidden1["Hidden Layer 1<br/>(512 neurons)"]
        Output1["Output<br/>(Actions/Values)"]
        
        Input1 --> Hidden1
        Hidden1 --> Output1
        
        Note1["+ Fast forward pass<br/>+ Simple gradient flow<br/>- Limited abstraction"]
    end
    
    subgraph "Deep Narrow Network"
        Input2["Input<br/>(State)"]
        Hidden2a["Hidden Layer 1<br/>(64 neurons)"]
        Hidden2b["Hidden Layer 2<br/>(64 neurons)"]
        Hidden2c["Hidden Layer 3<br/>(64 neurons)"]
        Hidden2d["Hidden Layer 4<br/>(64 neurons)"]
        Output2["Output<br/>(Actions/Values)"]
        
        Input2 --> Hidden2a
        Hidden2a --> Hidden2b
        Hidden2b --> Hidden2c
        Hidden2c --> Hidden2d
        Hidden2d --> Output2
        
        Note2["+ Better abstraction<br/>+ Hierarchical features<br/>- Slower forward pass<br/>- Gradient challenges"]
    end
```

### Recommended Starting Points

| Environment Complexity | Width | Depth | Rationale |
|------------------------|-------|-------|-----------|
| Simple (CartPole) | 64 | 2 | Minimal capacity needed |
| Moderate (BallBalance) | 128 | 2 | Balanced performance/quality |
| Complex (3D navigation) | 256 | 3 | More abstraction needed |
| Very Complex (visual) | 512+ | 3-4 | High-dimensional inputs |

### Computational Cost Scaling

Forward pass cost scales approximately as:
- **Cost ∝ width² × depth** (for dense layers)
- Doubling width quadruples computation per layer
- Doubling depth doubles total computation

For training:
- Backward pass roughly same cost as forward pass
- Optimizer updates scale with total parameters (width × depth)

**Sources:** The architecture parameters are defined in `PPOAgentOptions` and `DQNAgentOptions` throughout the codebase.

---

## Gradient Clipping

Gradient clipping prevents exploding gradients during training, which is critical for stability in reinforcement learning.

RLMatrix applies gradient norm clipping after every backward pass:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:261-262]():
```csharp
actorLoss.backward();
torch.nn.utils.clip_grad_norm_(actorNet.parameters(), myOptions.ClipGradNorm);
actorOptimizer.step();
```

And for the critic:

[src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:286-288]():
```csharp
criticLoss.backward();
torch.nn.utils.clip_grad_norm_(criticNet.parameters(), myOptions.ClipGradNorm);
criticOptimizer.step();
```

### Configuration

The `ClipGradNorm` parameter in `PPOAgentOptions`:

```csharp
var options = new PPOAgentOptions(
    ClipGradNorm: 0.5f,  // Clip gradients with norm > 0.5
    // ...
);
```

**Typical Values:**
- **0.5 - 1.0:** Conservative, for stable training
- **1.0 - 5.0:** Standard range for most tasks
- **5.0+:** Permissive, only clip extreme outliers

**When to Adjust:**
- **Decrease:** If training is unstable or loss spikes occur
- **Increase:** If gradients are consistently clipped (check metrics)
- **Monitor:** Gradient norms via custom logging if implementing custom networks

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:261-262](), [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:286-288]()

---

## Training vs Evaluation Mode

Separating training and evaluation modes prevents unnecessary computation and memory accumulation during inference-only runs.

### Mode Configuration

The `Step` and `StepSync` methods accept an `isTraining` parameter:

```csharp
// Training mode
await myAgent.Step(isTraining: true);

// Evaluation mode
await myAgent.Step(isTraining: false);
```

### Mode-Specific Behavior

```mermaid
graph TB
    subgraph "Training Mode (isTraining=true)"
        T_Collect["Collect Transitions"]
        T_Upload["UploadTransitionsAsync()"]
        T_Optimize["OptimizeModelAsync()"]
        T_Dashboard["Dashboard Updates"]
        
        T_Collect --> T_Upload
        T_Upload --> T_Optimize
        T_Optimize --> T_Dashboard
    end
    
    subgraph "Evaluation Mode (isTraining=false)"
        E_Collect["Collect Transitions"]
        E_Skip1["Skip UploadTransitionsAsync()"]
        E_Skip2["Skip OptimizeModelAsync()"]
        E_Cleanup["Periodic Memory Cleanup"]
        
        E_Collect --> E_Skip1
        E_Skip1 --> E_Skip2
        E_Skip2 --> E_Cleanup
    end
```

Implementation in [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-139]():

```csharp
if (transitionsToShip.Count > 0)
{
    if (isTraining)
    {
        await _agent.UploadTransitionsAsync(transitionsToShip.ToList());
    }
    // Always clear transitions regardless of training mode
}

// ... reset states ...

if (!isTraining)
{
    // Periodic cleanup to prevent memory leaks in evaluation mode
    if (_agent is IHasMemory<TState> memoryAgent &&
        memoryAgent.Memory.Length > 10000)
    {
        memoryAgent.Memory.ClearMemory();
    }
    return;  // Skip optimization
}

await _agent.OptimizeModelAsync();
```

### Evaluation Mode Optimizations

| Operation | Training Mode | Evaluation Mode |
|-----------|---------------|-----------------|
| Transition upload | Enabled | Disabled |
| Model optimization | Enabled | Disabled |
| Memory cleanup | After optimization | Periodic (when > 10K transitions) |
| Dashboard updates | Enabled | Disabled |
| Gradient computation | Enabled | Disabled (via `.eval()` mode) |

**Use Cases:**
- **Evaluation:** Assessing trained policy performance
- **Deployment:** Running trained agents in production
- **Debugging:** Testing environment behavior without training overhead

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:111-139](), [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:100-128]()

---

## Time Scaling (Game Engine Integration)

When integrating with game engines like Godot, time scaling can dramatically accelerate training by running the simulation faster than real-time.

### Godot Time Scale Configuration

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:13-15]():
```csharp
[Export] private int poolingRate = 5;
[Export] private float timeScale = 1f;     // Multiplier for simulation speed
[Export] private float stepInterval = 0.02f;  // Physics timestep
```

The time scale is applied during initialization:

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:101]():
```csharp
Engine.TimeScale = timeScale;
```

### Fixed Timestep Accumulation

The training manager uses fixed timestep accumulation to decouple rendering from training:

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:104-134]():
```csharp
public override void _Process(double delta)
{
    if (myAgent == null) return;

    accumulatedTime += (float)delta;

    while (accumulatedTime >= stepInterval / Engine.TimeScale)
    {
        PerformStep();
        accumulatedTime -= stepInterval / (float)Engine.TimeScale;
    }
}
```

### Pausing During Agent Inference

To prevent simulation drift during agent inference (which can be slow), the manager pauses the engine:

[examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:140-145]():
```csharp
if (stepCounter % poolingRate == poolingRate - 1)
{
    // Pause time during agent inference
    var cacheScale = Engine.TimeScale;
    Engine.TimeScale = 0f;
    myAgent.StepSync(true);
    Engine.TimeScale = cacheScale;
}
```

### Time Scale Guidelines

| Time Scale | Description | Use Case |
|------------|-------------|----------|
| 1.0 | Real-time | Debugging, visualization |
| 2.0 - 5.0 | Moderate speedup | Training with visual monitoring |
| 10.0 - 20.0 | High speedup | Fast training, no visualization needed |
| > 20.0 | Maximum speedup | May cause physics instability |

**Considerations:**
- **Physics Stability:** Higher time scales can cause physics solver issues
- **Agent Overhead:** If agent inference is slow, time scaling has diminishing returns
- **Observation Pooling Synergy:** Combining time scaling with pooling provides multiplicative speedup

**Example from BallBalance:**
- Time scale: 2.0
- Pooling rate: 10
- Effective speedup: ~20x (2 × 10)

**Sources:** [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:13-156]()

---

## Performance Optimization Summary

### Quick Reference Table

| Optimization | Configuration | Expected Speedup | Trade-off |
|--------------|---------------|------------------|-----------|
| **Multi-Environment** | 16-100 environments | 10-50x | GPU memory, CPU usage |
| **Observation Pooling** | `poolingRate: 5-20` | 3-15x | State size, action delay |
| **Minibatching** | `MinibatchSize: 16-32` | 1.2-1.5x | Implementation complexity |
| **Time Scaling** | `timeScale: 2-10` | 2-10x | Physics stability |
| **Batch Size** | `batchSize: 32-128` | Varies | Memory, sample efficiency |
| **GPU Utilization** | Proper batching | 5-10x vs CPU | Requires GPU |

### Recommended Configuration for Fast Training

For a typical continuous control task (like BallBalance):

```csharp
var options = new PPOAgentOptions(
    batchSize: 64,              // Moderate batch size
    MinibatchSize: 16,          // Enable minibatching
    memorySize: 10000,
    gamma: 0.99f,
    gaeLambda: 0.95f,
    lr: 1e-3f,
    width: 128,                 // Moderate network size
    depth: 2,
    clipEpsilon: 0.2f,
    vClipRange: 0.2f,
    cValue: 0.5f,
    ppoEpochs: 10,
    clipGradNorm: 0.5f,         // Aggressive clipping for stability
    entropyCoefficient: 0.0005f,
    useRNN: false               // Disable for performance
);

// Create 100 parallel environments
var environments = Enumerable.Range(0, 100)
    .Select(_ => new MyEnvironment())
    .ToList();

// Initialize with pooling
foreach (var env in environments)
{
    env.Initialize(poolingRate: 10);  // 10x pooling
}

var agent = new LocalContinuousRolloutAgent<float[]>(options, environments);

// Train loop
for (int episode = 0; episode < 10000; episode++)
{
    await agent.Step(isTraining: true);
}
```

With this configuration:
- 100 environments = ~50x speedup from parallelization
- Pooling rate 10 = ~7x speedup from reduced agent inference
- Combined effective speedup: ~350x over single environment, no pooling
- Training can complete in hours instead of days

**Sources:** Configuration examples derived from [examples/Godot/BallBalance/Scripts/BallBalanceTrainingManager.cs:17-32](), [examples/Godot/BallBalance/Scripts/BallBalanceEnv.cs:35-42]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Common/RLMatrix.Common.csproj](src/RLMatrix.Common/RLMatrix.Common.csproj)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/RLMatrix.csproj](src/RLMatrix/RLMatrix.csproj)

</details>



This page provides a comprehensive reference to the RLMatrix public API surface. It covers the core interfaces, classes, and configuration types across all RLMatrix packages.

For detailed documentation of specific API categories, see:
- Agent interfaces: [Agent Interfaces](#12.1)
- Environment interfaces: [Environment Interfaces](#12.2)
- Configuration and options: [Configuration Options](#12.3)

For implementation guidance and usage patterns, refer to:
- Environment development: [Environment Development](#3)
- Training modes: [Training Modes](#4)
- Algorithm-specific details: [PPO](#5), [DQN](#6), [GAIL](#7)

## Package Structure

RLMatrix is organized into several NuGet packages, each exposing distinct API surfaces:

| Package | Primary APIs | Purpose |
|---------|--------------|---------|
| **RLMatrix** | Agent classes, optimization algorithms, local training | Core RL algorithms and single-machine training |
| **RLMatrix.Common** | Interfaces, options types, transition types | Shared contracts and data structures |
| **RLMatrix.Toolkit** | Source generator attributes | Compile-time code generation for environments |
| **RLMatrix.Server** | SignalR hub endpoints | Server-side distributed training coordination |
| **RLMatrix.Remote** | Remote agent implementations | Client-side distributed training |
| **RLMatrix.Godot** | Godot-specific base classes | Game engine integration |
| **RLMatrix.Dashboard** | Blazor components, dashboard client | Real-time monitoring and visualization |

**Sources**: [src/RLMatrix/RLMatrix.csproj](), [src/RLMatrix.Common/RLMatrix.Common.csproj]()

## API Surface by Functionality

```mermaid
graph TB
    subgraph "Environment Definition"
        IEnvAsync["IEnvironmentAsync&lt;TState&gt;"]
        IContinuousEnv["IContinuousEnvironmentAsync&lt;TState&gt;"]
        SourceGenAttrs["RLMatrixEnvironmentAttribute<br/>RLMatrixObservationAttribute<br/>RLMatrixActionAttribute<br/>RLMatrixRewardAttribute"]
    end
    
    subgraph "Local Training Agents"
        LocalDiscreteRollout["LocalDiscreteRolloutAgent&lt;TState&gt;"]
        LocalContinuousRollout["LocalContinuousRolloutAgent&lt;TState&gt;"]
        LocalDiscretePPO["LocalDiscretePPOAgent&lt;TState&gt;"]
        LocalContinuousPPO["LocalContinuousPPOAgent&lt;TState&gt;"]
        LocalDQN["LocalDQNAgent&lt;TState&gt;"]
    end
    
    subgraph "Remote Training Agents"
        RemoteDiscreteRollout["RemoteDiscreteRolloutAgent&lt;TState&gt;"]
        RemoteContinuousRollout["RemoteContinuousRolloutAgent&lt;TState&gt;"]
    end
    
    subgraph "Configuration Types"
        PPOOptions["PPOAgentOptions"]
        DQNOptions["DQNAgentOptions"]
        GAILOptions["GAILOptions"]
        LRScheduler["LRScheduler"]
    end
    
    subgraph "Experience Replay"
        TransitionInMem["TransitionInMemory&lt;TState&gt;"]
        TransitionPort["TransitionPortable&lt;TState&gt;"]
        IMemory["IMemory&lt;T&gt;"]
    end
    
    subgraph "Network Providers"
        IPPONetProvider["IPPONetProvider"]
        IDQNNetProvider["IDQNNetProvider"]
    end
    
    subgraph "Monitoring"
        SignalRDashClient["SignalRDashboardClient"]
        ExperimentData["ExperimentData"]
    end
    
    LocalDiscreteRollout --> IEnvAsync
    LocalContinuousRollout --> IContinuousEnv
    RemoteDiscreteRollout --> IEnvAsync
    RemoteContinuousRollout --> IContinuousEnv
    
    LocalDiscreteRollout --> LocalDiscretePPO
    LocalDiscreteRollout --> LocalDQN
    LocalContinuousRollout --> LocalContinuousPPO
    
    LocalDiscretePPO --> PPOOptions
    LocalContinuousPPO --> PPOOptions
    LocalDQN --> DQNOptions
    
    LocalDiscretePPO --> IPPONetProvider
    LocalContinuousPPO --> IPPONetProvider
    LocalDQN --> IDQNNetProvider
    
    LocalDiscretePPO --> TransitionInMem
    LocalDQN --> TransitionInMem
    
    RemoteDiscreteRollout --> TransitionPort
    RemoteContinuousRollout --> TransitionPort
    
    LocalDiscretePPO --> SignalRDashClient
    LocalContinuousPPO --> SignalRDashClient
```

**Sources**: [src/RLMatrix/Agents/Common/Transition.cs](), [src/RLMatrix/RLMatrix.csproj](), [src/RLMatrix.Common/RLMatrix.Common.csproj]()

## Core Interface Hierarchies

### Environment Interfaces

RLMatrix defines two primary environment interfaces that user code must implement:

```mermaid
graph TB
    IEnvAsync["IEnvironmentAsync&lt;TState&gt;"]
    IContinuousEnv["IContinuousEnvironmentAsync&lt;TState&gt;"]
    
    IEnvAsync --> |"extends"| IContinuousEnv
    
    IEnvAsync -.-> |"defines"| GetCurrentState["GetCurrentState()"]
    IEnvAsync -.-> |"defines"| Step["Step(int[] actions)"]
    IEnvAsync -.-> |"defines"| Reset["Reset()"]
    IEnvAsync -.-> |"defines"| RLInit["RLInit()"]
    
    IContinuousEnv -.-> |"adds"| StepContinuous["Step(float[] actions)"]
    IContinuousEnv -.-> |"adds"| StepMixed["Step(int[] discrete, float[] continuous)"]
```

**Key methods and properties:**

| Member | Type | Purpose |
|--------|------|---------|
| `GetCurrentState()` | Method | Returns current observation as `TState` |
| `Step(int[])` | Method | Executes discrete actions, returns `(float, bool)` |
| `Step(float[])` | Method | Executes continuous actions (continuous environments only) |
| `Step(int[], float[])` | Method | Executes mixed actions (continuous environments only) |
| `Reset()` | Method | Resets environment to initial state |
| `RLInit()` | Method | Initializes environment resources |
| `EnvironmentId` | Property | Unique `Guid` identifying the environment instance |

**Sources**: Diagram 2 (Agent Training Architecture), [README.md:37-89]()

### Agent Interfaces

Agents in RLMatrix follow a proxy pattern, separating environment management (rollout agents) from algorithm implementation (policy agents):

```mermaid
graph TB
    subgraph "Rollout Agent Interfaces"
        IDiscreteRollout["IDiscreteRolloutAgent&lt;TState&gt;"]
        IContinuousRollout["IContinuousRolloutAgent&lt;TState&gt;"]
    end
    
    subgraph "Proxy Interfaces"
        IDiscreteProxy["IDiscreteProxy&lt;TState&gt;"]
        IContinuousProxy["IContinuousProxy&lt;TState&gt;"]
    end
    
    subgraph "Algorithm Interfaces"
        IDiscretePPO["IDiscretePPOAgent&lt;TState&gt;"]
        IContinuousPPO["IContinuousPPOAgent&lt;TState&gt;"]
        IDQN["IDQNAgent&lt;TState&gt;"]
    end
    
    IDiscreteRollout --> IDiscreteProxy
    IContinuousRollout --> IContinuousProxy
    
    IDiscreteProxy --> IDiscretePPO
    IDiscreteProxy --> IDQN
    IContinuousProxy --> IContinuousPPO
    
    IDiscreteRollout -.-> |"defines"| RolloutStep["Step(bool evaluate)"]
    IDiscreteProxy -.-> |"defines"| SelectAction["SelectAction(TState, Guid)"]
    IDiscretePPO -.-> |"defines"| TrainAsync["TrainAsync()"]
```

**Rollout agents** manage multiple environments, coordinate experience collection, and delegate action selection to proxy agents.

**Proxy agents** provide a unified interface for action selection, handling per-environment state (e.g., RNN memory) and delegating to the underlying algorithm.

**Algorithm agents** implement the core RL algorithm (PPO, DQN) including neural network optimization.

**Sources**: Diagram 2 (Agent Training Architecture), Diagram 5 (Multi-Environment Training)

## Generic Type Parameters

Most RLMatrix APIs are generic over the state type:

| Type Parameter | Constraint | Description |
|----------------|----------|-------------|
| `TState` | None | The observation/state type (e.g., `float[]`, custom struct) |

Common `TState` types:
- `float[]` - 1D feature vectors
- `float[,]` - 2D images or spatial data
- Custom structs - Compound observations with multiple components

The framework handles serialization and batching of `TState` automatically. For custom types, ensure they are efficiently copyable.

**Sources**: [src/RLMatrix/Agents/Common/Transition.cs:17-20]()

## Transition and Episode Types

Experience data is represented using transition types:

```mermaid
graph LR
    TransitionPort["TransitionPortable&lt;TState&gt;"]
    TransitionMem["TransitionInMemory&lt;TState&gt;"]
    
    TransitionPort --> |"ToTransitionInMemory()"| TransitionMem
    
    TransitionPort -.-> |"contains"| guid["Guid guid"]
    TransitionPort -.-> |"contains"| nextGuid["Guid? nextTransitionGuid"]
    
    TransitionMem -.-> |"contains"| state["TState state"]
    TransitionMem -.-> |"contains"| reward["float reward"]
    TransitionMem -.-> |"contains"| nextState["TState? nextState"]
    TransitionMem -.-> |"contains"| nextPtr["TransitionInMemory? nextTransition"]
    TransitionMem -.-> |"contains"| prevPtr["TransitionInMemory? previousTransition"]
```

**`TransitionPortable<TState>`** is used for network serialization in distributed training, using `Guid` references to link episodes.

**`TransitionInMemory<TState>`** is used for local replay buffers, using direct object references for efficient traversal. The `ToTransitionInMemory()` extension method converts portable to in-memory format, preserving episode boundaries.

**Key fields:**

| Field | Type | Purpose |
|-------|------|---------|
| `state` | `TState` | Current observation |
| `discreteActions` | `int[]` | Discrete action indices |
| `continuousActions` | `float[]` | Continuous action values |
| `reward` | `float` | Reward received |
| `nextState` | `TState?` | Next observation (null at episode end) |
| `nextTransition` | `TransitionInMemory?` | Linked list pointer to next step |
| `previousTransition` | `TransitionInMemory?` | Linked list pointer to previous step |

**Sources**: [src/RLMatrix/Agents/Common/Transition.cs:11-144]()

## Configuration Object Overview

Algorithm behavior is controlled through configuration objects:

```mermaid
graph TB
    subgraph "PPO Configuration"
        PPOOpts["PPOAgentOptions"]
        PPOOpts --> batchSize["batchSize: int"]
        PPOOpts --> gamma["gamma: float"]
        PPOOpts --> gaeLambda["gaeLambda: float"]
        PPOOpts --> clipEpsilon["clipEpsilon: float"]
        PPOOpts --> ppoEpochs["ppoEpochs: int"]
        PPOOpts --> entropy["entropyCoefficient: float"]
    end
    
    subgraph "DQN Configuration"
        DQNOpts["DQNAgentOptions"]
        DQNOpts --> memorySize["memorySize: int"]
        DQNOpts --> epsilon["epsStart/epsEnd/epsDecay"]
        DQNOpts --> tau["TAU: float"]
        DQNOpts --> variants["useDoubleDQN<br/>useDuelingDQN<br/>useCategoricalDQN"]
    end
    
    subgraph "Shared Configuration"
        BaseOpts["Common Options"]
        BaseOpts --> lr["learningRate: float"]
        BaseOpts --> device["device: Device"]
        BaseOpts --> netProvider["customNetworkProvider"]
    end
    
    PPOOpts -.-> BaseOpts
    DQNOpts -.-> BaseOpts
```

Detailed configuration parameters are documented in [Configuration Options](#12.3).

**Sources**: [README.md:93-101](), Diagram 4 (Dashboard System)

## Source Generator Attributes

When using `RLMatrix.Toolkit`, environments are defined using attributes instead of manual interface implementation:

| Attribute | Target | Purpose |
|-----------|--------|---------|
| `[RLMatrixEnvironment]` | Class | Marks class as an RL environment |
| `[RLMatrixObservation]` | Method | Designates method as observation source |
| `[RLMatrixAction]` | Method | Designates method as action handler |
| `[RLMatrixReward]` | Method | Designates method as reward calculator |
| `[RLMatrixDone]` | Method | Designates method as termination condition |
| `[RLMatrixReset]` | Method | Designates method as reset handler |

These attributes trigger code generation at compile time, producing the boilerplate implementation of `IEnvironmentAsync<TState>` or `IContinuousEnvironmentAsync<TState>`.

For detailed usage, see [Using the Source Generator](#3.1).

**Sources**: Diagram 3 (Code Generation Flow)

## Navigation Guide

This API reference is organized into three detailed subsections:

1. **[Agent Interfaces](#12.1)** - Complete reference for all agent-related interfaces, including rollout agents, proxy agents, PPO agents, DQN agents, and recurrent variants.

2. **[Environment Interfaces](#12.2)** - Complete reference for environment interfaces, including all required methods, properties, action space definitions, and lifecycle management.

3. **[Configuration Options](#12.3)** - Complete reference for all configuration types, including `PPOAgentOptions`, `DQNAgentOptions`, `GAILOptions`, learning rate schedulers, and network provider interfaces.

For practical examples of using these APIs, consult:
- [Quick Start Guide](#1.1) for minimal working examples
- [Examples and Tutorials](#10) for comprehensive walkthroughs
- Algorithm-specific pages ([PPO](#5), [DQN](#6), [GAIL](#7)) for algorithm details

**Sources**: Table of contents structure

---

# Page: Agent Interfaces

# Agent Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs)
- [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs](src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs](src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs)

</details>



## Purpose and Scope

This page provides a comprehensive reference for the agent interfaces in RLMatrix. These interfaces define the contracts for reinforcement learning agents, from high-level rollout management to low-level neural network operations. The agent interfaces follow a layered architecture that separates concerns between environment orchestration, training mode abstraction (local vs remote), and core RL algorithm implementation.

For information about environment interfaces (`IEnvironmentAsync`, `IContinuousEnvironmentAsync`), see [Environment Interfaces](#12.2). For details on configuring agent behavior through options classes, see [Configuration Options](#12.3). For practical usage examples, see [Local Training](#4.1) and [Distributed Training](#4.2).

---

## Interface Architecture Overview

The agent system is organized into three primary layers:

```mermaid
graph TB
    subgraph "Layer 1: Rollout Management"
        IDiscreteRollout["IDiscreteRolloutAgent&lt;TState&gt;<br/>Multi-environment orchestration"]
        IContinuousRollout["IContinuousRolloutAgent&lt;TState&gt;<br/>Multi-environment orchestration"]
    end
    
    subgraph "Layer 2: Proxy Layer"
        IDiscreteProxy["IDiscreteProxy&lt;T&gt;<br/>Local/Remote abstraction"]
        IContinuousProxy["IContinuousProxy&lt;T&gt;<br/>Local/Remote abstraction"]
    end
    
    subgraph "Layer 3: Core Agents"
        IDiscretePPO["IDiscretePPOAgent&lt;T&gt;<br/>PPO algorithm"]
        IDiscreteQ["IDiscreteQAgent&lt;T&gt;<br/>DQN algorithm"]
        IContinuousPPO["IContinuousPPOAgent&lt;T&gt;<br/>PPO algorithm"]
    end
    
    subgraph "Supporting Interfaces"
        IHasMemory["IHasMemory&lt;T&gt;<br/>Replay buffer access"]
        IHasOptimizer["IHasOptimizer&lt;T&gt;<br/>Model optimization"]
        ISavable["ISavable<br/>Persistence"]
        ISelectRecurrent["ISelectActionsRecurrent&lt;T&gt;<br/>RNN support"]
    end
    
    IDiscreteRollout --> IDiscreteProxy
    IContinuousRollout --> IContinuousProxy
    
    IDiscreteProxy --> IDiscretePPO
    IDiscreteProxy --> IDiscreteQ
    IContinuousProxy --> IContinuousPPO
    
    IDiscretePPO --> IHasMemory
    IDiscretePPO --> IHasOptimizer
    IDiscretePPO --> ISavable
    IDiscretePPO --> ISelectRecurrent
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-43](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-26](), [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs:5-8]()

---

## Rollout Agent Interfaces

Rollout agents manage multiple parallel environments and coordinate the training loop. They handle state collection, action distribution, transition recording, and episode lifecycle management across all environments.

### IDiscreteRolloutAgent&lt;TState&gt;

Manages rollout for environments with discrete action spaces.

**Primary Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Step(bool isTraining)` | `Task` | Executes one training/evaluation step across all environments |
| `StepSync(bool isTraining)` | `void` | Synchronous version for integration with engines lacking async support |
| `GetActionsBatchAsync(List<(Guid, TState)>, bool)` | `Task<Dictionary<Guid, int[]>>` | Retrieves actions for multiple environments in a single batch |
| `Save(string path)` | `Task` | Persists the underlying agent's state |
| `Load(string path)` | `Task` | Restores the underlying agent's state |

**Implementation Details:**

The rollout agent maintains:
- `Dictionary<Guid, IEnvironmentAsync<TState>> _environments` - Environment registry keyed by unique IDs
- `Dictionary<Guid, Episode<TState>> _ennvPairs` - Episode trackers per environment
- `IDiscreteProxy<TState> _agent` - Underlying proxy agent for action selection and training

```mermaid
graph LR
    RolloutAgent["LocalDiscreteRolloutAgent&lt;TState&gt;"]
    Envs["_environments<br/>Dictionary&lt;Guid, IEnvironmentAsync&lt;TState&gt;&gt;"]
    Episodes["_ennvPairs<br/>Dictionary&lt;Guid, Episode&lt;TState&gt;&gt;"]
    ProxyAgent["_agent<br/>IDiscreteProxy&lt;TState&gt;"]
    
    RolloutAgent --> Envs
    RolloutAgent --> Episodes
    RolloutAgent --> ProxyAgent
```

**Step Execution Flow:**

```mermaid
sequenceDiagram
    participant Client as Caller
    participant Rollout as LocalDiscreteRolloutAgent
    participant Envs as Environments
    participant Proxy as IDiscreteProxy
    participant Memory as Replay Buffer
    
    Client->>Rollout: Step(isTraining=true)
    
    loop For each environment
        Rollout->>Envs: GetCurrentState()
        Envs-->>Rollout: TState
    end
    
    Rollout->>Proxy: SelectActionsBatchAsync(states)
    Proxy-->>Rollout: Dictionary<Guid, int[]>
    
    loop For each environment
        Rollout->>Envs: Step(actions)
        Envs-->>Rollout: (reward, isDone)
    end
    
    Rollout->>Rollout: Build TransitionPortable list
    
    alt Episode completed
        Rollout->>Proxy: UploadTransitionsAsync(transitions)
        Proxy->>Memory: Store transitions
    end
    
    Rollout->>Proxy: ResetStates(completedEpisodes)
    
    alt isTraining == true
        Rollout->>Proxy: OptimizeModelAsync()
    end
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:10-298]()

---

### IContinuousRolloutAgent&lt;TState&gt;

Manages rollout for environments with continuous (and optionally discrete) action spaces.

**Primary Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `Step(bool isTraining)` | `Task` | Executes one training/evaluation step across all environments |
| `StepSync(bool isTraining)` | `void` | Synchronous version for Unity/Godot integration |
| `GetActionsBatchAsync(List<(Guid, TState)>, bool)` | `Task<Dictionary<Guid, (int[], float[])>>` | Retrieves discrete and continuous actions for all environments |
| `Save(string path)` | `Task` | Persists the underlying agent's state |
| `Load(string path)` | `Task` | Restores the underlying agent's state |

**Key Differences from Discrete:**
- Actions are tuples: `(int[] discreteActions, float[] continuousActions)`
- Uses `IContinuousProxy<TState>` instead of `IDiscreteProxy<TState>`
- Compatible with environments implementing `IContinuousEnvironmentAsync<TState>`

**Sources:** [src/RLMatrix/Agents/Common/LocalContinousRolloutAgent.cs:10-283]()

---

## Proxy Agent Interfaces

Proxy interfaces abstract the distinction between local and remote training. The rollout agent interacts with proxies without knowing whether computation occurs locally or on a remote server.

### IDiscreteProxy&lt;T&gt;

Abstracts action selection and training for discrete action spaces.

**Core Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `SelectActionsBatchAsync(List<(Guid, T)>, bool)` | `Task<Dictionary<Guid, int[]>>` | Selects actions for a batch of states |
| `UploadTransitionsAsync(IEnumerable<TransitionPortable<T>>)` | `Task` | Uploads completed transitions to the replay buffer |
| `OptimizeModelAsync()` | `Task` | Triggers a training optimization step |
| `ResetStates(List<(Guid, bool)>)` | `Task` | Resets internal states (e.g., RNN memory) for completed episodes |
| `SaveAsync(string path)` | `Task` | Saves model weights and optimizer state |
| `LoadAsync(string path)` | `Task` | Loads model weights and optimizer state |

**Implementations:**

| Class | Description | Location |
|-------|-------------|----------|
| `LocalDiscretePPOAgent<T>` | Local proxy for PPO agents | [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15]() |
| `LocalDiscreteQAgent<T>` | Local proxy for DQN agents | Referenced in [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:29]() |
| `RemoteDiscreteAgent<T>` | Remote proxy communicating via SignalR | See [Distributed Training](#4.2) |

**RNN Memory Management:**

For recurrent policies, `LocalDiscretePPOAgent` maintains per-environment memory states:

```csharp
private Dictionary<Guid, (Tensor?, Tensor?)?> memoriesStore = new();
```

This dictionary maps environment GUIDs to LSTM/GRU hidden states. When an episode completes, the memory is reset to `null`.

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153]()

---

### IContinuousProxy&lt;T&gt;

Abstracts action selection and training for continuous action spaces.

**Core Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `SelectActionsBatchAsync(List<(Guid, T)>, bool)` | `Task<Dictionary<Guid, (int[], float[])>>` | Selects discrete and continuous actions |
| `UploadTransitionsAsync(IEnumerable<TransitionPortable<T>>)` | `Task` | Uploads transitions containing continuous actions |
| `OptimizeModelAsync()` | `Task` | Triggers PPO optimization |
| `ResetStates(List<(Guid, bool)>)` | `Task` | Resets RNN memory for completed episodes |
| `SaveAsync(string path)` | `Task` | Saves actor-critic networks |
| `LoadAsync(string path)` | `Task` | Loads actor-critic networks |

**Action Structure:**

Continuous actions are represented as tuples:
```csharp
(int[] discreteActions, float[] continuousActions)
```

This allows hybrid action spaces where some dimensions are discrete (e.g., "jump" or "crouch") and others are continuous (e.g., steering angle).

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:15-161]()

---

## Core Agent Interfaces

Core agent interfaces define the actual RL algorithm implementations. These interfaces are not typically used directly by application code; instead, they are accessed through proxies.

### IDiscretePPOAgent&lt;T&gt;

Defines the contract for discrete PPO agents, including both feedforward and recurrent variants.

**Interface Composition:**

```csharp
public interface IDiscretePPOAgent<T> : 
    IDiscreteAgentCore<T>, 
    IHasMemory<T>, 
    IHasOptimizer<T>, 
    ISavable, 
    ISelectActionsRecurrent<T>
{
}
```

**Inherited Methods:**

| Interface | Key Methods | Purpose |
|-----------|-------------|---------|
| `IDiscreteAgentCore<T>` | `SelectActions(T[], bool)`, `AddTransition(IEnumerable<TransitionPortable<T>>)` | Core action selection and transition recording |
| `IHasMemory<T>` | `Memory` property | Access to the replay buffer (`IMemory<T>`) |
| `IHasOptimizer<T>` | `OptimizeModel()` | Triggers the PPO optimization loop |
| `ISavable` | `Save(string)`, `Load(string)` | Model persistence |
| `ISelectActionsRecurrent<T>` | `SelectActionsRecurrent((T, Tensor?, Tensor?)[], bool)` | Action selection with RNN memory state |

**Implementations:**

| Class | Description | Recurrent Support |
|-------|-------------|-------------------|
| `DiscretePPOAgent<T>` | Standard feedforward PPO | No |
| `DiscreteRecurrentPPOAgent<T>` | PPO with LSTM/GRU networks | Yes |

**Sources:** [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs:5-8]()

---

### Action Selection with Recurrence

The `ISelectActionsRecurrent<T>` interface enables stateful policies:

```csharp
(int[] actions, Tensor? memoryState, Tensor? memoryState2)[] 
    SelectActionsRecurrent((T state, Tensor? memoryState, Tensor? memoryState2)[] states, bool isTraining)
```

**Parameters:**
- `states`: Array of `(state, hiddenState1, hiddenState2)` tuples for each environment
- `isTraining`: Whether to sample from the policy distribution (training) or select greedily (evaluation)

**Returns:**
- Array of `(actions, newHiddenState1, newHiddenState2)` tuples, one per input state

**Memory State Tensors:**
- `memoryState`: First hidden state (e.g., LSTM cell state)
- `memoryState2`: Second hidden state (e.g., LSTM hidden output)
- Both are `null` when an episode starts

**Example Flow:**

```mermaid
sequenceDiagram
    participant Proxy as LocalDiscretePPOAgent
    participant Store as memoriesStore
    participant Agent as DiscreteRecurrentPPOAgent
    participant Network as Actor Network (LSTM)
    
    Proxy->>Store: Lookup memory for envId
    Store-->>Proxy: (h_prev, c_prev) or null
    
    Proxy->>Agent: SelectActionsRecurrent([(state, h_prev, c_prev)])
    Agent->>Network: forward(state, h_prev, c_prev)
    Network-->>Agent: (logits, h_next, c_next)
    Agent->>Agent: Sample or argmax(logits)
    Agent-->>Proxy: [(actions, h_next, c_next)]
    
    Proxy->>Store: Update memory[envId] = (h_next, c_next)
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:7-42]()

---

## Supporting Interfaces

### IHasMemory&lt;T&gt;

Provides access to the agent's replay buffer.

**Property:**

```csharp
IMemory<T> Memory { get; }
```

This exposes the underlying experience replay buffer, allowing inspection of stored transitions, buffer size, and number of complete episodes. The `IMemory<T>` interface is documented in [Transitions and Experience Replay](#2.3).

**Use Cases:**
- Checking if enough episodes have been collected for training
- Monitoring buffer usage
- Clearing the buffer in evaluation mode to prevent memory leaks

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:131-136]()

---

### IHasOptimizer&lt;T&gt;

Provides access to the optimization logic.

**Method:**

```csharp
void OptimizeModel();
```

Triggers the agent's optimization procedure. For PPO, this executes the full PPO update loop:
1. Sample all transitions from the replay buffer
2. Compute advantages using GAE (Generalized Advantage Estimation)
3. Perform multiple epochs of minibatch gradient descent on the actor and critic networks
4. Clear the replay buffer

The optimization hyperparameters (batch size, PPO epochs, learning rate, etc.) are configured through `PPOAgentOptions` or `DQNAgentOptions`. See [Configuration Options](#12.3).

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOOptimize.cs:420-606]()

---

### ISavable

Provides model persistence capabilities.

**Methods:**

```csharp
void Save(string path);
void Load(string path);
```

**Saved Components:**
- Actor and critic network weights (for PPO)
- Q-network weights (for DQN)
- Optimizer state (Adam momentum buffers)
- Target network weights (for DQN)

The save format uses TorchSharp's native serialization, producing `.dat` files. For distributed training, models are typically saved on the server and can be downloaded via the dashboard.

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:264-297]()

---

## Interface Relationships

The following diagram shows how implementations connect through interfaces:

```mermaid
classDiagram
    class IDiscreteRolloutAgent~TState~ {
        <<interface>>
        +Step(bool isTraining) Task
        +GetActionsBatchAsync(...) Task
        +Save(string path) Task
        +Load(string path) Task
    }
    
    class LocalDiscreteRolloutAgent~TState~ {
        -Dictionary~Guid, IEnvironmentAsync~TState~~ _environments
        -Dictionary~Guid, Episode~TState~~ _ennvPairs
        -IDiscreteProxy~TState~ _agent
        +Step(bool isTraining) Task
        +StepSync(bool isTraining) void
    }
    
    class IDiscreteProxy~T~ {
        <<interface>>
        +SelectActionsBatchAsync(...) Task
        +UploadTransitionsAsync(...) Task
        +OptimizeModelAsync() Task
        +ResetStates(...) Task
        +SaveAsync(string path) Task
        +LoadAsync(string path) Task
    }
    
    class LocalDiscretePPOAgent~T~ {
        -IDiscretePPOAgent~T~ _agent
        -Dictionary~Guid, Tensors~ memoriesStore
        +SelectActionsBatchAsync(...) Task
        +ResetStates(...) Task
    }
    
    class IDiscretePPOAgent~T~ {
        <<interface>>
        +SelectActions(T[], bool) int[][]
        +SelectActionsRecurrent(...) (int[], Tensor, Tensor)[]
        +AddTransition(...) void
        +OptimizeModel() void
        +Memory IMemory~T~
    }
    
    class DiscreteRecurrentPPOAgent~T~ {
        +SelectActionsRecurrent(...) (int[], Tensor, Tensor)[]
        -actorNet PPOActorNet
        -criticNet PPOCriticNet
    }
    
    class DiscretePPOAgent~T~ {
        +SelectActions(T[], bool) int[][]
        -actorNet PPOActorNet
        -criticNet PPOCriticNet
        -myOptimize PPOOptimize~T~
    }
    
    IDiscreteRolloutAgent~TState~ <|.. LocalDiscreteRolloutAgent~TState~
    LocalDiscreteRolloutAgent~TState~ --> IDiscreteProxy~T~
    IDiscreteProxy~T~ <|.. LocalDiscretePPOAgent~T~
    LocalDiscretePPOAgent~T~ --> IDiscretePPOAgent~T~
    IDiscretePPOAgent~T~ <|.. DiscretePPOAgent~T~
    IDiscretePPOAgent~T~ <|.. DiscreteRecurrentPPOAgent~T~
    DiscretePPOAgent~T~ <|-- DiscreteRecurrentPPOAgent~T~
```

**Sources:** [src/RLMatrix/Agents/Common/LocalDiscreteRolloutAgent.cs:15-43](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-26](), [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs:5-8](), [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs:7]()

---

## Integration Examples

### Godot Integration

The `TrainingManagerBaseDiscrete<T, TState>` from RLMatrix.Godot demonstrates how to use rollout agents:

```mermaid
graph TB
    Manager["TrainingManagerBaseDiscrete&lt;T, TState&gt;<br/>Godot Node"]
    Envs["List&lt;IEnvironmentAsync&lt;TState&gt;&gt;<br/>myEnvironments"]
    RolloutAgent["LocalDiscreteRolloutAgent&lt;TState&gt;<br/>myAgent"]
    
    Manager --> Envs
    Manager --> RolloutAgent
    
    Manager -->|"_Process(delta)"| RolloutAgent
    RolloutAgent -->|"Step(isTraining)"| Training
    
    Training["Training Loop<br/>1. Get states from envs<br/>2. Select actions via proxy<br/>3. Step envs<br/>4. Record transitions<br/>5. Optimize model"]
```

**Key Methods in TrainingManagerBaseDiscrete:**

| Method | Purpose | Invokes |
|--------|---------|---------|
| `_Ready()` | Initialize environments and agent | `CreateAgent(myEnvironments)` |
| `_Process(double delta)` | Game loop tick | `myAgent.Step(isTraining)` |
| `SaveModel(string path)` | Checkpoint the agent | `myAgent.Save(path)` |
| `LoadModel(string path)` | Resume from checkpoint | `myAgent.Load(path)` |

**Sources:** [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109]()

---

## Summary Table

| Interface | Primary Purpose | Typical User |
|-----------|-----------------|--------------|
| `IDiscreteRolloutAgent<TState>` | Orchestrate multi-environment training | Application code (e.g., Godot training manager) |
| `IContinuousRolloutAgent<TState>` | Orchestrate continuous action training | Application code (e.g., BallBalance example) |
| `IDiscreteProxy<T>` | Abstract local vs remote discrete agents | Rollout agents |
| `IContinuousProxy<T>` | Abstract local vs remote continuous agents | Rollout agents |
| `IDiscretePPOAgent<T>` | Core discrete PPO implementation | Proxy agents |
| `IContinuousPPOAgent<T>` | Core continuous PPO implementation | Proxy agents |
| `IHasMemory<T>` | Access replay buffer | Advanced users inspecting training state |
| `IHasOptimizer<T>` | Trigger optimization | Rollout agents (via proxy) |
| `ISavable` | Persist/restore models | Rollout agents, dashboard commands |
| `ISelectActionsRecurrent<T>` | Support stateful policies | RNN-enabled agents |

**Sources:** All files listed in this document.

---

# Page: Environment Interfaces

# Environment Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/RLMatrix.Godot/RLMatrixGodotEnv.cs](src/RLMatrix.Godot/RLMatrixGodotEnv.cs)
- [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs](src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs)
- [src/RLMatrix.Server/LICENSE.txt](src/RLMatrix.Server/LICENSE.txt)
- [src/RLMatrix.Server/README.md](src/RLMatrix.Server/README.md)
- [src/RLMatrix/Agents/Common/Transition.cs](src/RLMatrix/Agents/Common/Transition.cs)
- [src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Domain/IDiscretePPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/DiscreteRecurrentPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs)
- [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs](src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs)

</details>



**Purpose and Scope**: This page provides comprehensive API reference documentation for the environment interfaces that define the contract between RL agents and simulation environments in RLMatrix. For conceptual understanding of how environments work within the training loop, see [Environments and Interfaces](#2.2). For practical implementation guides, see [Using the Source Generator](#3.1) or [Manual Environment Implementation](#3.2).

## Overview

RLMatrix defines two primary environment interfaces that agents interact with:
- `IEnvironmentAsync<TState>` - For discrete action spaces
- `IContinuousEnvironmentAsync<TState>` - For continuous or mixed action spaces

These interfaces establish the contract for observation retrieval, action execution, reward delivery, and episode management. All environments must implement one of these interfaces to be compatible with RLMatrix agents.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

## Core Interface: IEnvironmentAsync<TState>

### Interface Definition

The `IEnvironmentAsync<TState>` interface is used for environments with discrete action spaces. The generic type parameter `TState` represents the observation format.

```
interface IEnvironmentAsync<TState>
{
    // Properties
    OneOf<int, (int, int)> stateSize { get; set; }
    int[] actionSize { get; set; }
    
    // Methods
    Task<TState> GetCurrentState()
    Task<(float, bool)> Step(int[] actionsIds)
    Task Reset()
    Task Initialise()
}
```

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

### State Type Parameter

The `TState` generic parameter defines the observation format:

| State Type | Description | Use Case |
|------------|-------------|----------|
| `float[]` | 1D vector | Feature vectors, sensor readings, classic control |
| `float[,]` | 2D matrix | Grid worlds, images, spatial data |

The environment implementation must be consistent in the type it returns from `GetCurrentState()`.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:51-60]()

### Properties

#### stateSize

```csharp
OneOf<int, (int, int)> stateSize { get; set; }
```

Defines the shape of observations:
- For `float[]` states: An `int` representing the vector length
- For `float[,]` states: A `(int, int)` tuple representing `(rows, columns)`

This property must be set during `Initialise()` and remain constant throughout the environment's lifetime.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:98]()

#### actionSize

```csharp
int[] actionSize { get; set; }
```

An array defining the number of discrete actions available for each action head. For single-head action spaces, this is an array with one element. For multi-head action spaces, each element represents the action count for that head.

Example:
- Single head with 4 actions: `[4]`
- Two heads with 3 and 5 actions: `[3, 5]`

Must be set during `Initialise()`.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:43-48](), [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:99]()

### Methods

#### GetCurrentState()

```csharp
Task<TState> GetCurrentState()
```

Returns the current observation of the environment. This method is called by agents to obtain the state before action selection.

**Implementation Requirements**:
- Must return observations in the format specified by `TState`
- Must check if the episode is done and auto-reset if necessary
- Should be idempotent (multiple calls without stepping return the same state)

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:63-71]()

#### Step(int[] actionsIds)

```csharp
Task<(float, bool)> Step(int[] actionsIds)
```

Executes the specified actions in the environment and advances the simulation by one timestep.

**Parameters**:
- `actionsIds`: Array of action indices, one per action head. The length must match `actionSize.Length`

**Returns**: A tuple containing:
- `float reward`: The reward signal for the transition
- `bool isDone`: Whether the episode has terminated

**Implementation Requirements**:
- Must execute all actions in the action head sequence
- Must return accumulated reward since last step
- Must clear reward accumulator after returning
- Should auto-reset if episode terminates
- Action indices are zero-based (0 to actionSize[i]-1 for head i)

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:79-97]()

#### Reset()

```csharp
Task Reset()
```

Resets the environment to its initial state, starting a new episode.

**Implementation Requirements**:
- Must clear all episode-specific state
- Must reset reward accumulator
- Must call `Initialise()` to ensure properties are set
- Should reset any episode counters or timers
- After reset, `GetCurrentState()` should return a valid initial observation

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:73-77]()

#### Initialise()

```csharp
Task Initialise()
```

Sets up the environment's configuration properties (`stateSize` and `actionSize`).

**Implementation Requirements**:
- Must probe the environment to determine state dimensions
- Must set `stateSize` based on observation format
- Must set `actionSize` based on action space configuration
- Called during environment construction and after each reset
- May call observation provider to determine dimensions

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-61]()

## Environment Lifecycle Diagram

```mermaid
stateDiagram-v2
    [*] --> Construction: "new Environment()"
    Construction --> Initialising: "Initialise()"
    Initialising --> Ready: "stateSize, actionSize set"
    Ready --> Observing: "Agent calls GetCurrentState()"
    Observing --> ActionExecution: "Agent calls Step(actions)"
    ActionExecution --> RewardCalculation: "Execute action logic"
    RewardCalculation --> DoneCheck: "Calculate reward"
    DoneCheck --> Observing: "isDone = false"
    DoneCheck --> Resetting: "isDone = true"
    Resetting --> Initialising: "Reset()"
    Ready --> [*]: "Environment disposed"
```

**Lifecycle Flow**:
1. **Construction**: Environment object is created
2. **Initialising**: `Initialise()` sets up `stateSize` and `actionSize`
3. **Ready**: Environment is ready for interaction
4. **Observing**: Agent queries state via `GetCurrentState()`
5. **ActionExecution**: Agent submits actions via `Step()`
6. **RewardCalculation**: Environment computes reward
7. **DoneCheck**: Episode termination is evaluated
8. If not done, return to Observing
9. If done, transition to Resetting then back to Initialising

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:36-97]()

## Method Call Sequence Diagram

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "IEnvironmentAsync<TState>"
    participant Logic as "Environment Logic"
    
    Agent->>Env: "Initialise()"
    Env->>Logic: "Probe observation space"
    Logic-->>Env: "Observation sample"
    Env->>Env: "Set stateSize, actionSize"
    
    loop Training Loop
        Agent->>Env: "GetCurrentState()"
        Env->>Logic: "Check isDone"
        alt Episode Done
            Env->>Env: "Reset()"
        end
        Env->>Logic: "Get observation"
        Logic-->>Env: "TState observation"
        Env-->>Agent: "TState"
        
        Agent->>Agent: "Select actions"
        Agent->>Env: "Step(int[] actions)"
        
        loop For each action head
            Env->>Logic: "Execute action[i]"
        end
        
        Env->>Logic: "Calculate reward"
        Logic-->>Env: "float reward"
        Env->>Env: "Accumulate reward"
        Env->>Logic: "Check termination"
        Logic-->>Env: "bool isDone"
        
        alt Episode Done
            Env->>Env: "Reset()"
        end
        
        Env-->>Agent: "(reward, isDone)"
    end
```

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:42-97]()

## IContinuousEnvironmentAsync Interface

### Overview

The `IContinuousEnvironmentAsync` interface extends the environment contract to support continuous action spaces and mixed (discrete + continuous) action spaces.

### Interface Structure

```
interface IContinuousEnvironmentAsync<TState>
{
    // Properties (same as IEnvironmentAsync)
    OneOf<int, (int, int)> stateSize { get; set; }
    int[] actionSize { get; set; }  // Discrete action dimensions
    
    // Methods
    Task<TState> GetCurrentState()
    Task<(float, bool)> Step(int[] discreteActions, float[] continuousActions)
    Task Reset()
    Task Initialise()
}
```

### Key Differences from IEnvironmentAsync

| Aspect | IEnvironmentAsync | IContinuousEnvironmentAsync |
|--------|-------------------|----------------------------|
| Actions | `int[]` only | `int[]` + `float[]` |
| Action Space | Discrete | Continuous or Mixed |
| Step Signature | `Step(int[])` | `Step(int[], float[])` |

### Step Method for Continuous Environments

```csharp
Task<(float, bool)> Step(int[] discreteActions, float[] continuousActions)
```

**Parameters**:
- `discreteActions`: Indices for discrete action heads (may be empty array)
- `continuousActions`: Continuous action values (may be empty array)

**Implementation Notes**:
- Continuous actions are typically bounded (e.g., [-1, 1])
- Agents automatically clip continuous actions to specified bounds
- For pure continuous environments, `discreteActions` is an empty array
- For pure discrete environments, use `IEnvironmentAsync<TState>` instead

**Sources**: Referenced in [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:15-162]()

## GodotEnvironmentDiscrete Implementation Example

The Godot integration provides a reference implementation showing how to implement `IEnvironmentAsync<TState>`.

```mermaid
classDiagram
    class IEnvironmentAsync~TState~ {
        <<interface>>
        +OneOf~int, tuple~ stateSize
        +int[] actionSize
        +GetCurrentState() Task~TState~
        +Step(int[]) Task~tuple~
        +Reset() Task
        +Initialise() Task
    }
    
    class GodotEnvironmentDiscrete~TState~ {
        +List~List~Func~ValueTask~~~ myHeads
        +Func~ValueTask~ resetProvider
        +Func~ValueTask~TState~~ observationProvider
        +Func~ValueTask~bool~~ isDoneProvider
        +float rewardRepository
        +AddReward(float)
        +_Ready()
    }
    
    class Node {
        <<Godot>>
    }
    
    IEnvironmentAsync~TState~ <|.. GodotEnvironmentDiscrete~TState~
    Node <|-- GodotEnvironmentDiscrete~TState~
```

### Key Implementation Details

**Action Head System** ([src/RLMatrix.Godot/RLMatrixGodotEnv.cs:24]()):
```csharp
public abstract List<List<Func<ValueTask>>> myHeads { get; set; }
```
Each outer list element represents an action head; each inner list contains the action functions for that head.

**Provider Pattern** ([src/RLMatrix.Godot/RLMatrixGodotEnv.cs:25-27]()):
- `resetProvider`: Function to reset environment state
- `observationProvider`: Function to generate current observation
- `isDoneProvider`: Function to check episode termination

**Reward Accumulation** ([src/RLMatrix.Godot/RLMatrixGodotEnv.cs:29-34]()):
```csharp
public float rewardRepository = 0f;

public void AddReward(float reward)
{
    rewardRepository += reward;
}
```
Rewards are accumulated in `rewardRepository` and cleared after being returned by `Step()`.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

## Environment-to-Agent Integration

```mermaid
graph TB
    subgraph "Environment Side"
        Env["IEnvironmentAsync&lt;TState&gt;<br/>Implementation"]
        State["State Provider<br/>(GetCurrentState)"]
        Action["Action Executor<br/>(Step)"]
        Reward["Reward Calculator"]
        Done["Termination Logic<br/>(isDoneProvider)"]
    end
    
    subgraph "Agent Side"
        RolloutAgent["LocalDiscreteRolloutAgent<br/>or LocalContinuousRolloutAgent"]
        ProxyAgent["LocalDiscretePPOAgent<br/>or LocalContinuousPPOAgent"]
        CoreAgent["IDiscretePPOAgent<br/>or IContinuousPPOAgent"]
        Memory["Episode&lt;TState&gt; Trackers"]
    end
    
    RolloutAgent -->|"manages"| Env
    RolloutAgent -->|"GetCurrentState()"| State
    State -->|"TState"| RolloutAgent
    
    RolloutAgent -->|"SelectActionsBatchAsync"| ProxyAgent
    ProxyAgent -->|"SelectActions"| CoreAgent
    CoreAgent -->|"int[] or (int[], float[])"| ProxyAgent
    ProxyAgent -->|"actions"| RolloutAgent
    
    RolloutAgent -->|"Step(actions)"| Action
    Action --> Reward
    Action --> Done
    Action -->|"(reward, isDone)"| RolloutAgent
    
    RolloutAgent -->|"Complete transitions"| Memory
    Memory -->|"UploadTransitionsAsync"| ProxyAgent
```

**Integration Points**:

1. **State Retrieval**: Rollout agent calls `GetCurrentState()` to obtain observations
2. **Action Selection**: Agent processes states and returns action indices or values
3. **Action Execution**: Rollout agent calls `Step()` with selected actions
4. **Reward & Done**: Environment returns reward signal and termination flag
5. **Transition Storage**: Episode trackers accumulate complete transitions
6. **Buffer Upload**: Completed episodes are uploaded to agent's replay buffer

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:13-109](), [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153]()

## Property Initialization Patterns

### Vector State Initialization

```csharp
// For float[] observations
var probeObs = await observationProvider() as float[];
stateSize = probeObs.Length;
```

This pattern probes the observation provider to determine the vector dimensionality.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:52-54]()

### Matrix State Initialization

```csharp
// For float[,] observations
var probeObs = await observationProvider() as float[,];
stateSize = (probeObs.GetLength(0), probeObs.GetLength(1));
```

This pattern probes the observation provider to determine the matrix dimensions (rows, columns).

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:56-60]()

### Action Size Initialization

```csharp
this.actionSize = new int[myHeads.Count];
for (int i = 0; i < myHeads.Count; i++)
{
    this.actionSize[i] = myHeads[i].Count;
}
```

Action size array is populated by counting the number of action functions in each head.

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:44-48]()

## Usage in Multi-Environment Training

### Environment Management

Rollout agents manage multiple environment instances simultaneously:

```csharp
List<IEnvironmentAsync<TState>> myEnvironments = new();
```

Each environment:
- Has a unique `Guid` for tracking
- Maintains independent episode state
- May use observation pooling (see [Observation Pooling](#2.4))
- Contributes transitions to shared replay buffer

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:16](), [src/RLMatrix.Godot/RLMatrixGodotTrainingManager.cs:33-35]()

### Parallel State Queries

Agents query all environments in batch:

```csharp
// Rollout agent queries multiple environments
List<(Guid environmentId, TState state)> stateInfos = ...;

// Proxy agent handles batch action selection
Dictionary<Guid, int[]> actions = 
    await SelectActionsBatchAsync(stateInfos, isTraining);
```

This enables efficient batch processing through neural networks.

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:91-138]()

## Implementation Checklist

When implementing `IEnvironmentAsync<TState>` or `IContinuousEnvironmentAsync<TState>`, ensure:

### Required Implementations

- [ ] **stateSize property**: Set during `Initialise()`, matches observation dimensions
- [ ] **actionSize property**: Set during `Initialise()`, matches action head counts
- [ ] **GetCurrentState()**: Returns valid observations, auto-resets if episode done
- [ ] **Step()**: Executes all actions, calculates reward, checks termination
- [ ] **Reset()**: Clears episode state, calls `Initialise()`
- [ ] **Initialise()**: Sets up stateSize and actionSize properties

### Behavioral Contracts

- [ ] **Consistency**: State type matches `TState` generic parameter
- [ ] **Auto-reset**: Both `GetCurrentState()` and `Step()` reset when episode ends
- [ ] **Reward clearing**: Reward accumulator is zeroed after `Step()` returns
- [ ] **Action bounds**: Action indices are validated against `actionSize`
- [ ] **State validity**: `GetCurrentState()` always returns valid observations

### Thread Safety (if applicable)

- [ ] **Async safety**: Properly handle concurrent calls if environments run in parallel
- [ ] **Resource cleanup**: Implement `IDisposable` if managing unmanaged resources

**Sources**: [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:22-101]()

## Related Interfaces

### IDiscreteProxy<T>

Proxy interface used by local training agents to interact with environment batches:

```csharp
interface IDiscreteProxy<T>
{
    ValueTask<Dictionary<Guid, int[]>> SelectActionsBatchAsync(
        List<(Guid environmentId, T state)> stateInfos, 
        bool isTraining);
    
    ValueTask UploadTransitionsAsync(
        IEnumerable<TransitionPortable<T>> transitions);
    
    ValueTask OptimizeModelAsync();
    ValueTask ResetStates(List<(Guid environmentId, bool dones)> environmentIds);
    ValueTask SaveAsync(string path);
    ValueTask LoadAsync(string path);
}
```

See [Agent Interfaces](#12.1) for complete documentation.

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalDiscretePPOAgent.cs:15-153]()

### IContinuousProxy<T>

Proxy interface for continuous action spaces:

```csharp
interface IContinuousProxy<T>
{
    ValueTask<Dictionary<Guid, (int[] discreteActions, float[] continuousActions)>> 
        SelectActionsBatchAsync(
            List<(Guid environmentId, T state)> stateInfos, 
            bool isTraining);
    
    // ... other methods same as IDiscreteProxy
}
```

**Sources**: [src/RLMatrix/Agents/PPO/Implementations/LocalContinouosPPOAgent.cs:15-162]()

## Error Handling Guidelines

### Invalid Action Indices

Environments should validate action indices:

```csharp
if (actionsIds.Length != actionSize.Length)
    throw new ArgumentException("Action count mismatch");

for (int i = 0; i < actionsIds.Length; i++)
{
    if (actionsIds[i] < 0 || actionsIds[i] >= actionSize[i])
        throw new ArgumentOutOfRangeException(
            $"Action {actionsIds[i]} invalid for head {i}");
}
```

### State Dimension Mismatches

Ensure observations always match declared `stateSize`:

```csharp
var obs = await observationProvider();
if (obs.Length != (int)stateSize)
    throw new InvalidOperationException("Observation size mismatch");
```

### Reset Failures

If reset fails, the environment may be in an invalid state. Consider implementing:

```csharp
try
{
    await Reset();
}
catch (Exception ex)
{
    // Log error, mark environment as faulted
    throw new EnvironmentException("Reset failed", ex);
}
```

**Sources**: Derived from best practices in [src/RLMatrix.Godot/RLMatrixGodotEnv.cs:79-97]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/RLMatrix.Common/DQNAgentOptions.cs](src/RLMatrix.Common/DQNAgentOptions.cs)
- [src/RLMatrix.Common/PPOAgentOptions.cs](src/RLMatrix.Common/PPOAgentOptions.cs)
- [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs](src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs)
- [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs](src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs)
- [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs](src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs)
- [src/RLMatrix/GAIL/GAIL.cs](src/RLMatrix/GAIL/GAIL.cs)

</details>



This page provides a comprehensive reference for all configuration option classes in RLMatrix. These classes control hyperparameters, network architecture, algorithm variants, and optimization settings for RL agents.

For information about how to use these options when creating agents, see [Local Training](#4.1) and [Distributed Training](#4.2). For algorithm-specific implementation details, see [PPO Algorithm Details](#5.1) and [DQN Algorithm Details](#6.1).

## Overview

RLMatrix provides three primary configuration classes:

- `PPOAgentOptions` - Configuration for Proximal Policy Optimization agents
- `DQNAgentOptions` - Configuration for Deep Q-Network agents  
- `GAILOptions` - Configuration for Generative Adversarial Imitation Learning (experimental)

All agent option classes implement the `IAgentOptions` interface, which defines common optimizer settings.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:1-146](), [src/RLMatrix.Common/DQNAgentOptions.cs:1-249](), [src/RLMatrix/GAIL/GAIL.cs:1-197]()

## Configuration Class Hierarchy

```mermaid
graph TB
    IAgentOptions["«interface»<br/>IAgentOptions"]
    PPOAgentOptions["PPOAgentOptions"]
    DQNAgentOptions["DQNAgentOptions"]
    GAILOptions["GAILOptions"]
    
    PPOAgentFactory["PPOAgentFactory&lt;T&gt;"]
    DiscreteQAgentFactory["DiscreteQAgentFactory&lt;T&gt;"]
    GAIL["GAIL&lt;T&gt;"]
    
    PPOOptimize["PPOOptimize&lt;T&gt;"]
    QOptimize["QOptimize&lt;T&gt;"]
    
    IAgentOptions -.->|"implements"| PPOAgentOptions
    IAgentOptions -.->|"implements"| DQNAgentOptions
    
    PPOAgentOptions -->|"passed to"| PPOAgentFactory
    DQNAgentOptions -->|"passed to"| DiscreteQAgentFactory
    GAILOptions -->|"passed to"| GAIL
    
    PPOAgentFactory -->|"creates"| PPOOptimize
    DiscreteQAgentFactory -->|"creates"| QOptimize
    
    PPOOptimize -->|"uses options"| PPOAgentOptions
    QOptimize -->|"uses options"| DQNAgentOptions
    
    GAIL -.->|"optional augmentation"| PPOOptimize
    GAIL -.->|"optional augmentation"| QOptimize
```

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:10](), [src/RLMatrix.Common/DQNAgentOptions.cs:8](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:1-126](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:1-565]()

## Common Options (IAgentOptions Interface)

These properties are shared by both `PPOAgentOptions` and `DQNAgentOptions`:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `AdamBeta1` | `float` | `0.99f` | First moment decay rate for Adam optimizer (momentum) |
| `AdamBeta2` | `float` | `0.99f` | Second moment decay rate for Adam optimizer (RMSprop-like term) |
| `AdamEpsilon` | `float` | `1e-8f` | Small constant added to denominator for numerical stability in Adam |
| `L2RegularizationWeight` | `float` | `0.001f` | Weight decay coefficient for L2 regularization |
| `UseAdamAmsgrad` | `bool` | `true` | Whether to use AMSGrad variant of Adam optimizer |

**Notes:**
- `AdamBeta1` and `AdamBeta2` should typically be kept equal unless you have specific requirements. See the research paper: https://openreview.net/pdf?id=m9Jfdz4ymO
- These settings directly configure the `torch.optim.Adam()` optimizer in TorchSharp

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:13-21](), [src/RLMatrix.Common/DQNAgentOptions.cs:10-18](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:17-30](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:24-30]()

## PPOAgentOptions

Configuration class for Proximal Policy Optimization agents. Used by `DiscretePPOAgent`, `ContinuousPPOAgent`, and their recurrent variants.

### Constructor

```csharp
public PPOAgentOptions(
    int batchSize = 16,
    int minibatchSize = 1,
    int memorySize = 10000,
    float gamma = 0.99f,
    float gaeLambda = 0.95f,
    float lr = 1e-5f,
    int depth = 2,
    int width = 1024,
    float clipEpsilon = 0.2f,
    float vClipRange = 0.2f,
    float cValue = 0.5f,
    int ppoEpochs = 2,
    float clipGradNorm = 0.5f,
    float entropyCoefficient = 0.1f,
    bool useRNN = false,
    float adamBeta1 = 0.99f,
    float adamBeta2 = 0.99f,
    float adamEpsilon = 1e-8f,
    float l2RegularizationWeight = 0.001f,
    bool useAdamAmsgrad = true)
```

### Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| **Training Parameters** ||||
| `BatchSize` | `int` | `16` | Number of episodes in each training batch. No optimization occurs until this many episodes are accumulated. Replay buffer is cleared after each optimization step. |
| `MinibatchSize` | `int` | `1` | Number of transitions per minibatch during optimization. Values > 1 split long episodes to avoid VRAM overflow. Defaults to 1 (no minibatching). |
| `MemorySize` | `int` | `10000` | Maximum number of experiences stored in replay buffer. Oldest experiences are discarded as new ones arrive. |
| `Gamma` | `float` | `0.99f` | Discount factor for future rewards. Higher values prioritize long-term rewards. |
| `GaeLambda` | `float` | `0.95f` | Lambda parameter for Generalized Advantage Estimation. Controls bias-variance tradeoff. |
| `PPOEpochs` | `int` | `2` | Number of full passes through the batch during each optimization step. |
| **Learning Rate** ||||
| `LR` | `float` | `1e-5f` | Learning rate for both actor and critic networks. |
| **Network Architecture** ||||
| `Depth` | `int` | `2` | Number of hidden layers in neural networks. |
| `Width` | `int` | `1024` | Number of neurons per hidden layer. |
| `UseRNN` | `bool` | `false` | Whether to use recurrent (LSTM) networks for temporal dependencies. |
| **PPO Algorithm** ||||
| `ClipEpsilon` | `float` | `0.2f` | Clipping factor for PPO objective function. Prevents excessively large policy updates. |
| `VClipRange` | `float` | `0.2f` | Clipping range for value function loss. Limits changes to value estimates. |
| `CValue` | `float` | `0.5f` | Coefficient for value loss in total loss calculation. |
| `EntropyCoefficient` | `float` | `0.1f` | Coefficient for entropy bonus. Encourages exploration by penalizing overly deterministic policies. |
| `ClipGradNorm` | `float` | `0.5f` | Maximum gradient norm for gradient clipping. Prevents unstable large updates. |

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:102-145](), [src/RLMatrix.Common/PPOAgentOptions.cs:10-101]()

### Usage in PPO Agent Factory

```mermaid
graph LR
    Options["PPOAgentOptions"]
    Factory["PPOAgentFactory&lt;T&gt;::ComposeDiscretePPOAgent<br/>ComposeDiscretePPOAgent()"]
    
    ActorNet["actorNet<br/>Module&lt;Tensor,Tensor&gt;"]
    CriticNet["criticNet<br/>Module&lt;Tensor,Tensor&gt;"]
    
    ActorOptim["actorOptimizer<br/>torch.optim.Adam()"]
    CriticOptim["criticOptimizer<br/>torch.optim.Adam()"]
    
    ActorSched["actorLrScheduler<br/>CyclicLR"]
    CriticSched["criticLrScheduler<br/>CyclicLR"]
    
    PPOOpt["PPOOptimize&lt;T&gt;"]
    Agent["DiscretePPOAgent&lt;T&gt;<br/>or DiscreteRecurrentPPOAgent&lt;T&gt;"]
    
    Options -->|"LR, Width, Depth, UseRNN"| Factory
    Factory -->|"creates with Width, Depth"| ActorNet
    Factory -->|"creates with Width, Depth"| CriticNet
    
    Options -->|"LR, AdamBeta1/2<br/>AdamEpsilon<br/>L2RegularizationWeight<br/>UseAdamAmsgrad"| ActorOptim
    Options -->|"LR, AdamBeta1/2<br/>AdamEpsilon<br/>L2RegularizationWeight<br/>UseAdamAmsgrad"| CriticOptim
    
    Options -->|"LR * 0.5, LR * 2"| ActorSched
    Options -->|"LR * 0.5, LR * 2"| CriticSched
    
    ActorNet --> PPOOpt
    CriticNet --> PPOOpt
    ActorOptim --> PPOOpt
    CriticOptim --> PPOOpt
    ActorSched --> PPOOpt
    CriticSched --> PPOOpt
    Options -->|"all properties"| PPOOpt
    
    PPOOpt --> Agent
    Options -->|"MemorySize"| Agent
```

**Sources:** [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-65](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:67-124]()

## DQNAgentOptions

Configuration class for Deep Q-Network agents. Used by `ComposableQDiscreteAgent` and supports multiple DQN variants (Double DQN, Dueling DQN, Categorical DQN, Noisy DQN, Prioritized Experience Replay).

### Constructor

```csharp
public DQNAgentOptions(
    int batchSize = 64,
    int memorySize = 10000,
    float gamma = 0.99f,
    float epsStart = 1.0f,
    float epsEnd = 0.005f,
    float epsDecay = 80f,
    float tau = 0.5f,
    float lr = 0.001f,
    int depth = 2,
    int width = 1024,
    int numAtoms = 51,
    float gaussianNoiseStd = 0.2f,
    float vMin = 1f,
    float vMax = 400f,
    float priorityEpsilon = 0.01f,
    int softUpdateInterval = 1,
    int nStepReturn = 0,
    bool doubleDQN = false,
    bool duelingDQN = false,
    bool noisyLayers = false,
    bool categoricalDQN = false,
    bool prioritizedExperienceReplay = false,
    bool batchedActionProcessing = false,
    bool boltzmannExploration = false,
    float noisyLayersScale = 0.00015f,
    float adamBeta1 = 0.99f,
    float adamBeta2 = 0.99f,
    float adamEpsilon = 1e-8f,
    float l2RegularizationWeight = 0.001f,
    bool useAdamAmsgrad = true)
```

### Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| **Training Parameters** ||||
| `BatchSize` | `int` | `64` | Number of experiences sampled from memory during each update. Larger values improve stability but increase computational cost. |
| `MemorySize` | `int` | `10000` | Maximum number of experiences in replay buffer. Oldest experiences are discarded as buffer fills. |
| `GAMMA` | `float` | `0.99f` | Discount factor for Q-value calculation. Higher values prioritize long-term rewards. |
| **Exploration (Epsilon-Greedy)** ||||
| `EPS_START` | `float` | `1.0f` | Initial epsilon for epsilon-greedy exploration. Start with high exploration. |
| `EPS_END` | `float` | `0.005f` | Minimum epsilon value. Agent continues to explore occasionally even when trained. |
| `EPS_DECAY` | `float` | `80f` | Rate at which epsilon decreases. Controls transition from exploration to exploitation. |
| **Network Updates** ||||
| `TAU` | `float` | `0.5f` | Soft update rate for target network. Lower values = more gradual updates = more stable learning. |
| `SoftUpdateInterval` | `int` | `1` | Number of optimization steps between target network updates. |
| **Learning Rate** ||||
| `LR` | `float` | `0.001f` | Learning rate for policy network optimizer. |
| **Network Architecture** ||||
| `Depth` | `int` | `2` | Number of hidden layers in neural networks. |
| `Width` | `int` | `1024` | Number of neurons per hidden layer. |
| **Categorical DQN (C51)** ||||
| `CategoricalDQN` | `bool` | `false` | Enable Categorical DQN for distributional value estimation. |
| `NumAtoms` | `int` | `51` | Number of atoms in value distribution (for Categorical DQN). |
| `VMin` | `float` | `1f` | Minimum value of support for value distribution. |
| `VMax` | `float` | `400f` | Maximum value of support for value distribution. |
| **Algorithm Variants** ||||
| `DoubleDQN` | `bool` | `false` | Enable Double DQN to reduce overestimation bias. |
| `DuelingDQN` | `bool` | `false` | Enable Dueling DQN architecture (separate value and advantage streams). |
| `NoisyLayers` | `bool` | `false` | Enable Noisy Networks for exploration via learned noise. |
| `NoisyLayersScale` | `float` | `0.00015f` | Scale of noise in Noisy Networks. |
| `PrioritizedExperienceReplay` | `bool` | `false` | Enable Prioritized Experience Replay (PER). |
| `PriorityEpsilon` | `float` | `0.01f` | Small constant added to priorities in PER to ensure non-zero sampling probability. |
| `NStepReturn` | `int` | `0` | Number of steps for n-step returns. 0 = one-step TD target. |
| **Advanced Options** ||||
| `BatchedInputProcessing` | `bool` | `false` | Process all environment states in a single batch during action selection. Requires stochastic environments to avoid identical actions. |
| `BoltzmannExploration` | `bool` | `false` | Use Boltzmann (softmax) exploration instead of epsilon-greedy. |
| `GaussianNoiseStd` | `float` | `0.2f` | Standard deviation for Gaussian noise exploration. |

**Sources:** [src/RLMatrix.Common/DQNAgentOptions.cs:184-248](), [src/RLMatrix.Common/DQNAgentOptions.cs:8-183]()

### Usage in DQN Agent Factory

```mermaid
graph TB
    Options["DQNAgentOptions"]
    Factory["DiscreteQAgentFactory&lt;T&gt;::ComposeQAgent()"]
    
    NetProvider["IDQNNetProvider&lt;T&gt;<br/>or DQNNetProvider&lt;T&gt;"]
    PolicyNet["policyNet<br/>Module&lt;Tensor,Tensor&gt;"]
    TargetNet["targetNet<br/>Module&lt;Tensor,Tensor&gt;"]
    
    Optimizer["optimizer<br/>torch.optim.Adam()"]
    LRScheduler["lrScheduler<br/>CyclicLR"]
    
    Memory["Memory<br/>IMemory&lt;T&gt;"]
    ReplayMem["ReplayMemory&lt;T&gt;"]
    PriorMem["PrioritizedReplayMemory&lt;T&gt;"]
    
    QOpt["QOptimize&lt;T&gt;"]
    
    SelectFunc["SelectActionsFunc<br/>Func&lt;T[],agent,bool,int[][]&gt;"]
    VanillaSelect["VanillaActionSelection"]
    NoisySelect["NoisyActionSelection"]
    CatSelect["CategoricalActionSelection"]
    BoltzmannSelect["BoltzmannExploration variants"]
    
    Agent["ComposableQDiscreteAgent&lt;T&gt;"]
    
    Options -->|"variant flags"| Factory
    Factory -->|"Width, Depth<br/>DuelingDQN, CategoricalDQN"| NetProvider
    NetProvider -->|"NoisyLayers, NoisyLayersScale<br/>NumAtoms"| PolicyNet
    NetProvider -->|"NoisyLayers, NoisyLayersScale<br/>NumAtoms"| TargetNet
    
    Options -->|"LR, AdamBeta1/2<br/>AdamEpsilon<br/>L2RegularizationWeight<br/>UseAdamAmsgrad"| Optimizer
    Options -->|"LR * 0.5, LR * 2"| LRScheduler
    
    Options -->|"PrioritizedExperienceReplay"| Memory
    Memory -->|"false"| ReplayMem
    Memory -->|"true"| PriorMem
    Options -->|"MemorySize"| ReplayMem
    Options -->|"MemorySize"| PriorMem
    
    PolicyNet --> QOpt
    TargetNet --> QOpt
    Optimizer --> QOpt
    LRScheduler --> QOpt
    Options -->|"all properties"| QOpt
    
    Options -->|"NoisyLayers<br/>CategoricalDQN<br/>BatchedInputProcessing<br/>BoltzmannExploration"| SelectFunc
    SelectFunc -.->|"permutations"| VanillaSelect
    SelectFunc -.->|"permutations"| NoisySelect
    SelectFunc -.->|"permutations"| CatSelect
    SelectFunc -.->|"permutations"| BoltzmannSelect
    
    QOpt --> Agent
    SelectFunc --> Agent
    Memory --> Agent
    PolicyNet --> Agent
    TargetNet --> Agent
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:16-99](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:101-118](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-151]()

### DQN Variant Selection Logic

The `DiscreteQAgentFactory` uses pattern matching on option flags to compose the appropriate agent variant:

```mermaid
graph TD
    Start["DiscreteQAgentFactory.ComposeQAgent()"]
    
    CheckPER{"PrioritizedExperienceReplay?"}
    SelectMemory["Select IMemory implementation"]
    
    CheckNet{"DuelingDQN?<br/>CategoricalDQN?"}
    SelectNet["Select network architecture"]
    
    CheckCalc{"CategoricalDQN?"}
    SelectCalc["Select tensor calculators"]
    
    CheckAction{"BatchedInputProcessing?<br/>BoltzmannExploration?<br/>NoisyLayers?<br/>CategoricalDQN?"}
    SelectAction["Pattern match to select<br/>action selection function"]
    
    Compose["Compose ComposableQDiscreteAgent"]
    
    Start --> CheckPER
    CheckPER -->|"true"| SelectMemory
    CheckPER -->|"false"| SelectMemory
    SelectMemory --> CheckNet
    CheckNet --> SelectNet
    SelectNet --> CheckCalc
    CheckCalc --> SelectCalc
    SelectCalc --> CheckAction
    CheckAction --> SelectAction
    SelectAction --> Compose
    
    SelectMemory -.->|"creates"| PRM["PrioritizedReplayMemory&lt;T&gt;"]
    SelectMemory -.->|"creates"| RM["ReplayMemory&lt;T&gt;"]
    
    SelectCalc -.->|"creates"| BaseCalc["Base*<br/>implementations"]
    SelectCalc -.->|"creates"| CatCalc["Categorical*<br/>implementations"]
    
    SelectAction -.->|"16 permutations"| Actions["VanillaActionSelection<br/>NoisyActionSelection<br/>CategoricalActionSelection<br/>etc."]
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:36-54](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:106-118](), [src/RLMatrix/Agents/DQN/Implementations/DiscreteQAgentFactory.cs:122-151]()

## GAILOptions

Configuration class for Generative Adversarial Imitation Learning. **Note: GAIL implementation is currently experimental and non-functional** (see TODO comment at [src/RLMatrix/GAIL/GAIL.cs:18]()).

### Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `LR` | `float` | - | Learning rate for discriminator network. |
| `NNWidth` | `int` | - | Width of discriminator hidden layers. |
| `NNDepth` | `int` | - | Depth of discriminator network. |
| `BatchSize` | `int` | - | Batch size for discriminator training. |
| `rewardFactor` | `float` | - | Scaling factor for reward augmentation from discriminator. |

### Usage Pattern

GAIL is designed to augment rewards by training a discriminator to distinguish expert demonstrations from agent experiences:

1. Instantiate `GAIL<T>` with expert demonstrations buffer and options
2. Agent factory calls `GAIL.Initialise()` with environment dimensions
3. During training, `GAIL.OptimiseDiscriminator()` trains the discriminator
4. `GAIL.AugmentRewards()` modifies rewards based on discriminator output

**Current Status:** The discriminator optimization method is not implemented ([src/RLMatrix/GAIL/GAIL.cs:128-193]()), marked with `throw new NotImplementedException()`.

**Sources:** [src/RLMatrix/GAIL/GAIL.cs:19-48](), [src/RLMatrix/GAIL/GAIL.cs:50-83](), [src/RLMatrix/GAIL/GAIL.cs:85-125]()

## Option Usage in Optimization

This diagram shows how options flow through the optimization loop:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Factory as "AgentFactory"
    participant Optimizer as "PPOOptimize/QOptimize"
    participant AdamOpt as "torch.optim.Adam"
    participant Scheduler as "LRScheduler"
    participant Net as "Neural Networks"
    
    User->>Factory: "Pass PPOAgentOptions/<br/>DQNAgentOptions"
    Factory->>Net: "Create with Width, Depth"
    Factory->>AdamOpt: "Create with LR, AdamBeta1/2,<br/>AdamEpsilon, L2RegularizationWeight,<br/>UseAdamAmsgrad"
    Factory->>Scheduler: "Create with LR range"
    Factory->>Optimizer: "Create with options,<br/>networks, optimizers"
    
    loop Training Loop
        User->>Optimizer: "Optimize(ReplayBuffer)"
        
        alt PPO
            Optimizer->>Optimizer: "Use BatchSize, Gamma,<br/>GaeLambda, ClipEpsilon,<br/>VClipRange, CValue,<br/>EntropyCoefficient"
            Optimizer->>Optimizer: "Loop PPOEpochs times"
            Optimizer->>Optimizer: "Split into MinibatchSize chunks"
        else DQN
            Optimizer->>Optimizer: "Use BatchSize, GAMMA,<br/>TAU"
            Optimizer->>Optimizer: "Check SoftUpdateInterval"
        end
        
        Optimizer->>Net: "Forward pass"
        Optimizer->>Optimizer: "Compute loss"
        Optimizer->>AdamOpt: "zero_grad(), step()"
        Optimizer->>Scheduler: "step()"
        
        alt DQN with PER
            Optimizer->>Optimizer: "Use PriorityEpsilon<br/>to update priorities"
        end
    end
```

**Sources:** [src/RLMatrix/Agents/DQN/Implementations/QOptimize.cs:28-112](), [src/RLMatrix/Agents/PPO/Implementations/PPOAgentFactory.cs:9-65]()

## Best Practices

### PPO Configuration

- **Start Conservative:** Use default `ClipEpsilon=0.2f` and `VClipRange=0.2f`. Only increase if training is too conservative.
- **Batch Size:** Larger `BatchSize` (e.g., 32-64) improves stability but requires more memory. Smaller values (8-16) for sample-efficient tasks.
- **Minibatching:** Use `MinibatchSize > 1` only for very long episodes that cause VRAM issues. It degrades learning quality.
- **GAE Lambda:** `GaeLambda=0.95f` is a good default. Increase toward 1.0 for problems requiring long-term credit assignment.
- **Entropy:** Start with `EntropyCoefficient=0.1f`. Decrease if policy is too random, increase if converging too quickly to suboptimal policies.

### DQN Configuration

- **Epsilon Schedule:** Default `EPS_START=1.0f, EPS_END=0.005f, EPS_DECAY=80f` works well. Adjust `EPS_DECAY` based on episode count.
- **Target Network:** `TAU=0.5f` for moderate update speed. Decrease (e.g., `0.001f`) for harder problems requiring more stable targets.
- **Variants:** Start vanilla DQN, then add:
  1. `DoubleDQN=true` (reduces overestimation, minimal cost)
  2. `DuelingDQN=true` (improves value estimation, slight cost)
  3. `PrioritizedExperienceReplay=true` (sample efficiency, memory overhead)
  4. `CategoricalDQN=true` (distributional RL, significant cost)
- **Noisy Layers:** Use `NoisyLayers=true` instead of epsilon-greedy for consistent exploration. Mutually exclusive approaches.
- **Batched Processing:** Only enable `BatchedInputProcessing=true` with stochastic environments to avoid all agents taking identical actions.

### Common Options

- **Adam Betas:** Keep `AdamBeta1=AdamBeta2=0.99f` unless you have specific requirements from research papers.
- **Learning Rate:** Start with PPO default `LR=1e-5f` or DQN default `LR=0.001f`. Adjust based on loss curves.
- **Network Size:** `Width=1024, Depth=2` is reasonable. Increase for complex tasks, decrease for simple tasks or limited compute.
- **L2 Regularization:** Default `L2RegularizationWeight=0.001f` helps prevent overfitting. Adjust if seeing divergence or underfitting.

**Sources:** [src/RLMatrix.Common/PPOAgentOptions.cs:1-146](), [src/RLMatrix.Common/DQNAgentOptions.cs:1-249]()

---

# Page: Contributing and License

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RLMatrix.sln](RLMatrix.sln)
- [RLMatrixDualLicense.md](RLMatrixDualLicense.md)
- [examples/Godot/BallBalance/.godot/editor/BallBalanceEnv.cs-folding-81ddcb1f0d1d89e4c4ee56ed09a7d3ff.cfg](examples/Godot/BallBalance/.godot/editor/BallBalanceEnv.cs-folding-81ddcb1f0d1d89e4c4ee56ed09a7d3ff.cfg)

</details>



This document describes the licensing model for RLMatrix and guidelines for contributing to the project. RLMatrix uses a dual-license system that provides free use under the MIT License for individuals, academic institutions, and small organizations, while requiring a commercial license for larger entities. Understanding which license applies to your use case is essential before using or contributing to RLMatrix.

For information about the package structure and distribution of RLMatrix components, see [Package Structure](#1.2).

## License Overview

RLMatrix operates under a **dual-license model** that balances open-source accessibility with commercial sustainability. The framework and all its components (RLMatrix, RLMatrix.Common, RLMatrix.Toolkit, RLMatrix.Server, RLMatrix.Remote, RLMatrix.Dashboard, RLMatrix.Godot) are licensed under either the MIT License or a Commercial License, depending on the user's organizational characteristics.

### License Selection Criteria

```mermaid
graph TD
    Start["User wants to use RLMatrix"]
    CheckType{"Is user an individual,<br/>academic institution, or<br/>small organization?"}
    CheckCapital{"Does organization have<br/>capital/value > $100,000 USD?"}
    CheckRevenue{"Does organization have<br/>annual revenue > $100,000 USD?"}
    CheckAffiliate{"Is organization a subsidiary,<br/>parent, or affiliate of<br/>company meeting above criteria?"}
    
    UseMIT["Use under MIT License<br/>(Free)"]
    NeedCommercial["Requires Commercial License<br/>(Contact adrian@sieradzki.io)"]
    
    Start --> CheckType
    CheckType -->|Individual/Academic| UseMIT
    CheckType -->|Organization| CheckCapital
    CheckCapital -->|No| CheckRevenue
    CheckCapital -->|Yes| NeedCommercial
    CheckRevenue -->|No| CheckAffiliate
    CheckRevenue -->|Yes| NeedCommercial
    CheckAffiliate -->|No| UseMIT
    CheckAffiliate -->|Yes| NeedCommercial
```

**Sources:** [RLMatrixDualLicense.md:17-29]()

### Dual License Structure

| License Type | Eligibility | Cost | Use Cases |
|--------------|-------------|------|-----------|
| **MIT License** | Individuals, academic institutions, organizations with capital < $100k USD AND revenue < $100k USD AND not affiliated with larger entities | Free | Research, education, indie game development, personal projects, small business applications |
| **Commercial License** | Organizations with capital ≥ $100k USD OR revenue ≥ $100k USD OR subsidiaries/affiliates of such companies | Contact for pricing | Enterprise applications, commercial products at scale, large corporation usage |

**Sources:** [RLMatrixDualLicense.md:5-29]()

## MIT License Terms

The MIT License portion of RLMatrix provides permissive terms for eligible users, allowing commercial use, modification, and distribution.

### MIT License Text

The MIT License for RLMatrix grants the following permissions [RLMatrixDualLicense.md:7-13]():

- **Use**: Run RLMatrix for any purpose
- **Copy**: Create copies of the software
- **Modify**: Make changes to the source code
- **Merge**: Combine with other software
- **Publish**: Make the software available publicly
- **Distribute**: Share with others
- **Sublicense**: Grant these rights to others
- **Sell**: Include in commercial products (for eligible users)

### Key Requirements for MIT License Users

When using RLMatrix under the MIT License, you must:

1. **Include License Notice**: Include the full text of the Comprehensive Dual License Agreement with any distribution [RLMatrixDualLicense.md:49-52]()
2. **Retain Attribution**: Keep all copyright, patent, trademark, and attribution notices from the source [RLMatrixDualLicense.md:51]()
3. **Indicate Modifications**: Clearly mark any changes made to RLMatrix [RLMatrixDualLicense.md:52]()

### Permitted Commercial Activities Under MIT License

For users qualifying for the MIT License, the following commercial activities are explicitly permitted [RLMatrixDualLicense.md:39-44]():

- Creating and selling games or software that incorporate RLMatrix
- Developing and monetizing products or services built with RLMatrix
- Using RLMatrix in commercial projects, including game development
- No additional fees beyond the eligibility criteria in Section 2

**Sources:** [RLMatrixDualLicense.md:5-14](), [RLMatrixDualLicense.md:39-52]()

## Commercial License Requirements

Organizations that meet any of the following criteria must obtain a commercial license [RLMatrixDualLicense.md:15-23]():

### Commercial License Criteria

```mermaid
graph LR
    subgraph "Requires Commercial License"
        Capital["Capital or value<br/>≥ $100,000 USD"]
        Revenue["Annual revenue<br/>≥ $100,000 USD"]
        Affiliate["Subsidiary, parent, or affiliate<br/>of company meeting criteria"]
    end
    
    Commercial["Commercial License Required<br/>Contact: adrian@sieradzki.io"]
    
    Capital --> Commercial
    Revenue --> Commercial
    Affiliate --> Commercial
```

### Transition to Commercial License

If an entity initially qualifies for the MIT License but later meets commercial license criteria, they must transition within 30 days [RLMatrixDualLicense.md:103-105]():

1. Entity experiences growth exceeding $100k capital/revenue threshold
2. Entity becomes affiliated with larger organization
3. **Required Action**: Obtain commercial license within 30 days
4. Contact: adrian@sieradzki.io

**Sources:** [RLMatrixDualLicense.md:15-29](), [RLMatrixDualLicense.md:103-105]()

## Derivative Works and Partial Code Usage

A critical aspect of RLMatrix licensing is that **all derivative works and partial code usage** are subject to the same dual-license terms.

### Scope of Application

The dual-license terms apply to [RLMatrixDualLicense.md:67-73]():

```mermaid
graph TB
    RLMatrix["RLMatrix Source Code"]
    
    subgraph "Subject to Dual License"
        Complete["Complete derivative works<br/>or modifications"]
        Partial["Partial code usage:<br/>functions, classes, algorithms"]
        Snippets["Code snippets"]
        Derived["Any software incorporating<br/>or derived from any part"]
    end
    
    RLMatrix --> Complete
    RLMatrix --> Partial
    RLMatrix --> Snippets
    RLMatrix --> Derived
    
    Complete --> License["Must comply with<br/>Dual License Agreement"]
    Partial --> License
    Snippets --> License
    Derived --> License
```

### Requirements for Derivative Works

When creating works derived from or incorporating RLMatrix code [RLMatrixDualLicense.md:74-84]():

#### For MIT-Licensed Derivatives

1. Work MUST be licensed under the Comprehensive Dual License Agreement
2. Include copy of entire license agreement with distribution
3. State clearly that it uses/is based on RLMatrix
4. Include link to original RLMatrix project

#### For Commercially-Licensed Derivatives

1. Terms of commercial license apply to the work
2. Distribution must comply with commercial license terms

### User Requirements for Derivative Works

Users of derivative works or partial code are subject to the same criteria as original RLMatrix users [RLMatrixDualLicense.md:85-93]():

| User Type | License Required |
|-----------|------------------|
| Meets MIT criteria (< $100k capital/revenue, not affiliated) | May use under MIT terms |
| Meets commercial criteria (≥ $100k capital/revenue OR affiliated) | MUST obtain commercial license |

**Important**: A derivative work created under MIT License still requires commercial licensing for users meeting commercial criteria [RLMatrixDualLicense.md:90]().

### No Circumvention Provision

The use of derivative works, partial code, or any incorporation of RLMatrix does not exempt entities from commercial licensing requirements [RLMatrixDualLicense.md:97-98]().

**Sources:** [RLMatrixDualLicense.md:66-102]()

## Contributing to RLMatrix

RLMatrix welcomes contributions from the community. The project is hosted at https://github.com/asieradzk/RL_Matrix.

### Contribution License Agreement

By submitting modifications to RLMatrix, contributors agree that their contributions will be licensed under the same Comprehensive Dual License Agreement [RLMatrixDualLicense.md:57-60]():

```mermaid
sequenceDiagram
    participant Contributor
    participant GitHub as "GitHub Repository"
    participant Project as "RLMatrix Project"
    participant License as "Dual License Agreement"
    
    Contributor->>GitHub: Submit Pull Request
    Note over Contributor,GitHub: Contribution includes code changes
    GitHub->>Project: Review contribution
    Project->>License: Contribution licensed under<br/>Dual License Agreement
    License->>Contributor: Grants same rights as MIT License<br/>for eligible users
    License->>License: Requires commercial license<br/>for commercial users
```

### Intellectual Property

Contributors should note [RLMatrixDualLicense.md:62-63]():

- This license does not grant rights to use RLMatrix trademarks, service marks, or logos
- Use of such marks requires separate written permission from the copyright holder

### Project Structure

The RLMatrix solution consists of multiple projects [RLMatrix.sln:6-45]():

| Project | Path | Type | Purpose |
|---------|------|------|---------|
| RLMatrix | `src/RLMatrix/RLMatrix.csproj` | Core Library | RL algorithms (PPO, DQN, GAIL) |
| RLMatrix.Common | `src/RLMatrix.Common/RLMatrix.Common.csproj` | Shared Library | Common types and options |
| RLMatrix.Toolkit | `src/RLMatrix.Toolkit/RLMatrix.Toolkit.csproj` | Source Generator | Compile-time code generation |
| RLMatrix.Server | `src/RLMatrix.Server/RLMatrix.Server.csproj` | Server | Distributed training hub |
| RLMatrix.Remote | `src/RLMatrix.Remote/RLMatrix.Remote.csproj` | Client Library | Remote agent infrastructure |
| RLMatrix.Common.Remote | `src/RLMatrix.Common.Remote/RLMatrix.Common.Remote.csproj` | Shared Library | SignalR client utilities |
| RLMatrix.Dashboard | `src/RLMatrix.Dashboard/RLMatrix.Dashboard.csproj` | Web Application | Blazor monitoring UI |

### Example Projects

The repository includes example projects demonstrating various features [RLMatrix.sln:10-39]():

- **CartPole-v1**: Basic PPO/DQN training example
- **LunarLander**: Continuous control example
- **BallBalance** (Godot): Game engine integration example
- **CartPole-v1-Server/Client**: Networked training example

**Sources:** [RLMatrixDualLicense.md:57-63](), [RLMatrix.sln:1-173]()

## Enforcement and Compliance

RLMatrix maintains strict enforcement mechanisms to protect the dual-license model.

### Audit Rights

By using RLMatrix, users agree to [RLMatrixDualLicense.md:107-112]():

1. **Proof of Eligibility**: May be requested for MIT License use
2. **Financial Information**: Must be provided within one month of request to verify eligibility
3. **Audit Cooperation**: Must cooperate with audits and provide necessary information

### Violation Penalties

License violations result in immediate termination and the following penalties [RLMatrixDualLicense.md:113-123]():

| Violation Type | Penalty |
|----------------|---------|
| Each instance of unauthorized use | $300,000 USD |
| Continued unauthorized use per day (after notification) | $10,000 USD per day |
| Legal fees and costs | Full payment required |
| Additional damages | As determined by court |

```mermaid
graph TD
    Violation["License Violation Detected"]
    Notification["Notification sent to violator"]
    Immediate["Immediate license termination"]
    
    OneTime["One-time fee:<br/>$300,000 USD per instance"]
    Daily["Daily fee:<br/>$10,000 USD per day<br/>for continued violation"]
    Legal["Legal fees and costs"]
    Additional["Additional damages"]
    
    Violation --> Notification
    Notification --> Immediate
    Immediate --> OneTime
    Notification --> Daily
    Immediate --> Legal
    Immediate --> Additional
```

### Termination Conditions

License may be terminated for [RLMatrixDualLicense.md:124-126]():

- Failure to comply with agreement terms
- Failure to provide requested information
- Refusal to cooperate with audit

Upon termination:
- Cease all use of RLMatrix
- Destroy all copies in possession

### Retroactive License Changes

The project reserves the right to modify license terms, with changes applying retroactively [RLMatrixDualLicense.md:140-142]():

- Changes effective immediately upon online posting
- Apply retroactively to all existing versions
- Apply to all derivative works and partial implementations
- Users responsible for checking for updates and ensuring compliance

**Sources:** [RLMatrixDualLicense.md:107-126](), [RLMatrixDualLicense.md:140-142]()

## Warranty and Liability

### Warranty Disclaimer

RLMatrix is provided "AS IS" without warranty of any kind [RLMatrixDualLicense.md:132-134]():

- No express or implied warranties
- No warranties of merchantability
- No warranties of fitness for particular purpose
- No warranties of non-infringement

### Export Compliance

Users are responsible for complying with all applicable export and re-export control laws and regulations [RLMatrixDualLicense.md:136-138]().

**Sources:** [RLMatrixDualLicense.md:132-138]()

## Governing Law

This agreement is governed by the laws of Poland, and any disputes will be resolved in Polish courts [RLMatrixDualLicense.md:128-130]().

**Sources:** [RLMatrixDualLicense.md:128-130]()

## Contact Information

For licensing questions, commercial license inquiries, contribution discussions, or any concerns:

**Adrian Sieradzki**  
Email: adrian@sieradzki.io

### Common Contact Reasons

| Inquiry Type | Action |
|--------------|--------|
| Commercial license purchase | Contact adrian@sieradzki.io |
| License clarification (uncertain which applies) | Contact adrian@sieradzki.io |
| Contribution guidelines | Review this page, submit PR to GitHub |
| Trademark usage permission | Contact adrian@sieradzki.io |
| Transition from MIT to Commercial | Contact adrian@sieradzki.io within 30 days |

**Sources:** [RLMatrixDualLicense.md:144-147]()

## Summary of Key License Points

```mermaid
graph TB
    subgraph "Free MIT License"
        MIT_Who["Individual, academic,<br/>small org < $100k"]
        MIT_What["Use, modify, distribute,<br/>commercial products allowed"]
        MIT_Req["Include license,<br/>retain attribution"]
    end
    
    subgraph "Paid Commercial License"
        Comm_Who["Organization ≥ $100k<br/>capital/revenue<br/>OR affiliate"]
        Comm_What["Contact for terms<br/>adrian@sieradzki.io"]
        Comm_Req["30-day transition<br/>if criteria met"]
    end
    
    subgraph "All Licenses"
        All_Deriv["Derivative works<br/>subject to same terms"]
        All_Partial["Partial code usage<br/>subject to same terms"]
        All_Enforce["Audit rights,<br/>violation penalties"]
    end
    
    MIT_Who --> MIT_What
    MIT_What --> MIT_Req
    
    Comm_Who --> Comm_What
    Comm_What --> Comm_Req
    
    MIT_Req --> All_Deriv
    Comm_Req --> All_Deriv
    All_Deriv --> All_Partial
    All_Partial --> All_Enforce
```

**Sources:** [RLMatrixDualLicense.md:1-147]()