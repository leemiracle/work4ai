<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 6 DQN (Deep Q-Network) · fetched 2026-12-07 -->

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

