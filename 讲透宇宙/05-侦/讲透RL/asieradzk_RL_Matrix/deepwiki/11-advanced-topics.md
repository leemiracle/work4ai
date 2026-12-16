<!-- source: DeepWiki mcp.deepwiki.com · repo asieradzk/RL_Matrix · page 11 Advanced Topics · fetched 2026-12-07 -->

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

