<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 7 GAIL (Generative Adversarial Imitation Learning) · fetched 2026-12-07 -->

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

