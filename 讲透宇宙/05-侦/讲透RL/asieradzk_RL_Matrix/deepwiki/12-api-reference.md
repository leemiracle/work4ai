<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 12 API Reference · fetched 2026-12-07 -->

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

