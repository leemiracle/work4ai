<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page Agent57 Meta-Controller · fetched 2026-12-07 -->

# Agent57 Meta-Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/agent57/run_atari.py](deep_rl_zoo/agent57/run_atari.py)

</details>



## Purpose and Scope

This document explains the **meta-controller** component of the Agent57 algorithm, which adaptively selects policies from a family of exploration strategies using an Upper Confidence Bound (UCB) bandit algorithm. The meta-controller enables Agent57 to automatically balance exploration and exploitation by choosing policies with different intrinsic reward scaling factors based on their measured performance.

For information about the overall Agent57 architecture, see [Agent57](#5.4). For details on the dual Q-network structure that the selected policy uses, see [Agent57 Dual Q-Networks](#5.4.2). For background on the intrinsic reward mechanisms, see [NGU Intrinsic Reward System](#5.3.1).

## Overview

The Agent57 meta-controller addresses a fundamental challenge in deep reinforcement learning: determining the optimal exploration-exploitation trade-off. Rather than using a fixed exploration strategy, Agent57 maintains a **family of policies** with different intrinsic reward scaling factors and uses a UCB-based bandit algorithm to select which policy to use at the start of each episode.

Key characteristics:
- **Policy Family**: `num_policies` distinct policies indexed by `j`, each with a unique intrinsic reward scaling factor `β_j`
- **Episode-Level Selection**: The meta-controller selects one policy at episode start and maintains it throughout the episode
- **UCB Selection**: Uses Upper Confidence Bound algorithm with sliding window statistics to balance exploration of underutilized policies and exploitation of high-performing policies
- **Adaptive Behavior**: Automatically adjusts policy selection based on measured extrinsic returns

**Sources**: [deep_rl_zoo/agent57/run_atari.py:78-82]()

## Meta-Controller Architecture

```mermaid
graph TB
    subgraph "Actor Process Episode Loop"
        EpisodeStart["Episode Start"]
        MetaController["Meta-Controller"]
        PolicySelect["Select Policy j<br/>using UCB + ε-greedy"]
        PolicySet["Set β_j for episode"]
        RunEpisode["Run Episode<br/>with selected policy"]
        EpisodeEnd["Episode End"]
        UpdateStats["Update Sliding Window<br/>with episode return"]
    end
    
    subgraph "Meta-Controller State"
        SlidingWindow["Sliding Window<br/>ucb_window_size returns<br/>per policy"]
        PolicyCounts["Visit Count n_j<br/>for each policy j"]
        TotalVisits["Total Visits N"]
    end
    
    subgraph "UCB Computation"
        MeanReturn["Mean Return μ_j"]
        Exploration["Exploration Bonus<br/>sqrt(log(N) / n_j)"]
        UCBScore["UCB Score:<br/>μ_j + β * sqrt(log(N) / n_j)"]
        EpsilonGreedy["ε-greedy Selection"]
    end
    
    EpisodeStart --> MetaController
    MetaController --> PolicySelect
    
    PolicySelect --> SlidingWindow
    PolicySelect --> PolicyCounts
    PolicySelect --> TotalVisits
    
    SlidingWindow --> MeanReturn
    PolicyCounts --> Exploration
    TotalVisits --> Exploration
    
    MeanReturn --> UCBScore
    Exploration --> UCBScore
    
    UCBScore --> EpsilonGreedy
    EpsilonGreedy --> PolicySet
    
    PolicySet --> RunEpisode
    RunEpisode --> EpisodeEnd
    EpisodeEnd --> UpdateStats
    
    UpdateStats --> SlidingWindow
    UpdateStats --> PolicyCounts
    UpdateStats --> TotalVisits
```

**Sources**: [deep_rl_zoo/agent57/run_atari.py:78-82](), [deep_rl_zoo/agent57/run_atari.py:310-314]()

## UCB Algorithm for Policy Selection

The meta-controller uses the **Upper Confidence Bound (UCB)** algorithm to select policies. UCB is a classical bandit algorithm that balances exploitation (selecting policies with high observed returns) and exploration (trying underutilized policies).

### UCB Score Calculation

For each policy `j` in the family, the UCB score is computed as:

```
UCB_j = μ_j + ucb_beta * sqrt(log(N) / n_j)
```

Where:
- `μ_j`: Mean extrinsic return of policy `j` over the sliding window
- `N`: Total number of episodes across all policies
- `n_j`: Number of times policy `j` has been selected
- `ucb_beta`: Exploration constant (configurable hyperparameter)

### Policy Selection Process

```mermaid
graph TD
    Start["Episode Start"]
    
    EpsilonCheck{"Random() < ucb_epsilon?"}
    RandomPolicy["Select Random Policy<br/>(uniform distribution)"]
    
    ComputeUCB["Compute UCB Score<br/>for all policies"]
    SelectMax["Select Policy<br/>with Max UCB Score"]
    
    UpdateCount["Increment n_j"]
    UpdateTotal["Increment N"]
    
    UsePolicy["Use Policy j<br/>for entire episode"]
    
    Start --> EpsilonCheck
    
    EpsilonCheck -->|"Yes"| RandomPolicy
    EpsilonCheck -->|"No"| ComputeUCB
    
    ComputeUCB --> SelectMax
    
    RandomPolicy --> UpdateCount
    SelectMax --> UpdateCount
    
    UpdateCount --> UpdateTotal
    UpdateTotal --> UsePolicy
```

The selection process incorporates **ε-greedy exploration** on top of UCB:
- With probability `ucb_epsilon`, select a random policy uniformly
- With probability `1 - ucb_epsilon`, select the policy with the highest UCB score

This two-level exploration strategy (UCB + ε-greedy) provides robustness against suboptimal UCB parameter settings.

**Sources**: [deep_rl_zoo/agent57/run_atari.py:80-82]()

## Policy Family Structure

The meta-controller operates over a family of `num_policies` policies, each characterized by a unique intrinsic reward scaling factor `β_j`.

### Policy Family Configuration

| Configuration | Description | Typical Value |
|---------------|-------------|---------------|
| `num_policies` | Number of policies in the family | 32 |
| `policy_beta` | Base intrinsic reward scale | 0.3 |
| `β_j` | Intrinsic scale for policy `j` | Varies by policy index |

The intrinsic reward scaling factors are typically distributed to cover a range from highly exploratory (high `β`) to purely exploitative (low `β`). Each policy index `j` maps to a specific `β_j` value.

### Policy Index Usage

```mermaid
graph LR
    subgraph "Meta-Controller Output"
        PolicyIndex["Policy Index j<br/>(0 to num_policies-1)"]
    end
    
    subgraph "Actor Network Input"
        NetworkInput["Agent57NetworkInputs"]
        PolicyIndexField["policy_index field"]
    end
    
    subgraph "Q-Network Processing"
        PolicyEmbedding["Policy-specific<br/>LSTM weights"]
        ExtQValues["Extrinsic Q-values Q_ext(s,a,j)"]
        IntQValues["Intrinsic Q-values Q_int(s,a,j)"]
    end
    
    subgraph "Combined Q-Value"
        TransformedQ["Q(s,a,j) = h(Q_ext) + β_j * h(Q_int)"]
    end
    
    PolicyIndex --> NetworkInput
    NetworkInput --> PolicyIndexField
    PolicyIndexField --> PolicyEmbedding
    PolicyEmbedding --> ExtQValues
    PolicyEmbedding --> IntQValues
    ExtQValues --> TransformedQ
    IntQValues --> TransformedQ
```

The selected policy index `j` is passed to the neural network in the `Agent57NetworkInputs` structure, allowing the network to use policy-specific LSTM weights and compute separate Q-values for each policy.

**Sources**: [deep_rl_zoo/agent57/run_atari.py:78-79](), [deep_rl_zoo/agent57/run_atari.py:200-208]()

## Sliding Window Statistics

The meta-controller maintains a **sliding window** of recent episode returns for each policy to compute UCB scores. This windowed approach ensures the meta-controller adapts to non-stationary environments and changing policy performance.

### Sliding Window Structure

```mermaid
graph TB
    subgraph "Per-Policy Sliding Windows"
        Policy0["Policy 0 Window<br/>[R_0, R_1, ..., R_w-1]"]
        Policy1["Policy 1 Window<br/>[R_0, R_1, ..., R_w-1]"]
        PolicyN["Policy N-1 Window<br/>[R_0, R_1, ..., R_w-1]"]
    end
    
    subgraph "Window Operations"
        AddReturn["Add Episode Return"]
        RemoveOldest["Remove Oldest<br/>(if window full)"]
        ComputeMean["Compute Mean μ_j"]
    end
    
    subgraph "UCB Computation"
        Mean["Mean Return μ_j"]
        ExplorationBonus["Exploration Term"]
        UCB["UCB Score"]
    end
    
    Policy0 --> AddReturn
    Policy1 --> AddReturn
    PolicyN --> AddReturn
    
    AddReturn --> RemoveOldest
    RemoveOldest --> ComputeMean
    
    ComputeMean --> Mean
    Mean --> UCB
    ExplorationBonus --> UCB
```

### Window Configuration

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `ucb_window_size` | Maximum number of returns stored per policy | 90 |
| Window behavior | FIFO (First-In-First-Out) | When full, oldest return is discarded |
| Update timing | End of each episode | Return added to selected policy's window |

### Mean Return Calculation

For policy `j`, the mean return `μ_j` is computed as:

```
μ_j = sum(returns in window_j) / len(window_j)
```

If a policy has fewer than `ucb_window_size` episodes in its window (early in training), the mean is computed over all available returns. This provides an unbiased estimate even with limited data.

**Sources**: [deep_rl_zoo/agent57/run_atari.py:80]()

## Integration with Actor Class

The meta-controller is integrated into the `Actor` class and operates at episode boundaries. Each actor process maintains its own independent meta-controller state.

### Actor Initialization

The `Actor` class is initialized with meta-controller parameters:

```mermaid
graph TB
    subgraph "Actor Initialization Parameters"
        NumPolicies["num_policies:<br/>Size of policy family"]
        PolicyBeta["policy_beta:<br/>Base intrinsic scale"]
        UCBWindowSize["ucb_window_size:<br/>Sliding window size"]
        UCBBeta["ucb_beta:<br/>UCB exploration constant"]
        UCBEpsilon["ucb_epsilon:<br/>ε-greedy exploration rate"]
    end
    
    subgraph "Actor Internal State"
        PolicyWindows["Policy Return Windows<br/>(list of deques)"]
        VisitCounts["Visit Counts n_j<br/>(array of integers)"]
        TotalVisits["Total Visits N<br/>(integer)"]
        CurrentPolicy["Current Policy Index j<br/>(selected per episode)"]
    end
    
    NumPolicies --> PolicyWindows
    UCBWindowSize --> PolicyWindows
    PolicyBeta -.-> CurrentPolicy
    UCBBeta --> VisitCounts
    UCBEpsilon --> CurrentPolicy
    
    PolicyWindows -.-> CurrentPolicy
    VisitCounts -.-> CurrentPolicy
    TotalVisits -.-> CurrentPolicy
```

**Sources**: [deep_rl_zoo/agent57/run_atari.py:300-328]()

### Episode Flow with Meta-Controller

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Actor as Actor Process
    participant MC as Meta-Controller
    participant Network as Agent57 Network
    participant Queue as Data Queue
    
    Note over Actor: Episode Start
    
    Actor->>MC: Select policy for episode
    MC->>MC: Compute UCB scores
    MC->>MC: Apply ε-greedy selection
    MC-->>Actor: Return policy_index j
    
    Actor->>Actor: Reset LSTM hidden states
    Actor->>Actor: Set β_j for episode
    
    loop Each Step in Episode
        Actor->>Env: Observe state s_t
        Actor->>Network: Forward pass with policy_index j
        Network-->>Actor: Q-values for policy j
        Actor->>Actor: Select action via ε-greedy on Q
        Actor->>Env: Execute action a_t
        Env-->>Actor: Reward r_t, next state s_t+1
        Actor->>Actor: Store transition in unroll buffer
    end
    
    Note over Actor: Episode End
    
    Actor->>MC: Update window with episode return
    MC->>MC: Add return to policy j's window
    MC->>MC: Increment visit counts
    
    Actor->>Queue: Send unroll sequences to learner
```

The meta-controller operates at two key points in the episode lifecycle:
1. **Episode Start**: Selects which policy to use
2. **Episode End**: Updates sliding window statistics with observed return

**Sources**: [deep_rl_zoo/agent57/run_atari.py:300-330]()

## Configuration Parameters

The meta-controller behavior is controlled by five key hyperparameters specified in the command-line flags:

### Hyperparameter Reference

| Parameter | Flag | Type | Default | Description |
|-----------|------|------|---------|-------------|
| Policy Family Size | `--num_policies` | int | 32 | Number of policies in the family |
| Base Intrinsic Scale | `--policy_beta` | float | 0.3 | Base value for intrinsic reward scaling |
| Sliding Window Size | `--ucb_window_size` | int | 90 | Number of episodes to retain per policy |
| UCB Exploration Constant | `--ucb_beta` | float | 1.0 | Controls exploration bonus magnitude |
| ε-greedy Exploration | `--ucb_epsilon` | float | 0.5 | Probability of random policy selection |

### Parameter Tuning Guidelines

**`num_policies`**: 
- Larger values provide finer-grained exploration-exploitation spectrum
- Typical range: 16-64
- Trade-off: More policies require more episodes to learn effective UCB statistics

**`ucb_beta`**:
- Higher values increase exploration of underutilized policies
- Lower values favor exploitation of known good policies
- Typical range: 0.5-2.0

**`ucb_window_size`**:
- Larger windows provide more stable mean estimates but slower adaptation
- Smaller windows adapt faster to non-stationary environments
- Typical range: 50-100

**`ucb_epsilon`**:
- Provides insurance against suboptimal UCB parameter choices
- Higher values increase exploration but reduce UCB algorithm's influence
- Typical range: 0.1-0.5

**Sources**: [deep_rl_zoo/agent57/run_atari.py:78-82]()

## Actor Instantiation with Meta-Controller

The following code excerpt shows how actors are instantiated with meta-controller configuration:

```python
actors = [
    agent.Actor(
        rank=i,
        data_queue=data_queue,
        network=copy.deepcopy(network),
        rnd_target_network=copy.deepcopy(rnd_target_network),
        rnd_predictor_network=copy.deepcopy(rnd_predictor_network),
        embedding_network=copy.deepcopy(embedding_network),
        random_state=np.random.RandomState(FLAGS.seed + int(i)),
        ext_discount=FLAGS.ext_discount,
        int_discount=FLAGS.int_discount,
        num_policies=FLAGS.num_policies,           # Policy family size
        policy_beta=FLAGS.policy_beta,             # Base intrinsic scale
        ucb_window_size=FLAGS.ucb_window_size,     # Sliding window size
        ucb_beta=FLAGS.ucb_beta,                   # UCB exploration constant
        ucb_epsilon=FLAGS.ucb_epsilon,             # ε-greedy exploration rate
        # ... other parameters
    )
    for i in range(FLAGS.num_actors)
]
```

Each actor maintains an independent meta-controller, allowing parallel exploration of different policies across the actor pool. This distributed approach increases the diversity of collected experience and accelerates discovery of effective policies.

**Sources**: [deep_rl_zoo/agent57/run_atari.py:299-330]()

## Meta-Controller Data Flow

```mermaid
graph TB
    subgraph "Training Iteration Cycle"
        ActorPool["Actor Processes<br/>(parallel)"]
        Episodes["Multiple Episodes"]
        MetaControllers["Independent<br/>Meta-Controllers"]
    end
    
    subgraph "Per-Actor State"
        PolicySelection["Policy Selection<br/>at Episode Start"]
        EpisodeExecution["Episode Execution<br/>with selected policy j"]
        ReturnObservation["Observe Episode Return"]
        WindowUpdate["Update Sliding Window"]
    end
    
    subgraph "Collected Data Impact"
        TransitionData["Transition Data<br/>includes policy_index j"]
        DataQueue["Data Queue to Learner"]
        ReplayBuffer["Prioritized Replay"]
        BatchSampling["Batch Sampling<br/>(mixed policies)"]
    end
    
    subgraph "Learning Impact"
        NetworkUpdate["Network Update<br/>(all policies jointly)"]
        SharedParams["Shared Parameters"]
        ActorSync["Actor Sync<br/>(periodic)"]
    end
    
    ActorPool --> Episodes
    Episodes --> MetaControllers
    
    MetaControllers --> PolicySelection
    PolicySelection --> EpisodeExecution
    EpisodeExecution --> ReturnObservation
    ReturnObservation --> WindowUpdate
    WindowUpdate -.-> MetaControllers
    
    EpisodeExecution --> TransitionData
    TransitionData --> DataQueue
    DataQueue --> ReplayBuffer
    ReplayBuffer --> BatchSampling
    
    BatchSampling --> NetworkUpdate
    NetworkUpdate --> SharedParams
    SharedParams --> ActorSync
    ActorSync --> ActorPool
```

The meta-controller influences the training pipeline in several ways:

1. **Data Collection Diversity**: Each actor's meta-controller independently selects policies, resulting in diverse exploration strategies across the actor pool
2. **Policy-Conditioned Transitions**: All stored transitions include the `policy_index` field, enabling the network to learn policy-specific Q-functions
3. **Joint Learning**: The learner updates all policies simultaneously using batches that mix transitions from different policies
4. **Feedback Loop**: As policies improve, their sliding window returns change, influencing future policy selections

**Sources**: [deep_rl_zoo/agent57/run_atari.py:250-373]()

---

