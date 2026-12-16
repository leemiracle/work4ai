<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 10 Examples and Tutorials · fetched 2026-12-07 -->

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

