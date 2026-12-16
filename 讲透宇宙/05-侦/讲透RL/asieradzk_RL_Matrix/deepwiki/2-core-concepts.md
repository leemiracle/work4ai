<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 2 Core Concepts · fetched 2026-12-07 -->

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

