<!-- source: DeepWiki mcp.deepwiki.com · repo marlbenchmark/on-policy · page 3 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [onpolicy/algorithms/mat/mat_trainer.py](onpolicy/algorithms/mat/mat_trainer.py)
- [onpolicy/algorithms/r_mappo/r_mappo.py](onpolicy/algorithms/r_mappo/r_mappo.py)
- [onpolicy/utils/valuenorm.py](onpolicy/utils/valuenorm.py)
- [requirements.txt](requirements.txt)

</details>



This page provides an overview of the reinforcement learning algorithms implemented in the on-policy repository. We focus on the multi-agent algorithms, their architectures, components, and implementation details. For information about training procedures and evaluation, see [Training & Evaluation](#5).

## Overview of Implemented Algorithms

The repository implements several multi-agent reinforcement learning algorithms, with MAPPO (Multi-Agent Proximal Policy Optimization) being the primary focus. The algorithms are designed for cooperative multi-agent tasks and follow an actor-critic architecture with centralized training and decentralized execution.

```mermaid
graph TD
    subgraph "On-Policy Algorithm Family"
        MAPPO["MAPPO
        (Multi-Agent PPO)"]
        RMAPPO["R_MAPPO
        (Recurrent MAPPO)"]
        IPPO["IPPO
        (Independent PPO)"]
        HAPPO["HAPPO
        (Heterogeneous-Agent PPO)"]
        HATRPO["HATRPO
        (Heterogeneous-Agent TRPO)"]
        MAT["MAT
        (Multi-Agent Transformer)"]
    end
    
    PPO --> MAPPO
    MAPPO --> RMAPPO
    MAPPO --> IPPO
    MAPPO --> HAPPO
    MAPPO --> MAT
    TRPO --> HATRPO
    
    classDef algo font-weight:bold;
    class MAPPO,RMAPPO,IPPO,HAPPO,HATRPO,MAT algo;
```

Sources: [README.md:7-7](), [README.md:13-20]()

## MAPPO Algorithm

MAPPO (Multi-Agent Proximal Policy Optimization) extends the PPO algorithm to multi-agent settings. It uses a centralized value function (critic) that can access global information during training, while each agent's policy (actor) uses only local observations during execution.

### Key Components

The MAPPO implementation includes:

1. **R_MAPPO Trainer**: Handles policy updates using PPO's clipped objective
2. **Centralized Critic**: Estimates the state value using global information
3. **Decentralized Actors**: Generate actions based on local observations
4. **Value Normalization**: Stabilizes training by normalizing value targets

```mermaid
graph TD
    subgraph "R_MAPPO Implementation"
        RMAPPO["R_MAPPO Class"] --> PolicyUpdate["ppo_update()"]
        RMAPPO --> ValueLoss["cal_value_loss()"]
        RMAPPO --> Train["train()"]
        
        PolicyUpdate --> AdvantageNorm["Normalize Advantages"]
        PolicyUpdate --> ClipObj["Importance Weight Clipping"]
        PolicyUpdate --> PolicyGrad["Policy Gradient Update"]
        
        ValueLoss --> ClipValue["Value Clipping"]
        ValueLoss --> NormValue["Value Normalization"]
        ValueLoss --> LossFunction["MSE/Huber Loss"]
        
        Train --> RecurrentGen["Recurrent Generator"]
        Train --> FeedForwardGen["Feed Forward Generator"]
        Train --> UpdateLoop["PPO Epoch Loop"]
    end
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:8-233]()

### Value Normalization

Value normalization is a crucial component used to stabilize training in MAPPO. It tracks running statistics of the value targets to normalize them before computing losses.

```mermaid
graph LR
    subgraph "ValueNorm Component"
        ValueNorm["ValueNorm Class"] --> UpdateStats["update()"]
        ValueNorm --> NormalizeValues["normalize()"]
        ValueNorm --> DenormalizeValues["denormalize()"]
        
        UpdateStats --> RunningMean["Running Mean"]
        UpdateStats --> RunningVar["Running Variance"]
        
        NormalizeValues --> StdNorm["Standardization"]
        DenormalizeValues --> InvStdNorm["Inverse Standardization"]
    end
```

Sources: [onpolicy/utils/valuenorm.py:8-79]()

### Training Process

The training process in MAPPO follows these steps:

1. Collect experiences using rollouts
2. Compute advantages and normalize them
3. Update policy networks using PPO's clipped objective
4. Update value networks to minimize value loss

```mermaid
flowchart TD
    Start["Start Training"] --> CollectExp["Collect Experiences"]
    CollectExp --> CompAdv["Compute Advantages"]
    CompAdv --> NormAdv["Normalize Advantages"]
    NormAdv --> GenMiniBatch["Generate Mini-batches"]
    
    subgraph "PPO Epoch Loop"
        GenMiniBatch --> UpdatePolicy["Update Policy Networks"]
        UpdatePolicy --> UpdateValue["Update Value Networks"]
        UpdateValue --> NextBatch["Next Mini-batch"]
        NextBatch --> |"Until all batches processed"| UpdatePolicy
    end
    
    NextBatch --> |"Complete epoch"| NextEpoch["Next PPO Epoch"]
    NextEpoch --> |"Until all epochs complete"| GenMiniBatch
    NextEpoch --> |"Training complete"| End["End Training"]
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:171-224]()

## PPO Implementation Details

The Proximal Policy Optimization (PPO) algorithm is implemented with the following key features:

