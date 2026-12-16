<!-- source: DeepWiki mcp.deepwiki.com · repo michaelnny/deep_rl_zoo · extra page NGU Multi-Policy Architecture · fetched 2026-12-07 -->

# NGU Multi-Policy Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_rl_zoo/ngu/run_atari.py](deep_rl_zoo/ngu/run_atari.py)

</details>



## Purpose and Scope

This page documents NGU's multi-policy learning system, which maintains a family of policies with different intrinsic reward scaling factors to balance exploration and exploitation. Each policy emphasizes intrinsic rewards to a different degree, creating a spectrum from purely exploratory to primarily exploitative behavior.

For information about NGU's intrinsic reward computation mechanisms (episodic novelty and lifelong novelty), see [NGU Intrinsic Reward System](#5.3.1). For the overall NGU algorithm and distributed training setup, see [NGU (Never Give Up)](#5.3).

---

## Multi-Policy Learning Concept

NGU addresses the exploration-exploitation dilemma by training multiple policies simultaneously, each with a different intrinsic reward scaling factor β (beta). Rather than tuning a single β value, NGU learns a family of policies ranging from highly exploratory (large β) to primarily exploitative (small β). This approach allows the agent to adaptively balance exploration and exploitation during training.

### Policy Family Structure

The policy family consists of `num_policies` distinct policies, indexed from 0 to `num_policies - 1`. Each policy receives a different weighted combination of extrinsic and intrinsic rewards:

```
r_total(i) = r_ext + β(i) × r_int
```

where:
- `r_ext` is the extrinsic reward from the environment
- `r_int` is the combined intrinsic reward (episodic + lifelong novelty)
- `β(i)` is the intrinsic reward scaling factor for policy `i`

**Sources:** [deep_rl_zoo/ngu/run_atari.py:78-79]()

---

## Beta Scaling Distribution

The `policy_beta` parameter defines the maximum scaling factor β_max. Individual policies receive exponentially distributed beta values based on their index:

```mermaid
graph TB
    subgraph "Policy Index to Beta Mapping"
        P0["Policy 0<br/>(Most Exploitative)"] --> B0["β(0) = 0"]
        P1["Policy 1"] --> B1["β(1) = β_max × (i/N)^2"]
        P2["Policy 2"] --> B2["β(2) = β_max × (i/N)^2"]
        Pdot["..."] --> Bdot["..."]
        PN["Policy N-1<br/>(Most Exploratory)"] --> BN["β(N-1) = β_max"]
    end
    
    subgraph "Typical Configuration"
        Config["num_policies = 32<br/>policy_beta = 0.3"]
        Config --> Spectrum["β values: [0.0, 0.0003, 0.0012, ..., 0.3]"]
    end
    
    B0 --> Behavior0["Pure extrinsic reward<br/>r_total = r_ext"]
    BN --> BehaviorN["High exploration<br/>r_total = r_ext + 0.3 × r_int"]
    
    style P0 fill:#fff
    style PN fill:#fff
    style Config fill:#fff
```

**Diagram: Beta Scaling Distribution Across Policy Family**

The exponential distribution ensures most policies have relatively low β values (focusing on exploitation), with a smaller number of highly exploratory policies. Policy 0 always has β = 0, making it purely exploitative and serving as a baseline.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:78-79]()

---

## Network Architecture with Policy Conditioning

The `NguDqnConvNet` network is conditioned on the policy index, allowing it to learn separate Q-value estimates for each policy. This conditioning enables the network to specialize different policies for different exploration-exploitation trade-offs.

### Network Input Structure

