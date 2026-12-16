<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 4 Training Modes · fetched 2026-12-07 -->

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

