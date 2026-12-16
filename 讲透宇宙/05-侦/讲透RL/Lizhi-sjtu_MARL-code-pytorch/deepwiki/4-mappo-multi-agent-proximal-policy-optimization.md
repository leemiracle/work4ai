<!-- source: DeepWiki mcp.deepwiki.com · repo Lizhi-sjtu/MARL-code-pytorch · page 4 MAPPO: Multi-Agent Proximal Policy Optimization · fetched 2026-12-07 -->

# MAPPO: Multi-Agent Proximal Policy Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1.MAPPO_MPE/README.md](1.MAPPO_MPE/README.md)
- [2.MAPPO_SMAC/README.md](2.MAPPO_SMAC/README.md)

</details>



## Purpose and Scope

This page provides an overview of the Multi-Agent Proximal Policy Optimization (MAPPO) algorithm as implemented in this repository. MAPPO is an on-policy, policy gradient method that extends the single-agent Proximal Policy Optimization (PPO) algorithm to multi-agent settings using a Centralized Training with Decentralized Execution (CTDE) paradigm.

This document covers the theoretical foundations, architectural design, and key characteristics of MAPPO. For detailed implementation information, see:
- **MAPPO-MPE Implementation**: [4.1](#4.1) - Implementation details for the Multi-Agent Particle Environment
- **MAPPO-SMAC Implementation**: [4.2](#4.2) - Implementation details for StarCraft Multi-Agent Challenge

For information about the environments used, see [MPE](#3.1) and [SMAC](#3.2). For comparisons with other algorithms, see [MADDPG/MATD3](#5) and [QMIX/VDN](#6).

**Sources:** cluster-README.md, cluster-1.MAPPO_MPE/README.md, cluster-2.MAPPO_SMAC/README.md

## Algorithm Overview

MAPPO (Multi-Agent Proximal Policy Optimization) is a cooperative multi-agent reinforcement learning algorithm that adapts the highly successful single-agent PPO algorithm to multi-agent scenarios. The algorithm maintains the stability and sample efficiency of PPO while addressing the challenges of coordinated multi-agent learning.

### Key Characteristics

| Characteristic | Description |
|---------------|-------------|
| **Learning Paradigm** | On-policy learning with episode-based training |
| **Action Space** | Discrete actions only |
| **Training Approach** | Centralized Training, Decentralized Execution (CTDE) |
| **Policy Type** | Stochastic policies with categorical distributions |
| **Update Method** | Clipped surrogate objective with multiple epochs |
| **Value Estimation** | Generalized Advantage Estimation (GAE) |
| **Network Architecture** | Individual actors per agent, centralized critic |

### Theoretical Foundation

MAPPO extends PPO's clipped surrogate objective to multi-agent settings. The algorithm uses a centralized value function during training that can access global state information, while maintaining decentralized actor networks that only use local observations during execution. This design enables:

1. **Stable Learning**: PPO's clipped objective prevents destructively large policy updates
2. **Coordination**: Centralized critic learns the value of joint actions
3. **Scalability**: Decentralized execution allows deployment without communication overhead
4. **Sample Efficiency**: On-policy learning with GAE for variance reduction

**Sources:** cluster-README.md, cluster-1.MAPPO_MPE/README.md, cluster-2.MAPPO_SMAC/README.md

## Repository Structure

MAPPO is implemented in two separate directories within the repository, each targeting a different environment with specific adaptations.

```mermaid
graph TB
    subgraph "MARL-code-pytorch Repository"
        Root["Repository Root"]
        
        subgraph "1.MAPPO_MPE"
            MPE_README["README.md"]
            MPE_Main["MAPPO_MPE_main.py"]
            MPE_Runner["runner_mappo_mpe.py"]
            MPE_Agent["mappo_agent_mpe.py"]
            MPE_Network["network.py"]
            MPE_Buffer["replay_buffer.py"]
            MPE_Norm["normalization.py"]
        end
        
        subgraph "2.MAPPO_SMAC"
            SMAC_README["README.md"]
            SMAC_Main["MAPPO_SMAC_main.py"]
            SMAC_Runner["runner_mappo_smac.py"]
            SMAC_Agent["mappo_agent_smac.py"]
            SMAC_Network["network.py"]
            SMAC_Buffer["replay_buffer.py"]
            SMAC_Norm["normalization.py"]
        end
        
        Root --> MPE_README
        Root --> SMAC_README
        
        MPE_Main --> MPE_Runner
        MPE_Runner --> MPE_Agent
        MPE_Agent --> MPE_Network
        MPE_Runner --> MPE_Buffer
        MPE_Agent --> MPE_Norm
        
        SMAC_Main --> SMAC_Runner
        SMAC_Runner --> SMAC_Agent
        SMAC_Agent --> SMAC_Network
        SMAC_Runner --> SMAC_Buffer
        SMAC_Agent --> SMAC_Norm
    end
    
    subgraph "Environments"
        MPE_Env["MPE Environment<br/>discrete=True<br/>simple_spread"]
        SMAC_Env["SMAC Environment<br/>3m, 8m, 2s_3z"]
    end
    
    MPE_Runner --> MPE_Env
    SMAC_Runner --> SMAC_Env
```

**Diagram 1: MAPPO Implementation Structure**

Both implementations share a common architectural pattern with environment-specific adaptations:
- **Main script**: Entry point for training execution
- **Runner**: Orchestrates episode collection and training loops
- **Agent**: Implements MAPPO algorithm logic and network updates
- **Network**: Defines actor and critic neural network architectures
- **Buffer**: Stores episode data for on-policy training
- **Normalization**: Provides observation and value normalization utilities

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Centralized Training, Decentralized Execution Architecture

MAPPO implements the CTDE paradigm through a specific actor-critic architecture where training leverages global information while execution remains decentralized.

```mermaid
graph TB
    subgraph "Training Phase - Centralized"
        GlobalState["Global State<br/>(all observations)"]
        
        subgraph "Individual Actors"
            Actor1["Actor 1<br/>Local Obs → Action"]
            Actor2["Actor 2<br/>Local Obs → Action"]
            ActorN["Actor N<br/>Local Obs → Action"]
        end
        
        CentralizedCritic["Centralized Critic<br/>Global State → Value"]
        
        GlobalState --> CentralizedCritic
        Actor1 -.->|action_log_probs| CentralizedCritic
        Actor2 -.->|action_log_probs| CentralizedCritic
        ActorN -.->|action_log_probs| CentralizedCritic
    end
    
    subgraph "Execution Phase - Decentralized"
        subgraph "Deployed Actors"
            ExecActor1["Actor 1<br/>Local Obs Only"]
            ExecActor2["Actor 2<br/>Local Obs Only"]
            ExecActorN["Actor N<br/>Local Obs Only"]
        end
        
        Env["Environment"]
        
        Env -->|local_obs_1| ExecActor1
        Env -->|local_obs_2| ExecActor2
        Env -->|local_obs_n| ExecActorN
        
        ExecActor1 -->|action_1| Env
        ExecActor2 -->|action_2| Env
        ExecActorN -->|action_n| Env
    end
    
    CentralizedCritic -.->|trains| Actor1
    CentralizedCritic -.->|trains| Actor2
    CentralizedCritic -.->|trains| ActorN
    
    Actor1 -.->|deployed as| ExecActor1
    Actor2 -.->|deployed as| ExecActor2
    ActorN -.->|deployed as| ExecActorN
```

**Diagram 2: CTDE Architecture in MAPPO**

### Centralized Critic

The centralized critic receives the **global state** (concatenation of all agent observations) and produces a single value estimate. This allows the critic to:
- Evaluate the quality of joint actions
- Learn coordinated behavior patterns
- Provide richer training signals to individual actors

### Decentralized Actors

Each agent maintains its own actor network that:
- Takes only **local observations** as input
- Outputs action probabilities (categorical distribution for discrete actions)
- Operates independently during execution without requiring communication

This separation ensures that policies can be deployed in scenarios where agents cannot share observations in real-time.

**Sources:** cluster-README.md, [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Training Process

MAPPO follows an on-policy training procedure that collects complete episodes before performing policy updates. The training process differs from off-policy methods in its batch-based learning approach.

```mermaid
graph TB
    Init["Initialize<br/>- Seed random generators<br/>- Create environment<br/>- Initialize agent networks<br/>- Setup normalization"]
    
    CollectEpisodes["Collect Episodes<br/>- Run agents in environment<br/>- Store transitions in buffer<br/>- Complete full episodes"]
    
    CheckBatch{"Collected<br/>batch_size<br/>episodes?"}
    
    ComputeAdvantages["Compute Advantages<br/>- Calculate returns<br/>- Apply GAE<br/>- Normalize advantages"]
    
    UpdateNetworks["Update Networks<br/>- Multiple training epochs<br/>- Mini-batch sampling<br/>- PPO clipped objective<br/>- Value function loss"]
    
    ClearBuffer["Clear Buffer<br/>(on-policy requirement)"]
    
    Evaluate{"Time to<br/>evaluate?"}
    
    EvalPhase["Evaluation<br/>- Run without exploration<br/>- Calculate win rate/rewards<br/>- Save models"]
    
    CheckDone{"Training<br/>complete?"}
    
    End["Save final model<br/>Close environment"]
    
    Init --> CollectEpisodes
    CollectEpisodes --> CheckBatch
    CheckBatch -->|No| CollectEpisodes
    CheckBatch -->|Yes| ComputeAdvantages
    ComputeAdvantages --> UpdateNetworks
    UpdateNetworks --> ClearBuffer
    ClearBuffer --> Evaluate
    Evaluate -->|Yes| EvalPhase
    Evaluate -->|No| CheckDone
    EvalPhase --> CheckDone
    CheckDone -->|No| CollectEpisodes
    CheckDone -->|Yes| End
```

**Diagram 3: MAPPO Training Loop**

### Key Training Features

**Episode-Based Collection**: Unlike off-policy methods that use replay buffers with random sampling, MAPPO collects `batch_size` complete episodes before each training phase. This ensures that all data used for updates comes from the current policy, satisfying the on-policy requirement.

**Generalized Advantage Estimation (GAE)**: MAPPO computes advantages using GAE, which provides a bias-variance tradeoff controlled by the λ parameter. This improves training stability and sample efficiency.

**Multiple Epochs**: After collecting a batch of episodes, MAPPO performs multiple passes (epochs) over the data, updating the policy and value function with mini-batches. The clipped surrogate objective prevents destructively large updates.

**On-Policy Constraint**: After training on a batch of episodes, the buffer is cleared since the data is no longer valid for the updated policy. This is a fundamental difference from off-policy algorithms like QMIX, VDN, MADDPG, and MATD3.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Implementation Variants

MAPPO is implemented twice in the repository to handle different environment characteristics and requirements.

### MAPPO-MPE Implementation

| Aspect | Details |
|--------|---------|
| **Directory** | `1.MAPPO_MPE/` |
| **Entry Point** | `MAPPO_MPE_main.py` |
| **Environment** | MPE with `discrete=True` parameter |
| **Scenarios** | `simple_spread` (homogeneous agents) |
| **Network Type** | Feed-forward by default, optional RNN support |
| **Agent Homogeneity** | All agents identical (same obs/action dimensions) |

The MPE implementation focuses on simplicity and clarity. Because MPE environments are relatively straightforward, the default configuration uses feed-forward networks without recurrence. However, RNN support is available through the `use_rnn` hyperparameter for users who want to experiment with memory-based policies.

**Key Feature**: The implementation only works with **homogeneous agent settings** where all agents share the same observation and action space dimensions. This simplifies the network architecture and training process.

**Sources:** [1.MAPPO_MPE/README.md]()

### MAPPO-SMAC Implementation

| Aspect | Details |
|--------|---------|
| **Directory** | `2.MAPPO_SMAC/` |
| **Entry Point** | `MAPPO_SMAC_main.py` |
| **Environment** | SMAC (StarCraft II) |
| **Maps** | `3m`, `8m`, `2s_3z` (controlled by `env_index`) |
| **Network Type** | Adapted for SMAC observation structure |
| **Complexity** | Handles partial observability and unit types |

The SMAC implementation handles more complex scenarios including:
- Partially observable environments (fog of war)
- Different unit types with varying capabilities
- Win/loss conditions beyond simple reward accumulation
- More sophisticated state representations

**Environment Selection**: Users can switch between SMAC maps by setting the `env_index` parameter:
- `env_index=0` → `3m` (3 Marines)
- `env_index=1` → `8m` (8 Marines)
- `env_index=2` → `2s_3z` (2 Stalkers + 3 Zealots)

**Sources:** [2.MAPPO_SMAC/README.md]()

## Algorithm Comparison Within Repository

MAPPO's position within the repository's algorithm portfolio highlights its unique characteristics.

```mermaid
graph LR
    subgraph "MAPPO"
        MAPPO_Type["On-Policy<br/>Policy Gradient"]
        MAPPO_Action["Discrete Actions"]
        MAPPO_Env["MPE + SMAC"]
        MAPPO_Arch["Centralized Critic<br/>Individual Actors"]
    end
    
    subgraph "MADDPG/MATD3"
        MADDPG_Type["Off-Policy<br/>Deterministic PG"]
        MADDPG_Action["Continuous Actions"]
        MADDPG_Env["MPE Only"]
        MADDPG_Arch["Centralized Critic<br/>Individual Actors"]
    end
    
    subgraph "QMIX/VDN"
        QMIX_Type["Off-Policy<br/>Value Decomposition"]
        QMIX_Action["Discrete Actions"]
        QMIX_Env["SMAC Only"]
        QMIX_Arch["Q-Value Mixing<br/>or Summation"]
    end
```

**Diagram 4: Algorithm Characteristics Comparison**

### Distinguishing Features

**Versatility**: MAPPO is the **only algorithm in the repository tested on both MPE and SMAC environments**, demonstrating its applicability across different problem domains. This is possible because both implementations use discrete action spaces, which MAPPO naturally supports through categorical distributions.

**Learning Paradigm**: As an on-policy method, MAPPO provides:
- **Advantages**: More stable learning, better final performance in cooperative tasks
- **Trade-offs**: Lower sample efficiency compared to off-policy methods (QMIX, VDN, MADDPG, MATD3)

**Action Space**: MAPPO handles discrete actions, positioning it between:
- **Continuous control methods** (MADDPG, MATD3) - Different action representation
- **Value-based methods** (QMIX, VDN) - Different learning approach but same action space

**Sources:** cluster-README.md, [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Dependencies and Requirements

Both MAPPO implementations share common dependencies reflecting the repository's unified technology stack.

### Core Dependencies

```
python==3.7.9
numpy==1.19.4
pytorch==1.12.0
tensorboard==0.6.0
```

### Environment-Specific Dependencies

**MAPPO-MPE**:
- `gym==0.10.5`
- Modified MPE (Multi-Agent Particle Environment) with `discrete` parameter support

**MAPPO-SMAC**:
- SMAC (StarCraft Multi-Agent Challenge) environment with StarCraft II backend

The PyTorch version (1.12.0) is more recent than some other implementations in the repository, suggesting these are among the more updated implementations. The older Gym version (0.10.5) is required for compatibility with the modified MPE environment.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Key Implementation Features

### Homogeneous Agent Assumption

The MAPPO-MPE implementation explicitly states it **only works in environments where all agents are homogeneous**. This means:
- All agents have identical observation space dimensions
- All agents have identical action space dimensions
- A single actor network architecture can be shared or replicated across agents
- A single critic network can process the global state uniformly

This assumption simplifies implementation but limits applicability to symmetric multi-agent problems like `simple_spread` in MPE.

### Optional RNN Support

Both implementations provide optional Recurrent Neural Network (RNN) support through the `use_rnn` hyperparameter. This feature allows agents to maintain memory of past observations, which can be beneficial for:
- Partially observable environments (like SMAC with fog of war)
- Environments requiring temporal reasoning
- Coordinated behaviors that depend on action history

However, the MPE implementation notes that **RNN usage does not improve performance** in the simpler MPE environment, and feed-forward networks achieve better results. This highlights the importance of matching network architecture to environment complexity.

### Training Stability Features

MAPPO incorporates several mechanisms to ensure stable training:
- **Observation normalization**: Standardizes input ranges
- **Value normalization**: Stabilizes critic training
- **Advantage normalization**: Reduces variance in policy gradients
- **PPO clipping**: Prevents destructively large policy updates

These features are implemented in dedicated normalization utilities referenced in both implementations.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## References and Related Work

The MAPPO implementations are based on the following research and codebases:

1. **Original Paper**: Yu C, Velu A, Vinitsky E, et al. "The Surprising Effectiveness of PPO in Cooperative, Multi-Agent Games." arXiv preprint arXiv:2103.01955, 2021.

2. **Official Implementation**: [marlbenchmark/on-policy](https://github.com/marlbenchmark/on-policy)

3. **Reference Implementation**: [EPyMARL](https://github.com/uoe-agents/epymarl)

The implementations in this repository provide simplified, educational versions of MAPPO that maintain the core algorithm while being more accessible for learning and experimentation.

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

## Usage

To train MAPPO, run the respective main script directly:

**For MPE Environment**:
```bash
python 1.MAPPO_MPE/MAPPO_MPE_main.py
```

**For SMAC Environment**:
```bash
python 2.MAPPO_SMAC/MAPPO_SMAC_main.py
```

Both scripts can be executed directly in an IDE or from the command line. Hyperparameters can be modified within the main script files. Training progress is logged to TensorBoard for visualization.

For detailed information about the training loops, agent implementations, and network architectures, refer to the environment-specific implementation pages: [MAPPO-MPE Implementation](#4.1) and [MAPPO-SMAC Implementation](#4.2).

**Sources:** [1.MAPPO_MPE/README.md](), [2.MAPPO_SMAC/README.md]()

---