```mermaid
graph LR
    subgraph "NguNetworkInputs"
        ST["s_t<br/>(State)"]
        ATM1["a_tm1<br/>(Previous Action)"]
        ERNT["ext_r_t<br/>(Extrinsic Reward)"]
        IRNT["int_r_t<br/>(Intrinsic Reward)"]
        PI["policy_index<br/>(Policy ID)"]
        HS["hidden_s<br/>(LSTM Hidden State)"]
    end
    
    subgraph "NguDqnConvNet"
        ConvLayers["Convolutional<br/>Feature Extraction"]
        LSTM["LSTM Recurrent Layer<br/>(policy-conditioned)"]
        QHeads["Q-Value Heads<br/>(per policy)"]
    end
    
    ST --> ConvLayers
    ATM1 --> LSTM
    ERNT --> LSTM
    IRNT --> LSTM
    PI --> LSTM
    HS --> LSTM
    ConvLayers --> LSTM
    LSTM --> QHeads
    
    QHeads --> Output["q_values: [batch, time, actions]<br/>hidden_s: LSTM state"]
    
    style PI fill:#fff
```

**Diagram: Network Architecture with Policy Index Input**

The `policy_index` input conditions the LSTM layer and Q-value computation, allowing the network to maintain separate value estimates for each policy. This is implemented through embedding or one-hot encoding of the policy index.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:194-203](), [deep_rl_zoo/networks/value.py]()

---

## Actor-Policy Assignment

In the distributed training setup, each actor process is assigned to explore using the full range of policies, but the specific policy selection strategy varies:

### Actor Policy Selection

```mermaid
graph TB
    subgraph "Actor Pool"
        A0["Actor 0<br/>Rank 0"]
        A1["Actor 1<br/>Rank 1"]
        A2["Actor 2<br/>Rank 2"]
        AN["Actor N-1<br/>Rank N-1"]
    end
    
    subgraph "Policy Selection Strategy"
        Random["Random Policy Selection<br/>per Episode"]
        Cycle["Cyclic Policy Assignment"]
        Fixed["Fixed Policy per Actor"]
    end
    
    subgraph "Policy Family"
        P0["Policy 0<br/>β=0.0"]
        P1["Policy 1<br/>β=0.0003"]
        Pm["Policy M<br/>β=0.15"]
        PN["Policy N-1<br/>β=0.3"]
    end
    
    A0 --> Random
    A1 --> Random
    A2 --> Random
    AN --> Random
    
    Random --> P0
    Random --> P1
    Random --> Pm
    Random --> PN
    
    style Random fill:#fff
```

**Diagram: Actor to Policy Assignment Mechanism**

Each actor samples a policy index at the start of each episode. This ensures all policies receive training data throughout the learning process, with the distribution of experiences weighted by how actors sample policies.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:289-317]()

---

## Data Collection and Shared Replay

All actors, regardless of their current policy, contribute transitions to a single shared prioritized replay buffer. Each transition is tagged with its `policy_index`, enabling policy-specific learning.

### Multi-Policy Data Flow

```mermaid
graph TB
    subgraph "Distributed Actors"
        Act0["Actor 0<br/>Episode 1: Policy 5<br/>Episode 2: Policy 12"]
        Act1["Actor 1<br/>Episode 1: Policy 0<br/>Episode 2: Policy 28"]
        Act2["Actor 2<br/>Episode 1: Policy 17<br/>Episode 2: Policy 3"]
        ActN["Actor N-1<br/>Sampling from all policies"]
    end
    
    subgraph "Transition Structure"
        Trans["TransitionStructure<br/>s_t, a_t, r_ext, r_int,<br/>policy_index, done, ..."]
    end
    
    subgraph "Shared Experience Replay"
        Queue["multiprocessing.Queue<br/>data_queue"]
        Replay["PrioritizedReplay<br/>capacity=20000 unrolls"]
    end
    
    subgraph "Learner"
        Sample["Sample Batch<br/>(mixed policies)"]
        Learn["Compute Q-loss<br/>per policy_index"]
        Update["Update All Policies<br/>in NguDqnConvNet"]
    end
    
    Act0 --> Trans
    Act1 --> Trans
    Act2 --> Trans
    ActN --> Trans
    
    Trans --> Queue
    Queue --> Replay
    Replay --> Sample
    Sample --> Learn
    Learn --> Update
    
    Update -.Sync Parameters.-> Act0
    Update -.Sync Parameters.-> Act1
    Update -.Sync Parameters.-> Act2
    Update -.Sync Parameters.-> ActN
    
    style Trans fill:#fff
    style Queue fill:#fff
```