| Feature | Description | Default Setting |
|---------|-------------|----------------|
| Clipped Objective | Prevents large policy updates | clip_param (default: 0.2) |
| Value Function Clipping | Clips value prediction changes | Same as policy clipping |
| Advantage Normalization | Normalizes advantages for stable training | Enabled |
| Mini-batch Updates | Multiple updates per batch of data | ppo_epoch, num_mini_batch |
| Entropy Bonus | Encourages exploration | entropy_coef |
| Value Loss | MSE or Huber loss for value function | value_loss_coef, huber_delta |
| Gradient Clipping | Prevents large gradient updates | max_grad_norm |

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:20-50](), [onpolicy/algorithms/r_mappo/r_mappo.py:91-169]()

### Example MAPPO Update (Pseudo-code)

```
1. Collect trajectories using current policy
2. Compute advantages and returns
3. For each PPO epoch:
   a. Sample mini-batches from collected data
   b. Compute policy ratio: r(θ) = π_θ(a|s) / π_θold(a|s)
   c. Compute clipped objective: min(r(θ) * A, clip(r(θ), 1-ε, 1+ε) * A)
   d. Compute value loss: MSE or Huber loss between value predictions and returns
   e. Update actor and critic networks
```

Sources: [onpolicy/algorithms/r_mappo/r_mappo.py:91-169]()

## Other Algorithms

### MAT (Multi-Agent Transformer)

MAT leverages transformer architectures for multi-agent reinforcement learning. It maintains similar training objectives to MAPPO but replaces the recurrent neural networks with transformer-based architectures to better capture agent interactions.

```mermaid
graph TD
    subgraph "MAT Implementation"
        MATTrainer["MATTrainer Class"] --> PolicyUpdate["ppo_update()"]
        MATTrainer --> ValueLoss["cal_value_loss()"]
        MATTrainer --> Train["train()"]
        
        PolicyUpdate --> TransformerNetwork["Transformer Network"]
        PolicyUpdate --> PPOObjective["PPO Objective"]
        
        TransformerNetwork --> Attention["Self-Attention"]
        TransformerNetwork --> ActorHead["Actor Head"]
        TransformerNetwork --> CriticHead["Critic Head"]
        
        Train --> FFGenerator["Feed Forward Generator"]
        Train --> UpdateLoop["PPO Epoch Loop"]
    end
```

Sources: [onpolicy/algorithms/mat/mat_trainer.py:9-211]()

### HAPPO and HATRPO

HAPPO (Heterogeneous-Agent PPO) and HATRPO (Heterogeneous-Agent Trust Region Policy Optimization) extend MAPPO and TRPO respectively to handle heterogeneous agent teams. They use separate policy networks for different agent types and apply trust region constraints to ensure stable policy updates.

Key differences from MAPPO:
- Uses separated runners instead of shared runners
- Applies separate learning rates and update steps for different agent types
- Incorporates trust region constraints for stable learning

## Configuration and Selection

Algorithm selection is handled through command-line arguments and configuration files. The main parameters include:

```mermaid
graph TD
    Config["config.py"] --> AlgoSelect["--algorithm_name"]
    Config --> PolicyShare["--share_policy"]
    Config --> RecurrentOpt["--use_recurrent_policy"]
    Config --> CentralV["--use_centralized_V"]
    
    AlgoSelect --> RMAPPO["rmappo: Recurrent MAPPO"]
    AlgoSelect --> MAPPO["mappo: Non-recurrent MAPPO"]
    AlgoSelect --> IPPO["ippo: Independent PPO"]
    AlgoSelect --> HAPPO["happo: Heterogeneous-Agent PPO"]
    AlgoSelect --> HATRPO["hatrpo: Heterogeneous-Agent TRPO"]
    AlgoSelect --> MAT["mat: Multi-Agent Transformer"]
    
    PolicyShare --> |"True"| SharedRunner["Shared Policy Runner"]
    PolicyShare --> |"False"| SepRunner["Separated Policy Runner"]
    
    RecurrentOpt --> |"True"| RNN["RNN-based Policy"]
    RecurrentOpt --> |"False"| FF["Feed-forward Policy"]
    
    CentralV --> |"True"| CentralCritic["Centralized Critic"]
    CentralV --> |"False"| DecentralCritic["Decentralized Critic (IPPO)"]
```

Sources: [README.md:23-38]()

## Practical Considerations

When using these algorithms, consider the following factors:

1. **Parameter Sharing**: By default, all agents share the same policy network to improve sample efficiency, but this can be disabled for heterogeneous agent teams.

2. **Recurrent vs. Feed-forward**: Recurrent policies (R_MAPPO) handle partial observability better but are more computationally expensive.

3. **Value Normalization**: Value normalization is crucial for stable training but adds some computational overhead.

4. **Hyperparameters**: Key hyperparameters include clip_param, ppo_epoch, num_mini_batch, and learning rates.

Sources: [README.md:9-11](), [onpolicy/algorithms/r_mappo/r_mappo.py:20-50]()

## Algorithm Selection Guide

| Algorithm | When to Use | Key Features |
|-----------|-------------|--------------|
| R_MAPPO | Partially observable environments | Recurrent policies, better handling of partial observability |
| MAPPO | Fully observable environments | Faster training, good for simpler tasks |
| IPPO | Independent learning | No centralized critic, fully decentralized |
| HAPPO/HATRPO | Heterogeneous agent teams | Separate policies for different agent types |
| MAT | Complex agent interactions | Transformer architecture for capturing agent relationships |

Sources: [README.md:13-20](), [README.md:23-38]()

---

