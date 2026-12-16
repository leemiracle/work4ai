<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 5 PPO (Proximal Policy Optimization) · fetched 2026-12-07 -->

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