**Diagram: Multi-Policy Data Collection and Training Pipeline**

The learner samples batches containing transitions from multiple policies, computes policy-specific Q-learning targets based on each transition's `policy_index`, and updates the shared network to improve all policies simultaneously.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:240-242](), [deep_rl_zoo/ngu/run_atari.py:256-276]()

---

## Implementation Details

### Configuration Parameters

The multi-policy system is configured through two primary flags:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `num_policies` | 32 | Number of distinct policies in the family |
| `policy_beta` | 0.3 | Maximum intrinsic reward scaling factor (β_max) |

**Sources:** [deep_rl_zoo/ngu/run_atari.py:78-79]()

### Network Initialization

The main Q-network is initialized with `num_policies` parameter to allocate capacity for all policies:

```python
network = NguDqnConvNet(
    state_dim=state_dim, 
    action_dim=action_dim, 
    num_policies=FLAGS.num_policies
)
```

**Sources:** [deep_rl_zoo/ngu/run_atari.py:177]()

### Actor Initialization

Each actor is configured with the policy family parameters:

```python
agent.Actor(
    rank=i,
    num_policies=FLAGS.num_policies,
    policy_beta=FLAGS.policy_beta,
    # ... other parameters
)
```

The actor internally implements policy selection logic, typically sampling a policy index uniformly at the start of each episode.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:289-317]()

---

## Learning Dynamics

### Policy-Specific Q-Learning

During learning, the network processes batches where each transition has a `policy_index` field. The Q-learning loss is computed separately for each policy:

1. **Extract policy index** from each transition in the batch
2. **Condition the network** on the policy indices to get policy-specific Q-values
3. **Compute TD targets** using the intrinsic reward scaled by β(policy_index)
4. **Backpropagate** through the shared network parameters

This shared parameterization allows policies to benefit from each other's experiences while maintaining distinct value functions.

### Shared Representations

The convolutional feature extraction layers are shared across all policies, enabling transfer learning between policies. Only the recurrent LSTM layer and Q-value heads are policy-specific, creating a balance between parameter sharing and policy specialization.

**Sources:** [deep_rl_zoo/ngu/run_atari.py:256-276]()

---

## Relationship to Agent57

NGU's multi-policy architecture is the foundation for Agent57's more sophisticated meta-controller system. While NGU uses simple random policy selection, Agent57 extends this with:

- **Adaptive policy selection** via upper confidence bound (UCB) bandit algorithm
- **Separate extrinsic and intrinsic Q-networks** instead of combined rewards
- **Two-dimensional policy space** parameterized by both β (exploration) and γ (discount factor)

For details on Agent57's enhancements, see [Agent57](#5.4) and [Agent57 Meta-Controller](#5.4.1).

**Sources:** [deep_rl_zoo/ngu/run_atari.py:78-79]()

---

## Summary

The NGU multi-policy architecture implements a family of Q-learning policies with varying emphasis on exploration:

| Component | Implementation | File Reference |
|-----------|---------------|----------------|
| **Policy Family** | 32 policies with β ∈ [0.0, 0.3] | [run_atari.py:78-79]() |
| **Network Conditioning** | `policy_index` input to `NguDqnConvNet` | [run_atari.py:177]() |
| **Actor Assignment** | Random policy sampling per episode | [run_atari.py:289-317]() |
| **Shared Replay** | Single `PrioritizedReplay` with policy tags | [run_atari.py:228-238]() |
| **Learner Updates** | Policy-specific Q-learning on mixed batches | [run_atari.py:256-276]() |

This architecture enables NGU to simultaneously learn both exploitative and exploratory behaviors, improving performance on hard exploration tasks while maintaining strong performance on standard benchmarks.

---

